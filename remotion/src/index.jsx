import React from "react";
import {registerRoot, Composition, staticFile} from "remotion";
import {getAudioDurationInSeconds} from "@remotion/media-utils";
import {Debate, DebateThumbnail} from "./debate";
import {StudioDebate} from "./studio";
import {buildTimeline} from "./timeline";

const FPS = 30;

const SAMPLE = {
  brand: "OFF THE RECORD",
  show: "OFF THE RECORD",
  title: "He's Had a Nightmare",
  hosts: [
    {id: "a", name: "Danny", style: "firebrand"},
    {id: "b", name: "Marcus", style: "analyst"},
  ],
  cold_open: {speaker: "a", text: "Right, that VAR call. Explain it to me. Go on."},
  turns: [
    {speaker: "b", text: "It's offside. His shoulder is past the last man. It's not complicated.", stage: ""},
    {speaker: "a", text: "His shoulder! You're having a laugh, mate.", stage: "laugh"},
    {speaker: "b", text: "The line is drawn by a computer. The computer is not biased.", stage: ""},
  ],
  outro: {speaker: "b", text: "Who's right? Tell us below."},
  thumbnail_text: "HE'S WRONG",
};

const makeMetadata = (format) => async ({props}) => {
  const script = props?.script ?? SAMPLE;
  let audioSeconds = null;
  let timings = null;
  try {
    audioSeconds = await getAudioDurationInSeconds(staticFile(`narration-${format}.mp3`));
  } catch {
    // Studio / no audio yet: fall back to estimated timing.
  }
  try {
    const response = await fetch(staticFile(`narration-timings-${format}.json`));
    if (response.ok) timings = await response.json();
  } catch {
    // Timings are optional.
  }
  const timeline = buildTimeline(script, FPS, timings, audioSeconds);
  return {
    durationInFrames: timeline.totalFrames,
    props: {
      ...props,
      format,
      script,
      segments: timeline.segments,
      audioAvailable: audioSeconds !== null,
      audioDurationInSeconds: audioSeconds,
    },
  };
};

const Root = () => (
  <>
    <Composition
      id="UKSportDebate"
      component={Debate}
      durationInFrames={1800}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{format: "landscape", script: SAMPLE}}
      calculateMetadata={makeMetadata("landscape")}
    />
    <Composition
      id="UKSportDebateShort"
      component={Debate}
      durationInFrames={900}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{format: "vertical", script: SAMPLE}}
      calculateMetadata={makeMetadata("vertical")}
    />
    <Composition
      id="OTRStudio"
      component={StudioDebate}
      durationInFrames={1800}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{format: "landscape", script: SAMPLE}}
      calculateMetadata={makeMetadata("landscape")}
    />
    <Composition
      id="OTRStudioShort"
      component={StudioDebate}
      durationInFrames={900}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{format: "vertical", script: SAMPLE}}
      calculateMetadata={makeMetadata("vertical")}
    />
    <Composition
      id="UKSportThumbLandscape"
      component={DebateThumbnail}
      durationInFrames={1}
      fps={FPS}
      width={1280}
      height={720}
      defaultProps={{format: "landscape", script: SAMPLE}}
    />
    <Composition
      id="UKSportThumbVertical"
      component={DebateThumbnail}
      durationInFrames={1}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{format: "vertical", script: SAMPLE}}
    />
  </>
);

registerRoot(Root);
