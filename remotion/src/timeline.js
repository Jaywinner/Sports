// Turn-based timeline. Exact TTS timings win; otherwise we estimate from words.
const WORDS_PER_SECOND = 3.4;

function estimateSeconds(text) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean).length;
  return Math.max(0.8, words / WORDS_PER_SECOND);
}

export function buildTimeline(script, fps, timings, audioSeconds) {
  const fallback = [];
  const push = (item, gap) => {
    const last = fallback[fallback.length - 1];
    const start = last ? last.start + last.duration + gap : 0;
    fallback.push({...item, start, duration: estimateSeconds(item.text)});
  };
  if (script?.cold_open?.text) push({...script.cold_open, kind: "cold_open"}, 0);
  for (const turn of script?.turns || []) push({...turn, kind: "turn"}, 0.18);
  if (script?.outro?.text) push({...script.outro, kind: "outro"}, 0.36);

  const source =
    Array.isArray(timings?.segments) && timings.segments.length
      ? timings.segments
      : fallback;

  const segments = source.map((seg) => ({
    kind: seg.kind,
    speaker: seg.speaker === "b" ? "b" : "a",
    stage: seg.stage || "",
    text: seg.text || "",
    start: Number(seg.start) || 0,
    duration: Number(seg.duration) || 0.8,
    startFrame: Math.round((Number(seg.start) || 0) * fps),
    durationFrames: Math.max(1, Math.round((Number(seg.duration) || 0.8) * fps)),
  }));

  const speechEnd = segments.reduce(
    (max, s) => Math.max(max, s.start + s.duration),
    0,
  );
  const audio = Number(audioSeconds) || 0;
  const totalSeconds = Math.max(speechEnd, audio, 3) + 0.6;

  return {
    segments,
    totalSeconds,
    totalFrames: Math.round(totalSeconds * fps),
  };
}

export function activeSegment(segments, seconds) {
  let current = null;
  for (const seg of segments) {
    if (seg.start <= seconds + 0.02) {
      if (!current || seg.start >= current.start) current = seg;
    }
  }
  return current;
}
