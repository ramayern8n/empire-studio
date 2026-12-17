// funny-sushi-cat: a gamer desk at night-in (table top y = 0, camera side +z) with a delivery box of sushi, cherry juice,
// a clear speaker tower, monitor, backlit keyboard that changes colour, doughnut, and a loft bed above the desk
// (mattress top y = BED_Y, front edge z = BED_EDGE) where someone can sit with their legs hanging. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeMaki, makeWasabi } from "../vfx/sushiCat";
import type { Vfx } from "../vfx";

export const BED_Y = 6.9, BED_EDGE = -1.25;
export type SushiDeskParams = { bed: boolean; wasabi: boolean; box: boolean; /** the desk ends on the right and a gamer chair stands there */ seat: boolean };
export const SEAT = { x: 4.4, z: 0.7, top: -0.65 };
export const SUSHI_DESK_DEFAULTS: SushiDeskParams = { bed: true, wasabi: true, box: true, seat: true };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.75, metalness = 0, glow = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };
const speckle = (base: string, dots: string[], seed: number, n = 4000, rx = 1, ry = 1) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < n; i++) { g.fillStyle = dots[Math.floor(r() * dots.length)]; const s = 1 + r() * 4; g.fillRect(r() * 512, r() * 512, s, s); }
}, rx, ry);
const wood = (base: string, line: string, seed: number, rx = 1, ry = 1) => paint(1024, 1024, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 240; i++) {
    const y = r() * 1024, a = r() * 6.28;
    g.strokeStyle = line; g.globalAlpha = 0.12 + r() * 0.4; g.lineWidth = 1 + r() * 4; g.beginPath();
    for (let x = 0; x <= 1024; x += 64) { const yy = y + Math.sin(x * 0.008 + a) * 9; if (x) g.lineTo(x, yy); else g.moveTo(x, yy); }
    g.stroke();
  }
  g.globalAlpha = 1;
}, rx, ry);

export const buildSushiDesk = (scene: THREE.Object3D, p: SushiDeskParams): Vfx[] => {
  const r = rng(515);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, cast = true, parent: THREE.Object3D = scene) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o;
  };
  const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, cast = true, parent: THREE.Object3D = scene) => add(new THREE.BoxGeometry(w, h, d), m, x, y, z, cast, parent);
  const soft = (w: number, h: number, d: number, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, rad = 0.1, parent: THREE.Object3D = scene) => add(new RoundedBoxGeometry(w, h, d, 4, rad), m, x, y, z, true, parent);
  const cyl = (r0: number, r1: number, h: number, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, n = 32, parent: THREE.Object3D = scene) => add(new THREE.CylinderGeometry(r0, r1, h, n), m, x, y, z, true, parent);

  // ---------------- room
  const floor = add(new THREE.PlaneGeometry(60, 40), std({ map: wood("#7a5238", "#46281a", 516, 4, 4), roughness: 0.65 }), 0, -6.5, 4, false); floor.rotation.x = -Math.PI / 2;
  const wall = std({ map: speckle("#8fa29a", ["#879a92", "#98aba3", "#7f928a"], 517, 5000, 6, 4), roughness: 0.95 });
  add(new THREE.PlaneGeometry(50, 30), wall, 0, 6, -7, false);
  const trim = flat("#efe7da", 0.6);
  box(50, 0.5, 0.3, trim, 0, -6.2, -6.85, false);
  // a white shelf unit full of things, behind the desk
  const shelfMat = flat("#e8e4dc", 0.55);
  for (const x of [-6.6, -3.3, 0, 3.3, 6.6]) box(0.18, 7.5, 1.4, shelfMat, x, -0.2, -6.2);
  for (const y of [-1.2, 0.7, 2.6]) box(13.4, 0.16, 1.4, shelfMat, 0, y, -6.2);
  const cols = ["#d8584a", "#4a82c2", "#e8b23a", "#5aa76a", "#9a6ab8", "#e88a3a", "#3a3a44", "#f0ece2"];
  for (const y of [-1.12, 0.78, 2.68]) for (let x = -6.2; x < 6.2; ) {
    const w = 0.22 + r() * 0.5, h = 0.55 + r() * 1.0;
    if (r() < 0.82) soft(w, h, 0.6 + r() * 0.4, flat(cols[Math.floor(r() * cols.length)], 0.6), x + w / 2, y + h / 2, -6.15, 0.05);
    x += w + 0.06 + (r() < 0.12 ? 0.5 : 0);
  }
  // posters and a string of warm lights high on the wall
  const poster = (x: number, y: number, a: string, b: string, seed: number) => {
    box(2.6, 3.3, 0.1, flat("#1d1b20", 0.5), x, y, -6.9);
    add(new THREE.PlaneGeometry(2.3, 3), std({ map: paint(256, 320, (g) => {
      const q = rng(seed), gr = g.createLinearGradient(0, 0, 0, 320); gr.addColorStop(0, a); gr.addColorStop(1, b); g.fillStyle = gr; g.fillRect(0, 0, 256, 320);
      for (let i = 0; i < 9; i++) { g.fillStyle = `rgba(255,255,255,${0.1 + q() * 0.3})`; g.beginPath(); g.arc(q() * 256, q() * 320, 8 + q() * 46, 0, 7); g.fill(); }
      g.fillStyle = "#14101a"; g.beginPath(); g.moveTo(0, 320); g.lineTo(90, 170); g.lineTo(140, 240); g.lineTo(190, 150); g.lineTo(256, 320); g.fill();
    }), roughness: 0.7 }), x, y, -6.83, false);
  };
  poster(-4.6, 7.2, "#ff7a59", "#5b2a6e", 521); poster(4.7, 7.6, "#3fd0c9", "#1d3a7a", 522);
  const bulb = std({ color: "#ffd98a", emissive: "#ffb84a", emissiveIntensity: 2.2 });
  for (let i = 0; i <= 30; i++) { const u = i / 30, x = -9 + u * 18, y = 11.2 - Math.sin(u * Math.PI * 3) ** 2 * 0.5; add(new THREE.SphereGeometry(0.11, 10, 8), bulb, x, y, -6.75, false); }

  // ---------------- the desk
  const top = std({ map: speckle("#6d3f86", ["#66397d", "#764791", "#5f3575"], 518, 3000, 3, 2), roughness: 0.42 });
  const right = p.seat ? 3.6 : 8.5, wide = right + 8.5, mid = right - wide / 2;
  soft(wide, 0.45, 9.4, top, mid, -0.225, 0.7, 0.12);
  soft(wide + 0.2, 0.14, 9.6, flat("#2c2036", 0.3, 0.4), mid, -0.42, 0.7, 0.06);
  for (const x of [-7.8, right - 0.5]) for (const z of [-3.4, 4.8]) box(0.55, 6.1, 0.55, flat("#26222c", 0.4, 0.5), x, -3.5, z);

  // ---------------- monitor on the left
  const monitor = new THREE.Group(); monitor.position.set(-4.4, 0, -2.4); monitor.rotation.y = 0.42; scene.add(monitor);
  soft(4.4, 3.0, 0.24, flat("#131217", 0.35, 0.3), 0, 2.45, 0, 0.08, monitor);
  const screenTex = paint(512, 340, (g) => {
    const q = rng(523), gr = g.createLinearGradient(0, 0, 0, 340); gr.addColorStop(0, "#48e0d0"); gr.addColorStop(1, "#0a2a52"); g.fillStyle = gr; g.fillRect(0, 0, 512, 340);
    for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(220,255,250,${0.2 + q() * 0.5})`; g.lineWidth = 2; g.beginPath(); g.arc(q() * 512, q() * 340, 3 + q() * 14, 0, 7); g.stroke(); }
    for (let i = 0; i < 12; i++) { g.strokeStyle = "#0f5a4a"; g.lineWidth = 7 + q() * 8; const x = q() * 512; g.beginPath(); g.moveTo(x, 340); g.quadraticCurveTo(x + q() * 80 - 40, 270, x + q() * 60 - 30, 200 + q() * 80); g.stroke(); }
  });
  add(new THREE.PlaneGeometry(4.05, 2.68), std({ map: screenTex, emissive: "#ffffff", emissiveMap: screenTex, emissiveIntensity: 0.75, roughness: 0.3 }), 0, 2.45, 0.135, false, monitor);
  cyl(0.14, 0.14, 1.1, flat("#1b1a20", 0.3, 0.6), 0, 0.6, -0.15, 16, monitor); cyl(0.95, 1.05, 0.12, flat("#1b1a20", 0.3, 0.6), 0, 0.06, -0.1, 32, monitor);

  // ---------------- keyboard with colour lights
  const kb = new THREE.Group(); kb.position.set(-3.1, 0, 0.15); kb.rotation.y = 0.22; scene.add(kb);
  soft(3.7, 0.22, 1.5, flat("#141318", 0.4, 0.2), 0, 0.11, 0, 0.08, kb);
  const glow = std({ color: "#20202a", emissive: "#a030ff", emissiveIntensity: 1.5, roughness: 0.5 }), cap = flat("#1d1c24", 0.45);
  for (let row = 0; row < 5; row++) for (let col = 0; col < 13; col++) {
    const x = -1.62 + col * 0.27, z = -0.52 + row * 0.26;
    box(0.235, 0.04, 0.225, glow, x, 0.235, z, false, kb); soft(0.19, 0.11, 0.18, cap, x, 0.3, z, 0.03, kb);
  }
  const kbLight = new THREE.PointLight("#a030ff", 5, 6, 2); kbLight.position.set(0, 0.9, 0.2); kb.add(kbLight);

  // ---------------- clear speaker tower
  const spk = new THREE.Group(); spk.position.set(-0.95, 0, -2.7); scene.add(spk);
  cyl(0.8, 0.88, 0.3, flat("#c9ccd4", 0.25, 0.7), 0, 0.15, 0, 40, spk);
  add(new THREE.CylinderGeometry(0.62, 0.62, 3.7, 40, 1, true), std({ color: "#cfe4ee", transparent: true, opacity: 0.22, roughness: 0.05, metalness: 0.2, side: THREE.DoubleSide, depthWrite: false }), 0, 2.15, 0, false, spk);
  cyl(0.66, 0.66, 0.14, flat("#c9ccd4", 0.25, 0.7), 0, 4.05, 0, 40, spk);
  cyl(0.08, 0.08, 3.6, flat("#8a8e98", 0.3, 0.8), 0, 2.1, -0.2, 12, spk);
  for (let i = 0; i < 5; i++) {
    const y = 0.75 + i * 0.7;
    add(new THREE.TorusGeometry(0.3, 0.075, 12, 32), flat("#d7dae2", 0.22, 0.85), 0, y, 0.2, true, spk);
    add(new THREE.SphereGeometry(0.2, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2), flat("#3a3d46", 0.3, 0.6), 0, y, 0.16, true, spk).rotation.x = Math.PI / 2;
  }

  // ---------------- cherry juice carton
  const carton = new THREE.Group(); carton.position.set(2.35, 0, -1.35); carton.rotation.y = -0.22; scene.add(carton);
  const label = paint(256, 560, (g) => {
    g.fillStyle = "#1f4fb8"; g.fillRect(0, 0, 256, 560);
    g.fillStyle = "#2a66d8"; g.beginPath(); g.moveTo(0, 190); g.quadraticCurveTo(128, 120, 256, 200); g.lineTo(256, 0); g.lineTo(0, 0); g.fill();
    g.fillStyle = "#ffffff"; g.textAlign = "center"; g.font = "bold 74px sans-serif"; g.fillText("JUICY", 128, 100); g.font = "bold 34px sans-serif"; g.fillText("CHERRY", 128, 148);
    const cherry = (x: number, y: number, s: number) => {
      g.strokeStyle = "#3f7a2c"; g.lineWidth = 7; g.beginPath(); g.moveTo(x, y - s * 0.7); g.quadraticCurveTo(x + 18, y - s * 1.9, x + 34, y - s * 2.1); g.stroke();
      g.fillStyle = "#c81e34"; g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.arc(x - s * 0.35, y - s * 0.35, s * 0.2, 0, 7); g.fill();
    };
    cherry(78, 370, 50); cherry(170, 330, 44); cherry(160, 440, 56); cherry(70, 480, 38);
    g.fillStyle = "#3f8a2e"; g.beginPath(); g.ellipse(200, 240, 46, 22, -0.6, 0, 7); g.fill();
  });
  const side = flat("#1f4fb8", 0.45, 0, 0.06), front = std({ map: label, roughness: 0.45, emissive: "#ffffff", emissiveMap: label, emissiveIntensity: 0.08 });
  add(new THREE.BoxGeometry(1.5, 3.4, 1.0), [side, side, side, side, front, side], 0, 1.7, 0, true, carton);
  const gable = add(new THREE.CylinderGeometry(0.001, 0.62, 0.45, 4), flat("#e8eaf0", 0.4), 0, 3.62, 0, true, carton); gable.rotation.y = Math.PI / 4; gable.scale.set(1.7, 1, 1.13);
  cyl(0.17, 0.17, 0.2, flat("#e0342c", 0.35), 0.35, 3.72, 0.22, 20, carton);

  // ---------------- doughnut and a crisp packet
  const bun = add(new THREE.TorusGeometry(0.62, 0.36, 20, 40), flat("#c98a44", 0.55, 0, 0.06), p.seat ? 2.75 : 3.7, 0.36, p.seat ? -0.15 : -0.1); bun.rotation.x = -Math.PI / 2;
  const glaze = add(new THREE.TorusGeometry(0.62, 0.365, 20, 40, Math.PI * 2), flat("#7a3a1e", 0.22, 0, 0.05), p.seat ? 2.75 : 3.7, 0.43, p.seat ? -0.15 : -0.1); glaze.rotation.x = -Math.PI / 2; glaze.scale.z = 0.9;
  const bag = soft(1.9, 2.3, 0.6, std({ map: paint(256, 300, (g) => {
    g.fillStyle = "#c2281e"; g.fillRect(0, 0, 256, 300); g.fillStyle = "#ffcc2a"; g.beginPath(); g.ellipse(128, 110, 100, 56, -0.15, 0, 7); g.fill();
    g.fillStyle = "#8a1a10"; g.textAlign = "center"; g.font = "bold 54px sans-serif"; g.fillText("CRUNCH", 128, 128);
    const q = rng(524); for (let i = 0; i < 14; i++) { g.fillStyle = "#f2b445"; g.beginPath(); g.ellipse(40 + q() * 180, 190 + q() * 90, 30, 19, q() * 3, 0, 7); g.fill(); }
  }), roughness: 0.35, metalness: 0.15 }), p.seat ? 2.4 : 4.4, 1.15, p.seat ? -3.0 : -2.2, 0.28);
  bag.rotation.set(-0.06, -0.4, 0.04);

  // ---------------- the delivery box of sushi
  if (p.box) {
    const tray = new THREE.Group(); tray.position.set(p.seat ? -0.55 : 0.1, 0, 2.55); tray.rotation.y = 0.06; scene.add(tray);
    const card = std({ map: speckle("#f4f1ea", ["#ebe7de", "#fbf9f4", "#e4e0d6"], 525, 2500), roughness: 0.8, emissive: "#ffffff", emissiveIntensity: 0.09 });
    soft(6.4, 0.12, 2.9, card, 0, 0.06, 0, 0.04, tray);
    for (const [w, d, x, z, rx, rz] of [[6.4, 0.08, 0, -1.47, -0.22, 0], [6.4, 0.08, 0, 1.47, 0.22, 0], [0.08, 2.9, -3.22, 0, 0, 0.22], [0.08, 2.9, 3.22, 0, 0, -0.22]]) soft(w, 0.55, d, card, x, 0.33, z, 0.03, tray).rotation.set(rx, 0, rz);
    const maki = (x: number, z: number, s = 1) => { const m = makeMaki(0.4 * s, 0.46 * s); m.position.set(x, 0.35, z); m.rotation.y = r() * 6; tray.add(m); };
    maki(0.15, -0.65); maki(1.05, -0.8, 0.95); maki(-0.75, -0.8, 0.9); maki(0.55, 0.15, 0.85);
    const rice = flat("#f7f3e8", 0.7, 0, 0.08);
    const nigiri = (x: number, z: number, fish: string, stripe: string, rot: number) => {
      const g = new THREE.Group(); g.position.set(x, 0.12, z); g.rotation.y = rot; tray.add(g);
      soft(0.95, 0.34, 0.55, rice, 0, 0.17, 0, 0.16, g);
      const tex = paint(256, 128, (c) => { c.fillStyle = fish; c.fillRect(0, 0, 256, 128); c.strokeStyle = stripe; c.lineWidth = 9; for (let i = -40; i < 280; i += 42) { c.beginPath(); c.moveTo(i, 0); c.quadraticCurveTo(i + 50, 64, i + 10, 128); c.stroke(); } });
      soft(1.12, 0.2, 0.66, std({ map: tex, roughness: 0.22, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.08 }), 0, 0.42, 0, 0.09, g);
    };
    nigiri(-2.45, -0.55, "#f2855a", "#ffd9c4", 1.1); nigiri(-1.75, -0.35, "#f2855a", "#ffd9c4", 1.25); nigiri(2.5, -0.7, "#8a4a22", "#c98a44", -0.9);
    // pickled ginger with two chopsticks stuck in it
    for (let i = 0; i < 46; i++) { const s = add(new THREE.SphereGeometry(0.2 + r() * 0.12, 12, 8), flat(r() < 0.4 ? "#f6dc9a" : "#f3cfb2", 0.45, 0, 0.1), -1.65 + (r() - 0.5) * 0.9, 0.2 + r() * 0.3, 0.55 + (r() - 0.5) * 0.7, true, tray); s.scale.set(1.3, 0.28, 0.9); s.rotation.set(r() - 0.5, r() * 6, r() - 0.5); }
    const stick = flat("#dcae72", 0.45, 0, 0.06);
    for (const [bx, bz, tx, ty, tz] of [[-1.7, 0.6, -2.7, 1.9, 1.1], [-1.95, 0.45, -3.1, 1.75, -0.35]]) {
      const a = new THREE.Vector3(bx, 0.3, bz), b = new THREE.Vector3(tx, ty, tz), s = cyl(0.085, 0.045, a.distanceTo(b), stick, 0, 0, 0, 10, tray);
      s.position.copy(a).lerp(b, 0.5); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    }
    // soy sauce cup with a printed lid
    const lid = paint(256, 256, (g) => {
      g.fillStyle = "#e9e9ee"; g.beginPath(); g.arc(128, 128, 128, 0, 7); g.fill(); g.fillStyle = "#d02a24"; g.fillRect(0, 138, 256, 70);
      g.fillStyle = "#ffffff"; g.textAlign = "center"; g.font = "bold 44px sans-serif"; g.fillText("SOY SAUCE", 128, 188);
      g.fillStyle = "#d02a24"; g.beginPath(); g.arc(128, 60, 26, 0, 7); g.fill(); g.fillStyle = "#222228"; g.font = "bold 40px sans-serif"; g.fillText("SUSHI GO", 128, 126);
    });
    const soy = flat("#1c1416", 0.3, 0.2);
    cyl(0.62, 0.5, 0.42, soy, 1.75, 0.33, 0.45, 32, tray);
    add(new THREE.CircleGeometry(0.63, 40), std({ map: lid, roughness: 0.28, metalness: 0.2, emissive: "#ffffff", emissiveMap: lid, emissiveIntensity: 0.08 }), 1.75, 0.55, 0.45, false, tray).rotation.x = -Math.PI / 2;
    // cucumber and the wasabi ball
    for (let i = 0; i < 26; i++) box(0.09, 0.07, 0.34 + r() * 0.2, flat(r() < 0.5 ? "#9ccf5a" : "#6faa3a", 0.5, 0, 0.1), 0.6 + (r() - 0.5) * 0.9, 0.17 + r() * 0.16, 0.95 + (r() - 0.5) * 0.45, true, tray).rotation.y = r() * 3;
    if (p.wasabi) { const w = makeWasabi(0.3); w.position.set(1.2, 0.38, -0.15); tray.add(w); }
  }

  // ---------------- loft bed over the desk
  if (p.bed) {
    const timber = std({ map: wood("#c08a52", "#6e4622", 519), roughness: 0.55 });
    const depth = 4.6, zc = BED_EDGE - depth / 2;
    soft(14, 0.42, depth, timber, 0, BED_Y - 0.66, zc, 0.08);
    soft(14.2, 0.55, 0.24, timber, 0, BED_Y - 0.62, BED_EDGE - 0.06, 0.08);
    const quilt = paint(512, 512, (g) => {
      const q = rng(526);
      g.fillStyle = "#2f62c8"; g.fillRect(0, 0, 512, 512);
      for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
        g.fillStyle = (x + y) % 2 ? "#3d76de" : "#2c58b4"; g.fillRect(x * 64 + 2, y * 64 + 2, 60, 60);
        if (q() < 0.4) { g.fillStyle = "#ffd23c"; g.save(); g.translate(x * 64 + 32, y * 64 + 32); g.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283 - 1.57, q2 = i % 2 ? 7 : 17; g.lineTo(Math.cos(a) * q2, Math.sin(a) * q2); } g.fill(); g.restore(); }
      }
    }, 3, 1);
    soft(13.4, 0.5, depth - 0.3, std({ map: quilt, roughness: 0.92 }), 0, BED_Y - 0.24, zc - 0.02, 0.22);
    soft(2.8, 0.75, 1.5, flat("#f2efe8", 0.9, 0, 0.04), -4.2, BED_Y + 0.35, zc - 0.7, 0.34).rotation.y = 0.18;
    soft(2.3, 0.6, 1.4, flat("#e8b23a", 0.9, 0, 0.05), 4.6, BED_Y + 0.28, zc - 0.8, 0.28).rotation.y = -0.3;
    for (const x of [-7, 7]) for (const z of [BED_EDGE - 0.1, BED_EDGE - depth + 0.2]) box(0.42, BED_Y + 7.4, 0.42, timber, x, (BED_Y + 0.9 - 6.5) / 2, z);
    for (const x of [-7, 7]) box(0.18, 0.3, depth, timber, x, BED_Y + 0.85, zc);
    box(14, 0.3, 0.18, timber, 0, BED_Y + 0.85, BED_EDGE - depth + 0.1);
    // light strip under the bed
    box(13.2, 0.09, 0.09, std({ color: "#b05cff", emissive: "#a23cff", emissiveIntensity: 2.6 }), 0, BED_Y - 0.93, BED_EDGE - 0.2, false);
    for (const x of [-4, 4]) { const l = new THREE.PointLight("#a44cff", 14, 9, 2); l.position.set(x, BED_Y - 1.3, BED_EDGE - 0.6); scene.add(l); }
  }
  if (p.seat) {   // a red and black gamer chair
    const chair = new THREE.Group(); chair.position.set(SEAT.x + 0.2, 0, SEAT.z - 0.15); chair.rotation.y = -0.85; scene.add(chair);
    const black = flat("#17161c", 0.55), red = flat("#b8232c", 0.5, 0, 0.05);
    soft(2.2, 0.5, 2.0, black, 0, SEAT.top - 0.27, 0, 0.18, chair);
    soft(2.1, 3.9, 0.45, black, 0, SEAT.top + 1.9, -1.1, 0.2, chair);
    for (const s of [-1, 1]) { soft(0.3, 3.5, 0.55, red, s * 0.92, SEAT.top + 1.85, -1.02, 0.14, chair); soft(0.34, 0.26, 1.6, red, s * 1.2, SEAT.top + 0.75, -0.1, 0.12, chair); box(0.14, 0.9, 0.14, black, s * 1.2, SEAT.top + 0.2, -0.1, true, chair); }
    soft(1.1, 0.55, 0.5, red, 0, SEAT.top + 3.6, -0.95, 0.22, chair);
    cyl(0.2, 0.2, 4.4, flat("#8a8e98", 0.3, 0.8), 0, SEAT.top - 2.7, 0, 16, chair);
    cyl(1.3, 1.45, 0.3, black, 0, -6.3, 0, 24, chair);
  }
  const lamp = new THREE.PointLight("#ffd9a8", 26, 18, 2); lamp.position.set(5.5, 5.2, 3.4); scene.add(lamp);

  // the keyboard lights cycle through colours, as in the real clip
  const update = (f: number) => {
    const c = new THREE.Color().setHSL((0.76 + f * 0.0042) % 1, 0.95, 0.55);
    glow.emissive.copy(c); kbLight.color.copy(c);
  };
  update(0);
  return [{ object: new THREE.Group(), update }];
};
