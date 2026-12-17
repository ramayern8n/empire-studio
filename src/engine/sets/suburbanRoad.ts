// Empire Cinema sunlit suburban boulevard for dog-overtook-car:
// Full PBR asphalt with double-yellow centerlines & white shoulder lines (strictly zero Z-fighting!),
// chamfered yellow-and-black rubber speed bump, concrete curbs & sidewalks, sunlit olive-emerald PBR lawns,
// slatted white picket fences, sculpted botanical trees & bushes (addCinemaTree / addCinemaBush — zero icosahedrons!),
// detailed pastel suburban houses with recessed windows & front porches, and distant rolling green hills.
// Road runs straight along -Z (forward travel) from z = +120 to z = -560.
// Lanes: right lane center x = +5.2, left overtaking lane center x = -5.2.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeAsphaltPbr, makeBrickPbr, makeGrassPbr, makePlasterPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaBush, addCinemaFence, addCinemaTree } from "./cinemaProps";

export type SuburbanRoadParams = {
  /** show yellow-and-black speed bump across the road at bumpZ */
  speedBump: boolean;
  /** z coordinate of the speed bump (default -28) */
  bumpZ: number;
  /** starting z for houses/trees range so short shots build super fast */
  zMin: number;
  zMax: number;
};

export const SUBURBAN_ROAD_DEFAULTS: SuburbanRoadParams = {
  speedBump: true,
  bumpZ: -28,
  zMin: -540,
  zMax: 80,
};

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addMesh = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material,
  x = 0,
  y = 0,
  z = 0,
  cast = true,
  receive = true,
) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = receive;
  p.add(m);
  return m;
};

const addSuburbanHouse = (
  scene: THREE.Object3D,
  x: number,
  z: number,
  facingSign: 1 | -1, // +1 faces +X (house on left side of road), -1 faces -X (house on right side)
  seed: number,
  wallMats: THREE.Material[],
  roofMats: THREE.Material[],
  trimMat: THREE.Material,
  glassMat: THREE.Material,
  doorMats: THREE.Material[],
  porchWood: THREE.Material,
) => {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, 0.14, z);
  g.rotation.y = facingSign > 0 ? Math.PI / 2 : -Math.PI / 2;
  scene.add(g);

  const w = 13.5 + r() * 3.5;
  const h = 8.4 + r() * 2.2;
  const d = 10.5 + r() * 2.0;
  const wall = wallMats[Math.floor(r() * wallMats.length)];
  const roof = roofMats[Math.floor(r() * roofMats.length)];
  const doorMat = doorMats[Math.floor(r() * doorMats.length)];

  // Main house volume + foundation plinth (clean vertical separation, zero Z-fighting)
  const plinthMat = phys({ color: "#8c867e", roughness: 0.92 });
  addMesh(g, new THREE.BoxGeometry(w + 0.3, 0.8, d + 0.3), plinthMat, 0, 0.4, 0, true, true);
  addMesh(g, new THREE.BoxGeometry(w, h, d), wall, 0, 0.8 + h / 2, 0, true, true);

  // Corner trim pilasters (offset outside wall by 0.08 studs -> zero coplanar overlap)
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      addMesh(g, new THREE.BoxGeometry(0.42, h + 0.1, 0.42), trimMat, sx * (w / 2 - 0.1), 0.8 + h / 2, sz * (d / 2 - 0.1), true, false);
    }
  }

  // Gabled pitched roof with clean overhang
  const roofH = 4.2 + r() * 1.4;
  const tri = new THREE.Shape();
  tri.moveTo(-d / 2 - 1.0, 0);
  tri.lineTo(d / 2 + 1.0, 0);
  tri.lineTo(0, roofH);
  tri.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(tri, { depth: w + 1.4, bevelEnabled: false });
  roofGeo.translate(0, 0, -(w + 1.4) / 2);
  const roofM = addMesh(g, roofGeo, roof, 0, 0.8 + h, 0, true, true);
  roofM.rotation.y = Math.PI / 2;

  // Fascia board trim along front eave
  addMesh(g, new THREE.BoxGeometry(w + 1.5, 0.38, 0.24), trimMat, 0, 0.8 + h + 0.08, d / 2 + 0.96, false, false);

  // Chimney on one side
  addMesh(g, new THREE.BoxGeometry(1.5, 3.6, 1.5), plinthMat, (r() < 0.5 ? -1 : 1) * (w * 0.28), 0.8 + h + roofH * 0.55, -1.2, true, true);

  // Front porch + steps + wooden columns + paneled front door
  const porchW = 5.4, porchD = 2.6;
  const frontZ = d / 2;
  addMesh(g, new THREE.BoxGeometry(porchW, 0.55, porchD), porchWood, -w * 0.14, 0.275, frontZ + porchD / 2, true, true);
  addMesh(g, new THREE.BoxGeometry(porchW + 0.5, 0.32, porchD + 0.45), roof, -w * 0.14, 4.95, frontZ + porchD / 2 + 0.1, true, true);
  for (const sx of [-1, 1]) {
    addMesh(g, new THREE.CylinderGeometry(0.16, 0.18, 4.25, 10), trimMat, -w * 0.14 + sx * (porchW / 2 - 0.32), 2.68, frontZ + porchD - 0.25, true, true);
  }
  // Front door with frame (stepped cleanly in Z)
  addMesh(g, new THREE.BoxGeometry(2.05, 3.85, 0.22), trimMat, -w * 0.14, 2.52, frontZ + 0.09, false, true);
  addMesh(g, new THREE.BoxGeometry(1.68, 3.55, 0.22), doorMat, -w * 0.14, 2.48, frontZ + 0.16, false, true);
  addMesh(g, new THREE.SphereGeometry(0.12, 10, 8), phys({ color: "#e5c258", metalness: 0.85, roughness: 0.22 }), -w * 0.14 + 0.58, 2.35, frontZ + 0.34, false, false);

  // Recessed multi-pane windows (two upstairs, one downstairs right) — zero Z-fighting!
  const addWindow = (wx: number, wy: number, ww = 2.2, wh = 2.5) => {
    // Deep frame sitting proudly out from wall
    addMesh(g, new THREE.BoxGeometry(ww + 0.36, wh + 0.36, 0.24), trimMat, wx, wy, frontZ + 0.1, false, true);
    // Dark recessed interior backing
    addMesh(g, new THREE.BoxGeometry(ww, wh, 0.08), phys({ color: "#1d2938", roughness: 0.9 }), wx, wy, frontZ + 0.14, false, false);
    // Reflective glass pane cleanly in front of backing (+0.06)
    addMesh(g, new THREE.BoxGeometry(ww - 0.06, wh - 0.06, 0.04), glassMat, wx, wy, frontZ + 0.2, false, false);
    // Crisp white muntin cross-bars in front of glass (+0.05)
    addMesh(g, new THREE.BoxGeometry(0.11, wh - 0.04, 0.05), trimMat, wx, wy, frontZ + 0.25, false, false);
    addMesh(g, new THREE.BoxGeometry(ww - 0.04, 0.11, 0.05), trimMat, wx, wy, frontZ + 0.25, false, false);
    // Sill ledge
    addMesh(g, new THREE.BoxGeometry(ww + 0.54, 0.18, 0.38), trimMat, wx, wy - wh / 2 - 0.14, frontZ + 0.18, true, true);
  };

  addWindow(w * 0.24, 3.1, 2.5, 2.3);
  if (h > 7.8) {
    addWindow(-w * 0.24, 6.7, 2.1, 2.1);
    addWindow(w * 0.24, 6.7, 2.1, 2.1);
  }
};

export const buildSuburbanRoad = (scene: THREE.Object3D, p: SuburbanRoadParams) => {
  const len = 760;
  const zCenter = -240;

  // 1. Rich PBR asphalt roadway (x in [-11.5, +11.5], y = 0)
  const asp = makeAsphaltPbr("#41464f", 912, 3, 95);
  const roadMat = phys({
    map: asp.map,
    bumpMap: asp.bumpMap,
    bumpScale: 0.032,
    roughnessMap: asp.roughnessMap,
    roughness: 0.88,
  });
  const road = addMesh(scene, new THREE.PlaneGeometry(23.0, len), roadMat, 0, 0, zCenter, false, true);
  road.rotation.x = -Math.PI / 2;

  // 2. Crisp road markings (raised cleanly to y = 0.035 + polygonOffset -> ZERO Z-fighting!)
  const yellowMat = phys({
    color: "#f0b926",
    roughness: 0.58,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  const whiteLineMat = phys({
    color: "#eceee8",
    roughness: 0.62,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  for (const x of [-0.34, 0.34]) {
    addMesh(scene, new THREE.BoxGeometry(0.24, 0.02, len), yellowMat, x, 0.035, zCenter, false, true);
  }
  for (const x of [-10.75, 10.75]) {
    addMesh(scene, new THREE.BoxGeometry(0.24, 0.02, len), whiteLineMat, x, 0.035, zCenter, false, true);
  }

  // 3. Concrete curbs & sidewalks on both sides (clean physical height separation!)
  const conc = makePlasterPbr("#d2cfc7", 930, 2, 95);
  const curbMat = phys({ map: conc.map, bumpMap: conc.bumpMap, bumpScale: 0.025, roughnessMap: conc.roughnessMap, roughness: 0.84 });
  const walkMat = phys({ map: conc.map, bumpMap: conc.bumpMap, bumpScale: 0.02, roughnessMap: conc.roughnessMap, roughness: 0.86, color: "#dcd8cf" });
  for (const s of [-1, 1]) {
    // Raised bevelled curb at x = +-11.95
    addMesh(scene, new THREE.BoxGeometry(0.9, 0.34, len), curbMat, s * 11.95, 0.17, zCenter, true, true);
    // Sidewalk slab cleanly alongside curb (x = +-14.6, top at y = 0.28, zero overlap with curb or lawn!)
    addMesh(scene, new THREE.BoxGeometry(4.4, 0.28, len), walkMat, s * 14.6, 0.14, zCenter, false, true);
  }

  // 4. Natural olive-emerald PBR grass lawns on both sides (start cleanly at |x| = 16.8, y = 0.12)
  const gPbr = makeGrassPbr(715, 22, 96);
  const grassMat = phys({
    map: gPbr.map,
    bumpMap: gPbr.bumpMap,
    bumpScale: 0.04,
    roughnessMap: gPbr.roughnessMap,
    roughness: 0.96,
  });
  for (const s of [-1, 1]) {
    const lawn = addMesh(scene, new THREE.PlaneGeometry(180, len), grassMat, s * (16.8 + 90), 0.12, zCenter, false, true);
    lawn.rotation.x = -Math.PI / 2;
  }

  // 5. Yellow-and-black chamfered rubber speed bump at p.bumpZ!
  if (p.speedBump) {
    const bumpGroup = new THREE.Group();
    bumpGroup.position.set(0, 0, p.bumpZ);
    scene.add(bumpGroup);
    const segCount = 14;
    const totalW = 21.2;
    const segW = totalW / segCount;
    const bYellow = phys({ color: "#f6c11d", roughness: 0.42, clearcoat: 0.18 });
    const bBlack = phys({ color: "#1d2026", roughness: 0.72 });
    const boltMat = phys({ color: "#b6bcc6", metalness: 0.85, roughness: 0.25 });
    for (let i = 0; i < segCount; i++) {
      const sx = -totalW / 2 + (i + 0.5) * segW;
      const mat = i % 2 === 0 ? bYellow : bBlack;
      // Slightly gapped by 0.03 studs between segments -> ZERO coplanar Z-fighting!
      addMesh(bumpGroup, new RoundedBoxGeometry(segW - 0.03, 0.44, 1.75, 4, 0.16), mat, sx, 0.18, 0, true, true);
      for (const bz of [-0.42, 0.42]) {
        addMesh(bumpGroup, new THREE.CylinderGeometry(0.06, 0.06, 0.06, 8), boltMat, sx, 0.41, bz, false, false);
      }
    }
    // Rounded end caps
    for (const s of [-1, 1]) {
      addMesh(bumpGroup, new RoundedBoxGeometry(0.55, 0.34, 1.55, 3, 0.14), bBlack, s * (totalW / 2 + 0.28), 0.14, 0, true, true);
    }
  }

  // 6. Shared house materials (rich PBR palette, zero flat plastic!)
  const pBlue = makePlasterPbr("#a8cde0", 811, 2, 2);
  const pCream = makePlasterPbr("#ece1cc", 812, 2, 2);
  const pSage = makePlasterPbr("#b9ccb0", 813, 2, 2);
  const pPeach = makePlasterPbr("#e5c2a8", 814, 2, 2);
  const pBrick = makeBrickPbr("#a65741", 815, 3, 2);
  const wallMats = [pBlue, pCream, pSage, pPeach, pBrick].map((m) =>
    phys({ map: m.map, bumpMap: m.bumpMap, bumpScale: 0.032, roughnessMap: m.roughnessMap, roughness: 0.88 }),
  );
  const roofMats = ["#464d5c", "#6c4235", "#3b4554", "#59483e"].map((c) => phys({ color: c, roughness: 0.82 }));
  const trimMat = phys({ color: "#f6f3ec", roughness: 0.48 });
  const glassMat = phys({ color: "#6898ba", roughness: 0.08, metalness: 0.22, clearcoat: 0.92, clearcoatRoughness: 0.08 });
  const doorMats = ["#9a3832", "#355c7d", "#456f54", "#7a5234"].map((c) => phys({ color: c, roughness: 0.52 }));
  const woodP = makeWoodPlankPbr("#966844", 820, 2, 1, 6);
  const porchWood = phys({ map: woodP.map, bumpMap: woodP.bumpMap, bumpScale: 0.03, roughnessMap: woodP.roughnessMap, roughness: 0.82 });

  // 7. Suburban neighborhood blocks along zMin .. zMax (both sides of the avenue!)
  const z0 = Math.max(-540, p.zMin);
  const z1 = Math.min(80, p.zMax);

  // White picket fences in clean yard segments + lush botanical trees & bushes + houses!
  const lampPostMat = phys({ color: "#323842", metalness: 0.55, roughness: 0.42 });
  const lampGlobeMat = phys({ color: "#fff8e8", roughness: 0.18, clearcoat: 0.5 });
  const mailMat = phys({ color: "#2d5582", roughness: 0.45, metalness: 0.25 });

  let idx = 0;
  for (let z = z1; z >= z0; z -= 34, idx++) {
    for (const s of [-1, 1] as const) {
      const seed = 3000 + idx * 37 + (s > 0 ? 19 : 0);
      const r = rng(seed);
      const hz = z + (r() - 0.5) * 4;
      const hx = s * (32.0 + r() * 3.0);
      addSuburbanHouse(scene, hx, hz, s > 0 ? -1 : 1, seed, wallMats, roofMats, trimMat, glassMat, doorMats, porchWood);

      // Slatted white picket fence fronting the yard (set cleanly at x = s * 18.6)
      addCinemaFence(scene, s * 18.6, hz - 12.5, s * 18.6, hz + 12.5, 2.25, "#f2efe8", seed + 5);

      // Lush sculpted botanical shade tree on lawn verge (casts dappled shadows across the asphalt!)
      const treeZ = z - 14 + (r() - 0.5) * 4;
      addCinemaTree(scene, s * (20.2 + r() * 2.2), treeZ, 1.75 + r() * 0.55, seed + 11);

      // Secondary deeper backyard tree for lush 3-layer canopy depth
      if (idx % 2 === 0) {
        addCinemaTree(scene, s * (44 + r() * 7), hz + 7, 2.1 + r() * 0.5, seed + 23);
      }

      // Leafy garden bushes framing house & fence
      addCinemaBush(scene, s * 17.7, hz - 14.2, 1.05 + r() * 0.35, seed + 31);
      addCinemaBush(scene, s * 22.8, hz + 9.5, 1.2 + r() * 0.35, seed + 43);

      // Subtle suburban mailbox at the curb (only on alternating lots, well clear of lanes!)
      if (idx % 2 === (s > 0 ? 0 : 1)) {
        const mx = s * 16.4, mz = hz + 15.2;
        addMesh(scene, new THREE.BoxGeometry(0.24, 2.35, 0.24), porchWood, mx, 1.18, mz, true, true);
        addMesh(scene, new RoundedBoxGeometry(0.95, 0.62, 0.58, 3, 0.12), mailMat, mx - s * 0.15, 2.48, mz, true, true);
      }

      // Tall classic boulevard streetlamps every other block (far behind sidewalk at |x| = 17.2 so they NEVER block cameras!)
      if (idx % 2 === 0) {
        const lx = s * 17.2, lz = z + 4;
        addMesh(scene, new THREE.CylinderGeometry(0.14, 0.22, 12.5, 10), lampPostMat, lx, 6.25, lz, true, true);
        addMesh(scene, new THREE.BoxGeometry(2.4, 0.18, 0.18), lampPostMat, lx - s * 1.1, 12.3, lz, true, false);
        addMesh(scene, new THREE.SphereGeometry(0.38, 12, 10), lampGlobeMat, lx - s * 2.1, 12.0, lz, false, false);
      }
    }
  }

  // 8. 3rd depth layer: soft sunlit rolling hills on the horizon & flanks (blends smoothly into CINEMA_DAY fog!)
  const hillMat = phys({ color: "#5e8344", roughness: 0.96 });
  const farHillMat = phys({ color: "#6d8c5a", roughness: 0.98 });
  for (let i = 0; i < 10; i++) {
    const hz = 40 - i * 65;
    for (const s of [-1, 1]) {
      const m = addMesh(scene, new THREE.SphereGeometry(48, 20, 14), hillMat, s * (95 + (i % 3) * 18), -22, hz, false, true);
      m.scale.set(1.2, 0.55 + (i % 3) * 0.12, 1.5);
    }
  }
  // Distant horizon hill chain dead ahead at z = -610
  for (let i = -3; i <= 3; i++) {
    const m = addMesh(scene, new THREE.SphereGeometry(85, 22, 14), farHillMat, i * 68, -32, -620 - Math.abs(i) * 20, false, false);
    m.scale.set(1.5, 0.52 + ((i + 4) % 3) * 0.1, 0.8);
  }
};
