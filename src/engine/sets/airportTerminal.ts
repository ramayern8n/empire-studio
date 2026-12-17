// Empire Cinema set: sunlit modern Airport Terminal (`airportTerminal`) for `funny-skeleton-backflip`.
// Follows Empire Cinema graphics standard: paired PBR geometric airport carpet (`makeAirportCarpetPbr`),
// vertical-ribbed plaster concourse walls, walnut & brushed-steel architectural details, panoramic sunlit runway
// windows with parked jetliner silhouette, glowing flight departure monolith, Gate B7 boarding counter + jetbridge
// portal, Cloud 9 Coffee storefront & Restrooms on the front concourse wall (so front/back/360 angles all have
// 3 depth layers), sculpted `addCinemaPottedPlant` palms, and ZERO coplanar Z-fighting everywhere.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeAirportCarpetPbr, makePlasterPbr, makeRibbedWallPbr, makeWoodPlankPbr } from "../tex/pbr";
import { addCinemaPottedPlant } from "./cinemaProps";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const mesh = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material | THREE.Material[],
  x = 0,
  y = 0,
  z = 0,
  cast = true,
) => {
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

/** Sunlit airport tarmac & parked airliner silhouette panorama outside the panoramic curtain wall. */
const makeRunwayPanoramaTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 512);
  const sky = g.createLinearGradient(0, 0, 0, 310);
  sky.addColorStop(0, "#5c9be0");
  sky.addColorStop(0.55, "#a7d3f5");
  sky.addColorStop(1, "#e6f2fa");
  g.fillStyle = sky;
  g.fillRect(0, 0, 1024, 310);

  // Soft sunlit cumulus clouds
  g.fillStyle = "rgba(255,255,255,0.72)";
  for (const [cx, cy, rx, ry] of [
    [180, 115, 95, 30], [240, 102, 70, 26], [560, 92, 120, 34], [640, 106, 85, 25], [880, 130, 100, 28],
  ]) {
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }

  // Distant terminal hangars & control tower on horizon
  g.fillStyle = "#8aa0b8";
  g.fillRect(0, 266, 1024, 48);
  g.fillStyle = "#70859e";
  g.fillRect(720, 178, 28, 120);
  g.fillRect(704, 152, 60, 28);
  g.fillStyle = "#b8d6ef";
  g.fillRect(710, 158, 48, 14);

  // Bright sun-baked concrete tarmac
  const tarmac = g.createLinearGradient(0, 310, 0, 512);
  tarmac.addColorStop(0, "#b8bcc2");
  tarmac.addColorStop(1, "#8d9299");
  g.fillStyle = tarmac;
  g.fillRect(0, 310, 1024, 202);
  // Taxiway yellow stripes
  g.strokeStyle = "#e0b842";
  g.lineWidth = 6;
  g.beginPath(); g.moveTo(0, 395); g.lineTo(1024, 395); g.stroke();

  // Parked stylized commercial jetliner (Empire Air purple-gold tail!)
  g.fillStyle = "#f2f5fa";
  g.beginPath();
  g.roundRect(140, 256, 320, 48, 24);
  g.fill();
  // Tail fin
  g.fillStyle = "#521179";
  g.beginPath();
  g.moveTo(160, 260); g.lineTo(118, 168); g.lineTo(170, 168); g.lineTo(222, 260); g.closePath();
  g.fill();
  g.fillStyle = "#fcaa00";
  g.fillRect(142, 212, 42, 10);
  // Cockpit & cabin windows
  g.fillStyle = "#2b4263";
  for (let x = 215; x <= 405; x += 16) g.fillRect(x, 270, 9, 11);
  g.fillRect(425, 268, 24, 14);
  // Jet wing & engine
  g.fillStyle = "#cfd6e0";
  g.beginPath(); g.moveTo(270, 294); g.lineTo(395, 324); g.lineTo(350, 328); g.lineTo(250, 300); g.closePath(); g.fill();
  g.fillStyle = "#7c8899";
  g.beginPath(); g.ellipse(322, 314, 22, 11, 0, 0, Math.PI * 2); g.fill();

  return toTexture(canvas);
};

/** High-resolution backlit airport flight departure board texture. */
const makeDepartureBoardTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 1024);
  g.fillStyle = "#0d1626";
  g.fillRect(0, 0, 512, 1024);
  // Top header bar
  g.fillStyle = "#172947";
  g.fillRect(0, 0, 512, 118);
  g.fillStyle = "#fcaa00";
  g.fillRect(0, 112, 512, 6);
  g.fillStyle = "#ffffff";
  g.font = "900 42px Arial";
  g.textAlign = "left";
  g.fillText("DEPARTURES", 28, 72);
  g.fillStyle = "#fcaa00";
  g.font = "800 34px Arial";
  g.textAlign = "right";
  g.fillText("10:42", 484, 72);

  // Column titles
  g.fillStyle = "#7da2cc";
  g.font = "700 22px Arial";
  g.textAlign = "left";
  g.fillText("FLIGHT", 24, 162);
  g.fillText("DESTINATION", 136, 162);
  g.fillText("GATE", 342, 162);
  g.fillText("STATUS", 418, 162);

  const rows: [string, string, string, string, string][] = [
    ["ES-777", "HAWAII", "B7", "BOARDING", "#52e58c"],
    ["ES-404", "TOKYO", "B4", "ON TIME", "#7fd4ff"],
    ["ES-219", "PARIS", "A2", "ON TIME", "#7fd4ff"],
    ["ES-882", "RIO", "C1", "BOARDING", "#52e58c"],
    ["ES-105", "MIAMI", "B9", "ON TIME", "#7fd4ff"],
    ["ES-330", "LONDON", "A6", "DELAYED", "#ffaa44"],
    ["ES-512", "SYDNEY", "C4", "ON TIME", "#7fd4ff"],
    ["ES-640", "NEW YORK", "B2", "BOARDING", "#52e58c"],
    ["ES-908", "DUBAI", "A8", "ON TIME", "#7fd4ff"],
    ["ES-771", "ROME", "C3", "ON TIME", "#7fd4ff"],
  ];
  rows.forEach(([fl, dest, gate, st, stCol], i) => {
    const y = 196 + i * 78;
    g.fillStyle = i === 0 ? "rgba(252,170,0,0.18)" : (i % 2 === 0 ? "rgba(255,255,255,0.04)" : "rgba(0,0,0,0.12)");
    g.fillRect(16, y - 34, 480, 62);
    g.font = "800 25px Arial";
    g.fillStyle = i === 0 ? "#ffd466" : "#dce8f8";
    g.fillText(fl, 24, y + 6);
    g.fillStyle = "#ffffff";
    g.fillText(dest, 136, y + 6);
    g.fillStyle = i === 0 ? "#ffd466" : "#a8c7e8";
    g.fillText(gate, 348, y + 6);
    g.fillStyle = stCol;
    g.font = "800 20px Arial";
    g.fillText(st, 404, y + 5);
  });
  return toTexture(canvas);
};

/** Crisp illuminated yellow-on-charcoal hanging airport sign ("GATE B7 ->"). */
const makeGateSignTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 256);
  g.fillStyle = "#161a22";
  g.fillRect(0, 0, 1024, 256);
  g.strokeStyle = "#f2be2c";
  g.lineWidth = 10;
  g.strokeRect(12, 12, 1000, 232);

  // Left yellow icon badge
  g.fillStyle = "#f2be2c";
  g.beginPath(); g.roundRect(44, 44, 168, 168, 22); g.fill();
  g.fillStyle = "#161a22";
  g.font = "900 96px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("B7", 128, 134);

  g.fillStyle = "#ffffff";
  g.font = "900 96px Arial";
  g.textAlign = "left";
  g.fillText("GATE B7", 252, 134);

  // Crisp right arrow
  g.fillStyle = "#f2be2c";
  g.beginPath();
  g.moveTo(815, 102); g.lineTo(895, 102); g.lineTo(895, 62);
  g.lineTo(975, 128); g.lineTo(895, 194); g.lineTo(895, 154);
  g.lineTo(815, 154); g.closePath(); g.fill();
  return toTexture(canvas);
};

/** Front-wall Coffee Shop & Restroom signage. */
const makeCoffeeSignTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 256);
  g.fillStyle = "#261b15";
  g.fillRect(0, 0, 1024, 256);
  g.strokeStyle = "#e4b25c";
  g.lineWidth = 8;
  g.strokeRect(14, 14, 996, 228);
  g.fillStyle = "#f8ecd8";
  g.font = "900 88px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("CLOUD 9 COFFEE", 512, 118);
  g.fillStyle = "#e4b25c";
  g.font = "700 32px Arial";
  g.fillText("ESPRESSO  •  PASTRIES  •  SNACKS", 512, 192);
  return toTexture(canvas);
};

const makeRestroomSignTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 160);
  g.fillStyle = "#181d26";
  g.fillRect(0, 0, 512, 160);
  g.strokeStyle = "#e6bc58";
  g.lineWidth = 6;
  g.strokeRect(8, 8, 496, 144);
  g.fillStyle = "#f5f7fa";
  g.font = "900 56px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("RESTROOMS", 256, 84);
  return toTexture(canvas);
};

const makeCounterEmblemTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  g.fillStyle = "#1a3c78";
  g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#fcaa00";
  g.fillRect(0, 0, 512, 18);
  g.fillStyle = "#ffffff";
  g.font = "900 72px Arial";
  g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("GATE B7", 256, 114);
  g.fillStyle = "#9ad0ff";
  g.font = "700 34px Arial";
  g.fillText("EMPIRE AIRLINES  •  ES-777", 256, 188);
  return toTexture(canvas);
};

export type AirportTerminalParams = {
  seed?: number;
};

export const AIRPORT_TERMINAL_DEFAULTS: AirportTerminalParams = { seed: 42 };

export function buildAirportTerminal(scene: THREE.Scene, _params: AirportTerminalParams = {}) {
  const root = new THREE.Group();
  scene.add(root);

  // ---- PBR Materials ----
  const carpetPbr = makeAirportCarpetPbr(971, 9, 8);
  const carpetMat = phys({
    map: carpetPbr.map,
    bumpMap: carpetPbr.bumpMap,
    bumpScale: 0.032,
    roughnessMap: carpetPbr.roughnessMap,
    roughness: 0.94,
    metalness: 0.0,
  });
  const wallPbr = makeRibbedWallPbr(408, 6, 2);
  const wallMat = phys({ map: wallPbr.map, bumpMap: wallPbr.bumpMap, bumpScale: 0.02, roughness: 0.85 });
  const plasterPbr = makePlasterPbr("#efe6d8", 512, 4, 2);
  const plasterMat = phys({ map: plasterPbr.map, bumpMap: plasterPbr.bumpMap, bumpScale: 0.015, roughness: 0.84 });
  const walnutPbr = makeWoodPlankPbr("#5a3b26", 611, 2, 1, 6);
  const walnutMat = phys({ map: walnutPbr.map, bumpMap: walnutPbr.bumpMap, bumpScale: 0.022, roughness: 0.56, clearcoat: 0.14 });
  const oakPbr = makeWoodPlankPbr("#9c7248", 622, 3, 1, 8);
  const oakMat = phys({ map: oakPbr.map, bumpMap: oakPbr.bumpMap, bumpScale: 0.02, roughness: 0.62 });
  const steelMat = phys({ color: "#b6bec8", metalness: 0.72, roughness: 0.28 });
  const darkMetal = phys({ color: "#232833", metalness: 0.55, roughness: 0.36 });
  const navyLacquer = phys({ color: "#1c3f7a", roughness: 0.32, clearcoat: 0.42, clearcoatRoughness: 0.22 });
  const goldAccent = phys({ color: "#e6b852", metalness: 0.68, roughness: 0.28 });
  const coveLight = new THREE.MeshStandardMaterial({ color: "#fff6e6", emissive: "#ffe9c6", emissiveIntensity: 0.62, roughness: 0.4 });
  const glassMat = phys({ color: "#d6ebff", transparent: true, opacity: 0.18, roughness: 0.08, clearcoat: 0.9, depthWrite: false });

  // ---- 1. Continuous PBR Airport Carpet Floor (single plane at y = 0 -> zero Z-fighting!) ----
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 42), carpetMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, 0);
  floor.receiveShadow = true;
  root.add(floor);

  // ---- 2. Rear Panoramic Sunlit Glass Curtain Wall (z = -12.6) + Outdoor Tarmac Panorama (z = -15.4) ----
  const runwayTex = makeRunwayPanoramaTex();
  const panorama = new THREE.Mesh(
    new THREE.PlaneGeometry(54, 17),
    new THREE.MeshStandardMaterial({ map: runwayTex, emissiveMap: runwayTex, emissive: "#ffffff", emissiveIntensity: 0.44, roughness: 0.9 }),
  );
  panorama.position.set(0, 8.2, -15.4);
  root.add(panorama);

  // Low granite window sill wall (y = 0..1.1)
  box(root, darkMetal, 56, 1.1, 0.75, 0, 0.55, -12.6, false);
  box(root, steelMat, 56, 0.14, 0.88, 0, 1.15, -12.6, false);
  // Glazing sheet
  const glazing = new THREE.Mesh(new THREE.PlaneGeometry(54, 13.0), glassMat);
  glazing.position.set(0, 7.6, -12.6);
  root.add(glazing);
  // Deep architectural mullions every 5.6 studs
  for (let x = -22.4; x <= 22.4; x += 5.6) {
    box(root, darkMetal, 0.42, 14.2, 0.68, x, 7.1, -12.6, true);
    box(root, steelMat, 0.14, 14.2, 0.74, x, 7.1, -12.6, false);
  }
  for (const ty of [6.4, 11.4, 13.9]) {
    box(root, darkMetal, 56, 0.34, 0.62, 0, ty, -12.6, false);
  }

  // ---- 3. Vaulted Ribbed Airport Ceiling (y = 14.2) & Architectural Support Columns ----
  box(root, plasterMat, 58, 0.6, 32, 0, 14.7, 0, false);
  for (let z = -11.0; z <= 13.0; z += 5.8) {
    // Stepped warm cedar acoustic beam + recessed soft LED cove
    soft(root, oakMat, 54, 0.68, 0.95, 0, 14.05, z, 0.08);
    box(root, coveLight, 48, 0.12, 0.24, 0, 13.66, z, false);
  }
  // Structural terminal columns along left & right edges (x = +-12.6)
  for (const sx of [-12.6, 12.6]) {
    for (const cz of [-8.8, 1.8, 10.6]) {
      mesh(root, new THREE.CylinderGeometry(0.68, 0.72, 14.2, 20), plasterMat, sx, 7.1, cz, true);
      mesh(root, new THREE.CylinderGeometry(0.82, 0.84, 1.1, 20), darkMetal, sx, 0.55, cz, true);
      mesh(root, new THREE.CylinderGeometry(0.75, 0.75, 0.22, 20), steelMat, sx, 1.16, cz, false);
      mesh(root, new THREE.CylinderGeometry(0.76, 0.76, 0.24, 20), steelMat, sx, 13.5, cz, false);
    }
  }

  // ---- 4. Flight Departure Board Monolith (x = -4.7, z = -5.6, angled slightly toward Brian/camera) ----
  const depGroup = new THREE.Group();
  depGroup.position.set(-4.7, 0, -5.6);
  depGroup.rotation.y = THREE.MathUtils.degToRad(14);
  root.add(depGroup);
  soft(depGroup, darkMetal, 3.25, 7.6, 0.62, 0, 3.8, 0, 0.12);
  soft(depGroup, steelMat, 3.42, 0.34, 0.82, 0, 0.17, 0, 0.06);
  const depTex = makeDepartureBoardTex();
  const depScreen = new THREE.Mesh(
    new THREE.PlaneGeometry(2.86, 6.72),
    new THREE.MeshStandardMaterial({ map: depTex, emissiveMap: depTex, emissive: "#ffffff", emissiveIntensity: 0.42, roughness: 0.22 }),
  );
  depScreen.position.set(0, 3.95, 0.35); // +0.04 clear of cabinet front (0.31) -> zero Z-fighting!
  depGroup.add(depScreen);

  // ---- 5. GATE B7 Boarding Counter, Overhead Sign, Stanchions & Jetbridge Doorway ----
  const gateG = new THREE.Group();
  gateG.position.set(6.2, 0, -8.4);
  root.add(gateG);
  // Main navy counter body & walnut top
  soft(gateG, navyLacquer, 4.8, 3.05, 1.55, 0, 1.525, 0, 0.14);
  soft(gateG, walnutMat, 5.1, 0.24, 1.85, 0, 3.12, 0, 0.06);
  box(gateG, darkMetal, 4.7, 0.28, 1.48, 0, 0.14, 0, false);
  // Front Gate B7 emblem plaque (z = +0.82, 0.045 studs ahead of counter front 0.775)
  const emblemTex = makeCounterEmblemTex();
  const emblem = new THREE.Mesh(
    new THREE.PlaneGeometry(3.5, 1.75),
    new THREE.MeshStandardMaterial({ map: emblemTex, emissiveMap: emblemTex, emissive: "#ffffff", emissiveIntensity: 0.22, roughness: 0.35 }),
  );
  emblem.position.set(0, 1.65, 0.82);
  gateG.add(emblem);
  // Dual check-in monitors + boarding pass scanner on counter
  for (const mx of [-1.1, 1.1]) {
    box(gateG, darkMetal, 0.16, 0.52, 0.16, mx, 3.48, -0.15, true);
    const mon = soft(gateG, darkMetal, 1.08, 0.72, 0.1, mx, 3.84, -0.12, 0.03);
    mon.rotation.y = mx < 0 ? 0.18 : -0.18;
  }
  // Glowing green boarding-pass scanner pad
  soft(gateG, darkMetal, 0.62, 0.14, 0.72, -0.1, 3.3, 0.42, 0.04);
  box(gateG, new THREE.MeshStandardMaterial({ color: "#44f29a", emissive: "#28d678", emissiveIntensity: 0.55 }), 0.38, 0.04, 0.46, -0.1, 3.39, 0.42, false);

  // Overhead hanging illuminated "GATE B7 ->" sign (x = 6.2, y = 8.9, z = -7.6)
  const signG = new THREE.Group();
  signG.position.set(6.2, 8.9, -7.6);
  root.add(signG);
  for (const rx of [-2.1, 2.1]) {
    mesh(signG, new THREE.CylinderGeometry(0.06, 0.06, 5.2, 10), steelMat, rx, 3.1, 0, false);
  }
  soft(signG, darkMetal, 5.6, 1.45, 0.32, 0, 0, 0, 0.08);
  const gateSignTex = makeGateSignTex();
  const signMat = new THREE.MeshStandardMaterial({ map: gateSignTex, emissiveMap: gateSignTex, emissive: "#ffffff", emissiveIntensity: 0.45, roughness: 0.25 });
  const signFront = new THREE.Mesh(new THREE.PlaneGeometry(5.32, 1.24), signMat);
  signFront.position.z = 0.20;
  signG.add(signFront);
  const signBack = new THREE.Mesh(new THREE.PlaneGeometry(5.32, 1.24), signMat);
  signBack.position.z = -0.20;
  signBack.rotation.y = Math.PI;
  signG.add(signBack);

  // Chrome stanchions & navy belt leading toward the jetbridge doorway on the right (x = 9.2..11.0)
  const beltMat = phys({ color: "#1c3668", roughness: 0.72 });
  const postCoords: [number, number][] = [[3.3, -7.2], [3.3, -5.2], [9.1, -7.2], [9.1, -5.2]];
  for (const [px, pz] of postCoords) {
    mesh(root, new THREE.CylinderGeometry(0.28, 0.32, 0.08, 16), steelMat, px, 0.04, pz, true);
    mesh(root, new THREE.CylinderGeometry(0.06, 0.06, 2.3, 12), steelMat, px, 1.19, pz, true);
    mesh(root, new THREE.SphereGeometry(0.09, 12, 10), goldAccent, px, 2.38, pz, false);
  }
  box(root, beltMat, 0.04, 0.14, 1.95, 3.3, 2.1, -6.2, false);
  box(root, beltMat, 0.04, 0.14, 1.95, 9.1, 2.1, -6.2, false);

  // Jetbridge boarding archway portal behind right of Gate B7 (x = 10.6, z = -11.6)
  const jb = new THREE.Group();
  jb.position.set(10.6, 0, -11.6);
  root.add(jb);
  box(jb, darkMetal, 4.6, 8.2, 0.9, 0, 4.1, 0, true);
  box(jb, new THREE.MeshStandardMaterial({ color: "#2d3748", emissive: "#ffe4b8", emissiveIntensity: 0.18, roughness: 0.7 }), 3.4, 7.2, 0.4, 0, 3.6, 0.15, false);
  box(jb, goldAccent, 4.2, 0.24, 1.0, 0, 7.6, 0.05, false);

  // Lush sculpted tropical potted palms flanking Gate B7 & Departure board!
  addCinemaPottedPlant(root, 3.0, 0, -9.2, 1.45, 701);
  addCinemaPottedPlant(root, 9.2, 0, -9.2, 1.45, 702);
  addCinemaPottedPlant(root, -7.6, 0, -8.8, 1.6, 703);

  // ---- 6. Front Concourse Wall (z = +16.4) — generous clearance behind all rear cameras, visible in front shots (S3 & S5)! ----
  box(root, wallMat, 56, 14.4, 0.8, 0, 7.2, 16.8, false);
  box(root, walnutMat, 56, 0.55, 0.18, 0, 0.275, 16.32, false);

  // Cloud 9 Coffee Shop storefront (x = -4.2, z = 16.2, facing -Z toward terminal)
  const cafe = new THREE.Group();
  cafe.position.set(-4.2, 0, 16.2);
  cafe.rotation.y = Math.PI;
  root.add(cafe);
  box(cafe, oakMat, 9.6, 9.2, 0.55, 0, 4.6, 0, true);
  // Recessed dark interior coffee counter niche
  box(cafe, new THREE.MeshStandardMaterial({ color: "#2c2019", roughness: 0.85 }), 8.2, 6.2, 0.2, 0, 3.1, 0.24, false);
  soft(cafe, walnutMat, 7.8, 2.6, 1.4, 0, 1.3, 0.85, 0.08);
  // Warm pendant globes under coffee awning
  for (const gx of [-2.4, 0, 2.4]) {
    mesh(cafe, new THREE.CylinderGeometry(0.03, 0.03, 1.6, 8), darkMetal, gx, 5.4, 0.85, false);
    mesh(cafe, new THREE.SphereGeometry(0.28, 16, 14), coveLight, gx, 4.5, 0.85, false);
  }
  const coffeeTex = makeCoffeeSignTex();
  const coffeeSign = new THREE.Mesh(
    new THREE.PlaneGeometry(7.6, 1.85),
    new THREE.MeshStandardMaterial({ map: coffeeTex, emissiveMap: coffeeTex, emissive: "#ffffff", emissiveIntensity: 0.35, roughness: 0.3 }),
  );
  coffeeSign.position.set(0, 7.6, 0.34);
  cafe.add(coffeeSign);

  // Restrooms entrance (x = +4.6, z = 16.2, facing -Z)
  const rest = new THREE.Group();
  rest.position.set(4.6, 0, 16.2);
  rest.rotation.y = Math.PI;
  root.add(rest);
  box(rest, walnutMat, 4.2, 6.9, 0.35, 0, 3.45, 0.14, true);
  box(rest, darkMetal, 3.4, 6.4, 0.25, 0, 3.2, 0.24, false);
  box(rest, steelMat, 0.14, 1.3, 0.12, 1.2, 3.1, 0.42, false);
  const restTex = makeRestroomSignTex();
  const restSign = new THREE.Mesh(
    new THREE.PlaneGeometry(3.8, 1.18),
    new THREE.MeshStandardMaterial({ map: restTex, emissiveMap: restTex, emissive: "#ffffff", emissiveIntensity: 0.38, roughness: 0.3 }),
  );
  restSign.position.set(0, 7.9, 0.24);
  rest.add(restSign);

  // Potted tropical plants along the front concourse wall (cleanly framing S3 & S5 with zero camera clipping!)
  addCinemaPottedPlant(root, 1.5, 0, 14.8, 1.4, 704);
  addCinemaPottedPlant(root, 8.2, 0, 14.8, 1.45, 705);
  addCinemaPottedPlant(root, -9.8, 0, 14.6, 1.5, 706);

  // ---- 7. Side Walls & Airport Lounge Seating ----
  for (const sx of [-18.5, 18.5]) {
    box(root, plasterMat, 0.8, 14.4, 30, sx, 7.2, 0, false);
  }
  // Linked chrome & navy airport waiting chairs on far left (x = -10.0) & far right (x = +11.6)
  const addBench = (bx: number, bz: number, yawDeg: number) => {
    const bg = new THREE.Group();
    bg.position.set(bx, 0, bz);
    bg.rotation.y = THREE.MathUtils.degToRad(yawDeg);
    root.add(bg);
    box(bg, steelMat, 6.2, 0.18, 0.28, 0, 1.05, 0, true);
    for (const lx of [-2.4, 2.4]) {
      box(bg, darkMetal, 0.18, 1.05, 1.4, lx, 0.525, 0, true);
    }
    for (const sx of [-2.0, 0, 2.0]) {
      soft(bg, navyLacquer, 1.65, 0.22, 1.45, sx, 1.24, 0.08, 0.06);
      const back = soft(bg, navyLacquer, 1.65, 1.55, 0.2, sx, 2.1, -0.58, 0.06);
      back.rotation.x = -0.14;
    }
  };
  addBench(-10.2, -3.5, 90);
  addBench(12.2, 1.5, -90);
}
