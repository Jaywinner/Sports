"""Configuration loading. YAML on disk, environment variables on top."""

import os
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
PRESENTERS = ROOT / "presenters"


def _read(path):
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def branding():
    return _read(CONFIG / "branding.yaml")


def settings():
    data = _read(CONFIG / "settings.yaml")
    voice = data.setdefault("voice", {})
    voice["provider"] = os.environ.get("OTR_VOICE_PROVIDER", voice.get("provider", "gemini"))
    assets = data.setdefault("assets", {})
    assets["pexels_key"] = os.environ.get("PEXELS_API_KEY", "").strip()
    assets["pixabay_key"] = os.environ.get("PIXABAY_API_KEY", "").strip()
    return data


def voices():
    return _read(CONFIG / "voices.yaml")


def presenter(presenter_id):
    path = PRESENTERS / f"{presenter_id}.yaml"
    if not path.exists():
        raise KeyError(f"unknown presenter: {presenter_id}")
    return _read(path)


def presenters():
    return {p.stem: _read(p) for p in sorted(PRESENTERS.glob("*.yaml"))}


def colour(token):
    """Resolve a palette token such as 'amber' to a hex value."""
    palette = branding().get("colours", {})
    return palette.get(token, token)


def episode_dir(episode_id):
    path = ROOT / "episodes" / episode_id
    for sub in ("research", "script", "audio", "footage", "subtitles", "timeline", "renders", "metadata"):
        (path / sub).mkdir(parents=True, exist_ok=True)
    return path


def env(key, default=None):
    value = os.environ.get(key)
    return value if value not in (None, "") else default
