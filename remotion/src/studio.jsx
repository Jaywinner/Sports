import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {activeSegment} from "./timeline";
import {
  C,
  FONT,
  SHOTS,
  easeOut,
  lerp,
  speakerColour,
  speakerName,
  wrapText,
} from "./design";

const SET_W = 1920;
const SET_H = 1080;

function Fonts() {
  return (
    <style>{`
      @font-face {
        font-family: 'Anton';
        src: url(${staticFile("fonts/Anton-Regular.ttf")}) format('truetype');
        font-display: block;
      }
      @font-face {
        font-family: 'Inter';
        src: url(${staticFile("fonts/InterVariable.woff2")}) format('woff2');
        font-weight: 100 900;
        font-display: block;
      }
    `}</style>
  );
}

// The set carries light and depth only. Every word on screen lives in the
// screen-space layer, so camera moves can never crop the typography.
function StudioSet({frame, tint, active, topic, vertical}) {
  const t = frame / 30;
  const sweep = ((t * 42) % 2600) - 700;

  return (
    <AbsoluteFill style={{backgroundColor: C.ink}}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          height: 500,
          background: "linear-gradient(180deg, #10141B 0%, #0B0E14 58%, #080A0E 100%)",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage:
              "linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)",
            backgroundSize: "160px 100%",
          }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage:
              "repeating-linear-gradient(0deg, rgba(255,255,255,0.028) 0px, rgba(255,255,255,0.028) 1px, transparent 1px, transparent 4px)",
            opacity: 0.6,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: sweep,
            top: 0,
            bottom: 0,
            width: 520,
            background: `linear-gradient(90deg, transparent, ${tint}18, transparent)`,
            filter: "blur(40px)",
          }}
        />
      </div>

      <WallScreen frame={frame} tint={tint} topic={topic} vertical={vertical} />

      <div
        style={{
          position: "absolute",
          left: "50%",
          top: 170,
          width: 1560,
          height: 600,
          marginLeft: -750,
          background: `radial-gradient(ellipse at 50% 78%, ${tint}2A 0%, ${tint}10 42%, transparent 72%)`,
          filter: "blur(46px)",
        }}
      />

      <div
        style={{
          position: "absolute",
          left: "-15%",
          right: "-15%",
          top: 500,
          height: 300,
          background: "linear-gradient(180deg, #171C24 0%, #0E1117 42%, #080A0E 100%)",
          transform: "perspective(700px) rotateX(66deg)",
          transformOrigin: "top center",
          boxShadow: `inset 0 26px 60px -30px ${tint}66`,
        }}
      />

      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(4,5,8,0.85) 0%, rgba(4,5,8,0.35) 26%, transparent 48%)",
        }}
      />

      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 498,
          height: 2,
          background: `linear-gradient(90deg, transparent, ${tint}55, transparent)`,
        }}
      />

      <div style={{position: "absolute", left: -40, right: -40, top: 620, bottom: 0}}>
        <div
          style={{
            position: "absolute",
            top: 0,
            left: "50%",
            width: 1100,
            height: 150,
            marginLeft: -550,
            background: `radial-gradient(ellipse at 50% 0%, ${tint}1F 0%, transparent 70%)`,
            filter: "blur(26px)",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            right: 0,
            height: 70,
            background: "linear-gradient(180deg, #2A323F 0%, #171C24 68%, #101419 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 68,
            left: 0,
            right: 0,
            bottom: 0,
            background: "linear-gradient(180deg, #0B0D12 0%, #050609 100%)",
            boxShadow: "0 -22px 60px rgba(0,0,0,0.8)",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            right: 0,
            height: 2,
            background: `linear-gradient(90deg, transparent, ${tint}bb, transparent)`,
          }}
        />
      </div>

      <MicStation cx={560} colour={C.danny} active={active === "a"} frame={frame} name="DANNY" />
      <MicStation cx={1360} colour={C.marcus} active={active === "b"} frame={frame} name="MARCUS" />
    </AbsoluteFill>
  );
}

// Screen wall. Kept inside x 340-1580 so the tightest single shot still frames
// it, and the text is sized to the panel rather than the frame.
function WallScreen({frame, tint, topic, vertical}) {
  const lines = wrapText(topic, 40);
  const shown =
    lines.length > 2
      ? [lines[0], `${lines[1].replace(/\s+\S*$/, "")}…`]
      : lines.slice(0, 2);
  const sweep = ((frame / 30) * 90) % 1500 - 200;

  return (
    <div
      style={{
        position: "absolute",
        left: 340,
        top: 120,
        width: 1240,
        height: 350,
        borderRadius: 16,
        overflow: "hidden",
        background: "linear-gradient(168deg, #141924 0%, #0B0E14 62%, #080A0E 100%)",
        border: "1px solid rgba(255,255,255,0.07)",
        boxShadow: `inset 0 0 90px -50px ${tint}, 0 26px 70px rgba(0,0,0,0.55)`,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)",
          backgroundSize: "62px 62px",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: sweep,
          top: 0,
          bottom: 0,
          width: 380,
          background: `linear-gradient(90deg, transparent, ${tint}22, transparent)`,
          filter: "blur(38px)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          padding: "0 64px",
          display: vertical ? "none" : "flex",
          flexDirection: "column",
          justifyContent: "center",
        }}
      >
        {topic ? (
          <div
            style={{
              fontFamily: FONT.text,
              fontWeight: 800,
              fontSize: 19,
              letterSpacing: 5.5,
              color: tint,
              marginBottom: 22,
            }}
          >
            TODAY&rsquo;S DEBATE
          </div>
        ) : null}
        {shown.map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: FONT.display,
              fontSize: 56,
              lineHeight: 1.04,
              letterSpacing: 0.6,
              color: "rgba(247,245,242,0.88)",
              textTransform: "uppercase",
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </div>
  );
}

function MicStation({cx, colour, active, frame, name}) {
  const bars = [0, 1, 2, 3, 4, 5, 6];
  return (
    <div style={{position: "absolute", left: cx, top: 0, width: 360, height: 1080, marginLeft: -180}}>
      {/* base sits on the desk surface */}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: 664,
          width: 156,
          height: 20,
          marginLeft: -78,
          borderRadius: "50%",
          background: "radial-gradient(ellipse at 50% 32%, #39414E, #0A0C11 76%)",
          boxShadow: `0 6px 18px rgba(0,0,0,0.8), 0 0 30px ${colour}${active ? "3A" : "10"}`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: 588,
          width: 5,
          height: 80,
          marginLeft: -2.5,
          background: "linear-gradient(90deg, #0A0C11, #4E5766 46%, #0A0C11)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: 500,
          width: 56,
          height: 96,
          marginLeft: -28,
          borderRadius: "50% 50% 42% 42%",
          backgroundImage:
            "repeating-linear-gradient(180deg, rgba(255,255,255,0.13) 0px, rgba(255,255,255,0.13) 1px, transparent 1px, transparent 5px)",
          backgroundColor: "#1D232E",
          boxShadow: `inset 0 0 0 1px rgba(255,255,255,0.11), inset -8px 0 18px -8px ${colour}, 0 0 ${active ? 34 : 10}px ${colour}${active ? "55" : "14"}`,
        }}
      />
    </div>
  );
}

function TopBar({label, topic, vertical}) {
  const s = vertical ? 1.2 : 1;
  return (
    <>
      <div
        style={{
          position: "absolute",
          top: 40 * s,
          left: 56 * s,
          display: "flex",
          alignItems: "center",
          gap: 13 * s,
        }}
      >
        <div
          style={{
            width: 12 * s,
            height: 12 * s,
            borderRadius: 6 * s,
            background: C.accent,
          }}
        />
        <div
          style={{
            fontFamily: FONT.display,
            fontSize: 26 * s,
            letterSpacing: 3.2 * s,
            color: C.paper,
          }}
        >
          OFF THE RECORD
        </div>
      </div>
      {vertical ? (
        <div
          style={{
            position: "absolute",
            top: 82 * s,
            left: 56 * s,
            width: 900,
            fontFamily: FONT.text,
            fontWeight: 600,
            fontSize: 19,
            lineHeight: 1.4,
            color: "rgba(247,245,242,0.46)",
            textTransform: "uppercase",
          }}
        >
          {topic}
        </div>
      ) : null}
      <div
        style={{
          position: "absolute",
          top: 46 * s,
          right: 56 * s,
          fontFamily: FONT.text,
          fontWeight: 700,
          fontSize: 15 * s,
          letterSpacing: 5 * s,
          color: "rgba(247,245,242,0.52)",
        }}
      >
        {label}
      </div>
    </>
  );
}

function Caption({seg, frame, vertical}) {
  const local = frame - seg.startFrame;
  const enter = easeOut(local / 7);
  const colour = speakerColour(seg.speaker);

  // Captions shrink to fit rather than clip. Losing half a sentence is worse
  // than dropping two points of type.
  const maxLines = vertical ? 3 : 2;
  const sizes = vertical ? [54, 49, 44, 40] : [47, 43, 39, 36];
  const limits = vertical ? [26, 30, 34, 38] : [46, 52, 58, 64];
  let size = sizes[0];
  let lines = wrapText(seg.text, limits[0]);
  for (let i = 0; i < sizes.length; i += 1) {
    size = sizes[i];
    lines = wrapText(seg.text, limits[i]);
    if (lines.length <= maxLines) break;
  }
  lines = lines.slice(0, maxLines);

  return (
    <div
      style={{
        position: "absolute",
        left: vertical ? 60 : 112,
        right: vertical ? 60 : 112,
        bottom: vertical ? 360 : 62,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 14}px)`,
      }}
    >
      <div style={{display: "flex", alignItems: "center", gap: 13, marginBottom: 13}}>
        <div style={{width: 32, height: 4, background: colour, borderRadius: 2}} />
        <div
          style={{
            fontFamily: FONT.text,
            fontWeight: 800,
            fontSize: vertical ? 23 : 20,
            letterSpacing: 3.4,
            color: colour,
          }}
        >
          {speakerName(seg.speaker)}
        </div>
      </div>
      {lines.map((line, i) => (
        <div
          key={i}
          style={{
            fontFamily: FONT.text,
            fontWeight: 700,
            fontSize: size,
            lineHeight: 1.2,
            letterSpacing: -0.5,
            color: C.paper,
          }}
        >
          {line}
        </div>
      ))}
    </div>
  );
}

function Card({kicker, text, vertical, verdict}) {
  const len = text.length;
  const size = vertical
    ? len > 130
      ? 62
      : len > 80
        ? 74
        : 92
    : len > 130
      ? 74
      : len > 80
        ? 92
        : 112;
  const lines = wrapText(text, vertical ? 20 : 30);

  return (
    <AbsoluteFill
      style={{
        background: verdict ? C.ink : C.accent,
        justifyContent: "center",
        padding: vertical ? "0 66px" : "0 170px",
      }}
    >
      <div
        style={{
          fontFamily: FONT.text,
          fontWeight: 800,
          fontSize: vertical ? 21 : 19,
          letterSpacing: 6,
          color: verdict ? C.accent : "rgba(10,11,14,0.6)",
          marginBottom: 26,
        }}
      >
        {kicker}
      </div>
      {lines.map((line, i) => (
        <div
          key={i}
          style={{
            fontFamily: FONT.display,
            fontSize: size,
            lineHeight: 0.99,
            color: verdict ? C.paper : "#0A0B0E",
            textTransform: "uppercase",
          }}
        >
          {line}
        </div>
      ))}
      {verdict ? <div style={{marginTop: 40, width: 110, height: 5, background: C.accent}} /> : null}
    </AbsoluteFill>
  );
}

const shotKey = (seg, index) => {
  if (!seg) return "wide";
  if (seg.kind === "cold_open" || seg.kind === "outro") return "wide";
  if (index > 0 && index % 6 === 5) return "two";
  return seg.speaker === "b" ? "singleB" : "singleA";
};

const labelFor = (seg) => {
  if (!seg) return "";
  if (seg.kind === "cold_open") return "THE HOOK";
  if (seg.kind === "outro") return "THE VERDICT";
  return "THE ARGUMENT";
};

export function StudioDebate({script, format, segments, audioAvailable}) {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const vertical = format === "vertical";
  const seconds = frame / fps;
  const list = segments || [];
  const seg = activeSegment(list, seconds);
  const index = seg ? list.indexOf(seg) : 0;

  const shot = shotKey(seg, index);
  const prevSeg = index > 0 ? list[index - 1] : null;
  const prevShot = prevSeg ? shotKey(prevSeg, index - 1) : "wide";
  const k = easeOut((frame - (seg?.startFrame ?? 0)) / 11);
  const cam = {
    scale: lerp(SHOTS[prevShot].scale, SHOTS[shot].scale, k),
    x: lerp(SHOTS[prevShot].x, SHOTS[shot].x, k),
  };

  const cover = vertical ? Math.max(width / SET_W, height / SET_H) : 1;
  // The vertical crop shows 607px of the 1920 set. Slide the speaking mic to
  // the centre and skip the zoom, since the crop is already tight.
  const speakerX = seg?.speaker === "b" ? 1360 : 560;
  const camScale = vertical ? 1 : cam.scale;
  // Positive shot x means "bring the left-hand mic towards centre", so the set
  // moves the same way as the value rather than against it.
  const camShift = vertical ? 960 - speakerX : cam.x * SET_W;
  const tint = seg ? speakerColour(seg.speaker) : C.accent;

  const isCard = seg && (seg.kind === "cold_open" || seg.kind === "outro");
  const cardOpacity = isCard
    ? Math.min(
        easeOut((frame - seg.startFrame) / 10),
        interpolate(
          frame - seg.startFrame,
          [seg.durationFrames - 9, seg.durationFrames],
          [1, 0],
          {extrapolateLeft: "clamp", extrapolateRight: "clamp"}
        )
      )
    : 0;

  const end = list.reduce((m, s) => Math.max(m, s.start + s.duration), 0) + 0.6;
  const progress = Math.min(seconds / Math.max(1, end), 1);

  return (
    <AbsoluteFill style={{backgroundColor: C.ink, fontFamily: FONT.text}}>
      <Fonts />
      {audioAvailable ? <Audio src={staticFile(`narration-${format}.mp3`)} /> : null}

      <AbsoluteFill style={{overflow: "hidden"}}>
        <div
          style={{
            position: "absolute",
            width: SET_W,
            height: SET_H,
            left: (width - SET_W * cover) / 2,
            top: (height - SET_H * cover) / 2,
            transform: `scale(${cover})`,
            transformOrigin: "top left",
          }}
        >
          <div
            style={{
              position: "absolute",
              inset: 0,
              transform: `translateX(${camShift}px) scale(${camScale})`,
              transformOrigin: "50% 54%",
            }}
          >
            <StudioSet
              frame={frame}
              tint={tint}
              active={seg?.speaker}
              topic={script?.title || ""}
              vertical={vertical}
            />
          </div>
        </div>
      </AbsoluteFill>

      {!vertical && (shot === "singleA" || shot === "singleB") ? (
        <AbsoluteFill
          style={{
            background:
              shot === "singleA"
                ? "linear-gradient(90deg, transparent 54%, rgba(4,5,8,0.5) 100%)"
                : "linear-gradient(270deg, transparent 54%, rgba(4,5,8,0.5) 100%)",
            opacity: k,
          }}
        />
      ) : null}

      {/* Scrims: the corner bug has to stay legible when the screen wall slides
          underneath it on a left-shifted shot. */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(4,5,8,0.78) 0%, rgba(4,5,8,0.34) 7%, transparent 14%)",
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, transparent 72%, rgba(4,5,8,0.62) 90%, rgba(4,5,8,0.9) 100%)",
        }}
      />

      {isCard ? (
        <div style={{position: "absolute", inset: 0, opacity: cardOpacity}}>
          <Card
            kicker={seg.kind === "outro" ? "OFF THE RECORD" : "TODAY"}
            text={seg.text}
            vertical={vertical}
            verdict={seg.kind === "outro"}
          />
        </div>
      ) : seg ? (
        <Caption seg={seg} frame={frame} vertical={vertical} />
      ) : null}

      <TopBar label={labelFor(seg)} topic={script?.title || ""} vertical={vertical} />

      <div
        style={{
          position: "absolute",
          left: 0,
          bottom: 0,
          height: 4,
          width: `${progress * 100}%`,
          background: C.accent,
        }}
      />
    </AbsoluteFill>
  );
}

// Thumbnail. The set is laid out at its native 1920x1080 and then scaled, so
// every position inside it lands where it does in the show.
export function StudioThumbnail({script, format}) {
  const vertical = format === "vertical";
  const title = (script?.thumbnail_text || script?.title || "OFF THE RECORD").toUpperCase();
  const lines = wrapText(title, vertical ? 15 : 24).slice(0, 3);

  // Slight overscan: the floor is lit for the show's crop, and its outer edge
  // reads as a bright wedge if the whole plane is fitted into the poster.
  const scale = vertical ? 0.98 : 0.75;
  const boxW = SET_W * scale;
  const boxH = SET_H * scale;
  const frameW = vertical ? 1080 : 1280;
  const left = -(boxW - frameW) / 2;
  const top = vertical ? -60 : -(boxH - 720) / 2;

  return (
    <AbsoluteFill style={{backgroundColor: C.ink, overflow: "hidden"}}>
      <Fonts />
      <div
        style={{
          position: "absolute",
          left,
          top,
          width: SET_W,
          height: SET_H,
          transform: `scale(${scale})`,
          transformOrigin: "0 0",
        }}
      >
        <StudioSet frame={0} tint={C.accent} active="a" topic="" vertical={false} />
      </div>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 40%, transparent 34%, rgba(4,5,8,0.78) 100%)",
        }}
      />
      <AbsoluteFill
        style={{
          background: vertical
            ? "linear-gradient(180deg, transparent 34%, rgba(4,5,8,0.86) 54%, rgba(4,5,8,0.99) 64%)"
            : "linear-gradient(180deg, transparent 44%, rgba(4,5,8,0.88) 70%, rgba(4,5,8,0.99) 100%)",
        }}
      />
      <AbsoluteFill
        style={{
          flexDirection: "column",
          justifyContent: "flex-end",
          padding: vertical ? "0 56px 190px" : "0 58px 44px",
        }}
      >
        <div
          style={{
            fontFamily: FONT.text,
            fontWeight: 800,
            fontSize: vertical ? 26 : 19,
            letterSpacing: 8,
            color: C.accent,
            marginBottom: vertical ? 26 : 12,
          }}
        >
          OFF THE RECORD
        </div>
        {lines.map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: FONT.display,
              fontSize: vertical ? 148 : 76,
              lineHeight: 0.94,
              letterSpacing: -0.5,
              color: C.paper,
              textShadow: "0 10px 46px rgba(0,0,0,0.9)",
            }}
          >
            {line}
          </div>
        ))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
