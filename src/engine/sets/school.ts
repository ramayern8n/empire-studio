// The five places of "aura zero": a school cafeteria, a locker hallway, the schoolyard, the gym on Aura Day and the
// view from space. Floor y = 0, the camera side is +z, the action stands around the origin. Static and seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.75, glow = 0.05, metalness = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas, [rx, ry]); t.anisotropy = 8; return t; };
const add = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = false) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; p.add(o); return o;
};
const box = (p: THREE.Object3D, m: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = false) => add(p, new THREE.BoxGeometry(w, h, d), m, x, y, z, cast);
const soft = (p: THREE.Object3D, m: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, r = 0.1, cast = true) => add(p, new RoundedBoxGeometry(w, h, d, 3, r), m, x, y, z, cast);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, cast = true, seg = 24) => add(p, new THREE.CylinderGeometry(r0, r1, h, seg), m, x, y, z, cast);

/** a flat sign or poster: a canvas on a thin board, facing +z */
const sign = (p: THREE.Object3D, lines: [string, number, string][], w: number, h: number, bg: string, x: number, y: number, z: number, frame = "#5a4632") => {
  const tex = paint(Math.round(w * 110), Math.round(h * 110), (g) => {
    const W = g.canvas.width, H = g.canvas.height;
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    g.textAlign = "center"; g.textBaseline = "middle";
    const total = lines.reduce((n, l) => n + l[1] * 110 * 1.15, 0);
    let cy = H / 2 - total / 2;
    for (const [text, size, color] of lines) {
      let px = size * 110; g.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
      while (g.measureText(text).width > W * 0.9 && px > 8) g.font = `900 ${(px -= 3)}px "Arial Black", Arial, sans-serif`;
      g.fillStyle = color; g.fillText(text, W / 2, cy + size * 110 * 0.6); cy += size * 110 * 1.15;
    }
  });
  box(p, flat(frame, 0.6), w + 0.24, h + 0.24, 0.1, x, y, z - 0.07);
  return add(p, new THREE.PlaneGeometry(w, h), std({ map: tex, roughness: 0.8, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.18 }), x, y, z);
};

const tiles = (a: string, b: string, grout: string, n: number, seed: number) => paint(1024, 1024, (g) => {
  const q = rng(seed), s = 1024 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * s, j * s, s, s); }
  for (let i = 0; i < 6000; i++) { g.fillStyle = q() < 0.5 ? "rgba(255,255,255,0.10)" : "rgba(40,30,20,0.07)"; const d = 1 + q() * 4; g.fillRect(q() * 1024, q() * 1024, d, d); }
  g.strokeStyle = grout; g.lineWidth = 3;
  for (let i = 0; i <= n; i++) { g.strokeRect(i * s, 0, 1, 1024); g.strokeRect(0, i * s, 1024, 1); }
}, 6, 6);

const floorPlane = (p: THREE.Object3D, map: THREE.Texture, w: number, d: number, rough = 0.3, z = 0) => {
  const f = add(p, new THREE.PlaneGeometry(w, d), std({ map, roughness: rough, metalness: 0.05 }), 0, 0, z); f.rotation.x = -Math.PI / 2; return f;
};

/** a window with a bright sky behind it */
const windowPane = (p: THREE.Object3D, w: number, h: number, x: number, y: number, z: number) => {
  const tex = paint(256, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#7ec4f5"); gr.addColorStop(1, "#d8f0ff"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.fillStyle = "rgba(255,255,255,0.9)"; for (const [cx, cy, r] of [[70, 80, 24], [96, 72, 30], [126, 84, 22], [190, 140, 18], [212, 134, 24]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); }
    g.fillStyle = "#6fbf5a"; g.beginPath(); g.arc(40, 280, 70, 0, 7); g.arc(150, 290, 80, 0, 7); g.arc(240, 270, 60, 0, 7); g.fill();
  });
  add(p, new THREE.PlaneGeometry(w, h), std({ map: tex, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.55, roughness: 0.3 }), x, y, z);
  const fr = flat("#f8f4ea", 0.5);
  for (const dx of [-w / 2, 0, w / 2]) box(p, fr, 0.22, h + 0.22, 0.18, x + dx, y, z + 0.06);
  for (const dy of [-h / 2, h / 6, h / 2]) box(p, fr, w + 0.22, 0.18, 0.18, x, y + dy, z + 0.06);
  box(p, fr, w + 0.7, 0.25, 0.55, x, y - h / 2 - 0.2, z + 0.2);
};

const pendant = (p: THREE.Object3D, x: number, y: number, z: number, lit: boolean, color = "#f2b33c") => {
  cyl(p, flat("#3a3a42", 0.4), 0.06, 0.06, 6, x, y + 3.6, z, false, 8);
  cyl(p, flat(lit ? color : "#55504a", 0.45, lit ? 0.3 : 0), 0.35, 1.2, 0.85, x, y + 0.3, z, false);
  const bulb = add(p, new THREE.SphereGeometry(0.45, 18, 12), lit ? std({ color: "#fff6d8", emissive: "#ffe9a8", emissiveIntensity: 1.4 }) : flat("#2a2a30", 0.3), x, y - 0.1, z);
  bulb.scale.y = 0.7;
};

const plant = (p: THREE.Object3D, x: number, z: number, s: number, seed: number) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); p.add(g);
  cyl(g, flat("#c0603a", 0.7), 0.75, 0.55, 1.3, 0, 0.65, 0);
  for (let i = 0; i < 22; i++) { const leaf = add(g, new THREE.SphereGeometry(0.5, 10, 8), flat(r() < 0.5 ? "#3f9a48" : "#55b455", 0.7), (r() - 0.5) * 1.5, 1.7 + r() * 1.9, (r() - 0.5) * 1.5, true); leaf.scale.set(0.8, 0.45, 0.55); leaf.rotation.set(r() * 3, r() * 3, r() * 3); }
};

// ------------------------------------------------------------------------------------------------ cafeteria
export type CafeteriaParams = { /** the lamp that popped is out */ deadLamp: boolean; /** a long table in the middle (the next day) */ midTable: boolean };
export const CAFETERIA_DEFAULTS: CafeteriaParams = { deadLamp: false, midTable: false };

const longTable = (p: THREE.Object3D, x: number, z: number, w: number, top = "#e8c48a", bench = "#e2574c") => {
  const steel = flat("#8a8f9c", 0.35, 0.05, 0.6);
  soft(p, flat(top, 0.35, 0.12), w, 0.22, 2.4, x, 2.35, z, 0.08);
  for (const dz of [-1.9, 1.9]) soft(p, flat(bench, 0.45, 0.1), w - 0.4, 0.24, 0.85, x, 1.35, z + dz, 0.08);
  for (const dx of [-w / 2 + 0.6, w / 2 - 0.6]) {
    cyl(p, steel, 0.11, 0.11, 2.3, x + dx, 1.15, z, true, 10);
    box(p, steel, 0.18, 0.18, 4.4, x + dx, 1.12, z, true);
    for (const dz of [-1.9, 1.9]) cyl(p, steel, 0.09, 0.09, 1.2, x + dx, 0.6, z + dz, true, 10);
  }
};
const foodTray = (p: THREE.Object3D, x: number, y: number, z: number, seed: number) => {
  const r = rng(seed);
  soft(p, flat(["#4a90d8", "#e2574c", "#48b06a"][Math.floor(r() * 3)], 0.4), 1.3, 0.1, 0.95, x, y, z, 0.04);
  cyl(p, flat("#f6f4ee", 0.3), 0.3, 0.24, 0.1, x - 0.22, y + 0.1, z);
  add(p, new THREE.SphereGeometry(0.2, 12, 8), flat(r() < 0.5 ? "#e8a13c" : "#c8452c", 0.6), x - 0.22, y + 0.18, z).scale.y = 0.5;
  cyl(p, flat("#f6f6f8", 0.2), 0.13, 0.11, 0.42, x + 0.35, y + 0.26, z - 0.15);
  add(p, new THREE.SphereGeometry(0.17, 12, 10), flat("#d8302a", 0.4), x + 0.3, y + 0.2, z + 0.22);
};

export const buildCafeteria = (scene: THREE.Object3D, p: CafeteriaParams) => {
  floorPlane(scene, tiles("#e9dcc0", "#57a7a0", "#b8ab90", 8, 71), 60, 48, 0.28);
  const wall = flat("#f6e6c4", 0.9, 0.08), wains = flat("#3f8f8a", 0.7, 0.08), trim = flat("#f8f4ea", 0.6, 0.1);
  box(scene, wall, 44, 18, 0.6, 0, 9, -14.3); box(scene, wains, 44, 3.2, 0.2, 0, 1.6, -13.9); box(scene, trim, 44, 0.25, 0.3, 0, 3.3, -13.85);
  for (const s of [-1, 1]) { box(scene, wall, 0.6, 18, 40, s * 19, 9, 4); box(scene, wains, 0.2, 3.2, 40, s * 18.6, 1.6, 4); box(scene, trim, 0.3, 0.25, 40, s * 18.55, 3.3, 4); }
  for (const x of [8.5, 14.8]) windowPane(scene, 5, 5.2, x, 7.4, -13.9);
  // the serving counter with its sneeze guard and food pans
  const steel = flat("#c8ccd6", 0.25, 0.08, 0.75);
  soft(scene, flat("#2f6f86", 0.5, 0.1), 12.5, 3.0, 2.2, -5.6, 1.5, -9.6, 0.12);
  soft(scene, steel, 12.8, 0.25, 2.5, -5.6, 3.1, -9.6, 0.08);
  for (const [i, c] of ["#e8a13c", "#c8452c", "#6fbf5a", "#f4e08a", "#c8452c"].entries()) {
    box(scene, steel, 1.8, 0.2, 1.4, -10 + i * 2.2, 3.3, -9.6);
    for (let k = 0; k < 7; k++) add(scene, new THREE.SphereGeometry(0.3, 10, 8), flat(c, 0.6), -10.6 + i * 2.2 + (k % 4) * 0.4, 3.42, -9.9 + Math.floor(k / 4) * 0.55).scale.y = 0.55;
  }
  add(scene, new THREE.BoxGeometry(12.4, 1.5, 0.06), std({ color: "#dff2ff", transparent: true, opacity: 0.22, roughness: 0.05 }), -5.6, 4.4, -8.5);
  for (const x of [-11.6, -5.6, 0.4]) cyl(scene, steel, 0.07, 0.07, 2, x, 4.1, -8.5, false, 8);
  sign(scene, [["TODAY", 0.5, "#ffe08a"], ["SPAGHETTI", 0.85, "#ffffff"], ["cookie  +  milk", 0.34, "#bfe8d8"]], 6.2, 2.6, "#2c3a3a", -6, 8.2, -13.85);
  sign(scene, [["KNOW YOUR", 0.42, "#2a2440"], ["AURA!", 0.9, "#e2574c"]], 3.4, 2.4, "#ffe08a", 1.4, 7.6, -13.85);
  // a clock
  cyl(scene, flat("#2a2a32"), 0.9, 0.9, 0.2, -14, 9.6, -13.9).rotation.x = Math.PI / 2;
  cyl(scene, flat("#f8f6f0", 0.4, 0.25), 0.75, 0.75, 0.22, -14, 9.6, -13.86).rotation.x = Math.PI / 2;
  box(scene, flat("#2a2a32"), 0.08, 0.5, 0.05, -14, 9.8, -13.72); box(scene, flat("#2a2a32"), 0.4, 0.08, 0.05, -13.82, 9.6, -13.72);
  longTable(scene, -9, -4.4, 6.4); longTable(scene, 9, -4.4, 6.4, "#e8c48a", "#3f7fd0"); longTable(scene, -13, 3.5, 8, "#e8c48a", "#3f7fd0"); longTable(scene, 13, 3.5, 8);
  for (const [x, z, s] of [[-10.5, -4.4, 1], [-7.4, -4.5, 2], [7.6, -4.3, 3], [10.6, -4.4, 4], [-13, 3.5, 5], [12, 3.6, 6]] as const) foodTray(scene, x, 2.52, z, s);
  if (p.midTable) { longTable(scene, 0, 1.2, 8.5, "#eccb92", "#e2574c"); foodTray(scene, -3, 2.52, 1.3, 9); foodTray(scene, 3, 2.52, 1.1, 12); }
  // the bin: its aura is one
  cyl(scene, flat("#6d7480", 0.5, 0.06, 0.3), 0.95, 0.8, 2.6, 4.4, 1.3, -8);
  cyl(scene, flat("#565c68", 0.4, 0.05, 0.4), 1.05, 1.05, 0.3, 4.4, 2.75, -8);
  box(scene, flat("#232630"), 0.9, 0.12, 0.5, 4.4, 2.92, -7.9);
  plant(scene, -16.5, -11.5, 1.6, 31); plant(scene, 17, -11.5, 1.5, 32);
  for (const [i, x] of [-10, -3.4, 3.4, 10].entries()) pendant(scene, x, 10.2, -3.5, !(p.deadLamp && i === 2));
};

// ------------------------------------------------------------------------------------------------ hallway
export type HallwayParams = { banner: boolean };
export const HALLWAY_DEFAULTS: HallwayParams = { banner: true };

export const buildHallway = (scene: THREE.Object3D, p: HallwayParams) => {
  const r = rng(81);
  floorPlane(scene, tiles("#d9d2c4", "#c4bba8", "#9a917f", 6, 82), 26, 62, 0.2, -8);
  const wall = flat("#f3e2bc", 0.9, 0.08), steel = flat("#d6dae2", 0.3, 0.05, 0.6);
  for (const s of [-1, 1]) {
    box(scene, wall, 0.5, 18, 62, s * 10.6, 9, -8);
    box(scene, flat("#c8652f", 0.6, 0.1), 0.2, 0.5, 62, s * 10.3, 9.4, -8);
    for (let i = 0; i < 34; i++) {
      const z = 16 - i * 1.55;
      if (i % 11 === 9) { // a classroom door breaks the row
        box(scene, flat("#9a6436", 0.55, 0.08), 0.3, 8.4, 2.9, s * 10.2, 4.2, z);
        box(scene, std({ color: "#bfe4ff", emissive: "#8ac8f0", emissiveIntensity: 0.35 }), 0.32, 1.7, 1.5, s * 10.19, 6.2, z);
        add(scene, new THREE.SphereGeometry(0.17, 12, 8), steel, s * 9.95, 3.9, z + 1.0);
        continue;
      }
      if (i % 11 === 10) continue;
      const c = i % 2 ? "#2f7fc4" : "#2a6fb0";
      soft(scene, flat(c, 0.4, 0.08, 0.25), 0.9, 7.6, 1.45, s * 9.9, 3.8, z, 0.05, false);
      for (let v = 0; v < 3; v++) box(scene, flat("#183a5c"), 0.04, 0.09, 0.8, s * 9.43, 6.6 - v * 0.24, z);
      box(scene, steel, 0.07, 0.55, 0.14, s * 9.42, 3.9, z - 0.45);
      if (r() < 0.14) { const st = box(scene, flat(["#ffd23c", "#e2574c", "#48b06a"][Math.floor(r() * 3)], 0.6, 0.2), 0.03, 0.55, 0.55, s * 9.42, 5.0, z + 0.2); st.rotation.x = r() - 0.5; }
    }
  }
  box(scene, wall, 22, 18, 0.5, 0, 9, -39);
  for (const s of [-1, 1]) { box(scene, flat("#9a6436", 0.55, 0.08), 3.4, 9, 0.3, s * 1.75, 4.5, -38.6); box(scene, std({ color: "#dff2ff", emissive: "#bfe4ff", emissiveIntensity: 0.8 }), 1.7, 3, 0.32, s * 1.75, 5.8, -38.58); }
  windowPane(scene, 12, 4.4, 0, 13, -38.7);
  if (p.banner) sign(scene, [["AURA DAY IS COMING", 0.9, "#ffffff"]], 13, 1.7, "#e2574c", 0, 11.2, -24, "#ffd23c");
  sign(scene, [["100+", 0.9, "#2a7a4a"], ["or you're OUT", 0.4, "#2a2440"]], 3, 2.6, "#ffffff", -7.4, 8, -38.6);
  sign(scene, [["BE COOL", 0.55, "#ffffff"], ["GAIN AURA", 0.55, "#ffe08a"]], 3, 2.6, "#5a4ab0", 7.4, 8, -38.6);
  for (let i = 0; i < 5; i++) { // hanging light strips
    const z = 8 - i * 10;
    box(scene, std({ color: "#ffffff", emissive: "#fff4d8", emissiveIntensity: 1.1 }), 4.5, 0.18, 0.8, 0, 13.6, z);
    for (const x of [-1.8, 1.8]) cyl(scene, steel, 0.05, 0.05, 4, x, 15.6, z, false, 6);
  }
};

// ------------------------------------------------------------------------------------------------ schoolyard
export type YardParams = { bench: boolean; /** the name over the door */ name: string; /** the dressed gate where Nana sells: bunting, lamps, crates, a menu board */ fair: boolean };
export const YARD_DEFAULTS: YardParams = { bench: true, name: "AURA HIGH", fair: false };

const tree = (p: THREE.Object3D, x: number, z: number, s: number, seed: number) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); p.add(g);
  cyl(g, flat("#7a5232", 0.9), 0.55, 0.8, 5, 0, 2.5, 0);
  for (let i = 0; i < 26; i++) add(g, new THREE.IcosahedronGeometry(1.1 + r() * 0.7, 1), std({ color: ["#4fae46", "#66c04e", "#3f9a42"][i % 3], roughness: 0.9, flatShading: true, emissive: "#0c2408" }), (r() - 0.5) * 4.8, 5.4 + r() * 3.4, (r() - 0.5) * 4, true);
};

/** strings of little flags: a sagging line from (x0) to (x1) at height y */
const bunting = (p: THREE.Object3D, x0: number, x1: number, y: number, z: number, sag: number) => {
  const n = Math.round((x1 - x0) / 0.95);
  for (let i = 0; i <= n; i++) {
    const u = i / n, x = x0 + (x1 - x0) * u, yy = y - Math.sin(u * Math.PI) * sag;
    const tri = add(p, new THREE.ConeGeometry(0.4, 0.85, 3), flat(["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0", "#ff8ac0"][i % 5], 0.6, 0.25), x, yy - 0.42, z);
    tri.rotation.z = Math.PI; tri.scale.z = 0.12;
    if (i < n) { const u2 = (i + 1) / n, x2 = x0 + (x1 - x0) * u2, y2 = y - Math.sin(u2 * Math.PI) * sag; const line = box(p, flat("#f6f2e6", 0.6), Math.hypot(x2 - x, y2 - yy), 0.05, 0.05, (x + x2) / 2, (yy + y2) / 2, z); line.rotation.z = Math.atan2(y2 - yy, x2 - x); }
  }
};

const gateFair = (p: THREE.Object3D) => {
  const r = rng(77), wood = flat("#b97a42", 0.6, 0.08), dark = flat("#7a4a2a", 0.7, 0.06), iron = flat("#2f333c", 0.4, 0.04, 0.6);
  bunting(p, -9.5, 0, 11.6, -16, 1.3); bunting(p, 0, 9.5, 11.6, -16, 1.3);
  for (const s of [-1, 1]) { // lamp posts holding the flags, with a flower basket
    cyl(p, iron, 0.14, 0.2, 11.8, s * 9.6, 5.9, -16, true, 10);
    add(p, new THREE.SphereGeometry(0.55, 16, 12), std({ color: "#fff6d8", emissive: "#ffe9a8", emissiveIntensity: 0.7 }), s * 9.6, 12.2, -16);
    for (let i = 0; i < 14; i++) add(p, new THREE.SphereGeometry(0.28, 10, 8), flat(["#ff7aa8", "#48b06a", "#ffd23c", "#48b06a"][i % 4], 0.7, 0.15), s * 9.6 + (r() - 0.5) * 1.1, 8 + (r() - 0.5) * 0.7, -15.8 + (r() - 0.5) * 0.6, true);
  }
  for (const [x, z, fill] of [[-5.0, -6.2, "#ff7a2a"], [-6.7, -5.0, "#5cbf48"], [-5.3, -4.6, "#e2463a"]] as const) { // crates of vegetables
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = (r() - 0.5) * 0.8; p.add(g);
    box(g, wood, 1.5, 0.8, 1.2, 0, 0.4, 0, true); for (const y of [0.18, 0.62]) box(g, dark, 1.56, 0.12, 1.26, 0, y, 0);
    for (let i = 0; i < 12; i++) add(g, new THREE.SphereGeometry(0.24, 10, 8), flat(fill, 0.5, 0.15), (r() - 0.5) * 1.1, 0.86 + r() * 0.2, (r() - 0.5) * 0.8, true);
  }
  const board = new THREE.Group(); board.position.set(5.6, 0, -6.2); board.rotation.y = -0.35; p.add(board);
  for (const dx of [-0.95, 0.95]) box(board, wood, 0.18, 3.2, 0.18, dx, 1.6, -0.1, true);
  sign(board, [["TODAY", 0.34, "#ffe08a"], ["SOUP $1", 0.52, "#ffffff"], ["happiness free", 0.24, "#bfe8b0"]], 1.9, 2.1, "#24382c", 0, 2.1, 0.06, "#b97a42");
  for (const x of [5.4, 8.6]) { cyl(p, wood, 0.55, 0.55, 0.2, x, 1.25, -1.6, true, 20); for (let i = 0; i < 3; i++) { const a = (i / 3) * Math.PI * 2; cyl(p, dark, 0.07, 0.09, 1.2, x + Math.cos(a) * 0.34, 0.6, -1.6 + Math.sin(a) * 0.34, true, 8); } }
  for (const s of [-1, 1]) plant(p, s * 5.6, -18, 1.25, 40 + s);
};

export const buildSchoolyard = (scene: THREE.Object3D, p: YardParams) => {
  const r = rng(91);
  const grass = paint(1024, 1024, (g) => {
    g.fillStyle = "#6dbb4a"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 16000; i++) { g.fillStyle = r() < 0.5 ? "rgba(40,110,30,0.28)" : "rgba(170,230,100,0.25)"; g.fillRect(r() * 1024, r() * 1024, 2 + r() * 3, 3 + r() * 7); }
  }, 10, 10);
  floorPlane(scene, grass, 160, 120, 0.95);
  const path = floorPlane(scene, tiles("#d6c9b0", "#c9bb9f", "#a89a7e", 6, 92), 11, 40, 0.85, 2); path.position.y = 0.02;
  // the school: a brick front with rows of windows, a door with steps and the name
  const brick = std({ map: paint(512, 512, (g) => {
    g.fillStyle = "#b5533a"; g.fillRect(0, 0, 512, 512);
    for (let y = 0, row = 0; y < 512; y += 32, row++) for (let x = (row % 2) * -32; x < 512; x += 64) { g.fillStyle = ["#b85a40", "#a94a32", "#c46448"][Math.floor(r() * 3)]; g.fillRect(x + 2, y + 2, 60, 28); }
  }, 8, 3), roughness: 0.9 });
  const stone = flat("#ecdfc4", 0.8, 0.08);
  box(scene, brick, 56, 18, 2, 0, 9, -22);
  box(scene, stone, 57, 1.1, 2.6, 0, 18.3, -22); box(scene, stone, 57, 0.8, 2.3, 0, 0.4, -22);
  box(scene, brick, 14, 7, 2.2, 0, 21.8, -22); box(scene, stone, 15, 0.8, 2.6, 0, 25.6, -22);
  for (const x of [-23, -16.5, -10, 10, 16.5, 23]) for (const y of [5, 12.6]) windowPane(scene, 3.8, 4.2, x, y, -20.9);
  for (const x of [-3.6, 3.6]) windowPane(scene, 3.2, 3.4, x, 21.8, -20.8);
  sign(scene, [[p.name, 1.35, "#ffffff"]], 10.5, 2.4, "#2a4a8a", 0, 13.6, -20.85, "#ffd23c");
  box(scene, stone, 8.4, 10.2, 0.4, 0, 5.1, -20.95);
  for (const s of [-1, 1]) { box(scene, flat("#7a4a2a", 0.6, 0.1), 3.4, 8.8, 0.35, s * 1.75, 4.4, -20.75); box(scene, std({ color: "#bfe4ff", emissive: "#8ac8f0", emissiveIntensity: 0.4 }), 1.8, 2.8, 0.37, s * 1.75, 6, -20.72); add(scene, new THREE.SphereGeometry(0.2, 12, 8), flat("#e8c452", 0.3, 0.2, 0.7), s * 0.45, 3.9, -20.5); }
  for (let i = 0; i < 3; i++) box(scene, stone, 9.6 + i * 1.2, 0.3, 1 + i * 0.9, 0, 0.75 - i * 0.3, -20 + i * 0.45);
  // the yard: trees, hedges, flowers, a bench, a flag and the fence
  tree(scene, -15, -13, 1.15, 1); tree(scene, 15.5, -12, 1.25, 2); tree(scene, -22, 1, 1.4, 3); tree(scene, 23, 0, 1.3, 4);
  for (let i = 0; i < 40; i++) { const x = (i < 20 ? -1 : 1) * (7 + (i % 20) * 1.15); add(scene, new THREE.IcosahedronGeometry(0.85 + r() * 0.3, 1), std({ color: i % 3 ? "#3f9a42" : "#52b04a", flatShading: true, roughness: 0.9 }), x, 0.6, -18.6, true); }
  for (let i = 0; i < 150; i++) { const s = r() < 0.5 ? -1 : 1, x = s * (6.4 + r() * 12), z = -15 + r() * 26; add(scene, new THREE.SphereGeometry(0.14, 8, 6), flat(["#ffd23c", "#ff7aa8", "#ffffff", "#ff6a3a"][i % 4], 0.6, 0.2), x, 0.28, z); cyl(scene, flat("#3a8a30"), 0.03, 0.03, 0.28, x, 0.14, z, false, 5); }
  if (p.fair) gateFair(scene);
  if (p.bench) {
    const wood = flat("#b97a42", 0.6, 0.08), iron = flat("#33363f", 0.4, 0.04, 0.6);
    for (const dz of [-0.35, 0.35]) soft(scene, wood, 4.6, 0.18, 0.6, -9, 1.5, -6 + dz, 0.05);
    for (const dy of [2.3, 2.95]) soft(scene, wood, 4.6, 0.45, 0.16, -9, dy, -6.75, 0.05);
    for (const dx of [-2, 2]) { box(scene, iron, 0.18, 1.5, 1.2, -9 + dx, 0.75, -6, true); box(scene, iron, 0.18, 1.8, 0.14, -9 + dx, 2.3, -6.7, true); }
  }
  cyl(scene, flat("#d6dae2", 0.3, 0.05, 0.7), 0.12, 0.15, 16, 10, 8, -12);
  const flag = add(scene, new THREE.PlaneGeometry(4, 2.4, 12, 4), std({ color: "#2a9ad8", side: THREE.DoubleSide, roughness: 0.8, emissive: "#0a2a44" }), 12.1, 14.6, -12);
  const pos = flag.geometry.getAttribute("position"); for (let i = 0; i < pos.count; i++) pos.setZ(i, Math.sin(pos.getX(i) * 2.2) * 0.25); flag.geometry.computeVertexNormals();
  for (const s of [-1, 1]) for (let i = 0; i < 26; i++) { const z = -16 + i * 1.5; box(scene, flat("#f4f1e8", 0.7, 0.1), 0.18, 2.4, 0.5, s * 27, 1.2, z); if (i % 13 === 0) box(scene, flat("#f4f1e8", 0.7, 0.1), 0.2, 0.25, 19, s * 27, 1.8, z + 9); }
};

// ------------------------------------------------------------------------------------------------ gym on Aura Day
export type AuraGymParams = { /** the hall is decorated for the event */ party: boolean; /** low walls only: the sky shows */ open: boolean; /** the big sign: title and small print */ banner: string[]; /** Food Day: the judge's table, the trophy and side tables full of dishes */ food: boolean };
export const AURA_GYM_DEFAULTS: AuraGymParams = { party: true, open: false, banner: ["AURA DAY", "under 100 = EXPELLED"], food: false };

const foodDay = (p: THREE.Object3D) => {
  const r = rng(83), cloth = flat("#f6f2ea", 0.8, 0.1), red = flat("#c8332f", 0.7, 0.12), gold = flat("#f2c23c", 0.25, 0.3, 0.7), plate = flat("#ffffff", 0.35, 0.15);
  const dish = (x: number, y: number, z: number, i: number) => {
    cyl(p, plate, 0.6, 0.45, 0.1, x, y + 0.05, z, false, 24);
    if (i % 3 === 0) { // a cake
      cyl(p, flat("#ffb0c8", 0.6, 0.15), 0.45, 0.45, 0.34, x, y + 0.27, z); cyl(p, flat("#fff2d8", 0.6, 0.15), 0.3, 0.3, 0.28, x, y + 0.58, z); add(p, new THREE.SphereGeometry(0.11, 10, 8), red, x, y + 0.8, z);
    } else if (i % 3 === 1) { for (let k = 0; k < 9; k++) add(p, new THREE.SphereGeometry(0.17, 10, 8), flat(["#e2463a", "#ffa02a", "#7ac943"][k % 3], 0.4, 0.15), x + (r() - 0.5) * 0.6, y + 0.22 + (k > 5 ? 0.22 : 0), z + (r() - 0.5) * 0.45, true); }
    else { add(p, new THREE.SphereGeometry(0.46, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), flat("#d99a4a", 0.55, 0.12), x, y + 0.08, z, true); }
  };
  for (const s of [-1, 1]) { // the other cooks' tables along the back
    soft(p, cloth, 6.4, 2.2, 1.8, s * 10.2, 1.1, -11.6, 0.12);
    box(p, red, 6.5, 0.22, 1.9, s * 10.2, 1.9, -11.6);
    for (let i = 0; i < 4; i++) dish(s * 10.2 - 2.3 + i * 1.55, 2.2, -11.5, i + (s > 0 ? 1 : 0));
    sign(p, [[s < 0 ? "TABLE 2" : "TABLE 3", 0.34, "#c8332f"]], 2, 0.6, "#ffffff", s * 10.2, 0.9, -10.66, "#f2c23c");
  }
  const t = new THREE.Group(); t.position.set(6.2, 0, -4.4); t.rotation.y = -0.42; p.add(t); // the judge's table and the trophy
  soft(t, red, 3.8, 2.0, 1.5, 0, 1.0, 0, 0.1); box(t, cloth, 4.0, 0.14, 1.7, 0, 2.06, 0);
  sign(t, [["JUDGE", 0.44, "#ffffff"]], 2.4, 0.75, "#2a4a9a", 0, 1.05, 0.86, "#f2c23c");
  cyl(t, gold, 0.34, 0.42, 0.2, 1.2, 2.23, 0); cyl(t, gold, 0.09, 0.14, 0.45, 1.2, 2.55, 0); cyl(t, gold, 0.5, 0.18, 0.75, 1.2, 3.14, 0);
  for (const s of [-1, 1]) add(t, new THREE.TorusGeometry(0.26, 0.055, 8, 20), gold, 1.2 + s * 0.52, 3.22, 0, true);
};

export const buildAuraGym = (scene: THREE.Object3D, p: AuraGymParams) => {
  const r = rng(95);
  const wood = paint(1024, 1024, (g) => {
    g.fillStyle = "#cf9548"; g.fillRect(0, 0, 1024, 1024);
    const tones = ["#d8a054", "#c88c40", "#e0ac5e", "#c28438", "#d29a4c"];
    for (let y = 0; y < 1024; y += 32) for (let x = -r() * 300; x < 1024; ) { const len = 160 + r() * 320; g.fillStyle = tones[Math.floor(r() * 5)]; g.fillRect(x, y, len - 2, 30); x += len; }
  }, 4, 4);
  floorPlane(scene, wood, 64, 52, 0.18);
  const lineMat = flat("#f6f2e6", 0.3, 0.2);
  const ring = add(scene, new THREE.RingGeometry(6.6, 6.9, 64), lineMat, 0, 0.03, -1); ring.rotation.x = -Math.PI / 2;
  for (const x of [-15, 15]) box(scene, lineMat, 0.25, 0.04, 40, x, 0.03, 0);
  const h = p.open ? 7 : 20, wall = flat("#e9e2d2", 0.9, 0.08), pad = flat("#2a4a9a", 0.65, 0.1);
  box(scene, wall, 46, h, 0.6, 0, h / 2, -16.3);
  for (const s of [-1, 1]) box(scene, wall, 0.6, h, 38, s * 21, h / 2, 2);
  for (let i = 0; i < 15; i++) soft(scene, pad, 2.8, 3.6, 0.3, -21 + i * 3, 1.9, -15.85, 0.1, false);
  if (!p.open) {
    for (const x of [-15, -5, 5, 15]) windowPane(scene, 5.4, 3, x, 15.4, -15.9);
    sign(scene, [[p.banner[0], 2.0, "#ffffff"], [p.banner[1], 0.6, "#ffe08a"]], 17, 4.4, "#c8332f", 0, 9.6, -15.8, "#ffd23c");
  } else for (let i = 0; i < 46; i++) box(scene, wall, 0.9, r() * 2.4, 0.6, -22.5 + i, h + 0.2, -16.3); // the broken top edge
  // bleachers along both sides
  const seat = flat("#d8a35a", 0.5, 0.08), riser = flat("#8a5a30", 0.7);
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { box(scene, riser, 2, 1.1 * (i + 1), 22, s * (13 + i * 1.9), 0.55 * (i + 1), -3, true); box(scene, seat, 2.1, 0.2, 22.2, s * (13 + i * 1.9), 1.1 * (i + 1) + 0.1, -3); }
  if (p.food) foodDay(scene);
  if (p.party) {
    for (const [z, y] of [[-15.7, p.open ? 6.6 : 13]] as const) for (let i = 0; i < 40; i++) {
      const x = -20 + i * 1.03, dy = -Math.abs(Math.sin(i * 0.42)) * 0.9;
      const tri = add(scene, new THREE.ConeGeometry(0.42, 0.9, 3), flat(["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0", "#ff8ac0"][i % 5], 0.6, 0.25), x, y + dy, z); tri.rotation.z = Math.PI; tri.scale.z = 0.15;
    }
    for (const s of [-1, 1]) for (let i = 0; i < 9; i++) {
      const x = s * (10.5 + (i % 3) * 0.8), y = 6.2 + Math.floor(i / 3) * 1.2 + r() * 0.4, z = -13.2 + (i % 2) * 0.8;
      add(scene, new THREE.SphereGeometry(0.72, 18, 14), std({ color: ["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0", "#ff8ac0"][(i + (s > 0 ? 2 : 0)) % 5], roughness: 0.2, emissive: "#201008" }), x, y, z).scale.y = 1.18;
      cyl(scene, flat("#f6f2e6"), 0.015, 0.015, y, x, y / 2, z, false, 4);
    }
    // the little stage behind the scanner
    soft(scene, flat("#c8332f", 0.5, 0.1), 12, 0.7, 4, 0, 0.35, -12.6, 0.1);
    soft(scene, flat("#ffd23c", 0.4, 0.2), 12.2, 0.16, 4.2, 0, 0.74, -12.6, 0.05);
  }
};

// ------------------------------------------------------------------------------------------------ space
export type SpaceParams = { /** Nana's zero around the planet */ zero: boolean };
export const SPACE_DEFAULTS: SpaceParams = { zero: true };

export const buildSpace = (scene: THREE.Object3D, p: SpaceParams) => {
  const r = rng(97);
  add(scene, new THREE.SphereGeometry(400, 32, 20), new THREE.MeshBasicMaterial({ map: paint(2048, 1024, (g) => {
    g.fillStyle = "#050a20"; g.fillRect(0, 0, 2048, 1024);
    for (const [x, y, s, c] of [[500, 300, 420, "rgba(90,60,190,0.30)"], [1400, 700, 520, "rgba(40,110,190,0.24)"], [1100, 250, 300, "rgba(190,70,150,0.20)"]] as const) { const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, c); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - s, y - s, s * 2, s * 2); }
    for (let i = 0; i < 2600; i++) { const b = 150 + r() * 105; g.fillStyle = `rgb(${b},${b},${Math.min(255, b + 30)})`; const d = r() < 0.04 ? 3 : 1.4; g.fillRect(r() * 2048, r() * 1024, d, d); }
  }), side: THREE.BackSide, fog: false }));
  // the planet, with the school town standing on top
  const R = 20;
  const earth = paint(2048, 1024, (g) => {
    g.fillStyle = "#2f7fd8"; g.fillRect(0, 0, 2048, 1024);
    for (let i = 0; i < 90; i++) { const x = r() * 2048, y = 120 + r() * 780; g.fillStyle = r() < 0.7 ? "#62bb52" : "#d8c46a"; for (let k = 0; k < 14; k++) { g.beginPath(); g.arc(x + (r() - 0.5) * 150, y + (r() - 0.5) * 90, 14 + r() * 40, 0, 7); g.fill(); } }
    g.fillStyle = "#62bb52"; g.fillRect(0, 0, 2048, 90);
    g.fillStyle = "rgba(255,255,255,0.75)"; for (let i = 0; i < 70; i++) { const x = r() * 2048, y = 100 + r() * 850; for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 26, y + (r() - 0.5) * 16, 40, 13, 0, 0, 7); g.fill(); } }
  });
  add(scene, new THREE.SphereGeometry(R, 96, 64), std({ map: earth, roughness: 0.75, emissive: "#ffffff", emissiveMap: earth, emissiveIntensity: 0.22 }), 0, 0, 0);
  add(scene, new THREE.SphereGeometry(R * 1.035, 64, 48), new THREE.MeshBasicMaterial({ color: "#7ac0ff", transparent: true, opacity: 0.16, side: THREE.BackSide, blending: THREE.AdditiveBlending, fog: false }), 0, 0, 0);
  const town = (ang: number, lon: number, w: number, hh: number, color: string, roof: string) => {
    const g = new THREE.Group(); g.rotation.set(ang, 0, lon); scene.add(g);
    box(g, flat(color, 0.6, 0.2), w, hh, w, 0, R + hh / 2 - 0.1, 0);
    add(g, new THREE.ConeGeometry(w * 0.8, w * 0.7, 4), flat(roof, 0.6, 0.15), 0, R + hh + w * 0.3, 0).rotation.y = Math.PI / 4;
  };
  town(0, 0, 2.6, 1.8, "#c4603e", "#ecdfc4");
  for (let i = 0; i < 26; i++) town((r() - 0.5) * 0.9, (r() - 0.5) * 0.9, 0.5 + r() * 0.6, 0.5 + r() * 1.2, ["#f4e6c4", "#e2574c", "#3f9fe0", "#ffd23c"][i % 4], "#8a4a32");
  if (p.zero) {
    const zero = new THREE.Group(); scene.add(zero);
    const tube = add(zero, new THREE.TorusGeometry(R * 1.62, 2.5, 28, 140), std({ color: "#ffd23c", emissive: "#ff9a10", emissiveIntensity: 0.75, roughness: 0.25, metalness: 0.4 }), 0, 0, 0);
    tube.scale.set(0.86, 1.18, 1);
    const halo = add(zero, new THREE.TorusGeometry(R * 1.62, 4.4, 20, 140), new THREE.MeshBasicMaterial({ color: "#ffb020", transparent: true, opacity: 0.14, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }), 0, 0, 0);
    halo.scale.set(0.86, 1.18, 1);
  }
};
