// Browser side of export_shots_glb.ts: builds the real engine on a project's final.json, draws the asked global frames and
// saves each frozen frame (the whole scene + the camera) as a GLB, so Blender can render exactly what the code route shows.
import * as THREE from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import { Engine } from "../src/engine/Engine";
import "../src/engine/programs";
import { glbsIn, imgsIn, preloadGlb, preloadImg } from "../src/engine/vfx/glbProp";
import { hdrisIn, preloadHdri } from "../src/engine/looks/hdri";
import { mapsIn, preloadMap } from "../src/engine/roblox/data";

const post = async (url: string, body: BodyInit) => { const r = await fetch(url, { method: "POST", body }); if (!r.ok) throw new Error("post failed " + url); };

window.addEventListener("error", (e) => { post("/error", "window error: " + e.message).catch(() => {}); });
window.addEventListener("unhandledrejection", (e) => { post("/error", "rejection: " + String((e.reason && e.reason.stack) || e.reason)).catch(() => {}); });
async function main() {
  await post("/log", "start");
  const q = new URLSearchParams(location.search);
  const frames = (q.get("frames") || "").split(",").filter(Boolean).map(Number);
  const tag = q.get("tag") || "shot";
  const final = await (await fetch("/final.json")).json();
  const props = final.shots as Record<string, any>;
  const sf = (p: string) => "/public/" + p;
  const maps = mapsIn(props), hdris = hdrisIn(props);
  await Promise.all([maps.length ? preloadMap(maps, sf) : null, hdris.length ? preloadHdri(hdris, sf) : null, glbsIn(props).length ? preloadGlb(glbsIn(props), sf) : null, imgsIn(props).length ? preloadImg(imgsIn(props), sf) : null]);
  await post("/log", "preloaded");
  const canvas = document.createElement("canvas");
  const engine = new Engine(canvas, props.width, props.height, "reel", props, 1);
  await post("/log", "engine ok");
  for (const f of frames) {
    engine.renderFrame(f);
    await post("/log", "drew " + f);
    const stage = (engine as any).stage as { scene: THREE.Scene; camera: THREE.PerspectiveCamera };
    const cam = new THREE.PerspectiveCamera(stage.camera.fov, props.width / props.height, 0.1, 5000);
    stage.camera.updateMatrixWorld(true);
    stage.camera.matrixWorld.decompose(cam.position, cam.quaternion, cam.scale);
    cam.name = "ShotCamera";
    const info = { frame: f, fov: stage.camera.fov, aspect: props.width / props.height, near: stage.camera.near, far: stage.camera.far };
    const holder = new THREE.Scene(); holder.name = "Frame";
    holder.add(stage.scene.clone(false)); // keep a plain container
    const kids = [...stage.scene.children];
    const group = new THREE.Group(); group.name = "World";
    for (const k of kids) group.add(k.clone(true));
    holder.add(group); holder.add(cam);
    const glb = await new Promise<ArrayBuffer>((res, rej) => new GLTFExporter().parse(holder, (r) => res(r as ArrayBuffer), rej, { binary: true, onlyVisible: true, maxTextureSize: 2048 }));
    await post(`/save?name=${tag}_f${String(f).padStart(4, "0")}.glb`, glb);
    await post(`/save?name=${tag}_f${String(f).padStart(4, "0")}.json`, JSON.stringify(info));
  }
  await post("/done", "ok");
}
main().catch((e) => post("/error", String((e && e.stack) || e)).catch(() => {}));
