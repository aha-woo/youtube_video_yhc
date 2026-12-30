import React from "react";
import { Composition, Still } from "remotion";
import { StickFigureVideo } from "./compositions/StickFigureVideo";
import { VideoThumbnail } from "./compositions/VideoThumbnail";
import { LayoutShowcase } from "./compositions/LayoutShowcase";
import { StickVideoProps, TimelineFile } from "./types";
import defaultTimeline from "../public/timeline.json";

const tl = defaultTimeline as TimelineFile;
const fps = tl.meta.fps || 30;
const defaultDurationFrames = Math.max(
  30,
  Math.ceil((tl.meta.total_duration_ms / 1000) * fps)
);

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="StickFigureVideo"
        component={StickFigureVideo}
        width={tl.meta.width || 1920}
        height={tl.meta.height || 1080}
        fps={fps}
        durationInFrames={defaultDurationFrames}
        defaultProps={{
          includeBgmInRender: true,
        }}
        calculateMetadata={({ props }) => {
          const active = (props as StickVideoProps).timeline ?? tl;
          const activeFps = active.meta.fps || 30;
          return {
            fps: activeFps,
            width: active.meta.width || 1920,
            height: active.meta.height || 1080,
            durationInFrames: Math.max(
              30,
              Math.ceil((active.meta.total_duration_ms / 1000) * activeFps)
            ),
          };
        }}
      />
      <Still id="Thumbnail" component={VideoThumbnail} width={1280} height={720} />
      <Composition
        id="LayoutShowcase"
        component={LayoutShowcase}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={240}
      />
    </>
  );
};
