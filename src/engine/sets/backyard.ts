// Sunny suburban back yards (funny-remix backyard fails). Two corners of one world:
//  A at the origin: sandstone patio with a small black table and chair, in front of the brick house (the house itself
//    is the effect `brickHouse`, so it can lift off and lose its front wall);
//  B around x = 30: grey slab patio with a wooden fence, green slide, step ladder and pergola beams (hammock corner).
// Around both: lawn, neighbours' houses, trees. Camera side is +z. Seeded.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export const PATIO_X = 30;

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const bar = (p: THREE.Object3D, mat: THREE.Material, a: [number, number, number], b: [number, number, number], r: number) => {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), d = vb.clone().sub(va);
  const m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 10), mat);
  m.position.copy(va).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
};
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const tiled = (t: THREE.CanvasTexture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };

const slabs = (cols: string[], gap: string, n: number, seed: number) => paint(1024, 1024, (g) => {
  const r = rng(seed), s = 1024 / n;
  g.fillStyle = gap; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < n; i++) for (let k = -1; k < n; k++) {
    const x = k * s + (i % 2) * s * 0.5;
    g.fillStyle = cols[Math.floor(r() * cols.length)]; g.fillRect(x + 4, i * s + 4, s - 8, s - 8);
    for (let j = 0; j < 260; j++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.13)" : "rgba(60,40,20,0.12)"; g.fillRect(x + 6 + r() * (s - 14), i * s + 6 + r() * (s - 14), 2 + r() * 5, 2 + r() * 4); }
  }
});
const woodTex = (base: string, line: string, seed: number) => paint(256, 512, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 256, 512); g.strokeStyle = line;
  for (let i = 0; i < 70; i++) { const x = r() * 256; g.globalAlpha = 0.2 + r() * 0.5; g.lineWidth = 1 + r() * 2.5; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + r() * 12 - 6, 170, x + r() * 12 - 6, 340, x, 512); g.stroke(); }
  g.globalAlpha = 1;
});

const ground = (scene: THREE.Object3D) => {
  const r = rng(801);
  const grass = paint(1024, 1024, (g) => {
    const rr = rng(802);
    g.fillStyle = "#5f9438"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 24000; i++) { g.fillStyle = rr() < 0.5 ? "rgba(190,230,110,0.3)" : "rgba(30,70,15,0.3)"; g.fillRect(rr() * 1024, rr() * 1024, 2, 3 + rr() * 7); }
  });
  mesh(scene, new THREE.PlaneGeometry(500, 500), std({ map: tiled(grass, 16, 16), roughness: 1 }), 0, -0.04, 0, false).rotation.x = -Math.PI / 2;
  const sand = slabs(["#d8b98a", "#cfae7e", "#e0c498", "#c9a676"], "#8f7653", 6, 803);
  mesh(scene, new THREE.PlaneGeometry(22, 26), std({ map: tiled(sand, 1.5, 1.8), roughness: 0.95 }), -1, 0, 3, false).rotation.x = -Math.PI / 2;
  const grey = slabs(["#b9b8b4", "#aeada9", "#c4c3be", "#a5a4a0"], "#6c6a66", 5, 804);
  mesh(scene, new THREE.PlaneGeometry(20, 24), std({ map: tiled(grey, 1.6, 1.9), roughness: 0.9 }), PATIO_X, 0, 3, false).rotation.x = -Math.PI / 2;
  const tuft = new THREE.InstancedMesh(new THREE.ConeGeometry(0.12, 0.6, 4), flat("#ffffff", 1), 1500);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < 1500; i++) {
    let x = -45 + r() * 100, z = -30 + r() * 62;
    if ((Math.abs(x + 1) < 11.4 && Math.abs(z - 3) < 13.4) || (Math.abs(x - PATIO_X) < 10.4 && Math.abs(z - 3) < 12.4)) x += 58;
    tuft.setMatrixAt(i, m.compose(new THREE.Vector3(x, 0.22, z), q, new THREE.Vector3(1, 0.5 + r(), 1)));
    tuft.setColorAt(i, new THREE.Color(["#6fae40", "#54902f", "#83bc4c"][Math.floor(r() * 3)]));
  }
  scene.add(tuft);
};

/** a plank fence with posts and a top rail */
const fence = (scene: THREE.Object3D, x0: number, z0: number, x1: number, z1: number, h: number) => {
  const r = rng(Math.round(Math.abs(x0 * 13 + z0 * 7)) + 5);
  const woods = ["#8a8172", "#7d7466", "#968d7d"].map((c, i) => std({ map: woodTex(c, "#4a443a", 811 + i), roughness: 0.95 }));
  const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 0.72), ang = -Math.atan2(z1 - z0, x1 - x0);
  for (let i = 0; i <= n; i++) {
    const t = i / n, hh = h + (r() - 0.5) * 0.14;
    box(scene, woods[Math.floor(r() * 3)], 0.62, hh, 0.16, x0 + (x1 - x0) * t, hh / 2, z0 + (z1 - z0) * t).rotation.y = ang;
  }
  for (const y of [0.55, h - 0.45]) bar(scene, woods[1], [x0, y, z0 + 0.14], [x1, y, z1 + 0.14], 0.12);
  for (let i = 0; i <= Math.ceil(L / 6); i++) { const t = i / Math.ceil(L / 6); box(scene, woods[1], 0.42, h + 0.4, 0.42, x0 + (x1 - x0) * t, (h + 0.4) / 2, z0 + (z1 - z0) * t).rotation.y = ang; }
};

/** a neighbour's house: brick or render walls, tiled gable roof, framed windows, chimney */
const neighbour = (scene: THREE.Object3D, x: number, z: number, yaw: number, seed: number) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = yaw; scene.add(g);
  const w = 9 + r() * 5, h = 7 + r() * 3, d = 8;
  const wall = flat(["#b5563c", "#c9b79a", "#a8493a", "#d8d2c4", "#9c6a50"][Math.floor(r() * 5)], 0.9);
  const roof = flat(["#4a4a52", "#6a3a30", "#3c4250", "#7a4636"][Math.floor(r() * 4)], 0.8);
  const white = flat("#eeeae0", 0.6), glass = std({ color: "#4a6a86", roughness: 0.15, metalness: 0.4 });
  box(g, wall, w, h, d, 0, h / 2, 0);
  const tri = new THREE.Shape(); tri.moveTo(-d / 2 - 0.5, 0); tri.lineTo(d / 2 + 0.5, 0); tri.lineTo(0, 3.6); tri.closePath();
  const rg = new THREE.ExtrudeGeometry(tri, { depth: w + 0.8, bevelEnabled: false }); rg.translate(0, 0, -(w + 0.8) / 2);
  mesh(g, rg, roof, 0, h, 0).rotation.y = Math.PI / 2;
  for (const side of [1, -1]) for (let i = 0; i < 3; i++) for (let k = 0; k < 2; k++) {
    const wx = -w / 2 + (i + 0.5) * (w / 3), wy = 2.1 + k * 3.2;
    if (wy > h - 1) continue;
    box(g, white, 1.7, 1.9, 0.18, wx, wy, side * d / 2, false);
    box(g, glass, 1.4, 1.6, 0.24, wx, wy, side * d / 2, false);
    box(g, white, 0.12, 1.6, 0.3, wx, wy, side * d / 2, false);
  }
  box(g, wall, 1.1, 2.6, 1.1, w * 0.28, h + 2.6, 0);
  box(g, flat("#c96a3c"), 0.5, 0.6, 0.5, w * 0.28, h + 4.1, 0);
};

type Sway = { o: THREE.Object3D; phase: number; lean: number; flutter: number; axis: "x" | "z" };
const tree = (world: THREE.Object3D, x: number, z: number, k: number, seed: number, sway: Sway[]) => {
  const r = rng(seed), scene = new THREE.Group(); scene.position.set(x, 0, z); world.add(scene);
  sway.push({ o: scene, phase: seed, lean: -0.1, flutter: 0.045, axis: "z" });
  mesh(scene, new THREE.CylinderGeometry(0.3 * k, 0.5 * k, 5 * k, 8), flat("#5a4230", 1), 0, 2.5 * k, 0);
  const greens = ["#3c6e30", "#4c8436", "#5f9a3e", "#35602c"];
  for (let i = 0; i < 16; i++) {
    const m = mesh(scene, new THREE.IcosahedronGeometry((0.9 + r() * 1.1) * k, 1), std({ color: greens[Math.floor(r() * 4)], roughness: 1, flatShading: true }),
      (r() - 0.5) * 4.6 * k, (5 + r() * 3.6) * k, (r() - 0.5) * 4 * k);
    m.rotation.set(r() * 3, r() * 3, r() * 3);
  }
};

const surroundings = (scene: THREE.Object3D, sway: Sway[]) => {
  const r = rng(821);
  let s = 900;
  for (let x = -70; x <= 90; x += 16) { neighbour(scene, x + (r() - 0.5) * 3, -36 - r() * 6, (r() - 0.5) * 0.2, s++); neighbour(scene, x + 7 + (r() - 0.5) * 3, -62 - r() * 8, (r() - 0.5) * 0.3, s++); }
  for (const x of [-36, -52, 62, 80]) for (let z = -16; z <= 30; z += 17) neighbour(scene, x + (r() - 0.5) * 4, z + (r() - 0.5) * 4, Math.PI / 2 + (r() - 0.5) * 0.2, s++);
  for (let x = -60; x <= 80; x += 19) neighbour(scene, x + (r() - 0.5) * 5, 52 + r() * 8, Math.PI, s++);
  for (let x = -60; x <= 90; x += 9) tree(scene, x + (r() - 0.5) * 4, -23 - r() * 4, 0.8 + r() * 0.5, s++, sway);
  for (const [x, z] of [[-22, -6], [-24, 14], [15, -14], [48, -8], [50, 16], [-18, 30], [16, 34], [44, 32], [13, -19]] as const) tree(scene, x, z, 0.8 + r() * 0.4, s++, sway);
  tree(scene, PATIO_X - 6.5, -11.5, 0.75, 1201, sway); tree(scene, PATIO_X + 7.5, -12, 0.85, 1202, sway);
  // far woods closing the horizon
  const far = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), std({ color: "#ffffff", roughness: 1, flatShading: true }), 420);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < 420; i++) {
    const a = (i / 420) * Math.PI * 2, R = 120 + r() * 30, sz = 6 + r() * 6;
    far.setMatrixAt(i, m.compose(new THREE.Vector3(Math.sin(a) * R, sz * 0.5 + r() * 4, Math.cos(a) * R), q, new THREE.Vector3(sz, sz, sz)));
    far.setColorAt(i, new THREE.Color(["#4a7a4a", "#578a50", "#3f6a46"][Math.floor(r() * 3)]));
  }
  scene.add(far);
};

const flowers = (scene: THREE.Object3D, x: number, z: number, seed: number) => {
  const r = rng(seed);
  mesh(scene, new THREE.CylinderGeometry(0.62, 0.45, 1, 14), flat("#b4603c", 0.8), x, 0.5, z);
  for (let i = 0; i < 9; i++) {
    mesh(scene, new THREE.IcosahedronGeometry(0.34, 1), flat("#4c8436", 1), x + (r() - 0.5) * 0.9, 1.1 + r() * 0.5, z + (r() - 0.5) * 0.9);
    mesh(scene, new THREE.SphereGeometry(0.13, 8, 6), flat(["#e8404a", "#f4c23a", "#f08ab0"][Math.floor(r() * 3)], 0.6), x + (r() - 0.5) * 1.1, 1.45 + r() * 0.4, z + (r() - 0.5) * 1.1);
  }
};

/** corner A: the little black table and chair in the front, pots by the house, the side fence */
const cornerA = (scene: THREE.Object3D) => {
  const iron = flat("#25262c", 0.45, 0.6);
  const t = new THREE.Group(); t.position.set(-2.3, 0, 2.6); t.rotation.y = 0.12; scene.add(t);
  box(t, std({ color: "#3a4048", roughness: 0.2, metalness: 0.5 }), 2.2, 0.1, 1.7, 0, 1.55, 0);
  for (const z of [-0.85, 0.85]) box(t, iron, 2.3, 0.14, 0.1, 0, 1.55, z);
  for (const x of [-1.12, 1.12]) box(t, iron, 0.1, 0.14, 1.7, x, 1.55, 0);
  for (const x of [-0.95, 0.95]) for (const z of [-0.7, 0.7]) bar(t, iron, [x, 0, z], [x * 0.92, 1.55, z * 0.92], 0.07);
  mesh(t, new THREE.CylinderGeometry(0.16, 0.16, 0.6, 12), std({ color: "#bfe4f4", roughness: 0.1, metalness: 0.2 }), 0.35, 1.9, -0.2);
  mesh(t, new THREE.CylinderGeometry(0.09, 0.09, 0.14, 10), flat("#2f7ad8"), 0.35, 2.26, -0.2);
  const c = new THREE.Group(); c.position.set(-3.1, 0, 4.6); c.rotation.y = 0.9; scene.add(c);
  box(c, iron, 1.7, 0.14, 1.6, 0, 1.05, 0);
  for (const x of [-0.78, 0.78]) for (const z of [-0.72, 0.72]) bar(c, iron, [x, 0, z], [x, z < 0 ? 2.5 : 1.05, z], 0.07);
  for (let i = -3; i <= 3; i++) bar(c, iron, [i * 0.22, 1.1, -0.72], [i * 0.22, 2.5, -0.72], 0.035);
  bar(c, iron, [-0.8, 2.5, -0.72], [0.8, 2.5, -0.72], 0.08);
  flowers(scene, 8.4, -6.6, 831); flowers(scene, -10.8, -5.8, 832); flowers(scene, 9.3, -1.5, 833);
  fence(scene, -12, -9, -12, 16, 3.2);
  fence(scene, 8, -8.6, 14, -8.6, 3.8);
  fence(scene, 14, -20, 14, 14, 2.6);
};

/** corner B: fence, green slide, step ladder, pergola beams, pots and toys */
const cornerB = (scene: THREE.Object3D, sway: Sway[]) => {
  const X = PATIO_X;
  fence(scene, X - 11, -8.5, X + 11, -8.5, 3.4);
  fence(scene, X + 11, -8.5, X + 11, 14, 3.4);
  const green = flat("#5ec22e", 0.35), alu = std({ color: "#c9ced4", roughness: 0.35, metalness: 0.75 });
  const s = new THREE.Group(); s.position.set(X + 3.4, 0, -12); s.rotation.y = -0.25; scene.add(s);
  for (const x of [-0.6, 0.6]) { bar(s, flat("#8a6a48"), [x + 3, 0, 0], [x + 3, 5.4, 0], 0.18); }
  box(s, flat("#8a6a48"), 1.8, 0.2, 1.6, 3, 5, 0);
  const chute = new THREE.Group(); chute.position.set(2.2, 5, 0); chute.rotation.z = 0.56; s.add(chute);
  box(chute, green, 6.6, 0.16, 1.5, -3.2, 0, 0);
  for (const z of [-0.8, 0.8]) box(chute, green, 6.6, 0.55, 0.18, -3.2, 0.3, z);
  const l = new THREE.Group(); l.position.set(X - 2.6, 0, -6.8); l.rotation.y = 0.35; scene.add(l);
  for (const x of [-0.75, 0.75]) { bar(l, alu, [x, 0, 0.9], [x * 0.75, 4.6, -0.2], 0.09); bar(l, alu, [x, 0, -1.3], [x * 0.75, 4.6, -0.2], 0.08); }
  for (let k = 1; k < 7; k++) { const u = k / 7; box(l, alu, 1.55 - u * 0.35, 0.09, 0.28, 0, 4.6 * u, 0.9 - 1.1 * u); }
  const beam = std({ map: woodTex("#c58a4c", "#7a4c22", 841), roughness: 0.7 });
  for (const z of [-7.4, -5.6]) box(scene, beam, 22, 0.42, 0.36, X, 7.3, z);
  for (let x = -10; x <= 10; x += 2.5) box(scene, beam, 0.3, 0.3, 4.4, X + x, 7.65, -6.5);
  for (const x of [-10.6, 10.6]) box(scene, beam, 0.45, 7.3, 0.45, X + x, 3.65, -7.4);
  const bulb = std({ color: "#fff2c0", emissive: "#e8c060", emissiveIntensity: 0.6, roughness: 0.3 });
  for (let x = -9; x <= 9; x += 2.2) {
    const g = new THREE.Group(); g.position.set(X + x, 7.1, -5.6); scene.add(g);
    const drop = 0.5 + 0.2 * Math.abs(Math.sin(x));
    mesh(g, new THREE.CylinderGeometry(0.025, 0.025, drop, 5), flat("#2a2a2e"), 0, -drop / 2, 0, false);
    mesh(g, new THREE.SphereGeometry(0.17, 10, 8), bulb, 0, -drop - 0.1, 0, false);
    sway.push({ o: g, phase: x, lean: 0.85, flutter: 0.3, axis: "z" });
  }
  flowers(scene, X - 8.4, -6.8, 842); flowers(scene, X + 8.2, -6.4, 843); flowers(scene, X + 9.2, 3.5, 844);
  mesh(scene, new THREE.SphereGeometry(0.6, 22, 16), flat("#2f7ad8", 0.4), X + 5.8, 0.6, -5.6);
  const trike = new THREE.Group(); trike.position.set(X + 7.4, 0, -4); trike.rotation.y = -0.6; scene.add(trike);
  box(trike, flat("#e2405a", 0.4), 1.6, 0.4, 0.5, 0, 0.8, 0);
  for (const [x, z] of [[0.8, 0], [-0.7, 0.45], [-0.7, -0.45]] as const) mesh(trike, new THREE.TorusGeometry(0.34, 0.11, 8, 18), flat("#22232a", 0.6), x, 0.42, z);
  bar(trike, flat("#f4c23a", 0.5), [0.8, 0.5, 0], [0.55, 1.6, 0], 0.08); bar(trike, flat("#f4c23a", 0.5), [0.55, 1.6, -0.45], [0.55, 1.6, 0.45], 0.07);
};

/** `wind` [{f, v 0..1}]: trees lean and shake, the pergola bulbs swing */
export const buildBackyard = (scene: THREE.Scene, params: Record<string, unknown> = {}) => {
  const sway: Sway[] = [];
  ground(scene);
  cornerA(scene);
  cornerB(scene, sway);
  surroundings(scene, sway);
  const wind = params.wind as { f: number; v: number }[] | undefined;
  if (!wind) return;
  const power = (f: number) => {
    let i = 1;
    while (i < wind.length - 1 && f > wind[i].f) i++;
    const p = wind[Math.max(0, i - 1)], q = wind[Math.min(i, wind.length - 1)];
    return p === q ? p.v : p.v + (q.v - p.v) * Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
  };
  return [{ object: new THREE.Group(), update: (f: number) => {
    const w = power(f);
    for (const it of sway) it.o.rotation[it.axis] = w * (it.lean + it.flutter * Math.sin(f * 0.55 + it.phase * 1.7));
  } }];
};
