// Browser-side exporter bundled by export_pup_glb.ts: the approved code-route dog (`pupDog` kind "red") as static GLBs,
// one per face, so Blender gets exactly the same mesh, colours, eyes, ears and collar as the code version.
import * as THREE from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import { buildPupDog } from "../src/engine/vfx/pupDogs";

const FACES = ["serious", "curious", "scared", "wow", "happy", "proud", "cheeky", "effort"];
const SCALE = 0.14;   // dog units (about 2.7 at the back) -> metres: back at ~0.38 m, ears ~0.75 m

const post = async (url: string, body: BodyInit) => { const r = await fetch(url, { method: "POST", body }); if (!r.ok) throw new Error("post failed " + url); };

async function main() {
  const status = document.getElementById("status")!;
  for (const face of FACES) {
    for (const shades of [false, true]) {
      if (shades && face !== "proud" && face !== "wow") continue;
      const dog = buildPupDog({ kind: "red", scale: 1, faces: [{ f: 0, v: face }], shades: shades ? 0 : undefined });
      dog.update(0);
      const obj = dog.object as THREE.Object3D;
      obj.scale.setScalar(SCALE);
      obj.name = "PupDog_red";
      const holder = new THREE.Scene(); holder.add(obj);
      const glb = await new Promise<ArrayBuffer>((res, rej) => new GLTFExporter().parse(holder, (r) => res(r as ArrayBuffer), rej, { binary: true }));
      const name = `pupdog_red_${face}${shades ? "_shades" : ""}.glb`;
      await post(`/save?kind=pup&name=${name}`, glb);
      status.textContent = "saved " + name;
    }
  }
  await post("/done", "ok");
}
main().catch((e) => post("/error", String(e && e.stack || e)).catch(() => {}));
