// Effects for the funny-remix "car walk": a `world` anchor (to fly an actor along keys), the white pants held open,
// an animated swing seat, two tyre tracks drawn along a path, wood chips thrown from under a driver and dust/smoke
// puffs. All are pure functions of the frame.
import * as THREE from "three";
import { evalTrack } from "../core/ease";
import { hash01 } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P = { f: number; pos: [number, number] };
/** position on a path of {f, pos:[x,z]} keys */
const on = (keys: P[], f: number): [number, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  const u = a === b || b.f === a.f ? 0 : Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
  return [a.pos[0] + (b.pos[0] - a.pos[0]) * u, a.pos[1] + (b.pos[1] - a.pos[1]) * u];
};
const flat = (color: string, roughness = 0.85) => new THREE.MeshStandardMaterial({ color, roughness });

export const buildWorldAnchor = (): Vfx => {
  const g = new THREE.Group();
  return { object: g, anchors: { world: g }, update: () => {} };
};

/** the white trousers, held by the waist, legs hanging; gone from the frame `until` (they are on him now) */
export const buildOpenPants = (p: Record<string, any>): Vfx => {
  const at = (p.pos ?? [0, 3, 0]) as [number, number, number], until = (p.until as number) ?? 1e9;
  const root = new THREE.Group(); root.position.set(...at);
  const cloth = flat((p.color as string) ?? "#f4f2ec", 0.9), seam = flat("#d5d1c6", 0.9), dark = flat("#4a4640", 1);
  const add = (parent: THREE.Object3D, m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o;
  };
  // waistband: an open frame, dark inside
  for (const z of [-0.68, 0.68]) add(root, seam, 2.15, 0.28, 0.14, 0, 0, z);
  for (const x of [-1.03, 1.03]) add(root, seam, 0.14, 0.28, 1.36, x, 0, 0);
  for (const z of [-0.6, 0.6]) add(root, cloth, 2.0, 0.85, 0.12, 0, -0.54, z);
  for (const x of [-0.94, 0.94]) add(root, cloth, 0.12, 0.85, 1.2, x, -0.54, 0);
  add(root, dark, 1.8, 0.05, 1.1, 0, -0.5, 0);
  const legs = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 0.52, -0.95, 0); root.add(g);
    add(g, cloth, 0.86, 1.9, 0.8, 0, -0.9, 0); add(g, seam, 0.92, 0.2, 0.86, 0, -1.8, 0); add(g, seam, 0.05, 1.8, 0.82, s * 0.43, -0.9, 0);
    return g;
  });
  return {
    object: root,
    update: (f) => {
      root.visible = f < until;
      legs.forEach((g, i) => { g.rotation.x = Math.sin(f * 0.16 + i * 1.7) * 0.09; g.rotation.z = Math.sin(f * 0.11 + i) * 0.05; });
    },
  };
};

/** one swing seat on chains, turning about its beam; `keys` [{f, v: degrees, ease}] (+ = forward, to +z). Anchor `seat` */
export const buildSwingSeat = (p: Record<string, any>): Vfx => {
  const at = (p.pos ?? [0, 13, -14]) as [number, number, number], len = (p.length as number) ?? 10, keys = p.keys ?? [{ f: 0, v: 0 }];
  const root = new THREE.Group(); root.position.set(...at);
  const arm = new THREE.Group(); root.add(arm);
  const chain = new THREE.MeshStandardMaterial({ color: "#8c919c", metalness: 0.7, roughness: 0.35 });
  for (const s of [-1, 1]) {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, len, 8), chain); c.position.set(s * 0.95, -len / 2, 0); c.castShadow = true; arm.add(c);
    for (let y = 0.6; y < len - 0.4; y += 0.55) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.035, 6, 10), chain); l.position.set(s * 0.95, -y, 0); l.rotation.y = (y * 7) % 2 > 1 ? 0 : Math.PI / 2; arm.add(l); }
  }
  const seat = new THREE.Group(); seat.position.y = -len; arm.add(seat);
  const board = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.18, 0.75), flat("#1f1e24", 0.6)); board.castShadow = true; seat.add(board);
  return { object: root, anchors: { seat }, update: (f) => { arm.rotation.x = -THREE.MathUtils.degToRad(evalTrack(keys.map((k: any) => ({ ...k, ease: k.ease ?? "linear" })), f)); } };
};

/** two dark tread stripes on the ground along `keys`, appearing as the driver passes (negative frames = already there) */
export const buildTireTracks = (p: Record<string, any>): Vfx => {
  const keys: P[] = p.keys, half = (p.half as number) ?? 0.5, STEP = 0.2;
  const marks: { x: number; z: number; a: number; f: number; k: number }[] = [];
  let n = 0;
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i], dx = b.pos[0] - a.pos[0], dz = b.pos[1] - a.pos[1], len = Math.hypot(dx, dz);
    if (len < 1e-3) continue;
    const ang = Math.atan2(dx, dz), steps = Math.ceil(len / STEP);
    for (let s = 0; s < steps; s++, n++) {
      const u = s / steps;
      for (const side of [-1, 1]) marks.push({ x: a.pos[0] + dx * u + Math.cos(ang) * half * side, z: a.pos[1] + dz * u - Math.sin(ang) * half * side, a: ang, f: a.f + (b.f - a.f) * u, k: n });
    }
  }
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.02, 0.17), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.82, depthWrite: false }), Math.max(1, marks.length));
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  marks.forEach((t, i) => {
    mesh.setMatrixAt(i, m.compose(new THREE.Vector3(t.x, 0.085 + (i % 7) * 0.001, t.z), q.setFromAxisAngle(up, t.a), one));
    mesh.setColorAt(i, new THREE.Color(t.k % 2 ? "#170d07" : "#3a2414"));
  });
  mesh.frustumCulled = false;
  const g = new THREE.Group(); g.add(mesh);
  return { object: g, update: (f) => { let c = 0; while (c < marks.length && marks[c].f <= f) c++; mesh.count = c; } };
};

/** wood chips kicked up from the path between frames f0 and f1, `rate` per frame; they land and stay */
export const buildWoodChips = (p: Record<string, any>, seed: number): Vfx => {
  const keys: P[] = p.keys, f0 = p.f0 as number, f1 = p.f1 as number, rate = (p.rate as number) ?? 6, power = (p.power as number) ?? 1;
  const N = Math.max(1, Math.ceil((f1 - f0) * rate));
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.34, 0.08, 0.14), flat("#ffffff", 1), N);
  const cols = ["#a7805a", "#8f6a48", "#c09a72", "#75553a", "#d2b38a"];
  for (let i = 0; i < N; i++) mesh.setColorAt(i, new THREE.Color(cols[i % cols.length]));
  mesh.castShadow = true; mesh.frustumCulled = false;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), v = new THREE.Vector3();
  const g = new THREE.Group(); g.add(mesh);
  return {
    object: g,
    update: (f) => {
      for (let i = 0; i < N; i++) {
        const born = f0 + i / rate, age = f - born;
        if (age < 0) { mesh.setMatrixAt(i, m.makeScale(0, 0, 0)); continue; }
        const [x, z] = on(keys, born), a = hash01(seed + i, 1) * Math.PI * 2, out = (0.08 + hash01(seed + i, 2) * 0.22) * power, up = (0.18 + hash01(seed + i, 3) * 0.34) * power;
        const G = 0.028, land = (up + Math.sqrt(up * up + 4 * (G / 2) * 0.4)) / G, t = Math.min(age, land);
        v.set(x + Math.cos(a) * out * t, Math.max(0.06, 0.4 + up * t - (G / 2) * t * t), z + Math.sin(a) * out * t);
        e.set(t * 0.4 * hash01(seed + i, 4), a + t * 0.2, t * 0.3 * hash01(seed + i, 5));
        mesh.setMatrixAt(i, m.compose(v, q.setFromEuler(e), s.setScalar(0.7 + hash01(seed + i, 6) * 0.7)));
      }
      mesh.instanceMatrix.needsUpdate = true;
    },
  };
};

let DISC: THREE.Texture | null = null;
/** soft puffs born on the path between f0 and f1; each grows, rises and fades over `life` frames */
export const buildPuffs = (p: Record<string, any>, seed: number): Vfx => {
  const keys: P[] = p.keys, f0 = p.f0 as number, f1 = p.f1 as number, rate = (p.rate as number) ?? 1, life = (p.life as number) ?? 24;
  const size = (p.size as number) ?? 1.6, rise = (p.rise as number) ?? 1.6, opacity = (p.opacity as number) ?? 0.55, y = (p.y as number) ?? 0.5;
  const N = Math.max(1, Math.min(160, Math.ceil((f1 - f0) * rate)));
  const g = new THREE.Group(), tex = (DISC ??= softDiscTexture(128, 0.05));
  const puffs = Array.from({ length: N }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: (p.color as string) ?? "#e4ddd2", transparent: true, depthWrite: false, opacity: 0 })); g.add(s); return s; });
  return {
    object: g,
    update: (f) => {
      puffs.forEach((s, i) => {
        const born = f0 + (i / N) * (f1 - f0), u = (f - born) / life;
        if (u < 0 || u > 1) { s.visible = false; return; }
        const [x, z] = on(keys, born), a = hash01(seed + i, 1) * Math.PI * 2, spread = (0.3 + hash01(seed + i, 2)) * (p.spread ?? 0.9);
        s.visible = true;
        s.position.set(x + Math.cos(a) * spread * (0.4 + u), y + u * rise * (0.6 + hash01(seed + i, 3)), z + Math.sin(a) * spread * (0.4 + u));
        s.scale.setScalar(size * (0.45 + u));
        s.material.opacity = opacity * (1 - u) * Math.min(1, u * 6);
      });
    },
  };
};

/** the amber turn signal on a raised foot: blinks while its frames last; `keys` place it */
export const buildBlinker = (p: Record<string, any>): Vfx => {
  const keys: { f: number; pos: [number, number]; y?: number }[] = p.keys, f0 = p.f0 as number, f1 = p.f1 as number, y = (p.y as number) ?? 1.6;
  const g = new THREE.Group(), tex = (DISC ??= softDiscTexture(128, 0.05));
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffb018").multiplyScalar(2.2) }));
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: new THREE.Color("#ffa000").multiplyScalar(1.6), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, depthTest: false }));
  glow.scale.setScalar(1.4); g.add(lamp, glow);
  return { object: g, update: (f) => { g.visible = f >= f0 && f <= f1 && Math.floor((f - f0) / 6) % 2 === 0; const [x, z] = on(keys, f); g.position.set(x, y, z); } };
};

/** torn strips of the pants left lying on the ground: `spots` [[x, z, turn]] */
export const buildScraps = (p: Record<string, any>, seed: number): Vfx => {
  const g = new THREE.Group(), cloth = flat((p.color as string) ?? "#ece8dc", 0.95), dirt = flat("#4a3c30", 1);
  (p.spots as [number, number, number][]).forEach(([x, z, a], i) => {
    const s = new THREE.Group(); s.position.set(x, 0.12, z); s.rotation.y = a; g.add(s);
    for (let k = 0; k < 3; k++) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.75 - k * 0.14, 0.07, 0.34), k === 2 ? dirt : cloth);
      m.position.set((hash01(seed + i, k) - 0.5) * 0.6, k * 0.035, (k - 1) * 0.24); m.rotation.y = (hash01(seed + i, k + 7) - 0.5) * 1.6; m.castShadow = true; s.add(m);
    }
  });
  return { object: g, update: () => {} };
};
