// ------------------------------------------------------------------------------------------------ the dog (v2)
/** a tapered limb between two points: radius rA at the start, rB at the end */
const taper = (g: THREE.Object3D, mat: THREE.Material, rA: number, rB: number) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rB, rA, 1, 12), mat); m.castShadow = true; g.add(m);
  return (a: THREE.Vector3, b: THREE.Vector3) => {
    const d = b.clone().sub(a), len = Math.max(1e-4, d.length());
    m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, len, 1); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  };
};
const earShape = () => {
  const sh = new THREE.Shape();
  sh.moveTo(-0.32, 0); sh.bezierCurveTo(-0.62, -0.35, -0.6, -1.15, -0.12, -1.3); sh.bezierCurveTo(0.34, -1.4, 0.5, -0.7, 0.34, 0); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.07, bevelSegments: 2, curveSegments: 8 });
  g.translate(0, 0, -0.08); return g;
};

type DogFace = { lid: number; lower: number; brow: number; browH: number; mouth: number; smile: number; tongue: number; wide: number; teeth: number };
const F = (o: Partial<DogFace>): DogFace => ({ lid: 0.1, lower: 0, brow: 0, browH: 0, mouth: 0, smile: 0.1, tongue: 0, wide: 1, teeth: 0, ...o });
const DOG_FACES: Record<string, DogFace> = {
  neutral: F({}),
  serious: F({ lid: 0.3, brow: 0.5, smile: -0.1 }),                                           // eyes on the road
  smug: F({ lid: 0.55, lower: 0.25, brow: -0.35, browH: 0.05, mouth: 0.08, smile: 0.9 }),     // half-lidded smirk
  happy: F({ lid: 0.12, brow: -0.4, browH: 0.12, mouth: 0.65, smile: 1, tongue: 1 }),         // mouth open, tongue out
  determined: F({ lid: 0.4, lower: 0.2, brow: 1, mouth: 0.25, smile: -0.5, teeth: 1 }),       // brows down, teeth showing
  wow: F({ lid: 0, brow: -0.8, browH: 0.3, mouth: 0.75, smile: 0, tongue: 0.3, wide: 1.45 }),
  scared: F({ lid: 0, brow: -1, browH: 0.35, mouth: 0.5, smile: -0.8, tongue: 0.1, wide: 1.5, teeth: 1 }),
  silly: F({ lid: 0.2, brow: -0.6, browH: 0.2, mouth: 0.9, smile: 1, tongue: 1.4, wide: 1.25 }), // tongue flapping in the wind
};

const buildDog = () => {
  const g = new THREE.Group();
  const fur = std({ color: "#d99a4c", roughness: 0.92 }), furD = std({ color: "#a86a2c", roughness: 0.92 }), furL = std({ color: "#f4deb6", roughness: 0.92 }), earM = std({ color: "#8f5624", roughness: 0.92 });
  const black = std({ color: "#15110f", roughness: 0.3 }), white = std({ color: "#fcf9f0", roughness: 0.25 }), pink = std({ color: "#ea6f80", roughness: 0.45 }), mouthIn = std({ color: "#7a1f2a", roughness: 0.6 });
  const pack = std({ color: "#1b2330", roughness: 0.8 }), packTrim = std({ color: "#f0a62c", roughness: 0.6 }), strap = std({ color: "#0f141c", roughness: 0.8 }), collarM = std({ color: "#da3a3a", roughness: 0.5 }), gold = std({ color: "#f2c230", roughness: 0.3, metalness: 0.6 });
  // torso: pivots at the hips and leans forward
  const hips = new THREE.Group(); hips.position.set(-0.9, 3.35, 0); g.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  add(torso, rblock(1.65, 2.5, 1.6, 0.6, 4), fur, [0.1, 1.2, 0]);
  add(torso, rblock(0.9, 1.9, 1.25, 0.38, 3), furL, [0.62, 1.05, 0]);                                // cream chest
  add(torso, rblock(1.3, 0.9, 1.45, 0.4, 3), furD, [-0.4, 1.95, 0]);                                 // darker back
  for (const z of [-1, 1]) add(torso, new THREE.SphereGeometry(0.62, 12, 10), fur, [-0.05, 0.1, z * 0.68], [0, 0, 0], [1.1, 1, 0.9]); // haunches
  // backpack with straps (stays big and black like the original)
  const bp = new THREE.Group(); bp.position.set(-1.0, 1.55, 0); torso.add(bp);
  add(bp, rblock(1.05, 2.2, 1.8, 0.32, 4), pack, [0, 0.1, 0]);
  add(bp, rblock(0.3, 1.1, 1.5, 0.12, 3), packTrim, [-0.62, -0.15, 0]);
  add(bp, rblock(0.85, 0.5, 1.6, 0.16, 3), pack, [0, 1.12, 0]);
  add(bp, new THREE.CylinderGeometry(0.1, 0.1, 1.2, 8), strap, [-0.62, 0.5, 0], [Math.PI / 2, 0, 0]);
  for (const z of [-0.55, 0.55]) add(torso, rblock(0.28, 2.1, 0.32, 0.08, 3), strap, [0.02, 1.55, z * 1.1], [0, 0, -0.14]);
  // propeller: a mast that pops out of the top of the backpack, two blades and a faint disc while it spins
  const prop = new THREE.Group(); prop.position.set(0, 1.35, 0); bp.add(prop);
  add(prop, new THREE.CylinderGeometry(0.13, 0.17, 1.5, 8), std({ color: "#9aa3ad", metalness: 0.6, roughness: 0.35 }), [0, 0.75, 0]);
  const blades = new THREE.Group(); blades.position.y = 1.55; prop.add(blades);
  add(blades, new THREE.SphereGeometry(0.3, 12, 8), std({ color: "#f0a62c", roughness: 0.4 }));
  const bladeM = std({ color: "#e8452c", roughness: 0.45 }), bladeT = std({ color: "#f4d23a", roughness: 0.45 });
  for (const s of [1, -1]) { add(blades, rblock(3.7, 0.07, 0.66, 0.03, 2), bladeM, [s * 2.0, 0, 0]); add(blades, rblock(0.85, 0.075, 0.68, 0.03, 2), bladeT, [s * 3.55, 0, 0]); }
  const discMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, fog: false });
  const dsk = new THREE.Mesh(new THREE.CircleGeometry(4.0, 28), discMat); dsk.rotation.x = -Math.PI / 2; dsk.position.y = 1.55; prop.add(dsk);
  // neck, collar with a gold tag, head
  const neck = new THREE.Group(); neck.position.set(0.55, 2.4, 0); torso.add(neck);
  const collar = add(neck, new THREE.TorusGeometry(0.78, 0.12, 8, 18), collarM, [0.02, 0.18, 0], [Math.PI / 2, 0, 0], [1, 1.05, 1]); void collar;
  add(neck, new THREE.CylinderGeometry(0.2, 0.2, 0.06, 12), gold, [0.82, 0.05, 0], [0, 0, Math.PI / 2]);
  const head = new THREE.Group(); head.position.set(0.2, 0.75, 0); neck.add(head);
  add(head, rblock(1.65, 1.45, 1.6, 0.55, 4), fur, [0, 0, 0]);                                           // skull
  add(head, rblock(0.9, 0.5, 1.5, 0.22, 3), furD, [0.0, 0.62, 0]);                                       // forehead patch
  for (const z of [-1, 1]) add(head, rblock(0.8, 0.7, 0.4, 0.2, 3), furL, [0.55, -0.35, z * 0.62]);     // cheeks
  const muzzle = add(head, rblock(1.25, 0.72, 0.95, 0.3, 4), furL, [1.0, -0.2, 0]); void muzzle;      // snout
  add(head, rblock(0.6, 0.38, 0.8, 0.16, 3), furL, [1.45, -0.04, 0], [0, 0, 0.12]);                     // snout tip
  add(head, rblock(0.42, 0.34, 0.6, 0.15, 3), black, [1.72, 0.14, 0]);                                  // nose
  add(head, rblock(0.1, 0.1, 0.12, 0.04, 2), white, [1.9, 0.2, -0.12]);                                 // nose shine
  const jaw = new THREE.Group(); jaw.position.set(0.55, -0.48, 0); head.add(jaw);
  add(jaw, rblock(1.0, 0.24, 0.8, 0.1, 3), furL, [0.45, -0.02, 0]);
  const inner = add(jaw, rblock(0.9, 0.12, 0.62, 0.05, 2), mouthIn, [0.45, 0.1, 0]);                    // the inside of the mouth shows when it opens
  const tongue = add(jaw, rblock(0.62, 0.1, 0.4, 0.05, 2), pink, [0.78, 0.07, 0]);
  const fang = [-1, 1].map((z) => add(jaw, rblock(0.12, 0.2, 0.1, 0.03, 2), white, [0.98, 0.2, z * 0.26]));
  // smile line: a flat part and a curled part on each side
  const smile = [-1, 1].map((z) => { const w = new THREE.Group(); w.position.set(1.12, -0.5, z * 0.5); head.add(w); add(w, rblock(0.62, 0.07, 0.06, 0.02, 1), black, [-0.3, 0, 0]); const c = new THREE.Group(); c.position.set(-0.62, 0, 0); w.add(c); add(c, rblock(0.36, 0.07, 0.06, 0.02, 1), black, [-0.17, 0, 0]); return c; });
  // eyes: sclera, pupil with a shine, an upper lid that comes down, a lower lid that comes up, and a brow tuft
  const eyes = [-1, 1].map((z) => {
    const eye = new THREE.Group(); eye.position.set(0.62, 0.24, z * 0.5); head.add(eye);
    const ball = add(eye, new THREE.SphereGeometry(0.34, 16, 12), white, [0, 0, 0], [0, 0, 0], [0.85, 1, 1]);
    const pupil = new THREE.Group(); ball.add(pupil); pupil.position.set(0.2, 0, 0);
    add(pupil, new THREE.SphereGeometry(0.19, 12, 10), black, [0.03, 0, 0]); add(pupil, new THREE.SphereGeometry(0.06, 8, 6), white, [0.17, 0.08, 0.04 * z]);
    const lid = add(eye, rblock(0.5, 0.42, 0.64, 0.14, 3), fur, [0.06, 0.4, 0]);
    const low = add(eye, rblock(0.46, 0.3, 0.6, 0.12, 3), furL, [0.06, -0.38, 0]);
    const brow = add(head, rblock(0.3, 0.14, 0.52, 0.06, 2), furD, [0.62, 0.78, z * 0.5]);
    return { eye, ball, pupil, lid, low, brow, z };
  });
  const ears = [-1, 1].map((z) => { const e = new THREE.Group(); e.position.set(-0.2, 0.62, z * 0.84); head.add(e); const m = add(e, earShape(), earM, [0, 0, 0], [0, 0, 0], [1, 1, 1]); m.position.set(0, 0, z * 0.02); return e; });
  // tail: four tapered segments that wag, a cream tip
  const tail = [0, 1, 2, 3].map(() => new THREE.Group()); tail[0].position.set(-0.8, 0.2, 0); hips.add(tail[0]);
  tail.forEach((t, i) => { add(t, rblock(0.34 - i * 0.05, 0.75, 0.34 - i * 0.05, 0.12, 2), i === 3 ? furL : fur, [0, 0.37, 0]); if (i > 0) { t.position.set(0, 0.7, 0); tail[i - 1].add(t); } });
  // legs and arms: tapered, with cream socks and paws with toes
  const legs = [0, 1].map(() => ({ thigh: taper(g, fur, 0.46, 0.3), shin: taper(g, fur, 0.3, 0.22), knee: add(g, new THREE.SphereGeometry(0.3, 10, 8), fur) }));
  const arms = [0, 1].map(() => ({ up: taper(g, fur, 0.33, 0.24), low: taper(g, furL, 0.24, 0.2), elbow: add(g, new THREE.SphereGeometry(0.25, 10, 8), fur) }));
  const paws = [0, 1, 2, 3].map((i) => { const p = new THREE.Group(); g.add(p); add(p, rblock(0.72, 0.36, 0.52, 0.16, 3), furL, [0.12, 0, 0]); for (const z of [-0.17, 0, 0.17]) add(p, new THREE.SphereGeometry(0.09, 6, 5), furD, [0.5, -0.02, z]); void i; return p; });
  return { group: g, hips, torso, neck, head, jaw, tongue, inner, fang, smile, eyes, ears, tail, legs, arms, paws, prop, blades, disc: discMat, face: (k: DogFace, look: [number, number]) => {
    for (const e of eyes) {
      e.lid.scale.y = 0.15 + k.lid * 1.1; e.lid.position.y = 0.62 - 0.21 * e.lid.scale.y - (k.wide - 1) * 0.1;
      e.low.scale.y = 0.2 + k.lower * 1.2; e.low.position.y = -0.62 + 0.15 * e.low.scale.y + (k.wide - 1) * 0.1;
      e.ball.scale.set(0.85 * k.wide, k.wide, k.wide);
      e.pupil.position.set(0.2, look[1] * 0.12, look[0] * 0.2 * (e.z > 0 ? 1 : 1));
      e.brow.position.y = 0.78 + k.browH * 0.4 + (k.brow < 0 ? -k.brow * 0.05 : 0); e.brow.rotation.x = e.z * k.brow * 0.45; e.brow.rotation.z = -Math.abs(k.brow) * 0.08;
    }
    jaw.rotation.z = -k.mouth * 0.6; inner.scale.y = 0.3 + k.mouth * 2.5; tongue.scale.set(1, 1, 1); tongue.position.set(0.78 + k.tongue * 0.18, 0.07 - k.mouth * 0.1 - k.tongue * 0.05, 0); tongue.rotation.z = -k.tongue * 0.55; tongue.visible = k.tongue > 0.02;
    tongue.scale.x = 0.6 + Math.min(1.5, k.tongue) * 0.7;
    fang.forEach((f) => { f.visible = k.teeth > 0.5 || k.mouth > 0.55; });
    smile.forEach((c) => { c.rotation.z = k.smile * 0.9; });
  } };
};

// ------------------------------------------------------------------------------------------------ the police car (v2: a real sedan silhouette)
const extrude = (pts: [number, number][], depth: number, bevel: number) => {
  const sh = new THREE.Shape(); pts.forEach(([x, y], i) => (i ? sh.lineTo(x, y) : sh.moveTo(x, y))); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 4 });
  geo.translate(0, 0, -depth / 2); return geo;
};
const quad = (a: number[], b: number[], c: number[], d: number[]) => {
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute([...a, ...b, ...c, ...a, ...c, ...d], 3)); geo.computeVertexNormals(); return geo;
};
const textPlane = (text: string, w: number, h: number, fg: string, font = 76) => {
  const c = document.createElement("canvas"); c.width = 512; c.height = Math.round(512 * h / w);
  const g = c.getContext("2d")!; g.fillStyle = fg; g.font = `900 ${font}px Arial, Helvetica, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, c.height / 2 + 4);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.4, polygonOffset: true, polygonOffsetFactor: -2 }));
};

// ------------------------------------------------------------------------------------------------ registration
export const registerVehicles = (vfx: Registry<VfxBuilder>) => {
  // ---- dogCyclist: params { keys, smooth, scale, frame, faces:[{f,v}], looks:[{f,v:[yaw,pitch]}], propOpen (frame), propRate, cadence, shadow }
  vfx.add("dogCyclist", (p, seed) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? true), scale: number = p.scale ?? 0.85, cadence: number = p.cadence ?? 0.62;
    const root = new THREE.Group(), rig = new THREE.Group(); root.add(rig);
    const bike = buildBike(p.frame ?? "#c9cfd6"), dog = buildDog(); rig.add(bike.group, dog.group);
    rig.scale.setScalar(scale);
    const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: disc(), color: "#000000", transparent: true, opacity: 0.4, depthWrite: false })); blob.rotation.x = -Math.PI / 2; root.add(blob);
    const faces = ((p.faces ?? [{ f: 0, v: "neutral" }]) as { f: number; v: string }[]).slice().sort((a, b) => a.f - b.f);
    const looks = ((p.looks ?? [{ f: 0, v: [0, 0] }]) as { f: number; v: [number, number] }[]).slice().sort((a, b) => a.f - b.f);
    const open: number = p.propOpen ?? 1e9, rate: number = p.propRate ?? 1.1, ped = { L: new THREE.Vector3(), R: new THREE.Vector3() };
    const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), E = new THREE.Euler(0, 0, 0, "YZX");
    return { object: root, update: (f) => {
      const t = track.at(f), d = track.dist(f), ground = p.ground ?? 0;
      rig.position.copy(t.p); E.set(t.roll, t.yaw, t.pitch); rig.rotation.copy(E);
      const R = 1.35, spin = d / (R * scale);
      bike.wf.rotation.z = -spin; bike.wr.rotation.z = -spin;
      const ang = -(d / scale) * cadence * 0.5; bike.pedal(ang, ped);
      let fk = faces[0]; for (const q of faces) if (f >= q.f) fk = q;
      let lk = looks[0]; for (const q of looks) if (f >= q.f) lk = q;
      dog.face(DOG_FACES[fk.v] ?? DOG_FACES.neutral, lk.v);
      const bob = 0.07 * Math.sin(ang * 2), lean = 0.2;
      dog.hips.position.y = 3.35 + bob; dog.torso.rotation.z = -lean + 0.03 * Math.sin(ang);
      dog.neck.rotation.z = lean * 0.7; dog.head.rotation.z = 0.05 * Math.sin(ang * 2 + 1) + (lk.v[1] > 0.3 ? 0.12 : 0); dog.head.rotation.y = lk.v[0] * 0.5;
      // legs: hips to pedals with the knee forward
      ([[ped.L, -0.62, 0], [ped.R, 0.62, 1]] as [THREE.Vector3, number, number][]).forEach(([pd, z, i]) => {
        const h = new THREE.Vector3(-0.9, 3.0 + bob, z * 0.8), foot = pd.clone(); foot.z = z;
        const [kx, ky, ex, ey] = ik2(h.x, h.y, foot.x - 0.2, foot.y + 0.2, 1.6, 1.6, 1);
        A.set(kx, ky, z); C.set(ex, ey, z);
        dog.legs[i].thigh(h, A); dog.legs[i].shin(A, C); dog.legs[i].knee.position.copy(A);
        dog.paws[i].position.set(foot.x + 0.12, foot.y + 0.06, z); dog.paws[i].rotation.z = -0.1;
      });
      // arms: shoulders to the handlebar grips
      dog.torso.updateMatrixWorld(); rig.updateMatrixWorld();
      ([[0, -0.62], [1, 0.62]] as [number, number][]).forEach(([i, z]) => {
        const s0 = new THREE.Vector3(0.35, 2.1, z * 0.7); dog.torso.localToWorld(s0); rig.worldToLocal(s0);
        const grip = new THREE.Vector3(1.4, 3.75, z * 1.4);
        const [ex, ey, hx, hy] = ik2(s0.x, s0.y, grip.x, grip.y, 1.5, 1.5, -1);
        A.set(ex, ey, s0.z + z * 0.3); C.set(hx, hy, z * 1.3);
        dog.arms[i].up(s0, A); dog.arms[i].low(A, C); dog.arms[i].elbow.position.copy(A);
        dog.paws[2 + i].position.set(hx + 0.05, hy - 0.12, z * 1.3); dog.paws[2 + i].rotation.z = -0.5;
      });
      // wind: floppy ears flying back, a wagging tail and a flapping tongue
      const wind = Math.min(1.5, track.dist(f + 1) - track.dist(f)), fl = Math.sin(f * 0.8 + seed) * 0.25 * wind;
      dog.ears.forEach((e, i) => { e.rotation.z = -(0.08 + wind * 0.7) + fl * (i ? 1 : 0.8); e.rotation.x = (i ? -1 : 1) * (0.22 + Math.abs(fl) * 0.6); });
      dog.tail[0].rotation.z = 2.0 + 0.2 * Math.sin(f * 0.6); dog.tail[1].rotation.z = 0.4 + 0.3 * Math.sin(f * 0.6 - 0.9); dog.tail[2].rotation.z = 0.3 + 0.32 * Math.sin(f * 0.6 - 1.8); dog.tail[3].rotation.z = 0.25 + 0.34 * Math.sin(f * 0.6 - 2.6);
      dog.tail.forEach((tl, i) => { tl.rotation.x = 0.12 * Math.sin(f * 0.6 - i); });
      if (dog.tongue.visible) dog.tongue.rotation.z += 0.16 * Math.sin(f * 1.3) * wind;
      // propeller pops out with an overshoot and spins up
      const u = (f - open) / 8, pop = f < open ? 0 : backOut(Math.min(1, u)), spinT = Math.max(0, f - open - 3);
      dog.prop.scale.set(Math.max(0.0001, pop), Math.max(0.0001, pop), Math.max(0.0001, pop)); dog.prop.visible = pop > 0.001;
      dog.blades.rotation.y = spinT * rate * Math.min(1, spinT / 18); dog.disc.opacity = f > open + 14 ? 0.3 : 0;
      const h = Math.max(0, t.p.y - ground), k = scale * 4.2 * (1 + h * 0.03);
      blob.position.set(t.p.x, ground + 0.04, t.p.z); blob.scale.set(k * 1.5, k, 1); (blob.material as THREE.MeshBasicMaterial).opacity = (p.shadow ?? 0.4) / (1 + h * 0.18);
    } };
  });

  // ---- policeCar: params { keys, smooth, siren, flash, glow, text, brake: [from, to] }
  vfx.add("policeCar", (p) => {
    const track = makeTrack(p.keys ?? [{ f: 0, pos: [0, 0, 0] }], p.smooth ?? false), root = new THREE.Group(), car = new THREE.Group(); root.add(car);
    const white = std({ color: "#f5f6f8", roughness: 0.22, metalness: 0.25 }), blue = std({ color: "#1b4fb0", roughness: 0.3, metalness: 0.2 }), dark = std({ color: "#17181c", roughness: 0.5 }), chrome = std({ color: "#d4d9e0", roughness: 0.2, metalness: 0.85 });
    const glass = new THREE.MeshStandardMaterial({ color: "#8fb0d0", roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide });
    const headM = std({ color: "#fff6d2", emissive: new THREE.Color("#fff0b0"), emissiveIntensity: 0.9 }), tailM = std({ color: "#d42a24", emissive: new THREE.Color("#d42a24"), emissiveIntensity: 0.5 });
    const seat = std({ color: "#2a2d34", roughness: 0.8 });
    // body: the side profile extruded, bevelled so every edge is soft
    add(car, extrude([[-5.9, 1.0], [-6.0, 2.2], [-5.5, 2.75], [-3.4, 2.9], [2.4, 2.9], [4.4, 2.62], [5.8, 2.32], [6.0, 1.8], [5.9, 1.0]], 4.8, 0.4), white);
    // blue livery on both sides with the lettering over it
    const livery = extrude([[-5.7, 1.35], [5.3, 1.35], [5.3, 2.0], [0.2, 2.05], [-5.7, 2.75]], 0.04, 0);
    for (const z of [-1, 1]) { const m = add(car, livery, blue, [0, 0, z * 2.83]); if (z < 0) m.rotation.y = Math.PI; }
    for (const z of [-1, 1]) { const tp = textPlane(p.text ?? "POLICE", 3.9, 0.62, "#ffffff", 72); tp.position.set(-0.6, 1.75, z * 2.86); tp.rotation.y = z > 0 ? 0 : Math.PI; car.add(tp); }
    const hoodText = textPlane(p.text ?? "POLICE", 3.0, 0.8, "#1b4fb0", 90); hoodText.rotation.set(-Math.PI / 2, 0, Math.PI / 2); hoodText.position.set(4.4, 2.95, 0); hoodText.rotation.order = "YXZ"; hoodText.rotation.set(-Math.PI / 2 + 0.12, 0, -Math.PI / 2); car.add(hoodText);
    for (const z of [-1, 1]) {
      add(car, rblock(0.06, 1.6, 0.06, 0.02, 1), dark, [-0.85, 2.35, z * 2.84]); add(car, rblock(0.06, 1.2, 0.06, 0.02, 1), dark, [2.4, 2.3, z * 2.84]); add(car, rblock(0.06, 1.2, 0.06, 0.02, 1), dark, [-3.2, 2.3, z * 2.84]);   // door seams
      add(car, rblock(0.7, 0.14, 0.16, 0.05, 2), chrome, [-1.5, 2.85, z * 2.86]); add(car, rblock(0.7, 0.14, 0.16, 0.05, 2), chrome, [1.7, 2.85, z * 2.86]);                                                     // handles
      add(car, rblock(0.55, 0.5, 0.22, 0.1, 3), white, [2.0, 4.0, z * 3.1]); add(car, rblock(0.08, 0.08, 0.5, 0.02, 1), dark, [2.0, 3.7, z * 2.85]);                                                           // mirrors
    }
    // greenhouse: roof, pillars, glass
    add(car, rblock(3.8, 0.32, 5.1, 0.15, 3), white, [-0.45, 5.62, 0]);
    const pillar = (a: number[], b: number[]) => { const f = limb(car, white, 0.17); f(new THREE.Vector3(...a), new THREE.Vector3(...b)); };
    for (const z of [-1, 1]) { const zz = z * 2.5; pillar([2.75, 3.35, zz], [1.35, 5.55, zz]); pillar([-3.6, 3.35, zz], [-2.3, 5.55, zz]); pillar([-0.8, 3.35, zz], [-0.8, 5.55, zz]); }
    add(car, quad([2.75, 3.4, -2.45], [2.75, 3.4, 2.45], [1.4, 5.5, 2.45], [1.4, 5.5, -2.45]), glass);
    add(car, quad([-3.6, 3.4, 2.45], [-3.6, 3.4, -2.45], [-2.3, 5.5, -2.45], [-2.3, 5.5, 2.45]), glass);
    for (const z of [-1, 1]) {
      const sh = new THREE.Shape([new THREE.Vector2(-0.55, 3.4), new THREE.Vector2(2.6, 3.4), new THREE.Vector2(1.5, 5.45), new THREE.Vector2(-0.55, 5.45)]); const w1 = new THREE.Mesh(new THREE.ShapeGeometry(sh), glass); w1.position.z = z * 2.5; car.add(w1);
      const sh2 = new THREE.Shape([new THREE.Vector2(-3.5, 3.4), new THREE.Vector2(-1.05, 3.4), new THREE.Vector2(-1.05, 5.45), new THREE.Vector2(-2.4, 5.45)]); const w2 = new THREE.Mesh(new THREE.ShapeGeometry(sh2), glass); w2.position.z = z * 2.5; car.add(w2);
    }
    // interior: seats, dashboard, steering wheel
    add(car, rblock(0.5, 2.0, 1.7, 0.2, 3), seat, [-0.7, 3.6, -1.35], [0, 0, 0.12]); add(car, rblock(0.5, 2.0, 1.7, 0.2, 3), seat, [-0.7, 3.6, 1.35], [0, 0, 0.12]);
    add(car, rblock(0.3, 0.5, 0.9, 0.12, 3), seat, [-0.75, 4.75, -1.35]); add(car, rblock(0.3, 0.5, 0.9, 0.12, 3), seat, [-0.75, 4.75, 1.35]);
    add(car, rblock(1.7, 0.4, 1.7, 0.15, 3), seat, [0.4, 3.0, -1.35]); add(car, rblock(1.7, 0.4, 1.7, 0.15, 3), seat, [0.4, 3.0, 1.35]);
    add(car, rblock(0.5, 2.0, 5.2, 0.2, 3), seat, [-3.0, 3.8, 0], [0, 0, 0.1]); add(car, rblock(1.4, 0.4, 5.2, 0.15, 3), seat, [-2.0, 3.0, 0]);
    add(car, rblock(1.1, 0.8, 5.2, 0.25, 3), dark, [2.3, 3.5, 0], [0, 0, -0.12]); add(car, new THREE.TorusGeometry(0.55, 0.08, 6, 18), dark, [1.65, 4.05, -1.35], [0, Math.PI / 2 + 0.3, 0]);
    add(car, rblock(1.0, 0.7, 0.7, 0.2, 3), dark, [0.9, 3.35, 0]);
    // wheels with arches, spinning hub caps
    const wheels: THREE.Group[] = [];
    for (const [x, z] of [[3.9, -2.45], [3.9, 2.45], [-3.9, -2.45], [-3.9, 2.45]] as [number, number][]) {
      const w = new THREE.Group(); w.position.set(x, 1.15, z); car.add(w); wheels.push(w);
      add(w, new THREE.CylinderGeometry(1.15, 1.15, 0.9, 22), dark, [0, 0, 0], [Math.PI / 2, 0, 0]);
      add(w, new THREE.CylinderGeometry(0.72, 0.72, 0.94, 18), chrome, [0, 0, 0], [Math.PI / 2, 0, 0]);
      for (let i = 0; i < 5; i++) add(w, new THREE.BoxGeometry(1.2, 0.09, 0.08), dark, [0, 0, z > 0 ? 0.48 : -0.48], [0, 0, (i / 5) * Math.PI]);
      add(w, new THREE.CylinderGeometry(0.16, 0.16, 0.99, 10), dark, [0, 0, 0], [Math.PI / 2, 0, 0]);
      add(car, new THREE.CylinderGeometry(1.42, 1.42, 0.08, 24), dark, [x, 1.15, z > 0 ? 2.78 : -2.78], [Math.PI / 2, 0, 0]);
    }
    // front: grille, headlights, bumper, plate; rear: lights, bumper
    add(car, rblock(0.5, 0.75, 6.0, 0.22, 3), dark, [6.2, 1.15, 0]); add(car, rblock(0.2, 0.8, 2.6, 0.08, 2), dark, [6.05, 2.0, 0]);
    for (const dy of [-0.2, 0, 0.2]) add(car, rblock(0.1, 0.07, 2.5, 0.02, 1), chrome, [6.18, 2.0 + dy, 0]);
    add(car, rblock(0.12, 0.45, 1.3, 0.05, 2), white, [6.3, 1.2, 0]);
    for (const z of [-2.0, 2.0]) { add(car, rblock(0.3, 0.62, 1.2, 0.2, 3), chrome, [5.95, 2.45, z]); add(car, rblock(0.3, 0.5, 1.0, 0.18, 3), headM, [6.05, 2.45, z]); add(car, rblock(0.24, 0.3, 0.5, 0.1, 2), headM, [6.15, 1.5, z * 1.15]); }
    add(car, rblock(0.5, 0.75, 6.0, 0.22, 3), dark, [-6.2, 1.15, 0]);
    for (const z of [-2.0, 2.0]) add(car, rblock(0.25, 0.5, 1.2, 0.15, 2), tailM, [-6.0, 2.35, z]);
    add(car, rblock(0.12, 0.4, 1.3, 0.05, 2), white, [-6.3, 1.5, 0]);
    add(car, new THREE.CylinderGeometry(0.04, 0.04, 2.2, 6), dark, [-4.0, 3.95, -1.2], [0, 0, -0.35]);
    // roof light bar: red and blue lenses flash in turn
    add(car, rblock(1.1, 0.3, 4.0, 0.12, 2), dark, [-0.45, 5.95, 0]);
    const blueM = std({ color: "#2060ff", emissive: new THREE.Color("#2060ff"), emissiveIntensity: 0 }), redM = std({ color: "#ff2a1a", emissive: new THREE.Color("#ff2a1a"), emissiveIntensity: 0 });
    add(car, rblock(0.85, 0.5, 1.6, 0.22, 3), blueM, [-0.45, 6.2, 1.0]); add(car, rblock(0.85, 0.5, 1.6, 0.22, 3), redM, [-0.45, 6.2, -1.0]); add(car, rblock(0.8, 0.4, 0.5, 0.15, 3), std({ color: "#f4f4f4", emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0.3 }), [-0.45, 6.15, 0]);
    const lights: THREE.PointLight[] = [];
    if (p.lights !== false) for (const [c, z] of [["#2a5cff", 3.2], ["#ff2a20", -3.2]] as [string, number][]) { const l = new THREE.PointLight(c, 0, 24, 1.7); l.position.set(-0.45, 6.6, z); car.add(l); lights.push(l); }
    const gap: number = p.flash ?? 3, on: boolean = p.siren !== false, brake = (p.brake ?? [1e9, 1e9]) as number[];
    return { object: root, update: (f) => {
      const t = track.at(f), d = track.dist(f);
      car.position.copy(t.p); car.rotation.set(t.roll, t.yaw, t.pitch, "YZX");
      wheels.forEach((w) => { w.rotation.z = -d / 1.15; });
      const phase = on ? Math.floor(f / gap) % 2 : -1, a = phase === 0 ? 1 : 0, b = phase === 1 ? 1 : 0;
      blueM.emissiveIntensity = a * 2.4 + 0.12; redM.emissiveIntensity = b * 2.4 + 0.12;
      tailM.emissiveIntensity = f >= brake[0] && f <= brake[1] ? 2.4 : 0.5;
      if (lights.length) { lights[0].intensity = a * (p.glow ?? 22); lights[1].intensity = b * (p.glow ?? 22); }
    } };
  });

