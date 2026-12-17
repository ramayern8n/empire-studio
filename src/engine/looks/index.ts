// Look presets: sky + fog + light rig + post chain. One look per shot. Values are tuned by the comparison loop.
import * as THREE from "three";
import { Registry } from "../core/registry";
import type { PostParams } from "../post/pipeline";
import { getEnvMap, type EnvPreset } from "./env";
import { buildSky, type SkyParams } from "./sky";
import { getHdri } from "./hdri";

export type LookPreset = {
  sky: SkyParams;
  fog: { color: string; density: number };
  /** optional procedural HDRI environment map (PMREM) for real PBR reflections & wrap-around ambient bounce */
  env?: { preset: EnvPreset; intensity: number;
    /** real Poly Haven .exr in public/hdri/ (overrides the procedural preset); background:true also draws it as the sky; rotY in degrees turns the sun */
    hdri?: string; background?: boolean; rotY?: number; bgIntensity?: number; bgBlur?: number };
  /** when true, upgrades avatar cloth/denim/skin materials to physical sheen + PBR micro-detail */
  cinemaAvatar?: boolean;
  lights: {
    hemi: { sky: string; ground: string; intensity: number };
    /** direction the key light comes FROM */
    key: { color: string; intensity: number; from: [number, number, number]; shadow?: boolean; radius?: number };
    /** optional back/side rim light separating characters from background */
    rim?: { color: string; intensity: number; from: [number, number, number] };
    /** optional warm/cool bounced fill light */
    bounce?: { color: string; intensity: number; from: [number, number, number] };
  };
  post: PostParams;
};
export const looks = new Registry<LookPreset>("look");

/** DAY_COOL as calibrated on reference frame f00490 (overcast-cool variant: soft key, strong sky fill). */
looks.add("DAY_COOL", {
  sky: { top: "#cfdef7", horizon: "#c2d2ec", gradientHeight: 0.35, haze: "#c2d2ec", hazeHeight: 0.02, cloudLight: "#ffffff", cloudDark: "#c0c8d8", cloudCover: 0, cloudScale: 1, cloudSeed: 0 },
  fog: { color: "#c0cae4", density: 0.0045 },
  lights: { hemi: { sky: "#f1eef6", ground: "#9a959e", intensity: 1.42 }, key: { color: "#ffffff", intensity: 0.86, from: [-0.3, 1, 0.8], shadow: true } },
  post: { toneMapping: "none", exposure: 1, bloom: { strength: 0.25, radius: 0.6, threshold: 0.9 }, grade: { saturation: 1, contrast: 1, lift: [0, 0, 0], gain: [1, 1, 1], gamma: 1, vignette: 0 } },
});

/** NIGHT_EMBER as calibrated on reference frame f01779 (62.5 composite): warm key from the camera side, maroon sky, no tone curve. */
looks.add("NIGHT_EMBER", {"sky": {"top": "#241312", "horizon": "#6a372c", "gradientHeight": 0.5, "haze": "#70392c", "hazeHeight": 0.03, "cloudLight": "#6a372c", "cloudDark": "#2a1614", "cloudCover": 0.2, "cloudScale": 1, "cloudSeed": 3}, "fog": {"color": "#5a2a1e", "density": 0.004}, "lights": {"hemi": {"sky": "#8a5a50", "ground": "#2a1410", "intensity": 1.1}, "key": {"color": "#ffc49a", "intensity": 3.3, "from": [-0.35, 0.6, 0.8], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.6, "radius": 0.85, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}});

/** DAY_SUN: hard-sun daylight as calibrated on the aerial reference frame f00050 (strong key, very thin haze). */
looks.add("DAY_SUN", {"sky": {"top": "#9a9db4", "horizon": "#a7afc9", "gradientHeight": 0.25, "haze": "#d5dff1", "hazeHeight": 0.035, "cloudLight": "#c4c8d6", "cloudDark": "#8c8fa6", "cloudCover": 0.55, "cloudScale": 1.2, "cloudSeed": 3}, "fog": {"color": "#c5cee0", "density": 8e-05}, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.9}, "key": {"color": "#fff4e6", "intensity": 3, "from": [-0.8, 0.75, 0.35], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.15, "radius": 0.6, "threshold": 0.95}, "grade": {"saturation": 1, "contrast": 1, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}});

/** Starting values taken from the measured look data (reconstruction/data/lighting/looks.json). NOT yet calibrated
 *  against a reference frame: the two looks that were calibrated both needed large corrections from such values. */
looks.add("RAIN_OVERCAST", {"sky": {"top": "#868fa0", "horizon": "#9aa1b3", "gradientHeight": 0.5, "haze": "#9aa1b3", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#9aa1b3", "cloudCover": 0.0, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#8a93a4", "density": 0.02}, "lights": {"hemi": {"sky": "#aab4c6", "ground": "#70757f", "intensity": 1.6}, "key": {"color": "#dfe6f2", "intensity": 0.6, "from": [0.2, 1, 0.5], "shadow": false}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.1, "radius": 0.5, "threshold": 1.0}, "ao": {"radius": 1.0, "intensity": 0.8}, "grade": {"saturation": 0.85, "contrast": 0.8, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}});
looks.add("FIRE_WARM", {"sky": {"top": "#e8a590", "horizon": "#f2c8a8", "gradientHeight": 0.5, "haze": "#f2c8a8", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#f2c8a8", "cloudCover": 0.2, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#c98a78", "density": 0.004}, "lights": {"hemi": {"sky": "#e8a590", "ground": "#5a2a26", "intensity": 0.55}, "key": {"color": "#ffd9b8", "intensity": 1.7, "from": [0.4, 0.77, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.45, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.15, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.12, 1.0, 0.88], "gamma": 1, "vignette": 0}}});
looks.add("PEACH_HIGHKEY", {"sky": {"top": "#f4c2a2", "horizon": "#fdeedd", "gradientHeight": 0.5, "haze": "#fdeedd", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#fbe2c5", "cloudCover": 0.15, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#f8dcc8", "density": 0.003}, "lights": {"hemi": {"sky": "#fff2e6", "ground": "#b89a8c", "intensity": 2.2}, "key": {"color": "#ffe2c4", "intensity": 3.0, "from": [-0.6, 0.5, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.9, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 0.92, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.95], "gamma": 1, "vignette": 0}}});
looks.add("DUSK_MAGENTA", {"sky": {"top": "#b784a3", "horizon": "#cd91aa", "gradientHeight": 0.5, "haze": "#cd91aa", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#cd91aa", "cloudCover": 0.15, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#b88aa2", "density": 0.003}, "lights": {"hemi": {"sky": "#b98aa8", "ground": "#3a1c22", "intensity": 0.8}, "key": {"color": "#ffb49a", "intensity": 1.2, "from": [0.6, 0.21, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 1.0}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.1, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.0, 0.95, 0.98], "gamma": 1, "vignette": 0}}});
looks.add("INTERIOR_NEUTRAL", {"sky": {"top": "#cfd9e6", "horizon": "#e6ecf2", "gradientHeight": 0.5, "haze": "#e6ecf2", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#e6ecf2", "cloudCover": 0.0, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#d8d0c8", "density": 0.0005}, "lights": {"hemi": {"sky": "#cfc6bc", "ground": "#6b5a4c", "intensity": 0.9}, "key": {"color": "#fff0dc", "intensity": 2.5, "from": [-0.8, 0.64, 0.25], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 1.0}, "ao": {"radius": 1.2, "intensity": 1.2}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.92], "gamma": 1, "vignette": 0}}});

/** FAIR_NIGHT: a funfair after dark: navy sky, violet fill, warm key, strong glow on the bulbs (funny-remix swing ride). */
looks.add("FAIR_NIGHT", {"sky": {"top": "#05041a", "horizon": "#2a1a4e", "gradientHeight": 0.35, "haze": "#4a2660", "hazeHeight": 0.05, "cloudLight": "#2a1a4e", "cloudDark": "#05041a", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 4}, "fog": {"color": "#2c1c4c", "density": 0.0028}, "lights": {"hemi": {"sky": "#b0a0f0", "ground": "#503060", "intensity": 1.5}, "key": {"color": "#ffe0c4", "intensity": 1.7, "from": [-0.7, 0.75, 0.45], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.42, "radius": 0.55, "threshold": 0.95}, "grade": {"saturation": 1.12, "contrast": 1.02, "lift": [0.01, 0, 0.025], "gain": [1.02, 0.99, 1.04], "gamma": 1, "vignette": 0}}});

/** RANGE_NIGHT: a floodlit driving range after dark: almost black sky, cool fill, warm key from the lens side (funny-remix golf). */
looks.add("RANGE_NIGHT", {"sky": {"top": "#07060c", "horizon": "#2b2434", "gradientHeight": 0.28, "haze": "#3a2a34", "hazeHeight": 0.04, "cloudLight": "#2b2434", "cloudDark": "#07060c", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 5}, "fog": {"color": "#1c1824", "density": 0.0022}, "lights": {"hemi": {"sky": "#c4c6ee", "ground": "#4a4436", "intensity": 1.45}, "key": {"color": "#ffe4c6", "intensity": 2.1, "from": [-0.6, 0.85, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.55, "threshold": 0.95}, "grade": {"saturation": 1.08, "contrast": 1.02, "lift": [0.008, 0, 0.018], "gain": [1.02, 1.0, 1.03], "gamma": 1, "vignette": 0}}});

/** PARTY_EVENING: a warm living room in the evening, soft key from the lens side so faces read (funny-remix dog candles). */
looks.add("PARTY_EVENING", {"sky": {"top": "#2a2440", "horizon": "#6a4a5a", "gradientHeight": 0.4, "haze": "#6a4a5a", "hazeHeight": 0.03, "cloudLight": "#6a4a5a", "cloudDark": "#2a2440", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 7}, "fog": {"color": "#c8a890", "density": 0.0004}, "lights": {"hemi": {"sky": "#fff0e0", "ground": "#7a5a48", "intensity": 1.15}, "key": {"color": "#ffe8d0", "intensity": 1.9, "from": [-0.45, 0.65, 0.75], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.55, "threshold": 0.96}, "ao": {"radius": 1.1, "intensity": 1.1}, "grade": {"saturation": 1.06, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.03, 1.0, 0.95], "gamma": 1, "vignette": 0}}});

/** TOAD_NIGHT: a black back yard lit by a phone torch from the lens side (funny-remix toad flip). */
looks.add("TOAD_NIGHT", {"sky": {"top": "#090c2c", "horizon": "#3a4c8c", "gradientHeight": 0.3, "haze": "#5a5a98", "hazeHeight": 0.05, "cloudLight": "#3a4c8c", "cloudDark": "#090c2c", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 6}, "fog": {"color": "#2a3566", "density": 0.0055}, "lights": {"hemi": {"sky": "#a8b8f0", "ground": "#5a4434", "intensity": 1.1}, "key": {"color": "#ffeedb", "intensity": 2.2, "from": [0.25, 0.55, 0.8], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.55, "threshold": 0.92}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0.006, 0.002, 0.018], "gain": [1.02, 1.0, 1.02], "gamma": 1, "vignette": 0}}});

/** AQUARIUM: a dim aquarium hall, teal water, a warm lamp over the tank (funny-remix baby and fish). */
looks.add("AQUARIUM", {"sky": {"top": "#04101a", "horizon": "#123c48", "gradientHeight": 0.4, "haze": "#1a4a54", "hazeHeight": 0.05, "cloudLight": "#123c48", "cloudDark": "#04101a", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 7}, "fog": {"color": "#17444e", "density": 0.018}, "lights": {"hemi": {"sky": "#c2eef2", "ground": "#5a4a3c", "intensity": 1.25}, "key": {"color": "#ffeeda", "intensity": 2.2, "from": [-0.35, 0.9, 0.65], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.28, "radius": 0.55, "threshold": 0.94}, "ao": {"radius": 1.0, "intensity": 1}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0.002, 0.008, 0.012], "gain": [1.02, 1.0, 1.0], "gamma": 1, "vignette": 0}}});

/** SHOP_INDOOR: a lit shop at night, warm key from the lens side, the lamps glowing (funny-remix balloon). */
looks.add("SHOP_INDOOR", {"sky": {"top": "#15131a", "horizon": "#26222c", "gradientHeight": 0.4, "haze": "#26222c", "hazeHeight": 0.03, "cloudLight": "#26222c", "cloudDark": "#15131a", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#2a2630", "density": 0.001}, "lights": {"hemi": {"sky": "#f4ecff", "ground": "#8a6a50", "intensity": 1.25}, "key": {"color": "#fff0da", "intensity": 1.9, "from": [0.35, 0.8, 0.65], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.55, "threshold": 0.95}, "ao": {"radius": 1.1, "intensity": 1.1}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0.006], "gain": [1.03, 1.0, 0.97], "gamma": 1, "vignette": 0}}});

/** GYM_DAY: a bright school gym, lamps overhead, soft key from the lens side (funny-remix basketball). */
looks.add("GYM_DAY", {"sky": {"top": "#cfd6e2", "horizon": "#e6e8ee", "gradientHeight": 0.3, "haze": "#e6e8ee", "hazeHeight": 0.04, "cloudLight": "#e6e8ee", "cloudDark": "#cfd6e2", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#c8ccd8", "density": 0.0012}, "lights": {"hemi": {"sky": "#f2f4ff", "ground": "#a07a50", "intensity": 1.2}, "key": {"color": "#fff4e4", "intensity": 1.7, "from": [-0.25, 0.85, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.24, "radius": 0.55, "threshold": 0.96}, "ao": {"radius": 1.1, "intensity": 1}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.02, 1.0, 0.99], "gamma": 1, "vignette": 0}}});

/** MALL_DAY, UFO_NIGHT, UFO_BAY: the three places of funny-ooo-abduction. */
looks.add("MALL_DAY", {"sky": {"top": "#dfe6ee", "horizon": "#f0f0ea", "gradientHeight": 0.35, "haze": "#f0f0ea", "hazeHeight": 0.04, "cloudLight": "#f0f0ea", "cloudDark": "#dfe6ee", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#e0dcd4", "density": 0.0008}, "lights": {"hemi": {"sky": "#f4f4ff", "ground": "#8a7a6a", "intensity": 1.15}, "key": {"color": "#fff2e0", "intensity": 1.7, "from": [-0.35, 0.75, 0.7], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.22, "radius": 0.55, "threshold": 0.97}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.01, 1.0, 1.0], "gamma": 1, "vignette": 0}}});
looks.add("UFO_NIGHT", {"sky": {"top": "#050722", "horizon": "#27306a", "gradientHeight": 0.35, "haze": "#27306a", "hazeHeight": 0.04, "cloudLight": "#27306a", "cloudDark": "#050722", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#1c2250", "density": 0.0016}, "lights": {"hemi": {"sky": "#98a8f0", "ground": "#343050", "intensity": 1.35}, "key": {"color": "#cfe0ff", "intensity": 1.6, "from": [0.35, 0.7, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.42, "radius": 0.55, "threshold": 0.93}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.01, 1.0, 1.0], "gamma": 1, "vignette": 0}}});
looks.add("UFO_BAY", {"sky": {"top": "#04060f", "horizon": "#101830", "gradientHeight": 0.35, "haze": "#101830", "hazeHeight": 0.04, "cloudLight": "#101830", "cloudDark": "#04060f", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#14283a", "density": 0.006}, "lights": {"hemi": {"sky": "#a8f0f0", "ground": "#2c3048", "intensity": 1.25}, "key": {"color": "#eafff4", "intensity": 1.9, "from": [-0.25, 0.6, 0.75], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.55, "threshold": 0.95}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.01, 1.0, 1.0], "gamma": 1, "vignette": 0}}});

/** RIVER_DAY: a soft bright overcast day by a city river, key from the lens side (funny-remix ice cream). */
looks.add("RIVER_DAY", {"sky": {"top": "#8fb2da", "horizon": "#d9e2ee", "gradientHeight": 0.3, "haze": "#dde5f0", "hazeHeight": 0.04, "cloudLight": "#f6f7fa", "cloudDark": "#b4bccd", "cloudCover": 0.6, "cloudScale": 1.1, "cloudSeed": 4}, "fog": {"color": "#cbd6e6", "density": 0.003}, "lights": {"hemi": {"sky": "#e6eeff", "ground": "#94887a", "intensity": 1.25}, "key": {"color": "#fff1de", "intensity": 1.9, "from": [0.35, 0.8, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.22, "radius": 0.55, "threshold": 0.96}, "ao": {"radius": 1.1, "intensity": 1}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0.004], "gain": [1.02, 1.0, 0.99], "gamma": 1, "vignette": 0}}});

/** BACKYARD_DAY: a sunny suburban afternoon, blue sky with cumulus, warm key with real shadows (funny-remix backyard fails). */
looks.add("BACKYARD_DAY", {"sky": {"top": "#3f82da", "horizon": "#bcdcf6", "gradientHeight": 0.3, "haze": "#cde4f8", "hazeHeight": 0.04, "cloudLight": "#f6f7fa", "cloudDark": "#c4d2e8", "cloudCover": 0.34, "cloudScale": 1.1, "cloudSeed": 4}, "fog": {"color": "#bfd8f2", "density": 0.0025}, "lights": {"hemi": {"sky": "#e6eeff", "ground": "#94887a", "intensity": 1.05}, "key": {"color": "#ffe9c4", "intensity": 2.35, "from": [0.45, 0.72, 0.52], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.28, "radius": 0.55, "threshold": 0.96}, "ao": {"radius": 1.1, "intensity": 1}, "grade": {"saturation": 1.14, "contrast": 1.03, "lift": [0, 0, 0.004], "gain": [1.02, 1.0, 0.99], "gamma": 1, "vignette": 0}}});

/** add sky, fog, optional PMREM IBL and cinema 3-point lights to a scene. */
export const applyLook = (
  scene: THREE.Scene,
  look: LookPreset,
  focus = new THREE.Vector3(0, 2, 0),
  shadowExtent = 14,
  renderer?: THREE.WebGLRenderer,
) => {
  const hd = look.env?.hdri && renderer ? getHdri(renderer, look.env.hdri) : null;
  if (!(hd && look.env?.background)) scene.add(buildSky(look.sky));
  scene.fog = new THREE.FogExp2(look.fog.color, look.fog.density);
  if (look.env && renderer) {
    scene.environment = hd ? hd.env : getEnvMap(renderer, look.env.preset);
    (scene as any).environmentIntensity = look.env.intensity;
    if (hd) {
      const rot = THREE.MathUtils.degToRad(look.env.rotY ?? 0);
      (scene as any).environmentRotation = new THREE.Euler(0, rot, 0);
      if (look.env.background) {
        scene.background = hd.background;
        (scene as any).backgroundRotation = new THREE.Euler(0, rot, 0);
        (scene as any).backgroundIntensity = look.env.bgIntensity ?? 1;
        (scene as any).backgroundBlurriness = look.env.bgBlur ?? 0;
      }
    }
  }
  const l = look.lights;
  scene.add(new THREE.HemisphereLight(l.hemi.sky, l.hemi.ground, l.hemi.intensity));
  const key = new THREE.DirectionalLight(l.key.color, l.key.intensity);
  key.position.copy(focus).addScaledVector(new THREE.Vector3(...l.key.from).normalize(), shadowExtent * 3);
  key.target.position.copy(focus);
  if (l.key.shadow !== false) {
    key.castShadow = true;
    key.shadow.mapSize.set(4096, 4096);
    Object.assign(key.shadow.camera, { left: -shadowExtent, right: shadowExtent, top: shadowExtent, bottom: -shadowExtent, near: 1, far: shadowExtent * 6 });
    key.shadow.bias = -0.0004;
    key.shadow.normalBias = shadowExtent * 0.0018;
    key.shadow.radius = l.key.radius ?? 4;
  }
  scene.add(key, key.target);
  if (l.rim) {
    const rim = new THREE.DirectionalLight(l.rim.color, l.rim.intensity);
    rim.position.copy(focus).addScaledVector(new THREE.Vector3(...l.rim.from).normalize(), shadowExtent * 2.5);
    rim.target.position.copy(focus);
    scene.add(rim, rim.target);
  }
  if (l.bounce) {
    const bounce = new THREE.DirectionalLight(l.bounce.color, l.bounce.intensity);
    bounce.position.copy(focus).addScaledVector(new THREE.Vector3(...l.bounce.from).normalize(), shadowExtent * 2.5);
    bounce.target.position.copy(focus);
    scene.add(bounce, bounce.target);
  }
  return key;
};

/** soft dark blob under a character: the reference shows ground at luma ~9 directly under the feet */
export const contactShadow = (size = 3.2, opacity = 0.75) => {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const grd = g.createRadialGradient(64, 64, 4, 64, 64, 64);
  grd.addColorStop(0, `rgba(0,0,0,${opacity})`);
  grd.addColorStop(0.55, `rgba(0,0,0,${opacity * 0.45})`);
  grd.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size * 0.62), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.02;
  m.renderOrder = 1;
  return m;
};

/** PATIO_DAY: a soft bright day beside a house, high key from the lens side with gentle shadows (funny-remix beetle bike). */
looks.add("PATIO_DAY", {"sky": {"top": "#8db4e2", "horizon": "#dce8f4", "gradientHeight": 0.3, "haze": "#e2ecf6", "hazeHeight": 0.04, "cloudLight": "#f8f9fb", "cloudDark": "#bcc8da", "cloudCover": 0.5, "cloudScale": 1.1, "cloudSeed": 4}, "fog": {"color": "#d4dfec", "density": 0.002}, "lights": {"hemi": {"sky": "#eef3ff", "ground": "#8f877c", "intensity": 1.15}, "key": {"color": "#fff1dc", "intensity": 1.75, "from": [0.4, 0.78, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.18, "radius": 0.5, "threshold": 0.98}, "ao": {"radius": 1.1, "intensity": 1.1}, "grade": {"saturation": 1.07, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.01, 1.0, 0.99], "gamma": 1, "vignette": 0}}});

/** HALL_DAY: a tan community hall on a sunny day, warm key from the lens side (funny-remix ball sky). */
looks.add("HALL_DAY", {"sky": {"top": "#cfd9e6", "horizon": "#e6ecf2", "gradientHeight": 0.5, "haze": "#e6ecf2", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#e6ecf2", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 2}, "fog": {"color": "#d8cbb4", "density": 0.0008}, "lights": {"hemi": {"sky": "#fbf0dc", "ground": "#8a7458", "intensity": 1.15}, "key": {"color": "#ffeed2", "intensity": 1.9, "from": [-0.45, 0.62, 0.65], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.26, "radius": 0.55, "threshold": 0.96}, "ao": {"radius": 1.1, "intensity": 1.1}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.03, 1.0, 0.95], "gamma": 1, "vignette": 0}}});

/** CURTAIN_ROOM_DAY, FLIGHT_DAY: the warm playroom and the open sky of funny-butterfly-girl. */
looks.add("CURTAIN_ROOM_DAY", {"sky": {"top": "#e8dccb", "horizon": "#f2e8da", "gradientHeight": 0.3, "haze": "#f2e8da", "hazeHeight": 0.04, "cloudLight": "#f2e8da", "cloudDark": "#e8dccb", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#f0e2cc", "density": 0.0008}, "lights": {"hemi": {"sky": "#fff4e6", "ground": "#a47c58", "intensity": 1.12}, "key": {"color": "#ffedd2", "intensity": 1.6, "from": [-0.3, 0.8, 0.65], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.2, "radius": 0.55, "threshold": 0.97}, "ao": {"radius": 1.1, "intensity": 1.1}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});
looks.add("FLIGHT_DAY", {"sky": {"top": "#4f97ea", "horizon": "#cde6fb", "gradientHeight": 0.4, "haze": "#d8ecfb", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#bcd0ea", "cloudCover": 0.45, "cloudScale": 1.1, "cloudSeed": 4}, "fog": {"color": "#c8def4", "density": 0.004}, "lights": {"hemi": {"sky": "#eef5ff", "ground": "#9aa47c", "intensity": 1.2}, "key": {"color": "#fff2da", "intensity": 1.8, "from": [0.35, 0.75, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.2, "radius": 0.5, "threshold": 0.98}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.01, 1.0, 0.99], "gamma": 1, "vignette": 0}}});
// same room without ambient occlusion: the pass paints thin instanced wings black (swarm shots)
looks.add("CURTAIN_ROOM_SWARM", {"sky": {"top": "#e8dccb", "horizon": "#f2e8da", "gradientHeight": 0.3, "haze": "#f2e8da", "hazeHeight": 0.04, "cloudLight": "#f2e8da", "cloudDark": "#e8dccb", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#f0e2cc", "density": 0.0008}, "lights": {"hemi": {"sky": "#fff4e6", "ground": "#a47c58", "intensity": 1.12}, "key": {"color": "#ffedd2", "intensity": 1.6, "from": [-0.3, 0.8, 0.65], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.2, "radius": 0.55, "threshold": 0.97}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0.003], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});

// Studio Empire (the game's own sunset sky) - see src/engine/sets/roblox.ts
looks.add("SE_SUNSET", {"sky": {"top": "#24307a", "horizon": "#f2996a", "gradientHeight": 0.3, "haze": "#ffbf86", "hazeHeight": 0.04, "cloudLight": "#ffae7e", "cloudDark": "#6b4a8c", "cloudCover": 0.4, "cloudScale": 1.4, "cloudSeed": 9}, "fog": {"color": "#c99aa8", "density": 0.00034}, "lights": {"hemi": {"sky": "#c8bcf0", "ground": "#6a5a50", "intensity": 1.25}, "key": {"color": "#ffd3a0", "intensity": 2.3, "from": [-0.55, 0.5, 0.62], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.6, "threshold": 0.95}, "grade": {"saturation": 1.1, "contrast": 1.04, "lift": [0, 0, 0], "gain": [1.03, 1.0, 0.99], "gamma": 1, "vignette": 0.12}}});
looks.add("SE_DAY", {"sky": {"top": "#3d82e0", "horizon": "#bfe0fa", "gradientHeight": 0.35, "haze": "#d6ebfc", "hazeHeight": 0.04, "cloudLight": "#ffffff", "cloudDark": "#c2d4ee", "cloudCover": 0.36, "cloudScale": 1.1, "cloudSeed": 4}, "fog": {"color": "#c4dcf4", "density": 0.00026}, "lights": {"hemi": {"sky": "#e6eeff", "ground": "#8f877a", "intensity": 1.15}, "key": {"color": "#fff0d6", "intensity": 2.3, "from": [0.4, 0.72, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.24, "radius": 0.6, "threshold": 0.96}, "grade": {"saturation": 1.14, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.99], "gamma": 1, "vignette": 0.12}}});
looks.add("SE_MORNING", {"sky": {"top": "#5a8fd8", "horizon": "#ffd9a8", "gradientHeight": 0.35, "haze": "#ffe6c4", "hazeHeight": 0.04, "cloudLight": "#fff0e0", "cloudDark": "#d8b8c8", "cloudCover": 0.34, "cloudScale": 1.1, "cloudSeed": 6}, "fog": {"color": "#e8d0c4", "density": 0.0004}, "lights": {"hemi": {"sky": "#fff0e4", "ground": "#8a7464", "intensity": 1.15}, "key": {"color": "#ffd9a0", "intensity": 2.4, "from": [0.7, 0.4, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.6, "threshold": 0.95}, "grade": {"saturation": 1.1, "contrast": 1.04, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.96], "gamma": 1, "vignette": 0.12}}});
looks.add("SE_NIGHT", {"sky": {"top": "#04061c", "horizon": "#27306e", "gradientHeight": 0.35, "haze": "#3a3a7e", "hazeHeight": 0.04, "cloudLight": "#2c3672", "cloudDark": "#0a0c2a", "cloudCover": 0.18, "cloudScale": 1.1, "cloudSeed": 7}, "fog": {"color": "#1c2050", "density": 0.0005}, "lights": {"hemi": {"sky": "#98a4ec", "ground": "#3a3458", "intensity": 1.35}, "key": {"color": "#c8d8ff", "intensity": 1.3, "from": [0.35, 0.7, 0.55], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.55, "radius": 0.6, "threshold": 0.9}, "grade": {"saturation": 1.12, "contrast": 1.04, "lift": [0, 0, 0], "gain": [1.0, 0.99, 1.04], "gamma": 1, "vignette": 0.12}}});
looks.add("SE_STAGE", {"sky": {"top": "#10101a", "horizon": "#1c1c2a", "gradientHeight": 0.35, "haze": "#1c1c2a", "hazeHeight": 0.04, "cloudLight": "#1c1c2a", "cloudDark": "#10101a", "cloudCover": 0, "cloudScale": 1.1, "cloudSeed": 2}, "fog": {"color": "#2a2630", "density": 0.0006}, "lights": {"hemi": {"sky": "#fbf1e6", "ground": "#9a8472", "intensity": 1.75}, "key": {"color": "#fff0da", "intensity": 2.1, "from": [0.3, 0.82, 0.5], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.95}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.03, 1.0, 0.97], "gamma": 1, "vignette": 0.12}, "ao": {"radius": 1.1, "intensity": 1}}});
looks.add("SE_STAGE_DARK", {"sky": {"top": "#06060e", "horizon": "#10101c", "gradientHeight": 0.35, "haze": "#10101c", "hazeHeight": 0.04, "cloudLight": "#10101c", "cloudDark": "#06060e", "cloudCover": 0, "cloudScale": 1.1, "cloudSeed": 2}, "fog": {"color": "#10101a", "density": 0.002}, "lights": {"hemi": {"sky": "#a6b0ee", "ground": "#4a3c58", "intensity": 1.3}, "key": {"color": "#ffd2a0", "intensity": 2.1, "from": [-0.35, 0.7, 0.6], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.55, "radius": 0.6, "threshold": 0.88}, "grade": {"saturation": 1.1, "contrast": 1.05, "lift": [0, 0, 0], "gain": [1.0, 0.98, 1.03], "gamma": 1, "vignette": 0.12}, "ao": {"radius": 1.1, "intensity": 1}}});

// the same days with the sun turned round, for shots that look the other way (otherwise all that is seen is backlit)
for (const id of ["SE_DAY", "SE_SUNSET", "SE_MORNING"]) {
  const l = structuredClone(looks.get(id)), f = l.lights.key.from;
  l.lights.key.from = [f[0], f[1], -f[2]];
  looks.add(`${id}_N`, l);
}

/** COURT_NIGHT: floodlit outdoor park basketball court at night — bright readable faces, rich red/teal court, glowing LEDs and moon (funny-stuck-ball). */
looks.add("COURT_NIGHT", {"sky": {"top": "#070b22", "horizon": "#223060", "gradientHeight": 0.34, "haze": "#2c3a6e", "hazeHeight": 0.05, "cloudLight": "#324276", "cloudDark": "#0a102b", "cloudCover": 0.22, "cloudScale": 1.2, "cloudSeed": 5}, "fog": {"color": "#182246", "density": 0.0022}, "lights": {"hemi": {"sky": "#b8c6f2", "ground": "#5c4d42", "intensity": 1.2}, "key": {"color": "#f4efe6", "intensity": 1.65, "from": [0.28, 0.85, 0.58], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 0.96, "bloom": {"strength": 0.22, "radius": 0.5, "threshold": 1.05}, "grade": {"saturation": 1.1, "contrast": 1.04, "lift": [0.003, 0.003, 0.01], "gain": [1.01, 1.0, 1.02], "gamma": 1, "vignette": 0}}});

/** Secret Closet looks: bright front-lit faces, crisp purple-gold glow, zero dark AO patches on transparent energy barriers. */
looks.add("SCHOOL_HALL", {"sky": {"top": "#dfe6f0", "horizon": "#f2efe8", "gradientHeight": 0.35, "haze": "#f2efe8", "hazeHeight": 0.03, "cloudLight": "#ffffff", "cloudDark": "#dfe6f0", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 4}, "fog": {"color": "#e8dfd0", "density": 0.0004}, "lights": {"hemi": {"sky": "#fff8ee", "ground": "#9c8874", "intensity": 1.38}, "key": {"color": "#fff2de", "intensity": 1.95, "from": [0.25, 0.78, 0.78], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.18, "radius": 0.45, "threshold": 1.06}, "grade": {"saturation": 1.08, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});
looks.add("ARCADE_NEON", {"sky": {"top": "#09061a", "horizon": "#1c1038", "gradientHeight": 0.35, "haze": "#1c1038", "hazeHeight": 0.04, "cloudLight": "#1c1038", "cloudDark": "#09061a", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 4}, "fog": {"color": "#160e2e", "density": 0.0014}, "lights": {"hemi": {"sky": "#e2d4ff", "ground": "#563878", "intensity": 1.35}, "key": {"color": "#fff2e6", "intensity": 1.9, "from": [0.22, 0.72, 0.8], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.28, "radius": 0.5, "threshold": 1.02}, "grade": {"saturation": 1.12, "contrast": 1.04, "lift": [0.005, 0.0, 0.012], "gain": [1.01, 1.0, 1.03], "gamma": 1, "vignette": 0}}});
looks.add("PENTHOUSE_GOLD", {"sky": {"top": "#4c96e8", "horizon": "#d2ebff", "gradientHeight": 0.35, "haze": "#ffe9c8", "hazeHeight": 0.04, "cloudLight": "#ffffff", "cloudDark": "#c6daf0", "cloudCover": 0.35, "cloudScale": 1.1, "cloudSeed": 6}, "fog": {"color": "#f2e6d4", "density": 0.0003}, "lights": {"hemi": {"sky": "#fff8ee", "ground": "#9c7e62", "intensity": 1.32}, "key": {"color": "#ffefd0", "intensity": 2.05, "from": [-0.25, 0.72, 0.78], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.2, "radius": 0.48, "threshold": 1.05}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.03, 1.0, 0.96], "gamma": 1, "vignette": 0}}});
looks.add("SKY_KINGDOM", {"sky": {"top": "#2a7ce6", "horizon": "#b6e2ff", "gradientHeight": 0.35, "haze": "#dff2ff", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b8d4f0", "cloudCover": 0.45, "cloudScale": 1.15, "cloudSeed": 8}, "fog": {"color": "#cde6fa", "density": 0.00045}, "lights": {"hemi": {"sky": "#f2f8ff", "ground": "#9a8a70", "intensity": 1.32}, "key": {"color": "#fff2d6", "intensity": 2.05, "from": [0.3, 0.75, 0.72], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.18, "radius": 0.45, "threshold": 1.06}, "grade": {"saturation": 1.12, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});

/** funny-choco-pool looks: warm sunlit living room & bright summer backyard pool with clean non-glare milk bloom threshold */
looks.add("CHOCO_LIVING", {"sky": {"top": "#e8dccb", "horizon": "#f2e8da", "gradientHeight": 0.3, "haze": "#f2e8da", "hazeHeight": 0.04, "cloudLight": "#f2e8da", "cloudDark": "#e8dccb", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 8}, "fog": {"color": "#f0e2cc", "density": 0.0006}, "lights": {"hemi": {"sky": "#fff6e8", "ground": "#9e7c58", "intensity": 1.24}, "key": {"color": "#ffefd6", "intensity": 1.85, "from": [0.28, 0.78, 0.72], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.16, "radius": 0.45, "threshold": 1.08}, "ao": {"radius": 1.0, "intensity": 0.95}, "grade": {"saturation": 1.1, "contrast": 1.03, "lift": [0, 0, 0.002], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}});
looks.add("CHOCO_POOL", {"sky": {"top": "#3e8ee8", "horizon": "#c5e4fc", "gradientHeight": 0.38, "haze": "#d8edfc", "hazeHeight": 0.05, "cloudLight": "#ffffff", "cloudDark": "#b9d0ea", "cloudCover": 0.42, "cloudScale": 1.15, "cloudSeed": 5}, "fog": {"color": "#cde3f8", "density": 0.002}, "lights": {"hemi": {"sky": "#eff6ff", "ground": "#8a9970", "intensity": 1.24}, "key": {"color": "#fff2da", "intensity": 1.92, "from": [0.36, 0.80, 0.62], "shadow": true}}, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.15, "radius": 0.45, "threshold": 1.08}, "grade": {"saturation": 1.12, "contrast": 1.04, "lift": [0, 0, 0.002], "gain": [1.02, 1.0, 0.99], "gamma": 1, "vignette": 0}}});

/** CINEMA_LIVING: Warm sunlit interior — PMREM HDRI, Blender AgX, crisp angled window sunlight, cool sky rim & tight GTAO! */
looks.add("CINEMA_LIVING", {
  sky: { top: "#7eb8e6", horizon: "#d6eaf8", gradientHeight: 0.35, haze: "#e6f0f7", hazeHeight: 0.04, cloudLight: "#ffffff", cloudDark: "#c6dced", cloudCover: 0.2, cloudScale: 1.1, cloudSeed: 3 },
  fog: { color: "#e6d8c5", density: 0.0002 },
  env: { preset: "interiorSun", intensity: 0.32 },
  cinemaAvatar: true,
  lights: {
    hemi: { sky: "#e6effc", ground: "#6b4d32", intensity: 0.28 },
    key: { color: "#fff0d6", intensity: 3.15, from: [-0.52, 0.44, 0.78], shadow: true, radius: 2.2 },
    rim: { color: "#b8dcff", intensity: 0.72, from: [0.65, 0.45, -0.78] },
  },
  post: {
    toneMapping: "agx",
    exposure: 0.94,
    bloom: { strength: 0.04, radius: 0.35, threshold: 1.25 },
    ao: { radius: 0.65, intensity: 1.35 },
    grade: { saturation: 1.14, contrast: 1.10, lift: [-0.006, -0.006, -0.004], gain: [1.02, 1.0, 0.97], gamma: 0.98, vignette: 0.12 },
  },
});

/** CINEMA_DAY: Outdoor sunlit Pixar-clean daylight — outdoorSun PMREM, Blender AgX, golden side sun casting rich shadows, natural olive-green grass & deep sky! */
looks.add("CINEMA_DAY", {
  sky: { top: "#2c7be0", horizon: "#bfe0fa", gradientHeight: 0.36, haze: "#d8ecfb", hazeHeight: 0.045, cloudLight: "#ffffff", cloudDark: "#b8cee6", cloudCover: 0.38, cloudScale: 1.15, cloudSeed: 5 },
  fog: { color: "#c8dff4", density: 0.0014 },
  env: { preset: "outdoorSun", intensity: 0.42 },
  cinemaAvatar: true,
  lights: {
    hemi: { sky: "#d8ebff", ground: "#5c5438", intensity: 0.34 },
    key: { color: "#fff0d4", intensity: 3.25, from: [-0.62, 0.62, 0.56], shadow: true, radius: 2.4 },
    rim: { color: "#bfe0ff", intensity: 0.62, from: [0.58, 0.45, -0.75] },
  },
  post: {
    toneMapping: "agx",
    exposure: 0.95,
    bloom: { strength: 0.06, radius: 0.4, threshold: 1.22 },
    ao: { radius: 0.7, intensity: 1.2 },
    grade: { saturation: 1.12, contrast: 1.08, lift: [-0.005, -0.005, -0.002], gain: [1.02, 1.0, 0.98], gamma: 0.99, vignette: 0.08 },
  },
});

/** CINEMA_DAY_HDRI: CINEMA_DAY with a real Poly Haven sky (partly cloudy) as background + image-based light. Tested 2026-12-17 on funny-grandpa-ramp: real clouds, shadows kept at env 0.45. */
looks.add("CINEMA_DAY_HDRI", {
  ...looks.get("CINEMA_DAY"),
  fog: { color: "#cfe3f4", density: 0.0008 },
  env: { preset: "outdoorSun", intensity: 0.45, hdri: "kloofendal_48d_partly_cloudy_puresky_2k.exr", background: true, rotY: 0, bgIntensity: 1.25 },
});

/** CINEMA_GOLDEN: late-afternoon sun (low, warm, long hard shadows), warm haze, strong contrast, fine film grain. Add post.dof per shot for close-ups. */
looks.add("CINEMA_GOLDEN", {
  ...looks.get("CINEMA_DAY"),
  sky: { top: "#3d66b4", horizon: "#ffc088", gradientHeight: 0.4, haze: "#ffd8a6", hazeHeight: 0.06, cloudLight: "#fff0da", cloudDark: "#cf8e7a", cloudCover: 0.3, cloudScale: 1.1, cloudSeed: 7 },
  fog: { color: "#f2c796", density: 0.0016 },
  env: { preset: "outdoorSun", intensity: 0.42 },
  lights: {
    hemi: { sky: "#ffd9b0", ground: "#5a4630", intensity: 0.3 },
    key: { color: "#ffc27c", intensity: 3.7, from: [-0.62, 0.34, 0.7], shadow: true, radius: 2.0 },
    rim: { color: "#a9c8ff", intensity: 0.5, from: [0.6, 0.4, -0.7] },
  },
  post: {
    toneMapping: "agx", exposure: 0.98,
    bloom: { strength: 0.1, radius: 0.5, threshold: 1.1 },
    ao: { radius: 0.7, intensity: 1.2 },
    grade: { saturation: 1.08, contrast: 1.12, lift: [-0.01, -0.012, 0.0], gain: [1.03, 1.0, 0.95], gamma: 0.98, vignette: 0.2 },
    grain: 0.035,
  },
});

/** CINEMA_INDOOR: Clean modern interior (school, kitchen, shop, café, hall) — studioSoft PMREM, AgX, warm overhead/front key & crisp contact AO! */
looks.add("CINEMA_INDOOR", {
  sky: { top: "#cfdbe8", horizon: "#eceae4", gradientHeight: 0.35, haze: "#eceae4", hazeHeight: 0.03, cloudLight: "#ffffff", cloudDark: "#cfdbe8", cloudCover: 0, cloudScale: 1, cloudSeed: 2 },
  fog: { color: "#e6dfd4", density: 0.0003 },
  env: { preset: "studioSoft", intensity: 0.38 },
  cinemaAvatar: true,
  lights: {
    hemi: { sky: "#f2f5ff", ground: "#786858", intensity: 0.38 },
    key: { color: "#fff2de", intensity: 2.85, from: [-0.45, 0.72, 0.64], shadow: true, radius: 2.6 },
    rim: { color: "#d6e8ff", intensity: 0.65, from: [0.55, 0.55, -0.72] },
  },
  post: {
    toneMapping: "agx",
    exposure: 0.96,
    bloom: { strength: 0.05, radius: 0.38, threshold: 1.22 },
    ao: { radius: 0.65, intensity: 1.3 },
    grade: { saturation: 1.10, contrast: 1.07, lift: [-0.004, -0.004, -0.003], gain: [1.02, 1.0, 0.98], gamma: 0.99, vignette: 0.08 },
  },
});

/** CINEMA_SUNSET: Dramatic golden-hour outdoor/story look — warm low sun, violet-amber sky, glowing rim & AgX rolloff! */
looks.add("CINEMA_SUNSET", {
  sky: { top: "#24357a", horizon: "#f29d6b", gradientHeight: 0.32, haze: "#ffbe88", hazeHeight: 0.045, cloudLight: "#ffbe8a", cloudDark: "#6a4c8a", cloudCover: 0.38, cloudScale: 1.35, cloudSeed: 9 },
  fog: { color: "#d49e96", density: 0.0007 },
  env: { preset: "outdoorSun", intensity: 0.34 },
  cinemaAvatar: true,
  lights: {
    hemi: { sky: "#c4b6e8", ground: "#5a3d34", intensity: 0.36 },
    key: { color: "#ffcf96", intensity: 3.15, from: [-0.68, 0.42, 0.62], shadow: true, radius: 2.8 },
    rim: { color: "#ffae72", intensity: 0.88, from: [0.62, 0.38, -0.74] },
  },
  post: {
    toneMapping: "agx",
    exposure: 0.96,
    bloom: { strength: 0.14, radius: 0.52, threshold: 1.12 },
    ao: { radius: 0.72, intensity: 1.2 },
    grade: { saturation: 1.14, contrast: 1.08, lift: [0.002, -0.002, 0.004], gain: [1.04, 1.0, 0.96], gamma: 0.99, vignette: 0.12 },
  },
});

/** CINEMA_NIGHT: Moody moonlit/floodlit night — nightMoon PMREM, AgX, crisp indigo shadows, readable faces & clean practical glow! */
looks.add("CINEMA_NIGHT", {
  sky: { top: "#060b24", horizon: "#213266", gradientHeight: 0.34, haze: "#2b3d72", hazeHeight: 0.05, cloudLight: "#34467c", cloudDark: "#090f28", cloudCover: 0.24, cloudScale: 1.2, cloudSeed: 5 },
  fog: { color: "#172248", density: 0.0018 },
  env: { preset: "nightMoon", intensity: 0.46 },
  cinemaAvatar: true,
  lights: {
    hemi: { sky: "#8ca8ec", ground: "#3b3030", intensity: 0.44 },
    key: { color: "#f6ebda", intensity: 2.45, from: [-0.42, 0.78, 0.64], shadow: true, radius: 2.6 },
    rim: { color: "#88b8ff", intensity: 0.95, from: [0.55, 0.52, -0.74] },
  },
  post: {
    toneMapping: "agx",
    exposure: 0.98,
    bloom: { strength: 0.16, radius: 0.48, threshold: 1.15 },
    ao: { radius: 0.72, intensity: 1.15 },
    grade: { saturation: 1.10, contrast: 1.08, lift: [0.002, 0.003, 0.01], gain: [1.0, 1.0, 1.03], gamma: 0.99, vignette: 0.12 },
  },
});
