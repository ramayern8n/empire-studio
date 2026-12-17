// Studio Empire series: animated props built from data, plus confetti, debris, smoke and blocky fire.
// Everything is a pure function of the shot's frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { items as gameItems } from "../roblox/data";
import type { Vfx } from "./index";

type V3 = [number, number, number];
type Key = { f: number; pos?: V3; rot?: V3; scale?: number | V3; ease?: string };
export type PropNode = {
  pos?: V3; rot?: V3; scale?: number | V3;
  keys?: Key[];
  /** frames between which the node is drawn */
  show?: [number, number];
  /** degrees per frame */
  spin?: V3;
  /** sine movement: amplitude vector and period in frames */
  bob?: { amp: V3; period: number };
  /** degrees of sine swing about the node's own origin */
  swing?: { amp: V3; period: number };
  items?: Item[];
  parts?: PropNode[];
  /** a prop exported from the game, by node name (pack, goldcam, goldcam_1, cinecam), centred on the node */
  model?: string;
  /** light of its own for that model, 0..1 */
  lit?: number;
  /** colour multiplied over that model */
  tint?: string;
  /** an even colour of light added to the model, to lift dark art */
  glaze?: string;
};
type Item = {
  shape?: "box" | "cyl" | "sphere" | "cone" | "torus" | "card" | "ico";
  size?: V3; pos?: V3; rot?: V3; color?: string; glow?: number; metal?: number; rough?: number; opacity?: number;
  text?: string; textColor?: string; bg?: string; border?: string;
};

const d2r = THREE.MathUtils.degToRad;
const trip = (s: number | V3 | undefined, d = 1): V3 => (s === undefined ? [d, d, d] : typeof s === "number" ? [s, s, s] : s);

const cardTexture = (it: Item, w: number, h: number) => {
  const k = 512 / Math.max(w, h), c = document.createElement("canvas");
  c.width = Math.max(8, Math.round(w * k)); c.height = Math.max(8, Math.round(h * k));
  const g = c.getContext("2d")!;
  if (it.bg) { g.fillStyle = it.bg; g.fillRect(0, 0, c.width, c.height); }
  if (it.border) { g.strokeStyle = it.border; g.lineWidth = Math.min(c.width, c.height) * 0.07; g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, c.width - g.lineWidth, c.height - g.lineWidth); }
  const rows = (it.text ?? "").split("\n");
  let size = (c.height / rows.length) * 0.7;
  const font = () => `800 ${size}px "Arial Black", "Segoe UI", sans-serif`;
  g.font = font();
  const widest = Math.max(1, ...rows.map((r) => g.measureText(r).width));
  if (widest > c.width * 0.88) { size *= (c.width * 0.88) / widest; g.font = font(); }
  g.fillStyle = it.textColor ?? "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle";
  rows.forEach((r, i) => g.fillText(r, c.width / 2, (c.height * (i + 0.5)) / rows.length));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};

const itemMesh = (it: Item) => {
  const s = it.size ?? [1, 1, 1], shape = it.shape ?? "box";
  const geo =
    shape === "cyl" ? new THREE.CylinderGeometry(s[0] / 2, s[2] / 2, s[1], 24)
    : shape === "cone" ? new THREE.ConeGeometry(s[0] / 2, s[1], 16)
    : shape === "sphere" ? new THREE.SphereGeometry(0.5, 28, 18).scale(s[0], s[1], s[2])
    : shape === "ico" ? new THREE.IcosahedronGeometry(0.5, 0).scale(s[0], s[1], s[2])
    : shape === "torus" ? new THREE.TorusGeometry(s[0] / 2, s[1] / 2, 10, 32)
    : shape === "card" ? new THREE.PlaneGeometry(s[0], s[1])
    : new THREE.BoxGeometry(s[0], s[1], s[2]);
  const opacity = it.opacity ?? 1;
  const mat = shape === "card"
    ? new THREE.MeshBasicMaterial({ map: cardTexture(it, s[0], s[1]), color: "#d4d4d4", transparent: true, opacity, side: THREE.DoubleSide, toneMapped: false })
    : new THREE.MeshStandardMaterial({
        color: it.color ?? "#8a7a6a", roughness: it.rough ?? 0.75, metalness: it.metal ?? 0, transparent: opacity < 1, opacity, depthWrite: opacity >= 1,
        emissive: it.glow ? new THREE.Color(it.color ?? "#ffffff") : new THREE.Color(0), emissiveIntensity: it.glow ?? 0,
      });
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...(it.pos ?? [0, 0, 0]));
  if (it.rot) m.rotation.set(d2r(it.rot[0]), d2r(it.rot[1]), d2r(it.rot[2]));
  m.castShadow = opacity > 0.6 && shape !== "card";
  m.receiveShadow = shape !== "card";
  return m;
};

const sample = (keys: Key[], f: number, field: "pos" | "rot" | "scale", fallback: V3): V3 => {
  const list = keys.filter((k) => k[field] !== undefined);
  if (!list.length) return fallback;
  if (f <= list[0].f) return trip(list[0][field] as V3 | number);
  for (let i = 1; i < list.length; i++) {
    const a = list[i - 1], b = list[i];
    if (f <= b.f) {
      const u = ease(b.ease ?? "linear", (f - a.f) / Math.max(1e-4, b.f - a.f));
      const x = trip(a[field] as V3 | number), y = trip(b[field] as V3 | number);
      return [x[0] + (y[0] - x[0]) * u, x[1] + (y[1] - x[1]) * u, x[2] + (y[2] - x[2]) * u];
    }
  }
  return trip(list[list.length - 1][field] as V3 | number);
};

const node = (spec: PropNode): { object: THREE.Group; update: (f: number) => void } => {
  const object = new THREE.Group();
  for (const it of spec.items ?? []) object.add(itemMesh(it));
  if (spec.model) {
    const src = gameItems.get(spec.model);
    if (src) {
      const copy = src.clone(true);
      if (spec.lit || spec.tint || spec.glaze) copy.traverse((o) => {   // the art stays readable in the dark soundstage
        const m = o as THREE.Mesh;
        if (!m.isMesh) return;
        const mat = (m.material as THREE.MeshStandardMaterial).clone();
        if (spec.tint) mat.color.set(spec.tint);
        if (spec.lit) { mat.emissive = new THREE.Color(spec.tint ?? "#ffffff"); mat.emissiveMap = mat.map; mat.emissiveIntensity = spec.lit; }
        if (spec.glaze) { mat.emissive = new THREE.Color(spec.glaze); mat.emissiveMap = null; mat.emissiveIntensity = 1; }
        m.material = mat;
      });
      object.add(copy);
    }
  }
  const kids = (spec.parts ?? []).map(node);
  for (const k of kids) object.add(k.object);
  const p0 = spec.pos ?? [0, 0, 0], r0 = spec.rot ?? [0, 0, 0], s0 = trip(spec.scale);
  const update = (f: number) => {
    object.visible = !spec.show || (f >= spec.show[0] && f < spec.show[1]);
    const keys = spec.keys ?? [];
    const p = sample(keys, f, "pos", p0), r = sample(keys, f, "rot", r0), s = sample(keys, f, "scale", s0);
    const wave = (period: number) => Math.sin((f / period) * Math.PI * 2);
    const b = spec.bob ? wave(spec.bob.period) : 0, w = spec.swing ? wave(spec.swing.period) : 0;
    object.position.set(p[0] + (spec.bob?.amp[0] ?? 0) * b, p[1] + (spec.bob?.amp[1] ?? 0) * b, p[2] + (spec.bob?.amp[2] ?? 0) * b);
    object.rotation.set(...([0, 1, 2].map((i) => d2r(r[i] + (spec.spin?.[i] ?? 0) * f + (spec.swing?.amp[i] ?? 0) * w)) as V3));
    object.scale.set(Math.max(1e-4, s[0]), Math.max(1e-4, s[1]), Math.max(1e-4, s[2]));
    for (const k of kids) k.update(f);
  };
  return { object, update };
};

/** `on`: "head" (with headOf), "chest" (with bodyOf) or "hands" (with handOf) makes the prop ride on that actor;
 *  `at` is then the offset from the anchor. */
export const buildSeProp = (p: Record<string, any>): Vfx => {
  const root = node(p as PropNode);
  const object = new THREE.Group();
  object.add(root.object);
  const on = p.on as string | undefined, at = (p.at ?? [0, 0, 0]) as V3, turn = (p.turn ?? 0) as number;
  const offset = new THREE.Matrix4().makeTranslation(...at);
  return {
    object,
    update: (f) => {
      root.update(f);
      if (on === "head" || on === "chest") {
        const m = on === "head" ? (object.userData.head as THREE.Matrix4 | undefined) : (object.userData.body?.chest as THREE.Matrix4 | undefined);
        if (!m) return;
        object.matrixAutoUpdate = false;
        object.matrix.copy(m).multiply(offset);
        object.matrixWorldNeedsUpdate = true;
      } else if (on === "hands") {
        const h = object.userData.hands as THREE.Vector3[] | undefined;
        if (!h?.length) return;
        object.position.set(0, 0, 0);
        for (const v of h) object.position.add(v);
        object.position.divideScalar(h.length);
        object.position.x += at[0]; object.position.y += at[1]; object.position.z += at[2];
        object.rotation.y = d2r(turn);
      }
    },
  };
};

export const buildSeConfetti = (p: Record<string, any>, seed: number): Vfx => {
  const n = p.count ?? 260, from = (p.from ?? 0) as number, c = (p.center ?? [0, 14, 0]) as V3, box = (p.box ?? [30, 6, 20]) as V3;
  const colors = (p.colors ?? ["#ffd23c", "#ff5a50", "#3fb2ff", "#5dff7a", "#ffffff"]) as string[];
  const r = rng(seed);
  const mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.34, 0.5), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false }), n);
  const items = Array.from({ length: n }, (_, i) => {
    mesh.setColorAt(i, new THREE.Color(colors[Math.floor(r() * colors.length)]));
    return { x: c[0] + (r() - 0.5) * box[0], y: c[1] + (r() - 0.5) * box[1], z: c[2] + (r() - 0.5) * box[2], v: 0.09 + r() * 0.12, a: r() * 6.28, w: 0.1 + r() * 0.3 };
  });
  mesh.frustumCulled = false;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  return {
    object: mesh,
    update: (f) => {
      const t = f - from;
      mesh.visible = t >= 0;
      items.forEach((it, i) => {
        const y = it.y - it.v * t;
        q.setFromEuler(e.set(it.a + t * it.w, it.a * 2 + t * it.w * 0.7, it.a));
        m.compose(v.set(it.x + Math.sin(it.a + t * 0.09) * 0.8, y < 0.1 ? 0.1 : y, it.z + Math.cos(it.a + t * 0.07) * 0.8), q, one);
        mesh.setMatrixAt(i, m);
      });
      mesh.instanceMatrix.needsUpdate = true;
    },
  };
};

export const buildSeDebris = (p: Record<string, any>, seed: number): Vfx => {
  const n = p.count ?? 70, from = (p.from ?? 0) as number, c = (p.center ?? [0, 4, 0]) as V3, power = (p.power ?? 1) as number, size = (p.size ?? 0.9) as number;
  const colors = (p.colors ?? ["#c9b08a", "#8a7a6a", "#3a3c44"]) as string[], ground = (p.ground ?? 0) as number;
  const r = rng(seed);
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ roughness: 0.85 }), n);
  const items = Array.from({ length: n }, (_, i) => {
    mesh.setColorAt(i, new THREE.Color(colors[Math.floor(r() * colors.length)]));
    const a = r() * 6.28, h = (0.15 + r() * 0.55) * power;
    return { vx: Math.cos(a) * h, vz: Math.sin(a) * h, vy: (0.25 + r() * 0.75) * power, s: size * (0.35 + r()), a: r() * 6.28, w: (r() - 0.5) * 0.6, d: r() * 3 };
  });
  mesh.castShadow = true;
  mesh.frustumCulled = false;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), s = new THREE.Vector3();
  const G = 0.045;
  return {
    object: mesh,
    update: (f) => {
      const t = f - from;
      mesh.visible = t >= 0;
      if (t < 0) return;
      items.forEach((it, i) => {
        const k = Math.max(0, t - it.d);
        // time it takes to land: the piece then stays where it fell
        const land = (it.vy + Math.sqrt(it.vy * it.vy + 2 * G * Math.max(0, c[1] - ground))) / G, u = Math.min(k, land);
        q.setFromEuler(e.set(it.a + u * it.w, it.a + u * it.w * 1.3, it.a));
        m.compose(v.set(c[0] + it.vx * u, Math.max(ground + it.s * 0.3, c[1] + it.vy * u - (G / 2) * u * u), c[2] + it.vz * u), q, s.setScalar(it.s));
        mesh.setMatrixAt(i, m);
      });
      mesh.instanceMatrix.needsUpdate = true;
    },
  };
};

let puff: THREE.Texture | null = null;
export const buildSeSmoke = (p: Record<string, any>, seed: number): Vfx => {
  const n = p.count ?? 26, from = (p.from ?? 0) as number, c = (p.center ?? [0, 1, 0]) as V3, spread = (p.spread ?? 3) as number;
  const rise = (p.rise ?? 0.08) as number, size = (p.size ?? 4) as number, life = (p.life ?? 45) as number, loop = p.loop !== false;
  puff ??= softDiscTexture(128, 0.35);
  const r = rng(seed), g = new THREE.Group();
  const items = Array.from({ length: n }, () => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puff, color: p.color ?? "#b8b4ae", transparent: true, depthWrite: false }));
    g.add(s);
    return { s, x: (r() - 0.5) * spread, z: (r() - 0.5) * spread, born: r() * life, k: 0.6 + r() * 0.8, side: (r() - 0.5) * 0.05 };
  });
  return {
    object: g,
    update: (f) => {
      const t = f - from;
      g.visible = t >= 0;
      for (const it of items) {
        let age = t - (loop ? it.born : it.born * 0.2);
        if (loop && t >= 0) age = ((age % life) + life) % life;
        const u = age / life;
        it.s.visible = u >= 0 && u <= 1;
        const grow = size * it.k * (0.35 + u);
        it.s.position.set(c[0] + it.x + it.side * age, c[1] + rise * age * it.k, c[2] + it.z);
        it.s.scale.set(grow, grow, 1);
        (it.s.material as THREE.SpriteMaterial).opacity = (p.opacity ?? 0.7) * Math.max(0, 1 - u) * Math.min(1, u * 6);
      }
    },
  };
};

/** blocky fire: flickering cubes rising, orange to yellow, with a warm light */
export const buildSeFire = (p: Record<string, any>, seed: number): Vfx => {
  const n = p.count ?? 60, from = (p.from ?? 0) as number, c = (p.center ?? [0, 0, 0]) as V3, width = (p.width ?? 2) as number, height = (p.height ?? 4) as number;
  const r = rng(seed), g = new THREE.Group();
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const colors = ["#ff3d12", "#ff7a14", "#ffb31e", "#ffe45c"];
  const items = Array.from({ length: n }, () => {
    const hot = r();
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(colors[Math.floor(hot * colors.length)]).multiplyScalar(1.6), transparent: true, opacity: 0.92 }));
    g.add(m);
    return { m, x: (r() - 0.5) * width, z: (r() - 0.5) * width * 0.6, born: r() * 30, s: 0.25 + r() * 0.55, life: 12 + r() * 18 };
  });
  const light = new THREE.PointLight("#ff8a30", 0, height * 7, 1.6);
  light.position.set(c[0], c[1] + height * 0.6, c[2]);
  g.add(light);
  return {
    object: g,
    update: (f) => {
      const t = f - from;
      g.visible = t >= 0;
      for (const it of items) {
        const u = (((t + it.born) % it.life) + it.life) % it.life / it.life;
        const s = it.s * (1 - u * 0.8) * Math.min(1, t / 10 + 0.2);
        it.m.position.set(c[0] + it.x * (1 - u * 0.6) + Math.sin(f * 0.3 + it.born) * 0.12, c[1] + u * height * (0.5 + it.s), c[2] + it.z * (1 - u * 0.5));
        it.m.scale.setScalar(Math.max(0.01, s));
        it.m.rotation.set(f * 0.11 + it.born, f * 0.17 + it.born, 0);
      }
      light.intensity = t < 0 ? 0 : height * 9 * (0.85 + 0.15 * Math.sin(f * 0.9));
    },
  };
};

/** turning light rays and a soft halo behind something: the rarity of a pack, a star arriving */
export const buildSeRays = (p: Record<string, any>, seed: number): Vfx => {
  const n = p.count ?? 14, from = (p.from ?? 0) as number, to = (p.to ?? 1e9) as number, c = (p.center ?? [0, 6, 0]) as V3;
  const size = (p.size ?? 9) as number, strength = (p.strength ?? 0.55) as number, turn = (p.turn ?? 0.012) as number;
  const color = new THREE.Color(p.color ?? "#ffc53d"), r = rng(seed), g = new THREE.Group(), fan = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: strength, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + r() * 0.2, w = 0.07 + r() * 0.1, len = size * (0.55 + r() * 0.45);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, Math.cos(a - w) * len, Math.sin(a - w) * len, 0, Math.cos(a + w) * len, Math.sin(a + w) * len, 0], 3));
    fan.add(new THREE.Mesh(geo, mat));
  }
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color, transparent: true, opacity: strength, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  halo.scale.set(size * 0.9, size * 0.9, 1);
  g.add(fan, halo);
  g.position.set(...c);
  const behind = (p.behind ?? 0) as number, away = new THREE.Vector3();
  return {
    object: g,
    update: (f, camera) => {
      g.visible = f >= from && f < to;
      if (!g.visible) return;
      if (camera) {
        g.quaternion.copy(camera.quaternion);
        camera.getWorldDirection(away);
        g.position.set(...c).addScaledVector(away, behind);
      }
      fan.rotation.z = f * turn;
      const k = Math.min(1, (f - from) / 6 + 0.15);
      fan.scale.setScalar(k * (1 + 0.04 * Math.sin(f * 0.4)));
    },
  };
};
