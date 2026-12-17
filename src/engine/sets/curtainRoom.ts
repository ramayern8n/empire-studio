// `curtainRoom`: the playroom of funny-butterfly-girl: a big window behind a sheer white curtain, a golden curtain on
// the right, children's drawings and a toy shelf on the left. Camera side is +z, the floor at z >= -3 is free.
// `flightSky`: what is under and around someone flying: a small town far below and solid puffy clouds. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

/** where the window is, for effects that come through it */
export const WINDOW = { x: -0.6, y: 6.2, z: -6.1, w: 6.4, h: 6.2 };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8) => std({ color, roughness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.15) => mesh(p, new RoundedBoxGeometry(w, h, d, 3, r), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };

/** a curtain: one continuous wavy sheet hanging from y1 down to y0 */
const drape = (p: THREE.Object3D, mat: THREE.Material, x0: number, x1: number, z: number, y0: number, y1: number, fold: number, depth: number, phase: number) => {
  const g = new THREE.PlaneGeometry(x1 - x0, y1 - y0, Math.ceil((x1 - x0) * 24), 24), pos = g.getAttribute("position");
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), low = 0.5 - y / (y1 - y0); // folds open towards the floor
    pos.setZ(i, Math.sin((x / fold) * Math.PI * 2 + phase + Math.sin(x * 1.7) * 0.6) * depth * (0.6 + 0.6 * low));
  }
  g.computeVertexNormals();
  return mesh(p, g, mat, (x0 + x1) / 2, (y0 + y1) / 2, z, false);
};

const DRAWINGS: ((g: CanvasRenderingContext2D) => void)[] = [
  (g) => { // a house and a sun
    g.fillStyle = "#ffcc33"; g.beginPath(); g.arc(196, 54, 30, 0, 7); g.fill(); g.fillStyle = "#e4584c"; g.beginPath(); g.moveTo(40, 130); g.lineTo(104, 70); g.lineTo(168, 130); g.fill();
    g.fillStyle = "#4f8fd8"; g.fillRect(54, 130, 100, 86); g.fillStyle = "#7a4a22"; g.fillRect(92, 166, 28, 50); g.fillStyle = "#5fb65a"; g.fillRect(0, 214, 256, 42);
  },
  (g) => { // a butterfly
    g.fillStyle = "#2aa8ff"; for (const [x, y, rx, ry] of [[86, 100, 52, 44], [170, 100, 52, 44], [96, 168, 40, 36], [160, 168, 40, 36]]) { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); }
    g.fillStyle = "#33252e"; g.fillRect(121, 64, 14, 140); g.fillStyle = "#ff5fa8"; for (const x of [86, 170]) { g.beginPath(); g.arc(x, 100, 16, 0, 7); g.fill(); }
  },
  (g) => { // a flower
    g.strokeStyle = "#4aa84a"; g.lineWidth = 12; g.beginPath(); g.moveTo(128, 236); g.lineTo(128, 120); g.stroke();
    g.fillStyle = "#ff7ab0"; for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(128 + Math.cos(i) * 40, 104 + Math.sin(i) * 40, 28, 28, 0, 0, 7); g.fill(); }
    g.fillStyle = "#ffcc33"; g.beginPath(); g.arc(128, 104, 24, 0, 7); g.fill();
  },
];

export const buildCurtainRoom = (scene: THREE.Object3D) => {
  const r = rng(611);
  const planks = paint(1024, 1024, (g) => {
    g.fillStyle = "#c99a66"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "120,70,30" : "255,230,190"},${0.08 + r() * 0.12})`; g.fillRect(i * 64, 0, 64, 1024); g.fillStyle = "rgba(90,50,20,0.55)"; g.fillRect(i * 64, 0, 3, 1024); g.fillRect(i * 64, (r() * 1000) | 0, 64, 3); }
  }, 3, 3);
  mesh(scene, new THREE.PlaneGeometry(44, 40), std({ map: planks, roughness: 0.55 }), 0, 0, 4, false).rotation.x = -Math.PI / 2;
  // back wall with the window opening
  const wallZ = WINDOW.z - 0.3, wall = flat("#eddcc4", 0.95), W = WINDOW;
  const l = W.x - W.w / 2, rt = W.x + W.w / 2, bot = W.y - W.h / 2, top = W.y + W.h / 2;
  box(scene, wall, l + 16, 18, 0.2, (l - 16) / 2, 9, wallZ, false);
  box(scene, wall, 16 - rt, 18, 0.2, (rt + 16) / 2, 9, wallZ, false);
  box(scene, wall, W.w, bot, 0.2, W.x, bot / 2, wallZ, false);
  box(scene, wall, W.w, 18 - top, 0.2, W.x, (18 + top) / 2, wallZ, false);
  const view = paint(512, 512, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 512); sky.addColorStop(0, "#8ec6f2"); sky.addColorStop(1, "#dff0fb"); g.fillStyle = sky; g.fillRect(0, 0, 512, 512);
    g.fillStyle = "#ffffff"; for (const [x, y, s] of [[110, 130, 40], [360, 90, 34], [300, 210, 26]]) for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(x + i * s * 0.7, y + (i % 2) * s * 0.25, s * (i === 2 ? 1 : 0.7), 0, 7); g.fill(); }
    g.fillStyle = "#79b765"; for (let x = 0; x < 560; x += 70) { g.beginPath(); g.arc(x, 500, 70 + (x % 3) * 8, 0, 7); g.fill(); }
  });
  mesh(scene, new THREE.PlaneGeometry(W.w, W.h), new THREE.MeshBasicMaterial({ map: view }), W.x, W.y, wallZ - 0.15, false);
  const trim = flat("#fbf5ea", 0.55);
  for (const [x, y, w, h] of [[W.x, top, W.w + 0.4, 0.26], [W.x, bot, W.w + 0.6, 0.3], [l, W.y, 0.26, W.h], [rt, W.y, 0.26, W.h], [W.x, W.y, 0.14, W.h], [W.x, W.y + 1, W.w, 0.14]]) box(scene, trim, w, h, 0.3, x, y, wallZ + 0.16);
  box(scene, trim, 40, 0.45, 0.3, 0, 0.22, wallZ + 0.16, false);
  // sheer white curtain over the left part of the window, golden curtain on the right
  const sheer = std({ color: "#fffaf2", emissive: "#fff6ea", emissiveIntensity: 0.28, roughness: 0.9, transparent: true, opacity: 0.58, side: THREE.DoubleSide, depthWrite: false });
  drape(scene, sheer, -5.2, 0.3, -5.45, 0.25, 11.4, 0.85, 0.22, 0.4);
  drape(scene, sheer, 0.9, 2.9, -5.6, 0.25, 11.4, 0.7, 0.18, 2.1);
  const gold = std({ color: "#d99a3a", emissive: "#6a4010", emissiveIntensity: 0.35, roughness: 0.55, metalness: 0.15, side: THREE.DoubleSide });
  drape(scene, gold, 2.7, 6.4, -5.1, 0.15, 11.4, 0.92, 0.3, 1.2);
  mesh(scene, new THREE.CylinderGeometry(0.09, 0.09, 12.4, 12), std({ color: "#b8913c", metalness: 0.7, roughness: 0.3 }), 0.6, 11.4, -5.2).rotation.z = Math.PI / 2;
  // children's drawings pinned on the left
  [[-5.2, 7.4, 0.06, 1], [-6.6, 6.0, -0.08, 0], [-5.0, 5.3, -0.04, 2], [-6.8, 8.3, 0.05, 2], [7.6, 6.8, -0.06, 0], [7.4, 4.9, 0.08, 1]].forEach(([x, y, a, k]) => {
    const tex = paint(256, 256, (g) => { g.fillStyle = "#fffdf7"; g.fillRect(0, 0, 256, 256); DRAWINGS[k](g); });
    const m = mesh(scene, new THREE.PlaneGeometry(1.2, 1.3), std({ map: tex, roughness: 0.9 }), x, y, wallZ + 0.14, false); m.rotation.z = a;
    mesh(scene, new THREE.SphereGeometry(0.08, 10, 8), flat(["#e4584c", "#4f8fd8", "#ffcc33"][k]), x, y + 0.6, wallZ + 0.18);
  });
  // toy shelf
  const wood = flat("#f4ead6", 0.6), sx = -5.8, sz = -5.2;
  for (const y of [0.3, 1.6, 2.9]) box(scene, wood, 3.4, 0.18, 1.1, sx, y, sz);
  for (const x of [-1.7, 1.7]) box(scene, wood, 0.18, 2.9, 1.1, sx + x, 1.6, sz);
  const COLS = ["#e4584c", "#4f8fd8", "#ffcc33", "#5fb65a", "#a96bff", "#ff8a1f"];
  for (const y of [0.39, 1.69, 2.99]) for (let x = -1.35; x < 1.4; x += 0.62) {
    const mat = flat(COLS[(r() * 6) | 0], 0.45), k = r();
    if (k < 0.4) soft(scene, mat, 0.45, 0.45, 0.45, sx + x, y + 0.23, sz + 0.1, 0.06).rotation.y = r();
    else if (k < 0.65) mesh(scene, new THREE.SphereGeometry(0.26, 20, 14), mat, sx + x, y + 0.27, sz + 0.1);
    else if (k < 0.85) { for (let i = 0; i < 3; i++) mesh(scene, new THREE.TorusGeometry(0.24 - i * 0.05, 0.08, 10, 20), flat(COLS[(i + 2) % 6], 0.45), sx + x, y + 0.08 + i * 0.16, sz + 0.1).rotation.x = Math.PI / 2; }
    else { soft(scene, mat, 0.5, 0.3, 0.35, sx + x, y + 0.28, sz + 0.1, 0.08); for (const w of [-0.16, 0.16]) mesh(scene, new THREE.CylinderGeometry(0.11, 0.11, 0.42, 14), flat("#3a3038"), sx + x + w, y + 0.12, sz + 0.1).rotation.x = Math.PI / 2; }
  }
  // a soft round rug
  mesh(scene, new THREE.CircleGeometry(4.6, 64), flat("#7fb8c8", 1), -0.2, 0.02, 0.5, false).rotation.x = -Math.PI / 2;
  mesh(scene, new THREE.RingGeometry(3.6, 4.0, 64), flat("#f4ead6", 1), -0.2, 0.03, 0.5, false).rotation.x = -Math.PI / 2;
};

export const buildFlightSky = (scene: THREE.Object3D) => {
  const r = rng(977);
  mesh(scene, new THREE.PlaneGeometry(600, 600), flat("#8cc474", 1), 0, 0, -100, false).rotation.x = -Math.PI / 2;
  const roads = flat("#b9b4ac", 1);
  for (let k = -5; k <= 5; k++) { box(scene, roads, 2.4, 0.04, 400, k * 22 + 6, 0.05, -100, false); box(scene, roads, 400, 0.05, 2.4, 0, 0.06, k * 22 - 4, false); }
  const walls = ["#f2dcc0", "#d8e6f0", "#f0c8c0", "#e8e0b0", "#d4ecd0"].map((c) => flat(c)), roofs = ["#c8564a", "#5a78b0", "#8a5a48", "#d98a3a"].map((c) => flat(c, 0.6));
  const leaf = flat("#4f9a52", 0.9);
  for (let i = 0; i < 260; i++) {
    const x = (r() - 0.5) * 200, z = 30 - r() * 220;
    if (r() < 0.55) {
      const w = 2.4 + r() * 2.4, h = 1.6 + r() * 2.2;
      box(scene, walls[(r() * 5) | 0], w, h, w * 0.8, x, h / 2, z);
      const roof = mesh(scene, new THREE.ConeGeometry(w * 0.75, 1.4, 4), roofs[(r() * 4) | 0], x, h + 0.7, z); roof.rotation.y = Math.PI / 4;
    } else mesh(scene, new THREE.IcosahedronGeometry(1 + r() * 1.3, 1), leaf, x, 1.2, z);
  }
  const cloud = std({ color: "#ffffff", emissive: "#dfe8f6", emissiveIntensity: 0.45, roughness: 1 });
  for (const [x, y, z, s] of [[-11, 24, -16, 2.2], [13, 36, -30, 3.2], [-19, 40, -48, 4.4], [9, 19, -22, 1.8], [24, 27, -52, 4], [-6, 14, -40, 3], [2, 47, -60, 5]]) {
    for (let i = 0; i < 9; i++) mesh(scene, new THREE.SphereGeometry(s * (0.55 + r() * 0.5), 20, 14), cloud, x + (i - 4) * s * 0.55, y + (r() - 0.3) * s * 0.7, z + (r() - 0.5) * s, false).receiveShadow = false;
  }
};
