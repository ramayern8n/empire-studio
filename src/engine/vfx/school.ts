// Effects of "aura zero": the number over a head, popping words, the DING ring, particle bursts, spaghetti, the pigeon,
// the aura scanner, giant gold zeros in the sky, a zero that falls, food held in the hands. All stateless: f + seed.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from ".";

type P = Record<string, any>;
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const backOut = (t: number) => { const x = clamp01(t) - 1; return 1 + 2.7 * x * x * x + 1.7 * x * x; };
const smooth = (t: number) => { const x = clamp01(t); return x * x * (3 - 2 * x); };
const V = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]);
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, glow = 0.1, roughness = 0.6, metalness = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const headPos = (o: THREE.Object3D, fallback: number[]) => {
  const m = o.userData.head as THREE.Matrix4 | undefined;
  return m ? new THREE.Vector3().setFromMatrixPosition(m) : V(fallback);
};

/** fat outlined lettering on a transparent canvas */
const textCanvas = (text: string, color: string, stroke = "#14101c", glow?: string) => {
  const c = document.createElement("canvas"), g = c.getContext("2d")!;
  const font = `900 190px "Arial Black", Arial, sans-serif`;
  g.font = font;
  c.width = Math.ceil(g.measureText(text).width) + 110; c.height = 300;
  g.font = font; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
  if (glow) { g.shadowColor = glow; g.shadowBlur = 40; }
  g.lineWidth = 40; g.strokeStyle = stroke; g.strokeText(text, c.width / 2, 158);
  g.shadowBlur = 0; g.fillStyle = color; g.fillText(text, c.width / 2, 158);
  return c;
};
const canvasTex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const label = (c: HTMLCanvasElement, height: number, onTop = true) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(c), transparent: true, depthWrite: false, depthTest: !onTop, fog: false, toneMapped: false }));
  s.scale.set(height * c.width / c.height, height, 1);
  s.renderOrder = 20;
  return s;
};

/** the aura number over a head (headOf) or at `pos`. `sticker`: it is a piece of cardboard, which falls at `fallAt`
 *  and shows `under`. `values`: [[frame, text, colour]] changes over time. */
export const buildAuraTag = (p: P): Vfx => {
  const g = new THREE.Group(), H = p.size ?? 1.5, up = p.up ?? 2.75;
  const states: [number, string, string][] = p.values ?? [[p.at ?? 0, p.text ?? "0", p.color ?? "#ffd23c"]];
  const sprites = states.map(([, t, c]) => label(textCanvas(t, c, "#14101c", c), H));
  sprites.forEach((s) => g.add(s));
  let card: THREE.Group | null = null;
  if (p.sticker) {
    card = new THREE.Group();
    const c = document.createElement("canvas"); c.width = 512; c.height = 256;
    const x = c.getContext("2d")!, r = rng(5);
    x.fillStyle = "#b98a52"; x.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 900; i++) { x.fillStyle = r() < 0.5 ? "rgba(90,55,20,0.18)" : "rgba(255,225,180,0.18)"; x.fillRect(r() * 512, r() * 256, 2 + r() * 14, 2); }
    x.font = `900 150px "Comic Sans MS", "Arial Black", sans-serif`; x.textAlign = "center"; x.textBaseline = "middle";
    x.fillStyle = "#1c1420"; x.save(); x.translate(256, 132); x.rotate(-0.035); x.fillText(p.sticker, 0, 0); x.restore();
    x.fillStyle = "rgba(235,235,215,0.85)"; for (const [tx, ty, a] of [[40, 26, -0.6], [472, 30, 0.55], [46, 232, 0.5]]) { x.save(); x.translate(tx, ty); x.rotate(a); x.fillRect(-55, -17, 110, 34); x.restore(); }
    const plate = new THREE.Mesh(new THREE.PlaneGeometry(H * 2.1, H * 1.05), new THREE.MeshBasicMaterial({ map: canvasTex(c), side: THREE.DoubleSide, toneMapped: false, depthTest: false }));
    plate.renderOrder = 21; card.add(plate); g.add(card);
  }
  const update = (f: number, camera: THREE.PerspectiveCamera) => {
    const at = headPos(g, p.pos ?? [0, 4.6, 0]); at.y = p.y ?? at.y + up; // "y": a fixed height, for somebody who sits and gets up
    let cur = -1; for (let i = 0; i < states.length; i++) if (f >= states[i][0]) cur = i;
    const gone = p.hideAt !== undefined && f >= p.hideAt;
    sprites.forEach((s, i) => {
      const show = !gone && i === cur && (!p.sticker || (p.fallAt !== undefined && f >= p.fallAt));
      s.visible = show;
      if (!show) return;
      const since = f - (p.sticker ? Math.max(states[i][0], p.fallAt) : states[i][0]), k = Math.max(0.01, backOut(since / 9)) * (1 + 0.035 * Math.sin(f * 0.16));
      const c = (s.material.map!.image as HTMLCanvasElement);
      s.scale.set(H * k * c.width / c.height, H * k, 1);
      s.position.copy(at); s.position.y += Math.sin(f * 0.09) * 0.08;
    });
    if (card) {
      const t = p.fallAt === undefined ? -1 : f - p.fallAt;
      card.visible = !gone && (t < 26);
      card.position.copy(at); card.position.y += Math.sin(f * 0.09) * 0.05;
      card.quaternion.copy(camera.quaternion);
      card.rotateZ(Math.sin(f * 0.05) * 0.03);
      if (t >= 0) { card.position.y -= 0.012 * t * t; card.position.x += 0.06 * t; card.rotateZ(-t * 0.11); }
    }
  };
  return { object: g, update };
};

/** a word that pops up, wobbles and fades: DING, ERROR, EXPELLED */
export const buildPopText = (p: P): Vfx => {
  const g = new THREE.Group(), H = p.size ?? 2, at = p.at ?? 0, dur = p.dur ?? 40;
  const s = label(textCanvas(p.text ?? "DING!", p.color ?? "#ffd23c", p.stroke ?? "#14101c", p.glow), H); g.add(s);
  const c = s.material.map!.image as HTMLCanvasElement;
  return { object: g, update: (f) => {
    const t = f - at; s.visible = t >= 0 && t < dur; if (!s.visible) return;
    const k = Math.max(0.01, backOut(t / 8)) * (p.grow ? 1 + t * 0.004 : 1);
    s.scale.set(H * k * c.width / c.height, H * k, 1);
    s.position.copy(headPos(g, p.pos ?? [0, 7, 0])); if (g.userData.head) s.position.add(V(p.offset ?? [0, 3.4, 0]));
    s.position.y += t * (p.rise ?? 0.012);
    s.material.rotation = (p.tilt ?? 0) + Math.sin(t * 0.5) * 0.04 * Math.exp(-t / 14);
    s.material.opacity = 1 - smooth((t - dur + 8) / 8);
  } };
};

/** gold rings and little stars bursting from a head or a point: the sound you can see */
export const buildDing = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), at = p.at ?? 0, color = p.color ?? "#ffd23c", r = rng(seed);
  const rings = [0, 7, 14].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 80), new THREE.MeshBasicMaterial({ color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); g.add(m); return m; });
  const shape = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2 - Math.PI / 2, rad = i % 2 ? 0.14 : 0.36; const x = Math.cos(a) * rad, y = -Math.sin(a) * rad; if (i) shape.lineTo(x, y); else shape.moveTo(x, y); }
  const geo = new THREE.ShapeGeometry(shape), mat = new THREE.MeshBasicMaterial({ color: "#fff2a8", side: THREE.DoubleSide, fog: false, toneMapped: false, transparent: true, depthWrite: false });
  const stars = Array.from({ length: p.stars ?? 16 }, (_, i) => { const m = new THREE.Mesh(geo, mat); g.add(m); return { m, a: (i / (p.stars ?? 16)) * Math.PI * 2 + r() * 0.3, v: 0.7 + r() * 0.6, s: 0.6 + r() * 0.8, spin: (r() - 0.5) * 0.3 }; });
  return { object: g, update: (f, camera) => {
    const c = headPos(g, p.pos ?? [0, 5, 0]); if (g.userData.head) c.y += p.up ?? 0.7;
    rings.forEach((m, i) => { const t = (f - at - i * 4) / 22; m.visible = t >= 0 && t < 1; if (!m.visible) return; m.position.copy(c); m.quaternion.copy(camera.quaternion); m.scale.setScalar((0.5 + t * (p.radius ?? 4.5))); (m.material as THREE.MeshBasicMaterial).opacity = 1 - t; });
    for (const s of stars) {
      const t = (f - at) / 30; s.m.visible = t >= 0 && t < 1; if (!s.m.visible) continue;
      const d = (1 - Math.pow(1 - t, 3)) * (p.radius ?? 4.5) * 0.75 * s.v;
      s.m.quaternion.copy(camera.quaternion);
      s.m.position.copy(c).add(new THREE.Vector3(Math.cos(s.a) * d, Math.sin(s.a) * d, 0.4).applyQuaternion(camera.quaternion));
      s.m.scale.setScalar(s.s * (1 - t * t)); s.m.rotateZ(f * s.spin);
    }
  } };
};

/** particles thrown from a point with gravity: glass, confetti, spaghetti, feathers, rubble. `rain`: they fall from a box */
export const buildBurst = (p: P, seed: number): Vfx => {
  const r = rng(seed), g = new THREE.Group(), at = p.at ?? 0, n = p.count ?? 60, colors: string[] = p.colors ?? ["#ffffff"];
  const size = p.size ?? 0.18, kind = p.kind ?? "box";
  const geo = kind === "disc" ? new THREE.SphereGeometry(size * 0.6, 8, 6) : kind === "strip" ? new THREE.BoxGeometry(size * 3, size * 0.4, size * 0.4) : kind === "flat" ? new THREE.BoxGeometry(size * 1.6, size * 0.08, size) : new THREE.BoxGeometry(size, size, size);
  const mats = colors.map((c) => flat(c, p.glow ?? 0.3, 0.5));
  const origin = V(p.pos ?? [0, 5, 0]);
  const parts = Array.from({ length: n }, (_, i) => {
    const m = new THREE.Mesh(geo, mats[i % mats.length]); m.castShadow = false; g.add(m);
    const a = r() * Math.PI * 2, up = r() * 2 - (p.down ? 1.7 : 0.6), sp = (p.speed ?? 0.3) * (0.3 + r() * 0.9);
    return { m, v: new THREE.Vector3(Math.cos(a) * sp, up * sp, Math.sin(a) * sp), rot: [r() * 6, r() * 6, r() * 6], spin: [(r() - 0.5) * 0.4, (r() - 0.5) * 0.4, (r() - 0.5) * 0.4], delay: r() * (p.spread ?? 0), box: [(r() - 0.5), r(), (r() - 0.5)] };
  });
  return { object: g, update: (f) => {
    const gr = p.gravity ?? 0.016, floor = p.floor ?? 0.08, area = p.area ?? [14, 4, 8];
    for (const q of parts) {
      const t = f - at - q.delay; q.m.visible = t >= 0 && t < (p.life ?? 999); if (!q.m.visible) continue;
      let y: number;
      if (p.rain) { y = origin.y + q.box[1] * area[1] - t * (0.09 + Math.abs(q.v.y) * 0.2); q.m.position.set(origin.x + q.box[0] * area[0] + Math.sin(t * 0.09 + q.rot[0]) * 0.4, y, origin.z + q.box[2] * area[2]); }
      else {
        const drag = (1 - Math.exp(-t * 0.05)) / 0.05;
        y = origin.y + q.v.y * t - 0.5 * gr * t * t;
        q.m.position.set(origin.x + q.v.x * drag, Math.max(floor, y), origin.z + q.v.z * drag);
      }
      const rest = y <= floor;
      q.m.rotation.set(rest ? 0 : q.rot[0] + q.spin[0] * t, q.rot[1] + (rest ? 0 : q.spin[1] * t), rest ? 0 : q.rot[2] + q.spin[2] * t);
      if (p.rain && rest) q.m.position.y = floor;
    }
  } };
};

/** a plate of spaghetti on a tray, flying from `from` to `to` between `at` and `at + dur` */
export const buildTrayFly = (p: P): Vfx => {
  const g = new THREE.Group(), tray = new THREE.Group(); g.add(tray);
  tray.add(new THREE.Mesh(new RoundedBoxGeometry(1.9, 0.14, 1.35, 2, 0.05), flat("#e2574c", 0.15)));
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.4, 0.14, 24), flat("#f8f6f0", 0.2)); plate.position.y = 0.14; tray.add(plate);
  const noodle = flat("#f6cf5a", 0.25), r = rng(41);
  for (let i = 0; i < 26; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.14 + r() * 0.2, 0.035, 6, 20), noodle); t.position.set((r() - 0.5) * 0.3, 0.24 + r() * 0.24, (r() - 0.5) * 0.3); t.rotation.set(Math.PI / 2 + (r() - 0.5), 0, r() * 3); tray.add(t); }
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.19, 14, 10), flat("#8a3a20", 0.15)); ball.position.y = 0.56; tray.add(ball);
  return { object: g, update: (f) => {
    const u = (f - (p.at ?? 0)) / (p.dur ?? 20), a = V(p.from ?? [6, 5, 0]), b = V(p.to ?? [0, 0.1, 2]);
    tray.visible = u >= 0 && (p.hideAt === undefined || f < p.hideAt);
    const k = clamp01(u);
    tray.position.lerpVectors(a, b, k); tray.position.y += Math.sin(k * Math.PI) * (p.arc ?? 3);
    tray.rotation.set(k < 1 ? u * 7 : 0, k * 2, k < 1 ? u * 5 : 0.12);
  } };
};

/** spaghetti draped over the head of `headOf`, from frame `at`, with sauce and a meatball */
export const buildSpaghetti = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), wig = new THREE.Group(); wig.matrixAutoUpdate = false; g.add(wig);
  const r = rng(seed), noodle = flat("#f6cf5a", 0.3, 0.45), sauce = flat("#c8321e", 0.25, 0.35);
  const top = p.top ?? 2.02;
  for (let i = 0; i < 46; i++) {
    const a = r() * Math.PI * 2, rad = 0.2 + r() * 0.5, hang = 0.3 + r() * 1.15, dx = Math.sin(a), dz = Math.cos(a);
    const front = dz > 0.55 && Math.abs(dx) < 0.55;   // keep the face readable
    const out = 0.78 + r() * 0.14;
    const pts = [new THREE.Vector3(dx * rad * 0.3, top + 0.06 + r() * 0.14, dz * rad * 0.3), new THREE.Vector3(dx * out * 0.75, top - 0.05, dz * out * 0.7), new THREE.Vector3(dx * out * 1.05 + (r() - 0.5) * 0.2, top - (front ? 0.35 : 0.4 + hang * 0.45), dz * out * 0.95), new THREE.Vector3(dx * out * 1.06 + (r() - 0.5) * 0.3, top - (front ? 0.5 + r() * 0.2 : 0.4 + hang), dz * out * 0.98)];
    wig.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 18, 0.042, 5), noodle));
  }
  for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.14 + r() * 0.16, 12, 8), sauce); s.position.set((r() - 0.5) * 0.9, top + 0.12 - r() * 0.08, (r() - 0.5) * 0.8); s.scale.y = 0.4; wig.add(s); }
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.27, 16, 12), flat("#8a3a20", 0.2)); ball.position.set(0.12, top + 0.36, 0.05); wig.add(ball);
  return { object: g, update: (f) => {
    const m = g.userData.head as THREE.Matrix4 | undefined;
    wig.visible = !!m && f >= (p.at ?? 0) && (p.hideAt === undefined || f < p.hideAt);
    if (m) wig.matrix.copy(m);
    wig.matrixWorldNeedsUpdate = true;
  } };
};

/** a pigeon flying along `keys` [{f, pos}]; at `bonkAt` it hits something nobody sees and tumbles down */
export const buildPigeon = (p: P): Vfx => {
  const g = new THREE.Group(), bird = new THREE.Group(); g.add(bird);
  const body = flat("#9aa4b8", 0.12), dark = flat("#5a647c", 0.1), beak = flat("#f2a23a", 0.25), neck = flat("#5aa890", 0.2, 0.3, 0.3);
  const mk = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = bird) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; parent.add(o); return o; };
  mk(new RoundedBoxGeometry(0.85, 0.75, 1.35, 3, 0.3), body, 0, 0, 0);
  mk(new RoundedBoxGeometry(0.5, 0.3, 0.55, 2, 0.1), neck, 0, 0.3, 0.52);
  mk(new RoundedBoxGeometry(0.58, 0.55, 0.55, 3, 0.2), body, 0, 0.68, 0.68);
  mk(new THREE.ConeGeometry(0.13, 0.36, 8), beak, 0, 0.62, 1.08).rotation.x = Math.PI / 2;
  const eyeW = flat("#ffffff", 0.5), eyeB = flat("#0c0a10", 0);
  const eyes = [-1, 1].map((s) => { mk(new THREE.SphereGeometry(0.13, 12, 10), eyeW, s * 0.26, 0.77, 0.83); return mk(new THREE.SphereGeometry(0.07, 10, 8), eyeB, s * 0.31, 0.77, 0.92); });
  mk(new THREE.BoxGeometry(0.6, 0.12, 0.6), dark, 0, 0.05, -0.85).rotation.x = 0.25;
  const wings = [-1, 1].map((s) => { const w = new THREE.Group(); w.position.set(s * 0.4, 0.16, 0); bird.add(w); mk(new RoundedBoxGeometry(1.15, 0.12, 0.8, 2, 0.05), dark, s * 0.55, 0, -0.05, w); return w; });
  for (const s of [-1, 1]) mk(new THREE.BoxGeometry(0.08, 0.32, 0.08), beak, s * 0.18, -0.5, 0);
  const keys: { f: number; pos: number[] }[] = p.keys ?? [{ f: 0, pos: [-8, 7, 0] }, { f: 30, pos: [0, 6, 0] }];
  bird.scale.setScalar(p.scale ?? 1);
  return { object: g, update: (f) => {
    let i = 1; while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[i - 1], b = keys[i], u = clamp01((f - a.f) / Math.max(1, b.f - a.f));
    bird.position.lerpVectors(V(a.pos), V(b.pos), u);
    const hit = p.bonkAt !== undefined && f >= p.bonkAt, dir = V(b.pos).sub(V(a.pos));
    bird.rotation.set(0, Math.atan2(dir.x, dir.z) * (hit ? 0 : 1), 0);
    wings.forEach((w, k) => { w.rotation.z = (k ? 1 : -1) * (hit ? 1.1 : Math.sin(f * 1.1) * 0.85); });
    bird.scale.set(p.scale ?? 1, p.scale ?? 1, p.scale ?? 1);
    if (hit) {
      const t = f - p.bonkAt;
      if (t < 7) bird.scale.z *= 0.5 + t * 0.07;                  // squashed flat on the glass nobody sees
      else bird.rotation.set(t * 0.22, t * 0.3, t * 0.2);
    } else bird.position.y += Math.sin(f * 0.55) * 0.12;
    eyes.forEach((e, k) => e.position.x = (k ? 1 : -1) * (hit && f - p.bonkAt < 24 ? 0.2 : 0.31)); // cross-eyed after the bonk
  } };
};

/** the aura scanner: an arch with a big screen. `states` [[frame, text, colour]], or counting `count: [from, to, f0, f1]` */
export const buildScanner = (p: P): Vfx => {
  const g = new THREE.Group(), pos = V(p.pos ?? [0, 0, -4]); g.position.copy(pos);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  const white = flat("#e8ecf4", 0.08, 0.35, 0.3), trim = flat("#3a4a7a", 0.1, 0.4, 0.3), lamp = std({ color: "#60f0ff", emissive: "#30d8ff", emissiveIntensity: 1 });
  for (const s of [-1, 1]) { add(new RoundedBoxGeometry(1.1, 8.6, 1.3, 3, 0.2), white, s * 3.3, 4.3, 0); add(new RoundedBoxGeometry(1.7, 0.6, 1.9, 2, 0.15), trim, s * 3.3, 0.3, 0); add(new THREE.BoxGeometry(0.14, 7.2, 0.3), lamp, s * 2.72, 4.4, 0.4); }
  add(new RoundedBoxGeometry(8.4, 3.2, 1.3, 3, 0.25), white, 0, 9.9, 0);
  add(new RoundedBoxGeometry(7.4, 2.5, 0.2, 2, 0.08), trim, 0, 9.9, 0.68);
  const c = document.createElement("canvas"); c.width = 1024; c.height = 320;
  const x = c.getContext("2d")!, tex = canvasTex(c);
  add(new THREE.PlaneGeometry(7.0, 2.2), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), 0, 9.9, 0.8);
  add(new THREE.CylinderGeometry(2.5, 2.7, 0.3, 40), trim, 0, 0.15, 0);
  add(new THREE.TorusGeometry(2.5, 0.09, 10, 60), lamp, 0, 0.31, 0).rotation.x = Math.PI / 2;
  const beam = add(new THREE.BoxGeometry(5.6, 0.07, 0.5), new THREE.MeshBasicMaterial({ color: "#7af8ff", transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), 0, 3, 0.9);
  beam.castShadow = beam.receiveShadow = false;
  const states: [number, string, string][] = p.states ?? [[0, "AURA SCAN", "#60f0ff"]];
  let shown = "";
  return { object: g, update: (f) => {
    let cur = states[0]; for (const s of states) if (f >= s[0]) cur = s;
    let [, text, color] = cur;
    if (p.count && f >= p.count[2]) {
      const [from, to, f0, f1] = p.count, u = clamp01((f - f0) / (f1 - f0));
      text = Math.floor(from + (to - from) * u * u).toLocaleString("en-US"); color = p.countColor ?? "#ffd23c";
    }
    const bad = text === "ERROR", flash = bad && Math.floor(f / 5) % 2 === 0;
    lamp.emissive.set(bad ? "#ff3020" : "#30d8ff"); lamp.color.set(bad ? "#ff6050" : "#60f0ff");
    const key = text + color + flash;
    if (key !== shown) {
      shown = key;
      x.fillStyle = flash ? "#5a0c10" : "#0c1430"; x.fillRect(0, 0, 1024, 320);
      let px = 210; x.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
      while (x.measureText(text).width > 940) x.font = `900 ${(px -= 6)}px "Arial Black", Arial, sans-serif`;
      x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = color; x.shadowColor = color; x.shadowBlur = 30; x.fillText(text, 512, 168); x.shadowBlur = 0;
      tex.needsUpdate = true;
    }
    beam.visible = p.scan !== undefined && f >= p.scan[0] && f <= p.scan[1];
    if (beam.visible) beam.position.y = 3.2 + Math.sin((f - p.scan[0]) * 0.17) * 2.6;
  } };
};

/** an upright golden zero (a fat oval ring) of height h */
const zeroGeo = (h: number) => {
  const oval = (rx: number, ry: number) => { const s = new THREE.Path(); s.absellipse(0, 0, rx, ry, 0, Math.PI * 2, false, 0); return s; };
  const shape = new THREE.Shape(); shape.absellipse(0, 0, h * 0.36, h * 0.5, 0, Math.PI * 2, false, 0);
  shape.holes.push(oval(h * 0.17, h * 0.3));
  const geo = new THREE.ExtrudeGeometry(shape, { depth: h * 0.14, bevelEnabled: true, bevelSize: h * 0.035, bevelThickness: h * 0.035, bevelSegments: 4, curveSegments: 48 });
  geo.translate(0, 0, -h * 0.07);
  return geo;
};
const oneGeo = (h: number) => {
  const s = new THREE.Shape(), pts: [number, number][] = [[-0.1, -0.5], [0.13, -0.5], [0.13, 0.5], [-0.05, 0.5], [-0.29, 0.3], [-0.19, 0.18], [-0.1, 0.25]];
  pts.forEach(([x, y], i) => (i ? s.lineTo(x * h, y * h) : s.moveTo(x * h, y * h)));
  const geo = new THREE.ExtrudeGeometry(s, { depth: h * 0.14, bevelEnabled: true, bevelSize: h * 0.035, bevelThickness: h * 0.035, bevelSegments: 4 });
  geo.translate(0, 0, -h * 0.07);
  return geo;
};
const gold = () => std({ color: "#ffcf30", emissive: "#d87a00", emissiveIntensity: 0.42, roughness: 0.28, metalness: 0.45, fog: false });
const glowSprite = (color: string, size: number, opacity: number) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.02), color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  s.scale.set(size, size, 1); return s;
};

/** giant zeros hanging in the sky (`items` [{pos, size, at}]) and the one that stands before them all (`one`) */
export const buildSkyZeros = (p: P): Vfx => {
  const g = new THREE.Group(), m = gold();
  const zeros = (p.items ?? []).map((it: P, i: number) => { const z = new THREE.Mesh(zeroGeo(it.size), m); const halo = glowSprite("#ffb830", it.size * 1.5, 0.28); z.add(halo); halo.position.z = -0.5; g.add(z); return { z, it, i }; });
  let one: THREE.Group | null = null;
  if (p.one) {
    one = new THREE.Group();
    const sun = glowSprite("#ffd060", p.one.size * 2.8, 0.75); sun.position.set(p.one.size * 0.95, p.one.size * 0.3, -2); one.add(sun);
    const core = glowSprite("#ffffff", p.one.size * 0.8, 0.9); core.position.copy(sun.position); one.add(core);
    one.add(new THREE.Mesh(oneGeo(p.one.size), m));
    g.add(one);
  }
  return { object: g, update: (f) => {
    for (const { z, it, i } of zeros) {
      const t = f - (it.at ?? 0); z.visible = t >= 0; if (!z.visible) continue;
      z.position.set(it.pos[0], it.pos[1] + Math.sin(f * 0.04 + i) * 0.25, it.pos[2]);
      z.scale.setScalar(Math.max(0.01, backOut(t / 14))); z.rotation.y = Math.sin(f * 0.025 + i * 1.7) * 0.18;
    }
    if (one) {
      const t = f - (p.one.at ?? 0); one.visible = t >= 0;
      if (one.visible) { one.position.set(p.one.pos[0], p.one.pos[1], p.one.pos[2]); one.scale.setScalar(Math.max(0.01, backOut(t / 18))); }
    }
  } };
};

/** a giant zero that drops out of the sky and crushes what is under it at frame `at` */
export const buildGiantZero = (p: P): Vfx => {
  const g = new THREE.Group(), H = p.size ?? 9, z = new THREE.Mesh(zeroGeo(H), gold()); z.castShadow = true; g.add(z);
  return { object: g, update: (f) => {
    const t = f - (p.at ?? 0), fall = p.fall ?? 12, pos = p.pos ?? [0, H * 0.45, 0];
    z.visible = t >= -fall;
    const u = clamp01((t + fall) / fall);
    z.position.set(pos[0], pos[1] + (1 - u * u) * (p.from ?? 26), pos[2]);
    const sq = t >= 0 && t < 10 ? 1 - Math.sin((t / 10) * Math.PI) * 0.16 : 1;
    z.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    z.rotation.set(p.rotX ?? 0, p.rotY ?? 0, (p.tilt ?? 0.08) + (t >= 0 ? Math.sin(t * 0.7) * 0.03 * Math.exp(-t / 12) : 0));
  } };
};

/** food in the hands (handOf) or resting at `pos`: "cookie" or "sandwich" */
export const buildSnack = (p: P): Vfx => {
  const g = new THREE.Group(), food = new THREE.Group(); g.add(food);
  const mk = (geo: THREE.BufferGeometry, color: string, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, flat(color, 0.22, 0.6)); o.position.set(x, y, z); o.castShadow = true; food.add(o); return o; };
  if (p.kind === "sandwich") {
    mk(new RoundedBoxGeometry(1.15, 0.24, 1.0, 2, 0.08), "#e8b96a", 0, 0.28, 0); mk(new THREE.BoxGeometry(1.22, 0.09, 1.07), "#5cbf48", 0, 0.12, 0);
    mk(new THREE.BoxGeometry(1.12, 0.09, 0.98), "#e2463a", 0, 0.02, 0); mk(new THREE.BoxGeometry(1.18, 0.07, 1.04), "#ffd23c", 0, -0.07, 0); mk(new RoundedBoxGeometry(1.15, 0.24, 1.0, 2, 0.08), "#e8b96a", 0, -0.24, 0);
  } else if (p.kind === "box") { // the box with everything from a cleared locker
    mk(new THREE.BoxGeometry(2.1, 1.15, 1.35), "#c2925a", 0, 0, 0); mk(new THREE.BoxGeometry(2.14, 0.16, 1.39), "#e8d2a0", 0, 0.3, 0);
    mk(new THREE.BoxGeometry(0.5, 0.8, 0.12), "#2f7fc4", -0.55, 0.8, -0.2).rotation.z = 0.2; mk(new THREE.SphereGeometry(0.34, 14, 10), "#e2574c", 0.5, 0.72, 0); mk(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 8), "#ffd23c", 0.05, 0.9, 0.2).rotation.z = -0.35;
  } else {
    mk(new THREE.CylinderGeometry(0.55, 0.55, 0.18, 28), "#d69a4e");
    const r = rng(12); for (let i = 0; i < 9; i++) mk(new THREE.SphereGeometry(0.085, 8, 6), "#4a2614", (r() - 0.5) * 0.75, 0.1, (r() - 0.5) * 0.75);
    food.rotation.x = Math.PI / 2 - 0.35;
  }
  food.scale.setScalar(p.scale ?? 1);
  return { object: g, update: (f) => {
    food.visible = f >= (p.at ?? 0) && (p.hideAt === undefined || f < p.hideAt);
    const hands = g.userData.hands as THREE.Vector3[] | undefined;
    if (hands?.length) { food.position.set(0, 0, 0); for (const h of hands) food.position.add(h); food.position.divideScalar(hands.length); }
    else food.position.copy(V(p.pos ?? [0, 2.7, 0]));
    food.position.add(V(p.offset ?? [0, 0, 0.35]));
  } };
};

/** the gym roof: two halves that slide apart from frame `at` */
export const buildRoofOpen = (p: P): Vfx => {
  const g = new THREE.Group(), m = flat("#b8bcc8", 0.12, 0.6, 0.3), beam = flat("#5a6070", 0.08, 0.5, 0.5);
  const halves = [-1, 1].map((s) => {
    const h = new THREE.Group(); g.add(h);
    const slab = new THREE.Mesh(new THREE.BoxGeometry(22, 0.5, 34), m); slab.position.set(s * 11, 0, 0); h.add(slab);
    for (let z = -15; z <= 15; z += 6) { const b = new THREE.Mesh(new THREE.BoxGeometry(22, 0.5, 0.5), beam); b.position.set(s * 11, -0.45, z); h.add(b); }
    return { h, s };
  });
  return { object: g, update: (f) => {
    const u = smooth((f - (p.at ?? 0)) / (p.dur ?? 45));
    for (const { h, s } of halves) h.position.set(s * u * 24, p.y ?? 17, p.z ?? -2);
  } };
};

/** a banana peel lying at `pos`; at `slipAt` somebody steps on it and it flies off */
export const buildBanana = (p: P): Vfx => {
  const g = new THREE.Group(), peel = new THREE.Group(); g.add(peel);
  const skin = flat("#ffd92e", 0.35, 0.5), inner = flat("#fff0b0", 0.3, 0.6), tip = flat("#6a4a1c", 0.1);
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, parent: THREE.Object3D) => { const o = new THREE.Mesh(geo, m); o.castShadow = true; parent.add(o); return o; };
  add(new THREE.ConeGeometry(0.24, 0.55, 8), skin, peel).position.y = 0.36;
  add(new THREE.CylinderGeometry(0.06, 0.05, 0.22, 8), tip, peel).position.y = 0.72;
  for (let i = 0; i < 4; i++) { // four flaps spread on the floor
    const arm = new THREE.Group(); arm.rotation.y = (i / 4) * Math.PI * 2 + 0.5; peel.add(arm);
    const flap = add(new RoundedBoxGeometry(0.4, 0.12, 0.9, 2, 0.05), skin, arm); flap.position.set(0, 0.1, 0.56); flap.rotation.x = 0.12;
    add(new THREE.BoxGeometry(0.26, 0.05, 0.62), inner, arm).position.set(0, 0.18, 0.5);
  }
  peel.scale.setScalar(p.scale ?? 1);
  return { object: g, update: (f) => {
    const a = V(p.pos ?? [0, 0, 0]), t = p.slipAt === undefined ? -1 : f - p.slipAt;
    peel.position.copy(a); peel.rotation.set(0, p.turn ?? 0, 0);
    if (t >= 0) { peel.position.x += t * (p.vx ?? 0.3); peel.position.y += Math.max(0, t * 0.55 - t * t * 0.022); peel.position.z += t * (p.vz ?? 0.12); peel.rotation.set(t * 0.5, t * 0.35, t * 0.6); }
  } };
};
