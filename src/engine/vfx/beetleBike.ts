// funny-remix "beetle bike": a toddler balance bike (double wheels, tan seat) that rolls along keys, and the beetle
// (one glossy smooth body from a distance field, big eyes with lids, antennae, six jointed legs). Both are pure
// functions of the frame. Both face +z; the bike's anchors are "bike" (its body, for the rider) and "bar" (the handlebar).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { capsule, ell, meshSdf, noise, smin, step01 } from "../core/sdf";
import type { Vfx } from "./index";

type V3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };
type PKey = { f: number; pos: V3; ease?: string; arc?: number };

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};
const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };
const place = (o: THREE.Object3D, keys: PKey[], f: number) => {
  const [a, b, u] = span(keys, f);
  o.position.fromArray(a.pos).lerp(new THREE.Vector3(...b.pos), u);
  o.position.y += (b.arc ?? 0) * 4 * u * (1 - u);
};
const mat = (color: string, roughness = 0.5, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness });
const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
};
const tube = (parent: THREE.Object3D, pts: V3[], r: number, m: THREE.Material) => add(parent, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, "catmullrom", 0.2), 48, r, 14), m);

export const WHEEL_R = 0.75, SEAT_TOP = 2.0;

export const buildBalanceBike = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const green = mat("#5f7456", 0.38, 0.25), black = mat("#1c1d20", 0.55), tan = mat("#b9782f", 0.6), tanDark = mat("#8c5520", 0.65),
    white = mat("#eceae4", 0.35), rubber = mat("#232326", 0.85), steel = mat("#b9bec6", 0.3, 0.8);

  // wheels: a pair at the front and a pair at the back
  const wheels: THREE.Group[] = [];
  const wheel = (x: number, z: number, parent: THREE.Object3D) => {
    const w = new THREE.Group(); w.position.set(x, WHEEL_R, z); parent.add(w); wheels.push(w);
    add(w, new THREE.TorusGeometry(WHEEL_R - 0.17, 0.17, 18, 48), rubber).rotation.y = Math.PI / 2;
    add(w, new THREE.CylinderGeometry(WHEEL_R - 0.24, WHEEL_R - 0.24, 0.24, 40), white).rotation.z = Math.PI / 2;
    for (const s of [-1, 1]) {
      add(w, new THREE.TorusGeometry(WHEEL_R - 0.34, 0.035, 10, 40), steel, s * 0.125).rotation.y = Math.PI / 2;
      add(w, new THREE.CylinderGeometry(0.15, 0.17, 0.07, 20), mat("#c9c6bd", 0.4), s * 0.15).rotation.z = Math.PI / 2;
      add(w, new THREE.SphereGeometry(0.055, 12, 8), black, s * 0.19, 0.0, 0);
      add(w, new THREE.SphereGeometry(0.04, 10, 8), black, s * 0.14, 0.3, 0);   // a mark, so the spin reads
    }
  };
  // steering part (front): fork, stem, handlebar, grips and bell
  const front = new THREE.Group(); front.position.z = 1.35; body.add(front);
  wheel(-0.4, 0, front); wheel(0.4, 0, front);
  add(front, new THREE.CylinderGeometry(0.07, 0.07, 1.04, 16), black, 0, WHEEL_R, 0).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) tube(front, [[s * 0.14, WHEEL_R, 0], [s * 0.14, 1.45, -0.02], [s * 0.06, 1.8, -0.1]], 0.085, green);
  tube(front, [[0, 1.7, -0.09], [0, 2.55, -0.16], [0, 3.12, -0.12]], 0.13, black);
  add(front, new THREE.SphereGeometry(0.2, 18, 12), black, 0, 1.78, -0.1);
  tube(front, [[-1.0, 3.3, -0.18], [-0.55, 3.28, -0.08], [-0.2, 3.14, -0.1], [0.2, 3.14, -0.1], [0.55, 3.28, -0.08], [1.0, 3.3, -0.18]], 0.085, black);
  for (const s of [-1, 1]) {
    const g = add(front, new THREE.CylinderGeometry(0.14, 0.14, 0.44, 20), tanDark, s * 0.9, 3.3, -0.16); g.rotation.z = Math.PI / 2; g.rotation.y = s * 0.16;
    add(front, new THREE.SphereGeometry(0.17, 16, 12), black, s * 1.14, 3.3, -0.2).scale.x = 0.55;
  }
  // the bell, on the left side of the bar (the side the lens sees in a side view)
  const bell = new THREE.Group(); bell.position.set(0.36, 3.33, -0.06); front.add(bell);
  add(bell, new THREE.SphereGeometry(0.17, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.55), mat("#e8c766", 0.18, 0.85), 0, 0.02, 0);
  add(bell, new THREE.CylinderGeometry(0.17, 0.17, 0.04, 28), steel, 0, 0.0, 0);
  add(bell, new THREE.SphereGeometry(0.045, 12, 8), steel, 0, 0.19, 0);
  const bar = new THREE.Group(); bar.position.set(0, 3.2, -0.1); front.add(bar);

  // frame and rear
  tube(body, [[0, 1.75, 1.22], [0, 1.15, 0.6], [0, 0.95, -0.2], [0, 1.0, -0.9]], 0.19, green);
  for (const s of [-1, 1]) tube(body, [[s * 0.1, 1.0, -0.7], [s * 0.14, WHEEL_R, -1.35]], 0.085, green);
  wheel(-0.4, -1.35, body); wheel(0.4, -1.35, body);
  add(body, new THREE.CylinderGeometry(0.07, 0.07, 1.04, 16), black, 0, WHEEL_R, -1.35).rotation.z = Math.PI / 2;
  tube(body, [[0, 0.98, -0.3], [0, 1.45, -0.42], [0, 1.72, -0.5]], 0.11, black);
  add(body, new RoundedBoxGeometry(1.16, 0.24, 1.75, 4, 0.11), tan, 0, SEAT_TOP - 0.13, -0.38);
  add(body, new RoundedBoxGeometry(1.06, 0.2, 0.42, 3, 0.09), tan, 0, SEAT_TOP - 0.06, -1.14).rotation.x = -0.22;
  add(body, new RoundedBoxGeometry(1.2, 0.07, 1.7, 2, 0.03), tanDark, 0, SEAT_TOP - 0.24, -0.4);
  for (const s of [-1, 1]) add(body, new THREE.BoxGeometry(0.02, 0.09, 0.7), white, s * 0.19, 1.04, 0.0).rotation.x = -0.05;

  const keys: PKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0] }];
  const update = (f: number) => {
    place(root, keys, f);
    root.rotation.y = THREE.MathUtils.degToRad(num(p.yaw, f, 0));
    const [x0, y0, z0] = keys[0].pos, s = num(p.roll, f, Math.hypot(root.position.x - x0, root.position.z - z0));
    void y0;
    wheels.forEach((w) => (w.rotation.x = s / WHEEL_R));
    const shake = num(p.shake, f, 0);
    const up = THREE.MathUtils.degToRad(num(p.wheelie, f, 0)), pz = -1.35;   // the front lifts about the rear axle
    body.rotation.set(-up, 0, shake * 0.035 * Math.sin(f * 1.3));
    body.position.set(0, shake * 0.07 * Math.abs(Math.sin(f * 1.9)) + WHEEL_R * (1 - Math.cos(up)) - pz * Math.sin(up), pz * (1 - Math.cos(up)) + WHEEL_R * Math.sin(up));
    front.rotation.y = THREE.MathUtils.degToRad(num(p.steer, f, 0) + shake * 4 * Math.sin(f * 0.9));
    let ring = 0;
    for (const c of (p.rings ?? []) as number[]) if (f >= c && f < c + 12) ring = Math.sin((f - c) * 2.4) * (1 - (f - c) / 12);
    bell.rotation.z = ring * 0.3; bell.scale.setScalar(1 + Math.abs(ring) * 0.25);
  };
  update(0);
  return { object: root, update, anchors: { bike: body, bar } };
};

// ---------------------------------------------------------------- the beetle
const shellSdf = (x: number, y: number, z: number) => {
  let d = ell(x, y, z, [0, 0.46, -0.16], [0.46, 0.34, 0.56]);                 // the back
  d = Math.max(d, 0.26 - y);                                                  // flat underside
  d = smin(d, ell(x, y, z, [0, 0.34, -0.05], [0.34, 0.17, 0.5]), 0.08);       // belly
  d = smin(d, ell(x, y, z, [0, 0.52, 0.3], [0.33, 0.25, 0.24]), 0.07);        // neck shield
  d = smin(d, ell(x, y, z, [0, 0.55, 0.52], [0.31, 0.27, 0.26]), 0.07);       // head
  d = Math.max(d, -capsule(x, y, z, [0, 0.83, -0.9], [0, 0.82, 0.02], 0.022, 0.022)); // the split of the wing cases
  return d;
};
let SHELL: THREE.BufferGeometry | null = null;
const shellColor = (x: number, y: number, z: number, out: THREE.Color) => {
  const C = (h: string) => new THREE.Color(h);
  out.copy(C("#0f9a5c")).lerp(C("#0d8a93"), step01(0.4, 0.66, noise(x * 4, y * 4, z * 4)));
  out.lerp(C("#8fd23a"), step01(0.55, 0.74, noise(x * 3 + 7, y * 3, z * 3)) * 0.6);       // lime glints
  if (z < 0.12 && y > 0.45) out.lerp(C("#ffb020"), 1 - step01(0.02, 0.07, Math.abs(Math.abs(x) - 0.19)));   // two gold racing stripes
  if (z > 0.3) out.lerp(C("#0b4a34"), step01(0.3, 0.42, z));                              // darker head
  if (y < 0.3) out.lerp(C("#e0a45c"), 1 - step01(0.22, 0.3, y));
  if (Math.abs(x) < 0.03 && y > 0.6 && z < 0.05) out.copy(C("#05231a"));
  return out;
};

export const buildBeetle = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), tilt = new THREE.Group(), body = new THREE.Group();
  root.add(tilt); tilt.add(body);
  const shell = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.2, metalness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1, iridescence: 0.35, emissive: "#06331f", emissiveIntensity: 0.55 });
  const leg = mat("#123528", 0.32, 0.3), tip = mat("#ffc14a", 0.4), white = mat("#ffffff", 0.12), black = mat("#0b0806", 0.08), lidM = mat("#0d6a47", 0.28, 0.2), smile = mat("#f1c9a0", 0.5);
  white.emissive.set("#505050"); white.emissiveIntensity = 0.5;
  add(body, (SHELL ??= meshSdf(shellSdf, shellColor, [-0.6, 0.05, -0.85], [0.6, 0.92, 0.9], 0.018)), shell);

  const ball = (r: number) => new THREE.SphereGeometry(r, 24, 18);
  const eyes = [-1, 1].map((s) => {
    const eye = new THREE.Group(); eye.position.set(s * 0.17, 0.72, 0.66); eye.rotation.y = s * 0.2; body.add(eye);
    add(eye, ball(0.165), white);
    const pupil = new THREE.Group(); eye.add(pupil);
    add(pupil, ball(0.092), black, 0, 0, 0.1);
    add(pupil, ball(0.03), new THREE.MeshBasicMaterial({ color: "#ffffff" }), 0.035, 0.04, 0.188);
    add(pupil, ball(0.013), new THREE.MeshBasicMaterial({ color: "#ffffff" }), -0.035, -0.03, 0.188);
    const lid = new THREE.Group(); eye.add(lid);
    add(lid, new THREE.SphereGeometry(0.178, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), lidM);
    const line = add(lid, new THREE.TorusGeometry(0.176, 0.01, 8, 32), black); line.rotation.x = Math.PI / 2;
    const shutEye = new THREE.Group(); shutEye.visible = false; eye.add(shutEye);
    add(shutEye, ball(0.17), mat("#3fcf8a", 0.3));
    tube(shutEye, [[-0.115, -0.025, 0.15], [-0.06, 0.03, 0.172], [0, 0.052, 0.18], [0.06, 0.03, 0.172], [0.115, -0.025, 0.15]], 0.022, black);
    return { pupil, lid, shutEye, eye, s };
  });
  // mouth: a small curved line under the eyes
  tube(body, [[-0.1, 0.5, 0.768], [0, 0.465, 0.785], [0.1, 0.5, 0.768]], 0.013, smile);
  const feelers = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 0.12, 0.79, 0.54); body.add(g);
    tube(g, [[0, 0, 0], [s * 0.1, 0.24, 0.08], [s * 0.22, 0.38, 0.22]], 0.022, leg);
    add(g, ball(0.055), tip, s * 0.22, 0.38, 0.22);
    return g;
  });
  const UP = new THREE.Vector3(0, 1, 0);
  const bone = (r: number) => {
    const o = add(body, new THREE.CylinderGeometry(r * 0.75, r, 1, 10, 1, true), leg), j = add(body, ball(r), leg);
    return (a: THREE.Vector3, b: THREE.Vector3) => {
      const d = b.clone().sub(a), len = d.length();
      o.position.copy(a).addScaledVector(d, 0.5); o.scale.set(1, len, 1); o.quaternion.setFromUnitVectors(UP, d.normalize()); j.position.copy(a);
    };
  };
  const legs = [-1, 1].flatMap((s) => [0.26, -0.06, -0.4].map((z, i) => ({ s, z, i, thigh: bone(0.066), shin: bone(0.05), foot: add(body, ball(0.052), leg) })));

  const keys: PKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0] }];
  const update = (f: number) => {
    place(root, keys, f);
    root.rotation.y = THREE.MathUtils.degToRad(num(p.yaw, f, 0));
    root.scale.setScalar((p.scale as number) ?? 1);
    tilt.rotation.x = -THREE.MathUtils.degToRad(num(p.pitch, f, 0)); tilt.position.y = num(p.lift, f, 0);
    // the legs walk with the distance covered; "scurry" makes them move in place
    const [x0, y0, z0] = keys[0].pos;
    const gone = Math.hypot(root.position.x - x0, root.position.y - y0, root.position.z - z0) * 9 + num(p.scurry, f, 0) * f * 1.1;
    const look = num(p.lookUp, f, 0), side = num(p.lookSide, f, 0);
    eyes.forEach((e) => {
      e.pupil.rotation.set(-THREE.MathUtils.degToRad(look), THREE.MathUtils.degToRad(side), 0);
      let shut = num(e.s > 0 ? p.lidL : p.lidR, f, num(p.lids, f, 0.12));
      if (p.blink !== false && (f + 11) % 63 < 4) shut = 1;
      e.lid.rotation.x = THREE.MathUtils.degToRad(-55 + shut * 147);
      const closed = shut > 0.85;
      e.eye.children.forEach((c) => (c.visible = c === e.shutEye ? closed : !closed));
    });
    const perk = num(p.feelers, f, 0.3);
    feelers.forEach((g, i) => { g.rotation.x = THREE.MathUtils.degToRad((1 - perk) * 38 + 4 * Math.sin(f * 0.21 + i * 2)); g.rotation.z = THREE.MathUtils.degToRad((i ? -1 : 1) * 5 * Math.sin(f * 0.17 + i)); });
    body.position.y = 0.012 * Math.sin(f * 0.3);
    const grip = num(p.grip, f, 0);   // 0 walking, 1 front legs reaching forward to hold the bar
    legs.forEach((L) => {
      const phase = gone + ((L.i + (L.s > 0 ? 1 : 0)) % 2) * Math.PI, swing = Math.sin(phase) * 0.12, up = Math.max(0, Math.cos(phase)) * 0.09;
      const hip = new THREE.Vector3(L.s * 0.24, 0.36, L.z);
      const knee = new THREE.Vector3(L.s * 0.55, 0.42 + up * 0.6, L.z + (L.i === 0 ? 0.16 : L.i === 2 ? -0.16 : 0) + swing * 0.6);
      const foot = new THREE.Vector3(L.s * 0.66, 0.03 + up, L.z + (L.i === 0 ? 0.3 : L.i === 2 ? -0.32 : 0.02) + swing);
      if (L.i === 0 && grip > 0) { knee.lerp(new THREE.Vector3(L.s * 0.58, 0.6, 0.5), grip); foot.lerp(new THREE.Vector3(L.s * 0.72, 0.19, 0.42), grip); }
      if (L.i === 0 && L.s > 0) for (const c of (p.tap ?? []) as number[]) if (f >= c - 6 && f < c + 6) {   // up, then down on the bell
        const u = f < c ? (f - c + 6) / 6 : 1 - (f - c) / 6, high = f < c ? Math.sin(u * Math.PI) * 0.34 : 0;
        knee.lerp(new THREE.Vector3(0.5, 0.78, 0.66), u); foot.lerp(new THREE.Vector3(0.34, 0.34 + high, 1.0), u);
      }
      L.thigh(hip, knee); L.shin(knee, foot); L.foot.position.copy(foot);
    });
  };
  update(0);
  return { object: root, update };
};

// ---------------------------------------------------------------- dust behind the bike
/** puffs born one after another between t0 and t1 at the rear wheels, wherever the bike's keys had it then */
export const buildBikeDust = (p: Record<string, any>): Vfx => {
  const g = new THREE.Group(), keys: PKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0] }], t0 = (p.t0 as number) ?? 0, t1 = (p.t1 as number) ?? 60, every = (p.every as number) ?? 1.5;
  const at = new THREE.Object3D(), geo = new THREE.IcosahedronGeometry(1, 1);
  const n = Math.max(1, Math.ceil((t1 - t0) / every));
  const puffs = Array.from({ length: n }, (_, i) => {
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#e3d9c6", roughness: 1, transparent: true, depthWrite: false, flatShading: true }));
    m.castShadow = false; g.add(m);
    const h = (k: number) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
    return { m, born: t0 + i * every + h(5), dx: h(1) - 0.3, dz: h(2) - 0.5, dy: h(4) * 0.6, s: 0.1 + h(3) * 0.36 };
  });
  const update = (f: number) => {
    for (const q of puffs) {
      const age = (f - q.born) / 22;
      q.m.visible = age >= 0 && age < 1;
      if (!q.m.visible) continue;
      place(at, keys, q.born);
      const yaw = THREE.MathUtils.degToRad(num(p.yaw, q.born, -90)), back = 1.7;
      q.m.position.set(at.position.x - Math.sin(yaw) * back + q.dx * age * 2.2, 0.15 + q.dy * 0.7 + age * (0.5 + q.dy * 2), at.position.z - Math.cos(yaw) * back + q.dz * (0.8 + age * 1.6));
      q.m.scale.setScalar(q.s * (0.6 + age * 2.4));
      (q.m.material as THREE.MeshStandardMaterial).opacity = 0.6 * (1 - age);
    }
  };
  update(0);
  return { object: g, update };
};
