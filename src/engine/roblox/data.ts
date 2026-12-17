// The Studio Empire map, read once before the engine is built. The JSON files come from a copy of the game place
// (positions, sizes, colours, materials, signs, lights); the meshes come from one glTF export that holds each
// unique model once. Set builders are synchronous, so everything is loaded and cached here first.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

/** [shape, cframe(12), size(3), rgb(3), transparency, material, catalogue index, mesh scale | 0, casts shadow] */
export type Row = [number, number[], number[], number[], number, string, number, number[] | 0, number, number?, number?];
export type SignItem = { text: string; color: number[]; bg: number[]; bga: number; pos: number[]; size: number[]; font: string; alpha: number };
export type Sign = { part: number; kind: string; face: string; pps: number; items: SignItem[] };
export type LampRow = { part: number; color: number[]; range: number; power: number };
export type Scene = { parts: Row[]; signs: Sign[]; lights: LampRow[] };
export type CatEntry = { name: string; size: number[]; class: string };
/** one drawable piece of a catalogue model: geometry normalised to a 1 x 1 x 1 box around the part centre */
export type Piece = { geometry: THREE.BufferGeometry; map: THREE.Texture | null; color: THREE.Color; alphaTest: number; transparent: boolean };

export const scenes = new Map<string, Scene>();
export let catalogue: CatEntry[] = [];
export const models = new Map<number, Piece[]>();

/** props exported from the game (talent pack, cameras): node name -> object centred on its own middle, true size */
export const items = new Map<string, THREE.Object3D>();
const loadItems = async (url: (p: string) => string) => {
  const gltf = await new GLTFLoader().loadAsync(url("map/itens.gltf")).catch((e) => { console.warn(`game items not loaded: ${e}`); return null; });
  if (!gltf) return;
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => {
    if (!o.name || o === gltf.scene) return;
    const meshes: THREE.Mesh[] = [];
    o.traverse((c) => { if ((c as THREE.Mesh).isMesh) meshes.push(c as THREE.Mesh); });
    if (!meshes.length) return;
    const box = new THREE.Box3().setFromObject(o), c = box.getCenter(new THREE.Vector3()), g = new THREE.Group();
    for (const m of meshes) {
      const copy = m.clone();
      m.matrixWorld.decompose(copy.position, copy.quaternion, copy.scale);
      copy.position.sub(c);
      copy.castShadow = true;
      copy.geometry.userData.keep = true;
      const mat = copy.material as THREE.MeshStandardMaterial;
      if (mat.map) { mat.map.userData.keep = true; mat.map.anisotropy = 8; }
      mat.metalness = Math.min(mat.metalness, 0.3);   // no environment map: full metal renders black
      g.add(copy);
    }
    items.set(o.name, g);
  });
};

let base: Promise<void> | null = null;
const loading = new Map<string, Promise<void>>();

const json = async <T>(url: string): Promise<T> => {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`cannot load ${url}: ${r.status}`);
  return (await r.json()) as T;
};

const loadModels = async (url: (p: string) => string) => {
  catalogue = await json<CatEntry[]>(url("map/catalogue.json"));
  const byName = new Map(catalogue.map((c, i) => [c.name, i]));
  const found = new Map<number, THREE.Mesh[]>();
  // the export comes in batches (the most visible models first). Without them the map still draws, with boxes
  for (const file of ["map/catalogo.gltf", "map/catalogo2.gltf"]) {
    const gltf = await new GLTFLoader().loadAsync(url(file)).catch((e) => { console.warn(`map meshes not loaded (${file}): ${e}`); return null; });
    if (!gltf) continue;
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      for (let p: THREE.Object3D | null = o; p; p = p.parent) {
        const hit = /^(m\d{4})/.exec(p.name);
        if (hit && byName.has(hit[1])) { const i = byName.get(hit[1])!; (found.get(i) ?? found.set(i, []).get(i)!).push(m); return; }
      }
    });
  }
  for (const [i, meshes] of found) {
    // the export keeps world positions: bring each model back to its own centre and to a unit box, so an instance
    // only has to apply CFrame x Size. The box of all pieces together is the part's box.
    const geos = meshes.map((m) => m.geometry.clone().applyMatrix4(m.matrixWorld));
    const box = new THREE.Box3();
    for (const g of geos) { g.computeBoundingBox(); box.union(g.boundingBox!); }
    const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
    models.set(i, geos.map((g, k) => {
      g.translate(-c.x, -c.y, -c.z);
      g.scale(1 / Math.max(s.x, 1e-4), 1 / Math.max(s.y, 1e-4), 1 / Math.max(s.z, 1e-4));
      g.computeBoundingSphere();
      g.userData.keep = true;
      const mat = (Array.isArray(meshes[k].material) ? (meshes[k].material as THREE.Material[])[0] : meshes[k].material) as THREE.MeshStandardMaterial;
      if (mat.map) { mat.map.userData.keep = true; mat.map.anisotropy = 4; }
      return { geometry: g, map: mat.map ?? null, color: mat.color.clone(), alphaTest: mat.alphaTest, transparent: mat.transparent };
    }));
  }
};

/** load the meshes (once) and the named map files. `url` turns a path under public/ into a fetchable address. */
export const preloadMap = async (names: string[], url: (p: string) => string) => {
  await (base ??= Promise.all([loadModels(url), loadItems(url)]).then(() => {}));
  await Promise.all(names.map((n) => {
    let p = loading.get(n);
    if (!p) loading.set(n, (p = json<Scene>(url(`map/${n}.json`)).then((s) => { scenes.set(n, s); })));
    return p;
  }));
};

/** map files named by the shots of a video */
export const mapsIn = (shots: unknown): string[] => {
  const list = (shots as { shots?: { set?: string; setParams?: { maps?: { map: string }[] } }[] } | undefined)?.shots ?? [];
  const names = new Set<string>();
  for (const s of list) if (s.set === "roblox") for (const m of s.setParams?.maps ?? []) names.add(m.map);
  return [...names];
};
