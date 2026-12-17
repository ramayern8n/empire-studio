// library/miniBrian/model.ts
import * as T from "three";

// library/miniBrian/brian.json
var brian_default = {
  skin: "#ffa966",
  hair: {
    style: "backwardsCap",
    color: "#85482a",
    hat: "#521179",
    logo: {
      text: "ES",
      color: "#fcaa00",
      outline: "#764803"
    }
  },
  outfit: {
    torso: {
      kind: "varsity",
      color: "#521179",
      strip: "#fff7ec",
      trim: "#fdf4e8",
      buttons: "#fcaa00",
      ribbing: true,
      letters: {
        text: "ES",
        color: "#fcaa00",
        outline: "#764803"
      },
      backLetters: {
        text: "ES",
        color: "#fcaa00",
        outline: "#764803"
      }
    },
    sleeves: {
      color: "#521179",
      length: 0.8,
      cuff: "#fdf4e8"
    },
    legs: {
      color: "#343337",
      shoes: "#fbf3e6",
      shoeStripes: [
        "#521179",
        "#fcaa00"
      ]
    }
  },
  model: "detailed"
};

// src/engine/avatar/detailed/body.ts
import * as THREE3 from "three";

// src/engine/avatar/detailed/torsos.ts
import * as THREE2 from "three";

// src/engine/avatar/detailed/shapes.ts
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
var rblock = (w, h, d, r, seg = 5) => {
  const g = new RoundedBoxGeometry(w, h, d, seg, r);
  const pos = g.getAttribute("position"), uv = g.getAttribute("uv"), per = pos.count / 6;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) / w, y = pos.getY(i) / h, z = pos.getZ(i) / d, f = Math.floor(i / per);
    const [u, v] = f === 0 ? [-z, y] : f === 1 ? [z, y] : f === 2 ? [x, -z] : f === 3 ? [x, z] : f === 4 ? [x, y] : [-x, y];
    uv.setXY(i, u + 0.5, v + 0.5);
  }
  return g;
};
var seeded = (seed) => () => {
  seed = (seed * 16807 + 11) % 2147483647;
  return seed / 2147483647;
};
var cache = /* @__PURE__ */ new Map();
var canvasTex = (key, w, h, draw2) => {
  let t = cache.get(key);
  if (!t) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    draw2(c.getContext("2d"));
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    cache.set(key, t);
  }
  return t;
};
var initials = (text, color, outline) => canvasTex(`initials${text}${color}${outline}`, 256, 154, (g) => paintInitials(g, text, 128, 77, 112, color, outline));
var paintInitials = (g, text, cx, cy, h, color, outline) => {
  g.save();
  g.font = `bold ${Math.round(h)}px Georgia, "Times New Roman", "DejaVu Serif", "Liberation Serif", serif`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.lineJoin = "round";
  for (let i = 0; i < text.length; i++) {
    const k = i - (text.length - 1) / 2, x = cx + k * h * 0.68, y = cy + k * h * 0.22;
    g.strokeStyle = outline;
    g.lineWidth = h * 0.085;
    g.strokeText(text[i], x, y);
    g.fillStyle = color;
    g.fillText(text[i], x, y);
  }
  g.restore();
};
var grain = (g, w, h, strength = 0.05, cell = 2) => {
  const rnd = seeded(97);
  for (let y = 0; y < h; y += cell) for (let x = 0; x < w; x += cell) {
    const k = rnd() - 0.5;
    g.fillStyle = k > 0 ? `rgba(255,255,255,${(k * strength * 2).toFixed(3)})` : `rgba(0,0,0,${(-k * strength * 2.6).toFixed(3)})`;
    g.fillRect(x, y, cell, cell);
  }
};
var matte = (o = {}) => new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0, ...o });
var cloth = (color, key = "", w = 256, h = 256, paint2) => matte({ roughness: 0.9, map: canvasTex(`cloth${color}|${key}|${w}x${h}`, w, h, (g) => {
  g.fillStyle = color;
  g.fillRect(0, 0, w, h);
  paint2?.(g, w, h);
  grain(g, w, h);
}) });
var skinMat = (color) => matte({ color, roughness: 0.62, emissive: new THREE.Color(color), emissiveIntensity: 0.07 });
var shade = (color, l, s = 0) => "#" + new THREE.Color(color).offsetHSL(0, s, l).getHexString();
var mesh = (parent, geo, mat, p = [0, 0, 0], rot = [0, 0, 0], s = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p);
  m.rotation.set(...rot);
  m.scale.set(...s);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
};
var quad = (idx, a, b, c, d) => idx.push(a, b, c, b, d, c);
var ribbon = (points, normals, width, thick, steps = 64) => {
  const curve2 = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const ns = normals.map((n2) => new THREE.Vector3(...n2).normalize());
  const section = [[-0.5, 0.2, 0], [-0.38, 0.5, 0.06], [0.38, 0.5, 0.94], [0.5, 0.2, 1], [0.5, -0.5, 1], [-0.5, -0.5, 0], [-0.5, 0.2, 0]];
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, p = curve2.getPoint(t), T2 = curve2.getTangent(t);
    const k = curve2.getUtoTmapping(t, 0) * (ns.length - 1), a = Math.min(ns.length - 2, Math.floor(k));
    const N = ns[a].clone().lerp(ns[a + 1], k - a);
    N.addScaledVector(T2, -N.dot(T2)).normalize();
    const B = new THREE.Vector3().crossVectors(N, T2).normalize();
    for (const [x, y, v] of section) {
      const q = p.clone().addScaledVector(B, x * width).addScaledVector(N, y * thick);
      pos.push(q.x, q.y, q.z);
      uv.push(t, v);
    }
  }
  const n = section.length;
  for (let i = 0; i < steps; i++) for (let j = 0; j < n - 1; j++) {
    const a = i * n + j;
    quad(idx, a, a + n, a + 1, a + n + 1);
  }
  for (const [ring, flip] of [[0, false], [steps, true]])
    for (let j = 1; j < n - 2; j++) idx.push(ring * n, ring * n + (flip ? j + 1 : j), ring * n + (flip ? j : j + 1));
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  const flat = g.toNonIndexed();
  flat.computeVertexNormals();
  return flat;
};
var lock = (root, ctrl, tip, width, color, tone = 0, blunt = 0) => {
  const curve2 = new THREE.QuadraticBezierCurve3(new THREE.Vector3(...root), new THREE.Vector3(...ctrl), new THREE.Vector3(...tip));
  const R = 18, S2 = 14, pos = [], col = [], idx = [];
  const base = new THREE.Color(color).offsetHSL(0, 0, tone), c = new THREE.Color();
  for (let i = 0; i <= R; i++) {
    const t = i / R, p = curve2.getPoint(t), T2 = curve2.getTangent(t).normalize();
    const N = new THREE.Vector3(p.x, (p.y - 0.7) * 0.5, p.z).normalize();
    N.addScaledVector(T2, -N.dot(T2)).normalize();
    const B = new THREE.Vector3().crossVectors(T2, N).normalize();
    const w = width * (0.66 + 0.4 * Math.sin(Math.PI * Math.min(1, t * 1.35))) * Math.pow(Math.max(0, 1 - Math.pow(t, 2.4 + blunt)), 0.92 - blunt * 0.12);
    for (let j = 0; j <= S2; j++) {
      const a = j / S2 * Math.PI * 2, groove = 1 + 0.07 * Math.cos(a * 6);
      const q = p.clone().addScaledVector(B, Math.cos(a) * w * groove).addScaledVector(N, Math.sin(a) * w * 0.66 * groove);
      pos.push(q.x, q.y, q.z);
      c.copy(base).offsetHSL(0, 0, -0.012 + 0.055 * t + 0.014 * Math.cos(a * 6));
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < R; i++) for (let j = 0; j < S2; j++) {
    const a = i * (S2 + 1) + j;
    idx.push(a, a + 1, a + S2 + 1, a + 1, a + S2 + 2, a + S2 + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

// src/engine/avatar/detailed/torsos.ts
var PX = 320;
var CREAM = "#e9e1cf";
var knit = (g, w, h, a = 0.05) => {
  g.fillStyle = `rgba(0,0,0,${a})`;
  for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 2, h);
  g.fillStyle = `rgba(255,255,255,${a * 0.8})`;
  for (let x = 3; x < w; x += 6) g.fillRect(x, 0, 1, h);
};
var twill = (g, w, h) => {
  g.strokeStyle = "rgba(0,0,0,0.07)";
  g.lineWidth = 1;
  for (let k = -h; k < w; k += 5) {
    g.beginPath();
    g.moveTo(k, h);
    g.lineTo(k + h, 0);
    g.stroke();
  }
};
var folds = (g, w, h, count, a) => {
  for (let i = 0; i < count; i++) {
    const x = w * ((i + 0.5 + (i % 2 ? 0.18 : -0.12)) / count), fw = w * 0.1;
    const gr = g.createLinearGradient(x - fw, 0, x + fw, 0);
    gr.addColorStop(0, "rgba(0,0,0,0)");
    gr.addColorStop(0.5, `rgba(0,0,0,${a})`);
    gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr;
    g.fillRect(x - fw, h * 0.12, fw * 2, h * 0.8);
  }
  const hem = g.createLinearGradient(0, h * 0.82, 0, h);
  hem.addColorStop(0, "rgba(0,0,0,0)");
  hem.addColorStop(1, `rgba(0,0,0,${a * 1.6})`);
  g.fillStyle = hem;
  g.fillRect(0, h * 0.82, w, h * 0.18);
};
var paint = (p, face, off = 0, full = 0) => (g, w, h) => {
  const H = full || h;
  if (p.kind === "stripes") {
    const n = p.bands ?? 7;
    g.fillStyle = p.color2;
    for (let i = 0; i < n; i++) g.fillRect(0, (i * 2 + 1) / (n * 2) * H - off, w, H / (n * 2));
    knit(g, w, h, 0.06);
    folds(g, w, h, face === "side" ? 2 : 4, 0.07);
  } else if (p.kind === "plaid") {
    const cell = 0.5 * PX, wide = 0.17 * PX, thin = 0.025 * PX;
    const y0 = ((cell * 0.35 - off) % cell + cell) % cell - cell;
    g.globalAlpha = 0.8;
    g.fillStyle = p.color2;
    for (let x = cell * 0.2; x < w; x += cell) g.fillRect(x, 0, wide, h);
    for (let y = y0; y < h; y += cell) g.fillRect(0, y, w, wide);
    g.globalAlpha = 0.55;
    g.fillStyle = shade(p.color, 0.3, -0.1);
    for (let x = cell * 0.2 + wide + cell * 0.11; x < w; x += cell) g.fillRect(x, 0, thin, h);
    for (let y = y0 + wide + cell * 0.11; y < h; y += cell) g.fillRect(0, y, w, thin);
    g.globalAlpha = 1;
    twill(g, w, h);
    folds(g, w, h, face === "side" ? 2 : 4, 0.08);
  } else if (p.kind === "bomber") {
    g.fillStyle = p.color2;
    g.fillRect(0, 0, w, h);
    g.fillStyle = p.color;
    g.beginPath();
    if (face === "front") {
      g.moveTo(0, 0);
      g.lineTo(w, 0);
      g.lineTo(w, 0.82 * h);
      g.lineTo(w * 0.625, 0.2 * h);
      g.lineTo(w * 0.375, 0.2 * h);
      g.lineTo(0, 0.82 * h);
    } else {
      const v = face === "back" ? 0.4 : 0.5;
      g.moveTo(0, 0);
      g.lineTo(w, 0);
      g.lineTo(w, v * h);
      g.lineTo(0, v * h);
    }
    g.closePath();
    g.fill();
    knit(g, w, h, 0.03);
    folds(g, w, h, face === "side" ? 2 : 4, 0.09);
    if (face === "front") {
      const tw = 0.2625 * w;
      g.fillStyle = p.strip;
      g.fillRect(w / 2 - tw / 2, 0.03 * h, tw, 0.97 * h);
      g.fillStyle = "rgba(0,0,0,0.12)";
      g.fillRect(w / 2 - tw / 2, 0.03 * h, tw, 0.05 * h);
      folds(g, w, h, 0, 0);
    }
  } else if (p.kind === "overshirt") {
    knit(g, w, h, 0.025);
    folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    if (face === "front") {
      const tw = 0.34 * w;
      g.fillStyle = p.strip;
      g.beginPath();
      g.moveTo(w / 2 - tw / 2, 0);
      g.lineTo(w / 2 + tw / 2, 0);
      g.lineTo(w / 2 + tw / 2, h);
      g.lineTo(w / 2 - tw / 2, h);
      g.closePath();
      g.fill();
      knit(g, w, h, 0.02);
      g.fillStyle = "rgba(0,0,0,0.1)";
      g.fillRect(w / 2 - tw / 2, 0, tw, 0.05 * h);
    }
    if (face === "back") {
      g.strokeStyle = "rgba(0,0,0,0.18)";
      g.lineWidth = 2.5;
      g.beginPath();
      g.moveTo(0, 0.17 * h);
      g.lineTo(w / 2, 0.27 * h);
      g.lineTo(w, 0.17 * h);
      g.stroke();
    }
  } else if (p.kind === "coat") {
    knit(g, w, h, 0.025);
    folds(g, w, h, face === "side" ? 2 : 4, 0.08);
    g.fillStyle = "rgba(0,0,0,0.3)";
    if (face === "front") g.fillRect(w / 2 - 1.5, 0, 3, h);
  } else {
    knit(g, w, h, 0.02);
    folds(g, w, h, face === "side" ? 2 : 4, 0.09);
  }
};
var creases = (g, w, ys, a = 0.16) => {
  g.strokeStyle = `rgba(0,0,0,${a})`;
  g.lineWidth = 3;
  g.lineCap = "round";
  ys.forEach((y, i) => {
    g.beginPath();
    g.moveTo(w * 0.04, y);
    g.quadraticCurveTo(w * 0.5, y + (i % 2 ? 7 : 11), w * 0.96, y);
    g.stroke();
  });
};
var ribMat = (color, key = "") => cloth(color, "rib" + key, 256, 64, (g, tw, th) => {
  knit(g, tw, th, 0.12);
});
var twillCloth = (color, key, w = 256, h = 256, paintOver) => cloth(color, "twill" + key, w, h, (g, tw, th) => {
  twill(g, tw, th);
  paintOver?.(g, tw, th);
});
var sleeveCloth = (def2, w, h, topY, torsoTop, torsoH, crease, sx = 1) => {
  const p = def2.outfit.torso, s = def2.outfit.sleeves ?? { color: p.color };
  if (p.kind === "bomber") {
    const lower = s.lower ?? p.color2, upper = s.color, wp2 = Math.round(w * PX), hp2 = Math.round(h * PX);
    const face = (f) => cloth(upper, `bsl${upper}${lower}${f}${sx}|${topY.toFixed(2)}|${h.toFixed(2)}|${crease}`, wp2, hp2, (g, tw, th) => {
      const px = (y) => (topY - y) * PX, at = (t) => px(3.34 + (2.96 - 3.34) * t);
      g.fillStyle = lower;
      g.fillRect(0, 0, tw, th);
      g.fillStyle = upper;
      g.beginPath();
      const t0 = f === "front" ? sx > 0 ? 0 : 1 : f === "back" ? sx > 0 ? 1 : 0 : f === "outer" ? 1 : 0, t1 = f === "outer" || f === "inner" ? t0 : 1 - t0;
      g.moveTo(0, 0);
      g.lineTo(tw, 0);
      g.lineTo(tw, at(t1));
      g.lineTo(0, at(t0));
      g.closePath();
      g.fill();
      knit(g, tw, th, 0.03);
      folds(g, tw, th, 2, 0.06);
      creases(g, tw, crease === "bottom" ? [th - 0.12 * PX, th - 0.2 * PX] : crease === "top" ? [0.1 * PX, 0.18 * PX] : []);
    });
    return [face(sx > 0 ? "outer" : "inner"), face(sx > 0 ? "inner" : "outer"), matte({ color: upper }), matte({ color: lower }), face("front"), face("back")];
  }
  const same = (p.kind === "stripes" || p.kind === "plaid") && s.color.toLowerCase() === p.color.toLowerCase();
  const off = (torsoTop - topY) * PX, wp = Math.round(w * PX), hp = Math.round(h * PX);
  const ys = crease === "bottom" ? [hp - 0.12 * PX, hp - 0.2 * PX, hp - 0.27 * PX] : crease === "top" ? [0.1 * PX, 0.18 * PX, 0.25 * PX] : [];
  return cloth(s.color, `sleeve${JSON.stringify(p)}${s.color}|${off.toFixed(1)}|${h.toFixed(2)}|${crease}`, wp, hp, (g, tw, th) => {
    if (same) paint(p, "side", off, torsoH * PX)(g, tw, th);
    else {
      if (p.kind === "plaid") twill(g, tw, th);
      else knit(g, tw, th, 0.025);
      folds(g, tw, th, 2, 0.06);
    }
    creases(g, tw, ys);
  });
};
var buildOtherTorso = (def2, f) => {
  const grp = new THREE2.Group(), p = def2.outfit.torso, color = p.color;
  const { hipY, top, w, d } = f, h = top - hipY, midY = hipY + h / 2, front = d / 2;
  const fabric = (face) => cloth(color, `${JSON.stringify(p)}|${face}`, Math.round((face === "side" ? d : w) * PX), Math.round(h * PX), paint(p, face));
  const topM = matte({ color });
  mesh(grp, rblock(w, h, d, 0.075), [fabric("side"), fabric("side"), topM, topM, fabric("front"), fabric("back")], [0, midY, 0]);
  const ribs = (c, key) => cloth(c, key, 256, 64, (g, tw, th) => knit(g, tw, th, 0.12));
  const hemBand = (c, hgt = 0.15, grow = 0.035) => mesh(grp, rblock(w + grow, hgt, d + grow, 0.045), ribs(c, "hem"), [0, hipY + hgt / 2, 0]);
  const crew = (c, rx = 0.53, rz = 0.4) => mesh(grp, new THREE2.TorusGeometry(1, 0.09, 10, 40), ribs(c, "crew"), [0, top + 0.01, 0], [Math.PI / 2, 0, 0], [rx, rz, 1]);
  const ball = (x, y, z, r, c) => mesh(grp, new THREE2.SphereGeometry(r, 14, 10), matte({ color: c, roughness: 0.4 }), [x, y, z], [0, 0, 0], [1, 1, 0.5]);
  const standCollar = (c) => {
    const path = [[-0.19, 3.7, front + 0.06], [-0.34, 3.86, front + 0.07], [-0.52, 3.975, 0.27], [-0.55, 3.99, -0.18], [-0.36, 3.985, -0.455], [0, 3.975, -0.5], [0.36, 3.985, -0.455], [0.56, 3.99, -0.18], [0.54, 3.975, 0.27], [0.37, 3.86, front + 0.07], [0.215, 3.7, front + 0.06]];
    const out = [[0, 0.15, 1], [-0.1, 0.45, 1], [-0.45, 1, 0.5], [-0.55, 1, -0.2], [-0.25, 0.8, -0.75], [0, 0.55, -1], [0.25, 0.8, -0.75], [0.55, 1, -0.2], [0.45, 1, 0.5], [0.1, 0.45, 1], [0, 0.15, 1]];
    mesh(grp, ribbon(path, out, 0.19, 0.08, 96), cloth(c, "collar", 128, 128, (g, tw, th) => twill(g, tw, th)));
  };
  if (p.kind === "plain") {
    hemBand(shade(color, -0.03));
    crew(shade(color, -0.04));
    mesh(grp, rblock(w + 5e-3, 0.012, d + 5e-3, 5e-3), matte({ color: shade(color, -0.12) }), [0, hipY + 0.17, 0]);
  } else if (p.kind === "stripes") {
    hemBand(color);
    crew(color);
    mesh(grp, rblock(w + 5e-3, 0.012, d + 5e-3, 5e-3), matte({ color: shade(color, -0.12) }), [0, hipY + 0.17, 0]);
  } else if (p.kind === "plaid") {
    const dark = shade(color, -0.07), z = front + 0.012;
    standCollar(shade(p.color2, 0.02));
    mesh(grp, rblock(0.2, h - 0.1, 0.03, 0.01), cloth(dark, "placket", 128, 256, (g, tw, th) => twill(g, tw, th)), [0, midY - 0.03, z]);
    for (let i = 0; i < 5; i++) ball(0, top - 0.3 - i * 0.29, z + 0.02, 0.034, CREAM);
    for (const s of [-1, 1]) {
      const px = s * 0.43, py = top - 0.68;
      mesh(grp, rblock(0.37, 0.4, 0.03, 0.01), cloth(color, `pocket${s}`, 128, 128, (g, tw, th) => {
        g.globalAlpha = 0.62;
        g.fillStyle = p.color2;
        g.fillRect(tw * 0.2, 0, tw * 0.35, th);
        g.fillRect(0, th * 0.45, tw, th * 0.3);
        g.globalAlpha = 1;
        twill(g, tw, th);
      }), [px, py, front + 0.016]);
      mesh(grp, rblock(0.39, 0.11, 0.036, 0.012), cloth(dark, `flap${s}`, 128, 64, (g, tw, th) => twill(g, tw, th)), [px, py + 0.155, front + 0.03]);
      ball(px, py + 0.12, front + 0.052, 0.024, CREAM);
    }
    mesh(grp, rblock(w + 0.03, 0.12, d + 0.03, 0.04), cloth(color, "tail", 256, 64, paint(p, "front")), [0, hipY + 0.06, 0]);
  } else if (p.kind === "bomber") {
    const black = p.color2, metal = matte({ color: p.trim ?? "#c8ccd2", roughness: 0.3, metalness: 0.7 }), z = front + 0.012;
    standCollar(black);
    for (const s of [-1, 1]) mesh(grp, rblock(0.055, h - 0.08, 0.04, 0.018), cloth(black, "tape", 64, 256, (g, tw, th) => knit(g, tw, th, 0.1)), [s * 0.2125, midY - 0.02, z]);
    mesh(grp, rblock(0.05, 0.14, 0.03, 0.012), metal, [0.2125, top - 0.24, z + 0.03]);
    const hemM = cloth(black, "bhem", 256, 64, (g, tw, th) => {
      knit(g, tw, th, 0.12);
      g.fillStyle = p.color;
      g.fillRect(0, th * 0.28, tw, th * 0.13);
      g.fillRect(0, th * 0.58, tw, th * 0.13);
    });
    for (const s of [-1, 1]) mesh(grp, rblock(0.6, 0.17, d + 0.04, 0.05), hemM, [s * 0.5, hipY + 0.085, 0]);
    mesh(grp, rblock(0.42, 0.17, d / 2 + 0.02, 0.05), hemM, [0, hipY + 0.085, -d / 4]);
  } else if (p.kind === "overshirt") {
    const dark = shade(color, -0.07), z = front + 0.012, btn = p.trim ?? shade(color, -0.25), open = 0.34 * w;
    for (const s of [-1, 1]) {
      const px = s * (open / 2 + (w - open) / 4 - 5e-3), pw = (w - open) / 2 + 0.01;
      mesh(grp, rblock(pw, h - 0.06, 0.03, 0.012), cloth(color, "ofront" + s, 128, 256, (g, tw, th) => {
        knit(g, tw, th, 0.025);
        g.fillStyle = "rgba(0,0,0,0.18)";
        g.fillRect(s > 0 ? 0 : tw - 3, 0, 3, th);
      }), [px, midY, z + 4e-3]);
      const cx = s * (open / 2 + (w - open) / 4), cy = top - 0.62;
      mesh(grp, rblock(0.3, 0.32, 0.026, 0.01), cloth(shade(color, -0.025), "opocket", 128, 128, (g, tw, th) => {
        knit(g, tw, th, 0.025);
        g.strokeStyle = "rgba(0,0,0,0.22)";
        g.lineWidth = 2;
        g.strokeRect(2, 2, tw - 4, th - 4);
      }), [cx, cy, z + 0.03]);
      mesh(grp, rblock(0.32, 0.11, 0.034, 0.012), cloth(dark, "oflap", 128, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [cx, cy + 0.11, z + 0.05]);
      ball(cx, cy + 0.1, z + 0.075, 0.024, btn);
      mesh(grp, rblock(0.3, 0.5, 0.04, 0.015), cloth(shade(color, 0.04), "olapel", 128, 256, (g, tw, th) => knit(g, tw, th, 0.03)), [s * (open / 2 + 0.06), top - 0.2, z + 0.04], [0, 0, -s * 0.42]);
    }
    standCollar(shade(color, 0.02));
    mesh(grp, rblock(w + 0.012, 0.1, d + 0.012, 0.03), cloth(p.strip, "otee", 256, 64, (g, tw, th) => knit(g, tw, th, 0.02)), [0, hipY + 0.05, 0]);
    mesh(grp, rblock(w + 0.03, 0.06, d + 0.03, 0.025), cloth(color, "ohem", 256, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [0, hipY + 0.13, 0]);
  } else if (p.kind === "baker") {
    const apron = p.apron, ad = shade(apron, -0.12), z = front + 0.012, btn = p.trim ?? shade(color, -0.22);
    standCollar(shade(color, -0.02));
    mesh(grp, rblock(w + 0.03, 0.12, d + 0.03, 0.04), cloth(color, "bskirt", 256, 64, (g, tw, th) => knit(g, tw, th, 0.02)), [0, hipY + 0.06, 0]);
    mesh(grp, rblock(0.5, h - 0.06, 0.024, 0.01), cloth(shade(color, 0.015), "flap", 128, 256, (g, tw, th) => {
      knit(g, tw, th, 0.02);
      g.fillStyle = "rgba(0,0,0,0.14)";
      g.fillRect(0, 0, 2, th);
    }), [0.08, midY, z + 4e-3]);
    for (const x of [-0.17, 0.17]) for (const y of [top - 0.14, top - 0.3]) ball(x, y, z + 0.034, 0.04, btn);
    const bibW = w * 0.5, skW = w * 0.84, bibTop = top - 0.4, waist = hipY + 0.55, bottom = hipY - 0.62;
    const fabricA = cloth(apron, "apron" + apron, 256, 256, (g, tw, th) => {
      knit(g, tw, th, 0.03);
      g.fillStyle = "rgba(255,255,255,0.35)";
      for (let i = 0; i < 70; i++) {
        const x = i * 97 % 251 / 251 * tw, y = i * 53 % 241 / 241 * th, r = 1 + i % 4 * 0.8;
        g.beginPath();
        g.arc(x, y, r, 0, Math.PI * 2);
        g.fill();
      }
    });
    const za = front + 0.034;
    mesh(grp, rblock(bibW, bibTop - waist + 0.04, 0.034, 0.012), fabricA, [0, (bibTop + waist) / 2, za]);
    mesh(grp, rblock(skW, waist - bottom, 0.034, 0.014), fabricA, [0, (waist + bottom) / 2, za]);
    mesh(grp, rblock(skW * 0.5, 0.26, 0.026, 0.01), cloth(ad, "apocket", 128, 64, (g, tw, th) => {
      knit(g, tw, th, 0.04);
      g.strokeStyle = "rgba(0,0,0,0.22)";
      g.lineWidth = 2;
      g.strokeRect(2, 2, tw - 4, th - 4);
    }), [0, hipY + 0.06, za + 0.028]);
    mesh(grp, rblock(skW + 0.01, 0.02, 0.038, 8e-3), matte({ color: ad }), [0, waist + 0, za + 4e-3]);
    const strapM = matte({ color: ad, roughness: 0.85 });
    for (const s of [-1, 1]) {
      mesh(grp, rblock(0.085, 0.42, 0.03, 0.01), strapM, [s * bibW * 0.4, top - 0.18, za + 4e-3]);
      mesh(grp, rblock(0.085, 0.03, d + 0.04, 0.01), strapM, [s * bibW * 0.4, top + 0.012, 0]);
      mesh(grp, rblock(0.085, top - waist, 0.03, 0.01), strapM, [s * bibW * 0.4, (top + waist) / 2, -front - 0.016]);
    }
    mesh(grp, rblock(w * 0.9, 0.085, d + 0.06, 0.03), strapM, [0, waist - 0.02, 0]);
    for (const s of [-1, 1]) mesh(grp, rblock(0.17, 0.07, 0.03, 0.012), strapM, [s * 0.12, waist - 0.03, -front - 0.05], [0, 0, s * 0.35]);
    mesh(grp, rblock(0.07, 0.08, 0.04, 0.015), strapM, [0, waist - 0.02, -front - 0.05]);
  } else if (p.kind === "coat") {
    const trim = p.trim, belt = shade(color, -0.12), z = front + 0.012;
    standCollar(shade(color, 0.03));
    for (const s of [-1, 1]) mesh(grp, rblock(0.36, 0.72, 0.04, 0.015), cloth(shade(color, 0.05), "lapel", 128, 256, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.27, top - 0.4, z + 0.012], [0, 0, -s * 0.32]);
    for (const x of [0.12, -0.12]) for (const y of [top - 0.82, top - 1.12]) ball(x, y, z + 0.034, 0.05, trim);
    const by = hipY + 0.62;
    mesh(grp, rblock(w + 0.045, 0.17, d + 0.045, 0.045), cloth(belt, "belt", 256, 64, (g, tw, th) => {
      g.fillStyle = "rgba(0,0,0,0.12)";
      g.fillRect(0, th * 0.5, tw, 2);
    }), [0, by, 0]);
    mesh(grp, rblock(0.22, 0.2, 0.04, 0.02), matte({ color: trim, roughness: 0.3, metalness: 0.45 }), [0, by, front + 0.045]);
    mesh(grp, rblock(0.11, 0.1, 0.045, 0.012), matte({ color: belt }), [0, by, front + 0.052]);
    for (const s of [-1, 1]) {
      mesh(grp, rblock(0.36, 0.1, 0.034, 0.012), cloth(shade(color, -0.05), "pflap", 128, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.5, hipY + 0.42, z + 0.01]);
      mesh(grp, rblock(0.34, 0.22, 0.026, 0.01), cloth(shade(color, -0.03), "pocket", 128, 128, (g, tw, th) => knit(g, tw, th, 0.03)), [s * 0.5, hipY + 0.28, z + 5e-3]);
    }
    mesh(grp, rblock(w + 0.07, 0.2, d + 0.07, 0.06), cloth(color, "skirt", 256, 64, (g, tw, th) => knit(g, tw, th, 0.03)), [0, hipY + 0.1, 0]);
  }
  return grp;
};

// src/engine/avatar/detailed/body.ts
var RIG = { hip: { x: 0.42, y: 2.35 }, shoulder: { x: 0.8, y: 3.72 }, head: 3.92, hand: [0.44, -1.76], armRoll: 7, legRoll: 2.8 };
var TOP = 3.93;
var TORSO_W = 1.6;
var TORSO_D = 0.86;
var HEM = 0.23;
var SHIRT = [-0.2, 0.235];
var ribbed = (trim, stripe, key, gap) => matte({ roughness: 0.85, map: canvasTex(`rib${trim}${stripe}${key}`, 512, 128, (g) => {
  g.fillStyle = trim;
  g.fillRect(0, 0, 512, 128);
  g.fillStyle = stripe;
  g.fillRect(0, 34, 512, 20);
  g.fillRect(0, 76, 512, 20);
  g.fillStyle = "rgba(0,0,0,0.06)";
  for (let x = 0; x < 512; x += 9) g.fillRect(x, 0, 3, 128);
  if (gap) {
    g.fillStyle = gap[2];
    g.fillRect(gap[0] * 512, 0, (gap[1] - gap[0]) * 512, 128);
  }
  grain(g, 512, 128, 0.03);
}) });
var buildDetailedTorso = (def2) => {
  if (def2.outfit.torso.kind !== "varsity") return buildOtherTorso(def2, { hipY: RIG.hip.y, top: TOP, w: TORSO_W, d: TORSO_D });
  const grp = new THREE3.Group();
  const p = def2.outfit.torso, color = p.color;
  const v = p.kind === "varsity" ? p : void 0;
  const trim = v?.trim ?? "#f4eee4", tee = v?.strip ?? color, gold = v?.buttons ?? "#f2b82e";
  const h = TOP - RIG.hip.y, midY = RIG.hip.y + h / 2;
  const jacket = cloth(color, "jacket", 512, 512);
  const back = v?.backLetters ? cloth(color, "back" + JSON.stringify(v.backLetters), 512, 512, (g) => {
    const l = v.backLetters;
    paintInitials(g, l.text, 260, 223, 200, l.outline ?? "#7a5210", l.outline ?? "#7a5210");
    paintInitials(g, l.text, 256, 214, 200, l.color, shade(l.color, -0.16));
  }) : jacket;
  mesh(grp, rblock(TORSO_W, h, TORSO_D, 0.075), [jacket, jacket, jacket, jacket, v ? cloth(tee, "tee") : jacket, back], [0, midY, 0]);
  if (!v) return grp;
  const front = TORSO_D / 2;
  const edge = matte({ color: shade(color, -0.045), roughness: 0.85 });
  const goldM = matte({ color: gold, roughness: 0.34, metalness: 0.42 });
  const trimM = cloth(trim, "trim");
  for (const [x0, x1] of [[-TORSO_W / 2 + 0.012, SHIRT[0]], [SHIRT[1], TORSO_W / 2 - 0.012]]) {
    const w = x1 - x0, ph = h - HEM - 0.03;
    mesh(grp, rblock(w, ph, 0.07, 0.025), jacket, [(x0 + x1) / 2, RIG.hip.y + HEM + ph / 2, front + 0.015]);
    const inner = x1 === SHIRT[0] ? x1 - 0.1 : x0 + 0.1;
    mesh(grp, rblock(0.012, ph - 0.04, 0.012, 5e-3), edge, [inner, RIG.hip.y + HEM + ph / 2, front + 0.052]);
  }
  const hw = TORSO_W + 0.045, gap = [0.5 + SHIRT[0] / hw, 0.5 + SHIRT[1] / hw, tee];
  const hemSide = ribbed(trim, color, "side"), hemTop = matte({ color: trim });
  mesh(grp, rblock(hw, HEM, TORSO_D + 0.045, 0.05), [hemSide, hemSide, hemTop, hemTop, ribbed(trim, color, "front" + tee, gap), hemSide], [0, RIG.hip.y + HEM / 2, 0]);
  for (const x of [SHIRT[0] - 0.05, SHIRT[1] + 0.05]) mesh(grp, rblock(0.1, HEM + 0.012, 0.05, 0.015), cloth(color, "placket"), [x, RIG.hip.y + HEM / 2, front + 0.032]);
  const snap = (x, y, r, z = front + 0.068) => mesh(grp, new THREE3.SphereGeometry(r, 18, 12), goldM, [x, y, z], [0, 0, 0], [1, 1, 0.55]);
  for (const y of [3.59, 3.27, 2.94, 2.64]) snap(SHIRT[0] - 0.055, y, 0.047);
  snap(SHIRT[0] - 0.055, RIG.hip.y + 0.12, 0.047, front + 0.072);
  for (const y of [RIG.hip.y + 0.155, RIG.hip.y + 0.07]) snap(SHIRT[1] + 0.05, y, 0.024, front + 0.07);
  for (const s of [-1, 1]) mesh(grp, rblock(0.098, 0.37, 0.045, 0.018), trimM, [s < 0 ? -0.465 : 0.535, 2.86, front + 0.062], [0, 0, s * 0.56]);
  if (v.letters) {
    const l = v.letters;
    for (const [dx, dy, z, color2, outline] of [[8e-3, -0.012, 0.055, l.outline ?? "#7a5210", l.outline ?? "#7a5210"], [0, 0, 0.068, l.color, shade(l.color, -0.15)]]) {
      const m = mesh(grp, new THREE3.PlaneGeometry(0.54, 0.54 * (154 / 256)), matte({ map: initials(l.text, color2, outline), transparent: true, roughness: 0.55, depthWrite: false }), [0.52 + dx, 3.43 + dy, front + z]);
      m.castShadow = false;
    }
  }
  const path = [[-0.19, 3.7, front + 0.06], [-0.34, 3.86, front + 0.07], [-0.52, 3.975, 0.27], [-0.55, 3.99, -0.18], [-0.36, 3.985, -0.455], [0, 3.975, -0.5], [0.36, 3.985, -0.455], [0.56, 3.99, -0.18], [0.54, 3.975, 0.27], [0.37, 3.86, front + 0.07], [0.215, 3.7, front + 0.06]];
  const out = [[0, 0.15, 1], [-0.1, 0.45, 1], [-0.45, 1, 0.5], [-0.55, 1, -0.2], [-0.25, 0.8, -0.75], [0, 0.55, -1], [0.25, 0.8, -0.75], [0.55, 1, -0.2], [0.45, 1, 0.5], [0.1, 0.45, 1], [0, 0.15, 1]];
  mesh(grp, ribbon(path, out, 0.19, 0.08, 96), ribbed(trim, color, "collar"));
  return grp;
};
var ELBOW = 2.99;
var buildDetailedArm = (def2, sx) => {
  const upper = new THREE3.Group(), fore = new THREE3.Group(), s = def2.outfit.sleeves ?? { color: def2.outfit.torso.color };
  const y = (world) => world - RIG.shoulder.y, f = (world) => world - ELBOW, skin = skinMat(def2.skin);
  const len = s.length ?? 1, handTop = 2.5;
  const sleeveTo = TOP - (TOP - handTop) * Math.min(1, len / 0.8);
  const fabric = cloth(s.color, "sleeve", 256, 512);
  const upTo = Math.max(sleeveTo, ELBOW - 0.07);
  const long = sleeveTo < ELBOW - 0.1;
  const fancy = def2.outfit.torso.kind !== "varsity";
  const tH = TOP - RIG.hip.y, foreTo = long ? sleeveTo + 0.2 : 2.35;
  const upFab = fancy ? sleeveCloth(def2, 0.82, TOP - upTo, TOP, TOP, tH, long ? "bottom" : "none", sx) : fabric;
  const foreFab = long ? fancy ? sleeveCloth(def2, 0.8, ELBOW + 0.06 - foreTo, ELBOW + 0.06, TOP, tH, "top", sx) : fabric : skin;
  mesh(upper, rblock(0.81, TOP - upTo, 0.84, 0.085), upFab, [0, y((TOP + upTo) / 2), 0]);
  mesh(fore, new THREE3.CylinderGeometry(0.384, 0.384, 0.77, 24), long ? fancy ? sleeveCloth(def2, 0.8, 0.77, ELBOW + 0.385, TOP, tH, "none", sx) : fabric : skin, [0, 0, 0], [0, 0, Math.PI / 2]);
  mesh(fore, rblock(0.795, ELBOW + 0.06 - foreTo, 0.825, 0.08), foreFab, [0, f((ELBOW + 0.06 + foreTo) / 2), 0]);
  if (fancy) {
    const dark = matte({ color: shade(s.color, -0.07), roughness: 0.9 });
    mesh(upper, rblock(0.83, 0.03, 0.86, 0.012), dark, [0, y(TOP - 0.2), 0]);
    const tp = def2.outfit.torso;
    if (tp.kind === "bomber") {
      const metal = matte({ color: tp.trim ?? "#c8ccd2", roughness: 0.3, metalness: 0.7 }), patch = cloth(tp.color2, "patch", 128, 128, (g, tw, th) => {
        g.strokeStyle = "rgba(255,255,255,0.1)";
        g.lineWidth = 2;
        g.strokeRect(6, 6, tw - 12, th - 12);
      });
      const py = y(TOP - 0.34);
      for (const z of [0.42, -0.42]) {
        mesh(upper, rblock(0.46, 0.27, 0.04, 0.02), patch, [0, py, z + Math.sign(z) * 0.014]);
        mesh(upper, new THREE3.SphereGeometry(0.05, 14, 10), metal, [0, py, z + Math.sign(z) * 0.04], [0, 0, 0], [1, 1, 0.5]);
      }
      mesh(upper, rblock(0.04, 0.27, 0.46, 0.02), patch, [sx * 0.419, py, 0]);
      mesh(upper, new THREE3.SphereGeometry(0.05, 14, 10), metal, [sx * 0.445, py, 0], [0, 0, 0], [0.5, 1, 1]);
    }
    if (!s.cuff) {
      if (long) mesh(fore, rblock(0.835, 0.14, 0.865, 0.045), ribMat(shade(s.color, -0.03), "sl"), [0, f(foreTo + 0.065), 0]);
      else mesh(upper, rblock(0.835, 0.1, 0.865, 0.04), ribMat(shade(s.color, -0.03), "ss"), [0, y(upTo + 0.045), 0]);
    }
  }
  if (s.cuff && long) {
    const side = ribbed(s.cuff, s.color, "cuff"), cap = matte({ color: s.cuff });
    mesh(fore, rblock(0.86, 0.33, 0.89, 0.07), [side, side, cap, cap, side, side], [0, f(sleeveTo + 0.14), 0]);
  }
  mesh(fore, rblock(0.74, 0.55, 0.76, 0.13), skin, [0, f(2.24), 0]);
  const thumb = mesh(fore, rblock(0.28, 0.29, 0.54, 0.12), skin, [-sx * 0.1, f(2.22), 0.52]);
  const finger = mesh(fore, rblock(0.26, 0.62, 0.28, 0.12), skin, [-sx * 0.15, f(1.76), 0.2]);
  thumb.visible = finger.visible = false;
  fore.position.y = y(ELBOW);
  upper.add(fore);
  return { upper, fore, thumb, finger };
};
var buildDetailedLeg = (def2, sx, knee) => {
  const grp = new THREE3.Group(), l = def2.outfit.legs, y = (world) => world - RIG.hip.y;
  const x = sx * 0.015, skin = skinMat(def2.skin);
  const bare = (l.length ?? 1) < 0.75;
  const seam = (g, w, h) => {
    g.fillStyle = "rgba(0,0,0,0.13)";
    g.fillRect(w * 0.5 - 1.5, 0, 3, h);
  };
  const piece = (key, h, ys) => {
    const front = twillCloth(l.color, `${key}f`, 256, 256, (g, w, hh) => creases(g, w, ys.map((v) => v * hh), 0.17));
    const side = twillCloth(l.color, `${key}s`, 256, 256, (g, w, hh) => {
      creases(g, w, ys.map((v) => v * hh), 0.17);
      seam(g, w, hh);
    });
    return [side, side, front, front, front, front];
  };
  const pants = def2.outfit.torso.kind === "varsity" ? cloth(l.color, "pants", 256, 256) : void 0;
  mesh(grp, rblock(0.76, 0.9, 0.78, 0.085), pants ?? piece("up", 0.9, [0.9, 0.85, 0.8]), [x, y(1.935), 0]);
  const shin = mesh(grp, rblock(0.775, 0.94, 0.8, 0.085), bare ? skin : pants ?? piece("lo", 0.94, [0.06, 0.11, 0.9, 0.95]), [x, y(1.02), 0]);
  if (knee) {
    knee.position.set(x, y(1.49), 0);
    grp.add(knee);
    knee.attach(shin);
    mesh(
      knee,
      new THREE3.CylinderGeometry(0.38, 0.38, 0.75, 32),
      shin.material,
      [0, 0, 0],
      [0, 0, Math.PI / 2]
    );
  }
  if (!pants) {
    const hemMat = ribMat(shade(l.color, 0.03), "leg");
    if (bare) mesh(grp, rblock(0.79, 0.11, 0.81, 0.04), hemMat, [x, y(1.53), 0]);
    else mesh(grp, rblock(0.815, 0.15, 0.84, 0.05), hemMat, [x, y(0.8), 0]);
  }
  if (l.cargo) {
    const pk = twillCloth(shade(l.color, -0.02), "cargo", 128, 128, (g, w, hh) => {
      g.strokeStyle = "rgba(0,0,0,0.2)";
      g.lineWidth = 2;
      g.strokeRect(3, 3, w - 6, hh - 6);
    });
    const flap = twillCloth(shade(l.color, -0.06), "cflap", 128, 64);
    mesh(grp, rblock(0.075, 0.5, 0.44, 0.025), pk, [x + sx * 0.405, y(1.85), 0.02]);
    mesh(grp, rblock(0.085, 0.14, 0.46, 0.025), flap, [x + sx * 0.405, y(2.1), 0.02]);
    mesh(grp, new THREE3.SphereGeometry(0.03, 10, 8), matte({ color: shade(l.color, -0.2) }), [x + sx * 0.455, y(2.06), 0.02], [0, 0, 0], [0.5, 1, 1]);
    mesh(grp, rblock(0.36, 0.3, 0.04, 0.015), pk, [x, y(2.2), -0.4]);
    mesh(grp, rblock(0.38, 0.1, 0.05, 0.015), flap, [x, y(2.32), -0.405]);
  }
  return grp;
};
var buildDetailedShoe = (def2, sx) => {
  const grp = new THREE3.Group(), l = def2.outfit.legs, color = l.shoes ?? "#2a2630";
  const stripes = l.shoeStripes ?? [];
  const upper = matte({ color, roughness: 0.55 }), sole = matte({ color: l.sole ?? shade(color, -0.035), roughness: 0.65 }), inner = matte({ color: shade(color, -0.025), roughness: 0.6 });
  mesh(grp, rblock(0.905, 0.21, 1.16, 0.055), sole, [0, 0.105, 0.12]);
  mesh(grp, rblock(0.912, 0.016, 1.165, 6e-3), matte({ color: shade(color, -0.17) }), [0, 0.2, 0.12]);
  mesh(grp, rblock(0.89, 0.38, 1.14, 0.12), upper, [0, 0.355, 0.12]);
  mesh(grp, rblock(0.82, 0.26, 0.86, 0.1), inner, [0, 0.56, -5e-3]);
  mesh(grp, rblock(0.58, 0.13, 0.46, 0.055), upper, [0, 0.565, 0.36], [0.16, 0, 0]);
  mesh(grp, rblock(0.6, 0.016, 0.016, 7e-3), matte({ color: shade(color, -0.16) }), [0, 0.52, 0.59]);
  if (def2.outfit.torso.kind !== "varsity") {
    const lace = matte({ color: shade(color, color === "#ffffff" ? -0.1 : 0.12), roughness: 0.7 });
    for (const [z, yy] of [[0.2, 0.635], [0.31, 0.62], [0.42, 0.603]]) mesh(grp, rblock(0.5, 0.026, 0.034, 0.012), lace, [0, yy, z], [0.16, 0, 0]);
    mesh(grp, rblock(0.9, 0.3, 0.36, 0.1), matte({ color: shade(color, -0.045), roughness: 0.6 }), [0, 0.33, 0.52]);
  }
  if (stripes[0]) {
    const s = new THREE3.Shape([new THREE3.Vector2(-0.12, 0), new THREE3.Vector2(0.05, 0), new THREE3.Vector2(0.2, 0.28), new THREE3.Vector2(0.03, 0.28)]);
    const g = new THREE3.ExtrudeGeometry(s, { depth: 0.026, bevelEnabled: false });
    g.rotateY(-Math.PI / 2);
    g.translate(0.013, 0, 0);
    for (const side of [-1, 1]) mesh(grp, g, matte({ color: stripes[0], roughness: 0.6 }), [side * 0.45, 0.22, 0.18]);
  }
  if (stripes[1]) mesh(grp, rblock(0.075, 0.2, 0.25, 0.025), matte({ color: stripes[1], roughness: 0.38, metalness: 0.35 }), [sx * 0.445, 0.4, -0.32]);
  return grp;
};

// src/engine/avatar/detailed/cap.ts
import * as THREE4 from "three";
var C = { y: 0.97, h: 0.79, a: 0.815, b: 0.745, z: -0.035, n: 2.7 };
var sq = (v) => Math.sign(v) * Math.pow(Math.abs(v), 2 / C.n);
var crownPoint = (phi, t, out = 0) => {
  const th = t * Math.PI / 2, r = Math.pow(Math.max(0, Math.cos(th)), 0.62), h = Math.pow(Math.sin(th), 0.88);
  return new THREE4.Vector3(sq(Math.sin(phi)) * (C.a + out) * r, C.y + h * (C.h + out), C.z + sq(Math.cos(phi)) * (C.b + out) * r);
};
var crownAt = (x, y, side, out = 0) => {
  const h = Math.min(0.999, Math.max(0, (y - C.y) / (C.h + out))), th = Math.asin(Math.pow(h, 1 / 0.88)), r = Math.pow(Math.cos(th), 0.62);
  const s = Math.min(1, Math.pow(Math.abs(x) / ((C.a + out) * r), C.n / 2));
  return [x, y, C.z + side * Math.pow(Math.sqrt(1 - s * s), 2 / C.n) * (C.b + out) * r];
};
var ARCH = { w: 0.325, h: 0.4 };
var surface = (cols, rows, at, keep) => {
  const pos = [], uv = [], idx = [], pts = [];
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) {
    const p = at(i / cols, j / rows);
    pts.push(p);
    pos.push(p.x, p.y, p.z);
    uv.push(i / cols, j / rows);
  }
  const row = cols + 1;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const a = j * row + i;
    if (keep) {
      const mid = pts[a].clone().add(pts[a + 1]).add(pts[a + row]).add(pts[a + row + 1]).multiplyScalar(0.25);
      if (!keep(mid)) continue;
    }
    idx.push(a, a + 1, a + row, a + 1, a + row + 1, a + row);
  }
  const g = new THREE4.BufferGeometry();
  g.setAttribute("position", new THREE4.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE4.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};
var logoPatch = (grp, opts, side, width, yMid) => {
  const logo = opts.logo, height = width * (154 / 256);
  for (const [out, dy, color, outline] of [[0.012, -0.012, logo.outline ?? "#7a5210", logo.outline ?? "#7a5210"], [0.022, 0, logo.color, shade(logo.color, -0.14)]]) {
    const g = surface(24, 16, (u, v) => new THREE4.Vector3(...crownAt(side * (u - 0.5) * width, yMid + dy + (v - 0.5) * height, side, out)));
    const m = mesh(grp, g, matte({ map: initials(logo.text, color, outline), transparent: true, roughness: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
    m.castShadow = false;
  }
};
var capParts = (grp, opts) => {
  const color = opts.hat ?? "#5a1d96";
  const fabric = cloth(color, "cap");
  fabric.side = THREE4.DoubleSide;
  const dark = matte({ color: shade(color, -0.07), roughness: 0.85 });
  const gold = matte(opts.logo ? { color: opts.logo.color, roughness: 0.36, metalness: 0.4 } : { color: shade(color, 0.07), roughness: 0.7 });
  const hole = (p) => p.z > 0 && (p.x / ARCH.w) ** 2 + ((p.y - C.y) / ARCH.h) ** 2 < 1;
  mesh(grp, surface(120, 44, (u, v) => crownPoint(u * Math.PI * 2 - Math.PI, v), (p) => !hole(p)), fabric);
  const seam = (pts, r, m) => mesh(grp, new THREE4.TubeGeometry(new THREE4.CatmullRomCurve3(pts), 48, r, 6), m);
  for (const phi of [0.74, 1.72, 2.62, -0.74, -1.72, -2.62]) seam(Array.from({ length: 12 }, (_, i) => crownPoint(phi, i / 11 * 0.985, 1e-3)), 75e-4, dark);
  seam(Array.from({ length: 6 }, (_, i) => crownPoint(0, 0.6 + i / 5 * 0.385, 1e-3)), 75e-4, dark);
  const edgePhi = Math.asin(Math.pow(ARCH.w / C.a, C.n / 2));
  seam(Array.from({ length: 60 }, (_, i) => crownPoint(edgePhi + i / 59 * (Math.PI * 2 - edgePhi * 2), 0.012, 4e-3)), 0.022, fabric);
  seam(Array.from({ length: 33 }, (_, i) => {
    const a = i / 32 * Math.PI;
    return new THREE4.Vector3(...crownAt(Math.cos(a) * ARCH.w, C.y + 0.012 + Math.sin(a) * ARCH.h, 1, 3e-3));
  }), 0.021, fabric);
  mesh(grp, new THREE4.SphereGeometry(0.085, 20, 12), fabric, [0, C.y + C.h + 0.012, C.z], [0, 0, 0], [1, 0.55, 1]);
  for (const phi of [1.2, -1.2, 2.2, -2.2]) {
    const p = crownPoint(phi, 0.68, 6e-3);
    mesh(grp, new THREE4.TorusGeometry(0.022, 7e-3, 8, 16), dark, [p.x, p.y, p.z]).lookAt(p.x * 2, p.y + 0.5, p.z * 2);
  }
  const sy = C.y + 0.085, xs = [-0.37, -0.2, 0, 0.2, 0.37];
  const strap = xs.map((x) => crownAt(x, sy, 1, 0.012));
  mesh(grp, ribbon(strap, xs.map((x) => [x * 0.9, 0.1, 1]), 0.135, 0.032), cloth(shade(color, -0.025), "strap"));
  for (let i = 0; i < 4; i++) {
    const p = crownAt(-0.27 + i * 0.065, sy, 1, 0.032);
    mesh(grp, new THREE4.SphereGeometry(0.012, 8, 6), dark, p, [0, 0, 0], [1, 1, 0.4]);
  }
  const bz = crownAt(0.075, sy, 1, 0.047)[2];
  mesh(grp, rblock(0.205, 0.175, 0.05, 0.022), gold, [0.075, sy, bz]);
  mesh(grp, rblock(0.125, 0.095, 0.03, 0.012), matte(opts.logo ? { color: "#b9831a", roughness: 0.45, metalness: 0.4 } : { color: shade(color, 0.03), roughness: 0.75 }), [0.075, sy, bz + 0.016]);
  mesh(grp, rblock(0.125, 0.03, 0.025, 0.01), gold, [0.075, sy, bz + 0.032]);
  const shape = new THREE4.Shape();
  shape.moveTo(-0.72, 0.42);
  shape.bezierCurveTo(-0.76, 1.02, -0.45, 1.43, 0, 1.43);
  shape.bezierCurveTo(0.45, 1.43, 0.76, 1.02, 0.72, 0.42);
  shape.bezierCurveTo(0.5, 0.72, -0.5, 0.72, -0.72, 0.42);
  const peak = new THREE4.ExtrudeGeometry(shape, { depth: 0.045, bevelEnabled: true, bevelThickness: 0.018, bevelSize: 0.018, bevelSegments: 3, curveSegments: 32 });
  peak.rotateX(-Math.PI / 2);
  const pos = peak.getAttribute("position");
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    pos.setY(i, pos.getY(i) - 0.2 * x * x - 0.2 * Math.max(0, -z - 0.66));
  }
  peak.computeVertexNormals();
  mesh(grp, peak, fabric, [0, C.y + 0.015, C.z]);
  if (opts.logo) {
    logoPatch(grp, opts, 1, 0.52, C.y + 0.56);
    logoPatch(grp, opts, -1, 0.66, C.y + 0.42);
  }
};
var BANGS = [
  [[0.14, 1.14, 0.46], [-0.3, 1.08, 0.8], [-0.56, 0.66, 0.66], 0.16],
  [[0.08, 1.13, 0.48], [-0.1, 1.02, 0.74], [-0.27, 0.94, 0.66], 0.095],
  [[-0.04, 1.14, 0.46], [-0.46, 1.06, 0.75], [-0.76, 0.84, 0.54], 0.15],
  [[0.07, 1.14, 0.48], [0.08, 1, 0.72], [-0.05, 0.93, 0.66], 0.09],
  [[0.1, 1.14, 0.48], [0.26, 1.02, 0.73], [0.17, 0.93, 0.665], 0.095],
  [[0.17, 1.15, 0.46], [0.5, 1.04, 0.77], [0.53, 0.74, 0.65], 0.145],
  [[0.28, 1.14, 0.44], [0.62, 1.02, 0.68], [0.82, 0.92, 0.47], 0.13],
  [[-0.24, 1.06, 0.48], [-0.62, 0.8, 0.7], [-0.55, 0.5, 0.6], 0.115],
  [[0.36, 1.08, 0.46], [0.69, 0.8, 0.66], [0.62, 0.54, 0.59], 0.105]
];
var SIDE_L = [
  [[-0.66, 1.1, 0.34], [-0.9, 0.62, 0.5], [-0.64, 0.46, 0.55], 0.135],
  [[-0.66, 1.14, 0.2], [-0.96, 0.62, 0.3], [-1.1, 0.72, 0.38], 0.16],
  [[-0.7, 0.98, 0.12], [-0.86, 0.42, 0.24], [-1.02, 0.43, 0.36], 0.17],
  [[-0.66, 0.84, 0.18], [-0.84, 0.28, 0.32], [-0.65, 0.22, 0.46], 0.14],
  [[-0.7, 1.12, -0.12], [-1.1, 0.62, -0.08], [-1.1, 0.7, 0.04], 0.18],
  [[-0.68, 0.92, -0.32], [-0.9, 0.32, -0.36], [-1.04, 0.38, -0.26], 0.175],
  [[-0.62, 0.68, -0.18], [-0.82, 0.22, -0.2], [-0.76, 0.14, -0.02], 0.15],
  [[-0.5, 1.12, -0.46], [-0.96, 0.66, -0.52], [-0.94, 0.66, -0.68], 0.16]
];
var SIDE_R = [
  [[0.66, 1.1, 0.34], [0.9, 0.66, 0.5], [0.66, 0.52, 0.55], 0.135],
  [[0.66, 1.16, 0.2], [0.94, 0.8, 0.32], [1.08, 0.93, 0.36], 0.15],
  [[0.7, 1, 0.12], [0.88, 0.52, 0.24], [1.07, 0.6, 0.34], 0.165],
  [[0.66, 0.86, 0.18], [0.86, 0.34, 0.32], [0.76, 0.3, 0.45], 0.145],
  [[0.7, 1.12, -0.12], [1.1, 0.6, -0.08], [1.09, 0.67, 0.02], 0.18],
  [[0.68, 0.92, -0.32], [0.9, 0.34, -0.36], [1.03, 0.42, -0.28], 0.175],
  [[0.62, 0.68, -0.18], [0.82, 0.23, -0.2], [0.75, 0.15, -0.04], 0.15],
  [[0.5, 1.12, -0.46], [0.96, 0.64, -0.52], [0.96, 0.62, -0.68], 0.16]
];
var buildDetailedCapHair = (color, opts = {}, hat) => {
  const grp = new THREE4.Group();
  const hair = new THREE4.MeshStandardMaterial({ vertexColors: true, roughness: 0.66, metalness: 0, side: THREE4.DoubleSide });
  const solid = matte({ color: shade(color, -0.04), roughness: 0.75 });
  mesh(grp, rblock(1.47, 0.9, 0.84, 0.34, 6), solid, [0, 0.79, -0.23]);
  mesh(grp, surface(64, 24, (u, v) => crownPoint(u * Math.PI * 2 - Math.PI, v, -0.045)), solid);
  const rnd = seeded(5);
  const put = ([root, ctrl, tip, w], tone) => mesh(grp, lock(root, ctrl, tip, w, color, tone), hair);
  BANGS.forEach((l, i) => put(l, [0.015, -0.01, 0, 0.035, 0.025][i % 5]));
  [...SIDE_L, ...SIDE_R].forEach((l, i) => put(l, [0, 0.025, -0.02, 0.012][i % 4]));
  for (const [x, tx, y] of [[0.17, -0.23, 1.12], [0.19, -0.07, 1.17], [0.05, -0.29, 1.19], [0.13, 0.28, 1.13], [0.1, 0.17, 1.23]])
    put([[x * 0.5, 1.4, 0.45], [(x + tx) / 2, 1.33, 0.68], [tx, y - 0.02, 0.63], 0.095], rnd() * 0.03);
  [[1.12, 0.54, 7], [0.9, 0.33, 8], [0.66, 0.12, 7]].forEach(([top, bottom, n], row) => {
    for (let i = 0; i < n; i++) {
      const phi = Math.PI + (i / (n - 1) - 0.5) * 2.35, flick = (i % 2 ? 1 : -1) * (0.14 + rnd() * 0.14);
      const at = (a, k, y) => [Math.sin(a) * 0.74 * k, y, -0.06 + Math.cos(a) * 0.62 * k];
      const edge = Math.abs(phi - Math.PI) / 1.18;
      put([at(phi - flick * 0.4, 0.96, top), at(phi + flick * 0.3, 1.2 + rnd() * 0.08, bottom + edge * 0.07 - 0.03), at(phi + flick * 1.15, 1.18 + rnd() * 0.13, bottom + edge * 0.07 + 0.03 + rnd() * 0.07), 0.155 + rnd() * 0.035], (row - 1) * 0.012 + i % 3 * 0.012 - 0.012);
    }
  });
  if (hat) grp.add(hat);
  else capParts(grp, opts);
  grp.traverse((o) => {
    o.castShadow = false;
  });
  return grp;
};

// src/engine/avatar/detailed/face.ts
import * as THREE5 from "three";

// src/engine/avatar/faces.ts
var BLINKABLE = ["open", "halfLid", "hollow", "dots", "wide", "sparkle", "sad", "narrow"];
var faceKey = (name, o) => name + (o?.mouth ?? "") + (o?.blink ? "b" : "") + (o?.look ? o.look.join(",") : "");
var EXPRESSIONS = {
  neutralTalk: { eyes: "open", mouth: "smallD" },
  // E01
  laugh: { eyes: "closedWavy", mouth: "bigD" },
  // E02
  bigHappy: { eyes: "open", mouth: "bigD" },
  // E03
  angryTalk: { eyes: "open", brows: "angry", mouth: "smallD" },
  // E04
  angryFrown: { eyes: "open", brows: "angry", mouth: "frown" },
  // E05
  smug: { eyes: "halfLid", brows: "oneArch", mouth: "smirk" },
  // E06
  hollowShock: { eyes: "hollow", mouth: "grit" },
  // E07
  deadpan: { eyes: "lines", mouth: "wavy" },
  // E08
  blank: { eyes: "open", mouth: "dash" },
  // E09
  worried: { eyes: "open", brows: "worried", mouth: "frown", look: [0.03, 0] },
  // E10
  disgust: { eyes: "chevron", mouth: "o", cheeks: true },
  // E11
  scream: { eyes: "open", mouth: "scream" },
  // E12
  nervous: { eyes: "open", brows: "worried", mouth: "zigzag" },
  // E13
  grittedAngry: { eyes: "open", brows: "angry", mouth: "teethGrid" },
  // E14
  happyArcs: { eyes: "arcs", mouth: "smileU" },
  // E15
  dotSmile: { eyes: "dots", mouth: "wideU" },
  // E16
  eyesClosedTalk: { eyes: "lines", mouth: "smallD" },
  mouthSmall: { eyes: "open", mouth: "o" },
  confident: { eyes: "open", brows: "oneArch", mouth: "smirk" },
  // Brian's signature look
  // added for storytelling (drawn in full on the detailed model)
  surprised: { eyes: "wide", brows: "raised", mouth: "bigO" },
  amazed: { eyes: "sparkle", brows: "raised", mouth: "bigD" },
  wink: { eyes: "wink", brows: "oneArch", mouth: "wideU" },
  playful: { eyes: "wink", mouth: "tongue" },
  thinking: { eyes: "open", brows: "oneArch", mouth: "side", look: [0.035, -0.035] },
  suspicious: { eyes: "narrow", brows: "flat", mouth: "side", look: [0.035, 0] },
  determined: { eyes: "open", brows: "angry", mouth: "smirk" },
  cocky: { eyes: "halfLid", brows: "angry", mouth: "smirk" },
  // Kyle's look: heavy lids, slanted brows, one-sided smirk
  sad: { eyes: "sad", brows: "worried", mouth: "frown", look: [0, 0.02] },
  crying: { eyes: "closedSad", brows: "worried", mouth: "talkA", tears: true },
  embarrassed: { eyes: "open", brows: "worried", mouth: "wavy", look: [-0.035, 0.02], blush: true, sweat: true }
};

// src/engine/avatar/detailed/face.ts
var HEAD = { w: 1.36, h: 1.28, d: 1.2, r: 0.34 };
var S = 768;
var PX2 = S / 1.28;
var X = (x) => S / 2 + x * PX2;
var Y = (y) => S - y * PX2;
var INK = "#140b08";
var MOUTH = "#4a1216";
var TONGUE = "#e4687a";
var TEETH = "#fffaf2";
var EYE = { x: 0.158, y: 0.62, rx: 0.059, ry: 0.12 };
var LOCKED = ["scream", "grit", "teethGrid", "zigzag"];
var curve = (g, a, c, b, w, color = INK) => {
  g.strokeStyle = color;
  g.lineWidth = w * PX2;
  g.lineCap = "round";
  g.beginPath();
  g.moveTo(X(a[0]), Y(a[1]));
  g.quadraticCurveTo(X(c[0]), Y(c[1]), X(b[0]), Y(b[1]));
  g.stroke();
};
var poly = (g, pts, w) => {
  g.strokeStyle = INK;
  g.lineWidth = w * PX2;
  g.lineCap = "round";
  g.lineJoin = "round";
  g.beginPath();
  pts.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])));
  g.stroke();
};
var oval = (g, x, y, rx, ry, color) => {
  g.fillStyle = color;
  g.beginPath();
  g.ellipse(X(x), Y(y), rx * PX2, ry * PX2, 0, 0, Math.PI * 2);
  g.fill();
};
var brow = (g, a, b, bow, thick) => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + bow;
  g.fillStyle = "#2b140b";
  g.beginPath();
  g.moveTo(X(a[0]), Y(a[1] + thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my + thick), X(b[0]), Y(b[1] + thick * 0.28));
  g.quadraticCurveTo(X(b[0] + (b[0] - a[0]) * 0.07), Y(b[1]), X(b[0]), Y(b[1] - thick * 0.28));
  g.quadraticCurveTo(X(mx), Y(my - thick * 0.1), X(a[0]), Y(a[1] - thick * 0.28));
  g.quadraticCurveTo(X(a[0] - (b[0] - a[0]) * 0.07), Y(a[1]), X(a[0]), Y(a[1] + thick * 0.28));
  g.fill();
};
var brows = (g, kind, eyes2) => {
  const high = eyes2 === "hollow" || eyes2 === "wide" ? 0.035 : 0;
  for (const s of [-1, 1]) {
    const inner = (y) => [s * 0.075, y + high], outer = (y) => [s * 0.275, y + high];
    if (kind === "angry") brow(g, inner(0.755), outer(0.885), 0.012, 0.062);
    else if (kind === "worried") brow(g, inner(0.885), outer(0.8), 0.018, 0.048);
    else if (kind === "oneArch") {
      if (s > 0) brow(g, inner(0.805), [0.292, 0.893 + high], 0.04, 0.066);
      else brow(g, inner(0.8), outer(0.825), 0.012, 0.056);
    } else if (kind === "raised") brow(g, inner(0.885), outer(0.875), 0.06, 0.046);
    else if (kind === "flat") brow(g, inner(0.775), outer(0.79), 4e-3, 0.058);
    else brow(g, inner(0.828), outer(0.825), 0.045, 0.05);
  }
};
var eyes = (g, spec) => {
  const [lx, ly] = spec.look ?? [0, 0];
  for (const s of [-1, 1]) {
    const x = s * EYE.x + lx * 1.1, y = EYE.y - ly * 1.1, cx = s * EYE.x, cy = EYE.y;
    const glint = (r = 1) => {
      oval(g, x + 0.017, y + 0.045 * r, 0.02 * r, 0.027 * r, "#ffffff");
      oval(g, x - 0.02, y - 0.047 * r, 8e-3 * r, 0.01 * r, "rgba(255,255,255,0.75)");
    };
    switch (spec.eyes) {
      case "open":
        oval(g, x, y, EYE.rx, EYE.ry, INK);
        glint();
        break;
      case "wide":
        oval(g, cx, cy, 0.1, 0.132, INK);
        oval(g, cx, cy, 0.083, 0.115, "#ffffff");
        oval(g, x, y, 0.052, 0.07, INK);
        oval(g, x + 0.017, y + 0.028, 0.017, 0.021, "#ffffff");
        break;
      case "sparkle":
        oval(g, x, y, EYE.rx * 1.2, EYE.ry * 1.06, INK);
        oval(g, x + 0.022, y + 0.05, 0.028, 0.036, "#ffffff");
        oval(g, x - 0.028, y - 0.045, 0.017, 0.021, "#ffffff");
        oval(g, x + 0.03, y - 0.055, 8e-3, 0.01, "#ffffff");
        break;
      case "wink":
        if (s < 0) {
          oval(g, x, y, EYE.rx, EYE.ry, INK);
          glint();
        } else curve(g, [cx - 0.082, cy - 0.02], [cx, cy + 0.095], [cx + 0.082, cy - 0.02], 0.04);
        break;
      case "sad":
        g.save();
        g.beginPath();
        g.moveTo(X(cx - s * 0.1), Y(cy + 0.14));
        g.lineTo(X(cx + s * 0.1), Y(cy + 0.025));
        g.lineTo(X(cx + s * 0.1), Y(cy - 0.2));
        g.lineTo(X(cx - s * 0.1), Y(cy - 0.2));
        g.closePath();
        g.clip();
        oval(g, x, y, EYE.rx * 1.08, EYE.ry, INK);
        oval(g, x + 0.015, y + 0.012, 0.02, 0.024, "#ffffff");
        oval(g, x - 0.018, y - 0.05, 0.012, 0.015, "#ffffff");
        g.restore();
        curve(g, [cx - s * 0.075, cy + 0.108], [cx, cy + 0.085], [cx + s * 0.082, cy + 0.032], 0.024);
        break;
      case "closedSad":
        curve(g, [cx - 0.085, cy + 0.03], [cx, cy - 0.085], [cx + 0.085, cy + 0.03], 0.038);
        break;
      case "narrow":
        g.save();
        g.beginPath();
        g.rect(X(x - 0.1), Y(y + 0.012), 0.2 * PX2, 0.075 * PX2);
        g.clip();
        oval(g, x, y, EYE.rx * 1.12, EYE.ry, INK);
        oval(g, x + 0.02, y - 0.012, 0.014, 0.015, "#ffffff");
        g.restore();
        curve(g, [cx - 0.08, cy + 0.014], [cx, cy + 0.02], [cx + 0.08, cy + 0.014], 0.028);
        curve(g, [cx - 0.066, cy - 0.064], [cx, cy - 0.078], [cx + 0.066, cy - 0.064], 0.018);
        break;
      case "dots":
        oval(g, x, y, EYE.rx * 0.86, EYE.ry * 0.82, INK);
        glint(0.82);
        break;
      case "hollow":
        oval(g, cx, cy, 0.105, 0.128, INK);
        oval(g, cx, cy, 0.086, 0.11, "#ffffff");
        oval(g, x, y, 0.032, 0.038, INK);
        oval(g, x + 0.01, y + 0.012, 9e-3, 0.01, "#ffffff");
        break;
      case "halfLid":
        g.save();
        g.beginPath();
        g.rect(X(x - 0.1), Y(y + 0.028), 0.2 * PX2, 0.2 * PX2);
        g.clip();
        oval(g, x, y, EYE.rx * 1.04, EYE.ry, INK);
        oval(g, x + 0.018, y - 0.01, 0.017, 0.02, "#ffffff");
        g.restore();
        curve(g, [cx - 0.075, y + 0.026], [cx, y + 0.044], [cx + 0.075, y + 0.026], 0.03);
        break;
      case "closedWavy":
        curve(g, [cx - 0.085, cy - 0.025], [cx, cy + 0.105], [cx + 0.085, cy - 0.025], 0.042);
        curve(g, [cx + s * 0.08, cy - 0.012], [cx + s * 0.1, cy - 4e-3], [cx + s * 0.118, cy + 0.012], 0.024);
        break;
      case "arcs":
        curve(g, [cx - 0.08, cy - 0.02], [cx, cy + 0.11], [cx + 0.08, cy - 0.02], 0.038);
        break;
      case "lines":
        curve(g, [cx - 0.075, cy], [cx, cy - 0.032], [cx + 0.075, cy], 0.034);
        break;
      case "chevron":
        poly(g, [[cx + s * 0.075, cy + 0.07], [cx - s * 0.065, cy], [cx + s * 0.075, cy - 0.07]], 0.038);
        break;
    }
  }
};
var openMouth = (g, w, h, y, round = 0) => {
  const path = () => {
    g.beginPath();
    g.moveTo(X(-w / 2), Y(y + h / 2));
    g.quadraticCurveTo(X(0), Y(y + h / 2 + round * h), X(w / 2), Y(y + h / 2));
    g.bezierCurveTo(X(w / 2), Y(y - h * 0.25), X(w * 0.27), Y(y - h / 2), X(0), Y(y - h / 2));
    g.bezierCurveTo(X(-w * 0.27), Y(y - h / 2), X(-w / 2), Y(y - h * 0.25), X(-w / 2), Y(y + h / 2));
    g.closePath();
  };
  path();
  g.fillStyle = MOUTH;
  g.fill();
  g.save();
  path();
  g.clip();
  g.fillStyle = TEETH;
  g.fillRect(X(-w / 2), Y(y + h), w * PX2, (h / 2 + h * 0.3 * 0.9) * PX2 - 0.02 * PX2);
  oval(g, 0.012, y - h * 0.46, w * 0.3, h * 0.26, TONGUE);
  g.restore();
  path();
  g.strokeStyle = INK;
  g.lineWidth = 0.02 * PX2;
  g.lineJoin = "round";
  g.stroke();
};
var teethBox = (g, w, h, y) => {
  g.fillStyle = TEETH;
  g.strokeStyle = INK;
  g.lineWidth = 0.022 * PX2;
  g.beginPath();
  g.roundRect(X(-w / 2), Y(y + h / 2), w * PX2, h * PX2, h * 0.38 * PX2);
  g.fill();
  g.stroke();
};
var mouth = (g, kind) => {
  const y = 0.3;
  switch (kind) {
    case "smallD":
      openMouth(g, 0.24, 0.13, y);
      break;
    case "bigD":
      openMouth(g, 0.4, 0.23, y - 0.015, -0.08);
      break;
    case "smirk":
      curve(g, [-0.11, y - 0.045], [0.1, y - 0.075], [0.23, y + 0.085], 0.028);
      curve(g, [0.205, y + 0.095], [0.237, y + 0.087], [0.254, y + 0.056], 0.018);
      break;
    case "frown":
      curve(g, [-0.11, y - 0.035], [0, y + 0.065], [0.11, y - 0.035], 0.03);
      break;
    case "dash":
      curve(g, [-0.075, y], [0, y - 6e-3], [0.075, y], 0.03);
      break;
    case "wavy":
      curve(g, [-0.1, y - 8e-3], [-0.045, y + 0.035], [5e-3, y], 0.027);
      curve(g, [5e-3, y], [0.055, y - 0.035], [0.11, y + 8e-3], 0.027);
      break;
    case "smileU":
      curve(g, [-0.115, y + 0.025], [0, y - 0.085], [0.115, y + 0.025], 0.028);
      break;
    case "wideU":
      curve(g, [-0.17, y + 0.035], [0, y - 0.11], [0.17, y + 0.035], 0.028);
      curve(g, [-0.188, y + 0.025], [-0.17, y + 0.035], [-0.158, y + 0.055], 0.018);
      curve(g, [0.188, y + 0.025], [0.17, y + 0.035], [0.158, y + 0.055], 0.018);
      break;
    case "o":
      oval(g, 0, y - 0.01, 0.062, 0.078, INK);
      oval(g, 0, y - 0.01, 0.046, 0.062, MOUTH);
      oval(g, 0, y - 0.045, 0.03, 0.022, TONGUE);
      break;
    case "grit":
      teethBox(g, 0.2, 0.085, y);
      curve(g, [-0.085, y], [0, y - 0.012], [0.085, y], 0.014);
      break;
    case "teethGrid":
      teethBox(g, 0.29, 0.13, y);
      poly(g, [[-0.14, y], [0.14, y]], 0.012);
      for (const x of [-0.072, 0, 0.072]) poly(g, [[x, y - 0.058], [x, y + 0.058]], 0.012);
      break;
    case "zigzag":
      poly(g, [[-0.12, y - 0.01], [-0.06, y + 0.03], [0, y - 0.02], [0.06, y + 0.03], [0.12, y - 0.01]], 0.025);
      break;
    case "scream":
      openMouth(g, 0.44, 0.37, 0.25, 0.14);
      break;
    case "bigO":
      oval(g, 0, y - 0.02, 0.098, 0.12, INK);
      oval(g, 0, y - 0.02, 0.08, 0.102, MOUTH);
      oval(g, 4e-3, y - 0.085, 0.048, 0.032, TONGUE);
      break;
    case "side":
      curve(g, [0.01, y - 0.012], [0.085, y - 0.025], [0.16, y + 0.018], 0.028);
      break;
    case "tongue":
      oval(g, 0.055, y - 0.075, 0.06, 0.072, INK);
      oval(g, 0.055, y - 0.075, 0.044, 0.057, TONGUE);
      curve(g, [0.055, y - 0.04], [0.056, y - 0.07], [0.055, y - 0.095], 0.01, "#b8405a");
      curve(g, [-0.15, y + 0.022], [0, y - 0.072], [0.15, y + 0.022], 0.03);
      break;
    case "talkA":
      openMouth(g, 0.22, 0.17, y - 8e-3, 0.05);
      break;
    case "talkE":
      openMouth(g, 0.29, 0.095, y);
      break;
    case "talkM":
      curve(g, [-0.085, y], [0, y - 0.022], [0.085, y], 0.028);
      break;
  }
};
var CLOSED = ["smirk", "smileU", "wideU", "frown", "dash", "wavy", "side"];
var draw = (g, base, opts) => {
  const spec = { ...base };
  if (opts.mouth && !LOCKED.includes(spec.mouth)) spec.mouth = opts.mouth === "talkM" && CLOSED.includes(base.mouth) ? base.mouth : opts.mouth;
  if (opts.blink && BLINKABLE.includes(spec.eyes)) spec.eyes = "lines";
  if (opts.look) spec.look = opts.look;
  for (const s of [-1, 1]) {
    const x = X(s * 0.34), y = Y(0.42), r = (spec.blush ? 0.19 : 0.15) * PX2, b = g.createRadialGradient(x, y, 0, x, y, r);
    b.addColorStop(0, `rgba(236,80,76,${spec.blush ? 0.55 : 0.15})`);
    b.addColorStop(1, "rgba(236,80,76,0)");
    g.fillStyle = b;
    g.fillRect(x - r, y - r, r * 2, r * 2);
    if (spec.blush) for (const k of [-0.05, 0, 0.05]) curve(g, [s * 0.34 + k - 0.012, 0.395], [s * 0.34 + k, 0.42], [s * 0.34 + k + 0.014, 0.445], 0.011, "rgba(190,50,50,0.8)");
  }
  eyes(g, spec);
  brows(g, spec.brows, spec.eyes);
  mouth(g, spec.mouth);
  if (spec.cheeks) for (const s of [-1, 1]) curve(g, [s * 0.24, 0.38], [s * 0.29, 0.3], [s * 0.24, 0.22], 0.018, "#7a3a2a");
  const drop = (x, y, r) => {
    g.beginPath();
    g.moveTo(X(x), Y(y + r * 2.1));
    g.bezierCurveTo(X(x + r * 0.4), Y(y + r * 1.2), X(x + r), Y(y + r * 0.6), X(x + r), Y(y));
    g.arc(X(x), Y(y), r * PX2, 0, Math.PI);
    g.bezierCurveTo(X(x - r), Y(y + r * 0.6), X(x - r * 0.4), Y(y + r * 1.2), X(x), Y(y + r * 2.1));
    g.fillStyle = "#9fdcff";
    g.fill();
    g.strokeStyle = "#3d8fd0";
    g.lineWidth = 0.012 * PX2;
    g.stroke();
    oval(g, x - r * 0.35, y + r * 0.15, r * 0.22, r * 0.3, "#ffffff");
  };
  if (spec.tears) for (const s of [-1, 1]) {
    curve(g, [s * 0.2, 0.585], [s * 0.255, 0.47], [s * 0.25, 0.34], 0.045, "rgba(150,215,255,0.85)");
    drop(s * 0.25, 0.3, 0.036);
  }
  if (spec.sweat) drop(0.37, 0.8, 0.045);
};
var faces = /* @__PURE__ */ new Map();
var detailedFaceTexture = (expression, opts) => {
  const key = faceKey(expression, opts);
  let t = faces.get(key);
  if (t) {
    faces.delete(key);
    faces.set(key, t);
    return t;
  }
  const spec = EXPRESSIONS[expression];
  if (!spec) throw new Error(`unknown expression "${expression}". Known: ${Object.keys(EXPRESSIONS).join(", ")}`);
  const c = document.createElement("canvas");
  c.width = c.height = S;
  draw(c.getContext("2d"), spec, opts ?? {});
  t = new THREE5.CanvasTexture(c);
  t.colorSpace = THREE5.SRGBColorSpace;
  t.anisotropy = 8;
  faces.set(key, t);
  if (faces.size > 48) {
    const [oldKey, old] = faces.entries().next().value;
    old.dispose();
    faces.delete(oldKey);
  }
  return t;
};
var faceShell = () => {
  const g = new THREE5.PlaneGeometry(1.28, 1.28, 64, 64), pos = g.getAttribute("position");
  const hx = HEAD.w / 2 - HEAD.r, hy = HEAD.h / 2 - HEAD.r, hz = HEAD.d / 2 - HEAD.r;
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i), y = pos.getY(i);
    let dx = Math.max(Math.abs(x) - hx, 0), dy = Math.max(Math.abs(y) - hy, 0);
    const len = Math.hypot(dx, dy), max = HEAD.r * 0.995;
    if (len > max) {
      const k = max / len;
      dx *= k;
      dy *= k;
      if (Math.abs(x) > hx) x = Math.sign(x) * (hx + dx);
      if (Math.abs(y) > hy) y = Math.sign(y) * (hy + dy);
    }
    pos.setXYZ(i, x, y + HEAD.h / 2, hz + Math.sqrt(Math.max(0, HEAD.r * HEAD.r - dx * dx - dy * dy)) + 4e-3);
  }
  g.computeVertexNormals();
  return g;
};

// library/miniBrian/model.ts
var rad = Math.PI / 180;
var hipHeight = 1.48;
var legRatio = (hipHeight - 0.55) / (RIG.hip.y - 0.55);
var def = brian_default;
var tuck = { thigh: 83, knee: 47, toe: 9, lift: 12, bend: 73, twist: 39, spread: 13 };
var peek = { lift: 18, bend: 53, twist: 47, spread: 8 };
var miniPoses = {
  smile: { face: "amazed" },
  peek: { face: "worried", pitch: 5, tilt: -6, yaw: 10, left: peek, right: peek },
  rest: {},
  grin: { face: "dotSmile", tilt: 3 },
  tuck: { face: "nervous", lean: -10, pitch: 17, left: tuck, right: tuck },
  sad: { face: "sad", look: [0.025, 0.025], tilt: -7, yaw: 12 },
  cry: { face: "crying", pitch: -4, tilt: 4 },
  shock: { face: "surprised", look: [-0.017, -0.026], tilt: -3 }
};
function miniBrian() {
  const root = new T.Group(), torso = new T.Group(), head = new T.Group();
  root.name = "Mini Brian";
  root.scale.setScalar(0.53);
  torso.position.y = hipHeight;
  root.add(torso);
  const jacket = buildDetailedTorso(def);
  jacket.scale.set(0.9, 0.79, 0.95);
  jacket.position.y = -RIG.hip.y * 0.79;
  torso.add(jacket);
  mesh(root, rblock(1.32, 0.18, 0.73, 0.07), matte({ color: def.outfit.legs.color }), [0, hipHeight - 0.05, 0]);
  head.position.set(0, 1.23, 0.035);
  head.scale.set(1.56, 1.47, 1.52);
  torso.add(head);
  mesh(head, rblock(HEAD.w, HEAD.h, HEAD.d, HEAD.r, 9), skinMat(def.skin), [0, HEAD.h / 2, 0]);
  const ink = matte({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const decal = new T.Mesh(faceShell(), ink);
  const uv = decal.geometry.getAttribute("uv");
  for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.5 + (uv.getX(i) - 0.5) * 0.85, 0.5 + (uv.getY(i) - 0.5) * 1.015 + 0.04);
  head.add(decal);
  const hair = buildDetailedCapHair(def.hair.color, def.hair);
  hair.scale.set(1.045, 1.014, 1.042);
  hair.position.y = 0.033;
  head.add(hair);
  const limbs = [1, -1].map((sign) => {
    const shoulder = new T.Group(), arm = buildDetailedArm(def, sign);
    torso.add(shoulder);
    shoulder.position.set(sign * 1.055, 1.045, 0);
    shoulder.scale.setScalar(0.82);
    shoulder.add(arm.upper);
    const palm = new T.Object3D();
    palm.position.y = -0.75;
    arm.fore.add(palm);
    const hip = new T.Group(), knee = new T.Group(), ankle = new T.Group();
    root.add(hip);
    hip.position.set(sign * 0.405, hipHeight, 0);
    const pants = buildDetailedLeg(def, sign, knee);
    hip.add(pants);
    for (const piece of [pants.children[0], knee.children[0]]) {
      piece.scale.set(0.94, legRatio, 0.98);
      piece.position.y *= legRatio;
    }
    knee.position.y *= legRatio;
    knee.add(ankle);
    ankle.position.y = -0.94 * legRatio;
    const shoe = buildDetailedShoe(def, sign);
    shoe.position.y = -0.55;
    shoe.scale.set(0.94, 1, 1);
    ankle.add(shoe);
    function pose2(p = {}) {
      shoulder.rotation.set(-(p.lift ?? 4) * rad, 0, sign * (p.spread ?? 6) * rad, "ZXY");
      arm.upper.rotation.y = -sign * (p.twist ?? 8) * rad;
      arm.fore.rotation.x = -(p.bend ?? 9) * rad;
      hip.rotation.x = -(p.thigh ?? 0) * rad;
      knee.rotation.x = (p.knee ?? 0) * rad;
      ankle.rotation.set((p.toe ?? 0) * rad, sign * 4 * rad, 0);
    }
    return { pose: pose2, palm, ankle };
  });
  function pose(p = {}) {
    torso.rotation.set((p.lean ?? 0) * rad, 0, (p.roll ?? 0) * rad);
    head.rotation.set((p.pitch ?? 0) * rad, (p.yaw ?? 0) * rad, (p.tilt ?? 0) * rad, "YXZ");
    const mouth2 = p.mouth ?? (p.face === "crying" ? "frown" : p.face === "amazed" ? "smileU" : void 0);
    ink.map = detailedFaceTexture(p.face ?? "dotSmile", { look: p.look, blink: p.blink, mouth: mouth2 });
    limbs[0].pose(p.left);
    limbs[1].pose(p.right);
  }
  pose();
  return { root, pose, limbs, head };
}
export {
  miniBrian,
  miniPoses
};
