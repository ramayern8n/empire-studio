// `butterfly`: the hero butterfly of funny-butterfly-girl (blue morpho on top, brown with eye spots underneath, a soft
// round body, big friendly eyes). `butterflySwarm`: hundreds of small coloured ones, instanced. Stateless: everything
// comes from the frame. The butterfly faces +z, wings flap round the body axis. Sizes: a hero wingspan is 2 studs.
import * as THREE from "three";
import { ease } from "../core/ease";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "./index";

type V3 = [number, number, number];
type Key = { f: number; v?: any; pos?: V3; ease?: string; arc?: number };

/** right wing outline, hinge on x = 0, +z forward: a fore wing swept forward and a round hind wing */
const FORE: [number, number][] = [[0, 0.1], [0.22, 0.42], [0.55, 0.68], [0.95, 0.74], [1.08, 0.58], [1.0, 0.32], [0.82, 0.14], [0.5, 0.02], [0, -0.02]];
const HIND: [number, number][] = [[0, 0.04], [0.42, 0.02], [0.74, -0.12], [0.8, -0.36], [0.66, -0.56], [0.4, -0.64], [0.18, -0.48], [0, -0.14]];
const X0 = 0, X1 = 1.12, Z0 = -0.68, Z1 = 0.8;

const outline = (pts: [number, number][]) => {
  const c = new THREE.CatmullRomCurve3(pts.map(([x, z]) => new THREE.Vector3(x, z, 0)), true, "centripetal", 0.5);
  return c.getSpacedPoints(90).map((p) => new THREE.Vector2(Math.max(0, p.x), p.y));
};
const wingGeo = (pts: [number, number][]) => {
  const g = new THREE.ShapeGeometry(new THREE.Shape(outline(pts)));
  const pos = g.getAttribute("position"), uv = g.getAttribute("uv");
  for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) - X0) / (X1 - X0), (pos.getY(i) - Z0) / (Z1 - Z0));
  g.rotateX(Math.PI / 2); // the shape's y becomes +z; the front face now looks down
  return g;
};

type Style = "top" | "under" | "swarm";
const wingTexture = (pts: [number, number][], style: Style) => {
  const S = 512, { canvas, ctx: g } = makeCanvas(S, S);
  const P = (x: number, z: number): [number, number] => [((x - X0) / (X1 - X0)) * S, (1 - (z - Z0) / (Z1 - Z0)) * S];
  const path = () => { g.beginPath(); outline(pts).forEach((p, i) => { const [a, b] = P(p.x, p.y); if (i) g.lineTo(a, b); else g.moveTo(a, b); }); g.closePath(); };
  const [hx, hy] = P(0, 0), r = rng(style === "under" ? 41 : 17);
  const grad = g.createRadialGradient(hx, hy, 10, hx, hy, S * 0.95);
  const stops = style === "top" ? ["#063a78", "#0c78e8", "#29c2ff", "#1668d8"] : style === "under" ? ["#3a2716", "#6e4a2a", "#8c6438", "#4c331d"] : ["#a8a8a8", "#e8e8e8", "#ffffff", "#f0f0f0"];
  grad.addColorStop(0, stops[0]); grad.addColorStop(0.3, stops[1]); grad.addColorStop(0.6, stops[2]); grad.addColorStop(1, stops[3]);
  g.fillStyle = grad; path(); g.fill();
  g.save(); path(); g.clip();
  g.strokeStyle = style === "under" ? "rgba(230,200,150,0.35)" : "rgba(5,20,50,0.3)"; g.lineWidth = 4;
  for (const p of outline(pts).filter((_, i) => i % 9 === 0)) { const [a, b] = P(p.x, p.y); g.beginPath(); g.moveTo(hx, hy); g.quadraticCurveTo((hx + a) / 2 + 14, (hy + b) / 2 - 8, a, b); g.stroke(); }
  if (style === "under") {
    for (let i = 0; i < 900; i++) { g.fillStyle = r() < 0.5 ? "rgba(235,205,160,0.3)" : "rgba(25,12,4,0.35)"; g.beginPath(); g.arc(r() * S, r() * S, 1 + r() * 4, 0, 7); g.fill(); }
    const spots: [number, number, number][] = pts === FORE ? [[0.72, 0.46, 0.11], [0.48, 0.3, 0.06]] : [[0.46, -0.34, 0.15], [0.62, -0.14, 0.06]];
    for (const [x, z, s] of spots) {
      const [a, b] = P(x, z), R = (s / (X1 - X0)) * S;
      for (const [k, c] of [[1.25, "#1c1006"], [1.0, "#e6b23c"], [0.68, "#120a04"]] as const) { g.fillStyle = c; g.beginPath(); g.arc(a, b, R * k, 0, 7); g.fill(); }
      g.fillStyle = "#fff6e0"; g.beginPath(); g.arc(a - R * 0.22, b - R * 0.22, R * 0.2, 0, 7); g.fill();
    }
  }
  path(); g.strokeStyle = "#07080d"; g.lineWidth = style === "swarm" ? 70 : 62; g.stroke(); // the dark border
  g.restore();
  if (style !== "under") for (const p of outline(pts).filter((q, i) => i % 5 === 0 && q.x > 0.25)) {
    const [a, b] = P(p.x * 0.945, p.y * 0.945); g.fillStyle = "#ffffff"; g.beginPath(); g.arc(a, b, style === "swarm" ? 10 : 6.5, 0, 7); g.fill();
  }
  return toTexture(canvas);
};

/** one side of the hero: two wings with a top and an underside */
const heroWing = () => {
  const w = new THREE.Group();
  for (const [pts, y] of [[FORE, 0.008], [HIND, 0]] as const) {
    const geo = wingGeo(pts), top = wingTexture(pts, "top"), under = wingTexture(pts, "under");
    const a = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: top, side: THREE.BackSide, roughness: 0.35, metalness: 0.1, emissive: "#ffffff", emissiveMap: top, emissiveIntensity: 0.32 }));
    const b = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: under, side: THREE.FrontSide, roughness: 0.75, emissive: "#ffffff", emissiveMap: under, emissiveIntensity: 0.16 }));
    for (const m of [a, b]) { m.position.y = y; m.castShadow = true; w.add(m); }
  }
  return w;
};

const span = (keys: Key[], f: number): [Key, Key, number] => {
  let i = 1;
  while (i < keys.length - 1 && f > keys[i].f) i++;
  const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
  return [a, b, a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))))];
};
const num = (keys: Key[] | undefined, f: number, d: number) => { if (!keys?.length) return d; const [a, b, u] = span(keys, f); return (a.v as number) + ((b.v as number) - (a.v as number)) * u; };
const place = (keys: Key[], f: number, out: THREE.Vector3) => {
  const [a, b, u] = span(keys, f);
  out.fromArray(a.pos!).lerp(new THREE.Vector3(...b.pos!), u);
  out.y += (b.arc ?? 0) * 4 * u * (1 - u);
  return out;
};

/** params: keys [{f,pos,arc}] (offsets when "mouthOf"/"handOf" is set), yaw / pitch / roll / flap keys ({f,v}; flap 1 =
 *  flying, 0 = resting with the wings slowly opening and closing), scale */
export const buildButterfly = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), fly = new THREE.Group(), body = new THREE.Group();
  root.add(fly); fly.add(body);
  const dark = new THREE.MeshStandardMaterial({ color: "#1b1420", roughness: 0.55, emissive: "#140c18" });
  const fur = new THREE.MeshStandardMaterial({ color: "#2e2334", roughness: 0.9, emissive: "#1a1220" });
  const white = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.2, emissive: "#ffffff", emissiveIntensity: 0.35 });
  const black = new THREE.MeshStandardMaterial({ color: "#05060a", roughness: 0.1 });
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; body.add(m); return m; };
  add(new THREE.SphereGeometry(0.11, 24, 18), fur, 0, 0.01, 0.06).scale.set(1, 0.95, 1.35);
  add(new THREE.CapsuleGeometry(0.075, 0.36, 8, 16), dark, 0, -0.005, -0.27).rotation.x = Math.PI / 2;
  add(new THREE.SphereGeometry(0.12, 24, 18), fur, 0, 0.04, 0.26);
  for (const s of [-1, 1]) {
    add(new THREE.SphereGeometry(0.062, 18, 14), white, s * 0.066, 0.085, 0.33);
    add(new THREE.SphereGeometry(0.036, 14, 10), black, s * 0.07, 0.095, 0.385);
    add(new THREE.SphereGeometry(0.012, 8, 6), white, s * 0.082, 0.11, 0.418);
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(s * 0.04, 0.14, 0.3), new THREE.Vector3(s * 0.12, 0.34, 0.42), new THREE.Vector3(s * 0.24, 0.43, 0.56)]);
    add(new THREE.TubeGeometry(curve, 20, 0.012, 6), dark);
    add(new THREE.SphereGeometry(0.036, 12, 8), dark, s * 0.24, 0.43, 0.56);
    for (const [z, out] of [[0.18, 0.1], [0.04, 0.16], [-0.1, 0.12]] as const) {
      const leg = new THREE.CatmullRomCurve3([new THREE.Vector3(s * 0.05, -0.05, z), new THREE.Vector3(s * (0.08 + out), -0.04, z + (z - 0.04) * 0.6), new THREE.Vector3(s * (0.1 + out), -0.2, z + (z - 0.04) * 1.2)]);
      add(new THREE.TubeGeometry(leg, 12, 0.011, 5), dark);
    }
  }
  const wings = [1, -1].map((s) => { const hinge = new THREE.Group(), w = heroWing(); w.scale.x = s; hinge.add(w); hinge.position.x = s * 0.04; body.add(hinge); return { s, hinge }; });

  const at = new THREE.Vector3();
  const update = (f: number) => {
    place(p.keys as Key[], f, at);
    const hands = root.userData.hands as THREE.Vector3[] | undefined;
    if (hands?.length) at.add(hands[0]);
    const k = num(p.flap, f, 1); // 1 flying, 0 resting
    // resting: a slow open and shut; flying: a fast full beat
    const rest = 0.35 + 0.75 * Math.max(0, Math.sin(f * 0.13)), flyA = 0.35 + 0.95 * Math.sin(f * 2.05);
    const a = rest + (flyA - rest) * k;
    wings.forEach((w) => { w.hinge.rotation.z = w.s * a; });
    fly.position.copy(at);
    fly.position.y += k * 0.09 * Math.sin(f * 2.05 + 1.6);
    const d = THREE.MathUtils.degToRad;
    fly.rotation.set(d(num(p.pitch, f, 0)), d(num(p.yaw, f, 0)), d(num(p.roll, f, 0)), "YXZ");
    fly.scale.setScalar((p.scale as number) ?? 1);
  };
  update(0);
  return { object: root, update };
};

const COLORS = ["#2aa8ff", "#2aa8ff", "#3f7cff", "#ff5fa8", "#ffc823", "#ff8a1f", "#a96bff", "#45d07a", "#ff4f4f", "#36d7d0"];
/** params: count, from [x,y,z] (or a list of points), fromSpread [x,y,z], keys [{f,pos}] = centre of the cloud over time,
 *  radius [x,y,z], hole (0..1: keep the middle empty so a face stays visible), t0, stagger, dur (flight from `from` into
 *  the cloud), swirl (turns per second round the centre), size [min,max] */
export const buildButterflySwarm = (p: Record<string, any>, seed: number): Vfx => {
  const n = (p.count as number) ?? 60, r = rng(seed + 9), group = new THREE.Group();
  const tex = [wingTexture(FORE, "swarm"), wingTexture(HIND, "swarm")];
  const geos = [wingGeo(FORE), wingGeo(HIND)];
  const meshes = geos.map((geo, i) => [1, -1].map((s) => {
    const m = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map: tex[i], side: THREE.DoubleSide, alphaTest: 0.5 }), n);
    m.frustumCulled = false; group.add(m); return { m, s };
  })).flat();
  const bodies = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.09, 0.5, 4, 8).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#1d1522", roughness: 0.6 }), n);
  bodies.frustumCulled = false; group.add(bodies);

  const froms = (Array.isArray((p.from as any)?.[0]) ? p.from : [p.from ?? [0, 6, -6]]) as V3[];
  const spread = (p.fromSpread as V3) ?? [0.8, 1, 0.3], radius = (p.radius as V3) ?? [3, 3, 2], hole = (p.hole as number) ?? 0;
  const t0 = (p.t0 as number) ?? 0, stagger = (p.stagger as number) ?? 10, dur = (p.dur as number) ?? 20, swirl = (p.swirl as number) ?? 0.25;
  const [s0, s1] = (p.size as [number, number]) ?? [0.32, 0.6];
  const who = Array.from({ length: n }, (_, i) => {
    const c = new THREE.Color(COLORS[Math.floor(r() * COLORS.length)]);
    meshes.forEach(({ m }) => m.setColorAt(i, c));
    const th = r() * Math.PI * 2, u = r() * 2 - 1, q = Math.sqrt(1 - u * u), k = hole + (1 - hole) * Math.cbrt(r());
    const src = froms[Math.floor(r() * froms.length)];
    return {
      off: new THREE.Vector3(q * Math.cos(th) * k, u * k, q * Math.sin(th) * k),
      src: new THREE.Vector3(src[0] + (r() - 0.5) * 2 * spread[0], src[1] + (r() - 0.5) * 2 * spread[1], src[2] + (r() - 0.5) * 2 * spread[2]),
      start: t0 + r() * stagger, size: s0 + r() * (s1 - s0), ph: r() * 6.28, rate: 1.5 + r() * 0.9, turn: swirl * (0.5 + r()) * (r() < 0.75 ? 1 : -1),
      bulge: new THREE.Vector3((r() - 0.5) * 3, r() * 2.2, r() * 1.6),
    };
  });
  const centre = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  const posAt = (w: (typeof who)[number], f: number, out: THREE.Vector3) => {
    const t = f - w.start, u = ease("easeOutSine", Math.min(1, Math.max(0, t / dur)));
    place(p.keys as Key[], f, centre);
    const ang = (f / 30) * Math.PI * 2 * w.turn, c = Math.cos(ang), s = Math.sin(ang);
    out.set((w.off.x * c - w.off.z * s) * radius[0], w.off.y * radius[1], (w.off.x * s + w.off.z * c) * radius[2]).add(centre);
    out.x += 0.22 * Math.sin(f * 0.17 + w.ph); out.y += 0.3 * Math.sin(f * 0.23 + w.ph * 2);
    out.lerp(w.src, 1 - u);
    return out.addScaledVector(w.bulge, Math.sin(u * Math.PI));
  };
  const M = new THREE.Matrix4(), W = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, "YXZ"), S = new THREE.Vector3();
  const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
  const update = (f: number) => {
    who.forEach((w, i) => {
      if (f < w.start) { meshes.forEach(({ m }) => m.setMatrixAt(i, ZERO)); bodies.setMatrixAt(i, ZERO); return; }
      posAt(w, f, a); posAt(w, f - 2, b);
      const dx = a.x - b.x, dy = a.y - b.y, dz = a.z - b.z;
      E.set(-0.5 - Math.max(-0.6, Math.min(0.6, dy * 1.5)), Math.atan2(dx, dz || 0.001), Math.sin(f * 0.11 + w.ph) * 0.35);
      Q.setFromEuler(E); S.setScalar(w.size);
      M.compose(a, Q, S);
      bodies.setMatrixAt(i, M);
      const beat = 0.3 + 0.9 * Math.sin(f * w.rate + w.ph);
      meshes.forEach(({ m, s }) => {
        W.makeRotationZ(s * beat).scale(S.set(s, 1, 1));
        m.setMatrixAt(i, W.premultiply(M));
      });
      S.setScalar(w.size);
    });
    meshes.forEach(({ m }) => { m.instanceMatrix.needsUpdate = true; });
    bodies.instanceMatrix.needsUpdate = true;
  };
  update(0);
  return { object: group, update };
};
