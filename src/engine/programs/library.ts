// sheet.library — the pictures of the studio's visual library, one item per frame (see scripts/build_library.py).
// props: { cast, items: [{ kind: "turn", id, night? } | { kind: "face", id, name } | { kind: "clip", id, clip, f }] }
// Every avatar is built once; each frame shows one group and sets the camera and the light for it.
import * as THREE from "three";
import { castFile, characterDef } from "../../schema/cast";
import { evalClip } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { dayRig, programs } from "../Engine";

type Item = { kind: "turn" | "face" | "clip" | "part"; def?: unknown; view?: "head" | "body"; id: string; night?: boolean; name?: string; clip?: string; f?: number; face?: string };

programs.add("sheet.library", (e, props) => {
  const cast = castFile.parse(props.cast), items = props.items as Item[];
  const sun = dayRig(e.scene, 16);
  let hemi: THREE.HemisphereLight | undefined;
  e.scene.traverse((o) => { if ((o as THREE.HemisphereLight).isHemisphereLight) hemi = o as THREE.HemisphereLight; });
  const day = { bg: e.scene.background, sun: sun.color.clone(), power: sun.intensity, sky: hemi?.color.clone(), ground: hemi?.groundColor.clone(), fill: hemi?.intensity ?? 1 };
  const night = new THREE.Color("#3a1d18");
  const groups = new Map<string, { group: THREE.Group; avatars: Avatar[] }>();
  const key = (it: Item) => `${it.kind}:${it.id}:${it.name ?? it.clip ?? ""}`;
  for (const it of items) {
    if (groups.has(key(it))) continue;
    const def = it.kind === "part" ? characterDef.parse(it.def) : cast[it.id]; // a part is shown on a plain mannequin given in the item
    if (!def) throw new Error(`library: unknown character "${it.id}"`);
    const group = new THREE.Group(), avatars: Avatar[] = [];
    const make = (expression: string, x: number, yaw: number) => {
      const a = new Avatar(def, expression);
      a.root.position.set(x, 0, 0); a.root.rotation.y = yaw; group.add(a.root); avatars.push(a);
      return a;
    };
    if (it.kind === "part") [0, 90, 180, 270].forEach((deg, i) => { const a = make("dotSmile", (i - 1.5) * (it.view === "head" ? 2.6 : 5.4), THREE.MathUtils.degToRad(deg)); if (it.view === "head") a.showOnlyHead(); });
    else if (it.kind === "turn") [0, 90, 180, 270].forEach((deg, i) => make("dotSmile", (i - 1.5) * 5.4, THREE.MathUtils.degToRad(deg)));
    else if (it.kind === "face") make(it.name!, 0, 0).showOnlyHead();
    else make(it.face ?? "neutralTalk", 0, 0.35);
    group.visible = false; e.scene.add(group); groups.set(key(it), { group, avatars });
  }
  e.camera.fov = 30; e.camera.updateProjectionMatrix();
  return (frame) => {
    const it = items[Math.max(0, Math.min(items.length - 1, Math.ceil(frame)))], shown = groups.get(key(it))!;
    for (const g of groups.values()) g.group.visible = g === shown;
    if (it.kind === "clip") shown.avatars[0].setPose(evalClip(it.clip!, it.f ?? 0));
    if (it.kind === "face") { e.camera.position.set(0, 4.7, 6.4); e.camera.lookAt(0, 4.55, 0); }
    else if (it.kind === "part" && it.view === "head") { e.camera.position.set(0, 4.75, 8.6); e.camera.lookAt(0, 4.55, 0); }
    else if (it.kind === "turn" || it.kind === "part") { e.camera.position.set(0, 3.3, 16.5); e.camera.lookAt(0, 2.75, 0); }
    else { e.camera.position.set(0, 3.8, 18.5); e.camera.lookAt(0, 3.4, 0); }
    const dark = !!it.night;
    e.scene.background = dark ? night : day.bg;
    sun.color.copy(dark ? new THREE.Color("#ffc49a") : day.sun); sun.intensity = dark ? 3.3 : day.power;
    if (hemi) { hemi.color.copy(dark ? new THREE.Color("#8a5a50") : day.sky!); hemi.groundColor.copy(dark ? new THREE.Color("#2a1410") : day.ground!); hemi.intensity = dark ? 1.1 : day.fill; }
  };
});
