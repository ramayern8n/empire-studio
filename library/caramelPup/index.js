// projects/funny-tiny-puppy/puppy.ts
import * as T3 from "three";

// projects/funny-serious-cat/coat.ts
import * as T from "three";

// src/engine/core/rng.ts
var rng = (seed) => {
  let s = seed | 0;
  return () => {
    s = s + 1831565813 | 0;
    let t = Math.imul(s ^ s >>> 15, 1 | s);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
};

// projects/funny-serious-cat/coat.ts
var V = T.Vector3;
function mount(parent, x = 0, y = 0, z = 0) {
  const g = new T.Group();
  g.position.set(x, y, z);
  parent.add(g);
  return g;
}
function mesh(parent, geo, mat) {
  const m = new T.Mesh(geo, mat);
  m.receiveShadow = m.castShadow = true;
  parent.add(m);
  return m;
}
function oval(parent, paint, x, y, z, a, b = a, c = a) {
  const m = mesh(parent, new T.SphereGeometry(1, 40, 28), typeof paint === "string" ? new T.MeshStandardMaterial({ color: paint, roughness: 0.72 }) : paint);
  m.position.set(x, y, z);
  m.scale.set(a, b, c);
  return m;
}
function line(parent, col, r, points) {
  const curve = new T.CatmullRomCurve3(points.map(([x, y, z]) => new V(x, y, z)));
  const m = mesh(parent, new T.TubeGeometry(curve, 24, r, 7, false), new T.MeshStandardMaterial({ color: col }));
  m.castShadow = false;
  return m;
}
var C = T.Color;
var silver = new C("#a39890");
var warm = new C("#dca36a");
var ink = new C("#42383b");
var ivory = new C("#fff1d9");
var sand = new C("#d9bc98");
var smooth = (a, b, x) => T.MathUtils.smoothstep(x, a, b);
var { abs, sin, cos, exp } = Math;
var cream = () => ivory.clone();
function plush(parent, origin, size, paint, count = 0, length = 0.024, sculpt = (x, y, z) => new V(x, y, z)) {
  const g = mount(parent, origin[0], origin[1], origin[2]);
  const radii = new V(size[0], size[1], size[2]);
  const resolution = count > 18e3 ? 192 : count > 3e3 ? 96 : 52;
  const geo = new T.SphereGeometry(1, resolution, resolution * 0.65);
  const pos = geo.getAttribute("position"), colors = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const pt = sculpt(x, y, z).multiply(radii);
    pos.setXYZ(i, pt.x, pt.y, pt.z);
    colors.push(...paint(x, y, z).toArray());
  }
  geo.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  const mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: 1 });
  mesh(g, geo, mat);
  if (!count) return g;
  const r = rng(600 + count), p = [], n = [], c = [];
  for (let i = 0; i < count; i++) {
    const y = r() * 2 - 1, a = r() * 6.283185, h = Math.sqrt(1 - y * y), x = h * cos(a), z = h * sin(a);
    const normal = new V(x, y, z).divide(radii).normalize();
    const pt = sculpt(x, y, z).multiply(radii);
    const dir = new V(x * 0.66 + r() * 0.3 - 0.15, -0.8 + 0.99 * y, -0.67 + 0.33 * r()).projectOnPlane(normal).normalize();
    const width = new V().crossVectors(normal, dir).multiplyScalar(length * (0.107 + 0.097 * r()));
    const d = length * (0.5 + 0.85 * r());
    const end = pt.clone().addScaledVector(normal, d * 0.55).addScaledVector(dir, d);
    pt.addScaledVector(normal, -2e-3);
    const tint = paint(x, y, z).multiplyScalar(0.72 + 0.56 * r());
    p.push(...pt.clone().sub(width).toArray(), ...pt.add(width).toArray(), ...end.toArray());
    for (let j = 0; j < 3; j++) {
      n.push(normal.x, normal.y, normal.z);
      c.push(tint.r, tint.g, tint.b);
    }
  }
  const hair = new T.BufferGeometry();
  for (const [key, values] of Object.entries({ position: p, normal: n, color: c })) hair.setAttribute(key, new T.Float32BufferAttribute(values, 3));
  const thread = mat.clone();
  thread.side = T.DoubleSide;
  thread.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <normal_fragment_begin>",
      T.ShaderChunk.normal_fragment_begin.replace("normal *= faceDirection;", "")
    );
  };
  mesh(g, hair, thread).castShadow = false;
  return g;
}

// projects/funny-tiny-puppy/puppy-face.ts
import * as T2 from "three";
var { abs: abs2, sin: sin2, cos: cos2, hypot, PI } = Math;
var C2 = T2.Color;
var honey = (x, y, z) => new C2("#c26927").lerp(new C2("#f7b457"), 0.29 + 0.24 * y + 0.21 * z + 0.035 * sin2(19 * x + 7 * y));
var cocoa = (x, y, z) => new C2("#7c371d").lerp(new C2("#bc602a"), 0.32 + 0.25 * y + 0.13 * z + 0.054 * sin2(24 * x + 4 * y));
function mask(x, y, z) {
  const w = 0.013 * sin2(27 * y + 8 * x) + 6e-3 * cos2(42 * x + 9 * z);
  const side = abs2(x), front = smooth(0.3, 0.8, z);
  const bridge = (1 - smooth(0.058, 0.15, side + 0.16 * y + w)) * (1 - smooth(0.25, 0.64, y));
  const chin = 1 - smooth(-0.47, -0.29, y + 0.23 * side + w);
  const brow = 1 - smooth(0.08, 0.2, hypot(side - 0.447, (y - 0.309) * 1.41));
  const socket = 1 - smooth(0.22, 0.35, hypot(side - 0.445, y + 0.059));
  return honey(x, y, z).lerp(new C2("#86401e"), front * socket * 0.75).lerp(new C2("#ffe2a4"), front * brow * 0.94).lerp(cream(x, y, z), front * Math.max(chin, bridge * 0.92));
}
function ear(head, s) {
  const fold = mount(head, s * 0.595, 0.352, -0.046);
  plush(
    fold,
    [s * 0.225, -0.377, 0],
    [0.26, 0.575, 0.364],
    cocoa,
    9200,
    0.028,
    (x, y, z) => new V(x * (1 + 0.19 * y) + s * (0.39 - 0.68 * y * y - 0.14 * y + 0.13 * z), y, z * (1 - 0.18 * y) + 0.14 * y * y)
  );
  return fold;
}
function eye(head, s) {
  const socket = mount(head, s * 0.365, -4e-3, 0.586);
  socket.rotation.y = s * 0.285;
  socket.scale.setScalar(0.91);
  const eye2 = mount(socket);
  oval(eye2, "#341b15", 0, 0, 0, 0.204, 0.221, 0.107);
  const ball = mount(eye2, 0, 0, 0.015);
  const geo = new T2.SphereGeometry(1, 88, 64);
  geo.rotateX(PI / 2);
  const pos = geo.getAttribute("position"), colors = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), a = Math.atan2(y, x), r = hypot(x, y);
    const iris = new C2("#301715").lerp(new C2("#cd7030"), smooth(-0.06, 1, -y));
    iris.multiplyScalar(0.89 + 0.105 * sin2(71 * a) + 0.084 * cos2(46 * a));
    iris.lerp(new C2("#1f1419"), smooth(0.84, 0.995, r));
    iris.lerp(new C2("#100f17"), 1 - smooth(0.701, 0.763, r));
    colors.push(...iris.toArray());
  }
  geo.setAttribute("color", new T2.Float32BufferAttribute(colors, 3));
  const globe = mesh(ball, geo, new T2.MeshStandardMaterial({ vertexColors: true, roughness: 0.27 }));
  globe.scale.set(0.192, 0.206, 0.122);
  const light = new T2.MeshBasicMaterial({ color: "#fffcf1", toneMapped: false });
  oval(ball, light, -0.058, 0.073, 0.109, 0.043, 0.048, 0.018).castShadow = false;
  oval(ball, light, 0.055, -0.052, 0.113, 0.018).castShadow = false;
  const lash = line(socket, "#422218", 0.017, [[-0.162, 0, 0.063], [0, -0.052, 0.101], [0.162, 0, 0.063]]);
  const arch = mount(socket, 0, 0.248, -0.066);
  const brow = oval(arch, "#834121", 0, 0, 0, 0.113, 0.029, 0.035);
  brow.castShadow = false;
  return (x, y, blink, lift) => {
    eye2.scale.y = Math.max(0.01, 1 - blink);
    eye2.visible = blink < 0.93;
    lash.visible = !eye2.visible;
    ball.rotation.set(-y * 0.24, x * 0.26 - s * 0.18, 0);
    ball.position.set(x * 0.019, y * 0.018, 0.015);
    arch.rotation.z = s * (-0.17 + lift * 0.32);
    arch.position.y = 0.261 + 0.056 * lift;
    arch.position.z = 0.018 - 0.035 * lift;
  };
}
function puppyFace(parent) {
  const head = mount(parent, 0, 1.68, 0.53);
  plush(
    head,
    [0, 0, 0],
    [0.819, 0.759, 0.702],
    mask,
    38e3,
    0.023,
    (x, y, z) => new V(x * (1 - 0.068 * y + 0.04 * Math.exp(-((y + 0.23) ** 2) / 0.059)), y, z)
  );
  const ears = [ear(head, -1), ear(head, 1)], eyes = [eye(head, -1), eye(head, 1)];
  const mouth = mount(head, 0, -0.345, 0.745);
  const throat = oval(mouth, "#39141c", 0, -0.036, 0.052, 0.205, 0.136, 0.122);
  const jaw = plush(mouth, [0, -0.101, -0.073], [0.235, 0.124, 0.179], cream, 2200, 0.016);
  const inner = oval(mouth, "#c65c6b", 0, -0.112, 0.102, 0.108, 0.044, 0.046);
  const tongue = mount(mouth, 0, -0.062, 0.152);
  oval(tongue, "#f8808d", 0, -0.025, 0, 0.103, 0.115, 0.058);
  line(tongue, "#d1586f", 5e-3, [[0, 0.029, 0.052], [0, -0.025, 0.058], [0, -0.074, 0.053]]);
  const smile = mount(head);
  for (const s of [-1, 1]) {
    plush(head, [0.135 * s, -0.231, 0.654], [0.233, 0.171, 0.241], cream, 4300, 0.018);
    line(smile, "#502826", 0.012, [[0, -0.305, 0.863], [s * 0.059, -0.347, 0.867], [s * 0.14, -0.361, 0.849], [s * 0.217, -0.331, 0.837], [s * 0.25, -0.305, 0.834]]);
    for (const [x, y, z] of [[0.212, -0.248, 0.882], [0.243, -0.276, 0.858], [0.18, -0.292, 0.874]])
      oval(head, "#9a6444", s * x, y, z, 0.01);
  }
  line(head, "#3d231e", 0.011, [[0, -0.202, 0.877], [0, -0.306, 0.863]]);
  const nose = oval(head, new T2.MeshStandardMaterial({ color: "#261819", roughness: 0.4 }), 0, -0.152, 0.872, 0.166, 0.118, 0.115);
  const pos = nose.geometry.getAttribute("position");
  for (let i = 0; i < pos.count; i++) pos.setX(i, pos.getX(i) * (0.94 + 0.4 * pos.getY(i)));
  nose.geometry.computeVertexNormals();
  for (const s of [-1, 1]) oval(head, "#100c10", s * 0.076, -0.154, 0.97, 0.037, 0.022, 0.014).rotation.z = s * 0.31;
  function pose(p) {
    const { yaw = 0, pitch = 0, tilt = 0, lookX = 0, lookY = 0, blink = 0, brow = 0, open = 0, ears: spread = 0 } = p;
    head.rotation.set(pitch, yaw, tilt, "YXZ");
    eyes.forEach((e, i) => e(lookX, lookY, blink, brow * (i ? 1 : -0.4)));
    ears.forEach((e, i) => {
      e.rotation.z = (2 * i - 1) * (0.03 + 0.4 * spread) - 0.57 * tilt;
      e.rotation.x = -0.11 - 0.31 * spread - 0.6 * pitch;
    });
    mouth.position.y = -0.311 - 0.103 * open;
    throat.visible = open > 0.035;
    inner.visible = open > 0.79;
    smile.visible = open < 0.38;
    throat.scale.x = 0.16 + 0.039 * open;
    throat.scale.y = 0.045 + 0.122 * open;
    jaw.position.y = -0.042 - 0.077 * open;
    tongue.visible = (p.tongue ?? 0) > 0.01;
    tongue.scale.y = p.tongue ?? 0;
  }
  return { head, pose };
}

// projects/funny-tiny-puppy/puppy.ts
var bib = (x, y, z) => honey(x, y, z).lerp(cream(x, y, z), smooth(0.44, 0.74, z - 0.28 * y - 0.36 * Math.abs(x)));
var sock = (x, y, z) => honey(x, y, z).lerp(cream(x, y, z), 1 - smooth(-0.81, -0.38, y));
function paw(parent) {
  const foot = mount(parent);
  plush(foot, [0, 0, 0], [0.165, 0.136, 0.178], cream, 1049, 0.014);
  oval(foot, "#733833", 0, -0.125, -6e-3, 0.086, 0.017, 0.076);
  for (let i = -1; i <= 1; i++) {
    const z = 0.133 - 0.025 * Math.abs(i);
    plush(foot, [0.092 * i, -0.024, z], [0.083, 0.103, 0.098], cream, 417, 0.014);
    oval(foot, "#bb6960", 0.092 * i, -0.11, z, 0.042, 0.016, 0.043);
  }
  return foot;
}
function collar(parent) {
  const teal = new T3.MeshStandardMaterial({ color: "#069d9c" });
  const gold = new T3.MeshStandardMaterial({ color: "#ffbc36", metalness: 0.49, roughness: 0.32 });
  const strap = mesh(parent, new T3.CylinderGeometry(0.507, 0.479, 0.158, 56), teal);
  for (const y of [-0.061, 0.061]) {
    const trim = mesh(strap, new T3.TorusGeometry(0.495 + y * 0.17, 0.013, 10, 54), new T3.MeshStandardMaterial({ color: "#45d8c1" }));
    trim.rotation.x = Math.PI / 2;
    trim.position.y = y;
  }
  const pendant = mount(strap, 0, -0.08, 0.51);
  mesh(pendant, new T3.TorusGeometry(0.045, 0.012, 8, 32), gold);
  oval(pendant, gold, 0, -0.131, 0.015, 0.107, 0.107, 0.023);
  const print = "#82431f";
  oval(pendant, print, 0, -0.148, 0.038, 0.043, 0.032, 5e-3);
  for (const s of [-1, 0, 1]) oval(pendant, print, 0.042 * s, -0.088 - 0.016 * Math.abs(s), 0.038, 0.015, 0.019, 4e-3);
  return { strap, pendant };
}
function tail(parent) {
  const wag = mount(parent);
  const path = new T3.CatmullRomCurve3([[0, 0, 0], [0.07, 0.18, -0.39], [0.14, 0.515, -0.57], [0.205, 0.796, -0.49], [0.23, 0.85, -0.32]].map((p) => new V(...p)));
  const geo = new T3.TubeGeometry(path, 76, 0.115, 24);
  const pos = geo.getAttribute("position"), uv = geo.getAttribute("uv"), colors = [];
  for (let i = 0; i < pos.count; i++) {
    const t = uv.getX(i), v = path.getPointAt(t);
    const pt = new V().fromBufferAttribute(pos, i).lerp(v, 0.48 * t);
    pos.setXYZ(i, pt.x, pt.y, pt.z);
    colors.push(...honey(0.1, t, 0.3).lerp(cream(0, 0, 0), smooth(0.68, 0.76, t)).toArray());
  }
  geo.setAttribute("color", new T3.Float32BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  mesh(wag, geo, new T3.MeshStandardMaterial({ vertexColors: true, roughness: 0.94 }));
  plush(wag, path.getPoint(1).toArray(), [0.061, 0.061, 0.061], cream, 152, 0.013);
  return wag;
}
function foreleg(parent, s) {
  const foot = paw(parent);
  const upper = plush(parent, [0, 0, 0], [0.148, 1, 0.157], honey, 0);
  const lower = plush(parent, [0, 0, 0], [0.127, 1, 0.134], sock, 0);
  const joint = plush(parent, [0, 0, 0], [0.137, 0.155, 0.137], honey, 780, 0.016);
  function span(part, a, b) {
    const d = a.clone().sub(b);
    part.position.lerpVectors(a, b, 0.5);
    part.scale.y = d.length() * 0.5 + 0.102;
    part.quaternion.setFromUnitVectors(new V(0, 1, 0), d.normalize());
  }
  return (pt, angle, shift) => {
    const shoulder = new V(0.275 * s, 0.846 + shift, 0.324), wrist = new V(...pt);
    const axis = wrist.clone().sub(shoulder);
    const bend = Math.sqrt(Math.max(0, 0.365 ** 2 - axis.lengthSq() * 0.25));
    const elbow = shoulder.clone().lerp(wrist, 0.5).addScaledVector(new V(s * 0.21, 0, -1).projectOnPlane(axis).normalize(), bend);
    joint.position.copy(elbow);
    span(upper, shoulder, elbow);
    span(lower, elbow, wrist);
    foot.position.copy(wrist);
    foot.rotation.x = -angle;
  };
}
function puppy(parent) {
  const root = mount(parent), body = mount(root);
  root.scale.setScalar(0.39);
  const belly = plush(body, [0, 0.758, -0.152], [0.468, 0.493, 0.883], bib, 13800, 0.026);
  const chest = plush(body, [0, 0.935, 0.343], [0.435, 0.535, 0.452], bib, 6100, 0.023);
  const { strap, pendant } = collar(body);
  const face = puppyFace(body), wag = tail(body);
  const back = [-1, 1].map((s) => {
    const hip = plush(body, [s * 0.295, 0.546, -0.613], [0.232, 0.354, 0.316], honey, 3100, 0.022);
    const hock = plush(body, [s * 0.301, 0.346, -0.684], [0.144, 0.245, 0.156], sock, 1300, 0.017);
    const foot = paw(body);
    return (sit, step) => {
      hip.position.set(s * (0.295 + 0.108 * sit), 0.546 - 0.226 * sit, -0.613 + 0.253 * sit);
      hip.rotation.x = -0.25 + 1.62 * sit;
      hock.position.set(0.301 * s + 0.139 * s * sit, 0.346 - 0.153 * sit, -0.684 + 0.48 * sit + step * 0.48);
      hock.rotation.x = -1.25 * sit - 1.5 * step;
      foot.position.set(0.301 * s + 0.163 * s * sit, 0.142 + Math.max(0, -s * step) * 0.29, -0.636 + 0.627 * sit + step);
      foot.rotation.y = s * (0.07 + 0.48 * sit);
    };
  });
  const front = [foreleg(body, -1), foreleg(body, 1)];
  function pose(p = {}) {
    const { sit = 0, tail: tail2 = 0, step = 0 } = p, dy = 0.083 * sit;
    belly.position.set(0, 0.758 - 0.06 * sit, -0.152 + 0.096 * sit);
    belly.rotation.x = -0.68 * sit;
    chest.position.y = 0.935 + dy;
    face.head.position.set(0, 1.771 + dy, 0.53 - 0.101 * sit);
    face.pose(p);
    strap.position.set(0, 1.013 + dy, 0.357 - 0.018 * sit);
    strap.rotation.x = 0.134;
    pendant.rotation.z = -0.08 * tail2;
    wag.position.set(0, 0.832 - 0.381 * sit, -0.866 + 0.174 * sit);
    wag.rotation.set(-0.61 * sit, tail2 * 0.98, tail2 * 0.43, "YXZ");
    back.forEach((f, i) => f(sit, i ? -step : step));
    front[0](p.right ?? [-0.272, 0.142 + Math.max(0, -step) * 0.55, 0.436 - step], 0, dy);
    front[1](p.left ?? [0.272, 0.142 + Math.max(0, step) * 0.55, 0.436 + step], p.pad ?? 0, dy);
  }
  pose();
  return { root, pose, head: face.head };
}
var puppyPoses = [
  { lookY: 0.46 },
  { yaw: 0.06, tilt: 0.26, brow: 0.75, step: 0.115 },
  {},
  { tail: 0.47 },
  { left: [0.273, 0.599, 1.02], pad: 0.86, tilt: -0.1, lookY: 0.78 },
  { sit: 1, open: 0.64, tongue: 1, tail: -0.89, lookY: 0.65 },
  { lookY: 0.41, tilt: -0.29, brow: 0.9, ears: 0.2 },
  { open: 1, pitch: -0.18, ears: 0.62, brow: 0.8 },
  { open: 0.58, tongue: 1, blink: 1, tilt: 0.09 }
];
export {
  puppy,
  puppyPoses
};
