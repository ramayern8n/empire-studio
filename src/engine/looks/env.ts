// Procedural HDRI environment map generator (PMREM) for Three.js PBR lighting & reflections.
// Pure deterministic code (no external .hdr files needed) — gives MeshStandardMaterial & MeshPhysicalMaterial
// real sky/window/bounce specular wrap and velvety ambient lighting like Blender Cycles/Eevee.
import * as THREE from "three";

export type EnvPreset = "interiorSun" | "outdoorSun" | "studioSoft" | "nightMoon";

const envCache = new WeakMap<THREE.WebGLRenderer, Map<EnvPreset, THREE.Texture>>();

const panel = (
  scene: THREE.Scene,
  w: number,
  h: number,
  color: string,
  intensity: number,
  pos: [number, number, number],
  look: [number, number, number] = [0, 0, 0],
) => {
  const col = new THREE.Color(color).multiplyScalar(intensity);
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }),
  );
  m.position.set(...pos);
  m.lookAt(...look);
  scene.add(m);
};

export function getEnvMap(renderer: THREE.WebGLRenderer, preset: EnvPreset): THREE.Texture {
  let byPreset = envCache.get(renderer);
  if (!byPreset) {
    byPreset = new Map();
    envCache.set(renderer, byPreset);
  }
  const hit = byPreset.get(preset);
  if (hit) return hit;

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const s = new THREE.Scene();

  if (preset === "interiorSun") {
    // Warm cream room shell
    const room = new THREE.Mesh(
      new THREE.BoxGeometry(20, 14, 20),
      new THREE.MeshBasicMaterial({ color: new THREE.Color("#b89c7c").multiplyScalar(0.55), side: THREE.BackSide }),
    );
    s.add(room);
    // Warm sunlit oak floor bounce
    panel(s, 18, 18, "#c49664", 0.65, [0, -6.9, 0], [0, 0, 0]);
    // Soft bright plaster ceiling bounce
    panel(s, 18, 18, "#fff6e6", 1.15, [0, 6.9, 0], [0, 0, 0]);
    // Bright sunlit window lightbox on front-left-upper (key reflection!)
    panel(s, 7.5, 6.5, "#fff4dd", 4.6, [-7.5, 3.6, 5.2], [0, 0, 0]);
    // Soft sky window behind/right (cool-daylight rim & glass sheen!)
    panel(s, 8.0, 7.0, "#c8e6ff", 2.8, [4.2, 2.8, -8.8], [0, 0, 0]);
    // Warm bounce fill on front-right so shadows never go dead grey
    panel(s, 8.0, 6.0, "#ffdfbc", 1.35, [7.8, 0.5, 5.5], [0, 0, 0]);
  } else if (preset === "outdoorSun") {
    // Vibrant natural sky dome + golden sun disc + warm grass/deck ground bounce
    const dome = new THREE.Mesh(
      new THREE.SphereGeometry(20, 32, 20),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: `varying vec3 vPos; void main(){ vPos = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
        fragmentShader: `varying vec3 vPos;
          void main(){
            float y = vPos.y;
            vec3 sky = mix(vec3(0.68,0.84,0.98), vec3(0.24,0.52,0.88), smoothstep(0.0, 0.65, y));
            vec3 gnd = mix(vec3(0.42,0.44,0.28), vec3(0.28,0.26,0.18), smoothstep(0.0, -0.6, y));
            vec3 col = y >= 0.0 ? sky * 1.45 : gnd * 0.9;
            vec3 sunDir = normalize(vec3(-0.55, 0.58, 0.45));
            float sun = pow(max(0.0, dot(vPos, sunDir)), 48.0);
            col += vec3(1.0, 0.94, 0.80) * sun * 9.0;
            gl_FragColor = vec4(col, 1.0);
          }`,
      }),
    );
    s.add(dome);
  } else if (preset === "nightMoon") {
    // Deep moonlit indigo night sky + soft silver moon disc + subtle warm practical ground bounce
    const dome = new THREE.Mesh(
      new THREE.SphereGeometry(20, 32, 20),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: `varying vec3 vPos; void main(){ vPos = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
        fragmentShader: `varying vec3 vPos;
          void main(){
            float y = vPos.y;
            vec3 sky = mix(vec3(0.10,0.16,0.34), vec3(0.03,0.05,0.14), smoothstep(0.0, 0.7, y));
            vec3 gnd = mix(vec3(0.08,0.07,0.11), vec3(0.04,0.04,0.06), smoothstep(0.0, -0.6, y));
            vec3 col = y >= 0.0 ? sky * 1.6 : gnd;
            vec3 moonDir = normalize(vec3(0.42, 0.62, -0.58));
            float moon = pow(max(0.0, dot(vPos, moonDir)), 36.0);
            col += vec3(0.75, 0.86, 1.0) * moon * 4.5;
            gl_FragColor = vec4(col, 1.0);
          }`,
      }),
    );
    s.add(dome);
    panel(s, 6, 5, "#ffd098", 1.4, [-6.5, 2.5, 6.0]);
  } else {
    // studioSoft: clean neutral-warm softbox studio
    const box = new THREE.Mesh(
      new THREE.BoxGeometry(20, 14, 20),
      new THREE.MeshBasicMaterial({ color: new THREE.Color("#888894").multiplyScalar(0.5), side: THREE.BackSide }),
    );
    s.add(box);
    panel(s, 8, 8, "#fff5e6", 3.5, [-6, 5, 6]);
    panel(s, 8, 8, "#dceaff", 2.0, [7, 3, -5]);
    panel(s, 12, 12, "#ffffff", 1.2, [0, 6.8, 0]);
  }

  const rt = pmrem.fromScene(s, 0.04);
  pmrem.dispose();
  s.traverse((o: any) => {
    o.geometry?.dispose?.();
    o.material?.dispose?.();
  });
  byPreset.set(preset, rt.texture);
  return rt.texture;
}
