// Hero 3D props & VFX for funny-my-precious (Empire Cinema standard):
// 1. `pumpkinKeychain`: Detailed glossy 3D orange Jack-o'-Lantern Halloween keychain on a red "SPOOKY" lanyard strap
//    with silver keyring & chain, smooth pendulum swing physics, and optional hand/mirror attachment!
// 2. `keychainRack`: Tall 4-tier gleaming chrome rotating retail keychain display rack packed with 64 colorful glossy
//    keychains & varied 3D mini charms (zero purple!), top "KEYCHAINS $1.99" red/white header sign, optional bright
//    cargo straps for SUV roof transport, and `brianRoof` anchor so Brian hugs the horizontal rack cleanly!
// 3. `angelicRays`: Warm golden heavenly light rays & sparkling star motes for the choir reveal (depthWrite: false).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease, evalTrack } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type TransformKey = { f: number; pos: P3; rot?: P3; ease?: string };

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addMesh = (
  parent: THREE.Object3D,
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

const makeSpookyStrapTex = () => {
  const { canvas, ctx: g } = makeCanvas(160, 512);
  g.fillStyle = "#d92228";
  g.fillRect(0, 0, 160, 512);
  g.strokeStyle = "#9e1418";
  g.lineWidth = 10;
  g.strokeRect(5, 5, 150, 502);

  // Cute white ghost icon near top
  g.fillStyle = "#ffffff";
  g.beginPath();
  g.arc(80, 74, 24, Math.PI, 0);
  g.lineTo(104, 108);
  g.lineTo(56, 108);
  g.closePath();
  g.fill();
  g.fillStyle = "#181418";
  g.beginPath();
  g.arc(71, 74, 4.5, 0, Math.PI * 2);
  g.arc(89, 74, 4.5, 0, Math.PI * 2);
  g.fill();

  // Vertical crisp "SPOOKY" lettering
  g.save();
  g.translate(80, 295);
  g.rotate(-Math.PI / 2);
  g.fillStyle = "#ffffff";
  g.font = "900 66px Arial Black, Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("SPOOKY", 0, 0);
  g.restore();

  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

const makePumpkinFaceTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 256);
  // Warm pumpkin orange with subtle vertical rib shading
  g.fillStyle = "#f27816";
  g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 12; i++) {
    const x = (i / 12) * 512;
    const grd = g.createLinearGradient(x, 0, x + 42, 0);
    grd.addColorStop(0, "rgba(150,48,6,0.32)");
    grd.addColorStop(0.5, "rgba(255,188,80,0.22)");
    grd.addColorStop(1, "rgba(150,48,6,0.32)");
    g.fillStyle = grd;
    g.fillRect(x, 0, 44, 256);
  }
  // Carved Jack-o'-Lantern face centered at u = 0.5 (x = 256)
  g.fillStyle = "#1b0d06";
  // Triangle eyes
  for (const sx of [-1, 1]) {
    const ex = 256 + sx * 36;
    g.beginPath();
    g.moveTo(ex, 94);
    g.lineTo(ex - 18, 128);
    g.lineTo(ex + 18, 128);
    g.closePath();
    g.fill();
  }
  // Little triangle nose
  g.beginPath();
  g.moveTo(256, 134);
  g.lineTo(246, 150);
  g.lineTo(266, 150);
  g.closePath();
  g.fill();
  // Cheeky toothy grin
  g.beginPath();
  g.moveTo(212, 162);
  g.quadraticCurveTo(256, 206, 300, 162);
  g.lineTo(286, 168);
  g.lineTo(274, 158);
  g.lineTo(256, 174);
  g.lineTo(238, 158);
  g.lineTo(226, 168);
  g.closePath();
  g.fill();

  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

const makeRackSignTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 340);
  g.fillStyle = "#ffffff";
  g.fillRect(0, 0, 512, 340);
  g.fillStyle = "#d92228";
  g.fillRect(16, 16, 480, 140);
  g.strokeStyle = "#d92228";
  g.lineWidth = 18;
  g.strokeRect(16, 16, 480, 308);

  g.fillStyle = "#ffffff";
  g.font = "900 66px Arial Black, Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("KEYCHAINS", 256, 88);

  g.fillStyle = "#1b1f2a";
  g.font = "900 102px Arial Black, Arial, sans-serif";
  g.fillText("$1.99", 256, 240);

  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

// ============================================================================
// 1. HERO PUMPKIN KEYCHAIN (`pumpkinKeychain`)
// Origin [0,0,0] is at the top silver split keyring so pendulum swing pivots naturally!
// Hangs straight down along -Y (total length ~1.45 studs at scale 1).
// ============================================================================
export const buildPumpkinKeychain = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  root.rotation.order = "YXZ";
  const pend = new THREE.Group();
  root.add(pend);

  const chrome = phys({ color: "#dfe5ef", roughness: 0.16, metalness: 0.94, clearcoat: 0.5 });
  const redRubber = phys({ color: "#d62228", roughness: 0.42, clearcoat: 0.35 });
  const strapMat = phys({ map: makeSpookyStrapTex(), roughness: 0.48 });
  const pumpMat = phys({ map: makePumpkinFaceTex(), roughness: 0.26, clearcoat: 0.65, clearcoatRoughness: 0.18 });
  const stemMat = phys({ color: "#348a28", roughness: 0.48 });
  const capeMat = phys({ color: "#c91f24", roughness: 0.4, clearcoat: 0.25 });

  // Silver keyring at pivot (y = 0)
  addMesh(pend, new THREE.TorusGeometry(0.14, 0.025, 10, 22), chrome, 0, -0.06, 0);
  // Metal clasp clip
  addMesh(pend, new THREE.CylinderGeometry(0.045, 0.055, 0.16, 10), chrome, 0, -0.22, 0);

  // Red "SPOOKY" vertical lanyard strap (y = -0.28 .. -0.92)
  addMesh(pend, new RoundedBoxGeometry(0.22, 0.68, 0.05, 2, 0.015), redRubber, 0, -0.6, 0);
  // Crisp front & back printed strap faces (cleanly proud by +0.03 -> ZERO Z-fighting)
  addMesh(pend, new THREE.PlaneGeometry(0.2, 0.64), strapMat, 0, -0.6, 0.032, false, false);
  const backFace = addMesh(pend, new THREE.PlaneGeometry(0.2, 0.64), strapMat, 0, -0.6, -0.032, false, false);
  backFace.rotation.y = Math.PI;

  // Connecting ring + sculpted glossy 3D Halloween pumpkin character charm (y = -1.18)
  addMesh(pend, new THREE.TorusGeometry(0.06, 0.016, 8, 16), chrome, 0, -0.96, 0);
  const head = addMesh(pend, new THREE.SphereGeometry(0.24, 22, 16), pumpMat, 0, -1.18, 0);
  head.scale.set(1.12, 0.92, 1.04);
  head.rotation.y = -Math.PI / 2; // align carved Jack-o'-Lantern face straight forward (+Z)!
  // Curly green stem on top of pumpkin
  const stem = addMesh(pend, new THREE.CylinderGeometry(0.032, 0.05, 0.14, 8), stemMat, 0, -0.95, 0);
  stem.rotation.z = 0.2;
  // Little cute red cloak body + dangling mini boots below pumpkin head
  addMesh(pend, new THREE.ConeGeometry(0.19, 0.34, 14), capeMat, 0, -1.52, 0);
  for (const sx of [-0.075, 0.075]) {
    addMesh(pend, new THREE.CapsuleGeometry(0.04, 0.08, 4, 8), phys({ color: "#1d1c22", roughness: 0.6 }), sx, -1.72, 0);
  }

  const keys: TransformKey[] = p.keys ?? [{ f: 0, pos: p.pos ?? [0, 4.5, 0], rot: p.rot ?? [0, 0, 0] }];
  const handOffset: P3 = p.handOffset ?? [0, -0.12, 0];
  const scale = (p.scale as number) ?? 1.0;
  const swingAmp = (p.swingAmp as number) ?? 8; // degrees
  const swingFreq = (p.swingFreq as number) ?? 0.22;
  const windPitch = (p.windPitch as number) ?? 0; // tilt backward in wind when hanging on moving SUV mirror!

  const update = (f: number) => {
    const hands = root.userData.hands as THREE.Vector3[] | undefined;
    if (hands && hands.length > 0) {
      root.position.set(hands[0].x + handOffset[0], hands[0].y + handOffset[1], hands[0].z + handOffset[2]);
      const r0 = keys[0]?.rot ?? [0, 0, 0];
      root.rotation.set(THREE.MathUtils.degToRad(r0[0]), THREE.MathUtils.degToRad(r0[1]), THREE.MathUtils.degToRad(r0[2]));
    } else {
      const { pos, rot } = evalPosRot(keys, f);
      root.position.set(pos[0], pos[1], pos[2]);
      root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
    }
    root.scale.setScalar(scale);
    pend.rotation.z = THREE.MathUtils.degToRad(Math.sin(f * swingFreq) * swingAmp);
    pend.rotation.x = THREE.MathUtils.degToRad(windPitch + Math.cos(f * swingFreq * 1.35) * swingAmp * 0.45);
  };
  update(0);
  return { object: root, update };
};

// ============================================================================
// 2. HERO 4-TIER ROTATING KEYCHAIN DISPLAY RACK (`keychainRack`)
// Base sits cleanly at y = 0, top header sign reaches y = 8.4.
// Anchor `brianRoof`: positioned cleanly on top of the rack when horizontal on SUV roof!
// ============================================================================
export const buildKeychainRack = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  root.rotation.order = "YXZ";
  const rack = new THREE.Group(); // tilts/lifts as a whole unit
  root.add(rack);

  const chrome = phys({ color: "#e0e6f0", roughness: 0.14, metalness: 0.94, clearcoat: 0.5 });
  const darkBase = phys({ color: "#1e222a", roughness: 0.58, metalness: 0.25 });
  const redFrame = phys({ color: "#d62228", roughness: 0.34, clearcoat: 0.45 });
  const strapOrange = phys({ color: "#f59e18", roughness: 0.65 });
  const buckleMetal = phys({ color: "#c8d0dc", roughness: 0.24, metalness: 0.88 });

  // Weighted 5-leg spider stand + center pole (y = 0 .. 7.3)
  addMesh(rack, new THREE.CylinderGeometry(0.24, 0.34, 0.32, 18), darkBase, 0, 0.16, 0);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const leg = addMesh(rack, new RoundedBoxGeometry(0.18, 0.14, 1.48, 2, 0.04), darkBase, Math.sin(a) * 0.72, 0.1, Math.cos(a) * 0.72);
    leg.rotation.y = a;
    addMesh(rack, new THREE.CylinderGeometry(0.11, 0.12, 0.08, 10), darkBase, Math.sin(a) * 1.38, 0.04, Math.cos(a) * 1.38);
  }
  // Vertical gleaming chrome center pole
  addMesh(rack, new THREE.CylinderGeometry(0.11, 0.12, 7.1, 16), chrome, 0, 3.65, 0);

  // Rotating 4-tier carousel group (holds 32 chrome hook spokes & 64 colorful hanging keychains!)
  const carousel = new THREE.Group();
  rack.add(carousel);

  // Vibrant keychain colors (strictly ZERO purple so Brian's signature ES jacket stays unique!)
  const kcColors = [
    "#e62b2b", "#ff961c", "#ffd626", "#2eb85c",
    "#18b0c8", "#2b7ae8", "#ff528e", "#ff6b35",
    "#7ad12a", "#f5f4ee", "#e8385a", "#20c49a",
  ];
  const strapMats = kcColors.map((c) => phys({ color: c, roughness: 0.44, clearcoat: 0.25 }));
  const charmMats = kcColors.map((c) => phys({ color: c, roughness: 0.24, clearcoat: 0.72, clearcoatRoughness: 0.16 }));

  const charmGeos = [
    new THREE.SphereGeometry(0.17, 12, 10),
    new THREE.OctahedronGeometry(0.19, 0),
    new THREE.TorusGeometry(0.13, 0.055, 8, 14),
    new THREE.ConeGeometry(0.16, 0.28, 10),
    new RoundedBoxGeometry(0.24, 0.24, 0.16, 2, 0.05),
  ];
  const strapGeo = new RoundedBoxGeometry(0.12, 0.56, 0.036, 2, 0.012);
  const ringGeo = new THREE.TorusGeometry(0.075, 0.016, 6, 12);

  const danglingItems: { g: THREE.Group; phase: number; amp: number }[] = [];
  const r = rng(4242);
  const tierYs = [1.85, 3.25, 4.65, 6.05];

  for (let t = 0; t < tierYs.length; t++) {
    const ty = tierYs[t];
    // Chrome hub collar & outer stabilizer ring
    addMesh(carousel, new THREE.CylinderGeometry(0.22, 0.22, 0.24, 16), chrome, 0, ty, 0);
    const outerRing = addMesh(carousel, new THREE.TorusGeometry(1.02, 0.035, 8, 28), chrome, 0, ty, 0);
    outerRing.rotation.x = Math.PI / 2;

    const spokes = 8;
    for (let s = 0; s < spokes; s++) {
      const a = (s / spokes) * Math.PI * 2 + t * 0.39;
      const dx = Math.sin(a);
      const dz = Math.cos(a);
      // Radial chrome spoke bar + upturned tip hook
      const spoke = addMesh(carousel, new THREE.CylinderGeometry(0.028, 0.028, 1.32, 8), chrome, dx * 0.72, ty, dz * 0.72);
      spoke.rotation.z = Math.PI / 2;
      spoke.rotation.y = Math.PI / 2 - a;
      addMesh(carousel, new THREE.SphereGeometry(0.045, 8, 6), chrome, dx * 1.38, ty + 0.04, dz * 1.38, false, false);

      // 2 dense colorful keychains per spoke (inner & outer) -> 64 total vibrant keychains!
      for (const rad of [0.76, 1.18]) {
        const kg = new THREE.Group();
        kg.position.set(dx * rad, ty - 0.03, dz * rad);
        kg.rotation.y = a + (r() - 0.5) * 0.4;
        carousel.add(kg);

        const cIdx1 = Math.floor(r() * strapMats.length);
        const cIdx2 = (cIdx1 + 3 + Math.floor(r() * 5)) % charmMats.length;
        const gIdx = Math.floor(r() * charmGeos.length);

        addMesh(kg, ringGeo, chrome, 0, -0.06, 0, false, false);
        addMesh(kg, strapGeo, strapMats[cIdx1], 0, -0.38, 0, false, true);
        addMesh(kg, charmGeos[gIdx], charmMats[cIdx2], 0, -0.78, 0, true, true);

        danglingItems.push({ g: kg, phase: r() * Math.PI * 2, amp: 0.7 + r() * 0.6 });
      }
    }
  }

  // Top "KEYCHAINS $1.99" red-framed header sign (pivots slightly when wobbling!)
  const signPivot = new THREE.Group();
  signPivot.position.set(0, 7.15, 0);
  rack.add(signPivot);
  addMesh(signPivot, new THREE.CylinderGeometry(0.06, 0.06, 0.45, 10), chrome, 0, 0.2, 0);
  addMesh(signPivot, new RoundedBoxGeometry(1.88, 1.28, 0.14, 2, 0.05), redFrame, 0, 0.96, 0);
  const signTexMat = phys({ map: makeRackSignTex(), roughness: 0.34, clearcoat: 0.25 });
  // Front & back sign faces cleanly proud of frame by +0.085 -> ZERO Z-fighting!
  const frontSign = addMesh(signPivot, new THREE.PlaneGeometry(1.72, 1.14), signTexMat, 0, 0.96, 0.085, false, false);
  const signBack = addMesh(signPivot, new THREE.PlaneGeometry(1.72, 1.14), signTexMat, 0, 0.96, -0.085, false, false);
  signBack.rotation.y = Math.PI;
  if (p.flipSign) {
    frontSign.rotation.z = Math.PI;
    signBack.rotation.z = Math.PI;
  }

  // Optional orange-yellow cargo ratchet straps (shown when strapped horizontally onto the red SUV roof!)
  if (p.straps) {
    for (const sy of [2.45, 5.15]) {
      const strapRing = addMesh(rack, new THREE.TorusGeometry(1.48, 0.085, 8, 28), strapOrange, 0, sy, 0);
      strapRing.rotation.x = Math.PI / 2;
      addMesh(rack, new RoundedBoxGeometry(0.32, 0.22, 0.22, 2, 0.04), buckleMetal, 1.48, sy, 0);
    }
  }

  // Anchor `rackRig` so Brian or camera can attach directly to the moving/tilting rack!
  const keys: TransformKey[] = p.keys ?? [{ f: 0, pos: p.pos ?? [0, 0, 0], rot: p.rot ?? [0, 0, 0] }];
  const spinKeys = p.spinKeys as { f: number; v: number; ease?: string }[] | undefined;
  const wobbleKeys = p.wobbleKeys as { f: number; v: number; ease?: string }[] | undefined;
  const hangGravityX = (p.hangGravityX as number) ?? 0; // when rack is horizontal on SUV roof, gravity tilts keychains cleanly down!
  const scale = (p.scale as number) ?? 1.0;

  const update = (f: number) => {
    const { pos, rot } = evalPosRot(keys, f);
    root.position.set(pos[0], pos[1], pos[2]);
    root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
    root.scale.setScalar(scale);

    const spinDeg = spinKeys ? evalTrack(spinKeys, f) : f * 1.15;
    carousel.rotation.y = THREE.MathUtils.degToRad(spinDeg);

    const wob = wobbleKeys ? evalTrack(wobbleKeys, f) : 0.15;
    signPivot.rotation.z = Math.sin(f * 0.52) * wob * 0.14;
    signPivot.rotation.x = Math.cos(f * 0.41) * wob * 0.08;

    for (const item of danglingItems) {
      item.g.rotation.x = THREE.MathUtils.degToRad(hangGravityX) + Math.sin(f * 0.58 + item.phase) * wob * 0.22 * item.amp;
      item.g.rotation.z = Math.cos(f * 0.47 + item.phase * 1.3) * wob * 0.18 * item.amp;
    }
  };
  update(0);

  return { object: root, anchors: { rackRig: root }, update };
};

// ============================================================================
// 3. GOLDEN ANGELIC LIGHT RAYS & SPARKLES (`angelicRays`)
// Soft glowing golden shafts + rising twinkle stars behind the keychain rack when choir sings!
// Strictly transparent + depthWrite: false so GTAO leaves ZERO dark artifacts!
// ============================================================================
export const buildAngelicRays = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const pos: P3 = p.pos ?? [0, 4.2, 0];
  root.position.set(pos[0], pos[1], pos[2]);

  // Soft vertical golden light beam texture
  const { canvas, ctx: g } = makeCanvas(128, 256);
  const gx = g.createLinearGradient(0, 0, 128, 0);
  gx.addColorStop(0, "rgba(255,232,150,0)");
  gx.addColorStop(0.5, "rgba(255,232,150,0.65)");
  gx.addColorStop(1, "rgba(255,232,150,0)");
  g.fillStyle = gx;
  g.fillRect(0, 0, 128, 256);
  g.globalCompositeOperation = "destination-in";
  const gy = g.createLinearGradient(0, 0, 0, 256);
  gy.addColorStop(0, "rgba(255,255,255,0.95)");
  gy.addColorStop(0.65, "rgba(255,255,255,0.45)");
  gy.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gy;
  g.fillRect(0, 0, 128, 256);
  const rayTex = toTexture(canvas);

  const rayMat = new THREE.MeshBasicMaterial({
    map: rayTex,
    color: "#ffe799",
    transparent: true,
    opacity: 0.35,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
  });

  const beams: THREE.Mesh[] = [];
  for (let i = 0; i < 4; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(3.2 + (i % 2) * 1.1, 10.5), rayMat);
    m.position.set((i - 1.5) * 0.65, 1.4, -0.35);
    m.rotation.y = (i * Math.PI) / 4;
    m.rotation.z = (i - 1.5) * 0.08;
    root.add(m);
    beams.push(m);
  }

  // Rising golden sparkle motes
  const disc = softDiscTexture(64, 0.15);
  const sparkles: { sp: THREE.Sprite; x: number; z: number; y0: number; spd: number; ph: number }[] = [];
  const r = rng(9911);
  for (let i = 0; i < 24; i++) {
    const sm = new THREE.SpriteMaterial({
      map: disc,
      color: i % 2 ? "#fff4be" : "#ffd252",
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const sp = new THREE.Sprite(sm);
    const ang = r() * Math.PI * 2;
    const rad = 1.05 + r() * 1.15;
    const y0 = -3.4 + r() * 7.2;
    sp.position.set(Math.cos(ang) * rad, y0, Math.sin(ang) * rad);
    root.add(sp);
    sparkles.push({ sp, x: Math.cos(ang) * rad, z: Math.sin(ang) * rad, y0, spd: 0.04 + r() * 0.04, ph: r() * Math.PI * 2 });
  }

  const opacityKeys = p.opacityKeys as { f: number; v: number; ease?: string }[] | undefined;

  const update = (f: number) => {
    const alpha = opacityKeys ? evalTrack(opacityKeys, f) : 1.0;
    root.visible = alpha > 0.01;
    rayMat.opacity = 0.28 * alpha;
    for (let i = 0; i < beams.length; i++) {
      beams[i].rotation.y = (i * Math.PI) / 4 + f * 0.012;
    }
    for (const s of sparkles) {
      const y = ((s.y0 + f * s.spd + 3.6) % 7.4) - 3.6;
      s.sp.position.set(s.x, y, s.z);
      const tw = 0.55 + 0.45 * Math.sin(f * 0.35 + s.ph);
      s.sp.scale.setScalar((0.22 + 0.16 * tw) * alpha);
      (s.sp.material as THREE.SpriteMaterial).opacity = 0.88 * tw * alpha;
    }
  };
  update(0);
  return { object: root, update };
};
