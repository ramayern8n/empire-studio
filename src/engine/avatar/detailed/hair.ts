// Hair and hats of the detailed model, at the finish of Brian's: hand-shaped tapered locks over a smooth scalp,
// ribbed knit, stitched brims. Coordinates are studs, origin at the chin, +z = the face; the head block is 1.36 wide,
// 1.2 deep and 1.28 high with rounded edges (see face.ts). Everything is deterministic.
import * as THREE from "three";
import type { HairStyle, HatOpts } from "../hair";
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
  hair: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.66, metalness: 0, side: THREE.DoubleSide }),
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
  dome(k, { y0: 0.55, h: 0.24, off: 0.05, cut: fringeCut(1.04, 0.62, 0.5, 1.0) });
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) // curtain bangs and face-framing locks
    hang(k, s * (0.05 + i * 0.07), 1.3 - i * 0.005, 0.2 - i * 0.07, { drift: s * (0.9 + i * 0.1), dt: 0.5, flare: 0.1, amp: 0.05, waves: 1.0, ph: i, w: 0.2 + (i % 2) * 0.03 });
  for (let row = 0; row < 5; row++) { // the back in five layers, each a little longer, waving
    const n = 8 + row;
    for (let i = 0; i < n; i++) {
      const mid = (n - 1) / 2, phi = PI + ((i / (n - 1)) - 0.5) * (2.3 + 0.12 * row), y1 = -(0.4 + row * 0.12) + (i % 2) * 0.07 - Math.abs(i - mid) * 0.02;
      hang(k, phi, 1.12 - row * 0.06, y1, { flare: 0.1 + row * 0.025, amp: 0.05 + row * 0.008, waves: 1.1, ph: i * 1.7 + row, w: 0.3, n: 10 });
    }
  }
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) // tucked behind the ears, falling down the back
    hang(k, s * (1.45 + i * 0.12), 1.0 - i * 0.04, -0.3 - i * 0.1, { drift: s * 1.15, dt: 0.4, flare: 0.1, amp: 0.04, ph: i, w: 0.26 });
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
    case "bakerHat": bakerHat(k, opts.hat ?? "#6b4a2f"); break;
    default: break; // bald (and backwardsCap, which has its own file)
  }
  k.g.traverse((o) => { o.castShadow = false; }); // hair and hats throw no shadow: it would cut across the face
  return k.g;
};
