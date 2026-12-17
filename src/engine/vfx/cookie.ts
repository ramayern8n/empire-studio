// Objects of "cookie trade": the cookie, Josh's sneaker, the fishing rod, the chef hat, the five-storey cake, Nana's
// pink scooter, Barbara the hen, her golden egg, the mansion key, the golden gate, the fridge and the black car.
// All stateless. Common params: `pos`, `scale`, `rotY` (degrees), `at` / `hideAt`, and `handOf` + `hands` to hold it.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { capsule, ell, meshSdf, noise, smin, step01, type P3, type Sdf } from "../core/sdf";
import type { Vfx } from ".";

type P = Record<string, any>;
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (t: number) => { const x = clamp01(t); return x * x * (3 - 2 * x); };
const V = (a: readonly number[]) => new THREE.Vector3(a[0], a[1], a[2]);
const rad = THREE.MathUtils.degToRad;
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, glow = 0.08, roughness = 0.65, metalness = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const put = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; p.add(o); return o;
};
const box = (p: THREE.Object3D, m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.08) => put(p, new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) / 2.05)), m, x, y, z);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 28) => put(p, new THREE.CylinderGeometry(r0, r1, h, seg), m, x, y, z);
const ball = (p: THREE.Object3D, m: THREE.Material, r: number, x: number, y: number, z: number) => put(p, new THREE.SphereGeometry(r, 20, 14), m, x, y, z);
const rod = (p: THREE.Object3D, m: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, r0: number, r1 = r0) => {
  const d = b.clone().sub(a), o = put(p, new THREE.CylinderGeometry(r1, r0, d.length(), 10), m);
  o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return o;
};
const hands = (g: THREE.Object3D) => g.userData.hands as THREE.Vector3[] | undefined;
const between = (hs: THREE.Vector3[]) => hs.reduce((a, h) => a.add(h), new THREE.Vector3()).divideScalar(hs.length);
const shown = (f: number, p: P) => f >= (p.at ?? 0) && (p.hideAt === undefined || f < p.hideAt);

/** places an item: in the hands, else flying from `from` to `pos` (moveAt, moveDur, arc, spin), else at `pos` */
const place = (o: THREE.Object3D, root: THREE.Object3D, f: number, p: P, inHands: number[]) => {
  const hs = hands(root), t = p.moveAt === undefined ? (p.from ? 0 : 1) : clamp01((f - p.moveAt) / (p.moveDur ?? 20));
  o.rotation.set(rad(p.rotX ?? 0), rad(p.rotY ?? 0), rad(p.rotZ ?? 0));
  if (hs?.length && !(p.throwAt !== undefined && f >= p.throwAt)) o.position.copy(between(hs)).add(V(p.offset ?? inHands));
  else if (p.throwAt !== undefined) {
    const u = clamp01((f - p.throwAt) / (p.moveDur ?? 20));
    o.position.copy(V(p.from)).lerp(V(p.pos), u); o.position.y += Math.sin(u * Math.PI) * (p.arc ?? 2); o.rotation.z += u * (p.spin ?? 0) * Math.PI * 2;
  } else {
    o.position.copy(p.from ? V(p.from).lerp(V(p.pos ?? [0, 0, 0]), t) : V(p.pos ?? [0, 0, 0]));
    if (p.from) { o.position.y += Math.sin(t * Math.PI) * (p.arc ?? 0); o.rotation.z += t < 1 ? t * (p.spin ?? 0) * Math.PI * 2 : 0; }
  }
  const pop = p.popAt === undefined ? 1 : f < p.popAt ? 0 : ease("backOut", Math.min(1, (f - p.popAt) / 9));
  o.scale.setScalar(Math.max(0.001, (p.scale ?? 1) * pop));
  o.visible = shown(f, p) && pop > 0;
};
const item = (p: P, body: THREE.Group, inHands: number[], tick?: (f: number) => void): Vfx => {
  const g = new THREE.Group(), o = new THREE.Group(); g.add(o); o.add(body);
  return { object: g, update: (f) => { place(o, g, f, p, inHands); tick?.(f); } };
};

/** twinkling four-point stars around a point */
const sparkles = (parent: THREE.Object3D, radius: number, n: number, seed: number, color = "#fff2a8") => {
  const r = rng(seed), mat = std({ color, emissive: color, emissiveIntensity: 1.6 });
  const list = Array.from({ length: n }, () => {
    const g = new THREE.Group(); parent.add(g);
    for (const [w, h] of [[0.04, 0.34], [0.34, 0.04]]) put(g, new THREE.OctahedronGeometry(1), mat).scale.set(w, h, 0.04);
    const a = r() * Math.PI * 2; g.position.set(Math.cos(a) * radius * (0.6 + r() * 0.6), (r() - 0.4) * radius * 2, Math.sin(a) * radius * 0.6); return { g, ph: r() };
  });
  return (f: number) => { for (const s of list) { const t = (f * 0.035 + s.ph) % 1; s.g.scale.setScalar(Math.max(0.001, Math.sin(t * Math.PI))); s.g.rotation.z = t * 1.4; } };
};

// ------------------------------------------------------------------------------------------------ the cookie
const cookieMesh = (bitten: boolean, seed: number) => {
  const g = new THREE.Group(), r = rng(seed), R = 0.62;
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * Math.PI * 2; let k = R * (1 + Math.sin(a * 7) * 0.025 + (r() - 0.5) * 0.04);
    const gap = Math.abs(Math.atan2(Math.sin(a - 0.8), Math.cos(a - 0.8)));
    if (bitten && gap < 0.75) k = R * (0.55 + Math.abs(Math.sin(gap * 8)) * 0.14 + gap * 0.18);
    pts.push(new THREE.Vector2(Math.cos(a) * k, Math.sin(a) * k));
  }
  put(g, new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: 0.12, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.07, bevelSegments: 3 }), flat("#d89a4e", 0.16, 0.85), 0, 0, -0.06);
  const chip = flat("#4a2410", 0.1, 0.45);
  for (const [x, y] of [[-0.28, 0.2], [0.08, 0.3], [-0.05, -0.05], [-0.33, -0.2], [0.14, -0.3], [0.32, -0.05], [-0.14, 0.42], [0.36, 0.34]]) {
    if (bitten && x > 0.05 && y > 0.05) continue;
    for (const s of [1, -1]) { const c = ball(g, chip, 0.085, x, y, s * 0.13); c.scale.set(1, 0.85, 0.6); }
  }
  return g;
};
/** `biteAt`: a bite is missing from that frame */
export const buildCookie = (p: P, seed: number): Vfx => {
  const body = new THREE.Group(), whole = cookieMesh(false, seed), bitten = cookieMesh(true, seed); body.add(whole, bitten);
  return item(p, body, [0, 0, 0.45], (f) => { bitten.visible = p.biteAt !== undefined && f >= p.biteAt; whole.visible = !bitten.visible; });
};

// ------------------------------------------------------------------------------------------------ Josh's left sneaker
export const buildSneaker = (p: P): Vfx => {
  const body = new THREE.Group(), upper = flat("#1b1b1e", 0.12, 0.45), sole = flat("#8b8e94", 0.12, 0.6), lace = flat("#f4f4f0", 0.2, 0.7);
  box(body, sole, 0.92, 0.26, 1.7, 0, 0.13, 0.05, 0.12);
  box(body, upper, 0.86, 0.46, 1.5, 0, 0.46, -0.02, 0.22);
  box(body, upper, 0.82, 0.5, 0.78, 0, 0.74, -0.33, 0.2);
  box(body, sole, 0.88, 0.3, 0.42, 0, 0.36, 0.66, 0.15);
  put(body, new THREE.TorusGeometry(0.28, 0.09, 8, 24), upper, 0, 0.98, -0.36).rotation.x = Math.PI / 2;
  put(body, new THREE.CircleGeometry(0.27, 24), flat("#3a3a40", 0.05), 0, 0.985, -0.36).rotation.x = -Math.PI / 2;
  for (let i = 0; i < 4; i++) box(body, lace, 0.52, 0.06, 0.09, 0, 0.74 - i * 0.045, 0.05 + i * 0.17, 0.03);
  for (const s of [-1, 1]) box(body, lace, 0.03, 0.14, 0.9, s * 0.44, 0.44, 0, 0.01).rotation.x = -0.14;
  body.position.y = -0.4; // held by the middle
  return item(p, body, [0, 0.1, 0.55]);
};

// ------------------------------------------------------------------------------------------------ the fishing rod
/** held in the hands (or lying at `pos`). `line`: where the hook is; with `lineTo`, `pullAt`, `pullDur` it travels */
export const buildFishingRod = (p: P): Vfx => {
  const g = new THREE.Group(), wood = flat("#a8672e", 0.14, 0.5), red = flat("#d8362e", 0.15, 0.4), steel = flat("#c9ced8", 0.15, 0.3, 0.6);
  const pole = new THREE.Group(), line = new THREE.Group(); g.add(pole, line);
  const string = std({ color: "#f4f6fa", emissive: "#aab0c0", emissiveIntensity: 0.6 });
  const tipDir = V(p.tip ?? [1.6, 3.2, -0.6]), aim = new THREE.Vector3(), q = new THREE.Quaternion();
  rod(pole, wood, new THREE.Vector3(), tipDir, 0.11, 0.04);
  rod(pole, red, tipDir.clone().multiplyScalar(-0.16), tipDir.clone().multiplyScalar(0.12), 0.15);
  cyl(pole, steel, 0.22, 0.22, 0.14, 0.14, 0.2, 0.1, 20).rotation.x = Math.PI / 2;
  const thread = put(line, new THREE.CylinderGeometry(0.02, 0.02, 1, 6), string);
  const hook = new THREE.Group(); line.add(hook);
  put(hook, new THREE.TorusGeometry(0.14, 0.035, 8, 20, Math.PI * 1.4), steel, 0, -0.14, 0).rotation.z = Math.PI * 0.8;
  ball(hook, red, 0.13, 0, 0.12, 0);
  return { object: g, update: (f) => {
    g.visible = shown(f, p);
    const hs = hands(g), at = hs?.length ? between(hs).add(V(p.offset ?? [0, 0, 0.25])) : V(p.pos ?? [0, 3, 0]);
    pole.position.copy(at);
    aim.copy(tipDir);
    if (p.tipFrom) aim.copy(V(p.tipFrom)).lerp(tipDir, ease("backOut", clamp01((f - (p.swingAt ?? 0)) / 9))).setLength(tipDir.length());
    pole.quaternion.copy(q.setFromUnitVectors(tipDir.clone().normalize(), aim.clone().normalize()));
    line.visible = !!p.line; if (!p.line) return;
    const t = p.pullAt === undefined ? 0 : smooth((f - p.pullAt) / (p.pullDur ?? 24));
    const end = V(p.line).lerp(V(p.lineTo ?? p.line), t), tip = at.clone().add(aim), d = end.clone().sub(tip);
    hook.position.copy(end); thread.position.copy(tip).addScaledVector(d, 0.5); thread.scale.y = d.length(); thread.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  } };
};

// ------------------------------------------------------------------------------------------------ the chef hat
export const buildChefHat = (p: P): Vfx => {
  const body = new THREE.Group(), white = flat("#fbfaf6", 0.2, 0.7);
  cyl(body, white, 0.82, 0.78, 0.6, 0, 0.3, 0);
  cyl(body, flat("#e6e2d8", 0.12, 0.7), 0.84, 0.84, 0.14, 0, 0.08, 0);
  for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2; ball(body, white, 0.55, Math.cos(a) * 0.5, 0.95, Math.sin(a) * 0.5); }
  ball(body, white, 0.7, 0, 1.15, 0);
  return item(p, body, [0, 0.1, 0.5]);
};

// ------------------------------------------------------------------------------------------------ the five-storey cake
export const buildGiantCake = (p: P, seed: number): Vfx => {
  const body = new THREE.Group(), r = rng(seed), stand = flat("#f2c23c", 0.2, 0.3, 0.55);
  cyl(body, stand, 1.9, 1.9, 0.14, 0, 0.07, 0, 40);
  const sponge = ["#f6a6c0", "#fff0c8", "#a8dcc8", "#f6a6c0", "#fff0c8"], icing = flat("#fffdf6", 0.2, 0.45), berry = flat("#d8302a", 0.2, 0.35), sprinkle = ["#ff6a3a", "#4ab0e0", "#ffd23c", "#7ac84a"].map((c) => flat(c, 0.3));
  let y = 0.14;
  for (let i = 0; i < 5; i++) {
    const R = 1.7 - i * 0.29, h = 0.72 - i * 0.04;
    cyl(body, flat(sponge[i], 0.15, 0.7), R, R, h, 0, y + h / 2, 0, 40);
    cyl(body, icing, R + 0.04, R + 0.04, 0.14, 0, y + h, 0, 40);
    for (let j = 0; j < 18 - i * 2; j++) { const a = (j / (18 - i * 2)) * Math.PI * 2; ball(body, icing, 0.14, Math.cos(a) * R, y + h - 0.08 - (j % 3) * 0.06, Math.sin(a) * R).scale.y = 1.5; }
    for (let j = 0; j < 30 - i * 4; j++) { const a = r() * Math.PI * 2; box(body, sprinkle[j % 4], 0.11, 0.045, 0.045, Math.cos(a) * (R + 0.02), y + r() * h * 0.6 + 0.08, Math.sin(a) * (R + 0.02), 0.02).rotation.set(0, -a, r() * 3); }
    y += h + 0.07;
  }
  for (let j = 0; j < 5; j++) { const a = (j / 5) * Math.PI * 2; ball(body, berry, 0.15, Math.cos(a) * 0.34, y + 0.12, Math.sin(a) * 0.34); }
  cyl(body, flat("#4ab0e0", 0.3), 0.06, 0.06, 0.55, 0, y + 0.3, 0, 10);
  const flame = ball(body, std({ color: "#ffd23c", emissive: "#ff9a20", emissiveIntensity: 2 }), 0.11, 0, y + 0.68, 0);
  return item(p, body, [0, -0.55, 1.5], (f) => flame.scale.set(1, 1.6 + Math.sin(f * 0.7) * 0.25, 1));
};

// ------------------------------------------------------------------------------------------------ Nana's pink scooter
/** faces +x. Anchor `scooter`: the deck a rider stands on. `from` -> `pos` while `moveAt`..; `jumpAt`: a hop (arc) */
export const buildScooter = (p: P): Vfx => {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const pink = flat("#ff6fa8", 0.2, 0.3, 0.2), dark = flat("#26262c", 0.05, 0.6), chrome = flat("#e4e8f0", 0.2, 0.2, 0.6), basket = flat("#c99a58", 0.12, 0.8);
  box(body, pink, 3.6, 0.3, 1.5, 0, 0.85, 0, 0.14); box(body, dark, 2.9, 0.08, 1.25, -0.1, 1.02, 0, 0.03);
  const wheels = [1.95, -1.85].map((x) => {
    const w = new THREE.Group(); w.position.set(x, 0.62, 0); body.add(w);
    put(w, new THREE.TorusGeometry(0.46, 0.17, 12, 32), dark); cyl(w, chrome, 0.26, 0.26, 0.3, 0, 0, 0).rotation.x = Math.PI / 2;
    for (let i = 0; i < 3; i++) box(w, pink, 0.7, 0.1, 0.34, 0, 0, 0, 0.03).rotation.z = (i * Math.PI) / 3;
    put(body, new THREE.TorusGeometry(0.72, 0.1, 8, 28, Math.PI), pink, x, 0.62, 0).scale.z = 4.5;
    return w;
  });
  rod(body, pink, new THREE.Vector3(1.55, 0.9, 0), new THREE.Vector3(2.05, 3.55, 0), 0.19, 0.15);
  rod(body, chrome, new THREE.Vector3(2.05, 3.55, -1.35), new THREE.Vector3(2.05, 3.55, 1.35), 0.09);
  for (const s of [-1, 1]) rod(body, dark, new THREE.Vector3(2.05, 3.55, s * 0.95), new THREE.Vector3(2.05, 3.55, s * 1.55), 0.15);
  ball(body, std({ color: "#fff6d0", emissive: "#ffe28a", emissiveIntensity: 1.1 }), 0.22, 2.32, 2.9, 0);
  box(body, basket, 0.85, 0.7, 1.15, 2.6, 2.15, 0, 0.14); for (let i = 0; i < 4; i++) box(body, flat("#a87a40", 0.1, 0.8), 0.89, 0.05, 1.19, 2.6, 1.9 + i * 0.17, 0, 0.01);
  for (let i = 0; i < 6; i++) ball(body, flat(["#ffd23c", "#ffffff", "#c84ad8"][i % 3], 0.3), 0.16, 2.4 + (i % 3) * 0.2, 2.6 + (i % 2) * 0.12, -0.35 + i * 0.14);
  rod(body, chrome, new THREE.Vector3(-1.9, 0.9, 0.55), new THREE.Vector3(-2.2, 4.4, 0.55), 0.09);
  const flag = put(body, new THREE.PlaneGeometry(1.3, 0.8, 10, 2), std({ color: "#ffd23c", side: THREE.DoubleSide, emissive: "#6a5000" }), -2.85, 4, 0.55);
  const rest = Float32Array.from(flag.geometry.getAttribute("position").array);
  const deck = new THREE.Object3D(); deck.position.set(p.deck ?? 0.72, 1.06, 0); body.add(deck);
  return { object: g, anchors: { scooter: deck }, update: (f) => {
    g.visible = shown(f, p);
    const t = p.moveAt === undefined ? 0 : clamp01((f - p.moveAt) / (p.moveDur ?? 60));
    const k = p.easing ? ease(p.easing, t) : t, a = V(p.from ?? p.pos ?? [0, 0, 0]), b = V(p.pos ?? [0, 0, 0]);
    g.position.copy(a).lerp(b, p.from ? k : 1); g.rotation.y = rad(p.rotY ?? 0); g.scale.setScalar(p.scale ?? 1);
    const jump = p.jumpAt === undefined ? 0 : clamp01((f - p.jumpAt) / (p.jumpDur ?? 26));
    const moving = p.moveAt !== undefined && t > 0 && t < 1;
    body.position.y = Math.sin(jump * Math.PI) * (p.jumpHeight ?? 4) + (moving ? Math.abs(Math.sin(f * 0.9)) * 0.07 : 0);
    body.rotation.z = jump > 0 && jump < 1 ? Math.cos(jump * Math.PI) * 0.22 : 0;
    const dist = a.distanceTo(b) * (p.from ? k : 0);
    wheels.forEach((w) => (w.rotation.z = -dist / 2.6)); // the true speed strobes and looks like it rolls backwards
    const pos = flag.geometry.getAttribute("position");
    for (let i = 0; i < pos.count; i++) pos.setZ(i, Math.sin(rest[i * 3] * 4 + f * 0.6) * 0.16 * (0.65 - rest[i * 3]));
    pos.needsUpdate = true; flag.geometry.computeVertexNormals();
  } };
};

// ------------------------------------------------------------------------------------------------ Barbara the hen
const C = (h: string) => new THREE.Color(h);
const henBody: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.98, -0.12], [0.72, 0.64, 0.86]);
  d = smin(d, ell(x, y, z, [0, 0.98, 0.34], [0.6, 0.6, 0.54]), 0.22);
  d = smin(d, capsule(x, y, z, [0, 1.12, -0.7], [0, 1.9, -1.2], 0.36, 0.07), 0.24);
  d = smin(d, capsule(ax, y, z, [0.1, 1.05, -0.7], [0.36, 1.68, -1.14], 0.25, 0.06), 0.14);
  d = smin(d, ell(ax, y, z, [0.66, 1.06, -0.14], [0.17, 0.38, 0.6]), 0.07);
  return d;
};
const henHead: Sdf = (x, y, z) => smin(capsule(x, y, z, [0, 1.3, 0.38], [0, 1.98, 0.6], 0.4, 0.31), ell(x, y, z, [0, 2.1, 0.66], [0.43, 0.41, 0.42]), 0.16);
const feathers = (x: number, y: number, z: number, out: THREE.Color) => {
  out.copy(C("#fbf7ea")).lerp(C("#eadfc6"), step01(0.5, 0.75, noise(x * 6, y * 9, z * 6)));
  out.lerp(C("#d8c49a"), step01(0.55, 0.68, Math.abs(x)) * (y < 1.4 ? 0.75 : 0));
  return out.lerp(C("#c9a86a"), step01(-0.85, -1.2, z) * 0.8);
};
/** faces +z. `layAt`: she squats, strains and stands up. `tilt`: head to one side, staring. `pos`/`from`, hands */
export const buildHen = (p: P): Vfx => {
  const body = new THREE.Group(), torso = new THREE.Group(), neck = new THREE.Group();
  const skin = std({ vertexColors: true, roughness: 0.82, emissive: "#38322a", emissiveIntensity: 0.35 });
  put(torso, meshSdf(henBody, feathers, [-1.2, 0.2, -1.5], [1.2, 2.2, 1.05], 0.045), skin);
  const PIVOT: P3 = [0, 1.4, 0.45], head = new THREE.Group(); head.position.set(-PIVOT[0], -PIVOT[1], -PIVOT[2]); neck.position.set(...PIVOT); neck.add(head);
  put(head, meshSdf(henHead, feathers, [-0.7, 1.0, -0.1], [0.7, 2.7, 1.25], 0.04), skin);
  const red = flat("#e2342c", 0.2, 0.5), orange = flat("#f4a12a", 0.22, 0.45);
  for (const [z, y, r] of [[0.86, 2.5, 0.13], [0.68, 2.6, 0.17], [0.46, 2.52, 0.14]]) ball(head, red, r, 0, y, z).scale.x = 0.55;
  const beak = put(head, new THREE.ConeGeometry(0.17, 0.4, 18), orange, 0, 2.02, 1.2); beak.rotation.x = Math.PI / 2; beak.scale.z = 0.75;
  ball(head, red, 0.12, 0, 1.76, 1.04).scale.set(0.75, 1.45, 0.7);
  const eyes: THREE.Object3D[] = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.24, 2.17, 0.96); e.rotation.y = s * 0.34; head.add(e); eyes.push(e);
    ball(e, flat("#ffffff", 0.35, 0.2), 0.15, 0, 0, 0); ball(e, flat("#141210", 0, 0.1), 0.095, 0, 0, 0.085); ball(e, flat("#ffffff", 1, 0.1), 0.028, -0.035, 0.04, 0.17);
  }
  const lids = eyes.map((e) => { const l = put(e, new THREE.SphereGeometry(0.162, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), flat("#e8ddc4", 0.15, 0.8)); return l; });
  const legs = new THREE.Group(); body.add(legs);
  for (const s of [-1, 1]) {
    rod(legs, orange, new THREE.Vector3(s * 0.26, 0.55, 0), new THREE.Vector3(s * 0.28, 0.06, 0.06), 0.075);
    for (const a of [-0.45, 0, 0.45]) rod(legs, orange, new THREE.Vector3(s * 0.28, 0.06, 0.06), new THREE.Vector3(s * 0.28 + Math.sin(a) * 0.34, 0.04, 0.06 + Math.cos(a) * 0.34), 0.055, 0.03);
  }
  body.add(torso); torso.add(neck);
  return item(p, body, [0, -0.6, 0.55], (f) => {
    const t = p.layAt === undefined ? -1 : f - p.layAt, lay = t < -18 || t > 14 || p.layAt === undefined ? 0 : t < 0 ? smooth((t + 18) / 12) : 1 - smooth(t / 14);
    torso.position.y = -0.3 * lay + (lay > 0.9 ? Math.sin(f * 2.6) * 0.025 : 0); torso.scale.set(1 + 0.08 * lay, 1 - 0.07 * lay, 1 + 0.05 * lay);
    const stare = p.stareAt !== undefined && f >= p.stareAt ? smooth((f - p.stareAt) / 7) : p.tilt ? 1 : 0;
    const beat = Math.floor(f / 21), jerk = smooth((f % 21) / 4);
    const yaw = (k: number) => Math.sin(k * 2.7) * 0.4;
    neck.rotation.set(Math.max(0, Math.sin(f * 0.19)) * 0.1 * (1 - stare) - 0.18 * lay, (yaw(beat - 1) + (yaw(beat) - yaw(beat - 1)) * jerk) * (1 - stare), 0.32 * stare);
    const blink = (f % 67) < 4 || lay > 0.6;
    lids.forEach((l) => { l.rotation.x = blink ? Math.PI / 2 : -0.35; });
  });
};

// ------------------------------------------------------------------------------------------------ the golden egg
export const buildGoldenEgg = (p: P, seed: number): Vfx => {
  const body = new THREE.Group(), geo = new THREE.SphereGeometry(0.46, 36, 28), a = geo.getAttribute("position");
  for (let i = 0; i < a.count; i++) { const y = a.getY(i), k = 1 - Math.max(0, y) * 0.34; a.setXYZ(i, a.getX(i) * k, y * 1.34, a.getZ(i) * k); }
  geo.computeVertexNormals();
  put(body, geo, std({ color: "#ffd23c", roughness: 0.16, metalness: 0.55, emissive: "#8a5c00", emissiveIntensity: 0.75 }));
  ball(body, flat("#fff8d0", 1.4), 0.07, -0.16, 0.22, 0.38).scale.set(1, 2, 0.4);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color: "#ffcc30", transparent: true, opacity: 0.45, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.scale.setScalar(2.4); body.add(halo);
  const tw = sparkles(body, 0.9, 9, seed);
  return item({ ...p, scale: (p.scale ?? 1) * 1.25 }, body, [0, -0.05, 0.45], (f) => { tw(f); halo.scale.setScalar(2.3 + Math.sin(f * 0.18) * 0.3); });
};

// ------------------------------------------------------------------------------------------------ the mansion key
export const buildBigKey = (p: P, seed: number): Vfx => {
  const body = new THREE.Group(), gold = std({ color: "#ffd23c", roughness: 0.2, metalness: 0.6, emissive: "#7a5200", emissiveIntensity: 0.7 });
  put(body, new THREE.TorusGeometry(0.34, 0.1, 12, 32), gold, -0.62, 0, 0);
  put(body, new THREE.TorusGeometry(0.13, 0.05, 8, 24), gold, -0.62, 0, 0);
  cyl(body, gold, 0.09, 0.09, 1.3, 0.28, 0, 0, 14).rotation.z = Math.PI / 2;
  for (const [x, h] of [[0.72, 0.34], [0.9, 0.24]]) box(body, gold, 0.11, h, 0.14, x, -h / 2, 0, 0.03);
  const house = flat("#ff6a6a", 0.3);
  box(body, house, 0.36, 0.3, 0.1, -0.62, -0.6, 0, 0.04); put(body, new THREE.ConeGeometry(0.28, 0.24, 4), house, -0.62, -0.34, 0).rotation.y = Math.PI / 4;
  const tw = sparkles(body, 0.9, 6, seed);
  return item(p, body, [0, 0.05, 0.45], tw);
};

// ------------------------------------------------------------------------------------------------ the golden gate
/** two leaves in the plane z = 0 of the effect, between stone pillars. `open` 0..1 at rest, `closeAt`, `shakeAt`
 *  (with `shakeDur`) rattles the right leaf */
export const buildGate = (p: P): Vfx => {
  const g = new THREE.Group(), gold = flat("#f2c23c", 0.22, 0.28, 0.55), stone = flat("#f2e6c8", 0.1, 0.85), cap = flat("#fffaf0", 0.12, 0.6);
  const W = p.width ?? 5.2, H = p.height ?? 8;
  for (const s of [-1, 1]) {
    box(g, stone, 1.5, H + 0.6, 1.5, s * (W + 0.75), (H + 0.6) / 2, 0, 0.1); box(g, cap, 1.8, 0.35, 1.8, s * (W + 0.75), H + 0.75, 0, 0.1); ball(g, gold, 0.55, s * (W + 0.75), H + 1.45, 0);
    box(g, stone, 12, 2.6, 0.7, s * (W + 7.4), 1.3, 0, 0.1); for (let x = W + 2; x < W + 13.4; x += 0.85) rod(g, gold, new THREE.Vector3(s * x, 2.6, 0), new THREE.Vector3(s * x, H - 1.6, 0), 0.08);
    rod(g, gold, new THREE.Vector3(s * (W + 1.6), H - 2, 0), new THREE.Vector3(s * (W + 13.4), H - 2, 0), 0.11);
  }
  const leaves = [-1, 1].map((s) => {
    const leaf = new THREE.Group(); leaf.position.x = s * W; g.add(leaf);
    const n = 6, step = W / n;
    for (let i = 0; i < n; i++) { const x = -s * (i + 0.5) * step, top = H - 1.3 + Math.sin(((i + 0.5) / n) * Math.PI * 0.5) * 1.3; rod(leaf, gold, new THREE.Vector3(x, 0.2, 0), new THREE.Vector3(x, top, 0), 0.07); put(leaf, new THREE.ConeGeometry(0.17, 0.45, 10), gold, x, top + 0.2, 0); }
    for (const y of [0.55, H * 0.46, H - 1.7]) rod(leaf, gold, new THREE.Vector3(0, y, 0), new THREE.Vector3(-s * W, y, 0), 0.12);
    put(leaf, new THREE.TorusGeometry(0.75, 0.11, 10, 40), gold, -s * (W - 0.8), H - 1.9, 0);
    ball(leaf, gold, 0.22, -s * (W - 0.35), H * 0.46 - 0.4, 0.22);
    return leaf;
  });
  return { object: g, update: (f) => {
    g.visible = shown(f, p); g.position.copy(V(p.pos ?? [0, 0, 0])); g.rotation.y = rad(p.rotY ?? 0); g.scale.setScalar(p.scale ?? 1);
    const open = p.closeAt === undefined ? (p.open ?? 0) : (p.open ?? 0.7) * (1 - ease("backOut", clamp01((f - p.closeAt) / (p.closeDur ?? 14))));
    const t = p.shakeAt === undefined ? -1 : f - p.shakeAt, shake = t >= 0 && t < (p.shakeDur ?? 60) ? Math.sin(f * 2.2) * 0.035 : 0;
    leaves[0].rotation.y = open * 1.5; leaves[1].rotation.y = -open * 1.5 + shake;
  } };
};

// ------------------------------------------------------------------------------------------------ the fridge
/** a tall double fridge facing +z; `openAt`: both doors swing open on an empty inside with one dead fly of crumbs */
export const buildFridge = (p: P): Vfx => {
  const g = new THREE.Group(), white = flat("#e8ecf2", 0.1, 0.25, 0.35), inside = flat("#f4fbff", 0.35, 0.5), chrome = flat("#c9ced8", 0.2, 0.2, 0.6), shelf = std({ color: "#5aaee8", roughness: 0.1, transparent: true, opacity: 0.9, emissive: "#2a6a9a", emissiveIntensity: 0.5 });
  const W = 6, H = 9.4, D = 2.2;
  box(g, white, W, H, 0.2, 0, H / 2, -D / 2); for (const s of [-1, 1]) box(g, white, 0.25, H, D, s * (W / 2 - 0.12), H / 2, 0); for (const y of [0.2, H - 0.15]) box(g, white, W, 0.35, D, 0, y, 0);
  put(g, new THREE.PlaneGeometry(W - 0.5, H - 0.6), inside, 0, H / 2, -D / 2 + 0.11);
  for (const y of [1.6, 3.5, 5.4, 7.3]) box(g, shelf, W - 0.5, 0.1, D - 0.35, 0, y, -0.05, 0.02);
  for (const y of [1.6, 3.5, 5.4, 7.3]) { rod(g, chrome, new THREE.Vector3(-W / 2 + 0.3, y + 0.08, D / 2 - 0.3), new THREE.Vector3(W / 2 - 0.3, y + 0.08, D / 2 - 0.3), 0.06); for (let x = -2.5; x <= 2.5; x += 0.5) rod(g, chrome, new THREE.Vector3(x, y + 0.08, -D / 2 + 0.2), new THREE.Vector3(x, y + 0.08, D / 2 - 0.3), 0.025); }
  // one lonely olive on a plate, a sad empty jar, crumbs and a cobweb
  cyl(g, flat("#ffffff", 0.3), 0.75, 0.55, 0.12, -0.7, 3.66, 0.35); ball(g, flat("#6a8a2a", 0.3, 0.2), 0.22, -0.7, 3.93, 0.35).scale.x = 1.25; ball(g, flat("#d8302a", 0.3), 0.08, -0.45, 3.93, 0.42);
  cyl(g, std({ color: "#d8f4ff", transparent: true, opacity: 0.55, roughness: 0.05, emissive: "#6aa0c0" }), 0.5, 0.5, 1.1, 1.4, 6.06, 0.2); cyl(g, flat("#d8302a", 0.2), 0.52, 0.52, 0.18, 1.4, 6.7, 0.2);
  for (const [x, y] of [[0.9, 1.7], [1.1, 1.7], [1.3, 1.72]]) ball(g, flat("#c8914a", 0.1), 0.09, x, y + 0.04, 0.5);
  const web = flat("#8aa0b4", 0.3);
  for (const a of [0.1, 0.55, 1.0, 1.45]) rod(g, web, new THREE.Vector3(-2.7, 8.9, 0.2), new THREE.Vector3(-2.7 + Math.cos(a) * 1.7, 8.9 - Math.sin(a) * 1.7, 0.2), 0.018);
  for (const rr of [0.55, 1, 1.45]) put(g, new THREE.TorusGeometry(rr, 0.014, 4, 16, 1.4), web, -2.7, 8.9, 0.2).rotation.z = -1.45;
  const doors = [-1, 1].map((s) => {
    const d = new THREE.Group(); d.position.set(s * (W / 2), H / 2, D / 2); g.add(d);
    box(d, white, W / 2 - 0.03, H, 0.3, -s * (W / 4), 0, 0.02, 0.12);
    box(d, chrome, 0.18, 3.4, 0.22, -s * (W / 2 - 0.35), 0.3, 0.32, 0.08);
    return d;
  });
  return { object: g, update: (f) => {
    g.visible = shown(f, p); g.position.copy(V(p.pos ?? [0, 0, -5])); g.scale.setScalar(p.scale ?? 1); g.rotation.y = rad(p.rotY ?? 0);
    const t = p.openAt === undefined ? 0 : ease("backOut", clamp01((f - p.openAt) / 14));
    doors[0].rotation.y = -t * 1.9; doors[1].rotation.y = t * 1.9;
  } };
};

// ------------------------------------------------------------------------------------------------ the black car
/** a long black car facing +x; `from` -> `pos` while `moveAt`.. */
export const buildBlackCar = (p: P): Vfx => {
  const g = new THREE.Group(), paint = flat("#17181e", 0.1, 0.18, 0.5), glass = flat("#2a3a52", 0.15, 0.08, 0.5), chrome = flat("#e4e8f0", 0.2, 0.2, 0.7), tyre = flat("#141418", 0.02, 0.7);
  box(g, paint, 9.6, 1.5, 3.6, 0, 1.55, 0, 0.45); box(g, paint, 5.4, 1.35, 3.35, -0.7, 2.85, 0, 0.5);
  for (const s of [-1, 1]) for (const x of [-2.6, -0.85, 0.9]) box(g, glass, 1.55, 0.85, 0.08, x, 2.95, s * 1.67, 0.03);
  box(g, glass, 0.1, 0.95, 2.9, 2.0, 2.9, 0, 0.03).rotation.z = 0.18;
  box(g, chrome, 9.7, 0.14, 3.66, 0, 1.3, 0, 0.05);
  for (const s of [-1, 1]) ball(g, std({ color: "#fff6d0", emissive: "#ffe28a", emissiveIntensity: 1.2 }), 0.28, 4.78, 1.7, s * 1.2);
  const wheels = [-3, 3].flatMap((x) => [-1, 1].map((s) => { const w = new THREE.Group(); w.position.set(x, 0.85, s * 1.7); g.add(w); put(w, new THREE.TorusGeometry(0.6, 0.25, 12, 30), tyre); cyl(w, chrome, 0.4, 0.4, 0.3, 0, 0, 0).rotation.x = Math.PI / 2; box(w, tyre, 0.6, 0.09, 0.34, 0, 0, 0, 0.02); return w; }));
  return { object: g, update: (f) => {
    g.visible = shown(f, p);
    const t = p.moveAt === undefined ? 1 : ease("easeOutSine", clamp01((f - p.moveAt) / (p.moveDur ?? 40))), a = V(p.from ?? p.pos ?? [0, 0, 0]), b = V(p.pos ?? [0, 0, 0]);
    g.position.copy(a).lerp(b, t); g.rotation.y = rad(p.rotY ?? 0); g.scale.setScalar(p.scale ?? 1);
    wheels.forEach((w) => (w.rotation.z = -a.distanceTo(b) * t / 0.85));
  } };
};

// ------------------------------------------------------------------------------------------------ Kyle's trades
/** a folded jacket, the second thing Kyle gets in his montage */
export const buildJacket = (p: P): Vfx => {
  const body = new THREE.Group(), cloth = flat("#e08a2a", 0.15, 0.85), dark = flat("#8a4a10", 0.1, 0.85);
  box(body, cloth, 1.7, 0.42, 1.3, 0, 0, 0, 0.18); box(body, cloth, 1.55, 0.3, 1.15, 0, 0.3, 0, 0.14);
  box(body, dark, 0.08, 0.32, 1.17, 0, 0.32, 0, 0.02); box(body, dark, 0.7, 0.14, 0.35, 0, 0.47, -0.4, 0.06);
  return item(p, body, [0, 0.1, 0.65]);
};
/** a big silly fish */
export const buildBigFish = (p: P): Vfx => {
  const body = new THREE.Group(), blue = flat("#4aa0d0", 0.2, 0.35, 0.2), pale = flat("#d8eef8", 0.2, 0.4);
  ball(body, blue, 0.55, 0, 0, 0).scale.set(1.8, 0.95, 0.65); ball(body, pale, 0.5, 0.1, -0.14, 0.02).scale.set(1.6, 0.75, 0.68);
  const tail = put(body, new THREE.ConeGeometry(0.55, 0.75, 4), blue, -1.25, 0, 0); tail.rotation.z = -Math.PI / 2; tail.scale.z = 0.3;
  put(body, new THREE.ConeGeometry(0.28, 0.5, 4), blue, -0.1, 0.62, 0).scale.z = 0.3;
  for (const s of [-1, 1]) { ball(body, flat("#ffffff", 0.3), 0.17, 0.62, 0.14, s * 0.3); ball(body, flat("#141210", 0), 0.09, 0.66, 0.14, s * 0.42); }
  put(body, new THREE.TorusGeometry(0.13, 0.05, 8, 20), flat("#e86a5a", 0.2), 0.98, -0.1, 0).rotation.y = Math.PI / 2;
  return item(p, body, [0, 0.15, 0.6], (f) => { tail.rotation.y = Math.sin(f * 0.9) * 0.45; });
};
