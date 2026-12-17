// Shoe shop lounge (funny-remix balloon): red armchairs on black plinths, light plank floor, wooden counter on the
// left, black slat wall with lit shelves of white sneakers, hanging white lamps (they swing when bumped), dark tiled
// ceiling. The hero armchair stands at the origin; the camera side is +z. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";

export type ShopLoungeParams = {
  ceiling: boolean; lamps: boolean; extras: boolean;
  /** yaw of the armchairs in degrees (0 faces +z) */
  chairYaw: number;
  /** lamps that get hit: lamp index (see LAMPS), local frame, strength in degrees */
  bumps: [number, number, number][];
};
export const SHOP_LOUNGE_DEFAULTS: ShopLoungeParams = { ceiling: true, lamps: true, extras: true, chairYaw: -55, bumps: [] };
/** top of the armchair cushion: put a sitting actor at this y */
export const SEAT = 1.6;
export const CEILING = 14.5;
/** x, shade height, z of every hanging lamp; 0-2 hang over the hero chair */
export const LAMPS: [number, number, number][] = [
  [-2.8, 10.4, -2.3], [0.6, 11.4, -2.6], [3.8, 10.8, -2.3],
  [-6.5, 11.2, -6], [-7.4, 10.8, -6.5], [4, 11.4, -6.5], [8.5, 10.8, -5], [-10, 11, -2], [10.5, 11.8, 4], [-10.5, 11.5, 5],
];

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8, metalness = 0) => std({ color, roughness, metalness });
const glow = (color: string, emissive: string, k = 1) => std({ color, emissive, emissiveIntensity: k, roughness: 0.5 });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.2, cast = true) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 3, r), mat, x, y, z, cast);
const bar = (p: THREE.Object3D, mat: THREE.Material, a: [number, number, number], b: [number, number, number], r: number, cast = true) => {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), d = vb.clone().sub(va);
  const m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 10), mat, 0, 0, 0, cast);
  m.position.copy(va).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
};
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };

const planks = () => paint(1024, 1024, (g) => {
  const r = rng(601), N = 12, w = 1024 / N;
  for (let i = 0; i < N; i++) {
    let y = -r() * 400;
    while (y < 1024) {
      const len = 260 + r() * 420;
      g.fillStyle = ["#d3b08a", "#c9a47c", "#dcbc96", "#c29c74", "#d8b690"][Math.floor(r() * 5)];
      g.fillRect(i * w, y, w, len);
      g.strokeStyle = "rgba(120,80,45,0.28)";
      for (let k = 0; k < 9; k++) { const x = i * w + r() * w; g.lineWidth = 0.6 + r() * 2; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + r() * 10 - 5, y + len / 3, x + r() * 10 - 5, y + len * 0.66, x + r() * 6 - 3, y + len); g.stroke(); }
      g.fillStyle = "rgba(80,50,25,0.55)"; g.fillRect(i * w, y, w, 2.5);
      y += len;
    }
    g.fillStyle = "rgba(80,50,25,0.45)"; g.fillRect(i * w, 0, 2, 1024);
  }
}, 4, 4);

const wood = (seed: number) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = "#b98452"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 190; i++) { const y = r() * 512; g.strokeStyle = r() < 0.5 ? "#8a5a30" : "#d3a06a"; g.globalAlpha = 0.2 + r() * 0.45; g.lineWidth = 1 + r() * 3; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(170, y + r() * 16 - 8, 340, y + r() * 16 - 8, 512, y); g.stroke(); }
  g.globalAlpha = 1;
});

const slats = () => paint(512, 512, (g) => {
  g.fillStyle = "#1c1a20"; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { g.fillStyle = "#26232c"; g.fillRect(x + 4, 0, 52, 512); g.fillStyle = "#34303c"; g.fillRect(x + 4, 0, 4, 512); g.fillStyle = "#0d0c10"; g.fillRect(x + 56, 0, 8, 512); }
}, 9, 1);

const leather = () => paint(512, 512, (g) => {
  const r = rng(602);
  g.fillStyle = "#b8242c"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,150,140,0.10)" : "rgba(60,0,6,0.16)"; g.beginPath(); g.arc(r() * 512, r() * 512, 0.8 + r() * 2.2, 0, 7); g.fill(); }
});

/** one armchair, seat top at SEAT, facing +z */
const armchair = (p: THREE.Object3D, red: THREE.Material, x: number, z: number) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g);
  const black = flat("#1d1b20", 0.55), chrome = flat("#c4c8d2", 0.25, 0.8), piping = flat("#7c141c", 0.5);
  soft(g, black, 3.5, 1.05, 2.9, 0, 0.58, -0.05, 0.1);
  box(g, chrome, 3.56, 0.12, 2.96, 0, 0.1, -0.05);
  soft(g, red, 2.6, 0.55, 2.5, 0, SEAT - 0.275, 0.1, 0.2);                 // seat cushion
  bar(g, piping, [-1.22, SEAT - 0.06, 1.3], [1.22, SEAT - 0.06, 1.3], 0.05);
  const back = new THREE.Group(); back.position.set(0, SEAT - 0.3, -1.25); back.rotation.x = -0.14; g.add(back);
  soft(back, black, 3.3, 2.5, 0.3, 0, 1.2, -0.28, 0.1);
  soft(back, red, 2.7, 2.5, 0.6, 0, 1.45, 0.08, 0.26);
  for (const y of [0.95, 1.9]) bar(back, piping, [-1.2, y, 0.39], [1.2, y, 0.39], 0.035);
  for (const s of [-1, 1]) {
    soft(g, black, 0.5, 1.2, 2.7, s * 1.55, 1.5, -0.05, 0.1);
    soft(g, red, 0.62, 0.42, 2.75, s * 1.55, 2.28, -0.02, 0.18);            // arm pad
    mesh(g, new THREE.CylinderGeometry(0.07, 0.07, 0.3, 10), chrome, s * 1.55, 0.2, 1.3);
  }
};

const STRIPES = ["#d8383e", "#2f6fd0", "#e8a020", "#2c2a32", "#2c9a62"];
const sneaker = (k = 0) => {
  const g = new THREE.Group();
  const white = glow("#f4f2ee", "#8c8a86", 0.55), sole = glow("#d8d4cc", "#6c6862", 0.4);
  soft(g, sole, 1.0, 0.14, 0.42, 0, 0.07, 0, 0.06, false);
  soft(g, white, 0.56, 0.28, 0.38, 0.2, 0.26, 0, 0.11, false);
  soft(g, white, 0.55, 0.46, 0.38, -0.2, 0.35, 0, 0.14, false);
  const c = flat(STRIPES[k % STRIPES.length], 0.5);
  for (const z of [-0.2, 0.2]) box(g, c, 0.55, 0.09, 0.03, 0.02, 0.24, z, false).rotation.z = -0.18;
  box(g, c, 0.1, 0.22, 0.3, -0.45, 0.47, 0, false);
  return g;
};

const shoeWall = (scene: THREE.Object3D) => {
  const wall = std({ map: slats(), roughness: 0.75 });
  box(scene, wall, 40, 16, 0.6, 0, 8, -11.5, false);
  const shelf = flat("#2e2a34", 0.45, 0.3), strip = glow("#fff6e2", "#ffe4b0", 1.2), r = rng(603);
  const accent = ["#d8383e", "#e8a020", "#3a7ad8", "#f4f2ee"];
  for (const y of [3.4, 5.6, 7.8, 10]) {
    box(scene, shelf, 27, 0.18, 1.1, -1, y, -10.7, false);
    box(scene, strip, 27, 0.07, 0.07, -1, y - 0.13, -10.18, false);
    for (let x = -13.6; x <= 11.6; x += 1.5 + r() * 0.35) {
      if (r() < 0.12) { const c = accent[Math.floor(r() * accent.length)]; soft(scene, flat(c, 0.5), 0.9, 0.55, 0.6, x, y + 0.37, -10.7, 0.06, false); box(scene, flat("#f4f2ee"), 0.94, 0.1, 0.64, x, y + 0.66, -10.7, false); continue; }
      const s = sneaker(Math.floor(r() * 5)); s.scale.setScalar(1.12); s.position.set(x, y + 0.09, -10.6); s.rotation.y = -0.35 + r() * 0.25; if (r() < 0.5) s.rotation.y += Math.PI; scene.add(s);
    }
  }
  box(scene, flat("#48424e", 0.5), 40, 0.5, 0.2, 0, 0.25, -11.12, false);                 // skirting
  // the shop sign above the shelves
  const sign = paint(1024, 192, (g) => { g.clearRect(0, 0, 1024, 192); g.font = "bold 130px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#fff4d8"; g.fillText("SNEAKERS", 512, 100); });
  mesh(scene, new THREE.PlaneGeometry(10, 1.9), new THREE.MeshBasicMaterial({ map: sign, transparent: true }), -1, 12, -11.15, false);
};

const sides = (scene: THREE.Object3D) => {
  const wall = std({ map: slats(), roughness: 0.8 });
  for (const s of [-1, 1]) { const w = box(scene, wall, 0.6, 16, 34, s * 18, 8, 5, false); w.receiveShadow = true; }
  box(scene, wall, 40, 16, 0.6, 0, 8, 24, false);
  // framed posters and mirrors on the side walls
  const frame = flat("#b8bcc6", 0.3, 0.7), glass = std({ color: "#8fa4b8", roughness: 0.08, metalness: 0.9 });
  const poster = (bg: string, fg: string, word: string) => paint(256, 384, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 256, 384); g.fillStyle = fg; g.beginPath(); g.arc(128, 160, 90, 0, 7); g.fill();
    g.fillStyle = "#ffffff"; g.font = "bold 58px Arial"; g.textAlign = "center"; g.fillText(word, 128, 320);
  });
  for (const [s, z, bg, fg, word] of [[-1, -4, "#c8342c", "#f0c030", "RUN"], [-1, 8, "#2a5a9c", "#7ac0e8", "JUMP"], [1, -3, "#d88a20", "#c8342c", "NEW"], [1, 9, "#2c7a54", "#d8d060", "SALE"]] as const) {
    const g = new THREE.Group(); g.position.set(s * 17.6, 6.4, z); g.rotation.y = -s * Math.PI / 2; scene.add(g);
    box(g, frame, 4.3, 6.3, 0.15, 0, 0, 0, false);
    mesh(g, new THREE.PlaneGeometry(4, 6), std({ map: poster(bg, fg, word), roughness: 0.7 }), 0, 0, 0.09, false);
  }
  for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 17.6, 4.6, 16); g.rotation.y = -s * Math.PI / 2; scene.add(g); box(g, frame, 3.2, 8.4, 0.15, 0, 0, 0, false); box(g, glass, 2.9, 8.1, 0.1, 0, 0, 0.09, false); }
};

const counter = (scene: THREE.Object3D) => {
  const g = new THREE.Group(); g.position.set(-8.6, 0, -2.4); g.rotation.y = 0.5; scene.add(g);
  const body = std({ map: wood(604), roughness: 0.6 }), top = flat("#2a262e", 0.35, 0.2), chrome = flat("#c4c8d2", 0.25, 0.8), black = flat("#17161a", 0.5);
  box(g, body, 5.4, 4.2, 2.2, 0, 2.1, 0);
  box(g, top, 5.8, 0.28, 2.6, 0, 4.34, 0);
  box(g, chrome, 5.45, 0.1, 2.25, 0, 0.3, 0);
  for (const x of [-1.8, 0, 1.8]) box(g, flat("#8a5a30"), 0.08, 3.6, 0.06, x, 2.2, 1.12);
  const screen = paint(256, 192, (c) => { c.fillStyle = "#2a6ad8"; c.fillRect(0, 0, 256, 192); c.fillStyle = "#e8f0ff"; for (let i = 0; i < 6; i++) c.fillRect(20, 24 + i * 26, 100 + ((i * 53) % 110), 12); });
  const mon = new THREE.Group(); mon.position.set(-1.2, 4.48, 0); mon.rotation.y = 0.35; g.add(mon);
  box(mon, black, 0.7, 0.1, 0.5, 0, 0.05, 0); box(mon, black, 0.16, 0.7, 0.16, 0, 0.45, 0); box(mon, black, 1.9, 1.3, 0.16, 0, 1.35, 0);
  mesh(mon, new THREE.PlaneGeometry(1.74, 1.14), new THREE.MeshBasicMaterial({ map: screen }), 0, 1.35, 0.09, false);
  box(g, black, 0.9, 0.5, 0.8, 0.8, 4.73, 0.2); box(g, chrome, 0.6, 0.12, 0.3, 0.8, 5.03, 0.4);   // card reader
  const bag = flat("#e8d8c0", 0.8);
  soft(g, bag, 1, 1.2, 0.7, 2.1, 5.06, 0, 0.08);
  mesh(g, new THREE.TorusGeometry(0.28, 0.04, 6, 16, Math.PI), flat("#8a5a30"), 2.1, 5.66, 0);
};

const furniture = (scene: THREE.Object3D) => {
  // chrome shoe rack to the right of the chairs
  const chrome = flat("#b8bcc8", 0.25, 0.85), black = flat("#222026", 0.6), r = rng(605);
  const rack = new THREE.Group(); rack.position.set(6.6, 0, -2.2); rack.rotation.y = -0.45; scene.add(rack);
  for (const x of [-1.8, 1.8]) for (const z of [-0.6, 0.6]) bar(rack, chrome, [x, 0, z], [x, 4.6, z], 0.09);
  for (const y of [0.9, 2.4, 3.9]) {
    box(rack, black, 3.7, 0.1, 1.3, 0, y, 0);
    bar(rack, chrome, [-1.8, y + 0.35, 0.6], [1.8, y + 0.35, 0.6], 0.06);
    for (const x of [-1.1, 0.2, 1.3]) { const s = sneaker(); s.position.set(x, y + 0.05, 0); s.rotation.y = -0.6 + r() * 0.3; rack.add(s); }
  }
  // display island with a stack of boxes
  const island = new THREE.Group(); island.position.set(9.5, 0, -7.5); scene.add(island);
  mesh(island, new THREE.CylinderGeometry(2.2, 2.4, 1.5, 28), std({ map: wood(606), roughness: 0.6 }), 0, 0.75, 0);
  mesh(island, new THREE.CylinderGeometry(2.35, 2.35, 0.18, 28), flat("#e8e4dc", 0.4), 0, 1.58, 0);
  for (const [x, y, z, c] of [[-0.6, 2.05, 0, "#d8383e"], [-0.5, 2.75, 0.1, "#2a2630"], [0.8, 2.05, -0.3, "#e8a020"]] as const) { soft(island, flat(c, 0.55), 1.4, 0.68, 0.9, x, y, z, 0.05); box(island, flat("#f0ece4"), 1.45, 0.14, 0.95, x, y + 0.36, z); }
  const s1 = sneaker(); s1.scale.setScalar(1.4); s1.position.set(0.7, 2.46, 0.3); s1.rotation.y = 0.5; island.add(s1);
  // boxes and one tried-on pair on the floor by the chair
  const floor = new THREE.Group(); floor.position.set(3.6, 0, 3.4); floor.rotation.y = -0.5; scene.add(floor);
  soft(floor, flat("#e8682c", 0.6), 1.7, 0.75, 1.1, 0, 0.38, 0, 0.05); box(floor, flat("#f4f0e8"), 1.76, 0.14, 1.16, 0, 0.8, 0);
  box(floor, flat("#e8682c", 0.6), 1.76, 0.2, 1.16, 2.0, 0.1, 0.4).rotation.y = 0.5;
  for (const [x, z, a] of [[-1.5, 0.5, 0.4], [-1.2, -0.5, 0.7]] as const) { const s = sneaker(); s.position.set(x, 0, z); s.rotation.y = a; floor.add(s); }
  // a round try-on stool with a shoe horn
  const stool = new THREE.Group(); stool.position.set(-4.4, 0, 2.4); scene.add(stool);
  soft(stool, flat("#1d1b20", 0.55), 1.5, 0.35, 1.5, 0, 1.05, 0, 0.15);
  soft(stool, flat("#b8242c", 0.45), 1.35, 0.3, 1.35, 0, 1.3, 0, 0.14);
  for (const x of [-0.55, 0.55]) for (const z of [-0.55, 0.55]) bar(stool, chrome, [x, 0, z], [x * 0.85, 0.9, z * 0.85], 0.08);
  bar(stool, chrome, [-0.5, 1.5, 0.1], [0.55, 1.5, -0.25], 0.06);
  // potted plant in the back corner
  const plant = new THREE.Group(); plant.position.set(-12.5, 0, -8.5); scene.add(plant);
  mesh(plant, new THREE.CylinderGeometry(1, 0.75, 1.8, 18), flat("#e8e4dc", 0.4), 0, 0.9, 0);
  const leaf = flat("#3c7a3e", 0.8);
  for (let i = 0; i < 26; i++) { const a = r() * 6.3, h = 2 + r() * 3.4, R = 0.3 + r() * 1.3; const l = mesh(plant, new THREE.SphereGeometry(0.7, 10, 8), leaf, Math.cos(a) * R, h, Math.sin(a) * R); l.scale.set(1, 0.28, 0.5); l.rotation.set(r() - 0.5, -a, 0.5 - r() * 1); }
  bar(plant, flat("#5a3c26"), [0, 1.5, 0], [0, 4.4, 0], 0.14);
  // a second pair of armchairs further off
  const red = std({ map: leather(), roughness: 0.45 });
  for (const [x, z, a] of [[12, 3, -1.4], [-12.5, 7, 1.3]] as const) { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = a; scene.add(g); armchair(g, red, 0, 0); }
};

const ceiling = (scene: THREE.Object3D) => {
  const tiles = paint(512, 512, (g) => {
    g.fillStyle = "#2a2632"; g.fillRect(0, 0, 512, 512);
    g.fillStyle = "#6a6474"; g.fillRect(10, 10, 492, 492);
    const r = rng(607); for (let i = 0; i < 2400; i++) { g.fillStyle = "rgba(20,18,26,0.35)"; g.fillRect(r() * 512, r() * 512, 3, 3); }
  }, 9, 9);
  const c = mesh(scene, new THREE.PlaneGeometry(40, 40), std({ map: tiles, roughness: 0.9, emissive: "#242030" }), 0, CEILING, 4, false);
  c.rotation.x = Math.PI / 2; c.receiveShadow = false;
  const can = glow("#fff8e8", "#ffe8c0", 1.4), rim = flat("#c4c8d2", 0.3, 0.8);
  for (let x = -12; x <= 12; x += 6) for (let z = -8; z <= 16; z += 8) {
    mesh(scene, new THREE.CylinderGeometry(0.55, 0.55, 0.08, 20), can, x + 1.5, CEILING - 0.05, z + 2, false);
    mesh(scene, new THREE.TorusGeometry(0.6, 0.08, 6, 24), rim, x + 1.5, CEILING - 0.08, z + 2, false).rotation.x = Math.PI / 2;
  }
  for (const x of [-7.5, 7.5]) box(scene, flat("#26232c", 0.7), 1.2, 0.8, 36, x, CEILING - 0.4, 4, false);   // beams
};

const lamps = (scene: THREE.Object3D, bumps: ShopLoungeParams["bumps"]): Vfx => {
  const shade = std({ color: "#f4f0e8", roughness: 0.35, side: THREE.DoubleSide, emissive: "#57503f" });
  const bulb = glow("#fff8e0", "#ffdc98", 0.9), cord = flat("#101014", 0.6);
  const root = new THREE.Group(); scene.add(root);
  const hung = LAMPS.map(([x, y, z]) => {
    const g = new THREE.Group(); g.position.set(x, CEILING, z); root.add(g);
    const L = CEILING - y;
    bar(g, cord, [0, 0, 0], [0, -L + 0.5, 0], 0.035, false);
    mesh(g, new THREE.CylinderGeometry(0.22, 0.22, 0.35, 14), flat("#c4c8d2", 0.3, 0.8), 0, -L + 0.55, 0, false);
    mesh(g, new THREE.CylinderGeometry(0.22, 0.85, 0.9, 24, 1, true), shade, 0, -L, 0, false);
    mesh(g, new THREE.TorusGeometry(0.85, 0.045, 8, 28), flat("#c4c8d2", 0.3, 0.8), 0, -L - 0.45, 0, false).rotation.x = Math.PI / 2;
    mesh(g, new THREE.SphereGeometry(0.34, 16, 12), bulb, 0, -L - 0.3, 0, false);
    return g;
  });
  return {
    object: root,
    update: (f: number) => {
      hung.forEach((g, i) => {
        let a = 0;
        for (const [who, at, k] of bumps) if (who === i && f >= at) a += k * Math.sin((f - at) * 0.36) * Math.exp(-(f - at) / 34);
        g.rotation.z = THREE.MathUtils.degToRad(a); g.rotation.x = THREE.MathUtils.degToRad(a * 0.35);
      });
    },
  };
};

export const buildShopLounge = (scene: THREE.Scene, p: ShopLoungeParams): Vfx[] => {
  const floor = mesh(scene, new THREE.PlaneGeometry(40, 40), std({ map: planks(), roughness: 0.42 }), 0, 0, 4, false);
  floor.rotation.x = -Math.PI / 2;
  shoeWall(scene);
  sides(scene);
  counter(scene);
  const red = std({ map: leather(), roughness: 0.42 });
  const pair = new THREE.Group(); pair.rotation.y = THREE.MathUtils.degToRad(p.chairYaw); scene.add(pair);
  armchair(pair, red, 0, 0);
  armchair(pair, red, 3.75, 0);
  if (p.extras) furniture(scene);
  if (p.ceiling) ceiling(scene);
  for (const [x, y, z, k] of [[3, 8, 10, 38], [-6, 8, -6, 30]] as const) { const l = new THREE.PointLight("#ffd8a0", k, 26, 1.8); l.position.set(x, y, z); scene.add(l); }
  return p.lamps ? [lamps(scene, p.bumps)] : [];
};
