// funny-grasshopper: the loose things of the garage and what happens to them.
// `junkStorm`: mode "suck" pulls socks, papers, cloths and bottles from around the room into the mouth (needs
//   "mouthOf"); mode "blast" throws them out of it, with shock rings. t0 = start frame. "capFrom": [x,y,z] adds a cap
//   that leaves that point first (suck).
// `garageParts`: the sectional door in the opening of set `laundryGarage` and the washer's lid. They stay put until
//   t0, then tear off. "rattle": [[f, v]] shakes the door before that.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type P3 = [number, number, number];
const std = (color: string, rough = 0.7, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...o });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; p.add(o); return o; };

const paperTex = () => {
  const { canvas, ctx: g } = makeCanvas(128, 160);
  g.fillStyle = "#fbfaf4"; g.fillRect(0, 0, 128, 160); g.fillStyle = "#3a4a8a"; g.fillRect(12, 12, 70, 12);
  g.fillStyle = "#9098a8"; for (let y = 36; y < 150; y += 12) g.fillRect(12, y, 70 + ((y * 7) % 36), 4);
  return toTexture(canvas);
};

/** one loose thing, roughly 0.5 to 1 studs */
const thing = (kind: number, r: () => number, paper: THREE.Material) => {
  const g = new THREE.Group(), pick = (a: string[]) => a[Math.floor(r() * a.length)];
  if (kind === 0) { // sock
    const m = std(pick(["#f4f4f0", "#e8443c", "#2f8fd8", "#f2b428"]), 0.95);
    mesh(g, new THREE.CapsuleGeometry(0.14, 0.45, 4, 10), m, 0, 0.14, 0); mesh(g, new THREE.CapsuleGeometry(0.14, 0.25, 4, 10), m, 0.14, -0.17, 0).rotation.z = Math.PI / 2;
    for (const y of [0.3, 0.37]) mesh(g, new THREE.TorusGeometry(0.142, 0.022, 6, 18), std("#33343c"), 0, y, 0).rotation.x = Math.PI / 2;
  } else if (kind === 1) mesh(g, new THREE.BoxGeometry(0.66, 0.85, 0.012), paper);
  else if (kind === 2) { // folded cloth with a stripe
    mesh(g, new THREE.BoxGeometry(0.85, 0.16, 0.7), std(pick(["#ff8a30", "#7ac8a0", "#c070d8", "#f4e8d0"]), 0.95));
    mesh(g, new THREE.BoxGeometry(0.87, 0.17, 0.14), std("#ffffff", 0.95), 0, 0, 0.16);
  } else if (kind === 3) { // detergent bottle
    const m = std(pick(["#1f6fe0", "#e8682c", "#2fae58"]), 0.35);
    mesh(g, new THREE.CylinderGeometry(0.24, 0.26, 0.75, 16), m); mesh(g, new THREE.CylinderGeometry(0.11, 0.11, 0.18, 12), std("#f8f8f8", 0.4), 0, 0.46, 0);
    mesh(g, new THREE.CylinderGeometry(0.262, 0.262, 0.34, 16, 1, true), std("#fff2a0", 0.6), 0, -0.03, 0);
  } else { // ball
    mesh(g, new THREE.SphereGeometry(0.3, 20, 16), std(pick(["#e83a3a", "#3ab0e8"]), 0.4)); mesh(g, new THREE.TorusGeometry(0.3, 0.035, 6, 24), std("#ffffff", 0.4));
  }
  return g;
};
const cap = () => {
  const g = new THREE.Group(), m = std("#1d6e8c", 0.7);
  mesh(g, new THREE.SphereGeometry(0.72, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), m);
  mesh(g, new THREE.CylinderGeometry(0.5, 0.5, 0.07, 24, 1, false, -Math.PI / 2, Math.PI), m, 0, 0.03, 0.55).scale.z = 1.25;
  mesh(g, new THREE.SphereGeometry(0.09, 10, 8), std("#f4f4f4"), 0, 0.72, 0);
  return g;
};

export const buildJunkStorm = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), r = rng(seed + 31), mode = (p.mode as string) ?? "suck", t0 = (p.t0 as number) ?? 0;
  const n = (p.count as number) ?? 34, paper = std("#ffffff", 0.9, { map: paperTex(), side: THREE.DoubleSide, emissive: "#303030" });
  const items = Array.from({ length: n }, (_, i) => {
    const g = thing(i % 5 === 4 && i % 2 ? 4 : i % 4, r, paper); root.add(g);
    const side = r() < 0.5 ? -1 : 1;
    return {
      g, delay: r() * 26, spin: new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.9), turns: 0.8 + r() * 1.4, ang: r() * Math.PI * 2,
      from: new THREE.Vector3(side * (2 + r() * 4.5), 0.15 + r() * r() * 6, -3.5 + r() * 6),
      vel: new THREE.Vector3(side * (0.15 + r() * 0.75), -0.12 + r() * 0.7, -0.15 + r() * 0.85), size: 0.75 + r() * 0.55,
    };
  });
  const hat = p.capFrom ? cap() : null;
  if (hat) root.add(hat);
  const rings: THREE.Mesh[] = [];
  if (mode === "blast") for (let i = 0; i < 5; i++) {
    const m = new THREE.Mesh(new THREE.TorusGeometry(1, i % 2 ? 0.035 : 0.085, 8, 72), new THREE.MeshBasicMaterial({ color: i % 2 ? "#9fe4ff" : "#ffffff", transparent: true, depthWrite: false }));
    root.add(m); rings.push(m);
  }
  const lines: { m: THREE.Mesh; d: THREE.Vector3; o: number }[] = [];
  if (mode === "blast") {
    const mat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.85, depthWrite: false });
    for (let i = 0; i < 70; i++) {
      const a = r() * Math.PI * 2, d = new THREE.Vector3(Math.cos(a), Math.sin(a), 0.15 + r() * 0.9).normalize();
      const m = new THREE.Mesh(new THREE.ConeGeometry(0.02 + r() * 0.035, 1.1 + r() * 1.4, 5), mat);
      m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); root.add(m); lines.push({ m, d, o: r() });
    }
  }
  const flash = mode === "blast" ? new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, depthWrite: false })) : null;
  if (flash) root.add(flash);
  const local = new THREE.Vector3();
  const update = (f: number) => {
    const mouth = root.position;
    for (const it of items) {
      const t = f - t0 - (mode === "blast" ? it.delay * 0.22 : it.delay);
      if (mode === "suck") {
        const u = Math.min(1, Math.max(0, t / 20)), k = u * u;
        local.copy(it.from).sub(mouth);
        const ang = it.turns * Math.PI * k;
        local.applyAxisAngle(new THREE.Vector3(0, 0, 1), ang).multiplyScalar(1 - k);
        local.z += 0.5 * (1 - k);
        it.g.visible = u < 0.98; it.g.scale.setScalar(it.size * (u > 0.75 ? Math.max(0.05, 1 - (u - 0.75) * 4) : 1));
        it.g.position.copy(local);
      } else {
        const u = Math.max(0, t);
        it.g.visible = t >= 0; it.g.scale.setScalar(it.size * Math.min(1, 0.3 + u * 0.2));
        it.g.position.copy(it.vel).multiplyScalar(u * 0.8); it.g.position.y -= 0.007 * u * u;
        it.g.position.y = Math.max(it.g.position.y, 0.15 - mouth.y);
      }
      it.g.rotation.set(it.ang + it.spin.x * Math.max(0, t), it.spin.y * Math.max(0, t), it.spin.z * Math.max(0, t));
    }
    if (hat) {
      const u = Math.min(1, Math.max(0, (f - ((p.capAt as number) ?? t0)) / 17)), k = u * u * (3 - 2 * u);
      local.fromArray(p.capFrom as P3).sub(mouth);
      hat.visible = f >= ((p.capAt as number) ?? t0) && u < 0.98;
      hat.position.copy(local).multiplyScalar(1 - k); hat.position.y += Math.sin(Math.PI * k) * 1.1;
      hat.rotation.set(k * 1.2, k * 5, k * 2.2); hat.scale.setScalar(u > 0.8 ? Math.max(0.1, 1 - (u - 0.8) * 4.5) : 1);
    }
    for (const l of lines) {
      const u = ((f - t0) / 8 + l.o) % 1;
      l.m.visible = f >= t0 + 2 && f < t0 + 46;
      l.m.position.copy(l.d).multiplyScalar(1.3 + u * 5.5); l.m.scale.set(1, 0.4 + u, 1);
    }
    if (flash) { const u = (f - t0) / 7; flash.visible = u >= 0 && u < 1; flash.scale.setScalar(0.1 + u * 1.2); (flash.material as THREE.MeshBasicMaterial).opacity = 0.45 * (1 - u); }
    rings.forEach((m, i) => {
      const u = ((f - t0) / 14 + i / 5) % 1;
      m.visible = f >= t0 && f < t0 + 48;
      m.position.set(0, 0, 0.4 + u * 5); m.scale.setScalar(0.5 + u * 7);
      (m.material as THREE.MeshBasicMaterial).opacity = 0.75 * (1 - u);
    });
  };
  update(0);
  return { object: root, update };
};

/** where the door and the washer lid sit in set `laundryGarage` */
export const DOOR = { x: 7.4, w: 7.4, h: 7.4, z: -5.45 };
export const LID = { x: -1.55, y: 4.86, z: -4.05 };

export const buildGarageParts = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group(), r = rng(seed + 47), t0 = (p.t0 as number) ?? 1e9;
  const white = std("#e9ecf0", 0.55), rib = std("#c6ccd6", 0.55), glass = std("#a8d4f4", 0.1, { emissive: "#3a6488", emissiveIntensity: 0.6 }), steel = std("#8a8f98", 0.35, { metalness: 0.7 });
  const ph = DOOR.h / 4;
  const panels = Array.from({ length: 4 }, (_, i) => {
    const g = new THREE.Group(); root.add(g);
    mesh(g, new THREE.BoxGeometry(DOOR.w, ph - 0.05, 0.22), white);
    for (let k = 0; k < 4; k++) {
      const x = -DOOR.w / 2 + (k + 0.5) * (DOOR.w / 4);
      if (i === 3) { mesh(g, new THREE.BoxGeometry(DOOR.w / 4 - 0.5, ph - 0.7, 0.06), rib, x, 0, 0.12); mesh(g, new THREE.BoxGeometry(DOOR.w / 4 - 0.7, ph - 0.9, 0.06), glass, x, 0, 0.15); }
      else { mesh(g, new THREE.BoxGeometry(DOOR.w / 4 - 0.4, ph - 0.55, 0.07), rib, x, 0, 0.12); mesh(g, new THREE.BoxGeometry(DOOR.w / 4 - 0.75, ph - 0.9, 0.07), white, x, 0, 0.14); }
    }
    for (const s of [-1, 1]) mesh(g, new THREE.BoxGeometry(0.18, 0.4, 0.12), steel, s * (DOOR.w / 2 - 0.25), ph * 0.45, 0.14);
    if (i === 1) mesh(g, new THREE.BoxGeometry(1.1, 0.14, 0.18), steel, 0, 0.3, 0.2);
    const home = new THREE.Vector3(DOOR.x, ph * (i + 0.5), DOOR.z);
    return { g, home, vel: new THREE.Vector3((r() - 0.3) * 0.5, 0.05 + i * 0.12 + r() * 0.2, -0.55 - r() * 0.4), spin: new THREE.Vector3(r() - 0.3, (r() - 0.5) * 0.5, (r() - 0.5) * 0.45), delay: (3 - i) * 0.8 };
  });
  const lid = new THREE.Group(); root.add(lid);
  mesh(lid, new THREE.BoxGeometry(2.6, 0.16, 1.7), std("#dfe2e8", 0.3, { metalness: 0.3 }));
  mesh(lid, new THREE.BoxGeometry(1.7, 0.06, 1.0), glass, 0, 0.1, 0);
  const update = (f: number) => {
    let shake = 0;
    for (const [a, v] of (p.rattle ?? []) as number[][]) if (f >= a) shake = v;
    panels.forEach((q, i) => {
      const t = Math.max(0, f - t0 - q.delay);
      q.g.position.copy(q.home).addScaledVector(q.vel, t);
      q.g.position.y -= 0.006 * t * t; q.g.position.z += shake * Math.sin(f * 2.3 + i * 1.7) * 0.1 * (t ? 0 : 1);
      q.g.rotation.set(q.spin.x * t * 0.16, q.spin.y * t * 0.16, q.spin.z * t * 0.16 + (t ? 0 : shake * Math.sin(f * 1.9 + i) * 0.006));
    });
    const t = Math.max(0, f - t0);
    lid.position.set(LID.x - 0.16 * t, LID.y + 0.62 * t - 0.012 * t * t, LID.z + 0.1 * t);
    lid.rotation.set(-t * 0.21 + (t ? 0 : shake * Math.abs(Math.sin(f * 1.7)) * -0.1), 0, t * 0.1);
  };
  update(0);
  return { object: root, update };
};
