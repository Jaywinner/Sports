# OFF THE RECORD — Football Debate Studio

A sports-first, approval-gated video system. Every run collects the day's sport,
writes a two-host argument, voices it with two distinct AI voices, and renders a
"leaked phone footage" debate for YouTube plus a vertical Short of the spiciest
exchange. It runs on free GitHub Actions, Netlify or Render.

## The look

The show is a studio, not a mood. A lit back wall falls off to black at the
top, a floor plane sits in perspective, and a desk carries two mic stations.
Whichever mic is speaking gets a rim light in that host's colour; the other
stays cold. Nothing pretends to be a person.

Everything with words on it -- wordmark, topic, segment label, captions,
progress -- is drawn in a screen-space layer above the set. Camera moves
therefore can never crop the typography, which is what broke the earlier
version when the topic was painted onto the wall.

Captions shrink to fit rather than clip: a turn never loses half a sentence.
The vertical Short centres the speaking mic and uses larger type with up to
three lines.

## Audio

One master chain, shared by the studio and the daily pipeline:
high-pass at 80 Hz, a cut at 260 Hz to clear mud, presence at 3 kHz, a de-ess
at 6.5 kHz, light compression, then two-pass loudness to -14 LUFS with a
residual trim and a quiet room bed. QC fails an episode more than 1.5 LU off
target, because a quiet upload is a delivery fault rather than a taste call.

## Two ways to run it

**The studio (recommended).** A modular engine with human approval points:

```bash
pip install -r requirements.txt
cp .env.example .env            # add GEMINI_API_KEY (and PEXELS_API_KEY if you have one)
./run.sh                        # or: python main.py dashboard
```

Or from the command line:

```bash
python main.py --episode otr_001 --topic "Are United wasting money?" produce
python main.py --episode otr_001 qc
```

Stages: research brief → script → Gemini audio → captions → timeline → footage
→ Remotion render → quality control. Each stage records its own state in
`episodes/<id>/state.json`, so a failed render can be retried without
regenerating approved audio.

**The daily pipeline.** `.github/workflows/daily.yml` still runs the original
scheduled job (collect, write, voice, render, publish). `.github/workflows/studio.yml`
runs the engine end to end on demand.

## Layout

```
config/       branding, settings, voices      presenters/  character bible
engine/       research, script, voice, captions, timeline, assets, render, qc
dashboard/    Streamlit studio                tests/       engine + pipeline tests
episodes/     one directory per episode       main.py      CLI entry point
```

Remotion renders the video and Gemini TTS speaks. Neither is replaceable here
by design: the renderer is `engine/render.py`, the voice is `engine/voice.py`,
and both are the only implementations.

## What this does

- `pipeline/run.py` collects free sport RSS, ranks it, and asks Gemini to write a
  **debate**, not a bulletin: Danny (firebrand) versus Marcus (smug analyst), with
  interruptions, laughter and a verdict.
- `engine/voice.py` renders the whole episode in one Gemini TTS call, with each
  turn annotated with speaker and style, so the model handles turn-taking,
  cross-talk and laughter. `scripts/generate_debate_audio.py` is the daily
  pipeline's thin entry point onto the same engine.
- Remotion renders the debate as a handheld, timestamped "leak" with burned-in
  captions and live speaker plates, and cuts every few seconds between the room
  and a moving stadium built entirely in Remotion: sweeping floodlights, a
  drifting crowd, mown grass sliding under the camera. No footage, no licence
  risk, no still frames. No faces, no lip-sync, no uncanny valley.
- A vertical Short is cut from the same script using `short_turns`.
- The dashboard (Netlify or Render) provides login, an approval gate, the
  archive, and a research desk that can force a debate about one story.
- YouTube upload is optional and skips cleanly without OAuth credentials.

## Why "leaked footage" instead of realistic avatars

Realistic lip-synced talking heads need a GPU. This runs on free CPU runners, so
the format is built around what is achievable at zero cost: an overheard argument
in a dim pub, filmed on a phone. The captions and speaker plates carry the
dialogue; the grain, drift, autofocus hunt and REC furniture sell the illusion.

## Architecture

```mermaid
flowchart LR
  A[GitHub Actions<br/>daily.yml] --> B[Pipeline<br/>sport RSS + Gemini debate]
  B --> C[Debate audio<br/>2 voices + laughs]
  C --> D[Remotion<br/>leak + Short]
  D --> E[latest release<br/>MP4 assets]
  B --> F[main branch<br/>frontend/data JSON]
  E --> F
  F --> G[Netlify / Render<br/>dashboard + approvals]
```

```text
.
├── pipeline/            # sport collection + debate script
├── scripts/             # debate audio, upload, growth, approvals
├── remotion/src/        # debate.jsx, timeline.js, index.jsx
├── frontend/            # dashboard, PWA, legal pages, data JSON
├── netlify/functions/   # serverless API (auth, approvals, dispatch)
├── server/              # Render dashboard/API server
├── shared/              # research RSS/article helpers
└── .github/workflows/   # daily production, growth, approvals, CI
```

## Deploy

1. **Netlify.** Import this repository. Netlify reads `netlify.toml` (publishes
   `frontend`, function from `netlify/functions`). Add `ADMIN_TOKEN` under Site
   configuration → Environment variables.
2. **Render (optional).** New → Blueprint → apply `render.yaml`. Set
   `GITHUB_TOKEN` (Actions: write, Contents: read) and copy `ADMIN_TOKEN`.
3. **GitHub secrets.** Add `GEMINI_API_KEY`. Without it the pipeline still writes
   a fallback debate, and audio falls back to Edge voices (no laughter clips).
4. **Run.** Actions → *UK NOW SPORT Daily Debate* → Run workflow. It runs every
   two hours; uploads default to 12:00 and 19:00 UTC.

If you rename or fork the repo, update `REPO` in `frontend/config.js`.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | — | Debate script + TTS |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Script model |
| `GEMINI_TTS_MODEL` | `gemini-2.5-flash-preview-tts` | Voice model |
| `DEBATE_VOICE_A` | `Puck` | Danny's voice |
| `DEBATE_VOICE_B` | `Charon` | Marcus's voice |
| `DEBATE_TURN_GAP` | `0.18` | Silence between turns (s) |
| `DEBATE_INTERRUPT_OVERLAP` | `0.35` | Overlap on `interrupt` turns (s) |
| `DEBATE_PHONE_FX` | `true` | Phone-mic EQ + compression |
| `UKSPORT_MAX_AGE_HOURS` | `30` | Story freshness window |
| `YOUTUBE_PRIVACY_STATUS` | `public` | Upload privacy |

Edit the hosts in `pipeline/run.py` (`HOSTS`) and the voice personas in
`scripts/generate_debate_audio.py` (`STYLE`) to change the characters.

## Local run

```bash
pip install -r pipeline/requirements.txt
python pipeline/run.py                 # needs network for RSS
python scripts/generate_debate_audio.py # needs ffmpeg + GEMINI_API_KEY (Gemini TTS only)
cd remotion && npm ci
npx remotion render src/index.jsx OTRStudio out/debate.mp4 --props=../output/debate-props.json
```

## Limitations

- Gemini free tier rate-limits TTS; the pipeline spaces calls with
  `GEMINI_TTS_DELAY` and will fail the run rather than publish a silent video.
- Edge fallback has no laughter or emotion control.
- The visual scene is procedural, not real footage. If you later have licensed
  or self-shot footage, replace `Room` in `remotion/src/debate.jsx`.
- AI-generated realistic faces of real pundits are a defamation and likeness
  risk. The format deliberately avoids faces. See `docs/youtube-compliance.md`.
