// Faces of the detailed model: glossy black oval eyes, thick brows and clean ink mouths, drawn on a transparent
// decal that follows the front of the head. Same expression names and per-frame options as the classic faces.
import * as THREE from "three";
import { BLINKABLE, EXPRESSIONS, faceKey, type Brows, type FaceOpts, type FaceSpec, type Mouth } from "../faces";

export const HEAD = { w: 1.36, h: 1.28, d: 1.2, r: 0.34 };
/** the decal canvas covers x -0.64..0.64 and y 0..1.28 (studs, y = 0 at the chin) */
const S = 768, PX = S / 1.28;
const X = (x: number) => S / 2 + x * PX, Y = (y: number) => S - y * PX;

const INK = "#140b08", MOUTH = "#4a1216", TONGUE = "#e4687a", TEETH = "#fffaf2";
const EYE = { x: 0.158, y: 0.62, rx: 0.059, ry: 0.12 };
const LOCKED: Mouth[] = ["burn", "scream", "grit", "teethGrid", "zigzag", "wailOpen", "gulp", "creepySmile", "speedRoar", "holdLaugh", "crazyTongue"];

type P = [number, number];
/** what makes one face different from another; everything is optional and the plain face stays as it was */
export type FaceTraits = { brow?: string; browWeight?: number; eyeScale?: number; iris?: string; lashes?: boolean; freckles?: boolean; wrinkles?: boolean; slit?: boolean; lips?: string; /** a villain's look: slanted brows and heavy lids on the calm expressions */ mean?: boolean; /** a friend's look: the smirk and the one arched brow of the calm expressions become an open smile */ friendly?: boolean };
const curve = (g: CanvasRenderingContext2D, a: P, c: P, b: P, w: number, color = INK) => {
  g.strokeStyle = color; g.lineWidth = w * PX; g.lineCap = "round";
  g.beginPath(); g.moveTo(X(a[0]), Y(a[1])); g.quadraticCurveTo(X(c[0]), Y(c[1]), X(b[0]), Y(b[1])); g.stroke();
};
const poly = (g: CanvasRenderingContext2D, pts: P[], w: number) => {
  g.strokeStyle = INK; g.lineWidth = w * PX; g.lineCap = "round"; g.lineJoin = "round";
  g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])))); g.stroke();
};
const oval = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, color: string) => {
  g.fillStyle = color; g.beginPath(); g.ellipse(X(x), Y(y), rx * PX, ry * PX, 0, 0, Math.PI * 2); g.fill();
};
/** a brow: a filled stroke, thickest in the middle, from `a` to `b` with an arch of height `bow` */
const brow = (g: CanvasRenderingContext2D, a: P, b: P, bow: number, thick: number, color = "#2b140b") => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + bow;
  g.fillStyle = color;
  g.beginPath(); g.moveTo(X(a[0]), Y(a[1] + thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my + thick), X(b[0]), Y(b[1] + thick * 0.28));
  g.quadraticCurveTo(X(b[0] + (b[0] - a[0]) * 0.07), Y(b[1]), X(b[0]), Y(b[1] - thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my - thick * 0.1), X(a[0]), Y(a[1] - thick * 0.28));
  g.quadraticCurveTo(X(a[0] - (b[0] - a[0]) * 0.07), Y(a[1]), X(a[0]), Y(a[1] + thick * 0.28));
  g.fill();
};

const brows = (g: CanvasRenderingContext2D, kind: Brows | undefined, eyes: string, t: FaceTraits) => {
  if (kind === "none") return;
  const k = t.browWeight ?? 1, ink = t.brow ?? "#2b140b";
  const stroke = (a: P, b: P, bow: number, thick: number) => brow(g, a, b, bow, thick * k, ink);
  const high = eyes === "hollow" || eyes === "wide" ? 0.035 : 0;
  for (const s of [-1, 1]) {
    const inner = (y: number): P => [s * 0.075, y + high], outer = (y: number): P => [s * 0.275, y + high];
    if (kind === "angry") stroke(inner(0.755), outer(0.885), 0.012, 0.062);
    else if (kind === "worried") stroke(inner(0.885), outer(0.8), 0.018, 0.048);
    else if (kind === "oneArch") { if (s > 0) stroke(inner(0.805), [0.292, 0.893 + high], 0.04, 0.066); else stroke(inner(0.8), outer(0.825), 0.012, 0.056); }
    else if (kind === "cockyBaller") { if (s > 0) stroke(inner(0.755), [0.285, 0.905 + high], 0.015, 0.070); else stroke(inner(0.845), [s * 0.275, 0.865 + high], 0.075, 0.062); }
    else if (kind === "raised") stroke(inner(0.885), outer(0.875), 0.06, 0.046);
    else if (kind === "flat") stroke(inner(0.775), outer(0.79), 0.004, 0.058);
    else stroke(inner(0.828), outer(0.825), 0.045, 0.05);
  }
  if (t.slit) { g.save(); g.globalCompositeOperation = "destination-out"; g.lineWidth = 0.022 * PX; g.beginPath(); g.moveTo(X(0.192), Y(0.77)); g.lineTo(X(0.228), Y(0.93)); g.stroke(); g.restore(); }
};

const eyes = (g: CanvasRenderingContext2D, spec: FaceSpec) => {
  const [lx, ly] = spec.look ?? [0, 0];
  for (const s of [-1, 1]) {
    const x = s * EYE.x + lx * 1.1, y = EYE.y - ly * 1.1, cx = s * EYE.x, cy = EYE.y;
    const glint = (r = 1) => { oval(g, x + 0.017, y + 0.045 * r, 0.02 * r, 0.027 * r, "#ffffff"); oval(g, x - 0.02, y - 0.047 * r, 0.008 * r, 0.01 * r, "rgba(255,255,255,0.75)"); };
    switch (spec.eyes) {
      case "open": oval(g, x, y, EYE.rx, EYE.ry, INK); glint(); break;
      case "wide": oval(g, cx, cy, 0.1, 0.132, INK); oval(g, cx, cy, 0.083, 0.115, "#ffffff"); oval(g, x, y, 0.052, 0.07, INK); oval(g, x + 0.017, y + 0.028, 0.017, 0.021, "#ffffff"); break;
      case "sparkle": oval(g, x, y, EYE.rx * 1.2, EYE.ry * 1.06, INK); oval(g, x + 0.022, y + 0.05, 0.028, 0.036, "#ffffff"); oval(g, x - 0.028, y - 0.045, 0.017, 0.021, "#ffffff"); oval(g, x + 0.03, y - 0.055, 0.008, 0.01, "#ffffff"); break;
      case "wink": if (s < 0) { oval(g, x, y, EYE.rx, EYE.ry, INK); glint(); } else curve(g, [cx - 0.082, cy - 0.02], [cx, cy + 0.095], [cx + 0.082, cy - 0.02], 0.04); break;
      case "sad": // the upper lid droops toward the outer corner
        g.save(); g.beginPath(); g.moveTo(X(cx - s * 0.1), Y(cy + 0.14)); g.lineTo(X(cx + s * 0.1), Y(cy + 0.025)); g.lineTo(X(cx + s * 0.1), Y(cy - 0.2)); g.lineTo(X(cx - s * 0.1), Y(cy - 0.2)); g.closePath(); g.clip();
        oval(g, x, y, EYE.rx * 1.08, EYE.ry, INK); oval(g, x + 0.015, y + 0.012, 0.02, 0.024, "#ffffff"); oval(g, x - 0.018, y - 0.05, 0.012, 0.015, "#ffffff"); g.restore();
        curve(g, [cx - s * 0.075, cy + 0.108], [cx, cy + 0.085], [cx + s * 0.082, cy + 0.032], 0.024); break;
      case "closedSad": curve(g, [cx - 0.085, cy + 0.03], [cx, cy - 0.085], [cx + 0.085, cy + 0.03], 0.038); break;
      case "narrow":
        g.save(); g.beginPath(); g.rect(X(x - 0.1), Y(y + 0.012), 0.2 * PX, 0.075 * PX); g.clip();
        oval(g, x, y, EYE.rx * 1.12, EYE.ry, INK); oval(g, x + 0.02, y - 0.012, 0.014, 0.015, "#ffffff"); g.restore();
        curve(g, [cx - 0.08, cy + 0.014], [cx, cy + 0.02], [cx + 0.08, cy + 0.014], 0.028); curve(g, [cx - 0.066, cy - 0.064], [cx, cy - 0.078], [cx + 0.066, cy - 0.064], 0.018); break;
      case "dots": oval(g, x, y, EYE.rx * 0.86, EYE.ry * 0.82, INK); glint(0.82); break;
      case "hollow": // shocked: a white eye with a tiny pupil
        oval(g, cx, cy, 0.105, 0.128, INK); oval(g, cx, cy, 0.086, 0.11, "#ffffff"); oval(g, x, y, 0.032, 0.038, INK); oval(g, x + 0.01, y + 0.012, 0.009, 0.01, "#ffffff"); break;
      case "cross": // both pupils turned in and down, to the thing on the nose
        oval(g, cx, cy, 0.108, 0.134, INK); oval(g, cx, cy, 0.09, 0.117, "#ffffff"); oval(g, cx - s * 0.043, cy - 0.045, 0.042, 0.052, INK); oval(g, cx - s * 0.043 + 0.012, cy - 0.028, 0.012, 0.014, "#ffffff"); break;
      case "halfLid":
        g.save(); g.beginPath(); g.rect(X(x - 0.1), Y(y + 0.028), 0.2 * PX, 0.2 * PX); g.clip();
        oval(g, x, y, EYE.rx * 1.04, EYE.ry, INK); oval(g, x + 0.018, y - 0.01, 0.017, 0.02, "#ffffff"); g.restore();
        curve(g, [cx - 0.075, y + 0.026], [cx, y + 0.044], [cx + 0.075, y + 0.026], 0.03); break;
      case "closedWavy": curve(g, [cx - 0.085, cy - 0.025], [cx, cy + 0.105], [cx + 0.085, cy - 0.025], 0.042); curve(g, [cx + s * 0.08, cy - 0.012], [cx + s * 0.1, cy - 0.004], [cx + s * 0.118, cy + 0.012], 0.024); break;
      case "arcs": curve(g, [cx - 0.08, cy - 0.02], [cx, cy + 0.11], [cx + 0.08, cy - 0.02], 0.038); break;
      case "lines": curve(g, [cx - 0.075, cy], [cx, cy - 0.032], [cx + 0.075, cy], 0.034); break;
      case "whiteLines": curve(g, [cx - 0.09, cy], [cx, cy - 0.04], [cx + 0.09, cy], 0.04, "#ffffff"); break;
      case "chevron": poly(g, [[cx + s * 0.075, cy + 0.07], [cx - s * 0.065, cy], [cx + s * 0.075, cy - 0.07]], 0.038); break;
      case "sharpGlare":
        g.save(); g.beginPath(); g.moveTo(X(cx - s * 0.10), Y(cy + 0.025)); g.lineTo(X(cx + s * 0.11), Y(cy + 0.088)); g.lineTo(X(cx + s * 0.11), Y(cy - 0.18)); g.lineTo(X(cx - s * 0.10), Y(cy - 0.18)); g.closePath(); g.clip();
        oval(g, x, y - 0.006, EYE.rx * 1.06, EYE.ry * 0.96, INK); oval(g, x + 0.018, y + 0.010, 0.018, 0.022, "#ffffff"); g.restore();
        curve(g, [cx - s * 0.078, cy + 0.024], [cx, cy + 0.055], [cx + s * 0.085, cy + 0.082], 0.026); break;
      case "creepyVoid": {
        // Chilling hollow unblinking creepypasta hacker eye (c00lkidd!)
        const aura = g.createRadialGradient(X(cx), Y(cy), 0.04 * PX, X(cx), Y(cy), 0.145 * PX);
        aura.addColorStop(0, "rgba(18, 2, 2, 0.88)"); aura.addColorStop(0.65, "rgba(28, 4, 4, 0.35)"); aura.addColorStop(1, "rgba(28, 4, 4, 0)");
        g.fillStyle = aura; g.fillRect(X(cx - 0.16), Y(cy + 0.16), 0.32 * PX, 0.32 * PX);
        oval(g, cx, cy, 0.068, 0.128, "#080202");
        oval(g, cx, cy, 0.014, 0.018, "rgba(255,40,40,0.45)");
        break;
      }
      case "goofyWide":
        oval(g, cx, cy + 0.01, 0.108, 0.142, INK); oval(g, cx, cy + 0.01, 0.090, 0.124, "#ffffff");
        oval(g, cx + s * 0.018, cy + 0.005, 0.044, 0.056, INK); oval(g, cx + s * 0.032, cy + 0.028, 0.015, 0.018, "#ffffff"); break;
      case "stars": {
        // Sparkling bright golden 4-point star eyes!
        oval(g, cx, cy, 0.092, 0.115, INK);
        g.fillStyle = "#ffd633"; g.beginPath();
        for (let k = 0; k < 8; k++) {
          const a = (k / 8) * Math.PI * 2 - Math.PI / 2;
          const r = k % 2 === 0 ? 0.115 : 0.042;
          const px = X(cx + Math.cos(a) * r), py = Y(cy + Math.sin(a) * r);
          if (k === 0) g.moveTo(px, py); else g.lineTo(px, py);
        }
        g.closePath(); g.fill();
        g.strokeStyle = "#b87400"; g.lineWidth = 0.012 * PX; g.stroke();
        oval(g, cx, cy, 0.024, 0.024, "#ffffff");
        break;
      }
      case "hearts": {
        // Glossy bright-red heart eyes!
        g.fillStyle = "#ef2348"; g.strokeStyle = "#7a081e"; g.lineWidth = 0.018 * PX;
        g.beginPath();
        g.moveTo(X(cx), Y(cy - 0.105));
        g.bezierCurveTo(X(cx - 0.14), Y(cy - 0.01), X(cx - 0.13), Y(cy + 0.13), X(cx), Y(cy + 0.048));
        g.bezierCurveTo(X(cx + 0.13), Y(cy + 0.13), X(cx + 0.14), Y(cy - 0.01), X(cx), Y(cy - 0.105));
        g.closePath(); g.fill(); g.stroke();
        oval(g, cx - 0.042, cy + 0.035, 0.022, 0.015, "rgba(255,255,255,0.85)");
        break;
      }
      case "dollars": {
        // Emerald-green '$' Robux/MrBeast money eyes!
        oval(g, cx, cy, 0.102, 0.118, "#0f5c28");
        oval(g, cx, cy, 0.088, 0.104, "#24d45c");
        g.fillStyle = "#ffffff"; g.strokeStyle = "#083a18"; g.lineWidth = 0.012 * PX;
        g.font = `900 ${Math.round(0.175 * PX)}px Arial`; g.textAlign = "center"; g.textBaseline = "middle";
        g.strokeText("$", X(cx), Y(cy - 0.005)); g.fillText("$", X(cx), Y(cy - 0.005));
        break;
      }
      case "xEyes":
        poly(g, [[cx - 0.082, cy + 0.082], [cx + 0.082, cy - 0.082]], 0.042);
        poly(g, [[cx + 0.082, cy + 0.082], [cx - 0.082, cy - 0.082]], 0.042); break;
      case "speedWild":
        // Unhinged wide-open Speed eyeballs with crisp dark lids & intense staring pupils (Photo #3 & #1!)
        oval(g, cx, cy + 0.005, 0.118, 0.132, INK);
        oval(g, cx, cy + 0.005, 0.100, 0.114, "#ffffff");
        oval(g, x, y + 0.006, 0.046, 0.058, INK);
        oval(g, x + 0.015, y + 0.024, 0.016, 0.020, "#ffffff");
        // Subtle under-eye intensity bag crease
        curve(g, [cx - 0.075, cy - 0.145], [cx, cy - 0.165], [cx + 0.075, cy - 0.145], 0.014, "rgba(20,11,8,0.55)");
        break;
      case "speedSly":
        // Mischievous gleaming half-lidded Speed eyes showing crisp white corners (Photo #2!)
        g.save(); g.beginPath(); g.rect(X(cx - 0.125), Y(cy + 0.055), 0.25 * PX, 0.19 * PX); g.clip();
        oval(g, cx, cy - 0.01, 0.112, 0.102, INK);
        oval(g, cx, cy - 0.01, 0.095, 0.086, "#ffffff");
        oval(g, x, y - 0.008, 0.050, 0.058, INK);
        oval(g, x + 0.016, y + 0.014, 0.017, 0.020, "#ffffff");
        g.restore();
        curve(g, [cx - 0.108, cy + 0.048], [cx, cy + 0.068], [cx + 0.108, cy + 0.048], 0.032);
        curve(g, [cx - 0.085, cy - 0.105], [cx, cy - 0.118], [cx + 0.085, cy - 0.105], 0.014, "rgba(20,11,8,0.55)");
        break;
      case "tightSquint":
        // Viral "Speed trying not to laugh" squeezed-shut eyes with laugh-line crows feet!
        curve(g, [cx - 0.102, cy + 0.038], [cx, cy - 0.055], [cx + 0.102, cy + 0.038], 0.042);
        curve(g, [cx - 0.078, cy - 0.042], [cx, cy - 0.075], [cx + 0.078, cy - 0.042], 0.016, "rgba(20,11,8,0.65)");
        curve(g, [cx + s * 0.102, cy + 0.025], [cx + s * 0.125, cy + 0.035], [cx + s * 0.145, cy + 0.052], 0.016);
        curve(g, [cx + s * 0.102, cy - 0.008], [cx + s * 0.126, cy - 0.012], [cx + s * 0.148, cy - 0.025], 0.016);
        break;
      case "sideEye":
        // Legendary Speed Bombastic Side-Eye: heavy flat upper lid + pupils darted ALL the way to the side!
        g.save(); g.beginPath(); g.rect(X(cx - 0.125), Y(cy + 0.045), 0.25 * PX, 0.19 * PX); g.clip();
        oval(g, cx, cy - 0.012, 0.115, 0.108, INK);
        oval(g, cx, cy - 0.012, 0.098, 0.092, "#ffffff");
        oval(g, cx + 0.054, cy - 0.012, 0.042, 0.054, INK);
        oval(g, cx + 0.066, cy + 0.008, 0.013, 0.016, "#ffffff");
        g.restore();
        curve(g, [cx - 0.112, cy + 0.044], [cx, cy + 0.048], [cx + 0.112, cy + 0.044], 0.034);
        break;
      case "crazyAsym":
        // Total unhinged Speed careta: LEFT eye massive bulging crazy eye w/ tiny pupil, RIGHT eye manic tight squint!
        if (s < 0) {
          oval(g, cx, cy + 0.015, 0.132, 0.150, INK);
          oval(g, cx, cy + 0.015, 0.114, 0.132, "#ffffff");
          oval(g, cx + 0.018, cy + 0.008, 0.032, 0.038, INK);
          oval(g, cx + 0.028, cy + 0.022, 0.011, 0.013, "#ffffff");
        } else {
          oval(g, cx, cy - 0.005, 0.095, 0.072, INK);
          oval(g, cx, cy - 0.005, 0.078, 0.056, "#ffffff");
          oval(g, cx - 0.015, cy - 0.005, 0.036, 0.038, INK);
          oval(g, cx - 0.006, cy + 0.008, 0.011, 0.012, "#ffffff");
          curve(g, [cx - 0.095, cy + 0.052], [cx, cy + 0.032], [cx + 0.095, cy + 0.058], 0.026);
        }
        break;
    }
  }
};

/** an open mouth: flat-ish top, round bottom, teeth above, tongue below */
const openMouth = (g: CanvasRenderingContext2D, w: number, h: number, y: number, round = 0) => {
  const path = () => {
    g.beginPath(); g.moveTo(X(-w / 2), Y(y + h / 2));
    g.quadraticCurveTo(X(0), Y(y + h / 2 + round * h), X(w / 2), Y(y + h / 2));
    g.bezierCurveTo(X(w / 2), Y(y - h * 0.25), X(w * 0.27), Y(y - h / 2), X(0), Y(y - h / 2));
    g.bezierCurveTo(X(-w * 0.27), Y(y - h / 2), X(-w / 2), Y(y - h * 0.25), X(-w / 2), Y(y + h / 2));
    g.closePath();
  };
  path(); g.fillStyle = MOUTH; g.fill();
  g.save(); path(); g.clip();
  g.fillStyle = TEETH; g.fillRect(X(-w / 2), Y(y + h), w * PX, (h / 2 + h * 0.3 * 0.9) * PX - 0.02 * PX);
  oval(g, 0.012, y - h * 0.46, w * 0.3, h * 0.26, TONGUE);
  g.restore();
  path(); g.strokeStyle = INK; g.lineWidth = 0.02 * PX; g.lineJoin = "round"; g.stroke();
};
const teethBox = (g: CanvasRenderingContext2D, w: number, h: number, y: number) => {
  g.fillStyle = TEETH; g.strokeStyle = INK; g.lineWidth = 0.022 * PX;
  g.beginPath(); g.roundRect(X(-w / 2), Y(y + h / 2), w * PX, h * PX, h * 0.38 * PX); g.fill(); g.stroke();
};

const mouth = (g: CanvasRenderingContext2D, kind: Mouth) => {
  const y = 0.3;
  switch (kind) {
    case "smallD": openMouth(g, 0.24, 0.13, y); break;
    case "bigD": openMouth(g, 0.4, 0.23, y - 0.015, -0.08); break;
    case "smirk": // rises to one side, with a small crease at the high end
      curve(g, [-0.11, y - 0.045], [0.1, y - 0.075], [0.23, y + 0.085], 0.028);
      curve(g, [0.205, y + 0.095], [0.237, y + 0.087], [0.254, y + 0.056], 0.018); break;
    case "pout": // the fish face: thick lips turned down hard, a short lower lip under them
      curve(g, [-0.17, y - 0.075], [0, y + 0.125], [0.17, y - 0.075], 0.055); curve(g, [-0.08, y - 0.075], [0, y - 0.02], [0.08, y - 0.075], 0.034); break;
    case "frown": curve(g, [-0.11, y - 0.035], [0, y + 0.065], [0.11, y - 0.035], 0.03); break;
    case "dash": curve(g, [-0.075, y], [0, y - 0.006], [0.075, y], 0.03); break;
    case "wavy": curve(g, [-0.1, y - 0.008], [-0.045, y + 0.035], [0.005, y], 0.027); curve(g, [0.005, y], [0.055, y - 0.035], [0.11, y + 0.008], 0.027); break;
    case "smileU": curve(g, [-0.115, y + 0.025], [0, y - 0.085], [0.115, y + 0.025], 0.028); break;
    case "wideU": curve(g, [-0.17, y + 0.035], [0, y - 0.11], [0.17, y + 0.035], 0.028); curve(g, [-0.188, y + 0.025], [-0.17, y + 0.035], [-0.158, y + 0.055], 0.018); curve(g, [0.188, y + 0.025], [0.17, y + 0.035], [0.158, y + 0.055], 0.018); break;
    case "o": oval(g, 0, y - 0.01, 0.062, 0.078, INK); oval(g, 0, y - 0.01, 0.046, 0.062, MOUTH); oval(g, 0, y - 0.045, 0.03, 0.022, TONGUE); break;
    case "grit": teethBox(g, 0.2, 0.085, y); curve(g, [-0.085, y], [0, y - 0.012], [0.085, y], 0.014); break;
    case "teethGrid":
      teethBox(g, 0.29, 0.13, y); poly(g, [[-0.14, y], [0.14, y]], 0.012);
      for (const x of [-0.072, 0, 0.072]) poly(g, [[x, y - 0.058], [x, y + 0.058]], 0.012); break;
    case "zigzag": poly(g, [[-0.12, y - 0.01], [-0.06, y + 0.03], [0, y - 0.02], [0.06, y + 0.03], [0.12, y - 0.01]], 0.025); break;
    case "scream": openMouth(g, 0.44, 0.37, 0.25, 0.14); break;
    case "wailOpen": // a wide wobbly crying mouth: a few top teeth, tongue and the little bell
      g.fillStyle = MOUTH; g.strokeStyle = INK; g.lineWidth = 0.026 * PX; g.lineJoin = "round";
      g.beginPath(); g.moveTo(X(-0.24), Y(0.36)); g.quadraticCurveTo(X(-0.12), Y(0.47), X(0), Y(0.425)); g.quadraticCurveTo(X(0.12), Y(0.47), X(0.24), Y(0.36));
      g.bezierCurveTo(X(0.26), Y(0.18), X(0.17), Y(0.05), X(0), Y(0.06)); g.bezierCurveTo(X(-0.17), Y(0.05), X(-0.26), Y(0.18), X(-0.24), Y(0.36)); g.closePath(); g.fill();
      g.save(); g.clip();
      g.fillStyle = TEETH; for (const x of [-0.12, -0.04, 0.04]) { g.beginPath(); g.roundRect(X(x), Y(0.47), 0.075 * PX, 0.09 * PX, 0.02 * PX); g.fill(); }
      oval(g, 0, 0.09, 0.15, 0.075, TONGUE); curve(g, [0, 0.14], [0.005, 0.1], [0, 0.07], 0.012, "#b8405a"); oval(g, 0, 0.31, 0.022, 0.038, "#c8485c");
      g.restore(); g.stroke(); break;
    case "gulp": oval(g, 0, 0.23, 0.215, 0.215, INK); oval(g, 0, 0.23, 0.19, 0.19, MOUTH); oval(g, 0, 0.23, 0.11, 0.11, "#1c0506"); oval(g, 0, 0.09, 0.11, 0.045, TONGUE); break;
    case "burn": // gaping, wobbly lips and a swollen tongue hanging out over the chin
      g.fillStyle = MOUTH; g.strokeStyle = INK; g.lineWidth = 0.024 * PX; g.lineJoin = "round";
      g.beginPath(); g.moveTo(X(-0.19), Y(y + 0.04)); g.quadraticCurveTo(X(-0.1), Y(y + 0.11), X(0), Y(y + 0.055)); g.quadraticCurveTo(X(0.1), Y(y + 0.11), X(0.19), Y(y + 0.04));
      g.quadraticCurveTo(X(0.17), Y(y - 0.16), X(0), Y(y - 0.17)); g.quadraticCurveTo(X(-0.17), Y(y - 0.16), X(-0.19), Y(y + 0.04)); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = "#ee3f4e"; g.beginPath(); g.moveTo(X(-0.095), Y(y - 0.07)); g.bezierCurveTo(X(-0.14), Y(y - 0.3), X(0.14), Y(y - 0.3), X(0.095), Y(y - 0.07)); g.quadraticCurveTo(X(0), Y(y - 0.035), X(-0.095), Y(y - 0.07)); g.closePath(); g.fill(); g.stroke();
      curve(g, [0, y - 0.09], [0.004, y - 0.16], [0, y - 0.215], 0.012, "#a81f33"); break;
    case "bigO": oval(g, 0, y - 0.02, 0.098, 0.12, INK); oval(g, 0, y - 0.02, 0.08, 0.102, MOUTH); oval(g, 0.004, y - 0.085, 0.048, 0.032, TONGUE); break;
    case "side": curve(g, [0.01, y - 0.012], [0.085, y - 0.025], [0.16, y + 0.018], 0.028); break;
    case "tongue": oval(g, 0.055, y - 0.075, 0.06, 0.072, INK); oval(g, 0.055, y - 0.075, 0.044, 0.057, TONGUE); curve(g, [0.055, y - 0.04], [0.056, y - 0.07], [0.055, y - 0.095], 0.01, "#b8405a");
      curve(g, [-0.15, y + 0.022], [0, y - 0.072], [0.15, y + 0.022], 0.03); break;
    case "talkA": openMouth(g, 0.22, 0.17, y - 0.008, 0.05); break;
    case "talkE": openMouth(g, 0.29, 0.095, y); break;
    case "talkO": oval(g, 0, y - 0.012, 0.088, 0.112, INK); oval(g, 0, y - 0.012, 0.070, 0.094, MOUTH); oval(g, 0.004, y - 0.068, 0.044, 0.030, TONGUE); break;
    case "talkShout": openMouth(g, 0.36, 0.25, y - 0.018, 0.09); break;
    case "talkM": curve(g, [-0.085, y], [0, y - 0.022], [0.085, y], 0.028); break;
    case "creepySmile": {
      // Unsettling huge wide stretched black Roblox creepypasta grin (c00lkidd!)
      g.strokeStyle = "#080202"; g.lineWidth = 0.042 * PX; g.lineCap = "round";
      g.beginPath(); g.moveTo(X(-0.26), Y(y + 0.14)); g.bezierCurveTo(X(-0.18), Y(y - 0.18), X(0.18), Y(y - 0.18), X(0.26), Y(y + 0.14)); g.stroke();
      break;
    }
    case "beastSmile": {
      // Crisp charismatic closed-tooth wide YouTuber smile (clean white teeth, NO wide-open goofy tongue!)
      const w = 0.34, h = 0.135;
      g.fillStyle = TEETH; g.strokeStyle = INK; g.lineWidth = 0.024 * PX; g.lineJoin = "round";
      g.beginPath(); g.moveTo(X(-w / 2), Y(y + 0.03));
      g.quadraticCurveTo(X(0), Y(y + 0.015), X(w / 2), Y(y + 0.03));
      g.bezierCurveTo(X(w * 0.42), Y(y - h), X(-w * 0.42), Y(y - h), X(-w / 2), Y(y + 0.03));
      g.closePath(); g.fill(); g.stroke();
      break;
    }
    case "evilFang": {
      // Sinister villain laugh with sharp white canine fangs!
      openMouth(g, 0.36, 0.21, y - 0.01, -0.14);
      g.fillStyle = TEETH; g.strokeStyle = INK; g.lineWidth = 0.014 * PX;
      for (const s of [-1, 1]) {
        g.beginPath(); g.moveTo(X(s * 0.13), Y(y + 0.075)); g.lineTo(X(s * 0.10), Y(y - 0.035)); g.lineTo(X(s * 0.065), Y(y + 0.075)); g.closePath(); g.fill(); g.stroke();
      }
      break;
    }
    case "catSmile":
      curve(g, [-0.14, y + 0.01], [-0.07, y - 0.065], [0.0, y + 0.005], 0.028);
      curve(g, [0.0, y + 0.005], [0.07, y - 0.065], [0.14, y + 0.01], 0.028); break;
    case "shockSquiggle":
      g.fillStyle = MOUTH; g.strokeStyle = INK; g.lineWidth = 0.024 * PX;
      g.beginPath(); g.ellipse(X(0), Y(y - 0.01), 0.14 * PX, 0.075 * PX, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      poly(g, [[-0.12, y - 0.01], [-0.06, y + 0.02], [0, y - 0.02], [0.06, y + 0.02], [0.12, y - 0.01]], 0.016); break;
    case "speedRoar": {
      // Photo #3: Massive wide-open chaotic Speed BARK / ROAR showing BOTH top & bottom white teeth + center pink tongue!
      const w = 0.44, h = 0.35, ym = y - 0.045;
      const roarPath = () => {
        g.beginPath();
        g.moveTo(X(-w * 0.48), Y(ym + h * 0.34));
        g.quadraticCurveTo(X(0), Y(ym + h * 0.56), X(w * 0.48), Y(ym + h * 0.34));
        g.bezierCurveTo(X(w * 0.54), Y(ym - h * 0.08), X(w * 0.36), Y(ym - h * 0.52), X(0), Y(ym - h * 0.52));
        g.bezierCurveTo(X(-w * 0.36), Y(ym - h * 0.52), X(-w * 0.54), Y(ym - h * 0.08), X(-w * 0.48), Y(ym + h * 0.34));
        g.closePath();
      };
      // Subtle expressive smile/roar nasolabial folds flanking the roaring mouth
      for (const s of [-1, 1]) curve(g, [s * 0.24, ym + 0.16], [s * 0.30, ym + 0.02], [s * 0.25, ym - 0.13], 0.016, "rgba(20,11,8,0.45)");
      roarPath(); g.fillStyle = "#2c0608"; g.fill();
      g.save(); roarPath(); g.clip();
      // Center roaring pink tongue
      oval(g, 0, ym - 0.025, 0.125, 0.135, TONGUE);
      curve(g, [0, ym + 0.06], [0.004, ym - 0.02], [0, ym - 0.09], 0.012, "#b54258");
      // Upper crisp white teeth row
      g.fillStyle = TEETH;
      g.beginPath(); g.roundRect(X(-w * 0.46), Y(ym + h * 0.54), w * 0.92 * PX, h * 0.27 * PX, 0.022 * PX); g.fill();
      // Lower crisp white teeth row
      g.beginPath(); g.roundRect(X(-w * 0.40), Y(ym - h * 0.28), w * 0.80 * PX, h * 0.28 * PX, 0.022 * PX); g.fill();
      g.restore();
      roarPath(); g.strokeStyle = INK; g.lineWidth = 0.026 * PX; g.lineJoin = "round"; g.stroke();
      break;
    }
    case "speedTeethGrin": {
      // Photo #2: Iconic Speed wide mischievous gleaming-teeth grin + subtle peach-fuzz mustache!
      curve(g, [-0.18, y + 0.105], [0, y + 0.135], [0.18, y + 0.105], 0.014, "rgba(28,14,8,0.52)");
      const w = 0.40, h = 0.155;
      g.fillStyle = TEETH; g.strokeStyle = INK; g.lineWidth = 0.025 * PX; g.lineJoin = "round";
      g.beginPath();
      g.moveTo(X(-w / 2), Y(y + 0.045));
      g.quadraticCurveTo(X(0), Y(y + 0.075), X(w / 2), Y(y + 0.045));
      g.bezierCurveTo(X(w * 0.44), Y(y - h), X(-w * 0.44), Y(y - h), X(-w / 2), Y(y + 0.045));
      g.closePath(); g.fill(); g.stroke();
      // Subtle lower lip shadow
      curve(g, [-0.11, y - h - 0.022], [0, y - h - 0.042], [0.11, y - h - 0.022], 0.014, "rgba(20,11,8,0.42)");
      break;
    }
    case "speedHypeOpen":
      // Photo #1: High-energy mid-"SIUUU!" hyped mouth showing upper teeth & tongue
      openMouth(g, 0.36, 0.22, y - 0.02, 0.10);
      break;
    case "holdLaugh": {
      // Viral "Speed trying not to laugh" meme: tightly pursed puffed-out lips fighting back a laugh!
      curve(g, [-0.15, y - 0.015], [0, y + 0.032], [0.15, y - 0.015], 0.034);
      curve(g, [-0.10, y - 0.068], [0, y - 0.038], [0.10, y - 0.068], 0.022, "rgba(20,11,8,0.68)");
      for (const s of [-1, 1]) {
        curve(g, [s * 0.165, y + 0.035], [s * 0.195, y - 0.015], [s * 0.160, y - 0.062], 0.022);
      }
      break;
    }
    case "crazyTongue": {
      // Total unhinged Speed tongue-out crazy careta!
      openMouth(g, 0.40, 0.24, y - 0.01, -0.05);
      // Giant goofy pink tongue flopping way out over the chin!
      g.fillStyle = "#f25870"; g.strokeStyle = INK; g.lineWidth = 0.024 * PX; g.lineJoin = "round";
      g.beginPath();
      g.moveTo(X(-0.11), Y(y - 0.06));
      g.bezierCurveTo(X(-0.15), Y(y - 0.29), X(0.16), Y(y - 0.30), X(0.12), Y(y - 0.06));
      g.quadraticCurveTo(X(0), Y(y - 0.02), X(-0.11), Y(y - 0.06));
      g.closePath(); g.fill(); g.stroke();
      curve(g, [0.01, y - 0.07], [0.02, y - 0.15], [0.01, y - 0.21], 0.013, "#b02642");
      break;
    }
  }
};

/** closed mouths that a talking character can return to between syllables, so the expression keeps its character */
const CLOSED: Mouth[] = ["smirk", "smileU", "wideU", "frown", "dash", "wavy", "side"];

/** the extras drawn round an eye that is open: a coloured lower iris and lashes */
const dress = (g: CanvasRenderingContext2D, spec: FaceSpec, t: FaceTraits) => {
  if (!["open", "sparkle", "dots"].includes(spec.eyes)) return;
  const [lx, ly] = spec.look ?? [0, 0], k = t.eyeScale ?? 1;
  for (const s of [-1, 1]) {
    const x = s * EYE.x + lx * 1.1, y = EYE.y - ly * 1.1;
    if (t.iris) { oval(g, x, y - EYE.ry * k * 0.42, EYE.rx * k * 0.66, EYE.ry * k * 0.34, t.iris); oval(g, x - 0.012, y - EYE.ry * k * 0.48, 0.007, 0.008, "#ffffff"); }
    if (t.lashes) for (const j of [0, 1]) curve(g, [x + s * EYE.rx * k * (0.62 + j * 0.2), y + EYE.ry * k * (0.74 - j * 0.3)], [x + s * (EYE.rx * k + 0.02), y + EYE.ry * k * (0.82 - j * 0.34)], [x + s * (EYE.rx * k + 0.045), y + EYE.ry * k * (1.02 - j * 0.42)], 0.018);
  }
};

const draw = (g: CanvasRenderingContext2D, base: FaceSpec, opts: FaceOpts, t: FaceTraits = {}) => {
  const spec: FaceSpec = { ...base };
  if (opts.mouth && !LOCKED.includes(spec.mouth)) spec.mouth = opts.mouth === "talkM" && CLOSED.includes(base.mouth) ? base.mouth : opts.mouth;
  if (opts.blink && BLINKABLE.includes(spec.eyes)) spec.eyes = "lines";
  if (opts.look) spec.look = opts.look;
  if (t.mean) { if (spec.eyes === "open") spec.eyes = "halfLid"; if (!spec.brows || spec.brows === "oneArch") spec.brows = "angry"; }
  if (t.friendly) { if (spec.brows === "oneArch") spec.brows = "raised"; if (spec.mouth === "smirk") spec.mouth = "smileU"; }
  for (const s of [-1, 1]) { // a soft blush, stronger when embarrassed
    const x = X(s * 0.34), y = Y(0.42), r = (spec.blush ? 0.19 : 0.15) * PX, b = g.createRadialGradient(x, y, 0, x, y, r);
    b.addColorStop(0, `rgba(236,80,76,${spec.blush ? 0.55 : 0.15})`); b.addColorStop(1, "rgba(236,80,76,0)");
    g.fillStyle = b; g.fillRect(x - r, y - r, r * 2, r * 2);
    if (spec.blush) for (const k of [-0.05, 0, 0.05]) curve(g, [s * 0.34 + k - 0.012, 0.395], [s * 0.34 + k, 0.42], [s * 0.34 + k + 0.014, 0.445], 0.011, "rgba(190,50,50,0.8)");
  }
  if (t.freckles) for (const s of [-1, 1]) for (const [dx, dy] of [[0, 0], [0.055, 0.03], [0.1, -0.008], [0.03, -0.045], [0.085, -0.052]]) oval(g, s * (0.245 + dx), 0.45 + dy, 0.012, 0.011, "rgba(150,82,44,0.75)");
  if (t.wrinkles) for (const s of [-1, 1]) { curve(g, [s * 0.265, 0.62], [s * 0.3, 0.64], [s * 0.335, 0.66], 0.01, "rgba(70,35,20,0.55)"); curve(g, [s * 0.268, 0.585], [s * 0.3, 0.582], [s * 0.335, 0.575], 0.01, "rgba(70,35,20,0.55)"); curve(g, [s * 0.215, 0.375], [s * 0.255, 0.32], [s * 0.245, 0.255], 0.012, "rgba(70,35,20,0.4)"); }
  const size = t.eyeScale ?? 1;
  if (size === 1) eyes(g, spec);
  else { // the eyes grow or shrink about their own line
    g.save(); g.translate(X(0), Y(EYE.y)); g.scale(1, size); g.translate(-X(0), -Y(EYE.y)); eyes(g, spec); g.restore();
  }
  dress(g, spec, t);
  brows(g, spec.brows, spec.eyes, t);
  mouth(g, spec.mouth);
  if (t.lips && ["smirk", "smileU", "frown", "dash", "talkM", "side", "wavy"].includes(spec.mouth)) curve(g, [-0.07, 0.232], [0, 0.205], [0.07, 0.232], 0.036, t.lips);
  if (spec.cheeks) for (const s of [-1, 1]) curve(g, [s * 0.24, 0.38], [s * 0.29, 0.3], [s * 0.24, 0.22], 0.018, "#7a3a2a");
  const drop = (x: number, y: number, r: number) => { // a water drop, point up
    g.beginPath(); g.moveTo(X(x), Y(y + r * 2.1)); g.bezierCurveTo(X(x + r * 0.4), Y(y + r * 1.2), X(x + r), Y(y + r * 0.6), X(x + r), Y(y));
    g.arc(X(x), Y(y), r * PX, 0, Math.PI); g.bezierCurveTo(X(x - r), Y(y + r * 0.6), X(x - r * 0.4), Y(y + r * 1.2), X(x), Y(y + r * 2.1));
    g.fillStyle = "#9fdcff"; g.fill(); g.strokeStyle = "#3d8fd0"; g.lineWidth = 0.012 * PX; g.stroke(); oval(g, x - r * 0.35, y + r * 0.15, r * 0.22, r * 0.3, "#ffffff");
  };
  if (spec.tears) for (const s of [-1, 1]) {
    curve(g, [s * 0.2, 0.585], [s * 0.255, 0.47], [s * 0.25, 0.34], 0.045, "rgba(150,215,255,0.85)");
    drop(s * 0.25, 0.3, 0.036);
  }
  if (spec.sweat) drop(0.37, 0.8, 0.045);
};

// every variant (talking, blinking) is its own texture; keep only the recent ones so long videos do not fill the GPU
const faces = new Map<string, THREE.CanvasTexture>();
export const detailedFaceTexture = (expression: string, opts?: FaceOpts, traits?: FaceTraits): THREE.Texture => {
  const key = faceKey(expression, opts) + (traits ? JSON.stringify(traits) : "");
  let t = faces.get(key);
  if (t) { faces.delete(key); faces.set(key, t); return t; }
  const spec = EXPRESSIONS[expression];
  if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);
  const c = document.createElement("canvas");
  c.width = c.height = S;
  draw(c.getContext("2d")!, spec, opts ?? {}, traits);
  t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  faces.set(key, t);
  if (faces.size > 160) { const [oldKey, old] = faces.entries().next().value!; old.dispose(); faces.delete(oldKey); }
  return t;
};

/** a shell lying just over the front of the rounded head block (origin at the chin) */
export const faceShell = () => {
  const g = new THREE.PlaneGeometry(1.28, 1.28, 64, 64), pos = g.getAttribute("position");
  const hx = HEAD.w / 2 - HEAD.r, hy = HEAD.h / 2 - HEAD.r, hz = HEAD.d / 2 - HEAD.r;
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i), y = pos.getY(i); // y is centred on the head
    let dx = Math.max(Math.abs(x) - hx, 0), dy = Math.max(Math.abs(y) - hy, 0);
    const len = Math.hypot(dx, dy), max = HEAD.r * 0.995;
    if (len > max) { const k = max / len; dx *= k; dy *= k; if (Math.abs(x) > hx) x = Math.sign(x) * (hx + dx); if (Math.abs(y) > hy) y = Math.sign(y) * (hy + dy); }
    pos.setXYZ(i, x, y + HEAD.h / 2, hz + Math.sqrt(Math.max(0, HEAD.r * HEAD.r - dx * dx - dy * dy)) + 0.004);
  }
  g.computeVertexNormals();
  return g;
};
