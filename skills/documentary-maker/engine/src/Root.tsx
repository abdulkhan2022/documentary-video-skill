import React from "react";
import { Composition } from "remotion";
import { Check, Film } from "./Film";
import TL from "./timeline.json";

// "Film" is the whole video. "Check" has one frame for every shot, for looking at stills.
export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={Film} width={TL.w} height={TL.h} fps={TL.fps} durationInFrames={Math.max(1, Math.round(TL.dur * TL.fps))} />
    <Composition id="Check" component={Check} width={TL.w} height={TL.h} fps={TL.fps} durationInFrames={TL.shots.length} />
  </>
);
