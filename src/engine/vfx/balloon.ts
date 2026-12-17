// funny-remix balloon: the teal balloon at the mouth, the air rushing back in, and shoe boxes falling.
import * as THREE from "three";
import { evalTrack } from "../core/ease";
import { hash01 } from "../core/rng";
import type { Vfx } from "./index";

const track = (keys: { f: number; v: number; ease?: string }[], f: number) => evalTrack(keys.map((k) => ({ ...k, ease: k.ease ?? "linear" })) as never, f);

/** keys: radius over time (0 = gone); dir: where it points from the mouth; shiver: [f0, f1] */
export const buildBalloon = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), aim = new THREE.Group(); root.add(aim);
  aim.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...(p.dir as [number, number, number])).normalize());
  const skin = new THREE.MeshStandardMaterial({ color: "#3fd0c8", roughness: 0.16, metalness: 0.15, emissive: "#0c4a48", transparent: true, opacity: 0.93 });
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.11, 0.6, 18), skin); neck.position.y = 0.32;
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.05, 8, 20), skin); lip.rotation.x = Math.PI / 2; lip.position.y = 0.04;
  const ball = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 30), skin); body.scale.y = 1.12; body.castShadow = true;
  const shine = new THREE.MeshBasicMaterial({ color: "#f0ffff", transparent: true, opacity: 0.75 });
  for (const [x, y, z, s] of [[-0.45, 0.55, 0.68, 0.2], [-0.62, 0.22, 0.72, 0.09]] as const) { const h = new THREE.Mesh(new THREE.SphereGeometry(s, 14, 10), shine); h.position.set(x, y, z); h.scale.z = 0.25; ball.add(h); }
  ball.add(body);
  aim.add(neck, lip, ball);
  return {
    object: root,
    update: (f) => {
      const r = track(p.keys, f);
      root.visible = r > 0.02;
      const sh = p.shiver && f >= p.shiver[0] && f <= p.shiver[1] ? 0.09 * Math.sin(f * 2.6) : 0.015 * Math.sin(f * 0.5);
      ball.position.y = 0.5 + r * 1.05;
      ball.scale.set(r * (1 + sh), r * (1 - sh), r * (1 + sh * 0.6));
      neck.scale.setScalar(Math.min(1, 0.4 + r));
    },
  };
};

/** streaks rushing into the mouth between f0 and f1 */
export const buildAirStream = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: "#eafffd", transparent: true, opacity: 0.7, depthWrite: false });
  const dir = new THREE.Vector3(...(p.dir as [number, number, number])).normalize();
  const bits = Array.from({ length: 46 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.4, 3, 6), mat);
    const d = dir.clone().multiplyScalar(1.6).add(new THREE.Vector3(hash01(seed + i, 1) - 0.5, hash01(seed + i, 2) - 0.5, hash01(seed + i, 3) - 0.5).multiplyScalar(2.2)).normalize();
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); root.add(m);
    return { m, d, o: hash01(seed + i, 4) };
  });
  return {
    object: root,
    update: (f) => {
      for (const b of bits) {
        const u = ((f - p.f0) / 9 + b.o) % 1;
        b.m.visible = f >= p.f0 && f <= p.f1;
        b.m.position.copy(b.d).multiplyScalar(0.15 + (1 - u) * 3.4);
      }
    },
  };
};

/** items: [{ pos: [x, y, z], land: y, f: frame it lets go, color }] */
export const buildFallingBoxes = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), lidMat = new THREE.MeshStandardMaterial({ color: "#f4f0e8", roughness: 0.6 });
  const items = (p.items as { pos: [number, number, number]; land: number; f: number; color: string }[]).map((it, i) => {
    const g = new THREE.Group();
    const b = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.66, 0.95), new THREE.MeshStandardMaterial({ color: it.color, roughness: 0.6 }));
    const lid = new THREE.Mesh(new THREE.BoxGeometry(1.56, 0.14, 1.0), lidMat); lid.position.y = 0.37; b.castShadow = true;
    g.add(b, lid); root.add(g);
    return { g, it, i };
  });
  return {
    object: root,
    update: (f) => {
      for (const { g, it, i } of items) {
        const t = Math.max(0, f - it.f), drop = 0.026 * t * t, fall = it.pos[1] - it.land, down = Math.min(1, drop / Math.max(0.01, fall));
        const after = Math.max(0, t - Math.sqrt(fall / 0.026));
        g.visible = f >= it.f;
        g.position.set(it.pos[0], Math.max(it.land, it.pos[1] - drop) + Math.abs(Math.sin(after * 0.5)) * 0.5 * Math.exp(-after / 6), it.pos[2]);
        g.rotation.set(down * (i % 2 ? 0.5 : -0.4), i * 1.3 + down, down * (i % 3 ? -0.35 : 0.3));
      }
    },
  };
};
