import * as THREE from "three";
import { hash01 } from "../core/rng";
import type { Vfx } from "./index";

/** `tears`: two cartoon fountains of tears arcing out of a crying face. pos = the point between the eyes,
 *  yaw = the way the face looks (degrees, 0 = +z), from/to = frames */
export const buildTears = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), from = p.from ?? 0, to = p.to ?? 1e9, gap = p.gap ?? 0.27;
  root.position.set(...((p.pos ?? [0, 4.5, 0]) as [number, number, number]));
  root.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  const water = new THREE.MeshStandardMaterial({ color: "#9fd8ff", roughness: 0.12, emissive: "#3f9fe0", emissiveIntensity: 0.6, transparent: true, opacity: 0.92 });
  const N = 26, T = 0.5, drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), water, N * 2);
  drops.frustumCulled = false; root.add(drops);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), V = new THREE.Vector3(), S = new THREE.Vector3();
  const update = (f: number) => {
    root.visible = f >= from && f <= to;
    for (let i = 0; i < N * 2; i++) {
      const side = i < N ? -1 : 1, k = i % N, h = hash01(i * 5 + 1, seed);
      const t = (((f - from) / 30 + (k / N) * T) % T + T) % T;
      const born = (f - from) / 30 >= t;
      const vx = 2.3 + h * 0.5, vy = 2.4 + h * 0.7, vz = 0.7;
      P.set(side * (gap + vx * t), vy * t - 11 * t * t, 0.1 + vz * t);
      V.set(side * vx, vy - 22 * t, vz);
      const s = born ? 0.03 + 0.025 * h + 0.022 * (t / T) : 0;
      Q.setFromUnitVectors(UP, V.clone().normalize()); S.set(s, s * (1 + V.length() * 0.16), s);
      drops.setMatrixAt(i, M.compose(P, Q, S));
    }
    drops.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: root, update };
};
