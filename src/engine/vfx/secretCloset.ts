// Effects & hero props for "My Secret Closet Upgraded Every Time Kyle Bullied Me":
// - closetDoor: hinged broom-closet door (rusty school / white Nana) with dramatic kick-open & close animation
// - levelSign: crisp glowing 3D plaque above the door (LEVEL 0..999,999, KINDNESS ONLY, PURE KINDNESS BONUS)
// - forceBarrier: translucent hex-grid purple (or gold) energy barrier — depthWrite:false + AdditiveBlending = ZERO dark AO!
//   Includes exact hitPoint impact ripple + electric sparks on BONK, and smooth sparkle-dissolve on meltAt!
// - portalFlash: dramatic golden-purple light flare + wind-streak particles bursting from the open doorway
// - levelExpand: expanding purple-gold magic rings & stars on every LEVEL UP DING
// - Hero props: schoolChair, mopProp, crookedFrame, sodaSpill, napkinProp, milkshakeCup,
//   schoolBooks, goldKeychain, hotPizza, floatChair, photoPhone
// All stateless (f + seed only).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { softDiscTexture } from "../tex/textures";
import type { Vfx } from ".";

type P = Record<string, any>;
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (t: number) => { const x = clamp01(t); return x * x * (3 - 2 * x); };
const backOut = (t: number) => { const x = clamp01(t) - 1; return 1 + 2.7 * x * x * x + 1.7 * x * x; };
const V = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]);
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const flat = (color: string, glow = 0.08, roughness = 0.6, metalness = 0) =>
  std({ color, roughness, metalness, emissive: color, emissiveIntensity: glow });
const put = (p: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], x = 0, y = 0, z = 0, cast = true) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; p.add(o); return o;
};
const rbox = (p: THREE.Object3D, m: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, r = 0.06, cast = true) =>
  put(p, new RoundedBoxGeometry(w, h, d, 2, Math.min(r, Math.min(w, h, d) / 2.05)), m, x, y, z, cast);
const cyl = (p: THREE.Object3D, m: THREE.Material, r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 20, cast = true) =>
  put(p, new THREE.CylinderGeometry(r0, r1, h, seg), m, x, y, z, cast);

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const hands = (g: THREE.Object3D) => g.userData.hands as THREE.Vector3[] | undefined;
const handPos = (g: THREE.Object3D, fallback: number[]) => {
  const hs = hands(g);
  if (!hs?.length) return V(fallback);
  return hs.reduce((a, h) => a.add(h), new THREE.Vector3()).divideScalar(hs.length);
};
const shown = (f: number, p: P) => f >= (p.at ?? 0) && (p.hideAt === undefined || f < p.hideAt);

let SOFT_DISC: THREE.Texture | null = null;
const discTex = () => (SOFT_DISC ??= softDiscTexture(128, 0.05));

// ------------------------------------------------------------------ 1. CLOSET DOOR
export const buildClosetDoor = (p: P): Vfx => {
  const root = new THREE.Group();
  const [px, py, pz] = (p.pos ?? [0, 0, -0.1]) as [number, number, number];
  const W = p.width ?? 3.8, H = p.height ?? 8.4;
  const hingeLeft = (p.hinge ?? "left") === "left";
  const pivot = new THREE.Group();
  pivot.position.set(px + (hingeLeft ? -W / 2 : W / 2), py, pz);
  root.add(pivot);

  const leaf = new THREE.Group();
  leaf.position.set(hingeLeft ? W / 2 : -W / 2, H / 2, 0);
  pivot.add(leaf);

  const isNana = p.style === "nana";
  const doorTex = canvasTex(512, 1024, (g) => {
    const r = rng(isNana ? 611 : 601);
    g.fillStyle = isNana ? "#f5efe2" : "#7c5838";
    g.fillRect(0, 0, 512, 1024);
    for (let i = 0; i < 240; i++) {
      g.strokeStyle = isNana ? "rgba(180,165,140,0.16)" : "rgba(45,26,12,0.22)";
      g.lineWidth = 1 + r() * 3;
      const x = r() * 512;
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (r() - 0.5) * 18, 1024); g.stroke();
    }
    if (!isNana) {
      // subtle wear / scratches near bottom kick area
      g.fillStyle = "rgba(40,28,16,0.26)";
      g.fillRect(0, 860, 512, 164);
      // small worn "BROOM CLOSET" metal nameplate
      g.fillStyle = "#524a42"; g.fillRect(106, 220, 300, 66);
      g.strokeStyle = "#8a7e70"; g.lineWidth = 5; g.strokeRect(106, 220, 300, 66);
      g.fillStyle = "#e8dcc4"; g.font = `900 30px "Arial Black", Arial`; g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText("BROOM CLOSET", 256, 254);
    }
  });
  const woodMat = std({ map: doorTex, roughness: isNana ? 0.52 : 0.78 });
  const trimMat = flat(isNana ? "#e6dfd0" : "#5a3d24", 0.04, 0.7);
  const metalMat = flat(isNana ? "#e8be48" : "#9aa0aa", 0.08, 0.3, 0.72);

  // Main door slab
  rbox(leaf, woodMat, W, H, 0.28, 0, 0, 0, 0.04, true);
  // Recessed decorative panels (front & back)
  for (const sz of [-0.15, 0.15]) {
    rbox(leaf, trimMat, W * 0.7, H * 0.28, 0.06, 0, -H * 0.22, sz, 0.03, false);
    if (isNana) rbox(leaf, trimMat, W * 0.7, H * 0.34, 0.06, 0, H * 0.22, sz, 0.03, false);
    else {
      // louvered vent slats on school broom closet door
      for (let i = 0; i < 6; i++)
        rbox(leaf, flat("#2c2016", 0.02, 0.8), W * 0.56, 0.14, 0.08, 0, H * 0.06 - i * 0.28, sz, 0.02, false);
    }
  }
  // Doorknob on latch side (both sides of door)
  const kx = hingeLeft ? W * 0.38 : -W * 0.38;
  for (const sz of [-0.26, 0.26]) {
    cyl(leaf, metalMat, 0.16, 0.16, 0.1, kx, -0.35, sz * 0.62, 14, false).rotation.x = Math.PI / 2;
    put(leaf, new THREE.SphereGeometry(0.22, 14, 10), metalMat, kx, -0.35, sz, false);
  }
  // Hinges on hinge side
  const hx = hingeLeft ? -W * 0.49 : W * 0.49;
  for (const hy of [-2.8, 0, 2.8]) cyl(leaf, metalMat, 0.08, 0.08, 0.55, hx, hy, 0.16, 10, false);

  const openAngle = ((p.openAngle ?? (hingeLeft ? 112 : -112)) * Math.PI) / 180;
  const closedAngle = ((p.closedAngle ?? 0) * Math.PI) / 180;

  return {
    object: root,
    update: (f) => {
      let a = p.startOpen ? openAngle : closedAngle;
      if (p.openAt !== undefined && f >= p.openAt) {
        const dur = p.openDur ?? (p.kick ? 9 : 20);
        const u = clamp01((f - p.openAt) / dur);
        if (p.kick) {
          // Dramatic kick slam open with crisp bounce at the end!
          const swing = u < 0.72 ? smooth(u / 0.72) * 1.07 : 1.07 - 0.07 * Math.sin(((u - 0.72) / 0.28) * Math.PI * 1.5) * (1 - (u - 0.72) / 0.28);
          a = closedAngle + (openAngle - closedAngle) * swing;
        } else {
          a = closedAngle + (openAngle - closedAngle) * smooth(u);
        }
      }
      if (p.closeAt !== undefined && f >= p.closeAt) {
        const u = smooth((f - p.closeAt) / (p.closeDur ?? 12));
        a = openAngle + (closedAngle - openAngle) * u;
      }
      pivot.rotation.y = a;
    },
  };
};

// ------------------------------------------------------------------ 2. GLOWING LEVEL SIGN (above door — zero AO smears!)
type SignTheme = "rusty" | "purpleGold" | "gold";
const makeSignCanvas = (main: string, sub: string, theme: SignTheme) => {
  const c = document.createElement("canvas");
  c.width = 1024; c.height = 384;
  const g = c.getContext("2d")!;
  if (theme === "rusty") {
    const r = rng(77);
    g.fillStyle = "#4c3f35"; g.fillRect(0, 0, 1024, 384);
    for (let i = 0; i < 600; i++) {
      g.fillStyle = r() < 0.5 ? "rgba(128,64,28,0.28)" : "rgba(30,22,16,0.22)";
      g.fillRect(r() * 1024, r() * 384, 8 + r() * 28, 6 + r() * 20);
    }
    g.strokeStyle = "#8a684a"; g.lineWidth = 22; g.strokeRect(14, 14, 996, 356);
  } else if (theme === "gold") {
    const gr = g.createLinearGradient(0, 0, 1024, 384);
    gr.addColorStop(0, "#3a2408"); gr.addColorStop(0.5, "#6b430e"); gr.addColorStop(1, "#3a2408");
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 384);
    g.strokeStyle = "#ffe066"; g.lineWidth = 24; g.strokeRect(16, 16, 992, 352);
  } else {
    const gr = g.createLinearGradient(0, 0, 1024, 384);
    gr.addColorStop(0, "#240840"); gr.addColorStop(0.5, "#4e1482"); gr.addColorStop(1, "#240840");
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 384);
    g.strokeStyle = "#ffd23c"; g.lineWidth = 24; g.strokeRect(16, 16, 992, 352);
    g.strokeStyle = "#c070ff"; g.lineWidth = 8; g.strokeRect(36, 36, 952, 312);
  }
  g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
  // Big LEVEL text
  let px = sub ? 148 : 176;
  g.font = `900 ${px}px "Arial Black", Arial, sans-serif`;
  while (g.measureText(main).width > 910 && px > 40) g.font = `900 ${(px -= 6)}px "Arial Black", Arial, sans-serif`;
  const cy = sub ? 148 : 196;
  g.lineWidth = 18; g.strokeStyle = "#12081c"; g.strokeText(main, 512, cy);
  g.fillStyle = theme === "rusty" ? "#dcd0b8" : "#ffe052";
  g.fillText(main, 512, cy);
  if (sub) {
    let spx = 76;
    g.font = `900 ${spx}px "Arial Black", Arial, sans-serif`;
    while (g.measureText(sub).width > 900 && spx > 24) g.font = `900 ${(spx -= 4)}px "Arial Black", Arial, sans-serif`;
    g.lineWidth = 12; g.strokeStyle = "#12081c"; g.strokeText(sub, 512, 286);
    g.fillStyle = theme === "rusty" ? "#b8a894" : "#ffffff";
    g.fillText(sub, 512, 286);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};

export const buildLevelSign = (p: P): Vfx => {
  const g = new THREE.Group();
  const [px, py, pz] = (p.pos ?? [0, 9.75, 0.22]) as [number, number, number];
  g.position.set(px, py, pz);
  const W = p.width ?? 4.9, H = p.height ?? 1.85;

  // Solid slim backing box (no transparent depth bugs)
  const backing = rbox(g, flat("#1e1030", 0.08, 0.5, 0.35), W + 0.2, H + 0.2, 0.22, 0, 0, -0.14, 0.06, false);

  const states: [number, string, string, SignTheme][] = p.states ?? [[0, p.text ?? "LEVEL 999", p.sub ?? "PENTHOUSE", (p.theme ?? "purpleGold") as SignTheme]];
  const planes = states.map(([, m, s, th]) => {
    const tex = makeSignCanvas(m, s, th);
    // MeshBasicMaterial with toneMapped:false keeps letters razor-sharp and bright regardless of lighting angle!
    const pl = new THREE.Mesh(
      new THREE.PlaneGeometry(W, H),
      new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }),
    );
    pl.position.set(0, 0, 0.02);
    g.add(pl);
    return { pl, th };
  });

  // Subtle additive halo behind sign — depthWrite:false so ZERO dark AO patches!
  const haloMat = new THREE.SpriteMaterial({
    map: discTex(),
    color: new THREE.Color("#b45eff"),
    transparent: true,
    opacity: 0.45,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
  });
  const halo = new THREE.Sprite(haloMat);
  halo.position.set(0, 0, -0.05);
  halo.scale.set(W * 1.65, H * 2.1, 1);
  g.add(halo);

  // Optional glowing sub-bar: KINDNESS ONLY (or PURE KINDNESS BONUS!)
  let subBar: THREE.Mesh | null = null;
  if (p.kindnessAt !== undefined || p.subBarText) {
    const label = p.subBarText ?? "KINDNESS ONLY";
    const subTex = canvasTex(768, 160, (c) => {
      c.fillStyle = "#2b0c4a"; c.fillRect(0, 0, 768, 160);
      c.strokeStyle = "#ffd23c"; c.lineWidth = 14; c.strokeRect(10, 10, 748, 140);
      let spx = 68;
      c.font = `900 ${spx}px "Arial Black", Arial`;
      while (c.measureText(label).width > 690 && spx > 26) c.font = `900 ${(spx -= 4)}px "Arial Black", Arial`;
      c.textAlign = "center"; c.textBaseline = "middle";
      c.lineWidth = 10; c.strokeStyle = "#12081c"; c.strokeText(label, 384, 84);
      c.fillStyle = "#ffe052"; c.fillText(label, 384, 84);
    });
    subBar = new THREE.Mesh(new THREE.PlaneGeometry(W * 0.88, 0.78), new THREE.MeshBasicMaterial({ map: subTex, toneMapped: false }));
    subBar.position.set(0, -H / 2 - 0.48, 0.08);
    g.add(subBar);
  }

  return {
    object: g,
    update: (f) => {
      let idx = 0;
      for (let i = 0; i < states.length; i++) if (f >= states[i][0]) idx = i;
      const since = f - states[idx][0];
      const pop = idx > 0 ? Math.max(0.01, backOut(since / 10)) : 1.0;
      g.scale.setScalar(pop);
      const th = planes[idx].th;
      planes.forEach((item, i) => { item.pl.visible = i === idx; });
      (backing.material as THREE.MeshStandardMaterial).color.set(th === "rusty" ? "#3a3028" : th === "gold" ? "#4e340c" : "#220a3c");
      halo.visible = th !== "rusty";
      if (halo.visible) {
        haloMat.color.set(th === "gold" ? "#ffd24a" : "#b85cff");
        haloMat.opacity = 0.35 + 0.14 * Math.sin(f * 0.14) + (since < 16 && idx > 0 ? 0.35 * (1 - since / 16) : 0);
      }
      if (subBar) {
        const kt = f - (p.kindnessAt ?? 0);
        subBar.visible = kt >= 0 && (p.subBarHideAt === undefined || f < p.subBarHideAt);
        if (subBar.visible) {
          const k = Math.max(0.01, backOut(kt / 9));
          subBar.scale.set(k, k, 1);
        }
      }
    },
  };
};

// ------------------------------------------------------------------ 3. FORCE BARRIER (PURPLE / GOLD — ZERO DARK AO!)
export const buildForceBarrier = (p: P, seed: number): Vfx => {
  const g = new THREE.Group();
  const [px, py, pz] = (p.pos ?? [0, 4.2, 0.05]) as [number, number, number];
  const W = p.width ?? 3.8, H = p.height ?? 8.4;
  g.position.set(px, py, pz);

  const isGold = p.theme === "gold";
  const cCore = new THREE.Color(isGold ? "#fff4b0" : "#e8b4ff");
  const cMid = new THREE.Color(isGold ? "#ffb820" : "#a03cff");
  const cEdge = new THREE.Color(isGold ? "#ffe670" : "#ffd24c");

  // Custom procedural hex-grid + Fresnel edge + impact ripple + melt-dissolve shader
  // CRITICAL: transparent:true, depthWrite:false, AdditiveBlending => NEVER writes to depth buffer => ZERO dark AO patch!
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    fog: false,
    toneMapped: false,
    uniforms: {
      uT: { value: 0 },
      uBaseAlpha: { value: p.opacity ?? 0.42 },
      uHitTime: { value: -10 },
      uHitUV: { value: new THREE.Vector2(...(p.hitUV ?? [0.5, 0.56])) },
      uMelt: { value: 0 },
      uCore: { value: cCore },
      uMid: { value: cMid },
      uEdge: { value: cEdge },
      uAspect: { value: W / H },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uT, uBaseAlpha, uHitTime, uMelt, uAspect;
      uniform vec2 uHitUV;
      uniform vec3 uCore, uMid, uEdge;
      varying vec2 vUv;

      float hexDist(vec2 p) {
        p = abs(p);
        return max(dot(p, normalize(vec2(1.0, 1.73205))), p.x);
      }
      float hexGrid(vec2 uv) {
        vec2 r = vec2(1.0, 1.73205);
        vec2 h = r * 0.5;
        vec2 a = mod(uv, r) - h;
        vec2 b = mod(uv - h, r) - h;
        vec2 gv = dot(a, a) < dot(b, b) ? a : b;
        float d = 0.5 - hexDist(gv);
        return smoothstep(0.06, 0.0, d);
      }

      void main() {
        // Melt dissolve from center & top downward
        float nWave = 0.08 * sin(vUv.x * 16.0 + uT * 4.0) + 0.06 * cos(vUv.y * 12.0 - uT * 3.0);
        float meltEdge = 1.0 - vUv.y + nWave;
        if (uMelt > 0.001 && meltEdge < uMelt * 1.25) discard;
        float meltGlow = uMelt > 0.001 ? smoothstep(0.16, 0.0, abs(meltEdge - uMelt * 1.25)) * (1.0 - smoothstep(0.88, 1.0, uMelt)) : 0.0;

        // Hexagonal energy grid
        vec2 pUv = vec2(vUv.x * uAspect, vUv.y) * 9.5;
        float hex = hexGrid(pUv + vec2(0.0, -uT * 0.35));

        // Edge frame glow (doorframe contact)
        float dx = min(vUv.x, 1.0 - vUv.x);
        float dy = min(vUv.y, 1.0 - vUv.y);
        float edge = smoothstep(0.16, 0.0, min(dx, dy));

        // Gentle moving diagonal shimmer
        float scan = 0.5 + 0.5 * sin((vUv.y * 9.0 - vUv.x * 4.0) - uT * 3.2);

        // Impact ripple & hotspot at exact BONK point (tuned crisp — zero white bloom blowout!)
        vec2 dHit = (vUv - uHitUV) * vec2(uAspect, 1.0);
        float dist = length(dHit);
        float ripple = 0.0;
        float impactCore = 0.0;
        if (uHitTime >= 0.0 && uHitTime < 1.2) {
          float rad = uHitTime * 1.15;
          float fade = exp(-uHitTime * 3.0);
          ripple = smoothstep(0.08, 0.0, abs(dist - rad)) * fade * 0.95;
          ripple += smoothstep(0.05, 0.0, abs(dist - rad * 0.55)) * fade * 0.55;
          impactCore = exp(-dist * 9.0) * exp(-uHitTime * 5.0) * 0.72;
        }

        float alpha = uBaseAlpha * (0.16 + 0.48 * hex + 0.62 * edge + 0.14 * scan);
        alpha += ripple * 0.52 + impactCore * 0.48 + meltGlow * 0.65;
        alpha = clamp(alpha * (1.0 - smoothstep(0.85, 1.0, uMelt)), 0.0, 0.88);

        vec3 col = mix(uMid, uEdge, clamp(edge * 0.85 + meltGlow, 0.0, 1.0));
        col = mix(col, uCore, clamp(hex * 0.3 + ripple * 0.6 + impactCore * 0.7 + meltGlow * 0.6, 0.0, 0.85));
        gl_FragColor = vec4(col * alpha * 0.88, alpha);
      }
    `,
  });

  const pane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), mat);
  pane.renderOrder = 15;
  g.add(pane);

  // Impact & melt floating sparks (sprites with depthWrite:false, AdditiveBlending)
  const r = rng(seed + 19);
  const sparkMat = new THREE.SpriteMaterial({
    map: discTex(),
    color: new THREE.Color(isGold ? "#ffe46a" : "#ffd24c"),
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    toneMapped: false,
  });
  const sparks = Array.from({ length: 28 }, (_, i) => {
    const s = new THREE.Sprite(sparkMat.clone());
    s.renderOrder = 16;
    g.add(s);
    const a = (i / 28) * Math.PI * 2 + (r() - 0.5) * 0.4;
    return {
      s,
      a,
      sp: 0.12 + r() * 0.24,
      mx: (r() - 0.5) * W * 0.9,
      my: (r() - 0.5) * H * 0.85,
      size: 0.28 + r() * 0.42,
      col: i % 2 === 0 ? (isGold ? "#fff4a0" : "#ffd24c") : (isGold ? "#ffaa20" : "#d070ff"),
    };
  });

  return {
    object: g,
    update: (f) => {
      g.visible = shown(f, p);
      if (!g.visible) return;
      mat.uniforms.uT.value = f / 30;
      const hitAt = p.hitAt ?? -999;
      const hitT = (f - hitAt) / 30;
      mat.uniforms.uHitTime.value = hitT;

      const meltAt = p.meltAt ?? 99999;
      const meltDur = p.meltDur ?? 26;
      const melt = f >= meltAt ? clamp01((f - meltAt) / meltDur) : 0;
      mat.uniforms.uMelt.value = melt;
      pane.visible = melt < 0.99;

      const [hux, huy] = (p.hitUV ?? [0.5, 0.56]) as [number, number];
      const hx = (hux - 0.5) * W, hy = (huy - 0.5) * H;
      for (const sp of sparks) {
        const sm = sp.s.material as THREE.SpriteMaterial;
        sm.color.set(sp.col);
        if (melt > 0.01 && melt < 1.0) {
          // Dissolve sparks rising gracefully into golden dust!
          const t = clamp01((f - meltAt) / (meltDur + 12));
          sp.s.visible = t < 1;
          sp.s.position.set(sp.mx + Math.sin(f * 0.18 + sp.a) * 0.25, sp.my + t * 3.8, 0.15);
          sp.s.scale.setScalar(sp.size * (1.2 - t));
          sm.opacity = Math.sin(t * Math.PI) * 0.95;
        } else if (hitT >= 0 && hitT < 0.75) {
          // Electric BONK sparks flying radially from Kyle's face impact!
          const u = hitT / 0.75;
          const dist = (1 - Math.pow(1 - u, 2.5)) * 3.2 * sp.sp * 4.5;
          sp.s.visible = true;
          sp.s.position.set(hx + Math.cos(sp.a) * dist, hy + Math.sin(sp.a) * dist - u * u * 0.8, 0.18 + u * 0.9);
          sp.s.scale.setScalar(sp.size * 1.45 * (1 - u));
          sm.opacity = 1 - u;
        } else {
          sp.s.visible = false;
        }
      }
    },
  };
};

// ------------------------------------------------------------------ 4. PORTAL FLASH & WIND GUST (hook kick + level-up!)
export const buildPortalFlash = (p: P, seed: number): Vfx => {
  const g = new THREE.Group();
  const [px, py, pz] = (p.pos ?? [0, 4.4, 0.3]) as [number, number, number];
  g.position.set(px, py, pz);
  const at = p.at ?? 0, dur = p.dur ?? 24;
  const r = rng(seed + 33);

  const coreMat = new THREE.SpriteMaterial({
    map: discTex(),
    color: new THREE.Color(p.color ?? "#ffe066"),
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    toneMapped: false,
  });
  const core = new THREE.Sprite(coreMat);
  core.renderOrder = 18;
  g.add(core);

  // Flying golden/purple wind streaks shooting forward (+Z) out of the doorway!
  const streakGeo = new THREE.BoxGeometry(0.12, 0.12, 2.6);
  const streaks = Array.from({ length: 24 }, (_, i) => {
    const m = new THREE.Mesh(
      streakGeo,
      new THREE.MeshBasicMaterial({
        color: i % 3 === 0 ? "#c872ff" : "#ffe26a",
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        fog: false,
        toneMapped: false,
      }),
    );
    m.renderOrder = 17;
    g.add(m);
    return { m, x: (r() - 0.5) * 3.4, y: (r() - 0.5) * 6.8, sp: 0.45 + r() * 0.55, delay: r() * 4 };
  });

  return {
    object: g,
    update: (f) => {
      const t = f - at;
      g.visible = t >= 0 && t < dur;
      if (!g.visible) return;
      const u = t / dur;
      const peak = Math.sin(Math.min(1, u * 2.5) * Math.PI * 0.5) * (1 - smooth((u - 0.25) / 0.75));
      core.scale.setScalar((p.size ?? 8.5) * (0.4 + u * 0.75));
      coreMat.opacity = peak * (p.intensity ?? 0.36);
      for (const s of streaks) {
        const st = t - s.delay;
        s.m.visible = st >= 0 && st < dur - 2;
        if (!s.m.visible) continue;
        const su = st / dur;
        s.m.position.set(s.x * (1 + su * 1.4), s.y * (1 + su * 0.7), su * 14 * s.sp);
        (s.m.material as THREE.MeshBasicMaterial).opacity = (1 - su) * 0.52;
      }
    },
  };
};

// ------------------------------------------------------------------ 5. LEVEL-UP EXPANDING MAGIC WAVE
export const buildLevelExpand = (p: P, seed: number): Vfx => {
  const g = new THREE.Group();
  const [px, py, pz] = (p.pos ?? [0, 4.5, 0.4]) as [number, number, number];
  g.position.set(px, py, pz);
  const at = p.at ?? 0, dur = p.dur ?? 30;
  const r = rng(seed + 41);
  const isGold = p.theme === "gold";

  const rings = [0, 5, 10].map((delay, i) => {
    const m = new THREE.Mesh(
      new THREE.TorusGeometry(1, 0.08, 10, 64),
      new THREE.MeshBasicMaterial({
        color: i % 2 === 0 ? "#ffd84c" : isGold ? "#fff4b0" : "#b85cff",
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        fog: false,
        toneMapped: false,
      }),
    );
    m.renderOrder = 17;
    g.add(m);
    return { m, delay };
  });

  const starMat = new THREE.SpriteMaterial({
    map: discTex(),
    color: "#fff098",
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    toneMapped: false,
  });
  const stars = Array.from({ length: 24 }, (_, i) => {
    const s = new THREE.Sprite(starMat.clone());
    s.renderOrder = 18;
    g.add(s);
    return { s, a: (i / 24) * Math.PI * 2 + r() * 0.25, sp: 0.7 + r() * 0.7, col: i % 2 ? "#ffd84c" : isGold ? "#ffffff" : "#c878ff" };
  });

  return {
    object: g,
    update: (f) => {
      const t = f - at;
      g.visible = t >= 0 && t < dur + 12;
      if (!g.visible) return;
      const rad = p.radius ?? 7.5;
      for (const rg of rings) {
        const u = (t - rg.delay) / dur;
        rg.m.visible = u >= 0 && u < 1;
        if (!rg.m.visible) continue;
        rg.m.scale.setScalar(0.5 + u * rad);
        (rg.m.material as THREE.MeshBasicMaterial).opacity = (1 - u) * 0.9;
      }
      for (const st of stars) {
        const u = t / (dur + 6);
        st.s.visible = u >= 0 && u < 1;
        if (!st.s.visible) continue;
        const d = (1 - Math.pow(1 - u, 2.5)) * rad * 0.9 * st.sp;
        st.s.position.set(Math.cos(st.a) * d, Math.sin(st.a) * d, 0.3 + u * 2.0);
        st.s.scale.setScalar(0.65 * (1 - u * 0.8));
        const sm = st.s.material as THREE.SpriteMaterial;
        sm.color.set(st.col);
        sm.opacity = 1 - u;
      }
    },
  };
};

// ------------------------------------------------------------------ 6. SCHOOL CHAIR (jammed under doorknob, blasted away on LEVEL 1!)
export const buildSchoolChair = (p: P): Vfx => {
  const g = new THREE.Group(), ch = new THREE.Group(); g.add(ch);
  const wood = flat("#c48a48", 0.06, 0.62);
  const steel = flat("#68707c", 0.06, 0.35, 0.65);
  // Seat, tall backrest (reaches right under the doorknob at y=3.85 when jammed!), 4 steel legs
  rbox(ch, wood, 1.75, 0.16, 1.65, 0, 1.85, 0, 0.06);
  rbox(ch, wood, 1.75, 1.45, 0.18, 0, 3.35, -0.76, 0.06);
  for (const sx of [-0.72, 0.72]) {
    cyl(ch, steel, 0.075, 0.075, 1.85, sx, 0.92, 0.68, 10);
    cyl(ch, steel, 0.075, 0.075, 3.95, sx, 1.98, -0.72, 10);
  }
  const basePos = V(p.pos ?? [1.35, 0, 1.1]);
  const tiltJam = p.jammed ? 0.28 : 0; // leans cleanly backwards so top of backrest wedges right under the doorknob!

  return {
    object: g,
    update: (f) => {
      ch.visible = shown(f, p);
      if (!ch.visible) return;
      if (p.blastAt !== undefined && f >= p.blastAt) {
        const t = clamp01((f - p.blastAt) / (p.blastDur ?? 22));
        const fly = 1 - Math.pow(1 - t, 2.4);
        ch.position.set(basePos.x + fly * (p.blastX ?? 2.6), basePos.y + Math.sin(t * Math.PI) * 1.45 + (1 - Math.cos(Math.min(1, t * 1.6) * Math.PI / 2)) * 0.55, basePos.z + fly * (p.blastZ ?? 5.6));
        ch.rotation.set(tiltJam + fly * 1.52, (p.rotY ?? 0) + fly * 1.8, fly * 0.45);
      } else {
        ch.position.copy(basePos);
        ch.rotation.set(tiltJam, p.rotY ?? 0, 0);
      }
    },
  };
};

// ------------------------------------------------------------------ 7. MOP PROP (wooden handle + fluffy cotton head, supports handOf + sweeping!)
export const buildMopProp = (p: P): Vfx => {
  const g = new THREE.Group(), mop = new THREE.Group(); g.add(mop);
  cyl(mop, flat("#c48a48", 0.06, 0.65), 0.065, 0.065, 4.6, 0, 2.3, 0, 12);
  cyl(mop, flat("#3e6fb8", 0.08, 0.4), 0.16, 0.22, 0.34, 0, 0.42, 0, 14);
  const yarn = flat("#ede7da", 0.06, 0.92);
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2;
    const s = cyl(mop, yarn, 0.08, 0.06, 0.68, Math.cos(a) * 0.22, 0.22, Math.sin(a) * 0.22, 8);
    s.rotation.set(Math.sin(a) * 0.55, 0, -Math.cos(a) * 0.55);
  }
  return {
    object: g,
    update: (f) => {
      mop.visible = shown(f, p);
      if (!mop.visible) return;
      const hs = hands(g);
      if (hs?.length) {
        const hp = handPos(g, [0, 2.8, 0]);
        const sw = p.sweep ? Math.sin(f * 0.24) * 0.32 : 0;
        mop.position.set(hp.x + sw * 0.7, Math.max(0.05, hp.y - 2.35), hp.z + 0.35);
        mop.rotation.set(0.28, 0, sw * 0.45);
      } else {
        mop.position.copy(V(p.pos ?? [1.8, 0, -3.2]));
        mop.rotation.set(p.rotX ?? 0, p.rotY ?? 0, p.rotZ ?? 0.15);
      }
    },
  };
};

// ------------------------------------------------------------------ 8. CROOKED FRAME (inside Level 0 broom closet; Brian straightens it!)
export const buildCrookedFrame = (p: P): Vfx => {
  const g = new THREE.Group();
  g.position.copy(V(p.pos ?? [0, 4.8, -5.82]));
  const art = canvasTex(256, 256, (c) => {
    c.fillStyle = "#d8ecf8"; c.fillRect(0, 0, 256, 256);
    c.fillStyle = "#ffe066"; c.beginPath(); c.arc(190, 64, 30, 0, 7); c.fill();
    c.fillStyle = "#52a84a"; c.beginPath(); c.arc(80, 260, 120, 0, 7); c.arc(200, 265, 110, 0, 7); c.fill();
    c.fillStyle = "#521179"; c.font = `900 32px Arial`; c.textAlign = "center"; c.fillText("SMILE!", 128, 120);
  });
  rbox(g, flat("#6e4626", 0.05, 0.65), 1.85, 1.65, 0.12, 0, 0, -0.04, 0.04, false);
  put(g, new THREE.PlaneGeometry(1.55, 1.35), std({ map: art, roughness: 0.7, emissive: "#ffffff", emissiveMap: art, emissiveIntensity: 0.18 }), 0, 0, 0.04, false);
  return {
    object: g,
    update: (f) => {
      const startRot = p.tilt ?? 0.36;
      const u = p.straightAt !== undefined ? smooth((f - p.straightAt) / 14) : 0;
      g.rotation.z = startRot * (1 - u);
    },
  };
};

// ------------------------------------------------------------------ 9. SODA SPILL (Kyle bumps Brian, splashes onto sneaker!)
export const buildSodaSpill = (p: P, seed: number): Vfx => {
  const g = new THREE.Group();
  const cup = new THREE.Group(); g.add(cup);
  cyl(cup, flat("#d83030", 0.1, 0.4), 0.24, 0.18, 0.68, 0, 0, 0, 18);
  cyl(cup, flat("#ffffff", 0.15, 0.3), 0.26, 0.26, 0.08, 0, 0.35, 0, 18);
  cyl(cup, flat("#ffd23c", 0.15, 0.4), 0.03, 0.03, 0.36, 0.04, 0.52, 0, 8);

  const r = rng(seed + 55);
  const sodaMat = flat("#6e2a10", 0.12, 0.25);
  const drops = Array.from({ length: 18 }, () => {
    const m = put(g, new THREE.SphereGeometry(0.08 + r() * 0.06, 8, 6), sodaMat, 0, -10, 0, false);
    return { m, vx: (r() - 0.5) * 0.14, vy: 0.08 + r() * 0.12, vz: 0.06 + r() * 0.14, d: r() * 3 };
  });
  const puddle = put(g, new THREE.CylinderGeometry(0.9, 0.9, 0.03, 24), sodaMat, 0, 0.02, 0, false);
  puddle.visible = false;

  return {
    object: g,
    update: (f) => {
      g.visible = shown(f, p);
      if (!g.visible) return;
      const hs = hands(g);
      const spillAt = p.spillAt ?? 9999;
      const tip = smooth((f - spillAt + 4) / 10);
      const base = hs?.length ? handPos(g, p.pos ?? [0, 2.8, 0]) : V(p.pos ?? [0, 2.8, 0]);
      cup.position.copy(base).add(V(p.offset ?? [0, 0.1, 0.2]));
      cup.rotation.set(tip * 1.45, 0, tip * 0.6);

      const target = V(p.target ?? [0, 0.15, 0]);
      const st = f - spillAt;
      for (const d of drops) {
        const t = st - d.d;
        d.m.visible = t >= 0 && t < 24;
        if (!d.m.visible) continue;
        const u = t / 18;
        d.m.position.set(
          THREE.MathUtils.lerp(cup.position.x, target.x, clamp01(u)) + d.vx * t * 0.6,
          Math.max(0.06, THREE.MathUtils.lerp(cup.position.y, 0.08, clamp01(u)) + Math.sin(clamp01(u) * Math.PI) * 0.7),
          THREE.MathUtils.lerp(cup.position.z, target.z, clamp01(u)) + d.vz * t * 0.4,
        );
      }
      puddle.visible = st >= 12;
      if (puddle.visible) {
        const ps = smooth((st - 12) / 12);
        puddle.position.set(target.x, 0.025, target.z);
        puddle.scale.set(ps, 1, ps);
      }
    },
  };
};

// ------------------------------------------------------------------ 10. NAPKIN PROP
export const buildNapkinProp = (p: P): Vfx => {
  const g = new THREE.Group();
  const nap = rbox(g, flat("#fffdf8", 0.12, 0.85), 0.56, 0.05, 0.56, 0, 0, 0, 0.02, false);
  return {
    object: g,
    update: (f) => {
      nap.visible = shown(f, p);
      if (!nap.visible) return;
      const hp = handPos(g, p.pos ?? [0, 3.0, 0]);
      nap.position.copy(hp).add(V(p.offset ?? [0, 0.05, 0.22]));
      nap.rotation.set(0.35, 0.4, 0.1);
    },
  };
};

// ------------------------------------------------------------------ 11. GIANT MILKSHAKE CUP (whipped cream + cherry + striped straw!)
export const buildMilkshakeCup = (p: P): Vfx => {
  const g = new THREE.Group(), cup = new THREE.Group(); g.add(cup);
  const flavor = p.color ?? "#ff78b4";
  // Tall tapered milkshake glass filled with swirl shake
  cyl(cup, std({ color: flavor, roughness: 0.22, emissive: flavor, emissiveIntensity: 0.22 }), 0.34, 0.22, 0.96, 0, 0.48, 0, 20);
  // Glass rim & base
  cyl(cup, flat("#f6f8ff", 0.15, 0.2), 0.26, 0.26, 0.1, 0, 0.05, 0, 18);
  // Fluffy whipped cream swirl dome
  put(cup, new THREE.SphereGeometry(0.32, 16, 12), flat("#fffaf2", 0.18, 0.55), 0, 0.96, 0);
  put(cup, new THREE.SphereGeometry(0.22, 14, 10), flat("#fffaf2", 0.18, 0.55), 0, 1.18, 0);
  // Bright red cherry on top!
  put(cup, new THREE.SphereGeometry(0.11, 12, 10), flat("#e22238", 0.25, 0.25), 0.06, 1.38, 0.04);
  // Striped straw sticking out cleanly
  const straw = cyl(cup, flat("#5ef2ff", 0.22, 0.3), 0.04, 0.04, 0.72, -0.1, 1.32, 0, 10);
  straw.rotation.z = 0.22;

  return {
    object: g,
    update: (f) => {
      cup.visible = shown(f, p);
      if (!cup.visible) return;
      const hs = hands(g);
      if (hs?.length) {
        cup.position.copy(handPos(g, p.pos ?? [0, 3, 0])).add(V(p.offset ?? [0, 0.34, 0.38]));
        cup.rotation.set(p.rotX ?? 0.06, p.rotY ?? 0, 0);
      } else {
        cup.position.copy(V(p.pos ?? [0, 3.1, 0]));
      }
      cup.scale.setScalar(p.scale ?? 1.25);
    },
  };
};

// ------------------------------------------------------------------ 12. SCHOOL BOOKS (stack knocked down OR notebook tossed & caught!)
export const buildSchoolBooks = (p: P): Vfx => {
  const g = new THREE.Group();
  const cols = ["#2c68c4", "#d94238", "#3ca45a"];
  const books = cols.map((c, i) => {
    const b = new THREE.Group();
    rbox(b, flat(c, 0.1, 0.6), 1.05, 0.24, 0.82, 0, 0, 0, 0.03);
    rbox(b, flat("#faf6ee", 0.08, 0.8), 0.96, 0.18, 0.76, 0.04, 0, 0, 0.02, false);
    g.add(b);
    return { b, i };
  });

  return {
    object: g,
    update: (f) => {
      g.visible = shown(f, p);
      if (!g.visible) return;
      if (p.mode === "toss") {
        // Single bright notebook tossed high in the air from `from` and caught cleanly at `to`!
        const t0 = p.tossAt ?? 6, dur = p.tossDur ?? 26;
        const from = V(p.from ?? [-1.5, 3.2, 2.0]);
        const to = V(p.to ?? [1.5, 3.4, 2.0]);
        const u = clamp01((f - t0) / dur);
        books.forEach(({ b, i }) => {
          b.visible = i === 0;
          if (i !== 0) return;
          const arcY = Math.sin(u * Math.PI) * (p.arc ?? 4.8);
          b.position.lerpVectors(from, to, u);
          b.position.y += arcY;
          b.rotation.set(u < 1 ? u * Math.PI * 3 : 0.1, u < 1 ? u * Math.PI * 2 : 0, 0);
        });
        return;
      }
      const dropAt = p.dropAt ?? 9999;
      const base = hands(g)?.length ? handPos(g, p.pos ?? [0, 3.0, 0]) : V(p.pos ?? [0, 3.0, 0]);
      books.forEach(({ b, i }) => {
        b.visible = true;
        if (f < dropAt) {
          b.position.set(base.x, base.y + i * 0.25, base.z + 0.3);
          b.rotation.set(0, (i - 1) * 0.08, 0);
        } else {
          const t = clamp01((f - dropAt) / 18);
          const dx = (i - 1) * 1.35 + (i === 0 ? -0.4 : 0.3);
          const dz = 0.8 + i * 0.65;
          const y = Math.max(0.12, base.y * (1 - t * t) + Math.sin(t * Math.PI) * 1.1);
          b.position.set(base.x + dx * t, y, base.z + dz * t);
          b.rotation.set(t < 0.95 ? t * 4.0 + i : 0, i * 0.9 + t * 1.5, t < 0.95 ? t * 2.5 : 0);
        }
      });
    },
  };
};

// ------------------------------------------------------------------ 13. GOLDEN KEYCHAIN (drops from Kyle's pocket, glints on floor, Brian hands back!)
export const buildGoldKeychain = (p: P): Vfx => {
  const g = new THREE.Group(), kc = new THREE.Group(); g.add(kc);
  const gold = flat("#ffd23c", 0.38, 0.2, 0.78);
  put(kc, new THREE.TorusGeometry(0.22, 0.045, 10, 24), gold, 0, 0.34, 0);
  // Little shiny star/crown tag
  put(kc, new THREE.OctahedronGeometry(0.26), gold, 0, 0, 0);
  rbox(kc, flat("#ff5a3c", 0.35, 0.25), 0.14, 0.14, 0.32, 0, 0, 0, 0.03, false);

  // Subtle glint sprite (depthWrite:false!)
  const glintMat = new THREE.SpriteMaterial({
    map: discTex(),
    color: "#fff4a0",
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    toneMapped: false,
  });
  const glint = new THREE.Sprite(glintMat);
  glint.scale.setScalar(1.25);
  kc.add(glint);

  return {
    object: g,
    update: (f) => {
      kc.visible = shown(f, p);
      if (!kc.visible) return;
      const hs = hands(g);
      if (hs?.length) {
        kc.position.copy(handPos(g, p.pos ?? [0, 3.0, 0])).add(V(p.offset ?? [0, -0.38, 0.42]));
        kc.rotation.y = f * 0.09;
      } else if (p.dropAt !== undefined && f >= p.dropAt) {
        const u = clamp01((f - p.dropAt) / 14);
        const start = V(p.from ?? [0, 2.2, 2.0]);
        const end = V(p.to ?? [0.6, 0.22, 2.4]);
        kc.position.lerpVectors(start, end, u);
        kc.position.y = Math.max(0.22, THREE.MathUtils.lerp(start.y, 0.22, u * u) + Math.sin(u * Math.PI) * 0.45);
        kc.rotation.set(u * 4, f * 0.08, 0);
      } else {
        kc.position.copy(V(p.pos ?? [0, 0.25, 2.0]));
        kc.rotation.y = f * 0.08;
      }
      kc.scale.setScalar(p.scale ?? 1.45);
      glintMat.opacity = 0.35 + 0.35 * Math.sin(f * 0.32);
    },
  };
};

// ------------------------------------------------------------------ 14. GIANT HOT PIZZA (pops in on penthouse table with warm steam!)
export const buildHotPizza = (p: P, seed: number): Vfx => {
  const g = new THREE.Group(), pz = new THREE.Group(); g.add(pz);
  pz.position.copy(V(p.pos ?? [6.2, 1.74, -6.4]));
  // Wooden serving board + handle
  cyl(pz, flat("#b87c44", 0.08, 0.65), 1.32, 1.32, 0.08, 0, 0.04, 0, 28);
  rbox(pz, flat("#b87c44", 0.08, 0.65), 0.36, 0.08, 0.72, 0, 0.04, 1.5, 0.03);
  // Golden puffy crust + melted cheese + tomato sauce edge
  put(pz, new THREE.TorusGeometry(1.12, 0.14, 10, 36), flat("#e2a048", 0.12, 0.65), 0, 0.16, 0).rotation.x = Math.PI / 2;
  cyl(pz, flat("#f8d24c", 0.18, 0.4), 1.08, 1.08, 0.12, 0, 0.14, 0, 32);
  // Pepperoni slices & basil leaves
  const pep = flat("#c82c24", 0.15, 0.45), basil = flat("#3ca844", 0.15, 0.6);
  const r = rng(seed + 71);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + r() * 0.25, d = i < 4 ? 0.35 : 0.76;
    cyl(pz, pep, 0.17, 0.17, 0.04, Math.cos(a) * d, 0.22, Math.sin(a) * d, 14, false);
    if (i % 3 === 0) rbox(pz, basil, 0.16, 0.03, 0.1, Math.cos(a + 0.3) * (d * 0.7), 0.23, Math.sin(a + 0.3) * (d * 0.7), 0.01, false);
  }
  // Gentle rising warm steam puffs (depthWrite:false)
  const steam = Array.from({ length: 6 }, (_, i) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: "#fff8ee", transparent: true, opacity: 0.35, depthWrite: false, fog: false }));
    pz.add(s);
    return { s, ph: i / 6, x: (r() - 0.5) * 1.2, z: (r() - 0.5) * 1.2 };
  });

  return {
    object: g,
    update: (f) => {
      const at = p.appearAt ?? 0;
      pz.visible = f >= at && (p.hideAt === undefined || f < p.hideAt);
      if (!pz.visible) return;
      const k = Math.max(0.01, backOut((f - at) / 11));
      pz.scale.setScalar(k * (p.scale ?? 1.0));
      for (const st of steam) {
        const u = ((f * 0.014) + st.ph) % 1;
        st.s.position.set(st.x + Math.sin(u * 5 + st.ph * 8) * 0.15, 0.35 + u * 1.8, st.z);
        st.s.scale.setScalar(0.55 + u * 0.8);
        (st.s.material as THREE.SpriteMaterial).opacity = 0.32 * Math.sin(u * Math.PI);
      }
    },
  };
};

// ------------------------------------------------------------------ 15. FLOATING ROYAL LOUNGE CHAIR (Brian chilling on the penthouse pool!)
export const buildFloatChair = (p: P): Vfx => {
  const g = new THREE.Group(), chair = new THREE.Group(); g.add(chair);
  const [px, py, pz] = (p.pos ?? [0, 0.55, -16.2]) as [number, number, number];
  const purple = flat("#5e1c94", 0.15, 0.35);
  const gold = flat("#ffd23c", 0.22, 0.28, 0.45);
  const cream = flat("#fff8ec", 0.14, 0.45);
  // Inflatable pool lounger base + backrest + side bolsters + cupholder with tropical juice!
  rbox(chair, purple, 2.8, 0.48, 4.4, 0, 0.24, 0, 0.22);
  rbox(chair, cream, 2.2, 0.24, 3.6, 0, 0.52, 0.1, 0.12);
  rbox(chair, purple, 2.6, 1.55, 0.65, 0, 1.15, -1.75, 0.26).rotation.x = -0.35;
  for (const s of [-1, 1]) rbox(chair, gold, 0.42, 0.42, 4.1, s * 1.32, 0.52, 0, 0.18);
  // Tropical orange-gold juice cup resting on right armrest
  cyl(chair, flat("#ff9e2c", 0.25, 0.25), 0.18, 0.14, 0.48, 1.32, 0.92, 0.45, 14);
  cyl(chair, flat("#5ef2ff", 0.25, 0.3), 0.025, 0.025, 0.32, 1.32, 1.24, 0.45, 8);

  const seat = new THREE.Object3D();
  seat.position.set(0, 0.65, -0.2);
  chair.add(seat);

  return {
    object: g,
    anchors: { seat },
    update: (f) => {
      chair.position.set(px + Math.sin(f * 0.03) * 0.25, py + Math.sin(f * 0.07) * 0.12, pz);
      chair.rotation.set(Math.sin(f * 0.05) * 0.03, (p.rotY ?? 0) + Math.sin(f * 0.025) * 0.06, Math.cos(f * 0.06) * 0.03);
    },
  };
};

// ------------------------------------------------------------------ 16. PHOTO PHONE (Brian showing Nana the Level 999 penthouse photo!)
export const buildPhotoPhone = (p: P): Vfx => {
  const g = new THREE.Group(), ph = new THREE.Group(); g.add(ph);
  const scrTex = canvasTex(256, 448, (c) => {
    const gr = c.createLinearGradient(0, 0, 0, 448);
    gr.addColorStop(0, "#4e1482"); gr.addColorStop(0.55, "#f5c236"); gr.addColorStop(1, "#1ab8e8");
    c.fillStyle = gr; c.fillRect(0, 0, 256, 448);
    c.fillStyle = "#521179"; c.fillRect(16, 22, 224, 72);
    c.strokeStyle = "#ffd23c"; c.lineWidth = 6; c.strokeRect(16, 22, 224, 72);
    c.fillStyle = "#ffd23c"; c.font = `900 21px "Arial Black", Arial`; c.textAlign = "center"; c.fillText("LEVEL 999", 128, 66);
    c.fillStyle = "#5ae0ff"; c.fillRect(36, 240, 184, 150);
    c.fillStyle = "#fff8e0"; c.fillRect(96, 130, 64, 80);
  });
  rbox(ph, flat("#1c1a24", 0.06, 0.35, 0.4), 0.56, 1.02, 0.08, 0, 0, 0, 0.04);
  put(ph, new THREE.PlaneGeometry(0.48, 0.88), new THREE.MeshBasicMaterial({ map: scrTex, toneMapped: false }), 0, 0, 0.048, false);

  return {
    object: g,
    update: (f) => {
      ph.visible = shown(f, p);
      if (!ph.visible) return;
      const hs = hands(g);
      if (hs?.length) {
        ph.position.copy(handPos(g, p.pos ?? [0, 3.2, 0])).add(V(p.offset ?? [0, 0.15, 0.25]));
        ph.rotation.set(p.rotX ?? -0.15, p.rotY ?? 0, 0);
      } else {
        ph.position.copy(V(p.pos ?? [0, 3.4, 0]));
        ph.rotation.set(p.rotX ?? 0, p.rotY ?? 0, 0);
      }
      ph.scale.setScalar(p.scale ?? 1.0);
    },
  };
};
