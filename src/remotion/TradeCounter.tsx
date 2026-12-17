// The corner counter of "cookie trade": which trade it is and what Brian's thing is worth. It pops on every change,
// flashes green when the value goes up and red when it falls.
import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "./Captions";

export type Trade = { f: number; label: string; value: number; /** hidden from this frame */ off?: boolean };

export const TradeCounter: React.FC<{ steps: Trade[] }> = ({ steps }) => {
  const frame = useCurrentFrame();
  const { fps, height, width } = useVideoConfig();
  const ready = useCaptionFont();
  const i = steps.reduce((n, s, k) => (s.f <= frame ? k : n), -1);
  if (!ready || i < 0 || steps[i].off) return null;
  const now = steps[i], before = i > 0 ? steps[i - 1].value : now.value;
  const t = spring({ frame: frame - now.f, fps, config: { damping: 9, stiffness: 170 } });
  const roll = Math.min(1, (frame - now.f) / 18), value = Math.round(before + (now.value - before) * roll);
  const u = Math.min(width, height) / 720, hot = frame - now.f < 30 && now.value !== before;
  const color = hot ? (now.value > before ? "#5dff7a" : "#ff5a50") : "#ffd23c";
  const text: React.CSSProperties = { fontFamily: "CaptionFont", fontWeight: 700, color: "#fff", WebkitTextStroke: `${7 * u}px #000`, paintOrder: "stroke fill", lineHeight: 1.05 };
  return (
    <div style={{ position: "absolute", ...(height > width ? { left: 0, right: 0, top: height * 0.085, textAlign: "center" as const } : { left: 28 * u, top: 22 * u }), transform: `scale(${0.75 + 0.25 * t})`, transformOrigin: height > width ? "top center" : "top left" }}>
      <div style={{ ...text, fontSize: 30 * u }}>{now.label}</div>
      <div style={{ ...text, color, fontSize: 68 * u }}>${value.toLocaleString("en-US")}</div>
    </div>
  );
};
