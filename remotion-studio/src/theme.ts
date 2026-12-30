export const THEME = {
  paper: "#F6F1E7",
  paperCard: "#FFFDF8",
  paperBorder: "#DED4C1",
  ink: "#1C1C1E",
  inkMuted: "#55524C",
  red: "#D94E3B",
  yellow: "#F2C94C",
  blue: "#2B5B84",
  shadow: "rgba(28, 28, 30, 0.12)",
  fontBody: "'Trebuchet MS', 'Helvetica Neue', -apple-system, 'Segoe UI', Arial, sans-serif",
  fontStamp: "'Impact', 'Arial Black', 'Helvetica Neue', sans-serif",
  fontHand: "'Marker Felt', 'Chalkboard SE', 'Segoe Print', 'Comic Sans MS', sans-serif",
} as const;

export const msToFrame = (ms: number, fps: number): number =>
  Math.round((ms / 1000) * fps);
