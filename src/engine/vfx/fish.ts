// `fish`: the grumpy blenny of funny-baby-fish. One smooth head-and-body mesh (distance field, vertex colours), thick
// downturned lips (the lower one drops to "blub"), big blue eyes on top, head tufts and ray fins. It can wear Brian's
// backwards cap and a bib. The origin is the point of the belly under the head; it faces +z. Stateless per frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { buildFishBib } from "../avatar/detailed/accessories";
import { capParts } from "../avatar/detailed/cap";
import { makeCanvas, toTexture } from "../tex/textures";
import { meshSdf } from "./toad";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };

const C = (h: string) => new THREE.Color(h);
const step01 = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const hashN = (x: number, y: number, z: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
const noise = (x: number, y: number, z: number) => {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z), s = (t: number) => t * t * (3 - 2 * t), fx = s(x - ix), fy = s(y - iy), fz = s(z - iz);
  const L = (a: number, b: number, t: number) => a + (b - a) * t, n = (i: number, j: number, k: number) => hashN(ix + i, iy + j, iz + k);
  return L(L(L(n(0, 0, 0), n(1, 0, 0), fx), L(n(0, 1, 0), n(1, 1, 0), fx), fy), L(L(n(0, 0, 1), n(1, 0, 1), fx), L(n(0, 1, 1), n(1, 1, 1), fx), fy), fz);
};

const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };

/** head and body without the lips */
const baseSdf = (x: number, y: number, z: number) => {
  const ax = Math.abs(x);
  let d = ell(x, y, z, [0, 0.76, -0.1], [0.92, 0.66, 0.8]);                       // skull
  d = smin(d, ell(x, y, z, [0, 1.0, 0.12], [0.68, 0.42, 0.6]), 0.22);             // forehead
  d = smin(d, ell(ax, y, z, [0.5, 0.62, 0.14], [0.5, 0.44, 0.52]), 0.22);         // cheeks
  d = smin(d, ell(x, y, z, [0, 0.74, 0.46], [0.52, 0.32, 0.42]), 0.2);            // snout
  d = smin(d, ell(x, y, z, [0, 0.44, 0.3], [0.56, 0.3, 0.46]), 0.2);              // chin
  d = smin(d, ell(ax, y, z, [0.42, 1.2, 0.3], [0.31, 0.27, 0.32]), 0.14);         // eye mounds
  d = smin(d, ell(x, y, z, [0, 0.68, -0.8], [0.62, 0.52, 0.76]), 0.3);            // shoulders
  d = smin(d, ell(x, y, z, [0, 0.64, -1.5], [0.4, 0.4, 0.72]), 0.32);
  d = smin(d, ell(x, y, z, [0, 0.62, -2.15], [0.2, 0.28, 0.56]), 0.28);           // tail stalk
  return d;
};
/** first point of `sdf` hit by a ray going -z through (x, y), lifted by `out` */
const front = (sdf: (x: number, y: number, z: number) => number, x: number, y: number, out = 0) => {
  let z = 1.8;
  while (z > -0.5 && sdf(x, y, z) > 0.002) z -= Math.max(0.004, sdf(x, y, z) * 0.6);
  return new THREE.Vector3(x, y, z + out);
};
/** a chain of tapering capsules */
const chain = (pts: THREE.Vector3[], rad: number[]) => (x: number, y: number, z: number) => {
  let best = 1e9;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
    const h = Math.min(1, Math.max(0, ((x - a.x) * dx + (y - a.y) * dy + (z - a.z) * dz) / (dx * dx + dy * dy + dz * dz)));
    const d = Math.hypot(x - a.x - dx * h, y - a.y - dy * h, z - a.z - dz * h) - (rad[i] + (rad[i + 1] - rad[i]) * h);
    if (d < best) best = d;
  }
  return best;
};

/** frown-shaped lip: the corners hang down */
const lipLine = (half: number, mid: number, drop: number, out: number, thick: number, thin: number) => {
  const n = 11, pts: THREE.Vector3[] = [], rad: number[] = [];
  for (let i = 0; i < n; i++) {
    const u = (i / (n - 1)) * 2 - 1, x = u * half, y = mid - drop * u * u;
    pts.push(front(baseSdf, x, y, out)); rad.push(thick - (thick - thin) * u * u);
  }
  return { pts, rad };
};
const UPPER = () => lipLine(0.66, 0.755, 0.28, 0.03, 0.125, 0.07);
const LOWER = () => lipLine(0.6, 0.43, 0.13, 0.07, 0.15, 0.07);

/** maroon skin, dusky navy cheek patches with a pale spot, darker back, fine speckles */
const skinAt = (x: number, y: number, z: number, out: THREE.Color) => {
  const ax = Math.abs(x);
  out.copy(C("#6a3f55")).lerp(C("#86536a"), step01(0.5, 0.68, noise(x * 3.3, y * 3.3, z * 3.3)));
  out.lerp(C("#432743"), step01(1.02, 1.4, y + (noise(x * 4, y * 4, z * 4) - 0.5) * 0.4) * 0.85);
  const patch = 1 - step01(0.26, 0.5, Math.hypot((ax - 0.78) * 1.1, y - 0.92, (z - 0.12) * 0.8) + (noise(x * 6, y * 6, z * 6) - 0.5) * 0.18);
  out.lerp(C("#222346"), patch * 0.92);
  out.lerp(C("#b08a8e"), (1 - step01(0.07, 0.12, Math.hypot(ax - 0.86, y - 0.94, z - 0.3))) * 0.8);
  out.lerp(C("#2a1730"), step01(0.68, 0.8, noise(x * 13, y * 13, z * 13 + 5)) * 0.65);
  out.lerp(C("#c89aa0"), step01(0.76, 0.85, noise(x * 19 + 3, y * 19, z * 19)) * 0.55);
  out.lerp(C("#9a6a74"), (1 - step01(0.25, 0.55, y)) * 0.6);
  return out;
};
const lipAt = (x: number, y: number, z: number, out: THREE.Color) => {
  out.copy(C("#80505f")).lerp(C("#99677a"), step01(0.45, 0.66, noise(x * 7, y * 7, z * 7)));
  out.lerp(C("#4a2a3c"), step01(0.66, 0.8, noise(x * 16, y * 16 + 2, z * 16)) * 0.55);
  return out;
};

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const irisTexture = () => paint(512, 256, (g) => { // sphere map, u = 0.25 faces +z
  const disc = (r: number, c: string, x = 128, y = 128) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
  g.fillStyle = "#8f9a8e"; g.fillRect(0, 0, 512, 256);
  disc(86, "#c9d6d2"); disc(68, "#2f58a8"); disc(58, "#4a7fd0"); disc(42, "#1a2f66"); disc(30, "#05070f");
  disc(14, "#ffffff", 104, 104); disc(6, "#e8f4ff", 150, 148);
});
const finTexture = () => paint(256, 256, (g) => {
  const r = rng(77);
  g.fillStyle = "#6c3f57"; g.fillRect(0, 0, 256, 256);
  g.lineCap = "round";
  for (let i = 0; i < 26; i++) { g.strokeStyle = i % 2 ? "rgba(46,24,46,0.7)" : "rgba(200,140,150,0.55)"; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(0, 128); g.lineTo(256, (i / 25) * 256); g.stroke(); }
  for (let i = 0; i < 240; i++) { g.fillStyle = `rgba(30,14,34,${0.2 + r() * 0.4})`; g.beginPath(); g.arc(r() * 256, r() * 256, 1 + r() * 3, 0, 7); g.fill(); }
});

let GEO: { body: THREE.BufferGeometry; lower: THREE.BufferGeometry; upper: ReturnType<typeof UPPER> } | null = null;
const geometry = () => {
  if (GEO) return GEO;
  const upper = UPPER(), lower = LOWER(), up = chain(upper.pts, upper.rad), low = chain(lower.pts, lower.rad);
  const bodySdf = (x: number, y: number, z: number) => smin(baseSdf(x, y, z), up(x, y, z), 0.06);
  const body = meshSdf(bodySdf, [-1.15, 0, -2.8], [1.15, 1.6, 1.3], 0.03, (x, y, z, out) => up(x, y, z) < 0.025 ? lipAt(x, y, z, out) : skinAt(x, y, z, out));
  const lip = meshSdf(low, [-0.85, 0, 0], [0.85, 0.8, 1.5], 0.022, lipAt);
  return (GEO = { body, lower: lip, upper });
};

export const buildFish = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), body = new THREE.Group();
  root.add(body);
  const { body: bodyGeo, lower, upper } = geometry();
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.38, emissive: "#22101c", emissiveIntensity: 0.55 });
  const plain = (color: string, rough = 0.5, glow = 0.06) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  add(body, bodyGeo, skin);
  // the inside of the mouth, then the lower lip that drops over it
  const dark = plain("#1a0a14", 0.6, 0);
  const inside = new THREE.CatmullRomCurve3(upper.pts.map((v, i) => { const u = (i / (upper.pts.length - 1)) * 2 - 1; return front(baseSdf, v.x * 0.9, 0.6 - 0.22 * u * u, 0.04); }));
  add(body, new THREE.TubeGeometry(inside, 40, 0.07, 10), dark);
  const hole = add(body, new THREE.SphereGeometry(0.3, 20, 14), dark);
  hole.position.copy(front(baseSdf, 0, 0.55, -0.12));
  const jaw = new THREE.Group(); body.add(jaw);
  add(jaw, lower, skin);
  // eyes, lids and the tufts above them
  const iris = new THREE.MeshStandardMaterial({ map: irisTexture(), roughness: 0.06, emissive: "#ffffff", emissiveIntensity: 0.22 });
  iris.emissiveMap = iris.map;
  const lidMat = plain("#6a3f55"), rim = plain("#a9a58c", 0.35, 0.1), tuft = plain("#b09a62", 0.6, 0.12);
  const eyes: THREE.Group[] = [], lids: THREE.Group[] = [];
  const UP = new THREE.Vector3(0, 1, 0);
  const spike = (parent: THREE.Object3D, from: P3, to: P3, r: number) => {
    const a = new THREE.Vector3(...from), d = new THREE.Vector3(...to).sub(a), len = d.length();
    const o = add(parent, new THREE.CylinderGeometry(r * 0.2, r, len, 8), tuft);
    o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(UP, d.normalize());
  };
  for (const s of [-1, 1]) {
    const socket = new THREE.Group(); socket.position.set(s * 0.43, 1.36, 0.46); socket.rotation.y = s * 0.3; body.add(socket);
    const ring = add(socket, new THREE.TorusGeometry(0.228, 0.045, 10, 36), rim, 0, 0, 0.09); ring.rotation.x = -0.12;
    const eye = new THREE.Group(); socket.add(eye); eyes.push(eye);
    add(eye, new THREE.SphereGeometry(0.245, 32, 22), iris);
    const hinge = new THREE.Group(); socket.add(hinge); lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.262, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.5), lidMat);
    for (let i = 0; i < 4; i++) {
      const a = (i - 1.5) * 0.38, x = s * 0.43 + Math.sin(a) * 0.12, len = 0.2 + (i % 2) * 0.1;
      spike(body, [x, 1.55, 0.36], [x + Math.sin(a) * len + s * 0.04, 1.55 + Math.cos(a) * len, 0.34], 0.028);
    }
  }
  for (const x of [-0.16, 0.16]) { const at = front(baseSdf, x, 0.98, 0); spike(body, [x, at.y, at.z - 0.03], [x * 1.4, at.y + 0.13, at.z + 0.08], 0.022); add(body, new THREE.SphereGeometry(0.035, 10, 8), dark, x * 1.3, 0.9, front(baseSdf, x * 1.3, 0.9, -0.012).z); }
  // fins
  const finMat = new THREE.MeshStandardMaterial({ map: finTexture(), side: THREE.DoubleSide, roughness: 0.45, transparent: true, opacity: 0.93, emissive: "#2a1220", emissiveIntensity: 0.6 });
  const fin = (parent: THREE.Object3D, pts: [number, number][]) => {
    const shape = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
    const geo = new THREE.ShapeGeometry(shape, 1), pos = geo.getAttribute("position"), uv = geo.getAttribute("uv");
    geo.computeBoundingBox();
    const bb = geo.boundingBox!;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) - bb.min.x) / (bb.max.x - bb.min.x), (pos.getY(i) - bb.min.y) / (bb.max.y - bb.min.y));
    return add(parent, geo, finMat);
  };
  // the back fin: a row of spines, drawn in the z/y plane
  const back: [number, number][] = [[-2.25, 0.78]];
  for (let i = 0; i < 9; i++) { const u = i / 8, z = -2.15 + u * 1.75, top = 1.02 + Math.sin(u * 2.6) * 0.62 + u * 0.12; back.push([z, top + 0.14], [z + 0.11, top - 0.04]); }
  back.push([-0.2, 1.26], [-0.6, 1.08], [-1.4, 0.82]);
  fin(body, back).rotation.y = -Math.PI / 2;
  const fan = (radius: number, a0: number, a1: number): [number, number][] => {
    const out: [number, number][] = [[0, -0.07]];
    for (let i = 0; i <= 16; i++) { const a = a0 + ((a1 - a0) * i) / 16, r = radius * (i % 2 ? 0.86 : 1); out.push([Math.cos(a) * r, Math.sin(a) * r]); }
    out.push([0, 0.07]);
    return out;
  };
  const sideFins = [-1, 1].map((s) => {
    const mount = new THREE.Group(); mount.position.set(s * 0.84, 0.54, -0.22); mount.scale.x = s; body.add(mount);
    const swing = new THREE.Group(); mount.add(swing);
    fin(swing, fan(0.78, -1.05, 0.6)).rotation.y = 0.55;
    return swing;
  });
  const tail = new THREE.Group(); tail.position.set(0, 0.62, -2.6); body.add(tail);
  fin(tail, fan(0.72, -0.85, 0.85)).rotation.y = Math.PI / 2;
  // what Brian was wearing
  if (p.cap) {
    const hat = new THREE.Group(); hat.position.set(0, 0.5, -0.36); hat.rotation.x = -0.2; hat.scale.setScalar(0.86); body.add(hat);
    capParts(hat, { hat: "#521179", logo: { text: "ES", color: "#fcaa00", outline: "#764803" } });
  }
  if (p.bib) { // Brian's bib, tied under the chin with its strap
    const mount = new THREE.Group(); mount.position.set(0, 0.34, 0.93); mount.rotation.x = -0.1; body.add(mount);
    mount.add(buildFishBib(p.bib as string));
    const strap = plain("#3f8fd0", 0.8);
    for (const s of [-1, 1]) add(mount, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(s * 0.55, 0.08, 0.04), new THREE.Vector3(s * 0.86, 0.22, -0.35), new THREE.Vector3(s * 0.94, 0.4, -0.9)]), 20, 0.04, 8), strap);
  }

  const span = (keys: { f: number; ease?: string }[], f: number) => {
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = Math.max(0, i - 1), b = Math.min(i, keys.length - 1);
    const t = a === b || keys[b].f === keys[a].f ? (f >= keys[b].f ? 1 : 0) : ease(keys[b].ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - keys[a].f) / (keys[b].f - keys[a].f))));
    return { a, b, t };
  };
  const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const s = span(keys, f); return keys[s.a].v + (keys[s.b].v - keys[s.a].v) * s.t; };
  const rad = THREE.MathUtils.degToRad;

  const update = (f: number) => {
    const open = num(p.mouth, f, 0) + 0.04 * Math.max(0, Math.sin(f * 0.2));
    jaw.position.y = -0.11 * open; jaw.rotation.x = rad(4 * open);
    hole.scale.set(1.25, 0.12 + open * 0.55, 0.42);
    const lid = num(p.lids, f, 0.04), gx = num(p.gazeX, f, 0), gy = num(p.gazeY, f, 0);
    lids.forEach((h) => { h.rotation.x = rad(-82 + lid * 170); });
    eyes.forEach((e, i) => e.rotation.set(rad(-gy), rad(gx + (i ? -4 : 4)), 0));
    const wave = num(p.wave, f, 0), flap = Math.sin(f * 0.18) * 0.1;
    sideFins.forEach((s, i) => { const hi = i === 1 ? wave : 0; s.rotation.z = flap * (1 - hi) + hi * (0.95 + Math.sin(f * 0.75) * 0.4); s.rotation.y = -0.55 * hi; s.position.set(0.34 * hi, 0.3 * hi, 0.55 * hi); s.scale.setScalar(1 + 1.0 * hi); });
    tail.rotation.y = Math.sin(f * 0.2) * 0.18 * (1 + (p.wag ?? 0));
    const breath = 1 + 0.012 * Math.sin(f * 0.22);
    body.scale.set(breath, 2 - breath, 1);
    const keys = (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as { f: number; pos: P3; ease?: string }[];
    const s = span(keys, f);
    root.position.fromArray(keys[s.a].pos).lerp(new THREE.Vector3(...keys[s.b].pos), s.t);
    root.rotation.set(rad(num(p.pitch, f, 0)), rad(num(p.yaw, f, 0)), rad(num(p.roll, f, 0)), "YXZ");
    root.scale.setScalar((p.scale as number) ?? 1);
  };
  update(0);
  return { object: root, update };
};
