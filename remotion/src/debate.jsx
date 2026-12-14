import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {activeSegment} from "./timeline";

const RED = "#e11d2e";
const PAPER = "#f5efe6";
const SODIUM = "#ffb066";
const PHONE = "#8fbcff";
const INK = "#0a0908";

const HOST_COLOR = {a: SODIUM, b: PHONE};

const fontStyle = {
  fontFamily:
    "'Inter','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif",
};

function FontLoader() {
  return (
    <style>{`
      @font-face {
        font-family: 'Inter';
        src: url(${staticFile("fonts/InterVariable.woff2")}) format('woff2');
        font-weight: 100 900;
        font-display: block;
      }
    `}</style>
  );
}

const grainSvg =
  "<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'>" +
  "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.8' " +
  "numOctaves='3' stitchTiles='stitch'/>" +
  "<feColorMatrix type='saturate' values='0'/></filter>" +
  "<rect width='100%' height='100%' filter='url(%23n)' opacity='0.6'/></svg>";
const grainUrl = `url("data:image/svg+xml;utf8,${encodeURIComponent(grainSvg)}")`;

function hostName(script, id) {
  const host = (script?.hosts || []).find((h) => h.id === id);
  return host ? host.name : id === "a" ? "Danny" : "Marcus";
}

// A dim room, filmed badly. Everything is deliberately soft, warm and grainy so
// it reads as a phone propped up in a pub corner rather than a studio set.
function Room({frame, width, height, vertical}) {
  const sway = Math.sin(frame / 64) * 4;
  const lampFlicker = 0.9 + 0.1 * Math.sin(frame / 9) + 0.04 * Math.sin(frame / 3.1);

  return (
    <AbsoluteFill style={{backgroundColor: INK}}>
      {/* back wall */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(120% 90% at 30% 20%, #241a12 0%, #150f0b 42%, #080605 100%)",
        }}
      />

      {/* window with blinds, cold street light */}
      <div
        style={{
          position: "absolute",
          left: vertical ? "54%" : "60%",
          top: "10%",
          width: vertical ? "42%" : "26%",
          height: vertical ? "24%" : "34%",
          background:
            "linear-gradient(180deg, rgba(150,180,230,0.55), rgba(90,120,170,0.22))",
          backgroundImage:
            "repeating-linear-gradient(0deg, rgba(10,12,18,0.85) 0px, rgba(10,12,18,0.85) 9px, rgba(170,200,245,0.55) 9px, rgba(170,200,245,0.55) 16px)",
          filter: "blur(2.5px)",
          opacity: 0.32,
          transform: `translateX(${sway}px)`,
          boxShadow: "0 0 90px 30px rgba(120,160,220,0.12)",
        }}
      />

      {/* warm lamp glow, upper left */}
      <div
        style={{
          position: "absolute",
          left: vertical ? "6%" : "12%",
          top: "8%",
          width: vertical ? "34%" : "20%",
          height: vertical ? "16%" : "22%",
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(255,190,120,0.85) 0%, rgba(255,150,60,0.25) 45%, transparent 72%)",
          filter: "blur(26px)",
          opacity: 0.55 * lampFlicker,
        }}
      />

      {/* two out-of-focus figures across the table */}
      <div
        style={{
          position: "absolute",
          left: "6%",
          bottom: "34%",
          width: "36%",
          height: vertical ? "34%" : "46%",
          borderRadius: "46% 46% 0 0",
          background: "linear-gradient(180deg,#2a2018,#100b08)",
          filter: "blur(22px)",
          opacity: 0.95,
          transform: `translateX(${sway}px) rotate(-2deg)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          right: "6%",
          bottom: "36%",
          width: "34%",
          height: vertical ? "30%" : "42%",
          borderRadius: "46% 46% 0 0",
          background: "linear-gradient(180deg,#1d2530,#0a0d12)",
          filter: "blur(20px)",
          opacity: 0.9,
          transform: `translateX(${-sway}px) rotate(2deg)`,
        }}
      />

      {/* table surface catching the lamp */}
      <div
        style={{
          position: "absolute",
          left: "-6%",
          right: "-6%",
          bottom: 0,
          height: vertical ? "26%" : "30%",
          background:
            "linear-gradient(180deg, rgba(255,170,90,0.20) 0%, rgba(60,34,18,0.55) 22%, rgba(0,0,0,0.92) 70%)",
          transform: "skewY(-1.5deg)",
        }}
      />

      {/* glasses on the table */}
      {[
        {x: "30%", y: "18%", r: 26},
        {x: "46%", y: "26%", r: 20},
        {x: "66%", y: "20%", r: 24},
      ].map((g, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: g.x,
            bottom: g.y,
            width: g.r * 2,
            height: g.r * 2.6,
            borderRadius: "38% 38% 46% 46%",
            background:
              "linear-gradient(180deg, rgba(255,210,150,0.30), rgba(120,70,30,0.18) 60%, rgba(0,0,0,0.5))",
            border: "1px solid rgba(255,220,170,0.22)",
            filter: "blur(1.2px)",
            opacity: 0.8,
          }}
        />
      ))}

      {/* foreground shoulder of whoever is holding the phone */}
      <div
        style={{
          position: "absolute",
          left: "-14%",
          bottom: "-16%",
          width: "46%",
          height: "40%",
          borderRadius: "50% 50% 0 0",
          background: "#050403",
          filter: "blur(30px)",
          opacity: 0.95,
          transform: `translate(${sway * 1.5}px, ${Math.sin(frame / 51) * 5}px)`,
        }}
      />

      {/* soft bokeh lights */}
      {[
        {x: 0.2, y: 0.26, r: 0.3, c: "#ffb066", s: 0.8},
        {x: 0.82, y: 0.2, r: 0.22, c: "#9fc4ff", s: 1.1},
        {x: 0.62, y: 0.44, r: 0.16, c: "#ff8a4d", s: 1.6},
      ].map((o, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: `${o.x * 100}%`,
            top: `${o.y * 100}%`,
            width: Math.max(width, height) * o.r,
            height: Math.max(width, height) * o.r,
            marginLeft: -Math.max(width, height) * o.r * 0.5,
            marginTop: -Math.max(width, height) * o.r * 0.5,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${o.c} 0%, transparent 66%)`,
            filter: `blur(${70 * o.s}px)`,
            opacity: 0.3,
          }}
        />
      ))}
    </AbsoluteFill>
  );
}


// A moving stadium at night: pylons flare, the crowd drifts, mown grass slides
// under the camera. Built in Remotion so it needs no footage and carries no
// licence risk, but the frame is never still.
function StadiumBackdrop({frame, width, height, tint}) {
  const t = frame / 30;
  const crowdScroll = (t * 14) % 100;
  const pitchScroll = (t * 8) % 160;
  const flare = 0.82 + 0.18 * Math.sin(t / 3.2);

  return (
    <AbsoluteFill style={{backgroundColor: "#04060a", overflow: "hidden"}}>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg,#04060c 0%,#0b1524 46%,#0a1a12 68%,#06100a 100%)",
        }}
      />

      {/* floodlight beams raking down from the pylons */}
      {[0, 1, 2, 3].map((i) => {
        const x = [10, 33, 67, 90][i];
        const sway = Math.sin(t / 5 + i) * 7;
        return (
          <div
            key={`beam-${i}`}
            style={{
              position: "absolute",
              top: "-12%",
              left: `${x}%`,
              width: width * 0.42,
              height: height * 1.35,
              marginLeft: -width * 0.21,
              transform: `rotate(${(i - 1.5) * 9 + sway}deg)`,
              background: `conic-gradient(from 168deg at 50% 0%, transparent 0deg, ${tint}66 5deg, transparent 16deg)`,
              filter: "blur(22px)",
              opacity: 0.65,
            }}
          />
        );
      })}

      {/* pylon heads */}
      {[0, 1, 2, 3].map((i) => {
        const x = [10, 33, 67, 90][i];
        return (
          <div
            key={`pylon-${i}`}
            style={{
              position: "absolute",
              top: "12%",
              left: `${x}%`,
              width: width * 0.055,
              height: width * 0.02,
              marginLeft: -width * 0.0275,
              borderRadius: 4,
              background:
                "linear-gradient(180deg, rgba(255,255,255,1), rgba(255,246,214,0.5))",
              boxShadow: `0 0 60px 14px ${tint}55, 0 0 140px 40px rgba(255,255,255,0.12)`,
              filter: "blur(1.5px)",
              opacity: flare,
            }}
          />
        );
      })}

      {/* upper stand: tier lines and a drifting crowd */}
      <div
        style={{
          position: "absolute",
          left: "-4%",
          right: "-4%",
          top: "26%",
          height: "26%",
          background:
            "linear-gradient(180deg, rgba(12,18,30,0.96), rgba(6,10,16,0.99))",
          borderTop: "1px solid rgba(255,255,255,0.06)",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage:
              "repeating-linear-gradient(0deg, rgba(255,255,255,0.05) 0px, rgba(255,255,255,0.05) 1px, transparent 1px, transparent 26px)",
            opacity: 0.7,
          }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage:
              "radial-gradient(circle at 50% 50%, rgba(255,244,214,0.55) 1.6px, transparent 2.4px)",
            backgroundSize: "19px 15px",
            backgroundPosition: `${crowdScroll}px ${Math.sin(t / 7) * 3}px`,
            opacity: 0.22,
          }}
        />
      </div>

      {/* pitch in perspective: stripes, touchline, centre circle */}
      <div
        style={{
          position: "absolute",
          left: "-12%",
          right: "-12%",
          bottom: 0,
          height: "50%",
          backgroundColor: "#0f2a19",
          backgroundImage:
            "repeating-linear-gradient(90deg, rgba(255,255,255,0.055) 0px, rgba(255,255,255,0.055) 78px, transparent 78px, transparent 156px)",
          backgroundPosition: `${pitchScroll}px 0`,
          transform: "perspective(760px) rotateX(60deg)",
          transformOrigin: "top center",
          filter: "blur(0.6px) brightness(0.92)",
        }}
      >
        <div
          style={{
            position: "absolute",
            left: "8%",
            right: "8%",
            top: "14%",
            bottom: "6%",
            border: "3px solid rgba(255,255,255,0.22)",
            borderRadius: 4,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: "64%",
            width: "26%",
            height: "40%",
            marginLeft: "-13%",
            marginTop: "-20%",
            border: "3px solid rgba(255,255,255,0.20)",
            borderRadius: "50%",
          }}
        />
      </div>

      {/* haze catching the lights */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(55% 34% at ${32 + Math.sin(t / 9) * 8}% 30%, ${tint}33 0%, transparent 72%)`,
        }}
      />
    </AbsoluteFill>
  );
}

function Grain({frame}) {
  const x = Math.floor(random(`gx${frame}`) * 320);
  const y = Math.floor(random(`gy${frame}`) * 320);
  return (
    <AbsoluteFill
      style={{
        backgroundImage: grainUrl,
        backgroundPosition: `${x}px ${y}px`,
        opacity: 0.22,
        mixBlendMode: "overlay",
        pointerEvents: "none",
      }}
    />
  );
}

function Vignette() {
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 50% 46%, transparent 38%, rgba(0,0,0,0.5) 76%, rgba(0,0,0,0.92) 100%)",
        pointerEvents: "none",
      }}
    />
  );
}

function Scanlines() {
  return (
    <AbsoluteFill
      style={{
        backgroundImage:
          "repeating-linear-gradient(0deg, rgba(0,0,0,0.20) 0px, rgba(0,0,0,0.20) 1px, transparent 1px, transparent 3px)",
        opacity: 0.45,
        pointerEvents: "none",
      }}
    />
  );
}

function RecHUD({frame, fps, vertical, seconds}) {
  const blink = Math.floor(frame / (fps * 0.6)) % 2 === 0;
  const total = Math.max(0, Math.floor(seconds));
  const hh = String(Math.floor(total / 3600)).padStart(2, "0");
  const mm = String(Math.floor((total % 3600) / 60)).padStart(2, "0");
  const ss = String(total % 60).padStart(2, "0");
  const battery = Math.max(6, 21 - Math.floor((frame / fps) / 300));
  const pad = vertical ? 48 : 54;
  const size = vertical ? 30 : 22;
  const textShadow = "0 1px 4px rgba(0,0,0,0.95)";

  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      <div
        style={{
          position: "absolute",
          top: pad,
          left: pad,
          display: "flex",
          alignItems: "center",
          gap: 12,
          color: PAPER,
          fontSize: size,
          letterSpacing: 2,
          fontWeight: 700,
          textShadow,
          ...fontStyle,
        }}
      >
        <span
          style={{
            width: size * 0.7,
            height: size * 0.7,
            borderRadius: "50%",
            background: blink ? RED : "#5a0d13",
            boxShadow: blink ? `0 0 16px ${RED}` : "none",
          }}
        />
        REC
      </div>
      <div
        style={{
          position: "absolute",
          top: pad,
          right: pad,
          display: "flex",
          alignItems: "center",
          gap: 14,
          color: PAPER,
          fontSize: size,
          letterSpacing: 2,
          fontWeight: 700,
          textShadow,
          ...fontStyle,
        }}
      >
        <span style={{opacity: 0.85}}>CAM 02</span>
        <span style={{opacity: 0.6}}>{battery}%</span>
      </div>

      {vertical ? (
        <>
          <div
            style={{
              position: "absolute",
              top: pad + size * 1.6,
              left: pad,
              color: PAPER,
              fontSize: size * 0.7,
              letterSpacing: 1.5,
              opacity: 0.4,
              ...fontStyle,
            }}
          >
            REC_0047.MP4
          </div>
          <div
            style={{
              position: "absolute",
              top: pad + size * 1.6,
              right: pad,
              color: PAPER,
              fontSize: size * 0.85,
              fontVariantNumeric: "tabular-nums",
              letterSpacing: 3,
              opacity: 0.7,
              textShadow,
              ...fontStyle,
            }}
          >
            {hh}:{mm}:{ss}
          </div>
        </>
      ) : (
        <>
          <div
            style={{
              position: "absolute",
              bottom: pad,
              right: pad,
              color: PAPER,
              fontSize: size * 1.05,
              fontVariantNumeric: "tabular-nums",
              letterSpacing: 3,
              opacity: 0.8,
              textShadow,
              ...fontStyle,
            }}
          >
            {hh}:{mm}:{ss}
          </div>
          <div
            style={{
              position: "absolute",
              bottom: pad,
              left: pad,
              color: PAPER,
              fontSize: size * 0.8,
              letterSpacing: 1.5,
              opacity: 0.4,
              ...fontStyle,
            }}
          >
            REC_0047.MP4
          </div>
        </>
      )}
    </AbsoluteFill>
  );
}

function SpeakerPlate({script, id, active, frame, vertical}) {
  const color = HOST_COLOR[id];
  const level = active
    ? 0.35 + 0.65 * Math.abs(Math.sin(frame / 3.2 + (id === "a" ? 0 : 2)))
    : 0.12;
  const bars = vertical ? 5 : 7;
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 12,
        padding: vertical ? "10px 20px" : "8px 16px",
        borderRadius: 999,
        background: active ? "rgba(10,8,6,0.78)" : "rgba(10,8,6,0.45)",
        border: `1px solid ${active ? color : "rgba(255,255,255,0.12)"}`,
        boxShadow: active ? `0 0 26px ${color}55` : "none",
        opacity: active ? 1 : 0.5,
      }}
    >
      <span
        style={{
          color: active ? color : PAPER,
          fontWeight: 800,
          letterSpacing: 2,
          fontSize: vertical ? 28 : 22,
          ...fontStyle,
        }}
      >
        {hostName(script, id).toUpperCase()}
      </span>
      <span style={{display: "flex", alignItems: "flex-end", gap: 3, height: 22}}>
        {Array.from({length: bars}).map((_, i) => {
          const h =
            4 +
            level *
              18 *
              Math.abs(Math.sin(frame / 4 + i * 1.3 + (id === "a" ? 0 : 1.7)));
          return (
            <span
              key={i}
              style={{
                width: 3,
                height: h,
                borderRadius: 2,
                background: active ? color : "rgba(255,255,255,0.3)",
              }}
            />
          );
        })}
      </span>
    </div>
  );
}

function Caption({text, speaker, frame, startFrame, vertical}) {
  const local = frame - startFrame;
  const enter = interpolate(local, [0, 6], [0, 1], {extrapolateRight: "clamp"});
  const rise = interpolate(local, [0, 6], [14, 0], {extrapolateRight: "clamp"});
  if (!text) return null;
  return (
    <div
      style={{
        opacity: enter,
        transform: `translateY(${rise}px)`,
        maxWidth: vertical ? "88%" : "72%",
        textAlign: "center",
        color: PAPER,
        fontSize: vertical ? 46 : 40,
        lineHeight: 1.2,
        fontWeight: 700,
        letterSpacing: -0.2,
        textShadow: "0 2px 14px rgba(0,0,0,0.98), 0 0 3px rgba(0,0,0,0.95)",
        ...fontStyle,
      }}
    >
      <span style={{color: HOST_COLOR[speaker]}}>“</span>
      {text}
      <span style={{color: HOST_COLOR[speaker]}}>”</span>
    </div>
  );
}

function Glitch({frame, segments}) {
  const near = segments.find(
    (s) => frame >= s.startFrame && frame - s.startFrame < 5,
  );
  if (!near) return null;
  const shift = (random(`gl${frame}`) - 0.5) * 12;
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: "screen",
        opacity: 0.16,
        background: `linear-gradient(90deg, ${RED} 0%, transparent 40%, ${PHONE} 100%)`,
        transform: `translateX(${shift}px)`,
        pointerEvents: "none",
      }}
    />
  );
}

export function Debate({script, format, segments, audioAvailable}) {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const vertical = format === "vertical";
  const seconds = frame / fps;

  const active = activeSegment(segments || [], seconds);

  const driftX = Math.sin(frame / 47) * 6 + Math.sin(frame / 13) * 1.6;
  const driftY = Math.cos(frame / 59) * 5 + Math.sin(frame / 17) * 1.2;
  const rot = Math.sin(frame / 71) * 0.35;
  const huntSeed = Math.floor(frame / 90);
  const hunting = random(`hunt${huntSeed}`) > 0.84;
  const focusBlur = hunting ? 1.4 + random(`fb${huntSeed}`) * 1.2 : 0;

  // Cut between the room and the stadium every few seconds so the video is
  // never one static shot. Crossfaded, never a hard jump.
  const sceneSeconds = 7.2;
  const cycle = sceneSeconds * 2;
  const phase = seconds % cycle;
  const stadiumOpacity = interpolate(
    phase,
    [sceneSeconds - 0.6, sceneSeconds + 0.3, cycle - 0.6, cycle],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"}
  );
  const push = 1.05 + Math.min(seconds, 90) * 0.0012;

  return (
    <AbsoluteFill style={{backgroundColor: INK, ...fontStyle}}>
      <FontLoader />
      {audioAvailable ? <Audio src={staticFile(`narration-${format}.mp3`)} /> : null}

      <AbsoluteFill
        style={{
          transform: `translate(${driftX}px, ${driftY}px) rotate(${rot}deg) scale(${push})`,
          filter: `blur(${focusBlur}px) saturate(0.9) contrast(1.06)`,
        }}
      >
        <AbsoluteFill style={{opacity: stadiumOpacity}}>
          <StadiumBackdrop
            frame={frame}
            width={width}
            height={height}
            tint={HOST_COLOR[active?.speaker] || SODIUM}
          />
        </AbsoluteFill>
        <AbsoluteFill style={{opacity: 1 - stadiumOpacity}}>
          <Room frame={frame} width={width} height={height} vertical={vertical} />
        </AbsoluteFill>
      </AbsoluteFill>

      <Vignette />
      <Scanlines />
      <Grain frame={frame} />
      <Glitch frame={frame} segments={segments || []} />

      <RecHUD frame={frame} fps={fps} vertical={vertical} seconds={seconds} />

      {/* Title card, first ~2.4s */}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          opacity: interpolate(frame, [0, 8, fps * 2.2, fps * 2.6], [0, 1, 1, 0], {
            extrapolateRight: "clamp",
          }),
        }}
      >
        <div style={{textAlign: "center", padding: "0 8%"}}>
          <div
            style={{
              color: RED,
              fontWeight: 900,
              letterSpacing: 6,
              fontSize: vertical ? 32 : 26,
              marginBottom: 18,
            }}
          >
            {script?.brand || "OFF THE RECORD"}
          </div>
          <div
            style={{
              color: PAPER,
              fontWeight: 900,
              fontSize: vertical ? 78 : 86,
              lineHeight: 1.02,
              letterSpacing: -1.5,
              textTransform: "uppercase",
              textShadow: "0 4px 34px rgba(0,0,0,0.85)",
            }}
          >
            {script?.show || "OFF THE RECORD"}
          </div>
        </div>
      </AbsoluteFill>

      {/* Speaker plates */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: vertical ? 330 : 112,
          display: "flex",
          justifyContent: "center",
          gap: vertical ? 20 : 28,
        }}
      >
        <SpeakerPlate
          script={script}
          id="a"
          active={active?.speaker === "a"}
          frame={frame}
          vertical={vertical}
        />
        <SpeakerPlate
          script={script}
          id="b"
          active={active?.speaker === "b"}
          frame={frame}
          vertical={vertical}
        />
      </div>

      {/* Captions */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: vertical ? 430 : 200,
          display: "flex",
          justifyContent: "center",
          padding: "0 6%",
        }}
      >
        {active ? (
          <Caption
            text={active.text}
            speaker={active.speaker}
            frame={frame}
            startFrame={active.startFrame}
            vertical={vertical}
          />
        ) : null}
      </div>
    </AbsoluteFill>
  );
}

export function DebateThumbnail({script, format}) {
  const vertical = format === "vertical";
  const width = vertical ? 1080 : 1280;
  const height = vertical ? 1920 : 720;
  return (
    <AbsoluteFill style={{width, height, backgroundColor: INK, ...fontStyle}}>
      <FontLoader />
      <Room frame={40} width={width} height={height} vertical={vertical} />
      <Vignette />
      <Grain frame={40} />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "0 7%",
          textAlign: "center",
        }}
      >
        <div
          style={{
            color: RED,
            fontWeight: 900,
            letterSpacing: 6,
            fontSize: vertical ? 34 : 26,
            marginBottom: 22,
          }}
        >
          {script?.brand || "OFF THE RECORD"}
        </div>
        <div
          style={{
            color: PAPER,
            fontWeight: 900,
            fontSize: vertical ? 120 : 94,
            lineHeight: 0.98,
            textTransform: "uppercase",
            letterSpacing: -2,
            textShadow: "0 6px 44px rgba(0,0,0,0.9)",
          }}
        >
          {script?.thumbnail_text || "HE'S WRONG"}
        </div>
        <div
          style={{
            marginTop: 34,
            color: SODIUM,
            fontWeight: 800,
            fontSize: vertical ? 30 : 26,
            letterSpacing: 3,
          }}
        >
          {script?.show || "OFF THE RECORD"}
        </div>
      </AbsoluteFill>
      <RecHUD frame={0} fps={30} vertical={vertical} seconds={47} />
    </AbsoluteFill>
  );
}
