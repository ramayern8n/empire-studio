// Sunlit daytime living room for funny-choco-pool:
// Warm honey-oak plank floor, woven area rug, cream panelled wainscot walls, large sunlit window with sheer
// curtains & green garden view outside, rich tufted espresso leather armchair (centre at x=0, z=-1.2),
// walnut end table with a lush potted monstera on the left, framed art, and warm brass floor lamp on the right.
// Camera side is +z. Seeded procedural textures (no Math.random).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";

export type ChocoLivingParams = {
  /** show the armchair (default true) */
  chair: boolean;
  /** show the side table and potted plant (default true) */
  plant: boolean;
};
export const CHOCO_LIVING_DEFAULTS: ChocoLivingParams = { chair: true, plant: true };
export const CHAIR_SEAT = { x: 0, y: 1.55, z: -1.1 };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8, metalness = 0) => std({ color, roughness, metalness });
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
  mesh(p, new RoundedBoxGeometry(w, h, d, 4, r), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  return toTexture(canvas, [rx, ry]);
};

const oakWood = (base: string, grain: string, seed: number, rx = 1, ry = 1) =>
  paint(512, 512, (g) => {
    const r = rng(seed);
    g.fillStyle = base;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 160; i++) {
      const y = r() * 512;
      const a = r() * 6.28;
      g.strokeStyle = grain;
      g.globalAlpha = 0.14 + r() * 0.34;
      g.lineWidth = 1 + r() * 3.2;
      g.beginPath();
      for (let x = 0; x <= 512; x += 32) {
        const yy = y + Math.sin(x * 0.012 + a) * 6;
        if (x) g.lineTo(x, yy);
        else g.moveTo(x, yy);
      }
      g.stroke();
    }
    g.globalAlpha = 1;
  }, rx, ry);

const leatherTex = (seed: number) =>
  paint(512, 512, (g) => {
    const r = rng(seed);
    g.fillStyle = "#5c3622";
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 6500; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(155,95,55,0.14)" : "rgba(28,12,6,0.18)";
      g.beginPath();
      g.arc(r() * 512, r() * 512, 1 + r() * 3.5, 0, 7);
      g.fill();
    }
    // subtle stitched creases
    g.strokeStyle = "rgba(35,16,8,0.28)";
    g.lineWidth = 2;
    for (let i = 0; i < 18; i++) {
      const x = r() * 512, y = r() * 512;
      g.beginPath();
      g.moveTo(x, y);
      g.quadraticCurveTo(x + (r() - 0.5) * 80, y + (r() - 0.5) * 80, x + (r() - 0.5) * 140, y + (r() - 0.5) * 140);
      g.stroke();
    }
  }, 2, 2);

const plasterWall = () =>
  paint(512, 512, (g) => {
    const r = rng(912);
    g.fillStyle = "#efe3d0";
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4500; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(255,250,242,0.22)" : "rgba(185,155,120,0.12)";
      g.fillRect(r() * 512, r() * 512, 2 + r() * 5, 2 + r() * 5);
    }
    for (let x = 0; x < 512; x += 64) {
      g.fillStyle = "rgba(255,248,236,0.24)";
      g.fillRect(x, 0, 26, 512);
    }
  }, 4, 2);

const rugTex = () =>
  paint(512, 512, (g) => {
    const r = rng(915);
    g.fillStyle = "#e6d8c3";
    g.fillRect(0, 0, 512, 512);
    g.strokeStyle = "#c48056";
    g.lineWidth = 18;
    g.strokeRect(26, 26, 460, 460);
    g.strokeStyle = "#5c7d78";
    g.lineWidth = 8;
    g.strokeRect(54, 54, 404, 404);
    for (let y = 84; y <= 428; y += 64) {
      for (let x = 84; x <= 428; x += 64) {
        g.fillStyle = "#c98b60";
        g.beginPath();
        g.moveTo(x, y - 16); g.lineTo(x + 16, y); g.lineTo(x, y + 16); g.lineTo(x - 16, y);
        g.closePath();
        g.fill();
      }
    }
    for (let i = 0; i < 4000; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.12)" : "rgba(90,65,45,0.1)";
      g.fillRect(r() * 512, r() * 512, 4, 1.5);
    }
  });

const artCanvas = (seed: number) =>
  paint(256, 320, (g) => {
    const r = rng(seed);
    const sky = g.createLinearGradient(0, 0, 0, 210);
    sky.addColorStop(0, "#7ab8d9");
    sky.addColorStop(1, "#f7e6c4");
    g.fillStyle = sky;
    g.fillRect(0, 0, 256, 320);
    // sun
    g.fillStyle = "#fff4cc";
    g.beginPath(); g.arc(178, 86, 26, 0, 7); g.fill();
    // rolling hills
    g.fillStyle = "#6c9e5e";
    g.beginPath(); g.moveTo(0, 220); g.quadraticCurveTo(95, 155, 256, 215); g.lineTo(256, 320); g.lineTo(0, 320); g.fill();
    g.fillStyle = "#4c7d44";
    g.beginPath(); g.moveTo(0, 260); g.quadraticCurveTo(160, 200, 256, 255); g.lineTo(256, 320); g.lineTo(0, 320); g.fill();
    // little puffs
    g.fillStyle = "rgba(255,255,255,0.75)";
    for (let i = 0; i < 5; i++) {
      g.beginPath(); g.ellipse(45 + i * 22, 65 + (r() - 0.5) * 14, 24, 11, 0, 0, 7); g.fill();
    }
  });

const outdoorViewTex = () =>
  paint(512, 512, (g) => {
    const r = rng(921);
    const sky = g.createLinearGradient(0, 0, 0, 340);
    sky.addColorStop(0, "#68b5eb");
    sky.addColorStop(0.65, "#b8e2fa");
    sky.addColorStop(1, "#e7f6ff");
    g.fillStyle = sky;
    g.fillRect(0, 0, 512, 512);
    // fluffy clouds
    g.fillStyle = "rgba(255,255,255,0.92)";
    for (const [cx, cy, rx, ry] of [[120, 110, 75, 28], [170, 96, 55, 24], [360, 130, 82, 30], [410, 116, 52, 22]]) {
      g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, 7); g.fill();
    }
    // sunlit garden trees & lawn outside window
    g.fillStyle = "#6fb347";
    g.fillRect(0, 360, 512, 152);
    for (let i = 0; i < 24; i++) {
      g.fillStyle = ["#4a8a38", "#5da142", "#75b84d", "#3d7430"][i % 4];
      g.beginPath();
      g.arc(20 + i * 24 + (r() - 0.5) * 16, 325 + (r() - 0.5) * 48, 34 + r() * 26, 0, 7);
      g.fill();
    }
    // warm fence silhouette
    g.fillStyle = "#b89b74";
    g.fillRect(0, 385, 512, 42);
  });

const cornerShade = (scene: THREE.Object3D, w: number, h: number, x: number, y: number, z: number, rx = 0, ry = 0) => {
  const tex = paint(64, 128, (g) => {
    const grd = g.createLinearGradient(0, 0, 0, 128);
    grd.addColorStop(0, "rgba(42,28,16,0.24)");
    grd.addColorStop(1, "rgba(42,28,16,0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, 64, 128);
  });
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }),
  );
  m.position.set(x, y, z);
  m.rotation.set(rx, ry, 0);
  scene.add(m);
};

export const buildChocoLiving = (scene: THREE.Object3D, p: ChocoLivingParams) => {
  const r = rng(901);
  const wallZ = -5.6;

  // Floor: warm honey-oak planks + subtle seam lines + woven rug
  const floorTex = oakWood("#c2925f", "#7d532c", 902, 3, 3);
  const floorMat = std({ map: floorTex, bumpMap: floorTex, bumpScale: 0.03, roughness: 0.54 });
  mesh(scene, new THREE.PlaneGeometry(34, 30), floorMat, 0, 0, 4, false).rotation.x = -Math.PI / 2;
  const seam = flat("#784f2a", 0.7);
  for (let x = -15; x <= 15; x += 1.55) box(scene, seam, 0.03, 0.008, 30, x, 0.004, 4, false);

  // Woven area rug under armchair
  const rTex = rugTex();
  soft(scene, std({ map: rTex, bumpMap: rTex, bumpScale: 0.025, roughness: 0.96 }), 9.4, 0.06, 6.8, 0, 0.03, 0.4, 0.03);

  // Back wall + side walls + ceiling (warm daylight plaster & wainscot)
  const wTex = plasterWall();
  const wallMat = std({ map: wTex, bumpMap: wTex, bumpScale: 0.02, roughness: 0.92 });
  mesh(scene, new THREE.PlaneGeometry(34, 16), wallMat, 0, 8, wallZ, false);
  const leftWall = mesh(scene, new THREE.PlaneGeometry(28, 16), wallMat, -12, 8, 2, false);
  leftWall.rotation.y = Math.PI / 2;
  const rightWall = mesh(scene, new THREE.PlaneGeometry(28, 16), wallMat, 12, 8, 2, false);
  rightWall.rotation.y = -Math.PI / 2;
  const ceil = mesh(scene, new THREE.PlaneGeometry(34, 28), flat("#f7f1e6", 0.95), 0, 14.5, 2, false);
  ceil.rotation.x = Math.PI / 2;

  // Subtle corner shading where wall meets floor & ceiling
  cornerShade(scene, 30, 1.4, 0, 0.72, wallZ + 0.05);
  cornerShade(scene, 30, 1.6, 0, 13.7, wallZ + 0.05, Math.PI, 0);

  // Crisp ivory wainscot, baseboard, and chair rail
  const trim = flat("#fbf7f0", 0.52);
  box(scene, flat("#e4d8c5", 0.82), 34, 2.75, 0.12, 0, 1.375, wallZ + 0.06, false);
  box(scene, trim, 34, 0.2, 0.28, 0, 2.82, wallZ + 0.14);
  box(scene, trim, 34, 0.46, 0.24, 0, 0.23, wallZ + 0.12);
  for (let x = -14; x <= 14; x += 2.2) {
    box(scene, trim, 0.09, 2.15, 0.06, x, 1.55, wallZ + 0.14, false);
  }

  // Tall sunlit window right behind & slightly right of Brian (matches reference silhouette, much brighter!)
  const wx = 1.05, wy = 6.35, ww = 5.4, wh = 6.0;
  const viewTex = outdoorViewTex();
  mesh(
    scene,
    new THREE.PlaneGeometry(ww - 0.1, wh - 0.1),
    std({ map: viewTex, emissive: "#ffffff", emissiveMap: viewTex, emissiveIntensity: 0.65, roughness: 0.3 }),
    wx, wy, wallZ + 0.08, false,
  );
  // Subtle glass reflection sheen
  mesh(
    scene,
    new THREE.PlaneGeometry(ww - 0.15, wh - 0.15),
    std({ color: "#eef8ff", transparent: true, opacity: 0.12, roughness: 0.05, metalness: 0.2 }),
    wx, wy, wallZ + 0.16, false,
  );
  // Moulded window frame + mullions + deep windowsill
  for (const [dx, dy, w, h, d] of [
    [0, wh / 2 + 0.14, ww + 0.56, 0.3, 0.26],
    [0, -wh / 2 - 0.16, ww + 0.78, 0.32, 0.46],
    [-ww / 2 - 0.14, 0, 0.28, wh + 0.3, 0.26],
    [ww / 2 + 0.14, 0, 0.28, wh + 0.3, 0.26],
    [0, 0, 0.13, wh, 0.2],
    [0, 0.45, ww, 0.13, 0.2],
  ]) {
    box(scene, trim, w, h, d, wx + dx, wy + dy, wallZ + 0.18);
  }

  // Soft sheer cream curtains & brushed-brass curtain rod
  const curtainMat = std({ color: "#f6efe2", roughness: 0.92, side: THREE.DoubleSide });
  const rodMat = flat("#c7a24e", 0.28, 0.72);
  const rod = mesh(scene, new THREE.CylinderGeometry(0.065, 0.065, ww + 2.6, 12), rodMat, wx, wy + wh / 2 + 0.55, wallZ + 0.48);
  rod.rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) {
    mesh(scene, new THREE.SphereGeometry(0.14, 14, 10), rodMat, wx + s * (ww / 2 + 1.32), wy + wh / 2 + 0.55, wallZ + 0.48);
    for (let i = 0; i < 4; i++) {
      const cx = wx + s * (ww / 2 + 0.32 + i * 0.26);
      mesh(scene, new THREE.CylinderGeometry(0.16, 0.21, wh + 1.4, 14), curtainMat, cx, wy - 0.12, wallZ + 0.42);
    }
  }

  // Framed landscape painting on left wall behind side table
  const fx = -4.2, fy = 6.3;
  soft(scene, flat("#7e4f28", 0.42), 2.3, 2.85, 0.16, fx, fy, wallZ + 0.1, 0.05);
  box(scene, flat("#faf6ef", 0.8), 2.02, 2.55, 0.05, fx, fy, wallZ + 0.19, false);
  const pTex = artCanvas(930);
  mesh(
    scene,
    new THREE.PlaneGeometry(1.76, 2.26),
    std({ map: pTex, roughness: 0.75, emissive: "#ffffff", emissiveMap: pTex, emissiveIntensity: 0.08 }),
    fx, fy, wallZ + 0.23, false,
  );

  // Hero tufted espresso leather armchair (x = 0, z = -1.1)
  if (p.chair) {
    const lTex = leatherTex(940);
    const leather = std({ map: lTex, bumpMap: lTex, bumpScale: 0.035, roughness: 0.46, metalness: 0.04 });
    const leatherDark = std({ map: lTex, color: "#9c7258", roughness: 0.52 });
    const legWood = flat("#472a16", 0.45);
    const cz = CHAIR_SEAT.z;

    // 4 tapered wooden legs
    for (const [lx, lz] of [[-1.78, cz - 1.32], [1.78, cz - 1.32], [-1.78, cz + 1.12], [1.78, cz + 1.12]]) {
      mesh(scene, new THREE.CylinderGeometry(0.14, 0.08, 0.56, 12), legWood, lx, 0.28, lz);
    }
    // base frame + plush seat cushion
    soft(scene, leatherDark, 4.15, 0.68, 2.95, 0, 0.86, cz - 0.08, 0.22);
    soft(scene, leather, 3.1, 0.62, 2.55, 0, 1.38, cz + 0.05, 0.26);
    // rolled armrests
    for (const s of [-1, 1]) {
      soft(scene, leather, 0.82, 1.55, 2.92, s * 1.98, 1.62, cz - 0.06, 0.34);
      const roll = mesh(scene, new THREE.CylinderGeometry(0.42, 0.42, 2.86, 18), leather, s * 1.98, 2.28, cz - 0.06);
      roll.rotation.x = Math.PI / 2;
    }
    // tall cushioned backrest with subtle button tufts
    const back = soft(scene, leather, 3.55, 2.75, 0.86, 0, 2.72, cz - 1.25, 0.38);
    back.rotation.x = -0.14;
    const tuftMat = flat("#3d2214", 0.6);
    for (const tx of [-0.85, 0, 0.85]) {
      for (const ty of [2.35, 3.15]) {
        mesh(scene, new THREE.SphereGeometry(0.08, 10, 8), tuftMat, tx, ty, cz - 0.84 + (ty - 2.35) * -0.14);
      }
    }
    // cosy folded cream knit throw draped on right armrest
    const throwMat = flat("#efe5d4", 0.95);
    soft(scene, throwMat, 0.86, 0.14, 1.45, 1.98, 2.68, cz + 0.08, 0.06);
    soft(scene, throwMat, 0.14, 1.12, 1.42, 2.38, 2.12, cz + 0.08, 0.05);
  }

  // Left-side wooden end table + terracotta potted monstera plant
  if (p.plant) {
    const tx = -3.75, tz = -1.65;
    const wMat = std({ map: oakWood("#8e5a34", "#4f2c14", 950), roughness: 0.44 });
    soft(scene, wMat, 2.1, 0.16, 2.1, tx, 2.08, tz, 0.05);
    soft(scene, wMat, 1.85, 0.1, 1.85, tx, 0.62, tz, 0.04);
    for (const [dx, dz] of [[-0.82, -0.82], [0.82, -0.82], [-0.82, 0.82], [0.82, 0.82]]) {
      box(scene, wMat, 0.14, 2.05, 0.14, tx + dx, 1.02, tz + dz);
    }
    // fluted terracotta pot + soil
    const potMat = flat("#c76b42", 0.72);
    mesh(scene, new THREE.CylinderGeometry(0.58, 0.42, 0.92, 22), potMat, tx, 2.62, tz);
    mesh(scene, new THREE.TorusGeometry(0.58, 0.06, 10, 24), potMat, tx, 3.06, tz).rotation.x = Math.PI / 2;
    mesh(scene, new THREE.CylinderGeometry(0.52, 0.52, 0.08, 18), flat("#3c2818", 0.95), tx, 3.04, tz, false);
    // lush curved leafy stems
    const leafMat1 = std({ color: "#3d823b", roughness: 0.42, side: THREE.DoubleSide });
    const leafMat2 = std({ color: "#4fa148", roughness: 0.38, side: THREE.DoubleSide });
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2 + r() * 0.25;
      const reach = 0.45 + r() * 0.65;
      const h = 0.7 + r() * 1.15;
      const curve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(tx, 3.05, tz),
        new THREE.Vector3(tx + Math.cos(a) * reach * 0.55, 3.05 + h * 0.75, tz + Math.sin(a) * reach * 0.55),
        new THREE.Vector3(tx + Math.cos(a) * reach, 3.05 + h, tz + Math.sin(a) * reach),
      ]);
      mesh(scene, new THREE.TubeGeometry(curve, 8, 0.025, 6), flat("#2f682d", 0.7), 0, 0, 0, false);
      const leaf = mesh(scene, new THREE.SphereGeometry(0.34, 12, 8), i % 2 ? leafMat1 : leafMat2, tx + Math.cos(a) * reach, 3.05 + h, tz + Math.sin(a) * reach);
      leaf.scale.set(0.68, 0.09, 1.15);
      leaf.rotation.set(-0.35 - r() * 0.35, -a + Math.PI / 2, 0);
    }
  }

  // Right-side brass floor lamp (adds warm visual depth without blocking camera)
  const lx = 4.6, lz = -3.4;
  const brass = flat("#c7a24e", 0.32, 0.74);
  mesh(scene, new THREE.CylinderGeometry(0.56, 0.64, 0.16, 22), brass, lx, 0.08, lz);
  mesh(scene, new THREE.CylinderGeometry(0.065, 0.065, 5.8, 10), brass, lx, 2.98, lz);
  mesh(
    scene,
    new THREE.CylinderGeometry(0.62, 0.98, 1.32, 26, 1, true),
    std({ color: "#fff1d4", emissive: "#ffd596", emissiveIntensity: 0.45, roughness: 0.85, side: THREE.DoubleSide }),
    lx, 6.05, lz, false,
  );
  const glow = new THREE.Sprite(
    new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.08), color: "#ffdfa8", transparent: true, depthWrite: false, opacity: 0.24, blending: THREE.AdditiveBlending }),
  );
  glow.position.set(lx, 5.95, lz + 0.15);
  glow.scale.setScalar(3.4);
  scene.add(glow);

  // Subtle warm interior fill light from the window side
  const sunFill = new THREE.PointLight("#fff3dc", 18, 22, 1.5);
  sunFill.position.set(1.2, 6.2, -3.2);
  scene.add(sunFill);
};
