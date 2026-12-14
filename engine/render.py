"""Render stage. Remotion is the renderer and stays the renderer."""

import json
import pathlib
import subprocess

from . import config

REMOTION = config.ROOT / "remotion"


def props_from_episode(episode, fmt="landscape"):
    """The shape debate.jsx expects, built from the episode contract."""
    host_ids = {"danny": "a", "marcus": "b"}
    turns = [
        {
            "speaker": host_ids.get(turn["speaker"], "a"),
            "text": turn["text"],
            "stage": turn.get("stage", ""),
        }
        for turn in episode.get("turns", [])
    ]
    cold = turns[0] if turns else {"speaker": "a", "text": episode.get("title", ""), "stage": ""}
    outro = turns[-1] if turns else {"speaker": "b", "text": "", "stage": ""}
    short = turns[: episode.get("short_turns") or 8] or turns
    script = {
        "brand": episode.get("brand", config.branding()["brand"]),
        "show": config.branding()["tagline"],
        "title": episode.get("title", ""),
        "topic": episode.get("topic", ""),
        "date": episode.get("date", ""),
        "hosts": [
            {"id": "a", "name": "Danny", "style": "firebrand"},
            {"id": "b", "name": "Marcus", "style": "analyst"},
        ],
        "cold_open": cold,
        "turns": turns,
        "outro": outro,
        "short_turns": short,
        "youtube_title": episode.get("youtube_title", ""),
        "short_youtube_title": episode.get("short_youtube_title", ""),
        "thumbnail_text": episode.get("thumbnail_text", ""),
        "comment_question": episode.get("comment_question", ""),
        "sources": episode.get("source_ids", []),
        "ai_assisted": True,
    }
    return {"format": fmt, "script": script}


def write_props(episode, out_dir):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    long_path = out / "debate-props.json"
    short_path = out / "debate-short-props.json"
    long_path.write_text(json.dumps(props_from_episode(episode, "landscape")), encoding="utf-8")
    short_path.write_text(json.dumps(props_from_episode(episode, "vertical")), encoding="utf-8")
    return long_path, short_path


def _run(args):
    result = subprocess.run(args, cwd=REMOTION, capture_output=True, text=True)
    if result.returncode != 0:
        tail = (result.stderr or result.stdout or "")[-2000:]
        raise RuntimeError(f"remotion failed: {' '.join(args)}\n{tail}")
    return result.stdout


def render(composition, props, out_path, settings=None):
    settings = settings or config.settings()
    render_cfg = settings["render"]
    crf = render_cfg["crf_vertical"] if composition.endswith("Short") else render_cfg["crf_landscape"]
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _run([
        "npx", "remotion", "render", "src/index.jsx", composition, str(out_path),
        f"--props={props}", f"--crf={crf}", f"--x264-preset={render_cfg['x264_preset']}",
        "--audio-bitrate=320k", "--jpeg-quality=100",
        "--pixel-format=yuv420p", "--color-space=bt709",
    ])
    return out_path


def still(composition, props, out_path):
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _run([
        "npx", "remotion", "still", "src/index.jsx", composition, str(out_path),
        f"--props={props}", "--image-format=jpeg", "--jpeg-quality=92",
    ])
    return out_path


def render_episode(episode, out_dir, props_dir):
    """Both formats plus thumbnails. Returns the artefacts written."""
    long_props, short_props = write_props(episode, props_dir)
    out = pathlib.Path(out_dir)
    artefacts = {
        "landscape": render("UKSportDebate", long_props, out / "landscape.mp4"),
        "vertical": render("UKSportDebateShort", short_props, out / "vertical.mp4"),
        "thumbnail_landscape": still("UKSportThumbLandscape", long_props, out / "thumb-landscape.jpg"),
        "thumbnail_vertical": still("UKSportThumbVertical", short_props, out / "thumb-vertical.jpg"),
    }
    return {key: str(value) for key, value in artefacts.items()}
