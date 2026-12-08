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
