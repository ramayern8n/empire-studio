// Shared prop library: loads a Sculta .glb (public/props/) as an effect, so the code route and the Blender route use the same 3D props.
// Params: glb "file.glb", scale (studs per metre of the file, default 3.57), pos/rot (deg) or keys [{f,pos,rot,s,ease}],
// handOf/hands/offset (held in an actor's hand), showFrom/hideFrom (local frames), shadow (default true).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { ease } from "../core/ease";
import type { Vfx } from "./index";

const raw = new Map<string, THREE.Object3D>();
const imgs = new Map<string, THREE.Texture>();
export const getImg = (n: string) => imgs.get(n);

export const glbsIn = (props: unknown): string[] => {
  const found = new Set<string>();
  JSON.stringify(props ?? {}).replace(/"glb":"([^"]+\.glb)"/g, (_m, n) => (found.add(n), ""));
  return [...found];
};

export const imgsIn = (props: unknown): string[] => {
  const found = new Set<string>();
  JSON.stringify(props ?? {}).replace(/"(?:img|tex)":"([^"]+\.png)"/g, (_m, n) => (found.add(n), ""));
  return [...found];
};
export const preloadImg = async (names: string[], staticFile: (p: string) => string) => {
  await Promise.all(names.filter((n) => !imgs.has(n)).map(async (n) => {
    const t = await new THREE.TextureLoader().loadAsync(staticFile(`tex/${n}`));
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; imgs.set(n, t);
  }));
};

export const preloadGlb = async (names: string[], staticFile: (p: string) => string) => {
  await Promise.all(names.filter((n) => !raw.has(n)).map(async (n) => {
    const g = await new GLTFLoader().loadAsync(staticFile(`props/${n}`));
    raw.set(n, g.scene);
  }));
};

type P3 = [number, number, number];
type Key = { f: number; pos?: P3; rot?: P3; s?: number; ease?: string };

/** things the red taxi hatch is missing inside, in the car file's metres (x right, y up, z forward): a proper steering wheel with spokes and column,
 *  a pine air-freshener on the mirror and a phone on the dash. Added with `extras: "vetCarInterior"` so they travel with the car. */
const vetCarInterior = (): THREE.Group => {
  const g = new THREE.Group(), D = THREE.MathUtils.degToRad;
  const std = (color: string, rough = 0.5, metal = 0) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o; };
  const wheel = new THREE.Group(); wheel.position.set(-0.42, 0.98, 0.46); wheel.rotation.x = D(24); g.add(wheel);
  add(wheel, new THREE.TorusGeometry(0.2, 0.028, 14, 44), std("#2a2a30", 0.6));
  for (const a of [90, 210, 330]) { const sp = add(wheel, new THREE.BoxGeometry(0.2, 0.03, 0.025), std("#2a2a30", 0.6)); sp.position.set(Math.cos(D(a)) * 0.1, Math.sin(D(a)) * 0.1, 0); sp.rotation.z = D(a); }
  add(wheel, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 20), std("#d9b640", 0.35, 0.6)).rotation.x = Math.PI / 2;     // gold ES hub
  const col = add(g, new THREE.CylinderGeometry(0.035, 0.04, 0.34, 12), std("#1e1e22", 0.7), -0.42, 0.9, 0.66); col.rotation.x = D(-62);
  const tree = new THREE.Group(); tree.position.set(0, 1.28, 0.8); g.add(tree);                                            // air-freshener on the mirror
  add(tree, new THREE.CylinderGeometry(0.003, 0.003, 0.16, 4), std("#ddd", 0.8), 0, -0.08, 0);
  for (let i = 0; i < 3; i++) add(tree, new THREE.ConeGeometry(0.075 - i * 0.015, 0.07, 10), std("#2f9e55", 0.7), 0, -0.2 + i * 0.05, 0);
  add(g, new THREE.BoxGeometry(0.1, 0.012, 0.18), std("#111", 0.3), 0.15, 1.015, 0.72).rotation.x = D(-18);              // phone
  return g;
};

export const buildGlb = (p: Record<string, any>): Vfx => {
  let model: THREE.Object3D;
  if (p.img) {   // flat picture (a photo on a paper card): white paper slightly larger than the picture, picture in front
    const tex = imgs.get(p.img as string); if (!tex) throw new Error(`img not preloaded: ${p.img}`);
    const w = (p.w as number) ?? 1, h = (p.h as number) ?? 1;
    const g = new THREE.Group();
    if (p.paper !== false) { const paper = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.16, h * 1.2), new THREE.MeshStandardMaterial({ color: "#f4f1ea", roughness: 0.9, side: THREE.DoubleSide })); paper.castShadow = true; g.add(paper); }
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.04, roughness: 0.6, side: THREE.DoubleSide }));
    pic.position.z = 0.012; g.add(pic);
    model = g;
  } else {
    const src = raw.get(p.glb as string);
    if (!src) throw new Error(`glb not preloaded: ${p.glb}`);
    model = src.clone(true);
  }
  // named parts that move on their own (dog head, ears, tail...): `groups` [{name, nodes:[node or earlier group names], pivot:[x,y,z] in file metres, keys:[{f,rot,pos,ease}]}]
  // and `attach` [{glb, to: group or node name, showFrom, hideFrom}] hangs another prop on a part (sunglasses on the head). Inner groups first.
  const partGroups: { g: THREE.Group; pivot: P3; keys: Key[] }[] = [];
  const attached: { o: THREE.Object3D; showFrom?: number; hideFrom?: number }[] = [];
  if (!p.img && (p.groups || p.attach)) {
    const byName = new Map<string, THREE.Object3D>(), holders = new Map<string, THREE.Object3D>();
    model.traverse((o) => { if (o.name) byName.set(o.name, o); });
    for (const spec of (p.groups ?? []) as { name: string; nodes: string[]; pivot: P3; keys?: Key[] }[]) {
      const G = new THREE.Group(), H = new THREE.Group();
      G.position.set(...spec.pivot); H.position.set(-spec.pivot[0], -spec.pivot[1], -spec.pivot[2]); G.add(H);
      model.add(G);
      for (const n of spec.nodes) { const o = byName.get(n); if (o) H.add(o); else console.warn(`glb group ${spec.name}: no part ${n}`); }
      byName.set(spec.name, G); holders.set(spec.name, H);
      partGroups.push({ g: G, pivot: spec.pivot, keys: spec.keys ?? [] });
    }
    for (const a of (p.attach ?? []) as { glb: string; to?: string; showFrom?: number; hideFrom?: number }[]) {
      const src2 = raw.get(a.glb); if (!src2) throw new Error(`glb not preloaded: ${a.glb}`);
      const c = src2.clone(true); (a.to && holders.get(a.to) ? holders.get(a.to)! : model).add(c);
      attached.push({ o: c, showFrom: a.showFrom, hideFrom: a.hideFrom });
    }
  }
  if (!p.img && p.extras === "vetCarInterior") model.add(vetCarInterior());
  model.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.castShadow = p.shadow !== false; m.receiveShadow = true;
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    for (const mat of mats) { (mat as THREE.MeshStandardMaterial).envMapIntensity = p.envIntensity ?? 1; }
  });
  const root = new THREE.Group(); root.name = "GLB:" + (p.glb as string);
  root.add(model);
  // paper wrapper under a held burger (glb origin sits at the bottom centre)
  if (p.wrap) {   // a big white sheet that hangs forward under the burger (tilted toward the camera so it reads as paper, not as a thin line)
    const sheet = new THREE.Group();
    const pm = new THREE.MeshStandardMaterial({ color: "#f6f1e6", roughness: 0.85, emissive: "#3a372f" });
    const paper = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.025, 1.5), pm); paper.castShadow = true; sheet.add(paper);
    for (const sx of [-1, 1]) { const flap = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.2, 1.5), pm); flap.position.set(sx * 0.95, 0.09, 0); flap.rotation.z = -sx * 0.3; sheet.add(flap); }
    sheet.position.set(0, -0.02, 0.28); sheet.rotation.x = 0.5; model.add(sheet);
  }
  // a real bite: three overlapping spheres are discarded from the burger in the shader (rounded, ragged bite); the far inside of the bun shows through in bread colour
  const dirB = (p.biteDir as number) ?? 1;
  const biteLocal = [[0.40 * dirB, 0.64, 0.30, 0.27], [0.25 * dirB, 0.60, 0.44, 0.19], [0.55 * dirB, 0.50, 0.14, 0.20]];
  const biteU = p.bite ? { value: biteLocal.map(() => new THREE.Vector4(0, -99, 0, 0)) } : null;
  const patch = (mat: THREE.Material) => {
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uBite = biteU!;
      sh.vertexShader = "varying vec3 vBiteW;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvBiteW = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = "varying vec3 vBiteW;\nuniform vec4 uBite[3];\n" + sh.fragmentShader.replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\nfor (int bi = 0; bi < 3; bi++) { if (distance(vBiteW, uBite[bi].xyz) < uBite[bi].w) discard; }");
    };
    mat.customProgramCacheKey = () => "bite";
  };
  if (biteU) {
    const meshes: THREE.Mesh[] = [];
    model.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !(Array.isArray(m.material) ? m.material : [m.material]).some((x) => (x as THREE.MeshStandardMaterial).color?.getHex() === 0xf6f1e6)) meshes.push(m); });
    const inner = new THREE.MeshStandardMaterial({ color: "#ecc98f", roughness: 0.95, side: THREE.BackSide }); patch(inner);
    for (const m of meshes) {
      // own copy of the materials: the glb is shared with every other burger in the video
      m.material = Array.isArray(m.material) ? m.material.map((x) => x.clone()) : m.material.clone();
      for (const mat of Array.isArray(m.material) ? m.material : [m.material]) patch(mat);
      const cap = new THREE.Mesh(m.geometry, inner); cap.position.copy(m.position); cap.quaternion.copy(m.quaternion); cap.scale.copy(m.scale); m.parent?.add(cap);
    }
  }
  const base = p.img ? ((p.scale as number) ?? 1) : ((p.scale as number) ?? 3.57);
  const keys = p.keys as Key[] | undefined;
  const rad = THREE.MathUtils.degToRad;
  const update = (f: number) => {
    for (const pg of partGroups) {
      let rot: P3 = [0, 0, 0], off: P3 = [0, 0, 0];
      const ks = pg.keys;
      if (ks.length) {
        let i = 1; while (i < ks.length - 1 && f > ks[i].f) i++;
        const a = ks[Math.max(0, i - 1)], b = ks[Math.min(i, ks.length - 1)];
        const r01 = a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
        const u = a === b ? r01 : ease(b.ease ?? "easeInOutSine", r01);
        const ra = a.rot ?? [0, 0, 0], rb = b.rot ?? ra, oa = a.pos ?? [0, 0, 0], ob = b.pos ?? oa;
        rot = [0, 1, 2].map((k) => ra[k] + (rb[k] - ra[k]) * u) as P3; off = [0, 1, 2].map((k) => oa[k] + (ob[k] - oa[k]) * u) as P3;
      }
      pg.g.rotation.set(THREE.MathUtils.degToRad(rot[0]), THREE.MathUtils.degToRad(rot[1]), THREE.MathUtils.degToRad(rot[2]));
      pg.g.position.set(pg.pivot[0] + off[0], pg.pivot[1] + off[1], pg.pivot[2] + off[2]);
    }
    for (const at of attached) at.o.visible = !((at.showFrom !== undefined && f < at.showFrom) || (at.hideFrom !== undefined && f >= at.hideFrom));
    root.visible = !((p.showFrom !== undefined && f < p.showFrom) || (p.hideFrom !== undefined && f >= p.hideFrom));
    let pos: P3 = (p.pos as P3) ?? [0, 0, 0], rot: P3 = (p.rot as P3) ?? [0, 0, 0], s = 1;
    if (keys?.length) {
      let i = 1; while (i < keys.length - 1 && f > keys[i].f) i++;
      const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
      const raw01 = a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f)));
      const u = a === b ? raw01 : ease(b.ease ?? "easeInOutSine", raw01);
      const mix = (x: number, y: number) => x + (y - x) * u;
      const pa = a.pos ?? pos, pb = b.pos ?? pa, ra = a.rot ?? rot, rb = b.rot ?? ra;
      pos = [mix(pa[0], pb[0]), mix(pa[1], pb[1]), mix(pa[2], pb[2])];
      rot = [mix(ra[0], rb[0]), mix(ra[1], rb[1]), mix(ra[2], rb[2])];
      s = mix(a.s ?? 1, b.s ?? a.s ?? 1);
    }
    root.scale.setScalar(base * s);
    root.rotation.set(rad(rot[0]), rad(rot[1]), rad(rot[2]));
    const hands = root.userData.hands as THREE.Vector3[] | undefined;
    if (p.handOf !== undefined && hands?.length) {
      root.position.set(0, 0, 0);
      for (const h of hands) root.position.add(h);
      root.position.divideScalar(hands.length);
      if (p.offset) root.position.add(new THREE.Vector3(...(p.offset as P3)));
    } else if (p.mouthOf !== undefined) { if (p.offset) root.position.add(new THREE.Vector3(...(p.offset as P3))); }   // the shot already put it on the lips
    else root.position.set(...pos);
    if (biteU) { root.updateWorldMatrix(true, true); const k = model.matrixWorld.getMaxScaleOnAxis(); biteLocal.forEach((b, i) => { const v = new THREE.Vector3(b[0], b[1], b[2]).applyMatrix4(model.matrixWorld); biteU.value[i].set(v.x, v.y, v.z, b[3] * k); }); }
  };
  return { object: root, update };
};
