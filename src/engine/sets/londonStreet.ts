// Empire Cinema sunlit London pedestrian promenade & 3D cracked stone staircase pit.
// Built strictly to Empire Cinema Graphics Standard (PBR trios, recessed Victorian shopfronts,
// iconic red double-decker bus, red phone booth, sculpted botanical trees, ZERO Z-fighting!).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeAsphaltPbr, makeBrickPbr, makeFlagstonePbr, makePlasterPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaBush, addCinemaPottedPlant, addCinemaTree } from "./cinemaProps";

export type LondonStreetParams = {
  /** show the pit bottom chamber at y = -28 (for S7 punchline) instead of endless black shaft */
  pitBottom?: boolean;
  /** show the iconic red double-decker bus across the background avenue (default true) */
  redBus?: boolean;
};

export const LONDON_STREET_DEFAULTS: LondonStreetParams = {
  pitBottom: false,
  redBus: true,
};

// Shared architectural constants for exact alignment with actors & VFX
export const HOLE_HALF_W = 2.7; // x: -2.7 .. +2.7 (5.4 studs wide)
export const HOLE_HALF_D = 2.2; // z: -2.2 .. +2.2 (4.4 studs deep)
export const PIT_BOTTOM_Y = -28.0;

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addBox = (
  parent: THREE.Object3D,
  w: number, h: number, d: number,
  mat: THREE.Material,
  x: number, y: number, z: number,
  shadow = true,
  r = 0,
) => {
  const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, r) : new THREE.BoxGeometry(w, h, d);
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = shadow;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};

/** Crisp striped cafe awning canvas texture. */
const makeAwningTex = (c1: string, c2: string) => {
  const { canvas, ctx: g } = makeCanvas(256, 128);
  for (let i = 0; i < 8; i++) {
    g.fillStyle = i % 2 === 0 ? c1 : c2;
    g.fillRect(i * 32, 0, 32, 128);
  }
  return toTexture(canvas);
};

/** Crisp shop sign texture (e.g. "BAKER ST. CAFE", "LONDON BOOKS"). */
const makeShopSignTex = (title: string, bg: string, fg: string) => {
  const { canvas, ctx: g } = makeCanvas(512, 128);
  g.fillStyle = bg;
  g.fillRect(0, 0, 512, 128);
  g.strokeStyle = fg;
  g.lineWidth = 6;
  g.strokeRect(10, 10, 492, 108);
  g.fillStyle = fg;
  g.font = "900 44px Georgia, serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(title, 256, 66);
  return toTexture(canvas);
};

/** Classic London red double-decker bus silhouette across the distant cross-avenue! */
const addLondonBus = (parent: THREE.Object3D, x: number, y: number, z: number, yawDeg: number) => {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = THREE.MathUtils.degToRad(yawDeg);
  parent.add(g);

  const red = phys({ color: "#c81d25", roughness: 0.22, metalness: 0.22, clearcoat: 0.92, clearcoatRoughness: 0.14 });
  const cream = phys({ color: "#f3ead6", roughness: 0.42, clearcoat: 0.3 });
  const darkGlass = phys({ color: "#1c2838", roughness: 0.08, metalness: 0.3, clearcoat: 1.0 });
  const darkMetal = phys({ color: "#1c1f26", roughness: 0.45, metalness: 0.7 });
  const tireMat = phys({ color: "#181a1e", roughness: 0.88 });
  const rimMat = phys({ color: "#d4d8df", roughness: 0.28, metalness: 0.85 });
  const headGlow = phys({ color: "#fff6d6", emissive: "#ffe4a0", emissiveIntensity: 1.1, roughness: 0.2 });

  // Lower & upper deck chassis (length along Z = 15.6, width along X = 4.2, height = 7.4)
  addBox(g, 4.1, 3.2, 15.6, red, 0, 2.5, 0, true, 0.24);
  addBox(g, 4.05, 3.1, 15.2, red, 0, 5.75, -0.1, true, 0.28);
  // Cream mid-deck waist band
  addBox(g, 4.22, 0.34, 15.68, cream, 0, 4.18, 0, false, 0.05);
  // Roof crown
  addBox(g, 3.7, 0.32, 14.4, red, 0, 7.36, -0.1, true, 0.16);

  // Side recessed glass window strips (offset clearly outside chassis to avoid Z-fighting)
  for (const sx of [-1, 1]) {
    for (let i = -2; i <= 2; i++) {
      const wz = i * 2.75;
      addBox(g, 0.12, 1.45, 2.2, darkGlass, sx * 2.06, 2.85, wz, false, 0.03);
      addBox(g, 0.12, 1.55, 2.25, darkGlass, sx * 2.04, 5.95, wz, false, 0.03);
    }
  }
  // Front windshields & route sign ("24 PICCADILLY")
  addBox(g, 3.5, 1.5, 0.14, darkGlass, 0, 2.9, 7.82, false, 0.04);
  addBox(g, 3.5, 1.55, 0.14, darkGlass, 0, 5.95, 7.52, false, 0.04);
  const routeTex = makeShopSignTex("24  PICCADILLY", "#14161a", "#ffd447");
  addBox(g, 3.1, 0.56, 0.12, phys({ map: routeTex, roughness: 0.4 }), 0, 4.55, 7.72, false);
  // Front bumper, grille & headlights
  addBox(g, 4.25, 0.44, 0.34, darkMetal, 0, 1.05, 7.86, true, 0.08);
  for (const sx of [-1.4, 1.4]) {
    const hl = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.12, 16), headGlow);
    hl.rotation.x = Math.PI / 2;
    hl.position.set(sx, 1.65, 7.84);
    g.add(hl);
  }
  // 4 Tires with chrome rims
  for (const sx of [-1.92, 1.92]) {
    for (const sz of [-4.6, 4.4]) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.48, 22), tireMat);
      w.rotation.z = Math.PI / 2;
      w.position.set(sx, 0.95, sz);
      w.castShadow = true;
      g.add(w);
      const r = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.48, 0.54, 16), rimMat);
      r.rotation.z = Math.PI / 2;
      r.position.set(sx, 0.95, sz);
      g.add(r);
    }
  }
};

/** Classic British Red Telephone Box (K6 style). */
const addPhoneBooth = (parent: THREE.Object3D, x: number, z: number, yawDeg = 0) => {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = THREE.MathUtils.degToRad(yawDeg);
  parent.add(g);

  const red = phys({ color: "#c21b22", roughness: 0.28, metalness: 0.2, clearcoat: 0.75 });
  const darkBase = phys({ color: "#1d1f24", roughness: 0.65 });
  const glass = phys({ color: "#2b4258", roughness: 0.08, metalness: 0.25, clearcoat: 1.0 });
  const whiteSign = phys({ color: "#f8f4ea", emissive: "#ffe9bc", emissiveIntensity: 0.35, roughness: 0.3 });

  addBox(g, 2.2, 0.32, 2.2, darkBase, 0, 0.16, 0, true, 0.04);
  // 4 corner red cast-iron pillars
  for (const sx of [-0.9, 0.9]) for (const sz of [-0.9, 0.9]) {
    addBox(g, 0.26, 5.2, 0.26, red, sx, 2.86, sz, true, 0.04);
  }
  // Lower kick panels & inner glass core
  addBox(g, 1.98, 1.15, 1.98, red, 0, 0.9, 0, true, 0.03);
  addBox(g, 1.66, 3.8, 1.66, glass, 0, 3.35, 0, false);
  // Horizontal window mullion bars on all 4 faces (offset clearly beyond glass)
  for (const my of [2.1, 2.95, 3.8, 4.65]) {
    addBox(g, 1.96, 0.08, 1.96, red, 0, my, 0, false);
  }
  // Top crown cornice + illuminated "TELEPHONE" transom + domed roof
  addBox(g, 2.24, 0.52, 2.24, red, 0, 5.56, 0, true, 0.06);
  addBox(g, 1.6, 0.28, 2.3, whiteSign, 0, 5.56, 0, false);
  addBox(g, 2.3, 0.28, 1.6, whiteSign, 0, 5.56, 0, false);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.12, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.45), red);
  dome.scale.set(1, 0.58, 1);
  dome.position.set(0, 5.72, 0);
  dome.castShadow = true;
  g.add(dome);
};

/** Ornate Victorian cast-iron streetlamp with warm glass lantern. */
const addVictorianLamp = (parent: THREE.Object3D, x: number, z: number) => {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  parent.add(g);

  const iron = phys({ color: "#1d2228", roughness: 0.36, metalness: 0.82 });
  const glass = phys({ color: "#fff4dc", emissive: "#ffe0a2", emissiveIntensity: 0.65, roughness: 0.15, clearcoat: 0.8 });

  const plinth = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.42, 1.4, 12), iron);
  plinth.position.y = 0.7; plinth.castShadow = true; g.add(plinth);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.18, 8.6, 12), iron);
  pole.position.y = 5.5; pole.castShadow = true; g.add(pole);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.07, 8, 14), iron);
  collar.rotation.x = Math.PI / 2; collar.position.y = 1.42; g.add(collar);
  // Crossbar + lantern cage
  addBox(g, 1.1, 0.12, 0.12, iron, 0, 9.2, 0, true, 0.03);
  const lantern = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.26, 0.95, 6), glass);
  lantern.position.y = 10.25; g.add(lantern);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.56, 0.55, 6), iron);
  cap.position.y = 10.95; cap.castShadow = true; g.add(cap);
};

/** Classic cast-iron street bollard. */
const addBollard = (parent: THREE.Object3D, x: number, z: number) => {
  const iron = phys({ color: "#20242c", roughness: 0.38, metalness: 0.76 });
  const gold = phys({ color: "#d8a63c", roughness: 0.35, metalness: 0.7 });
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  parent.add(g);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.21, 1.85, 12), iron);
  body.position.y = 0.92; body.castShadow = true; body.receiveShadow = true; g.add(body);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.175, 0.035, 8, 14), gold);
  ring.rotation.x = Math.PI / 2; ring.position.y = 1.48; g.add(ring);
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.19, 12, 10), iron);
  top.position.y = 1.9; top.castShadow = true; g.add(top);
};

/** Detailed Victorian/Georgian London townhouse storefront block facing the promenade (`side = -1` left, `+1` right). */
const addTownhouseBlock = (
  parent: THREE.Object3D,
  side: -1 | 1,
  zCenter: number,
  widthZ: number,
  stories: number,
  wallMat: THREE.Material,
  shopColor: string,
  awningColors: [string, string],
  signTitle: string,
  stoneTrim: THREE.Material,
  glassMat: THREE.Material,
  roofMat: THREE.Material,
  ironMat: THREE.Material,
) => {
  const g = new THREE.Group();
  const frontX = side * 11.4; // inner facade edge facing the street
  const depthX = 9.0;
  const totalH = 6.2 + (stories - 1) * 4.8;
  g.position.set(frontX + side * (depthX / 2), 0, zCenter);
  parent.add(g);

  // Main upper masonry volume (sits behind frontX by 0.0 -> street face at local x = -side * depthX/2)
  const faceX = -side * (depthX / 2);
  addBox(g, depthX, totalH, widthZ - 0.08, wallMat, 0, totalH / 2, 0, true);

  // Ground-floor wooden shopfront surround (protrudes slightly toward street by 0.24)
  const shopMat = phys({ color: shopColor, roughness: 0.44, clearcoat: 0.25 });
  const warmBack = phys({ color: "#f6dfba", emissive: "#ffd596", emissiveIntensity: 0.35, roughness: 0.7 });
  addBox(g, 0.42, 6.0, widthZ - 0.22, shopMat, faceX - side * 0.14, 3.0, 0, true, 0.04);
  // Recessed shop display window + warm interior depth + mullions (clear X separation, zero Z-fighting!)
  const winW = widthZ * 0.66;
  addBox(g, 0.12, 3.4, winW, warmBack, faceX - side * 0.28, 2.85, 0, false);
  addBox(g, 0.08, 3.3, winW - 0.12, glassMat, faceX - side * 0.36, 2.85, 0, false);
  // Mullion grid on display glass
  for (const dz of [-winW * 0.25, 0, winW * 0.25]) {
    addBox(g, 0.14, 3.45, 0.14, shopMat, faceX - side * 0.38, 2.85, dz, false);
  }
  addBox(g, 0.16, 0.16, winW + 0.12, shopMat, faceX - side * 0.38, 1.15, 0, false);

  // Crisp sign fascia board above shopfront
  const signTex = makeShopSignTex(signTitle, shopColor, "#f6e7c8");
  addBox(g, 0.16, 1.05, widthZ - 0.6, phys({ map: signTex, roughness: 0.45 }), faceX - side * 0.38, 5.22, 0, true, 0.02);

  // Sloped striped cafe awning extending over the sidewalk (casts real shadows!)
  const awnMat = phys({ map: makeAwningTex(awningColors[0], awningColors[1]), roughness: 0.72, side: THREE.DoubleSide });
  const awn = new THREE.Mesh(new THREE.BoxGeometry(2.35, 0.12, widthZ - 0.8), awnMat);
  awn.position.set(faceX - side * 1.25, 4.45, 0);
  awn.rotation.z = side * 0.32;
  awn.castShadow = true;
  awn.receiveShadow = true;
  g.add(awn);

  // Stone cornice ledges between stories & roofline parapet
  addBox(g, 0.65, 0.42, widthZ + 0.04, stoneTrim, faceX - side * 0.22, 6.08, 0, true, 0.04);
  addBox(g, 0.85, 0.58, widthZ + 0.08, stoneTrim, faceX - side * 0.3, totalH + 0.15, 0, true, 0.05);
  // Pitched slate mansard roof
  addBox(g, depthX - 0.6, 2.2, widthZ - 0.2, roofMat, side * 0.2, totalH + 1.25, 0, true, 0.06);

  // Upper floor recessed sash windows with pale stone lintels, sills & iron flower-boxes
  const winCols = widthZ >= 11 ? [-3.4, 0, 3.4] : [-2.3, 2.3];
  for (let fl = 1; fl < stories; fl++) {
    const wy = 6.2 + (fl - 1) * 4.8 + 2.5;
    for (const wz of winCols) {
      // Dark window recess backing + reflective glass + white sash cross
      addBox(g, 0.18, 2.7, 1.85, stoneTrim, faceX - side * 0.08, wy, wz, false);
      addBox(g, 0.12, 2.42, 1.56, glassMat, faceX - side * 0.16, wy, wz, false);
      addBox(g, 0.08, 0.09, 1.58, stoneTrim, faceX - side * 0.22, wy + 0.1, wz, false);
      addBox(g, 0.08, 2.44, 0.09, stoneTrim, faceX - side * 0.22, wy, wz, false);
      // Stone window sill & lintel header
      addBox(g, 0.46, 0.24, 2.18, stoneTrim, faceX - side * 0.22, wy - 1.38, wz, true, 0.03);
      addBox(g, 0.42, 0.3, 2.2, stoneTrim, faceX - side * 0.2, wy + 1.44, wz, true, 0.03);
      // Small wrought-iron balcony railing on 2nd floor
      if (fl === 1) {
        addBox(g, 0.08, 0.08, 2.1, ironMat, faceX - side * 0.48, wy - 0.55, wz, false);
        for (let b = -3; b <= 3; b++) {
          addBox(g, 0.05, 0.82, 0.05, ironMat, faceX - side * 0.48, wy - 0.96, wz + b * 0.3, false);
        }
      }
    }
  }
};

export function buildLondonStreet(scene: THREE.Scene, params: LondonStreetParams = LONDON_STREET_DEFAULTS) {
  const p = { ...LONDON_STREET_DEFAULTS, ...params };
  const r = rng(4207);

  // ---- Calibrated Empire Cinema PBR Materials ----
  // Proportional UV repeats on each sidewalk slab so every flagstone has natural 1.4:1 London paving proportions!
  const flagFrontPbr = makeFlagstonePbr("#beb6a7", 981, 1.35, 5.2);
  const flagMat = phys({
    map: flagFrontPbr.map, bumpMap: flagFrontPbr.bumpMap, bumpScale: 0.04,
    roughnessMap: flagFrontPbr.roughnessMap, roughness: 0.82,
  });

  const flagSidePbr = makeFlagstonePbr("#bab2a3", 985, 2.5, 14.2);
  const flagSideMat = phys({
    map: flagSidePbr.map, bumpMap: flagSidePbr.bumpMap, bumpScale: 0.04,
    roughnessMap: flagSidePbr.roughnessMap, roughness: 0.82,
  });

  const flagBackPbr = makeFlagstonePbr("#bcb4a5", 989, 1.35, 8.0);
  const flagStripMat = phys({
    map: flagBackPbr.map, bumpMap: flagBackPbr.bumpMap, bumpScale: 0.04,
    roughnessMap: flagBackPbr.roughnessMap, roughness: 0.82,
  });

  const roadPbr = makeAsphaltPbr("#3a3e47", 904, 14, 5);
  const roadMat = phys({
    map: roadPbr.map, bumpMap: roadPbr.bumpMap, bumpScale: 0.045,
    roughnessMap: roadPbr.roughnessMap, roughness: 0.85,
  });

  const brickWarmPbr = makeBrickPbr("#a2513c", 815, 3, 4);
  const brickWarmMat = phys({ map: brickWarmPbr.map, bumpMap: brickWarmPbr.bumpMap, bumpScale: 0.06, roughnessMap: brickWarmPbr.roughnessMap, roughness: 0.88 });

  const brickSandPbr = makeBrickPbr("#c49770", 819, 3, 4);
  const brickSandMat = phys({ map: brickSandPbr.map, bumpMap: brickSandPbr.bumpMap, bumpScale: 0.05, roughnessMap: brickSandPbr.roughnessMap, roughness: 0.85 });

  const plasterCreamPbr = makePlasterPbr("#ede2cf", 955, 2, 3);
  const plasterCreamMat = phys({ map: plasterCreamPbr.map, bumpMap: plasterCreamPbr.bumpMap, bumpScale: 0.03, roughnessMap: plasterCreamPbr.roughnessMap, roughness: 0.84 });

  const plasterSagePbr = makePlasterPbr("#d8d9cd", 959, 2, 3);
  const plasterSageMat = phys({ map: plasterSagePbr.map, bumpMap: plasterSagePbr.bumpMap, bumpScale: 0.03, roughnessMap: plasterSagePbr.roughnessMap, roughness: 0.84 });

  const pitBrickPbr = makeBrickPbr("#5a5550", 831, 1.2, 2.2);
  const pitBrickMat = phys({ map: pitBrickPbr.map, bumpMap: pitBrickPbr.bumpMap, bumpScale: 0.06, roughnessMap: pitBrickPbr.roughnessMap, roughness: 0.92 });

  const pitDeepPbr = makeBrickPbr("#1c1c20", 837, 1.1, 7.5);
  const pitDeepMat = phys({ map: pitDeepPbr.map, bumpMap: pitDeepPbr.bumpMap, bumpScale: 0.05, roughness: 0.97 });

  const stoneTrim = phys({ color: "#e6dfd1", roughness: 0.72 });
  const stepStone = phys({ color: "#8c8780", roughness: 0.84 });
  const stepRiser = phys({ color: "#585450", roughness: 0.9 });
  const rimChalk = phys({ color: "#d8d4cc", roughness: 0.86 });
  const rimStone = phys({ color: "#a49f96", roughness: 0.88 });
  const roofMat = phys({ color: "#343a44", roughness: 0.78 });
  const ironMat = phys({ color: "#20242c", roughness: 0.36, metalness: 0.8 });
  const glassMat = phys({ color: "#4e7599", roughness: 0.06, metalness: 0.25, clearcoat: 1.0, clearcoatRoughness: 0.06, envMapIntensity: 1.4 });
  const woodBenchPbr = makeWoodPlankPbr("#805334", 611, 2, 1, 5);
  const woodBenchMat = phys({ map: woodBenchPbr.map, bumpMap: woodBenchPbr.bumpMap, bumpScale: 0.03, roughness: 0.72 });

  // =========================================================================
  // 1. SIDEWALK PROMENADE (4 EXACT NON-OVERLAPPING SLABS AROUND THE PIT!)
  // =========================================================================
  // Hole opening is strictly x: [-HOLE_HALF_W..+HOLE_HALF_W], z: [-HOLE_HALF_D..+HOLE_HALF_D]
  // Promenade spans x: [-13..+13], z: [-36..+24], top surface at y = 0.0, thickness = 0.6!
  const slabH = 0.6;
  const slabY = -slabH / 2;
  // Left slab: x = -13 .. -2.7 (w = 10.3), z = -36 .. +24 (d = 60)
  addBox(scene, 10.3, slabH, 60.0, flagSideMat, -7.85, slabY, -6.0, false);
  // Right slab: x = +2.7 .. +13 (w = 10.3), z = -36 .. +24 (d = 60)
  addBox(scene, 10.3, slabH, 60.0, flagSideMat, 7.85, slabY, -6.0, false);
  // Back center slab: x = -2.7 .. +2.7 (w = 5.4), z = -36 .. -2.2 (d = 33.8)
  addBox(scene, HOLE_HALF_W * 2, slabH, 33.8, flagStripMat, 0, slabY, -19.1, false);
  // Front center slab: x = -2.7 .. +2.7 (w = 5.4), z = +2.2 .. +24 (d = 21.8)
  addBox(scene, HOLE_HALF_W * 2, slabH, 21.8, flagMat, 0, slabY, 13.1, false);

  // Granite curb along the cross-street edge (z = -36.15)
  addBox(scene, 30.0, 0.42, 0.5, stoneTrim, 0, -0.1, -36.25, true, 0.05);

  // Cross-avenue asphalt road (z = -36.5 .. -56.5, top y = -0.22) + white zebra crossing stripes
  const road = new THREE.Mesh(new THREE.BoxGeometry(120, 0.4, 22), roadMat);
  road.position.set(0, -0.42, -47.2);
  road.receiveShadow = true;
  scene.add(road);
  // Far sidewalk across the avenue (z = -57 .. -82)
  addBox(scene, 120, 0.6, 26, flagSideMat, 0, -0.3, -70.0, false);
  // Crisp road lane dashes (y = -0.20, safely above road top -0.22)
  const stripeMat = phys({ color: "#ebe6d8", roughness: 0.78 });
  for (let sx = -26; sx <= 26; sx += 5.5) {
    addBox(scene, 2.8, 0.03, 0.34, stripeMat, sx, -0.20, -47.0, false);
  }

  // =========================================================================
  // 2. THE HERO 3D CRACKED STONE STAIRCASE PIT (x: -2.7..+2.7, z: -2.2..+2.2)
  // =========================================================================
  // When pitBottom=true (S7), stop the narrow shaft at y = PIT_BOTTOM_Y + 11.5 so the underground
  // chamber below is 100% open to the front camera at z = +6.2!
  const shaftEndY = p.pitBottom ? PIT_BOTTOM_Y + 11.5 : -64.0;
  const hw = HOLE_HALF_W, hd = HOLE_HALF_D;

  // Upper stone masonry shaft (y = -0.3 .. -7.5)
  const upperH = 7.2;
  addBox(scene, hw * 2 + 0.8, upperH, 0.4, pitBrickMat, 0, -0.3 - upperH / 2, -hd - 0.2, false);
  addBox(scene, hw * 2 + 0.8, upperH, 0.4, pitBrickMat, 0, -0.3 - upperH / 2, hd + 0.2, false);
  addBox(scene, 0.4, upperH, hd * 2, pitBrickMat, -hw - 0.2, -0.3 - upperH / 2, 0, false);
  addBox(scene, 0.4, upperH, hd * 2, pitBrickMat, hw + 0.2, -0.3 - upperH / 2, 0, false);

  // Deep abyss shaft (y = -7.5 .. shaftEndY)
  const deepH = Math.max(2.0, -7.5 - shaftEndY);
  addBox(scene, hw * 2 + 0.8, deepH, 0.4, pitDeepMat, 0, -7.5 - deepH / 2, -hd - 0.2, false);
  addBox(scene, hw * 2 + 0.8, deepH, 0.4, pitDeepMat, 0, -7.5 - deepH / 2, hd + 0.2, false);
  addBox(scene, 0.4, deepH, hd * 2, pitDeepMat, -hw - 0.2, -7.5 - deepH / 2, 0, false);
  addBox(scene, 0.4, deepH, hd * 2, pitDeepMat, hw + 0.2, -7.5 - deepH / 2, 0, false);

  // Dark weathered stone ledge ribs down the deep shaft for dramatic falling parallax (fading dark!)
  const ribDarkMat = phys({ color: "#262529", roughness: 0.94 });
  for (let ry = -10.5; ry > shaftEndY + 2.5; ry -= 5.0) {
    addBox(scene, hw * 2 - 0.04, 0.3, 0.24, ribDarkMat, 0, ry, -hd + 0.12, false);
    addBox(scene, hw * 2 - 0.04, 0.3, 0.24, ribDarkMat, 0, ry, hd - 0.12, false);
    addBox(scene, 0.24, 0.3, hd * 2 - 0.48, ribDarkMat, -hw + 0.12, ry, 0, false);
    addBox(scene, 0.24, 0.3, hd * 2 - 0.48, ribDarkMat, hw - 0.12, ry, 0, false);
  }

  // Descending 3D carved stone staircase along the BACK (-Z) wall AND side ledges (echoing the viral
  // 3D chalk staircase pit in the real clip!), keeping center shaft open for falling!
  for (let i = 0; i < 4; i++) {
    const sy = -0.52 - i * 0.64;
    const sw = 0.56 - i * 0.06;
    // Left & right side step ledges
    addBox(scene, sw, 0.42, hd * 2 - 0.16, stepStone, -hw + sw / 2, sy, 0, true, 0.03);
    addBox(scene, sw, 0.42, hd * 2 - 0.16, stepStone, hw - sw / 2, sy, 0, true, 0.03);
    // Back (-Z) visible staircase treads descending down into the pit (clearly visible from front S1/S6 cameras!)
    const treadD = 0.46;
    const tz = -hd + 0.23 + i * 0.14;
    addBox(scene, hw * 2 - 1.15, 0.18, treadD, stepStone, 0, sy + 0.16, tz, true, 0.02);
    addBox(scene, hw * 2 - 1.15, 0.44, 0.14, stepRiser, 0, sy - 0.12, tz + treadD / 2 - 0.07, false);
  }

  // Jagged broken-concrete chalk rim shards framing the opening (pale grey/chalk tones, distinct heights -> ZERO Z-fighting!)
  const rimPts: [number, number, number, number, number][] = [
    [-2.55, -2.38, 1.15, 0.48, 0.08], [-1.35, -2.42, 1.25, 0.52, -0.06], [0.0, -2.38, 1.4, 0.46, 0.05],
    [1.35, -2.44, 1.22, 0.54, -0.09], [2.52, -2.36, 1.1, 0.48, 0.12],
    [-2.52, 2.38, 1.18, 0.48, -0.09], [-1.32, 2.44, 1.26, 0.52, 0.07], [0.02, 2.38, 1.38, 0.46, -0.04],
    [1.38, 2.42, 1.22, 0.52, 0.08], [2.52, 2.38, 1.12, 0.48, -0.11],
    [-2.92, -1.55, 0.52, 1.12, -0.08], [-2.96, -0.35, 0.56, 1.22, 0.06], [-2.92, 0.85, 0.52, 1.18, -0.07], [-2.9, 1.85, 0.48, 0.85, 0.1],
    [2.92, -1.55, 0.52, 1.12, 0.09], [2.96, -0.35, 0.56, 1.22, -0.05], [2.92, 0.85, 0.52, 1.18, 0.07], [2.9, 1.85, 0.48, 0.85, -0.1],
  ];
  rimPts.forEach(([rx, rz, rw, rd, rot], idx) => {
    const h = 0.06 + (idx % 3) * 0.02;
    const shard = addBox(scene, rw, h, rd, idx % 3 === 0 ? rimStone : rimChalk, rx, h / 2 + 0.008, rz, true, 0.02);
    shard.rotation.y = rot;
  });

  // Bottom of the pit: either pitch-black abyss cap (S1-S6) OR detailed sunlit stone floor chamber (S7)!
  if (p.pitBottom) {
    const chamberFloorPbr = makeFlagstonePbr("#6e6860", 993, 2.5, 2.5);
    const chamberFloorMat = phys({
      map: chamberFloorPbr.map, bumpMap: chamberFloorPbr.bumpMap, bumpScale: 0.05,
      roughnessMap: chamberFloorPbr.roughnessMap, roughness: 0.86,
    });
    const chamberWallPbr = makeBrickPbr("#4a433e", 841, 2.5, 2.0);
    const chamberWallMat = phys({
      map: chamberWallPbr.map, bumpMap: chamberWallPbr.bumpMap, bumpScale: 0.06,
      roughnessMap: chamberWallPbr.roughnessMap, roughness: 0.92,
    });
    // Wide underground stone chamber floor at y = PIT_BOTTOM_Y (-28.0)
    addBox(scene, 14.0, 0.8, 16.0, chamberFloorMat, 0, PIT_BOTTOM_Y - 0.4, 1.0, false);
    // Back, left & right brick cellar walls (camera sits cleanly in front at z = +6.5!)
    addBox(scene, 14.0, 12.2, 0.6, chamberWallMat, 0, PIT_BOTTOM_Y + 6.0, -4.4, false);
    addBox(scene, 0.6, 12.2, 16.0, chamberWallMat, -4.8, PIT_BOTTOM_Y + 6.0, 1.0, false);
    addBox(scene, 0.6, 12.2, 16.0, chamberWallMat, 4.8, PIT_BOTTOM_Y + 6.0, 1.0, false);
    // Overhead ceiling slab with opening framing the shaft above Brian
    addBox(scene, 14.0, 0.8, 3.0, pitDeepMat, 0, PIT_BOTTOM_Y + 11.7, -3.7, false);
    addBox(scene, 14.0, 0.8, 5.5, pitDeepMat, 0, PIT_BOTTOM_Y + 11.7, 5.0, false);
    // Scattered rubble stones around chamber edges
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      const rad = 2.7 + (i % 3) * 0.55;
      const s = 0.24 + (i % 3) * 0.1;
      const rock = addBox(scene, s * 1.3, s * 0.7, s, stepStone, Math.cos(a) * rad, PIT_BOTTOM_Y + s * 0.35, Math.sin(a) * rad - 0.7, true, 0.06);
      rock.rotation.y = r() * Math.PI;
    }
    // Warm sunlit spotlight pouring straight down onto Brian from the open shaft above (calibrated for AgX: zero face blowout!)
    const shaftLight = new THREE.SpotLight("#fff0cc", 24, 42, Math.PI / 4.8, 0.62, 1.05);
    shaftLight.position.set(0.0, PIT_BOTTOM_Y + 15.0, 1.6);
    shaftLight.target.position.set(0.0, PIT_BOTTOM_Y + 1.4, -0.35);
    shaftLight.castShadow = true;
    scene.add(shaftLight, shaftLight.target);
    // Clean front cinema fill light so Brian's deadpan face & purple ES jacket read razor-sharp!
    const bounceFill = new THREE.PointLight("#d8e6ff", 9.5, 18, 1.35);
    bounceFill.position.set(0.5, PIT_BOTTOM_Y + 3.6, 5.2);
    scene.add(bounceFill);
  } else {
    // Pitch-black void floor far down at y = -63.5
    const voidCap = new THREE.Mesh(
      new THREE.PlaneGeometry(hw * 2.4, hd * 2.4),
      new THREE.MeshBasicMaterial({ color: "#040507" }),
    );
    voidCap.rotation.x = -Math.PI / 2;
    voidCap.position.set(0, -63.5, 0);
    scene.add(voidCap);
  }

  // =========================================================================
  // 3. VICTORIAN / GEORGIAN LONDON TOWNHOUSE FACADES (LEFT & RIGHT)
  // =========================================================================
  const leftBlocks: [number, number, number, THREE.Material, string, [string, string], string][] = [
    [-29.5, 11.8, 4, brickWarmMat, "#1e3d2f", ["#b92b27", "#f6efe2"], "BAKER ST. CAFE"],
    [-17.2, 12.2, 4, plasterCreamMat, "#25344f", ["#1e4068", "#f6efe2"], "ROYAL BOOKS"],
    [-4.5, 12.6, 4, brickSandMat, "#5a2229", ["#2b593f", "#f6efe2"], "TEA & SCONES"],
    [8.2, 12.2, 3, plasterSageMat, "#263640", ["#c48a28", "#f6efe2"], "EMPIRE ART"],
  ];
  for (const [zc, wz, st, wm, sc, aw, title] of leftBlocks) {
    addTownhouseBlock(scene, -1, zc, wz, st, wm, sc, aw, title, stoneTrim, glassMat, roofMat, ironMat);
  }

  const rightBlocks: [number, number, number, THREE.Material, string, [string, string], string][] = [
    [-29.5, 11.8, 4, plasterCreamMat, "#4a2538", ["#1e4068", "#f6efe2"], "OXFORD BAKERY"],
    [-17.2, 12.2, 4, brickWarmMat, "#1e4438", ["#b92b27", "#f6efe2"], "LONDON SWEETS"],
    [-4.5, 12.6, 4, plasterSageMat, "#243448", ["#b83b2e", "#f6efe2"], "GALLERY 3D"],
    [8.2, 12.2, 3, brickSandMat, "#3e2e24", ["#2c5a3e", "#f6efe2"], "CORNER SHOP"],
  ];
  for (const [zc, wz, st, wm, sc, aw, title] of rightBlocks) {
    addTownhouseBlock(scene, 1, zc, wz, st, wm, sc, aw, title, stoneTrim, glassMat, roofMat, ironMat);
  }

  // Far backdrop Georgian skyline across the avenue (z = -60 .. -74) so there's rich architectural depth!
  const farSpecs: [number, number, number, THREE.Material][] = [
    [-24, 14, 24, brickWarmMat], [-9, 15, 28, plasterCreamMat], [7, 15, 25, brickSandMat], [23, 14, 23, plasterSageMat],
  ];
  for (const [fx, fw, fh, fm] of farSpecs) {
    addBox(scene, fw - 0.3, fh, 10, fm, fx, fh / 2, -64.0, true);
    addBox(scene, fw + 0.1, 0.7, 10.6, stoneTrim, fx, fh + 0.2, -64.0, false);
    addBox(scene, fw - 0.8, 2.8, 9.2, roofMat, fx, fh + 1.8, -64.0, false);
    // Warm sunlit window grid on distant facades
    for (let fy = 4.2; fy < fh - 2; fy += 4.6) {
      for (let wx = -fw * 0.34; wx <= fw * 0.34; wx += 3.2) {
        addBox(scene, 1.75, 2.4, 0.18, glassMat, fx + wx, fy, -58.92, false);
        addBox(scene, 2.05, 0.22, 0.34, stoneTrim, fx + wx, fy - 1.28, -58.88, false);
      }
    }
  }

  // =========================================================================
  // 4. ICONIC LONDON STREET DRESSING (BUS, PHONE BOX, LAMPS, TREES, PLANTERS)
  // =========================================================================
  if (p.redBus) {
    addLondonBus(scene, -2.0, -0.22, -43.5, 86);
  }
  addPhoneBooth(scene, 8.6, -13.5, -18);

  // Ornate Victorian cast-iron lamps along both promenade borders
  for (const lz of [-31, -16, -1, 12]) {
    addVictorianLamp(scene, -8.8, lz);
    addVictorianLamp(scene, 8.8, lz);
  }

  // Cast-iron bollards along the cross-street edge & promenade flanks
  for (let bx = -9.6; bx <= 9.6; bx += 3.2) {
    addBollard(scene, bx, -35.4);
  }

  // Sculpted wooden promenade benches facing the street
  for (const [bx, bz, byaw] of [[-9.2, -7.5, Math.PI / 2], [9.2, -23.0, -Math.PI / 2]] as [number, number, number][]) {
    const bg = new THREE.Group();
    bg.position.set(bx, 0, bz);
    bg.rotation.y = byaw;
    scene.add(bg);
    addBox(bg, 3.4, 0.14, 1.0, woodBenchMat, 0, 1.15, 0, true, 0.03);
    addBox(bg, 3.4, 0.85, 0.12, woodBenchMat, 0, 1.72, -0.45, true, 0.03);
    for (const sx of [-1.4, 1.4]) {
      addBox(bg, 0.16, 1.15, 0.95, ironMat, sx, 0.58, 0, true, 0.03);
    }
  }

  // Lush sculpted Empire Cinema botanical plane trees & cafe potted plants (NO icosahedrons!)
  addCinemaTree(scene, -8.8, -24.5, 1.18, 411);
  addCinemaTree(scene, 8.8, -27.5, 1.12, 419);
  addCinemaTree(scene, -16.5, -56.0, 1.35, 427);
  addCinemaTree(scene, 17.0, -56.5, 1.32, 433);
  addCinemaBush(scene, -9.8, -33.2, 1.05, 441);
  addCinemaBush(scene, 9.8, -33.2, 1.05, 449);

  // Potted terracotta tropical plants flanking the café doors (casting crisp foliage shadows!)
  for (const [px, pz, sc, sd] of [
    [-9.6, -11.5, 1.05, 501],
    [-9.6, -2.0, 0.95, 507],
    [9.6, -7.2, 1.02, 513],
    [9.6, 2.2, 0.95, 519],
  ]) {
    addCinemaPottedPlant(scene, px, 0, pz, sc, sd);
  }
}
