import React, { useMemo } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { WordTiming } from "../types";
import { THEME } from "../theme";

interface WordChunk {
  beatId: string;
  words: WordTiming[];
  startMs: number;
  endMs: number;
}

const buildChunks = (words: WordTiming[], maxWords = 7): WordChunk[] => {
  const chunks: WordChunk[] = [];
  let bucket: WordTiming[] = [];

  const flush = () => {
    if (bucket.length === 0) return;
    chunks.push({
      beatId: bucket[0].beat_id,
      words: bucket,
      startMs: bucket[0].start_ms,
      endMs: bucket[bucket.length - 1].end_ms,
    });
    bucket = [];
  };

  for (const w of words) {
    if (bucket.length > 0 && bucket[0].beat_id !== w.beat_id) {
      flush();
    }
    bucket.push(w);
    const endsSentence = /[.?!]$/.test(w.text);
    if (bucket.length >= maxWords || endsSentence) {
      flush();
    }
  }
  flush();
  return chunks;
};

export const WordSubtitles: React.FC<{ words: WordTiming[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowMs = (frame / fps) * 1000;

  const chunks = useMemo(() => buildChunks(words, 7), [words]);

  const activeChunk = chunks.find(
    (c, idx) => {
      const next = chunks[idx + 1];
      const holdUntil =
        next && next.beatId === c.beatId
          ? Math.min(next.startMs, c.endMs + 280)
          : c.endMs + 100;
      return nowMs >= c.startMs - 80 && nowMs <= holdUntil;
    }
  );

  if (!activeChunk) {
    return null;
  }

  let activeWordIdx = -1;
  for (let i = 0; i < activeChunk.words.length; i++) {
    const w = activeChunk.words[i];
    if (nowMs >= w.start_ms - 30) {
      activeWordIdx = i;
    }
  }

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 42,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        padding: "0 120px",
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "8px 12px",
          backgroundColor: "rgba(28, 28, 30, 0.90)",
          padding: "14px 32px",
          borderRadius: 16,
          boxShadow: "0 8px 24px rgba(0, 0, 0, 0.16)",
          border: `3px solid ${THEME.ink}`,
          maxWidth: 1460,
        }}
      >
        {activeChunk.words.map((w, i) => {
          const isCurrent = i === activeWordIdx;
          const isPast = activeWordIdx >= 0 && i < activeWordIdx;
          return (
            <span
              key={`${w.beat_id}-${i}-${w.start_ms}`}
              style={{
                fontFamily: THEME.fontBody,
                fontSize: 36,
                fontWeight: 800,
                lineHeight: 1.2,
                padding: isCurrent ? "2px 10px" : "2px 2px",
                borderRadius: 8,
                backgroundColor: isCurrent ? THEME.yellow : "transparent",
                color: isCurrent
                  ? THEME.ink
                  : isPast
                  ? "#F6F1E7"
                  : "rgba(246, 241, 231, 0.72)",
                transform: isCurrent ? "scale(1.06)" : "scale(1)",
                transition: "none",
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};
