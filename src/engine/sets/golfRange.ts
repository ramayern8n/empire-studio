// Night driving range, seen from a raised hitting bay: a mat in a dark frame, a tan strip and the yellow "CAUTION"
// edge (at z = -3.9), a console with coloured buttons, a grey ball dispenser; below and beyond (-z) a floodlit green
// field with round lit targets, tall net poles and a town. The bay floor is y = 0, the field y = FIELD_Y. Seeded.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export type GolfRangeParams = { poles: boolean; /** the ball dispenser in the near corner; off for low angles */ dispenser: boolean };
export const GOLF_RANGE_DEFAULTS: GolfRangeParams = { poles: true, dispenser: true };
const FIELD_Y = -3.5;

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const glow = (hex: string, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k) });
const mesh = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.receiveShadow = true; parent.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
/** speckled cloth of grass, concrete or turf */
const speckle = (base: string, n: number, light: string, dark: string, seed: number, len = 5) => paint(1024, 1024, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? light : dark; g.fillRect(r() * 1024, r() * 1024, 1 + r() * 2.5, 1 + r() * len); }
});

const fieldTexture = () => paint(2048, 2048, (g) => {
  const r = rng(311);
  g.fillStyle = "#2c7a48"; g.fillRect(0, 0, 2048, 2048);
  for (let i = 0; i < 16; i++) { if (i % 2) { g.fillStyle = "rgba(255,255,255,0.035)"; g.fillRect(i * 128, 0, 128, 2048); } }
  for (let i = 0; i < 90; i++) { // darker patches with soft stepped edges, as on the real field
    g.fillStyle = `rgba(8,40,28,${0.18 + r() * 0.2})`;
    const x = r() * 2048, y = r() * 2048, w = 80 + r() * 260, h = 40 + r() * 140;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + w * 0.6, y - h * 0.2); g.lineTo(x + w, y + h * 0.4); g.lineTo(x + w * 0.5, y + h); g.lineTo(x - w * 0.1, y + h * 0.6); g.closePath(); g.fill();
  }
  for (let i = 0; i < 26000; i++) { g.fillStyle = r() < 0.5 ? "rgba(190,255,190,0.12)" : "rgba(0,30,15,0.2)"; g.fillRect(r() * 2048, r() * 2048, 2 + r() * 4, 2 + r() * 4); }
});

const targetTexture = (inner: string, outer: string) => paint(512, 512, (g) => {
  const ring = (rad: number, col: string) => { g.fillStyle = col; g.beginPath(); g.arc(256, 256, rad, 0, Math.PI * 2); g.fill(); };
  ring(252, "#d9f2df"); ring(232, "#1f6a42"); ring(196, outer); ring(150, "#e8eef0"); ring(122, "#1f6a42"); ring(92, inner); ring(48, "#f4f0e6"); ring(20, inner);
  g.strokeStyle = "rgba(20,60,40,0.75)"; g.lineWidth = 10;
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; g.beginPath(); g.moveTo(256 + Math.cos(a) * 92, 256 + Math.sin(a) * 92); g.lineTo(256 + Math.cos(a) * 232, 256 + Math.sin(a) * 232); g.stroke(); }
});

const target = (scene: THREE.Object3D, x: number, z: number, R: number, inner: string, outer: string) => {
  const g = new THREE.Group(); g.position.set(x, FIELD_Y, z); scene.add(g);
  const d = mesh(g, new THREE.CircleGeometry(R, 48), new THREE.MeshBasicMaterial({ map: targetTexture(inner, outer), color: new THREE.Color(1.05, 1.05, 1.05) }), 0, 0.08, 0);
  d.rotation.x = -Math.PI / 2;
  const rim = mesh(g, new THREE.TorusGeometry(R * 1.04, R * 0.05, 8, 60), std({ color: "#164c30", roughness: 0.8 }), 0, 0.12, 0); rim.rotation.x = Math.PI / 2;
  for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; mesh(g, new THREE.SphereGeometry(0.22, 8, 6), glow(i % 3 ? "#ffffff" : "#ffd36a", 2), Math.cos(a) * R * 0.96, 0.28, Math.sin(a) * R * 0.96); }
  mesh(g, new THREE.CylinderGeometry(0.09, 0.09, 3.6, 8), glow("#d8dce4", 0.9), 0, 1.8, 0);
  box(g, glow("#ffe24a", 1.3), 1.2, 0.75, 0.06, 0.62, 3.2, 0);
};

/** the console on the floor: a dark tablet with a grid of coloured buttons */
const consoleTexture = () => paint(512, 512, (g) => {
  g.fillStyle = "#e7e4ea"; g.fillRect(0, 0, 512, 512); g.fillStyle = "#15121c"; g.fillRect(26, 26, 460, 460);
  g.fillStyle = "#2a5ac8"; g.fillRect(46, 44, 420, 44); g.fillStyle = "#e8ecf6"; g.fillRect(64, 58, 190, 16);
  const cols = ["#f2f2f2", "#2aa8e8", "#ff7a2a", "#3ac86a", "#f2f2f2", "#e8404a", "#2aa8e8", "#f2c12a", "#f2f2f2"];
  for (let i = 0; i < 9; i++) { g.fillStyle = cols[i]; g.beginPath(); g.arc(110 + (i % 3) * 146, 170 + Math.floor(i / 3) * 120, 46, 0, Math.PI * 2); g.fill(); }
});

const emblemTexture = () => paint(256, 256, (g) => {
  g.fillStyle = "#8f8a98"; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = "#2a2432"; g.lineWidth = 12; g.lineJoin = "round";
  g.beginPath(); g.moveTo(52, 56); g.lineTo(204, 56); g.lineTo(190, 170); g.lineTo(128, 214); g.lineTo(66, 170); g.closePath(); g.stroke();
  g.lineWidth = 9; g.beginPath(); g.moveTo(116, 90); g.lineTo(116, 172); g.stroke();
  g.fillStyle = "#2a2432"; g.beginPath(); g.moveTo(116, 90); g.lineTo(166, 108); g.lineTo(116, 126); g.closePath(); g.fill();
});

const bay = (scene: THREE.Object3D, dispenser: boolean) => {
  const floor = std({ map: speckle("#4a3f46", 9000, "rgba(255,240,230,0.08)", "rgba(0,0,0,0.18)", 41), roughness: 0.92 });
  box(scene, floor, 80, 0.5, 34, 0, -0.26, 13.1);                                    // bay floor: top at y = -0.01
  box(scene, std({ color: "#2a2530", roughness: 0.9 }), 80, -FIELD_Y, 0.4, 0, FIELD_Y / 2, -4.0); // the face of the deck under the edge
  const tan = std({ map: speckle("#c59f76", 6000, "rgba(255,240,215,0.25)", "rgba(90,60,35,0.25)", 42), roughness: 0.85 });
  box(scene, tan, 80, 0.03, 1.35, 0, 0.004, -2.75);
  const caution = paint(1024, 64, (g) => {
    g.fillStyle = "#f4bd1c"; g.fillRect(0, 0, 1024, 64);
    g.fillStyle = "#2a2014"; g.font = "900 34px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CAUTION", 512, 34);
  });
  caution.wrapS = THREE.RepeatWrapping; caution.repeat.set(9, 1); caution.offset.set(0.04, 0);
  box(scene, std({ map: caution, roughness: 0.6, emissive: "#3a2a00" }), 80, 0.06, 0.6, 0, 0.012, -3.66);
  // hitting mat in a dark rubber frame
  box(scene, std({ color: "#171419", roughness: 0.7 }), 8.4, 0.02, 7.2, -0.2, 0.004, 1.75);
  const turf = std({ map: speckle("#56702c", 30000, "rgba(215,235,130,0.3)", "rgba(20,35,5,0.35)", 43, 7), roughness: 0.98 });
  box(scene, turf, 7.6, 0.02, 6.4, -0.2, 0.014, 1.75);
  const worn = mesh(scene, new THREE.CircleGeometry(1.3, 32), new THREE.MeshBasicMaterial({ color: "#cdb968", transparent: true, opacity: 0.13, depthWrite: false }), -0.5, 0.027, 2.5);
  worn.rotation.x = -Math.PI / 2; worn.scale.y = 0.6;
  // console
  const con = new THREE.Group(); con.position.set(5.6, 0.12, -0.2); con.rotation.y = -0.14; scene.add(con);
  box(con, std({ color: "#cfcbd4", roughness: 0.5 }), 3.1, 0.22, 3.4, 0, 0, 0);
  const screen = mesh(con, new THREE.PlaneGeometry(2.8, 3.1), new THREE.MeshBasicMaterial({ map: consoleTexture(), color: new THREE.Color(0.85, 0.85, 0.85) }), 0, 0.125, 0);
  screen.rotation.x = -Math.PI / 2;
  // ball dispenser: a grey rounded hood on a base, emblem on the end that faces the lens
  const disp = new THREE.Group(); disp.position.set(-4.1, 0, 3.1); disp.rotation.y = 0.12; disp.scale.setScalar(0.8); if (dispenser) scene.add(disp);
  const grey = std({ color: "#8f8a98", roughness: 0.45, metalness: 0.25 });
  box(disp, grey, 2.1, 1.2, 4.6, 0, 0.6, 0).castShadow = true;
  const top = mesh(disp, new THREE.CylinderGeometry(1.05, 1.05, 4.6, 28), grey, 0, 1.2, 0); top.rotation.x = Math.PI / 2; top.castShadow = true;
  const face = mesh(disp, new THREE.CircleGeometry(0.82, 32), new THREE.MeshStandardMaterial({ map: emblemTexture(), roughness: 0.5 }), 0, 1.1, 2.32);
  face.scale.set(1, 1, 1);
  for (const z of [-1.4, 0, 1.4]) { const band = mesh(disp, new THREE.TorusGeometry(1.06, 0.035, 8, 32, Math.PI), std({ color: "#5a5564" }), 0, 1.2, z); band.rotation.z = 0; }
};

export const buildGolfRange = (scene: THREE.Scene, p: GolfRangeParams) => {
  const r = rng(77);
  bay(scene, p.dispenser);
  const ft = fieldTexture();
  const field = mesh(scene, new THREE.PlaneGeometry(240, 150), std({ map: ft, roughness: 0.95, emissive: "#ffffff", emissiveMap: ft, emissiveIntensity: 0.3 }), 0, FIELD_Y, -79);
  field.rotation.x = -Math.PI / 2;
  const far = mesh(scene, new THREE.PlaneGeometry(1400, 1400), std({ color: "#0e0c14", roughness: 1 }), 0, FIELD_Y - 0.3, 0);
  far.rotation.x = -Math.PI / 2;
  // lower-deck dividers just under the edge
  for (const [x, z] of [[-13, -11], [-3, -12.5], [9, -11.5], [21, -13]] as const) {
    const d = box(scene, std({ color: "#121016", roughness: 0.7 }), 1.3, 1, 8, x, FIELD_Y + 0.5, z); d.rotation.y = 0.55;
    box(scene, glow("#8a86a0", 0.5), 1.34, 0.08, 8, x, FIELD_Y + 1.02, z).rotation.y = 0.55;
  }
  for (const [x, z, R, a, b] of [[-17, -30, 7, "#e0343c", "#2f7ad8"], [9, -24, 3, "#e8467a", "#e8eef0"], [13, -42, 8.5, "#2f7ad8", "#e0343c"],
    [-34, -52, 9, "#f2b52a", "#e0343c"], [2, -60, 9.5, "#e0343c", "#f2b52a"], [34, -58, 10, "#e8467a", "#2f7ad8"]] as const) target(scene, x, z, R, a, b);
  // floodlit kerb at the far end of the field
  box(scene, glow("#b8c4e0", 0.55), 240, 0.3, 0.3, 0, FIELD_Y + 0.2, -73);
  if (p.poles) {
    const steel = std({ color: "#8d90a6", metalness: 0.4, roughness: 0.45, emissive: "#34364a" });
    for (let i = -16; i <= 16; i++) {
      const x = i * 6.5 + 1.5;
      box(scene, steel, 0.34, 34, 0.34, x, FIELD_Y + 17, -76);
      mesh(scene, new THREE.SphereGeometry(0.28, 8, 6), glow("#ffffff", 1.6), x, FIELD_Y + 34.3, -76);
    }
    const net = new THREE.MeshBasicMaterial({ color: "#5a5c72", transparent: true, opacity: 0.35, depthWrite: false });
    for (let y = 4; y <= 32; y += 4) box(scene, net, 220, 0.06, 0.06, 1.5, FIELD_Y + y, -76);
  }
  // the town beyond the nets
  const N = 260, walls = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), std({ color: "#1a1724", roughness: 0.9 }), N);
  const lit = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), glow("#ffffff", 1), 1500), m = new THREE.Matrix4(), q = new THREE.Quaternion();
  let w = 0;
  for (let i = 0; i < N; i++) {
    const x = -200 + r() * 400, z = -95 - r() * 90, bw = 4 + r() * 10, h = 3 + r() * r() * 12;
    walls.setMatrixAt(i, m.compose(new THREE.Vector3(x, FIELD_Y + h / 2, z), q, new THREE.Vector3(bw, h, 5)));
    for (let k = 0; k < 8 && w < 1500; k++, w++) {
      lit.setMatrixAt(w, m.compose(new THREE.Vector3(x + (r() - 0.5) * bw * 0.85, FIELD_Y + 0.6 + r() * (h - 0.8), z + 2.6), q, new THREE.Vector3(0.35 + r() * 0.5, 0.35, 0.1)));
      lit.setColorAt(w, new THREE.Color(["#ffd9a0", "#ffb060", "#9ac8ff", "#e8e4ff"][Math.floor(r() * 4)]).multiplyScalar(0.8 + r()));
    }
  }
  lit.count = w; scene.add(walls, lit);
  for (const [x, c] of [[-44, "#ff6a2a"], [6, "#ff8a3a"], [52, "#8a5cff"]] as const) box(scene, glow(c, 1.5), 7, 2.2, 0.2, x, FIELD_Y + 10, -100);
  const pts: number[] = [];
  for (let i = 0; i < 260; i++) { const a = r() * Math.PI * 2, e = 0.06 + r() * 1.3, R = 600; pts.push(Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R); }
  const star = new THREE.BufferGeometry(); star.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  scene.add(new THREE.Points(star, new THREE.PointsMaterial({ color: "#cfd8ff", size: 1.6, sizeAttenuation: false, fog: false })));
};
