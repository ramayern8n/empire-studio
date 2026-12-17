// The side of a suburban house in soft daylight: a white stucco wall with big windows, a concrete walk in front of
// it and a strip of lawn toward the lens (funny-remix beetle bike). The wall faces +z at WALL_Z and runs along x;
// past its far end (x < END_X) there is a picket fence and trees. A lawn chair stands against the wall at CHAIR.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export const WALL_Z = -3.6, END_X = -44, WALK_EDGE = 8.6, CHAIR = [-20, -1.9] as const, CHAIR_SEAT = 0.9;
export type HouseSidewalkParams = { chair: boolean };
export const HOUSE_SIDEWALK_DEFAULTS: HouseSidewalkParams = { chair: true };

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const tiled = (t: THREE.Texture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };

/** dabbed plaster: many small light and dark flecks */
const stucco = (seed: number, base: string, bump = false) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = bump ? "#808080" : base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5200; i++) {
    const x = r() * 512, y = r() * 512, s = 1.5 + r() * r() * 6, light = r() < 0.55;
    g.fillStyle = light ? `rgba(255,255,255,${bump ? 0.5 : 0.35})` : `rgba(${bump ? "0,0,0" : "150,128,96"},${bump ? 0.4 : 0.08})`;
    g.beginPath(); g.ellipse(x, y, s, s * 0.7, r() * 3, 0, Math.PI * 2); g.fill();
  }
});
const concrete = () => paint(1024, 1024, (g) => {
  const r = rng(17);
  g.fillStyle = "#b9b2a8"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "90,82,72" : "230,224,214"},${0.03 + r() * 0.07})`; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 30 + r() * 120, 20 + r() * 80, r() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 26000; i++) { g.fillStyle = ["rgba(70,64,56,0.35)", "rgba(255,250,240,0.45)", "rgba(140,128,112,0.4)"][Math.floor(r() * 3)]; g.fillRect(r() * 1024, r() * 1024, 1 + r() * 2.6, 1 + r() * 2.6); }
  g.strokeStyle = "rgba(60,54,46,0.75)"; g.lineWidth = 7; g.strokeRect(0, -20, 1024, 1064);              // the joint between slabs
  g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 3; g.strokeRect(7, -20, 1010, 1064);
});
/** what the glass shows: a dim room with a tied curtain on each side, and sky and trees mirrored on it */
const pane = (seed: number) => paint(512, 640, (g) => {
  const r = rng(seed);
  const sky = g.createLinearGradient(0, 0, 0, 640); sky.addColorStop(0, "#a9c8e6"); sky.addColorStop(0.42, "#6f8fa6"); sky.addColorStop(1, "#2b3540");
  g.fillStyle = sky; g.fillRect(0, 0, 512, 640);
  for (let i = 0; i < 260; i++) { g.fillStyle = ["rgba(58,96,62,0.5)", "rgba(86,128,78,0.4)", "rgba(40,66,48,0.5)"][Math.floor(r() * 3)]; g.beginPath(); g.arc(r() * 512, 260 + r() * r() * 200, 10 + r() * 30, 0, Math.PI * 2); g.fill(); }
  for (const m of [0, 1]) { // curtains: cream cloth gathered at the sides by a tie
    g.save(); if (m) { g.translate(512, 0); g.scale(-1, 1); }
    g.fillStyle = "#e9ddc2"; g.beginPath(); g.moveTo(0, 0); g.lineTo(150, 0); g.bezierCurveTo(140, 210, 60, 300, 44, 390); g.bezierCurveTo(70, 470, 104, 560, 112, 640); g.lineTo(0, 640); g.fill();
    g.strokeStyle = "rgba(150,128,96,0.45)"; g.lineWidth = 6;
    for (let i = 1; i < 5; i++) { g.beginPath(); g.moveTo(i * 30, 0); g.bezierCurveTo(i * 28, 220, i * 9, 300, i * 9, 390); g.bezierCurveTo(i * 14, 470, i * 22, 560, i * 23, 640); g.stroke(); }
    g.fillStyle = "#c76b4a"; g.fillRect(0, 378, 54, 24);
    g.restore();
  }
  const shine = g.createLinearGradient(0, 0, 512, 420); shine.addColorStop(0.3, "rgba(255,255,255,0)"); shine.addColorStop(0.42, "rgba(255,255,255,0.3)"); shine.addColorStop(0.5, "rgba(255,255,255,0.04)"); shine.addColorStop(0.58, "rgba(255,255,255,0.18)"); shine.addColorStop(0.66, "rgba(255,255,255,0)");
  g.fillStyle = shine; g.fillRect(0, 0, 512, 640);
});
const roofTiles = () => paint(512, 128, (g) => {
  const r = rng(8);
  g.fillStyle = "#8c4636"; g.fillRect(0, 0, 512, 128);
  for (let row = 0; row < 2; row++) for (let i = -1; i < 9; i++) {
    const x = i * 64 + row * 32, y = row * 64;
    g.fillStyle = ["#b5604a", "#a9553f", "#bd6c52", "#9d4d3a"][Math.floor(r() * 4)];
    g.beginPath(); g.roundRect(x + 3, y - 8, 58, 66, [0, 0, 26, 26]); g.fill();
    g.fillStyle = "rgba(255,230,200,0.22)"; g.fillRect(x + 10, y, 8, 44);
  }
});
const lawn = () => paint(512, 512, (g) => {
  const r = rng(33);
  g.fillStyle = "#5c8743"; g.fillRect(0, 0, 512, 512);
  g.lineWidth = 2;
  for (let i = 0; i < 9000; i++) { g.strokeStyle = ["#3f7a2e", "#6fae48", "#86bd56", "#4a8634"][Math.floor(r() * 4)]; const x = r() * 512, y = r() * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r() * 8 - 4, y - 6 - r() * 10); g.stroke(); }
});

export const buildHouseSidewalk = (scene: THREE.Scene, p: HouseSidewalkParams) => {
  const r = rng(212);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o;
  };
  const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, round = 0.04, cast = true) => add(new RoundedBoxGeometry(w, h, d, 2, Math.min(round, w / 2.1, h / 2.1, d / 2.1)), m, x, y, z, cast);

  // ---- the wall, its base and its roof
  const X1 = 30, len = X1 - END_X, mid = (X1 + END_X) / 2, H = 13.4;
  add(new THREE.BoxGeometry(len, H, 1), std({ map: tiled(stucco(5, "#f4ecda"), len / 8, H / 8), bumpMap: tiled(stucco(5, "#ece6da", true), len / 8, H / 8), bumpScale: 1.4, roughness: 0.93 }), mid, H / 2, WALL_Z - 0.5, false);
  const trim = std({ color: "#f7f5ef", roughness: 0.6 }), dim = std({ color: "#b6b0a4", roughness: 0.9 });
  box(len, 0.5, 0.18, dim, mid, 0.25, WALL_Z + 0.06);
  box(len, 0.1, 0.24, trim, mid, 0.55, WALL_Z + 0.08);
  box(len + 1.2, 0.5, 1.7, trim, mid, H + 0.1, WALL_Z + 0.2);
  box(len + 1.2, 0.34, 0.4, std({ color: "#d9d5cc", roughness: 0.45, metalness: 0.2 }), mid, H - 0.02, WALL_Z + 1.1, 0.14);
  const roof = std({ map: tiled(roofTiles(), (len + 1.4) / 7, 1), roughness: 0.8 });
  for (let i = 0; i < 7; i++) box(len + 1.4, 0.26, 1.1, roof, mid, H + 0.55 + i * 0.6, WALL_Z + 0.7 - i * 0.62).rotation.x = 0.5;
  box(1.1, H, 1.1, std({ map: tiled(stucco(9, "#e4ddcf"), 0.4, 3), roughness: 0.93 }), END_X, H / 2, WALL_Z - 0.2);

  // ---- windows: white frame, sill, mullions and reflective glass
  const win = (x: number, w: number, y0: number, h: number, seed: number) => {
    const map = pane(seed);
    add(new THREE.PlaneGeometry(w, h), std({ map, roughness: 0.08, metalness: 0.15, emissive: "#ffffff", emissiveMap: map, emissiveIntensity: 0.14 }), x, y0 + h / 2, WALL_Z + 0.03, false);
    const F = 0.24, cy = y0 + h / 2;
    for (const s of [-1, 1]) { box(F, h + F * 2, 0.26, trim, x + s * (w / 2 + F / 2), cy, WALL_Z + 0.1); box(w, F, 0.26, trim, x, cy + s * (h / 2 + F / 2), WALL_Z + 0.1); }
    box(0.14, h, 0.14, trim, x, cy, WALL_Z + 0.09);
    if (w > 5) for (const s of [-1, 1]) box(0.07, h, 0.1, trim, x + s * w / 4, cy, WALL_Z + 0.07);
    box(w + 0.9, 0.24, 0.55, trim, x, y0 - 0.3, WALL_Z + 0.22);
    box(w + 0.6, 0.16, 0.3, trim, x, y0 + h + 0.38, WALL_Z + 0.16);
  };
  win(-4.6, 3.2, 5.1, 6.0, 31);
  win(1.9, 6.2, 5.1, 6.0, 47);
  win(9.6, 3.4, 5.1, 6.0, 59);
  win(-13.2, 4.6, 5.1, 6.0, 71);
  win(-27, 5.6, 5.1, 6.0, 83);
  win(-36.5, 3.4, 5.1, 6.0, 97);

  // ---- things on the wall: downspouts, lanterns, a hose reel, an air unit, house number
  const pipe = std({ color: "#dcd8ce", roughness: 0.45 });
  for (const x of [-8.7, 6.9, -31.8]) { add(new THREE.CylinderGeometry(0.16, 0.16, H - 0.6, 16), pipe, x, (H - 0.6) / 2 + 0.3, WALL_Z + 0.22); for (const y of [2.4, 7, 11.4]) box(0.46, 0.14, 0.42, pipe, x, y, WALL_Z + 0.18); add(new THREE.CylinderGeometry(0.16, 0.16, 0.6, 16), pipe, x + 0.18, 0.42, WALL_Z + 0.45).rotation.x = 1.1; }
  const iron = std({ color: "#2b2d33", roughness: 0.5, metalness: 0.5 });
  for (const x of [-9.9, -22.6]) { box(0.5, 0.9, 0.12, iron, x, 6.6, WALL_Z + 0.08); box(0.55, 0.62, 0.45, std({ color: "#fff3cf", roughness: 0.25, emissive: "#6a5520", emissiveIntensity: 0.5 }), x, 6.6, WALL_Z + 0.38, 0.1); add(new THREE.ConeGeometry(0.5, 0.34, 4), iron, x, 7.08, WALL_Z + 0.38).rotation.y = Math.PI / 4; }
  const hose = std({ color: "#3f7a3a", roughness: 0.5 });
  for (let i = 0; i < 4; i++) add(new THREE.TorusGeometry(0.62 - i * 0.05, 0.09, 10, 36), hose, 7.9 + (i % 2) * 0.03, 2.0 - i * 0.03, WALL_Z + 0.2 + i * 0.12);
  box(0.4, 0.4, 0.5, iron, 7.9, 2.0, WALL_Z + 0.25);
  const unit = std({ color: "#cfccc4", roughness: 0.5, metalness: 0.3 });
  box(2.6, 2.3, 1.4, unit, -32.6, 1.2, WALL_Z + 0.85, 0.16);
  for (let i = 0; i < 8; i++) box(2.2, 0.06, 0.05, iron, -32.6, 0.45 + i * 0.22, WALL_Z + 1.57);

  // ---- potted plants and flower bed along the base
  const clay = std({ color: "#b5603c", roughness: 0.75 }), greens = ["#3f7a3c", "#569a46", "#2f6636", "#73ad4e"].map((color) => std({ color, roughness: 0.65, flatShading: true }));
  const leafGeo = new THREE.IcosahedronGeometry(1, 0);
  const bush = (x: number, y: number, z: number, rad: number, n: number) => { for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, e = r() * 1.3, o = add(leafGeo, greens[Math.floor(r() * 4)], x + Math.cos(a) * Math.cos(e) * rad * r(), y + Math.sin(e) * rad * r(), z + Math.sin(a) * Math.cos(e) * rad * r() * 0.7); o.scale.set(0.2 + r() * 0.16, 0.1 + r() * 0.1, 0.2 + r() * 0.16); o.rotation.set(r() * 3, r() * 3, r() * 3); } };
  for (const [x, k] of [[5.6, 1], [-10.2, 1.15], [-17, 0.8], [-24, 1]] as const) {
    add(new THREE.CylinderGeometry(0.62 * k, 0.44 * k, 1.05 * k, 24), clay, x, 0.53 * k, WALL_Z + 0.9);
    add(new THREE.TorusGeometry(0.62 * k, 0.09 * k, 10, 32), clay, x, 1.05 * k, WALL_Z + 0.9).rotation.x = Math.PI / 2;
    bush(x, 1.2 * k, WALL_Z + 0.9, 0.95 * k, 70);
    for (let i = 0; i < 7; i++) add(new THREE.SphereGeometry(0.09, 10, 8), std({ color: ["#ff6f91", "#ffd23f", "#ffffff"][i % 3], roughness: 0.5 }), x + (r() - 0.5) * 1.3 * k, 1.35 * k + r() * 0.6 * k, WALL_Z + 1.2 + r() * 0.3);
  }

  // ---- the ground: walk, edging and lawn
  const depth = WALK_EDGE - WALL_Z;
  add(new THREE.PlaneGeometry(130, depth), std({ map: tiled(concrete(), 130 / 7.5, 1), roughness: 0.96 }), -15, 0, WALL_Z + depth / 2, false).rotation.x = -Math.PI / 2;
  add(new THREE.PlaneGeometry(130, 60), std({ map: tiled(lawn(), 22, 10), roughness: 1 }), -15, -0.06, WALK_EDGE + 30, false).rotation.x = -Math.PI / 2;
  add(new THREE.PlaneGeometry(200, 120), std({ color: "#6f9a4c", roughness: 1 }), -30, -0.1, -40, false).rotation.x = -Math.PI / 2;
  const N = 14000, blades = new THREE.InstancedMesh(new THREE.ConeGeometry(0.045, 0.3, 3), std({ color: "#ffffff", roughness: 0.85 }), N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  for (let i = 0; i < N; i++) {
    E.set((r() - 0.5) * 0.7, r() * 3, (r() - 0.5) * 0.7); Q.setFromEuler(E);
    blades.setMatrixAt(i, M.compose(new THREE.Vector3(-46 + r() * 66, 0.1, WALK_EDGE + 0.1 + r() * r() * 9), Q, new THREE.Vector3(1, 0.6 + r() * 0.8, 1)));
    blades.setColorAt(i, new THREE.Color(["#628f45", "#739f52", "#53803b", "#86ad5f"][Math.floor(r() * 4)]));
  }
  blades.receiveShadow = true; scene.add(blades);
  // small things on the walk: pebbles, a fallen leaf or two, chalk marks
  for (let i = 0; i < 70; i++) add(new THREE.DodecahedronGeometry(0.03 + r() * 0.05, 0), std({ color: ["#8d857a", "#a59d92", "#c2a35c"][i % 3], roughness: 1 }), -40 + r() * 52, 0.02, WALL_Z + 0.6 + r() * (depth - 0.8), false);
  const chalk = paint(256, 256, (g) => { g.strokeStyle = "rgba(255,170,190,0.85)"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.arc(128, 128, 62, 0.2, 6.1); g.stroke(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; g.beginPath(); g.moveTo(128 + Math.cos(a) * 76, 128 + Math.sin(a) * 76); g.lineTo(128 + Math.cos(a) * 108, 128 + Math.sin(a) * 108); g.stroke(); } });
  add(new THREE.PlaneGeometry(2.4, 2.4), new THREE.MeshBasicMaterial({ map: chalk, transparent: true, depthWrite: false, opacity: 0.7 }), 3.4, 0.012, 2.6, false).rotation.x = -Math.PI / 2;

  // ---- toys left out: a red ball and a watering can against the wall
  add(new THREE.SphereGeometry(0.55, 32, 22), std({ color: "#e0483c", roughness: 0.35 }), 4.0, 0.55, WALL_Z + 1.0);
  add(new THREE.TorusGeometry(0.552, 0.05, 8, 40), std({ color: "#fdf4e8", roughness: 0.5 }), 4.0, 0.55, WALL_Z + 1.0).rotation.x = 1.2;
  const tin = std({ color: "#3f8fd0", roughness: 0.3, metalness: 0.35 });
  add(new THREE.CylinderGeometry(0.46, 0.52, 0.85, 28), tin, -6.9, 0.43, WALL_Z + 1.0);
  add(new THREE.CylinderGeometry(0.07, 0.11, 1.1, 12), tin, -6.25, 0.75, WALL_Z + 1.0).rotation.z = -0.95;
  add(new THREE.CylinderGeometry(0.17, 0.09, 0.12, 16), tin, -5.8, 1.07, WALL_Z + 1.0).rotation.z = -0.95;
  add(new THREE.TorusGeometry(0.36, 0.055, 10, 30, Math.PI), tin, -6.9, 0.85, WALL_Z + 1.0);

  // ---- beyond the house: picket fence and trees
  const wood = std({ color: "#f1eee5", roughness: 0.7 });
  for (let i = 0; i < 46; i++) { const x = END_X - 0.9 - i * 0.82; box(0.56, 3.4, 0.16, wood, x, 1.7, WALL_Z); add(new THREE.ConeGeometry(0.4, 0.38, 4), wood, x, 3.55, WALL_Z).rotation.y = Math.PI / 4; }
  for (const y of [0.8, 2.6]) box(38, 0.28, 0.14, wood, END_X - 19, y, WALL_Z - 0.14);
  const trunk = std({ color: "#6a4a30", roughness: 1 });
  for (const [x, z, h, w] of [[-50, -14, 9, 4], [-60, -22, 12, 5], [-72, -12, 10, 4.5], [-40, -26, 17, 6], [-18, -30, 18, 6], [6, -30, 19, 6], [24, -20, 14, 5], [-6, 34, 8, 4]] as const) {
    add(new THREE.CylinderGeometry(0.4, 0.65, h * 0.8, 12), trunk, x, h * 0.4, z, false);
    for (let i = 0; i < 230; i++) { const a = r() * Math.PI * 2, e = Math.asin(r() * 2 - 1), d = 0.55 + r() * 0.5, o = add(leafGeo, greens[Math.floor(r() * 4)], x + Math.cos(a) * Math.cos(e) * w * d, h + Math.sin(e) * w * 0.75 * d, z + Math.sin(a) * Math.cos(e) * w * d, false); o.scale.setScalar(0.7 + r() * 0.6); o.rotation.set(r() * 3, r() * 3, 0); }
  }

  // ---- the lawn chair and a little table
  if (p.chair) {
    const [x, z] = CHAIR, frame = std({ color: "#d9dde2", roughness: 0.3, metalness: 0.7 });
    const weave = tiled(paint(256, 64, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#f4f1e6" : "#2f9aa0"; g.fillRect(i * 32, 0, 32, 64); } }), 1, 1), cloth = std({ map: weave, roughness: 0.85 });
    box(2.3, 0.18, 1.7, cloth, x, CHAIR_SEAT - 0.09, z + 0.1);
    box(2.3, 2.5, 0.16, cloth, x, CHAIR_SEAT + 1.3, z - 0.85).rotation.x = -0.2;
    for (const s of [-1, 1]) {
      for (const dz of [-0.65, 0.85]) add(new THREE.CylinderGeometry(0.075, 0.075, CHAIR_SEAT, 10), frame, x + s * 1.22, CHAIR_SEAT / 2, z + dz);
      add(new THREE.CylinderGeometry(0.075, 0.075, 2.9, 10), frame, x + s * 1.22, CHAIR_SEAT + 1.35, z - 0.9).rotation.x = -0.2;
      box(0.22, 0.14, 1.75, frame, x + s * 1.34, CHAIR_SEAT + 0.85, z + 0.05);
      add(new THREE.CylinderGeometry(0.06, 0.06, 0.85, 10), frame, x + s * 1.3, CHAIR_SEAT + 0.42, z + 0.8);
    }
    add(new THREE.CylinderGeometry(0.72, 0.72, 0.12, 28), std({ color: "#e8e4da", roughness: 0.5 }), x + 2.6, 1.5, z + 0.2);
    add(new THREE.CylinderGeometry(0.09, 0.09, 1.5, 10), frame, x + 2.6, 0.75, z + 0.2);
    add(new THREE.CylinderGeometry(0.28, 0.22, 0.75, 20), std({ color: "#ffd54a", roughness: 0.2, emissive: "#4a3400" }), x + 2.5, 1.93, z + 0.15);
  }
};
