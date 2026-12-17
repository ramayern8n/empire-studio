// Blast effects of funny-dog-candles. `gasFlash`: the flame catching the gas, a flash that swallows the frame.
// `houseBlast`: the same seen from outside: the roof jumps, the windows burst, a cartoon fireball turns to smoke.
import * as THREE from "three";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import { HOUSE } from "../sets/houseNight";
import type { Vfx } from "./index";

type P3 = [number, number, number];
const disc = () => softDiscTexture(128, 0.1);
const glowSprite = (color: string) => new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color, transparent: true, depthWrite: false, opacity: 0, blending: THREE.AdditiveBlending, fog: false }));
const clamp = (v: number) => Math.min(1, Math.max(0, v));

export const buildGasFlash = (p: Record<string, any>): Vfx => {
  const t0 = (p.t0 as number) ?? 0, at = p.pos as P3, g = new THREE.Group();
  g.position.fromArray(at);
  const cols = ["#ffffff", "#fff0a0", "#ff9a30"], sprites = cols.map((c) => { const s = glowSprite(c); g.add(s); return s; });
  const light = new THREE.PointLight("#ffd070", 0, 30, 1.3); g.add(light);
  const update = (f: number) => {
    const t = f - t0;
    g.visible = t >= 0;
    if (t < 0) { light.intensity = 0; return; }
    sprites.forEach((s, i) => {
      s.scale.setScalar((0.6 + t * (1.7 + i * 1.1)) * (1 + i * 0.35));
      s.material.opacity = clamp(1 - i * 0.12);
      s.position.z = 1.2 - i * 0.2;
    });
    light.intensity = 60 + t * 30;
  };
  update(0);
  return { object: g, update };
};

export const buildHouseBlast = (p: Record<string, any>, seed: number): Vfx => {
  const t0 = (p.t0 as number) ?? 8, r = rng(seed + 11), root = new THREE.Group(), Z = HOUSE.z;
  const std = (color: string, glow = 0.1, rough = 0.7) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; parent.add(o); return o; };
  // roof: a gable with a chimney, resting on the wall
  const roof = new THREE.Group(); root.add(roof);
  const gable = new THREE.Shape([new THREE.Vector2(-HOUSE.w / 2 - 0.7, 0), new THREE.Vector2(HOUSE.w / 2 + 0.7, 0), new THREE.Vector2(0, 4.6)]);
  add(roof, new THREE.ExtrudeGeometry(gable, { depth: 3.8, bevelEnabled: false }), std("#8a3f34", 0.14), 0, 0, -3.4);
  for (const s of [-1, 1]) add(roof, new THREE.BoxGeometry(9.9, 0.42, 4.2), std("#5c2620", 0.14), s * 4.3, 2.35, -1.5).rotation.z = -s * Math.atan(4.6 / (HOUSE.w / 2 + 0.7));
  add(roof, new THREE.BoxGeometry(1.3, 2.6, 1.3), std("#a8584a"), 4.4, 3.2, -1.6);
  // windows: warm glass with curtain shapes, then black holes with licking light
  const panes = HOUSE.windows.map(([x, y]) => {
    add(root, new THREE.BoxGeometry(HOUSE.winW + 0.5, HOUSE.winH + 0.5, 0.2), std("#f4ead8"), x, y, Z + 0.04);
    const glass = add(root, new THREE.BoxGeometry(HOUSE.winW, HOUSE.winH, 0.1), new THREE.MeshBasicMaterial({ color: "#ffc766" }), x, y, Z + 0.17);
    const bits: THREE.Object3D[] = [];
    for (const s of [-1, 1]) bits.push(add(root, new THREE.BoxGeometry(0.9, HOUSE.winH, 0.08), std("#c4584a", 0.35), x + s * (HOUSE.winW / 2 - 0.45), y, Z + 0.24));
    bits.push(add(root, new THREE.BoxGeometry(0.16, HOUSE.winH, 0.08), std("#f4ead8"), x, y, Z + 0.3), add(root, new THREE.BoxGeometry(HOUSE.winW, 0.16, 0.08), std("#f4ead8"), x, y, Z + 0.3));
    const glow = glowSprite("#ffb040"); glow.position.set(x, y, Z + 1); root.add(glow);
    return { x, y, glass, bits, glow };
  });
  // glass, wood and party leftovers thrown out of the windows
  const N = 90, cols = ["#cfe6ff", "#f4ead8", "#c4584a", "#e8564a", "#f2b632", "#3fa6a0", "#f08cb0"];
  const debris = Array.from({ length: N }, (_, i) => {
    const w = panes[i % 2], m = add(root, new THREE.BoxGeometry(0.12 + r() * 0.3, 0.1 + r() * 0.34, 0.05), std(cols[Math.floor(r() * cols.length)], 0.4));
    return { m, o: new THREE.Vector3(w.x + (r() - 0.5) * 3, w.y + (r() - 0.5) * 3, Z + 0.4), v: new THREE.Vector3((r() - 0.5) * 0.7 + Math.sign(w.x) * 0.12, r() * 0.6 - 0.08, 0.15 + r() * 0.6), spin: (r() - 0.5) * 0.8 };
  });
  // fireball puffs that cool from yellow to dark smoke
  const puffGeo = new THREE.IcosahedronGeometry(1, 2);
  const puffs = Array.from({ length: 56 }, (_, i) => {
    const w = panes[i % 2], top = i >= 40;
    const m = new THREE.Mesh(puffGeo, new THREE.MeshStandardMaterial({ color: "#000000", emissive: "#ffdd60", roughness: 1, transparent: true }));
    root.add(m);
    return {
      m, born: top ? 3 + r() * 16 : r() * 5,
      o: top ? new THREE.Vector3((r() - 0.5) * 9, HOUSE.h + 0.4, -2.2) : new THREE.Vector3(w.x + (r() - 0.5) * 2.4, w.y + (r() - 0.5) * 2, Z + 0.5),
      v: top ? new THREE.Vector3((r() - 0.5) * 0.12, 0.2 + r() * 0.2, 0.02) : new THREE.Vector3((r() - 0.5) * 0.22 + Math.sign(w.x) * 0.05, 0.03 + r() * 0.12, 0.08 + r() * 0.2),
      size: (top ? 0.9 : 0.65) + r() * 0.9,
    };
  });
  const big = glowSprite("#fff2c0"); big.position.set(0, 4.5, Z + 3); root.add(big);
  const light = new THREE.PointLight("#ffa040", 0, 60, 1.2); light.position.set(0, 4, Z + 5); root.add(light);
  const HOT = new THREE.Color("#ffe870"), RED = new THREE.Color("#ff6a1c"), SMOKE = new THREE.Color("#2a242c"), col = new THREE.Color();

  const update = (f: number) => {
    const t = f - t0;
    // the roof jumps, hangs, and drops back slightly crooked
    const hop = t < 0 ? 0 : t < 26 ? Math.sin((t / 26) * Math.PI) * 3.1 : Math.max(0, Math.sin(((t - 26) / 8) * Math.PI)) * (t < 34 ? 0.5 : 0);
    roof.position.set(0, HOUSE.h + 0.15 + hop, 0);
    roof.rotation.z = t < 0 ? 0 : clamp(t / 10) * 0.075;
    for (const w of panes) {
      const gm = w.glass.material as THREE.MeshBasicMaterial;
      if (t < 0) { gm.color.set("#ffc766"); w.glow.scale.setScalar(6); w.glow.material.opacity = 0.18; }
      else {
        const hot = t < 5;
        gm.color.set(hot ? "#ffffff" : (Math.floor(t / 2) % 2 ? "#2a0e06" : "#4a1606"));
        w.glow.scale.setScalar(hot ? 6 + t * 2.6 : 7); w.glow.material.opacity = hot ? 0.95 : 0.22 + 0.08 * Math.sin(t);
      }
      for (const b of w.bits) b.visible = t < 0;
    }
    for (const d of debris) {
      d.m.visible = t >= 0;
      if (t < 0) continue;
      const u = Math.min(t, 40);
      d.m.position.set(d.o.x + d.v.x * u, Math.max(0.1, d.o.y + d.v.y * u - 0.016 * u * u), d.o.z + d.v.z * u);
      d.m.rotation.set(u * d.spin, u * d.spin * 0.7, u * d.spin * 1.3);
    }
    for (const q of puffs) {
      const a = t - q.born;
      q.m.visible = a >= 0;
      if (a < 0) continue;
      const d = 9 * (1 - Math.exp(-a / 9)) + a * 0.12;
      q.m.position.copy(q.o).addScaledVector(q.v, d * 1.6);
      q.m.scale.setScalar(q.size * clamp(0.35 + a / 9) * (1 + a * 0.012));
      const mat = q.m.material as THREE.MeshStandardMaterial;
      if (a < 6) col.copy(HOT).lerp(RED, a / 6); else col.copy(RED).lerp(SMOKE, clamp((a - 6) / 10));
      mat.emissive.copy(col); mat.opacity = clamp(1.25 - a / 46);
    }
    big.scale.setScalar(t < 0 ? 0.01 : 8 + t * 3.5); big.material.opacity = t < 0 ? 0 : clamp(0.9 - t / 9);
    light.intensity = t < 0 ? 0 : 400 * Math.exp(-t / 8) + 30;
  };
  update(0);
  return { object: root, update };
};
