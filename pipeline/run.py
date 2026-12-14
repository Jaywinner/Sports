"""UK NOW SPORT - collect today's sport and write a two-host debate script.

The output contract is consumed by scripts/generate_debate_audio.py and the
Remotion compositions:

  output/script.json              full debate (landscape)
  output/script-short.json        best-bits debate (vertical)
  output/debate-props.json        {format: "landscape", script: {...}}
  output/debate-short-props.json  {format: "vertical", script: {...}}
  output/narration-segments-landscape.json
  output/narration-segments-vertical.json
"""

import hashlib
import json
import os
import pathlib
import re
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import quote_plus

import feedparser
import requests

OUT = pathlib.Path("output")
OUT.mkdir(exist_ok=True)

GEMINI = os.environ.get("GEMINI_API_KEY", "").strip()
FOCUS = os.environ.get("UKSPORT_FOCUS", "").strip()
USER_AGENT = "UKSportNewsroomBot/1.0 (+https://github.com/Jaywinner/Sports)"

BRAND = "OFF THE RECORD"
SHOW = "OFF THE RECORD"

HOSTS = [
    {"id": "a", "name": "Danny", "style": "firebrand"},
    {"id": "b", "name": "Marcus", "style": "analyst"},
]

# Free RSS. No key required. Each feed is tagged with a sport so the mix can be
# balanced rather than letting football swallow the whole episode.
FEEDS = [
    ("BBC Sport", "football", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
    ("BBC Sport", "general", "https://feeds.bbci.co.uk/sport/rss.xml"),
    ("Sky Sports", "football", "https://www.skysports.com/rss/12040"),
    ("The Guardian", "football", "https://www.theguardian.com/football/rss"),
    ("ESPN", "football", "https://www.espn.com/espn/rss/soccer/news"),
    ("talkSPORT", "football", "https://talksport.com/feed/"),
    ("BBC Sport", "f1", "https://feeds.bbci.co.uk/sport/formula1/rss.xml"),
    ("BBC Sport", "cricket", "https://feeds.bbci.co.uk/sport/cricket/rss.xml"),
    ("BBC Sport", "boxing", "https://feeds.bbci.co.uk/sport/boxing/rss.xml"),
    ("BBC Sport", "rugby", "https://feeds.bbci.co.uk/sport/rugby-union/rss.xml"),
]

# Terms that make a sports story worth arguing about. Weighted by heat.
HEAT = {
    r"\b(sacked|sacking|axed|bust-up|bust up|row|furious|blasts|slams|hits back)\b": 6,
    r"\b(var|penalty|red card|offside|disallowed|referee|ref|cheat)\b": 5,
    r"\b(transfer|signing|sign|bid|deadline day|swap|loan|release clause)\b": 5,
    r"\b(title race|relegation|derby|top four|top 4|record|unbeaten|collapse)\b": 5,
    r"\b(injury|ruled out|fitness|return|comeback|ban|suspended)\b": 4,
    r"\b(england|scotland|wales|ireland|world cup|euros|six nations|ashes)\b": 4,
    r"\b(manager|gaffer|boss|owner|chairman|board)\b": 3,
    r"\b(win|wins|beat|beats|thrash|hammer|draw|lose|loses)\b": 2,
}
HEAT_RE = [(re.compile(k, re.I), v) for k, v in HEAT.items()]

TRENDS_RSS = "https://trends.google.com/trends/trending/rss?geo=GB"

MAX_AGE_HOURS = int(os.environ.get("UKSPORT_MAX_AGE_HOURS", "30") or 30)


def clean(value, limit=400):
    text = unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def now_utc():
    return datetime.now(timezone.utc)


def entry_time(entry):
    for key in ("published_parsed", "updated_parsed"):
        value = entry.get(key)
        if value:
            try:
                return datetime(*value[:6], tzinfo=timezone.utc)
            except (TypeError, ValueError):
                pass
    for key in ("published", "updated"):
        raw = entry.get(key)
        if raw:
            try:
                dt = parsedate_to_datetime(raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except (TypeError, ValueError):
                pass
    return None


def heat_score(text):
    score = 0
    for pattern, weight in HEAT_RE:
        if pattern.search(text):
            score += weight
    return score


def collect():
    cutoff = now_utc() - timedelta(hours=MAX_AGE_HOURS)
    seen = set()
    stories = []
    for source, sport, url in FEEDS:
        try:
            feed = feedparser.parse(
                url, request_headers={"User-Agent": USER_AGENT}
            )
        except Exception as exc:  # noqa: BLE001 - a dead feed must not kill the run
            print(f"[skip] {source} {sport}: {exc}")
            continue
        for entry in feed.entries[:25]:
            title = clean(entry.get("title"), 220)
            link = (entry.get("link") or "").strip()
            if not title or not link:
                continue
            published = entry_time(entry)
            if published and published < cutoff:
                continue
            digest = hashlib.sha1(title.lower().encode("utf-8")).hexdigest()[:16]
            if digest in seen:
                continue
            seen.add(digest)
            summary = clean(
                entry.get("summary") or entry.get("description") or "", 400
            )
            stories.append(
                {
                    "title": title,
                    "url": link,
                    "source": source,
                    "sport": sport,
                    "summary": summary,
                    "published": published.isoformat() if published else "",
                    "heat": heat_score(f"{title} {summary}"),
                }
            )
    return stories


def fetch_trends(limit=12):
    terms = []
    try:
        feed = feedparser.parse(
            TRENDS_RSS, request_headers={"User-Agent": USER_AGENT}
        )
        for entry in feed.entries[:limit]:
            title = clean(entry.get("title"), 80)
            if title:
                terms.append(title.lower())
    except Exception:  # noqa: BLE001 - trends are a bonus, never required
        pass
    return terms


def rank(stories, trend_terms=()):
    trend_blob = " ".join(trend_terms)

    def score(story):
        value = float(story.get("heat", 0))
        title = story["title"].lower()
        if any(term and term in trend_blob for term in re.findall(r"[a-z]{4,}", title)):
            value += 4
        if story.get("published"):
            try:
                age = now_utc() - datetime.fromisoformat(story["published"])
                value += max(0.0, 6.0 - age.total_seconds() / 3600.0 / 2.0)
            except ValueError:
                pass
        return value

    return sorted(stories, key=score, reverse=True)


def pick(stories, limit=8, max_football=None):
    """Keep a football-first but not football-only mix."""
    ranked = rank(stories)
    if max_football is None:
        max_football = max(3, limit - 2)
    chosen = []
    football = 0
    for story in ranked:
        if story.get("sport") == "football":
            if football >= max_football:
                continue
            football += 1
        chosen.append(story)
        if len(chosen) >= limit:
            break
    return chosen


def story_brief(stories):
    lines = []
    for index, story in enumerate(stories, 1):
        lines.append(
            f"{index}. [{story['sport'].upper()}] {story['title']} "
            f"({story['source']})"
        )
        if story.get("summary"):
            lines.append(f"   {story['summary']}")
    return "\n".join(lines)


PROMPT = """You are the head writer for {show}, a high-energy British sports
debate show on {brand}. Two hosts argue about today's biggest sport stories the
way mates do in a pub: loud, fast, funny, and never polite for the sake of it.

THE HOSTS
- Danny: the firebrand. Big opinions, no filter, interrupts, laughs at Marcus
  when he is being a smartarse. Short punchy sentences.
- Marcus: the analyst. Stats, receipts, dry sarcasm, winds Danny up on purpose.
  Calm but smug.

THE RULES
- Write a real back-and-forth argument, not two monologues. They must react to
  each other, cut in, and disagree.
- Keep it British and natural. No Americanisms. No newsreader voice.
- Comedy comes from the clash: Danny's rage vs Marcus's smug logic. One of them
  should genuinely laugh at the other at least twice.
- Every claim must come from the stories below. Do not invent transfers,
  scores, quotes or injuries.
- No defamation: attack decisions, tactics and takes, never accuse a named
  person of a crime or of faking an injury.
- Each turn is one person talking. Keep most turns under 45 words.

TODAY'S STORIES
{stories}

{focus_block}
Return STRICT JSON only, no markdown fences, with this shape:
{{
  "title": "episode title, punchy, max 9 words",
  "topic": "the one argument the episode is built around",
  "cold_open": {{"speaker": "a", "text": "one line that lands the biggest story and starts a row"}},
  "turns": [
    {{"speaker": "a", "text": "...", "stage": ""}},
    {{"speaker": "b", "text": "...", "stage": "laugh"}},
    {{"speaker": "a", "text": "...", "stage": "interrupt"}}
  ],
  "outro": {{"speaker": "b", "text": "close the argument, tease tomorrow, ask the viewers one question"}},
  "short_turns": [ {{"speaker": "a", "text": "...", "stage": ""}} ],
  "youtube_title": "searchable title, max 70 chars",
  "short_youtube_title": "vertical title, max 50 chars, ends with #Shorts",
  "thumbnail_text": "3-5 words, all caps energy",
  "comment_question": "one question that starts an argument in the comments"
}}

"stage" is one of "", "laugh", "scoff", "sigh", "interrupt".
Write 18-26 turns for the main debate and 6-8 turns for short_turns (the
spiciest exchange only). short_turns must stand alone without the cold open."""


def fallback_script(stories):
    """No-Gemini path. Still a real argument, built from headlines only.

    Deliberately opinionated about the stories but never states facts beyond the
    headline, so it cannot invent a score, quote or transfer.
    """
    heads = []
    for story in stories:
        title = (story.get("title") or "").strip().rstrip(".")
        if title and title not in heads:
            heads.append(title)
        if len(heads) == 4:
            break
    if not heads:
        heads = ["No sport stories found today"]
    h1 = heads[0]
    h2 = heads[1] if len(heads) > 1 else h1
    h3 = heads[2] if len(heads) > 2 else h1
    h4 = heads[3] if len(heads) > 3 else h2

    beats = [
        ("a", f"Right, {h1}. And I'm telling you now, that is a scandal.", ""),
        ("b", f"A scandal? It's a headline, Danny. {h2} is the actual story.", ""),
        ("a", f"Don't you dare change the subject. {h1} — who takes responsibility?", "interrupt"),
        ("b", "Responsibility? You want a head on a plate every single week.", "laugh"),
        ("a", f"{h3}. Explain that one away then.", ""),
        ("b", "Easy. Context. Something you have never once used.", "scoff"),
        ("a", "Context is what people say when they have got no answer.", "interrupt"),
        ("b", f"Fine. Then answer me this: {h4}. Where is the outrage for that?", ""),
        ("a", "There is outrage. You are just not listening.", ""),
        ("b", "I am listening. All I hear is volume.", "laugh"),
        ("a", f"{h1} again, and I will say it slower so you can follow.", "interrupt"),
        ("b", "Say it as slow as you like. You are still wrong.", "scoff"),
        ("a", f"{h2}. That is the one that actually matters.", ""),
        ("b", "Now we agree on something. Do not let it become a habit.", "laugh"),
    ]
    turns = [{"speaker": sp, "text": tx, "stage": st} for sp, tx, st in beats]
    return {
        "title": _headline(h1, 70),
        "topic": h1,
        "cold_open": {"speaker": "a", "text": f"{h1}. And I am already angry about it."},
        "turns": turns,
        "outro": {
            "speaker": "b",
            "text": "That's your lot. Tell us who is wrong in the comments.",
        },
        "short_turns": turns[:6],
        "youtube_title": f"{BRAND}: {h1[:60]}",
        "short_youtube_title": f"{h1[:40]} #Shorts",
        "thumbnail_text": "HE'S WRONG",
        "comment_question": "Who's right? Danny or Marcus?",
    }


_MODEL_CACHE = None


def discover_models():
    """Ask the API which text models this key can actually call.

    Hardcoded aliases keep 404ing (gemini-2.5-flash, gemini-2.0-flash) while the
    rolling alias 503s under load, so we ask instead of guessing.
    """
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE
    names = []
    try:
        response = requests.get(
            "https://generativelanguage.googleapis.com/v1beta/models",
            headers={"x-goog-api-key": GEMINI},
            timeout=45,
        )
        if response.status_code < 400:
            for model in response.json().get("models") or []:
                name = (model.get("name") or "").split("/")[-1]
                methods = model.get("supportedGenerationMethods") or []
                if "generateContent" not in methods or "flash" not in name:
                    continue
                if any(skip in name for skip in ("tts", "image", "embedding", "live", "audio")):
                    continue
                names.append(name)
    except Exception as exc:  # noqa: BLE001
        print(f"[gemini] model discovery failed: {exc}")
    names.sort(key=lambda n: (("preview" in n) or ("exp" in n), n))
    _MODEL_CACHE = names
    return names


def gemini_models():
    preferred = os.environ.get("GEMINI_MODEL", "").strip()
    models = [preferred] if preferred else []
    models += discover_models()
    models += ["gemini-flash-latest"]
    seen, out = set(), []
    for name in models:
        if name and name not in seen:
            seen.add(name)
            out.append(name)
    return out


def call_gemini(prompt):
    url = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    base = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.95,
            "responseMimeType": "application/json",
            "maxOutputTokens": 4096,
        },
    }
    for model in gemini_models():
        for with_thinking_off in (True, False):
            body = json.loads(json.dumps(base))
            if with_thinking_off:
                body["generationConfig"]["thinkingConfig"] = {"thinkingBudget": 0}
            response = None
            for attempt in range(3):
                try:
                    response = requests.post(
                        url.format(model=model),
                        headers={
                            "x-goog-api-key": GEMINI,
                            "Content-Type": "application/json",
                        },
                        json=body,
                        timeout=240,
                    )
                except Exception as exc:  # noqa: BLE001
                    print(f"[gemini] {model} failed: {exc}")
                    response = None
                    break
                if response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                    print(f"[gemini] {model} -> {response.status_code}, retrying")
                    time.sleep(10 * (attempt + 1))
                    continue
                break
            if response is None:
                break
            if response.status_code == 400 and with_thinking_off:
                continue
            if response.status_code >= 400:
                print(f"[gemini] {model} -> {response.status_code}")
                break
            try:
                data = response.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(strip_fences(text))
            except Exception as exc:  # noqa: BLE001
                print(f"[gemini] {model} parse failed: {exc}")
                break
    return None


def strip_fences(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    return text


def normalise(raw, stories):
    if not isinstance(raw, dict):
        return fallback_script(stories)

    def speaker_of(value, index):
        """Models label speakers inconsistently: a/b, 1/2, Danny/Marcus, or
        nothing at all. Anything unrecognised alternates so the two hosts still
        trade lines instead of one of them talking to himself for 20 turns."""
        key = re.sub(r"[\s_-]+", " ", str(value or "").strip().lower())
        if key in {"a", "1", "danny", "host a", "host 1"}:
            return "a"
        if key in {"b", "2", "marcus", "host b", "host 2"}:
            return "b"
        return "a" if index % 2 == 0 else "b"

    def turn_list(items, limit):
        out = []
        for item in items or []:
            if not isinstance(item, dict):
                continue
            text = clean(item.get("text"), 600)
            if not text:
                continue
            speaker = speaker_of(item.get("speaker"), len(out))
            stage = str(item.get("stage") or "").strip().lower()
            if stage not in {"", "laugh", "scoff", "sigh", "interrupt"}:
                stage = ""
            out.append({"speaker": speaker, "text": text, "stage": stage})
            if len(out) >= limit:
                break
        return out

    turns = turn_list(raw.get("turns"), 40)
    if len(turns) > 1 and len({turn["speaker"] for turn in turns}) == 1:
        for index, turn in enumerate(turns):
            turn["speaker"] = "a" if index % 2 == 0 else "b"
    short = turn_list(raw.get("short_turns"), 10)
    if not turns:
        return fallback_script(stories)
    if not short:
        short = turns[:6]

    cold = raw.get("cold_open") or {}
    outro = raw.get("outro") or {}
    cold_text = clean(cold.get("text"), 400) or turns[0]["text"]
    outro_text = clean(outro.get("text"), 400) or "Tell us who's right in the comments."

    script = {
        "brand": BRAND,
        "show": SHOW,
        "title": clean(raw.get("title"), 120) or "Today's Big Argument",
        "topic": clean(raw.get("topic"), 200),
        "date": datetime.now(timezone.utc).date().isoformat(),
        "hosts": HOSTS,
        "cold_open": {
            "speaker": speaker_of(cold.get("speaker"), 0),
            "text": cold_text,
            "stage": "",
        },
        "turns": turns,
        "outro": {
            "speaker": speaker_of(outro.get("speaker"), len(turns)),
            "text": outro_text,
            "stage": "",
        },
        "short_turns": short,
        "youtube_title": clean(raw.get("youtube_title"), 100)
        or f"{BRAND}: {clean(raw.get('title'), 60)}",
        "short_youtube_title": clean(raw.get("short_youtube_title"), 90)
        or f"{clean(raw.get('title'), 45)} #Shorts",
        "thumbnail_text": clean(raw.get("thumbnail_text"), 40).upper() or "HE'S WRONG",
        "comment_question": clean(raw.get("comment_question"), 160)
        or "Who's right? Danny or Marcus?",
        "sources": [
            {"title": s["title"], "url": s["url"], "source": s["source"]}
            for s in stories
        ],
        "ai_assisted": True,
    }
    return script


def segments(script, turns_key="turns"):
    """Flatten a script into ordered narration segments for timing."""
    items = []
    cold = script.get("cold_open") or {}
    if cold.get("text"):
        items.append({"kind": "cold_open", **cold})
    for turn in script.get(turns_key) or []:
        items.append({"kind": "turn", **turn})
    outro = script.get("outro") or {}
    if outro.get("text"):
        items.append({"kind": "outro", **outro})
    return items


def main():
    stories = collect()
    print(f"[collect] {len(stories)} stories")
    if not stories:
        raise SystemExit("No sport stories collected; refusing to build an empty episode.")

    trend_terms = fetch_trends()
    selected = pick(stories, limit=8)
    print(f"[pick] {[s['title'][:60] for s in selected]}")

    script = None
    if GEMINI:
        focus_block = f"EDITORIAL FOCUS: {FOCUS}\n" if FOCUS else ""
        prompt = PROMPT.format(
            show=SHOW,
            brand=BRAND,
            stories=story_brief(selected),
            focus_block=focus_block,
        )
        raw = call_gemini(prompt)
        if raw:
            script = normalise(raw, selected)
            print("[script] Gemini")
    if script is None:
        script = fallback_script(selected)
        print("[script] fallback")

    short = json.loads(json.dumps(script))
    short["turns"] = script.get("short_turns") or script["turns"][:6]
    short["cold_open"] = {
        "speaker": script["cold_open"]["speaker"],
        "text": script["cold_open"]["text"],
        "stage": "",
    }

    (OUT / "script.json").write_text(
        json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT / "script-short.json").write_text(
        json.dumps(short, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT / "debate-props.json").write_text(
        json.dumps({"format": "landscape", "script": script}, ensure_ascii=False),
        encoding="utf-8",
    )
    (OUT / "debate-short-props.json").write_text(
        json.dumps({"format": "vertical", "script": short}, ensure_ascii=False),
        encoding="utf-8",
    )
    (OUT / "narration-segments-landscape.json").write_text(
        json.dumps(segments(script), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT / "narration-segments-vertical.json").write_text(
        json.dumps(segments(short), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[done] {script['title']} ({len(script['turns'])} turns)")


if __name__ == "__main__":
    main()
