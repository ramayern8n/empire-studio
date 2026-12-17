// The approved Mini Brian (library/miniBrian, the user's version for Brian as a baby or child) as an actor: it takes
// the same clips, expressions, puff, flush and anchors as `Avatar`, so shots treat it like anyone else.
// Cast entry: { "model": "mini", ... }. Height is about 2.9 studs at scale 1.
import * as THREE from "three";
import { miniBrian } from "../../../library/miniBrian";
import { bellyTexture } from "./build";
import { detailedFaceTexture } from "./detailed/face";
import type { FaceOpts } from "./faces";
import type { Pose } from "../anim/clips";

export class MiniKid {
  readonly detailed = true;
  readonly bump = undefined;
  readonly root = new THREE.Group();
  private kid = miniBrian();
  private torso: THREE.Object3D;
  private ink: THREE.MeshStandardMaterial;
  private skin: THREE.MeshStandardMaterial;
  private base = new THREE.Color();
  private chestPoint?: THREE.Object3D;
  private belly?: THREE.Mesh;
  private cheeks?: THREE.Group;
  private shoulderX = 1.055;

  constructor(expression = "dotSmile") {
    this.root.add(this.kid.root);
    this.torso = this.kid.head.parent!;
    const [skull, decal] = this.kid.head.children as THREE.Mesh[];
    this.skin = (skull.material as THREE.MeshStandardMaterial).clone();
    skull.material = this.skin; this.base.copy(this.skin.color);
    this.ink = decal.material as THREE.MeshStandardMaterial;
    this.setExpression(expression);
  }

  setExpression(name: string, opts?: FaceOpts) {
    this.ink.map = detailedFaceTexture(name, opts);
  }

  setPose(p: Pose) {
    const v = (k: string, d = 0) => (p[k] ?? 0) + d;
    const side = (s: "L" | "R") => ({ lift: v(`${s}.shoulderPitch`, 4), spread: v(`${s}.shoulderRoll`, 6), bend: v(`${s}.elbow`, 2), twist: v(`${s}.armTwist`, 8), thigh: v(`${s}.hipPitch`), knee: v(`${s}.knee`) });
    this.kid.pose({ lean: v("torsoPitch") + v("chestPitch"), roll: v("chestRoll"), pitch: v("headPitch"), yaw: v("headYaw") + v("chestYaw"), tilt: v("headRoll"), left: side("L"), right: side("R") });
    this.kid.root.position.y = v("rootY") * 0.53;
  }

  flush(k: number) {
    const c = this.base.clone().lerp(new THREE.Color("#e0281a"), Math.min(1, Math.max(0, k)) * 0.82);
    this.skin.color.copy(c); this.skin.emissive.copy(c); this.skin.emissiveIntensity = 0.07 + 0.12 * k;
  }

  puff(k: number, c: number) {
    if (!this.cheeks) {
      this.cheeks = new THREE.Group();
      for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), this.skin); m.position.set(s * 0.52, 0.3, 0.36); m.castShadow = true; this.cheeks.add(m); }
      this.kid.head.add(this.cheeks);
      this.belly = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 36), new THREE.MeshStandardMaterial({ map: bellyTexture("#521179", "#343337"), roughness: 0.75 }));
      this.belly.position.y = 0.72; this.belly.castShadow = this.belly.receiveShadow = true;
      this.torso.add(this.belly);
    }
    const belly = this.belly!, R = 0.7 + 1.05 * k;
    this.cheeks.visible = c > 0.02; this.cheeks.children.forEach((m) => m.scale.set(0.44 * c, 0.4 * c, 0.36 * c));
    belly.visible = k > 0.02; belly.scale.set(R, R * 0.98, R * 0.92);
    this.kid.head.position.y = 1.23 + 0.85 * k;
    this.torso.children.forEach((o) => { if (Math.abs(o.position.x) > 0.9 && o !== belly) o.position.x = Math.sign(o.position.x) * (this.shoulderX + 0.8 * k); });
    if (this.chestPoint) this.chestPoint.position.z = k > 0.02 ? Math.max(0.47, R * 0.92 + 0.02) : 0.47;
  }

  private point(parent: THREE.Object3D, x: number, y: number, z: number) { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; }
  chestAnchor() { return (this.chestPoint ??= this.point(this.torso, 0, 0.8, 0.47)); }
  noseAnchor() { return this.point(this.kid.head, 0, 0.38, 0.62); }
  mouthAnchor() { return this.point(this.kid.head, 0, 0.26, 0.66); }
  headAnchor() { return this.point(this.kid.head, 0, 0, 0); }
  handAnchor(s: "L" | "R") { return this.point(this.kid.limbs[s === "L" ? 0 : 1].palm, 0, 0, 0); }
  footAnchor(s: "L" | "R") { return this.point(this.kid.limbs[s === "L" ? 0 : 1].ankle, 0, -0.5, 0.5); }
}
