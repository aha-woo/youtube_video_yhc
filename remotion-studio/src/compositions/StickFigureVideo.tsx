import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { StickVideoProps, TimelineFile, WordsFile } from "../types";
import { msToFrame } from "../theme";
import { PaperCanvas } from "../components/PaperCanvas";
import { LineBoilFilter } from "../components/LineBoilFilter";
import { SceneRenderer } from "../components/layouts/SceneRenderer";
import { WordSubtitles } from "../components/WordSubtitles";
import defaultTimeline from "../../public/timeline.json";
import defaultWords from "../../public/words.json";

export const StickFigureVideo: React.FC<StickVideoProps> = ({
  includeBgmInRender = true,
  showSubtitles = true,
  timeline,
  wordsData,
}) => {
  const { fps } = useVideoConfig();
  const tl: TimelineFile = timeline ?? (defaultTimeline as TimelineFile);
  const wd: WordsFile = wordsData ?? (defaultWords as WordsFile);

  return (
    <PaperCanvas>
      <LineBoilFilter id="line-boil" scale={2.8} />

      {/* Master Voiceover */}
      <Audio src={staticFile(tl.audio.voiceover)} volume={1.0} />

      {/* Optional BGM preview (disabled during final CLI render because FFmpeg applies sidechain ducking) */}
      {includeBgmInRender &&
        tl.audio.bgm_tracks.map((track, idx) => {
          const from = msToFrame(track.start_ms, fps);
          const dur = Math.max(1, msToFrame(track.end_ms - track.start_ms, fps));
          return (
            <Sequence key={`${track.asset_id}-${idx}`} from={from} durationInFrames={dur} layout="none">
              <Audio src={staticFile(track.file)} volume={0.14} loop />
            </Sequence>
          );
        })}

      {/* Scenes */}
      {tl.scenes.map((scene) => {
        const from = msToFrame(scene.start_ms, fps);
        const end = msToFrame(scene.end_ms, fps);
        const durationInFrames = Math.max(1, end - from);
        return (
          <Sequence key={scene.id} from={from} durationInFrames={durationInFrames}>
            <AbsoluteFill>
              <SceneRenderer scene={scene} durationFrames={durationInFrames} />
            </AbsoluteFill>
          </Sequence>
        );
      })}

      {/* Word-level synced subtitles (disabled by default for YouTube widescreen uploads; exported to .srt) */}
      {showSubtitles && <WordSubtitles words={wd.words} />}
    </PaperCanvas>
  );
};
