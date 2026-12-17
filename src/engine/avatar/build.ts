// The blocky avatar: six rigid parts, measured on the reference (reconstruction report B, section 1).
// Units are studs. Feet at y = 0, facing +Z. "L" = the left of the character = +X.
//   legs 1x2x1 (y 0..2), torso 2x2x1 (y 2..4), arms 1x2x1 hanging from the torso top corners,
//   head = rounded cylinder r 0.6, 1.2 tall, sitting on the torso with no neck. Box edges are hard (no bevel).
import * as THREE from "three";
import type { CharacterDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import { buildDetailedArm, buildDetailedLeg, KNEE, ANKLE, buildDetailedShoe, buildDetailedTorso, ELBOW, RIG, type ArmParts } from "./detailed/body";
import { buildGlasses, buildBeard, buildHeadband, buildBib, buildFishBib, buildBump, buildHeadphones, buildPendant, buildSoot, buildDeliveryPack, buildWhistle, buildHairBow, buildMustache } from "./detailed/accessories";
import { buildDetailedCapHair } from "./detailed/cap";
import { buildDetailedHair } from "./detailed/hair";
import { BIG_RIG, buildBigLeg, buildBigTorso, thicken } from "./detailed/big";
import { detailedFaceTexture, faceShell, HEAD as BLOCK } from "./detailed/face";
import { canvasTex, matte, rblock, skinMat } from "./detailed/shapes";
import { faceKey, type FaceOpts } from "./faces";
import { buildHair } from "./hair";
import { armSide, headTexture, legSide, torsoBack, torsoFront, torsoSide } from "./outfits";

const HEAD_PROFILE: [number, number][] = [[0, 0], [0.36, 0], [0.52, 0.06], [0.59, 0.18], [0.6, 0.3], [0.6, 0.92], [0.57, 1.06], [0.48, 1.16], [0.32, 1.2], [0, 1.2]];
let HEAD: THREE.BufferGeometry | null = null;
export const headGeometry = () => {
  if (HEAD) return HEAD;
  // phiStart = -PI puts u = 0.5 at the front (+Z); v is remapped to be linear in height
  HEAD = new THREE.LatheGeometry(HEAD_PROFILE.map(([r, y]) => new THREE.Vector2(r, y)), 40, -Math.PI, Math.PI * 2);
  const pos = HEAD.getAttribute("position"), uv = HEAD.getAttribute("uv");
  for (let i = 0; i < uv.count; i++) uv.setY(i, pos.getY(i) / 1.2);
  HEAD.computeVertexNormals();
  return HEAD;
};
const LIMB = new THREE.BoxGeometry(1, 2, 1);
const LEG = new THREE.BoxGeometry(0.975, 2, 1); // the two legs touch; a hairline gap reads as the seam
const TORSO = new THREE.BoxGeometry(2, 2, 1);
const ROUGH = 0.85; // avatars are matte: no visible specular in the reference
const mat = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: ROUGH, metalness: 0, ...o });
const d2r = Math.PI / 180;

/** the jacket front painted round a sphere, for a puffed belly */
export const bellyTexture = (jacket: string, legs: string, letters?: string) => {
  const cv = document.createElement("canvas"); cv.width = 1024; cv.height = 512;
  const g = cv.getContext("2d")!;
  g.fillStyle = jacket; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = "#cfcfca"; g.fillRect(196, 0, 120, 400);
  g.fillStyle = "#f4f4f2"; for (let y = 90; y < 390; y += 70) for (const x of [180, 332]) { g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill(); }
  g.fillStyle = "#fcaa00"; g.font = "bold 72px Arial"; g.textAlign = "center"; if (letters) g.fillText(letters, 410, 215);
  g.fillStyle = "#f4f4f2"; g.fillRect(0, 380, 1024, 30); g.fillStyle = jacket; g.fillRect(0, 391, 1024, 8);
  g.fillStyle = legs; g.fillRect(0, 410, 1024, 102);
  const map = new THREE.CanvasTexture(cv); map.colorSpace = THREE.SRGBColorSpace;
  return map;
};

export class Avatar {
  readonly root = new THREE.Group(); // place and yaw this
  private lean = new THREE.Group(); // torsoPitch + rootY
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";
  readonly detailed: boolean;
  private upper = new THREE.Group(); // detailed only: chest, arms and head, pivoting at the hips
  private arm?: Record<"L" | "R", ArmParts>;
  private knee: Partial<Record<"L" | "R", { shin: THREE.Object3D; bend: THREE.Group; ankle: THREE.Group }>> = {};
  private faceMat?: THREE.MeshStandardMaterial;
  private shoes: Partial<Record<"L" | "R", THREE.Object3D>> = {};
  /** the lump accessory, if the character has one */
  bump?: THREE.Object3D;

  constructor(readonly def: CharacterDef, expression = "neutralTalk") {
    const { skin, outfit } = def;
    this.root.add(this.lean);
    this.detailed = def.model === "detailed";
    if (this.detailed) { this.headMat = this.buildDetailed(); this.setExpression(expression); return; }
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };

    // torso material order: +x, -x, +y, -y, +z (front), -z
    const side = mat({ map: torsoSide(outfit.torso) }), top = mat({ color: outfit.torso.color });
    const back = mat({ map: torsoBack(outfit.torso) });
    const torso = shadow(new THREE.Mesh(TORSO, [side, side, top, top, mat({ map: torsoFront(outfit.torso) }), back]));
    torso.position.y = 3;
    this.lean.add(torso);

    const armM = mat({ map: armSide(outfit, skin) }), armTop = mat({ color: outfit.sleeves?.color ?? outfit.torso.color }), hand = mat({ color: skin });
    const legM = mat({ map: legSide(outfit, skin) }), legTop = mat({ color: outfit.legs.color }), sole = mat({ color: outfit.legs.shoes ?? "#0c0a0e" });
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      // shoulder pivot at the top corner of the torso; the arm box hangs outside it
      this.shoulder[s].position.set(sx * 1, 4, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const arm = shadow(new THREE.Mesh(LIMB, [armM, armM, armTop, hand, armM, armM]));
      arm.position.set(sx * 0.5, -1, 0);
      this.shoulder[s].add(arm);
      this.lean.add(this.shoulder[s]);
      this.hip[s].position.set(sx * 0.5, 2, 0);
      const leg = shadow(new THREE.Mesh(LEG, [legM, legM, legTop, sole, legM, legM]));
      leg.position.y = -1;
      this.hip[s].add(leg);
      this.lean.add(this.hip[s]);
    }

    this.head.position.set(0, 3.96, 0);
    this.headMat = mat({ roughness: 0.7 });
    this.head.add(shadow(new THREE.Mesh(headGeometry(), this.headMat)));
    this.head.add(buildHair(def.hair.style, def.hair.color, { hat: def.hair.hat, logo: def.hair.logo }));
    this.lean.add(this.head);
    this.setExpression(expression);
  }

  /** the detailed model: same joints and channels as the classic one, so every clip works on both */
  private buildDetailed() {
    const def = this.def;
    // everything above the hips hangs from `upper`, so the chest can turn and tilt over still legs
    const chest = new THREE.Group();
    this.upper.position.y = RIG.hip.y; chest.position.y = -RIG.hip.y;
    this.upper.add(chest); this.lean.add(this.upper);
    const big = def.build === "big";
    chest.add(big ? buildBigTorso(def) : buildDetailedTorso(def));
    const t = def.outfit.torso;
    if (!big && t.kind === "plain" && t.number) { // team number, front and back
      const map = canvasTex(`num${t.number}${t.color}`, 256, 256, (g) => { g.font = "900 170px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = new THREE.Color(t.color).getHSL({ h: 0, s: 0, l: 0 }).l > 0.6 ? "#2b4a8a" : "#ffffff"; g.fillText(t.number!, 128, 136); });
      for (const s of [1, -1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 0.82), matte({ map, transparent: true, depthWrite: false })); p.position.set(0, 3.28, s * 0.445); p.rotation.y = s > 0 ? 0 : Math.PI; chest.add(p); }
    }
    if (def.accessories?.headphones) chest.add(buildHeadphones(def.accessories.headphones));
    if (def.accessories?.pendant) chest.add(buildPendant(def.accessories.pendant));
    if (def.accessories?.bib) chest.add(buildBib(def.accessories.bib));
    if (def.accessories?.fishBib) { const b = buildFishBib(def.accessories.fishBib); b.position.set(0, 3.48, 0.58); b.scale.set(1.3, 1.3, 1); chest.add(b); }
    if (def.accessories?.deliveryPack) chest.add(buildDeliveryPack(def.accessories.deliveryPack));
    this.arm = {} as Record<"L" | "R", ArmParts>;
    const bridge = new THREE.Mesh(rblock(big ? 1.6 : 1.5, 0.2, 0.74, 0.06), matte({ color: def.outfit.legs.color, roughness: 0.9 }));
    bridge.position.y = RIG.hip.y - 0.02;
    this.lean.add(bridge);
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      this.shoulder[s].position.set(sx * (big ? BIG_RIG.shoulder.x : RIG.shoulder.x), big ? BIG_RIG.shoulder.y : RIG.shoulder.y, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const arm = (this.arm[s] = buildDetailedArm(def, sx)), rest = new THREE.Group();
      if (def.accessories?.wristbands) { const w = new THREE.Mesh(rblock(0.83, 0.2, 0.86, 0.07), matte({ color: def.accessories.wristbands, roughness: 0.95 })); w.position.y = 2.44 - ELBOW; w.castShadow = true; arm.fore.add(w); }
      if (big) thicken(arm.upper, BIG_RIG.armThick, BIG_RIG.armThick);
      rest.rotation.z = sx * (big ? BIG_RIG.armRoll : RIG.armRoll) * d2r; // the arms hang a little away from the body
      arm.upper.position.x = sx * RIG.hand[0];  // twisting turns the arm about its own axis
      rest.add(arm.upper);
      this.shoulder[s].add(rest);
      this.hip[s].position.set(sx * (big ? BIG_RIG.hip.x : RIG.hip.x), RIG.hip.y, 0);
      const leg = big ? buildBigLeg(def, sx, RIG.hip.y) : buildDetailedLeg(def, sx), shoe = buildDetailedShoe(def, sx);
      leg.rotation.z = sx * RIG.legRoll * d2r;
      shoe.position.set(sx * 0.06, -RIG.hip.y, 0);
      this.shoes[s] = shoe;
      shoe.rotation.y = sx * 7 * d2r; // toes turned out a touch
      if (big) shoe.scale.set(1.03, 1.0, 1.05);
      // knee (channel "knee", 0 = straight): the lower leg and the sneaker hang from their own joint, so a squat reads
      const ankle = new THREE.Group(), shin = leg.getObjectByName("shin"), bend = new THREE.Group();
      if (shin) {
        bend.position.y = KNEE - RIG.hip.y; ankle.position.y = ANKLE - KNEE; shoe.position.y = -ANKLE;
        bend.add(ankle); ankle.add(shoe); this.hip[s].add(leg, bend);
        this.knee[s] = { shin, bend, ankle };
      } else this.hip[s].add(leg, shoe);
      chest.add(this.shoulder[s]);
      this.lean.add(this.hip[s]);
    }
    this.head.position.set(0, big ? BIG_RIG.head : RIG.head, 0);
    if (big) this.head.scale.set(1.16, 1.07, 1.1);
    const skin = skinMat(def.skin);
    const block = new THREE.Mesh(rblock(BLOCK.w, BLOCK.h, BLOCK.d, BLOCK.r, 9), skin);
    block.position.y = BLOCK.h / 2;
    block.castShadow = true; block.receiveShadow = true;
    this.faceMat = matte({ roughness: 0.62, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    const face = new THREE.Mesh(faceShell(), this.faceMat);
    face.receiveShadow = true;
    const hair = def.hair.style === "backwardsCap"
      ? buildDetailedCapHair(def.hair.color, { hat: def.hair.hat, logo: def.hair.logo })
      : buildDetailedHair(def.hair.style, def.hair.color, { hat: def.hair.hat, logo: def.hair.logo });
    this.head.add(block, face, hair);
    if (big) { const chin = new THREE.Mesh(rblock(1.02, 0.34, 0.9, 0.16), skin); chin.position.set(0, 0.05, 0.08); chin.castShadow = true; this.head.add(chin); }
    if (def.accessories?.headband) this.head.add(buildHeadband(def.accessories.headband, BLOCK.w, BLOCK.d, BLOCK.r, BLOCK.h * 0.855));
    if (def.accessories?.beard) this.head.add(buildBeard(def.accessories.beard, BLOCK.w, BLOCK.h, BLOCK.d));
    if (def.accessories?.glasses) this.head.add(buildGlasses(def.accessories.glasses, BLOCK.w, BLOCK.d));
    if (def.accessories?.whistle) this.head.add(buildWhistle(def.accessories.whistle));
    if (def.accessories?.hairBow) this.head.add(buildHairBow(def.accessories.hairBow));
    if (def.accessories?.mustache) this.head.add(buildMustache(def.accessories.mustache));
    if (def.accessories?.soot) this.head.add(buildSoot(BLOCK.w, BLOCK.h, BLOCK.d));
    if (def.accessories?.bump) { const lump = buildBump(def.accessories.bump); lump.position.set(-0.2, BLOCK.h + 0.2, 0.22); lump.rotation.set(0.22, 0, 0.2); this.head.add(lump); this.bump = lump; }
    chest.add(this.head);
    return skin;
  }

  private belly?: THREE.Mesh;
  private cheeks?: THREE.Group;
  /** a point just in front of the lips */
  mouthAnchor() { const o = new THREE.Object3D(); o.position.set(0, 0.34, 0.66); this.head.add(o); return o; }

  private chestPoint?: THREE.Object3D;
  /** a point on the front of the chest (it rides out on a puffed belly): something can stand on it */
  chestAnchor() {
    if (!this.chestPoint) { this.chestPoint = new THREE.Object3D(); this.chestPoint.position.set(0, 3.0 - RIG.hip.y, 0.47); (this.detailed ? this.upper : this.lean).add(this.chestPoint); if (!this.detailed) this.chestPoint.position.y = 3.0; }
    return this.chestPoint;
  }
  /** the tip of the nose */
  noseAnchor() { const o = new THREE.Object3D(); o.position.set(0, 0.45, 0.62); this.head.add(o); return o; }

  /** redden the head, k = 0..1 (hot sauce, wasabi). Call every frame */
  flush(k: number) {
    const c = new THREE.Color(this.def.skin).lerp(new THREE.Color("#e0281a"), Math.min(1, Math.max(0, k)) * 0.82);
    this.headMat.color.copy(c); this.headMat.emissive.copy(c); this.headMat.emissiveIntensity = 0.07 + 0.12 * k;
  }

  /** blow the character up (detailed model): k = body 0..1, c = cheeks 0..1. Call after setPose, every frame */
  puff(k: number, c: number) {
    if (!this.detailed) return;
    if (!this.cheeks) {
      this.cheeks = new THREE.Group();
      for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), this.headMat); m.position.set(s * 0.52, 0.34, 0.36); m.castShadow = true; this.cheeks.add(m); }
      this.head.add(this.cheeks);
      const torso = this.def.outfit.torso as { color: string; strip?: string; letters?: { text: string } };
      const map = bellyTexture(torso.color, this.def.outfit.legs.color, torso.letters?.text);
      this.belly = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 36), new THREE.MeshStandardMaterial({ map, roughness: 0.75 }));
      this.belly.position.y = 3.0 - RIG.hip.y; this.belly.castShadow = true; this.belly.receiveShadow = true;
      this.upper.add(this.belly);
    }
    const belly = this.belly!;
    this.cheeks.visible = c > 0.02; this.cheeks.children.forEach((m) => m.scale.set(0.44 * c, 0.4 * c, 0.36 * c));
    belly.visible = k > 0.02;
    const R = 0.85 + 1.4 * k; belly.scale.set(R, R * 0.98, R * 0.92);
    if (this.chestPoint) this.chestPoint.position.z = k > 0.02 ? Math.max(0.47, R * 0.92 + 0.02) : 0.47;
    this.head.position.y = RIG.head + 1.22 * k; this.head.scale.setScalar(1 + 0.18 * k);
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      this.shoulder[s].position.x = sx * (RIG.shoulder.x + 1.25 * k);
      this.hip[s].position.x = sx * (RIG.hip.x + 0.55 * k);
      this.hip[s].rotation.z = sx * 0.34 * k;
    }
  }

  /** hide everything but the head (used by the expression sheet) */
  showOnlyHead() {
    const keep = new Set<THREE.Object3D>();
    this.head.traverse((o) => keep.add(o));
    this.root.traverse((o) => { if ((o as THREE.Mesh).isMesh && !keep.has(o)) o.visible = false; });
  }

  /** swap the whole face decal (instant, as in the reference) */
  setExpression(name: string, opts?: FaceOpts) {
    const key = faceKey(name, opts);
    if (key === this.expression) return;
    this.expression = key;
    if (this.faceMat) { this.faceMat.map = detailedFaceTexture(name, opts, this.def.face); this.faceMat.needsUpdate = true; return; }
    this.headMat.map = headTexture(this.def.skin, name, opts);
    this.headMat.needsUpdate = true;
  }

  /** apply a pose (degrees). Missing channels are 0 = rest. */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const pitch = v(`${s}.shoulderPitch`), roll = v(`${s}.shoulderRoll`);
      // roll always opens the arm outward, whether it hangs down or points up
      this.shoulder[s].rotation.set(-pitch * d2r, 0, sx * roll * d2r * (Math.cos(pitch * d2r) >= 0 ? 1 : -1));
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, 0);
      const knee = this.knee[s];
      if (knee) { const k = v(`${s}.knee`); knee.shin.rotation.x = knee.bend.rotation.x = k * d2r; knee.ankle.rotation.x = k ? (v(`${s}.hipPitch`) - k) * d2r : 0; }
      const arm = this.arm?.[s]; // detailed only: the classic avatar has no elbows and ignores these channels
      if (!arm) continue;
      arm.upper.rotation.y = -sx * v(`${s}.armTwist`) * d2r; // + turns the bent forearm in toward the body
      arm.fore.rotation.x = -v(`${s}.elbow`) * d2r;
      for (const [part, k] of [[arm.thumb, v(`${s}.thumb`)], [arm.finger, v(`${s}.finger`)]] as const) { part.visible = k > 0.05; part.scale.setScalar(Math.max(0.05, k)); }
    }
    if (this.arm) this.upper.rotation.set(v("chestPitch") * d2r, v("chestYaw") * d2r, v("chestRoll") * d2r, "YXZ");
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.lean.rotation.x = v("torsoPitch") * d2r;
    this.lean.position.y = v("rootY");
  }

  /** top of the toe of a shoe (detailed model): where a ball is struck */
  footAnchor(s: "L" | "R") { const o = new THREE.Object3D(); o.position.set(0, 0.45, 0.55); (this.shoes[s] ?? this.hip[s]).add(o); return o; }

  /** follows the head: origin at the chin, +y up through the crown */
  headAnchor() { const o = new THREE.Object3D(); this.head.add(o); return o; }

  /** attachment point at the end of an arm (for held props and hand VFX) */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    if (this.arm) { a.position.set(0, RIG.shoulder.y + RIG.hand[1] - ELBOW, 0); this.arm[s].fore.add(a); return a; }
    a.position.set((s === "L" ? 1 : -1) * 0.5, -2, 0);
    this.shoulder[s].add(a);
    return a;
  }
}
