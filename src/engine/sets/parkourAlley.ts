// Empire Cinema urban parkour alley + 21-story modern sandstone-and-steel residential skyscraper +
// sunlit 20th-floor Josh apartment room + skyline towers + botanical street avenue below.
// Built with MeshPhysicalMaterial PBR trios (src/engine/tex/pbr.ts) and addCinemaTree/Bush/PottedPlant.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeAsphaltPbr, makeBrickPbr, makePlasterPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaBush, addCinemaPottedPlant, addCinemaTree } from "./cinemaProps";

export type ParkourAlleyParams = {
  /** show neighboring skyline towers & street cars/trees below (default true) */
  cityBackdrop?: boolean;
  /** warm practical lights inside tunnel and Josh's 20th-floor room (default true) */
  practicalLights?: boolean;
};

export const PARKOUR_ALLEY_DEFAULTS: ParkourAlleyParams = {
  cityBackdrop: true,
  practicalLights: true,
};

// Shared architectural constants imported by make_final.py & parkourProps.ts so actors/props align to the millimeter!
export const ALLEY_WALL_L = -5.6;
export const ALLEY_WALL_R = 5.6;
export const TUNNEL_Z = -34.0;
export const HERO_FLOOR_Y = 93.0;
export const HERO_WIN_Z = -18.0;
export const HERO_WIN_SILL_Y = 95.6;
export const HERO_WIN_TOP_Y = 99.8;
export const HERO_WIN_W = 5.0; // z = -20.5 .. -15.5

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

/** Crisp painted urban alley sign ("EXPRESS DELIVERY / NO PARKING"). */
const makeAlleySignTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  g.fillStyle = "#f4b926"; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = "#1a1c22"; g.lineWidth = 18; g.strokeRect(14, 14, 484, 228);
  g.fillStyle = "#1a1c22"; g.fillRect(26, 26, 460, 74);
  g.fillStyle = "#ffffff"; g.font = "900 44px Arial"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("CAUTION", 256, 65);
  g.fillStyle = "#1a1c22"; g.font = "900 42px Arial";
  g.fillText("NO PARKOUR", 256, 154);
  g.font = "700 28px Arial";
  g.fillText("DELIVERY ZONE ONLY", 256, 206);
  return toTexture(canvas);
};

/** Stylized modern apartment poster for Josh's room wall. */
const makePosterTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 640);
  const grd = g.createLinearGradient(0, 0, 0, 640);
  grd.addColorStop(0, "#1d3a6e"); grd.addColorStop(0.55, "#4285c8"); grd.addColorStop(1, "#f29d58");
  g.fillStyle = grd; g.fillRect(0, 0, 512, 640);
  g.fillStyle = "#ffe596"; g.beginPath(); g.arc(256, 280, 96, 0, Math.PI * 2); g.fill();
  g.fillStyle = "#162038";
  const blds = [[30, 320, 70, 320], [110, 260, 82, 380], [205, 340, 68, 300], [285, 230, 90, 410], [388, 300, 94, 340]];
  for (const [bx, by, bw, bh] of blds) g.fillRect(bx, by, bw, bh);
  g.fillStyle = "#ffffff"; g.font = "900 44px Arial"; g.textAlign = "center";
  g.fillText("SKYLINE", 256, 100);
  return toTexture(canvas);
};

/** Build a single detailed AC condenser unit mounted on steel L-brackets. */
const addAcUnit = (parent: THREE.Object3D, x: number, y: number, z: number, whiteMat: THREE.Material, darkMat: THREE.Material, steelMat: THREE.Material) => {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);
  addBox(g, 0.95, 1.35, 2.05, whiteMat, -0.52, 0, 0, true, 0.06);
  // Dark recessed fan louver circle on the alley-facing side (-x)
  const fan = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.08, 20), darkMat);
  fan.rotation.z = Math.PI / 2;
  fan.position.set(-0.99, 0.02, -0.25);
  g.add(fan);
  // Horizontal grille slats over fan
  for (let i = -3; i <= 3; i++) {
    addBox(g, 0.04, 0.045, 0.94, whiteMat, -1.03, 0.02 + i * 0.12, -0.25, false);
  }
  // L-brackets anchoring to wall
  for (const sz of [-0.72, 0.72]) {
    addBox(g, 1.0, 0.1, 0.12, steelMat, -0.5, -0.72, sz, false);
    addBox(g, 0.1, 0.65, 0.12, steelMat, -0.05, -0.98, sz, false);
  }
};

/** Stylized modern parked car on the distant street below (for vertigo finale scale). */
const addStreetCar = (parent: THREE.Object3D, x: number, z: number, yaw: number, bodyHex: string) => {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = yaw;
  parent.add(g);
  const paint = phys({ color: bodyHex, roughness: 0.24, metalness: 0.35, clearcoat: 0.9, clearcoatRoughness: 0.14 });
  const glass = phys({ color: "#1c2c44", roughness: 0.08, metalness: 0.3, clearcoat: 1.0 });
  const tire = phys({ color: "#1a1c20", roughness: 0.85 });
  const rim = phys({ color: "#cfd6e0", roughness: 0.25, metalness: 0.85 });
  addBox(g, 3.4, 1.15, 7.2, paint, 0, 1.05, 0, true, 0.28);
  addBox(g, 2.95, 0.95, 3.6, glass, 0, 2.0, -0.3, true, 0.22);
  addBox(g, 2.75, 0.18, 3.2, paint, 0, 2.48, -0.3, false, 0.08);
  for (const sx of [-1.62, 1.62]) for (const sz of [-2.15, 2.15]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.58, 0.38, 18), tire);
    w.rotation.z = Math.PI / 2; w.position.set(sx, 0.58, sz); w.castShadow = true; g.add(w);
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.42, 14), rim);
    r.rotation.z = Math.PI / 2; r.position.set(sx, 0.58, sz); g.add(r);
  }
};

export function buildParkourAlley(scene: THREE.Scene, params: ParkourAlleyParams = PARKOUR_ALLEY_DEFAULTS) {
  const p = { ...PARKOUR_ALLEY_DEFAULTS, ...params };
  const rand = rng(7042);

  // ---- PBR Material Palette ----
  const asphaltPbr = makeAsphaltPbr("#3c4049", 905, 4, 18);
  const asphaltMat = phys({ map: asphaltPbr.map, bumpMap: asphaltPbr.bumpMap, bumpScale: 0.045, roughnessMap: asphaltPbr.roughnessMap, roughness: 0.82 });

  const roadWidePbr = makeAsphaltPbr("#353942", 909, 10, 16);
  const roadWideMat = phys({ map: roadWidePbr.map, bumpMap: roadWidePbr.bumpMap, bumpScale: 0.04, roughnessMap: roadWidePbr.roughnessMap, roughness: 0.86 });

  const brickPbr = makeBrickPbr("#9c503a", 812, 8, 2.2);
  const brickMat = phys({ map: brickPbr.map, bumpMap: brickPbr.bumpMap, bumpScale: 0.065, roughnessMap: brickPbr.roughnessMap, roughness: 0.88 });

  const concretePbr = makePlasterPbr("#c8c0b4", 960, 6, 2);
  const concreteMat = phys({ map: concretePbr.map, bumpMap: concretePbr.bumpMap, bumpScale: 0.035, roughnessMap: concretePbr.roughnessMap, roughness: 0.85 });

  const towerPbr = makePlasterPbr("#ece0ce", 971, 4, 18);
  const towerMat = phys({ map: towerPbr.map, bumpMap: towerPbr.bumpMap, bumpScale: 0.03, roughnessMap: towerPbr.roughnessMap, roughness: 0.78 });

  const roomWallPbr = makePlasterPbr("#f0e5d4", 975, 2, 2);
  const roomWallMat = phys({ map: roomWallPbr.map, bumpMap: roomWallPbr.bumpMap, bumpScale: 0.02, roughness: 0.86 });

  const roomFloorPbr = makeWoodPlankPbr("#945c36", 624, 2.5, 2.5, 8);
  const roomFloorMat = phys({ map: roomFloorPbr.map, bumpMap: roomFloorPbr.bumpMap, bumpScale: 0.03, roughnessMap: roomFloorPbr.roughnessMap, roughness: 0.62, clearcoat: 0.15 });

  const darkMetal = phys({ color: "#22262e", roughness: 0.36, metalness: 0.78 });
  const charcoalTrim = phys({ color: "#323842", roughness: 0.56, metalness: 0.32 });
  const stoneSill = phys({ color: "#ded6c8", roughness: 0.68 });
  const acWhite = phys({ color: "#e6e8ec", roughness: 0.42, clearcoat: 0.25 });
  const acDark = phys({ color: "#1c2026", roughness: 0.75 });
  const tunnelDark = phys({ color: "#1e2128", roughness: 0.92 });
  const glassSky = phys({ color: "#4e7ea8", roughness: 0.06, metalness: 0.28, clearcoat: 1.0, clearcoatRoughness: 0.06, envMapIntensity: 1.5 });
  const glassWarm = phys({ color: "#5e86a8", roughness: 0.08, metalness: 0.22, clearcoat: 1.0, clearcoatRoughness: 0.08, envMapIntensity: 1.35 });
  const puddleMat = phys({ color: "#28364a", roughness: 0.05, metalness: 0.15, clearcoat: 1.0, clearcoatRoughness: 0.04, transparent: true, opacity: 0.62 });

  // =========================================================================
  // 1. ALLEYWAY GROUND, CURBS, PUDDLES, DRAIN GRATES & TUNNEL ARCHWAY
  // =========================================================================
  // Main alley asphalt corridor (x = -5.6..+5.6, z = -60..+32)
  const alleyGround = new THREE.Mesh(new THREE.PlaneGeometry(12.0, 96), asphaltMat);
  alleyGround.rotation.x = -Math.PI / 2;
  alleyGround.position.set(0, 0, -14);
  alleyGround.receiveShadow = true;
  scene.add(alleyGround);

  // Wider city street/ground base underneath everything so downward vertigo shots never see void
  const cityGround = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), roadWideMat);
  cityGround.rotation.x = -Math.PI / 2;
  cityGround.position.set(-10, -0.06, -18);
  cityGround.receiveShadow = true;
  scene.add(cityGround);

  // Concrete sidewalks/curbs hugging both alley walls
  for (const sx of [-1, 1]) {
    addBox(scene, 0.9, 0.26, 68, concreteMat, sx * (ALLEY_WALL_R - 0.45), 0.13, -1, true, 0.04);
  }
  // Glossy shallow puddles catching blue sky reflections in the alley
  for (const [px, pz, rx, rz] of [[-1.6, -6.5, 1.4, 2.6], [1.9, -19.5, 1.2, 2.2], [-0.4, 7.5, 1.5, 2.0]]) {
    const pd = new THREE.Mesh(new THREE.CircleGeometry(1, 24), puddleMat);
    pd.rotation.x = -Math.PI / 2;
    pd.scale.set(rx, rz, 1);
    pd.position.set(px, 0.015, pz);
    pd.receiveShadow = true;
    scene.add(pd);
  }
  // Metallic storm drain grates & center manhole
  for (const dz of [-26, -12, 4]) {
    addBox(scene, 0.9, 0.04, 1.4, darkMetal, -4.4, 0.02, dz, false);
    for (let s = -4; s <= 4; s++) addBox(scene, 0.78, 0.055, 0.05, charcoalTrim, -4.4, 0.025, dz + s * 0.14, false);
  }
  const manhole = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.04, 24), darkMetal);
  manhole.position.set(0.3, 0.02, -16); manhole.receiveShadow = true; scene.add(manhole);

  // ---- Left Retaining Brick Wall (x = -5.6, height 9.4) + Iron Parapet Railing ----
  addBox(scene, 1.8, 9.2, 68, brickMat, ALLEY_WALL_L - 0.9, 4.6, -1, true);
  // Concrete coping cap along top of brick wall
  addBox(scene, 2.15, 0.42, 68.4, concreteMat, ALLEY_WALL_L - 0.9, 9.4, -1, true, 0.05);
  // Vertical concrete pilasters & utility pipes along left wall
  for (let pz = -32; pz <= 24; pz += 10) {
    addBox(scene, 0.36, 9.2, 0.9, concreteMat, ALLEY_WALL_L + 0.12, 4.6, pz, true, 0.03);
  }
  // Horizontal conduit pipes running down left alley wall
  for (const py of [3.2, 3.65]) {
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 56, 10), darkMetal);
    pipe.rotation.x = Math.PI / 2;
    pipe.position.set(ALLEY_WALL_L + 0.16, py, -6);
    pipe.castShadow = true;
    scene.add(pipe);
  }
  // Electrical junction box on left wall
  addBox(scene, 0.45, 1.4, 1.1, charcoalTrim, ALLEY_WALL_L + 0.22, 4.2, -14.5, true, 0.04);

  // Black wrought-iron parapet railing along top of left wall (y = 9.6..12.8 — casts crisp striped sunlight shadows!)
  addBox(scene, 0.14, 0.14, 68, darkMetal, ALLEY_WALL_L - 0.1, 12.7, -1, true);
  addBox(scene, 0.12, 0.12, 68, darkMetal, ALLEY_WALL_L - 0.1, 10.1, -1, true);
  for (let pz = -33; pz <= 27; pz += 0.95) {
    const thick = Math.abs(pz % 6) < 0.5 ? 0.14 : 0.065;
    addBox(scene, thick, 3.1, thick, darkMetal, ALLEY_WALL_L - 0.1, 11.15, pz, true);
  }

  // ---- Recessed Tunnel Archway at z = -34 (where Kyle & Guard burst out!) ----
  // Portal surround block (x = -6.5 .. +5.6, y = 7.4 .. 12.5, z = -34.5)
  addBox(scene, 13.0, 5.4, 3.6, concreteMat, -0.5, 10.1, TUNNEL_Z - 1.2, true, 0.06);
  // Thick tunnel portal piers framing the opening (opening width = 7.8: x = -3.9 .. +3.9, height = 7.4)
  addBox(scene, 2.2, 7.6, 3.4, concreteMat, -4.8, 3.8, TUNNEL_Z - 1.1, true, 0.05);
  addBox(scene, 2.2, 7.6, 3.4, concreteMat, 4.8, 3.8, TUNNEL_Z - 1.1, true, 0.05);
  // Dark interior tunnel ceiling, walls & back cap
  addBox(scene, 10.0, 0.8, 22, tunnelDark, 0, 7.8, TUNNEL_Z - 12, false);
  addBox(scene, 0.8, 8.2, 22, tunnelDark, -4.6, 4.1, TUNNEL_Z - 12, false);
  addBox(scene, 0.8, 8.2, 22, tunnelDark, 4.6, 4.1, TUNNEL_Z - 12, false);
  addBox(scene, 10.0, 8.2, 0.8, tunnelDark, 0, 4.1, TUNNEL_Z - 22.5, false);
  // Overhead industrial bulkhead tunnel lamp (warm inviting practical accent!)
  const lampGlow = phys({ color: "#fff4d8", emissive: "#ffcf7a", emissiveIntensity: 1.6, roughness: 0.2 });
  addBox(scene, 1.5, 0.24, 0.7, darkMetal, 0, 7.36, TUNNEL_Z - 3.6, false, 0.04);
  addBox(scene, 1.25, 0.18, 0.48, lampGlow, 0, 7.22, TUNNEL_Z - 3.6, false, 0.05);
  if (p.practicalLights) {
    const tLight = new THREE.PointLight("#ffd696", 14, 18, 1.5);
    tLight.position.set(0, 6.4, TUNNEL_Z - 3.6);
    scene.add(tLight);
  }
  // Yellow-black hazard bumper stripe along tunnel lintel
  addBox(scene, 7.8, 0.28, 0.14, phys({ color: "#ebb424", roughness: 0.6 }), 0, 7.55, TUNNEL_Z + 0.56, false);

  // =========================================================================
  // 2. 21-STORY MODERN SANDSTONE-AND-STEEL SKYSCRAPER (RIGHT WALL, x = +5.6)
  // =========================================================================
  const TOWER_D = 54.0; // z = -37 .. +17 (center z = -10)
  const TOWER_CZ = -10.0;
  const TOWER_W = 24.0; // x = +5.6 .. +29.6
  const FLOOR_H = 6.4;
  const BASE_H = 9.8;
  const FLOORS = 21; // top ~ 9.8 + 21*6.4 = 144.2 studs!
  const TOWER_TOP = BASE_H + FLOORS * FLOOR_H;

  // Ground-floor architectural stone plinth (y = 0..9.8) with dark basalt wainscot base
  addBox(scene, TOWER_W, BASE_H, TOWER_D, concreteMat, ALLEY_WALL_R + TOWER_W / 2, BASE_H / 2, TOWER_CZ, true);
  addBox(scene, 0.18, 1.6, TOWER_D, charcoalTrim, ALLEY_WALL_R - 0.05, 0.8, TOWER_CZ, false);
  // Crisp painted "CAUTION / NO PARKOUR" sign on the right alley wall (easter egg!)
  const signMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(2.8, 1.4),
    phys({ map: makeAlleySignTex(), roughness: 0.45, clearcoat: 0.2 })
  );
  signMesh.rotation.y = -Math.PI / 2;
  signMesh.position.set(ALLEY_WALL_R - 0.03, 5.2, -16.5);
  scene.add(signMesh);

  // Main skyscraper body SPLIT cleanly around Josh's open 20th-floor window (y = 93.0..101.2, z = -20.5..-15.5)
  // 2a. Lower solid tower shaft: y = BASE_H .. HERO_WIN_SILL_Y (9.8 .. 95.6)
  const lowH = HERO_WIN_SILL_Y - BASE_H;
  addBox(scene, TOWER_W, lowH, TOWER_D, towerMat, ALLEY_WALL_R + TOWER_W / 2, BASE_H + lowH / 2, TOWER_CZ, true);
  // 2b. Upper solid tower shaft: y = HERO_WIN_TOP_Y .. TOWER_TOP (99.8 .. 144.2)
  const upH = TOWER_TOP - HERO_WIN_TOP_Y;
  addBox(scene, TOWER_W, upH, TOWER_D, towerMat, ALLEY_WALL_R + TOWER_W / 2, HERO_WIN_TOP_Y + upH / 2, TOWER_CZ, true);
  // 2c. Hero-window band walls: left & right of opening (y = 95.6..99.8)
  const bandH = HERO_WIN_TOP_Y - HERO_WIN_SILL_Y;
  const bandY = HERO_WIN_SILL_Y + bandH / 2;
  // North segment: z = -37 .. -20.5 (len = 16.5, center = -28.75)
  addBox(scene, TOWER_W, bandH, 16.5, towerMat, ALLEY_WALL_R + TOWER_W / 2, bandY, -28.75, true);
  // South segment: z = -15.5 .. +17 (len = 32.5, center = +0.75)
  addBox(scene, TOWER_W, bandH, 32.5, towerMat, ALLEY_WALL_R + TOWER_W / 2, bandY, 0.75, true);
  // Back solid mass behind Josh's room (x = 16.5 .. 29.6)
  addBox(scene, 13.1, bandH + 4.0, HERO_WIN_W + 4.0, towerMat, 16.5 + 13.1 / 2, bandY, HERO_WIN_Z, false);

  // Rooftop architectural parapet cornice
  addBox(scene, TOWER_W + 1.0, 1.4, TOWER_D + 1.0, charcoalTrim, ALLEY_WALL_R + TOWER_W / 2, TOWER_TOP + 0.7, TOWER_CZ, false);

  // Vertical architectural dark aluminum facade fins (break up flatness across all 21 stories!)
  for (const fz of [-33.5, -23.2, -12.8, -2.5, 7.8]) {
    addBox(scene, 0.42, TOWER_TOP - BASE_H, 0.45, charcoalTrim, ALLEY_WALL_R - 0.16, BASE_H + (TOWER_TOP - BASE_H) / 2, fz, false);
  }

  // Floor-by-floor horizontal spandrel ledges + deep recessed windows + Juliet balconies + AC units!
  const winCols = [-28.4, HERO_WIN_Z, -7.6, 2.6];
  // Shared reusable geometries for fast rendering
  const frameVGeo = new THREE.BoxGeometry(0.36, 4.2, 0.24);
  const frameHGeo = new THREE.BoxGeometry(0.36, 0.24, 4.8);
  const sillGeo = new RoundedBoxGeometry(0.68, 0.24, 5.1, 2, 0.04);
  const paneGeo = new THREE.PlaneGeometry(4.45, 3.85);
  const mullionGeo = new THREE.BoxGeometry(0.18, 3.9, 0.12);
  const darkBackMat = phys({ color: "#1d2633", roughness: 0.9 });
  const warmBackMat = phys({ color: "#4a4035", roughness: 0.85 });

  for (let fl = 0; fl < FLOORS; fl++) {
    const fy = BASE_H + fl * FLOOR_H;
    // Crisp horizontal spandrel floor accent band
    addBox(scene, 0.34, 0.46, TOWER_D + 0.2, charcoalTrim, ALLEY_WALL_R - 0.12, fy, TOWER_CZ, false);

    // Check if this is the hero floor (fl = 13 -> fy = 9.8 + 13*6.4 = 93.0!)
    const isHeroFloor = Math.abs(fy - HERO_FLOOR_Y) < 0.5;

    for (let ci = 0; ci < winCols.length; ci++) {
      const wz = winCols[ci];
      if (isHeroFloor && Math.abs(wz - HERO_WIN_Z) < 0.5) continue; // real open room built below!

      const wy = fy + 4.0;
      const g = new THREE.Group();
      g.position.set(ALLEY_WALL_R, wy, wz);
      scene.add(g);

      // Deep dark interior backing + reflective sky-tinted clearcoat glass pane
      const back = new THREE.Mesh(paneGeo, rand() < 0.3 ? warmBackMat : darkBackMat);
      back.rotation.y = -Math.PI / 2;
      back.position.set(-0.02, 0, 0);
      g.add(back);

      const gl = new THREE.Mesh(paneGeo, (fl + ci) % 3 === 0 ? glassWarm : glassSky);
      gl.rotation.y = -Math.PI / 2;
      gl.position.set(-0.10, 0, 0);
      g.add(gl);

      // Outer dark aluminum window frame + center vertical mullion + sandstone sill
      for (const sz of [-2.28, 2.28]) {
        const fv = new THREE.Mesh(frameVGeo, darkMetal); fv.position.set(-0.18, 0, sz); g.add(fv);
      }
      for (const sy of [-2.0, 2.0]) {
        const fh = new THREE.Mesh(frameHGeo, darkMetal); fh.position.set(-0.18, sy, 0); g.add(fh);
      }
      const mul = new THREE.Mesh(mullionGeo, darkMetal); mul.position.set(-0.14, 0, 0); g.add(mul);
      const sill = new THREE.Mesh(sillGeo, stoneSill); sill.position.set(-0.30, -2.14, 0); g.add(sill);

      // Sleek Juliet balcony railing on center columns for crisp architectural detail
      if (ci === 1 || ci === 2) {
        addBox(g, 0.1, 0.08, 4.9, darkMetal, -0.58, -1.05, 0, false);
        for (let k = -4; k <= 4; k++) addBox(g, 0.05, 1.0, 0.05, darkMetal, -0.58, -1.55, k * 0.56, false);
      }
      // Mounted white AC condenser units scattered realistically beside windows (keep hero delivery window zone clear!)
      const nearHeroWin = Math.abs(fy - HERO_FLOOR_Y) < 9.0 && wz > -24 && wz < -8;
      if ((fl * 3 + ci) % 4 === 1 && fl >= 1 && fl <= 18 && !nearHeroWin) {
        addAcUnit(scene, ALLEY_WALL_R, fy + 2.4, wz + 3.4, acWhite, acDark, darkMetal);
      }
    }
  }

  // =========================================================================
  // 3. HERO 20TH-FLOOR JOSH APARTMENT ROOM (OPEN WINDOW AT y = 93.0, z = -18.0)
  // =========================================================================
  const room = new THREE.Group();
  room.position.set(ALLEY_WALL_R, HERO_FLOOR_Y, HERO_WIN_Z);
  scene.add(room);
  const RW = 10.5, RH = 8.2, RD = 12.0;

  // Floor (oak planks), ceiling, back wall & side walls
  addBox(room, RW, 0.25, RD, roomFloorMat, RW / 2, -0.12, 0, false);
  addBox(room, RW, 0.25, RD, roomWallMat, RW / 2, RH + 0.12, 0, false);
  addBox(room, 0.3, RH, RD, roomWallMat, RW, RH / 2, 0, false);
  addBox(room, RW, RH, 0.3, roomWallMat, RW / 2, RH / 2, -RD / 2, false);
  addBox(room, RW, RH, 0.3, roomWallMat, RW / 2, RH / 2, RD / 2, false);
  // Interior front wall segments framing the open window (local y = 2.6..6.8, z = -2.5..+2.5)
  addBox(room, 0.5, 2.6, RD, roomWallMat, 0.25, 1.3, 0, false);
  addBox(room, 0.5, RH - 6.8, RD, roomWallMat, 0.25, 6.8 + (RH - 6.8) / 2, 0, false);
  addBox(room, 0.5, 4.2, (RD - HERO_WIN_W) / 2, roomWallMat, 0.25, 4.7, -HERO_WIN_W / 2 - (RD - HERO_WIN_W) / 4, false);
  addBox(room, 0.5, 4.2, (RD - HERO_WIN_W) / 2, roomWallMat, 0.25, 4.7, HERO_WIN_W / 2 + (RD - HERO_WIN_W) / 4, false);

  // Exterior & interior window frame + thick warm sandstone/wood sill
  addBox(room, 0.95, 0.26, HERO_WIN_W + 0.5, stoneSill, -0.18, 2.52, 0, true, 0.04);
  addBox(room, 0.55, 0.22, HERO_WIN_W + 0.4, darkMetal, -0.10, 6.82, 0, false);
  for (const sz of [-HERO_WIN_W / 2 - 0.1, HERO_WIN_W / 2 + 0.1]) {
    addBox(room, 0.55, 4.4, 0.24, darkMetal, -0.10, 4.68, sz, false);
  }
  // Fixed left half glass pane (z = -2.5 .. 0.0); right half (z = 0.0 .. +2.5) is slid open by `slidingWindow` VFX!
  const fixedGlass = new THREE.Mesh(
    new THREE.PlaneGeometry(HERO_WIN_W / 2 - 0.15, 4.0),
    phys({ color: "#a8d2f4", roughness: 0.06, metalness: 0.15, clearcoat: 1.0, transparent: true, opacity: 0.34, side: THREE.DoubleSide })
  );
  fixedGlass.rotation.y = -Math.PI / 2;
  fixedGlass.position.set(-0.08, 4.68, -HERO_WIN_W / 4);
  room.add(fixedGlass);
  addBox(room, 0.14, 4.05, 0.14, darkMetal, -0.08, 4.68, -0.05, false);

  // Interior dressing: warm wood side table + glowing desk lamp + potted tropical plant + framed poster!
  const woodDark = phys({ color: "#684028", roughness: 0.58, clearcoat: 0.15 });
  addBox(room, 2.2, 0.18, 2.4, woodDark, 2.8, 2.3, -3.6, true, 0.03);
  for (const lx of [1.9, 3.7]) for (const lz of [-4.5, -2.7]) addBox(room, 0.16, 2.2, 0.16, woodDark, lx, 1.1, lz, false);
  // Warm bedside ceramic lamp
  const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.36, 0.72, 18), phys({ color: "#326c8c", roughness: 0.3, clearcoat: 0.6 }));
  lampBase.position.set(2.8, 2.75, -3.6); room.add(lampBase);
  const lampShade = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.68, 0.78, 20), phys({ color: "#fff3d6", emissive: "#ffd592", emissiveIntensity: 0.85, roughness: 0.65 }));
  lampShade.position.set(2.8, 3.45, -3.6); room.add(lampShade);
  // Sculpted Cinema potted tropical plant inside Josh's apartment (near window!)
  addCinemaPottedPlant(room, 2.0, 0.0, 3.6, 1.15, 511);
  // Framed skyline poster on back wall
  addBox(room, 0.12, 3.4, 2.7, woodDark, 9.75, 5.1, 0.6, false, 0.03);
  const poster = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.1), phys({ map: makePosterTex(), roughness: 0.45 }));
  poster.rotation.y = -Math.PI / 2;
  poster.position.set(9.67, 5.1, 0.6);
  room.add(poster);

  if (p.practicalLights) {
    const roomLight = new THREE.PointLight("#ffe2b4", 12, 16, 1.4);
    roomLight.position.set(3.2, 5.6, -1.0);
    room.add(roomLight);
  }

  // =========================================================================
  // 4. NEIGHBORING CITY SKYLINE & BOTANICAL STREET AVENUE BELOW (DEPTH LAYERS!)
  // =========================================================================
  if (p.cityBackdrop) {
    // Sunlit avenue sidewalk & crosswalk strips west of the alley (visible from vertigo shot S10!)
    addBox(scene, 7.0, 0.24, 96, concreteMat, -10.5, 0.12, -14, true);
    const stripeMat = phys({ color: "#e8e4da", roughness: 0.78 });
    for (let i = -3; i <= 3; i++) {
      addBox(scene, 0.9, 0.03, 4.2, stripeMat, -18.5 + i * 1.9, 0.01, -18, false);
    }
    // Lush sculpted botanical trees & bushes along the sunlit boulevard (ZERO icosahedron balls!)
    for (const [tx, tz, sc, sd] of [
      [-10.8, -28, 1.45, 11],
      [-10.8, -14, 1.55, 22],
      [-10.8, 0, 1.40, 33],
      [-10.8, 14, 1.50, 44],
      [-28.0, -24, 1.65, 55],
      [-28.0, -6, 1.55, 66],
    ] as const) {
      addCinemaTree(scene, tx, tz, sc, sd);
    }
    for (const [bx, bz, sc, sd] of [[-9.2, -21, 1.2, 71], [-9.2, -7, 1.3, 82], [-9.2, 7, 1.15, 93]] as const) {
      addCinemaBush(scene, bx, bz, sc, sd);
    }

    // Modern streetlamps along the sidewalk
    for (const lz of [-22, -6, 10]) {
      addBox(scene, 0.28, 9.6, 0.28, darkMetal, -13.2, 4.8, lz, true);
      addBox(scene, 2.2, 0.2, 0.26, darkMetal, -14.2, 9.5, lz, false);
      addBox(scene, 0.9, 0.14, 0.42, lampGlow, -15.0, 9.35, lz, false);
    }

    // Stylized parked cars along the avenue far below for rich vertigo scale
    addStreetCar(scene, -16.8, -26, 0.03, "#d6483b");
    addStreetCar(scene, -16.8, -8, -0.02, "#3a7ec2");
    addStreetCar(scene, -22.8, 4, Math.PI, "#ece6d8");

    // 5 Neighboring Modern Urban High-Rise Towers framing the skyline (for S1, S5 low angle & S10 vertigo!)
    const towers: [number, number, number, number, number, string][] = [
      [-34, -14, 20, 132, 34, "#cfd6e0"],   // modern cool silver-slate tower across the boulevard
      [-14, -68, 26, 152, 22, "#ded6c8"],   // tall warm concrete tower visible dead-ahead above tunnel!
      [22, -68, 24, 138, 22, "#c6cfd8"],    // northeast glass-slate high-rise
      [-36, 28, 22, 118, 26, "#d9cfc2"],    // southwest warm sandstone tower
      [30, 32, 22, 126, 24, "#cbd4de"],     // southeast tower
    ];
    for (let ti = 0; ti < towers.length; ti++) {
      const [bx, bz, bw, bh, bd, col] = towers[ti];
      const bPbr = makePlasterPbr(col, 980 + ti * 13, 3, 14);
      const bMat = phys({ map: bPbr.map, bumpMap: bPbr.bumpMap, bumpScale: 0.025, roughness: 0.8 });
      addBox(scene, bw, bh, bd, bMat, bx, bh / 2, bz, false);
      addBox(scene, bw + 0.8, 1.2, bd + 0.8, charcoalTrim, bx, bh + 0.6, bz, false);
      // Clean architectural horizontal window bands wrapping each skyline tower
      for (let wy = 14; wy < bh - 6; wy += 7.2) {
        addBox(scene, bw + 0.16, 3.2, bd + 0.16, glassSky, bx, wy, bz, false);
      }
      // Rooftop mechanical penthouse
      addBox(scene, bw * 0.45, 4.2, bd * 0.45, charcoalTrim, bx, bh + 2.8, bz, false);
    }
  }
}
