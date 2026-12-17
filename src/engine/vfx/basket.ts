// Basketball effects. `basketball`: a keyed ball (pos, `arc` of the arriving key = parabola height, `spin` turns).
// `hoop`: backboard, rim and a string net that moves. pos = centre of the rim; the board is behind it (-z).
//   shake: [{f, amp}] the rim and board rattle from frame f   bulge: keys 0..1 the net is stretched round a body
//   swish: [f] the net whips when something goes through
// Stateless: everything is a function of the frame.
import * as THREE from "three";
import { ease } from "../core/ease";
import type { Vfx } from "./index";

type K = { f: number; pos: [number, number, number]; ease?: string; arc?: number; spin?: number };
export const BALL_R = 0.52, RIM_R = 1.25;

const ballTexture = () => {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
  const g = c.getContext("2d")!;
  g.fillStyle = "#e0701f"; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 9000; i++) { g.fillStyle = i % 2 ? "rgba(120,45,5,0.25)" : "rgba(255,190,120,0.2)"; g.fillRect((i * 173) % 1024, (i * 71.7) % 512, 3, 3); }
  g.strokeStyle = "#1d120c"; g.lineWidth = 11;
  const h = (y: number) => { g.beginPath(); g.moveTo(0, y); g.lineTo(1024, y); g.stroke(); };
  h(256);
  for (const x of [0, 256, 512, 768, 1024]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  for (const [x0, dir] of [[128, 1], [640, 1], [384, -1], [896, -1]] as const) { g.beginPath(); g.moveTo(x0 - dir * 90, 0); g.bezierCurveTo(x0 + dir * 90, 140, x0 + dir * 90, 372, x0 - dir * 90, 512); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};

export const buildBasketball = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, root = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry((p.radius as number) ?? BALL_R, 36, 24), new THREE.MeshStandardMaterial({ map: ballTexture(), roughness: 0.6, emissive: "#3a1400", emissiveIntensity: 0.4 }));
  ball.castShadow = true; root.add(ball);
  return {
    object: root,
    update: (f) => {
      let i = 1;
      while (i < keys.length - 1 && f > keys[i].f) i++;
      const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
      const u = a === b ? 0 : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
      ball.position.fromArray(a.pos).lerp(new THREE.Vector3(...b.pos), u);
      ball.position.y += (b.arc ?? 0) * 4 * u * (1 - u);
      ball.rotation.x = -(((a.spin ?? 0) + ((b.spin ?? a.spin ?? 0) - (a.spin ?? 0)) * u) * Math.PI * 2);
    },
  };
};

const boardTexture = () => {
  const c = document.createElement("canvas"); c.width = 640; c.height = 384;
  const g = c.getContext("2d")!;
  g.fillStyle = "rgba(225,240,255,0.2)"; g.fillRect(0, 0, 640, 384);
  g.fillStyle = "rgba(255,255,255,0.16)"; g.beginPath(); g.moveTo(60, 0); g.lineTo(190, 0); g.lineTo(60, 384); g.lineTo(-70, 384); g.fill();
  g.strokeStyle = "rgba(255,255,255,0.95)"; g.lineWidth = 20; g.strokeRect(10, 10, 620, 364);
  g.lineWidth = 16; g.strokeRect(230, 180, 180, 160);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

export const buildHoop = (p: Record<string, any>): Vfx => {
  const pos = (p.pos as [number, number, number]) ?? [0, 8.4, -11.6], R = (p.radius as number) ?? RIM_R;
  const root = new THREE.Group(); root.position.set(...pos);
  const frame = new THREE.Group(); root.add(frame);   // board and support: rattles a little
  const rimG = new THREE.Group(); frame.add(rimG);    // rim and net: hinged at the board
  const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
  const steel = std({ color: "#9aa0ac", metalness: 0.6, roughness: 0.4 }), orange = std({ color: "#f0601c", roughness: 0.4, metalness: 0.3, emissive: "#501800" });
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; parent.add(m); return m; };
  const zb = -R - 0.35;
  const board = add(frame, new THREE.PlaneGeometry(5.2, 3.2), new THREE.MeshBasicMaterial({ map: boardTexture(), transparent: true, depthWrite: false }), 0, 1.15, zb);
  board.castShadow = false;
  for (const [w, h, x, y] of [[5.3, 0.12, 0, 2.77], [5.3, 0.16, 0, -0.47], [0.12, 3.3, -2.62, 1.15], [0.12, 3.3, 2.62, 1.15]] as const) add(frame, new THREE.BoxGeometry(w, h, 0.16), steel, x, y, zb - 0.02);
  add(frame, new THREE.BoxGeometry(0.5, 0.5, 3.4), steel, 0, 0.4, zb - 1.75);          // arm back to the wall
  for (const s of [-1, 1]) { const brace = add(frame, new THREE.CylinderGeometry(0.1, 0.1, 4.2, 10), steel, s * 1.2, 2.4, zb - 1.7); brace.rotation.set(0.85, 0, s * 0.3); }
  add(rimG, new THREE.BoxGeometry(0.9, 0.36, 0.45), orange, 0, -0.05, -R - 0.15);
  const rim = add(rimG, new THREE.TorusGeometry(R, 0.11, 14, 64), orange); rim.rotation.x = Math.PI / 2;

  const N = 14, L = 6, H = 1.75, cord = std({ color: "#f4f2ea", roughness: 0.7, emissive: "#46443c" });
  const geo = new THREE.CylinderGeometry(0.035, 0.035, 1, 6); geo.translate(0, 0.5, 0); geo.rotateX(Math.PI / 2); // runs along +z from the origin
  const segs: { m: THREE.Mesh; a: [number, number]; b: [number, number] }[] = [];
  for (let l = 0; l < L - 1; l++) for (let i = 0; i < N; i++) {
    // each knot links to the two knots half a step to either side on the next ring: a diamond mesh
    for (const d of [0, 1]) {
      const j = l % 2 ? (i + d) % N : (i - 1 + d + N) % N;
      segs.push({ m: add(rimG, geo, cord), a: [l, i], b: [l + 1, j] });
    }
  }
  const knot = (l: number, i: number, f: number, bulge: number, swish: number, out: THREE.Vector3) => {
    const t = l / (L - 1), a = ((i + (l % 2) * 0.5) / N) * Math.PI * 2;
    const slack = R * (1 - 0.42 * t + 0.07 * Math.pow(t, 3));
    const wide = R * (1 - 0.14 * t);
    const rad = slack + (wide - slack) * bulge;
    const sway = swish * t * t;
    return out.set(Math.cos(a) * rad * (1 - 0.3 * Math.abs(sway)) + sway * 0.5 * Math.sin(f * 1.4), -t * H * (1 - 0.12 * bulge) - 0.08 + Math.abs(sway) * 0.6 * t, Math.sin(a) * rad * (1 - 0.3 * Math.abs(sway)));
  };
  const shake: { f: number; amp: number }[] = p.shake ?? [], swishes: number[] = p.swish ?? [], bulgeKeys: { f: number; v: number }[] = p.bulge ?? [{ f: 0, v: 0 }];
  const value = (f: number) => {
    let i = 1;
    while (i < bulgeKeys.length - 1 && f > bulgeKeys[i].f) i++;
    const a = bulgeKeys[Math.max(0, i - 1)], b = bulgeKeys[Math.min(i, bulgeKeys.length - 1)];
    return a === b ? a.v : a.v + (b.v - a.v) * Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
  };
  const va = new THREE.Vector3(), vb = new THREE.Vector3();
  return {
    object: root,
    anchors: { rim: rimG },
    update: (f) => {
      let rattle = 0, hang = 0;
      for (const s of shake) if (f >= s.f) rattle += s.amp * Math.exp(-(f - s.f) / 9) * Math.sin((f - s.f) * 1.7);
      frame.rotation.z = rattle * 0.012; frame.position.y = rattle * 0.03;
      rimG.rotation.x = rattle * 0.08 + hang;
      let sw = 0;
      for (const s of swishes) if (f >= s) sw += Math.exp(-(f - s) / 7) * Math.sin(((f - s) / 9) * Math.PI);
      const bulge = value(f);
      for (const s of segs) {
        knot(s.a[0], s.a[1], f, bulge, sw, va); knot(s.b[0], s.b[1], f, bulge, sw, vb);
        s.m.position.copy(va); s.m.scale.set(1, 1, va.distanceTo(vb));
        s.m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), vb.sub(va).normalize());
      }
    },
  };
};
