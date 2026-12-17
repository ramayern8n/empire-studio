// `donkeyNeon` & `carrotNeon`: Pixar-inspired upgraded SDF donkey & natural held carrot.
// Upgrades over base `donkey`:
// - Warmer velvety silver-taupe coat, soft cream muzzle with warm rosy-pink nose blush
// - Cute shaggy forelock hair tuft between the ears + fuller sculpted dark mane
// - Larger glossy amber eyes with dynamic pupil tracking (`eyeLookX`, `eyeLookY`), lashes & warm catchlights
// - Animated flaring nostrils & puffing cheeks on inhale/bray/chew
// - Plush rounded donkey ears with darker rim shading and warm pink inner fold
// - `carrotNeon`: sleeker, cuter proportions & customizable orientation so it sits naturally in hand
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
const furGrain = (out: THREE.Color, x: number, y: number, z: number) =>
  out.multiplyScalar(0.93 + noise(x * 11, y * 7, z * 11) * 0.14 + noise(x * 26, y * 16, z * 26) * 0.06 - 0.03);

const COAT = "#8e7d71", COAT_DARK = "#584b42", DORSAL = "#302723", BELLY = "#d4c9ba", MUZZLE = "#dfd2c0", BLUSH = "#d49f96";

const bodySdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 2.55, 0.55], [0.78, 0.85, 0.86]);
  d = smin(d, ell(x, y, z, [0, 2.5, -0.15], [0.88, 0.88, 1.08]), 0.36);
  d = smin(d, ell(x, y, z, [0, 2.66, -0.96], [0.76, 0.8, 0.78]), 0.32);
  d = smin(d, ell(ax, y, z, [0.42, 2.38, 0.62], [0.4, 0.52, 0.44]), 0.2);
  d = smin(d, ell(ax, y, z, [0.42, 2.4, -0.98], [0.4, 0.52, 0.46]), 0.2);
  return d;
};

const bodyColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(2.65, 3.35, y) * 0.6);
  const dapple = step01(0.45, 0.72, noise(x * 2.5 + 3, y * 2.5, z * 2.5));
  out.lerp(C("#ad9d90"), dapple * 0.3);
  const dorsal = (1 - step01(0.06, 0.2, Math.abs(x))) * step01(2.85, 3.28, y);
  const cross = (1 - step01(0.09, 0.26, Math.abs(z - 0.55))) * step01(2.5, 3.05, y);
  out.lerp(C(DORSAL), Math.max(dorsal, cross) * 0.78);
  const wob = (noise(x * 8, y * 8, z * 8) - 0.5) * 0.14;
  const under = (1 - step01(1.85, 2.25, y + wob)) * (1 - step01(0.45, 0.74, Math.abs(x)));
  return furGrain(out.lerp(C(BELLY), under), x, y, z);
};

const neckSdf: Sdf = (x, y, z) => {
  let d = capsule(x, y, z, [0, -0.1, -0.05], [0, 1.08, 0.48], 0.58, 0.43);
  d = smin(d, ell(x, y, z, [0, 0.2, 0.18], [0.52, 0.56, 0.52]), 0.22);
  return d;
};
const neckColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(-0.1, 0.2, -z) * 0.38);
  const throat = step01(0.32, 0.65, z) * (1 - step01(0.22, 0.44, Math.abs(x)));
  return furGrain(out.lerp(C(BELLY), throat * 0.78), x, y, z);
};

// Cuter, rounder Pixar-style donkey head with fuller cheeks & soft snout
const headSdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.4, 0.04], [0.54, 0.52, 0.54]); // fuller cranium
  d = smin(d, ell(ax, y, z, [0.28, 0.18, 0.2], [0.32, 0.28, 0.34]), 0.18); // soft fuzzy cheeks
  d = smin(d, capsule(x, y, z, [0, 0.24, 0.26], [0, 0.1, 1.06], 0.36, 0.28), 0.18); // snout bridge
  d = smin(d, ell(x, y, z, [0, 0.1, 1.12], [0.37, 0.24, 0.31]), 0.14); // soft rounded upper muzzle
  d = smin(d, ell(ax, y, z, [0.24, 0.64, 0.3], [0.17, 0.11, 0.17]), 0.1); // expressive brow ridge
  return d;
};

const headColor: ColorAt = (x, y, z, out) => {
  out.copy(C(COAT)).lerp(C(COAT_DARK), step01(0.58, 0.88, y) * 0.42);
  const wob = (noise(x * 9, y * 9, z * 9) - 0.5) * 0.08;
  // velvety pale cream muzzle
  const muz = step01(0.6, 0.9, z + wob) * (1 - step01(0.36, 0.52, y));
  out.lerp(C(MUZZLE), muz);
  // subtle warm rosy-pink tint at nose tip
  const noseBlush = step01(1.16, 1.38, z) * (1 - step01(0.24, 0.38, Math.abs(x))) * (1 - step01(0.22, 0.36, y));
  out.lerp(C(BLUSH), noseBlush * 0.55);
  // bright pale rings around eyes for adorable readability
  const eyeRing = 1 - step01(0.18, 0.33, Math.hypot(Math.abs(x) - 0.32, y - 0.45, z - 0.46));
  out.lerp(C(MUZZLE), eyeRing * 0.72);
  return furGrain(out, x, y, z);
};

const irisTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  const blot = (x: number, y: number, rx: number, ry: number, col: string) => {
    g.fillStyle = col;
    g.beginPath();
    g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    g.fill();
  };
  g.fillStyle = "#fffaf2";
  g.fillRect(0, 0, 512, 256);
  // outer dark limbal ring + warm golden-amber iris
  blot(128, 128, 72, 76, "#201007");
  blot(128, 128, 63, 67, "#6e3c16");
  blot(128, 134, 51, 52, "#9c5e24");
  blot(128, 140, 38, 32, "#c27d32");
  // cute dark pupil
  blot(128, 128, 34, 28, "#0e0806");
  // lively dual Pixar specular catchlights
  blot(104, 102, 18, 19, "#ffffff");
  blot(152, 148, 9, 9, "#fff6e5");
  return toTexture(canvas);
};

const GEO: { body?: THREE.BufferGeometry; neck?: THREE.BufferGeometry; head?: THREE.BufferGeometry; iris?: THREE.Texture } = {};

type FacePreset = { lid: number; browY: number; browIn: number; eye: number; earRoll: number };
const FACES: Record<string, FacePreset> = {
  curious: { lid: 0.06, browY: 0.05, browIn: 8, eye: 1.06, earRoll: 0.06 },
  bray: { lid: 0.0, browY: 0.13, browIn: 16, eye: 1.18, earRoll: -0.28 },
  excited: { lid: 0.0, browY: 0.14, browIn: 10, eye: 1.2, earRoll: 0.16 },
  happy: { lid: 0.24, browY: 0.09, browIn: 4, eye: 1.08, earRoll: 0.42 },
  derpy: { lid: 0.3, browY: 0.1, browIn: -10, eye: 1.14, earRoll: 0.56 },
};

const buildCuteCarrotMesh = () => {
  const g = new THREE.Group();
  const cTex = (() => {
    const { canvas, ctx } = makeCanvas(256, 256);
    const r = rng(1731);
    const gr = ctx.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, "#ff912b");
    gr.addColorStop(0.5, "#f27216");
    gr.addColorStop(1, "#d9560b");
    ctx.fillStyle = gr;
    ctx.fillRect(0, 0, 256, 256);
    for (let y = 18; y < 248; y += 20) {
      ctx.strokeStyle = "rgba(155,48,6,0.38)";
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      const x0 = r() * 45;
      ctx.moveTo(x0, y);
      ctx.lineTo(x0 + 80 + r() * 90, y + (r() - 0.5) * 4);
      ctx.stroke();
    }
    return toTexture(canvas);
  })();
  const orange = new THREE.MeshStandardMaterial({ map: cTex, roughness: 0.36, emissive: "#4d1802", emissiveIntensity: 0.14 });
  const leafDark = new THREE.MeshStandardMaterial({ color: "#36942a", roughness: 0.46, emissive: "#0c2808", emissiveIntensity: 0.16, side: THREE.DoubleSide });
  const leafBright = new THREE.MeshStandardMaterial({ color: "#58bf42", roughness: 0.44, emissive: "#14340a", emissiveIntensity: 0.18, side: THREE.DoubleSide });

  // Sleek, cute tapered carrot (~1.15 tall)
  const pts: [number, number][] = [
    [0.015, -0.58],
    [0.075, -0.4],
    [0.145, -0.1],
    [0.2, 0.2],
    [0.21, 0.44],
    [0.14, 0.55],
    [0.01, 0.58],
  ];
  const rootGeo = new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), 22);
  const body = new THREE.Mesh(rootGeo, orange);
  body.castShadow = true;
  g.add(body);

  // Cute lush leafy crown
  for (let i = 0; i < 7; i++) {
    const ang = (i / 7) * Math.PI * 2;
    const mat = i % 2 === 0 ? leafBright : leafDark;
    const tilt = 0.25 + (i % 3) * 0.14;
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.028, 0.42, 6), mat);
    stem.position.set(Math.cos(ang) * 0.055, 0.72, Math.sin(ang) * 0.055);
    stem.rotation.set(Math.sin(ang) * tilt, 0, -Math.cos(ang) * tilt);
    g.add(stem);
    const blade = new THREE.Mesh(new THREE.SphereGeometry(0.105, 8, 6), mat);
    blade.scale.set(0.68, 1.85, 0.25);
    blade.position.set(Math.cos(ang) * 0.15, 0.92, Math.sin(ang) * 0.15);
    blade.rotation.set(Math.sin(ang) * (tilt + 0.18), ang, -Math.cos(ang) * (tilt + 0.18));
    g.add(blade);
  }
  return g;
};

export const buildDonkeyNeon = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const bodyPivot = new THREE.Group();
  bodyPivot.position.set(0, 2.35, 0);
  root.add(bodyPivot);
  const body = new THREE.Group();
  body.position.set(0, -2.35, 0);
  bodyPivot.add(body);

  const std = (color: string, rough = 0.54, glow = 0.1) =>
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

  const bodyMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.64, emissive: "#241d18", emissiveIntensity: 0.08 });
  const coatMat = std(COAT, 0.64, 0.07);
  const darkMat = std("#2c231e", 0.55, 0.05);
  const hoofMat = std("#241e1b", 0.42, 0.03);
  const innerEarMat = std("#dfb0a4", 0.62, 0.12);
  const lidMat = std(COAT, 0.58, 0.14);
  const browMat = std("#2d241f", 0.48, 0.06);
  const mouthInMat = std("#581822", 0.68, 0.06);
  const tongueMat = std("#e87d8e", 0.42, 0.14);
  const toothMat = std("#faf6ec", 0.32, 0.12);

  GEO.body ??= meshSdf(bodySdf, bodyColor, [-1.05, 1.5, -1.95], [1.05, 3.6, 1.65], 0.042);
  GEO.neck ??= meshSdf(neckSdf, neckColor, [-0.75, -0.35, -0.75], [0.75, 1.45, 0.95], 0.04);
  GEO.head ??= meshSdf(headSdf, headColor, [-0.75, -0.25, -0.65], [0.75, 0.98, 1.54], 0.034);
  GEO.iris ??= irisTex();

  const torsoMesh = add(body, GEO.body, bodyMat);

  // ---- Neck & Fluffy Sculpted Mane ----
  const neckPivot = new THREE.Group();
  neckPivot.position.set(0, 2.75, 1.02);
  body.add(neckPivot);
  add(neckPivot, GEO.neck, bodyMat);

  for (let i = 0; i < 12; i++) {
    const t = i / 11;
    const tuft = add(neckPivot, ball(0.18), darkMat, 0, 0.04 + t * 1.05, -0.44 + t * 0.36);
    tuft.scale.set(0.7, 1.45, 1.5);
    tuft.rotation.x = -0.52;
  }

  // ---- Head, Cute Forelock Tuft, Flaring Nostrils, Puffing Cheeks, Jaw, Eyes, Plush Ears ----
  const headPivot = new THREE.Group();
  headPivot.position.set(0, 1.08, 0.48);
  neckPivot.add(headPivot);
  add(headPivot, GEO.head, bodyMat);

  // Adorable shaggy forelock bangs flopping on forehead between the ears!
  for (const [fx, fy, fz, sx, sy, sz, rx, rz] of [
    [0.0, 0.86, 0.24, 0.22, 0.24, 0.34, 0.45, 0.05],
    [-0.14, 0.82, 0.3, 0.16, 0.2, 0.28, 0.58, 0.28],
    [0.14, 0.81, 0.31, 0.15, 0.19, 0.26, 0.62, -0.3],
    [0.02, 0.78, 0.42, 0.14, 0.14, 0.24, 0.78, -0.12],
  ] as const) {
    const lock = add(headPivot, ball(1), darkMat, fx, fy, fz);
    lock.scale.set(sx, sy, sz);
    lock.rotation.set(rx, 0, rz);
  }

  // Animated flaring nostrils
  const nostrils: THREE.Mesh[] = [];
  for (const s of [-1, 1]) {
    const n = add(headPivot, ball(0.072), darkMat, s * 0.16, 0.16, 1.34);
    n.scale.set(0.85, 1.2, 0.72);
    nostrils.push(n);
  }

  // Subtle inflatable cheeks (swell on inhale & happy chew!)
  const cheeks: THREE.Mesh[] = [];
  const cheekMat = std(MUZZLE, 0.66, 0.06);
  for (const s of [-1, 1]) {
    const ck = add(headPivot, ball(0.24), cheekMat, s * 0.32, 0.14, 0.62);
    ck.scale.set(0.75, 0.82, 1.05);
    cheeks.push(ck);
  }

  const upperMouth = add(headPivot, new THREE.SphereGeometry(0.26, 14, 10), mouthInMat, 0, -0.02, 0.85);
  upperMouth.scale.set(1.0, 0.26, 1.55);
  for (let i = -1; i <= 1; i++) add(headPivot, new THREE.BoxGeometry(0.09, 0.095, 0.06), toothMat, i * 0.095, -0.05, 1.18);

  // Articulated lower jaw
  const jawPivot = new THREE.Group();
  jawPivot.position.set(0, 0.03, 0.28);
  headPivot.add(jawPivot);
  const jawMesh = add(jawPivot, new THREE.CapsuleGeometry(0.22, 0.7, 8, 14), std(MUZZLE, 0.64, 0.06), 0, -0.09, 0.56);
  jawMesh.rotation.x = Math.PI / 2;
  jawMesh.scale.set(1.06, 1.0, 0.74);
  const tongue = add(jawPivot, ball(0.16), tongueMat, 0, -0.02, 0.64);
  tongue.scale.set(0.88, 0.36, 1.7);
  for (let i = -1; i <= 1; i++) add(jawPivot, new THREE.BoxGeometry(0.085, 0.09, 0.06), toothMat, i * 0.09, 0.01, 0.9);

  // Optional half-carrot sticking cheerfully out of mouth!
  if (p.carrotInMouth) {
    const mc = buildCuteCarrotMesh();
    mc.scale.setScalar(0.62);
    mc.position.set(0.32, -0.01, 1.02);
    mc.rotation.set(0.2, 0.0, -1.68);
    jawPivot.add(mc);
  }

  // Glossy Pixar eyes with pupil-look + lids + cute curved brows
  const irisMat = new THREE.MeshStandardMaterial({ map: GEO.iris, roughness: 0.08, emissive: "#ffffff", emissiveIntensity: 0.08 });
  irisMat.emissiveMap = irisMat.map;
  const eyes: THREE.Group[] = [];
  const balls: THREE.Mesh[] = [];
  const lids: THREE.Group[] = [];
  const brows: THREE.Mesh[] = [];
  for (const s of [-1, 1]) {
    const ep = onFront(headSdf, s * 0.31, 0.45, 0.0, 1.54);
    const eye = new THREE.Group();
    eye.position.set(ep.x, ep.y, ep.z - 0.045);
    eye.rotation.y = s * 0.25;
    headPivot.add(eye);
    eyes.push(eye);
    const eb = add(eye, ball(0.162), irisMat);
    balls.push(eb);

    const hinge = new THREE.Group();
    eye.add(hinge);
    lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.174, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    add(hinge, new THREE.TorusGeometry(0.17, 0.016, 6, 28), darkMat).rotation.x = Math.PI / 2;
    const under = add(eye, new THREE.TorusGeometry(0.166, 0.022, 6, 20, Math.PI), lidMat, 0, 0, 0.03);
    under.rotation.z = Math.PI;

    const brow = add(headPivot, new THREE.CapsuleGeometry(0.036, 0.2, 4, 10), browMat, s * 0.3, 0.67, ep.z + 0.04);
    brow.rotation.z = Math.PI / 2;
    brows.push(brow);
  }

  // Plush rounded donkey ears with dark tips & warm pink inner folds
  const leaf = (h: number, w: number) =>
    new THREE.LatheGeometry(
      Array.from({ length: 18 }, (_, i) => {
        const t = i / 17;
        return new THREE.Vector2(Math.max(0.001, w * Math.pow(1 - Math.pow(t, 2.0), 0.72) * (0.82 + 0.48 * Math.sin(Math.PI * Math.min(1, t * 1.45)))), t * h);
      }),
      22,
    );
  const ears: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const ear = new THREE.Group();
    ear.position.set(s * 0.32, 0.74, -0.05);
    headPivot.add(ear);
    ears.push(ear);
    const outer = add(ear, leaf(1.26, 0.27), coatMat, 0, -0.08, 0);
    outer.scale.z = 0.42;
    const inner = add(ear, leaf(0.95, 0.16), innerEarMat, 0, 0.05, 0.06);
    inner.scale.z = 0.18;
    const tip = add(ear, ball(0.11), darkMat, 0, 1.12, 0);
    tip.scale.set(1.05, 1.45, 0.45);
  }

  // ---- Tail ----
  const tailPivot = new THREE.Group();
  tailPivot.position.set(0, 2.78, -1.68);
  body.add(tailPivot);
  add(tailPivot, new THREE.CylinderGeometry(0.075, 0.05, 1.28, 10), coatMat, 0, -0.64, -0.05).rotation.x = -0.14;
  const tailTuft = add(tailPivot, ball(0.17), darkMat, 0, -1.3, -0.15);
  tailTuft.scale.set(0.8, 1.7, 0.8);

  // ---- 4 Jointed Legs ----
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
      upper: seg(front ? 0.25 : 0.29, 0.165, coatMat),
      lower: seg(0.165, 0.13, coatMat),
      hoof: add(body, new THREE.CylinderGeometry(0.16, 0.19, 0.24, 14), hoofMat),
    };
  });

  const keys: PosKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0], yaw: 0 }];
  const scale = (p.scale as number) ?? 1;

  return {
    object: root,
    update: (f) => {
      const [ka, kb, u] = span(keys, f);
      const mix = (x: number, y: number) => x + (y - x) * u;
      root.position.set(mix(ka.pos[0], kb.pos[0]), mix(ka.pos[1], kb.pos[1]), mix(ka.pos[2], kb.pos[2]));
      const yaw = mix(ka.yaw ?? 0, kb.yaw ?? ka.yaw ?? 0);
      const pitch = mix(ka.pitch ?? 0, kb.pitch ?? ka.pitch ?? 0);
      root.rotation.y = THREE.MathUtils.degToRad(yaw);
      root.scale.setScalar(scale);

      const gallopVal = typeof p.gallop === "boolean" ? (p.gallop ? 1 : 0) : numAt(p.gallop, f, 0);
      const chewOn = Boolean(p.chew);
      const jawOpen = chewOn ? 0.15 + 0.24 * (0.5 + 0.5 * Math.sin(f * 0.48)) : numAt(p.jawKeys, f, 0);
      const puff = numAt(p.chestPuffKeys, f, 0);

      // lively breathing + galloping bounce
      const breath = Math.sin(f * 0.12) * 0.02;
      const gPhase = f * 0.44;
      bodyPivot.position.y = 2.35 + gallopVal * (Math.abs(Math.sin(gPhase)) * 0.26);
      bodyPivot.rotation.x = THREE.MathUtils.degToRad(pitch) + gallopVal * Math.sin(gPhase) * 0.15;
      torsoMesh.scale.set(1 + puff * 0.18 + breath, 1 + puff * 0.12 + breath, 1 + puff * 0.09);

      // neck & head
      const neckPitch = numAt(p.neckPitchKeys, f, 0) + gallopVal * Math.sin(gPhase + 0.6) * 9;
      neckPivot.rotation.x = THREE.MathUtils.degToRad(neckPitch);
      headPivot.rotation.y = THREE.MathUtils.degToRad(numAt(p.headYawKeys, f, 0));
      headPivot.rotation.x = THREE.MathUtils.degToRad(numAt(p.headPitchKeys, f, 0) - neckPitch * 0.34 + (chewOn ? Math.sin(f * 0.48) * 5 : 0));

      // jaw, tongue, cheeks, nostrils
      jawPivot.rotation.x = jawOpen * 0.74;
      tongue.scale.y = 0.36 + jawOpen * 0.38;
      const cheekSwell = 1.0 + puff * 0.42 + (chewOn ? 0.18 * (0.5 + 0.5 * Math.cos(f * 0.48)) : 0);
      cheeks.forEach((ck) => ck.scale.set(0.75 * cheekSwell, 0.82 * cheekSwell, 1.05));
      const nFlare = 1.0 + puff * 0.48 + jawOpen * 0.25;
      nostrils.forEach((n) => n.scale.set(0.85 * nFlare, 1.2 * nFlare, 0.72));

      // face preset + eye pupil tracking
      let faceId = typeof p.face === "string" ? p.face : "curious";
      if (Array.isArray(p.face)) {
        for (const k of p.face) if (f >= k.f) faceId = k.v;
      }
      const F = FACES[faceId] ?? FACES.curious;
      const earMod = numAt(p.earKeys, f, 0);
      const lookX = numAt(p.eyeLookX, f, 0);
      const lookY = numAt(p.eyeLookY, f, 0);

      eyes.forEach((e) => e.scale.setScalar(F.eye));
      balls.forEach((b) => {
        b.rotation.y = THREE.MathUtils.degToRad(lookX);
        b.rotation.x = THREE.MathUtils.degToRad(lookY);
      });
      lids.forEach((l) => (l.rotation.x = -Math.PI * 0.48 * (1 - F.lid)));
      brows.forEach((b, i) => {
        const s = i ? 1 : -1;
        b.position.y = 0.67 + F.browY;
        b.rotation.z = Math.PI / 2 + THREE.MathUtils.degToRad(s * F.browIn);
      });
      ears.forEach((ear, i) => {
        const s = i ? 1 : -1;
        const wiggle = chewOn ? Math.sin(f * 0.38 + i * 1.1) * 0.18 : gallopVal * Math.sin(gPhase + i * 0.65) * 0.25 + Math.sin(f * 0.15 + i) * 0.04;
        ear.rotation.z = -s * (0.26 + F.earRoll + earMod * 0.36 + wiggle);
        ear.rotation.x = -0.14 + jawOpen * 0.24;
      });

      tailPivot.rotation.x = 0.18 + gallopVal * 0.38 + Math.sin(f * 0.24) * 0.16;
      tailPivot.rotation.z = Math.sin(f * 0.18) * 0.25;

      const kick = numAt(p.kickKeys, f, 0);
      legs.forEach((L, idx) => {
        const hip = new THREE.Vector3(L.sx * 0.42, 2.22, L.front ? 0.64 : -0.94);
        const phaseOff = [0, 0.9, Math.PI, Math.PI + 0.9][idx];
        const sw = gallopVal * Math.sin(gPhase + phaseOff);
        const lift = gallopVal * Math.max(0, Math.cos(gPhase + phaseOff));
        const frontKick = L.front ? kick : 0;

        const knee = new THREE.Vector3(
          L.sx * 0.45,
          1.12 + lift * 0.52 + frontKick * 0.95,
          (L.front ? 0.72 : -0.92) + sw * 0.58 + frontKick * 0.85,
        );
        const ankle = new THREE.Vector3(
          L.sx * 0.44,
          0.18 + lift * 0.58 + frontKick * 1.15,
          (L.front ? 0.78 : -0.95) + sw * 0.94 - lift * 0.22 + frontKick * 1.45,
        );
        L.upper(hip, knee);
        L.lower(knee, ankle);
        L.hoof.position.set(ankle.x, Math.max(0.14, ankle.y - 0.06), ankle.z);
        L.hoof.rotation.x = frontKick * -0.5;
      });
    },
  };
};

/** `carrotNeon`: sleeker cute carrot naturally held in hand (`handOf` + `hands: "L"|"R"`), custom rot & scale */
export const buildCarrotNeon = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const carrot = buildCuteCarrotMesh();
  const scale = (p.scale as number) ?? 0.76;
  carrot.scale.setScalar(scale);
  const rot = (p.rot ?? [18, 0, -28]) as P3;
  carrot.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
  root.add(carrot);

  const offset = (p.offset ?? [0, 0.08, 0.04]) as P3;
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
