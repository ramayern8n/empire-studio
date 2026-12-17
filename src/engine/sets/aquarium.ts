// The tank of funny-baby-fish: pale pebble sand at y = `sand`, the algae-covered tube the fish lives in (mouth toward
// +z, axis at sand + TUBE_AXIS), kelp, a rock wall in teal water and drifting motes. Seeded.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx/index";

export const TUBE_AXIS = 1.42, TUBE_FLOOR = 0.16, TUBE_MOUTH = 1.0;
export const GLASS_Z = 2.7;
export type AquariumParams = { sand: number; tube: boolean; kelp: boolean; hall: boolean; glass: boolean };
export const AQUARIUM_DEFAULTS: AquariumParams = { sand: 0, tube: true, kelp: true, hall: false, glass: true };

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas); };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);

const sandTexture = () => paint(1024, 1024, (g) => {
  const r = rng(12);
  g.fillStyle = "#c9bfae"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26000; i++) {
    g.fillStyle = ["#efe8da", "#ddd3c0", "#a99c8a", "#8d8a92", "#f7f3ea", "#b8a888"][Math.floor(r() * 6)];
    g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 2 + r() * 4, 2 + r() * 3, r() * 3, 0, 7); g.fill();
  }
});

const mossTexture = () => paint(1024, 1024, (g) => {
  const r = rng(23);
  g.fillStyle = "#5d5a2c"; g.fillRect(0, 0, 1024, 1024);
  const tones = ["#77792f", "#3f4a20", "#8a6a2a", "#a98f3c", "#4a3a26", "#6d6a58", "#566b2c", "#b0a86a"];
  for (let i = 0; i < 900; i++) { g.fillStyle = tones[Math.floor(r() * tones.length)]; g.globalAlpha = 0.35 + r() * 0.5; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 8 + r() * 46, 6 + r() * 30, r() * 3, 0, 7); g.fill(); }
  g.globalAlpha = 1;
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(214,204,130,0.5)" : "rgba(20,22,10,0.5)"; g.beginPath(); g.arc(r() * 1024, r() * 1024, 1 + r() * 3, 0, 7); g.fill(); }
});

const lumpy = (x: number, y: number, z: number) => Math.sin(x * 3.1 + z * 1.7) * Math.sin(y * 2.7 - z * 2.3) + 0.5 * Math.sin(x * 7.3 - y * 5.1 + z * 6.7);

export const buildAquarium = (scene: THREE.Scene, p: AquariumParams): Vfx[] => {
  const r = rng(808), top = p.sand;
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o;
  };
  // sand, gently uneven, and the dark gravel patch in front of the tube
  const sand = sandTexture(); sand.wrapS = sand.wrapT = THREE.RepeatWrapping; sand.repeat.set(5, 3);
  const floor = new THREE.PlaneGeometry(60, p.hall ? 28.7 : 30, 120, 60);
  floor.rotateX(-Math.PI / 2);
  const fp = floor.getAttribute("position");
  for (let i = 0; i < fp.count; i++) fp.setY(i, Math.sin(fp.getX(i) * 1.3) * Math.cos(fp.getZ(i) * 1.7) * 0.07 - 0.06);
  floor.computeVertexNormals();
  add(floor, std({ map: sand, roughness: 0.95, emissive: "#ffffff", emissiveIntensity: 0.06, emissiveMap: sand }), 0, top, p.hall ? GLASS_Z - 14.35 : -11, false);
  const gravel = std({ color: "#3b3b49", roughness: 0.4, metalness: 0.25 }), pebble = std({ color: "#e4dccb", roughness: 0.85 });
  const stone = new THREE.DodecahedronGeometry(1, 0);
  for (let i = 0; i < 190; i++) {
    const dark = i < 120, a = r() * 6.28, q = Math.sqrt(r());
    const x = dark ? -0.5 + Math.cos(a) * q * 1.3 : (r() - 0.5) * 16, z = dark ? 1.95 + Math.sin(a) * q * 0.5 : -2 + r() * 4.4;
    const o = add(stone, dark ? gravel : pebble, x, top + 0.02, z, false);
    const s = dark ? 0.04 + r() * 0.08 : 0.03 + r() * 0.07; o.scale.set(s, dark ? s * 0.45 : s, s); o.rotation.set(dark ? 0 : r() * 3, r() * 3, dark ? 0 : r() * 3);
  }

  // the tube: a lathe profile (outer skin, lip, inner skin, closed back), laid along z and pushed about with noise
  if (p.tube) {
    const prof: [number, number][] = [[0.0, -3.5], [1.2, -3.45], [1.62, -2.9], [1.72, -1.6], [1.66, -0.4], [1.8, 0.5], [1.76, 0.86], [1.62, TUBE_MOUTH + 0.08], [1.44, TUBE_MOUTH], [1.3, 0.72], [1.26, -0.6], [1.22, -2.6], [0.0, -2.9]];
    const geo = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 90);
    geo.rotateX(Math.PI / 2);
    const gp = geo.getAttribute("position"), colors: number[] = [], rows = prof.length;
    for (let i = 0; i < gp.count; i++) {
      const j = i % rows, x = gp.getX(i), y = gp.getY(i), z = gp.getZ(i);
      const amt = j <= 6 ? 0.11 : j <= 8 ? 0.05 : 0.02, k = 1 + (lumpy(x, y, z) * amt) / 1.4;
      gp.setXYZ(i, x * k, y * k, z + lumpy(y, z, x) * amt * 0.5);
      const c = new THREE.Color(j <= 6 ? "#ffffff" : j === 7 ? "#d8d0b4" : j === 8 ? "#a89c86" : j === 9 ? "#5a4c40" : j === 10 ? "#2a2220" : "#0c0a0c");
      colors.push(c.r, c.g, c.b);
    }
    geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
    geo.computeVertexNormals();
    const moss = mossTexture(); moss.wrapS = moss.wrapT = THREE.RepeatWrapping; moss.repeat.set(3, 1.4);
    add(geo, std({ map: moss, vertexColors: true, roughness: 0.82, side: THREE.DoubleSide }), 0, top + TUBE_AXIS, 0);
    // barnacles, moss tufts and small rocks stuck to the outside
    const crust = ["#77708a", "#5f6a30", "#7d6c30", "#4a5426", "#948c74", "#5e4826"].map((c) => std({ color: c, roughness: 0.85, flatShading: true }));
    for (let i = 0; i < 300; i++) {
      const a = r() * Math.PI * 2, z = -2.9 + r() * 3.8, rad = 1.7 + lumpy(Math.cos(a) * 1.7, Math.sin(a) * 1.7, z) * 0.1;
      const o = add(stone, crust[Math.floor(r() * crust.length)], Math.cos(a) * rad, top + TUBE_AXIS + Math.sin(a) * rad, z, false);
      const s = 0.03 + r() * r() * 0.14; o.scale.set(s, s * 0.7, s); o.rotation.set(r() * 3, r() * 3, r() * 3);
    }
    for (let i = 0; i < 80; i++) { // the lip's crust
      const a = (i / 80) * Math.PI * 2, rad = 1.6 + r() * 0.14;
      const o = add(stone, crust[Math.floor(r() * crust.length)], Math.cos(a) * rad, top + TUBE_AXIS + Math.sin(a) * rad, 0.9 + r() * 0.16, false);
      o.scale.setScalar(0.04 + r() * 0.07);
    }
  }

  // the back of the tank: teal water, dim rocks and kelp
  const rock = ["#2c4a4c", "#35535a", "#22383c", "#44605a"].map((c) => std({ color: c, roughness: 0.95, flatShading: true }));
  for (let i = 0; i < 90; i++) {
    const o = add(new THREE.DodecahedronGeometry(1, 1), rock[i % 4], (r() - 0.5) * 34, top + r() * r() * 9, -12 - r() * 5, false);
    o.scale.set(1 + r() * 2.4, 0.8 + r() * 1.8, 1 + r() * 2); o.rotation.set(r() * 3, r() * 3, r() * 3);
  }
  add(new THREE.PlaneGeometry(90, 60), new THREE.MeshBasicMaterial({ color: "#123c48", fog: false }), 0, top + 15, -20, false);
  if (p.kelp) {
    const leaf = ["#8a7a22", "#6c7420", "#a08c2a", "#545f1c"].map((c) => std({ color: c, roughness: 0.6, side: THREE.DoubleSide, emissive: new THREE.Color(c), emissiveIntensity: 0.12 }));
    const spots: [number, number, number][] = [[-4.6, -3, 9], [-3.4, -5.5, 8], [3.9, -4.5, 10], [5.4, -2.6, 7], [1.4, -6.5, 9], [-7, -6, 8], [7.5, -7, 9], [-1.6, -7.5, 7]];
    spots.forEach(([x, z, h], k) => {
      const bend = (t: number) => Math.sin(t * 3 + k * 1.7) * 0.7 * t;
      const stem = new THREE.CatmullRomCurve3(Array.from({ length: 8 }, (_, i) => new THREE.Vector3(x + bend(i / 7), top + (i / 7) * h, z)));
      add(new THREE.TubeGeometry(stem, 30, 0.08, 6), leaf[(k + 1) % 4], 0, 0, 0, false);
      for (let i = 1; i < 11; i++) {
        const t = i / 11, side = i % 2 ? 1 : -1, len = 1.4 + r() * 1.3;
        const blade = new THREE.PlaneGeometry(len, 0.55, 12, 1);
        const bp = blade.getAttribute("position");
        for (let v = 0; v < bp.count; v++) { const u = bp.getX(v) / len + 0.5; bp.setY(v, bp.getY(v) * Math.sin(Math.PI * Math.min(0.96, u + 0.04)) + u * u * 0.6); bp.setZ(v, Math.sin(u * 9) * 0.1); bp.setX(v, u * len); }
        blade.computeVertexNormals();
        const o = add(blade, leaf[(k + i) % 4], x + bend(t), top + t * h, z, false);
        o.rotation.set(0, side > 0 ? r() - 0.5 : Math.PI + r() - 0.5, 0.5 + r() * 0.5);
      }
    });
  }

  if (p.hall) buildHall(scene, p, add, r);

  // motes drifting in the water
  const n = 260, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) pos.set([(r() - 0.5) * 22, top + r() * 9, -9 + r() * 11.5], i * 3);
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const motes = new THREE.Points(geo, new THREE.PointsMaterial({ map: softDiscTexture(64, 0.3), color: "#cfeee8", size: 0.09, transparent: true, opacity: 0.55, depthWrite: false }));
  scene.add(motes);
  return [{ object: new THREE.Group(), update: (f: number) => { motes.position.set(Math.sin(f * 0.02) * 0.25, ((f * 0.006) % 1) * 0.4, 0); } }];
};

type Add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, cast?: boolean) => THREE.Mesh;

/** the aquarium hall in front of the glass (z > GLASS_Z): carpet, the tank's cabinet and ledge, painted walls with lit
 *  screens (at x = -12 and z = 20), round ceiling lamps */
const buildHall = (scene: THREE.Scene, p: AquariumParams, add: Add, r: () => number) => {
  const flat = (color: string, rough = 0.85, glow = 0) => std({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
  const sand = p.sand;
  const carpet = paint(512, 512, (g) => { g.fillStyle = "#173236"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(70,130,130,0.25)" : "rgba(4,14,16,0.35)"; g.fillRect(r() * 512, r() * 512, 2 + r() * 3, 2 + r() * 3); } });
  carpet.wrapS = carpet.wrapT = THREE.RepeatWrapping; carpet.repeat.set(8, 4);
  const floor = new THREE.PlaneGeometry(40, 20); floor.rotateX(-Math.PI / 2);
  add(floor, std({ map: carpet, roughness: 0.95 }), 0, 0, GLASS_Z + 10, false);
  // cabinet, ledge and its yellow strip
  add(box(36, sand - 0.45, 0.4), flat("#122a2e", 0.7), 0, (sand - 0.45) / 2, GLASS_Z - 0.2);
  add(box(36, 0.2, 0.62), flat("#1f463c", 0.35, 0.1), 0, sand - 0.16, GLASS_Z + 0.1);
  add(box(36, 0.3, 0.1), flat("#e9b81e", 0.5, 0.3), 0, sand - 0.41, GLASS_Z + 0.4);
  if (p.glass) {
    const streaks = paint(1024, 256, (g) => { g.clearRect(0, 0, 1024, 256); for (const [x, w, a] of [[140, 26, 0.5], [190, 8, 0.35], [610, 46, 0.28], [880, 12, 0.4]] as const) { g.fillStyle = `rgba(225,250,255,${a})`; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + w, 0); g.lineTo(x + w - 90, 256); g.lineTo(x - 90, 256); g.fill(); } });
    const pane = add(new THREE.PlaneGeometry(36, 8), new THREE.MeshBasicMaterial({ map: streaks, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }), 0, sand + 4, GLASS_Z, false);
    pane.renderOrder = 5;
  }
  add(box(36, 0.3, 0.3), flat("#0b1518", 0.4), 0, sand + 8, GLASS_Z);
  add(box(36, 4, 0.4), flat("#0d1c22", 0.9), 0, sand + 10.1, GLASS_Z - 0.1);

  // painted walls: kelp fronds on teal, and lit information screens
  const mural = (seed: number) => paint(1024, 512, (g) => {
    const q = rng(seed);
    const sky = g.createLinearGradient(0, 0, 0, 512); sky.addColorStop(0, "#0e3a44"); sky.addColorStop(1, "#1d6a66");
    g.fillStyle = sky; g.fillRect(0, 0, 1024, 512);
    g.lineCap = "round";
    for (let i = 0; i < 46; i++) {
      let x = q() * 1024, y = 520; const h = 180 + q() * 320, col = ["#c9b92c", "#8fa02a", "#e0c43a", "#5d7a24"][Math.floor(q() * 4)];
      g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 7 + q() * 8;
      g.beginPath(); g.moveTo(x, y);
      for (let k = 1; k <= 8; k++) { const nx = x + Math.sin(k + i) * 16, ny = 520 - (h * k) / 8; g.quadraticCurveTo(x + 14, (y + ny) / 2, nx, ny); x = nx; y = ny; }
      g.stroke();
      for (let k = 0; k < 9; k++) { const t = k / 9; g.beginPath(); g.ellipse(x + (q() - 0.5) * 60, 520 - h * t, 26 + q() * 20, 7 + q() * 6, (k % 2 ? 1 : -1) * 0.6, 0, 7); g.fill(); }
    }
  });
  const screen = (seed: number) => paint(256, 192, (g) => {
    const q = rng(seed);
    g.fillStyle = "#eef7fb"; g.fillRect(0, 0, 256, 192);
    g.fillStyle = "#1d5f86"; g.fillRect(14, 12, 150, 16);
    for (let i = 0; i < 4; i++) { g.fillStyle = "#8aa6b4"; g.fillRect(14, 140 + i * 11, 190 - q() * 70, 5); }
    for (let i = 0; i < 3; i++) { const x = 50 + i * 76, y = 84 + q() * 20, c = ["#f2861c", "#2f8fd0", "#8a4a6a"][i]; g.fillStyle = c; g.beginPath(); g.ellipse(x, y, 26, 15, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(x + 20, y); g.lineTo(x + 40, y - 14); g.lineTo(x + 40, y + 14); g.fill(); g.fillStyle = "#08131a"; g.beginPath(); g.arc(x - 12, y - 4, 3, 0, 7); g.fill(); }
  });
  const wall = (seed: number) => { const map = mural(seed); return std({ map, roughness: 0.8, emissive: "#ffffff", emissiveMap: map, emissiveIntensity: 0.22 }); };
  const lit = (seed: number) => new THREE.MeshBasicMaterial({ map: screen(seed), color: "#d8e8ee" });
  const west = add(new THREE.PlaneGeometry(20, 10), wall(41), -12, 5, GLASS_Z + 10, false); west.rotation.y = Math.PI / 2;
  const north = add(new THREE.PlaneGeometry(30, 10), wall(57), 0, 5, GLASS_Z + 19, false); north.rotation.y = Math.PI;
  for (const [z, y, k] of [[4.6, 5.4, 1], [8.2, 4.8, 2], [12.4, 5.6, 3]] as const) {
    const frame = add(box(0.14, 1.9, 2.5), flat("#0a1416", 0.4), -11.93, y, z, false); frame.castShadow = false;
    const s = add(new THREE.PlaneGeometry(2.2, 1.6), lit(k), -11.84, y, z, false); s.rotation.y = Math.PI / 2;
  }
  for (const [x, k] of [[-6.5, 4], [5.5, 5]] as const) { const s = add(new THREE.PlaneGeometry(2.6, 1.9), lit(k), x, 5.2, GLASS_Z + 18.9, false); s.rotation.y = Math.PI; }
  // dark ceiling beams and round lamps
  for (let i = 0; i < 4; i++) add(box(30, 0.5, 0.9), flat("#0a1114", 0.9), 0, 10.2, GLASS_Z + 2.5 + i * 4.6, false);
  const lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffdc9c").multiplyScalar(1.8) });
  for (const [x, z] of [[-8, 6], [-3, 10], [-8, 14], [3, 13], [-1, 6.5]] as const) add(new THREE.SphereGeometry(0.28, 16, 10), lamp, x, 9.6, z, false);
  const warm = new THREE.PointLight("#ffb46a", 40, 22, 2); warm.position.set(3.5, 7.5, GLASS_Z + 3.5); scene.add(warm);
  const cool = new THREE.PointLight("#8fe6f0", 26, 16, 2); cool.position.set(-1, sand + 5.5, -0.5); scene.add(cool);
};
