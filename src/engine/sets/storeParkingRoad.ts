// Empire Cinema sunny retail boulevard & BIG DEAL MART storefront (`storeParkingRoad`):
// Full PBR asphalt road along -Z, crisp white shoulder & yellow centerline markings (strictly zero Z-fighting!),
// raised concrete curb & sidewalk, warm stucco-and-brick BIG DEAL MART shopping plaza facade on +X with
// bold yellow-and-red "BIG DEAL MART" rooftop signage, recessed storefront glass windows, sculpted addCinemaTree
// botanical trees & addCinemaBush shrubs casting rich dappled leaf shadows onto the wall & glossy red SUV!
// Road center x = 0, SUV driving lane x = +2.6 heading -Z from z = +20 down to z = -220.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { makeAsphaltPbr, makeBrickPbr, makeGrassPbr, makePlasterPbr } from "../tex/pbr";
import { makeCanvas, toTexture } from "../tex/textures";
import { addCinemaBush, addCinemaTree } from "./cinemaProps";

export type StoreParkingRoadParams = {
  zMin?: number;
  zMax?: number;
};

export const STORE_PARKING_ROAD_DEFAULTS: StoreParkingRoadParams = {
  zMin: -240,
  zMax: 60,
};

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addMesh = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material | THREE.Material[],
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

const makeStoreSignTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 280);
  const grad = g.createLinearGradient(0, 0, 0, 280);
  grad.addColorStop(0, "#ffd82e");
  grad.addColorStop(1, "#f2b814");
  g.fillStyle = grad;
  g.fillRect(0, 0, 1024, 280);

  // Red framing bands
  g.fillStyle = "#d92228";
  g.fillRect(0, 0, 1024, 16);
  g.fillRect(0, 264, 1024, 16);

  // Left red "%" tag emblem
  g.save();
  g.translate(152, 140);
  g.rotate(-0.12);
  g.fillStyle = "#d92228";
  g.beginPath();
  g.roundRect(-86, -62, 172, 124, 18);
  g.fill();
  g.strokeStyle = "#fff6db";
  g.lineWidth = 8;
  g.stroke();
  g.fillStyle = "#ffd82e";
  g.beginPath();
  g.arc(-58, 0, 12, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = "#ffffff";
  g.font = "900 82px Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("%", 16, 4);
  g.restore();

  // Giant "BIG DEAL MART" lettering
  g.font = "900 108px Arial Black, Arial, sans-serif";
  g.textAlign = "left";
  g.textBaseline = "middle";
  g.fillStyle = "rgba(85,12,12,0.24)";
  g.fillText("BIG DEAL", 284, 118);
  g.fillStyle = "#d92228";
  g.fillText("BIG DEAL", 278, 110);

  g.fillStyle = "#1c2a48";
  g.font = "900 50px Arial Black, Arial, sans-serif";
  g.fillText("SUPERMARKET • GIFTS", 282, 206);

  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

export const buildStoreParkingRoad = (scene: THREE.Object3D, p: StoreParkingRoadParams) => {
  const zMin = p.zMin ?? -240;
  const zMax = p.zMax ?? 60;
  const roadLen = zMax - zMin + 120;
  const zMid = (zMin + zMax) / 2;

  // 1. Rich PBR asphalt road (x in [-12, +12], y = 0)
  const asp = makeAsphaltPbr("#3d424b", 717, 3, 46);
  const roadMat = phys({
    map: asp.map,
    bumpMap: asp.bumpMap,
    bumpScale: 0.03,
    roughnessMap: asp.roughnessMap,
    roughness: 0.88,
  });
  const road = addMesh(scene, new THREE.PlaneGeometry(24, roadLen), roadMat, 0, 0, zMid, false, true);
  road.rotation.x = -Math.PI / 2;

  // 2. Crisp road lane markings raised cleanly to y = 0.036 + polygonOffset -> ZERO Z-fighting!
  const whitePaint = phys({ color: "#f2f1ec", roughness: 0.65, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const yellowPaint = phys({ color: "#f0b926", roughness: 0.62, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  for (const sx of [-10.4, 10.4]) {
    addMesh(scene, new THREE.BoxGeometry(0.32, 0.02, roadLen), whitePaint, sx, 0.036, zMid, false, true);
  }
  for (let z = zMax; z >= zMin; z -= 11) {
    addMesh(scene, new THREE.BoxGeometry(0.34, 0.02, 5.2), yellowPaint, -2.8, 0.036, z, false, true);
  }

  // 3. Concrete sidewalks & raised curbs on both sides (y = 0.24)
  const curbPbr = makePlasterPbr("#c4bfb6", 722, 2, 42);
  const sidewalkMat = phys({
    map: curbPbr.map,
    bumpMap: curbPbr.bumpMap,
    bumpScale: 0.02,
    roughness: 0.88,
  });
  addMesh(scene, new THREE.BoxGeometry(10.5, 0.36, roadLen), sidewalkMat, 16.5, 0.18, zMid, false, true);
  addMesh(scene, new THREE.BoxGeometry(5.5, 0.36, roadLen), sidewalkMat, -14.2, 0.18, zMid, false, true);

  // 4. Natural olive-emerald PBR grass verges beyond left sidewalk & distant hills
  const grassPbr = makeGrassPbr(733, 18, 50);
  const grassMat = phys({
    map: grassPbr.map,
    bumpMap: grassPbr.bumpMap,
    bumpScale: 0.035,
    roughnessMap: grassPbr.roughnessMap,
    roughness: 0.92,
  });
  const leftGrass = addMesh(scene, new THREE.PlaneGeometry(140, roadLen), grassMat, -86, 0.04, zMid, false, true);
  leftGrass.rotation.x = -Math.PI / 2;

  // 5. BIG DEAL MART Storefront Building along right side (x = +19.5 .. +42, facing -X toward the road!)
  const wallPbr = makePlasterPbr("#dfd0b8", 741, 24, 4);
  const stuccoMat = phys({
    map: wallPbr.map,
    bumpMap: wallPbr.bumpMap,
    bumpScale: 0.03,
    roughnessMap: wallPbr.roughnessMap,
    roughness: 0.86,
  });
  const brickPbr = makeBrickPbr("#98503c", 742, 28, 1.4);
  const brickMat = phys({
    map: brickPbr.map,
    bumpMap: brickPbr.bumpMap,
    bumpScale: 0.04,
    roughness: 0.9,
  });
  const blueTrim = phys({ color: "#2b5ea8", roughness: 0.45, clearcoat: 0.25 });
  const darkMetal = phys({ color: "#2a303a", roughness: 0.4, metalness: 0.55 });
  const glassMat = phys({ color: "#5880a8", roughness: 0.08, metalness: 0.25, clearcoat: 0.92 });
  const warmInterior = phys({ color: "#f6e7c8", emissive: "#ffe4b0", emissiveIntensity: 0.22, roughness: 0.8 });
  const signMat = phys({ map: makeStoreSignTex(), roughness: 0.34, clearcoat: 0.2 });

  const bLen = roadLen - 20;
  // Main plaza building volume (x = 19.5 front face -> center at 31.5, width 24)
  addMesh(scene, new THREE.BoxGeometry(24, 17.5, bLen), stuccoMat, 31.5, 8.75, zMid, true, true);
  // Brick base wainscot (cleanly proud on -X by 0.14 studs -> ZERO Z-fighting)
  addMesh(scene, new THREE.BoxGeometry(0.32, 2.8, bLen), brickMat, 19.42, 1.4, zMid, true, true);
  // Crisp blue architectural roofline parapet band & lower accent molding
  addMesh(scene, new THREE.BoxGeometry(0.65, 1.55, bLen + 0.4), blueTrim, 19.35, 17.0, zMid, true, true);
  addMesh(scene, new THREE.BoxGeometry(0.38, 0.36, bLen + 0.2), blueTrim, 19.4, 2.95, zMid, false, true);

  // Repeating storefront bays along the building (windows, recessed displays, BIG DEAL signs, pilasters!)
  for (let bz = zMax - 12; bz >= zMin + 12; bz -= 44) {
    // Structural stucco pilasters framing each bay
    addMesh(scene, new THREE.BoxGeometry(0.75, 16.4, 1.4), stuccoMat, 19.25, 8.2, bz - 22, true, true);

    // Big yellow-and-red "BIG DEAL" storefront sign proudly mounted on upper facade
    addMesh(scene, new RoundedBoxGeometry(0.55, 5.4, 18.8, 2, 0.12), darkMetal, 19.1, 13.0, bz, true, true);
    const signFace = addMesh(scene, new THREE.PlaneGeometry(18.2, 4.95), signMat, 18.78, 13.0, bz, false, false);
    signFace.rotation.y = -Math.PI / 2;

    // Wide recessed glass display window bay (strictly stepped in X -> ZERO Z-fighting)
    for (const wz of [bz - 8.5, bz + 8.5]) {
      // Outer aluminum frame
      addMesh(scene, new THREE.BoxGeometry(0.42, 6.2, 11.4), darkMetal, 19.34, 6.1, wz, true, true);
      // Warm lit interior shop backing behind glass
      addMesh(scene, new THREE.BoxGeometry(0.1, 5.6, 10.8), warmInterior, 19.36, 6.1, wz, false, false);
      // Reflective glass pane cleanly in front (-X) of backing
      addMesh(scene, new THREE.BoxGeometry(0.06, 5.55, 10.75), glassMat, 19.22, 6.1, wz, false, false);
      // Vertical mullions proud of glass
      for (const dz of [-3.6, 0, 3.6]) {
        addMesh(scene, new THREE.BoxGeometry(0.12, 5.7, 0.16), darkMetal, 19.12, 6.1, wz + dz, false, false);
      }
      // Subtle storefront awning canopy casting real sun shadow!
      const awn = addMesh(scene, new THREE.BoxGeometry(2.2, 0.22, 11.8), blueTrim, 18.4, 9.45, wz, true, true);
      awn.rotation.z = 0.24;
    }
  }

  // 6. Sculpted botanical trees & bushes along BOTH sides of the boulevard!
  // On the left (-X, sun side!) tall trees sit cleanly behind the SUV camera path (x = -21) so NO leaf ever swipes the lens,
  // while still casting gorgeous dappled sunlight leaf shadows across the asphalt, red SUV, and store wall!
  let seed = 801;
  for (let tz = zMax - 6; tz >= zMin + 6; tz -= 24) {
    // Left side trees (clear of S4 camera at x ~ -12.. -9!)
    addCinemaTree(scene, -21.0, tz, 1.45 + (seed % 3) * 0.12, seed++);
    addCinemaBush(scene, -18.5, tz + 9.5, 1.15, seed++);
    // Right sidewalk ornamental trees & shrubs in clean gaps between store signs
    addCinemaTree(scene, 14.4, tz - 10, 1.08, seed++);
    addCinemaBush(scene, 15.2, tz - 3, 0.95, seed++);
  }

  // Modern retail boulevard lamp posts along sidewalk
  const poleMat = phys({ color: "#2d333d", roughness: 0.35, metalness: 0.72 });
  const lampLens = phys({ color: "#fff8e8", roughness: 0.2, clearcoat: 0.8 });
  for (let lz = zMax - 18; lz >= zMin + 18; lz -= 38) {
    addMesh(scene, new THREE.CylinderGeometry(0.18, 0.24, 11.8, 10), poleMat, 12.6, 5.9, lz, true, false);
    addMesh(scene, new THREE.BoxGeometry(2.1, 0.18, 0.22), poleMat, 11.6, 11.7, lz, true, false);
    addMesh(scene, new RoundedBoxGeometry(1.1, 0.28, 0.55, 2, 0.06), lampLens, 10.65, 11.55, lz, false, false);
  }
};
