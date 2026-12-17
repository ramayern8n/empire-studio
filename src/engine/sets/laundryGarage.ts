// The garage with the washer and dryer (funny-grasshopper): stained concrete floor, block wall with a wide door
// opening (the door itself is effect `garageParts`, because it flies), washer and dryer with their control consoles,
// shelves, pegboard tools, a red ride-on toy car and laundry. Camera side is +z, floor at y = 0. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { DOOR } from "../vfx/wailStorm";

export type LaundryGarageParams = { /** after the wail: things knocked over, cracks, crooked frame */ wrecked: boolean; car: boolean };
export const LAUNDRY_GARAGE_DEFAULTS: LaundryGarageParams = { wrecked: false, car: true };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.75, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.18) => mesh(p, new RoundedBoxGeometry(w, h, d, 4, r), mat, x, y, z);
const cyl = (p: THREE.Object3D, mat: THREE.Material, r: number, h: number, x: number, y: number, z: number, seg = 24) => mesh(p, new THREE.CylinderGeometry(r, r, h, seg), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas, [rx, ry]); t.anisotropy = 8; return t; };

const concrete = () => paint(1024, 1024, (g) => {
  const r = rng(411);
  g.fillStyle = "#aaa69f"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.14)" : "rgba(40,36,32,0.14)"; const s = 1 + r() * 4; g.fillRect(r() * 1024, r() * 1024, s, s); }
  for (let i = 0; i < 22; i++) { const x = r() * 1024, y = r() * 1024, rad = 20 + r() * 90, a = g.createRadialGradient(x, y, 0, x, y, rad); a.addColorStop(0, "rgba(60,48,36,0.3)"); a.addColorStop(1, "rgba(60,48,36,0)"); g.fillStyle = a; g.fillRect(x - rad, y - rad, rad * 2, rad * 2); }
  g.strokeStyle = "rgba(60,56,50,0.55)"; g.lineWidth = 4; g.strokeRect(0, 0, 1024, 1024);
  g.lineWidth = 2; for (let k = 0; k < 4; k++) { let x = r() * 1024, y = r() * 1024; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 9; j++) { x += (r() - 0.35) * 60; y += (r() - 0.5) * 50; g.lineTo(x, y); } g.stroke(); }
}, 4, 3);
const blocks = () => paint(1024, 512, (g) => {
  const r = rng(95);
  g.fillStyle = "#c9b79a"; g.fillRect(0, 0, 1024, 512);
  for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) {
    const X = x * 128 + (y % 2) * 64, Y = y * 64, t = 196 + Math.floor(r() * 22);
    g.fillStyle = `rgb(${t + 18},${t + 2},${t - 24})`; g.fillRect(X + 3, Y + 3, 122, 58);
    for (let i = 0; i < 90; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.18)" : "rgba(90,70,40,0.16)"; g.fillRect(X + 4 + r() * 118, Y + 4 + r() * 54, 2 + r() * 3, 2); }
    g.fillStyle = "rgba(90,70,45,0.28)"; g.fillRect(X + 3, Y + 57, 122, 4);
  }
}, 2.4, 2);
/** the cream control console: printed labels, little scales and a chart, like a real machine */
const console_ = (seed: number, title: string) => paint(512, 160, (g) => {
  const r = rng(seed);
  g.fillStyle = "#efe9da"; g.fillRect(0, 0, 512, 160);
  g.fillStyle = "#2a3040"; g.font = "bold 24px Arial"; g.fillText(title, 16, 32);
  g.strokeStyle = "#5a6070"; g.lineWidth = 2;
  for (const cx of [126, 250]) for (let i = 0; i < 13; i++) { const a = Math.PI * (0.75 + i / 8); g.beginPath(); g.moveTo(cx + Math.cos(a) * 46, 96 + Math.sin(a) * 46); g.lineTo(cx + Math.cos(a) * 55, 96 + Math.sin(a) * 55); g.stroke(); }
  g.strokeRect(330, 24, 166, 116);
  g.fillStyle = "#6a7080"; for (let y = 36; y < 134; y += 12) for (const x of [338, 392, 446]) g.fillRect(x, y, 22 + r() * 24, 4);
  g.fillStyle = "#c8372e"; g.fillRect(16, 138, 70, 8);
});

const appliance = (scene: THREE.Object3D, x: number, seed: number, title: string, washer: boolean) => {
  const body = flat("#3f434c", 0.32, 0.55), trim = flat("#d8dbe2", 0.25, 0.75), dark = flat("#17191e", 0.4, 0.4), cream = flat("#efe9da", 0.5), g = new THREE.Group();
  g.position.set(x, 0, -4.1); scene.add(g);
  soft(g, body, 2.85, 3.55, 2.3, 0, 1.93, 0, 0.12);
  box(g, dark, 2.7, 0.18, 2.1, 0, 0.09, 0);
  box(g, trim, 2.87, 0.12, 2.34, 0, 3.72, 0);
  // front: a panel line and a long handle, or a round window for the dryer
  box(g, dark, 2.5, 0.035, 0.02, 0, 2.95, 1.16);
  if (washer) { cyl(g, trim, 0.09, 2.0, 0, 3.25, 1.3).rotation.z = Math.PI / 2; for (const s of [-1, 1]) box(g, trim, 0.14, 0.14, 0.18, s * 0.95, 3.25, 1.2); }
  else {
    mesh(g, new THREE.TorusGeometry(0.92, 0.13, 14, 48), trim, 0, 1.75, 1.17);
    mesh(g, new THREE.CircleGeometry(0.84, 40), std({ color: "#232b3a", roughness: 0.08, metalness: 0.6 }), 0, 1.75, 1.165);
    mesh(g, new THREE.TorusGeometry(0.58, 0.025, 8, 24, 1.3), flat("#b8d4f0", 0.2), 0, 1.75, 1.19).rotation.z = 1.7;
    soft(g, trim, 0.18, 0.6, 0.14, 0.92, 1.75, 1.3, 0.05);
  }
  // the console on top, at the back
  soft(g, cream, 2.85, 1.05, 0.55, 0, 4.3, -0.82, 0.1);
  mesh(g, new THREE.PlaneGeometry(2.7, 0.86), std({ map: console_(seed, title), roughness: 0.45 }), 0, 4.3, -0.535, false);
  for (const [kx, kr] of [[-0.73, 0.22], [-0.07, 0.22]]) {
    const k = cyl(g, trim, kr, 0.2, kx, 4.25, -0.45, 32); k.rotation.x = Math.PI / 2;
    cyl(g, flat("#f4f4f4", 0.3), kr * 0.68, 0.24, kx, 4.25, -0.44, 32).rotation.x = Math.PI / 2;
    box(g, dark, 0.05, kr * 0.8, 0.03, kx, 4.25 + kr * 0.3, -0.31);
  }
};

const toyCar = (scene: THREE.Object3D, x: number, z: number) => {
  const red = std({ color: "#e0231b", roughness: 0.22, metalness: 0.15 }), black = flat("#141416", 0.55), chrome = flat("#e6e9ee", 0.2, 0.85), yellow = std({ color: "#ffd83c", emissive: "#8a6a00", roughness: 0.3 }), g = new THREE.Group();
  g.position.set(x, 0, z); g.rotation.y = 0.75; scene.add(g);
  soft(g, red, 1.55, 0.7, 2.7, 0, 0.72, 0, 0.3);
  soft(g, red, 1.45, 0.45, 1.05, 0, 1.15, 0.72, 0.2);       // hood
  soft(g, red, 1.45, 0.8, 0.55, 0, 1.35, -1.0, 0.2);        // seat back
  soft(g, black, 1.0, 0.16, 0.75, 0, 1.1, -0.45, 0.06);
  box(g, flat("#f6f6f6"), 0.24, 0.02, 1.06, 0, 1.385, 0.72);
  for (const s of [-1, 1]) {
    for (const zz of [-0.85, 0.85]) {
      cyl(g, black, 0.46, 0.34, s * 0.88, 0.46, zz, 28).rotation.z = Math.PI / 2;
      cyl(g, chrome, 0.2, 0.37, s * 0.88, 0.46, zz, 20).rotation.z = Math.PI / 2;
    }
    mesh(g, new THREE.SphereGeometry(0.16, 16, 12), yellow, s * 0.45, 0.85, 1.36);
  }
  const wheel = mesh(g, new THREE.TorusGeometry(0.33, 0.065, 10, 28), black, 0, 1.6, 0.2); wheel.rotation.x = -0.9;
  cyl(g, chrome, 0.045, 0.55, 0, 1.4, 0.3).rotation.x = -0.9;
  box(g, chrome, 1.3, 0.18, 0.14, 0, 0.55, 1.42);
  for (const s of [-1, 1]) {
    box(g, yellow, 0.03, 0.14, 1.9, s * 0.79, 0.8, -0.05);                                     // side stripe
    cyl(g, chrome, 0.035, 0.34, s * 0.66, 1.42, 0.55).rotation.z = -s * 0.5;                   // mirrors
    mesh(g, new THREE.SphereGeometry(0.13, 12, 10), red, s * 0.76, 1.58, 0.55).scale.set(1, 0.8, 0.5);
    cyl(g, chrome, 0.05, 0.4, s * 0.45, 1.85, -1.1);                                           // spoiler posts
  }
  soft(g, black, 1.65, 0.1, 0.45, 0, 2.08, -1.12, 0.04);
  for (let i = -3; i <= 3; i++) box(g, black, 0.07, 0.22, 0.04, i * 0.12, 0.82, 1.36);          // grille
  box(g, flat("#f6f6f6"), 0.62, 0.22, 0.03, 0, 0.55, 1.51);
  mesh(g, new THREE.CircleGeometry(0.27, 24), flat("#ffffff", 0.5), 0.79, 1.02, 0.6, false).rotation.y = Math.PI / 2;
  cyl(g, chrome, 0.018, 1.3, -0.62, 2.0, -0.95, 8); box(g, flat("#2f8fd8"), 0.02, 0.26, 0.42, -0.62, 2.52, -0.74);
};

export const buildLaundryGarage = (scene: THREE.Scene, p: LaundryGarageParams) => {
  const r = rng(808), wrecked = p.wrecked;
  const floor = mesh(scene, new THREE.PlaneGeometry(34, 26), std({ map: concrete(), roughness: 0.82 }), 0, 0, 7.4, false); floor.rotation.x = -Math.PI / 2;
  // the wall, around the door opening
  const wall = std({ map: blocks(), roughness: 0.92 }), H = 19, L = DOOR.x - DOOR.w / 2, R = DOOR.x + DOOR.w / 2;
  const slab = (x0: number, x1: number, y0: number, y1: number) => {
    const geo = new THREE.BoxGeometry(x1 - x0, y1 - y0, 0.5), uv = geo.getAttribute("uv"), pos = geo.getAttribute("position");
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + (x0 + x1) / 2) / 28, (pos.getY(i) + (y0 + y1) / 2) / H);
    mesh(scene, geo, wall, (x0 + x1) / 2, (y0 + y1) / 2, -5.75);
  };
  slab(-14, L, 0, H); slab(R, 14, 0, H); slab(L, R, DOOR.h, H);
  for (const s of [-1, 1]) box(scene, flat("#b9a98c", 0.92), 0.5, H, 22, s * 14.2, H / 2, 5.2, false);
  // things on the floor: a mat under the kid, building blocks, a skateboard, chalk drawings
  const mat = paint(256, 160, (g) => { g.fillStyle = "#2f6a9a"; g.fillRect(0, 0, 256, 160); g.strokeStyle = "#f4e2a8"; g.lineWidth = 8; g.strokeRect(12, 12, 232, 136); g.lineWidth = 4; for (let x = 34; x < 236; x += 26) { g.beginPath(); g.moveTo(x, 26); g.lineTo(x, 134); g.stroke(); } });
  const rug = mesh(scene, new THREE.PlaneGeometry(4.4, 2.8), std({ map: mat, roughness: 0.95 }), 0, 0.02, 0.1, false); rug.rotation.x = -Math.PI / 2;
  const chalk = paint(512, 512, (g) => { g.lineWidth = 9; g.lineCap = "round"; const c = (col: string, x: number, y: number, rad: number) => { g.strokeStyle = col; g.beginPath(); g.arc(x, y, rad, 0, 7); g.stroke(); }; c("rgba(255,224,90,0.9)", 130, 130, 60); for (let i = 0; i < 10; i++) { const a = i * 0.628; g.beginPath(); g.moveTo(130 + Math.cos(a) * 75, 130 + Math.sin(a) * 75); g.lineTo(130 + Math.cos(a) * 108, 130 + Math.sin(a) * 108); g.stroke(); } c("rgba(255,120,150,0.85)", 360, 340, 70); c("rgba(120,200,255,0.9)", 340, 320, 9); c("rgba(120,200,255,0.9)", 390, 320, 9); g.beginPath(); g.arc(362, 350, 36, 0.3, 2.8); g.stroke(); });
  const draw = mesh(scene, new THREE.PlaneGeometry(5, 5), std({ map: chalk, transparent: true, depthWrite: false, roughness: 1 }), -3.4, 0.015, 4.2, false); draw.rotation.x = -Math.PI / 2;
  for (const [x, z, a, col] of [[2.6, 2.2, 0.3, "#e8443c"], [3.2, 2.7, -0.5, "#2f8fd8"], [2.9, 2.35, 0.9, "#f2b428"], [-2.9, 1.6, 0.2, "#46b060"]] as [number, number, number, string][]) { const b = soft(scene, flat(col, 0.45), 0.42, 0.42, 0.42, x, x === 2.9 ? 0.63 : 0.21, z, 0.05); b.rotation.y = a; }
  const board = new THREE.Group(); board.position.set(3.9, 0, 0.8); board.rotation.y = -0.7; scene.add(board);
  soft(board, flat("#e86a28", 0.4), 0.8, 0.12, 2.4, 0, 0.42, 0, 0.05); for (const x of [-0.34, 0.34]) for (const z of [-0.8, 0.8]) cyl(board, flat("#f4f4f4", 0.35), 0.17, 0.16, x, 0.17, z, 18).rotation.z = Math.PI / 2;
  const jamb = flat("#8a5a34", 0.7);
  for (const x of [L - 0.12, R + 0.12]) box(scene, jamb, 0.28, DOOR.h + 0.3, 0.7, x, (DOOR.h + 0.3) / 2, -5.6);
  box(scene, jamb, DOOR.w + 0.8, 0.34, 0.7, DOOR.x, DOOR.h + 0.15, -5.6);
  const steel = flat("#9aa0aa", 0.3, 0.75);
  for (const x of [L + 0.12, R - 0.12]) box(scene, steel, 0.08, DOOR.h + 1.2, 0.12, x, (DOOR.h + 1.2) / 2, -5.2);
  // outside, seen through the opening: driveway, lawn, a neighbour's house and a tree
  const lawn = mesh(scene, new THREE.PlaneGeometry(60, 30), flat("#63a844", 0.95), DOOR.x, -0.03, -21, false); lawn.rotation.x = -Math.PI / 2;
  const drive = mesh(scene, new THREE.PlaneGeometry(6.4, 16), flat("#c9c5bd", 0.9), DOOR.x, 0, -14, false); drive.rotation.x = -Math.PI / 2;
  box(scene, flat("#f0d9a8"), 9, 5, 2, DOOR.x + 1.5, 2.5, -20);
  mesh(scene, new THREE.CylinderGeometry(0, 6.6, 2.8, 4), flat("#b4543c"), DOOR.x + 1.5, 6.4, -20).rotation.y = Math.PI / 4;
  for (const x of [-2.6, 0.2, 2.8]) box(scene, std({ color: "#9ccdf2", emissive: "#2a5070", roughness: 0.15 }), 1.3, 1.5, 0.1, DOOR.x + 1.5 + x, 2.7, -18.95);
  cyl(scene, flat("#7a5030"), 0.35, 3.4, DOOR.x - 3.6, 1.7, -15);
  for (let i = 0; i < 9; i++) mesh(scene, new THREE.SphereGeometry(0.9 + r() * 0.6, 14, 10), flat(i % 2 ? "#3f8f3a" : "#54a844", 0.95), DOOR.x - 3.6 + (r() - 0.5) * 2.6, 3.8 + r() * 2.2, -15 + (r() - 0.5) * 2);

  appliance(scene, -1.55, 5, "WASHER", true);
  appliance(scene, 1.42, 9, "DRYER", false);
  if (p.car) toyCar(scene, -4.5, -2.2);

  // shelves above the machines
  const wood = flat("#a8743f", 0.6), shelf = (y: number) => { box(scene, wood, 6.6, 0.16, 1.1, -0.9, y, -5.0); for (const x of [-3.9, -0.9, 2.1]) { box(scene, steel, 0.1, 0.7, 0.1, x, y - 0.4, -5.4); box(scene, steel, 0.1, 0.1, 0.9, x, y - 0.12, -5.05); } };
  shelf(6.1); shelf(8.3);
  for (const [y0, n] of [[6.18, 8], [8.38, 7]]) for (let i = 0; i < n; i++) {
    const x = -3.8 + i * (6 / n) + r() * 0.3, col = ["#1f6fe0", "#e8682c", "#2fae58", "#f2b428", "#c8408c", "#f4f2ec"][Math.floor(r() * 6)];
    const fallen = wrecked && r() < 0.6, y = fallen ? y0 + 0.28 : y0;
    let o: THREE.Object3D;
    const kind = Math.floor(r() * 3);
    if (kind === 0) { o = cyl(scene, flat(col, 0.35), 0.27, 0.9, x, y + 0.45, -4.95); cyl(o, flat("#f8f8f8", 0.4), 0.12, 0.2, 0, 0.54, 0); cyl(o, flat("#fff2a0"), 0.275, 0.36, 0, -0.05, 0); }
    else if (kind === 1) { o = soft(scene, flat(col, 0.7), 0.66, 0.8, 0.6, x, y + 0.4, -4.95, 0.06); box(o, flat("#ffffff"), 0.46, 0.28, 0.02, 0, 0.06, 0.31); }
    else { o = cyl(scene, flat("#f6f4ee", 0.95), 0.3, 0.66, x, y + 0.33, -4.95); cyl(o, flat("#b09a78"), 0.11, 0.68, 0, 0, 0); }
    if (fallen) { o.rotation.z = (r() < 0.5 ? -1 : 1) * 1.45; o.position.y = y0 + 0.3; }
  }
  // pegboard with tools
  const peg = paint(256, 256, (g) => { g.fillStyle = "#cda870"; g.fillRect(0, 0, 256, 256); g.fillStyle = "rgba(80,54,26,0.7)"; for (let y = 12; y < 256; y += 24) for (let x = 12; x < 256; x += 24) { g.beginPath(); g.arc(x, y, 3.4, 0, 7); g.fill(); } }, 2, 2);
  box(scene, std({ map: peg, roughness: 0.8 }), 4.2, 3.6, 0.12, -7.4, 6.2, -5.42);
  const red = flat("#c83428", 0.4);
  box(scene, wood, 0.16, 1.7, 0.14, -8.7, 6.0, -5.25); box(scene, steel, 0.8, 0.3, 0.28, -8.7, 6.95, -5.25);                                   // hammer
  box(scene, red, 0.22, 0.8, 0.14, -7.7, 5.6, -5.25); box(scene, steel, 0.09, 1.1, 0.09, -7.7, 6.5, -5.25);                                     // screwdriver
  mesh(scene, new THREE.TorusGeometry(0.55, 0.09, 8, 36), flat("#f2a61e", 0.5), -6.4, 6.6, -5.2); mesh(scene, new THREE.TorusGeometry(0.4, 0.09, 8, 36), flat("#f2a61e", 0.5), -6.4, 6.6, -5.14); // cord
  box(scene, steel, 1.5, 0.5, 0.06, -7.3, 4.9, -5.3).rotation.z = wrecked ? 0.5 : 0.04; box(scene, wood, 0.5, 0.6, 0.14, -6.35, 4.92, -5.28);      // saw
  // a framed drawing and a wall clock
  const art = paint(256, 200, (g) => { g.fillStyle = "#fffdf4"; g.fillRect(0, 0, 256, 200); g.lineWidth = 7; g.strokeStyle = "#e8b01e"; g.beginPath(); g.arc(204, 48, 24, 0, 7); g.stroke(); g.strokeStyle = "#2f7a2f"; g.beginPath(); g.moveTo(10, 170); g.quadraticCurveTo(128, 150, 246, 172); g.stroke(); g.strokeStyle = "#c8372e"; g.strokeRect(56, 96, 76, 64); g.beginPath(); g.moveTo(46, 98); g.lineTo(94, 56); g.lineTo(142, 98); g.stroke(); });
  const frame = new THREE.Group(); frame.position.set(-7.0, 9.0, -5.4); frame.rotation.z = wrecked ? -0.45 : 0.02; scene.add(frame);
  box(frame, wood, 2.2, 1.75, 0.12, 0, 0, 0); mesh(frame, new THREE.PlaneGeometry(1.95, 1.5), std({ map: art, roughness: 0.8 }), 0, 0, 0.07, false);
  cyl(scene, flat("#2a2c34", 0.4), 0.75, 0.16, 2.9, 9.7, -5.4, 36).rotation.x = Math.PI / 2; cyl(scene, flat("#fbfaf4", 0.6), 0.64, 0.18, 2.9, 9.7, -5.39, 36).rotation.x = Math.PI / 2;
  box(scene, flat("#111111"), 0.06, 0.44, 0.02, 2.9, 9.9, -5.28); box(scene, flat("#111111"), 0.34, 0.06, 0.02, 3.05, 9.7, -5.28);
  // ceiling lamp tube and its light on the wall
  box(scene, flat("#6a707c", 0.4, 0.6), 5, 0.24, 0.8, -1, 11.3, -4.2); box(scene, std({ color: "#fffbe8", emissive: "#fff0c0", emissiveIntensity: 0.2 }), 4.7, 0.16, 0.56, -1, 11.12, -4.2, false);
  const lamp = new THREE.PointLight("#fff0cc", 8, 16, 1.6); lamp.position.set(-1, 10.4, -3.0); scene.add(lamp);
  // laundry basket with clothes, a broom, cardboard boxes
  const basket = new THREE.Group(); basket.position.set(4.3, 0, -3.2); if (wrecked) { basket.rotation.z = 1.35; basket.position.y = 0.8; } scene.add(basket);
  mesh(basket, new THREE.CylinderGeometry(1.0, 0.75, 1.3, 24, 1, true), std({ color: "#46a8d8", roughness: 0.55, side: THREE.DoubleSide }), 0, 0.65, 0);
  for (const y of [0.35, 0.75, 1.3]) mesh(basket, new THREE.TorusGeometry(0.75 + y * 0.19, 0.06, 8, 40), flat("#2f84b4"), 0, y, 0).rotation.x = Math.PI / 2;
  for (let i = 0; i < 7; i++) mesh(basket, new THREE.SphereGeometry(0.42, 14, 10), flat(["#f4f4f0", "#e8556a", "#f2c14a", "#8a6ad8"][i % 4], 0.95), (r() - 0.5) * 1.1, 1.15 + r() * 0.3, (r() - 0.5) * 1.1).scale.y = 0.6;
  cyl(scene, wood, 0.08, 6, 3.55, 3.0, -5.1).rotation.z = wrecked ? -0.5 : 0.08; box(scene, flat("#c89a48", 0.95), 0.9, 0.7, 0.35, wrecked ? 4.9 : 3.78, 0.36, -5.05);
  const card = flat("#c49a66", 0.9), tape = flat("#e4cf9a", 0.5);
  for (const [x, y, z, s, a] of [[-7.2, 0.9, -3.8, 1.8, 0.2], [-7.4, 2.4, -3.9, 1.2, -0.3], [-9.2, 0.7, -2.2, 1.4, -0.15]]) {
    const b = box(scene, card, s, s, s, x, y, z); b.rotation.y = a + (wrecked ? (r() - 0.5) : 0); box(b, tape, s * 0.22, s + 0.02, s + 0.02, 0, 0, 0);
  }
  if (wrecked) for (let i = 0; i < 40; i++) {
    const o = box(scene, i % 3 ? flat("#fbfaf4", 0.9) : flat(["#e8443c", "#2f8fd8", "#f2b428"][i % 9 / 3], 0.9), 0.5 + r() * 0.4, 0.03, 0.6 + r() * 0.4, (r() - 0.5) * 13, 0.04 + r() * 0.03, -3.5 + r() * 8, false);
    o.rotation.y = r() * 3;
  }
};
