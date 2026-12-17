// The finished video: 3D reel + captions + audio. Layer order as measured: render (with shake and motion blur) →
// captions on top → encode. The audio is one pre-mixed file (voice + music bed), which stops dead where the mix ends.
import React from "react";
import { AbsoluteFill, Audio, Freeze, staticFile, useCurrentFrame } from "remotion";
import { CanvasHost } from "./CanvasHost";
import { Captions, type Caption } from "./Captions";
import { TradeCounter, type Trade } from "./TradeCounter";
import { EpisodeHud, type HudStep, type Overlay } from "./EpisodeHud";

export type FinalProps = { shots: Record<string, unknown>; captions: Caption[]; audio?: string; scale?: number; counter?: Trade[]; hud?: HudStep[]; overlays?: Overlay[]; pick?: number[] };

const Layers: React.FC<FinalProps> = ({ shots, captions, audio, scale, counter, hud, overlays }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <CanvasHost program="reel" props={shots} scale={scale} />
    <Captions captions={captions} />
    {counter ? <TradeCounter steps={counter} /> : null}
    {hud || overlays ? <EpisodeHud hud={hud} overlays={overlays} /> : null}
    {audio ? <Audio src={staticFile(audio)} /> : null}
  </AbsoluteFill>
);

/** `pick` renders only those frames of the video, one per output frame: a storyboard that is the real picture */
export const Final: React.FC<FinalProps> = (props) => {
  const frame = useCurrentFrame();
  return props.pick ? <Freeze frame={props.pick[frame] ?? 0}><Layers {...props} audio={undefined} /></Freeze> : <Layers {...props} />;
};

/** a single caption over a plain frame or a still: used to check the caption style against the reference */
export const CaptionTest: React.FC<{ word: string; background?: string }> = ({ word, background }) => (
  <AbsoluteFill style={{ background: "#5a5560" }}>
    {background ? <img src={staticFile(background)} style={{ position: "absolute", width: "100%", height: "100%" }} /> : null}
    <Captions captions={[{ w: word, f: 0 }]} />
  </AbsoluteFill>
);
