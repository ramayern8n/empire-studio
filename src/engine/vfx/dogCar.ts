// Hero vehicles & props for dog-overtook-car (Empire Cinema standard):
// 1. `empireSuv`: Glossy pearl-white boxy luxury G-Wagon SUV with subtle purple ES pinstripe & grille emblem,
//    `EMPIRE 01` rear plate, open driver window (unobstructed view of Brian!), dark leather interior + steering wheel,
//    glowing LED headlights/taillights, spinning multi-spoke alloy wheels, rear spare-tire mount hub, and `driver` anchor.
// 2. `tireDogCage`: Spinning chunky knobby spare tire with chrome rim, gyro-stabilized emerald-teal interior kennel,
//    cozy plush dog bed, crisp stainless vertical cage bars, and upright `cage` anchor for `pupDog` (husky).
// 3. `roadDust`: Billowing tire-smoke / asphalt dust & optional golden turbo sparks following a keyframed path.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease, evalTrack } from "../core/ease";
import { hash01 } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type TransformKey = { f: number; pos: P3; rot?: P3; ease?: string };

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addMesh = (
  parent: THREE.Object3D,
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
  parent.add(m);
  return m;
};

const evalPosRot = (keys: TransformKey[], f: number): { pos: P3; rot: P3 } => {
  if (!keys?.length) return { pos: [0, 0, 0], rot: [0, 0, 0] };
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)];
  const b = keys[Math.min(i, keys.length - 1)];
  const u = a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  const r0 = a.rot ?? [0, 0, 0];
  const r1 = b.rot ?? r0;
  return {
    pos: [a.pos[0] + (b.pos[0] - a.pos[0]) * u, a.pos[1] + (b.pos[1] - a.pos[1]) * u, a.pos[2] + (b.pos[2] - a.pos[2]) * u],
    rot: [r0[0] + (r1[0] - r0[0]) * u, r0[1] + (r1[1] - r0[1]) * u, r0[2] + (r1[2] - r0[2]) * u],
  };
};

const makePlateTex = (text = "EMPIRE 01") => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  g.fillStyle = "#f7f6f0";
  g.fillRect(0, 0, 512, 256);
  g.strokeStyle = "#5c2d91";
  g.lineWidth = 18;
  g.strokeRect(14, 14, 484, 228);
  g.fillStyle = "#5c2d91";
  g.fillRect(22, 22, 468, 52);
  g.fillStyle = "#ffffff";
  g.font = "bold 28px Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("EMPIRE STUDIOS", 256, 48);
  g.fillStyle = "#191c26";
  g.font = "900 84px Arial, sans-serif";
  g.fillText(text, 256, 158);
  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

const makeEsBadgeTex = () => {
  const { canvas, ctx: g } = makeCanvas(256, 256);
  g.clearRect(0, 0, 256, 256);
  g.fillStyle = "#5c2d91";
  g.beginPath();
  g.arc(128, 128, 114, 0, Math.PI * 2);
  g.fill();
  g.strokeStyle = "#e6eaf2";
  g.lineWidth = 14;
  g.stroke();
  g.fillStyle = "#ffffff";
  g.font = "900 108px Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("ES", 128, 134);
  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

// ============================================================================
// 1. EMPIRE G-WAGON SUV (`empireSuv`)
// Faces -Z (forward), wheels rest cleanly on y = 0.
// Anchors: `driver` (Brian's seat, facing -Z), `rearMount` (back tailgate hub), `suvRig` (whole SUV)
// ============================================================================
export const buildEmpireSuv = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  root.rotation.order = "YXZ";
  const body = new THREE.Group(); // suspends/bounces independently of wheels!
  root.add(body);

  // Materials — pearl-white clearcoat automotive lacquer + Empire purple trim + dark chrome
  const paint = phys({ color: (p.color as string) ?? "#f4f5f8", roughness: 0.22, metalness: 0.08, clearcoat: 0.88, clearcoatRoughness: 0.1 });
  const trimBlack = phys({ color: "#1c1f26", roughness: 0.56, metalness: 0.15 });
  const rubber = phys({ color: "#17191e", roughness: 0.86 });
  const chrome = phys({ color: "#dce2ec", roughness: 0.16, metalness: 0.92, clearcoat: 0.4 });
  const alloy = phys({ color: "#c9d0dc", roughness: 0.24, metalness: 0.84 });
  const purpleAccent = phys({ color: (p.accentColor as string) ?? "#6d34b8", roughness: 0.28, metalness: 0.22, clearcoat: 0.72 });
  const leather = phys({ color: "#26232a", roughness: 0.72 });
  const darkCabin = phys({ color: "#15161c", roughness: 0.9 });
  const tintedGlass = phys({
    color: "#223446",
    roughness: 0.08,
    metalness: 0.22,
    clearcoat: 0.95,
    transparent: true,
    opacity: 0.52,
    depthWrite: false,
  });
  const windshieldGlass = phys({
    color: "#3b566e",
    roughness: 0.08,
    metalness: 0.18,
    clearcoat: 0.92,
    transparent: true,
    opacity: 0.26,
    depthWrite: false,
  });
  const headLed = phys({ color: "#fffbf0", emissive: "#fff4d8", emissiveIntensity: 0.65, roughness: 0.12, clearcoat: 0.9 });
  const tailLed = phys({ color: "#d62424", emissive: "#b81818", emissiveIntensity: 0.45, roughness: 0.18, clearcoat: 0.9 });
  const amberLed = phys({ color: "#f59e1d", emissive: "#d97a08", emissiveIntensity: 0.4, roughness: 0.2, clearcoat: 0.8 });

  // --- Chassis floor & lower tub (y = 1.48 .. 4.22) ---
  addMesh(body, new RoundedBoxGeometry(5.9, 0.48, 12.6, 3, 0.1), trimBlack, 0, 1.56, 0);
  // Front hood & engine bay (z = -6.5 .. -2.35, y = 1.72 .. 4.32)
  addMesh(body, new RoundedBoxGeometry(6.15, 2.52, 4.35, 4, 0.18), paint, 0, 3.04, -4.42);
  // Side lower door panels (left x = -2.92, right x = +2.92 -> hollow cabin inside so Brian sits cleanly inside!)
  for (const s of [-1, 1]) {
    addMesh(body, new RoundedBoxGeometry(0.42, 2.52, 8.75, 4, 0.12), paint, s * 2.86, 3.04, 2.02);
    // Iconic G-Wagon matte black protective rub strip along the door flank (cleanly proud by 0.06 studs!)
    addMesh(body, new RoundedBoxGeometry(0.14, 0.26, 12.65, 2, 0.04), trimBlack, s * 3.12, 3.42, 0.02);
    // Signature Empire subtle purple accent pinstripe just beneath the black strip!
    addMesh(body, new THREE.BoxGeometry(0.08, 0.1, 12.4), purpleAccent, s * 3.11, 3.16, 0.02, false, false);
    // Chrome side running boards (steps)
    addMesh(body, new RoundedBoxGeometry(0.65, 0.18, 5.9, 3, 0.05), chrome, s * 3.12, 1.42, -0.1);
    // Door handles (front & rear doors)
    for (const dz of [0.85, 4.15]) {
      addMesh(body, new RoundedBoxGeometry(0.16, 0.18, 0.62, 2, 0.04), trimBlack, s * 3.14, 3.82, dz);
    }
    // Chunky matte-black boxy wheel-arch fender flares (front z = -4.25, rear z = +3.95)
    for (const wz of [-4.25, 3.95]) {
      addMesh(body, new RoundedBoxGeometry(0.55, 0.28, 3.25, 3, 0.08), trimBlack, s * 3.16, 3.18, wz);
      addMesh(body, new RoundedBoxGeometry(0.55, 1.55, 0.34, 3, 0.08), trimBlack, s * 3.16, 2.48, wz - 1.52);
      addMesh(body, new RoundedBoxGeometry(0.55, 1.55, 0.34, 3, 0.08), trimBlack, s * 3.16, 2.48, wz + 1.52);
    }
  }
  // Rear tailgate lower half (z = +6.35)
  addMesh(body, new RoundedBoxGeometry(6.1, 2.52, 0.45, 4, 0.14), paint, 0, 3.04, 6.26);

  // --- Greenhouse pillars & roof (y = 4.25 .. 7.12) ---
  // Roof slab with subtle raised roof rack rails!
  addMesh(body, new RoundedBoxGeometry(5.96, 0.38, 8.95, 4, 0.14), paint, 0, 6.96, 2.02);
  for (const s of [-1, 1]) {
    addMesh(body, new RoundedBoxGeometry(0.16, 0.18, 8.1, 2, 0.05), trimBlack, s * 2.55, 7.26, 2.08);
  }
  // Pillars: A-pillars (z = -2.52), B-pillars (z = +1.52), C-pillars (z = +4.38), D-pillars (z = +6.24)
  // Wide open driver window (z = -2.32 .. +1.34, y = 4.28 .. 6.80) -> HUGE, CLEAN, UNOBSTRUCTED VIEW OF BRIAN!
  for (const s of [-1, 1]) {
    // A-pillar (slightly forward & tilted back for generous driver window opening)
    const ap = addMesh(body, new RoundedBoxGeometry(0.32, 2.74, 0.34, 3, 0.06), paint, s * 2.82, 5.56, -2.52);
    ap.rotation.x = 0.09;
    // B-pillar
    addMesh(body, new RoundedBoxGeometry(0.32, 2.66, 0.38, 3, 0.06), paint, s * 2.82, 5.58, 1.52);
    // C-pillar
    addMesh(body, new RoundedBoxGeometry(0.32, 2.66, 0.42, 3, 0.06), paint, s * 2.82, 5.58, 4.38);
    // D-pillar (rear corner)
    addMesh(body, new RoundedBoxGeometry(0.38, 2.68, 0.48, 3, 0.08), paint, s * 2.82, 5.58, 6.24);
    // Upper door sill frame
    addMesh(body, new THREE.BoxGeometry(0.24, 0.18, 8.7), trimBlack, s * 2.82, 6.76, 1.92);
    // Side wing mirrors (tucked forward & low at y = 4.24, z = -2.56 so they frame S10 cleanly without ever hiding Brian!)
    addMesh(body, new RoundedBoxGeometry(0.42, 0.14, 0.18, 2, 0.04), trimBlack, s * 3.14, 4.18, -2.54);
    addMesh(body, new RoundedBoxGeometry(0.62, 0.62, 0.4, 3, 0.1), paint, s * 3.48, 4.34, -2.52);
    addMesh(body, new THREE.BoxGeometry(0.5, 0.48, 0.06), chrome, s * 3.48, 4.34, -2.3, false, false);
  }
  // Rear upper tailgate header + glass
  addMesh(body, new RoundedBoxGeometry(5.85, 0.45, 0.35, 3, 0.08), paint, 0, 6.66, 6.26);
  addMesh(body, new THREE.BoxGeometry(5.2, 2.2, 0.08), tintedGlass, 0, 5.42, 6.26, false, false);
  // Front windshield (subtle transparent glass so Brian stays sharp from front-3/4 shots!)
  const ws = addMesh(body, new THREE.BoxGeometry(5.32, 2.48, 0.08), windshieldGlass, 0, 5.56, -2.54, false, false);
  ws.rotation.x = 0.09;
  // Side windows: DRIVER WINDOW (x = -2.82, z = -2.32..+1.34) IS OPEN (NO GLASS)! Passenger & rear windows have sleek tinted glass
  addMesh(body, new THREE.BoxGeometry(0.08, 2.34, 3.68), tintedGlass, 2.82, 5.54, -0.48, false, false); // front passenger
  for (const s of [-1, 1]) {
    addMesh(body, new THREE.BoxGeometry(0.08, 2.34, 2.5), tintedGlass, s * 2.82, 5.54, 2.94, false, false); // rear passenger
    addMesh(body, new THREE.BoxGeometry(0.08, 2.34, 1.5), tintedGlass, s * 2.82, 5.54, 5.32, false, false); // cargo quarter
  }

  // --- Interior cabin (dashboard, steering wheel, leather seats) ---
  addMesh(body, new THREE.BoxGeometry(5.4, 0.14, 8.3), darkCabin, 0, 1.84, 2.0, false, true);
  addMesh(body, new RoundedBoxGeometry(5.35, 1.15, 1.45, 3, 0.12), leather, 0, 3.72, -1.95);
  // Steering column & steering wheel centered in front of Brian (x = -1.24, y = 4.18, z = -1.25)
  const col = addMesh(body, new THREE.CylinderGeometry(0.12, 0.14, 0.9, 10), trimBlack, -1.24, 4.0, -1.58);
  col.rotation.x = 1.15;
  const wheel = new THREE.Group();
  wheel.position.set(-1.24, 4.18, -1.22);
  wheel.rotation.x = -0.38;
  body.add(wheel);
  addMesh(wheel, new THREE.TorusGeometry(0.56, 0.082, 10, 24), leather, 0, 0, 0);
  addMesh(wheel, new THREE.CylinderGeometry(0.18, 0.18, 0.14, 14), trimBlack, 0, 0, 0).rotation.x = Math.PI / 2;
  addMesh(wheel, new THREE.BoxGeometry(1.02, 0.11, 0.09), chrome, 0, 0, 0);
  addMesh(wheel, new THREE.BoxGeometry(0.11, 0.54, 0.09), chrome, 0, -0.25, 0);
  // Driver & passenger seats
  for (const sx of [-1.24, 1.24]) {
    addMesh(body, new RoundedBoxGeometry(1.8, 0.42, 1.75, 3, 0.12), leather, sx, 2.52, -0.15);
    addMesh(body, new RoundedBoxGeometry(1.75, 2.25, 0.42, 3, 0.12), leather, sx, 3.72, 0.62);
    addMesh(body, new RoundedBoxGeometry(1.02, 0.72, 0.34, 3, 0.1), leather, sx, 5.18, 0.66);
  }

  // --- Front fascia (grille, circular G-Wagon headlights, ES badge, hood blinkers, bumper) ---
  addMesh(body, new RoundedBoxGeometry(3.4, 1.38, 0.24, 3, 0.06), trimBlack, 0, 3.22, -6.58);
  for (let i = -2; i <= 2; i++) {
    addMesh(body, new THREE.BoxGeometry(3.2, 0.09, 0.12), chrome, 0, 3.22 + i * 0.24, -6.7, false, false);
  }
  // Purple ES grille emblem (cleanly forward at z = -6.8)
  const badgeMat = phys({ map: makeEsBadgeTex(), roughness: 0.25, clearcoat: 0.8 });
  const badge = addMesh(body, new THREE.CylinderGeometry(0.46, 0.46, 0.12, 24), badgeMat, 0, 3.22, -6.78, false, false);
  badge.rotation.x = Math.PI / 2;
  // Circular headlights
  for (const s of [-1, 1]) {
    const hlRing = addMesh(body, new THREE.TorusGeometry(0.56, 0.09, 10, 24), chrome, s * 2.28, 3.22, -6.62, false, false);
    void hlRing;
    const hlLens = addMesh(body, new THREE.CylinderGeometry(0.5, 0.5, 0.12, 20), headLed, s * 2.28, 3.22, -6.64, false, false);
    hlLens.rotation.x = Math.PI / 2;
    // Iconic top-of-fender G-Wagon amber turn signal pods!
    addMesh(body, new RoundedBoxGeometry(0.36, 0.26, 0.66, 2, 0.06), trimBlack, s * 2.55, 4.44, -5.68);
    addMesh(body, new RoundedBoxGeometry(0.3, 0.16, 0.22, 2, 0.04), amberLed, s * 2.55, 4.46, -5.96, false, false);
  }
  // Front & rear rugged bumpers + skid plate + dual exhausts
  addMesh(body, new RoundedBoxGeometry(6.55, 0.72, 0.78, 3, 0.12), trimBlack, 0, 1.88, -6.68);
  addMesh(body, new RoundedBoxGeometry(3.4, 0.38, 0.26, 2, 0.06), chrome, 0, 1.62, -7.02);
  addMesh(body, new RoundedBoxGeometry(6.55, 0.72, 0.72, 3, 0.12), trimBlack, 0, 1.88, 6.56);
  for (const s of [-1, 1]) {
    // Taillights (sleek horizontal G-Wagon LED clusters!)
    addMesh(body, new RoundedBoxGeometry(1.15, 0.48, 0.2, 2, 0.06), tailLed, s * 2.26, 2.74, 6.52, false, false);
    addMesh(body, new RoundedBoxGeometry(0.45, 0.22, 0.14, 2, 0.04), amberLed, s * 2.55, 2.38, 6.54, false, false);
    // Exhaust pipe tips
    const exh = addMesh(body, new THREE.CylinderGeometry(0.16, 0.16, 0.42, 12), chrome, s * 1.95, 1.38, 6.72, false, false);
    exh.rotation.x = Math.PI / 2;
  }
  // Rear vanity plate "EMPIRE 01" (offset cleanly at z = +6.54 — zero Z-fighting!)
  const plateMat = phys({ map: makePlateTex("EMPIRE 01"), roughness: 0.35, clearcoat: 0.4 });
  addMesh(body, new THREE.BoxGeometry(1.85, 0.88, 0.08), plateMat, -1.68, 2.15, 6.56, false, false);

  // Rear spare-tire mounting hub on tailgate (visible once the tire-cage pops off in S2 & S9!)
  const hub = addMesh(body, new THREE.CylinderGeometry(0.68, 0.78, 0.38, 20), trimBlack, 0, 4.18, 6.62);
  hub.rotation.x = Math.PI / 2;
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const lug = addMesh(body, new THREE.CylinderGeometry(0.07, 0.07, 0.24, 8), chrome, Math.cos(a) * 0.42, 4.18 + Math.sin(a) * 0.42, 6.82, false, false);
    lug.rotation.x = Math.PI / 2;
  }

  // --- 4 Detailed Deep-Dish 5-Spoke Alloy Wheels (spin smoothly with forward travel!) ---
  const wheelR = 1.32;
  const wheelGroups: THREE.Group[] = [];
  const brakeMat = phys({ color: "#22262e", roughness: 0.65, metalness: 0.55 });
  const wheelPos: [number, number][] = [
    [-2.96, -4.25],
    [2.96, -4.25],
    [-2.96, 3.95],
    [2.96, 3.95],
  ];
  for (const [wx, wz] of wheelPos) {
    const wg = new THREE.Group();
    wg.position.set(wx, wheelR, wz);
    root.add(wg);
    const outSign = Math.sign(wx);
    // Chunky rubber tire
    const tire = addMesh(wg, new THREE.CylinderGeometry(wheelR, wheelR, 0.96, 28), rubber, 0, 0, 0);
    tire.rotation.z = Math.PI / 2;
    // Recessed dark brake drum inside the rim -> creates deep 3D shadow contrast behind spokes!
    const drum = addMesh(wg, new THREE.CylinderGeometry(0.84, 0.84, 0.72, 24), brakeMat, 0, 0, 0);
    drum.rotation.z = Math.PI / 2;
    // Outer gleaming chrome rim lip ring
    const lip = addMesh(wg, new THREE.TorusGeometry(0.84, 0.095, 10, 28), chrome, outSign * 0.44, 0, 0, false, false);
    lip.rotation.y = Math.PI / 2;
    // Center Empire purple hub cap + chrome ring
    const cap = addMesh(wg, new THREE.CylinderGeometry(0.28, 0.28, 0.16, 16), purpleAccent, outSign * 0.45, 0, 0, false, false);
    cap.rotation.z = Math.PI / 2;
    // 5 bold sculpted silver alloy spokes proud of the dark drum so spin reads unmistakably!
    for (let k = 0; k < 5; k++) {
      const a = (k / 5) * Math.PI * 2;
      const sp = addMesh(wg, new RoundedBoxGeometry(0.14, 0.2, 0.64, 2, 0.03), alloy, outSign * 0.43, Math.sin(a) * 0.5, Math.cos(a) * 0.5, false, false);
      sp.rotation.x = -a;
    }
    wheelGroups.push(wg);
  }

  // --- Anchors ---
  // Driver anchor: Brian sits at (-1.24, 1.38, -0.35) facing -Z -> neatly inside cabin, dead-center in open driver window!
  const driver = new THREE.Group();
  driver.position.set(-1.24, 1.38, -0.35);
  driver.rotation.y = Math.PI;
  body.add(driver);

  const rearMount = new THREE.Group();
  rearMount.position.set(0, 4.18, 7.62);
  body.add(rearMount);

  // Roof rack anchor (top of roof rails, centered over cabin) for cargo / keychain rack!
  const roofRack = new THREE.Group();
  roofRack.position.set(0, 7.36, 1.95);
  body.add(roofRack);

  // Belly-down rider anchor on top of the horizontal roof keychain rack (head toward -Z front, face looking forward/down!)
  const roofBrian = new THREE.Group();
  roofBrian.rotation.order = "YXZ";
  roofBrian.position.set(0, 9.16, 3.92);
  roofBrian.rotation.set(THREE.MathUtils.degToRad(82), Math.PI, 0);
  body.add(roofBrian);

  // Driver-side wing mirror dangle anchor (for hanging callbacks like the rejected pumpkin keychain!)
  const mirrorL = new THREE.Group();
  mirrorL.position.set(-3.48, 3.96, -2.52);
  body.add(mirrorL);

  const keys: TransformKey[] = p.keys ?? [{ f: 0, pos: p.pos ?? [5.2, 0, 0], rot: p.rot ?? [0, 0, 0] }];
  const bounceKeys = p.bounce as { f: number; v: number; ease?: string }[] | undefined;
  const pitchKeys = p.pitch as { f: number; v: number; ease?: string }[] | undefined;
  const wheelSpinRate = (p.wheelSpin as number) ?? 1.0;

  const update = (f: number) => {
    const { pos, rot } = evalPosRot(keys, f);
    root.position.set(pos[0], pos[1], pos[2]);
    root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));

    // Subtle road engine hum + explicit speed-bump suspension bounce
    const bVal = bounceKeys ? evalTrack(bounceKeys, f) : 0;
    const pVal = pitchKeys ? evalTrack(pitchKeys, f) : 0;
    body.position.y = bVal + Math.sin(f * 0.85) * 0.025;
    body.rotation.x = THREE.MathUtils.degToRad(pVal);

    // Spin wheels cleanly according to Z travel (distance / wheelR)
    const dist = -(pos[2] - keys[0].pos[2]);
    const spin = -(dist / wheelR) * wheelSpinRate;
    for (const wg of wheelGroups) wg.rotation.x = spin;
  };
  update(0);

  return { object: root, anchors: { driver, rearMount, roofRack, roofBrian, mirrorL, suvRig: root }, update };
};

// ============================================================================
// 2. SPARE-TIRE DOG CAGE (`tireDogCage`)
// Outer tire radius = 2.35 studs (rests cleanly on y = 0 when center y = 2.35!).
// Local +Z = open barred front face (faces rear camera when rotY = 0 on tailgate; faces -X side camera when rotY = -90!).
// Anchor `cage`: stays UPRIGHT inside the spinning tire so `pupDog` can gallop cleanly inside!
// ============================================================================
export const buildTireDogCage = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  root.rotation.order = "YXZ";
  const R = (p.radius as number) ?? 2.35;
  const W = (p.width as number) ?? 2.02;

  const rubber = phys({ color: "#191c22", roughness: 0.84 });
  const treadMat = phys({ color: "#12141a", roughness: 0.9 });
  const chrome = phys({ color: "#e4e9f2", roughness: 0.14, metalness: 0.92, clearcoat: 0.45 });
  const tealCage = phys({ color: "#1d7a64", roughness: 0.42, metalness: 0.08, clearcoat: 0.28, side: THREE.DoubleSide });
  const tealBack = phys({ color: "#145949", roughness: 0.55 });
  const purplePin = phys({ color: "#763cc4", roughness: 0.28, metalness: 0.25, clearcoat: 0.6 });
  const bedMat = phys({ color: "#f0e5d0", roughness: 0.92 });
  const bedTrim = phys({ color: "#6d34b8", roughness: 0.72 });

  // --- OUTER SPINNING TIRE GROUP (rotates around local Z axle as the tire rolls!) ---
  const tireSpin = new THREE.Group();
  root.add(tireSpin);

  // Main chunky outer rubber barrel (open-ended cylinder so interior stays hollow!)
  const outerBarrel = addMesh(tireSpin, new THREE.CylinderGeometry(R, R, W, 36, 1, true), rubber, 0, 0, 0);
  outerBarrel.rotation.x = Math.PI / 2;

  // Rounded tire sidewalls (front & back toruses seamlessly capping the tire profile)
  for (const s of [-1, 1]) {
    addMesh(tireSpin, new THREE.TorusGeometry(R - 0.28, 0.34, 14, 36), rubber, 0, 0, s * (W / 2 - 0.24));
    // Polished chrome outer rim ring!
    addMesh(tireSpin, new THREE.TorusGeometry(R - 0.54, 0.11, 12, 36), chrome, 0, 0, s * (W / 2 - 0.04));
    // Subtle Empire purple accent ring inside the chrome rim
    addMesh(tireSpin, new THREE.TorusGeometry(R - 0.68, 0.045, 8, 36), purplePin, 0, 0, s * (W / 2 - 0.01), false, false);
  }

  // 24 Sculpted knobby rubber tread blocks around the circumference (makes spin unmistakably vivid!)
  const lugGeo = new RoundedBoxGeometry(0.32, 0.18, W * 0.88, 2, 0.04);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    const lug = addMesh(tireSpin, lugGeo, treadMat, Math.cos(a) * (R + 0.04), Math.sin(a) * (R + 0.04), 0, true, false);
    lug.rotation.z = a + Math.PI / 2;
  }

  // --- INNER GYRO-STABILIZED KENNEL GROUP (stays upright while outer tire spins!) ---
  const inner = new THREE.Group();
  root.add(inner);

  const innerR = R - 0.62; // ~1.73 studs clear inner radius -> super spacious for our Husky!
  // Smooth emerald-teal inner drum lining (open-ended cylinder)
  const drum = addMesh(inner, new THREE.CylinderGeometry(innerR, innerR, W - 0.2, 32, 1, true), tealCage, 0, 0, 0, false, true);
  drum.rotation.x = Math.PI / 2;
  // Solid back wall at z = -(W/2 - 0.16) so kennel has rich emerald depth behind our Husky!
  const backDisc = addMesh(inner, new THREE.CylinderGeometry(innerR, innerR, 0.12, 32), tealBack, 0, 0, -(W / 2 - 0.16), false, true);
  backDisc.rotation.x = Math.PI / 2;

  // Cozy curved plush dog cushion at the bottom of the cage (cleanly inset!)
  addMesh(inner, new RoundedBoxGeometry(1.95, 0.26, W - 0.52, 3, 0.1), bedMat, 0, -innerR + 0.24, -0.06, false, true);
  addMesh(inner, new RoundedBoxGeometry(2.02, 0.12, W - 0.46, 2, 0.05), bedTrim, 0, -innerR + 0.12, -0.06, false, true);

  // Front stainless steel vertical cage bars at z = +(W/2 - 0.08) — thin enough (r = 0.036) that Husky reads 100% clearly!
  const barZ = W / 2 - 0.08;
  // Circular outer bar frame
  addMesh(inner, new THREE.TorusGeometry(innerR - 0.03, 0.052, 10, 36), chrome, 0, 0, barZ, false, false);
  // 9 crisp vertical steel bars (zero Z-fighting: each cleanly cut to chord length of circle!)
  for (let i = -4; i <= 4; i++) {
    const bx = i * 0.36;
    const maxSq = (innerR - 0.06) ** 2 - bx * bx;
    if (maxSq <= 0.08) continue;
    const h = Math.sqrt(maxSq) * 2;
    addMesh(inner, new THREE.CylinderGeometry(0.032, 0.032, h, 8), chrome, bx, 0, barZ, false, false);
  }
  // One sleek horizontal cross-brace near bottom/top so it reads unmistakably as a real pet-carrier gate
  for (const by of [-0.95, 0.95]) {
    const maxSq = (innerR - 0.06) ** 2 - by * by;
    if (maxSq > 0.1) {
      const len = Math.sqrt(maxSq) * 2;
      const hb = addMesh(inner, new THREE.CylinderGeometry(0.028, 0.028, len, 8), chrome, 0, by, barZ + 0.038, false, false);
      hb.rotation.z = Math.PI / 2;
    }
  }

  // `cage` anchor: bottom floor center of the kennel, upright!
  const cage = new THREE.Group();
  cage.position.set(0, -innerR + 0.34, -0.08);
  inner.add(cage);

  const keys: TransformKey[] = p.keys ?? [{ f: 0, pos: p.pos ?? [0, R, 0], rot: p.rot ?? [0, 0, 0] }];
  const spinKeys = p.spin as { f: number; v: number; ease?: string }[] | undefined;
  const autoSpin = (p.autoSpin as number) ?? 0; // degrees per frame (negative = forward roll when rotY = -90!)
  const wobbleAmp = (p.wobble as number) ?? 0;

  const update = (f: number) => {
    const { pos, rot } = evalPosRot(keys, f);
    root.position.set(pos[0], pos[1], pos[2]);
    const wob = wobbleAmp > 0 ? Math.sin(f * 0.7) * wobbleAmp : 0;
    root.rotation.set(
      THREE.MathUtils.degToRad(rot[0]),
      THREE.MathUtils.degToRad(rot[1]),
      THREE.MathUtils.degToRad(rot[2] + wob),
    );
    const spinDeg = spinKeys ? evalTrack(spinKeys, f) : f * autoSpin;
    tireSpin.rotation.z = THREE.MathUtils.degToRad(spinDeg);
  };
  update(0);

  return { object: root, anchors: { cage, tireRig: root }, update };
};

// ============================================================================
// 3. ROAD DUST & TURBO SPARKS (`roadDust`)
// Soft billowing tire smoke/road dust puffs + optional golden speed sparks trailing a keyframed path!
// ============================================================================
let DUST_TEX: THREE.Texture | null = null;

export const buildRoadDust = (p: Record<string, any>, seed: number): Vfx => {
  const keys: { f: number; pos: P3 }[] = p.keys ?? [{ f: 0, pos: [0, 0.3, 0] }];
  const f0 = (p.f0 as number) ?? 0;
  const f1 = (p.f1 as number) ?? 60;
  const count = (p.count as number) ?? 48;
  const life = (p.life as number) ?? 20;
  const size = (p.size as number) ?? 2.2;
  const opacity = (p.opacity as number) ?? 0.58;
  const color = (p.color as string) ?? "#ebe8e0";
  const spread = (p.spread as number) ?? 1.1;
  const rise = (p.rise as number) ?? 1.6;
  const driftZ = (p.driftZ as number) ?? 2.2; // puffs lag behind moving tire (+Z)
  const sparks = Boolean(p.sparks);

  const g = new THREE.Group();
  const tex = (DUST_TEX ??= softDiscTexture(128, 0.08));
  const puffs = Array.from({ length: count }, () => {
    const s = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: tex, color, transparent: true, depthWrite: false, opacity: 0 }),
    );
    g.add(s);
    return s;
  });

  const sparkSprites = sparks
    ? Array.from({ length: 24 }, () => {
        const s = new THREE.Sprite(
          new THREE.SpriteMaterial({
            map: tex,
            color: new THREE.Color("#ffd45a").multiplyScalar(1.4),
            blending: THREE.AdditiveBlending,
            transparent: true,
            depthWrite: false,
            opacity: 0,
          }),
        );
        g.add(s);
        return s;
      })
    : [];

  const samplePath = (frame: number): P3 => {
    let i = 1;
    while (i < keys.length - 1 && frame > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    const u = a === b || b.f === a.f ? 0 : Math.min(1, Math.max(0, (frame - a.f) / (b.f - a.f)));
    return [a.pos[0] + (b.pos[0] - a.pos[0]) * u, a.pos[1] + (b.pos[1] - a.pos[1]) * u, a.pos[2] + (b.pos[2] - a.pos[2]) * u];
  };

  const update = (f: number) => {
    for (let i = 0; i < count; i++) {
      const born = f0 + (i / Math.max(1, count - 1)) * (f1 - f0);
      const u = (f - born) / life;
      const s = puffs[i];
      if (u < 0 || u > 1) {
        s.visible = false;
        continue;
      }
      const [bx, by, bz] = samplePath(born);
      const rx = (hash01(seed + i, 1) - 0.5) * 2 * spread;
      const ry = hash01(seed + i, 2) * rise;
      const rz = hash01(seed + i, 3) * driftZ;
      s.visible = true;
      s.position.set(bx + rx * (0.35 + u), Math.max(0.2, by + u * ry), bz + rz * u);
      s.scale.setScalar(size * (0.45 + u * 1.15));
      s.material.opacity = opacity * (1 - u) * Math.min(1, u * 5);
    }
    if (sparks) {
      for (let i = 0; i < sparkSprites.length; i++) {
        const born = f0 + (i / Math.max(1, sparkSprites.length - 1)) * (f1 - f0);
        const u = (f - born) / 10;
        const s = sparkSprites[i];
        if (u < 0 || u > 1) {
          s.visible = false;
          continue;
        }
        const [bx, by, bz] = samplePath(born);
        s.visible = true;
        s.position.set(
          bx + (hash01(seed + 500 + i, 1) - 0.5) * 1.4,
          Math.max(0.15, by + u * (1.2 + hash01(seed + 500 + i, 2) * 1.5)),
          bz + u * (3.5 + hash01(seed + 500 + i, 3) * 3.0),
        );
        s.scale.set(0.35, 0.25, 0.35);
        s.material.opacity = (1 - u) * 0.9;
      }
    }
  };
  update(0);
  return { object: g, update };
};
