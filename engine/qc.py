"""Quality control. Nothing is marked production-ready while a hard check fails."""

import json
import pathlib
import re
import subprocess


def _probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height",
         "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    try:
        return json.loads(out.stdout or "{}")
    except json.JSONDecodeError:
        return {}


def check_video(path, expect_width, expect_height, settings):
    problems, warnings = [], []
    path = pathlib.Path(path)
    if not path.exists():
        return [f"missing file: {path}"], []
    data = _probe(path)
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        problems.append(f"{path.name}: no video stream")
    elif (video.get("width"), video.get("height")) != (expect_width, expect_height):
        problems.append(
            f"{path.name}: {video.get('width')}x{video.get('height')}, expected {expect_width}x{expect_height}"
        )
    if not audio:
        problems.append(f"{path.name}: no audio stream")
    duration = float((data.get("format") or {}).get("duration") or 0)
    qc = settings["qc"]
    if duration < qc["min_duration_seconds"]:
        problems.append(f"{path.name}: {duration:.1f}s is shorter than {qc['min_duration_seconds']}s")
    if duration > qc["max_duration_seconds"]:
        warnings.append(f"{path.name}: {duration:.1f}s is longer than {qc['max_duration_seconds']}s")
    return problems, warnings


def check_episode(episode):
    from . import episode as episode_mod

    problems = episode_mod.validate(episode)
    warnings = episode_mod.quality(episode)
    if not any(turn.get("source_ids") for turn in episode.get("turns", [])):
        warnings.append("no turn cites a source id")
    return problems, warnings


def check_audio(path, settings):
    problems, warnings = [], []
    path = pathlib.Path(path)
    if not path.exists():
        return [f"missing audio: {path}"], []
    result = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "/dev/null"],
        capture_output=True, text=True,
    )
    stderr = result.stderr
    peak = None
    for line in stderr.splitlines():
        if "max_volume:" in line:
            try:
                peak = float(line.split("max_volume:")[1].split("dB")[0].strip())
            except ValueError:
                peak = None
    if peak is None:
        warnings.append(f"{path.name}: could not measure peak level")
    elif peak > settings["qc"]["clip_ceiling_db"]:
        warnings.append(f"{path.name}: peak {peak:.1f} dB is close to clipping")

    # Platforms normalise to -14 LUFS. An episode that arrives well under that
    # plays back quiet next to everything else, which is a delivery fault, not
    # a taste call.
    loudness = _integrated(path)
    target = float(settings["qc"].get("target_lufs", -14.0))
    if loudness is None:
        warnings.append(f"{path.name}: could not measure loudness")
    elif abs(loudness - target) > 1.5:
        problems.append(
            f"{path.name}: integrated loudness {loudness:.1f} LUFS, target {target:.1f}"
        )
    return problems, warnings


def _integrated(path):
    result = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
            "-af", "ebur128=framelog=quiet", "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    match = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", result.stderr)
    return float(match.group(1)) if match else None


def report(episode, checks, path=None):
    problems, warnings = [], []
    for entry in checks:
        problems += entry.get("problems", [])
        warnings += entry.get("warnings", [])
    doc = {
        "episode_id": episode.get("episode_id"),
        "title": episode.get("title"),
        "status": "failed" if problems else ("warnings" if warnings else "passed"),
        "problems": problems,
        "warnings": warnings,
        "checks": checks,
    }
    if path:
        pathlib.Path(path).write_text(
            json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return doc
