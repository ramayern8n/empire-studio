// Hero props & effects for funny-parkour-wall:
// - `takeoutBag`: sculpted kraft/cream folded takeout paper bag with ES BITES branding, twine handles & stapled receipt.
//   Follows an actor's hand (`handOf` + `hands: "R"`) OR animates smoothly via world `keys` (for clean hand-off to Josh!).
// - `slidingWindow`: animated dark-aluminum & clearcoat-glass sliding sash for Josh's 20th-floor window.
// - `wallDust`: animated cartoon skid & parkour footstep dust puffs kicking off Brian's sneakers.
// - `whistleWaves`: crisp stylized comic sonic rings pulsing out from Officer Kyle's whistle blast.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { ALLEY_WALL_R, HERO_FLOOR_Y, HERO_WIN_W, HERO_WIN_Z } from "../sets/parkourAlley";
import type { Vfx } from "./index";

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

type BagKey = { f: number; pos: [number, number, number]; rot?: [number, number, number]; ease?: string };

const makeBagFrontTex = () => {
  const { canvas, ctx: g } = makeCanvas(512, 512);
  g.fillStyle = "#f4ede0"; g.fillRect(0, 0, 512, 512);
  // Subtle kraft paper fiber grain
  const r = rng(441);
  for (let i = 0; i < 3200; i++) {
    g.fillStyle = r() < 0.5 ? "rgba(180,150,115,0.12)" : "rgba(255,255,255,0.15)";
    g.fillRect(r() * 512, r() * 512, 3, 2);
  }
  // Purple-gold Empire Express brand stamp
  g.fillStyle = "#521179";
  g.beginPath(); g.arc(256, 250, 118, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "#fcaa00"; g.lineWidth = 14; g.stroke();
  g.fillStyle = "#fcaa00"; g.font = "900 108px Arial"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("ES", 256, 240);
  g.fillStyle = "#ffffff"; g.font = "800 32px Arial";
  g.fillText("EXPRESS", 256, 315);
  // White thermal order receipt stapled near top-right corner
  g.fillStyle = "#ffffff"; g.fillRect(326, 46, 134, 152);
  g.strokeStyle = "#d0ccc4"; g.lineWidth = 4; g.strokeRect(326, 46, 134, 152);
  g.fillStyle = "#3a3e48";
  for (let y = 70; y <= 172; y += 20) g.fillRect(344, y, 60 + ((y * 17) % 38), 7);
  // Metal staple
  g.fillStyle = "#9aa2ae"; g.fillRect(374, 54, 34, 6);
  return toTexture(canvas);
};

export const buildTakeoutBagMesh = () => {
  const g = new THREE.Group();
  const paper = phys({ color: "#f4ede0", roughness: 0.82 });
  const frontTex = makeBagFrontTex();
  const frontMat = phys({ map: frontTex, roughness: 0.80 });
  const foldMat = phys({ color: "#e5dbc8", roughness: 0.84 });
  const handleMat = phys({ color: "#d6b888", roughness: 0.78 });

  // Origin is at the top handle grip so holding in hand hangs naturally downwards!
  const body = new THREE.Mesh(
    new RoundedBoxGeometry(0.92, 1.18, 0.56, 2, 0.06),
    [paper, paper, foldMat, paper, frontMat, frontMat]
  );
  body.position.set(0, -0.78, 0);
  body.castShadow = true; body.receiveShadow = true;
  g.add(body);

  // Folded-over top flap lip
  const flap = new THREE.Mesh(new RoundedBoxGeometry(0.95, 0.22, 0.24, 2, 0.04), foldMat);
  flap.position.set(0, -0.22, 0.17);
  flap.rotation.x = 0.14;
  flap.castShadow = true;
  g.add(flap);

  // Twin curved paper-twine loop handles arching cleanly up to the grip origin (y = 0)
  for (const sz of [-0.14, 0.14]) {
    const pts = [
      new THREE.Vector3(-0.22, -0.22, sz),
      new THREE.Vector3(-0.16, 0.06, sz * 0.7),
      new THREE.Vector3(0.0, 0.12, sz * 0.5),
      new THREE.Vector3(0.16, 0.06, sz * 0.7),
      new THREE.Vector3(0.22, -0.22, sz),
    ];
    const h = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.028, 8), handleMat);
    h.castShadow = true;
    g.add(h);
  }
  return g;
};

/** `takeoutBag`: held in hand via `handOf` (+ optional `offset`/`rot`) OR placed/animated via `keys`. */
export const makeTakeoutBag = (p: Record<string, unknown>): Vfx => {
  const root = new THREE.Group();
  const bag = buildTakeoutBagMesh();
  const sc = (p.scale as number) ?? 1.0;
  bag.scale.setScalar(sc);
  root.add(bag);

  const offset = (p.offset as [number, number, number]) ?? [0, -0.15, 0];
  const baseRot = (p.rot as [number, number, number]) ?? [0, 0, 0];
  const keys = p.keys as BagKey[] | undefined;
  const handUntil = (p.handUntil as number) ?? 9999;
  const showFrom = (p.showFrom as number) ?? -999;
  const hideAt = (p.hideAt as number) ?? 9999;
  const swing = (p.swing as number) ?? 0;

  return {
    object: root,
    update: (f) => {
      root.visible = f >= showFrom && f < hideAt;
      if (!root.visible) return;
      const hands = root.userData.hands as THREE.Vector3[] | undefined;
      if (hands && hands.length > 0 && f < handUntil) {
        const hp = hands[0];
        root.position.set(hp.x + offset[0], hp.y + offset[1], hp.z + offset[2]);
        root.rotation.set(
          THREE.MathUtils.degToRad(baseRot[0]) + Math.sin(f * 0.55) * swing,
          THREE.MathUtils.degToRad(baseRot[1]),
          THREE.MathUtils.degToRad(baseRot[2]) + Math.cos(f * 0.55) * swing * 0.6,
        );
      } else if (keys && keys.length > 0) {
        let i = 1;
        while (i < keys.length - 1 && f > keys[i].f) i++;
        const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
        const u = a === b ? 0 : ease(b.ease ?? "smooth", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
        root.position.set(
          a.pos[0] + (b.pos[0] - a.pos[0]) * u,
          a.pos[1] + (b.pos[1] - a.pos[1]) * u,
          a.pos[2] + (b.pos[2] - a.pos[2]) * u,
        );
        const ra = a.rot ?? baseRot, rb = b.rot ?? ra;
        root.rotation.set(
          THREE.MathUtils.degToRad(ra[0] + (rb[0] - ra[0]) * u),
          THREE.MathUtils.degToRad(ra[1] + (rb[1] - ra[1]) * u),
          THREE.MathUtils.degToRad(ra[2] + (rb[2] - ra[2]) * u),
        );
      }
    },
  };
};

/** `slidingWindow`: animated dark-aluminum & clearcoat-glass sliding sash for Josh's 20th-floor window. */
export const makeSlidingWindow = (p: Record<string, unknown>): Vfx => {
  const root = new THREE.Group();
  const openKeys = (p.openKeys as { f: number; v: number; ease?: string }[]) ?? [{ f: 0, v: (p.open as number) ?? 0 }];
  const halfW = HERO_WIN_W / 2;

  const sash = new THREE.Group();
  root.add(sash);
  const frameMat = phys({ color: "#22262e", roughness: 0.34, metalness: 0.78 });
  const glassMat = phys({ color: "#a8d2f4", roughness: 0.06, metalness: 0.16, clearcoat: 1.0, transparent: true, opacity: 0.36, side: THREE.DoubleSide });
  const handleMat = phys({ color: "#d8dee6", roughness: 0.22, metalness: 0.85 });

  // Outer perimeter of sliding sash (height 4.0, width 2.5)
  const mk = (w: number, h: number, d: number, x: number, y: number, z: number, m = frameMat) => {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    o.position.set(x, y, z);
    sash.add(o);
  };
  mk(0.14, 0.16, halfW, 0, 1.96, 0);
  mk(0.14, 0.16, halfW, 0, -1.96, 0);
  mk(0.14, 4.0, 0.16, 0, 0, -halfW / 2 + 0.08);
  mk(0.14, 4.0, 0.16, 0, 0, halfW / 2 - 0.08);
  // Chrome handle bar on inside edge
  mk(0.12, 0.75, 0.08, 0.12, -0.2, halfW / 2 - 0.24, handleMat);

  const pane = new THREE.Mesh(new THREE.PlaneGeometry(halfW - 0.24, 3.8), glassMat);
  pane.rotation.y = -Math.PI / 2;
  sash.add(pane);

  const baseX = ALLEY_WALL_R + 0.04;
  const baseY = HERO_FLOOR_Y + 4.68;
  const closedZ = HERO_WIN_Z + halfW / 2;

  return {
    object: root,
    update: (f) => {
      let i = 1;
      while (i < openKeys.length - 1 && f > openKeys[i].f) i++;
      const a = openKeys[Math.max(0, i - 1)], b = openKeys[Math.min(i, openKeys.length - 1)];
      const u = a === b ? 0 : ease(b.ease ?? "smooth", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
      const open = a.v + (b.v - a.v) * u; // 0 = closed (z = -16.75), 1 = slid fully left behind fixed pane (z = -19.05)
      sash.position.set(baseX, baseY, closedZ - open * (halfW - 0.22));
    },
  };
};

type DustBurst = { f: number; pos: [number, number, number]; dir?: [number, number, number]; size?: number };

/** `wallDust`: crisp cartoon speed-dust puffs on sneaker skids & vertical wall steps (never scale-0 bloom glitch!). */
export const makeWallDust = (p: Record<string, unknown>, seed: number): Vfx => {
  const root = new THREE.Group();
  const r = rng(seed + 19);
  const bursts = (p.bursts as DustBurst[]) ?? [];
  const life = (p.life as number) ?? 14;
  const geo = new THREE.SphereGeometry(0.42, 12, 10);

  const items: { mesh: THREE.Mesh; mat: THREE.MeshPhysicalMaterial; burst: DustBurst; vel: THREE.Vector3; off: THREE.Vector3; sc: number }[] = [];
  for (const b of bursts) {
    const dir = new THREE.Vector3(...(b.dir ?? [-0.4, 0.3, 0.4]));
    for (let k = 0; k < 4; k++) {
      const mat = phys({ color: "#f2ece2", roughness: 0.92, transparent: true, opacity: 0.72, depthWrite: false });
      const m = new THREE.Mesh(geo, mat);
      m.visible = false;
      root.add(m);
      const off = new THREE.Vector3((r() - 0.5) * 0.55, (r() - 0.5) * 0.45, (r() - 0.5) * 0.55);
      const vel = dir.clone().add(new THREE.Vector3((r() - 0.5) * 0.9, (r() - 0.2) * 0.7, (r() - 0.5) * 0.9));
      items.push({ mesh: m, mat, burst: b, vel, off, sc: (b.size ?? 1.0) * (0.65 + r() * 0.65) });
    }
  }

  return {
    object: root,
    update: (f) => {
      for (const it of items) {
        const dt = f - it.burst.f;
        if (dt <= 0 || dt >= life) {
          it.mesh.visible = false;
          continue;
        }
        const t = dt / life;
        it.mesh.visible = true;
        const s = Math.max(0.08, it.sc * (0.45 + Math.sin(t * Math.PI * 0.65) * 1.15));
        it.mesh.scale.setScalar(s);
        it.mesh.position.set(
          it.burst.pos[0] + it.off.x + it.vel.x * t * 1.8,
          it.burst.pos[1] + it.off.y + it.vel.y * t * 1.8,
          it.burst.pos[2] + it.off.z + it.vel.z * t * 1.8,
        );
        it.mat.opacity = Math.max(0, (1 - t) * (1 - t) * 0.75);
      }
    },
  };
};

/** `whistleWaves`: crisp subtle comic sonic streaks radiating outward from the sides of Officer Kyle's whistle (never blocking eyes!). */
export const makeWhistleWaves = (p: Record<string, unknown>): Vfx => {
  const root = new THREE.Group();
  const pos = (p.pos as [number, number, number]) ?? [0, 4.1, 0];
  const f0 = (p.f0 as number) ?? 2;
  const rays: { mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; dir: THREE.Vector3; delay: number }[] = [];
  const angles = [-0.55, -0.22, 0.22, 0.55]; // radiate left/right & slightly downward — keeps eyes 100% unobstructed!
  for (let i = 0; i < angles.length; i++) {
    const a = angles[i];
    const side = a < 0 ? -1 : 1;
    const mat = new THREE.MeshBasicMaterial({ color: "#fff4cc", transparent: true, opacity: 0.9, depthWrite: false });
    const mesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.22, 4, 8), mat);
    mesh.rotation.z = side * (Math.PI / 2 - Math.abs(a));
    mesh.visible = false;
    root.add(mesh);
    rays.push({ mesh, mat, dir: new THREE.Vector3(side * Math.cos(Math.abs(a)), -0.35 - Math.abs(a) * 0.25, 0.3), delay: (i % 2) * 3 });
  }
  return {
    object: root,
    update: (f) => {
      for (const ry of rays) {
        const dt = (f - f0 - ry.delay) % 9;
        if (f < f0 + ry.delay || dt <= 0 || dt > 7.5) {
          ry.mesh.visible = false;
          continue;
        }
        const t = dt / 7.5;
        ry.mesh.visible = true;
        ry.mesh.position.set(
          pos[0] + ry.dir.x * (0.28 + t * 0.62),
          pos[1] + ry.dir.y * (0.22 + t * 0.52),
          pos[2] + ry.dir.z * (0.2 + t * 0.45),
        );
        ry.mesh.scale.setScalar(0.75 + t * 0.65);
        ry.mat.opacity = (1 - t) * 0.85;
      }
    },
  };
};
