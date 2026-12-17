// Empire Cinema backyard swimming pool for funny-choco-pool:
// Full PBR surfaces (makeGrassPbr natural sunlit olive lawn, makeWoodPlankPbr weathered cedar deck,
// glossy ceramic mosaic pool tiles with clearcoat, travertine stone coping, gleaming chrome ladder)
// + sculpted botanical trees & garden bushes (addCinemaTree / addCinemaBush / addCinemaPottedPlant)
// + slatted privacy fence casting crisp sunlit stripes (addCinemaFence) — ZERO icosahedron trees!
// Pool inner cavity: x in [-7, +7], z in [-4.2, +4.2], floor at y = -3.2, water/milk surface at y = -0.35.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeBrickPbr, makeGrassPbr, makePlasterPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaBush, addCinemaFence, addCinemaPottedPlant, addCinemaTree } from "./cinemaProps";

export type BackyardPoolParams = {
  /** show clear static turquoise water (for standalone set sheet); shots with chocoPoolFill set this false */
  defaultWater: boolean;
  /** show poolside lounger & umbrella on back-right corner (default true) */
  furniture: boolean;
};
export const BACKYARD_POOL_DEFAULTS: BackyardPoolParams = { defaultWater: false, furniture: true };
export const POOL = { hw: 7.0, hd: 4.2, depth: 3.2, surfaceY: -0.35 };

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = true;
  p.add(m);
  return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z, cast);
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.14) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 4, r), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  const t = toTexture(canvas, [rx, ry]);
  t.anisotropy = 8;
  return t;
};

const mosaicTileTex = (rx: number, ry: number) =>
  paint(512, 512, (g) => {
    const r = rng(1205);
    const n = 16, s = 512 / n;
    const cols = ["#4eb7cf", "#59c2d9", "#42a9c1", "#65cbe0", "#4bb2ca"];
    g.fillStyle = "#e4f6fa";
    g.fillRect(0, 0, 512, 512);
    for (let iy = 0; iy < n; iy++) {
      for (let ix = 0; ix < n; ix++) {
        g.fillStyle = cols[Math.floor(r() * cols.length)];
        g.fillRect(ix * s + 2, iy * s + 2, s - 4, s - 4);
        g.fillStyle = "rgba(255,255,255,0.18)";
        g.fillRect(ix * s + 3, iy * s + 3, s - 8, 4);
      }
    }
    // Classic deep navy mosaic waterline trim along top row (matches reference pool!)
    g.fillStyle = "#1c4a82";
    for (let ix = 0; ix < n; ix++) {
      g.fillRect(ix * s + 2, 2, s - 4, s - 4);
    }
  }, rx, ry);

const poolFloorTex = () =>
  paint(512, 512, (g) => {
    const r = rng(1206);
    const n = 16, s = 512 / n;
    const cols = ["#78cce0", "#84d4e6", "#6dc4d9", "#8cd9ea"];
    g.fillStyle = "#e2f6fb";
    g.fillRect(0, 0, 512, 512);
    for (let iy = 0; iy < n; iy++) {
      for (let ix = 0; ix < n; ix++) {
        g.fillStyle = cols[Math.floor(r() * cols.length)];
        g.fillRect(ix * s + 2, iy * s + 2, s - 4, s - 4);
      }
    }
    // Crisp deep royal-blue double swimmer lane stripe!
    g.fillStyle = "#225596";
    g.fillRect(56, 238, 400, 14);
    g.fillRect(56, 260, 400, 14);
    g.fillRect(56, 206, 18, 100);
    g.fillRect(438, 206, 18, 100);
  });

const travertineTex = (rx: number, ry: number) =>
  paint(512, 512, (g) => {
    const r = rng(1210);
    g.fillStyle = "#e6dcc8";
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 3600; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(255,252,245,0.28)" : "rgba(150,132,108,0.2)";
      g.fillRect(r() * 512, r() * 512, 3 + r() * 16, 1.5 + r() * 3.5);
    }
    g.fillStyle = "rgba(115,98,78,0.42)";
    for (let x = 0; x < 512; x += 128) g.fillRect(x, 0, 4, 512);
  }, rx, ry);

const buildNeighbourHouse = (scene: THREE.Object3D, x: number, z: number, yaw: number, seed: number) => {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = yaw;
  scene.add(g);
  const w = 12 + r() * 4, h = 7.5 + r() * 2.5, d = 9;
  const useBrick = r() < 0.45;
  const wallPbr = useBrick
    ? makeBrickPbr(["#a45640", "#8e4a38"][Math.floor(r() * 2)], seed + 3, 3, 2)
    : makePlasterPbr(["#e4dac8", "#d6c8b2", "#dde2e6"][Math.floor(r() * 3)], seed + 5, 2, 2);
  const wall = phys({ map: wallPbr.map, bumpMap: wallPbr.bumpMap, bumpScale: 0.03, roughnessMap: wallPbr.roughnessMap, roughness: 0.88 });
  const roof = phys({ color: ["#4a4f5c", "#6e4032", "#3e4654"][Math.floor(r() * 3)], roughness: 0.78 });
  box(g, wall, w, h, d, 0, h / 2, 0);
  const tri = new THREE.Shape();
  tri.moveTo(-d / 2 - 0.6, 0);
  tri.lineTo(d / 2 + 0.6, 0);
  tri.lineTo(0, 3.8);
  tri.closePath();
  const rg = new THREE.ExtrudeGeometry(tri, { depth: w + 0.9, bevelEnabled: false });
  rg.translate(0, 0, -(w + 0.9) / 2);
  mesh(g, rg, roof, 0, h, 0).rotation.y = Math.PI / 2;
  const trim = phys({ color: "#f4efe6", roughness: 0.48 });
  const glass = phys({ color: "#5e8aa8", roughness: 0.1, metalness: 0.2, clearcoat: 0.9 });
  for (let i = 0; i < 3; i++) {
    const wx = -w / 2 + (i + 0.5) * (w / 3);
    box(g, trim, 1.85, 2.05, 0.22, wx, 4.6, d / 2, false);
    box(g, glass, 1.5, 1.7, 0.26, wx, 4.6, d / 2, false);
  }
};

export const buildBackyardPool = (scene: THREE.Object3D, p: BackyardPoolParams) => {
  const { hw, hd, depth, surfaceY } = POOL;

  // 1. Natural sunlit olive-emerald PBR grass lawn outside the pool/deck footprint!
  const gPbr = makeGrassPbr(1214, 16, 16);
  const lawnMat = phys({
    map: gPbr.map,
    bumpMap: gPbr.bumpMap,
    bumpScale: 0.04,
    roughnessMap: gPbr.roughnessMap,
    roughness: 0.96,
  });
  const deckW = 26.4, deckD = 17.6; // deck spans x in [-13.2, 13.2], z in [-8.8, 8.8]
  const lawnPlane = (w: number, d: number, x: number, z: number) => {
    const m = mesh(scene, new THREE.PlaneGeometry(w, d), lawnMat, x, -0.05, z, false);
    m.rotation.x = -Math.PI / 2;
  };
  lawnPlane(420, 200, 0, -8.8 - 100);
  lawnPlane(420, 200, 0, 8.8 + 100);
  lawnPlane(200, deckD + 1, -13.2 - 100, 0);
  lawnPlane(200, deckD + 1, 13.2 + 100, 0);

  // Subtle low natural grass blades near the deck edge (never huge spiky cartoon cones!)
  const rt = rng(1240);
  const tuft = new THREE.InstancedMesh(new THREE.ConeGeometry(0.065, 0.34, 4), phys({ color: "#ffffff", roughness: 0.92 }), 650);
  const mat4 = new THREE.Matrix4(), quat = new THREE.Quaternion();
  for (let i = 0; i < 650; i++) {
    let x = -28 + rt() * 56, z = -14 + rt() * 34;
    if (Math.abs(x) < 13.7 && Math.abs(z) < 9.3) z += z >= 0 ? 10.2 : -10.2;
    tuft.setMatrixAt(i, mat4.compose(new THREE.Vector3(x, 0.11, z), quat, new THREE.Vector3(1, 0.5 + rt() * 0.8, 1)));
    tuft.setColorAt(i, new THREE.Color(["#5e8232", "#4e7028", "#70943c"][Math.floor(rt() * 3)]));
  }
  scene.add(tuft);

  // 2. Rich weathered redwood plank deck (full PBR map + bumpMap + roughnessMap + satin clearcoat!)
  const makeDeck = (w: number, d: number, x: number, z: number) => {
    const pbr = makeWoodPlankPbr("#8c4427", 1201 + Math.round(Math.abs(x + z)), Math.max(1, w / 4.4), Math.max(1, d / 4.4), 8);
    const mat = phys({
      map: pbr.map,
      bumpMap: pbr.bumpMap,
      bumpScale: 0.04,
      roughnessMap: pbr.roughnessMap,
      roughness: 0.72,
      clearcoat: 0.14,
      clearcoatRoughness: 0.42,
    });
    box(scene, mat, w, 0.24, d, x, -0.12, z, false);
  };
  const sideW = 13.2 - hw;
  const fbD = 8.8 - hd;
  makeDeck(deckW, fbD, 0, -(hd + fbD / 2));
  makeDeck(deckW, fbD, 0, +(hd + fbD / 2));
  makeDeck(sideW, hd * 2, -(hw + sideW / 2), 0);
  makeDeck(sideW, hd * 2, +(hw + sideW / 2), 0);
  const trimWood = phys({ color: "#4e2313", roughness: 0.72 });
  box(scene, trimWood, deckW + 0.3, 0.3, 0.24, 0, -0.12, 8.92);
  box(scene, trimWood, deckW + 0.3, 0.3, 0.24, 0, -0.12, -8.92);
  box(scene, trimWood, 0.24, 0.3, deckD + 0.3, -13.32, -0.12, 0);
  box(scene, trimWood, 0.24, 0.3, deckD + 0.3, 13.32, -0.12, 0);

  // 3. Glossy ceramic mosaic tiled pool cavity with royal-blue waterline trim & double swimmer lane stripe
  const tileLong = mosaicTileTex(4.5, 1.1);
  const tileShort = mosaicTileTex(2.6, 1.1);
  const floorT = poolFloorTex();
  const wallTileLong = phys({ map: tileLong, bumpMap: tileLong, bumpScale: 0.02, roughness: 0.24, clearcoat: 0.55, clearcoatRoughness: 0.18 });
  const wallTileShort = phys({ map: tileShort, bumpMap: tileShort, bumpScale: 0.02, roughness: 0.24, clearcoat: 0.55, clearcoatRoughness: 0.18 });
  const floorMat = phys({ map: floorT, bumpMap: floorT, bumpScale: 0.02, roughness: 0.28, clearcoat: 0.45, clearcoatRoughness: 0.22 });

  const pf = mesh(scene, new THREE.PlaneGeometry(hw * 2, hd * 2), floorMat, 0, -depth, 0, false);
  pf.rotation.x = -Math.PI / 2;
  mesh(scene, new THREE.PlaneGeometry(hw * 2, depth), wallTileLong, 0, -depth / 2, -hd, false);
  const frontW = mesh(scene, new THREE.PlaneGeometry(hw * 2, depth), wallTileLong, 0, -depth / 2, hd, false);
  frontW.rotation.y = Math.PI;
  const leftW = mesh(scene, new THREE.PlaneGeometry(hd * 2, depth), wallTileShort, -hw, -depth / 2, 0, false);
  leftW.rotation.y = Math.PI / 2;
  const rightW = mesh(scene, new THREE.PlaneGeometry(hd * 2, depth), wallTileShort, hw, -depth / 2, 0, false);
  rightW.rotation.y = -Math.PI / 2;

  // Underwater chrome pool lights
  const lightRim = phys({ color: "#e0e8ef", roughness: 0.18, metalness: 0.88 });
  const lightLens = phys({ color: "#dcfaff", emissive: "#78e8ff", emissiveIntensity: 0.4, roughness: 0.12, clearcoat: 0.8 });
  for (const lx of [-3.6, 3.6]) {
    mesh(scene, new THREE.CylinderGeometry(0.42, 0.42, 0.08, 18), lightRim, lx, -1.65, -hd + 0.05).rotation.x = Math.PI / 2;
    mesh(scene, new THREE.CylinderGeometry(0.32, 0.32, 0.09, 18), lightLens, lx, -1.65, -hd + 0.06).rotation.x = Math.PI / 2;
  }

  // Travertine stone coping rim framing all 4 edges (non-overlapping corners + elevated above deck to prevent any Z-fighting!)
  const cLongT = travertineTex(5, 0.6), cShortT = travertineTex(3, 0.6);
  const copeLong = phys({ map: cLongT, bumpMap: cLongT, bumpScale: 0.028, roughness: 0.62 });
  const copeShort = phys({ map: cShortT, bumpMap: cShortT, bumpScale: 0.028, roughness: 0.62 });
  const cw = 0.88;
  soft(scene, copeLong, hw * 2 + cw * 2 - 0.16, 0.22, cw, 0, 0.07, -(hd + cw / 2 - 0.08), 0.06);
  soft(scene, copeLong, hw * 2 + cw * 2 - 0.16, 0.22, cw, 0, 0.07, +(hd + cw / 2 - 0.08), 0.06);
  soft(scene, copeShort, cw, 0.22, hd * 2 - 0.18, -(hw + cw / 2 - 0.08), 0.07, 0, 0.06);
  soft(scene, copeShort, cw, 0.22, hd * 2 - 0.18, +(hw + cw / 2 - 0.08), 0.07, 0, 0.06);

  // Gleaming stainless-steel pool ladder (catches PMREM sky reflections!)
  const chrome = phys({ color: "#edf3f8", roughness: 0.12, metalness: 0.94, clearcoat: 0.6 });
  for (const dx of [-0.55, 0.55]) {
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-4.8 + dx, -2.5, -hd + 0.24),
      new THREE.Vector3(-4.8 + dx, 0.95, -hd + 0.24),
      new THREE.Vector3(-4.8 + dx, 1.38, -hd - 0.05),
      new THREE.Vector3(-4.8 + dx, 1.15, -hd - 0.62),
      new THREE.Vector3(-4.8 + dx, 0.08, -hd - 0.68),
    ]);
    mesh(scene, new THREE.TubeGeometry(curve, 24, 0.075, 12), chrome);
  }
  for (const sy of [-0.9, -1.6, -2.3]) {
    soft(scene, phys({ color: "#dce6ee", roughness: 0.24, metalness: 0.72 }), 1.12, 0.1, 0.24, -4.8, sy, -hd + 0.24, 0.03);
  }

  if (p.defaultWater) {
    const wm = phys({ color: "#4fd6f0", roughness: 0.08, metalness: 0.04, clearcoat: 0.9, transparent: true, opacity: 0.68 });
    const w = mesh(scene, new THREE.PlaneGeometry(hw * 2, hd * 2), wm, 0, surfaceY, 0, false);
    w.rotation.x = -Math.PI / 2;
  }

  // 4. Sculpted botanical potted plants on deck corners (real veined leaves!)
  addCinemaPottedPlant(scene, -11.6, 0.0, 6.9, 1.15, 1251);
  addCinemaPottedPlant(scene, -11.8, 0.0, -7.2, 1.2, 1252);
  addCinemaPottedPlant(scene, 11.8, 0.0, -7.2, 1.2, 1253);

  // Poolside lounger + striped patio umbrella
  if (p.furniture) {
    const fx = 10.4, fz = -6.8;
    const frameW = phys({ color: "#f2ece2", roughness: 0.42, clearcoat: 0.2 });
    const cushion = phys({ color: "#3d8fc0", roughness: 0.86, sheen: 0.35, sheenRoughness: 0.75 });
    soft(scene, frameW, 1.7, 0.26, 3.8, fx, 0.56, fz, 0.06);
    soft(scene, cushion, 1.54, 0.22, 2.5, fx, 0.78, fz + 0.45, 0.08);
    const backC = soft(scene, cushion, 1.54, 0.22, 1.45, fx, 1.16, fz - 1.18, 0.08);
    backC.rotation.x = 0.55;
    for (const [lx, lz] of [[-0.7, -1.5], [0.7, -1.5], [-0.7, 1.5], [0.7, 1.5]]) {
      box(scene, frameW, 0.12, 0.52, 0.12, fx + lx, 0.26, fz + lz);
    }
    const ux = 12.2, uz = -6.0;
    mesh(scene, new THREE.CylinderGeometry(0.65, 0.72, 0.26, 20), phys({ color: "#4e545c", roughness: 0.6 }), ux, 0.13, uz);
    mesh(scene, new THREE.CylinderGeometry(0.08, 0.08, 5.2, 12), phys({ color: "#d6dce4", roughness: 0.22, metalness: 0.85 }), ux, 2.6, uz);
    const umbTex = paint(512, 256, (g) => {
      for (let i = 0; i < 8; i++) {
        g.fillStyle = i % 2 === 0 ? "#f6f1e6" : "#d94e3b";
        g.fillRect(i * 64, 0, 64, 256);
      }
    });
    mesh(scene, new THREE.ConeGeometry(3.1, 1.15, 16), phys({ map: umbTex, roughness: 0.82, sheen: 0.25, side: THREE.DoubleSide }), ux, 5.35, uz);
  }

  // 5. Slatted architectural privacy fence casting crisp sunlit stripes across the lawn!
  addCinemaFence(scene, -24, -14.8, 24, -14.8, 4.3, "#e4d8c2", 1270);
  addCinemaFence(scene, -24, -14.8, -24, 18, 4.3, "#e4d8c2", 1271);
  addCinemaFence(scene, 24, -14.8, 24, 18, 4.3, "#e4d8c2", 1272);

  // 6. Lush sculpted garden bushes lining the fence (just like reference!) + real leafy cinema trees behind!
  const rs = rng(1260);
  let seed = 1300;
  for (let x = -21; x <= 21; x += 4.2) {
    addCinemaBush(scene, x + (rs() - 0.5) * 1.2, -13.6 + (rs() - 0.5) * 0.5, 1.05 + rs() * 0.45, seed++);
  }
  for (let x = -26; x <= 26; x += 8.2) {
    addCinemaTree(scene, x + (rs() - 0.5) * 2.2, -18.5 - rs() * 4.5, 0.95 + rs() * 0.45, seed++);
  }
  for (const sx of [-28.0, 28.0]) {
    for (let z = -10; z <= 12; z += 10.5) {
      addCinemaTree(scene, sx + (rs() - 0.5) * 2.0, z + (rs() - 0.5) * 2.0, 0.9 + rs() * 0.35, seed++);
    }
  }
  for (let x = -34; x <= 34; x += 18) {
    buildNeighbourHouse(scene, x + (rs() - 0.5) * 3, -32 - rs() * 6, (rs() - 0.5) * 0.16, seed++);
  }
};
