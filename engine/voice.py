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
import re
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
    """Read media duration from ffmpeg itself; ffprobe is not always installed."""
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path)],
        capture_output=True,
        text=True,
    ).stderr
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", out)
    if not match:
        return 0.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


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


CONNECT_TIMEOUT = 15
READ_TIMEOUT = 300
AUDIO_DEADLINE = 20 * 60


def _post(body, attempts=3):
    last = "no attempt"
    started = time.monotonic()
    for model in _models():
        body["model"] = model
        for attempt in range(attempts):
            # A degraded endpoint used to hold the job for its whole hour: the
            # read timeout alone was ten minutes and it was retried per model.
            if time.monotonic() - started > AUDIO_DEADLINE:
                sys.exit(
                    f"Gemini TTS gave no audio within {AUDIO_DEADLINE // 60} minutes. "
                    f"Last error: {last}"
                )
            try:
                response = requests.post(
                    ENDPOINT,
                    headers={"x-goog-api-key": _key(), "Content-Type": "application/json"},
                    json=body,
                    timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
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


TARGET_LUFS = -14.0
TRUE_PEAK = -1.5


def _loudness(src):
    """Measure integrated loudness so the second pass can land on target."""
    result = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
            "-af", f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    blob = result.stderr[result.stderr.rfind("{") : result.stderr.rfind("}") + 1]
    try:
        return json.loads(blob)
    except ValueError:
        return {}


def master(src, target, total):
    """Broadcast dialogue master.

    Clean speech, not a phone call: gentle high-pass, mud cut, presence lift,
    de-ess, light compression, then a two-pass loudness pass to -14 LUFS so the
    upload is the same level as everything else on the platform.
    """
    staged = pathlib.Path(target).with_suffix(".staged.wav")
    _ffmpeg(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src),
            "-f", "lavfi", "-t", f"{max(total, 1.0):.3f}",
            "-i", "anoisesrc=color=brown:amplitude=0.0012:sample_rate=48000",
            "-filter_complex",
            "[0:a]highpass=f=80,"
            "equalizer=f=260:t=q:w=1.0:g=-1.5,"
            "equalizer=f=3000:t=q:w=1.4:g=1.5,"
            "equalizer=f=6500:t=q:w=2.0:g=-2.5,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,"
            "alimiter=limit=0.90:level=disabled[speech];"
            "[1:a]volume=1.0[bed];[speech][bed]amix=inputs=2:normalize=0[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "1",
            "-c:a", "pcm_s16le", str(staged),
        ],
    )

    stats = _loudness(staged)
    if stats:
        loudnorm = (
            f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            "linear=true:print_format=summary"
        )
    else:
        loudnorm = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11"

    _ffmpeg(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(staged), "-af", loudnorm,
            "-ar", "48000", "-ac", "1",
            "-c:a", "pcm_s16le", str(staged.with_suffix(".lp.wav")),
        ],
    )

    # Linear loudnorm under-shoots when it has to respect the true-peak ceiling,
    # so trim the residual rather than shipping a quiet episode.
    trimmed = staged.with_suffix(".lp.wav")
    measured = _integrated(trimmed)
    if measured is not None and abs(measured - TARGET_LUFS) > 0.4:
        gain = TARGET_LUFS - measured
        _ffmpeg(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(trimmed),
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(trimmed.with_suffix(".trim.wav")),
            ],
        )
        trimmed = trimmed.with_suffix(".trim.wav")

    _ffmpeg(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(trimmed), "-ar", "48000", "-ac", "1",
            "-c:a", "libmp3lame", "-b:a", "192k", str(target),
        ],
    )
    for leftover in pathlib.Path(target).parent.glob(f"{pathlib.Path(target).stem}.staged*"):
        leftover.unlink(missing_ok=True)
    for leftover in pathlib.Path(target).parent.glob(f"{pathlib.Path(target).stem}.lp*"):
        leftover.unlink(missing_ok=True)
    return target


def _integrated(path):
    out = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
            "-af", "ebur128=framelog=quiet", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    ).stderr
    match = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", out)
    return float(match.group(1)) if match else None


def render_take(turns, target_mp3, timings_path=None):
    workdir = pathlib.Path(tempfile.mkdtemp(prefix="otr-take-"))
    raw = workdir / "take.wav"
    write_chunks(_post(take_body(_models()[0], turns)), raw)
    norm = normalise(raw, workdir / "take-norm.wav")
    total = duration(norm)
    if total < 5:
        sys.exit(f"TTS returned only {total:.1f}s of audio")
    master(norm, target_mp3, total)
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
