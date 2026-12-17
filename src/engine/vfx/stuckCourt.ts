// Hero objects & outdoor hoop for funny-stuck-ball ("The Rim Ate Everything"):
// - `outdoorHoop`: authentic weathered white outdoor park backboard + steel frame + double-spring orange rim +
//   moving diamond-mesh net + progressive rim sag under weight + named `rim` anchor for stuck objects & Kyle.
// - `slipper`: sculpted curved rubber slide sandal (contoured footbed, raised heel lip, arched 3-stripe strap)
//   supporting footOf, handOf, free parabolic flight keys with spin, or rim attachment.
// - `courtProp`: hero thrown props (`gymBag`, `bottle`, `bench`) with flight keys, spin, or rim attachment.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { buildParkBenchMesh } from "../sets/nightCourt";
import type { Vfx } from "./index";

export const OUTDOOR_HOOP_POS: [number, number, number] = [0, 9.2, -10.8];
export const OUTDOOR_RIM_R = 1.28;

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx);
  return toTexture(canvas);
};
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);

const outdoorBoardTex = () =>
  paint(768, 512, (g) => {
    const r = rng(812);
    // Matte weathered white fiberglass board (matches the real clip's white backboard!)
    g.fillStyle = "#ecebe6";
    g.fillRect(0, 0, 768, 512);
    // Subtle weathering streaks & ball smudges near center
    for (let i = 0; i < 65; i++) {
      g.fillStyle = r() < 0.6 ? "rgba(150,145,136,0.12)" : "rgba(255,255,255,0.22)";
      g.beginPath();
      g.ellipse(r() * 768, r() * 512, 20 + r() * 75, 14 + r() * 50, r() * Math.PI, 0, Math.PI * 2);
      g.fill();
    }
    // Subtle basketball scuff marks around the target square
    for (let i = 0; i < 18; i++) {
      g.fillStyle = "rgba(135,90,55,0.12)";
      g.beginPath();
      g.arc(384 + (r() - 0.5) * 210, 320 + (r() - 0.5) * 140, 12 + r() * 18, 0, Math.PI * 2);
      g.fill();
    }
    // Outer charcoal/dark-grey border line (inset from aluminum frame)
    g.strokeStyle = "#52565e";
    g.lineWidth = 18;
    g.strokeRect(26, 26, 716, 460);
    // Inner shooter's target square (exact real-clip proportion!)
    g.strokeStyle = "#5c6068";
    g.lineWidth = 14;
    g.strokeRect(272, 250, 224, 186);
    // Subtle diagonal floodlight sheen across board
    const sheen = g.createLinearGradient(60, 0, 420, 512);
    sheen.addColorStop(0, "rgba(255,255,255,0)");
    sheen.addColorStop(0.45, "rgba(255,255,255,0.16)");
    sheen.addColorStop(0.55, "rgba(255,255,255,0.04)");
    sheen.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = sheen;
    g.fillRect(0, 0, 768, 512);
  });

export const buildOutdoorHoop = (p: Record<string, any>): Vfx => {
  const pos = (p.pos as [number, number, number]) ?? OUTDOOR_HOOP_POS;
  const R = (p.radius as number) ?? OUTDOOR_RIM_R;
  const root = new THREE.Group();
  root.position.set(...pos);

  const frame = new THREE.Group();
  root.add(frame);

  // Hinge the rim at the backboard mounting bracket (-R - 0.35) so sag tilts the rim realistically downward!
  const zb = -R - 0.35;
  const rimPivot = new THREE.Group();
  rimPivot.position.set(0, 0, zb);
  frame.add(rimPivot);
  const rimG = new THREE.Group();
  rimG.position.set(0, 0, -zb); // rimG origin stays at rim center [0,0,0] in local space!
  rimPivot.add(rimG);

  const steel = std({ color: "#b6bec9", metalness: 0.65, roughness: 0.35 });
  const darkSteel = std({ color: "#525864", metalness: 0.6, roughness: 0.45 });
  const orange = std({ color: "#e85418", roughness: 0.38, metalness: 0.35, emissive: "#481400", emissiveIntensity: 0.35 });

  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true;
    parent.add(m);
    return m;
  };

  // Solid weathered white fiberglass backboard (thickness 0.2)
  const bTex = outdoorBoardTex(); bTex.anisotropy = 8;
  const boardBackMat = std({ color: "#cfd3d8", roughness: 0.72, metalness: 0.1 });
  const boardFrontMat = std({ map: bTex, roughness: 0.62, metalness: 0.04, emissive: "#ffffff", emissiveIntensity: 0.02 });
  const boardBox = new THREE.Mesh(
    new THREE.BoxGeometry(5.5, 3.55, 0.2),
    [steel, steel, steel, steel, boardFrontMat, boardBackMat],
  );
  boardBox.position.set(0, 1.32, zb - 0.12);
  boardBox.castShadow = true; boardBox.receiveShadow = true;
  frame.add(boardBox);

  // Brushed aluminum perimeter frame around backboard
  for (const [w, h, x, y] of [
    [5.72, 0.16, 0, 3.12],
    [5.72, 0.2, 0, -0.48],
    [0.16, 3.72, -2.8, 1.32],
    [0.16, 3.72, 2.8, 1.32],
  ] as const) {
    add(frame, new RoundedBoxGeometry(w, h, 0.28, 2, 0.03), steel, x, y, zb - 0.11);
  }
  // Rear steel reinforcing cross-bars (visible from side/back views!)
  add(frame, new THREE.BoxGeometry(4.6, 0.22, 0.16), darkSteel, 0, 2.1, zb - 0.28);
  add(frame, new THREE.BoxGeometry(4.6, 0.22, 0.16), darkSteel, 0, 0.3, zb - 0.28);
  add(frame, new THREE.BoxGeometry(0.24, 2.2, 0.18), darkSteel, -1.65, 1.2, zb - 0.28);
  add(frame, new THREE.BoxGeometry(0.24, 2.2, 0.18), darkSteel, 1.65, 1.2, zb - 0.28);

  // Rim mounting plate + orange breakaway spring box + triangular gussets
  add(rimG, new RoundedBoxGeometry(0.95, 0.58, 0.12, 2, 0.02), orange, 0, -0.1, -R - 0.34);
  add(rimG, new RoundedBoxGeometry(0.68, 0.36, 0.42, 2, 0.04), orange, 0, -0.06, -R - 0.16);
  for (const sx of [-0.32, 0.32]) {
    add(rimG, new THREE.CylinderGeometry(0.08, 0.08, 0.28, 10), darkSteel, sx, -0.26, -R - 0.15);
  }
  // Main heavy orange steel rim ring
  const rim = add(rimG, new THREE.TorusGeometry(R, 0.115, 14, 56), orange);
  rim.rotation.x = Math.PI / 2;
  // Secondary under-ring wire for net loops
  const hookRing = add(rimG, new THREE.TorusGeometry(R - 0.05, 0.032, 8, 40), orange, 0, -0.12, 0);
  hookRing.rotation.x = Math.PI / 2;

  // Dynamic diamond-mesh rope net (14 rings x 6 levels)
  const N = 14, L = 6, H = 1.82;
  const cord = std({ color: "#ece8dc", roughness: 0.82, emissive: "#38352e", emissiveIntensity: 0.14 });
  const geo = new THREE.CylinderGeometry(0.036, 0.036, 1, 6);
  geo.translate(0, 0.5, 0); geo.rotateX(Math.PI / 2);
  const segs: { m: THREE.Mesh; a: [number, number]; b: [number, number] }[] = [];
  for (let l = 0; l < L - 1; l++) {
    for (let i = 0; i < N; i++) {
      for (const d of [0, 1]) {
        const j = l % 2 ? (i + d) % N : (i - 1 + d + N) % N;
        segs.push({ m: add(rimG, geo, cord), a: [l, i], b: [l + 1, j] });
      }
    }
  }
  const knot = (l: number, i: number, f: number, bulge: number, swish: number, out: THREE.Vector3) => {
    const t = l / (L - 1), a = ((i + (l % 2) * 0.5) / N) * Math.PI * 2;
    const slack = R * (1 - 0.42 * t + 0.08 * Math.pow(t, 3));
    const wide = R * (1 - 0.12 * t);
    const rad = slack + (wide - slack) * bulge;
    const sway = swish * t * t;
    return out.set(
      Math.cos(a) * rad * (1 - 0.28 * Math.abs(sway)) + sway * 0.55 * Math.sin(f * 1.4),
      -t * H * (1 - 0.12 * bulge) - 0.1 + Math.abs(sway) * 0.6 * t,
      Math.sin(a) * rad * (1 - 0.28 * Math.abs(sway)),
    );
  };

  const shake: { f: number; amp: number }[] = p.shake ?? [];
  const swishes: number[] = p.swish ?? [];
  const bulgeKeys: { f: number; v: number }[] = p.bulge ?? [{ f: 0, v: 0 }];
  const sagKeys: { f: number; v: number }[] = p.sag ?? [{ f: 0, v: 0 }];

  const evalKeys = (ks: { f: number; v: number }[], f: number) => {
    let i = 1;
    while (i < ks.length - 1 && f > ks[i].f) i++;
    const a = ks[Math.max(0, i - 1)], b = ks[Math.min(i, ks.length - 1)];
    return a === b ? a.v : a.v + (b.v - a.v) * ease("smooth", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  };

  const va = new THREE.Vector3(), vb = new THREE.Vector3(), zAxis = new THREE.Vector3(0, 0, 1);

  return {
    object: root,
    anchors: { rim: rimG },
    update: (f) => {
      let rattle = 0;
      for (const s of shake) if (f >= s.f) rattle += s.amp * Math.exp(-(f - s.f) / 10) * Math.sin((f - s.f) * 1.8);
      const sagRad = THREE.MathUtils.degToRad(evalKeys(sagKeys, f));
      frame.rotation.z = rattle * 0.014;
      frame.position.y = rattle * 0.035;
      // Positive rotation.x on rimPivot (at -z) tilts the +z front of the rim DOWNWARD!
      rimPivot.rotation.x = sagRad + rattle * 0.075;

      let sw = 0;
      for (const s of swishes) if (f >= s) sw += Math.exp(-(f - s) / 8) * Math.sin(((f - s) / 9) * Math.PI);
      const bulge = evalKeys(bulgeKeys, f);
      for (const s of segs) {
        knot(s.a[0], s.a[1], f, bulge, sw, va);
        knot(s.b[0], s.b[1], f, bulge, sw, vb);
        s.m.position.copy(va);
        s.m.scale.set(1, 1, va.distanceTo(vb));
        s.m.quaternion.setFromUnitVectors(zAxis, vb.sub(va).normalize());
      }
    },
  };
};

// ---------------------------------------------------------------- sculpted slide sandal (`slipper`)
// Real contoured footbed + textured outsole + raised heel rim + arched strap with 3 sport stripes!
const makeSlipperMesh = (bodyHex = "#1e2026", stripeHex = "#f2f0ea", accentHex = "#fcaa00"): THREE.Group => {
  const g = new THREE.Group();
  const rubber = std({ color: bodyHex, roughness: 0.72, metalness: 0.05 });
  const soleBot = std({ color: "#121318", roughness: 0.88 });
  const stripeMat = std({ color: stripeHex, roughness: 0.45 });
  const accentMat = std({ color: accentHex, roughness: 0.4, emissive: accentHex, emissiveIntensity: 0.12 });

  // Ergonomic rounded sandal outline (length ~1.42 along +z, width ~0.64 along x)
  const shape = new THREE.Shape();
  shape.moveTo(-0.26, -0.68);
  shape.bezierCurveTo(-0.34, -0.25, -0.36, 0.25, -0.31, 0.56);
  shape.bezierCurveTo(-0.24, 0.74, 0.24, 0.74, 0.31, 0.56);
  shape.bezierCurveTo(0.36, 0.25, 0.34, -0.25, 0.26, -0.68);
  shape.bezierCurveTo(0.18, -0.78, -0.18, -0.78, -0.26, -0.68);

  const footGeo = new THREE.ExtrudeGeometry(shape, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 3 });
  footGeo.rotateX(Math.PI / 2);
  const foot = new THREE.Mesh(footGeo, rubber);
  foot.position.y = 0.18;
  foot.castShadow = true; foot.receiveShadow = true;
  g.add(foot);

  // Dark grippy outsole plate underneath
  const outGeo = new THREE.ExtrudeGeometry(shape, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 });
  outGeo.rotateX(Math.PI / 2);
  const outsole = new THREE.Mesh(outGeo, soleBot);
  outsole.position.y = 0.05;
  g.add(outsole);

  // Molded raised heel lip around the rear
  const heelRim = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.045, 8, 18, Math.PI), rubber);
  heelRim.rotation.x = Math.PI / 2;
  heelRim.rotation.z = Math.PI;
  heelRim.position.set(0, 0.22, -0.46);
  g.add(heelRim);

  // Sculpted arched padded upper slide strap (spans across midfoot z = -0.1 .. +0.36)
  const strapPts: THREE.Vector2[] = [];
  for (let i = 0; i <= 14; i++) {
    const a = (i / 14) * Math.PI;
    strapPts.push(new THREE.Vector2(Math.cos(a) * 0.34, Math.sin(a) * 0.28));
  }
  const strapShape = new THREE.Shape();
  strapShape.moveTo(strapPts[0].x, strapPts[0].y);
  for (let i = 1; i < strapPts.length; i++) strapShape.lineTo(strapPts[i].x, strapPts[i].y);
  for (let i = strapPts.length - 1; i >= 0; i--) {
    const p0 = strapPts[i];
    strapShape.lineTo(p0.x * 0.78, Math.max(0, p0.y * 0.72));
  }
  strapShape.closePath();

  const strapGeo = new THREE.ExtrudeGeometry(strapShape, { depth: 0.56, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.025, bevelSegments: 3 });
  const strap = new THREE.Mesh(strapGeo, rubber);
  strap.position.set(0, 0.16, -0.14);
  strap.castShadow = true;
  g.add(strap);

  // 3 crisp sport stripes hugging the OUTER beveled surface of the arched strap cleanly from side to side
  for (const [dz, mat] of [[0.0, stripeMat], [0.14, accentMat], [0.28, stripeMat]] as const) {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 18; i++) {
      const a = Math.PI * 0.1 + (i / 18) * Math.PI * 0.8;
      pts.push(new THREE.Vector3(Math.cos(a) * 0.372, 0.165 + Math.sin(a) * 0.312, dz));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 20, 0.024, 8, false), mat);
    g.add(tube);
  }
  // Subtle molded footbed comfort grooves
  for (let i = -3; i <= 3; i++) {
    const groove = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.014, 0.028), soleBot);
    groove.position.set(0, 0.222, i * 0.14);
    g.add(groove);
  }
  return g;
};

type Key3 = { f: number; pos: [number, number, number]; rot?: [number, number, number]; arc?: number; spin?: [number, number, number]; ease?: string };

const evalFlight = (keys: Key3[], f: number, target: THREE.Object3D) => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  const u = a === b ? 0 : ease(b.ease ?? "linear", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
  target.position.fromArray(a.pos).lerp(new THREE.Vector3(...b.pos), u);
  target.position.y += (b.arc ?? 0) * 4 * u * (1 - u);
  const ra = a.rot ?? [0, 0, 0], rb = b.rot ?? ra;
  const sp = b.spin ?? [0, 0, 0];
  target.rotation.set(
    THREE.MathUtils.degToRad(ra[0] + (rb[0] - ra[0]) * u) + sp[0] * Math.PI * 2 * u,
    THREE.MathUtils.degToRad(ra[1] + (rb[1] - ra[1]) * u) + sp[1] * Math.PI * 2 * u,
    THREE.MathUtils.degToRad(ra[2] + (rb[2] - ra[2]) * u) + sp[2] * Math.PI * 2 * u,
  );
};

export const buildSlipper = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const mesh = makeSlipperMesh(p.color ?? "#1e2026", p.stripe ?? "#f2f0ea", p.accent ?? "#fcaa00");
  mesh.scale.setScalar((p.scale as number) ?? 1.0);
  root.add(mesh);

  const keys: Key3[] | undefined = p.keys;
  const footSide: "L" | "R" = p.foot ?? "R";
  const footUntil: number | undefined = p.footUntil;
  const handFrom: number | undefined = p.handFrom;
  const handUntil: number | undefined = p.handUntil;
  const footYaw = THREE.MathUtils.degToRad((p.footYaw as number) ?? 0);
  const handRot = ((p.handRot as [number, number, number]) ?? [20, 90, 90]).map((d) => THREE.MathUtils.degToRad(d));
  const handOff = (p.handOffset as [number, number, number]) ?? [0, 0, 0];
  const staticPos = p.pos as [number, number, number] | undefined;
  const staticRot = p.rot as [number, number, number] | undefined;
  const showFrom: number = p.showFrom ?? -9999;
  const hideAt: number = p.hideAt ?? 99999;

  return {
    object: root,
    update: (f) => {
      root.visible = f >= showFrom && f < hideAt;
      if (!root.visible) return;
      const feet = root.userData.feet as { L: THREE.Vector3; R: THREE.Vector3 } | undefined;
      const hands = root.userData.hands as THREE.Vector3[] | undefined;

      if (feet && (footUntil === undefined || f <= footUntil)) {
        const pt = footSide === "L" ? feet.L : feet.R;
        mesh.position.copy(pt).add(new THREE.Vector3(0, -0.06, 0));
        mesh.rotation.set(0, footYaw, 0);
        return;
      }
      if (hands && hands.length > 0 && handFrom !== undefined && f >= handFrom && (handUntil === undefined || f <= handUntil)) {
        mesh.position.copy(hands[0]).add(new THREE.Vector3(...handOff));
        mesh.rotation.set(handRot[0], handRot[1], handRot[2]);
        return;
      }
      if (keys && keys.length > 0) {
        evalFlight(keys, f, mesh);
        return;
      }
      if (staticPos) mesh.position.set(...staticPos);
      if (staticRot) mesh.rotation.set(...staticRot.map((d) => THREE.MathUtils.degToRad(d)) as [number, number, number]);
    },
  };
};

// ---------------------------------------------------------------- Hero thrown court props (`gymBag`, `bottle`, `bench`)
const makeGymBagMesh = (): THREE.Group => {
  const g = new THREE.Group();
  const bagTex = paint(256, 256, (c) => {
    const r = rng(821);
    c.fillStyle = "#224d78"; c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 4000; i++) {
      c.fillStyle = i % 2 ? "rgba(15,35,60,0.2)" : "rgba(110,160,210,0.14)";
      c.fillRect(r() * 256, r() * 256, 2, 2);
    }
    // Bright sporty accent stripe
    c.fillStyle = "#f2a922"; c.fillRect(0, 108, 256, 26);
    c.fillStyle = "#f4f2ea"; c.fillRect(0, 100, 256, 6); c.fillRect(0, 136, 256, 6);
  });
  const bodyMat = std({ map: bagTex, roughness: 0.75 });
  const trimMat = std({ color: "#1c2028", roughness: 0.7 });
  const zipMat = std({ color: "#d0d6df", metalness: 0.75, roughness: 0.25 });

  // Main cylindrical-rounded duffel body
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 2.05, 18), bodyMat);
  body.rotation.z = Math.PI / 2; body.scale.set(1, 1, 0.88); body.castShadow = true; g.add(body);
  // End cap pockets
  for (const sx of [-1.04, 1.04]) {
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.64, 0.62, 0.16, 18), trimMat);
    cap.rotation.z = Math.PI / 2; cap.position.x = sx; cap.scale.set(1, 1, 0.86); g.add(cap);
  }
  // Top silver zipper & dual carry handles
  const zip = new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.06, 0.08), zipMat);
  zip.position.set(0, 0.64, 0); g.add(zip);
  for (const sz of [-0.26, 0.26]) {
    const strap = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.045, 8, 18, Math.PI), trimMat);
    strap.position.set(0, 0.56, sz); g.add(strap);
  }
  return g;
};

const makeBottleMesh = (): THREE.Group => {
  const g = new THREE.Group();
  const botTex = paint(256, 256, (c) => {
    c.fillStyle = "#1fa4c2"; c.fillRect(0, 0, 256, 256);
    // Crisp dark-navy sports wrap band + white bolt stripe + measurement ticks
    c.fillStyle = "#162638"; c.fillRect(0, 92, 256, 78);
    c.fillStyle = "#f2a922"; c.fillRect(0, 92, 256, 9); c.fillRect(0, 161, 256, 9);
    c.fillStyle = "#f4f6f8";
    c.font = "bold 36px sans-serif"; c.textAlign = "center"; c.fillText("HYDRO", 128, 142);
    // Measurement scale ticks on the side
    c.fillStyle = "rgba(255,255,255,0.65)";
    for (let y = 30; y <= 230; y += 22) c.fillRect(226, y, y % 44 === 0 ? 18 : 10, 3);
  });
  const bodyMat = std({ map: botTex, roughness: 0.28, metalness: 0.08, emissive: "#082c36", emissiveIntensity: 0.14 });
  const capMat = std({ color: "#1a1e24", roughness: 0.5 });

  const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.26, 1.08, 18), bodyMat);
  bot.position.y = 0.54; bot.castShadow = true; g.add(bot);
  const shoulder = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.28, 0.22, 18), std({ color: "#1fa4c2", roughness: 0.28 }));
  shoulder.position.y = 1.18; g.add(shoulder);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.18, 18), capMat);
  cap.position.y = 1.35; g.add(cap);
  const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.16, 10), std({ color: "#f05a22", roughness: 0.4 }));
  spout.position.y = 1.5; g.add(spout);
  return g;
};

export const buildCourtProp = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group();
  const kind = (p.kind as string) ?? "gymBag";
  let mesh: THREE.Group;
  if (kind === "bench") {
    const wood = std({
      map: paint(256, 64, (g) => {
        const r = rng(844);
        g.fillStyle = "#8a5c38"; g.fillRect(0, 0, 256, 64);
        for (let i = 0; i < 40; i++) {
          g.strokeStyle = r() < 0.5 ? "rgba(55,32,16,0.3)" : "rgba(180,130,85,0.22)";
          g.lineWidth = 1 + r() * 2;
          const y = r() * 64;
          g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke();
        }
      }),
      roughness: 0.72,
    });
    const iron = std({ color: "#232830", metalness: 0.6, roughness: 0.45 });
    mesh = buildParkBenchMesh(wood, iron);
    // Center bench around its mass so rotations look natural
    mesh.children.forEach((c) => { c.position.y -= 1.3; });
  } else if (kind === "bottle") {
    mesh = makeBottleMesh();
  } else {
    mesh = makeGymBagMesh();
  }
  mesh.scale.setScalar((p.scale as number) ?? 1.0);
  root.add(mesh);

  const keys: Key3[] | undefined = p.keys;
  const staticPos = p.pos as [number, number, number] | undefined;
  const staticRot = p.rot as [number, number, number] | undefined;
  const showFrom: number = p.showFrom ?? -9999;
  const hideAt: number = p.hideAt ?? 99999;

  return {
    object: root,
    update: (f) => {
      root.visible = f >= showFrom && f < hideAt;
      if (!root.visible) return;
      if (keys && keys.length > 0) {
        evalFlight(keys, f, mesh);
        return;
      }
      if (staticPos) mesh.position.set(...staticPos);
      if (staticRot) mesh.rotation.set(...staticRot.map((d) => THREE.MathUtils.degToRad(d)) as [number, number, number]);
    },
  };
};
