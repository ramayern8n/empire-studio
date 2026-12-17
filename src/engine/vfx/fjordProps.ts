// Hero VFX props & realistic fjord water for funny-grandpa-ramp ("Grandpa didn't even run"):
//  - `fjordWater`: semi-realistic sunlit Norwegian fjord water shader (anisotropic horizontal wind ripples,
//    true Schlick Fresnel sky-silver reflection, golden sun specular glitter, deep navy-emerald absorption & truss foam).
//  - `cinemaSplash`: realistic multi-scale foamy water splash crown + misty spray + expanding frothy rings.
//  - `goldenTrophy`: Pixar-grade gleaming metallic gold Championship Cup (LatheGeometry chalice, twin curved handles,
//    tiered mahogany+gold base with "#1" crest). Can sit on the pedestal (`keys`), OR transfer cleanly to Grandpa's hand.
//  - `goldSparkles`: twinkling golden 4-point star glints (transparent, depthWrite: false -> zero AO dark patches!).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type PoseKey = { f: number; pos: P3; rot?: P3; scale?: number; ease?: string };

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

/** `fjordWater`: Semi-realistic sunlit fjord water with horizontal wind-rippled normals, Fresnel sky reflection & sun glitter. */
export const buildFjordWater = (p: Record<string, any>): Vfx => {
  const size: [number, number] = p.size ?? [680, 680];
  const pos: P3 = p.pos ?? [0, -2.8, -60];
  const mat = new THREE.ShaderMaterial({
    fog: true,
    uniforms: THREE.UniformsUtils.merge([
      THREE.UniformsLib.fog,
      {
        uT: { value: 0 },
        uDeep: { value: new THREE.Color(p.deep ?? "#0c354c") },
        uShallow: { value: new THREE.Color(p.shallow ?? "#1c5b75") },
        uSkyHorizon: { value: new THREE.Color(p.skyHorizon ?? "#d9ecf9") },
        uSkyZenith: { value: new THREE.Color(p.skyZenith ?? "#5998d6") },
        uSunDir: { value: new THREE.Vector3(-0.48, 0.56, -0.68).normalize() },
        uSunColor: { value: new THREE.Color("#fff5dc") },
      },
    ]),
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }
    `,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      uniform float uT;
      uniform vec3 uDeep, uShallow, uSkyHorizon, uSkyZenith, uSunDir, uSunColor;
      varying vec3 vWorldPos;

      float hash21(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
        return fract(p.x * p.y);
      }

      float vnoise(vec2 p) {
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        float a = hash21(i);
        float b = hash21(i + vec2(1.0, 0.0));
        float c = hash21(i + vec2(0.0, 1.0));
        float d = hash21(i + vec2(1.0, 1.0));
        return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
      }

      // Layered anisotropic wind-wave height field (stretched slightly across X for realistic horizontal fjord ripples!)
      float waveH(vec2 xz, float t) {
        float h = 0.0;
        // Primary wind swells
        h += sin(xz.y * 1.45 + xz.x * 0.18 + t * 1.6) * 0.22;
        h += sin(xz.y * 2.85 - xz.x * 0.34 - t * 2.1) * 0.14;
        // Mid crisp ripples
        vec2 p1 = vec2(xz.x * 0.38, xz.y * 1.55) + vec2(t * 0.25, t * 0.55);
        vec2 p2 = vec2(xz.x * 0.72, xz.y * 2.95) - vec2(t * 0.35, -t * 0.80);
        h += (vnoise(p1) - 0.5) * 0.32;
        h += (vnoise(p2) - 0.5) * 0.18;
        // Fine micro-glitter chop
        vec2 p3 = vec2(xz.x * 1.6, xz.y * 5.2) + vec2(-t * 0.6, t * 1.1);
        h += (vnoise(p3) - 0.5) * 0.07;
        return h;
      }

      void main() {
        vec2 xz = vWorldPos.xz;
        vec3 V = normalize(cameraPosition - vWorldPos);
        float dist = length(cameraPosition - vWorldPos);

        // Distance-attenuated finite-difference normal so distant water never aliases!
        float eps = 0.14 + dist * 0.002;
        float h0 = waveH(xz, uT);
        float hx = waveH(xz + vec2(eps, 0.0), uT);
        float hz = waveH(xz + vec2(0.0, eps), uT);
        float bumpStrength = mix(0.55, 0.20, clamp(dist / 120.0, 0.0, 1.0));
        vec3 N = normalize(vec3((h0 - hx) / eps * bumpStrength, 1.0, (h0 - hz) / eps * bumpStrength));

        // Physically motivated Schlick Fresnel (deep blue-teal looking down -> bright sky-silver reflection at grazing!)
        float ndotv = max(dot(N, V), 0.02);
        float fresnel = 0.06 + 0.90 * pow(1.0 - ndotv, 3.2);

        // Sky reflection tint varies smoothly with reflected elevation & wave crests
        vec3 R = reflect(-V, N);
        float skyGrad = clamp(R.y * 1.65 + 0.12, 0.0, 1.0);
        vec3 skyRefl = mix(uSkyHorizon, uSkyZenith, pow(skyGrad, 0.72));
        // Subtle reflected fluffy cloud brightness bands across the water
        float cloudRefl = smoothstep(0.46, 0.78, vnoise(xz * vec2(0.015, 0.028) + vec2(uT * 0.02, 0.0)));
        skyRefl = mix(skyRefl, vec3(0.95, 0.98, 1.0), cloudRefl * 0.28);

        // Deep water body color with subtle turquoise variation & shadow darkening under ramp/pier
        float bodyTone = vnoise(xz * 0.08 + vec2(0.0, uT * 0.08));
        vec3 waterBody = mix(uDeep, uShallow, bodyTone * 0.75);
        // Subtle ambient shadow darkening directly beneath the wooden ramp & pier!
        float underRamp = smoothstep(5.4, 3.2, abs(xz.x)) * smoothstep(28.0, 24.0, xz.y) * smoothstep(-32.0, -28.0, xz.y);
        waterBody *= mix(1.0, 0.56, underRamp * 0.75);

        vec3 col = mix(waterBody, skyRefl, clamp(fresnel, 0.0, 0.92));

        // Crisp sunlit wave crest highlights + sparkling sun glitter
        float crest = smoothstep(0.18, 0.42, h0);
        col += vec3(0.10, 0.14, 0.18) * crest * (1.0 - clamp(dist / 90.0, 0.0, 1.0));

        vec3 H = normalize(uSunDir + V);
        float specBroad = pow(max(dot(N, H), 0.0), 36.0) * 0.35;
        float specSharp = pow(max(dot(N, H), 0.0), 220.0) * 1.25;
        col += uSunColor * (specBroad + specSharp);

        // Soft frothy white foam ring around submerged ramp/pier support posts (looks like real moving fjord tide!)
        float postMask = smoothstep(5.2, 3.6, abs(xz.x)) * smoothstep(2.0, -4.0, xz.y) * smoothstep(-31.0, -26.0, xz.y);
        float foamNoise = vnoise(xz * 0.9 + vec2(uT * 0.4, -uT * 0.35));
        float trussFoam = postMask * smoothstep(0.58, 0.86, foamNoise) * 0.36;
        col = mix(col, vec3(0.92, 0.97, 1.0), trussFoam);

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `,
  });

  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), mat);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.set(...pos);
  mesh.receiveShadow = true;

  return {
    object: mesh,
    update: (f: number) => {
      mat.uniforms.uT.value = f / 30;
    },
  };
};

/** `cinemaSplash`: Semi-realistic multi-scale foaming fjord splash (fine glistening droplets + airy white mist puffs + frothy water rings). */
export const buildCinemaSplash = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group();
  const size = (p.size ?? 1.2) as number;
  const at = (p.at ?? 0) as number;
  root.position.set(...((p.pos ?? [0, -2.8, 0]) as P3));

  const r = rng(seed + 31);
  // Crisp soft radial mist sprite texture for fine water spray
  const cvs = document.createElement("canvas");
  cvs.width = 128; cvs.height = 128;
  const g = cvs.getContext("2d")!;
  const rad = g.createRadialGradient(64, 64, 4, 64, 64, 60);
  rad.addColorStop(0.0, "rgba(248,253,255,0.92)");
  rad.addColorStop(0.45, "rgba(225,244,252,0.52)");
  rad.addColorStop(1.0, "rgba(210,238,250,0.0)");
  g.fillStyle = rad;
  g.fillRect(0, 0, 128, 128);
  const mistTex = new THREE.CanvasTexture(cvs);
  mistTex.colorSpace = THREE.SRGBColorSpace;

  // 280 fine gleaming water droplets (smaller, sharper & more natural than huge cartoon blobs!)
  const dropMat = phys({
    color: "#e6f6fc",
    roughness: 0.12,
    metalness: 0.05,
    clearcoat: 0.85,
    transparent: true,
    opacity: 0.90,
  });
  const N = 280;
  const drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 7, 5), dropMat, N);
  drops.frustumCulled = false;
  root.add(drops);

  const dropData = Array.from({ length: N }, (_, i) => {
    const crown = i < 190;
    const a = r() * Math.PI * 2;
    return {
      a,
      out: (crown ? 2.6 + r() * 3.8 : r() * 1.8) * size,
      up: (crown ? 5.5 + r() * 6.5 : 10.0 + r() * 8.5) * Math.sqrt(size),
      rad0: (crown ? 0.75 : 0.28) * size * (0.5 + r() * 0.7),
      sz: (0.025 + r() * 0.068) * size,
    };
  });

  // 18 translucent misty spray plumes bursting upward & outward (transparent + depthWrite: false -> zero AO artifacts!)
  const mists = Array.from({ length: 18 }, () => {
    const a = r() * Math.PI * 2;
    const mat = new THREE.SpriteMaterial({
      map: mistTex,
      transparent: true,
      depthWrite: false,
      opacity: 0.0,
    });
    const sp = new THREE.Sprite(mat);
    root.add(sp);
    return {
      sp,
      mat,
      a,
      out: (0.9 + r() * 2.4) * size,
      up: (3.2 + r() * 4.8) * Math.sqrt(size),
      baseSz: (1.3 + r() * 1.4) * size,
      delay: r() * 0.06,
    };
  });

  // 3 expanding frothy white surface rings sitting cleanly 0.05 above WATER_Y
  const ringMats = [0, 1, 2].map(() =>
    new THREE.MeshBasicMaterial({
      color: "#eef9ff",
      transparent: true,
      opacity: 0.85,
      depthWrite: false,
    }),
  );
  const rings = ringMats.map((m) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.84, 1.0, 48), m);
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.05;
    root.add(ring);
    return ring;
  });

  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
  const P = new THREE.Vector3(), V = new THREE.Vector3(), S = new THREE.Vector3();

  const update = (f: number) => {
    const t = (f - at) / 30;
    root.visible = t >= 0;
    if (t < 0) return;
    for (let i = 0; i < N; i++) {
      const d = dropData[i];
      P.set(Math.cos(d.a) * (d.rad0 + d.out * t), d.up * t - 15.5 * t * t, Math.sin(d.a) * (d.rad0 + d.out * t));
      V.set(Math.cos(d.a) * d.out, d.up - 31.0 * t, Math.sin(d.a) * d.out);
      const s = P.y < -0.15 ? 0.0001 : d.sz * Math.min(1, t * 18);
      Q.setFromUnitVectors(UP, V.lengthSq() > 1e-5 ? V.clone().normalize() : UP);
      S.set(s, s * (1 + Math.min(2.2, V.length() * 0.11)), s);
      drops.setMatrixAt(i, M.compose(P, Q, S));
    }
    drops.instanceMatrix.needsUpdate = true;

    for (const m of mists) {
      const u = t - m.delay;
      if (u <= 0 || u > 1.15) {
        m.sp.visible = false;
        continue;
      }
      m.sp.visible = true;
      const py = Math.max(0.25, m.up * u - 5.2 * u * u);
      m.sp.position.set(Math.cos(m.a) * m.out * u, py, Math.sin(m.a) * m.out * u);
      const sz = m.baseSz * (0.45 + u * 1.45);
      m.sp.scale.set(sz, sz, 1);
      m.mat.opacity = 0.72 * Math.sin(Math.min(1, u / 0.12) * Math.PI * 0.5) * Math.max(0, 1 - u / 1.15);
    }

    rings.forEach((ring, k) => {
      const u = t - k * 0.14;
      ring.visible = u > 0 && u < 1.5;
      if (!ring.visible) return;
      const radR = size * (0.65 + u * 4.4);
      ring.scale.set(radR, radR, 1);
      ringMats[k].opacity = 0.78 * Math.max(0, 1 - u / 1.5);
    });
  };

  update(0);
  return { object: root, update };
};

function buildTrophyMesh(scale = 1.0): THREE.Group {
  const g = new THREE.Group();
  const gold = phys({
    color: "#f6be24",
    roughness: 0.14,
    metalness: 0.94,
    clearcoat: 0.72,
    clearcoatRoughness: 0.10,
  });
  const goldBright = phys({
    color: "#ffdc62",
    roughness: 0.10,
    metalness: 0.96,
    clearcoat: 0.80,
  });
  const woodBase = phys({
    color: "#382015",
    roughness: 0.38,
    clearcoat: 0.42,
  });

  // Tiered mahogany & gold pedestal base (bottom sits cleanly at y = 0.0!)
  const baseBot = new THREE.Mesh(new THREE.CylinderGeometry(0.54, 0.62, 0.24, 24), woodBase);
  baseBot.position.y = 0.12;
  baseBot.castShadow = true;
  g.add(baseBot);

  const baseTrim = new THREE.Mesh(new THREE.CylinderGeometry(0.49, 0.53, 0.09, 24), gold);
  baseTrim.position.y = 0.285;
  baseTrim.castShadow = true;
  g.add(baseTrim);

  // Brass "#1" nameplate on front of base
  const plateCvs = document.createElement("canvas");
  plateCvs.width = 256; plateCvs.height = 128;
  const ctx = plateCvs.getContext("2d")!;
  ctx.fillStyle = "#f2be34"; ctx.fillRect(0, 0, 256, 128);
  ctx.strokeStyle = "#8a5a0c"; ctx.lineWidth = 10; ctx.strokeRect(8, 8, 240, 112);
  ctx.fillStyle = "#482806"; ctx.font = "900 76px Arial"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillText("#1", 128, 66);
  const plateTex = new THREE.CanvasTexture(plateCvs);
  plateTex.colorSpace = THREE.SRGBColorSpace;
  const plate = new THREE.Mesh(
    new RoundedBoxGeometry(0.46, 0.17, 0.04, 2, 0.01),
    phys({ map: plateTex, roughness: 0.24, metalness: 0.72 }),
  );
  plate.position.set(0, 0.13, 0.56);
  g.add(plate);

  // Sculpted LatheGeometry Championship Chalice (fluted stem + wide glowing cup + rolled lip!)
  const profile: [number, number][] = [
    [0.01, 0.32],
    [0.38, 0.33],
    [0.30, 0.42],
    [0.14, 0.54],
    [0.18, 0.66],
    [0.12, 0.78],
    [0.24, 0.90],
    [0.44, 1.06],
    [0.54, 1.32],
    [0.58, 1.62],
    [0.64, 1.78],
    [0.68, 1.84],
    [0.63, 1.88],
    [0.56, 1.82],
    [0.48, 1.46],
    [0.34, 1.12],
    [0.01, 1.00],
  ];
  const cupGeo = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), 32);
  const cup = new THREE.Mesh(cupGeo, gold);
  cup.castShadow = true;
  cup.receiveShadow = true;
  g.add(cup);

  const collar1 = new THREE.Mesh(new THREE.TorusGeometry(0.56, 0.035, 10, 32), goldBright);
  collar1.rotation.x = Math.PI / 2;
  collar1.position.y = 1.60;
  g.add(collar1);

  const collar2 = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.032, 10, 24), goldBright);
  collar2.rotation.x = Math.PI / 2;
  collar2.position.y = 0.66;
  g.add(collar2);

  for (const s of [-1, 1]) {
    const pts = [
      new THREE.Vector3(s * 0.55, 1.66, 0),
      new THREE.Vector3(s * 0.96, 1.68, 0),
      new THREE.Vector3(s * 1.02, 1.36, 0),
      new THREE.Vector3(s * 0.80, 1.08, 0),
      new THREE.Vector3(s * 0.44, 1.04, 0),
    ];
    const hGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.068, 10, false);
    const hMesh = new THREE.Mesh(hGeo, goldBright);
    hMesh.castShadow = true;
    g.add(hMesh);
  }

  g.scale.setScalar(scale);
  return g;
}

/** `goldenTrophy`: hero gold championship cup. Sits on `keys` or follows actor hand(s) from `handFrom`..`handUntil`. */
export const buildGoldenTrophy = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const cup = buildTrophyMesh(p.scale ?? 1.0);
  root.add(cup);

  const keys = (p.keys ?? []) as PoseKey[];
  const handFrom = (p.handFrom ?? -1) as number;
  const handUntil = (p.handUntil ?? 1e9) as number;
  const offset = (p.offset ?? [0, 0, 0]) as P3;
  const handRot = (p.rot ?? [0, 0, 0]) as P3;
  const spin = (p.spin ?? 0) as number;

  const evalPose = (f: number) => {
    if (!keys.length) return;
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    const u = a === b ? 0 : ease((b.ease ?? "linear") as never, Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
    const mix = (x: number, y: number) => x + (y - x) * u;
    root.position.set(mix(a.pos[0], b.pos[0]), mix(a.pos[1], b.pos[1]), mix(a.pos[2], b.pos[2]));
    const r0 = a.rot ?? [0, 0, 0], r1 = b.rot ?? r0;
    root.rotation.set(
      THREE.MathUtils.degToRad(mix(r0[0], r1[0])),
      THREE.MathUtils.degToRad(mix(r0[1], r1[1])),
      THREE.MathUtils.degToRad(mix(r0[2], r1[2])),
    );
    const sc = mix(a.scale ?? 1, b.scale ?? (a.scale ?? 1));
    root.scale.setScalar(sc);
  };

  const update = (f: number) => {
    const hands = root.userData.hands as THREE.Vector3[] | undefined;
    if (hands && hands.length > 0 && f >= handFrom && f <= handUntil) {
      const avg = new THREE.Vector3();
      for (const h of hands) avg.add(h);
      avg.multiplyScalar(1 / hands.length);
      root.position.set(avg.x + offset[0], avg.y + offset[1], avg.z + offset[2]);
      root.rotation.set(
        THREE.MathUtils.degToRad(handRot[0]),
        THREE.MathUtils.degToRad(handRot[1]),
        THREE.MathUtils.degToRad(handRot[2]),
      );
    } else {
      evalPose(f);
    }
    if (spin) cup.rotation.y = (f / 30) * spin;
  };

  update(0);
  return { object: root, update };
};

/** `goldSparkles`: crisp twinkling 4-point gold star sparkles (transparent, depthWrite: false -> zero AO artifacts!). */
export const buildGoldSparkles = (p: Record<string, any>, seed: number): Vfx => {
  const root = new THREE.Group();
  const center = (p.pos ?? [0, 0, 0]) as P3;
  const radius = (p.radius ?? 1.2) as number;
  const count = (p.count ?? 10) as number;
  const f0 = (p.f0 ?? 0) as number;
  root.position.set(...center);

  const cvs = document.createElement("canvas");
  cvs.width = 128; cvs.height = 128;
  const g = cvs.getContext("2d")!;
  const rad = g.createRadialGradient(64, 64, 2, 64, 64, 58);
  rad.addColorStop(0, "rgba(255,255,235,1)");
  rad.addColorStop(0.25, "rgba(255,222,95,0.85)");
  rad.addColorStop(1, "rgba(255,200,40,0)");
  g.fillStyle = rad;
  g.fillRect(0, 0, 128, 128);
  g.fillStyle = "#fffef0";
  g.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const rr = i % 2 === 0 ? 58 : 10;
    if (i === 0) g.moveTo(64 + Math.cos(a) * rr, 64 + Math.sin(a) * rr);
    else g.lineTo(64 + Math.cos(a) * rr, 64 + Math.sin(a) * rr);
  }
  g.closePath();
  g.fill();
  const tex = new THREE.CanvasTexture(cvs);
  tex.colorSpace = THREE.SRGBColorSpace;

  const r = rng(seed + 77);
  const stars = Array.from({ length: count }, (_, i) => {
    const mat = new THREE.SpriteMaterial({
      map: tex,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      opacity: 0.9,
    });
    const sp = new THREE.Sprite(mat);
    const a = (i / count) * Math.PI * 2 + r() * 0.6;
    const dist = radius * (0.35 + r() * 0.65);
    const y0 = (r() - 0.35) * radius * 1.15;
    sp.position.set(Math.cos(a) * dist, y0, Math.sin(a) * dist);
    root.add(sp);
    return { sp, mat, phase: r() * Math.PI * 2, speed: 0.22 + r() * 0.18, baseSize: (0.28 + r() * 0.36) * (p.size ?? 1.0), y0 };
  });

  const update = (f: number) => {
    const active = f >= f0;
    root.visible = active;
    if (!active) return;
    const t = f - f0;
    const env = Math.min(1, t / 6);
    for (const s of stars) {
      const pulse = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * s.speed + s.phase), 2);
      const sz = s.baseSize * pulse * env;
      s.sp.scale.set(sz, sz, 1);
      s.sp.position.y = s.y0 + Math.sin(t * 0.1 + s.phase) * 0.12;
      s.mat.opacity = 0.95 * pulse * env;
    }
  };

  update(0);
  return { object: root, update };
};
