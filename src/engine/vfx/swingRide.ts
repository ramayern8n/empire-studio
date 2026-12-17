// Chain swing ride (fairground "wave swinger"): a centre drum and lattice mast that stay on the ground, and a crown
// with chain seats that spins, flares outward and can lift off like a helicopter. Stateless: every frame comes from
// keyframe tracks. Anchors let actors, cameras and effects live in the ride's frame:
//   "rig"       the rotating frame at ground level (the hero seat, seat0, is at x 0, z = radius; it travels toward +x)
//   "seat0..N"  each seat plate (tilts with its chains, follows the lift)
// Params: angleKeys [{f, v (degrees), ease?}], flareKeys [{f, v}], liftKeys [{f, v}], heroFlare (0..1, how much of the
// flare seat0 takes), radius 8, pivot 15 (height of the chain tops), seats 10, riders (seat numbers with a blocky rider),
// riderFace, chains (extra foreground chains in the rotating frame: [{from:[x,y,z], to:[x,y,z]}]).
import * as THREE from "three";
import { evalTrack, type Key } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { headGeometry } from "../avatar/build";
import { headTexture } from "../avatar/outfits";
import type { Vfx } from "./index";

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const led = (hex: string, k = 1.7) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k) });
const mesh = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const UP = new THREE.Vector3(0, 1, 0);
const rod = (p: THREE.Object3D, mat: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, r = 0.08) => {
  const d = b.clone().sub(a), m = mesh(p, new THREE.CylinderGeometry(r, r, d.length(), 8), mat);
  m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(UP, d.normalize()); return m;
};

/** real links, alternately turned, from a to b */
const chain = (parent: THREE.Object3D, mat: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, size = 1) => {
  const d = b.clone().sub(a), len = d.length(), step = 0.36 * size, n = Math.max(2, Math.floor(len / step));
  const geo = new THREE.TorusGeometry(0.15 * size, 0.045 * size, 6, 10).scale(1, 1.6, 1);
  const im = new THREE.InstancedMesh(geo, mat, n);
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), turn = new THREE.Quaternion(), M = new THREE.Matrix4(), s = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < n; i++) {
    turn.setFromAxisAngle(UP, i % 2 ? Math.PI / 2 : 0);
    M.compose(a.clone().addScaledVector(d, (i + 0.5) / n), q.clone().multiply(turn), s);
    im.setMatrixAt(i, M);
  }
  im.castShadow = true; im.frustumCulled = false; parent.add(im);
  return im;
};

const drumTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(1024, 256), r = rng(77);
  const grd = g.createLinearGradient(0, 0, 0, 256); grd.addColorStop(0, "#dff6ff"); grd.addColorStop(1, "#5fb8e8");
  g.fillStyle = grd; g.fillRect(0, 0, 1024, 256);
  const fish = (x: number, y: number, s: number, col: string, dir: number) => {
    g.save(); g.translate(x, y); g.scale(dir * s, s); g.fillStyle = col;
    g.beginPath(); g.ellipse(0, 0, 34, 22, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(-28, 0); g.lineTo(-56, -22); g.lineTo(-56, 22); g.closePath(); g.fill();
    g.fillStyle = "#fff"; g.fillRect(-4, -20, 9, 40);
    g.beginPath(); g.arc(18, -5, 7, 0, 7); g.fill(); g.fillStyle = "#111"; g.beginPath(); g.arc(20, -5, 3.5, 0, 7); g.fill(); g.restore();
  };
  for (let i = 0; i < 9; i++) fish(60 + i * 114, 90 + r() * 80, 0.8 + r() * 0.6, ["#f07c1e", "#e8b020", "#e0483a"][i % 3], r() < 0.5 ? 1 : -1);
  for (let i = 0; i < 70; i++) { g.strokeStyle = "rgba(255,255,255,0.8)"; g.lineWidth = 2; g.beginPath(); g.arc(r() * 1024, r() * 256, 2 + r() * 7, 0, 7); g.stroke(); }
  for (let i = 0; i < 26; i++) { g.strokeStyle = ["#2f9a58", "#d8506a"][i % 2]; g.lineWidth = 7; g.lineCap = "round"; const x = r() * 1024; g.beginPath(); g.moveTo(x, 256); g.quadraticCurveTo(x + (r() - 0.5) * 60, 220, x + (r() - 0.5) * 30, 180 + r() * 40); g.stroke(); }
  return toTexture(c);
};

const buildBase = (parent: THREE.Object3D) => {
  const teal = std({ color: "#1f9fc0", roughness: 0.4 }), steel = std({ color: "#c8ccd8", roughness: 0.3, metalness: 0.6 });
  mesh(parent, new THREE.CylinderGeometry(3.3, 3.3, 2.2, 40, 1, true), std({ map: drumTexture(), roughness: 0.5 }), 0, 1.35, 0);
  for (const [y, rad, h, mat] of [[0.15, 3.5, 0.3, teal], [2.6, 3.5, 0.3, teal], [2.85, 2.7, 0.3, steel]] as const) mesh(parent, new THREE.CylinderGeometry(rad, rad, h, 40), mat, 0, y, 0);
  for (let i = 0; i < 44; i++) { const a = (i / 44) * Math.PI * 2; mesh(parent, new THREE.SphereGeometry(0.09, 8, 6), led(["#3cff8a", "#ffe04a", "#ff4ad8"][i % 3]), Math.sin(a) * 3.52, 2.6, Math.cos(a) * 3.52); }
  // lattice mast: four legs, cross braces and neon tubes
  const H = 13, W = 1.1, legs = [[-W, -W], [W, -W], [W, W], [-W, W]];
  for (const [x, z] of legs) rod(parent, steel, new THREE.Vector3(x, 2.8, z), new THREE.Vector3(x * 0.7, H, z * 0.7), 0.13);
  for (let k = 0; k < 7; k++) {
    const y0 = 2.9 + k * 1.42, y1 = y0 + 1.42, s = (y: number) => 1 - (0.3 * (y - 2.8)) / (H - 2.8);
    for (let i = 0; i < 4; i++) {
      const [ax, az] = legs[i], [bx, bz] = legs[(i + 1) % 4];
      rod(parent, led(k % 2 ? "#ff3fd0" : "#8a5cff", 1.5), new THREE.Vector3(ax * s(y0), y0, az * s(y0)), new THREE.Vector3(bx * s(y1), y1, bz * s(y1)), 0.07);
      rod(parent, led("#37e8ff", 1.1), new THREE.Vector3(ax * s(y0), y0, az * s(y0)), new THREE.Vector3(bx * s(y0), y0, bz * s(y0)), 0.05);
    }
  }
};

const buildCrown = (parent: THREE.Object3D, R: number, H: number) => {
  const gold = std({ color: "#e0a830", roughness: 0.4, metalness: 0.5 }), steel = std({ color: "#c8ccd8", roughness: 0.3, metalness: 0.6 });
  const { canvas: c, ctx: g } = makeCanvas(512, 64);
  for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "#fff1dc" : "#d8283a"; g.fillRect(i * 32, 0, 32, 64); }
  mesh(parent, new THREE.ConeGeometry(R + 1.2, 3.4, 40, 1, true), std({ map: toTexture(c), roughness: 0.6, side: THREE.DoubleSide }), 0, H + 2.1, 0);
  mesh(parent, new THREE.CylinderGeometry(R + 1.2, R + 1.2, 0.9, 40, 1, true), std({ color: "#5a2a9a", roughness: 0.5, side: THREE.DoubleSide }), 0, H + 0.2, 0);
  for (const y of [H - 0.2, H + 0.65]) { const t = mesh(parent, new THREE.TorusGeometry(R + 1.22, 0.09, 6, 60), gold, 0, y, 0); t.rotation.x = Math.PI / 2; }
  for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2; mesh(parent, new THREE.SphereGeometry(0.17, 8, 6), led(["#ffe04a", "#ff4ad8", "#37e8ff"][i % 3], 1.9), Math.sin(a) * (R + 1.3), H + 0.2, Math.cos(a) * (R + 1.3)); }
  mesh(parent, new THREE.CylinderGeometry(0.55, 0.55, 3.4, 16), steel, 0, H - 0.6, 0);
  mesh(parent, new THREE.SphereGeometry(0.55, 16, 10), gold, 0, H + 3.9, 0);
  rod(parent, gold, new THREE.Vector3(0, H + 4, 0), new THREE.Vector3(0, H + 5.4, 0), 0.08);
  box(parent, led("#ff3f5a", 1.3), 1.3, 0.7, 0.05, 0.7, H + 5, 0);
  for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; rod(parent, steel, new THREE.Vector3(0, H, 0), new THREE.Vector3(Math.sin(a) * R, H, Math.cos(a) * R), 0.12); }
};

/** one seat, origin at the middle of the seat plate; the rider faces +x (the way it travels) */
const buildSeat = () => {
  const g = new THREE.Group();
  const tube = std({ color: "#e4e8f2", roughness: 0.22, metalness: 0.75 }), plate = std({ color: "#7a4ac8", roughness: 0.45 }), pink = std({ color: "#e0529a", roughness: 0.5 });
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  box(g, plate, 1.5, 0.16, 2.0, 0, -0.08, 0);
  for (const z of [-1.08, 1.08]) {
    rod(g, tube, V(-0.8, -0.05, z), V(0.8, -0.05, z), 0.09);
    rod(g, tube, V(-0.8, -0.05, z), V(-0.95, 2.15, z), 0.09);
    rod(g, tube, V(-0.87, 1.0, z), V(0.6, 1.0, z), 0.08); // armrest
    rod(g, tube, V(0.6, 1.0, z), V(0.8, -0.05, z), 0.08);
  }
  for (const y of [-0.05]) for (const x of [-0.8, 0.8]) rod(g, tube, V(x, y, -1.08), V(x, y, 1.08), 0.09);
  rod(g, tube, V(-0.95, 2.15, -1.08), V(-0.95, 2.15, 1.08), 0.1);
  rod(g, tube, V(-0.87, 1.0, -1.08), V(-0.87, 1.0, 1.08), 0.07);
  const back = box(g, plate, 0.1, 0.95, 1.95, -0.92, 1.57, 0); back.rotation.z = 0.067;
  const stripe = box(g, pink, 0.12, 0.26, 1.7, -0.93, 1.57, 0); stripe.rotation.z = 0.067;
  for (const z of [-0.5, 0, 0.5]) mesh(g, new THREE.SphereGeometry(0.07, 8, 6), led("#ffe04a", 1.4), -1.0, 1.57, z);
  return g;
};

const SHIRTS = ["#3aa0d8", "#f0b43a", "#8a3ab8", "#46a862", "#e86a8a", "#2a5ac8"];
const SKINS = ["#e8c6a2", "#c98f66", "#8a5a3a", "#d7a07c"];
const buildRider = (k: number, face: string) => {
  const g = new THREE.Group(), shirt = std({ color: SHIRTS[k % SHIRTS.length], roughness: 0.85 }), pants = std({ color: "#33333c", roughness: 0.9 }), skin = std({ color: SKINS[k % SKINS.length], roughness: 0.75 });
  box(g, shirt, 0.8, 1.35, 1.3, -0.15, 0.7, 0);
  for (const z of [-0.33, 0.33]) { box(g, pants, 1.3, 0.5, 0.55, 0.45, 0.2, z); box(g, pants, 0.45, 1.2, 0.55, 1.0, -0.4, z); box(g, std({ color: "#f0ece4" }), 0.7, 0.3, 0.57, 1.12, -1.1, z); }
  for (const z of [-0.85, 0.85]) { const a = box(g, shirt, 0.42, 1.25, 0.42, 0.25, 1.0, z); a.rotation.z = 1.05; box(g, skin, 0.4, 0.4, 0.4, 0.82, 0.72, z); }
  const head = mesh(g, headGeometry(), std({ map: headTexture(SKINS[k % SKINS.length], face), roughness: 0.7 }), -0.15, 1.38, 0);
  head.rotation.y = Math.PI / 2; head.scale.setScalar(0.95);
  const hair = mesh(g, new THREE.SphereGeometry(0.66, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.75, 1), std({ color: ["#17120f", "#3a2418", "#7a3a22"][k % 3], roughness: 0.8 }), -0.2, 2.35, 0);
  hair.rotation.z = 0.12;
  return g;
};

type Track = { f: number; v: number; ease?: string }[];
const track = (keys: Track) => { const k = keys.map((q) => ({ ease: "linear", ...q })) as Key[]; return (f: number) => evalTrack(k, f); };

export const buildSwingRide = (p: Record<string, any>): Vfx => {
  const R: number = p.radius ?? 8, H: number = p.pivot ?? 15, N: number = p.seats ?? 10, seatY: number = p.seatY ?? 2.1, L = H - seatY;
  const angle = track(p.angleKeys ?? [{ f: 0, v: 0 }]), flare = track(p.flareKeys ?? [{ f: 0, v: 0 }]), lift = track(p.liftKeys ?? [{ f: 0, v: 0 }]);
  const root = new THREE.Group(), rig = new THREE.Group(), crown = new THREE.Group(), lifter = new THREE.Group();
  root.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  buildBase(root);
  root.add(rig); rig.add(lifter); lifter.add(crown);
  buildCrown(crown, R, H);
  const anchors: Record<string, THREE.Object3D> = { rig };
  const chainMat = std({ color: "#8a7a70", roughness: 0.4, metalness: 0.8 });
  const swings: THREE.Group[] = [];
  const riders: number[] = p.riders ?? [];
  const skip: number[] = p.skip ?? [];   // seat numbers left out (they would block a close camera)
  for (let i = 0; i < N; i++) {
    const spoke = new THREE.Group(); spoke.rotation.y = (i / N) * Math.PI * 2; lifter.add(spoke);
    const swing = new THREE.Group(); swing.position.set(0, H, R); spoke.add(swing); swings.push(swing);
    swing.visible = !skip.includes(i);
    for (const z of [-1, 1]) {
      chain(swing, chainMat, new THREE.Vector3(-0.1, 0, z * 0.3), new THREE.Vector3(0.45, -L + 1.0, z * 1.14));
      chain(swing, chainMat, new THREE.Vector3(-0.3, 0, z * 0.3), new THREE.Vector3(-0.93, -L + 2.15, z * 1.14));
    }
    const seat = buildSeat(); seat.position.y = -L; swing.add(seat);
    if (riders.includes(i)) seat.add(buildRider(i, p.riderFace ?? "bigHappy"));
    anchors["seat" + i] = seat;
  }
  for (const c of (p.chains ?? []) as { from: [number, number, number]; to: [number, number, number]; size?: number }[])
    chain(rig, chainMat, new THREE.Vector3(...c.from), new THREE.Vector3(...c.to), c.size ?? 1);
  // coloured light thrown by the crown on whatever is below
  for (const [col, a] of [["#ff5ad0", 0.3], ["#5aa8ff", 2.4], ["#ffc070", -1.6]] as const) {
    const l = new THREE.PointLight(col, p.glow ?? 60, 40, 2); l.position.set(Math.sin(a) * R * 0.9, 9, Math.cos(a) * R * 0.9); rig.add(l);
  }
  // speed streaks: thin glowing arcs circling outside the flying seats (streakKeys [{f, v}] 0..1)
  const streakK = track(p.streakKeys ?? [{ f: 0, v: 0 }]), streaks = new THREE.Group(), sr = rng(531);
  const streakMat = new THREE.MeshBasicMaterial({ color: "#bfe4ff", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  for (let i = 0; i < 46; i++) {
    const rad = 17 + sr() * 8, arc = 0.18 + sr() * 0.5;
    const m = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.025 + sr() * 0.035, 4, 24, arc), streakMat);
    m.rotation.x = Math.PI / 2; m.rotation.z = sr() * Math.PI * 2; m.position.y = 3 + sr() * 13; streaks.add(m);
  }
  lifter.add(streaks);
  const hero: number = p.heroFlare ?? 0.02;   // seat0 stays down: its rider's hands must reach the floor
  return {
    object: root,
    anchors,
    update: (f) => {
      rig.rotation.y = THREE.MathUtils.degToRad(angle(f));
      const t = flare(f), y = lift(f);
      lifter.position.y = y;
      const sk = streakK(f);
      streaks.visible = sk > 0.01; streakMat.opacity = 0.34 * sk;
      streaks.rotation.y = THREE.MathUtils.degToRad(angle(f) * 0.6);
      swings.forEach((s, i) => { s.rotation.x = -THREE.MathUtils.degToRad(i === 0 ? t * hero : t * (0.9 + 0.1 * Math.sin(i * 2.3 + f * 0.21))); });
      root.updateMatrixWorld(true);
    },
  };
};

/** sparks thrown off a point (hands scraping the floor). Params: pos, count, life (frames), speed, dir [x,y,z], rateKeys (0..1) */
export const buildSparks = (p: Record<string, any>, seed: number): Vfx => {
  const n: number = p.count ?? 70, life: number = p.life ?? 12, speed: number = p.speed ?? 0.45, dir = new THREE.Vector3(...((p.dir ?? [-1, 0.6, 0]) as [number, number, number])).normalize();
  const rate = track(p.rateKeys ?? [{ f: 0, v: 1 }]), r = rng(seed), g = new THREE.Group();
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffc040").multiplyScalar(1.7), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const sz: number = p.size ?? 1, geo = new THREE.BoxGeometry(0.028 * sz, 0.6, 0.028 * sz);   // size: thickness multiplier (default 1 = old look)
  const bits = Array.from({ length: n }, () => {
    const v = dir.clone().add(new THREE.Vector3((r() - 0.5) * 1.3, r() * 0.9, (r() - 0.5) * 1.5)).normalize().multiplyScalar(speed * (0.4 + r()));
    const m = new THREE.Mesh(geo, mat); g.add(m);
    return { m, v, off: r() * life };
  });
  const light = new THREE.PointLight("#ffb040", 0, 12, 2); light.position.y = 0.5; g.add(light);
  const vel = new THREE.Vector3();
  return {
    object: g,
    update: (f) => {
      const k = rate(f);
      light.intensity = (p.light ?? 5) * k;
      bits.forEach((b, i) => {
        const age = (f + b.off) % life;
        b.m.visible = i < n * k;
        vel.copy(b.v); vel.y -= 0.035 * age;
        b.m.position.copy(b.v).multiplyScalar(age); b.m.position.y = Math.max(0.03, b.m.position.y - 0.0175 * age * age);
        b.m.quaternion.setFromUnitVectors(UP, vel.clone().normalize());
        b.m.scale.set(1, Math.max(0.05, vel.length() * 1.4 * (1 - age / life)), 1);
      });
    },
  };
};
