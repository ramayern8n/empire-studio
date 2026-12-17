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

/** the cartoon lump of a knock on the head: a shiny rounded knob with a white gleam, origin at its base */
export const buildBump = (color: string) => {
  const grp = new THREE.Group(), skin = matte({ color, roughness: 0.4, emissive: new THREE.Color(color), emissiveIntensity: 0.18 });
  mesh(grp, new THREE.SphereGeometry(0.27, 24, 16), skin, [0, 0.14, 0], [0, 0, 0], [1, 1.15, 1]);
  mesh(grp, new THREE.TorusGeometry(0.27, 0.07, 10, 28), skin, [0, 0.03, 0], [Math.PI / 2, 0, 0]);
  mesh(grp, new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: "#fff2ee" }), [0.09, 0.3, 0.2]);
  return grp;
};

/** after a blast: black smudges round the face and singed tufts sticking out on top; origin at the chin */
export const buildSoot = (w: number, h: number, d: number) => {
  const grp = new THREE.Group(), black = matte({ color: "#17100e", roughness: 1 }), tip = matte({ color: "#3a2a24", roughness: 1 });
  for (const [x, y, r] of [[-0.52, 0.28, 0.13], [0.5, 0.36, 0.1], [0.44, 1.02, 0.14], [-0.4, 1.08, 0.09], [0.12, 0.1, 0.09]]) {
    const s = mesh(grp, new THREE.SphereGeometry(r, 14, 10), black, [x, y, d / 2 - 0.01]); s.scale.set(1.5, 1, 0.16);
  }
  for (let i = 0; i < 16; i++) {
    const x = ((i % 8) / 7 - 0.5) * w * 0.95, z = (i < 8 ? 0.22 : -0.18) * d, len = 0.34 + ((i * 7) % 5) * 0.08;
    mesh(grp, new THREE.ConeGeometry(0.085, len, 6), i % 3 ? black : tip, [x, h + 0.14 + len / 2, z], [((i * 5) % 7 - 3) * 0.12, 0, -x * 0.8 + ((i * 3) % 5 - 2) * 0.12]);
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

/** a round scalloped bib with a yellow fish print (funny-remix baby and fish). Origin: the middle of its top edge, facing +z */
export const buildFishBib = (color: string) => {
  const grp = new THREE.Group(), edge = matte({ color: "#3f8fd0", roughness: 0.8 }), cloth = matte({ color, roughness: 0.85, emissive: new THREE.Color(color), emissiveIntensity: 0.1 });
  const yellow = matte({ color: "#ffb81f", roughness: 0.6, emissive: new THREE.Color("#ffb81f"), emissiveIntensity: 0.15 }), ink = matte({ color: "#1a0a14" });
  const half = (r: number, wave: number) => {
    const s = new THREE.Shape(); s.moveTo(-r, 0.12);
    for (let i = 0; i <= 48; i++) { const t = Math.PI + (i / 48) * Math.PI, k = r * (1 + wave * Math.abs(Math.sin((i * Math.PI) / 6))); s.lineTo(Math.cos(t) * k, Math.sin(t) * k * 0.95); }
    s.lineTo(r, 0.12); s.quadraticCurveTo(0, -0.34, -r, 0.12);
    return s;
  };
  const flat = (s: THREE.Shape, m: THREE.Material, z: number, d: number) => mesh(grp, new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2, curveSegments: 24 }), m, [0, 0, z]);
  flat(half(0.62, 0.07), edge, 0, 0.03);
  flat(half(0.53, 0), cloth, 0.03, 0.04);
  mesh(grp, new THREE.SphereGeometry(0.13, 20, 14), yellow, [-0.03, -0.38, 0.09], [0, 0, 0], [1.25, 0.85, 0.3]);
  flat(new THREE.Shape([new THREE.Vector2(0.1, -0.38), new THREE.Vector2(0.26, -0.27), new THREE.Vector2(0.26, -0.49)]), yellow, 0.08, 0.01);
  mesh(grp, new THREE.SphereGeometry(0.024, 8, 6), ink, [-0.11, -0.36, 0.13]);
  return grp;
};

/** a short beard: stubble-like tufts along the jaw, up the sides and a small point on the chin, plus a thin moustache
 *  high above the mouth; the mouth stays clear. Origin at the chin */
export const buildBeard = (color: string, w: number, h: number, d: number) => {
  const grp = new THREE.Group(), hair = matte({ color, roughness: 1 }), light = matte({ color: shade(color, 0.09), roughness: 1 });
  let i = 0;
  const puff = (x: number, y: number, z: number, r: number) => { const m = mesh(grp, new THREE.IcosahedronGeometry(r, 0), i++ % 3 ? hair : light, [x, y, z], [i * 1.3, i * 2.1, 0]); m.scale.set(1, 1, 0.45); };
  for (let k = -9; k <= 9; k++) { const x = (k / 9) * w * 0.42, t = 1 - (k / 9) ** 2; puff(x, 0.07, d / 2, 0.075); puff(x * 0.55, -0.01 - 0.05 * t, d / 2 - 0.03, 0.06 + 0.02 * t); }
  for (const s of [-1, 1]) for (let k = 0; k < 9; k++) { puff(s * (w * 0.42 + 0.01), 0.1 + k * 0.065, d / 2 - 0.01, 0.07 - k * 0.003); puff(s * (w / 2 - 0.01), 0.08 + k * 0.085, d / 2 - 0.2, 0.065); }
  return grp;
};

/** round spectacles just in front of the face: two rims, a bridge and arms back along the sides. `w` x `d` = head block, origin at the head's base */
export const buildGlasses = (color: string, w: number, d: number) => {
  const grp = new THREE.Group(), frame = matte({ color, roughness: 0.3, metalness: 0.6 });
  const z = d / 2 + 0.06, y = 0.62, x = 0.165, r = 0.142;
  for (const s of [-1, 1]) {
    mesh(grp, new THREE.TorusGeometry(r, 0.02, 10, 36), frame, [s * x, y, z]).scale.set(1.08, 1, 1);
    const arm: V3[] = [[s * (x + r * 1.08), y + 0.03, z], [s * (w / 2 + 0.035), y + 0.05, d / 2 - 0.1], [s * (w / 2 + 0.035), y + 0.02, -0.05]];
    mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arm.map((p) => new THREE.Vector3(...p))), 24, 0.016, 8), frame);
  }
  mesh(grp, new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(-x + r * 1.02, y + 0.02, z), new THREE.Vector3(0, y + 0.08, z + 0.02), new THREE.Vector3(x - r * 1.02, y + 0.02, z)), 12, 0.016, 8), frame);
  return grp;
};

/** a sports headband: a rounded ring round the top of the head block (`w` x `d`, corner `r`) */
export const buildHeadband = (color: string, w: number, d: number, r: number, y: number) => {
  const ring = (x: number, z: number, rad: number, p: THREE.Path) => {
    p.moveTo(-x + rad, -z); p.lineTo(x - rad, -z); p.quadraticCurveTo(x, -z, x, -z + rad); p.lineTo(x, z - rad); p.quadraticCurveTo(x, z, x - rad, z);
    p.lineTo(-x + rad, z); p.quadraticCurveTo(-x, z, -x, z - rad); p.lineTo(-x, -z + rad); p.quadraticCurveTo(-x, -z, -x + rad, -z);
  };
  const shape = new THREE.Shape(), hole = new THREE.Path();
  ring(w / 2 + 0.045, d / 2 + 0.045, r, shape); ring(w / 2 - 0.12, d / 2 - 0.12, r * 0.6, hole); shape.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(shape, { depth: 0.15, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2, curveSegments: 8 });
  g.rotateX(-Math.PI / 2); g.translate(0, y, 0);
  const m = new THREE.Mesh(g, matte({ color, roughness: 0.95 }));
  m.castShadow = true;
  return m;
};


/** Insulated food-delivery thermal backpack worn OVER Brian's purple ES jacket (origin at floor, added to chest). */
export const buildDeliveryPack = (color = "#f6b818") => {
  const grp = new THREE.Group();
  const packMat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.52, clearcoat: 0.14, clearcoatRoughness: 0.45 });
  const darkTrim = new THREE.MeshPhysicalMaterial({ color: "#1c1e24", roughness: 0.62 });
  const reflSilver = new THREE.MeshPhysicalMaterial({ color: "#dce4ee", roughness: 0.22, metalness: 0.72 });
  const buckle = new THREE.MeshPhysicalMaterial({ color: "#32363e", roughness: 0.38, metalness: 0.45 });

  const bx = 0, by = 3.16, bz = -0.84;
  mesh(grp, rblock(1.36, 1.48, 0.72, 0.14), packMat, [bx, by, bz]);
  mesh(grp, rblock(1.40, 0.24, 0.76, 0.09), packMat, [bx, by + 0.62, bz]);
  mesh(grp, rblock(1.42, 0.055, 0.78, 0.02), darkTrim, [bx, by + 0.49, bz]);
  const handlePts: V3[] = [[-0.24, by + 0.74, bz], [-0.18, by + 0.92, bz], [0.18, by + 0.92, bz], [0.24, by + 0.74, bz]];
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(handlePts.map((p) => new THREE.Vector3(...p))), 16, 0.042, 8), darkTrim);

  mesh(grp, rblock(1.14, 0.11, 0.04, 0.015), reflSilver, [bx, by - 0.52, bz - 0.365]);
  for (const sx of [-1, 1]) {
    mesh(grp, rblock(0.08, 0.56, 0.46, 0.03), darkTrim, [sx * 0.70, by - 0.26, bz]);
    mesh(grp, rblock(0.06, 0.10, 0.54, 0.02), reflSilver, [sx * 0.69, by + 0.18, bz]);
  }

  const cvs = document.createElement("canvas");
  cvs.width = 512; cvs.height = 512;
  const g = cvs.getContext("2d")!;
  g.fillStyle = color; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "#1b1d24";
  g.beginPath(); g.roundRect(56, 66, 400, 360, 44); g.fill();
  g.strokeStyle = "#fff5d6"; g.lineWidth = 10; g.stroke();
  g.fillStyle = "#f8be24";
  g.beginPath(); g.arc(256, 224, 96, 0, Math.PI, false); g.closePath(); g.fill();
  g.fillRect(148, 206, 216, 22);
  g.strokeStyle = "#fff5d6"; g.lineWidth = 12; g.lineCap = "round";
  for (const sx of [-48, 0, 48]) {
    g.beginPath(); g.moveTo(256 + sx, 186); g.quadraticCurveTo(256 + sx - 14, 152, 256 + sx + 8, 122); g.stroke();
  }
  g.fillStyle = "#ffffff"; g.font = "900 54px Arial"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("EXPRESS", 256, 368);
  const logoTex = new THREE.CanvasTexture(cvs);
  logoTex.colorSpace = THREE.SRGBColorSpace;
  const backPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(0.96, 0.96),
    new THREE.MeshPhysicalMaterial({ map: logoTex, roughness: 0.46, clearcoat: 0.1 })
  );
  backPanel.position.set(bx, by + 0.04, bz - 0.368);
  backPanel.rotation.y = Math.PI;
  grp.add(backPanel);

  for (const sx of [-1, 1]) {
    const strapPts: V3[] = [
      [sx * 0.56, by + 0.56, bz + 0.32],
      [sx * 0.64, 3.99, -0.20],
      [sx * 0.66, 3.97, 0.24],
      [sx * 0.68, 3.56, 0.52],
      [sx * 0.72, 2.94, 0.50],
      [sx * 0.76, 2.54, 0.08],
      [sx * 0.58, by - 0.54, bz + 0.32],
    ];
    mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(strapPts.map((p) => new THREE.Vector3(...p))), 40, 0.068, 8), darkTrim);
    mesh(grp, rblock(0.14, 0.16, 0.06, 0.02), buckle, [sx * 0.69, 3.12, 0.53]);
  }
  return grp;
};

/** Glossy red & silver police whistle held at the lips (origin at chin, added to head). */
export const buildWhistle = (color = "#df2924") => {
  const grp = new THREE.Group();
  const red = new THREE.MeshPhysicalMaterial({ color, roughness: 0.22, clearcoat: 0.85, clearcoatRoughness: 0.12 });
  const silver = new THREE.MeshPhysicalMaterial({ color: "#e0e6f0", roughness: 0.16, metalness: 0.88 });
  const cord = matte({ color: "#14161a", roughness: 0.8 });

  // Compact mouthpiece tucked neatly at lips (y = 0.27, well below nose & eyes!)
  mesh(grp, rblock(0.11, 0.08, 0.22, 0.025), silver, [0, 0.27, 0.67]);
  // Classic round pea-whistle chamber hanging slightly forward-down
  mesh(grp, new THREE.CylinderGeometry(0.13, 0.13, 0.15, 24), red, [0, 0.22, 0.82], [0, 0, Math.PI / 2]);
  // Subtle metallic silver side caps & split ring
  for (const s of [-1, 1]) mesh(grp, new THREE.CylinderGeometry(0.085, 0.085, 0.165, 18), silver, [0, 0.22, 0.82], [0, 0, Math.PI / 2]);
  mesh(grp, new THREE.TorusGeometry(0.042, 0.012, 8, 16), silver, [0, 0.20, 0.96], [0, Math.PI / 2, 0]);
  const lPts: V3[] = [[0, 0.16, 0.97], [0.05, -0.02, 0.86], [0.09, -0.22, 0.64]];
  mesh(grp, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(lPts.map((p) => new THREE.Vector3(...p))), 16, 0.012, 6), cord);
  return grp;
};

/** Sculpted satin headband with a cute puffy side ribbon bow & metallic gold center knot (origin at chin, added to head). */
export const buildHairBow = (color = "#6a2cb0") => {
  const grp = new THREE.Group();
  const ribbon = new THREE.MeshPhysicalMaterial({
    color,
    roughness: 0.34,
    metalness: 0.04,
    clearcoat: 0.38,
    clearcoatRoughness: 0.28,
    sheen: 0.35,
    sheenRoughness: 0.55,
    sheenColor: new THREE.Color(shade(color, 0.16)),
  });
  const ribbonDark = new THREE.MeshPhysicalMaterial({
    color: shade(color, -0.1),
    roughness: 0.4,
    clearcoat: 0.28,
  });
  const gold = new THREE.MeshPhysicalMaterial({
    color: "#fcaa00",
    roughness: 0.2,
    metalness: 0.82,
    clearcoat: 0.45,
  });

  // Sleek arched satin headband hugging just over the crown & behind the curtain bangs
  const bandPts: V3[] = [];
  for (let i = 0; i <= 28; i++) {
    const t = i / 28;
    const a = -Math.PI * 0.52 + t * Math.PI * 1.04; // side-to-side arch over top
    const x = Math.sin(a) * 0.77;
    const y = 0.72 + Math.cos(a) * 0.79;
    const z = 0.06 + Math.cos(a) * 0.07;
    bandPts.push([x, y, z]);
  }
  const bandGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bandPts.map((p) => new THREE.Vector3(...p))), 36, 0.055, 10);
  bandGeo.scale(1, 1, 1.45);
  mesh(grp, bandGeo, ribbon, [0, 0, 0]);

  // Cute sculpted double-loop puffy satin bow perched on the upper-left side (viewer's right = +x, or wearer's left = +x)
  const bow = new THREE.Group();
  bow.position.set(0.50, 1.38, 0.18);
  bow.rotation.set(-0.18, 0.24, -0.46);
  grp.add(bow);

  // Two puffed teardrop bow loops with soft inner folds
  for (const s of [-1, 1]) {
    const loop = new THREE.Mesh(new THREE.SphereGeometry(0.18, 22, 16), ribbon);
    loop.scale.set(1.38, 0.78, 0.56);
    loop.position.set(s * 0.21, 0.02, 0);
    loop.rotation.z = s * 0.18;
    bow.add(loop);

    // Inner crease dimple for plush ribbon volume
    const fold = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.055, 0.22, 12), ribbonDark);
    fold.rotation.z = Math.PI / 2 + s * 0.18;
    fold.position.set(s * 0.14, 0.015, 0.068);
    bow.add(fold);

    // Subtle fluttering satin tail hanging gently down-side
    const tailPts: V3[] = [
      [s * 0.04, -0.02, -0.02],
      [s * 0.12, -0.14, 0.02],
      [s * 0.19, -0.27, 0.0],
    ];
    const tGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tailPts.map((p) => new THREE.Vector3(...p))), 12, 0.042, 8);
    tGeo.scale(1.15, 1, 0.42);
    mesh(bow, tGeo, ribbonDark, [0, 0, 0]);
  }

  // Satin center knot wrapped with a glossy metallic gold Empire clasp!
  const knot = new THREE.Mesh(rblock(0.14, 0.16, 0.15, 0.05), ribbon);
  bow.add(knot);
  const goldBand = new THREE.Mesh(rblock(0.08, 0.175, 0.165, 0.032), gold);
  bow.add(goldBand);
  // Tiny glossy gold star-stud right in the middle of the bow
  const stud = new THREE.Mesh(new THREE.SphereGeometry(0.045, 14, 10), gold);
  stud.scale.set(1.1, 1.1, 0.6);
  stud.position.set(0, 0, 0.085);
  bow.add(stud);

  grp.traverse((o) => { o.castShadow = false; });
  return grp;
};

/** Sculpted Pixar-style bushy master walrus mustache + neat chin goatee (origin at chin, leaves eyes 100% clear!). */
export const buildMustache = (color = "#eceae4") => {
  const grp = new THREE.Group();
  const hair = new THREE.MeshPhysicalMaterial({
    color,
    roughness: 0.62,
    metalness: 0.0,
    sheen: 0.25,
    sheenRoughness: 0.65,
    sheenColor: new THREE.Color("#ffffff"),
  });
  const shadowHair = new THREE.MeshPhysicalMaterial({
    color: shade(color, -0.09),
    roughness: 0.68,
    metalness: 0.0,
  });

  // Twin sweeping walrus mustache arches curving cleanly over the upper lip & down around mouth corners
  for (const s of [-1, 1]) {
    const pts: V3[] = [
      [s * 0.02, 0.42, 0.625],
      [s * 0.14, 0.41, 0.642],
      [s * 0.26, 0.34, 0.630],
      [s * 0.33, 0.23, 0.605],
      [s * 0.32, 0.14, 0.580],
    ];
    const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)));
    const geo = new THREE.TubeGeometry(curve, 24, 0.088, 12, false);
    const pos = geo.getAttribute("position");
    // Taper gently at center bridge & tips for sculpted organic Pixar mustache volume
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i);
      const t = Math.min(1, Math.max(0, Math.abs(x) / 0.34));
      const scaleZ = 0.68;
      pos.setZ(i, 0.59 + (pos.getZ(i) - 0.59) * scaleZ);
      if (y < 0.20) pos.setX(i, x * (0.94 + 0.06 * (1 - t)));
    }
    geo.computeVertexNormals();
    mesh(grp, geo, hair, [0, 0, 0]);
    // Soft rounded tip cap at the bottom of each handlebar
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.068, 14, 10), hair);
    tip.position.set(s * 0.315, 0.14, 0.592);
    tip.scale.set(0.95, 1.15, 0.68);
    grp.add(tip);
  }
  // Center plush mustache bridge pad
  const center = new THREE.Mesh(new THREE.SphereGeometry(0.095, 16, 12), hair);
  center.position.set(0, 0.415, 0.628);
  center.scale.set(1.25, 0.85, 0.58);
  grp.add(center);

  // Neat rounded chin goatee beard beneath the lower lip (matches wise martial-arts grandpa!)
  const chin = new THREE.Mesh(new THREE.SphereGeometry(0.175, 18, 14), shadowHair);
  chin.position.set(0, 0.115, 0.585);
  chin.scale.set(1.38, 0.78, 0.52);
  grp.add(chin);
  const chinLower = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), hair);
  chinLower.position.set(0, 0.045, 0.555);
  chinLower.scale.set(1.25, 0.68, 0.58);
  grp.add(chinLower);

  grp.traverse((o) => { o.castShadow = false; });
  return grp;
};
