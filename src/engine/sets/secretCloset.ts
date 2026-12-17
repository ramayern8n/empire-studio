// Sets for "My Secret Closet Upgraded Every Time Kyle Bullied Me":
// 1. `closetHallway`: textured school hallway (z > 0) with a REAL open portal doorway at (x=0, z=0, w=3.8, h=8.4)
//    opening directly into any interior level behind z < 0:
//    - "broom"     (LEVEL 0: cramped dusty broom closet with crooked frame, shelf, buckets, flickering bulb)
//    - "cozy"      (LEVEL 1: warm cozy room with beanbag/sofa, floor lamp, bookshelf, rug, plate of cookies)
//    - "arcade"    (LEVEL 10: neon arcade with 4 retro cabinets, mini basketball hoop, milkshake bar, star carpet)
//    - "penthouse" (LEVEL 999: Empire Studios purple-and-gold luxury penthouse with marble columns, chandelier,
//                   turquoise indoor pool, lounge sofa, coffee table, corner arcade, city sky arches)
// 2. `nanaClosetRoom`: Nana's warm living room (z > -6.4) with a REAL open portal doorway at (x=0, z=-6.4)
//    opening directly into a breathtaking floating Sky Kingdom (floating islands, waterfalls, castles, clouds)!
// Floor y = 0, camera side is +z. Every texture is seeded & procedural.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export type ClosetLevel = "broom" | "cozy" | "arcade" | "penthouse";
export type ClosetHallwayParams = {
  inside: ClosetLevel;
  /** hide hallway front walls when camera is deep inside the room looking back */
  hallway?: boolean;
  /** dim flickering bulb inside broom closet (0..1) */
  bulbOn?: boolean;
};
export const CLOSET_HALLWAY_DEFAULTS: ClosetHallwayParams = {
  inside: "penthouse",
  hallway: true,
  bulbOn: true,
};

export type NanaClosetParams = {
  /** show the floating sky kingdom behind Nana's closet doorway */
  skyOpen?: boolean;
};
export const NANA_CLOSET_DEFAULTS: NanaClosetParams = { skyOpen: true };

/** animated turquoise pool water for the LEVEL 999 penthouse (wired by sets/index.ts) */
export const PENTHOUSE_POOL_WATER = {
  pos: [0, 0.42, -16.5],
  size: [15.4, 9.2],
  deep: "#1289c8",
  light: "#5ae0ff",
  line: "#ffffff",
  lineAmount: 0.32,
  foamAmount: 0.03,
  scale: 0.85,
  flow: 0.14,
};

// ------------------------------------------------------------------ shared material & geometry helpers
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.72, glow = 0.05, metalness = 0) =>
  std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  const t = toTexture(canvas, [rx, ry]);
  t.anisotropy = 8;
  return t;
};
const add = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  m: THREE.Material | THREE.Material[],
  x = 0,
  y = 0,
  z = 0,
  cast = false,
) => {
  const o = new THREE.Mesh(geo, m);
  o.position.set(x, y, z);
  o.castShadow = cast;
  o.receiveShadow = true;
  p.add(o);
  return o;
};
const box = (p: THREE.Object3D, m: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, cast = false) =>
  add(p, new THREE.BoxGeometry(w, h, d), m, x, y, z, cast);
const soft = (p: THREE.Object3D, m: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number, r = 0.1, cast = true) =>
  add(p, new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) / 2.05)), m, x, y, z, cast);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, cast = true, seg = 24) =>
  add(p, new THREE.CylinderGeometry(r0, r1, h, seg), m, x, y, z, cast);
const floorPlane = (p: THREE.Object3D, mat: THREE.Material, w: number, d: number, x = 0, y = 0, z = 0) => {
  const f = add(p, new THREE.PlaneGeometry(w, d), mat, x, y, z, false);
  f.rotation.x = -Math.PI / 2;
  return f;
};

// ------------------------------------------------------------------ procedural textures
const tileTex = (a: string, b: string, grout: string, n: number, seed: number, rx = 6, ry = 6) =>
  paint(1024, 1024, (g) => {
    const r = rng(seed), s = 1024 / n;
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) {
        g.fillStyle = (i + j) % 2 ? a : b;
        g.fillRect(i * s, j * s, s, s);
      }
    for (let i = 0; i < 7000; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.11)" : "rgba(40,30,20,0.08)";
      const d = 1 + r() * 4;
      g.fillRect(r() * 1024, r() * 1024, d, d);
    }
    g.strokeStyle = grout;
    g.lineWidth = 3;
    for (let i = 0; i <= n; i++) {
      g.strokeRect(i * s, 0, 1, 1024);
      g.strokeRect(0, i * s, 1024, 1);
    }
  }, rx, ry);

const woodTex = (base: string, grain: string, seed: number, rx = 3, ry = 3) =>
  paint(1024, 1024, (g) => {
    const r = rng(seed);
    g.fillStyle = base;
    g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 280; i++) {
      const y = r() * 1024, ph = r() * 6.28;
      g.strokeStyle = grain;
      g.globalAlpha = 0.14 + r() * 0.34;
      g.lineWidth = 1 + r() * 3.5;
      g.beginPath();
      for (let x = 0; x <= 1024; x += 64) {
        const yy = y + Math.sin(x * 0.008 + ph) * 9;
        if (x) g.lineTo(x, yy); else g.moveTo(x, yy);
      }
      g.stroke();
    }
    g.globalAlpha = 0.25;
    g.fillStyle = grain;
    for (let y = 0; y < 1024; y += 128) g.fillRect(0, y, 1024, 3);
    g.globalAlpha = 1;
  }, rx, ry);

const plasterTex = (base: string, stain: string, seed: number, rx = 2, ry = 2) =>
  paint(512, 512, (g) => {
    const r = rng(seed);
    g.fillStyle = base;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4500; i++) {
      g.fillStyle = r() < 0.45 ? stain : "rgba(255,255,255,0.06)";
      g.fillRect(r() * 512, r() * 512, 2 + r() * 8, 2 + r() * 8);
    }
    // subtle cracks
    g.strokeStyle = "rgba(40,34,28,0.22)";
    g.lineWidth = 1.5;
    for (let k = 0; k < 6; k++) {
      let x = r() * 512, y = r() * 512;
      g.beginPath(); g.moveTo(x, y);
      for (let s = 0; s < 5; s++) { x += (r() - 0.5) * 35; y += (r() - 0.5) * 35; g.lineTo(x, y); }
      g.stroke();
    }
  }, rx, ry);

const marbleTex = (base: string, vein: string, seed: number, rx = 5, ry = 5) =>
  paint(1024, 1024, (g) => {
    const r = rng(seed);
    g.fillStyle = base;
    g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = vein;
      g.globalAlpha = 0.08 + r() * 0.16;
      g.lineWidth = 1.5 + r() * 3.5;
      let x = r() * 1024, y = r() * 1024;
      g.beginPath(); g.moveTo(x, y);
      for (let s = 0; s < 5; s++) { x += (r() - 0.3) * 90; y += (r() - 0.5) * 70; g.lineTo(x, y); }
      g.stroke();
    }
    g.globalAlpha = 1;
    g.strokeStyle = "rgba(210,175,100,0.45)";
    g.lineWidth = 4;
    for (let i = 0; i <= 4; i++) { g.strokeRect(i * 256, 0, 1, 1024); g.strokeRect(0, i * 256, 1024, 1); }
  }, rx, ry);

const arcadeCarpetTex = () =>
  paint(512, 512, (g) => {
    const r = rng(404);
    g.fillStyle = "#16112b";
    g.fillRect(0, 0, 512, 512);
    const cols = ["#8a3ffc", "#ff4fd8", "#38e8ff", "#ffd23c"];
    for (let i = 0; i < 160; i++) {
      g.fillStyle = cols[i % cols.length];
      g.globalAlpha = 0.55;
      const x = r() * 512, y = r() * 512;
      if (i % 3 === 0) {
        g.beginPath(); g.arc(x, y, 3 + r() * 5, 0, 7); g.fill();
      } else if (i % 3 === 1) {
        g.save(); g.translate(x, y); g.rotate(r() * 6);
        g.fillRect(-10, -2, 20, 4);
        g.restore();
      } else {
        g.strokeStyle = cols[i % cols.length]; g.lineWidth = 2.5;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + 9, y + 6); g.lineTo(x + 18, y); g.stroke();
      }
    }
    g.globalAlpha = 1;
  }, 5, 5);

const damaskTex = (bg: string, motif: string, rx = 6, ry = 3) =>
  paint(512, 512, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 512, 512);
    g.fillStyle = motif;
    for (let j = 0; j < 4; j++)
      for (let i = 0; i < 4; i++) {
        const x = i * 128 + (j % 2) * 64, y = j * 128;
        for (const [dx, dy, a, b] of [[0, 0, 12, 32], [-18, 12, 16, 8], [18, 12, 16, 8], [0, -34, 7, 10], [0, 38, 14, 6]]) {
          g.beginPath(); g.ellipse(x + dx, y + dy, a, b, 0, 0, 7); g.fill();
        }
      }
  }, rx, ry);

const poster = (p: THREE.Object3D, lines: [string, number, string][], w: number, h: number, bg: string, x: number, y: number, z: number, frame = "#5a4632", rotY = 0) => {
  const grp = new THREE.Group(); grp.position.set(x, y, z); grp.rotation.y = rotY; p.add(grp);
  const tex = paint(Math.round(w * 110), Math.round(h * 110), (g) => {
    const W = g.canvas.width, H = g.canvas.height;
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    g.textAlign = "center"; g.textBaseline = "middle";
    const total = lines.reduce((n, l) => n + l[1] * 110 * 1.15, 0);
    let cy = H / 2 - total / 2;
    for (const [text, size, color] of lines) {
      let px = size * 110; g.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
      while (g.measureText(text).width > W * 0.88 && px > 8) g.font = `900 ${(px -= 3)}px "Arial Black", Arial, sans-serif`;
      g.fillStyle = color; g.fillText(text, W / 2, cy + size * 110 * 0.6); cy += size * 110 * 1.15;
    }
  });
  box(grp, flat(frame, 0.55), w + 0.24, h + 0.24, 0.12, 0, 0, -0.06);
  add(grp, new THREE.PlaneGeometry(w, h), std({ map: tex, roughness: 0.75, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.22 }), 0, 0, 0.02);
  return grp;
};

const pottedPlant = (p: THREE.Object3D, x: number, z: number, s = 1, potColor = "#c0603a", seed = 31) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); p.add(g);
  cyl(g, flat(potColor, 0.55, 0.08, potColor === "#f2c23c" ? 0.45 : 0), 0.78, 0.56, 1.35, 0, 0.68, 0);
  cyl(g, flat("#3e2a1e", 0.9), 0.7, 0.7, 0.1, 0, 1.32, 0, false);
  for (let i = 0; i < 20; i++) {
    const leaf = add(g, new THREE.SphereGeometry(0.48, 10, 8), flat(i % 2 ? "#3f9a48" : "#58b858", 0.68), (r() - 0.5) * 1.4, 1.7 + r() * 1.8, (r() - 0.5) * 1.4, true);
    leaf.scale.set(0.82, 0.44, 0.56); leaf.rotation.set(r() * 3, r() * 3, r() * 3);
  }
};

// ------------------------------------------------------------------ 1. SCHOOL HALLWAY (front side, z > 0) with REAL DOORWAY at (0, 0..8.4, 0)
const buildSchoolHallwayFront = (scene: THREE.Object3D) => {
  const r = rng(108);
  // Terrazzo hallway floor from z = 0 to z = 36
  floorPlane(scene, std({ map: tileTex("#e4dccb", "#cfc5b0", "#a69c88", 6, 88, 4, 6), roughness: 0.24, metalness: 0.05 }), 22, 36, 0, 0, 18);

  const wallMat = flat("#f5e6c4", 0.88, 0.08);
  const wainsMat = flat("#d9c294", 0.75, 0.06);
  const stripeMat = flat("#d96b27", 0.55, 0.1);
  const trimMat = flat("#faf4e6", 0.5, 0.1);
  const steelMat = flat("#d6dae4", 0.28, 0.08, 0.65);

  // Back wall at z = 0 with a REAL OPEN DOORWAY: x in [-1.9, 1.9], y in [0, 8.4]
  // Left wall section: x from -10.6 to -1.9 (width 8.7, center -6.25)
  // Right wall section: x from 1.9 to 10.6 (width 8.7, center +6.25)
  // Top wall header above door: x in [-1.9, 1.9], y from 8.4 to 16 (height 7.6, center y=12.2)
  const wallD = 0.55;
  for (const s of [-1, 1]) {
    box(scene, wallMat, 8.7, 16, wallD, s * 6.25, 8, -wallD / 2);
    box(scene, wainsMat, 8.7, 3.0, 0.12, s * 6.25, 1.5, 0.06);
    box(scene, trimMat, 8.7, 0.26, 0.18, s * 6.25, 3.08, 0.09);
    box(scene, stripeMat, 8.7, 0.42, 0.12, s * 6.25, 9.2, 0.06);
  }
  box(scene, wallMat, 3.84, 7.6, wallD, 0, 12.2, -wallD / 2);
  // Sturdy wooden broom-closet doorframe around the exact opening [-1.9..1.9, 0..8.4]
  const frameWood = std({ map: woodTex("#7c5333", "#4e301a", 121, 1, 2), roughness: 0.68 });
  box(scene, frameWood, 0.34, 8.6, 0.78, -2.05, 4.3, -0.15, true);
  box(scene, frameWood, 0.34, 8.6, 0.78, 2.05, 4.3, -0.15, true);
  box(scene, frameWood, 4.44, 0.36, 0.82, 0, 8.58, -0.15, true);
  // Metal kick-threshold on floor
  box(scene, steelMat, 3.9, 0.06, 0.65, 0, 0.03, -0.12);

  // Lockers flanking the closet door on the back wall (leaves space x in [-4.5, 4.5] clean for camera & sign)
  for (const s of [-1, 1]) {
    for (let k = 0; k < 3; k++) {
      const lx = s * (5.6 + k * 1.55);
      soft(scene, flat(k % 2 ? "#2b73b8" : "#2565a4", 0.38, 0.08, 0.25), 1.46, 7.5, 1.15, lx, 3.75, 0.58, 0.05, true);
      for (let v = 0; v < 3; v++) box(scene, flat("#163452"), 0.8, 0.08, 0.04, lx, 6.5 - v * 0.22, 1.17);
      box(scene, steelMat, 0.14, 0.52, 0.08, lx - s * 0.45, 3.9, 1.18);
    }
  }
  // School notice boards on the back wall above lockers
  poster(scene, [["EMPIRE HIGH", 0.55, "#ffffff"], ["GO KNIGHTS!", 0.38, "#ffd23c"]], 3.6, 2.2, "#2c4a8a", -7.2, 10.6, 0.12, "#d9a23c");
  poster(scene, [["BE KIND", 0.6, "#2c1d4c"], ["EVERY DAY!", 0.42, "#d95b27"]], 3.6, 2.2, "#ffe599", 7.2, 10.6, 0.12, "#5a4632");

  // Side walls + lockers running along +Z (z = 0 to 36)
  for (const s of [-1, 1]) {
    box(scene, wallMat, 0.5, 16, 36, s * 10.6, 8, 18);
    box(scene, wainsMat, 0.16, 3.0, 36, s * 10.3, 1.5, 18);
    box(scene, stripeMat, 0.18, 0.45, 36, s * 10.28, 9.2, 18);
    for (let i = 0; i < 20; i++) {
      const z = 2.6 + i * 1.58;
      if (i === 7 || i === 15) {
        // classroom door breaking locker row
        box(scene, frameWood, 0.3, 8.2, 2.8, s * 10.2, 4.1, z);
        box(scene, std({ color: "#bfe4ff", emissive: "#8ac8f0", emissiveIntensity: 0.4 }), 0.34, 1.8, 1.4, s * 10.18, 6.1, z);
        add(scene, new THREE.SphereGeometry(0.16, 10, 8), steelMat, s * 9.95, 3.9, z + 0.95);
        continue;
      }
      if (i === 8 || i === 16) continue;
      soft(scene, flat(i % 2 ? "#2f7fc4" : "#286cb0", 0.38, 0.08, 0.25), 1.0, 7.5, 1.48, s * 9.85, 3.75, z, 0.05, false);
      for (let v = 0; v < 3; v++) box(scene, flat("#163452"), 0.04, 0.08, 0.8, s * 9.33, 6.5 - v * 0.22, z);
      box(scene, steelMat, 0.08, 0.52, 0.14, s * 9.32, 3.9, z - 0.44);
      if (r() < 0.22) {
        const st = box(scene, flat(["#ffd23c", "#e2574c", "#48b06a"][Math.floor(r() * 3)], 0.55, 0.2), 0.03, 0.52, 0.52, s * 9.32, 5.0, z + 0.15);
        st.rotation.x = r() - 0.5;
      }
    }
  }
  // Ceiling + bright hallway LED light fixtures
  box(scene, flat("#ede7da", 0.9, 0.05), 22, 0.4, 36, 0, 15.8, 18);
  for (let i = 0; i < 4; i++) {
    const z = 4.5 + i * 8.5;
    box(scene, std({ color: "#ffffff", emissive: "#fff6e0", emissiveIntensity: 1.15 }), 5.2, 0.22, 0.9, 0, 14.3, z);
    for (const x of [-2.0, 2.0]) cyl(scene, steelMat, 0.05, 0.05, 1.5, x, 15.05, z, false, 6);
  }
  // Warm hallway PointLight near doorway so faces and door pop
  const hallLight = new THREE.PointLight("#fff3dc", 1.8, 28, 1.3);
  hallLight.position.set(0, 11.5, 6.5);
  scene.add(hallLight);
};

// ------------------------------------------------------------------ 2A. LEVEL 0: BROOM CLOSET (z in [-5.8, 0])
const buildBroomCloset = (scene: THREE.Object3D, bulbOn: boolean) => {
  const plaster = std({ map: plasterTex("#8c8376", "rgba(56,48,38,0.18)", 201, 2, 2), roughness: 0.94 });
  const boards = std({ map: woodTex("#685340", "#3a2b1e", 202, 2, 2), roughness: 0.88 });
  const shelfWood = flat("#7a5c42", 0.8, 0.04);

  floorPlane(scene, boards, 6.2, 6.2, 0, 0.01, -3.1);
  // Cramped narrow walls right behind the doorway
  box(scene, plaster, 6.4, 10, 0.4, 0, 5, -6.1); // back wall
  box(scene, plaster, 0.4, 10, 6.4, -3.1, 5, -3.1); // left wall
  box(scene, plaster, 0.4, 10, 6.4, 3.1, 5, -3.1); // right wall
  box(scene, flat("#6e675d", 0.95), 6.4, 0.4, 6.4, 0, 9.8, -3.1); // low cramped ceiling
  // Baseboards
  box(scene, flat("#4e3e30", 0.85), 6.0, 0.45, 0.12, 0, 0.22, -5.85);
  for (const s of [-1, 1]) box(scene, flat("#4e3e30", 0.85), 0.12, 0.45, 5.8, s * 2.86, 0.22, -3.1);

  // Dusty wooden shelves on left wall with buckets, spray bottles, rags, detergent boxes
  for (const sy of [4.2, 6.4]) {
    box(scene, shelfWood, 1.15, 0.16, 4.6, -2.35, sy, -3.3, true);
    for (const sz of [-5.0, -1.6]) box(scene, flat("#44403c", 0.6), 0.95, 0.12, 0.12, -2.38, sy - 0.14, sz);
  }
  // Yellow mop bucket on floor right corner
  cyl(scene, flat("#e6b82e", 0.45, 0.08), 0.72, 0.56, 1.15, 1.9, 0.58, -4.8, true, 20);
  cyl(scene, flat("#70a0b8", 0.2, 0.05), 0.64, 0.64, 0.06, 1.9, 0.92, -4.8, false, 18);
  // Spray bottles & detergent box on shelves
  cyl(scene, flat("#3fa8d8", 0.35, 0.1), 0.22, 0.26, 0.75, -2.35, 4.66, -4.4);
  cyl(scene, flat("#e85a4a", 0.35, 0.1), 0.2, 0.24, 0.68, -2.35, 4.62, -3.5);
  soft(scene, flat("#f2d04e", 0.55, 0.08), 0.65, 0.85, 0.42, -2.32, 4.7, -2.4, 0.04);
  soft(scene, flat("#d8cfc0", 0.85), 0.8, 0.45, 0.9, -2.35, 6.7, -4.2, 0.06); // folded rags
  soft(scene, flat("#8a6842", 0.8), 0.9, 0.75, 0.95, -2.3, 6.85, -2.5, 0.05); // cardboard box
  // Cardboard boxes stacked on floor back-left
  soft(scene, flat("#9c784c", 0.85), 1.35, 1.15, 1.2, -1.9, 0.58, -4.9, 0.05);
  soft(scene, flat("#b08858", 0.85), 1.05, 0.9, 0.95, -1.85, 1.6, -4.85, 0.05);
  // Spare broom leaning against right wall
  const broom = new THREE.Group(); broom.position.set(2.45, 0, -2.4); broom.rotation.z = 0.14; scene.add(broom);
  cyl(broom, flat("#a47240", 0.7), 0.07, 0.07, 4.4, 0, 2.2, 0);
  soft(broom, flat("#d8b664", 0.9), 0.95, 0.75, 0.22, 0, 0.38, 0, 0.05);

  // Subtle corner cobwebs (thin translucent pale lines, depthWrite false)
  const webMat = new THREE.MeshBasicMaterial({ color: "#e8e4dc", transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide });
  for (const s of [-1, 1]) {
    const w = add(scene, new THREE.CircleGeometry(1.4, 6, 0, Math.PI / 2), webMat, s * 2.82, 9.4, -5.82);
    w.rotation.z = s < 0 ? -Math.PI / 2 : Math.PI;
  }

  // Hanging bare lightbulb on a cord
  cyl(scene, flat("#242220", 0.8), 0.04, 0.04, 1.9, 0, 8.7, -3.1, false, 8);
  cyl(scene, flat("#3a3632", 0.5), 0.16, 0.12, 0.28, 0, 7.72, -3.1, false, 10);
  add(scene, new THREE.SphereGeometry(0.24, 14, 10),
    bulbOn ? std({ color: "#fff6cc", emissive: "#ffd670", emissiveIntensity: 1.5 }) : flat("#555048", 0.4),
    0, 7.45, -3.1);
  if (bulbOn) {
    const pt = new THREE.PointLight("#ffdfa0", 2.2, 14, 1.4);
    pt.position.set(0, 7.1, -2.6);
    scene.add(pt);
  }
};

// ------------------------------------------------------------------ 2B. LEVEL 1: COZY ROOM (z in [-16, 0])
const buildCozyRoom = (scene: THREE.Object3D) => {
  const floorWood = std({ map: woodTex("#c68e54", "#7e4f24", 301, 4, 4), roughness: 0.48 });
  const wallPaper = std({
    map: paint(512, 512, (g) => {
      g.fillStyle = "#f7ead2"; g.fillRect(0, 0, 512, 512);
      for (let x = 0; x < 512; x += 64) {
        g.fillStyle = "rgba(255,250,240,0.45)"; g.fillRect(x, 0, 26, 512);
        g.fillStyle = "rgba(180,140,95,0.11)"; g.fillRect(x + 30, 0, 3, 512);
      }
    }, 5, 2),
    roughness: 0.9,
  });
  const oak = std({ map: woodTex("#986234", "#5c3618", 302, 2, 1), roughness: 0.62 });
  const cream = flat("#fff8ec", 0.6, 0.08);
  const purple = flat("#5e2294", 0.65, 0.1);
  const gold = flat("#f6c43c", 0.32, 0.18, 0.5);

  floorPlane(scene, floorWood, 18, 17, 0, 0.01, -8.5);
  // Warm walls + wainscot + trim
  box(scene, wallPaper, 18, 13, 0.5, 0, 6.5, -16.2);
  box(scene, oak, 18, 2.8, 0.14, 0, 1.4, -15.9);
  box(scene, cream, 18, 0.22, 0.24, 0, 2.86, -15.86);
  for (const s of [-1, 1]) {
    box(scene, wallPaper, 0.5, 13, 17, s * 8.9, 6.5, -8.5);
    box(scene, oak, 0.14, 2.8, 17, s * 8.6, 1.4, -8.5);
    box(scene, cream, 0.24, 0.22, 17, s * 8.56, 2.86, -8.5);
  }
  box(scene, flat("#fbf3e4", 0.9, 0.06), 18, 0.4, 17, 0, 12.8, -8.5);

  // Plush circular rug (cream center, soft purple-gold ring)
  const rug1 = add(scene, new THREE.CylinderGeometry(4.4, 4.4, 0.07, 48), flat("#f5ead6", 0.92, 0.05), 0, 0.04, -8.8);
  rug1.receiveShadow = true;
  add(scene, new THREE.TorusGeometry(4.32, 0.14, 8, 48), purple, 0, 0.07, -8.8).rotation.x = Math.PI / 2;

  // Cozy plush sofa facing the doorway (at z = -12.6)
  const sofa = new THREE.Group(); sofa.position.set(0, 0, -12.6); scene.add(sofa);
  soft(sofa, flat("#6a329e", 0.82, 0.08), 6.8, 1.4, 2.9, 0, 0.85, 0, 0.35);
  soft(sofa, flat("#783cb0", 0.84, 0.08), 6.6, 2.4, 0.9, 0, 2.3, -1.1, 0.38);
  for (const s of [-1, 1]) soft(sofa, flat("#5d2a8c", 0.82, 0.08), 0.95, 1.9, 2.9, s * 3.1, 1.45, 0, 0.3);
  for (const [px, col] of [[-1.9, "#ffd24c"], [0, "#fff4e0"], [1.9, "#ffd24c"]] as const)
    soft(sofa, flat(col, 0.85, 0.12), 1.35, 1.1, 0.55, px, 2.1, -0.45, 0.25);

  // Giant plush beanbag on left side (brought closer for 9:16 framing)
  const bean = add(scene, new THREE.SphereGeometry(1.65, 22, 16), flat("#e89a3c", 0.88, 0.08), -4.1, 1.05, -9.2, true);
  bean.scale.set(1.05, 0.66, 1.0);

  // Low oak coffee table with a plate of warm chocolate-chip cookies + hot cocoa mug!
  const tbl = new THREE.Group(); tbl.position.set(0, 0, -8.4); scene.add(tbl);
  soft(tbl, oak, 3.6, 0.2, 2.1, 0, 1.35, 0, 0.08);
  for (const dx of [-1.45, 1.45]) for (const dz of [-0.75, 0.75]) cyl(tbl, oak, 0.11, 0.08, 1.3, dx, 0.65, dz, true, 10);
  // Plate + 5 cookies
  cyl(tbl, cream, 0.78, 0.64, 0.1, -0.35, 1.5, 0.05);
  for (const [cx, cz, cy] of [[-0.55, 0.12, 1.6], [-0.12, 0.15, 1.6], [-0.35, -0.18, 1.6], [-0.34, 0.04, 1.74]] as const) {
    cyl(tbl, flat("#d89644", 0.7, 0.1), 0.24, 0.24, 0.11, cx, cy, cz, true, 14);
    for (const [bx, bz] of [[0.07, 0.06], [-0.08, 0.04], [0.02, -0.09]] as const)
      add(tbl, new THREE.SphereGeometry(0.045, 6, 5), flat("#3c2010", 0.6), cx + bx, cy + 0.06, cz + bz);
  }
  // Cocoa mug
  cyl(tbl, flat("#5e2294", 0.35, 0.12), 0.24, 0.21, 0.46, 0.85, 1.68, -0.1);
  cyl(tbl, flat("#6e3a1c", 0.3), 0.2, 0.2, 0.05, 0.85, 1.88, -0.1, false);

  // Stocked wooden bookshelf on back-right (visible in 9:16 portrait!)
  const bk = new THREE.Group(); bk.position.set(4.8, 0, -14.8); bk.rotation.y = -0.35; scene.add(bk);
  soft(bk, oak, 3.8, 6.8, 1.15, 0, 3.4, 0, 0.06);
  const bCols = ["#d84242", "#3a7bd5", "#f2be38", "#48a85e", "#7838b8", "#e87e34"];
  for (let row = 0; row < 4; row++) {
    const sy = 1.0 + row * 1.5;
    box(bk, flat("#4a2d18", 0.8), 3.4, 0.14, 1.0, 0, sy, 0.1);
    for (let i = 0; i < 7; i++)
      soft(bk, flat(bCols[(row * 5 + i) % bCols.length], 0.55, 0.1), 0.34, 0.9 + (i % 3) * 0.15, 0.74, -1.35 + i * 0.45, sy + 0.55, 0.16, 0.03);
  }

  // Warm standing floor lamp on back-left (visible glowing fixture in 9:16!)
  cyl(scene, gold, 0.58, 0.68, 0.16, -4.4, 0.08, -13.8);
  cyl(scene, gold, 0.1, 0.1, 5.8, -4.4, 2.9, -13.8);
  cyl(scene, std({ color: "#fff2cc", emissive: "#ffd578", emissiveIntensity: 0.9, roughness: 0.5 }), 0.68, 1.12, 1.45, -4.4, 6.2, -13.8, false, 20);
  // Warm fairy lights string across back wall
  for (let i = 0; i < 11; i++) {
    const fx = -6.5 + i * 1.3;
    const fy = 9.4 - Math.sin((i / 10) * Math.PI) * 1.1;
    add(scene, new THREE.SphereGeometry(0.16, 10, 8), std({ color: "#fff8d8", emissive: "#ffda70", emissiveIntensity: 1.4 }), fx, fy, -15.7);
  }
  poster(scene, [["HOME", 0.55, "#5e2294"], ["SWEET CLOSET", 0.36, "#d97a27"]], 4.2, 2.6, "#fff8e8", 0, 7.2, -15.85, "#c89640");
  pottedPlant(scene, 5.8, -14.0, 1.15, "#c0603a", 307);

  const warm = new THREE.PointLight("#ffdca0", 2.8, 28, 1.2);
  warm.position.set(-1.5, 8.2, -9.5);
  scene.add(warm);
};

// ------------------------------------------------------------------ 2C. LEVEL 10: NEON ARCADE (z in [-22, 0])
const arcadeCabinet = (p: THREE.Object3D, x: number, z: number, rotY: number, bodyCol: string, screenCol: string, title: string) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; p.add(g);
  const body = flat(bodyCol, 0.42, 0.12, 0.15);
  const dark = flat("#161522", 0.5, 0.05);
  const neon = std({ color: screenCol, emissive: screenCol, emissiveIntensity: 1.25, roughness: 0.25 });
  soft(g, body, 2.3, 6.2, 2.2, 0, 3.1, 0, 0.1);
  // Control deck sticking out
  soft(g, dark, 2.35, 0.48, 1.15, 0, 2.85, 1.15, 0.06);
  // Joysticks & colorful buttons
  for (const sx of [-0.55, 0.45]) {
    cyl(g, flat("#d6dae2", 0.3, 0.1, 0.6), 0.05, 0.05, 0.35, sx, 3.22, 1.25, false, 8);
    add(g, new THREE.SphereGeometry(0.12, 10, 8), neon, sx, 3.42, 1.25);
  }
  for (const [bx, col] of [[0.0, "#ff4a6a"], [0.22, "#ffd23c"], [-0.15, "#38e8ff"], [0.85, "#5dff7a"]] as const)
    cyl(g, flat(col, 0.3, 0.6), 0.09, 0.09, 0.12, bx, 3.12, 1.45, false, 8);
  // Glowing retro pixel screen
  const scrTex = paint(256, 256, (c) => {
    c.fillStyle = "#0b0820"; c.fillRect(0, 0, 256, 256);
    c.strokeStyle = screenCol; c.lineWidth = 6; c.strokeRect(10, 10, 236, 236);
    c.fillStyle = screenCol; c.font = `900 38px "Arial Black", Arial`; c.textAlign = "center"; c.fillText(title, 128, 72);
    c.fillStyle = "#ffd23c";
    for (let i = 0; i < 6; i++) c.fillRect(42 + i * 32, 118 + (i % 2) * 18, 20, 20);
    c.fillStyle = "#ff4fd8"; c.fillRect(102, 190, 52, 16);
    c.fillStyle = "#ffffff"; c.font = `900 26px Arial`; c.fillText("PLAY!", 128, 234);
  });
  add(g, new THREE.PlaneGeometry(1.85, 1.75), std({ map: scrTex, emissive: "#ffffff", emissiveMap: scrTex, emissiveIntensity: 0.95, roughness: 0.2 }), 0, 4.35, 1.12);
  // Top marquee header
  box(g, neon, 2.15, 0.72, 0.14, 0, 5.75, 1.12);
  // Side neon strips
  for (const s of [-1, 1]) box(g, neon, 0.08, 5.9, 0.1, s * 1.16, 3.1, 1.08);
};

const buildArcadeRoom = (scene: THREE.Object3D) => {
  floorPlane(scene, std({ map: arcadeCarpetTex(), roughness: 0.78 }), 24, 24, 0, 0.01, -12);
  const darkWall = flat("#1a1333", 0.78, 0.08);
  const neonPurple = std({ color: "#b668ff", emissive: "#9b42ff", emissiveIntensity: 1.3 });
  const neonCyan = std({ color: "#5ef2ff", emissive: "#28d8ff", emissiveIntensity: 1.25 });
  const neonGold = std({ color: "#ffe066", emissive: "#ffb820", emissiveIntensity: 1.25 });
  const neonPink = std({ color: "#ff70dc", emissive: "#ff3ec8", emissiveIntensity: 1.25 });

  // Walls & dark ceiling
  box(scene, darkWall, 24, 15, 0.5, 0, 7.5, -22.2);
  for (const s of [-1, 1]) box(scene, darkWall, 0.5, 15, 24, s * 11.8, 7.5, -11.5);
  box(scene, flat("#120d26", 0.9), 24, 0.4, 24, 0, 14.8, -11.5);

  // Horizontal neon wall bands & ceiling light bars (no AO issues — solid emissive tubes!)
  for (const [y, m] of [[1.0, neonPurple], [8.8, neonCyan], [12.4, neonGold]] as const) {
    box(scene, m, 23.2, 0.16, 0.14, 0, y, -21.85);
    for (const s of [-1, 1]) box(scene, m, 0.14, 0.16, 22.8, s * 11.45, y, -11.4);
  }
  for (let i = 0; i < 4; i++) {
    const z = -4.5 - i * 4.8;
    box(scene, i % 2 ? neonCyan : neonPurple, 14, 0.18, 0.25, 0, 14.2, z);
  }

  // Big glowing ARCADE marquee on back wall
  poster(scene, [["LEVEL 10", 0.58, "#ffd23c"], ["ARCADE", 1.0, "#5ef2ff"]], 8.6, 3.1, "#1e1240", 0, 10.6, -21.8, "#b668ff");

  // 4 Hero Retro Arcade Cabinets arranged along back & angled sides so 9:16 portrait frames are PACKED with arcade machines!
  arcadeCabinet(scene, -4.6, -18.2, 0.22, "#6a22b8", "#5ef2ff", "SPACE");
  arcadeCabinet(scene, -1.7, -19.2, 0.06, "#c82864", "#ffd23c", "RACE");
  arcadeCabinet(scene, -8.8, -10.5, Math.PI / 2 - 0.15, "#2458b8", "#ff6ad8", "BLOX");
  arcadeCabinet(scene, -8.8, -14.2, Math.PI / 2 - 0.15, "#521179", "#5dff7a", "ES PRO");

  // Mini indoor basketball arcade machine on back-right (prominently visible in 9:16!)
  const hoop = new THREE.Group(); hoop.position.set(3.2, 0, -17.6); hoop.rotation.y = -0.18; scene.add(hoop);
  soft(hoop, flat("#221c3e", 0.45, 0.1), 4.6, 2.4, 5.2, 0, 1.2, 0, 0.1);
  // Sloped ball return ramp + side nets
  box(hoop, flat("#2f2754", 0.5), 4.2, 0.18, 4.8, 0, 2.45, 0.1).rotation.x = 0.16;
  for (const s of [-1, 1]) {
    box(hoop, neonPink, 0.14, 6.2, 0.14, s * 2.2, 5.2, -2.2);
    box(hoop, neonCyan, 0.12, 3.6, 0.12, s * 2.2, 4.1, 2.1);
  }
  // Glowing backboard + orange rim + 3 basketballs resting in rack
  soft(hoop, flat("#f4f6fc", 0.25, 0.25), 3.4, 2.3, 0.16, 0, 6.6, -2.15, 0.06);
  box(hoop, neonPink, 1.4, 1.0, 0.08, 0, 6.4, -2.04);
  add(hoop, new THREE.TorusGeometry(0.58, 0.08, 8, 24), flat("#ff5a22", 0.35, 0.4), 0, 5.85, -1.45).rotation.x = Math.PI / 2;
  for (const bx of [-1.1, 0, 1.1]) add(hoop, new THREE.SphereGeometry(0.38, 14, 10), flat("#e86c22", 0.55, 0.15), bx, 2.75, 1.65, true);

  // Sleek Milkshake Bar on right side (x = 8.4, z = -8.5)
  const bar = new THREE.Group(); bar.position.set(8.4, 0, -8.5); bar.rotation.y = -Math.PI / 2; scene.add(bar);
  soft(bar, flat("#2c1d52", 0.38, 0.15), 7.6, 2.9, 2.0, 0, 1.45, 0, 0.1);
  soft(bar, flat("#f6f2ff", 0.2, 0.18), 8.0, 0.24, 2.4, 0, 3.0, 0, 0.08);
  box(bar, neonPink, 7.7, 0.14, 0.12, 0, 2.75, 1.05);
  box(bar, neonCyan, 7.7, 0.14, 0.12, 0, 0.35, 1.05);
  // 3 arcade stools
  for (const sx of [-2.4, 0, 2.4]) {
    cyl(bar, flat("#d8dce8", 0.25, 0.1, 0.7), 0.1, 0.1, 1.9, sx, 0.95, 2.0);
    cyl(bar, flat("#ff4fd8", 0.4, 0.25), 0.55, 0.55, 0.32, sx, 2.0, 2.0);
  }
  poster(bar, [["MILKSHAKE BAR", 0.52, "#ff70dc"]], 5.2, 1.25, "#1a1034", 0, 7.4, -2.5, "#5ef2ff");

  // Bright front fill PointLights so Brian & Josh's faces ALWAYS glow nicely inside the neon arcade!
  const p1 = new THREE.PointLight("#fff2e6", 2.6, 32, 1.1); p1.position.set(0, 9.5, -6.5); scene.add(p1);
  const p2 = new THREE.PointLight("#c490ff", 1.8, 30, 1.2); p2.position.set(-4, 8.0, -14.0); scene.add(p2);
  const p3 = new THREE.PointLight("#60e8ff", 1.6, 28, 1.2); p3.position.set(5, 8.0, -14.0); scene.add(p3);
};

// ------------------------------------------------------------------ 2D. LEVEL 999: EMPIRE STUDIOS PURPLE-GOLD PENTHOUSE (z in [-34, 0])
const buildPenthouseRoom = (scene: THREE.Object3D) => {
  const marbleFloor = std({ map: marbleTex("#fbf6ec", "rgba(180,150,100,0.45)", 501, 6, 5), roughness: 0.18, metalness: 0.08 });
  const wallDamask = std({ map: damaskTex("#f7eedc", "rgba(196,158,92,0.28)", 6, 3), roughness: 0.85, emissive: "#fff8e8", emissiveIntensity: 0.06 });
  const royalPurple = flat("#521179", 0.55, 0.14);
  const velvetPurple = flat("#6c229e", 0.72, 0.12);
  const gold = flat("#f5c236", 0.26, 0.24, 0.62);
  const cream = flat("#fffaf0", 0.45, 0.12);

  // Polished marble floor + royal purple carpet runner leading from doorway to pool!
  floorPlane(scene, marbleFloor, 38, 35, 0, 0.01, -17.5);
  floorPlane(scene, royalPurple, 4.4, 11.2, 0, 0.03, -5.6);
  for (const s of [-1, 1]) floorPlane(scene, gold, 0.22, 11.2, s * 2.12, 0.04, -5.6);

  // Grand walls (far wall z = -33, side walls x = ±18.5, ceiling y = 20)
  box(scene, wallDamask, 38, 20, 0.6, 0, 10, -33.3);
  for (const s of [-1, 1]) {
    box(scene, wallDamask, 0.6, 20, 35, s * 18.6, 10, -17.0);
    box(scene, royalPurple, 0.2, 4.2, 35, s * 18.2, 2.1, -17.0);
    box(scene, gold, 0.28, 0.28, 35, s * 18.1, 4.3, -17.0);
  }
  box(scene, royalPurple, 38, 4.2, 0.2, 0, 2.1, -32.9);
  box(scene, gold, 38, 0.28, 0.28, 0, 4.3, -32.85);
  box(scene, cream, 38, 0.5, 35, 0, 20.1, -17.0);
  box(scene, gold, 38, 0.45, 0.6, 0, 19.6, -32.7);

  // Panoramic sunlit skyline windows on far wall framed in gold + purple drapes!
  const skyWinTex = paint(512, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, "#4ea0f0"); gr.addColorStop(0.65, "#bfe6ff"); gr.addColorStop(1, "#ffe6b8");
    g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
    g.fillStyle = "rgba(255,255,255,0.85)";
    for (const [cx, cy, rad] of [[110, 110, 42], [156, 102, 50], [204, 116, 36], [370, 140, 38], [412, 134, 46]]) {
      g.beginPath(); g.arc(cx, cy, rad, 0, 7); g.fill();
    }
    // distant sunny city towers silhouette
    g.fillStyle = "#8cb4d8";
    for (const [bx, bw, bh] of [[20, 55, 160], [85, 45, 210], [140, 62, 185], [220, 48, 230], [280, 68, 175], [360, 52, 205], [425, 60, 150]])
      g.fillRect(bx, 512 - bh, bw, bh);
  });
  for (const wx of [-10.5, 0, 10.5]) {
    add(scene, new THREE.PlaneGeometry(7.2, 11.4), std({ map: skyWinTex, emissive: "#ffffff", emissiveMap: skyWinTex, emissiveIntensity: 0.62, roughness: 0.2 }), wx, 11.4, -32.85);
    box(scene, gold, 7.6, 0.35, 0.3, wx, 17.2, -32.7);
    box(scene, gold, 7.6, 0.35, 0.3, wx, 5.6, -32.7);
    for (const s of [-1, 1]) {
      box(scene, gold, 0.28, 11.8, 0.3, wx + s * 3.7, 11.4, -32.7);
      // Purple velvet drapes flanking each window
      for (let k = 0; k < 3; k++) cyl(scene, velvetPurple, 0.32, 0.42, 12.2, wx + s * (3.7 + k * 0.4), 11.2, -32.3 + (k % 2) * 0.16, false, 10);
    }
  }

  // Golden Empire Studios "ES" crest medallion high on the far center column
  poster(scene, [["ES", 1.1, "#ffd23c"], ["LEVEL 999", 0.36, "#ffffff"]], 4.4, 3.2, "#521179", 0, 16.4, -32.5, "#f5c236");

  // White marble columns with golden capitals & purple-gold base trim framing the pool
  for (const x of [-11.5, 11.5])
    for (const z of [-9.5, -23.5]) {
      cyl(scene, cream, 0.72, 0.85, 18.8, x, 9.4, z, true, 20);
      box(scene, gold, 2.3, 0.75, 2.3, x, 0.38, z, true);
      box(scene, gold, 2.3, 0.85, 2.3, x, 19.1, z, true);
      add(scene, new THREE.TorusGeometry(0.86, 0.12, 8, 24), royalPurple, x, 2.4, z).rotation.x = Math.PI / 2;
    }

  // HUGE TURQUOISE INDOOR SWIMMING POOL centered at (0, 0, -16.5) — immediately visible RIGHT THROUGH THE DOOR!
  const [px, , pz] = PENTHOUSE_POOL_WATER.pos;
  // Pool inner blue basin floor so water glows bright turquoise
  floorPlane(scene, flat("#0c6ca8", 0.4, 0.25), 15.8, 9.6, px, 0.05, pz);
  // White marble & gold pool coping rim
  for (const [w, d, dx, dz] of [
    [17.4, 1.1, 0, -5.15],
    [17.4, 1.1, 0, 5.15],
    [1.1, 9.4, -8.15, 0],
    [1.1, 9.4, 8.15, 0],
  ] as const) {
    soft(scene, cream, w, 0.68, d, px + dx, 0.34, pz + dz, 0.14);
    box(scene, gold, w - 0.2, 0.08, d - 0.2, px + dx, 0.7, pz + dz);
  }
  // Chrome pool ladder on right edge
  for (const dz of [-0.7, 0.7])
    add(scene, new THREE.TorusGeometry(0.85, 0.09, 8, 20, Math.PI), flat("#e2e6f0", 0.2, 0.12, 0.78), px + 7.2, 0.68, pz + dz);
  // Decorative purple-gold pool beach ball floating gently in corner
  add(scene, new THREE.SphereGeometry(0.65, 16, 12), flat("#ffd23c", 0.35, 0.2), px - 5.2, 0.72, pz - 2.6, true);

  // GRAND GOLDEN CRYSTAL CHANDELIER hanging over the pool (positioned so it shimmers right through the open doorway!)
  const crystal = std({ color: "#fffaf0", emissive: "#ffe494", emissiveIntensity: 1.05, roughness: 0.15 });
  cyl(scene, gold, 0.1, 0.1, 8.8, 0, 15.8, -15.5, false, 10);
  for (const [rad, y, n] of [[3.6, 10.6, 16], [2.2, 11.8, 10], [1.1, 12.8, 6]] as const) {
    add(scene, new THREE.TorusGeometry(rad, 0.16, 8, 42), gold, 0, y, -15.5).rotation.x = Math.PI / 2;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const cx = Math.cos(a) * rad, cz = -15.5 + Math.sin(a) * rad;
      add(scene, new THREE.SphereGeometry(0.24, 10, 8), crystal, cx, y + 0.42, cz);
      const drop = add(scene, new THREE.OctahedronGeometry(0.22), crystal, cx, y - 0.56, cz);
      drop.scale.y = 1.9;
    }
  }

  // Luxury white & purple lounge sofa + marble pizza table on right foreground (x = 9.2, z = -6.2)
  const lounge = new THREE.Group(); lounge.position.set(11.8, 0, -6.4); lounge.rotation.y = -Math.PI / 2; scene.add(lounge);
  soft(lounge, cream, 7.0, 1.35, 2.8, 0, 0.78, 0, 0.32);
  soft(lounge, cream, 6.8, 2.3, 0.85, 0, 2.2, -1.05, 0.35);
  for (const s of [-1, 1]) soft(lounge, gold, 0.45, 1.65, 2.7, s * 3.5, 1.2, 0, 0.15);
  for (const px2 of [-2.0, 0, 2.0]) soft(lounge, velvetPurple, 1.3, 1.0, 0.5, px2, 2.05, -0.45, 0.22);
  // Marble coffee table at (x = 6.2, z = -6.4) — exact spot where the giant hot pizza pops in!
  soft(scene, gold, 3.6, 0.16, 2.4, 6.2, 1.5, -6.4, 0.06);
  soft(scene, cream, 3.4, 0.18, 2.2, 6.2, 1.62, -6.4, 0.06);
  for (const dx of [-1.4, 1.4]) for (const dz of [-0.85, 0.85]) cyl(scene, gold, 0.1, 0.1, 1.45, 6.2 + dx, 0.72, -6.4 + dz, true, 10);

  // Mini arcade cabinets on left foreground (so Kyle really sees "the pool AND the arcade"!)
  arcadeCabinet(scene, -13.6, -5.8, Math.PI / 2, "#521179", "#ffd23c", "VIP");
  arcadeCabinet(scene, -13.6, -9.2, Math.PI / 2, "#6c229e", "#5ef2ff", "EMPIRE");

  // Golden potted palms flanking the pool
  for (const [px3, pz3, sd] of [[-9.6, -12.0, 51], [9.6, -12.0, 52], [-9.6, -21.0, 53], [9.6, -21.0, 54]] as const)
    pottedPlant(scene, px3, pz3, 1.45, "#f2c23c", sd);

  // Rich warm golden penthouse lighting (plus purple accent shimmer)
  const g1 = new THREE.PointLight("#ffe8b0", 3.4, 48, 1.0); g1.position.set(0, 12.8, -14.0); scene.add(g1);
  const g2 = new THREE.PointLight("#fff5e0", 2.4, 38, 1.1); g2.position.set(5.5, 10.0, -5.5); scene.add(g2);
  const g3 = new THREE.PointLight("#b668ff", 1.5, 34, 1.2); g3.position.set(-8.0, 9.0, -10.0); scene.add(g3);
};

// ------------------------------------------------------------------ EXPORTED SET 1: `closetHallway`
export const buildClosetHallway = (scene: THREE.Object3D, p: ClosetHallwayParams) => {
  if (p.hallway !== false) buildSchoolHallwayFront(scene);
  if (p.inside === "broom") buildBroomCloset(scene, p.bulbOn !== false);
  else if (p.inside === "cozy") buildCozyRoom(scene);
  else if (p.inside === "arcade") buildArcadeRoom(scene);
  else buildPenthouseRoom(scene);
};

// ------------------------------------------------------------------ EXPORTED SET 2: `nanaClosetRoom`
// Nana's cozy living room (z > -6.4) with a REAL doorway at (0, 0..8.2, -6.4) opening into a Floating Sky Kingdom!
const skyIsland = (p: THREE.Object3D, x: number, y: number, z: number, rx: number, rz: number, h: number, castle: boolean, waterfall: boolean, seed: number) => {
  const r = rng(seed), g = new THREE.Group(); g.position.set(x, y, z); p.add(g);
  // Inverted rocky cone bottom
  const rock = add(g, new THREE.ConeGeometry(rx, h, 8), std({ color: "#8c7a66", roughness: 0.92, flatShading: true }), 0, -h / 2, 0);
  rock.rotation.x = Math.PI;
  rock.scale.set(1, 1, rz / rx);
  // Lush emerald grass cap
  const grass = add(g, new THREE.CylinderGeometry(rx * 1.04, rx * 0.96, 1.2, 16), flat("#54b84a", 0.82, 0.1), 0, 0.45, 0);
  grass.scale.set(1, 1, rz / rx);
  // Trees
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + r() * 0.5, d = rx * (0.45 + r() * 0.35);
    const tx = Math.cos(a) * d, tz = Math.sin(a) * d * (rz / rx);
    cyl(g, flat("#7a5232", 0.85), 0.22, 0.3, 1.8, tx, 1.8, tz, false, 8);
    add(g, new THREE.IcosahedronGeometry(1.0 + r() * 0.4, 1), flat(i % 2 ? "#3e9e44" : "#62cc52", 0.85, 0.12), tx, 3.2, tz);
  }
  if (castle) {
    const stone = flat("#fff8ea", 0.55, 0.18), gold = flat("#ffd23c", 0.28, 0.3, 0.55), roof = flat("#3a8ef0", 0.5, 0.18);
    box(g, stone, rx * 0.72, 4.6, rz * 0.6, 0, 3.2, 0);
    for (const sx of [-1, 1])
      for (const sz of [-1, 1]) {
        const tx = sx * rx * 0.38, tz = sz * rz * 0.32;
        cyl(g, stone, 0.75, 0.85, 6.2, tx, 4.0, tz, false, 12);
        add(g, new THREE.ConeGeometry(1.05, 2.4, 12), roof, tx, 8.2, tz);
        add(g, new THREE.SphereGeometry(0.24, 8, 6), gold, tx, 9.5, tz);
      }
    // Central grand golden spire
    cyl(g, stone, 1.15, 1.3, 7.6, 0, 4.8, 0, false, 14);
    add(g, new THREE.SphereGeometry(1.25, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), gold, 0, 8.6, 0);
    cyl(g, gold, 0.1, 0.1, 2.2, 0, 10.6, 0, false, 8);
  }
  if (waterfall) {
    const wf = std({ color: "#68e6ff", emissive: "#38c8ff", emissiveIntensity: 0.75, transparent: true, opacity: 0.82, depthWrite: false, roughness: 0.15 });
    box(g, wf, 2.2, 16, 0.35, 0, -7.2, rz * 0.88);
    // Waterfall mist cloud at bottom
    for (let i = 0; i < 6; i++)
      add(g, new THREE.SphereGeometry(1.1 + r() * 0.5, 10, 8), std({ color: "#ffffff", emissive: "#d8f4ff", emissiveIntensity: 0.5, transparent: true, opacity: 0.7, depthWrite: false }), (r() - 0.5) * 3.0, -14.5 + r() * 1.4, rz * 0.9 + (r() - 0.5) * 1.2);
  }
};

export const buildNanaClosetRoom = (scene: THREE.Object3D, p: NanaClosetParams) => {
  const floorWood = std({ map: woodTex("#ba8856", "#6c4422", 701, 3, 3), roughness: 0.55 });
  const wallTex = paint(512, 512, (g) => {
    g.fillStyle = "#e8cfb0"; g.fillRect(0, 0, 512, 512);
    for (let x = 0; x < 512; x += 64) {
      g.fillStyle = "rgba(255,248,234,0.45)"; g.fillRect(x, 0, 26, 512);
      g.fillStyle = "rgba(160,110,70,0.14)"; g.fillRect(x + 30, 0, 3, 512);
    }
  }, 6, 2);
  const wall = std({ map: wallTex, roughness: 0.92 });
  const wains = flat("#c49a74", 0.78);
  const trim = flat("#f8f0e0", 0.55, 0.08);
  const wallZ = -6.4;

  // Living room floor (z from -6.4 to +16) & cozy red-terracotta rug
  floorPlane(scene, floorWood, 34, 24, 0, 0, 5.6);
  const rug = add(scene, new THREE.CircleGeometry(1, 56), flat("#b8584a", 0.95, 0.04), 0, 0.02, 0.4);
  rug.rotation.x = -Math.PI / 2;
  rug.scale.set(6.4, 4.2, 1);

  // Back wall at z = -6.4 with a REAL OPEN DOORWAY at x in [-1.9, 1.9], y in [0, 8.2]
  for (const s of [-1, 1]) {
    box(scene, wall, 15.1, 16, 0.5, s * 9.45, 8, wallZ - 0.25);
    box(scene, wains, 15.1, 2.6, 0.12, s * 9.45, 1.3, wallZ + 0.06);
    box(scene, trim, 15.1, 0.22, 0.24, s * 9.45, 2.68, wallZ + 0.12);
  }
  box(scene, wall, 3.84, 7.8, 0.5, 0, 12.1, wallZ - 0.25);
  // Crisp white wooden closet door frame
  box(scene, trim, 0.34, 8.4, 0.74, -2.05, 4.2, wallZ - 0.1, true);
  box(scene, trim, 0.34, 8.4, 0.74, 2.05, 4.2, wallZ - 0.1, true);
  box(scene, trim, 4.44, 0.36, 0.78, 0, 8.38, wallZ - 0.1, true);

  // Side walls & ceiling of Nana's living room
  for (const s of [-1, 1]) {
    box(scene, wall, 0.5, 16, 26, s * 16.5, 8, 6.2);
    box(scene, wains, 0.14, 2.6, 26, s * 16.2, 1.3, 6.2);
  }
  box(scene, flat("#f5ecde", 0.9, 0.05), 34, 0.4, 25, 0, 15.8, 6.0);

  // Cozy living room furniture flanking the doorway (keeps x in [-4.5, 4.5] clear for Nana, Brian, Josh, Kyle!)
  // Sofa on left
  const sofa = new THREE.Group(); sofa.position.set(-8.6, 0, -2.2); sofa.rotation.y = 0.45; scene.add(sofa);
  soft(sofa, flat("#7a8a9c", 0.85), 6.2, 1.35, 2.7, 0, 0.8, 0, 0.3);
  soft(sofa, flat("#6e7e90", 0.85), 6.0, 2.3, 0.85, 0, 2.2, -1.0, 0.32);
  for (const s of [-1, 1]) soft(sofa, flat("#667688", 0.85), 0.85, 1.8, 2.7, s * 2.8, 1.4, 0, 0.25);
  // Warm reading lamp & framed Nana bus photo on walls!
  poster(scene, [["SCHOOL BUS #42", 0.34, "#4a2c14"], ["40 YEARS!", 0.44, "#c8402a"]], 3.6, 2.6, "#fff5d8", -6.4, 6.6, wallZ + 0.14, "#8a5a32");
  poster(scene, [["NANA'S", 0.48, "#7a2c44"], ["HOME", 0.56, "#d97a27"]], 3.4, 2.6, "#fff5e4", 6.4, 6.6, wallZ + 0.14, "#8a5a32");
  pottedPlant(scene, 7.8, -4.6, 1.25, "#c0603a", 708);
  // Warm side table + lamp on right
  cyl(scene, flat("#8a5832", 0.65), 1.0, 1.0, 0.18, 9.5, 2.2, -3.5);
  cyl(scene, flat("#8a5832", 0.65), 0.18, 0.28, 2.1, 9.5, 1.05, -3.5);
  cyl(scene, std({ color: "#fff2cc", emissive: "#ffd578", emissiveIntensity: 0.9 }), 0.55, 0.95, 1.2, 9.5, 3.2, -3.5);

  const roomLight = new THREE.PointLight("#ffe8c8", 2.0, 32, 1.2);
  roomLight.position.set(0, 11.0, 1.5);
  scene.add(roomLight);

  // ---- BEHIND NANA'S CLOSET DOOR (z < -6.4): FLOATING SKY KINGDOM (LEVEL 999,999)! ----
  if (p.skyOpen !== false) {
    // Bright sunlit sky dome/backdrop immediately behind the portal so you never see living room wall
    const skyBgTex = paint(512, 512, (g) => {
      const gr = g.createLinearGradient(0, 0, 0, 512);
      gr.addColorStop(0, "#2478e8"); gr.addColorStop(0.5, "#78c8ff"); gr.addColorStop(0.85, "#dff4ff"); gr.addColorStop(1, "#fff3cc");
      g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
      // Warm sun glow
      const sg = g.createRadialGradient(256, 160, 12, 256, 160, 140);
      sg.addColorStop(0, "rgba(255,250,210,0.95)"); sg.addColorStop(1, "rgba(255,240,180,0)");
      g.fillStyle = sg; g.fillRect(0, 0, 512, 512);
    });
    const skyBackMat = std({ map: skyBgTex, emissive: "#ffffff", emissiveMap: skyBgTex, emissiveIntensity: 0.85, roughness: 0.9, side: THREE.DoubleSide });
    add(scene, new THREE.PlaneGeometry(110, 68), skyBackMat, 0, 14, -56);
    for (const s of [-1, 1]) {
      const sideSky = add(scene, new THREE.PlaneGeometry(60, 68), skyBackMat, s * 46, 14, -30);
      sideSky.rotation.y = -s * Math.PI / 2;
    }

    // Golden cloud walkway extending right out from Nana's doorway into the sky!
    soft(scene, flat("#fff8e4", 0.55, 0.25), 4.2, 0.4, 8.0, 0, -0.15, -10.8, 0.16);
    for (const s of [-1, 1]) box(scene, flat("#ffd23c", 0.3, 0.35, 0.5), 0.2, 0.2, 8.0, s * 1.9, 0.12, -10.8);

    // Hero Floating Sky Islands with castles and cascading waterfalls!
    skyIsland(scene, 0, 2.2, -26, 7.2, 6.2, 8.5, true, true, 901);       // Main central Sky Castle Island!
    skyIsland(scene, -13.5, 5.4, -34, 5.2, 4.4, 6.5, true, true, 902);   // Left upper castle island
    skyIsland(scene, 14.0, 4.2, -32, 5.5, 4.8, 7.0, false, true, 903);   // Right waterfall garden island
    skyIsland(scene, -8.5, -1.5, -20, 3.4, 3.0, 4.5, false, false, 904); // Foreground left stepping island
    skyIsland(scene, 9.0, 0.2, -21, 3.6, 3.2, 4.8, false, true, 905);    // Foreground right island

    // Fluffy 3D clouds drifting below and around the islands
    const cloudMat = std({ color: "#ffffff", emissive: "#e8f4ff", emissiveIntensity: 0.42, roughness: 0.9 });
    const cr = rng(912);
    for (const [cx, cy, cz, cs] of [
      [-12, -3, -18, 1.4], [11, -2.5, -17, 1.3], [0, -5.5, -22, 1.8],
      [-20, 9, -40, 2.1], [21, 10, -42, 2.2], [-6, 13, -38, 1.6], [8, 12, -36, 1.7],
    ] as const) {
      const cg = new THREE.Group(); cg.position.set(cx, cy, cz); cg.scale.setScalar(cs); scene.add(cg);
      for (let i = 0; i < 6; i++)
        add(cg, new THREE.SphereGeometry(1.1 + cr() * 0.6, 12, 10), cloudMat, (i - 2.5) * 1.1, (cr() - 0.5) * 0.6, (cr() - 0.5) * 0.8);
    }

    // Golden celestial sun-light streaming from the sky kingdom through Nana's doorway!
    const skyLight = new THREE.PointLight("#ffe9a6", 3.5, 45, 1.0);
    skyLight.position.set(0, 8.5, -14.0);
    scene.add(skyLight);
  }
};
