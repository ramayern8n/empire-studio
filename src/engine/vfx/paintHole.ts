// VFX & Hero Props for funny-paint-hole ("It's Just Paint... Right?"):
// - spawnPad: classic Roblox Spawn Location platform with animated iridescent forcefield respawn rings
// - pitDust: chalky grey dust puff bursts under jumping/tapping sneakers
// - sunShaft: volumetric Fresnel daylight beam pouring down the pit shaft onto Brian (S7)
// - paintBucketProp: spilled grey 3D-paint can, glossy paint puddle, wooden brush & dropped smartphone (S7)
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { hash01 } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

/** Crisp Roblox-inspired Spawn Location top decal texture. */
const makeSpawnDecalTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  g.fillStyle = "#b8c0cc";
  g.fillRect(0, 0, 512, 512);

  // Subtle metallic bevel frame
  g.strokeStyle = "#8d96a6";
  g.lineWidth = 18;
  g.strokeRect(18, 18, 476, 476);

  // Outer glowing white/cyan circle
  g.strokeStyle = "#ffffff";
  g.lineWidth = 22;
  g.beginPath();
  g.arc(256, 256, 156, 0, Math.PI * 2);
  g.stroke();

  // Inner circle
  g.lineWidth = 14;
  g.beginPath();
  g.arc(256, 256, 78, 0, Math.PI * 2);
  g.stroke();

  // 4 cardinal compass rays (iconic classic SpawnLocation emblem!)
  g.fillStyle = "#ffffff";
  for (let i = 0; i < 4; i++) {
    g.save();
    g.translate(256, 256);
    g.rotate((i * Math.PI) / 2);
    g.beginPath();
    g.moveTo(-18, -110);
    g.lineTo(0, -214);
    g.lineTo(18, -110);
    g.closePath();
    g.fill();
    g.restore();
  }
  // Small center star/dot
  g.beginPath();
  g.arc(256, 256, 28, 0, Math.PI * 2);
  g.fill();

  return toTexture(canvas);
};

/** Classic Roblox Spawn Pad with rising cyan-white respawn forcefield rings & sparkle motes! */
export const buildSpawnPad = (p: Record<string, any>): Vfx => {
  const pos = (p.pos ?? [-5.2, 0, -3.5]) as [number, number, number];
  const burstF = (p.burstF as number) ?? 0;
  const g = new THREE.Group();
  g.position.set(...pos);

  // Beveled metallic slate pad resting cleanly on y = 0 (height 0.24, center y = 0.12)
  const padMat = phys({ color: "#9da6b5", roughness: 0.36, metalness: 0.45, clearcoat: 0.35 });
  const pad = new THREE.Mesh(new RoundedBoxGeometry(3.4, 0.24, 3.4, 3, 0.08), padMat);
  pad.position.y = 0.12;
  pad.castShadow = true;
  pad.receiveShadow = true;
  g.add(pad);

  // Crisp top decal plane offset safely above pad top (0.24 + 0.025 = 0.265 -> ZERO Z-fighting!)
  const decalMat = phys({
    map: makeSpawnDecalTex(),
    roughness: 0.32,
    metalness: 0.15,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1,
  });
  const decal = new THREE.Mesh(new THREE.PlaneGeometry(3.05, 3.05), decalMat);
  decal.rotation.x = -Math.PI / 2;
  decal.position.y = 0.265;
  decal.receiveShadow = true;
  g.add(decal);

  // ForceField Fresnel translucent respawn dome + 3 rising cyan/gold rings (depthWrite: false -> zero AO artifacts!)
  const ffMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: { uAlpha: { value: 0.0 }, uColor: { value: new THREE.Color("#68e1ff") } },
    vertexShader: /* glsl */ `
      varying vec3 vNorm; varying vec3 vView; varying float vY;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vNorm = normalize(normalMatrix * normal);
        vView = normalize(-mv.xyz);
        vY = position.y;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform float uAlpha; uniform vec3 uColor;
      varying vec3 vNorm; varying vec3 vView; varying float vY;
      void main() {
        float ndv = clamp(abs(dot(normalize(vNorm), normalize(vView))), 0.0, 1.0);
        float fres = pow(max(0.0001, 1.0 - ndv), 2.2);
        float scan = 0.72 + 0.28 * sin(vY * 8.0);
        float a = clamp((0.14 + 0.86 * fres) * scan * uAlpha, 0.0, 1.0);
        gl_FragColor = vec4(uColor * (1.2 + fres * 0.8), a);
      }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(2.85, 24, 18), ffMat);
  dome.position.y = 2.9;
  g.add(dome);

  const rings: { mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; phase: number }[] = [];
  for (let i = 0; i < 3; i++) {
    const rMat = new THREE.MeshBasicMaterial({
      color: i === 1 ? "#ffe28a" : "#7ee8ff",
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    const rMesh = new THREE.Mesh(new THREE.TorusGeometry(1.75, 0.055, 10, 32), rMat);
    rMesh.rotation.x = Math.PI / 2;
    g.add(rMesh);
    rings.push({ mesh: rMesh, mat: rMat, phase: i * 4 });
  }

  return {
    object: g,
    update: (f) => {
      const dt = f - burstF;
      if (dt < 0 || dt > 28) {
        dome.visible = false;
        rings.forEach((r) => { r.mesh.visible = false; });
        return;
      }
      // Forcefield sphere flashes crisp at respawn (dt = 0..22) and fades smoothly
      const u = dt / 24;
      const pulse = Math.sin(dt * 1.15) * 0.14 + 0.86;
      const alpha = Math.max(0, 1 - u * u) * 0.78 * pulse;
      dome.visible = alpha > 0.01;
      ffMat.uniforms.uAlpha.value = alpha;
      const sc = 0.92 + Math.min(1, dt / 6) * 0.12;
      dome.scale.set(sc, sc, sc);

      for (const r of rings) {
        const rd = dt - r.phase;
        if (rd < 0 || rd > 18) {
          r.mesh.visible = false;
          continue;
        }
        const ru = rd / 18;
        r.mesh.visible = true;
        r.mesh.position.y = 0.35 + ru * 5.2;
        const rs = 0.85 + ru * 0.45;
        r.mesh.scale.set(rs, rs, 1);
        r.mat.opacity = Math.sin(ru * Math.PI) * 0.72;
      }
    },
  };
};

/** Soft chalky dust burst puffs for jumps, solid-hole bounces & foot taps (zero black-frame scale-0 bugs!). */
export const buildPitDust = (p: Record<string, any>, seed: number): Vfx => {
  type Burst = { f: number; pos: [number, number, number]; size?: number; count?: number };
  const bursts: Burst[] = p.bursts ?? [];
  const life = (p.life as number) ?? 14;
  const g = new THREE.Group();

  const items: { mesh: THREE.Mesh; mat: THREE.MeshStandardMaterial; b: Burst; idx: number }[] = [];
  const geo = new THREE.SphereGeometry(0.24, 10, 8);
  bursts.forEach((b, bi) => {
    const cnt = b.count ?? 7;
    for (let i = 0; i < cnt; i++) {
      const mat = new THREE.MeshStandardMaterial({
        color: "#e6e2da",
        roughness: 0.95,
        transparent: true,
        opacity: 0,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.visible = false;
      g.add(mesh);
      items.push({ mesh, mat, b, idx: bi * 31 + i });
    }
  });

  return {
    object: g,
    update: (f) => {
      for (const it of items) {
        const age = f - it.b.f;
        if (age < 0 || age > life) {
          it.mesh.visible = false;
          continue;
        }
        const u = age / life;
        const ang = hash01(seed + it.idx, 1) * Math.PI * 2;
        const spd = (0.65 + hash01(seed + it.idx, 2) * 0.95) * (it.b.size ?? 1);
        const rise = (0.28 + hash01(seed + it.idx, 3) * 0.48) * (it.b.size ?? 1);
        const easeOut = 1 - (1 - u) * (1 - u);
        it.mesh.visible = true;
        it.mesh.position.set(
          it.b.pos[0] + Math.cos(ang) * spd * easeOut,
          it.b.pos[1] + 0.14 + rise * easeOut,
          it.b.pos[2] + Math.sin(ang) * spd * easeOut,
        );
        const s = Math.max(0.08, (0.55 + u * 0.95) * (it.b.size ?? 1));
        it.mesh.scale.set(s, s * 0.72, s);
        it.mat.opacity = Math.max(0, (1 - u) * (1 - u) * 0.62);
      }
    },
  };
};

/** Volumetric Fresnel shaft of London daylight pouring down the pit onto Brian + drifting dust motes! */
export const buildSunShaft = (p: Record<string, any>, seed: number): Vfx => {
  const pos = (p.pos ?? [0, -28.0, -0.2]) as [number, number, number];
  const height = (p.height as number) ?? 24.0;
  const g = new THREE.Group();
  g.position.set(...pos);

  // Soft Fresnel + vertical-fade volumetric shaft cone (NO sharp geometric edges!)
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uColor: { value: new THREE.Color("#ffefc8") },
      uIntensity: { value: (p.intensity as number) ?? 0.22 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv; varying vec3 vNorm; varying vec3 vView;
      void main() {
        vUv = uv;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vNorm = normalize(normalMatrix * normal);
        vView = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor; uniform float uIntensity;
      varying vec2 vUv; varying vec3 vNorm; varying vec3 vView;
      void main() {
        float ndv = clamp(abs(dot(normalize(vNorm), normalize(vView))), 0.0, 1.0);
        float facing = pow(max(0.0001, ndv), 1.7);
        float vFade = smoothstep(0.0, 0.25, vUv.y) * smoothstep(1.0, 0.72, vUv.y);
        float a = clamp(facing * vFade * uIntensity, 0.0, 1.0);
        gl_FragColor = vec4(uColor * a, a);
      }`,
  });
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 3.8, height, 28, 1, true), mat);
  cone.position.y = height / 2 + 0.1;
  g.add(cone);

  // Gently drifting golden dust motes floating inside the beam
  const N = 45;
  const moteGeo = new THREE.SphereGeometry(0.036, 6, 6);
  const moteMat = new THREE.MeshBasicMaterial({ color: "#fff6d8", transparent: true, opacity: 0.72, depthWrite: false });
  const motes: { mesh: THREE.Mesh; x0: number; y0: number; z0: number; ph: number; sp: number }[] = [];
  for (let i = 0; i < N; i++) {
    const a = hash01(seed + i, 1) * Math.PI * 2;
    const rad = hash01(seed + i, 2) * 2.5;
    const m = new THREE.Mesh(moteGeo, moteMat);
    const x0 = Math.cos(a) * rad;
    const y0 = 0.6 + hash01(seed + i, 3) * 8.5;
    const z0 = Math.sin(a) * rad;
    m.position.set(x0, y0, z0);
    g.add(m);
    motes.push({ mesh: m, x0, y0, z0, ph: hash01(seed + i, 4) * 6.28, sp: 0.03 + hash01(seed + i, 5) * 0.04 });
  }

  return {
    object: g,
    update: (f) => {
      for (const m of motes) {
        m.mesh.position.set(
          m.x0 + Math.sin(f * m.sp + m.ph) * 0.22,
          m.y0 + Math.cos(f * m.sp * 0.7 + m.ph) * 0.18,
          m.z0 + Math.sin(f * m.sp * 0.8 + m.ph * 1.4) * 0.18,
        );
      }
    },
  };
};

/** Spilled grey 3D-paint bucket + brush + glossy paint puddle + dropped phone at the pit bottom (S7 punchline!). */
export const buildPaintBucketProp = (p: Record<string, any>): Vfx => {
  const pos = (p.pos ?? [1.85, -28.0, 0.75]) as [number, number, number];
  const g = new THREE.Group();
  g.position.set(...pos);

  const tinMat = phys({ color: "#cfd5de", roughness: 0.28, metalness: 0.82, side: THREE.DoubleSide });
  const labelMat = phys({ color: "#e84836", roughness: 0.45, clearcoat: 0.25 });
  const paintMat = phys({ color: "#8c939c", roughness: 0.16, clearcoat: 0.92, clearcoatRoughness: 0.1 });
  const woodMat = phys({ color: "#b6804c", roughness: 0.65 });

  // Tipped hollow metallic paint can (openEnded: true + recessed paint inside -> ZERO Z-fighting!)
  const canGroup = new THREE.Group();
  canGroup.position.set(0, 0.46, 0);
  canGroup.rotation.set(0.18, -0.55, Math.PI / 2 - 0.06);
  g.add(canGroup);

  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.42, 0.92, 24, 1, true), tinMat);
  body.castShadow = true; canGroup.add(body);
  const bottomCap = new THREE.Mesh(new THREE.CylinderGeometry(0.415, 0.415, 0.04, 24), tinMat);
  bottomCap.position.y = -0.44; canGroup.add(bottomCap);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.035, 10, 24), tinMat);
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.46; canGroup.add(rim);
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.455, 0.435, 0.48, 24, 1, true), labelMat);
  label.position.y = -0.02; canGroup.add(label);
  const innerPaint = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.39, 0.06, 20), paintMat);
  innerPaint.position.y = 0.22; canGroup.add(innerPaint);

  // Glossy spilled grey paint puddle oozing from the tipped can (y = 0.035 -> clean clearance above floor!)
  const puddle = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.98, 0.035, 28), paintMat);
  puddle.scale.set(1.25, 1, 0.82);
  puddle.position.set(-0.78, 0.022, 0.34);
  puddle.receiveShadow = true;
  g.add(puddle);

  // Paintbrush resting across the puddle edge
  const brush = new THREE.Group();
  brush.position.set(-0.62, 0.08, 0.85);
  brush.rotation.set(0, 0.65, 0);
  g.add(brush);
  const handle = new THREE.Mesh(new RoundedBoxGeometry(0.88, 0.09, 0.14, 2, 0.03), woodMat);
  handle.castShadow = true; brush.add(handle);
  const ferrule = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.11, 0.32), tinMat);
  ferrule.position.x = 0.46; brush.add(ferrule);
  const bristles = new THREE.Mesh(new RoundedBoxGeometry(0.32, 0.1, 0.34, 2, 0.03), paintMat);
  bristles.position.x = 0.68; brush.add(bristles);

  // Real guy's dropped black smartphone lying screen-up on the left side of Brian!
  const phoneGroup = new THREE.Group();
  phoneGroup.position.set(-2.75, 0.045, 0.52);
  phoneGroup.rotation.y = 0.42;
  g.add(phoneGroup);
  const phoneBody = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.06, 0.88, 2, 0.025), phys({ color: "#1a1c22", roughness: 0.3, metalness: 0.6 }));
  phoneBody.castShadow = true; phoneGroup.add(phoneBody);
  const screenGlow = new THREE.Mesh(
    new THREE.PlaneGeometry(0.38, 0.78),
    phys({ color: "#8ad4ff", emissive: "#58b4ff", emissiveIntensity: 0.55, roughness: 0.12 }),
  );
  screenGlow.rotation.x = -Math.PI / 2;
  screenGlow.position.y = 0.038;
  phoneGroup.add(screenGlow);

  return { object: g, update: () => {} };
};
