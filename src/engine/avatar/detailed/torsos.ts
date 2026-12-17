// Torsos of the detailed model other than the varsity jacket: plain tee, striped knit, plaid flannel and belted coat.
// Fabric is painted at a fixed pixel density, so stripes and plaid squares keep their size on the front, sides and back.
import * as THREE from "three";
import type { CharacterDef } from "../../../schema/cast";
import { cloth, matte, mesh, paintInitials, rblock, ribbon, shade, type V3 } from "./shapes";

type Torso = CharacterDef["outfit"]["torso"];
type Face = "front" | "back" | "side";
type Frame = { hipY: number; top: number; w: number; d: number };
const PX = 320; // texture pixels per stud
const CREAM = "#e9e1cf";

type Ctx = CanvasRenderingContext2D;
/** fine vertical ribs, like knitted fabric */
const knit = (g: Ctx, w: number, h: number, a = 0.05) => {
  g.fillStyle = `rgba(0,0,0,${a})`; for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 2, h);
  g.fillStyle = `rgba(255,255,255,${a * 0.8})`; for (let x = 3; x < w; x += 6) g.fillRect(x, 0, 1, h);
};
/** diagonal twill threads, like flannel */
const twill = (g: Ctx, w: number, h: number) => {
  g.strokeStyle = "rgba(0,0,0,0.07)"; g.lineWidth = 1;
  for (let k = -h; k < w; k += 5) { g.beginPath(); g.moveTo(k, h); g.lineTo(k + h, 0); g.stroke(); }
};
/** a few soft vertical folds and a crease above the hem, in fixed places so frames never change */
const folds = (g: Ctx, w: number, h: number, count: number, a: number) => {
  for (let i = 0; i < count; i++) {
    const x = w * ((i + 0.5 + (i % 2 ? 0.18 : -0.12)) / count), fw = w * 0.1;
    const gr = g.createLinearGradient(x - fw, 0, x + fw, 0);
    gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(0.5, `rgba(0,0,0,${a})`); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(x - fw, h * 0.12, fw * 2, h * 0.8);
  }
  const hem = g.createLinearGradient(0, h * 0.82, 0, h); hem.addColorStop(0, "rgba(0,0,0,0)"); hem.addColorStop(1, `rgba(0,0,0,${a * 1.6})`);
  g.fillStyle = hem; g.fillRect(0, h * 0.82, w, h * 0.18);
};

const paint = (p: Torso, face: Face, off = 0, full = 0) => (g: Ctx, w: number, h: number) => {
  const H = full || h; // height of the whole torso in pixels; `off` = pixels between the torso top and the top of this piece
  if (p.kind === "stripes") {
    const n = p.bands ?? 7; g.fillStyle = p.color2;
    for (let i = 0; i < n; i++) g.fillRect(0, ((i * 2 + 1) / (n * 2)) * H - off, w, H / (n * 2));
    knit(g, w, h, 0.06); folds(g, w, h, face === "side" ? 2 : 4, 0.07);
  } else if (p.kind === "plaid") {
    const cell = 0.5 * PX, wide = 0.17 * PX, thin = 0.025 * PX;
    const y0 = ((cell * 0.35 - off) % cell + cell) % cell - cell;
    g.globalAlpha = 0.8; g.fillStyle = p.color2;
    for (let x = cell * 0.2; x < w; x += cell) g.fillRect(x, 0, wide, h);
    for (let y = y0; y < h; y += cell) g.fillRect(0, y, w, wide);
    g.globalAlpha = 0.55; g.fillStyle = shade(p.color, 0.3, -0.1);
    for (let x = cell * 0.2 + wide + cell * 0.11; x < w; x += cell) g.fillRect(x, 0, thin, h);
    for (let y = y0 + wide + cell * 0.11; y < h; y += cell) g.fillRect(0, y, w, thin);
    g.globalAlpha = 1; twill(g, w, h); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
  } else if (p.kind === "bomber") { // colour block: the upper part `color`, the lower part `color2`, cut on a slant in front and level behind
    g.fillStyle = p.color2; g.fillRect(0, 0, w, h);
    g.fillStyle = p.color; g.beginPath();
    if (face === "front") { g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, 0.82 * h); g.lineTo(w * 0.625, 0.2 * h); g.lineTo(w * 0.375, 0.2 * h); g.lineTo(0, 0.82 * h); }
    else { const v = face === "back" ? 0.4 : 0.5; g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, v * h); g.lineTo(0, v * h); }
    g.closePath(); g.fill();
    knit(g, w, h, 0.03); folds(g, w, h, face === "side" ? 2 : 4, 0.09);
    if (face === "front") { // the tee showing through the open jacket
      const tw = 0.2625 * w; g.fillStyle = p.strip; g.fillRect(w / 2 - tw / 2, 0.03 * h, tw, 0.97 * h);
      g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(w / 2 - tw / 2, 0.03 * h, tw, 0.05 * h); folds(g, w, h, 0, 0);
    }
  } else if (p.kind === "overshirt") { // the tee in a wide V down the front, a yoke seam across the back
    knit(g, w, h, 0.025); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    if (face === "front") { const tw = 0.34 * w; g.fillStyle = p.strip; g.beginPath(); g.moveTo(w / 2 - tw / 2, 0); g.lineTo(w / 2 + tw / 2, 0); g.lineTo(w / 2 + tw / 2, h); g.lineTo(w / 2 - tw / 2, h); g.closePath(); g.fill(); knit(g, w, h, 0.02); g.fillStyle = "rgba(0,0,0,0.1)"; g.fillRect(w / 2 - tw / 2, 0, tw, 0.05 * h); }
    if (face === "back") { g.strokeStyle = "rgba(0,0,0,0.18)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, 0.17 * h); g.lineTo(w / 2, 0.27 * h); g.lineTo(w, 0.17 * h); g.stroke(); }
  } else if (p.kind === "jersey") {
    knit(g, w, h, 0.03); folds(g, w, h, face === "side" ? 2 : 4, 0.07);
    const stripe = (x: number, sw: number, c: string) => { g.fillStyle = c; g.fillRect(x, 0, sw, h); };
    if (face === "side") { stripe(w * 0.3, w * 0.14, p.trim); stripe(w * 0.5, w * 0.07, "#ffffff"); stripe(w * 0.62, w * 0.07, p.trim); }
    else {
      const l = p.letters, size = w * 0.46, y = h * (face === "front" ? 0.56 : 0.5);
      paintInitials(g, l.text, w / 2 + 6, y + 9, size, l.outline ?? "#3a1060", l.outline ?? "#3a1060");
      paintInitials(g, l.text, w / 2, y, size, l.color, "#ffffff");
      for (const [dy, c] of [[0.82, p.trim], [0.875, "#ffffff"]] as const) { g.fillStyle = c; g.fillRect(0, h * dy, w, h * 0.035); }
      if (face === "front") { // V neck
        g.lineJoin = "miter"; for (const [lw, c] of [[w * 0.085, p.trim], [w * 0.03, "#ffffff"]] as const) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(w * 0.32, -4); g.lineTo(w / 2, h * 0.2); g.lineTo(w * 0.68, -4); g.stroke(); }
      }
    }
  } else if (p.kind === "coat") {
    knit(g, w, h, 0.025); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    g.fillStyle = "rgba(0,0,0,0.3)"; if (face === "front") g.fillRect(w / 2 - 1.5, 0, 3, h); // front seam
  } else if (p.kind === "police") {
    twill(g, w, h); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    if (face === "front") {
      // Crisp button placket down center
      g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(w * 0.46, 0, w * 0.08, h);
      g.strokeStyle = "rgba(255,255,255,0.08)"; g.lineWidth = 2;
      g.strokeRect(w * 0.46, 0, w * 0.08, h);
      // Twin buttoned chest pockets
      for (const px of [w * 0.11, w * 0.61]) {
        g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(px, h * 0.34, w * 0.28, h * 0.28);
        g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; g.strokeRect(px, h * 0.34, w * 0.28, h * 0.28);
        // Pointed pocket flap
        g.fillStyle = "rgba(255,255,255,0.06)";
        g.beginPath(); g.moveTo(px, h * 0.34); g.lineTo(px + w * 0.28, h * 0.34);
        g.lineTo(px + w * 0.28, h * 0.41); g.lineTo(px + w * 0.14, h * 0.45); g.lineTo(px, h * 0.41); g.closePath(); g.fill();
        g.strokeStyle = "rgba(0,0,0,0.28)"; g.stroke();
      }
      // Brass nametag above viewer's left / wearer's right pocket
      const tag = p.tag ?? "OFFICER";
      g.fillStyle = "#14161c"; g.fillRect(w * 0.105, h * 0.23, w * 0.30, h * 0.082);
      g.strokeStyle = p.badge ?? "#f2c23a"; g.lineWidth = 3; g.strokeRect(w * 0.105, h * 0.23, w * 0.30, h * 0.082);
      g.fillStyle = p.badge ?? "#f8d45c"; g.font = `900 ${Math.round(h * 0.046)}px Arial`;
      g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(tag, w * 0.255, h * 0.273);
    } else if (face === "back") {
      // Crisp "POLICE" stencil across upper back
      g.fillStyle = "rgba(244,246,252,0.88)"; g.font = `900 ${Math.round(w * 0.17)}px Arial`;
      g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText("POLICE", w / 2, h * 0.30);
    }
  } else if (p.kind === "soccer") {
    // Optional iconic vertical stripes (e.g. Argentina #10 Messi sky-blue & white!)
    if (p.stripe2 && face !== "side") {
      g.fillStyle = p.stripe2;
      const bw = w / 5;
      g.fillRect(bw * 0.5, 0, bw, h);
      g.fillRect(bw * 2.0, 0, bw, h);
      g.fillRect(bw * 3.5, 0, bw, h);
    }
    // Sleek athletic micro-mesh polyester knit + subtle vertical folds
    knit(g, w, h, 0.022);
    folds(g, w, h, face === "side" ? 2 : 4, 0.055);
    const accent = p.accent ?? p.trim;
    const numCol = p.numberColor ?? "#ffffff";
    const numOut = p.numberOutline ?? shade(p.color, -0.35);
    if (face === "side") {
      // Sleek tapered athletic side-panel stripes
      g.fillStyle = p.trim; g.fillRect(w * 0.38, 0, w * 0.12, h);
      g.fillStyle = accent; g.fillRect(w * 0.54, 0, w * 0.06, h);
    } else if (face === "front") {
      // Subtle tonal diagonal chest sheen stripes (modern pro jersey weave)
      g.fillStyle = "rgba(255,255,255,0.045)";
      for (let sx = -h; sx < w; sx += w * 0.14) {
        g.beginPath(); g.moveTo(sx, h); g.lineTo(sx + w * 0.06, h); g.lineTo(sx + h * 0.32 + w * 0.06, 0); g.lineTo(sx + h * 0.32, 0); g.closePath(); g.fill();
      }
      // Crisp V-neck athletic collar print
      g.lineJoin = "round";
      g.strokeStyle = p.trim; g.lineWidth = w * 0.075;
      g.beginPath(); g.moveTo(w * 0.30, -4); g.lineTo(w * 0.5, h * 0.16); g.lineTo(w * 0.70, -4); g.stroke();
      g.strokeStyle = accent; g.lineWidth = w * 0.024;
      g.beginPath(); g.moveTo(w * 0.33, -4); g.lineTo(w * 0.5, h * 0.13); g.lineTo(w * 0.67, -4); g.stroke();
      // Embroidered team shield crest on wearer's left chest (viewer right)
      const cx = w * 0.75, cy = h * 0.255, cr = w * 0.095;
      g.save();
      g.fillStyle = p.crest ?? accent;
      g.beginPath();
      g.moveTo(cx, cy - cr); g.lineTo(cx + cr * 0.85, cy - cr * 0.62);
      g.quadraticCurveTo(cx + cr * 0.85, cy + cr * 0.55, cx, cy + cr * 1.05);
      g.quadraticCurveTo(cx - cr * 0.85, cy + cr * 0.55, cx - cr * 0.85, cy - cr * 0.62);
      g.closePath(); g.fill();
      g.strokeStyle = p.trim; g.lineWidth = Math.max(2, w * 0.014); g.stroke();
      // Mini stylized gold star above crest + diagonal sash inside shield
      g.fillStyle = "#f8ca36";
      g.beginPath(); g.arc(cx, cy - cr * 1.24, cr * 0.22, 0, Math.PI * 2); g.fill();
      g.fillStyle = p.trim; g.fillRect(cx - cr * 0.42, cy - cr * 0.16, cr * 0.84, cr * 0.26);
      g.restore();
      // Subtle athletic sponsor/kit mark on wearer's right chest (viewer left)
      g.fillStyle = p.trim;
      g.beginPath();
      g.moveTo(w * 0.17, h * 0.265); g.quadraticCurveTo(w * 0.25, h * 0.225, w * 0.34, h * 0.245);
      g.quadraticCurveTo(w * 0.25, h * 0.265, w * 0.17, h * 0.285); g.closePath(); g.fill();
      // Bold, crisp straight athletic chest number ("10" / "9") aligned on a clean pro sports baseline!
      const numSize = Math.round(p.number.length >= 2 ? w * 0.36 : w * 0.40);
      const ny = h * 0.61;
      g.save();
      g.font = `900 ${numSize}px Impact, 'Arial Black', sans-serif`;
      g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
      g.fillStyle = "rgba(0,0,0,0.22)"; g.fillText(p.number, w / 2 + 5, ny + 6);
      g.lineWidth = Math.max(8, numSize * 0.085); g.strokeStyle = numOut; g.strokeText(p.number, w / 2, ny);
      g.fillStyle = numCol; g.fillText(p.number, w / 2, ny);
      g.restore();
      // Thin lower athletic hem trim
      g.fillStyle = p.trim; g.fillRect(0, h * 0.90, w, h * 0.025);
    } else { // back: giant straight pro jersey number + collar stripe
      g.fillStyle = p.trim; g.fillRect(w * 0.30, 0, w * 0.40, h * 0.055);
      const numSize = Math.round(p.number.length >= 2 ? w * 0.46 : w * 0.52);
      const ny = h * 0.54;
      g.save();
      g.font = `900 ${numSize}px Impact, 'Arial Black', sans-serif`;
      g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
      g.fillStyle = "rgba(0,0,0,0.22)"; g.fillText(p.number, w / 2 + 6, ny + 7);
      g.lineWidth = Math.max(9, numSize * 0.085); g.strokeStyle = numOut; g.strokeText(p.number, w / 2, ny);
      g.fillStyle = numCol; g.fillText(p.number, w / 2, ny);
      g.restore();
      g.fillStyle = p.trim; g.fillRect(0, h * 0.90, w, h * 0.025);
    }
  } else if (p.kind === "kimono") {
    // Traditional heavyweight woven sashiko karate/kung-fu gi fabric!
    twill(g, w, h); folds(g, w, h, face === "side" ? 2 : 5, 0.13);
    // Subtle diamond quilted gi weave texture across upper chest & back
    g.strokeStyle = "rgba(255,255,255,0.055)";
    g.lineWidth = 1.5;
    for (let k = -h; k < w + h; k += 18) {
      g.beginPath(); g.moveTo(k, 0); g.lineTo(k + h * 0.55, h * 0.55); g.stroke();
      g.beginPath(); g.moveTo(k, h * 0.55); g.lineTo(k + h * 0.55, 0); g.stroke();
    }
    const trim = p.trim ?? "#f5f1e6";
    const acc = p.accent ?? "#f2ba2c";
    if (face === "front") {
      // Crisp traditional ivory-white inner juban collar V-opening
      g.fillStyle = trim;
      g.beginPath();
      g.moveTo(w * 0.30, 0);
      g.lineTo(w * 0.70, 0);
      g.lineTo(w * 0.50, h * 0.42);
      g.closePath();
      g.fill();
      // Asymmetrical traditional kimono wrap (wearer's left lapel crossing cleanly over right down to waist!)
      g.strokeStyle = trim;
      g.lineWidth = Math.max(8, w * 0.042);
      g.beginPath();
      g.moveTo(w * 0.28, 0); g.lineTo(w * 0.56, h * 0.52);
      g.moveTo(w * 0.72, 0); g.lineTo(w * 0.34, h * 0.76);
      g.stroke();
      // Crisp golden master trim stripe bordering the white kimono collar!
      g.strokeStyle = acc;
      g.lineWidth = Math.max(3, w * 0.015);
      g.beginPath();
      g.moveTo(w * 0.24, 0); g.lineTo(w * 0.53, h * 0.54);
      g.moveTo(w * 0.76, 0); g.lineTo(w * 0.37, h * 0.79);
      g.stroke();
      // Embroidered golden martial-arts dojo crest (sun-ring & kanji-style emblem) on chest
      const cx = w * 0.78, cy = h * 0.36, cr = w * 0.088;
      g.strokeStyle = acc; g.lineWidth = 4;
      g.beginPath(); g.arc(cx, cy, cr, 0, Math.PI * 2); g.stroke();
      g.fillStyle = acc;
      g.beginPath(); g.arc(cx, cy, cr * 0.34, 0, Math.PI * 2); g.fill();
    } else if (face === "back") {
      // Crisp embroidered golden dojo master emblem centered on upper back!
      const cx = w * 0.5, cy = h * 0.34, cr = w * 0.16;
      g.strokeStyle = acc; g.lineWidth = 5;
      g.beginPath(); g.arc(cx, cy, cr, 0, Math.PI * 2); g.stroke();
      g.strokeStyle = trim; g.lineWidth = 2.5;
      g.beginPath(); g.arc(cx, cy, cr * 0.72, 0, Math.PI * 2); g.stroke();
      g.fillStyle = acc;
      g.beginPath(); g.arc(cx, cy, cr * 0.28, 0, Math.PI * 2); g.fill();
    }
  } else if (p.kind === "hoodie") {
    knit(g, w, h, 0.025); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    if (face === "front" && p.letters) {
      // Subtle embroidered mini-crest on wearer's left chest (small & chic, clears drawstrings cleanly)
      const cx = w * 0.77, cy = h * 0.29, r = w * 0.105;
      const outline = p.letters.outline ?? "#521179";
      g.save();
      g.fillStyle = outline;
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill();
      g.strokeStyle = p.letters.color;
      g.lineWidth = Math.max(2, w * 0.011);
      g.beginPath(); g.arc(cx, cy, r * 0.87, 0, Math.PI * 2); g.stroke();
      paintInitials(g, p.letters.text, cx, cy + r * 0.05, r * 0.96, p.letters.color, outline);
      // Tiny cute 4-point sparkle accent beside the crest
      const sx = cx + r * 0.92, sy = cy - r * 0.82, sr = r * 0.28;
      g.fillStyle = p.letters.color;
      g.beginPath();
      g.moveTo(sx, sy - sr); g.quadraticCurveTo(sx, sy, sx + sr, sy);
      g.quadraticCurveTo(sx, sy, sx, sy + sr); g.quadraticCurveTo(sx, sy, sx - sr, sy);
      g.quadraticCurveTo(sx, sy, sx, sy - sr); g.fill();
      g.restore();
    }
  } else { // plain (with optional iconic prints: MrBeast cyan panther tee, c00lkidd classic red text!)
    knit(g, w, h, 0.02); folds(g, w, h, face === "side" ? 2 : 4, 0.09);
    if (p.kind === "plain" && p.print === "mrbeast" && face === "front") {
      // Iconic MrBeast cyan roaring panther silhouette + hot-pink lightning eye bolt!
      const cx = w * 0.50, cy = h * 0.50, r = w * 0.25;
      g.save();
      // Cyan panther head polygon
      g.fillStyle = "#32d4f5";
      g.beginPath();
      g.moveTo(cx - r * 0.92, cy - r * 0.65); // back ear
      g.lineTo(cx - r * 0.22, cy - r * 0.85); // crown
      g.lineTo(cx + r * 0.42, cy - r * 0.58); // brow
      g.lineTo(cx + r * 0.98, cy - r * 0.10); // snout tip
      g.lineTo(cx + r * 0.78, cy + r * 0.16); // upper lip
      g.lineTo(cx + r * 0.28, cy + r * 0.12); // mouth roof
      g.lineTo(cx + r * 0.72, cy + r * 0.52); // lower jaw
      g.lineTo(cx + r * 0.22, cy + r * 0.85); // chin
      g.lineTo(cx - r * 0.42, cy + r * 0.62); // cheek
      g.lineTo(cx - r * 0.72, cy + r * 0.05);
      g.closePath();
      g.fill();
      g.strokeStyle = "#082032"; g.lineWidth = Math.max(4, w * 0.014); g.stroke();
      // White fangs in open roaring mouth
      g.fillStyle = "#ffffff";
      g.beginPath(); g.moveTo(cx + r * 0.52, cy + r * 0.14); g.lineTo(cx + r * 0.60, cy + r * 0.34); g.lineTo(cx + r * 0.68, cy + r * 0.14); g.closePath(); g.fill();
      g.beginPath(); g.moveTo(cx + r * 0.36, cy + r * 0.48); g.lineTo(cx + r * 0.46, cy + r * 0.30); g.lineTo(cx + r * 0.54, cy + r * 0.50); g.closePath(); g.fill();
      // Iconic hot-pink lightning bolt streaking across panther eye!
      g.fillStyle = "#ff2e82";
      g.beginPath();
      g.moveTo(cx - r * 1.05, cy - r * 0.12);
      g.lineTo(cx + r * 0.15, cy - r * 0.42);
      g.lineTo(cx + r * 0.02, cy - r * 0.22);
      g.lineTo(cx + r * 0.58, cy - r * 0.28);
      g.lineTo(cx - r * 0.18, cy + r * 0.04);
      g.lineTo(cx - r * 0.05, cy - r * 0.14);
      g.closePath();
      g.fill();
      g.restore();
    } else if (p.kind === "plain" && p.print === "c00lkidd" && face === "front") {
      // Classic creepy c00lkidd chest graffiti: "team c00lkidd / join today!"
      g.save();
      g.fillStyle = "rgba(18, 4, 4, 0.88)";
      g.textAlign = "center"; g.textBaseline = "middle";
      g.font = `700 ${Math.round(w * 0.135)}px 'Comic Sans MS', 'Trebuchet MS', sans-serif`;
      g.fillText("team c00lkidd", w * 0.50, h * 0.40);
      g.fillText("join today!", w * 0.50, h * 0.60);
      g.restore();
    }
  }
};

/** soft creases across a sleeve or trouser leg, as curved dark lines near `y` (pixels from the top of the piece) */
export const creases = (g: Ctx, w: number, ys: number[], a = 0.16) => {
  g.strokeStyle = `rgba(0,0,0,${a})`; g.lineWidth = 3; g.lineCap = "round";
  ys.forEach((y, i) => { g.beginPath(); g.moveTo(w * 0.04, y); g.quadraticCurveTo(w * 0.5, y + (i % 2 ? 7 : 11), w * 0.96, y); g.stroke(); });
};
/** ribbed band (hems and cuffs) in `color` */
export const ribMat = (color: string, key = "") => cloth(color, "rib" + key, 256, 64, (g, tw, th) => { knit(g, tw, th, 0.12); });
/** woven fabric with twill threads, for trousers */
export const twillCloth = (color: string, key: string, w = 256, h = 256, paintOver?: (g: Ctx, w: number, h: number) => void) =>
  cloth(color, "twill" + key, w, h, (g, tw, th) => { twill(g, tw, th); paintOver?.(g, tw, th); });

/**
 * Sleeve fabric for the detailed model (not the varsity jacket). Carries on the torso's stripes or plaid when the sleeve
 * is the shirt's own colour; otherwise plain cloth with the torso's weave. `crease` puts folds at the elbow end.
 */
export const sleeveCloth = (def: CharacterDef, w: number, h: number, topY: number, torsoTop: number, torsoH: number, crease: "none" | "bottom" | "top", sx: 1 | -1 = 1): THREE.Material | THREE.Material[] => {
  const p = def.outfit.torso, s = def.outfit.sleeves ?? { color: p.color };
  if (p.kind === "bomber") { // upper arm in `color`, lower arm in `lower`, cut on a slant that carries on from the jacket
    const lower = s.lower ?? p.color2, upper = s.color, wp = Math.round(w * PX), hp = Math.round(h * PX);
    const face = (f: "front" | "back" | "outer" | "inner") => cloth(upper, `bsl${upper}${lower}${f}${sx}|${topY.toFixed(2)}|${h.toFixed(2)}|${crease}`, wp, hp, (g, tw, th) => {
      const px = (y: number) => (topY - y) * PX, at = (t: number) => px(3.34 + (2.96 - 3.34) * t);
      g.fillStyle = lower; g.fillRect(0, 0, tw, th); g.fillStyle = upper; g.beginPath();
      const t0 = f === "front" ? (sx > 0 ? 0 : 1) : f === "back" ? (sx > 0 ? 1 : 0) : f === "outer" ? 1 : 0, t1 = f === "outer" || f === "inner" ? t0 : 1 - t0;
      g.moveTo(0, 0); g.lineTo(tw, 0); g.lineTo(tw, at(t1)); g.lineTo(0, at(t0)); g.closePath(); g.fill();
      knit(g, tw, th, 0.03); folds(g, tw, th, 2, 0.06);
      creases(g, tw, crease === "bottom" ? [th - 0.12 * PX, th - 0.2 * PX] : crease === "top" ? [0.1 * PX, 0.18 * PX] : []);
    });
    return [face(sx > 0 ? "outer" : "inner"), face(sx > 0 ? "inner" : "outer"), matte({ color: upper }), matte({ color: lower }), face("front"), face("back")];
  }
  const same = (p.kind === "stripes" || p.kind === "plaid") && s.color.toLowerCase() === p.color.toLowerCase();
  const off = (torsoTop - topY) * PX, wp = Math.round(w * PX), hp = Math.round(h * PX);
  const ys = crease === "bottom" ? [hp - 0.12 * PX, hp - 0.2 * PX, hp - 0.27 * PX] : crease === "top" ? [0.1 * PX, 0.18 * PX, 0.25 * PX] : [];
  return cloth(s.color, `sleeve${JSON.stringify(p)}${s.color}|${off.toFixed(1)}|${h.toFixed(2)}|${crease}`, wp, hp, (g, tw, th) => {
    if (same) paint(p, "side", off, torsoH * PX)(g, tw, th);
    else { if (p.kind === "plaid") twill(g, tw, th); else knit(g, tw, th, 0.025); folds(g, tw, th, 2, 0.06); }
    creases(g, tw, ys);
  });
};

export const buildOtherTorso = (def: CharacterDef, f: Frame) => {
  const grp = new THREE.Group(), p = def.outfit.torso, color = p.color;
  const { hipY, top, w, d } = f, h = top - hipY, midY = hipY + h / 2, front = d / 2;
  const fabric = (face: Face) => {
    const m = cloth(color, `${JSON.stringify(p)}|${face}`, Math.round((face === "side" ? d : w) * PX), Math.round(h * PX), paint(p, face));
    if (p.kind === "soccer" || p.kind === "kimono") {
      return new THREE.MeshPhysicalMaterial({
        map: m.map, bumpMap: m.map, bumpScale: 0.015,
        roughness: p.kind === "kimono" ? 0.62 : 0.56, metalness: 0.02,
        sheen: 0.16, sheenRoughness: 0.68,
        sheenColor: new THREE.Color(color).offsetHSL(0, 0.02, 0.16),
      });
    }
    return m;
  };
  const topM = p.kind === "soccer" || p.kind === "kimono" ? new THREE.MeshPhysicalMaterial({ color, roughness: 0.60, metalness: 0.02 }) : matte({ color });
  mesh(grp, rblock(w, h, d, 0.075), [fabric("side"), fabric("side"), topM, topM, fabric("front"), fabric("back")], [0, midY, 0]);

  const ribs = (c: string, key: string) => cloth(c, key, 256, 64, (g, tw, th) => knit(g, tw, th, 0.12));
  const hemBand = (c: string, hgt = 0.15, grow = 0.035) => mesh(grp, rblock(w + grow, hgt, d + grow, 0.045), ribs(c, "hem"), [0, hipY + hgt / 2, 0]);
  const crew = (c: string, rx = 0.53, rz = 0.4) => mesh(grp, new THREE.TorusGeometry(1, 0.09, 10, 40), ribs(c, "crew"), [0, top + 0.01, 0], [Math.PI / 2, 0, 0], [rx, rz, 1]);
  const ball = (x: number, y: number, z: number, r: number, c: string) => mesh(grp, new THREE.SphereGeometry(r, 14, 10), matte({ color: c, roughness: 0.4 }), [x, y, z], [0, 0, 0], [1, 1, 0.5]);
  // collar that stands up round the back of the neck and falls open in front, as on the varsity jacket
  const standCollar = (c: string) => {
    const path: V3[] = [[-0.19, 3.7, front + 0.06], [-0.34, 3.86, front + 0.07], [-0.52, 3.975, 0.27], [-0.55, 3.99, -0.18], [-0.36, 3.985, -0.455], [0, 3.975, -0.5], [0.36, 3.985, -0.455], [0.56, 3.99, -0.18], [0.54, 3.975, 0.27], [0.37, 3.86, front + 0.07], [0.215, 3.7, front + 0.06]];
    const out: V3[] = [[0, 0.15, 1], [-0.1, 0.45, 1], [-0.45, 1, 0.5], [-0.55, 1, -0.2], [-0.25, 0.8, -0.75], [0, 0.55, -1], [0.25, 0.8, -0.75], [0.55, 1, -0.2], [0.45, 1, 0.5], [0.1, 0.45, 1], [0, 0.15, 1]];
    mesh(grp, ribbon(path, out, 0.19, 0.08, 96), cloth(c, "collar", 128, 128, (g, tw, th) => twill(g, tw, th)));
  };

  if (p.kind === "hoodie") {
    const rib = shade(color, -0.015), edge = matte({ color: shade(color, 0.07), roughness: 0.9 });
    hemBand(rib, 0.24, 0.045);
    // kangaroo pocket: a panel that narrows upward, with a lit seam so it reads on black cloth
    const shape = new THREE.Shape([[-0.62, 0], [0.62, 0], [0.62, 0.2], [0.4, 0.55], [-0.4, 0.55], [-0.62, 0.2]].map(([x, y]) => new THREE.Vector2(x, y)));
    mesh(grp, new THREE.ExtrudeGeometry(shape, { depth: 0.05, bevelEnabled: false }), cloth(shade(color, 0.018), "kanga", 64, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [0, hipY + 0.25, front - 0.012]);
    for (const s of [-1, 1]) mesh(grp, rblock(0.02, 0.43, 0.02, 0.008), edge, [s * 0.51, hipY + 0.62, front + 0.04], [0, 0, s * 0.56]);
    mesh(grp, rblock(0.8, 0.02, 0.02, 0.008), edge, [0, hipY + 0.8, front + 0.04]);
    // the hood lying down the back, and its thick rolled edge round the neck
    mesh(grp, rblock(1.12, 0.62, 0.34, 0.16), cloth(shade(color, 0.085), "hood", 256, 128, (g, tw, th) => { knit(g, tw, th, 0.03); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(tw / 2 - 2, 0, 4, th); }), [0, top - 0.24, -front - 0.1]);
    const path: V3[] = [[-0.13, 3.72, front + 0.04], [-0.36, 3.9, front + 0.06], [-0.56, 4.0, 0.24], [-0.6, 4.03, -0.2], [-0.38, 4.05, -0.52], [0, 4.05, -0.6], [0.38, 4.05, -0.52], [0.6, 4.03, -0.2], [0.56, 4.0, 0.24], [0.36, 3.9, front + 0.06], [0.13, 3.72, front + 0.04]];
    const out: V3[] = [[0, 0.15, 1], [-0.1, 0.45, 1], [-0.45, 1, 0.5], [-0.55, 1, -0.2], [-0.25, 0.8, -0.75], [0, 0.55, -1], [0.25, 0.8, -0.75], [0.55, 1, -0.2], [0.45, 1, 0.5], [0.1, 0.45, 1], [0, 0.15, 1]];
    mesh(grp, ribbon(path, out, 0.24, 0.15, 96), cloth(shade(color, 0.075), "hoodrim", 256, 64, (g, tw, th) => knit(g, tw, th, 0.05)));
    // drawstrings with metal tips
    const cord = matte({ color: p.cord, roughness: 0.7, emissive: new THREE.Color(p.cord), emissiveIntensity: 0.12 }), tip = matte({ color: "#c9ced6", roughness: 0.3, metalness: 0.7 });
    for (const [s, low] of [[-1, 2.98], [1, 3.14]] as const) {
      const pts = [[s * 0.14, 3.74, front + 0.12], [s * 0.19, 3.55, front + 0.085], [s * 0.21, (3.55 + low) / 2, front + 0.06], [s * 0.19, low, front + 0.065]].map((q) => new THREE.Vector3(...(q as V3)));
      mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.028, 8), cord);
      mesh(grp, new THREE.CylinderGeometry(0.038, 0.038, 0.15, 10), tip, [s * 0.19, low - 0.07, front + 0.065]);
    }
  } else if (p.kind === "plain") {
    hemBand(shade(color, -0.03));
    crew(shade(color, -0.04));
    // stitched seam along the hem and a seam down each side of the chest
    mesh(grp, rblock(w + 0.005, 0.012, d + 0.005, 0.005), matte({ color: shade(color, -0.12) }), [0, hipY + 0.17, 0]);
  } else if (p.kind === "jersey") {
    hemBand(shade(color, -0.03));
  } else if (p.kind === "soccer") {
    const trimM = new THREE.MeshPhysicalMaterial({ color: p.trim, roughness: 0.54, metalness: 0.02 });
    const hemM = new THREE.MeshPhysicalMaterial({ color: shade(color, -0.02), roughness: 0.56 });
    mesh(grp, rblock(w + 0.03, 0.12, d + 0.03, 0.04), hemM, [0, hipY + 0.06, 0]);
    // Sleek raised athletic crew/V collar rim
    mesh(grp, new THREE.TorusGeometry(1, 0.085, 10, 40), trimM, [0, top + 0.012, 0], [Math.PI / 2, 0, 0], [0.54, 0.41, 1]);
    // Crisp shoulder accent stripes along top of shoulders
    for (const sx of [-1, 1]) {
      for (const dz of [-0.12, 0.12]) {
        mesh(grp, rblock(0.38, 0.025, 0.055, 0.01), trimM, [sx * 0.58, top + 0.008, dz]);
      }
    }
  } else if (p.kind === "stripes") {
    hemBand(color);
    crew(color);
    mesh(grp, rblock(w + 0.005, 0.012, d + 0.005, 0.005), matte({ color: shade(color, -0.12) }), [0, hipY + 0.17, 0]);
  } else if (p.kind === "plaid") {
    const dark = shade(color, -0.07), z = front + 0.012;
    standCollar(shade(p.color2, 0.02));
    // button placket down the middle
    mesh(grp, rblock(0.2, h - 0.1, 0.03, 0.01), cloth(dark, "placket", 128, 256, (g, tw, th) => twill(g, tw, th)), [0, midY - 0.03, z]);
    for (let i = 0; i < 5; i++) ball(0, top - 0.3 - i * 0.29, z + 0.02, 0.034, CREAM);
    // two chest pockets with a flap and a button
    for (const s of [-1, 1]) {
      const px = s * 0.43, py = top - 0.68;
      mesh(grp, rblock(0.37, 0.4, 0.03, 0.01), cloth(color, `pocket${s}`, 128, 128, (g, tw, th) => { g.globalAlpha = 0.62; g.fillStyle = p.color2; g.fillRect(tw * 0.2, 0, tw * 0.35, th); g.fillRect(0, th * 0.45, tw, th * 0.3); g.globalAlpha = 1; twill(g, tw, th); }), [px, py, front + 0.016]);
      mesh(grp, rblock(0.39, 0.11, 0.036, 0.012), cloth(dark, `flap${s}`, 128, 64, (g, tw, th) => twill(g, tw, th)), [px, py + 0.155, front + 0.03]);
      ball(px, py + 0.12, front + 0.052, 0.024, CREAM);
    }
    // untucked hem with a slight flare
    mesh(grp, rblock(w + 0.03, 0.12, d + 0.03, 0.04), cloth(color, "tail", 256, 64, paint(p, "front")), [0, hipY + 0.06, 0]);
  } else if (p.kind === "bomber") {
    const black = p.color2, metal = matte({ color: p.trim ?? "#c8ccd2", roughness: 0.3, metalness: 0.7 }), z = front + 0.012;
    standCollar(black);
    // zip tape down both edges of the opening, with a pull on one side
    for (const s of [-1, 1]) mesh(grp, rblock(0.055, h - 0.08, 0.04, 0.018), cloth(black, "tape", 64, 256, (g, tw, th) => knit(g, tw, th, 0.1)), [s * 0.2125, midY - 0.02, z]);
    mesh(grp, rblock(0.05, 0.14, 0.03, 0.012), metal, [0.2125, top - 0.24, z + 0.03]);
    // ribbed black hem with two red stripes, open in front where the tee hangs out
    const hemM = cloth(black, "bhem", 256, 64, (g, tw, th) => { knit(g, tw, th, 0.12); g.fillStyle = p.color; g.fillRect(0, th * 0.28, tw, th * 0.13); g.fillRect(0, th * 0.58, tw, th * 0.13); });
    for (const s of [-1, 1]) mesh(grp, rblock(0.6, 0.17, d + 0.04, 0.05), hemM, [s * 0.5, hipY + 0.085, 0]);
    mesh(grp, rblock(0.42, 0.17, d / 2 + 0.02, 0.05), hemM, [0, hipY + 0.085, -d / 4]);
  } else if (p.kind === "overshirt") {
    const dark = shade(color, -0.07), z = front + 0.012, btn = p.trim ?? shade(color, -0.25), open = 0.34 * w;
    // the two fronts of the shirt, standing a little proud of the tee, with a placket edge each
    for (const s of [-1, 1]) {
      const px = s * (open / 2 + (w - open) / 4 - 0.005), pw = (w - open) / 2 + 0.01;
      mesh(grp, rblock(pw, h - 0.06, 0.03, 0.012), cloth(color, "ofront" + s, 128, 256, (g, tw, th) => { knit(g, tw, th, 0.025); g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(s > 0 ? 0 : tw - 3, 0, 3, th); }), [px, midY, z + 0.004]);
      // chest pocket with a flap and a button
      const cx = s * (open / 2 + (w - open) / 4), cy = top - 0.62;
      mesh(grp, rblock(0.3, 0.32, 0.026, 0.01), cloth(shade(color, -0.025), "opocket", 128, 128, (g, tw, th) => { knit(g, tw, th, 0.025); g.strokeStyle = "rgba(0,0,0,0.22)"; g.lineWidth = 2; g.strokeRect(2, 2, tw - 4, th - 4); }), [cx, cy, z + 0.03]);
      mesh(grp, rblock(0.32, 0.11, 0.034, 0.012), cloth(dark, "oflap", 128, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [cx, cy + 0.11, z + 0.05]);
      ball(cx, cy + 0.1, z + 0.075, 0.024, btn);
      // collar folded back from the neck
      mesh(grp, rblock(0.3, 0.5, 0.04, 0.015), cloth(shade(color, 0.04), "olapel", 128, 256, (g, tw, th) => knit(g, tw, th, 0.03)), [s * (open / 2 + 0.06), top - 0.2, z + 0.04], [0, 0, -s * 0.42]);
    }
    standCollar(shade(color, 0.02));
    // the tee's hem showing under the shirt, and the shirt's own slightly flared hem
    mesh(grp, rblock(w + 0.012, 0.1, d + 0.012, 0.03), cloth(p.strip, "otee", 256, 64, (g, tw, th) => knit(g, tw, th, 0.02)), [0, hipY + 0.05, 0]);
    mesh(grp, rblock(w + 0.03, 0.06, d + 0.03, 0.025), cloth(color, "ohem", 256, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [0, hipY + 0.13, 0]);
  } else if (p.kind === "baker") {
    const apron = p.apron, ad = shade(apron, -0.12), z = front + 0.012, btn = p.trim ?? shade(color, -0.22);
    standCollar(shade(color, -0.02));
    mesh(grp, rblock(w + 0.03, 0.12, d + 0.03, 0.04), cloth(color, "bskirt", 256, 64, (g, tw, th) => knit(g, tw, th, 0.02)), [0, hipY + 0.06, 0]);
    // the double-breasted flap and two columns of buttons that show above the bib
    mesh(grp, rblock(0.5, h - 0.06, 0.024, 0.01), cloth(shade(color, 0.015), "flap", 128, 256, (g, tw, th) => { knit(g, tw, th, 0.02); g.fillStyle = "rgba(0,0,0,0.14)"; g.fillRect(0, 0, 2, th); }), [0.08, midY, z + 0.004]);
    for (const x of [-0.17, 0.17]) for (const y of [top - 0.14, top - 0.3]) ball(x, y, z + 0.034, 0.04, btn);
    // the apron: dusted with flour, a bib with straps over the shoulders and a skirt with a pocket, tied at the back
    const bibW = w * 0.5, skW = w * 0.84, bibTop = top - 0.4, waist = hipY + 0.55, bottom = hipY - 0.62;
    const fabricA = cloth(apron, "apron" + apron, 256, 256, (g, tw, th) => {
      knit(g, tw, th, 0.03); g.fillStyle = "rgba(255,255,255,0.35)";
      for (let i = 0; i < 70; i++) { const x = (i * 97 % 251) / 251 * tw, y = (i * 53 % 241) / 241 * th, r = 1 + (i % 4) * 0.8; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
    });
    const za = front + 0.034;
    mesh(grp, rblock(bibW, bibTop - waist + 0.04, 0.034, 0.012), fabricA, [0, (bibTop + waist) / 2, za]);
    mesh(grp, rblock(skW, waist - bottom, 0.034, 0.014), fabricA, [0, (waist + bottom) / 2, za]);
    mesh(grp, rblock(skW * 0.5, 0.26, 0.026, 0.01), cloth(ad, "apocket", 128, 64, (g, tw, th) => { knit(g, tw, th, 0.04); g.strokeStyle = "rgba(0,0,0,0.22)"; g.lineWidth = 2; g.strokeRect(2, 2, tw - 4, th - 4); }), [0, hipY + 0.06, za + 0.028]);
    mesh(grp, rblock(skW + 0.01, 0.02, 0.038, 0.008), matte({ color: ad }), [0, waist + 0.0, za + 0.004]); // seam at the waist
    const strapM = matte({ color: ad, roughness: 0.85 });
    for (const s of [-1, 1]) {
      mesh(grp, rblock(0.085, 0.42, 0.03, 0.01), strapM, [s * bibW * 0.4, top - 0.18, za + 0.004]);                  // down the front
      mesh(grp, rblock(0.085, 0.03, d + 0.04, 0.01), strapM, [s * bibW * 0.4, top + 0.012, 0]);                      // over the shoulder
      mesh(grp, rblock(0.085, top - waist, 0.03, 0.01), strapM, [s * bibW * 0.4, (top + waist) / 2, -front - 0.016]); // down the back
    }
    mesh(grp, rblock(w * 0.9, 0.085, d + 0.06, 0.03), strapM, [0, waist - 0.02, 0]);                                  // belt of the apron round the waist
    for (const s of [-1, 1]) mesh(grp, rblock(0.17, 0.07, 0.03, 0.012), strapM, [s * 0.12, waist - 0.03, -front - 0.05], [0, 0, s * 0.35]); // bow at the back
    mesh(grp, rblock(0.07, 0.08, 0.04, 0.015), strapM, [0, waist - 0.02, -front - 0.05]);
  } else if (p.kind === "coat") {
    const trim = p.trim, belt = shade(color, -0.12), z = front + 0.012;
    standCollar(shade(color, 0.03));
    // wide lapels folded back from the chest
    for (const s of [-1, 1]) mesh(grp, rblock(0.36, 0.72, 0.04, 0.015), cloth(shade(color, 0.05), "lapel", 128, 256, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.27, top - 0.4, z + 0.012], [0, 0, -s * 0.32]);
    // two columns of buttons
    for (const x of [0.12, -0.12]) for (const y of [top - 0.82, top - 1.12]) ball(x, y, z + 0.034, 0.05, trim);
    // belt with a buckle
    const by = hipY + 0.62;
    mesh(grp, rblock(w + 0.045, 0.17, d + 0.045, 0.045), cloth(belt, "belt", 256, 64, (g, tw, th) => { g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, th * 0.5, tw, 2); }), [0, by, 0]);
    mesh(grp, rblock(0.22, 0.2, 0.04, 0.02), matte({ color: trim, roughness: 0.3, metalness: 0.45 }), [0, by, front + 0.045]);
    mesh(grp, rblock(0.11, 0.1, 0.045, 0.012), matte({ color: belt }), [0, by, front + 0.052]);
    // flapped pockets and a hem that flares a little
    for (const s of [-1, 1]) {
      mesh(grp, rblock(0.36, 0.1, 0.034, 0.012), cloth(shade(color, -0.05), "pflap", 128, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.5, hipY + 0.42, z + 0.01]);
      mesh(grp, rblock(0.34, 0.22, 0.026, 0.01), cloth(shade(color, -0.03), "pocket", 128, 128, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.5, hipY + 0.28, z + 0.005]);
    }
    mesh(grp, rblock(w + 0.07, 0.2, d + 0.07, 0.06), cloth(color, "skirt", 256, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [0, hipY + 0.1, 0]);
  } else if (p.kind === "police") {
    const badgeHex = p.badge ?? "#f2be32", beltHex = p.belt ?? "#16181e", z = front + 0.015;
    const goldMat = new THREE.MeshPhysicalMaterial({ color: badgeHex, roughness: 0.22, metalness: 0.85 });
    const leatherMat = new THREE.MeshPhysicalMaterial({ color: beltHex, roughness: 0.42, clearcoat: 0.22 });
    const silverMat = new THREE.MeshPhysicalMaterial({ color: "#cfd6e0", roughness: 0.2, metalness: 0.88 });
    standCollar(shade(color, 0.03));
    // Crisp dark navy uniform tie hanging from collar
    const tieMat = matte({ color: "#0c1220", roughness: 0.62 });
    mesh(grp, rblock(0.14, 0.14, 0.045, 0.02), tieMat, [0, top - 0.14, z + 0.015]);
    mesh(grp, rblock(0.11, 0.82, 0.03, 0.012), tieMat, [0, top - 0.58, z + 0.008]);
    // Metallic shirt placket buttons & pocket buttons
    for (const y of [top - 0.42, top - 0.72, top - 1.02]) ball(0, y, z + 0.025, 0.028, badgeHex);
    for (const sx of [-1, 1]) ball(sx * 0.4, top - 0.62, z + 0.015, 0.026, badgeHex);
    // Shoulder epaulets with gold snap buttons
    for (const sx of [-1, 1]) {
      mesh(grp, rblock(0.46, 0.04, 0.24, 0.012), cloth(shade(color, -0.06), "epaulet"), [sx * 0.52, top + 0.02, 0]);
      mesh(grp, new THREE.SphereGeometry(0.035, 10, 8), goldMat, [sx * 0.36, top + 0.045, 0]);
    }
    // 3D Metallic Gold 6-point Officer Badge on wearer's left chest (+x)
    const star = new THREE.Shape();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
      const r = i % 2 === 0 ? 0.19 : 0.105;
      if (i === 0) star.moveTo(Math.cos(a) * r, Math.sin(a) * r);
      else star.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    star.closePath();
    mesh(grp, new THREE.ExtrudeGeometry(star, { depth: 0.036, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.01, bevelSegments: 2 }), goldMat, [0.43, top - 0.41, z + 0.005]);
    mesh(grp, new THREE.CylinderGeometry(0.075, 0.075, 0.055, 16), new THREE.MeshPhysicalMaterial({ color: "#1c4a8a", roughness: 0.25, metalness: 0.4 }), [0.43, top - 0.41, z + 0.032], [Math.PI / 2, 0, 0]);
    // Tactical black leather utility belt + silver buckle + side pouches
    const by = hipY + 0.13;
    mesh(grp, rblock(w + 0.08, 0.22, d + 0.08, 0.05), leatherMat, [0, by, 0]);
    mesh(grp, rblock(0.28, 0.24, 0.06, 0.02), silverMat, [0, by, front + 0.055]);
    mesh(grp, rblock(0.14, 0.13, 0.068, 0.01), leatherMat, [0, by, front + 0.062]);
    for (const sx of [-1, 1]) {
      mesh(grp, rblock(0.24, 0.28, 0.16, 0.035), leatherMat, [sx * 0.56, by - 0.02, front + 0.06]);
      mesh(grp, rblock(0.14, 0.30, 0.24, 0.035), leatherMat, [sx * (w / 2 + 0.08), by - 0.02, -0.05]);
    }
  } else if (p.kind === "kimono") {
    const beltHex = p.belt ?? "#14151a", trimHex = p.trim ?? "#f5f1e6", accHex = p.accent ?? "#f2ba2c", z = front + 0.018;
    const giMat = new THREE.MeshPhysicalMaterial({ color: shade(color, 0.05), roughness: 0.58, metalness: 0.02 });
    const collarWhite = new THREE.MeshPhysicalMaterial({ color: trimHex, roughness: 0.54, metalness: 0.02 });
    const obiMat = new THREE.MeshPhysicalMaterial({ color: beltHex, roughness: 0.52, metalness: 0.04 });
    const goldMat = new THREE.MeshPhysicalMaterial({ color: accHex, roughness: 0.24, metalness: 0.80, clearcoat: 0.35 });

    // Standing traditional kimono neckband wrapping cleanly around back of neck!
    standCollar(shade(color, 0.04));

    // Thick sculpted 3D asymmetrical cross-over kimono lapels (ivory-white band + gold master trim!)
    // Right-under-left wrap down to the obi waist sash — unmistakably a traditional martial arts kimono!
    mesh(grp, rblock(0.22, 1.12, 0.055, 0.02), collarWhite, [-0.16, top - 0.50, z + 0.012], [0, 0, 0.36]);
    mesh(grp, rblock(0.24, 1.48, 0.068, 0.022), collarWhite, [0.12, top - 0.66, z + 0.028], [0, 0, -0.35]);
    // Thin gleaming gold master trim strip along the outer front edge of the cross-over lapel
    mesh(grp, rblock(0.055, 1.46, 0.074, 0.012), goldMat, [0.22, top - 0.69, z + 0.032], [0, 0, -0.35]);
    mesh(grp, rblock(0.055, 1.06, 0.062, 0.012), goldMat, [-0.25, top - 0.50, z + 0.016], [0, 0, 0.36]);

    // Wide woven martial-arts obi waist sash + gold center piping + sculptural central knot & hanging gold-striped ties!
    const by = hipY + 0.28;
    mesh(grp, rblock(w + 0.11, 0.30, d + 0.11, 0.055), obiMat, [0, by, 0]);
    mesh(grp, rblock(w + 0.125, 0.055, d + 0.125, 0.015), goldMat, [0, by, 0]);
    mesh(grp, rblock(0.32, 0.30, 0.14, 0.06), obiMat, [0, by, front + 0.082]);
    mesh(grp, rblock(0.33, 0.06, 0.15, 0.015), goldMat, [0, by, front + 0.086]);
    for (const [s, len, ang] of [[-1, 0.66, 0.22], [1, 0.74, -0.24]] as const) {
      mesh(grp, rblock(0.18, len, 0.055, 0.02), obiMat, [s * 0.16, by - len * 0.48, front + 0.076], [0, 0, ang]);
      mesh(grp, rblock(0.186, 0.065, 0.062, 0.012), goldMat, [s * (0.16 + Math.sin(Math.abs(ang)) * len * 0.35), by - len * 0.78, front + 0.080], [0, 0, ang]);
    }

    // Traditional flared lower kimono skirt (hakama/gi apron) draping cleanly over upper hips & thighs!
    mesh(grp, rblock(w + 0.12, 0.46, d + 0.10, 0.06), giMat, [0, hipY - 0.06, 0]);
    // Crisp white & gold lower kimono hem trim peeking around the draped skirt!
    mesh(grp, rblock(w + 0.135, 0.07, d + 0.115, 0.02), collarWhite, [0, hipY - 0.26, 0]);
  }
  return grp;
};
