// funny-sushi-cat: the grey tabby `kitten` (smooth torso and head, posable legs and tail, what it holds in its mouth),
// the `fishLine` it hangs from, `sushi` pieces and the `earSteam` of a wasabi bite. The kitten stands on y = 0, faces +z.
// kitten params: keys [{f,pos,ease}], yaw/headPitch/headYaw/headRoll/swing [{f,v}], pose [{f,v,ease}] (CAT_POSES),
// mouth [{f,v}] ("none" | "maki" | "wasabi"), eyes [{f,v}] 0 = shut .. 1 = open, harness (frame it shows from), scale.
import * as THREE from "three";
import { ease } from "../core/ease";
import { capsule, ell, meshSdf, noise, onFront, smin, step01, type ColorAt, type P3, type Sdf } from "../core/sdf";
import { hash01 } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

const C = (h: string) => new THREE.Color(h);
const GREY = "#938c84", DARK = "#453f3b", LIGHT = "#d9d2c6", WHITE = "#f4efe6";

/* ---------------------------------------------------------------- keys */
type Key = { f: number; v: any; ease?: string };
const span = (keys: Key[], f: number): [Key, Key, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};
const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };
const vec = (keys: { f: number; pos: P3; ease?: string }[], f: number, out: THREE.Vector3) => {
  const [a, b, u] = span(keys.map((k) => ({ f: k.f, v: k.pos, ease: k.ease ?? "linear" })), f);
  return out.fromArray(a.v).lerp(new THREE.Vector3(...(b.v as P3)), u);
};
const last = (keys: Key[] | undefined, f: number, d: any) => { let v = d; for (const k of keys ?? []) if (f >= k.f) v = k.v; return v; };

/* ---------------------------------------------------------------- skin of the kitten */
const stripes = (t: number) => step01(0.35, 0.8, Math.sin(t));
const torso: Sdf = (x, y, z) => {
  let d = capsule(x, y, z, [0, 0.12, -0.02], [0, 1.08, 0.02], 0.5, 0.37);
  d = smin(d, ell(x, y, z, [0, 0.42, 0.08], [0.5, 0.56, 0.45]), 0.2);     // round baby belly
  d = smin(d, ell(Math.abs(x), y, z, [0.24, 0.14, -0.04], [0.31, 0.34, 0.35]), 0.16); // haunches
  return d;
};
const torsoColor: ColorAt = (x, y, z, out) => {
  const wob = (noise(x * 7, y * 7, z * 7) - 0.5) * 1.8;
  out.copy(C(GREY)).lerp(C(DARK), stripes(y * 13 + wob + Math.abs(x) * 3) * (1 - step01(0.15, 0.4, z)) * 0.9);
  out.lerp(C(DARK), (1 - step01(0.05, 0.22, Math.abs(x))) * (1 - step01(-0.3, -0.1, z)) * 0.7); // the line down the back
  const belly = step01(0.12, 0.42, z + wob * 0.06) * (1 - step01(0.24, 0.46, Math.abs(x)));
  out.lerp(C(LIGHT), belly);
  out.lerp(C(DARK), belly * step01(0.66, 0.74, noise(x * 12, y * 12, z * 5)) * 0.85);          // belly spots
  out.lerp(C(DARK), stripes(y * 15 + wob) * step01(0.05, 0.3, z) * step01(0.2, 0.34, Math.abs(x)) * 0.5);
  return out.multiplyScalar(0.9 + noise(x * 16, y * 6, z * 16) * 0.2 + noise(x * 48, y * 22, z * 48) * 0.12 - 0.06);
};
const headSdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.52, 0], [0.62, 0.55, 0.55]);
  d = smin(d, ell(ax, y, z, [0.34, 0.32, 0.12], [0.36, 0.27, 0.34]), 0.2);  // fluffy cheeks
  d = smin(d, ell(x, y, z, [0, 0.3, 0.45], [0.27, 0.19, 0.2]), 0.14);       // short muzzle
  return d;
};
const headColor: ColorAt = (x, y, z, out) => {
  const ax = Math.abs(x), wob = (noise(x * 9, y * 9, z * 9) - 0.5) * 0.12;
  out.copy(C(GREY));
  // the tabby "M" and the lines running over the head and out from the eyes
  const fore = step01(0.66, 0.78, y) * step01(0.34, 0.5, noise(x * 4, y * 2, z * 4) + 0.2);
  const lines = 1 - step01(0.02, 0.055, Math.min(Math.abs(ax - 0.07 - (y - 0.7) * 0.12), Math.abs(ax - 0.23 - (y - 0.7) * 0.3), Math.abs(ax - 0.42)) + wob * 0.3);
  out.lerp(C(DARK), lines * fore);
  const side = step01(0.34, 0.46, ax) * (1 - step01(0.55, 0.65, y));
  out.lerp(C(DARK), side * stripes(y * 24 + z * 4) * 0.85);
  const muzzle = 1 - step01(0.24, 0.4, Math.hypot(x * 1.05, (y - 0.24) * 1.25, (z - 0.58) * 0.7) + wob);
  const chin = (1 - step01(0.1, 0.24, y + wob)) * step01(-0.05, 0.2, z);
  out.lerp(C(WHITE), Math.max(muzzle, chin));
  const rim = 1 - step01(0.17, 0.215, Math.hypot(ax - 0.245, (y - 0.56) * 1.05));
  out.lerp(C(LIGHT), (1 - step01(0.22, 0.27, Math.hypot(ax - 0.245, y - 0.56))) * step01(0.2, 0.4, z) * 0.7);
  out.lerp(C(DARK), rim * step01(0.2, 0.4, z) * 0.8);
  return out.multiplyScalar(0.9 + noise(x * 18, y * 10, z * 18) * 0.2 + noise(x * 52, y * 30, z * 52) * 0.1 - 0.05);
};
let TORSO: THREE.BufferGeometry | null = null, HEADG: THREE.BufferGeometry | null = null;

const bands = (a: string, b: string, n: number) => {
  const { canvas, ctx: g } = makeCanvas(64, 256);
  g.fillStyle = a; g.fillRect(0, 0, 64, 256);
  g.fillStyle = b; for (let i = 0; i < n; i++) g.fillRect(0, (i + 0.3) * (256 / n), 64, (256 / n) * 0.4);
  return toTexture(canvas);
};
const blueEye = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  const blot = (x: number, y: number, rx: number, ry: number, col: string) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill(); };
  g.fillStyle = "#081a2c"; g.fillRect(0, 0, 512, 256);                       // sphere map, u = 0.25 faces +z
  blot(128, 128, 70, 72, "#2f86d6"); blot(128, 146, 56, 50, "#7ad6ff"); blot(128, 124, 50, 56, "#04080e"); // a thin blue ring round a huge pupil
  blot(101, 98, 22, 22, "#ffffff"); blot(153, 151, 11, 11, "#ffffff"); blot(108, 154, 5, 5, "#bfe8ff");
  return toTexture(canvas);
};

/* ---------------------------------------------------------------- sushi */
const makiTop = (nori: string) => {
  const { canvas, ctx: g } = makeCanvas(256, 256);
  const blot = (x: number, y: number, r: number, col: string) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
  blot(128, 128, 128, nori); blot(128, 128, 112, "#f8f5ec");
  for (let i = 0; i < 260; i++) { const a = hash01(i, 3) * 6.283, q = Math.sqrt(hash01(i, 5)) * 104; blot(128 + Math.cos(a) * q, 128 + Math.sin(a) * q, 7, i % 3 ? "#ffffff" : "#e6e1d2"); }
  blot(106, 120, 34, "#ff7f3f"); blot(150, 108, 28, "#4fae3c"); blot(142, 154, 30, "#ffe27a");
  return toTexture(canvas);
};
export const makeMaki = (r = 0.34, h = 0.3) => {
  const nori = new THREE.MeshStandardMaterial({ color: "#14231a", roughness: 0.55, emissive: "#050c08" });
  const face = new THREE.MeshStandardMaterial({ map: makiTop("#14231a"), roughness: 0.6, emissive: "#ffffff", emissiveIntensity: 0.1 });
  face.emissiveMap = face.map;
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 28), [nori, face, face]);
  m.castShadow = m.receiveShadow = true;
  return m;
};
export const makeWasabi = (r = 0.27) => {
  const geo = new THREE.SphereGeometry(r, 32, 24), pos = geo.getAttribute("position"), p = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    p.fromBufferAttribute(pos, i);
    const n = p.clone().divideScalar(r), k = 0.86 + noise(n.x * 3.4, n.y * 3.4, n.z * 3.4) * 0.3;
    pos.setXYZ(i, p.x * k, p.y * k * 0.92, p.z * k);
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#8fca2c", roughness: 0.75, emissive: "#2e4a06", emissiveIntensity: 0.55 }));
  m.castShadow = m.receiveShadow = true;
  return m;
};
/** `sushi`: one loose piece. kind "maki" | "wasabi", keys [{f,pos}], rot (degrees), from/to frames, scale */
export const buildSushi = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), piece = p.kind === "wasabi" ? makeWasabi() : makeMaki();
  root.add(piece);
  const rot = (p.rot as P3) ?? [90, 0, 0];
  piece.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
  const update = (f: number) => {
    root.visible = f >= (p.from ?? 0) && f <= (p.to ?? 1e9);
    vec(p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }], f, root.position);
    root.scale.setScalar(p.scale ?? 1);
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- the kitten */
type CatPose = { hip: [number, number]; pitch: number; head: number; front: P3; hind: P3 };
export const CAT_POSES: Record<string, CatPose> = {
  eat: { hip: [0.86, -0.7], pitch: 76, head: -50, front: [0.3, 0.13, 0.62], hind: [0.42, 0.13, -0.8] },
  grab: { hip: [0.8, -0.45], pitch: 48, head: -40, front: [0.34, 0.2, 0.66], hind: [0.38, 0.13, -0.45] },
  stand: { hip: [0.82, 0], pitch: -3, head: 6, front: [0.84, 1.28, 0.7], hind: [0.3, 0.13, 0.12] },
  hang: { hip: [0.82, 0], pitch: 7, head: -4, front: [0.82, 1.6, 0.62], hind: [0.38, -0.12, 0.3] },
  sit: { hip: [0.5, -0.2], pitch: 12, head: -10, front: [0.22, 0.12, 0.52], hind: [0.56, 0.15, 0.34] },
};

export const buildKitten = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), hips = new THREE.Group(); root.add(hips); hips.rotation.order = "YXZ";
  const std = (color: string, rough = 0.7, glow = 0.06) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82, emissive: "#2a2622", emissiveIntensity: 0.16 });
  const dark = std("#171210", 0.45, 0), pink = std("#e99aa0", 0.55, 0.14);
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const ball = (r: number) => new THREE.SphereGeometry(r, 24, 18);

  add(hips, (TORSO ??= meshSdf(torso, torsoColor, [-0.75, -0.55, -0.75], [0.75, 1.65, 0.75], 0.038)), skin);

  // ---------------- head
  const head = new THREE.Group(); head.position.set(0, 1.14, 0.08); head.rotation.order = "YXZ"; hips.add(head);
  add(head, (HEADG ??= meshSdf(headSdf, headColor, [-0.9, -0.12, -0.7], [0.9, 1.2, 0.82], 0.028)), skin);
  const front = (x: number, y: number, out = 0) => onFront(headSdf, x, y, out);
  const nz = front(0, 0.33).z;
  add(head, ball(1), std("#d9737c", 0.4, 0.14), 0, 0.34, nz - 0.005).scale.set(0.075, 0.05, 0.045);
  const tube = (pts: THREE.Vector3[], r: number, m: THREE.Material): THREE.Mesh => add(head, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 6), m);
  tube([front(0, 0.3, 0.004), front(0, 0.245, 0.004)], 0.01, dark);
  for (const s of [-1, 1]) tube([0, 0.5, 1].map((u) => front(s * u * 0.13, 0.245 - Math.sin(u * Math.PI) * 0.04, 0.004)), 0.011, dark);
  const eyeTex = blueEye(); 
  const eyeMat = new THREE.MeshStandardMaterial({ map: eyeTex, roughness: 0.08, emissive: "#ffffff", emissiveIntensity: 0.45, emissiveMap: eyeTex });
  const lidMat = std("#8a837b");
  const eyes = [-1, 1].map((s) => {
    const at = front(s * 0.255, 0.56), r = 0.182;
    const g = new THREE.Group(); g.position.set(at.x, at.y, at.z - r * 0.55); g.rotation.y = s * 0.22; head.add(g);
    const eyeball = add(g, ball(r), eyeMat); eyeball.rotation.y = -s * 0.2; eyeball.rotation.order = "YXZ";
    const hinge = new THREE.Group(); g.add(hinge);
    add(hinge, new THREE.SphereGeometry(r * 1.08, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    const rim = add(hinge, new THREE.TorusGeometry(r * 1.075, 0.012, 6, 32), dark); rim.rotation.x = Math.PI / 2;
    // shut with joy: a ^ drawn on the face
    const arc = tube([front(s * 0.13, 0.54, 0.012), front(s * 0.255, 0.66, 0.02), front(s * 0.38, 0.54, 0.012)], 0.024, dark);
    return { s, g, eyeball, hinge, rim, arc };
  });
  // rosy cheeks and a little open mouth with a tongue
  const rosy = new THREE.MeshBasicMaterial({ color: "#f08890", transparent: true, opacity: 0.42, depthWrite: false });
  const cheeks = [-1, 1].map((s) => {
    const at = front(s * 0.39, 0.34, 0.012), m = new THREE.Mesh(new THREE.CircleGeometry(0.095, 20), rosy);
    m.position.copy(at); m.lookAt(at.clone().add(new THREE.Vector3(s * 0.5, -0.05, 1))); head.add(m); return m;
  });
  const gape = add(head, ball(1), std("#3a0c12", 0.6, 0.02), 0, 0.175, front(0, 0.185).z - 0.02); gape.scale.set(0.09, 0.075, 0.04);
  const lick = add(head, ball(1), pink, 0, 0.15, front(0, 0.18).z + 0.012); lick.scale.set(0.055, 0.06, 0.028);
  for (const s of [-1, 1]) {
    const ear = new THREE.Group(); ear.position.set(s * 0.37, 0.9, -0.02); ear.rotation.z = -s * 0.42; head.add(ear);
    add(ear, new THREE.ConeGeometry(0.25, 0.52, 20), std(GREY), 0, 0.17, 0).scale.z = 0.5;
    add(ear, new THREE.ConeGeometry(0.16, 0.37, 20), pink, 0, 0.13, 0.085).scale.z = 0.28;
    add(ear, new THREE.ConeGeometry(0.035, 0.16, 8), std(DARK), 0, 0.46, 0); // the little tuft
    for (let i = 0; i < 4; i++) {
      const from = front(s * 0.14, 0.27 - i * 0.025, 0.01), to = from.clone().add(new THREE.Vector3(s * (0.52 - i * 0.04), 0.1 - i * 0.07, -0.04));
      const w = add(head, new THREE.CylinderGeometry(0.004, 0.007, from.distanceTo(to), 5), std(WHITE, 0.4, 0.5));
      w.position.copy(from).lerp(to, 0.5); w.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), to.clone().sub(from).normalize()); w.castShadow = false;
    }
  }
  // what it carries in its mouth
  const maki = makeMaki(0.29, 0.26); maki.rotation.x = Math.PI / 2; head.add(maki);
  const wasabi = makeWasabi(0.25); head.add(wasabi);
  maki.position.set(0, -0.02, front(0, 0.2).z + 0.16); wasabi.position.set(0, 0.03, front(0, 0.2).z + 0.14);

  // ---------------- harness: the red band the line is tied to
  const harness = new THREE.Group(); hips.add(harness);
  const red = std("#d3332c", 0.5, 0.18);
  const band = add(harness, new THREE.TorusGeometry(0.43, 0.055, 10, 48), red, 0, 0.8, 0.01); band.rotation.x = Math.PI / 2; band.scale.set(1, 0.98, 1);
  add(harness, new THREE.TorusGeometry(0.1, 0.03, 8, 20), std("#e8c25a", 0.3, 0.25), 0, 0.86, -0.46).rotation.y = Math.PI / 2;

  // ---------------- legs and paws
  const UP = new THREE.Vector3(0, 1, 0), legTex = bands(GREY, DARK, 5);
  const fur = new THREE.MeshStandardMaterial({ map: legTex, roughness: 0.82, emissive: "#ffffff", emissiveMap: legTex, emissiveIntensity: 0.07 });
  const limb = (r0: number, r1: number) => {
    const o = add(root, new THREE.CylinderGeometry(r1, r0, 1, 20, 1, true), fur), a = add(root, ball(r0), std(GREY)), b = add(root, ball(r1), std(GREY));
    return (p0: THREE.Vector3, p1: THREE.Vector3) => {
      const d = p1.clone().sub(p0), len = d.length();
      o.position.copy(p0).addScaledVector(d, 0.5); o.scale.set(1, len, 1); o.quaternion.setFromUnitVectors(UP, d.normalize());
      a.position.copy(p0); b.position.copy(p1);
    };
  };
  const legs = [true, false].flatMap((isFront) => [-1, 1].map((s) => {
    const up = limb(isFront ? 0.2 : 0.27, isFront ? 0.145 : 0.17), low = limb(isFront ? 0.145 : 0.17, 0.125);
    const paw = new THREE.Group(); root.add(paw);
    add(paw, ball(1), std(LIGHT), 0, 0, 0.04).scale.set(0.175, 0.125, 0.21);
    for (const t of [-0.06, 0.06]) add(paw, new THREE.CapsuleGeometry(0.009, 0.07, 3, 6), dark, t, 0.005, 0.235).rotation.x = -0.3;
    const pads = new THREE.Group(); paw.add(pads);                                     // pink pads, seen when the paw is up
    add(pads, ball(1), pink, 0, -0.04, 0.17).scale.set(0.085, 0.07, 0.05);
    for (const [x, y] of [[-0.095, 0.04], [-0.033, 0.075], [0.033, 0.075], [0.095, 0.04]]) add(pads, ball(0.034), pink, x, y - 0.02, 0.19);
    return { isFront, s, up, low, paw, pads };
  }));

  // ---------------- tail: a chain of fur balls with rings
  const tail = Array.from({ length: 16 }, (_, i) => add(root, ball(0.17 - i * 0.0055), std(i % 4 < 2 && i > 2 ? DARK : GREY)));

  const D = THREE.MathUtils.degToRad;
  const update = (f: number) => {
    const keys = p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0] }];
    vec(keys, f, root.position);
    root.rotation.y = D(num(p.yaw, f, 0));
    root.rotation.z = D(num(p.swing, f, 0)) * Math.sin(f * 0.33);
    root.scale.setScalar((p.scale as number) ?? 1);
    const [a, b, u] = span(p.pose ?? [{ f: 0, v: "stand" }], f);
    const A = CAT_POSES[a.v], B = CAT_POSES[b.v], mix = (x: number, y: number) => x + (y - x) * u;
    const hy = mix(A.hip[0], B.hip[0]), hz = mix(A.hip[1], B.hip[1]), pitch = mix(A.pitch, B.pitch);
    hips.position.set(0, hy, hz); hips.rotation.x = D(pitch);
    hips.scale.set(1 + 0.012 * Math.sin(f * 0.3), 1, 1 + 0.012 * Math.sin(f * 0.3));
    head.rotation.set(D(mix(A.head, B.head) + num(p.headPitch, f, 0)), D(num(p.headYaw, f, 0)), D(num(p.headRoll, f, 0)));
    const mood = last(p.face, f, "cute") as string;
    let open = num(p.eyes, f, 1);
    const blink = (f + 31) % 80;
    if (p.blink !== false && blink < 5) open = Math.min(open, Math.abs(blink - 2) / 3);
    if (mood === "cheeky") open = Math.min(open, 0.56);
    const joy = mood === "happy";
    for (const e of eyes) {
      e.g.visible = !joy; e.arc.visible = joy;
      e.hinge.rotation.x = D(-62 + (1 - open) * 158);
      e.rim.visible = open < 0.9;
      e.g.scale.setScalar(mood === "shock" ? 1.12 : 1);
      e.eyeball.rotation.set(mood === "cheeky" ? D(-4) : 0, -e.s * 0.2 + (mood === "cheeky" ? D(24) : 0), 0);
    }
    cheeks.forEach((c) => (c.visible = mood !== "shock"));
    const held = last(p.mouth, f, "none");
    gape.visible = held === "none" && (mood === "happy" || mood === "shock");
    lick.visible = held === "none" && (mood === "happy" || mood === "cheeky");
    maki.visible = held === "maki"; wasabi.visible = held === "wasabi";
    harness.visible = p.harness !== undefined && f >= p.harness;
    hips.updateMatrix();
    const up = Math.min(1, Math.max(0, (mix(A.front[1], B.front[1]) - 0.3) / 0.9));
    for (const l of legs) {
      const joint = new THREE.Vector3(l.s * (l.isFront ? 0.28 : 0.27), l.isFront ? 0.9 : 0.08, l.isFront ? 0.08 : 0.02).applyMatrix4(hips.matrix);
      const t: P3 = l.isFront ? [mix(A.front[0], B.front[0]), mix(A.front[1], B.front[1]), mix(A.front[2], B.front[2])] : [mix(A.hind[0], B.hind[0]), mix(A.hind[1], B.hind[1]), mix(A.hind[2], B.hind[2])];
      const paw = new THREE.Vector3(l.s * t[0], t[1] + Math.sin(f * 0.42 + (l.s + (l.isFront ? 0 : 2)) * 1.3) * num(p.swing, f, 0) * 0.006, t[2]);
      const knee = joint.clone().lerp(paw, 0.5).add(new THREE.Vector3(l.s * (l.isFront ? 0.1 : 0.14), l.isFront ? -0.08 * up : 0.02, l.isFront ? -0.04 : 0.09));
      l.up(joint, knee); l.low(knee, paw);
      l.paw.position.copy(paw);
      const lift = l.isFront ? up : 0;                                    // raised paws turn their pads to the front
      l.paw.rotation.set(-lift * D(68), l.s * lift * 0.25, 0);
      l.pads.visible = lift > 0.4;
    }
    const base = new THREE.Vector3(0, 0.12, -0.42).applyMatrix4(hips.matrix);
    const sway = Math.sin(f * 0.16) * 0.35;
    const limp = last(p.pose, f, "stand") === "hang";
    const curve = new THREE.CatmullRomCurve3([base,
      base.clone().add(new THREE.Vector3(sway * 0.3, limp ? -0.35 : -0.2, -0.45)),
      base.clone().add(new THREE.Vector3(sway * 0.8, limp ? -0.8 : -0.1, -0.85)),
      base.clone().add(new THREE.Vector3(sway * 1.2, limp ? -1.05 : 0.45, limp ? -0.75 : -1.0))]);
    tail.forEach((s, i) => { curve.getPoint(i / (tail.length - 1), s.position); if (!limp) s.position.y = Math.max(s.position.y, 0.15); });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- the line */
/** `fishLine`: a taut line from `from` (keys, or the tip of the rod an actor holds: the player sets userData.from) to
 *  `to` keys (the kitten's harness). `rod`: {grip:[keys], tip:[keys]} draws a loose rod when nobody is on screen. */
export const buildFishLine = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const nylon = new THREE.MeshBasicMaterial({ color: "#f2fbff", fog: false });
  const line = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 6, 1, true), nylon); line.frustumCulled = false; root.add(line);
  const UP = new THREE.Vector3(0, 1, 0);
  const stretch = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, r: number) => {
    const d = b.clone().sub(a), len = d.length();
    m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(r, len, r); m.quaternion.setFromUnitVectors(UP, d.normalize());
  };
  const rod = p.rod ? new THREE.Mesh(new THREE.CylinderGeometry(0.35, 1, 1, 10), new THREE.MeshStandardMaterial({ color: "#a2672c", roughness: 0.45, emissive: "#2a1604" })) : null;
  if (rod) { rod.castShadow = true; root.add(rod); }
  const from = new THREE.Vector3(), to = new THREE.Vector3(), grip = new THREE.Vector3();
  const update = (f: number) => {
    root.visible = f >= (p.showFrom ?? 0) && f <= (p.showTo ?? 1e9);
    if (rod) { vec(p.rod.grip, f, grip); vec(p.rod.tip, f, from); stretch(rod, grip, from, 0.085); }
    else if (root.userData.from) from.copy(root.userData.from);
    else vec(p.from, f, from);
    vec(p.to, f, to);
    stretch(line, from, to, p.radius ?? 0.022);
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- steam out of the ears */
/** `earSteam`: two jets of white puffs shooting sideways and up from `pos` (the middle of the head), from frame `from` */
export const buildEarSteam = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(); root.position.set(...((p.pos ?? [0, 0, 0]) as P3));
  const tex = softDiscTexture(128, 0.35), N = 16, T = 0.6, from = p.from ?? 0, gap = p.gap ?? 0.72;
  const puffs = Array.from({ length: N * 2 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false, color: "#ffffff" })); root.add(s); return s; });
  const update = (f: number) => {
    const t0 = (f - from) / 30;
    root.visible = t0 >= 0;
    puffs.forEach((s, i) => {
      const side = i < N ? -1 : 1, k = i % N, age = (((t0 - (k / N) * T) % T) + T) % T, u = age / T, born = t0 >= (k / N) * T;
      s.position.set(side * (gap + u * (1.5 + hash01(i, seed) * 0.5)), u * u * 1.5 + (hash01(i + 40, seed) - 0.5) * 0.25 * u, (hash01(i + 80, seed) - 0.5) * 0.3 * u);
      s.scale.setScalar(born ? 0.22 + u * 0.95 : 0.001);
      (s.material as THREE.SpriteMaterial).opacity = born ? 0.85 * (1 - u) * (p.gain ?? 1) : 0;
    });
  };
  update(0);
  return { object: root, update };
};
