// funny-milk-bag: a bright snack bar like the one in the real clip: polished grey tiles, light wood tables, orange
// chairs with a curved back, a serving counter with menu boards, big windows on the street. Floor y = 0, the hero table
// is at the origin (top y = TABLE_Y), Brian sits behind it (negative z) facing +z. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";

export const TABLE_Y = 2.45, CHAIR_Y = 1.5, SEAT_Z = -2.35;
export type SnackBarParams = { /** chairs that stand round the hero table (false when they float away) */ chairs: boolean; /** other tables and chairs */ tables: boolean; /** the hero table itself (false when it sails as `raftTable`) */ hero: boolean };
export const SNACK_BAR_DEFAULTS: SnackBarParams = { chairs: true, tables: true, hero: true };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.7, metalness = 0, glow = 0.06) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };
export const woodTexture = (base: string, line: string, seed: number, rx = 1, ry = 1) => paint(1024, 1024, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 190; i++) {
    const y = r() * 1024, a = r() * 6.28;
    g.strokeStyle = line; g.globalAlpha = 0.1 + r() * 0.3; g.lineWidth = 1 + r() * 5; g.beginPath();
    for (let x = 0; x <= 1024; x += 32) { const yy = y + Math.sin(x * 0.006 + a) * 14 + Math.sin(x * 0.021 + a * 3) * 3; if (x) g.lineTo(x, yy); else g.moveTo(x, yy); }
    g.stroke();
  }
  g.globalAlpha = 1;
}, rx, ry);

const solid = (geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, parent: THREE.Object3D, cast = true) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o;
};
const soft = (w: number, h: number, d: number, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, parent: THREE.Object3D, rad = 0.08) => solid(new RoundedBoxGeometry(w, h, d, 4, rad), m, x, y, z, parent);
const rod = (a: THREE.Vector3, b: THREE.Vector3, r: number, m: THREE.Material, parent: THREE.Object3D) => {
  const o = solid(new THREE.CylinderGeometry(r, r, a.distanceTo(b), 12), m, 0, 0, 0, parent);
  o.position.copy(a).lerp(b, 0.5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  return o;
};

/** an orange chair: seat top at CHAIR_Y, the back toward -z (the sitter faces +z) */
export const makeChair = () => {
  const g = new THREE.Group(), v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const wood = std({ map: woodTexture("#c88f52", "#7a4a22", 611), roughness: 0.45, emissive: "#3a2008", emissiveIntensity: 0.25 });
  const orange = flat("#f06a1e", 0.55, 0, 0.14), seam = flat("#c84e10", 0.6);
  soft(2.1, 0.2, 2.0, wood, 0, CHAIR_Y - 0.26, 0, g);
  soft(1.96, 0.26, 1.86, orange, 0, CHAIR_Y - 0.1, 0.02, g, 0.12);
  soft(1.98, 0.035, 1.88, seam, 0, CHAIR_Y - 0.12, 0.02, g, 0.015);
  for (const x of [-0.88, 0.88]) {
    rod(v(x * 1.1, 0, 0.92), v(x, CHAIR_Y - 0.3, 0.82), 0.11, wood, g);
    rod(v(x * 1.1, 0, -1.02), v(x, CHAIR_Y - 0.3, -0.85), 0.11, wood, g);
    rod(v(x, CHAIR_Y - 0.3, -0.85), v(x * 1.06, CHAIR_Y + 2.05, -1.12), 0.11, wood, g);
    rod(v(x * 1.14, CHAIR_Y - 0.2, 0.55), v(x * 1.16, CHAIR_Y + 0.7, 0.45), 0.08, wood, g);
  }
  // the curved back and the arms, one bent bar each
  const bend = (pts: THREE.Vector3[], r: number, m: THREE.Material) => solid(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, r, 10), m, 0, 0, 0, g);
  bend([v(-1.14, CHAIR_Y + 0.72, 0.5), v(-1.12, CHAIR_Y + 0.82, -0.3), v(-0.93, CHAIR_Y + 1.05, -1.0), v(0, CHAIR_Y + 1.12, -1.26), v(0.93, CHAIR_Y + 1.05, -1.0), v(1.12, CHAIR_Y + 0.82, -0.3), v(1.14, CHAIR_Y + 0.72, 0.5)], 0.13, wood);
  const pad = soft(1.7, 0.72, 0.2, orange, 0, CHAIR_Y + 1.72, -1.14, g, 0.1); pad.rotation.x = -0.1;
  bend([v(-0.95, CHAIR_Y + 2.02, -1.1), v(0, CHAIR_Y + 2.2, -1.24), v(0.95, CHAIR_Y + 2.02, -1.1)], 0.1, wood);
  return g;
};

export const makeTable = (w: number, d: number, seed: number) => {
  const g = new THREE.Group();
  const top = std({ map: woodTexture("#e6bd76", "#a8742e", seed, 1, 1), roughness: 0.3, emissive: "#3a2604", emissiveIntensity: 0.25 });
  soft(w, 0.24, d, top, 0, TABLE_Y - 0.12, 0, g, 0.07);
  soft(w - 0.02, 0.1, d - 0.02, flat("#9a6a30", 0.45), 0, TABLE_Y - 0.28, 0, g, 0.03);
  const steel = flat("#3c3e46", 0.3, 0.7, 0);
  solid(new THREE.CylinderGeometry(0.22, 0.26, TABLE_Y - 0.4, 24), steel, 0, (TABLE_Y - 0.4) / 2 + 0.08, 0, g);
  solid(new THREE.CylinderGeometry(0.95, 1.1, 0.14, 40), steel, 0, 0.07, 0, g);
  return g;
};

export const buildSnackBar = (scene: THREE.Object3D, p: SnackBarParams): Vfx[] => {
  const r = rng(612);

  // ---------------- floor: big polished grey tiles with lamp glints
  const tiles = paint(1024, 1024, (g) => {
    const q = rng(613);
    g.fillStyle = "#8f9096"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 9000; i++) { g.fillStyle = q() < 0.5 ? "rgba(255,255,255,0.09)" : "rgba(30,30,40,0.09)"; const s = 1 + q() * 5; g.fillRect(q() * 1024, q() * 1024, s, s); }
    g.strokeStyle = "#6a6b72"; g.lineWidth = 5;
    for (let i = 0; i <= 2; i++) { g.strokeRect(0, i * 512, 1024, 1); g.strokeRect(i * 512, 0, 1, 1024); }
    for (const [x, y] of [[260, 250], [770, 760]]) { const gr = g.createRadialGradient(x, y, 0, x, y, 90); gr.addColorStop(0, "rgba(255,252,238,0.55)"); gr.addColorStop(1, "rgba(255,252,238,0)"); g.fillStyle = gr; g.fillRect(x - 90, y - 90, 180, 180); }
  }, 8, 8);
  const floor = solid(new THREE.PlaneGeometry(64, 64), std({ map: tiles, roughness: 0.22, metalness: 0.08 }), 0, 0, 0, scene, false);
  floor.rotation.x = -Math.PI / 2;

  // ---------------- back wall, wainscot, windows, side walls
  const plaster = std({ map: paint(512, 512, (g) => {
    const q = rng(614);
    g.fillStyle = "#f3e3c6"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 2600; i++) { g.fillStyle = q() < 0.5 ? "rgba(255,255,255,0.2)" : "rgba(170,120,60,0.1)"; g.fillRect(q() * 512, q() * 512, 3, 3); }
  }, 6, 3), roughness: 0.95 });
  const BZ = -16;
  solid(new THREE.PlaneGeometry(56, 36), plaster, 0, 18, BZ, scene, false);
  for (const s of [-1, 1]) { const w = solid(new THREE.PlaneGeometry(44, 36), plaster, s * 20, 18, BZ + 22, scene, false); w.rotation.y = -s * Math.PI / 2; }
  const panel = std({ map: woodTexture("#c4884a", "#7a4a1e", 615, 6, 1), roughness: 0.5 });
  soft(48, 2.6, 0.3, panel, 0, 1.3, BZ + 0.15, scene, 0.04);
  soft(48, 0.22, 0.42, flat("#fff6e4", 0.5), 0, 2.7, BZ + 0.2, scene, 0.04);
  for (let x = -22; x <= 22; x += 2.2) soft(0.14, 2.3, 0.12, flat("#a8702e", 0.5), x, 1.3, BZ + 0.34, scene, 0.02);
  // two windows with a sunny street behind them
  const street = paint(512, 420, (g) => {
    const q = rng(616), sky = g.createLinearGradient(0, 0, 0, 260); sky.addColorStop(0, "#7ec4ff"); sky.addColorStop(1, "#d9f0ff"); g.fillStyle = sky; g.fillRect(0, 0, 512, 420);
    for (let x = 0; x < 512; ) { const w = 60 + q() * 70, h = 110 + q() * 130; g.fillStyle = ["#e7b48a", "#d98a7a", "#9ab8c8", "#e8d49a"][Math.floor(q() * 4)]; g.fillRect(x, 330 - h, w - 6, h); g.fillStyle = "rgba(60,90,130,0.55)"; for (let yy = 345 - h; yy < 310; yy += 34) for (let xx = x + 10; xx < x + w - 24; xx += 24) g.fillRect(xx, yy, 13, 19); x += w; }
    for (let i = 0; i < 9; i++) { const x = q() * 512; g.fillStyle = "#6a4a30"; g.fillRect(x - 4, 300, 8, 60); g.fillStyle = ["#4fa84a", "#66bb52", "#3f8a3c"][i % 3]; g.beginPath(); g.arc(x, 295, 30 + q() * 16, 0, 7); g.fill(); }
    g.fillStyle = "#b9bcc4"; g.fillRect(0, 355, 512, 65);
  });
  const glass = std({ map: street, emissive: "#ffffff", emissiveMap: street, emissiveIntensity: 0.62, roughness: 0.2 });
  const frame = flat("#fdfaf2", 0.4);
  for (const x of [-9.4, 9.4]) {
    solid(new THREE.PlaneGeometry(8, 6.6), glass, x, 7.4, BZ + 0.08, scene, false);
    for (const [w, h, dx, dy] of [[8.4, 0.3, 0, 3.3], [8.4, 0.45, 0, -3.3], [0.3, 6.6, -4.1, 0], [0.3, 6.6, 4.1, 0], [0.16, 6.6, 0, 0], [8, 0.16, 0, 0.9]]) soft(w, h, 0.3, frame, x + dx, 7.4 + dy, BZ + 0.2, scene, 0.04);
    // a striped awning valance over each window
    for (let i = 0; i < 9; i++) { const c = i % 2 ? "#fff6e8" : "#f06a1e"; soft(0.93, 0.7, 0.5, flat(c, 0.7, 0, 0.14), x - 3.72 + i * 0.93, 10.85, BZ + 0.4, scene, 0.06); solid(new THREE.CylinderGeometry(0.465, 0.465, 0.5, 20, 1, false, -Math.PI / 2, Math.PI), flat(c, 0.7, 0, 0.14), x - 3.72 + i * 0.93, 10.5, BZ + 0.4, scene).rotation.x = Math.PI / 2; }
  }

  // ---------------- serving counter in the middle, with menu boards
  soft(9.4, 3.4, 1.8, std({ map: woodTexture("#d99a50", "#8a5420", 617, 3, 1), roughness: 0.45 }), 0, 1.7, -13.6, scene, 0.1);
  soft(9.9, 0.3, 2.2, flat("#f7f1e6", 0.2, 0.1), 0, 3.55, -13.6, scene, 0.08);
  for (let x = -4.1; x <= 4.2; x += 1.17) soft(0.9, 2.5, 0.12, flat("#f06a1e", 0.6, 0, 0.1), x, 1.6, -12.66, scene, 0.05);
  const board = (x: number, title: string, items: string[], bg: string) => {
    const t = paint(384, 420, (g) => {
      g.fillStyle = bg; g.fillRect(0, 0, 384, 420); g.textAlign = "center"; g.fillStyle = "#ffd23c"; g.font = "bold 62px sans-serif"; g.fillText(title, 192, 74);
      items.forEach((name, i) => {
        const y = 140 + i * 90;
        g.fillStyle = ["#ff8a5a", "#ffe27a", "#8fd46a"][i % 3]; g.beginPath(); g.arc(62, y, 30, 0, 7); g.fill();
        g.fillStyle = "#ffffff"; g.textAlign = "left"; g.font = "bold 40px sans-serif"; g.fillText(name, 108, y + 13); g.textAlign = "center";
      });
    });
    soft(3.2, 3.5, 0.2, flat("#3a2418", 0.4), x, 7.2, BZ + 0.25, scene, 0.08);
    solid(new THREE.PlaneGeometry(2.95, 3.23), std({ map: t, emissive: "#ffffff", emissiveMap: t, emissiveIntensity: 0.4, roughness: 0.6 }), x, 7.2, BZ + 0.37, scene, false);
  };
  board(-1.7, "SNACKS", ["Bun", "Cookie", "Toast"], "#2c5a4a");
  board(1.7, "DRINKS", ["Milk", "Juice", "Cocoa"], "#7a2e3a");
  // jars, a cake dome and stacked cups on the counter
  const clear = std({ color: "#e8f6ff", roughness: 0.05, transparent: true, opacity: 0.28, depthWrite: false });
  for (const [x, c] of [[-3.7, "#c98a44"], [-2.7, "#f0568a"], [-1.7, "#7a4a2a"]] as const) {
    solid(new THREE.CylinderGeometry(0.42, 0.42, 1.0, 24), clear, x, 4.2, -13.5, scene, false);
    for (let i = 0; i < 16; i++) solid(new THREE.SphereGeometry(0.14, 10, 8), flat(c, 0.6), x + (r() - 0.5) * 0.5, 3.82 + r() * 0.55, -13.5 + (r() - 0.5) * 0.5, scene);
    solid(new THREE.CylinderGeometry(0.46, 0.46, 0.14, 24), flat("#e0342c", 0.35), x, 4.76, -13.5, scene);
  }
  for (let i = 0; i < 6; i++) solid(new THREE.CylinderGeometry(0.3, 0.22, 0.34, 20), flat(i % 2 ? "#ffffff" : "#f06a1e", 0.5), 2.2, 3.86 + i * 0.16, -13.5, scene);
  solid(new THREE.CylinderGeometry(0.95, 0.95, 0.5, 32), flat("#f2c27a", 0.6, 0, 0.1), 3.6, 3.96, -13.5, scene);
  solid(new THREE.CylinderGeometry(0.97, 0.97, 0.18, 32), flat("#ffd1dc", 0.4, 0, 0.14), 3.6, 4.3, -13.5, scene);
  solid(new THREE.SphereGeometry(1.15, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), clear, 3.6, 3.7, -13.5, scene, false);

  // ---------------- hanging lamps, high and behind the hero; plants in the corners
  const brass = flat("#c9a04a", 0.3, 0.7, 0), bulb = std({ color: "#fff2c8", emissive: "#ffd27a", emissiveIntensity: 1.6 });
  for (const x of [-6, 0, 6]) {
    solid(new THREE.CylinderGeometry(0.04, 0.04, 8, 8), brass, x, 15, -8.5, scene, false);
    solid(new THREE.CylinderGeometry(0.35, 1.15, 0.85, 32, 1, true), std({ color: "#f06a1e", roughness: 0.35, side: THREE.DoubleSide, emissive: "#5a2006", emissiveIntensity: 0.6 }), x, 10.8, -8.5, scene, false);
    solid(new THREE.SphereGeometry(0.34, 20, 14), bulb, x, 10.5, -8.5, scene, false);
  }
  const lamp = new THREE.PointLight("#ffdcae", 30, 26, 2); lamp.position.set(0, 9, -6); scene.add(lamp);
  for (const x of [-13.4, 13.4]) {
    solid(new THREE.CylinderGeometry(0.95, 0.7, 1.7, 24), flat("#b9603a", 0.8), x, 0.85, -13.4, scene);
    for (let i = 0; i < 46; i++) {
      const a = r() * 6.28, h = 1.9 + r() * 3.2, q = (1 - (h - 1.9) / 4) * 1.2 * (0.3 + r() * 0.7);
      const leaf = solid(new THREE.SphereGeometry(0.5, 10, 8), flat(["#3f8a3c", "#56a844", "#2f7236"][i % 3], 0.7), x + Math.cos(a) * q, h, -13.4 + Math.sin(a) * q, scene);
      leaf.scale.set(1, 0.34, 0.6); leaf.rotation.set(r() - 0.5, a, r() - 0.5);
    }
  }

  // ---------------- the hero table and its chairs
  if (p.hero) scene.add(makeTable(7.6, 3.8, 618));
  if (p.chairs) {
    const mine = makeChair(); mine.position.set(0, 0, SEAT_Z - 0.1); scene.add(mine);
    const spare = makeChair(); spare.position.set(-5.6, 0, -1.4); spare.rotation.y = 1.25; scene.add(spare);
  }
  if (p.tables) {
    for (const [x, z, seed, turn] of [[-8.2, -6.6, 619, 0.5], [8.0, -7.4, 620, -0.4], [-9.4, 3.2, 621, 1.4], [9.6, 1.6, 622, -1.2]] as const) {
      const t = makeTable(4.4, 3.2, seed); t.position.set(x, 0, z); t.rotation.y = turn * 0.3; scene.add(t);
      for (const s of [-1, 1]) { const c = makeChair(); c.position.set(x + Math.sin(turn) * s * 2.6, 0, z + Math.cos(turn) * s * 2.6); c.rotation.y = turn + (s > 0 ? Math.PI : 0); scene.add(c); }
      // a tray with a cup and a bun
      soft(1.6, 0.08, 1.1, flat("#c8332c", 0.4), x + 0.3, TABLE_Y + 0.05, z, scene, 0.03);
      solid(new THREE.CylinderGeometry(0.26, 0.2, 0.6, 20), flat("#ffffff", 0.4), x - 0.05, TABLE_Y + 0.38, z - 0.1, scene);
      solid(new THREE.SphereGeometry(0.36, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), flat("#d89a4a", 0.55), x + 0.75, TABLE_Y + 0.08, z + 0.1, scene);
    }
  }

  // ---------------- napkin holder and a little menu stand at the far end of the hero table
  const steel = flat("#d4d8e0", 0.2, 0.85, 0);
  if (p.hero) {
    soft(0.55, 0.42, 0.3, steel, -3.1, TABLE_Y + 0.21, -0.9, scene, 0.05);
    soft(0.46, 0.34, 0.2, flat("#ffffff", 0.9), -3.1, TABLE_Y + 0.42, -0.9, scene, 0.03);
  }
  return [];
};
