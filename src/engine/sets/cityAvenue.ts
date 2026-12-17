// SET R — a wide city avenue under an overcast sky (the road of the dog-and-police funny remix).
// The road runs along +x with its centre line at z = 0: asphalt from z -13 to 13 (centre dashes, edge lines, a crosswalk),
// pavements and kerbs, then two rows of colourful 4-6 storey buildings with shop fronts, awnings, balconies and rooftop tanks,
// street lamps, bare winter trees, a few parked cars and grey hills in the haze behind. Units are studs, ground is y = 0.
// The camera usually travels beside the action at z 12 to 20 looking toward -z; the near row of buildings (z > 0) faces -z.
import * as THREE from "three";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { rng } from "../core/rng";

export type CityAvenueParams = {
  seed: number;
  /** x range of the road and the buildings */
  x0: number; x1: number;
  /** half width of the asphalt */
  half: number;
  /** building rows: which sides get buildings, and how tall (floors) */
  sides: ("near" | "far")[];
  floors: [number, number];
  /** parked cars on the pavements and bare trees: 0 = none */
  cars: number; trees: boolean; lamps: boolean;
  /** wet road: lower roughness */
  wet: boolean;
  /** palette of the facades */
  palette: string[];
};
export const CITY_AVENUE_DEFAULTS: CityAvenueParams = {
  seed: 31, x0: -260, x1: 420, half: 13, sides: ["near", "far"], floors: [4, 6], cars: 5, trees: true, lamps: true, wet: true,
  palette: ["#e6d2a6", "#eba064", "#7fa6d2", "#f0d36a", "#dd8f7e", "#9cc79a", "#d6cfc2", "#6f95cf", "#e9a8b8"],
};

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const box = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};

// ---- textures (all seeded: every render process draws the same picture)
const asphaltTexture = (wet: boolean) => {
  const c = noiseCanvas({ size: 512, seed: 7, dark: wet ? "#5b5e65" : "#5f6267", light: wet ? "#8f939b" : "#979aa0", baseCells: 6, octaves: 5, contrast: 1.2, grain: 0.18 });
  const g = c.getContext("2d")!, r = rng(5);
  for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(20,22,26,${0.12 + r() * 0.2})`; g.lineWidth = 1 + r() * 1.5; g.beginPath(); const x = r() * 512, y = r() * 512; g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 120, y + (r() - 0.5) * 60); g.stroke(); }
  for (let i = 0; i < 16; i++) { const x = r() * 512, y = r() * 512, w = 30 + r() * 80, h = 10 + r() * 40; g.fillStyle = `rgba(30,32,38,${0.04 + r() * 0.05})`; g.beginPath(); g.ellipse(x, y, w, h, r() * 3, 0, 7); g.fill(); } // patched and wet patches
  return c;
};
const pavementTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(256), r = rng(9);
  g.fillStyle = "#b9b4aa"; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) for (let x = 0; x < 256; x += 32) { const k = 0.9 + r() * 0.2; g.fillStyle = `rgb(${185 * k | 0},${180 * k | 0},${170 * k | 0})`; g.fillRect(x + 1.5, y + 1.5, 29, 29); }
  return c;
};

/** one building front: plaster, rows of windows (some shuttered, some with balconies), a shop front with an awning on the ground floor */
const facade = (color: string, floors: number, seed: number) => {
  const W = 512, FH = 112, H = FH * floors + 40, { canvas: c, ctx: g } = makeCanvas(W, H), r = rng(seed);
  const base = new THREE.Color(color);
  g.fillStyle = color; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 420; i++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.045)"; g.fillRect(r() * W, r() * H, 20 + r() * 70, 5 + r() * 30); }
  for (let i = 0; i < 7; i++) { const x = r() * W; const grd = g.createLinearGradient(x, 0, x + 10, 0); grd.addColorStop(0, "rgba(40,36,30,0)"); grd.addColorStop(0.5, `rgba(40,36,30,${0.07 + r() * 0.07})`); grd.addColorStop(1, "rgba(40,36,30,0)"); g.fillStyle = grd; g.fillRect(x, 0, 10, H); } // rain streaks
  const dark = "#" + base.clone().multiplyScalar(0.62).getHexString(), light = "#" + base.clone().lerp(new THREE.Color("#ffffff"), 0.5).getHexString();
  const cols = 4, ww = 64, wh = 62, step = W / cols;
  for (let f = 0; f < floors; f++) {
    const top = H - 40 - (f + 1) * FH;
    if (f === 0) continue; // ground floor is the shop front
    g.fillStyle = dark; g.fillRect(0, top + FH - 5, W, 5);                // floor band
    for (let k = 0; k < cols; k++) {
      const x = k * step + (step - ww) / 2, y = top + 22;
      g.fillStyle = light; g.fillRect(x - 6, y - 6, ww + 12, wh + 12);
      const sky = g.createLinearGradient(0, y, 0, y + wh); sky.addColorStop(0, "#9fb1c6"); sky.addColorStop(1, "#4a5666");
      g.fillStyle = sky; g.fillRect(x, y, ww, wh);
      g.fillStyle = "rgba(255,255,255,0.28)"; g.beginPath(); g.moveTo(x + 6, y + wh); g.lineTo(x + 28, y); g.lineTo(x + 40, y); g.lineTo(x + 18, y + wh); g.fill(); // glass glint
      g.fillStyle = light; g.fillRect(x + ww / 2 - 2, y, 4, wh);          // mullion
      const kind = r();
      if (kind < 0.25) { g.fillStyle = dark; g.fillRect(x - 12, y - 4, 12, wh + 8); g.fillRect(x + ww, y - 4, 12, wh + 8); }               // shutters
      else if (kind < 0.55) { g.fillStyle = "#3a3f48"; g.fillRect(x - 10, y + wh - 8, ww + 20, 7); for (let b = 0; b < 9; b++) g.fillRect(x - 8 + b * 9, y + wh - 24, 2.5, 17); g.fillRect(x - 10, y + wh - 26, ww + 20, 3); } // balcony rail
      else if (kind < 0.7) { g.fillStyle = "rgba(240,236,226,0.55)"; g.fillRect(x + 4, y + 4, ww - 8, 22); }                              // curtain
    }
  }
  g.fillStyle = dark; g.fillRect(0, 0, W, 14);                              // cornice
  g.fillStyle = light; g.fillRect(0, 14, W, 4);
  // shop front across the ground floor
  const gy = H - 40 - FH, shop = ["#c8392e", "#2f6fa8", "#2e8b57", "#e0a02a", "#7b4a9a"][Math.floor(r() * 5)];
  g.fillStyle = "#3a3633"; g.fillRect(0, gy + 8, W, FH + 40 - 8);
  const shops = 2 + Math.floor(r() * 2), sw = W / shops;
  for (let s = 0; s < shops; s++) {
    const x = s * sw + 10, w = sw - 20, col = shop;
    g.fillStyle = "#b9c4cc"; g.fillRect(x, gy + 38, w, FH + 40 - 52);         // shop glass
    const gl = g.createLinearGradient(0, gy + 38, 0, gy + FH); gl.addColorStop(0, "#8fa2b4"); gl.addColorStop(1, "#d8cfa8"); g.fillStyle = gl; g.fillRect(x + 4, gy + 42, w - 8, FH + 40 - 62);
    g.fillStyle = "rgba(255,255,255,0.22)"; g.beginPath(); g.moveTo(x + 14, gy + FH + 20); g.lineTo(x + 50, gy + 42); g.lineTo(x + 70, gy + 42); g.lineTo(x + 34, gy + FH + 20); g.fill();
    g.fillStyle = col; g.fillRect(x - 4, gy + 14, w + 8, 26);                 // sign band
    g.fillStyle = "rgba(255,255,255,0.8)"; g.fillRect(x + 12, gy + 21, w * 0.45, 5); g.fillRect(x + 12, gy + 30, w * 0.3, 4); // a pretend shop name
    g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(x - 4, gy + 40, w + 8, 4);                  // shadow under the sign (the awning itself is 3D)
    g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(x - 4, gy + 50, w + 8, 3);
  }
  const t = toTexture(c); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return { t, shops, shop };
};

const GREY_SIDE = "#b8b2a8";

export const buildCityAvenue = (scene: THREE.Scene, P: CityAvenueParams) => {
  const r = rng(P.seed), L = P.x1 - P.x0, cx = (P.x0 + P.x1) / 2;
  // ground and road
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(L + 800, 900), std({ color: "#8d8f86", roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(cx, -0.06, 0); ground.receiveShadow = true; scene.add(ground);
  const asphalt = toTexture(asphaltTexture(P.wet), [L / 40, 1]);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(L, P.half * 2), std({ map: asphalt, roughness: P.wet ? 0.5 : 0.85, metalness: P.wet ? 0.05 : 0 }));
  road.rotation.x = -Math.PI / 2; road.position.set(cx, 0, 0); road.receiveShadow = true; scene.add(road);
  const paint = std({ color: "#ecebe4", roughness: 0.7 }), yellow = std({ color: "#e0c040", roughness: 0.7 });
  for (let x = P.x0; x < P.x1; x += 8) box(scene, paint, 4.2, 0.03, 0.28, x, 0.03, 0);                            // centre dashes
  for (const z of [-P.half + 1.2, P.half - 1.2]) box(scene, paint, L, 0.03, 0.26, cx, 0.03, z);                   // edge lines
  for (const z of [-5.2, 5.2]) for (let x = P.x0; x < P.x1; x += 20) box(scene, yellow, 0.7, 0.03, 0.16, x + 10, 0.03, z);
  for (let k = 0; k < 9; k++) box(scene, paint, 1.5, 0.03, P.half * 1.7, 70 + k * 2.6, 0.032, 0);                 // crosswalk at x 70
  // pavements and kerbs
  const paving = std({ map: toTexture(pavementTexture(), [L / 6, 1]), roughness: 0.9 }), kerb = std({ color: "#9b968c", roughness: 0.85 });
  for (const s of [-1, 1]) { box(scene, paving, L, 0.5, 6, cx, 0.25, s * (P.half + 3)); box(scene, kerb, L, 0.62, 0.5, cx, 0.31, s * (P.half + 0.25)); }
  // buildings
  const cache = new Map<string, ReturnType<typeof facade>>();
  const front = (ci: number, fl: number) => { const k = ci + "_" + fl; let t = cache.get(k); if (!t) cache.set(k, (t = facade(P.palette[ci], fl, P.seed * 13 + ci * 7 + fl))); return t; };
  type Inst = { p: [number, number, number]; sc: [number, number, number]; col?: string; rot?: [number, number, number] };
  const slabs: Inst[] = [], bars: Inst[] = [], acs: Inst[] = [], awnings: Inst[] = [], dishes: Inst[] = [];
  const cornice = std({ color: "#d9d3c8", roughness: 0.85 });
  const side = std({ color: GREY_SIDE, roughness: 0.95 }), roof = std({ color: "#6e665e", roughness: 0.95 }), tank = std({ color: "#8a8f96", roughness: 0.6, metalness: 0.3 });
  for (const row of P.sides) {
    const s = row === "near" ? 1 : -1, face = row === "near" ? 5 : 4;        // BoxGeometry face of the road-facing wall
    let x = P.x0 - 10;
    while (x < P.x1 + 10) {
      const w = 14 + r() * 10, floors = P.floors[0] + Math.floor(r() * (P.floors[1] - P.floors[0] + 1)), h = floors * 4.3 + 1.6, d = 18 + r() * 8, ci = Math.floor(r() * P.palette.length);
      const bm: THREE.Material[] = [side, side, roof, side, side, side]; const fr = front(ci, floors); bm[face] = std({ map: fr.t, roughness: 0.9 });
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), bm);
      m.position.set(x + w / 2, h / 2, s * (P.half + 6 + d / 2)); m.castShadow = m.receiveShadow = true; scene.add(m);
      // 3D details on the front: balconies with rails, air conditioners, dishes, shop awnings and a cornice
      {
        const bay = w / 4, winW = bay * 0.5, H = 112 * floors + 40, zF = s * (P.half + 6), yW = (yc: number) => ((H - yc) * h) / H;
        for (let f = 1; f < floors; f++) {
          const top = H - 40 - (f + 1) * 112, ySill = yW(top + 84);
          for (let k = 0; k < 4; k++) {
            const cxw = x + bay * (k + 0.5), rr = r();
            if (rr < 0.34) {
              const bw = winW + 1.4, zc = zF - s * 0.8;
              slabs.push({ p: [cxw, ySill - 0.12, zc], sc: [bw, 0.24, 1.6], col: "#d4cdc0" });
              for (const yy of [0.95, 0.5]) { bars.push({ p: [cxw, ySill + yy, zF - s * 1.55], sc: [bw, 0.09, 0.09] }); for (const sx of [-1, 1]) bars.push({ p: [cxw + (sx * bw) / 2, ySill + yy, zc], sc: [0.09, 0.09, 1.5] }); }
              for (const sx of [-0.5, 0.5, -0.17, 0.17]) bars.push({ p: [cxw + sx * bw, ySill + 0.5, zF - s * 1.55], sc: [0.07, 0.95, 0.07] });
              if (r() < 0.4) dishes.push({ p: [cxw + (r() - 0.5) * bw * 0.6, ySill + 1.1, zF - s * 1.2], sc: [0.9, 0.9, 0.9], rot: [s * -0.9, 0, 0] });
            } else if (rr < 0.5) acs.push({ p: [cxw + (r() - 0.5) * 0.5, ySill - 0.55, zF - s * 0.45], sc: [1.2, 0.8, 0.8] });
          }
        }
        for (let k = 0; k < fr.shops; k++) awnings.push({ p: [x + (w * (k + 0.5)) / fr.shops, 3.35, zF - s * 0.95], sc: [(w / fr.shops) * 0.9, 0.14, 2.0], col: fr.shop, rot: [0.38, s > 0 ? Math.PI : 0, 0] });
        const cm = new THREE.Mesh(new THREE.BoxGeometry(w + 0.9, 0.6, 1.5), cornice); cm.position.set(x + w / 2, h + 0.05, zF - s * 0.55); cm.castShadow = true; scene.add(cm);
        const bs = new THREE.Mesh(new THREE.BoxGeometry(w, 0.3, 0.5), cornice); bs.position.set(x + w / 2, 4.55, zF - s * 0.25); scene.add(bs);
      }
      if (r() < 0.5) { const tk = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 2.2, 12), tank); tk.position.set(x + w * (0.2 + r() * 0.6), h + 1.1, s * (P.half + 6 + d * (0.3 + r() * 0.4))); tk.castShadow = true; scene.add(tk); }
      if (r() < 0.4) box(scene, roof, 2.4, 2.2, 2.4, x + w * (0.2 + r() * 0.6), h + 1.1, s * (P.half + 6 + d * 0.5));
      x += w + (r() < 0.12 ? 6 + r() * 8 : 0.1);                            // now and then a side street gap
    }
  }
  const pole = std({ color: "#6f747c", roughness: 0.6, metalness: 0.4 });
  const dummy = new THREE.Object3D(); dummy.rotation.order = "YXZ";
  const instanced = (geo: THREE.BufferGeometry, mat: THREE.Material, list: Inst[]) => {
    if (!list.length) return null;
    const m = new THREE.InstancedMesh(geo, mat, list.length);
    list.forEach((it, i) => { dummy.position.set(...it.p); dummy.rotation.set(...(it.rot ?? [0, 0, 0])); dummy.scale.set(...it.sc); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix); if (it.col) m.setColorAt(i, new THREE.Color(it.col)); });
    m.instanceMatrix.needsUpdate = true; m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m;
  };
  const unit = new THREE.BoxGeometry(1, 1, 1);
  instanced(unit, std({ color: "#ffffff", roughness: 0.9 }), slabs);
  instanced(unit, std({ color: "#2f343c", roughness: 0.6, metalness: 0.4 }), bars);
  instanced(unit, std({ color: "#e6e8ea", roughness: 0.7 }), acs);
  const stripes = (() => { const { canvas: c, ctx: g } = makeCanvas(64, 8); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#ffffff" : "#dcdcdc"; g.fillRect(i * 8, 0, 8, 8); } return toTexture(c); })();
  instanced(unit, std({ map: stripes, color: "#ffffff", roughness: 0.8 }), awnings);
  instanced(new THREE.SphereGeometry(0.55, 10, 4, 0, Math.PI * 2, 0, Math.PI / 2), std({ color: "#f0f0f0", roughness: 0.5, side: THREE.DoubleSide }), dishes);
  // street furniture
  const bollards: Inst[] = [], bins: Inst[] = [], poles: Inst[] = [], signs: Inst[] = [], pots: Inst[] = [], shrubs: Inst[] = [];
  for (const sg of [-1, 1]) {
    for (let x = P.x0 + 6; x < P.x1; x += 9) bollards.push({ p: [x, 0.95, sg * (P.half + 0.95)], sc: [0.45, 1.4, 0.45] });
    for (let x = P.x0 + 40; x < P.x1; x += 52) bins.push({ p: [x, 1.35, sg * (P.half + 5.2)], sc: [1.2, 1.7, 1.2] });
    for (let x = P.x0 + 20; x < P.x1; x += 61) { poles.push({ p: [x, 4, sg * (P.half + 1.6)], sc: [0.2, 7, 0.2] }); signs.push({ p: [x, 7.2, sg * (P.half + 1.6 - sg * 0.2)], sc: [1.8, 1.8, 0.12], col: Math.floor(x / 61) % 2 ? "#2a6fc4" : "#d93a30" }); }
    for (let x = P.x0 + 25; x < P.x1; x += 17 + r() * 14) { pots.push({ p: [x, 0.95, sg * (P.half + 5.4)], sc: [1.5, 0.9, 1.5] }); shrubs.push({ p: [x, 1.9, sg * (P.half + 5.4)], sc: [1.2, 1.1, 1.2], col: ["#4f7a45", "#5d8a4a", "#3f6a3a"][Math.floor(r() * 3)] }); }
  }
  instanced(new THREE.CylinderGeometry(0.5, 0.5, 1, 10), std({ color: "#4b4f57", roughness: 0.7, metalness: 0.2 }), bollards);
  instanced(new THREE.CylinderGeometry(0.5, 0.42, 1, 12), std({ color: "#3d6b4a", roughness: 0.7 }), bins);
  instanced(new THREE.CylinderGeometry(0.5, 0.5, 1, 6), std({ color: "#6f747c", roughness: 0.6, metalness: 0.4 }), poles);
  instanced(new THREE.CylinderGeometry(0.5, 0.5, 1, 20), std({ color: "#ffffff", roughness: 0.5 }), signs.map((q) => ({ ...q, rot: [Math.PI / 2, 0, 0] as [number, number, number] })));
  instanced(unit, std({ color: "#9b958b", roughness: 0.9 }), pots);
  instanced(new THREE.IcosahedronGeometry(0.5, 1), std({ color: "#ffffff", roughness: 0.95 }), shrubs);
  // zebra crossing with a stop line, traffic lights, manholes, drains and a bus shelter
  for (const z of [-1, 1]) box(scene, paint, 1.0, 0.03, P.half - 1.5, 66.4, 0.033, z * (P.half / 2 + 0.6));
  const dark = std({ color: "#202228", roughness: 0.6 });
  for (const [x, z] of [[62, P.half + 1.4], [78, -(P.half + 1.4)]] as [number, number][]) {
    const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.25, 9, 8), pole); pl.position.set(x, 4.5, z); pl.castShadow = true; scene.add(pl);
    box(scene, dark, 1.2, 3.2, 1.2, x, 9.4, z); for (const [dy, c, e] of [[1.0, "#ff3a2a", 0.9], [0, "#2a2a2a", 0], [-1.0, "#3aff7a", 0.35]] as [number, string, number][]) { const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.42, 10, 8), std({ color: c, emissive: new THREE.Color(c), emissiveIntensity: e })); lamp.position.set(x, 9.4 + dy, z - Math.sign(z) * 0.55); scene.add(lamp); }
  }
  const mh = std({ color: "#3b3d42", roughness: 0.5, metalness: 0.4 });
  for (const [x, z] of [[-30, 4], [20, -4], [110, 3], [160, -3], [230, 5], [30, 7]] as [number, number][]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.05, 20), mh); m.position.set(x, 0.045, z); m.receiveShadow = true; scene.add(m); box(scene, std({ color: "#2c2e32" }), 0.1, 0.06, 1.7, x, 0.07, z); box(scene, std({ color: "#2c2e32" }), 1.7, 0.06, 0.1, x, 0.07, z); }
  for (const sg of [-1, 1]) for (let x = P.x0 + 15; x < P.x1; x += 44) box(scene, std({ color: "#25272b", roughness: 0.6 }), 2.8, 0.05, 0.6, x, 0.05, sg * (P.half - 0.35));
  const shelter = (x: number, sg: number) => {
    const grp = new THREE.Group(), z = sg * (P.half + 3.2), glassM = new THREE.MeshStandardMaterial({ color: "#a8c4dc", transparent: true, opacity: 0.35, roughness: 0.1 });
    box(grp, std({ color: "#3d444d", metalness: 0.4, roughness: 0.5 }), 8, 0.3, 3.2, x, 6.4, z); for (const dx of [-3.8, 3.8]) box(grp, pole, 0.3, 6.2, 0.3, x + dx, 3.2, z - sg * 1.4);
    box(grp, glassM, 7.6, 5.4, 0.1, x, 3.4, z + sg * 1.5); box(grp, std({ color: "#7a5a3a", roughness: 0.8 }), 5.5, 0.3, 1.0, x, 1.6, z + sg * 1.0);
    box(grp, std({ color: "#ffffff", roughness: 0.4, emissive: new THREE.Color("#e8f0ff"), emissiveIntensity: 0.25 }), 1.7, 3.4, 0.2, x + 3.2, 3.6, z - sg * 1.4);
    scene.add(grp);
  };
  shelter(120, -1); shelter(-40, 1); shelter(330, -1);
  // lamps, trees, parked cars along both pavements
  const bulb = std({ color: "#fff2c8", emissive: new THREE.Color("#ffe9a8"), emissiveIntensity: 0.4 });
  if (P.lamps) for (const s of [-1, 1]) for (let x = P.x0 + 14; x < P.x1; x += 38) {
    const lz = s * (P.half + 1.2);
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, 11, 8), pole); p.position.set(x, 5.5, lz); p.castShadow = true; scene.add(p);
    box(scene, pole, 0.2, 0.2, 3.2, x, 11, lz - s * 1.5); box(scene, bulb, 0.9, 0.35, 1.5, x, 10.8, lz - s * 3.0);
  }
  if (P.trees) for (const s of [-1, 1]) for (let x = P.x0 + 30; x < P.x1; x += 34 + r() * 14) {
    const tz = s * (P.half + 2.4), trunk = std({ color: "#5a4b40", roughness: 1 });
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.42, 5.5, 8), trunk); t.position.set(x, 2.75, tz); t.castShadow = true; scene.add(t);
    for (let b = 0; b < 6; b++) { const a = r() * 6.28, len = 2.2 + r() * 1.8, br = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.13, len, 5), trunk); br.position.set(x + Math.cos(a) * len * 0.3, 5.4 + r() * 1.6, tz + Math.sin(a) * len * 0.3); br.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9); br.castShadow = true; scene.add(br); }
  }
  const carCols = ["#6a7a8a", "#a8a49c", "#2e3a4a", "#9a3a32", "#d8d4c8"];
  for (let i = 0; i < P.cars; i++) {
    const x = P.x0 + 40 + r() * (L - 80), s = r() < 0.5 ? -1 : 1, g = new THREE.Group(), col = std({ color: carCols[i % carCols.length], roughness: 0.4, metalness: 0.2 }), glass = std({ color: "#1d242c", roughness: 0.2 });
    box(g, col, 9.2, 1.7, 4.0, 0, 1.55, 0); box(g, glass, 4.6, 1.3, 3.7, -0.4, 3.05, 0); box(g, col, 4.8, 0.14, 3.8, -0.4, 3.75, 0);
    for (const wx of [-3, 3]) for (const wz of [-1.9, 1.9]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.6, 14), std({ color: "#17181a", roughness: 0.8 })); wh.rotation.x = Math.PI / 2; wh.position.set(wx, 0.85, wz); wh.castShadow = true; g.add(wh); }
    g.position.set(x, 0.5, s * (P.half + 0.9)); g.rotation.y = 0; scene.add(g);
  }
  // grey hills in the haze, behind both rows
  const hillMat = std({ color: "#7e867a", roughness: 1 });
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const h = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 8), hillMat); const sc = 70 + r() * 90; h.scale.set(sc * 1.6, sc * (0.5 + r() * 0.4), sc); h.position.set(P.x0 + i * (L / 8), -8, s * (250 + r() * 90)); scene.add(h); }
};
