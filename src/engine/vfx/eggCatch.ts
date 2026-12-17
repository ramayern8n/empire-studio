// Empire Cinema VFX for `funny-egg-catch`:
// 1. `heroEgg`: Sculpted LatheGeometry speckled brown egg with smooth rolling motion, fall arc, and instant crack-splat
//    into glossy egg-white puddle + plump golden yolk dome + jagged split eggshell halves + splatter droplets!
// 2. `eggCarton`: Molded lilac/grey 12-egg carton filled with 12 sculpted brown eggs; held in Erik's hand via `handOf`,
//    then flung away wildly at `throwAt` with several eggs popping loose and tumbling in comical arcs!
// 3. `islandSmash`: Dramatic plaster/wood chunk burst + billowing cartoon dust cloud + shock ring on island impact!
// 4. `diveStreaks`: Dynamic floor-slide speed puffs & air streaks trailing behind Erik's horizontal Superman belly-dive!
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { evalTrack, type Key } from "../core/ease";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx, VfxBuilder } from "./index";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

/** Smooth realistic sculpted egg profile via LatheGeometry (centered vertically around y = 0, radius ~0.18, height ~0.46). */
let EGG_GEO: THREE.BufferGeometry | null = null;
const eggGeo = () => {
  if (EGG_GEO) return EGG_GEO;
  const pts: THREE.Vector2[] = [];
  const steps = 20;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps; // 0 = bottom (wider), 1 = top (narrower pointed tip)
    const ang = t * Math.PI;
    const y = -Math.cos(ang) * 0.23;
    const taper = 1 - 0.16 * Math.pow(t, 1.35);
    const r = Math.max(0.002, Math.sin(ang) * 0.185 * taper);
    pts.push(new THREE.Vector2(r, y));
  }
  EGG_GEO = new THREE.LatheGeometry(pts, 24);
  EGG_GEO.computeVertexNormals();
  return EGG_GEO;
};

let EGG_MAT: THREE.MeshPhysicalMaterial | null = null;
const eggMat = () => {
  if (EGG_MAT) return EGG_MAT;
  const r = rng(303);
  const { canvas, ctx: g } = makeCanvas(256, 256);
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, "#d89a64");
  gr.addColorStop(0.5, "#cc8950");
  gr.addColorStop(1, "#be7a42");
  g.fillStyle = gr;
  g.fillRect(0, 0, 256, 256);
  // Delicate organic eggshell speckles
  for (let i = 0; i < 320; i++) {
    const x = r() * 256, y = r() * 256, rad = 0.8 + r() * 2.2;
    g.fillStyle = r() < 0.65 ? "rgba(110,60,24,0.16)" : "rgba(255,232,208,0.14)";
    g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
  }
  EGG_MAT = phys({
    map: toTexture(canvas),
    roughness: 0.38,
    clearcoat: 0.24,
    clearcoatRoughness: 0.34,
  });
  return EGG_MAT;
};

/** Half broken jagged eggshell cup for cracked-egg splat comedy! */
const halfShellGeo = (top: boolean) => {
  const pts: THREE.Vector2[] = [];
  const start = top ? 10 : 0;
  const end = top ? 20 : 10;
  for (let i = start; i <= end; i++) {
    const t = i / 20;
    const ang = t * Math.PI;
    const y = -Math.cos(ang) * 0.23;
    const taper = 1 - 0.16 * Math.pow(t, 1.35);
    const r = Math.max(0.002, Math.sin(ang) * 0.185 * taper);
    pts.push(new THREE.Vector2(r, y));
  }
  const geo = new THREE.LatheGeometry(pts, 18);
  geo.computeVertexNormals();
  return geo;
};

/**
 * `heroEgg`: Sculpted brown egg that sits, rolls, falls, and optionally CRACKS into a gooey sunny-side-up splat!
 * Params:
 *  - pos: [x,y,z] static default position
 *  - xKeys / yKeys / zKeys: Key[] trajectories
 *  - scale: number (default 1.0 — ~0.46 studs long, very readable on portrait 9:16!)
 *  - rollAxis: "z" | "x" (default "z")
 *  - rollSpeed: number (radians per stud of X travel, default 4.2)
 *  - crackAt: number (frame when the egg cracks open into splat + shells!)
 *  - splatPos: [x,y,z] exact landing position of the splat puddle (defaults to egg pos at crackAt)
 *  - splatNormalRot: [rx,ry,rz] degrees tilt of splat (e.g. slight tilt on Erik's stuck shorts!)
 *  - hideAfter: number (frame to hide if egg falls out of sight)
 */
export const buildHeroEgg: VfxBuilder = (p, seed) => {
  const root = new THREE.Group();
  const sc = p.scale ?? 1.25;
  const basePos: [number, number, number] = p.pos ?? [5.4, 3.06, 0.0];
  const xK: Key[] | undefined = p.xKeys;
  const yK: Key[] | undefined = p.yKeys;
  const zK: Key[] | undefined = p.zKeys;
  const crackAt: number = p.crackAt ?? 99999;
  const hideAfter: number = p.hideAfter ?? 99999;
  const splatRot: [number, number, number] = p.splatNormalRot ?? [0, 0, 0];

  // Whole rolling egg (lying horizontally along X/Z so it rolls naturally!)
  const wholeGrp = new THREE.Group();
  const eggMesh = new THREE.Mesh(eggGeo(), eggMat());
  eggMesh.rotation.z = Math.PI / 2;
  eggMesh.scale.setScalar(sc);
  eggMesh.castShadow = true;
  eggMesh.receiveShadow = true;
  wholeGrp.add(eggMesh);
  root.add(wholeGrp);

  // Cracked splat group (hidden until crackAt!)
  const splatGrp = new THREE.Group();
  splatGrp.visible = false;
  splatGrp.rotation.set(
    THREE.MathUtils.degToRad(splatRot[0]),
    THREE.MathUtils.degToRad(splatRot[1]),
    THREE.MathUtils.degToRad(splatRot[2]),
  );

  // Organic amoeba-shaped glossy warm-cream egg-white puddle (clear of surface by 0.04 studs -> pops cleanly on white shorts!)
  const whiteMat = phys({
    color: "#fff3cc",
    roughness: 0.12,
    clearcoat: 0.96,
    clearcoatRoughness: 0.06,
    transparent: true,
    opacity: 0.94,
  });
  const whiteShape = new THREE.Shape();
  const r = rng(seed + 41);
  const lobes = 14;
  for (let i = 0; i <= lobes; i++) {
    const a = (i / lobes) * Math.PI * 2;
    const rad = (0.56 + 0.16 * Math.sin(a * 3 + 0.7) + 0.09 * Math.cos(a * 5)) * sc;
    const px = Math.cos(a) * rad, py = Math.sin(a) * rad * 0.84;
    if (i === 0) whiteShape.moveTo(px, py);
    else whiteShape.lineTo(px, py);
  }
  whiteShape.closePath();
  const whiteGeo = new THREE.ExtrudeGeometry(whiteShape, {
    depth: 0.045 * sc,
    bevelEnabled: true,
    bevelThickness: 0.02 * sc,
    bevelSize: 0.025 * sc,
    bevelSegments: 3,
  });
  whiteGeo.rotateX(-Math.PI / 2);
  const whiteMesh = new THREE.Mesh(whiteGeo, whiteMat);
  whiteMesh.position.y = 0.035;
  whiteMesh.receiveShadow = true;
  splatGrp.add(whiteMesh);

  // Plump glossy golden-orange egg yolk dome sitting proudly in the center!
  const yolkMat = phys({
    color: "#ffae18",
    emissive: "#482400",
    emissiveIntensity: 0.12,
    roughness: 0.10,
    clearcoat: 1.0,
    clearcoatRoughness: 0.05,
  });
  const yolkMesh = new THREE.Mesh(new THREE.SphereGeometry(0.24 * sc, 24, 16), yolkMat);
  yolkMesh.scale.set(1.08, 0.56, 1.0);
  yolkMesh.position.set(0.03 * sc, 0.11 * sc, 0.02 * sc);
  yolkMesh.castShadow = true;
  splatGrp.add(yolkMesh);

  // Two split jagged eggshell halves bouncing slightly outward on impact
  const shellMat = eggMat().clone();
  shellMat.side = THREE.DoubleSide;
  const shellA = new THREE.Mesh(halfShellGeo(false), shellMat);
  shellA.scale.setScalar(sc * 0.92);
  shellA.castShadow = true;
  const shellB = new THREE.Mesh(halfShellGeo(true), shellMat);
  shellB.scale.setScalar(sc * 0.92);
  shellB.castShadow = true;
  splatGrp.add(shellA, shellB);

  // Flying mini splash droplets (golden + white) that burst out at crackAt
  const drops: { m: THREE.Mesh; vx: number; vy: number; vz: number }[] = [];
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + r() * 0.4;
    const spd = 0.12 + r() * 0.16;
    const dm = new THREE.Mesh(
      new THREE.SphereGeometry((0.038 + r() * 0.028) * sc, 10, 8),
      i % 3 === 0 ? yolkMat : whiteMat,
    );
    splatGrp.add(dm);
    drops.push({ m: dm, vx: Math.cos(a) * spd, vy: 0.16 + r() * 0.14, vz: Math.sin(a) * spd });
  }
  root.add(splatGrp);

  const evalPos = (f: number): [number, number, number] => [
    xK ? evalTrack(xK, f) : basePos[0],
    yK ? evalTrack(yK, f) : basePos[1],
    zK ? evalTrack(zK, f) : basePos[2],
  ];

  const update = (f: number) => {
    if (f > hideAfter) {
      root.visible = false;
      return;
    }
    root.visible = true;
    const [x, y, z] = evalPos(f);
    if (f < crackAt) {
      wholeGrp.visible = true;
      splatGrp.visible = false;
      wholeGrp.position.set(x, y, z);
      // Natural rolling spin tied to horizontal travel
      const dx = x - (xK ? xK[0].v : basePos[0]);
      wholeGrp.rotation.set(0, 0, -dx * (p.rollSpeed ?? 4.2));
    } else {
      wholeGrp.visible = false;
      splatGrp.visible = true;
      const sp: [number, number, number] = p.splatPos ?? evalPos(crackAt);
      splatGrp.position.set(sp[0], sp[1], sp[2]);
      const dt = Math.max(0, f - crackAt);
      const pop = Math.min(1, dt / 4);
      const bounce = pop < 1 ? 0.5 + 0.5 * Math.sin(pop * Math.PI * 0.5) : 1;
      whiteMesh.scale.set(bounce * (1 + 0.06 * Math.min(1, dt / 18)), 1, bounce * (1 + 0.06 * Math.min(1, dt / 18)));
      // Yolk jiggle settle!
      const jig = Math.exp(-dt * 0.22) * Math.sin(dt * 1.4) * 0.18;
      yolkMesh.scale.set((1.08 + jig) * bounce, Math.max(0.2, (0.56 - jig * 0.6) * bounce), (1.0 + jig) * bounce);
      // Shell halves bounce outward & settle beside the yolk
      const sT = Math.min(1, dt / 9);
      const sArc = Math.sin(sT * Math.PI) * 0.36;
      shellA.position.set((-0.18 - 0.32 * sT) * sc, 0.14 * sc + sArc, (0.08 + 0.14 * sT) * sc);
      shellA.rotation.set(0.4 + sT * 1.1, 0.3, 1.2 + sT * 1.4);
      shellB.position.set((0.18 + 0.34 * sT) * sc, 0.14 * sc + sArc * 0.85, (-0.10 - 0.14 * sT) * sc);
      shellB.rotation.set(-0.5 - sT * 0.9, -0.4, -1.1 - sT * 1.3);
      // Splash droplets arc out and disappear cleanly after 14 frames
      for (const d of drops) {
        if (dt > 14) {
          d.m.visible = false;
        } else {
          d.m.visible = true;
          const t = dt;
          const dy = d.vy * t - 0.022 * t * t;
          d.m.position.set(d.vx * t, Math.max(0.03, 0.12 + dy), d.vz * t);
          d.m.scale.setScalar(Math.max(0.05, 1 - dt / 15));
        }
      }
    }
  };
  update(0);
  return { object: root, update };
};

/**
 * `eggCarton`: Molded lilac/lavender 12-egg carton filled with 12 sculpted brown eggs!
 * Held in Erik's right hand (`handOf` in `userData.hands`), then at `throwAt` frame detaches,
 * spins wildly up & backward to the left while 8 loose eggs scatter out in comical parabolic arcs!
 */
export const buildEggCarton: VfxBuilder = (p, seed) => {
  const root = new THREE.Group();
  const throwAt: number = p.throwAt ?? 16;
  const throwOrigin: [number, number, number] = p.throwOrigin ?? [-11.5, 4.4, -0.2];
  const throwVel: [number, number, number] = p.throwVel ?? [-0.46, 0.32, -0.18];
  const handOffset: [number, number, number] = p.handOffset ?? [0.05, 0.25, 0.08];

  const cartonGrp = new THREE.Group();
  const pulpMat = phys({ color: "#b6a4cc", roughness: 0.78, sheen: 0.12, sheenColor: new THREE.Color("#d0c0e6") });
  const pulpInner = phys({ color: "#9c8ab4", roughness: 0.86 });

  // Molded 2x6 egg tray base (width 1.65, height 0.24, depth 0.68)
  const base = new THREE.Mesh(new RoundedBoxGeometry(1.68, 0.22, 0.68, 3, 0.05), pulpMat);
  base.castShadow = true; base.receiveShadow = true;
  cartonGrp.add(base);
  // Rim lip around tray
  const rim = new THREE.Mesh(new RoundedBoxGeometry(1.76, 0.07, 0.76, 3, 0.025), pulpMat);
  rim.position.y = 0.09;
  cartonGrp.add(rim);
  // Inner recessed divider cups (6x2)
  for (let i = 0; i < 6; i++) {
    for (let j = 0; j < 2; j++) {
      const ex = -0.65 + i * 0.26, ez = -0.16 + j * 0.32;
      const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.08, 0.10, 12, 1, true), pulpInner);
      cup.position.set(ex, 0.11, ez);
      cartonGrp.add(cup);
    }
  }

  // 12 individual sculpted brown eggs sitting cleanly inside the carton — 8 of them scatter out on throw!
  const looseEggs: { m: THREE.Mesh; base: THREE.Vector3; vx: number; vy: number; vz: number; rx: number; rz: number; scatter: boolean }[] = [];
  const r = rng(seed + 77);
  for (let i = 0; i < 6; i++) {
    for (let j = 0; j < 2; j++) {
      const ex = -0.65 + i * 0.26, ez = -0.16 + j * 0.32;
      const em = new THREE.Mesh(eggGeo(), eggMat());
      em.scale.setScalar(0.56);
      em.position.set(ex, 0.21, ez);
      em.castShadow = true;
      const scatter = (i + j) % 3 !== 0; // 8 eggs pop loose into the air!
      if (!scatter) {
        cartonGrp.add(em);
      } else {
        root.add(em);
      }
      looseEggs.push({
        m: em,
        base: new THREE.Vector3(ex, 0.21, ez),
        vx: throwVel[0] * (0.7 + r() * 0.7) + (r() - 0.5) * 0.22,
        vy: throwVel[1] * (0.85 + r() * 0.65) + 0.08 + r() * 0.14,
        vz: throwVel[2] + (r() - 0.5) * 0.22,
        rx: (r() - 0.5) * 0.45,
        rz: (r() - 0.5) * 0.45,
        scatter,
      });
    }
  }
  root.add(cartonGrp);

  const update = (f: number) => {
    const hands = root.userData.hands as THREE.Vector3[] | undefined;
    if (f < throwAt) {
      // Held proudly in Erik's raised right hand!
      const h = hands?.[0];
      if (h) {
        cartonGrp.position.set(h.x + handOffset[0], h.y + handOffset[1], h.z + handOffset[2]);
      } else {
        cartonGrp.position.set(throwOrigin[0], throwOrigin[1], throwOrigin[2]);
      }
      // Subtle anticipation tilt right before flinging it away
      const windup = Math.max(0, (f - (throwAt - 5)) / 5);
      cartonGrp.rotation.set(0, 0, windup * 0.45);
      // Keep scattered eggs nestled cleanly inside the carton until throwAt
      for (const le of looseEggs) {
        if (!le.scatter) continue;
        const wp = le.base.clone().applyEuler(cartonGrp.rotation).add(cartonGrp.position);
        le.m.position.copy(wp);
        le.m.rotation.copy(cartonGrp.rotation);
      }
    } else {
      const dt = f - throwAt;
      // Carton sails wildly backward/left & tumbles end-over-end!
      const cx = throwOrigin[0] + throwVel[0] * dt;
      const cy = Math.max(0.22, throwOrigin[1] + throwVel[1] * dt - 0.022 * dt * dt);
      const cz = throwOrigin[2] + throwVel[2] * dt;
      cartonGrp.position.set(cx, cy, cz);
      cartonGrp.rotation.set(dt * 0.22, dt * 0.18, 0.45 + dt * 0.34);
      // 8 loose eggs pop out of the spinning carton in hilarious chaotic arcs!
      for (const le of looseEggs) {
        if (!le.scatter) continue;
        const sx = throwOrigin[0] + le.base.x + le.vx * dt;
        const sy = Math.max(0.14, throwOrigin[1] + le.base.y + le.vy * dt - 0.026 * dt * dt);
        const sz = throwOrigin[2] + le.base.z + le.vz * dt;
        le.m.position.set(sx, sy, sz);
        le.m.rotation.set(dt * le.rx, 0, dt * le.rz);
      }
    }
  };
  update(0);
  return { object: root, update };
};

/**
 * `islandSmash`: Explosive plaster/wood chunk burst + cartoon dust puffs + white impact ring at frame `t0`
 * when Erik rockets head-first into the side of the kitchen island!
 */
export const buildIslandSmash: VfxBuilder = (p, seed) => {
  const root = new THREE.Group();
  const pos: [number, number, number] = p.pos ?? [4.0, 1.05, -0.24];
  const t0: number = p.t0 ?? 10;
  root.position.set(...pos);

  const r = rng(seed + 113);
  const plasterMat = phys({ color: "#f0eae0", roughness: 0.72 });
  const woodMat = phys({ color: "#b69262", roughness: 0.84 });
  const dustMat = phys({ color: "#f6f2eb", roughness: 0.95, transparent: true, opacity: 0.86, depthWrite: false });
  const ringMat = new THREE.MeshBasicMaterial({ color: "#fff8e8", transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false });

  // 26 flying plaster & wood debris chunks bursting out to the left (-X), up (+Y), and outward (+-Z)
  const chunks: { m: THREE.Mesh; vx: number; vy: number; vz: number; rx: number; ry: number; s: number }[] = [];
  for (let i = 0; i < 26; i++) {
    const s = 0.08 + r() * 0.16;
    const cm = new THREE.Mesh(
      i % 3 === 0 ? new THREE.BoxGeometry(s * 2.1, s * 0.45, s * 0.85) : new THREE.DodecahedronGeometry(s, 0),
      i % 3 === 0 ? woodMat : plasterMat,
    );
    cm.castShadow = true;
    root.add(cm);
    chunks.push({
      m: cm,
      vx: -(0.14 + r() * 0.44),
      vy: 0.16 + r() * 0.36,
      vz: (r() - 0.5) * 0.42,
      rx: (r() - 0.5) * 0.55,
      ry: (r() - 0.5) * 0.55,
      s,
    });
  }

  // 14 billowing impact dust cloud puffs
  const puffs: { m: THREE.Mesh; vx: number; vy: number; vz: number; r0: number }[] = [];
  for (let i = 0; i < 14; i++) {
    const a = (i / 14) * Math.PI * 2 + r() * 0.3;
    const r0 = 0.28 + r() * 0.24;
    const pm = new THREE.Mesh(new THREE.SphereGeometry(r0, 12, 10), dustMat.clone());
    root.add(pm);
    puffs.push({
      m: pm,
      vx: -0.06 - r() * 0.12,
      vy: 0.04 + Math.sin(a) * 0.08 + r() * 0.06,
      vz: Math.cos(a) * 0.12,
      r0,
    });
  }

  // Quick comic impact shock ring oriented along the left island face (YZ plane)
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.72, 28), ringMat);
  ring.rotation.y = Math.PI / 2;
  ring.position.x = -0.14;
  root.add(ring);

  const update = (f: number) => {
    const dt = f - t0;
    if (dt < 0 || dt > 38) {
      root.visible = false;
      return;
    }
    root.visible = true;
    for (const c of chunks) {
      const y = c.vy * dt - 0.025 * dt * dt;
      const floorY = -pos[1] + c.s * 0.5;
      const clampedY = Math.max(floorY, y);
      const slide = y < floorY ? 0.45 : 1.0;
      c.m.position.set(c.vx * dt * slide, clampedY, c.vz * dt * slide);
      c.m.rotation.set(c.rx * dt, c.ry * dt, 0);
      c.m.scale.setScalar(Math.max(0.05, 1 - Math.max(0, dt - 24) / 14));
    }
    for (const pf of puffs) {
      const life = Math.min(1, dt / 22);
      pf.m.visible = dt <= 24;
      pf.m.position.set(pf.vx * dt, pf.vy * dt, pf.vz * dt);
      const sc = 0.5 + life * 2.1;
      pf.m.scale.setScalar(sc);
      (pf.m.material as THREE.MeshPhysicalMaterial).opacity = Math.max(0, (1 - life) * 0.78);
    }
    // Crisp 6-frame comic shock ring
    if (dt <= 7) {
      ring.visible = true;
      const k = dt / 7;
      ring.scale.setScalar(0.6 + k * 2.4);
      ringMat.opacity = (1 - k) * 0.82;
    } else {
      ring.visible = false;
    }
  };
  update(0);
  return { object: root, update };
};

/**
 * `diveStreaks`: Trailing floor-slide speed dust puffs & crisp comic motion streaks following Erik's dive!
 */
export const buildDiveStreaks: VfxBuilder = (p, seed) => {
  const root = new THREE.Group();
  const xK: Key[] = p.xKeys ?? [{ f: 0, v: -8 }, { f: 30, v: 2 }];
  const yVal: number = p.y ?? 0.55;
  const zVal: number = p.z ?? -0.24;
  const startF: number = p.startF ?? 0;

  const r = rng(seed + 229);
  const streakMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.72, depthWrite: false });
  const dustMat = phys({ color: "#f4eee4", roughness: 0.95, transparent: true, opacity: 0.55, depthWrite: false });

  const streaks: { m: THREE.Mesh; dx: number; dy: number; dz: number; len: number; ph: number }[] = [];
  for (let i = 0; i < 8; i++) {
    const len = 1.4 + r() * 1.6;
    const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.045, 0.045), streakMat.clone());
    root.add(m);
    streaks.push({
      m,
      dx: -(1.2 + r() * 2.6),
      dy: -0.25 + r() * 0.95,
      dz: (r() - 0.5) * 1.25,
      len,
      ph: r() * 10,
    });
  }
  const puffs: { m: THREE.Mesh; dx: number; dz: number; ph: number }[] = [];
  for (let i = 0; i < 7; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 8), dustMat.clone());
    root.add(m);
    puffs.push({ m, dx: -(0.8 + i * 0.65), dz: (r() - 0.5) * 0.9, ph: i * 1.7 });
  }

  const update = (f: number) => {
    if (f < startF) {
      root.visible = false;
      return;
    }
    root.visible = true;
    const x = evalTrack(xK, f);
    const dt = f - startF;
    root.position.set(x, yVal, zVal);
    for (const s of streaks) {
      const cyc = ((dt * 0.22 + s.ph) % 1);
      s.m.position.set(s.dx - cyc * 1.8, s.dy, s.dz);
      (s.m.material as THREE.MeshBasicMaterial).opacity = Math.sin(cyc * Math.PI) * 0.75;
    }
    for (const pf of puffs) {
      const cyc = ((dt * 0.16 + pf.ph) % 1);
      pf.m.position.set(pf.dx - cyc * 2.2, -0.32 + cyc * 0.55, pf.dz);
      pf.m.scale.setScalar(0.45 + cyc * 1.35);
      (pf.m.material as THREE.MeshPhysicalMaterial).opacity = Math.sin(cyc * Math.PI) * 0.48;
    }
  };
  update(0);
  return { object: root, update };
};
