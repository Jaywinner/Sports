"""OFF THE RECORD — local production studio.

Every control here calls a real engine function. Nothing is decorative.
Launch with:  python main.py dashboard
"""

import json
import pathlib
import sys

import streamlit as st

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import (  # noqa: E402
    assets, captions, config, episode as episode_mod, orchestrator, render, timeline,
)

st.set_page_config(page_title="OFF THE RECORD", layout="wide")

branding = config.branding()
st.markdown(
    f"<h1 style='margin-bottom:0'>{branding['brand']}</h1>"
    f"<p style='color:{branding['colours']['red']};letter-spacing:.25em;margin-top:0'>"
    f"{branding['tagline']}</p>",
    unsafe_allow_html=True,
)


def episodes():
    root = ROOT / "episodes"
    if not root.exists():
        return []
    return sorted(p.name for p in root.iterdir() if p.is_dir())


def load_episode(episode_id):
    path = ROOT / "episodes" / episode_id / "script" / "episode.json"
    return episode_mod.load(path) if path.exists() else None


def current_episode():
    if st.session_state.get("episode"):
        return st.session_state["episode"]
    return load_episode(choice) if choice in existing else None


with st.sidebar:
    st.header("Studio")
    existing = episodes()
    choice = st.selectbox("Episode", existing or ["(none yet)"])
    new_id = st.text_input("New episode id", value="otr_001")
    topic = st.text_input("Topic (optional)", value="")
    focus = st.text_input("Editorial focus (optional)", value="")
    st.caption("Voice: Gemini TTS · Renderer: Remotion")
    st.json(assets.availability())

tabs = st.tabs(["Dashboard", "New episode", "Script", "Audio", "Visuals", "Render", "Output"])

with tabs[0]:
    cols = st.columns(4)
    total = len(existing)
    states = []
    for episode_id in existing:
        path = ROOT / "episodes" / episode_id / "state.json"
        states.append(json.loads(path.read_text()) if path.exists() else {})
    done = sum(1 for s in states if s.get("stages", {}).get("qc", {}).get("status") == "ok")
    failed = sum(1 for s in states if s.get("stages", {}).get("qc", {}).get("status") == "failed")
    cols[0].metric("Episodes", total)
    cols[1].metric("Completed", done)
    cols[2].metric("Failed QC", failed)
    cols[3].metric("In progress", max(0, total - done - failed))
    if existing:
        st.subheader("Recent")
        for episode_id, state in zip(existing[::-1][:10], states[::-1][:10]):
            stages = state.get("stages", {})
            st.write(
                f"**{episode_id}** — "
                + " · ".join(f"{k}: {v['status']}" for k, v in stages.items())
            )

with tabs[1]:
    st.subheader("Research brief")
    if st.button("Collect stories and write brief"):
        run = orchestrator.Episode(new_id, topic or None)
        brief = run.do_research()
        st.session_state["brief"] = brief
        st.success(f"{len(brief['facts'])} stories collected")
    brief = st.session_state.get("brief")
    if brief:
        st.json(brief)
    if st.button("Write script from brief"):
        if not brief:
            st.error("Collect a brief first.")
        else:
            run = orchestrator.Episode(new_id, topic or None)
            episode = run.do_script(brief, focus)
            st.session_state["episode"] = episode
            st.success(f"{episode['title']} — {len(episode['turns'])} turns")

with tabs[2]:
    episode = current_episode()
    if not episode:
        st.info("No episode loaded yet.")
    else:
        st.write(f"**{episode['title']}**")
        stats = episode_mod.stats(episode)
        st.write(stats)
        for warning in episode_mod.quality(episode):
            st.warning(warning)
        for turn in episode["turns"]:
            colour = config.colour("amber" if turn["speaker"] == "danny" else "blue")
            st.markdown(
                f"<div style='border-left:4px solid {colour};padding-left:10px;margin-bottom:8px'>"
                f"<b>{turn['speaker'].title()}</b> "
                f"<span style='opacity:.6'>{turn.get('section','')} · {turn.get('emotion','')}</span>"
                f"<br>{turn['text']}</div>",
                unsafe_allow_html=True,
            )
        if st.button("Save edited script JSON"):
            path = ROOT / "episodes" / episode["episode_id"] / "script" / "episode.json"
            episode_mod.save(path, episode)
            st.success(f"Saved to {path}")

with tabs[3]:
    episode = current_episode()
    if not episode:
        st.info("Load an episode first.")
    else:
        fmt = st.selectbox("Format", ["landscape", "vertical"])
        if st.button("Render Gemini audio"):
            run = orchestrator.Episode(episode["episode_id"])
            mp3, timings = run.do_voice(episode, fmt)
            st.success(f"{mp3.name} — {timings['total']}s")
            st.audio(str(mp3))
            st.session_state["timings"] = timings
        timings = st.session_state.get("timings")
        if timings:
            st.dataframe(timings["segments"])

with tabs[4]:
    episode = current_episode()
    timings = st.session_state.get("timings")
    if not (episode and timings):
        st.info("Render audio first.")
    else:
        plan = timeline.build(episode, timings)
        st.write(timeline.summary(plan))
        if st.button("Find footage for b-roll scenes"):
            plan = assets.for_timeline(plan)
            st.session_state["plan"] = plan
        plan = st.session_state.get("plan", plan)
        st.dataframe(plan["scenes"])
        if st.button("Write captions"):
            size = config.settings()["video"]["landscape"]
            path = ROOT / "episodes" / episode["episode_id"] / "subtitles" / "captions-landscape.ass"
            captions.save(timings, path, width=size["width"], height=size["height"])
            st.success(f"Wrote {path}")

with tabs[5]:
    episode = current_episode()
    if not episode:
        st.info("Load an episode first.")
    else:
        st.write("Renderer: Remotion (UKSportDebate / UKSportDebateShort)")
        if st.button("Render video"):
            run = orchestrator.Episode(episode["episode_id"])
            with st.spinner("Rendering…"):
                artefacts = run.do_render(episode)
            st.success("Rendered")
            st.json(artefacts)
            for name in ("landscape", "vertical"):
                path = pathlib.Path(artefacts[name])
                if path.exists():
                    st.video(str(path))

with tabs[6]:
    episode = current_episode()
    if not episode:
        st.info("Load an episode first.")
    else:
        if st.button("Run quality control"):
            run = orchestrator.Episode(episode["episode_id"])
            renders = run.dir / "renders"
            artefacts = None
            if (renders / "landscape.mp4").exists():
                artefacts = {
                    "landscape": renders / "landscape.mp4",
                    "vertical": renders / "vertical.mp4",
                }
            doc = run.do_qc(episode, artefacts)
            st.json(doc)
            if doc["status"] == "failed":
                st.error("QC failed: do not publish.")
            elif doc["status"] == "warnings":
                st.warning("QC passed with warnings.")
            else:
                st.success("QC passed.")
