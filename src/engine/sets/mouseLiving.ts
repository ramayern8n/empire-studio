// Empire Cinema set: warm sunlit living room for `funny-mouse-fan` (360-degree finished interior!).
// Built to Empire Cinema graphics standard: paired PBR travertine tiles, fine ribbed warm plaster walls,
// recessed sunlit window with linen drapes & potted monstera leaf shadows, plush oatmeal-beige sectional sofa
// with stitched cushions & brocade pillows, framed gallery wall, dark walnut display cabinet, warm table lamp,
// crown mouldings, high ceiling (y = 15.8) framing the hero ceiling fan, and finished rear media wall so
// 360-degree spinning fan close-ups look rich from every angle. Zero coplanar Z-fighting everywhere.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeFloorTilePbr, makeRibbedWallPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaPottedPlant } from "./cinemaProps";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const mesh = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material | THREE.Material[],
  x = 0,
  y = 0,
  z = 0,
  cast = true,
) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = true;
  p.add(m);
  return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.18) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 5, r), mat, x, y, z);

/** Warm woven oatmeal-beige upholstery linen PBR (albedo + bump + roughness) for the hero sectional sofa. */
const makeSofaLinenPbr = (baseHex = "#cbb89b", seed = 612) => {
  const r = rng(seed);
  const { canvas: cA, ctx: gA } = makeCanvas(512, 512);
  const { canvas: cB, ctx: gB } = makeCanvas(512, 512);
  gA.fillStyle = baseHex;
  gA.fillRect(0, 0, 512, 512);
  gB.fillStyle = "#808080";
  gB.fillRect(0, 0, 512, 512);
  // Subtle organic woven crosshatch slubs
  for (let y = 0; y < 512; y += 4) {
    const v = (r() - 0.5) * 14;
    gA.fillStyle = v > 0 ? `rgba(255,248,236,${0.04 + r() * 0.05})` : `rgba(60,44,28,${0.04 + r() * 0.05})`;
    gA.fillRect(0, y, 512, 2);
    gB.fillStyle = v > 0 ? "#9c9c9c" : "#646464";
    gB.fillRect(0, y, 512, 2);
  }
  for (let x = 0; x < 512; x += 4) {
    const v = (r() - 0.5) * 14;
    gA.fillStyle = v > 0 ? `rgba(255,248,236,${0.03 + r() * 0.04})` : `rgba(55,40,26,${0.04 + r() * 0.05})`;
    gA.fillRect(x, 0, 2, 512);
    gB.fillStyle = v > 0 ? "#969696" : "#6a6a6a";
    gB.fillRect(x, 0, 2, 512);
  }
  // Subtle velvety mottling
  for (let i = 0; i < 60; i++) {
    const x = r() * 512, y = r() * 512, rad = 28 + r() * 55;
    const gr = gA.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, r() < 0.5 ? "rgba(255,250,240,0.06)" : "rgba(72,52,32,0.06)");
    gr.addColorStop(1, "rgba(0,0,0,0)");
    gA.fillStyle = gr;
    gA.beginPath(); gA.arc(x, y, rad, 0, Math.PI * 2); gA.fill();
  }
  const map = toTexture(cA, [3, 3]);
  const bumpMap = toTexture(cB, [3, 3]);
  return { map, bumpMap };
};

/** Stylish botanical & landscape artwork paintings for the gallery wall frames. */
const makeFrameArtTex = (variant: number) => {
  const { canvas, ctx: g } = makeCanvas(256, 320);
  const palettes = [
    ["#e8efe8", "#5f8c68", "#355c42", "#d89c54"],
    ["#f4ece2", "#c87856", "#8c4a32", "#4e6b58"],
    ["#e6eef5", "#4c7ba0", "#2d4c68", "#e8b86d"],
    ["#f2ebe4", "#7a528c", "#d88a68", "#4d6d54"],
    ["#ede9dc", "#a86842", "#52785c", "#e4c278"],
    ["#ebe6ee", "#5a4a78", "#c47c64", "#86a88c"],
  ];
  const [bg, c1, c2, c3] = palettes[variant % palettes.length];
  g.fillStyle = bg;
  g.fillRect(0, 0, 256, 320);
  // Soft painterly sky/horizon or botanical silhouette
  if (variant % 2 === 0) {
    // Stylized hills + golden sun
    g.fillStyle = c3;
    g.beginPath(); g.arc(178, 86, 34, 0, Math.PI * 2); g.fill();
    g.fillStyle = c1;
    g.beginPath(); g.moveTo(0, 210); g.quadraticCurveTo(85, 140, 170, 195); g.quadraticCurveTo(220, 220, 256, 175); g.lineTo(256, 320); g.lineTo(0, 320); g.closePath(); g.fill();
    g.fillStyle = c2;
    g.beginPath(); g.moveTo(0, 245); g.quadraticCurveTo(115, 190, 256, 240); g.lineTo(256, 320); g.lineTo(0, 320); g.closePath(); g.fill();
  } else {
    // Minimalist terracotta vase + botanical stems
    g.fillStyle = c3;
    g.beginPath(); g.ellipse(128, 232, 46, 56, 0, 0, Math.PI * 2); g.fill();
    g.fillRect(108, 165, 40, 32);
    g.strokeStyle = c2; g.lineWidth = 6; g.lineCap = "round";
    for (const [tx, ty] of [[78, 82], [128, 56], [180, 92]]) {
      g.beginPath(); g.moveTo(128, 172); g.quadraticCurveTo(128 + (tx - 128) * 0.4, 124, tx, ty); g.stroke();
      g.fillStyle = c1;
      g.beginPath(); g.ellipse(tx, ty, 22, 11, (tx - 128) * 0.012, 0, Math.PI * 2); g.fill();
    }
  }
  return toTexture(canvas);
};

/** Sunlit outdoor garden bokeh seen through the recessed living-room window. */
const makeOutdoorViewTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  const sky = g.createLinearGradient(0, 0, 0, 512);
  sky.addColorStop(0, "#68a8d8");
  sky.addColorStop(0.58, "#a2d0e6");
  sky.addColorStop(1, "#7ca88c");
  g.fillStyle = sky;
  g.fillRect(0, 0, 512, 512);
  const r = rng(707);
  for (let i = 0; i < 22; i++) {
    const x = r() * 512, y = 260 + r() * 250, rad = 42 + r() * 72;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, i % 3 === 0 ? "rgba(255,244,205,0.34)" : "rgba(116,172,110,0.32)");
    gr.addColorStop(1, "rgba(100,150,110,0)");
    g.fillStyle = gr;
    g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
  }
  const sheen = g.createLinearGradient(0, 0, 512, 512);
  sheen.addColorStop(0, "rgba(255,252,240,0.28)");
  sheen.addColorStop(0.5, "rgba(255,255,255,0.03)");
  sheen.addColorStop(1, "rgba(255,244,218,0.18)");
  g.fillStyle = sheen;
  g.fillRect(0, 0, 512, 512);
  return toTexture(canvas);
};

/** Throw pillow brocade/woven pattern texture. */
const makePillowTex = (bg: string, accent: string, seed: number) => {
  const { canvas, ctx: g } = makeCanvas(256, 256);
  const r = rng(seed);
  g.fillStyle = bg;
  g.fillRect(0, 0, 256, 256);
  g.strokeStyle = accent;
  g.lineWidth = 8;
  g.strokeRect(20, 20, 216, 216);
  g.lineWidth = 3;
  g.strokeRect(36, 36, 184, 184);
  g.fillStyle = accent;
  g.globalAlpha = 0.35;
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    g.beginPath();
    g.ellipse(128 + Math.cos(a) * 34, 128 + Math.sin(a) * 34, 18, 9, a, 0, Math.PI * 2);
    g.fill();
  }
  g.globalAlpha = 1;
  for (let i = 0; i < 1600; i++) {
    g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.07)";
    g.fillRect(r() * 256, r() * 256, 2, 2);
  }
  return toTexture(canvas);
};

export type MouseLivingParams = {
  sofa?: boolean;
  lamps?: boolean;
};

export const MOUSE_LIVING_DEFAULTS: MouseLivingParams = {
  sofa: true,
  lamps: true,
};

export const buildMouseLiving = (scene: THREE.Object3D, p: MouseLivingParams = MOUSE_LIVING_DEFAULTS) => {
  const backZ = -6.5;
  const frontZ = 20.5;
  const leftX = -12.8;
  const rightX = 12.8;
  const ceilY = 15.8;

  // 1. Travertine ceramic tile floor with real bevelled grout PBR & soft satin sheen (matches viral clip!)
  const fl = makeFloorTilePbr(408, 7, 7);
  const floorMat = phys({
    map: fl.map,
    bumpMap: fl.bumpMap,
    bumpScale: 0.048,
    roughnessMap: fl.roughnessMap,
    roughness: 0.72,
    clearcoat: 0.24,
    clearcoatRoughness: 0.32,
  });
  mesh(scene, new THREE.PlaneGeometry(28, 30), floorMat, 0, 0, 7, false).rotation.x = -Math.PI / 2;

  // 2. Warm sand-cream ribbed plaster walls (360-degree enclosure so spinning fan close-ups never see empty void!)
  const wp = makeRibbedWallPbr(412, 8, 4);
  const wallMat = phys({
    map: wp.map,
    bumpMap: wp.bumpMap,
    bumpScale: 0.028,
    roughnessMap: wp.roughnessMap,
    color: "#f4ead8",
    roughness: 0.86,
  });
  const ceilMat = phys({ color: "#faf3e6", roughness: 0.9 });

  mesh(scene, new THREE.PlaneGeometry(26, ceilY), wallMat, 0, ceilY / 2, backZ, false);
  const fw = mesh(scene, new THREE.PlaneGeometry(26, ceilY), wallMat, 0, ceilY / 2, frontZ, false);
  fw.rotation.y = Math.PI;
  const lw = mesh(scene, new THREE.PlaneGeometry(28, ceilY), wallMat, leftX, ceilY / 2, 7, false);
  lw.rotation.y = Math.PI / 2;
  const rw = mesh(scene, new THREE.PlaneGeometry(28, ceilY), wallMat, rightX, ceilY / 2, 7, false);
  rw.rotation.y = -Math.PI / 2;
  const ceil = mesh(scene, new THREE.PlaneGeometry(28, 30), ceilMat, 0, ceilY, 7, false);
  ceil.rotation.x = Math.PI / 2;

  // Crisp satin-white baseboards & crown mouldings on all 4 walls (offset inward cleanly, zero corner z-fighting)
  const trimMat = phys({ color: "#f6f0e4", roughness: 0.36, clearcoat: 0.14 });
  box(scene, trimMat, 25.2, 0.56, 0.18, 0, 0.28, backZ + 0.09, false);
  box(scene, trimMat, 25.2, 0.56, 0.18, 0, 0.28, frontZ - 0.09, false);
  box(scene, trimMat, 0.18, 0.56, 26.6, leftX + 0.09, 0.28, 7, false);
  box(scene, trimMat, 0.18, 0.56, 26.6, rightX - 0.09, 0.28, 7, false);

  // Sculpted two-step crown moulding at ceiling (looks great in upward fan shots!)
  box(scene, trimMat, 25.2, 0.42, 0.28, 0, ceilY - 0.21, backZ + 0.14, false);
  box(scene, trimMat, 25.2, 0.42, 0.28, 0, ceilY - 0.21, frontZ - 0.14, false);
  box(scene, trimMat, 0.28, 0.42, 26.4, leftX + 0.14, ceilY - 0.21, 7, false);
  box(scene, trimMat, 0.28, 0.42, 26.4, rightX - 0.14, ceilY - 0.21, 7, false);

  // Subtle ceiling beam trim framing the center ceiling fan medallion
  const beamMat = phys({ color: "#eee5d6", roughness: 0.58 });
  for (const bz of [-1.2, 7.6]) {
    box(scene, beamMat, 25.2, 0.32, 0.48, 0, ceilY - 0.16, bz, false);
  }

  // Dark walnut wood PBR & brushed brass PBR (shared by cabinet, frames, end table, TV console)
  const walPbr = makeWoodPlankPbr("#4c2e1c", 422, 2, 2, 5);
  const walnutMat = phys({
    map: walPbr.map,
    bumpMap: walPbr.bumpMap,
    bumpScale: 0.025,
    roughnessMap: walPbr.roughnessMap,
    roughness: 0.46,
    clearcoat: 0.26,
    clearcoatRoughness: 0.3,
  });
  const oakPbr = makeWoodPlankPbr("#a87544", 429, 2, 2, 4);
  const oakMat = phys({
    map: oakPbr.map,
    bumpMap: oakPbr.bumpMap,
    bumpScale: 0.024,
    roughness: 0.44,
    clearcoat: 0.22,
  });
  const brassMat = phys({ color: "#c9a052", roughness: 0.28, metalness: 0.82 });

  // 3. Hero Plush Beige Sectional Sofa (seat surface y = 1.65, backrest top y = 3.85!)
  if (p.sofa !== false) {
    const lPbr = makeSofaLinenPbr("#cdb89b", 612);
    const sofaMat = phys({
      map: lPbr.map,
      bumpMap: lPbr.bumpMap,
      bumpScale: 0.032,
      roughness: 0.86,
      sheen: 0.36,
      sheenRoughness: 0.78,
      sheenColor: new THREE.Color("#e8dbc6"),
    });
    const sofaDark = phys({
      map: lPbr.map,
      bumpMap: lPbr.bumpMap,
      bumpScale: 0.03,
      color: "#b8a286",
      roughness: 0.9,
      sheen: 0.25,
      sheenColor: new THREE.Color("#d9cab4"),
    });

    const sz = -3.6;
    // Tapered walnut block legs
    for (const lx of [-5.8, -2.0, 2.0, 5.8]) {
      for (const lz of [sz - 1.55, sz + 1.55]) {
        soft(scene, walnutMat, 0.28, 0.38, 0.28, lx, 0.19, lz, 0.04);
      }
    }
    // Lower upholstered base frame
    soft(scene, sofaDark, 12.6, 0.68, 3.65, 0, 0.72, sz, 0.14);
    // 3 plush deep seat cushions (top surface at y = 1.65 -> Brian & Maya sit cleanly on top!)
    for (const cx of [-3.95, 0.0, 3.95]) {
      soft(scene, sofaMat, 3.82, 0.68, 3.15, cx, 1.32, sz + 0.26, 0.24);
    }
    // Sturdy wide upholstered back frame (top flat-ish perch at y = 3.85 so Maya can crouch/stand on top!)
    soft(scene, sofaDark, 12.6, 2.82, 0.92, 0, 2.44, sz - 1.46, 0.22);
    // 3 plump leaning backrest cushions tucked in front of the back frame
    for (const cx of [-3.95, 0.0, 3.95]) {
      const bc = soft(scene, sofaMat, 3.74, 1.98, 0.76, cx, 2.55, sz - 0.88, 0.28);
      bc.rotation.x = -0.11;
    }
    // Wide sculpted armrests on both ends
    for (const s of [-1, 1]) {
      soft(scene, sofaDark, 0.92, 2.15, 3.7, s * 6.52, 1.48, sz, 0.24);
      soft(scene, sofaMat, 0.98, 0.42, 3.62, s * 6.52, 2.56, sz + 0.04, 0.18);
    }

    // L-shaped chaise return on the far right (x = 5.4..8.8, z = -1.6..2.2 — echoes real clip's sectional!)
    for (const [lx, lz] of [[5.6, 2.0], [8.5, 2.0], [8.5, -1.6]]) {
      soft(scene, walnutMat, 0.28, 0.38, 0.28, lx, 0.19, lz, 0.04);
    }
    soft(scene, sofaDark, 3.6, 0.68, 4.1, 7.05, 0.72, 0.28, 0.14);
    soft(scene, sofaMat, 3.38, 0.68, 3.85, 6.95, 1.32, 0.32, 0.24);
    soft(scene, sofaDark, 0.88, 2.5, 4.2, 8.72, 1.65, 0.25, 0.22);

    // 4 decorative accent throw pillows tucked cleanly at the ends (leaving center clear for Brian & Maya!)
    const pilSage = phys({ map: makePillowTex("#5e7460", "#d8c8a2", 630), roughness: 0.86, sheen: 0.4 });
    const pilTerra = phys({ map: makePillowTex("#b56445", "#eed6ae", 631), roughness: 0.86, sheen: 0.4 });
    const pilGold = phys({ map: makePillowTex("#c4974c", "#f5ebd6", 632), roughness: 0.86, sheen: 0.4 });

    const pL1 = soft(scene, pilSage, 1.35, 1.35, 0.44, -5.35, 2.32, sz - 0.18, 0.2);
    pL1.rotation.set(-0.16, 0.48, 0.12);
    const pL2 = soft(scene, pilTerra, 1.15, 1.15, 0.38, -4.55, 2.22, sz + 0.04, 0.18);
    pL2.rotation.set(-0.12, 0.32, -0.08);
    const pR1 = soft(scene, pilTerra, 1.35, 1.35, 0.44, 5.45, 2.32, sz - 0.18, 0.2);
    pR1.rotation.set(-0.16, -0.45, -0.1);
    const pR2 = soft(scene, pilGold, 1.2, 1.2, 0.4, 7.75, 2.25, 0.45, 0.18);
    pR2.rotation.set(0.08, -1.25, 0.14);
  }

  // 4. Gallery Photo Wall on the back-right (matching real clip + reference video!)
  // Cleanly stepped in Z (frame at backZ+0.09, mat at backZ+0.13, art at backZ+0.16 -> zero Z-fighting!)
  const matBoard = phys({ color: "#faf6ee", roughness: 0.78 });
  const frames: [number, number, number, number, number][] = [
    [2.55, 8.65, 1.48, 1.88, 0],
    [4.45, 9.05, 1.65, 1.32, 1],
    [6.45, 8.55, 1.48, 1.88, 2],
    [2.75, 6.45, 1.52, 1.52, 3],
    [4.65, 6.75, 1.48, 1.88, 4],
    [6.65, 6.35, 1.55, 1.38, 5],
  ];
  for (const [fx, fy, fw, fh, idx] of frames) {
    soft(scene, walnutMat, fw + 0.22, fh + 0.22, 0.14, fx, fy, backZ + 0.08, 0.03);
    box(scene, matBoard, fw, fh, 0.04, fx, fy, backZ + 0.14, false);
    const artMat = phys({ map: makeFrameArtTex(idx), roughness: 0.42, clearcoat: 0.35 });
    mesh(scene, new THREE.PlaneGeometry(fw - 0.28, fh - 0.28), artMat, fx, fy, backZ + 0.175, false);
  }

  // 5. Back-left Dark Walnut Display China Cabinet (direct echo of real clip's dark wood cabinet!)
  const cabX = -9.6, cabZ = -5.2;
  soft(scene, walnutMat, 3.6, 3.2, 1.9, cabX, 1.6, cabZ, 0.08);
  soft(scene, walnutMat, 3.78, 0.18, 2.08, cabX, 3.24, cabZ, 0.05);
  // Lower cabinet recessed doors + brass knobs
  for (const dx of [-0.85, 0.85]) {
    soft(scene, walnutMat, 1.45, 2.35, 0.1, cabX + dx, 1.65, cabZ + 0.96, 0.03);
    mesh(scene, new THREE.SphereGeometry(0.08, 12, 10), brassMat, cabX + dx * 0.25, 1.85, cabZ + 1.06);
  }
  // Upper glass display hutch
  soft(scene, walnutMat, 3.4, 4.9, 1.45, cabX, 5.75, cabZ - 0.18, 0.07);
  // Crown cap on cabinet
  soft(scene, walnutMat, 3.72, 0.26, 1.72, cabX, 8.28, cabZ - 0.16, 0.06);
  // Warm interior shelf display behind mullioned glass
  const cabGlow = phys({ color: "#ffe7c2", emissive: "#ffd59a", emissiveIntensity: 0.25, roughness: 0.85 });
  box(scene, cabGlow, 2.9, 4.2, 0.1, cabX, 5.75, cabZ + 0.45, false);
  // Decorative bowls & books inside hutch
  const ceramBlue = phys({ color: "#4e7c96", roughness: 0.24, clearcoat: 0.65 });
  const ceramCream = phys({ color: "#eee3d0", roughness: 0.28, clearcoat: 0.55 });
  for (const sy of [4.55, 5.9, 7.15]) {
    box(scene, walnutMat, 3.0, 0.1, 0.42, cabX, sy, cabZ + 0.32, false);
  }
  mesh(scene, new THREE.CylinderGeometry(0.28, 0.18, 0.52, 18), ceramBlue, cabX - 0.72, 4.86, cabZ + 0.36);
  mesh(scene, new THREE.CylinderGeometry(0.22, 0.24, 0.46, 18), ceramCream, cabX + 0.62, 6.18, cabZ + 0.36);
  // Crisp walnut mullions framing glass front (at z = cabZ + 0.56, cleanly in front of interior)
  for (const mx of [-1.45, 0.0, 1.45]) {
    box(scene, walnutMat, 0.14, 4.4, 0.1, cabX + mx, 5.75, cabZ + 0.58, false);
  }
  for (const my of [3.62, 5.75, 7.88]) {
    box(scene, walnutMat, 3.05, 0.14, 0.1, cabX, my, cabZ + 0.58, false);
  }

  // 6. Honey-Oak Side Table + Warm Glowing Linen Table Lamp (left of sofa)
  const stX = -8.35, stZ = -2.35;
  soft(scene, oakMat, 2.1, 0.16, 2.1, stX, 2.25, stZ, 0.04);
  soft(scene, oakMat, 1.85, 0.1, 1.85, stX, 0.62, stZ, 0.03);
  for (const [dx, dz] of [[-0.84, -0.84], [0.84, -0.84], [-0.84, 0.84], [0.84, 0.84]]) {
    soft(scene, oakMat, 0.16, 2.2, 0.16, stX + dx, 1.12, stZ + dz, 0.03);
  }
  if (p.lamps !== false) {
    // Turned ceramic lamp base + warm glowing linen shade
    const lampBase = phys({ color: "#d8cbb8", roughness: 0.32, clearcoat: 0.48 });
    mesh(scene, new THREE.CylinderGeometry(0.28, 0.38, 0.95, 22), lampBase, stX, 2.8, stZ);
    mesh(scene, new THREE.CylinderGeometry(0.06, 0.06, 0.42, 12), brassMat, stX, 3.45, stZ);
    const shadeMat = phys({
      color: "#fff4df",
      emissive: "#ffda9e",
      emissiveIntensity: 0.52,
      roughness: 0.78,
      side: THREE.DoubleSide,
    });
    mesh(scene, new THREE.CylinderGeometry(0.46, 0.72, 0.98, 26, 1, true), shadeMat, stX, 3.92, stZ);
    const lampGlow = new THREE.PointLight("#ffd69c", 5.5, 16, 1.8);
    lampGlow.position.set(stX, 3.85, stZ);
    scene.add(lampGlow);
  }

  // 7. Recessed Sunlit Left Window with Linen Drapes & Sculpted Potted Plants (casts crisp leaf shadows!)
  const winZ = 2.6, winY = 6.9, winW = 6.2, winH = 6.8;
  const viewTex = makeOutdoorViewTex();
  const winGlass = mesh(
    scene,
    new THREE.PlaneGeometry(winW, winH),
    phys({
      map: viewTex,
      emissive: "#ffffff",
      emissiveMap: viewTex,
      emissiveIntensity: 0.46,
      roughness: 0.12,
      metalness: 0.06,
      clearcoat: 0.82,
    }),
    leftX + 0.06,
    winY,
    winZ,
    false,
  );
  winGlass.rotation.y = Math.PI / 2;
  // Deep architectural window casing + muntin bars
  for (const [dz, dy, d, h] of [
    [0, winH / 2 + 0.22, winW + 0.92, 0.44],
    [0, -winH / 2 - 0.22, winW + 0.96, 0.44],
    [-winW / 2 - 0.22, 0, 0.44, winH + 0.44],
    [winW / 2 + 0.22, 0, 0.44, winH + 0.44],
  ]) {
    soft(scene, trimMat, 0.42, h, d, leftX + 0.2, winY + dy, winZ + dz, 0.04);
  }
  box(scene, trimMat, 0.16, 0.14, winW, leftX + 0.14, winY, winZ, false);
  box(scene, trimMat, 0.16, winH, 0.14, leftX + 0.14, winY, winZ, false);

  // Soft oatmeal linen curtains framing window + brass curtain rod
  const drapeMat = phys({ color: "#ece3d4", roughness: 0.88, sheen: 0.35, sheenColor: new THREE.Color("#fff9ee") });
  mesh(scene, new THREE.CylinderGeometry(0.06, 0.06, winW + 2.6, 12), brassMat, leftX + 0.56, winY + winH / 2 + 0.72, winZ).rotation.x = Math.PI / 2;
  for (const sz of [-1, 1]) {
    for (let fold = 0; fold < 4; fold++) {
      const fz = winZ + sz * (winW / 2 + 0.52) + (fold - 1.5) * 0.26;
      mesh(scene, new THREE.CylinderGeometry(0.18, 0.22, winY + winH / 2 + 0.65, 14), drapeMat, leftX + 0.54 + (fold % 2) * 0.08, (winY + winH / 2 + 0.65) / 2, fz);
    }
  }

  // Sculpted terracotta potted tropical plants (zero Z-fighting via addCinemaPottedPlant!)
  addCinemaPottedPlant(scene, -10.8, 0, -0.4, 1.35, 311);
  addCinemaPottedPlant(scene, 10.2, 0, -4.4, 1.42, 319);

  // 8. Right-wall decorative arched wall mirror + console + warm sconce (rich midground/360° background!)
  const rConZ = 4.2;
  soft(scene, oakMat, 1.8, 2.4, 4.6, rightX - 1.0, 1.2, rConZ, 0.07);
  const mirrorMat = phys({ color: "#dce6ee", roughness: 0.08, metalness: 0.88, clearcoat: 0.9 });
  mesh(scene, new THREE.CylinderGeometry(1.45, 1.45, 0.1, 28), brassMat, rightX - 0.1, 5.4, rConZ).rotation.z = Math.PI / 2;
  mesh(scene, new THREE.CylinderGeometry(1.32, 1.32, 0.14, 28), mirrorMat, rightX - 0.12, 5.4, rConZ).rotation.z = Math.PI / 2;

  // 9. Rear media wall (frontZ = 20.5) so 360-degree spinning fan close-ups see a real cozy TV console & warm lamp!
  soft(scene, walnutMat, 8.8, 2.0, 2.0, 0, 1.0, frontZ - 1.1, 0.08);
  const tvFrame = phys({ color: "#1a1c22", roughness: 0.35, metalness: 0.25 });
  const tvGlass = phys({ color: "#222936", roughness: 0.12, clearcoat: 0.9 });
  soft(scene, tvFrame, 6.8, 3.8, 0.18, 0, 5.4, frontZ - 0.18, 0.04);
  mesh(scene, new THREE.PlaneGeometry(6.4, 3.45), tvGlass, 0, 5.4, frontZ - 0.29, false).rotation.y = Math.PI;
  // Warm standing floor lamp beside the TV console (creates gorgeous glowing bokeh streak during 360° fan spin!)
  mesh(scene, new THREE.CylinderGeometry(0.42, 0.46, 0.14, 20), brassMat, 6.2, 0.07, frontZ - 1.6);
  mesh(scene, new THREE.CylinderGeometry(0.06, 0.06, 6.8, 12), brassMat, 6.2, 3.45, frontZ - 1.6);
  const floorShade = phys({
    color: "#fff2d8",
    emissive: "#ffd596",
    emissiveIntensity: 0.58,
    roughness: 0.78,
    side: THREE.DoubleSide,
  });
  mesh(scene, new THREE.CylinderGeometry(0.55, 0.85, 1.25, 24, 1, true), floorShade, 6.2, 7.1, frontZ - 1.6);
  addCinemaPottedPlant(scene, -6.4, 0, frontZ - 1.8, 1.45, 327);

  // Subtle warm floor bounce so faces & the little mouse stay rich without washing out AgX shadows
  const fill = new THREE.PointLight("#ffdfb8", 2.4, 20, 1.9);
  fill.position.set(-2.5, 3.4, 6.2);
  scene.add(fill);
};
