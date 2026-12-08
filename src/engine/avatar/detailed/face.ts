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
const LOCKED: Mouth[] = ["scream", "grit", "teethGrid", "zigzag"];

type P = [number, number];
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
const brow = (g: CanvasRenderingContext2D, a: P, b: P, bow: number, thick: number) => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + bow;
  g.fillStyle = "#2b140b";
  g.beginPath(); g.moveTo(X(a[0]), Y(a[1] + thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my + thick), X(b[0]), Y(b[1] + thick * 0.28));
  g.quadraticCurveTo(X(b[0] + (b[0] - a[0]) * 0.07), Y(b[1]), X(b[0]), Y(b[1] - thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my - thick * 0.1), X(a[0]), Y(a[1] - thick * 0.28));
  g.quadraticCurveTo(X(a[0] - (b[0] - a[0]) * 0.07), Y(a[1]), X(a[0]), Y(a[1] + thick * 0.28));
  g.fill();
};

const brows = (g: CanvasRenderingContext2D, kind: Brows | undefined, eyes: string) => {
  const high = eyes === "hollow" || eyes === "wide" ? 0.035 : 0;
  for (const s of [-1, 1]) {
    const inner = (y: number): P => [s * 0.075, y + high], outer = (y: number): P => [s * 0.275, y + high];
    if (kind === "angry") brow(g, inner(0.755), outer(0.885), 0.012, 0.062);
    else if (kind === "worried") brow(g, inner(0.885), outer(0.8), 0.018, 0.048);
    else if (kind === "oneArch") { if (s > 0) brow(g, inner(0.805), [0.292, 0.893 + high], 0.04, 0.066); else brow(g, inner(0.8), outer(0.825), 0.012, 0.056); }
    else if (kind === "raised") brow(g, inner(0.885), outer(0.875), 0.06, 0.046);
    else if (kind === "flat") brow(g, inner(0.775), outer(0.79), 0.004, 0.058);
    else brow(g, inner(0.828), outer(0.825), 0.045, 0.05);
  }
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
      case "halfLid":
        g.save(); g.beginPath(); g.rect(X(x - 0.1), Y(y + 0.028), 0.2 * PX, 0.2 * PX); g.clip();
        oval(g, x, y, EYE.rx * 1.04, EYE.ry, INK); oval(g, x + 0.018, y - 0.01, 0.017, 0.02, "#ffffff"); g.restore();
        curve(g, [cx - 0.075, y + 0.026], [cx, y + 0.044], [cx + 0.075, y + 0.026], 0.03); break;
      case "closedWavy": curve(g, [cx - 0.085, cy - 0.025], [cx, cy + 0.105], [cx + 0.085, cy - 0.025], 0.042); curve(g, [cx + s * 0.08, cy - 0.012], [cx + s * 0.1, cy - 0.004], [cx + s * 0.118, cy + 0.012], 0.024); break;
      case "arcs": curve(g, [cx - 0.08, cy - 0.02], [cx, cy + 0.11], [cx + 0.08, cy - 0.02], 0.038); break;
      case "lines": curve(g, [cx - 0.075, cy], [cx, cy - 0.032], [cx + 0.075, cy], 0.034); break;
      case "chevron": poly(g, [[cx + s * 0.075, cy + 0.07], [cx - s * 0.065, cy], [cx + s * 0.075, cy - 0.07]], 0.038); break;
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
    case "bigO": oval(g, 0, y - 0.02, 0.098, 0.12, INK); oval(g, 0, y - 0.02, 0.08, 0.102, MOUTH); oval(g, 0.004, y - 0.085, 0.048, 0.032, TONGUE); break;
    case "side": curve(g, [0.01, y - 0.012], [0.085, y - 0.025], [0.16, y + 0.018], 0.028); break;
    case "tongue": oval(g, 0.055, y - 0.075, 0.06, 0.072, INK); oval(g, 0.055, y - 0.075, 0.044, 0.057, TONGUE); curve(g, [0.055, y - 0.04], [0.056, y - 0.07], [0.055, y - 0.095], 0.01, "#b8405a");
      curve(g, [-0.15, y + 0.022], [0, y - 0.072], [0.15, y + 0.022], 0.03); break;
    case "talkA": openMouth(g, 0.22, 0.17, y - 0.008, 0.05); break;
    case "talkE": openMouth(g, 0.29, 0.095, y); break;
    case "talkM": curve(g, [-0.085, y], [0, y - 0.022], [0.085, y], 0.028); break;
  }
};

/** closed mouths that a talking character can return to between syllables, so the expression keeps its character */
const CLOSED: Mouth[] = ["smirk", "smileU", "wideU", "frown", "dash", "wavy", "side"];

const draw = (g: CanvasRenderingContext2D, base: FaceSpec, opts: FaceOpts) => {
  const spec: FaceSpec = { ...base };
  if (opts.mouth && !LOCKED.includes(spec.mouth)) spec.mouth = opts.mouth === "talkM" && CLOSED.includes(base.mouth) ? base.mouth : opts.mouth;
  if (opts.blink && BLINKABLE.includes(spec.eyes)) spec.eyes = "lines";
  if (opts.look) spec.look = opts.look;
  for (const s of [-1, 1]) { // a soft blush, stronger when embarrassed
    const x = X(s * 0.34), y = Y(0.42), r = (spec.blush ? 0.19 : 0.15) * PX, b = g.createRadialGradient(x, y, 0, x, y, r);
    b.addColorStop(0, `rgba(236,80,76,${spec.blush ? 0.55 : 0.15})`); b.addColorStop(1, "rgba(236,80,76,0)");
    g.fillStyle = b; g.fillRect(x - r, y - r, r * 2, r * 2);
    if (spec.blush) for (const k of [-0.05, 0, 0.05]) curve(g, [s * 0.34 + k - 0.012, 0.395], [s * 0.34 + k, 0.42], [s * 0.34 + k + 0.014, 0.445], 0.011, "rgba(190,50,50,0.8)");
  }
  eyes(g, spec);
  brows(g, spec.brows, spec.eyes);
  mouth(g, spec.mouth);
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
export const detailedFaceTexture = (expression: string, opts?: FaceOpts): THREE.Texture => {
  const key = faceKey(expression, opts);
  let t = faces.get(key);
  if (t) { faces.delete(key); faces.set(key, t); return t; }
  const spec = EXPRESSIONS[expression];
  if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);
  const c = document.createElement("canvas");
  c.width = c.height = S;
  draw(c.getContext("2d")!, spec, opts ?? {});
  t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  faces.set(key, t);
  if (faces.size > 48) { const [oldKey, old] = faces.entries().next().value!; old.dispose(); faces.delete(oldKey); }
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
