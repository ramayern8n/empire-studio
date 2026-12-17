// A back yard at night lit by a phone torch: a white picket fence along x (plank tops at y = TOP, one plank centred
// at x = 0 and one every PITCH), two rails behind it, a square post with a stepped cap, pine straw on the ground, a
// thin green plant, and behind it all a black garden with dim shapes and stars. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx/index";

export const FENCE_TOP = 4.2, FENCE_PITCH = 2.3;
export type FenceNightParams = { post: boolean; plant: boolean };
export const FENCE_NIGHT_DEFAULTS: FenceNightParams = { post: true, plant: true };

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);

const paintedWood = (seed: number) => paint(256, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = "#e9e6dc"; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 70; i++) { g.strokeStyle = r() < 0.5 ? "rgba(150,142,120,0.16)" : "rgba(255,255,255,0.35)"; g.lineWidth = 1 + r() * 3; const x = r() * 256; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + r() * 18 - 9, 170, x + r() * 18 - 9, 340, x + r() * 10 - 5, 512); g.stroke(); }
  for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(110,100,80,${0.05 + r() * 0.18})`; g.fillRect(r() * 256, r() * 512, 1 + r() * 2, 1 + r() * 3); }
  const dirt = g.createLinearGradient(0, 512, 0, 380); dirt.addColorStop(0, "rgba(120,92,60,0.45)"); dirt.addColorStop(1, "rgba(120,92,60,0)");
  g.fillStyle = dirt; g.fillRect(0, 380, 256, 132);
});

const strawTexture = () => paint(1024, 1024, (g) => {
  const r = rng(61);
  g.fillStyle = "#53351f"; g.fillRect(0, 0, 1024, 1024);
  g.lineCap = "round";
  for (let i = 0; i < 9000; i++) {
    const x = r() * 1024, y = r() * 1024, a = r() * Math.PI, l = 18 + r() * 40;
    g.strokeStyle = ["#8a5a30", "#a5723c", "#6e4322", "#c0915a", "#3c2416"][Math.floor(r() * 5)]; g.lineWidth = 1 + r() * 2.2;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
});

export const buildFenceNight = (scene: THREE.Scene, p: FenceNightParams): Vfx[] => {
  const r = rng(404);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o;
  };
  const woods = [paintedWood(3), paintedWood(9), paintedWood(21)].map((map) => std({ map, roughness: 0.72 }));

  // planks: the one at x = 0 and its neighbours are exactly at TOP (the toad stands on them)
  for (let i = -16; i <= 16; i++) {
    if (p.post && i === 2) continue;
    const h = FENCE_TOP - 0.1 + (Math.abs(i) <= 1 ? 0 : (r() - 0.5) * 0.16);
    const plank = add(new RoundedBoxGeometry(1.62, h, 0.46, 2, 0.05), woods[(i + 48) % 3], i * FENCE_PITCH, 0.1 + h / 2, 0);
    if (Math.abs(i) > 1) plank.rotation.z = (r() - 0.5) * 0.02;
    add(new THREE.SphereGeometry(0.05, 8, 6), std({ color: "#8d897e", metalness: 0.5, roughness: 0.4 }), i * FENCE_PITCH, 3.0, 0.24, false);
    add(new THREE.SphereGeometry(0.05, 8, 6), std({ color: "#8d897e", metalness: 0.5, roughness: 0.4 }), i * FENCE_PITCH, 1.0, 0.24, false);
  }
  for (const y of [1.0, 3.0]) add(new RoundedBoxGeometry(80, 0.42, 0.24, 2, 0.04), woods[1], 0, y, -0.34);

  // the post with its stepped cap
  if (p.post) {
    const x = 4.6, m = woods[2];
    add(new RoundedBoxGeometry(1.5, 6.0, 1.5, 2, 0.07), m, x, 3.0, -0.15);
    add(new RoundedBoxGeometry(1.72, 0.26, 1.72, 2, 0.05), m, x, 0.5, -0.15);
    add(new THREE.BoxGeometry(1.66, 0.16, 1.66), m, x, 5.96, -0.15);
    add(new THREE.BoxGeometry(1.86, 0.18, 1.86), m, x, 6.13, -0.15);
    add(new THREE.BoxGeometry(2.08, 0.2, 2.08), m, x, 6.32, -0.15);
    add(new RoundedBoxGeometry(2.3, 0.34, 2.3, 2, 0.06), m, x, 6.6, -0.15);
    add(new THREE.ConeGeometry(1.36, 0.5, 4), m, x, 7.02, -0.15).rotation.y = Math.PI / 4;
  }

  // ground: straw texture and a few thousand loose needles
  const straw = strawTexture(); straw.wrapS = straw.wrapT = THREE.RepeatWrapping; straw.repeat.set(9, 9);
  add(new THREE.PlaneGeometry(160, 160), std({ map: straw, roughness: 1 }), 0, 0, 0, false).rotation.x = -Math.PI / 2;
  const N = 3200, needles = new THREE.InstancedMesh(new THREE.BoxGeometry(0.028, 0.02, 0.8), std({ color: "#ffffff", roughness: 0.95 }), N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  for (let i = 0; i < N; i++) {
    E.set((r() - 0.5) * 0.3, r() * Math.PI * 2, 0); Q.setFromEuler(E);
    needles.setMatrixAt(i, M.compose(new THREE.Vector3((r() - 0.5) * 24, 0.03 + r() * 0.1, (r() - 0.45) * 18), Q, new THREE.Vector3(1, 1, 0.6 + r() * 0.8)));
    needles.setColorAt(i, new THREE.Color(["#8a5a2e", "#a87a48", "#63401f", "#b98f58"][Math.floor(r() * 4)]));
  }
  needles.receiveShadow = true; scene.add(needles);

  // the green plant: thin stems with long leaves
  if (p.plant) {
    const leaf = std({ color: "#4f8a34", roughness: 0.6, side: THREE.DoubleSide });
    const blade = new THREE.SphereGeometry(0.5, 10, 8);
    for (const [cx, cz, n, h] of [[-3.3, 1.3, 7, 2.5], [-2.7, 0.9, 4, 1.5], [6.6, 1.4, 5, 1.7]] as const) {
      for (let s = 0; s < n; s++) {
        const bx = cx + (r() - 0.5) * 1.1, bz = cz + (r() - 0.5) * 0.8, sh = h * (0.6 + r() * 0.5);
        add(new THREE.CylinderGeometry(0.03, 0.05, sh, 6), leaf, bx, sh / 2, bz, false);
        for (let k = 0; k < 6; k++) {
          const a = r() * Math.PI * 2, y = sh * (0.4 + 0.6 * (k / 6)), l = 0.55 + r() * 0.45;
          const b = add(blade, leaf, bx + Math.cos(a) * l * 0.45, y + 0.1, bz + Math.sin(a) * l * 0.45);
          b.scale.set(l, 0.04, 0.17); b.rotation.set(0, -a, 0.35 - r() * 0.3);
        }
      }
    }
  }

  // ---- behind the fence: a moonlit neighbourhood
  const disc = softDiscTexture(128, 0.05);
  const halo = (color: string, size: number, opacity: number, x: number, y: number, z: number, fog = false) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, fog }));
    sp.position.set(x, y, z); sp.scale.setScalar(size); scene.add(sp); return sp;
  };
  const basic = (color: string, fog = true) => new THREE.MeshBasicMaterial({ color, fog });
  // moonlight from behind: a blue rim on everything
  const rim = new THREE.DirectionalLight("#8fb0ff", 1.7); rim.position.set(-9, 11, -10); scene.add(rim);

  // the moon
  const moonT = paint(512, 256, (g) => {
    g.fillStyle = "#fff6d8"; g.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(190,176,140,${0.2 + r() * 0.35})`; g.beginPath(); g.ellipse(r() * 512, r() * 256, 4 + r() * r() * 34, 3 + r() * r() * 24, r() * 3, 0, Math.PI * 2); g.fill(); }
  });
  const MX = -26, MY = 40, MZ = -260;
  add(new THREE.SphereGeometry(11, 40, 28), new THREE.MeshBasicMaterial({ map: moonT, fog: false }), MX, MY, MZ, false);
  halo("#b9ccff", 56, 0.55, MX, MY, MZ + 1); halo("#6f8cff", 130, 0.3, MX, MY, MZ + 2);

  // blue hills far away
  for (const [x, z, w, h, col] of [[-60, -170, 70, 16, "#1b2650"], [30, -190, 90, 22, "#202c5a"], [95, -150, 60, 14, "#182246"], [-10, -120, 55, 8, "#131b38"]] as const)
    add(new THREE.SphereGeometry(1, 40, 20), basic(col), x, -2, z, false).scale.set(w, h, 8);

  // trees: round leafy ones and pines
  const leafGeo = new THREE.IcosahedronGeometry(0.5, 0), trunk = std({ color: "#3a2618", roughness: 1 });
  const crowns = new THREE.InstancedMesh(leafGeo, std({ color: "#ffffff", roughness: 0.9, flatShading: true, emissive: "#0a1a16" }), 5200);
  let leafN = 0;
  const clump = (cx: number, cy: number, cz: number, w: number, h: number, n: number, cols: string[], size = 1) => {
    for (let j = 0; j < n && leafN < 5200; j++, leafN++) {
      const a = r() * Math.PI * 2, e = Math.asin(r() * 2 - 1), d = 0.72 + r() * 0.32;
      E.set(r() * 3, r() * 3, r() * 3); Q.setFromEuler(E);
      crowns.setMatrixAt(leafN, M.compose(new THREE.Vector3(cx + Math.cos(a) * Math.cos(e) * w * d, cy + Math.sin(e) * h * d, cz + Math.sin(a) * Math.cos(e) * w * d), Q, new THREE.Vector3(size, size * 0.75, size)));
      crowns.setColorAt(leafN, new THREE.Color(cols[Math.floor(r() * cols.length)]));
    }
  };
  const GREEN = ["#1f4a36", "#2a5c40", "#183b30", "#356848"];
  for (const [x, z, h, w] of [[-15, -30, 9, 4.2], [6.5, -34, 10, 4.6], [21, -28, 8, 4], [-30, -42, 11, 5], [33, -46, 12, 5.5]] as const) {
    add(new THREE.CylinderGeometry(0.35, 0.6, h * 0.75, 10), trunk, x, h * 0.37, z, false);
    clump(x, h, z, w, w * 0.8, 300, GREEN, 1.7);
    for (let k = 0; k < 3; k++) clump(x + (r() - 0.5) * w * 1.5, h - 1 + r() * 3, z + r() * 2, w * 0.55, w * 0.5, 100, GREEN, 1.4);
  }
  const pine = [std({ color: "#173b34", roughness: 1, flatShading: true, emissive: "#071512" }), std({ color: "#1f4a3c", roughness: 1, flatShading: true, emissive: "#081813" })];
  for (const [x, z, h] of [[-9, -40, 11], [-5.5, -46, 13], [13, -40, 12], [16.5, -52, 15], [-22, -55, 16], [0.5, -70, 14], [-40, -60, 15], [26, -62, 13]] as const) {
    add(new THREE.CylinderGeometry(0.3, 0.4, 2, 8), trunk, x, 1, z, false);
    for (let k = 0; k < 5; k++) add(new THREE.ConeGeometry(h * 0.24 * (1 - k * 0.14), h * 0.3, 9), pine[k % 2], x, 2.4 + k * h * 0.16, z, false).rotation.y = k;
  }
  // a hedge with flowers right behind the fence
  for (let x = -20; x <= 20; x += 1.15) clump(x + (r() - 0.5) * 0.5, 0.8 + r() * 0.35, -3.4 - r() * 1.6, 1.0, 0.9 + r() * 0.3, 55, ["#24563a", "#2f6b42", "#1d4832", "#3d7a48"], 0.62);
  const FN = 520, flowers = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.11, 0), std({ color: "#ffffff", roughness: 0.6, emissive: "#2a1420" }), FN);
  for (let i = 0; i < FN; i++) {
    const cx = -18 + r() * 36, cy = 0.6 + r() * 1.3, cz = -2.4 - r() * 1.4;
    flowers.setMatrixAt(i, M.compose(new THREE.Vector3(cx, cy, cz), Q.identity(), new THREE.Vector3(1, 0.7, 1)));
    flowers.setColorAt(i, new THREE.Color(["#ff7aa8", "#ffd24a", "#f4f0ff", "#b48cff", "#ff9a52"][Math.floor(r() * 5)]));
  }
  scene.add(crowns, flowers);

  // houses with warm windows
  const win = basic("#ffd27a"), frame = std({ color: "#e9e2d0", roughness: 0.8 });
  const house = (x: number, z: number, w: number, h: number, wallCol: string, roofCol: string, turn: number) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = turn; scene.add(g);
    const part = (geo: THREE.BufferGeometry, m: THREE.Material, px: number, py: number, pz: number) => { const o = new THREE.Mesh(geo, m); o.position.set(px, py, pz); g.add(o); return o; };
    const D = 6;
    part(new THREE.BoxGeometry(w, h, D), std({ color: wallCol, roughness: 0.95, emissive: wallCol, emissiveIntensity: 0.18 }), 0, h / 2, 0);
    const tri = new THREE.Shape(); tri.moveTo(-w / 2 - 0.6, 0); tri.lineTo(w / 2 + 0.6, 0); tri.lineTo(0, w * 0.36); tri.closePath();
    part(new THREE.ExtrudeGeometry(tri, { depth: D + 0.8, bevelEnabled: false }), std({ color: roofCol, roughness: 0.9, emissive: roofCol, emissiveIntensity: 0.14 }), 0, h, -D / 2 - 0.4);
    part(new THREE.BoxGeometry(0.9, 2.2, 0.9), std({ color: "#5a3a34", roughness: 1 }), w * 0.28, h + w * 0.28, 0);
    for (const [wx, wy] of [[-w * 0.28, h * 0.68], [w * 0.28, h * 0.68], [-w * 0.28, h * 0.28]] as const) {
      part(new THREE.BoxGeometry(2.0, 2.0, 0.1), frame, wx, wy, D / 2 + 0.02);
      part(new THREE.BoxGeometry(1.65, 1.65, 0.1), win, wx, wy, D / 2 + 0.06);
      part(new THREE.BoxGeometry(0.11, 1.65, 0.1), frame, wx, wy, D / 2 + 0.1);
      part(new THREE.BoxGeometry(1.65, 0.11, 0.1), frame, wx, wy, D / 2 + 0.1);
      const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc, color: "#ffb45a", blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.45 }));
      gl.position.set(wx, wy, D / 2 + 0.5); gl.scale.setScalar(4.6); g.add(gl);
    }
    part(new THREE.BoxGeometry(1.7, 3.1, 0.15), std({ color: "#8a3f38", roughness: 0.8 }), w * 0.24, 1.55, D / 2 + 0.05);
  };
  house(-6.4, -24, 8, 6.2, "#41507e", "#6a3446", 0.22);
  house(12.5, -30, 9, 7, "#5a4a74", "#33405e", -0.3);
  house(-24, -36, 9, 6, "#355a6e", "#59323e", 0.4);

  // a garden lamp with a warm pool of light
  const iron = std({ color: "#1d2030", metalness: 0.5, roughness: 0.5 });
  add(new THREE.CylinderGeometry(0.09, 0.13, 6.4, 10), iron, 6.9, 3.2, -6, false);
  add(new THREE.SphereGeometry(0.34, 20, 14), basic("#fff0c0"), 6.9, 6.6, -6, false);
  add(new THREE.ConeGeometry(0.55, 0.35, 12), iron, 6.9, 7.02, -6, false);
  halo("#ffc870", 2.2, 0.55, 6.9, 6.6, -5.7, true);
  const lamp = new THREE.PointLight("#ffbe6a", 60, 18, 2); lamp.position.set(6.9, 6.4, -5); scene.add(lamp);

  // little things near the lens side of the fence: mushrooms and stones
  const cap = std({ color: "#d9483c", roughness: 0.5, emissive: "#3a0a06" }), stem = std({ color: "#eee2c8", roughness: 0.8 }), dot = basic("#fff4e0");
  for (const [x, z, k] of [[2.7, 0.9, 1], [3.25, 1.2, 0.65], [-5.2, 0.8, 0.9], [8.2, 0.9, 0.8]] as const) {
    add(new THREE.CylinderGeometry(0.1 * k, 0.15 * k, 0.55 * k, 10), stem, x, 0.27 * k, z);
    add(new THREE.SphereGeometry(0.36 * k, 18, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), cap, x, 0.5 * k, z).scale.y = 0.75;
    for (let i = 0; i < 7; i++) { const a = i * 2.4, e = 0.25 + (i % 3) * 0.28; add(new THREE.SphereGeometry(0.045 * k, 8, 6), dot, x + Math.cos(a) * Math.sin(e) * 0.36 * k, 0.5 * k + Math.cos(e) * 0.27 * k, z + Math.sin(a) * Math.sin(e) * 0.36 * k, false); }
  }
  for (let i = 0; i < 26; i++) add(new THREE.DodecahedronGeometry(0.12 + r() * 0.22, 0), std({ color: "#6a6672", roughness: 1, flatShading: true }), ((x) => (x > -2.4 && x < 1.4 ? x + 3.8 : x))((r() - 0.5) * 20), 0.08, 0.6 + r() * 1.2).scale.y = 0.6;

  // stars
  const pts: number[] = [];
  for (let i = 0; i < 700; i++) { const a = r() * Math.PI * 2, e = 0.03 + r() * r() * 1.3, R = 600; pts.push(Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R); }
  const star = new THREE.BufferGeometry(); star.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  scene.add(new THREE.Points(star, new THREE.PointsMaterial({ color: "#dfe6ff", size: 2, sizeAttenuation: false, fog: false })));

  // fireflies, drifting
  const flies = Array.from({ length: 34 }, () => {
    const x = (r() - 0.5) * 22, y = 1.2 + r() * 6, z = -10 + r() * 9.2, ph = r() * 6.28, sp = 0.6 + r() * 0.8;
    const core = halo("#f4ff9a", 0.16, 1, x, y, z, true), glow = halo("#c8f060", 0.75, 0.4, x, y, z, true);
    return { x, y, z, ph, sp, core, glow };
  });
  return [{
    object: new THREE.Group(),
    update: (f) => flies.forEach((w) => {
      const t = f * 0.03 * w.sp + w.ph, k = 0.55 + 0.45 * Math.sin(f * 0.14 * w.sp + w.ph * 3);
      w.core.position.set(w.x + Math.sin(t) * 0.6, w.y + Math.sin(t * 1.7) * 0.35, w.z + Math.cos(t * 0.8) * 0.3);
      w.glow.position.copy(w.core.position);
      (w.core.material as THREE.SpriteMaterial).opacity = k; (w.glow.material as THREE.SpriteMaterial).opacity = 0.45 * k;
    }),
  }];
};
