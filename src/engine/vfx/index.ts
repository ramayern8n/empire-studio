import { buildAirStream, buildBalloon, buildFallingBoxes } from "./balloon";
// Effects library. Every effect is stateless: what it shows at frame f is computed from f and a seed only, so frames
// can be rendered in any order and sub-frame samples (motion blur) just work. Sizes are studs, times are frames at 30 fps.
// Looks and timings follow the measurements in reconstruction report D, section 5, and were tuned by eye against
// reference frames on the effects sheet (data/fx_tests.json, scripts/fxsheet.sh).
import * as THREE from "three";
import { Registry } from "../core/registry";
import { hash01, rng } from "../core/rng";
import { noiseCanvas, softDiscTexture } from "../tex/textures";
import { buildSparks, buildSwingRide } from "./swingRide";
import { buildBrickHouse, buildHammock, buildResistanceBand, buildRubble, buildWindGust, buildYardLoose } from "./backyard";
import { buildGolfBall, buildMoon } from "./golf";
import { buildBasketball, buildHoop } from "./basket";
import { buildArmchair, buildBirds, buildBowlLamp, buildHeadShard, buildPunchCloud, buildShockRing, buildSoccerBall, buildSplinters, buildTeacup } from "./ballSky";
import { buildStrawBurst, buildToad } from "./toad";
import { buildGrasshopper } from "./grasshopper";
import { buildGarageParts, buildJunkStorm } from "./wailStorm";
import { buildButterfly, buildButterflySwarm } from "./butterfly";
import { buildBalanceBike, buildBeetle, buildBikeDust } from "./beetleBike";
import { buildAlien, buildSoundRings, buildTractorBeam, buildUfo } from "./ufo";
import { buildPupDog } from "./pupDogs";
import { buildEarSteam, buildFishLine, buildKitten, buildSushi } from "./sushiCat";
import { buildGlb } from "./glbProp";
import { buildCrumbs } from "./crumbs";
import { buildGasFlash, buildHouseBlast } from "./blast";
import { buildBirthdayCake, buildFartPuff } from "./party";
import { buildFish } from "./fish";
import { buildCarp } from "./carp";
import { buildRipples, buildSoftServeFx, buildSplash, buildWalkers } from "./icecream";
import { buildPovHand } from "./povHand";
import { buildTears } from "./tears";
import { buildBubbles, buildPopFlash } from "./aqua";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

import { buildAuraTag, buildBanana, buildBurst, buildDing, buildGiantZero, buildPigeon, buildPopText, buildRoofOpen, buildScanner, buildSkyZeros, buildSnack, buildSpaghetti, buildTrayFly } from "./school";
import { buildPocketRock, buildLadle, buildPlane, buildRecipeCard, buildSoupBowl, buildSoupCart, buildSoupPot, buildSponge } from "./soup";
/** `anchors`: named points an actor, a camera or another effect can attach to (see `attach` in shots) */
import { buildBlinker, buildScraps, buildOpenPants, buildPuffs, buildSwingSeat, buildTireTracks, buildWoodChips, buildWorldAnchor } from "./carWalk";
export type Vfx = { object: THREE.Object3D; update: (f: number, camera: THREE.PerspectiveCamera) => void; anchors?: Record<string, THREE.Object3D> };
export type VfxBuilder = (params: Record<string, any>, seed: number) => Vfx;
export const vfx = new Registry<VfxBuilder>("vfx");

const hdr = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.05));

/** irregular starburst: a soft core with uneven rays (the reference fireballs and hand fire read as spiky stars) */
const starTextures: THREE.Texture[] = [];
const star = (variant: number) => {
  const v = variant % 4;
  if (starTextures[v]) return starTextures[v];
  const S = 256, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(1234 + v * 17);
  const core = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S * 0.3);
  core.addColorStop(0, "rgba(255,255,255,1)"); core.addColorStop(0.45, "rgba(255,255,255,0.75)"); core.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = core; g.fillRect(0, 0, S, S);
  g.translate(S / 2, S / 2);
  const rays = 11 + Math.floor(r() * 5);
  for (let i = 0; i < rays; i++) {
    const a = (i / rays) * Math.PI * 2 + (r() - 0.5) * 0.5, len = S * (0.26 + r() * 0.22), w = S * (0.035 + r() * 0.04);
    const grd = g.createLinearGradient(0, 0, Math.cos(a) * len, Math.sin(a) * len);
    grd.addColorStop(0, "rgba(255,255,255,0.9)"); grd.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grd;
    g.beginPath(); g.moveTo(Math.cos(a + 1.57) * w, Math.sin(a + 1.57) * w); g.lineTo(Math.cos(a) * len, Math.sin(a) * len); g.lineTo(Math.cos(a - 1.57) * w, Math.sin(a - 1.57) * w); g.closePath(); g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  return (starTextures[v] = t);
};
const additive = (map: THREE.Texture, color: THREE.Color) => new THREE.SpriteMaterial({ map, color, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true });

// ---------------------------------------------------------------- embers
// Rising sparks in a box that wraps around its centre: an endless field with no state. On the reference they are
// bright yellow teardrops, 4-14 px far away and soft ovals up to ~100 px close to the lens.
vfx.add("glb", (p) => buildGlb(p));
vfx.add("img", (p) => buildGlb(p));
vfx.add("crumbs", (p, seed) => buildCrumbs(p, seed));
vfx.add("embers", (p, seed) => {
  const n = p.count ?? 450, box: [number, number, number] = p.box ?? [60, 30, 60], centre: [number, number, number] = p.centre ?? [0, 12, 0];
  const r = rng(seed), base = new Float32Array(n * 3), rnd = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) {
    base.set([r(), r(), r()], i * 3);
    rnd.set([r(), r(), r(), r()], i * 4);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(base, 3));
  geo.setAttribute("aRnd", new THREE.BufferAttribute(rnd, 4));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    uniforms: {
      uT: { value: 0 }, uBox: { value: new THREE.Vector3(...box) }, uCentre: { value: new THREE.Vector3(...centre) },
      uRise: { value: p.rise ?? 2.6 }, uWind: { value: new THREE.Vector2(...(p.wind ?? [1.2, 0.3])) },
      uSize: { value: p.size ?? 0.34 }, uPx: { value: 1920 }, uHot: { value: hdr(p.hot ?? "#fff3b4", p.gain ?? 2.2) }, uCool: { value: hdr(p.cool ?? "#f08a2c", p.gain ?? 2.2) },
    },
    vertexShader: /* glsl */ `
      attribute vec4 aRnd; uniform float uT, uRise, uSize, uPx; uniform vec3 uBox, uCentre; uniform vec2 uWind;
      varying float vK; varying float vNear;
      void main() {
        float sp = 0.6 + aRnd.x * 0.9;
        vec3 q = position;
        q.y = fract(q.y + uT * uRise * sp / uBox.y);
        q.x = fract(q.x + uT * uWind.x * sp / uBox.x + sin(uT * (0.6 + aRnd.y) + aRnd.z * 6.28) * 0.5 / uBox.x);
        q.z = fract(q.z + uT * uWind.y * sp / uBox.z + cos(uT * (0.5 + aRnd.z) + aRnd.w * 6.28) * 0.5 / uBox.z);
        vec4 mv = modelViewMatrix * vec4(uCentre + (q - 0.5) * uBox, 1.0);
        gl_Position = projectionMatrix * mv;
        float d = max(0.5, -mv.z);
        vNear = smoothstep(12.0, 3.0, d);
        gl_PointSize = min(220.0, uPx * 0.5 * uSize * (0.5 + aRnd.w) * (1.0 + vNear * 1.5) * projectionMatrix[1][1] / d);
        vK = (0.55 + 0.45 * aRnd.y) * (0.8 + 0.2 * sin(uT * 9.0 + aRnd.x * 40.0)) * smoothstep(0.0, 0.08, q.y) * smoothstep(1.0, 0.85, q.y);
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uHot, uCool; varying float vK; varying float vNear;
      void main() {
        vec2 c = gl_PointCoord - 0.5;
        c.x *= 1.7;                              // taller than wide
        c.y += 0.12 * (1.0 - 4.0 * c.x * c.x);   // pointed top, round bottom: a teardrop
        float r = length(c) * 2.0;
        float a = smoothstep(1.0, mix(0.55, 0.25, vNear), r);
        gl_FragColor = vec4(mix(uCool, uHot, smoothstep(0.85, 0.2, r)) * a * vK, 1.0);
      }`,
  });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;
  return { object: pts, update: (f) => { mat.uniforms.uT.value = f / 30; } };
});

// ---------------------------------------------------------------- flame (braziers, torches, hand fire)
// A camera-facing teardrop of scrolling noise with a hot core, plus a small starburst and a modest halo and light.
const FLAME_FRAG = /* glsl */ `
  uniform float uT, uSeed; uniform vec3 uCore, uMid, uTip; varying vec2 vUv;
  float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
  void main() {
    vec2 u = vUv; float y = u.y;
    float x = (u.x - 0.5) * 2.0;
    float wob = (n(vec2(u.x * 3.0 + uSeed, y * 2.5 - uT * 3.7)) - 0.5) * 0.7 * y;
    float w = mix(0.85, 0.0, pow(y, 0.7)) * (0.9 + 0.2 * sin(uT * 23.5 + uSeed));
    float d = abs(x + wob) / max(w, 0.001);
    float body = smoothstep(1.0, 0.25, d) * smoothstep(0.0, 0.08, y);
    float fl = n(vec2(u.x * 5.0 + uSeed * 3.0, y * 4.0 - uT * 6.0));
    body *= 0.75 + 0.5 * fl;
    vec3 col = mix(uTip, uMid, smoothstep(0.95, 0.35, y + d * 0.3));
    col = mix(col, uCore, smoothstep(0.75, 0.1, d + y * 0.9));
    gl_FragColor = vec4(col * body, 1.0);
  }`;
const QUAD_VERT = /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
vfx.add("flame", (p, seed) => {
  const size = p.size ?? 1.2, gain = p.gain ?? 1.5;
  const g = new THREE.Group();
  g.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide,
    uniforms: { uT: { value: 0 }, uSeed: { value: (seed % 97) * 0.37 }, uCore: { value: hdr("#fefea2", gain / Math.sqrt(Math.max(1, size / 1.6))) }, uMid: { value: hdr("#f08a3c", gain * 0.8) }, uTip: { value: hdr("#c04848", gain * 0.5) } },
    vertexShader: QUAD_VERT, fragmentShader: FLAME_FRAG,
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(size, size * 1.7), mat);
  quad.position.y = size * 0.8;
  const big = Math.max(1, size / 1.6); // large flames: smaller, dimmer starburst and halo, so the flame shape survives the bloom
  const burst = new THREE.Sprite(additive(star(seed), hdr("#ffe9a0", (gain * 0.55) / big)));
  burst.scale.setScalar((size * 1.5) / Math.sqrt(big));
  burst.position.y = size * 0.45;
  const halo = new THREE.Sprite(additive(disc(), hdr("#ff9a3c", 0.16 / big)));
  halo.scale.setScalar(size * 3);
  halo.position.y = size * 0.6;
  const light = new THREE.PointLight("#ff9a3c", p.light ?? 9, p.reach ?? 14, 2);
  light.position.y = size * 0.8;
  g.add(quad, burst, halo, light);
  const base = light.intensity, keys = p.scaleKeys as { f: number; s: number }[] | undefined;
  return {
    object: g,
    update: (f, cam) => {
      mat.uniforms.uT.value = f / 30;
      if (keys) { // "scaleKeys": [{ f, s }]: the whole fire (flame, glow, light) grows or shrinks about its base; 0 hides it
        let s = keys[0].s;
        for (let i = 1; i < keys.length; i++) { const a = keys[i - 1], b = keys[i]; if (f >= a.f) s = a.s + (b.s - a.s) * Math.min(1, Math.max(0, (f - a.f) / Math.max(1, b.f - a.f))); }
        if (f < keys[0].f) s = keys[0].s;
        g.scale.setScalar(Math.max(0.0001, s)); g.visible = s > 0.01;
      }
      quad.quaternion.copy(cam.quaternion);
      const k = 0.85 + 0.15 * Math.sin((f / 8) * Math.PI * 2 + seed) * Math.sin(f * 0.37 + seed * 1.7); // ~8-frame flicker
      light.intensity = base * k;
      burst.material.rotation = Math.floor(f / 2) * 1.3 + seed; // the rays re-arrange every other frame
      burst.scale.setScalar(((size * 1.5) / Math.sqrt(big)) * (0.85 + 0.3 * k));
    },
  };
});

// ---------------------------------------------------------------- flame jet (flamethrower from a hand)
// Measured: grows from 57 to 557 px in 15 frames, pale-yellow core, orange edge, red tip. A row of additive puffs
// along the direction, widening with distance and re-jittered every frame.
vfx.add("jet", (p, seed) => {
  const from: [number, number, number] = p.from ?? [0, 3, 0], dir = new THREE.Vector3(...((p.dir ?? [-1, 0, 0]) as [number, number, number])).normalize();
  const length = p.length ?? 10, start = p.start ?? 0, N = 26, g = new THREE.Group();
  const puffs = Array.from({ length: N }, (_, i) => { const s = new THREE.Sprite(additive(i % 3 ? disc() : star(i), new THREE.Color())); g.add(s); return s; });
  const core = new THREE.Color("#fffbd0"), mid = new THREE.Color("#f6a040"), tip = new THREE.Color("#c04848"), c = new THREE.Color();
  const light = new THREE.PointLight("#ffb347", 0, 26, 2);
  g.add(light);
  return {
    object: g,
    update: (f) => {
      const grow = Math.min(1, Math.max(0, (f - start) / 15)), reach = length * (0.1 + 0.9 * grow), k = Math.floor(f);
      light.intensity = f >= start ? 30 * grow : 0;
      light.position.set(from[0] + dir.x * reach * 0.4, from[1] + 1, from[2] + dir.z * reach * 0.4);
      puffs.forEach((s, i) => {
        const u = (i + hash01(i + k * 31, seed)) / N;
        s.visible = f >= start;
        const w = 0.9 + u * 3.6;
        s.position.set(from[0] + dir.x * reach * u, from[1] + dir.y * reach * u + (hash01(i * 3 + k * 17, seed) - 0.5) * w * 0.7, from[2] + dir.z * reach * u + (hash01(i * 5 + k * 13, seed) - 0.5) * w * 0.7);
        s.scale.setScalar(w * (0.8 + 0.5 * hash01(i + k * 7, seed)));
        if (u < 0.45) c.copy(core).lerp(mid, u / 0.45); else c.copy(mid).lerp(tip, (u - 0.45) / 0.55);
        s.material.color.copy(c).multiplyScalar(1.25 * (1 - u * 0.6));
        s.material.rotation = hash01(i + k, seed) * 6.28;
      });
    },
  };
});

// ---------------------------------------------------------------- fireballs with trails
// Each ball flies a straight line on a seeded launch schedule; its trail is the same path sampled at earlier frames.
// Measured look: saturated pale-yellow core, spiky rays, orange halo to about twice the core, grainy orange trail.
vfx.add("fireballs", (p, seed) => {
  const count = p.count ?? 6, from: [number, number, number] = p.from ?? [60, 26, -40], vel: [number, number, number] = p.velocity ?? [-1.6, -0.12, 0.25];
  const every = p.every ?? 14, spread: [number, number, number] = p.spread ?? [10, 10, 30], size = p.size ?? 3.2, life = p.life ?? 90, TRAIL = 22;
  const g = new THREE.Group();
  const balls = Array.from({ length: count }, (_, i) => {
    const core = new THREE.Sprite(additive(disc(), hdr("#ffe89a", 1.5)));
    core.scale.setScalar(size * 1.15);
    const rays = new THREE.Sprite(additive(star(i), hdr("#ffd27a", 1.1)));
    const halo = new THREE.Sprite(additive(disc(), hdr("#f7882c", 0.55)));
    halo.scale.setScalar(size * 3.4);
    const trail = Array.from({ length: TRAIL }, () => {
      const s = new THREE.Sprite(additive(disc(), new THREE.Color()));
      g.add(s);
      return s;
    });
    const light = new THREE.PointLight("#ffb347", 25, 34, 2);
    g.add(halo, rays, core, light);
    return { core, rays, halo, trail, light, i };
  });
  const hot = new THREE.Color("#ffd27a"), mid = new THREE.Color("#e0723b"), end = new THREE.Color("#3a1a12");
  const posAt = (i: number, f: number, out: THREE.Vector3) => {
    // launch k of ball i happens at frame k * every * count + i * every (+ jitter); position restarts at each launch
    const cycle = every * count, t0 = i * every + hash01(i, seed) * every * 0.6;
    const k = Math.floor((f - t0) / cycle), age = f - t0 - k * cycle;
    const j = (a: number) => (hash01(i * 31 + k * 7 + a, seed) - 0.5) * 2;
    out.set(from[0] + j(1) * spread[0] + vel[0] * age, from[1] + j(2) * spread[1] + vel[1] * age, from[2] + j(3) * spread[2] + vel[2] * age);
    return age;
  };
  const v = new THREE.Vector3(), c = new THREE.Color();
  return {
    object: g,
    update: (f) => {
      for (const b of balls) {
        const age = posAt(b.i, f, v);
        const alive = age >= 0 && age < life;
        b.core.visible = b.rays.visible = b.halo.visible = alive;
        b.light.intensity = alive ? 25 : 0;
        for (const o of [b.core, b.rays, b.halo, b.light]) o.position.copy(v);
        const fl = 0.85 + 0.3 * hash01(Math.floor(f) + b.i * 13, seed);
        b.rays.scale.setScalar(size * 2.3 * fl);
        b.rays.material.rotation = Math.floor(f / 2) * 0.9 + b.i;
        b.trail.forEach((s, n) => {
          const u = (n + 1) / TRAIL, back = (n + 1) * 1.4, a2 = posAt(b.i, f - back, v);
          s.visible = alive && a2 >= 0;
          s.position.copy(v);
          // grainy: each puff is offset and sized by a hash, and drifts up as it ages
          s.position.y += u * u * 1.5 + (hash01(n * 7 + b.i * 50, seed) - 0.5) * size * 0.5 * (0.3 + u);
          s.position.z += (hash01(n * 11 + b.i * 50, seed) - 0.5) * size * 0.4;
          s.scale.setScalar(size * (0.45 + u * 0.9) * (0.7 + 0.6 * hash01(n + b.i * 91, seed)));
          if (u < 0.35) c.copy(hot).lerp(mid, u / 0.35); else c.copy(mid).lerp(end, (u - 0.35) / 0.65);
          s.material.color.copy(c).multiplyScalar(0.5 * (1 - u));
        });
      }
    },
  };
});

// ---------------------------------------------------------------- rain
// Dense long streaks in a box in front of the camera, re-randomised every whole frame (the reference streaks have no
// frame-to-frame correspondence). Thin camera-facing quads, so they keep their width under supersampling.
vfx.add("rain", (p, seed) => {
  const n = p.count ?? 3200, box: [number, number, number] = p.box ?? [44, 30, 34], centre: [number, number, number] = p.centre ?? [0, 13, -2], len = p.length ?? 5.5, w = p.width ?? 0.03;
  const pos = new Float32Array(n * 12), alpha = new Float32Array(n * 4), idx = new Uint32Array(n * 6), geo = new THREE.BufferGeometry();
  for (let i = 0; i < n; i++) idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("aA", new THREE.BufferAttribute(alpha, 1));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide,
    uniforms: { uColor: { value: new THREE.Color(p.color ?? "#f2f6fb") }, uOpacity: { value: p.opacity ?? 0.6 } },
    vertexShader: /* glsl */ `attribute float aA; varying float vA; void main() { vA = aA; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: /* glsl */ `uniform vec3 uColor; uniform float uOpacity; varying float vA; void main() { gl_FragColor = vec4(uColor, uOpacity * vA); }`,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  let last = NaN;
  const right = new THREE.Vector3();
  return {
    object: mesh,
    update: (f, cam) => {
      const k = Math.ceil(f);
      if (k === last) return;
      last = k;
      right.setFromMatrixColumn(cam.matrixWorld, 0);
      for (let i = 0; i < n; i++) {
        const h = (a: number) => hash01(i * 4 + a + k * 7919, seed);
        const x = centre[0] + (h(0) - 0.5) * box[0], y = centre[1] + (h(1) - 0.5) * box[1], z = centre[2] + (h(2) - 0.5) * box[2];
        const l = len * (0.5 + h(3)), lean = (hash01(i, seed) - 0.5) * 0.12 * l, ww = w * (0.6 + hash01(i + 5, seed) * 0.9);
        const rx = right.x * ww, rz = right.z * ww;
        pos.set([x - rx, y, z - rz, x + rx, y, z + rz, x + lean - rx, y - l, z - rz, x + lean + rx, y - l, z + rz], i * 12);
        const a = 0.35 + 0.65 * hash01(i + 9, seed);
        alpha.set([a * 0.2, a * 0.2, a, a], i * 4); // fades toward its tail (the top)
      }
      geo.attributes.position.needsUpdate = true;
      geo.attributes.aA.needsUpdate = true;
    },
  };
});

// ---------------------------------------------------------------- steam / smoke puffs
vfx.add("steam", (p, seed) => {
  const n = p.count ?? 12, at: [number, number, number] = p.pos ?? [0, 0, 0], spread = p.spread ?? 4, rise = p.rise ?? 6, size = p.size ?? 6, period = p.period ?? 120;
  const g = new THREE.Group(), r = rng(seed);
  const puffs = Array.from({ length: n }, () => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: p.color ?? "#e6e2de", transparent: true, depthWrite: false, opacity: 0 }));
    g.add(s);
    return { s, x: (r() - 0.5) * spread, z: (r() - 0.5) * spread, ph: r(), k: 0.7 + r() * 0.6 };
  });
  return {
    object: g,
    update: (f) => {
      for (const q of puffs) {
        const u = (((f / period) * q.k + q.ph) % 1 + 1) % 1;
        q.s.position.set(at[0] + q.x * (1 + u), at[1] + u * rise, at[2] + q.z * (1 + u));
        q.s.scale.setScalar(size * (0.5 + u));
        q.s.material.opacity = (p.opacity ?? 0.3) * Math.sin(Math.PI * u);
      }
    },
  };
});

// ---------------------------------------------------------------- water surface
// Stylised near-opaque water. The reference shows a bright lattice of ripple lines drifting over a flat colour
// (milky turquoise by day, dark green at night), with foam patches. The lattice is the edge pattern of two moving
// cell-noise layers.
vfx.add("water", (p) => {
  const size: [number, number] = p.size ?? [40, 400];
  const mat = new THREE.ShaderMaterial({
    fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, {
      uT: { value: 0 }, uDeep: { value: new THREE.Color(p.deep ?? "#58bcc6") }, uLight: { value: new THREE.Color(p.light ?? "#8fd6da") },
      uLine: { value: new THREE.Color(p.line ?? "#eafcff") }, uLineAmt: { value: p.lineAmount ?? 0.75 },
      uFoam: { value: new THREE.Color(p.foam ?? "#f2fbfc") }, uFoamAmt: { value: p.foamAmount ?? 0.12 },
      uGlint: { value: hdr(p.glint ?? "#ffffff", p.glintGain ?? 0) }, uScale: { value: p.scale ?? 0.42 }, uFlow: { value: p.flow ?? 0.5 },
    }]),
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vW;
      void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      uniform float uT, uScale, uFlow, uLineAmt, uFoamAmt; uniform vec3 uDeep, uLight, uLine, uFoam, uGlint; varying vec3 vW;
      vec2 h2(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
      float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      // distance to the nearest cell edge: thin where two cells meet
      float cells(vec2 p, float t) {
        vec2 i = floor(p), f = fract(p); float d1 = 8.0, d2 = 8.0;
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
          vec2 g = vec2(float(x), float(y)), o = h2(i + g);
          o = 0.5 + 0.42 * sin(t + 6.2831 * o);
          float d = length(g + o - f);
          if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
        }
        return d2 - d1;
      }
      void main() {
        vec2 q = vW.xz * uScale;
        // warp the lattice so the cells read as wavy ripples, not straight-edged polygons
        q += 0.35 * vec2(n(q * 1.7 + vec2(uT * 0.4, 0.0)), n(q * 1.7 + vec2(5.2, uT * 0.5))) ;
        float t = uT * 1.6;
        float e1 = cells(q * vec2(1.0, 0.7) + vec2(0.0, uT * uFlow), t);
        float e2 = cells(q * vec2(1.7, 1.2) + vec2(3.1, -uT * uFlow * 0.7), t * 1.3 + 2.0);
        float lines = smoothstep(0.09, 0.0, e1) * 0.8 + smoothstep(0.07, 0.0, e2) * 0.45;
        float tone = n(q * 0.6 + vec2(uT * 0.1, uT * uFlow * 0.4));
        vec3 col = mix(uDeep, uLight, tone);
        col = mix(col, uLine, clamp(lines, 0.0, 1.0) * uLineAmt);
        float foam = smoothstep(1.0 - uFoamAmt, 1.0, n(q * 1.3 + vec2(-uT * 0.15, uT * uFlow)) * 0.6 + lines * 0.5);
        col = mix(col, uFoam, foam);
        float g = smoothstep(0.985, 1.0, n(q * 7.0 + vec2(uT * 1.3, -uT * 2.1))) * lines;
        gl_FragColor = vec4(col + uGlint * g, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), mat);
  m.rotation.x = -Math.PI / 2;
  m.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number]));
  return { object: m, update: (f) => { mat.uniforms.uT.value = f / 30; } };
});

// ---------------------------------------------------------------- cloud (a personal rain cloud)
// A matte lump of merged blobs that hangs over a spot, pops in, rains under itself and can pour itself out and vanish.
// size = width in studs (3.2 = pillow, 26 = barn). dark 0..1 goes from white to storm grey.
// appear: frame it pops in (default: already there). pour: frame the heavy rain starts. vanish: frame it starts to shrink away.
vfx.add("cloud", (p, seed) => {
  const at: [number, number, number] = p.pos ?? [0, 8, 0], size = p.size ?? 3.2, dark = p.dark ?? 0.25;
  const appear = p.appear ?? -1000, pour = p.pour ?? Infinity, vanish = p.vanish ?? Infinity, rainAmt = p.rain ?? 0.5;
  const g = new THREE.Group(), body = new THREE.Group(), r = rng(seed + 5);
  const top = new THREE.Color("#f4f6fa").lerp(new THREE.Color("#5b606c"), dark), under = new THREE.Color("#c9d0dc").lerp(new THREE.Color("#2c2f38"), dark);
  const glow = p.glow ?? 0; // a little self-light so the cloud still reads at night
  const mat = new THREE.MeshStandardMaterial({ color: top, roughness: 1, metalness: 0, emissive: top, emissiveIntensity: glow });
  const matUnder = new THREE.MeshStandardMaterial({ color: under, roughness: 1, emissive: under, emissiveIntensity: glow });
  const blobs = Math.round(7 + Math.min(14, size * 0.6)), depth = p.depth ?? size * 0.55, h = p.height ?? size * 0.34;
  for (let i = 0; i < blobs; i++) {
    const u = blobs === 1 ? 0.5 : i / (blobs - 1), edge = 1 - Math.abs(u - 0.5) * 1.3;
    const rad = h * (0.55 + 0.6 * edge) * (0.8 + 0.4 * r());
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(rad, 2), mat);
    m.position.set((u - 0.5) * size * 0.8 + (r() - 0.5) * size * 0.08, rad * 0.35 + (r() - 0.5) * h * 0.2, (r() - 0.5) * depth * 0.75);
    m.scale.set(1.25, 0.85, 1.1);
    m.castShadow = true;
    body.add(m);
  }
  const base = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 12), matUnder); // flat dark belly
  base.scale.set(size * 0.92, h * 0.5, depth * 0.95);
  base.position.y = -h * 0.12;
  base.castShadow = true;
  body.add(base);
  g.add(body);
  g.position.set(...at);
  const fall = at[1] - h * 0.2, k = size / 3.2;
  const mk = (count: number, len: number, op: number, s: number) => {
    const v = vfx.get("rain")({ count, box: [size * 0.8, fall, depth * 0.8], centre: [at[0], fall / 2, at[2]], length: len, width: 0.02 + 0.002 * Math.min(6, k), opacity: op, color: p.rainColor ?? "#dfeaf6" }, s);
    return v;
  };
  const drizzle = rainAmt > 0 ? mk(Math.round(Math.min(420, 22 * rainAmt * k * k) + 6), Math.min(2.6, 0.7 + 0.22 * k), 0.6, seed + 1) : null;
  const heavy = Number.isFinite(pour) ? mk(Math.round(Math.min(1500, 160 * k * k)), Math.min(5, 1.6 + 0.5 * k), 0.55, seed + 2) : null;
  const holder = new THREE.Group();
  holder.add(g);
  if (drizzle) holder.add(drizzle.object);
  if (heavy) holder.add(heavy.object);
  return {
    object: holder,
    update: (f, cam) => {
      const a = Math.min(1, Math.max(0, (f - appear) / 5)), pop = a <= 0 ? 0 : 1 + 0.35 * Math.sin(a * Math.PI) * (1 - a) + (a - 1) * (a - 1) * -1 + 0; // overshoot then settle
      const v = Number.isFinite(vanish) ? Math.min(1, Math.max(0, (f - vanish) / 14)) : 0;
      const s = Math.max(0, (a <= 0 ? 0 : Math.min(1.12, a * 1.25) - Math.max(0, a - 0.8) * 0.6) * (1 - v));
      void pop;
      body.scale.setScalar(Math.max(0.0001, s));
      body.visible = s > 0.001;
      body.position.y = Math.sin(f * 0.07 + seed) * 0.06 * Math.sqrt(size);
      if (drizzle) { drizzle.object.visible = a >= 1 && f < pour && v <= 0; if (drizzle.object.visible) drizzle.update(f, cam); }
      if (heavy) { heavy.object.visible = f >= pour && v < 0.9; if (heavy.object.visible) heavy.update(f, cam); }
    },
  };
});

// ---------------------------------------------------------------- props (simple matte primitives)
// items: [{ shape: "box" | "cyl", pos: [x, y, z] (centre), size: [w, h, d] or [radius, height], color, rotY, rotZ, glow }]
vfx.add("props", (p) => {
  const g = new THREE.Group();
  for (const it of (p.items ?? []) as any[]) {
    const s = it.size ?? [1, 1, 1];
    const geo = it.shape === "cyl" ? new THREE.CylinderGeometry(s[0], s[2] ?? s[0], s[1], 20) : new THREE.BoxGeometry(s[0], s[1], s[2]);
    const mat = new THREE.MeshStandardMaterial({ color: it.color ?? "#8a7a6a", roughness: 0.9, emissive: it.glow ? new THREE.Color(it.color ?? "#ffffff") : new THREE.Color(0), emissiveIntensity: it.glow ?? 0 });
    const m = new THREE.Mesh(geo, mat);
    m.position.set(...((it.pos ?? [0, 0, 0]) as [number, number, number]));
    m.rotation.set(THREE.MathUtils.degToRad(it.rotX ?? 0), THREE.MathUtils.degToRad(it.rotY ?? 0), THREE.MathUtils.degToRad(it.rotZ ?? 0));
    m.castShadow = m.receiveShadow = true;
    g.add(m);
  }
  return { object: g, update: () => {} };
});

// ---------------------------------------------------------------- critters (frogs that hop, dogs that run)
// Blocky animals as instances of one merged geometry with painted vertex colours. Each one starts somewhere in
// `area` [x0, z0, x1, z1] and heads for `toward` [x, z] (stopping `stop` studs short) or along `facing` degrees.
// Frogs hop (and puff while sitting); dogs trot with a bounce. `appear` + `stagger`: frames over which they join.
type Part = [number, number, number, number, number, number, string, number?]; // w h d, x y z, colour, pitch
const blockAnimal = (parts: Part[]) => mergeGeometries(parts.map(([w, h, d, x, y, z, col, pitch]) => {
  const g = new THREE.BoxGeometry(w, h, d);
  if (pitch) g.rotateX(pitch);
  g.translate(x, y, z);
  const c = new THREE.Color(col), n = g.getAttribute("position").count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
  g.setAttribute("color", new THREE.BufferAttribute(a, 3));
  return g;
}));
const FROG: Part[] = [
  [1.0, 0.5, 1.1, 0, 0.45, -0.05, "#5cae3a"], [0.92, 0.36, 0.5, 0, 0.64, 0.55, "#66bc42"], [0.72, 0.18, 0.12, 0, 0.45, 0.78, "#d6e69a"],
  [0.3, 0.3, 0.22, -0.27, 0.95, 0.58, "#f4f6ee"], [0.3, 0.3, 0.22, 0.27, 0.95, 0.58, "#f4f6ee"], [0.13, 0.16, 0.05, -0.27, 0.95, 0.71, "#101210"], [0.13, 0.16, 0.05, 0.27, 0.95, 0.71, "#101210"],
  [0.74, 0.05, 0.04, 0, 0.58, 0.82, "#1e3214"], [0.3, 0.34, 0.85, -0.64, 0.24, -0.22, "#468a2c"], [0.3, 0.34, 0.85, 0.64, 0.24, -0.22, "#468a2c"],
  [0.18, 0.42, 0.18, -0.38, 0.21, 0.52, "#468a2c"], [0.18, 0.42, 0.18, 0.38, 0.21, 0.52, "#468a2c"],
];
const DOG: Part[] = [ // painted white where the fur is: the instance colour is the fur colour
  [0.72, 0.72, 1.5, 0, 1.0, 0, "#ffffff"], [0.72, 0.68, 0.66, 0, 1.56, 0.85, "#ffffff"], [0.42, 0.32, 0.36, 0, 1.42, 1.32, "#d8d0c4"], [0.18, 0.14, 0.08, 0, 1.52, 1.52, "#000000"],
  [0.18, 0.46, 0.22, -0.44, 1.74, 0.76, "#8a7a6c"], [0.18, 0.46, 0.22, 0.44, 1.74, 0.76, "#8a7a6c"], [0.12, 0.14, 0.05, -0.18, 1.7, 1.19, "#000000"], [0.12, 0.14, 0.05, 0.18, 1.7, 1.19, "#000000"],
  [0.22, 0.72, 0.22, -0.24, 0.36, 0.52, "#e8e0d6"], [0.22, 0.72, 0.22, 0.24, 0.36, 0.52, "#e8e0d6"], [0.22, 0.72, 0.22, -0.24, 0.36, -0.55, "#e8e0d6"], [0.22, 0.72, 0.22, 0.24, 0.36, -0.55, "#e8e0d6"],
  [0.14, 0.14, 0.66, 0, 1.5, -0.95, "#ffffff", 0.7],
];
vfx.add("critters", (p, seed) => {
  const dog = p.kind === "dog", n: number = p.count ?? 5, r = rng(seed + 41);
  const [x0, z0, x1, z1] = (p.area ?? [-6, -12, 6, -6]) as number[], size: number = p.size ?? 1, y0: number = p.y ?? 0;
  const toward = p.toward as [number, number] | undefined, appear: number = p.appear ?? (dog ? 0 : -2000), stagger: number = p.stagger ?? 0;
  const hop = { length: 1.9, height: 1.3, period: 20, air: 11, ...(p.hop ?? {}) };
  const speed: number = p.speed ?? 0.34, stop: number = p.stop ?? 3, croak: boolean = p.croak ?? !dog;
  const mesh = new THREE.InstancedMesh(blockAnimal(dog ? DOG : FROG), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, emissive: new THREE.Color(dog ? "#000000" : "#12300a"), emissiveIntensity: p.glow ?? 0 }), n);
  mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false;
  const furs = (p.colors ?? ["#9a6a40", "#3a2c24", "#d8b080", "#b8b0a8"]) as string[];
  const who = Array.from({ length: n }, (_, i) => {
    const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0), k = 0.78 + r() * 0.44;
    const yaw = toward ? Math.atan2(toward[0] - x, toward[1] - z) + (r() - 0.5) * 0.2 : ((p.facing ?? 0) * Math.PI) / 180 + (r() - 0.5) * 0.4;
    const reach = toward ? Math.max(0, Math.hypot(toward[0] - x, toward[1] - z) - stop - r() * (p.ring ?? 3)) : Infinity;
    const t0 = appear + r() * stagger, phase = r(), rate = 0.85 + r() * 0.35;
    const tint = dog ? new THREE.Color(furs[Math.floor(r() * furs.length)]) : new THREE.Color().setScalar(0.8 + r() * 0.35);
    return { x, z, yaw, reach, t0, phase, rate, k, tint };
  });
  who.forEach((w, i) => mesh.setColorAt(i, w.tint));
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, "YXZ"), V = new THREE.Vector3(), S = new THREE.Vector3();
  const update = (f: number) => {
    who.forEach((w, i) => {
      const age = f - w.t0;
      if (age < 0) { M.makeScale(0, 0, 0); mesh.setMatrixAt(i, M); return; }
      let dist = 0, up = 0, pitch = 0, puff = 1;
      if (dog) {
        dist = Math.min(w.reach, speed * w.rate * (age + w.phase * 30));
        const run = dist < w.reach ? 1 : 0, ph = (age * w.rate + w.phase * 20) * 0.55;
        up = run * 0.22 * Math.abs(Math.sin(ph)); pitch = run * 0.12 * Math.sin(ph * 2);
      } else {
        const P = hop.period / w.rate, t = age + w.phase * P, hops = Math.floor(t / P), u = Math.min(1, (t - hops * P) / hop.air), first = Math.floor(w.phase);
        const sm = u * u * (3 - 2 * u);
        const raw = (hops - first + sm) * hop.length;
        const arrived = raw >= w.reach;
        dist = Math.min(w.reach, raw);
        const air = u < 1 && !arrived, again = arrived && u < 1 && hash01(hops * 31 + i, seed) < 0.3; // arrived: still hops on the spot now and then
        if (air) { up = 4 * u * (1 - u) * hop.height; pitch = -0.45 * Math.cos(Math.PI * u); }
        else if (again) { up = 4 * u * (1 - u) * hop.height * 0.45; }
        else if (croak) puff = 1 + 0.16 * Math.max(0, Math.sin(f * 0.5 * w.rate + w.phase * 40));
      }
      const pop = Math.min(1, (age + 1) / 4), s = size * w.k * pop;
      E.set(pitch, w.yaw, 0); Q.setFromEuler(E);
      V.set(w.x + Math.sin(w.yaw) * dist, y0 + up * size, w.z + Math.cos(w.yaw) * dist);
      S.set(s * (1 + (puff - 1) * 0.5), s * puff, s);
      mesh.setMatrixAt(i, M.compose(V, Q, S));
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: mesh, update };
});

// ---------------------------------------------------------------- rocks (boulders that fall, bounce and roll)
// Rock k leaves `from` (+- spread) at frame start + k * every with `velocity` (studs per frame) and flies under
// gravity, bouncing on the ground and then rolling. The whole flight is recomputed from the frame: no state.
vfx.add("rocks", (p, seed) => {
  const n: number = p.count ?? 10, from = (p.from ?? [0, 30, -40]) as number[], spread = (p.spread ?? [12, 6, 8]) as number[];
  const vel = (p.velocity ?? [0, 0.1, 0.55]) as number[], vsp = (p.velocitySpread ?? [0.18, 0.15, 0.15]) as number[];
  const [rmin, rmax] = (p.size ?? [1.2, 2.6]) as number[], every: number = p.every ?? 7, start: number = p.start ?? 0;
  const G: number = p.gravity ?? 0.034, bounce: number = p.bounce ?? 0.42, keep: number = p.friction ?? 0.8, ground: number = p.ground ?? 0;
  const base = new THREE.IcosahedronGeometry(1, 0), pos = base.getAttribute("position");
  for (let i = 0; i < pos.count; i++) { // jitter by position so shared corners stay together
    const key = Math.round(pos.getX(i) * 91) * 7919 + Math.round(pos.getY(i) * 91) * 131 + Math.round(pos.getZ(i) * 91), k = 0.72 + 0.56 * hash01(key, seed);
    pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k, pos.getZ(i) * k);
  }
  base.computeVertexNormals();
  const col = new THREE.Color(p.color ?? "#6a5c58");
  const mesh = new THREE.InstancedMesh(base, new THREE.MeshStandardMaterial({ color: col, roughness: 0.95, flatShading: true, emissive: new THREE.Color(p.hot ?? "#ff5a14"), emissiveIntensity: p.glow ?? 0 }), n);
  mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false;
  const r = rng(seed + 61);
  const who = Array.from({ length: n }, (_, k) => {
    const j = () => r() * 2 - 1;
    return { t0: start + k * every + r() * every * 0.5, rad: rmin + r() * (rmax - rmin), p: [from[0] + j() * spread[0], from[1] + j() * spread[1], from[2] + j() * spread[2]],
      v: [vel[0] + j() * vsp[0], vel[1] + j() * vsp[1], vel[2] + j() * vsp[2]], spin: 0.04 + r() * 0.09, turn: r() * 6.28 };
  });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), T = new THREE.Quaternion(), axis = new THREE.Vector3(), V = new THREE.Vector3(), S = new THREE.Vector3();
  const update = (f: number) => {
    who.forEach((w, i) => {
      let age = f - w.t0;
      if (age < 0) { M.makeScale(0, 0, 0); mesh.setMatrixAt(i, M); return; }
      let [x, y, z] = w.p, [vx, vy, vz] = w.v, angle = 0;
      const floor = ground + w.rad * 0.75;
      for (let b = 0; b < 12; b++) {
        const hit = (vy + Math.sqrt(Math.max(0, vy * vy + 2 * G * Math.max(0, y - floor)))) / G;
        if (age <= hit) { x += vx * age; z += vz * age; y += vy * age - 0.5 * G * age * age; angle += w.spin * age; age = 0; break; }
        x += vx * hit; z += vz * hit; angle += w.spin * hit; age -= hit; y = floor;
        const down = G * hit - vy;
        vy = down * bounce; vx *= keep; vz *= keep;
        if (vy < 0.12) break;
      }
      if (age > 0) { // rolling to a stop
        const d = 0.985, run = (1 - Math.pow(d, age)) / (1 - d);
        x += vx * run; z += vz * run; y = floor; angle += (Math.hypot(vx, vz) * run) / w.rad;
      }
      axis.set(w.v[2], 0.15, -w.v[0]).normalize();
      Q.setFromAxisAngle(axis, angle); T.setFromAxisAngle(V.set(0, 1, 0), w.turn); Q.multiply(T);
      V.set(x, y, z); S.set(w.rad, w.rad * 0.86, w.rad);
      mesh.setMatrixAt(i, M.compose(V, Q, S));
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: mesh, update };
});

// ---------------------------------------------------------------- mound (a rocky hill or ledge to stand on)
// A craggy block with a flat top: `pos` [x, z], `top` [width, depth], `height`, `slope` (how much wider the foot is).
// Actors stand on it with y = height. `ramps`: [{ from: [x, y, z], to: [x, y, z], width }] sloping rock paths.
vfx.add("mound", (p, seed) => {
  const [x, z] = (p.pos ?? [0, -10]) as number[], [w, d] = (p.top ?? [12, 8]) as number[], h: number = p.height ?? 6, slope: number = p.slope ?? 0.9;
  const tex = (s: number, dark: string, light: string) => {
    const t = new THREE.CanvasTexture(noiseCanvas({ size: 256, seed: s, dark, light, baseCells: 9, octaves: 5, contrast: 1.5, grain: 0.35 }));
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.repeat.set(2, 2);
    return t;
  };
  const side = new THREE.MeshStandardMaterial({ map: tex(seed + 9, p.dark ?? "#2e2628", p.color ?? "#7a6864"), roughness: 0.95, flatShading: true });
  const g = new THREE.Group();
  const geo = new THREE.BoxGeometry(w, h, d, 9, 5, 7), pos = geo.getAttribute("position");
  for (let i = 0; i < pos.count; i++) {
    const px = pos.getX(i), py = pos.getY(i), pz = pos.getZ(i), t = (py + h / 2) / h; // 0 foot .. 1 top
    const key = Math.round(px * 17) * 7919 + Math.round(py * 17) * 131 + Math.round(pz * 17);
    const jit = (a: number) => (hash01(key + a, seed) - 0.5);
    const grow = 1 + slope * Math.pow(1 - t, 1.3), rough = t > 0.99 ? 0.25 : 1;
    pos.setXYZ(i, px * grow + jit(1) * 1.3 * rough, py + (t > 0.99 || t < 0.01 ? 0 : jit(2) * 0.9), pz * grow + jit(3) * 1.3 * rough);
  }
  geo.computeVertexNormals();
  const body = new THREE.Mesh(geo, side);
  body.position.set(x, h / 2 - 0.02, z); body.castShadow = body.receiveShadow = true;
  g.add(body);
  for (const ramp of (p.ramps ?? []) as { from: number[]; to: number[]; width?: number }[]) {
    const a = new THREE.Vector3(...(ramp.from as [number, number, number])), b = new THREE.Vector3(...(ramp.to as [number, number, number]));
    const len = a.distanceTo(b), steps = Math.max(2, Math.round(len / 2.2));
    for (let i = 0; i < steps; i++) { // stone steps along the path, their tops on the line from `from` to `to`
      const c = a.clone().lerp(b, (i + 0.5) / steps), thick = 1.1;
      const m = new THREE.Mesh(new THREE.BoxGeometry((ramp.width ?? 4) * (0.9 + 0.2 * hash01(i, seed + 3)), thick, (len / steps) * 1.25), side);
      m.position.set(c.x, Math.max(0.1, c.y - thick / 2), c.z); m.rotation.y = Math.atan2(b.x - a.x, b.z - a.z) + (hash01(i, seed + 4) - 0.5) * 0.15;
      m.castShadow = m.receiveShadow = true;
      g.add(m);
    }
  }
  return { object: g, update: () => {} };
});

// ---------------------------------------------------------------- ceilingBurst (a fire column punches through a ceiling)
// A patch of ceiling tiles and the extractor hood that sit still until `t0`, then fly up and out in a closed-form
// ballistic arc (nearest the middle first), with a bright sky plane behind them. Pair it with a set whose ceiling has a
// hole of the same size (hibachi `hole`). Params: pos [x, z] (hole centre), y (ceiling height), half (hole half-width),
// t0 (local frame of the break), tile (colour), hood { y, size: [w, h, d], pos: [x, z] } or null.
vfx.add("ceilingBurst", (p, seed) => {
  const [cx, cz] = (p.pos ?? [0, 0]) as [number, number], y = p.y ?? 14, half = p.half ?? 5, t0 = p.t0 ?? 30, N = 5, T = (half * 2) / N;
  const g = new THREE.Group();
  const tileMat = new THREE.MeshStandardMaterial({ color: p.tile ?? "#2a2430", roughness: 0.9, emissive: new THREE.Color(p.tile ?? "#2a2430"), emissiveIntensity: 0.3 });
  const parts: { m: THREE.Mesh; base: THREE.Vector3; v: THREE.Vector3; spin: THREE.Vector3; delay: number }[] = [];
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(T * 0.97, 0.5, T * 0.97), tileMat), x = cx - half + T * (i + 0.5), z = cz - half + T * (j + 0.5), d = Math.hypot(x - cx, z - cz), k = i * N + j;
    const out = new THREE.Vector3(x - cx, 0, z - cz).normalize().multiplyScalar(0.12 + 0.35 * hash01(k, seed));
    parts.push({ m, base: new THREE.Vector3(x, y - 0.25, z), v: out.setY(0.9 + 1.5 * hash01(k + 50, seed)), spin: new THREE.Vector3(hash01(k + 1, seed) - 0.5, hash01(k + 2, seed) - 0.5, hash01(k + 3, seed) - 0.5).multiplyScalar(0.5), delay: d * 0.5 + hash01(k + 9, seed) * 3 });
    g.add(m);
  }
  if (p.hood) {
    const [w, h, d] = p.hood.size as [number, number, number], [hx, hz] = (p.hood.pos ?? [cx, cz]) as [number, number];
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color: "#aeb4bc", metalness: 0.6, roughness: 0.35 }));
    parts.push({ m, base: new THREE.Vector3(hx, p.hood.y ?? y - 3, hz), v: new THREE.Vector3(0.05, 0.7, 0.1), spin: new THREE.Vector3(0.012, 0.02, 0.03), delay: 2 });
    g.add(m);
  }
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshBasicMaterial({ color: p.sky ?? "#8cc4f2", fog: false }));
  sky.rotation.x = Math.PI / 2; sky.position.set(cx, y + 30, cz);
  g.add(sky);
  const GRAV = 0.045;
  return {
    object: g,
    update: (f) => {
      for (const q of parts) {
        const age = Math.max(0, f - t0 - q.delay);
        q.m.position.copy(q.base).addScaledVector(q.v, age); q.m.position.y -= 0.5 * GRAV * age * age;
        q.m.rotation.set(q.spin.x * age, q.spin.y * age, q.spin.z * age);
        q.m.visible = age < 70 && q.m.position.y > -2;
      }
    },
  };
});

// ---------------------------------------------------------------- fireColumn (a wide, billowing column of fire)
// A stack of additive puffs from the base up to a height that follows `heightKeys` [{ f, h }] (linear in between; 0 hides it),
// re-jittered every frame like the flame jet: pale-yellow core at the foot, orange body, red tips. Params: pos [x, y, z]
// (base), radius (1.6), heightKeys, light (intensity, 20), reach (light distance, 30), gain (0.55).
vfx.add("fireColumn", (p, seed) => {
  const base = (p.pos ?? [0, 0, 0]) as [number, number, number], radius = p.radius ?? 1.6, gain = p.gain ?? 0.55, N = p.puffs ?? 44;
  const keys = (p.heightKeys ?? [{ f: 0, h: 6 }]) as { f: number; h: number }[], g = new THREE.Group();
  const puffs = Array.from({ length: N }, (_, i) => { const s = new THREE.Sprite(additive(i % 4 ? disc() : star(i), new THREE.Color())); g.add(s); return s; });
  const core = new THREE.Color("#fff6c0"), mid = new THREE.Color("#f6a040"), tip = new THREE.Color("#c83c30"), c = new THREE.Color();
  const light = new THREE.PointLight("#ffa040", 0, p.reach ?? 30, 2);
  g.add(light);
  const heightAt = (f: number) => {
    let h = keys[0].h;
    for (let i = 1; i < keys.length; i++) { const a = keys[i - 1], b = keys[i]; if (f >= a.f) h = a.h + (b.h - a.h) * Math.min(1, Math.max(0, (f - a.f) / Math.max(1, b.f - a.f))); }
    return f < keys[0].f ? keys[0].h : h;
  };
  return {
    object: g,
    update: (f) => {
      const h = heightAt(f), k = Math.floor(f), on = h > 0.05;
      light.intensity = on ? (p.light ?? 20) * (0.85 + 0.15 * Math.sin(f * 1.9 + seed)) : 0;
      light.position.set(base[0], base[1] + h * 0.45, base[2]);
      puffs.forEach((s, i) => {
        s.visible = on;
        const u = (i + hash01(i + k * 31, seed)) / N, spread = radius * (0.55 + 0.9 * u) * (1 + h * 0.03);
        s.position.set(base[0] + (hash01(i * 3 + k * 17, seed) - 0.5) * spread * 1.4 + Math.sin(u * 7 + f * 0.33 + seed) * radius * 0.35 * u,
          base[1] + u * h, base[2] + (hash01(i * 5 + k * 13, seed) - 0.5) * spread * 1.0);
        s.scale.setScalar(spread * (1.5 - 0.5 * u) * (0.75 + 0.5 * hash01(i + k * 7, seed)));
        const cf = p.coreFrac ?? 0.3; if (u < cf) c.copy(core).lerp(mid, u / cf); else c.copy(mid).lerp(tip, (u - cf) / (1 - cf));
        s.material.color.copy(c).multiplyScalar(gain * (1 - u * 0.55));
        s.material.rotation = hash01(i + k, seed) * 6.28;
      });
    },
  };
});

// ---------------------------------------------------------------- fairground (see swingRide.ts)
vfx.add("swingRide", (p) => buildSwingRide(p));
vfx.add("sparks", (p, seed) => buildSparks(p, seed));
vfx.add("basketball", (p) => buildBasketball(p));
vfx.add("hoop", (p) => buildHoop(p));
vfx.add("golfBall", (p) => buildGolfBall(p));
vfx.add("moon", (p, seed) => buildMoon(p, seed));
vfx.add("toad", (p) => buildToad(p));
vfx.add("grasshopper", (p) => buildGrasshopper(p));
vfx.add("junkStorm", (p, seed) => buildJunkStorm(p, seed));
vfx.add("garageParts", (p, seed) => buildGarageParts(p, seed));
vfx.add("butterfly", (p) => buildButterfly(p));
vfx.add("butterflySwarm", (p, seed) => buildButterflySwarm(p, seed));
vfx.add("balanceBike", (p) => buildBalanceBike(p));
vfx.add("beetle", (p) => buildBeetle(p));
vfx.add("bikeDust", (p) => buildBikeDust(p));
vfx.add("ufo", (p) => buildUfo(p));
vfx.add("tractorBeam", (p, seed) => buildTractorBeam(p, seed));
vfx.add("alien", (p) => buildAlien(p));
vfx.add("soundRings", (p) => buildSoundRings(p));
vfx.add("pupDog", (p) => buildPupDog(p));
vfx.add("kitten", (p) => buildKitten(p));
vfx.add("fishLine", (p) => buildFishLine(p));
vfx.add("sushi", (p) => buildSushi(p));
vfx.add("earSteam", (p, seed) => buildEarSteam(p, seed));
vfx.add("birthdayCake", (p) => buildBirthdayCake(p));
vfx.add("fartPuff", (p, seed) => buildFartPuff(p, seed));
vfx.add("gasFlash", (p) => buildGasFlash(p));
vfx.add("houseBlast", (p, seed) => buildHouseBlast(p, seed));
vfx.add("fish", (p) => buildFish(p));
vfx.add("carp", (p) => buildCarp(p));
vfx.add("softServe", (p) => buildSoftServeFx(p));
vfx.add("povHand", (p) => buildPovHand(p));
vfx.add("splash", (p, seed) => buildSplash(p, seed));
vfx.add("ripples", (p) => buildRipples(p));
vfx.add("walkers", (p) => buildWalkers(p));
vfx.add("tears", (p, seed) => buildTears(p, seed));
vfx.add("bubbles", (p, seed) => buildBubbles(p, seed));
vfx.add("popFlash", (p) => buildPopFlash(p));
vfx.add("strawBurst", (p, seed) => buildStrawBurst(p, seed));
vfx.add("blinker", (p) => buildBlinker(p));
vfx.add("scraps", (p, seed) => buildScraps(p, seed));
vfx.add("worldAnchor", () => buildWorldAnchor());
vfx.add("openPants", (p) => buildOpenPants(p));
vfx.add("swingSeat", (p) => buildSwingSeat(p));
vfx.add("tireTracks", (p) => buildTireTracks(p));
vfx.add("woodChips", (p, seed) => buildWoodChips(p, seed));
vfx.add("puffs", (p, seed) => buildPuffs(p, seed));

vfx.add("balloon", (p) => buildBalloon(p));
vfx.add("airStream", (p, seed) => buildAirStream(p, seed));
vfx.add("fallingBoxes", (p) => buildFallingBoxes(p));

// funny-remix backyard fails
vfx.add("brickHouse", (p) => buildBrickHouse(p));
vfx.add("resistanceBand", (p) => buildResistanceBand(p));
vfx.add("rubble", (p, seed) => buildRubble(p, seed));
vfx.add("hammock", (p) => buildHammock(p));
vfx.add("yardLoose", (p) => buildYardLoose(p));
vfx.add("windGust", (p, seed) => buildWindGust(p, seed));

// funny-ball-sky
vfx.add("soccerBall", (p) => buildSoccerBall(p));
vfx.add("bowlLamp", (p, seed) => buildBowlLamp(p, seed));
vfx.add("headShard", (p) => buildHeadShard(p));
vfx.add("armchair", (p) => buildArmchair(p));
vfx.add("teacup", (p) => buildTeacup(p));
vfx.add("birds", (p, seed) => buildBirds(p, seed));
vfx.add("punchCloud", (p, seed) => buildPunchCloud(p, seed));
vfx.add("shockRing", (p) => buildShockRing(p));
vfx.add("splinters", (p, seed) => buildSplinters(p, seed));

// funny-remix field fails
import { buildCrookedStick, buildSandBall, buildSandBits, buildShirtPull, buildStickTree } from "./field";
vfx.add("crookedStick", (p) => buildCrookedStick(p));
vfx.add("stickTree", (p) => buildStickTree(p));
vfx.add("sandBall", (p) => buildSandBall(p));
vfx.add("sandBits", (p) => buildSandBits(p));

// funny-remix milk bag
import { buildBigCookie, buildFloatChairs, buildMilkBag, buildMilkBurst, buildMilkFace, buildMilkFlood, buildMilkJet, buildRaftTable, buildToyTrumpet } from "./milk";
vfx.add("milkBag", (p) => buildMilkBag(p));
vfx.add("milkBurst", (p, seed) => buildMilkBurst(p, seed));
vfx.add("milkJet", (p, seed) => buildMilkJet(p, seed));
vfx.add("milkFlood", (p, seed) => buildMilkFlood(p, seed));
vfx.add("milkFace", (p, seed) => buildMilkFace(p, seed));
vfx.add("toyTrumpet", (p) => buildToyTrumpet(p));
vfx.add("bigCookie", (p) => buildBigCookie(p));
vfx.add("floatChairs", (p) => buildFloatChairs(p));
vfx.add("raftTable", (p, seed) => buildRaftTable(p, seed));
vfx.add("shirtPull", (p) => buildShirtPull(p));

// aura zero
vfx.add("auraTag", (p, seed) => buildAuraTag(p));
vfx.add("popText", (p, seed) => buildPopText(p));
vfx.add("ding", (p, seed) => buildDing(p, seed));
vfx.add("burst", (p, seed) => buildBurst(p, seed));
vfx.add("trayFly", (p, seed) => buildTrayFly(p));
vfx.add("spaghetti", (p, seed) => buildSpaghetti(p, seed));
vfx.add("pigeon", (p, seed) => buildPigeon(p));
vfx.add("scanner", (p, seed) => buildScanner(p));
vfx.add("skyZeros", (p, seed) => buildSkyZeros(p));
vfx.add("giantZero", (p, seed) => buildGiantZero(p));
vfx.add("snack", (p, seed) => buildSnack(p));
vfx.add("banana", (p, seed) => buildBanana(p));
vfx.add("roofOpen", (p, seed) => buildRoofOpen(p));

// grandma soup
vfx.add("soupCart", (p, seed) => buildSoupCart(p, seed));
vfx.add("soupPot", (p, seed) => buildSoupPot(p, seed));
vfx.add("soupBowl", (p, seed) => buildSoupBowl(p, seed));
vfx.add("recipeCard", (p) => buildRecipeCard(p));
vfx.add("pocketRock", (p, seed) => buildPocketRock(p, seed));
vfx.add("ladle", (p) => buildLadle(p));
vfx.add("plane", (p) => buildPlane(p));
vfx.add("sponge", (p, seed) => buildSponge(p, seed));

// cookie trade
import { buildBigFish, buildBigKey, buildBlackCar, buildChefHat, buildCookie, buildFishingRod, buildFridge, buildGate, buildGiantCake, buildGoldenEgg, buildHen, buildJacket, buildScooter, buildSneaker } from "./cookie";
vfx.add("cookie", (p, seed) => buildCookie(p, seed));
vfx.add("sneaker", (p) => buildSneaker(p));
vfx.add("fishingRod", (p) => buildFishingRod(p));
vfx.add("chefHat", (p) => buildChefHat(p));
vfx.add("giantCake", (p, seed) => buildGiantCake(p, seed));
vfx.add("pinkScooter", (p) => buildScooter(p));
vfx.add("hen", (p) => buildHen(p));
vfx.add("goldenEgg", (p, seed) => buildGoldenEgg(p, seed));
vfx.add("bigKey", (p, seed) => buildBigKey(p, seed));
vfx.add("goldGate", (p) => buildGate(p));
vfx.add("fridge", (p) => buildFridge(p));
vfx.add("blackCar", (p) => buildBlackCar(p));
vfx.add("jacket", (p) => buildJacket(p));
vfx.add("bigFish", (p) => buildBigFish(p));

// teste-hydrogen: donkey & carrot
import { buildCarrot, buildDonkey } from "./donkey";
vfx.add("donkey", (p) => buildDonkey(p));
vfx.add("carrot", (p) => buildCarrot(p));

// Studio Empire series
import { buildSeConfetti, buildSeDebris, buildSeFire, buildSeProp, buildSeRays, buildSeSmoke } from "./empire";
vfx.add("seRays", (p, seed) => buildSeRays(p, seed));
vfx.add("seProp", (p) => buildSeProp(p));
vfx.add("seConfetti", (p, seed) => buildSeConfetti(p, seed));
vfx.add("seDebris", (p, seed) => buildSeDebris(p, seed));
vfx.add("seSmoke", (p, seed) => buildSeSmoke(p, seed));
vfx.add("seFire", (p, seed) => buildSeFire(p, seed));

// teste-neon: upgraded donkey & carrot
import { buildCarrotNeon, buildDonkeyNeon } from "./donkeyNeon";
vfx.add("donkeyNeon", (p) => buildDonkeyNeon(p));
vfx.add("carrotNeon", (p) => buildCarrotNeon(p));

// funny-stuck-ball: outdoor park hoop, slide sandal & thrown court props
import { buildCourtProp, buildOutdoorHoop, buildSlipper } from "./stuckCourt";
vfx.add("outdoorHoop", (p) => buildOutdoorHoop(p));
vfx.add("slipper", (p) => buildSlipper(p));
vfx.add("courtProp", (p) => buildCourtProp(p));

// secret-closet: closet door, glowing level sign, purple/gold barrier, portal flash & hero props
import {
  buildClosetDoor,
  buildCrookedFrame,
  buildFloatChair,
  buildForceBarrier,
  buildGoldKeychain,
  buildHotPizza,
  buildLevelExpand,
  buildLevelSign,
  buildMilkshakeCup,
  buildMopProp,
  buildNapkinProp,
  buildPhotoPhone,
  buildPortalFlash,
  buildSchoolBooks,
  buildSchoolChair,
  buildSodaSpill,
} from "./secretCloset";
vfx.add("closetDoor", (p) => buildClosetDoor(p));
vfx.add("levelSign", (p) => buildLevelSign(p));
vfx.add("forceBarrier", (p, seed) => buildForceBarrier(p, seed));
vfx.add("portalFlash", (p, seed) => buildPortalFlash(p, seed));
vfx.add("levelExpand", (p, seed) => buildLevelExpand(p, seed));
vfx.add("schoolChair", (p) => buildSchoolChair(p));
vfx.add("mopProp", (p) => buildMopProp(p));
vfx.add("crookedFrame", (p) => buildCrookedFrame(p));
vfx.add("sodaSpill", (p, seed) => buildSodaSpill(p, seed));
vfx.add("napkinProp", (p) => buildNapkinProp(p));
vfx.add("milkshakeCup", (p) => buildMilkshakeCup(p));
vfx.add("schoolBooks", (p) => buildSchoolBooks(p));
vfx.add("goldKeychain", (p) => buildGoldKeychain(p));
vfx.add("hotPizza", (p, seed) => buildHotPizza(p, seed));
vfx.add("floatChair", (p) => buildFloatChair(p));
vfx.add("photoPhone", (p) => buildPhotoPhone(p));

// funny-choco-pool: foil choco bag, ceramic milk pitcher, macro bag closeup, pink donut floatie, pool milk/balls/splashes
import {
  buildChocoBag,
  buildChocoBagCloseup,
  buildChocoBallSingle,
  buildChocoPoolFill,
  buildDonutFloat,
  buildMilkPitcher,
} from "./chocoPool";
vfx.add("chocoBag", (p) => buildChocoBag(p));
vfx.add("milkPitcher", (p) => buildMilkPitcher(p));
vfx.add("chocoBagCloseup", (p) => buildChocoBagCloseup(p));
vfx.add("donutFloat", (p) => buildDonutFloat(p));
vfx.add("chocoPoolFill", (p, seed) => buildChocoPoolFill(p, seed));
vfx.add("chocoBallSingle", (p) => buildChocoBallSingle(p));

// dog-overtook-car: Empire Cinema G-Wagon SUV, spinning spare-tire dog cage & billowing tire dust/turbo sparks
import { buildEmpireSuv, buildRoadDust, buildTireDogCage } from "./dogCar";
vfx.add("empireSuv", (p) => buildEmpireSuv(p));
vfx.add("tireDogCage", (p) => buildTireDogCage(p));
vfx.add("roadDust", (p, seed) => buildRoadDust(p, seed));


// funny-parkour-wall: folded takeout bag, animated 20th-floor sliding window, sneaker dust puffs & comic whistle waves
import { makeSlidingWindow, makeTakeoutBag, makeWallDust, makeWhistleWaves } from "./parkourProps";
vfx.add("takeoutBag", (p) => makeTakeoutBag(p));
vfx.add("slidingWindow", (p) => makeSlidingWindow(p));
vfx.add("wallDust", (p, seed) => makeWallDust(p, seed));
vfx.add("whistleWaves", (p) => makeWhistleWaves(p));

// funny-mouse-fan: Pixar SDF cartoon mouse (+ Swiss cheese), 5-blade animated ceiling fan (+ blade anchor), and PBR microfiber mop
import { buildCartoonMouse, buildCeilingFan, buildCinemaMop } from "./mouseFan";
vfx.add("cartoonMouse", (p) => buildCartoonMouse(p));
vfx.add("ceilingFan", (p) => buildCeilingFan(p));
vfx.add("cinemaMop", (p) => buildCinemaMop(p));

// funny-my-precious: Halloween pumpkin keychain, 4-tier rotating keychain display rack & golden angelic light rays
import { buildAngelicRays, buildKeychainRack, buildPumpkinKeychain } from "./keychainProps";
vfx.add("pumpkinKeychain", (p) => buildPumpkinKeychain(p));
vfx.add("keychainRack", (p) => buildKeychainRack(p));
vfx.add("angelicRays", (p) => buildAngelicRays(p));

// funny-paint-hole: Roblox spawn pad with forcefield shimmer, chalky pit dust bursts, volumetric pit sun shaft & spilled paint bucket prop
import { buildPaintBucketProp, buildPitDust, buildSpawnPad, buildSunShaft } from "./paintHole";
vfx.add("spawnPad", (p) => buildSpawnPad(p));
vfx.add("pitDust", (p, seed) => buildPitDust(p, seed));
vfx.add("sunShaft", (p, seed) => buildSunShaft(p, seed));
vfx.add("paintBucketProp", (p) => buildPaintBucketProp(p));

// funny-grandpa-ramp: realistic sunlit fjord water, foaming cinema splash, metallic gold trophy & star sparkles
import { buildCinemaSplash, buildFjordWater, buildGoldenTrophy, buildGoldSparkles } from "./fjordProps";
vfx.add("fjordWater", (p) => buildFjordWater(p));
vfx.add("cinemaSplash", (p, seed) => buildCinemaSplash(p, seed));
vfx.add("goldenTrophy", (p) => buildGoldenTrophy(p));
vfx.add("goldSparkles", (p, seed) => buildGoldSparkles(p, seed));

// funny-egg-catch: sculpted rolling/cracking egg + yolk splat, 12-egg carton toss/scatter, island smash burst & dive speed streaks
import { buildDiveStreaks, buildEggCarton, buildHeroEgg, buildIslandSmash } from "./eggCatch";
vfx.add("heroEgg", (p, seed) => buildHeroEgg(p, seed));
vfx.add("eggCarton", (p, seed) => buildEggCarton(p, seed));
vfx.add("islandSmash", (p, seed) => buildIslandSmash(p, seed));
vfx.add("diveStreaks", (p, seed) => buildDiveStreaks(p, seed));

// funny-skeleton-backflip: airport X-ray skeleton kiosk, articulated 3D cartoon skeleton & Empire rolling suitcase
import { buildCartoonSkeleton, buildRollingSuitcase, buildSkeletonKiosk } from "./airport";
vfx.add("skeletonKiosk", (p) => buildSkeletonKiosk(p));
vfx.add("cartoonSkeleton", (p) => buildCartoonSkeleton(p));
vfx.add("rollingSuitcase", (p) => buildRollingSuitcase(p));
