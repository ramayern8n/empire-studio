// A city river walk on an overcast day (funny-remix ice cream): a paved walkway (top y = 0, z >= 0) with a black
// curly iron railing on its edge, a stone wall down to the river (surface at RIVER_Y, z 0 to -20; the water effect is
// added by the set registry), a sandy sloped bank across it, then a road with a red truck, trees and glass buildings.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export const RIVER_Y = -3, RAIL_TOP = 2.6;
export type RiverWalkParams = { truck: boolean };
export const RIVER_WALK_DEFAULTS: RiverWalkParams = { truck: true };

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);

const speckle = (base: string, dots: string[], seed: number, n = 5000, size = 4) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < n; i++) { g.fillStyle = dots[Math.floor(r() * dots.length)]; const s = 1 + r() * size; g.fillRect(r() * 512, r() * 512, s, s * (0.6 + r() * 0.6)); }
});
/** staggered blocks with mortar lines */
const blocks = (tones: string[], mortar: string, cols: number, rows: number, seed: number) => paint(512, 512, (g) => {
  const r = rng(seed), w = 512 / cols, h = 512 / rows;
  g.fillStyle = mortar; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < rows; y++) for (let x = -1; x < cols; x++) {
    const ox = (y % 2) * w * 0.5;
    g.fillStyle = tones[Math.floor(r() * tones.length)]; g.fillRect(x * w + ox + 3, y * h + 3, w - 6, h - 6);
    for (let i = 0; i < 90; i++) { g.fillStyle = r() < 0.5 ? "rgba(0,0,0,0.07)" : "rgba(255,255,255,0.09)"; g.fillRect(x * w + ox + 4 + r() * (w - 12), y * h + 4 + r() * (h - 12), 3, 3); }
  }
});
const glassWall = (glass: string[], frame: string, cols: number, rows: number, seed: number) => paint(512, 512, (g) => {
  const r = rng(seed), w = 512 / cols, h = 512 / rows;
  g.fillStyle = frame; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    g.fillStyle = glass[Math.floor(r() * glass.length)]; g.fillRect(x * w + 3, y * h + 4, w - 6, h - 9);
    g.fillStyle = "rgba(255,255,255,0.16)"; g.beginPath(); g.moveTo(x * w + 3, y * h + h - 5); g.lineTo(x * w + w * 0.55, y * h + 4); g.lineTo(x * w + w * 0.8, y * h + 4); g.lineTo(x * w + w * 0.25, y * h + h - 5); g.fill();
  }
});

export const buildRiverWalk = (scene: THREE.Scene, p: RiverWalkParams): void => {
  const r = rng(1212);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o;
  };
  const rep = (t: THREE.Texture, x: number, y: number) => { t.repeat.set(x, y); return t; };

  // walkway: pale pink paving with a stone kerb on the river edge
  const paving = std({ map: rep(blocks(["#c9a99b", "#bf9e92", "#d2b6a8", "#c4a69a"], "#8f7d74", 4, 4, 5), 20, 5), roughness: 0.92 });
  add(new THREE.BoxGeometry(100, 1, 24), paving, 0, -0.5, 12.3, false);
  add(new RoundedBoxGeometry(100, 0.5, 1.1, 2, 0.08), std({ map: rep(speckle("#b9b4aa", ["#a39e94", "#cbc6bd", "#8e897f"], 8), 12, 1), roughness: 0.9 }), 0, -0.2, 0.25);
  add(new THREE.BoxGeometry(100, 7, 0.6), std({ map: rep(blocks(["#8f887c", "#9d968a", "#837c71"], "#5b564e", 4, 4, 9), 14, 1), roughness: 0.95 }), 0, -3.9, -0.1, false);

  // the black iron railing with curls
  const iron = std({ color: "#17171a", metalness: 0.45, roughness: 0.42 });
  const bar = (x0: number, y0: number, x1: number, y1: number, rad = 0.07) => {
    const d = new THREE.Vector3(x1 - x0, y1 - y0, 0), o = add(new THREE.CylinderGeometry(rad, rad, d.length(), 8), iron, (x0 + x1) / 2, (y0 + y1) / 2, 0.25);
    o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  };
  const curl = (cx: number, cy: number, radius: number, flip: number) => {
    const pts = Array.from({ length: 40 }, (_, i) => { const u = i / 39, a = u * Math.PI * 3.2, q = radius * (1 - u * 0.72); return new THREE.Vector3(cx + flip * Math.cos(a) * q, cy + Math.sin(a) * q, 0.25); });
    add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.055, 6), iron, 0, 0, 0);
  };
  const BAY = 3.6;
  for (let i = -12; i <= 12; i++) {
    const x = i * BAY;
    add(new RoundedBoxGeometry(0.24, RAIL_TOP + 0.3, 0.24, 2, 0.05), iron, x, (RAIL_TOP + 0.3) / 2, 0.25);
    add(new THREE.SphereGeometry(0.2, 12, 10), iron, x, RAIL_TOP + 0.45, 0.25);
    curl(x + BAY * 0.27, 1.55, 0.7, 1); curl(x + BAY * 0.73, 1.55, 0.7, -1);
    bar(x + BAY * 0.5, 0.4, x + BAY * 0.5, RAIL_TOP);
    for (const k of [0.27, 0.73]) bar(x + BAY * k + (k < 0.5 ? 0.7 : -0.7), 1.55, x + BAY * k + (k < 0.5 ? 0.7 : -0.7), 0.4, 0.05);
  }
  add(new RoundedBoxGeometry(92, 0.26, 0.42, 2, 0.08), iron, 0, RAIL_TOP + 0.05, 0.25);
  add(new THREE.BoxGeometry(92, 0.14, 0.18), iron, 0, 0.45, 0.25);

  // the far bank: a sandy slope rising from the water, a grass line at its foot, pebbles
  const sand = std({ map: rep(speckle("#c8a878", ["#b8946a", "#d9bd8e", "#a5875f", "#e3cca3"], 14, 7000, 6), 14, 2), roughness: 1 });
  const slope = add(new THREE.BoxGeometry(110, 0.6, 9), sand, 0, -1.45, -22.6, false); slope.rotation.x = Math.atan2(4.6, 7.4);
  add(new THREE.BoxGeometry(110, 3, 6), std({ color: "#5c5a40", roughness: 1 }), 0, -4.8, -21.6, false);
  const tuft = std({ color: "#5f7d34", roughness: 0.9 });
  for (let i = 0; i < 260; i++) { const o = add(new THREE.ConeGeometry(0.1 + r() * 0.14, 0.35 + r() * 0.55, 5), tuft, -40 + r() * 80, -2.75, -19.2 - r() * 0.8, false); o.rotation.z = (r() - 0.5) * 0.7; }
  const stone = std({ color: "#b7a893", roughness: 0.95 });
  for (let i = 0; i < 140; i++) { const u = r(), o = add(new THREE.DodecahedronGeometry(0.1 + r() * 0.22), stone, -30 + r() * 60, -2.6 + u * 3.8, -19.8 - u * 5.6, false); o.rotation.set(r() * 3, r() * 3, 0); o.scale.y = 0.55; }

  // two courses of darker stone across the slope, bushes along the top
  const course = std({ color: "#9c8562", roughness: 1 });
  for (const u of [0.34, 0.7]) for (let x = -40; x < 40; x += 1.9) {
    const o = add(new RoundedBoxGeometry(1.7 + r() * 0.2, 0.22, 0.45, 2, 0.08), course, x, -2.55 + u * 3.9, -19.9 - u * 5.7, false); o.rotation.x = Math.atan2(4.6, 7.4);
  }
  const bush = ["#557a34", "#6b9040", "#45662c"].map((c) => std({ color: c, roughness: 0.9, flatShading: true }));
  for (let i = 0; i < 70; i++) { const o = add(new THREE.IcosahedronGeometry(0.25 + r() * 0.4, 1), bush[i % 3], -34 + r() * 68, 1.35 + r() * 0.2, -25.2 - r() * 0.5, false); o.scale.y = 0.7; }
  const pole = std({ color: "#3a3c42", metalness: 0.4, roughness: 0.5 });
  for (const x of [-23, -12.5, 10.5, 24]) {
    add(new THREE.CylinderGeometry(0.12, 0.16, 8, 8), pole, x, 5.2, -33.4, false);
    add(new THREE.SphereGeometry(0.35, 12, 8), std({ color: "#fff4d8", emissive: "#6a5a30" }), x, 9.3, -33.4, false);
  }

  // behind the walkway (seen from the river): a hedge, a row of trees and pale buildings
  const hedge = std({ color: "#4e7632", roughness: 0.95, flatShading: true });
  for (let x = -34; x < 34; x += 1.3) { const o = add(new THREE.IcosahedronGeometry(0.8 + r() * 0.3, 1), hedge, x, 0.5, 17 + r() * 0.5, false); o.scale.y = 0.8; }
  for (const [x, s] of [[-24, 1.1], [-15, 1.25], [-5, 1.0], [6, 1.2], [15, 0.95], [25, 1.15]] as const) {
    add(new THREE.CylinderGeometry(0.25 * s, 0.4 * s, 4.5 * s, 8), std({ color: "#6b4b32", roughness: 0.95 }), x, 2.25 * s, 20, false);
    for (let i = 0; i < 9; i++) add(new THREE.IcosahedronGeometry((0.9 + r() * 0.8) * s, 1), hedge, x + (r() - 0.5) * 2.6 * s, (4.4 + r() * 3.2) * s, 20 + (r() - 0.5) * 2, false);
  }
  const house = std({ map: rep(glassWall(["#5f7590", "#7087a0", "#52677e"], "#eadfce", 7, 7, 41), 2, 1.5), roughness: 0.55 });
  for (const [x, w, h] of [[-27, 20, 17], [-3, 22, 22], [23, 20, 15]] as const) add(new THREE.BoxGeometry(w, h, 5), house, x, h / 2, 32, false);
  add(new THREE.BoxGeometry(110, 0.4, 16), std({ color: "#9d938a", roughness: 1 }), 0, -0.3, 30, false);

  // the road across, its kerb and a white fence
  add(new THREE.BoxGeometry(120, 0.6, 9), std({ color: "#6d6c70", roughness: 0.95 }), 0, 0.9, -30, false);
  add(new THREE.BoxGeometry(120, 0.5, 0.6), std({ color: "#d8d2c6", roughness: 0.9 }), 0, 1.35, -25.7, false);
  const white = std({ color: "#e8e8ea", roughness: 0.6 });
  for (let i = -40; i <= 40; i++) add(new THREE.BoxGeometry(0.14, 1.5, 0.14), white, i * 0.9, 2.1, -34.4, false);
  add(new THREE.BoxGeometry(74, 0.14, 0.14), white, 0, 2.7, -34.4, false);

  // red truck on the road
  if (p.truck) {
    const red = std({ color: "#b02420", roughness: 0.4 }), dark = std({ color: "#1a1a1e", roughness: 0.6 }), pane = std({ color: "#8fb4c8", roughness: 0.15, metalness: 0.3 });
    const x = -8, z = -29.5;
    add(new RoundedBoxGeometry(2.8, 2.9, 2.6, 2, 0.35), red, x + 3.3, 3.2, z);
    add(new THREE.BoxGeometry(1.5, 1.05, 2.66), pane, x + 3.7, 3.85, z);
    add(new RoundedBoxGeometry(5.2, 1.5, 2.6, 2, 0.12), red, x - 0.9, 2.55, z);
    add(new THREE.BoxGeometry(5.0, 0.2, 2.4), dark, x - 0.9, 3.35, z);
    for (const dx of [-2.5, -0.4, 3.4]) add(new THREE.CylinderGeometry(0.7, 0.7, 2.9, 18), dark, x + dx, 1.9, z).rotation.x = Math.PI / 2;
  }

  // trees: trunks with clumps of leaves
  const trunk = std({ color: "#6b4b32", roughness: 0.95 });
  const leaves = ["#4f7a32", "#5f8c3a", "#3f6a30", "#6f9a44"].map((c) => std({ color: c, roughness: 0.85, flatShading: true }));
  for (const [x, z, s] of [[-19, -35, 1.25], [-13, -37, 1.1], [-3.5, -36, 0.9], [13, -35, 1.0], [20, -36, 1.3], [-27, -33, 1.0], [27, -34, 1.1]] as const) {
    add(new THREE.CylinderGeometry(0.25 * s, 0.4 * s, 4.5 * s, 8), trunk, x, 1.2 + 2.25 * s, z);
    for (let i = 0; i < 9; i++) add(new THREE.IcosahedronGeometry((0.9 + r() * 0.8) * s, 1), leaves[i % 4], x + (r() - 0.5) * 2.6 * s, 1.2 + (4.4 + r() * 3.2) * s, z + (r() - 0.5) * 2 * s);
  }
  // pointed dark conifers
  for (const x of [-9.5, -7.6, 17]) { add(new THREE.ConeGeometry(1.1, 8, 9), leaves[2], x, 5.6, -37); }

  // buildings: green glass with white columns, and a white block with windows
  const green = std({ map: rep(glassWall(["#2f7a64", "#3b8c72", "#27685a", "#4a9c80"], "#cfd8d4", 8, 8, 31), 2, 2), roughness: 0.2, metalness: 0.25, emissive: "#0c2a22", emissiveIntensity: 0.6 });
  add(new THREE.BoxGeometry(26, 24, 6), green, 3, 13, -46, false);
  for (const x of [-7, 0.5, 9]) add(new THREE.BoxGeometry(1.1, 24, 0.8), white, x, 13, -42.7, false);
  add(new THREE.BoxGeometry(28, 1.2, 7), white, 3, 25.6, -46, false);
  const plain = std({ map: rep(glassWall(["#48607a", "#5a728c", "#3c5268"], "#e4e2de", 6, 6, 33), 1.4, 1.6), roughness: 0.5 });
  add(new THREE.BoxGeometry(18, 19, 6), plain, 27, 10.5, -44, false);
  add(new THREE.BoxGeometry(19, 0.9, 7), std({ color: "#2f5fae", roughness: 0.6 }), 27, 14, -44, false);
  add(new THREE.BoxGeometry(20, 15, 6), plain, -26, 8.5, -48, false);
};
