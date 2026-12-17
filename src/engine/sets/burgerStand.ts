// BIG BUN BURGERS street corner: brick shopfront with serving window, striped awning, MEGA BURGER poster, sidewalk, road and
// neighbours. Hero props (sign, awning, cat, duck, pump, cone, menu board) are shared Sculta .glb files placed in the shot's vfx list.
// setParams: posterHole (true after the burger is pulled out of the poster).
import * as THREE from "three";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeAsphaltPbr, makeBrickPbr, makeFlagstonePbr, makePlasterPbr } from "../tex/pbr";
import { addCinemaTree } from "./cinemaProps";
import { getImg } from "../vfx/glbProp";

export const POSTER = { x: 6.4, y: 5.6, w: 3.6, h: 5.2 };
export const WINDOW = { x: -2.6, y: 4.5, w: 5.2, h: 3.0 };

const mat = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const box = (p: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number) => {
  const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; p.add(o); return o;
};
const pbr = (m: { map: THREE.Texture; bumpMap: THREE.Texture; roughnessMap: THREE.Texture }, extra: THREE.MeshPhysicalMaterialParameters = {}) =>
  mat({ map: m.map, bumpMap: m.bumpMap, bumpScale: 1.2, roughnessMap: m.roughnessMap, roughness: 1, metalness: 0, ...extra });

const flat = (p: THREE.Object3D, w: number, h: number, m: THREE.Material, x: number, y: number, z: number) => {
  const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.x = -Math.PI / 2; o.receiveShadow = true; p.add(o); return o;
};

const burgerArt = (g: CanvasRenderingContext2D, cx: number, cy: number, r: number, hole: boolean) => {
  const layer = (dy: number, w: number, h: number, c: string) => { g.fillStyle = c; g.beginPath(); g.ellipse(cx, cy + dy, w, h, 0, 0, Math.PI * 2); g.fill(); };
  if (hole) { // dark cut-out where the burger used to be
    g.fillStyle = "#1b1410";
    g.beginPath(); g.ellipse(cx, cy - r * 0.45, r, r * 0.55, 0, Math.PI, 0); g.fill();
    g.fillRect(cx - r, cy - r * 0.45, r * 2, r * 0.9); g.beginPath(); g.ellipse(cx, cy + r * 0.45, r, r * 0.4, 0, 0, Math.PI); g.fill();
    return;
  }
  layer(r * 0.5, r, r * 0.38, "#d9902f");           // bottom bun
  layer(r * 0.28, r * 1.02, r * 0.2, "#6a3a1f");   // patty
  layer(r * 0.12, r * 1.08, r * 0.14, "#8ecf3b");  // lettuce
  layer(-0.02 * r, r * 1.0, r * 0.12, "#f4c542");  // cheese
  layer(-r * 0.35, r, r * 0.62, "#e8a13d");        // top bun
  g.fillStyle = "#fff1c9"; for (let i = 0; i < 14; i++) { g.beginPath(); g.ellipse(cx + (((i * 53) % 100) - 50) / 50 * r * 0.7, cy - r * 0.55 + (((i * 37) % 60) - 30) / 60 * r * 0.28, 7, 4, i, 0, Math.PI * 2); g.fill(); }
};

const posterTex = (hole: boolean) => {
  const { canvas, ctx: g } = makeCanvas(512, 740);
  g.fillStyle = "#f6d23c"; g.fillRect(0, 0, 512, 740);
  g.fillStyle = "#d42a1e"; g.fillRect(0, 0, 512, 120);
  g.fillStyle = "#fff"; g.font = "bold 76px Arial Black, Arial"; g.textAlign = "center"; g.fillText("NEW!", 256, 88);
  burgerArt(g, 256, 330, 190, hole);
  g.fillStyle = "#d42a1e"; g.font = "bold 66px Arial Black, Arial"; g.fillText("MEGA BURGER", 256, 560);
  g.fillStyle = "#1b1410"; g.font = "bold 54px Arial Black, Arial"; g.fillText("ONLY $4.99", 256, 628);
  g.font = "18px Arial"; g.fillText("*Poster not included", 256, 700);
  return toTexture(canvas);
};

export const buildBurgerStand = (scene: THREE.Scene, p: Record<string, unknown>) => {
  const g = new THREE.Group(); scene.add(g);
  // sidewalk (herringbone-ish flagstone), curb and road
  flat(g, 90, 9, pbr(makeFlagstonePbr("#bdb4a4", 981, 16, 1.6)), 0, 0, 0);
  box(g, 90, 0.3, 0.5, mat({ color: "#9a968c", roughness: 0.9 }), 0, -0.1, 4.75);
  flat(g, 90, 40, pbr(makeAsphaltPbr("#3f4349", 901, 18, 4)), 0, -0.22, 25);
  box(g, 6, 0.02, 0.35, mat({ color: "#e8e2c8", roughness: 0.8 }), -9, -0.19, 18);
  box(g, 6, 0.02, 0.35, mat({ color: "#e8e2c8", roughness: 0.8 }), 4, -0.19, 18);
  box(g, 6, 0.02, 0.35, mat({ color: "#e8e2c8", roughness: 0.8 }), 17, -0.19, 18);
  // brick shopfront
  const brick = pbr(makeBrickPbr("#a24a34", 803, 9, 3.2));
  box(g, 90, 15, 1.2, brick, 0, 7.5, -4.7);
  box(g, 90, 0.5, 1.5, mat({ color: "#e5dccb", roughness: 0.8 }), 0, 15.2, -4.6);   // cornice
  box(g, 90, 0.9, 1.4, mat({ color: "#3a3430", roughness: 0.85 }), 0, 0.45, -4.6);  // plinth
  // serving window: dark interior, frame, counter, shelf
  const W = WINDOW;
  box(g, W.w, W.h, 0.08, mat({ color: "#2a1d16", roughness: 0.9 }), W.x, W.y, -4.06);
  box(g, W.w, 0.8, 0.1, mat({ color: "#4a2a1a", roughness: 0.6 }), W.x, W.y + W.h / 2 - 0.4, -4.0);   // dark valance inside
  box(g, 0.28, W.h + 0.6, 0.35, mat({ color: "#f0e6d2", roughness: 0.5 }), W.x - W.w / 2 - 0.14, W.y, -3.95);
  box(g, 0.28, W.h + 0.6, 0.35, mat({ color: "#f0e6d2", roughness: 0.5 }), W.x + W.w / 2 + 0.14, W.y, -3.95);
  box(g, W.w + 0.8, 0.28, 0.35, mat({ color: "#f0e6d2", roughness: 0.5 }), W.x, W.y + W.h / 2 + 0.14, -3.95);
  box(g, W.w + 1.2, 0.34, 1.5, mat({ color: "#7b4a2b", roughness: 0.5 }), W.x, W.y - W.h / 2 - 0.17, -3.55);   // counter ledge
  // striped awning over the serving window (tilted slab with red/white canvas stripes)
  {
    const { canvas, ctx: c } = makeCanvas(256, 64);
    for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? "#f7f2e6" : "#d4382c"; c.fillRect(i * 32, 0, 32, 64); }
    const aw = new THREE.Mesh(new THREE.BoxGeometry(W.w + 1.4, 0.12, 2.3), mat({ map: toTexture(canvas), roughness: 0.85, side: THREE.DoubleSide }));
    aw.position.set(W.x, W.y + W.h / 2 + 1.1, -3.0); aw.rotation.x = 0.34; aw.castShadow = true; aw.receiveShadow = true; g.add(aw);
    box(g, W.w + 1.4, 0.55, 0.06, mat({ map: toTexture(canvas), roughness: 0.85 }), W.x, W.y + W.h / 2 + 0.55 - 0.02, -1.95).rotation.x = 0;
  }
  // MEGA BURGER poster on a pale panel
  const P = POSTER;
  box(g, P.w + 0.5, P.h + 0.5, 0.1, mat({ color: "#2b2622", roughness: 0.6 }), P.x, P.y, -4.02);
  const photo = typeof p.tex === "string" ? getImg(p.tex) : undefined;
  const post = new THREE.Mesh(new THREE.PlaneGeometry(P.w, P.h), mat({ map: photo ?? posterTex(!!p.posterHole), roughness: 0.45, clearcoat: 0.3, clearcoatRoughness: 0.35 }));
  post.position.set(P.x, P.y, -3.95); post.receiveShadow = true; g.add(post);
  // neighbour shops left and right, plain doors
  for (const x of [-16, 14, 24]) { box(g, 4.2, 7, 0.2, mat({ color: "#2f3f55", roughness: 0.4 }), x, 3.6, -4.0); box(g, 3.2, 3.4, 0.15, mat({ color: "#bcd4e4", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.55 }), x, 5.2, -3.95); }
  // across the street: plaster buildings with window grids
  const plaster = pbr(makePlasterPbr("#e2d4b9", 955, 6, 2));
  for (const [x, w, h] of [[-26, 14, 16], [-8, 16, 20], [12, 14, 15], [30, 16, 18]] as const) {
    box(g, w, h, 8, plaster, x, h / 2 - 0.2, 46);
    for (let i = 0; i < Math.floor(w / 3.4); i++) for (let j = 0; j < Math.floor(h / 4.2); j++) box(g, 1.7, 2.4, 0.1, mat({ color: "#35495e", roughness: 0.08, metalness: 0.2 }), x - w / 2 + 2.2 + i * 3.4, 3 + j * 4.2, 41.95);
  }
  // street trees on the kerb and in the distance (sculpted foliage from the cinema kit)
  addCinemaTree(g, -14, 6.6, 1.0, 11); addCinemaTree(g, 12, 6.4, 0.95, 12); addCinemaTree(g, 28, 6.5, 1.05, 13); addCinemaTree(g, -32, 6.5, 1.0, 14);
  // lamp post
  box(g, 0.3, 11, 0.3, mat({ color: "#26292c", roughness: 0.5, metalness: 0.5 }), 9.5, 5.5, 4.4);
  box(g, 1.8, 0.3, 0.3, mat({ color: "#26292c", roughness: 0.5, metalness: 0.5 }), 8.7, 11, 4.4);
  return [];
};
