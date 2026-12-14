"""Script stage: brief in, structured two-host episode out.

Gemini writes the dialogue; this module owns the contract (episode JSON), the
speaker identity (danny/marcus, never guessed downstream) and the fallback that
runs when the model is unavailable.
"""

import re

from pipeline import run as writer

from . import config, episode as episode_mod

SECTIONS = ["hook", "hook", "intro", "question", "argument", "counter",
            "evidence", "escalation", "humour", "twist", "verdict", "outro"]

STAGE_EMOTION = {
    "laugh": "amused",
    "scoff": "incredulous",
    "sigh": "frustrated",
    "interrupt": "frustrated",
    "": "neutral",
}

# Visual directions are matched from the headline text so footage search has
# something meaningful to look for.
VISUAL_RULES = [
    (r"\b(transfer|signing|bid|deadline|loan|fee)\b", "football transfer news desk"),
    (r"\b(stadium|ground|old trafford|anfield|emirates|etihad)\b", "football stadium exterior"),
    (r"\b(crowd|fans|supporters|atmosphere)\b", "football crowd celebrating"),
    (r"\b(tactic|formation|press|midfield|defence|defense)\b", "football tactical analysis"),
    (r"\b(manager|boss|gaffer|sacked|board)\b", "football manager touchline"),
    (r"\b(injur|fitness|return|training)\b", "football training ground"),
    (r"\b(goal|striker|keeper|penalty|derby)\b", "football match action"),
    (r"\b(champions league|europe|uefa)\b", "champions league floodlights"),
]


def visual_query_for(text):
    lowered = text.lower()
    for pattern, query in VISUAL_RULES:
        if re.search(pattern, lowered):
            return query
    return "football stadium at night"


def _section_for(index, total):
    if total <= 2:
        return "hook"
    position = index / max(total - 1, 1)
    if position < 0.1:
        return "hook"
    if position < 0.2:
        return "intro"
    if position < 0.3:
        return "question"
    if position < 0.45:
        return "argument"
    if position < 0.6:
        return "counter"
    if position < 0.7:
        return "evidence"
    if position < 0.8:
        return "escalation"
    if position < 0.9:
        return "twist"
    return "verdict"


def from_writer_script(raw, brief, episode_id="otr_001", fmt="long"):
    """Convert the collector's a/b script into the episode contract."""
    turns = []
    source_ids = [fact["source_id"] for fact in brief.get("facts", [])]
    for index, turn in enumerate(raw.get("turns") or []):
        text = str(turn.get("text", "")).strip()
        if not text:
            continue
        speaker = "danny" if turn.get("speaker") == "a" else "marcus"
        stage = str(turn.get("stage") or "").strip().lower()
        matched = [
            sid
            for sid, fact in zip(source_ids, brief.get("facts", []))
            if any(word in text.lower() for word in fact["headline"].lower().split()[:6])
        ]
        turns.append(
            {
                "id": index + 1,
                "speaker": speaker,
                "section": _section_for(index, len(raw.get("turns") or [])),
                "text": text,
                "emotion": STAGE_EMOTION.get(stage, "neutral"),
                "stage": stage,
                "visual_query": visual_query_for(text),
                "source_ids": matched[:2],
            }
        )

    if len(turns) > 1 and len({turn["speaker"] for turn in turns}) == 1:
        # The model sometimes labels every turn with one name. The dialogue
        # alternates, so trust the shape over the labels.
        for index, turn in enumerate(turns):
            turn["speaker"] = "danny" if index % 2 == 0 else "marcus"

    return {
        "episode_id": episode_id,
        "title": str(raw.get("title") or brief["topic"])[:120],
        "topic": brief["topic"],
        "central_question": brief["central_question"],
        "target_duration": config.settings()["episode"]["target_duration_seconds"],
        "format": fmt,
        "brand": config.branding()["brand"],
        "tagline": config.branding()["tagline"],
        "presenters": ["danny", "marcus"],
        "turns": turns,
        "outro": str((raw.get("outro") or {}).get("text") or ""),
        "youtube_title": raw.get("youtube_title", ""),
        "short_youtube_title": raw.get("short_youtube_title", ""),
        "thumbnail_text": raw.get("thumbnail_text", ""),
        "comment_question": raw.get("comment_question", ""),
        "source_ids": source_ids,
    }


def build_prompt(brief, focus=""):
    brand = config.branding()["brand"]
    return writer.PROMPT.format(
        show=brand,
        brand=brand,
        stories=writer.story_brief(_as_stories(brief)),
        focus_block=f"EDITORIAL FOCUS: {focus}\n" if focus else "",
    )


def write(brief, focus="", episode_id="otr_001"):
    """Ask Gemini for a debate, fall back to the templated one, then validate."""
    prompt = build_prompt(brief, focus)
    raw = writer.call_gemini(prompt)
    source = "gemini"
    if not raw:
        raw = writer.normalise(None, _as_stories(brief))
        source = "fallback"

    episode = from_writer_script(raw, brief, episode_id=episode_id)
    errors = episode_mod.validate(episode)
    if errors:
        raise ValueError("episode failed validation: " + "; ".join(errors))
    return episode, source


def _as_stories(brief):
    return [
        {
            "title": fact["headline"],
            "sport": fact["sport"],
            "source": fact["source"],
            "summary": fact.get("summary", ""),
            "url": fact["url"],
            "published": fact.get("published", ""),
            "heat": 0,
        }
        for fact in brief.get("facts", [])
    ]
