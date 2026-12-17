// A school sports field (funny-remix field fails), one world for a night scene and a day scene.
//  around x = 0: the pole-vault corner: blue-grey runway coming from -z, the blue mat in the foreground;
//  around x = -60: the long-jump sand pit with its black rubber edge (the run goes from left to right);
//  behind: black safety net on poles, goals, low stand, floodlight towers, a tree line. Camera side is +z. Seeded.
//  The movable things the rolling ball picks up (benches, cones, a goal) belong to the effect `sandBall`, not here.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export const PIT_X = -60;

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const rod = (p: THREE.Object3D, mat: THREE.Material, a: [number, number, number], b: [number, number, number], r: number) => {
  const va = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(va);
  const m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 10), mat);
  m.position.copy(va).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
};
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const flatOn = (p: THREE.Object3D, mat: THREE.Material, w: number, d: number, x: number, y: number, z: number) => { mesh(p, new THREE.PlaneGeometry(w, d), mat, x, y, z, false).rotation.x = -Math.PI / 2; };

const grassTex = () => paint(1024, 1024, (g) => {
  const r = rng(1201);
  for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? "#4f9a30" : "#60ae3a"; g.fillRect(i * 256, 0, 256, 1024); } // mowing stripes
  for (let i = 0; i < 26000; i++) { g.fillStyle = r() < 0.5 ? "rgba(200,245,110,0.28)" : "rgba(20,70,10,0.28)"; g.fillRect(r() * 1024, r() * 1024, 2, 3 + r() * 8); }
});
const sandTex = () => paint(1024, 640, (g) => {
  const r = rng(1202);
  g.fillStyle = "#e6dcc8"; g.fillRect(0, 0, 1024, 640);
  for (let i = 0; i < 30000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.45)" : "rgba(150,125,90,0.3)"; g.fillRect(r() * 1024, r() * 640, 2 + r() * 2, 2 + r() * 2); }
  for (let i = 0; i < 70; i++) { // footprints: a sole and a heel, lit on one side
    g.save(); g.translate(r() * 1024, r() * 640); g.rotate(r() * 6.28);
    for (const [y, rx, ry] of [[0, 13, 21], [34, 11, 13]] as const) {
      g.fillStyle = "rgba(120,100,70,0.3)"; g.beginPath(); g.ellipse(0, y, rx, ry, 0, 0, 7); g.fill();
      g.strokeStyle = "rgba(255,255,255,0.55)"; g.lineWidth = 3; g.beginPath(); g.ellipse(2, y + 2, rx, ry, 0, 0.2, 1.9); g.stroke();
    }
    g.restore();
  }
});

/** a soccer goal with its net, mouth facing +z before turning */
export const makeGoal = (w = 14, h = 6.5, d = 4) => {
  const g = new THREE.Group(), white = flat("#f4f4f0", 0.5);
  const net = new THREE.MeshBasicMaterial({ color: "#d8dce4", wireframe: true, transparent: true, opacity: 0.45 });
  for (const s of [-1, 1]) { rod(g, white, [s * w / 2, 0, 0], [s * w / 2, h, 0], 0.22); rod(g, white, [s * w / 2, h, 0], [s * w / 2, h * 0.75, -d], 0.1); rod(g, white, [s * w / 2, h * 0.75, -d], [s * w / 2, 0, -d], 0.1); }
  rod(g, white, [-w / 2, h, 0], [w / 2, h, 0], 0.22); rod(g, white, [-w / 2, h * 0.75, -d], [w / 2, h * 0.75, -d], 0.1);
  mesh(g, new THREE.PlaneGeometry(w, h * 0.75, 22, 9), net, 0, h * 0.375, -d, false);
  mesh(g, new THREE.PlaneGeometry(w, Math.hypot(d, h * 0.25), 22, 7), net, 0, h * 0.875, -d / 2, false).rotation.x = -Math.PI / 2 + Math.atan2(h * 0.25, d);
  for (const s of [-1, 1]) mesh(g, new THREE.PlaneGeometry(d, h * 0.75, 7, 9), net, s * w / 2, h * 0.375, -d / 2, false).rotation.y = Math.PI / 2;
  return g;
};

export const buildSportsField = (scene: THREE.Scene, p: Record<string, any>) => {
  const night = !!p.night, r = rng(1210);
  const grass = grassTex(); grass.wrapS = grass.wrapT = THREE.RepeatWrapping; grass.repeat.set(22, 22);
  flatOn(scene, std({ map: grass, roughness: 1 }), 600, 600, 0, -0.05, 0);
  const tuft = new THREE.InstancedMesh(new THREE.ConeGeometry(0.07, 0.34, 4), flat("#ffffff", 1), 2600);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < 2600; i++) {
    let x = -90 + r() * 120, z = -26 + r() * 44;
    if (x > PIT_X - 24 && x < PIT_X + 11 && z > -7 && z < 9) z -= 34;   // not in the sand or on its runway
    if (Math.abs(x) < 8) x += x < 0 ? -8 : 8;                            // not on the vault runway or the mat
    tuft.setMatrixAt(i, m.compose(new THREE.Vector3(x, 0.1, z), q, new THREE.Vector3(1, 0.6 + r(), 1)));
    tuft.setColorAt(i, new THREE.Color(["#6fbc3c", "#4f9a2c", "#83cc48"][Math.floor(r() * 3)]));
  }
  scene.add(tuft);

  // ---- pole vault: runway and mat
  const lane = flat("#5a6a96", 0.9), line = flat("#eef0f4", 0.7);
  flatOn(scene, lane, 5.4, 52, 0, 0.02, -24);
  for (const x of [-2.75, 2.75]) flatOn(scene, line, 0.22, 52, x, 0.03, -24);
  if (p.mat !== false) {
    const blue = flat("#1f66d8", 0.45), blue2 = flat("#2b7cee", 0.4), white = flat("#dfe8ff", 0.6);
    box(scene, blue, 16, 1.5, 6.5, 0, 0.75, 6.2);
    for (let i = 0; i < 26; i++) { // crinkles of the plastic cover
      const b = box(scene, i % 3 ? blue2 : blue, 1.6 + r() * 2.6, 0.16, 0.5 + r() * 1.3, -7 + r() * 14, 1.53 + r() * 0.06, 3.7 + r() * 5);
      b.rotation.y = r() * 3; b.rotation.z = (r() - 0.5) * 0.12;
    }
    box(scene, white, 16.1, 0.12, 0.14, 0, 1.45, 2.95);
  }

  // ---- long jump: runway, pit, rubber edge
  flatOn(scene, flat("#2a2c32", 0.95), 24, 7, PIT_X - 20, 0.02, 0.5);
  for (const z of [-2.9, 3.9]) flatOn(scene, line, 24, 0.2, PIT_X - 20, 0.03, z);
  flatOn(scene, std({ map: sandTex(), roughness: 1, emissive: "#3a3428", emissiveIntensity: night ? 0 : 0.2 }), 17, 10.4, PIT_X, 0.09, 0.5);
  const rubber = flat("#17181c", 0.9), hole = flat("#000000", 1);
  for (const [w, d, x, z] of [[21, 1.8, PIT_X, -5.6], [21, 1.8, PIT_X, 6.6], [1.8, 10.4, PIT_X - 9.6, 0.5], [1.8, 10.4, PIT_X + 9.6, 0.5]]) {
    box(scene, rubber, w, 0.24, d, x, 0.12, z, false);
    for (let i = 0; i < w / 0.7 - 1; i++) for (let k = 0; k < d / 0.7 - 1; k++) box(scene, hole, 0.22, 0.02, 0.22, x - w / 2 + 0.7 + i * 0.7, 0.25, z - d / 2 + 0.7 + k * 0.7, false);
  }
  // pitch lines in front of and behind everything
  for (const z of [-19, -30]) flatOn(scene, line, 150, 0.28, -30, 0.02, z);

  // ---- black safety net on poles behind the pit
  const pole = flat("#16161a", 0.5, 0.4), mesh2 = new THREE.MeshBasicMaterial({ color: "#1a1c22", wireframe: true, transparent: true, opacity: 0.4 });
  for (let x = PIT_X - 30; x <= PIT_X + 22; x += 13) rod(scene, pole, [x, 0, -13], [x, 13, -13], 0.24);
  mesh(scene, new THREE.PlaneGeometry(52, 12.6, 80, 20), mesh2, PIT_X - 4, 6.4, -13, false);

  // ---- goals and the yellow posts
  if (p.goal !== false) { const goal = makeGoal(); goal.position.set(-19, 0, -30); goal.rotation.y = 0.25; scene.add(goal); }
  const yellow = flat("#f4c81c", 0.5);
  for (const x of [PIT_X - 14, 62]) { rod(scene, yellow, [x, 0, -34], [x, 6, -34], 0.35); rod(scene, yellow, [x - 6, 6, -34], [x + 6, 6, -34], 0.3); for (const s of [-1, 1]) rod(scene, yellow, [x + s * 6, 6, -34], [x + s * 6, 17, -34], 0.25); }

  // ---- the low stand with its roof and blue wall, aluminium bleachers by the pit
  box(scene, flat("#2b3566", 0.8), 92, 3.6, 3, 4, 1.8, -50);
  box(scene, flat("#9aa0ac", 0.7), 92, 4.4, 1, 4, 5.8, -52);
  box(scene, flat("#c4c8d0", 0.5, 0.3), 94, 0.5, 8, 4, 8.6, -50);
  for (let x = -40; x <= 48; x += 8) { box(scene, flat("#7a808c"), 0.4, 4.6, 0.4, x, 6, -47); box(scene, night ? flat("#20242e") : flat("#5a86ae", 0.2, 0.4), 4.4, 1.3, 0.2, x + 4, 6.4, -51.4); }
  const alu = flat("#c8cdd4", 0.35, 0.75), aluDark = flat("#7c828c", 0.45, 0.7);
  for (let step = 0; step < 6; step++) {
    box(scene, alu, 30, 0.3, 1.5, PIT_X - 2, 1.2 + step * 1.05, -30 - step * 1.7);
    box(scene, aluDark, 30, 0.6, 0.2, PIT_X - 2, 0.6 + step * 1.05, -30.6 - step * 1.7);
  }
  for (let x = PIT_X - 17; x <= PIT_X + 13; x += 6) rod(scene, aluDark, [x, 0, -40], [x, 8.5, -40], 0.18);

  // ---- floodlight towers
  const lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff6dc").multiplyScalar(night ? 3.4 : 0.9) });
  const steel = flat("#8a909c", 0.4, 0.7);
  for (const x of [-38, 26, -86]) {
    rod(scene, steel, [x, 0, -48], [x, 36, -48], 0.5);
    box(scene, steel, 7.6, 3.6, 0.6, x, 37.4, -48);
    for (let i = 0; i < 4; i++) for (let k = 0; k < 2; k++) box(scene, lamp, 1.3, 1.1, 0.3, x - 2.8 + i * 1.85, 36.6 + k * 1.6, -47.6, false);
  }

  // ---- tree line
  const trunk = flat("#5a4030"), greens = ["#2f6a2c", "#3c7c34", "#27582a", "#4a8a38"].map((c) => std({ color: c, roughness: 1, flatShading: true }));
  const ball = new THREE.IcosahedronGeometry(1, 1);
  for (let i = 0; i < 70; i++) {
    const x = -190 + i * 5.4 + (r() - 0.5) * 3, z = -82 - r() * 26, h = 7 + r() * 7;
    box(scene, trunk, 0.9, h * 0.6, 0.9, x, h * 0.3, z, false);
    for (let k = 0; k < 3; k++) mesh(scene, ball, greens[Math.floor(r() * 4)], x + (r() - 0.5) * 3, h * 0.7 + k * 1.9, z + (r() - 0.5) * 2, false).scale.set(3.4 - k * 0.7, 2.6, 3);
  }
  if (night) { // a few stars high up
    const star = new THREE.MeshBasicMaterial({ color: "#cfd8ff", fog: false });
    for (let i = 0; i < 160; i++) mesh(scene, new THREE.SphereGeometry(0.22 + r() * 0.24, 6, 5), star, -240 + r() * 480, 40 + r() * 170, -190 - r() * 40, false);
  }
};
