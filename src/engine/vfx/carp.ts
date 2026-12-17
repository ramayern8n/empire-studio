// `carp`: the unimpressed river fish of funny-remix ice cream. It stands upright like a cone (that is why Brian
// mistakes it for one): a round head on top with its face to +z, the body tapering down to a tail fin at the origin,
// grey-green scales, pale belly, whiskers, heavy lids, and a dollop of soft-serve on its head. Stateless per frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { buildSwirl, place } from "./icecream";
import { meshSdf } from "./toad";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };

const C = (h: string) => new THREE.Color(h);
const step01 = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const hashN = (x: number, y: number, z: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };

const baseSdf = (x: number, y: number, z: number) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 2.2, 0], [0.86, 0.72, 0.7]);                              // head
  d = smin(d, ell(ax, y, z, [0.42, 1.98, 0.14], [0.46, 0.42, 0.48]), 0.2);           // cheeks
  d = smin(d, ell(x, y, z, [0, 1.5, -0.04], [0.66, 0.78, 0.54]), 0.3);               // chest
  d = smin(d, ell(x, y, z, [0, 0.92, -0.08], [0.4, 0.62, 0.34]), 0.3);               // belly to tail
  d = smin(d, ell(x, y, z, [0, 0.5, -0.08], [0.19, 0.42, 0.16]), 0.24);              // tail stalk
  return d;
};
/** first point of `sdf` hit by a ray going -z through (x, y), lifted by `out` */
const front = (sdf: (x: number, y: number, z: number) => number, x: number, y: number, out = 0) => {
  let z = 1.6;
  while (z > -0.3 && sdf(x, y, z) > 0.002) z -= Math.max(0.004, sdf(x, y, z) * 0.6);
  return new THREE.Vector3(x, y, z + out);
};
/** a downturned lip as a chain of spheres */
const lip = (half: number, mid: number, drop: number, out: number, thick: number) => {
  const n = 13;
  return Array.from({ length: n }, (_, i) => { const u = (i / (n - 1)) * 2 - 1; return { p: front(baseSdf, u * half, mid - drop * u * u, out), r: thick * (1 - 0.45 * u * u) }; });
};
const chain = (pts: { p: THREE.Vector3; r: number }[]) => (x: number, y: number, z: number) => {
  let best = 1e9;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i].p, b = pts[i + 1].p, dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
    const h = Math.min(1, Math.max(0, ((x - a.x) * dx + (y - a.y) * dy + (z - a.z) * dz) / (dx * dx + dy * dy + dz * dz)));
    const d = Math.hypot(x - a.x - dx * h, y - a.y - dy * h, z - a.z - dz * h) - (pts[i].r + (pts[i + 1].r - pts[i].r) * h);
    if (d < best) best = d;
  }
  return best;
};

/** grey-green back with rows of scales, cream belly and throat */
const skinAt = (x: number, y: number, z: number, out: THREE.Color) => {
  out.copy(C("#7d9468"));
  out.lerp(C("#4c6248"), step01(2.25, 2.8, y) * 0.9 + step01(0.1, -0.45, z) * 0.8);
  // scales: offset rows of arcs on the flanks
  const row = y * 6.2, col = Math.atan2(x, z) * 7 + (Math.floor(row) % 2) * 0.5;
  const du = (col - Math.floor(col)) - 0.5, dv = row - Math.floor(row);
  const edge = step01(0.3, 0.5, Math.hypot(du, dv * 0.8 - 0.1));
  const flank = 1 - step01(1.9, 2.3, y);
  out.lerp(C("#3f5440"), edge * 0.45 * flank);
  out.lerp(C("#c9d29a"), (1 - step01(0.1, 0.35, Math.hypot(du, dv - 0.65))) * 0.35 * flank);
  const belly = (1 - step01(0.28, 0.52, Math.abs(x))) * step01(0.0, 0.3, z) * (1 - step01(1.75, 2.0, y));
  out.lerp(C("#efe6c4"), belly);
  out.lerp(C("#d9c98a"), (1 - step01(1.7, 2.0, y)) * step01(0.1, 0.4, z) * 0.35);
  out.lerp(C("#2f3f30"), step01(0.74, 0.86, hashN(Math.floor(x * 11), Math.floor(y * 11), Math.floor(z * 11))) * 0.3);
  return out;
};
const lipAt = (x: number, y: number, z: number, out: THREE.Color) => out.copy(C("#cf8675")).lerp(C("#e2a898"), step01(0.45, 0.75, hashN(Math.floor(x * 30), Math.floor(y * 30), Math.floor(z * 30))) * 0.5);

const UPPER = () => lip(0.5, 1.86, 0.2, 0.02, 0.085);
const LOWER = () => lip(0.45, 1.66, 0.11, 0.05, 0.1);
let GEO: { body: THREE.BufferGeometry; lower: THREE.BufferGeometry; upper: ReturnType<typeof UPPER> } | null = null;
const geometry = () => {
  if (GEO) return GEO;
  const upper = UPPER(), up = chain(upper), low = chain(LOWER());
  const body = meshSdf((x, y, z) => smin(baseSdf(x, y, z), up(x, y, z), 0.05), [-1.1, 0, -1], [1.1, 3.0, 1.2], 0.028, (x, y, z, out) => up(x, y, z) < 0.02 ? lipAt(x, y, z, out) : skinAt(x, y, z, out));
  const lower = meshSdf(low, [-0.65, 1.3, 0], [0.65, 1.9, 1.3], 0.02, lipAt);
  return (GEO = { body, lower, upper });
};

const eyeTexture = () => {
  const { canvas, ctx } = makeCanvas(512, 256); // sphere map, u = 0.25 faces +z
  const disc = (r: number, c: string, x = 128, y = 128) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); };
  ctx.fillStyle = "#eee9d8"; ctx.fillRect(0, 0, 512, 256);
  disc(70, "#c98f1e"); disc(58, "#f0bc3a"); disc(36, "#0a0806");
  disc(11, "#ffffff", 108, 108);
  return toTexture(canvas);
};
const finTexture = () => {
  const { canvas, ctx } = makeCanvas(256, 256), r = rng(52);
  ctx.fillStyle = "#c9803a"; ctx.fillRect(0, 0, 256, 256);
  ctx.lineCap = "round";
  for (let i = 0; i < 24; i++) { ctx.strokeStyle = i % 2 ? "rgba(110,52,18,0.65)" : "rgba(255,214,140,0.6)"; ctx.lineWidth = 2 + r() * 4; ctx.beginPath(); ctx.moveTo(128, 0); ctx.lineTo((i / 23) * 256, 256); ctx.stroke(); }
  return toTexture(canvas);
};

export const buildCarp = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), body = new THREE.Group(), sized = new THREE.Group();
  root.add(sized); sized.add(body);
  const { body: bodyGeo, lower, upper } = geometry();
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.3, emissive: "#1c2416", emissiveIntensity: 0.5 });
  const plain = (color: string, rough = 0.5, glow = 0.08) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  add(body, bodyGeo, skin);
  // the mouth: a dark line that opens when the lower lip drops
  const dark = plain("#241010", 0.6, 0);
  const inside = new THREE.CatmullRomCurve3(upper.map((q) => front(baseSdf, q.p.x * 0.94, q.p.y - 0.11, 0.015)));
  add(body, new THREE.TubeGeometry(inside, 40, 0.04, 10), dark);
  const hole = add(body, new THREE.SphereGeometry(0.2, 18, 12), dark);
  hole.position.copy(front(baseSdf, 0, 1.73, -0.1));
  const jaw = new THREE.Group(); body.add(jaw);
  add(jaw, lower, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.16, emissive: "#3a1a14", emissiveIntensity: 0.4 }));
  // scales: offset rows of thin arcs lying on the flanks, back and crown (the face and belly stay smooth)
  {
    const spots: THREE.Matrix4[] = [], n = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), e = 0.01;
    for (let row = 0, y = 0.72; y < 2.82; row++, y += 0.115) {
      const step = 0.19 / Math.max(0.3, y > 1.8 ? 0.82 : y > 1.2 ? 0.62 : 0.34);
      for (let a = -Math.PI + (row % 2) * step * 0.5; a < Math.PI; a += step) {
        const face = Math.abs(a) < (y > 1.55 ? 1.25 : 0.75);
        if (face) continue;
        const dx = Math.sin(a), dz = Math.cos(a);
        let q = 1.7, x = dx * q, z = dz * q - 0.05, d = baseSdf(x, y, z);
        while (q > 0.05 && d > 0.003) { q -= Math.max(0.004, d * 0.6); x = dx * q; z = dz * q - 0.05; d = baseSdf(x, y, z); }
        if (q <= 0.06) continue;
        n.set(baseSdf(x + e, y, z) - baseSdf(x - e, y, z), baseSdf(x, y + e, z) - baseSdf(x, y - e, z), baseSdf(x, y, z + e) - baseSdf(x, y, z - e)).normalize();
        const right = new THREE.Vector3().crossVectors(up, n).normalize(), top = new THREE.Vector3().crossVectors(n, right);
        spots.push(new THREE.Matrix4().makeBasis(right, top, n).setPosition(x + n.x * 0.004, y + n.y * 0.004, z + n.z * 0.004));
      }
    }
    const arc = new THREE.TorusGeometry(0.082, 0.0105, 5, 12, Math.PI); arc.rotateZ(Math.PI);
    const scales = new THREE.InstancedMesh(arc, plain("#48603f", 0.3, 0.06), spots.length);
    spots.forEach((m, i) => scales.setMatrixAt(i, m));
    scales.receiveShadow = true; body.add(scales);
  }
  // gill lines behind the cheeks
  for (const s of [-1, 1]) {
    const pts = Array.from({ length: 9 }, (_, i) => {
      const y = 1.6 + (i / 8) * 0.95, a = s * (1.12 - Math.sin((i / 8) * Math.PI) * 0.22);
      let q = 1.7, x = Math.sin(a) * q, z = Math.cos(a) * q;
      while (q > 0.05 && baseSdf(x, y, z) > 0.003) { q -= Math.max(0.004, baseSdf(x, y, z) * 0.6); x = Math.sin(a) * q; z = Math.cos(a) * q; }
      return new THREE.Vector3(x * 1.012, y, z * 1.012);
    });
    add(body, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.024, 8), plain("#34462f", 0.4, 0.04));
  }
  // whiskers
  const whisker = plain("#b9a06a", 0.6, 0.12);
  for (const s of [-1, 1]) {
    const from = upper[s < 0 ? 0 : upper.length - 1].p;
    const curve = new THREE.CatmullRomCurve3([from.clone(), new THREE.Vector3(s * 0.8, 1.55, from.z + 0.1), new THREE.Vector3(s * 0.95, 1.18, from.z + 0.02), new THREE.Vector3(s * 0.88, 0.9, from.z - 0.05)]);
    add(body, new THREE.TubeGeometry(curve, 30, 0.033, 8), whisker);
    add(body, new THREE.SphereGeometry(0.05, 10, 8), whisker).position.copy(curve.getPoint(1));
  }
  // eyes, heavy lids, nostrils
  const iris = new THREE.MeshStandardMaterial({ map: eyeTexture(), roughness: 0.08, emissive: "#ffffff", emissiveIntensity: 0.2 });
  iris.emissiveMap = iris.map;
  const lidMat = plain("#5d7552"), rim = plain("#93a878", 0.4);
  const eyes: THREE.Group[] = [], lids: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const socket = new THREE.Group(); socket.position.set(s * 0.44, 2.38, 0.5); socket.rotation.y = s * 0.34; body.add(socket);
    add(socket, new THREE.TorusGeometry(0.228, 0.045, 10, 36), rim, 0, 0, 0.09);
    const eye = new THREE.Group(); socket.add(eye); eyes.push(eye);
    add(eye, new THREE.SphereGeometry(0.245, 32, 22), iris);
    const hinge = new THREE.Group(); socket.add(hinge); lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.263, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    const brow = add(socket, new THREE.CapsuleGeometry(0.062, 0.34, 6, 12), plain("#4c6344", 0.45, 0.08), -s * 0.01, 0.255, 0.16);
    brow.rotation.z = Math.PI / 2 + s * 0.12;
    add(body, new THREE.SphereGeometry(0.035, 10, 8), dark, s * 0.11, 2.14, front(baseSdf, s * 0.11, 2.14, -0.01).z);
  }
  // fins: tail at the bottom, two little side fins, a crest down the back
  const finMat = new THREE.MeshStandardMaterial({ map: finTexture(), side: THREE.DoubleSide, roughness: 0.4, emissive: "#3a1e08", emissiveIntensity: 0.55 });
  const fin = (parent: THREE.Object3D, pts: [number, number][]) => {
    const geo = new THREE.ShapeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), 1), pos = geo.getAttribute("position"), uv = geo.getAttribute("uv");
    geo.computeBoundingBox();
    const bb = geo.boundingBox!;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) - bb.min.x) / (bb.max.x - bb.min.x), (pos.getY(i) - bb.min.y) / (bb.max.y - bb.min.y));
    return add(parent, geo, finMat);
  };
  const tail = new THREE.Group(); tail.position.set(0, 0.34, -0.08); body.add(tail);
  fin(tail, [[-0.1, 0.1], [-0.62, -0.5], [-0.3, -0.42], [0, -0.26], [0.3, -0.42], [0.62, -0.5], [0.1, 0.1]]);
  const ray = plain("#8a4a1c", 0.45, 0.1);
  const sides = [-1, 1].map((s) => {
    const mount = new THREE.Group(); mount.position.set(s * 0.64, 1.66, 0.14); mount.scale.x = s; body.add(mount);
    const swing = new THREE.Group(); mount.add(swing);
    const leaf = new THREE.Group(); leaf.rotation.y = -0.35; swing.add(leaf);
    const tips: [number, number][] = [[0.5, 0.36], [0.78, 0.16], [0.82, -0.1], [0.66, -0.32], [0.38, -0.42]];
    const edge: [number, number][] = [[0, 0.14]];
    tips.forEach(([x, y], i) => { edge.push([x, y]); if (i < tips.length - 1) edge.push([(x + tips[i + 1][0]) * 0.43, (y + tips[i + 1][1]) * 0.43]); });
    edge.push([0, -0.14]);
    fin(leaf, edge);
    for (const [x, y] of tips) add(leaf, new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(0, 0, 0.012), new THREE.Vector3(x, y, 0.012)), 4, 0.016, 6), ray);
    return swing;
  });
  const crest = fin(body, [[0.2, 2.8], [0.55, 2.95], [0.6, 2.55], [0.86, 2.5], [0.74, 2.1], [0.9, 1.8], [0.68, 1.55], [0.72, 1.2], [0.4, 1.0], [0.25, 1.6], [0.35, 2.4]]);
  crest.rotation.y = Math.PI / 2; crest.position.z = 0;
  // the dollop of ice cream that fooled him
  const dollop = buildSwirl(0.82); dollop.position.set(0.02, 2.82, 0.06); dollop.rotation.z = -0.1; body.add(dollop);

  const span = (keys: Key[], f: number) => {
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    const t = a === b || a.f === b.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
    return a.v + (b.v - a.v) * t;
  };
  const num = (keys: Key[] | undefined, f: number, d: number) => (keys?.length ? span(keys, f) : d);
  const rad = THREE.MathUtils.degToRad;

  const update = (f: number) => {
    const open = num(p.mouth, f, 0) + 0.05 * Math.max(0, Math.sin(f * 0.18));
    jaw.position.y = -0.12 * open;
    hole.scale.set(1.3, 0.1 + open * 0.75, 0.45);
    const lid = num(p.lids, f, 0.42), gx = num(p.gazeX, f, 0), gy = num(p.gazeY, f, 0);
    lids.forEach((h) => { h.rotation.x = rad(-82 + lid * 170); });
    eyes.forEach((e, i) => e.rotation.set(rad(-gy), rad(gx + (i ? -6 : 6)), 0));
    const flap = Math.sin(f * 0.2) * 0.14;
    sides.forEach((s) => { s.rotation.z = flap; });
    tail.rotation.y = Math.sin(f * 0.22) * 0.25;
    body.rotation.z = Math.sin(f * 0.07) * 0.02;
    place(root, (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as { f: number; pos: P3; rot?: P3; ease?: string }[], f);
    sized.scale.setScalar(p.scale ?? 1);
  };
  update(0);
  return { object: root, update };
};
