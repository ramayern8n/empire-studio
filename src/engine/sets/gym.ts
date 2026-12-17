// A school gym for basketball, seen from the sideline: a glossy maple floor with painted lines, the dark blue pleated
// curtain behind the court (z = -16), a pale wall with padding on the right, a scoreboard and ceiling lamps.
// The hoop is NOT part of the set: it is the `hoop` effect, because it moves. Floor at y = 0, camera side = +z.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export type GymParams = { scoreboard: boolean; score: [string, string]; bench: boolean };
export const GYM_DEFAULTS: GymParams = { scoreboard: true, score: ["59", "61"], bench: true };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas); t.anisotropy = 8; return t; };

// the floor texture covers x -30..30, z -16..28 (60 x 44 studs)
const W = 60, D = 44, Z0 = -16, PX = 34;
const floorTexture = () => paint(W * PX, D * PX, (g) => {
  const r = rng(2024), X = (x: number) => (x + W / 2) * PX, Y = (z: number) => (z - Z0) * PX;
  g.fillStyle = "#c98f45"; g.fillRect(0, 0, W * PX, D * PX);
  // strips of maple running left to right, in random lengths and tones
  const strip = 0.55 * PX, tones = ["#d39a4c", "#c78a3f", "#dca657", "#bd8038", "#cf9548", "#d9a052"];
  for (let y = 0; y < D * PX; y += strip) for (let x = -r() * 8 * PX; x < W * PX; ) {
    const len = (3 + r() * 7) * PX;
    g.fillStyle = tones[Math.floor(r() * tones.length)]; g.fillRect(x, y, len - 1.5, strip - 1.5);
    g.strokeStyle = "rgba(110,60,20,0.16)"; g.lineWidth = 1;
    for (let k = 0; k < 4; k++) { const yy = y + r() * strip; g.beginPath(); g.moveTo(x, yy); g.bezierCurveTo(x + len * 0.3, yy + 3, x + len * 0.6, yy - 3, x + len, yy + 1); g.stroke(); }
    x += len;
  }
  const line = (w: number, c: string) => { g.strokeStyle = c; g.lineWidth = w * PX; };
  // the painted key under the hoop and the arcs
  g.fillStyle = "rgba(24,38,92,0.88)"; g.fillRect(X(-4.6), Y(-14), 9.2 * PX, 10 * PX);
  line(0.22, "#f4efe4"); g.strokeRect(X(-4.6), Y(-14), 9.2 * PX, 10 * PX);
  g.beginPath(); g.arc(X(0), Y(-4), 3.4 * PX, 0, Math.PI * 2); g.stroke();
  line(0.2, "#1c2a62");
  g.beginPath(); g.moveTo(X(-13), Y(-14)); g.lineTo(X(-13), Y(-10)); g.ellipse(X(0), Y(-10), 13 * PX, 13 * PX, 0, Math.PI, 0, true); g.lineTo(X(13), Y(-14)); g.stroke();
  line(0.3, "#f4efe4"); g.beginPath(); g.moveTo(0, Y(-14)); g.lineTo(W * PX, Y(-14)); g.stroke();                       // baseline
  line(0.24, "#f4efe4"); g.beginPath(); g.moveTo(0, Y(12)); g.lineTo(W * PX, Y(12)); g.stroke();                        // half court
  g.beginPath(); g.arc(X(0), Y(12), 5 * PX, 0, Math.PI * 2); g.stroke();
  line(0.18, "#8c1f28"); g.beginPath(); g.moveTo(X(-22), Y(-16)); g.lineTo(X(-6), Y(28)); g.moveTo(X(22), Y(-16)); g.lineTo(X(8), Y(28)); g.stroke(); // the other sport's lines
  // varnish: the curtain and the lamps mirrored as soft bands and streaks
  const back = g.createLinearGradient(0, 0, 0, Y(-7)); back.addColorStop(0, "rgba(14,22,66,0.55)"); back.addColorStop(1, "rgba(14,22,66,0)");
  g.fillStyle = back; g.fillRect(0, 0, W * PX, Y(-7));
  for (const x of [-17, -9, -1, 7, 15]) {
    for (const [z, len] of [[-6, 7], [6, 10]] as const) {
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, 1); gr.addColorStop(0, "rgba(255,250,230,0.42)"); gr.addColorStop(1, "rgba(255,250,230,0)");
      g.save(); g.translate(X(x + (r() - 0.5) * 2), Y(z)); g.scale(0.9 * PX, len * PX * 0.5); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 1, 0, Math.PI * 2); g.fill(); g.restore();
    }
  }
});

/** a pleated curtain: a wavy sheet, darker in the folds by the lighting alone */
const curtain = (scene: THREE.Object3D, x0: number, x1: number, h: number, z: number) => {
  const w = x1 - x0, g = new THREE.PlaneGeometry(w, h, Math.round(w * 9), 8), pos = g.getAttribute("position");
  const col: number[] = [], c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), a = x * 4.2 + Math.sin(x * 0.9) * 0.8, drop = 1 - (y + h / 2) / h;
    pos.setZ(i, Math.sin(a) * (0.22 + 0.16 * drop));
    c.set("#1b2a6e").multiplyScalar(0.82 + 0.3 * Math.max(0, Math.sin(a)) + 0.05 * Math.sin(x * 1.7));
    col.push(c.r, c.g, c.b);
  }
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  mesh(scene, g, std({ vertexColors: true, roughness: 0.92, side: THREE.DoubleSide }), (x0 + x1) / 2, h / 2, z);
  box(scene, std({ color: "#8a8e98", roughness: 0.4, metalness: 0.6 }), w, 0.3, 0.3, (x0 + x1) / 2, h + 0.15, z);
};

const scoreTexture = (a: string, b: string) => paint(512, 256, (g) => {
  g.fillStyle = "#101014"; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = "#c8ccd4"; g.lineWidth = 10; g.strokeRect(5, 5, 502, 246);
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillStyle = "#e8ecf4"; g.font = "bold 40px Arial"; g.fillText("HOME", 128, 50); g.fillText("GUEST", 384, 50);
  g.fillStyle = "#ffb627"; g.font = "bold 138px Arial"; g.fillText(a, 128, 158); g.fillText(b, 384, 158);
});

export const buildGym = (scene: THREE.Scene, p: GymParams) => {
  const floor = mesh(scene, new THREE.PlaneGeometry(W, D), std({ map: floorTexture(), roughness: 0.34, metalness: 0.0 }), 0, 0, Z0 + D / 2);
  floor.rotation.x = -Math.PI / 2;
  const wall = std({ color: "#d9d6cc", roughness: 0.95 }), pad = std({ color: "#20306a", roughness: 0.75 }), dark = std({ color: "#1a1c24", roughness: 0.9 });
  box(scene, wall, 64, 30, 0.6, 0, 15, Z0 - 1.6);
  curtain(scene, -30, 9.5, 17, Z0 + 0.15);
  // padded wall and a double door to the right of the curtain
  for (let x = 10.6; x < 30; x += 2.3) box(scene, pad, 2.2, 4.6, 0.3, x, 2.3, Z0 - 1.15);
  box(scene, std({ color: "#6a4a34", roughness: 0.6 }), 4, 6.4, 0.2, 17, 3.2, Z0 - 0.95);
  box(scene, dark, 0.08, 6.4, 0.24, 17, 3.2, Z0 - 0.93);
  for (const s of [-1, 1]) box(scene, std({ color: "#c8ccd4", metalness: 0.7, roughness: 0.3 }), 0.14, 0.9, 0.14, 17 + s * 0.45, 3, Z0 - 0.8);
  // high windows and roof beams
  for (const x of [13, 19, 25]) box(scene, new THREE.MeshBasicMaterial({ color: new THREE.Color("#cfe2ff").multiplyScalar(1.05) }), 3.4, 2.2, 0.1, x, 17.5, Z0 - 1.25);
  const beam = std({ color: "#8d8f9a", roughness: 0.6, metalness: 0.4 });
  for (const z of [-10, 4]) box(scene, beam, 64, 0.6, 0.5, 0, 22, z);
  for (const x of [-16, -8, 0, 8, 16]) for (const z of [-10, 4]) {
    box(scene, dark, 2.2, 0.4, 1.4, x, 21.5, z);
    box(scene, new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff6e0").multiplyScalar(1.6) }), 1.9, 0.12, 1.1, x, 21.25, z);
  }
  if (p.scoreboard) {
    const s = mesh(scene, new THREE.PlaneGeometry(5.2, 2.6), new THREE.MeshBasicMaterial({ map: scoreTexture(p.score[0], p.score[1]) }), 13, 12.5, Z0 - 1.22);
    s.name = "scoreboard";
  }
  if (p.bench) { // a bench with bags and bottles along the back
    const wood = std({ color: "#a06c38", roughness: 0.6 }), r = rng(91);
    for (const x0 of [-13, 11]) {
      box(scene, wood, 6, 0.25, 1.1, x0, 1.3, -14.6).castShadow = true;
      for (const dx of [-2.6, 2.6]) box(scene, dark, 0.2, 1.3, 0.9, x0 + dx, 0.65, -14.6);
      for (let i = 0; i < 3; i++) box(scene, std({ color: ["#a8262e", "#222630", "#2a6a4a"][i], roughness: 0.8 }), 0.9 + r() * 0.5, 0.6, 0.7, x0 - 1.8 + i * 1.8, 1.72, -14.6);
      for (let i = 0; i < 4; i++) mesh(scene, new THREE.CylinderGeometry(0.13, 0.13, 0.7, 10), std({ color: "#9ad0f0", roughness: 0.3 }), x0 - 2.4 + i * 1.6 + r(), 0.35, -13.6);
    }
  }
};
