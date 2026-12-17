// VET STREET: busy shop street of the "Never say vet" remix. The road runs along X (cars drive toward -X), shops on the far side (z = -16),
// red/white kerbs, a pavement on each side. Shop signs are canvas boards; the VET CLINIC and ADOPT ME PET SHOP signs are Sculta .glb files
// placed by the shot (so the Blender version uses the very same models). setParams: none.
import * as THREE from "three";
import { makeCanvas, toTexture } from "../tex/textures";
import { makeAsphaltPbr, makeFlagstonePbr, makePlasterPbr } from "../tex/pbr";
import { addCinemaTree } from "./cinemaProps";

const mat = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
const box = (p: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number) => {
  const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; p.add(o); return o;
};
const pbr = (m: { map: THREE.Texture; bumpMap: THREE.Texture; roughnessMap: THREE.Texture }, extra: THREE.MeshPhysicalMaterialParameters = {}) =>
  mat({ map: m.map, bumpMap: m.bumpMap, bumpScale: 1.2, roughnessMap: m.roughnessMap, roughness: 1, metalness: 0, ...extra });
const flat = (p: THREE.Object3D, w: number, h: number, m: THREE.Material, x: number, y: number, z: number) => {
  const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.x = -Math.PI / 2; o.receiveShadow = true; p.add(o); return o;
};

/** one shop slot every 16 studs along X: [x, wall colour, sign text, sign colour, sign text colour] ("" = the shot hangs a .glb sign there) */
const SHOPS: [number, string, string, string, string][] = [
  [-136, "#e9d9b0", "GOLD", "#f2c230", "#5a3a00"], [-120, "#cfe3d0", "PHARMACY", "#1f8a4c", "#ffffff"], [-104, "#f1c9b0", "NOODLES", "#d9452b", "#fff4d6"],
  [-88, "#d7e3f1", "PHONE SHOP", "#2f68b8", "#ffffff"], [-72, "#f2d7e4", "MILK TEA", "#e8913a", "#ffffff"],
  [-56, "#ffe6c7", "", "", ""],   // ADOPT ME PET SHOP (.glb sign hung by the shot)
  [-40, "#f3ecd8", "", "", ""],   // VET CLINIC (.glb sign hung by the shot)
  [-24, "#d9e6c9", "BAKERY", "#a3552b", "#fff1d9"], [-8, "#e8e2ef", "MARKET", "#6a4c93", "#ffffff"], [8, "#e9d9b0", "NOODLES", "#d9452b", "#fff4d6"],
  [24, "#cfe3d0", "PHARMACY", "#1f8a4c", "#ffffff"], [40, "#d7e3f1", "PHONE SHOP", "#2f68b8", "#ffffff"], [56, "#f2d7e4", "MILK TEA", "#e8913a", "#ffffff"],
  [72, "#f1c9b0", "NOODLES", "#d9452b", "#fff4d6"], [88, "#e9d9b0", "GOLD", "#f2c230", "#5a3a00"],
];

const signTex = (text: string, bg: string, fg: string) => {
  const { canvas, ctx: g } = makeCanvas(512, 128);
  g.fillStyle = bg; g.fillRect(0, 0, 512, 128);
  g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(8, 8, 496, 112);
  g.fillStyle = fg; g.font = "bold 70px Arial Black, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, 68, 470);
  return toTexture(canvas);
};

export const buildVetStreet = (scene: THREE.Scene, _p: Record<string, unknown>) => {
  const g = new THREE.Group(); scene.add(g);
  const ROAD_Z0 = -10, ROAD_Z1 = 14;
  // road, kerbs (red/white blocks like the reference), pavements
  flat(g, 260, ROAD_Z1 - ROAD_Z0, pbr(makeAsphaltPbr("#3b3f45", 901, 26, 4)), 0, 0, (ROAD_Z0 + ROAD_Z1) / 2);
  flat(g, 260, 8, pbr(makeFlagstonePbr("#c9c0ae", 981, 30, 1.6)), 0, 0.35, ROAD_Z0 - 4.5);
  flat(g, 260, 10, pbr(makeFlagstonePbr("#c9c0ae", 983, 30, 1.6)), 0, 0.35, ROAD_Z1 + 5.5);
  for (const zk of [ROAD_Z0 - 0.4, ROAD_Z1 + 0.4]) {
    box(g, 260, 0.35, 0.8, mat({ color: "#e8e4da", roughness: 0.8 }), 0, 0.17, zk);
    for (let i = -65; i < 65; i += 2) box(g, 2, 0.37, 0.82, mat({ color: "#c63a2e", roughness: 0.8 }), i * 2 + 1, 0.18, zk);
  }
  // lane lines: dashed centre, solid edge lines
  for (let x = -128; x < 130; x += 9) box(g, 5, 0.02, 0.35, mat({ color: "#ece6cf", roughness: 0.8 }), x, 0.03, 2);
  box(g, 260, 0.02, 0.3, mat({ color: "#ece6cf", roughness: 0.8 }), 0, 0.03, ROAD_Z0 + 1.2);
  box(g, 260, 0.02, 0.3, mat({ color: "#ece6cf", roughness: 0.8 }), 0, 0.03, ROAD_Z1 - 1.2);
  // shop row (far side)
  for (const [x, wall, text, sbg, sfg] of SHOPS) {
    box(g, 15.4, 13, 1.4, pbr(makePlasterPbr(wall, 700 + Math.round(x), 6, 2)), x, 6.5 + 0.35, -15.4);
    box(g, 15.4, 0.7, 2.0, mat({ color: "#5a5149", roughness: 0.8 }), x, 13.1, -14.9);                     // cornice
    box(g, 11, 6.2, 0.2, mat({ color: "#27333f", roughness: 0.15, metalness: 0.2 }), x, 3.7, -14.62);       // shop window
    box(g, 11.6, 0.5, 0.5, mat({ color: "#f4efe4", roughness: 0.6 }), x, 7.0, -14.5);                      // window top beam
    const awn = new THREE.Mesh(new THREE.BoxGeometry(12, 0.15, 3.2), mat({ color: sbg || "#cfcfcf", roughness: 0.85 }));
    awn.position.set(x, 7.6, -13.2); awn.rotation.x = 0.28; awn.castShadow = true; g.add(awn);
    for (let k = 0; k < 3; k++) box(g, 2.6, 0.9, 0.12, mat({ color: "#2a2f35", roughness: 0.7 }), x - 3.4 + k * 3.4, 10.6, -14.6);   // windows above
    if (text) {
      const s = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 2.6), mat({ map: signTex(text, sbg, sfg), roughness: 0.5 }));
      s.position.set(x, 9.1, -14.4); s.castShadow = true; g.add(s);
    }
    // front step + a plant pot or two to break the flat pavement
    box(g, 11, 0.25, 1.6, mat({ color: "#aaa395", roughness: 0.9 }), x, 0.45, -13.4);
  }
  // market umbrellas on the pavement (colour like the reference)
  const umb = ["#2f9cd8", "#e55a3c", "#f2c230", "#3aa86a", "#d8457c"];
  for (let i = 0; i < 14; i++) {
    const x = -78 + i * 11.7, c = umb[i % umb.length];
    box(g, 0.14, 4.4, 0.14, mat({ color: "#444", roughness: 0.6 }), x, 2.5, -9.2);
    const cone = new THREE.Mesh(new THREE.ConeGeometry(3.2, 1.1, 10), mat({ color: c, roughness: 0.8 })); cone.position.set(x, 5.2, -9.2); cone.castShadow = true; g.add(cone);
  }
  // street life so no shot looks empty: parked scooters, noodle-stall tables and stools, fruit crates, A-frame boards, potted plants, hanging lanterns
  const cyl = (p: THREE.Object3D, r: number, h: number, m: THREE.Material, x: number, y: number, z: number, rx = 0, rz = 0) => {
    const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 16), m); o.position.set(x, y, z); o.rotation.set(rx, 0, rz); o.castShadow = true; o.receiveShadow = true; p.add(o); return o;
  };
  const scooter = (x: number, z: number, yaw: number, col: string) => {
    const s = new THREE.Group(); s.position.set(x, 0.35, z); s.rotation.y = yaw; g.add(s);
    box(s, 3.4, 0.8, 0.9, mat({ color: col, roughness: 0.4 }), 0, 1.0, 0); box(s, 1.5, 0.35, 0.8, mat({ color: "#222", roughness: 0.7 }), -0.4, 1.55, 0);
    box(s, 0.3, 1.9, 0.3, mat({ color: "#555", metalness: 0.6, roughness: 0.4 }), 1.55, 1.2, 0).rotation.z = -0.25; box(s, 0.25, 0.25, 1.5, mat({ color: "#222" }), 1.8, 2.2, 0);
    for (const wx of [-1.4, 1.5]) cyl(s, 0.55, 0.3, mat({ color: "#1c1c1f", roughness: 0.8 }), wx, 0.2, 0, Math.PI / 2);
  };
  [[-124, "#2f9cd8"], [-98, "#e55a3c"], [-66, "#3aa86a"], [-30, "#f2c230"], [-12, "#d8457c"], [16, "#2f9cd8"], [44, "#e55a3c"], [68, "#3aa86a"]].forEach(([x, c], i) => scooter(x as number, -11.2 - (i % 2) * 1.2, 1.5708 + (i % 3 - 1) * 0.12, c as string));
  for (const x of [-100, -36, 12, 60]) {   // noodle-stall table with four stools
    box(g, 4.2, 0.25, 2.4, mat({ color: "#8a6a45", roughness: 0.7 }), x, 2.3, -10.3);
    for (const [dx, dz] of [[-1.8, -1], [1.8, -1], [-1.8, 1], [1.8, 1]]) cyl(g, 0.12, 2.1, mat({ color: "#444" }), x + dx, 1.3, -10.3 + dz);
    for (const [dx, dz] of [[-1.3, -2.3], [1.3, -2.3], [-1.3, -0.4], [1.3, -0.4]]) { cyl(g, 0.5, 0.3, mat({ color: "#d4452b", roughness: 0.6 }), x + dx, 1.5, -10.3 + dz + 1.3); cyl(g, 0.12, 1.1, mat({ color: "#444" }), x + dx, 0.9, -10.3 + dz + 1.3); }
  }
  for (const [x, c] of [[-84, "#e8742a"], [-48, "#9bd13a"], [-18, "#d8322c"], [32, "#f2c230"], [50, "#e8742a"], [82, "#9bd13a"]] as const) {   // fruit crates
    box(g, 3.2, 1.0, 1.8, mat({ color: "#a47c4a", roughness: 0.8 }), x, 0.85, -12.2);
    for (let i = 0; i < 7; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 10), mat({ color: c, roughness: 0.5 })); b.position.set(x - 1.2 + (i % 4) * 0.8, 1.55, -12.2 + (i < 4 ? -0.4 : 0.4)); b.castShadow = true; g.add(b); }
  }
  for (const x of [-116, -92, -64, -28, 0, 22, 52, 78]) {   // A-frame board and a potted plant
    box(g, 1.8, 2.6, 0.12, mat({ color: "#2c2f33", roughness: 0.6 }), x, 1.9, -10.8).rotation.x = 0.1;
    cyl(g, 0.9, 1.3, mat({ color: "#a65a3a", roughness: 0.8 }), x + 3.2, 1.0, -12.6); addCinemaTree(g, x + 3.2, -12.6, 0.28, 33 + Math.abs(x));
  }
  for (let x = -136; x < 100; x += 8) {   // hanging lanterns across the shop fronts
    const l = new THREE.Mesh(new THREE.SphereGeometry(0.55, 12, 10), new THREE.MeshStandardMaterial({ color: "#d8322c", emissive: "#d8322c", emissiveIntensity: 0.35, roughness: 0.5 })); l.position.set(x + 3, 11.8, -12.6); g.add(l);
    box(g, 0.05, 1.2, 0.05, mat({ color: "#333" }), x + 3, 12.9, -12.6);
  }
  // near side: low shop row seen over the car roofs, plus trees
  const plaster = pbr(makePlasterPbr("#e2d4b9", 955, 6, 2));
  for (const [x, w, h] of [[-90, 22, 18], [-50, 26, 22], [-8, 24, 16], [34, 28, 20], [78, 24, 18]] as const) box(g, w, h, 8, plaster, x, h / 2, 52);
  for (const x of [-96, -8, 34, 76]) addCinemaTree(g, x, ROAD_Z1 + 6.0, 1.0, 21 + Math.abs(x));
  // lamp posts and hanging wires on the far side
  for (const x of [-64, -32, 0, 32, 64]) {
    box(g, 0.35, 15, 0.35, mat({ color: "#2b2f33", roughness: 0.5, metalness: 0.5 }), x, 7.8, -9.9);
    box(g, 3.2, 0.3, 0.3, mat({ color: "#2b2f33", roughness: 0.5, metalness: 0.5 }), x + 1.5, 15, -9.9);
  }
  return [];
};
