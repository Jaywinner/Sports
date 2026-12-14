# AGENTS.md

UK NOW SPORT is a sports-first, approval-gated video pipeline. GitHub Actions
collects sport RSS, writes a two-host debate, voices it with two Gemini voices,
and renders a "leaked phone footage" debate plus a vertical Short with Remotion.
Netlify hosts the dashboard and serverless API; `server/` provides the same on
Render. Videos live on the `latest`/`archive` GitHub Releases.

This is a fork of `Jaywinner/uk-now-cloud-newsroom`. That build was a single-voice
news bulletin with a "stories + intro + outro" script shape. This build is a
turn-based two-host debate. Do not reintroduce the bulletin shape.

## Commands

```bash
python -m unittest discover -s tests -p 'test_*.py'      # engine
python -m unittest discover -s scripts -p 'test_*.py'    # pipeline scripts
python -m py_compile pipeline/run.py scripts/*.py engine/*.py

# Studio (engine) — this is the production path
python main.py --episode otr_001 --topic "..." produce --no-render
python main.py --episode otr_001 qc
python main.py dashboard

node --check netlify/functions/api.mjs
node --check server/index.mjs && node --check server/store.mjs && node --check shared/research.mjs
node --test server/*.test.mjs

# Pipeline (network required for RSS; writes output/, no API key needed)
python pipeline/run.py

# Debate audio (needs ffmpeg + GEMINI_API_KEY; Gemini TTS only)
python scripts/generate_debate_audio.py

# Remotion
cd remotion && npm ci
npx remotion render src/index.jsx OTRStudio out/uk-sport-landscape.mp4 --props=../output/debate-props.json
npx remotion render src/index.jsx OTRStudioShort out/uk-sport-vertical.mp4 --props=../output/debate-short-props.json
npx remotion still src/index.jsx UKSportThumbLandscape out/thumb.jpg --props=../output/debate-props.json
```

## Data contract (do not break)

`pipeline/run.py` writes:

- `output/script.json` — full debate (landscape)
- `output/script-short.json` — best-bits debate (vertical, uses `short_turns`)
- `output/debate-props.json` / `output/debate-short-props.json` — Remotion props
- `output/narration-segments-{landscape,vertical}.json`

Script shape:

```json
{
  "brand": "UK NOW SPORT", "show": "OFF THE RECORD",
  "title": "...", "topic": "...", "date": "...",
  "hosts": [{"id": "a", "name": "Danny"}, {"id": "b", "name": "Marcus"}],
  "cold_open": {"speaker": "a", "text": "...", "stage": ""},
  "turns": [{"speaker": "a", "text": "...", "stage": "laugh|scoff|sigh|interrupt|"}],
  "outro": {"speaker": "b", "text": "..."},
  "short_turns": [ ...same shape... ],
  "youtube_title": "...", "short_youtube_title": "...",
  "thumbnail_text": "...", "comment_question": "...",
  "sources": [{"title", "url", "source"}], "ai_assisted": true
}
```

`scripts/generate_debate_audio.py` writes
`remotion/public/narration-{format}.mp3` and
`remotion/public/narration-timings-{format}.json` with
`{format, provider, total, segments:[{kind, speaker, stage, start, duration, text}]}`.
Remotion uses these timings verbatim; the word-count estimate is only a fallback.

## Conventions

- **Audio is per-turn, not multi-speaker.** Per-turn TTS gives exact durations
  for caption sync. Cross-talk is simulated with negative gaps on `interrupt`
  turns. Do not switch to a single multi-speaker call without solving timings.
- **Non-verbal clips** (`laugh`, `scoff`, `sigh`) are separate TTS calls placed
  just before the turn, in the speaker's own voice. Edge fallback skips them.
- **The visual scene is procedural** (`Room` in `remotion/src/debate.jsx`). Keep
  faces out of frame: silhouettes, backs of heads, foreground shoulder. Never
  render a realistic identifiable face.
- **Keep the `AI-ASSISTED`/synthetic-media disclosure.** `upload_youtube.py`
  sets `status.containsSyntheticMedia`; the channel description says AI assists.
- **Sport mix, not football-only.** `pick()` caps football so other sports get a
  slot. Keep that unless a focus is explicitly football.
- **No invented facts.** The debate prompt forbids inventing transfers, scores,
  quotes or injuries. Keep that constraint in any prompt edit.
- **No defamation.** Hosts attack decisions and takes, never accuse a named
  person of a crime or faking injury. This is the biggest legal risk in the
  format; keep the guardrail.
- Video filenames are `uk-sport-{landscape,vertical}.mp4`, thumbnails
  `uk-sport-thumbnail-{landscape,vertical}.jpg`, metadata
  `uk-sport-metadata-<run_id>.json`. `scripts/update_newsroom.py` and `daily.yml`
  depend on these names.
- `frontend/config.js` `REPO` must point at this repository (`Jaywinner/Sports`).
- Never commit `.dev.vars`, `output/`, `remotion/out/`, or generated narration
  audio. `remotion/public/narration-*.mp3` is generated, not source.
- `docs/format-spec.md` is the creative bible for the show; keep it aligned with
  the prompt in `pipeline/run.py` and the styles in `generate_debate_audio.py`.

## Studio engine (added)

`engine/` is the production system; `pipeline/run.py` remains the RSS collector
and Gemini writer that the engine wraps.

- `engine/config.py` — YAML config + env overrides. Voice provider is Gemini and
  the renderer is Remotion; do not swap either.
- `engine/episode.py` — episode contract. `speaker` is authoritative. Validation
  is blocking; `quality()` warnings are editorial and non-blocking.
- `engine/script.py` — `from_writer_script` converts a/b into danny/marcus,
  assigns sections/emotions/visual queries, and re-alternates speakers when the
  model labels every turn with one name.
- `engine/voice.py` — one interactions call per format. `render_turns` gives
  per-turn WAVs for preview.
- `engine/captions.py` — ASS. Never truncate caption text.
- `engine/assets.py` — Pexels/Pixabay, optional. No key means no footage, never
  a failed run.
- `engine/qc.py` — blocking checks before an episode is called ready.

Presenter ids are `danny` and `marcus` everywhere in the engine. Remotion props
still use `a`/`b`, mapped in `engine/render.py`.

## Footage and motion (decisions worth not re-litigating)

- Pexels stopped issuing new API keys, and Internet Archive is mostly YouTube
  mirrors and newsreels, which is a copyright strike waiting to happen.
- Keyless, clean option: Wikimedia Commons (`assets.search_wikimedia`). It is
  thin on football, so it supplements rather than leads.
- The video's motion is therefore built in Remotion (`StadiumBackdrop` in
  `remotion/src/debate.jsx`): pylons, raking beams, drifting crowd, pitch in
  perspective, plus a slow camera push. No footage, no licence risk, no stills.
- `assets.for_timeline` attaches real clips to b-roll scenes when a provider key
  exists; with no key the scenes stay graphic and nothing fails.

## Studio design rules (2026-12)

- Set and type are separate layers. The set never contains a word; all
  typography lives above the camera transform. Painting the topic onto the
  wall looked fine in a wide shot and cropped badly on every push-in.
- No simulated people. Ellipse silhouettes read as clip-art ghosts; two mic
  stations with rim lights carry the same information honestly.
- One accent at a time. The frame is lit by the speaking host's colour; four
  competing accents was the old problem.
- Captions fit, they do not clip. Sizes step down before a line is dropped.
- Vertical is a crop, not a redesign: centre the speaking mic, no zoom, larger
  type, three lines.
- Audio is mastered once, in `engine/voice.master`, and reused everywhere.
  `scripts/generate_debate_audio.py` delegates to it so the two paths cannot
  drift. Target -14 LUFS, -1.5 dBTP; QC enforces it.
