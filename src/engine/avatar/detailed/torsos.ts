// Torsos of the detailed model other than the varsity jacket: plain tee, striped knit, plaid flannel and belted coat.
// Fabric is painted at a fixed pixel density, so stripes and plaid squares keep their size on the front, sides and back.
import * as THREE from "three";
import type { CharacterDef } from "../../../schema/cast";
import { cloth, matte, mesh, rblock, ribbon, shade, type V3 } from "./shapes";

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
  } else if (p.kind === "coat") {
    knit(g, w, h, 0.025); folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    g.fillStyle = "rgba(0,0,0,0.3)"; if (face === "front") g.fillRect(w / 2 - 1.5, 0, 3, h); // front seam
  } else { // plain
    knit(g, w, h, 0.02); folds(g, w, h, face === "side" ? 2 : 4, 0.09);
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
  const fabric = (face: Face) => cloth(color, `${JSON.stringify(p)}|${face}`, Math.round((face === "side" ? d : w) * PX), Math.round(h * PX), paint(p, face));
  const topM = matte({ color });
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

  if (p.kind === "plain") {
    hemBand(shade(color, -0.03));
    crew(shade(color, -0.04));
    // stitched seam along the hem and a seam down each side of the chest
    mesh(grp, rblock(w + 0.005, 0.012, d + 0.005, 0.005), matte({ color: shade(color, -0.12) }), [0, hipY + 0.17, 0]);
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
  }
  return grp;
};
