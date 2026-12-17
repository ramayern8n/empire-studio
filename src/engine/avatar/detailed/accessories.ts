// Things worn over the clothes in the detailed model. Studs, origin at the floor, facing +z; added to the chest group.
import * as THREE from "three";
import { matte, mesh, rblock, shade, type V3 } from "./shapes";

/** over-ear headphones hung round the neck: a padded band behind the neck and the two ear cups resting on the chest */
/** a pendant on a cord: a silver frame holding a glowing gem, hanging on the chest */
export const buildPendant = (gem: string) => {
  const grp = new THREE.Group(), cord = matte({ color: "#1a1a1d", roughness: 0.7 }), silver = matte({ color: "#c9ced6", roughness: 0.28, metalness: 0.75 });
  const pts: V3[] = [[-0.34, 3.86, -0.1], [-0.3, 3.78, 0.3], [-0.16, 3.52, 0.5], [0, 3.28, 0.55], [0.16, 3.52, 0.5], [0.3, 3.78, 0.3], [0.34, 3.86, -0.1]];
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), 40, 0.014, 6), cord);
  const z = 0.55;
  mesh(grp, rblock(0.34, 0.52, 0.06, 0.04), silver, [0, 3.16, z]);
  mesh(grp, rblock(0.23, 0.4, 0.03, 0.025), matte({ color: "#2b2f38", roughness: 0.4, metalness: 0.5 }), [0, 3.16, z + 0.03]);
  mesh(grp, rblock(0.19, 0.34, 0.04, 0.03), matte({ color: gem, roughness: 0.15, emissive: new THREE.Color(gem), emissiveIntensity: 0.55 }), [0, 3.16, z + 0.05]);
  mesh(grp, new THREE.TorusGeometry(0.03, 0.01, 6, 12), silver, [0, 3.45, z - 0.01]);
  return grp;
};

export const buildHeadphones = (color: string) => {
  const grp = new THREE.Group();
  const shell = matte({ color, roughness: 0.42, metalness: 0.12 }), pad = matte({ color: shade(color, 0.04), roughness: 0.92 });
  const rim = matte({ color: shade(color, 0.16), roughness: 0.35, metalness: 0.5 }), inner = matte({ color: shade(color, -0.02), roughness: 0.8 });
  const BY = 4.0, RX = 0.64, RZ = 0.52, CZ = -0.03;
  const around: V3[] = [];
  for (let i = 0; i <= 36; i++) { const a = Math.PI - 0.42 + (i / 36) * (Math.PI + 0.84); around.push([RX * Math.cos(a), BY, CZ + RZ * Math.sin(a)]); }
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(around.map((p) => new THREE.Vector3(...p))), 72, 0.115, 12), shell);
  for (const s of [-1, 1]) {
    const cup = new THREE.Group();
    cup.position.set(s * 0.54, 3.58, 0.52);
    cup.rotation.set(0, s * 0.3, 0);
    const body = mesh(cup, new THREE.CylinderGeometry(0.33, 0.33, 0.24, 32), shell, [0, 0, 0], [Math.PI / 2, 0, 0]);
    body.scale.set(1, 1, 1.08);
    mesh(cup, new THREE.TorusGeometry(0.27, 0.075, 12, 32), pad, [0, 0, 0.125]);           // ear cushion on the face that shows
    mesh(cup, new THREE.CylinderGeometry(0.235, 0.235, 0.06, 28), pad, [0, 0, 0.15], [Math.PI / 2, 0, 0]);
    mesh(cup, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 28), rim, [0, 0, -0.13], [Math.PI / 2, 0, 0]); // metal plate on the outer face
    grp.add(cup);
    // yoke from the band down to the cup
    const yoke = [new THREE.Vector3(s * RX * Math.cos(0.42) * 0.99, BY, CZ + RZ * Math.sin(0.42)), new THREE.Vector3(s * 0.6, 3.9, 0.36), new THREE.Vector3(s * 0.56, 3.9, 0.46)];
    mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(yoke), 10, 0.075, 10), shell);
  }
  return grp;
};

/** a baby bib: a rounded pad over the chest with a trim, a strap round the neck and a small round print */
export const buildBib = (color: string) => {
  const grp = new THREE.Group(), cloth = matte({ color, roughness: 0.85 }), trim = matte({ color: shade(color, -0.35), roughness: 0.8 }), dot = matte({ color: "#e0453a", roughness: 0.7 });
  mesh(grp, rblock(1.55, 1.45, 0.1, 0.12), trim, [0, 2.78, 0.575]);
  mesh(grp, rblock(1.4, 1.3, 0.1, 0.1), cloth, [0, 2.78, 0.6]);
  mesh(grp, new THREE.CylinderGeometry(0.3, 0.3, 0.05, 24), dot, [0, 2.78, 0.665], [Math.PI / 2, 0, 0]);
  const strap: V3[] = [[-0.55, 3.45, 0.55], [-0.5, 3.9, 0.3], [0, 4.05, -0.1], [0.5, 3.9, 0.3], [0.55, 3.45, 0.55]];
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(strap.map((p) => new THREE.Vector3(...p))), 30, 0.05, 6), trim);
  return grp;
};

/** a police cap: a flared saucer crown on a band, a black peak, a gold badge. Sits on the head (origin at the chin, +z = the face) */
export const buildPoliceCap = (color: string) => {
  const grp = new THREE.Group(), cloth = matte({ color, roughness: 0.85 }), dark = matte({ color: "#15161c", roughness: 0.45, metalness: 0.15 }), gold = matte({ color: "#e8b02c", roughness: 0.35, metalness: 0.55 });
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.74, 0.76, 0.34, 32), dark); band.position.set(0, 1.12, -0.02); band.scale.z = 0.93; band.castShadow = true; grp.add(band);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.74, 0.3, 32), cloth); body.position.set(0, 1.4, -0.02); body.scale.z = 0.95; body.castShadow = true; grp.add(body);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.8, 0.12, 32), cloth); top.position.set(0, 1.6, -0.02); top.scale.z = 0.98; top.castShadow = true; grp.add(top);
  mesh(grp, rblock(0.92, 0.05, 0.5, 0.02), dark, [0, 1.0, 0.8], [0.18, 0, 0]);          // the peak
  mesh(grp, new THREE.CylinderGeometry(0.16, 0.16, 0.05, 6), gold, [0, 1.4, 0.77], [Math.PI / 2, 0, 0]);  // the badge
  mesh(grp, rblock(0.08, 0.08, 0.04, 0.01), gold, [0.3, 1.12, 0.71]);                    // chin-strap button
  return grp;
};

/** a police badge: a gold shield with a darker inner shield and a star, pinned on the wearer's right of the chest (screen left) */
export const buildPoliceBadge = (color: string) => {
  const grp = new THREE.Group(), gold = matte({ color, roughness: 0.28, metalness: 0.7 }), inner = matte({ color: shade(color, -0.3), roughness: 0.4, metalness: 0.5 });
  const shield = (w: number, h: number, depth: number) => {
    const sh = new THREE.Shape(); sh.moveTo(-w / 2, h / 2); sh.lineTo(w / 2, h / 2); sh.lineTo(w / 2, -h * 0.1); sh.quadraticCurveTo(w / 2, -h / 2, 0, -h / 2); sh.quadraticCurveTo(-w / 2, -h / 2, -w / 2, -h * 0.1); sh.closePath();
    const g = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 }); return g;
  };
  const x = -0.55, y = 3.0, z = 0.6;
  mesh(grp, shield(0.5, 0.6, 0.03), gold, [x, y, z]);
  mesh(grp, shield(0.38, 0.47, 0.03), inner, [x, y - 0.01, z + 0.04]);
  const star = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.07 : 0.17, a = Math.PI / 2 + (i * Math.PI) / 5; const px = Math.cos(a) * r, py = Math.sin(a) * r; if (i) star.lineTo(px, py); else star.moveTo(px, py); } star.closePath();
  mesh(grp, new THREE.ExtrudeGeometry(star, { depth: 0.02, bevelEnabled: false }), gold, [x, y + 0.02, z + 0.08]);
  return grp;
};
