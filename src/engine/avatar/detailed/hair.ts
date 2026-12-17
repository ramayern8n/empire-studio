// Hair and hats of the detailed model, at the finish of Brian's: hand-shaped tapered locks over a smooth scalp,
// ribbed knit, stitched brims. Coordinates are studs, origin at the chin, +z = the face; the head block is 1.36 wide,
// 1.2 deep and 1.28 high with rounded edges (see face.ts). Everything is deterministic.
import * as THREE from "three";
import type { HairStyle, HatOpts } from "../hair";
import { buildForwardCapHair } from "./cap";
import { cloth, flow, lock, matte, mesh, seeded, shade, type V3 } from "./shapes";

const A = 0.68, B = 0.6, TOP = 1.28, PI = Math.PI;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** where the ray at angle phi (0 = front, + = toward +x) leaves a rounded rectangle of half sizes hx, hz and corner radius c */
const rr = (phi: number, hx: number, hz: number, c: number): [number, number] => {
  c = Math.max(0.0001, Math.min(c, hx, hz));
  const dx = Math.sin(phi), dz = Math.cos(phi), tBox = Math.min(hx / Math.max(1e-6, Math.abs(dx)), hz / Math.max(1e-6, Math.abs(dz)));
  const px = dx * tBox, pz = dz * tBox, cx = Math.sign(dx || 1) * (hx - c), cz = Math.sign(dz || 1) * (hz - c);
  if (Math.abs(px) <= hx - c || Math.abs(pz) <= hz - c) return [px, pz];
  const b = dx * cx + dz * cz, t = b + Math.sqrt(Math.max(0, b * b - (cx * cx + cz * cz) + c * c));
  return [dx * t, dz * t];
};
/** a point round the head: phi 0 = front, + = toward +x; `off` stands off the skin. Above the top it closes like a dome of height h */
const P = (phi: number, y: number, off = 0, h = 0.2): V3 => {
  let hx: number, hz: number, c: number;
  if (y <= TOP) { const q = y <= 0.94 ? 0.34 : Math.sqrt(Math.max(0, 0.34 * 0.34 - (y - 0.94) ** 2)); hx = 0.34 + q; hz = 0.26 + q; c = q; }
  else { const s = Math.sqrt(Math.max(0, 1 - ((y - TOP) / h) ** 2)); hx = 0.34 * s; hz = 0.26 * s; c = (1 - s) * 0.26; }
  const [x, z] = rr(phi, hx + off, hz + off, c + off);
  return [x, y, z];
};
const radial = (phi: number, up = 0): V3 => [Math.sin(phi), up, Math.cos(phi)];
/** a hat rises straight from the brow line, then closes in a dome between heights yk and top */
const hatP = (phi: number, y: number, off: number, yk: number, top: number, n = 2.4): V3 => {
  const t = Math.max(0, (y - yk) / (top - yk)), k = y <= yk ? 1 : Math.pow(Math.max(0, 1 - Math.pow(t, n)), 1 / n);
  const [x, z] = rr(phi, (A + off) * k, (B + off) * k, (0.34 + off) * k);
  return [x, y, z];
};
const surface = (cols: number, rows: number, at: (u: number, v: number) => THREE.Vector3, keep?: (p: THREE.Vector3) => boolean) => {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [], pts: THREE.Vector3[] = [];
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) { const p = at(i / cols, j / rows); pts.push(p); pos.push(p.x, p.y, p.z); uv.push(i / cols, j / rows); }
  const row = cols + 1;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const a = j * row + i;
    if (keep && !keep(pts[a].clone().add(pts[a + 1]).add(pts[a + row]).add(pts[a + row + 1]).multiplyScalar(0.25))) continue;
    idx.push(a, a + 1, a + row, a + 1, a + row + 1, a + row);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};
const tube = (grp: THREE.Object3D, pts: THREE.Vector3[] | V3[], r: number, m: THREE.Material, closed = false, seg = 64) =>
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => (p instanceof THREE.Vector3 ? p : new THREE.Vector3(...p))), closed), seg, r, 6, closed), m);

type Kit = { g: THREE.Group; hair: THREE.Material; color: string; rnd: () => number; blunt: number };
const kit = (color: string, seed: number): Kit => ({
  g: new THREE.Group(), color, rnd: seeded(seed), blunt: 0,
  hair: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.54, metalness: 0.03, side: THREE.DoubleSide }),
});
/** a tapered lock from `root` along `dir` (bent toward `bend`) */
const blade = (k: Kit, root: V3, dir: V3, len: number, w: number, tone = 0, bend: V3 = [0, 0, 0]) => {
  const d = new THREE.Vector3(...dir).normalize(), r = new THREE.Vector3(...root), b = new THREE.Vector3(...bend);
  const ctrl = r.clone().addScaledVector(d, len * 0.55).addScaledVector(b, len * 0.18), tip = r.clone().addScaledVector(d, len).addScaledVector(b, len * 0.4);
  return mesh(k.g, lock(root, ctrl.toArray() as V3, tip.toArray() as V3, w, k.color, tone, k.blunt), k.hair);
};
/** a lock hanging from (phi0, y0) to (phi1, y1); `belly` is how far it stands off the head half-way, `end` at the tip */
const strand = (k: Kit, phi0: number, y0: number, phi1: number, y1: number, belly: number, end: number, w: number, tone = 0, h = 0.2) => {
  const ym = lerp(y0, y1, 0.45), pm = (phi0 + phi1) / 2;
  return mesh(k.g, lock(P(phi0, y0, 0.0, h), P(pm, ym, belly, h), P(phi1, y1, end, h), w, k.color, tone, k.blunt), k.hair);
};
/** the smooth mass of hair over the scalp; `cut` gives, for each angle, the height where the hair begins */
const dome = (k: Kit, o: { y0: number; h: number; off?: number; cut?: (phi: number) => number; shadeBy?: number }) => {
  const solid = matte({ color: shade(k.color, o.shadeBy ?? -0.04), roughness: 0.75 });
  const top = TOP + o.h;
  mesh(k.g, surface(88, 34, (u, v) => { // the lower edge follows the hairline, so it is smooth
    const phi = u * PI * 2 - PI, yb = Math.max(o.y0, o.cut ? o.cut(phi) : o.y0), y = yb + Math.sin((v * PI) / 2) * (top - yb);
    return new THREE.Vector3(...P(phi, y, o.off ?? 0.04, o.h));
  }), solid);
};
const tone = (k: Kit, spread = 0.05) => (k.rnd() - 0.5) * spread;
const fringeCut = (front: number, side: number, back: number, edge = 1.0) => (phi: number) => { const a = Math.abs(phi); return a < edge ? front : a < edge + 0.8 ? lerp(front, side, (a - edge) / 0.8) : lerp(side, back, Math.min(1, (a - edge - 0.8) / 0.8)); };

/** options for a hanging lock */
type Hang = { off?: number; flare?: number; tuck?: number; drift?: number; dt?: number; amp?: number; waves?: number; ph?: number; w?: number; tone?: number; n?: number; blunt?: number; h?: number };
const sstep = (t: number) => { const x = Math.min(1, Math.max(0, t)); return x * x * (3 - 2 * x); };
/** the points of a lock that starts on the scalp at (phi0, y0) and falls to y1, drifting sideways and waving as it goes */
const hangPts = (phi0: number, y0: number, y1: number, o: Hang): V3[] => {
  const n = o.n ?? 9, pts: V3[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, y = lerp(y0, y1, t);
    const phi = phi0 + (o.drift ?? 0) * sstep(t / (o.dt ?? 0.5)) + (o.amp ?? 0.05) * Math.sin(t * PI * 2 * (o.waves ?? 1.2) + (o.ph ?? 0)) * t;
    const off = 0.035 + (o.flare ?? 0.1) * Math.pow(t, 0.8) - (o.tuck ?? 0) * Math.pow(Math.max(0, t - 0.7) / 0.3, 2);
    pts.push(P(phi, y, off, o.h ?? 0.22));
  }
  return pts;
};
const hang = (k: Kit, phi0: number, y0: number, y1: number, o: Hang = {}) =>
  mesh(k.g, flow(hangPts(phi0, y0, y1, o), o.w ?? 0.26, k.color, o.tone ?? tone(k, 0.05), o.blunt ?? k.blunt), k.hair);
/** a lock from explicit points */
const lockThrough = (k: Kit, pts: V3[], w: number, blunt = k.blunt, t = tone(k, 0.05), ref?: V3) => mesh(k.g, flow(pts, w, k.color, t, blunt, 0.5, ref), k.hair);
/** a corkscrew ringlet falling along the same path */
const ringlet = (k: Kit, phi0: number, y0: number, y1: number, o: Hang, turns: number, r: number) => {
  const base = new THREE.CatmullRomCurve3(hangPts(phi0, y0, y1, { ...o, n: 6 }).map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const pts: THREE.Vector3[] = [], steps = 44;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, p = base.getPoint(t), T = base.getTangent(t).normalize();
    const u = new THREE.Vector3().crossVectors(T, new THREE.Vector3(1, 0, 0.2)).normalize(), v = new THREE.Vector3().crossVectors(T, u), a = t * turns * PI * 2 + (o.ph ?? 0), rr_ = r * (0.7 + 0.3 * t);
    pts.push(p.clone().addScaledVector(u, Math.cos(a) * rr_).addScaledVector(v, Math.sin(a) * rr_));
  }
  const m = mesh(k.g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, 0.07, 6), matte({ color: shade(k.color, tone(k, 0.1)), roughness: 0.62 }));
  m.castShadow = false;
};

// ------------------------------------------------------------------------------------------------ styles
/** fluffy short hair in tufts (the grandmother's white cloud) */
const tufts = (k: Kit) => {
  k.blunt = 0.9;
  dome(k, { y0: 0.66, h: 0.24, off: 0.05, cut: fringeCut(1.0, 0.8, 0.66) });
  for (let i = 0; i < 30; i++) {
    const phi = -PI + ((i + 0.5) / 30) * PI * 2, a = Math.abs(phi); if (a < 0.8) continue;
    const y = a < 1.8 ? 0.84 + k.rnd() * 0.12 : 0.72 + k.rnd() * 0.12, s = i % 2 ? 1 : -1;
    blade(k, P(phi, y, 0), radial(phi + s * 0.3, -0.25 + k.rnd() * 0.3), 0.34 + k.rnd() * 0.12, 0.2, tone(k), radial(phi + s * 1.4, -0.4));
  }
  for (let i = 0; i < 20; i++) {
    const phi = -PI + ((i + 0.5) / 20) * PI * 2, a = Math.abs(phi), y = 1.04 + k.rnd() * 0.1, s = i % 2 ? 1 : -1;
    if (a < 0.7 && y < 1.1) continue;
    blade(k, P(phi, y, 0), radial(phi + s * 0.2, 0.55 + k.rnd() * 0.25), 0.4 + k.rnd() * 0.12, 0.21, tone(k, 0.07), radial(phi + s * 1.5, 0.2));
  }
  for (let i = 0; i < 9; i++) { // the crown: bigger tufts standing up
    const phi = i * 2.4, r = i === 0 ? 0 : 0.2 + (i % 3) * 0.08, y = TOP + 0.06 - r * 0.2;
    blade(k, [Math.sin(phi) * r, y, Math.cos(phi) * r * 0.9 - 0.04], [Math.sin(phi) * 0.5, 1, Math.cos(phi) * 0.45], 0.44 + k.rnd() * 0.14, 0.22, tone(k, 0.07), radial(phi + 1.4, 0.1));
  }
  for (let i = 0; i < 7; i++) { // a few tufts over the forehead, short so the brows stay free
    const phi = -0.7 + (i / 6) * 1.4;
    blade(k, P(phi, 1.12, 0), [Math.sin(phi) * 0.6, 0.32, 0.75], 0.24 + k.rnd() * 0.06, 0.18, tone(k), [i % 2 ? 0.6 : -0.6, 0.1, 0]);
  }
};

/** short hair standing up in spikes, shaved close at the sides */
const spiky = (k: Kit) => {
  dome(k, { y0: 0.78, h: 0.12, off: 0.025, cut: fringeCut(1.05, 0.86, 0.78, 0.9), shadeBy: -0.02 });
  for (let i = 0; i < 14; i++) { // outer ring
    const phi = -PI + ((i + 0.5) / 14) * PI * 2, a = Math.abs(phi); if (a < 0.45) continue;
    blade(k, P(phi, 1.08, 0), radial(phi, 0.95 + k.rnd() * 0.15), 0.5 + k.rnd() * 0.18, 0.2, tone(k), radial(phi + 1.5, 0));
  }
  for (let i = 0; i < 8; i++) { // inner ring, tall
    const phi = i * 0.8 + 0.2, r = 0.25;
    blade(k, [Math.sin(phi) * r, TOP + 0.04, Math.cos(phi) * r * 0.9 - 0.04], [Math.sin(phi) * 0.28, 1, Math.cos(phi) * 0.25], 0.55 + k.rnd() * 0.2, 0.19, tone(k), [0, 0, 0]);
  }
  blade(k, [0, TOP + 0.05, 0], [0, 1, 0.1], 0.72, 0.2, 0.02);
  for (let i = 0; i < 5; i++) { // front spikes, leaning forward over the forehead, tips above the brows
    const x = -0.46 + i * 0.23;
    blade(k, [x * 0.9, 1.2, 0.38], [x * 0.5, 0.55, 0.7], 0.42 + (i === 2 ? 0.08 : 0), 0.17, tone(k), [0, -0.3, 0]);
  }
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) blade(k, P(s * (0.9 + i * 0.3), 1.0, 0), radial(s * (1.0 + i * 0.3), 0.7), 0.34, 0.15, tone(k)); // short side spikes
};

/** a neat side part: combed hair lying close to the head, a swept fringe from the part, short sides and back */
const sidePart = (k: Kit) => {
  k.blunt = 0.4;
  dome(k, { y0: 0.5, h: 0.2, off: 0.045, cut: fringeCut(1.0, 0.8, 0.7, 1.0), shadeBy: -0.02 });
  tube(k.g, [P(0.42, 1.2, 0.07, 0.2), P(0.3, 1.32, 0.075, 0.2), P(0.1, 1.4, 0.075, 0.2)], 0.014, matte({ color: shade(k.color, -0.35), roughness: 0.9 })); // the part
  for (let i = 0; i < 12; i++) hang(k, 0.4 - i * 0.055, 1.28 + (i % 2) * 0.02, 0.98 - (i % 3) * 0.02, { drift: -0.95 - i * 0.045, dt: 0.9, flare: 0.04, amp: 0.015, w: 0.15, h: 0.2 }); // the swept fringe
  const groove = matte({ color: shade(k.color, -0.2), roughness: 0.9 });
  for (let i = 0; i < 18; i++) { // fine combed lines on the smooth cap
    const phi = 1.1 + (i / 17) * (2 * PI - 2.2), a = Math.abs(((phi + PI) % (2 * PI)) - PI), edge = (a < 1.8 ? 0.9 - (a - 1.0) * 0.1 : 0.82) + 0.05;
    tube(k.g, hangPts(phi * 0.92 + (phi > PI ? 0.18 : 0), 1.42, edge, { flare: 0.0, amp: 0.01, n: 8, h: 0.2, tuck: 0 }).map((p, j) => [p[0] * 1.012, p[1], p[2] * 1.012] as V3), 0.011, groove);
  }
};

/** a chin-length bob with curtain bangs, the ends tucking in under the jaw */
const bob = (k: Kit) => {
  k.blunt = 1.0;
  dome(k, { y0: 0.6, h: 0.22, off: 0.05, cut: fringeCut(1.0, 0.6, 0.5, 1.0), shadeBy: 0.03 });
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) // curtain bangs: parted in the middle, falling to the cheeks
    hang(k, s * (0.07 + i * 0.1), 1.3, 0.78 - i * 0.12, { drift: s * (0.8 + i * 0.1), dt: 0.55, flare: 0.07, tuck: 0.06, amp: 0.015, w: 0.15 });
  for (let i = 0; i < 26; i++) { // the round of the bob, tips turning in
    const phi = 1.1 + (i / 25) * (2 * PI - 2.2);
    hang(k, phi, 1.12, 0.16 + (i % 2) * 0.04, { flare: 0.07, tuck: 0.1, amp: 0.012, w: 0.24, ph: i, waves: 0.8, blunt: 0.6 });
  }
};

/** long hair with curtain bangs, falling in waves past the shoulders; two locks over the front of the shoulders */
const long = (k: Kit) => {
  k.blunt = 0.7;
  dome(k, { y0: 0.55, h: 0.16, off: 0.035, cut: fringeCut(1.04, 0.62, 0.5, 1.0) });
  // Smooth glossy crown fill locks sweeping out from the center part (zero scalp bump!)
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++)
    hang(k, s * (0.04 + i * 0.08), 1.38 - i * 0.015, 0.55 - i * 0.08, { drift: s * (0.82 + i * 0.12), dt: 0.55, flare: 0.08, amp: 0.03, waves: 0.8, ph: i, w: 0.24, h: 0.18 });
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) // curtain bangs and face-framing locks
    hang(k, s * (0.05 + i * 0.07), 1.31 - i * 0.005, 0.2 - i * 0.07, { drift: s * (0.9 + i * 0.1), dt: 0.5, flare: 0.1, amp: 0.05, waves: 1.0, ph: i, w: 0.21 + (i % 2) * 0.03, h: 0.19 });
  for (let row = 0; row < 5; row++) { // the back in five layers, each a little longer, waving
    const n = 8 + row;
    for (let i = 0; i < n; i++) {
      const mid = (n - 1) / 2, phi = PI + ((i / (n - 1)) - 0.5) * (2.3 + 0.12 * row), y1 = -(0.4 + row * 0.12) + (i % 2) * 0.07 - Math.abs(i - mid) * 0.02;
      hang(k, phi, 1.12 - row * 0.06, y1, { flare: 0.1 + row * 0.025, amp: 0.05 + row * 0.008, waves: 1.1, ph: i * 1.7 + row, w: 0.3, n: 10, h: 0.18 });
    }
  }
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) // tucked behind the ears, falling down the back
    hang(k, s * (1.45 + i * 0.12), 1.0 - i * 0.04, -0.3 - i * 0.1, { drift: s * 1.15, dt: 0.4, flare: 0.1, amp: 0.04, ph: i, w: 0.26, h: 0.18 });
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) { // over the front of the shoulders
    const x = s * (0.58 + i * 0.1), z = 0.6 + i * 0.02, e = (i ? -0.85 : -0.6);
    lockThrough(k, [P(s * 1.3, 0.98, 0.03), [s * 0.8, 0.55, 0.5], [x, 0.1, z], [x + s * 0.04, -0.3, z - 0.02], [x - s * 0.02, e, z - 0.04]], 0.19, 0.9);
  }
};

const band = (k: Kit, at: V3, r: number, accent: string, axis: V3 = [0, 0, 0]) => {
  const m = mesh(k.g, new THREE.TorusGeometry(r, r * 0.34, 8, 24), matte({ color: accent, roughness: 0.55 }), at, axis);
  m.castShadow = false; return m;
};

/** a high ponytail with face-framing locks and side-swept bangs; the tail waves to the ends */
const ponytail = (k: Kit, accent: string) => {
  k.blunt = 0.6;
  dome(k, { y0: 0.72, h: 0.24, off: 0.05, cut: fringeCut(1.04, 0.96, 0.8, 1.0), shadeBy: 0 });
  const tie: V3 = [0, 1.2, -0.66];
  for (let i = 0; i < 13; i++) { // combed back from the hairline, lying on the head, to the tie
    const phi = -1.0 + (i / 12) * 2.0, sx = Math.sin(phi);
    lockThrough(k, [P(phi, 1.05, 0.04, 0.24), P(phi * 0.6, 1.3, 0.07, 0.24), [sx * 0.28, 1.4, -0.28], [sx * 0.1, 1.3, -0.55], tie], 0.2 + (i % 2) * 0.02, 0.5);
  }
  for (let i = 0; i < 11; i++) { // combed up from the nape to the tie
    const phi = PI + ((i / 10) - 0.5) * 2.4, sx = Math.sin(phi);
    lockThrough(k, [P(phi, 0.8, 0.05), P(phi, 1.1, 0.07), [sx * 0.45, 1.22, -0.55], [sx * 0.12, tie[1] - 0.04, tie[2] + 0.04]], 0.2, 0.6);
  }
  for (let i = 0; i < 5; i++) hang(k, 0.4 - i * 0.12, 1.3, 1.0 - (i % 2) * 0.03, { drift: -0.85 - i * 0.07, dt: 0.9, flare: 0.06, amp: 0.02, w: 0.17 }); // side-swept bangs
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) hang(k, s * (1.0 + i * 0.12), 1.08, 0.28 - i * 0.12, { drift: s * 0.15, flare: 0.1 + i * 0.03, amp: 0.03, ph: i, w: 0.1, blunt: 0.4 }); // loose strands along the cheeks
  for (let i = 0; i < 9; i++) { // the tail: waves, fanning a little, tips flicking out
    const t = i / 8 - 0.5, w1 = Math.sin(i * 1.9) * 0.05, w2 = Math.cos(i * 1.3 + 1) * 0.07, flick = (i % 2 ? 1 : -1) * 0.08;
    lockThrough(k, [[t * 0.16, tie[1], tie[2]], [t * 0.34 + w1, 0.82, -0.84], [t * 0.62 + w2, 0.3, -0.93], [t * 0.78 - w1, -0.2, -0.94], [t * 0.86 + w2, -0.68, -0.9], [t * 0.95 + flick, -1.1 - (i % 3) * 0.06, -0.84]], 0.26, 0.8);
  }
  mesh(k.g, new THREE.TorusGeometry(0.19, 0.085, 10, 24), matte({ color: accent, roughness: 0.6 }), tie, [0.2, 0, 0]).castShadow = false; // scrunchie
};

/** hair pulled up into a round bun, with side-swept bangs and a few loose locks */
const bun = (k: Kit, accent: string) => {
  k.blunt = 0.6;
  dome(k, { y0: 0.72, h: 0.2, off: 0.05, cut: fringeCut(1.04, 1.0, 0.98, 1.0), shadeBy: 0 });
  const c: V3 = [0, 1.64, -0.2];
  for (let i = 0; i < 13; i++) { // combed up into the bun, lying on the head
    const phi = -1.0 + (i / 12) * 2.0, sx = Math.sin(phi);
    lockThrough(k, [P(phi, 1.05, 0.04, 0.22), P(phi * 0.55, 1.34, 0.07, 0.22), [sx * 0.22, 1.5, -0.12], [sx * 0.1, 1.6, -0.2]], 0.19, 0.5);
  }
  for (let i = 0; i < 11; i++) { // combed up from the nape into the bun
    const phi = PI + ((i / 10) - 0.5) * 2.4, sx = Math.sin(phi);
    lockThrough(k, [P(phi, 0.98, 0.05), P(phi, 1.14, 0.07), [sx * 0.4, 1.34, -0.4], [sx * 0.12, 1.55, -0.24]], 0.2, 0.2);
  }
  const body = mesh(k.g, new THREE.SphereGeometry(0.33, 24, 16), matte({ color: shade(k.color, -0.02), roughness: 0.7 }), c, [0, 0, 0], [1, 0.88, 1]);
  body.castShadow = false;
  for (let i = 0; i < 7; i++) { // locks wrapped round the bun
    const a = (i / 7) * PI * 2, y = c[1] + 0.04 + Math.sin(a * 0.5) * 0.04;
    lockThrough(k, [[c[0] + Math.sin(a) * 0.1, y + 0.29, c[2] + Math.cos(a) * 0.1], [c[0] + Math.sin(a + 0.9) * 0.4, y + 0.16, c[2] + Math.cos(a + 0.9) * 0.4], [c[0] + Math.sin(a + 1.8) * 0.36, y - 0.06, c[2] + Math.cos(a + 1.8) * 0.36], [c[0] + Math.sin(a + 2.5) * 0.2, y - 0.22, c[2] + Math.cos(a + 2.5) * 0.2]], 0.14, 0.4);
  }
  mesh(k.g, new THREE.TorusGeometry(0.28, 0.08, 10, 24), matte({ color: accent, roughness: 0.6 }), [0, 1.36, -0.2], [PI / 2, 0, 0]).castShadow = false; // band
  for (let i = 0; i < 5; i++) hang(k, 0.4 - i * 0.12, 1.3, 1.0 - (i % 2) * 0.03, { drift: -0.85 - i * 0.07, dt: 0.9, flare: 0.06, amp: 0.02, w: 0.17 }); // side-swept bangs
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) hang(k, s * (1.0 + i * 0.12), 1.08, 0.3 - i * 0.12, { drift: s * 0.15, flare: 0.1 + i * 0.03, amp: 0.03, ph: i, w: 0.1, blunt: 0.4 }); // loose locks along the cheeks
};

/** curly hair: a cloud of puffs over the head and corkscrew ringlets falling to the shoulders */
const curly = (k: Kit) => {
  dome(k, { y0: 0.66, h: 0.12, off: 0.03, cut: fringeCut(1.0, 0.82, 0.7, 1.0), shadeBy: -0.1 });
  const puff = (p: V3, r: number) => {
    const m = mesh(k.g, new THREE.IcosahedronGeometry(r, 2), matte({ color: shade(k.color, tone(k, 0.07)), roughness: 0.7 }), p, [k.rnd() * 3, k.rnd() * 3, 0], [1, 0.9, 1]);
    m.castShadow = false;
  };
  const rows: [number, number, number][] = [[1.36, 5, 0.0], [1.24, 9, 0.3], [1.1, 12, 0.15]];
  rows.forEach(([y, count, shift]) => {
    for (let i = 0; i < count; i++) {
      const phi = -PI + ((i + 0.5 + shift) / count) * PI * 2, a = Math.abs(phi);
      if (y < 1.12 && a < 0.95) continue;       // keep the face clear
      const top = y > TOP - 0.02, root: V3 = top ? [Math.sin(phi) * 0.24, TOP + 0.07, Math.cos(phi) * 0.18 - 0.03] : P(phi, y, 0.1);
      puff(root, 0.18 + k.rnd() * 0.04);
    }
  });
  for (let i = 0; i < 7; i++) { const phi = -0.7 + (i / 6) * 1.4; puff(P(phi, 1.16, 0.07), 0.13); } // little curls on the forehead
  puff([0, TOP + 0.12, -0.02], 0.22);
  for (let i = 0; i < 16; i++) { // ringlets round the back and sides, falling to the shoulders
    const phi = 1.15 + (i / 15) * (2 * PI - 2.3), a = Math.abs(((phi + PI) % (2 * PI)) - PI);
    ringlet(k, phi, 1.02, 0.28 - (i % 3) * 0.12 - (a > 2.2 ? 0.25 : 0), { flare: 0.12, amp: 0.025, ph: i, drift: phi < PI ? 0.05 : -0.05 }, 3.2 - (i % 3) * 0.3, 0.075);
  }
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) ringlet(k, s * (1.0 + i * 0.1), 1.1, 0.42 - i * 0.12, { flare: 0.1, amp: 0.02, ph: i * 2, drift: s * 0.1 }, 2.6, 0.07); // framing the face
};

// ------------------------------------------------------------------------------------------------ hats
const ribbed = (color: string, key: string, vertical: number, horizontal: number) =>
  cloth(color, key, 1024, 256, (g, w, h) => {
    g.fillStyle = "rgba(0,0,0,0.13)";
    for (let i = 0; i < vertical; i++) g.fillRect((i / vertical) * w + w / vertical / 2, 0, w / vertical / 2.6, h);
    g.fillStyle = "rgba(255,255,255,0.06)";
    for (let i = 0; i < vertical; i++) g.fillRect((i / vertical) * w, 0, w / vertical / 4, h);
    g.fillStyle = "rgba(0,0,0,0.16)";
    for (let j = 0; j < horizontal; j++) g.fillRect(0, (j / horizontal) * h + h / horizontal / 2, w, h / horizontal / 3);
  });

/** a knitted cap: ribbed folded cuff and a ribbed dome that slouches back */
const beanie = (k: Kit) => {
  const dark = matte({ color: shade(k.color, -0.08), roughness: 0.9 });
  const fabric = ribbed(k.color, "beanie-dome", 44, 0), cuffM = ribbed(shade(k.color, 0.02), "beanie-cuff", 40, 7);
  fabric.side = THREE.DoubleSide; cuffM.side = THREE.DoubleSide;
  const yb = (phi: number) => lerp(0.98, 0.76, (1 - Math.cos(phi)) / 2);   // the cuff sits lower at the back
  const cuffH = 0.27, yk = 1.04, top = 1.7, slouch = 0.2;
  const hp = (phi: number, y: number, off: number) => { const p = hatP(phi, y, off, yk, top), t = Math.max(0, (y - yk) / (top - yk)); return new THREE.Vector3(p[0], p[1], p[2] - slouch * t * t); };
  mesh(k.g, surface(96, 40, (u, v) => { const phi = u * PI * 2 - PI, y0 = yb(phi) + cuffH * 0.7; return hp(phi, y0 + Math.sin((v * PI) / 2) * (top - y0), 0.07); }), fabric);
  mesh(k.g, surface(96, 10, (u, v) => { const phi = u * PI * 2 - PI; return hp(phi, yb(phi) + v * cuffH, 0.095 + 0.025 * Math.sin(v * PI)); }), cuffM);
  for (const v of [0.0, 1.0]) tube(k.g, Array.from({ length: 64 }, (_, i) => { const phi = (i / 64) * PI * 2 - PI; return hp(phi, yb(phi) + v * cuffH, 0.095); }), 0.02, dark, true, 96);
};

/** a rain hat: a rounded crown with a band and a wide brim that droops, lower at the back */
const rainHat = (k: Kit) => {
  const fabric = cloth(k.color, "rain", 256, 256); fabric.side = THREE.DoubleSide;
  const dark = matte({ color: shade(k.color, -0.1), roughness: 0.6 });
  const yk = 1.12, top = 1.7, base = 0.95;
  mesh(k.g, surface(96, 40, (u, v) => { const phi = u * PI * 2 - PI; return new THREE.Vector3(...hatP(phi, base + Math.sin((v * PI) / 2) * (top - base), 0.085, yk, top, 2.6)); }), fabric);
  const brim = (v: number, phi: number): V3 => { const o = 0.085 + v * (0.34 + 0.1 * (1 - Math.cos(phi)) / 2); const [x, z] = rr(phi, A + o, B + o, 0.34 + o); return [x, base - 0.015 - 0.07 * v * v - 0.06 * v * (1 - Math.cos(phi)) / 2, z]; };
  mesh(k.g, surface(96, 8, (u, v) => new THREE.Vector3(...brim(v, u * PI * 2 - PI))), fabric);
  mesh(k.g, surface(96, 8, (u, v) => { const p = brim(v, u * PI * 2 - PI); return new THREE.Vector3(p[0], p[1] - 0.035, p[2]); }), fabric);
  const ring = (v: number, dy: number) => Array.from({ length: 64 }, (_, i) => { const p = brim(v, (i / 64) * PI * 2 - PI); return [p[0], p[1] + dy, p[2]] as V3; });
  tube(k.g, ring(1, -0.017), 0.025, dark, true, 96);  // the rolled edge
  tube(k.g, ring(0.84, 0.012), 0.009, dark, true, 96); // stitching
  tube(k.g, Array.from({ length: 64 }, (_, i) => hatP((i / 64) * PI * 2 - PI, base + 0.12, 0.1, yk, top, 2.6)), 0.04, dark, true, 96); // the band
  for (let i = 0; i < 6; i++) { // seams of the crown
    const phi = (i / 6) * PI * 2 + 0.3;
    tube(k.g, Array.from({ length: 14 }, (_, j) => hatP(phi, base + 0.16 + (j / 13) * (top - base - 0.18), 0.092, yk, top, 2.6)), 0.009, dark);
  }
  mesh(k.g, new THREE.SphereGeometry(0.06, 12, 8), fabric, [0, top + 0.01, -0.02], [0, 0, 0], [1, 0.5, 1]);
};

/** short tousled hair: spikes radiating from the crown, a fringe swept to one side, tufts by the ears and jagged ends at the nape */
const messy = (k: Kit) => {
  k.blunt = 0.15;
  dome(k, { y0: 0.55, h: 0.22, off: 0.05, cut: fringeCut(0.96, 0.8, 0.58, 1.0), shadeBy: -0.02 });
  const yt = TOP + 0.2;
  k.blunt = 0.0;
  for (let i = 0; i < 10; i++) { // outer ring: clumps falling outward over the sides and back
    const a = (i / 10) * PI * 2 + 0.25, dx = Math.sin(a), dz = Math.cos(a), r = 0.46 + (i % 2) * 0.06;
    blade(k, [dx * r * 1.25, yt - 0.14, dz * r * 0.9 - 0.04], [dx * 0.9 - 0.15, 0.2 + (i % 3) * 0.12, dz * 0.7 - 0.2], 0.34 + k.rnd() * 0.12, 0.3, tone(k, 0.06), [-0.3, -0.3, -0.2]);
  }
  for (let i = 0; i < 9; i++) { // inner clumps standing up and swept back
    const a = (i / 9) * PI * 2 + 0.7, dx = Math.sin(a), dz = Math.cos(a), r = 0.1 + (i % 3) * 0.1;
    blade(k, [dx * r * 1.3, yt - 0.1, dz * r * 0.9 - 0.02], [dx * 0.5 - 0.25, 0.75, dz * 0.4 - 0.45], 0.3 + k.rnd() * 0.12, 0.28, tone(k, 0.06), [-0.4, 0.1, -0.5]);
  }
  for (let i = 0; i < 3; i++) // the forelock: thick clumps swept across the forehead, tips pointing to the side
    blade(k, P(0.5 - i * 0.28, 1.3, 0.04), [-0.75 - i * 0.05, -0.2, 0.55], 0.5 - i * 0.03, 0.26, tone(k, 0.05), [-0.4, -0.25, 0.1]);
  k.blunt = 0.15;
  for (let i = 0; i < 4; i++) hang(k, 0.62 - i * 0.18, 1.28, 1.04 - (i % 2) * 0.05, { drift: -0.85 - i * 0.07, dt: 0.8, flare: 0.1, amp: 0.05, w: 0.18, ph: i, blunt: 0.1 });
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) hang(k, s * (1.12 + i * 0.16), 1.12 - i * 0.04, 0.55 - i * 0.07, { drift: s * 0.12, flare: 0.13, amp: 0.03, w: 0.2, ph: i, blunt: 0.0 }); // tufts by the ears
  for (let row = 0; row < 3; row++) for (let i = 0; i < 9; i++) hang(k, PI + ((i / 8) - 0.5) * (2.9 + row * 0.2), 1.15 - row * 0.12, 0.66 - row * 0.1 - (i % 2) * 0.13, { flare: 0.14 + row * 0.03, amp: 0.04, w: 0.32, ph: i * 1.3 + row, blunt: 0.0 }); // the back, jagged at the nape
};

/** Josh's simple short cut: a smooth solid volume, a few wide locks brushed to one side and close sides and back */
const short = (k: Kit) => {
  k.blunt = 0.3;
  dome(k, { y0: 0.62, h: 0.24, off: 0.07, cut: fringeCut(1.1, 0.8, 0.74, 0.75), shadeBy: 0 });
  const add = (r: V3, c: V3, t: V3, w: number, tn = 0) => mesh(k.g, lock(r, c, t, w, k.color, tn, k.blunt), k.hair);
  for (let i = 0; i < 6; i++) { const x = -0.42 + i * 0.17; add([x * 0.5 + 0.1, 1.28, -0.34], [x + 0.04, 1.73 - Math.abs(x) * 0.16, 0.1], [x * 0.85 - 0.1, 1.33 - (i % 2) * 0.03, 0.66 - Math.abs(x) * 0.12], 0.29, (i % 2) * 0.016 - 0.008); } // the top, brushed forward and across
  for (let i = 0; i < 4; i++) hang(k, 0.62 - i * 0.24, 1.36, 0.99 - (i % 2) * 0.05, { drift: -0.75, dt: 0.9, flare: 0.07, amp: 0.02, w: 0.28, blunt: 0.05, tone: 0.01 }); // the fringe
  for (let i = 0; i < 9; i++) hang(k, PI + (i / 8 - 0.5) * 3.3, 1.34, 0.68 + (i % 2) * 0.06, { flare: 0.05, tuck: 0.03, amp: 0.01, w: 0.36, blunt: 0.15, tone: (i % 3) * 0.015 - 0.015 }); // sides and back
  add([0.04, 1.5, -0.08], [-0.02, 1.73, -0.1], [-0.24, 1.67, -0.04], 0.12, 0.02); // one tuft on the crown
};

/** a baker's toque: a ribbed band and a tall pleated top that puffs out and closes in a soft dome; `hairColor` shows under the band */
const bakerHat = (k: Kit, hairColor: string) => {
  const under = kit(hairColor, 31);
  dome(under, { y0: 0.6, h: 0.05, off: 0.035, cut: fringeCut(1.0, 0.84, 0.76, 1.0), shadeBy: -0.02 });
  k.g.add(under.g);
  const pleats = cloth(k.color, "toque" + k.color, 256, 256, (g, w, h) => {
    for (let x = 0; x < w; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, "rgba(255,255,255,0.05)"); gr.addColorStop(0.55, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.14)"); g.fillStyle = gr; g.fillRect(x, 0, 16, h); }
  });
  pleats.side = THREE.DoubleSide;
  const base = 0.98, H = 1.2, ringAt = (phi: number) => P(phi, 1.0, 0.07, 0.2);
  const prof = (v: number) => { const grow = 1 + 0.32 * Math.sin(Math.min(1, Math.max(0, (v - 0.2) / 0.55)) * PI * 0.5); const cap = v > 0.78 ? Math.sqrt(Math.max(0, 1 - Math.pow((v - 0.78) / 0.22, 2))) : 1; return grow * cap; };
  mesh(k.g, surface(96, 48, (u, v) => { const p = ringAt(u * PI * 2 - PI), s = prof(v); return new THREE.Vector3(p[0] * s, base + v * H, p[2] * s - 0.04 * v); }), pleats);
  const bandM = matte({ color: shade(k.color, -0.06), roughness: 0.85 });
  mesh(k.g, surface(96, 6, (u, v) => { const p = ringAt(u * PI * 2 - PI); return new THREE.Vector3(p[0] * 1.012, base - 0.02 + v * 0.26, p[2] * 1.012); }), bandM);
  for (const y of [base - 0.02, base + 0.24]) tube(k.g, Array.from({ length: 64 }, (_, i) => { const p = ringAt((i / 64) * PI * 2 - PI); return [p[0] * 1.016, y, p[2] * 1.016] as V3; }), 0.017, matte({ color: shade(k.color, -0.14), roughness: 0.8 }), true, 96);
};

/** a man's felt hat pulled low: a wide soft brim, a pinched crown and a dark band; `hairColor` shows under it */
const brimHat = (k: Kit, hairColor: string) => {
  const under = kit(hairColor, 33);
  dome(under, { y0: 0.55, h: 0.08, off: 0.04, cut: fringeCut(1.0, 0.8, 0.6, 1.0), shadeBy: -0.02 });
  k.g.add(under.g);
  const felt = matte({ color: k.color, roughness: 0.95, side: THREE.DoubleSide }), band = matte({ color: shade(k.color, -0.2), roughness: 0.7 });
  const ringAt = (phi: number) => P(phi, 1.0, 0.07, 0.2), base = 1.06;
  mesh(k.g, surface(96, 6, (u, v) => { const phi = u * PI * 2 - PI, p = ringAt(phi), s = 1 + v * 0.5; return new THREE.Vector3(p[0] * s, base - v * v * 0.12 - Math.max(0, Math.cos(phi)) * v * 0.08, p[2] * s); }), felt);
  mesh(k.g, surface(96, 28, (u, v) => { const phi = u * PI * 2 - PI, p = ringAt(phi), s = v < 0.7 ? 1 - v * 0.12 : (1 - 0.7 * 0.12) * Math.sqrt(Math.max(0, 1 - Math.pow((v - 0.7) / 0.3, 2))); const pinch = 1 - 0.16 * Math.max(0, Math.cos(phi)) * v; return new THREE.Vector3(p[0] * s * pinch, base + v * 0.82 - (v > 0.85 ? (v - 0.85) * 0.7 : 0), p[2] * s); }), felt);
  mesh(k.g, surface(96, 4, (u, v) => { const p = ringAt(u * PI * 2 - PI), s = 1.02 - v * 0.02; return new THREE.Vector3(p[0] * s, base + 0.02 + v * 0.2, p[2] * s); }), band);
};

/** short hair with a thick swept quiff: big soft locks brushed from one side over to the other, short sides and nape */
const crop = (k: Kit) => {
  k.blunt = 0.55;
  dome(k, { y0: 0.55, h: 0.24, off: 0.065, cut: fringeCut(1.12, 0.6, 0.4, 0.62) });
  const add = (r: V3, c: V3, t: V3, w: number, tn = 0) => mesh(k.g, lock(r, c, t, w, k.color, tn + tone(k, 0.035), k.blunt), k.hair);
  for (let i = 0; i < 7; i++) { // over the crown, from the parting on the left down to the right
    const z = -0.46 + i * 0.16, lift = 1.66 - Math.abs(z) * 0.22 + (i > 4 ? 0.05 : 0);
    add([-0.46, 1.34, z], [0.02, lift + 0.08, z + 0.06], [0.66, 1.26 - (i % 2) * 0.05, z + 0.14], 0.17);
    add([-0.2, 1.4, z + 0.07], [0.2, lift, z + 0.13], [0.7, 1.16, z + 0.2], 0.12, 0.03);
  }
  for (let i = 0; i < 4; i++) // the quiff: rolls up off the forehead and falls to the right, above the band
    add([-0.5 + i * 0.09, 1.28, 0.5], [-0.12 + i * 0.1, 1.74 - i * 0.05, 0.8], [0.5 + i * 0.07, 1.3 - i * 0.02, 0.66 - i * 0.02], 0.19 - i * 0.015, 0.02 * i);
  for (let i = 0; i < 6; i++) { // the short left side, combed down and back
    const z = 0.34 - i * 0.14;
    add([-0.42, 1.42, z], [-0.8, 1.32, z - 0.02], [-0.75, 0.92 - (i % 2) * 0.06, z - 0.1], 0.14, -0.02);
  }
  for (let i = 0; i < 6; i++) add([0.34, 1.42, 0.3 - i * 0.14], [0.8, 1.34, 0.28 - i * 0.14], [0.75, 0.98 - (i % 2) * 0.05, 0.18 - i * 0.14], 0.12, -0.01);
  for (let i = 0; i < 9; i++) { const x = -0.56 + i * 0.14; add([x * 0.7, 1.42, -0.36], [x * 1.1, 1.22, -0.8], [x * 1.05, 0.6 + (i % 2) * 0.07, -0.67], 0.15, -0.02); }
};

/** tousled hair swept to one side off a side parting: a smooth cap under a few big soft locks */
const swoop = (k: Kit) => {
  k.blunt = 0.3;
  dome(k, { y0: 0.55, h: 0.24, off: 0.06, cut: fringeCut(1.1, 0.74, 0.5, 0.8), shadeBy: 0 });
  const add = (r: V3, c: V3, t: V3, w: number, tn = 0) => mesh(k.g, lock(r, c, t, w, k.color, tn + tone(k, 0.04), k.blunt), k.hair);
  for (let i = 0; i < 6; i++) hang(k, 0.66 - i * 0.1, 1.36 - (i % 2) * 0.02, 0.97 + i * 0.012 - (i % 3) * 0.025, { drift: -0.9 - i * 0.09, dt: 0.85, flare: 0.05 + (i % 2) * 0.02, amp: 0.035, w: 0.21, blunt: 0.0 }); // the sweep over the forehead
  for (let i = 0; i < 3; i++) hang(k, 0.74 + i * 0.16, 1.34, 0.9 - i * 0.09, { drift: 0.4, flare: 0.08, w: 0.26, amp: 0.02 }); // the short side of the parting
  for (let i = 0; i < 6; i++) { const x = -0.45 + i * 0.18; add([x * 0.8 + 0.1, 1.36, 0.34], [x - 0.08, 1.68 - Math.abs(x) * 0.22, -0.02], [x * 1.05 - 0.12, 1.33, -0.52], 0.26); } // the top, brushed back and across
  for (let i = 0; i < 11; i++) { const phi = PI + (i / 10 - 0.5) * 3.3; hang(k, phi, 1.3, 0.58 + (i % 2) * 0.07, { flare: 0.09, tuck: 0.04, amp: 0.02, w: 0.32, ph: i, blunt: 0.1 }); } // sides and back
  add([0.08, 1.5, 0.02], [0.02, 1.8, -0.08], [-0.26, 1.7, -0.14], 0.1, 0.03); // one stray tuft on the crown
};

/** a tall swept-up quiff over close shaved sides */
const quiff = (k: Kit) => {
  k.blunt = 0.2;
  dome(k, { y0: 0.7, h: 0.13, off: 0.02, cut: fringeCut(1.12, 0.86, 0.7, 0.8), shadeBy: -0.42 });
  const razor = matte({ color: shade(k.color, 0.05), roughness: 0.8 });
  for (const s of [-1, 1]) for (const dy of [0, 0.09]) tube(k.g, [P(s * 1.0, 1.06 + dy, 0.028, 0.13), P(s * 1.5, 0.98 + dy, 0.028, 0.13), P(s * 2.1, 0.96 + dy, 0.028, 0.13)], 0.013, razor); // two lines shaved into each side
  const mass = mesh(k.g, new THREE.SphereGeometry(0.5, 32, 20), matte({ color: shade(k.color, -0.06), roughness: 0.7 }), [0, 1.34, 0.02], [-0.18, 0, 0], [1.02, 0.56, 1.06]);
  mass.castShadow = false;
  const add = (r: V3, c: V3, t: V3, w: number, tn = 0) => mesh(k.g, lock(r, c, t, w, k.color, tn + tone(k, 0.035), k.blunt), k.hair);
  for (let i = 0; i < 7; i++) { // up off the forehead in a high wave, then back
    const x = -0.39 + i * 0.13, e = 1 - (Math.abs(x) / 0.55) ** 2;
    add([x, 1.14, 0.53], [x * 1.04 - 0.03, 1.7 + 0.3 * e, 0.78], [x * 0.9 + 0.09, 1.52 + 0.24 * e, 0.02], 0.2, i === 2 ? 0.05 : 0);
  }
  for (let i = 0; i < 6; i++) { const x = -0.38 + i * 0.152; add([x, 1.56 - Math.abs(x) * 0.3, 0.16], [x + 0.04, 1.66 - Math.abs(x) * 0.3, -0.24], [x + 0.02, 1.26, -0.6], 0.2, -0.02); }
};

/** hair pinned up in a full round chignon with a deep side sweep, held by two pins of the accent colour */
const updo = (k: Kit, accent: string) => {
  k.blunt = 0.5;
  dome(k, { y0: 0.6, h: 0.3, off: 0.065, cut: fringeCut(1.1, 0.84, 0.62, 0.9), shadeBy: 0 });
  const c: V3 = [0, 1.34, -0.6]; // a full chignon low on the back of the head
  const smooth = matte({ color: k.color, roughness: 0.62 });
  mesh(k.g, new THREE.SphereGeometry(0.44, 32, 22), smooth, c, [0, 0, 0], [1.15, 0.95, 0.85]).castShadow = false;
  for (let i = 0; i < 7; i++) { // locks wrapped round the chignon
    const at = (a: number, r: number): V3 => [c[0] + Math.cos(a) * r * 1.15, c[1] + Math.sin(a) * r, c[2] - 0.34 * Math.sqrt(Math.max(0.05, 1 - (r / 0.46) ** 2)) - 0.03];
    const a0 = (i / 7) * PI * 2;
    lockThrough(k, [at(a0, 0.43), at(a0 + 0.8, 0.33), at(a0 + 1.6, 0.21), at(a0 + 2.3, 0.09)], 0.17, 0.3);
  }
  const add = (r: V3, m: V3, t: V3, w: number) => mesh(k.g, lock(r, m, t, w, k.color, tone(k, 0.03), k.blunt), k.hair);
  for (let i = 0; i < 6; i++) { const x = -0.42 + i * 0.168; add([x + 0.16, 1.36, 0.4], [x - 0.04, 1.82 - Math.abs(x) * 0.3, 0.06], [x * 0.8, 1.45, -0.55], 0.27); } // a high smooth crown brushed back
  for (let i = 0; i < 6; i++) hang(k, 0.62 - i * 0.085, 1.38, 0.98 - (i % 3) * 0.015 + i * 0.01, { drift: -0.85 - i * 0.08, dt: 0.9, flare: 0.09, amp: 0.008, w: 0.27, blunt: 0.3 }); // the side sweep
  for (const s of [-1, 1]) hang(k, s * 1.08, 1.12, 0.32, { drift: s * 0.12, flare: 0.1, amp: 0.06, waves: 1.3, w: 0.1, blunt: 0.2 }); // a curl by each ear
  const clip = matte({ color: accent, roughness: 0.25, metalness: 0.7 });
  for (let i = 0; i < 3; i++) mesh(k.g, new THREE.SphereGeometry(0.055, 12, 10), clip, [-0.66, 1.22 - i * 0.03, 0.12 - i * 0.13]).castShadow = false; // a jewelled comb
};

/** peaked police officer cap over neat short hair: navy flat-top crown, glossy black visor, gold chinstrap & star badge */
const policeCap = (k: Kit, hatColor: string) => {
  // Neat short hair visible on the sides and nape beneath the cap
  dome(k, { y0: 0.62, h: 0.14, off: 0.032, cut: fringeCut(1.06, 0.82, 0.64, 1.0), shadeBy: -0.02 });
  const navy = cloth(hatColor, "pcap" + hatColor);
  const bandMat = matte({ color: "#101624", roughness: 0.68 });
  const visorMat = new THREE.MeshPhysicalMaterial({ color: "#0b0d12", roughness: 0.16, clearcoat: 0.9, clearcoatRoughness: 0.14 });
  const goldMat = new THREE.MeshPhysicalMaterial({ color: "#f0b932", roughness: 0.24, metalness: 0.82 });

  // Tight cap band sitting cleanly above the eyebrows (y = 1.04..1.26)
  mesh(k.g, surface(64, 8, (u, v) => {
    const phi = u * PI * 2 - PI;
    return new THREE.Vector3(...hatP(phi, 1.05 + v * 0.22, 0.085, 1.4, 1.8));
  }), bandMat);

  // Flared flat-top officer crown rising from y = 1.24 to y = 1.72, slightly higher in front
  mesh(k.g, surface(72, 18, (u, v) => {
    const phi = u * PI * 2 - PI;
    const frontLift = Math.max(0, Math.cos(phi)) * 0.16 * v;
    const flare = v < 0.78 ? 1 + 0.18 * Math.sin((v / 0.78) * PI * 0.5) : 1.18 * (1 - ((v - 0.78) / 0.22) ** 1.8);
    const y = 1.24 + v * 0.44 + frontLift;
    const [x, z] = rr(phi, (A + 0.09) * flare, (B + 0.09) * flare, (0.34 + 0.09) * flare);
    return new THREE.Vector3(x, y, z);
  }), navy);

  // Glossy black curved front visor sticking out toward +z
  const vs = new THREE.Shape();
  vs.moveTo(-0.68, 0.08);
  vs.bezierCurveTo(-0.72, 0.62, -0.42, 0.96, 0, 0.98);
  vs.bezierCurveTo(0.42, 0.96, 0.72, 0.62, 0.68, 0.08);
  vs.bezierCurveTo(0.42, 0.28, -0.42, 0.28, -0.68, 0.08);
  const vGeo = new THREE.ExtrudeGeometry(vs, { depth: 0.045, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.015, bevelSegments: 2, curveSegments: 28 });
  vGeo.rotateX(Math.PI / 2); // +shapeY becomes +Z (front visor!)
  const vp = vGeo.getAttribute("position");
  for (let i = 0; i < vp.count; i++) {
    const x = vp.getX(i), z = vp.getZ(i);
    vp.setY(i, vp.getY(i) - 0.18 * z - 0.12 * x * x);
  }
  vGeo.computeVertexNormals();
  mesh(k.g, vGeo, visorMat, [0, 1.09, 0.34]);

  // Gold braided chinstrap cord across front band + side gold buttons
  const cordPts: V3[] = [];
  for (let i = 0; i <= 16; i++) {
    const phi = -1.2 + (i / 16) * 2.4;
    const [x, z] = rr(phi, A + 0.115, B + 0.115, 0.44);
    cordPts.push([x, 1.13 + Math.cos(phi) * 0.018, z]);
  }
  tube(k.g, cordPts, 0.022, goldMat, false, 32);
  for (const s of [-1, 1]) mesh(k.g, new THREE.SphereGeometry(0.045, 12, 8), goldMat, [s * (A + 0.095), 1.13, 0.22]);

  // Metallic gold officer crest shield + star centered on the front of the crown
  const shield = new THREE.Shape();
  shield.moveTo(0, -0.15); shield.quadraticCurveTo(0.14, -0.06, 0.13, 0.11);
  shield.lineTo(0, 0.17); shield.lineTo(-0.13, 0.11); shield.quadraticCurveTo(-0.14, -0.06, 0, -0.15);
  mesh(k.g, new THREE.ExtrudeGeometry(shield, { depth: 0.032, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 2 }), goldMat, [0, 1.43, B + 0.135], [-0.14, 0, 0]);
};

/** sleek modern athletic buzz-fade: crisp squared-off hairline, clean sculpted close-cropped crown, tapered temple & nape fade */
const fade = (k: Kit) => {
  // Subtle skin-tapered lower fade along temples & nape
  dome(k, { y0: 0.74, h: 0.085, off: 0.016, cut: fringeCut(1.06, 0.86, 0.74, 0.88), shadeBy: 0.08 });
  // Crisp sculpted upper buzz-crop volume with clean athletic hairline & subtle micro-grain
  const buzzTex = cloth(k.color, "fade-buzz2" + k.color, 256, 256, (g, w, h) => {
    const r = seeded(91);
    for (let i = 0; i < 2200; i++) {
      const x = r() * w, y = r() * h, rad = 0.9 + r() * 1.6;
      g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.14)";
      g.beginPath(); g.arc(x, y, rad, 0, PI * 2); g.fill();
    }
  });
  const topH = 0.165;
  const topY = TOP + topH;
  const hairline = (phi: number) => {
    const a = Math.abs(phi);
    if (a < 0.76) return 1.045; // clean sharp athletic forehead hairline well above brows
    if (a < 1.18) return lerp(1.045, 0.95, (a - 0.76) / 0.42); // crisp temple corner
    return lerp(0.95, 0.84, Math.min(1, (a - 1.18) / 1.4)); // clean high-mid fade around back
  };
  mesh(k.g, surface(88, 32, (u, v) => {
    const phi = u * PI * 2 - PI;
    const yb = hairline(phi);
    const y = yb + Math.sin((v * PI) / 2) * (topY - yb);
    const off = 0.020 + 0.044 * Math.pow(v, 0.55);
    return new THREE.Vector3(...P(phi, y, off, topH));
  }), buzzTex);
};

/** athletic Scandinavian striker hair: clean golden-blonde swept-back crown into a sculpted high topknot / man-bun with black hair-tie & short sporty ponytail */
const manBun = (k: Kit, accent: string) => {
  const blondeMat = matte({ color: k.color, roughness: 0.52 });
  const blondeHi = matte({ color: shade(k.color, 0.05), roughness: 0.48 });
  const blondeLo = matte({ color: shade(k.color, -0.08), roughness: 0.62 });
  // Smooth clean combed-back golden crown dome (ZERO dark backface ribbons on the forehead!)
  const topH = 0.21;
  const topY = TOP + topH;
  const hairline = (phi: number) => {
    const a = Math.abs(phi);
    if (a < 0.82) return 1.055; // clean combed-back forehead hairline
    if (a < 1.55) return lerp(1.055, 0.90, (a - 0.82) / 0.73);
    return lerp(0.90, 0.76, Math.min(1, (a - 1.55) / 1.5));
  };
  const crownTex = cloth(k.color, "manbun-crown" + k.color, 512, 256, (g, w, h) => {
    // Crisp combed-back directional blonde strands (subtle light & warm-gold streaks, NEVER black!)
    for (let x = 0; x < w; x += 8) {
      g.fillStyle = (x / 8) % 2 === 0 ? "rgba(255,250,220,0.14)" : "rgba(155,112,38,0.12)";
      g.fillRect(x, 0, 4, h);
    }
  });
  mesh(k.g, surface(88, 32, (u, v) => {
    const phi = u * PI * 2 - PI;
    const yb = hairline(phi);
    const y = yb + Math.sin((v * PI) / 2) * (topY - yb);
    const off = 0.042 + 0.032 * Math.sin(v * PI * 0.7);
    return new THREE.Vector3(...P(phi, y, off, topH));
  }), crownTex);

  // Subtle sculpted combed-back golden ridge tubes sweeping from forehead cleanly back to the hair tie
  const tie: V3 = [0, 1.38, -0.66];
  for (let i = 0; i < 9; i++) {
    const phi = -0.92 + (i / 8) * 1.84;
    const sx = Math.sin(phi);
    const m = i % 2 === 0 ? blondeHi : blondeMat;
    tube(k.g, [
      P(phi, 1.07, 0.068, topH),
      P(phi * 0.65, 1.31, 0.088, topH),
      [sx * 0.34, 1.49 - Math.abs(sx) * 0.07, -0.22],
      [sx * 0.12, 1.44, -0.52],
      tie,
    ], 0.065, m, false, 24);
  }
  // Combed-up nape strands leading into the hair tie
  for (let i = 0; i < 7; i++) {
    const phi = PI + ((i / 6) - 0.5) * 1.9;
    const sx = Math.sin(phi);
    tube(k.g, [
      P(phi, 0.80, 0.055, topH),
      P(phi, 1.08, 0.075, topH),
      [sx * 0.34, 1.24, -0.56],
      [sx * 0.08, tie[1] - 0.03, tie[2] + 0.04],
    ], 0.062, blondeLo, false, 18);
  }

  // Sculpted thick golden Viking topknot / bun behind the tie (smooth rounded coils, zero dark artifacts!)
  const bunC: V3 = [0, 1.44, -0.84];
  mesh(k.g, new THREE.SphereGeometry(0.28, 24, 16), blondeMat, bunC, [0.16, 0, 0], [1.06, 0.94, 1.15]).castShadow = false;
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * PI * 2;
    tube(k.g, [
      [bunC[0] + Math.cos(a) * 0.14, bunC[1] + Math.sin(a) * 0.14, bunC[2] + 0.20],
      [bunC[0] + Math.cos(a + 0.9) * 0.30, bunC[1] + Math.sin(a + 0.9) * 0.26, bunC[2] + 0.02],
      [bunC[0] + Math.cos(a + 1.8) * 0.26, bunC[1] + Math.sin(a + 1.8) * 0.22, bunC[2] - 0.20],
      [bunC[0] + Math.cos(a + 2.5) * 0.12, bunC[1] + Math.sin(a + 2.5) * 0.10, bunC[2] - 0.28],
    ], 0.078, i % 2 === 0 ? blondeHi : blondeMat, false, 18);
  }
  // Short energetic athletic blonde tail flicking cleanly down behind the bun
  for (let i = 0; i < 4; i++) {
    const t = i / 3 - 0.5;
    tube(k.g, [
      [t * 0.12, tie[1] + 0.02, tie[2] - 0.10],
      [t * 0.20, 1.24, -0.96],
      [t * 0.26, 0.94 - Math.abs(t) * 0.10, -1.02],
      [t * 0.20, 0.72 - Math.abs(t) * 0.12, -0.94],
    ], 0.075, i % 2 === 0 ? blondeHi : blondeMat, false, 16);
  }
  // Sleek black athletic hair tie around the base of the bun
  mesh(k.g, new THREE.TorusGeometry(0.18, 0.052, 10, 24), matte({ color: accent, roughness: 0.45 }), tie, [0.35, 0, 0]).castShadow = false;
  // Two subtle blonde athletic side wisps tucked cleanly past the temples
  for (const s of [-1, 1]) {
    tube(k.g, [
      P(s * 0.88, 1.06, 0.055, topH),
      P(s * 1.16, 0.96, 0.078, topH),
      P(s * 1.44, 0.84, 0.075, topH),
    ], 0.052, blondeHi, false, 12);
  }
};

/** high-energy bouncy black dreadlocks (IShowSpeed style): tapered buzz fade base + 30 thick hanging locs with vertex-color tips for live hair motion! */
const dreads = (k: Kit) => {
  k.blunt = 0.72;
  // Clean tapered buzz undercut at sides & nape
  dome(k, { y0: 0.76, h: 0.14, off: 0.025, cut: fringeCut(1.06, 0.88, 0.76, 0.90), shadeBy: -0.06 });
  // Outer ring of medium-long locs hanging over temples, sides & back (clear of the eyes!)
  for (let i = 0; i < 16; i++) {
    const phi = -PI + ((i + 0.5) / 16) * PI * 2;
    const a = Math.abs(phi);
    if (a < 0.52) continue; // keep center forehead & eyes super readable
    const drop = a < 1.15 ? 0.58 + (i % 2) * 0.08 : 0.36 + (i % 3) * 0.09;
    const flare = a < 1.15 ? 0.19 : 0.22 + (i % 2) * 0.05;
    hang(k, phi, 1.30 + (i % 2) * 0.03, drop, {
      drift: (phi > 0 ? 1 : -1) * 0.08,
      flare,
      amp: 0.055,
      waves: 1.4,
      ph: i * 1.7,
      w: 0.185,
      n: 10,
      blunt: 0.85,
      h: 0.24,
      tone: tone(k, 0.09),
    });
  }
  // Front foreheadlocs arching forward-outward from the high crown (bouncing just above the eyebrows!)
  for (let i = 0; i < 7; i++) {
    const t = i / 6 - 0.5;
    const phi = t * 1.35;
    const sx = Math.sin(phi);
    const tipY = 0.90 - Math.abs(t) * 0.22 + (i % 2) * 0.05;
    lockThrough(k, [
      [sx * 0.28, 1.44, 0.12],
      [sx * 0.58, 1.50, 0.52],
      [sx * 0.74, 1.24, 0.80],
      [sx * 0.78, tipY, 0.76 + (i % 2) * 0.04],
    ], 0.175, 0.85, tone(k, 0.08));
  }
  // High crown locs erupting upward & cascading outward in all directions (signature energetic silhouette!)
  for (let i = 0; i < 12; i++) {
    const phi = (i / 12) * PI * 2 + 0.2;
    const sx = Math.sin(phi), sz = Math.cos(phi);
    const r0 = 0.18 + (i % 2) * 0.08;
    const r1 = 0.55 + (i % 3) * 0.07;
    const r2 = 0.84 + (i % 2) * 0.08;
    const tipY = sz > 0.35 ? 1.04 + (i % 2) * 0.06 : 0.72 + (i % 3) * 0.09;
    lockThrough(k, [
      [sx * r0, 1.42, sz * r0 * 0.88 - 0.04],
      [sx * r1, 1.66 + (i % 2) * 0.06, sz * r1 * 0.90],
      [sx * r2, 1.36, sz * r2 * 0.92],
      [sx * (r2 + 0.08), tipY, sz * (r2 + 0.06) * 0.90],
    ], 0.17, 0.85, tone(k, 0.09));
  }
};

/** iconic Roblox Bacon Hair (Pal Hair): sweeping thick flat-tapered layered spiky chestnut strips flaring cleanly at sides & crown! */
const baconHair = (k: Kit) => {
  k.blunt = 0.08;
  dome(k, { y0: 0.62, h: 0.22, off: 0.055, cut: fringeCut(1.02, 0.78, 0.62, 0.92), shadeBy: -0.05 });
  // Signature front sweeping spiky "bacon strips" arcing dramatically across the forehead (above brows)
  for (let i = 0; i < 6; i++) {
    const u = i / 5;
    const sx = lerp(-0.56, 0.56, u);
    const dirX = sx < 0.05 ? -0.45 : 0.45;
    lockThrough(k, [
      [sx * 0.72, 1.42, 0.22],
      [sx * 0.96 + dirX * 0.18, 1.36 - (i % 2) * 0.05, 0.68],
      [sx * 1.12 + dirX * 0.34, 1.02 + (i % 2) * 0.07, 0.82 - Math.abs(sx) * 0.12],
    ], 0.25 - Math.abs(u - 0.5) * 0.05, 0.05, tone(k, 0.08));
  }
  // Classic flaring outward side spikes (the unmistakable Bacon Hair side silhouette!)
  for (const s of [-1, 1]) {
    for (let i = 0; i < 5; i++) {
      const z = 0.38 - i * 0.24;
      const yBase = 1.24 - (i % 2) * 0.08;
      const tipY = 0.92 - i * 0.07 + (i % 2) * 0.12;
      lockThrough(k, [
        [s * 0.48, yBase + 0.12, z],
        [s * 0.94, yBase + 0.02, z + 0.04],
        [s * (1.16 + (i % 2) * 0.08), tipY, z - 0.06],
      ], 0.24, 0.06, tone(k, 0.09));
    }
  }
  // Thick tousled spiky crown strips rising & fanning back
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * PI * 2 + 0.35;
    const dx = Math.sin(a), dz = Math.cos(a);
    blade(k, [dx * 0.32, TOP + 0.08, dz * 0.28 - 0.04], [dx * 0.72, 0.85, dz * 0.62 - 0.18], 0.56 + (i % 2) * 0.10, 0.28, tone(k, 0.08), [dx * 0.2, -0.35, dz * 0.2]);
  }
  // Stacked spiky back strips
  for (let row = 0; row < 2; row++) {
    for (let i = 0; i < 7; i++) {
      const phi = PI + ((i / 6) - 0.5) * 2.5;
      hang(k, phi, 1.22 - row * 0.18, 0.56 - row * 0.16 + (i % 2) * 0.08, {
        flare: 0.22 + row * 0.05,
        amp: 0.03,
        w: 0.28,
        blunt: 0.06,
        tone: tone(k, 0.08),
      });
    }
  }
};

/** classic forward baseball cap (Guest / Guest 666): rounded crown, forward curved visor, front emblem patch & neat side hair */
const forwardCap = (k: Kit, hatColor: string, logo?: HatOpts["logo"]) => {
  // Neat short hair visible at sides & back under cap
  dome(k, { y0: 0.64, h: 0.12, off: 0.032, cut: fringeCut(1.06, 0.82, 0.64, 1.0), shadeBy: -0.02 });
  const fabric = cloth(hatColor, "fcap" + hatColor);
  fabric.side = THREE.DoubleSide;
  const dark = matte({ color: shade(hatColor, -0.10), roughness: 0.82 });
  const accentCol = logo?.color ?? "#e0242a";
  const accentMat = matte({ color: accentCol, roughness: 0.45 });
  const yk = 1.04, top = 1.72, base = 0.99;

  // Rounded cap crown
  mesh(k.g, surface(88, 34, (u, v) => {
    const phi = u * PI * 2 - PI;
    return new THREE.Vector3(...hatP(phi, base + Math.sin((v * PI) / 2) * (top - base), 0.085, yk, top, 2.6));
  }), fabric);
  // Crown button on top + 6 panel seams
  mesh(k.g, new THREE.SphereGeometry(0.08, 16, 10), accentMat, [0, top + 0.01, -0.02], [0, 0, 0], [1, 0.5, 1]);
  for (let i = 0; i < 6; i++) {
    const phi = (i / 6) * PI * 2 + 0.52;
    tube(k.g, Array.from({ length: 12 }, (_, j) => hatP(phi, base + 0.04 + (j / 11) * (top - base - 0.05), 0.092, yk, top, 2.6)), 0.008, dark);
  }
  // Curved forward visor pointing cleanly toward +Z (face direction!)
  const vs = new THREE.Shape();
  vs.moveTo(-0.70, 0.08);
  vs.bezierCurveTo(-0.74, 0.66, -0.44, 1.06, 0, 1.08);
  vs.bezierCurveTo(0.44, 1.06, 0.74, 0.66, 0.70, 0.08);
  vs.bezierCurveTo(0.44, 0.30, -0.44, 0.30, -0.70, 0.08);
  const vGeo = new THREE.ExtrudeGeometry(vs, { depth: 0.046, bevelEnabled: true, bevelThickness: 0.016, bevelSize: 0.016, bevelSegments: 2, curveSegments: 28 });
  vGeo.rotateX(Math.PI / 2); // +shapeY becomes +Z (forward!)
  const vp = vGeo.getAttribute("position");
  for (let i = 0; i < vp.count; i++) {
    const x = vp.getX(i), z = vp.getZ(i);
    vp.setY(i, vp.getY(i) - 0.14 * z - 0.14 * x * x);
  }
  vGeo.computeVertexNormals();
  mesh(k.g, vGeo, fabric, [0, base + 0.05, 0.36]);
  // Crisp front emblem badge (KreekCraft gets a sleek framed "K" badge + golden-brown bangs peeking under the visor!)
  if (logo?.text === "K") {
    const fbg = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.24, 0.045), matte({ color: "#14161c", roughness: 0.45 }));
    fbg.position.set(0, 1.32, B + 0.125);
    fbg.rotation.set(-0.18, 0, 0);
    k.g.add(fbg);
    const fin = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.16, 0.052), accentMat);
    fin.position.set(0, 1.32, B + 0.13);
    fin.rotation.set(-0.18, 0, 0);
    k.g.add(fin);
    // Brian-grade peeking bangs & side tufts cleanly beneath the red baseball cap!
    k.blunt = 0.08;
    for (let i = 0; i < 6; i++) {
      const phi = -0.68 + (i / 5) * 1.36;
      const tipY = 0.94 - Math.abs(phi) * 0.10 + (i % 2) * 0.025;
      hang(k, phi, 1.12, tipY, { drift: -0.22 + (i % 2) * 0.10, dt: 0.85, flare: 0.09, amp: 0.02, w: 0.17, blunt: 0.04, tone: (i % 3) * 0.02 - 0.02 });
    }
    for (const s of [-1, 1]) {
      for (let i = 0; i < 3; i++) {
        hang(k, s * (1.08 + i * 0.22), 1.06, 0.58 - i * 0.06, { drift: s * 0.10, flare: 0.12, amp: 0.02, w: 0.19, blunt: 0.05, tone: (i % 2) * 0.025 - 0.01 });
      }
    }
    for (let i = 0; i < 6; i++) {
      const phi = PI + (i / 5 - 0.5) * 2.1;
      hang(k, phi, 1.04, 0.52 + (i % 2) * 0.06, { flare: 0.11, amp: 0.02, w: 0.24, blunt: 0.08 });
    }
  } else {
    const emblem = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.32, 0.045), accentMat);
    emblem.position.set(0, 1.32, B + 0.125);
    emblem.rotation.set(-0.18, 0, Math.PI / 4);
    k.g.add(emblem);
    const innerSq = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.052), matte({ color: "#ffffff", roughness: 0.35 }));
    innerSq.position.set(0, 1.32, B + 0.13);
    innerSq.rotation.set(-0.18, 0, Math.PI / 4);
    k.g.add(innerSq);
  }
};

/** iconic Roblox Builderman construction hard hat: glossy ribbed shell, raised center crest, wrap-around brim & neat side hair */
const hardHat = (k: Kit, hatColor: string) => {
  dome(k, { y0: 0.66, h: 0.10, off: 0.03, cut: fringeCut(1.06, 0.84, 0.66, 1.0), shadeBy: -0.02 });
  const shell = new THREE.MeshPhysicalMaterial({ color: hatColor, roughness: 0.24, metalness: 0.04, clearcoat: 0.85, clearcoatRoughness: 0.18, side: THREE.DoubleSide });
  const trim = new THREE.MeshPhysicalMaterial({ color: shade(hatColor, -0.14), roughness: 0.35, clearcoat: 0.5 });
  const yk = 1.08, top = 1.82, base = 1.02;
  // Glossy hard-hat dome shell
  mesh(k.g, surface(88, 34, (u, v) => {
    const phi = u * PI * 2 - PI;
    return new THREE.Vector3(...hatP(phi, base + Math.sin((v * PI) / 2) * (top - base), 0.115, yk, top, 2.3));
  }), shell);
  // Iconic center reinforcement ridge crest running front-to-back over crown
  const ridgePts: V3[] = [];
  for (let i = 0; i <= 16; i++) {
    const t = i / 16;
    const ang = -PI * 0.45 + t * PI * 0.90;
    const z = Math.sin(ang) * (B + 0.13);
    const y = base + 0.08 + Math.cos(ang) * (top - base + 0.06);
    ridgePts.push([0, y, z]);
  }
  tube(k.g, ridgePts, 0.115, shell, false, 32);
  // Wrap-around flared safety rim + extended front peak
  const brim = (v: number, phi: number): V3 => {
    const frontExt = Math.max(0, Math.cos(phi)) ** 1.6 * 0.26;
    const o = 0.115 + v * (0.14 + frontExt);
    const [x, z] = rr(phi, A + o, B + o, 0.34 + o);
    return [x, base + 0.01 - 0.045 * v, z];
  };
  mesh(k.g, surface(88, 6, (u, v) => new THREE.Vector3(...brim(v, u * PI * 2 - PI))), shell);
  tube(k.g, Array.from({ length: 64 }, (_, i) => brim(1.0, (i / 64) * PI * 2 - PI)), 0.028, trim, true, 88);
  // Crisp reflective safety badge on front
  const badge = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.22, 0.04), new THREE.MeshPhysicalMaterial({ color: "#f6f8fc", roughness: 0.22, metalness: 0.25 }));
  badge.position.set(0, 1.38, B + 0.155);
  badge.rotation.set(-0.22, 0, 0);
  k.g.add(badge);
};

export const buildDetailedHair = (style: HairStyle, color: string, opts: HatOpts = {}) => {
  const k = kit(color, 7 + style.length * 13);
  const accent = opts.hat ?? (new THREE.Color(color).getHSL({ h: 0, s: 0, l: 0 }).l > 0.45 ? "#c8484f" : "#e2b13c");
  switch (style) {
    case "tufts": tufts(k); break;
    case "spikyTop": spiky(k); break;
    case "sidePart": sidePart(k); break;
    case "bob": bob(k); break;
    case "long": long(k); break;
    case "ponytail": ponytail(k, accent); break;
    case "bun": bun(k, accent); break;
    case "curly": curly(k); break;
    case "beanie": beanie(k); break;
    case "rainHat": rainHat(k); break;
    case "messy": messy(k); break;
    case "short": short(k); break;
    case "crop": crop(k); break;
    case "swoop": swoop(k); break;
    case "quiff": quiff(k); break;
    case "updo": updo(k, accent); break;
    case "bakerHat": bakerHat(k, opts.hat ?? "#6b4a2f"); break;
    case "brimHat": brimHat(k, opts.hat ?? "#4a3a30"); break;
    case "policeCap": policeCap(k, opts.hat ?? "#162440"); break;
    case "fade": fade(k); break;
    case "manBun": manBun(k, opts.hat ?? "#1b1d22"); break;
    case "dreads": dreads(k); break;
    case "baconHair": baconHair(k); break;
    case "forwardCap":
      if (opts.logo?.text === "K") return buildForwardCapHair(color, opts);
      forwardCap(k, opts.hat ?? "#15161b", opts.logo);
      break;
    case "hardHat": hardHat(k, opts.hat ?? "#f28818"); break;
    default: break; // bald (and backwardsCap, which has its own file)
  }
  k.g.traverse((o) => { o.castShadow = false; o.receiveShadow = false; }); // hair and hats throw no shadow and avoid thin-ribbon backface shadow stripes
  return k.g;
};
