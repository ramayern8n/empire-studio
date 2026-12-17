// The places of "cookie trade": the park lake, the bakery, Nana's street, the mansion (yard with pool, hall, kitchen).
// Floor y = 0, the camera side is +z, the action stands around the origin. Static and seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.75, glow = 0.05, metalness = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas, [rx, ry]); t.anisotropy = 8; return t; };
const add = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = false) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; p.add(o); return o;
};
const box = (p: THREE.Object3D, m: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = false) => add(p, new THREE.BoxGeometry(w, h, d), m, x, y, z, cast);
const soft = (p: THREE.Object3D, m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.1, cast = true) => add(p, new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) / 2.05)), m, x, y, z, cast);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, cast = true, seg = 24) => add(p, new THREE.CylinderGeometry(r0, r1, h, seg), m, x, y, z, cast);
const floor = (p: THREE.Object3D, m: THREE.Material, w: number, d: number, x: number, y: number, z: number) => { const f = add(p, new THREE.PlaneGeometry(w, d), m, x, y, z); f.rotation.x = -Math.PI / 2; return f; };

const speckle = (base: string, dots: string[], n: number, seed: number, rx: number, ry: number) => paint(1024, 1024, (g) => {
  const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < n; i++) { g.fillStyle = dots[Math.floor(r() * dots.length)]; g.fillRect(r() * 1024, r() * 1024, 2 + r() * 4, 2 + r() * 6); }
}, rx, ry);
const grass = (seed: number, rx: number, ry: number) => speckle("#6dbb4a", ["rgba(40,110,30,0.28)", "rgba(170,230,100,0.25)"], 16000, seed, rx, ry);
const checker = (a: string, b: string, grout: string, n: number, rx: number, ry: number) => paint(1024, 1024, (g) => {
  const q = rng(5), s = 1024 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * s, j * s, s, s); }
  for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(150,140,130,${0.05 + q() * 0.12})`; g.lineWidth = 1 + q() * 2; g.beginPath(); const x = q() * 1024, y = q() * 1024; g.moveTo(x, y); g.bezierCurveTo(x + q() * 90, y + q() * 40, x + q() * 120, y - q() * 40, x + q() * 180, y + q() * 60); g.stroke(); }
  g.strokeStyle = grout; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.strokeRect(i * s, 0, 1, 1024); g.strokeRect(0, i * s, 1024, 1); }
}, rx, ry);
const bricks = (base: string, shades: string[], seed: number, rx: number, ry: number) => paint(512, 512, (g) => {
  const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let y = 0, row = 0; y < 512; y += 32, row++) for (let x = (row % 2) * -32; x < 512; x += 64) { g.fillStyle = shades[Math.floor(r() * shades.length)]; g.fillRect(x + 2, y + 2, 60, 28); }
}, rx, ry);

const sign = (p: THREE.Object3D, lines: [string, number, string][], w: number, h: number, bg: string, x: number, y: number, z: number, frame = "#5a4632") => {
  const tex = paint(Math.round(w * 110), Math.round(h * 110), (g) => {
    const W = g.canvas.width, H = g.canvas.height;
    g.fillStyle = bg; g.fillRect(0, 0, W, H); g.textAlign = "center"; g.textBaseline = "middle";
    let cy = H / 2 - lines.reduce((n, l) => n + l[1] * 110 * 1.15, 0) / 2;
    for (const [text, size, color] of lines) {
      let px = size * 110; g.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
      while (g.measureText(text).width > W * 0.9 && px > 8) g.font = `900 ${(px -= 3)}px "Arial Black", Arial, sans-serif`;
      g.fillStyle = color; g.fillText(text, W / 2, cy + size * 110 * 0.6); cy += size * 110 * 1.15;
    }
  });
  box(p, flat(frame, 0.6), w + 0.24, h + 0.24, 0.1, x, y, z - 0.07);
  add(p, new THREE.PlaneGeometry(w, h), std({ map: tex, roughness: 0.8, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.18 }), x, y, z);
};

const windowPane = (p: THREE.Object3D, w: number, h: number, x: number, y: number, z: number, frameColor = "#f8f4ea") => {
  const tex = paint(256, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#7ec4f5"); gr.addColorStop(1, "#d8f0ff"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.fillStyle = "rgba(255,255,255,0.9)"; for (const [cx, cy, r] of [[70, 80, 24], [96, 72, 30], [126, 84, 22], [190, 140, 18]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); }
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.moveTo(30, 0); g.lineTo(90, 0); g.lineTo(20, 256); g.lineTo(0, 256); g.lineTo(0, 120); g.fill();
  });
  add(p, new THREE.PlaneGeometry(w, h), std({ map: tex, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.45, roughness: 0.25 }), x, y, z);
  const fr = flat(frameColor, 0.5);
  for (const dx of [-w / 2, 0, w / 2]) box(p, fr, 0.18, h + 0.18, 0.16, x + dx, y, z + 0.05);
  for (const dy of [-h / 2, h / 6, h / 2]) box(p, fr, w + 0.18, 0.15, 0.16, x, y + dy, z + 0.05);
  box(p, fr, w + 0.6, 0.22, 0.45, x, y - h / 2 - 0.18, z + 0.18);
};
/** an arched top over a window: a half round pane with its frame and a keystone */
const arch = (p: THREE.Object3D, w: number, x: number, y: number, z: number, frame: THREE.Material) => {
  const glass = std({ color: "#a8d8f8", roughness: 0.2, emissive: "#8ac0e8", emissiveIntensity: 0.45 });
  add(p, new THREE.CircleGeometry(w / 2, 28, 0, Math.PI), glass, x, y, z + 0.01);
  add(p, new THREE.TorusGeometry(w / 2 + 0.08, 0.14, 8, 32, Math.PI), frame, x, y, z + 0.06);
  for (const a of [Math.PI / 4, Math.PI / 2, (3 * Math.PI) / 4]) box(p, frame, 0.09, w / 2, 0.08, x + Math.cos(a) * w * 0.25, y + Math.sin(a) * w * 0.25, z + 0.05).rotation.z = a - Math.PI / 2;
  box(p, frame, 0.45, 0.6, 0.3, x, y + w / 2 + 0.12, z + 0.12);
};
const shutters = (p: THREE.Object3D, w: number, h: number, x: number, y: number, z: number, color: string) => {
  const m = flat(color, 0.7, 0.1), slat = flat(color, 0.55, 0.2);
  for (const s of [-1, 1]) { const sx = x + s * (w / 2 + w * 0.2 + 0.08); box(p, m, w * 0.36, h, 0.14, sx, y, z + 0.08, true); for (let i = 0; i < 7; i++) box(p, slat, w * 0.27, 0.08, 0.06, sx, y - h / 2 + ((i + 0.7) * h) / 7.4, z + 0.17); }
};
const flowerBox = (p: THREE.Object3D, w: number, x: number, y: number, z: number, seed: number) => {
  const r = rng(seed), leaf = flat("#3f9a48", 0.8), heads = ["#ff5a7a", "#ffd23c", "#ffffff", "#ff8a3a"].map((c) => flat(c, 0.5, 0.25)), ico = new THREE.IcosahedronGeometry(0.2, 0);
  box(p, flat("#a85a36", 0.8, 0.1), w + 0.3, 0.45, 0.5, x, y, z + 0.3, true);
  for (let i = 0; i < Math.round(w * 9); i++) add(p, ico, leaf, x + (r() - 0.5) * w, y + 0.22 + r() * 0.18, z + 0.3 + (r() - 0.5) * 0.35);
  for (let i = 0; i < Math.round(w * 5); i++) add(p, ico, heads[i % 4], x + (r() - 0.5) * w, y + 0.34 + r() * 0.22, z + 0.42 + r() * 0.12).scale.setScalar(0.65);
};

const limb = (p: THREE.Object3D, m: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number) => {
  const d = b.clone().sub(a), o = add(p, new THREE.CylinderGeometry(r1, r0, d.length(), 9), m, 0, 0, 0, true);
  o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return o;
};
let BARK: THREE.Texture | null = null;
const bark = () => (BARK ??= paint(256, 256, (g) => {
  const r = rng(8); g.fillStyle = "#7d5434"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 420; i++) { g.strokeStyle = r() < 0.5 ? "rgba(50,28,14,0.5)" : "rgba(196,148,100,0.42)"; g.lineWidth = 2 + r() * 5; const x = r() * 256, y = r() * 256; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + 5 - r() * 10, y + 20, x + 5 - r() * 10, y + 44, x + 3 - r() * 6, y + 30 + r() * 70); g.stroke(); }
}, 2, 2));
const LEAVES = { oak: ["#2c6e2e", "#3f9438", "#5cb544", "#8ed35a"], blossom: ["#c65a86", "#ee86ab", "#ffaec8", "#ffdce8"], pine: ["#1d5438", "#28704a", "#348a54", "#52a862"] };
/** a tree with a barked trunk, real branches and a crown of many small leaves, darker below and lit on top */
const tree = (p: THREE.Object3D, x: number, z: number, s: number, seed: number, kind: "oak" | "blossom" | "pine" = "oak", leaves = 1100) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); g.rotation.y = r() * 6; p.add(g);
  const wood = std({ map: bark(), roughness: 1 }), tones = LEAVES[kind].map((c) => new THREE.Color(c));
  const V3 = (a: number, b: number, c: number) => new THREE.Vector3(a, b, c);
  limb(g, wood, V3(0, 0, 0), V3(0.12, 3.2, 0), 0.72, 0.48); limb(g, wood, V3(0.12, 3.2, 0), V3(-0.05, 6.4, 0), 0.48, 0.3);
  for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2 + r(); limb(g, wood, V3(Math.cos(a) * 0.3, 0.7, Math.sin(a) * 0.3), V3(Math.cos(a) * 1.2, 0, Math.sin(a) * 1.2), 0.24, 0.08); }
  const clumps: { c: THREE.Vector3; rx: number; ry: number }[] = [];
  if (kind === "pine") for (let i = 0; i < 6; i++) clumps.push({ c: V3(0, 3.6 + i * 1.25, 0), rx: 3.1 - i * 0.44, ry: 0.85 });
  else {
    clumps.push({ c: V3(0, 8.1, 0), rx: 2.5, ry: 2.1 });
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + r() * 0.5, c = V3(Math.cos(a) * (2 + r() * 0.6), 6.1 + (i % 2) * 1.3 + r() * 0.5, Math.sin(a) * (2 + r() * 0.6));
      clumps.push({ c, rx: 1.65 + r() * 0.35, ry: 1.35 + r() * 0.25 });
      limb(g, wood, V3(0, 3.6 + r() * 1.6, 0), c.clone().multiplyScalar(0.92), 0.24, 0.07);
    }
  }
  const core = std({ color: tones[0], roughness: 1, flatShading: true, emissive: tones[0], emissiveIntensity: 0.12 }), ico = new THREE.IcosahedronGeometry(1, 1);
  for (const k of clumps) add(g, ico, core, k.c.x, k.c.y, k.c.z, true).scale.set(k.rx * 0.7, k.ry * 0.7, k.rx * 0.7);
  const each = Math.ceil(leaves / clumps.length), mesh = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), std({ color: "#ffffff", roughness: 0.85, flatShading: true, emissive: kind === "blossom" ? "#3a1020" : "#0c2408" }), each * clumps.length);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), col = new THREE.Color();
  let n = 0;
  for (const k of clumps) for (let i = 0; i < each; i++, n++) {
    const a = r() * Math.PI * 2, u = r() * 2 - 1, q = Math.sqrt(1 - u * u), d = 0.8 + r() * 0.28;
    E.set(r() * 3, r() * 3, r() * 3); Q.setFromEuler(E);
    mesh.setMatrixAt(n, M.compose(V3(k.c.x + Math.cos(a) * q * k.rx * d, k.c.y + u * k.ry * d, k.c.z + Math.sin(a) * q * k.rx * d), Q, V3(0.34, 0.12, 0.23).multiplyScalar(0.8 + r() * 0.6)));
    const t = Math.min(2.999, Math.max(0, (u + 1) * 1.35 + (r() - 0.5) * 1.1));
    mesh.setColorAt(n, col.copy(tones[Math.floor(t)]).lerp(tones[Math.floor(t) + 1], t % 1));
  }
  mesh.castShadow = mesh.receiveShadow = true; g.add(mesh);
};
/** tufts of grass blades */
const tufts = (p: THREE.Object3D, n: number, x0: number, x1: number, z0: number, z1: number, seed: number) => {
  const r = rng(seed), mesh = new THREE.InstancedMesh(new THREE.ConeGeometry(0.05, 0.42, 4), std({ color: "#ffffff", roughness: 0.9, emissive: "#0c1c06" }), n * 5);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), col = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0);
    for (let k = 0; k < 5; k++) {
      E.set((r() - 0.5) * 0.9, r() * 3, (r() - 0.5) * 0.9); Q.setFromEuler(E);
      mesh.setMatrixAt(i * 5 + k, M.compose(new THREE.Vector3(x + (r() - 0.5) * 0.25, 0.14, z + (r() - 0.5) * 0.25), Q, new THREE.Vector3(1, 0.6 + r() * 0.8, 1)));
      mesh.setColorAt(i * 5 + k, col.set(["#5aa83c", "#76c04a", "#4a9234", "#8fd05a"][Math.floor(r() * 4)]));
    }
  }
  mesh.receiveShadow = true; p.add(mesh);
};
const flowers = (p: THREE.Object3D, n: number, x0: number, x1: number, z0: number, z1: number, seed: number) => {
  const r = rng(seed), stem = flat("#3a8a30"), heads = ["#ffd23c", "#ff7aa8", "#ffffff", "#ff6a3a", "#b88aff"].map((c) => flat(c, 0.6, 0.22)), petal = new THREE.SphereGeometry(0.11, 8, 6), eye = flat("#ffcf2a", 0.5, 0.3);
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0), h = 0.24 + r() * 0.2, m = heads[i % 5];
    for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2 + i; add(p, petal, m, x + Math.cos(a) * 0.12, h, z + Math.sin(a) * 0.12).scale.y = 0.45; }
    add(p, petal, eye, x, h + 0.04, z).scale.setScalar(0.7); cyl(p, stem, 0.03, 0.03, h, x, h / 2, z, false, 5);
  }
};

const hedge = (p: THREE.Object3D, x0: number, x1: number, z: number, s: number, seed: number) => {
  const r = rng(seed), a = std({ color: "#3f9a42", flatShading: true, roughness: 0.9 }), b = std({ color: "#52b04a", flatShading: true, roughness: 0.9 }), geo = new THREE.IcosahedronGeometry(1, 1);
  for (let x = x0, i = 0; x <= x1; x += s * 1.15, i++) add(p, geo, i % 3 ? a : b, x, s * 0.7, z + (r() - 0.5) * 0.3, true).scale.setScalar(s * (0.9 + r() * 0.3));
};
const hills = (p: THREE.Object3D, z: number) => {
  for (const [x, rad, c] of [[-60, 34, "#5aa84a"], [-18, 26, "#6cb856"], [30, 36, "#529e46"], [72, 30, "#66b252"]] as const) add(p, new THREE.SphereGeometry(rad, 28, 16), flat(c, 1, 0.08), x, -rad * 0.55, z - (rad % 7));
};

// ------------------------------------------------------------------------------------------------ the park lake
/** the water itself is added by the set registration (effect `water`); the shore runs along z = -7 */
export const LAKE_WATER = { pos: [0, 0.02, -23], size: [120, 32], deep: "#2f77a8", light: "#58a6cf", line: "#d8f2ff", lineAmount: 0.25, foamAmount: 0.04, scale: 0.5, flow: 0.18 };
export const buildLake = (scene: THREE.Object3D) => {
  const r = rng(31);
  floor(scene, std({ map: grass(3, 10, 3), roughness: 0.95 }), 140, 37, 0, 0, 11.5);
  floor(scene, std({ map: grass(4, 10, 5), roughness: 0.95 }), 140, 60, 0, 0, -69);
  for (const z of [-7, -39]) floor(scene, std({ map: speckle("#e2cf9a", ["rgba(150,120,70,0.35)", "rgba(255,244,200,0.5)"], 9000, 12, 20, 1), roughness: 1 }), 140, 1.6, 0, 0.03, z);
  const stone = [0, 1, 2].map((i) => std({ color: ["#9a9a94", "#b4aea2", "#80827e"][i], flatShading: true, roughness: 0.95 })), rock = new THREE.DodecahedronGeometry(1, 0);
  for (let i = 0; i < 60; i++) { const o = add(scene, rock, stone[i % 3], -38 + r() * 76, 0.08, -7.5 + (r() - 0.5) * 1.1, true); o.scale.set(0.25 + r() * 0.5, 0.18 + r() * 0.25, 0.25 + r() * 0.4); o.rotation.set(r(), r() * 3, r()); }
  const reed = flat("#4f8a34", 0.9, 0.08), head = flat("#7a4a22", 0.8);
  for (let c = 0; c < 14; c++) { const cx = -30 + r() * 60, cz = -8.6 - r() * 1.2; if (Math.abs(cx - 9) < 4) continue; for (let i = 0; i < 9; i++) { const x = cx + (r() - 0.5) * 1.8, h = 1.2 + r() * 1.5, o = cyl(scene, reed, 0.04, 0.07, h, x, h / 2, cz + (r() - 0.5) * 0.8, false, 5); o.rotation.z = (r() - 0.5) * 0.25; if (i % 3 === 0) cyl(scene, head, 0.11, 0.11, 0.55, x, h, o.position.z, false, 8); } }
  const pad = flat("#4f9a3c", 0.7, 0.1);
  for (let i = 0; i < 40; i++) { const x = -34 + r() * 68, z = -10 - r() * 26, rad = 0.35 + r() * 0.5; add(scene, new THREE.CircleGeometry(rad, 16, 0.4, Math.PI * 1.85), pad, x, 0.07, z).rotation.x = -Math.PI / 2; if (i % 5 === 0) add(scene, new THREE.SphereGeometry(0.2, 10, 8), flat("#ff9ac0", 0.5, 0.25), x, 0.2, z); }
  // the dock
  const wood = flat("#b98552", 0.8, 0.08), dark = flat("#7a5232", 0.9);
  for (let i = 0; i < 16; i++) soft(scene, i % 3 ? wood : flat("#a87646", 0.8, 0.08), 3.6, 0.2, 0.62, 9, 0.55, -5.6 - i * 0.66, 0.04);
  for (const x of [7.3, 10.7]) for (let z = -6; z > -16; z -= 3) cyl(scene, dark, 0.22, 0.22, 1.9, x, 0.6, z, true, 10);
  // a bench, a sign, a path, trees and hills
  for (const dz of [-0.35, 0.35]) soft(scene, wood, 4.4, 0.18, 0.55, -11, 1.5, -3 + dz, 0.05);
  for (const dy of [2.3, 2.95]) soft(scene, wood, 4.4, 0.42, 0.15, -11, dy, -3.75, 0.05);
  for (const dx of [-1.9, 1.9]) box(scene, dark, 0.18, 1.5, 1.1, -11 + dx, 0.75, -3, true);
  cyl(scene, dark, 0.12, 0.12, 3.2, -6, 1.6, -5.6); sign(scene, [["SUNNY LAKE", 0.55, "#2a5a3a"], ["no fishing for shoes", 0.26, "#8a4a2a"]], 3.4, 1.3, "#f6ead0", -6, 3.4, -5.5);
  floor(scene, std({ map: speckle("#d8c39a", ["rgba(120,95,60,0.3)", "rgba(255,240,200,0.45)"], 9000, 8, 14, 1), roughness: 1 }), 140, 5, 0, 0.015, 3);
  flowers(scene, 130, -26, 26, -5.4, -0.4, 6); flowers(scene, 60, -22, 22, 6, 13, 7);
  tree(scene, -18, -4, 1.15, 1); tree(scene, 19, -3, 1.25, 2, "blossom"); tree(scene, -28, 6, 1.3, 3); tree(scene, 29, 5, 1.2, 4);
  for (let i = 0; i < 17; i++) tree(scene, -64 + i * 8 + (r() - 0.5) * 3, -46 - r() * 8, 1 + r() * 0.7, 20 + i, i % 4 === 1 ? "pine" : i % 7 === 3 ? "blossom" : "oak", 420);
  tufts(scene, 500, -30, 30, -5.6, 0.2, 13); tufts(scene, 450, -26, 26, 5.6, 16, 14);
  hills(scene, -88);
};

// ------------------------------------------------------------------------------------------------ a house front
const shingles = (base: string) => paint(512, 512, (g) => {
  const r = rng(61); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let row = 0; row < 12; row++) for (let i = -1; i < 12; i++) {
    const x = i * 48 + (row % 2) * 24, y = row * 44;
    g.fillStyle = r() < 0.5 ? `rgba(255,255,255,${r() * 0.16})` : `rgba(0,0,0,${r() * 0.18})`; g.beginPath(); g.roundRect(x + 2, y, 44, 46, [0, 0, 18, 18]); g.fill();
    g.strokeStyle = "rgba(0,0,0,0.28)"; g.lineWidth = 3; g.stroke();
  }
});
const house = (p: THREE.Object3D, x: number, z: number, wall: string, roof: string, seed: number) => {
  const siding = paint(512, 512, (g) => { g.fillStyle = wall; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 512; y += 36) { g.fillStyle = "rgba(0,0,0,0.13)"; g.fillRect(0, y, 512, 4); g.fillStyle = "rgba(255,255,255,0.2)"; g.fillRect(0, y + 4, 512, 4); } }, 2, 1.4);
  const skin = std({ map: siding, roughness: 0.8 }), trim = flat("#fffaf0", 0.6, 0.1), stone = std({ map: bricks("#b8ada0", ["#c4b8a8", "#a89c90", "#bcb2a6"], 9, 6, 1), roughness: 0.95 });
  box(p, skin, 13, 9, 6, x, 4.5, z - 3, true);
  box(p, stone, 13.3, 1, 6.3, x, 0.5, z - 3, true);
  for (const s of [-1, 1]) box(p, trim, 0.35, 8, 0.2, x + s * 6.45, 5, z + 0.05);
  const gable = new THREE.Shape([new THREE.Vector2(-6.5, 0), new THREE.Vector2(6.5, 0), new THREE.Vector2(0, 4.3)]);
  add(p, new THREE.ExtrudeGeometry(gable, { depth: 6, bevelEnabled: false }), flat(wall, 0.8, 0.08), x, 9, z - 6, true);
  const tile = shingles(roof); tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(1.4, 1.2);
  const slab = std({ map: tile, roughness: 0.85 }), a = Math.atan2(4.6, 7.2), len = Math.hypot(7.2, 4.6) + 0.5;
  for (const s of [-1, 1]) {
    soft(p, slab, len, 0.35, 7.6, x + s * 3.55, 11.55, z - 3, 0.08).rotation.z = -s * a;
    box(p, trim, len, 0.45, 0.18, x + s * 3.55, 11.4, z + 0.85).rotation.z = -s * a;
  }
  box(p, trim, 13.6, 0.3, 0.5, x, 9.05, z + 0.1);
  box(p, stone, 1.3, 4, 1.3, x + (seed % 2 ? 3.6 : -3.6), 12.4, z - 3.5, true); box(p, flat("#5a4a44", 0.9), 1.6, 0.35, 1.6, x + (seed % 2 ? 3.6 : -3.6), 14.5, z - 3.5);
  const accent = ["#3f7a9a", "#8a4a5a", "#4a7a4a", "#a86a2a"][Math.abs(seed) % 4];
  for (const s of [-1, 1]) { windowPane(p, 2.5, 2.8, x + s * 3.9, 4.6, z + 0.05); shutters(p, 2.5, 2.8, x + s * 3.9, 4.6, z, accent); flowerBox(p, 2.5, x + s * 3.9, 2.8, z, seed * 3 + s); }
  add(p, new THREE.CircleGeometry(0.95, 28), std({ color: "#a8d8f8", emissive: "#8ac0e8", emissiveIntensity: 0.45, roughness: 0.2 }), x, 10.8, z + 0.02);
  add(p, new THREE.TorusGeometry(0.98, 0.14, 8, 32), trim, x, 10.8, z + 0.08); box(p, trim, 0.1, 1.9, 0.1, x, 10.8, z + 0.08); box(p, trim, 1.9, 0.1, 0.1, x, 10.8, z + 0.08);
  box(p, trim, 3.2, 5.9, 0.18, x, 2.95, z + 0.05); soft(p, flat(["#8a4a2a", "#2a5a6a", "#7a2a3a"][Math.abs(seed) % 3], 0.6, 0.1), 2.7, 5.6, 0.3, x, 2.8, z + 0.12, 0.06);
  for (const y of [1.7, 3.9]) soft(p, flat("#c8a070", 0.6, 0.12), 1.8, 1.6, 0.06, x, y, z + 0.29, 0.02);
  add(p, new THREE.SphereGeometry(0.18, 12, 8), flat("#e8c452", 0.3, 0.2, 0.7), x + 0.9, 2.8, z + 0.42);
  soft(p, slab, 4.4, 0.25, 1.9, x, 6.55, z + 0.85, 0.08).rotation.x = 0.28;
  box(p, stone, 4, 0.3, 1.4, x, 0.15, z + 0.8, true);
  hedge(p, x - 6, x - 2.4, z + 0.9, 0.7, seed); hedge(p, x + 2.4, x + 6, z + 0.9, 0.7, seed + 1);
};

const lampPost = (p: THREE.Object3D, x: number, z: number) => {
  const iron = flat("#30343c", 0.4, 0.04, 0.6);
  cyl(p, iron, 0.14, 0.24, 9, x, 4.5, z); soft(p, flat("#fff3cf", 0.3, 0.5), 0.8, 0.95, 0.8, x, 9.4, z, 0.14); add(p, new THREE.ConeGeometry(0.75, 0.5, 4), iron, x, 10.1, z).rotation.y = Math.PI / 4;
};
const streetGround = (scene: THREE.Object3D) => {
  floor(scene, std({ map: speckle("#cfc8bb", ["rgba(90,82,70,0.3)", "rgba(255,250,240,0.45)"], 12000, 41, 16, 1), roughness: 0.96 }), 160, 10, 0, 0, -1);
  for (let x = -78; x < 80; x += 5) box(scene, flat("#aaa294", 0.9), 0.08, 0.02, 10, x, 0.012, -1);
  box(scene, flat("#e8e4da", 0.8), 160, 0.35, 0.5, 0, 0.1, 4.2);
  floor(scene, std({ map: speckle("#5a5e66", ["rgba(20,22,26,0.4)", "rgba(180,185,195,0.3)"], 12000, 42, 16, 1), roughness: 0.9 }), 160, 12, 0, -0.02, 10.4);
  for (let x = -76; x < 80; x += 7) floor(scene, flat("#f2d24a", 0.7, 0.15), 3.4, 0.28, x, 0.005, 10.4);
  floor(scene, std({ map: grass(43, 14, 2), roughness: 1 }), 160, 22, 0, -0.03, 27.4);
  floor(scene, std({ map: grass(44, 14, 4), roughness: 1 }), 160, 40, 0, -0.03, -26);
};

// ------------------------------------------------------------------------------------------------ the bakery
/** the chef hat of the story lands on the ledge at [HAT_LEDGE] */
export const HAT_LEDGE = [6.4, 10, -5.4] as const;
export const buildBakery = (scene: THREE.Object3D) => {
  streetGround(scene);
  const brick = std({ map: bricks("#e88a9a", ["#ee94a2", "#e07e90", "#f4a0ac"], 51, 4, 2.4), roughness: 0.9 }), cream = flat("#fff2d8", 0.7, 0.1), mint = flat("#4fb8a8", 0.6, 0.1);
  box(scene, brick, 18, 9.4, 4, 0, 4.7, -8.2, true);
  box(scene, cream, 19, 0.6, 5, 0, 9.6, -7.9, true); box(scene, cream, 18.6, 0.4, 0.5, 0, 0.2, -6.1);
  box(scene, brick, 8, 2.4, 3, 0, 11.1, -9, true); box(scene, cream, 8.6, 0.45, 3.4, 0, 12.4, -9, true);
  sign(scene, [["SUGAR BAKERY", 0.85, "#c83a5a"]], 7.4, 1.5, "#fff2d8", 0, 11.1, -7.4, "#4fb8a8");
  // display window with shelves of cakes
  windowPane(scene, 7.4, 4.4, -4, 3.6, -6.15, "#4fb8a8");
  for (const y of [2.1, 3.9]) { box(scene, cream, 7, 0.16, 0.8, -4, y, -5.95); for (let i = 0; i < 5; i++) { const x = -6.8 + i * 1.4, c = ["#f6a6c0", "#8a5030", "#fff0c8", "#c8e0a0", "#f2b84a"][(i + (y > 3 ? 2 : 0)) % 5]; cyl(scene, flat(c, 0.6, 0.15), 0.5, 0.5, 0.5, x, y + 0.34, -5.85); cyl(scene, flat("#fffdf6", 0.5, 0.2), 0.52, 0.52, 0.12, x, y + 0.64, -5.85); add(scene, new THREE.SphereGeometry(0.13, 10, 8), flat("#d8302a", 0.4, 0.2), x, y + 0.82, -5.85); } }
  soft(scene, mint, 3.4, 6.4, 0.35, 5, 3.2, -6.1, 0.08); windowPane(scene, 2.2, 2.6, 5, 4.3, -5.9, "#fff2d8"); add(scene, new THREE.SphereGeometry(0.2, 12, 8), flat("#e8c452", 0.3, 0.2, 0.7), 6.1, 2.9, -5.85);
  for (let i = 0; i < 18; i++) { const m = i % 2 ? cream : flat("#e8506a", 0.7, 0.12), x = -8.5 + i; box(scene, m, 1, 0.14, 2.1, x, 7.35, -5.3, true).rotation.x = 0.35; add(scene, new THREE.CylinderGeometry(0.5, 0.5, 0.1, 20, 1, false, -Math.PI / 2, Math.PI), m, x, 6.98, -4.32).rotation.x = Math.PI / 2; }
  house(scene, -17.5, -5.5, "#f2d27a", "#a9553f", 1); house(scene, 17.5, -5.5, "#9ac8e8", "#5a6a8a", 2);
  house(scene, -34, -5.5, "#bfe0a8", "#8c4636", 3); house(scene, 34, -5.5, "#e8b8e0", "#7a5a48", 4);
  lampPost(scene, -10.5, 3); lampPost(scene, 11.5, 3);
  // a chalkboard and two café tables
  sign(scene, [["TODAY", 0.34, "#ffd23c"], ["5-STORY CAKE", 0.3, "#ffffff"]], 2.2, 1.9, "#2a3a32", 8.2, 1.6, -3.6, "#b98552");
  for (const x of [-10, -7]) { cyl(scene, flat("#f4f1e8", 0.5), 1.1, 1.1, 0.12, x, 2.1, -3.6); cyl(scene, flat("#30343c", 0.4, 0.04, 0.6), 0.1, 0.1, 2.1, x, 1.05, -3.6); cyl(scene, flat("#e8506a", 0.5, 0.15), 0.25, 0.2, 0.4, x, 2.35, -3.6); }
  for (let i = 0; i < 8; i++) tree(scene, -56 + i * 16, -22, 1.2, 60 + i, i % 3 === 1 ? "pine" : "oak", 520);
  tufts(scene, 600, -40, 40, 16.6, 30, 15);
};

// ------------------------------------------------------------------------------------------------ Nana's street
export const buildNanaStreet = (scene: THREE.Object3D) => {
  streetGround(scene);
  house(scene, -3, -7, "#f6d48a", "#a9553f", 0);
  // the porch: deck, posts, little roof, rocking chair, flower pots
  const wood = flat("#c89058", 0.8, 0.08), white = flat("#f8f4ea", 0.6, 0.1);
  box(scene, wood, 13, 0.35, 2.6, -3, 0.18, -5.7, true);
  box(scene, white, 13.6, 0.35, 3.2, -3, 6.8, -5.6, true);
  for (const x of [-9, -5.2, -0.8, 3]) cyl(scene, white, 0.2, 0.2, 6.5, x, 3.5, -4.6);
  for (let x = -8.6; x < -5.4; x += 0.55) box(scene, white, 0.12, 1.3, 0.12, x, 1, -4.6);
  box(scene, white, 3.8, 0.14, 0.2, -7.1, 1.7, -4.6);
  const chair = new THREE.Group(); chair.position.set(1.4, 0.35, -5.6); scene.add(chair);
  soft(chair, wood, 1.7, 0.2, 1.4, 0, 1.1, 0, 0.05); soft(chair, wood, 1.7, 2, 0.2, 0, 2.2, -0.65, 0.05); for (const s of [-1, 1]) { box(chair, wood, 0.15, 1.1, 0.15, s * 0.75, 0.55, 0.5, true); box(chair, wood, 0.15, 1.1, 0.15, s * 0.75, 0.55, -0.55, true); add(chair, new THREE.TorusGeometry(1.4, 0.07, 6, 24, 1.3), wood, s * 0.75, 1.4, 0).rotation.set(0, Math.PI / 2, -Math.PI / 2 - 0.65); }
  for (const [x, c] of [[-8.4, "#ff7aa8"], [4.2, "#ffd23c"], [-0.2, "#ffffff"]] as const) { cyl(scene, flat("#b5603c", 0.8), 0.55, 0.4, 0.9, x, 0.45, -3.9); for (let i = 0; i < 14; i++) { add(scene, new THREE.IcosahedronGeometry(0.24, 0), flat("#3f9a48", 0.8), x + Math.cos(i * 2.4) * 0.4, 1.05 + (i % 3) * 0.14, -3.9 + Math.sin(i * 2.4) * 0.4, true); if (i % 2) add(scene, new THREE.SphereGeometry(0.11, 8, 6), flat(c, 0.6, 0.25), x + Math.cos(i * 1.7) * 0.45, 1.42, -3.9 + Math.sin(i * 1.7) * 0.45); } }
  sign(scene, [["NANA", 0.42, "#7a2a3a"]], 1.7, 0.75, "#fff2d8", 0.7, 4.6, -6.7);
  // neighbours along the street (the scooter rides past them)
  const walls = ["#9ac8e8", "#bfe0a8", "#e8b8e0", "#f2a88a", "#c8c0f0"], roofs = ["#5a6a8a", "#8c4636", "#7a5a48"];
  [-58, -42, -25, 17, 34, 50, 66].forEach((x, i) => house(scene, x, -7, walls[i % 5], roofs[i % 3], i + 5));
  for (let x = -66; x < 74; x += 1) if (Math.abs(x + 3) > 9 && x % 17 !== 0) { box(scene, white, 0.35, 1.5, 0.14, x, 0.75, -4.4, true); }
  for (const x of [-34, -12.5, 9, 26, 44]) lampPost(scene, x, 3.2);
  for (let i = 0; i < 12; i++) tree(scene, -70 + i * 13, -20, 1.2, 80 + i, i % 3 === 2 ? "blossom" : i % 5 === 1 ? "pine" : "oak", 520);
  for (const x of [-50, -17, 12, 42]) tree(scene, x, 19, 1, x + 100, "oak", 700);
  tufts(scene, 600, -50, 50, 16.6, 30, 16);
  hills(scene, -90);
};

// ------------------------------------------------------------------------------------------------ the mansion, outside
export type MansionParams = { pool: boolean };
export const MANSION_DEFAULTS: MansionParams = { pool: true };
/** the pool water is added by the set registration */
export const POOL_WATER = { pos: [17, 0.42, -8], size: [11.4, 8.4], deep: "#1f9ad0", light: "#62d0ee", line: "#ffffff", lineAmount: 0.3, foamAmount: 0.02, scale: 0.9, flow: 0.12 };
const column = (p: THREE.Object3D, m: THREE.Material, x: number, y: number, z: number, h: number, r: number) => {
  cyl(p, m, r * 0.85, r, h, x, y + h / 2, z, true, 20); box(p, m, r * 2.8, r * 0.7, r * 2.8, x, y + r * 0.35, z, true); box(p, m, r * 2.8, r * 0.8, r * 2.8, x, y + h, z, true);
};
export const buildMansion = (scene: THREE.Object3D, p: MansionParams) => {
  const r = rng(71);
  floor(scene, std({ map: grass(72, 14, 10), roughness: 0.95 }), 170, 130, 0, 0, 0);
  floor(scene, std({ map: speckle("#e8dcc0", ["rgba(120,100,70,0.35)", "rgba(255,250,230,0.55)"], 20000, 73, 3, 9), roughness: 0.95 }), 12, 44, 0, 0.02, -2);
  const stone = std({ map: bricks("#f2e6c8", ["#f6ebd0", "#ecdfbe", "#f8eed6"], 74, 8, 3), roughness: 0.85 }), trim = flat("#fffaf0", 0.6, 0.12), gold = flat("#f2c23c", 0.3, 0.22, 0.55), blue = flat("#3a5aa0", 0.7, 0.08);
  box(scene, stone, 46, 17, 6, 0, 8.5, -28, true);
  for (const s of [-1, 1]) { box(scene, stone, 14, 13, 8, s * 28, 6.5, -27, true); box(scene, trim, 15, 0.8, 9, s * 28, 13.3, -27, true); add(scene, new THREE.ConeGeometry(9.6, 5, 4), blue, s * 28, 16.1, -27, true).rotation.y = Math.PI / 4; }
  box(scene, trim, 47, 1, 7, 0, 17.4, -28, true);
  for (let x = -22; x <= 22; x += 2) cyl(scene, trim, 0.28, 0.35, 1.5, x, 18.6, -25, false, 10);
  box(scene, trim, 45, 0.35, 0.6, 0, 19.5, -25);
  add(scene, new THREE.SphereGeometry(7, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), gold, 0, 17.6, -29, true); cyl(scene, gold, 0.18, 0.18, 3, 0, 25.6, -29); add(scene, new THREE.SphereGeometry(0.6, 16, 12), gold, 0, 27.4, -29);
  for (const x of [-18, -12.5, 12.5, 18, -28, 28]) for (const y of Math.abs(x) > 20 ? [3.8, 9.4] : [4, 11.6]) {
    const wz = Math.abs(x) > 20 ? -22.9 : -24.9, low = y < 6;
    windowPane(scene, 3.2, 4.4, x, y, wz, "#fffaf0");
    if (low) { arch(scene, 3.2, x, y + 2.3, wz, trim); flowerBox(scene, 3, x, y - 2.75, wz, x + 40); }
    else { box(scene, trim, 4.1, 0.35, 0.55, x, y + 2.45, wz + 0.2); add(scene, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-1.9, 0), new THREE.Vector2(1.9, 0), new THREE.Vector2(0, 0.95)]), { depth: 0.35, bevelEnabled: false }), trim, x, y + 2.6, wz, true); }
  }
  // stone base, corner blocks and the band between the floors
  const dark = std({ map: bricks("#c8b894", ["#d0c09c", "#bcac88", "#c4b490"], 75, 10, 1), roughness: 0.95 });
  box(scene, dark, 46.6, 1.5, 6.4, 0, 0.75, -28, true); for (const s of [-1, 1]) box(scene, dark, 14.6, 1.5, 8.4, s * 28, 0.75, -27, true);
  for (const x of [-22.6, -35, -21.4, 21.4, 22.6, 35]) for (let i = 0; i < 9; i++) box(scene, trim, i % 2 ? 1.1 : 1.6, 0.9, 0.3, x, 2.2 + i * 1.2 * (Math.abs(x) > 24 ? 0.75 : 1.25), Math.abs(x) >= 21.4 && Math.abs(x) < 23 ? -24.9 : -22.9, true);
  box(scene, trim, 46.4, 0.45, 0.5, 0, 7.9, -24.9);
  // slate roof with little dormer windows and two chimneys
  const slate = shingles("#44639c"); slate.wrapS = slate.wrapT = THREE.RepeatWrapping; slate.repeat.set(0.09, 0.22);
  add(scene, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-22, 0), new THREE.Vector2(22, 0), new THREE.Vector2(19, 4.6), new THREE.Vector2(-19, 4.6)]), { depth: 4, bevelEnabled: false }), std({ map: slate, roughness: 0.75 }), 0, 17.8, -31.5, true);
  box(scene, trim, 38.6, 0.4, 4.3, 0, 22.5, -29.5, true);
  for (const x of [-16, -11, 11, 16]) { box(scene, stone, 2.4, 2.4, 1.4, x, 20.2, -27.4, true); windowPane(scene, 1.3, 1.4, x, 20.2, -26.65, "#fffaf0"); add(scene, new THREE.ConeGeometry(2, 1.5, 4), blue, x, 22.1, -27.4, true).rotation.y = Math.PI / 4; }
  for (const x of [-19.5, 19.5]) { box(scene, dark, 1.8, 5, 1.8, x, 23, -30, true); box(scene, trim, 2.2, 0.4, 2.2, x, 25.6, -30, true); }
  for (const x of [-4.4, 4.4]) windowPane(scene, 2.6, 3.4, x, 14, -24.9);
  // portico with columns, pediment and the golden door
  for (const x of [-7.6, -4.6, 4.6, 7.6]) column(scene, trim, x, 0.9, -22.2, 10.6, 0.65);
  box(scene, trim, 18, 1.2, 5, 0, 12.6, -23.4, true);
  add(scene, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-9, 0), new THREE.Vector2(9, 0), new THREE.Vector2(0, 3.6)]), { depth: 1, bevelEnabled: false }), trim, 0, 13.2, -22.2, true);
  add(scene, new THREE.TorusGeometry(0.9, 0.22, 10, 32), gold, 0, 14.5, -21.1);
  for (const s of [-1, 1]) { soft(scene, gold, 2.7, 8.6, 0.3, s * 1.45, 5.2, -24.8, 0.08); for (const y of [3, 7.2]) soft(scene, flat("#d8a428", 0.35, 0.15, 0.55), 1.8, 2.8, 0.34, s * 1.45, y, -24.74, 0.1); add(scene, new THREE.SphereGeometry(0.22, 12, 8), trim, s * 0.45, 5, -24.5); }
  for (let i = 0; i < 3; i++) box(scene, trim, 18 + i * 1.6, 0.3, 1.4 + i * 1.5, 0, 0.75 - i * 0.3, -22.4 + i * 0.6);
  // lanterns by the door, stone urns on the steps and the golden statue of Barbara
  for (const s of [-1, 1]) {
    box(scene, gold, 0.25, 0.9, 0.5, s * 3.3, 7, -24.8); soft(scene, flat("#fff3cf", 0.3, 0.7), 0.7, 1, 0.7, s * 3.3, 7, -24.3, 0.12); add(scene, new THREE.ConeGeometry(0.65, 0.5, 4), gold, s * 3.3, 7.7, -24.3).rotation.y = Math.PI / 4;
    cyl(scene, trim, 0.75, 0.45, 1.1, s * 10, 1.4, -21.2); for (let i = 0; i < 22; i++) add(scene, new THREE.IcosahedronGeometry(0.32, 0), flat(i % 4 ? "#3f9a48" : "#ff6f91", 0.8, 0.12), s * 10 + Math.cos(i * 2.4) * 0.55, 2.1 + (i % 3) * 0.24, -21.2 + Math.sin(i * 2.4) * 0.55, true);
  }
  const statue = new THREE.Group(); statue.position.set(-8.2, 0, -7.5); scene.add(statue);
  box(statue, trim, 2.6, 0.5, 2.6, 0, 0.25, 0, true); box(statue, stone, 1.9, 2.2, 1.9, 0, 1.6, 0, true); box(statue, trim, 2.4, 0.35, 2.4, 0, 2.87, 0, true);
  const orb = new THREE.SphereGeometry(1, 24, 16);
  add(statue, orb, gold, 0, 3.8, -0.1, true).scale.set(0.8, 0.72, 0.95); add(statue, orb, gold, 0, 4.7, 0.55, true).scale.setScalar(0.45);
  add(statue, new THREE.ConeGeometry(0.2, 0.42, 14), gold, 0, 4.62, 1.1).rotation.x = Math.PI / 2; add(statue, new THREE.ConeGeometry(0.5, 1.1, 14), gold, 0, 4.5, -1, true).rotation.x = -0.7;
  for (const [y, z] of [[5.22, 0.66], [5.3, 0.46], [5.18, 0.26]]) add(statue, orb, gold, 0, y, z).scale.set(0.09, 0.17, 0.14);
  // topiary balls and lamp posts along the drive
  const ball2 = std({ color: "#3a9440", flatShading: true, roughness: 0.9, emissive: "#0c2408" });
  for (const s of [-1, 1]) for (const z of [-12, -1]) { cyl(scene, gold, 0.6, 0.45, 0.9, s * 7.4, 0.45, z); cyl(scene, flat("#7a5030", 1), 0.1, 0.1, 1.4, s * 7.4, 1.6, z); add(scene, new THREE.IcosahedronGeometry(0.85, 2), ball2, s * 7.4, 2.8, z, true); add(scene, new THREE.IcosahedronGeometry(0.5, 2), ball2, s * 7.4, 3.95, z, true); }
  // garden: fountain, cone trees in gold pots, hedges, flower beds
  const fx = -13.5, fz = -9;
  cyl(scene, trim, 4.2, 4.4, 0.9, fx, 0.45, fz); cyl(scene, flat("#4ab8e0", 0.15, 0.25), 3.8, 3.8, 0.1, fx, 0.92, fz, false, 40);
  cyl(scene, trim, 0.45, 0.7, 2.6, fx, 2.1, fz); cyl(scene, trim, 1.9, 0.8, 0.5, fx, 3.4, fz); cyl(scene, flat("#8ad8f4", 0.15, 0.3), 1.7, 1.7, 0.1, fx, 3.68, fz, false); cyl(scene, trim, 0.25, 0.35, 1.3, fx, 4.2, fz); add(scene, new THREE.SphereGeometry(0.45, 16, 12), gold, fx, 5.1, fz);
  const drop = std({ color: "#dff6ff", emissive: "#9fd8f0", emissiveIntensity: 0.6, transparent: true, opacity: 0.8 });
  for (let i = 0; i < 90; i++) { const a = r() * Math.PI * 2, t = r(); add(scene, new THREE.SphereGeometry(0.07, 6, 5), drop, fx + Math.cos(a) * (0.3 + t * 2.4), 3.8 + Math.sin(t * Math.PI) * 1.2 - t * 2.4, fz + Math.sin(a) * (0.3 + t * 2.4)); }
  const green = std({ color: "#2f8a3c", flatShading: true, roughness: 0.9 });
  for (const s of [-1, 1]) for (const z of [-17, 6]) { const x = s * 7.6; cyl(scene, gold, 0.7, 0.5, 1.2, x, 0.6, z); add(scene, new THREE.ConeGeometry(1, 3.4, 9), green, x, 2.9, z, true); }
  hedge(scene, -40, -9, -20, 0.9, 1); hedge(scene, 9, 40, -20, 0.9, 2);
  flowers(scene, 130, -24, -8.5, -3, 1.5, 9); flowers(scene, 120, 8.5, 24, -1, 2.5, 10);
  tufts(scene, 420, -30, -6.5, -4, 20, 11); tufts(scene, 420, 6.5, 30, -2, 20, 12);
  if (p.pool) {
    const [x, , z] = POOL_WATER.pos;
    for (const [w, d, dx, dz] of [[13.2, 1, 0, -4.7], [13.2, 1, 0, 4.7], [1, 8.4, -6.2, 0], [1, 8.4, 6.2, 0]] as const) soft(scene, trim, w, 0.7, d, x + dx, 0.35, z + dz, 0.15);
    for (const dx of [-0.8, 0.8]) add(scene, new THREE.TorusGeometry(0.9, 0.09, 8, 20, Math.PI), flat("#d6dae2", 0.25, 0.1, 0.7), x - 5 + dx, 0.7, z + 3.6).rotation.y = Math.PI / 2;
    add(scene, new THREE.TorusGeometry(1, 0.38, 14, 32), flat("#ff8ab0", 0.4, 0.2), x + 2, 0.7, z - 0.5).rotation.x = Math.PI / 2;
    cyl(scene, flat("#d6dae2", 0.3, 0.1, 0.6), 0.1, 0.1, 5, x + 8, 2.5, z - 2); add(scene, new THREE.ConeGeometry(3, 1.2, 10), flat("#e8506a", 0.7, 0.15), x + 8, 5.2, z - 2, true);
  }
  for (let i = 0; i < 17; i++) tree(scene, -76 + i * 9.4, -40 - r() * 5, 1.3 + r() * 0.5, 120 + i, i % 3 ? "pine" : "oak", 420);
  tree(scene, -30, -12, 1.3, 140, "blossom"); tree(scene, 34, -12, 1.3, 141, "blossom"); tree(scene, -36, 6, 1.2, 142); tree(scene, 38, 4, 1.2, 143);
  for (let i = 0; i < 16; i++) tree(scene, -64 + i * 8.6, 48 + r() * 9, 1.1 + r() * 0.5, 200 + i, i % 4 === 1 ? "blossom" : i % 3 === 2 ? "pine" : "oak", 380);
  hills(scene, -90);
};

// ------------------------------------------------------------------------------------------------ the mansion hall
export const buildMansionHall = (scene: THREE.Object3D) => {
  floor(scene, std({ map: checker("#f6f0e2", "#c9b48a", "#a8966e", 8, 6, 5), roughness: 0.22, metalness: 0.08 }), 56, 48, 0, 0, 0);
  const damask = paint(512, 512, (g) => {
    g.fillStyle = "#f4e8cc"; g.fillRect(0, 0, 512, 512); g.fillStyle = "rgba(196,158,96,0.3)";
    for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++) { const x = i * 128 + (j % 2) * 64, y = j * 128; for (const [dx, dy, rx, ry] of [[0, 0, 10, 30], [-18, 14, 16, 8], [18, 14, 16, 8], [0, -36, 6, 9], [0, 40, 14, 6]]) { g.beginPath(); g.ellipse(x + dx, y + dy, rx, ry, 0, 0, 7); g.fill(); } }
  }, 7, 3);
  const wall = std({ map: damask, roughness: 0.9, emissive: "#ffffff", emissiveMap: damask, emissiveIntensity: 0.06 }), panel = flat("#2f5a78", 0.7, 0.1), gold = flat("#f2c23c", 0.3, 0.2, 0.55), trim = flat("#fffaf0", 0.6, 0.12), red = flat("#b8243a", 0.8, 0.1);
  box(scene, wall, 56, 24, 0.6, 0, 12, -18.3);
  for (const s of [-1, 1]) { box(scene, wall, 0.6, 24, 44, s * 24, 12, 3); box(scene, panel, 0.2, 6, 44, s * 23.6, 3, 3); box(scene, gold, 0.3, 0.3, 44, s * 23.5, 6.1, 3); }
  box(scene, panel, 56, 6, 0.2, 0, 3, -17.9); box(scene, gold, 56, 0.3, 0.3, 0, 6.1, -17.85);
  for (const x of [-16.5, 16.5]) { windowPane(scene, 5, 9, x, 11.6, -17.95, "#f2c23c"); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) cyl(scene, red, 0.34, 0.44, 11, x + s * (3 + i * 0.42), 10.5, -17.6 + (i % 2) * 0.2, false, 10); box(scene, gold, 10, 0.5, 0.6, x, 16.4, -17.6); }
  // gilded wall frames, arched window tops, the balcony and its railing, paintings and wall lamps
  const frameBox = (w: number, h: number, x: number, y: number, z: number) => { for (const dy of [-h / 2, h / 2]) box(scene, gold, w + 0.14, 0.14, 0.12, x, y + dy, z); for (const dx of [-w / 2, w / 2]) box(scene, gold, 0.14, h, 0.12, x + dx, y, z); };
  for (const x of [-21.5, -11, -5.8, 5.8, 11, 21.5]) frameBox(Math.abs(x) === 5.8 ? 2.6 : 3.2, 3.4, x, 2.9, -17.75);
  for (const x of [-16.5, 16.5]) arch(scene, 5, x, 16.2, -17.95, gold);
  for (const s of [-1, 1]) {
    box(scene, trim, 7, 0.55, 1.5, s * 10.3, 15.3, -17.4, true); for (let x = 7.2; x <= 13.6; x += 0.8) { cyl(scene, gold, 0.1, 0.16, 1.5, s * x, 16.3, -16.8, true, 8); add(scene, new THREE.SphereGeometry(0.15, 10, 8), gold, s * x, 16.3, -16.8); }
    box(scene, gold, 7, 0.24, 0.4, s * 10.3, 17.15, -16.8, true);
    for (const x of [8, 12.6]) box(scene, gold, 0.4, 1, 0.9, s * x, 14.7, -17.6);
    const hill = paint(384, 256, (g) => { g.fillStyle = "#9ad0f4"; g.fillRect(0, 0, 384, 256); g.fillStyle = "#ffe27a"; g.beginPath(); g.arc(s < 0 ? 90 : 290, 70, 34, 0, 7); g.fill(); g.fillStyle = "#5cb04a"; g.beginPath(); g.arc(110, 300, 160, 0, 7); g.fill(); g.fillStyle = "#3f9440"; g.beginPath(); g.arc(300, 320, 170, 0, 7); g.fill(); });
    box(scene, gold, 4.4, 3.2, 0.2, s * 9.6, 10.4, -17.85, true); add(scene, new THREE.PlaneGeometry(3.8, 2.6), std({ map: hill, emissive: "#ffffff", emissiveMap: hill, emissiveIntensity: 0.25 }), s * 9.6, 10.4, -17.72);
    for (const x of [6.6, 12.6]) { box(scene, gold, 0.25, 0.9, 0.5, s * x, 9, -17.7); add(scene, new THREE.SphereGeometry(0.34, 12, 8), std({ color: "#fff8e0", emissive: "#ffd870", emissiveIntensity: 1.3 }), s * x, 9.8, -17.4); }
    for (const z of [-9, 1, 11]) { const wx = s * 23.6; box(scene, gold, 0.18, 8, 5, wx, 12, z); box(scene, flat("#a8d8f8", 0.2, 0.45), 0.2, 7.4, 4.4, wx - s * 0.04, 12, z); box(scene, gold, 0.24, 7.4, 0.18, wx - s * 0.05, 12, z); box(scene, gold, 0.24, 0.18, 4.4, wx - s * 0.05, 12.6, z); }
    cyl(scene, trim, 0.55, 0.75, 2.6, s * 7.6, 1.3, -7.8); add(scene, new THREE.SphereGeometry(0.85, 24, 16), flat("#2a6ab0", 0.2, 0.2, 0.2), s * 7.6, 3.5, -7.8, true).scale.y = 1.15; cyl(scene, gold, 0.3, 0.45, 0.5, s * 7.6, 4.55, -7.8);
    for (let i = 0; i < 9; i++) add(scene, new THREE.SphereGeometry(0.22, 8, 6), flat(["#ff6f91", "#ffd23c", "#ffffff"][i % 3], 0.5, 0.25), s * 7.6 + Math.cos(i * 2.4) * 0.45, 5 + (i % 3) * 0.25, -7.8 + Math.sin(i * 2.4) * 0.45);
  }
  box(scene, gold, 56, 0.5, 0.9, 0, 19.6, -17.6); box(scene, trim, 56, 0.9, 0.7, 0, 20.3, -17.7);
  // the grand staircase with a red runner and golden rails
  for (let i = 0; i < 12; i++) { const y = 0.4 + i * 0.62, z = -8.6 - i * 0.75; box(scene, trim, 11 - i * 0.14, 0.62, 0.8, 0, y - 0.31 + 0.02, z, true); box(scene, red, 4.6, 0.06, 0.82, 0, y + 0.03, z + 0.02); }
  for (const s of [-1, 1]) { for (let i = 0; i < 12; i += 1) { const y = 0.4 + i * 0.62, z = -8.6 - i * 0.75; cyl(scene, gold, 0.09, 0.09, 2.2, s * (5.4 - i * 0.07), y + 1.1, z, true, 8); } const rail = cyl(scene, gold, 0.18, 0.18, 10.9, s * 5.0, 6.1, -12.7, true, 10); rail.rotation.set(-0.882, 0, s * 0.072); add(scene, new THREE.SphereGeometry(0.45, 16, 12), gold, s * 5.45, 2.8, -8.5, true); }
  box(scene, trim, 13, 0.6, 1.4, 0, 7.6, -17.4, true);
  // columns, carpet, plants
  for (const x of [-9.5, 9.5]) for (const z of [-15.5]) column(scene, trim, x, 0, z, 15, 0.8);
  floor(scene, red, 4.6, 24, 0, 0.02, 3.6); for (const s of [-1, 1]) floor(scene, gold, 0.22, 24, s * 2.2, 0.03, 3.6);
  // the portrait of Barbara over the stairs
  const art = paint(512, 640, (g) => {
    g.fillStyle = "#3a2a4a"; g.fillRect(0, 0, 512, 640);
    const blot = (x: number, y: number, rx: number, ry: number, c: string) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
    blot(256, 520, 190, 170, "#f6f2e6"); blot(256, 330, 112, 190, "#f6f2e6"); blot(256, 220, 118, 116, "#fbf8ee");
    for (const [x, y] of [[206, 108], [256, 90], [306, 108]]) blot(x, y, 34, 40, "#d8302a");
    for (const x of [206, 306]) { blot(x, 205, 30, 32, "#ffffff"); blot(x, 210, 18, 20, "#141210"); blot(x - 7, 200, 6, 6, "#ffffff"); }
    g.fillStyle = "#f2a32a"; g.beginPath(); g.moveTo(214, 252); g.lineTo(298, 252); g.lineTo(256, 318); g.fill(); blot(256, 338, 24, 34, "#d8302a");
    g.strokeStyle = "#f2c23c"; g.lineWidth = 12; g.beginPath(); g.arc(256, 330, 150, 0.7, 2.45); g.stroke(); blot(256, 482, 26, 26, "#f2c23c");
    g.fillStyle = "#f2c23c"; g.font = `900 46px "Arial Black", Arial`; g.textAlign = "center"; g.fillText("BARBARA", 256, 615);
  });
  box(scene, gold, 6.2, 7.6, 0.3, 0, 12.6, -17.85, true);
  add(scene, new THREE.PlaneGeometry(5.4, 6.8), std({ map: art, roughness: 0.7, emissive: "#ffffff", emissiveMap: art, emissiveIntensity: 0.25 }), 0, 12.6, -17.66);
  // chandelier
  const glass = std({ color: "#fff8e0", emissive: "#ffe6a0", emissiveIntensity: 1.1 });
  cyl(scene, gold, 0.08, 0.08, 6, 0, 21.5, -6, false, 8); for (const [rad, y, n] of [[3, 17.6, 14], [1.8, 18.8, 9]] as const) { add(scene, new THREE.TorusGeometry(rad, 0.14, 8, 40), gold, 0, y, -6).rotation.x = Math.PI / 2; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, x = Math.cos(a) * rad, z = -6 + Math.sin(a) * rad; add(scene, new THREE.SphereGeometry(0.24, 10, 8), glass, x, y + 0.45, z); add(scene, new THREE.OctahedronGeometry(0.2), glass, x, y - 0.55, z).scale.y = 1.8; } }
  // the throne (left) and the huge bed (right)
  const th = new THREE.Group(); th.position.set(-13, 0, -7); th.rotation.y = 0.35; scene.add(th);
  box(th, trim, 5.4, 0.6, 4, 0, 0.3, 0, true); soft(th, red, 3.4, 0.7, 2.6, 0, 2.1, 0.2, 0.25); soft(th, gold, 3.8, 1.3, 3, 0, 1.2, 0.1, 0.12); soft(th, gold, 3.8, 6.4, 0.6, 0, 4.6, -1.3, 0.25); soft(th, red, 2.8, 4.4, 0.3, 0, 4.6, -0.95, 0.12);
  for (const s of [-1, 1]) { soft(th, gold, 0.6, 1.2, 2.8, s * 1.9, 3, 0.1, 0.2); add(th, new THREE.SphereGeometry(0.45, 16, 12), gold, s * 1.8, 8.1, -1.3, true); }
  add(th, new THREE.ConeGeometry(0.7, 1.1, 5), gold, 0, 8.4, -1.3, true);
  const bed = new THREE.Group(); bed.position.set(13.5, 0, -7); bed.rotation.y = -0.3; scene.add(bed);
  soft(bed, gold, 7.4, 1.1, 6, 0, 0.55, 0, 0.2); soft(bed, trim, 7, 0.9, 5.6, 0, 1.55, 0, 0.35); soft(bed, red, 7.2, 0.5, 4.2, 0, 2.1, 0.8, 0.22); soft(bed, gold, 7.4, 5.4, 0.5, 0, 2.7, -3, 0.2);
  for (const s of [-1, 1]) { soft(bed, trim, 2.6, 0.8, 1.6, s * 1.6, 2.3, -2, 0.38); cyl(bed, gold, 0.18, 0.18, 9, s * 3.6, 4.5, 2.8); cyl(bed, gold, 0.18, 0.18, 9, s * 3.6, 4.5, -2.8); }
  soft(bed, red, 7.8, 0.7, 6.2, 0, 9.2, 0, 0.2);
  for (const x of [-20, 20]) { cyl(scene, gold, 1, 0.7, 1.8, x, 0.9, -13); for (let i = 0; i < 24; i++) add(scene, new THREE.IcosahedronGeometry(0.5, 0), flat(i % 2 ? "#3f9a48" : "#55b455", 0.8), x + Math.cos(i * 2.4) * 0.8, 2.3 + (i % 5) * 0.4, -13 + Math.sin(i * 2.4) * 0.8, true); }
};

// ------------------------------------------------------------------------------------------------ the mansion kitchen
/** the fridge (effect `fridge`) stands at the origin of this room, z = -5 */
export const buildMansionKitchen = (scene: THREE.Object3D) => {
  floor(scene, std({ map: checker("#f6f3ec", "#3a4a5a", "#9aa0a8", 8, 5, 4), roughness: 0.2, metalness: 0.08 }), 48, 40, 0, 0, 2);
  const wall = flat("#e8efe8", 0.9, 0.08), cab = flat("#2f7a72", 0.55, 0.1), marble = flat("#f4f2ee", 0.2, 0.1, 0.1), gold = flat("#f2c23c", 0.3, 0.2, 0.55), trim = flat("#fffaf0", 0.6, 0.12);
  box(scene, wall, 48, 22, 0.6, 0, 11, -8);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 4; i++) { const x = s * (6 + i * 3.4); soft(scene, cab, 3.3, 3, 2.4, x, 1.5, -6.4, 0.08); soft(scene, gold, 1.1, 0.16, 0.2, x, 2.4, -5.15, 0.05); soft(scene, cab, 3.3, 3.6, 1.4, x, 9.6, -7, 0.08); soft(scene, gold, 0.16, 1.1, 0.2, x - s * 1.2, 9, -6.22, 0.05); }
    box(scene, marble, 14, 0.3, 2.8, s * 11.1, 3.15, -6.3, true);
  }
  const tile = paint(512, 256, (g) => { const q = rng(14); g.fillStyle = "#d8e4e0"; g.fillRect(0, 0, 512, 256); for (let j = 0; j < 4; j++) for (let i = -1; i < 9; i++) { g.fillStyle = q() < 0.2 ? "#8ac8c0" : q() < 0.5 ? "#f8fcfa" : "#eef6f2"; g.fillRect(i * 64 + (j % 2) * 32 + 3, j * 64 + 3, 58, 58); } }, 3, 1);
  for (const s of [-1, 1]) add(scene, new THREE.PlaneGeometry(14, 4.6), std({ map: tile, roughness: 0.2, emissive: "#ffffff", emissiveMap: tile, emissiveIntensity: 0.08 }), s * 11.1, 5.55, -7.66);
  windowPane(scene, 5, 3.6, -10, 5.8, -7.55); windowPane(scene, 5, 3.6, 10, 5.8, -7.55);
  for (const x of [-10, 10]) { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) cyl(scene, flat("#e8506a", 0.8, 0.12), 0.2, 0.28, 3.4, x + s * (2.7 + i * 0.26), 6.1, -7.2, false, 8); box(scene, gold, 7, 0.16, 0.2, x, 7.9, -7.15); flowerBox(scene, 2.4, x, 3.55, -7.5, x); }
  box(scene, gold, 8, 0.14, 0.14, 0, 12.4, -7.3);
  for (let i = 0; i < 6; i++) { const x = -3.4 + i * 1.36; cyl(scene, gold, 0.03, 0.03, 1, x, 11.9, -7.3, false, 6); cyl(scene, flat(i % 2 ? "#c87a4a" : "#c9ced8", 0.25, 0.12, 0.6), 0.55, 0.42, 0.6, x, 11.1, -7.3); }
  for (const x of [-18, 18]) { for (const y of [7.6, 10]) { box(scene, flat("#b98552", 0.8, 0.1), 5, 0.2, 1, x, y, -7.3, true); for (let i = 0; i < 4; i++) { const jx = x - 1.7 + i * 1.15; cyl(scene, flat(["#e8a13c", "#c8452c", "#7ab84a", "#f4e8c8"][(i + (y > 9 ? 1 : 0)) % 4], 0.3, 0.3), 0.4, 0.4, 0.9, jx, y + 0.55, -7.3); cyl(scene, trim, 0.43, 0.43, 0.16, jx, y + 1.08, -7.3); } } }
  soft(scene, cab, 7, 2.9, 3, -13.5, 1.45, 3, 0.1); soft(scene, marble, 7.6, 0.3, 3.5, -13.5, 3.05, 3, 0.08);
  for (const x of [-15.6, -13.5, -11.4]) { cyl(scene, gold, 0.09, 0.09, 2, x, 1, 5.6); cyl(scene, flat("#e8506a", 0.6, 0.15), 0.65, 0.65, 0.35, x, 2.15, 5.6); cyl(scene, gold, 0.55, 0.65, 0.14, x, 0.07, 5.6); }
  // things on the counters: an empty fruit bowl, a golden kettle, plates, a cookbook
  cyl(scene, gold, 1.1, 0.6, 0.7, -7, 3.65, -6); add(scene, new THREE.SphereGeometry(0.75, 24, 16), gold, 7, 4, -6.2, true); cyl(scene, gold, 0.12, 0.22, 1, 7.8, 4.2, -6.2).rotation.z = -0.9;
  for (let i = 0; i < 6; i++) cyl(scene, trim, 0.9, 0.7, 0.1, 13, 3.4 + i * 0.13, -6);
  for (let i = 0; i < 5; i++) { const x = -15 + i * 0.5; soft(scene, flat(["#b8243a", "#2a5ab0", "#f2c23c", "#3f9a48", "#7a4a2a"][i], 0.6, 0.15), 0.4, 1.6, 1.1, x, 4.1, -6.6, 0.05); }
  for (const x of [-9, 0, 9]) { cyl(scene, gold, 0.05, 0.05, 5, x, 17, -3, false, 6); cyl(scene, gold, 0.3, 1.2, 1, x, 14, -3, false); add(scene, new THREE.SphereGeometry(0.45, 14, 10), std({ color: "#fff6d8", emissive: "#ffe9a8", emissiveIntensity: 1.3 }), x, 13.5, -3); }
  for (const s of [-1, 1]) box(scene, wall, 0.6, 22, 36, s * 22, 11, 8);
};
