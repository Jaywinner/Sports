"""Timeline stage: turn timings in, a scene plan out.

Scenes alternate between the debate layout and b-roll so the video is not one
static shot. B-roll changes every few seconds; the debate returns for the
strongest lines.
"""

from . import config

BROLL_EVERY_SECONDS = 6.0
MIN_SCENE_SECONDS = 3.0

SCENE_TYPES = ("debate", "broll", "tactical", "stat", "verdict")


def _scene_type(turn, index, elapsed):
    section = turn.get("section")
    if section == "verdict" or index == 0:
        return "debate"
    if section in {"evidence", "counter"} and elapsed >= BROLL_EVERY_SECONDS:
        return "tactical"
    if elapsed >= BROLL_EVERY_SECONDS:
        return "broll"
    return "debate"


def build(episode, timings):
    """Returns {'duration': float, 'scenes': [...]} consumed by the renderer."""
    segments = timings.get("segments") or []
    turns = {turn["id"]: turn for turn in episode.get("turns", [])}
    scenes = []
    elapsed = 0.0
    for index, segment in enumerate(segments):
        turn = turns.get(segment.get("id"), {})
        duration = float(segment.get("duration", 0))
        scene = _scene_type(turn, index, elapsed)
        if duration < MIN_SCENE_SECONDS and scenes and scenes[-1]["type"] == "broll":
            scene = "broll"
        scenes.append(
            {
                "index": len(scenes) + 1,
                "type": scene,
                "start": round(float(segment.get("start", elapsed)), 3),
                "duration": round(duration, 3),
                "speaker": segment.get("speaker"),
                "text": segment.get("text", ""),
                "visual_query": turn.get("visual_query", "football stadium at night"),
                "source_ids": turn.get("source_ids", []),
            }
        )
        elapsed += duration
    return {"duration": round(elapsed, 3), "scenes": scenes}


def summary(plan):
    counts = {}
    for scene in plan["scenes"]:
        counts[scene["type"]] = counts.get(scene["type"], 0) + 1
    return {"duration": plan["duration"], "scene_count": len(plan["scenes"]), "by_type": counts}
