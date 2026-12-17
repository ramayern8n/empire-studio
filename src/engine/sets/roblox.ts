// The set "roblox": the real Studio Empire map (or one soundstage of it), from the files in public/map.
import * as THREE from "three";
import { mapGroup, mapLamps, type MapSpec } from "../roblox/build";

export type RobloxSetParams = {
  maps: MapSpec[];
  /** grass carried on to the horizon below the map, with far hills. Off for interiors */
  ground?: boolean;
  /** point lights taken from the map: the `count` nearest to `near` (of map file `maps[i]`) */
  lamps?: { near: [number, number, number]; count?: number; gain?: number; of?: number };
};

let hills: THREE.Group | null = null;
const farGround = () => {
  if (hills) return hills.clone();
  const g = new THREE.Group();
  const keep = <T extends { userData: Record<string, unknown> }>(x: T) => { x.userData.keep = true; return x; };
  const grass = keep(new THREE.MeshStandardMaterial({ color: "#4d8a45", roughness: 1 }));
  const dark = keep(new THREE.MeshStandardMaterial({ color: "#1f4f36", roughness: 1 }));
  const floor = new THREE.Mesh(keep(new THREE.PlaneGeometry(9000, 9000)), grass);
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.2;
  g.add(floor);
  const mound = keep(new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2));
  let s = 11;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 46; i++) {
    const a = (i / 46) * Math.PI * 2 + r() * 0.1, d = 2050 + r() * 520;
    const m = new THREE.Mesh(mound, grass);
    m.position.set(Math.cos(a) * d, -10, Math.sin(a) * d);
    m.scale.set(260 + r() * 260, 110 + r() * 210, 260 + r() * 200);
    g.add(m);
  }
  const pine = keep(new THREE.ConeGeometry(1, 1, 7));
  const pines = new THREE.InstancedMesh(pine, dark, 1400);
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < 1400; i++) {
    const a = r() * Math.PI * 2, d = 1830 + r() * 240, h = 34 + r() * 46;
    m4.compose(new THREE.Vector3(Math.cos(a) * d, h / 2 - 2, Math.sin(a) * d), new THREE.Quaternion(), new THREE.Vector3(h * 0.3, h, h * 0.3));
    pines.setMatrixAt(i, m4);
  }
  g.add(pines);
  hills = g;
  return g.clone();
};

export const buildRoblox = (scene: THREE.Scene, p: RobloxSetParams) => {
  for (const spec of p.maps) scene.add(mapGroup(spec));
  if (p.ground !== false) scene.add(farGround());
  if (p.lamps) {
    const spec = p.maps[p.lamps.of ?? 0];
    for (const l of mapLamps(spec, new THREE.Vector3(...p.lamps.near), p.lamps.count ?? 6, p.lamps.gain ?? 1)) scene.add(l);
  }
};
