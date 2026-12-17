// Outdoor night basketball park court matching the viral stuck-ball clip:
// terracotta-red acrylic court, teal/blue painted key with worn white lines,
// galvanized steel lattice hoop tower (matching outdoorHoop at [0, 9.2, -10.8]),
// tall dark floodlight poles with glowing LED panels & volumetric cones, chain-link park fence,
// warmly lit park trees, concrete path, wooden-slat park benches, distant park tents, moon, stars, night moths.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx/index";

export type NightCourtParams = {
  sideBench: boolean;
  rightPole: boolean;
  tents: boolean;
  truss: boolean;
};

export const NIGHT_COURT_DEFAULTS: NightCourtParams = {
  sideBench: true,
  rightPole: true,
  tents: true,
  truss: true,
};

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  return toTexture(canvas);
};
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const basic = (color: string, fog = true) => new THREE.MeshBasicMaterial({ color, fog });

// Weathered outdoor acrylic basketball court: 36 x 42 studs centered at (0, 0, 2)
// z = -14.5 is baseline (under backboard at z = -12.4, rim center at z = -10.8)
const courtTexture = () =>
  paint(1024, 1024, (g) => {
    const r = rng(701);
    // Base terracotta red acrylic surface
    g.fillStyle = "#a3473e";
    g.fillRect(0, 0, 1024, 1024);

    // Subtle tonal patches & weathering
    for (let i = 0; i < 65; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(130,45,38,0.14)" : "rgba(195,95,78,0.12)";
      g.beginPath();
      g.ellipse(r() * 1024, r() * 1024, 40 + r() * 110, 30 + r() * 90, r() * Math.PI, 0, Math.PI * 2);
      g.fill();
    }

    // Court coordinate mapper: world x in [-18, 18] -> u in [0, 1024]; world z in [-19, 23] -> v in [0, 1024]
    const mx = (wx: number) => ((wx + 18) / 36) * 1024;
    const mz = (wz: number) => ((wz + 19) / 42) * 1024;

    // Outer concrete apron border outside court lines (x outside +-14.5, z < -14.5)
    g.fillStyle = "#6c7278";
    g.fillRect(0, 0, 1024, mz(-14.5));
    g.fillRect(0, 0, mx(-14.5), 1024);
    g.fillRect(mx(14.5), 0, 1024 - mx(14.5), 1024);

    // Subtle concrete expansion joints on apron
    g.strokeStyle = "rgba(35,38,44,0.32)";
    g.lineWidth = 3;
    for (let wx = -18; wx <= 18; wx += 4.5) {
      g.beginPath(); g.moveTo(mx(wx), 0); g.lineTo(mx(wx), mz(-14.5)); g.stroke();
    }

    // Teal/slate-blue painted key (x in [-4.8, 4.8], z in [-14.5, -0.5])
    const kx0 = mx(-4.8), kx1 = mx(4.8), kz0 = mz(-14.5), kz1 = mz(-0.5);
    g.fillStyle = "#48869b";
    g.fillRect(kx0, kz0, kx1 - kx0, kz1 - kz0);
    // Subtle wear inside key
    for (let i = 0; i < 30; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(42,92,110,0.22)" : "rgba(110,165,180,0.16)";
      g.beginPath();
      g.ellipse(kx0 + r() * (kx1 - kx0), kz0 + r() * (kz1 - kz0), 14 + r() * 45, 10 + r() * 35, r() * 3, 0, Math.PI * 2);
      g.fill();
    }

    // White court markings (crisp with slight scuff wear)
    g.strokeStyle = "rgba(242,240,234,0.9)";
    g.lineWidth = 7;
    // Outer court boundary
    g.strokeRect(mx(-14.5), mz(-14.5), mx(14.5) - mx(-14.5), mz(22) - mz(-14.5));
    // Key box
    g.strokeRect(kx0, kz0, kx1 - kx0, kz1 - kz0);
    // Free-throw circle (centered at x=0, z=-0.5, radius=4.8)
    const cx = mx(0), cz = mz(-0.5), crx = (4.8 / 36) * 1024, cry = (4.8 / 42) * 1024;
    g.beginPath(); g.ellipse(cx, cz, crx, cry, 0, 0, Math.PI); g.stroke();
    g.setLineDash([14, 12]);
    g.beginPath(); g.ellipse(cx, cz, crx, cry, 0, Math.PI, Math.PI * 2); g.stroke();
    g.setLineDash([]);
    // Restricted arc under hoop (centered at z=-10.8)
    g.beginPath(); g.ellipse(cx, mz(-10.8), (2.5 / 36) * 1024, (2.5 / 42) * 1024, 0, 0, Math.PI); g.stroke();
    // 3-point arc (centered at z=-10.8, radius=13.2)
    g.beginPath(); g.ellipse(cx, mz(-10.8), (12.8 / 36) * 1024, (13.4 / 42) * 1024, 0, 0.14, Math.PI - 0.14); g.stroke();
    // Lane hash ticks along key
    for (const wz of [-11.5, -9.2, -6.8, -4.4]) {
      const y = mz(wz);
      g.beginPath(); g.moveTo(kx0 - 12, y); g.lineTo(kx0, y); g.stroke();
      g.beginPath(); g.moveTo(kx1, y); g.lineTo(kx1 + 12, y); g.stroke();
    }

    // Fine granular asphalt grit & sneaker scuffs across entire surface
    for (let i = 0; i < 18000; i++) {
      g.fillStyle = i % 3 === 0 ? "rgba(20,16,18,0.12)" : "rgba(255,245,235,0.08)";
      g.fillRect(r() * 1024, r() * 1024, 1.5, 1.5);
    }
    for (let i = 0; i < 120; i++) {
      g.strokeStyle = "rgba(30,28,32,0.14)";
      g.lineWidth = 1.5 + r() * 2;
      const sx = mx(-12 + r() * 24), sy = mz(-12 + r() * 20), a = r() * Math.PI * 2, l = 8 + r() * 22;
      g.beginPath(); g.moveTo(sx, sy); g.lineTo(sx + Math.cos(a) * l, sy + Math.sin(a) * l); g.stroke();
    }
  });

const woodPlankTex = () =>
  paint(512, 128, (g) => {
    const r = rng(733);
    g.fillStyle = "#8a5c38";
    g.fillRect(0, 0, 512, 128);
    for (let i = 0; i < 80; i++) {
      g.strokeStyle = r() < 0.5 ? "rgba(55,32,16,0.28)" : "rgba(180,130,85,0.22)";
      g.lineWidth = 1 + r() * 2.5;
      const y = r() * 128;
      g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(170, y + (r() - 0.5) * 14, 340, y + (r() - 0.5) * 14, 512, y); g.stroke();
    }
  });

const chainLinkTex = () =>
  paint(256, 256, (g) => {
    g.clearRect(0, 0, 256, 256);
    g.strokeStyle = "rgba(140,152,165,0.55)";
    g.lineWidth = 3;
    const step = 32;
    for (let i = -256; i < 512; i += step) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 256, 256); g.stroke();
      g.beginPath(); g.moveTo(i + 256, 0); g.lineTo(i, 256); g.stroke();
    }
  });

const grassTex = () =>
  paint(512, 512, (g) => {
    const r = rng(709);
    g.fillStyle = "#1d3828";
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 6500; i++) {
      g.fillStyle = ["#162e20", "#244732", "#2e543a", "#183324"][Math.floor(r() * 4)];
      g.fillRect(r() * 512, r() * 512, 2 + r() * 3, 4 + r() * 6);
    }
  });

// Build a wooden-slat park bench (reused on sideline AND matches hero bench thrown in S4!)
export const buildParkBenchMesh = (woodMat: THREE.Material, ironMat: THREE.Material): THREE.Group => {
  const g = new THREE.Group();
  // 4 seat slats
  for (let i = 0; i < 4; i++) {
    const slat = new THREE.Mesh(new RoundedBoxGeometry(4.4, 0.14, 0.34, 2, 0.03), woodMat);
    slat.position.set(0, 1.45, -0.52 + i * 0.38);
    slat.castShadow = true; slat.receiveShadow = true;
    g.add(slat);
  }
  // 3 backrest slats (angled slightly back)
  const back = new THREE.Group();
  back.position.set(0, 1.55, -0.78);
  back.rotation.x = -0.22;
  for (let i = 0; i < 3; i++) {
    const slat = new THREE.Mesh(new RoundedBoxGeometry(4.4, 0.32, 0.14, 2, 0.03), woodMat);
    slat.position.set(0, 0.42 + i * 0.38, 0);
    slat.castShadow = true; slat.receiveShadow = true;
    back.add(slat);
  }
  g.add(back);

  // Left and right dark cast-iron frames + legs + armrests
  for (const s of [-1.85, 1.85]) {
    // Front & back legs
    const fl = new THREE.Mesh(new RoundedBoxGeometry(0.16, 1.52, 0.16, 2, 0.03), ironMat);
    fl.position.set(s, 0.76, 0.62); fl.rotation.x = 0.08; fl.castShadow = true; g.add(fl);
    const bl = new THREE.Mesh(new RoundedBoxGeometry(0.16, 2.85, 0.16, 2, 0.03), ironMat);
    bl.position.set(s, 1.38, -0.82); bl.rotation.x = -0.14; bl.castShadow = true; g.add(bl);
    // Horizontal seat rail
    const sr = new THREE.Mesh(new RoundedBoxGeometry(0.14, 0.14, 1.55, 2, 0.02), ironMat);
    sr.position.set(s, 1.32, -0.05); sr.castShadow = true; g.add(sr);
    // Curved armrest bar
    const arm = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.12, 1.45, 2, 0.04), ironMat);
    arm.position.set(s, 2.08, -0.08); arm.castShadow = true; g.add(arm);
    const post = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.76, 0.12, 2, 0.02), ironMat);
    post.position.set(s, 1.7, 0.56); g.add(post);
  }
  // Cross brace under seat
  const brace = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 3.7, 8), ironMat);
  brace.rotation.z = Math.PI / 2;
  brace.position.set(0, 0.65, -0.1);
  g.add(brace);
  return g;
};

// Connect two 3D points with a cylinder strut
const makeStrut = (a: THREE.Vector3, b: THREE.Vector3, rad: number, mat: THREE.Material) => {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, len, 8), mat);
  m.position.copy(a).addScaledVector(dir, 0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  m.castShadow = true; m.receiveShadow = true;
  return m;
};

export const buildNightCourt = (scene: THREE.Scene, p: NightCourtParams): Vfx[] => {
  const r = rng(707);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
    const o = new THREE.Mesh(geo, m);
    o.position.set(x, y, z);
    o.castShadow = cast; o.receiveShadow = true;
    scene.add(o);
    return o;
  };

  // ---- 1. Ground: park grass + acrylic basketball court + concrete walkway
  const grass = grassTex(); grass.wrapS = grass.wrapT = THREE.RepeatWrapping; grass.repeat.set(16, 16);
  add(new THREE.PlaneGeometry(240, 240), std({ map: grass, roughness: 0.96 }), 0, -0.04, 0, false).rotation.x = -Math.PI / 2;

  const cTex = courtTexture();
  cTex.anisotropy = 8;
  const courtMat = std({ map: cTex, bumpMap: cTex, bumpScale: 0.03, roughness: 0.78, metalness: 0.04 });
  add(new THREE.PlaneGeometry(36, 42), courtMat, 0, 0, 2, false).rotation.x = -Math.PI / 2;

  // Low concrete curb edging around the court apron
  const curbMat = std({ color: "#787e85", roughness: 0.9 });
  add(new RoundedBoxGeometry(36.6, 0.24, 0.5, 2, 0.05), curbMat, 0, 0.08, -19.2, false);
  add(new RoundedBoxGeometry(0.5, 0.24, 42.6, 2, 0.05), curbMat, -18.2, 0.08, 2, false);
  add(new RoundedBoxGeometry(0.5, 0.24, 42.6, 2, 0.05), curbMat, 18.2, 0.08, 2, false);

  // Concrete park walkway behind the court (z = -24)
  add(new THREE.PlaneGeometry(110, 4.8), std({ color: "#686e76", roughness: 0.92 }), 0, -0.01, -24.5, false).rotation.x = -Math.PI / 2;

  // ---- 2. Iconic galvanized steel lattice/truss hoop tower behind backboard (x=0, z=-12.4 .. -17.8)
  if (p.truss) {
    const steel = std({ color: "#aeb6c2", metalness: 0.65, roughness: 0.36 });
    const darkSteel = std({ color: "#4c5460", metalness: 0.6, roughness: 0.45 });
    const padMat = std({ color: "#282c34", roughness: 0.85 });

    // Chamfered concrete base footing pad
    add(new RoundedBoxGeometry(3.4, 0.55, 3.8, 2, 0.08), std({ color: "#7c828a", roughness: 0.9 }), 0, 0.25, -16.8);
    // Steel base anchor plates + bolts
    for (const sx of [-1.1, 1.1]) {
      for (const sz of [-15.4, -18.0]) {
        add(new THREE.BoxGeometry(0.55, 0.1, 0.55), darkSteel, sx, 0.56, sz, false);
      }
    }

    // 4 main sloped corner chords rising from base (z=-15.4..-18.0, y=0.55) up to backboard back (z=-12.6..-14.6, y=10.8)
    const levels = 6;
    const ringPts = (t: number) => {
      const y = 0.55 + t * 10.25;
      const w = 1.1 - t * 0.28; // tapers slightly toward top
      const zFront = -15.4 + t * 2.55; // leans forward toward backboard at z=-12.85
      const zBack = -18.0 + t * 3.15;
      return [
        new THREE.Vector3(-w, y, zFront),
        new THREE.Vector3(w, y, zFront),
        new THREE.Vector3(w, y, zBack),
        new THREE.Vector3(-w, y, zBack),
      ];
    };

    const rings = Array.from({ length: levels + 1 }, (_, i) => ringPts(i / levels));
    for (let i = 0; i < levels; i++) {
      const A = rings[i], B = rings[i + 1];
      for (let c = 0; c < 4; c++) {
        const cn = (c + 1) % 4;
        // Main corner tube
        scene.add(makeStrut(A[c], B[c], 0.11, steel));
        // Horizontal rung
        scene.add(makeStrut(B[c], B[cn], 0.065, steel));
        // X diagonal cross-bracing on every face (iconic lattice look from the clip!)
        scene.add(makeStrut(A[c], B[cn], 0.055, steel));
        scene.add(makeStrut(A[cn], B[c], 0.055, steel));
      }
    }
    // Cantilever horizontal arm & top/bottom diagonal braces into the backboard back at y=9.2..11.5, z=-12.45
    const topR = rings[levels];
    const midR = rings[levels - 1];
    for (const [ci, bx, by] of [
      [0, -1.65, 11.2], [1, 1.65, 11.2],
      [0, -1.65, 9.2], [1, 1.65, 9.2],
    ] as const) {
      scene.add(makeStrut(topR[ci], new THREE.Vector3(bx, by, -12.55), 0.08, steel));
      scene.add(makeStrut(midR[ci], new THREE.Vector3(bx, by - 0.3, -12.55), 0.07, steel));
    }
    // Central heavy mounting neck beam straight to rim height (y=9.2)
    scene.add(makeStrut(new THREE.Vector3(0, 9.2, -14.1), new THREE.Vector3(0, 9.2, -12.5), 0.18, darkSteel));
    // Protective dark foam pads on lower front columns
    for (const sx of [-1.05, 1.05]) {
      const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 2.2, 10), padMat);
      pad.position.set(sx, 1.75, -15.1);
      pad.rotation.x = 0.24;
      scene.add(pad);
    }
  }

  // ---- 3. Tall floodlight towers with visible glowing LED fixtures + light cones + PointLights
  const disc = softDiscTexture(128, 0.05);
  const halo = (color: string, size: number, opacity: number, x: number, y: number, z: number, fog = false) => {
    const sp = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: disc, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, fog }),
    );
    sp.position.set(x, y, z); sp.scale.setScalar(size); scene.add(sp);
    return sp;
  };

  const poleMat = std({ color: "#22262e", metalness: 0.65, roughness: 0.4 });
  const housingMat = std({ color: "#343a44", metalness: 0.55, roughness: 0.42 });
  const ledGlow = basic("#fffaf0", false);
  // Soft smooth volumetric floodlight beam shader (fades smoothly at both side edges AND bottom!)
  const coneMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: { uColor: { value: new THREE.Color("#d8e8ff") } },
    vertexShader: /* glsl */ `
      varying vec2 vUv; varying vec3 vNormalV; varying vec3 vViewPos;
      void main() {
        vUv = uv;
        vNormalV = normalize(normalMatrix * normal);
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vViewPos = -mv.xyz;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor; varying vec2 vUv; varying vec3 vNormalV; varying vec3 vViewPos;
      void main() {
        float fresnel = pow(abs(dot(normalize(vNormalV), normalize(vViewPos))), 2.2);
        float vert = smoothstep(0.0, 0.92, vUv.y) * smoothstep(1.0, 0.88, vUv.y);
        float a = fresnel * vert * 0.14;
        gl_FragColor = vec4(uColor * a, a);
      }`,
  });

  const floodPole = (x: number, z: number, aimX: number, aimZ: number, withLight: boolean, h = 19.5) => {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    scene.add(g);
    // Tapered dark steel pole + collar base
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 0.8, 12), std({ color: "#727880", roughness: 0.9 }));
    base.position.y = 0.4; g.add(base);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.34, h, 12), poleMat);
    pole.position.y = h / 2; pole.castShadow = true; g.add(pole);
    // Cross-arm head facing toward court center
    const head = new THREE.Group();
    head.position.set(0, h, 0);
    head.rotation.y = Math.atan2(aimX - x, aimZ - z);
    g.add(head);
    const bar = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.22, 0.22, 2, 0.04), poleMat);
    head.add(bar);
    // 2 tilted LED floodlight housings
    for (const lx of [-1.05, 1.05]) {
      const lamp = new THREE.Group();
      lamp.position.set(lx, 0.2, 0.25);
      lamp.rotation.x = 0.52;
      head.add(lamp);
      lamp.add(new THREE.Mesh(new RoundedBoxGeometry(1.15, 0.72, 0.32, 2, 0.05), housingMat));
      const panel = new THREE.Mesh(new THREE.PlaneGeometry(0.98, 0.54), ledGlow);
      panel.position.z = 0.17;
      lamp.add(panel);
    }
    // Soft volumetric light beam cone angled onto court (fades softly to zero)
    const cone = new THREE.Mesh(new THREE.ConeGeometry(6.8, 18, 24, 1, true), coneMat);
    cone.position.set(0, -8.2, 4.4);
    cone.rotation.x = -0.46;
    head.add(cone);

    // Bright additive lens flare halo
    const wx = x + Math.sin(head.rotation.y) * 0.5;
    const wz = z + Math.cos(head.rotation.y) * 0.5;
    halo("#eef6ff", 6.5, 0.72, wx, h + 0.1, wz);
    halo("#b4d2ff", 14, 0.22, wx, h + 0.1, wz);

    if (withLight) {
      const pl = new THREE.PointLight("#eef4ff", 95, 44, 1.65);
      pl.position.set(x + Math.sin(head.rotation.y) * 2.5, h - 1.5, z + Math.cos(head.rotation.y) * 2.5);
      scene.add(pl);
    }
  };

  // Right pole right next to the hoop (matches the real clip's dark pole on the right of the rim!)
  if (p.rightPole) floodPole(7.8, -12.6, -2, -2, true, 18.8);
  // Left & rear floodlight towers
  floodPole(-16.5, -13.5, 0, -4, true, 19.5);
  floodPole(16.8, 13.5, 0, -4, false, 19.5);
  floodPole(-16.5, 13.5, 0, -4, false, 19.5);

  // ---- 4. Chain-link perimeter park fence behind court (z = -20.5) and sides (x = +-20.5)
  const fencePostMat = std({ color: "#3b424c", metalness: 0.6, roughness: 0.45 });
  const linkTex = chainLinkTex(); linkTex.wrapS = linkTex.wrapT = THREE.RepeatWrapping; linkTex.repeat.set(14, 3);
  const fenceMeshMat = new THREE.MeshBasicMaterial({ map: linkTex, transparent: true, opacity: 0.65, side: THREE.DoubleSide, depthWrite: false });
  const fh = 6.2;
  // Back fence
  add(new THREE.PlaneGeometry(42, fh), fenceMeshMat, 0, fh / 2, -20.5, false);
  add(new THREE.CylinderGeometry(0.08, 0.08, 42, 8), fencePostMat, 0, fh, -20.5, false).rotation.z = Math.PI / 2;
  for (let x = -20; x <= 20; x += 5) {
    add(new THREE.CylinderGeometry(0.11, 0.11, fh + 0.2, 8), fencePostMat, x, fh / 2, -20.5, false);
  }
  // Side fences (far outside court so never blocking camera)
  const linkSide = chainLinkTex(); linkSide.wrapS = linkSide.wrapT = THREE.RepeatWrapping; linkSide.repeat.set(16, 3);
  const sideFenceMat = new THREE.MeshBasicMaterial({ map: linkSide, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false });
  for (const sx of [-20.5, 20.5]) {
    const sf = add(new THREE.PlaneGeometry(44, fh), sideFenceMat, sx, fh / 2, 1.5, false);
    sf.rotation.y = Math.PI / 2;
    const rail = add(new THREE.CylinderGeometry(0.08, 0.08, 44, 8), fencePostMat, sx, fh, 1.5, false);
    rail.rotation.x = Math.PI / 2;
    for (let z = -20; z <= 22; z += 6) {
      add(new THREE.CylinderGeometry(0.11, 0.11, fh + 0.2, 8), fencePostMat, sx, fh / 2, z, false);
    }
  }

  // ---- 5. Park benches & sideline props (far from portrait lens lines!)
  const woodMat = std({ map: woodPlankTex(), roughness: 0.72 });
  const ironMat = std({ color: "#232830", metalness: 0.6, roughness: 0.45 });

  // Hero sideline bench on right edge (hidden when Brian grabs it in S4+)
  if (p.sideBench) {
    const b1 = buildParkBenchMesh(woodMat, ironMat);
    b1.position.set(12.2, 0, -5.5);
    b1.rotation.y = -Math.PI / 2;
    scene.add(b1);
  }
  // Second park bench outside the fence along the walkway
  const b2 = buildParkBenchMesh(woodMat, ironMat);
  b2.position.set(-8.5, 0, -23.0);
  b2.rotation.y = 0.08;
  scene.add(b2);

  // Park trash bin & water cooler on far left sideline (x = -15.5, z = -7)
  const binMat = std({ color: "#2b5e46", roughness: 0.55, metalness: 0.25 });
  add(new THREE.CylinderGeometry(0.65, 0.55, 1.9, 14), binMat, -15.5, 0.95, -8.5);
  add(new THREE.TorusGeometry(0.65, 0.06, 8, 16), ironMat, -15.5, 1.9, -8.5).rotation.x = Math.PI / 2;
  // Orange/white sports cooler jug next to bench
  add(new THREE.CylinderGeometry(0.55, 0.52, 1.35, 16), std({ color: "#e86a24", roughness: 0.45 }), 12.8, 0.68, -9.2);
  add(new THREE.CylinderGeometry(0.58, 0.58, 0.22, 16), std({ color: "#f2f2ee", roughness: 0.5 }), 12.8, 1.42, -9.2);

  // ---- 6. Distant park picnic tents / playground canopies (echoing the real clip's background!)
  if (p.tents) {
    const tent = (x: number, z: number, col: string, rot: number) => {
      const tg = new THREE.Group();
      tg.position.set(x, 0, z); tg.rotation.y = rot;
      scene.add(tg);
      const canopy = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.9, 4), std({ color: col, roughness: 0.8, emissive: col, emissiveIntensity: 0.15 }));
      canopy.position.y = 2.65; canopy.rotation.y = Math.PI / 4; tg.add(canopy);
      const body = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.7, 3.4), std({ color: col, roughness: 0.85, emissive: col, emissiveIntensity: 0.1 }));
      body.position.y = 0.85; tg.add(body);
    };
    tent(-9.5, -29, "#4e8a5e", 0.2);
    tent(-1.5, -31, "#b8a846", -0.15);
    tent(11.5, -28.5, "#3f7a68", 0.35);
  }

  // Warm park walkway bollard lamps behind fence (adds warm depth pools against cool night sky)
  const bollardMat = std({ color: "#2d323a", metalness: 0.5, roughness: 0.5 });
  for (const bx of [-15, -4.5, 5.5, 16]) {
    add(new THREE.CylinderGeometry(0.16, 0.2, 1.7, 10), bollardMat, bx, 0.85, -22.2, false);
    add(new THREE.CylinderGeometry(0.15, 0.15, 0.35, 10), basic("#ffe09a"), bx, 1.55, -22.2, false);
    halo("#ffc468", 2.8, 0.42, bx, 1.55, -22.0, true);
  }

  // ---- 7. Lush park trees framing the court (lit warmly from below by floodlights, never flat black!)
  const leafGeo = new THREE.IcosahedronGeometry(0.55, 0);
  const trunkMat = std({ color: "#4a3728", roughness: 0.95 });
  const crowns = new THREE.InstancedMesh(
    leafGeo,
    std({ color: "#ffffff", roughness: 0.85, flatShading: true, emissive: "#152b1c", emissiveIntensity: 0.55 }),
    5600,
  );
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  let leafN = 0;
  const clump = (cx: number, cy: number, cz: number, w: number, h: number, n: number, cols: string[], size = 1.6) => {
    for (let j = 0; j < n && leafN < 5600; j++, leafN++) {
      const a = r() * Math.PI * 2, e = Math.asin(r() * 2 - 1), d = 0.68 + r() * 0.36;
      E.set(r() * 3, r() * 3, r() * 3); Q.setFromEuler(E);
      crowns.setMatrixAt(
        leafN,
        M.compose(
          new THREE.Vector3(cx + Math.cos(a) * Math.cos(e) * w * d, cy + Math.sin(e) * h * d, cz + Math.sin(a) * Math.cos(e) * w * d),
          Q,
          new THREE.Vector3(size, size * 0.78, size),
        ),
      );
      crowns.setColorAt(leafN, new THREE.Color(cols[Math.floor(r() * cols.length)]));
    }
  };

  // Floodlight-washed vibrant park tree greens (matching the lush lit canopies in the clip!)
  const PARK_GREENS = ["#2c6336", "#3a7842", "#23522d", "#4c8a48", "#326d3a"];
  const treeSpecs: readonly [number, number, number, number][] = [
    [-13.5, -24.5, 11.5, 5.2],
    [-4.5, -26.5, 13.0, 5.6],
    [5.0, -25.0, 12.2, 5.4],
    [14.5, -24.5, 11.8, 5.2],
    [-24.5, -18.0, 13.5, 5.8],
    [24.5, -16.5, 13.0, 5.6],
    [-25.5, -2.0, 12.0, 5.4],
    [25.5, 0.0, 12.5, 5.5],
    [-19.5, -34.0, 14.5, 6.2],
    [0.0, -37.0, 15.0, 6.5],
    [19.5, -35.0, 14.5, 6.2],
  ];
  for (const [tx, tz, th, tw] of treeSpecs) {
    add(new THREE.CylinderGeometry(0.32, 0.56, th * 0.74, 10), trunkMat, tx, th * 0.37, tz, false);
    clump(tx, th, tz, tw, tw * 0.76, 260, PARK_GREENS, 1.85);
    for (let k = 0; k < 2; k++) {
      clump(tx + (r() - 0.5) * tw * 1.4, th - 1.2 + r() * 2.8, tz + (r() - 0.5) * 2.2, tw * 0.58, tw * 0.48, 100, PARK_GREENS, 1.5);
    }
  }
  // Low park bushes outside the fence
  for (let x = -22; x <= 22; x += 2.6) {
    clump(x + (r() - 0.5) * 0.8, 1.2 + r() * 0.4, -21.4 - r() * 0.8, 1.4, 1.1, 30, ["#224c2c", "#2d5f36", "#397240"], 0.8);
  }
  crowns.count = leafN;
  scene.add(crowns);

  // Subtle moonlight rim from upper-left rear
  const moonRim = new THREE.DirectionalLight("#90b4ff", 1.15);
  moonRim.position.set(-18, 22, -26);
  scene.add(moonRim);

  // ---- 8. Moon & stars in upper indigo sky
  const moonT = paint(256, 128, (g) => {
    g.fillStyle = "#fff8dc"; g.fillRect(0, 0, 256, 128);
    for (let i = 0; i < 45; i++) {
      g.fillStyle = `rgba(186,174,142,${0.2 + r() * 0.35})`;
      g.beginPath(); g.ellipse(r() * 256, r() * 128, 3 + r() * 18, 2 + r() * 12, r() * 3, 0, Math.PI * 2); g.fill();
    }
  });
  const MX = -16, MY = 44, MZ = -210;
  add(new THREE.SphereGeometry(9.5, 32, 22), new THREE.MeshBasicMaterial({ map: moonT, fog: false }), MX, MY, MZ, false);
  halo("#bfd4ff", 48, 0.5, MX, MY, MZ + 2);
  halo("#6c8fff", 110, 0.24, MX, MY, MZ + 4);

  const pts: number[] = [];
  for (let i = 0; i < 550; i++) {
    const a = r() * Math.PI * 2, e = 0.08 + r() * r() * 1.25, R = 520;
    pts.push(Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R);
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: "#e4ecff", size: 2, sizeAttenuation: false, fog: false })));

  // ---- 9. Drifting night moths / dust motes around the floodlights
  const motes = Array.from({ length: 28 }, () => {
    const nearRight = r() < 0.55;
    const x = (nearRight ? 7.8 : -14) + (r() - 0.5) * 9;
    const y = 11.5 + r() * 7.5;
    const z = -12 + (r() - 0.5) * 8;
    const ph = r() * Math.PI * 2, sp = 0.7 + r() * 0.9;
    const core = halo("#fff8cc", 0.18, 0.85, x, y, z, true);
    return { x, y, z, ph, sp, core };
  });

  return [
    {
      object: new THREE.Group(),
      update: (f) => {
        for (const m of motes) {
          const t = f * 0.045 * m.sp + m.ph;
          m.core.position.set(m.x + Math.sin(t) * 1.1, m.y + Math.sin(t * 1.6) * 0.55, m.z + Math.cos(t * 0.9) * 0.8);
          (m.core.material as THREE.SpriteMaterial).opacity = 0.5 + 0.45 * Math.sin(f * 0.22 * m.sp + m.ph * 2);
        }
      },
    },
  ];
};
