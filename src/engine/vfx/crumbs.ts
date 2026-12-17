import * as THREE from "three";
import type { Vfx } from "./index";
import { hash01 } from "../core/rng";

/** crumbs flung out of a bite and falling to the ground. Stateless: position is a pure function of the frame.
 *  params: at [x,y,z] (world), t0 (frame of the bite), n (count, default 28), spread, speed, floor (y, default 0.05), life (frames on the floor before they vanish) */
export const buildCrumbs = (p: Record<string, any>, seed: number): Vfx => {
  const n = (p.n as number) ?? 28, at = (p.at as [number, number, number]) ?? [0, 3, 0], t0 = (p.t0 as number) ?? 0;
  const spread = (p.spread as number) ?? 0.35, speed = (p.speed as number) ?? 1, floor = (p.floor as number) ?? 0.05, life = (p.life as number) ?? 70;
  const size = (p.size as number) ?? 0.09;
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ roughness: 0.9 }), n);
  mesh.castShadow = true; mesh.frustumCulled = false;
  const cols = ["#d89a52", "#c98a45", "#e8c58a", "#f0d9a8", "#4f9a2f", "#b8321f"].map((c) => new THREE.Color(c));
  const d = Array.from({ length: n }, (_, i) => {
    const h = (k: number) => hash01(seed * 131 + i * 17 + k);
    mesh.setColorAt(i, cols[Math.floor(h(9) * cols.length)]);
    return { o: [(h(1) - 0.5) * spread, (h(2) - 0.5) * spread * 0.6, (h(3) - 0.5) * spread], v: [(h(4) - 0.5) * 2.4 * speed, (h(5) * 2.2 + 0.4) * speed, (h(6) - 0.2) * 1.6 * speed], s: size * (0.5 + h(7) * 1.1), r: [h(8) * 6, h(10) * 6, h(11) * 6], w: [(h(12) - 0.5) * 18, (h(13) - 0.5) * 18, (h(14) - 0.5) * 18], d: Math.floor(h(15) * 5) };
  });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), pos = new THREE.Vector3(), sc = new THREE.Vector3();
  const G = 20;
  const update = (f: number) => {
    const t = (f - t0) / 30;
    mesh.visible = t >= 0 && t < (life / 30) + 1.3;
    if (!mesh.visible) return;
    d.forEach((c, i) => {
      const tt = Math.max(0, t - c.d / 30);
      let y = at[1] + c.o[1] + c.v[1] * tt - 0.5 * G * tt * tt;
      const landed = y <= floor;
      const tl = landed ? Math.sqrt(Math.max(0, 2 * (at[1] + c.o[1] - floor + c.v[1] * 0.0) / G)) : tt;   // time of first contact (rough) so the spin stops there
      y = Math.max(y, floor + c.s * 0.5);
      pos.set(at[0] + c.o[0] + c.v[0] * tt, y, at[2] + c.o[2] + c.v[2] * tt);
      const spin = landed ? Math.min(tt, tl + 0.05) : tt;
      e.set(c.r[0] + c.w[0] * spin, c.r[1] + c.w[1] * spin, c.r[2] + c.w[2] * spin); q.setFromEuler(e);
      const fade = landed ? Math.max(0, 1 - Math.max(0, tt - tl - life / 30 * 0.7) / (life / 30 * 0.3 + 0.001)) : 1;
      sc.setScalar(c.s * (tt <= 0 ? 0 : fade));
      m4.compose(pos, q, sc); mesh.setMatrixAt(i, m4);
    });
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };
  const g = new THREE.Group(); g.add(mesh);
  return { object: g, update };
};
