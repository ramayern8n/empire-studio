// The reel program: renders a list of shots (shots.json) back to back. Each shot gets its own stage (scene, camera,
// post chain), built the first time one of its frames is requested. Everything is a pure function of the frame.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import cast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { shotsFile, type ShotSpec } from "../../schema/shots";
import { clips } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { MiniKid } from "../avatar/mini";
import { EXPRESSIONS } from "../avatar/faces";
import { cameraSpeed, evalCamera } from "../camera/eval";
import { programs, type Engine, type Stage } from "../Engine";
import { applyLook, contactShadow, looks } from "../looks";
import { sets } from "../sets";
import { buildCrowd } from "../avatar/crowd";
import { makeFlame } from "../vfx/party";
import { buildSoftServe } from "../vfx/icecream";
import { vfx } from "../vfx";
import { perform } from "../anim/acting";
import { ease, evalTrack } from "../core/ease";
import { makeDenimPbr } from "../tex/pbr";

/** Non-destructive Empire Cinema material upgrade for avatars: rich velvety skin wrap, twill denim weave preserving each character's canonical pant color, deep satin fabric sheen (zero chalky wash!). */
const cinemaEnhanceAvatar = (root: THREE.Object3D, skinHex: string, legHex = "#2e3442") => {
  const skinTarget = new THREE.Color(skinHex);
  const denim = makeDenimPbr(legHex, 777);
  const legSheen = new THREE.Color(legHex).offsetHSL(0, 0.05, 0.18);
  const upgradeMat = (m: THREE.Material, isLegCloth: boolean): THREE.Material => {
    if (!(m instanceof THREE.MeshStandardMaterial) || m.transparent) return m;
    const isSkin = !m.map && Math.hypot(m.color.r - skinTarget.r, m.color.g - skinTarget.g, m.color.b - skinTarget.b) < 0.08;
    if (isSkin) {
      return new THREE.MeshPhysicalMaterial({
        color: m.color,
        roughness: 0.44,
        metalness: 0.0,
        sheen: 0.14,
        sheenRoughness: 0.65,
        sheenColor: new THREE.Color("#e89a70"),
        clearcoat: 0.08,
        clearcoatRoughness: 0.48,
      });
    }
    // Pant cloth blocks have m.map set; sneakers have !m.map -> upgrade pant cloth to diagonal-twill denim in character's canonical color!
    if (isLegCloth && Boolean(m.map)) {
      return new THREE.MeshPhysicalMaterial({
        map: denim.map,
        bumpMap: denim.bumpMap,
        bumpScale: 0.032,
        roughnessMap: denim.roughnessMap,
        roughness: 0.88,
        sheen: 0.22,
        sheenRoughness: 0.75,
        sheenColor: legSheen,
      });
    }
    // Cloth with canvas map -> keep rich deep colors, add fine bump relief + subtle tone-matched sheen (NOT white!)
    if (m.map && m.roughness >= 0.7) {
      return new THREE.MeshPhysicalMaterial({
        map: m.map,
        bumpMap: m.map,
        bumpScale: 0.018,
        color: m.color,
        roughness: 0.78,
        metalness: m.metalness,
        sheen: 0.18,
        sheenRoughness: 0.72,
        sheenColor: new THREE.Color("#7a58a8"),
      });
    }
    // Hair & glossy accents -> subtle soft sheen
    const hsl = { h: 0, s: 0, l: 0 };
    m.color.getHSL(hsl);
    if (!m.map && hsl.l >= 0.06 && hsl.l <= 0.6) {
      return new THREE.MeshPhysicalMaterial({
        color: m.color,
        roughness: Math.min(0.42, m.roughness),
        metalness: m.metalness,
        clearcoat: 0.22,
        clearcoatRoughness: 0.36,
      });
    }
    return m;
  };
  root.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    // Detect Brian's leg cloth meshes (hips/thighs/shins have box height > 0.75 and live under leg pivots at y ~ 2.35, |x| ~ 0.42)
    let underLegPivot = false;
    let cur: THREE.Object3D | null = o.parent;
    while (cur && cur !== root) {
      if (Math.abs(cur.position.y - 2.35) < 0.15 && Math.abs(Math.abs(cur.position.x) - 0.42) < 0.12) {
        underLegPivot = true;
        break;
      }
      cur = cur.parent;
    }
    // Distinguish dark denim pant blocks from white sneakers by local position (shoes sit below y = -1.7 in leg space)
    const isPantBlock = underLegPivot && o.position.y > -1.75 && !(o.geometry instanceof THREE.SphereGeometry);
    if (Array.isArray(o.material)) o.material = o.material.map((m) => upgradeMat(m, isPantBlock));
    else if (o.material) o.material = upgradeMat(o.material, isPantBlock);
  });
};

const STRIDE: Record<string, number> = { walk: 4.6, runLeaning: 6.5 }; // studs covered by one loop of the clip

const SAMPLES = 8; // the reference smears into about 8 discrete ghost copies
const BLUR_DEG = 0.45, BLUR_MOVE = 0.35; // per-frame camera turn (deg) / travel (studs) above which a frame is blurred

type Built = { stage: Stage; spec: ShotSpec; start: number; update: (local: number) => void; seed: number };

const buildShot = (e: Engine, spec: ShotSpec, start: number, index: number, CAST: ReturnType<typeof castFile.parse>): Built => {
  const scene = new THREE.Scene();
  const camera = e.makeCamera(spec.camera.fov ?? 47);
  const look = { ...looks.get(spec.look), ...(spec.lookOverrides as object | undefined) } as ReturnType<typeof looks.get>;
  const focus = spec.actors[0] ? new THREE.Vector3(spec.actors[0].pos[0], 2, spec.actors[0].pos[1]) : new THREE.Vector3(0, 2, 0);
  applyLook(scene, look, spec.shadow ? new THREE.Vector3(...spec.shadow.focus) : focus, spec.shadow?.extent ?? 14, e.renderer);
  const setFx = sets.get(spec.set)(scene, spec.setParams ?? {}, index * 7919 + 13) ?? [];
  const actors = spec.actors.map((a) => {
    const def = CAST[a.character];
    if (!def) throw new Error(`shot ${spec.id}: unknown character "${a.character}". Known: ${Object.keys(CAST).join(", ")}`);
    for (const c of a.clips ?? []) clips.get(c.clip); // fail early on unknown clips
    for (const f of a.faces ?? []) if (!EXPRESSIONS[f.v]) throw new Error(`shot ${spec.id}: unknown expression "${f.v}"`);
    const av = def.model === "mini" ? (new MiniKid(a.faces?.[0]?.v) as unknown as Avatar) : new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
    if (look.cinemaAvatar) cinemaEnhanceAvatar(av.root, def.skin, def.outfit.legs.color);
    const lift = a.y ?? 0, size = a.scale ?? 1;
    av.root.position.set(a.pos[0], lift, a.pos[1]);
    av.root.scale.setScalar(size);
    av.root.rotation.y = THREE.MathUtils.degToRad(a.yaw ?? 0);
    scene.add(av.root);
    if (a.prop === "spear") {
      // a pole standing on the ground beside the hand, with a small square flag (the arm stays down in the reference)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const wood = new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 });
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 9, 8), wood);
      pole.position.y = 2.5;
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.9, 6), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }));
      tip.position.y = 7.45;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.2, 0.05), new THREE.MeshStandardMaterial({ color: a.propColor ?? "#c8201c", roughness: 0.8 }));
      flag.position.set(-0.38, 5.4, 0); // small narrow flag below the tip, as on f01779
      g.add(pole, tip, flag);
      g.position.set(-0.05, 0, 0.66); // measured on f01779: the pole stands 1.55 studs from the body centre, in front of the arm
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "bottle") {
      // a white squeeze bottle held along the forearm, nozzle forward (the arm is raised by a clip)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const plastic = new THREE.MeshStandardMaterial({ color: a.propColor ?? "#f4f1e8", roughness: 0.4 }), gold = new THREE.MeshStandardMaterial({ color: "#d8b24a", roughness: 0.4, metalness: 0.3 }), red = new THREE.MeshStandardMaterial({ color: "#c8281e", roughness: 0.5 });
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 1.5, 16), plastic);
      const shoulder = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.34, 0.5, 16), plastic); shoulder.position.y = 1.0;
      const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.25, 10), plastic); neck.position.y = 1.37;
      const nozzle = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.42, 10), gold); nozzle.position.y = 1.7;
      const label = new THREE.Mesh(new THREE.CylinderGeometry(0.352, 0.352, 0.5, 16, 1, true), red); label.position.y = 0.1;
      g.add(body, shoulder, neck, nozzle, label);
      for (const ry of [-0.55, -0.3, 0.45, 0.65]) { const rib = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.025, 6, 16), plastic); rib.rotation.x = Math.PI / 2; rib.position.y = ry; g.add(rib); }
      g.position.set(0, -0.3, 0.3); g.rotation.x = Math.PI;   // nozzle forward, away from the hand
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "lighter") {
      // a long red kitchen lighter in the right hand, its flame at the tip
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const red = new THREE.MeshStandardMaterial({ color: a.propColor ?? "#d8302a", roughness: 0.35, emissive: "#3a0806" }), steel = new THREE.MeshStandardMaterial({ color: "#c8ccd4", roughness: 0.25, metalness: 0.75, emissive: "#30323a" }), black = new THREE.MeshStandardMaterial({ color: "#161416", roughness: 0.7 });
      const grip = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.8, 0.46), red); grip.position.y = 0.05;
      const trigger = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.26, 0.14), black); trigger.position.set(0, -0.12, -0.28);
      const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.17, 0.18, 14), black); collar.position.y = -0.42;
      const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.8, 10), steel); neck.position.y = -0.88;
      const fire = makeFlame(0.34); fire.position.y = -1.3; fire.rotation.x = Math.PI / 2;   // upright when the arm reaches forward
      g.add(grip, trigger, collar, neck, fire);
      g.position.set(0, -0.12, 0.08); g.rotation.x = THREE.MathUtils.degToRad(-8);
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "gift") {
      // a wrapped present with a ribbon and bow, held out in front in the right hand
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const wrap = new THREE.MeshStandardMaterial({ color: a.propColor ?? "#2fa0a8", roughness: 0.55, emissive: "#062a2c" }), ribbon = new THREE.MeshStandardMaterial({ color: "#ffd23c", roughness: 0.4, emissive: "#3a2a04" });
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.35, 1.15, 1.1), wrap), new THREE.Mesh(new THREE.BoxGeometry(1.39, 0.2, 1.14), ribbon), new THREE.Mesh(new THREE.BoxGeometry(0.22, 1.19, 1.14), ribbon));
      for (const s of [-1, 1]) { const loop = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.075, 8, 18), ribbon); loop.position.set(s * 0.2, 0.72, 0); loop.rotation.z = s * 0.6; g.add(loop); }
      g.position.set(0.15, -0.45, 0.3); g.rotation.x = THREE.MathUtils.degToRad(80); g.scale.setScalar(0.72);
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "mic") {
      // a street-interview microphone: black grip, mesh ball, a yellow flag cube
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.1, 1.15, 14), new THREE.MeshStandardMaterial({ color: "#18181c", roughness: 0.5, metalness: 0.3 }));
      const ball = new THREE.Mesh(new THREE.SphereGeometry(0.3, 20, 14), new THREE.MeshStandardMaterial({ color: "#3a3c44", roughness: 0.55, metalness: 0.55, flatShading: true })); ball.position.y = -0.8;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.42, 0.46), new THREE.MeshStandardMaterial({ color: a.propColor ?? "#ffc61e", roughness: 0.5, emissive: "#3a2a00" })); flag.position.y = -0.3;
      g.add(grip, ball, flag);
      g.position.set(0, -0.3, 0.08); g.rotation.x = THREE.MathUtils.degToRad(-14);
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "softServe") {
      // a soft-serve cone held upright while the arm is bent up to the mouth (clip lickCone)
      const hand = av.handAnchor("R"), g = buildSoftServe(0.95);
      g.rotation.set(THREE.MathUtils.degToRad(112), 0, THREE.MathUtils.degToRad(-8)); g.position.set(0, -0.05, 0);
      g.name = "softServe";
      hand.add(g);
    }
    if (a.prop === "golfClub") {
      // an iron held in the right hand, running on from the forearm and tipped a little forward
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const steel = new THREE.MeshStandardMaterial({ color: a.propColor ?? "#c4c8d4", roughness: 0.28, metalness: 0.7, emissive: "#3a3c48" }), grip = new THREE.MeshStandardMaterial({ color: "#151316", roughness: 0.85 });
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 2.7, 10), steel); shaft.position.y = -1.0;
      const wrap = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.085, 0.95, 12), grip); wrap.position.y = -0.05;
      const iron = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.3, 0.2), steel); iron.position.set(0.24, -2.42, 0.04); iron.rotation.z = 0.12;
      g.add(shaft, wrap, iron);
      g.rotation.set(THREE.MathUtils.degToRad(-24), 0, THREE.MathUtils.degToRad(8));
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "rod") {
      // a fishing rod in the right hand, running on from the forearm and tipped up; "rodTip" is where the line starts
      const hand = av.handAnchor("R"), g = new THREE.Group(); g.name = "rod";
      const cane = new THREE.MeshStandardMaterial({ color: "#a2672c", roughness: 0.45, emissive: "#2a1604" }), cork = new THREE.MeshStandardMaterial({ color: "#2a2430", roughness: 0.8 }), steel = new THREE.MeshStandardMaterial({ color: "#d0d4de", roughness: 0.25, metalness: 0.75, emissive: "#30323a" });
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.03, 3.3, 10), cane); shaft.position.y = -1.3;
      const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.7, 12), cork); grip.position.y = 0.05;
      const spool = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.22, 20), steel); spool.rotation.z = Math.PI / 2; spool.position.set(0, -0.45, -0.24);
      const crank = new THREE.Group(); crank.position.set(0.16, -0.45, -0.24);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.36, 0.07), steel); arm.position.y = 0.16;
      const knob = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), new THREE.MeshStandardMaterial({ color: "#d3332c", roughness: 0.4 })); knob.position.set(0.08, 0.32, 0);
      crank.add(arm, knob); crank.name = "rodCrank";
      const tip = new THREE.Object3D(); tip.position.y = -2.95; tip.name = "rodTip";
      g.add(shaft, grip, spool, crank, tip);
      g.rotation.set(THREE.MathUtils.degToRad(-17), 0, THREE.MathUtils.degToRad(13));
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "chopsticks") {
      const hand = av.handAnchor("R"), g = new THREE.Group(); g.name = "chopsticks";
      const bamboo = new THREE.MeshStandardMaterial({ color: "#e0b478", roughness: 0.45, emissive: "#241404" });
      for (const s of [-1, 1]) { const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.03, 1.9, 8), bamboo); stick.position.set(s * 0.09, -0.75, 0.14); stick.rotation.z = -s * 0.05; g.add(stick); }
      g.rotation.x = THREE.MathUtils.degToRad(-30);
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "lemonade") { // a glass of lemonade with ice, a lemon slice and a straw
      const hand = av.handAnchor("R"), g = new THREE.Group(); g.name = "lemonade";
      const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; g.add(o); return o; };
      add(new THREE.CylinderGeometry(0.21, 0.17, 0.6, 24), new THREE.MeshStandardMaterial({ color: "#ffd54a", roughness: 0.25, emissive: "#5a4000", emissiveIntensity: 0.35 }), 0, 0, 0);
      add(new THREE.CylinderGeometry(0.235, 0.19, 0.74, 24, 1, true), new THREE.MeshStandardMaterial({ color: "#e8f6ff", roughness: 0.05, transparent: true, opacity: 0.3, side: THREE.DoubleSide }), 0, 0.06, 0);
      add(new THREE.CylinderGeometry(0.17, 0.17, 0.05, 20), new THREE.MeshStandardMaterial({ color: "#fff08a", roughness: 0.4 }), 0.2, 0.42, 0).rotation.z = Math.PI / 2 - 0.3;
      add(new THREE.CylinderGeometry(0.028, 0.028, 0.75, 8), new THREE.MeshStandardMaterial({ color: "#e8443c", roughness: 0.4 }), -0.05, 0.45, 0).rotation.z = 0.22;
      g.position.set(0, -0.12, 0.3); g.rotation.x = THREE.MathUtils.degToRad(62);
      hand.add(g);
    }
    if (a.prop === "phone") {
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const shell = new THREE.Mesh(new RoundedBoxGeometry(0.72, 1.32, 0.14, 4, 0.07), new THREE.MeshStandardMaterial({ color: "#ff6fae", roughness: 0.35 }));
      const screen = new THREE.Mesh(new RoundedBoxGeometry(0.62, 1.18, 0.03, 2, 0.015), new THREE.MeshStandardMaterial({ color: "#9fd4ff", emissive: "#3a7ab0", roughness: 0.2 })); screen.position.z = -0.075;
      const dot = new THREE.Mesh(new THREE.CircleGeometry(0.09, 20), new THREE.MeshBasicMaterial({ color: "#ff3b30" })); dot.position.set(0, -0.44, -0.095); dot.rotation.y = Math.PI; g.add(dot);
      const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.05, 12), new THREE.MeshStandardMaterial({ color: "#8890a0", metalness: 0.8, roughness: 0.2 })); lens.rotation.x = Math.PI / 2; lens.position.set(0.16, 0.42, 0.09);
      g.add(shell, screen, lens); g.position.set(0, -0.25, 0.25); g.rotation.x = THREE.MathUtils.degToRad(72); g.scale.setScalar(0.78);
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    const blob = contactShadow(3.4 * size, a.contactShadow ?? 0.7);
    blob.position.set(a.pos[0], lift + 0.02, a.pos[1]);
    scene.add(blob);
    // where the actor is at local frame f, and how far they have travelled by then
    const path = a.path && a.path.length > 1 ? a.path : null;
    const at = (f: number): [number, number, number, number] => {   // x, z, distance so far, heading (radians)
      if (!path) return [a.pos[0], a.pos[1], 0, THREE.MathUtils.degToRad(a.yaw ?? 0)];
      let dist = 0, x = path[0].pos[0], z = path[0].pos[1], head = THREE.MathUtils.degToRad(a.yaw ?? 0);
      for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], dx = q.pos[0] - p.pos[0], dz = q.pos[1] - p.pos[1], len = Math.hypot(dx, dz);
        const u = q.f === p.f ? 1 : Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
        if (len > 0.001 && (u > 0 || i === 1)) head = Math.atan2(dx, dz);
        x = p.pos[0] + dx * u; z = p.pos[1] + dz * u; dist += len * u;
        if (u < 1) break;
      }
      return [x, z, dist, a.yaw !== undefined ? THREE.MathUtils.degToRad(a.yaw) : head];
    };
    // height at local frame f: the path may climb; otherwise the actor stays at a.y
    const high = (f: number) => {
      if (!path) return lift;
      let y = path[0].y ?? lift;
      for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], u = q.f === p.f ? 1 : Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
        y = (p.y ?? lift) + ((q.y ?? lift) - (p.y ?? lift)) * u;
        if (u < 1) break;
      }
      return y;
    };
    let pivot: THREE.Group | null = null;
    if (a.attach) {   // the actor lives on an anchor of an effect (added below, once the effects exist)
      pivot = new THREE.Group(); pivot.rotation.order = "YXZ";
      scene.remove(av.root); pivot.add(av.root);
      av.root.position.set(...(a.attach.offset ?? [0, 0, 0]));
      blob.visible = false;
    }
    return { av, a, at, blob, path, high, pivot, mouth: av.mouthAnchor() };
  });
  const seed = index * 7919 + 13;
  const fx = (spec.vfx ?? []).map((v, k) => {
    const built = vfx.get(v.type)(v as Record<string, any>, seed + k * 101);
    scene.add(built.object);
    const q = v as Record<string, any>;   // "follow": index of the actor this effect travels with, "lag": frames it trails behind
    return { ...built, mouthOf: typeof q.mouthOf === "number" ? (q.mouthOf as number) : -1, tipOf: typeof q.tipOf === "number" ? (q.tipOf as number) : -1, reel: (q.reel as number) ?? 0, follow: typeof q.follow === "number" ? (q.follow as number) : -1, lag: (q.lag as number) ?? 0 };
  });
  // "handOf": index of the actor holding this effect ("hands": "both" | "L" | "R"); it reads userData.hands (world points)
  const held = (spec.vfx ?? []).map((v) => {
    const q = v as Record<string, any>, who = typeof q.handOf === "number" ? actors[q.handOf] : undefined;
    if (!who) return null;
    return ((q.hands ?? "both") === "both" ? (["L", "R"] as const) : [q.hands as "L" | "R"]).map((s) => { const h = who.av.handAnchor(s); h.position.y += 0.28; return h; });
  });
  // "footOf": actor whose feet the effect can read (userData.feet); "headOf": actor whose head it follows (userData.head)
  const feet = (spec.vfx ?? []).map((v) => { const who = actors[(v as Record<string, any>).footOf]; return who ? { L: who.av.footAnchor("L"), R: who.av.footAnchor("R") } : null; });
  const heads = (spec.vfx ?? []).map((v) => actors[(v as Record<string, any>).headOf]?.av.headAnchor() ?? null);
  // "bodyOf": actor whose chest and nose the effect can stand on (userData.body)
  const bodies = (spec.vfx ?? []).map((v) => { const who = actors[(v as Record<string, any>).bodyOf]; return who ? { chest: who.av.chestAnchor(), nose: who.av.noseAnchor() } : null; });
  const anchors: Record<string, THREE.Object3D> = {};
  for (const v of fx) Object.assign(anchors, v.anchors);
  const anchor = (name: string) => {
    const o = anchors[name];
    if (!o) throw new Error(`shot ${spec.id}: unknown anchor "${name}". Known: ${Object.keys(anchors).join(", ")}`);
    return o;
  };
  fx.forEach((v, k) => { const to = (spec.vfx![k] as Record<string, any>).attach; if (typeof to === "string") anchor(to).add(v.object); });
  for (const { a, pivot } of actors) if (pivot) anchor(a.attach!.to).add(pivot);
  const camAnchor = spec.camera.attach ? anchor(spec.camera.attach) : null;
  // position and turn of an attached actor at local frame f
  const ride = (pivot: THREE.Group, att: NonNullable<ShotSpec["actors"][number]["attach"]>, f: number) => {
    const k = att.keys;
    let i = 1;
    while (i < k.length - 1 && f > k[i].f) i++;
    const p = k[Math.max(0, i - 1)], q = k[Math.min(i, k.length - 1)];
    const e = p === q ? 0 : ease(q.ease ?? "linear", Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f))));
    const mix = (x: number, y: number) => x + (y - x) * e, r0 = p.rot ?? [0, 0, 0], r1 = q.rot ?? r0;
    const w = att.flap ? Math.sin((f / att.flap.period) * Math.PI * 2) : 0, amp = att.flap?.amp ?? [0, 0, 0];
    pivot.position.set(mix(p.pos[0], q.pos[0]), mix(p.pos[1], q.pos[1]), mix(p.pos[2], q.pos[2]));
    pivot.rotation.set(...([0, 1, 2].map((n) => THREE.MathUtils.degToRad(mix(r0[n], r1[n]) + amp[n] * w)) as [number, number, number]));
  };
  const crowds = (spec.crowds ?? []).map((c, k) => {
    const built = buildCrowd({ ...c, seed: c.seed ?? seed + k });
    scene.add(built.object);
    return built;
  });
  const update = (local: number) => {
    actors.forEach(({ av, a, at, blob, path, high, pivot }, ai) => {
      const [x, z, dist, heading] = at(local), y = high(local);
      if (pivot) { ride(pivot, a.attach!, local); av.root.rotation.y = THREE.MathUtils.degToRad(a.yaw ?? 0); }
      else { av.root.position.set(x, y, z); av.root.rotation.y = a.yawKeys ? THREE.MathUtils.degToRad(evalTrack(a.yawKeys.map((k) => ({ ...k, ease: k.ease ?? "linear" })), local)) : heading; blob.position.set(x, y + 0.02, z); }
      if (a.pitchKeys) { // turn about the middle of the body, which stays where the upright body had it
        const th = THREE.MathUtils.degToRad(evalTrack(a.pitchKeys.map((k) => ({ ...k, ease: k.ease ?? "linear" })), local)), h = 2.8 * (a.scale ?? 1), yaw = av.root.rotation.y;
        av.root.rotation.order = "YXZ"; av.root.rotation.x = th;
        av.root.position.set(x - h * Math.sin(th) * Math.sin(yaw), y + h - h * Math.cos(th), z - h * Math.sin(th) * Math.cos(yaw));
      }
      // a walker's steps follow the ground: the loop advances with the distance covered, not with time
      if (av.bump && a.bumpAt !== undefined) {
        const u = (local - a.bumpAt) / 8;
        av.bump.visible = u > 0;
        av.bump.scale.setScalar(Math.max(0.01, ease("backOut", Math.min(1, Math.max(0, u)))));
      }
      if (a.propHideAt !== undefined) { const held = av.root.getObjectByName(a.prop ?? ""); if (held) held.visible = local < a.propHideAt; }
      if (a.flushKeys) av.flush(evalTrack(a.flushKeys.map((k) => ({ ...k, ease: k.ease ?? "linear" })) as never, local));
      if (a.squashKeys) {
        const sq = evalTrack(a.squashKeys.map((k) => ({ ...k, ease: k.ease ?? "linear" })) as never, local);
        const s = a.scale ?? 1;
        av.root.scale.set(s * (1 + 0.24 * sq), s * Math.max(0.25, 1 - 0.54 * sq), s * (1 + 0.22 * sq));
      }
      perform(av, a, local, seed, ai, (c) => (path && STRIDE[c.clip] ? (dist / STRIDE[c.clip]) * (clips.get(c.clip).period ?? 20) : local - c.at));
    });
    for (const { av, a } of actors) if (a.puffKeys || a.cheekKeys) {
      const track = (keys: { f: number; v: number; ease?: string }[]) => evalTrack(keys.map((k) => ({ ...k, ease: k.ease ?? "linear" })) as never, local);
      av.puff(a.puffKeys ? track(a.puffKeys) : 0, a.cheekKeys ? track(a.cheekKeys) : 0);
    }
    evalCamera(camera, spec.camera, local, seed);
    for (const c of crowds) c.update(local);
    for (const v of fx) if (v.anchors) v.update(local, camera); // riders' hands and feet are read below
    fx.forEach((v, k) => { if (held[k]) v.object.userData.hands = held[k]!.map((h) => { h.updateWorldMatrix(true, false); return h.getWorldPosition(new THREE.Vector3()); }); });
    fx.forEach((v, k) => {
      const f = feet[k], h = heads[k], world = (o: THREE.Object3D) => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };
      if (f) v.object.userData.feet = { L: world(f.L), R: world(f.R) };
      if (h) { h.updateWorldMatrix(true, false); v.object.userData.head = h.matrixWorld; }
      const b = bodies[k];
      if (b) { b.chest.updateWorldMatrix(true, false); b.nose.updateWorldMatrix(true, false); v.object.userData.body = { chest: b.chest.matrixWorld, nose: b.nose.matrixWorld }; }
    });
    for (const v of fx) {
      if (v.follow >= 0 && actors[v.follow]) {
        const who = actors[v.follow], [x, z] = who.at(local - v.lag);
        v.object.position.set(x - who.a.pos[0], who.high(local - v.lag) - (who.a.y ?? 0), z - who.a.pos[1]);
      }
      if (v.tipOf >= 0) {   // the line starts at the tip of this actor's rod
        const rod = actors[v.tipOf]?.av.root, tip = rod?.getObjectByName("rodTip");
        if (tip) { tip.updateWorldMatrix(true, false); tip.getWorldPosition((v.object.userData.from ??= new THREE.Vector3())); }
        const crank = rod?.getObjectByName("rodCrank");
        if (crank) crank.rotation.x = local * v.reel;
      }
      const lips = v.mouthOf >= 0 ? actors[v.mouthOf]?.mouth : undefined;
      if (lips) { lips.updateWorldMatrix(true, false); lips.getWorldPosition(v.object.position); }
      v.update(local, camera);
    }
    for (const v of setFx) v.update(local, camera);
    if (camAnchor) { camAnchor.updateWorldMatrix(true, false); camera.applyMatrix4(camAnchor.matrixWorld); camera.updateMatrixWorld(); }
  };
  return { stage: { scene, camera, post: look.post }, spec, start, update, seed };
};

programs.add("reel", (e, props) => {
  const file = shotsFile.parse(props);
  const CAST = castFile.parse(file.cast ?? cast); // a video brings its own characters; data/cast.json is only the fallback
  const starts: number[] = [];
  let total = 0;
  for (const s of file.shots) { starts.push(total); total += s.frames; }
  const built = new Map<number, Built>();
  // a time t in (n-1, n] belongs to whole frame n, so sub-frame samples never cross a cut
  const at = (t: number) => {
    const n = Math.min(total - 1, Math.max(0, Math.ceil(t)));
    let i = starts.length - 1;
    while (i > 0 && starts[i] > n) i--;
    let b = built.get(i);
    if (!b) {
      // keep at most two shots alive (the one being drawn and its neighbour); a 100-shot video would otherwise exhaust the GPU
      for (const [k, old] of built) if (built.size >= 2 && k !== i) { e.release(old.stage); built.delete(k); }
      built.set(i, (b = buildShot(e, file.shots[i], starts[i], i, CAST)));
    }
    return b;
  };
  return {
    update: (t) => {
      const b = at(t);
      b.update(t - b.start + (b.spec.startAt ?? 0));
      e.setStage(b.stage);
    },
    samples: (frame) => {
      const b = at(frame), mb = b.spec.motionBlur ?? "auto", local = frame - b.start + (b.spec.startAt ?? 0);
      if (mb === "off") return 1;
      if (Array.isArray(mb)) return mb.some(([a, z]) => local >= a && local <= z) ? SAMPLES : 1;
      const sp = cameraSpeed(b.stage.camera, b.spec.camera, local, b.seed);
      return sp.deg > BLUR_DEG || sp.move > BLUR_MOVE ? SAMPLES : 1;
    },
  };
});
