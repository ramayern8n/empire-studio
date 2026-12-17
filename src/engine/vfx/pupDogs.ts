// `pupDog`: the two hero dogs of funny-dog-candles ("corgi" and "red", a lean red-brown dog with tall ears). Smooth
// body and head meshes, jointed legs, posable head, ears, eyelids, brows, jaw and tail. Stands on y = 0, faces +z.
// Params: kind, scale, keys [{f,pos,ease}], yaw / headYaw / headPitch / headRoll / aim / wag [{f,v}], faces [{f,v}],
// look [{f,v:[right,down]}] in degrees. `aim` 0..1 lifts the rear (and wiggles): a dog taking aim.
import * as THREE from "three";
import { ease } from "../core/ease";
import { capsule, ell, meshSdf, noise, onFront, smin, step01, type ColorAt, type P3, type Sdf } from "../core/sdf";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type Leg = { joints: P3[]; radii: number[] };
type Breed = {
  body: Sdf; bodyColor: ColorAt; bodyBox: [P3, P3];
  head: Sdf; headColor: ColorAt; headBox: [P3, P3];
  headAt: P3; pivot: P3;                                // neck joint, and the point the rear lifts around
  eye: { x: number; y: number; r: number }; iris: string; lid: string; brow: string;
  nose: { y: number; r: P3 }; mouth: { y: number; w: number };
  ear: { x: number; y: number; z: number; h: number; w: number; tilt: number; back: string; inner: string };
  front: Leg; rear: Leg; legColor: (t: number, rear: boolean) => string; paw: string;
  tail: "nub" | "curl"; neck: { a: P3; b: P3; r: number }; collar: string; tags: string[];
};

const C = (h: string) => new THREE.Color(h);
/** short fur: a little light and dark grain over any base */
const fur = (out: THREE.Color, x: number, y: number, z: number) => out.multiplyScalar(0.9 + noise(x * 11, y * 5, z * 11) * 0.2 + noise(x * 34, y * 16, z * 34) * 0.1 - 0.05);

// ------------------------------------------------------------------ corgi
const corgiBody: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 1.55, 0.5], [0.76, 0.78, 0.74]);                 // chest
  d = smin(d, ell(x, y, z, [0, 1.6, -0.1], [0.72, 0.7, 0.96]), 0.3);        // long middle
  d = smin(d, ell(x, y, z, [0, 1.74, -0.6], [0.8, 0.74, 0.66]), 0.28);      // rump
  d = smin(d, ell(ax, y, z, [0.37, 1.56, -0.98], [0.47, 0.6, 0.46]), 0.1);  // two round cheeks
  d = smin(d, capsule(x, y, z, [0, 1.75, 0.68], [0, 2.4, 0.92], 0.55, 0.47), 0.22);
  return d;
};
const CORGI_ORANGE = "#d27a2a", CORGI_DARK = "#a85a1e", CORGI_WHITE = "#fbf2e2";
const corgiBodyColor: ColorAt = (x, y, z, out) => {
  out.copy(C(CORGI_ORANGE)).lerp(C(CORGI_DARK), step01(1.95, 2.45, y) * step01(0.3, 0.6, noise(x * 3, y * 3, z * 3)));
  const wob = (noise(x * 9, y * 9, z * 9) - 0.5) * 0.14;
  const chest = step01(0.55, 0.85, z + wob) * (1 - step01(0.5, 0.68, Math.abs(x) + wob)) * (1 - step01(2.15, 2.4, y));
  const belly = 1 - step01(1.05, 1.32, y + wob);
  // the fluffy white rear: two soft lobes under the tail
  const butt = (1 - step01(-0.9, -0.62, z)) * (1 - step01(0.36, 0.52, Math.hypot(Math.abs(x) - 0.26, (y - 1.46) * 0.95) + wob));
  out.lerp(C(CORGI_WHITE), Math.max(chest, belly, butt));
  const crease = (1 - step01(0.012, 0.05, Math.abs(x))) * (1 - step01(-1.15, -0.95, z)) * step01(1.1, 1.3, y) * (1 - step01(1.85, 2.05, y));
  return fur(out.lerp(C("#8a5a34"), crease * 0.55), x, y, z);
};
const corgiHead: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.6, 0.08], [0.74, 0.63, 0.66]);                 // skull
  d = smin(d, ell(ax, y, z, [0.37, 0.38, 0.24], [0.42, 0.33, 0.4]), 0.22);  // cheeks
  d = smin(d, ell(x, y, z, [0, 0.36, 0.68], [0.33, 0.26, 0.46]), 0.2);      // muzzle
  d = smin(d, ell(ax, y, z, [0.29, 0.92, 0.48], [0.22, 0.13, 0.2]), 0.14);  // brow mounds
  return d;
};
const corgiHeadColor: ColorAt = (x, y, z, out) => {
  out.copy(C(CORGI_ORANGE)).lerp(C(CORGI_DARK), step01(0.9, 1.2, y) * 0.5);
  const wob = (noise(x * 10, y * 10, z * 10) - 0.5) * 0.08;
  const blaze = (1 - step01(0.07, 0.15, Math.abs(x) + wob - Math.max(0, 0.7 - y) * 0.35)) * step01(0.1, 0.45, z);
  const muzzle = 1 - step01(0.36, 0.52, Math.hypot(x * 0.95, (y - 0.3) * 1.15, (z - 0.8) * 0.75) + wob);
  const chin = (1 - step01(0.24, 0.42, y + wob)) * step01(-0.15, 0.15, z);
  out.lerp(C(CORGI_WHITE), Math.max(blaze, muzzle, chin));
  return fur(out, x, y, z);
};

// ------------------------------------------------------------------ the red-brown dog
const redBody: Sdf = (x, y, z) => {
  let d = ell(x, y, z, [0, 2.16, 0.42], [0.6, 0.76, 0.62]);                 // deep chest
  d = smin(d, ell(x, y, z, [0, 2.3, -0.3], [0.44, 0.48, 0.82]), 0.3);       // thin waist
  d = smin(d, ell(x, y, z, [0, 2.22, -0.9], [0.55, 0.6, 0.55]), 0.24);      // hips
  d = smin(d, capsule(x, y, z, [0, 2.4, 0.55], [0, 3.3, 0.86], 0.42, 0.3), 0.3); // long neck
  return d;
};
const RED = "#9e4a20", RED_DARK = "#6c2f14", RED_LIGHT = "#c2723a";
const redBodyColor: ColorAt = (x, y, z, out) => {
  out.copy(C(RED)).lerp(C(RED_DARK), step01(2.45, 2.85, y) * (1 - step01(0.2, 0.6, z)));
  const chest = step01(0.6, 0.95, z + (noise(x * 8, y * 8, z * 8) - 0.5) * 0.2) * (1 - step01(0.3, 0.55, Math.abs(x)));
  out.lerp(C(RED_LIGHT), Math.max(chest, 1 - step01(1.55, 1.9, y)));
  return fur(out, x, y, z);
};
const redHead: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.6, 0.04], [0.57, 0.56, 0.58]);                 // skull
  d = smin(d, ell(ax, y, z, [0.23, 0.36, 0.24], [0.32, 0.28, 0.36]), 0.2);  // cheeks
  d = smin(d, capsule(x, y, z, [0, 0.4, 0.45], [0, 0.34, 1.06], 0.28, 0.17), 0.18); // long narrow muzzle
  d = smin(d, ell(ax, y, z, [0.24, 0.9, 0.4], [0.2, 0.12, 0.2]), 0.14);     // brow mounds
  return d;
};
const redHeadColor: ColorAt = (x, y, z, out) => {
  out.copy(C(RED));
  const wob = (noise(x * 9, y * 9, z * 9) - 0.5) * 0.12;
  const mask = step01(0.62, 0.95, z + wob) * (1 - step01(0.55, 0.75, y));   // darker muzzle
  out.lerp(C(RED_DARK), mask);
  out.lerp(C(RED_DARK), (1 - step01(0.05, 0.13, Math.abs(x) + wob)) * step01(0.7, 0.9, y) * 0.55);
  out.lerp(C(RED_LIGHT), (1 - step01(0.2, 0.36, y + wob)) * (1 - step01(0.55, 0.85, z)) * step01(-0.1, 0.2, z));
  return fur(out, x, y, z);
};

// ------------------------------------------------------------------ the Siberian husky (black/charcoal & white)
const huskyBody: Sdf = (x, y, z) => {
  let d = ell(x, y, z, [0, 1.98, 0.44], [0.68, 0.76, 0.68]);                 // fluffy chest
  d = smin(d, ell(x, y, z, [0, 2.04, -0.26], [0.56, 0.6, 0.84]), 0.3);       // athletic torso
  d = smin(d, ell(x, y, z, [0, 2.02, -0.84], [0.62, 0.66, 0.58]), 0.26);     // strong hips
  d = smin(d, capsule(x, y, z, [0, 2.15, 0.58], [0, 2.95, 0.88], 0.48, 0.36), 0.28); // fluffy neck ruff
  return d;
};
const HUSKY_DARK = "#2a303c", HUSKY_GREY = "#6c7686", HUSKY_WHITE = "#f5f7fa";
const huskyBodyColor: ColorAt = (x, y, z, out) => {
  const wob = (noise(x * 9, y * 9, z * 9) - 0.5) * 0.16;
  const backMask = step01(1.92, 2.38, y + wob) * (1 - step01(0.75, 1.02, z + wob));
  const midGrey = step01(1.62, 2.02, y + wob) * (1 - step01(0.68, 0.96, z + wob));
  out.copy(C(HUSKY_WHITE)).lerp(C(HUSKY_GREY), midGrey).lerp(C(HUSKY_DARK), backMask);
  // Bright white fluffy chest & belly
  const chest = step01(0.55, 0.86, z + wob) * (1 - step01(0.42, 0.65, Math.abs(x) + wob));
  const belly = 1 - step01(1.42, 1.72, y + wob);
  out.lerp(C(HUSKY_WHITE), Math.max(chest, belly));
  return fur(out, x, y, z);
};
const huskyHead: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.62, 0.06], [0.68, 0.62, 0.64]);                 // fluffy skull
  d = smin(d, ell(ax, y, z, [0.34, 0.4, 0.22], [0.38, 0.32, 0.38]), 0.22);   // fluffy wolf cheeks
  d = smin(d, capsule(x, y, z, [0, 0.4, 0.44], [0, 0.36, 0.94], 0.3, 0.2), 0.18); // medium wolf muzzle
  d = smin(d, ell(ax, y, z, [0.27, 0.92, 0.44], [0.21, 0.13, 0.2]), 0.14);   // expressive brow mounds
  return d;
};
const huskyHeadColor: ColorAt = (x, y, z, out) => {
  const wob = (noise(x * 10, y * 10, z * 10) - 0.5) * 0.09;
  out.copy(C(HUSKY_WHITE));
  // Classic husky dark cap on top/back of skull tapering between ears & around upper eye sockets
  const cap = step01(0.66, 0.84, y + wob) * (1 - step01(0.52, 0.72, z + wob));
  const eyePatch = (1 - step01(0.14, 0.28, Math.hypot(Math.abs(x) - 0.28, (y - 0.76) * 1.15) + wob)) * step01(0.1, 0.45, z);
  const backSkull = (1 - step01(-0.08, 0.18, z + wob)) * step01(0.32, 0.56, y + wob);
  out.lerp(C(HUSKY_DARK), Math.max(cap, eyePatch * 0.85, backSkull));
  // Crisp white center blaze between eyebrows & snow-white muzzle/cheeks
  const blaze = (1 - step01(0.06, 0.14, Math.abs(x) + wob)) * step01(0.18, 0.5, z) * (1 - step01(0.95, 1.15, y));
  const muzzle = 1 - step01(0.38, 0.54, Math.hypot(x * 0.95, (y - 0.34) * 1.1, (z - 0.76) * 0.78) + wob);
  out.lerp(C(HUSKY_WHITE), Math.max(blaze, muzzle));
  return fur(out, x, y, z);
};

const BREEDS: Record<string, Breed> = {
  corgi: {
    body: corgiBody, bodyColor: corgiBodyColor, bodyBox: [[-1.1, 0.7, -1.65], [1.1, 3.1, 1.6]],
    head: corgiHead, headColor: corgiHeadColor, headBox: [[-1, -0.1, -0.75], [1, 1.4, 1.35]],
    headAt: [0, 2.22, 0.92], pivot: [0, 0.9, 0.7],
    eye: { x: 0.285, y: 0.71, r: 0.145 }, iris: "#4a2408", lid: "#c97428", brow: "#7a3a10",
    nose: { y: 0.47, r: [0.16, 0.115, 0.12] }, mouth: { y: 0.24, w: 0.24 },
    ear: { x: 0.43, y: 1.02, z: -0.02, h: 1.02, w: 0.38, tilt: 0.34, back: CORGI_ORANGE, inner: "#eaa58e" },
    front: { joints: [[0.42, 1.35, 0.66], [0.45, 0.68, 0.72], [0.45, 0.16, 0.8]], radii: [0.29, 0.2, 0.17] },
    rear: { joints: [[0.48, 1.42, -0.68], [0.58, 0.78, -0.55], [0.55, 0.16, -0.74]], radii: [0.36, 0.23, 0.17] },
    legColor: (t, rear) => (t < (rear ? 0.45 : 0.3) ? CORGI_ORANGE : CORGI_WHITE), paw: CORGI_WHITE,
    tail: "nub", neck: { a: [0, 1.75, 0.68], b: [0, 2.4, 0.92], r: 0.55 }, collar: "#c22e2a", tags: ["#3c9a4c", "#e8b23a", "#c22e2a"],
  },
  red: {
    body: redBody, bodyColor: redBodyColor, bodyBox: [[-0.85, 1.25, -1.65], [0.85, 3.7, 1.35]],
    head: redHead, headColor: redHeadColor, headBox: [[-0.8, -0.05, -0.65], [0.8, 1.3, 1.35]],
    headAt: [0, 3.04, 0.86], pivot: [0, 1.6, 0.55],
    eye: { x: 0.25, y: 0.7, r: 0.135 }, iris: "#5a2a06", lid: "#99461e", brow: "#4a1c08",
    nose: { y: 0.42, r: [0.17, 0.13, 0.13] }, mouth: { y: 0.24, w: 0.2 },
    ear: { x: 0.34, y: 0.98, z: -0.04, h: 1.38, w: 0.33, tilt: 0.3, back: RED_DARK, inner: "#c98468" },
    front: { joints: [[0.36, 2.15, 0.5], [0.4, 1.15, 0.5], [0.4, 0.15, 0.6]], radii: [0.24, 0.14, 0.115] },
    rear: { joints: [[0.4, 2.22, -0.88], [0.5, 1.3, -0.55], [0.47, 0.6, -1.12], [0.47, 0.15, -0.96]], radii: [0.3, 0.16, 0.11, 0.11] },
    legColor: (t) => (t > 0.6 ? RED_LIGHT : RED), paw: RED_LIGHT,
    tail: "curl", neck: { a: [0, 2.4, 0.55], b: [0, 3.3, 0.86], r: 0.4 }, collar: "#2c2c30", tags: ["#c8ced8", "#d8322c", "#e8b23a"],
  },
  husky: {
    body: huskyBody, bodyColor: huskyBodyColor, bodyBox: [[-0.95, 1.05, -1.6], [0.95, 3.45, 1.45]],
    head: huskyHead, headColor: huskyHeadColor, headBox: [[-0.92, -0.05, -0.7], [0.92, 1.38, 1.32]],
    headAt: [0, 2.72, 0.86], pivot: [0, 1.35, 0.55],
    eye: { x: 0.27, y: 0.71, r: 0.14 }, iris: "#4db8f0", lid: "#3c4352", brow: "#1c2028",
    nose: { y: 0.44, r: [0.165, 0.125, 0.125] }, mouth: { y: 0.24, w: 0.22 },
    ear: { x: 0.39, y: 1.04, z: -0.02, h: 1.12, w: 0.35, tilt: 0.22, back: HUSKY_DARK, inner: "#ebb0ba" },
    front: { joints: [[0.39, 1.88, 0.52], [0.41, 1.02, 0.54], [0.41, 0.15, 0.64]], radii: [0.26, 0.17, 0.14] },
    rear: { joints: [[0.43, 1.92, -0.82], [0.51, 1.12, -0.56], [0.48, 0.52, -1.04], [0.48, 0.15, -0.92]], radii: [0.32, 0.19, 0.14, 0.135] },
    legColor: (t, rear) => (t < (rear ? 0.42 : 0.28) ? HUSKY_GREY : HUSKY_WHITE), paw: HUSKY_WHITE,
    tail: "curl", neck: { a: [0, 2.15, 0.58], b: [0, 2.95, 0.88], r: 0.46 }, collar: "#6d34b8", tags: ["#f6c945", "#ffffff", "#6d34b8"],
  },
};
const GEO: Record<string, THREE.BufferGeometry> = {};

type Face = { lid: number; lower?: number; browY: number; browIn: number; oneBrow?: number; jaw: number; tongue?: boolean; ears: number; eye?: number; pupil?: number };
export const PUP_FACES: Record<string, Face> = {
  serious: { lid: 0.24, browY: -0.02, browIn: -6, jaw: 0, ears: 0 },
  curious: { lid: 0.06, browY: 0.04, browIn: 12, jaw: 0, ears: -0.08 },
  wow: { lid: 0, browY: 0.11, browIn: 16, jaw: 0.75, tongue: true, ears: -0.1, eye: 1.14, pupil: 0.8 },
  happy: { lid: 0.12, browY: 0.05, browIn: 6, jaw: 0.8, tongue: true, ears: 0.1 },
  cheeky: { lid: 0.46, browY: 0, browIn: -8, oneBrow: 0.14, jaw: 0.12, ears: 0 },
  scared: { lid: 0, browY: 0.1, browIn: 30, jaw: 0.2, ears: 0.9, eye: 1.16, pupil: 0.62 },
  effort: { lid: 1, browY: -0.07, browIn: -22, jaw: 0, ears: 0.55 },
  proud: { lid: 1, browY: 0.08, browIn: 8, jaw: 0.45, tongue: true, ears: 0.15 },
};

const irisTexture = (iris: string) => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  const blot = (x: number, y: number, r: number, col: string) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, r, r * 1.04, 0, 0, Math.PI * 2); g.fill(); };
  const innerIris = new THREE.Color(iris).offsetHSL(0, 0.05, 0.14);
  g.fillStyle = "#fff6ea"; g.fillRect(0, 0, 512, 256);                      // sphere map, u = 0.25 faces +z
  blot(128, 128, 64, "#1c0c04"); blot(128, 128, 57, iris); blot(128, 134, 46, `#${innerIris.getHexString()}`); blot(128, 130, 34, "#0c0503");
  blot(108, 108, 15, "#ffffff"); blot(148, 146, 7, "#ffeeda");
  return toTexture(canvas);
};

export const buildPupDog = (p: Record<string, any>): Vfx => {
  const kind = (p.kind as string) ?? "corgi", B = BREEDS[kind];
  if (!B) throw new Error(`pupDog: unknown kind "${kind}". Known: ${Object.keys(BREEDS).join(", ")}`);
  const root = new THREE.Group(), body = new THREE.Group(), inner = new THREE.Group();
  root.name = "Pup_Root"; body.name = "Pup_Body"; inner.name = "Pup_Inner";
  root.add(body); body.position.fromArray(B.pivot); body.add(inner); inner.position.fromArray(B.pivot).negate();
  const std = (color: string, rough = 0.62, glow = 0.07) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.66, emissive: kind === "husky" ? "#10141c" : "#3a1c08", emissiveIntensity: kind === "husky" ? 0.08 : 0.16 });
  const dark = std("#1c0e08", 0.4, 0), pink = std("#e8717f", 0.5, 0.12), mouthIn = std("#340a10", 0.7, 0.02);
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const ball = (r: number) => new THREE.SphereGeometry(r, 24, 18);

  add(inner, (GEO[kind + "B"] ??= meshSdf(B.body, B.bodyColor, B.bodyBox[0], B.bodyBox[1], 0.045)), skin);

  // ---------------- head
  const head = new THREE.Group(); head.position.fromArray(B.headAt); head.rotation.order = "YXZ"; inner.add(head); head.name = "Pup_Head";
  add(head, (GEO[kind + "H"] ??= meshSdf(B.head, B.headColor, B.headBox[0], B.headBox[1], 0.03)), skin);
  const front = (x: number, y: number, out = 0) => onFront(B.head, x, y, out);
  // nose: a soft black button with two nostrils and a gleam
  const nz = front(0, B.nose.y).z;
  add(head, ball(1), std("#171011", 0.28, 0), 0, B.nose.y, nz - 0.01).scale.fromArray(B.nose.r);
  for (const s of [-1, 1]) add(head, ball(0.033), dark, s * 0.075, B.nose.y - 0.015, nz + B.nose.r[2] - 0.028);
  add(head, ball(0.028), new THREE.MeshBasicMaterial({ color: "#d8d0d4" }), -0.055, B.nose.y + 0.055, nz + B.nose.r[2] - 0.035);
  // the line from the nose down and the two curves of the upper lip
  const tube = (pts: THREE.Vector3[], r: number, m: THREE.Material, parent: THREE.Object3D = head) => add(parent, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, r, 8), m);
  const my = B.mouth.y, mw = B.mouth.w;
  tube([front(0, B.nose.y - B.nose.r[1] * 0.7, 0.006), front(0, (B.nose.y + my) / 2 - 0.04, 0.006), front(0, my + 0.02, 0.006)], 0.015, dark);
  for (const s of [-1, 1]) tube([0, 0.3, 0.65, 1].map((u) => front(s * u * mw, my + 0.02 - Math.sin(u * Math.PI) * 0.055 + u * u * 0.04, 0.006)), 0.016, dark);
  // open mouth: a dark opening under the lip, the tongue lying in it and a lower lip framing it (they slide down as it opens)
  const my0 = front(0, my).z;
  const cavity = add(head, ball(1), mouthIn, 0, my, my0 - 0.12);
  const lip = add(head, ball(1), std(B === BREEDS.corgi ? CORGI_WHITE : kind === "husky" ? HUSKY_WHITE : RED_LIGHT), 0, my, my0 - 0.17);
  const tongue = add(head, ball(1), pink, 0, my, my0 - 0.03); tongue.rotation.x = 0.35;
  // eyes with lids, and brows on top
  const iris = new THREE.MeshStandardMaterial({ map: irisTexture(B.iris), roughness: 0.1, emissive: "#ffffff", emissiveIntensity: 0.22 });
  iris.emissiveMap = iris.map;
  const lidMat = std(B.lid), browMat = std(B.brow);
  const eyes = [-1, 1].map((s) => {
    const at = front(s * B.eye.x, B.eye.y);
    const g = new THREE.Group(); g.position.set(at.x, at.y, at.z - B.eye.r * 0.42); g.rotation.y = s * 0.2; head.add(g);
    const eyeball = add(g, ball(B.eye.r), iris); eyeball.rotation.order = "YXZ";
    const hinge = new THREE.Group(); g.add(hinge);
    add(hinge, new THREE.SphereGeometry(B.eye.r * 1.1, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    add(hinge, new THREE.TorusGeometry(B.eye.r * 1.09, 0.016, 8, 36), dark).rotation.x = Math.PI / 2;
    // under lid: a soft rim that keeps the eye set into the face
    const under = add(g, new THREE.TorusGeometry(B.eye.r * 1.04, 0.026, 8, 24, Math.PI), lidMat, 0, 0, B.eye.r * 0.22); under.rotation.z = Math.PI;
    const brow = new THREE.Group(); head.add(brow);
    const by = B.eye.y + B.eye.r * 1.55;
    const bz = front(s * B.eye.x, by).z + 0.025;
    const bar = add(brow, new THREE.CapsuleGeometry(0.036, B.eye.r * 1.25, 4, 10), browMat); bar.rotation.z = Math.PI / 2;
    brow.position.set(s * B.eye.x, by, bz);
    return { s, eyeball, hinge, brow, by };
  });

  // sunglasses (param `shades`: frame from which they are on): dark lenses with a gold rim and a glint, bridge across the nose
  const shadesG = new THREE.Group(); head.add(shadesG); shadesG.visible = false;
  {
    const lensMat = new THREE.MeshStandardMaterial({ color: "#0a0a0f", roughness: 0.12, metalness: 0.35 }), gold = std("#e2b93c", 0.35, 0.12);
    const lensR = B.eye.r * 1.75, pts: THREE.Vector3[] = [];
    for (const s of [-1, 1]) {
      const at = front(s * B.eye.x, B.eye.y), z = at.z + B.eye.r * 0.62;
      const lens = add(shadesG, ball(1), lensMat, at.x, at.y, z); lens.scale.set(lensR, lensR * 0.86, 0.06);
      const rim = add(shadesG, new THREE.TorusGeometry(1, 0.075, 8, 32), gold, at.x, at.y, z + 0.03); rim.scale.set(lensR, lensR * 0.86, 1);
      const glint = add(shadesG, new THREE.PlaneGeometry(0.05, lensR * 1.1), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.55 }), at.x - s * lensR * 0.3, at.y + 0.02, z + 0.065); glint.rotation.z = -0.5 * s;
      pts.push(new THREE.Vector3(at.x, at.y, z));
    }
    const bridge = add(shadesG, new THREE.CapsuleGeometry(0.03, Math.abs(pts[1].x - pts[0].x) - lensR * 1.6, 4, 8), gold, 0, pts[0].y + 0.03, pts[0].z + 0.02); bridge.rotation.z = Math.PI / 2;
  }
  // ears: a soft leaf shape with a pink inside
  const leaf = (h: number, w: number) => new THREE.LatheGeometry(Array.from({ length: 18 }, (_, i) => {
    const t = i / 17;
    return new THREE.Vector2(Math.max(0.001, w * Math.pow(1 - Math.pow(t, 2.1), 0.8) * (0.82 + 0.5 * Math.sin(Math.PI * Math.min(1, t * 1.6)) * 0.35)), t * h);
  }), 28);
  const ears = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * B.ear.x, B.ear.y, B.ear.z); head.add(g);
    add(g, leaf(B.ear.h, B.ear.w), std(B.ear.back), 0, -0.12, 0).scale.z = 0.34;
    add(g, leaf(B.ear.h * 0.78, B.ear.w * 0.62), std(B.ear.inner, 0.6, 0.1), 0, 0.02, B.ear.w * 0.34 * 0.62).scale.z = 0.14;
    return { s, g };
  });

  // collar with three tags
  const na = new THREE.Vector3(...B.neck.a), nb = new THREE.Vector3(...B.neck.b), axis = nb.clone().sub(na).normalize();
  const collar = add(inner, new THREE.TorusGeometry(B.neck.r * 0.9, 0.075, 10, 48), std(B.collar, 0.5));
  collar.position.copy(na).lerp(nb, 0.55); collar.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), axis);
  const frontDir = new THREE.Vector3(0, -0.45, 1).normalize();
  B.tags.forEach((col, k) => {
    const at = collar.position.clone().addScaledVector(frontDir, B.neck.r * 0.98).add(new THREE.Vector3((k - 1) * 0.17, -0.1 - (k === 1 ? 0.09 : 0), 0));
    add(inner, ball(0.085), new THREE.MeshStandardMaterial({ color: col, roughness: 0.25, metalness: 0.6, emissive: col, emissiveIntensity: 0.2 }), at.x, at.y, at.z).scale.z = 0.6;
  });

  // tail
  const tail = new THREE.Group(); inner.add(tail); tail.name = "Pup_Tail";
  if (B.tail === "nub") {
    tail.position.set(0, 2.24, -1.18);
    add(tail, ball(1), std(CORGI_ORANGE), 0, 0.05, -0.08).scale.set(0.2, 0.24, 0.24);
    add(tail, ball(1), std(CORGI_WHITE), 0, 0.14, -0.2).scale.set(0.13, 0.15, 0.14);
  } else {
    tail.position.set(0, kind === "husky" ? 2.28 : 2.45, -1.3);
    const pts = [[0, 0, 0.1], [0, 0.3, -0.3], [0, 0.85, -0.4], [0, 1.2, -0.12], [0, 1.12, 0.22]].map((v) => new THREE.Vector3(...(v as P3)));
    const curve = new THREE.CatmullRomCurve3(pts);
    for (let i = 0; i <= 26; i++) {
      const u = i / 26, q = curve.getPoint(u);
      const col = kind === "husky" ? (u > 0.65 ? HUSKY_WHITE : u > 0.3 ? HUSKY_GREY : HUSKY_DARK) : (u > 0.8 ? RED_LIGHT : RED);
      add(tail, ball((kind === "husky" ? 0.22 : 0.17) - u * 0.1), std(col), q.x, q.y, q.z);
    }
  }

  // ---------------- legs: tapered cylinders with round joints; hips follow the body, paws stay on the floor
  const UP = new THREE.Vector3(0, 1, 0);
  const bone = (r0: number, r1: number, m: THREE.Material) => {
    const o = add(root, new THREE.CylinderGeometry(r1, r0, 1, 18, 1, true), m), a = add(root, ball(r0), m), b = add(root, ball(r1), m);
    return (p0: THREE.Vector3, p1: THREE.Vector3) => {
      const d = p1.clone().sub(p0), len = d.length();
      o.position.copy(p0).addScaledVector(d, 0.5); o.scale.set(1, len, 1); o.quaternion.setFromUnitVectors(UP, d.normalize());
      a.position.copy(p0); b.position.copy(p1);
    };
  };
  const legs = [B.front, B.rear].flatMap((L, li) => [-1, 1].map((s) => {
    const n = L.joints.length;
    const bones = Array.from({ length: n - 1 }, (_, i) => bone(L.radii[i], L.radii[i + 1], std(B.legColor((i + 0.5) / (n - 1), li === 1))));
    const paw = new THREE.Group(); root.add(paw);
    const r = L.radii[n - 1];
    add(paw, ball(1), std(B.paw), 0, -0.02, 0.09).scale.set(r * 1.28, r * 0.86, r * 1.6);
    for (const t of [-0.45, 0.45]) add(paw, new THREE.CapsuleGeometry(0.011, r * 0.5, 3, 6), dark, t * r, -0.02, 0.09 + r * 1.5).rotation.x = -0.35;
    return { L, s, bones, paw };
  }));

  type Key = { f: number; v: any; ease?: string };
  const span = (keys: Key[], f: number): [Key, Key, number] => {
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
  };
  const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };
  const D = THREE.MathUtils.degToRad;

  const update = (f: number) => {
    // place
    const keys: { f: number; pos: P3; ease?: string }[] = p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }];
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const k0 = keys[Math.max(0, i - 1)], k1 = keys[Math.min(i, keys.length - 1)];
    const t = k0 === k1 ? 0 : ease(k1.ease ?? "linear", Math.min(1, Math.max(0, (f - k0.f) / (k1.f - k0.f))));
    root.position.fromArray(k0.pos).lerp(new THREE.Vector3(...k1.pos), t);
    root.rotation.y = D(num(p.yaw, f, 0));
    root.scale.setScalar((p.scale as number) ?? 1);
    // body: breathing, aim lift, or dynamic running gallop bob/pitch
    const aim = num(p.aim, f, 0);
    const run = typeof p.run === "number" ? p.run : num(p.run, f, 0);
    const runRate = (p.runRate as number) ?? 0.58;
    const runCycle = f * runRate * Math.max(0.4, Math.min(2.6, run > 0 ? 0.65 + run * 0.45 : 1)) + ((p.runPhase as number) ?? 0);
    const gallopAmp = Math.min(1.25, run);
    const gallopBob = gallopAmp > 0.01 ? Math.sin(runCycle * 2) * 0.14 * gallopAmp : 0;
    const gallopPitch = gallopAmp > 0.01 ? Math.cos(runCycle) * 11 * gallopAmp + 4 * gallopAmp : 0;
    body.rotation.x = D(aim * 23 + gallopPitch);
    body.position.set(B.pivot[0] + Math.sin(f * 1.5) * 0.06 * aim, B.pivot[1] + gallopBob, B.pivot[2]);
    body.scale.set(1, 1 + 0.01 * Math.sin(f * 0.25), 1);
    // face: blend between the two expressions around this frame
    const fk: Key[] = p.faces ?? [{ f: 0, v: "serious" }];
    let j = 0;
    while (j < fk.length - 1 && f >= fk[j + 1].f) j++;
    const now = PUP_FACES[fk[j].v] ?? PUP_FACES.serious, before = PUP_FACES[fk[Math.max(0, j - 1)].v] ?? now;
    const u = j === 0 ? 1 : Math.min(1, (f - fk[j].f) / 5);
    const m = (a: number, b: number) => a + (b - a) * u;
    head.rotation.set(D(num(p.headPitch, f, 0) - aim * 12), D(num(p.headYaw, f, 0)), D(num(p.headRoll, f, 0)));
    let lid = m(before.lid, now.lid);
    const blink = (f + (kind === "corgi" ? 17 : 49)) % 74;
    if (p.blink !== false && blink < 5) lid = Math.max(lid, 1 - Math.abs(blink - 2) / 3);
    const [la, lb, lu] = span(p.look ?? [{ f: 0, v: [0, 0] }], f);
    const lx = la.v[0] + (lb.v[0] - la.v[0]) * lu, ly = la.v[1] + (lb.v[1] - la.v[1]) * lu;
    const eyeK = m(before.eye ?? 1, now.eye ?? 1);
    for (const e of eyes) {
      e.hinge.rotation.x = D(-52 + lid * 146);
      e.hinge.scale.setScalar(eyeK); e.eyeball.scale.setScalar(eyeK);
      e.eyeball.rotation.set(D(ly), D(lx) - e.s * 0.2, 0);
      const up = m(before.browY, now.browY) + (e.s < 0 ? m(before.oneBrow ?? 0, now.oneBrow ?? 0) : 0);
      e.brow.position.y = e.by + up;
      e.brow.rotation.z = D(-e.s * m(before.browIn, now.browIn));
    }
    const open = m(before.jaw, now.jaw);
    cavity.visible = lip.visible = open > 0.06;
    cavity.position.y = my + 0.01 - open * 0.085; cavity.scale.set(mw * 0.74, 0.02 + open * 0.105, 0.13);
    lip.position.y = my - 0.02 - open * 0.18; lip.scale.set(mw * 0.8, 0.07, 0.17);
    tongue.visible = !!now.tongue && open > 0.1;
    tongue.position.y = my - 0.01 - open * 0.14; tongue.scale.set(mw * 0.46, 0.03 + open * 0.015, 0.14);
    const back = m(before.ears, now.ears);
    shadesG.visible = p.shades !== undefined && f >= (p.shades as number);
    for (const e of ears) {
      const twitch = (f + (e.s > 0 ? 11 : 40)) % 93 < 6 ? Math.sin((((f + (e.s > 0 ? 11 : 40)) % 93) / 6) * Math.PI) * 0.14 : 0;
      e.g.rotation.set(-back * 0.9 - twitch * 0.4, e.s * 0.22, -e.s * (B.ear.tilt + back * 0.55 + twitch));
    }
    const wag = num(p.wag, f, 0);
    tail.rotation.z = Math.sin(f * 1.1) * 0.6 * wag;
    tail.rotation.y = Math.sin(f * 1.1) * 0.35 * wag;
    // legs (with optional smooth gallop/sprint stride when `run` > 0!)
    body.updateMatrix(); inner.updateMatrix();
    const M = body.matrix.clone().multiply(inner.matrix);
    for (let li = 0; li < legs.length; li++) {
      const l = legs[li];
      const isRear = li >= 2;
      const pts = l.L.joints.map((v) => new THREE.Vector3(v[0] * l.s, v[1], v[2]));
      const hip = pts[0].clone(), moved = hip.clone().applyMatrix4(M), shift = moved.sub(hip);
      pts.forEach((q, n) => q.addScaledVector(shift, 1 - n / (pts.length - 1)));
      if (gallopAmp > 0.01) {
        // Rotary gallop phase: front legs out front, rear legs opposite, L/R slightly offset for natural dog sprint
        const ph = runCycle + (isRear ? Math.PI : 0) + (l.s > 0 ? 0.52 : 0);
        const swingZ = Math.sin(ph) * (isRear ? 0.72 : 0.68) * gallopAmp;
        const liftY = Math.max(0, Math.cos(ph)) * (isRear ? 0.44 : 0.48) * gallopAmp;
        const tuckZ = Math.max(0, Math.cos(ph)) * (isRear ? 0.22 : -0.18) * gallopAmp;
        for (let n = 1; n < pts.length; n++) {
          const w = n / (pts.length - 1);
          pts[n].z += swingZ * w + tuckZ * Math.sin(w * Math.PI);
          pts[n].y = Math.max(0.12, pts[n].y + liftY * w);
        }
      }
      l.bones.forEach((b, n) => b(pts[n], pts[n + 1]));
      l.paw.position.copy(pts[pts.length - 1]);
    }
  };
  update(0);
  return { object: root, update };
};
