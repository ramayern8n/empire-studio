// Empire Cinema benchmark set: sunlit living room with full PBR textures (albedo + bump + roughness),
// vertical-ribbed warm wallpaper catching angled window light & crisp potted monstera leaf shadows,
// travertine/oak tiled floor with grout relief, recessed modern window with reflective glass & sunlit outdoor bokeh,
// distressed leather & carved walnut armchair with plush brocade cushions, and honey-oak side table.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeFloorTilePbr, makeLeafPbr, makeLeatherPbr, makeRibbedWallPbr } from "../tex/pbr";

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
const soft = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.22) =>
  mesh(p, new RoundedBoxGeometry(w, h, d, 5, r), mat, x, y, z);

const warmWoodPbr = (base: string, grain: string, seed: number) => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  const r = rng(seed);
  g.fillStyle = base;
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 180; i++) {
    const y = r() * 512, a = r() * 6.28;
    g.strokeStyle = grain;
    g.globalAlpha = 0.16 + r() * 0.32;
    g.lineWidth = 1 + r() * 3;
    g.beginPath();
    for (let x = 0; x <= 512; x += 32) {
      const yy = y + Math.sin(x * 0.015 + a) * 6;
      if (x) g.lineTo(x, yy);
      else g.moveTo(x, yy);
    }
    g.stroke();
  }
  g.globalAlpha = 1;
  const t = toTexture(canvas);
  t.anisotropy = 8;
  return phys({ map: t, bumpMap: t, bumpScale: 0.025, roughness: 0.36, clearcoat: 0.32, clearcoatRoughness: 0.28 });
};

const brocadePillowTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  const r = rng(888);
  g.fillStyle = "#5c4a38";
  g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "#b89f74";
  g.lineWidth = 14;
  g.strokeRect(28, 28, 456, 456);
  g.strokeStyle = "#d4bc8c";
  g.lineWidth = 5;
  g.strokeRect(52, 52, 408, 408);
  // Subtle damask botanical medallion
  g.fillStyle = "rgba(212,188,140,0.28)";
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    g.beginPath();
    g.ellipse(256 + Math.cos(a) * 68, 256 + Math.sin(a) * 68, 36, 18, a, 0, 7);
    g.fill();
  }
  for (let i = 0; i < 5000; i++) {
    g.fillStyle = r() < 0.5 ? "rgba(255,245,220,0.08)" : "rgba(20,12,6,0.1)";
    g.fillRect(r() * 512, r() * 512, 3, 2);
  }
  return toTexture(canvas);
};

const outdoorBokehTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  const sky = g.createLinearGradient(0, 0, 0, 512);
  sky.addColorStop(0, "#6fa4be");
  sky.addColorStop(0.55, "#8cb8c8");
  sky.addColorStop(1, "#72999e");
  g.fillStyle = sky;
  g.fillRect(0, 0, 512, 512);
  // Soft sunlit window glass diagonal sheen & atmospheric outdoor blur
  const sheen = g.createLinearGradient(0, 0, 512, 512);
  sheen.addColorStop(0, "rgba(255,250,238,0.24)");
  sheen.addColorStop(0.45, "rgba(255,255,255,0.04)");
  sheen.addColorStop(0.75, "rgba(255,245,220,0.16)");
  sheen.addColorStop(1, "rgba(40,65,80,0.18)");
  g.fillStyle = sheen;
  g.fillRect(0, 0, 512, 512);
  // Subtle soft distant foliage bokeh
  const r = rng(991);
  for (let i = 0; i < 16; i++) {
    const x = r() * 512, y = 320 + r() * 190, rad = 45 + r() * 65;
    const b = g.createRadialGradient(x, y, 0, x, y, rad);
    b.addColorStop(0, "rgba(180,218,175,0.24)");
    b.addColorStop(1, "rgba(120,165,130,0)");
    g.fillStyle = b;
    g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
  }
  return toTexture(canvas);
};

/** Sculpted curved tropical leaf mesh (real botanical silhouette — casts crisp natural leaf shadows!) */
const makeCurvedLeafGeo = () => {
  const sh = new THREE.Shape();
  sh.moveTo(0, 0);
  sh.bezierCurveTo(0.42, 0.16, 0.56, 0.62, 0.44, 1.05);
  sh.bezierCurveTo(0.32, 1.38, 0.12, 1.56, 0, 1.66);
  sh.bezierCurveTo(-0.12, 1.56, -0.32, 1.38, -0.44, 1.05);
  sh.bezierCurveTo(-0.56, 0.62, -0.42, 0.16, 0, 0);
  const geo = new THREE.ShapeGeometry(sh, 10);
  const pa = geo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < pa.count; i++) {
    const x = pa.getX(i), y = pa.getY(i);
    // Gentle arch downward along length + slight cup across width
    const arch = -Math.pow(y / 1.66, 1.8) * 0.34;
    const cup = (x * x) * 0.32;
    pa.setZ(i, arch + cup);
  }
  geo.computeVertexNormals();
  return geo;
};

export type ChocoLivingCinemaParams = { chair?: boolean; plant?: boolean };

export const buildChocoLivingCinema = (scene: THREE.Object3D, p: ChocoLivingCinemaParams = {}) => {
  const showChair = p.chair !== false;
  const showPlant = p.plant !== false;
  const wallZ = -4.2;

  // 1. Travertine/wood tiled floor with real grout bump & satin roughness map
  const fl = makeFloorTilePbr(305, 5, 5);
  const floorMat = phys({
    map: fl.map,
    bumpMap: fl.bumpMap,
    bumpScale: 0.045,
    roughnessMap: fl.roughnessMap,
    roughness: 0.82,
    clearcoat: 0.18,
    clearcoatRoughness: 0.38,
  });
  mesh(scene, new THREE.PlaneGeometry(34, 30), floorMat, 0, 0, 4, false).rotation.x = -Math.PI / 2;

  // 2. Fine vertical-ribbed cream plaster back wall & side walls catching grazing window sun!
  const wp = makeRibbedWallPbr(208, 6, 3);
  const wallMat = phys({
    map: wp.map,
    bumpMap: wp.bumpMap,
    bumpScale: 0.032,
    roughnessMap: wp.roughnessMap,
    roughness: 0.88,
  });
  mesh(scene, new THREE.PlaneGeometry(34, 16), wallMat, 0, 8, wallZ, false);
  const lw = mesh(scene, new THREE.PlaneGeometry(28, 16), wallMat, -11, 8, 2, false);
  lw.rotation.y = Math.PI / 2;
  const rw = mesh(scene, new THREE.PlaneGeometry(28, 16), wallMat, 11, 8, 2, false);
  rw.rotation.y = -Math.PI / 2;
  const ceil = mesh(scene, new THREE.PlaneGeometry(34, 28), phys({ color: "#f6efe4", roughness: 0.92 }), 0, 14, 2, false);
  ceil.rotation.x = Math.PI / 2;

  // Crisp satin architectural baseboard
  const trimMat = phys({ color: "#f2ece2", roughness: 0.38, clearcoat: 0.16 });
  box(scene, trimMat, 34, 0.52, 0.2, 0, 0.26, wallZ + 0.1);

  // 3. Large recessed sunlit architectural window right behind Brian (matching ref_hi_living.png!)
  const wx = 1.35, wy = 6.2, ww = 5.6, wh = 6.6;
  const viewTex = outdoorBokehTex();
  mesh(
    scene,
    new THREE.PlaneGeometry(ww, wh),
    phys({ map: viewTex, emissive: "#ffffff", emissiveMap: viewTex, emissiveIntensity: 0.42, roughness: 0.12, metalness: 0.08, clearcoat: 0.85 }),
    wx, wy, wallZ + 0.05, false,
  );
  // Deep recessed architectural white window casing (real shadows in the reveal!)
  for (const [dx, dy, w, h, d] of [
    [0, wh / 2 + 0.22, ww + 0.92, 0.44, 0.42],
    [0, -wh / 2 - 0.22, ww + 0.96, 0.44, 0.48],
    [-ww / 2 - 0.22, 0, 0.44, wh + 0.44, 0.42],
    [ww / 2 + 0.22, 0, 0.44, wh + 0.44, 0.42],
  ]) {
    soft(scene, trimMat, w, h, d, wx + dx, wy + dy, wallZ + 0.16, 0.04);
  }
  // Subtle dark grey inner aluminium window sash
  const sashMat = phys({ color: "#5e6870", roughness: 0.35, metalness: 0.45 });
  for (const [dx, dy, w, h] of [
    [0, wh / 2 - 0.06, ww, 0.14],
    [0, -wh / 2 + 0.06, ww, 0.14],
    [-ww / 2 + 0.06, 0, 0.14, wh],
    [ww / 2 - 0.06, 0, 0.14, wh],
  ]) {
    box(scene, sashMat, w, h, 0.18, wx + dx, wy + dy, wallZ + 0.12);
  }

  // 4. Rich vintage leather + carved walnut armchair with brocade cushions (hero furniture!)
  if (showChair) {
  const lPbr = makeLeatherPbr("#4a2818", 412);
  const leatherMat = phys({
    map: lPbr.map,
    bumpMap: lPbr.bumpMap,
    bumpScale: 0.04,
    roughnessMap: lPbr.roughnessMap,
    roughness: 0.72,
    clearcoat: 0.22,
    clearcoatRoughness: 0.35,
  });
  const carvedWood = warmWoodPbr("#5a321a", "#2a1206", 418);
  const brocade = phys({ map: brocadePillowTex(), bumpMap: brocadePillowTex(), bumpScale: 0.025, roughness: 0.88, sheen: 0.45, sheenRoughness: 0.72 });
  const cz = -1.1;

  for (const [lx, lz] of [[-1.82, cz - 1.25], [1.82, cz - 1.25], [-1.82, cz + 1.1], [1.82, cz + 1.1]]) {
    mesh(scene, new THREE.CylinderGeometry(0.14, 0.07, 0.56, 16), carvedWood, lx, 0.28, lz);
  }
  // Carved wood base rail & ornate curved arm fronts
  soft(scene, carvedWood, 4.2, 0.42, 2.85, 0, 0.72, cz - 0.08, 0.12);
  soft(scene, leatherMat, 3.2, 0.72, 2.55, 0, 1.28, cz + 0.05, 0.28);
  for (const s of [-1, 1]) {
    soft(scene, leatherMat, 0.85, 1.5, 2.85, s * 2.02, 1.58, cz - 0.06, 0.34);
    const scroll = mesh(scene, new THREE.CylinderGeometry(0.42, 0.42, 2.82, 22), leatherMat, s * 2.02, 2.24, cz - 0.06);
    scroll.rotation.x = Math.PI / 2;
    // Carved walnut front scroll trim on armrests
    const frontCap = mesh(scene, new THREE.TorusGeometry(0.36, 0.075, 12, 24), carvedWood, s * 2.02, 2.22, cz + 1.34);
    frontCap.castShadow = true;
  }
  const back = soft(scene, leatherMat, 3.65, 2.8, 0.88, 0, 2.68, cz - 1.25, 0.38);
  back.rotation.x = -0.14;
  // Plush brocade accent throw pillows tucked on both sides of armchair!
  const pR = soft(scene, brocade, 1.25, 1.25, 0.42, 1.28, 2.15, cz - 0.52, 0.18);
  pR.rotation.set(-0.18, -0.35, -0.14);
  const pL = soft(scene, brocade, 1.25, 1.25, 0.42, -1.28, 2.15, cz - 0.52, 0.18);
  pL.rotation.set(-0.18, 0.35, 0.14);
  }

  // 5. Honey-oak side table + sculpted botanical plant on the left (casts DRAMATIC real leaf shadows onto the ribbed wall!)
  if (showPlant) {
  const tx = -3.65, tz = -0.55;
  const oakTableMat = warmWoodPbr("#b0783e", "#6b4018", 425);
  soft(scene, oakTableMat, 2.15, 0.14, 2.15, tx, 2.18, tz, 0.04);
  soft(scene, oakTableMat, 1.92, 0.1, 1.92, tx, 0.58, tz, 0.03);
  for (const [dx, dz] of [[-0.86, -0.86], [0.86, -0.86], [-0.86, 0.86], [0.86, 0.86]]) {
    soft(scene, oakTableMat, 0.16, 2.15, 0.16, tx + dx, 1.08, tz + dz, 0.03);
  }
  // Ceramic matte-terracotta planter + sculpted veined botanical leaves positioned so angled sunlight throws crisp leaf shadows on wall!
  const potMat = phys({ color: "#c26c48", roughness: 0.65, clearcoat: 0.12 });
  mesh(scene, new THREE.CylinderGeometry(0.56, 0.42, 0.88, 26), potMat, tx + 0.1, 2.68, tz);
  mesh(scene, new THREE.TorusGeometry(0.56, 0.055, 12, 26), potMat, tx + 0.1, 3.10, tz).rotation.x = Math.PI / 2;
  mesh(scene, new THREE.CylinderGeometry(0.5, 0.5, 0.08, 18), phys({ color: "#362418", roughness: 0.96 }), tx + 0.1, 3.08, tz, false);

  const leafPbr = makeLeafPbr(512);
  const leafMat = phys({
    map: leafPbr.map,
    bumpMap: leafPbr.bumpMap,
    bumpScale: 0.04,
    roughness: 0.34,
    clearcoat: 0.42,
    clearcoatRoughness: 0.25,
    side: THREE.DoubleSide,
  });
  const stemMat = phys({ color: "#2d602a", roughness: 0.65 });
  const leafGeo = makeCurvedLeafGeo();
  const lr = rng(518);
  const leafConfigs: [number, number, number, number][] = [
    [0.15, 1.35, 0.65, 0.95], [0.75, 1.65, 0.85, 1.05], [1.35, 1.25, 0.55, 0.85],
    [2.15, 1.55, 0.78, 0.98], [2.95, 1.30, 0.68, 0.88], [3.85, 1.72, 0.82, 1.02],
    [4.65, 1.18, 0.60, 0.84], [5.45, 1.52, 0.72, 0.94], [0.45, 0.95, 0.48, 0.76],
    [1.85, 1.05, 0.52, 0.80], [3.35, 0.98, 0.46, 0.74], [5.05, 1.02, 0.50, 0.78],
  ];
  for (const [ang, h, reach, sc] of leafConfigs) {
    const px = tx + 0.1, py = 3.08, pz = tz;
    const tipX = px + Math.cos(ang) * reach, tipY = py + h, tipZ = pz + Math.sin(ang) * reach;
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(px, py, pz),
      new THREE.Vector3(px + Math.cos(ang) * reach * 0.45, py + h * 0.78, pz + Math.sin(ang) * reach * 0.45),
      new THREE.Vector3(tipX, tipY, tipZ),
    ]);
    mesh(scene, new THREE.TubeGeometry(curve, 10, 0.028, 6), stemMat, 0, 0, 0, true);
    const leaf = mesh(scene, leafGeo, leafMat, tipX, tipY, tipZ, true);
    leaf.scale.setScalar(sc * 0.72);
    leaf.rotation.set(0.45 + (lr() - 0.5) * 0.25, -ang + Math.PI / 2, (lr() - 0.5) * 0.3);
  }
  }

  // Very gentle warm floor bounce (no chalky wash on shoes!)
  const bounceLight = new THREE.PointLight("#ffd6a8", 2.2, 12, 2.0);
  bounceLight.position.set(-1.5, 2.2, 3.6);
  scene.add(bounceLight);
};
