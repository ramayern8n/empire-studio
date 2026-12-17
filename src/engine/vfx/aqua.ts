// Water effects of funny-baby-fish: `bubbles` rising from a point or a box, and `popFlash` (the pop of the swap).
import * as THREE from "three";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from "./index";

type V3 = [number, number, number];
/** `count` bubbles born from `pos` (spread over `box`) every `every` frames from `t0` (negative = already going) */
export const buildBubbles = (p: Record<string, any>, seed: number): Vfx => {
  const n = (p.count as number) ?? 24, at = (p.pos as V3) ?? [0, 0, 0], box = (p.box as V3) ?? [0.2, 0.1, 0.2], t0 = (p.t0 as number) ?? 0;
  const every = (p.every as number) ?? 3, rise = (p.rise as number) ?? 0.07, size = (p.size as number) ?? 0.1, life = (p.life as number) ?? 40, r = rng(seed + 3);
  const root = new THREE.Group();
  const shell = new THREE.MeshStandardMaterial({ color: "#d8f6ff", roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.34, emissive: "#6fc4d8", emissiveIntensity: 0.5, depthWrite: false });
  const glint = new THREE.MeshBasicMaterial({ color: "#ffffff" }), ball = new THREE.SphereGeometry(1, 18, 12), dot = new THREE.SphereGeometry(0.22, 8, 6);
  const all = Array.from({ length: n }, (_, i) => {
    const g = new THREE.Group(), b = new THREE.Mesh(ball, shell), d = new THREE.Mesh(dot, glint);
    d.position.set(-0.45, 0.5, 0.7); g.add(b, d); root.add(g);
    return { g, born: t0 + i * every, x: (r() - 0.5) * box[0], y: (r() - 0.5) * box[1], z: (r() - 0.5) * box[2], s: size * (0.45 + r()), ph: r() * 6.28 };
  });
  const update = (f: number) => {
    all.forEach((b) => {
      const t = f - b.born;
      b.g.visible = t >= 0 && (p.loop ? true : t < life);
      if (!b.g.visible) return;
      const a = p.loop ? t % life : t;
      b.g.position.set(at[0] + b.x + Math.sin(a * 0.25 + b.ph) * 0.07, at[1] + b.y + a * rise, at[2] + b.z);
      b.g.scale.setScalar(b.s * Math.min(1, 0.4 + a / 8));
    });
  };
  update(0);
  return { object: root, update };
};

/** a white burst with a ring at `pos`, from frame `t0`, about 9 frames long */
export const buildPopFlash = (p: Record<string, any>): Vfx => {
  const at = (p.pos as V3) ?? [0, 0, 0], t0 = (p.t0 as number) ?? 0, size = (p.size as number) ?? 3;
  const root = new THREE.Group(); root.position.set(...at);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.2), color: new THREE.Color("#ffffff").multiplyScalar(2), transparent: true, depthTest: false, depthWrite: false, fog: false }));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 64), new THREE.MeshBasicMaterial({ color: "#eaffff", transparent: true, depthTest: false, fog: false }));
  glow.renderOrder = ring.renderOrder = 20;
  root.add(glow, ring);
  const update = (f: number, camera: THREE.PerspectiveCamera) => {
    const u = (f - t0) / 9;
    root.visible = u >= 0 && u < 1;
    if (!root.visible) return;
    glow.scale.setScalar(size * (0.8 + u * 2.6)); (glow.material as THREE.SpriteMaterial).opacity = Math.pow(1 - u, 1.6);
    ring.scale.setScalar(size * (0.25 + u * 0.9)); (ring.material as THREE.MeshBasicMaterial).opacity = 1 - u;
    ring.quaternion.copy(camera.quaternion);
  };
  return { object: root, update };
};
