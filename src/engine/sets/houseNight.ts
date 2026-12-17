// A suburban house front at night, seen from the lawn: clapboard wall, door, bushes, picket fence, stars. The roof and
// the glowing windows belong to the `houseBlast` effect, so that they can jump and burst. Camera side is +z. Seeded.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, softDiscTexture, toTexture } from "../tex/textures";

export const HOUSE = { w: 16, h: 9, z: -4, windows: [[-4.2, 4.2], [4.2, 4.2]] as const, winW: 4, winH: 3.8 };

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, roughness = 0.85) => std({ color, roughness });
const mesh = (p: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, cast = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; p.add(m); return m;
};
const box = (p: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => mesh(p, new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const { canvas, ctx } = makeCanvas(w, h); draw(ctx); return toTexture(canvas, [rx, ry]); };

export const buildHouseNight = (scene: THREE.Object3D) => {
  const r = rng(901);
  const grass = paint(512, 512, (g) => {
    g.fillStyle = "#2f5a34"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 5000; i++) { g.fillStyle = r() < 0.5 ? "rgba(140,200,110,0.3)" : "rgba(0,20,0,0.35)"; g.fillRect(r() * 512, r() * 512, 2, 3 + r() * 6); }
  }, 12, 12);
  mesh(scene, new THREE.PlaneGeometry(160, 160), std({ map: grass, roughness: 1 }), 0, 0, 0, false).rotation.x = -Math.PI / 2;
  for (let i = 0; i < 9; i++) box(scene, flat("#9a948c"), 2.6, 0.08, 1.3, (i % 2) * 0.1, 0.05, HOUSE.z + 1.4 + i * 1.7);
  const boards = paint(256, 256, (g) => {
    g.fillStyle = "#d9c39c"; g.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 256; y += 32) { g.fillStyle = "rgba(90,60,30,0.45)"; g.fillRect(0, y, 256, 4); g.fillStyle = "rgba(255,255,255,0.25)"; g.fillRect(0, y + 4, 256, 3); }
  }, 6, 3);
  box(scene, std({ map: boards, roughness: 0.9 }), HOUSE.w, HOUSE.h, 3, 0, HOUSE.h / 2, HOUSE.z - 1.5);
  const trim = flat("#f4ead8", 0.6);
  for (const x of [-HOUSE.w / 2, HOUSE.w / 2]) box(scene, trim, 0.45, HOUSE.h, 0.3, x, HOUSE.h / 2, HOUSE.z + 0.05);
  box(scene, trim, HOUSE.w + 0.5, 0.35, 0.35, 0, HOUSE.h, HOUSE.z + 0.05);
  box(scene, flat("#6a6460"), HOUSE.w + 0.3, 0.6, 3.2, 0, 0.3, HOUSE.z - 1.45);
  // door with a lamp over it
  box(scene, trim, 2.6, 4.9, 0.2, 0, 2.45, HOUSE.z + 0.02);
  box(scene, flat("#8a3a2a", 0.55), 2.1, 4.5, 0.2, 0, 2.3, HOUSE.z + 0.12);
  mesh(scene, new THREE.SphereGeometry(0.13, 12, 10), flat("#d8b24a", 0.3), 0.7, 2.2, HOUSE.z + 0.26);
  mesh(scene, new THREE.SphereGeometry(0.3, 16, 12), std({ color: "#fff0c0", emissive: "#ffd070", emissiveIntensity: 1.4 }), 0, 5.6, HOUSE.z + 0.3, false);
  const porch = new THREE.PointLight("#ffc878", 30, 14, 1.5); porch.position.set(0, 5.4, HOUSE.z + 1.6); scene.add(porch);
  // bushes and fence
  const bush = std({ color: "#2e6a38", roughness: 1, emissive: "#0a200e", emissiveIntensity: 0.5 });
  for (const x of [-6.6, -5.3, -3.6, -2.3, 2.3, 3.6, 5.3, 6.6]) {
    const s = 0.65 + r() * 0.35;
    mesh(scene, new THREE.IcosahedronGeometry(s, 2), bush, x, s * 0.7, HOUSE.z + 0.9);
  }
  const white = flat("#e8e4da", 0.7);
  for (let x = -13; x <= 13; x += 0.9) if (Math.abs(x) > 2.2) { box(scene, white, 0.34, 1.5, 0.12, x, 0.75, 6.5); mesh(scene, new THREE.ConeGeometry(0.24, 0.3, 4), white, x, 1.65, 6.5).rotation.y = Math.PI / 4; }
  for (const x of [-7.6, 7.6]) box(scene, white, 11, 0.18, 0.08, x, 1.0, 6.45);
  // stars and a moon
  const star = new THREE.MeshBasicMaterial({ color: "#fff6d8", fog: false });
  for (let i = 0; i < 160; i++) mesh(scene, new THREE.SphereGeometry(0.07 + r() * 0.09, 6, 4), star, -55 + r() * 110, 10 + r() * 55, -60, false);
  mesh(scene, new THREE.SphereGeometry(2.4, 32, 24), new THREE.MeshBasicMaterial({ color: "#f4ecd0", fog: false }), -11, 27, -55, false);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDiscTexture(128, 0.05), color: "#c8d0ff", transparent: true, depthWrite: false, opacity: 0.35, fog: false, blending: THREE.AdditiveBlending }));
  halo.position.set(-11, 27, -54); halo.scale.setScalar(14); scene.add(halo);
};
