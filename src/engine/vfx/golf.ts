// Golf effects: `golfBall` (keyed flight with arcs and a light trail) and `moon` (a cratered moon that can be hit:
// flash, cracks and flying chunks from the frame `hitAt`; its struck face always turns to the camera). Stateless.
import * as THREE from "three";
import { ease } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from "./index";

type K = { f: number; pos: [number, number, number]; ease?: string; arc?: number; scale?: number };
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));
const sprite = (color: string, gain: number, opacity = 1) => new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: new THREE.Color(color).multiplyScalar(gain), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, fog: false }));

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

export const buildGolfBall = (p: Record<string, any>): Vfx => {
  const keys: K[] = p.keys, R = (p.radius as number) ?? 0.2, root = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 20, 14), new THREE.MeshStandardMaterial({ color: "#f6f4ee", roughness: 0.35, emissive: "#f6f4ee", emissiveIntensity: 0.45 }));
  ball.castShadow = true; root.add(ball);
  const trail = Array.from({ length: (p.trail as number) ?? 14 }, (_, i, all?: unknown) => { const s = sprite(p.trailColor ?? "#dfe8ff", 1.2, 0); root.add(s); return s; });
  const tmp = new THREE.Vector3();
  return {
    object: root,
    update: (f) => {
      const s = along(keys, f, ball.position);
      ball.scale.setScalar(s);
      const head = ball.position.clone();
      along(keys, f - 1, tmp);
      const speed = head.distanceTo(tmp);
      trail.forEach((t, i) => {
        const lag = (i + 1) * 0.35;
        along(keys, f - lag, t.position);
        const k = 1 - (i + 1) / (trail.length + 1);
        t.scale.setScalar(R * s * 3.2 * k);
        t.material.opacity = Math.min(1, Math.max(0, speed - 0.25)) * 0.6 * k;
      });
    },
  };
};

const moonTexture = (cracked: boolean) => {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
  const g = c.getContext("2d")!, r = rng(505);
  g.fillStyle = "#d8d4c4"; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(110,108,112,${0.14 + r() * 0.2})`; g.beginPath(); g.ellipse(r() * 1024, 80 + r() * 350, 30 + r() * 90, 20 + r() * 55, r() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 170; i++) {
    const x = r() * 1024, y = r() * 512, rad = 3 + r() * r() * 30;
    g.fillStyle = "rgba(120,114,104,0.45)"; g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "rgba(255,252,238,0.75)"; g.lineWidth = rad * 0.16; g.beginPath(); g.arc(x, y, rad, 2.4, 5.6); g.stroke();
    g.strokeStyle = "rgba(70,66,60,0.55)"; g.beginPath(); g.arc(x, y, rad, -0.6, 2.2); g.stroke();
  }
  if (cracked) { // the dent and the cracks, centred on the face that the lens sees (u = 0.25)
    const cx = 256, cy = 236, rr = rng(9);
    g.lineCap = "round"; g.lineJoin = "round";
    const crack = (x: number, y: number, a: number, len: number, w: number) => {
      const pts: [number, number][] = [[x, y]];
      for (let k = 0; k < 7; k++) { a += (rr() - 0.5) * 0.9; x += Math.cos(a) * len / 7; y += Math.sin(a) * len / 7; pts.push([x, y]); }
      for (const [col, extra, dy] of [["rgba(255,250,225,0.9)", 1.5, 3], ["#2a1e1c", 0, 0]] as const)
        for (let k = 1; k < pts.length; k++) { g.strokeStyle = col; g.lineWidth = w * (1 - k / 8.5) + extra; g.beginPath(); g.moveTo(pts[k - 1][0], pts[k - 1][1] + dy); g.lineTo(pts[k][0], pts[k][1] + dy); g.stroke(); }
      return pts;
    };
    for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2 + rr() * 0.4; const pts = crack(cx, cy, a, 110 + rr() * 110, 15); crack(pts[3][0], pts[3][1], a + (i % 2 ? 0.9 : -0.9), 50 + rr() * 40, 7); }
    g.fillStyle = "#3a2c28"; g.beginPath(); g.arc(cx, cy, 34, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#fff6dc"; g.lineWidth = 9; g.beginPath(); g.arc(cx, cy, 40, 0, Math.PI * 2); g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};

export const buildMoon = (p: Record<string, any>, seed: number): Vfx => {
  const keys: K[] = p.keys, R = (p.radius as number) ?? 14, hitAt = (p.hitAt as number) ?? 1e9;
  const root = new THREE.Group(), face = new THREE.Group(); root.add(face);
  const geo = new THREE.SphereGeometry(R, 72, 48), n = geo.getAttribute("normal"), col = new Float32Array(n.count * 3);
  const L = new THREE.Vector3(-0.74, 0.42, 0.52).normalize(), v = new THREE.Vector3();
  for (let i = 0; i < n.count; i++) { // baked light, so the moon looks round in any scene
    const d = Math.max(0, v.fromBufferAttribute(n, i).dot(L)), k = 0.3 + 0.84 * Math.pow(d, 0.65);
    col.set([k, k, k * 1.04], i * 3);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const whole = moonTexture(false), broken = moonTexture(true);
  const mat = new THREE.MeshBasicMaterial({ map: whole, vertexColors: true, fog: false, color: (p.tint as string) ?? "#ffffff" });
  const ball = new THREE.Mesh(geo, mat); face.add(ball);
  const halo = sprite("#8ea6ff", 0.8, (p.halo as number) ?? 0.42); halo.scale.setScalar(R * 3.4); halo.position.z = -R * 0.6; face.add(halo);
  const flash = sprite("#fff2c0", 1.5, 0); flash.position.z = R * 1.05; face.add(flash);
  const rock = new THREE.MeshBasicMaterial({ color: "#a9a396", fog: false });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R, R * 0.045, 8, 72), new THREE.MeshBasicMaterial({ color: "#fff2c8", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  ring.position.z = R * 1.02; face.add(ring);
  const shards = Array.from({ length: (p.shards as number) ?? 0 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(R * (0.025 + 0.06 * hash01(i * 5 + 11, seed)), 0), rock); face.add(m); return m; });
  const bits = Array.from({ length: hitAt < 1e8 && hitAt > -1000 ? 22 : 0 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(R * (0.03 + 0.07 * hash01(i + 1, seed)), 0), rock); face.add(m); return m; });
  return {
    object: root,
    update: (f, camera) => {
      const s = along(keys, f, root.position);
      root.scale.setScalar(s);
      face.lookAt(camera.position);
      const t = f - hitAt;
      mat.map = t >= 0 || p.cracked ? broken : whole;
      ring.visible = t >= 0 && t < 16;
      ring.scale.setScalar(0.25 + Math.max(0, t) * 0.1);
      (ring.material as THREE.MeshBasicMaterial).opacity = ring.visible ? 0.8 * (1 - t / 16) : 0;
      shards.forEach((m, i) => { // loose pieces circling and trailing the falling moon
        const a = hash01(i * 7 + 5, seed) * Math.PI * 2 + f * 0.012 * (i % 2 ? 1 : -1), d = R * (1.08 + 0.3 * hash01(i * 7 + 6, seed));
        m.position.set(Math.cos(a) * d, Math.sin(a) * d * 0.9, R * (0.2 + 0.5 * hash01(i * 7 + 7, seed)));
        m.rotation.set(f * 0.05 + i, f * 0.03, i);
      });
      const jolt = t >= 0 && t < 14 ? Math.sin(t * 2.4) * R * 0.09 * (1 - t / 14) : 0;
      ball.position.set(jolt, jolt * 0.5, 0);
      flash.material.opacity = t >= 0 && t < 9 ? 0.9 * (1 - t / 9) : 0;
      flash.scale.setScalar(R * (0.4 + Math.max(0, t) * 0.09));
      bits.forEach((m, i) => {
        m.visible = t >= 0;
        const a = hash01(i * 3 + 2, seed) * Math.PI * 2, sp = R * (0.045 + 0.06 * hash01(i * 3 + 3, seed)), d = R * 0.15 + sp * Math.max(0, t);
        m.position.set(Math.cos(a) * d, Math.sin(a) * d - 0.004 * R * t * t, R * 1.02 + sp * 0.5 * Math.max(0, t));
        m.rotation.set(t * 0.2 + i, t * 0.13, i);
      });
    },
  };
};
