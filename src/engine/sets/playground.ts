// School-yard playground on an overcast day: wood-chip ground, tall steel swing set, wooden gazebo, blue slide tower,
// dark tree wall, lawn and a school building behind. The play area around the origin stays flat and clear so a
// character can drive on it (tyre tracks sit at y = 0.1). Camera side is +z. Seeded.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export type PlaygroundParams = { gazebo: boolean; slide: boolean; extras: boolean; /** swing seats not to build (a shot that animates one) */ skipSeats: number[] };
export const PLAYGROUND_DEFAULTS: PlaygroundParams = { gazebo: true, slide: true, extras: true, skipSeats: [] };
export const SWING = { z: -14, top: 13, seatY: 3, seatX: [-6, -1.5, 3, 7.5] as const };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
/** a round bar from a to b */
const bar = (p: THREE.Object3D, mat: THREE.Material, a: [number, number, number], b: [number, number, number], r: number) => {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), d = vb.clone().sub(va);
  const m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 10), mat);
  m.position.copy(va).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
};
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const tiled = (t: THREE.CanvasTexture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };

const CHIPS = ["#a7805a", "#8f6a48", "#c09a72", "#75553a", "#b89468", "#9a7a5a", "#d2b38a"];

const chipTexture = () => paint(1024, 1024, (g) => {
  const r = rng(501);
  g.fillStyle = "#94714f"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 7000; i++) {
    g.save(); g.translate(r() * 1024, r() * 1024); g.rotate(r() * Math.PI);
    g.fillStyle = CHIPS[Math.floor(r() * CHIPS.length)];
    g.fillRect(-9, -3, 8 + r() * 16, 3 + r() * 6); g.restore();
  }
});

const ground = (scene: THREE.Object3D) => {
  const r = rng(502);
  const floor = mesh(scene, new THREE.PlaneGeometry(52, 56), std({ map: tiled(chipTexture(), 5, 5.4), roughness: 1 }), 0, 0, -2, false);
  floor.rotation.x = -Math.PI / 2;
  // loose chips: flat, so tyre tracks can lie over them
  const N = 2600, chips = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), flat("#ffffff", 1), N);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) {
    const x = (r() - 0.5) * 44, z = -26 + r() * 46;
    q.setFromEuler(e.set((r() - 0.5) * 0.3, r() * Math.PI, (r() - 0.5) * 0.3));
    chips.setMatrixAt(i, m.compose(new THREE.Vector3(x, 0.02, z), q, new THREE.Vector3(0.18 + r() * 0.3, 0.035, 0.07 + r() * 0.1)));
    chips.setColorAt(i, new THREE.Color(CHIPS[Math.floor(r() * CHIPS.length)]));
  }
  chips.receiveShadow = true; scene.add(chips);
  // dug-out damp patches under the swings and where people land
  const damp = new THREE.MeshBasicMaterial({ color: "#3a2617", transparent: true, opacity: 0.28, depthWrite: false });
  for (const [x, z, s] of [[-6, -14, 2], [-1.5, -14, 2.3], [3, -14, 2], [7.5, -14, 1.9], [-1, 5.5, 1.6]] as const) {
    const p = mesh(scene, new THREE.CircleGeometry(s, 28), damp, x, 0.045, z, false); p.rotation.x = -Math.PI / 2; p.scale.y = 1.4; p.receiveShadow = false;
  }
  // grass tufts beyond the border
  const tuft = new THREE.InstancedMesh(new THREE.ConeGeometry(0.16, 0.8, 4), flat("#ffffff", 1), 1400);
  for (let i = 0; i < 1400; i++) {
    const a = r() * Math.PI * 2, R = 30 + r() * 30, x = Math.max(-62, Math.min(62, Math.sin(a) * R * 1.2)), z = -2 + Math.cos(a) * R * 1.2;
    const inside = Math.abs(x) < 27.5 && z > -31.5 && z < 27.5;
    tuft.setMatrixAt(i, m.compose(new THREE.Vector3(inside ? x + 30 : x, 0.3, z), q.identity(), new THREE.Vector3(1, 0.6 + r(), 1)));
    tuft.setColorAt(i, new THREE.Color(["#6a9a42", "#4f7c34", "#7aa84a"][Math.floor(r() * 3)]));
  }
  scene.add(tuft);
  // timber border and the lawn beyond it
  const timber = std({ map: tiled(woodTexture("#8a5a34", "#5c3a20", 503), 8, 1), roughness: 0.9 });
  for (const [x, z, w, d] of [[0, -30.3, 52.8, 0.8], [0, 26.3, 52.8, 0.8], [-26.3, -2, 0.8, 57], [26.3, -2, 0.8, 57]] as const) box(scene, timber, w, 0.55, d, x, 0.27, z);
  const grass = paint(1024, 1024, (g) => {
    const rr = rng(504);
    g.fillStyle = "#54813a"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 22000; i++) { g.fillStyle = rr() < 0.5 ? "rgba(170,210,100,0.35)" : "rgba(20,50,10,0.35)"; g.fillRect(rr() * 1024, rr() * 1024, 2, 3 + rr() * 7); }
  });
  const lawn = mesh(scene, new THREE.PlaneGeometry(600, 600), std({ map: tiled(grass, 18, 18), roughness: 1 }), 0, -0.06, 0, false);
  lawn.rotation.x = -Math.PI / 2;
};

const woodTexture = (base: string, line: string, seed: number) => paint(512, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = line;
  for (let i = 0; i < 160; i++) { const y = r() * 512; g.globalAlpha = 0.25 + r() * 0.5; g.lineWidth = 1 + r() * 3; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(170, y + r() * 14 - 7, 340, y + r() * 14 - 7, 512, y); g.stroke(); }
  g.globalAlpha = 1;
});

const swingSet = (scene: THREE.Object3D, skip: number[]) => {
  const steel = std({ color: "#43566e", metalness: 0.55, roughness: 0.4 });
  const chain = std({ color: "#8c919c", metalness: 0.7, roughness: 0.35 });
  const rubber = flat("#1f1e24", 0.6);
  const { z, top, seatY, seatX } = SWING;
  bar(scene, steel, [-9.6, top, z], [11.1, top, z], 0.32);
  for (const x of [-9, 10.5]) for (const s of [-1, 1]) {
    bar(scene, steel, [x, top, z], [x + (x < 0 ? -0.9 : 0.9), 0, z + s * 3.6], 0.3);
    mesh(scene, new THREE.CylinderGeometry(0.55, 0.65, 0.3, 14), flat("#8b867e"), x + (x < 0 ? -0.9 : 0.9), 0.14, z + s * 3.6);
  }
  seatX.forEach((x, i) => {
    for (const s of [-1, 1]) mesh(scene, new THREE.TorusGeometry(0.22, 0.07, 8, 16), chain, x + s * 0.8, top - 0.25, z);
    if (skip.includes(i)) return;
    for (const s of [-1, 1]) {
      bar(scene, chain, [x + s * 0.8, top - 0.3, z], [x + s * 0.8, seatY, z], 0.05);
      for (let y = seatY + 0.4; y < top - 0.5; y += 0.55) { const l = mesh(scene, new THREE.TorusGeometry(0.11, 0.035, 6, 10), chain, x + s * 0.8, y, z, false); l.rotation.y = (y * 7) % 2 > 1 ? 0 : Math.PI / 2; }
    }
    box(scene, rubber, 1.9, 0.18, 0.75, x, seatY, z);
  });
};

const gazebo = (scene: THREE.Object3D) => {
  const g = new THREE.Group(); g.position.set(-9.5, 0, -25); g.rotation.y = 0.18; scene.add(g);
  const wood = std({ map: woodTexture("#7c3f28", "#4a2214", 511), roughness: 0.75 });
  const roof = std({ map: tiled(shingleTexture(), 6, 3), roughness: 0.9, flatShading: true });
  const R = 4.6;
  mesh(g, new THREE.CylinderGeometry(R + 0.3, R + 0.5, 0.9, 8), std({ map: woodTexture("#6e4a32", "#3e2616", 512), roughness: 0.9 }), 0, 0.45, 0);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + Math.PI / 8, b = a + Math.PI / 4;
    const p: [number, number] = [Math.sin(a) * R, Math.cos(a) * R], n: [number, number] = [Math.sin(b) * R, Math.cos(b) * R];
    bar(g, wood, [p[0], 0.9, p[1]], [p[0], 7.2, p[1]], 0.24);
    for (const y of [2.9, 6.7]) bar(g, wood, [p[0], y, p[1]], [n[0], y, n[1]], 0.13);
    if (i !== 7) for (let k = 1; k < 7; k++) { const t = k / 7, x = p[0] + (n[0] - p[0]) * t, zz = p[1] + (n[1] - p[1]) * t; bar(g, wood, [x, 0.9, zz], [x, 2.9, zz], 0.07); }
    for (const s of [0.18, 0.82]) { const x = p[0] + (n[0] - p[0]) * s, zz = p[1] + (n[1] - p[1]) * s; bar(g, wood, [x, 6.7, zz], [s < 0.5 ? p[0] : n[0], 5.7, s < 0.5 ? p[1] : n[1]], 0.09); }
  }
  mesh(g, new THREE.ConeGeometry(R + 1.2, 2.8, 8), roof, 0, 8.6, 0).rotation.y = Math.PI / 8;
  mesh(g, new THREE.CylinderGeometry(1.1, 1.2, 0.9, 8), wood, 0, 9.8, 0);
  mesh(g, new THREE.ConeGeometry(1.7, 1.3, 8), roof, 0, 10.85, 0).rotation.y = Math.PI / 8;
  mesh(g, new THREE.SphereGeometry(0.28, 12, 10), flat("#c8a24a", 0.35, 0.6), 0, 11.6, 0);
};

const shingleTexture = () => paint(512, 512, (g) => {
  const r = rng(513);
  g.fillStyle = "#4a2c28"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 46) for (let x = -40; x < 512; x += 40) {
    g.fillStyle = ["#6a3a30", "#5a322c", "#744438", "#523028"][Math.floor(r() * 4)];
    g.fillRect(x + ((y / 46) % 2) * 20 + 2, y + 3, 36, 40);
  }
});

const slideTower = (scene: THREE.Object3D) => {
  const g = new THREE.Group(); g.position.set(11, 0, -22); g.rotation.y = -0.35; scene.add(g);
  const blue = flat("#2c4a7c", 0.45, 0.25), red = flat("#c2443c", 0.55), yellow = flat("#e0b23a", 0.55), deck = flat("#3c3f4a", 0.8);
  for (const x of [-2, 2]) for (const z of [-2, 2]) bar(g, blue, [x, 0, z], [x, 7.6, z], 0.24);
  box(g, deck, 4.6, 0.35, 4.6, 0, 3.9, 0);
  mesh(g, new THREE.ConeGeometry(3.6, 1.9, 4), red, 0, 8.5, 0).rotation.y = Math.PI / 4;
  for (const z of [-2, 2]) { bar(g, yellow, [-2, 5.6, z], [2, 5.6, z], 0.12); for (let x = -1.5; x <= 1.6; x += 0.6) bar(g, yellow, [x, 4.1, z], [x, 5.6, z], 0.07); }
  // the chute toward the front-left, with side lips
  const chute = new THREE.Group(); chute.position.set(-2.2, 4, 0); g.add(chute);
  const len = 6.2, drop = 3.4, ang = Math.atan2(drop, len * 0.85), L = Math.hypot(len * 0.85, drop);
  const c = new THREE.Group(); c.rotation.z = ang; chute.add(c);
  box(c, yellow, L, 0.18, 1.7, -L / 2, 0, 0);
  for (const s of [-1, 1]) box(c, yellow, L, 0.55, 0.18, -L / 2, 0.3, s * 0.93);
  box(g, yellow, 1.4, 0.18, 1.7, -2.2 - len * 0.85 - 0.6, 0.6, 0);
  // ladder
  for (const z of [-0.9, 0.9]) bar(g, blue, [4.1, 0, z], [2.2, 4, z], 0.12);
  for (let k = 1; k < 7; k++) bar(g, chainMat(), [4.1 - 1.9 * (k / 7), 4 * (k / 7), -0.9], [4.1 - 1.9 * (k / 7), 4 * (k / 7), 0.9], 0.1);
};
const chainMat = () => std({ color: "#8c919c", metalness: 0.7, roughness: 0.35 });

const trees = (scene: THREE.Object3D) => {
  const r = rng(521);
  const spots: [number, number, number][] = [];
  // a dense wall behind the gazebo and swings, sparser toward the sides and behind the camera
  for (let x = -60; x <= 9; x += 4.6) spots.push([x + (r() - 0.5) * 3, -38 - r() * 7, 1]);
  for (let x = -58; x <= 10; x += 6) spots.push([x + (r() - 0.5) * 4, -52 - r() * 8, 1.25]);
  for (let x = 48; x <= 74; x += 6) spots.push([x + (r() - 0.5) * 3, -44 - r() * 8, 1]);
  for (let x = -55; x <= 70; x += 7) spots.push([x + (r() - 0.5) * 4, -72 - r() * 10, 1.3]);
  for (let z = -34; z <= 34; z += 7.5) { spots.push([-33 - r() * 8, z + (r() - 0.5) * 4, 1]); spots.push([34 + r() * 8, z + (r() - 0.5) * 4, 1]); }
  for (let x = -40; x <= 42; x += 8) spots.push([x + (r() - 0.5) * 4, 40 + r() * 10, 1]);
  const bark = std({ map: tiled(woodTexture("#5a4232", "#2e2018", 522), 1, 3), roughness: 1 });
  const PER = 34, leaves = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), std({ color: "#ffffff", roughness: 1, flatShading: true }), spots.length * PER);
  const tufts = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), std({ color: "#ffffff", roughness: 1, flatShading: true }), spots.length * PER * 4);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const greens = ["#2c4a2a", "#365a30", "#24402a", "#40682f", "#2e5434"], tops = ["#4f7a32", "#5d8a38", "#47702f", "#6a9440"];
  let n = 0;
  for (const [x, z, k] of spots) {
    const h = (15 + r() * 7) * k;
    mesh(scene, new THREE.CylinderGeometry(0.28 * k, (0.5 + r() * 0.3) * k, h * 0.7, 8), bark, x, h * 0.35, z);
    for (let b = 0; b < 3; b++) { const a = r() * Math.PI * 2, y0 = h * (0.28 + b * 0.1); bar(scene, bark, [x, y0, z], [x + Math.cos(a) * 2.6 * k, y0 + 2.4 * k, z + Math.sin(a) * 2.6 * k], 0.14 * k); }
    const pine = r() < 0.22;
    for (let i = 0; i < PER; i++, n++) {
      const s = (0.9 + r() * 1.3) * k, up = r();
      q.setFromEuler(e.set(r() * 3, r() * 3, r() * 3));
      const wd = pine ? 1 - up * 0.85 : 0.55 + Math.sin(Math.PI * (0.15 + up * 0.75)) * 0.55;
      leaves.setMatrixAt(n, m.compose(new THREE.Vector3(x + (r() - 0.5) * 7 * k * wd, h * 0.42 + up * h * 0.62, z + (r() - 0.5) * 6 * k * wd), q, new THREE.Vector3(s * (pine ? 0.8 : 1), s * 0.8, s * (pine ? 0.8 : 1))));
      for (let t = 0; t < 4; t++) { const j = n * 4 + t; tufts.setMatrixAt(j, m.compose(new THREE.Vector3(x + (r() - 0.5) * 8.4 * k * wd, h * 0.4 + up * h * 0.66 + (r() - 0.5) * 2 * k, z + (r() - 0.5) * 7 * k * wd), q.setFromEuler(e.set(r() * 3, r() * 3, r() * 3)), new THREE.Vector3(0.6, 0.14, 0.34))); tufts.setColorAt(j, new THREE.Color(tops[Math.floor(r() * tops.length)])); }
      const pal = up > 0.62 ? tops : greens;
      leaves.setColorAt(n, new THREE.Color(pal[Math.floor(r() * pal.length)]));
    }
  }
  scene.add(leaves, tufts);
  // low hedge in front of the back wall
  const bush = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), std({ color: "#ffffff", roughness: 1, flatShading: true }), 90);
  for (let i = 0; i < 90; i++) {
    const x = -46 + i * 0.75 + r(), s = 0.7 + r() * 0.8;
    bush.setMatrixAt(i, m.compose(new THREE.Vector3(x, s * 0.6, -34 - r() * 1.5), q.identity(), new THREE.Vector3(s * 1.2, s, s)));
    bush.setColorAt(i, new THREE.Color(greens[Math.floor(r() * greens.length)]));
  }
  scene.add(bush);
  // a far band of woods that closes the horizon on every side
  const far = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), std({ color: "#ffffff", roughness: 1, flatShading: true }), 520);
  for (let i = 0; i < 520; i++) {
    const a = (i / 520) * Math.PI * 2, R = 112 + r() * 26, sz = 6 + r() * 6;
    far.setMatrixAt(i, m.compose(new THREE.Vector3(Math.sin(a) * R, sz * 0.55 + r() * 5, Math.cos(a) * R), q.identity(), new THREE.Vector3(sz, sz * (0.9 + r() * 0.5), sz)));
    far.setColorAt(i, new THREE.Color(["#33523a", "#3c5e40", "#2c4834"][Math.floor(r() * 3)]));
  }
  scene.add(far);
};

const fence = (scene: THREE.Object3D) => {
  const white = flat("#d8d2c2", 0.7);
  for (const [a, b] of [[[-30, 31], [30, 31]], [[-30, -32], [-30, 31]], [[30, -32], [30, 31]]] as const) {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.round(L / 0.9);
    for (let i = 0; i <= n; i++) { const t = i / n; box(scene, white, 0.28, 2.3, 0.28, a[0] + (b[0] - a[0]) * t, 1.15, a[1] + (b[1] - a[1]) * t); }
    for (const y of [0.8, 1.8]) bar(scene, white, [a[0], y, a[1]], [b[0], y, b[1]], 0.1);
  }
  const wood = std({ map: woodTexture("#96643a", "#5e381e", 551), roughness: 0.85 }), iron = flat("#2c2c34", 0.5, 0.5);
  const t = new THREE.Group(); t.position.set(7, 0, 20); t.rotation.y = -0.4; scene.add(t);
  for (const z of [-0.8, -0.27, 0.27, 0.8]) box(t, wood, 5.4, 0.2, 0.5, 0, 2.5, z);
  for (const s of [-1, 1]) { box(t, wood, 5.4, 0.2, 0.7, 0, 1.4, s * 1.9); for (const x of [-2.2, 2.2]) bar(t, iron, [x, 0, s * 2], [x, 2.4, s * 0.5], 0.14); }
  for (const [x, z] of [[-12, -34.5], [5, -34.5], [-22, 19], [19, 22]] as const) mesh(scene, new THREE.IcosahedronGeometry(1.8, 1), std({ color: "#3a6a30", roughness: 1, flatShading: true }), x, 1.2, z);
};

const school = (scene: THREE.Object3D) => {
  const front = paint(1024, 384, (g) => {
    const r = rng(531);
    g.fillStyle = "#d9c49c"; g.fillRect(0, 0, 1024, 384);
    for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,245,220,0.14)" : "rgba(120,90,50,0.12)"; g.fillRect(r() * 1024, r() * 384, 6, 3); }
    g.fillStyle = "#f2ead8"; g.fillRect(0, 0, 1024, 26); g.fillRect(0, 186, 1024, 14);
    for (let row = 0; row < 2; row++) for (let i = 0; i < 12; i++) {
      const x = 20 + i * 84, y = 52 + row * 178;
      g.fillStyle = "#f2ead8"; g.fillRect(x - 5, y - 5, 66, 112);
      g.fillStyle = r() < 0.3 ? "#b8ccd8" : "#3c5468"; g.fillRect(x, y, 56, 102);
      g.fillStyle = "#f2ead8"; g.fillRect(x + 26, y, 4, 102); g.fillRect(x, y + 48, 56, 4);
    }
  });
  const wall = std({ map: front, roughness: 0.9 });
  const g = new THREE.Group(); g.position.set(27, 0, -56); g.rotation.y = -0.22; scene.add(g);
  box(g, wall, 40, 15, 10, 0, 7.5, 0);
  box(g, flat("#8a5a44"), 41.5, 1.1, 11.5, 0, 15.5, 0);
  box(g, flat("#6e6a66"), 40.4, 1.2, 10.4, 0, 0.6, 0);
};

const extras = (scene: THREE.Object3D) => {
  const wood = std({ map: woodTexture("#a06c40", "#6a4022", 541), roughness: 0.8 }), iron = flat("#2c2c34", 0.5, 0.5);
  const bench = new THREE.Group(); bench.position.set(-13, 0, -9); bench.rotation.y = 0.85; scene.add(bench);
  for (const z of [-0.45, 0, 0.45]) box(bench, wood, 5, 0.18, 0.4, 0, 1.5, z);
  for (const y of [2.2, 2.75]) box(bench, wood, 5, 0.4, 0.16, 0, y, -0.75);
  for (const x of [-2.1, 2.1]) { box(bench, iron, 0.2, 1.5, 1.3, x, 0.75, 0); box(bench, iron, 0.18, 1.6, 0.16, x, 2.3, -0.8); }
  box(bench, flat("#2f7ad8", 0.7), 1.1, 1.2, 0.7, 1.4, 2.2, 0);       // backpack
  box(bench, flat("#24589c", 0.7), 0.8, 0.5, 0.2, 1.4, 2, 0.42);
  mesh(bench, new THREE.CylinderGeometry(0.2, 0.2, 0.8, 14), flat("#e8404a", 0.4), -0.6, 2.0, 0.1); // bottle
  mesh(bench, new THREE.CylinderGeometry(0.1, 0.12, 0.2, 10), flat("#f2f2f2", 0.4), -0.6, 2.48, 0.1);
  const ball = new THREE.Group(); ball.position.set(10.5, 0.75, -8); scene.add(ball);
  mesh(ball, new THREE.SphereGeometry(0.75, 24, 16), flat("#e8e4da", 0.5));
  mesh(ball, new THREE.TorusGeometry(0.75, 0.05, 6, 36), flat("#c2443c", 0.5)).rotation.x = 1.1;
  const bin = new THREE.Group(); bin.position.set(14, 0, -6); scene.add(bin);
  mesh(bin, new THREE.CylinderGeometry(1, 0.85, 2.4, 14), flat("#3a6a44", 0.7, 0.2), 0, 1.2, 0);
  mesh(bin, new THREE.TorusGeometry(1.02, 0.1, 8, 24), iron, 0, 2.4, 0).rotation.x = Math.PI / 2;
  // fallen leaves
  const r = rng(542), leaf = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), flat("#ffffff", 1), 160), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < 160; i++) {
    q.setFromEuler(e.set(0, r() * 6.3, 0));
    leaf.setMatrixAt(i, m.compose(new THREE.Vector3((r() - 0.5) * 40, 0.06, -24 + r() * 40), q, new THREE.Vector3(0.28, 0.02, 0.18)));
    leaf.setColorAt(i, new THREE.Color(["#8a9a3a", "#c8902e", "#a0662a", "#667a30"][Math.floor(r() * 4)]));
  }
  scene.add(leaf);
};

export const buildPlayground = (scene: THREE.Scene, p: PlaygroundParams) => {
  ground(scene);
  swingSet(scene, p.skipSeats);
  if (p.gazebo) gazebo(scene);
  if (p.slide) slideTower(scene);
  trees(scene);
  school(scene);
  fence(scene);
  if (p.extras) extras(scene);
};
