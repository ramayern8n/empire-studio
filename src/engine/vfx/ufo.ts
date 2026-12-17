// funny-ooo-abduction: `ufo` (saucer), `tractorBeam` (the green light that lifts), `alien` (one smooth little body with
// big eyes and a singing mouth) and `soundRings` (the "ooooo" seen leaving a mouth). Everything comes from the frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import { meshSdf } from "./toad";
import type { Vfx } from "./index";

type V3 = [number, number, number];
type K = { f: number; pos: V3; ease?: string };
type N = { f: number; v: number; ease?: string };
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));
const additive = (color: string, gain: number, opacity = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(gain), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, fog: false, side: THREE.DoubleSide });
const sprite = (color: string, gain: number, size: number) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: new THREE.Color(color).multiplyScalar(gain), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); s.scale.set(size, size, 1); return s; };

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b ? 0 : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};
const posAt = (keys: K[], f: number, out: THREE.Vector3) => { const [a, b, u] = span(keys, f); return out.fromArray(a.pos).lerp(new THREE.Vector3(...b.pos), u); };
const numAt = (keys: N[], f: number) => { const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };

// ---------------------------------------------------------------- ufo
export const buildUfo = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, root = new THREE.Group(), body = new THREE.Group(), turn = new THREE.Group();
  root.add(body); body.add(turn);
  const hull = new THREE.MeshStandardMaterial({ color: "#aab4c8", metalness: 0.75, roughness: 0.28, emissive: "#1a2030", side: THREE.DoubleSide });
  const under = new THREE.MeshStandardMaterial({ color: "#59617a", metalness: 0.7, roughness: 0.4, side: THREE.DoubleSide });
  const lathe = (pts: [number, number][], mat: THREE.Material) => turn.add(new THREE.Mesh(new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), 72), mat));
  lathe([[1.9, -1.05], [3.4, -0.85], [5.4, -0.3], [6.2, 0]], under);
  lathe([[6.2, 0], [5.4, 0.35], [3.6, 0.85], [2.5, 1.15], [2.35, 1.3]], hull);
  lathe([[0.01, -0.7], [1.5, -0.75], [1.9, -1.05]], under);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(6.15, 0.2, 10, 96), hull); ring.rotation.x = Math.PI / 2; turn.add(ring);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(2.4, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#9af0e0", roughness: 0.08, metalness: 0.2, transparent: true, opacity: 0.7, emissive: "#1f7a68", emissiveIntensity: 0.8 }));
  dome.position.y = 1.2; dome.scale.y = 0.85; body.add(dome);
  const hatch = new THREE.Mesh(new THREE.CircleGeometry(1.75, 48), new THREE.MeshBasicMaterial({ color: new THREE.Color("#b8ffd8").multiplyScalar(1.5), fog: false, side: THREE.DoubleSide }));
  hatch.rotation.x = Math.PI / 2; hatch.position.y = -1.07; body.add(hatch);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.95, 0.22, 10, 64), hull); rim.rotation.x = Math.PI / 2; rim.position.y = -1.05; body.add(rim);
  const lamps = Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2, m = new THREE.Mesh(new THREE.SphereGeometry(0.34, 14, 10), new THREE.MeshBasicMaterial({ fog: false })), s = sprite("#ffffff", 0.8, 2);
    m.position.set(Math.sin(a) * 5.35, -0.33, Math.cos(a) * 5.35); s.position.copy(m.position); turn.add(m, s);
    return { m, s };
  });
  const COL = ["#ffd23c", "#ff5ab4", "#59d8ff"];
  const scale = (p.scale as number) ?? 1;
  return {
    object: root,
    update: (f) => {
      posAt(keys, f, root.position);
      root.scale.setScalar(scale);
      body.position.y = Math.sin(f / 9) * 0.14;
      body.rotation.set(Math.sin(f / 13) * 0.035, 0, Math.sin(f / 17) * 0.05);
      turn.rotation.y = f * 0.028;
      lamps.forEach((l, i) => {
        const on = (Math.floor(f / 5) + i) % 3, c = new THREE.Color(COL[i % 3]).multiplyScalar(on ? 1 : 2.2);
        (l.m.material as THREE.MeshBasicMaterial).color.copy(c);
        l.s.material.color.copy(c).multiplyScalar(on ? 0.2 : 0.55);
      });
    },
  };
};

// ---------------------------------------------------------------- tractorBeam
const beamTex = () => {
  const { canvas, ctx } = makeCanvas(512, 256), r = rng(61);
  ctx.fillStyle = "#000"; ctx.fillRect(0, 0, 512, 256);
  const g = ctx.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "rgb(215,215,215)"); g.addColorStop(0.55, "rgb(105,105,105)"); g.addColorStop(1, "rgb(70,70,70)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 70; i++) { ctx.fillStyle = `rgba(${r() < 0.5 ? "255,255,255" : "0,0,0"},${0.1 + r() * 0.3})`; ctx.fillRect(r() * 512, 0, 2 + r() * 16, 256); }
  const t = toTexture(canvas); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};
/** params: pos [x, z], bottom (y), top (y), rBottom, rTop, keys [{f, v}] = strength 0..1 (0 = off) */
export const buildTractorBeam = (p: Record<string, any>, seed: number): Vfx => {
  const [x, z] = (p.pos ?? [0, 0]) as [number, number], y0 = p.bottom ?? 0, y1 = p.top ?? 16, rb = p.rBottom ?? 2.6, rt = p.rTop ?? 1.1;
  const keys: N[] = p.keys ?? [{ f: 0, v: 1 }], H = y1 - y0, root = new THREE.Group(); root.position.set(x, y0, z);
  const tex = beamTex();
  const shell = (k: number, gain: number, side: THREE.Side) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(rt * k, rb * k, H, 48, 1, true), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color("#4dff9a").multiplyScalar(gain), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, side }));
    m.position.y = H / 2; root.add(m); return m;
  };
  const outer = shell(1, 0.3, THREE.BackSide), inner = shell(0.62, 0.17, THREE.BackSide);
  const rings = Array.from({ length: 6 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.022, 6, 64), additive("#9affc8", 0.7)); m.rotation.x = Math.PI / 2; root.add(m); return m; });
  const motes = Array.from({ length: 46 }, (_, i) => { const s = sprite("#c8ffe0", 1.4, 0.16 + hash01(i, seed) * 0.22); root.add(s); return s; });
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(rb * 2.7, rb * 2.7), new THREE.MeshBasicMaterial({ map: disc(), color: new THREE.Color("#4dff9a").multiplyScalar(0.55), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
  pool.rotation.x = -Math.PI / 2; pool.position.y = 0.09; root.add(pool);
  const light = new THREE.PointLight("#5dff9e", 0, 16, 2); light.position.set(0, 6.5, 2.2); root.add(light);
  return {
    object: root,
    update: (f) => {
      const v = numAt(keys, f);
      root.visible = v > 0.01;
      root.scale.set(Math.max(0.05, v), 1, Math.max(0.05, v));
      light.intensity = 17 * v;
      tex.offset.set(f * 0.004, f * 0.012);
      inner.rotation.y = -f * 0.03; outer.rotation.y = f * 0.01;
      rings.forEach((m, i) => { const u = (i / rings.length + f * 0.018) % 1; m.position.y = u * H; m.scale.setScalar(rb + (rt - rb) * u); (m.material as THREE.MeshBasicMaterial).opacity = v * Math.sin(u * Math.PI) * 0.5; });
      motes.forEach((s, i) => {
        const u = (hash01(i + 3, seed) + f * (0.008 + hash01(i + 9, seed) * 0.014)) % 1, a = hash01(i + 21, seed) * 6.28 + f * 0.03, rad = (rb + (rt - rb) * u) * Math.sqrt(hash01(i + 40, seed)) * 0.95;
        s.position.set(Math.cos(a) * rad, u * H, Math.sin(a) * rad);
      });
    },
  };
};

// ---------------------------------------------------------------- alien
const capsule = (x: number, y: number, z: number, a: V3, b: V3, ra: number, rb: number) => {
  const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2];
  const t = Math.min(1, Math.max(0, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz)));
  return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (ra + (rb - ra) * t);
};
const ell = (x: number, y: number, z: number, c: V3, r: V3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const alienSdf = (x: number, y: number, z: number) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 2.45, 0], [1.02, 0.82, 0.84]);                       // big skull
  d = smin(d, ell(x, y, z, [0, 1.95, 0.14], [0.56, 0.45, 0.55]), 0.34);         // small chin
  d = smin(d, capsule(x, y, z, [0, 1.3, 0], [0, 1.8, 0.04], 0.19, 0.2), 0.14);  // neck
  d = smin(d, ell(x, y, z, [0, 1.0, 0], [0.46, 0.55, 0.36]), 0.16);             // body
  d = smin(d, capsule(ax, y, z, [0.34, 1.3, 0], [0.78, 0.92, 0.12], 0.15, 0.11), 0.12);
  d = smin(d, capsule(ax, y, z, [0.78, 0.92, 0.12], [0.86, 0.55, 0.36], 0.11, 0.09), 0.08);
  d = smin(d, ell(ax, y, z, [0.88, 0.45, 0.42], [0.15, 0.18, 0.13]), 0.08);     // hands
  d = smin(d, capsule(ax, y, z, [0.22, 0.7, 0], [0.3, 0.16, 0.06], 0.18, 0.13), 0.12);
  d = smin(d, ell(ax, y, z, [0.32, 0.11, 0.22], [0.2, 0.12, 0.34]), 0.1);       // feet
  return d;
};
const alienSkin = (x: number, y: number, z: number, out: THREE.Color) => {
  const n = Math.sin(x * 9.1 + z * 4.3) * Math.sin(y * 8.3 + x * 3.7) * Math.sin(z * 7.9 + y * 2.1);
  out.set("#8fd66a").lerp(new THREE.Color("#5fae4c"), Math.min(1, Math.max(0, n * 2.2)));
  const belly = Math.max(0, 1 - Math.hypot(x * 1.6, (y - 0.95) * 1.3, z - 0.4) * 2);
  return out.lerp(new THREE.Color("#d8f0a0"), Math.min(1, belly * 2));
};
let ALIEN: THREE.BufferGeometry | null = null;
const front = (x: number, y: number) => { let z = 1.5; while (z > -0.5 && alienSdf(x, y, z) > 0.002) z -= Math.max(0.004, alienSdf(x, y, z) * 0.6); return z; };
/** params: keys [{f, pos}] (feet), yaw (degrees), scale, sing [{f, v}] mouth opening 0..1, phase (sway offset) */
export const buildAlien = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, sing: N[] = p.sing ?? [{ f: 0, v: 0 }], phase = (p.phase as number) ?? 0, scale = (p.scale as number) ?? 1;
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  ALIEN ??= meshSdf(alienSdf, [-1.2, -0.08, -0.95], [1.2, 3.34, 0.95], 0.045, alienSkin);
  const skin = new THREE.Mesh(ALIEN, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42, emissive: "#14300c" }));
  skin.castShadow = true; skin.receiveShadow = true; body.add(skin);
  const eyeMat = new THREE.MeshStandardMaterial({ color: "#07080a", roughness: 0.06, metalness: 0.55 });
  for (const s of [-1, 1]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), eyeMat);
    eye.position.set(s * 0.43, 2.4, front(s * 0.43, 2.4) - 0.04);
    eye.scale.set(0.37, 0.25, 0.15); eye.rotation.set(0, s * 0.42, s * 0.42);
    const gleam = new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
    gleam.position.set(s * 0.35, 2.5, front(s * 0.35, 2.5) + 0.1);
    body.add(eye, gleam);
  }
  const mouth = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), new THREE.MeshBasicMaterial({ color: "#14200f" }));
  mouth.position.set(0, 1.9, front(0, 1.9) - 0.01); body.add(mouth);
  return {
    object: root,
    update: (f) => {
      posAt(keys, f, root.position);
      root.rotation.y = (((p.yaw as number) ?? 0) * Math.PI) / 180;
      root.scale.setScalar(scale);
      const o = numAt(sing, f);
      mouth.scale.set(0.1 + o * 0.11, 0.035 + o * 0.2, 0.07);
      body.rotation.z = Math.sin(f / 7 + phase) * 0.09 * o;
      body.position.y = Math.abs(Math.sin(f / 7 + phase)) * 0.12 * o;
      body.rotation.x = -0.12 * o;
    },
  };
};

// ---------------------------------------------------------------- soundRings
/** params: keys [{f, pos}] (the mouth), from, to (local frames), every (frames between rings), color */
export const buildSoundRings = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, from = (p.from as number) ?? 0, to = (p.to as number) ?? 9999, every = (p.every as number) ?? 7, LIFE = 22, root = new THREE.Group();
  const rings = Array.from({ length: 5 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.022, 8, 56), additive((p.color as string) ?? "#ffe27a", 0.9)); root.add(m); return m; });
  return {
    object: root,
    update: (f, camera) => {
      posAt(keys, f, root.position);
      rings.forEach((m, i) => {
        const last = Math.floor((Math.min(f, to) - from) / every) - i, age = f - (from + last * every);
        m.visible = f >= from && last >= 0 && age < LIFE;
        const u = age / LIFE;
        m.scale.setScalar(0.35 + u * 2.6);
        m.position.set(0, u * 0.5, u * 1.2);
        m.quaternion.copy(camera.quaternion);
        (m.material as THREE.MeshBasicMaterial).opacity = Math.max(0, 1 - u) * 0.6 * Math.min(1, u * 3);
      });
    },
  };
};
