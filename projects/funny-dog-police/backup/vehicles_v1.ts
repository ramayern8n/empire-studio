// Dog-and-police effects: `dogCyclist` (a dog in a backpack pedalling a bicycle, with a propeller that pops out of the
// backpack), `policeCar` (white and blue, flashing roof lights), `bird`, `speedLines` and `smokeTrail`.
// Every one is driven by the same `keys` list ([{ f, pos: [x, y, z], pitch?, roll?, yaw? }]) so that a car, its smoke and
// the actors riding in it can all follow one path. Everything is a pure function of the frame (no state, no Math.random).
// Models face +x, y is up. Sizes are studs.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { rblock } from "../avatar/detailed/shapes";
import type { VfxBuilder } from "./index";

// ------------------------------------------------------------------------------------------------ path
export type Key = { f: number; pos: [number, number, number]; pitch?: number; roll?: number; yaw?: number };
export type Track = { at: (f: number) => { p: THREE.Vector3; yaw: number; pitch: number; roll: number }; dist: (f: number) => number };

/** a path through keys: linear in time (smooth = false, like an actor's `path`) or a smooth curve through them (smooth = true). Keeps going at the last speed after the last key. */
export const makeTrack = (keys: Key[], smooth = false): Track => {
  const K = [...keys].sort((a, b) => a.f - b.f), n = K.length, last = K[n - 1];
  const P = (i: number) => new THREE.Vector3(...K[i].pos);
  const pos = (f: number, out: THREE.Vector3) => {
    if (n === 1 || f <= K[0].f) return out.copy(P(0));
    if (f >= last.f) {
      const a = P(Math.max(0, n - 2)), b = P(n - 1), dt = Math.max(1e-6, last.f - K[Math.max(0, n - 2)].f);
      return out.copy(b).addScaledVector(b.clone().sub(a), (f - last.f) / dt);
    }
    let i = 0; while (i < n - 2 && f > K[i + 1].f) i++;
    const a = K[i], b = K[i + 1], dt = b.f - a.f, u = dt === 0 ? 1 : (f - a.f) / dt;
    if (!smooth) return out.copy(P(i)).lerp(P(i + 1), u);
    const p0 = P(i), p1 = P(i + 1);
    const m0 = i > 0 ? p1.clone().sub(P(i - 1)).multiplyScalar(dt / (b.f - K[i - 1].f)) : p1.clone().sub(p0);
    const m1 = i + 2 < n ? P(i + 2).sub(p0).multiplyScalar(dt / (K[i + 2].f - a.f)) : p1.clone().sub(p0);
    const u2 = u * u, u3 = u2 * u;
    return out.copy(p0).multiplyScalar(2 * u3 - 3 * u2 + 1).addScaledVector(m0, u3 - 2 * u2 + u).addScaledVector(p1, -2 * u3 + 3 * u2).addScaledVector(m1, u3 - u2);
  };
  const ang = (f: number, k: "pitch" | "roll") => {
    if (f <= K[0].f) return K[0][k] ?? 0;
    if (f >= last.f) return last[k] ?? 0;
    let i = 0; while (i < n - 2 && f > K[i + 1].f) i++;
    const a = K[i], b = K[i + 1], dt = b.f - a.f, u = dt === 0 ? 1 : (f - a.f) / dt, s = u * u * (3 - 2 * u);
    return (a[k] ?? 0) + ((b[k] ?? 0) - (a[k] ?? 0)) * (smooth ? s : u);
  };
  const A = new THREE.Vector3(), B = new THREE.Vector3();
  let lastYaw = 0;
  const yawAt = (f: number) => {
    const ex = K.find((k) => k.yaw !== undefined && Math.abs(k.f - f) < 1e-6);
    if (ex) return ((ex.yaw as number) * Math.PI) / 180;
    pos(f - 1, A); pos(f + 1, B);
    const dx = B.x - A.x, dz = B.z - A.z;
    return Math.hypot(dx, dz) > 1e-4 ? Math.atan2(-dz, dx) : lastYaw;
  };
  const table: number[] = [0], N = Math.ceil(last.f) + 400, C = new THREE.Vector3(), D = new THREE.Vector3(), f0 = Math.min(0, K[0].f);
  pos(f0, C);
  for (let i = 1; i <= N; i++) { pos(f0 + i, D); table.push(table[i - 1] + C.distanceTo(D)); C.copy(D); }
  return {
    at: (f) => { const p = pos(f, new THREE.Vector3()); return { p, yaw: yawAt(f), pitch: (ang(f, "pitch") * Math.PI) / 180, roll: (ang(f, "roll") * Math.PI) / 180 }; },
    dist: (f) => { const x = Math.min(N, Math.max(0, f - f0)), i = Math.floor(x); return table[i] + (table[Math.min(N, i + 1)] - table[i]) * (x - i); },
  };
};

// ------------------------------------------------------------------------------------------------ small helpers
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.75, ...o });
const add = (g: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number] = [0, 0, 0], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s); m.castShadow = true; m.receiveShadow = true; g.add(m); return m;
};
const UNIT_CYL = new THREE.CylinderGeometry(1, 1, 1, 10);
/** a unit cylinder stretched between two points */
const limb = (g: THREE.Object3D, mat: THREE.Material, radius: number) => { const m = new THREE.Mesh(UNIT_CYL, mat); m.castShadow = true; g.add(m); return (a: THREE.Vector3, b: THREE.Vector3, r = radius) => {
  const d = b.clone().sub(a), len = Math.max(1e-4, d.length());
  m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(r, len, r); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
}; };
/** two-bone IK in a plane: the joint between a and b; bend +1 = counter-clockwise side. Also returns the reachable end point. */
const ik2 = (ax: number, ay: number, bx: number, by: number, l1: number, l2: number, bend: 1 | -1): [number, number, number, number] => {
  const dx = bx - ax, dy = by - ay, d = Math.max(1e-4, Math.hypot(dx, dy)), dm = Math.min(d, l1 + l2 - 1e-3);
  const a = (l1 * l1 - l2 * l2 + dm * dm) / (2 * dm), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), ux = dx / d, uy = dy / d;
  return [ax + ux * a - uy * h * bend, ay + uy * a + ux * h * bend, ax + ux * dm, ay + uy * dm];
};
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));
const backOut = (u: number) => { const c = 1.9; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };

// ------------------------------------------------------------------------------------------------ the bicycle
const buildBike = (frameColor: string) => {
  const g = new THREE.Group(), frame = std({ color: frameColor, roughness: 0.35, metalness: 0.5 }), dark = std({ color: "#1a1b1e", roughness: 0.7 }), rim = std({ color: "#d6dade", roughness: 0.25, metalness: 0.7 }), red = std({ color: "#d63a2c", roughness: 0.4 });
  const tube = (a: [number, number, number], b: [number, number, number], r = 0.1) => { const f = limb(g, frame, r); f(new THREE.Vector3(...a), new THREE.Vector3(...b)); };
  const R = 1.35, BB: [number, number, number] = [0, 1.55, 0], S: [number, number, number] = [-0.9, 3.05, 0], HT: [number, number, number] = [1.55, 3.15, 0], HB: [number, number, number] = [1.85, 2.6, 0];
  tube(BB, S); tube(S, HT); tube(HT, HB, 0.13); tube(HB, BB, 0.12);
  for (const z of [-0.32, 0.32]) { tube(BB.map((v, i) => (i === 2 ? z : v)) as [number, number, number], [-2.7, R, z], 0.08); tube([-0.9, 3.0, z * 0.6], [-2.7, R, z], 0.07); tube(HB.map((v, i) => (i === 2 ? z : v)) as [number, number, number], [2.7, R, z], 0.08); }
  tube([1.55, 3.15, 0], [1.4, 3.75, 0], 0.1);
  const bar = limb(g, dark, 0.08); bar(new THREE.Vector3(1.4, 3.8, -0.95), new THREE.Vector3(1.4, 3.8, 0.95));
  for (const z of [-0.95, 0.95]) add(g, new THREE.CylinderGeometry(0.13, 0.13, 0.5, 8), red, [1.4, 3.8, z * 1.0], [Math.PI / 2, 0, 0]);
  add(g, rblock(1.1, 0.2, 0.55, 0.08), dark, [-1.0, 3.2, 0]);                                    // saddle
  add(g, new THREE.CylinderGeometry(0.36, 0.36, 0.9, 12), frame, [-0.9, 3.05, 0], [0, 0, 0], [1, 0.4, 1]);
  add(g, new THREE.CylinderGeometry(0.22, 0.22, 0.25, 12), dark, [0, 1.55, 0], [Math.PI / 2, 0, 0]);  // crank hub
  add(g, new THREE.SphereGeometry(0.2, 8, 6), red, [1.1, 3.9, 0.6], [0, 0, 0], [1, 0.8, 1]);       // bell
  // fenders and a small front lamp
  add(g, new THREE.TorusGeometry(R + 0.2, 0.06, 4, 16, Math.PI * 0.8), frame, [2.7, R, 0], [0, 0, Math.PI * 0.1]);
  add(g, new THREE.TorusGeometry(R + 0.2, 0.06, 4, 16, Math.PI * 0.8), frame, [-2.7, R, 0], [0, 0, Math.PI * 0.1]);
  add(g, new THREE.SphereGeometry(0.2, 8, 6), std({ color: "#fff6c8", emissive: new THREE.Color("#fff0a8"), emissiveIntensity: 0.8 }), [1.95, 3.55, 0]);
  // wheels: a tyre, a rim, 12 spokes and a hub; they spin about z
  const wheel = () => {
    const w = new THREE.Group();
    add(w, new THREE.TorusGeometry(R, 0.14, 8, 28), dark);
    add(w, new THREE.TorusGeometry(R - 0.14, 0.05, 6, 28), rim);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI; add(w, new THREE.BoxGeometry(2 * (R - 0.15), 0.025, 0.025), rim, [0, 0, 0], [0, 0, a]); }
    add(w, new THREE.CylinderGeometry(0.17, 0.17, 0.32, 10), rim, [0, 0, 0], [Math.PI / 2, 0, 0]);
    return w;
  };
  const wf = wheel(), wr = wheel(); wf.position.set(2.7, R, 0); wr.position.set(-2.7, R, 0); g.add(wf, wr);
  // pedals and cranks
  const crankL = limb(g, frame, 0.07), crankR = limb(g, frame, 0.07), pedL = add(g, rblock(0.7, 0.12, 0.34, 0.04), dark), pedR = add(g, rblock(0.7, 0.12, 0.34, 0.04), dark);
  return { group: g, wf, wr, pedal: (ang: number, out: { L: THREE.Vector3; R: THREE.Vector3 }) => {
    const c = new THREE.Vector3(...BB), len = 0.78;
    const L = new THREE.Vector3(Math.cos(ang) * len, 1.55 + Math.sin(ang) * len, -0.62), Rr = new THREE.Vector3(Math.cos(ang + Math.PI) * len, 1.55 + Math.sin(ang + Math.PI) * len, 0.62);
    crankL(new THREE.Vector3(0, 1.55, -0.3), L, 0.07); crankR(new THREE.Vector3(0, 1.55, 0.3), Rr, 0.07);
    pedL.position.copy(L); pedR.position.copy(Rr); out.L.copy(L); out.R.copy(Rr); void c;
  } };
};

// ------------------------------------------------------------------------------------------------ the dog
type DogFace = { lid: number; mouth: number; tongue: number; brow: number; wide: number };
const DOG_FACES: Record<string, DogFace> = {
  neutral: { lid: 0.1, mouth: 0.0, tongue: 0.0, brow: 0.0, wide: 1.0 },
  smug: { lid: 0.55, mouth: 0.1, tongue: 0.0, brow: 0.5, wide: 1.0 },
  happy: { lid: 0.2, mouth: 0.6, tongue: 1.0, brow: -0.2, wide: 1.0 },
  determined: { lid: 0.35, mouth: 0.15, tongue: 0.0, brow: 0.9, wide: 1.0 },
  wow: { lid: 0.0, mouth: 0.8, tongue: 0.4, brow: -0.7, wide: 1.5 },
};

const buildDog = () => {
  const g = new THREE.Group();
  const fur = std({ color: "#d99f58", roughness: 0.9 }), furD = std({ color: "#9a6532", roughness: 0.9 }), furL = std({ color: "#efcf9c", roughness: 0.9 });
  const black = std({ color: "#15110f", roughness: 0.35 }), white = std({ color: "#fbf8ef", roughness: 0.3 }), pink = std({ color: "#e0707e", roughness: 0.5 });
  const pack = std({ color: "#1c2431", roughness: 0.8 }), packTrim = std({ color: "#e8a02c", roughness: 0.6 }), strap = std({ color: "#10151d", roughness: 0.8 });
  // torso: pivots at the hips and leans forward
  const hips = new THREE.Group(); hips.position.set(-0.9, 3.35, 0); g.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  add(torso, rblock(1.55, 2.5, 1.55, 0.55, 4), fur, [0.15, 1.25, 0]);
  add(torso, rblock(0.9, 1.7, 1.3, 0.35, 3), furL, [0.55, 1.1, 0]);                                  // pale chest
  // backpack with straps
  const bp = new THREE.Group(); bp.position.set(-0.95, 1.5, 0); torso.add(bp);
  add(bp, rblock(1.0, 2.1, 1.7, 0.3, 4), pack, [0, 0.1, 0]);
  add(bp, rblock(0.3, 1.0, 1.4, 0.12, 3), packTrim, [-0.6, -0.1, 0]);
  add(bp, rblock(0.8, 0.45, 1.5, 0.15, 3), pack, [0, 1.05, 0]);
  for (const z of [-0.5, 0.5]) add(torso, rblock(0.26, 2.0, 0.3, 0.08, 3), strap, [0.0, 1.5, z * 1.05], [0, 0, -0.15]);
  // propeller: a mast that pops out of the top of the backpack, two blades and a faint disc while it spins
  const prop = new THREE.Group(); prop.position.set(0, 1.35, 0); bp.add(prop);
  add(prop, new THREE.CylinderGeometry(0.13, 0.17, 1.5, 8), std({ color: "#9aa3ad", metalness: 0.6, roughness: 0.35 }), [0, 0.75, 0]);
  const blades = new THREE.Group(); blades.position.y = 1.55; prop.add(blades);
  add(blades, new THREE.SphereGeometry(0.28, 12, 8), std({ color: "#e8a02c", roughness: 0.4 }));
  const bladeM = std({ color: "#e8452c", roughness: 0.45 }), bladeT = std({ color: "#f4d23a", roughness: 0.45 });
  for (const s of [1, -1]) { add(blades, rblock(3.6, 0.07, 0.62, 0.03, 2), bladeM, [s * 1.95, 0, 0]); add(blades, rblock(0.8, 0.075, 0.64, 0.03, 2), bladeT, [s * 3.5, 0, 0]); }
  const discMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, fog: false });
  const dsk = new THREE.Mesh(new THREE.CircleGeometry(3.9, 28), discMat); dsk.rotation.x = -Math.PI / 2; dsk.position.y = 1.55; prop.add(dsk);
  // head with snout, nose, eyes, lids, brows, tongue and two floppy ears; it sits on the shoulders
  const neck = new THREE.Group(); neck.position.set(0.55, 2.55, 0); torso.add(neck);
  const head = new THREE.Group(); head.position.set(0.15, 0.55, 0); neck.add(head);
  add(head, rblock(1.55, 1.4, 1.55, 0.5, 4), fur, [0, 0, 0]);
  add(head, rblock(1.05, 0.7, 0.95, 0.3, 3), furL, [1.0, -0.22, 0]);                                  // muzzle
  add(head, rblock(0.34, 0.3, 0.5, 0.12, 3), black, [1.55, -0.02, 0]);                                // nose
  const jaw = new THREE.Group(); jaw.position.set(0.7, -0.5, 0); head.add(jaw);
  add(jaw, rblock(0.95, 0.2, 0.85, 0.08, 3), furL, [0.28, 0.0, 0]);
  const tongue = add(jaw, rblock(0.55, 0.09, 0.34, 0.04, 2), pink, [0.5, 0.1, 0]);
  add(head, rblock(0.8, 0.05, 0.05, 0.02, 1), black, [0.95, -0.52, 0.0]);                              // mouth line
  const eyes: { ball: THREE.Mesh; lid: THREE.Mesh; brow: THREE.Mesh; z: number }[] = [];
  for (const z of [-0.5, 0.5]) {
    const ball = add(head, new THREE.SphereGeometry(0.3, 14, 10), white, [0.62, 0.22, z], [0, 0, 0], [0.8, 1, 1]);
    add(ball, new THREE.SphereGeometry(0.15, 10, 8), black, [0.2, 0, 0]);
    add(ball, new THREE.SphereGeometry(0.045, 6, 6), white, [0.3, 0.06, z > 0 ? 0.03 : -0.03]);
    const lid = add(head, rblock(0.42, 0.34, 0.5, 0.1, 2), furD, [0.62, 0.38, z * 1.0]);
    const brow = add(head, rblock(0.3, 0.1, 0.44, 0.04, 2), furD, [0.6, 0.68, z]);
    eyes.push({ ball, lid, brow, z });
  }
  const ears: THREE.Group[] = [];
  for (const z of [-1, 1]) { const e = new THREE.Group(); e.position.set(-0.15, 0.55, z * 0.8); head.add(e); add(e, rblock(0.55, 1.15, 0.28, 0.12, 3), furD, [0, -0.5, 0]); ears.push(e); }
  // tail: three segments that wag
  const tail = [new THREE.Group(), new THREE.Group(), new THREE.Group()]; tail[0].position.set(-0.75, 0.3, 0); hips.add(tail[0]);
  tail.forEach((t, i) => { add(t, rblock(0.28 - i * 0.04, 0.8, 0.28 - i * 0.04, 0.1, 2), i === 2 ? furL : fur, [0, 0.4, 0]); if (i > 0) { t.position.set(0, 0.8, 0); tail[i - 1].add(t); } });
  // legs and arms
  const legs = [0, 1].map(() => ({ thigh: limb(g, fur, 0.27), shin: limb(g, fur, 0.22) })), arms = [0, 1].map(() => ({ up: limb(g, fur, 0.25), low: limb(g, fur, 0.21) }));
  const paws = [0, 1, 2, 3].map(() => add(g, rblock(0.62, 0.34, 0.5, 0.14, 2), furD));
  return { group: g, hips, torso, neck, head, jaw, tongue, eyes, ears, tail, legs, arms, paws, prop, blades, disc: discMat, face: (k: DogFace) => {
    for (const e of eyes) { e.lid.scale.y = 0.2 + k.lid * 0.95; e.lid.position.y = 0.62 - 0.17 * (0.2 + k.lid * 0.95) + (0.1 - k.lid * 0.1) * 0; e.ball.scale.set(0.8 * k.wide, k.wide, k.wide); e.brow.position.y = 0.72 + k.brow * 0.08; e.brow.rotation.x = e.z * k.brow * 0.5; }
    jaw.rotation.z = -k.mouth * 0.55; tongue.scale.setScalar(Math.max(0.0001, k.tongue)); tongue.visible = k.tongue > 0.01;
  } };
};

// ------------------------------------------------------------------------------------------------ registration
export const registerVehicles = (vfx: Registry<VfxBuilder>) => {
  // ---- dogCyclist: params { keys, smooth, scale, frame, faces:[{f,v}], propOpen (frame), propRate, cadence, shadow }
  vfx.add("dogCyclist", (p, seed) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? true), scale: number = p.scale ?? 0.85, cadence: number = p.cadence ?? 0.62;
    const root = new THREE.Group(), rig = new THREE.Group(); root.add(rig);
    const bike = buildBike(p.frame ?? "#c9cfd6"), dog = buildDog(); rig.add(bike.group, dog.group);
    rig.scale.setScalar(scale);
    const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: disc(), color: "#000000", transparent: true, opacity: 0.4, depthWrite: false })); blob.rotation.x = -Math.PI / 2; root.add(blob);
    const faces = ((p.faces ?? [{ f: 0, v: "neutral" }]) as { f: number; v: string }[]).slice().sort((a, b) => a.f - b.f);
    const open: number = p.propOpen ?? 1e9, rate: number = p.propRate ?? 1.1, ped = { L: new THREE.Vector3(), R: new THREE.Vector3() };
    const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), E = new THREE.Euler(0, 0, 0, "YZX");
    return { object: root, update: (f) => {
      const t = track.at(f), d = track.dist(f), ground = p.ground ?? 0;
      rig.position.copy(t.p); E.set(t.roll, t.yaw, t.pitch); rig.rotation.copy(E);
      const R = 1.35, spin = d / (R * scale);
      bike.wf.rotation.z = -spin; bike.wr.rotation.z = -spin;
      const ang = -(d / scale) * cadence * 0.5 - (f > open ? (f - open) * 0.02 : 0) * 0; bike.pedal(ang, ped);
      // face
      let fk = faces[0]; for (const q of faces) if (f >= q.f) fk = q; dog.face(DOG_FACES[fk.v] ?? DOG_FACES.neutral);
      // bounce with the pedals; the whole dog bobs a little
      const bob = 0.07 * Math.sin(ang * 2), lean = 0.2;
      dog.hips.position.y = 3.35 + bob; dog.torso.rotation.z = -lean + 0.03 * Math.sin(ang);
      dog.neck.rotation.z = lean * 0.7; dog.head.rotation.z = 0.04 * Math.sin(ang * 2 + 1);
      // legs: hips to pedals with the knee forward
      const hip = (z: number) => B.set(-0.9, 3.0 + bob, z);
      ([[ped.L, -0.62, 0], [ped.R, 0.62, 1]] as [THREE.Vector3, number, number][]).forEach(([pd, z, i]) => {
        const h = hip(z * 0.8).clone(), foot = pd.clone(); foot.y += 0.12; foot.z = z;
        const [kx, ky, ex, ey] = ik2(h.x, h.y, foot.x - 0.15, foot.y + 0.1, 1.55, 1.55, 1);
        dog.legs[i].thigh(h, A.set(kx, ky, z)); dog.legs[i].shin(A.set(kx, ky, z), C.set(ex, ey, z));
        dog.paws[i].position.set(foot.x + 0.1, foot.y + 0.05, z);
      });
      // arms: shoulders to the handlebar grips
      const sh = new THREE.Vector3(); dog.torso.updateMatrixWorld();
      ([[0, -0.62], [1, 0.62]] as [number, number][]).forEach(([i, z]) => {
        const s0 = new THREE.Vector3(0.3, 2.4, z * 0.7); dog.torso.localToWorld(s0); rig.worldToLocal(s0);
        const grip = new THREE.Vector3(1.4, 3.8, z * 1.4);
        const [ex, ey, hx, hy] = ik2(s0.x, s0.y, grip.x, grip.y, 1.45, 1.45, -1);
        dog.arms[i].up(s0, A.set(ex, ey, s0.z + z * 0.25)); dog.arms[i].low(A.set(ex, ey, s0.z + z * 0.25), C.set(hx, hy, z * 1.3));
        dog.paws[2 + i].position.set(hx + 0.05, hy - 0.1, z * 1.3);
      });
      void sh;
      // wind: floppy ears, tail and tongue
      const wind = Math.min(1.4, track.dist(f + 1) - track.dist(f)), fl = Math.sin(f * 0.7 + seed) * 0.22 * wind;
      dog.ears.forEach((e, i) => { e.rotation.z = -(0.1 + wind * 0.55) + fl * (i ? 1 : 0.7); e.rotation.x = (i ? -1 : 1) * (0.22 + Math.abs(fl) * 0.5); });
      dog.tail[0].rotation.z = 2.2 + 0.18 * Math.sin(f * 0.55); dog.tail[1].rotation.z = 0.35 + 0.25 * Math.sin(f * 0.55 - 1); dog.tail[2].rotation.z = 0.25 + 0.3 * Math.sin(f * 0.55 - 2);
      dog.tongue.rotation.z = 0.15 * Math.sin(f * 0.9);
      // propeller pops out with an overshoot and spins up
      const u = (f - open) / 8, pop = f < open ? 0 : backOut(Math.min(1, u)), spinT = Math.max(0, f - open - 3);
      dog.prop.scale.set(Math.max(0.0001, pop), Math.max(0.0001, pop), Math.max(0.0001, pop)); dog.prop.visible = pop > 0.001;
      dog.blades.rotation.y = spinT * rate * Math.min(1, spinT / 18); dog.disc.opacity = f > open + 14 ? 0.3 : 0;
      // ground shadow shrinks and fades as the dog rises
      const h = Math.max(0, t.p.y - ground), k = scale * 4.2 * (1 + h * 0.03);
      blob.position.set(t.p.x, ground + 0.04, t.p.z); blob.scale.set(k * 1.5, k, 1); (blob.material as THREE.MeshBasicMaterial).opacity = (p.shadow ?? 0.4) / (1 + h * 0.18);
    } };
  });

  // ---- policeCar: params { keys, smooth, lights (true), flash (frames per colour), text }
  vfx.add("policeCar", (p) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? false), root = new THREE.Group(), car = new THREE.Group(); root.add(car);
    const white = std({ color: "#f3f4f6", roughness: 0.28, metalness: 0.2 }), blue = std({ color: "#1d4fa6", roughness: 0.35, metalness: 0.2 }), dark = std({ color: "#17181c", roughness: 0.55 }), glass = std({ color: "#2b3a4d", roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.32, depthWrite: false });
    const chrome = std({ color: "#c9ced6", roughness: 0.25, metalness: 0.8 }), headM = std({ color: "#fff4cc", emissive: new THREE.Color("#fff0b0"), emissiveIntensity: 0.9 }), tailM = std({ color: "#d42a24", emissive: new THREE.Color("#d42a24"), emissiveIntensity: 0.6 });
    add(car, rblock(12.2, 2.5, 6.2, 0.5, 4), white, [0, 1.95, 0]);                                       // lower body
    add(car, rblock(3.9, 0.6, 6.0, 0.3, 3), white, [4.3, 3.25, 0], [0, 0, -0.08]);                        // bonnet
    add(car, rblock(2.9, 0.7, 6.0, 0.3, 3), white, [-4.7, 3.25, 0], [0, 0, 0.06]);                        // boot
    for (const z of [-1, 1]) { add(car, rblock(10.8, 0.95, 0.1, 0.04, 2), blue, [0, 2.15, z * 3.1]); add(car, rblock(9.2, 0.3, 0.1, 0.03, 2), blue, [0.3, 1.25, z * 3.12]); add(car, rblock(0.12, 1.5, 0.12, 0.04, 2), dark, [-0.7, 2.7, z * 3.14]); }  // blue band on the doors
    // lettering on the doors
    const { canvas: tc, ctx: g } = ((): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } => { const c = document.createElement("canvas"); c.width = 512; c.height = 96; return { canvas: c, ctx: c.getContext("2d")! }; })();
    g.fillStyle = "#1d4fa6"; g.fillRect(0, 0, 512, 96); g.fillStyle = "#ffffff"; g.font = "bold 64px Arial, Helvetica, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(p.text ?? "POLICE", 256, 52);
    const tt = new THREE.CanvasTexture(tc); tt.colorSpace = THREE.SRGBColorSpace;
    for (const z of [-1, 1]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 1.0), new THREE.MeshStandardMaterial({ map: tt, roughness: 0.5 })); m.position.set(0.5, 2.15, z * 3.17); m.rotation.y = z > 0 ? 0 : Math.PI; car.add(m); }
    // cabin: pillars, roof, glass (the near side, +z, is an open window so riders can lean out)
    add(car, rblock(5.6, 0.3, 5.9, 0.12, 3), white, [-0.5, 5.65, 0]);
    for (const [x, z] of [[2.2, -2.85], [2.2, 2.85], [-3.2, -2.85], [-3.2, 2.85], [-0.5, -2.9]] as [number, number][]) add(car, rblock(0.3, 2.4, 0.3, 0.08, 2), white, [x, 4.45, z]);
    add(car, new THREE.BoxGeometry(0.05, 2.3, 5.6), glass, [2.3, 4.45, 0]);                  // windscreen
    add(car, new THREE.BoxGeometry(0.05, 2.3, 5.6), glass, [-3.3, 4.45, 0]);                              // rear window
    add(car, new THREE.BoxGeometry(5.6, 2.3, 0.05), glass, [-0.5, 4.45, -2.9]);                          // far side window
    // interior
    add(car, rblock(1.1, 1.9, 5.2, 0.2, 3), dark, [-2.0, 4.0, 0]); add(car, rblock(1.6, 0.5, 5.2, 0.15, 3), dark, [-0.9, 3.3, 0]);
    add(car, rblock(1.2, 0.8, 5.4, 0.2, 3), dark, [2.0, 3.6, 0]); add(car, new THREE.TorusGeometry(0.55, 0.07, 6, 16), dark, [1.5, 4.2, -1.35], [0, Math.PI / 2 + 0.25, 0]);
    // wheels with rims that spin; arches
    const wheels: THREE.Group[] = [];
    for (const [x, z] of [[3.9, -2.7], [3.9, 2.7], [-3.9, -2.7], [-3.9, 2.7]] as [number, number][]) {
      const w = new THREE.Group(); w.position.set(x, 1.05, z); car.add(w); wheels.push(w);
      const tyre = add(w, new THREE.CylinderGeometry(1.05, 1.05, 0.8, 20), dark, [0, 0, 0], [Math.PI / 2, 0, 0]); void tyre;
      add(w, new THREE.CylinderGeometry(0.62, 0.62, 0.84, 16), chrome, [0, 0, 0], [Math.PI / 2, 0, 0]);
      for (let i = 0; i < 5; i++) add(w, new THREE.BoxGeometry(1.0, 0.06, 0.06), dark, [0, 0, z > 0 ? 0.43 : -0.43], [0, 0, (i / 5) * Math.PI]);
      add(car, new THREE.CylinderGeometry(1.3, 1.3, 0.06, 20), dark, [x, 1.05, z > 0 ? 3.13 : -3.13], [Math.PI / 2, 0, 0]);
    }
    // bumpers, grille, lights
    add(car, rblock(0.6, 0.7, 6.3, 0.2, 3), dark, [6.2, 1.2, 0]); add(car, rblock(0.6, 0.7, 6.3, 0.2, 3), dark, [-6.2, 1.2, 0]);
    add(car, rblock(0.2, 0.8, 2.8, 0.06, 2), chrome, [6.12, 2.3, 0]);
    for (const z of [-2.1, 2.1]) { add(car, rblock(0.25, 0.6, 1.1, 0.1, 2), headM, [6.1, 2.6, z]); add(car, rblock(0.25, 0.55, 1.0, 0.1, 2), tailM, [-6.1, 2.7, z]); }
    // roof light bar: red and blue domes flash in turn
    add(car, rblock(1.1, 0.32, 3.4, 0.12, 2), dark, [-0.5, 5.95, 0]);
    const blueM = std({ color: "#1a56ff", emissive: new THREE.Color("#1a56ff"), emissiveIntensity: 0 }), redM = std({ color: "#ff2a1a", emissive: new THREE.Color("#ff2a1a"), emissiveIntensity: 0 });
    add(car, new THREE.SphereGeometry(0.62, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), blueM, [-0.5, 6.05, 1.0], [0, 0, 0], [1, 0.8, 1]);
    add(car, new THREE.SphereGeometry(0.62, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), redM, [-0.5, 6.05, -1.0], [0, 0, 0], [1, 0.8, 1]);
    const lights: THREE.PointLight[] = [];
    if (p.lights !== false) for (const [c, z] of [["#2a5cff", 3.4], ["#ff2a20", -3.4]] as [string, number][]) { const l = new THREE.PointLight(c, 0, 26, 1.6); l.position.set(-0.5, 6.6, z); car.add(l); lights.push(l); }
    const gap: number = p.flash ?? 3, on: boolean = p.siren !== false;
    return { object: root, update: (f) => {
      const t = track.at(f), d = track.dist(f);
      car.position.copy(t.p); car.rotation.set(t.roll, t.yaw, t.pitch, "YZX");
      wheels.forEach((w) => { w.rotation.z = -d / 1.05; });
      const phase = on ? Math.floor(f / gap) % 2 : -1, a = phase === 0 ? 1 : 0, b = phase === 1 ? 1 : 0;
      blueM.emissiveIntensity = a * 2.2 + 0.1; redM.emissiveIntensity = b * 2.2 + 0.1;
      if (lights.length) { lights[0].intensity = a * (p.glow ?? 40); lights[1].intensity = b * (p.glow ?? 40); }
    } };
  });

  // ---- bird: a small block bird flapping along a path
  vfx.add("bird", (p, seed) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? true), g = new THREE.Group(), body = new THREE.Group(); g.add(body);
    const col = std({ color: p.color ?? "#8c929c" }), belly = std({ color: "#d9dce2" }), beak = std({ color: "#f0b030" }), eye = std({ color: "#101010" });
    add(body, rblock(1.1, 0.7, 0.7, 0.28, 3), col); add(body, rblock(0.55, 0.5, 0.55, 0.2, 3), col, [0.62, 0.22, 0]); add(body, rblock(0.3, 0.12, 0.2, 0.04, 2), beak, [1.0, 0.18, 0]); add(body, rblock(0.8, 0.3, 0.5, 0.1, 2), belly, [0, -0.2, 0]);
    add(body, rblock(0.6, 0.1, 0.3, 0.04, 2), col, [-0.85, 0.05, 0]);
    for (const z of [-0.2, 0.2]) add(body, new THREE.SphereGeometry(0.07, 6, 5), eye, [0.8, 0.32, z]);
    const wings = [-1, 1].map((s) => { const w = new THREE.Group(); w.position.set(0, 0.25, s * 0.3); body.add(w); add(w, rblock(0.6, 0.08, 1.2, 0.03, 2), col, [0, 0, s * 0.6]); return { w, s }; });
    const scale: number = p.scale ?? 1.4; g.scale.setScalar(scale);
    return { object: g, update: (f) => { const t = track.at(f); g.position.copy(t.p); g.rotation.set(0, t.yaw, 0); const a = Math.sin(f * 0.9 + seed) * 0.9; wings.forEach(({ w, s }) => { w.rotation.x = -s * a; }); body.position.y = Math.sin(f * 0.9 + seed) * 0.15; } };
  });

  // ---- speedLines: thin white streaks sliding past something that moves along `keys`
  vfx.add("speedLines", (p, seed) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? true), n: number = p.count ?? 24, r = rng(seed + 3), from: number = p.from ?? 0, to: number = p.to ?? 1e9, rel: number = p.rel ?? 1.4, span: number = p.span ?? 22;
    const spread = (p.spread ?? [3.5, 5, 6]) as number[], len: number = p.length ?? 4;
    const mat = new THREE.MeshBasicMaterial({ color: p.color ?? "#ffffff", transparent: true, opacity: 0.55, depthWrite: false, fog: false });
    const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.09, 0.09), mat, n); mesh.frustumCulled = false;
    const who = Array.from({ length: n }, () => ({ x: r() * span, y: (p.y0 ?? 0.8) + r() * spread[1], z: (r() - 0.5) * 2 * spread[2], k: 0.6 + r() * 0.8, l: len * (0.6 + r() * 0.9) }));
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler(0, 0, 0);
    return { object: mesh, update: (f) => {
      const on = Math.min(1, Math.max(0, (f - from) / 6)) * Math.min(1, Math.max(0, (to - f) / 6)), t = track.at(f);
      mat.opacity = 0.55 * on; mesh.visible = on > 0.001;
      who.forEach((w, i) => {
        const x = (((w.x - f * rel * w.k) % span) + span) % span - span / 2;
        E.set(0, t.yaw, 0); Q.setFromEuler(E);
        V.set(x * 1.0, w.y, w.z).applyQuaternion(Q).add(t.p); V.y = w.y + t.p.y; S.set(w.l, 1, 1);
        mesh.setMatrixAt(i, M.compose(V, Q, S));
      });
      mesh.instanceMatrix.needsUpdate = true;
    } };
  });

  // ---- smokeTrail: puffs left behind something on a path between frames `from` and `to`
  vfx.add("smokeTrail", (p, seed) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? false), from: number = p.from ?? 0, to: number = p.to ?? 60, gap: number = p.gap ?? 1.5, life: number = p.life ?? 26;
    const off = (p.offset ?? [-6, 0.6, 0]) as number[], size: number = p.size ?? 3, grow: number = p.grow ?? 2.4, rise: number = p.rise ?? 2.5, op: number = p.opacity ?? 0.45, spread: number = p.spread ?? 1.6;
    const n = Math.max(1, Math.floor((to - from) / gap) + 1), g = new THREE.Group(), r = rng(seed + 9);
    const puffs = Array.from({ length: n }, (_, k) => {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: p.color ?? "#d9d6d0", transparent: true, depthWrite: false, opacity: 0 })); g.add(s);
      const sp = from + k * gap, t = track.at(sp), c = Math.cos(t.yaw), si = Math.sin(t.yaw);
      const base = new THREE.Vector3(t.p.x + off[0] * c + off[2] * si, t.p.y + off[1], t.p.z - off[0] * si + off[2] * c);
      return { s, sp, base, dx: (r() - 0.5) * spread, dz: (r() - 0.5) * spread, k: 0.8 + r() * 0.5 };
    });
    return { object: g, update: (f) => {
      for (const q of puffs) {
        const age = f - q.sp, u = age / life;
        if (age < 0 || u > 1) { q.s.visible = false; continue; }
        q.s.visible = true; q.s.position.set(q.base.x + q.dx * u * 3, q.base.y + u * rise * q.k, q.base.z + q.dz * u * 3);
        q.s.scale.setScalar(size * (0.5 + grow * u) * q.k); q.s.material.opacity = op * Math.pow(1 - u, 1.3) * Math.min(1, age / 3);
      }
    } };
  });
};
