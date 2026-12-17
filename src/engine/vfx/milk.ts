// funny-milk-bag: everything made of milk (the squeezable `milkBag`, the `milkBurst` and `milkJet`, the `milkFlood`
// and the `milkFace` coating) plus the `toyTrumpet`, the `bigCookie` and the chairs that float away (`floatChairs`).
// Pure functions of the frame. Keys are [{f,v}] or [{f,pos}].
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { faceShell, HEAD } from "../avatar/detailed/face";
import { makeChair, makeTable } from "../sets/snackBar";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };
type PosKey = { f: number; pos: P3; rot?: P3; ease?: string };
/** held things (handOf): sit between the hands the shot reports, plus `offset` */
const inHands = (o: THREE.Object3D, offset: P3 | undefined) => {
  const hands = o.userData.hands as THREE.Vector3[] | undefined;
  if (!hands?.length) return;
  o.position.set(0, 0, 0); for (const h of hands) o.position.add(h); o.position.divideScalar(hands.length);
  if (offset) o.position.add(new THREE.Vector3(...offset));
};

const span = <T extends { f: number; ease?: string }>(keys: T[], f: number): [T, T, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};
const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return a.v + (b.v - a.v) * u; };
const place = (o: THREE.Object3D, keys: PosKey[] | undefined, f: number) => {
  if (!keys?.length) return;
  const [a, b, u] = span(keys, f), r0 = a.rot ?? [0, 0, 0], r1 = b.rot ?? r0, mix = (x: number, y: number) => x + (y - x) * u;
  o.position.set(mix(a.pos[0], b.pos[0]), mix(a.pos[1], b.pos[1]), mix(a.pos[2], b.pos[2]));
  o.rotation.set(...([0, 1, 2].map((n) => THREE.MathUtils.degToRad(mix(r0[n], r1[n]))) as P3));
};

const milkMat = (opacity = 1) => new THREE.MeshStandardMaterial({ color: "#fdfbf4", roughness: 0.16, metalness: 0.02, emissive: "#b9bccb", emissiveIntensity: 0.42, transparent: opacity < 1, opacity });
const UP = new THREE.Vector3(0, 1, 0);

/* ---------------------------------------------------------------- the bag of milk */
const cowPrint = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 512), r = rng(631);
  g.fillStyle = "#fbf7f4"; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 30; i++) {
    const x = r() * 1024, y = 40 + r() * 400, s = 30 + r() * 62;
    g.fillStyle = "#f08ab0";
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + (r() - 0.5) * s, y + (r() - 0.5) * s * 0.8, s * (0.25 + r() * 0.4), s * (0.2 + r() * 0.3), r() * 3, 0, 7); g.fill(); }
  }
  // the label: a cow's face and the word MILK, facing the camera (u = 0.25), high enough to stay above the fingers
  g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(134, 92, 244, 232, 70); g.fill();
  g.strokeStyle = "#e0588a"; g.lineWidth = 8; g.stroke();
  g.fillStyle = "#2a2030"; g.beginPath(); g.ellipse(208, 148, 44, 40, -0.5, 0, 7); g.fill();   // the black patch round one eye
  for (const x of [214, 298]) { g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(x, 152, 17, 21, 0, 0, 7); g.fill(); g.fillStyle = "#14101a"; g.beginPath(); g.ellipse(x, 156, 11, 15, 0, 0, 7); g.fill(); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(x + 4, 149, 4, 0, 7); g.fill(); }
  g.fillStyle = "#f6a9c0"; g.beginPath(); g.ellipse(256, 216, 78, 40, 0, 0, 7); g.fill();
  g.fillStyle = "#8a3a58"; for (const x of [228, 284]) { g.beginPath(); g.ellipse(x, 208, 8, 12, 0, 0, 7); g.fill(); }
  g.strokeStyle = "#8a3a58"; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.arc(256, 224, 24, 0.5, 2.64); g.stroke();
  g.fillStyle = "#2a5ab8"; g.textAlign = "center"; g.font = "bold 60px sans-serif"; g.fillText("MILK", 256, 310);
  return toTexture(canvas);
};

/**
 * `milkBag`: a soft pouch about 1.6 tall standing on y = -0.55, two little pointed ears on top and a pinched tail.
 * keys (pos/rot), squeeze [{f,v}] 0..1 (the middle is pinched in and the top bulges), swell [{f,v}] size of the top,
 * shake [{f,v}] studs of jitter, until (frame it bursts and becomes a limp empty skin), scale.
 */
export const buildMilkBag = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const geo = new THREE.SphereGeometry(1, 64, 48), base = (geo.getAttribute("position").array as Float32Array).slice();
  const skin = new THREE.MeshStandardMaterial({ map: cowPrint(), roughness: 0.28, emissive: "#3a3238", emissiveIntensity: 0.55 });
  const bag = new THREE.Mesh(geo, skin); bag.castShadow = true; body.add(bag);
  const soft = (c: string, glow: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.35, emissive: glow, emissiveIntensity: 0.45 });
  const ears = [-1, 1].map((s) => { // a floppy cow ear with a pink inside, and a little horn above it
    const e = new THREE.Group(), horn = new THREE.Group();
    const out = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), soft("#2e2630", "#100a12")); out.scale.set(1.25, 0.62, 0.45); e.add(out);
    const pink = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 10), soft("#f7a8c4", "#5a2038")); pink.scale.set(1.25, 0.55, 0.35); pink.position.set(s * 0.02, 0, 0.07); e.add(pink);
    const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 0.14, 6, 14), soft("#f4d890", "#4a3608")); horn.add(h);
    e.children.forEach((m) => (m.castShadow = true)); h.castShadow = true;
    body.add(e, horn); return { e, horn, s };
  });
  const tail = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.4, 18), skin.clone()); tail.position.y = -0.68; body.add(tail);
  const update = (f: number) => {
    place(root, p.keys as PosKey[] | undefined, f);
    inHands(root, p.offset as P3 | undefined);
    root.scale.setScalar((p.scale as number) ?? 1);
    const burst = f >= ((p.until as number) ?? 1e9);
    const sq = num(p.squeeze as Key[], f, 0), sw = num(p.swell as Key[], f, 1), sh = num(p.shake as Key[], f, 0);
    body.position.set(Math.sin(f * 2.3) * sh, Math.sin(f * 3.1) * sh * 0.6, Math.cos(f * 2.7) * sh);
    const pos = geo.getAttribute("position") as THREE.BufferAttribute, top = 1 + sq * 0.35;
    for (let i = 0; i < pos.count; i++) {
      const x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2];
      const up = Math.max(0, (y + 0.15) / 1.15);                      // 0 at the grip, 1 at the crown
      const pinch = 1 - sq * 0.45 * Math.exp(-((y + 0.3) ** 2) * 6);  // where the fingers press
      const grow = 1 + (sw - 1) * Math.min(1, up * 1.8 + 0.15);
      const wob = 1 + (sw - 1) * 0.07 * Math.sin(x * 6 + f * 0.9) * Math.sin(z * 5 - f * 0.7) + sh * Math.sin(y * 7 + f * 1.7) * 0.6;
      const limp = burst ? 0.55 + 0.2 * Math.sin(x * 9 + z * 7) : 1;
      pos.setXYZ(i, x * 0.46 * pinch * grow * (1 + up * sq * 0.3) * wob * limp,
        y * 0.68 * (burst ? 0.42 : y > 0 ? top * (1 + (grow - 1) * 0.75) : 1) - (burst ? 0.2 : 0),
        z * 0.4 * pinch * grow * (1 + up * sq * 0.3) * wob * limp);
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
    const grow = 1 + (sw - 1) * 1;
    ears.forEach(({ e, horn, s }) => {
      e.visible = horn.visible = !burst;
      const up = 0.68 * top * (1 + (grow - 1) * 0.72);
      e.position.set(s * 0.46 * grow, up * 0.6, 0.02);
      e.rotation.z = s * (0.18 + sq * 0.45 + Math.sin(f * 1.3) * sh * 2);
      horn.position.set(s * 0.19 * grow, up * 0.97, 0);
      horn.rotation.z = -s * (0.45 - sq * 0.2);
      e.scale.setScalar(1 + sq * 0.2); horn.scale.setScalar(1 + sq * 0.2);
    });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- burst */
/**
 * `milkBurst`: the pop. Drops and blobs fly from `pos` mostly toward `dir`, from frame `at`; a splat ring opens.
 * size, count, spread (0..1 how wide the cone is).
 */
export const buildMilkBurst = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), at = (p.at as number) ?? 0, size = (p.size as number) ?? 1, N = (p.count as number) ?? 260, spread = (p.spread as number) ?? 0.8;
  root.position.set(...((p.pos ?? [0, 0, 0]) as P3));
  const dir = new THREE.Vector3(...((p.dir ?? [0, 0.35, -1]) as P3)).normalize();
  const drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), milkMat(), N);
  drops.frustumCulled = false; drops.castShadow = true; root.add(drops);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), V = new THREE.Vector3(), S = new THREE.Vector3(), W = new THREE.Vector3();
  // tongues: tapered streaks with a round head, the crown of the splash
  const TONGUES = 22, mat = milkMat();
  const tongue = new THREE.LatheGeometry([[0, 0], [0.55, 0.08], [0.24, 0.36], [0.1, 0.66], [0.13, 0.86], [0.08, 0.97], [0, 1]].map(([x, y]) => new THREE.Vector2(x, y)), 16);
  const tongues = Array.from({ length: TONGUES }, () => { const m = new THREE.Mesh(tongue, mat); m.frustumCulled = false; root.add(m); return m; });
  // two ragged crowns, one inside the other: a thin sheet with long fingers and a bead on each tip
  const US = 96, VS = 12;
  const crowns = [0, 1].map((n) => {
    const g = new THREE.PlaneGeometry(1, 1, US, VS), skin = milkMat(); skin.side = THREE.DoubleSide; skin.emissiveIntensity = 0.4; skin.roughness = 0.3;
    const sheet = new THREE.Mesh(g, skin);
    sheet.frustumCulled = false; sheet.quaternion.setFromUnitVectors(UP, dir); root.add(sheet);
    const beads = Array.from({ length: 11 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), mat); sheet.add(m); return m; });
    return { g, sheet, beads, n };
  });
  const tall = (u: number, n: number) => {
    const k = u * 11 + n * 0.5, i = ((Math.floor(k) % 11) + 11) % 11, finger = Math.pow(Math.max(0, Math.sin((k - Math.floor(k)) * Math.PI)), 5);
    return 0.45 + 0.18 * Math.sin(u * 31 + n) + finger * (0.5 + hash01(i * 7 + n, seed + 11) * 1.3);
  };
  const update = (f: number) => {
    const t = (f - at) / 30;
    tongues.forEach((m, i) => {
      const h = (k: number) => hash01(i * 23 + k, seed + 5);
      W.set(h(0) - 0.5, h(1) - 0.5, h(2) - 0.5).normalize();
      V.copy(dir).multiplyScalar(0.55).addScaledVector(W, spread); V.y += 0.25; V.normalize();
      const u = Math.min(1, t / 0.22), len = (0.3 + h(3) ** 2 * 1.5) * size * ease("easeOutCubic", Math.max(0, u)), thin = Math.max(0, 1 - Math.max(0, t - 0.25) / 0.4);
      m.visible = p.crown !== false && t > 0 && thin > 0;   // a zero-length tongue has broken normals: the whole frame goes black
      m.position.copy(V).multiplyScalar(Math.max(0, t - 0.2) * 5 * size); m.position.y -= 7 * Math.max(0, t - 0.2) ** 2;
      m.quaternion.setFromUnitVectors(UP, V);
      const w = (0.4 + h(4) * 0.6) * size * thin;
      m.scale.set(w, len, w * (0.35 + h(6) * 0.4));
      m.rotateY(h(7) * 6.28);
      m.rotateX((h(8) - 0.5) * 0.5 * Math.min(1, t * 4));
    });
    crowns.forEach(({ g, sheet, beads, n }) => {
      sheet.visible = p.crown !== false && t >= 0 && t < 0.27;
      if (!sheet.visible) return;
      const grow = ease("easeOutCubic", Math.min(1, t / 0.2)), gone = Math.max(0, (t - 0.09) / 0.18), R = (n ? 0.45 : 0.8) * size, H = (n ? 1.25 : 0.85) * size;
      const radius = (v: number) => (0.14 + 0.95 * Math.pow(v, 0.7)) * R * (0.3 + 0.7 * grow) * (1 + gone * 0.5);
      const pos = g.getAttribute("position") as THREE.BufferAttribute;
      for (let j = 0; j <= VS; j++) for (let i = 0; i <= US; i++) {
        const u = i / US, v = j / VS, a = u * Math.PI * 2, low = gone * gone;   // the sheet breaks from the root up
        const vv = low + v * (1 - low), y = vv * tall(u % 1, n) * H * grow - 2.5 * gone * gone * size;
        const r = radius(vv) * (1 + 0.07 * Math.sin(a * 7 + vv * 9));
        pos.setXYZ(j * (US + 1) + i, Math.cos(a) * r, y, Math.sin(a) * r);
      }
      pos.needsUpdate = true; g.computeVertexNormals();
      beads.forEach((b, i) => {
        const u = ((i + 0.5 - n * 0.5) / 11 + 1) % 1, a = u * Math.PI * 2, r = radius(1) * 1.04;
        b.position.set(Math.cos(a) * r, tall(u, n) * H * grow - 1.2 * gone * gone * size, Math.sin(a) * r);
        b.scale.setScalar(0.085 * size * (1 - gone * 0.6));
      });
    });
    root.visible = t >= 0 && t < 1.4;
    if (!root.visible) return;
    for (let i = 0; i < N; i++) {
      const h = (k: number) => hash01(i * 11 + k, seed);
      W.set(h(0) - 0.5, h(1) - 0.5, h(2) - 0.5).normalize();
      const speed = (3 + h(3) * 9) * size;
      V.copy(dir).multiplyScalar(1 - spread * 0.6).addScaledVector(W, spread).normalize().multiplyScalar(speed);
      const drag = (1 - Math.exp(-2.2 * t)) / 2.2;
      P.copy(V).multiplyScalar(drag); P.y -= 9 * t * t;
      const big = h(4) < 0.1 ? 1.8 : 1;
      const s = (0.022 + h(5) * 0.06) * big * size * Math.min(1, t * 20) * Math.max(0, 1 - Math.max(0, t - 0.9) * 2);
      V.multiplyScalar(Math.exp(-2.2 * t)); V.y -= 18 * t;
      Q.setFromUnitVectors(UP, W.copy(V).normalize()); S.set(s, s * (1.1 + V.length() * 0.13), s);
      drops.setMatrixAt(i, M.compose(P, Q, S));
    }
    drops.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- jet */
/**
 * `milkJet`: a thick wobbling stream from `pos` up to `to`, growing from frame `at` (8 frames to reach the end), with
 * drops thrown off it and a crown where it hits. keys (pos of the root, to follow the bag), width.
 */
export const buildMilkJet = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), at = (p.at as number) ?? 0, width = (p.width as number) ?? 0.34, from = (p.pos ?? [0, 0, 0]) as P3;
  const to = new THREE.Vector3(...((p.to ?? [0, 14, 0]) as P3));
  const mat = milkMat(), SEG = 70, RAD = 14, N = 240;
  const tube = new THREE.Mesh(new THREE.BufferGeometry(), mat); tube.frustumCulled = false; tube.castShadow = true; root.add(tube);
  const cap = new THREE.Group(); root.add(cap);   // the puddle that spreads where the jet hits
  for (let i = 0; i < 26; i++) { const a = i * 2.4, d = Math.sqrt(i / 26) * 2.6, m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), mat); m.position.set(Math.cos(a) * d, -hash01(i, seed) * 0.25, Math.sin(a) * d); m.scale.set(0.75, 0.22 + hash01(i, 7) * 0.3, 0.75); cap.add(m); }
  const drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), mat, N); drops.frustumCulled = false; root.add(drops);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), V = new THREE.Vector3();
  const index: number[] = [];
  for (let i = 0; i < SEG; i++) for (let j = 0; j < RAD; j++) { const a = i * (RAD + 1) + j, b = a + RAD + 1; index.push(a, a + 1, b, b, a + 1, b + 1); }
  const update = (f: number) => {
    place(root, p.keys as PosKey[] | undefined, f);
    if (!p.keys) root.position.set(...from);
    inHands(root, p.offset as P3 | undefined);
    const t = f - at;
    root.visible = t >= 0 && f < ((p.until as number) ?? 1e9);
    if (!root.visible) return;
    const toKeys = p.toKeys as PosKey[] | undefined;   // a loose hose: the far end whips about
    if (toKeys) { const [a, b, u] = span(toKeys, f); to.set(...a.pos).lerp(new THREE.Vector3(...b.pos), u); }
    const reach = ease("easeOutCubic", Math.min(1, t / 8)), end = to.clone().sub(root.position);
    const side = new THREE.Vector3(1, 0, 0), depth = new THREE.Vector3(0, 0, 1);
    const point = (u: number, out: THREE.Vector3) => {
      const k = u * reach, wig = Math.sin(k * 11 - f * 0.55) * 0.42 * k, wag = Math.cos(k * 8 - f * 0.43) * 0.3 * k;
      return out.copy(end).multiplyScalar(k).addScaledVector(side, wig).addScaledVector(depth, wag);
    };
    const pos: number[] = [], nrm: number[] = [];
    const c = new THREE.Vector3(), d = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), n = new THREE.Vector3();
    for (let i = 0; i <= SEG; i++) {
      const u = i / SEG; point(u, c); point(Math.min(1, u + 0.01), d); d.sub(point(Math.max(0, u - 0.01), a)).normalize();
      a.crossVectors(d, depth).normalize(); b.crossVectors(d, a).normalize();
      const r = width * (0.55 + u * 0.9) * (1 + 0.06 * Math.sin(u * 14 - f * 0.9) + 0.02 * Math.sin(u * 31 - f * 1.3)) * (i === 0 ? 0.3 : 1) * (i === SEG ? 0.05 : 1);
      for (let j = 0; j <= RAD; j++) {
        const th = (j / RAD) * Math.PI * 2;
        n.copy(a).multiplyScalar(Math.cos(th)).addScaledVector(b, Math.sin(th));
        pos.push(c.x + n.x * r, c.y + n.y * r, c.z + n.z * r); nrm.push(n.x, n.y, n.z);
      }
    }
    cap.position.copy(end); cap.scale.setScalar(Math.max(0.001, ease("easeOutCubic", Math.min(1, Math.max(0, (t - 7) / 14)))));
    tube.geometry.dispose();
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3)); g.setIndex(index);
    tube.geometry = g;
    for (let i = 0; i < N; i++) {
      const h = (k: number) => hash01(i * 13 + k, seed), crown = i < 150;
      const life = 16 + h(0) * 14, age = (t + h(1) * life) % life, sec = age / 30, born = t - age;
      const u = crown ? 1 : h(2);
      point(u, P);
      const ang = h(3) * 6.283, out = (crown ? 3 + h(4) * 6 : 0.6 + h(4) * 1.6);
      P.x += Math.cos(ang) * out * sec; P.z += Math.sin(ang) * out * sec;
      P.y += (crown ? 1 + h(5) * 3 : 2 + h(5) * 3) * sec - 11 * sec * sec;
      const s = born < (crown ? 8 : 2) ? 0 : (0.025 + h(6) ** 3 * 0.13) * (width / 0.34);
      const vy = (crown ? 1 + h(5) * 3 : 2 + h(5) * 3) - 22 * sec;
      Q.setFromUnitVectors(UP, V.set(Math.cos(ang) * out, vy, Math.sin(ang) * out).normalize()); S.set(s, s * 3, s);
      drops.setMatrixAt(i, M.compose(P, Q, S));
    }
    drops.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- flood */
/** height of the milk sea at (x, z) and frame f */
export const floodWave = (x: number, z: number, f: number, wave: number) =>
  (Math.sin(x * 0.75 + f * 0.19) * 0.5 + Math.sin(z * 0.9 - f * 0.23) * 0.35 + Math.sin((x + z) * 1.7 + f * 0.31) * 0.15) * wave;

/** `milkFlood`: a sea of milk at height level [{f,v}] with waves wave [{f,v}] (studs), 44 x 44 round the table */
export const buildMilkFlood = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group();
  const geo = new THREE.PlaneGeometry(44, 44, 150, 150); geo.rotateX(-Math.PI / 2);
  const col = new Float32Array(geo.getAttribute("position").count * 3); geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const cream = (() => {
    const { canvas, ctx: g } = makeCanvas(1024, 1024), r = rng(636);
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 150; i++) {   // soft cool shadows and warm creamy patches, stretched like a slow current
      const x = r() * 1024, y = r() * 1024, q = 30 + r() * 110, tint = i % 3 ? "188,166,160" : "240,208,150";
      g.save(); g.translate(x, y); g.rotate(-0.5 + r() * 0.4); g.scale(1, 0.28 + r() * 0.2);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, q); gr.addColorStop(0, `rgba(${tint},0.42)`); gr.addColorStop(1, `rgba(${tint},0)`);
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, q, 0, 7); g.fill(); g.restore();
    }
    return toTexture(canvas, [2.5, 2.5]);
  })();
  const mat = new THREE.MeshStandardMaterial({ map: cream, vertexColors: true, roughness: 0.42, emissive: "#948a86", emissiveIntensity: 0.14 });
  const sea = new THREE.Mesh(geo, mat); sea.frustumCulled = false; sea.receiveShadow = true; root.add(sea);
  const base = (geo.getAttribute("position").array as Float32Array).slice();
  const foam = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), milkMat(), 320); foam.frustumCulled = false; root.add(foam);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  const spots = (p.rings ?? []) as [number, number, number][];   // [x, z, radius]: rings keep spreading from there
  const rings = spots.flatMap(([x, z, r0], n) => [0, 1, 2].map((k) => {
    const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.016, 8, 72), milkMat(0.5)); m.rotation.x = Math.PI / 2; root.add(m);
    return { m, x, z, r0, k, n };
  }));
  const low = new THREE.Color("#cfc2b8"), high = new THREE.Color("#fffcf2"), c = new THREE.Color();
  const update = (f: number) => {
    const level = num(p.level as Key[], f, 1), wave = num(p.wave as Key[], f, 0.25);
    root.visible = level > 0.02;
    if (!root.visible) return;
    cream.offset.set(f * 0.0022, Math.sin(f * 0.03) * 0.02);
    const pos = geo.getAttribute("position") as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const x = base[i * 3], z = base[i * 3 + 2], w = floodWave(x, z, f, wave);
      pos.setY(i, level + w);
      c.copy(low).lerp(high, Math.min(1, Math.max(0, 0.5 + w / Math.max(0.05, wave) * 0.7)));
      col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
    }
    pos.needsUpdate = true; geo.getAttribute("color").needsUpdate = true; geo.computeVertexNormals();
    for (let i = 0; i < 320; i++) {
      const h = (k: number) => hash01(i * 17 + k, seed);
      const x = (h(0) - 0.5) * 26, z = (h(1) - 0.5) * 26, s = (0.04 + h(2) ** 3 * 0.3) * (0.7 + 0.3 * Math.sin(f * 0.2 + i));
      P.set(x, level + floodWave(x, z, f, wave) + s * 0.2, z); S.set(s, s * 0.6, s);
      foam.setMatrixAt(i, M.compose(P, Q, S));
    }
    foam.instanceMatrix.needsUpdate = true;
    rings.forEach(({ m, x, z, r0, k, n }) => {
      const u = (f / 30 * 0.7 + k / 3 + n * 0.17) % 1, q = r0 * (1 + u * 1.2);
      m.position.set(x, level + floodWave(x, z, f, wave) + 0.04, z); m.scale.set(q, q, 0.6 + 1.6 * (1 - u));
      (m.material as THREE.MeshStandardMaterial).opacity = 0.5 * (1 - u);
    });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- milk on a face */
const faceMask = (kind: "full" | "mustache") => {
  const { canvas, ctx: g } = makeCanvas(768, 768), r = rng(kind === "full" ? 641 : 642);
  const PX = 768 / 1.28, X = (x: number) => 384 + x * PX, Y = (y: number) => 768 - y * PX;
  g.clearRect(0, 0, 768, 768); g.fillStyle = "#fbfaf4";
  const blob = (x: number, y: number, rx: number, ry: number) => { g.beginPath(); g.ellipse(X(x), Y(y), rx * PX, ry * PX, 0, 0, 7); g.fill(); };
  if (kind === "full") {
    blob(0, 0.62, 0.5, 0.44); blob(0, 0.98, 0.46, 0.2); blob(0, 0.28, 0.4, 0.24);
    for (let i = 0; i < 70; i++) { const a = r() * 6.28, q = 0.4 + r() * 0.2; blob(Math.cos(a) * q, 0.62 + Math.sin(a) * q * 0.95, 0.02 + r() * 0.07, 0.02 + r() * 0.09); }
    // holes for the two eyes and the mouth, so they read through the milk
    g.globalCompositeOperation = "destination-out";
    for (const s of [-1, 1]) blob(s * 0.158, 0.62, 0.105, 0.15);
    blob(0.01, 0.285, 0.15, 0.075);
    g.globalCompositeOperation = "source-over";
    g.fillStyle = "rgba(180,188,214,0.35)"; for (const s of [-1, 1]) { g.lineWidth = 0.02 * PX; g.strokeStyle = "rgba(180,188,214,0.7)"; g.beginPath(); g.ellipse(X(s * 0.158), Y(0.62), 0.115 * PX, 0.162 * PX, 0, 0, 7); g.stroke(); }
  } else {
    g.lineCap = "round"; g.strokeStyle = "#fbfaf4";
    for (const s of [-1, 1]) {
      g.lineWidth = 0.085 * PX; g.beginPath(); g.moveTo(X(0), Y(0.43)); g.quadraticCurveTo(X(s * 0.12), Y(0.455), X(s * 0.23), Y(0.36)); g.stroke();
      blob(s * 0.235, 0.34, 0.03, 0.045);
    }
    blob(0, 0.43, 0.07, 0.05);
  }
  return toTexture(canvas);
};

/**
 * `milkFace`: milk stuck on the head of actor `headOf`. kind "full" (mask with drips and blobs on the cap) or
 * "mustache". from / to: frames it shows. size: the actor's scale.
 */
export const buildMilkFace = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), head = new THREE.Group(); root.add(head);
  head.matrixAutoUpdate = false;
  const kind = (p.kind as "full" | "mustache") ?? "full", r = rng(seed + 9);
  const tex = faceMask(kind);
  const shell = new THREE.Mesh(faceShell(), new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.05, roughness: 0.2, emissive: "#ffffff", emissiveMap: tex, emissiveIntensity: 0.32, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  shell.position.z = 0.012; shell.renderOrder = 5; head.add(shell);
  const mat = milkMat(), drips: { m: THREE.Mesh; y: number; ph: number }[] = [];
  const bit = (x: number, y: number, z: number, sx: number, sy: number, sz: number) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), mat); m.position.set(x, y, z); m.scale.set(sx, sy, sz); head.add(m); return m; };
  if (kind === "full") {
    for (let i = 0; i < 16; i++) bit((r() - 0.5) * HEAD.w * 0.85, HEAD.h - 0.05 + r() * 0.08, (r() - 0.4) * HEAD.d * 0.7, 0.07 + r() * 0.15, 0.04 + r() * 0.06, 0.07 + r() * 0.13);
    for (let i = 0; i < 6; i++) { const x = -0.45 + i * 0.18 + r() * 0.05, y = 0.02 + r() * 0.1, long = 0.08 + r() * 0.16; drips.push({ m: bit(x, y - long * 0.6, 0.55, 0.018, long, 0.018), y: y - long * 0.6, ph: r() * 40 }); drips.push({ m: bit(x, y - long * 1.5, 0.55, 0.038, 0.048, 0.035), y: y - long * 1.5, ph: drips[drips.length - 1].ph }); }
    for (const s of [-1, 1]) for (let i = 0; i < 5; i++) bit(s * (0.67 + r() * 0.02), 0.2 + r() * 0.9, (r() - 0.3) * 0.7, 0.03, 0.06 + r() * 0.1, 0.05 + r() * 0.08);
    for (let i = 0; i < 7; i++) { // splats on the chest: a flat blot with little flecks round it
      const x = -0.65 + r() * 1.3, y = -0.45 - r() * 0.65, q = 0.04 + r() * 0.08;
      bit(x, y, 0.475, q, q * (0.6 + r() * 0.5), 0.012);
      for (let k = 0; k < 4; k++) { const a = r() * 6.28; bit(x + Math.cos(a) * q * 1.5, y + Math.sin(a) * q * 1.4, 0.475, q * 0.22, q * 0.22, 0.01); }
    }
  }
  const update = (f: number) => {
    const m = root.userData.head as THREE.Matrix4 | undefined;
    root.visible = !!m && f >= ((p.from as number) ?? -1e9) && f < ((p.to as number) ?? 1e9);
    if (!m) return;
    head.matrix.copy(m); head.matrixWorldNeedsUpdate = true;
    drips.forEach((d) => { const u = ((f + d.ph) % 40) / 40; d.m.position.y = d.y - u * u * 0.22; });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- toy trumpet */
/** `toyTrumpet`: yellow, with a red bell and three coloured keys, mouthpiece at the origin, blowing toward +z. keys or mouthOf, yaw, scale */
export const buildToyTrumpet = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), g = new THREE.Group(); root.add(g);
  const plastic = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.25, emissive: c, emissiveIntensity: 0.16 });
  const yellow = plastic("#ffd21e"), red = plastic("#e8382c"), blue = plastic("#2a8ae0");
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, rx = Math.PI / 2) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.x = rx; o.castShadow = true; g.add(o); return o; };
  add(new THREE.CylinderGeometry(0.07, 0.11, 0.16, 20), red, 0, 0, 0.06);
  add(new THREE.CylinderGeometry(0.13, 0.13, 0.95, 24), yellow, 0, 0, 0.6);
  add(new THREE.LatheGeometry([[0.13, 0], [0.16, 0.14], [0.23, 0.26], [0.36, 0.36], [0.42, 0.39]].map(([x, y]) => new THREE.Vector2(x, y)), 32), new THREE.MeshStandardMaterial({ color: "#ffd21e", roughness: 0.25, emissive: "#6a5000", emissiveIntensity: 0.3, side: THREE.DoubleSide }), 0, 0, 1.06);
  add(new THREE.TorusGeometry(0.42, 0.055, 10, 40), red, 0, 0, 1.45, 0);
  add(new THREE.CylinderGeometry(0.08, 0.08, 0.72, 16), blue, 0, 0.17, 0.62);
  [["#e8382c", 0.36], ["#2a8ae0", 0.6], ["#4ab84a", 0.84]].forEach(([c, z]) => { add(new THREE.CylinderGeometry(0.05, 0.05, 0.14, 12), yellow, 0, 0.29, z as number, 0); add(new THREE.CylinderGeometry(0.085, 0.085, 0.07, 16), plastic(c as string), 0, 0.38, z as number, 0); });
  const update = (f: number) => {
    place(root, p.keys as PosKey[] | undefined, f);
    g.rotation.y = THREE.MathUtils.degToRad((p.yaw as number) ?? 0);
    g.scale.setScalar((p.scale as number) ?? 1);
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- cookie */
const dough = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512), r = rng(651);
  g.fillStyle = "#dc9c4e"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,226,160,0.3)" : "rgba(140,80,25,0.22)"; const s = 3 + r() * 12; g.beginPath(); g.arc(r() * 512, r() * 512, s, 0, 7); g.fill(); }
  return toTexture(canvas);
};
/** `bigCookie`: a chocolate chip cookie of radius 1 lying flat; keys, bobbing on the flood (float), bite (frame) takes a piece out of its +x edge, scale */
export const buildBigCookie = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), tex = dough();
  const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.75, emissive: "#4a2a08", emissiveIntensity: 0.25 });
  const choc = new THREE.MeshStandardMaterial({ color: "#4a2410", roughness: 0.3, emissive: "#1a0a04", emissiveIntensity: 0.3 });
  const make = (bitten: boolean) => {
    const shape = new THREE.Shape(), r = rng(652);
    for (let i = 0; i <= 90; i++) {
      const a = (i / 90) * Math.PI * 2;
      let q = 1 + (r() - 0.5) * 0.05 + Math.sin(a * 7) * 0.02;
      if (bitten && Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.75) q = 0.6 + 0.1 * Math.abs(Math.sin(a * 11));
      const x = Math.cos(a) * q, y = Math.sin(a) * q;
      if (i) shape.lineTo(x, y); else shape.moveTo(x, y);
    }
    const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.14, bevelEnabled: true, bevelSize: 0.09, bevelThickness: 0.09, bevelSegments: 4 });
    geo.translate(0, 0, -0.07); geo.rotateX(-Math.PI / 2);
    const uv = geo.getAttribute("uv"), pos = geo.getAttribute("position");
    for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) * 0.4 + 0.5, pos.getZ(i) * 0.4 + 0.5);
    const g = new THREE.Group(), m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; g.add(m);
    const q = rng(653);
    for (let i = 0; i < 17; i++) {
      const a = i * 2.4, d = Math.sqrt((i + 0.5) / 17) * 0.82, x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (bitten && x > 0.38 && Math.abs(z) < 0.66) continue;
      const chip = new THREE.Mesh(new THREE.DodecahedronGeometry(0.09 + q() * 0.06, 0), choc); chip.position.set(x, 0.15, z); chip.scale.y = 0.6; chip.rotation.set(q(), q() * 3, q()); chip.castShadow = true; g.add(chip);
    }
    return g;
  };
  const whole = make(false), bit = make(true); root.add(whole, bit);
  // the milk coat on the half that went under (the bite is on the other side, at +x)
  const wetShape = new THREE.Shape();
  for (let i = 0; i <= 40; i++) { const a = ((105 + (i / 40) * 150) * Math.PI) / 180; if (i) wetShape.lineTo(Math.cos(a) * 1.04, Math.sin(a) * 1.04); else wetShape.moveTo(Math.cos(a) * 1.04, Math.sin(a) * 1.04); }
  for (let i = 1; i < 12; i++) { const u = 1 - i / 12; wetShape.lineTo(-0.26 + Math.sin(u * 19) * 0.07, Math.sin(((105 + u * 150) * Math.PI) / 180) * 1.02); }
  const wetGeo = new THREE.ExtrudeGeometry(wetShape, { depth: 0.2, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.06, bevelSegments: 3 });
  wetGeo.translate(0, 0, -0.1); wetGeo.rotateX(-Math.PI / 2);
  const coat = new THREE.Mesh(wetGeo, milkMat()); root.add(coat);
  // drips and crumbs live in the scene, not on the cookie
  const holder = new THREE.Group(), body = new THREE.Group(); [...root.children].forEach((c) => body.add(c)); root.add(body);
  const drops = Array.from({ length: 7 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), milkMat()); holder.add(m); return m; });
  const crumbs = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.038, 0), mat); holder.add(m); return m; });
  holder.add(body); root.add(holder);
  const rest = new THREE.Vector3(), aim = new THREE.Vector3(), mouth = new THREE.Vector3();
  type Step = { f: number; at: "hold" | "dip" | "mouth" };
  const update = (f: number) => {
    const q = (p.scale as number) ?? 1, hands = root.userData.hands as THREE.Vector3[] | undefined, head = root.userData.head as THREE.Matrix4 | undefined;
    place(body, p.keys as PosKey[] | undefined, f);
    if (hands?.length) {   // held: between the hands the shot reports (handOf)
      rest.set(0, 0, 0); for (const h of hands) rest.add(h); rest.divideScalar(hands.length).add(aim.set(...((p.offset ?? [0, 0, 0]) as P3)));
      body.position.copy(rest);
      body.rotation.set(...(((p.rot ?? [90, 90, 0]) as P3).map((d) => THREE.MathUtils.degToRad(d)) as P3));
      const path = p.path as Step[] | undefined;   // goes from the hands to the milk and to the mouth
      if (path) {
        if (head) mouth.set(0, 0.3, 0.66).applyMatrix4(head).add(aim.set(0, -0.82 * q, 0.1)); else mouth.copy(rest);
        const where = (s: Step) => (s.at === "dip" ? new THREE.Vector3(...((p.dip ?? [0, 0, 0]) as P3)) : s.at === "mouth" ? mouth.clone() : rest.clone());
        let i = 1; while (i < path.length - 1 && f > path[i].f) i++;
        const a = path[i - 1], b = path[i], u = ease("easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
        body.position.copy(where(a)).lerp(where(b), u);
      }
    }
    if (p.float) body.position.y += floodWave(body.position.x, body.position.z, f, p.float as number);
    body.scale.setScalar(q);
    const bite = (p.bite as number) ?? 1e9, wet = (p.wet as number) ?? 1e9, done = f >= bite;
    whole.visible = !done; bit.visible = done; coat.visible = f >= wet;
    drops.forEach((d, i) => {
      const age = ((f - wet) + i * 3) % 21, t = age / 30, x = (hash01(i, 71) - 0.5) * 1.1 * q;
      d.visible = f >= wet && f < bite && f - wet + i * 3 >= 0;
      d.position.set(body.position.x + x, body.position.y - q * (0.95 - Math.abs(x) * 0.3) - 5 * t * t, body.position.z + 0.12);
      d.scale.set(0.05, 0.05 + t * 0.2, 0.05);
    });
    crumbs.forEach((c, i) => {
      const t = (f - bite) / 30, h = (k: number) => hash01(i * 5 + k, 72);
      c.visible = t >= 0 && t < 0.7;
      const side = h(0) < 0.5 ? -1 : 1;
      c.position.set(body.position.x + side * (0.45 + h(1) * 0.55) * q + side * (0.8 + h(1) * 1.6) * t, body.position.y + q * (0.5 + h(2) * 0.6) + (0.6 + h(3) * 2) * t - 9 * t * t, body.position.z + 0.2 + h(4) * 1.4 * t);
      c.scale.setScalar(0.5 + h(5) * 0.9); c.rotation.set(t * 9 * h(6), t * 7, 0);
    });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- chairs adrift */
/** `floatChairs`: orange chairs bobbing and turning on the flood. list: [x, z, yaw degrees, drift x per second]; level and wave as milkFlood */
export const buildFloatChairs = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), list = (p.list ?? []) as [number, number, number, number?][];
  const chairs = list.map(() => { const c = makeChair(); c.rotation.order = "YXZ"; root.add(c); return c; });
  const update = (f: number) => {
    const level = num(p.level as Key[], f, 2), wave = num(p.wave as Key[], f, 0.25);
    chairs.forEach((c, i) => {
      const [x0, z, yaw, drift, stop] = list[i] as number[], x = x0 + (drift ?? 0) * Math.min(f, stop ?? 1e9) / 30;
      const up = level - 1.45, afloat = Math.max(0, Math.min(1, up / 0.3 + 0.3));
      c.position.set(afloat > 0 ? x : x0, Math.max(0, up + floodWave(x, z, f, wave) * afloat), z);
      c.rotation.set(Math.sin(f * 0.11 + i * 2) * 0.16 * afloat, THREE.MathUtils.degToRad(yaw) + Math.sin(f * 0.05 + i) * 0.35 * afloat, Math.cos(f * 0.13 + i) * 0.14 * afloat);
    });
  };
  update(0);
  return { object: root, update };
};

/* ---------------------------------------------------------------- the table that sails */
/** `raftTable`: the hero table adrift. keys [{f,pos}] move it, it bobs on the sea (level, wave) and leaves a wake. Anchor "raft" */
export const buildRaftTable = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), raft = new THREE.Group(); root.add(raft);
  raft.add(makeTable(7.6, 3.8, 618));
  const wake = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), milkMat(), 200); wake.frustumCulled = false; root.add(wake);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  const update = (f: number) => {
    place(raft, (p.keys ?? [{ f: 0, pos: [0, 0, 0] }]) as PosKey[], f);
    const level = num(p.level as Key[], f, 2.2), wave = num(p.wave as Key[], f, 0.3), x = raft.position.x, z = raft.position.z;
    raft.position.y += floodWave(x, z, f, wave) * 0.3;
    const calm = Math.min(1, wave / 0.34);
    raft.rotation.set(Math.cos(f * 0.11) * 0.012 * calm, 0, Math.sin(f * 0.1) * 0.016 * calm);
    const moving = (p.speed as number) ?? 0;
    for (let i = 0; i < 200; i++) {
      const h = (k: number) => hash01(i * 19 + k, seed), age = ((f + h(0) * 40) % 40) / 40, side = i % 2 ? 1 : -1;
      const wx = x - 3.6 - age * 7 * moving + h(1) * 0.5, wz = z + side * (1.9 + age * 2.4 + h(2) * 0.4);
      const s = moving ? (0.08 + h(3) * 0.22) * (1 - age) : 0;
      P.set(wx + (i < 40 ? 7.4 : 0), level + floodWave(wx, wz, f, wave) + s * 0.4, i < 40 ? z + (h(2) - 0.5) * 4 : wz); S.set(s, s * 0.7, s);
      wake.setMatrixAt(i, M.compose(P, Q, S));
    }
    wake.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: root, update, anchors: { raft } };
};
