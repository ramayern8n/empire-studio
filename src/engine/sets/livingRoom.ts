// A living room ready for a pet's birthday: grey fabric sofa with a patterned white blanket, oval wooden coffee table
// (top at TABLE.y), warm wall with wainscot, framed dog portraits, bunting, balloons, window, lamp and plant.
// Camera side is +z; the floor around z = -2 stays free for a character to stand behind the table. Seeded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";

export type LivingRoomParams = { party: boolean; table: boolean; /** after the blast: soot on the wall and table, pictures crooked, no balloons */ scorched: boolean };
export const LIVING_ROOM_DEFAULTS: LivingRoomParams = { party: true, table: true, scorched: false };
export const TABLE = { x: 0.4, z: 1.9, y: 0.95, rx: 2.9, rz: 1.55 };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.25) => mesh(p, new RoundedBoxGeometry(w, h, d, 4, r), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };

const fabric = (base: string, seed: number) => paint(256, 256, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5000; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.13)" : "rgba(0,0,0,0.13)"; g.fillRect(r() * 256, r() * 256, r() < 0.5 ? 5 : 1, r() < 0.5 ? 1 : 5); }
}, 3, 2);
/** white blanket printed with little paws and bones */
const printed = () => paint(512, 512, (g) => {
  const r = rng(72);
  g.fillStyle = "#f4f0e8"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
    g.save(); g.translate(x * 64 + 32 + (y % 2) * 32, y * 64 + 32); g.rotate((r() - 0.5) * 1.4);
    g.fillStyle = ["#d98a5a", "#7a98b8", "#c2a070"][Math.floor(r() * 3)];
    if (r() < 0.5) { g.beginPath(); g.ellipse(0, 6, 9, 8, 0, 0, 7); g.fill(); for (const k of [-10, -3.5, 3.5, 10]) { g.beginPath(); g.ellipse(k, -7 - (Math.abs(k) < 5 ? 3 : 0), 3.4, 4.2, 0, 0, 7); g.fill(); } }
    else { g.fillRect(-11, -3, 22, 6); for (const [a, b] of [[-11, -4], [-11, 4], [11, -4], [11, 4]]) { g.beginPath(); g.arc(a, b, 4.6, 0, 7); g.fill(); } }
    g.restore();
  }
});
const wood = (base: string, line: string, seed: number) => paint(1024, 1024, (g) => {
  const r = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 260; i++) {
    const y = r() * 1024, a = r() * 6.28;
    g.strokeStyle = line; g.globalAlpha = 0.14 + r() * 0.4; g.lineWidth = 1 + r() * 4; g.beginPath();
    for (let x = 0; x <= 1024; x += 64) { const yy = y + Math.sin(x * 0.008 + a) * 10; if (x) g.lineTo(x, yy); else g.moveTo(x, yy); }
    g.stroke();
  }
  g.globalAlpha = 1;
});
const wallpaper = () => paint(512, 512, (g) => {
  g.fillStyle = "#e4c9a8"; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { g.fillStyle = "rgba(255,246,230,0.45)"; g.fillRect(x, 0, 26, 512); g.fillStyle = "rgba(160,110,70,0.14)"; g.fillRect(x + 30, 0, 3, 512); }
}, 6, 2);
/** a little framed dog portrait, painted */
const portrait = (coat: string, bg: string) => paint(256, 320, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 256, 320);
  const oval = (x: number, y: number, rx: number, ry: number, a: number, c: string) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, 7); g.fill(); };
  oval(128, 300, 90, 90, 0, coat); oval(70, 96, 28, 62, -0.5, coat); oval(186, 96, 28, 62, 0.5, coat); oval(128, 160, 78, 72, 0, coat);
  oval(128, 196, 46, 36, 0, "#f6e7d0"); oval(98, 146, 10, 12, 0, "#1c0e06"); oval(158, 146, 10, 12, 0, "#1c0e06"); oval(128, 180, 17, 12, 0, "#1c0e06");
  oval(95, 142, 3, 3, 0, "#fff"); oval(155, 142, 3, 3, 0, "#fff"); oval(128, 218, 12, 16, 0, "#e8717f");
});

export const buildLivingRoom = (scene: THREE.Object3D, p: LivingRoomParams) => {
  const r = rng(801);
  // floor: warm planks, and a rug under the table
  const floorTex = wood("#b98a5c", "#6e4626", 802); floorTex.repeat.set(3, 3);
  mesh(scene, new THREE.PlaneGeometry(44, 40), std({ map: floorTex, roughness: 0.6 }), 0, 0, 4, false).rotation.x = -Math.PI / 2;
  const seam = flat("#6a4428");
  for (let x = -21; x <= 21; x += 1.7) box(scene, seam, 0.035, 0.012, 40, x, 0.006, 4, false);
  mesh(scene, new THREE.CircleGeometry(1, 64), std({ map: fabric("#b8584a", 803), roughness: 1 }), 0.2, 0.02, 0.9, false).rotation.x = -Math.PI / 2;
  scene.children[scene.children.length - 1].scale.set(6.2, 3.9, 1);
  // walls
  const wallZ = -6.4;
  mesh(scene, new THREE.PlaneGeometry(40, 18), std({ map: wallpaper(), roughness: 0.95 }), 0, 9, wallZ, false);
  const trim = flat("#f4ead8", 0.6);
  box(scene, flat("#c49a74", 0.8), 40, 2.6, 0.12, 0, 1.3, wallZ + 0.06, false);
  box(scene, trim, 40, 0.18, 0.28, 0, 2.66, wallZ + 0.14); box(scene, trim, 40, 0.4, 0.26, 0, 0.2, wallZ + 0.13);
  for (let x = -18; x <= 18; x += 2.4) box(scene, trim, 0.1, 2.1, 0.05, x, 1.45, wallZ + 0.14, false);
  // framed portraits
  const frame = (x: number, y: number, w: number, h: number, tex: THREE.Texture) => {
    const g = new THREE.Group(); g.position.set(x, y, 0); scene.add(g);
    if (p.scorched) g.rotation.z = x < 0 ? 0.3 : -0.22;
    soft(g, flat("#8a5a30", 0.45), w + 0.3, h + 0.3, 0.16, 0, 0, wallZ + 0.1, 0.06);
    box(g, flat("#fbf6ec"), w + 0.08, h + 0.08, 0.04, 0, 0, wallZ + 0.19, false);
    mesh(g, new THREE.PlaneGeometry(w - 0.1, h - 0.1), std({ map: tex, roughness: 0.7, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: p.scorched ? 0 : 0.1 }), 0, 0, wallZ + 0.22, false);
  };
  frame(-1.7, 6.6, 1.35, 1.7, portrait("#a5521f", "#7fa8b8"));
  frame(0.25, 6.9, 1.15, 1.45, portrait("#d9812f", "#d8a0a0"));
  // window with curtains (evening)
  const wx = 4.3, wy = 6.2;
  box(scene, std({ color: "#2a3566", emissive: "#2a3566", emissiveIntensity: 0.8 }), 2.6, 3.4, 0.06, wx, wy, wallZ + 0.04, false);
  for (let i = 0; i < 26; i++) box(scene, std({ color: "#fff6d8", emissive: "#fff6d8", emissiveIntensity: 1 }), 0.035, 0.035, 0.02, wx - 1.2 + r() * 2.4, wy - 0.4 + r() * 2, wallZ + 0.09, false);
  for (const [dx, dy, w, h] of [[0, 1.75, 2.9, 0.18], [0, -1.75, 2.9, 0.22], [-1.36, 0, 0.18, 3.6], [1.36, 0, 0.18, 3.6], [0, 0, 0.09, 3.4], [0, 0.15, 2.6, 0.09]]) box(scene, trim, w, h, 0.16, wx + dx, wy + dy, wallZ + 0.12);
  const curtain = std({ map: fabric("#5f8a8a", 804), roughness: 0.95 });
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) mesh(scene, new THREE.CylinderGeometry(0.17, 0.22, 4.4, 12), curtain, wx + s * (1.55 + i * 0.26), wy - 0.25, wallZ + 0.32);
  mesh(scene, new THREE.CylinderGeometry(0.06, 0.06, 5.4, 10), flat("#b8943c", 0.3, 0.7), wx, wy + 2.05, wallZ + 0.4).rotation.z = Math.PI / 2;
  // party things
  if (p.party) {
    const cols = ["#e8564a", "#f2b632", "#3fa6a0", "#f08cb0", "#6a7ad8"];
    const tri = new THREE.Shape([new THREE.Vector2(-0.24, 0), new THREE.Vector2(0.24, 0), new THREE.Vector2(0, -0.55)]);
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 20; i++) {
      const x = -6 + i * 0.6, y = 8.75 - 0.55 * Math.sin(((i % 10) / 10) * Math.PI);
      pts.push(new THREE.Vector3(x, y, wallZ + 0.3));
      if (i < 20) mesh(scene, new THREE.ShapeGeometry(tri), std({ color: cols[i % 5], roughness: 0.8, side: THREE.DoubleSide, emissive: cols[i % 5], emissiveIntensity: 0.15 }), x + 0.3, 8.72 - 0.55 * Math.sin((((i % 10) + 0.5) / 10) * Math.PI), wallZ + 0.31, false);
    }
    mesh(scene, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 100, 0.025, 6), flat("#7a5a3a"), 0, 0, 0, false);
    for (const [x, y, c] of p.scorched ? [] : ([[-4.6, 6.4, 0], [-3.9, 7.1, 1], [-4.2, 5.5, 2]] as const)) {
      const bz = -5.2;
      mesh(scene, new THREE.SphereGeometry(0.62, 28, 20), std({ color: cols[c], roughness: 0.18, emissive: cols[c], emissiveIntensity: 0.14 }), x, y, bz).scale.set(1, 1.18, 1);
      mesh(scene, new THREE.ConeGeometry(0.12, 0.18, 8), flat(cols[c]), x, y - 0.78, bz);
      mesh(scene, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(x, y - 0.85, bz), new THREE.Vector3(x + 0.15, y - 2.2, bz), new THREE.Vector3(-4.3, 2.8, bz)]), 24, 0.012, 5), flat("#efe8dc"), 0, 0, 0, false);
    }
  }
  if (p.scorched) {
    const soot = (x: number, y: number, z: number, sx: number, sy: number, flatOn: boolean, a: number) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(sx, sy), new THREE.MeshBasicMaterial({ map: softDiscTexture(128, 0.2), color: "#140c08", transparent: true, depthWrite: false, opacity: a }));
      m.position.set(x, y, z); if (flatOn) m.rotation.x = -Math.PI / 2; scene.add(m);
    };
    soot(0, 4.4, wallZ + 0.4, 11, 9, false, 0.85); soot(-3, 6, wallZ + 0.41, 4, 5, false, 0.6); soot(3.4, 3.6, wallZ + 0.42, 5, 4, false, 0.6);
    soot(-0.25, TABLE.y + 0.012, 2.0, 4.2, 2.8, true, 0.85);
  }
  // sofa
  const cloth = std({ map: fabric("#9a9ea8", 805), roughness: 0.96 }), seatCloth = std({ map: fabric("#a8acb6", 806), roughness: 0.96 });
  const sz = -4.15;
  soft(scene, cloth, 10.2, 1.2, 2.3, 0, 0.82, sz, 0.3);
  for (const x of [-3, 0, 3]) {
    soft(scene, seatCloth, 2.94, 0.62, 2.0, x, 1.62, sz + 0.2, 0.26);
    soft(scene, seatCloth, 2.9, 2.35, 0.95, x, 3.05, sz - 0.62, 0.45).rotation.x = -0.12;
  }
  for (const s of [-1, 1]) soft(scene, cloth, 1.15, 2.35, 2.4, s * 5.1, 1.42, sz, 0.5);
  for (const x of [-4.7, -2, 2, 4.7]) mesh(scene, new THREE.CylinderGeometry(0.11, 0.07, 0.3, 10), flat("#5a3a20"), x, 0.13, sz + 0.9);
  const blanket = std({ map: printed(), roughness: 0.95 });
  soft(scene, blanket, 3.7, 0.16, 2.08, 1.3, 1.99, sz + 0.22, 0.07);
  soft(scene, blanket, 3.7, 1.25, 0.14, 1.3, 1.36, sz + 1.3, 0.06);
  const throwMat = std({ map: fabric("#c4c2c0", 807), roughness: 1 });
  for (let i = 0; i < 3; i++) soft(scene, throwMat, 2.2 - i * 0.2, 0.24, 1.3, -1.5 + i * 0.08, 2.05 + i * 0.2, sz + 0.25, 0.11).rotation.y = (i - 1) * 0.07;
  const pillow = (x: number, col: string, tilt: number) => soft(scene, std({ map: fabric(col, 808), roughness: 0.95 }), 1.35, 1.25, 0.5, x, 2.55, sz - 0.02, 0.24).rotation.set(-0.2, 0, tilt);
  pillow(-3.9, "#e0a53c", 0.14); pillow(3.9, "#4f8a80", -0.16);
  // lamp and plant at the two ends
  const brass = flat("#b8943c", 0.35, 0.7);
  mesh(scene, new THREE.CylinderGeometry(0.6, 0.7, 0.18, 24), brass, -6.6, 0.1, -4.6);
  mesh(scene, new THREE.CylinderGeometry(0.08, 0.08, 6.2, 10), brass, -6.6, 3.2, -4.6);
  mesh(scene, new THREE.CylinderGeometry(0.62, 1.05, 1.3, 32, 1, true), std({ color: "#ffe2ac", emissive: "#ffcc80", emissiveIntensity: 0.9, side: THREE.DoubleSide }), -6.6, 6.5, -4.6, false);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color: "#ffc878", transparent: true, depthWrite: false, opacity: 0.4, blending: THREE.AdditiveBlending }));
  glow.position.set(-6.6, 6.4, -4.4); glow.scale.setScalar(4.5); scene.add(glow);
  const warm = new THREE.PointLight("#ffc888", 26, 14, 1.6); warm.position.set(-6, 6, -3.4); scene.add(warm);
  mesh(scene, new THREE.CylinderGeometry(0.75, 0.55, 1.2, 24), flat("#c4663c", 0.7), 6.7, 0.6, -4.6);
  const leaf = std({ color: "#3f7a3c", roughness: 0.7, side: THREE.DoubleSide, emissive: "#14300c", emissiveIntensity: 0.4 });
  for (let i = 0; i < 46; i++) {
    const a = r() * 6.28, up = 1.2 + r() * 2.8, out = 0.2 + r() * 0.95;
    const l = mesh(scene, new THREE.SphereGeometry(0.4, 12, 8), leaf, 6.7 + Math.cos(a) * out, up, -4.6 + Math.sin(a) * out * 0.7);
    l.scale.set(0.55, 0.12, 1.25); l.rotation.set(-0.5 - r() * 0.6, -a, 0);
  }
  // coffee table: an oval top with a rounded edge and four splayed legs
  if (p.table) {
    const top = wood("#a9622e", "#54280e", 809);
    const lacquer = std({ map: top, roughness: 0.3, emissive: "#ffffff", emissiveMap: top, emissiveIntensity: 0.05 }), edge = flat("#7a4420", 0.35);
    const disc = mesh(scene, new THREE.CylinderGeometry(1, 0.97, 0.16, 72), [edge, lacquer, edge], TABLE.x, TABLE.y - 0.08, TABLE.z);
    disc.scale.set(TABLE.rx, 1, TABLE.rz);
    const rim = mesh(scene, new THREE.TorusGeometry(1, 0.035, 8, 96), edge, TABLE.x, TABLE.y - 0.05, TABLE.z); rim.rotation.x = Math.PI / 2; rim.scale.set(TABLE.rx, TABLE.rz, 1);
    for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const leg = mesh(scene, new THREE.CylinderGeometry(0.13, 0.08, TABLE.y, 12), edge, TABLE.x + dx * TABLE.rx * 0.6, TABLE.y / 2 - 0.06, TABLE.z + dz * TABLE.rz * 0.5);
      leg.rotation.set(-dz * 0.12, 0, dx * 0.12);
    }
  }
};
