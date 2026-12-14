// Design tokens for OFF THE RECORD. Everything on screen draws from here so the
// show reads as one system rather than a pile of inline styles.
export const C = {
  ink: "#08090B",
  wall: "#0B0D12",
  wallLit: "#161A22",
  desk: "#0A0C10",
  paper: "#F7F5F2",
  dim: "rgba(247,245,242,0.58)",
  faint: "rgba(247,245,242,0.12)",
  line: "rgba(255,255,255,0.08)",
  accent: "#E8452F",
  danny: "#F0A24A",
  marcus: "#5FA8F5",
};

export const FONT = {
  display: "'Anton', 'Inter', sans-serif",
  text: "'Inter', sans-serif",
};

export const speakerColour = (id) => (id === "b" ? C.marcus : C.danny);
export const speakerName = (id) => (id === "b" ? "MARCUS" : "DANNY");

// Every transition uses the same curve. Linear motion is what makes
// automation look automated.
export const easeOut = (k) => 1 - Math.pow(1 - Math.min(Math.max(k, 0), 1), 3);
export const lerp = (a, b, k) => a + (b - a) * k;

// Camera positions per shot. Scale and x are applied to the whole set.
export const SHOTS = {
  wide: {scale: 1, x: 0},
  two: {scale: 1.14, x: 0},
  singleA: {scale: 1.24, x: 0.1},
  singleB: {scale: 1.24, x: -0.1},
};

export const SHOT_SECONDS_MIN = 2.4;

export function wrapText(text, maxChars) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean);
  const lines = [];
  let line = "";
  for (const word of words) {
    if ((line + " " + word).trim().length > maxChars && line) {
      lines.push(line);
      line = word;
    } else {
      line = (line + " " + word).trim();
    }
  }
  if (line) lines.push(line);
  return lines;
}
