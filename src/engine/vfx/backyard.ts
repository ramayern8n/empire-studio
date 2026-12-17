// funny-remix backyard fails: the brick house that lifts off and loses its front wall, the resistance band, flying
// bricks, the hammock that wraps and flies, and the loose patio things it blows away. All pure functions of the frame.
import * as THREE from "three";
import { evalTrack } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type Key = { f: number; ease?: string } & Record<string, any>;
/** one numeric channel of a key list; a key without it keeps the last value */
const ch = (keys: Key[], name: string, f: number, def = 0): number => {
  let last = def;
  const t = keys.map((k) => ({ f: k.f, v: (last = k[name] ?? last), ease: k.ease ?? "linear" }));
  return evalTrack(t as never, f);
};
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material | THREE.Material[], w: number, h: number, d: number, x: number, y: number, z: number) =>
  mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const UP = new THREE.Vector3(0, 1, 0);
/** stretch a unit-high cylinder between two points */
const span = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, r: number) => {
  const d = b.clone().sub(a), len = d.length();
  m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(r, Math.max(0.001, len), r); m.quaternion.setFromUnitVectors(UP, d.normalize());
};
const rod = (p: THREE.Object3D, mat: THREE.Material, a: [number, number, number], b: [number, number, number], r: number) => {
  const m = mesh(p, new THREE.CylinderGeometry(1, 1, 1, 10), mat); span(m, new THREE.Vector3(...a), new THREE.Vector3(...b), r); return m;
};

// ---------------------------------------------------------------- brick house
/** house frame: origin at the middle of the foot of the front face; x -8..8, z -7..0, 12 high */
export const HOUSE_POS: [number, number, number] = [-1, 0, -8];
export const HOOK_LOCAL: [number, number, number] = [-6.4, 9.2, 0.4];
const WIN = { x: 1, y0: 6.2, y1: 9.8, w: 3.6 };

const houseMatrix = (keys: Key[], f: number) => {
  const m = new THREE.Matrix4(), mid = new THREE.Vector3(0, 6, -3.5);
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(THREE.MathUtils.degToRad(ch(keys, "rx", f)), 0, THREE.MathUtils.degToRad(ch(keys, "rz", f))));
  // turns about the middle of the house
  const pos = new THREE.Vector3(HOUSE_POS[0] + ch(keys, "x", f), HOUSE_POS[1] + ch(keys, "y", f), HOUSE_POS[2] + ch(keys, "z", f))
    .add(mid).sub(mid.clone().applyQuaternion(q));
  return m.compose(pos, q, new THREE.Vector3(1, 1, 1));
};
export const hookWorld = (keys: Key[], f: number) => new THREE.Vector3(...HOOK_LOCAL).applyMatrix4(houseMatrix(keys, f));

const brickTex = () => {
  const { canvas, ctx } = makeCanvas(512, 512), r = rng(911);
  ctx.fillStyle = "#cdbfae"; ctx.fillRect(0, 0, 512, 512);
  const cols = ["#b1503a", "#a4462f", "#bd5c41", "#993f2c", "#b85438", "#8e3a2a"];
  for (let i = 0; i < 8; i++) for (let k = -1; k < 4; k++) {
    const x = k * 128 + (i % 2) * 64, c = cols[Math.floor(hash01(i * 7 + ((k + 4) % 4), 3) * cols.length)];
    ctx.fillStyle = c; ctx.fillRect(x + 4, i * 64 + 4, 120, 56);
    for (let j = 0; j < 40; j++) { ctx.fillStyle = r() < 0.5 ? "rgba(255,210,180,0.18)" : "rgba(50,10,0,0.2)"; ctx.fillRect(x + 6 + r() * 114, i * 64 + 6 + r() * 50, 2 + r() * 6, 2 + r() * 4); }
  }
  const t = toTexture(canvas); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
};
/** a box whose brick texture keeps the same brick size on every face (4 studs per tile) */
const brickBox = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.getAttribute("uv") as THREE.BufferAttribute;
  const size: [number, number, number, number][] = [[d, h, z, y], [d, h, z, y], [w, d, x, z], [w, d, x, z], [w, h, x, y], [w, h, x, y]];
  size.forEach(([su, sv, ou, ov], face) => {
    for (let i = face * 4; i < face * 4 + 4; i++) uv.setXY(i, (uv.getX(i) - 0.5) * (su / 4) + ou / 4, (uv.getY(i) - 0.5) * (sv / 4) + ov / 4);
  });
  return mesh(p, g, mat, x, y, z);
};

const windowUnit = (p: THREE.Object3D, x: number, y: number, w: number, h: number, z: number, pane: boolean) => {
  const white = flat("#f3efe6", 0.55), stone = flat("#d8cfbe", 0.8);
  for (const s of [-1, 1]) { box(p, white, 0.22, h + 0.22, 0.34, x + s * w / 2, y, z); box(p, white, w + 0.22, 0.22, 0.34, x, y + s * h / 2, z); }
  box(p, stone, w + 0.8, 0.28, 0.7, x, y - h / 2 - 0.24, z + 0.1);
  box(p, stone, w + 0.6, 0.34, 0.4, x, y + h / 2 + 0.3, z);
  const g = new THREE.Group(); p.add(g);
  if (pane) {
    box(g, std({ color: "#5c86a8", roughness: 0.08, metalness: 0.45, transparent: true, opacity: 0.85 }), w - 0.1, h - 0.1, 0.06, x, y, z - 0.1);
    box(g, white, 0.14, h, 0.14, x, y, z - 0.02); box(g, white, w, 0.14, 0.14, x, y + h * 0.12, z - 0.02);
    const shine = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.3 });
    mesh(g, new THREE.PlaneGeometry(0.3, h * 0.7), shine, x - w * 0.22, y, z - 0.04).rotation.z = -0.5;
  }
  return g;
};

export const buildBrickHouse = (p: Record<string, any>): Vfx => {
  const keys: Key[] = p.keys ?? [{ f: 0 }], wallKeys: Key[] = p.wall ?? [{ f: 0, v: 0 }];
  const root = new THREE.Group(), house = new THREE.Group(); root.add(house);
  house.matrixAutoUpdate = false;
  const brick = std({ map: brickTex(), roughness: 0.92 });
  const slate = flat("#42444e", 0.75), white = flat("#f3efe6", 0.55), black = flat("#1d1e22", 0.4, 0.5);
  const wood = flat("#8a5c34", 0.7), darkWood = flat("#5e3a1e", 0.7);

  // ---- body: sides, back, floors, rooms (seen once the front wall is gone)
  for (const x of [-7.7, 7.7]) brickBox(house, brick, 0.6, 12, 6.4, x, 6, -3.8);
  brickBox(house, brick, 16, 12, 0.6, 0, 6, -6.7);
  const paper = flat("#e8c988", 0.9), paper2 = flat("#9cc4c0", 0.9);
  box(house, paper, 14.8, 5.6, 0.1, 0, 2.9, -6.34); box(house, paper2, 14.8, 5.8, 0.1, 0, 9, -6.34);
  for (const x of [-7.34, 7.34]) { box(house, paper, 0.1, 5.6, 5.8, x, 2.9, -3.5); box(house, paper2, 0.1, 5.8, 5.8, x, 9, -3.5); }
  box(house, darkWood, 15, 0.2, 6, 0, 0.1, -3.6); box(house, wood, 15, 0.35, 6, 0, 5.9, -3.6); box(house, white, 15, 0.2, 6, 0, 12, -3.6);
  const sofa = flat("#c2443c", 0.8);
  box(house, sofa, 4.2, 0.8, 1.8, -3.6, 0.8, -5.2); box(house, sofa, 4.2, 1.8, 0.5, -3.6, 1.6, -5.9);
  for (const x of [-5.8, -1.4]) box(house, sofa, 0.5, 1.5, 1.8, x, 1.1, -5.2);
  for (const [x, y, c] of [[-3.6, 3.8, "#5c86a8"], [3.4, 3.6, "#d89a3c"], [-4.6, 9.4, "#6a9a4a"]] as const) { box(house, darkWood, 1.8, 1.4, 0.1, x, y, -6.26); box(house, flat(c), 1.5, 1.1, 0.14, x, y, -6.26); }
  mesh(house, new THREE.CylinderGeometry(0.08, 0.08, 2.8, 8), black, 5.4, 1.6, -5.4); mesh(house, new THREE.ConeGeometry(0.8, 0.9, 16, 1, true), std({ color: "#fff0c0", emissive: "#e8c070", emissiveIntensity: 0.6, side: THREE.DoubleSide }), 5.4, 3.3, -5.4);
  // upstairs: a bed and a wardrobe
  box(house, wood, 4, 0.7, 2.6, 4, 6.45, -4.8); box(house, flat("#f2f2f2"), 3.8, 0.4, 2.4, 4, 6.95, -4.8); box(house, flat("#4a6ab0"), 2.6, 0.45, 2.5, 4.6, 7.0, -4.8); box(house, flat("#f2f2f2"), 0.9, 0.35, 1.8, 2.6, 7.3, -4.8);
  box(house, darkWood, 2.4, 4, 1.2, -5.8, 8.1, -5.6); box(house, wood, 0.08, 3.6, 1.24, -5.8, 8.1, -5.56);

  // ---- roof, gable ends, chimney
  const tri = new THREE.Shape(); tri.moveTo(-3.9, 0); tri.lineTo(3.9, 0); tri.lineTo(0, 3.4); tri.closePath();
  const gable = new THREE.ExtrudeGeometry(tri, { depth: 16.6, bevelEnabled: false }); gable.translate(0, 0, -8.3);
  mesh(house, gable, slate, 0, 12.1, -3.5).rotation.y = Math.PI / 2;
  const slope = Math.atan2(3.4, 3.9), len = Math.hypot(3.4, 3.9);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 9; i++) {
      const u = (i + 0.5) / 9;
      box(house, flat(i % 2 ? "#3a3c46" : "#4c4f5a", 0.7), 17, 0.14, len / 9 + 0.06, 0, 12.1 + 3.4 * (1 - u) + 0.14, -3.5 + s * 3.9 * u).rotation.x = s * slope;
    }
    for (const x of [-8.5, 8.5]) box(house, white, 0.24, 0.3, len + 0.2, x, 12.1 + 1.85, -3.5 + s * 1.95).rotation.x = s * slope;
  }
  box(house, white, 17.1, 0.3, 0.36, 0, 12.05, 0.35);
  brickBox(house, brick, 1.4, 3.4, 1.4, 4.8, 15.4, -3.5); box(house, flat("#b8aa96"), 1.7, 0.3, 1.7, 4.8, 17.2, -3.5);
  for (const x of [4.45, 5.15]) mesh(house, new THREE.CylinderGeometry(0.24, 0.28, 0.7, 12), flat("#c96a3c"), x, 17.7, -3.5);

  // ---- front wall, hinged at its foot: built round the upper window the hero ends up standing in
  const front = new THREE.Group(); house.add(front);
  const L = WIN.x - WIN.w / 2, R = WIN.x + WIN.w / 2;
  brickBox(front, brick, 16, WIN.y0, 0.6, 0, WIN.y0 / 2, -0.3);
  brickBox(front, brick, 16, 12 - WIN.y1, 0.6, 0, (12 + WIN.y1) / 2, -0.3);
  brickBox(front, brick, L + 8, WIN.y1 - WIN.y0, 0.6, (L - 8) / 2, (WIN.y0 + WIN.y1) / 2, -0.3);
  brickBox(front, brick, 8 - R, WIN.y1 - WIN.y0, 0.6, (8 + R) / 2, (WIN.y0 + WIN.y1) / 2, -0.3);
  { const wf = flat("#f3efe6", 0.55), cy = (WIN.y0 + WIN.y1) / 2, hh = WIN.y1 - WIN.y0;
    for (const s of [-1, 1]) { box(front, wf, 0.3, hh + 0.3, 0.14, WIN.x + s * WIN.w / 2, cy, -0.66); box(front, wf, WIN.w + 0.3, 0.3, 0.14, WIN.x, cy + s * hh / 2, -0.66); } }
  const pane = windowUnit(front, WIN.x, (WIN.y0 + WIN.y1) / 2, WIN.w, WIN.y1 - WIN.y0, 0.06, true);
  windowUnit(front, -4.6, 8, 2.6, 2.8, 0.06, true);
  windowUnit(front, -5.6, 3, 2.2, 2.6, 0.06, true);
  // square trellis, as in the real clip
  const trellis = new THREE.Group(); trellis.position.set(0.7, 2.85, 0.2); front.add(trellis);
  const lath = flat("#9a6436", 0.75), TW = 2.5, TH = 2.55;
  for (const dir of [1, -1]) for (let c = -5; c <= 5; c += 0.62) {
    // diagonal laths clipped to the frame
    const x0 = Math.max(-TW, c - TH), x1 = Math.min(TW, c + TH);
    if (x1 - x0 > 0.2) rod(trellis, lath, [x0, dir * (x0 - c), dir * 0.03], [x1, dir * (x1 - c), dir * 0.03], 0.055);
  }
  for (const s of [-1, 1]) { box(trellis, lath, 0.2, TH * 2 + 0.2, 0.16, s * TW, 0, 0); box(trellis, lath, TW * 2 + 0.2, 0.2, 0.16, 0, s * TH, 0); }
  // black downpipes and gutter
  for (const x of [3.9, -7.6]) { rod(front, black, [x, 0, 0.3], [x, 11.6, 0.3], 0.17); for (const y of [1.6, 5.4, 9]) box(front, black, 0.55, 0.16, 0.4, x, y, 0.22); }
  rod(front, black, [-8, 11.7, 0.35], [8, 11.7, 0.35], 0.2);
  // little tiled canopy with white trim over the right side
  const canopy = new THREE.Group(); canopy.position.set(6, 6.3, 0.75); canopy.rotation.x = 0.42; front.add(canopy);
  box(canopy, slate, 4, 0.18, 1.8, 0, 0, 0); box(canopy, white, 4.2, 0.24, 0.16, 0, -0.04, 0.92); for (const x of [-2.05, 2.05]) box(canopy, white, 0.16, 0.24, 1.9, x, -0.02, 0);
  // a lamp by the trellis and the iron eye the band is tied to
  box(front, black, 0.34, 0.7, 0.3, 4.6, 4.6, 0.2); box(front, std({ color: "#fff2c0", emissive: "#ffd880", emissiveIntensity: 0.5 }), 0.24, 0.4, 0.34, 4.6, 4.6, 0.22);
  box(front, black, 0.7, 0.7, 0.14, HOOK_LOCAL[0], HOOK_LOCAL[1], 0.07);
  mesh(front, new THREE.TorusGeometry(0.3, 0.09, 8, 20), black, HOOK_LOCAL[0], HOOK_LOCAL[1], HOOK_LOCAL[2]).rotation.y = 0.6;

  // ---- cracks spreading from the eye
  const cracks = new THREE.Group(); front.add(cracks);
  const dark = new THREE.MeshBasicMaterial({ color: "#2a120c" });
  const segs: THREE.Mesh[] = [];
  for (let a = 0; a < 7; a++) {
    let x = HOOK_LOCAL[0], y = HOOK_LOCAL[1], ang = (a / 7) * Math.PI * 2 + 0.3;
    for (let i = 0; i < 6; i++) {
      ang += (hash01(a * 11 + i, 5) - 0.5) * 1.3;
      const l = 0.45 + hash01(a * 13 + i, 6) * 0.4, nx = x + Math.cos(ang) * l, ny = y + Math.sin(ang) * l;
      if (Math.abs(nx) > 7.8 || ny > 11.6 || ny < 0.4) break;
      const m = box(cracks, dark, l + 0.08, 0.24 - i * 0.026, 0.05, (x + nx) / 2, (y + ny) / 2, 0.03);
      m.rotation.z = ang; m.userData.i = i; segs.push(m); x = nx; y = ny;
    }
  }
  // broken foundation left in the ground once the house has gone up
  const hole = new THREE.Group(); hole.position.set(...HOUSE_POS); root.add(hole);
  box(hole, flat("#5a4230", 1), 16.4, 0.12, 7.4, 0, 0.04, -3.5);
  for (let i = 0; i < 46; i++) {
    const t = hash01(i, 21), side = i % 4, x = side < 2 ? -8 + t * 16 : side === 2 ? -8 : 8, z = side >= 2 ? -7 + t * 7 : side === 0 ? 0 : -7;
    const m = box(hole, brick, 0.5 + hash01(i, 22), 0.3 + hash01(i, 23) * 0.6, 0.6, x, 0.2, z); m.rotation.set(0, hash01(i, 24) * 3, (hash01(i, 25) - 0.5));
  }
  for (const x of [-5, 1, 6]) rod(hole, std({ color: "#c9772e", metalness: 0.7, roughness: 0.4 }), [x, 0, -2 - (x % 3)], [x + 0.5, 1.4, -2.3], 0.16);

  return {
    object: root,
    update: (f) => {
      house.matrix.copy(houseMatrix(keys, f)); house.matrixWorldNeedsUpdate = true;
      const a = ch(wallKeys, "v", f);
      front.rotation.x = THREE.MathUtils.degToRad(a);
      pane.visible = a < 4;
      const crack = p.crackAt === undefined ? -1 : f - p.crackAt;
      for (const m of segs) m.visible = p.crackAt !== undefined && crack >= m.userData.i * 3;
      hole.visible = ch(keys, "y", f) > 0.4 || p.hole === true;
    },
  };
};

// ---------------------------------------------------------------- resistance band
/** red stretchy band from the house eye (`house` keys) or a fixed point `a`, to the grip `b` given by `keys`
 *  [{f, b:[x,y,z], sag, buzz}]; the green handle sits at b. Thinner the longer it gets */
export const buildResistanceBand = (p: Record<string, any>): Vfx => {
  const keys: Key[] = p.keys, root = new THREE.Group(), N = 26;
  const red = std({ color: "#e0202c", roughness: 0.45, emissive: "#4a0408" }), green = std({ color: "#19a05c", roughness: 0.5 }), black = flat("#1d1e22", 0.6);
  const segs = Array.from({ length: N }, () => mesh(root, new THREE.CylinderGeometry(1, 1, 1.04, 10), red));
  const grip = new THREE.Group(); root.add(grip);
  const bar = mesh(grip, new THREE.CylinderGeometry(0.2, 0.2, 1, 14), green);
  const caps = [-1, 1].map(() => mesh(grip, new THREE.SphereGeometry(0.23, 12, 10), green));
  const straps = [-1, 1].map(() => mesh(root, new THREE.CylinderGeometry(1, 1, 1, 8), black));
  const bKeys = (f: number) => new THREE.Vector3(...([0, 1, 2].map((i) => ch(keys.map((k) => ({ f: k.f, ease: k.ease, v: k.b?.[i] })), "v", f)) as [number, number, number]));
  const pt = (a: THREE.Vector3, b: THREE.Vector3, u: number, sag: number, buzz: number, f: number) => {
    const v = a.clone().lerp(b, u);
    v.y -= sag * 4 * u * (1 - u);
    v.y += buzz * Math.sin(u * Math.PI * 3) * Math.sin(f * 2.7);
    return v;
  };
  return {
    object: root,
    update: (f) => {
      const a = p.house ? hookWorld(p.house, f) : new THREE.Vector3(...(p.a as [number, number, number])), b = bKeys(f);
      // held: the handle goes where the hands are, along the line between them, sticking out of each fist
      const hands = root.userData.hands as THREE.Vector3[] | undefined, axis = new THREE.Vector3(0, 0, 1);
      let half = 0.5;
      if (hands?.length === 2) { axis.copy(hands[0]).sub(hands[1]); half = axis.length() / 2 + 0.95; axis.normalize(); b.copy(hands[0]).add(hands[1]).multiplyScalar(0.5); }
      else if (hands) { axis.set(1, 0, 0); half = 0.68; b.copy(hands[0]); }
      const d = b.clone().sub(a), dir = d.clone().normalize(), neck = b.clone().addScaledVector(dir, hands ? -1.25 : -0.75);
      const sag = ch(keys, "sag", f), buzz = ch(keys, "buzz", f), r = Math.max(0.055, Math.min(0.17, 0.95 / Math.max(5, d.length())));
      segs.forEach((s, i) => span(s, pt(a, neck, i / N, sag, buzz, f), pt(a, neck, (i + 1) / N, sag, buzz, f), r));
      grip.position.copy(b); grip.quaternion.setFromUnitVectors(UP, axis);
      bar.scale.y = half * 2; caps.forEach((c, i) => { c.position.y = (i ? 1 : -1) * half; });
      straps.forEach((s, i) => span(s, neck, b.clone().addScaledVector(axis, (i ? 1 : -1) * (half - 0.08)), 0.05));
    },
  };
};

// ---------------------------------------------------------------- flying bricks
/** `n` bricks thrown from `pos` (scattered over `spread` [x,y,z]) at frame f0; they fall and stay */
export const buildRubble = (p: Record<string, any>, seed: number): Vfx => {
  const at = p.pos as [number, number, number], sp = (p.spread ?? [1, 1, 0.5]) as [number, number, number];
  const n = (p.n as number) ?? 30, power = (p.power as number) ?? 1, f0 = (p.f0 as number) ?? 0, G = 0.03;
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.62, 0.3, 0.34), flat("#ffffff", 0.9), n);
  im.castShadow = true; im.frustumCulled = false;
  const cols = (p.colors as string[]) ?? ["#b1503a", "#a4462f", "#bd5c41", "#cdbfae", "#8e3a2a"];
  for (let i = 0; i < n; i++) im.setColorAt(i, new THREE.Color(cols[i % cols.length]));
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), v = new THREE.Vector3();
  const root = new THREE.Group(); root.add(im);
  return {
    object: root,
    update: (f) => {
      root.visible = f >= f0;
      for (let i = 0; i < n; i++) {
        const h = (k: number) => hash01(seed + i, k), a = h(1) * Math.PI * 2, out = (0.04 + h(2) * 0.2) * power, up = (0.05 + h(3) * 0.35) * power;
        const x = at[0] + (h(4) - 0.5) * sp[0], y = at[1] + (h(5) - 0.5) * sp[1], z = at[2] + (h(6) - 0.5) * sp[2];
        const land = (up + Math.sqrt(up * up + 2 * G * Math.max(0, y - 0.2))) / G, t = Math.min(Math.max(0, f - f0), land);
        v.set(x + Math.cos(a) * out * t, Math.max(0.18, y + up * t - (G / 2) * t * t), z + Math.abs(Math.sin(a)) * out * t);
        e.set(t * 0.3 * (h(7) - 0.5), a, t * 0.25 * (h(8) - 0.5));
        im.setMatrixAt(i, m.compose(v, q.setFromEuler(e), s.setScalar(0.5 + h(9) * 0.9)));
      }
      im.instanceMatrix.needsUpdate = true;
    },
  };
};

// ---------------------------------------------------------------- hammock
const HL = 5.6, HOOK_X = 4.1, HOOK_Y = 3.5, SAG = 1.7;
const stripeTex = () => {
  const { canvas, ctx } = makeCanvas(64, 512), r = rng(921);
  const cols = ["#d8383e", "#2f4a9a", "#f08a2c", "#6a3a8a", "#1f8a8a", "#e8b83a", "#2a2a5a"];
  let y = 0, i = 0;
  while (y < 512) { const h = 12 + Math.floor(r() * 30); ctx.fillStyle = cols[i++ % cols.length]; ctx.fillRect(0, y, 64, h); y += h; }
  for (let yy = 0; yy < 512; yy += 4) { ctx.fillStyle = "rgba(0,0,0,0.12)"; ctx.fillRect(0, yy, 64, 1); }
  return toTexture(canvas);
};
/** keys: [{f, roll (deg about the hook line), wrap 0..1, x, y, z, yaw (deg)}]; `pos` = where the stand sits.
 *  Anchor `bed` = the low point of the cloth, turning with it. `blur` [{f, v}] = strength of the spin streaks */
export const buildHammock = (p: Record<string, any>): Vfx => {
  const keys: Key[] = p.keys ?? [{ f: 0 }], pos = (p.pos ?? [30, 0, 0]) as [number, number, number];
  const root = new THREE.Group(), rig = new THREE.Group(); root.add(rig);
  const steel = std({ color: "#1c1d22", metalness: 0.6, roughness: 0.35 }), rope = flat("#d8c8a0", 0.9);
  // stand: base rail, cross feet and two arms rising to the hooks
  for (const z of [-0.2, 0.2]) rod(rig, steel, [-2.7, 0.22, z], [2.7, 0.22, z], 0.14);
  for (const s of [-1, 1]) {
    rod(rig, steel, [s * 2.6, 0.22, 0], [s * (HOOK_X + 0.15), HOOK_Y + 0.15, 0], 0.17);
    rod(rig, steel, [s * 2.6, 0.22, -1.7], [s * 2.6, 0.22, 1.7], 0.15);
    for (const z of [-1.7, 1.7]) mesh(rig, new THREE.SphereGeometry(0.2, 10, 8), flat("#3a3c44"), s * 2.6, 0.2, z);
    mesh(rig, new THREE.TorusGeometry(0.2, 0.07, 8, 16), steel, s * HOOK_X, HOOK_Y, 0).rotation.y = Math.PI / 2;
  }
  if (p.bare) for (const o of rig.children) o.visible = false;
  const bed = new THREE.Group(); bed.position.y = HOOK_Y; rig.add(bed);
  const anchor = new THREE.Group(); anchor.position.y = -SAG; bed.add(anchor);
  const wide = p.bare ? 1.85 : 1; // the hanging cocoon covers his shoulders and arms
  const NU = 40, NV = 36, geo = new THREE.BufferGeometry();
  const verts = new Float32Array((NU + 1) * (NV + 1) * 3), uvs = new Float32Array((NU + 1) * (NV + 1) * 2), index: number[] = [];
  for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) uvs.set([i / NU, j / NV], (i * (NV + 1) + j) * 2);
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j, b = a + NV + 1; index.push(a, b, a + 1, b, b + 1, a + 1); }
  geo.setAttribute("position", new THREE.BufferAttribute(verts, 3)); geo.setAttribute("uv", new THREE.BufferAttribute(uvs, 2)); geo.setIndex(index);
  const cloth = mesh(bed, geo, std({ map: stripeTex(), roughness: 0.9, side: THREE.DoubleSide }));
  cloth.frustumCulled = false;
  const hems = [0, 1].map(() => Array.from({ length: NU / 2 }, () => mesh(bed, new THREE.CylinderGeometry(1, 1, 1.05, 8), flat("#2a2a5a", 0.9))));
  const strings = Array.from({ length: 14 }, () => mesh(bed, new THREE.CylinderGeometry(1, 1, 1, 6), rope));
  // streaks that show how fast it spins
  const streakMat = new THREE.MeshBasicMaterial({ color: "#dcefff", transparent: true, opacity: 0.3, depthWrite: false });
  const streaks = new THREE.Group(); rig.add(streaks); streaks.position.y = HOOK_Y;
  const arcs = Array.from({ length: 6 }, (_, i) => {
    const t = mesh(streaks, new THREE.TorusGeometry(1.9 + (i % 3) * 0.45, 0.022, 5, 30, 0.9 + (i % 2) * 0.5), streakMat, -2.4 + i * 0.96, 0, 0);
    t.rotation.order = "YXZ"; t.rotation.y = Math.PI / 2; t.castShadow = false; return t;
  });
  const flatArcs = Array.from({ length: 4 }, (_, i) => {
    const t = mesh(rig, new THREE.TorusGeometry(4.6 + i * 0.3, 0.03, 5, 48, 1.3), streakMat, 0, 1.2 + i * 0.8, 0); t.rotation.x = Math.PI / 2; t.castShadow = false; return t;
  });
  const at = (i: number, j: number) => new THREE.Vector3(verts[(i * (NV + 1) + j) * 3], verts[(i * (NV + 1) + j) * 3 + 1], verts[(i * (NV + 1) + j) * 3 + 2]);
  return {
    object: root,
    anchors: { bed: anchor },
    update: (f) => {
      rig.position.set(pos[0] + ch(keys, "x", f), pos[1] + ch(keys, "y", f), pos[2] + ch(keys, "z", f));
      rig.rotation.order = "YXZ";
      rig.rotation.y = THREE.MathUtils.degToRad(ch(keys, "yaw", f));
      rig.rotation.z = THREE.MathUtils.degToRad(ch(keys, "tilt", f)); // -90 = hanging upright, head at the top
      const roll = ch(keys, "roll", f), wrap = ch(keys, "wrap", f);
      bed.rotation.x = THREE.MathUtils.degToRad(roll);
      const half = THREE.MathUtils.degToRad(THREE.MathUtils.lerp(72, 176, wrap));
      for (let i = 0; i <= NU; i++) {
        const u = i / NU - 0.5, bulge = Math.pow(Math.max(0, Math.cos(u * Math.PI)), 0.55);
        const R = THREE.MathUtils.lerp(0.22 + 1.45 * bulge, 0.55 + 0.75 * bulge, wrap);
        const low = -SAG * Math.cos(u * Math.PI) - (1 - Math.cos(u * Math.PI)) * 0.12;
        for (let j = 0; j <= NV; j++) {
          const th = (j / NV - 0.5) * 2 * half, fold = 0.07 * Math.sin(j * 1.9 + i * 0.45) * wrap;
          verts.set([u * HL, low + (R + fold) * (1 - Math.cos(th)), (R + fold) * Math.sin(th) * wide], (i * (NV + 1) + j) * 3);
        }
      }
      geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
      hems.forEach((row, side) => row.forEach((m, k) => span(m, at(k * 2, side * NV), at(k * 2 + 2, side * NV), 0.085)));
      strings.forEach((m, k) => {
        const end = k < 7 ? 0 : NU, j = Math.round(((k % 7) / 6) * NV);
        span(m, at(end, j), new THREE.Vector3((end ? 1 : -1) * HOOK_X, 0, 0), 0.028);
        m.visible = !p.bare;
      });
      const blur = p.blur ? ch(p.blur, "v", f) : 0;
      streaks.visible = blur > 0.05; streakMat.opacity = 0.34 * blur;
      arcs.forEach((t, i) => { t.rotation.z = THREE.MathUtils.degToRad(roll * 1.0) + i * 1.9; });
      flatArcs.forEach((t, i) => { t.visible = blur > 0.05 && p.rotor === true; t.rotation.z = -f * 0.9 + i * 1.6; });
    },
  };
};

// ---------------------------------------------------------------- loose patio things
/** gas cylinder and two black metal chairs round the hammock; from frame `f0` on the wind throws them out */
export const buildYardLoose = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), f0 = (p.f0 as number) ?? 1e9, pos = (p.pos ?? [30, 0, 0]) as [number, number, number];
  const iron = flat("#22232a", 0.45, 0.6);
  const cylinder = new THREE.Group();
  const green = std({ color: "#1f8a4c", roughness: 0.4, metalness: 0.3 }), pale = std({ color: "#dfe4e0", roughness: 0.5, metalness: 0.2 });
  mesh(cylinder, new THREE.CylinderGeometry(0.72, 0.72, 1.4, 24), pale, 0, 0.8, 0);
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; box(cylinder, flat("#8fa89a"), 0.12, 1.1, 0.06, Math.sin(a) * 0.73, 0.8, Math.cos(a) * 0.73).rotation.y = a; }
  for (const y of [0.2, 1.45]) mesh(cylinder, new THREE.TorusGeometry(0.73, 0.08, 8, 28), green, 0, y, 0).rotation.x = Math.PI / 2;
  mesh(cylinder, new THREE.SphereGeometry(0.72, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), green, 0, 1.5, 0).scale.y = 0.55;
  mesh(cylinder, new THREE.TorusGeometry(0.34, 0.08, 8, 20), green, 0, 2.15, 0).rotation.x = Math.PI / 2;
  mesh(cylinder, new THREE.CylinderGeometry(0.16, 0.16, 0.4, 12), std({ color: "#c9a23a", metalness: 0.7, roughness: 0.35 }), 0, 2.0, 0);
  const chair = () => {
    const c = new THREE.Group();
    box(c, iron, 1.6, 0.1, 1.5, 0, 1.3, 0);
    for (let i = -3; i <= 3; i++) box(c, flat("#3a3c46", 0.5, 0.5), 0.1, 0.12, 1.5, i * 0.22, 1.32, 0);
    for (const x of [-0.75, 0.75]) { rod(c, iron, [x, 0, 0.7], [x, 1.3, 0.62], 0.07); rod(c, iron, [x, 0, -0.75], [x, 3.0, -0.85], 0.08); rod(c, iron, [x, 2.0, -0.8], [x, 2.0, 0.6], 0.06); rod(c, iron, [x, 1.3, 0.6], [x, 2.0, 0.6], 0.06); }
    for (let i = -3; i <= 3; i++) rod(c, iron, [i * 0.21, 1.3, -0.82], [i * 0.21, 2.95, -0.84], 0.035);
    rod(c, iron, [-0.75, 3.0, -0.85], [0.75, 3.0, -0.85], 0.08);
    return c;
  };
  const items = ([[cylinder, -2.3, 3.7, 0, -1, 0], [chair(), -4.4, -3.4, 0.7, -1, 1], [chair(), 4.6, -3.8, -0.6, 1, 2]] as const).map(([g, x, z, yaw, side, i]) => {
    root.add(g); return { g, x: pos[0] + x, z: pos[2] + z, yaw, side, i };
  });
  return {
    object: root,
    update: (f) => {
      for (const it of items) {
        const t = Math.max(0, f - f0 - it.i * 4);
        it.g.position.set(it.x + it.side * t * 0.22, Math.max(0, t * 0.34 - t * t * 0.006), it.z + (it.i === 0 ? 0.08 : -0.1) * t);
        it.g.rotation.set(t * 0.11 * (it.i === 1 ? -1 : 1), it.yaw + t * 0.08, t * 0.14 * -it.side);
      }
    },
  };
};

// ---------------------------------------------------------------- wind
/** a gust you can see: leaves, white wind lines and, with `towel`, a beach towel blown across.
 *  pos = middle of the gust, dir = where it blows, size = box of air [x,y,z], power [{f,v 0..1}] = how hard,
 *  swirl [{f,v 0..1}] = how much it turns into a whirlwind round pos, towel {f0, dur, y, z} */
export const buildWindGust = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), pos = new THREE.Vector3(...((p.pos ?? [30, 3, 0]) as [number, number, number]));
  const dir = new THREE.Vector3(...((p.dir ?? [1, 0, 0.35]) as [number, number, number])).normalize();
  const side = new THREE.Vector3(-dir.z, 0, dir.x).normalize(), size = (p.size ?? [14, 8, 8]) as [number, number, number];
  const power: Key[] = p.power, swirl: Key[] = p.swirl ?? [{ f: 0, v: 0 }], N = (p.n as number) ?? 110, LEN = 30;
  const leafShape = new THREE.Shape(); leafShape.moveTo(-0.3, 0); leafShape.quadraticCurveTo(0, 0.22, 0.34, 0); leafShape.quadraticCurveTo(0, -0.22, -0.3, 0);
  const leaves = new THREE.InstancedMesh(new THREE.ShapeGeometry(leafShape, 4), std({ color: "#ffffff", roughness: 0.8, side: THREE.DoubleSide }), N);
  leaves.frustumCulled = false; leaves.castShadow = true; root.add(leaves);
  const cols = ["#8fb83a", "#e8a028", "#c9602a", "#5f9a3e", "#d8c23c"];
  for (let i = 0; i < N; i++) leaves.setColorAt(i, new THREE.Color(cols[i % cols.length]));
  const lineMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.5, depthWrite: false });
  // wind lines: a long stroke with a curl at its front, as cartoons draw them
  const curl: THREE.Vector3[] = [];
  for (let i = 0; i <= 20; i++) curl.push(new THREE.Vector3(-3.6 + i * 0.18, 0.12 * Math.sin(i * 0.32), 0));
  for (let i = 1; i <= 14; i++) { const a = -Math.PI / 2 + (i / 14) * Math.PI * 1.7, rr = 0.55 * (1 - i / 22); curl.push(new THREE.Vector3(Math.cos(a) * rr, 0.55 + Math.sin(a) * rr, 0)); }
  const lineGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curl), 60, 0.045, 5);
  const lines = Array.from({ length: (p.lines as number) ?? 10 }, () => { const m = mesh(root, lineGeo, lineMat); m.castShadow = false; m.receiveShadow = false; return m; });
  const toDir = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), dir);
  let towel: THREE.Mesh | null = null, base: Float32Array | null = null;
  if (p.towel) {
    const { canvas, ctx } = makeCanvas(256, 128);
    ["#f2f2ee", "#e8404a", "#f2f2ee", "#2f7ad8", "#f2f2ee", "#e8404a", "#f2f2ee", "#2f7ad8"].forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(i * 32, 0, 32, 128); });
    const g = new THREE.PlaneGeometry(3.4, 1.9, 24, 8); base = (g.getAttribute("position").array as Float32Array).slice();
    towel = mesh(root, g, std({ map: toTexture(canvas), roughness: 0.95, side: THREE.DoubleSide })); towel.frustumCulled = false;
  }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), v = new THREE.Vector3(), o = new THREE.Vector3();
  const travel = (i: number, k: number, f: number, speed: number) => (((f * speed + hash01(seed + i, k) * LEN) % LEN) + LEN) % LEN - LEN / 2;
  return {
    object: root,
    update: (f) => {
      const w = ch(power, "v", f), sw = ch(swirl, "v", f);
      for (let i = 0; i < N; i++) {
        const h = (k: number) => hash01(seed + i, k), t = travel(i, 1, f, 0.45 + h(2) * 0.5);
        v.copy(pos).addScaledVector(dir, t).addScaledVector(side, (h(3) - 0.5) * size[2]);
        v.y += (h(4) - 0.5) * size[1] + Math.sin(f * 0.23 + h(5) * 6) * 0.5;
        const a = h(6) * Math.PI * 2 + f * (0.3 + h(2) * 0.2), rad = 2.4 + h(7) * 4;
        o.set(pos.x + Math.cos(a) * rad, pos.y + (h(4) - 0.5) * size[1], pos.z + Math.sin(a) * rad);
        v.lerp(o, sw);
        e.set(f * 0.3 * (0.5 + h(8)) + h(9) * 6, f * 0.21 + h(10) * 6, f * 0.17 + h(11) * 6);
        const on = h(12) < w ? (0.6 + h(13) * 0.7) * ((p.leaf as number) ?? 1) : 0.0001;
        leaves.setMatrixAt(i, m.compose(v, q.setFromEuler(e), s.setScalar(on)));
      }
      leaves.instanceMatrix.needsUpdate = true;
      lineMat.opacity = 0.55 * w;
      lines.forEach((ln, i) => {
        const h = (k: number) => hash01(seed + 500 + i, k), t = travel(500 + i, 1, f, 0.8 + h(2) * 0.5);
        ln.visible = w > 0.2 && sw < 0.6;
        ln.position.copy(pos).addScaledVector(dir, t).addScaledVector(side, (h(3) - 0.5) * size[2]); ln.position.y += (h(4) - 0.5) * size[1];
        ln.quaternion.copy(toDir); ln.scale.setScalar(0.6 + h(5) * 0.7);
      });
      if (towel && base) {
        const u = (f - p.towel.f0) / p.towel.dur;
        towel.visible = u > 0 && u < 1;
        towel.position.copy(pos).addScaledVector(dir, -9 + 18 * u); towel.position.y = (p.towel.y as number) + Math.sin(u * 9) * 0.5; towel.position.z += (p.towel.z as number) ?? 0;
        towel.rotation.set(0.3 + Math.sin(f * 0.3) * 0.4, -0.2, Math.sin(f * 0.21) * 0.5);
        const at = towel.geometry.getAttribute("position") as THREE.BufferAttribute;
        for (let i = 0; i < at.count; i++) { const x = base[i * 3]; at.setZ(i, Math.sin(x * 2.6 - f * 0.9) * 0.32 * (1.7 - x) * 0.5); }
        at.needsUpdate = true; towel.geometry.computeVertexNormals();
      }
    },
  };
};
