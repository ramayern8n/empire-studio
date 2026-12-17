// The same house from the street (funny-grasshopper): the open garage it all comes out of, two neighbours, lawn,
// trees, a parked car and the road. At frame t0 the wail reaches it: roofs jump, the garage spits laundry, rings
// spread, the car rocks with its lights flashing and the trees bend. Camera side is +z, house front at z = -12.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";

export type GarageStreetParams = { t0: number };
export const GARAGE_STREET_DEFAULTS: GarageStreetParams = { t0: 0 };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.8, metalness = 0) => std({ color, roughness, metalness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); const t = toTexture(canvas, [rx, ry]); t.anisotropy = 8; return t; };
const siding = (col: string) => paint(256, 256, (g) => { g.fillStyle = col; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 24) { g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(0, y, 256, 3); g.fillStyle = "rgba(255,255,255,0.28)"; g.fillRect(0, y + 3, 256, 2); } }, 3, 2);
const tiles = (col: string) => paint(256, 256, (g) => {
  const r = rng(61);
  g.fillStyle = col; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) { g.fillStyle = "rgba(0,0,0,0.28)"; g.fillRect(0, y, 256, 4); for (let x = (y / 32) % 2 * 16; x < 256; x += 32) { g.fillRect(x, y, 3, 32); g.fillStyle = `rgba(255,255,255,${r() * 0.14})`; g.fillRect(x + 3, y + 4, 29, 28); g.fillStyle = "rgba(0,0,0,0.28)"; } }
}, 3, 2);
const gable = (w: number, h: number, d: number) => {
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2);
  return g;
};

export const buildGarageStreet = (scene: THREE.Scene, p: GarageStreetParams): Vfx[] => {
  const r = rng(515), white = flat("#f6f4ee", 0.6), glass = std({ color: "#9ccdf2", emissive: "#28486a", roughness: 0.12, metalness: 0.2 }), wood = flat("#8a5a34");
  const ground = (mat: THREE.Material, w: number, d: number, x: number, y: number, z: number) => { const o = mesh(scene, new THREE.PlaneGeometry(w, d), mat, x, y, z); o.rotation.x = -Math.PI / 2; o.castShadow = false; return o; };
  ground(flat("#66ac46", 0.95), 90, 60, 0, -0.02, -18);
  ground(flat("#4a4c54", 0.9), 90, 12, 0, 0.02, 13);
  ground(flat("#c9c5bd", 0.9), 90, 3, 0, 0.04, 5.6);
  ground(flat("#c2beb6", 0.9), 6.8, 15, 3.4, 0.03, -3.5);
  for (let x = -40; x <= 40; x += 3.4) box(scene, flat("#f2d84a"), 1.8, 0.02, 0.22, x, 0.05, 13);
  const roofs: { g: THREE.Group; y: number; lift: number; tilt: number; delay: number }[] = [];
  const window_ = (x: number, y: number, z: number, w = 1.8, h = 2) => { box(scene, white, w + 0.3, h + 0.3, 0.2, x, y, z); box(scene, glass, w, h, 0.22, x, y, z + 0.02); box(scene, white, 0.1, h, 0.26, x, y, z + 0.03); box(scene, white, w, 0.1, 0.26, x, y, z + 0.03); box(scene, wood, w + 0.6, 0.18, 0.5, x, y - h / 2 - 0.24, z + 0.1); };
  const house = (x: number, z: number, w: number, h: number, wallCol: string, roofCol: string, lift: number, delay: number) => {
    box(scene, std({ map: siding(wallCol), roughness: 0.85 }), w, h, 6, x, h / 2, z - 3);
    for (const s of [-1, 1]) box(scene, white, 0.3, h, 0.3, x + s * w / 2, h / 2, z);
    const g = new THREE.Group(); g.position.set(x, h, z - 3); scene.add(g);
    mesh(g, gable(w + 1.4, w * 0.27, 6.8), std({ map: tiles(roofCol), roughness: 0.75 }));
    box(g, white, w + 1.5, 0.25, 6.9, 0, 0, 0);
    box(g, flat("#a4503c"), 0.8, 2.2, 0.8, w * 0.24, w * 0.2, 0); box(g, flat("#3a3a40"), 1.0, 0.25, 1.0, w * 0.24, w * 0.2 + 1.2, 0);
    roofs.push({ g, y: h, lift, tilt: (r() - 0.5) * 0.5, delay });
  };
  house(-0.6, -12, 13.6, 6.6, "#e9d3a2", "#a8483a", 3.2, 0);
  house(-13.4, -17, 9.4, 5.6, "#a9c8dc", "#4a5668", 1.8, 6);
  house(13.6, -17, 9.4, 6.0, "#e4a98c", "#5a4a42", 1.8, 7);
  // our garage: the dark opening with the machines inside, its torn frame; front door and windows
  box(scene, flat("#22242a", 0.9), 6.4, 5.2, 0.2, 3.4, 2.6, -11.92);
  for (const x of [2.0, 4.0]) { box(scene, flat("#565c68", 0.35, 0.5), 1.6, 1.9, 0.3, x, 0.95, -11.75); box(scene, white, 1.6, 0.5, 0.2, x, 2.15, -11.72); }
  for (const x of [0.1, 6.7]) box(scene, white, 0.35, 5.5, 0.4, x, 2.75, -11.8);
  box(scene, white, 7, 0.4, 0.4, 3.4, 5.4, -11.8);
  box(scene, flat("#8a2f2a", 0.5), 1.8, 4.4, 0.25, -4.2, 2.2, -11.9); box(scene, flat("#e8c04a", 0.3, 0.7), 0.22, 0.22, 0.2, -3.6, 2.1, -11.7);
  window_(-6.4, 3.2, -11.95); window_(-1.7, 3.2, -11.95); window_(-15.4, 2.9, -16.95); window_(-11.4, 2.9, -16.95); window_(11.6, 3.1, -16.95); window_(15.6, 3.1, -16.95);
  // picket fence and mailbox
  for (let x = -16; x < -0.4; x += 0.8) { box(scene, white, 0.36, 1.5, 0.14, x, 0.75, 3.6); mesh(scene, new THREE.ConeGeometry(0.26, 0.3, 4), white, x, 1.62, 3.6).rotation.y = Math.PI / 4; }
  box(scene, white, 15.8, 0.18, 0.1, -8.2, 0.55, 3.52); box(scene, white, 15.8, 0.18, 0.1, -8.2, 1.15, 3.52);
  box(scene, wood, 0.24, 1.7, 0.24, 8.4, 0.85, 3.7); box(scene, flat("#2a62c0", 0.35), 1.1, 0.7, 0.7, 8.4, 2.0, 3.7); box(scene, flat("#e02a20"), 0.1, 0.5, 0.1, 8.95, 2.4, 3.7);
  // a parked car with blinking lights
  const car = new THREE.Group(); car.position.set(10.5, 0, -2.5); car.rotation.y = -0.45; scene.add(car);
  const paintMat = std({ color: "#2f9ad8", roughness: 0.25, metalness: 0.35 }), lamp = std({ color: "#ffb028", emissive: "#ff8a00", emissiveIntensity: 0 });
  box(car, paintMat, 3.2, 1.2, 6, 0, 1.2, 0); box(car, paintMat, 3.0, 1.2, 3.2, 0, 2.35, -0.4); box(car, glass, 3.04, 0.85, 2.8, 0, 2.4, -0.4);
  for (const sx of [-1.6, 1.6]) for (const sz of [-1.9, 1.9]) { mesh(car, new THREE.CylinderGeometry(0.7, 0.7, 0.45, 24), flat("#16161a"), sx, 0.7, sz).rotation.z = Math.PI / 2; mesh(car, new THREE.CylinderGeometry(0.32, 0.32, 0.5, 16), flat("#dfe3ea", 0.2, 0.8), sx, 0.7, sz).rotation.z = Math.PI / 2; }
  for (const sx of [-1.1, 1.1]) box(car, lamp, 0.6, 0.35, 0.1, sx, 1.35, 3.02);
  const trees = [[-9.6, -6], [10.6, -9], [-21, -12], [20, -11]].map(([x, z]) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    mesh(g, new THREE.CylinderGeometry(0.3, 0.45, 4.4, 10), wood, 0, 2.2, 0);
    for (let i = 0; i < 12; i++) mesh(g, new THREE.SphereGeometry(1.1 + r() * 0.7, 14, 10), flat(i % 2 ? "#3f8f3a" : "#54a844", 0.95), (r() - 0.5) * 3, 5 + r() * 2.6, (r() - 0.5) * 2.4);
    return g;
  });
  // everything the blast adds
  const fxRoot = new THREE.Group(); scene.add(fxRoot);
  const cols = ["#f6f6f0", "#e8443c", "#2f8fd8", "#f2b428", "#fbfaf4", "#46c070"];
  const junk = Array.from({ length: 90 }, (_, i) => {
    const o = box(fxRoot, flat(cols[i % 6], 0.8), 0.3 + r() * 0.55, 0.06 + r() * 0.2, 0.3 + r() * 0.6, 0, 0, 0);
    return { o, v: new THREE.Vector3((r() - 0.5) * 0.9, 0.1 + r() * 0.75, 0.2 + r() * 0.75), spin: r() * 0.6, d: r() * 14, from: new THREE.Vector3(3.4 + (r() - 0.5) * 5, 1 + r() * 3.5, -11.4) };
  });
  const rings = Array.from({ length: 6 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035, 8, 80), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, depthWrite: false })); m.position.set(3.4, 2.8, -11); fxRoot.add(m); return m; });
  const update = (f: number) => {
    const t = f - p.t0;
    for (const q of roofs) {
      const u = Math.max(0, t - q.delay), up = u ? q.lift * Math.max(0, Math.sin(Math.min(1, u / 26) * Math.PI)) + (u > 26 ? 0 : 0.2 * Math.sin(u * 2)) : 0;
      q.g.position.y = q.y + up; q.g.rotation.z = q.tilt * (up / Math.max(1, q.lift)) + (u > 26 ? q.tilt * 0.22 : 0);
    }
    for (const j of junk) {
      const u = t - j.d;
      j.o.visible = u >= 0;
      if (u < 0) continue;
      j.o.position.copy(j.from).addScaledVector(j.v, u); j.o.position.y = Math.max(0.1, j.o.position.y - 0.012 * u * u);
      const air = j.o.position.y > 0.12 ? u : 20;
      j.o.rotation.set(air * j.spin, air * j.spin * 0.6, air * j.spin * 1.3);
    }
    rings.forEach((m, i) => {
      const u = (t / 24 + i / 6) % 1;
      m.visible = t >= 0; m.scale.setScalar(2 + u * 17); m.position.z = -11 + u * 9;
      (m.material as THREE.MeshBasicMaterial).opacity = 0.55 * (1 - u);
    });
    const shake = t >= 4 ? Math.sin(t * 2.2) * Math.exp(-(t - 4) / 30) : 0;
    car.rotation.z = shake * 0.09; car.position.y = Math.abs(shake) * 0.5;
    lamp.emissiveIntensity = t >= 4 && Math.floor(t / 5) % 2 === 0 ? 2.4 : 0;
    trees.forEach((g, i) => { const bend = t > 3 ? Math.min(1, (t - 3) / 6) : 0, side = g.position.x < 3.4 ? 1 : -1; g.rotation.z = side * bend * (0.24 + 0.05 * Math.sin(f * 0.9 + i)); g.rotation.x = bend * 0.1; });
  };
  update(0);
  return [{ object: fxRoot, update }];
};
