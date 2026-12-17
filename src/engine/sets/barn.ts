// SET: rustic wooden barn corridor (`barn`) with timber posts, rafters, red string lights, hanging barn fan,
// right-side donkey stall (with parameterised `gate`: "closed" | "broken" | "open"), blue stall sign,
// dark wheelbarrow beside the stall, stacked hay bales on the left, red barn walls with corner shading,
// and a sunlit outdoor exit with leafy trees and pasture fence at -z. Floor y = 0, corridor along z.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";

export type BarnParams = {
  gate: "closed" | "broken" | "open";
  wheelbarrow: boolean;
  fan: boolean;
  lights: boolean;
};

export const BARN_DEFAULTS: BarnParams = {
  gate: "closed",
  wheelbarrow: true,
  fan: true,
  lights: true,
};

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  return toTexture(canvas, [rx, ry]);
};

const woodTex = (base: string, grain: string, seed: number, rx = 1, ry = 1, planks = 0) =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(seed);
      g.fillStyle = base;
      g.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 140; i++) {
        g.strokeStyle = grain;
        g.globalAlpha = 0.08 + r() * 0.18;
        g.lineWidth = 1 + r() * 3.5;
        const y = r() * 512;
        g.beginPath();
        g.moveTo(0, y);
        for (let x = 0; x <= 512; x += 48) g.lineTo(x, y + (r() - 0.5) * 9);
        g.stroke();
      }
      g.globalAlpha = 1;
      for (let i = 0; i < 6; i++) {
        g.fillStyle = "rgba(32,18,8,0.16)";
        g.beginPath();
        g.ellipse(r() * 512, r() * 512, 10 + r() * 14, 4 + r() * 6, r() * 0.5, 0, Math.PI * 2);
        g.fill();
      }
      if (planks > 0) {
        g.strokeStyle = "rgba(18,10,4,0.55)";
        g.lineWidth = 4;
        for (let k = 1; k < planks; k++) {
          const y = (k / planks) * 512;
          g.beginPath();
          g.moveTo(0, y);
          g.lineTo(512, y);
          g.stroke();
        }
      }
    },
    rx,
    ry,
  );

const redBarnTex = () =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(904);
      g.fillStyle = "#8d2824";
      g.fillRect(0, 0, 512, 512);
      for (let x = 0; x < 512; x += 64) {
        g.fillStyle = `rgba(${r() < 0.5 ? "255,220,200" : "30,8,6"},${0.03 + r() * 0.06})`;
        g.fillRect(x, 0, 64, 512);
        g.strokeStyle = "rgba(32,8,6,0.52)";
        g.lineWidth = 3;
        g.beginPath();
        g.moveTo(x, 0);
        g.lineTo(x, 512);
        g.stroke();
      }
      for (let i = 0; i < 1600; i++) {
        g.fillStyle = `rgba(${r() < 0.5 ? "255,240,220" : "25,8,6"},0.06)`;
        g.fillRect(r() * 512, r() * 512, 2, 10 + r() * 18);
      }
    },
    4,
    2,
  );

const concreteFloorTex = () =>
  paint(
    1024,
    1024,
    (g) => {
      const r = rng(901);
      g.fillStyle = "#9d9284";
      g.fillRect(0, 0, 1024, 1024);
      for (let i = 0; i < 3500; i++) {
        g.fillStyle = r() < 0.5 ? "rgba(255,246,232,0.06)" : "rgba(48,38,28,0.08)";
        const s = 2 + r() * 10;
        g.fillRect(r() * 1024, r() * 1024, s, s * (0.6 + r() * 0.8));
      }
      for (let i = 0; i < 24; i++) {
        const x = r() * 1024, y = r() * 1024, rad = 40 + r() * 110;
        const gr = g.createRadialGradient(x, y, 0, x, y, rad);
        gr.addColorStop(0, "rgba(74,62,48,0.14)");
        gr.addColorStop(1, "rgba(74,62,48,0)");
        g.fillStyle = gr;
        g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
      // dry scattered leaves and straw specks
      for (let i = 0; i < 55; i++) {
        g.fillStyle = r() < 0.45 ? "rgba(186,144,54,0.45)" : "rgba(132,96,38,0.4)";
        g.beginPath();
        g.ellipse(r() * 1024, r() * 1024, 3 + r() * 6, 1.5 + r() * 3, r() * Math.PI, 0, Math.PI * 2);
        g.fill();
      }
    },
    4,
    8,
  );

const strawTex = () =>
  paint(
    512,
    512,
    (g) => {
      const r = rng(907);
      g.fillStyle = "#b89344";
      g.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 900; i++) {
        const x = r() * 512, y = r() * 512, a = r() * Math.PI, l = 12 + r() * 32;
        g.strokeStyle = r() < 0.5 ? "#dfbe6a" : "#7e5e22";
        g.lineWidth = 1.5 + r() * 2;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
        g.stroke();
      }
    },
    3,
    3,
  );

const signTex = () =>
  paint(256, 192, (g) => {
    g.fillStyle = "#1d5ba8";
    g.fillRect(0, 0, 256, 192);
    g.strokeStyle = "#f4f6fa";
    g.lineWidth = 8;
    g.strokeRect(10, 10, 236, 172);
    g.fillStyle = "#ffffff";
    g.font = "bold 28px sans-serif";
    g.textAlign = "center";
    g.fillText("CAUTION", 128, 58);
    g.font = "bold 24px sans-serif";
    g.fillText("DONKEY", 128, 102);
    g.fillText("STALL", 128, 136);
  });

const aoStripTex = () =>
  paint(64, 64, (g) => {
    const gr = g.createLinearGradient(0, 0, 64, 0);
    gr.addColorStop(0, "rgba(18,12,8,0.45)");
    gr.addColorStop(1, "rgba(18,12,8,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 64, 64);
  });

const box = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, x: number, y: number, z: number, cast = true) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};

const rbox = (parent: THREE.Object3D, mat: THREE.Material, w: number, h: number, d: number, r: number, x: number, y: number, z: number) => {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};

const buildWheelbarrow = (parent: THREE.Object3D, x: number, z: number, yawDeg: number) => {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = THREE.MathUtils.degToRad(yawDeg);
  parent.add(g);

  const plastic = std({ color: "#26282e", roughness: 0.65, metalness: 0.08 });
  const steel = std({ color: "#4a4e56", roughness: 0.4, metalness: 0.65 });
  const grip = std({ color: "#151618", roughness: 0.85 });
  const dirt = std({ map: strawTex(), color: "#5e4a32", roughness: 0.95 });

  // flared tub (trapezoidal-ish via rotated/tapered cylinder + rim)
  const tub = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.15, 1.35, 8), plastic);
  tub.scale.set(1.0, 1, 1.45);
  tub.position.set(0, 1.45, 0);
  tub.castShadow = true;
  tub.receiveShadow = true;
  g.add(tub);

  // thick top rim
  const rim = rbox(g, plastic, 3.3, 0.16, 4.7, 0.06, 0, 2.12, 0);
  rim.scale.set(0.95, 1, 0.95);

  // dirt/mulch mound inside
  const mound = new THREE.Mesh(new THREE.SphereGeometry(1.3, 14, 10), dirt);
  mound.scale.set(1.0, 0.48, 1.4);
  mound.position.set(0, 1.95, 0);
  mound.receiveShadow = true;
  g.add(mound);

  // handles extending toward +z
  for (const sx of [-1, 1]) {
    const hBar = rbox(g, steel, 0.14, 0.14, 4.4, 0.04, sx * 0.95, 0.92, 1.35);
    hBar.rotation.x = THREE.MathUtils.degToRad(-12);
    const hg = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.85, 10), grip);
    hg.rotation.x = Math.PI / 2 - THREE.MathUtils.degToRad(12);
    hg.position.set(sx * 0.95, 1.36, 3.25);
    g.add(hg);

    // rear support leg
    const leg = rbox(g, steel, 0.14, 0.92, 0.14, 0.03, sx * 0.88, 0.46, 1.45);
    leg.rotation.x = THREE.MathUtils.degToRad(8);
  }
  box(g, steel, 1.8, 0.12, 0.14, 0, 0.12, 1.45);

  // front wheel
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.18, 10, 20), grip);
  wheel.rotation.y = Math.PI / 2;
  wheel.position.set(0, 0.62, -2.35);
  wheel.castShadow = true;
  g.add(wheel);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.22, 14), steel);
  hub.rotation.z = Math.PI / 2;
  hub.position.set(0, 0.62, -2.35);
  g.add(hub);
};

export const buildBarn = (scene: THREE.Scene, p: BarnParams) => {
  const timberMap = woodTex("#8a613b", "#4e331a", 910, 2, 2);
  const timber = std({ map: timberMap, bumpMap: timberMap, bumpScale: 0.05, roughness: 0.78 });
  const timberDarkMap = woodTex("#5c3d22", "#311f0e", 911, 2, 2);
  const timberDark = std({ map: timberDarkMap, bumpMap: timberDarkMap, bumpScale: 0.05, roughness: 0.82 });
  const plankMap = woodTex("#9c7248", "#5b3d22", 912, 2, 1, 4);
  const plank = std({ map: plankMap, bumpMap: plankMap, bumpScale: 0.06, roughness: 0.76 });
  const redMap = redBarnTex();
  const redWall = std({ map: redMap, bumpMap: redMap, bumpScale: 0.06, roughness: 0.8 });
  const floorMap = concreteFloorTex();
  const floorMat = std({ map: floorMap, bumpMap: floorMap, bumpScale: 0.04, roughness: 0.88 });
  const strawMat = std({ map: strawTex(), roughness: 0.95 });
  const iron = std({ color: "#24272c", roughness: 0.42, metalness: 0.7 });
  const grassMat = std({ color: "#5e8c44", roughness: 0.94 });

  // ---- Main corridor floor & exterior grass ----
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 68), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, -2);
  floor.receiveShadow = true;
  scene.add(floor);

  const grass = new THREE.Mesh(new THREE.PlaneGeometry(140, 80), grassMat);
  grass.rotation.x = -Math.PI / 2;
  grass.position.set(0, -0.02, -70);
  grass.receiveShadow = true;
  scene.add(grass);

  // dirt path leading outside
  const path = new THREE.Mesh(new THREE.PlaneGeometry(12, 42), std({ color: "#a58f6e", roughness: 0.96 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.01, -50);
  path.receiveShadow = true;
  scene.add(path);

  // corner AO strips along stall & left fence bases
  const aoMat = new THREE.MeshBasicMaterial({ map: aoStripTex(), transparent: true, depthWrite: false });
  for (const sx of [-1, 1]) {
    const ao = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 52), aoMat);
    ao.rotation.x = -Math.PI / 2;
    if (sx > 0) ao.rotation.z = Math.PI;
    ao.position.set(sx * 5.8, 0.02, -4);
    scene.add(ao);
  }

  // ---- Outer red barn walls (x = +-13.5, z = -30..+24) ----
  for (const sx of [-1, 1]) {
    const w = box(scene, redWall, 0.6, 10.6, 56, sx * 13.5, 5.3, -3, false);
    w.receiveShadow = true;
    const trim = std({ color: "#ede6da", roughness: 0.7 });
    box(scene, trim, 0.7, 0.45, 56, sx * 13.4, 9.6, -3, false);
    box(scene, trim, 0.7, 0.5, 56, sx * 13.4, 0.25, -3, false);
  }

  // ---- Main structural timber posts & ceiling beams ----
  const postZs = [-28, -18, -9, -2.5, 4.0, 12, 20];
  for (const z of postZs) {
    for (const sx of [-1, 1]) {
      rbox(scene, timberDark, 0.68, 9.4, 0.68, 0.05, sx * 6.5, 4.7, z);
      // diagonal knee braces up to crossbeam
      const brace = box(scene, timber, 2.2, 0.36, 0.36, sx * 5.6, 8.2, z);
      brace.rotation.z = sx * Math.PI * 0.25;
    }
    // overhead crossbeam
    rbox(scene, timberDark, 14.2, 0.62, 0.56, 0.04, 0, 9.2, z);
    // gable rafters
    for (const sx of [-1, 1]) {
      const rafter = box(scene, timber, 8.2, 0.42, 0.42, sx * 3.6, 11.4, z);
      rafter.rotation.z = -sx * 0.52;
    }
  }

  // pitched barn roof planks above (extend past outer walls so zero sky leaks inside)
  for (const sx of [-1, 1]) {
    const roof = box(scene, plank, 17.5, 0.4, 58, sx * 7.2, 11.35, -3, false);
    roof.rotation.z = -sx * 0.44;
  }
  box(scene, timberDark, 0.9, 0.9, 58, 0, 14.3, -3, false);

  // barn gable pediments at far exit (z = -28) and near end (z = +20) above y = 9.2
  for (const gz of [-28, 20]) {
    for (const [gw, gy] of [
      [27.0, 9.8],
      [20.5, 11.0],
      [13.5, 12.2],
      [6.8, 13.3],
    ] as const) {
      box(scene, redWall, gw, 1.35, 0.45, 0, gy, gz, false);
    }
    // side upper wall fill above side bays (x = +-10, y = 9.2)
    for (const sx of [-1, 1]) box(scene, redWall, 7.2, 3.2, 0.45, sx * 10.0, 7.6, gz, false);
  }

  // ---- Red string lights on ceiling beams (iconic detail from real clip!) ----
  if (p.lights) {
    const wireMat = std({ color: "#1a1a1c", roughness: 0.8 });
    const bulbMat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ff4433").multiplyScalar(1.8) });
    for (const z of [-18, -9, -2.5, 4.0, 12]) {
      for (let i = 0; i <= 10; i++) {
        const u = i / 10;
        const x = -6.0 + u * 12.0;
        const sag = Math.sin(u * Math.PI) * 0.65;
        const y = 8.95 - sag;
        if (i < 10) {
          const nx = -6.0 + ((i + 1) / 10) * 12.0;
          const ny = 8.95 - Math.sin(((i + 1) / 10) * Math.PI) * 0.65;
          const seg = box(scene, wireMat, Math.hypot(nx - x, ny - y), 0.04, 0.04, (x + nx) / 2, (y + ny) / 2, z + 0.3, false);
          seg.rotation.z = Math.atan2(ny - y, nx - x);
        }
        if (i > 0 && i < 10 && i % 2 === 1) {
          const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), bulbMat);
          bulb.position.set(x, y - 0.14, z + 0.3);
          scene.add(bulb);
        }
      }
    }
  }

  // warm interior barn fill lights (so the roofed corridor reads rich and dimensional)
  for (const lz of [4.0, -11.0]) {
    const pl = new THREE.PointLight("#ffd6a4", 22, 34, 1.5);
    pl.position.set(0, 7.8, lz);
    scene.add(pl);
  }

  // ---- Hanging cage barn fan (from real clip) ----
  if (p.fan) {
    const fan = new THREE.Group();
    fan.position.set(1.8, 7.9, 1.2);
    fan.rotation.x = 0.25;
    scene.add(fan);
    const cage = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.05, 8, 28), iron);
    fan.add(cage);
    const ring2 = new THREE.Mesh(new THREE.TorusGeometry(0.65, 0.03, 6, 20), iron);
    fan.add(ring2);
    for (let i = 0; i < 4; i++) {
      const blade = box(fan, std({ color: "#3d424a", metalness: 0.6, roughness: 0.4 }), 0.28, 0.88, 0.04, 0, 0, 0, false);
      blade.rotation.z = (i * Math.PI) / 2 + 0.3;
    }
    box(fan, iron, 0.1, 1.3, 0.1, 0, 1.15, 0, false);
  }

  // ---- Right side: Donkey stall (x = +6.5) + straw bedding inside ----
  const strawBed = box(scene, strawMat, 6.8, 0.14, 38, 10.0, 0.07, -3, false);
  strawBed.receiveShadow = true;

  // solid stall fence sections outside the gate (z = -28..-2.5 and z = +4.0..+20)
  // lower top rail (3.22) so the donkey's neck & chin lean cleanly OVER it without clipping
  const plankYs = [0.46, 1.08, 1.7, 2.32, 2.94];
  const fenceSpan = (z0: number, z1: number) => {
    const len = z1 - z0, zc = (z0 + z1) / 2;
    for (const y of plankYs) rbox(scene, plank, 0.22, 0.48, len, 0.03, 6.5, y, zc);
  };
  fenceSpan(-28, -2.5);
  fenceSpan(4.0, 20.0);

  // Top rail cap along fence
  rbox(scene, timberDark, 0.36, 0.18, 25.5, 0.03, 6.5, 3.24, -15.25);
  rbox(scene, timberDark, 0.36, 0.18, 16.0, 0.03, 6.5, 3.24, 12.0);

  // Blue stall plaque on post at z = +4.0 (from real clip!)
  const sign = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.15, 1.45), std({ map: signTex(), roughness: 0.5 }));
  sign.position.set(6.14, 2.75, 4.0);
  scene.add(sign);

  // ---- Breakable stall gate (z = -2.5 .. +4.0) ----
  if (p.gate === "closed") {
    for (const y of plankYs) rbox(scene, plank, 0.22, 0.48, 6.1, 0.03, 6.5, y, 0.75);
    // vertical gate stiles & iron hinges/latch
    rbox(scene, timberDark, 0.28, 3.05, 0.32, 0.03, 6.5, 1.72, -2.05);
    rbox(scene, timberDark, 0.28, 3.05, 0.32, 0.03, 6.5, 1.72, 3.55);
    box(scene, iron, 0.34, 0.18, 0.75, 6.5, 2.5, -2.0);
    box(scene, iron, 0.34, 0.18, 0.75, 6.5, 0.9, -2.0);
    box(scene, iron, 0.38, 0.28, 0.55, 6.45, 2.1, 3.72);
  } else if (p.gate === "broken") {
    // Left half swung wide open into corridor with jagged/tilted boards; right half dangling on lower hinge
    const gL = new THREE.Group();
    gL.position.set(6.5, 0, -2.2);
    gL.rotation.y = THREE.MathUtils.degToRad(105);
    scene.add(gL);
    for (const y of [0.5, 1.15, 1.8, 2.45]) rbox(gL, plank, 0.2, 0.46, 2.4, 0.02, 0, y, 1.2);
    rbox(gL, timberDark, 0.26, 2.7, 0.28, 0.03, 0, 1.5, 0.18);

    const gR = new THREE.Group();
    gR.position.set(6.5, 0, 3.7);
    gR.rotation.y = THREE.MathUtils.degToRad(-122);
    gR.rotation.z = THREE.MathUtils.degToRad(14);
    scene.add(gR);
    for (const y of [0.5, 1.15, 1.8]) rbox(gR, plank, 0.2, 0.46, 1.9, 0.02, 0, y, -0.95);
    rbox(gR, timberDark, 0.26, 2.2, 0.28, 0.03, 0, 1.2, -0.18);
  } else if (p.gate === "open") {
    const gL = new THREE.Group();
    gL.position.set(6.5, 0, -2.2);
    gL.rotation.y = THREE.MathUtils.degToRad(95);
    scene.add(gL);
    for (const y of plankYs) rbox(gL, plank, 0.22, 0.48, 5.9, 0.03, 0, y, 2.95);
  }

  // ---- Left side: fence + hay bales + buckets ----
  for (const y of [0.65, 1.55, 2.45]) rbox(scene, plank, 0.2, 0.42, 48, 0.03, -6.5, y, -4);
  for (const [hx, hy, hz, ry] of [
    [-9.5, 0.9, -4, 0.08],
    [-9.6, 0.9, -0.2, -0.05],
    [-9.5, 2.65, -2.1, 0.12],
    [-9.4, 0.9, 6.5, 0.04],
    [-9.5, 0.9, 10.2, -0.09],
  ] as const) {
    const bale = rbox(scene, strawMat, 2.4, 1.75, 3.6, 0.12, hx, hy, hz);
    bale.rotation.y = ry;
    for (const bz of [-0.9, 0.9]) box(scene, iron, 2.46, 1.8, 0.08, hx, hy, hz + bz, false);
  }

  // water buckets near left post
  const bucketMat = std({ color: "#b6342a", roughness: 0.45 });
  for (const [bx, bz] of [[-5.6, 5.2], [-5.5, 6.7]]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.48, 1.15, 16), bucketMat);
    b.position.set(bx, 0.58, bz);
    b.castShadow = true;
    scene.add(b);
  }

  // ---- Dark wheelbarrow beside the right stall (from real clip) ----
  if (p.wheelbarrow) buildWheelbarrow(scene, 4.1, 6.2, -16);

  // ---- Outdoor sunny background beyond the barn exit (z < -28) ----
  const trunkMat = std({ color: "#5e4128", roughness: 0.9 });
  const leafMats = [
    std({ color: "#4e8a38", roughness: 0.85 }),
    std({ color: "#62a346", roughness: 0.85 }),
    std({ color: "#3d742b", roughness: 0.85 }),
  ];
  for (const [tx, tz, sc, k] of [
    [-11, -38, 1.15, 0],
    [10, -40, 1.25, 1],
    [-4.5, -52, 1.35, 2],
    [7.5, -56, 1.2, 0],
    [0, -68, 1.5, 1],
  ] as const) {
    const tg = new THREE.Group();
    tg.position.set(tx, 0, tz);
    tg.scale.setScalar(sc);
    scene.add(tg);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.9, 6.5, 10), trunkMat);
    tr.position.y = 3.25;
    tr.castShadow = true;
    tg.add(tr);
    for (const [cx, cy, cz, cr] of [
      [0, 7.6, 0, 3.2],
      [-2.1, 6.5, 0.8, 2.4],
      [2.0, 6.7, -0.6, 2.5],
      [0.4, 9.2, 0.3, 2.3],
    ] as const) {
      const c = new THREE.Mesh(new THREE.SphereGeometry(cr, 14, 10), leafMats[(k + Math.abs(Math.round(cx))) % 3]);
      c.position.set(cx, cy, cz);
      c.castShadow = true;
      tg.add(c);
    }
  }
  // distant pasture fence
  for (let fx = -28; fx <= 28; fx += 5.5) box(scene, timberDark, 0.35, 2.4, 0.35, fx, 1.2, -46, false);
  for (const fy of [0.9, 1.85]) box(scene, plank, 56, 0.25, 0.16, 0, fy, -46, false);
};
