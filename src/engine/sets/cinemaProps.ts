// Reusable Empire Cinema world-dressing helpers: sculpted botanical trees & bushes (NO faceted icosahedron
// soccer-ball trees!), veined potted plants, bevelled cedar/white fences, recessed architectural windows, and
// practical glowing lamps. Every new set should compose from these + src/engine/tex/pbr.ts!
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeLeafPbr, makeWoodPlankPbr } from "../tex/pbr";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

let CACHED_LEAF_GEO: THREE.BufferGeometry | null = null;
const getLeafGeo = () => {
  if (CACHED_LEAF_GEO) return CACHED_LEAF_GEO;
  const sh = new THREE.Shape();
  sh.moveTo(0, 0);
  sh.bezierCurveTo(0.42, 0.16, 0.56, 0.62, 0.44, 1.05);
  sh.bezierCurveTo(0.32, 1.38, 0.12, 1.56, 0, 1.66);
  sh.bezierCurveTo(-0.12, 1.56, -0.32, 1.38, -0.44, 1.05);
  sh.bezierCurveTo(-0.56, 0.62, -0.42, 0.16, 0, 0);
  const geo = new THREE.ShapeGeometry(sh, 8);
  const pa = geo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < pa.count; i++) {
    const x = pa.getX(i), y = pa.getY(i);
    pa.setZ(i, -Math.pow(y / 1.66, 1.8) * 0.32 + x * x * 0.28);
  }
  geo.computeVertexNormals();
  return (CACHED_LEAF_GEO = geo);
};

let CACHED_LEAF_MAT: THREE.MeshPhysicalMaterial | null = null;
const getLeafMat = () => {
  if (CACHED_LEAF_MAT) return CACHED_LEAF_MAT;
  const pbr = makeLeafPbr(521);
  return (CACHED_LEAF_MAT = phys({
    map: pbr.map,
    bumpMap: pbr.bumpMap,
    bumpScale: 0.035,
    roughness: 0.38,
    clearcoat: 0.32,
    clearcoatRoughness: 0.32,
    side: THREE.DoubleSide,
  }));
};

/** Lush sculpted botanical tree (curved tapered trunk + main boughs + 110 instanced curved leaves — zero faceted balls!). */
export function addCinemaTree(scene: THREE.Object3D, x: number, z: number, k = 1, seed = 101) {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  scene.add(g);

  const barkPbr = makeWoodPlankPbr("#593e2b", seed + 7, 1, 2, 4);
  const bark = phys({ map: barkPbr.map, bumpMap: barkPbr.bumpMap, bumpScale: 0.04, roughness: 0.92 });

  // Slightly curved organic trunk
  const leanX = (r() - 0.5) * 0.6 * k, leanZ = (r() - 0.5) * 0.6 * k;
  const trunkCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(leanX * 0.4, 2.2 * k, leanZ * 0.4),
    new THREE.Vector3(leanX, 4.8 * k, leanZ),
  ]);
  const trunk = new THREE.Mesh(new THREE.TubeGeometry(trunkCurve, 10, 0.38 * k, 10), bark);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  g.add(trunk);

  // 4 organic spreading boughs
  const tips: THREE.Vector3[] = [new THREE.Vector3(leanX, 5.8 * k, leanZ)];
  for (let b = 0; b < 4; b++) {
    const ang = (b / 4) * Math.PI * 2 + r() * 0.7;
    const reach = (1.6 + r() * 1.1) * k;
    const tip = new THREE.Vector3(leanX + Math.cos(ang) * reach, (5.2 + r() * 1.5) * k, leanZ + Math.sin(ang) * reach);
    tips.push(tip);
    const bc = new THREE.CatmullRomCurve3([
      new THREE.Vector3(leanX * 0.8, 3.6 * k, leanZ * 0.8),
      new THREE.Vector3(leanX + Math.cos(ang) * reach * 0.55, 4.7 * k, leanZ + Math.sin(ang) * reach * 0.55),
      tip,
    ]);
    const bm = new THREE.Mesh(new THREE.TubeGeometry(bc, 6, 0.16 * k, 8), bark);
    bm.castShadow = true;
    g.add(bm);
  }

  // Dense organic canopy of 165 instanced curved glossy leaves clustered around bough tips!
  const N = 165;
  const leaves = new THREE.InstancedMesh(getLeafGeo(), getLeafMat(), N);
  leaves.castShadow = true;
  leaves.receiveShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eul = new THREE.Euler(), scl = new THREE.Vector3();
  const tints = ["#3f752d", "#518a36", "#336325", "#639c40", "#497f32"];
  for (let i = 0; i < N; i++) {
    const center = tips[i % tips.length];
    const rad = (0.35 + Math.pow(r(), 0.65) * 2.25) * k;
    const th = r() * Math.PI * 2, ph = (r() - 0.35) * Math.PI * 0.85;
    const px = center.x + Math.cos(th) * Math.cos(ph) * rad;
    const py = center.y + Math.sin(ph) * rad * 0.75 + 0.35 * k;
    const pz = center.z + Math.sin(th) * Math.cos(ph) * rad;
    eul.set(0.35 + (r() - 0.5) * 1.4, r() * Math.PI * 2, (r() - 0.5) * 1.2);
    q.setFromEuler(eul);
    const ls = (0.78 + r() * 0.55) * k;
    scl.set(ls * 0.9, ls, ls);
    m4.compose(new THREE.Vector3(px, py, pz), q, scl);
    leaves.setMatrixAt(i, m4);
    leaves.setColorAt(i, new THREE.Color(tints[Math.floor(r() * tints.length)]));
  }
  g.add(leaves);
  return g;
}

/** Lush sculpted leafy garden bush / hedge shrub casting delicate real leaf shadows! */
export function addCinemaBush(scene: THREE.Object3D, x: number, z: number, k = 1, seed = 202) {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  scene.add(g);

  const stemMat = phys({ color: "#4b3826", roughness: 0.92 });
  for (let s = 0; s < 5; s++) {
    const a = (s / 5) * Math.PI * 2 + r() * 0.4;
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03 * k, 0.05 * k, 1.4 * k, 6), stemMat);
    m.position.set(Math.cos(a) * 0.25 * k, 0.65 * k, Math.sin(a) * 0.25 * k);
    m.rotation.set(Math.sin(a) * 0.35, 0, -Math.cos(a) * 0.35);
    m.castShadow = true;
    g.add(m);
  }

  const N = 42;
  const leaves = new THREE.InstancedMesh(getLeafGeo(), getLeafMat(), N);
  leaves.castShadow = true;
  leaves.receiveShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eul = new THREE.Euler(), scl = new THREE.Vector3();
  const tints = ["#487a32", "#5c903c", "#3a6928", "#6d9e44"];
  for (let i = 0; i < N; i++) {
    const a = r() * Math.PI * 2, rad = (0.15 + r() * 0.72) * k, h = (0.35 + r() * 1.15) * k;
    eul.set(0.45 + (r() - 0.5) * 1.1, a + Math.PI / 2, (r() - 0.5) * 0.7);
    q.setFromEuler(eul);
    const ls = (0.32 + r() * 0.26) * k;
    scl.set(ls, ls, ls);
    m4.compose(new THREE.Vector3(Math.cos(a) * rad, h, Math.sin(a) * rad), q, scl);
    leaves.setMatrixAt(i, m4);
    leaves.setColorAt(i, new THREE.Color(tints[Math.floor(r() * tints.length)]));
  }
  g.add(leaves);
  return g;
}

/** Sculpted terracotta potted tropical plant (casts crisp natural leaf shadows indoors or on decks!). */
export function addCinemaPottedPlant(scene: THREE.Object3D, x: number, y: number, z: number, k = 1, seed = 303) {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, y, z);
  scene.add(g);

  const potMat = phys({ color: "#c26c48", roughness: 0.65, clearcoat: 0.12, side: THREE.DoubleSide });
  // Open-ended pot + recessed soil disc (y = 0.78*k, well below rim 0.88*k) -> physically impossible to z-fight!
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.56 * k, 0.42 * k, 0.88 * k, 24, 1, true), potMat);
  pot.position.y = 0.44 * k; pot.castShadow = true; pot.receiveShadow = true; g.add(pot);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.56 * k, 0.055 * k, 12, 24), potMat);
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.86 * k; rim.castShadow = true; g.add(rim);
  const soil = new THREE.Mesh(new THREE.CylinderGeometry(0.51 * k, 0.48 * k, 0.12 * k, 20), phys({ color: "#362418", roughness: 0.96 }));
  soil.position.y = 0.74 * k; g.add(soil);

  const stemMat = phys({ color: "#2d602a", roughness: 0.65 });
  const lGeo = getLeafGeo(), lMat = getLeafMat();
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + r() * 0.25;
    const reach = (0.48 + r() * 0.42) * k;
    const h = (0.95 + r() * 0.72) * k;
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0.84 * k, 0),
      new THREE.Vector3(Math.cos(a) * reach * 0.45, 0.84 * k + h * 0.76, Math.sin(a) * reach * 0.45),
      new THREE.Vector3(Math.cos(a) * reach, 0.84 * k + h, Math.sin(a) * reach),
    ]);
    const st = new THREE.Mesh(new THREE.TubeGeometry(curve, 8, 0.025 * k, 6), stemMat);
    st.castShadow = true; g.add(st);
    const lf = new THREE.Mesh(lGeo, lMat);
    lf.position.set(Math.cos(a) * reach, 0.84 * k + h, Math.sin(a) * reach);
    lf.scale.setScalar((0.52 + r() * 0.24) * k);
    lf.rotation.set(0.45 + (r() - 0.5) * 0.25, -a + Math.PI / 2, (r() - 0.5) * 0.3);
    lf.castShadow = true; lf.receiveShadow = true; g.add(lf);
  }
  return g;
}

/** Architectural slatted picket/privacy fence with individual gaps so sunlight casts crisp striped shadows! */
export function addCinemaFence(
  scene: THREE.Object3D,
  x0: number,
  z0: number,
  x1: number,
  z1: number,
  h = 4.2,
  color = "#e6dcc8",
  seed = 404,
) {
  const r = rng(seed);
  const L = Math.hypot(x1 - x0, z1 - z0);
  const ang = -Math.atan2(z1 - z0, x1 - x0);
  const g = new THREE.Group();
  g.position.set(x0, 0, z0);
  g.rotation.y = ang;
  scene.add(g);

  const pbr = makeWoodPlankPbr(color, seed + 13, 1, 1, 4);
  const mat = phys({ map: pbr.map, bumpMap: pbr.bumpMap, bumpScale: 0.025, roughness: 0.78 });
  const n = Math.max(2, Math.round(L / 0.58));
  const slatGeo = new RoundedBoxGeometry(0.44, h, 0.11, 2, 0.02);
  for (let i = 0; i <= n; i++) {
    const m = new THREE.Mesh(slatGeo, mat);
    m.position.set((i / n) * L, h / 2 + (r() - 0.5) * 0.04, 0);
    m.castShadow = true; m.receiveShadow = true;
    g.add(m);
  }
  for (const ry of [0.75, h - 0.75]) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(L, 0.22, 0.16), mat);
    rail.position.set(L / 2, ry, -0.1); rail.castShadow = true; rail.receiveShadow = true; g.add(rail);
  }
  const posts = Math.max(2, Math.ceil(L / 6));
  for (let i = 0; i <= posts; i++) {
    const px = (i / posts) * L;
    const p = new THREE.Mesh(new RoundedBoxGeometry(0.36, h + 0.35, 0.36, 2, 0.03), mat);
    p.position.set(px, (h + 0.35) / 2, -0.05); p.castShadow = true; p.receiveShadow = true; g.add(p);
  }
  return g;
}
