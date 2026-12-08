// Body of the detailed model: rounded blocks with clothes built in relief (jacket flaps, collar, ribbing, snaps,
// pockets, cuffs, hands, two-part legs and chunky sneakers). Studs, feet at y = 0, facing +z, "L" = +x.
import * as THREE from "three";
import type { CharacterDef } from "../../../schema/cast";
import { buildOtherTorso, creases, ribMat, sleeveCloth, twillCloth } from "./torsos";
import { canvasTex, cloth, grain, initials, matte, paintInitials, mesh, rblock, ribbon, shade, skinMat, type V3 } from "./shapes";

/** joints and sizes, measured on the reference and scaled so that the face sits where the classic face does */
export const RIG = { hip: { x: 0.42, y: 2.35 }, shoulder: { x: 0.8, y: 3.72 }, head: 3.92, hand: [0.44, -1.76] as [number, number], armRoll: 7, legRoll: 2.8 };
const TOP = 3.93, TORSO_W = 1.6, TORSO_D = 0.86, HEM = 0.23;
const SHIRT: [number, number] = [-0.2, 0.235]; // the tee between the two halves of the jacket

type Varsity = Extract<CharacterDef["outfit"]["torso"], { kind: "varsity" }>;

/** ribbed trim with two stripes of the jacket colour running along u */
const ribbed = (trim: string, stripe: string, key: string, gap?: [number, number, string]) =>
  matte({ roughness: 0.85, map: canvasTex(`rib${trim}${stripe}${key}`, 512, 128, (g) => {
    g.fillStyle = trim; g.fillRect(0, 0, 512, 128);
    g.fillStyle = stripe; g.fillRect(0, 34, 512, 20); g.fillRect(0, 76, 512, 20);
    g.fillStyle = "rgba(0,0,0,0.06)"; for (let x = 0; x < 512; x += 9) g.fillRect(x, 0, 3, 128);
    if (gap) { g.fillStyle = gap[2]; g.fillRect(gap[0] * 512, 0, (gap[1] - gap[0]) * 512, 128); }
    grain(g, 512, 128, 0.03);
  }) });

export const buildDetailedTorso = (def: CharacterDef) => {
  if (def.outfit.torso.kind !== "varsity") return buildOtherTorso(def, { hipY: RIG.hip.y, top: TOP, w: TORSO_W, d: TORSO_D });
  const grp = new THREE.Group();
  const p = def.outfit.torso, color = p.color;
  const v = p.kind === "varsity" ? (p as Varsity) : undefined;
  const trim = v?.trim ?? "#f4eee4", tee = v?.strip ?? color, gold = v?.buttons ?? "#f2b82e";
  const h = TOP - RIG.hip.y, midY = RIG.hip.y + h / 2;
  const jacket = cloth(color, "jacket", 512, 512);
  const back = v?.backLetters
    ? cloth(color, "back" + JSON.stringify(v.backLetters), 512, 512, (g) => {
        const l = v.backLetters!;
        paintInitials(g, l.text, 260, 223, 200, l.outline ?? "#7a5210", l.outline ?? "#7a5210"); // shadow under the embroidery
        paintInitials(g, l.text, 256, 214, 200, l.color, shade(l.color, -0.16));
      })
    : jacket;
  // the core block: its front is the tee
  mesh(grp, rblock(TORSO_W, h, TORSO_D, 0.075), [jacket, jacket, jacket, jacket, v ? cloth(tee, "tee") : jacket, back], [0, midY, 0]);
  if (!v) return grp;

  const front = TORSO_D / 2;
  const edge = matte({ color: shade(color, -0.045), roughness: 0.85 });
  const goldM = matte({ color: gold, roughness: 0.34, metalness: 0.42 });
  const trimM = cloth(trim, "trim");
  // the two halves of the open jacket stand proud of the tee
  for (const [x0, x1] of [[-TORSO_W / 2 + 0.012, SHIRT[0]], [SHIRT[1], TORSO_W / 2 - 0.012]]) {
    const w = x1 - x0, ph = h - HEM - 0.03;
    mesh(grp, rblock(w, ph, 0.07, 0.025), jacket, [(x0 + x1) / 2, RIG.hip.y + HEM + ph / 2, front + 0.015]);
    const inner = x1 === SHIRT[0] ? x1 - 0.1 : x0 + 0.1; // stitched placket along the opening
    mesh(grp, rblock(0.012, ph - 0.04, 0.012, 0.005), edge, [inner, RIG.hip.y + HEM + ph / 2, front + 0.052]);
  }
  // ribbed hem: round the sides and back, split at the front so the tee shows
  const hw = TORSO_W + 0.045, gap: [number, number, string] = [0.5 + SHIRT[0] / hw, 0.5 + SHIRT[1] / hw, tee];
  const hemSide = ribbed(trim, color, "side"), hemTop = matte({ color: trim });
  mesh(grp, rblock(hw, HEM, TORSO_D + 0.045, 0.05), [hemSide, hemSide, hemTop, hemTop, ribbed(trim, color, "front" + tee, gap), hemSide], [0, RIG.hip.y + HEM / 2, 0]);
  for (const x of [SHIRT[0] - 0.05, SHIRT[1] + 0.05]) mesh(grp, rblock(0.1, HEM + 0.012, 0.05, 0.015), cloth(color, "placket"), [x, RIG.hip.y + HEM / 2, front + 0.032]);

  const snap = (x: number, y: number, r: number, z = front + 0.068) => mesh(grp, new THREE.SphereGeometry(r, 18, 12), goldM, [x, y, z], [0, 0, 0], [1, 1, 0.55]);
  for (const y of [3.59, 3.27, 2.94, 2.64]) snap(SHIRT[0] - 0.055, y, 0.047);
  snap(SHIRT[0] - 0.055, RIG.hip.y + 0.12, 0.047, front + 0.072);
  for (const y of [RIG.hip.y + 0.155, RIG.hip.y + 0.07]) snap(SHIRT[1] + 0.05, y, 0.024, front + 0.07);
  // slanted welt pockets
  for (const s of [-1, 1]) mesh(grp, rblock(0.098, 0.37, 0.045, 0.018), trimM, [s < 0 ? -0.465 : 0.535, 2.86, front + 0.062], [0, 0, s * 0.56]);
  if (v.letters) { // embroidered initials on the chest: a dark layer under a bright one
    const l = v.letters;
    for (const [dx, dy, z, color2, outline] of [[0.008, -0.012, 0.055, l.outline ?? "#7a5210", l.outline ?? "#7a5210"], [0, 0, 0.068, l.color, shade(l.color, -0.15)]] as const) {
      const m = mesh(grp, new THREE.PlaneGeometry(0.54, 0.54 * (154 / 256)), matte({ map: initials(l.text, color2, outline), transparent: true, roughness: 0.55, depthWrite: false }), [0.52 + dx, 3.43 + dy, front + z]);
      m.castShadow = false;
    }
  }
  // standing striped collar: up from the opening, round the back of the neck, down the other side
  const path: V3[] = [[-0.19, 3.7, front + 0.06], [-0.34, 3.86, front + 0.07], [-0.52, 3.975, 0.27], [-0.55, 3.99, -0.18], [-0.36, 3.985, -0.455], [0, 3.975, -0.5], [0.36, 3.985, -0.455], [0.56, 3.99, -0.18], [0.54, 3.975, 0.27], [0.37, 3.86, front + 0.07], [0.215, 3.7, front + 0.06]];
  const out: V3[] = [[0, 0.15, 1], [-0.1, 0.45, 1], [-0.45, 1, 0.5], [-0.55, 1, -0.2], [-0.25, 0.8, -0.75], [0, 0.55, -1], [0.25, 0.8, -0.75], [0.55, 1, -0.2], [0.45, 1, 0.5], [0.1, 0.45, 1], [0, 0.15, 1]];
  mesh(grp, ribbon(path, out, 0.19, 0.08, 96), ribbed(trim, color, "collar"));
  return grp;
};

/** height of the elbow joint with the arm hanging */
export const ELBOW = 2.99;
export type ArmParts = { upper: THREE.Group; fore: THREE.Group; thumb: THREE.Object3D; finger: THREE.Object3D };

/**
 * One arm in two parts. `upper` hangs from the shoulder joint, centred on the arm's own axis; `fore` is the forearm
 * with the hand, pivoting at the elbow (already placed inside `upper`). The thumb and the index finger are hidden
 * until a gesture asks for them.
 */
export const buildDetailedArm = (def: CharacterDef, sx: 1 | -1): ArmParts => {
  const upper = new THREE.Group(), fore = new THREE.Group(), s = def.outfit.sleeves ?? { color: def.outfit.torso.color };
  const y = (world: number) => world - RIG.shoulder.y, f = (world: number) => world - ELBOW, skin = skinMat(def.skin);
  const len = s.length ?? 1, handTop = 2.5;
  const sleeveTo = TOP - (TOP - handTop) * Math.min(1, len / 0.8);
  const fabric = cloth(s.color, "sleeve", 256, 512);
  const upTo = Math.max(sleeveTo, ELBOW - 0.07);
  const long = sleeveTo < ELBOW - 0.1; // does the sleeve reach below the elbow?
  const fancy = def.outfit.torso.kind !== "varsity"; // the varsity jacket keeps its own plain sleeves
  const tH = TOP - RIG.hip.y, foreTo = long ? sleeveTo + 0.2 : 2.35;
  const upFab = fancy ? sleeveCloth(def, 0.82, TOP - upTo, TOP, TOP, tH, long ? "bottom" : "none", sx) : fabric;
  const foreFab = long ? (fancy ? sleeveCloth(def, 0.8, ELBOW + 0.06 - foreTo, ELBOW + 0.06, TOP, tH, "top", sx) : fabric) : skin;
  mesh(upper, rblock(0.81, TOP - upTo, 0.84, 0.085), upFab, [0, y((TOP + upTo) / 2), 0]);
  mesh(fore, new THREE.CylinderGeometry(0.384, 0.384, 0.77, 24), long ? (fancy ? sleeveCloth(def, 0.8, 0.77, ELBOW + 0.385, TOP, tH, "none", sx) : fabric) : skin, [0, 0, 0], [0, 0, Math.PI / 2]);
  mesh(fore, rblock(0.795, ELBOW + 0.06 - foreTo, 0.825, 0.08), foreFab, [0, f((ELBOW + 0.06 + foreTo) / 2), 0]);
  if (fancy) {
    const dark = matte({ color: shade(s.color, -0.07), roughness: 0.9 });
    mesh(upper, rblock(0.83, 0.03, 0.86, 0.012), dark, [0, y(TOP - 0.2), 0]); // the seam where the sleeve is set into the shoulder
    const tp = def.outfit.torso;
    if (tp.kind === "bomber") { // black shoulder patches with a metal stud, on the front, back and outer side of the upper arm
      const metal = matte({ color: tp.trim ?? "#c8ccd2", roughness: 0.3, metalness: 0.7 }), patch = cloth(tp.color2, "patch", 128, 128, (g, tw, th) => { g.strokeStyle = "rgba(255,255,255,0.1)"; g.lineWidth = 2; g.strokeRect(6, 6, tw - 12, th - 12); });
      const py = y(TOP - 0.34);
      for (const z of [0.42, -0.42]) {
        mesh(upper, rblock(0.46, 0.27, 0.04, 0.02), patch, [0, py, z + Math.sign(z) * 0.014]);
        mesh(upper, new THREE.SphereGeometry(0.05, 14, 10), metal, [0, py, z + Math.sign(z) * 0.04], [0, 0, 0], [1, 1, 0.5]);
      }
      mesh(upper, rblock(0.04, 0.27, 0.46, 0.02), patch, [sx * 0.419, py, 0]);
      mesh(upper, new THREE.SphereGeometry(0.05, 14, 10), metal, [sx * 0.445, py, 0], [0, 0, 0], [0.5, 1, 1]);
    }
    if (!s.cuff) { // hem: a ribbed band at the end of the sleeve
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

/** the upper and lower leg, hanging from the hip joint */
export const buildDetailedLeg = (def: CharacterDef, sx: 1 | -1) => {
  const grp = new THREE.Group(), l = def.outfit.legs, y = (world: number) => world - RIG.hip.y;
  const x = sx * 0.015, skin = skinMat(def.skin);
  const bare = (l.length ?? 1) < 0.75;
  // trousers: woven cloth with creases at the knee, a seam up each side, and a turned-up cuff at the ankle
  const seam = (g: CanvasRenderingContext2D, w: number, h: number) => { g.fillStyle = "rgba(0,0,0,0.13)"; g.fillRect(w * 0.5 - 1.5, 0, 3, h); };
  const piece = (key: string, h: number, ys: number[]) => {
    const front = twillCloth(l.color, `${key}f`, 256, 256, (g, w, hh) => creases(g, w, ys.map((v) => v * hh), 0.17));
    const side = twillCloth(l.color, `${key}s`, 256, 256, (g, w, hh) => { creases(g, w, ys.map((v) => v * hh), 0.17); seam(g, w, hh); });
    return [side, side, front, front, front, front];
  };
  const pants = def.outfit.torso.kind === "varsity" ? cloth(l.color, "pants", 256, 256) : undefined;
  mesh(grp, rblock(0.76, 0.9, 0.78, 0.085), pants ?? piece("up", 0.9, [0.9, 0.85, 0.8]), [x, y(1.935), 0]);
  mesh(grp, rblock(0.775, 0.94, 0.8, 0.085), bare ? skin : pants ?? piece("lo", 0.94, [0.06, 0.11, 0.9, 0.95]), [x, y(1.02), 0]);
  if (!pants) { // Brian's trousers stay plain; everyone else gets hems
    const hemMat = ribMat(shade(l.color, 0.03), "leg");
    if (bare) mesh(grp, rblock(0.79, 0.11, 0.81, 0.04), hemMat, [x, y(1.53), 0]);
    else mesh(grp, rblock(0.815, 0.15, 0.84, 0.05), hemMat, [x, y(0.8), 0]);
  }
  if (l.cargo) { // cargo trousers: a bellowed pocket with a flap on the outer thigh and a flapped pocket on the back
    const pk = twillCloth(shade(l.color, -0.02), "cargo", 128, 128, (g, w, hh) => { g.strokeStyle = "rgba(0,0,0,0.2)"; g.lineWidth = 2; g.strokeRect(3, 3, w - 6, hh - 6); });
    const flap = twillCloth(shade(l.color, -0.06), "cflap", 128, 64);
    mesh(grp, rblock(0.075, 0.5, 0.44, 0.025), pk, [x + sx * 0.405, y(1.85), 0.02]);
    mesh(grp, rblock(0.085, 0.14, 0.46, 0.025), flap, [x + sx * 0.405, y(2.1), 0.02]);
    mesh(grp, new THREE.SphereGeometry(0.03, 10, 8), matte({ color: shade(l.color, -0.2) }), [x + sx * 0.455, y(2.06), 0.02], [0, 0, 0], [0.5, 1, 1]);
    mesh(grp, rblock(0.36, 0.3, 0.04, 0.015), pk, [x, y(2.2), -0.4]);
    mesh(grp, rblock(0.38, 0.1, 0.05, 0.015), flap, [x, y(2.32), -0.405]);
  }
  return grp;
};

/** a chunky sneaker; ground at y = 0 of the returned group */
export const buildDetailedShoe = (def: CharacterDef, sx: 1 | -1) => {
  const grp = new THREE.Group(), l = def.outfit.legs, color = l.shoes ?? "#2a2630";
  const stripes = l.shoeStripes ?? [];
  const upper = matte({ color, roughness: 0.55 }), sole = matte({ color: l.sole ?? shade(color, -0.035), roughness: 0.65 }), inner = matte({ color: shade(color, -0.025), roughness: 0.6 });
  mesh(grp, rblock(0.905, 0.21, 1.16, 0.055), sole, [0, 0.105, 0.12]);
  mesh(grp, rblock(0.912, 0.016, 1.165, 0.006), matte({ color: shade(color, -0.17) }), [0, 0.2, 0.12]);      // welt line
  mesh(grp, rblock(0.89, 0.38, 1.14, 0.12), upper, [0, 0.355, 0.12]);
  mesh(grp, rblock(0.82, 0.26, 0.86, 0.1), inner, [0, 0.56, -0.005]);                                        // ankle
  mesh(grp, rblock(0.58, 0.13, 0.46, 0.055), upper, [0, 0.565, 0.36], [0.16, 0, 0]);                           // tongue / strap panel
  mesh(grp, rblock(0.6, 0.016, 0.016, 0.007), matte({ color: shade(color, -0.16) }), [0, 0.52, 0.59]);
  if (def.outfit.torso.kind !== "varsity") { // laces and a toe cap (Brian's sneakers stay as approved)
    const lace = matte({ color: shade(color, color === "#ffffff" ? -0.1 : 0.12), roughness: 0.7 });
    for (const [z, yy] of [[0.2, 0.635], [0.31, 0.62], [0.42, 0.603]] as const) mesh(grp, rblock(0.5, 0.026, 0.034, 0.012), lace, [0, yy, z], [0.16, 0, 0]);
    mesh(grp, rblock(0.9, 0.3, 0.36, 0.1), matte({ color: shade(color, -0.045), roughness: 0.6 }), [0, 0.33, 0.52]);
  }
  if (stripes[0]) { // slanted stripe on both flanks, near the toe end of the heel half
    const s = new THREE.Shape([new THREE.Vector2(-0.12, 0), new THREE.Vector2(0.05, 0), new THREE.Vector2(0.2, 0.28), new THREE.Vector2(0.03, 0.28)]);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.026, bevelEnabled: false });
    g.rotateY(-Math.PI / 2); g.translate(0.013, 0, 0);
    for (const side of [-1, 1]) mesh(grp, g, matte({ color: stripes[0], roughness: 0.6 }), [side * 0.45, 0.22, 0.18]);
  }
  if (stripes[1]) mesh(grp, rblock(0.075, 0.2, 0.25, 0.025), matte({ color: stripes[1], roughness: 0.38, metalness: 0.35 }), [sx * 0.445, 0.4, -0.32]); // heel tab
  return grp;
};
