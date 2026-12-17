// Empire Cinema VFX for `funny-skeleton-backflip`:
// 1. `skeletonKiosk`: glossy crimson & champagne-gold airport X-ray kiosk ("SEE YOUR SKELETON!") with deep recessed
//    X-ray cavity, live scanline HUD, depth camera bar, and animated cyan portal ripple rings.
// 2. `cartoonSkeleton`: articulated 3D Pixar-clean Roblox-proportioned skeleton with sculpted skull, expressive brows,
//    ribcage, spine, pelvis, knobby bone joints, optional golden boarding pass, smooth X-ray->3D ivory transition,
//    and stateless frame-accurate animation modes (mirrorTest, mirrorFlip, stepOut, gateCheckin, bgWave).
// 3. `rollingSuitcase`: Empire Studios purple-and-gold ribbed hardshell carry-on suitcase with spinner wheels,
//    "ES" luggage tag, and telescopic chrome handle.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { evalTrack } from "../core/ease";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const d2r = Math.PI / 180;

type NumKey = { f: number; v: number; ease?: string };
type VecKey = { f: number; pos: [number, number, number]; ease?: string };

const evalNum = (keys: NumKey[] | undefined, f: number, fallback: number): number => {
  if (!keys || keys.length === 0) return fallback;
  return evalTrack(keys.map((k) => ({ ...k, ease: k.ease ?? "linear" })) as never, f);
};

const evalVec = (keys: VecKey[] | undefined, f: number, fallback: [number, number, number]): [number, number, number] => {
  if (!keys || keys.length === 0) return fallback;
  const x = evalTrack(keys.map((k) => ({ f: k.f, v: k.pos[0], ease: k.ease ?? "linear" })) as never, f);
  const y = evalTrack(keys.map((k) => ({ f: k.f, v: k.pos[1], ease: k.ease ?? "linear" })) as never, f);
  const z = evalTrack(keys.map((k) => ({ f: k.f, v: k.pos[2], ease: k.ease ?? "linear" })) as never, f);
  return [x, y, z];
};

// =================================================================================================
// 1. SKELETON KIOSK ("SEE YOUR SKELETON!")
// =================================================================================================

const makeKioskHeaderTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 224);
  const bg = g.createLinearGradient(0, 0, 0, 224);
  bg.addColorStop(0, "#d9222a");
  bg.addColorStop(1, "#a3141a");
  g.fillStyle = bg;
  g.fillRect(0, 0, 1024, 224);
  g.strokeStyle = "#f2cf7c";
  g.lineWidth = 10;
  g.strokeRect(10, 10, 1004, 204);

  // Cute twin cartoon skull badges on left & right
  const drawSkull = (cx: number, cy: number) => {
    g.fillStyle = "#ffffff";
    g.beginPath(); g.arc(cx, cy - 8, 36, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.roundRect(cx - 22, cy + 12, 44, 24, 8); g.fill();
    g.fillStyle = "#161a24";
    g.beginPath(); g.arc(cx - 13, cy - 10, 9, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(cx + 13, cy - 10, 9, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.moveTo(cx, cy + 2); g.lineTo(cx - 5, cy + 12); g.lineTo(cx + 5, cy + 12); g.closePath(); g.fill();
    g.strokeStyle = "#161a24"; g.lineWidth = 3;
    for (const tx of [-10, 0, 10]) { g.beginPath(); g.moveTo(cx + tx, cy + 24); g.lineTo(cx + tx, cy + 34); g.stroke(); }
  };
  drawSkull(86, 114);
  drawSkull(938, 114);

  g.fillStyle = "#ffffff";
  g.font = "900 66px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.shadowColor = "rgba(0,0,0,0.45)";
  g.shadowBlur = 10;
  g.fillText("SEE YOUR SKELETON!", 512, 118);
  return toTexture(canvas);
};

const makeXrayScreenTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 896);
  const bg = g.createRadialGradient(256, 448, 40, 256, 448, 480);
  bg.addColorStop(0, "#104c8a");
  bg.addColorStop(0.55, "#0a2a54");
  bg.addColorStop(1, "#05142a");
  g.fillStyle = bg;
  g.fillRect(0, 0, 512, 896);

  // Subtle cyan biometric grid
  g.strokeStyle = "rgba(92, 224, 255, 0.14)";
  g.lineWidth = 2;
  for (let x = 32; x < 512; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 896); g.stroke(); }
  for (let y = 32; y < 896; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); }

  // Corner scanner brackets
  g.strokeStyle = "#6ae8ff";
  g.lineWidth = 6;
  const br = (x: number, y: number, dx: number, dy: number) => {
    g.beginPath(); g.moveTo(x + dx * 42, y); g.lineTo(x, y); g.lineTo(x, y + dy * 42); g.stroke();
  };
  br(28, 28, 1, 1); br(484, 28, -1, 1); br(28, 868, 1, -1); br(484, 868, -1, -1);

  // HUD text
  g.fillStyle = "#88f0ff";
  g.font = "800 24px Arial";
  g.textAlign = "center";
  g.fillText("X-RAY MOTION SCAN • LIVE", 256, 62);
  g.fillStyle = "rgba(136,240,255,0.65)";
  g.font = "700 18px Arial";
  g.fillText("STAND HERE TO SYNC", 256, 858);
  return toTexture(canvas);
};

export function buildSkeletonKiosk(p: Record<string, any>): Vfx {
  const root = new THREE.Group();
  const pos: [number, number, number] = p.pos ?? [1.5, 0, -3.4];
  root.position.set(...pos);
  root.rotation.y = (p.yaw ?? 0) * d2r;

  const redMat = phys({ color: "#c41d24", roughness: 0.28, clearcoat: 0.52, clearcoatRoughness: 0.22 });
  const goldMat = phys({ color: "#e0b862", metalness: 0.68, roughness: 0.28 });
  const darkBezel = phys({ color: "#1a202c", metalness: 0.42, roughness: 0.36 });

  // Stepped gold-trimmed plinth base (y = 0..0.95)
  const plinth = new THREE.Mesh(new RoundedBoxGeometry(5.1, 0.36, 1.85, 3, 0.06), goldMat);
  plinth.position.set(0, 0.18, 0); plinth.castShadow = true; plinth.receiveShadow = true; root.add(plinth);
  const lower = new THREE.Mesh(new RoundedBoxGeometry(4.75, 0.92, 1.52, 4, 0.1), redMat);
  lower.position.set(0, 0.72, 0); lower.castShadow = true; lower.receiveShadow = true; root.add(lower);

  // Main outer cabinet frame (built around recessed screen cavity so ZERO Z-fighting!)
  // Back solid cabinet body (z = -0.66..+0.02)
  const backBody = new THREE.Mesh(new RoundedBoxGeometry(4.65, 7.6, 0.72, 4, 0.12), redMat);
  backBody.position.set(0, 4.75, -0.32); backBody.castShadow = true; backBody.receiveShadow = true; root.add(backBody);
  // Left & Right side pillars (z = +0.02..+0.64)
  for (const sx of [-2.06, 2.06]) {
    const pillar = new THREE.Mesh(new RoundedBoxGeometry(0.56, 6.2, 0.68, 3, 0.08), redMat);
    pillar.position.set(sx, 4.18, 0.3); pillar.castShadow = true; pillar.receiveShadow = true; root.add(pillar);
    // Gold vertical accent strip on front-outer edge (cleanly offset!)
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.1, 6.1, 0.1), goldMat);
    strip.position.set(sx + Math.sign(sx) * 0.24, 4.18, 0.62); root.add(strip);
  }
  // Top marquee cabinet box (y = 7.18..8.52)
  const topBox = new THREE.Mesh(new RoundedBoxGeometry(4.82, 1.38, 1.48, 4, 0.12), redMat);
  topBox.position.set(0, 7.86, 0.02); topBox.castShadow = true; topBox.receiveShadow = true; root.add(topBox);
  const goldTrimTop = new THREE.Mesh(new RoundedBoxGeometry(4.94, 0.16, 1.56, 3, 0.04), goldMat);
  goldTrimTop.position.set(0, 8.58, 0.02); root.add(goldTrimTop);
  const goldTrimMid = new THREE.Mesh(new THREE.BoxGeometry(4.76, 0.12, 0.72), goldMat);
  goldTrimMid.position.set(0, 7.16, 0.32); root.add(goldTrimMid);

  // Header sign plate ("SEE YOUR SKELETON!") offset +0.04 ahead of topBox front (+0.76)
  const headTex = makeKioskHeaderTex();
  const headPlate = new THREE.Mesh(
    new THREE.PlaneGeometry(4.48, 0.98),
    new THREE.MeshStandardMaterial({ map: headTex, emissiveMap: headTex, emissive: "#ffffff", emissiveIntensity: 0.34, roughness: 0.28 }),
  );
  headPlate.position.set(0, 7.86, 0.80);
  root.add(headPlate);

  // Inner dark metallic bezel lining the recessed screen cavity
  const bezelTop = new THREE.Mesh(new THREE.BoxGeometry(3.62, 0.14, 0.56), darkBezel);
  bezelTop.position.set(0, 7.04, 0.34); root.add(bezelTop);
  const bezelBot = new THREE.Mesh(new THREE.BoxGeometry(3.62, 0.14, 0.56), darkBezel);
  bezelBot.position.set(0, 1.24, 0.34); root.add(bezelBot);
  // Sensor camera bar with glowing green indicator dot
  const camBar = new THREE.Mesh(new RoundedBoxGeometry(1.1, 0.22, 0.24, 2, 0.05), darkBezel);
  camBar.position.set(0, 7.02, 0.62); root.add(camBar);
  const camLed = new THREE.Mesh(
    new THREE.SphereGeometry(0.055, 10, 10),
    new THREE.MeshStandardMaterial({ color: "#5cff96", emissive: "#38f078", emissiveIntensity: 0.9 }),
  );
  camLed.position.set(0.32, 7.02, 0.74); root.add(camLed);

  // Recessed glowing X-Ray Screen backplate (z = +0.09, safely 0.05 studs ahead of backBody front +0.04!)
  const scrTex = makeXrayScreenTex();
  const screenMat = new THREE.MeshStandardMaterial({
    map: scrTex,
    emissiveMap: scrTex,
    emissive: "#a0ecff",
    emissiveIntensity: 0.52,
    roughness: 0.18,
  });
  const screenPlane = new THREE.Mesh(new THREE.PlaneGeometry(3.54, 5.72), screenMat);
  screenPlane.position.set(0, 4.14, 0.09);
  root.add(screenPlane);

  // Animated cyan portal ripple rings at front of screen glass (z = +0.58) — flares when skeleton steps OUT!
  const portalGroup = new THREE.Group();
  portalGroup.position.set(0, 3.85, 0.58);
  root.add(portalGroup);
  const ringMat1 = new THREE.MeshBasicMaterial({ color: "#76f4ff", transparent: true, opacity: 0, depthWrite: false });
  const ringMat2 = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0, depthWrite: false });
  const ring1 = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.08, 12, 36), ringMat1);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.05, 10, 32), ringMat2);
  const portalDisc = new THREE.Mesh(
    new THREE.CircleGeometry(1.25, 32),
    new THREE.MeshBasicMaterial({ color: "#4de4ff", transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }),
  );
  portalGroup.add(ring1, ring2, portalDisc);

  // Subtle cyan local glow light casting gentle blue fill onto Brian in front of the screen
  const screenLight = new THREE.PointLight("#58d4ff", 1.8, 7.5, 2);
  screenLight.position.set(0, 4.0, 1.35);
  root.add(screenLight);

  const portalKeys = p.portalKeys as NumKey[] | undefined;

  return {
    object: root,
    update: (f) => {
      const pv = evalNum(portalKeys, f, 0);
      portalGroup.visible = pv > 0.01;
      if (pv > 0.01) {
        const pulse = 1 + Math.sin(f * 0.45) * 0.08;
        ring1.scale.setScalar((0.55 + pv * 0.95) * pulse);
        ring2.scale.setScalar((0.35 + pv * 0.72) * (1 + Math.cos(f * 0.55) * 0.1));
        portalDisc.scale.setScalar(0.5 + pv * 0.85);
        ringMat1.opacity = Math.min(0.85, pv * 0.95);
        ringMat2.opacity = Math.min(0.7, pv * 0.75);
        (portalDisc.material as THREE.MeshBasicMaterial).opacity = Math.min(0.26, pv * 0.28);
      }
      screenLight.intensity = 1.6 + pv * 3.0;
    },
  };
}

// =================================================================================================
// 2. ARTICULATED 3D CARTOON SKELETON (`cartoonSkeleton`)
// =================================================================================================

/** Helper to build a stylized Pixar-clean cartoon bone (tapered shaft + paired knobby condyle ends). */
const makeBone = (len: number, rad: number, mat: THREE.Material) => {
  const g = new THREE.Group();
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.78, rad * 0.72, len, 12), mat);
  shaft.castShadow = true; shaft.receiveShadow = true;
  g.add(shaft);
  const kGeo = new THREE.SphereGeometry(rad * 1.05, 12, 10);
  for (const sy of [-len * 0.48, len * 0.48]) {
    for (const sx of [-rad * 0.42, rad * 0.42]) {
      const k = new THREE.Mesh(kGeo, mat);
      k.position.set(sx, sy, 0); k.castShadow = true;
      g.add(k);
    }
  }
  return g;
};

const makeBoardingPassTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  g.fillStyle = "#f9f2df";
  g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#521179";
  g.fillRect(0, 0, 512, 68);
  g.fillStyle = "#fcaa00";
  g.fillRect(0, 68, 512, 12);
  g.fillStyle = "#ffffff";
  g.font = "900 34px Arial";
  g.textAlign = "left"; g.fillText("BOARDING PASS", 22, 46);
  g.fillStyle = "#fcaa00";
  g.textAlign = "right"; g.fillText("ES-777", 490, 46);
  g.fillStyle = "#1d2436";
  g.font = "900 48px Arial";
  g.textAlign = "left"; g.fillText("GATE B7", 24, 146);
  g.fillStyle = "#521179";
  g.font = "800 28px Arial";
  g.fillText("BRIAN  ➔  HAWAII", 24, 198);
  // Fake crisp barcode bars on right
  g.fillStyle = "#161820";
  for (let x = 358; x < 484; x += 9) g.fillRect(x, 102, (x % 18 === 0) ? 5 : 2, 122);
  return toTexture(canvas);
};

export function buildCartoonSkeleton(p: Record<string, any>): Vfx {
  const root = new THREE.Group();
  const basePos: [number, number, number] = p.pos ?? [1.5, 0, -3.1];
  root.position.set(...basePos);
  root.rotation.y = (p.yaw ?? 0) * d2r;

  const baseScale = p.scale ?? 1.0;

  // Dynamic bone material smoothly interpolates between glowing cyan-white X-ray (real=0) and solid Pixar ivory (real=1)
  const boneMat = phys({
    color: "#f4f2ea",
    emissive: "#58d4ff",
    emissiveIntensity: 0.45,
    roughness: 0.34,
    clearcoat: 0.32,
    clearcoatRoughness: 0.28,
  });
  const socketMat = new THREE.MeshStandardMaterial({ color: "#121620", roughness: 0.9 });
  const glintMat = new THREE.MeshBasicMaterial({ color: "#9ef6ff" });

  // Center pivot at y = 2.55 (allows clean 360-degree backflip rotation around body center!)
  const body = new THREE.Group();
  body.position.y = 2.55;
  root.add(body);

  // Inner rig offset by -2.55 so feet sit cleanly at y = 0 in body-unrotated space!
  const rig = new THREE.Group();
  rig.position.y = -2.55;
  body.add(rig);

  // ---- Pelvis & Spine ----
  const pelvis = new THREE.Mesh(new RoundedBoxGeometry(1.38, 0.52, 0.72, 3, 0.14), boneMat);
  pelvis.position.set(0, 2.28, 0); pelvis.castShadow = true; rig.add(pelvis);

  const upper = new THREE.Group();
  upper.position.set(0, 2.52, 0);
  rig.add(upper);

  // Spine vertebrae
  for (let i = 0; i < 5; i++) {
    const v = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.22, 0.24, 12), boneMat);
    v.position.set(0, 0.14 + i * 0.28, -0.04); v.castShadow = true; upper.add(v);
  }
  // Ribcage (sternum + 4 sculpted curved ribs on left & right)
  const sternum = new THREE.Mesh(new RoundedBoxGeometry(0.32, 1.02, 0.2, 3, 0.08), boneMat);
  sternum.position.set(0, 0.92, 0.34); sternum.castShadow = true; upper.add(sternum);
  for (let i = 0; i < 4; i++) {
    const ry = 0.54 + i * 0.26;
    const rx = 0.64 - Math.abs(i - 1.5) * 0.06;
    const rib = new THREE.Mesh(new THREE.TorusGeometry(rx, 0.085, 10, 24), boneMat);
    rib.rotation.x = Math.PI / 2;
    rib.scale.set(1.0, 0.64, 1.0);
    rib.position.set(0, ry, 0.04);
    rib.castShadow = true;
    upper.add(rib);
  }
  // Clavicle collarbones
  const clav = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.72, 10), boneMat);
  clav.rotation.z = Math.PI / 2; clav.position.set(0, 1.48, 0.08); clav.castShadow = true; upper.add(clav);

  // ---- Expressive Cartoon Skull (`headPivot`) ----
  const head = new THREE.Group();
  head.position.set(0, 1.66, 0);
  upper.add(head);

  const cranium = new THREE.Mesh(new RoundedBoxGeometry(1.24, 1.08, 1.16, 5, 0.36), boneMat);
  cranium.position.set(0, 0.68, 0.02); cranium.castShadow = true; head.add(cranium);
  // Contoured smiling jaw & teeth
  const jaw = new THREE.Mesh(new RoundedBoxGeometry(0.86, 0.38, 0.78, 4, 0.12), boneMat);
  jaw.position.set(0, 0.16, 0.14); jaw.castShadow = true; head.add(jaw);
  // Crisp dark eye sockets + expressive tiny glints + cheeky brow ridges!
  for (const sx of [-0.27, 0.27]) {
    const sock = new THREE.Mesh(new THREE.SphereGeometry(0.185, 16, 12), socketMat);
    sock.scale.set(1.0, 1.08, 0.55);
    sock.position.set(sx, 0.64, 0.55);
    head.add(sock);
    // Subtle cheek-y expressive pinpoint glint
    const glint = new THREE.Mesh(new THREE.SphereGeometry(0.048, 10, 8), glintMat);
    glint.position.set(sx + 0.03, 0.67, 0.65);
    head.add(glint);
    // Subtle raised/smug bone eyebrow ridge
    const brow = new THREE.Mesh(new RoundedBoxGeometry(0.32, 0.08, 0.14, 2, 0.03), boneMat);
    brow.position.set(sx, 0.88, 0.56);
    brow.rotation.z = sx < 0 ? 0.12 : -0.22; // playful asymmetrical smirk brow!
    head.add(brow);
  }
  // Tiny nose triangle
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.16, 3), socketMat);
  nose.position.set(0, 0.44, 0.61); nose.rotation.y = Math.PI; head.add(nose);
  // Smiling teeth lines
  for (const tx of [-0.24, -0.12, 0, 0.12, 0.24]) {
    const line = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.2, 0.06), socketMat);
    line.position.set(tx, 0.15, 0.53);
    head.add(line);
  }
  const smileBar = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.035, 0.06), socketMat);
  smileBar.position.set(0, 0.15, 0.53); head.add(smileBar);

  // ---- Arms (`L` = +X, `R` = -X) ----
  type LimbJoint = { sh: THREE.Group; el: THREE.Group; hand: THREE.Group };
  const makeArm = (sx: number): LimbJoint => {
    const sh = new THREE.Group();
    sh.position.set(sx * 0.96, 1.46, 0);
    sh.rotation.order = "ZXY";
    upper.add(sh);
    const shBall = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 10), boneMat);
    shBall.castShadow = true; sh.add(shBall);
    const hum = makeBone(0.84, 0.125, boneMat);
    hum.position.set(sx * 0.06, -0.46, 0); sh.add(hum);

    const el = new THREE.Group();
    el.position.set(sx * 0.06, -0.92, 0);
    sh.add(el);
    const rad = makeBone(0.82, 0.11, boneMat);
    rad.position.set(0, -0.44, 0); el.add(rad);

    const hand = new THREE.Group();
    hand.position.set(0, -0.92, 0);
    el.add(hand);
    const palm = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.28, 0.16, 2, 0.06), boneMat);
    palm.castShadow = true; hand.add(palm);
    for (const fx of [-0.09, 0, 0.09]) {
      const fing = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.026, 0.24, 6), boneMat);
      fing.position.set(fx, -0.22, 0); hand.add(fing);
    }
    return { sh, el, hand };
  };
  const armL = makeArm(1);
  const armR = makeArm(-1);

  // Optional Golden Boarding Pass held in Right hand (for S6 & S7 at Gate B7!)
  const passTex = makeBoardingPassTex();
  const boardingPass = new THREE.Mesh(
    new THREE.BoxGeometry(0.96, 0.48, 0.03),
    new THREE.MeshStandardMaterial({ map: passTex, roughness: 0.32 }),
  );
  boardingPass.position.set(0, -0.3, 0.2);
  boardingPass.rotation.set(0.18, 0.72, -0.1);
  boardingPass.visible = Boolean(p.hasPass);
  armR.hand.add(boardingPass);

  // ---- Legs (`L` = +X, `R` = -X) ----
  const makeLeg = (sx: number) => {
    const hip = new THREE.Group();
    hip.position.set(sx * 0.42, 2.08, 0);
    rig.add(hip);
    const fem = makeBone(0.92, 0.145, boneMat);
    fem.position.set(0, -0.5, 0); hip.add(fem);

    const knee = new THREE.Group();
    knee.position.set(0, -1.0, 0);
    hip.add(knee);
    const tib = makeBone(0.9, 0.125, boneMat);
    tib.position.set(0, -0.48, 0); knee.add(tib);
    const foot = new THREE.Mesh(new RoundedBoxGeometry(0.36, 0.18, 0.68, 3, 0.06), boneMat);
    foot.position.set(0, -0.98, 0.14); foot.castShadow = true; knee.add(foot);
    return { hip, knee };
  };
  const legL = makeLeg(1);
  const legR = makeLeg(-1);

  // Helper to set clean joint angles (degrees)
  const setPose = (o: {
    lShP?: number; lShR?: number; lEl?: number;
    rShP?: number; rShR?: number; rEl?: number;
    lHip?: number; lKnee?: number; rHip?: number; rKnee?: number;
    headY?: number; headP?: number; headR?: number;
    upperP?: number; upperY?: number; rootY?: number;
  }) => {
    armL.sh.rotation.set(-(o.lShP ?? 0) * d2r, 0, (o.lShR ?? 10) * d2r);
    armL.el.rotation.set(-(o.lEl ?? 12) * d2r, 0, 0);
    armR.sh.rotation.set(-(o.rShP ?? 0) * d2r, 0, -(o.rShR ?? 10) * d2r);
    armR.el.rotation.set(-(o.rEl ?? 12) * d2r, 0, 0);
    legL.hip.rotation.set(-(o.lHip ?? 0) * d2r, 0, 0);
    legL.knee.rotation.set((o.lKnee ?? 0) * d2r, 0, 0);
    legR.hip.rotation.set(-(o.rHip ?? 0) * d2r, 0, 0);
    legR.knee.rotation.set((o.rKnee ?? 0) * d2r, 0, 0);
    head.rotation.set((o.headP ?? 0) * d2r, (o.headY ?? 0) * d2r, (o.headR ?? 0) * d2r);
    upper.rotation.set((o.upperP ?? 0) * d2r, (o.upperY ?? 0) * d2r, 0);
    rig.position.y = -2.55 + (o.rootY ?? 0);
  };

  const mode = (p.mode as string) ?? "idle";
  const posKeys = p.posKeys as VecKey[] | undefined;
  const yawKeys = p.yawKeys as NumKey[] | undefined;
  const pitchKeys = p.pitchKeys as NumKey[] | undefined;
  const realKeys = p.realKeys as NumKey[] | undefined;
  const defaultReal = p.real ?? 1.0;

  const xrayCol = new THREE.Color("#e4fbff");
  const ivoryCol = new THREE.Color("#f5f2e8");
  const xrayEmissive = new THREE.Color("#4fd8ff");
  const realEmissive = new THREE.Color("#18202a");

  return {
    object: root,
    anchors: { handL: armL.hand, handR: armR.hand },
    update: (f) => {
      const [px, py, pz] = evalVec(posKeys, f, basePos);
      root.position.set(px, py, pz);
      root.rotation.y = evalNum(yawKeys, f, p.yaw ?? 0) * d2r;
      body.rotation.x = evalNum(pitchKeys, f, 0) * d2r;

      const real = Math.max(0, Math.min(1, evalNum(realKeys, f, defaultReal)));
      boneMat.color.lerpColors(xrayCol, ivoryCol, real);
      boneMat.emissive.lerpColors(xrayEmissive, realEmissive, real);
      boneMat.emissiveIntensity = 0.78 * (1 - real) + 0.04 * real;
      // Flatten slightly in Z while living inside the X-ray glass cavity, expand to full 3D ivory when stepping out!
      const zScale = 0.32 + 0.68 * real;
      root.scale.set(baseScale, baseScale, baseScale * zScale);

      if (mode === "mirrorTest") {
        // Mirrors Brian: f0..28 right leg lift & playful arm wave, f28..46 both arms wave high, f46..66 crouch for backflip!
        if (f < 28) {
          const w = Math.sin((f / 28) * Math.PI);
          const wave = Math.sin(f * 0.55) * 26;
          setPose({
            lHip: 44 * w, lKnee: 38 * w, // mirrored on screen!
            lShP: 118 * w, lShR: 35 + wave * 0.5, lEl: 34,
            rShP: 132 * w, rShR: 38 - wave * 0.6, rEl: 40,
            headR: Math.sin(f * 0.3) * 10,
          });
        } else if (f < 48) {
          const w = Math.sin(((f - 28) / 20) * Math.PI);
          setPose({
            lShP: 155 * w, lShR: 28 + Math.sin(f * 0.7) * 18, lEl: 26,
            rShP: 155 * w, rShR: 28 - Math.sin(f * 0.7) * 18, rEl: 26,
            headR: Math.sin(f * 0.45) * 12,
          });
        } else {
          const c = Math.min(1, (f - 48) / 14);
          setPose({
            lHip: 40 * c, lKnee: 64 * c, rHip: 40 * c, rKnee: 64 * c,
            lShP: -38 * c, rShP: -38 * c, lEl: 28 * c, rEl: 28 * c,
            upperP: 20 * c, rootY: -0.52 * c, headP: -10 * c,
          });
        }
      } else if (mode === "mirrorFlip") {
        // S2: launches into a tucked 360° backflip + cheeky mid-air star pose + superhero landing!
        if (f < 5) {
          const u = f / 5;
          setPose({
            lHip: 38 * (1 - u), lKnee: 60 * (1 - u), rHip: 38 * (1 - u), rKnee: 60 * (1 - u),
            lShP: -30 + 185 * u, rShP: -30 + 185 * u, lShR: 24 * u, rShR: 24 * u,
            rootY: -0.45 * (1 - u),
          });
        } else if (f < 26) {
          const t = (f - 5) / 21;
          const tuck = Math.sin(t * Math.PI);
          setPose({
            lHip: 78 * tuck, lKnee: 96 * tuck, rHip: 78 * tuck, rKnee: 96 * tuck,
            lShP: 145 - 65 * tuck, rShP: 145 - 65 * tuck, lShR: 48 * (1 - tuck * 0.5), rShR: 48 * (1 - tuck * 0.5),
            lEl: 75 * tuck, rEl: 75 * tuck, headR: 12 * tuck,
          });
        } else {
          const land = Math.max(0, 1 - (f - 26) / 11);
          // Cheeky confident arms-on-hips pose right after sticking the landing!
          setPose({
            lHip: 32 * land, lKnee: 52 * land, rHip: 32 * land, rKnee: 52 * land,
            lShP: -8, rShP: -8, lShR: 34, rShR: 34, lEl: 58, rEl: 58,
            rootY: -0.36 * land, headR: 8 * (1 - land),
          });
        }
      } else if (mode === "stepOut") {
        // S4 (84 frames):
        // f 0..14: smugly leans forward inside screen, palms pressing glass
        // f 14..38: steps OUT of screen onto carpet (walk cycle!)
        // f 38..48: reaches right hand down to grip Brian's suitcase handle
        // f 48..66: turns toward Brian & gives a cheeky high LEFT-hand wave ("Bye!") while right hand holds suitcase!
        // f 66..84: briskly struts off toward Gate B7 pulling suitcase!
        if (f < 14) {
          const u = f / 14;
          setPose({
            lShP: 82 * u, rShP: 82 * u, lEl: 22, rEl: 22, upperP: 10 * u, headR: 8 * u,
          });
        } else if (f < 38) {
          const w = Math.sin((f - 14) * 0.42);
          setPose({
            lHip: 36 * w, lKnee: Math.max(0, -32 * w),
            rHip: -36 * w, rKnee: Math.max(0, 32 * w),
            lShP: 32 - 28 * w, rShP: 32 + 28 * w, lEl: 28, rEl: 28,
            rootY: Math.abs(w) * 0.12, headR: 6 * w,
          });
        } else if (f < 48) {
          const u = (f - 38) / 10;
          setPose({
            rShP: 38 * u, rShR: 12, rEl: 20,
            lShP: 18, lShR: 16, lEl: 24,
            upperP: 10 * Math.sin(u * Math.PI), headY: 16 * u,
          });
        } else if (f < 66) {
          // Cheeky open high wave with LEFT hand ("Bye!") swinging outward away from skull while RIGHT hand grips suitcase!
          const wv = Math.sin((f - 48) * 0.95) * 18;
          setPose({
            lShP: 152, lShR: -38 + wv, lEl: 12,
            rShP: 34, rShR: 12, rEl: 16,
            headY: 22, headR: -8 + wv * 0.18, upperY: 10,
          });
        } else {
          // Brisk jaunty strut toward Gate B7 pulling suitcase behind with right arm!
          const w = Math.sin((f - 66) * 0.55);
          setPose({
            lHip: 42 * w, lKnee: Math.max(0, -34 * w),
            rHip: -42 * w, rKnee: Math.max(0, 34 * w),
            lShP: -24 * w, lShR: 16, lEl: 30,
            rShP: -32, rShR: 14, rEl: 12, // trailing arm pulling rolling suitcase!
            rootY: Math.abs(w) * 0.14, headR: 8 * w,
          });
        }
      } else if (mode === "gateCheckin") {
        // S6 (48 frames): hands golden boarding pass to Gate Agent (0..22), nods & waves cheeky goodbye while walking into jetbridge (22..48)!
        if (f < 22) {
          const u = Math.min(1, f / 8);
          setPose({
            rShP: 98 * u, rShR: 22, rEl: 14, // extending golden boarding pass clearly over counter!
            lShP: -8, lShR: 16, lEl: 16, // holding suitcase handle on left
            headP: Math.sin(f * 0.35) * 6,
          });
        } else {
          const w = Math.sin((f - 22) * 0.52);
          const wv = Math.sin((f - 22) * 0.9) * 20;
          setPose({
            lHip: 36 * w, lKnee: Math.max(0, -28 * w),
            rHip: -36 * w, rKnee: Math.max(0, 28 * w),
            rShP: 152, rShR: 52 + wv, rEl: 16, // cheerful open goodbye wave holding pass!
            lShP: -26, lShR: 14, lEl: 14, // pulling suitcase!
            headY: -22, headR: 8, rootY: Math.abs(w) * 0.12,
          });
        }
      } else if (mode === "bgWave") {
        // S7 background: waving goodbye merrily at Gate B7 doorway while Brian lies boneless in foreground!
        const wv = Math.sin(f * 0.65) * 22;
        const w = Math.sin(f * 0.32);
        setPose({
          rShP: 154, rShR: 52 + wv, rEl: 16,
          lShP: -18, lShR: 14, lEl: 16,
          lHip: 18 * w, rHip: -18 * w,
          headR: 8 * Math.sin(f * 0.35),
        });
      }
    },
  };
}

// =================================================================================================
// 3. EMPIRE PURPLE & GOLD ROLLING SUITCASE (`rollingSuitcase`)
// =================================================================================================

const makeEsTagTex = () => {
  const { canvas, ctx: g } = makeCanvas(256, 256);
  g.fillStyle = "#521179";
  g.beginPath(); g.arc(128, 128, 120, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "#fcaa00";
  g.lineWidth = 14;
  g.beginPath(); g.arc(128, 128, 112, 0, Math.PI * 2); g.stroke();
  g.fillStyle = "#fcaa00";
  g.font = "900 118px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("ES", 128, 136);
  return toTexture(canvas);
};

export function buildRollingSuitcase(p: Record<string, any>): Vfx {
  const root = new THREE.Group();
  const basePos: [number, number, number] = p.pos ?? [1.55, 0, 0.7];
  root.position.set(...basePos);
  root.rotation.y = (p.yaw ?? 0) * d2r;

  const tiltGroup = new THREE.Group();
  root.add(tiltGroup);

  const shellMat = phys({ color: "#581c85", roughness: 0.28, clearcoat: 0.48, clearcoatRoughness: 0.22 });
  const goldMat = phys({ color: "#fcaa00", metalness: 0.58, roughness: 0.3 });
  const chromeMat = phys({ color: "#d0d6df", metalness: 0.85, roughness: 0.2 });
  const darkRubber = phys({ color: "#1c1f26", roughness: 0.8 });

  // 4 swiveling spinner wheels at bottom (y = 0..0.24)
  for (const wx of [-0.46, 0.46]) {
    for (const wz of [-0.24, 0.24]) {
      const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.1, 14), darkRubber);
      wheel.rotation.z = Math.PI / 2;
      wheel.position.set(wx, 0.11, wz);
      wheel.castShadow = true;
      tiltGroup.add(wheel);
      const fork = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.14), darkRubber);
      fork.position.set(wx, 0.22, wz);
      tiltGroup.add(fork);
    }
  }

  // Main ribbed hardshell body (y = 0.26..2.18)
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.36, 1.92, 0.78, 4, 0.16), shellMat);
  body.position.set(0, 1.22, 0); body.castShadow = true; body.receiveShadow = true;
  tiltGroup.add(body);

  // Molded vertical hardshell ridges (front & back, offset cleanly beyond +/-0.39)
  for (const rx of [-0.42, -0.14, 0.14, 0.42]) {
    for (const sz of [-0.405, 0.405]) {
      const rib = new THREE.Mesh(new RoundedBoxGeometry(0.11, 1.48, 0.05, 2, 0.02), shellMat);
      rib.position.set(rx, 1.22, sz);
      tiltGroup.add(rib);
    }
  }
  // Gold center zipper band & corner guards
  const zip = new THREE.Mesh(new THREE.BoxGeometry(1.39, 1.94, 0.08), goldMat);
  zip.position.set(0, 1.22, 0); tiltGroup.add(zip);
  for (const cx of [-0.62, 0.62]) {
    for (const cy of [0.34, 2.1]) {
      const bump = new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.22, 0.84, 2, 0.06), goldMat);
      bump.position.set(cx, cy, 0); tiltGroup.add(bump);
    }
  }
  // Top carry handle
  const carry = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.055, 8, 16, Math.PI), darkRubber);
  carry.position.set(0, 2.18, 0.12); tiltGroup.add(carry);

  // Extended chrome telescopic handle (y = 2.18..3.38)
  for (const tx of [-0.28, 0.28]) {
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 1.22, 10), chromeMat);
    rod.position.set(tx, 2.78, -0.18); rod.castShadow = true; tiltGroup.add(rod);
  }
  const grip = new THREE.Mesh(new RoundedBoxGeometry(0.72, 0.14, 0.16, 3, 0.05), darkRubber);
  grip.position.set(0, 3.4, -0.18); grip.castShadow = true; tiltGroup.add(grip);

  // Cute circular "ES" Empire Studios luggage tag hanging on the front!
  const tagTex = makeEsTagTex();
  const tag = new THREE.Mesh(
    new THREE.CylinderGeometry(0.22, 0.22, 0.05, 20),
    [goldMat, new THREE.MeshStandardMaterial({ map: tagTex, roughness: 0.35 }), new THREE.MeshStandardMaterial({ map: tagTex, roughness: 0.35 })],
  );
  tag.rotation.x = Math.PI / 2;
  tag.position.set(0.36, 1.62, 0.46);
  tiltGroup.add(tag);

  const posKeys = p.posKeys as VecKey[] | undefined;
  const yawKeys = p.yawKeys as NumKey[] | undefined;
  const tiltKeys = p.tiltKeys as NumKey[] | undefined;

  return {
    object: root,
    update: (f) => {
      const [px, py, pz] = evalVec(posKeys, f, basePos);
      root.position.set(px, py, pz);
      root.rotation.y = evalNum(yawKeys, f, p.yaw ?? 0) * d2r;
      tiltGroup.rotation.x = evalNum(tiltKeys, f, p.tilt ?? 0) * d2r;
    },
  };
}
