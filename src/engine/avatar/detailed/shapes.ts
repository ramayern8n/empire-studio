// Building blocks of the "detailed" avatar model: rounded blocks, swept ribbons, hair locks and soft matte materials.
// Everything is deterministic (seeded noise): every render process must build exactly the same character.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export type V3 = [number, number, number];

/** a rounded block with planar UVs per face (face order: +x, -x, +y, -y, +z, -z; v = 1 at the top) */
export const rblock = (w: number, h: number, d: number, r: number, seg = 5) => {
  const g = new RoundedBoxGeometry(w, h, d, seg, r);
  const pos = g.getAttribute("position"), uv = g.getAttribute("uv"), per = pos.count / 6;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) / w, y = pos.getY(i) / h, z = pos.getZ(i) / d, f = Math.floor(i / per);
    const [u, v] = f === 0 ? [-z, y] : f === 1 ? [z, y] : f === 2 ? [x, -z] : f === 3 ? [x, z] : f === 4 ? [x, y] : [-x, y];
    uv.setXY(i, u + 0.5, v + 0.5);
  }
  return g;
};

export const seeded = (seed: number) => () => {
  seed = (seed * 16807 + 11) % 2147483647;
  return seed / 2147483647;
};

/** a canvas texture */
const cache = new Map<string, THREE.CanvasTexture>();
export const canvasTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  let t = cache.get(key);
  if (!t) {
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    draw(c.getContext("2d")!);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    cache.set(key, t);
  }
  return t;
};

/** the studio initials with a little air between the letters, as on the reference */
export const initials = (text: string, color: string, outline: string) =>
  canvasTex(`initials${text}${color}${outline}`, 256, 154, (g) => paintInitials(g, text, 128, 77, 112, color, outline));
export const paintInitials = (g: CanvasRenderingContext2D, text: string, cx: number, cy: number, h: number, color: string, outline: string) => {
  g.save();
  g.font = `bold ${Math.round(h)}px Georgia, "Times New Roman", "DejaVu Serif", "Liberation Serif", serif`;
  g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
  for (let i = 0; i < text.length; i++) {
    const k = i - (text.length - 1) / 2, x = cx + k * h * 0.68, y = cy + k * h * 0.22;
    g.strokeStyle = outline; g.lineWidth = h * 0.085; g.strokeText(text[i], x, y);
    g.fillStyle = color; g.fillText(text[i], x, y);
  }
  g.restore();
};

/** woven cloth grain over whatever is already on the canvas */
export const grain = (g: CanvasRenderingContext2D, w: number, h: number, strength = 0.05, cell = 2) => {
  const rnd = seeded(97);
  for (let y = 0; y < h; y += cell) for (let x = 0; x < w; x += cell) {
    const k = rnd() - 0.5;
    g.fillStyle = k > 0 ? `rgba(255,255,255,${(k * strength * 2).toFixed(3)})` : `rgba(0,0,0,${(-k * strength * 2.6).toFixed(3)})`;
    g.fillRect(x, y, cell, cell);
  }
};

export const matte = (o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0, ...o });

/** cloth material of one colour, with grain; `paint` adds a print on top of the base colour */
export const cloth = (color: string, key = "", w = 256, h = 256, paint?: (g: CanvasRenderingContext2D, w: number, h: number) => void) =>
  matte({ roughness: 0.9, map: canvasTex(`cloth${color}|${key}|${w}x${h}`, w, h, (g) => { g.fillStyle = color; g.fillRect(0, 0, w, h); paint?.(g, w, h); grain(g, w, h); }) });

/** skin glows very faintly in its own colour: soft, readable faces like on the reference, also in dark scenes */
export const skinMat = (color: string) => matte({ color, roughness: 0.62, emissive: new THREE.Color(color), emissiveIntensity: 0.07 });

export const shade = (color: string, l: number, s = 0) => "#" + new THREE.Color(color).offsetHSL(0, s, l).getHexString();

export const mesh = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], p: V3 = [0, 0, 0], rot: V3 = [0, 0, 0], s: V3 = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s);
  m.castShadow = true; m.receiveShadow = true;
  parent.add(m);
  return m;
};

const quad = (idx: number[], a: number, b: number, c: number, d: number) => idx.push(a, b, c, b, d, c);

/**
 * A flat band swept along a smooth curve (collar, strap, brim edge). `normals[i]` says which way the band faces at
 * point i. u runs along the band, v across it (v = 0 and 1 are the two edges).
 */
export const ribbon = (points: V3[], normals: V3[], width: number, thick: number, steps = 64) => {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const ns = normals.map((n) => new THREE.Vector3(...n).normalize());
  // cross-section, going round: front face (v 0..1), then the edges and the back
  const section: [number, number, number][] = [[-0.5, 0.2, 0], [-0.38, 0.5, 0.06], [0.38, 0.5, 0.94], [0.5, 0.2, 1], [0.5, -0.5, 1], [-0.5, -0.5, 0], [-0.5, 0.2, 0]];
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, p = curve.getPoint(t), T = curve.getTangent(t);
    const k = curve.getUtoTmapping(t, 0) * (ns.length - 1), a = Math.min(ns.length - 2, Math.floor(k));
    const N = ns[a].clone().lerp(ns[a + 1], k - a);
    N.addScaledVector(T, -N.dot(T)).normalize();
    const B = new THREE.Vector3().crossVectors(N, T).normalize();
    for (const [x, y, v] of section) {
      const q = p.clone().addScaledVector(B, x * width).addScaledVector(N, y * thick);
      pos.push(q.x, q.y, q.z); uv.push(t, v);
    }
  }
  const n = section.length;
  for (let i = 0; i < steps; i++) for (let j = 0; j < n - 1; j++) { const a = i * n + j; quad(idx, a, a + n, a + 1, a + n + 1); }
  for (const [ring, flip] of [[0, false], [steps, true]] as const) // close the two ends
    for (let j = 1; j < n - 2; j++) idx.push(ring * n, ring * n + (flip ? j + 1 : j), ring * n + (flip ? j : j + 1));
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  const flat = g.toNonIndexed(); // hard edges between the faces of the band
  flat.computeVertexNormals();
  return flat;
};

/**
 * One tapered, grooved lock of hair along a quadratic curve from root through ctrl to a pointed tip. The broad side
 * faces away from the vertical axis of the head. Vertex colours run from dark at the root to light toward the tip.
 */
export const lock = (root: V3, ctrl: V3, tip: V3, width: number, color: string, tone = 0, blunt = 0) => {
  const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(...root), new THREE.Vector3(...ctrl), new THREE.Vector3(...tip));
  const R = 18, S = 14, pos: number[] = [], col: number[] = [], idx: number[] = [];
  const base = new THREE.Color(color).offsetHSL(0, 0, tone), c = new THREE.Color();
  for (let i = 0; i <= R; i++) {
    const t = i / R, p = curve.getPoint(t), T = curve.getTangent(t).normalize();
    const N = new THREE.Vector3(p.x, (p.y - 0.7) * 0.5, p.z).normalize();
    N.addScaledVector(T, -N.dot(T)).normalize();
    const B = new THREE.Vector3().crossVectors(T, N).normalize();
    const w = width * (0.66 + 0.4 * Math.sin(Math.PI * Math.min(1, t * 1.35))) * Math.pow(Math.max(0, 1 - Math.pow(t, 2.4 + blunt)), 0.92 - blunt * 0.12);
    for (let j = 0; j <= S; j++) {
      const a = (j / S) * Math.PI * 2, groove = 1 + 0.07 * Math.cos(a * 6);
      const q = p.clone().addScaledVector(B, Math.cos(a) * w * groove).addScaledVector(N, Math.sin(a) * w * 0.66 * groove);
      pos.push(q.x, q.y, q.z);
      c.copy(base).offsetHSL(0, 0, -0.012 + 0.055 * t + 0.014 * Math.cos(a * 6));
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * (S + 1) + j; idx.push(a, a + 1, a + S + 1, a + 1, a + S + 2, a + S + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

/**
 * A long lock of hair along a smooth curve through `pts` (any number of points, so it can wave and curl): a flat ribbon
 * with a soft groove, wide near the root, tapering to the tip; dark at the root, lighter and glossier toward the tip.
 * `blunt` rounds the tip; `flat` thins the cross-section.
 */
export const flow = (pts: V3[], width: number, color: string, tone = 0, blunt = 0, flat = 0.5, ref?: V3) => {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const R = Math.max(18, pts.length * 5), S = 12, pos: number[] = [], col: number[] = [], idx: number[] = [];
  const base = new THREE.Color(color).offsetHSL(0, 0, tone), c = new THREE.Color();
  for (let i = 0; i <= R; i++) {
    const t = i / R, p = curve.getPoint(t), T = curve.getTangent(t).normalize();
    const N = ref ? new THREE.Vector3(...ref).normalize() : new THREE.Vector3(p.x, p.y > 1.0 ? (p.y - 0.7) * 0.5 : 0.1, p.z).normalize(); // `ref` fixes the side the ribbon faces (for locks on the crown, where the radial direction is unstable)
    N.addScaledVector(T, -N.dot(T));
    if (N.lengthSq() < 0.09) { N.set(0, 0, -1).addScaledVector(T, T.z); if (N.lengthSq() < 0.09) N.set(1, 0, 0).addScaledVector(T, -T.x); } // the lock runs along the head's normal: use another reference
    N.normalize();
    const B = new THREE.Vector3().crossVectors(T, N).normalize();
    const w = width * (0.82 + 0.28 * Math.sin(Math.PI * Math.min(1, t * 1.3))) * Math.pow(Math.max(0, 1 - Math.pow(t, 3 + blunt)), 0.85 - blunt * 0.1);
    for (let j = 0; j <= S; j++) {
      const a = (j / S) * Math.PI * 2, groove = 1 + 0.06 * Math.cos(a * 4);
      const q = p.clone().addScaledVector(B, Math.cos(a) * w * groove).addScaledVector(N, Math.sin(a) * w * flat * groove);
      pos.push(q.x, q.y, q.z);
      c.copy(base).offsetHSL(0, 0, -0.03 + 0.07 * t + 0.03 * Math.max(0, Math.sin(a)) + 0.012 * Math.cos(a * 4)); // a lighter sheen on the face of the lock
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * (S + 1) + j; idx.push(a, a + 1, a + S + 1, a + 1, a + S + 2, a + S + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};
