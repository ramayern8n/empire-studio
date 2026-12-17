// The three places of funny-ball-sky: `hall` (the tan community hall of the real clip: door with sun, pass-through
// window, sunburst clock, orange chairs, grey carpet with sun patches), `upstairs` (the neighbour's cosy sitting
// room right above it) and `rooftop` (the house from outside). Floor at y = 0, camera side = +z. Seeded.
// Ceilings and floors can carry a square hole; HALL_HOLE is where the ball goes through the hall ceiling.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";

export const HALL_H = 10.6;
export const HALL_HOLE = { x: 0.5, z: 0, half: 1.6 };
export type HallParams = { hole: boolean };
export type UpstairsParams = { floorHole: boolean; ceilingHole: boolean };
export type RooftopParams = { hole: boolean };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const glow = (color: string, gain = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(gain) });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.2) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 3, r), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas, repeat); t.anisotropy = 8; return t;
};

/** soft darkening where two surfaces meet; the dark edge is the plane's local bottom */
let AO_TEX: THREE.Texture | null = null;
const aoTex = () => (AO_TEX ??= paint(16, 128, (g) => {
  const gr = g.createLinearGradient(0, 128, 0, 0);
  gr.addColorStop(0, "rgba(20,10,0,1)"); gr.addColorStop(0.3, "rgba(20,10,0,0.42)"); gr.addColorStop(1, "rgba(20,10,0,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 16, 128);
}));
const ao = (p: THREE.Object3D, w: number, h: number, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, opacity = 0.4) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: aoTex(), transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide }));
  m.position.set(x, y, z); m.rotation.set(rx, ry, rz); p.add(m);
};
/** floor and ceiling of a back wall standing at z */
const cornerShade = (p: THREE.Object3D, x0: number, x1: number, z: number, h: number) => {
  const w = x1 - x0, x = (x0 + x1) / 2;
  ao(p, w, 2.2, x, 1.1, z + 0.02, 0, 0, 0, 0.36);
  ao(p, w, 1.8, x, h - 0.9, z + 0.025, 0, 0, Math.PI, 0.34);
  ao(p, w, 1.6, x, 0.015, z + 0.8, Math.PI / 2, 0, 0, 0.5);
};
/** the same picture used as relief */
const relief = (m: THREE.MeshStandardMaterial, scale: number) => { m.bumpMap = m.map; m.bumpScale = scale; return m; };

/** torn boards hinged on the rim of a square hole, bent the way the ball went (`lift` in degrees: + up, - hanging) */
const flaps = (p: THREE.Object3D, hole: { x: number; z: number; half: number }, y: number, seed: number, cols: string[], lift: [number, number], front: [number, number] = lift) => {
  const r = rng(seed), mats = cols.map((c) => flat(c, 0.85)), raw = flat("#d9b888", 0.95);
  for (let side = 0; side < 4; side++) for (let i = 0; i < 4; i++) {
    const n = [[-1, 0], [1, 0], [0, -1], [0, 1]][side], t = -hole.half + (i + 0.5) * (hole.half / 2) + (r() - 0.5) * 0.2;
    const range = side === 3 ? front : lift, a = THREE.MathUtils.degToRad(range[0] + r() * (range[1] - range[0]));
    const len = hole.half * (0.28 + r() * 0.5), wid = 0.18 + r() * 0.2;
    const g = new THREE.Group(); g.position.set(hole.x + n[0] * hole.half + (n[0] ? 0 : t), y, hole.z + n[1] * hole.half + (n[1] ? 0 : t));
    g.rotation.y = Math.atan2(n[1], -n[0]); p.add(g);
    const arm = new THREE.Group(); arm.rotation.z = a; g.add(arm);
    box(arm, mats[Math.floor(r() * mats.length)], len, 0.11, wid, len / 2, 0, (r() - 0.5) * 0.1);
    for (let k = 0; k < 3; k++) {   // splintered end
      const tip = mesh(arm, new THREE.ConeGeometry(wid * 0.17, 0.2 + r() * 0.3, 4), raw, len + 0.1, 0, (k - 1) * wid * 0.32);
      tip.rotation.z = -Math.PI / 2;
    }
  }
};

/** mottled paint: a flat colour never reads as a wall */
const plaster = (base: string, seed: number, repeat: [number, number] = [3, 2]) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,240,210,0.07)" : "rgba(60,35,10,0.06)"; g.fillRect(r() * 512, r() * 512, 1 + r() * 6, 1 + r() * 4); }
}, repeat);

/** a slab in the x/z plane with an optional square hole, built from four boxes */
const slab = (p: THREE.Object3D, mats: THREE.Material | THREE.Material[], y: number, thick: number, x0: number, x1: number, z0: number, z1: number, hole: { x: number; z: number; half: number } | null) => {
  const part = (ax: number, bx: number, az: number, bz: number) => {
    if (bx - ax <= 0.01 || bz - az <= 0.01) return;
    const m = box(p, mats, bx - ax, thick, bz - az, (ax + bx) / 2, y, (az + bz) / 2, false), pos = m.geometry.getAttribute("position"), uv = m.geometry.getAttribute("uv");
    for (let i = 8; i < 16; i++) uv.setXY(i, (pos.getX(i) + m.position.x) / 9, (pos.getZ(i) + m.position.z) / 9); // top and bottom faces
  };
  if (!hole) return part(x0, x1, z0, z1);
  const { x, z, half } = hole;
  part(x0, x - half, z0, z1); part(x + half, x1, z0, z1); part(x - half, x + half, z0, z - half); part(x - half, x + half, z + half, z1);
};

/** broken boards and plaster teeth round a square hole */
const jagged = (p: THREE.Object3D, hole: { x: number; z: number; half: number }, y: number, color: string, seed: number) => {
  const r = rng(seed), m = flat(color, 0.95);
  for (let side = 0; side < 4; side++) for (let i = 0; i < 9; i++) {
    const t = -hole.half + (i + 0.5) * (hole.half * 2 / 9) + (r() - 0.5) * 0.3, len = 0.12 + r() * r() * 0.65, w = 0.06 + r() * 0.1;
    const g = new THREE.ConeGeometry(w, len, 3); g.rotateZ(Math.PI / 2);
    const q = new THREE.Mesh(g, m); q.castShadow = false; q.scale.y = 0.45;
    const edge = hole.half - len / 2 + 0.04;
    if (side === 0) { q.position.set(hole.x - edge, y, hole.z + t); }
    else if (side === 1) { q.position.set(hole.x + edge, y, hole.z + t); q.rotation.y = Math.PI; }
    else if (side === 2) { q.position.set(hole.x + t, y, hole.z - edge); q.rotation.y = -Math.PI / 2; }
    else { q.position.set(hole.x + t, y, hole.z + edge); q.rotation.y = Math.PI / 2; }
    q.rotation.z += (r() - 0.5) * 0.5; p.add(q);
  }
};

const planks = (base: string, seed: number, repeat: [number, number]) => paint(512, 512, (g) => {
  const r = rng(seed), tones = [base, "#8a5a34", "#9c6a3e", "#7c4f2c"];
  for (let y = 0; y < 512; y += 64) for (let x = -r() * 200; x < 512; ) {
    const len = 160 + r() * 240;
    g.fillStyle = tones[Math.floor(r() * tones.length)]; g.fillRect(x, y, len - 3, 61);
    g.strokeStyle = "rgba(50,25,5,0.3)"; g.lineWidth = 1.5;
    for (let k = 0; k < 4; k++) { const yy = y + r() * 60; g.beginPath(); g.moveTo(x, yy); g.bezierCurveTo(x + len * 0.3, yy + 5, x + len * 0.6, yy - 5, x + len, yy); g.stroke(); }
    x += len;
  }
}, repeat);

// ---------------------------------------------------------------- hall
const carpet = () => paint(2048, 2048, (g) => {
  const r = rng(4417);
  g.fillStyle = "#77706c"; g.fillRect(0, 0, 2048, 2048);
  for (let i = 0; i < 90000; i++) { const v = r(); g.fillStyle = v < 0.34 ? "#5d5656" : v < 0.67 ? "#958c86" : "#857a70"; g.fillRect(r() * 2048, r() * 2048, 3 + r() * 5, 2 + r() * 3); }
  for (let y = 0; y < 2048; y += 64) for (let x = (y / 64) % 2 ? 32 : 0; x < 2048; x += 64) { g.fillStyle = "rgba(46,40,44,0.4)"; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); }
  // sunlight through leaves: slanted soft patches
  for (let i = 0; i < 70; i++) {
    const x = 300 + r() * 1500, y = 500 + r() * 800, rx = 30 + r() * 110, ry = 10 + r() * 26;
    g.save(); g.translate(x, y); g.rotate(-0.28 + r() * 0.12); g.scale(rx, ry);
    const gr = g.createRadialGradient(0, 0, 0.2, 0, 0, 1); gr.addColorStop(0, "rgba(255,240,205,0.55)"); gr.addColorStop(1, "rgba(255,240,205,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore();
  }
});

const sunburstClock = (p: THREE.Object3D, x: number, y: number, z: number) => {
  const iron = flat("#3a2a20", 0.5, 0.5), g = new THREE.Group(); g.position.set(x, y, z); p.add(g);
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2, long = i % 2 === 0, len = long ? 1.25 : 0.95;
    const s = box(g, iron, 0.09, len, 0.08, Math.sin(a) * len / 2, Math.cos(a) * len / 2, 0); s.rotation.z = -a;
    mesh(g, new THREE.SphereGeometry(long ? 0.13 : 0.09, 10, 8), iron, Math.sin(a) * len, Math.cos(a) * len, 0);
  }
  mesh(g, new THREE.CylinderGeometry(0.62, 0.62, 0.14, 32), iron, 0, 0, 0.06).rotation.x = Math.PI / 2;
  const face = paint(256, 256, (c) => {
    c.fillStyle = "#efe4c8"; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill();
    c.fillStyle = "#3a2a20"; c.font = "bold 30px Georgia"; c.textAlign = "center"; c.textBaseline = "middle";
    for (let i = 1; i <= 12; i++) { const a = (i / 12) * Math.PI * 2; c.fillText(String(i), 128 + Math.sin(a) * 98, 128 - Math.cos(a) * 98); }
    c.strokeStyle = "#1c120c"; c.lineCap = "round";
    c.lineWidth = 11; c.beginPath(); c.moveTo(128, 128); c.lineTo(168, 96); c.stroke();
    c.lineWidth = 7; c.beginPath(); c.moveTo(128, 128); c.lineTo(122, 44); c.stroke();
  });
  mesh(g, new THREE.CircleGeometry(0.54, 32), std({ map: face, roughness: 0.6 }), 0, 0, 0.14, false);
};

const chair = (p: THREE.Object3D, x: number, z: number, yaw: number) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = yaw; p.add(g);
  const seat = flat("#d98a2e", 0.55), steel = flat("#c4c6cc", 0.35, 0.7);
  soft(g, seat, 1.5, 0.22, 1.4, 0, 1.55, 0, 0.1);
  soft(g, seat, 1.45, 1.1, 0.2, 0, 2.75, -0.68, 0.09).rotation.x = -0.1;
  for (const sx of [-0.6, 0.6]) {
    for (const sz of [-0.55, 0.55]) { const leg = mesh(g, new THREE.CylinderGeometry(0.06, 0.06, 1.55, 8), steel, sx, 0.76, sz); leg.rotation.x = -sz * 0.12; }
    mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 1.2, 8), steel, sx, 2.1, -0.66);
  }
};

export const buildHall = (scene: THREE.Scene, p: HallParams) => {
  const H = HALL_H, Z = -7;
  const floor = mesh(scene, new THREE.PlaneGeometry(40, 40), relief(std({ map: carpet(), roughness: 0.96 }), 0.6), 0, 0, Z + 20, false);
  floor.rotation.x = -Math.PI / 2;

  const tan = relief(std({ map: plaster("#cdb590", 31), roughness: 0.93 }), 0.5), tanDark = relief(std({ map: plaster("#b89d76", 32), roughness: 0.93 }), 0.5);
  const cream = flat("#e8dcc0", 0.7), wood = std({ map: planks("#93704c", 33, [1, 2]), roughness: 0.55, color: "#c8b498" });
  // back wall, with the doorway (x -4.3..-0.7, 6.8 high) and the pass-through window (x 1.2..5.2, y 2.8..7.0)
  const panel = (x0: number, x1: number, y0: number, y1: number, m: THREE.Material = tan) => box(scene, m, x1 - x0, y1 - y0, 0.4, (x0 + x1) / 2, (y0 + y1) / 2, Z - 0.2, false);
  panel(-9, -4.3, 0, H); panel(-4.3, -0.7, 6.8, H); panel(-0.7, 1.2, 0, H, tanDark); panel(1.2, 5.2, 0, 2.8); panel(1.2, 5.2, 7.0, H); panel(5.2, 16, 0, H);
  // the pillar between door and window stands a little proud, like the real room
  box(scene, tanDark, 1.7, H, 0.35, 0.25, H / 2, Z + 0.16, false);
  // left wall, angled into the room
  const left = box(scene, tanDark, 0.4, H + 8, 44, -13.4, H / 2 + 4, 10, false); left.rotation.y = 0.26;
  box(scene, tan, 12, H + 8, 0.4, -14, H / 2 + 4, Z - 0.3, false);
  box(scene, tanDark, 36, 8, 0.4, 0, H + 4.5, Z - 0.45, false);
  box(scene, tan, 0.4, H, 20, 12, H / 2, 2, false);
  for (const [x0, x1] of [[-9, -4.45], [-0.55, 16]]) box(scene, cream, x1 - x0, 0.42, 0.1, (x0 + x1) / 2, 0.21, Z + (x0 < 0 && x1 > 0 ? 0.4 : 0.05), false);

  // doorway: frame, the sunlit corridor behind, the open door leaf and the sun on the jamb
  for (const x of [-4.36, -0.64]) box(scene, wood, 0.24, 6.9, 0.6, x, 3.45, Z - 0.1, false);
  box(scene, wood, 3.96, 0.26, 0.6, -2.5, 6.9, Z - 0.1, false);
  box(scene, glow("#e8d2a4", 0.74), 5.4, 8, 0.1, -2.5, 3.6, Z - 2.6, false);
  box(scene, flat("#c9a46e", 0.9), 0.2, 8, 2.4, -4.6, 3.6, Z - 1.5, false);
  box(scene, glow("#fbeec8", 0.9), 1.2, 6.4, 0.05, -1.5, 3.2, Z - 2.5, false);
  const leaf = new THREE.Group(); leaf.position.set(-4.2, 0, Z + 0.06); leaf.rotation.y = -1.05; scene.add(leaf);
  box(leaf, wood, 3.3, 6.65, 0.2, 1.65, 3.33, 0);
  mesh(leaf, new THREE.SphereGeometry(0.16, 12, 10), flat("#d8b24a", 0.3, 0.8), 2.95, 3.1, 0.22);
  const beam = mesh(scene, new THREE.PlaneGeometry(1.5, 6.6), new THREE.MeshBasicMaterial({ map: paint(64, 256, (g) => { const gr = g.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, "rgba(255,236,190,0)"); gr.addColorStop(0.5, "rgba(255,236,190,0.32)"); gr.addColorStop(1, "rgba(255,236,190,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 256); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }), -2.3, 2.6, Z + 0.5, false);
  beam.rotation.z = -0.85; beam.scale.y = 0.75;

  // pass-through window into the next room
  for (const y of [2.8, 7.0]) box(scene, cream, 4.3, 0.26, 0.7, 3.2, y, Z - 0.1, false);
  for (const x of [1.2, 3.2, 5.2]) box(scene, cream, x === 3.2 ? 0.12 : 0.26, 4.4, x === 3.2 ? 0.3 : 0.7, x, 4.9, Z - 0.1, false);
  box(scene, std({ map: plaster("#8f8372", 34), roughness: 0.95 }), 6, 6, 0.2, 3.2, 4.8, Z - 3, false);
  box(scene, flat("#7c5c40", 0.6), 4.2, 1.2, 1.2, 3.2, 3.0, Z - 1.6, false);
  box(scene, flat("#d8d4ca", 0.4), 4.4, 0.16, 1.4, 3.2, 3.68, Z - 1.6, false);
  for (const x of [2.0, 4.3]) { box(scene, flat("#6f6558", 0.9), 1.7, 1.6, 0.6, x, 5.6, Z - 2.7, false); box(scene, glow("#fff0cc", 0.9), 1.1, 0.1, 0.1, x, 4.7, Z - 2.4, false); }
  box(scene, flat("#e8e6df", 0.3), 0.9, 1.4, 0.5, 4.7, 4.4, Z - 1.9, false);

  // wall dressing: clock, the black panel, a framed hillside, sockets and a switch
  sunburstClock(scene, 3.9, 8.75, Z + 0.1);
  box(scene, flat("#1c1a1c", 0.4), 1.0, 1.15, 0.14, 0.25, 4.4, Z + 0.42, false);
  box(scene, flat("#3a3a40", 0.3, 0.4), 0.8, 0.95, 0.04, 0.25, 4.4, Z + 0.5, false);
  box(scene, flat("#4a3424", 0.5), 3.0, 2.4, 0.16, -6.7, 6.1, Z + 0.08, false);
  mesh(scene, new THREE.PlaneGeometry(2.7, 2.1), std({ roughness: 0.8, map: paint(256, 200, (g) => {
    g.fillStyle = "#a8d0e8"; g.fillRect(0, 0, 256, 200);
    g.fillStyle = "#5c8a3e"; g.beginPath(); g.moveTo(0, 120); g.quadraticCurveTo(70, 60, 150, 118); g.quadraticCurveTo(210, 70, 256, 110); g.lineTo(256, 200); g.lineTo(0, 200); g.fill();
    g.fillStyle = "#3e6a30"; g.fillRect(0, 160, 256, 40); g.fillStyle = "#2f5426"; for (let i = 0; i < 26; i++) { g.beginPath(); g.arc(i * 11, 150 + (i % 3) * 9, 9, 0, 7); g.fill(); }
  }) }), -6.7, 6.1, Z + 0.18, false);
  for (const x of [1.0, 6.4]) box(scene, cream, 0.36, 0.52, 0.06, x, 1.4, Z + (x < 2 ? 0.38 : 0.05), false);

  for (const [x, z, yaw] of [[-7.6, -4.6, 0.5], [-5.9, -5.6, 0.25], [8.0, -5.6, -0.3]] as const) chair(scene, x, z, yaw);

  // lived-in details: exit sign, radiator, noticeboard, water cooler, plant
  box(scene, new THREE.MeshBasicMaterial({ color: "#b4c4b8", map: paint(256, 96, (g) => { g.fillStyle = "#1f8a4a"; g.fillRect(0, 0, 256, 96); g.fillStyle = "#f4fff6"; g.font = "bold 62px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("EXIT", 128, 52); }) }), 1.5, 0.56, 0.16, -2.5, 7.65, Z + 0.1, false);
  const enamel = flat("#e6e0d2", 0.35, 0.2);
  for (let i = 0; i < 13; i++) soft(scene, enamel, 0.2, 1.5, 0.3, 1.9 + i * 0.22, 1.35, Z + 0.3, 0.09);
  for (const y of [0.75, 1.95]) box(scene, enamel, 2.9, 0.16, 0.18, 3.22, y, Z + 0.22, false);
  box(scene, flat("#5a4030", 0.6), 2.7, 2.0, 0.12, 8.4, 5.2, Z + 0.06, false);
  box(scene, std({ map: plaster("#b88a58", 37, [1, 1]), roughness: 1 }), 2.45, 1.75, 0.04, 8.4, 5.2, Z + 0.13, false);
  const nr = rng(38);
  for (let i = 0; i < 7; i++) { const q = box(scene, flat(["#f4f1e8", "#ffe58a", "#bfe0f0", "#f6c0c0"][i % 4], 0.9), 0.5, 0.62, 0.02, 7.55 + (i % 4) * 0.56, 5.6 - Math.floor(i / 4) * 0.8, Z + 0.17, false); q.rotation.z = (nr() - 0.5) * 0.2; }
  box(scene, flat("#d9dde2", 0.35), 1.2, 3.0, 1.0, 6.3, 1.5, Z + 0.6);
  mesh(scene, new THREE.CylinderGeometry(0.5, 0.5, 1.2, 20), std({ color: "#7ec4f0", transparent: true, opacity: 0.6, roughness: 0.1 }), 6.3, 3.6, Z + 0.6, false);
  mesh(scene, new THREE.CylinderGeometry(0.55, 0.4, 0.9, 16), flat("#a85a3a", 0.8), -9.2, 0.45, -5.6);
  for (let i = 0; i < 22; i++) { const l = mesh(scene, new THREE.SphereGeometry(0.4, 10, 8), flat(i % 2 ? "#3e7a40" : "#56924a", 0.85), -9.2 + (nr() - 0.5) * 1.4, 1.3 + nr() * 1.9, -5.6 + (nr() - 0.5) * 1.1); l.scale.set(1, 0.45, 0.65); l.rotation.set(nr(), nr() * 6, nr()); }
  cornerShade(scene, -10.6, -4.45, Z, H); cornerShade(scene, -0.55, 12, Z, H);
  ao(scene, H, 1.3, -1.25, H / 2, Z + 0.03, 0, 0, Math.PI / 2, 0.22); ao(scene, H, 1.3, 1.75, H / 2, Z + 0.03, 0, 0, -Math.PI / 2, 0.22);

  // ceiling: cream underneath, broken floorboards of the room above on top
  const under = std({ map: plaster("#dccaa8", 35, [4, 3]), roughness: 0.95, emissive: "#6a5a42", emissiveIntensity: 0.55 });
  const top = std({ map: planks("#93603a", 36, [1, 1]), roughness: 0.6 });
  const hole = p.hole ? HALL_HOLE : null;
  slab(scene, [under, under, top, under, under, under], H + 0.25, 0.5, -16, 14, Z - 0.4, 9, hole);
  // crown moulding and the two ceiling creases of the real room
  box(scene, cream, 27, 0.3, 0.3, 3.5, H - 0.15, Z + 0.1, false);
  for (const x of [-6.2, 7.4]) box(scene, flat("#b8a482", 0.9), 0.3, 0.2, hole ? 12 : 16, x, H - 0.1, hole ? -1 : 1, false);
  if (hole) { jagged(scene, hole, H + 0.05, "#d8c8a8", 51); jagged(scene, hole, H + 0.45, "#8a5a34", 52); flaps(scene, hole, H + 0.04, 53, ["#dccaa8", "#8a5a34", "#cbb795"], [58, 88]); }
  // ceiling panel seams, stopping short of the hole
  for (let x = -9; x <= 9; x += 3.6) { const cut = !!hole && Math.abs(x - hole.x) < hole.half + 0.3; box(scene, flat("#c2ae8a", 0.9), 0.04, 0.02, cut ? 5 : 15, x, H - 0.01, cut ? -4.4 : 0.6, false); }
  const lamp = new THREE.PointLight("#ffe8c4", 18, 22, 2); lamp.position.set(-2, H - 1.6, 3); scene.add(lamp);
};

// ---------------------------------------------------------------- upstairs: the neighbour's sitting room
const floral = () => paint(512, 512, (g) => {
  const r = rng(88);
  g.fillStyle = "#c9dccb"; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x, 0, 22, 512); }
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
    const cx = x * 64 + 36 + (y % 2) * 32, cy = y * 64 + 32;
    g.fillStyle = "#5c8a5a"; g.beginPath(); g.ellipse(cx - 9, cy + 7, 8, 3.4, -0.7, 0, 7); g.ellipse(cx + 9, cy + 8, 8, 3.4, 0.7, 0, 7); g.fill();
    g.fillStyle = r() < 0.5 ? "#c8667a" : "#d88a5a"; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(cx + Math.cos(k * 1.256) * 6, cy + Math.sin(k * 1.256) * 6, 5, 0, 7); g.fill(); }
    g.fillStyle = "#ffe6a0"; g.beginPath(); g.arc(cx, cy, 3.6, 0, 7); g.fill();
  }
}, [5, 2]);

export const UP_H = 9;
export const UP_HOLE = { x: 0, z: 0.4, half: 1.25 };

export const buildUpstairs = (scene: THREE.Scene, p: UpstairsParams) => {
  const Z = -5, cream = flat("#efe6d0", 0.7), dark = flat("#6a4630", 0.55);
  const wallMat = std({ map: floral(), roughness: 0.92 });
  box(scene, wallMat, 26, UP_H, 0.4, 0, UP_H / 2, Z - 0.2, false);
  for (const x of [-9.5, 9.5]) { const s = box(scene, wallMat, 0.4, UP_H, 14, x, UP_H / 2, 1, false); s.rotation.y = x < 0 ? 0.2 : -0.2; }
  // wainscot
  box(scene, std({ map: planks("#93603a", 41, [6, 1]), color: "#e0c8a8", roughness: 0.6 }), 26, 2.2, 0.12, 0, 1.1, Z + 0.06, false);
  box(scene, cream, 26, 0.18, 0.24, 0, 2.3, Z + 0.1, false);

  const top = relief(std({ map: planks("#a06c42", 42, [1, 1]), roughness: 0.42 }), 0.8), side = flat("#6a4630", 0.9);
  const fhole = p.floorHole ? UP_HOLE : null;
  slab(scene, [side, side, top, side, side, side], -0.25, 0.5, -13, 13, Z, 16, fhole);
  // the rug, torn open where the ball came through
  const rx0 = -4.4, rx1 = 4.4, rz0 = -3.6, rz1 = 3.4;
  const shape = new THREE.Shape([new THREE.Vector2(rx0, -rz1), new THREE.Vector2(rx1, -rz1), new THREE.Vector2(rx1, -rz0), new THREE.Vector2(rx0, -rz0)]);
  if (fhole) { const h = fhole.half + 0.04; shape.holes.push(new THREE.Path([new THREE.Vector2(fhole.x - h, -fhole.z - h), new THREE.Vector2(fhole.x - h, -fhole.z + h), new THREE.Vector2(fhole.x + h, -fhole.z + h), new THREE.Vector2(fhole.x + h, -fhole.z - h)])); }
  const rugGeo = new THREE.ShapeGeometry(shape), rp = rugGeo.getAttribute("position"), ruv = rugGeo.getAttribute("uv");
  for (let i = 0; i < rp.count; i++) ruv.setXY(i, (rp.getX(i) - rx0) / (rx1 - rx0), (rp.getY(i) + rz1) / (rz1 - rz0));
  const rug = mesh(scene, rugGeo, std({ roughness: 1, map: paint(512, 408, (g) => {
    const r = rng(73);
    g.fillStyle = "#7a2f38"; g.fillRect(0, 0, 512, 408);
    for (const [o, c, w] of [[14, "#e2c68c", 8], [30, "#33486a", 14], [48, "#e2c68c", 4]] as const) { g.strokeStyle = c; g.lineWidth = w; g.strokeRect(o, o, 512 - 2 * o, 408 - 2 * o); }
    for (let y = 80; y < 340; y += 52) for (let x = 84; x < 440; x += 58) { g.fillStyle = "#c89a5c"; g.beginPath(); g.moveTo(x, y - 16); g.lineTo(x + 16, y); g.lineTo(x, y + 16); g.lineTo(x - 16, y); g.fill(); g.fillStyle = "#33486a"; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); }
    for (let i = 0; i < 16000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,230,200,0.12)" : "rgba(30,0,10,0.14)"; g.fillRect(r() * 512, r() * 408, 2, 3); }
  }) }), 0, 0.012, 0, false);
  rug.rotation.x = -Math.PI / 2;
  if (fhole) { flaps(scene, fhole, 0.03, 63, ["#a06c42", "#8a5a34", "#b07a48"], [30, 100], [-15, 24]); flaps(scene, { ...fhole, half: fhole.half * 0.96 }, 0.02, 64, ["#7a2f38", "#8a5a34"], [8, 45], [-20, 10]); }
  if (fhole) { jagged(scene, fhole, 0.02, "#b07a48", 61); mesh(scene, new THREE.BoxGeometry(fhole.half * 2, 5, fhole.half * 2), new THREE.MeshBasicMaterial({ color: "#2a1c14", side: THREE.BackSide }), fhole.x, -3, fhole.z, false); }
  const ceil = std({ map: plaster("#e8ddc4", 43, [3, 3]), roughness: 0.95, emissive: "#4a4030", emissiveIntensity: 0.45 });
  const chole = p.ceilingHole ? UP_HOLE : null;
  slab(scene, ceil, UP_H + 0.25, 0.5, -13, 13, Z - 0.4, 9, chole);
  box(scene, cream, 26, 0.3, 0.3, 0, UP_H - 0.15, Z + 0.15, false);
  if (chole) { jagged(scene, chole, UP_H + 0.05, "#d8c8a8", 62); box(scene, glow("#8cc4f2"), 5, 0.1, 5, chole.x, UP_H + 1.4, chole.z, false); }

  // window with sky, frame and curtains
  box(scene, new THREE.MeshBasicMaterial({ map: paint(512, 544, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 400); gr.addColorStop(0, "#5ea4e8"); gr.addColorStop(1, "#d6edfc"); g.fillStyle = gr; g.fillRect(0, 0, 512, 544);
    g.fillStyle = "rgba(255,255,255,0.9)"; for (const [x, y, q] of [[110, 110, 34], [150, 96, 46], [196, 116, 32], [390, 180, 26], [420, 170, 34]]) { g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); }
    g.fillStyle = "#b9785a"; g.fillRect(240, 390, 272, 160); g.fillStyle = "#6a3640"; g.beginPath(); g.moveTo(220, 395); g.lineTo(376, 290); g.lineTo(532, 395); g.fill();
    g.fillStyle = "#e8f0f8"; for (const x of [280, 420]) g.fillRect(x, 430, 52, 62);
    const r = rng(77); for (let i = 0; i < 90; i++) { g.fillStyle = ["#3e7a38", "#54903e", "#6aa448"][i % 3]; g.beginPath(); g.arc(20 + r() * 200, 350 + r() * 200, 16 + r() * 22, 0, 7); g.fill(); }
  }) }), 3.4, 3.6, 0.06, -5.4, 5.2, Z + 0.02, false);
  for (let i = 0; i < 11; i++) soft(scene, flat("#ece6da", 0.35, 0.2), 0.22, 1.5, 0.32, -6.7 + i * 0.26, 1.35, Z + 0.34, 0.1);
  for (const [w, h, x, y] of [[3.8, 0.24, -5.4, 7.1], [3.8, 0.34, -5.4, 3.3], [0.22, 3.8, -7.2, 5.2], [0.22, 3.8, -3.6, 5.2], [0.12, 3.6, -5.4, 5.2], [3.4, 0.12, -5.4, 5.2]]) box(scene, cream, w, h, 0.2, x, y, Z + 0.14, false);
  const red = flat("#b8506a", 0.85);
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) mesh(scene, new THREE.CylinderGeometry(0.17, 0.24, 4.6, 8), red, -5.4 + s * (1.75 + i * 0.22), 5.0, Z + 0.4);
  box(scene, dark, 5.6, 0.14, 0.14, -5.4, 7.45, Z + 0.42, false);
  // wall clock, skirting and corner shade
  mesh(scene, new THREE.CylinderGeometry(0.62, 0.62, 0.16, 32), dark, -1.0, 7.0, Z + 0.1).rotation.x = Math.PI / 2;
  mesh(scene, new THREE.CircleGeometry(0.5, 32), std({ roughness: 0.5, map: paint(128, 128, (g) => { g.fillStyle = "#f4ecd8"; g.fillRect(0, 0, 128, 128); g.strokeStyle = "#2a1c10"; g.lineWidth = 4; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.moveTo(64 + Math.sin(a) * 46, 64 - Math.cos(a) * 46); g.lineTo(64 + Math.sin(a) * 56, 64 - Math.cos(a) * 56); g.stroke(); } g.lineWidth = 6; g.beginPath(); g.moveTo(64, 26); g.lineTo(64, 64); g.lineTo(90, 76); g.stroke(); }) }), -1.0, 7.0, Z + 0.2, false);
  box(scene, dark, 26, 0.34, 0.12, 0, 0.17, Z + 0.14, false);
  cornerShade(scene, -9.5, 9.5, Z + 0.02, UP_H);
  // framed pictures
  for (const [x, y, w, h, c] of [[3.0, 6.4, 1.5, 1.8, "#7a98b8"], [4.9, 5.8, 1.3, 1.1, "#d98a5a"], [1.3, 6.0, 1.1, 1.3, "#6a8a5a"]] as const) {
    box(scene, flat("#d8b24a", 0.4, 0.6), w, h, 0.14, x, y, Z + 0.1, false); box(scene, flat("#f2ead8", 0.8), w - 0.26, h - 0.26, 0.04, x, y, Z + 0.18, false);
    mesh(scene, new THREE.CircleGeometry(Math.min(w, h) * 0.22, 20), flat(c, 0.8), x, y + 0.05, Z + 0.22, false);
    box(scene, flat(c, 0.8), w * 0.45, h * 0.18, 0.02, x, y - h * 0.22, Z + 0.21, false);
  }
  // floor lamp with a warm shade
  mesh(scene, new THREE.CylinderGeometry(0.55, 0.65, 0.18, 24), dark, 6.4, 0.09, -3);
  mesh(scene, new THREE.CylinderGeometry(0.08, 0.08, 5, 10), dark, 6.4, 2.6, -3);
  mesh(scene, new THREE.CylinderGeometry(0.6, 1.1, 1.2, 24, 1, true), std({ color: "#f4dcae", emissive: "#c89850", emissiveIntensity: 0.7, side: THREE.DoubleSide }), 6.4, 5.4, -3, false);
  const lamp = new THREE.PointLight("#ffd8a0", 30, 16, 2); lamp.position.set(6.2, 5.2, -2.4); scene.add(lamp);
  // side table with a teapot, sugar bowl and biscuits
  const tx = 4.1, tz = -0.4;
  mesh(scene, new THREE.CylinderGeometry(1.15, 1.15, 0.18, 32), dark, tx, 2.2, tz);
  mesh(scene, new THREE.CylinderGeometry(0.14, 0.14, 2.1, 12), dark, tx, 1.1, tz);
  mesh(scene, new THREE.CylinderGeometry(0.6, 0.75, 0.14, 24), dark, tx, 0.07, tz);
  mesh(scene, new THREE.CylinderGeometry(0.95, 0.95, 0.03, 32), flat("#f4f0e8", 0.9), tx, 2.31, tz, false);
  const china = flat("#f6f2ea", 0.25);
  const pot = mesh(scene, new THREE.SphereGeometry(0.42, 24, 16), china, tx - 0.3, 2.68, tz); pot.scale.y = 0.85;
  mesh(scene, new THREE.TorusGeometry(0.22, 0.06, 8, 20), china, tx + 0.14, 2.7, tz);
  const spout = mesh(scene, new THREE.CylinderGeometry(0.05, 0.11, 0.5, 10), china, tx - 0.76, 2.76, tz); spout.rotation.z = 0.9;
  mesh(scene, new THREE.SphereGeometry(0.09, 10, 8), flat("#b8506a", 0.4), tx - 0.3, 3.08, tz);
  mesh(scene, new THREE.CylinderGeometry(0.22, 0.17, 0.3, 18), china, tx + 0.45, 2.47, tz + 0.2);
  for (let i = 0; i < 4; i++) mesh(scene, new THREE.CylinderGeometry(0.2, 0.2, 0.07, 14), flat("#c89050", 0.8), tx + 0.1 + (i % 2) * 0.2, 2.36 + i * 0.05, tz + 0.55);
  // bookshelf and a plant
  box(scene, dark, 3.2, 5.6, 0.7, -8.0, 2.8, -3.8);
  const r = rng(71);
  for (let s = 0; s < 4; s++) for (let x = -9.4; x < -6.7; ) { const w = 0.18 + r() * 0.18, h = 0.7 + r() * 0.4; box(scene, flat(["#8a3a3a", "#3a5a7a", "#5a7a4a", "#c8a050", "#6a4a7a"][Math.floor(r() * 5)], 0.8), w, h, 0.5, x + w / 2, 0.5 + s * 1.25 + h / 2, -3.55, false); x += w + 0.03; }
  mesh(scene, new THREE.CylinderGeometry(0.6, 0.45, 1.0, 16), flat("#a85a3a", 0.8), 8.0, 0.5, -1.6);
  for (let i = 0; i < 16; i++) { const l = mesh(scene, new THREE.SphereGeometry(0.42, 10, 8), flat(i % 2 ? "#3e7a40" : "#56924a", 0.85), 8 + (r() - 0.5) * 1.3, 1.5 + r() * 1.5, -1.6 + (r() - 0.5) * 1.1); l.scale.set(1, 0.5, 0.7); l.rotation.set(r(), r() * 6, r()); }
};

// ---------------------------------------------------------------- rooftop: the house from outside
const bricks = (base: string, seed: number, repeat: [number, number]) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = "#cdbfae"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 16; i++) for (let k = -1; k < 8; k++) {
    const x = k * 64 + (i % 2) * 32 + 2, y = i * 32 + 2;
    g.fillStyle = base; g.fillRect(x, y, 60, 28);
    g.fillStyle = r() < 0.5 ? `rgba(255,220,190,${0.06 + r() * 0.2})` : `rgba(40,10,0,${0.06 + r() * 0.26})`; g.fillRect(x, y, 60, 28);
    g.fillStyle = "rgba(40,10,0,0.28)"; g.fillRect(x, y + 24, 60, 4);
  }
  for (let i = 0; i < 4000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,240,220,0.14)" : "rgba(30,10,0,0.16)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
}, repeat);
const tiles = (base: string, dark: string, repeat: [number, number]) => paint(512, 512, (g) => {
  const r = rng(907);
  g.fillStyle = dark; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 9; y++) for (let x = -1; x < 9; x++) {
    const px = x * 64 + (y % 2) * 32, py = y * 64;
    const gr = g.createLinearGradient(0, py, 0, py + 70); gr.addColorStop(0, dark); gr.addColorStop(1, base);
    g.fillStyle = gr; g.beginPath(); g.moveTo(px + 2, py); g.lineTo(px + 62, py); g.lineTo(px + 62, py + 46); g.quadraticCurveTo(px + 32, py + 78, px + 2, py + 46); g.fill();
    g.fillStyle = r() < 0.5 ? `rgba(255,235,220,${r() * 0.16})` : `rgba(20,0,0,${r() * 0.24})`; g.fillRect(px + 4, py, 56, 52);
  }
}, repeat);

/** window glass in daylight: the sky reflected, a curtain at each side */
let GLASS: THREE.MeshStandardMaterial | null = null;
const glassMat = () => (GLASS ??= std({ roughness: 0.12, metalness: 0.15, emissive: "#242a30", map: paint(256, 280, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 280); gr.addColorStop(0, "#8fc0ea"); gr.addColorStop(0.45, "#4a7196"); gr.addColorStop(1, "#22384c"); g.fillStyle = gr; g.fillRect(0, 0, 256, 280);
  g.fillStyle = "#e9d9bc"; for (const [x0, x1] of [[0, 62], [256, 194]]) { g.beginPath(); g.moveTo(x0, 0); g.lineTo(x1, 0); g.quadraticCurveTo((x0 + x1) / 2, 150, x0, 230); g.fill(); }
  g.fillStyle = "rgba(255,255,255,0.28)"; for (const [x, w] of [[60, 34], [112, 12]]) { g.beginPath(); g.moveTo(x, 280); g.lineTo(x + 100, 0); g.lineTo(x + 100 + w, 0); g.lineTo(x + w, 280); g.fill(); }
}) }));

const windowAt = (p: THREE.Object3D, x: number, y: number, z: number, shutters: THREE.Material, planter: boolean) => {
  const cream = flat("#efe8d8", 0.6), stone = flat("#cfc6b6", 0.85);
  box(p, cream, 2.3, 2.6, 0.22, x, y, z + 0.06); box(p, glassMat(), 1.95, 2.25, 0.08, x, y, z + 0.18, false);
  box(p, cream, 0.11, 2.25, 0.07, x, y, z + 0.24); box(p, cream, 1.95, 0.11, 0.07, x, y + 0.1, z + 0.24);
  box(p, stone, 2.8, 0.24, 0.55, x, y - 1.42, z + 0.24); box(p, stone, 2.6, 0.34, 0.3, x, y + 1.45, z + 0.12);
  for (const s of [-1, 1]) { box(p, shutters, 0.66, 2.5, 0.12, x + s * 1.52, y, z + 0.08); for (let k = 0; k < 9; k++) box(p, shutters, 0.54, 0.09, 0.07, x + s * 1.52, y - 1.0 + k * 0.25, z + 0.17, false); }
  if (planter) {
    box(p, flat("#7a4a30", 0.8), 2.3, 0.42, 0.55, x, y - 1.7, z + 0.34);
    const r = rng(Math.round(x * 13 + y * 7) + 400);
    for (let i = 0; i < 22; i++) mesh(p, new THREE.IcosahedronGeometry(0.11 + r() * 0.1, 0), flat(["#3e7a38", "#54903e", "#d8506a", "#f0d050"][i % 4], 0.85), x - 1 + r() * 2, y - 1.45 + r() * 0.22, z + 0.3 + r() * 0.3);
  }
};

const house = (p: THREE.Object3D, x: number, z: number, w: number, h: number, d: number, rise: number, wall: THREE.Material, roof: THREE.Material, main: boolean, trim = "#3f6a58") => {
  box(p, wall, w, h, d, x, h / 2, z - d / 2);
  box(p, flat("#8d857a", 0.95), w + 0.3, 0.8, d + 0.3, x, 0.4, z - d / 2);
  // pitched roof: two slopes, two gables, a ridge, fascia boards and gutters with downpipes
  const half = d / 2 + 0.6, len = Math.hypot(half, rise), a = Math.atan2(rise, half);
  for (const s of [1, -1]) { const q = box(p, roof, w + 1, 0.3, len, x, h + rise / 2, z - d / 2 + s * half / 2); q.rotation.x = s * a; }
  const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, rise - 0.25)]);
  for (const s of [-1, 1]) { const g = mesh(p, new THREE.ExtrudeGeometry(tri, { depth: 0.2, bevelEnabled: false }), wall, x + s * (w / 2 - 0.1), h, z - d / 2); g.rotation.y = Math.PI / 2; }
  box(p, flat("#5a3a30", 0.8), w + 1.1, 0.3, 0.4, x, h + rise + 0.1, z - d / 2);
  const cream = flat("#efe8d8", 0.6), zinc = flat("#aab0b6", 0.35, 0.6), shut = flat(trim, 0.65);
  box(p, cream, w + 1.1, 0.3, 0.14, x, h - 0.02, z + 0.56);
  const gut = mesh(p, new THREE.CylinderGeometry(0.17, 0.17, w + 1.1, 12), zinc, x, h - 0.2, z + 0.68); gut.rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) mesh(p, new THREE.CylinderGeometry(0.11, 0.11, h - 0.3, 10), zinc, x + s * (w / 2 - 0.35), (h - 0.3) / 2, z + 0.22);
  ao(p, w, 1.4, x, h - 0.9, z + 0.02, 0, 0, Math.PI, 0.45);
  for (const wy of [h * 0.3, h * 0.72]) for (let wx = -w / 2 + 2.4, i = 0; wx < w / 2 - 1.5; wx += 4.4, i++) {
    if (main && i === 1 && wy < h / 2) continue; // the front door stands there
    windowAt(p, x + wx, wy, z, shut, main && wy < h / 2);
  }
  if (!main) return;
  // front door with a little porch, steps and a knob
  const dx = x - w / 2 + 6.8, door = flat("#8a3a30", 0.55);
  box(p, cream, 2.7, 4.7, 0.26, dx, 2.55, z + 0.08); box(p, door, 2.15, 4.3, 0.14, dx, 2.4, z + 0.24);
  for (const [py, ph] of [[3.5, 1.3], [1.5, 1.7]]) for (const s of [-1, 1]) box(p, flat("#74302a", 0.55), 0.78, ph, 0.08, dx + s * 0.48, py, z + 0.33, false);
  mesh(p, new THREE.SphereGeometry(0.12, 12, 10), flat("#d8b24a", 0.3, 0.8), dx + 0.82, 2.4, z + 0.42);
  for (const s of [1, -1]) { const q = box(p, roof, 1.9, 0.18, 1.7, dx + s * 0.82, 5.55, z + 0.75); q.rotation.z = -s * 0.42; }
  for (const s of [-1, 1]) box(p, cream, 0.2, 5.1, 0.2, dx + s * 1.55, 2.55, z + 1.45);
  for (let i = 0; i < 3; i++) box(p, flat("#b4ab9e", 0.9), 3.6 - i * 0.3, 0.2, 2.2 - i * 0.55, dx, 0.1 + i * 0.2, z + 1.1 - i * 0.28);
};

/** leaves as hundreds of small clumps, one draw per colour */
const foliage = (p: THREE.Object3D, seed: number, clumps: [number, number, number, number, number][]) => {
  const r = rng(seed), geo = new THREE.IcosahedronGeometry(1, 0), cols = ["#356d31", "#4c8a39", "#64a043"];
  const all: { c: number; m: THREE.Matrix4 }[] = [], o = new THREE.Object3D();
  for (const [x, y, z, rad, n] of clumps) for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, a = r() * 6.283, rr = rad * Math.cbrt(r()), q = Math.sqrt(1 - u * u);
    o.position.set(x + Math.cos(a) * q * rr, y + u * rr * 0.82, z + Math.sin(a) * q * rr);
    o.scale.setScalar(rad * (0.13 + r() * 0.13)); o.rotation.set(r() * 3, r() * 3, r() * 3); o.updateMatrix();
    all.push({ c: u > 0.35 ? 2 : u < -0.3 ? 0 : 1, m: o.matrix.clone() });
  }
  cols.forEach((c, k) => {
    const list = all.filter((q) => q.c === k), im = new THREE.InstancedMesh(geo, std({ color: c, roughness: 0.92, flatShading: true }), list.length);
    list.forEach((q, i) => im.setMatrixAt(i, q.m)); im.castShadow = true; im.receiveShadow = true; p.add(im);
  });
};

/** where the ball leaves the roof of the main house */
export const ROOF_EXIT: [number, number, number] = [0, 14.6, -2.6];

export const buildRooftop = (scene: THREE.Scene, p: RooftopParams) => {
  const grass = std({ roughness: 0.95, map: paint(512, 512, (g) => { const r = rng(91); g.fillStyle = "#5e8c3c"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 16000; i++) { g.fillStyle = ["#4c7630", "#74a44c", "#688f3a", "#56802f"][Math.floor(r() * 4)]; g.fillRect(r() * 512, r() * 512, 2, 6); } }, [14, 14]) });
  const floor = mesh(scene, new THREE.PlaneGeometry(240, 240), grass, 0, 0, -40, false); floor.rotation.x = -Math.PI / 2;
  const brick = relief(std({ map: bricks("#a8493a", 92, [3, 2.4]), roughness: 0.9 }), 1.2), roof = relief(std({ map: tiles("#8a4a52", "#4a2832", [4, 2]), roughness: 0.62 }), 2);
  house(scene, 0, 0, 14, 11, 8, 4.6, brick, roof, true);
  if (p.hole) {   // the torn patch on the front slope: dark attic, rafters, tiles thrown open
    const a = Math.atan2(4.6, 4.6), c = new THREE.Group(); c.position.set(ROOF_EXIT[0], 11 + 4.6 / 2 + 0.42, -1.75); c.rotation.x = a; scene.add(c);
    box(c, glow("#1a0e10"), 3.6, 0.12, 3.2, 0, 0, 0, false);
    for (const x of [-1.0, 0.1, 1.15]) box(c, flat("#9a6a42", 0.8), 0.2, 0.16, 3.2, x, 0.09, 0, false);
    jagged(c, { x: 0, z: 0, half: 1.7 }, 0.2, "#8a5a34", 93);
    flaps(c, { x: 0, z: 0, half: 1.7 }, 0.2, 94, ["#8a4a52", "#6a3640", "#9a6a42"], [25, 105]);
    const r = rng(95);
    for (let i = 0; i < 26; i++) { const an = r() * 6.28, d = 2 + r() * 1.7, q = box(c, flat(r() < 0.5 ? "#8a4a52" : "#6a3640", 0.7), 0.5, 0.09, 0.62, Math.cos(an) * d, 0.3, Math.sin(an) * d * 0.7, false); q.rotation.set((r() - 0.5) * 0.9, r() * 3, (r() - 0.5) * 0.9); }
  }
  const siding = (c: string, s: number) => relief(std({ map: plaster(c, s, [3, 3]), roughness: 0.9 }), 0.6);
  const slate = (c: string, d: string) => relief(std({ map: tiles(c, d, [3, 2]), roughness: 0.62 }), 1.6);
  house(scene, -18, -8, 11, 8, 8, 3.6, siding("#d8c498", 94), slate("#4a6a8a", "#24384c"), false, "#7a4a3a");
  house(scene, 19, -10, 12, 9, 8, 4, siding("#8ab0a0", 95), slate("#6a6a72", "#34343c"), false, "#f0e8d8");
  house(scene, -36, -24, 12, 9, 8, 4, siding("#c89a8a", 96), slate("#8a5a3a", "#44281a"), false, "#4a5a7a");
  house(scene, 34, -30, 14, 10, 8, 4, siding("#b8b0d0", 97), slate("#4a6a5a", "#22382c"), false, "#f0e8d8");
  house(scene, 4, -46, 12, 10, 8, 4, siding("#e0d0a8", 98), slate("#7a4a4a", "#3c2020"), false);
  // trees and shrubs
  const trunk = flat("#6a4a32", 0.95), r = rng(99), crowns: [number, number, number, number, number][] = [];
  for (const [x, z, k] of [[-10.6, -2, 1], [11, -1, 0.9], [-27, -10, 1.3], [28, -14, 1.2], [-12, -30, 1.5], [15, -34, 1.6], [-48, -40, 1.8], [46, -46, 1.8]] as const) {
    mesh(scene, new THREE.CylinderGeometry(0.28 * k, 0.48 * k, 4.4 * k, 10), trunk, x, 2.2 * k, z);
    for (const s of [-1, 1]) { const b = mesh(scene, new THREE.CylinderGeometry(0.1 * k, 0.17 * k, 2 * k, 8), trunk, x + s * 0.55 * k, 4.4 * k, z); b.rotation.z = -s * 0.65; }
    crowns.push([x, 5.9 * k, z, 2.0 * k, 110], [x - 1.3 * k, 5.0 * k, z + 0.3, 1.35 * k, 55], [x + 1.35 * k, 5.2 * k, z - 0.2, 1.3 * k, 55]);
  }
  for (const x of [-6.6, -5.5, 2.9, 4.2, 5.6, 6.8]) crowns.push([x, 0.75, 0.9, 0.85, 60]);
  foliage(scene, 101, crowns);
  // lawn tufts near the camera
  const tuft = new THREE.InstancedMesh(new THREE.ConeGeometry(0.06, 0.4, 4), std({ color: "#6a9a42", roughness: 1 }), 1400), o = new THREE.Object3D();
  for (let i = 0; i < 1400; i++) { o.position.set(-24 + r() * 48, 0.16, 0.6 + r() * 6); o.rotation.set((r() - 0.5) * 0.5, r() * 6, (r() - 0.5) * 0.5); o.scale.setScalar(0.6 + r() * 0.8); o.updateMatrix(); tuft.setMatrixAt(i, o.matrix); }
  scene.add(tuft);
  // path to the door, pavement and street
  for (let z = 1.8; z < 9; z += 1.15) box(scene, flat("#c2bbae", 0.95), 2.2, 0.08, 1.0, -0.2, 0.05, z, false);
  for (let x = -30; x <= 30; x += 2.4) box(scene, flat(Math.round(x / 2.4) % 2 ? "#bcb6ac" : "#b2aca2", 0.95), 2.34, 0.16, 3.0, x, 0.08, 9.4, false);
  box(scene, flat("#45474c", 0.9), 120, 0.1, 10, 0, 0.02, 16.2, false);
  for (let x = -40; x <= 40; x += 4.4) box(scene, flat("#e8e2c8", 0.8), 2.2, 0.02, 0.22, x, 0.09, 16.2, false);
  // chimney with a cap and pots, aerial, picket fence with a gate gap
  box(scene, brick, 1.3, 3.2, 1.3, -4.6, 15, -4.4); box(scene, flat("#b4ab9e", 0.9), 1.65, 0.24, 1.65, -4.6, 16.7, -4.4);
  for (const s of [-0.3, 0.3]) mesh(scene, new THREE.CylinderGeometry(0.17, 0.21, 0.55, 12), flat("#b5643c", 0.85), -4.6 + s, 17.1, -4.4);
  box(scene, flat("#4a4a52", 0.5, 0.6), 0.1, 2.4, 0.1, 4.8, 16.6, -4);
  for (const y of [17.2, 17.7]) box(scene, flat("#4a4a52", 0.5, 0.6), 1.4, 0.08, 0.08, 4.8, y, -4);
  const picket = flat("#efe8d8", 0.7);
  for (let x = -30; x <= 30; x += 0.62) {
    if (x > -1.7 && x < 1.3) continue;
    box(scene, picket, 0.24, 1.8, 0.12, x, 0.9, 7); mesh(scene, new THREE.ConeGeometry(0.17, 0.28, 4), picket, x, 1.94, 7).rotation.y = Math.PI / 4;
  }
  for (const y of [0.55, 1.4]) for (const [x0, x1] of [[-30, -1.7], [1.3, 30]]) box(scene, picket, x1 - x0, 0.15, 0.08, (x0 + x1) / 2, y, 6.9);
};
