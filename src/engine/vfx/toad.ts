// `toad`: the hero toad of funny-toad-flip. Rounded-block body, jointed limbs posed from a named pose table, hooded
// eyes, a throat that puffs when it croaks and a whole-body flip. The origin is the seat (top of a fence plank), it
// faces +z. Everything is computed from the frame: keys for place, pose, flip, turn and eyelids.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type V3 = [number, number, number];
/** joints of the LEFT side (+x is mirrored from it); `r` overrides joints of the right side */
type Side = { hip: V3; knee: V3; ankle: V3; toe: V3; elbow: V3; hand: V3 };
type Pose = Side & { lean: number; head: number; r?: Partial<Side> };

const SIT: Pose = { lean: -5, head: 0, hip: [0.5, 0.38, 0.1], knee: [0.9, 0.3, 0.68], ankle: [0.36, -0.42, 0.62], toe: [0.44, -0.84, 0.68], elbow: [0.98, 0.7, 0.26], hand: [0.86, 0.1, 0.46] };
const POSES: Record<string, Pose> = {
  sit: SIT,
  crouch: { ...SIT, lean: 20, knee: [1.08, 0.6, 0.48], ankle: [0.66, 0.1, 0.12], toe: [0.84, 0.05, 0.56], elbow: [0.98, 0.56, 0.5], hand: [0.62, 0.08, 0.68] },
  leap: { lean: -18, head: 0, hip: [0.48, 0.36, 0], knee: [0.72, -0.24, -0.1], ankle: [0.48, -0.84, -0.26], toe: [0.56, -1.3, -0.3], elbow: [1.02, 1.36, 0.24], hand: [1.14, 1.96, 0.34] },
  tuck: { lean: 14, head: 0, hip: [0.5, 0.4, 0.1], knee: [0.8, 0.96, 0.72], ankle: [0.46, 0.34, 0.7], toe: [0.5, 0.06, 1.08], elbow: [0.96, 0.74, 0.66], hand: [0.62, 0.72, 0.96] },
  flip: { lean: 4, head: 0, hip: [0.5, 0.38, 0.1], knee: [1.2, 0.52, 0.64], ankle: [0.76, -0.24, 0.34], toe: [1.0, -0.62, 0.46], elbow: [1.2, 1.2, 0.36], hand: [1.54, 1.52, 0.6] },
  perch: { ...SIT, lean: -4, hip: [0.48, 0.36, 0], knee: [1.14, 0.56, 0.36], ankle: [0.68, 0.08, 0.14], toe: [0.82, 0.0, 0.56], elbow: [0.9, 0.62, 0.42], hand: [0.5, 0.08, 0.7] },
  // the right arm comes forward, straight at whoever is in front
  point: { ...SIT, lean: 3, r: { elbow: [-0.94, 1.0, 0.86], hand: [-0.78, 1.1, 1.64] } },
  // the right arm points at the ground in front: "down there, you"
  down: { ...SIT, lean: 10, r: { elbow: [-1.16, 0.86, 0.84], hand: [-1.2, 0.04, 1.36] } },
};

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const blot = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, a: number, col: string) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, Math.PI * 2); g.fill(); };
const limbTexture = () => paint(256, 256, (g) => {
  const r = rng(29);
  g.fillStyle = "#bd7d33"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 30; i++) blot(g, r() * 256, r() * 256, 10 + r() * 20, 7 + r() * 12, r() * 3, `rgba(102,56,22,${0.35 + r() * 0.3})`);
  for (let i = 0; i < 700; i++) blot(g, r() * 256, r() * 256, 1 + r() * 2.4, 1 + r() * 2.4, 0, r() < 0.5 ? "rgba(80,42,14,0.4)" : "rgba(255,224,160,0.4)");
});
const irisTexture = () => paint(512, 256, (g) => { // sphere map, u = 0.25 faces +z
  g.fillStyle = "#c9811c"; g.fillRect(0, 0, 512, 256);
  blot(g, 128, 128, 74, 78, 0, "#3a1c06"); blot(g, 128, 128, 66, 70, 0, "#f0b52e"); blot(g, 128, 136, 56, 52, 0, "#ffd65a");
  blot(g, 128, 130, 46, 40, 0, "#100a05");
  blot(g, 106, 106, 16, 17, 0, "#ffffff"); blot(g, 152, 150, 7, 7, 0, "#fff6e0");
});

type P3 = [number, number, number];
const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
/** the whole body and head of the sitting toad */
const bodySdf = (x: number, y: number, z: number) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.52, -0.1], [0.74, 0.54, 0.64]);                    // hips
  d = smin(d, ell(x, y, z, [0, 0.9, 0.06], [0.66, 0.62, 0.56]), 0.3);           // chest and belly
  d = smin(d, ell(x, y, z, [0, 1.47, 0.08], [0.8, 0.47, 0.62]), 0.26);          // wide head
  d = smin(d, ell(x, y, z, [0, 1.4, 0.46], [0.52, 0.3, 0.36]), 0.18);           // blunt muzzle
  d = smin(d, ell(ax, y, z, [0.43, 1.78, 0.2], [0.31, 0.28, 0.31]), 0.14);      // eye mounds
  d = smin(d, ell(ax, y, z, [0.58, 1.52, -0.14], [0.24, 0.17, 0.3]), 0.14);     // the glands behind the eyes
  d = smin(d, ell(ax, y, z, [0.52, 0.4, 0.14], [0.33, 0.32, 0.42]), 0.16);      // thigh roots
  return d;
};
const hashN = (x: number, y: number, z: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
const noise = (x: number, y: number, z: number) => {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z), s = (t: number) => t * t * (3 - 2 * t), fx = s(x - ix), fy = s(y - iy), fz = s(z - iz);
  const L = (a: number, b: number, t: number) => a + (b - a) * t, n = (i: number, j: number, k: number) => hashN(ix + i, iy + j, iz + k);
  return L(L(L(n(0, 0, 0), n(1, 0, 0), fx), L(n(0, 1, 0), n(1, 1, 0), fx), fy), L(L(n(0, 0, 1), n(1, 0, 1), fx), L(n(0, 1, 1), n(1, 1, 1), fx), fy), fz);
};
const step01 = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const C = (h: string) => new THREE.Color(h);
/** skin colour at a point: orange-brown back with dark blotches, cream chin and belly, warm muzzle */
const skinAt = (x: number, y: number, z: number, out: THREE.Color) => {
  out.copy(C("#b9772c")).lerp(C("#d99a44"), step01(0.45, 0.62, noise(x * 3.1, y * 3.1, z * 3.1)));
  out.lerp(C("#6f3f17"), step01(0.6, 0.72, noise(x * 5.5 + 9, y * 5.5, z * 5.5)) * 0.85);
  out.lerp(C("#4a280e"), step01(0.7, 0.8, noise(x * 14, y * 14 + 4, z * 14)) * 0.6);
  out.lerp(C("#e07f2a"), (1 - step01(0.2, 0.52, Math.hypot(x * 0.8, (y - 1.46) * 1.5, z - 0.82))) * 0.85);  // muzzle
  // cream underside: below the mouth and down the belly, fading to the flanks
  const mouthY = 1.315 + 0.11 * (x / 0.62) ** 2;
  const under = (1 - step01(mouthY - 0.05, mouthY + 0.005, y)) * step01(-0.02, 0.24, z) * (1 - step01(0.4, 0.62, Math.abs(x) + (noise(x * 7, y * 7, z * 7) - 0.5) * 0.16 - (y > 1.1 ? 0.14 : 0)));
  const cream = C("#f6e3b4").lerp(C("#c69a62"), step01(0.66, 0.78, noise(x * 12, y * 12, z * 12 + 3)) * 0.7);
  return out.lerp(cream, under);
};
/** surface nets over the distance field: one smooth closed mesh */
export const meshSdf = (sdf: (x: number, y: number, z: number) => number, min: P3, max: P3, step: number, paintAt = skinAt) => {
  const n = [0, 1, 2].map((i) => Math.ceil((max[i] - min[i]) / step) + 1), [nx, ny, nz] = n;
  const val = new Float32Array(nx * ny * nz), id = (i: number, j: number, k: number) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) val[id(i, j, k)] = sdf(min[0] + i * step, min[1] + j * step, min[2] + k * step);
  const vid = new Int32Array(nx * ny * nz).fill(-1), pos: number[] = [], nor: number[] = [], col: number[] = [], ind: number[] = [], c = new THREE.Color();
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let sx = 0, sy = 0, sz = 0, m = 0;
    for (let q = 0; q < 8; q++) for (const bit of [1, 2, 4]) {
      if (q & bit) continue;
      const r = q | bit, a = val[id(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))], b = val[id(i + (r & 1), j + ((r >> 1) & 1), k + (r >> 2))];
      if (a < 0 === b < 0) continue;
      const t = a / (a - b);
      sx += (q & 1) + ((r & 1) - (q & 1)) * t; sy += ((q >> 1) & 1) + (((r >> 1) & 1) - ((q >> 1) & 1)) * t; sz += (q >> 2) + ((r >> 2) - (q >> 2)) * t; m++;
    }
    if (!m) continue;
    const x = min[0] + (i + sx / m) * step, y = min[1] + (j + sy / m) * step, z = min[2] + (k + sz / m) * step, e = 0.01;
    vid[id(i, j, k)] = pos.length / 3;
    pos.push(x, y, z);
    const g = new THREE.Vector3(sdf(x + e, y, z) - sdf(x - e, y, z), sdf(x, y + e, z) - sdf(x, y - e, z), sdf(x, y, z + e) - sdf(x, y, z - e)).normalize();
    nor.push(g.x, g.y, g.z);
    paintAt(x, y, z, c); col.push(c.r, c.g, c.b);
  }
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) for (let a = 0; a < 3; a++) {
    const p = [i, j, k], b = (a + 1) % 3, d = (a + 2) % 3;
    if (p[b] < 1 || p[d] < 1) continue;
    const q = [...p]; q[a]++;
    const inside = val[id(i, j, k)] < 0;
    if (inside === val[id(q[0], q[1], q[2])] < 0) continue;
    const cell = (db: number, dd: number) => { const r = [...p]; r[b] += db; r[d] += dd; return vid[id(r[0], r[1], r[2])]; };
    const v = [cell(0, 0), cell(-1, 0), cell(-1, -1), cell(0, -1)];
    if (inside) ind.push(v[0], v[1], v[2], v[0], v[2], v[3]); else ind.push(v[0], v[2], v[1], v[0], v[3], v[2]);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(ind);
  return geo;
};
let BODY: THREE.BufferGeometry | null = null;
/** first point of the body hit by a ray going -z through (x, y), lifted by `out` */
const onFront = (x: number, y: number, out = 0) => {
  let z = 1.6;
  while (z > -0.5 && bodySdf(x, y, z) > 0.002) z -= Math.max(0.004, bodySdf(x, y, z) * 0.6);
  return new THREE.Vector3(x, y, z + out);
};

export const buildToad = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), spin = new THREE.Group(), body = new THREE.Group();
  const CY = 0.85;                                   // the body centre the flip turns around
  root.add(spin); spin.position.y = CY; spin.add(body); body.position.y = -CY;
  const limb = new THREE.MeshStandardMaterial({ map: limbTexture(), roughness: 0.55, emissive: "#ffffff", emissiveIntensity: 0.07 });
  limb.emissiveMap = limb.map;
  const plain = (color: string, rough = 0.55, glowK = 0.08) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glowK });
  const dark = plain("#3d1d0c", 0.5, 0), toeMat = plain("#d9a564"), lidMat = plain("#b9772c"), sac = plain("#f4dfae", 0.4, 0.14);
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const ball = (r: number) => new THREE.SphereGeometry(r, 28, 20);

  const torso = new THREE.Group(); body.add(torso);
  const geo = (BODY ??= meshSdf(bodySdf, [-1.1, -0.1, -0.9], [1.1, 2.25, 1.05], 0.028));
  add(torso, geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.52, emissive: "#3a1c06", emissiveIntensity: 0.25 }));
  // warts: little bumps sitting on the back, taking the colour of the skin under them
  const R = rng(91), gp = geo.getAttribute("position"), gn = geo.getAttribute("normal"), gc = geo.getAttribute("color");
  for (let placed = 0, tries = 0; placed < 90 && tries < 4000; tries++) {
    const i = Math.floor(R() * gp.count), nz = gn.getZ(i), ny = gn.getY(i);
    if (!(nz < 0.1 || (ny > 0.75 && gp.getZ(i) < 0.15))) continue;
    const size = 0.022 + R() * R() * 0.05, m = new THREE.MeshStandardMaterial({ roughness: 0.45 });
    m.color.setRGB(gc.getX(i) * 0.82, gc.getY(i) * 0.8, gc.getZ(i) * 0.8);
    add(torso, new THREE.SphereGeometry(size, 10, 8), m, gp.getX(i), gp.getY(i), gp.getZ(i)); placed++;
  }
  // mouth: one line lying on the skin, corners turned up a little; two nostrils
  const mouth = new THREE.CatmullRomCurve3(Array.from({ length: 17 }, (_, i) => { const x = -0.62 + (i / 16) * 1.24; return onFront(x, 1.315 + 0.11 * (x / 0.62) ** 2, 0.004); }));
  add(torso, new THREE.TubeGeometry(mouth, 80, 0.019, 8), dark);
  for (const x of [-0.62, 0.62]) add(torso, ball(0.028), dark).position.copy(onFront(x, 1.425, 0.004));
  for (const x of [-0.11, 0.11]) add(torso, ball(0.028), dark).position.copy(onFront(x, 1.56, -0.004));
  const iris = new THREE.MeshStandardMaterial({ map: irisTexture(), roughness: 0.08, emissive: "#ffffff", emissiveIntensity: 0.2 });
  iris.emissiveMap = iris.map;
  const lids: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const eye = new THREE.Group(); eye.position.set(s * 0.43, 1.87, 0.32); eye.rotation.y = s * 0.24; torso.add(eye);
    add(eye, ball(0.28), iris);
    const hinge = new THREE.Group(); eye.add(hinge); lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.3, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    add(hinge, new THREE.TorusGeometry(0.296, 0.016, 8, 40), dark).rotation.x = Math.PI / 2;   // lash line on the lid's edge
  }
  // the throat sac, hidden until it croaks
  const throat = add(torso, ball(0.34), sac); throat.position.copy(onFront(0, 1.12, -0.27));

  // limbs: tapered cylinders between joints, with round joints
  const UP = new THREE.Vector3(0, 1, 0);
  const bone = (r0: number, r1: number, m: THREE.Material) => {
    const o = add(body, new THREE.CylinderGeometry(r1, r0, 1, 18, 1, true), m), a = add(body, ball(r0), m), b = add(body, ball(r1), m);
    return (p0: THREE.Vector3, p1: THREE.Vector3) => {
      const d = p1.clone().sub(p0), len = d.length();
      o.position.copy(p0).addScaledVector(d, 0.5); o.scale.set(1, len, 1); o.quaternion.setFromUnitVectors(UP, d.normalize());
      a.position.copy(p0); b.position.copy(p1);
    };
  };
  const digit = (r: number) => bone(r, r * 0.95, toeMat);
  const limbs = [-1, 1].map(() => ({
    thigh: bone(0.31, 0.19, limb), shin: bone(0.19, 0.11, limb), foot: bone(0.11, 0.095, limb), upper: bone(0.21, 0.135, limb), fore: bone(0.135, 0.1, limb),
    toes: Array.from({ length: 4 }, () => digit(0.072)), fingers: Array.from({ length: 4 }, () => digit(0.068)),
  }));

  const V = (v: V3, s: number) => new THREE.Vector3(v[0] * s, v[1], v[2]);
  type Key = { f: number; v: any; ease?: string };
  const span = (keys: Key[], f: number): [Key, Key, number] => {
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
  };
  const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };
  const joint = (pose: Pose, key: keyof Side, right: boolean) => V((right && pose.r?.[key]) || [right ? -pose[key][0] : pose[key][0], pose[key][1], pose[key][2]], 1);

  const update = (f: number) => {
    const pk: Key[] = p.pose ?? [{ f: 0, v: "sit" }];
    const [a, b, u] = span(pk, f), A = POSES[a.v] ?? SIT, B = POSES[b.v] ?? SIT;
    const J = (key: keyof Side, right: boolean) => joint(A, key, right).lerp(joint(B, key, right), u);
    const lean = A.lean + (B.lean - A.lean) * u;
    torso.rotation.set(THREE.MathUtils.degToRad(lean), THREE.MathUtils.degToRad(num(p.headYaw, f, 0) * 0.6), THREE.MathUtils.degToRad(num(p.headRoll, f, 0) * 0.6));
    // breathing and croaking
    let puff = 0;
    for (const c of (p.croaks ?? []) as number[]) if (f >= c && f < c + 16) puff += Math.sin(((f - c) / 16) * Math.PI) * (0.82 + 0.18 * Math.sin((f - c) * 1.6));
    throat.visible = puff > 0.04;
    const sacK = (p.sac as number) ?? 1;
    throat.scale.set(0.85 + puff * 0.6 * sacK, 0.45 + puff * 0.55 * sacK, 0.55 + puff * 0.55 * sacK);
    const breath = 1 + 0.012 * Math.sin(f * 0.22);
    torso.scale.set(breath, 1, breath);
    // eyes: heavy but open, with a blink every couple of seconds
    let lid = num(p.lids, f, 0.2);
    const blink = (f + 37) % 71;
    if (p.blink !== false && blink < 5) lid = Math.max(lid, 1 - Math.abs(blink - 2) / 3);
    lids.forEach((h) => { h.rotation.x = THREE.MathUtils.degToRad(-48 + lid * 140); });
    // limbs
    limbs.forEach((L, i) => {
      const right = i === 0, s = right ? -1 : 1;
      const hip = J("hip", right), knee = J("knee", right), ankle = J("ankle", right), toe = J("toe", right);
      const shoulder = new THREE.Vector3(s * 0.54, 1.1, 0.12).applyEuler(torso.rotation), elbow = J("elbow", right), hand = J("hand", right);
      L.thigh(hip, knee); L.shin(knee, ankle); L.foot(ankle, toe); L.upper(shoulder, elbow); L.fore(elbow, hand);
      const down = toe.clone().sub(ankle).normalize(), side = new THREE.Vector3(s, 0, 0);
      L.toes.forEach((t, k) => { const spread = (k - 1.5) * 0.17; t(toe.clone(), toe.clone().addScaledVector(down, 0.24).addScaledVector(side, spread * 1.3).add(new THREE.Vector3(0, 0, 0.16))); });
      const reach = hand.clone().sub(elbow).normalize();
      const pointing = !!(u > 0.5 ? B : A).r?.hand && right;
      L.fingers.forEach((t, k) => {
        const spread = (k - 1.5) * 0.13, out = pointing ? (k === 1 ? 0.46 : 0.1) : 0.25;
        const fwd = pointing ? reach.clone() : new THREE.Vector3(spread * 1.6 * s, -0.06, 1).normalize();
        t(hand.clone(), hand.clone().addScaledVector(fwd, out).add(new THREE.Vector3(pointing && k === 1 ? 0 : spread, 0, 0)));
      });
    });
    // place, turn and flip
    const keys: { f: number; pos: V3; ease?: string; arc?: number }[] = p.keys;
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const k0 = keys[Math.max(0, i - 1)], k1 = keys[Math.min(i, keys.length - 1)];
    const t = k0 === k1 ? 0 : ease(k1.ease ?? "linear", Math.min(1, Math.max(0, (f - k0.f) / (k1.f - k0.f))));
    root.position.fromArray(k0.pos).lerp(new THREE.Vector3(...k1.pos), t);
    root.position.y += (k1.arc ?? 0) * 4 * t * (1 - t);
    root.rotation.y = THREE.MathUtils.degToRad(num(p.yaw, f, 0));
    root.scale.setScalar((p.scale as number) ?? 1);
    spin.rotation.x = THREE.MathUtils.degToRad(num(p.flip, f, 0));
  };
  update(0);
  return { object: root, update };
};

/** `strawBurst`: pine needles thrown up from `pos` at frame `t0`, falling back and staying on the ground */
export const buildStrawBurst = (p: Record<string, any>, seed: number): Vfx => {
  const n = (p.count as number) ?? 220, t0 = (p.t0 as number) ?? 0, at = p.pos as V3, r = rng(seed + 5), G = 0.045;
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.035, 0.03, 0.75), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.9, emissive: "#3a2410" }), n);
  mesh.frustumCulled = false; mesh.castShadow = true;
  const who = Array.from({ length: n }, (_, i) => {
    const a = r() * Math.PI * 2, sp = 0.07 + r() * 0.24;
    mesh.setColorAt(i, new THREE.Color(["#c99a5a", "#a5723c", "#e0b878"][Math.floor(r() * 3)]));
    return { vx: Math.cos(a) * sp, vy: 0.2 + r() * 0.5, vz: Math.sin(a) * sp * 0.6, spin: (r() - 0.5) * 0.7, turn: r() * 6.28 };
  });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3(1, 1, 1);
  const update = (f: number) => {
    who.forEach((w, i) => {
      const t = f - t0;
      if (t < 0) { M.makeScale(0, 0, 0); mesh.setMatrixAt(i, M); return; }
      const land = (w.vy + Math.sqrt(w.vy * w.vy + 2 * G * Math.max(0, at[1]))) / G, u = Math.min(t, land);
      V.set(at[0] + w.vx * u, Math.max(0.08, at[1] + w.vy * u - (G / 2) * u * u), at[2] + w.vz * u);
      E.set(t < land ? w.turn + w.spin * t : 0, w.turn + w.spin * u, 0); Q.setFromEuler(E);
      mesh.setMatrixAt(i, M.compose(V, Q, S));
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: mesh, update };
};
