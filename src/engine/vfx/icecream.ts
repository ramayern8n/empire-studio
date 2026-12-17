// funny-remix ice cream: the soft-serve cone (also used as an actor prop), a river splash, the rings around a body
// in the water and the people walking across the river. The friend's hand is in povHand.ts. Everything is a pure function of the frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import { hash01 } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type PosKey = { f: number; pos: P3; rot?: P3; ease?: string };

/** position and turn (degrees) at frame f */
export const place = (o: THREE.Object3D, keys: PosKey[], f: number) => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  const t = a === b || a.f === b.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  const mix = (x: number, y: number) => x + (y - x) * t, r0 = a.rot ?? [0, 0, 0], r1 = b.rot ?? r0;
  o.position.set(mix(a.pos[0], b.pos[0]), mix(a.pos[1], b.pos[1]), mix(a.pos[2], b.pos[2]));
  o.rotation.set(...([0, 1, 2].map((n) => THREE.MathUtils.degToRad(mix(r0[n], r1[n]))) as P3));
};

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const glowing = (color: string, rough = 0.45, glow = 0.12) => std({ color, roughness: rough, emissive: color, emissiveIntensity: glow });

/** a tube that winds inward and upward like soft-serve; radius tapers to a curled tip */
const coil = (turns: number, r0: number, height: number, thick: number, mat: THREE.Material, phase = 0, out = 0) => {
  const g = new THREE.Group(), steps = 26, segs = Math.ceil(turns * steps);
  const at = (u: number) => { const a = u * turns * Math.PI * 2 + phase, q = r0 * (1 - u) + 0.02 + out * (1 - u * 0.5); return new THREE.Vector3(Math.cos(a) * q, u * height, Math.sin(a) * q); };
  for (let i = 0; i < segs; i++) {
    const u0 = i / segs, u1 = (i + 1) / segs, a = at(u0), b = at(u1), rad = thick * (1 - u0 * 0.72);
    const d = b.clone().sub(a);
    const seg = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.97, rad, d.length() * 1.15, 10), mat);
    seg.position.copy(a).addScaledVector(d, 0.5); seg.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    const ball = new THREE.Mesh(new THREE.SphereGeometry(rad, 10, 8), mat); ball.position.copy(a);
    g.add(seg, ball);
  }
  return g;
};

/** the swirl alone: vanilla and chocolate coils with strawberry sauce, sitting on y = 0 */
export const buildSwirl = (scale = 1) => {
  const g = new THREE.Group();
  const vanilla = glowing("#fbeccb", 0.35, 0.18), choc = glowing("#b0714a", 0.35, 0.14), sauce = glowing("#d61f34", 0.15, 0.3);
  const base = new THREE.Mesh(new THREE.SphereGeometry(0.36, 20, 14), vanilla); base.scale.y = 0.6; base.position.y = 0.08; g.add(base);
  g.add(coil(3.1, 0.3, 0.82, 0.17, vanilla));
  g.add(coil(3.1, 0.3, 0.82, 0.12, choc, Math.PI * 0.9, 0.04));
  g.add(coil(1.7, 0.3, 0.6, 0.04, sauce, 0.6, 0.17));
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.24, 10), vanilla); tip.position.set(0.02, 0.92, 0); tip.rotation.z = -0.5; g.add(tip);
  g.scale.setScalar(scale);
  return g;
};

/** cone with its paper sleeve and swirl; the origin is where a hand holds it */
export const buildSoftServe = (scale = 1) => {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const { canvas, ctx } = makeCanvas(256, 256);
  ctx.fillStyle = "#d99b4e"; ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = "#a86a28"; ctx.lineWidth = 6;
  for (let i = -8; i < 16; i++) { ctx.beginPath(); ctx.moveTo(i * 32, 0); ctx.lineTo(i * 32 + 256, 256); ctx.stroke(); ctx.beginPath(); ctx.moveTo(i * 32, 256); ctx.lineTo(i * 32 + 256, 0); ctx.stroke(); }
  const waffle = toTexture(canvas);
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.37, 0.07, 1.05, 24), std({ map: waffle, roughness: 0.6, emissive: "#3a2008", emissiveIntensity: 0.5 }));
  cone.position.y = 0.05;
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.37, 0.05, 10, 30), glowing("#c4843a", 0.6)); lip.rotation.x = Math.PI / 2; lip.position.y = 0.575;
  const paper = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.1, 0.66, 24, 1, true), std({ color: "#f4f4f2", roughness: 0.8, side: THREE.DoubleSide, emissive: "#38383a" }));
  paper.position.y = -0.2;
  const swirl = buildSwirl(1.05); swirl.position.y = 0.6;
  body.add(cone, lip, paper, swirl);
  g.scale.setScalar(scale);
  g.traverse((o) => { o.castShadow = true; });
  return g;
};

/** `softServe`: a free cone. keys: pos/rot. hideFrom: frame it is gone (it sank) */
export const buildSoftServeFx = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), cone = buildSoftServe(p.scale ?? 1), spin = new THREE.Group();
  spin.add(cone); root.add(spin);
  const update = (f: number) => {
    place(root, (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as PosKey[], f);
    root.visible = f >= (p.showFrom ?? -Infinity) && f < (p.hideFrom ?? Infinity);
  };
  update(0);
  return { object: root, update };
};

/** `splash`: droplets, a water crown and foam rings bursting at `pos` on frame `at`. size 1 = a person falling in */
export const buildSplash = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), size = p.size ?? 1, at = p.at ?? 0;
  root.position.set(...((p.pos ?? [0, 0, 0]) as P3));
  const water = std({ color: "#dcefe8", roughness: 0.2, emissive: "#8fb8ac", emissiveIntensity: 0.55, transparent: true, opacity: 0.92 });
  const N = 260, drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), water, N);
  drops.frustumCulled = false; root.add(drops);
  const rings = [0, 1, 2].map(() => {
    const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.07, 8, 60), water.clone()); m.rotation.x = Math.PI / 2; m.position.y = 0.04; root.add(m); return m;
  });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), V = new THREE.Vector3(), S = new THREE.Vector3();
  const update = (f: number) => {
    const t = (f - at) / 30;
    root.visible = t >= 0;
    if (t < 0) return;
    for (let i = 0; i < N; i++) {
      const h = (k: number) => hash01(i * 7 + k, seed), crown = i < 175;
      const a = h(0) * Math.PI * 2, out = (crown ? 2.4 + h(1) * 3 : h(1) * 1.4) * size, up = (crown ? 6 + h(2) * 6 : 11 + h(2) * 8) * Math.sqrt(size);
      const rad = (crown ? 1.0 : 0.35) * size * (0.6 + h(3) * 0.6);
      P.set(Math.cos(a) * (rad + out * t), up * t - 14 * t * t, Math.sin(a) * (rad + out * t));
      V.set(Math.cos(a) * out, up - 28 * t, Math.sin(a) * out);
      const s = P.y < -0.2 ? 0 : (0.035 + h(4) * 0.1) * size * Math.min(1, t * 14);
      Q.setFromUnitVectors(UP, V.clone().normalize()); S.set(s, s * (1 + V.length() * 0.09), s);
      drops.setMatrixAt(i, M.compose(P, Q, S));
    }
    drops.instanceMatrix.needsUpdate = true;
    rings.forEach((m, k) => {
      const u = t - k * 0.18;
      m.visible = u > 0 && u < 1.5;
      if (!m.visible) return;
      const radius = size * (0.8 + u * 4.2);
      m.scale.set(radius, radius, size);
      (m.material as THREE.MeshStandardMaterial).opacity = 0.9 * Math.max(0, 1 - u / 1.5);
    });
  };
  update(0);
  return { object: root, update };
};

/** `ripples`: a foam collar round something standing in the water and rings that keep spreading from it */
export const buildRipples = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), r0 = p.radius ?? 1.4;
  root.position.set(...((p.pos ?? [0, 0, 0]) as P3));
  const foam = () => std({ color: "#e4f1ea", roughness: 0.3, emissive: "#9fc0b2", emissiveIntensity: 0.55, transparent: true, depthWrite: false });
  const ring = (tube: number) => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, tube, 8, 72), foam()); m.rotation.x = Math.PI / 2; m.position.y = 0.03; root.add(m); return m; };
  const collar = ring(0.05), waves = [0, 1, 2].map(() => ring(0.022));
  const update = (f: number) => {
    const t = f / 30, beat = 1 + 0.03 * Math.sin(f * 0.25);
    collar.scale.set(r0 * beat, r0 * beat * 0.75, 0.7);
    (collar.material as THREE.MeshStandardMaterial).opacity = 0.55;
    waves.forEach((m, k) => {
      const u = (t * 0.55 + k / 3) % 1, q = r0 * (1.05 + u * 1.9);
      m.scale.set(q, q * 0.75, 1);
      (m.material as THREE.MeshStandardMaterial).opacity = 0.5 * (1 - u);
    });
  };
  update(0);
  return { object: root, update };
};

/** `walkers`: small blocky passers-by on the far road, each walking along x. list: [x, z, studs per second, coat] */
export const buildWalkers = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), y = p.y ?? 1.2;
  const list = (p.list ?? [[-9, -28, 1.4, "#2c3550"], [6, -31, -1.2, "#7a2f36"], [8, -31, -1.2, "#d9d4c8"]]) as [number, number, number, string][];
  const men = list.map(([x, z, v, coat], i) => {
    const g = new THREE.Group(), dark = std({ color: "#25252c", roughness: 0.9 }), skin = std({ color: "#e0ac88", roughness: 0.8 });
    const box = (parent: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, px: number, py: number) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(px, py, 0); o.castShadow = true; parent.add(o); return o; };
    box(g, 0.75, 1.15, 0.45, std({ color: coat, roughness: 0.85 }), 0, 1.75);
    box(g, 0.5, 0.5, 0.5, skin, 0, 2.6); box(g, 0.56, 0.18, 0.56, dark, 0, 2.9);
    const legs = [-1, 1].map((s) => { const hip = new THREE.Group(); hip.position.set(s * 0.19, 1.2, 0); g.add(hip); box(hip, 0.3, 1.2, 0.36, dark, 0, -0.6); return hip; });
    g.rotation.y = v > 0 ? Math.PI / 2 : -Math.PI / 2;
    legs.forEach((l) => l.rotation.set(0, 0, 0));
    root.add(g);
    return { g, legs, x, z, v, phase: i * 1.7 };
  });
  const update = (f: number) => {
    for (const m of men) {
      m.g.position.set(m.x + (m.v * f) / 30, y, m.z);
      const swing = Math.sin((f / 30) * 6 + m.phase) * 0.5;
      m.legs[0].rotation.x = swing; m.legs[1].rotation.x = -swing;
    }
  };
  update(0);
  return { object: root, update };
};
