// `grasshopper`: the hero insect of funny-grasshopper. Smooth body (distance field), big cartoon eyes, folded hind
// legs, antennae and wings. Origin = under the belly, on whatever it stands on; it faces +z, up is +y.
// keys: [{ f, on?: "world" | "chest" | "nose", pos, yaw?, pitch?, roll?, scale?, arc?, ease? }]
//   "chest" / "nose" need "bodyOf": <actor index>; `pos` is then an offset in that anchor's frame and the insect
//   stands on the surface (on the chest: head up, back outward). yaw turns it about its own up axis.
// lids, lookUp (head tips back, degrees), grip (flattens and hooks on), cling (back end lifted by a gale), chirp
// ([[f0, f1]] wings buzz), feelers, gape (open mouth 0..1): numbers over time [{ f, v }].
import * as THREE from "three";
import { ease } from "../core/ease";
import { meshSdf } from "./toad";
import type { Vfx } from "./index";

type P3 = [number, number, number];
type Key = { f: number; v: number; ease?: string };
const ell = (x: number, y: number, z: number, c: P3, r: P3) => {
  const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2];
  const k0 = Math.sqrt(px * px + py * py + pz * pz), k1 = Math.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2);
  return k1 === 0 ? -Math.min(...r) : (k0 * (k0 - 1)) / k1;
};
const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const bodySdf = (x: number, y: number, z: number) => {
  let d = ell(x, y, z, [0, 0.32, 0.1], [0.19, 0.2, 0.27]);                       // thorax
  d = smin(d, ell(x, y, z, [0, 0.3, -0.26], [0.175, 0.165, 0.34]), 0.1);          // abdomen
  d = smin(d, ell(x, y, z, [0, 0.33, -0.6], [0.1, 0.095, 0.24]), 0.1);            // tail
  d = smin(d, ell(x, y, z, [0, 0.44, 0.12], [0.13, 0.11, 0.2]), 0.08);            // saddle
  return d;
};
const headSdf = (x: number, y: number, z: number) => smin(ell(x, y, z, [0, 0.01, 0.06], [0.2, 0.215, 0.19]), ell(x, y, z, [0, -0.09, 0.14], [0.15, 0.15, 0.12]), 0.07);
const C = (h: string) => new THREE.Color(h);
const sm = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const bodyPaint = (x: number, y: number, z: number, out: THREE.Color) => {
  out.copy(C("#7ed82a")).lerp(C("#3d9a14"), sm(0.34, 0.5, y));                    // darker back
  out.lerp(C("#f6e35a"), 1 - sm(0.16, 0.27, y));                                  // yellow belly
  if (z < -0.1) out.lerp(C("#2f7a10"), sm(0.55, 0.95, Math.sin(z * 38)) * 0.75);  // segment rings
  out.lerp(C("#f6e35a"), sm(0.02, 0, Math.abs(y - 0.36 - z * 0.05)) * 0.9);       // side stripe
  return out;
};
const headPaint = (_x: number, y: number, _z: number, out: THREE.Color) => out.copy(C("#86dd2e")).lerp(C("#f2dc58"), 1 - sm(-0.16, -0.04, y)).lerp(C("#469e18"), sm(0.1, 0.2, y));
let BODY: THREE.BufferGeometry | null = null, HEAD: THREE.BufferGeometry | null = null;

export const buildGrasshopper = (p: Record<string, any>): Vfx => {
  const root = new THREE.Group(), pivot = new THREE.Group(), body = new THREE.Group();
  root.add(pivot); pivot.position.set(0, 0, 0.45); pivot.add(body); body.position.set(0, 0, -0.45);   // cling turns about the front feet
  const plain = (color: string, rough = 0.4, glow = 0.16) => new THREE.MeshStandardMaterial({ color, roughness: rough, emissive: new THREE.Color(color), emissiveIntensity: glow });
  const skin = () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.34, emissive: "#1c4006", emissiveIntensity: 0.55 });
  const leg = plain("#5fc21e"), thigh = plain("#8ae02e"), shin = plain("#f08a24"), dark = plain("#173006", 0.5, 0), white = plain("#ffffff", 0.15, 0.3), black = plain("#0c0c0c", 0.1, 0);
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
    const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o;
  };
  const ball = (r: number) => new THREE.SphereGeometry(r, 24, 18);
  add(body, (BODY ??= meshSdf(bodySdf, [-0.28, 0.06, -0.92], [0.28, 0.62, 0.42], 0.015, bodyPaint)), skin());

  const head = new THREE.Group(); head.position.set(0, 0.4, 0.38); body.add(head);
  add(head, (HEAD ??= meshSdf(headSdf, [-0.24, -0.27, -0.16], [0.24, 0.25, 0.3], 0.014, headPaint)), skin());
  const lids: THREE.Group[] = [];
  for (const s of [-1, 1]) {
    const eye = new THREE.Group(); eye.position.set(s * 0.135, 0.13, 0.13); eye.rotation.y = s * 0.34; head.add(eye);
    add(eye, ball(0.135), white);
    add(eye, ball(0.074), black, -s * 0.012, 0.008, 0.078);
    add(eye, ball(0.022), white, -s * 0.012 + 0.028, 0.04, 0.142);
    const hinge = new THREE.Group(); eye.add(hinge); lids.push(hinge);
    add(hinge, new THREE.SphereGeometry(0.144, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), thigh);
  }
  const smile = new THREE.CatmullRomCurve3([[-0.085, -0.085, 0.247], [-0.04, -0.112, 0.262], [0, -0.118, 0.266], [0.04, -0.112, 0.262], [0.085, -0.085, 0.247]].map((v) => new THREE.Vector3(...(v as P3))));
  const lips = add(head, new THREE.TubeGeometry(smile, 24, 0.011, 8), dark);
  const open = add(head, ball(0.055), dark, 0, -0.115, 0.245);
  const feelers = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 0.06, 0.2, 0.14); head.add(g);
    const c = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0, 0), new THREE.Vector3(s * 0.08, 0.28, 0.1), new THREE.Vector3(s * 0.2, 0.46, -0.04), new THREE.Vector3(s * 0.32, 0.5, -0.3)]);
    add(g, new THREE.TubeGeometry(c, 40, 0.014, 6), dark);
    add(g, ball(0.038), shin).position.copy(c.getPoint(1));
    return g;
  });
  const wings = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 0.07, 0.49, 0.04); body.add(g);
    const w = add(g, ball(1), new THREE.MeshStandardMaterial({ color: "#2f8a12", roughness: 0.3, emissive: "#14380a", transparent: true, opacity: 0.94 }), 0, 0, -0.42);
    w.scale.set(0.085, 0.022, 0.47);
    for (const k of [-0.035, 0, 0.035]) add(g, new THREE.CylinderGeometry(0.005, 0.005, 0.74, 5), thigh, k, 0.022, -0.42).rotation.x = Math.PI / 2;
    return g;
  });

  const UP = new THREE.Vector3(0, 1, 0);
  const bone = (r0: number, r1: number, m: THREE.Material) => {
    const o = add(body, new THREE.CylinderGeometry(r1, r0, 1, 14, 1, true), m), a = add(body, ball(r0), m), b = add(body, ball(r1), m);
    return (p0: THREE.Vector3, p1: THREE.Vector3) => {
      const d = p1.clone().sub(p0), len = d.length();
      o.position.copy(p0).addScaledVector(d, 0.5); o.scale.set(1, len, 1); o.quaternion.setFromUnitVectors(UP, d.normalize());
      a.position.copy(p0); b.position.copy(p1);
    };
  };
  const legs = [-1, 1].map(() => ({
    h1: bone(0.092, 0.045, thigh), h2: bone(0.034, 0.028, shin), h3: bone(0.028, 0.024, dark),
    m1: bone(0.045, 0.032, leg), m2: bone(0.032, 0.024, leg), m3: bone(0.026, 0.022, dark),
    f1: bone(0.045, 0.032, leg), f2: bone(0.032, 0.024, leg), f3: bone(0.026, 0.022, dark),
  }));

  const num = (keys: Key[] | undefined, f: number, d: number) => {
    if (!keys?.length) return d;
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(i, keys.length - 1)];
    const u = a === b || b.f === a.f ? (f >= b.f ? 1 : 0) : ease(b.ease ?? "easeInOutSine", Math.min(1, Math.max(0, (f - a.f) / (b.f - a.f))));
    return a.v + (b.v - a.v) * u;
  };
  // head up, back outward: the insect's frame laid on a surface that faces +z
  const ON_CHEST = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(-1, 0, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 1, 0)));
  const d2r = Math.PI / 180;
  const place = (k: any) => {
    const pos = new THREE.Vector3(...(k.pos as P3)), q = new THREE.Quaternion(), m: THREE.Matrix4 | undefined = k.on && k.on !== "world" ? root.userData.body?.[k.on] : undefined;
    if (m) {
      const p0 = new THREE.Vector3(), q0 = new THREE.Quaternion(), s0 = new THREE.Vector3();
      m.decompose(p0, q0, s0);
      pos.multiply(s0).applyQuaternion(q0).add(p0); q.copy(q0);
      if (k.on === "chest") q.multiply(ON_CHEST);
    }
    q.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler((k.pitch ?? 0) * d2r, (k.yaw ?? 0) * d2r, (k.roll ?? 0) * d2r, "YXZ")));
    return { pos, q, s: (k.scale as number) ?? 1 };
  };

  const update = (f: number) => {
    const keys = p.keys as any[];
    let i = 1;
    while (i < keys.length - 1 && f > keys[i].f) i++;
    const k0 = keys[Math.max(0, i - 1)], k1 = keys[Math.min(i, keys.length - 1)];
    const t = k0 === k1 || k1.f === k0.f ? (f >= k1.f ? 1 : 0) : ease(k1.ease ?? "linear", Math.min(1, Math.max(0, (f - k0.f) / (k1.f - k0.f))));
    const a = place(k0), b = place(k1), air = Math.sin(Math.PI * t) * (k1.arc ?? 0);
    root.position.copy(a.pos).lerp(b.pos, t); root.position.y += air;
    root.quaternion.copy(a.q).slerp(b.q, t);
    root.scale.setScalar(a.s + (b.s - a.s) * t);

    const grip = num(p.grip, f, 0), cling = num(p.cling, f, 0), jump = Math.abs(air) > 0.05 ? Math.min(1, Math.sin(Math.PI * t) * 1.6) : 0;
    const gale = cling * Math.sin(f * 2.4);
    pivot.rotation.x = (cling * 34 + gale * 7) * d2r; pivot.rotation.z = gale * 0.07;
    let buzz = 0;
    for (const [a0, a1] of (p.chirp ?? []) as number[][]) if (f >= a0 && f <= a1) buzz = 1;
    wings.forEach((w, n) => {
      const s = n === 0 ? -1 : 1, o = Math.max(jump, cling * 0.7);
      w.rotation.set((buzz * (0.3 + 0.18 * Math.sin(f * 3.1)) + o * 0.45), -s * (o * 0.7 + buzz * 0.12), s * (o * 0.3 + buzz * 0.2 * Math.abs(Math.sin(f * 3.1))));
    });
    head.rotation.x = -num(p.lookUp, f, 0) * d2r;
    head.rotation.y = num(p.headYaw, f, 0) * d2r;
    const gape = num(p.gape, f, 0);
    open.visible = gape > 0.05; open.scale.set(0.8 + gape * 0.4, 0.3 + gape, 0.55); lips.visible = gape <= 0.05;
    let lid = num(p.lids, f, 0.06);
    const blink = (f + 23) % 67;
    if (p.blink !== false && blink < 5) lid = Math.max(lid, 1 - Math.abs(blink - 2) / 3);
    lids.forEach((h) => { h.rotation.x = (-78 + lid * 170) * d2r; });
    const sway = num(p.feelers, f, 0.4);
    feelers.forEach((g, n) => { g.rotation.set(Math.sin(f * 0.21 + n * 2) * 0.16 * sway - cling * 1.3 - gale * 0.2, 0, Math.sin(f * 0.17 + n) * 0.12 * sway); });
    legs.forEach((L, n) => {
      const s = n === 0 ? -1 : 1, V = (x: number, y: number, z: number) => new THREE.Vector3(s * x, y, z);
      const mix = (u: THREE.Vector3, v: THREE.Vector3, w: number) => u.lerp(v, w);
      const hip = V(0.16, 0.27, -0.12);
      const knee = mix(mix(V(0.44, 0.74, -0.52), V(0.46, 0.52, -0.42), grip), V(0.3, 0.3, -0.86), Math.max(jump, cling));
      const ankle = mix(mix(V(0.36, 0.08, -0.34), V(0.44, -0.01, -0.26), grip), V(0.28, 0.22, -1.34), Math.max(jump, cling));
      const toe = ankle.clone().add(V(0.09, -0.06, 0.18));
      L.h1(hip, knee); L.h2(knee, ankle); L.h3(ankle, toe);
      const step = (f + n * 3) * 0.9, walk = num(p.walk, f, 0);
      const limb = (b1: typeof L.m1, b2: typeof L.m1, b3: typeof L.m1, root0: THREE.Vector3, k: P3, tip: P3, phase: number) => {
        const lift = walk * Math.max(0, Math.sin(step + phase)) * 0.09, slide = walk * Math.cos(step + phase) * 0.09;
        const kn = V(k[0] + grip * 0.05, k[1] - grip * 0.06 + lift, k[2] + slide), tp = V(tip[0] + grip * 0.05, tip[1] - grip * 0.03 + lift + jump * 0.14, tip[2] + slide);
        b1(root0, kn); b2(kn, tp); b3(tp, tp.clone().add(V(0.06, -0.012, 0.075)));
      };
      limb(L.m1, L.m2, L.m3, V(0.15, 0.22, 0.04), [0.4, 0.32, 0.06], [0.47, 0.03, 0.1], n * Math.PI);
      limb(L.f1, L.f2, L.f3, V(0.13, 0.22, 0.24), [0.31, 0.31, 0.44], [0.36, 0.03, 0.55], (n + 1) * Math.PI);
    });
  };
  update(0);
  return { object: root, update };
};
