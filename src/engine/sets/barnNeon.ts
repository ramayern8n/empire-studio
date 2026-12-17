// SET: upgraded cinematic wooden barn corridor (`barnNeon`) with volumetric golden sunbeams,
// drifting dust motes, swaying warm Edison/red string lights, spinning ceiling fan,
// animated tipping wheelbarrow on sonic blast, hay manger, warm brass lantern, weathered wood
// sign, coiled rope & horseshoe, sculpted hay stack near exit, and lush sunlit outdoor pasture.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";

export type BarnNeonParams = {
  gate: "closed" | "broken" | "open";
  wheelbarrow: boolean;
  wheelbarrowBlastAt: number; // local frame when sonic blast tips/slides wheelbarrow (-1 = static)
  wind: number; // 0..1 sway intensity for lights, fan speed, lantern
  hayPile: boolean;
  sunbeams: boolean;
};

export const BARN_NEON_DEFAULTS: BarnNeonParams = {
  gate: "closed",
  wheelbarrow: true,
  wheelbarrowBlastAt: -1,
  wind: 0.08,
  hayPile: true,
  sunbeams: true,
};

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  return toTexture(canvas, [rx, ry]);
};

const woodTex = (base: string, grain: string, hi: string, seed: number, rx = 1, ry = 1, planks = 0) =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(seed);
      g.fillStyle = base;
      g.fillRect(0, 0, 512, 512);
      // warm subtle plank color variation
      if (planks > 0) {
        const ph = 512 / planks;
        for (let k = 0; k < planks; k++) {
          g.fillStyle = r() < 0.5 ? "rgba(255,228,190,0.06)" : "rgba(24,12,4,0.08)";
          g.fillRect(0, k * ph, 512, ph);
        }
      }
      for (let i = 0; i < 180; i++) {
        g.strokeStyle = i % 3 === 0 ? hi : grain;
        g.globalAlpha = 0.08 + r() * 0.2;
        g.lineWidth = 1 + r() * 3.5;
        const y = r() * 512;
        g.beginPath();
        g.moveTo(0, y);
        for (let x = 0; x <= 512; x += 48) g.lineTo(x, y + (r() - 0.5) * 10);
        g.stroke();
      }
      g.globalAlpha = 1;
      for (let i = 0; i < 8; i++) {
        g.fillStyle = "rgba(28,14,6,0.22)";
        g.beginPath();
        g.ellipse(r() * 512, r() * 512, 10 + r() * 16, 4 + r() * 6, r() * 0.5, 0, Math.PI * 2);
        g.fill();
      }
      if (planks > 0) {
        g.strokeStyle = "rgba(18,10,4,0.68)";
        g.lineWidth = 5;
        for (let k = 1; k < planks; k++) {
          const y = (k / planks) * 512;
          g.beginPath();
          g.moveTo(0, y);
          g.lineTo(512, y);
          g.stroke();
          g.strokeStyle = "rgba(255,226,184,0.14)";
          g.lineWidth = 2;
          g.beginPath();
          g.moveTo(0, y + 3);
          g.lineTo(512, y + 3);
          g.stroke();
          g.strokeStyle = "rgba(18,10,4,0.68)";
          g.lineWidth = 5;
        }
      }
    },
    rx,
    ry,
  );

const redBarnTex = () =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(1904);
      g.fillStyle = "#942b23";
      g.fillRect(0, 0, 512, 512);
      for (let x = 0; x < 512; x += 64) {
        g.fillStyle = `rgba(${r() < 0.5 ? "255,215,180" : "24,6,4"},${0.04 + r() * 0.08})`;
        g.fillRect(x, 0, 64, 512);
        g.strokeStyle = "rgba(28,8,6,0.62)";
        g.lineWidth = 4;
        g.beginPath();
        g.moveTo(x, 0);
        g.lineTo(x, 512);
        g.stroke();
        g.strokeStyle = "rgba(255,210,175,0.12)";
        g.lineWidth = 2;
        g.beginPath();
        g.moveTo(x + 3, 0);
        g.lineTo(x + 3, 512);
        g.stroke();
      }
      for (let i = 0; i < 2000; i++) {
        g.fillStyle = `rgba(${r() < 0.5 ? "255,235,205" : "22,6,4"},0.07)`;
        g.fillRect(r() * 512, r() * 512, 2, 12 + r() * 20);
      }
    },
    4,
    2,
  );

const barnFloorTex = () =>
  paint(
    1024,
    1024,
    (g) => {
      const r = rng(1901);
      g.fillStyle = "#8e7f6d";
      g.fillRect(0, 0, 1024, 1024);
      // warm sunlit worn center track + darker edges
      const gr = g.createLinearGradient(0, 0, 1024, 0);
      gr.addColorStop(0, "rgba(42,30,18,0.28)");
      gr.addColorStop(0.25, "rgba(255,232,190,0.06)");
      gr.addColorStop(0.5, "rgba(255,238,200,0.14)");
      gr.addColorStop(0.75, "rgba(255,232,190,0.06)");
      gr.addColorStop(1, "rgba(42,30,18,0.28)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 1024, 1024);
      for (let i = 0; i < 4200; i++) {
        g.fillStyle = r() < 0.5 ? "rgba(255,244,224,0.07)" : "rgba(44,32,20,0.1)";
        const s = 2 + r() * 11;
        g.fillRect(r() * 1024, r() * 1024, s, s * (0.5 + r() * 0.9));
      }
      // realistic scattered golden straw wisps & dry autumn leaves
      for (let i = 0; i < 160; i++) {
        const x = r() * 1024, y = r() * 1024, a = r() * Math.PI, l = 10 + r() * 26;
        g.strokeStyle = r() < 0.55 ? "rgba(224,182,82,0.58)" : "rgba(156,114,42,0.52)";
        g.lineWidth = 2 + r() * 2;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
        g.stroke();
      }
    },
    3,
    7,
  );

const strawTex = () =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(1907);
      g.fillStyle = "#c99c42";
      g.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 1400; i++) {
        const x = r() * 512, y = r() * 512, a = r() * Math.PI, l = 14 + r() * 38;
        g.strokeStyle = i % 3 === 0 ? "#edd078" : i % 3 === 1 ? "#9c7026" : "#d9ae52";
        g.lineWidth = 1.6 + r() * 2.4;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
        g.stroke();
      }
    },
    3,
    3,
  );

const rusticSignTex = () =>
  paint(384, 224, (g) => {
    g.fillStyle = "#224d84";
    g.fillRect(0, 0, 384, 224);
    // subtle weathered wood grain behind paint
    const r = rng(412);
    for (let i = 0; i < 80; i++) {
      g.strokeStyle = r() < 0.5 ? "rgba(255,255,255,0.06)" : "rgba(8,18,36,0.12)";
      g.lineWidth = 2;
      const y = r() * 224;
      g.beginPath();
      g.moveTo(0, y);
      g.lineTo(384, y + (r() - 0.5) * 4);
      g.stroke();
    }
    g.strokeStyle = "#f7eed8";
    g.lineWidth = 9;
    g.strokeRect(12, 12, 360, 200);
    g.fillStyle = "#fff8e8";
    g.font = "bold 34px sans-serif";
    g.textAlign = "center";
    g.fillText("CAUTION!", 192, 66);
    g.fillStyle = "#ffd97d";
    g.font = "bold 40px sans-serif";
    g.fillText("DONKEY", 192, 124);
    g.fillStyle = "#fff8e8";
    g.font = "bold 26px sans-serif";
    g.fillText("FRIENDLY & LOUD", 192, 174);
  });

const softGlowTex = () =>
  paint(128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 2, 64, 64, 62);
    gr.addColorStop(0, "rgba(255,235,190,1)");
    gr.addColorStop(0.35, "rgba(255,190,115,0.45)");
    gr.addColorStop(1, "rgba(255,160,80,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 128);
  });

const aoStripTex = () =>
  paint(64, 64, (g) => {
    const gr = g.createLinearGradient(0, 0, 64, 0);
    gr.addColorStop(0, "rgba(18,10,5,0.58)");
    gr.addColorStop(1, "rgba(18,10,5,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 64, 64);
  });

const box = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};

const rbox = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, r: number, x: number, y: number, z: number) => {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};

const buildWheelbarrowGroup = (strawMat: THREE.Material) => {
  const g = new THREE.Group();
  const plastic = std({ color: "#282b33", roughness: 0.58, metalness: 0.14 });
  const steel = std({ color: "#585e68", roughness: 0.35, metalness: 0.72 });
  const grip = std({ color: "#151618", roughness: 0.85 });
  const dirt = std({ map: (strawMat as THREE.MeshStandardMaterial).map, color: "#6a5136", roughness: 0.94 });

  const tub = new THREE.Mesh(new THREE.CylinderGeometry(1.72, 1.12, 1.32, 10), plastic);
  tub.scale.set(1.0, 1, 1.42);
  tub.position.set(0, 1.42, 0);
  tub.castShadow = tub.receiveShadow = true;
  g.add(tub);

  const rim = rbox(g, plastic, 3.25, 0.16, 4.6, 0.06, 0, 2.08, 0);
  rim.scale.set(0.95, 1, 0.95);

  const mound = new THREE.Mesh(new THREE.SphereGeometry(1.25, 14, 10), dirt);
  mound.scale.set(1.0, 0.45, 1.38);
  mound.position.set(0, 1.92, 0);
  mound.receiveShadow = true;
  g.add(mound);

  for (const sx of [-1, 1]) {
    const hBar = rbox(g, steel, 0.14, 0.14, 4.3, 0.04, sx * 0.94, 0.92, 1.32);
    hBar.rotation.x = THREE.MathUtils.degToRad(-12);
    const hg = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.82, 10), grip);
    hg.rotation.x = Math.PI / 2 - THREE.MathUtils.degToRad(12);
    hg.position.set(sx * 0.94, 1.34, 3.2);
    g.add(hg);
    const leg = rbox(g, steel, 0.14, 0.9, 0.14, 0.03, sx * 0.86, 0.45, 1.42);
    leg.rotation.x = THREE.MathUtils.degToRad(8);
  }
  box(g, steel, 1.76, 0.12, 0.14, 0, 0.12, 1.42);

  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.18, 10, 20), grip);
  wheel.rotation.y = Math.PI / 2;
  wheel.position.set(0, 0.62, -2.3);
  wheel.castShadow = true;
  g.add(wheel);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.22, 14), steel);
  hub.rotation.z = Math.PI / 2;
  hub.position.set(0, 0.62, -2.3);
  g.add(hub);
  return g;
};

export const buildBarnNeon = (scene: THREE.Scene, p: BarnNeonParams): Vfx[] => {
  const animated: Vfx[] = [];
  const timberMap = woodTex("#8d6037", "#482c14", "#b88958", 1910, 2, 2);
  const timber = std({ map: timberMap, bumpMap: timberMap, bumpScale: 0.065, roughness: 0.76 });
  const timberDarkMap = woodTex("#56361c", "#2a1709", "#7c5432", 1911, 2, 2);
  const timberDark = std({ map: timberDarkMap, bumpMap: timberDarkMap, bumpScale: 0.065, roughness: 0.8 });
  const plankMap = woodTex("#a67648", "#58391e", "#cba072", 1912, 2, 1, 4);
  const plank = std({ map: plankMap, bumpMap: plankMap, bumpScale: 0.075, roughness: 0.74 });
  const redMap = redBarnTex();
  const redWall = std({ map: redMap, bumpMap: redMap, bumpScale: 0.07, roughness: 0.78 });
  const floorMap = barnFloorTex();
  const floorMat = std({ map: floorMap, bumpMap: floorMap, bumpScale: 0.05, roughness: 0.86 });
  const strawMap = strawTex();
  const strawMat = std({ map: strawMap, bumpMap: strawMap, bumpScale: 0.07, roughness: 0.94 });
  const iron = std({ color: "#22252a", roughness: 0.38, metalness: 0.78 });
  const brass = std({ color: "#c9963c", roughness: 0.34, metalness: 0.72 });
  const ropeMat = std({ color: "#cbb07a", roughness: 0.92 });
  const grassMat = std({ color: "#58943c", roughness: 0.92 });
  const glowTex = softGlowTex();

  // ---- Main corridor floor & sunny outdoor pasture ----
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 68), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, -2);
  floor.receiveShadow = true;
  scene.add(floor);

  const grass = new THREE.Mesh(new THREE.PlaneGeometry(180, 120), grassMat);
  grass.rotation.x = -Math.PI / 2;
  grass.position.set(0, -0.02, -88);
  grass.receiveShadow = true;
  scene.add(grass);

  // Rolling sunny hills in distance
  const hillMat = std({ color: "#4e8a38", roughness: 0.92 });
  const hillFarMat = std({ color: "#689e5a", roughness: 0.95 });
  for (const [hx, hz, rx, ry, rz, far] of [
    [-26, -78, 34, 9, 22, false],
    [28, -82, 36, 11, 24, false],
    [0, -108, 65, 16, 28, true],
  ] as const) {
    const h = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), far ? hillFarMat : hillMat);
    h.scale.set(rx, ry, rz);
    h.position.set(hx, -2.5, hz);
    scene.add(h);
  }

  // warm dirt path leading outside
  const path = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 48), std({ color: "#b69c74", roughness: 0.95 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.01, -52);
  path.receiveShadow = true;
  scene.add(path);

  // Strong corner AO strips along stall & left fence bases for grounded depth
  const aoMat = new THREE.MeshBasicMaterial({ map: aoStripTex(), transparent: true, depthWrite: false });
  for (const sx of [-1, 1]) {
    const ao = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 52), aoMat);
    ao.rotation.x = -Math.PI / 2;
    if (sx > 0) ao.rotation.z = Math.PI;
    ao.position.set(sx * 5.6, 0.02, -4);
    scene.add(ao);
  }

  // ---- Outer red barn walls (x = +-13.5, z = -30..+24) ----
  const trim = std({ color: "#f4ede0", roughness: 0.68 });
  for (const sx of [-1, 1]) {
    const w = box(scene, redWall, 0.6, 10.6, 56, sx * 13.5, 5.3, -3, false);
    w.receiveShadow = true;
    box(scene, trim, 0.72, 0.48, 56, sx * 13.4, 9.6, -3, false);
    box(scene, trim, 0.72, 0.55, 56, sx * 13.4, 0.27, -3, false);
  }

  // ---- Structural timber posts, iron brackets & ceiling beams ----
  const postZs = [-28, -18, -9, -2.5, 4.0, 12, 20];
  for (const z of postZs) {
    for (const sx of [-1, 1]) {
      rbox(scene, timberDark, 0.72, 9.5, 0.72, 0.05, sx * 6.5, 4.75, z);
      // iron base shoe + top bracket for architectural richness
      box(scene, iron, 0.8, 0.45, 0.8, sx * 6.5, 0.22, z, false);
      box(scene, iron, 0.78, 0.32, 0.78, sx * 6.5, 8.75, z, false);
      const brace = box(scene, timber, 2.35, 0.38, 0.38, sx * 5.55, 8.15, z);
      brace.rotation.z = sx * Math.PI * 0.25;
    }
    rbox(scene, timberDark, 14.4, 0.66, 0.58, 0.04, 0, 9.2, z);
    for (const sx of [-1, 1]) {
      const rafter = box(scene, timber, 8.4, 0.44, 0.44, sx * 3.6, 11.4, z);
      rafter.rotation.z = -sx * 0.52;
    }
  }

  // Pitched barn roof planks above
  for (const sx of [-1, 1]) {
    const roof = box(scene, plank, 17.6, 0.42, 58, sx * 7.2, 11.35, -3, false);
    roof.rotation.z = -sx * 0.44;
  }
  box(scene, timberDark, 0.92, 0.92, 58, 0, 14.3, -3, false);

  // Barn gable pediments at far exit (z = -28) and near end (z = +20)
  for (const gz of [-28, 20]) {
    for (const [gw, gy] of [
      [27.0, 9.8],
      [20.5, 11.0],
      [13.5, 12.2],
      [6.8, 13.3],
    ] as const) {
      box(scene, redWall, gw, 1.35, 0.45, 0, gy, gz, false);
    }
    for (const sx of [-1, 1]) box(scene, redWall, 7.2, 3.2, 0.45, sx * 10.0, 7.6, gz, false);
    // crisp white barn doorway trim framing the sunny opening
    box(scene, trim, 13.8, 0.34, 0.58, 0, 9.0, gz, false);
  }

  // ---- Animated Swaying Warm Edison + Red Barn String Lights ----
  const lightsGroup = new THREE.Group();
  scene.add(lightsGroup);
  const wireMat = std({ color: "#19191c", roughness: 0.8 });
  const redBulbMat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ff4a2e").multiplyScalar(1.9) });
  const warmBulbMat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd88a").multiplyScalar(1.9) });
  const redGlowMat = new THREE.SpriteMaterial({ map: glowTex, color: "#ff6644", transparent: true, opacity: 0.42, depthWrite: false, blending: THREE.AdditiveBlending });
  const warmGlowMat = new THREE.SpriteMaterial({ map: glowTex, color: "#ffd888", transparent: true, opacity: 0.48, depthWrite: false, blending: THREE.AdditiveBlending });

  const lightStrands: { g: THREE.Group; phase: number }[] = [];
  for (const [si, z] of [-18, -9, -2.5, 4.0, 12].entries()) {
    const strand = new THREE.Group();
    strand.position.set(0, 9.0, z + 0.32);
    lightsGroup.add(strand);
    lightStrands.push({ g: strand, phase: si * 1.15 });
    for (let i = 0; i <= 10; i++) {
      const u = i / 10;
      const x = -6.0 + u * 12.0;
      const sag = Math.sin(u * Math.PI) * 0.72;
      const y = -sag;
      if (i < 10) {
        const nx = -6.0 + ((i + 1) / 10) * 12.0;
        const ny = -Math.sin(((i + 1) / 10) * Math.PI) * 0.72;
        const seg = box(strand, wireMat, Math.hypot(nx - x, ny - y), 0.04, 0.04, (x + nx) / 2, (y + ny) / 2, 0, false);
        seg.rotation.z = Math.atan2(ny - y, nx - x);
      }
      if (i > 0 && i < 10 && i % 2 === 1) {
        const isRed = ((i + si) % 4) === 1;
        const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.15, 10, 8), isRed ? redBulbMat : warmBulbMat);
        bulb.position.set(x, y - 0.16, 0);
        strand.add(bulb);
        const halo = new THREE.Sprite(isRed ? redGlowMat : warmGlowMat);
        halo.position.set(x, y - 0.16, 0);
        halo.scale.setScalar(1.35);
        strand.add(halo);
      }
    }
  }
  animated.push({
    object: lightsGroup,
    update: (f) => {
      const amp = 0.025 + p.wind * 0.28;
      const spd = 0.1 + p.wind * 0.32;
      for (const s of lightStrands) {
        s.g.rotation.x = Math.sin(f * spd + s.phase) * amp;
      }
    },
  });

  // ---- Rich Warm Barn Lighting: Golden Lantern + Corridor Fill + Sunny Exit Bounce ----
  // Hanging rustic brass lantern on post at (6.0, 5.6, 4.0) right beside the donkey stall!
  const lanternPivot = new THREE.Group();
  lanternPivot.position.set(5.9, 5.75, 4.0);
  scene.add(lanternPivot);
  box(lanternPivot, iron, 0.75, 0.1, 0.1, 0.3, 0.2, 0, false);
  const lanternBody = new THREE.Group();
  lanternPivot.add(lanternBody);
  box(lanternBody, brass, 0.44, 0.12, 0.44, 0, -0.35, 0, false);
  box(lanternBody, brass, 0.4, 0.1, 0.4, 0, -0.95, 0, false);
  const glassFlame = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.14, 0.5, 10),
    new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffdf94").multiplyScalar(1.8) }),
  );
  glassFlame.position.set(0, -0.65, 0);
  lanternBody.add(glassFlame);
  const lHalo = new THREE.Sprite(warmGlowMat);
  lHalo.position.set(0, -0.65, 0);
  lHalo.scale.setScalar(2.1);
  lanternBody.add(lHalo);
  const lanternLight = new THREE.PointLight("#ffbe6b", 13, 24, 1.5);
  lanternLight.position.set(-0.3, -0.65, 0);
  lanternBody.add(lanternLight);
  animated.push({
    object: lanternPivot,
    update: (f) => {
      const sway = 0.03 + p.wind * 0.34;
      lanternBody.rotation.x = Math.sin(f * (0.14 + p.wind * 0.25)) * sway;
      lanternBody.rotation.z = Math.cos(f * (0.11 + p.wind * 0.2)) * sway * 0.6;
    },
  });

  // Warm interior ceiling pools + gentle sunlit doorway rim bounce (never blows out close-ups!)
  const plNear = new THREE.PointLight("#ffd096", 15, 32, 1.5);
  plNear.position.set(-0.6, 7.6, 5.5);
  scene.add(plNear);
  const plMid = new THREE.PointLight("#ffdaaa", 16, 34, 1.45);
  plMid.position.set(0.2, 7.6, -9.5);
  scene.add(plMid);
  const plSunExit = new THREE.PointLight("#ffecc8", 11, 36, 1.4);
  plSunExit.position.set(0, 6.2, -26.5);
  scene.add(plSunExit);

  // ---- Animated Spinning Hanging Cage Barn Fan ----
  const fanGroup = new THREE.Group();
  fanGroup.position.set(1.8, 7.9, 1.2);
  fanGroup.rotation.x = 0.22;
  scene.add(fanGroup);
  fanGroup.add(new THREE.Mesh(new THREE.TorusGeometry(1.06, 0.055, 8, 28), iron));
  fanGroup.add(new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.032, 6, 20), iron));
  box(fanGroup, iron, 0.1, 1.3, 0.1, 0, 1.15, 0, false);
  const fanBlades = new THREE.Group();
  fanGroup.add(fanBlades);
  const bladeMat = std({ color: "#434952", metalness: 0.65, roughness: 0.38 });
  for (let i = 0; i < 4; i++) {
    const blade = box(fanBlades, bladeMat, 0.28, 0.9, 0.04, 0, 0, 0, false);
    blade.rotation.z = (i * Math.PI) / 2 + 0.3;
  }
  animated.push({
    object: fanGroup,
    update: (f) => {
      fanBlades.rotation.z = f * (0.14 + p.wind * 0.45);
      fanGroup.rotation.z = Math.sin(f * 0.18) * p.wind * 0.12;
    },
  });

  // ---- Volumetric Golden Sunbeams + Drifting Dust Motes ----
  if (p.sunbeams) {
    const beamGroup = new THREE.Group();
    scene.add(beamGroup);
    const beamMat = new THREE.MeshBasicMaterial({
      color: "#ffe4a8",
      transparent: true,
      opacity: 0.048,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
    });
    for (const [bx, by, bz, rx, rz, w, h] of [
      [-1.2, 4.6, -21.5, 0.28, -0.35, 6.2, 13.0],
      [1.8, 4.8, -14.5, 0.26, -0.32, 5.0, 12.0],
      [0.4, 5.2, -3.5, 0.22, -0.28, 4.2, 11.5],
    ] as const) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), beamMat);
      m.position.set(bx, by, bz);
      m.rotation.set(rx, 0.38, rz);
      beamGroup.add(m);
    }
    // Floating golden sunlit dust motes (ambient motion layer!)
    const rM = rng(7721);
    const motes = Array.from({ length: 42 }, () => {
      const sp = new THREE.Sprite(
        new THREE.SpriteMaterial({
          map: glowTex,
          color: "#ffe9b2",
          transparent: true,
          opacity: 0.55,
          depthWrite: false,
          blending: THREE.AdditiveBlending,
        }),
      );
      const base = new THREE.Vector3((rM() - 0.5) * 10.5, 1.2 + rM() * 6.4, -22 + rM() * 31);
      sp.position.copy(base);
      const sc = 0.08 + rM() * 0.14;
      sp.scale.setScalar(sc);
      beamGroup.add(sp);
      return { sp, base, ph: rM() * 6.28, spd: 0.03 + rM() * 0.04, sc };
    });
    animated.push({
      object: beamGroup,
      update: (f) => {
        for (const m of motes) {
          m.sp.position.set(
            m.base.x + Math.sin(f * m.spd + m.ph) * 0.35,
            m.base.y + Math.cos(f * m.spd * 0.8 + m.ph) * 0.28,
            m.base.z - f * p.wind * 0.14,
          );
          (m.sp.material as THREE.SpriteMaterial).opacity = 0.32 + 0.28 * Math.sin(f * 0.09 + m.ph);
        }
      },
    });
  }

  // ---- Right side: Donkey stall (x = +6.5), lush straw bedding, hay manger, hanging rope ----
  const strawBed = box(scene, strawMat, 6.8, 0.16, 38, 10.0, 0.08, -3, false);
  strawBed.receiveShadow = true;

  // Hay manger inside the stall on back red wall
  rbox(scene, timberDark, 1.4, 1.2, 3.6, 0.05, 12.2, 3.1, 0.8);
  const mangerHay = new THREE.Mesh(new THREE.SphereGeometry(1.1, 12, 8), strawMat);
  mangerHay.scale.set(0.8, 0.55, 1.55);
  mangerHay.position.set(12.1, 3.85, 0.8);
  scene.add(mangerHay);

  // Coiled ranch rope & horseshoe hanging on stall post at z = -2.5
  const rope = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.085, 8, 20), ropeMat);
  rope.position.set(6.08, 3.7, -2.5);
  rope.rotation.y = Math.PI / 2;
  scene.add(rope);
  const shoe = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.055, 8, 16, Math.PI * 1.35), iron);
  shoe.position.set(6.1, 5.1, -2.5);
  shoe.rotation.set(0, Math.PI / 2, Math.PI * 0.82);
  scene.add(shoe);

  const plankYs = [0.46, 1.08, 1.7, 2.32, 2.94];
  const fenceSpan = (z0: number, z1: number) => {
    const len = z1 - z0, zc = (z0 + z1) / 2;
    for (const y of plankYs) rbox(scene, plank, 0.22, 0.48, len, 0.03, 6.5, y, zc);
  };
  fenceSpan(-28, -2.5);
  fenceSpan(4.0, 20.0);
  rbox(scene, timberDark, 0.38, 0.2, 25.5, 0.03, 6.5, 3.24, -15.25);
  rbox(scene, timberDark, 0.38, 0.2, 16.0, 0.03, 6.5, 3.24, 12.0);

  // Rustic wooden "CAUTION! DONKEY" plaque on post at z = +4.0
  const sign = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1.18, 1.85), std({ map: rusticSignTex(), roughness: 0.48 }));
  sign.position.set(6.1, 2.8, 4.0);
  scene.add(sign);

  // ---- Breakable stall gate (z = -2.5 .. +4.0) ----
  if (p.gate === "closed") {
    for (const y of plankYs) rbox(scene, plank, 0.22, 0.48, 6.1, 0.03, 6.5, y, 0.75);
    rbox(scene, timberDark, 0.28, 3.05, 0.32, 0.03, 6.5, 1.72, -2.05);
    rbox(scene, timberDark, 0.28, 3.05, 0.32, 0.03, 6.5, 1.72, 3.55);
    box(scene, iron, 0.36, 0.2, 0.78, 6.5, 2.5, -2.0);
    box(scene, iron, 0.36, 0.2, 0.78, 6.5, 0.9, -2.0);
    box(scene, iron, 0.4, 0.28, 0.58, 6.45, 2.1, 3.72);
  } else if (p.gate === "broken") {
    const gL = new THREE.Group();
    gL.position.set(6.5, 0, -2.2);
    gL.rotation.y = THREE.MathUtils.degToRad(108);
    scene.add(gL);
    for (const y of [0.5, 1.15, 1.8, 2.45]) rbox(gL, plank, 0.2, 0.46, 2.45, 0.02, 0, y, 1.22);
    rbox(gL, timberDark, 0.26, 2.7, 0.28, 0.03, 0, 1.5, 0.18);

    const gR = new THREE.Group();
    gR.position.set(6.5, 0, 3.7);
    gR.rotation.y = THREE.MathUtils.degToRad(-124);
    gR.rotation.z = THREE.MathUtils.degToRad(16);
    scene.add(gR);
    for (const y of [0.5, 1.15, 1.8]) rbox(gR, plank, 0.2, 0.46, 1.95, 0.02, 0, y, -0.95);
    rbox(gR, timberDark, 0.26, 2.2, 0.28, 0.03, 0, 1.2, -0.18);
  } else if (p.gate === "open") {
    const gL = new THREE.Group();
    gL.position.set(6.5, 0, -2.2);
    gL.rotation.y = THREE.MathUtils.degToRad(95);
    scene.add(gL);
    for (const y of plankYs) rbox(gL, plank, 0.22, 0.48, 5.9, 0.03, 0, y, 2.95);
  }

  // ---- Left side: fence + hay bales + galvanized & red buckets ----
  for (const y of [0.65, 1.55, 2.45]) rbox(scene, plank, 0.2, 0.42, 48, 0.03, -6.5, y, -4);
  for (const [hx, hy, hz, ry] of [
    [-9.5, 0.9, -4, 0.08],
    [-9.6, 0.9, -0.2, -0.05],
    [-9.5, 2.65, -2.1, 0.12],
    [-9.4, 0.9, 6.5, 0.04],
    [-9.5, 0.9, 10.2, -0.09],
    [-9.4, 0.9, -15.5, 0.11],
  ] as const) {
    const bale = rbox(scene, strawMat, 2.4, 1.75, 3.6, 0.14, hx, hy, hz);
    bale.rotation.y = ry;
    for (const bz of [-0.9, 0.9]) box(scene, ropeMat, 2.46, 1.8, 0.09, hx, hy, hz + bz, false);
  }

  const bucketRed = std({ color: "#b6342a", roughness: 0.42 });
  const bucketTin = std({ color: "#9ea5ad", roughness: 0.35, metalness: 0.72 });
  for (const [bx, bz, tin] of [[-5.6, 5.2, false], [-5.5, 6.7, true], [-5.5, -10.5, false]] as const) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.48, 1.15, 16), tin ? bucketTin : bucketRed);
    b.position.set(bx, 0.58, bz);
    b.castShadow = true;
    scene.add(b);
  }

  // ---- Sculpted Golden Hay Pile near the sunlit exit (flat-ish top ~0.82 so Brian sits ON TOP cleanly!) ----
  if (p.hayPile) {
    const hayG = new THREE.Group();
    hayG.position.set(-0.5, 0, -18.3);
    scene.add(hayG);
    const b1 = rbox(hayG, strawMat, 3.6, 0.68, 2.5, 0.22, 0.0, 0.34, 0.0);
    b1.rotation.y = 0.1;
    const b2 = rbox(hayG, strawMat, 2.6, 0.58, 2.3, 0.2, -1.3, 0.29, -0.4);
    b2.rotation.set(0.04, -0.35, 0.1);
    const b3 = rbox(hayG, strawMat, 2.3, 0.56, 2.0, 0.2, 1.4, 0.28, 0.3);
    b3.rotation.set(-0.04, 0.42, -0.09);
    const crown = new THREE.Mesh(new THREE.SphereGeometry(2.05, 16, 12), strawMat);
    crown.scale.set(1.3, 0.24, 1.08);
    crown.position.set(-0.05, 0.46, 0.05);
    crown.castShadow = crown.receiveShadow = true;
    hayG.add(crown);
    const rH = rng(8812);
    const stalkMat = std({ color: "#e5c064", roughness: 0.9 });
    for (let i = 0; i < 36; i++) {
      const ang = rH() * Math.PI * 2;
      const rad = 0.9 + rH() * 2.5;
      const st = box(hayG, stalkMat, 0.09, 0.05, 0.85 + rH() * 0.75, Math.cos(ang) * rad, 0.05 + (rad < 1.9 ? 0.68 : 0.0), Math.sin(ang) * rad, false);
      st.rotation.set((rH() - 0.5) * 0.3, rH() * Math.PI, (rH() - 0.5) * 0.3);
    }
  }

  // ---- Animated Wheelbarrow (sits beside stall, TIPS & SLIDES on Mega Sonic Bray!) ----
  if (p.wheelbarrow) {
    const wb = buildWheelbarrowGroup(strawMat);
    wb.position.set(4.1, 0, 6.2);
    wb.rotation.y = THREE.MathUtils.degToRad(-16);
    scene.add(wb);
    if (p.wheelbarrowBlastAt >= 0) {
      animated.push({
        object: wb,
        update: (f) => {
          const dt = f - p.wheelbarrowBlastAt;
          if (dt <= 0) {
            wb.position.set(4.1, 0, 6.2);
            wb.rotation.set(0, THREE.MathUtils.degToRad(-16), 0);
            return;
          }
          const u = ease("easeOutCubic", Math.min(1, dt / 18));
          const bounce = Math.sin(Math.min(1, dt / 14) * Math.PI) * 0.55;
          wb.position.set(4.1 - u * 2.4, bounce, 6.2 - u * 1.4);
          wb.rotation.set(u * 0.25, THREE.MathUtils.degToRad(-16 - u * 48), u * 1.38);
        },
      });
    }
  }

  // ---- Lush Outdoor Sunny Pasture beyond exit (z < -28) ----
  const trunkMat = std({ color: "#5e3e24", roughness: 0.88 });
  const leafMats = [
    std({ color: "#4c8e36", roughness: 0.82 }),
    std({ color: "#68ab46", roughness: 0.82 }),
    std({ color: "#3b762a", roughness: 0.84 }),
    std({ color: "#7cc052", roughness: 0.8 }),
  ];
  for (const [tx, tz, sc, k] of [
    [-11, -38, 1.18, 0],
    [10.5, -40, 1.28, 1],
    [-4.5, -52, 1.38, 2],
    [7.5, -56, 1.22, 3],
    [0, -68, 1.55, 1],
    [-18, -58, 1.4, 0],
    [18, -58, 1.45, 2],
  ] as const) {
    const tg = new THREE.Group();
    tg.position.set(tx, 0, tz);
    tg.scale.setScalar(sc);
    scene.add(tg);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.92, 6.5, 10), trunkMat);
    tr.position.y = 3.25;
    tr.castShadow = true;
    tg.add(tr);
    for (const [cx, cy, cz, cr] of [
      [0, 7.6, 0, 3.2],
      [-2.1, 6.5, 0.8, 2.4],
      [2.0, 6.7, -0.6, 2.5],
      [0.4, 9.2, 0.3, 2.3],
      [-0.8, 8.2, -1.4, 2.1],
    ] as const) {
      const c = new THREE.Mesh(new THREE.SphereGeometry(cr, 14, 10), leafMats[(k + Math.abs(Math.round(cx * 2))) % leafMats.length]);
      c.position.set(cx, cy, cz);
      c.castShadow = true;
      tg.add(c);
    }
  }
  // Crisp white ranch pasture fence outside
  for (let fx = -32; fx <= 32; fx += 5.0) rbox(scene, trim, 0.34, 2.4, 0.34, 0.04, fx, 1.2, -45);
  for (const fy of [0.85, 1.8]) rbox(scene, trim, 64, 0.24, 0.15, 0.03, 0, fy, -45);

  return animated;
};
