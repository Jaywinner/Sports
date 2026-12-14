"""Orchestrator: one episode, end to end, with state after every stage.

Each stage records success or failure in state.json so a failed render can be
retried without regenerating approved audio or footage.
"""

import datetime
import json
import pathlib

from . import assets, captions, config, episode as episode_mod, qc, render, research, script, timeline, voice

STAGES = ("research", "script", "voice", "captions", "timeline", "assets", "render", "qc")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


class Episode:
    def __init__(self, episode_id, topic=None):
        self.id = episode_id
        self.dir = config.episode_dir(episode_id)
        self.state_path = self.dir / "state.json"
        self.state = (
            json.loads(self.state_path.read_text(encoding="utf-8"))
            if self.state_path.exists()
            else {"episode_id": episode_id, "created_at": _now(), "stages": {}}
        )
        self.topic = topic

    def mark(self, stage, status, detail=None):
        self.state["stages"][stage] = {"status": status, "at": _now(), "detail": detail or {}}
        self.state["updated_at"] = _now()
        self.state_path.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def done(self, stage):
        return self.state["stages"].get(stage, {}).get("status") == "ok"

    # ---- stages -------------------------------------------------------
    def do_research(self, max_stories=None):
        stories = research.collect(max_stories)
        if not stories:
            raise SystemExit("No stories collected; refusing to build an empty episode.")
        brief = research.brief(stories, topic=self.topic)
        path = research.save(brief, self.dir)
        self.mark("research", "ok", {"stories": len(stories), "brief": str(path)})
        return brief

    def do_script(self, brief, focus=""):
        episode, source = script.write(brief, focus=focus, episode_id=self.id)
        path = self.dir / "script" / "episode.json"
        episode_mod.save(path, episode)
        self.mark("script", "ok", {"source": source, "path": str(path), **episode_mod.stats(episode)})
        return episode

    def do_voice(self, episode, fmt="landscape"):
        turns = [
            {"speaker": t["speaker"], "text": t["text"], "stage": t.get("stage", "")}
            for t in episode["turns"]
        ]
        audio_dir = self.dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        mp3 = audio_dir / f"narration-{fmt}.mp3"
        timings_path = audio_dir / f"timings-{fmt}.json"
        timings = voice.render_take(turns, mp3, timings_path)
        self.mark("voice", "ok", {"audio": str(mp3), "seconds": timings["total"]})
        return mp3, timings

    def do_captions(self, episode, timings, fmt="landscape"):
        size = config.settings()["video"][fmt]
        path = self.dir / "subtitles" / f"captions-{fmt}.ass"
        captions.save(timings, path, width=size["width"], height=size["height"])
        self.mark("captions", "ok", {"path": str(path)})
        return path

    def do_timeline(self, episode, timings):
        plan = timeline.build(episode, timings)
        plan = assets.for_timeline(plan)
        path = self.dir / "timeline" / "plan.json"
        path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
        self.mark("timeline", "ok", timeline.summary(plan))
        return plan

    def do_render(self, episode):
        artefacts = render.render_episode(episode, self.dir / "renders", config.ROOT / "output")
        self.mark("render", "ok", artefacts)
        return artefacts

    def do_qc(self, episode, artefacts=None):
        settings = config.settings()
        checks = []
        problems, warnings = qc.check_episode(episode)
        checks.append({"name": "episode", "problems": problems, "warnings": warnings})
        if artefacts:
            video = settings["video"]["landscape"]
            problems, warnings = qc.check_video(
                artefacts["landscape"], video["width"], video["height"], settings
            )
            checks.append({"name": "landscape", "problems": problems, "warnings": warnings})
            vertical = settings["video"]["vertical"]
            problems, warnings = qc.check_video(
                artefacts["vertical"], vertical["width"], vertical["height"], settings
            )
            checks.append({"name": "vertical", "problems": problems, "warnings": warnings})
        path = self.dir / "metadata" / "qc-report.json"
        doc = qc.report(episode, checks, path)
        self.mark("qc", doc["status"], {"path": str(path)})
        return doc

    # ---- full run -----------------------------------------------------
    def produce(self, focus="", render_video=True):
        brief = self.do_research()
        episode = self.do_script(brief, focus)
        _, timings = self.do_voice(episode)
        self.do_captions(episode, timings)
        self.do_timeline(episode, timings)
        artefacts = self.do_render(episode) if render_video else None
        doc = self.do_qc(episode, artefacts)
        return {"episode": episode, "timings": timings, "artefacts": artefacts, "qc": doc}


def latest_episode_id():
    root = config.ROOT / "episodes"
    if not root.exists():
        return None
    ids = sorted(p.name for p in root.iterdir() if p.is_dir())
    return ids[-1] if ids else None
