// Smooth organic meshes from a distance field (the technique of the approved toad, made reusable): join ellipsoids and
// tapered capsules with `smin`, then `meshSdf` turns the field into one closed mesh with vertex colours.
import * as THREE from "three";

export type P3 = [number, number, number];
export type Sdf = (x: number, y: number, z: number) => number;
export type ColorAt = (x: number, y: number, z: number, out: THREE.Color) => THREE.Color;

export const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
/** a capsule from a to b whose radius runs from ra to rb */
export const capsule = (x: number, y: number, z: number, a: P3, b: P3, ra: number, rb: number) => {
  const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2];
  const h = Math.min(1, Math.max(0, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz)));
  return Math.hypot(px - bx * h, py - by * h, pz - bz * h) - (ra + (rb - ra) * h);
};
export const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
export const step01 = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

const hashN = (x: number, y: number, z: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
/** value noise 0..1 */
export const noise = (x: number, y: number, z: number) => {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z), s = (t: number) => t * t * (3 - 2 * t), fx = s(x - ix), fy = s(y - iy), fz = s(z - iz);
  const L = (a: number, b: number, t: number) => a + (b - a) * t, n = (i: number, j: number, k: number) => hashN(ix + i, iy + j, iz + k);
  return L(L(L(n(0, 0, 0), n(1, 0, 0), fx), L(n(0, 1, 0), n(1, 1, 0), fx), fy), L(L(n(0, 0, 1), n(1, 0, 1), fx), L(n(0, 1, 1), n(1, 1, 1), fx), fy), fz);
};

/** surface nets over the distance field: one smooth closed mesh, coloured by `colorAt` */
export const meshSdf = (sdf: Sdf, colorAt: ColorAt, min: P3, max: P3, step: number) => {
  const n = [0, 1, 2].map((i) => Math.ceil((max[i] - min[i]) / step) + 1), [nx, ny, nz] = n;
  const val = new Float32Array(nx * ny * nz), id = (i: number, j: number, k: number) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) val[id(i, j, k)] = sdf(min[0] + i * step, min[1] + j * step, min[2] + k * step);
  const vid = new Int32Array(nx * ny * nz).fill(-1), pos: number[] = [], nor: number[] = [], col: number[] = [], ind: number[] = [], c = new THREE.Color();
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let sx = 0, sy = 0, sz = 0, m = 0;
    for (let q = 0; q < 8; q++) for (const bit of [1, 2, 4]) {
      if (q & bit) continue;
      const r = q | bit, a = val[id(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))], b = val[id(i + (r & 1), j + ((r >> 1) & 1), k + (r >> 2))];
      if (a < 0 === b < 0) continue;
      const t = a / (a - b);
      sx += (q & 1) + ((r & 1) - (q & 1)) * t; sy += ((q >> 1) & 1) + (((r >> 1) & 1) - ((q >> 1) & 1)) * t; sz += (q >> 2) + ((r >> 2) - (q >> 2)) * t; m++;
    }
    if (!m) continue;
    const x = min[0] + (i + sx / m) * step, y = min[1] + (j + sy / m) * step, z = min[2] + (k + sz / m) * step, e = 0.01;
    vid[id(i, j, k)] = pos.length / 3;
    pos.push(x, y, z);
    const g = new THREE.Vector3(sdf(x + e, y, z) - sdf(x - e, y, z), sdf(x, y + e, z) - sdf(x, y - e, z), sdf(x, y, z + e) - sdf(x, y, z - e)).normalize();
    nor.push(g.x, g.y, g.z);
    colorAt(x, y, z, c); col.push(c.r, c.g, c.b);
  }
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) for (let a = 0; a < 3; a++) {
    const p = [i, j, k], b = (a + 1) % 3, d = (a + 2) % 3;
    if (p[b] < 1 || p[d] < 1) continue;
    const q = [...p]; q[a]++;
    const inside = val[id(i, j, k)] < 0;
    if (inside === val[id(q[0], q[1], q[2])] < 0) continue;
    const cell = (db: number, dd: number) => { const r = [...p]; r[b] += db; r[d] += dd; return vid[id(r[0], r[1], r[2])]; };
    const v = [cell(0, 0), cell(-1, 0), cell(-1, -1), cell(0, -1)];
    if (inside) ind.push(v[0], v[1], v[2], v[0], v[2], v[3]); else ind.push(v[0], v[2], v[1], v[0], v[3], v[2]);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(ind);
  return geo;
};

/** point where a ray going -z through (x, y) first meets the surface, lifted by `out` (for eyes, mouth lines) */
export const onFront = (sdf: Sdf, x: number, y: number, out = 0, from = 2.4) => {
  let z = from;
  while (z > -1.5 && sdf(x, y, z) > 0.002) z -= Math.max(0.004, sdf(x, y, z) * 0.6);
  return new THREE.Vector3(x, y, z + out);
};
