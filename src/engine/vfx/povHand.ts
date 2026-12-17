// `povHand`: the friend's hand and sleeve seen from their own point of view (funny-remix ice cream). One smooth hand
// (distance field, vertex colours): palm, four fingers and a thumb that wrap a cone held upright at the origin, nails,
// a wrist, a ribbed cuff and a wrinkled sleeve running toward +z and down. closeAt: the open hand closes on that
// frame; openAt: it lets go again. keys: pos/rot.
import * as THREE from "three";
import { place } from "./icecream";
import { meshSdf } from "./toad";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Chain = { pts: P3[]; r: number[] };

const C = (h: string) => new THREE.Color(h);
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const chainDist = (c: Chain, x: number, y: number, z: number) => {
  let best = 1e9;
  for (let i = 0; i < c.pts.length - 1; i++) {
    const a = c.pts[i], b = c.pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const h = Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / (dx * dx + dy * dy + dz * dz)));
    const d = Math.hypot(x - a[0] - dx * h, y - a[1] - dy * h, z - a[2] - dz * h) - (c.r[i] + (c.r[i + 1] - c.r[i]) * h);
    if (d < best) best = d;
  }
  return best;
};

/** the four fingers and the thumb; `open` spreads them away from the cone */
const digits = (open: boolean): Chain[] => {
  const fingers = [[0.225, 0.103], [0.015, 0.106], [-0.195, 0.1], [-0.39, 0.085]].map(([y, rad], i) => {
    const R = 0.37 + y * 0.22 - (i === 3 ? 0.02 : 0);
    const angles = open ? [-4, -38, -68, -94] : [-4, -70, -136, -194];
    const pts = angles.map((deg, k): P3 => {
      const a = (deg * Math.PI) / 180, q = R + (open ? [0, 0.07, 0.17, 0.3][k] : k === 0 ? 0.06 : 0);
      return [Math.cos(a) * q, y - k * 0.012, Math.sin(a) * q];
    });
    return { pts, r: [rad * 1.12, rad, rad * 0.94, rad * 0.82] };
  });
  const thumb: Chain = open
    ? { pts: [[0.44, -0.06, 0.26], [0.44, 0.16, 0.48], [0.35, 0.31, 0.62], [0.24, 0.42, 0.7]], r: [0.17, 0.13, 0.11, 0.092] }
    : { pts: [[0.44, -0.06, 0.26], [0.27, 0.13, 0.41], [0.05, 0.18, 0.4], [-0.14, 0.18, 0.33]], r: [0.17, 0.128, 0.11, 0.092] };
  return [...fingers, thumb];
};

const WRIST: Chain = { pts: [[0.5, -0.12, 0.17], [0.8, -0.36, 0.66], [1.1, -0.6, 1.16]], r: [0.25, 0.222, 0.26] };

const build = (open: boolean) => {
  const all = digits(open);
  const sdf = (x: number, y: number, z: number) => {
    let f = 1e9;
    for (let i = 0; i < 4; i++) f = smin(f, chainDist(all[i], x, y, z), 0.012);
    let palm = ell(x, y, z, [0.47, -0.07, 0.08], [0.17, 0.37, 0.29]);
    palm = smin(palm, ell(x, y, z, [0.43, -0.09, 0.24], [0.16, 0.22, 0.19]), 0.1);
    palm = smin(palm, chainDist(WRIST, x, y, z), 0.14);
    return smin(smin(palm, f, 0.075), chainDist(all[4], x, y, z), 0.085);
  };
  const skin = C("#f0c19c"), rosy = C("#df9b80"), light = C("#f8d4b2");
  const joints = all.flatMap((c) => [c.pts[1], c.pts[2], c.pts[3]]);
  const body = meshSdf(sdf, [-0.75, -0.9, -0.8], [1.45, 0.65, 1.45], 0.019, (x, y, z, out) => {
    let near = 1e9;
    for (const j of joints) near = Math.min(near, Math.hypot(x - j[0], y - j[1], z - j[2]));
    out.copy(skin).lerp(rosy, Math.max(0, 1 - near / 0.17) * 0.55);
    out.lerp(light, Math.max(0, Math.min(1, (y + 0.1) * 1.4)) * 0.35);
    return out;
  });
  return { body, digits: all };
};
let GEO: { open: ReturnType<typeof build>; shut: ReturnType<typeof build> } | null = null;
const geometry = () => (GEO ??= { open: build(true), shut: build(false) });

export const buildPovHand = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), geo = geometry();
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, emissive: "#5a2e1c", emissiveIntensity: 0.3 });
  const nail = new THREE.MeshStandardMaterial({ color: "#f3b9ae", roughness: 0.22, emissive: "#5a2a28", emissiveIntensity: 0.3 });
  const hands = [geo.open, geo.shut].map((h) => {
    const g = new THREE.Group();
    const m = new THREE.Mesh(h.body, skin); m.castShadow = m.receiveShadow = true; g.add(m);
    h.digits.forEach((c, i) => { // a nail on the outer side of every tip
      const a = new THREE.Vector3(...c.pts[2]), b = new THREE.Vector3(...c.pts[3]), along = b.clone().sub(a).normalize();
      const out = i === 4 ? new THREE.Vector3(0, 0.55, 0.85) : new THREE.Vector3(b.x, 0, b.z).normalize();
      out.addScaledVector(along, -out.dot(along)).normalize();
      const n = new THREE.Mesh(new THREE.SphereGeometry(c.r[3] * 0.72, 16, 10), nail);
      n.position.copy(b).lerp(a, 0.22).addScaledVector(out, c.r[3] * 0.82);
      n.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3().crossVectors(along, out).normalize(), along, out));
      n.scale.set(0.9, 1.25, 0.34);
      g.add(n);
    });
    root.add(g);
    return g;
  });

  // cuff and sleeve along the forearm
  const from = new THREE.Vector3(...WRIST.pts[2]), dir = from.clone().sub(new THREE.Vector3(...WRIST.pts[1])).normalize();
  const arm = new THREE.Group(); arm.position.copy(from); arm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); root.add(arm);
  const cloth = (color: string, rough = 0.85) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: 0.1, side: THREE.DoubleSide });
  const lathe = (profile: [number, number][], m: THREE.Material) => {
    const o = new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), 48), m); o.castShadow = o.receiveShadow = true; arm.add(o); return o;
  };
  const cuff = cloth("#1a1a1f"), stripe = cloth("#f4f2ee"), sleeve = cloth(p.sleeve ?? "#c4232b", 0.72);
  lathe([[0.24, -0.12], [0.31, -0.07], [0.33, 0.16], [0.35, 0.3]], cuff);
  lathe([[0.339, 0.07], [0.343, 0.13]], stripe);
  for (const y of [-0.02, 0.2]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.014, 6, 48), cuff); ring.rotation.x = Math.PI / 2; ring.position.y = y; arm.add(ring); }
  const profile: [number, number][] = [[0.34, 0.27]];
  for (let i = 0; i <= 60; i++) { const u = i / 60, y = 0.3 + u * 3.8; profile.push([0.39 + u * 0.14 + 0.028 * Math.sin(u * 27) * (1 - u * 0.5) + (i < 4 ? 0.01 * i : 0.04), y]); }
  lathe(profile, sleeve);

  const update = (f: number) => {
    root.scale.setScalar(p.scale ?? 1);
    place(root, (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as { f: number; pos: P3; rot?: P3; ease?: string }[], f);
    const shut = f >= (p.closeAt ?? -Infinity) && f < (p.openAt ?? Infinity);
    hands[0].visible = !shut; hands[1].visible = shut;
  };
  update(0);
  return { object: root, update };
};
