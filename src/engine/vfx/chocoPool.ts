// funny-choco-pool hero props & VFX:
//  - `chocoBag`: glossy red metallic foil snack pouch ("CHOCO BALLS"), works hand-held or giant!
//  - `milkPitcher`: smooth lathe-turned glossy white ceramic pitcher ("FRESH MILK") with animated pouring stream!
//  - `chocoBagCloseup`: top-down extreme macro open bag interior with rising milk, ripples, pouring stream & bobbing chocolate balls!
//  - `donutFloat`: plump pink-frosted inflatable donut ring with wavy strawberry glaze & 3D rainbow sprinkles!
//  - `chocoPoolFill`: dynamic pool water-to-milk shader surface + 320 glossy 3D floating chocolate balls + 3D sculpted splashes!
//  - `chocoBallSingle`: single glossy chocolate malt ball held in Brian's hand when snacking!
// Pure functions of frame f (stateless, seeded).
import * as THREE from "three";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { POOL } from "../sets/backyardPool";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };
type PosKey = { f: number; pos: P3; rot?: P3; ease?: string };

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  const raw = a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
  return [a, b, a === b ? raw : ease(b.ease ?? "easeInOutSine", raw)];
};
const num = (keys: Key[] | undefined, f: number, d: number) => {
  if (!keys?.length) return d;
  const [a, b, u] = span(keys, f);
  return a.v + (b.v - a.v) * u;
};
const place = (o: THREE.Object3D, keys: PosKey[] | undefined, f: number) => {
  if (!keys?.length) return;
  const [a, b, u] = span(keys, f);
  const r0 = a.rot ?? [0, 0, 0], r1 = b.rot ?? r0;
  const mix = (x: number, y: number) => x + (y - x) * u;
  o.position.set(mix(a.pos[0], b.pos[0]), mix(a.pos[1], b.pos[1]), mix(a.pos[2], b.pos[2]));
  o.rotation.set(
    THREE.MathUtils.degToRad(mix(r0[0], r1[0])),
    THREE.MathUtils.degToRad(mix(r0[1], r1[1])),
    THREE.MathUtils.degToRad(mix(r0[2], r1[2])),
  );
};

const inHands = (o: THREE.Object3D, offset: P3 | undefined) => {
  const hands = o.userData.hands as THREE.Vector3[] | undefined;
  if (!hands?.length) return false;
  o.position.set(0, 0, 0);
  for (const h of hands) o.position.add(h);
  o.position.divideScalar(hands.length);
  if (offset) o.position.add(new THREE.Vector3(...offset));
  return true;
};

const chocoBallMat = () =>
  new THREE.MeshPhysicalMaterial({
    color: "#3d1b0c",
    roughness: 0.18,
    metalness: 0.04,
    clearcoat: 0.65,
    clearcoatRoughness: 0.16,
  });

const milkLiquidMat = (opacity = 1) =>
  new THREE.MeshPhysicalMaterial({
    color: "#fcfaf2",
    roughness: 0.14,
    metalness: 0.0,
    clearcoat: 0.55,
    clearcoatRoughness: 0.15,
    emissive: "#d9d6cc",
    emissiveIntensity: 0.24,
    transparent: opacity < 1,
    opacity,
  });

/* ============================================================================
   1. CHOCO BALLS FOIL SNACK BAG (`chocoBag`)
   ============================================================================ */
let BAG_TEX: THREE.CanvasTexture | null = null;
const chocoBagTex = () => {
  if (BAG_TEX) return BAG_TEX;
  const { canvas, ctx: g } = makeCanvas(1024, 1024);
  // Deep glossy crimson-red foil gradient
  const bg = g.createLinearGradient(0, 0, 1024, 1024);
  bg.addColorStop(0, "#d91e28");
  bg.addColorStop(0.45, "#b8141e");
  bg.addColorStop(0.75, "#e0242e");
  bg.addColorStop(1, "#9c0e18");
  g.fillStyle = bg;
  g.fillRect(0, 0, 1024, 1024);

  // Subtle foil sheen stripes
  g.fillStyle = "rgba(255,255,255,0.09)";
  g.fillRect(140, 0, 65, 1024);
  g.fillRect(620, 0, 48, 1024);

  // Top & bottom metallic gold/crimson crimp bands
  g.fillStyle = "#8a0c14";
  g.fillRect(0, 0, 1024, 58);
  g.fillRect(0, 966, 1024, 58);
  g.fillStyle = "#f2c34e";
  g.fillRect(0, 58, 1024, 14);
  g.fillRect(0, 952, 1024, 14);

  // Paint FRONT (left half x: 0..512) and BACK (right half x: 512..1024)
  for (const cx of [256, 768]) {
    // Diagonal white-and-gold splash ribbon
    g.save();
    g.translate(cx, 360);
    g.rotate(-0.16);
    g.fillStyle = "#f6c94c";
    g.beginPath(); g.roundRect(-220, -108, 440, 216, 36); g.fill();
    g.fillStyle = "#ffffff";
    g.beginPath(); g.roundRect(-210, -96, 420, 192, 30); g.fill();
    g.fillStyle = "#c41520";
    g.textAlign = "center";
    g.font = "900 84px sans-serif";
    g.fillText("CHOCO", 0, -8);
    g.fillStyle = "#471e0c";
    g.font = "900 72px sans-serif";
    g.fillText("BALLS!", 0, 68);
    g.restore();

    // Cluster of glossy illustrated chocolate balls on lower half of bag
    const balls = [
      [-92, 680, 56], [10, 655, 62], [102, 692, 54],
      [-55, 770, 58], [52, 775, 60], [-125, 765, 44], [130, 778, 46],
    ];
    for (const [dx, y, rad] of balls) {
      const x = cx + dx;
      const grad = g.createRadialGradient(x - rad * 0.32, y - rad * 0.32, rad * 0.1, x, y, rad);
      grad.addColorStop(0, "#8f5130");
      grad.addColorStop(0.45, "#4c220f");
      grad.addColorStop(1, "#1e0b04");
      g.fillStyle = grad;
      g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
      // crisp specular highlight dot
      g.fillStyle = "rgba(255,244,230,0.68)";
      g.beginPath(); g.ellipse(x - rad * 0.3, y - rad * 0.34, rad * 0.24, rad * 0.13, -0.5, 0, 7); g.fill();
    }
    // creamy milk splash swirl behind lower chocolate balls
    g.strokeStyle = "rgba(255,250,240,0.85)";
    g.lineWidth = 14;
    g.beginPath();
    g.arc(cx, 735, 162, 0.25, 2.85);
    g.stroke();

    // Small golden weight badge
    g.fillStyle = "#f4c542";
    g.beginPath(); g.roundRect(cx - 120, 868, 240, 48, 20); g.fill();
    g.fillStyle = "#4d1a0a";
    g.font = "bold 28px sans-serif";
    g.textAlign = "center";
    g.fillText("CRISPY MALT", cx, 901);
  }
  return (BAG_TEX = toTexture(canvas));
};

/**
 * `chocoBag`: plump red foil pouch about 2.0 tall, 1.3 wide, 0.62 deep at scale 1 (standing on y = 0).
 * Params: keys, pos, rot, scale, handOf/hands/offset, open (bool), milkLevel (0..1), shake [{f,v}], empty (bool).
 */
export const buildChocoBag = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), body = new THREE.Group();
  root.add(body);

  // Pillow-pouch geometry built by deforming a subdivided cylinder (seamless wrap-around UV!)
  const geo = new THREE.CylinderGeometry(0.68, 0.68, 1.88, 36, 16, true);
  geo.rotateY(-Math.PI / 2); // put UV u=0.25 ("CHOCO BALLS!" front) facing dead-on +Z!
  const posAttr = geo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < posAttr.count; i++) {
    const x = posAttr.getX(i), y = posAttr.getY(i), z = posAttr.getZ(i);
    const yn = y / 0.94; // -1..+1
    const pinch = 1 - Math.pow(Math.abs(yn), 2.4) * (p.open && yn > 0 ? 0.18 : 0.72);
    const widen = 1 + Math.pow(Math.abs(yn), 2.2) * 0.14;
    posAttr.setXYZ(i, x * 0.96 * widen, y + 1.0, z * 0.48 * Math.max(0.14, pinch));
  }
  geo.computeVertexNormals();

  const foilMat = new THREE.MeshPhysicalMaterial({
    map: chocoBagTex(),
    roughness: 0.28,
    metalness: 0.16,
    clearcoat: 0.35,
    clearcoatRoughness: 0.25,
    side: THREE.DoubleSide,
  });
  const pouch = new THREE.Mesh(geo, foilMat);
  pouch.castShadow = true;
  pouch.receiveShadow = true;
  body.add(pouch);

  // Metallic crimped bottom seal (and top seal when closed)
  const crimpMat = new THREE.MeshStandardMaterial({ color: "#b6151e", roughness: 0.26, metalness: 0.45 });
  const botCrimp = new THREE.Mesh(new THREE.BoxGeometry(1.44, 0.14, 0.11), crimpMat);
  botCrimp.position.y = 0.07;
  botCrimp.castShadow = true;
  body.add(botCrimp);

  if (!p.open) {
    const topCrimp = new THREE.Mesh(new THREE.BoxGeometry(1.44, 0.14, 0.11), crimpMat);
    topCrimp.position.y = 1.94;
    topCrimp.castShadow = true;
    body.add(topCrimp);
  } else {
    // Open silver-foil interior lip + glossy chocolate balls & optional rising milk inside!
    const innerMat = new THREE.MeshStandardMaterial({ color: "#d6dce0", roughness: 0.24, metalness: 0.65, side: THREE.BackSide });
    const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.52, 0.55, 24, 1, true), innerMat);
    inner.scale.set(1.06, 1, 0.52);
    inner.position.y = 1.66;
    body.add(inner);

    const r = rng(411);
    const bMat = chocoBallMat();
    if (!p.empty) {
      for (let i = 0; i < 18; i++) {
        const a = r() * 6.28, rad = r() * 0.44;
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.115 + r() * 0.02, 14, 12), bMat);
        b.position.set(Math.cos(a) * rad * 1.12, 1.56 + r() * 0.24, Math.sin(a) * rad * 0.46);
        body.add(b);
      }
    }
    const milkDisc = new THREE.Mesh(new THREE.CircleGeometry(0.56, 24), milkLiquidMat());
    milkDisc.rotation.x = -Math.PI / 2;
    milkDisc.scale.set(1.04, 0.48, 1);
    milkDisc.position.y = 1.58;
    body.add(milkDisc);
    body.userData.milkDisc = milkDisc;
  }

  const update = (f: number) => {
    const sc = (p.scale as number) ?? 1;
    root.scale.setScalar(sc);
    if (p.keys) {
      place(root, p.keys as PosKey[], f);
    } else if (p.pos) {
      root.position.set(...(p.pos as P3));
      const rot = (p.rot as P3) ?? [0, 0, 0];
      root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
    }
    const off = p.offsetKeys
      ? (() => {
          const [a, b, u] = span(p.offsetKeys as { f: number; pos: P3; ease?: string }[], f);
          return [
            a.pos[0] + (b.pos[0] - a.pos[0]) * u,
            a.pos[1] + (b.pos[1] - a.pos[1]) * u,
            a.pos[2] + (b.pos[2] - a.pos[2]) * u,
          ] as P3;
        })()
      : (p.offset as P3 | undefined);
    if (inHands(root, off) && p.rotKeys) {
      const [a, b, u] = span(p.rotKeys as { f: number; rot: P3; ease?: string }[], f);
      root.rotation.set(
        THREE.MathUtils.degToRad(a.rot[0] + (b.rot[0] - a.rot[0]) * u),
        THREE.MathUtils.degToRad(a.rot[1] + (b.rot[1] - a.rot[1]) * u),
        THREE.MathUtils.degToRad(a.rot[2] + (b.rot[2] - a.rot[2]) * u),
      );
    } else if (p.handOf !== undefined && p.rot && !p.rotKeys) {
      const rot = p.rot as P3;
      root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
    }
    const sh = num(p.shake as Key[] | undefined, f, 0);
    body.position.set(Math.sin(f * 2.1) * sh, Math.cos(f * 2.7) * sh * 0.65, 0);
    body.rotation.z = Math.sin(f * 2.4) * sh * 1.4;

    const md = body.userData.milkDisc as THREE.Mesh | undefined;
    if (md) {
      const ml = num(p.milkKeys as Key[] | undefined, f, p.milkLevel ?? 0);
      md.visible = ml > 0.01;
      md.position.y = 1.46 + ml * 0.34;
    }
    if (p.hideFrom !== undefined) root.visible = f < (p.hideFrom as number);
    if (p.showFrom !== undefined && f < (p.showFrom as number)) root.visible = false;
  };
  return { object: root, update };
};

/* ============================================================================
   2. CERAMIC MILK PITCHER (`milkPitcher`) + POUR STREAM
   ============================================================================ */
let PITCHER_TEX: THREE.CanvasTexture | null = null;
const pitcherTex = () => {
  if (PITCHER_TEX) return PITCHER_TEX;
  const { canvas, ctx: g } = makeCanvas(1024, 512);
  g.fillStyle = "#faf8f4";
  g.fillRect(0, 0, 1024, 512);
  // subtle ceramic sheen gradient
  const sh = g.createLinearGradient(0, 0, 0, 512);
  sh.addColorStop(0, "rgba(220,226,234,0.18)");
  sh.addColorStop(0.5, "rgba(255,255,255,0)");
  sh.addColorStop(1, "rgba(180,190,205,0.22)");
  g.fillStyle = sh;
  g.fillRect(0, 0, 1024, 512);
  // Crisp sky-blue "FRESH MILK" badge printed on BOTH sides (u = 0.25 & u = 0.75) so it's readable from any angle!
  for (const cx of [256, 768]) {
    g.fillStyle = "#2d86d6";
    g.beginPath(); g.roundRect(cx - 122, 168, 244, 172, 26); g.fill();
    g.strokeStyle = "#ffffff";
    g.lineWidth = 8;
    g.stroke();
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.font = "900 44px sans-serif";
    g.fillText("FRESH", cx, 244);
    g.font = "900 54px sans-serif";
    g.fillText("MILK", cx, 306);
  }
  const tex = toTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.offset.x = 0.25; // align "FRESH MILK" badges dead-on +Z (front) and -Z (back), leaving spout (-X) and handle (+X) clean white!
  return (PITCHER_TEX = tex);
};

/**
 * `milkPitcher`: lathe-turned glossy ceramic pitcher ~1.7 tall at scale 1 (standing on y = 0).
 * Spout points toward -X, handle sits on +X.
 * Params: keys, pos, rot, scale, handOf/hands/offset, rotKeys, pourKeys [{f,v}], pourLen, pourRadius.
 */
export const buildMilkPitcher = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();

  // Smooth ceramic vase/pitcher profile
  const pts = [
    new THREE.Vector2(0.0, 0.0),
    new THREE.Vector2(0.54, 0.0),
    new THREE.Vector2(0.60, 0.14),
    new THREE.Vector2(0.64, 0.45),
    new THREE.Vector2(0.59, 0.88),
    new THREE.Vector2(0.49, 1.24),
    new THREE.Vector2(0.47, 1.48),
    new THREE.Vector2(0.55, 1.72),
    new THREE.Vector2(0.49, 1.72),
    new THREE.Vector2(0.42, 1.46),
    new THREE.Vector2(0.42, 1.12),
    new THREE.Vector2(0.0, 1.12),
  ];
  const latheGeo = new THREE.LatheGeometry(pts, 36);
  // Subtle spout pinch on the -X side near the top rim
  const pa = latheGeo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < pa.count; i++) {
    const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i);
    if (y > 1.38 && x < -0.1) {
      const lift = (y - 1.38) / 0.34;
      const align = Math.max(0, -x / Math.max(0.001, Math.hypot(x, z)));
      const pinch = Math.pow(align, 2.2) * lift;
      pa.setXYZ(i, x - pinch * 0.24, y + pinch * 0.08, z * (1 - pinch * 0.25));
    }
  }
  latheGeo.computeVertexNormals();

  const ceramicMat = new THREE.MeshPhysicalMaterial({
    map: pitcherTex(),
    roughness: 0.16,
    metalness: 0.02,
    clearcoat: 0.8,
    clearcoatRoughness: 0.12,
  });
  const body = new THREE.Mesh(latheGeo, ceramicMat);
  body.castShadow = true;
  body.receiveShadow = true;
  root.add(body);

  // Curved ergonomic handle on +X
  const handleCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.46, 1.44, 0),
    new THREE.Vector3(0.84, 1.38, 0),
    new THREE.Vector3(0.92, 0.94, 0),
    new THREE.Vector3(0.78, 0.46, 0),
    new THREE.Vector3(0.58, 0.34, 0),
  ]);
  const handle = new THREE.Mesh(new THREE.TubeGeometry(handleCurve, 22, 0.085, 12), new THREE.MeshPhysicalMaterial({ color: "#faf8f4", roughness: 0.15, clearcoat: 0.8 }));
  handle.castShadow = true;
  root.add(handle);

  // Glossy milk level inside pitcher
  const milkTop = new THREE.Mesh(new THREE.CircleGeometry(0.44, 24), milkLiquidMat());
  milkTop.rotation.x = -Math.PI / 2;
  milkTop.position.y = 1.32;
  root.add(milkTop);

  // Optional world-space pouring milk stream (curves cleanly from spout downward!)
  const streamMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.09, 1, 14, 12), milkLiquidMat());
  streamMesh.visible = false;
  root.add(streamMesh);

  const update = (f: number) => {
    const sc = (p.scale as number) ?? 1;
    root.scale.setScalar(sc);
    if (p.keys) {
      place(root, p.keys as PosKey[], f);
    } else if (p.pos) {
      root.position.set(...(p.pos as P3));
      const rot = (p.rot as P3) ?? [0, 0, 0];
      root.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
    }
    const off = p.offsetKeys
      ? (() => {
          const [a, b, u] = span(p.offsetKeys as { f: number; pos: P3; ease?: string }[], f);
          return [
            a.pos[0] + (b.pos[0] - a.pos[0]) * u,
            a.pos[1] + (b.pos[1] - a.pos[1]) * u,
            a.pos[2] + (b.pos[2] - a.pos[2]) * u,
          ] as P3;
        })()
      : (p.offset as P3 | undefined);
    if (inHands(root, off) && p.rotKeys) {
      const [a, b, u] = span(p.rotKeys as { f: number; rot: P3; ease?: string }[], f);
      root.rotation.set(
        THREE.MathUtils.degToRad(a.rot[0] + (b.rot[0] - a.rot[0]) * u),
        THREE.MathUtils.degToRad(a.rot[1] + (b.rot[1] - a.rot[1]) * u),
        THREE.MathUtils.degToRad(a.rot[2] + (b.rot[2] - a.rot[2]) * u),
      );
    }
    const pour = num(p.pourKeys as Key[] | undefined, f, 0);
    if (pour > 0.02) {
      const len = ((p.pourLen as number) ?? 2.2) * pour;
      const rad = (p.pourRadius as number) ?? 1.0;
      streamMesh.visible = true;
      // Place in local pitcher space right off the spout (-0.74, 1.72, 0), hanging vertically in world space!
      streamMesh.position.set(-0.78, 1.72, 0);
      // Counter-rotate so the stream always pours straight DOWN in world space
      streamMesh.rotation.set(-root.rotation.x, 0, -root.rotation.z);
      streamMesh.translateY(-len * 0.5);
      streamMesh.scale.set(rad * (0.92 + 0.08 * Math.sin(f * 1.4)), Math.max(0.05, len), rad * (0.92 + 0.08 * Math.cos(f * 1.3)));
    } else {
      streamMesh.visible = false;
    }
  };
  return { object: root, update };
};

/* ============================================================================
   3. EXTREME MACRO INSIDE-BAG CLOSE-UP (`chocoBagCloseup`) for S2
   ============================================================================ */
export const buildChocoBagCloseup = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const pos = (p.pos as P3) ?? [0, 3.0, 0];
  root.position.set(...pos);

  // Giant open red-and-white snack bag rim tilted slightly toward camera
  const rimMat = new THREE.MeshPhysicalMaterial({ map: chocoBagTex(), roughness: 0.25, metalness: 0.14, clearcoat: 0.4, side: THREE.DoubleSide });
  const rimGeo = new THREE.CylinderGeometry(3.2, 2.75, 4.4, 42, 1, true);
  rimGeo.scale(1.12, 1, 0.86);
  const outerBag = new THREE.Mesh(rimGeo, rimMat);
  outerBag.position.y = -1.6;
  root.add(outerBag);

  const innerFoil = new THREE.Mesh(
    new THREE.CylinderGeometry(3.12, 2.68, 4.3, 42, 1, true),
    new THREE.MeshStandardMaterial({ color: "#eef2f5", roughness: 0.22, metalness: 0.55, side: THREE.BackSide }),
  );
  innerFoil.scale.set(1.12, 1, 0.86);
  innerFoil.position.y = -1.58;
  root.add(innerFoil);

  // Rising creamy white milk pool inside the bag
  const milkGeo = new THREE.CircleGeometry(3.05, 48);
  milkGeo.scale(1.12, 0.86, 1);
  const milkPlane = new THREE.Mesh(milkGeo, milkLiquidMat());
  milkPlane.rotation.x = -Math.PI / 2;
  root.add(milkPlane);

  // Concentric ripple rings around impact point
  const rings: THREE.Mesh[] = [];
  const ringMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.72, depthWrite: false });
  for (let i = 0; i < 3; i++) {
    const rm = new THREE.Mesh(new THREE.RingGeometry(0.18, 0.34, 32), ringMat.clone());
    rm.rotation.x = -Math.PI / 2;
    root.add(rm);
    rings.push(rm);
  }

  // Glossy white pouring milk column coming down from the top
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.32, 6.2, 20), milkLiquidMat());
  stream.position.set(0.05, 2.8, -0.15);
  root.add(stream);

  // Splash crown droplets around pour impact
  const drops: { m: THREE.Mesh; a: number; sp: number; ph: number }[] = [];
  const r = rng(555);
  const dropGeo = new THREE.SphereGeometry(0.12, 10, 8);
  const dropMat = milkLiquidMat();
  for (let i = 0; i < 18; i++) {
    const m = new THREE.Mesh(dropGeo, dropMat);
    root.add(m);
    drops.push({ m, a: (i / 18) * Math.PI * 2 + r() * 0.3, sp: 0.7 + r() * 0.9, ph: r() });
  }

  // 34 glossy dark-chocolate malt balls floating & bobbing inside the open bag!
  const balls: { m: THREE.Mesh; x: number; z: number; rad: number; ph: number }[] = [];
  const bMat = chocoBallMat();
  const bGeo = new THREE.SphereGeometry(1, 20, 16);
  for (let i = 0; i < 34; i++) {
    let x = 0, z = 0;
    for (let tries = 0; tries < 20; tries++) {
      const a = r() * 6.28, d = 0.48 + Math.sqrt(r()) * 2.15;
      x = Math.cos(a) * d * 1.06;
      z = Math.sin(a) * d * 0.78;
      if (balls.every((o) => Math.hypot(o.x - x, o.z - z) > 0.78)) break;
    }
    const rad = 0.36 + r() * 0.07;
    const m = new THREE.Mesh(bGeo, bMat);
    m.scale.setScalar(rad);
    m.castShadow = true;
    root.add(m);
    balls.push({ m, x, z, rad, ph: r() * 6.28 });
  }

  const update = (f: number) => {
    const rise = Math.min(1, f / 24);
    const my = -0.65 + rise * 0.55;
    milkPlane.position.y = my;
    stream.scale.set(0.95 + 0.08 * Math.sin(f * 1.7), 1, 0.95 + 0.08 * Math.cos(f * 1.5));
    rings.forEach((rm, i) => {
      const cyc = ((f * 0.09 + i / 3) % 1);
      rm.position.set(0.05, my + 0.03, -0.15);
      rm.scale.setScalar(0.5 + cyc * 4.2);
      (rm.material as THREE.MeshBasicMaterial).opacity = (1 - cyc) * 0.65;
    });
    drops.forEach((d) => {
      const cyc = ((f * 0.12 + d.ph) % 1);
      const dist = 0.25 + cyc * 1.15 * d.sp;
      const h = (cyc - cyc * cyc) * 3.4 * d.sp;
      d.m.position.set(0.05 + Math.cos(d.a) * dist, my + 0.05 + h, -0.15 + Math.sin(d.a) * dist);
      d.m.scale.setScalar(Math.max(0.25, 1.15 - cyc * 0.7));
    });
    balls.forEach((b) => {
      const dist = Math.hypot(b.x - 0.05, b.z + 0.15);
      const push = Math.max(0, 1 - dist / 2.2) * 0.18 * Math.sin(f * 0.45 + b.ph);
      const bob = Math.sin(f * 0.32 + b.ph) * 0.08;
      b.m.position.set(b.x + (b.x / Math.max(0.5, dist)) * push, my + b.rad * 0.28 + bob, b.z + (b.z / Math.max(0.5, dist)) * push);
    });
  };
  return { object: root, update };
};

/* ============================================================================
   4. PINK FROSTED SPRINKLED DONUT FLOATIE (`donutFloat`)
   ============================================================================ */
export const buildDonutFloat = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const R = 1.55, tube = 0.56;

  // Warm toasted-dough inflatable vinyl torus
  const doughMat = new THREE.MeshPhysicalMaterial({
    color: "#e6b475",
    roughness: 0.26,
    metalness: 0.02,
    clearcoat: 0.45,
    clearcoatRoughness: 0.22,
  });
  const baseRing = new THREE.Mesh(new THREE.TorusGeometry(R, tube, 26, 60), doughMat);
  baseRing.rotation.x = Math.PI / 2;
  baseRing.castShadow = true;
  baseRing.receiveShadow = true;
  root.add(baseRing);

  // Glossy strawberry pink wavy icing cap (rotated -PI/2 so +Z crown sits cleanly on TOP +Y!)
  const icingGeo = new THREE.TorusGeometry(R, tube * 1.045, 28, 64);
  const ip = icingGeo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < ip.count; i++) {
    const x = ip.getX(i), y = ip.getY(i), z = ip.getZ(i);
    const theta = Math.atan2(y, x);
    const wave = Math.sin(theta * 10) * 0.11 + Math.cos(theta * 6 + 0.8) * 0.06;
    if (z < wave) {
      const rNow = Math.hypot(x, y);
      const rNorm = rNow > 0.001 ? rNow : 1;
      const pull = (wave - z) * 0.18;
      ip.setXYZ(i, x * (1 - (pull / rNorm) * 0.3), y * (1 - (pull / rNorm) * 0.3), wave);
    }
  }
  icingGeo.computeVertexNormals();
  const icingMat = new THREE.MeshPhysicalMaterial({
    color: "#ff6fb0",
    roughness: 0.16,
    metalness: 0.02,
    clearcoat: 0.85,
    clearcoatRoughness: 0.12,
  });
  const icing = new THREE.Mesh(icingGeo, icingMat);
  icing.rotation.x = -Math.PI / 2;
  icing.castShadow = true;
  icing.receiveShadow = true;
  root.add(icing);

  // 84 colourful 3D capsule sprinkles seated cleanly on top of the strawberry icing
  const r = rng(707);
  const sprColors = ["#ffe54c", "#4ce0ff", "#ffffff", "#72f09c", "#ff5c5c", "#c68cff", "#ffa447"];
  const sprGeo = new THREE.CapsuleGeometry(0.055, 0.18, 4, 8);
  const sprMesh = new THREE.InstancedMesh(sprGeo, new THREE.MeshStandardMaterial({ roughness: 0.25 }), 84);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eul = new THREE.Euler();
  for (let i = 0; i < 84; i++) {
    const a = (i / 84) * Math.PI * 2 + (r() - 0.5) * 0.09;
    const phi = (r() - 0.5) * 1.45; // angle over top crown of tube
    const rr = R + Math.sin(phi) * (tube * 1.03);
    const yy = Math.cos(phi) * (tube * 1.03) + 0.02;
    eul.set(Math.PI / 2 + (r() - 0.5) * 0.5, r() * Math.PI * 2, phi * 0.55);
    q.setFromEuler(eul);
    m4.compose(new THREE.Vector3(Math.cos(a) * rr, yy, Math.sin(a) * rr), q, new THREE.Vector3(1, 1, 1));
    sprMesh.setMatrixAt(i, m4);
    sprMesh.setColorAt(i, new THREE.Color(sprColors[i % sprColors.length]));
  }
  root.add(sprMesh);

  // Cute white vinyl inflation valve on inner rim
  const valve = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.12, 10), new THREE.MeshStandardMaterial({ color: "#f6f6f6", roughness: 0.3 }));
  valve.position.set(R - tube * 0.85, tube * 0.45, 0);
  valve.rotation.z = 0.65;
  root.add(valve);

  const tmpPos = new THREE.Vector3(), tmpQuat = new THREE.Quaternion(), tmpScl = new THREE.Vector3();
  const update = (f: number) => {
    const sc = (p.scale as number) ?? 1;
    root.scale.setScalar(sc);
    const body = root.userData.body as { chest: THREE.Matrix4 } | undefined;
    if (body?.chest) {
      body.chest.decompose(tmpPos, tmpQuat, tmpScl);
      const off = (p.offset as P3) ?? [0, -0.78, 0];
      root.position.set(tmpPos.x + off[0], tmpPos.y + off[1], tmpPos.z + off[2]);
      const bob = (p.bob as number) ?? 0;
      if (bob) {
        root.rotation.set(Math.sin(f * 0.16) * bob, 0, Math.cos(f * 0.13) * bob);
      } else {
        root.rotation.set(0, 0, 0);
      }
    } else if (p.keys) {
      place(root, p.keys as PosKey[], f);
    } else if (p.pos) {
      root.position.set(...(p.pos as P3));
    }
  };
  return { object: root, update };
};

/* ============================================================================
   5. CHOCO-MILK POOL FILL, 320 FLOATING BALLS & 3D SPLASHES (`chocoPoolFill`)
   ============================================================================ */
type SplashSpec = { at: number; pos: P3; scale?: number; milky?: number; dur?: number };

export const buildChocoPoolFill = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group();
  const { hw, hd, surfaceY } = POOL;

  // Dynamic water -> creamy milk surface shader
  const waterMat = new THREE.ShaderMaterial({
    transparent: true,
    uniforms: {
      uT: { value: 0 },
      uMilk: { value: 0 },
      uOrigin: { value: new THREE.Vector2(4.2, 0.0) },
      uWaveAmp: { value: 0.08 },
    },
    vertexShader: /* glsl */ `
      uniform float uT, uWaveAmp;
      varying vec2 vUv; varying vec2 vWorld; varying float vH;
      void main() {
        vUv = uv;
        vec3 q = position;
        float w = sin(q.x * 1.15 + uT * 2.8) * cos(q.y * 1.35 - uT * 2.1) * uWaveAmp
                + sin(q.x * 2.4 - uT * 3.6 + q.y * 1.6) * uWaveAmp * 0.45;
        q.z += w;
        vH = w;
        vec4 wp = modelMatrix * vec4(q, 1.0);
        vWorld = wp.xz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: /* glsl */ `
      uniform float uT, uMilk; uniform vec2 uOrigin;
      varying vec2 vUv; varying vec2 vWorld; varying float vH;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
      }
      void main() {
        // Crystal-clear sunlit turquoise pool water with caustic shimmer
        float c1 = noise(vWorld * 0.85 + vec2(uT * 0.45, -uT * 0.35));
        float c2 = noise(vWorld * 1.4 - vec2(uT * 0.35, uT * 0.5));
        float caust = smoothstep(0.55, 0.88, c1 * 0.55 + c2 * 0.45);
        vec3 waterCol = mix(vec3(0.22, 0.74, 0.88), vec3(0.55, 0.92, 0.98), caust) + vH * 0.4;

        // Expanding creamy milk plume spreading from the pitcher dump point!
        float dist = length(vWorld - uOrigin) / 14.5;
        float swirl = noise(vWorld * 0.6 + vec2(uT * 0.6, uT * 0.3)) * 0.22;
        float mask = smoothstep(dist + swirl - 0.14, dist + swirl + 0.08, uMilk * 1.38);
        if (uMilk >= 0.99) mask = 1.0;
        if (uMilk <= 0.001) mask = 0.0;

        vec3 milkCol = mix(vec3(0.95, 0.93, 0.88), vec3(1.0, 0.99, 0.96), 0.5 + vH * 4.5 + caust * 0.22);
        vec3 col = mix(waterCol, milkCol, mask);
        float alpha = mix(0.68, 0.985, mask);
        gl_FragColor = vec4(col, alpha);
      }`,
  });
  const waterMesh = new THREE.Mesh(new THREE.PlaneGeometry(hw * 2 - 0.06, hd * 2 - 0.06, 48, 32), waterMat);
  waterMesh.rotation.x = -Math.PI / 2;
  waterMesh.position.y = surfaceY;
  waterMesh.receiveShadow = true;
  root.add(waterMesh);

  // 340 glossy 3D chocolate malt balls floating across the pool
  const N_BALLS = 340;
  const r = rng(seed + 811);
  const bGeo = new THREE.SphereGeometry(0.32, 16, 12);
  const bMesh = new THREE.InstancedMesh(bGeo, chocoBallMat(), N_BALLS);
  bMesh.castShadow = true;
  bMesh.receiveShadow = true;
  root.add(bMesh);

  type BallInfo = { x: number; z: number; sx: number; sz: number; rad: number; ph: number; ord: number };
  const balls: BallInfo[] = [];
  const clear = (p.clearCenter as [number, number, number] | undefined); // [cx, cz, radius] around Brian's donut!
  for (let i = 0; i < N_BALLS; i++) {
    let x = 0, z = 0;
    for (let tries = 0; tries < 24; tries++) {
      x = -hw + 0.55 + r() * (hw * 2 - 1.1);
      z = -hd + 0.55 + r() * (hd * 2 - 1.1);
      if (clear && Math.hypot(x - clear[0], z - clear[1]) < clear[2]) continue;
      if (balls.every((o) => Math.hypot(o.x - x, o.z - z) > 0.46)) break;
    }
    // Start point near the giant red bag mouth on the left (-3.2, 0.1) so they spill naturally outward!
    const sx = -3.4 + (r() - 0.5) * 1.4;
    const sz = (r() - 0.5) * 1.8;
    const ord = (x + hw) / (hw * 2) * 0.72 + r() * 0.28; // left balls appear first, right balls later
    balls.push({ x, z, sx, sz, rad: 0.85 + r() * 0.38, ph: r() * 6.28, ord });
  }

  // 3D sculpted splash droplets & ruffled foam crown bursts (delicate liquid droplets that frame the action cleanly!)
  const splashes = (p.splashes as SplashSpec[] | undefined) ?? [];
  const dropGeo = new THREE.SphereGeometry(0.085, 10, 8);
  const crownBaseGeo = new THREE.CylinderGeometry(1.95, 1.32, 1.15, 36, 4, true);
  const cp = crownBaseGeo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < cp.count; i++) {
    const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i);
    if (y > 0.1) {
      const ang = Math.atan2(z, x);
      const tips = Math.pow(0.5 + 0.5 * Math.sin(ang * 11), 2) * 0.45 + Math.sin(ang * 7 + 1.2) * 0.18;
      cp.setXYZ(i, x * (1 + tips * 0.16), y + tips, z * (1 + tips * 0.16));
    }
  }
  crownBaseGeo.computeVertexNormals();

  const splashSystems = splashes.map((sp, si) => {
    const g = new THREE.Group();
    g.position.set(...sp.pos);
    root.add(g);
    const sr = rng(seed + 900 + si * 37);
    const col = sp.milky ? "#fcfaf3" : "#d8f6ff";
    const mat = new THREE.MeshPhysicalMaterial({
      color: col,
      roughness: 0.16,
      clearcoat: 0.65,
      emissive: sp.milky ? "#d4d2c8" : "#70d0e8",
      emissiveIntensity: 0.24,
    });
    const drops: { m: THREE.Mesh; a: number; r0: number; vx: number; vy: number; vz: number; sc: number }[] = [];
    const count = 96;
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + (sr() - 0.5) * 0.22;
      const r0 = 1.05 + sr() * 0.65;
      const spd = 0.08 + sr() * 0.18;
      const vy = 0.18 + sr() * 0.34;
      const m = new THREE.Mesh(dropGeo, mat);
      m.castShadow = false;
      g.add(m);
      drops.push({ m, a, r0, vx: Math.cos(a) * spd, vy, vz: Math.sin(a) * spd, sc: 0.45 + sr() * 0.85 });
    }
    const crown = new THREE.Mesh(
      crownBaseGeo,
      new THREE.MeshPhysicalMaterial({
        color: col,
        emissive: sp.milky ? "#f0ede4" : "#88dcf2",
        emissiveIntensity: sp.milky ? 0.45 : 0.25,
        roughness: 0.14,
        transparent: true,
        opacity: 0.85,
        side: THREE.DoubleSide,
      }),
    );
    g.add(crown);
    return { g, sp, drops, crown };
  });

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), scl = new THREE.Vector3(), posV = new THREE.Vector3();
  const update = (f: number) => {
    const milk = num(p.milkKeys as Key[] | undefined, f, (p.milk as number) ?? 0);
    const level = num(p.levelKeys as Key[] | undefined, f, (p.level as number) ?? 1);
    const bFrac = num(p.ballsKeys as Key[] | undefined, f, (p.balls as number) ?? 0);
    const floorY = -POOL.depth + 0.06; // -3.14 (just above dry tiled pool bottom)
    const curY = floorY + level * (surfaceY - floorY);

    waterMesh.visible = level > 0.01;
    waterMesh.position.y = curY;
    waterMat.uniforms.uT.value = f / 30;
    waterMat.uniforms.uMilk.value = milk;
    waterMat.uniforms.uWaveAmp.value = 0.06 + (splashes.some((s) => f >= s.at && f < s.at + 26) ? 0.14 : 0);

    for (let i = 0; i < N_BALLS; i++) {
      const b = balls[i];
      if (bFrac <= 0.001 || b.ord > bFrac * 1.06) {
        posV.set(0, -40, 0);
        scl.setScalar(0.001);
      } else {
        const u = Math.min(1, Math.max(0, (bFrac * 1.06 - b.ord) / 0.22));
        const eu = ease("easeOutCubic", u);
        const bx = b.sx + (b.x - b.sx) * eu;
        const bz = b.sz + (b.z - b.sz) * eu;
        // On empty dry floor, balls settle with a tiny tumble bounce; once milk rises they bob gently on top!
        const dryBounce = level <= 0.05 ? Math.abs(Math.sin(u * Math.PI * 2.5)) * (1 - u) * 0.9 : 0;
        const bob = level > 0.05 ? Math.sin(f * 0.22 + b.ph) * 0.065 : 0;
        const ballBaseY = level > 0.05 ? curY + 0.1 : floorY + 0.28 * b.rad;
        posV.set(bx, ballBaseY + bob + dryBounce, bz);
        scl.setScalar(b.rad * (0.2 + 0.8 * eu));
      }
      m4.compose(posV, q, scl);
      bMesh.setMatrixAt(i, m4);
    }
    bMesh.instanceMatrix.needsUpdate = true;

    for (const sys of splashSystems) {
      const dt = f - sys.sp.at;
      const dur = sys.sp.dur ?? 26;
      if (dt < 0 || dt > dur) {
        sys.g.visible = false;
        continue;
      }
      sys.g.visible = true;
      const s = sys.sp.scale ?? 1.0;
      const u = dt / dur;
      // Expanding & fading liquid crown
      const crownH = Math.sin(Math.min(1, u * 1.65) * Math.PI);
      sys.crown.visible = crownH > 0.04;
      sys.crown.scale.set((0.45 + u * 1.55) * s, Math.max(0.08, crownH * 1.45 * s), (0.45 + u * 1.55) * s);
      sys.crown.position.y = crownH * 0.55 * s;
      (sys.crown.material as THREE.MeshPhysicalMaterial).opacity = Math.max(0, (1 - u * 1.2) * 0.78);

      // Ballistic 3D droplets arcing cleanly around the splash ring
      for (const d of sys.drops) {
        const py = d.vy * dt * s - 0.017 * dt * dt * s;
        if (py < -0.35) {
          d.m.visible = false;
        } else {
          d.m.visible = true;
          d.m.position.set(Math.cos(d.a) * d.r0 * s + d.vx * dt * s * 1.15, py, Math.sin(d.a) * d.r0 * s + d.vz * dt * s * 1.15);
          const ds = Math.max(0.18, d.sc * (0.75 + 0.25 * s) * (1 - u * 0.65));
          const vyNow = d.vy - 0.034 * dt;
          d.m.scale.set(ds * 0.82, ds * (1 + Math.min(0.75, Math.abs(vyNow) * 1.5)), ds * 0.82);
        }
      }
    }
  };
  return { object: root, update };
};

/* ============================================================================
   6. SINGLE HELD CHOCOLATE BALL (`chocoBallSingle`) for S7 snack bite
   ============================================================================ */
export const buildChocoBallSingle = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.26, 20, 16), chocoBallMat());
  ball.castShadow = true;
  root.add(ball);
  const update = (f: number) => {
    const show = f >= ((p.showFrom as number) ?? 0) && f < ((p.hideFrom as number) ?? 1e9);
    root.visible = show;
    if (!show) return;
    root.scale.setScalar((p.scale as number) ?? 1);
    inHands(root, (p.offset as P3) ?? [0, 0.05, 0.14]);
  };
  return { object: root, update };
};
