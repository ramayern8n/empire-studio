// SET Q — teppanyaki restaurant (v2, refined): red patterned carpet, purple damask walls over raised wood wainscot with trim,
// framed prints and lit paper-screen panels, a dark ceiling with wooden beams, recessed lights and hanging lanterns,
// a long black granite table with a chrome-framed steel griddle (brushed, seasoned, with a vent), a stainless extractor
// hood with ribs, slats, light strips and a duct, place settings (plates, napkins, chopsticks, sauce dishes, glasses),
// a teapot, a soy-sauce bottle and shakers, red-cushioned chairs, and two small tables with diners far in the back.
// The table runs along x (x -10.5 to 10.5, z -4.7 to 4.7, top at y 3). Diners "sit" behind the table edge: stand them at
// z = ±5.8 with y -0.8 so the table hides their legs. The camera usually stands at x 12 to 17 looking toward -x.
// `hole`: [x, z, half] cuts a square hole in the ceiling (pair it with the ceilingBurst effect, which fills it until the break).
import * as THREE from "three";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { rng } from "../core/rng";
import { rblock } from "../avatar/detailed/shapes";

export type HibachiParams = {
  width: number; depth: number; height: number;
  wall: string; wainscot: string; ceiling: string; floor: string;
  hole: [number, number, number] | null;
  /** extractor hood over the plate; false when the ceilingBurst effect draws it */
  hood: boolean;
  /** soy bottle, shakers, teapot at the table */
  condiments: boolean;
  /** chairs: [x, z, yaw degrees] (a diner at z = ±5.8 sits on one) */
  seats: [number, number, number][];
  /** small tables with diners far in the back */
  background: boolean;
};
export const HIBACHI_DEFAULTS: HibachiParams = {
  width: 60, depth: 40, height: 14, wall: "#4b2d6b", wainscot: "#4a2a17", ceiling: "#2a2430", floor: "#3a1418", hole: null, hood: true, condiments: true, background: true,
  seats: [[-5, -7.0, 0], [6, -7.0, 0], [8.5, -7.0, 0], [-3, 7.0, 180], [-7.5, 7.0, 180], [-8, 0, 270]],
};

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const box = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};
const rbox = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, r: number, x: number, y: number, z: number) => {
  const m = new THREE.Mesh(rblock(w, h, d, r, 3), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};
/** a turned object from a profile of [radius, height] pairs */
const lathe = (parent: THREE.Object3D, mat: THREE.Material, pts: [number, number][], x: number, y: number, z: number, seg = 28) => {
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts.map(([r, h]) => new THREE.Vector2(r, h)), seg), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};

// ---- textures (all seeded: every render process draws the same picture)
const steelTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(1024, 512), r = rng(41);
  const grd = g.createLinearGradient(0, 0, 1024, 0); grd.addColorStop(0, "#9ea4ac"); grd.addColorStop(0.5, "#bcc1c8"); grd.addColorStop(1, "#9aa0a8");
  g.fillStyle = grd; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? "255,255,255" : "40,44,50"},${0.04 + r() * 0.07})`; g.lineWidth = 1; const y = r() * 512, x = r() * 1024; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 80 + r() * 300, y + (r() - 0.5) * 3); g.stroke(); }
  for (let i = 0; i < 14; i++) { const x = 120 + r() * 780, y = 60 + r() * 400, rad = 40 + r() * 90, h = g.createRadialGradient(x, y, 0, x, y, rad); h.addColorStop(0, "rgba(70,48,28,0.30)"); h.addColorStop(1, "rgba(70,48,28,0)"); g.fillStyle = h; g.fillRect(x - rad, y - rad, rad * 2, rad * 2); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,236,200,${0.1 + r() * 0.15})`; g.beginPath(); g.ellipse(r() * 1024, r() * 512, 3 + r() * 9, 2 + r() * 5, 0, 0, 7); g.fill(); }
  for (const [gx, gy, gw] of [[180, 130, 260], [520, 300, 320], [850, 150, 220], [330, 430, 240]]) { // reflected ceiling lights: soft bright streaks
    const h = g.createRadialGradient(gx, gy, 0, gx, gy, gw); h.addColorStop(0, "rgba(255,244,220,0.55)"); h.addColorStop(0.35, "rgba(255,244,220,0.16)"); h.addColorStop(1, "rgba(255,244,220,0)");
    g.save(); g.translate(gx, gy); g.scale(1, 0.22); g.translate(-gx, -gy); g.fillStyle = h; g.fillRect(gx - gw, gy - gw, gw * 2, gw * 2); g.restore();
  }
  const heat = g.createLinearGradient(0, 0, 0, 512); heat.addColorStop(0, "rgba(30,20,12,0.22)"); heat.addColorStop(0.5, "rgba(30,20,12,0)"); heat.addColorStop(1, "rgba(30,20,12,0.28)"); g.fillStyle = heat; g.fillRect(0, 0, 1024, 512);
  g.strokeStyle = "rgba(40,44,50,0.5)"; g.lineWidth = 4; g.strokeRect(6, 6, 1012, 500); // groove along the edge
  return toTexture(c);
};
const graniteTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(512), r = rng(42);
  g.fillStyle = "#14121a"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { const v = r(); g.fillStyle = v < 0.5 ? `rgba(120,110,150,${0.15 + r() * 0.3})` : `rgba(0,0,0,${0.3 + r() * 0.4})`; g.fillRect(r() * 512, r() * 512, 1 + r() * 2.5, 1 + r() * 2.5); }
  return toTexture(c, [3, 1.6]);
};
const woodTexture = (dark: string, light: string, seed: number, rep: [number, number]) => {
  const { canvas: c, ctx: g } = makeCanvas(512), r = rng(seed);
  g.fillStyle = light; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 160; i++) { g.strokeStyle = dark; g.globalAlpha = 0.07 + r() * 0.16; g.lineWidth = 1 + r() * 2.5; const x = r() * 512; g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= 512; y += 64) g.lineTo(x + (r() - 0.5) * 10, y); g.stroke(); }
  g.globalAlpha = 1; g.strokeStyle = "rgba(0,0,0,0.45)"; g.lineWidth = 3; for (let x = 0; x < 512; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  return toTexture(c, rep);
};
const carpetTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(256), r = rng(43);
  g.fillStyle = "#3a1418"; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = "rgba(210,160,70,0.5)"; g.lineWidth = 3;
  for (let i = -1; i < 3; i++) for (let j = -1; j < 3; j++) { const x = i * 128 + 64, y = j * 128 + 64; g.beginPath(); g.moveTo(x, y - 56); g.lineTo(x + 56, y); g.lineTo(x, y + 56); g.lineTo(x - 56, y); g.closePath(); g.stroke(); g.beginPath(); g.arc(x, y, 14, 0, 7); g.stroke(); }
  for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "90,40,40"},0.18)`; g.fillRect(r() * 256, r() * 256, 2, 2); }
  return toTexture(c, [18, 12]);
};
const damaskTexture = (wall: string) => {
  const { canvas: c, ctx: g } = makeCanvas(256), r = rng(44);
  g.fillStyle = wall; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "rgba(255,255,255,0.055)";
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const x = i * 128 + 64, y = j * 128 + 64; g.beginPath(); g.ellipse(x, y, 14, 34, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x, y, 34, 12, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 1400; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.07})`; g.fillRect(r() * 256, r() * 256, 3, 3); }
  return toTexture(c, [10, 3]);
};
const shojiTexture = () => {
  const { canvas: c, ctx: g } = makeCanvas(256, 512);
  g.fillStyle = "#f6e4b0"; g.fillRect(0, 0, 256, 512);
  g.strokeStyle = "#4a2c18"; g.lineWidth = 7; g.strokeRect(3, 3, 250, 506);
  for (let x = 0; x <= 256; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  for (let y = 0; y <= 512; y += 85) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  return toTexture(c);
};

export const buildHibachi = (scene: THREE.Scene, p: HibachiParams) => {
  const W = p.width, D = p.depth, H = p.height;
  const wood = std({ map: woodTexture("#1e0e06", p.wainscot, 23, [1, 1]), roughness: 0.55 }), woodDark = std({ map: woodTexture("#120804", "#33190c", 25, [1, 1]), roughness: 0.6 });
  // floor: red patterned carpet
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W * 2, D * 2), std({ map: carpetTexture(), roughness: 0.95 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  // walls: far wall at x = -W/2 (behind the diners), side walls at z = ±D/2, camera-end wall at x = +W/2
  const wallMat = std({ map: damaskTexture(p.wall), roughness: 0.85 }), shoji = std({ map: shojiTexture(), emissiveMap: shojiTexture(), emissive: new THREE.Color("#ffd890"), emissiveIntensity: 0.55, roughness: 0.9 });
  const wall = (len: number, x: number, z: number, ry: number, screens: boolean) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    const up = new THREE.Mesh(new THREE.PlaneGeometry(len, H - 3.8), wallMat); up.position.y = 3.8 + (H - 3.8) / 2; up.receiveShadow = true; g.add(up);
    const low = new THREE.Mesh(new THREE.PlaneGeometry(len, 3.8), wood); low.position.y = 1.9; low.receiveShadow = true; g.add(low);
    for (let u = -len / 2 + 1.5; u < len / 2 - 1; u += 3) box(g, woodDark, 2.5, 2.2, 0.12, u, 2.0, 0.07);    // raised wainscot panels
    box(g, woodDark, len, 0.45, 0.4, 0, 3.85, 0.15); box(g, woodDark, len, 0.6, 0.3, 0, 0.3, 0.1);     // chair rail, baseboard
    box(g, woodDark, len, 0.6, 0.5, 0, H - 0.3, 0.2); box(g, woodDark, len, 0.25, 0.35, 0, H - 0.75, 0.15); // crown moulding
    if (screens) for (let u = -len / 2 + 7; u < len / 2 - 5; u += 14) {                                  // lit paper screens
      box(g, woodDark, 6.4, 7.6, 0.3, u, 8.2, 0.12); const s = new THREE.Mesh(new THREE.PlaneGeometry(6, 7.2), shoji); s.position.set(u, 8.2, 0.3); g.add(s);
    }
    return g;
  };
  wall(D, -W / 2, 0, Math.PI / 2, false); wall(W, 0, -D / 2, 0, true); wall(W, 0, D / 2, Math.PI, true); wall(D, W / 2, 0, -Math.PI / 2, false);
  // framed prints on the far wall: gold frame, ink-wash paper, a red sun and a brush stroke
  const frame = std({ color: "#b0833a", roughness: 0.4, metalness: 0.5 }), mat = std({ color: "#1c1210", roughness: 0.7 }), paper = std({ color: "#e6dcbc", roughness: 0.9 }), red = std({ color: "#b02a22", roughness: 0.8 }), ink = std({ color: "#15130f", roughness: 0.9 });
  for (const z of [-14, -5, 5, 14]) {
    const g = new THREE.Group(); g.position.set(-W / 2 + 0.2, 8.4, z); g.rotation.y = Math.PI / 2; scene.add(g);
    box(g, frame, 4.6, 5.8, 0.3, 0, 0, 0); box(g, mat, 4.0, 5.2, 0.34, 0, 0, 0.02); box(g, paper, 3.4, 4.6, 0.36, 0, 0, 0.04);
    const sun = new THREE.Mesh(new THREE.CircleGeometry(0.75, 24), red); sun.position.set(0, 0.7, 0.24); g.add(sun);
    box(g, ink, 2.4, 0.18, 0.02, 0, -0.6, 0.23); box(g, ink, 1.5, 0.12, 0.02, 0.3, -1.0, 0.23);
  }
  // ceiling (with an optional hole), beams, recessed lights, hanging lanterns
  const ceilMat = std({ color: p.ceiling, roughness: 0.9, emissive: new THREE.Color(p.ceiling), emissiveIntensity: 0.25 });
  const ceilPiece = (x0: number, x1: number, z0: number, z1: number) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.5, z1 - z0), ceilMat); m.position.set((x0 + x1) / 2, H + 0.25, (z0 + z1) / 2); scene.add(m);
  };
  if (p.hole) {
    const [hx, hz, hh] = p.hole;
    ceilPiece(-W / 2, hx - hh, -D / 2, D / 2); ceilPiece(hx + hh, W / 2, -D / 2, D / 2);
    ceilPiece(hx - hh, hx + hh, -D / 2, hz - hh); ceilPiece(hx - hh, hx + hh, hz + hh, D / 2);
  } else ceilPiece(-W / 2, W / 2, -D / 2, D / 2);
  for (let x = -26; x <= 26; x += 13) { if (p.hole && Math.abs(x - p.hole[0]) < p.hole[2] + 1) continue; box(scene, woodDark, 1.0, 0.9, D, x, H - 0.45, 0); }
  const lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff2d0").multiplyScalar(3), fog: false }), ring = std({ color: "#d8d2c4", metalness: 0.5, roughness: 0.3 });
  for (let x = -24; x <= 24; x += 8) for (let z = -16; z <= 16; z += 8) {
    if (p.hole && Math.abs(x - p.hole[0]) < p.hole[2] + 1 && Math.abs(z - p.hole[1]) < p.hole[2] + 1) continue;
    const m = new THREE.Mesh(new THREE.CircleGeometry(0.45, 16), lamp); m.rotation.x = Math.PI / 2; m.position.set(x, H - 0.02, z); scene.add(m);
    const rg = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.09, 8, 20), ring); rg.rotation.x = Math.PI / 2; rg.position.set(x, H - 0.05, z); scene.add(rg);
  }
  const lant = std({ color: "#e43a2a", emissive: new THREE.Color("#e8452a"), emissiveIntensity: 0.9, roughness: 0.6 }), cord = std({ color: "#111111" });
  for (const [x, z] of [[-14, -12], [-14, 12], [-4, -15], [-4, 15], [10, -14], [10, 14]] as const) {
    const L = new THREE.Mesh(new THREE.SphereGeometry(1.1, 18, 12), lant); L.scale.y = 1.25; L.position.set(x, H - 3.6, z); scene.add(L);
    for (const ry of [-0.55, 0, 0.55]) { const rib = new THREE.Mesh(new THREE.TorusGeometry(1.1 * Math.sqrt(1 - ry * ry * 0.65), 0.03, 6, 24), cord); rib.rotation.x = Math.PI / 2; rib.position.set(x, H - 3.6 + ry * 1.4, z); scene.add(rib); }
    for (const dy of [-0.9, 0.9]) { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.22, 14), cord); cap.position.set(x, H - 3.6 + dy * 1.1, z); scene.add(cap); }
    const wire = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 5), cord); wire.position.set(x, H - 1.9, z); scene.add(wire);
  }
  // the table: wooden body, granite top with a chrome edge, brushed steel griddle in a chrome frame with a vent
  const granite = std({ map: graniteTexture(), roughness: 0.22, metalness: 0.15 }), chrome = std({ color: "#d4d8de", roughness: 0.18, metalness: 0.85 });
  const steelMat = std({ map: steelTexture(), roughness: 0.42, metalness: 0.35 });
  const t = new THREE.Group(); scene.add(t);
  rbox(t, granite, 21.4, 0.55, 9.8, 0.14, 0, 2.72, 0);
  box(t, chrome, 21.6, 0.1, 10.0, 0, 2.5, 0); box(t, wood, 20.4, 2.4, 8.8, 0, 1.2, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(t, woodDark, 0.8, 2.4, 0.8, sx * 9.8, 1.2, sz * 4.2);
  rbox(t, chrome, 15.4, 0.2, 6.6, 0.07, 0, 3.02, 0);
  const plate = new THREE.Mesh(new THREE.BoxGeometry(14.8, 0.2, 6.0), steelMat); plate.position.set(0, 3.1, 0); plate.receiveShadow = true; t.add(plate);
  const vent = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.08, 30), std({ color: "#20242a", roughness: 0.5, metalness: 0.6 })); vent.position.set(-2.8, 3.22, -1.4); t.add(vent);
  for (let i = -3; i <= 3; i++) box(t, chrome, 0.07, 0.04, 1.6, -2.8 + i * 0.22, 3.27, -1.4);
  // place settings along both long edges
  const china = std({ color: "#f2ead6", roughness: 0.25 }), blue = std({ color: "#2a4f8a", roughness: 0.3 }), napkin = std({ color: "#c63a3a", roughness: 0.9 }), chop = std({ color: "#1b1410", roughness: 0.5 }), sauce = std({ color: "#2a1208", roughness: 0.2 });
  const glassM = std({ color: "#cfe4ee", roughness: 0.08, transparent: true, opacity: 0.42 }), drink = std({ color: "#b0561c", roughness: 0.2 });
  const sc = (pts: [number, number][], k: number): [number, number][] => pts.map(([r, h]) => [r * k, h * k]);   // tableware is scaled down: a dinner plate is about 0.8 stud across
  const plateProfile = sc([[0, 0], [0.8, 0], [1.1, 0.06], [1.35, 0.2], [1.3, 0.2], [1.05, 0.1], [0, 0.1]], 0.62);
  for (const sz of [-1, 1]) for (let x = -8; x <= 8; x += 4) {
    const z0 = sz * 3.65;
    lathe(t, china, plateProfile, x, 3.1, z0); lathe(t, blue, sc([[1.0, 0.115], [1.2, 0.17], [1.22, 0.175], [1.02, 0.12]], 0.62), x, 3.1, z0, 28);
    rbox(t, napkin, 0.6, 0.1, 0.8, 0.04, x - 1.4, 3.14, z0 + sz * 0.1);
    for (const dz of [0, 0.22]) box(t, chop, 1.3, 0.05, 0.05, x + 0.2, 3.18, z0 + sz * (1.15 + dz));
    lathe(t, china, sc([[0, 0], [0.42, 0], [0.45, 0.2], [0.4, 0.2], [0, 0.12]], 0.7), x + 1.2, 3.1, z0 + sz * 0.5, 16); lathe(t, sauce, sc([[0, 0.12], [0.38, 0.14]], 0.7), x + 1.2, 3.1, z0 + sz * 0.5, 16);
    lathe(t, glassM, sc([[0, 0], [0.3, 0], [0.42, 0.9], [0.4, 0.9], [0.28, 0.05]], 0.6), x - 0.9, 3.1, z0 - sz * 0.9, 16); lathe(t, drink, sc([[0, 0.05], [0.37, 0.05], [0.4, 0.55], [0, 0.55]], 0.6), x - 0.9, 3.1, z0 - sz * 0.9, 16);
  }
  if (p.condiments) {
    const glass = std({ color: "#1a0d0a", roughness: 0.1, metalness: 0.25 }), redM = std({ color: "#d11f2a", roughness: 0.35 }), label = std({ color: "#e8dfc6", roughness: 0.8 });
    const sb = new THREE.Group(); sb.position.set(9.5, 3.1, 0.9); sb.scale.setScalar(0.55); t.add(sb);   // soy-sauce bottle: about 2 studs tall
    lathe(sb, glass, [[0, 0], [0.7, 0], [0.78, 0.2], [0.78, 1.7], [0.64, 2.1], [0.26, 2.7], [0.24, 3.1], [0, 3.1]], 0, 0, 0);
    lathe(sb, redM, [[0.3, 3.0], [0.36, 3.1], [0.36, 3.55], [0.26, 3.7], [0, 3.7]], 0, 0, 0, 16);
    const lb = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.8, 24, 1, true, -0.9, 1.8), label); lb.position.set(0, 1.0, 0); sb.add(lb);
    for (const [x, z, c] of [[-8.6, -2.6, "#e8e8ea"], [-8.0, -2.2, "#d6d6d8"]] as const) {
      lathe(t, std({ color: c, roughness: 0.15, transparent: true, opacity: 0.8 }), [[0, 0], [0.4, 0], [0.42, 0.9], [0.36, 1.0], [0, 1.0]], x, 3.1, z, 14);
      lathe(t, std({ color: "#b8bcc2", metalness: 0.7, roughness: 0.25 }), [[0.0, 1.0], [0.42, 1.0], [0.42, 1.22], [0, 1.22]], x, 3.1, z, 14);
    }
    const pot = std({ color: "#3a4a38", roughness: 0.3 });   // teapot and cups
    lathe(t, pot, [[0, 0], [0.9, 0], [1.1, 0.7], [0.9, 1.4], [0.45, 1.5], [0.35, 1.7], [0, 1.7]], -9.0, 3.1, 3.6, 20);
    const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.17, 0.9, 8), pot); sp.position.set(-8.1, 4.0, 3.6); sp.rotation.z = -0.8; t.add(sp);
    for (const dz of [-1.7, 1.7]) lathe(t, china, [[0, 0], [0.3, 0], [0.45, 0.5], [0, 0.5]], -9.0, 3.1, 3.6 + dz * 0.0 + (dz < 0 ? -1.6 : 1.5), 14);
  }
  // extractor hood above the plate: ribbed stainless with slats, light strips and a duct to the ceiling
  const hoodGroup = new THREE.Group(); hoodGroup.position.set(3.6, H - 3, 1.8); const stainless = std({ map: steelTexture(), roughness: 0.3, metalness: 0.55 });
  if (p.hood) {
    scene.add(hoodGroup);
    box(hoodGroup, stainless, 8.5, 2.4, 6.5, 0, 0.1, 0);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(hoodGroup, stainless, 0.3, 0.3, 6.7, sx * 4.1, -1.15, 0), box(hoodGroup, stainless, 8.7, 0.3, 0.3, 0, -1.15, sz * 3.2);
    for (let i = -3; i <= 3; i++) box(hoodGroup, chrome, 0.12, 0.05, 5.8, i * 1.05, -1.22, 0);          // slats on the underside
    box(hoodGroup, std({ color: "#fff0c8", emissive: new THREE.Color("#ffe6a0"), emissiveIntensity: 1.6 }), 6.5, 0.06, 0.3, 0, -1.24, -2.4);
    box(hoodGroup, chrome, 8.7, 0.18, 6.7, 0, 1.3, 0); box(hoodGroup, chrome, 8.7, 0.12, 0.12, 0, 0.1, 3.3);   // top and front edge trim
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 6.2, 8), chrome); pipe.rotation.z = Math.PI / 2; pipe.position.set(0, -0.6, 3.45); hoodGroup.add(pipe);   // fire-suppression pipe
    for (let i = -3; i <= 3; i += 2) { const nz = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 0.4, 8), chrome); nz.position.set(i * 1.0, -0.95, 3.45); hoodGroup.add(nz); }
    const duct = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 3.2, 20), stainless); duct.position.set(0, 2.9, 0); hoodGroup.add(duct);
  }
  // chairs: dark wood frame, tufted red cushion and a curved back, armrests, tapered legs with brass feet
  const cushion = std({ color: "#8a1e24", roughness: 0.8 }), brass = std({ color: "#c8a050", metalness: 0.7, roughness: 0.3 });
  const chair = (parent: THREE.Object3D, x: number, z: number, yaw: number) => {
    const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = THREE.MathUtils.degToRad(yaw); parent.add(c);
    rbox(c, woodDark, 2.8, 0.35, 2.8, 0.12, 0, 1.25, 0); rbox(c, cushion, 2.5, 0.45, 2.5, 0.2, 0, 1.6, 0);
    for (let i = -1; i <= 1; i += 2) for (let j = -1; j <= 1; j += 2) { const st = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), brass); st.position.set(i * 0.7, 1.86, j * 0.7); c.add(st); }
    const back = new THREE.Group(); back.position.set(0, 0, -1.3); back.rotation.x = -0.12; c.add(back);
    for (const sx of [-1.2, 1.2]) box(back, woodDark, 0.28, 3.4, 0.3, sx, 2.9, 0);
    rbox(back, woodDark, 2.9, 0.34, 0.42, 0.12, 0, 4.55, 0); rbox(back, cushion, 2.1, 1.8, 0.3, 0.14, 0, 3.0, 0.05);
    for (const sx of [-1.45, 1.45]) { rbox(c, woodDark, 0.32, 0.24, 2.3, 0.08, sx, 2.75, -0.2); box(c, woodDark, 0.2, 1.2, 0.2, sx, 2.15, 0.85); }
    for (const [lx, lz] of [[-1.15, -1.15], [1.15, -1.15], [-1.15, 1.15], [1.15, 1.15]]) {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.1, 1.1, 10), woodDark); leg.position.set(lx, 0.65, lz); leg.castShadow = true; c.add(leg);
      const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.1, 10), brass); foot.position.set(lx, 0.07, lz); c.add(foot);
    }
  };
  for (const [x, z, yaw] of p.seats) chair(scene, x, z, yaw);
  // two small tables and a third with diners far in the back: rounded block figures with arms, hair, faces and cups
  if (p.background) {
    const tableTop = std({ color: "#241a16", roughness: 0.4 }), eyeM = std({ color: "#101010", roughness: 0.3 });
    const cols = ["#5a6a8a", "#8a5a5a", "#5a8a6a", "#8a7a5a", "#6a5a8a", "#7a7a7a"], skin = ["#e8b890", "#c88c60", "#f0cfa8", "#a8704a"], hairC = ["#1a1410", "#4a3020", "#2a2a2a", "#6a4a2a", "#a8a39a"];
    let k = 0;
    for (const [tx, tz] of [[-21, -9.5], [-22, 10.5], [-14, 17]] as const) {
      const g = new THREE.Group(); g.position.set(tx, 0, tz); scene.add(g);
      lathe(g, tableTop, [[0, 2.9], [3.0, 2.9], [3.0, 3.1], [0, 3.1]], 0, 0, 0, 24); box(g, tableTop, 0.5, 2.9, 0.5, 0, 1.45, 0);
      lathe(g, china, sc([[0, 0], [0.8, 0], [1.1, 0.06], [1.35, 0.2], [0, 0.1]], 0.7), 0, 3.1, 0, 18);
      const glow = new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffb860").multiplyScalar(2.5) })); glow.position.set(0, 3.5, 0); g.add(glow);  // a candle
      for (let i = 0; i < 4; i++) {
        const a = i * Math.PI / 2 + 0.4 * k, px = Math.cos(a) * 4.3, pz = Math.sin(a) * 4.3, fig = new THREE.Group(); fig.position.set(px, 0, pz); fig.rotation.y = -a + Math.PI / 2; g.add(fig);   // local -z faces the table
        chair(fig, 0, 0.5, 0);
        rbox(fig, std({ color: cols[(k + i) % cols.length], roughness: 0.9 }), 1.8, 2.0, 1.0, 0.3, 0, 2.9, 0.0);
        for (const sx of [-1.15, 1.15]) { const arm = rbox(fig, std({ color: cols[(k + i) % cols.length], roughness: 0.9 }), 0.5, 1.5, 0.5, 0.2, sx, 2.9, -0.45); arm.rotation.x = -0.9; }
        const sk = std({ color: skin[(k + i) % skin.length], roughness: 0.8 });
        rbox(fig, sk, 1.25, 1.25, 1.25, 0.4, 0, 4.5, 0);
        rbox(fig, std({ color: hairC[(k * 3 + i) % hairC.length], roughness: 0.9 }), 1.35, 0.6, 1.35, 0.25, 0, 5.0, 0.05);
        if ((k + i) % 3 === 0) rbox(fig, std({ color: hairC[(k * 3 + i) % hairC.length], roughness: 0.9 }), 1.35, 1.1, 0.4, 0.15, 0, 4.4, 0.62);   // long hair behind
        for (const sx of [-0.28, 0.28]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), eyeM); e.position.set(sx, 4.55, -0.63); fig.add(e); }
        lathe(g, glassM, sc([[0, 0], [0.3, 0], [0.42, 0.9], [0.4, 0.9]], 0.6), Math.cos(a) * 2.4, 3.1, Math.sin(a) * 2.4, 10);
      }
      k++;
    }
  }
  // food and tools on the griddle (left part, away from the chef's fire): rice, shrimp, vegetables, steak, an egg, spatula, tongs, oil bottle
  {
    const r2 = rng(51), rice = std({ color: "#f4f0e6", roughness: 0.9 }), shr = std({ color: "#e8743a", roughness: 0.6 }), zuc = std({ color: "#7aa84a", roughness: 0.7 }), ons = std({ color: "#e8dcb8", roughness: 0.7 }),
      mush = std({ color: "#8a6a48", roughness: 0.8 }), meat = std({ color: "#7a3a20", roughness: 0.7 }), yolk = std({ color: "#f2b01e", roughness: 0.4 }), white = std({ color: "#f8f6f0", roughness: 0.5 }), oil = std({ color: "#e6c44a", roughness: 0.3, transparent: true, opacity: 0.85 });
    const y0 = 3.2, place = (n: number, f: (x: number, z: number, i: number) => void) => { for (let i = 0; i < n; i++) f(-6.4 + r2() * 5.6, -1.9 + r2() * 3.4, i); };
    for (const [rx, rz] of [[-5.2, 0.6], [-3.6, -0.9]]) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.55, 14, 10), rice); m.scale.y = 0.62; m.position.set(rx, y0 + 0.1, rz); m.castShadow = true; t.add(m); }
    place(5, (x, z, i) => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.26, 0.1, 6, 12, 4.4), shr); m.position.set(x, y0 + 0.12, z); m.rotation.set(Math.PI / 2, 0, r2() * 6.28); m.castShadow = true; t.add(m); void i; });
    place(7, (x, z) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.08, 12), zuc); m.position.set(x, y0 + 0.04, z); m.rotation.set((r2() - 0.5) * 0.25, 0, (r2() - 0.5) * 0.25); t.add(m); });
    place(5, (x, z) => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.05, 6, 14), ons); m.position.set(x, y0 + 0.05, z); m.rotation.x = Math.PI / 2; t.add(m); });
    place(3, (x, z) => { lathe(t, mush, [[0, 0.28], [0.22, 0.2], [0.34, 0.08], [0.3, 0], [0.1, 0.03], [0.1, -0.05]], x, y0 + 0.1, z, 10); });
    place(6, (x, z) => { const m = rbox(t, meat, 0.42, 0.34, 0.42, 0.08, x, y0 + 0.17, z); m.rotation.y = r2() * 3; });
    lathe(t, white, [[0, 0.03], [0.5, 0.03], [0.55, 0.01], [0, 0]], -1.6, y0, 1.5, 14); const yk = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), yolk); yk.scale.y = 0.6; yk.position.set(-1.6, y0 + 0.1, 1.5); t.add(yk);
    const sp = new THREE.Group(); sp.position.set(-0.4, y0 + 0.07, 2.3); sp.rotation.y = 0.5; t.add(sp);   // spatula
    box(sp, steelMat, 0.9, 0.04, 0.7, 0, 0, 0); box(sp, chop, 1.3, 0.1, 0.12, 1.1, 0.02, 0);
    const tg = new THREE.Group(); tg.position.set(-2.4, y0 + 0.06, 2.4); tg.rotation.y = -0.3; t.add(tg);   // tongs
    for (const dz of [-0.07, 0.07]) box(tg, chrome, 1.6, 0.05, 0.06, 0, 0, dz);
    lathe(t, oil, [[0, 0], [0.28, 0], [0.3, 0.7], [0.14, 0.95], [0.1, 1.1], [0, 1.1]], -6.4, y0, 2.4, 12);   // oil bottle
  }
  // wall sconces on the side walls and bonsai by the far wall
  const bulb = std({ color: "#ffe2a8", emissive: new THREE.Color("#ffc060"), emissiveIntensity: 1.4, roughness: 0.4 });
  for (const sz of [-1, 1]) for (let x = -23; x <= 25; x += 14) {
    box(scene, woodDark, 0.5, 1.6, 0.3, x, 7.0, sz * (D / 2 - 0.3)); lathe(scene, bulb, [[0, 0], [0.4, 0], [0.55, 0.7], [0.4, 1.3], [0, 1.3]], x, 6.4, sz * (D / 2 - 0.9), 14);
  }
  for (const z of [-8, 9]) {
    const pot = std({ color: "#2a4a6a", roughness: 0.3 }), trunk = std({ color: "#4a3022", roughness: 0.9 }), leaf = std({ color: "#3a7a38", roughness: 0.8 });
    lathe(scene, pot, [[0, 0], [0.9, 0], [1.2, 0.2], [1.3, 1.1], [1.15, 1.1], [0, 0.9]], -W / 2 + 2.2, 0.0, z, 14); box(scene, woodDark, 2.4, 2.6, 2.4, -W / 2 + 2.2, 1.3, z).position.y = 1.3;
    const tk = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.24, 2.2, 8), trunk); tk.position.set(-W / 2 + 2.2, 3.8, z); tk.rotation.z = 0.15; scene.add(tk);
    for (const [dx, dy, dz, rr] of [[0, 5.2, 0, 0.9], [0.8, 4.7, 0.3, 0.7], [-0.7, 4.8, -0.3, 0.75], [0.2, 4.4, -0.8, 0.6]]) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(rr, 1), leaf); f.position.set(-W / 2 + 2.2 + dx, dy, z + dz); f.castShadow = true; scene.add(f); }
  }
  // soft warm light above the table (no shadow): the room's own light, so plates and glasses pick up highlights
  const warm = new THREE.PointLight("#ffd8a0", 14, 46, 2); warm.position.set(0, H - 3.5, 0); scene.add(warm);
  void std; // (helpers kept for set authors)
};
