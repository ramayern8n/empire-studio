// Turns map rows into instanced meshes: one InstancedMesh per (shape, material, texture, map cell).
// Roblox and three.js share the axes (right handed, Y up) and the unit here is the stud.
import * as THREE from "three";
import { catalogue, models, scenes, type Row, type Sign } from "./data";

export type MapSpec = {
  map: string;
  /** move / turn the whole file: a soundstage level kept in storage placed on a plot. Roblox CFrame order (12) */
  at?: number[];
  /** only parts whose centre is within `radius` (studs, on the ground plane) of this x,z point; big parts always stay */
  center?: [number, number];
  radius?: number;
  /** drop parts whose centre is inside any of these boxes [x0,y0,z0,x1,y1,z1] (after `at`): open a wall, clear a spot */
  cut?: number[][];
  signs?: boolean;
};

const keep = <T extends { userData: Record<string, unknown> }>(x: T) => { x.userData.keep = true; return x; };

// ---------- primitive geometry, unit sized ----------
const tri = (pts: number[][], faces: number[][]) => {
  const pos: number[] = [], uv: number[] = [];
  for (const f of faces) for (let k = 1; k + 1 < f.length; k++) for (const i of [f[0], f[k], f[k + 1]]) { pos.push(...pts[i]); uv.push(pts[i][0] + 0.5, pts[i][1] + 0.5); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
};
const P = 0.5, M = -0.5;
const shapes = new Map<number, THREE.BufferGeometry>();
const shape = (id: number) => {
  let g = shapes.get(id);
  if (g) return g;
  if (id === 1) g = tri([[M, M, M], [P, M, M], [M, M, P], [P, M, P], [M, P, P], [P, P, P]], [[0, 1, 3, 2], [2, 3, 5, 4], [0, 4, 5, 1], [0, 2, 4], [1, 5, 3]]);
  else if (id === 4) g = tri([[M, M, M], [P, M, M], [P, M, P], [M, M, P], [P, P, M]], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]]);
  else if (id === 2 || id === 6) g = new THREE.SphereGeometry(0.5, 14, 10);
  else if (id === 3) { g = new THREE.CylinderGeometry(0.5, 0.5, 1, 16); g.rotateZ(Math.PI / 2); }
  else if (id === 7) g = new THREE.CylinderGeometry(0.5, 0.5, 1, 16);
  else g = new THREE.BoxGeometry(1, 1, 1);
  shapes.set(id, keep(g));
  return g;
};

// ---------- surface detail (Roblox materials) drawn once on canvases, sampled in world space ----------
const rnd = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const canvasTex = (draw: (g: CanvasRenderingContext2D, r: () => number) => void) => {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d")!;
  g.fillStyle = "#808080"; g.fillRect(0, 0, 256, 256);
  draw(g, rnd(7));
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace;
  return keep(t);
};
const speck = (g: CanvasRenderingContext2D, r: () => number, n: number, size: number, amp: number) => {
  for (let i = 0; i < n; i++) { const v = 128 + (r() - 0.5) * amp; g.fillStyle = `rgb(${v},${v},${v})`; const s = size * (0.4 + r()); g.fillRect(r() * 256, r() * 256, s, s); }
};
const lines = (g: CanvasRenderingContext2D, rows: number, cols: number, stagger: boolean, shade: number) => {
  g.strokeStyle = `rgb(${shade},${shade},${shade})`; g.lineWidth = 3;
  const h = 256 / rows, w = 256 / cols;
  for (let y = 0; y < rows; y++) {
    g.beginPath(); g.moveTo(0, y * h); g.lineTo(256, y * h); g.stroke();
    for (let x = 0; x <= cols; x++) { const xx = x * w + (stagger && y % 2 ? w / 2 : 0); g.beginPath(); g.moveTo(xx, y * h); g.lineTo(xx, (y + 1) * h); g.stroke(); }
  }
};
type Detail = { tex: () => THREE.Texture; scale: number; strength: number };
const texCache = new Map<string, THREE.Texture>();
const tex = (name: string, draw: (g: CanvasRenderingContext2D, r: () => number) => void) => () => texCache.get(name) ?? texCache.set(name, canvasTex(draw)).get(name)!;
const noise = tex("noise", (g, r) => { speck(g, r, 900, 14, 40); speck(g, r, 2600, 4, 70); });
const DETAIL: Record<string, Detail> = {
  Grass: { tex: tex("grass", (g, r) => { speck(g, r, 700, 16, 60); for (let i = 0; i < 2600; i++) { const v = 128 + (r() - 0.45) * 130; g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = 2; const x = r() * 256, y = r() * 256; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 5, y - 4 - r() * 6); g.stroke(); } }), scale: 1 / 14, strength: 0.55 },
  Concrete: { tex: noise, scale: 1 / 12, strength: 0.28 },
  Asphalt: { tex: tex("asphalt", (g, r) => speck(g, r, 5200, 3, 130)), scale: 1 / 10, strength: 0.4 },
  Slate: { tex: noise, scale: 1 / 8, strength: 0.4 },
  Sand: { tex: noise, scale: 1 / 8, strength: 0.25 },
  Fabric: { tex: tex("fabric", (g, r) => { speck(g, r, 3000, 3, 60); lines(g, 32, 32, false, 108); }), scale: 1 / 4, strength: 0.3 },
  Wood: { tex: tex("wood", (g, r) => { for (let i = 0; i < 140; i++) { const v = 128 + (r() - 0.5) * 90; g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = 1 + r() * 4; const y = r() * 256; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(80, y + (r() - 0.5) * 14, 170, y + (r() - 0.5) * 14, 256, y); g.stroke(); } }), scale: 1 / 8, strength: 0.45 },
  WoodPlanks: { tex: tex("planks", (g, r) => { speck(g, r, 500, 10, 50); lines(g, 8, 2, true, 60); }), scale: 1 / 8, strength: 0.55 },
  Brick: { tex: tex("brick", (g, r) => { speck(g, r, 1500, 6, 60); lines(g, 8, 4, true, 185); }), scale: 1 / 8, strength: 0.5 },
  Cobblestone: { tex: tex("cobble", (g, r) => { speck(g, r, 700, 10, 50); lines(g, 6, 6, true, 62); }), scale: 1 / 8, strength: 0.55 },
  Pebble: { tex: tex("pebble", (g, r) => speck(g, r, 700, 16, 120)), scale: 1 / 8, strength: 0.45 },
  Marble: { tex: noise, scale: 1 / 20, strength: 0.2 },
  Granite: { tex: tex("granite", (g, r) => speck(g, r, 3200, 5, 150)), scale: 1 / 8, strength: 0.3 },
  CorrodedMetal: { tex: noise, scale: 1 / 6, strength: 0.55 },
  DiamondPlate: { tex: tex("plate", (g) => lines(g, 12, 12, true, 190)), scale: 1 / 6, strength: 0.3 },
  CorrugatedMetal: { tex: tex("corr", (g) => { for (let x = 0; x < 256; x += 2) { const v = 128 + Math.sin((x / 256) * Math.PI * 24) * 60; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 2, 256); } }), scale: 1 / 8, strength: 0.4 },
};
DETAIL.Ground = DETAIL.Mud = DETAIL.LeafyGrass = DETAIL.Grass;
DETAIL.Limestone = DETAIL.Sandstone = DETAIL.Rock = DETAIL.Basalt = DETAIL.Concrete;

const addDetail = (m: THREE.Material, d: Detail) => {
  const t = d.tex();
  m.onBeforeCompile = (s) => {
    s.uniforms.uDetail = { value: t };
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vDPos; varying vec3 vDNorm;")
      .replace("#include <project_vertex>", `#include <project_vertex>
      { vec4 wp = vec4(transformed, 1.0); vec3 wn = objectNormal;
        #ifdef USE_INSTANCING
          wp = instanceMatrix * wp; mat3 im = mat3(instanceMatrix); wn /= vec3(dot(im[0], im[0]), dot(im[1], im[1]), dot(im[2], im[2])); wn = im * wn;
        #endif
        vDPos = (modelMatrix * wp).xyz; vDNorm = normalize(mat3(modelMatrix) * wn); }`);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vDPos; varying vec3 vDNorm; uniform sampler2D uDetail;")
      .replace("#include <map_fragment>", `#include <map_fragment>
      { vec3 w = pow(abs(vDNorm), vec3(4.0)); w /= (w.x + w.y + w.z);
        float k = ${d.scale.toFixed(5)};
        float a = texture2D(uDetail, vDPos.zy * k).r, b = texture2D(uDetail, vDPos.xz * k).r, c = texture2D(uDetail, vDPos.xy * k).r;
        float v = a * w.x + b * w.y + c * w.z;
        diffuseColor.rgb *= 1.0 + (v * 2.0 - 1.004) * ${d.strength.toFixed(3)}; }`);
  };
  m.customProgramCacheKey = () => `detail-${d.scale}-${d.strength}`;
};

// ---------- materials ----------
const mats = new Map<string, THREE.Material>();
const material = (name: string, opacity: number, map: THREE.Texture | null, alphaTest: number, flat: boolean) => {
  const key = `${name}|${opacity}|${map?.uuid ?? ""}|${alphaTest}|${flat ? 1 : 0}`;
  let m = mats.get(key);
  if (m) return m;
  const transparent = opacity < 1;
  if (name === "Neon") {
    m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.55, 1.55, 1.55), transparent, opacity, depthWrite: !transparent });
  } else if (name === "ForceField") {
    m = new THREE.MeshBasicMaterial({ transparent: true, opacity: opacity * 0.35, depthWrite: false });
  } else {
    const s = new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0, transparent, opacity, depthWrite: opacity > 0.55, map, alphaTest });
    if (name === "Glass") { s.roughness = 0.08; s.metalness = 0.25; }
    else if (name === "Metal" || name === "DiamondPlate" || name === "CorrugatedMetal") { s.roughness = 0.42; s.metalness = 0.35; }
    else if (name === "SmoothPlastic" || name === "Plastic") s.roughness = 0.58;
    else if (name === "Ice" || name === "Marble") s.roughness = 0.25;
    if (map) s.side = THREE.DoubleSide;
    if (DETAIL[name] && !map) addDetail(s, DETAIL[name]);
    m = s;
  }
  mats.set(key, keep(m));
  return m;
};

// ---------- CFrame ----------
export const cframe = (c: number[], out = new THREE.Matrix4()) => out.set(c[3], c[4], c[5], c[0], c[6], c[7], c[8], c[1], c[9], c[10], c[11], c[2], 0, 0, 0, 1);

// ---------- signs ----------
const signTex = new Map<string, THREE.Texture>();
const signTexture = (s: Sign, w: number, h: number) => {
  const key = JSON.stringify([w, h, s.items]);
  let t = signTex.get(key);
  if (t) return t;
  const scale = Math.min(1, 768 / Math.max(w, h));
  const c = document.createElement("canvas");
  c.width = Math.max(4, Math.round(w * scale)); c.height = Math.max(4, Math.round(h * scale));
  const g = c.getContext("2d")!;
  for (const it of s.items) {
    const x = (it.pos[0] * w + it.pos[1]) * scale, y = (it.pos[2] * h + it.pos[3]) * scale;
    const bw = (it.size[0] * w + it.size[1]) * scale, bh = (it.size[2] * h + it.size[3]) * scale;
    if (it.bga > 0.02) { g.globalAlpha = it.bga; g.fillStyle = `rgb(${it.bg.join(",")})`; g.fillRect(x, y, bw, bh); }
    if (!it.text || it.alpha <= 0.02) continue;
    const rows = it.text.replace(/[\u{1F000}-\u{1FAFF}☀-➿]/gu, "").split("\n");
    let size = (bh / rows.length) * 0.78;
    const font = () => `800 ${size}px "Arial Black", "Segoe UI", sans-serif`;
    g.font = font();
    const widest = Math.max(...rows.map((r) => g.measureText(r).width), 1);
    if (widest > bw * 0.94) { size *= (bw * 0.94) / widest; g.font = font(); }
    g.globalAlpha = it.alpha; g.fillStyle = `rgb(${it.color.join(",")})`; g.textAlign = "center"; g.textBaseline = "middle";
    rows.forEach((r, i) => g.fillText(r, x + bw / 2, y + (bh * (i + 0.5)) / rows.length));
  }
  g.globalAlpha = 1;
  t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  signTex.set(key, keep(t));
  return t;
};
const FACES: Record<string, { n: number[]; w: number; h: number; d: number; rot: [number, number, number] }> = {
  Front: { n: [0, 0, -1], w: 0, h: 1, d: 2, rot: [0, Math.PI, 0] },
  Back: { n: [0, 0, 1], w: 0, h: 1, d: 2, rot: [0, 0, 0] },
  Right: { n: [1, 0, 0], w: 2, h: 1, d: 0, rot: [0, Math.PI / 2, 0] },
  Left: { n: [-1, 0, 0], w: 2, h: 1, d: 0, rot: [0, -Math.PI / 2, 0] },
  Top: { n: [0, 1, 0], w: 0, h: 2, d: 1, rot: [-Math.PI / 2, 0, 0] },
  Bottom: { n: [0, -1, 0], w: 0, h: 2, d: 1, rot: [Math.PI / 2, 0, 0] },
};
const plane = keep(new THREE.PlaneGeometry(1, 1));

// ---------- the map ----------
const CELL = 192;
const built = new Map<string, THREE.Group>();

const make = (spec: MapSpec) => {
  const data = scenes.get(spec.map);
  if (!data) throw new Error(`map "${spec.map}" was not preloaded`);
  const group = new THREE.Group();
  const at = spec.at ? cframe(spec.at) : null;
  const m4 = new THREE.Matrix4(), scale = new THREE.Vector3(), pos = new THREE.Vector3();
  type Bucket = { geometry: THREE.BufferGeometry; material: THREE.Material; shadow: boolean; matrices: THREE.Matrix4[]; colors: THREE.Color[] };
  const buckets = new Map<string, Bucket>();
  const kept: (THREE.Matrix4 | null)[] = [];
  const add = (key: string, geometry: THREE.BufferGeometry, mat: THREE.Material, shadow: boolean, matrix: THREE.Matrix4, color: THREE.Color) => {
    let b = buckets.get(key);
    if (!b) buckets.set(key, (b = { geometry, material: mat, shadow, matrices: [], colors: [] }));
    b.matrices.push(matrix); b.colors.push(color);
  };
  data.parts.forEach((row: Row, i) => {
    const [sh, cf, size, rgb, tr, matName, mref, meshScale, shadow, footX, footZ] = row;
    const frame = cframe(cf);
    if (at) frame.premultiply(at);
    pos.setFromMatrixPosition(frame);
    const big = Math.max(size[0], size[1], size[2]);
    // a tall structure (crane) stays or goes whole, by where it stands: a jib without its tower hangs in the sky
    if (footX !== undefined) {
      if (spec.center && spec.radius && Math.hypot(footX - spec.center[0], footZ! - spec.center[1]) > spec.radius) { kept[i] = null; return; }
    } else if (spec.center && spec.radius && big < 60 && Math.hypot(pos.x - spec.center[0], pos.z - spec.center[1]) > spec.radius) { kept[i] = null; return; }
    // far away, skip the tiny dressing
    if (footX === undefined && spec.center && big < 1.6 && Math.hypot(pos.x - spec.center[0], pos.z - spec.center[1]) > 220) { kept[i] = null; return; }
    if (spec.cut?.some((c) => pos.x >= c[0] && pos.y >= c[1] && pos.z >= c[2] && pos.x <= c[3] && pos.y <= c[4] && pos.z <= c[5])) { kept[i] = null; return; }
    kept[i] = frame;
    const cell = big > CELL ? "big" : `${Math.floor(pos.x / CELL)},${Math.floor(pos.z / CELL)}`;
    const color = new THREE.Color().setRGB(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, THREE.SRGBColorSpace);
    const opacity = tr > 0.02 ? Math.round((1 - tr) * 10) / 10 || 0.1 : 1;
    const casts = !!shadow && matName !== "Neon" && opacity > 0.6;
    if (sh === 5) {
      const pieces = models.get(mref);
      const s = scale.set(size[0], size[1], size[2]);
      const matrix = frame.clone().multiply(m4.makeScale(s.x, s.y, s.z));
      if (!pieces) { add(`x|${matName}|${opacity}|${cell}`, shape(0), material(matName, opacity, null, 0, false), casts, matrix, color); return; }
      pieces.forEach((p, k) => {
        // a textured mesh keeps its own colours (Roblox does not tint it); a bare one takes the part colour
        const tint = p.map ? new THREE.Color(1, 1, 1) : color;
        const cut = p.map && p.transparent ? 0.45 : p.alphaTest;
        add(`m${mref}.${k}|${matName}|${opacity}|${cell}`, p.geometry, material(matName, opacity, p.map, cut, false), casts, matrix, tint);
      });
      return;
    }
    let sx = size[0], sy = size[1], sz = size[2];
    if (sh === 2) sx = sy = sz = Math.min(sx, sy, sz);
    if (sh === 3) sy = sz = Math.min(sy, sz);
    if (meshScale) { sx *= meshScale[0]; sy *= meshScale[1]; sz *= meshScale[2]; }
    add(`s${sh}|${matName}|${opacity}|${cell}`, shape(sh), material(matName, opacity, null, 0, false), casts, frame.clone().multiply(m4.makeScale(sx, sy, sz)), color);
  });
  for (const b of buckets.values()) {
    const mesh = new THREE.InstancedMesh(b.geometry, b.material, b.matrices.length);
    b.matrices.forEach((m, i) => { mesh.setMatrixAt(i, m); mesh.setColorAt(i, b.colors[i]); });
    mesh.castShadow = b.shadow;
    mesh.receiveShadow = !(b.material instanceof THREE.MeshBasicMaterial);
    mesh.computeBoundingSphere();
    group.add(mesh);
  }
  if (spec.signs !== false) {
    for (const s of data.signs) {
      const frame = kept[s.part];
      const f = FACES[s.face];
      if (!frame || !f) continue;
      const size = data.parts[s.part][2];
      const w = size[f.w], h = size[f.h];
      const pps = Math.min(s.pps || 50, 1200 / Math.max(w, h));
      const t = signTexture(s, w * pps, h * pps);
      const mat = keep(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }));
      const q = new THREE.Mesh(plane, mat);
      const off = size[f.d] / 2 + 0.04;
      q.matrixAutoUpdate = false;
      q.matrix.copy(frame).multiply(m4.compose(new THREE.Vector3(f.n[0] * off, f.n[1] * off, f.n[2] * off), new THREE.Quaternion().setFromEuler(new THREE.Euler(...f.rot)), new THREE.Vector3(w, h, 1)));
      group.add(q);
    }
  }
  return group;
};

/** the group for one map spec. Geometry, materials and textures are shared between shots and never freed. */
export const mapGroup = (spec: MapSpec) => {
  const key = JSON.stringify(spec);
  let g = built.get(key);
  if (!g) {
    if (built.size > 12) built.delete(built.keys().next().value!);
    built.set(key, (g = make(spec)));
  }
  return g.clone();
};

/** the lamps of a map closest to a point, as point lights */
export const mapLamps = (spec: MapSpec, near: THREE.Vector3, count: number, gain = 1) => {
  const data = scenes.get(spec.map)!;
  const at = spec.at ? cframe(spec.at) : null;
  const found = data.lights.map((l) => {
    const frame = cframe(data.parts[l.part][1]);
    if (at) frame.premultiply(at);
    const p = new THREE.Vector3().setFromMatrixPosition(frame);
    return { l, p, d: p.distanceTo(near) };
  }).sort((a, b) => a.d - b.d).slice(0, count);
  return found.map(({ l, p }) => {
    const color = new THREE.Color().setRGB(l.color[0] / 255, l.color[1] / 255, l.color[2] / 255, THREE.SRGBColorSpace);
    const light = new THREE.PointLight(color, l.power * l.range * 1.1 * gain, l.range * 2.2, 1.4);
    light.position.copy(p);
    return light;
  });
};

export const catalogueSize = () => catalogue.length;
