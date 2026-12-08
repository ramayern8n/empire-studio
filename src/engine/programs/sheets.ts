// Preview sheets for authoring a video: they work with any cast (pass { cast } as props, or the default cast is used).
//   sheet.cast  — every character in a row, turning 12 degrees per frame
//   sheet.faces — every expression on the first character
//   sheet.clips — every clip on the first character, all starting at frame 0
import * as THREE from "three";
import defaultCast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { perform, type Performance } from "../anim/acting";
import { clips, evalClip } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { EXPRESSIONS } from "../avatar/faces";
import { dayRig, programs, type Engine } from "../Engine";

const castOf = (props: Record<string, unknown>) => castFile.parse(props.cast ?? defaultCast);
/** lay items out in rows facing the camera and frame them all */
const grid = (e: Engine, n: number, perRow: number, dx: number, dz: number, place: (i: number, x: number, z: number) => void) => {
  const rows = Math.ceil(n / perRow);
  for (let i = 0; i < n; i++) place(i, ((i % perRow) - (Math.min(n, perRow) - 1) / 2) * dx, -Math.floor(i / perRow) * dz);
  const w = Math.min(n, perRow) * dx, depth = rows * dz;
  const dist = Math.max(w / (2 * Math.tan((47 * Math.PI) / 360) * (e.width / e.height)), 12) + depth * 0.6;
  e.camera.position.set(0, 6 + rows * 2.2, dist);
  e.camera.lookAt(0, 2.2, -depth * 0.4);
};

programs.add("sheet.cast", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), ids = Object.keys(cast);
  const avatars: Avatar[] = [];
  grid(e, ids.length, 5, 4.4, 6.5, (i, x, z) => {
    const a = new Avatar(cast[ids[i]], "neutralTalk");
    a.root.position.set(x, 0, z);
    e.scene.add(a.root);
    avatars.push(a);
  });
  return (frame) => avatars.forEach((a) => (a.root.rotation.y = THREE.MathUtils.degToRad(frame * 12)));
});

programs.add("sheet.faces", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), def = cast[Object.keys(cast)[0]], names = Object.keys(EXPRESSIONS);
  // heads only, close enough to read every drawing; order matches Object.keys(EXPRESSIONS): left to right, top to bottom
  names.forEach((n, i) => {
    const a = new Avatar(def, n);
    a.showOnlyHead();
    a.root.position.set(((i % 6) - 2.5) * 1.9, -Math.floor(i / 6) * 1.9, 0);
    e.scene.add(a.root);
  });
  const rows = Math.ceil(names.length / 6), cy = 4.55 - ((rows - 1) * 1.9) / 2;
  e.camera.fov = 30;
  e.camera.updateProjectionMatrix();
  e.camera.position.set(0, cy, 17.5);
  e.camera.lookAt(0, cy, 0);
  return () => {};
});

programs.add("sheet.clips", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), def = cast[Object.keys(cast)[0]], ids = clips.ids().filter((c) => c !== "rest");
  const avatars: { a: Avatar; clip: string }[] = [];
  grid(e, ids.length, 4, 5.2, 7.5, (i, x, z) => {
    const a = new Avatar(def, "neutralTalk");
    a.root.position.set(x, 0, z);
    a.root.rotation.y = 0.35;
    e.scene.add(a.root);
    avatars.push({ a, clip: ids[i] });
  });
  return (frame) => avatars.forEach(({ a, clip }) => a.setPose(evalClip(clip, frame)));
});

/** soft light on a plain grey sweep, to compare a character with its reference picture */
const studioRig = (scene: THREE.Scene, sun: THREE.DirectionalLight) => {
  scene.background = new THREE.Color("#dcdade");
  sun.position.set(-3, 12, 13); sun.intensity = 2.5; sun.color.set("#fff6ec"); sun.shadow.radius = 6;
  const fill = new THREE.DirectionalLight("#e8ecff", 0.8); fill.position.set(10, 5, 7); scene.add(fill);
  const rim = new THREE.DirectionalLight("#ffffff", 0.9); rim.position.set(6, 9, -10); scene.add(rim);
  scene.traverse((o) => {
    if ((o as THREE.HemisphereLight).isHemisphereLight) { const h = o as THREE.HemisphereLight; h.color.set("#ffffff"); h.groundColor.set("#d9c8c4"); h.intensity = 1.55; }
    const m = o as THREE.Mesh;
    if (m.isMesh && m.geometry.type === "PlaneGeometry") m.material = new THREE.ShadowMaterial({ opacity: 0.13 });
  });
};

// sheet.acting — one character performing a list of segments back to back on the studio sweep, to judge gestures,
// expressions and talking in motion. props: { cast, character, shots: [{ frames, clips?, faces?, talk?, close? }], pick? }
// pick = frame numbers to draw instead of the whole performance (for contact sheets).
programs.add("sheet.acting", (e, props) => {
  const cast = castOf(props), def = cast[(props.character as string) ?? Object.keys(cast)[0]];
  const shots = (props.shots ?? [{ frames: 30 }]) as (Performance & { frames: number; close?: boolean })[];
  studioRig(e.scene, dayRig(e.scene, 10));
  const a = new Avatar(def, "neutralTalk");
  a.root.rotation.y = 0.12;
  e.scene.add(a.root);
  e.camera.fov = 30; e.camera.updateProjectionMatrix();
  const pick = props.pick as number[] | undefined;
  return (n) => {
    const frame = pick ? pick[Math.max(0, Math.min(pick.length - 1, Math.ceil(n)))] : n;
    let i = 0, start = 0;
    while (i < shots.length - 1 && frame >= start + shots[i].frames) start += shots[i++].frames;
    const shot = shots[i], local = frame - start;
    // each segment starts from the end of the one before, so the preview also shows how gestures blend
    const prev = shots[i - 1], carried = (prev?.clips ?? []).map((c) => ({ clip: c.clip, at: c.at - prev.frames }));
    perform(a, { ...shot, clips: [...carried, ...(shot.clips ?? [])] }, local, 7, 0);
    if (shot.close) { e.camera.position.set(0, 4.75, 10); e.camera.lookAt(0, 4.45, 0); }
    else { e.camera.position.set(0, 4.1, 19); e.camera.lookAt(0, 3.15, 0); }
  };
});

// sheet.turn — the first character (or props.character) from the front, side, back and other side, close up:
// the turnaround used to approve a new character against its reference image. props.night = true: under NIGHT_EMBER light.
programs.add("sheet.turn", (e, props) => {
  const cast = castOf(props), id = (props.character as string) ?? Object.keys(cast)[0];
  if (!cast[id]) throw new Error(`character "${id}" is not in the cast`);
  const sun = dayRig(e.scene, 14);
  if (props.studio) studioRig(e.scene, sun);
  if (props.night) {
    e.scene.background = new THREE.Color("#3a1d18");
    sun.color.set("#ffc49a"); sun.intensity = 3.3;
    e.scene.traverse((o) => { if ((o as THREE.HemisphereLight).isHemisphereLight) { const h = o as THREE.HemisphereLight; h.color.set("#8a5a50"); h.groundColor.set("#2a1410"); h.intensity = 1.1; } });
  }
  [0, 90, 180, 270].forEach((deg, i) => {
    const a = new Avatar(cast[id], (props.expression as string) ?? "smug");
    const head = !!props.head; // head=1: heads only, close up, to check hair, hats and faces
    if (head) a.showOnlyHead();
    a.root.position.set((i - 1.5) * (head ? 2.1 : 5.4), 0, 0);
    a.root.rotation.y = THREE.MathUtils.degToRad(deg);
    e.scene.add(a.root);
  });
  e.camera.fov = 30;
  e.camera.updateProjectionMatrix();
  if (props.hero) { // one picture of the front only, framed like a character reference
    e.scene.children.filter((o) => o instanceof THREE.Group).forEach((o, i) => { o.visible = i === 0; if (i === 0) { o.position.x = 0; o.rotation.y = Number(props.yaw ?? 0) * (Math.PI / 180); } });
    if (props.head) { e.camera.position.set(0, 5.0, 8.2); e.camera.lookAt(0, 4.72, 0); }
    else { e.camera.position.set(0, 3.5, 12.4); e.camera.lookAt(0, 2.93, 0); }
    return () => {};
  }
  if (props.studio && !props.head) { e.camera.fov = 16; e.camera.updateProjectionMatrix(); e.camera.position.set(0, 4.2, 31.5); e.camera.lookAt(0, 2.9, 0); }
  else if (props.head) { e.camera.position.set(0, 5.2, 6.6); e.camera.lookAt(0, 4.6, 0); }
  else { e.camera.position.set(0, 3.3, 16.5); e.camera.lookAt(0, 2.75, 0); }
  return () => {};
});
