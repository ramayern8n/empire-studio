// Hair and hats: separate faceted low-poly meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin).
import * as THREE from "three";

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "bakerHat" | "messy" | "backwardsCap" | "crop" | "swoop" | "quiff" | "updo" | "short" | "brimHat" | "policeCap" | "fade" | "manBun" | "dreads" | "baconHair" | "forwardCap" | "hardHat";

/** extras for hat styles: hat colour and an optional printed monogram (backwardsCap: on the front panel, which faces back, and small above the snapback) */
export type HatOpts = { hat?: string; logo?: { text: string; color: string; outline?: string } };

const cap = (r: number, h: number, seg = 9) => {
  // faceted dome covering the top of the head
  const g = new THREE.SphereGeometry(r, seg, 4, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, h / r, 1);
  return g;
};
const add = (grp: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s);
  m.castShadow = true;
  grp.add(m);
  return m;
};

export const buildHair = (style: HairStyle, color: string, opts: HatOpts = {}) => {
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, flatShading: true });
  const R = 0.66;
  const spike = new THREE.ConeGeometry(0.16, 0.42, 4);
  const box = new THREE.BoxGeometry(1, 1, 1);
  switch (style) {
    case "sidePart": { // H01: smooth swept cap sitting low on the forehead, lower on one side, short pointed sideburns
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.75 });
      // hairline: high over the forehead (tilted back), lower at the back; tilted sideways so one side sits lower
      const dome = new THREE.SphereGeometry(0.71, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
      add(grp, dome, smooth, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 0.86, 1.03]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [0.22, 1.0, 0.34], [0, 0, -0.3], [1.25, 0.5, 1]); // the swept fringe bulge
      for (const sx of [-1, 1]) add(grp, spike, smooth, [sx * 0.59, 0.72, 0.1], [Math.PI, 0, 0], [0.3, 0.6, 0.8]);
      break;
    }
    case "bob": // H02: shoulder-length straight bob with a straight fringe
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.42, -0.34], [0, 0, 0], [1.34, 1.05, 0.66]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.45, 0], [0, 0, 0], [0.16, 1.0, 0.9]);
      add(grp, box, mat, [0, 0.98, 0.52], [0, 0, 0], [1.1, 0.2, 0.16]);
      break;
    case "long": // H03: long layered hair, one thick lock in front of the shoulder
      add(grp, cap(R + 0.04, 0.48), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.1, -0.4], [0.08, 0, 0], [1.4, 1.9, 0.6]);
      add(grp, box, mat, [0.62, 0.0, 0.2], [0, 0, 0.08], [0.34, 1.8, 0.4]);
      add(grp, box, mat, [-0.62, 0.45, 0.05], [0, 0, 0], [0.18, 1.0, 0.8]);
      add(grp, spike, mat, [0.2, 0.98, 0.5], [1.75, 0, 0.9], [1.1, 1.1, 0.6]);
      break;
    case "ponytail": // H04
      add(grp, cap(R + 0.02, 0.46), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.65, -0.3], [0, 0, 0], [1.3, 0.6, 0.7]);
      add(grp, box, mat, [0.5, -0.1, -0.2], [0, 0, 0.12], [0.36, 1.7, 0.36]);
      break;
    case "tufts": // H05
      add(grp, cap(R, 0.36), mat, [0, 0.92, 0]);
      for (let i = 0; i < 6; i++) add(grp, spike, mat, [Math.cos(i * 1.05) * 0.36, 1.2, Math.sin(i * 1.05) * 0.36], [Math.sin(i) * 0.5, 0, Math.cos(i * 2) * 0.5], [0.8, 0.7, 0.8]);
      break;
    case "bun": // H06
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [0, 1.42, -0.1]);
      break;
    case "curly": // H07
      for (let i = 0; i < 9; i++) add(grp, new THREE.IcosahedronGeometry(0.3, 0), mat, [Math.cos(i * 0.7) * 0.42 * (i < 8 ? 1 : 0), 0.95 + (i % 3) * 0.13, Math.sin(i * 0.7) * 0.42 * (i < 8 ? 1 : 0) - 0.05]);
      break;
    case "spikyTop": // H08
      add(grp, cap(R, 0.3), mat, [0, 0.92, 0]);
      for (let i = 0; i < 7; i++) add(grp, spike, mat, [Math.cos(i * 0.9) * 0.3, 1.32, Math.sin(i * 0.9) * 0.3], [0, i, 0], [0.9, 1.3, 0.9]);
      break;
    case "rainHat": // a domed hat with a wide brim, lower at the back
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.6, 20), mat, [0, 0.8, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.42, R + 0.5, 0.09, 24), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      break;
    case "backwardsCap": { // Empire Studios (Brian): baseball cap worn backwards, high on the head, over messy swept hair
      // hair = a dome under the cap + locks placed root-to-tip: a fringe swept to one side over the forehead (tips stay
      // above y 0.88: the brows are at ~0.86), longer locks over the ears, a tousled row at the nape under the peak.
      const light = new THREE.MeshStandardMaterial({ color: new THREE.Color(color).offsetHSL(0, 0, 0.08), roughness: 0.75, flatShading: true });
      const dark = new THREE.MeshStandardMaterial({ color: new THREE.Color(color).offsetHSL(0, 0, -0.04), roughness: 0.8, flatShading: true, side: THREE.DoubleSide });
      add(grp, new THREE.SphereGeometry(0.66, 18, 8, 0, Math.PI * 2, 0, Math.PI / 2), dark, [0, 0.86, 0.01], [-0.1, 0, 0], [1.02, 0.62, 1.05]);
      add(grp, new THREE.CylinderGeometry(0.652, 0.63, 0.42, 20, 1, true, Math.PI * 0.42, Math.PI * 1.16), dark, [0, 0.8, 0]);
      const cone = new THREE.ConeGeometry(1, 1, 4), up = new THREE.Vector3(0, 1, 0);
      const lockAt = (root: [number, number, number], tip: [number, number, number], r: number, m: THREE.Material) => {
        const a = new THREE.Vector3(...root), b = new THREE.Vector3(...tip), d = b.clone().sub(a), len = d.length();
        const mesh = new THREE.Mesh(cone, m);
        mesh.position.copy(a.add(b).multiplyScalar(0.5));
        mesh.quaternion.setFromUnitVectors(up, d.normalize());
        mesh.scale.set(r, len, r * 0.55);
        mesh.castShadow = true;
        grp.add(mesh);
      };
      const at = (ang: number, r: number, y: number): [number, number, number] => [Math.sin(ang) * r, y, Math.cos(ang) * r];
      const jit = (i: number) => Math.sin(i * 12.9898 + 4.1) * 0.5; // fixed per lock, no randomness
      for (let i = 0; i < 8; i++) { // fringe, swept toward the viewer's left
        const ang = -0.95 + (1.9 * i) / 7, edge = Math.abs(ang) / 0.95;
        lockAt(at(ang + 0.12, 0.65, 1.1), at(ang - 0.26, 0.7, 0.925 - edge * 0.09 + jit(i) * 0.02), 0.1, i % 2 ? light : mat);
      }
      for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { // over the ears
        const ang = sx * (1.15 + i * 0.24);
        lockAt(at(ang, 0.65, 1.08), at(ang + sx * 0.1, 0.7, 0.66 + jit(i + sx * 5) * 0.08), 0.15, i % 2 ? mat : light);
      }
      for (let i = 0; i < 9; i++) { // nape
        const ang = 2.15 + (1.98 * i) / 8;
        lockAt(at(ang, 0.64, 1.05), at(ang + jit(i) * 0.2, 0.7, 0.56 + jit(i + 3) * 0.08), 0.16, i % 2 ? light : mat);
      }
      // the cap: rounded crown, band, button, peak sticking out behind, back strap with a gold buckle over the forehead
      const hatColor = opts.hat ?? "#5a24a0";
      const hatMat = new THREE.MeshStandardMaterial({ color: hatColor, roughness: 0.85 });
      const CROWN_Y = 1.06, CROWN: [number, number, number] = [1, 0.66, 1.02];
      add(grp, new THREE.SphereGeometry(0.685, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2), hatMat, [0, CROWN_Y, 0], [0, 0, 0], CROWN);
      add(grp, new THREE.CylinderGeometry(0.69, 0.69, 0.11, 28), hatMat, [0, 1.09, 0]);
      add(grp, new THREE.SphereGeometry(0.07, 10, 6), hatMat, [0, 1.51, 0], [0, 0, 0], [1, 0.45, 1]);
      const peak = new THREE.CylinderGeometry(0.62, 0.62, 0.05, 24, 1, false, Math.PI * 0.5, Math.PI);
      add(grp, peak, hatMat, [0, 1.06, -0.4], [0.1, 0, 0], [1.02, 1, 1.15]);
      const strapMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(hatColor).offsetHSL(0, 0, -0.08), roughness: 0.85 });
      add(grp, box, strapMat, [0, 1.11, 0.675], [-0.08, 0, 0], [0.44, 0.08, 0.04]);
      const gold = new THREE.MeshStandardMaterial({ color: opts.logo?.color ?? "#e8b02c", roughness: 0.45, metalness: 0.3 });
      add(grp, box, gold, [0, 1.11, 0.695], [-0.08, 0, 0], [0.13, 0.12, 0.04]);
      if (opts.logo) {
        const logo = opts.logo;
        // decals are pieces of a sphere just outside the crown, so the print follows the curve of the cap
        const decal = (phiMid: number, phiHalf: number, th0: number, th1: number) => {
          const g = new THREE.SphereGeometry(0.692, 16, 8, phiMid - phiHalf, phiHalf * 2, th0, th1 - th0);
          const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: monogramTexture(logo.text, logo.color, logo.outline), transparent: true, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
          m.position.set(0, CROWN_Y, 0); m.scale.set(...CROWN);
          grp.add(m);
        };
        decal(Math.PI * 1.5, 0.62, 0.42, 1.3); // front panel, now at the back of the head
        decal(Math.PI * 0.5, 0.26, 0.78, 1.2); // small, above the snapback
      }
      break;
    }
    case "bakerHat":
      add(grp, new THREE.CylinderGeometry(R + 0.04, R + 0.06, 0.9, 20), mat, [0, 1.05, 0]);
      add(grp, new THREE.SphereGeometry(R + 0.2, 20, 12), mat, [0, 1.5, 0]);
      break;
    case "beanie": // H11
      mat.flatShading = false;
      add(grp, cap(R + 0.03, 0.62, 20), mat, [0, 0.78, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.2, 20), mat, [0, 0.82, 0]);
      break;
  }
  return grp;
};

/** a serif monogram (e.g. "ES"), each letter a little lower than the one before, as on the Empire Studios logo */
const monoCache = new Map<string, THREE.Texture>();
export const drawMonogram = (g: CanvasRenderingContext2D, text: string, cx: number, cy: number, h: number, color: string, outline?: string) => {
  g.save();
  g.font = `bold ${Math.round(h)}px Georgia, "Times New Roman", "DejaVu Serif", "Liberation Serif", serif`;
  g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
  const adv = h * 0.56, n = text.length;
  for (let i = 0; i < n; i++) {
    const x = cx + (i - (n - 1) / 2) * adv, y = cy + (i - (n - 1) / 2) * h * 0.16;
    if (outline) { g.strokeStyle = outline; g.lineWidth = h * 0.09; g.strokeText(text[i], x, y); }
    g.fillStyle = color; g.fillText(text[i], x, y);
  }
  g.restore();
};
export const monogramTexture = (text: string, color: string, outline?: string) => {
  const key = text + color + (outline ?? "");
  let t = monoCache.get(key);
  if (!t) {
    const c = document.createElement("canvas");
    c.width = 256; c.height = 154;
    drawMonogram(c.getContext("2d")!, text, 128, 77, 118, color, outline);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    monoCache.set(key, t);
  }
  return t;
};
