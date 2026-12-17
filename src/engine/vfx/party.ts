// Props of funny-dog-candles. `birthdayCake`: a cake on a board with candles that are lit, blown out, lit again one by
// one, or burnt. `fartPuff`: a cartoon gas cloud shot from a point.
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P3 = [number, number, number];
const std = (color: string, rough = 0.6, glow = 0.08) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
};
/** a candle's flame: a teardrop with a pale core, plus a soft glow */
export const makeFlame = (size: number) => {
  const g = new THREE.Group();
  const drop = (r: number, h: number) => new THREE.LatheGeometry(Array.from({ length: 14 }, (_, i) => { const t = i / 13; return new THREE.Vector2(Math.max(0.001, r * Math.sin(Math.PI * Math.pow(t, 0.62)) * (1 - t * 0.35)), t * h); }), 16);
  const outer = new THREE.Mesh(drop(0.34 * size, 1.15 * size), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ff8a1e").multiplyScalar(1.05), transparent: true, opacity: 0.92, depthWrite: false }));
  const core = new THREE.Mesh(drop(0.19 * size, 0.7 * size), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff3c0").multiplyScalar(1.25) }));
  core.position.y = 0.06 * size;
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color: "#ffa640", transparent: true, depthWrite: false, opacity: 0.14, blending: THREE.AdditiveBlending }));
  glow.position.y = 0.5 * size; glow.scale.setScalar(1.6 * size);
  g.add(core, outer, glow);
  return g;
};

const frosting = (roast: boolean) => {
  const { canvas, ctx: g } = makeCanvas(512, 256), r = rng(61);
  g.fillStyle = roast ? "#2c1c14" : "#ffeccb"; g.fillRect(0, 0, 512, 256);
  if (roast) { for (let i = 0; i < 380; i++) { g.fillStyle = r() < 0.5 ? "rgba(8,5,4,0.8)" : "rgba(120,70,30,0.45)"; g.beginPath(); g.arc(r() * 512, r() * 256, 2 + r() * 11, 0, 7); g.fill(); } return toTexture(canvas); }
  g.fillStyle = "#e9b56c"; g.fillRect(0, 108, 512, 26); g.fillRect(0, 196, 512, 26);        // sponge layers
  g.fillStyle = "#fff6e6"; g.fillRect(0, 134, 512, 18);
  for (let i = 0; i < 700; i++) { g.fillStyle = "rgba(255,255,255,0.5)"; g.fillRect(r() * 512, r() * 256, 2, 2); }
  return toTexture(canvas);
};

export const buildBirthdayCake = (p: Record<string, any>): Vfx => {
  const roast = !!p.roast, root = new THREE.Group(), at = (p.pos as P3) ?? [0, 0, 0];
  root.position.fromArray(at); root.scale.setScalar((p.scale as number) ?? 1);
  add(root, new THREE.BoxGeometry(1.6, 0.08, 1.6), std(roast ? "#8a8078" : "#f6f4f0", 0.4), 0, 0.04, 0).rotation.y = 0.12;
  const side = new THREE.MeshStandardMaterial({ map: frosting(roast), roughness: 0.55, emissive: "#ffffff", emissiveIntensity: 0.02 });
  side.emissiveMap = side.map;
  const icing = std(roast ? "#241610" : "#f4e2c4", 0.45, 0.02);
  add(root, new THREE.CylinderGeometry(0.56, 0.58, 0.66, 40), [side, icing, icing] as any, 0, 0.41, 0);
  add(root, new THREE.TorusGeometry(0.535, 0.055, 10, 48), icing, 0, 0.74, 0).rotation.x = Math.PI / 2;
  const r = rng(12);
  for (let i = 0; i < 18; i++) {                                           // drips and cream dollops
    const a = (i / 18) * Math.PI * 2, x = Math.cos(a) * 0.565, z = Math.sin(a) * 0.565, len = 0.06 + r() * 0.16;
    add(root, new THREE.CapsuleGeometry(0.04, len, 4, 8), icing, x, 0.73 - len / 2, z);
    add(root, new THREE.SphereGeometry(0.07, 12, 8), std(roast ? "#1c120c" : "#ffd98a", 0.5), Math.cos(a + 0.17) * 0.55, 0.12, Math.sin(a + 0.17) * 0.55);
  }
  for (const [x, z] of [[0.24, 0.3], [-0.32, 0.2], [0.02, 0.38], [0.36, -0.12]] as const) {
    add(root, new THREE.ConeGeometry(0.09, 0.17, 12), std(roast ? "#3a1410" : "#e0262c", 0.35), x, 0.82, z).rotation.x = Math.PI;
    add(root, new THREE.ConeGeometry(0.06, 0.04, 6), std(roast ? "#1a1c10" : "#3f8a3a"), x, 0.915, z);
  }
  // candles: striped wax, a wick, a flame and a smoke wisp each
  const stripes = (col: string) => {
    const { canvas, ctx: g } = makeCanvas(64, 256);
    g.fillStyle = "#fff4ec"; g.fillRect(0, 0, 64, 256); g.fillStyle = col;
    for (let y = -64; y < 256; y += 46) { g.beginPath(); g.moveTo(0, y); g.lineTo(64, y + 40); g.lineTo(64, y + 62); g.lineTo(0, y + 22); g.fill(); }
    return toTexture(canvas);
  };
  const spots: [number, number, string][] = [[-0.32, -0.08, "#f2648c"], [-0.17, 0.14, "#ffd23c"], [-0.08, -0.24, "#f2648c"], [0.04, 0.06, "#e8443c"], [0.16, -0.2, "#ffd23c"], [0.24, 0.1, "#f2648c"], [0.36, -0.04, "#ffd23c"]];
  const smokeMat = () => new THREE.SpriteMaterial({ map: softDiscTexture(64, 0.1), color: "#e8e4e0", transparent: true, depthWrite: false, opacity: 0 });
  const candles = spots.map(([x, z, col], i) => {
    const h = (i === 3 ? 0.86 : 0.6 + hash01(i + 3) * 0.14) * (roast ? 0.55 : 1);
    const g = new THREE.Group(); g.position.set(x, 0.74, z); root.add(g);
    if (roast) { g.rotation.z = (hash01(i + 9) - 0.5) * 1.5; g.rotation.x = (hash01(i + 21) - 0.5) * 1.1; }
    const wax = new THREE.MeshStandardMaterial({ map: stripes(roast ? "#4a3430" : col), roughness: 0.45, color: roast ? "#6a5a54" : "#ffffff" });
    add(g, new THREE.CylinderGeometry(0.036, 0.04, h, 12), wax, 0, h / 2, 0);
    add(g, new THREE.CylinderGeometry(0.008, 0.008, 0.09, 6), std("#20140c", 0.8, 0), 0, h + 0.04, 0);
    const flame = makeFlame(0.2); flame.position.y = h + 0.07; g.add(flame);
    const smoke = Array.from({ length: 6 }, () => { const s = new THREE.Sprite(smokeMat()); g.add(s); return s; });
    return { flame, smoke, h };
  });
  const light = new THREE.PointLight("#ffab55", 0, 9, 1.6); light.position.set(0, 2.1, 0.7); root.add(light);
  const outAt = (p.outAt as number) ?? Infinity, relight = (p.relight as number[]) ?? [], again = (p.outAgainAt as number) ?? Infinity;
  const update = (f: number) => {
    let n = 0;
    candles.forEach((c, i) => {
      const back = relight.length ? relight[i % relight.length] : Infinity;
      const lit = !roast && (f < outAt || (f >= back && f < again));
      c.flame.visible = lit; if (lit) n++;
      const k = 1 + 0.12 * Math.sin(f * 1.3 + i * 2.1) + 0.07 * Math.sin(f * 2.9 + i);
      c.flame.scale.set(1, k, 1);
      c.flame.rotation.z = (p.lean as number ?? 0) * 0.0175 + Math.sin(f * 0.7 + i) * 0.06;
      // smoke after going out (or all the time when burnt)
      const since = roast ? f + 200 : f >= again ? f - again : f >= outAt && f < back ? f - outAt : -1;
      c.smoke.forEach((s, k2) => {
        const age = since < 0 ? -1 : (since + k2 * 7) % 42;
        const live = age >= 0 && since >= k2 * 2 && (roast || since < 110);
        s.visible = live; if (!live) return;
        const u = age / 42;
        s.position.set(Math.sin(u * 7 + i + k2) * 0.09 * u, c.h + 0.14 + u * 1.15, 0);
        s.scale.setScalar(0.09 + u * 0.4);
        s.material.opacity = 0.65 * (1 - u);
      });
    });
    light.intensity = (n / candles.length) * (2.6 + Math.sin(f * 1.7) * 0.25);
  };
  update(0);
  return { object: root, update };
};

export const buildFartPuff = (p: Record<string, any>, seed: number): Vfx => {
  const n = (p.count as number) ?? 34, t0 = (p.t0 as number) ?? 0, at = p.pos as P3, dir = new THREE.Vector3(...((p.dir as P3) ?? [-1, 0.2, 1])).normalize(), r = rng(seed + 3);
  const g = new THREE.Group();
  const puffs = Array.from({ length: n }, (_, i) => {
    const col = ["#b9c46a", "#d3d490", "#a7b45a"][Math.floor(r() * 3)];
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.35, roughness: 1, transparent: true, depthWrite: false }));
    g.add(m);
    return { m, born: (i / n) * ((p.dur as number) ?? 9), v: 0.12 + r() * 0.2, side: new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5), size: 0.12 + r() * 0.19 };
  });
  const update = (f: number) => {
    for (const q of puffs) {
      const t = f - t0 - q.born;
      q.m.visible = t >= 0 && t < 26;
      if (!q.m.visible) continue;
      const d = q.v * 9 * (1 - Math.exp(-t / 7));
      q.m.position.fromArray(at).addScaledVector(dir, d).addScaledVector(q.side, d * 0.55);
      q.m.position.y += t * 0.012;
      q.m.scale.setScalar(q.size * (0.5 + t * 0.1));
      (q.m.material as THREE.MeshStandardMaterial).opacity = 0.92 * Math.max(0, 1 - t / 26);
    }
  };
  update(0);
  return { object: g, update };
};
