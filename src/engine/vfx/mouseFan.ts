// Pixar-tier hero VFX for `funny-mouse-fan`:
// 1) `cartoonMouse`: organic SDF-sculpted cute mouse (`meshSdf` + `smin` + `furGrain`, same benchmark craft as `donkeyNeon`!),
//    oversized plush pink-lined ears, glossy expressive eyes with dynamic pupil tracking & smug/cute lids, whiskers,
//    animated scampering paws or upright cheese-holding paws, curvy animated pink tail, and sculpted Swiss cheese wedge!
// 2) `ceilingFan`: detailed 5-blade dark-walnut & brushed-brass ceiling fan with glowing frosted-glass light dome,
//    real warm `PointLight` (giving iconic bright-to-dark sweeps as Brian orbits!), and `fanRig` + `blade` anchors!
// 3) `cinemaMop`: realistic metallic sky-blue telescoping microfiber mop (echoing the real Mom's mop) with plush tufted pad,
//    supporting `handOf` attachment so Nana grips the handle naturally with zero floating!
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease, evalTrack, type Key } from "../core/ease";
import { capsule, ell, meshSdf, noise, smin, step01, type ColorAt, type P3, type Sdf } from "../core/sdf";
import { rng } from "../core/rng";
import { makeWoodPlankPbr } from "../tex/pbr";
import type { Vfx } from "./index";

type PosKey = { f: number; pos: P3; yaw?: number; pitch?: number; ease?: string };

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [
    a,
    b,
    a === b || b.f === a.f
      ? (f >= b.f ? 1 : 0)
      : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)))),
  ];
};

const numAt = (keys: Key[] | undefined, f: number, def: number) => {
  if (!keys?.length) return def;
  const [a, b, u] = span(keys, f);
  return a.v + (b.v - a.v) * u;
};

const C = (h: string) => new THREE.Color(h);
const furGrain = (out: THREE.Color, x: number, y: number, z: number) =>
  out.multiplyScalar(0.93 + noise(x * 16, y * 12, z * 16) * 0.14 + noise(x * 34, y * 24, z * 34) * 0.06 - 0.03);

// =================================================================================================
// 1. PIXAR-TIER SDF CARTOON MOUSE + SWISS CHEESE WEDGE (`cartoonMouse`)
// =================================================================================================
const M_FUR = "#b3977c";      // warm plush latte-taupe mouse fur (super readable on travertine tiles!)
const M_DARK = "#7d644e";     // cozy dorsal shading
const M_BELLY = "#efe4d4";    // soft cream tummy & cheeks
const M_NOSE = "#f296a8";     // cute rosy-pink snout blush & paws

const mouseBodySdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  // Plump adorable pear-shaped mouse torso (origin at center of rear belly, facing +Z)
  let d = ell(x, y, z, [0, 0.56, -0.22], [0.58, 0.54, 0.68]);         // plump round haunch/back
  d = smin(d, ell(x, y, z, [0, 0.50, 0.34], [0.46, 0.44, 0.52]), 0.28); // chest tapering smoothly forward
  d = smin(d, ell(ax, y, z, [0.34, 0.36, -0.34], [0.24, 0.28, 0.28]), 0.16); // soft chubby hip haunches
  return d;
};

const mouseBodyColor: ColorAt = (x, y, z, out) => {
  out.copy(C(M_FUR)).lerp(C(M_DARK), step01(0.62, 1.08, y) * 0.52);
  const wob = (noise(x * 10, y * 10, z * 10) - 0.5) * 0.08;
  const belly = (1 - step01(0.24, 0.52, y + wob)) * (1 - step01(0.26, 0.48, Math.abs(x)));
  out.lerp(C(M_BELLY), belly * 0.92);
  return furGrain(out, x, y, z);
};

const mouseHeadSdf: Sdf = (x, y, z) => {
  const ax = Math.abs(x);
  // Cute round chubby mouse head with adorable fuzzy cheeks & tapered friendly snout
  let d = ell(x, y, z, [0, 0.16, 0.04], [0.42, 0.38, 0.42]);            // cranium
  d = smin(d, ell(ax, y, z, [0.23, 0.03, 0.18], [0.24, 0.20, 0.24]), 0.15); // chubby smiling cheeks!
  d = smin(d, capsule(x, y, z, [0, 0.08, 0.20], [0, 0.02, 0.68], 0.24, 0.13), 0.16); // cute snout
  d = smin(d, ell(x, y, z, [0, -0.02, 0.68], [0.16, 0.12, 0.16]), 0.08); // soft muzzle tip
  return d;
};

const mouseHeadColor: ColorAt = (x, y, z, out) => {
  out.copy(C(M_FUR)).lerp(C(M_DARK), step01(0.28, 0.52, y) * 0.42);
  const cheek = step01(0.08, 0.46, z) * (1 - step01(0.14, 0.34, y));
  out.lerp(C(M_BELLY), cheek * 0.72);
  const blush = step01(0.58, 0.80, z) * (1 - step01(0.10, 0.20, y));
  out.lerp(C(M_NOSE), blush * 0.45);
  return furGrain(out, x, y, z);
};

let CACHED_MOUSE_BODY: THREE.BufferGeometry | null = null;
let CACHED_MOUSE_HEAD: THREE.BufferGeometry | null = null;
const getMouseGeos = () => {
  if (!CACHED_MOUSE_BODY) {
    CACHED_MOUSE_BODY = meshSdf(mouseBodySdf, mouseBodyColor, [-0.85, -0.15, -1.15], [0.85, 1.3, 1.05], 0.055);
  }
  if (!CACHED_MOUSE_HEAD) {
    CACHED_MOUSE_HEAD = meshSdf(mouseHeadSdf, mouseHeadColor, [-0.65, -0.32, -0.48], [0.65, 0.68, 0.95], 0.048);
  }
  return { bodyGeo: CACHED_MOUSE_BODY, headGeo: CACHED_MOUSE_HEAD };
};

/** Sculpted golden Swiss cheese wedge with recessed holes & bite notch (zero Z-fighting!). */
const buildSwissCheese = () => {
  const g = new THREE.Group();
  const cheeseMat = new THREE.MeshPhysicalMaterial({
    color: "#f7c434",
    roughness: 0.42,
    clearcoat: 0.22,
    clearcoatRoughness: 0.35,
  });
  const rindMat = new THREE.MeshPhysicalMaterial({
    color: "#de9c1f",
    roughness: 0.56,
  });
  const holeMat = new THREE.MeshPhysicalMaterial({
    color: "#b87a12",
    roughness: 0.68,
  });

  // Crisp triangular prism wedge
  const sh = new THREE.Shape();
  sh.moveTo(0, 0.34);
  sh.lineTo(-0.28, -0.22);
  sh.lineTo(0.28, -0.22);
  sh.closePath();
  const wedgeGeo = new THREE.ExtrudeGeometry(sh, {
    depth: 0.26,
    bevelEnabled: true,
    bevelThickness: 0.025,
    bevelSize: 0.022,
    bevelSegments: 3,
  });
  wedgeGeo.center();
  const wedge = new THREE.Mesh(wedgeGeo, cheeseMat);
  wedge.castShadow = true;
  wedge.receiveShadow = true;
  g.add(wedge);

  // Darker wax back-edge rind cleanly behind the wedge base
  const rind = new THREE.Mesh(new RoundedBoxGeometry(0.56, 0.07, 0.30, 3, 0.02), rindMat);
  rind.position.set(0, -0.25, 0);
  g.add(rind);

  // Cute recessed Swiss cheese dimples on both faces (pushed slightly proud as deep-shadowed craters, zero coplanar clash!)
  const holes: [number, number, number, number][] = [
    [-0.08, 0.05, 0.145, 0.058],
    [0.09, -0.09, 0.145, 0.068],
    [0.04, 0.15, 0.145, 0.038],
    [-0.12, -0.11, 0.145, 0.042],
    [0.06, 0.04, -0.145, 0.062],
    [-0.08, -0.08, -0.145, 0.052],
  ];
  for (const [hx, hy, hz, hr] of holes) {
    const dimple = new THREE.Mesh(new THREE.SphereGeometry(hr, 14, 10), holeMat);
    dimple.scale.set(1, 1, 0.38);
    dimple.position.set(hx, hy, hz);
    g.add(dimple);
  }
  return g;
};

export const buildCartoonMouse = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const scale = p.scale ?? 0.95;
  const pivot = new THREE.Group();
  pivot.scale.setScalar(scale);
  root.add(pivot);

  const { bodyGeo, headGeo } = getMouseGeos();
  const furMat = new THREE.MeshPhysicalMaterial({
    vertexColors: true,
    roughness: 0.86,
    metalness: 0.0,
    sheen: 0.42,
    sheenRoughness: 0.72,
    sheenColor: new THREE.Color("#f0e2d0"),
  });
  const pinkMat = new THREE.MeshPhysicalMaterial({
    color: "#f296a8",
    roughness: 0.44,
    clearcoat: 0.25,
    sheen: 0.25,
  });
  const earOuterMat = new THREE.MeshPhysicalMaterial({
    color: "#a88b70",
    roughness: 0.84,
    sheen: 0.35,
    sheenColor: new THREE.Color("#e8d8c4"),
  });
  const noseMat = new THREE.MeshPhysicalMaterial({
    color: "#ec7088",
    roughness: 0.18,
    clearcoat: 0.88,
    clearcoatRoughness: 0.12,
  });
  const whiskerMat = new THREE.MeshStandardMaterial({ color: "#2b2018", roughness: 0.5 });
  const toothMat = new THREE.MeshPhysicalMaterial({ color: "#fffbf4", roughness: 0.22, clearcoat: 0.5 });
  const lidMat = new THREE.MeshPhysicalMaterial({ color: "#9c8066", roughness: 0.8 });

  // Torso pivot (tilts up smoothly when sitting on hind legs to stare up or munch cheese!)
  const torso = new THREE.Group();
  torso.position.set(0, 0.14, 0);
  pivot.add(torso);

  const bodyMesh = new THREE.Mesh(bodyGeo, furMat);
  bodyMesh.castShadow = true;
  bodyMesh.receiveShadow = true;
  torso.add(bodyMesh);

  // Cute round head mounted at front-top of torso
  const head = new THREE.Group();
  head.position.set(0, 0.56, 0.68);
  torso.add(head);

  const headMesh = new THREE.Mesh(headGeo, furMat);
  headMesh.castShadow = true;
  headMesh.receiveShadow = true;
  head.add(headMesh);

  // Oversized adorable plush round ears (outer fur cup + concave rosy-pink inner ear!)
  const ears: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const ear = new THREE.Group();
    ear.position.set(s * 0.36, 0.44, -0.05);
    ear.rotation.set(0.14, s * 0.32, -s * 0.24);
    const outer = new THREE.Mesh(new THREE.SphereGeometry(0.32, 22, 16), earOuterMat);
    outer.scale.set(1.0, 1.05, 0.34);
    outer.castShadow = true;
    ear.add(outer);
    const inner = new THREE.Mesh(new THREE.SphereGeometry(0.24, 18, 14), pinkMat);
    inner.scale.set(0.96, 1.0, 0.24);
    inner.position.set(0, -0.01, 0.065);
    ear.add(inner);
    head.add(ear);
    ears.push(ear);
  }

  // Glossy rosy button nose
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.088, 16, 12), noseMat);
  nose.scale.set(1.15, 0.92, 0.95);
  nose.position.set(0, 0.04, 0.80);
  head.add(nose);

  // Cute twin buck teeth (visible slightly under muzzle / animated when munching!)
  const teeth = new THREE.Group();
  teeth.position.set(0, -0.085, 0.62);
  for (const s of [-1, 1]) {
    const t = new THREE.Mesh(new RoundedBoxGeometry(0.052, 0.075, 0.036, 2, 0.012), toothMat);
    t.position.set(s * 0.03, 0, 0);
    teeth.add(t);
  }
  head.add(teeth);

  // 6 delicate curved whiskers (3 each side!)
  for (const s of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      const a = (i - 1) * 0.24;
      const pts = [
        new THREE.Vector3(s * 0.14, 0.01 + (i - 1) * 0.035, 0.62),
        new THREE.Vector3(s * 0.38, 0.02 + a * 0.18, 0.66),
        new THREE.Vector3(s * 0.56, -0.02 + a * 0.24, 0.60),
      ];
      const wMesh = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, 0.0085, 5), whiskerMat);
      head.add(wMesh);
    }
  }

  // Big glossy Pixar eyes with dark amber-espresso iris, crisp pupil, dual specular catchlights, lids & smug brows!
  const scleraMat = new THREE.MeshPhysicalMaterial({ color: "#fffdf8", roughness: 0.12, clearcoat: 0.9 });
  const irisMat = new THREE.MeshPhysicalMaterial({ color: "#2b160c", roughness: 0.08, clearcoat: 1.0 });
  const glintMat = new THREE.MeshBasicMaterial({ color: "#ffffff" });
  const browMat = new THREE.MeshPhysicalMaterial({ color: "#543d2c", roughness: 0.72 });

  const eyeLids: THREE.Mesh[] = [];
  const eyeBalls: THREE.Group[] = [];
  const brows: THREE.Mesh[] = [];

  for (const s of [-1, 1]) {
    const eyeGrp = new THREE.Group();
    eyeGrp.position.set(s * 0.22, 0.21, 0.34);
    head.add(eyeGrp);

    const sclera = new THREE.Mesh(new THREE.SphereGeometry(0.115, 20, 16), scleraMat);
    eyeGrp.add(sclera);

    const pupilGrp = new THREE.Group();
    const iris = new THREE.Mesh(new THREE.SphereGeometry(0.088, 18, 14), irisMat);
    iris.position.set(0, 0, 0.042);
    pupilGrp.add(iris);
    const g1 = new THREE.Mesh(new THREE.SphereGeometry(0.024, 10, 8), glintMat);
    g1.position.set(0.028, 0.034, 0.116);
    pupilGrp.add(g1);
    const g2 = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 6), glintMat);
    g2.position.set(-0.026, -0.028, 0.116);
    pupilGrp.add(g2);
    eyeGrp.add(pupilGrp);
    eyeBalls.push(pupilGrp);

    // Upper hemisphere eyelid (rotates down smoothly for blinking OR cheeky smug half-lid!)
    const lid = new THREE.Mesh(
      new THREE.SphereGeometry(0.124, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.52),
      lidMat,
    );
    lid.rotation.x = -0.82; // open by default
    eyeGrp.add(lid);
    eyeLids.push(lid);

    // Cute expressive eyebrow floating just above eye
    const br = new THREE.Mesh(new RoundedBoxGeometry(0.15, 0.036, 0.04, 2, 0.014), browMat);
    br.position.set(s * 0.22, 0.355, 0.36);
    head.add(br);
    brows.push(br);
  }

  // 4 cute sculpted paws (front hands can hold the Swiss cheese wedge!)
  const pawMat = pinkMat;
  const frontPaws: THREE.Group[] = [];
  const backPaws: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const fp = new THREE.Group();
    fp.position.set(s * 0.28, 0.24, 0.50);
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.085, 0.18, 6, 12), earOuterMat);
    arm.position.set(0, -0.08, 0.04);
    arm.rotation.x = 0.45;
    fp.add(arm);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.095, 14, 10), pawMat);
    hand.scale.set(0.95, 0.62, 1.35);
    hand.position.set(0, -0.18, 0.12);
    fp.add(hand);
    torso.add(fp);
    frontPaws.push(fp);

    const bp = new THREE.Group();
    bp.position.set(s * 0.36, 0.16, -0.28);
    const foot = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10), pawMat);
    foot.scale.set(0.95, 0.55, 1.72);
    foot.position.set(0, -0.06, 0.10);
    bp.add(foot);
    pivot.add(bp);
    backPaws.push(bp);
  }

  // Curvy smooth tapered pink tail waving behind the mouse!
  const tailGrp = new THREE.Group();
  tailGrp.position.set(0, 0.32, -0.82);
  torso.add(tailGrp);
  const tailCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.08, -0.08, -0.45),
    new THREE.Vector3(-0.14, 0.04, -0.92),
    new THREE.Vector3(0.10, 0.18, -1.32),
  ]);
  const tailGeo = new THREE.TubeGeometry(tailCurve, 22, 0.048, 8, false);
  // Taper the tail cleanly toward the tip!
  const tPos = tailGeo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < tPos.count; i++) {
    const z = tPos.getZ(i);
    const frac = Math.min(1, Math.max(0, -z / 1.32));
    const cPt = tailCurve.getPoint(frac);
    const shrink = 1 - frac * 0.68;
    tPos.setXYZ(
      i,
      cPt.x + (tPos.getX(i) - cPt.x) * shrink,
      cPt.y + (tPos.getY(i) - cPt.y) * shrink,
      cPt.z + (tPos.getZ(i) - cPt.z) * shrink,
    );
  }
  tailGeo.computeVertexNormals();
  const tailMesh = new THREE.Mesh(tailGeo, pinkMat);
  tailMesh.castShadow = true;
  tailGrp.add(tailMesh);

  // Built-in Swiss cheese wedge (appears in mouse's paws when `cheese` > 0.05!)
  const cheeseGrp = buildSwissCheese();
  cheeseGrp.position.set(0, 0.24, 0.88);
  cheeseGrp.rotation.set(0.28, 0.25, 0.12);
  torso.add(cheeseGrp);

  const keys: PosKey[] = p.keys ?? [{ f: 0, pos: [0, 0, 0], yaw: 0 }];
  const sitKeys: Key[] | undefined = p.sitKeys;
  const cheeseKeys: Key[] | undefined = p.cheeseKeys;
  const smugKeys: Key[] | undefined = p.smugKeys;
  const lookUpKeys: Key[] | undefined = p.lookUpKeys;
  const chewKeys: Key[] | undefined = p.chewKeys;
  const runSpeed: number = p.runSpeed ?? 0;

  return {
    object: root,
    update: (f) => {
      const [a, b, u] = span(keys, f);
      const px = a.pos[0] + (b.pos[0] - a.pos[0]) * u;
      const py = a.pos[1] + (b.pos[1] - a.pos[1]) * u;
      const pz = a.pos[2] + (b.pos[2] - a.pos[2]) * u;
      const yawDeg = (a.yaw ?? 0) + ((b.yaw ?? a.yaw ?? 0) - (a.yaw ?? 0)) * u;

      const moving = b !== a && Math.hypot(b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]) > 0.05 && f >= a.f && f <= b.f;
      const scurry = moving ? 1 : runSpeed;
      const sit = numAt(sitKeys, f, p.sit ?? 0);
      const cheeseVis = numAt(cheeseKeys, f, p.cheese ?? 0);
      const smug = numAt(smugKeys, f, p.smug ?? 0);
      const lookUp = numAt(lookUpKeys, f, p.lookUp ?? 0);
      const chew = numAt(chewKeys, f, p.chew ?? 0);

      // Cute bouncing scurry hop when running across tiles
      const hop = scurry > 0.05 ? Math.abs(Math.sin(f * 0.65)) * 0.14 * scurry : 0;
      root.position.set(px, py + hop, pz);
      root.rotation.y = THREE.MathUtils.degToRad(yawDeg);

      // Sitting upright on hind legs (tilts torso back ~46 deg while keeping head level & looking up!)
      torso.rotation.x = -sit * 0.82;
      torso.position.y = 0.14 + sit * 0.24;
      torso.position.z = -sit * 0.14;

      // Head pitch & curious tilt + chewing nibble bob!
      const nibble = chew > 0.05 ? Math.sin(f * 0.95) * 0.14 * chew : 0;
      head.rotation.x = sit * 0.62 - lookUp * 0.42 + nibble;
      head.rotation.z = Math.sin(f * 0.12) * 0.06 + smug * 0.12;
      teeth.position.y = -0.085 - Math.abs(Math.sin(f * 0.95)) * 0.03 * chew;

      // Expressive ears twitching gently
      ears[0].rotation.z = 0.24 + Math.sin(f * 0.28) * 0.05;
      ears[1].rotation.z = -0.24 - Math.sin(f * 0.28 + 1.1) * 0.05;

      // Eyes: smooth blink every ~75 frames + smug half-lid & asymmetric cocked eyebrow!
      const blinkPhase = (f + 17) % 78;
      const blink = blinkPhase < 4 ? Math.sin((blinkPhase / 4) * Math.PI) : 0;
      for (let i = 0; i < 2; i++) {
        const lidClose = Math.max(blink * 1.15, smug * 0.46);
        eyeLids[i].rotation.x = -0.82 + lidClose * 0.88;
        eyeBalls[i].rotation.x = -lookUp * 0.35;
        eyeBalls[i].rotation.y = smug * 0.22;
        // Left brow raised smugly, right brow slightly angled
        brows[i].position.y = 0.355 + (i === 1 ? smug * 0.045 : -smug * 0.015);
        brows[i].rotation.z = (i === 0 ? -1 : 1) * (0.06 + smug * 0.24);
      }

      // Front paws: either scampering or holding the Swiss cheese wedge up to mouth!
      if (cheeseVis > 0.05) {
        cheeseGrp.visible = true;
        cheeseGrp.scale.setScalar(Math.min(1, cheeseVis));
        const liftY = 0.32 + Math.sin(f * 0.95) * 0.035 * chew;
        cheeseGrp.position.set(0, liftY, 0.88);
        cheeseGrp.rotation.set(0.35 + sit * 0.55, 0.18 + Math.sin(f * 0.18) * 0.08, 0.08);
        for (let i = 0; i < 2; i++) {
          const s = i === 0 ? -1 : 1;
          frontPaws[i].position.set(s * 0.22, liftY - 0.02, 0.72);
          frontPaws[i].rotation.set(-0.95, -s * 0.32, 0);
        }
      } else {
        cheeseGrp.visible = false;
        for (let i = 0; i < 2; i++) {
          const s = i === 0 ? -1 : 1;
          const phase = Math.sin(f * 0.65 + i * Math.PI) * scurry;
          frontPaws[i].position.set(s * 0.28, 0.24 + sit * 0.10, 0.50 + phase * 0.16);
          frontPaws[i].rotation.set(phase * 0.6 - sit * 0.45, 0, 0);
        }
      }

      // Rear feet scamper (tuck neatly against the chubby belly when sitting upright!)
      for (let i = 0; i < 2; i++) {
        const phase = Math.sin(f * 0.65 + (1 - i) * Math.PI) * scurry;
        backPaws[i].position.z = -0.28 + sit * 0.12 + phase * 0.18;
      }

      // Tail wag
      tailGrp.rotation.y = Math.sin(f * 0.26) * (0.22 + scurry * 0.25);
      tailGrp.rotation.x = sit * 0.55 + Math.cos(f * 0.22) * 0.06;
    },
  };
};

// =================================================================================================
// 2. HERO ANIMATED WALNUT & BRUSHED-BRASS CEILING FAN (`ceilingFan`)
// =================================================================================================
export const buildCeilingFan = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const pos: P3 = p.pos ?? [0, 15.8, 1.8];
  const drop: number = p.drop ?? 2.05; // blades sit at pos[1] - drop (~13.75)
  const bladeLen: number = p.bladeLen ?? 3.65;
  const gripRadius: number = p.gripRadius ?? 3.15;
  root.position.set(pos[0], pos[1], pos[2]);

  const brassMat = new THREE.MeshPhysicalMaterial({
    color: "#c89f54",
    roughness: 0.26,
    metalness: 0.84,
    clearcoat: 0.25,
  });
  const darkBrass = new THREE.MeshPhysicalMaterial({
    color: "#7a5e2c",
    roughness: 0.36,
    metalness: 0.78,
  });
  const walPbr = makeWoodPlankPbr("#4f2f1c", 715, 1, 2, 3);
  const bladeMat = new THREE.MeshPhysicalMaterial({
    map: walPbr.map,
    bumpMap: walPbr.bumpMap,
    bumpScale: 0.025,
    roughness: 0.42,
    clearcoat: 0.28,
  });
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: "#fff7e8",
    emissive: "#ffe4b5",
    emissiveIntensity: 1.05,
    roughness: 0.22,
    clearcoat: 0.65,
  });

  // Static ceiling canopy medallion & downrod
  const canopy = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.52, 0.24, 24), brassMat);
  canopy.position.y = -0.12;
  root.add(canopy);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, drop, 16), darkBrass);
  rod.position.y = -drop / 2;
  root.add(rod);

  // Rotating fan motor & 5 sculpted blades (`fanRig` anchor)
  const fanRig = new THREE.Group();
  fanRig.position.y = -drop;
  root.add(fanRig);

  // Vented brass motor housing
  const motor = new THREE.Mesh(new THREE.CylinderGeometry(0.86, 0.92, 0.54, 28), brassMat);
  motor.castShadow = true;
  fanRig.add(motor);
  const motorRim = new THREE.Mesh(new THREE.TorusGeometry(0.89, 0.055, 10, 28), darkBrass);
  motorRim.rotation.x = Math.PI / 2;
  motorRim.position.y = 0.24;
  fanRig.add(motorRim);

  // Warm glowing frosted glass dome light hanging under the motor!
  const fitter = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.64, 0.22, 24), darkBrass);
  fitter.position.y = -0.36;
  fanRig.add(fitter);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.64, 24, 16, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), glassMat);
  dome.position.y = -0.38;
  fanRig.add(dome);
  const finial = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), brassMat);
  finial.position.y = -1.04;
  fanRig.add(finial);

  // Real warm ceiling-light PointLight (gives dramatic real lighting sweep on Brian as he orbits in S6 & S7!)
  const bulbLight = new THREE.PointLight("#ffe0ae", p.light ?? 22, 24, 1.75);
  bulbLight.position.set(0, -1.25, 0);
  root.add(bulbLight);

  // 5 bevelled walnut blades with sculpted brass blade brackets
  const N = 5;
  for (let i = 0; i < N; i++) {
    const spoke = new THREE.Group();
    spoke.rotation.y = (i / N) * Math.PI * 2;
    fanRig.add(spoke);

    // Ornate brass blade iron bracket
    const iron = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.08, 0.95, 2, 0.02), darkBrass);
    iron.position.set(0, -0.02, 1.05);
    spoke.add(iron);

    // Tapered rounded walnut blade (slight aerodynamic pitch!)
    const blade = new THREE.Mesh(new RoundedBoxGeometry(0.88, 0.09, bladeLen, 3, 0.03), bladeMat);
    blade.position.set(0, 0.02, 0.95 + bladeLen / 2);
    blade.rotation.z = 0.14;
    blade.castShadow = true;
    blade.receiveShadow = true;
    spoke.add(blade);
  }

  // Hero `blade` anchor mounted cleanly at the grip point of Blade #0 (rotates with fanRig!)
  const bladeAnchor = new THREE.Group();
  bladeAnchor.position.set(0, -0.02, gripRadius);
  fanRig.add(bladeAnchor);

  // Optional subtle circular wind-speed streaks when fan spins turbo fast!
  const streakGrp = new THREE.Group();
  const streakMat = new THREE.MeshBasicMaterial({
    color: "#fff4de",
    transparent: true,
    opacity: 0,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  const sr = rng(733);
  for (let i = 0; i < 14; i++) {
    const rad = bladeLen * (0.72 + sr() * 0.45);
    const arc = 0.25 + sr() * 0.42;
    const st = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.024 + sr() * 0.02, 4, 20, arc), streakMat);
    st.rotation.x = Math.PI / 2;
    st.rotation.z = sr() * Math.PI * 2;
    st.position.y = (sr() - 0.5) * 0.45;
    streakGrp.add(st);
  }
  fanRig.add(streakGrp);

  const angleKeys: Key[] = p.angleKeys ?? [{ f: 0, v: 0 }];
  const streakKeys: Key[] = p.streakKeys ?? [{ f: 0, v: 0 }];

  return {
    object: root,
    anchors: { fanRig, blade: bladeAnchor },
    update: (f) => {
      const deg = evalTrack(angleKeys, f);
      fanRig.rotation.y = THREE.MathUtils.degToRad(deg);
      const sk = evalTrack(streakKeys, f);
      streakGrp.visible = sk > 0.01;
      streakMat.opacity = sk * 0.24;
      root.updateMatrixWorld(true);
    },
  };
};

// =================================================================================================
// 3. REALISTIC PBR MICROFIBER MOP (`cinemaMop`) — Nana holds it cleanly via `handOf`!
// =================================================================================================
export const buildCinemaMop = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const mop = new THREE.Group();
  root.add(mop);

  // Origin (0,0,0) of `mop` is the RIGHT-HAND GRIP POINT on the pole (y = 2.95 above the floor when upright!)
  // That way when attached via `handOf`, Nana's fist wraps DIRECTLY around the blue telescoping handle!
  const poleBlue = new THREE.MeshPhysicalMaterial({
    color: p.poleColor ?? "#42a5d8",
    roughness: 0.26,
    metalness: 0.52,
    clearcoat: 0.45,
  });
  const chromeMat = new THREE.MeshPhysicalMaterial({
    color: "#dce3ec",
    roughness: 0.18,
    metalness: 0.88,
  });
  const gripMat = new THREE.MeshPhysicalMaterial({
    color: "#2b323b",
    roughness: 0.78,
  });
  const plasticWhite = new THREE.MeshPhysicalMaterial({
    color: "#f2f4f7",
    roughness: 0.34,
    clearcoat: 0.32,
  });
  const microfiberMat = new THREE.MeshPhysicalMaterial({
    color: "#d9e2ec",
    roughness: 0.92,
    sheen: 0.48,
    sheenColor: new THREE.Color("#ffffff"),
  });
  const microfiberAccent = new THREE.MeshPhysicalMaterial({
    color: "#b8c7d8",
    roughness: 0.94,
    sheen: 0.35,
  });

  // Pole extends from y = -2.85 (mop head joint near floor) to y = +2.35 (top ergonomic grip above hand)
  const lowerPole = new THREE.Mesh(new THREE.CylinderGeometry(0.056, 0.056, 2.9, 16), poleBlue);
  lowerPole.position.y = -1.35;
  lowerPole.castShadow = true;
  mop.add(lowerPole);

  const upperPole = new THREE.Mesh(new THREE.CylinderGeometry(0.064, 0.064, 2.35, 16), poleBlue);
  upperPole.position.y = 1.15;
  upperPole.castShadow = true;
  mop.add(upperPole);

  // Chrome telescoping lock collar right below grip
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.084, 0.078, 0.22, 16), chromeMat);
  collar.position.y = -0.05;
  mop.add(collar);

  // Ergonomic rubber top handle cap with hanging loop
  const cap = new THREE.Mesh(new THREE.CapsuleGeometry(0.078, 0.48, 8, 16), gripMat);
  cap.position.y = 2.42;
  mop.add(cap);
  const hangLoop = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.02, 8, 16), poleBlue);
  hangLoop.position.y = 2.74;
  mop.add(hangLoop);

  // Swivel mop head collar + plush sculpted microfiber mop cluster at bottom (y = -2.82)
  const headY = -2.82;
  const swivel = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 0.26, 16), plasticWhite);
  swivel.position.y = headY + 0.16;
  swivel.castShadow = true;
  mop.add(swivel);
  const clip = new THREE.Mesh(new RoundedBoxGeometry(0.32, 0.16, 0.28, 3, 0.04), poleBlue);
  clip.position.y = headY + 0.02;
  mop.add(clip);

  // Plush rounded microfiber mop head + 22 soft thick chenille strands (reads super clean & tactile!)
  const padCore = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.34, 0.56, 18), microfiberMat);
  padCore.position.y = headY - 0.26;
  padCore.castShadow = true;
  mop.add(padCore);
  const mr = rng(742);
  for (let i = 0; i < 22; i++) {
    const a = (i / 22) * Math.PI * 2 + mr() * 0.2;
    const rad = 0.18 + (i % 2) * 0.11;
    const strand = new THREE.Mesh(
      new THREE.CapsuleGeometry(0.058, 0.44 + mr() * 0.12, 5, 10),
      i % 3 === 0 ? microfiberAccent : microfiberMat,
    );
    strand.position.set(Math.cos(a) * rad, headY - 0.28, Math.sin(a) * rad);
    strand.rotation.set(Math.sin(a) * 0.22, 0, -Math.cos(a) * 0.22);
    strand.castShadow = true;
    mop.add(strand);
  }

  const fixedPos: P3 | undefined = p.pos;
  const offset: P3 = p.offset ?? [0, 0, 0];
  const rotDeg: P3 = p.rot ?? [0, 0, 0];
  const scale: number = p.scale ?? 1;
  mop.scale.setScalar(scale);

  return {
    object: root,
    update: (_f) => {
      const h = (root.userData as { hands?: THREE.Vector3[] }).hands;
      if (h && h.length > 0) {
        const pt = h.length >= 2
          ? new THREE.Vector3().addVectors(h[0], h[1]).multiplyScalar(0.5)
          : h[0];
        root.position.set(pt.x + offset[0], Math.max(3.12 * scale, pt.y + offset[1]), pt.z + offset[2]);
      } else if (fixedPos) {
        root.position.set(fixedPos[0], fixedPos[1], fixedPos[2]);
      }
      mop.rotation.set(
        THREE.MathUtils.degToRad(rotDeg[0]),
        THREE.MathUtils.degToRad(rotDeg[1]),
        THREE.MathUtils.degToRad(rotDeg[2]),
      );
    },
  };
};
