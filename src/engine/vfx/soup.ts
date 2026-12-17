// Effects of "grandma soup": Nana's soup cart (it can be kicked over), the soup pot and bowl (the soup turns red when
// it is cooked angry), the recipe card with its two sides and the rocks Nana keeps in her pockets. All stateless.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from ".";

type P = Record<string, any>;
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (t: number) => { const x = clamp01(t); return x * x * (3 - 2 * x); };
const V = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]);
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, glow = 0.08, roughness = 0.65, metalness = 0) => std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const put = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; p.add(o); return o;
};
const box = (p: THREE.Object3D, m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.08) => put(p, new RoundedBoxGeometry(w, h, d, 2, Math.min(r, Math.min(w, h, d) / 2.05)), m, x, y, z);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 28, open = false) => put(p, new THREE.CylinderGeometry(r0, r1, h, seg, 1, open), m, x, y, z);

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
/** centred lines of text, each shrunk to fit the width */
const words = (g: CanvasRenderingContext2D, lines: [string, number, string][], W: number, H: number) => {
  g.textAlign = "center"; g.textBaseline = "middle";
  let y = H / 2 - lines.reduce((n, l) => n + l[1] * 1.18, 0) / 2;
  for (const [text, size, color] of lines) {
    let px = size; g.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
    while (g.measureText(text).width > W * 0.88 && px > 10) g.font = `900 ${(px -= 3)}px "Arial Black", Arial, sans-serif`;
    g.fillStyle = color; g.fillText(text, W / 2, y + size * 0.59); y += size * 1.18;
  }
};
const hands = (g: THREE.Object3D) => g.userData.hands as THREE.Vector3[] | undefined;
const between = (hs: THREE.Vector3[]) => hs.reduce((a, h) => a.add(h), new THREE.Vector3()).divideScalar(hs.length);
const shown = (f: number, p: P) => f >= (p.at ?? 0) && (p.hideAt === undefined || f < p.hideAt);

/** golden soup cooked happy, red and boiling when cooked angry: the surface, its bubbles, the pieces and the steam */
const soup = (parent: THREE.Object3D, radius: number, y: number, seed: number) => {
  const r = rng(seed), g = new THREE.Group(); g.position.y = y; parent.add(g);
  const liquid = flat("#f0a42a", 0.28, 0.25);
  put(g, new THREE.CylinderGeometry(radius, radius, 0.06, 36), liquid).castShadow = false;
  const bits = Array.from({ length: 14 }, (_, i) => {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * radius * 0.82;
    const geo = i % 3 === 0 ? new THREE.CylinderGeometry(radius * 0.11, radius * 0.11, 0.07, 12) : new RoundedBoxGeometry(radius * 0.15, 0.08, radius * 0.11, 2, 0.02);
    const m = put(g, geo, flat(["#ff7a2a", "#5cbf48", "#fff0c0"][i % 3], 0.18, 0.5), Math.cos(a) * d, 0.045, Math.sin(a) * d);
    m.rotation.y = r() * 3; return { m, ph: r() * 6 };
  });
  const bubbleMat = std({ color: "#ffd070", roughness: 0.15, emissive: "#c86a10", emissiveIntensity: 0.35, transparent: true, opacity: 0.85 });
  const bubbles = Array.from({ length: 16 }, () => ({ m: put(g, new THREE.SphereGeometry(1, 10, 8), bubbleMat), a: r() * Math.PI * 2, d: Math.sqrt(r()) * radius * 0.85, ph: r(), s: 0.05 + r() * 0.08 }));
  const tex = softDiscTexture(128, 0.02);
  const steam = Array.from({ length: 12 }, (_, i) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: "#fff6e8", transparent: true, depthWrite: false, fog: false }));
    g.add(s); return { s, ph: i / 12, x: (r() - 0.5) * radius, z: (r() - 0.5) * radius };
  });
  const gold = new THREE.Color("#f0a42a"), red = new THREE.Color("#d5231a"), hot = new THREE.Color("#ff5a40"), pale = new THREE.Color("#fff6e8");
  return (f: number, anger: number, amount = 1) => {
    liquid.color.copy(gold).lerp(red, anger); liquid.emissive.copy(liquid.color);
    bubbleMat.color.copy(new THREE.Color("#ffd070")).lerp(hot, anger); bubbleMat.emissive.copy(liquid.color);
    bits.forEach((b) => { b.m.position.y = 0.045 + Math.sin(f * (0.08 + anger * 0.3) + b.ph) * (0.015 + anger * 0.05); });
    for (const b of bubbles) {
      const t = (f * (0.018 + anger * 0.04) + b.ph) % 1, size = b.s * (1 + anger * 1.4) * Math.sin(t * Math.PI);
      b.m.visible = b.ph < 0.35 + anger * 0.65;
      b.m.position.set(Math.cos(b.a) * b.d, 0.03 + t * 0.12 * (1 + anger), Math.sin(b.a) * b.d); b.m.scale.setScalar(Math.max(0.001, size));
    }
    for (const s of steam) {
      const t = (f * (0.008 + anger * 0.012) + s.ph) % 1;
      s.s.position.set(s.x + Math.sin(t * 5 + s.ph * 9) * 0.16, 0.2 + t * 2.4, s.z);
      s.s.scale.setScalar(radius * (0.7 + t * 1.6));
      s.s.material.color.copy(pale).lerp(hot, anger * 0.7);
      s.s.material.opacity = 0.34 * Math.sin(t * Math.PI) * amount * (1 - anger * 0.35);
    }
  };
};

/** a metal pot (an open cylinder with a rim, two handles and soup inside); returns the soup updater */
const potBody = (parent: THREE.Object3D, radius: number, h: number, seed: number) => {
  const steel = std({ color: "#c9ced8", roughness: 0.28, metalness: 0.75, emissive: "#20242c", side: THREE.DoubleSide });
  cyl(parent, steel, radius, radius * 0.92, h, 0, h / 2, 0, 40, true);
  put(parent, new THREE.CircleGeometry(radius * 0.92, 40), steel, 0, 0.02, 0).rotation.x = -Math.PI / 2;
  for (const y of [h, h * 0.16]) put(parent, new THREE.TorusGeometry(y === h ? radius : radius * 0.935, 0.055, 10, 48), steel, 0, y, 0).rotation.x = Math.PI / 2;
  for (const s of [-1, 1]) put(parent, new THREE.TorusGeometry(radius * 0.24, 0.07, 10, 24, Math.PI), flat("#2a2c34", 0.05, 0.5), s * radius, h * 0.72, 0).rotation.set(Math.PI / 2, 0, -s * Math.PI / 2);
  return soup(parent, radius * 0.95, h * 0.86, seed);
};

const bowlBody = (parent: THREE.Object3D, seed: number) => {
  const clay = std({ color: "#f4ede0", roughness: 0.4, side: THREE.DoubleSide, emissive: "#2a2418" });
  cyl(parent, clay, 0.52, 0.28, 0.4, 0, 0, 0, 32, true);
  put(parent, new THREE.CircleGeometry(0.28, 32), clay, 0, -0.2, 0).rotation.x = -Math.PI / 2;
  put(parent, new THREE.TorusGeometry(0.52, 0.04, 8, 40), flat("#2a5ab0", 0.1, 0.4), 0, 0.2, 0).rotation.x = Math.PI / 2;
  cyl(parent, flat("#2a5ab0", 0.1, 0.4), 0.415, 0.4, 0.09, 0, 0, 0, 32, true);
  return soup(parent, 0.48, 0.14, seed);
};

/** the soup pot, standing at `pos` or carried in the hands (handOf). `angryAt`: the soup turns red from that frame */
export const buildSoupPot = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), pot = new THREE.Group(); g.add(pot);
  const radius = p.radius ?? 0.95, h = p.height ?? 1.25, update = potBody(pot, radius, h, seed);
  const ladle = new THREE.Group(); pot.add(ladle);
  const wood = flat("#b97a42", 0.08, 0.6);
  cyl(ladle, wood, 0.075, 0.075, 1.4, 0, h + 0.25, 0, 12);
  put(ladle, new THREE.SphereGeometry(0.2, 14, 10), wood, 0, h - 0.45, 0);
  return { object: g, update: (f) => {
    pot.visible = shown(f, p); if (!pot.visible) return;
    const anger = p.angryAt === undefined ? (p.anger ?? 0) : smooth((f - p.angryAt) / (p.angryDur ?? 24));
    const hs = hands(g);
    if (hs?.length) { pot.position.copy(between(hs)); pot.position.y -= h * 0.55; pot.position.add(V(p.offset ?? [0, 0, 0.7])); }
    else pot.position.copy(V(p.pos ?? [0, 0, 0]));
    const drink = p.drinkAt === undefined ? 0 : smooth((f - p.drinkAt) / 12);
    pot.rotation.set(-drink * 1.15, p.rotY ?? 0, 0); // tipped towards the drinker (who faces the camera)
    pot.position.y += drink * 0.9; pot.position.z -= drink * 0.35;
    ladle.visible = p.stirAt !== undefined && f >= p.stirAt && drink === 0;
    if (ladle.visible) {
      const a = (f - p.stirAt) * (0.16 + anger * 0.3), d = radius * 0.5;
      ladle.position.set(Math.cos(a) * d, 0, Math.sin(a) * d); ladle.rotation.set(Math.sin(a) * 0.22, 0, -Math.cos(a) * 0.22);
    }
    update(f, anger, hs?.length ? 0.1 : 1); // held close to a face: less steam
  } };
};

/** a bowl of soup in the hands (handOf) or resting at `pos` */
export const buildSoupBowl = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), bowl = new THREE.Group(); g.add(bowl);
  const update = bowlBody(bowl, seed);
  cyl(bowl, flat("#d8d0c0", 0.05), 0.05, 0.05, 0.9, 0.3, 0.3, 0, 8).rotation.z = -0.7; // the spoon
  return { object: g, update: (f) => {
    bowl.visible = shown(f, p); if (!bowl.visible) return;
    const hs = hands(g);
    if (hs?.length) { bowl.position.copy(between(hs)); bowl.position.add(V(p.offset ?? [0, 0.05, 0.4])); }
    else bowl.position.copy(V(p.pos ?? [0, 2.7, 0]));
    bowl.scale.setScalar(p.scale ?? 1);
    update(f, p.anger ?? 0, hs?.length ? 0.15 : 0.8); // held close to a face: less steam
  } };
};

/** Nana's cart: a wooden counter on two wheels, a striped awning, the sign, the pot, stacked bowls. `tipAt`: a kick
 *  knocks it over (towards -x) and the soup spills; before that it stands */
export const buildSoupCart = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), root = new THREE.Group(), cart = new THREE.Group(); g.add(root); root.add(cart);
  const r = rng(seed), wood = flat("#c8874a"), dark = flat("#8a5530"), red = flat("#d8362e", 0.12, 0.7), cream = flat("#fff2d8", 0.12, 0.7), iron = flat("#3a3d46", 0.05, 0.4, 0.6);
  const PIVOT = -2.3; cart.position.x = -PIVOT; root.position.x = PIVOT; // it falls over its left edge
  box(cart, wood, 4.6, 1.5, 2.2, 0, 1.75, 0);
  for (let i = 0; i < 9; i++) box(cart, i % 2 ? wood : dark, 0.46, 1.38, 0.06, -2.06 + i * 0.515, 1.75, 1.12, 0.02);
  box(cart, dark, 5.0, 0.2, 2.6, 0, 2.6, 0);
  for (const x of [-1.75, 1.75]) {
    const wheel = new THREE.Group(); wheel.position.set(x, 0.82, 1.28); cart.add(wheel);
    put(wheel, new THREE.TorusGeometry(0.72, 0.13, 10, 40), iron);
    put(wheel, new THREE.CylinderGeometry(0.17, 0.17, 0.22, 16), flat("#ffd23c", 0.2, 0.4, 0.5)).rotation.x = Math.PI / 2;
    for (let i = 0; i < 8; i++) box(wheel, dark, 0.09, 1.3, 0.07, 0, 0, 0, 0.02).rotation.z = (i * Math.PI) / 8;
  }
  const roof = new THREE.Group(); g.add(roof); // posts and awning: they come off when the cart is kicked over
  for (const x of [-2.35, 2.35]) cyl(roof, dark, 0.09, 0.09, 4.4, x, 4.8, -0.95, 10);
  for (let i = 0; i < 10; i++) { // the awning: striped slats and a scalloped edge
    const m = i % 2 ? cream : red, x = -2.34 + i * 0.52;
    box(roof, m, 0.52, 0.14, 2.3, x, 7.05, -0.35, 0.04).rotation.x = 0.16;
    put(roof, new THREE.CylinderGeometry(0.26, 0.26, 0.1, 20, 1, false, -Math.PI / 2, Math.PI), m, x, 6.86, 0.8).rotation.x = Math.PI / 2;
  }
  const signTex = canvasTex(768, 224, (c) => {
    c.fillStyle = "#fff2d8"; c.fillRect(0, 0, 768, 224); c.strokeStyle = "#d8362e"; c.lineWidth = 18; c.strokeRect(12, 12, 744, 200);
    words(c, [[p.sign ?? "NANA'S SOUP", 104, "#a5231e"], [p.price ?? "made with love  $1", 46, "#2a5a3a"]], 768, 224);
  });
  put(cart, new THREE.PlaneGeometry(3.5, 1.02), std({ map: signTex, roughness: 0.7, emissive: "#ffffff", emissiveMap: signTex, emissiveIntensity: 0.22 }), 0, 1.82, 1.17);
  const pot = new THREE.Group(); pot.position.set(-0.85, 2.7, 0.1); cart.add(pot);
  const update = potBody(pot, 0.82, 0.95, seed + 3);
  const stack = new THREE.Group(); stack.position.set(1.45, 2.7, 0.4); cart.add(stack);
  for (let i = 0; i < 4; i++) { const b = cyl(stack, flat("#f4ede0", 0.1, 0.4), 0.42, 0.24, 0.18, 0, 0.1 + i * 0.15, 0, 24); b.rotation.y = i; put(stack, new THREE.TorusGeometry(0.42, 0.028, 6, 32), flat("#2a5ab0", 0.1, 0.4), 0, 0.19 + i * 0.15, 0).rotation.x = Math.PI / 2; }
  // the spill: a puddle that spreads and drops thrown out of the pot
  const soupMat = std({ color: "#e8952a", roughness: 0.12, emissive: "#8a4a08", emissiveIntensity: 0.5 });
  const puddle = new THREE.Group(); g.add(puddle);
  for (let i = 0; i < 9; i++) { const c = put(puddle, new THREE.CylinderGeometry(1, 1, 0.04, 24), soupMat, -3.6 - r() * 2.6, 0.03 + i * 0.001, 0.2 + (r() - 0.5) * 2.4); c.userData.s = 0.5 + r() * 0.9; c.castShadow = false; }
  const drops = Array.from({ length: 70 }, (_, i) => ({ m: put(g, i % 6 === 0 ? new RoundedBoxGeometry(0.26, 0.18, 0.2, 2, 0.04) : new THREE.SphereGeometry(0.1 + r() * 0.12, 8, 6), i % 6 === 0 ? flat(i % 12 === 0 ? "#ff7a2a" : "#5cbf48") : soupMat), vx: -(0.08 + r() * 0.3), vy: 0.12 + r() * 0.42, vz: (r() - 0.35) * 0.18, t0: r() * 5 }));
  return { object: g, update: (f) => {
    const a = V(p.pos ?? [0, 0, 0]); g.position.copy(a); g.rotation.y = THREE.MathUtils.degToRad(p.rotY ?? 0); g.scale.setScalar(p.scale ?? 1);
    const t = p.tipAt === undefined ? -1 : f - p.tipAt;
    const fall = t < 0 ? 0 : Math.min(1, (t / 11) * (t / 11));
    const bounce = t > 11 ? Math.abs(Math.sin((t - 11) * 0.55)) * Math.exp(-(t - 11) / 6) * 0.12 : 0;
    root.rotation.z = fall * 1.45 - bounce; root.position.y = fall * 0.15;
    const drop = t < 3 ? 0 : Math.min(1, Math.pow((t - 3) / 13, 2)); // the roof falls behind and to the left
    roof.position.set(-3.4 * drop, -6.55 * drop, -1.2 * drop); roof.rotation.z = 0.2 * drop;
    update(f, 0, t < 6 ? 1 : 0);
    pot.visible = t < 7;
    stack.visible = t < 5;
    puddle.visible = t >= 7;
    puddle.children.forEach((c) => { const k = c.userData.s * smooth((t - 7) / 26); c.scale.set(Math.max(0.01, k), 1, Math.max(0.01, k * 0.8)); });
    for (const d of drops) {
      const u = t - 4 - d.t0; d.m.visible = u >= 0; if (u < 0) continue;
      const land = (d.vy + Math.sqrt(d.vy * d.vy + 4 * 0.022 * 3.4)) / (2 * 0.022), k = Math.min(u, land);
      d.m.position.set(-2.4 + d.vx * k, Math.max(0.08, 3.4 + d.vy * k - 0.022 * k * k), 0.1 + d.vz * k);
      d.m.scale.set(1, u > land ? 0.3 : 1, 1);
    }
  } };
};

/** the recipe card: the front is the recipe, the back the warning. In the hands (handOf), at `pos`, or falling from
 *  `from` to `pos` between `at` and `at + fallDur`. `flipAt`: it turns over to show the back. It faces the camera */
export const buildRecipeCard = (p: P): Vfx => {
  const g = new THREE.Group(), card = new THREE.Group(), turn = new THREE.Group(); g.add(card); card.add(turn);
  const W = 1.5, H = 1.9;
  const paper = (c: CanvasRenderingContext2D) => {
    c.fillStyle = "#f6e8c4"; c.fillRect(0, 0, 512, 648);
    const r = rng(4); for (let i = 0; i < 1400; i++) { c.fillStyle = r() < 0.5 ? "rgba(150,110,50,0.10)" : "rgba(255,255,240,0.22)"; c.fillRect(r() * 512, r() * 648, 1 + r() * 6, 1 + r() * 3); }
    c.strokeStyle = "#a9743a"; c.lineWidth = 16; c.strokeRect(14, 14, 484, 620);
  };
  const front = canvasTex(512, 648, (c) => {
    paper(c); c.textAlign = "center"; c.textBaseline = "middle"; c.font = `900 62px "Arial Black", Arial, sans-serif`; c.fillStyle = "#a5231e";
    c.fillText("NANA'S SOUP", 256, 90); c.fillStyle = "#3a2a1a"; c.textAlign = "left"; c.font = `700 44px "Comic Sans MS", Arial, sans-serif`;
    ["1 chicken", "3 carrots", "1 big onion", "noodles", "salt", "stir and SMILE"].forEach((t, i) => { c.fillText(t, 74, 190 + i * 66); c.fillStyle = "rgba(169,116,58,0.45)"; c.fillRect(64, 218 + i * 66, 384, 3); c.fillStyle = "#3a2a1a"; });
    c.textAlign = "center"; c.font = `900 40px "Arial Black", Arial, sans-serif`; c.fillStyle = "#2a5a3a"; c.fillText("(turn over)", 256, 590);
  });
  const back = canvasTex(512, 648, (c) => { paper(c); words(c, [["NEVER", 130, "#b4201a"], ["COOK IT", 110, "#b4201a"], ["ANGRY", 130, "#b4201a"]], 512, 648); });
  for (const [map, flip] of [[front, 0], [back, Math.PI]] as const) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map, toneMapped: false }));
    m.rotation.y = flip; m.position.z = flip ? -0.006 : 0.006; turn.add(m);
  }
  return { object: g, update: (f, camera) => {
    card.visible = shown(f, p); if (!card.visible) return;
    const hs = hands(g);
    card.rotation.set(0, 0, 0); card.quaternion.copy(camera.quaternion);
    if (hs?.length) { card.position.copy(between(hs)); card.position.add(V(p.offset ?? [0, 0.3, 0.5])); }
    else if (p.from) {
      const t = clamp01((f - (p.at ?? 0)) / (p.fallDur ?? 30));
      card.position.copy(V(p.from)).lerp(V(p.pos ?? [0, 0.2, 0]), t); card.position.x += Math.sin(t * 9) * 0.5 * (1 - t);
      card.rotateZ(Math.sin(t * 9) * 0.6 * (1 - t));
    } else card.position.copy(V(p.pos ?? [0, 3, 0]));
    card.scale.setScalar(p.scale ?? 1);
    turn.rotation.y = (p.side === "back" ? Math.PI : 0) + (p.flipAt === undefined ? 0 : Math.PI * smooth((f - p.flipAt) / 12));
  } };
};

/** one heavy rock per hand (handOf, hands "L" or "R"). `dropAt`: Nana lets go and it thuds to the floor */
export const buildPocketRock = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), rock = new THREE.Group(); g.add(rock);
  const r = rng(seed), geo = new THREE.IcosahedronGeometry(p.radius ?? 0.62, 1), pos = geo.getAttribute("position"), seen = new Map<string, number>();
  for (let i = 0; i < pos.count; i++) {
    const key = [pos.getX(i), pos.getY(i), pos.getZ(i)].map((v) => v.toFixed(2)).join();
    const k = seen.get(key) ?? 0.78 + r() * 0.4; seen.set(key, k);
    pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k * 0.82, pos.getZ(i) * k);
  }
  geo.computeVertexNormals();
  put(rock, geo, std({ color: "#8d9099", roughness: 0.95, flatShading: true, emissive: "#14161a" }));
  let held = new THREE.Vector3();
  return { object: g, update: (f) => {
    rock.visible = shown(f, p); if (!rock.visible) return;
    const hs = hands(g), t = p.dropAt === undefined ? -1 : f - p.dropAt;
    if (hs?.length && t < 0) { rock.position.copy(between(hs)); rock.position.add(V(p.offset ?? [0, -0.1, 0.35])); return; }
    held = V(p.dropFrom ?? p.pos ?? [0, 3, 0]);
    const y = t < 0 ? held.y : Math.max(0.45, held.y - 0.03 * t * t);
    rock.position.set(held.x, y, held.z); rock.rotation.z = Math.min(6, Math.max(0, t)) * 0.12;
  } };
};

/** the wooden ladle still in somebody's hand (handOf, hands "R"): it hangs from the fist, bowl end down */
export const buildLadle = (p: P): Vfx => {
  const g = new THREE.Group(), ladle = new THREE.Group(); g.add(ladle);
  const wood = flat("#b97a42", 0.12, 0.6);
  cyl(ladle, wood, 0.1, 0.1, 1.8, 0, -0.75, 0, 12);
  put(ladle, new THREE.SphereGeometry(0.3, 16, 12), wood, 0, -1.7, 0);
  return { object: g, update: (f) => {
    ladle.visible = shown(f, p); if (!ladle.visible) return;
    const hs = hands(g);
    ladle.position.copy(hs?.length ? between(hs) : V(p.pos ?? [0, 3, 0]));
    ladle.rotation.set(0.15, 0, Math.sin(f * 0.21) * (p.swing ?? 0.35) + (p.tilt ?? 0));
  } };
};

/** a small passenger plane crossing from `from` to `to` over `dur` frames after `at`, nose first, with one surprised
 *  passenger at a window */
export const buildPlane = (p: P): Vfx => {
  const g = new THREE.Group(), plane = new THREE.Group(); g.add(plane);
  const white = flat("#f4f6fa", 0.3, 0.45), red = flat("#d8362e", 0.2, 0.5), glass = flat("#2a4a6a", 0.2, 0.2, 0.4);
  put(plane, new THREE.CapsuleGeometry(1.15, 6.2, 8, 24), white).rotation.z = Math.PI / 2;
  box(plane, red, 8.2, 0.28, 2.34, 0, -0.28, 0, 0.1);
  for (const s of [-1, 1]) box(plane, white, 2.1, 0.22, 4.6, -0.5, -0.35, s * 3.0, 0.1).rotation.y = s * 0.28;
  box(plane, red, 1.4, 2.3, 0.22, -3.7, 1.5, 0, 0.08).rotation.z = 0.45;
  box(plane, white, 1.0, 0.18, 3.4, -3.7, 0.25, 0, 0.08);
  for (let i = 0; i < 6; i++) if (i !== 3) put(plane, new THREE.CircleGeometry(0.3, 20), glass, -2.3 + i * 0.86, 0.35, 1.17);
  const face = canvasTex(256, 256, (c) => {
    c.fillStyle = "#2a4a6a"; c.fillRect(0, 0, 256, 256); c.fillStyle = "#f2c9a5"; c.beginPath(); c.arc(128, 150, 92, 0, 7); c.fill();
    c.fillStyle = "#5c3017"; c.beginPath(); c.arc(128, 116, 94, Math.PI, 2 * Math.PI); c.fill();
    c.fillStyle = "#17120f"; for (const x of [92, 164]) { c.beginPath(); c.arc(x, 140, 17, 0, 7); c.fill(); }
    c.beginPath(); c.ellipse(128, 196, 24, 32, 0, 0, 7); c.fill();
  });
  put(plane, new THREE.CircleGeometry(0.66, 32), new THREE.MeshBasicMaterial({ map: face, toneMapped: false }), 0.28, 0.35, 1.2);
  put(plane, new THREE.TorusGeometry(0.68, 0.07, 8, 32), flat("#c9ced8", 0.2), 0.28, 0.35, 1.2);
  return { object: g, update: (f) => {
    const t = (f - (p.at ?? 0)) / (p.dur ?? 90);
    plane.visible = t >= 0 && t <= 1; if (!plane.visible) return;
    const a = V(p.from ?? [-14, 20, -10]), b = V(p.to ?? [14, 20, -10]);
    plane.position.copy(a).lerp(b, t); plane.position.y += Math.sin(f * 0.12) * 0.12;
    plane.rotation.y = b.x < a.x ? Math.PI : 0;
    plane.scale.setScalar(p.scale ?? 1);
  } };
};

/** a soapy sponge in the washing hand (handOf, hands "R") with a few foam bubbles rising from it */
export const buildSponge = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), sponge = new THREE.Group(); g.add(sponge);
  box(sponge, flat("#ffd23c", 0.2, 0.9), 0.75, 0.34, 0.5, 0, 0, 0, 0.1);
  box(sponge, flat("#4aa05a", 0.15, 0.9), 0.75, 0.14, 0.5, 0, -0.24, 0, 0.05);
  const r = rng(seed), mat = std({ color: "#ffffff", roughness: 0.15, emissive: "#b8d8ff", emissiveIntensity: 0.4, transparent: true, opacity: 0.8 });
  const foam = Array.from({ length: 14 }, () => ({ m: put(sponge, new THREE.SphereGeometry(1, 10, 8), mat), x: (r() - 0.5) * 1.3, z: (r() - 0.5) * 0.8, ph: r(), s: 0.07 + r() * 0.1 }));
  return { object: g, update: (f) => {
    sponge.visible = shown(f, p); if (!sponge.visible) return;
    const hs = hands(g);
    sponge.position.copy(hs?.length ? between(hs) : V(p.pos ?? [0, 3, 0])); sponge.position.z += 0.2;
    for (const b of foam) { const t = (f * 0.025 + b.ph) % 1; b.m.position.set(b.x, t * 1.3, b.z); b.m.scale.setScalar(Math.max(0.001, b.s * Math.sin(t * Math.PI))); }
  } };
};
