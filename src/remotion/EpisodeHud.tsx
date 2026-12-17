// Studio Empire series overlay: the game-like scoreboard (day, fans, cash, studio level) and the on-screen moments
// (banners, name cards, the phone's REC frame, pack rarity, viewer count, the end card). Drawn in the DOM above the
// 3D canvas, so it is never shaken or motion-blurred.
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "./Captions";

export type HudStep = { f: number; day?: number; fans?: [number, number]; cash?: number; level?: number; closet?: { level: number; name: string; gold?: boolean }; off?: boolean };
export type Overlay = { f0: number; f1: number; kind: "banner" | "name" | "rec" | "rarity" | "end" | "number" | "live" | "fade" | "flash" | "choice"; text?: string; sub?: string; color?: string };

const nf = (n: number) => Math.round(n).toLocaleString("en-US");

export const EpisodeHud: React.FC<{ hud?: HudStep[]; overlays?: Overlay[] }> = ({ hud = [], overlays = [] }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const ready = useCaptionFont();
  if (!ready) return null;
  const tall = height > width, u = Math.min(width, height) / 720;
  const text = (size: number, color = "#fff"): React.CSSProperties => ({ fontFamily: "CaptionFont", fontWeight: 700, fontSize: size * u, color, lineHeight: 1.1, whiteSpace: "nowrap", WebkitTextStroke: `${size * 0.16 * u}px #000`, paintOrder: "stroke fill" });
  const pill: React.CSSProperties = { background: "rgba(16,14,26,0.82)", border: `${3 * u}px solid #ffc83c`, borderRadius: 14 * u, padding: `${6 * u}px ${16 * u}px`, boxShadow: `0 ${4 * u}px 0 rgba(0,0,0,0.45)` };

  // ---- the scoreboard: the state at this frame, numbers rolling from the previous value
  const merged: HudStep[] = [];
  let cur: HudStep = { f: 0 };
  for (const s of hud) { cur = { ...cur, off: false, ...s }; merged.push(cur); }
  let i = -1;
  for (let k = 0; k < merged.length; k++) if (merged[k].f <= frame) i = k;
  const now = i >= 0 ? merged[i] : null, before = i > 0 && !merged[i - 1].off ? merged[i - 1] : now;
  const roll = now ? Math.min(1, (frame - now.f) / 24) : 1;
  const mix = (a: number | undefined, b: number | undefined) => (b === undefined ? 0 : (a ?? b) + (b - (a ?? b)) * roll);
  const changed = (a: unknown, b: unknown) => now !== null && frame - now.f < 30 && JSON.stringify(a) !== JSON.stringify(b);
  const bump = (on: boolean) => (on && now ? 1 + 0.18 * Math.max(0, 1 - (frame - now.f) / 14) : 1);

  const board = now && !now.off ? (
    <>
      <div style={{ position: "absolute", left: tall ? width / 2 : 24 * u, top: tall ? height * 0.035 : 20 * u, transform: `translateX(${tall ? "-50%" : "0"}) scale(${bump(changed(now.day, before?.day) || changed(now.level, before?.level) || changed(now.closet, before?.closet))})`, transformOrigin: tall ? "top center" : "top left", display: "flex", gap: 10 * u }}>
        {now.day ? <div style={{ ...pill, ...text(28, "#ffc83c") }}>DAY {now.day}/7</div> : null}
        {now.level !== undefined ? <div style={{ ...pill, ...text(28, "#7ae8ff") }}>STUDIO LV {now.level}</div> : null}
        {now.cash !== undefined ? <div style={{ ...pill, ...text(28, "#5dff7a") }}>${nf(mix(before?.cash, now.cash))}</div> : null}
        {now.closet ? (
          <div style={{ ...pill, background: now.closet.gold ? "rgba(58,36,8,0.88)" : "rgba(42,10,72,0.88)", borderColor: now.closet.gold ? "#ffe066" : "#ffd23c", display: "flex", flexDirection: "column", alignItems: "center", padding: `${6 * u}px ${22 * u}px` }}>
            <div style={text(30, "#ffd84c")}>LEVEL {nf(mix(before?.closet?.level ?? now.closet.level, now.closet.level))}</div>
            {now.closet.name ? <div style={text(18, "#ffffff")}>{now.closet.name}</div> : null}
          </div>
        ) : null}
      </div>
      {now.fans ? (
        <div style={{ position: "absolute", right: tall ? undefined : 24 * u, left: tall ? width / 2 : undefined, top: tall ? height * 0.035 + 62 * u : 20 * u, transform: `translateX(${tall ? "-50%" : "0"}) scale(${bump(changed(now.fans, before?.fans))})`, transformOrigin: tall ? "top center" : "top right", ...pill, display: "flex", gap: 18 * u, alignItems: "center" }}>
          <div style={{ textAlign: "center" }}><div style={text(19, "#c9a2ff")}>BRIAN</div><div style={text(30, changed(now.fans[0], before?.fans?.[0]) ? "#5dff7a" : "#fff")}>{nf(mix(before?.fans?.[0], now.fans[0]))}</div></div>
          <div style={text(20, "#ffc83c")}>VS</div>
          <div style={{ textAlign: "center" }}><div style={text(19, "#ff6a60")}>KYLE</div><div style={text(30)}>{nf(mix(before?.fans?.[1], now.fans[1]))}</div></div>
        </div>
      ) : null}
    </>
  ) : null;

  const layers = overlays.filter((o) => frame >= o.f0 && frame < o.f1).map((o, k) => {
    const age = frame - o.f0, left = o.f1 - frame;
    const pop = spring({ frame: age, fps, config: { damping: 11, stiffness: 190 } });
    const out = Math.min(1, left / 6);
    const center: React.CSSProperties = { position: "absolute", left: 0, width, textAlign: "center" };
    if (o.kind === "fade") return <div key={k} style={{ position: "absolute", inset: 0, background: o.color ?? "#000", opacity: interpolate(age, [0, (o.f1 - o.f0) / 2, o.f1 - o.f0], [0, 1, 0]) }} />;
    if (o.kind === "flash") return <div key={k} style={{ position: "absolute", inset: 0, background: o.color ?? "#fff", opacity: 0.55 * Math.max(0, 1 - age / Math.max(1, o.f1 - o.f0)) }} />;
    if (o.kind === "banner") return (
      <div key={k} style={{ ...center, top: height * (tall ? 0.19 : 0.13), transform: `scale(${0.4 + 0.6 * pop}) rotate(-3deg)`, opacity: out }}>
        <div style={{ ...text((tall ? 78 : 88) * (tall && (o.text?.length ?? 0) > 18 ? 0.72 : Math.min(1, (tall ? 13 : 17) / Math.max(1, o.text?.length ?? 1))), o.color ?? "#ffd23c"), ...(tall && (o.text?.length ?? 0) > 18 ? { whiteSpace: "normal" as const, maxWidth: width * 0.9, textAlign: "center" as const, lineHeight: 1.1 } : {}) }}>{o.text}</div>
        {o.sub ? <div style={text(34)}>{o.sub}</div> : null}
      </div>
    );
    if (o.kind === "name") return (
      <div key={k} style={{ position: "absolute", left: tall ? width * 0.07 : 40 * u, top: height * (tall ? 0.6 : 0.56), transform: `translateX(${(1 - pop) * -420 * u}px)`, opacity: out, ...pill }}>
        <div style={text(40, o.color ?? "#ffc83c")}>{o.text}</div>
        {o.sub ? <div style={text(21)}>{o.sub}</div> : null}
      </div>
    );
    if (o.kind === "rec") {
      const m = 34 * u, L = 70 * u, t = 6 * u;
      const corner = (x: "left" | "right", y: "top" | "bottom") => <div key={x + y} style={{ position: "absolute", [x]: m, [y]: m, width: L, height: L, [`border${x === "left" ? "Left" : "Right"}`]: `${t}px solid #fff`, [`border${y === "top" ? "Top" : "Bottom"}`]: `${t}px solid #fff` } as React.CSSProperties} />;
      const secs = Math.floor(age / fps);
      return (
        <div key={k} style={{ position: "absolute", inset: 0 }}>
          {corner("left", "top")}{corner("right", "top")}{corner("left", "bottom")}{corner("right", "bottom")}
          <div style={{ position: "absolute", left: m + 24 * u, bottom: m + 20 * u, display: "flex", gap: 10 * u, alignItems: "center" }}>
            <div style={{ width: 22 * u, height: 22 * u, borderRadius: "50%", background: "#ff3b30", opacity: Math.floor(age / 15) % 2 ? 0.25 : 1 }} />
            <div style={text(30)}>REC 00:{String(secs).padStart(2, "0")}</div>
          </div>
        </div>
      );
    }
    if (o.kind === "rarity") return (
      <div key={k} style={{ ...center, top: height * (tall ? 0.2 : 0.1), transform: `scale(${0.3 + 0.7 * pop})`, opacity: out }}>
        <div style={{ display: "inline-block", ...pill, borderColor: o.color ?? "#aaa", borderWidth: 6 * u }}>
          <div style={text(52, o.color ?? "#cfd2da")}>★ {o.text} ★</div>
          {o.sub ? <div style={text(24)}>{o.sub}</div> : null}
        </div>
      </div>
    );
    if (o.kind === "number") return (
      <div key={k} style={{ ...center, top: height * (tall ? 0.2 : 0.12), transform: `scale(${0.6 + 0.4 * pop})`, opacity: out }}>
        <div style={text(tall ? 90 : 104, o.color ?? "#5dff7a")}>{o.text}</div>
        {o.sub ? <div style={text(34)}>{o.sub}</div> : null}
      </div>
    );
    if (o.kind === "choice") {
      const card = (label: string, big: string, color: string, side: -1 | 1) => (
        <div style={{ ...pill, borderColor: color, borderWidth: 6 * u, textAlign: "center", transform: `translateX(${(1 - pop) * side * 500 * u}px) rotate(${side * 3}deg)` }}>
          <div style={text(26)}>{label}</div>
          <div style={text(tall ? 52 : 62, color)}>{big}</div>
        </div>
      );
      return (
        <div key={k} style={{ position: "absolute", left: 0, width, top: height * (tall ? 0.18 : 0.12), display: "flex", justifyContent: "center", alignItems: "center", gap: 30 * u, opacity: out }}>
          {card("SAVE", "BERT", "#5dff7a", -1)}
          <div style={text(48, "#ff6a60")}>OR</div>
          {card("SAVE THE", "CAMERA", "#ffc53d", 1)}
        </div>
      );
    }
    if (o.kind === "live") return (
      <div key={k} style={{ position: "absolute", left: tall ? width / 2 : 24 * u, top: tall ? height * 0.17 : 84 * u, transform: `translateX(${tall ? "-50%" : "0"}) scale(${pop})`, transformOrigin: "top left", display: "flex", gap: 10 * u }}>
        <div style={{ ...pill, borderColor: "#ff3b30", background: "#ff3b30", ...text(28) }}>● LIVE</div>
        <div style={{ ...pill, borderColor: "#ff3b30", ...text(28) }}>{o.text} watching</div>
      </div>
    );
    return (
      <div key={k} style={{ position: "absolute", inset: 0, background: `rgba(10,8,20,${Math.min(0.72, age / 20)})` }}>
        <div style={{ ...center, top: height * 0.26, transform: `scale(${0.6 + 0.4 * pop})` }}>
          <div style={text(tall ? 80 : 100, "#ffc83c")}>STUDIO EMPIRE</div>
          <div style={text(38)}>{o.text ?? "Build your own studio"}</div>
          <div style={{ display: "inline-block", marginTop: 26 * u, ...pill, background: "#22c55e", borderColor: "#fff" }}>
            <div style={text(34)}>{o.sub ?? "PLAY NOW ON ROBLOX"}</div>
          </div>
        </div>
      </div>
    );
  });

  return <>{board}{layers}</>;
};
