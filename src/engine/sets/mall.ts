// Three sets of funny-ooo-abduction.
// `mallDoor`: a shopping-mall front: a white panelled door in a red brick surround with a life-size cardboard standee of
// Nana as a chef, a light tiled wall with a glass shelf niche, polished floor, ceiling with recessed lamps. `hole` cuts a
// square out of the ceiling (pair it with `ceilingBurst`). The action spot is around x = 1.5, z = 0; the lens is at +z.
// `mallRoof`: the mall roof at night, a square hole lit from below, parapet, air units, lit city blocks, moon, stars.
// `ufoBay`: inside the saucer: curved panelled wall, round window with the Earth, glowing floor hatch, consoles.
import * as THREE from "three";
import { rng } from "../core/rng";
import { drawFace, EXPRESSIONS } from "../avatar/faces";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";

export const MALL = { wallZ: -4.2, ceilY: 12.6, hole: { x: 1.5, z: 0, half: 3.4 } };
export type MallDoorParams = { hole: boolean; standee: boolean };
export const MALL_DOOR_DEFAULTS: MallDoorParams = { hole: false, standee: true };

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const tiled = (t: THREE.CanvasTexture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8, metalness = 0) => std({ color, roughness, metalness });
const glow = (color: string, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), fog: false });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);

// ---------------------------------------------------------------- textures
const brick = () => paint(512, 512, (g) => {
  const r = rng(71);
  g.fillStyle = "#c9bcae"; g.fillRect(0, 0, 512, 512);
  for (let y = 0, row = 0; y < 512; y += 42.67, row++) for (let x = -(row % 2) * 48; x < 512; x += 96) {
    g.fillStyle = ["#9c3b30", "#8d3128", "#a84636", "#7f2c24"][Math.floor(r() * 4)];
    g.fillRect(x + 4, y + 4, 88, 35);
    for (let i = 0; i < 26; i++) { g.fillStyle = r() < 0.5 ? "rgba(0,0,0,0.14)" : "rgba(255,190,160,0.14)"; g.fillRect(x + 6 + r() * 82, y + 6 + r() * 30, 2 + r() * 4, 2); }
  }
});
const tiles = () => paint(512, 512, (g) => {
  const r = rng(72);
  g.fillStyle = "#a9a89c"; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) for (let y = 0; y < 512; y += 171) {
    g.fillStyle = ["#d9d8cc", "#d2d2c6", "#e0dfd4", "#cccbbd"][Math.floor(r() * 4)];
    g.fillRect(x + 2, y + 2, 60, 167);
    g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x + 6 + r() * 30, y + 8, 5, 150);
  }
});
const floorTex = () => paint(512, 512, (g) => {
  const r = rng(73);
  for (let x = 0; x < 2; x++) for (let y = 0; y < 2; y++) {
    g.fillStyle = (x + y) % 2 ? "#d8d4cc" : "#c6c1b8"; g.fillRect(x * 256, y * 256, 256, 256);
  }
  for (let i = 0; i < 2600; i++) { g.fillStyle = r() < 0.5 ? "rgba(120,110,100,0.18)" : "rgba(255,255,255,0.3)"; g.fillRect(r() * 512, r() * 512, 1 + r() * 4, 1 + r() * 3); }
  g.fillStyle = "#96918a"; for (const v of [0, 256, 510]) { g.fillRect(v, 0, 2, 512); g.fillRect(0, v, 512, 2); }
});

/** the printed cardboard figure: Nana in chef whites, arms folded, a thumb up; transparent round it with a white cut edge */
const standeeTex = () => paint(512, 1100, (g) => {
  const rr = (x: number, y: number, w: number, h: number, r: number, fill: string) => {
    g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
    g.lineWidth = 16; g.strokeStyle = "#ffffff"; g.stroke(); g.fillStyle = fill; g.fill();
  };
  const skin = "#b98562", white = "#f4f2ee", shadow = "#d6d2ca";
  rr(150, 760, 96, 290, 22, "#2f2b33"); rr(266, 760, 96, 290, 22, "#2f2b33");            // legs
  rr(132, 1034, 126, 56, 24, "#f0eee8"); rr(254, 1034, 126, 56, 24, "#f0eee8");         // shoes
  rr(128, 420, 256, 380, 34, white);                                                    // jacket
  rr(52, 440, 88, 250, 40, white); rr(372, 440, 88, 250, 40, white);                    // upper arms
  rr(90, 590, 260, 96, 44, white);                                                      // folded forearm
  rr(318, 560, 80, 74, 30, skin); rr(336, 500, 30, 80, 15, skin);                        // thumb up
  g.fillStyle = shadow; g.fillRect(252, 432, 8, 150);
  g.fillStyle = "#e0a92c"; for (const y of [462, 516, 570]) for (const x of [212, 300]) { g.beginPath(); g.arc(x, y, 12, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = "#b8506a"; g.beginPath(); g.moveTo(206, 420); g.lineTo(306, 420); g.lineTo(256, 486); g.closePath(); g.fill(); // neckerchief
  g.fillRect(130, 738, 252, 24);
  rr(136, 188, 240, 236, 46, skin);                                                     // head
  g.fillStyle = "#e9e6e1"; for (const [x, y, r] of [[142, 240, 30], [370, 240, 30], [150, 280, 22], [362, 280, 22]]) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
  g.save(); g.translate(146, 196); drawFace(g, 220, EXPRESSIONS.bigHappy); g.restore();
  g.lineWidth = 16; g.strokeStyle = "#ffffff";                                           // tall chef hat
  for (const [x, y, r] of [[196, 96, 66], [316, 96, 66], [256, 70, 78]]) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.stroke(); }
  for (const [x, y, r] of [[196, 96, 66], [316, 96, 66], [256, 70, 78]]) { g.fillStyle = white; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
  rr(166, 112, 180, 94, 14, white);
  g.fillStyle = shadow; for (const x of [206, 256, 306]) g.fillRect(x, 124, 6, 70);
});

// ---------------------------------------------------------------- mallDoor
const lamp = (p: THREE.Object3D, x: number, y: number, z: number) => {
  mesh(p, new THREE.CylinderGeometry(0.75, 0.75, 0.12, 24), flat("#8d9096", 0.35, 0.6), x, y - 0.05, z, false);
  mesh(p, new THREE.CylinderGeometry(0.55, 0.55, 0.14, 24), glow("#fff3da", 1.6), x, y - 0.07, z, false);
};

const shelves = (p: THREE.Object3D, x: number, z: number) => {
  const r = rng(80), dark = flat("#3a3f46", 0.4, 0.4), board = flat("#c9a06a", 0.6);
  box(p, flat("#22262c", 0.9), 4.6, 7.4, 0.2, x, 5.4, z);
  for (const s of [-1, 1]) box(p, dark, 0.28, 7.8, 0.9, x + s * 2.4, 5.4, z + 0.3);
  box(p, dark, 5.1, 0.3, 0.9, x, 9.3, z + 0.3); box(p, dark, 5.1, 0.3, 0.9, x, 1.55, z + 0.3);
  for (let row = 0; row < 4; row++) {
    const y = 2.4 + row * 1.7;
    box(p, board, 4.5, 0.14, 0.8, x, y, z + 0.45);
    for (let i = 0; i < 7; i++) {
      const bx = x - 1.9 + i * 0.63, c = ["#3f7f6a", "#b5543c", "#d6b04a", "#5a6ea8", "#e6e1d6", "#8a4f7c"][Math.floor(r() * 6)], h = 0.55 + r() * 0.45;
      mesh(p, new THREE.CylinderGeometry(0.2, 0.22, h, 12), flat(c, 0.25, 0.15), bx, y + h / 2 + 0.07, z + 0.5);
      mesh(p, new THREE.CylinderGeometry(0.08, 0.08, 0.22, 8), flat("#20232a", 0.3, 0.5), bx, y + h + 0.18, z + 0.5);
    }
  }
  const glass = mesh(p, new THREE.PlaneGeometry(4.6, 7.4), new THREE.MeshBasicMaterial({ color: "#bfe4ee", transparent: true, opacity: 0.1, depthWrite: false }), x, 5.4, z + 0.95, false);
  glass.receiveShadow = false;
  box(p, glow("#fff0d0", 1.3), 4.4, 0.12, 0.12, x, 9.05, z + 0.7, false);
};

const plant = (p: THREE.Object3D, x: number, z: number, seed: number) => {
  const r = rng(seed);
  mesh(p, new THREE.CylinderGeometry(0.85, 0.62, 1.5, 16), flat("#ece8e0", 0.5), x, 0.75, z);
  for (let i = 0; i < 26; i++) {
    const a = r() * Math.PI * 2, leaf = mesh(p, new THREE.SphereGeometry(0.5, 10, 8), flat(["#3f7a3a", "#4f8f44", "#2f6434"][i % 3], 0.8), x + Math.sin(a) * r() * 0.7, 2 + r() * 2.1, z + Math.cos(a) * r() * 0.6);
    leaf.scale.set(0.5, 1.1, 0.22); leaf.rotation.set(r() - 0.5, a, (r() - 0.5) * 1.4);
  }
};

export const buildMallDoor = (scene: THREE.Object3D, p: MallDoorParams) => {
  const { wallZ: Z, ceilY: H } = MALL;
  const floor = mesh(scene, new THREE.PlaneGeometry(90, 70), std({ map: tiled(floorTex(), 11, 9), roughness: 0.28, metalness: 0.05 }), 0, 0, 20, false);
  floor.rotation.x = -Math.PI / 2;
  // the red brick surround and the white door inside it
  const brickMat = std({ map: tiled(brick(), 0.55, 2.2), roughness: 0.92 });
  const white = flat("#eef0ee", 0.45), pane = std({ color: "#5d8fc4", roughness: 0.15, metalness: 0.3, emissive: "#173a5e", emissiveIntensity: 0.5 });
  for (const x of [-7.4, -0.4]) box(scene, brickMat, 1.7, H, 0.9, x, H / 2, Z);
  box(scene, std({ map: tiled(brick(), 2, 0.5), roughness: 0.92 }), 5.4, H - 9.6, 0.9, -3.9, 9.6 + (H - 9.6) / 2, Z);
  box(scene, white, 5.3, 9.6, 0.4, -3.9, 4.8, Z);
  for (const s of [-1, 1]) box(scene, white, 0.28, 9.6, 0.3, -3.9 + s * 2.5, 4.8, Z + 0.3);
  box(scene, white, 5.3, 0.3, 0.3, -3.9, 9.45, Z + 0.3);
  for (const x of [-5, -2.8]) for (const y of [8.1, 6]) { box(scene, pane, 1.7, 1.7, 0.1, x, y, Z + 0.22); box(scene, white, 1.8, 0.09, 0.1, x, y, Z + 0.3); }
  for (const x of [-5, -2.8]) box(scene, flat("#dfe2e0", 0.5), 1.7, 3.6, 0.1, x, 2.4, Z + 0.22);
  mesh(scene, new THREE.SphereGeometry(0.22, 16, 12), flat("#c9a046", 0.25, 0.85), -1.9, 4.6, Z + 0.45);
  if (p.standee) {
    const card = mesh(scene, new THREE.PlaneGeometry(3.2, 6.85), std({ map: standeeTex(), transparent: true, alphaTest: 0.5, roughness: 0.55, side: THREE.DoubleSide, emissive: "#ffffff", emissiveIntensity: 0.06 }), -2.9, 3.44, Z + 1.3);
    card.rotation.y = 0.06;
    box(scene, flat("#8a6a44", 0.9), 1.6, 0.12, 0.9, -2.9, 0.06, Z + 1.1);
  }
  // tiled wall to the right with the shelf niche, a second shop window further along
  box(scene, std({ map: tiled(tiles(), 2.6, 2.4), roughness: 0.3, metalness: 0.05 }), 10.6, H, 0.7, 5.75, H / 2, Z - 0.05);
  shelves(scene, 6.4, Z + 0.35);
  box(scene, flat("#4a4e56", 0.4, 0.5), 0.5, H, 1.1, 11.3, H / 2, Z);
  // further shopfronts both ways, lit from inside, so wide views are not empty
  const fronts: [number, string][] = [[-13.2, "#ffd59a"], [-23, "#9fd8e8"], [16.6, "#f3b4c8"], [26.6, "#c9e89a"]];
  for (const [x, c] of fronts) {
    box(scene, flat("#d8d2c8", 0.8), 9.8, H, 0.6, x, H / 2, Z - 0.3);
    box(scene, glow(c, 0.85), 7, 7, 0.1, x, 4.3, Z + 0.05, false);
    for (const dx of [-3.6, 0, 3.6]) box(scene, flat("#3a3e46", 0.4, 0.5), 0.22, 7.2, 0.25, x + dx, 4.3, Z + 0.2);
    box(scene, flat(["#7a4a5a", "#3f6a7a", "#8a6a3a", "#4a6a4a"][Math.abs(Math.round(x)) % 4], 0.6), 8.4, 1.5, 0.6, x, 8.9, Z + 0.35);
    for (let i = 0; i < 3; i++) box(scene, flat("#5a4a60", 0.7), 0.9, 1.4 + i * 0.5, 0.6, x - 2 + i * 2, 1.5 + i * 0.25, Z + 0.15);
  }
  box(scene, flat("#6f6a64", 0.6), 62, 0.45, 0.3, 1, 0.22, Z + 0.45);
  plant(scene, -10.2, Z + 1.9, 81); plant(scene, 11.8, Z + 1.9, 82);
  // ceiling: four slabs round the hole (they cast no shadow: the key light comes through)
  const ceil = flat("#e6e2da", 0.9);
  ceil.emissive.set("#3a3834");
  const slab = (x0: number, x1: number, z0: number, z1: number) => box(scene, ceil, x1 - x0, 0.4, z1 - z0, (x0 + x1) / 2, H + 0.2, (z0 + z1) / 2, false);
  const { x: hx, z: hz, half } = MALL.hole;
  if (p.hole) {
    slab(-32, hx - half, Z, 34); slab(hx + half, 34, Z, 34); slab(hx - half, hx + half, Z, hz - half); slab(hx - half, hx + half, hz + half, 34);
    const edge = flat("#4a4038", 1);
    for (const s of [-1, 1]) { box(scene, edge, 0.35, 0.7, half * 2, hx + s * half, H + 0.1, hz, false); box(scene, edge, half * 2, 0.7, 0.35, hx, H + 0.1, hz + s * half, false); }
  } else slab(-32, 34, Z, 34);
  for (const x of [-12.5, -4.5, 7.5, 15.5]) for (const z of [-1.6, 6, 14]) lamp(scene, x, H, z);
  box(scene, flat("#b9b4ac", 0.7), 62, 0.6, 0.6, 1, H - 0.3, Z + 0.55, false);
  const warm = new THREE.PointLight("#ffe2bc", 26, 26, 2); warm.position.set(-2, H - 2, 3); scene.add(warm);
};

// ---------------------------------------------------------------- mallRoof (night)
const windowsTex = (seed: number) => paint(256, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = "#151a34"; g.fillRect(0, 0, 256, 512);
  for (let x = 16; x < 240; x += 40) for (let y = 18; y < 500; y += 44) {
    g.fillStyle = r() < 0.34 ? ["#ffd98a", "#ffe9b8", "#9fd8ff"][Math.floor(r() * 3)] : "#232b4a";
    g.fillRect(x, y, 24, 28);
  }
});

export const buildMallRoof = (scene: THREE.Object3D) => {
  const r = rng(90), half = MALL.hole.half;
  const deck = flat("#4a4c5c", 0.95);
  for (const [x0, x1, z0, z1] of [[-22, -half, -22, 22], [half, 22, -22, 22], [-half, half, -22, -half], [-half, half, half, 22]] as const)
    box(scene, deck, x1 - x0, 1, z1 - z0, (x0 + x1) / 2, -0.5, (z0 + z1) / 2, false);
  // the lit mall seen down the hole, and its broken rim
  mesh(scene, new THREE.PlaneGeometry(half * 2, half * 2), glow("#ffe2b0", 1.1), 0, -4, 0, false).rotation.x = -Math.PI / 2;
  for (let i = 0; i < 30; i++) {
    const a = r() * Math.PI * 2, t = half + r() * 1.4, x = Math.max(-half - 1, Math.min(half + 1, Math.cos(a) * t * 1.3)), z = Math.max(-half - 1, Math.min(half + 1, Math.sin(a) * t * 1.3));
    const c = box(scene, flat("#6a6470", 1), 0.5 + r() * 1.2, 0.2 + r() * 0.35, 0.4 + r() * 0.9, x, 0.2 + r() * 0.3, z);
    c.rotation.set(r() * 0.6 - 0.3, r() * 3, r() * 0.6 - 0.3);
  }
  const trim = flat("#77798c", 0.8), unit = flat("#8b92a4", 0.45, 0.5);
  for (const s of [-1, 1]) { box(scene, trim, 44, 1.4, 1, 0, 0.7, s * 22); box(scene, trim, 1, 1.4, 44, s * 22, 0.7, 0); }
  for (const [x, z, w] of [[-13, -12, 4], [12, -15, 5], [-15, 8, 3], [15, 6, 3.5]] as const) {
    box(scene, unit, w, 2.2, 3, x, 1.1, z);
    mesh(scene, new THREE.CylinderGeometry(1.1, 1.1, 0.2, 20), flat("#2a2e3a", 0.5, 0.4), x, 2.3, z);
  }
  // city blocks all round, their windows lit
  const mats = [1, 2, 3, 4].map((i) => { const t = windowsTex(900 + i); return std({ map: t, emissive: "#ffffff", emissiveMap: t, emissiveIntensity: 0.75, roughness: 0.9 }); });
  for (let i = 0; i < 64; i++) {
    const a = (i / 64) * Math.PI * 2, R = 52 + (i % 3) * 17 + r() * 8, h = 14 + r() * 26, w = 7 + r() * 6;
    const b = box(scene, mats[i % 4], w, h + 24, w, Math.sin(a) * R, h / 2 - 24, Math.cos(a) * R, false);
    b.rotation.y = a;
  }
  const moon = mesh(scene, new THREE.SphereGeometry(7, 32, 24), glow("#f4f0d8", 1.15), -34, 58, -110, false);
  moon.castShadow = false;
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color: "#6a74b8", blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }));
  halo.position.copy(moon.position); halo.scale.set(40, 40, 1); scene.add(halo);
  const N = 520, stars = new THREE.InstancedMesh(new THREE.SphereGeometry(0.28, 6, 5), glow("#e8ecff", 1.3), N), m = new THREE.Matrix4();
  for (let i = 0; i < N; i++) {
    const a = r() * Math.PI * 2, e = 0.08 + r() * 1.4, R = 180, s = 0.4 + r() * r() * 1.6;
    stars.setMatrixAt(i, m.compose(new THREE.Vector3(Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R), new THREE.Quaternion(), new THREE.Vector3(s, s, s)));
  }
  scene.add(stars);
};

// ---------------------------------------------------------------- ufoBay (inside the saucer)
const panels = () => paint(1024, 512, (g) => {
  const r = rng(95);
  g.fillStyle = "#3b4456"; g.fillRect(0, 0, 1024, 512);
  for (let x = 0; x < 1024; x += 128) {
    g.fillStyle = x % 256 ? "#46516a" : "#414b61"; g.fillRect(x + 5, 8, 118, 496);
    g.strokeStyle = "#232a38"; g.lineWidth = 4; g.strokeRect(x + 18, 40, 92, 170); g.strokeRect(x + 18, 250, 92, 220);
    g.fillStyle = "#7d8aa8"; for (const y of [20, 228, 488]) for (const dx of [16, 110]) { g.beginPath(); g.arc(x + dx, y, 4, 0, Math.PI * 2); g.fill(); }
    if (r() < 0.6) { g.fillStyle = "#59e8d0"; g.fillRect(x + 40, 130 + r() * 40, 48, 8); }
  }
});
const earth = () => paint(512, 512, (g) => {
  const r = rng(96);
  g.fillStyle = "#03040e"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { g.fillStyle = "#dfe6ff"; const s = r() < 0.9 ? 2 : 4; g.fillRect(r() * 512, r() * 512, s, s); }
  g.save(); g.beginPath(); g.arc(256, 560, 300, 0, Math.PI * 2); g.clip();
  g.fillStyle = "#2b6fd0"; g.fillRect(0, 200, 512, 312);
  for (let i = 0; i < 46; i++) { g.fillStyle = i % 3 ? "#4aa04c" : "#b89a5a"; g.beginPath(); g.ellipse(r() * 512, 290 + r() * 220, 14 + r() * 44, 8 + r() * 22, r() * 3, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = "rgba(255,255,255,0.55)"; for (let i = 0; i < 30; i++) { g.beginPath(); g.ellipse(r() * 512, 270 + r() * 240, 20 + r() * 50, 4 + r() * 9, r() * 0.5 - 0.25, 0, Math.PI * 2); g.fill(); }
  g.restore();
  g.strokeStyle = "rgba(140,200,255,0.7)"; g.lineWidth = 8; g.beginPath(); g.arc(256, 560, 303, 0, Math.PI * 2); g.stroke();
});

export const buildUfoBay = (scene: THREE.Object3D) => {
  const metal = std({ color: "#596379", metalness: 0.55, roughness: 0.38 }), dark = flat("#262c3a", 0.6, 0.3);
  const floor = mesh(scene, new THREE.CircleGeometry(30, 64), std({ color: "#3d4658", metalness: 0.5, roughness: 0.32 }), 0, 0, 0, false);
  floor.rotation.x = -Math.PI / 2;
  for (const [rad, c] of [[2.6, "#6dffb0"], [4.6, "#4ad8c8"], [9, "#2f8f9a"]] as const) mesh(scene, new THREE.TorusGeometry(rad, 0.09, 8, 96), glow(c, 1.2), 0, 0.06, 0, false).rotation.x = Math.PI / 2;
  mesh(scene, new THREE.CircleGeometry(2.5, 48), new THREE.MeshBasicMaterial({ color: "#2f8a62", transparent: true, opacity: 0.55, fog: false }), 0, 0.04, 0, false).rotation.x = -Math.PI / 2;
  // curved back wall with ribs and light bands
  const R = 13, wall = mesh(scene, new THREE.CylinderGeometry(R, R, 16, 72, 1, true), std({ map: tiled(panels(), 5, 1.3), roughness: 0.45, metalness: 0.35, side: THREE.BackSide, emissive: "#0c1220" }), 0, 8, 0, false);
  wall.receiveShadow = false;
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2 + Math.PI / 16, x = Math.sin(a) * (R - 0.4), z = Math.cos(a) * (R - 0.4);
    box(scene, metal, 0.8, 16, 0.8, x, 8, z, false).rotation.y = a;
    box(scene, glow("#7fffd0", 1.1), 0.16, 9, 0.12, Math.sin(a) * (R - 0.9), 6, Math.cos(a) * (R - 0.9), false).rotation.y = a;
  }
  for (const y of [0.5, 11.4]) mesh(scene, new THREE.TorusGeometry(R - 0.5, 0.4, 10, 96), metal, 0, y, 0, false).rotation.x = Math.PI / 2;
  // round window with the Earth, straight behind the hero
  mesh(scene, new THREE.CircleGeometry(3.2, 48), new THREE.MeshBasicMaterial({ map: earth(), fog: false }), 0, 6.6, -R + 0.75, false);
  mesh(scene, new THREE.TorusGeometry(3.3, 0.38, 14, 64), metal, 0, 6.6, -R + 0.85);
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; mesh(scene, new THREE.SphereGeometry(0.14, 10, 8), flat("#aeb8d0", 0.3, 0.8), Math.sin(a) * 3.3, 6.6 + Math.cos(a) * 3.3, -R + 1.25); }
  // ring of lamps overhead and consoles at the sides
  mesh(scene, new THREE.TorusGeometry(6, 0.3, 10, 80), glow("#bff8ff", 1.2), 0, 12.4, 0, false).rotation.x = Math.PI / 2;
  const r = rng(97);
  for (const s of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(s * 7.6, 0, -5.2); g.rotation.y = -s * 0.75; scene.add(g);
    box(g, dark, 3.6, 2.2, 1.6, 0, 1.1, 0);
    const top = box(g, metal, 3.8, 0.25, 1.9, 0, 2.35, 0.1); top.rotation.x = 0.28;
    for (let i = 0; i < 18; i++) mesh(g, new THREE.SphereGeometry(0.11, 8, 6), glow(["#ff6a5a", "#ffd23c", "#6dffb0", "#59c8ff"][Math.floor(r() * 4)], 1.3), -1.5 + (i % 9) * 0.37, 2.55 - (i < 9 ? 0 : 0.14), i < 9 ? -0.15 : 0.45, false);
    box(g, glow("#2fd8c0", 0.8), 2.4, 1.3, 0.1, 0, 3.7, -0.5, false);
    box(g, metal, 2.7, 1.6, 0.08, 0, 3.7, -0.58);
  }
};
