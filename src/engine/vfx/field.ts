// funny-remix field fails: the crooked stick he vaults with, the tree it grows into, and the giant sand ball that
// picks up people, benches, cones and a goal. All pure functions of the frame.
import * as THREE from "three";
import { evalTrack } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeGoal } from "../sets/sportsField";
import type { Vfx } from "./index";

type Key = { f: number; ease?: string } & Record<string, any>;
/** one numeric channel of a key list; a key without it keeps the last value */
const ch = (keys: Key[], name: string, f: number, def = 0): number => {
  let last = keys.find((k) => k[name] !== undefined)?.[name] ?? def;
  return evalTrack(keys.map((k) => ({ f: k.f, v: (last = k[name] ?? last), ease: k.ease ?? "linear" })) as never, f);
};
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m;
};
const UP = new THREE.Vector3(0, 1, 0);
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
const tube = (p: THREE.Object3D, pts: THREE.Vector3[], r0: number, r1: number, mat: THREE.Material, seg = 24, sides = 9) => {
  const curve = new THREE.CatmullRomCurve3(pts), g = new THREE.TubeGeometry(curve, seg, 1, sides, false), pos = g.getAttribute("position"), c = new THREE.Vector3(), v = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) {
    curve.getPointAt(i / seg, c);
    const r = r0 + (r1 - r0) * (i / seg);
    for (let k = 0; k <= sides; k++) { const n = i * (sides + 1) + k; v.fromBufferAttribute(pos, n).sub(c).multiplyScalar(r).add(c); pos.setXYZ(n, v.x, v.y, v.z); }
  }
  g.computeVertexNormals();
  return mesh(p, g, mat);
};
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

const barkTex = () => {
  const { canvas, ctx: g } = makeCanvas(256, 512), r = rng(1301);
  g.fillStyle = "#8a5a34"; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 190; i++) { const x = r() * 256, y = r() * 512; g.strokeStyle = r() < 0.6 ? "rgba(50,28,12,0.55)" : "rgba(200,150,100,0.4)"; g.lineWidth = 2 + r() * 5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r() * 8 - 4, y + 20 + r() * 80); g.stroke(); }
  const t = toTexture(canvas); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
};

/* ---------------------------------------------------------------- the crooked stick */
const STICK_LEN = 8;
const STICK_PTS = [V(0, 0, 0), V(0.16, 1.6, 0), V(-0.14, 3.3, 0.06), V(0.1, 5, -0.04), V(-0.22, 6.5, 0), V(0.14, STICK_LEN, 0)];
const makeStick = (mat: THREE.Material) => {
  const g = new THREE.Group();
  tube(g, STICK_PTS, 0.2, 0.12, mat, 40, 10);
  tube(g, [V(-0.1, 3.3, 0.06), V(-0.55, 3.75, 0.1), V(-0.7, 4.2, 0.1)], 0.09, 0.03, mat, 10, 7);
  tube(g, [V(0.1, 5, -0.04), V(0.5, 5.3, 0), V(0.6, 5.7, 0)], 0.08, 0.03, mat, 10, 7);
  mesh(g, new THREE.SphereGeometry(0.21, 10, 8), mat);
  return g;
};
/** `crookedStick`: held in the hands of an actor (userData.hands) pointing along `dir`; `grip` = how far along the
 *  stick the hands are; `lift` shifts it from the middle of the hands. Without hands it lies at `pos`. */
export const buildCrookedStick = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), bark = barkTex();
  bark.repeat.set(1, 5);
  const stick = makeStick(std({ map: bark, roughness: 0.9, emissive: "#3a2210", emissiveIntensity: 0.3 }));
  root.add(stick);
  const keys: Key[] = p.keys ?? [{ f: 0 }];
  const update = (f: number) => {
    root.visible = f >= (p.from ?? 0) && f <= (p.to ?? 1e9);
    const dir = V(ch(keys, "dx", f, 1), ch(keys, "dy", f, 0), ch(keys, "dz", f, 0)).normalize(), grip = ch(keys, "grip", f, 4);
    const hands: THREE.Vector3[] | undefined = root.userData.hands;
    const at = hands ? hands[0].clone().add(hands[hands.length - 1]).multiplyScalar(0.5) : V(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
    at.x += ch(keys, "side", f, 0); at.y += ch(keys, "lift", f, 0); at.z += ch(keys, "fwd", f, 0);
    stick.position.copy(at).addScaledVector(dir, -grip);
    stick.quaternion.setFromUnitVectors(UP, dir);
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- the tree it grows into */
/** `stickTree`: keys [{f, h (height of the trunk), r (trunk radius), leaves 0..1 on the stick, roots 0..1,
 *  crown 0..1, spire (length of the thin tip above the crown)}]. Anchor `treeTop` = the end of the thin tip. */
export const buildStickTree = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(); root.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  const keys: Key[] = p.keys ?? [{ f: 0, h: 60, r: 3.6, leaves: 1, roots: 1, crown: 1, spire: 6 }];
  const bark = barkTex(); bark.repeat.set(4, 7);
  const wood = std({ map: bark, roughness: 0.95, emissive: "#30180a", emissiveIntensity: 0.3 });
  const thin = barkTex(); thin.repeat.set(1, 4);
  const stickMat = std({ map: thin, roughness: 0.9, emissive: "#3a2210", emissiveIntensity: 0.3 });
  const stick = makeStick(stickMat); root.add(stick);
  const greens = ["#3fa02e", "#56b83a", "#2f8428", "#72cc46"].map((c) => std({ color: c, roughness: 0.9, flatShading: true, emissive: c, emissiveIntensity: 0.16 }));
  const r = rng(1310);

  // leaves popping on the bare stick (the visible cause)
  const leafGeo = new THREE.SphereGeometry(1, 8, 6); leafGeo.scale(0.5, 0.08, 0.26); leafGeo.translate(0.5, 0, 0);
  const sprigs = Array.from({ length: 16 }, (_, i) => {
    const u = 0.22 + (i / 16) * 0.78, g = new THREE.Group(), side = i % 2 ? 1 : -1;
    const at = new THREE.CatmullRomCurve3(STICK_PTS).getPointAt(Math.min(1, u));
    g.position.copy(at);
    for (const [a, b] of [[0.55, 0.2], [-0.2, -0.45]]) { const l = mesh(g, leafGeo, greens[(i + (a > 0 ? 1 : 3)) % 4]); l.rotation.set(b, side > 0 ? a : Math.PI - a, 0.45); }
    root.add(g);
    return { g, when: (i * 0.6180339) % 1 };
  });

  // the trunk: a lumpy unit cylinder, stretched to height h and radius r, with a flared foot
  const tg = new THREE.CylinderGeometry(0.6, 1, 1, 18, 26, true), tp = tg.getAttribute("position"), v = new THREE.Vector3();
  for (let i = 0; i < tp.count; i++) {
    v.fromBufferAttribute(tp, i);
    const u = v.y + 0.5, a = Math.atan2(v.z, v.x), k = 1 + 0.16 * Math.sin(a * 5 + u * 9) + 0.7 * Math.pow(Math.max(0, 1 - u * 9), 2);
    tp.setXYZ(i, v.x * k + Math.sin(u * 7) * 0.12, v.y + 0.5, v.z * k);
  }
  tg.computeVertexNormals();
  const trunk = mesh(root, tg, wood);

  const branches = Array.from({ length: 9 }, (_, i) => {
    const a = i * 2.4, g = new THREE.Group(), dx = Math.cos(a), dz = Math.sin(a) * 0.7 - 0.25;
    tube(g, [V(0, 0, 0), V(dx * 3.4, 0.8 + r(), dz * 3.4), V(dx * 6.4, 2.6 + r() * 2, dz * 6.4)], 0.9, 0.22, wood, 16, 8);
    for (let k = 0; k < 4; k++) { const b = mesh(g, new THREE.IcosahedronGeometry(1, 1), greens[(i + k) % 4], dx * (5.4 + r() * 2.2), 3 + r() * 2.4, dz * (5.4 + r() * 2.2)); b.scale.set(2.3 + r(), 1.6 + r() * 0.6, 2.2 + r()); }
    root.add(g);
    return { g, at: 0.36 + (i / 9) * 0.56 };
  });
  // the crown: a big rounded head of leaf clumps, pushed back so the hero's face stays clear
  const crownG = new THREE.Group(); root.add(crownG);
  for (let i = 0; i < 90; i++) {
    const a = r() * 6.283, b = Math.acos(2 * r() - 1), rad = 0.55 + r() * 0.45;
    const x = Math.sin(b) * Math.cos(a) * 11 * rad, y = Math.cos(b) * 4.6 * rad, z = Math.sin(b) * Math.sin(a) * 8 * rad - 3;
    const c = mesh(crownG, new THREE.IcosahedronGeometry(1, 1), greens[Math.floor(r() * 4)], x, y, z);
    c.scale.setScalar(1.5 + r() * 1.5); c.rotation.set(r() * 3, r() * 3, r() * 3);
    if (z > 1.5 && y > 0.5) c.position.z = 1.5 - r() * 2;
  }
  // red apples in the crown: the thing kids spot
  const apple = std({ color: "#e5322c", roughness: 0.35, emissive: "#5a0c08", emissiveIntensity: 0.6 });
  for (let i = 0; i < 16; i++) { const a = r() * 3.14, y = (r() - 0.5) * 6; mesh(crownG, new THREE.SphereGeometry(0.62, 12, 10), apple, Math.cos(a) * (6 + r() * 4), y - 1, 2.6 + r() * 2.4); }

  // the thin tip he clings to, with a few leaves
  const spire = new THREE.Group(); root.add(spire);
  tube(spire, [V(0, 0, 0), V(0.2, 0.3, 0), V(-0.14, 0.62, 0), V(0.06, 1, 0)], 1, 0.62, stickMat, 20, 10);
  const tipLeaves = new THREE.Group(); root.add(tipLeaves);
  for (let i = 0; i < 10; i++) { const l = mesh(tipLeaves, leafGeo, greens[i % 4]); l.position.set(0, -r() * 1.1, -0.2); l.rotation.set((r() - 0.5) * 0.8, i * 2.1, 0.3 + r() * 0.5); l.scale.setScalar(1.2); }
  const top = new THREE.Object3D(); top.name = "treeTop"; root.add(top);

  // roots crawling out, the grass cracking and clods thrown up
  const soil = std({ color: "#4a3018", roughness: 1, flatShading: true }), crack = new THREE.MeshBasicMaterial({ color: "#160c04" });
  const roots = Array.from({ length: 9 }, (_, i) => {
    const a = i * 0.698 + 0.3, g = new THREE.Group(), L = 5 + r() * 4, bend = (r() - 0.5) * 2;
    tube(g, [V(0, 0.5, 0), V(L * 0.3, 0.55, bend * 0.5), V(L * 0.62, 0.12, bend), V(L, -0.1, bend * 0.4)], 0.55, 0.05, wood, 18, 8);
    g.rotation.y = a; root.add(g);
    const c = new THREE.Group(); c.rotation.y = a + 0.28; root.add(c);
    let x = 0.3, z = 0;
    for (let k = 0; k < 5; k++) { const nx = x + 0.9 + r() * 0.5, nz = z + (r() - 0.5) * 1.1, s = mesh(c, new THREE.BoxGeometry(Math.hypot(nx - x, nz - z), 0.03, 0.22 - k * 0.035), crack, (x + nx) / 2, 0.06, (z + nz) / 2); s.rotation.y = -Math.atan2(nz - z, nx - x); x = nx; z = nz; }
    return { g, c };
  });
  const clods = Array.from({ length: 40 }, () => { const m = mesh(root, new THREE.IcosahedronGeometry(1, 0), soil); const a = r() * 6.283, d = 0.4 + r() * 4.5, s = 0.14 + r() * 0.34; m.position.set(Math.cos(a) * d, s * 0.4, Math.sin(a) * d * 0.7); return { m, s, when: r() }; });

  const update = (f: number) => {
    const h = ch(keys, "h", f, STICK_LEN), rad = ch(keys, "r", f, 0.16), leaves = ch(keys, "leaves", f, 0), rt = ch(keys, "roots", f, 0), crown = ch(keys, "crown", f, 0), sp = ch(keys, "spire", f, 0);
    const big = rad > 0.24;
    root.visible = f >= (p.from ?? 0);
    stick.visible = !big; trunk.visible = big;
    trunk.scale.set(rad, h, rad);
    sprigs.forEach((s) => { s.g.visible = !big && leaves > s.when; s.g.scale.setScalar(Math.max(0.01, smooth((leaves - s.when) * 6))); });
    for (const b of branches) {
      const grow = smooth((crown * 1.3 - (b.at - 0.36) * 0.5)) * clamp01((rad - 0.3) / 2);
      b.g.visible = grow > 0.02; b.g.position.set(0, h * b.at, 0); b.g.scale.setScalar(Math.max(0.01, grow));
    }
    crownG.visible = crown > 0.02; crownG.position.set(0, h, 0); crownG.scale.setScalar(Math.max(0.01, smooth(crown)));
    spire.visible = sp > 0.05; spire.position.set(0, h, 0.6); spire.scale.set(0.34, Math.max(0.01, sp), 0.34);
    tipLeaves.visible = sp > 0.05; tipLeaves.position.set(0, h + sp, 0.6);
    top.position.set(0, big ? h + Math.max(0, sp - 1.6) : h, big ? 0.6 : 0); // the hero's perch, under the end of the tip
    roots.forEach(({ g, c }, i) => {
      const u = smooth(rt * 1.4 - (i % 3) * 0.2);
      g.visible = u > 0.02; const k = 0.35 + clamp01(rad / 3) * 0.9; g.scale.set(Math.max(0.01, u) * (0.6 + k * 0.6), k, k);
      c.visible = rt > 0.02; c.scale.set(Math.max(0.01, smooth(rt * 2)), 1, 1);
    });
    for (const k of clods) { const u = smooth((rt - k.when * 0.7) * 4); k.m.visible = u > 0.02; k.m.scale.setScalar(Math.max(0.001, k.s * u)); }
  };
  update(0);
  return { object: root, update, anchors: { treeTop: top } };
};

/* ---------------------------------------------------------------- the giant sand ball */
const sandBallTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 512), r = rng(1320);
  g.fillStyle = "#dcc9a2"; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 22000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,248,225,0.6)" : "rgba(140,105,60,0.4)"; g.fillRect(r() * 1024, r() * 512, 3 + r() * 5, 3 + r() * 5); }
  for (let i = 0; i < 60; i++) { g.fillStyle = r() < 0.5 ? "rgba(120,90,50,0.45)" : "rgba(90,140,50,0.55)"; g.beginPath(); g.ellipse(r() * 1024, r() * 512, 10 + r() * 34, 6 + r() * 18, r() * 3, 0, 7); g.fill(); }
  return toTexture(canvas);
};
const makeBench = () => {
  const g = new THREE.Group(), alu = std({ color: "#c2c8d2", roughness: 0.62, metalness: 0.2 }), dark = std({ color: "#6a7079", roughness: 0.65, metalness: 0.2 });
  for (let i = 0; i < 3; i++) mesh(g, new THREE.BoxGeometry(1.1, 0.34, 6.5), alu, i * 0.12, 0.5 + i * 0.5, i * 0.1);
  for (const z of [-2.6, 2.6]) mesh(g, new THREE.BoxGeometry(1.3, 0.5, 0.25), dark, 0, 0.22, z);
  return g;
};
const makeCone = () => {
  const g = new THREE.Group(), orange = std({ color: "#ff6a14", roughness: 0.55, emissive: "#5a2000", emissiveIntensity: 0.6 }), white = std({ color: "#f6f6f2", roughness: 0.6 });
  mesh(g, new THREE.BoxGeometry(1.2, 0.14, 1.2), orange, 0, 0.07, 0);
  mesh(g, new THREE.ConeGeometry(0.5, 1.7, 18), orange, 0, 0.95, 0);
  mesh(g, new THREE.CylinderGeometry(0.22, 0.31, 0.34, 18), white, 0, 0.92, 0);
  return g;
};
type Pick = { name?: string; make?: () => THREE.Group; home: [number, number, number]; homeYaw?: number; dir: [number, number, number]; out?: number; tilt?: number };
/** where each thing waits and where it ends up on the ball (dir is in the ball's own frame, before it turns) */
const PROPS: Pick[] = [
  { make: makeBench, home: [-46, 0, -1], dir: [0.78, 0.05, 0.62], out: 0.98 },
  { make: makeCone, home: [-42, 0, 1.6], dir: [-0.7, 0.2, 0.68], out: 1.0 },
  { make: makeCone, home: [-38, 0, -2.5], dir: [0.1, -0.6, 0.8], out: 1.0 },
  { make: makeBench, home: [-34, 0, -3], homeYaw: 0.5, dir: [-0.6, -0.55, 0.58], out: 0.96 },
  { make: makeCone, home: [-30, 0, 2], dir: [0.85, -0.15, 0.5], out: 1.0 },
  { make: () => makeGoal(9, 4.6, 2.6), home: [-20, 0, -1], homeYaw: -Math.PI / 2, dir: [-0.15, 0.25, 0.96], out: 0.9 },
];
/** people the ball swallows: anchor name -> where they stand, where they stick, how far out (their middle sits on it) */
const PEOPLE: Pick[] = [
  { name: "stuckJosh", home: [-33, 0, -5], dir: [-0.82, 0.3, 0.5], out: 0.95 },
  { name: "stuckKyle", home: [-26, 0, -5.5], dir: [0.8, 0.45, 0.4], out: 0.95 },
  { name: "stuckNana", home: [-18, 0, -5], dir: [0.2, -0.72, 0.66], out: 1.0 },
];
/** `sandBall`: keys [{f, x, r, roll (degrees), y (extra height)}]; `swallow` false = nothing is waiting to be picked up;
 *  `burstAt` = the frame it breaks apart. Anchors: `ballTop` (stays upright on top, for the hero) and stuckJosh,
 *  stuckKyle, stuckNana (their waiting spot until the ball reaches them, then on its skin, turning with it). */
export const buildSandBall = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const keys: Key[] = p.keys ?? [{ f: 0, x: -30, r: 3, roll: 0 }];
  const geo = new THREE.IcosahedronGeometry(1, 5), pos = geo.getAttribute("position"), v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); const k = 1 + 0.06 * Math.sin(v.x * 7 + v.y * 3) * Math.sin(v.y * 8 + v.z * 5) + 0.035 * Math.sin(v.z * 19 + v.x * 13) * Math.sin(v.y * 17); pos.setXYZ(i, v.x * k, v.y * k, v.z * k); }
  geo.computeVertexNormals();
  const tex = sandBallTex();
  const ball = mesh(root, geo, std({ map: tex, roughness: 1, emissive: "#4a3c20", emissiveIntensity: 0.18 }));
  const r = rng(1330);
  // lumps of turf and sand stuck to the skin
  const skin = new THREE.Group(); root.add(skin);
  const lumps = Array.from({ length: 34 }, (_, i) => {
    const d = V(r() - 0.5, r() - 0.5, r() - 0.5).normalize();
    const m = mesh(skin, new THREE.IcosahedronGeometry(1, 0), std({ color: i % 4 === 0 ? "#5a9a34" : i % 4 === 1 ? "#b99c6a" : "#e6d6b0", roughness: 1, flatShading: true }));
    return { m, d, s: 0.07 + r() * 0.1 };
  });
  const things = (p.swallow === false ? [] : PROPS).map((t) => { const g = t.make!(); root.add(g); return { t, g }; });
  const anchors: Record<string, THREE.Object3D> = {};
  const people = PEOPLE.map((t) => { const o = new THREE.Object3D(); o.name = t.name!; root.add(o); anchors[o.name] = o; return { t, o }; });
  const topA = new THREE.Object3D(); topA.name = "ballTop"; root.add(topA); anchors.ballTop = topA;
  const burst = Array.from({ length: 90 }, () => {
    const m = mesh(root, new THREE.IcosahedronGeometry(1, 0), std({ color: r() < 0.3 ? "#b99c6a" : "#e6d6b0", roughness: 1, flatShading: true }));
    return { m, d: V(r() - 0.5, r() * 0.8, r() - 0.35).normalize(), speed: 0.5 + r() * 1.1, s: 0.2 + r() * 0.6 };
  });
  const spin = new THREE.Quaternion(), Z = V(0, 0, 1);
  const update = (f: number) => {
    const x = ch(keys, "x", f), rad = ch(keys, "r", f, 3), roll = THREE.MathUtils.degToRad(ch(keys, "roll", f)), y = ch(keys, "y", f, 0);
    const t = p.burstAt === undefined ? -1 : f - p.burstAt, broken = t >= 0, shown = f >= (p.from ?? 0);
    const c = V(x, rad * 0.95 + y, 0);
    spin.setFromAxisAngle(Z, -roll);
    ball.visible = shown && !broken; ball.position.copy(c); ball.scale.setScalar(rad); ball.quaternion.copy(spin);
    skin.visible = shown && !broken; skin.position.copy(c); skin.quaternion.copy(spin);
    for (const l of lumps) { l.m.position.copy(l.d).multiplyScalar(rad); l.m.scale.setScalar(l.s * rad); }
    const picked = (home: number) => (shown ? smooth((x + rad * 0.9 - home) / 3.5) : 0);
    const place = (o: THREE.Object3D, t2: Pick, mid: number) => {
      const u = picked(t2.home[0]), d = V(...t2.dir).normalize().applyQuaternion(spin);
      const stuck = c.clone().addScaledVector(d, rad * (t2.out ?? 1));
      const home = V(t2.home[0], t2.home[1] + mid, t2.home[2]);
      o.position.copy(home).lerp(stuck, u);
      o.position.y += Math.sin(u * Math.PI) * 3;
      const q0 = new THREE.Quaternion().setFromAxisAngle(UP, t2.homeYaw ?? 0), q1 = new THREE.Quaternion().setFromUnitVectors(UP, d);
      o.quaternion.copy(q0).slerp(q1, u);
      if (broken && u > 0.5) { const s = t / 30; o.position.addScaledVector(d, s * 22); o.position.y = Math.max(mid, o.position.y + s * 10 - 30 * s * s); o.rotateZ(s * 7); }
    };
    for (const { t: t2, g } of things) place(g, t2, 0);
    for (const { t: t2, o } of people) place(o, t2, 2.7);
    topA.position.set(x, c.y + rad * 0.78, rad * 0.42);
    topA.rotation.z = 0;
    if (broken) { const s = t / 30; topA.position.x += s * 7; topA.position.y = Math.max(2.4, topA.position.y + s * 14 - 36 * s * s); topA.rotation.z = -s * 9; } // thrown off
    burst.forEach((b) => {
      b.m.visible = broken && t < 45;
      if (!b.m.visible) return;
      const s = t / 30;
      b.m.position.copy(c).addScaledVector(b.d, rad * 0.6 + s * 20 * b.speed);
      b.m.position.y = Math.max(b.s * 0.5, b.m.position.y - 24 * s * s);
      b.m.scale.setScalar(b.s); b.m.rotation.set(t * 0.2 * b.speed, t * 0.13, 0);
    });
  };
  update(0);
  return { object: root, update, anchors };
};

/** `sandBits`: little heaps of sand resting on someone: `at` = [[x, y, z, size], ...] */
export const buildSandBits = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), r = rng(1340), geo = new THREE.IcosahedronGeometry(1, 0);
  const mats = ["#ddc894", "#c9ac6e", "#e8d8aa"].map((c) => std({ color: c, roughness: 1, flatShading: true, emissive: c, emissiveIntensity: 0.14 }));
  for (const [x, y, z, s] of p.at as number[][])
    for (let i = 0; i < 14; i++) {
      const m = mesh(root, geo, mats[i % 3], x + (r() - 0.5) * s * 5, y + (r() - 0.5) * s * 0.8, z + (r() - 0.5) * s * 2);
      m.scale.set(s * (0.5 + r()), s * (0.3 + r() * 0.5), s * (0.5 + r()));
    }
  return { object: root, update: () => {} };
};

/** `shirtPull`: the back of his jersey caught on a branch: a stretched peak of cloth from his upper back up to the
 *  catch point (the effect's origin, normally the anchor `treeTop`), with a bent twig hooked through it.
 *  keys [{f, x, y, z (where the cloth leaves his back, from the origin), tight 0..1}] */
export const buildShirtPull = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), keys: Key[] = p.keys ?? [{ f: 0, x: 0, y: -3.2, z: 0.5, tight: 1 }];
  const cloth = std({ color: (p.color as string) ?? "#521179", roughness: 0.85, emissive: (p.color as string) ?? "#521179", emissiveIntensity: 0.22, side: THREE.DoubleSide });
  const peakG = new THREE.CylinderGeometry(0.16, 1, 1, 14, 6, true), pos = peakG.getAttribute("position"), v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { // pinched like pulled fabric, with creases
    v.fromBufferAttribute(pos, i);
    const u = v.y + 0.5, a = Math.atan2(v.z, v.x), k = (1 - 0.42 * Math.sin(u * Math.PI)) * (1 + 0.09 * Math.sin(a * 7) * u);
    pos.setXYZ(i, v.x * k, v.y, v.z * k * 0.8);
  }
  peakG.computeVertexNormals();
  const peak = mesh(root, peakG, cloth);
  const barkMap = barkTex(), wood = std({ map: barkMap, roughness: 0.9, emissive: "#3a2210", emissiveIntensity: 0.35 });
  const hook = new THREE.Group(); root.add(hook);
  tube(hook, [V(0, -0.5, -0.1), V(0, 0.35, 0), V(0, 0.55, 0.35), V(0, 0.15, 0.62), V(0, -0.3, 0.5)], 0.17, 0.07, wood, 24, 9);
  mesh(hook, new THREE.SphereGeometry(0.34, 12, 8), cloth, 0, -0.12, 0.05).scale.set(1, 0.8, 0.8); // the bunched knot on the twig
  const update = (f: number) => {
    const from = V(ch(keys, "x", f, 0), ch(keys, "y", f, -3.2), ch(keys, "z", f, 0.5)), tight = ch(keys, "tight", f, 1), len = from.length();
    root.visible = f >= (p.from ?? 0);
    const up = from.clone().negate().normalize(), wide = 0.35 + 0.55 * tight;
    peak.visible = tight > 0.02; peak.position.copy(from).multiplyScalar(0.5); peak.scale.set(wide, Math.max(0.01, len), wide); peak.quaternion.setFromUnitVectors(UP, up);
    hook.scale.setScalar(p.scale ?? 1);
  };
  update(0);
  return { object: root, update };
};
