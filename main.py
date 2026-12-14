"""OFF THE RECORD — command line entry point.

    python main.py produce --topic "Are United wasting money?" --no-render
    python main.py research --topic "..."
    python main.py dashboard
"""

import argparse
import json
import subprocess
import sys

from engine import config, episode as episode_mod, orchestrator


def _episode(args):
    return orchestrator.Episode(args.episode or orchestrator.latest_episode_id() or "otr_001", args.topic)


def cmd_research(args):
    run = _episode(args)
    brief = run.do_research(args.stories)
    print(json.dumps(brief, indent=2)[:2000])


def cmd_script(args):
    run = _episode(args)
    brief_path = run.dir / "research" / "brief.json"
    if not brief_path.exists():
        brief = run.do_research(args.stories)
    else:
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
    episode = run.do_script(brief, args.focus)
    print(f"{episode['episode_id']}: {episode['title']} ({len(episode['turns'])} turns)")


def cmd_voice(args):
    run = _episode(args)
    episode = episode_mod.load(run.dir / "script" / "episode.json")
    mp3, timings = run.do_voice(episode, args.format)
    print(f"{mp3} ({timings['total']}s)")


def cmd_render(args):
    run = _episode(args)
    episode = episode_mod.load(run.dir / "script" / "episode.json")
    artefacts = run.do_render(episode)
    for name, path in artefacts.items():
        print(f"{name}: {path}")


def cmd_qc(args):
    run = _episode(args)
    episode = episode_mod.load(run.dir / "script" / "episode.json")
    renders = run.dir / "renders"
    artefacts = None
    if (renders / "landscape.mp4").exists():
        artefacts = {
            "landscape": renders / "landscape.mp4",
            "vertical": renders / "vertical.mp4",
        }
    doc = run.do_qc(episode, artefacts)
    print(json.dumps(doc, indent=2))


def cmd_produce(args):
    run = _episode(args)
    result = run.produce(focus=args.focus, render_video=not args.no_render)
    print(json.dumps(result["qc"], indent=2))
    if result["qc"]["status"] == "failed":
        sys.exit(1)


def cmd_dashboard(_args):
    subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard/app.py"], cwd=config.ROOT)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="off-the-record")
    parser.add_argument("--episode", help="episode id, e.g. otr_001")
    parser.add_argument("--topic", help="football topic or question")
    sub = parser.add_subparsers(dest="command", required=True)

    research_p = sub.add_parser("research", help="collect stories and write the brief")
    research_p.add_argument("--stories", type=int, default=None)
    research_p.set_defaults(func=cmd_research)

    script_p = sub.add_parser("script", help="write the structured episode")
    script_p.add_argument("--focus", default="")
    script_p.add_argument("--stories", type=int, default=None)
    script_p.set_defaults(func=cmd_script)

    voice_p = sub.add_parser("voice", help="render Gemini TTS audio")
    voice_p.add_argument("--format", default="landscape", choices=["landscape", "vertical"])
    voice_p.set_defaults(func=cmd_voice)

    sub.add_parser("render", help="render with Remotion").set_defaults(func=cmd_render)
    sub.add_parser("qc", help="quality control").set_defaults(func=cmd_qc)

    produce_p = sub.add_parser("produce", help="run every stage")
    produce_p.add_argument("--focus", default="")
    produce_p.add_argument("--no-render", action="store_true")
    produce_p.set_defaults(func=cmd_produce)

    sub.add_parser("dashboard", help="launch the Streamlit studio").set_defaults(func=cmd_dashboard)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
