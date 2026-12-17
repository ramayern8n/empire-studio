// funny-ball-sky effects: `soccerBall` (keyed flight that lands exactly on a foot or in a hand), `bowlLamp` (the
// hanging lamp that bursts into shards), `headShard`, `armchair` (anchor `seat`), `teacup` (held), `birds`,
// `punchCloud`, `shockRing`. All pure functions of the frame.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type K = { f: number; pos: [number, number, number]; rot?: [number, number, number]; ease?: string; arc?: number; scale?: number };
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));
const sprite = (color: string, gain: number, opacity = 1, add = true) => new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: new THREE.Color(color).multiplyScalar(gain), blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, depthWrite: false, transparent: true, opacity }));
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m;
};

/** position along the keys; `arc` of the arriving key lifts the path into a parabola of that height */
const along = (keys: K[], f: number, out: THREE.Vector3) => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  const u = a === b ? 0 : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  out.fromArray(a.pos).lerp(new THREE.Vector3(...b.pos), u);
  out.y += (b.arc ?? 0) * 4 * u * (1 - u);
  return (a.scale ?? 1) + ((b.scale ?? 1) - (a.scale ?? 1)) * u;
};

// ---------------------------------------------------------------- soccerBall
let BALL_TEX: THREE.Texture | null = null;
const ballTexture = () => {
  if (BALL_TEX) return BALL_TEX;
  const W = 512, H = 256, { canvas, ctx } = makeCanvas(W, H), img = ctx.createImageData(W, H);
  const ico = new THREE.IcosahedronGeometry(1, 0).getAttribute("position"), verts: THREE.Vector3[] = [], faces: THREE.Vector3[] = [];
  for (let i = 0; i < ico.count; i += 3) {
    const tri = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(ico, i + k).normalize());
    faces.push(tri[0].clone().add(tri[1]).add(tri[2]).normalize());
    for (const v of tri) if (!verts.some((w) => w.distanceTo(v) < 0.01)) verts.push(v);
  }
  const d = new THREE.Vector3();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const phi = (x / W) * Math.PI * 2, th = (y / H) * Math.PI;
    d.set(-Math.cos(phi) * Math.sin(th), Math.cos(th), Math.sin(phi) * Math.sin(th));
    let a = 9, b = 9, black = false;
    for (let k = 0; k < verts.length + faces.length; k++) {
      const pent = k < verts.length, ang = Math.acos(Math.min(1, d.dot(pent ? verts[k] : faces[k - verts.length]))) + (pent ? 0.035 : 0);
      if (ang < a) { b = a; a = ang; black = pent; } else if (ang < b) b = ang;
    }
    const seam = b - a < 0.028, v = seam ? 120 : black ? 34 : 240 - a * 40, o = (y * W + x) * 4;
    img.data[o] = v; img.data[o + 1] = v; img.data[o + 2] = seam || black ? v + 6 : v - 6; img.data[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  BALL_TEX = toTexture(canvas); BALL_TEX.anisotropy = 8;
  return BALL_TEX;
};

/** keys [{f, pos, arc, ease, scale}]. contacts [{f, foot: "L"|"R"}]: at those frames the ball sits on that foot
 *  (needs "footOf"). holdFrom: from that frame it rests in the hand (needs "handOf"); holdOffset moves it from the hand */
export const buildSoccerBall = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, R = (p.radius as number) ?? 0.46, root = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 40, 28), std({ map: ballTexture(), roughness: 0.42, emissive: "#202020" }));
  ball.castShadow = true; root.add(ball);
  const trail = Array.from({ length: (p.trail as number) ?? 14 }, () => { const s = sprite(p.trailColor ?? "#f4f0e8", 1, 0); root.add(s); return s; });
  const tmp = new THREE.Vector3();
  const star = [0, 1].map(() => { const s = sprite("#ffffff", 1.6, 0); root.add(s); return s; });
  return {
    object: root,
    update: (f) => {
      const s = along(keys, f, ball.position);
      const tw = f - ((p.twinkle as number) ?? 1e9);
      star.forEach((q, i) => {
        const k = tw >= 0 && tw < 10 ? Math.sin((tw / 10) * Math.PI) : 0, long = 9 * k, thin = 0.5 * k;
        along(keys, f, q.position); q.scale.set(i ? thin : long, i ? long : thin, 1); q.material.opacity = k;
      });
      ball.visible = !(tw >= 4);
      ball.scale.setScalar(s);
      const feet = root.userData.feet as Record<"L" | "R", THREE.Vector3> | undefined;
      for (const c of (p.contacts ?? []) as { f: number; foot: "L" | "R"; span?: number }[]) {
        const w = 1 - Math.abs(f - c.f) / (c.span ?? 4);
        if (feet && w > 0) { tmp.copy(feet[c.foot]); tmp.y += R * 0.75; ball.position.lerp(tmp, Math.min(1, w * 1.35)); }
      }
      const hands = root.userData.hands as THREE.Vector3[] | undefined;
      if (hands && p.holdFrom !== undefined && f >= p.holdFrom) ball.position.copy(hands[0]).add(tmp.fromArray(p.holdOffset ?? [0, R * 0.8, 0]));
      ball.rotation.set(f * ((p.spin as number) ?? 0.16), 0, f * 0.07);
      if (p.holdFrom !== undefined && f >= p.holdFrom) ball.rotation.set(0.6, 0.4, 0);
      const speed = along(keys, f - 1, tmp) && tmp.distanceTo(ball.position);
      trail.forEach((t, i) => {
        along(keys, f - (i + 1) * 0.35, t.position);
        const k = 1 - (i + 1) / (trail.length + 1);
        t.scale.setScalar(R * s * 2.6 * k);
        t.material.opacity = Math.min(1, Math.max(0, speed - 0.6)) * 0.4 * k;
      });
    },
  };
};

// ---------------------------------------------------------------- bowlLamp
const PROFILE_Y = 0.42;
/** pos = centre of the bowl; ceil = height of the ceiling; hitAt = the frame it bursts (from the side `from`);
 *  cables false = already torn off. Shards fall under gravity and stay on the floor */
export const buildBowlLamp = (p: Record<string, any>, seed: number): Vfx => {
  const at = p.pos as [number, number, number], R = (p.radius as number) ?? 1.15, ceil = (p.ceil as number) ?? 10.6, hitAt = (p.hitAt as number) ?? 1e9;
  const root = new THREE.Group(), glass = std({ color: "#f4efe0", roughness: 0.22, emissive: "#e8d8b0", emissiveIntensity: 0.5, side: THREE.DoubleSide });
  const broke = std({ color: "#ece6d6", roughness: 0.18, metalness: 0.05, emissive: "#8a806a", emissiveIntensity: 0.25, side: THREE.DoubleSide, flatShading: true });
  const bowl = new THREE.Group(); bowl.position.set(...at); root.add(bowl);
  const under = new THREE.SphereGeometry(R, 48, 20, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2); under.scale(1, PROFILE_Y * 1.25, 1);
  const over = new THREE.SphereGeometry(R, 48, 14, 0, Math.PI * 2, 0, Math.PI / 2); over.scale(1, PROFILE_Y * 0.55, 1);
  mesh(bowl, under, glass).castShadow = false; mesh(bowl, over, glass).castShadow = false;
  const rim = mesh(bowl, new THREE.TorusGeometry(R, 0.045, 8, 48), flat("#c8b890", 0.35, 0.6)); rim.rotation.x = Math.PI / 2;
  const halo = sprite("#ffe6b0", 0.8, 0.28); halo.scale.setScalar(R * 3.2); bowl.add(halo);
  const metal = flat("#8a8478", 0.35, 0.7);
  const cap = mesh(root, new THREE.CylinderGeometry(0.42, 0.42, 0.14, 24), metal, at[0], ceil - 0.07, at[2]);
  const hook = mesh(root, new THREE.CylinderGeometry(0.2, 0.2, 0.12, 16), metal);
  const cables = [0, 1, 2].map(() => mesh(root, new THREE.CylinderGeometry(0.022, 0.022, 1, 6), flat("#5a564c", 0.6, 0.4)));
  const shards: { m: THREE.Mesh; base: THREE.Vector3; v: THREE.Vector3; spin: THREE.Vector3 }[] = [];
  const NP = 8, NT = 3;
  for (let i = 0; i < NP; i++) for (let j = 0; j < NT; j++) {
    const g = new THREE.SphereGeometry(R, 5, 4, (i / NP) * Math.PI * 2, (Math.PI * 2 / NP) * 0.94, Math.PI * (0.18 + j * 0.27), Math.PI * 0.26);
    g.scale(1, PROFILE_Y * 1.1, 1);
    const pos = g.getAttribute("position"), r = rng(seed + i * 9 + j);
    for (let k = 0; k < pos.count; k++) pos.setXYZ(k, pos.getX(k) + (r() - 0.5) * 0.12, pos.getY(k) + (r() - 0.5) * 0.07, pos.getZ(k) + (r() - 0.5) * 0.12);
    g.computeBoundingBox(); const c = g.boundingBox!.getCenter(new THREE.Vector3()); g.translate(-c.x, -c.y, -c.z); g.computeVertexNormals();
    const m = mesh(root, g, broke); m.castShadow = false;
    const h = (n: number) => hash01(seed + i * 17 + j * 5, n);
    const out = c.clone().setY(0).normalize().multiplyScalar(0.05 + 0.13 * h(1));
    shards.push({ m, base: c.clone().add(new THREE.Vector3(...at)), v: out.setY(-0.02 + 0.22 * h(2)), spin: new THREE.Vector3(h(3) - 0.5, h(4) - 0.5, h(5) - 0.5).multiplyScalar(0.55) });
  }
  const bits = Array.from({ length: 46 }, (_, i) => { const m = mesh(root, new THREE.TetrahedronGeometry(0.07 + 0.09 * hash01(seed + i, 7)), broke); m.castShadow = false; return m; });
  const flash = sprite("#fff6d8", 1.4, 0); flash.position.set(at[0], at[1] - 0.2, at[2] + R * 0.6); root.add(flash);
  const G = 0.028, UP = new THREE.Vector3(0, 1, 0), a = new THREE.Vector3(), b = new THREE.Vector3(), dv = new THREE.Vector3();
  const fall = (m: THREE.Object3D, base: THREE.Vector3, v: THREE.Vector3, age: number) => {
    const land = (v.y + Math.sqrt(v.y * v.y + 2 * G * (base.y - 0.1))) / G, t = Math.min(age, land);
    m.position.copy(base).addScaledVector(v, t); m.position.y = Math.max(0.1, base.y + v.y * t - (G / 2) * t * t);
    return t < land;
  };
  return {
    object: root,
    update: (f) => {
      const age = f - hitAt, broken = age >= 0, on = p.cables !== false;
      bowl.visible = !broken;
      const sway = Math.sin(f * 0.07 + 1) * 0.02 + (age > -6 && !broken ? (age + 6) * 0.004 : 0);
      bowl.rotation.z = sway;
      cap.visible = on;
      // cables: three from a hook to the rim; after the burst they dangle and swing
      const hy = at[1] + 1.25, swing = broken ? Math.sin(age * 0.22) * Math.exp(-age / 60) * 0.5 : 0;
      hook.position.set(at[0] + swing * 0.4, hy, at[2]); hook.visible = on;
      const chain = [new THREE.Vector3(at[0], ceil, at[2]), hook.position];
      cables.forEach((c, i) => {
        c.visible = on;
        const ang = (i / 3) * Math.PI * 2 + 0.5;
        a.copy(chain[1]);
        if (i === 0 && !broken) { a.copy(chain[0]); b.copy(chain[1]); }
        else if (broken) { b.set(at[0] + swing + Math.cos(ang) * 0.16, hy - (i ? 1.35 : 1.0), at[2] + Math.sin(ang) * 0.16); }
        else b.set(at[0] + Math.cos(ang) * R * 0.92, at[1] + 0.06, at[2] + Math.sin(ang) * R * 0.92);
        dv.copy(b).sub(a); const len = dv.length();
        c.position.copy(a).addScaledVector(dv, 0.5); c.scale.set(1, len, 1); c.quaternion.setFromUnitVectors(UP, dv.normalize());
      });
      if (on) { a.set(at[0], ceil, at[2]); dv.copy(hook.position).sub(a); }
      for (const q of shards) {
        q.m.visible = broken;
        if (!broken) continue;
        const flying = fall(q.m, q.base, q.v, age);
        if (flying) q.m.rotation.set(q.spin.x * age, q.spin.y * age, q.spin.z * age);
        else q.m.rotation.set(q.spin.x * 0.6, q.spin.y * 9, q.spin.z * 0.6);
      }
      bits.forEach((m, i) => {
        m.visible = broken;
        if (!broken) return;
        const h = (n: number) => hash01(seed + 900 + i, n), ang = h(1) * Math.PI * 2, sp = 0.05 + 0.2 * h(2);
        const base = new THREE.Vector3(at[0] + Math.cos(ang) * R * h(3), at[1], at[2] + Math.sin(ang) * R * h(3));
        fall(m, base, new THREE.Vector3(Math.cos(ang) * sp, 0.02 + 0.2 * h(4), Math.sin(ang) * sp), age);
        m.rotation.set(age * h(5), age * h(6), 0);
      });
      flash.material.opacity = broken && age < 6 ? 1 - age / 6 : 0;
      flash.scale.setScalar(R * (2 + Math.max(0, age) * 0.8));
    },
  };
};

/** a curved piece of the lamp resting on someone's head ("headOf": actor index); from = frame it lands */
export const buildHeadShard = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), R = 0.72, piece = new THREE.Group();
  const g = new THREE.SphereGeometry(R, 6, 4, 0, 1.25, Math.PI * 0.5, Math.PI * 0.27), pos = g.getAttribute("position"), r = rng(231);
  for (let i = 0; i < pos.count; i++) if (pos.getY(i) < -0.1) pos.setXYZ(i, pos.getX(i) + (r() - 0.5) * 0.16, pos.getY(i) + (r() - 0.5) * 0.22, pos.getZ(i) + (r() - 0.5) * 0.16);
  g.computeBoundingBox(); const c = g.boundingBox!.getCenter(new THREE.Vector3()); g.translate(-c.x, -c.y, -c.z); g.computeVertexNormals();
  mesh(piece, g, std({ color: "#e6f2ee", roughness: 0.06, metalness: 0.15, emissive: "#8a968c", emissiveIntensity: 0.3, side: THREE.DoubleSide, transparent: true, opacity: 0.93, flatShading: true }));
  piece.add(new THREE.LineSegments(new THREE.EdgesGeometry(g, 8), new THREE.LineBasicMaterial({ color: "#ffffff" })));
  const rim = mesh(piece, new THREE.TorusGeometry(R, 0.045, 8, 24, 1.25), flat("#d8b24a", 0.3, 0.7), -c.x, -c.y, -c.z);
  rim.rotation.x = Math.PI / 2; rim.rotation.z = Math.PI - 1.25;
  const holder = new THREE.Group(); holder.add(piece); root.add(holder);
  return {
    object: root,
    update: (f) => {
      const head = root.userData.head as THREE.Matrix4 | undefined, from = (p.from as number) ?? -1e9;
      root.visible = !!head && f >= from;
      if (!head) return;
      head.decompose(holder.position, holder.quaternion, holder.scale);
      piece.position.set(...((p.offset ?? [0.22, 1.9, 0.36]) as [number, number, number]));
      const out = new THREE.Vector3(-0.78, -0.35, 0.56).normalize();   // the slice's own outward side
      const face = new THREE.Vector3(0.1, 0.72, 0.69).normalize();
      piece.quaternion.setFromUnitVectors(out, face).premultiply(new THREE.Quaternion().setFromAxisAngle(face, 1.15));
      piece.scale.setScalar(1.25);
      const age = f - ((p.drop as number) ?? 1e9);
      if (age > 0) { piece.position.x += 0.07 * age; piece.position.y -= 0.016 * age * age; piece.position.z += 0.02 * age; piece.rotateZ(-0.16 * age); piece.rotateX(0.07 * age); }
    },
  };
};

// ---------------------------------------------------------------- armchair
const chintz = () => {
  const { canvas, ctx } = makeCanvas(256, 256), r = rng(517);
  ctx.fillStyle = "#8a5a86"; ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 40; i++) {
    const x = r() * 256, y = r() * 256;
    ctx.fillStyle = r() < 0.5 ? "#e8b8c8" : "#f0d8a0"; for (let k = 0; k < 5; k++) { ctx.beginPath(); ctx.arc(x + Math.cos(k * 1.256) * 8, y + Math.sin(k * 1.256) * 8, 6, 0, 7); ctx.fill(); }
    ctx.fillStyle = "#6a3a64"; ctx.beginPath(); ctx.arc(x, y, 4, 0, 7); ctx.fill();
    ctx.fillStyle = "#6a8a5a"; ctx.beginPath(); ctx.ellipse(x + 16, y + 10, 9, 4, 0.6, 0, 7); ctx.fill();
  }
  return toTexture(canvas, [1.5, 1.5]);
};
/** keys [{f, pos (floor point under the chair), rot (deg), ease, arc}]; anchor `seat` = top of the cushion */
export const buildArmchair = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, root = new THREE.Group(), cloth = std({ map: chintz(), roughness: 0.92 }), wood = flat("#5a3a28", 0.5);
  const soft = (w: number, h: number, d: number, x: number, y: number, z: number, r = 0.22) => mesh(root, new RoundedBoxGeometry(w, h, d, 3, r), cloth, x, y, z);
  soft(3.7, 0.7, 2.2, 0, 0.85, 0.05);
  soft(3.0, 0.45, 2.1, 0, 1.35, 0.14, 0.2);
  soft(3.7, 2.8, 0.55, 0, 2.6, -0.82, 0.26).rotation.x = -0.1;
  for (const s of [-1, 1]) {
    soft(0.5, 1.25, 2.2, s * 1.95, 1.55, 0.05, 0.22);
    const roll = mesh(root, new THREE.CylinderGeometry(0.32, 0.32, 2.2, 18), cloth, s * 1.98, 2.18, 0.05); roll.rotation.x = Math.PI / 2;
    soft(0.55, 1.35, 0.5, s * 1.75, 3.3, -0.66, 0.24).rotation.x = -0.1;
    for (const z of [-0.85, 0.95]) mesh(root, new THREE.CylinderGeometry(0.15, 0.09, 0.5, 10), wood, s * 1.65, 0.25, z);
  }
  const lace = mesh(root, new RoundedBoxGeometry(1.6, 0.8, 0.1, 2, 0.04), flat("#f6f2ea", 0.9), 0, 3.6, -0.57); lace.rotation.x = -0.1;
  const seat = new THREE.Object3D(); seat.position.set(0, 1.58, 0.15); root.add(seat);
  return {
    object: root, anchors: { seat },
    update: (f) => {
      along(keys, f, root.position);
      let i = 1;
      while (i < keys.length - 1 && f > keys[i].f) i++;
      const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
      const u = a === b ? 0 : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
      const r0 = a.rot ?? [0, 0, 0], r1 = b.rot ?? r0;
      root.rotation.set(...([0, 1, 2].map((n) => THREE.MathUtils.degToRad(r0[n] + (r1[n] - r0[n]) * u)) as [number, number, number]));
    },
  };
};

// ---------------------------------------------------------------- teacup (held: "handOf" + "hands": "R")
export const buildTeacup = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), cup = new THREE.Group(), china = std({ color: "#f8f4ec", roughness: 0.2, emissive: "#302c24", side: THREE.DoubleSide });
  root.add(cup);
  mesh(cup, new THREE.CylinderGeometry(0.34, 0.22, 0.46, 24, 1, true), china);
  mesh(cup, new THREE.CylinderGeometry(0.22, 0.22, 0.04, 24), china, 0, -0.22, 0);
  mesh(cup, new THREE.CircleGeometry(0.32, 24), flat("#a8682e", 0.3), 0, 0.17, 0).rotation.x = -Math.PI / 2;
  mesh(cup, new THREE.TorusGeometry(0.14, 0.04, 8, 18), china, 0.38, 0, 0);
  mesh(cup, new THREE.TorusGeometry(0.335, 0.025, 6, 24), flat("#c8667a", 0.4), 0, 0.2, 0).rotation.x = Math.PI / 2;
  const drops = Array.from({ length: 18 }, () => mesh(root, new THREE.SphereGeometry(0.07, 8, 6), flat("#b0783a", 0.2)));
  return {
    object: root,
    update: (f) => {
      const hands = root.userData.hands as THREE.Vector3[] | undefined, spillAt = (p.spillAt as number) ?? 1e9, age = f - spillAt;
      root.visible = !!hands;
      if (!hands) return;
      cup.position.copy(hands[0]).add(new THREE.Vector3(...((p.offset ?? [0, 0.18, 0.1]) as [number, number, number])));
      cup.rotation.z = age >= 0 ? Math.sin(Math.min(1, age / 8) * Math.PI) * 0.5 : Math.sin(f * 0.1) * 0.02;
      drops.forEach((d, i) => {
        d.visible = age >= 0 && age < 24;
        const a = hash01(i, 3) * 6.28, v = 0.03 + 0.07 * hash01(i, 4);
        d.position.copy(cup.position).add(new THREE.Vector3(Math.cos(a) * v * age, 0.25 + (0.1 + 0.16 * hash01(i, 5)) * age - 0.014 * age * age, Math.sin(a) * v * age));
      });
    },
  };
};

// ---------------------------------------------------------------- birds (a flock that bursts apart in feathers)
/** pos = middle of the flock, hitAt = frame the ball goes through it */
export const buildBirds = (p: Record<string, any>, seed: number): Vfx => {
  const at = p.pos as [number, number, number], n = (p.n as number) ?? 7, hitAt = (p.hitAt as number) ?? 1e9, size = (p.size as number) ?? 1;
  const root = new THREE.Group(), body = flat("#f4f2ee", 0.7), wing = flat("#c8ccd8", 0.8), beak = flat("#f0a030", 0.5), black = flat("#141418", 0.4);
  const flock = Array.from({ length: n }, (_, i) => {
    const g = new THREE.Group(); root.add(g);
    const b = mesh(g, new THREE.SphereGeometry(0.36, 16, 12), body); b.scale.set(0.85, 0.8, 1.3);
    mesh(g, new THREE.SphereGeometry(0.24, 14, 10), body, 0, 0.2, 0.42);
    const k = mesh(g, new THREE.ConeGeometry(0.08, 0.24, 8), beak, 0, 0.17, 0.72); k.rotation.x = Math.PI / 2;
    for (const s of [-1, 1]) mesh(g, new THREE.SphereGeometry(0.05, 8, 6), black, s * 0.15, 0.27, 0.56);
    const tail = mesh(g, new THREE.ConeGeometry(0.2, 0.5, 4), wing, 0, 0.02, -0.62); tail.rotation.x = -Math.PI / 2;
    const wings = [-1, 1].map((s) => { const piv = new THREE.Group(); piv.position.set(s * 0.24, 0.08, 0); g.add(piv); const w = mesh(piv, new THREE.SphereGeometry(0.42, 12, 8), wing, s * 0.4, 0, -0.05); w.scale.set(1.25, 0.12, 0.6); return piv; });
    const h = (k2: number) => hash01(seed + i * 13, k2);
    return { g, wings, home: new THREE.Vector3((h(1) - 0.5) * 5.5, (h(2) - 0.5) * 2.6, (h(3) - 0.5) * 2), h };
  });
  const vane = new THREE.Shape(); vane.moveTo(0, -0.42); vane.bezierCurveTo(0.24, -0.24, 0.22, 0.24, 0.03, 0.52); vane.bezierCurveTo(-0.16, 0.3, -0.2, -0.06, -0.08, -0.14); vane.lineTo(-0.17, -0.2); vane.bezierCurveTo(-0.12, -0.3, -0.06, -0.38, 0, -0.42);
  const vaneGeo = new THREE.ShapeGeometry(vane, 8), pale = [new THREE.MeshBasicMaterial({ color: "#dcd8d0", side: THREE.DoubleSide }), new THREE.MeshBasicMaterial({ color: "#aab2c2", side: THREE.DoubleSide })];
  const quill = new THREE.MeshBasicMaterial({ color: "#8a8f9c" });
  const feathers = Array.from({ length: 54 }, (_, i) => { const g = new THREE.Group(); g.add(new THREE.Mesh(vaneGeo, pale[i % 3 ? 0 : 1])); g.add(new THREE.Mesh(new THREE.BoxGeometry(0.025, 1.12, 0.012), quill)); root.add(g); return g; });
  return {
    object: root,
    update: (f) => {
      const age = f - hitAt;
      for (const q of flock) {
        const out = q.home.clone().setZ(q.home.z * 0.4).normalize(), k = age > 0 ? 1 - Math.pow(0.86, age) : 0;
        q.g.position.set(at[0] + q.home.x * size + Math.min(f, hitAt) * 0.03 + out.x * k * 4.5, at[1] + q.home.y * size + Math.sin(f * 0.2 + q.h(4) * 6) * 0.15 + out.y * k * 3 - (age > 0 ? age * 0.02 : 0), at[2] + q.home.z + out.z * k * 2);
        q.g.scale.setScalar(size);
        q.g.rotation.set(age > 0 ? Math.sin(age * 0.5 + q.h(5) * 6) * 0.9 : 0, Math.PI / 2 - 0.9 + (age > 0 ? age * 0.25 * (q.h(6) - 0.5) : 0), age > 0 ? Math.sin(age * 0.7) * 0.8 : 0);
        const flap = Math.sin(f * (age > 0 ? 1.5 : 0.75) + q.h(7) * 6) * 0.75;
        q.wings[0].rotation.z = -flap; q.wings[1].rotation.z = flap;
      }
      feathers.forEach((m, i) => {
        m.visible = age >= 0 && age < 70;
        const h = (k2: number) => hash01(seed + 500 + i, k2), a = h(1) * 6.28, sp = 0.18 + 0.55 * h(2), k = (1 - Math.pow(0.86, Math.max(0, age))) / 0.14;
        m.position.set(at[0] + Math.cos(a) * sp * k + Math.sin(f * 0.14 + i) * 0.25, at[1] + Math.sin(a) * sp * k * 0.7 - Math.max(0, age) * (0.015 + 0.03 * h(3)), at[2] + (h(4) - 0.5) * 2);
        m.rotation.set(Math.sin(f * 0.1 + i) * 0.5, Math.sin(f * 0.06 + h(5) * 6) * 0.7, h(5) * 6.28 + Math.sin(f * 0.17 + i * 2) * 0.5);
        m.scale.setScalar(size * (0.8 + 0.5 * h(6)));
      });
    },
  };
};

// ---------------------------------------------------------------- punchCloud (a fat cloud that gets a round hole)
export const buildPunchCloud = (p: Record<string, any>, seed: number): Vfx => {
  const at = p.pos as [number, number, number], R = (p.radius as number) ?? 5, hitAt = (p.hitAt as number) ?? 1e9;
  const root = new THREE.Group(), white = std({ color: "#ffffff", roughness: 1, emissive: "#c4d4ee", emissiveIntensity: 0.55 });
  const puffs = Array.from({ length: 64 }, (_, i) => {
    const h = (k: number) => hash01(seed + i, k), a = h(1) * 6.28, rr = Math.sqrt(h(2));
    const home = new THREE.Vector3(Math.cos(a) * rr * R * 1.45, Math.sin(a) * rr * R * 0.62, (h(3) - 0.5) * 1.6);
    const m = mesh(root, new THREE.SphereGeometry(R * (0.2 + 0.16 * h(4)), 18, 14), white); m.castShadow = false;
    return { m, home };
  });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.16, 10, 48), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0, depthWrite: false })); root.add(ring);
  return {
    object: root,
    update: (f) => {
      const age = f - hitAt, k = age > 0 ? 1 - Math.pow(0.78, age) : 0;
      root.position.set(at[0] + f * 0.008, at[1], at[2]);
      for (const q of puffs) {
        const d = Math.hypot(q.home.x, q.home.y), need = R * 0.5 + (q.m.geometry as THREE.SphereGeometry).parameters.radius;
        const push = d < need ? (need - d) * k : 0.3 * k, dir = d > 0.01 ? [q.home.x / d, q.home.y / d] : [1, 0];
        q.m.position.set(q.home.x + dir[0] * push, q.home.y + dir[1] * push, q.home.z);
      }
      ring.position.set(0, 0, 1.6);
      ring.scale.setScalar(R * (0.4 + Math.max(0, age) * 0.09));
      ring.material.opacity = age >= 0 && age < 14 ? 0.8 * (1 - age / 14) : 0;
    },
  };
};

// ---------------------------------------------------------------- shockRing (the air ripping at a kick)
export const buildShockRing = (p: Record<string, any>): Vfx => {
  const at = p.pos as [number, number, number], t0 = (p.t0 as number) ?? 0, R = (p.radius as number) ?? 5, root = new THREE.Group();
  root.position.set(...at);
  const additive = (color: string) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.018, 6, 72), additive("#fff6dc")); ring.rotation.x = 1.15; root.add(ring);
  const flash = sprite("#fff2c8", 1.3, 0); root.add(flash);
  const streaks = Array.from({ length: 15 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.ConeGeometry(0.035, 1, 5), additive("#fff6dc")); root.add(m);
    return { m, a: (i + hash01(i, 1) * 0.8) * 0.419, d: 0.5 + hash01(i, 2) * 0.6, len: 0.5 + hash01(i, 3) * 1.6, w: 0.4 + hash01(i, 4) };
  });
  return {
    object: root,
    update: (f) => {
      const age = f - t0, on = age >= 0 && age < 12, u = Math.max(0, age) / 12;
      root.visible = on;
      ring.scale.setScalar(0.3 + R * Math.sqrt(u)); ring.material.opacity = 0.5 * (1 - u);
      flash.scale.setScalar(1 + R * 0.4 * u); flash.material.opacity = age < 3 ? 1 - age / 3 : 0;
      for (const s of streaks) {
        const d = s.d + R * 0.75 * Math.sqrt(u);
        s.m.position.set(Math.cos(s.a) * d, Math.sin(s.a) * d, 0); s.m.rotation.z = s.a - Math.PI / 2;
        s.m.scale.set(s.w * (1 - u), s.len * (1 - u * 0.6), s.w * (1 - u)); s.m.material.opacity = 0.75 * (1 - u);
      }
    },
  };
};

// ---------------------------------------------------------------- splinters (boards and plaster thrown out of a break)
/** pos + spread = where they start, f0 = the frame of the break, up/out = launch speeds, floor = where they come to rest */
export const buildSplinters = (p: Record<string, any>, seed: number): Vfx => {
  const at = p.pos as [number, number, number], sp = (p.spread ?? [1, 0.2, 1]) as [number, number, number], n = (p.n as number) ?? 30;
  const f0 = (p.f0 as number) ?? 0, up = (p.up as number) ?? 0.3, out = (p.out as number) ?? 0.14, floor = (p.floor as number) ?? 0.08, G = 0.028;
  const cols = (p.colors as string[]) ?? ["#9c6a3e", "#8a5a34", "#b07a48", "#6a4428"], root = new THREE.Group();
  const bits = Array.from({ length: n }, (_, i) => {
    const h = (k: number) => hash01(seed + i * 31, k), big = h(12) < 0.3;
    const m = mesh(root, new THREE.BoxGeometry(big ? 0.34 : 0.13, 0.09, big ? 1.0 + h(1) * 0.5 : 0.25 + h(1) * 0.6), flat(cols[i % cols.length], 0.9));
    const a = h(2) * 6.28, v = new THREE.Vector3(Math.cos(a) * out * (0.3 + h(3)), up * (0.15 + h(4)), Math.sin(a) * out * (0.3 + h(5)));
    const base = new THREE.Vector3(at[0] + (h(6) - 0.5) * sp[0], at[1] + (h(7) - 0.5) * sp[1], at[2] + (h(8) - 0.5) * sp[2]);
    return { m, v, base, spin: new THREE.Vector3(h(9) - 0.5, h(10) - 0.5, h(11) - 0.5).multiplyScalar(0.6) };
  });
  return {
    object: root,
    update: (f) => {
      root.visible = f >= f0;
      for (const q of bits) {
        const land = (q.v.y + Math.sqrt(q.v.y * q.v.y + 2 * G * Math.max(0, q.base.y - floor))) / G, t = Math.min(Math.max(0, f - f0), land);
        q.m.position.copy(q.base).addScaledVector(q.v, t); q.m.position.y = Math.max(floor, q.base.y + q.v.y * t - (G / 2) * t * t);
        if (t < land) q.m.rotation.set(q.spin.x * t, q.spin.y * t, q.spin.z * t); else q.m.rotation.set(0, q.spin.y * 20, 0);
      }
    },
  };
};
