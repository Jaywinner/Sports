"""Turn a debate script into a two-host audio track.

Per turn we call Gemini TTS with the right host voice, so we get an exact
duration for every line. We then place the lines on a timeline with small gaps,
negative gaps for interruptions, and non-verbal clips (laugh / scoff / sigh)
spliced at the speaker's own timestamp. The whole mix is finished with a
"secretly recorded" treatment: band-limited phone-mic EQ plus a room-tone bed.

Outputs (consumed by Remotion):
  remotion/public/narration-landscape.mp3
  remotion/public/narration-vertical.mp3
  remotion/public/narration-timings-landscape.json
  remotion/public/narration-timings-vertical.json
"""

import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import wave

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
PUBLIC = ROOT / "remotion" / "public"
API = "https://generativelanguage.googleapis.com/v1beta/models"

KEY = os.environ.get("GEMINI_API_KEY", "").strip()
DEFAULT_TTS_MODEL = "gemini-2.5-flash-preview-tts"
TTS_MODEL = (os.environ.get("GEMINI_TTS_MODEL") or DEFAULT_TTS_MODEL).strip()

VOICE_A = (os.environ.get("DEBATE_VOICE_A") or "Puck").strip()
VOICE_B = (os.environ.get("DEBATE_VOICE_B") or "Charon").strip()

EDGE_VOICE_A = (os.environ.get("EDGE_VOICE_A") or "en-GB-RyanNeural").strip()
EDGE_VOICE_B = (os.environ.get("EDGE_VOICE_B") or "en-GB-ThomasNeural").strip()

try:
    TURN_GAP = float(os.environ.get("DEBATE_TURN_GAP", "0.18"))
except ValueError:
    TURN_GAP = 0.18
try:
    INTERRUPT_OVERLAP = float(os.environ.get("DEBATE_INTERRUPT_OVERLAP", "0.35"))
except ValueError:
    INTERRUPT_OVERLAP = 0.35
try:
    TTS_DELAY = float(os.environ.get("GEMINI_TTS_DELAY", "1.5"))
except ValueError:
    TTS_DELAY = 1.5
try:
    MIN_INTERVAL = float(os.environ.get("GEMINI_TTS_MIN_INTERVAL", "21"))
except ValueError:
    MIN_INTERVAL = 21.0
MODE = (os.environ.get("DEBATE_TTS_MODE") or "hybrid").strip().lower()
try:
    CHUNK_TURNS = max(1, int(os.environ.get("DEBATE_CHUNK_TURNS", "4")))
except ValueError:
    CHUNK_TURNS = 4

PHONE_FX = os.environ.get("DEBATE_PHONE_FX", "true").strip().lower() not in {
    "0",
    "false",
    "no",
}

STYLE = {
    "a": (
        "You are Danny, a loud, high-energy British sports pundit on a late-night "
        "football phone-in. You are opinionated, fast and funny. You talk over "
        "people, you get wound up, and you genuinely laugh at your co-host when "
        "he is being a smartarse. Natural British English, working-class edge, no "
        "newsreader polish. Keep it conversational, never shouty for the sake of it."
    ),
    "b": (
        "You are Marcus, a dry, smug British sports analyst. You are calm, precise "
        "and quietly sarcastic, and you enjoy winding Danny up with facts. Natural "
        "British English, relaxed pace, a little condescending. Never raise your voice."
    ),
}

NON_VERBAL = {
    "laugh": "Laugh out loud, genuinely and uncontrollably amused, for about two seconds. Just the laughter, no words.",
    "scoff": "Scoff dismissively, short and sharp, like you cannot believe what you just heard.",
    "sigh": "Give a long, heavy, exasperated sigh.",
}


def log(msg):
    print(msg, flush=True)


def require(cmd):
    from shutil import which

    if which(cmd) is None:
        sys.exit(f"Missing required binary: {cmd}")


def ensure_edge():
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit(
            "Gemini TTS unavailable and edge-tts is not installed. "
            "`pip install edge-tts` or raise your Gemini quota."
        )


def pcm_to_wav(pcm, path, rate=24000, channels=1, width=2):
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(channels)
        handle.setsampwidth(width)
        handle.setframerate(rate)
        handle.writeframes(pcm)


def save_inline(inline, path):
    mime = (inline.get("mimeType") or "").lower()
    raw = base64.b64decode(inline["data"])
    if "wav" in mime:
        path.write_bytes(raw)
        return path
    if "mp3" in mime or "mpeg" in mime:
        path.write_bytes(raw)
        return path
    # Raw PCM (audio/L16;codec=pcm;rate=24000) is what Gemini TTS usually returns.
    rate = 24000
    match = re.search(r"rate=(\d+)", mime)
    if match:
        rate = int(match.group(1))
    pcm_to_wav(raw, path, rate=rate)
    return path


class TTSQuotaError(RuntimeError):
    """Raised when Gemini TTS quota is exhausted after all retries."""


_last_call = 0.0


def _pace():
    """Free-tier TTS is rate limited (about 3 requests/minute). Space calls out."""
    global _last_call
    wait = MIN_INTERVAL - (time.monotonic() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.monotonic()


def _retry_delay(response, attempt):
    header = response.headers.get("Retry-After")
    if header:
        try:
            return max(1.0, float(header))
        except ValueError:
            pass
    try:
        for detail in response.json().get("error", {}).get("details", []):
            if isinstance(detail, dict) and "retryDelay" in detail:
                return max(1.0, float(str(detail["retryDelay"]).rstrip("s")))
    except Exception:  # noqa: BLE001 - best effort
        pass
    return min(90.0, max(MIN_INTERVAL, 6.0 * (2 ** attempt)))


def _tts_request(body, target, attempts=6):
    for attempt in range(attempts):
        _pace()
        response = requests.post(
            f"{API}/{TTS_MODEL}:generateContent",
            headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
            json=body,
            timeout=180,
        )
        if response.status_code < 400:
            data = response.json()
            try:
                inline = data["candidates"][0]["content"]["parts"][0]["inlineData"]
            except (KeyError, IndexError) as exc:
                reason = (data.get("candidates") or [{}])[0].get("finishReason")
                raise RuntimeError(f"TTS returned no audio (finishReason={reason})") from exc
            return save_inline(inline, target)
        if response.status_code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
            delay = _retry_delay(response, attempt)
            log(f"[tts] {response.status_code} retry {attempt + 1}/{attempts} in {delay:.0f}s")
            time.sleep(delay)
            continue
        if response.status_code == 429:
            raise TTSQuotaError(response.text[:300])
        raise RuntimeError(f"TTS {response.status_code}: {response.text[:200]}")
    raise TTSQuotaError("TTS retries exhausted")


def tts_gemini(text, voice, style, target, attempts=6):
    body = {
        "contents": [{"parts": [{"text": f"{style}\n\nSay exactly this:\n{text}"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
            },
        },
    }
    return _tts_request(body, target, attempts)


def tts_gemini_multi(transcript, target):
    """One call, both voices, natural overlap. Far fewer requests than per-turn."""
    body = {
        "contents": [{"parts": [{"text": transcript}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "multiSpeakerVoiceConfig": {
                    "speakerVoiceConfigs": [
                        {
                            "speaker": "Danny",
                            "voiceConfig": {
                                "prebuiltVoiceConfig": {"voiceName": VOICE_A}
                            },
                        },
                        {
                            "speaker": "Marcus",
                            "voiceConfig": {
                                "prebuiltVoiceConfig": {"voiceName": VOICE_B}
                            },
                        },
                    ]
                }
            },
        },
    }
    return _tts_request(body, target)


def tts_edge(text, voice, target):
    import asyncio

    import edge_tts  # type: ignore

    async def run():
        await edge_tts.Communicate(text, voice).save(str(target))

    asyncio.run(run())
    return target


def normalise(src, target):
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(target),
        ],
        check=True,
    )
    return target


def duration(path):
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(path),
        ],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def build_plan(script):
    """Ordered clips with a placement rule. Returns list of dicts."""
    plan = []
    cold = script.get("cold_open") or {}
    if cold.get("text"):
        plan.append({**cold, "kind": "cold_open", "gap": 0.0})
    for turn in script.get("turns") or []:
        plan.append({**turn, "kind": "turn", "gap": TURN_GAP})
    outro = script.get("outro") or {}
    if outro.get("text"):
        plan.append({**outro, "kind": "outro", "gap": TURN_GAP * 2})
    return plan


def voice_for(speaker, provider):
    if provider == "edge":
        return EDGE_VOICE_A if speaker == "a" else EDGE_VOICE_B
    return VOICE_A if speaker == "a" else VOICE_B


_laughs_ok = True


def synth_clip(text, speaker, stage, provider, workdir, index):
    global _laughs_ok
    voice = voice_for(speaker, provider)
    target = workdir / f"{index:03d}.wav"
    if stage in NON_VERBAL:
        style = f"{STYLE.get(speaker, '')} {NON_VERBAL[stage]}"
        spoken = text if stage == "laugh" and len(text) < 12 else "Ha ha ha."
        if provider == "gemini":
            tts_gemini(spoken, voice, style, target)
        elif _laughs_ok and KEY:
            try:
                tts_gemini(
                    spoken, VOICE_A if speaker == "a" else VOICE_B, style, target, attempts=1
                )
            except Exception as exc:  # noqa: BLE001 - laughs are a bonus, not a blocker
                _laughs_ok = False
                log(f"[warn] non-verbal clips disabled: {str(exc)[:80]}")
                return None
        else:
            return None
    else:
        if provider == "edge":
            tts_edge(text, voice, target)
        else:
            tts_gemini(text, voice, STYLE.get(speaker, ""), target)
    return normalise(target, workdir / f"{index:03d}-norm.wav")


def mix(clips, total, target):
    """clips: list of (path, start_seconds). Place with adelay + amix."""
    if not clips:
        sys.exit("No audio clips to mix")

    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for path, _ in clips:
        args += ["-i", str(path)]

    filters = []
    for idx, (_, start) in enumerate(clips):
        delay_ms = max(0, int(round(start * 1000)))
        filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=1.0[v{idx}]")
    labels = "".join(f"[v{i}]" for i in range(len(clips)))
    chain = ";".join(filters)
    if PHONE_FX:
        # Phone-mic band limit + gentle presence lift, then a faint room bed.
        chain += (
            f";{labels}amix=inputs={len(clips)}:normalize=0[mixed];"
            "[mixed]highpass=f=180,lowpass=f=6800,"
            "equalizer=f=2400:t=q:w=1.2:g=2,"
            "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,"
            "alimiter=limit=0.95[out]"
        )
    else:
        chain += f";{labels}amix=inputs={len(clips)}:normalize=0[out]"

    subprocess.run(
        args + ["-filter_complex", chain, "-map", "[out]",
                "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "192k",
                str(target)],
        check=True,
    )
    return target


def synth_format(script, fmt, provider):
    workdir = pathlib.Path(tempfile.mkdtemp(prefix=f"debate-{fmt}-"))
    plan = build_plan(script)
    clips = []
    timings = []
    cursor = 0.0
    index = 0
    for item in plan:
        speaker = item.get("speaker") if item.get("speaker") in {"a", "b"} else "a"
        stage = str(item.get("stage") or "").strip().lower()
        gap = float(item.get("gap") or 0.0)
        if stage == "interrupt":
            gap = -INTERRUPT_OVERLAP

        # Optional non-verbal clip sits just before the line, same speaker.
        if stage in NON_VERBAL:
            index += 1
            nv = synth_clip("", speaker, stage, provider, workdir, index)
            if nv is not None:
                start = max(0.0, cursor + gap)
                clips.append((nv, start))
                timings.append(
                    {
                        "kind": item["kind"],
                        "speaker": speaker,
                        "stage": stage,
                        "start": round(start, 3),
                        "duration": round(duration(nv), 3),
                        "text": "",
                    }
                )
                cursor = start + duration(nv)
                gap = 0.05

        index += 1
        clip = synth_clip(item.get("text", ""), speaker, "", provider, workdir, index)
        start = max(0.0, cursor + gap)
        dur = duration(clip)
        clips.append((clip, start))
        timings.append(
            {
                "kind": item["kind"],
                "speaker": speaker,
                "stage": stage,
                "start": round(start, 3),
                "duration": round(dur, 3),
                "text": item.get("text", ""),
            }
        )
        cursor = start + dur

    total = cursor + 0.4
    mp3 = PUBLIC / f"narration-{fmt}.mp3"
    mix(clips, total, mp3)

    payload = {
        "format": fmt,
        "provider": provider,
        "total": round(duration(mp3), 3),
        "segments": timings,
    }
    (PUBLIC / f"narration-timings-{fmt}.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    log(f"[{fmt}] {len(timings)} segments -> {mp3.name} ({payload['total']}s)")


STAGE_TAG = {
    "laugh": "(laughing) ",
    "scoff": "(scoffs) ",
    "sigh": "(sighs) ",
    "interrupt": "(interrupting) ",
}
MULTI_STYLE = (
    "A tense, funny British sports argument in a pub between Danny, a loud "
    "firebrand, and Marcus, a smug analyst. They interrupt each other and laugh "
    "at each other. Natural, fast, overlapping speech with real reactions. Read "
    "only the lines below, never the stage directions aloud."
)


def synth_format_chunked(script, fmt, provider):
    """Both voices per call. ~4 turns a request, so a full episode is a handful
    of calls instead of forty. Per-turn timings are estimated by text length."""
    workdir = pathlib.Path(tempfile.mkdtemp(prefix=f"debate-{fmt}-"))
    plan = build_plan(script)
    chunks = [plan[i : i + CHUNK_TURNS] for i in range(0, len(plan), CHUNK_TURNS)]
    clips, timings = [], []
    cursor = 0.0
    for ci, chunk in enumerate(chunks):
        lines = []
        for item in chunk:
            speaker = item.get("speaker") if item.get("speaker") in {"a", "b"} else "a"
            name = "Danny" if speaker == "a" else "Marcus"
            stage = str(item.get("stage") or "").strip().lower()
            lines.append(f"{name}: {STAGE_TAG.get(stage, '')}{item.get('text', '')}")
        transcript = MULTI_STYLE + "\n\n" + "\n".join(lines)

        target = workdir / f"chunk{ci:02d}.wav"
        tts_gemini_multi(transcript, target)
        norm = normalise(target, workdir / f"chunk{ci:02d}-norm.wav")
        dur = duration(norm)

        weights = []
        for item in chunk:
            weight = max(1, len(item.get("text") or ""))
            if str(item.get("stage") or "").strip():
                weight += 6
            weights.append(weight)
        total_weight = sum(weights) or 1

        offset = cursor
        for item, weight in zip(chunk, weights):
            seg_dur = dur * (weight / total_weight)
            speaker = item.get("speaker") if item.get("speaker") in {"a", "b"} else "a"
            timings.append(
                {
                    "kind": item["kind"],
                    "speaker": speaker,
                    "stage": str(item.get("stage") or "").strip().lower(),
                    "start": round(offset, 3),
                    "duration": round(seg_dur, 3),
                    "text": item.get("text", ""),
                }
            )
            offset += seg_dur

        clips.append((norm, cursor))
        cursor += dur + TURN_GAP

    mp3 = PUBLIC / f"narration-{fmt}.mp3"
    mix(clips, cursor + 0.4, mp3)

    payload = {
        "format": fmt,
        "provider": provider,
        "total": round(duration(mp3), 3),
        "segments": timings,
    }
    (PUBLIC / f"narration-timings-{fmt}.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    log(f"[{fmt}] {len(timings)} segments in {len(chunks)} chunks -> {mp3.name} ({payload['total']}s)")


def synth(script_obj, fmt, provider):
    if provider == "gemini" and MODE == "chunked":
        return synth_format_chunked(script_obj, fmt, provider)
    return synth_format(script_obj, fmt, provider)


def main():
    require("ffmpeg")
    require("ffprobe")
    PUBLIC.mkdir(parents=True, exist_ok=True)

    full = json.loads((OUT / "script.json").read_text(encoding="utf-8"))
    short = json.loads((OUT / "script-short.json").read_text(encoding="utf-8"))

    if MODE == "hybrid" and KEY:
        provider = "edge"
        ensure_edge()
        log("[info] hybrid: Edge voices for speech, Gemini for laughter clips.")
    else:
        provider = "gemini" if KEY else "edge"
        if provider == "edge":
            ensure_edge()
            log("[warn] GEMINI_API_KEY missing: using Edge voices, no laughter clips.")

    jobs = [("landscape", full), ("vertical", short)]
    while True:
        try:
            for fmt, script_obj in jobs:
                synth(script_obj, fmt, provider)
            break
        except TTSQuotaError as exc:
            if provider == "edge":
                raise
            log(f"[warn] Gemini TTS quota exhausted ({exc}); falling back to Edge voices.")
            provider = "edge"
            ensure_edge()
            log("[warn] Edge fallback has no laughter clips; regenerating both formats.")
    log("[done] debate audio ready")


if __name__ == "__main__":
    main()
