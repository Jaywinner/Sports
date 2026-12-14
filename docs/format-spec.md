# Format spec — OFF THE RECORD (UK NOW SPORT)

The creative contract for the show. Code that disagrees with this file is wrong.

## Premise

A phone left recording on a pub table while two mates argue about sport. The
viewer is eavesdropping on something that was not meant to be published. That
framing is the whole product: it explains the grain, the bad framing, the
muffled audio and the fact that nobody is looking at the camera.

## Hosts

| | Name | Role | Voice default |
|---|---|---|---|
| A | Danny | Firebrand. Loud, fast, no filter, interrupts, laughs at Marcus. | `Puck` |
| B | Marcus | Analyst. Stats, receipts, dry sarcasm, winds Danny up on purpose. | `Charon` |

The comedy is the clash: Danny's rage against Marcus's smug logic. If they agree,
there is no show.

## Episode shape

1. **Cold open** — one line that lands the biggest story and starts a row.
2. **Argument** — 18–26 turns. Escalate, then hit a verdict.
3. **Outro** — settle it, tease tomorrow, ask one comment-baiting question.

Target length: 8–12 minutes long-form; 40–60 seconds for the Short.

## Writing rules

- Real back-and-forth. They react, cut in, disagree. Not two monologues.
- British, natural, working-class edge. No Americanisms, no newsreader tone.
- One host genuinely laughs at the other at least twice per episode.
- Most turns under 45 words.
- Every claim must come from the collected stories. Never invent a transfer,
  score, quote or injury.
- No defamation. Attack decisions, tactics and takes, never accuse a named person
  of a crime or of faking an injury.
- No pile-ons about a person's family, appearance or private life.

## Stage directions

Each turn carries `stage`:

| stage | audio | meaning |
|---|---|---|
| `""` | spoken line | normal |
| `laugh` | laugh clip then line | he's taking the mick |
| `scoff` | short scoff then line | contempt |
| `sigh` | long sigh then line | exasperation |
| `interrupt` | line overlaps previous by 0.35s | talking over |

## Audio

- Two distinct voices, per-turn synthesis.
- Gaps: 0.18s between turns, 0.36s before the outro.
- Interruptions overlap rather than queue.
- Finishing chain: high-pass 180Hz, low-pass 6.8kHz, +2dB at 2.4kHz,
  compressor, limiter. This is the "phone mic" sound. Disable with
  `DEBATE_PHONE_FX=false` only for a clean version.

## Visuals

- Dim room, warm lamp, cold window, table, glasses, two soft silhouettes.
- Handheld drift, slow rotate, occasional autofocus hunt (blur).
- Overlay: blinking REC, `CAM 02`, battery, `REC_0047.MP4`, running timestamp.
- Captions: current line only, large, bottom third, speaker-coloured quotes.
- Speaker plates with live level bars; active host highlighted.
- Grain, scanlines, vignette, brief RGB glitch on speaker changes.
- Shorts: keep captions and plates above the bottom ~300px UI zone.

## Do not

- Show a realistic, identifiable human face. Ever.
- Use real broadcast footage without rights.
- Claim a recording location or date that is untrue.
- Publish without the synthetic-media disclosure.

## Cadence

Two long-form debates and two Shorts per day by default (12:00 and 19:00 UTC).
The growth agent may adjust windows; it must not change the format rules.
