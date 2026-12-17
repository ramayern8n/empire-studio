// The big build of the detailed model (`build: "big"`): a round belly in a jersey over long shorts, thick legs and
// arms, wider shoulders. Same joints and channels as the slim build, so every clip works on both.
import * as THREE from "three";
import type { CharacterDef } from "../../../schema/cast";
import { canvasTex, grain, matte, mesh, rblock, shade, skinMat } from "./shapes";

export const BIG_RIG = { shoulder: { x: 1.08, y: 3.5 }, hip: { x: 0.6 }, head: 3.95, armRoll: 15, armThick: 1.12 };

// height, half width, depth to the front, depth to the back
const PROFILE: [number, number, number, number][] = [
  [2.12, 0.86, 0.6, 0.56], [2.24, 1.1, 0.86, 0.66], [2.55, 1.24, 1.1, 0.72], [2.9, 1.25, 1.12, 0.72],
  [3.25, 1.18, 0.9, 0.68], [3.58, 1.22, 0.72, 0.64], [3.84, 1.18, 0.62, 0.58], [3.98, 0.82, 0.48, 0.44],
];
/** smooth value between the profile rows */
const at = (y: number, k: 1 | 2 | 3) => {
  let i = 0;
  while (i < PROFILE.length - 2 && y > PROFILE[i + 1][0]) i++;
  const p0 = PROFILE[Math.max(0, i - 1)], p1 = PROFILE[i], p2 = PROFILE[i + 1], p3 = PROFILE[Math.min(PROFILE.length - 1, i + 2)];
  const t = Math.min(1, Math.max(0, (y - p1[0]) / (p2[0] - p1[0]))), m1 = (p2[k] - p0[k]) / 2, m2 = (p3[k] - p1[k]) / 2, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * p1[k] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[k] + (t3 - t2) * m2;
};

/** the jersey/hoodie/overalls and the top of the shorts/pants, painted once round the whole body: u = 0.5 is the front */
const jersey = (color: string, shorts: string, number: string, ink: string, v0: number, v1: number, isHoodie = false, isOveralls = false) =>
  matte({ roughness: 0.88, map: canvasTex(`big${color}${shorts}${number}${isHoodie ? "H" : ""}${isOveralls ? "O" : ""}`, 2048, 512, (g) => {
    const W = 2048, H = 512, Y = (y: number) => (1 - (y - v0) / (v1 - v0)) * H;
    g.fillStyle = color; g.fillRect(0, 0, W, H);
    if (isOveralls) {
      // Cleetus iconic shirtless denim overalls over bare skin!
      g.fillStyle = shorts;
      // Lower denim pants + lower belly band
      g.fillRect(0, Y(2.74), W, H - Y(2.74));
      // Front denim bib (centered at u = 0.5 -> x = 1024)
      g.fillRect(790, Y(3.48), 468, Y(2.70) - Y(3.48));
      // Front bib pocket + dark denim stitching
      g.strokeStyle = "#162438"; g.lineWidth = 8;
      g.strokeRect(794, Y(3.46), 460, Y(2.74) - Y(3.46));
      g.fillStyle = shade(shorts, -0.06);
      g.fillRect(880, Y(3.26), 288, Y(2.86) - Y(3.26));
      g.strokeRect(880, Y(3.26), 288, Y(2.86) - Y(3.26));
      // Vertical pocket seam lines
      g.lineWidth = 4;
      for (const px of [952, 1024, 1096]) { g.beginPath(); g.moveTo(px, Y(3.26)); g.lineTo(px, Y(2.86)); g.stroke(); }
      // Two shoulder straps rising from front bib over shoulders to back!
      g.fillStyle = shorts;
      for (const sx of [835, 1155]) {
        g.fillRect(sx, 0, 60, Y(3.42));
        g.strokeStyle = "#162438"; g.lineWidth = 5; g.strokeRect(sx, 0, 60, Y(3.42));
        // Brass overall buckle clasp at top of bib
        g.fillStyle = "#d4a438"; g.fillRect(sx + 6, Y(3.52), 48, 22);
        g.fillStyle = shorts;
      }
      // Back straps converging into back bib (x near 0 and W)
      g.fillRect(0, Y(3.38), 220, Y(2.70) - Y(3.38));
      g.fillRect(W - 220, Y(3.38), 220, Y(2.70) - Y(3.38));
      g.fillRect(70, 0, 56, Y(3.36));
      g.fillRect(W - 126, 0, 56, Y(3.36));
      // Subtle grey shadow/waistband under belly like classic Cleetus
      g.fillStyle = "rgba(180,185,195,0.45)";
      g.fillRect(740, Y(2.60), 568, Y(2.38) - Y(2.60));
      grain(g, W, H, 0.03);
      return;
    }
    // folds pulled across the belly
    g.strokeStyle = "rgba(60,70,100,0.13)"; g.lineCap = "round"; g.lineWidth = 9;
    for (const [x, y, w, sag] of [[1024, 2.62, 520, 26], [1024, 2.82, 300, 14], [512, 2.75, 220, 20], [1536, 2.75, 220, 20], [1024, 3.34, 260, -10]] as const) { g.beginPath(); g.moveTo(x - w / 2, Y(y)); g.quadraticCurveTo(x, Y(y) + sag, x + w / 2, Y(y)); g.stroke(); }
    const under = g.createLinearGradient(0, Y(2.75), 0, Y(2.42)); under.addColorStop(0, "rgba(40,50,80,0)"); under.addColorStop(1, "rgba(40,50,80,0.16)");
    g.fillStyle = under; g.fillRect(0, Y(2.75), W, Y(2.42) - Y(2.75));
    // collar, shorts/pants with a waistband
    g.fillStyle = shade(color, -0.2); g.fillRect(0, Y(3.99), W, Y(3.9) - Y(3.99));
    g.fillStyle = shorts; g.fillRect(0, Y(2.42), W, H - Y(2.42));
    g.fillStyle = shade(color, -0.06); g.fillRect(0, Y(2.45), W, Y(2.42) - Y(2.45) + 4);
    if (!isHoodie) {
      g.fillStyle = "#e8eaf0"; for (const x of [512, 1536]) g.fillRect(x - 22, Y(2.42), 44, H - Y(2.42));
      if (number) {
        g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
        const num = (x: number, y: number, size: number) => { g.font = `900 ${size}px Arial`; g.lineWidth = size * 0.07; g.strokeStyle = shade(ink, -0.12); g.strokeText(number, x, Y(y)); g.fillStyle = ink; g.fillText(number, x, Y(y)); };
        num(0, 3.3, 270); num(W, 3.3, 270); num(1024, 3.3, 210);
      }
    }
    grain(g, W, H, 0.035);
  }) });

/** the body from the crotch to the neck, as rings of a rounded-square cross section */
export const buildBigTorso = (def: CharacterDef) => {
  const grp = new THREE.Group(), t = def.outfit.torso as { kind: string; color: string; number?: string; cord?: string; print?: string };
  const isHoodie = t.kind === "hoodie";
  const isOveralls = t.print === "overalls";
  const y0 = PROFILE[0][0], y1 = PROFILE[PROFILE.length - 1][0];
  const mat = jersey(t.color, def.outfit.legs.color, (isHoodie || isOveralls) ? "" : (t.number ?? "23"), "#2b4a8a", y0, y1, isHoodie, isOveralls);
  const R = 48, S = 96, n = 2.7, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= R; i++) {
    const y = y0 + ((y1 - y0) * i) / R, w = at(y, 1), front = at(y, 2), back = at(y, 3);
    for (let j = 0; j <= S; j++) {
      const a = -Math.PI + (j / S) * Math.PI * 2, sn = Math.sin(a), cs = Math.cos(a);
      pos.push(Math.sign(sn) * Math.pow(Math.abs(sn), 2 / n) * w, y, Math.sign(cs) * Math.pow(Math.abs(cs), 2 / n) * (cs >= 0 ? front : back));
      uv.push(j / S, i / R);
    }
  }
  for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * (S + 1) + j; idx.push(a, a + 1, a + S + 1, a + 1, a + S + 2, a + S + 1); }
  // close the top and the bottom with fans
  for (const [ring, y, flip, v] of [[0, y0, true, 0.02], [R, y1, false, 0.995]] as const) {
    const c = pos.length / 3; pos.push(0, y + (flip ? -0.04 : 0.05), 0); uv.push(0.5, v);
    for (let j = 0; j < S; j++) { const a = ring * (S + 1) + j; idx.push(...(flip ? [c, a + 1, a] : [c, a, a + 1])); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  // the two edges of the seam share one normal
  const nm = g.getAttribute("normal");
  for (let i = 0; i <= R; i++) {
    const a = i * (S + 1), b = a + S, v = new THREE.Vector3(nm.getX(a) + nm.getX(b), nm.getY(a) + nm.getY(b), nm.getZ(a) + nm.getZ(b)).normalize();
    nm.setXYZ(a, v.x, v.y, v.z); nm.setXYZ(b, v.x, v.y, v.z);
  }
  mesh(grp, g, mat);
  // a short thick neck and the neckline
  mesh(grp, new THREE.CylinderGeometry(0.46, 0.52, 0.22, 24), skinMat(def.skin), [0, 3.99, 0]);
  mesh(grp, new THREE.TorusGeometry(0.54, 0.06, 10, 36), matte({ color: shade(t.color, -0.16) }), [0, 3.97, 0.01], [Math.PI / 2, 0, 0]);
  return grp;
};

/** widen every mesh under `grp` sideways and front to back, without scaling the joints */
export const thicken = (grp: THREE.Object3D, kx: number, kz: number) => {
  for (const o of grp.children) {
    const m = o as THREE.Mesh;
    if (m.isMesh) {
      m.updateMatrix();
      m.geometry = m.geometry.clone().applyMatrix4(m.matrix);
      m.geometry.scale(kx, 1, kz);
      m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.scale.set(1, 1, 1);
    } else { o.position.x *= kx; o.position.z *= kz; thicken(o, kx, kz); }
  }
};

/** thick leg: long baggy shorts (or full denim legs for overalls/hoodie) hanging from hipY */
export const buildBigLeg = (def: CharacterDef, sx: 1 | -1, hipY: number) => {
  const grp = new THREE.Group(), y = (world: number) => world - hipY, skin = skinMat(def.skin);
  const t = def.outfit.torso as { kind: string; print?: string };
  const isOveralls = t.print === "overalls";
  const isHoodie = t.kind === "hoodie";
  const cloth = matte({ color: def.outfit.legs.color, roughness: 0.9 }), white = matte({ color: "#eceef2", roughness: 0.85 }), hem = matte({ color: shade(def.outfit.legs.color, 0.035) });
  if (isOveralls) {
    // Full denim overall legs down to black boots (matching Cleetus!)
    mesh(grp, rblock(1.06, 1.85, 1.04, 0.28), cloth, [sx * 0.02, y(1.48), 0]);
    mesh(grp, rblock(1.08, 0.12, 1.06, 0.05), hem, [sx * 0.02, y(0.62), 0]);
    return grp;
  }
  mesh(grp, rblock(1.06, 1.05, 1.04, 0.3), cloth, [sx * 0.02, y(1.92), 0]);
  mesh(grp, rblock(1.075, 0.11, 1.055, 0.05), hem, [sx * 0.02, y(1.42), 0]);
  if (!isHoodie) mesh(grp, rblock(0.11, 1.0, 0.24, 0.04), white, [sx * 0.54, y(1.95), 0]);
  mesh(grp, rblock(0.82, 0.86, 0.86, 0.3), skin, [sx * 0.02, y(1.05), 0]);
  mesh(grp, rblock(0.85, 0.3, 0.89, 0.13), white, [sx * 0.02, y(0.66), 0]);
  return grp;
};
