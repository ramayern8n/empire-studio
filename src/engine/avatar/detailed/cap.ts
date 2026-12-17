// Detailed backwards cap over layered hair. Coordinates are studs, origin at the chin, +z = the face.
import * as THREE from "three";
import type { HatOpts } from "../hair";
import { cloth, initials, lock, matte, mesh, rblock, ribbon, seeded, shade, type V3 } from "./shapes";

/** the crown: a squarish dome. t 0 = lower edge, 1 = top; phi 0 = front, +pi/2 = +x */
const C = { y: 0.97, h: 0.79, a: 0.815, b: 0.745, z: -0.035, n: 2.7 };
const sq = (v: number) => Math.sign(v) * Math.pow(Math.abs(v), 2 / C.n);
const crownPoint = (phi: number, t: number, out = 0) => {
  const th = (t * Math.PI) / 2, r = Math.pow(Math.max(0, Math.cos(th)), 0.62), h = Math.pow(Math.sin(th), 0.88);
  return new THREE.Vector3(sq(Math.sin(phi)) * (C.a + out) * r, C.y + h * (C.h + out), C.z + sq(Math.cos(phi)) * (C.b + out) * r);
};
/** the point on the front (side = 1) or back (side = -1) of the crown above x at height y */
const crownAt = (x: number, y: number, side: 1 | -1, out = 0): V3 => {
  const h = Math.min(0.999, Math.max(0, (y - C.y) / (C.h + out))), th = Math.asin(Math.pow(h, 1 / 0.88)), r = Math.pow(Math.cos(th), 0.62);
  const s = Math.min(1, Math.pow(Math.abs(x) / ((C.a + out) * r), C.n / 2));
  return [x, y, C.z + side * Math.pow(Math.sqrt(1 - s * s), 2 / C.n) * (C.b + out) * r];
};
/** the arch cut out of the cap above the strap (worn backwards, so it sits over the forehead) */
const ARCH = { w: 0.325, h: 0.4 };

const surface = (cols: number, rows: number, at: (u: number, v: number) => THREE.Vector3, keep?: (p: THREE.Vector3) => boolean) => {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [], pts: THREE.Vector3[] = [];
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) {
    const p = at(i / cols, j / rows); pts.push(p); pos.push(p.x, p.y, p.z); uv.push(i / cols, j / rows);
  }
  const row = cols + 1;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const a = j * row + i;
    if (keep) { const mid = pts[a].clone().add(pts[a + 1]).add(pts[a + row]).add(pts[a + row + 1]).multiplyScalar(0.25); if (!keep(mid)) continue; }
    idx.push(a, a + 1, a + row, a + 1, a + row + 1, a + row);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

const logoPatch = (grp: THREE.Group, opts: HatOpts, side: 1 | -1, width: number, yMid: number) => {
  const logo = opts.logo!, height = width * (154 / 256);
  // two layers a little apart: a dark one behind gives the letters the relief of embroidery
  for (const [out, dy, color, outline] of [[0.012, -0.012, logo.outline ?? "#7a5210", logo.outline ?? "#7a5210"], [0.022, 0, logo.color, shade(logo.color, -0.14)]] as const) {
    const g = surface(24, 16, (u, v) => new THREE.Vector3(...crownAt(side * (u - 0.5) * width, yMid + dy + (v - 0.5) * height, side, out)));
    const m = mesh(grp, g, matte({ map: initials(logo.text, color, outline), transparent: true, roughness: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
    m.castShadow = false;
  }
};

export const capParts = (grp: THREE.Group, opts: HatOpts) => {
  const color = opts.hat ?? "#5a1d96";
  const fabric = cloth(color, "cap"); fabric.side = THREE.DoubleSide;
  const dark = matte({ color: shade(color, -0.07), roughness: 0.85 });
  const gold = matte(opts.logo ? { color: opts.logo.color, roughness: 0.36, metalness: 0.4 } : { color: shade(color, 0.07), roughness: 0.7 }); // no logo: the buckle is the cap's own colour

  const hole = (p: THREE.Vector3) => p.z > 0 && (p.x / ARCH.w) ** 2 + ((p.y - C.y) / ARCH.h) ** 2 < 1;
  mesh(grp, surface(120, 44, (u, v) => crownPoint(u * Math.PI * 2 - Math.PI, v), (p) => !hole(p)), fabric);

  // seams from the lower edge to the button, and the stitched band round the bottom
  const seam = (pts: THREE.Vector3[], r: number, m: THREE.Material) => mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, r, 6), m);
  for (const phi of [0.74, 1.72, 2.62, -0.74, -1.72, -2.62]) seam(Array.from({ length: 12 }, (_, i) => crownPoint(phi, (i / 11) * 0.985, 0.001)), 0.0075, dark);
  seam(Array.from({ length: 6 }, (_, i) => crownPoint(0, 0.6 + (i / 5) * 0.385, 0.001)), 0.0075, dark);
  const edgePhi = Math.asin(Math.pow(ARCH.w / C.a, C.n / 2));
  seam(Array.from({ length: 60 }, (_, i) => crownPoint(edgePhi + (i / 59) * (Math.PI * 2 - edgePhi * 2), 0.012, 0.004)), 0.022, fabric);
  seam(Array.from({ length: 33 }, (_, i) => { const a = (i / 32) * Math.PI; return new THREE.Vector3(...crownAt(Math.cos(a) * ARCH.w, C.y + 0.012 + Math.sin(a) * ARCH.h, 1, 0.003)); }), 0.021, fabric);
  mesh(grp, new THREE.SphereGeometry(0.085, 20, 12), fabric, [0, C.y + C.h + 0.012, C.z], [0, 0, 0], [1, 0.55, 1]);
  for (const phi of [1.2, -1.2, 2.2, -2.2]) { const p = crownPoint(phi, 0.68, 0.006); mesh(grp, new THREE.TorusGeometry(0.022, 0.007, 8, 16), dark, [p.x, p.y, p.z]).lookAt(p.x * 2, p.y + 0.5, p.z * 2); }

  // snapback strap across the arch, with its holes and a square buckle
  const sy = C.y + 0.085, xs = [-0.37, -0.2, 0, 0.2, 0.37];
  const strap: V3[] = xs.map((x) => crownAt(x, sy, 1, 0.012));
  mesh(grp, ribbon(strap, xs.map((x) => [x * 0.9, 0.1, 1] as V3), 0.135, 0.032), cloth(shade(color, -0.025), "strap"));
  for (let i = 0; i < 4; i++) { const p = crownAt(-0.27 + i * 0.065, sy, 1, 0.032); mesh(grp, new THREE.SphereGeometry(0.012, 8, 6), dark, p, [0, 0, 0], [1, 1, 0.4]); }
  const bz = crownAt(0.075, sy, 1, 0.047)[2];
  mesh(grp, rblock(0.205, 0.175, 0.05, 0.022), gold, [0.075, sy, bz]);
  mesh(grp, rblock(0.125, 0.095, 0.03, 0.012), matte(opts.logo ? { color: "#b9831a", roughness: 0.45, metalness: 0.4 } : { color: shade(color, 0.03), roughness: 0.75 }), [0.075, sy, bz + 0.016]);
  mesh(grp, rblock(0.125, 0.03, 0.025, 0.01), gold, [0.075, sy, bz + 0.032]);

  // the peak, sticking out behind: a half disc bent down at the sides and toward its edge
  const shape = new THREE.Shape();
  shape.moveTo(-0.72, 0.42);
  shape.bezierCurveTo(-0.76, 1.02, -0.45, 1.43, 0, 1.43);
  shape.bezierCurveTo(0.45, 1.43, 0.76, 1.02, 0.72, 0.42);
  shape.bezierCurveTo(0.5, 0.72, -0.5, 0.72, -0.72, 0.42);
  const peak = new THREE.ExtrudeGeometry(shape, { depth: 0.045, bevelEnabled: true, bevelThickness: 0.018, bevelSize: 0.018, bevelSegments: 3, curveSegments: 32 });
  peak.rotateX(-Math.PI / 2); // shape y becomes -z (backwards)
  const pos = peak.getAttribute("position");
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); pos.setY(i, pos.getY(i) - 0.2 * x * x - 0.2 * Math.max(0, -z - 0.66)); }
  peak.computeVertexNormals();
  mesh(grp, peak, fabric, [0, C.y + 0.015, C.z]);

  if (opts.logo) {
    logoPatch(grp, opts, 1, 0.52, C.y + 0.56);   // over the forehead, above the arch
    logoPatch(grp, opts, -1, 0.66, C.y + 0.42); // big, on the panel that now faces back
  }
};

// [root, control, tip, width]: hand-placed on the reference. Viewer's right = +x. A control point lower than the tip
// makes the lock flick up at its end. The bangs stay behind the strap (z < 0.66 above y 0.98).
type L = [V3, V3, V3, number];
const BANGS: L[] = [
  [[0.14, 1.14, 0.46], [-0.3, 1.08, 0.8], [-0.56, 0.66, 0.66], 0.16],
  [[0.08, 1.13, 0.48], [-0.1, 1.02, 0.74], [-0.27, 0.94, 0.66], 0.095],
  [[-0.04, 1.14, 0.46], [-0.46, 1.06, 0.75], [-0.76, 0.84, 0.54], 0.15],
  [[0.07, 1.14, 0.48], [0.08, 1.0, 0.72], [-0.05, 0.93, 0.66], 0.09],
  [[0.1, 1.14, 0.48], [0.26, 1.02, 0.73], [0.17, 0.93, 0.665], 0.095],
  [[0.17, 1.15, 0.46], [0.5, 1.04, 0.77], [0.53, 0.74, 0.65], 0.145],
  [[0.28, 1.14, 0.44], [0.62, 1.02, 0.68], [0.82, 0.92, 0.47], 0.13],
  [[-0.24, 1.06, 0.48], [-0.62, 0.8, 0.7], [-0.55, 0.5, 0.6], 0.115],
  [[0.36, 1.08, 0.46], [0.69, 0.8, 0.66], [0.62, 0.54, 0.59], 0.105],
];
const SIDE_L: L[] = [
  [[-0.66, 1.1, 0.34], [-0.9, 0.62, 0.5], [-0.64, 0.46, 0.55], 0.135],
  [[-0.66, 1.14, 0.2], [-0.96, 0.62, 0.3], [-1.1, 0.72, 0.38], 0.16],
  [[-0.7, 0.98, 0.12], [-0.86, 0.42, 0.24], [-1.02, 0.43, 0.36], 0.17],
  [[-0.66, 0.84, 0.18], [-0.84, 0.28, 0.32], [-0.65, 0.22, 0.46], 0.14],
  [[-0.7, 1.12, -0.12], [-1.1, 0.62, -0.08], [-1.1, 0.7, 0.04], 0.18],
  [[-0.68, 0.92, -0.32], [-0.9, 0.32, -0.36], [-1.04, 0.38, -0.26], 0.175],
  [[-0.62, 0.68, -0.18], [-0.82, 0.22, -0.2], [-0.76, 0.14, -0.02], 0.15],
  [[-0.5, 1.12, -0.46], [-0.96, 0.66, -0.52], [-0.94, 0.66, -0.68], 0.16],
];
const SIDE_R: L[] = [
  [[0.66, 1.1, 0.34], [0.9, 0.66, 0.5], [0.66, 0.52, 0.55], 0.135],
  [[0.66, 1.16, 0.2], [0.94, 0.8, 0.32], [1.08, 0.93, 0.36], 0.15],
  [[0.7, 1.0, 0.12], [0.88, 0.52, 0.24], [1.07, 0.6, 0.34], 0.165],
  [[0.66, 0.86, 0.18], [0.86, 0.34, 0.32], [0.76, 0.3, 0.45], 0.145],
  [[0.7, 1.12, -0.12], [1.1, 0.6, -0.08], [1.09, 0.67, 0.02], 0.18],
  [[0.68, 0.92, -0.32], [0.9, 0.34, -0.36], [1.03, 0.42, -0.28], 0.175],
  [[0.62, 0.68, -0.18], [0.82, 0.23, -0.2], [0.75, 0.15, -0.04], 0.15],
  [[0.5, 1.12, -0.46], [0.96, 0.64, -0.52], [0.96, 0.62, -0.68], 0.16],
];

export const buildDetailedCapHair = (color: string, opts: HatOpts = {}) => {
  const grp = new THREE.Group();
  const hair = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.66, metalness: 0, side: THREE.DoubleSide });
  const solid = matte({ color: shade(color, -0.04), roughness: 0.75 });
  // the mass under the cap: back and sides of the head, and a dome that shows through the arch
  mesh(grp, rblock(1.47, 0.9, 0.84, 0.34, 6), solid, [0, 0.79, -0.23]);
  mesh(grp, surface(64, 24, (u, v) => crownPoint(u * Math.PI * 2 - Math.PI, v, -0.045)), solid);
  const rnd = seeded(5);
  const put = ([root, ctrl, tip, w]: L, tone: number) => mesh(grp, lock(root, ctrl, tip, w, color, tone), hair);
  BANGS.forEach((l, i) => put(l, [0.015, -0.01, 0.0, 0.035, 0.025][i % 5]));
  [...SIDE_L, ...SIDE_R].forEach((l, i) => put(l, [0, 0.025, -0.02, 0.012][i % 4]));
  // strands that show through the arch above the strap, kept behind it
  for (const [x, tx, y] of [[0.17, -0.23, 1.12], [0.19, -0.07, 1.17], [0.05, -0.29, 1.19], [0.13, 0.28, 1.13], [0.1, 0.17, 1.23]] as const)
    put([[x * 0.5, 1.4, 0.45], [(x + tx) / 2, 1.33, 0.68], [tx, y - 0.02, 0.63], 0.095], rnd() * 0.03);
  // three tousled rows round the back, each lock flicking to one side in turn
  [[1.12, 0.54, 7], [0.9, 0.33, 8], [0.66, 0.12, 7]].forEach(([top, bottom, n], row) => {
    for (let i = 0; i < n; i++) {
      const phi = Math.PI + ((i / (n - 1)) - 0.5) * 2.35, flick = (i % 2 ? 1 : -1) * (0.14 + rnd() * 0.14);
      const at = (a: number, k: number, y: number): V3 => [Math.sin(a) * 0.74 * k, y, -0.06 + Math.cos(a) * 0.62 * k];
      const edge = Math.abs(phi - Math.PI) / 1.18;
      put([at(phi - flick * 0.4, 0.96, top), at(phi + flick * 0.3, 1.2 + rnd() * 0.08, bottom + edge * 0.07 - 0.03), at(phi + flick * 1.15, 1.18 + rnd() * 0.13, bottom + edge * 0.07 + 0.03 + rnd() * 0.07), 0.155 + rnd() * 0.035], (row - 1) * 0.012 + (i % 3) * 0.012 - 0.012);
    }
  });
  capParts(grp, opts);
  // hair and cap throw no shadow: bangs shadows cut across the eyes and made the face hard to read
  grp.traverse((o) => { o.castShadow = false; });
  return grp;
};

/** Brian-grade 6-panel stitched baseball cap worn FORWARDS (curved peak + embroidered logo in front, snapback arch in back)
 *  with sleek sculpted chestnut bangs, side locks & nape locks peeking cleanly underneath — built for KreekCraft! */
export const buildForwardCapHair = (color: string, opts: HatOpts = {}) => {
  const grp = new THREE.Group();
  const hair = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.58, metalness: 0, side: THREE.DoubleSide });
  const solid = matte({ color: shade(color, -0.05), roughness: 0.72 });

  // Clean dark-brown hair mass underneath sides & back (tucked cleanly inside crown, zero top poke!)
  mesh(grp, rblock(1.42, 0.72, 0.80, 0.30, 6), solid, [0, 0.74, -0.22]);

  const rnd = seeded(17);
  const put = ([root, ctrl, tip, w]: L, tone: number) => mesh(grp, lock(root, ctrl, tip, w, color, tone), hair);

  // Subtle swept bangs peeking right under the front curved visor (strictly above brows & eyes!)
  const FWD_BANGS: L[] = [
    [[0.18, 1.06, 0.52], [-0.14, 1.01, 0.69], [-0.36, 0.92, 0.64], 0.12],
    [[0.04, 1.06, 0.54], [0.02, 1.00, 0.68], [-0.10, 0.93, 0.64], 0.10],
    [[-0.08, 1.06, 0.54], [0.16, 1.00, 0.68], [0.24, 0.92, 0.64], 0.11],
    [[-0.24, 1.04, 0.50], [-0.52, 0.94, 0.64], [-0.58, 0.78, 0.58], 0.12],
    [[0.26, 1.04, 0.50], [0.54, 0.94, 0.64], [0.58, 0.78, 0.58], 0.12],
  ];
  FWD_BANGS.forEach((l, i) => put(l, [0.015, -0.01, 0.01, 0.025, 0.02][i % 5]));

  // Neat side tufts below the cap band (left & right)
  for (const s of [-1, 1]) {
    put([[s * 0.64, 1.00, 0.28], [s * 0.78, 0.76, 0.32], [s * 0.74, 0.58, 0.36], 0.13], 0.01);
    put([[s * 0.66, 0.98, 0.04], [s * 0.80, 0.72, 0.06], [s * 0.76, 0.54, 0.10], 0.14], -0.015);
    put([[s * 0.62, 0.96, -0.22], [s * 0.78, 0.70, -0.24], [s * 0.74, 0.52, -0.20], 0.14], 0.02);
  }
  // Tidy layered nape locks across the back under the snapback arch
  for (let i = 0; i < 7; i++) {
    const phi = Math.PI + ((i / 6) - 0.5) * 2.1;
    const at = (a: number, k: number, y: number): V3 => [Math.sin(a) * 0.72 * k, y, -0.06 + Math.cos(a) * 0.60 * k];
    put([at(phi, 0.96, 1.02), at(phi, 1.12, 0.76), at(phi, 1.08, 0.52 + (i % 2) * 0.05), 0.18], (i % 3 - 1) * 0.015);
  }

  // Exact Brian 6-panel stitched cap rotated 180 deg around Y -> curved peak & big embroidered front logo face +Z!
  const capGrp = new THREE.Group();
  capParts(capGrp, opts);
  capGrp.rotation.y = Math.PI;
  capGrp.position.set(0, 0.02, -0.03);
  grp.add(capGrp);

  grp.traverse((o) => { o.castShadow = false; o.receiveShadow = false; });
  return grp;
};
