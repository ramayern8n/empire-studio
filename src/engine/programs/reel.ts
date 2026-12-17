// The reel program: renders a list of shots (shots.json) back to back. Each shot gets its own stage (scene, camera,
// post chain), built the first time one of its frames is requested. Everything is a pure function of the frame.
import * as THREE from "three";
import cast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { shotsFile, type ShotSpec } from "../../schema/shots";
import { clips } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { EXPRESSIONS } from "../avatar/faces";
import { cameraSpeed, evalCamera } from "../camera/eval";
import { programs, type Engine, type Stage } from "../Engine";
import { applyLook, contactShadow, looks } from "../looks";
import { sets } from "../sets";
import { buildCrowd } from "../avatar/crowd";
import { vfx } from "../vfx";
import { perform } from "../anim/acting";

const STRIDE: Record<string, number> = { walk: 4.6, runLeaning: 6.5 }; // studs covered by one loop of the clip

const SAMPLES = 8; // the reference smears into about 8 discrete ghost copies
const BLUR_DEG = 0.45, BLUR_MOVE = 0.35; // per-frame camera turn (deg) / travel (studs) above which a frame is blurred

type Built = { stage: Stage; spec: ShotSpec; start: number; update: (local: number) => void; seed: number };

const buildShot = (e: Engine, spec: ShotSpec, start: number, index: number, CAST: ReturnType<typeof castFile.parse>): Built => {
  const scene = new THREE.Scene();
  const camera = e.makeCamera(spec.camera.fov ?? 47);
  const look = { ...looks.get(spec.look), ...(spec.lookOverrides as object | undefined) } as ReturnType<typeof looks.get>;
  const focus = spec.actors[0] ? new THREE.Vector3(spec.actors[0].pos[0], 2, spec.actors[0].pos[1]) : new THREE.Vector3(0, 2, 0);
  applyLook(scene, look, spec.shadow ? new THREE.Vector3(...spec.shadow.focus) : focus, spec.shadow?.extent ?? 14);
  const setFx = sets.get(spec.set)(scene, spec.setParams ?? {}, index * 7919 + 13) ?? [];
  const actors = spec.actors.map((a) => {
    const def = CAST[a.character];
    if (!def) throw new Error(`shot ${spec.id}: unknown character "${a.character}". Known: ${Object.keys(CAST).join(", ")}`);
    for (const c of a.clips ?? []) clips.get(c.clip); // fail early on unknown clips
    for (const f of a.faces ?? []) if (!EXPRESSIONS[f.v]) throw new Error(`shot ${spec.id}: unknown expression "${f.v}"`);
    const av = new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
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
    if (a.prop === "megaphone") {
      // a red-and-white cone megaphone held in the right hand, mouth forward (the arm is raised by a clip)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const red = new THREE.MeshStandardMaterial({ color: a.propColor ?? "#d8312a", roughness: 0.45 }), white = new THREE.MeshStandardMaterial({ color: "#f4f1e8", roughness: 0.45 }), dark = new THREE.MeshStandardMaterial({ color: "#1c1c20", roughness: 0.5 });
      const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.22, 1.2, 20, 1, true), red); cone.material.side = THREE.DoubleSide; cone.position.y = 0.6;
      const stripe = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.4, 0.22, 20, 1, true), white); stripe.material.side = THREE.DoubleSide; stripe.position.y = 0.5;
      const back = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.5, 14), dark); back.position.y = -0.2;
      const grip = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.5, 0.2), dark); grip.position.set(0, -0.15, -0.3);
      g.add(cone, stripe, back, grip);
      g.position.set(0, -0.4, 0.5); g.rotation.x = Math.PI / 2;   // mouth forward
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
    return { av, a, at, blob, path, high };
  });
  const seed = index * 7919 + 13;
  const fx = (spec.vfx ?? []).map((v, k) => {
    const built = vfx.get(v.type)(v as Record<string, any>, seed + k * 101);
    scene.add(built.object);
    const q = v as Record<string, any>;   // "follow": index of the actor this effect travels with, "lag": frames it trails behind
    return { ...built, follow: typeof q.follow === "number" ? (q.follow as number) : -1, lag: (q.lag as number) ?? 0 };
  });
  const crowds = (spec.crowds ?? []).map((c, k) => {
    const built = buildCrowd({ ...c, seed: c.seed ?? seed + k });
    scene.add(built.object);
    return built;
  });
  const update = (local: number) => {
    actors.forEach(({ av, a, at, blob, path, high }, ai) => {
      const [x, z, dist, heading] = at(local), y = high(local);
      av.root.position.set(x, y, z); av.root.rotation.y = heading; blob.position.set(x, y + 0.02, z);
      // a walker's steps follow the ground: the loop advances with the distance covered, not with time
      perform(av, a, local, seed, ai, (c) => (path && STRIDE[c.clip] ? (dist / STRIDE[c.clip]) * (clips.get(c.clip).period ?? 20) : local - c.at));
    });
    evalCamera(camera, spec.camera, local, seed);
    for (const c of crowds) c.update(local);
    for (const v of fx) {
      if (v.follow >= 0 && actors[v.follow]) {
        const who = actors[v.follow], [x, z] = who.at(local - v.lag);
        v.object.position.set(x - who.a.pos[0], who.high(local - v.lag) - (who.a.y ?? 0), z - who.a.pos[1]);
      }
      v.update(local, camera);
    }
    for (const v of setFx) v.update(local, camera);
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
