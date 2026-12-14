"""Turn a debate script into a two-host audio track. Gemini TTS only.

The whole episode is rendered in a single interactions call: every turn is a
text item tagged with speech_metadata (speaker plus style), so the model does
its own turn-taking, cross-talk and laughter instead of us splicing clips.
That is the same engine behind NotebookLM Audio Overviews.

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
import subprocess
import sys
import tempfile
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
PUBLIC = ROOT / "remotion" / "public"
INTERACTIONS = "https://generativelanguage.googleapis.com/v1beta/interactions"

KEY = os.environ.get("GEMINI_API_KEY", "").strip()

TTS_MODELS = [
    m
    for m in [
        (os.environ.get("GEMINI_TTS_MODEL") or "").strip(),
        "gemini-3.8-flash-tts",
        "gemini-3.8-flash-lite-tts",
        "gemini-3.1-flash-tts-preview",
    ]
    if m
]

VOICE_A = (os.environ.get("DEBATE_VOICE_A") or "Fenrir").strip()
VOICE_B = (os.environ.get("DEBATE_VOICE_B") or "Orus").strip()
NAMES = {"a": "Danny", "b": "Marcus"}

BASE_STYLE = {
    "a": "loud, fast, argumentative, pub-loud, never quite calm",
    "b": "dry, smug, quick to laugh at the other host",
}
STAGE_STYLE = {
    "laugh": "laughing at what the other host just said, then carrying on",
    "scoff": "scoffing in disbelief",
    "sigh": "sighing heavily before speaking",
    "interrupt": "cutting straight across the other host, urgent",
}

PHONE_FX = (os.environ.get("DEBATE_PHONE_FX") or "true").strip().lower() not in {
    "0",
    "false",
    "no",
    "off",
}


def log(message):
    print(message, flush=True)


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


def normalise(src, target):
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(target),
        ],
        check=True,
    )
    return target


def build_items(script):
    """Flatten the script into ordered turns for the model to perform."""
    items = []
    cold = script.get("cold_open") or {}
    if cold.get("text"):
        items.append({**cold, "kind": "cold_open", "stage": ""})
    for turn in script.get("turns") or []:
        if turn.get("text"):
            items.append({**turn, "kind": "turn"})
    outro = script.get("outro") or {}
    if outro.get("text"):
        items.append({**outro, "kind": "outro", "stage": ""})
    return items


def request_body(model, items):
    content = []
    for item in items:
        speaker = item.get("speaker") if item.get("speaker") in {"a", "b"} else "a"
        stage = str(item.get("stage") or "").strip().lower()
        style = BASE_STYLE[speaker]
        if stage in STAGE_STYLE:
            style = f"{style}, {STAGE_STYLE[stage]}"
        content.append(
            {
                "type": "text",
                "text": str(item.get("text", "")).strip(),
                "annotations": [
                    {"type": "speech_metadata", "speaker": NAMES[speaker], "style": style}
                ],
            }
        )
    return {
        "model": model,
        "input": [{"type": "user_input", "content": content}],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": {
                "speakers": [
                    {"speaker": NAMES["a"], "voice": VOICE_A},
                    {"speaker": NAMES["b"], "voice": VOICE_B},
                ]
            }
        },
    }


def extract_audio(data):
    """Audio comes back as base64 chunks under steps[].content[]."""
    chunks = []
    for step in data.get("steps") or []:
        if step.get("type") != "model_output":
            continue
        for block in step.get("content") or []:
            if block.get("type") == "audio" and block.get("data"):
                chunks.append(block["data"])
    if not chunks:
        single = data.get("output_audio") or {}
        if single.get("data"):
            chunks.append(single["data"])
    return chunks


def write_audio(chunks, target):
    payload = b"".join(base64.b64decode(c) for c in chunks)
    if len(payload) < 4096:
        raise RuntimeError(f"audio payload too small ({len(payload)} bytes)")
    target.write_bytes(payload)
    return target


def retry_delay(response, attempt):
    header = (response.headers.get("Retry-After") if response is not None else "") or ""
    try:
        return max(5.0, float(header))
    except ValueError:
        return min(90.0, 8.0 * (2**attempt))


def synth_take(items, target, attempts=4):
    """Render the whole episode in one call. Returns the model that worked."""
    last_error = "no model attempted"
    for model in TTS_MODELS:
        body = request_body(model, items)
        for attempt in range(attempts):
            try:
                response = requests.post(
                    INTERACTIONS,
                    headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
                    json=body,
                    timeout=600,
                )
            except Exception as exc:  # noqa: BLE001
                last_error = f"{model}: {exc}"
                log(f"[tts] {model} transport error: {exc}")
                break
            if response.status_code < 400:
                try:
                    chunks = extract_audio(response.json())
                    if not chunks:
                        raise RuntimeError("no audio blocks in response")
                    write_audio(chunks, target)
                    log(f"[tts] {model}: {len(chunks)} audio block(s)")
                    return model
                except Exception as exc:  # noqa: BLE001
                    last_error = f"{model}: {exc}"
                    log(f"[tts] {model} unusable response: {exc}")
                    break
            if response.status_code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                delay = retry_delay(response, attempt)
                log(f"[tts] {model} -> {response.status_code}, retry {attempt + 1} in {delay:.0f}s")
                time.sleep(delay)
                continue
            last_error = f"{model}: HTTP {response.status_code} {response.text[:200]}"
            log(f"[tts] {model} -> {response.status_code}")
            break
    sys.exit(f"Gemini TTS failed for every model. Last error: {last_error}")


def estimate_timings(items, total):
    """The take is continuous, so split it by spoken weight."""
    weights = [max(10.0, len(str(item.get("text", "")))) for item in items]
    span = sum(weights) or 1.0
    segments, cursor = [], 0.0
    for item, weight in zip(items, weights):
        share = total * (weight / span)
        segments.append(
            {
                "kind": item.get("kind", "turn"),
                "speaker": item.get("speaker") if item.get("speaker") in {"a", "b"} else "a",
                "stage": str(item.get("stage") or "").strip().lower(),
                "start": round(cursor, 3),
                "duration": round(share, 3),
                "text": str(item.get("text", "")),
            }
        )
        cursor += share
    return segments


def finish(src, target, total):
    """Phone-mic band limit plus a faint room bed, so it sounds recorded."""
    if not PHONE_FX:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
             "-c:a", "libmp3lame", "-b:a", "192k", str(target)],
            check=True,
        )
        return target
    chain = (
        "[0:a]highpass=f=180,lowpass=f=6800,"
        "equalizer=f=2400:t=q:w=1.2:g=2,"
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,"
        "alimiter=limit=0.95[speech];"
        "[1:a]volume=1.0[bed];"
        "[speech][bed]amix=inputs=2:normalize=0[out]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src),
            "-f", "lavfi", "-t", f"{max(total, 1.0):.3f}",
            "-i", "anoisesrc=color=brown:amplitude=0.004:sample_rate=48000",
            "-filter_complex", chain, "-map", "[out]",
            "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "192k",
            str(target),
        ],
        check=True,
    )
    return target


def render(script, fmt):
    items = build_items(script)
    if not items:
        sys.exit(f"{fmt}: script has no turns")
    workdir = pathlib.Path(tempfile.mkdtemp(prefix=f"debate-{fmt}-"))
    raw = workdir / "take.wav"
    model = synth_take(items, raw)
    norm = normalise(raw, workdir / "take-norm.wav")
    total = duration(norm)
    if total < 5:
        sys.exit(f"{fmt}: TTS returned only {total:.1f}s of audio")
    mp3 = PUBLIC / f"narration-{fmt}.mp3"
    finish(norm, mp3, total)
    payload = {
        "format": fmt,
        "provider": "gemini",
        "model": model,
        "estimated": True,
        "total": round(duration(mp3), 3),
        "segments": estimate_timings(items, total),
    }
    (PUBLIC / f"narration-timings-{fmt}.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    log(f"[{fmt}] {len(items)} turns -> {mp3.name} ({payload['total']}s)")


def main():
    if not KEY:
        sys.exit("GEMINI_API_KEY is required; this pipeline uses Gemini TTS only.")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    full = json.loads((OUT / "script.json").read_text(encoding="utf-8"))
    short = json.loads((OUT / "script-short.json").read_text(encoding="utf-8"))
    for fmt, script in (("landscape", full), ("vertical", short)):
        render(script, fmt)
    log("[done] debate audio ready")


if __name__ == "__main__":
    main()
