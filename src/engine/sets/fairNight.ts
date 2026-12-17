// Night fair: a painted ride platform (radial red/blue wedges), a fence with zig-zag neon, a ring of striped tents and
// lit stalls, strings of bulbs, a turning Ferris wheel, a swinging pirate ship and stars. The middle (radius 24) is left
// free for a ride. Returns the moving things as effects. Seeded: every render process draws the same picture.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";

export type FairNightParams = { wheel: [number, number, number]; ship: [number, number] };
export const FAIR_NIGHT_DEFAULTS: FairNightParams = { wheel: [58, 23, -14], ship: [-46, -34] };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const led = (hex: string, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k) });
const mesh = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); parent.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const UP = new THREE.Vector3(0, 1, 0);
const rod = (p: THREE.Object3D, mat: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, r = 0.1) => {
  const d = b.clone().sub(a), m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 6), mat);
  m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(UP, d.normalize()); return m;
};
const NEON = ["#ff3fd0", "#37e8ff", "#ffe04a", "#3cff8a", "#ff5a3a", "#8a5cff"];

const platformTexture = () => {
  const S = 2048, { canvas: c, ctx: g } = makeCanvas(S), r = rng(91), m = S / 2;
  g.fillStyle = "#3a2a86"; g.fillRect(0, 0, S, S);
  const wedge = (a0: number, a1: number, r0: number, r1: number, col: string) => { g.fillStyle = col; g.beginPath(); g.arc(m, m, r1, a0, a1); g.arc(m, m, r0, a1, a0, true); g.closePath(); g.fill(); };
  const N = 20, step = (Math.PI * 2) / N;
  for (let i = 0; i < N; i++) {
    wedge(i * step, (i + 1) * step, 0, m, i % 2 ? "#4238a8" : "#c22a6a");
    wedge(i * step + step * 0.28, i * step + step * 0.72, m * 0.62, m, i % 2 ? "#c22a6a" : "#4238a8");
  }
  g.strokeStyle = "rgba(235,225,255,0.75)"; g.lineWidth = 7;
  for (let i = 0; i < N; i++) { g.beginPath(); g.moveTo(m, m); g.lineTo(m + Math.cos(i * step) * m, m + Math.sin(i * step) * m); g.stroke(); }
  g.strokeStyle = "rgba(20,14,40,0.7)"; g.lineWidth = 9;
  for (const rr of [0.3, 0.62, 0.985]) { g.beginPath(); g.arc(m, m, m * rr, 0, 7); g.stroke(); }
  for (let i = 0; i < 14000; i++) { g.fillStyle = r() < 0.5 ? `rgba(255,255,255,${r() * 0.14})` : `rgba(10,6,24,${r() * 0.25})`; g.fillRect(r() * S, r() * S, 2 + r() * 7, 1 + r() * 3); }
  for (let i = 0; i < 220; i++) { g.strokeStyle = `rgba(230,220,255,${0.05 + r() * 0.12})`; g.lineWidth = 2; const x = r() * S, y = r() * S; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 160, y + (r() - 0.5) * 60); g.stroke(); }
  return toTexture(c);
};
const stripeTexture = (col: string) => {
  const { canvas: c, ctx: g } = makeCanvas(256, 64);
  for (let i = 0; i < 12; i++) { g.fillStyle = i % 2 ? "#e8e2ea" : col; g.fillRect((i * 256) / 12, 0, 256 / 12 + 1, 64); }
  return toTexture(c);
};
const signTexture = (text: string, bg: string, fg: string) => {
  const { canvas: c, ctx: g } = makeCanvas(512, 128);
  g.fillStyle = bg; g.fillRect(0, 0, 512, 128); g.strokeStyle = fg; g.lineWidth = 8; g.strokeRect(10, 10, 492, 108);
  g.fillStyle = fg; g.font = "900 74px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, 68, 460);
  return toTexture(c);
};

const stall = (scene: THREE.Object3D, a: number, rad: number, k: number) => {
  const g = new THREE.Group(), r = rng(200 + k);
  g.position.set(Math.sin(a) * rad, 0, Math.cos(a) * rad); g.rotation.y = a + Math.PI; // front toward the middle
  scene.add(g);
  const roofCol = ["#c42a3a", "#2a62c4", "#c4762a", "#7a2ac4"][k % 4];
  box(g, std({ color: "#3a2a3a", roughness: 0.9 }), 7, 5, 0.4, 0, 2.5, -2);
  box(g, led("#ffd9a0", 0.85), 6.6, 2.6, 0.1, 0, 3.0, -1.75); // lit back wall
  box(g, std({ color: "#6a3a26", roughness: 0.8 }), 7, 1.6, 1.4, 0, 0.8, 0.8);
  for (let i = 0; i < 12; i++) box(g, std({ color: NEON[(i + k) % 6], roughness: 0.6 }), 0.34, 0.4 + r() * 0.6, 0.3, -2.9 + i * 0.52, 2.0 + r() * 0.2, -1.55);
  for (const x of [-3.4, 3.4]) box(g, std({ color: "#c8ccd8", metalness: 0.5, roughness: 0.4 }), 0.25, 5.6, 0.25, x, 2.8, 1.4);
  const roof = mesh(g, new THREE.ConeGeometry(5.4, 3.2, 4, 1, true), std({ map: stripeTexture(roofCol), side: THREE.DoubleSide, roughness: 0.7 }), 0, 7.2, -0.2);
  roof.rotation.y = Math.PI / 4;
  box(g, new THREE.MeshBasicMaterial({ map: signTexture(["POPCORN", "PRIZES", "TOYS", "NOODLES", "ICE POP"][k % 5], "#1a1030", NEON[k % 6]) }), 6, 1.2, 0.15, 0, 5.2, 1.45);
  for (let i = 0; i < 9; i++) mesh(g, new THREE.SphereGeometry(0.15, 8, 6), led(NEON[(i + k) % 6], 1.8), -3.2 + i * 0.8, 4.45, 1.55);
};

const tent = (scene: THREE.Object3D, a: number, rad: number, k: number) => {
  const x = Math.sin(a) * rad, z = Math.cos(a) * rad, col = k % 3 ? "#c4243a" : "#2a4ab0";
  mesh(scene, new THREE.CylinderGeometry(4, 4, 4.5, 12, 1, true), std({ map: stripeTexture(col), side: THREE.DoubleSide, roughness: 0.8, emissive: "#301018", emissiveIntensity: 0.6 }), x, 2.25, z);
  mesh(scene, new THREE.ConeGeometry(4.6, 6, 12, 1, true), std({ map: stripeTexture(col), side: THREE.DoubleSide, roughness: 0.8, emissive: "#301018", emissiveIntensity: 0.6 }), x, 7.4, z);
  mesh(scene, new THREE.SphereGeometry(0.3, 8, 6), led("#ffe04a", 2), x, 10.6, z);
};

const wheel = (pos: [number, number, number]): Vfx => {
  const root = new THREE.Group(); root.position.set(...pos); root.rotation.y = Math.atan2(-pos[0], -pos[2]);
  const spin = new THREE.Group(); root.add(spin);
  const R = 20, steel = std({ color: "#b8bcd0", metalness: 0.5, roughness: 0.4, emissive: "#22243a" });
  for (const rr of [R, R * 0.62, R * 0.28]) mesh(spin, new THREE.TorusGeometry(rr, 0.28, 8, 72), led(rr === R ? "#ff3fd0" : rr > R * 0.5 ? "#37e8ff" : "#ffe04a", 1.25));
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2, tip = new THREE.Vector3(Math.sin(a) * R, Math.cos(a) * R, 0);
    rod(spin, led(NEON[i % 6], 1.0), new THREE.Vector3(0, 0, 0), tip, 0.14);
    mesh(spin, new THREE.SphereGeometry(0.55, 8, 6), led(NEON[(i + 2) % 6], 2), tip.x * 0.82, tip.y * 0.82, 0.3);
  }
  const cabins = Array.from({ length: 12 }, (_, i) => { const c = new THREE.Group(); box(c, std({ color: NEON[i % 6], roughness: 0.6, emissive: NEON[i % 6], emissiveIntensity: 0.35 }), 2.4, 2, 2, 0, -1.3, 0); box(c, led("#fff2c8", 1.1), 1.6, 0.7, 2.05, 0, -1.1, 0); root.add(c); return c; });
  mesh(spin, new THREE.CylinderGeometry(2, 2, 1, 20), led("#ffffff", 1.2)).rotation.x = Math.PI / 2;
  for (const s of [-1, 1]) rod(root, steel, new THREE.Vector3(0, 0, -1.2), new THREE.Vector3(s * 11, -pos[1], -1.2), 0.6);
  return {
    object: root,
    update: (f) => {
      spin.rotation.z = f * 0.006;
      cabins.forEach((c, i) => { const a = (i / 12) * Math.PI * 2 - f * 0.006; c.position.set(Math.sin(a) * R, Math.cos(a) * R, 0.4); });
    },
  };
};

const ship = (at: [number, number]): Vfx => {
  const root = new THREE.Group(); root.position.set(at[0], 0, at[1]); root.rotation.y = Math.atan2(-at[0], -at[1]);
  const steel = std({ color: "#c8ccd8", metalness: 0.5, roughness: 0.4, emissive: "#24263c" }), swing = new THREE.Group(); swing.position.y = 20; root.add(swing);
  for (const s of [-1, 1]) for (const z of [-2.5, 2.5]) rod(root, led("#3cff8a", 0.9), new THREE.Vector3(0, 20, z), new THREE.Vector3(s * 11, 0, z), 0.3);
  for (const x of [-4, 4]) rod(swing, steel, new THREE.Vector3(0, 0, 0), new THREE.Vector3(x, -13, 0), 0.25);
  box(swing, std({ color: "#c4762a", roughness: 0.6, emissive: "#502808" }), 13, 2.4, 4, 0, -14, 0);
  for (const s of [-1, 1]) { const e = box(swing, std({ color: "#c42a3a", emissive: "#500810" }), 3, 4, 4, s * 7, -12.8, 0); e.rotation.z = s * 0.35; }
  for (let i = 0; i < 14; i++) mesh(swing, new THREE.SphereGeometry(0.3, 8, 6), led(NEON[i % 6], 2), -6.5 + i, -13.2, 2.1);
  return { object: root, update: (f) => { swing.rotation.z = Math.sin(f * 0.055) * 0.75; } };
};

export const buildFairNight = (scene: THREE.Scene, p: FairNightParams): Vfx[] => {
  const r = rng(92);
  const ground = mesh(scene, new THREE.PlaneGeometry(900, 900), std({ color: "#1b1526", roughness: 0.95 }), 0, -0.06, 0);
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
  const plat = mesh(scene, new THREE.CircleGeometry(25, 80), std({ map: platformTexture(), roughness: 0.42, metalness: 0.15 }));
  plat.rotation.x = -Math.PI / 2; plat.receiveShadow = true;
  const rim = mesh(scene, new THREE.TorusGeometry(25, 0.25, 8, 100), std({ color: "#c8ccd8", metalness: 0.6, roughness: 0.3 }), 0, 0.1, 0); rim.rotation.x = Math.PI / 2;
  // fence with a zig-zag neon tube
  const steel = std({ color: "#3a7ac8", roughness: 0.4, metalness: 0.4, emissive: "#0a1830" }), N = 56, FR = 27;
  const at = (i: number, y: number) => new THREE.Vector3(Math.sin((i / N) * Math.PI * 2) * FR, y, Math.cos((i / N) * Math.PI * 2) * FR);
  for (let i = 0; i < N; i++) {
    rod(scene, steel, at(i, 0), at(i, 2.4), 0.14);
    rod(scene, steel, at(i, 2.4), at(i + 1, 2.4), 0.11);
    rod(scene, steel, at(i, 0.7), at(i + 1, 0.7), 0.08);
    rod(scene, led("#ffe04a", 1.5), at(i, 0.8), at(i + 0.5, 2.25), 0.08);
    rod(scene, led("#ffe04a", 1.5), at(i + 0.5, 2.25), at(i + 1, 0.8), 0.08);
  }
  for (let i = 0; i < 14; i++) stall(scene, (i / 14) * Math.PI * 2 + 0.1, 37 + r() * 3, i);
  for (let i = 0; i < 18; i++) tent(scene, (i / 18) * Math.PI * 2 + 0.28, 50 + r() * 10, i);
  // strings of bulbs hung between poles
  const M = 16, SR = 31, bulbs: THREE.Vector3[] = [];
  for (let i = 0; i < M; i++) {
    const a0 = (i / M) * Math.PI * 2, a1 = ((i + 1) / M) * Math.PI * 2, A = new THREE.Vector3(Math.sin(a0) * SR, 10, Math.cos(a0) * SR), B = new THREE.Vector3(Math.sin(a1) * SR, 10, Math.cos(a1) * SR);
    rod(scene, steel, new THREE.Vector3(A.x, 0, A.z), A, 0.15);
    for (let j = 0; j < 14; j++) { const u = j / 14, q = A.clone().lerp(B, u); q.y -= Math.sin(u * Math.PI) * 1.8; bulbs.push(q); }
  }
  const im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.2, 8, 6), led("#ffffff", 1), bulbs.length), mx = new THREE.Matrix4();
  bulbs.forEach((q, i) => { im.setMatrixAt(i, mx.makeTranslation(q.x, q.y, q.z)); im.setColorAt(i, new THREE.Color(["#ffd9a0", "#ffd9a0", "#ff8ad8", "#8ae8ff"][i % 4]).multiplyScalar(1.9)); });
  scene.add(im);
  // the town far away: lit windows, so a camera high up has something below
  const town = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), led("#ffffff", 1), 1400);
  for (let i = 0; i < 1400; i++) {
    const a = r() * Math.PI * 2, rad = 70 + r() * 190;
    mx.compose(new THREE.Vector3(Math.sin(a) * rad, 0.3 + r() * r() * 6, Math.cos(a) * rad), new THREE.Quaternion(), new THREE.Vector3(0.5 + r(), 0.3 + r() * 0.7, 0.5 + r()));
    town.setMatrixAt(i, mx); town.setColorAt(i, new THREE.Color(["#ffd9a0", "#ffb060", "#8ac0ff", "#ff7ac0"][i % 4]).multiplyScalar(0.7 + r()));
  }
  scene.add(town);
  const pts: number[] = [];
  for (let i = 0; i < 500; i++) { const a = r() * Math.PI * 2, e = 0.08 + r() * 1.3, R = 600; pts.push(Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R); }
  const star = new THREE.BufferGeometry(); star.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  scene.add(new THREE.Points(star, new THREE.PointsMaterial({ color: "#cfd8ff", size: 2, sizeAttenuation: false, fog: false })));
  const fx = [wheel(p.wheel), ship(p.ship)];
  for (const e of fx) scene.add(e.object);
  return fx;
};
