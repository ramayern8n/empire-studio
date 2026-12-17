// Empire Cinema set: sunlit luxury modern kitchen for `funny-egg-catch` (360-degree finished interior).
// Built to Empire Cinema graphics standard: paired PBR honey-oak plank floor, Calacatta veined marble countertops,
// fluted alabaster kitchen island with embossed Empire Studios (ES) gold/purple emblem on the front face,
// optional jagged smash-hole state (`broken: true`) on the left island face (x = 4.0) with real recessed cavity depth,
// recessed tall garden windows on the left wall looking onto a 3D sunlit garden (`addCinemaTree`, `addCinemaBush`),
// indoor potted plants throwing leafy shadows, sleek matte-black & brass chimney range hood, espresso machine,
// ceramic fruit bowl (`openEnded: true`), warm overhead pendant lamps (high & clear of portrait shots),
// and ZERO coplanar Z-fighting everywhere.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeGrassPbr, makePlasterPbr, makeRibbedWallPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaBush, addCinemaFence, addCinemaPottedPlant, addCinemaTree } from "./cinemaProps";

export type EggKitchenParams = {
  /** When true, the left face of the hero island (x = 4.0) has a deep jagged impact hole & floor plaster debris */
  broken?: boolean;
};

export const EGG_KITCHEN_DEFAULTS: EggKitchenParams = { broken: false };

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
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.08, cast = true) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 4, r), mat, x, y, z, cast);

/** Calacatta white/cream luxury marble with warm grey & subtle gold mineral veins (paired albedo + roughness). */
const makeMarblePbr = (seed = 711, rx = 2, ry = 2) => {
  const r = rng(seed);
  const { canvas: cA, ctx: gA } = makeCanvas(512, 512);
  const { canvas: cR, ctx: gR } = makeCanvas(512, 512);
  gA.fillStyle = "#f4f0e8";
  gA.fillRect(0, 0, 512, 512);
  gR.fillStyle = "#262626"; // smooth polished stone
  gR.fillRect(0, 0, 512, 512);

  // Soft cloudy mineral depth
  for (let i = 0; i < 45; i++) {
    const x = r() * 512, y = r() * 512, rad = 40 + r() * 90;
    const gr = gA.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, r() < 0.6 ? "rgba(182,175,164,0.12)" : "rgba(255,252,246,0.18)");
    gr.addColorStop(1, "rgba(0,0,0,0)");
    gA.fillStyle = gr;
    gA.beginPath(); gA.arc(x, y, rad, 0, Math.PI * 2); gA.fill();
  }
  // Organic branching Calacatta grey & champagne-gold veins
  for (let v = 0; v < 14; v++) {
    let x = r() * 512, y = r() * 512;
    const gold = v % 4 === 0;
    gA.strokeStyle = gold ? "rgba(198,166,112,0.28)" : "rgba(136,132,126,0.34)";
    gA.lineWidth = gold ? 1.8 : 2.2 + r() * 2.8;
    gA.lineCap = "round";
    gA.beginPath(); gA.moveTo(x, y);
    gR.strokeStyle = "#484848"; gR.lineWidth = gA.lineWidth + 1;
    gR.beginPath(); gR.moveTo(x, y);
    const dir = (r() - 0.5) * 0.7;
    for (let s = 0; s < 14; s++) {
      x += 22 + r() * 24;
      y += dir * 24 + (r() - 0.5) * 28;
      gA.lineTo(x, y);
      gR.lineTo(x, y);
    }
    gA.stroke(); gR.stroke();
  }
  return {
    map: toTexture(cA, [rx, ry]),
    roughnessMap: toTexture(cR, [rx, ry]),
  };
};

/** Subtle warm cream subway / herringbone ceramic tile backsplash PBR. */
const makeBacksplashPbr = (seed = 719, rx = 4, ry = 1.6) => {
  const r = rng(seed);
  const { canvas: cA, ctx: gA } = makeCanvas(512, 256);
  const { canvas: cB, ctx: gB } = makeCanvas(512, 256);
  gA.fillStyle = "#d8d1c4"; gA.fillRect(0, 0, 512, 256);
  gB.fillStyle = "#363636"; gB.fillRect(0, 0, 512, 256);
  const rows = 8, cols = 8, th = 256 / rows, tw = 512 / cols;
  for (let row = 0; row < rows; row++) {
    const off = (row % 2) * (tw * 0.5);
    for (let col = -1; col <= cols; col++) {
      const tx = col * tw + off, ty = row * th;
      const shade = 236 + Math.floor((r() - 0.5) * 14);
      gA.fillStyle = `rgb(${shade},${shade - 4},${shade - 10})`;
      gA.fillRect(tx + 2, ty + 2, tw - 4, th - 4);
      gB.fillStyle = "#c8c8c8";
      gB.fillRect(tx + 2, ty + 2, tw - 4, th - 4);
    }
  }
  return {
    map: toTexture(cA, [rx, ry]),
    bumpMap: toTexture(cB, [rx, ry]),
  };
};

/** Embossed Empire Studios (ES) gold & royal-purple architectural crest emblem for the kitchen island front! */
const makeEsMedallionTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  const cx = 256, cy = 256;
  // Deep royal purple velvet medallion background
  const bg = g.createRadialGradient(cx - 40, cy - 50, 20, cx, cy, 240);
  bg.addColorStop(0, "#6e1ca2");
  bg.addColorStop(0.65, "#4c1072");
  bg.addColorStop(1, "#2f0848");
  g.fillStyle = bg;
  g.beginPath(); g.arc(cx, cy, 242, 0, Math.PI * 2); g.fill();

  // Concentric brushed-gold outer & inner architectural rings
  const goldGrad = g.createLinearGradient(40, 40, 470, 470);
  goldGrad.addColorStop(0, "#ffe488");
  goldGrad.addColorStop(0.45, "#f4b218");
  goldGrad.addColorStop(0.75, "#c9830a");
  goldGrad.addColorStop(1, "#ffdf78");
  g.strokeStyle = goldGrad;
  g.lineWidth = 22;
  g.beginPath(); g.arc(cx, cy, 224, 0, Math.PI * 2); g.stroke();
  g.lineWidth = 5;
  g.beginPath(); g.arc(cx, cy, 194, 0, Math.PI * 2); g.stroke();

  // Bold iconic "ES" monogram with embossed shadow
  g.font = "900 205px Impact, 'Arial Black', sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillStyle = "rgba(22,4,36,0.55)";
  g.fillText("ES", cx + 8, cy + 14);
  g.lineWidth = 14;
  g.strokeStyle = "#6c3f02";
  g.strokeText("ES", cx, cy + 6);
  g.fillStyle = goldGrad;
  g.fillText("ES", cx, cy + 6);

  // Subtle top & bottom tiny diamond stars
  for (const sy of [92, 424]) {
    g.fillStyle = "#ffe280";
    g.beginPath();
    g.moveTo(cx, sy - 14); g.lineTo(cx + 11, sy); g.lineTo(cx, sy + 14); g.lineTo(cx - 11, sy); g.closePath();
    g.fill();
  }
  return toTexture(canvas);
};

/** Stylish kitchen wall art texture (minimalist culinary herb & citrus print). */
const makeKitchenArtTex = (variant: number) => {
  const { canvas, ctx: g } = makeCanvas(256, 320);
  g.fillStyle = variant === 0 ? "#f4efe4" : "#ede8de";
  g.fillRect(0, 0, 256, 320);
  g.strokeStyle = "#c8b89c"; g.lineWidth = 4;
  g.strokeRect(18, 18, 220, 284);
  if (variant === 0) {
    // Stylized golden citrus / lemons on leafy branch
    g.strokeStyle = "#486846"; g.lineWidth = 6; g.lineCap = "round";
    g.beginPath(); g.moveTo(46, 256); g.quadraticCurveTo(124, 174, 198, 72); g.stroke();
    for (const [lx, ly, ang] of [[92, 198, -0.7], [156, 134, 0.5], [134, 102, -0.4], [176, 182, 0.8]]) {
      g.fillStyle = "#5c8456";
      g.beginPath(); g.ellipse(lx, ly, 26, 12, ang, 0, Math.PI * 2); g.fill();
    }
    for (const [cx, cy, r] of [[106, 142, 28], [164, 182, 24]]) {
      g.fillStyle = "#ebb438";
      g.beginPath(); g.ellipse(cx, cy, r, r * 0.82, -0.3, 0, Math.PI * 2); g.fill();
    }
  } else {
    // Minimalist ceramic coffee pitcher & cup
    g.fillStyle = "#4f6d7a";
    g.beginPath(); g.roundRect(78, 138, 96, 114, 18); g.fill();
    g.fillStyle = "#c8824c";
    g.beginPath(); g.arc(126, 98, 26, 0, Math.PI * 2); g.fill();
  }
  return toTexture(canvas);
};

export const buildEggKitchen = (scene: THREE.Scene, params: EggKitchenParams = EGG_KITCHEN_DEFAULTS) => {
  const broken = Boolean(params.broken);
  const root = new THREE.Group();
  scene.add(root);

  // ---- PBR Materials ----
  const oakPbr = makeWoodPlankPbr("#d8b688", 412, 8, 8, 14);
  const floorMat = phys({
    map: oakPbr.map, bumpMap: oakPbr.bumpMap, bumpScale: 0.025,
    roughnessMap: oakPbr.roughnessMap, roughness: 0.42, clearcoat: 0.14, clearcoatRoughness: 0.34,
  });
  const wallPbr = makePlasterPbr("#f2ece2", 414, 4, 2);
  const wallMat = phys({ map: wallPbr.map, bumpMap: wallPbr.bumpMap, bumpScale: 0.015, roughness: 0.88 });
  const accentWallPbr = makeRibbedWallPbr(416, 4, 2);
  const accentWallMat = phys({ map: accentWallPbr.map, bumpMap: accentWallPbr.bumpMap, bumpScale: 0.025, roughness: 0.84 });
  const cabMat = phys({ color: "#f6f3ec", roughness: 0.46, clearcoat: 0.12, clearcoatRoughness: 0.38 });
  const cabPanelMat = phys({ color: "#ece7dc", roughness: 0.52 });
  const warmOakPbr = makeWoodPlankPbr("#9c724c", 422, 2, 2, 6);
  const oakTrimMat = phys({ map: warmOakPbr.map, bumpMap: warmOakPbr.bumpMap, bumpScale: 0.02, roughness: 0.58 });
  const marble = makeMarblePbr(711, 2, 1.4);
  const marbleMat = phys({
    map: marble.map, roughnessMap: marble.roughnessMap,
    roughness: 0.22, clearcoat: 0.55, clearcoatRoughness: 0.16,
  });
  const splash = makeBacksplashPbr(719, 4.5, 1.4);
  const splashMat = phys({ map: splash.map, bumpMap: splash.bumpMap, bumpScale: 0.025, roughness: 0.32, clearcoat: 0.3 });
  const brassMat = phys({ color: "#d8ae56", roughness: 0.26, metalness: 0.86 });
  const matteBlackMat = phys({ color: "#1c1f24", roughness: 0.44, metalness: 0.32 });
  const chromeMat = phys({ color: "#d2d8e0", roughness: 0.18, metalness: 0.90 });
  const glassMat = phys({ color: "#dceef8", roughness: 0.08, transmission: 0.72, transparent: true, opacity: 0.32, ior: 1.45 });
  const whiteTrimMat = phys({ color: "#f6f3ed", roughness: 0.52 });
  const curtainMat = phys({ color: "#ede6da", roughness: 0.88, sheen: 0.18, sheenColor: new THREE.Color("#f5efe4") });

  // ---- Room Shell (360-degree enclosed, zero gaps) ----
  // Floor at y = 0 (thickness below y = 0)
  box(root, floorMat, 40, 0.4, 34, 0, -0.2, 0, false);
  // Ceiling at y = 14.2
  box(root, wallMat, 40, 0.4, 34, 0, 14.4, 0, false);
  // Subtle oak ceiling beams for architectural richness
  for (const bx of [-10, -2, 6, 14]) {
    box(root, oakTrimMat, 0.48, 0.42, 30, bx, 14.0, 0, false);
  }
  // Recessed warm ceiling downlights (clear of portrait shots)
  const ledMat = phys({ color: "#fff8e8", emissive: "#ffe9b8", emissiveIntensity: 1.4, roughness: 0.2 });
  for (const [lx, lz] of [[-6, -4], [2, -4], [10, -4], [-6, 4], [4, 4], [11, 4]]) {
    mesh(root, new THREE.CylinderGeometry(0.32, 0.32, 0.06, 20), matteBlackMat, lx, 14.17, lz, false);
    mesh(root, new THREE.CylinderGeometry(0.24, 0.24, 0.05, 18), ledMat, lx, 14.14, lz, false);
  }

  // Back wall (z = -9.6)
  box(root, wallMat, 36, 14.6, 0.6, 0, 7.2, -9.9, false);
  // Right wall (x = 17.5)
  box(root, accentWallMat, 0.6, 14.6, 30, 17.8, 7.2, 2, false);
  // Front wall behind camera (z = 16.0)
  box(root, wallMat, 36, 14.6, 0.6, 0, 7.2, 16.3, false);

  // Baseboard & crown mouldings (offset 0.04 from walls -> zero Z-fighting!)
  box(root, whiteTrimMat, 35.4, 0.48, 0.14, 0, 0.24, -9.53, false);
  box(root, whiteTrimMat, 35.4, 0.42, 0.18, 0, 13.98, -9.51, false);
  box(root, whiteTrimMat, 0.14, 0.48, 26, 17.43, 0.24, 3, false);

  // ---- Left Wall (x = -16.8): Tall Recessed Sunlit Garden Windows! ----
  // Solid piers around two tall architectural garden windows (z = -6.2..+0.4 and z = +1.4..+7.6)
  box(root, wallMat, 0.8, 14.6, 3.8, -17.2, 7.2, -8.1, false); // back pier
  box(root, wallMat, 0.8, 14.6, 1.0, -17.2, 7.2, 0.9, false);  // center mullion pier
  box(root, wallMat, 0.8, 14.6, 8.8, -17.2, 7.2, 12.0, false); // front pier
  box(root, wallMat, 0.8, 1.1, 14.0, -17.2, 0.55, 0.7, false); // low sill wall
  box(root, wallMat, 0.8, 2.8, 14.0, -17.2, 12.8, 0.7, false); // header above windows

  // Deep window reveals, mullions, sills & thin glass
  for (const [z0, z1] of [[-6.2, 0.4], [1.4, 7.6]] as const) {
    const zc = (z0 + z1) / 2, zw = z1 - z0;
    // White sill ledge
    box(root, whiteTrimMat, 1.12, 0.16, zw + 0.36, -17.08, 1.12, zc, true);
    // Outer window frame (4 distinct non-overlapping bars)
    box(root, matteBlackMat, 0.28, 0.16, zw, -17.15, 1.24, zc, false);
    box(root, matteBlackMat, 0.28, 0.16, zw, -17.15, 11.32, zc, false);
    box(root, matteBlackMat, 0.28, 9.92, 0.16, -17.15, 6.28, z0 + 0.08, false);
    box(root, matteBlackMat, 0.28, 9.92, 0.16, -17.15, 6.28, z1 - 0.08, false);
    // Grid mullions casting crisp architectural shadows onto the wood floor!
    box(root, matteBlackMat, 0.16, 9.92, 0.10, -17.15, 6.28, zc, true);
    for (const my of [4.4, 7.8]) {
      box(root, matteBlackMat, 0.16, 0.10, zw - 0.22, -17.15, my, zc, true);
    }
    // Thin reflective glass pane (recessed behind mullions, zero overlap)
    box(root, glassMat, 0.03, 9.8, zw - 0.28, -17.26, 6.28, zc, false);
  }
  // Soft pleated linen drapes framing the far edges of the window wall
  for (const dz of [-6.45, 7.95]) {
    for (let i = 0; i < 4; i++) {
      const m = mesh(root, new THREE.CylinderGeometry(0.18, 0.22, 11.4, 12), curtainMat, -16.48 + (i % 2) * 0.06, 6.0, dz + (dz < 0 ? -i * 0.24 : i * 0.24), true);
      m.scale.set(0.65, 1, 1);
    }
  }
  // Curtain rod
  mesh(root, new THREE.CylinderGeometry(0.055, 0.055, 16.4, 14), matteBlackMat, -16.45, 11.78, 0.7, false).rotation.x = Math.PI / 2;

  // ---- Outdoor 3D Sunlit Garden outside the Left Windows (x = -34..-18) ----
  const grassPbr = makeGrassPbr(733, 5, 5);
  const grassMat = phys({ map: grassPbr.map, bumpMap: grassPbr.bumpMap, bumpScale: 0.04, roughness: 0.92 });
  box(root, grassMat, 22, 0.3, 36, -28.5, -0.35, 1, false);
  // Crisp sunlit garden fence & sculpted Cinema trees & bushes outside!
  addCinemaFence(root, -27.5, -12, -27.5, 14, 3.6, "#8a6846", 741);
  addCinemaTree(root, -23.2, -4.8, 1.15, 745);
  addCinemaTree(root, -24.5, 4.6, 1.25, 749);
  addCinemaTree(root, -21.8, 9.8, 0.95, 753);
  addCinemaBush(root, -20.2, -1.6, 1.1, 757);
  addCinemaBush(root, -20.6, 2.8, 1.0, 761);
  addCinemaBush(root, -21.2, -7.2, 1.2, 765);

  // Indoor potted Empire Cinema plants near the window & back corner
  addCinemaPottedPlant(root, -15.2, 0, -7.2, 1.35, 771);
  addCinemaPottedPlant(root, -15.3, 0, 7.4, 1.15, 773);
  addCinemaPottedPlant(root, 14.2, 0, -7.8, 1.25, 775);

  // ---- Back Kitchen Run (z = -9.6..-7.1) ----
  // Lower cabinet run from x = -4.0 to x = +12.6
  box(root, cabMat, 16.6, 2.74, 2.35, 4.3, 1.37, -8.38, true);
  // Recessed dark toe-kick at base
  box(root, matteBlackMat, 16.5, 0.24, 0.14, 4.3, 0.12, -7.26, false);
  // Individual cabinet doors with shaker frames & brass handles (offset cleanly at z = -7.17)
  for (let i = 0; i < 8; i++) {
    const cx = -3.0 + i * 2.04;
    soft(root, cabPanelMat, 1.88, 2.22, 0.08, cx, 1.48, -7.17, 0.02, false);
    // Brass bar handle
    box(root, brassMat, 0.06, 0.42, 0.08, cx + (i % 2 ? -0.68 : 0.68), 2.10, -7.08, false);
  }
  // Calacatta marble back countertop (y = 2.74..2.92)
  soft(root, marbleMat, 16.9, 0.18, 2.52, 4.3, 2.83, -8.32, 0.03, true);
  // Subway tile backsplash (y = 2.92..6.45, z = -9.53 -> 0.07 clearance from back wall)
  box(root, splashMat, 16.6, 3.50, 0.08, 4.3, 4.68, -9.53, false);

  // Sleek built-in induction cooktop centered at x = 6.4, z = -8.25 (sits 0.03 above marble -> zero Z-fighting!)
  soft(root, matteBlackMat, 2.8, 0.05, 1.7, 6.4, 2.945, -8.25, 0.015, false);
  for (const [bx, bz, br] of [[5.65, -8.55, 0.34], [7.15, -8.55, 0.38], [5.75, -7.85, 0.28], [7.10, -7.88, 0.30]]) {
    mesh(root, new THREE.RingGeometry(br - 0.03, br, 28), phys({ color: "#58606c", roughness: 0.4 }), bx, 2.974, bz, false).rotation.x = -Math.PI / 2;
  }

  // Hero Matte-Black & Brass Chimney Range Hood centered directly behind Marcus at x = 6.4!
  box(root, matteBlackMat, 1.42, 7.6, 1.15, 6.4, 10.6, -8.98, true); // vertical chimney shaft
  // Trapezoidal canopy hood (y = 6.2..7.0)
  const canopy = mesh(root, new THREE.CylinderGeometry(0.95, 2.15, 0.85, 4), matteBlackMat, 6.4, 6.62, -8.55, true);
  canopy.rotation.y = Math.PI / 4;
  canopy.scale.set(1.18, 1, 0.82);
  // Crisp horizontal lip + brushed brass trim strip along the hood edge
  soft(root, matteBlackMat, 3.32, 0.24, 2.02, 6.4, 6.16, -8.52, 0.04, true);
  box(root, brassMat, 3.36, 0.055, 0.06, 6.4, 6.12, -7.49, false);

  // Upper wall cabinets flanking the chimney hood (x = -3.8..4.0 and x = 8.8..12.6)
  for (const [x0, x1, doors] of [[-3.8, 4.0, 4], [8.8, 12.6, 2]] as const) {
    const w = x1 - x0, xc = (x0 + x1) / 2;
    box(root, cabMat, w, 3.6, 1.35, xc, 8.35, -8.88, true);
    const dw = (w - 0.24) / doors;
    for (let i = 0; i < doors; i++) {
      const dx = x0 + 0.12 + (i + 0.5) * dw;
      soft(root, cabPanelMat, dw - 0.10, 3.36, 0.07, dx, 8.35, -8.17, 0.02, false);
      box(root, brassMat, 0.05, 0.44, 0.07, dx + (i % 2 ? -dw * 0.34 : dw * 0.34), 7.25, -8.09, false);
    }
  }

  // Luxury tall double-door matte-ivory & brass refrigerator on the back-left (x = -6.8, z = -8.15)
  soft(root, cabMat, 3.3, 7.9, 2.6, -6.8, 3.95, -8.25, 0.08, true);
  for (const sx of [-1, 1]) {
    soft(root, cabPanelMat, 1.54, 4.9, 0.10, -6.8 + sx * 0.81, 5.32, -6.92, 0.03, false);
    soft(root, cabPanelMat, 1.54, 2.6, 0.10, -6.8 + sx * 0.81, 1.42, -6.92, 0.03, false);
    box(root, brassMat, 0.07, 1.35, 0.10, -6.8 + sx * 0.16, 4.95, -6.81, false);
    box(root, brassMat, 0.07, 0.65, 0.10, -6.8 + sx * 0.16, 1.92, -6.81, false);
  }
  // Floating oak shelves between fridge and window
  for (const sy of [4.8, 6.8]) {
    soft(root, oakTrimMat, 4.2, 0.16, 0.85, -11.4, sy, -9.12, 0.02, true);
  }
  // Ceramic bowls & jars on shelves (openEnded hollow rims, zero Z-fighting)
  const ceramicSage = phys({ color: "#7c9885", roughness: 0.25, clearcoat: 0.45 });
  const ceramicCream = phys({ color: "#f2ebe0", roughness: 0.22, clearcoat: 0.5 });
  const ceramicTerra = phys({ color: "#c4744c", roughness: 0.38, clearcoat: 0.2 });
  mesh(root, new THREE.CylinderGeometry(0.28, 0.24, 0.56, 18), ceramicSage, -12.4, 5.16, -9.05, true);
  mesh(root, new THREE.CylinderGeometry(0.22, 0.20, 0.44, 18), ceramicCream, -11.5, 5.10, -9.05, true);
  mesh(root, new THREE.CylinderGeometry(0.32, 0.26, 0.68, 18), ceramicTerra, -10.3, 5.22, -9.05, true);
  mesh(root, new THREE.CylinderGeometry(0.26, 0.24, 0.52, 18), ceramicCream, -12.0, 7.14, -9.05, true);
  mesh(root, new THREE.CylinderGeometry(0.24, 0.24, 0.62, 18), ceramicSage, -10.8, 7.19, -9.05, true);

  // Back Countertop Hero Props: Fruit Bowl, Espresso Machine, Cutting Board, Knife Block
  // 1) Ceramic fruit bowl on back counter at x = 2.0, z = -8.0 (openEnded outer bowl + recessed interior bottom!)
  const bowlOuter = new THREE.LatheGeometry([
    new THREE.Vector2(0.01, 0.0),
    new THREE.Vector2(0.42, 0.02),
    new THREE.Vector2(0.68, 0.18),
    new THREE.Vector2(0.76, 0.42),
    new THREE.Vector2(0.70, 0.44),
    new THREE.Vector2(0.60, 0.20),
    new THREE.Vector2(0.36, 0.06),
    new THREE.Vector2(0.01, 0.05),
  ], 24);
  mesh(root, bowlOuter, ceramicCream, 2.0, 2.93, -8.0, true);
  const fruitCols = ["#d84232", "#e89428", "#6ea842", "#e8c436", "#cf3c2e"];
  const fruitPos: [number, number, number][] = [
    [1.82, 3.22, -8.08], [2.18, 3.20, -8.05], [2.00, 3.26, -7.82], [2.02, 3.44, -8.02], [1.80, 3.28, -7.88],
  ];
  fruitPos.forEach(([fx, fy, fz], idx) => {
    mesh(root, new THREE.SphereGeometry(0.21, 16, 12), phys({ color: fruitCols[idx], roughness: 0.28, clearcoat: 0.45 }), fx, fy, fz, true);
  });

  // 2) Espresso machine at x = 10.2, z = -8.25
  soft(root, matteBlackMat, 1.25, 1.38, 1.15, 10.2, 3.62, -8.32, 0.06, true);
  soft(root, chromeMat, 1.02, 0.42, 0.35, 10.2, 3.92, -7.78, 0.04, false);
  box(root, chromeMat, 1.16, 0.14, 0.56, 10.2, 3.00, -7.76, false);
  mesh(root, new THREE.CylinderGeometry(0.14, 0.12, 0.26, 16, 1, true), ceramicCream, 10.2, 3.21, -7.74, true);

  // 3) Oak cutting board & ceramic utensil crock near x = -1.2, z = -8.2
  soft(root, oakTrimMat, 1.35, 0.09, 0.92, -1.2, 2.97, -8.12, 0.025, true);
  mesh(root, new THREE.CylinderGeometry(0.28, 0.26, 0.68, 20, 1, true), ceramicSage, -2.5, 3.27, -8.45, true);
  mesh(root, new THREE.CylinderGeometry(0.25, 0.25, 0.04, 18), phys({ color: "#3d4c42", roughness: 0.9 }), -2.5, 2.98, -8.45, false);

  // ---- Right Wall Gallery Art & Sideboard ----
  for (let i = 0; i < 2; i++) {
    const fz = -3.0 + i * 3.8;
    box(root, oakTrimMat, 0.12, 2.8, 2.2, 17.42, 6.8, fz, true);
    mesh(root, new THREE.PlaneGeometry(1.94, 2.54), phys({ map: makeKitchenArtTex(i), roughness: 0.72 }), 17.34, 6.8, fz, false).rotation.y = -Math.PI / 2;
  }

  // ---- Overhead Warm Brass & Frosted-Glass Pendant Lamps (above island at y = 10.8 — high & out of portrait frame!) ----
  const globeMat = phys({ color: "#fff5dc", emissive: "#ffdca0", emissiveIntensity: 1.0, roughness: 0.18, clearcoat: 0.6 });
  for (const px of [5.1, 7.7]) {
    mesh(root, new THREE.CylinderGeometry(0.03, 0.03, 3.2, 10), matteBlackMat, px, 12.6, -0.3, false);
    mesh(root, new THREE.CylinderGeometry(0.16, 0.22, 0.18, 16), brassMat, px, 11.0, -0.3, false);
    mesh(root, new THREE.SphereGeometry(0.42, 20, 14), globeMat, px, 10.65, -0.3, false);
  }

  // =========================================================================
  // HERO MARBLE KITCHEN ISLAND (x = 4.0..8.8, z = -1.75..+1.25, top at y = 2.88)
  // =========================================================================
  const islX = 6.4, islZ = -0.25, islW = 4.8, islD = 3.0, islH = 2.70;
  const island = new THREE.Group();
  root.add(island);

  // Island main body cabinet (x = 4.0..8.8, y = 0..2.70, z = -1.75..+1.25)
  // Keep recessed toe-kick at bottom & clean crisp alabaster body
  box(island, matteBlackMat, islW - 0.18, 0.22, islD - 0.18, islX, 0.11, islZ, true);
  if (!broken) {
    // Intact solid fluted luxury kitchen island
    soft(island, cabMat, islW, islH - 0.20, islD, islX, 0.20 + (islH - 0.20) / 2, islZ, 0.04, true);
  } else {
    // BROKEN STATE: Left side of the island (x = 4.0, y = 0.2..2.02, z = -1.15..+0.55) has a REAL hollowed dark cavity!
    // Right solid half (x = 5.4..8.8)
    box(island, cabMat, 3.4, islH - 0.20, islD, 7.1, 0.20 + (islH - 0.20) / 2, islZ, true);
    // Front wall of left section (z = +0.55..+1.25)
    box(island, cabMat, 1.4, islH - 0.20, 0.70, 4.7, 0.20 + (islH - 0.20) / 2, 0.90, true);
    // Back wall of left section (z = -1.75..-1.15)
    box(island, cabMat, 1.4, islH - 0.20, 0.60, 4.7, 0.20 + (islH - 0.20) / 2, -1.45, true);
    // Top apron above the hole (y = 2.02..2.70)
    box(island, cabMat, 1.4, 0.68, 1.72, 4.7, 2.36, -0.30, true);
    // Deep matte-black interior cavity backing so looking into the hole shows true darkness!
    const darkCav = phys({ color: "#0b0c10", roughness: 0.96 });
    box(island, darkCav, 0.08, 1.90, 1.76, 5.36, 1.12, -0.30, false);
    box(island, darkCav, 1.32, 0.08, 1.76, 4.70, 0.24, -0.30, false);
    box(island, darkCav, 1.32, 0.08, 1.76, 4.70, 2.00, -0.30, false);
    // Jagged broken cabinet shards ringing the smashed opening at x = 4.0!
    const shardMat = phys({ color: "#e6dfd2", roughness: 0.72 });
    const rawWoodMat = phys({ color: "#b59164", roughness: 0.85 });
    const r = rng(909);
    for (let i = 0; i < 16; i++) {
      const ang = (i / 16) * Math.PI * 2;
      const sy = 1.05 + Math.sin(ang) * 0.90;
      const sz = -0.30 + Math.cos(ang) * 0.86;
      if (sy < 0.22) continue;
      const shardLen = 0.24 + r() * 0.24;
      const shard = mesh(
        island,
        new THREE.ConeGeometry(0.14 + r() * 0.08, shardLen, 4),
        i % 3 === 0 ? rawWoodMat : shardMat,
        4.00 - 0.04,
        sy,
        sz,
        true,
      );
      // Point jagged broken tips inward/outward dynamically around the hole perimeter
      shard.rotation.z = -Math.PI / 2 + (r() - 0.5) * 0.5;
      shard.rotation.x = ang + Math.PI / 2 + (r() - 0.5) * 0.35;
    }
    // Radial crack lines painted cleanly on the intact marble-side cabinet frame just around the hole
    const crackMat = phys({ color: "#282624", roughness: 0.9 });
    for (const [cy, cz, len, rot] of [
      [2.16, -0.64, 0.48, 0.55],
      [2.18, 0.08, 0.52, -0.65],
      [1.42, 0.78, 0.44, 0.25],
      [0.62, 0.80, 0.42, -0.35],
      [1.36, -1.24, 0.46, -0.22],
    ]) {
      const cr = box(island, crackMat, 0.03, 0.035, len, 3.98, cy, cz, false);
      cr.rotation.x = rot;
    }
    // Scattered broken white plaster & wood debris chunks resting on the oak floor outside the hole!
    for (let i = 0; i < 18; i++) {
      const dx = 2.6 + r() * 1.45;
      const dz = -1.35 + r() * 2.25;
      const s = 0.07 + r() * 0.13;
      const ch = mesh(
        island,
        new THREE.DodecahedronGeometry(s, 0),
        i % 4 === 0 ? rawWoodMat : shardMat,
        dx,
        s * 0.65,
        dz,
        true,
      );
      ch.scale.set(1.3, 0.52, 0.95);
      ch.rotation.set(r() * 3, r() * 3, r() * 3);
    }
  }

  // Architectural shaker vertical slat trim panels on the FRONT of the island (z = +1.275 — zero Z-fighting!)
  for (let i = 0; i < 15; i++) {
    const sx = 4.24 + i * 0.31;
    // Leave clean center gallery space (x = 5.65..7.15) for the golden ES emblem medallion!
    if (sx > 5.55 && sx < 7.25) continue;
    box(island, cabPanelMat, 0.14, 2.26, 0.05, sx, 1.44, 1.275, true);
  }
  // Center recessed brass frame around the Empire Studios (ES) medallion on the front of the island!
  box(island, cabPanelMat, 1.66, 2.26, 0.04, islX, 1.44, 1.27, false);
  // 3D Sculpted Gold-Trimmed Empire Studios "ES" Medallion mounted cleanly at z = 1.315!
  const medRim = mesh(island, new THREE.CylinderGeometry(0.68, 0.70, 0.07, 40), brassMat, islX, 1.48, 1.315, true);
  medRim.rotation.x = Math.PI / 2;
  const medFace = mesh(
    island,
    new THREE.CircleGeometry(0.65, 40),
    phys({ map: makeEsMedallionTex(), roughness: 0.32, clearcoat: 0.45, clearcoatRoughness: 0.2 }),
    islX,
    1.48,
    1.356, // 0.041 studs proud of rim front -> ZERO Z-fighting!
    false,
  );
  medFace.castShadow = false;

  // Luxurious Calacatta Marble Waterfall Countertop Slab (y = 2.70..2.88, overhanging slightly)
  soft(island, marbleMat, islW + 0.24, 0.18, islD + 0.24, islX, 2.79, islZ, 0.035, true);
  // Subtle thin brass inlay trim directly beneath the marble slab
  box(island, brassMat, islW + 0.06, 0.045, islD + 0.06, islX, 2.68, islZ, false);

  // Small classy props on the far RIGHT side of the island (x = 8.1..8.5, well clear of Marcus & the eggs at x = 4.0..6.4!)
  // Small openEnded ceramic bowl with 2 wooden spoons / decorative napkin holder
  const miniBowl = new THREE.LatheGeometry([
    new THREE.Vector2(0.01, 0.0),
    new THREE.Vector2(0.24, 0.02),
    new THREE.Vector2(0.34, 0.22),
    new THREE.Vector2(0.30, 0.23),
    new THREE.Vector2(0.21, 0.05),
    new THREE.Vector2(0.01, 0.04),
  ], 20);
  mesh(island, miniBowl, ceramicCream, 8.22, 2.89, 0.32, true);
  // Subtle ceramic coffee mug on far-right corner
  mesh(island, new THREE.CylinderGeometry(0.16, 0.14, 0.34, 18, 1, true), ceramicSage, 8.34, 3.05, -0.58, true);
  mesh(island, new THREE.CylinderGeometry(0.13, 0.13, 0.03, 16), phys({ color: "#3d2212", roughness: 0.2 }), 8.34, 3.16, -0.58, false);
};
