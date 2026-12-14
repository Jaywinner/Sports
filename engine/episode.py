"""Structured episode data: schema, validation and script quality checks.

The speaker field is authoritative. Nothing downstream is allowed to guess who
is talking, which is exactly the bug that produced 20 turns of one host arguing
with himself.
"""

import json
import re

REQUIRED_TURN_FIELDS = ("id", "speaker", "text")
SECTIONS = {
    "hook", "intro", "question", "argument", "counter", "evidence",
    "escalation", "humour", "twist", "verdict", "outro",
}
EMOTIONS = {
    "neutral", "sarcastic", "dry", "angry", "amused", "excited",
    "frustrated", "serious", "warm", "incredulous",
}
STAGES = {"", "laugh", "scoff", "sigh", "interrupt"}


def load(path):
    return json.loads(open(path, encoding="utf-8").read())


def save(path, episode):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(episode, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def validate(episode, presenters=("danny", "marcus")):
    """Structural validation. Returns a list of errors; empty means valid."""
    errors = []
    if not isinstance(episode, dict):
        return ["episode is not an object"]

    for field in ("episode_id", "title", "format", "presenters", "turns"):
        if not episode.get(field):
            errors.append(f"missing field: {field}")
    if errors:
        return errors

    if episode["format"] not in {"long", "short"}:
        errors.append(f"format must be long or short, got {episode['format']!r}")

    declared = episode.get("presenters") or []
    for name in declared:
        if name not in presenters:
            errors.append(f"unknown presenter: {name}")

    turns = episode.get("turns")
    if not isinstance(turns, list) or not turns:
        return errors + ["turns must be a non-empty list"]

    seen = set()
    for index, turn in enumerate(turns):
        if not isinstance(turn, dict):
            errors.append(f"turn {index} is not an object")
            continue
        for field in REQUIRED_TURN_FIELDS:
            if not turn.get(field):
                errors.append(f"turn {index} missing {field}")
        turn_id = turn.get("id")
        if turn_id in seen:
            errors.append(f"duplicate turn id: {turn_id}")
        seen.add(turn_id)
        speaker = turn.get("speaker")
        if speaker and speaker not in declared:
            errors.append(f"turn {turn_id} speaker {speaker!r} is not in presenters")
        section = turn.get("section")
        if section and section not in SECTIONS:
            errors.append(f"turn {turn_id} unknown section {section!r}")
        emotion = turn.get("emotion")
        if emotion and emotion not in EMOTIONS:
            errors.append(f"turn {turn_id} unknown emotion {emotion!r}")
        stage = str(turn.get("stage") or "").strip().lower()
        if stage not in STAGES:
            errors.append(f"turn {turn_id} unknown stage {stage!r}")
        if turn.get("source_ids") is None:
            turn["source_ids"] = []

    return errors


def _opening(text):
    words = re.findall(r"[a-z']+", text.lower())
    return " ".join(words[:2])


def quality(episode, max_monologue=4, max_openings=3):
    """Editorial checks. Returns warnings, not errors: humans decide."""
    warnings = []
    turns = episode.get("turns") or []
    if not turns:
        return ["no turns"]

    run, last = 0, None
    longest = 0
    for turn in turns:
        if turn.get("speaker") == last:
            run += 1
            longest = max(longest, run)
        else:
            run, last = 1, turn.get("speaker")
    if longest > max_monologue:
        warnings.append(f"one host speaks {longest} turns in a row")

    openings = {}
    for turn in turns:
        key = _opening(str(turn.get("text", "")))
        openings[key] = openings.get(key, 0) + 1
    repeated = {k: v for k, v in openings.items() if v > max_openings and k}
    if repeated:
        top = sorted(repeated.items(), key=lambda kv: -kv[1])[0]
        warnings.append(f"opening {top[0]!r} used {top[1]} times")

    speakers = {turn.get("speaker") for turn in turns}
    if len(speakers) < 2:
        warnings.append("only one speaker in the whole episode")

    words = sum(len(str(t.get("text", "")).split()) for t in turns)
    if words < 400:
        warnings.append(f"episode is only {words} words; target 850-1200")

    questions = sum(str(t.get("text", "")).count("?") for t in turns)
    if turns and questions / len(turns) > 0.5:
        warnings.append("more than half the turns are questions")

    return warnings


def stats(episode):
    turns = episode.get("turns") or []
    words = sum(len(str(t.get("text", "")).split()) for t in turns)
    per_speaker = {}
    for turn in turns:
        per_speaker[turn.get("speaker")] = per_speaker.get(turn.get("speaker"), 0) + 1
    return {
        "turns": len(turns),
        "words": words,
        "estimated_seconds": round(words / 2.6, 1),
        "turns_per_speaker": per_speaker,
        "interruptions": sum(1 for t in turns if t.get("stage") == "interrupt"),
        "reactions": sum(1 for t in turns if t.get("stage") in {"laugh", "scoff", "sigh"}),
    }
