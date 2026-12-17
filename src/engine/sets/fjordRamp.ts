// Empire Cinema v2 Semi-Realistic Set: Norwegian Fjord Greased Wooden Ramp ("Grandpa didn't even run")
// Shared parametric ramp geometry (used identically by projects/funny-grandpa-ramp/make_final.py):
//   - WATER_Y      = -2.80
//   - Pier deck    : y = 0.00, z in [0.02, 28.0], x in [-4.4, +4.4] (+ spectator wing x in [-13.5, -4.42], z in [6, 24])
//   - Flat apron   : y = 0.00, z in [-3.0, 0.0], x in [-3.7, +3.7]
//   - Curved arc   : R = 22.0, theta in [0, 78 deg]:
//                    z(theta) = -3.0 - 22.0 * sin(theta)
//                    y(theta) = 22.0 * (1 - cos(theta))
//                    At theta = 78 deg: z = -24.519, y = 17.426
//   - Top platform : y = 17.55, z in [-30.6, -24.4], x in [-4.1, +4.1]
//   - Pedestal top : x = 0, z = -26.8, y = 19.16 (goldenTrophy sits here!)
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeBrickPbr, makeGrassPbr, makeWoodPlankPbr, type PbrMaps } from "../tex/pbr";
import { makeCanvas, toTexture } from "../tex/textures";
import { addCinemaBush, addCinemaTree } from "./cinemaProps";

export const FJORD_WATER_Y = -2.8;
export const FJORD_RAMP_Z0 = -3.0;
export const FJORD_RAMP_R = 22.0;
export const FJORD_RAMP_MAX_DEG = 78;
export const FJORD_TOP_Y = 17.55;

export type FjordRampParams = {
  seed?: number;
  grease?: boolean;
};

export const FJORD_RAMP_DEFAULTS: Required<FjordRampParams> = {
  seed: 411,
  grease: true,
};

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const toLin = (c: HTMLCanvasElement, rx = 1, ry = 1) => {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 8;
  return t;
};

const toCol = (c: HTMLCanvasElement, rx = 1, ry = 1) => {
  const t = toTexture(c, [rx, ry]);
  t.anisotropy = 8;
  return t;
};

/** 1024px weathered wet dock-timber longitudinal planks (vertical grain along V -> runs ALONG the curved ramp!)
 *  Includes plank grooves, knots, wet-water darkening, specular roughness variation & recessed galvanized bolt rows. */
function makeWetRampWoodPbr(seed = 422, rx = 1, ry = 3.5): PbrMaps {
  const S = 1024;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#5c4d41";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#909090"; // damp satin wood (~0.56 roughness)
  rm.fillRect(0, 0, S, S);

  const planks = 10;
  const pw = S / planks;
  const base = new THREE.Color("#6b594b");

  for (let i = 0; i < planks; i++) {
    const x0 = i * pw;
    const tone = base.clone().offsetHSL((r() - 0.5) * 0.025, (r() - 0.5) * 0.08, (r() - 0.5) * 0.11);
    g.fillStyle = `#${tone.getHexString()}`;
    g.fillRect(x0 + 3, 0, pw - 6, S);

    // Individual plank roughness variation (some wetter & glossier for cinema grazing sheen!)
    const rv = Math.round(92 + r() * 68);
    rm.fillStyle = `rgb(${rv},${rv},${rv})`;
    rm.fillRect(x0 + 3, 0, pw - 6, S);

    // Fine vertical timber grain fibers
    for (let k = 0; k < 28; k++) {
      const gx = x0 + 5 + r() * (pw - 10);
      const dark = r() < 0.55;
      g.strokeStyle = dark ? `rgba(26,18,12,${(0.10 + r() * 0.18).toFixed(3)})` : `rgba(180,162,140,${(0.08 + r() * 0.12).toFixed(3)})`;
      g.lineWidth = 1.2 + r() * 2.2;
      g.beginPath();
      const ph = r() * 6.28;
      for (let y = 0; y <= S; y += 64) {
        const xx = gx + Math.sin(y * 0.012 + ph) * 3.2;
        if (y) g.lineTo(xx, y);
        else g.moveTo(xx, y);
      }
      g.stroke();

      b.strokeStyle = dark ? "rgba(45,45,45,0.38)" : "rgba(215,215,215,0.28)";
      b.lineWidth = 1.4;
      b.beginPath();
      b.moveTo(gx, 0); b.lineTo(gx, S);
      b.stroke();
    }

    // Subtle wood knots
    for (let kn = 0; kn < 2; kn++) {
      const kx = x0 + 18 + r() * (pw - 36), ky = r() * S, kr = 5 + r() * 7;
      const kg = g.createRadialGradient(kx, ky, 1, kx, ky, kr);
      kg.addColorStop(0, "rgba(32,20,12,0.55)");
      kg.addColorStop(0.65, "rgba(55,38,26,0.25)");
      kg.addColorStop(1, "rgba(55,38,26,0)");
      g.fillStyle = kg;
      g.beginPath(); g.ellipse(kx, ky, kr * 0.75, kr * 1.4, 0, 0, Math.PI * 2); g.fill();
    }

    // Deep dark plank seam groove + bright bevel lip
    g.fillStyle = "#221912";
    g.fillRect(x0, 0, 5, S);
    g.fillStyle = "rgba(220,206,188,0.12)";
    g.fillRect(x0 + 5, 0, 2, S);
    b.fillStyle = "#101010";
    b.fillRect(x0, 0, 5, S);
    rm.fillStyle = "#f0f0f0";
    rm.fillRect(x0, 0, 5, S);

    // Subtle cross-joint butt seams & galvanized countersunk bolts along plank rows!
    for (let jy = 128; jy < S; jy += 256) {
      const yj = (jy + (i % 3) * 85) % S;
      g.fillStyle = "rgba(25,18,12,0.62)";
      g.fillRect(x0 + 4, yj, pw - 8, 3);
      b.fillStyle = "#252525";
      b.fillRect(x0 + 4, yj, pw - 8, 3);
      // Pair of rusted/galvanized bolt heads flanking seam
      for (const dx of [pw * 0.28, pw * 0.72]) {
        g.fillStyle = "#3a3532";
        g.beginPath(); g.arc(x0 + dx, yj + 14, 4.2, 0, Math.PI * 2); g.fill();
        g.fillStyle = "rgba(230,225,215,0.45)";
        g.beginPath(); g.arc(x0 + dx - 1, yj + 13, 1.5, 0, Math.PI * 2); g.fill();
        b.fillStyle = "#e8e8e8";
        b.beginPath(); b.arc(x0 + dx, yj + 14, 4.2, 0, Math.PI * 2); b.fill();
      }
    }
  }

  // Soft vertical wet water-streaks (extra glossy specular streaks running down the ramp!)
  for (let w = 0; w < 14; w++) {
    const wx = r() * S, ww = 22 + r() * 48;
    const wg = g.createLinearGradient(wx, 0, wx + ww, 0);
    wg.addColorStop(0, "rgba(22,16,12,0)");
    wg.addColorStop(0.5, "rgba(22,16,12,0.16)");
    wg.addColorStop(1, "rgba(22,16,12,0)");
    g.fillStyle = wg;
    g.fillRect(wx, 0, ww, S);
    const rg = rm.createLinearGradient(wx, 0, wx + ww, 0);
    rg.addColorStop(0, "rgba(35,35,35,0)");
    rg.addColorStop(0.5, "rgba(35,35,35,0.55)");
    rg.addColorStop(1, "rgba(35,35,35,0)");
    rm.fillStyle = rg;
    rm.fillRect(wx, 0, ww, S);
  }

  return { map: toCol(cCol.canvas, rx, ry), bumpMap: toLin(cBmp.canvas, rx, ry), roughnessMap: toLin(cRgh.canvas, rx, ry) };
}

/** 1024px glossy creamy-gold grease / soap-slick PBR texture with frothy edges & wet specular waves. */
function makeGreasePbr(seed = 777): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#eed26c";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#181818"; // super slick wet oil (~0.09 roughness)
  rm.fillRect(0, 0, S, S);

  // Subtle creamy swirls & soapy froth ripples
  for (let i = 0; i < 48; i++) {
    const x = r() * S, y = r() * S, rad = 24 + r() * 68;
    const gr = g.createRadialGradient(x, y, 2, x, y, rad);
    const light = r() < 0.55;
    gr.addColorStop(0, light ? "rgba(255,248,205,0.34)" : "rgba(212,168,54,0.28)");
    gr.addColorStop(1, "rgba(238,210,108,0)");
    g.fillStyle = gr;
    g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();

    const br = b.createRadialGradient(x, y, 2, x, y, rad);
    br.addColorStop(0, light ? "rgba(210,210,210,0.35)" : "rgba(55,55,55,0.35)");
    br.addColorStop(1, "rgba(128,128,128,0)");
    b.fillStyle = br;
    b.beginPath(); b.arc(x, y, rad, 0, Math.PI * 2); b.fill();
  }
  return { map: toCol(cCol.canvas, 1, 2), bumpMap: toLin(cBmp.canvas, 1, 2), roughnessMap: toLin(cRgh.canvas, 1, 2) };
}

/** Procedural mottled pine-forest + wet alpine slate-granite texture for smooth cinema fjord mountains! */
function makeAlpineRockForestTex(seed = 909): THREE.CanvasTexture {
  const S = 512;
  const { canvas, ctx: g } = makeCanvas(S, S);
  const r = rng(seed);
  g.fillStyle = "#9a9e9a";
  g.fillRect(0, 0, S, S);
  // Subtle organic forest canopy stipple + vertical granite striations (multiplies cleanly with vertex colors!)
  for (let i = 0; i < 6500; i++) {
    const x = r() * S, y = r() * S;
    const rad = 1.5 + r() * 4.5;
    g.fillStyle = r() < 0.52 ? "rgba(38,48,42,0.16)" : "rgba(225,235,228,0.12)";
    g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < 160; i++) {
    const x = r() * S, y = r() * S, h = 25 + r() * 70;
    g.strokeStyle = r() < 0.5 ? "rgba(30,36,42,0.18)" : "rgba(210,218,225,0.12)";
    g.lineWidth = 1.5 + r() * 2.5;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 14, y + h); g.stroke();
  }
  return toCol(canvas, 5, 4);
}

/** Sculpted Empire Cinema Nordic spruce/pine tree (layered curved needle boughs, zero blocky cones!). */
function addCinemaPine(parent: THREE.Object3D, x: number, y: number, z: number, k = 1, seed = 601) {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);

  const bark = phys({ color: "#4a3322", roughness: 0.92 });
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14 * k, 0.34 * k, 6.2 * k, 8), bark);
  trunk.position.y = 3.1 * k;
  trunk.castShadow = true;
  g.add(trunk);

  const tints = ["#1d3d28", "#244930", "#2c5436", "#183322"];
  for (let tier = 0; tier < 6; tier++) {
    const ty = (1.9 + tier * 1.05) * k;
    const rad = (2.15 - tier * 0.30) * k;
    const branches = 7 - Math.floor(tier / 2);
    for (let b = 0; b < branches; b++) {
      const a = (b / branches) * Math.PI * 2 + tier * 0.55 + (r() - 0.5) * 0.25;
      const mat = phys({ color: tints[(tier + b) % tints.length], roughness: 0.82 });
      const bough = new THREE.Mesh(new THREE.ConeGeometry(rad * 0.42, rad * 1.15, 7), mat);
      bough.position.set(Math.cos(a) * rad * 0.36, ty, Math.sin(a) * rad * 0.36);
      bough.rotation.z = -Math.cos(a) * 0.62;
      bough.rotation.x = Math.sin(a) * 0.62;
      bough.castShadow = true;
      bough.receiveShadow = true;
      g.add(bough);
    }
  }
  const crown = new THREE.Mesh(new THREE.ConeGeometry(0.62 * k, 1.8 * k, 7), phys({ color: "#284d32", roughness: 0.80 }));
  crown.position.y = 8.1 * k;
  crown.castShadow = true;
  g.add(crown);
  return g;
}

function addShadowMesh(parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, pos?: [number, number, number], rot?: [number, number, number]) {
  const m = new THREE.Mesh(geo, mat);
  if (pos) m.position.set(...pos);
  if (rot) m.rotation.set(...rot);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

/** High-resolution smooth-shaded semi-realistic Norwegian fjord mountains (dark spruce slopes, wet slate granite, snow streaks & misty waterfalls!). */
function addAlpineRange(
  parent: THREE.Object3D,
  cx: number,
  cz: number,
  width: number,
  depth: number,
  maxH: number,
  seed: number,
  rotY = 0,
  detailTex: THREE.CanvasTexture,
  waterfall?: { u: number; width: number },
) {
  const r = rng(seed);
  const segX = 96, segZ = 44;
  const geo = new THREE.PlaneGeometry(width, depth, segX, segZ);
  geo.rotateX(-Math.PI / 2);

  const peaks: { px: number; pz: number; rx: number; rz: number; h: number }[] = [];
  for (let i = 0; i < 9; i++) {
    peaks.push({
      px: (i / 8 - 0.5) * width * 0.88 + (r() - 0.5) * width * 0.12,
      pz: (r() - 0.5) * depth * 0.34,
      rx: width * (0.12 + r() * 0.12),
      rz: depth * (0.26 + r() * 0.18),
      h: maxH * (0.56 + r() * 0.46),
    });
  }

  const pos = geo.getAttribute("position") as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  // Rich moody Nordic fjord palette (deep spruce forest + wet slate cliffs + muted glacial snow!)
  const cForestDeep = new THREE.Color("#1f3a2a");
  const cForestMid = new THREE.Color("#2e4f36");
  const cRockSlate = new THREE.Color("#3b4752");
  const cRockDark = new THREE.Color("#252f38");
  const cSnow = new THREE.Color("#e8f1fa");
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const ex = Math.max(0, 1 - Math.pow(Math.abs(x) / (width * 0.5), 2.5));
    const ez = Math.max(0, 1 - Math.pow(Math.abs(z) / (depth * 0.5), 2.3));
    const mask = ex * ez;

    let h = 0;
    for (const pk of peaks) {
      const dx = (x - pk.px) / pk.rx;
      const dz = (z - pk.pz) / pk.rz;
      const d = Math.sqrt(dx * dx + dz * dz);
      h = Math.max(h, pk.h * Math.exp(-Math.pow(d, 1.55) * 1.15));
    }
    const crag =
      Math.sin(x * 0.085 + seed) * Math.cos(z * 0.075 - seed * 0.3) * 6.2 +
      Math.abs(Math.sin(x * 0.21 - z * 0.14 + seed * 1.1)) * 4.2 +
      Math.sin(x * 0.46 + z * 0.39) * 1.5;
    const y = FJORD_WATER_Y - 2.6 + mask * Math.max(0, h + crag * (0.35 + 0.65 * (h / Math.max(1, maxH))));
    pos.setY(i, y);

    const elev = Math.max(0, (y - FJORD_WATER_Y) / Math.max(1, maxH));
    const nVal = 0.5 + 0.5 * Math.sin(x * 0.14 + z * 0.19 + seed);
    const gully = Math.abs(Math.sin(x * 0.24 + z * 0.11));
    if (elev < 0.48) {
      tmp.copy(cForestDeep).lerp(cForestMid, nVal * 0.72);
      if (gully < 0.30) tmp.lerp(cRockDark, 0.55);
    } else if (elev < 0.78) {
      const k = (elev - 0.48) / 0.30;
      tmp.copy(cForestDeep).lerp(cRockSlate, Math.min(1, k * 1.2));
      if (gully < 0.38) tmp.lerp(cRockDark, 0.50);
    } else {
      const k = Math.min(1, (elev - 0.78) / 0.18);
      tmp.copy(cRockSlate).lerp(cSnow, k * (0.58 + 0.38 * nVal));
    }
    colors[i * 3] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }

  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();

  const mat = phys({
    map: detailTex,
    bumpMap: detailTex,
    bumpScale: 0.22,
    vertexColors: true,
    roughness: 0.94,
    metalness: 0.0,
  });

  const grp = new THREE.Group();
  grp.position.set(cx, 0, cz);
  grp.rotation.y = rotY;
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  mesh.castShadow = false;
  grp.add(mesh);

  // Subtle natural wispy waterfall ribbons blended gently into the mountain shadow
  if (waterfall) {
    const wx = (waterfall.u - 0.5) * width * 0.62;
    const wz = depth * 0.28;
    const fallH = maxH * 0.48;
    const wCvs = document.createElement("canvas");
    wCvs.width = 128; wCvs.height = 512;
    const wg = wCvs.getContext("2d")!;
    wg.clearRect(0, 0, 128, 512);
    for (let s = 0; s < 10; s++) {
      const sx = 42 + (s / 9) * 44 + Math.sin(s * 2.1) * 5;
      const gr = wg.createLinearGradient(0, 0, 0, 512);
      gr.addColorStop(0.0, "rgba(225,242,252,0)");
      gr.addColorStop(0.18, "rgba(225,242,252,0.34)");
      gr.addColorStop(0.75, "rgba(240,250,255,0.48)");
      gr.addColorStop(1.0, "rgba(240,250,255,0)");
      wg.strokeStyle = gr;
      wg.lineWidth = 2.5 + (s % 3) * 1.8;
      wg.beginPath();
      wg.moveTo(sx, 18);
      wg.bezierCurveTo(sx - 4, 175, sx + 5, 340, sx + (s - 4.5) * 2.2, 496);
      wg.stroke();
    }
    const wfTex = new THREE.CanvasTexture(wCvs);
    wfTex.colorSpace = THREE.SRGBColorSpace;
    const wf = new THREE.Mesh(
      new THREE.PlaneGeometry(waterfall.width * 2.1, fallH),
      new THREE.MeshBasicMaterial({ map: wfTex, transparent: true, opacity: 0.72, depthWrite: false }),
    );
    wf.position.set(wx, FJORD_WATER_Y + fallH * 0.45, wz);
    wf.rotation.x = -0.34;
    grp.add(wf);
  }

  parent.add(grp);
}

/** Soft volumetric sunlit cumulus cloud clusters floating high over the Norwegian fjord! */
function addSkyClouds(parent: THREE.Object3D, seed = 555) {
  const r = rng(seed);
  const cloudMat = phys({
    color: "#f8fbff",
    roughness: 0.92,
    metalness: 0.0,
    emissive: new THREE.Color("#dcecff"),
    emissiveIntensity: 0.24,
  });
  const clusters: [number, number, number, number][] = [
    [-46, 68, -210, 1.8],
    [32, 74, -225, 2.0],
    [95, 64, -200, 1.7],
    [-98, 70, -195, 1.8],
  ];
  for (const [cx, cy, cz, sc] of clusters) {
    const cg = new THREE.Group();
    cg.position.set(cx, cy, cz);
    for (let i = 0; i < 7; i++) {
      const px = (i - 3) * 5.2 * sc + (r() - 0.5) * 3.0 * sc;
      const py = (1 - Math.abs(i - 3) / 3.6) * 4.4 * sc + (r() - 0.5) * 1.4 * sc;
      const pz = (r() - 0.5) * 4.5 * sc;
      const rad = (4.8 + (1 - Math.abs(i - 3) / 4) * 3.8 + r() * 1.8) * sc;
      const puff = new THREE.Mesh(new THREE.SphereGeometry(rad, 16, 12), cloudMat);
      puff.position.set(px, py, pz);
      puff.scale.set(1.35, 0.72, 0.85);
      cg.add(puff);
    }
    parent.add(cg);
  }
}

/** Build the continuous smooth curved wooden ramp mesh with longitudinal UVs & zero faceting! */
function buildCurvedRampGeometry(width: number, thickness: number, segs = 48): THREE.BufferGeometry {
  const maxRad = THREE.MathUtils.degToRad(FJORD_RAMP_MAX_DEG);
  const hw = width * 0.5;
  const pos: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];

  // Build top surface (0..segs), bottom surface, and left/right sides cleanly!
  // 1) Top walking surface: exact (sy, sz) at every angle theta!
  const addQuadStrip = (ptsL: THREE.Vector3[], ptsR: THREE.Vector3[], vScale: number, flip = false) => {
    const base = pos.length / 3;
    const n = ptsL.length;
    for (let i = 0; i < n; i++) {
      const v = (i / (n - 1)) * vScale;
      pos.push(ptsL[i].x, ptsL[i].y, ptsL[i].z);
      uv.push(0, v);
      pos.push(ptsR[i].x, ptsR[i].y, ptsR[i].z);
      uv.push(1, v);
    }
    for (let i = 0; i < n - 1; i++) {
      const a = base + i * 2;
      if (!flip) idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
      else idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
    }
  };

  const topL: THREE.Vector3[] = [], topR: THREE.Vector3[] = [];
  const botL: THREE.Vector3[] = [], botR: THREE.Vector3[] = [];

  // Include the flat greased apron (z = 0.0 -> -3.0) smoothly joined into the curved arc (theta = 0..78 deg)!
  const apronSteps = 6;
  for (let i = 0; i < apronSteps; i++) {
    const z = -(i / apronSteps) * 3.0;
    topL.push(new THREE.Vector3(-hw, 0, z));
    topR.push(new THREE.Vector3(hw, 0, z));
    botL.push(new THREE.Vector3(-hw, -thickness, z));
    botR.push(new THREE.Vector3(hw, -thickness, z));
  }
  for (let i = 0; i <= segs; i++) {
    const th = (i / segs) * maxRad;
    const sy = FJORD_RAMP_R * (1 - Math.cos(th));
    const sz = FJORD_RAMP_Z0 - FJORD_RAMP_R * Math.sin(th);
    const ny = Math.cos(th), nz = Math.sin(th);
    topL.push(new THREE.Vector3(-hw, sy, sz));
    topR.push(new THREE.Vector3(hw, sy, sz));
    botL.push(new THREE.Vector3(-hw, sy - thickness * ny, sz - thickness * nz));
    botR.push(new THREE.Vector3(hw, sy - thickness * ny, sz - thickness * nz));
  }

  addQuadStrip(topL, topR, 1.0, false);
  addQuadStrip(botL, botR, 1.0, true);
  addQuadStrip(topL, botL, 1.0, true);
  addQuadStrip(topR, botR, 1.0, false);

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

/** Build the upgraded Empire Cinema v2 Semi-Realistic Norwegian Fjord Greased Ramp set. */
export function buildFjordRamp(scene: THREE.Scene, params: FjordRampParams = {}) {
  const p = { ...FJORD_RAMP_DEFAULTS, ...params };
  const root = new THREE.Group();
  scene.add(root);

  // ---- Rich Semi-Realistic PBR Material Palette ----
  // Deep weathered reddish-mahogany cedar pier (matches reference contrast & catches warm golden sunlight!)
  const pierPbr = makeWoodPlankPbr("#5d3320", p.seed + 1, 2.5, 8, 12);
  const pierMat = phys({
    map: pierPbr.map,
    bumpMap: pierPbr.bumpMap,
    bumpScale: 0.055,
    roughnessMap: pierPbr.roughnessMap,
    roughness: 0.66,
    clearcoat: 0.24,
    clearcoatRoughness: 0.34,
  });

  // Continuous wet weathered dock-oak curved ramp (longitudinal planks catching bright sunlit grazing reflections!)
  const rampPbr = makeWetRampWoodPbr(p.seed + 2, 1, 3.6);
  const rampMat = phys({
    map: rampPbr.map,
    bumpMap: rampPbr.bumpMap,
    bumpScale: 0.05,
    roughnessMap: rampPbr.roughnessMap,
    roughness: 0.48,
    clearcoat: 0.44,
    clearcoatRoughness: 0.24,
  });

  // Dark wet espresso-walnut timber trusses & rails
  const trussPbr = makeWoodPlankPbr("#362318", p.seed + 3, 1, 3, 4);
  const trussMat = phys({
    map: trussPbr.map,
    bumpMap: trussPbr.bumpMap,
    bumpScale: 0.045,
    roughness: 0.82,
    clearcoat: 0.14,
  });

  // Weathered red-brick pedestal PBR (matching the classic brick trophy plinth!)
  const brickPbr = makeBrickPbr("#8f4634", p.seed + 9, 1.5, 1.5);
  const brickMat = phys({
    map: brickPbr.map,
    bumpMap: brickPbr.bumpMap,
    bumpScale: 0.045,
    roughnessMap: brickPbr.roughnessMap,
    roughness: 0.86,
  });

  const ironMat = phys({ color: "#232830", roughness: 0.36, metalness: 0.84 });
  const ropeMat = phys({ color: "#c9ae78", roughness: 0.92 });
  const buoyOrange = phys({ color: "#ff6618", roughness: 0.22, clearcoat: 0.72, clearcoatRoughness: 0.14 });
  const buoyWhite = phys({ color: "#f6f8fa", roughness: 0.36 });

  // ---- 1. RICH MAHOGANY WOODEN PIER DECK (z = +0.04 .. +28.0, top at y = 0.00) ----
  addShadowMesh(root, new RoundedBoxGeometry(8.8, 0.48, 27.92, 3, 0.04), pierMat, [0, -0.24, 14.02]);
  // Subtle dark timber edge trim beam running across front pier lip (clean visual seam with ramp!)
  addShadowMesh(root, new RoundedBoxGeometry(8.88, 0.22, 0.22, 2, 0.03), trussMat, [0, -0.34, 0.14]);
  // Left spectator pier wing (x = -13.6 .. -4.44, z = 6.0 .. 25.0, top at y = 0.00)
  addShadowMesh(root, new RoundedBoxGeometry(9.16, 0.48, 19.0, 3, 0.04), pierMat, [-9.02, -0.24, 15.5]);

  for (const x of [-3.9, 0.0, 3.9]) {
    addShadowMesh(root, new THREE.BoxGeometry(0.45, 0.42, 27.2), trussMat, [x, -0.70, 14.0]);
  }
  for (const x of [-12.8, -8.8, -5.2]) {
    addShadowMesh(root, new THREE.BoxGeometry(0.42, 0.42, 18.2), trussMat, [x, -0.70, 15.5]);
  }

  // Pier timber pilings with iron bolt collars
  const pierPilings: [number, number, boolean][] = [
    [-4.35, 1.2, true], [4.35, 1.2, true],
    [-4.35, 9.5, false], [4.35, 9.5, true],
    [-4.35, 17.5, false], [4.35, 17.5, true],
    [-4.35, 25.5, true], [4.35, 25.5, true],
    [-13.4, 6.4, true], [-13.4, 15.5, true], [-13.4, 24.6, true],
    [-8.8, 6.4, true], [-8.8, 24.6, false],
  ];
  for (const [px, pz, bollard] of pierPilings) {
    const topY = bollard ? 1.15 : -0.46;
    const botY = -9.0;
    const h = topY - botY;
    addShadowMesh(root, new THREE.CylinderGeometry(0.32, 0.36, h, 14), trussMat, [px, botY + h / 2, pz]);
    if (bollard) {
      addShadowMesh(root, new THREE.CylinderGeometry(0.35, 0.35, 0.14, 14), ironMat, [px, topY - 0.18, pz]);
    }
  }

  // Nautical hemp rope handrails
  const addRopeSpan = (a: [number, number, number], b: [number, number, number], sag = 0.22) => {
    const mid: [number, number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag, (a[2] + b[2]) / 2];
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(...a), new THREE.Vector3(...mid), new THREE.Vector3(...b)]);
    addShadowMesh(root, new THREE.TubeGeometry(curve, 14, 0.065, 8), ropeMat);
  };
  addRopeSpan([4.35, 0.95, 1.2], [4.35, 0.95, 9.5], 0.25);
  addRopeSpan([4.35, 0.95, 9.5], [4.35, 0.95, 17.5], 0.25);
  addRopeSpan([4.35, 0.95, 17.5], [4.35, 0.95, 25.5], 0.25);
  addRopeSpan([-13.4, 0.95, 6.4], [-13.4, 0.95, 15.5], 0.26);
  addRopeSpan([-13.4, 0.95, 15.5], [-13.4, 0.95, 24.6], 0.26);
  addRopeSpan([-13.4, 0.95, 6.4], [-8.8, 0.95, 6.4], 0.18);

  // Red & white lifebuoy on spectator pier
  const ringGrp = new THREE.Group();
  ringGrp.position.set(-12.9, 1.5, 6.4);
  ringGrp.rotation.y = Math.PI * 0.22;
  addShadowMesh(ringGrp, new THREE.TorusGeometry(0.68, 0.18, 12, 28), phys({ color: "#f8f9fb", roughness: 0.34 }));
  for (let i = 0; i < 4; i++) {
    const stripe = new THREE.Mesh(
      new THREE.TorusGeometry(0.68, 0.192, 10, 8, Math.PI * 0.18),
      phys({ color: "#dc2c24", roughness: 0.32 }),
    );
    stripe.rotation.z = (i / 4) * Math.PI * 2;
    ringGrp.add(stripe);
  }
  root.add(ringGrp);

  // ---- 2. CONTINUOUS SMOOTH CURVED WOODEN RAMP (apron + 0..78 deg arc, longitudinal wet oak PBR!) ----
  const rampGeo = buildCurvedRampGeometry(7.42, 0.40, 48);
  addShadowMesh(root, rampGeo, rampMat);

  // Twin curved dark-espresso timber side stringer rails flanking the ramp cleanly at x = ±3.88
  const maxRad = THREE.MathUtils.degToRad(FJORD_RAMP_MAX_DEG);
  for (const sx of [-1, 1]) {
    const railPts: THREE.Vector3[] = [new THREE.Vector3(sx * 3.88, -0.18, 0.0)];
    for (let i = 0; i <= 28; i++) {
      const th = (i / 28) * maxRad;
      const sy = FJORD_RAMP_R * (1 - Math.cos(th)) - 0.18 * Math.cos(th);
      const sz = FJORD_RAMP_Z0 - FJORD_RAMP_R * Math.sin(th) - 0.18 * Math.sin(th);
      railPts.push(new THREE.Vector3(sx * 3.88, sy, sz));
    }
    addShadowMesh(root, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(railPts), 48, 0.25, 10), trussMat);
  }

  // ---- 3. HIGH-GLOSS BUTTER-YELLOW GREASE SLICK WITH SPLASH TENDRILS! ----
  if (p.grease) {
    const gPbr = makeGreasePbr(p.seed + 55);
    const greaseMat = phys({
      map: gPbr.map,
      bumpMap: gPbr.bumpMap,
      bumpScale: 0.025,
      roughnessMap: gPbr.roughnessMap,
      roughness: 0.10,
      metalness: 0.02,
      clearcoat: 1.0,
      clearcoatRoughness: 0.04,
      transparent: true,
      opacity: 0.94,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2,
    });

    // Sculpted organic puddle + splash-tendril fingers licking up the ramp (sits cleanly 0.045 above wood!)
    const rows = 30, cols = 22;
    const gPos: number[] = [], gUv: number[] = [], gIdx: number[] = [];
    for (let j = 0; j <= rows; j++) {
      const v = j / rows; // 0 = z +0.50 (pier edge) -> 1 = theta 25 deg up curve
      let baseY = 0, baseZ = 0, ny = 1, nz = 0;
      if (v < 0.34) {
        const u = v / 0.34;
        baseZ = 0.50 - u * 3.50;
        baseY = 0.0;
      } else {
        const u = (v - 0.34) / 0.66;
        const th = u * THREE.MathUtils.degToRad(24);
        baseY = FJORD_RAMP_R * (1 - Math.cos(th));
        baseZ = FJORD_RAMP_Z0 - FJORD_RAMP_R * Math.sin(th);
        ny = Math.cos(th); nz = Math.sin(th);
      }
      const env = Math.sin(Math.PI * Math.pow(v, 0.68));
      const wobble = 1 + 0.16 * Math.sin(v * 21.0) + 0.11 * Math.cos(v * 33.0);
      const halfW = Math.max(0.24, 2.85 * env * wobble);
      for (let i = 0; i <= cols; i++) {
        const s = (i / cols) * 2 - 1;
        const x = s * halfW;
        // Organic splash tendrils reaching further up-ramp near left/right sides!
        const tendril = v > 0.62 ? (0.45 * Math.pow(Math.sin(s * 9.5) * 0.5 + 0.5, 2.5) * (v - 0.62) / 0.38) : 0;
        const lift = 0.044 + 0.024 * Math.max(0, 1 - s * s);
        const zShift = -tendril * 1.4 + 0.22 * Math.sin(s * 5.6 + v * 3.8) * (1 - Math.abs(s) * 0.35);
        const yShift = tendril * 0.42;
        gPos.push(x, baseY + ny * lift + yShift, baseZ + nz * lift + zShift * (1 - v * 0.4));
        gUv.push((s + 1) * 0.5, v);
      }
    }
    for (let j = 0; j < rows; j++) {
      for (let i = 0; i < cols; i++) {
        const a = j * (cols + 1) + i;
        gIdx.push(a, a + 1, a + cols + 1, a + 1, a + cols + 2, a + cols + 1);
      }
    }
    const gGeo = new THREE.BufferGeometry();
    gGeo.setAttribute("position", new THREE.Float32BufferAttribute(gPos, 3));
    gGeo.setAttribute("uv", new THREE.Float32BufferAttribute(gUv, 2));
    gGeo.setIndex(gIdx);
    gGeo.computeVertexNormals();
    const greaseMesh = new THREE.Mesh(gGeo, greaseMat);
    greaseMesh.receiveShadow = true;
    root.add(greaseMesh);

    // Extra glossy splashed oil droplets around the edges
    const splatSpots: [number, number, number][] = [
      [-2.85, -1.1, 0.32], [2.95, -2.0, 0.26], [-2.55, -4.5, 0.24], [2.72, -5.6, 0.28],
      [-1.95, 0.62, 0.20], [1.85, 0.52, 0.24], [-2.15, -7.8, 0.18], [2.30, -8.4, 0.20],
    ];
    for (const [sx, sz, rad] of splatSpots) {
      let sy = 0, rx = 0;
      if (sz < FJORD_RAMP_Z0) {
        const th = Math.asin(Math.min(0.95, (FJORD_RAMP_Z0 - sz) / FJORD_RAMP_R));
        sy = FJORD_RAMP_R * (1 - Math.cos(th));
        rx = th;
      }
      const splat = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad * 1.15, 0.032, 16), greaseMat);
      splat.position.set(sx, sy + 0.046 * Math.cos(rx), sz + 0.046 * Math.sin(rx));
      splat.rotation.x = rx;
      root.add(splat);
    }
  }

  // ---- 4. TOP WOODEN TOWER PLATFORM, DENSE SCAFFOLDING, BRICK PEDESTAL & STRIPED FLAGS ----
  addShadowMesh(root, new RoundedBoxGeometry(8.2, 0.44, 6.2, 3, 0.04), pierMat, [0, FJORD_TOP_Y - 0.22, -27.5]);

  const addBeam = (a: [number, number, number], b: [number, number, number], rad = 0.22) => {
    const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
    const len = va.distanceTo(vb);
    if (len < 0.05) return;
    const mid = va.clone().add(vb).multiplyScalar(0.5);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, len, 8), trussMat);
    m.position.copy(mid);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
    m.castShadow = true;
    m.receiveShadow = true;
    root.add(m);
  };

  // Dense authentic timber bents & bolted X-trusses under curved ramp + tall tower!
  const bentSpecs: { z: number; topY: number }[] = [
    { z: -7.2, topY: 0.22 },
    { z: -12.0, topY: 1.72 },
    { z: -16.8, topY: 4.72 },
    { z: -21.2, topY: 9.60 },
    { z: -24.6, topY: FJORD_TOP_Y - 0.35 },
    { z: -30.2, topY: FJORD_TOP_Y - 0.35 },
  ];
  for (let b = 0; b < bentSpecs.length; b++) {
    const { z, topY } = bentSpecs[b];
    for (const sx of [-1, 1]) {
      addBeam([sx * 3.55, -8.5, z], [sx * 3.55, topY, z], 0.26);
      // Bolted iron gusset collar near top of each vertical timber post
      if (topY > 1.2) {
        addShadowMesh(root, new THREE.CylinderGeometry(0.30, 0.30, 0.26, 10), ironMat, [sx * 3.55, topY - 0.55, z]);
      }
    }
    if (topY > 2.2) {
      addBeam([-3.55, topY - 0.55, z], [3.55, topY - 0.55, z], 0.19);
      if (topY > 1.8) addBeam([-3.55, 0.4, z], [3.55, 0.4, z], 0.17);
      for (const cy of [5.2, 10.4, 14.4]) {
        if (cy < topY - 1.35) addBeam([-3.55, cy, z], [3.55, cy, z], 0.17);
      }
    }
    if (b > 0) {
      const prev = bentSpecs[b - 1];
      const maxH = Math.min(prev.topY, topY) - 0.45;
      for (const sx of [-1, 1]) {
        const x = sx * 3.55;
        if (maxH > 0.1) {
          addBeam([x, -1.6, prev.z], [x, maxH, z], 0.14);
          addBeam([x, maxH, prev.z], [x, -1.6, z], 0.14);
        }
        if (b === bentSpecs.length - 1) {
          // Crisp ladder-like horizontal & diagonal X-braces inside tall tower!
          for (const [y0, y1] of [[0.6, 5.2], [5.2, 10.6], [10.6, 15.2]] as const) {
            addBeam([x, y0, prev.z], [x, y0, z], 0.15);
            addBeam([x, y0, prev.z], [x, y1, z], 0.13);
            addBeam([x, y1, prev.z], [x, y0, z], 0.13);
          }
        }
      }
    }
  }

  // Top platform dark-timber guardrails (open front entry lip!)
  const railH = 2.65;
  const posts: [number, number][] = [
    [-3.95, -24.65], [-3.95, -27.5], [-3.95, -30.35],
    [3.95, -24.65], [3.95, -27.5], [3.95, -30.35],
    [-1.4, -30.35], [1.4, -30.35],
  ];
  for (const [px, pz] of posts) {
    addShadowMesh(root, new RoundedBoxGeometry(0.24, railH, 0.24, 2, 0.03), trussMat, [px, FJORD_TOP_Y + railH / 2, pz]);
  }
  for (const ry of [FJORD_TOP_Y + railH - 0.12, FJORD_TOP_Y + railH * 0.52]) {
    addShadowMesh(root, new RoundedBoxGeometry(0.18, 0.16, 5.95, 2, 0.02), trussMat, [-3.95, ry, -27.5]);
    addShadowMesh(root, new RoundedBoxGeometry(0.18, 0.16, 5.95, 2, 0.02), trussMat, [3.95, ry, -27.5]);
    addShadowMesh(root, new RoundedBoxGeometry(8.1, 0.16, 0.18, 2, 0.02), trussMat, [0, ry, -30.35]);
  }

  // Striped fluttering cloth pennant flags on rear tower corners (never block side trophy pickup!)
  const addStripedFlag = (x: number, z: number, color: string, dir: number) => {
    const poleH = 4.9;
    addShadowMesh(root, new THREE.CylinderGeometry(0.08, 0.11, poleH, 10), phys({ color: "#e4eaf0", roughness: 0.28, metalness: 0.72 }), [x, FJORD_TOP_Y + poleH / 2, z]);
    addShadowMesh(root, new THREE.SphereGeometry(0.16, 12, 10), phys({ color: "#f8c028", roughness: 0.22, metalness: 0.85 }), [x, FJORD_TOP_Y + poleH + 0.08, z]);
    const cvs = document.createElement("canvas");
    cvs.width = 256; cvs.height = 128;
    const fg = cvs.getContext("2d")!;
    fg.fillStyle = color; fg.fillRect(0, 0, 256, 128);
    fg.fillStyle = "#f9fafc";
    for (let s = 1; s < 7; s += 2) fg.fillRect(s * 36, 0, 24, 128);
    const fTex = toCol(cvs, 1, 1);

    // Subtle sinusoidal waved triangular pennant cloth!
    const segs = 12;
    const fPos: number[] = [], fUv: number[] = [], fIdx: number[] = [];
    for (let i = 0; i <= segs; i++) {
      const u = i / segs;
      const fx = dir * u * 2.75;
      const fz = Math.sin(u * Math.PI * 2.2) * 0.14 * u;
      const yBot = u * 0.44;
      const yTop = 1.06 - u * 0.60;
      fPos.push(fx, yBot, fz, fx, yTop, fz);
      fUv.push(u, 0, u, 1);
    }
    for (let i = 0; i < segs; i++) {
      const a = i * 2;
      fIdx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
    const fGeo = new THREE.BufferGeometry();
    fGeo.setAttribute("position", new THREE.Float32BufferAttribute(fPos, 3));
    fGeo.setAttribute("uv", new THREE.Float32BufferAttribute(fUv, 2));
    fGeo.setIndex(fIdx);
    fGeo.computeVertexNormals();
    const flagMat = phys({ map: fTex, roughness: 0.65, side: THREE.DoubleSide });
    addShadowMesh(root, fGeo, flagMat, [x, FJORD_TOP_Y + poleH - 1.12, z]);
  };
  addStripedFlag(-3.95, -30.25, "#dd2e28", -1);
  addStripedFlag(3.95, -30.25, "#f2b820", 1);

  // Classic Weathered Red-Brick Trophy Pedestal at top tower (top at y = 19.16!)
  addShadowMesh(root, new RoundedBoxGeometry(1.72, 0.20, 1.72, 2, 0.04), trussMat, [0, FJORD_TOP_Y + 0.10, -26.8]);
  addShadowMesh(root, new RoundedBoxGeometry(1.36, 1.24, 1.36, 3, 0.04), brickMat, [0, FJORD_TOP_Y + 0.80, -26.8]);
  addShadowMesh(root, new RoundedBoxGeometry(1.66, 0.16, 1.66, 2, 0.04), phys({ color: "#4e4b48", roughness: 0.72 }), [0, FJORD_TOP_Y + 1.48, -26.8]);
  addShadowMesh(root, new RoundedBoxGeometry(1.28, 0.08, 1.28, 2, 0.02), phys({ color: "#521179", roughness: 0.72 }), [0, FJORD_TOP_Y + 1.59, -26.8]);

  // ---- 5. GLOSSY FLOATING ORANGE SAFETY BUOYS ----
  const buoyCoords: [number, number][] = [
    [-5.6, -2.2], [5.6, -2.2],
    [-6.0, -10.0], [6.0, -10.0],
    [-6.4, -18.5], [6.4, -18.5],
  ];
  for (const [bx, bz] of buoyCoords) {
    const bg = new THREE.Group();
    bg.position.set(bx, FJORD_WATER_Y + 0.12, bz);
    addShadowMesh(bg, new THREE.SphereGeometry(0.72, 24, 16), buoyOrange);
    addShadowMesh(bg, new THREE.TorusGeometry(0.70, 0.075, 8, 28), buoyWhite, [0, 0.04, 0], [Math.PI / 2, 0, 0]);
    const foam = new THREE.Mesh(
      new THREE.RingGeometry(0.74, 0.96, 28),
      new THREE.MeshBasicMaterial({ color: "#eef8ff", transparent: true, opacity: 0.44, depthWrite: false }),
    );
    foam.rotation.x = -Math.PI / 2;
    foam.position.y = -0.06;
    bg.add(foam);
    root.add(bg);
  }

  // ---- 6. SMOOTH SEMI-REALISTIC NORWEGIAN FJORD MOUNTAINS & PINE SHORELINE ----
  // (Uses CINEMA_DAY's painterly procedural sky clouds — zero round 3D cloud balls!)
  const alpineTex = makeAlpineRockForestTex(p.seed + 88);
  addAlpineRange(root, -84, -92, 138, 118, 76, p.seed + 31, 0.30, alpineTex, { u: 0.62, width: 2.2 });
  addAlpineRange(root, 88, -88, 140, 116, 72, p.seed + 43, -0.32, alpineTex, { u: 0.38, width: 1.9 });
  addAlpineRange(root, 4, -172, 260, 108, 84, p.seed + 59, 0.04, alpineTex, { u: 0.45, width: 1.8 });

  // Behind-pier grassy shoreline & lush Nordic spruce/pine trees
  const grassPbr = makeGrassPbr(p.seed + 71, 6, 4);
  const shoreMat = phys({
    map: grassPbr.map,
    bumpMap: grassPbr.bumpMap,
    bumpScale: 0.04,
    roughnessMap: grassPbr.roughnessMap,
    roughness: 0.90,
  });
  const bank = new THREE.Mesh(new RoundedBoxGeometry(120, 4.2, 42, 4, 0.8), shoreMat);
  bank.position.set(0, -1.9, 46.0);
  bank.receiveShadow = true;
  root.add(bank);

  const pineSpots: [number, number, number][] = [
    [-24, 33, 1.45], [-16, 36, 1.25], [15, 34, 1.35], [25, 31, 1.55],
    [-35, 29, 1.6], [36, 30, 1.5],
  ];
  pineSpots.forEach(([tx, tz, sc], idx) => {
    const ty = tz > 0 ? 0.1 : FJORD_WATER_Y - 0.5;
    addCinemaPine(root, tx, ty, tz, sc, p.seed + 300 + idx * 19);
  });
  const treeSpots: [number, number, number][] = [[-11, 35, 1.1], [10, 35, 1.15]];
  treeSpots.forEach(([tx, tz, sc], idx) => {
    const t = addCinemaTree(root, tx, tz, sc, p.seed + 100 + idx * 17);
    t.position.y = 0.1;
  });
  const bushSpots: [number, number, number][] = [
    [-16, 31, 1.2], [-7, 32, 1.0], [9, 31, 1.15], [19, 30, 1.3],
  ];
  bushSpots.forEach(([bx, bz, sc], idx) => {
    const b = addCinemaBush(root, bx, bz, sc, p.seed + 200 + idx * 13);
    b.position.y = 0.1;
  });
}
