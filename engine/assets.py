"""Asset stage: licensed stock footage, optional by design.

Pexels and Pixabay both work without a key being present: the engine records
that it had no provider and carries on, so a missing key never breaks a render.
Every download writes a licence record next to the cache.
"""

import datetime
import hashlib
import re
import json
import pathlib

import requests

from . import config

PEXELS_SEARCH = "https://api.pexels.com/videos/search"
PIXABAY_SEARCH = "https://pixabay.com/api/videos/"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "OFFTHERECORDStudio/1.0 (+https://github.com/Jaywinner/Sports)"


def cache_dir():
    path = config.ROOT / config.settings()["assets"]["cache_dir"]
    path.mkdir(parents=True, exist_ok=True)
    return path


def licence_path():
    path = config.ROOT / "assets" / "licences"
    path.mkdir(parents=True, exist_ok=True)
    return path / "footage.json"


def record(entry):
    path = licence_path()
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    existing.append(entry)
    path.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def search_pexels(query, key, per_page=5, min_width=1280):
    response = requests.get(
        PEXELS_SEARCH,
        headers={"Authorization": key},
        params={"query": query, "per_page": per_page, "orientation": "landscape"},
        timeout=30,
    )
    if response.status_code >= 400:
        return []
    out = []
    for video in response.json().get("videos", []):
        files = [f for f in video.get("video_files", []) if (f.get("width") or 0) >= min_width]
        if not files:
            continue
        best = sorted(files, key=lambda f: -(f.get("width") or 0))[0]
        out.append(
            {
                "provider": "pexels",
                "id": video.get("id"),
                "url": best.get("link"),
                "width": best.get("width"),
                "height": best.get("height"),
                "creator": (video.get("user") or {}).get("name", ""),
                "page": video.get("url", ""),
                "query": query,
            }
        )
    return out


def search_pixabay(query, key, per_page=5, min_width=1280):
    response = requests.get(
        PIXABAY_SEARCH,
        params={"key": key, "q": query, "per_page": per_page, "video_type": "film"},
        timeout=30,
    )
    if response.status_code >= 400:
        return []
    out = []
    for hit in response.json().get("hits", []):
        videos = hit.get("videos") or {}
        best = videos.get("large") or videos.get("medium") or {}
        if (best.get("width") or 0) < min_width:
            continue
        out.append(
            {
                "provider": "pixabay",
                "id": hit.get("id"),
                "url": best.get("url"),
                "width": best.get("width"),
                "height": best.get("height"),
                "creator": hit.get("user", ""),
                "page": hit.get("pageURL", ""),
                "query": query,
            }
        )
    return out


def _strip_html(value):
    return re.sub(r"<[^>]+>", "", str(value or "")).strip()


def search_wikimedia(query, limit=8, min_width=1280):
    """Keyless, licensed footage. Commons has no key and no quota to run out."""
    response = requests.get(
        COMMONS_API,
        headers={"User-Agent": USER_AGENT},
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": f"filetype:video {query}",
            "gsrnamespace": 6,
            "gsrlimit": limit,
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "format": "json",
        },
        timeout=30,
    )
    if response.status_code >= 400:
        return []
    pages = ((response.json().get("query") or {}).get("pages") or {}).values()
    out = []
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        if not str(info.get("mime", "")).startswith("video/"):
            continue
        width = info.get("width") or 0
        if width < min_width:
            continue
        meta = info.get("extmetadata") or {}
        licence = _strip_html((meta.get("LicenseShortName") or {}).get("value")) or "unknown"
        artist = _strip_html((meta.get("Artist") or {}).get("value")) or "unknown"
        out.append(
            {
                "provider": "wikimedia",
                "id": page.get("pageid"),
                "url": info.get("url"),
                "width": width,
                "height": info.get("height"),
                "creator": artist,
                "page": f"https://commons.wikimedia.org/?curid={page.get('pageid')}",
                "query": query,
                "licence": licence,
                "attribution_required": not licence.upper().startswith("CC0"),
            }
        )
    # Prefer the smallest file that still clears the resolution floor: 4K clips
    # are 100MB+ and add nothing once cropped into a 1080p frame.
    out.sort(key=lambda c: c["width"])
    return out[:limit]


def search(query, settings=None):
    settings = settings or config.settings()
    assets = settings["assets"]
    results = []
    if assets.get("wikimedia", True):
        results += search_wikimedia(query, min_width=assets["min_width"])
    if assets.get("pexels_key"):
        results += search_pexels(query, assets["pexels_key"], min_width=assets["min_width"])
    if assets.get("pixabay_key"):
        results += search_pixabay(query, assets["pixabay_key"], min_width=assets["min_width"])
    return results


def download(candidate, settings=None):
    settings = settings or config.settings()
    limit = settings["assets"]["max_download_mb"] * 1024 * 1024
    name = hashlib.sha1(f"{candidate['provider']}:{candidate['id']}".encode()).hexdigest()[:16]
    target = cache_dir() / f"{name}.mp4"
    if target.exists() and target.stat().st_size > 0:
        return target
    with requests.get(candidate["url"], stream=True, timeout=120) as response:
        response.raise_for_status()
        written = 0
        with open(target, "wb") as handle:
            for chunk in response.iter_content(chunk_size=1 << 20):
                written += len(chunk)
                if written > limit:
                    handle.close()
                    target.unlink(missing_ok=True)
                    raise ValueError(f"{candidate['url']} exceeded {limit} bytes")
                handle.write(chunk)
    record(
        {
            "file": target.name,
            "provider": candidate["provider"],
            "provider_id": candidate["id"],
            "creator": candidate.get("creator", ""),
            "source_page": candidate.get("page", ""),
            "query": candidate.get("query", ""),
            "downloaded_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "licence": "Pexels Licence"
            if candidate["provider"] == "pexels"
            else "Pixabay Content Licence",
            "attribution_required": False,
        }
    )
    return target


def attribution_for(candidate):
    if not candidate.get("attribution_required"):
        return ""
    return (
        f"{candidate.get('creator') or 'Unknown'} / Wikimedia Commons "
        f"({candidate.get('licence', 'unknown')})"
    )


def attribution_lines():
    """Credit lines for the video description. Empty when nothing needs credit."""
    path = licence_path()
    if not path.exists():
        return []
    seen, lines = set(), []
    for entry in json.loads(path.read_text(encoding="utf-8")):
        if not entry.get("attribution_required"):
            continue
        line = entry.get("attribution") or ""
        if line and line not in seen:
            seen.add(line)
            lines.append(line)
    return lines


def for_timeline(plan, settings=None):
    """Attach footage to b-roll scenes. No key means the scenes stay graphic."""
    settings = settings or config.settings()
    quota = settings["assets"]["per_episode"]
    used = 0
    for scene in plan["scenes"]:
        if scene["type"] == "debate" or used >= quota:
            scene.setdefault("footage", None)
            continue
        results = search(scene["visual_query"], settings)
        if not results:
            scene["footage"] = None
            continue
        try:
            path = download(results[0], settings)
        except Exception as exc:  # noqa: BLE001 - footage is optional
            print(f"[assets] {scene['visual_query']}: {exc}")
            scene["footage"] = None
            continue
        scene["footage"] = str(path.relative_to(config.ROOT))
        used += 1
    return plan


def availability():
    assets = config.settings()["assets"]
    return {
        "wikimedia": True,
        "pexels": bool(assets.get("pexels_key")),
        "pixabay": bool(assets.get("pixabay_key")),
        "cache": str(config.ROOT / assets["cache_dir"]),
    }
