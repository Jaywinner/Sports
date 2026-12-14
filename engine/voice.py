"""Voice stage. Gemini TTS only, one take per format.

The whole episode goes out as a single interactions request: every turn is a
text item annotated with speech_metadata (speaker + style), so the model does
its own turn-taking, cross-talk and laughter. Individual per-turn WAVs can be
rendered too (single-speaker calls) for preview and regeneration.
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

from . import config

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"

STAGE_STYLE = {
    "laugh": "laughing at what the other host just said, then carrying on",
    "scoff": "scoffing in disbelief",
    "sigh": "sighing heavily before speaking",
    "interrupt": "cutting straight across the other host, urgent",
}


def _voices():
    data = config.voices()
    presenters = data["presenters"]
    return {
        "danny": {
            "name": "Danny",
            "voice": presenters["danny"]["voice"],
            "style": presenters["danny"]["style"],
        },
        "marcus": {
            "name": "Marcus",
            "voice": presenters["marcus"]["voice"],
            "style": presenters["marcus"]["style"],
        },
    }


def _models():
    data = config.voices()
    return [data["model"], *data.get("fallback_models", [])]


def _key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("GEMINI_API_KEY is required; this pipeline uses Gemini TTS only.")
    return key


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def _ffmpeg(args):
    try:
        subprocess.run(args, check=True)
    except FileNotFoundError:
        sys.exit("ffmpeg is required on PATH (it normalises and mixes the take).")


def normalise(src, target):
    _ffmpeg(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
         "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(target)],
    )
    return target


def turn_list(script):
    """Flatten a collector script into ordered turns."""
    items = []
    cold = script.get("cold_open") or {}
    if cold.get("text"):
        items.append({"speaker": cold.get("speaker", "a"), "text": cold["text"], "stage": ""})
    for turn in script.get("turns") or []:
        if turn.get("text"):
            items.append(
                {"speaker": turn.get("speaker", "a"), "text": turn["text"],
                 "stage": str(turn.get("stage") or "").lower()}
            )
    outro = script.get("outro") or {}
    if outro.get("text"):
        items.append({"speaker": outro.get("speaker", "b"), "text": outro["text"], "stage": ""})
    return items


def _style_for(host_id, stage):
    voices = _voices()
    base = voices.get(host_id, voices["danny"])["style"]
    return f"{base}, {STAGE_STYLE[stage]}" if stage in STAGE_STYLE else base


def take_body(model, turns):
    voices = _voices()
    content = []
    for turn in turns:
        host = turn["speaker"] if turn["speaker"] in voices else "danny"
        content.append(
            {
                "type": "text",
                "text": str(turn["text"]).strip(),
                "annotations": [{
                    "type": "speech_metadata",
                    "speaker": voices[host]["name"],
                    "style": _style_for(host, turn.get("stage", "")),
                }],
            }
        )
    return {
        "model": model,
        "input": [{"type": "user_input", "content": content}],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": {
                "speakers": [
                    {"speaker": voices["danny"]["name"], "voice": voices["danny"]["voice"]},
                    {"speaker": voices["marcus"]["name"], "voice": voices["marcus"]["voice"]},
                ]
            }
        },
    }


def turn_body(model, turn):
    voices = _voices()
    host = turn["speaker"] if turn["speaker"] in voices else "danny"
    return {
        "model": model,
        "input": [{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": str(turn["text"]).strip(),
                "annotations": [{
                    "type": "speech_metadata",
                    "style": _style_for(host, turn.get("stage", "")),
                }],
            }],
        }],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voices[host]["voice"]}]},
    }


def extract_audio(data):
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


def _post(body, attempts=4):
    last = "no attempt"
    for model in _models():
        body["model"] = model
        for attempt in range(attempts):
            try:
                response = requests.post(
                    ENDPOINT,
                    headers={"x-goog-api-key": _key(), "Content-Type": "application/json"},
                    json=body,
                    timeout=600,
                )
            except Exception as exc:  # noqa: BLE001
                last = f"{model}: {exc}"
                print(f"[voice] {model} transport error: {exc}", flush=True)
                break
            if response.status_code < 400:
                chunks = extract_audio(response.json())
                if chunks:
                    print(f"[voice] {model}: {len(chunks)} audio block(s)", flush=True)
                    return chunks
                last = f"{model}: response carried no audio"
                break
            if response.status_code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                wait = 8.0 * (2**attempt)
                print(f"[voice] {model} -> {response.status_code}, retry in {wait:.0f}s", flush=True)
                time.sleep(wait)
                continue
            last = f"{model}: HTTP {response.status_code} {response.text[:160]}"
            break
    sys.exit(f"Gemini TTS failed for every model. Last error: {last}")


def write_chunks(chunks, target):
    payload = b"".join(base64.b64decode(c) for c in chunks)
    if len(payload) < 4096:
        sys.exit(f"audio payload too small ({len(payload)} bytes)")
    target.write_bytes(payload)
    return target


def estimate_timings(turns, total):
    """One continuous take, so split it by spoken weight."""
    weights = [max(10.0, len(str(t.get("text", "")))) for t in turns]
    span = sum(weights) or 1.0
    out, cursor = [], 0.0
    for index, (turn, weight) in enumerate(zip(turns, weights), 1):
        share = total * (weight / span)
        out.append(
            {
                "id": index,
                "speaker": turn["speaker"],
                "stage": turn.get("stage", ""),
                "start": round(cursor, 3),
                "duration": round(share, 3),
                "text": turn["text"],
            }
        )
        cursor += share
    return out


def finish(src, target, total):
    """Phone-mic band limit plus a faint room bed, so it sounds recorded."""
    _ffmpeg(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src),
            "-f", "lavfi", "-t", f"{max(total, 1.0):.3f}",
            "-i", "anoisesrc=color=brown:amplitude=0.004:sample_rate=48000",
            "-filter_complex",
            "[0:a]highpass=f=180,lowpass=f=6800,"
            "equalizer=f=2400:t=q:w=1.2:g=2,"
            "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,"
            "alimiter=limit=0.95[speech];[1:a]volume=1.0[bed];"
            "[speech][bed]amix=inputs=2:normalize=0[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "1",
            "-c:a", "libmp3lame", "-b:a", "192k", str(target),
        ],
    )
    return target


def render_take(turns, target_mp3, timings_path=None):
    workdir = pathlib.Path(tempfile.mkdtemp(prefix="otr-take-"))
    raw = workdir / "take.wav"
    write_chunks(_post(take_body(_models()[0], turns)), raw)
    norm = normalise(raw, workdir / "take-norm.wav")
    total = duration(norm)
    if total < 5:
        sys.exit(f"TTS returned only {total:.1f}s of audio")
    finish(norm, target_mp3, total)
    timings = {"total": round(duration(target_mp3), 3), "segments": estimate_timings(turns, total)}
    if timings_path:
        pathlib.Path(timings_path).write_text(
            json.dumps(timings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return timings


def render_turns(turns, out_dir):
    """Individual WAVs, one call per turn. Slower, but every turn is re-doable."""
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for index, turn in enumerate(turns, 1):
        host = turn["speaker"] if turn["speaker"] in _voices() else "danny"
        target = out / f"{host}_{index:03d}.wav"
        write_chunks(_post(turn_body(_models()[0], turn)), target)
        made.append({"file": target.name, "speaker": host, "duration": round(duration(target), 3)})
    return made
