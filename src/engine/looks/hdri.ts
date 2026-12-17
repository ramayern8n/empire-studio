// Real Poly Haven HDRI (equirect .exr in public/hdri/) as image-based light + optional background.
// Same sky files the Blender route uses, so a hybrid cut matches. Preload once (async), then applyLook uses it synchronously.
import * as THREE from "three";
import { EXRLoader } from "three/examples/jsm/loaders/EXRLoader.js";

const raw = new Map<string, THREE.DataTexture>();
const pm = new WeakMap<THREE.WebGLRenderer, Map<string, THREE.Texture>>();

/** names look like "kloofendal_48d_partly_cloudy_puresky_2k.exr" */
export const hdrisIn = (props: unknown): string[] => {
  const found = new Set<string>();
  JSON.stringify(props ?? {}).replace(/"hdri":"([^"]+\.exr)"/g, (_m, n) => (found.add(n), ""));
  return [...found];
};

export const preloadHdri = async (names: string[], staticFile: (p: string) => string) => {
  await Promise.all(names.filter((n) => !raw.has(n)).map(async (n) => {
    const t = await new EXRLoader().loadAsync(staticFile(`hdri/${n}`));
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.minFilter = t.magFilter = THREE.LinearFilter;
    raw.set(n, t);
  }));
};

export const getHdri = (renderer: THREE.WebGLRenderer, name: string) => {
  const src = raw.get(name);
  if (!src) { console.warn(`hdri not preloaded: ${name}`); return null; }
  let m = pm.get(renderer); if (!m) { m = new Map(); pm.set(renderer, m); }
  let env = m.get(name);
  if (!env) { const g = new THREE.PMREMGenerator(renderer); env = g.fromEquirectangular(src).texture; g.dispose(); m.set(name, env); }
  return { env, background: src };
};
