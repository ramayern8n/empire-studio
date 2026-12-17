// `donkey` and `carrot`: smooth SDF-bodied donkey with articulated neck, skull, wide-opening lower jaw (tongue & teeth),
// glossy eyes with eyelids & brows, long floppy ears, jointed 4-beat galloping legs, swishing tail, and optional
// half-carrot sticking out of its mouth. `carrot` is a held prop (`handOf`) that disappears on `hideAt`.
import * as THREE from "three";
import { ease } from "../core/ease";
import { capsule, ell, meshSdf, noise, onFront, smin, step01, type ColorAt, type P3, type Sdf } from "../core/sdf";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type Key = { f: number; v: number; ease?: string };
type PosKey = { f: number; pos: P3; yaw?: number; pitch?: number; ease?: string };

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};

const numAt = (keys: Key[] | undefined, f: number, def: number) => {
  if (!keys?.length) return def;
  const [a, b, u] = span(keys, f);
  return a.v + (b.v - a.v) * u;
};

const C = (h: string) => new THREE.Color(h);
const coatGrain = (out: THREE.Color, x: number, y: number, z: number) =>
  out.multiplyScalar(0.92 + noise(x * 10, y * 6, z * 10) * 0.16 + noise(x * 28, y * 16, z * 28) * 0.08 - 0.04);

// ------------------------------------------------------------------ Donkey SDFs
const donkeyBodySdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 2.55, 0.55], [0.76, 0.84, 0.85]); // chest
  d = smin(d, ell(x, y, z, [0, 2.52, -0.15], [0.84, 0.86, 1.05]), 0.35); // barrel belly
  d = smin(d, ell(x, y, z, [0, 2.68, -0.95], [0.74, 0.78, 0.76]), 0.3); // rump
  d = smin(d, ell(ax, y, z, [0.42, 2.38, 0.62], [0.38, 0.5, 0.42]), 0.18); // shoulder roots
  d = smin(d, ell(ax, y, z, [0.42, 2.4, -0.98], [0.38, 0.52, 0.45]), 0.18); // thigh roots
  return d;
};

const COAT = "#86776c", COAT_DARK = "#5c5048", DORSAL = "#342c28", BELLY = "#cfc5b8";
const donkeyBodyColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(2.65, 3.3, y) * 0.65);
  // subtle shoulder & rump shading for muscular volume
  const dapple = step01(0.45, 0.72, noise(x * 2.6 + 3, y * 2.6, z * 2.6));
  out.lerp(C("#9b8c80"), dapple * 0.28);
  // dark dorsal & shoulder cross stripe (iconic donkey marking)
  const dorsal = (1 - step01(0.06, 0.2, Math.abs(x))) * step01(2.85, 3.28, y);
  const cross = (1 - step01(0.09, 0.26, Math.abs(z - 0.55))) * step01(2.5, 3.05, y);
  out.lerp(C(DORSAL), Math.max(dorsal, cross) * 0.8);
  // lighter underbelly
  const wob = (noise(x * 8, y * 8, z * 8) - 0.5) * 0.14;
  const under = (1 - step01(1.85, 2.22, y + wob)) * (1 - step01(0.45, 0.72, Math.abs(x)));
  return coatGrain(out.lerp(C(BELLY), under), x, y, z);
};

// neck in neck-local space (pivot at [0, 0, 0], rises toward y=1.15, z=0.45)
const donkeyNeckSdf: Sdf = (x, y, z) => {
  let d = capsule(x, y, z, [0, -0.1, -0.05], [0, 1.05, 0.48], 0.56, 0.42);
  d = smin(d, ell(x, y, z, [0, 0.2, 0.18], [0.5, 0.55, 0.5]), 0.2);
  return d;
};
const donkeyNeckColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(-0.1, 0.2, -z) * 0.4);
  const maneStripe = (1 - step01(0.07, 0.16, Math.abs(x))) * step01(-0.35, -0.05, -z);
  out.lerp(C(DORSAL), maneStripe * 0.5);
  const throat = step01(0.32, 0.65, z) * (1 - step01(0.2, 0.4, Math.abs(x)));
  return coatGrain(out.lerp(C(BELLY), throat * 0.75), x, y, z);
};

// upper skull (origin at head joint: y=0 at jaw hinge, +z toward snout)
const donkeyHeadSdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.38, 0.04], [0.5, 0.48, 0.52]); // cranium
  d = smin(d, ell(ax, y, z, [0.24, 0.2, 0.18], [0.28, 0.25, 0.3]), 0.16); // cheeks
  d = smin(d, capsule(x, y, z, [0, 0.24, 0.28], [0, 0.1, 1.08], 0.34, 0.26), 0.16); // upper snout bridge
  d = smin(d, ell(x, y, z, [0, 0.08, 1.12], [0.33, 0.2, 0.28]), 0.12); // flared upper muzzle
  d = smin(d, ell(ax, y, z, [0.23, 0.62, 0.28], [0.16, 0.1, 0.16]), 0.1); // brow ridge
  return d;
};

const MUZZLE = "#dfd5c7";
const donkeyHeadColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(0.55, 0.85, y) * 0.45);
  const wob = (noise(x * 10, y * 10, z * 10) - 0.5) * 0.08;
  // pale donkey muzzle + nose bridge fade
  const muz = step01(0.64, 0.92, z + wob) * (1 - step01(0.34, 0.48, y));
  out.lerp(C(MUZZLE), muz);
  // pale rings around eyes
  const eyeRing = 1 - step01(0.18, 0.3, Math.hypot(Math.abs(x) - 0.3, y - 0.44, z - 0.44));
  out.lerp(C(MUZZLE), eyeRing * 0.6);
  // faint dark forehead blaze
  const fore = (1 - step01(0.06, 0.15, Math.abs(x))) * step01(0.45, 0.72, y) * step01(0.25, 0.5, z);
  return coatGrain(out.lerp(C(COAT_DARK), fore * 0.45), x, y, z);
};

const irisTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  const blot = (x: number, y: number, rx: number, ry: number, col: string) => {
    g.fillStyle = col;
    g.beginPath();
    g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    g.fill();
  };
  g.fillStyle = "#fcf6ee";
  g.fillRect(0, 0, 512, 256);
  blot(128, 128, 66, 70, "#1c0e06");
  blot(128, 128, 58, 62, "#5b3214");
  blot(128, 132, 46, 48, "#7c4920");
  blot(128, 130, 34, 24, "#0d0705"); // horizontal-ish herbivore pupil
  blot(106, 106, 15, 16, "#ffffff");
  blot(150, 148, 7, 7, "#fff4df");
  return toTexture(canvas);
};

const GEO: { body?: THREE.BufferGeometry; neck?: THREE.BufferGeometry; head?: THREE.BufferGeometry; iris?: THREE.Texture } = {};

type FacePreset = { lid: number; browY: number; browIn: number; eye: number; earRoll: number };
const FACES: Record<string, FacePreset> = {
  curious: { lid: 0.08, browY: 0.04, browIn: 8, eye: 1.04, earRoll: 0.08 },
  bray: { lid: 0.0, browY: 0.11, browIn: 14, eye: 1.15, earRoll: -0.25 },
  excited: { lid: 0.0, browY: 0.12, browIn: 10, eye: 1.18, earRoll: 0.18 },
  happy: { lid: 0.22, browY: 0.08, browIn: 4, eye: 1.06, earRoll: 0.42 },
  derpy: { lid: 0.28, browY: 0.09, browIn: -8, eye: 1.12, earRoll: 0.55 },
};

const buildCarrotMesh = () => {
  const g = new THREE.Group();
  const cTex = (() => {
    const { canvas, ctx } = makeCanvas(256, 256);
    const r = rng(731);
    ctx.fillStyle = "#f2781c";
    ctx.fillRect(0, 0, 256, 256);
    for (let y = 16; y < 256; y += 22) {
      ctx.strokeStyle = "rgba(176,66,8,0.45)";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(r() * 40, y);
      ctx.lineTo(140 + r() * 90, y + (r() - 0.5) * 6);
      ctx.stroke();
    }
    return toTexture(canvas);
  })();
  const orange = new THREE.MeshStandardMaterial({ map: cTex, roughness: 0.42, emissive: "#521a02", emissiveIntensity: 0.18 });
  const leaf = new THREE.MeshStandardMaterial({ color: "#43a334", roughness: 0.5, emissive: "#0d2a08", emissiveIntensity: 0.18, side: THREE.DoubleSide });

  const pts: [number, number][] = [
    [0.02, -0.78],
    [0.09, -0.58],
    [0.18, -0.2],
    [0.26, 0.2],
    [0.28, 0.56],
    [0.2, 0.7],
    [0.01, 0.73],
  ];
  const rootGeo = new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), 20);
  const body = new THREE.Mesh(rootGeo, orange);
  body.castShadow = true;
  g.add(body);

  for (let i = 0; i < 6; i++) {
    const ang = (i / 6) * Math.PI * 2;
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.036, 0.55, 6), leaf);
    stem.position.set(Math.cos(ang) * 0.07, 0.94, Math.sin(ang) * 0.07);
    stem.rotation.set(Math.sin(ang) * 0.35, 0, -Math.cos(ang) * 0.35);
    g.add(stem);
    const blade = new THREE.Mesh(new THREE.SphereGeometry(0.13, 8, 6), leaf);
    blade.scale.set(0.7, 1.9, 0.28);
    blade.position.set(Math.cos(ang) * 0.19, 1.18, Math.sin(ang) * 0.19);
    blade.rotation.set(Math.sin(ang) * 0.5, ang, -Math.cos(ang) * 0.5);
    g.add(blade);
  }
  return g;
};

/**
 * `donkey`: params:
 *  keys: [{f, pos, yaw?, pitch?, ease?}]
 *  neckPitchKeys: [{f, v, ease?}] (degrees, + leans neck down/forward)
 *  headYawKeys / headPitchKeys: [{f, v}]
 *  jawKeys: [{f, v}] (0..1 open mouth)
 *  earKeys: [{f, v}] (0..1 flop/wiggle)
 *  chestPuffKeys: [{f, v}] (0..1 inhale swell)
 *  gallop: boolean | Key[] (0..1 speed)
 *  chew: boolean
 *  carrotInMouth: boolean
 *  face: "curious" | "bray" | "excited" | "happy" | "derpy" | [{f, v}]
 *  scale: number
 */
export const buildDonkey = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const bodyPivot = new THREE.Group();
  bodyPivot.position.set(0, 2.35, 0);
  root.add(bodyPivot);
  const body = new THREE.Group();
  body.position.set(0, -2.35, 0);
  bodyPivot.add(body);

  const std = (color: string, rough = 0.55, glow = 0.1) =>
    new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.castShadow = true;
    m.receiveShadow = true;
    parent.add(m);
    return m;
  };
  const ball = (r: number) => new THREE.SphereGeometry(r, 18, 14);

  const bodyMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, emissive: "#241e1a", emissiveIntensity: 0.22 });
  const coatMat = std(COAT, 0.6, 0.14);
  const darkMat = std("#26201c", 0.55, 0.04);
  const hoofMat = std("#231e1b", 0.45, 0.02);
  const innerEarMat = std("#cca092", 0.65, 0.1);
  const lidMat = std(COAT, 0.6, 0.14);
  const browMat = std("#2b231f", 0.5, 0.05);
  const mouthInMat = std("#541a24", 0.7, 0.06);
  const tongueMat = std("#df7888", 0.45, 0.12);
  const toothMat = std("#f5f1e6", 0.35, 0.12);

  GEO.body ??= meshSdf(donkeyBodySdf, donkeyBodyColor, [-1.0, 1.5, -1.95], [1.0, 3.6, 1.65], 0.042);
  GEO.neck ??= meshSdf(donkeyNeckSdf, donkeyNeckColor, [-0.75, -0.35, -0.75], [0.75, 1.4, 0.95], 0.04);
  GEO.head ??= meshSdf(donkeyHeadSdf, donkeyHeadColor, [-0.7, -0.25, -0.65], [0.7, 0.95, 1.5], 0.036);
  GEO.iris ??= irisTex();

  const torsoMesh = add(body, GEO.body, bodyMat);

  // ---- Neck & Mane ----
  const neckPivot = new THREE.Group();
  neckPivot.position.set(0, 2.75, 1.02);
  body.add(neckPivot);
  add(neckPivot, GEO.neck, bodyMat);

  // continuous fluffy overlapping donkey mane along back of neck
  for (let i = 0; i < 11; i++) {
    const t = i / 10;
    const tuft = add(neckPivot, ball(0.16), darkMat, 0, 0.04 + t * 1.02, -0.42 + t * 0.36);
    tuft.scale.set(0.65, 1.35, 1.45);
    tuft.rotation.x = -0.52;
  }

  // ---- Head, Jaw, Eyes, Ears ----
  const headPivot = new THREE.Group();
  headPivot.position.set(0, 1.05, 0.48);
  neckPivot.add(headPivot);
  add(headPivot, GEO.head, bodyMat);

  // nostrils on upper snout
  for (const s of [-1, 1]) {
    const n = add(headPivot, ball(0.068), darkMat, s * 0.145, 0.14, 1.32);
    n.scale.set(0.8, 1.15, 0.7);
  }

  // dark mouth roof inside upper snout
  const upperMouth = add(headPivot, new THREE.SphereGeometry(0.24, 14, 10), mouthInMat, 0, -0.02, 0.85);
  upperMouth.scale.set(1.0, 0.25, 1.55);

  // upper front donkey teeth
  for (let i = -1; i <= 1; i++) add(headPivot, new THREE.BoxGeometry(0.085, 0.09, 0.06), toothMat, i * 0.09, -0.05, 1.16);

  // articulated lower jaw
  const jawPivot = new THREE.Group();
  jawPivot.position.set(0, 0.03, 0.28);
  headPivot.add(jawPivot);
  const jawMesh = add(jawPivot, new THREE.CapsuleGeometry(0.21, 0.68, 8, 14), std(MUZZLE, 0.6, 0.14), 0, -0.09, 0.56);
  jawMesh.rotation.x = Math.PI / 2;
  jawMesh.scale.set(1.05, 1.0, 0.72);
  const tongue = add(jawPivot, ball(0.15), tongueMat, 0, -0.02, 0.62);
  tongue.scale.set(0.85, 0.35, 1.65);
  for (let i = -1; i <= 1; i++) add(jawPivot, new THREE.BoxGeometry(0.08, 0.085, 0.06), toothMat, i * 0.085, 0.01, 0.88);

  // optional half-carrot in mouth! (points outward to donkey's +x = left side in front-facing close-up)
  let mouthCarrot: THREE.Group | null = null;
  if (p.carrotInMouth) {
    mouthCarrot = buildCarrotMesh();
    mouthCarrot.scale.setScalar(0.5);
    mouthCarrot.position.set(0.32, -0.02, 1.0);
    mouthCarrot.rotation.set(0.25, 0.0, -1.75);
    jawPivot.add(mouthCarrot);
  }

  // glossy eyes + lids + brows
  const irisMat = new THREE.MeshStandardMaterial({ map: GEO.iris, roughness: 0.08, emissive: "#ffffff", emissiveIntensity: 0.2 });
  irisMat.emissiveMap = irisMat.map;
  const eyes: THREE.Group[] = [];
  const lids: THREE.Group[] = [];
  const brows: THREE.Mesh[] = [];
  for (const s of [-1, 1]) {
    const ep = onFront(donkeyHeadSdf, s * 0.3, 0.44, 0.0, 1.5);
    const eye = new THREE.Group();
    eye.position.set(ep.x, ep.y, ep.z - 0.04);
    eye.rotation.y = s * 0.28;
    headPivot.add(eye);
    eyes.push(eye);
    add(eye, ball(0.145), irisMat); // u=0.25 already faces +z

    const hinge = new THREE.Group();
    eye.add(hinge);
    lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.156, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    add(hinge, new THREE.TorusGeometry(0.153, 0.013, 6, 28), darkMat).rotation.x = Math.PI / 2;
    const under = add(eye, new THREE.TorusGeometry(0.15, 0.022, 6, 20, Math.PI), lidMat, 0, 0, 0.03);
    under.rotation.z = Math.PI;

    const brow = add(headPivot, new THREE.CapsuleGeometry(0.03, 0.18, 4, 10), browMat, s * 0.28, 0.64, ep.z + 0.04);
    brow.rotation.z = Math.PI / 2;
    brows.push(brow);
  }

  // long rounded donkey ears (LatheGeometry leaf shape, pink inner)
  const leaf = (h: number, w: number) =>
    new THREE.LatheGeometry(
      Array.from({ length: 18 }, (_, i) => {
        const t = i / 17;
        return new THREE.Vector2(Math.max(0.001, w * Math.pow(1 - Math.pow(t, 2.1), 0.78) * (0.8 + 0.45 * Math.sin(Math.PI * Math.min(1, t * 1.5)))), t * h);
      }),
      22,
    );
  const ears: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const ear = new THREE.Group();
    ear.position.set(s * 0.3, 0.72, -0.06);
    headPivot.add(ear);
    ears.push(ear);
    add(ear, leaf(1.22, 0.24), coatMat, 0, -0.08, 0).scale.z = 0.34;
    add(ear, leaf(0.92, 0.145), innerEarMat, 0, 0.04, 0.045).scale.z = 0.15;
  }

  // ---- Tail ----
  const tailPivot = new THREE.Group();
  tailPivot.position.set(0, 2.78, -1.68);
  body.add(tailPivot);
  add(tailPivot, new THREE.CylinderGeometry(0.07, 0.048, 1.25, 10), coatMat, 0, -0.62, -0.05).rotation.x = -0.14;
  const tailTuft = add(tailPivot, ball(0.16), darkMat, 0, -1.28, -0.15);
  tailTuft.scale.set(0.75, 1.65, 0.75);

  // ---- 4 Jointed Legs (tapered cylinders + round joint spheres + hooves) ----
  const UP = new THREE.Vector3(0, 1, 0);
  const seg = (r0: number, r1: number, mat: THREE.Material) => {
    const cyl = add(body, new THREE.CylinderGeometry(r1, r0, 1, 14, 1, true), mat);
    const s0 = add(body, ball(r0), mat), s1 = add(body, ball(r1), mat);
    return (p0: THREE.Vector3, p1: THREE.Vector3) => {
      const d = p1.clone().sub(p0), len = Math.max(0.01, d.length());
      cyl.position.copy(p0).addScaledVector(d, 0.5);
      cyl.scale.set(1, len, 1);
      cyl.quaternion.setFromUnitVectors(UP, d.normalize());
      s0.position.copy(p0);
      s1.position.copy(p1);
    };
  };

  const legs = (["FL", "FR", "BL", "BR"] as const).map((id) => {
    const front = id.startsWith("F"), sx = id.endsWith("L") ? 1 : -1;
    return {
      front,
      sx,
      upper: seg(front ? 0.24 : 0.28, 0.16, coatMat),
      lower: seg(0.16, 0.125, coatMat),
      hoof: add(body, new THREE.CylinderGeometry(0.155, 0.185, 0.24, 14), hoofMat),
    };
  });

  const keys: PosKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0], yaw: 0 }];
  const scale = (p.scale as number) ?? 1;

  return {
    object: root,
    update: (f) => {
      // root pos / yaw / body pitch
      const [ka, kb, u] = span(keys, f);
      const mix = (x: number, y: number) => x + (y - x) * u;
      root.position.set(mix(ka.pos[0], kb.pos[0]), mix(ka.pos[1], kb.pos[1]), mix(ka.pos[2], kb.pos[2]));
      const yaw = mix(ka.yaw ?? 0, kb.yaw ?? ka.yaw ?? 0);
      const pitch = mix(ka.pitch ?? 0, kb.pitch ?? ka.pitch ?? 0);
      root.rotation.y = THREE.MathUtils.degToRad(yaw);
      root.scale.setScalar(scale);

      const gallopVal = typeof p.gallop === "boolean" ? (p.gallop ? 1 : 0) : numAt(p.gallop, f, 0);
      const chewOn = Boolean(p.chew);
      const jawOpen = chewOn ? 0.14 + 0.22 * (0.5 + 0.5 * Math.sin(f * 0.45)) : numAt(p.jawKeys, f, 0);
      const puff = numAt(p.chestPuffKeys, f, 0);

      // body bounce when galloping
      const gPhase = f * 0.42;
      bodyPivot.position.y = 2.35 + gallopVal * (Math.abs(Math.sin(gPhase)) * 0.24);
      bodyPivot.rotation.x = THREE.MathUtils.degToRad(pitch) + gallopVal * Math.sin(gPhase) * 0.14;
      torsoMesh.scale.set(1 + puff * 0.16, 1 + puff * 0.1, 1 + puff * 0.08);

      // neck & head
      const neckPitch = numAt(p.neckPitchKeys, f, 0) + gallopVal * Math.sin(gPhase + 0.6) * 8;
      neckPivot.rotation.x = THREE.MathUtils.degToRad(neckPitch);
      headPivot.rotation.y = THREE.MathUtils.degToRad(numAt(p.headYawKeys, f, 0));
      headPivot.rotation.x = THREE.MathUtils.degToRad(numAt(p.headPitchKeys, f, 0) - neckPitch * 0.35 + (chewOn ? Math.sin(f * 0.45) * 4 : 0));

      // jaw & tongue
      jawPivot.rotation.x = jawOpen * 0.72;
      tongue.scale.y = 0.35 + jawOpen * 0.35;

      // face preset (either string or step keys)
      let faceId = typeof p.face === "string" ? p.face : "curious";
      if (Array.isArray(p.face)) {
        for (const k of p.face) if (f >= k.f) faceId = k.v;
      }
      const F = FACES[faceId] ?? FACES.curious;
      const earMod = numAt(p.earKeys, f, 0);

      eyes.forEach((e) => e.scale.setScalar(F.eye));
      lids.forEach((l) => (l.rotation.x = -Math.PI * 0.48 * (1 - F.lid)));
      brows.forEach((b, i) => {
        const s = i ? 1 : -1;
        b.position.y = 0.64 + F.browY;
        b.rotation.z = Math.PI / 2 + THREE.MathUtils.degToRad(s * F.browIn);
      });
      ears.forEach((ear, i) => {
        const s = i ? 1 : -1;
        const wiggle = chewOn ? Math.sin(f * 0.35 + i) * 0.14 : gallopVal * Math.sin(gPhase + i * 0.6) * 0.22;
        ear.rotation.z = -s * (0.28 + F.earRoll + earMod * 0.35 + wiggle);
        ear.rotation.x = -0.15 + jawOpen * 0.22;
      });

      // tail swish
      tailPivot.rotation.x = 0.18 + gallopVal * 0.35 + Math.sin(f * 0.22) * 0.14;
      tailPivot.rotation.z = Math.sin(f * 0.16) * 0.22;

      // legs
      const kick = numAt(p.kickKeys, f, 0);
      legs.forEach((L, idx) => {
        const hip = new THREE.Vector3(L.sx * 0.42, 2.22, L.front ? 0.64 : -0.94);
        const phaseOff = [0, 0.9, Math.PI, Math.PI + 0.9][idx];
        const sw = gallopVal * Math.sin(gPhase + phaseOff);
        const lift = gallopVal * Math.max(0, Math.cos(gPhase + phaseOff));
        const frontKick = L.front ? kick : 0;

        const knee = new THREE.Vector3(
          L.sx * 0.45,
          1.12 + lift * 0.48 + frontKick * 0.95,
          (L.front ? 0.72 : -0.92) + sw * 0.55 + frontKick * 0.85,
        );
        const ankle = new THREE.Vector3(
          L.sx * 0.44,
          0.18 + lift * 0.55 + frontKick * 1.15,
          (L.front ? 0.78 : -0.95) + sw * 0.9 - lift * 0.2 + frontKick * 1.45,
        );
        L.upper(hip, knee);
        L.lower(knee, ankle);
        L.hoof.position.set(ankle.x, Math.max(0.14, ankle.y - 0.06), ankle.z);
        L.hoof.rotation.x = frontKick * -0.5;
      });
    },
  };
};

/** `carrot`: held in actor hand (`handOf` + `hands: "L"`), optionally hidden at `hideAt` */
export const buildCarrot = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const carrot = buildCarrotMesh();
  const scale = (p.scale as number) ?? 0.95;
  carrot.scale.setScalar(scale);
  // tilted forward/upright so the orange body and bright green leaves stick prominently above & below the fist
  carrot.rotation.set(THREE.MathUtils.degToRad(24), 0, THREE.MathUtils.degToRad(-12));
  root.add(carrot);

  const offset = (p.offset ?? [0, 0.14, 0]) as P3;
  const hideAt = (p.hideAt as number) ?? 1e9;

  return {
    object: root,
    update: (f) => {
      const hands = root.userData.hands as THREE.Vector3[] | undefined;
      root.visible = !!hands?.length && f < hideAt;
      if (!root.visible || !hands?.length) return;
      root.position.copy(hands[0]).add(new THREE.Vector3(...offset));
    },
  };
};
