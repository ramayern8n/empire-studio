// Empire Cinema modern supermarket / variety store interior (`keychainStore`):
// Glossy PBR travertine/terrazzo retail tiles, bright recessed ceiling light panels,
// vibrant stocked retail shelving gondolas (snacks, plushies, candy jars, boxes — 3 depth layers, ZERO Z-fighting!),
// giant yellow-and-red "BIG DEAL MART" back banner, overhead aisle signs, shopping baskets, cart & potted shop plants.
// Clean open hero action aisle at x in [-4.5, +4.5], z in [-3.5, +4.5]; camera normally sits at +Z looking -Z.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeFloorTilePbr, makePlasterPbr } from "../tex/pbr";
import { makeCanvas, toTexture } from "../tex/textures";
import { addCinemaPottedPlant } from "./cinemaProps";

export type KeychainStoreParams = {
  /** show hanging aisle signs overhead */
  aisleSigns?: boolean;
};

export const KEYCHAIN_STORE_DEFAULTS: KeychainStoreParams = {
  aisleSigns: true,
};

const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);

const addMesh = (
  p: THREE.Object3D,
  geo: THREE.BufferGeometry,
  mat: THREE.Material | THREE.Material[],
  x = 0,
  y = 0,
  z = 0,
  cast = true,
  receive = true,
) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = receive;
  p.add(m);
  return m;
};

const makeBigDealBannerTex = () => {
  const { canvas, ctx: g } = makeCanvas(1024, 320);
  // Rich retail yellow background with subtle warm gradient
  const grad = g.createLinearGradient(0, 0, 0, 320);
  grad.addColorStop(0, "#ffd629");
  grad.addColorStop(1, "#f4bc18");
  g.fillStyle = grad;
  g.fillRect(0, 0, 1024, 320);

  // Subtle top/bottom red stripe borders
  g.fillStyle = "#d92228";
  g.fillRect(0, 0, 1024, 18);
  g.fillRect(0, 302, 1024, 18);

  // Left red price-tag badge with "%"
  g.save();
  g.translate(152, 160);
  g.rotate(-0.14);
  g.fillStyle = "#d92228";
  g.beginPath();
  g.roundRect(-86, -66, 172, 132, 18);
  g.fill();
  g.strokeStyle = "#fff6dc";
  g.lineWidth = 8;
  g.stroke();
  // Tag hole
  g.fillStyle = "#ffd629";
  g.beginPath();
  g.arc(-58, 0, 13, 0, Math.PI * 2);
  g.fill();
  // "%" symbol
  g.fillStyle = "#ffffff";
  g.font = "900 84px Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("%", 16, 4);
  g.restore();

  // Bold "BIG DEAL" lettering with clean dark drop shadow
  g.font = "900 132px Arial Black, Arial, sans-serif";
  g.textAlign = "left";
  g.textBaseline = "middle";
  g.fillStyle = "rgba(80,14,14,0.28)";
  g.fillText("BIG DEAL", 282, 146);
  g.fillStyle = "#d92228";
  g.fillText("BIG DEAL", 276, 138);

  // Subtitle bar
  g.fillStyle = "#1c2230";
  g.beginPath();
  g.roundRect(276, 212, 680, 56, 12);
  g.fill();
  g.fillStyle = "#ffe566";
  g.font = "800 34px Arial, sans-serif";
  g.textAlign = "center";
  g.fillText("LOW PRICES EVERY DAY  •  TOYS & GIFTS", 616, 241);

  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

const makeShelfHeaderTex = (title: string, sub: string) => {
  const { canvas, ctx: g } = makeCanvas(512, 160);
  g.fillStyle = "#ffd426";
  g.fillRect(0, 0, 512, 160);
  g.fillStyle = "#1c202a";
  g.fillRect(0, 0, 512, 14);
  g.fillRect(0, 146, 512, 14);
  g.fillStyle = "#1b1e26";
  g.font = "900 58px Arial Black, Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(title, 256, 62);
  g.fillStyle = "#d62026";
  g.font = "800 30px Arial, sans-serif";
  g.fillText(sub, 256, 118);
  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

const makeAisleSignTex = (num: string, label: string) => {
  const { canvas, ctx: g } = makeCanvas(512, 192);
  g.fillStyle = "#1f2a44";
  g.fillRect(0, 0, 512, 192);
  g.fillStyle = "#ffd426";
  g.fillRect(14, 14, 128, 164);
  g.fillStyle = "#1f2a44";
  g.font = "900 92px Arial Black, Arial, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(num, 78, 98);
  g.fillStyle = "#ffffff";
  g.font = "800 44px Arial, sans-serif";
  g.textAlign = "left";
  g.fillText(label, 168, 78);
  g.fillStyle = "#9ec4f5";
  g.font = "700 28px Arial, sans-serif";
  g.fillText("KEYCHAINS • SNACKS", 168, 134);
  const t = toTexture(canvas);
  t.anisotropy = 8;
  return t;
};

/** Detailed retail shelving unit with 5 shelves, metal uprights, price rails, and varied colorful products (zero purple!). */
const addRetailShelf = (
  scene: THREE.Object3D,
  x: number,
  z: number,
  rotY: number,
  width: number,
  seed: number,
  headerTitle = "BIG DEAL",
  headerSub = "LOW PRICES!",
) => {
  const r = rng(seed);
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  scene.add(g);

  const h = 8.4;
  const d = 1.8;
  const darkMetal = phys({ color: "#282e38", roughness: 0.42, metalness: 0.55 });
  const shelfDeck = phys({ color: "#eceae2", roughness: 0.52, metalness: 0.08 });
  const priceRail = phys({ color: "#ffd228", roughness: 0.45 });
  const backPanel = phys({ color: "#363d49", roughness: 0.72, metalness: 0.15 });

  // Back panel + lower kickplate + side frames
  addMesh(g, new THREE.BoxGeometry(width, h, 0.16), backPanel, 0, h / 2, -d / 2 + 0.08, true, true);
  addMesh(g, new THREE.BoxGeometry(width + 0.16, 0.72, d), darkMetal, 0, 0.36, 0, true, true);
  for (const s of [-1, 1]) {
    addMesh(g, new THREE.BoxGeometry(0.22, h + 0.2, d + 0.08), darkMetal, s * (width / 2 + 0.06), h / 2, 0.02, true, true);
  }

  // Header sign box perched cleanly on top
  const headMat = phys({ map: makeShelfHeaderTex(headerTitle, headerSub), roughness: 0.4 });
  addMesh(g, new THREE.BoxGeometry(width + 0.24, 1.35, 0.26), darkMetal, 0, h + 0.68, d / 2 - 0.15, true, true);
  addMesh(g, new THREE.PlaneGeometry(width, 1.15), headMat, 0, h + 0.68, d / 2 + 0.01, false, false);

  // Palette of crisp supermarket product colors (strictly NO purple!)
  const palette = ["#e03535", "#f09a24", "#2aa66a", "#2c82d6", "#f2cf2e", "#e8638c", "#26a8b8", "#f4f2ec", "#c94c2c"];
  const mats = palette.map((c) => phys({ color: c, roughness: 0.34, clearcoat: 0.35, clearcoatRoughness: 0.28 }));
  const capMat = phys({ color: "#faf8f4", roughness: 0.35 });

  // 5 stocked shelves
  for (let row = 0; row < 5; row++) {
    const sy = 0.85 + row * 1.48;
    addMesh(g, new THREE.BoxGeometry(width - 0.08, 0.14, d - 0.12), shelfDeck, 0, sy, 0.04, true, true);
    // Yellow price-tag rail on front lip (offset cleanly forward by +0.03 -> zero Z-fighting)
    addMesh(g, new THREE.BoxGeometry(width - 0.1, 0.18, 0.06), priceRail, 0, sy, d / 2 + 0.01, false, false);

    // Populate shelf with varied boxes, cans, and bottles
    const kind = (row + Math.floor(r() * 3)) % 3;
    const cols = Math.floor(width / 0.85);
    const step = (width - 0.7) / Math.max(1, cols - 1);
    for (let c = 0; c < cols; c++) {
      const px = -width / 2 + 0.38 + c * step + (r() - 0.5) * 0.06;
      const mat = mats[(Math.floor(c / 2) + row * 2 + seed) % mats.length];
      if (kind === 0) {
        // Cereal / snack boxes
        const bw = 0.56 + r() * 0.14;
        const bh = 0.82 + r() * 0.28;
        addMesh(g, new RoundedBoxGeometry(bw, bh, 0.42, 2, 0.04), mat, px, sy + 0.08 + bh / 2, 0.22, true, true);
        // White label band slightly proud of box front
        addMesh(g, new THREE.BoxGeometry(bw * 0.78, bh * 0.26, 0.04), capMat, px, sy + 0.08 + bh * 0.62, 0.44, false, false);
      } else if (kind === 1) {
        // Bottles / detergent jugs
        const rad = 0.22 + r() * 0.05;
        const bh = 0.76 + r() * 0.26;
        addMesh(g, new THREE.CylinderGeometry(rad * 0.86, rad, bh, 12), mat, px, sy + 0.08 + bh / 2, 0.2, true, true);
        addMesh(g, new THREE.CylinderGeometry(rad * 0.36, rad * 0.4, 0.2, 10), capMat, px, sy + 0.08 + bh + 0.1, 0.2, false, false);
      } else {
        // Plush / candy jars / round tubs
        const rad = 0.28 + r() * 0.06;
        const bh = 0.58 + r() * 0.22;
        addMesh(g, new THREE.CylinderGeometry(rad, rad, bh, 14), mat, px, sy + 0.08 + bh / 2, 0.22, true, true);
        addMesh(g, new THREE.CylinderGeometry(rad * 1.03, rad * 1.03, 0.12, 14), capMat, px, sy + 0.08 + bh + 0.06, 0.22, false, false);
      }
    }
  }
};

/** Classic chrome supermarket shopping cart parked in background depth. */
const addShoppingCart = (scene: THREE.Object3D, x: number, z: number, rotY: number) => {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  scene.add(g);

  const chrome = phys({ color: "#cfd6e0", roughness: 0.22, metalness: 0.88 });
  const redPlastic = phys({ color: "#d6242a", roughness: 0.35, clearcoat: 0.45 });
  const darkWheel = phys({ color: "#1d2026", roughness: 0.78 });

  // 4 caster wheels
  for (const sx of [-0.95, 0.95]) {
    for (const sz of [-1.25, 1.25]) {
      const w = addMesh(g, new THREE.CylinderGeometry(0.24, 0.24, 0.14, 14), darkWheel, sx, 0.24, sz);
      w.rotation.z = Math.PI / 2;
      addMesh(g, new THREE.CylinderGeometry(0.06, 0.06, 1.45, 8), chrome, sx, 1.0, sz);
    }
  }
  // Lower frame + wire basket frame
  addMesh(g, new THREE.BoxGeometry(2.0, 0.09, 2.7), chrome, 0, 0.65, 0);
  // Basket horizontal rails (clean open lattice)
  for (const ry of [1.75, 2.35, 2.95]) {
    addMesh(g, new THREE.BoxGeometry(2.15, 0.06, 0.06), chrome, 0, ry, -1.42);
    addMesh(g, new THREE.BoxGeometry(2.15, 0.06, 0.06), chrome, 0, ry, 1.42);
    addMesh(g, new THREE.BoxGeometry(0.06, 0.06, 2.84), chrome, -1.06, ry, 0);
    addMesh(g, new THREE.BoxGeometry(0.06, 0.06, 2.84), chrome, 1.06, ry, 0);
  }
  // Basket base + red handle bar
  addMesh(g, new THREE.BoxGeometry(2.1, 0.07, 2.8), chrome, 0, 1.7, 0);
  const handle = addMesh(g, new THREE.CylinderGeometry(0.09, 0.09, 2.24, 12), redPlastic, 0, 3.35, 1.65);
  handle.rotation.z = Math.PI / 2;
  for (const sx of [-1.06, 1.06]) {
    const arm = addMesh(g, new THREE.CylinderGeometry(0.055, 0.055, 0.58, 8), chrome, sx, 3.15, 1.52);
    arm.rotation.x = 0.52;
  }
};

export const buildKeychainStore = (scene: THREE.Object3D, p: KeychainStoreParams) => {
  const ceilY = 14.5;
  const backZ = -12.0;

  // 1. Glossy PBR terrazzo / ceramic retail tile floor
  const tilePbr = makeFloorTilePbr(311, 14, 14);
  const floorMat = phys({
    map: tilePbr.map,
    bumpMap: tilePbr.bumpMap,
    bumpScale: 0.018,
    roughnessMap: tilePbr.roughnessMap,
    roughness: 0.34,
    clearcoat: 0.42,
    clearcoatRoughness: 0.24,
  });
  const floor = addMesh(scene, new THREE.PlaneGeometry(52, 46), floorMat, 0, 0, 4, false, true);
  floor.rotation.x = -Math.PI / 2;

  // 2. Warm architectural retail walls (tactile plaster PBR + clean baseboard trim)
  const wallPbr = makePlasterPbr("#d8d3c9", 412, 8, 3);
  const wallMat = phys({
    map: wallPbr.map,
    bumpMap: wallPbr.bumpMap,
    bumpScale: 0.024,
    roughnessMap: wallPbr.roughnessMap,
    roughness: 0.88,
  });
  const trimMat = phys({ color: "#2b323e", roughness: 0.55 });
  const warmAccentStripe = phys({ color: "#f2c428", roughness: 0.48 });

  // Back wall, left wall, right wall, front enclosure wall
  addMesh(scene, new THREE.BoxGeometry(44, ceilY, 0.6), wallMat, 0, ceilY / 2, backZ, false, true);
  addMesh(scene, new THREE.BoxGeometry(0.6, ceilY, 38), wallMat, -18, ceilY / 2, 5, false, true);
  addMesh(scene, new THREE.BoxGeometry(0.6, ceilY, 38), wallMat, 18, ceilY / 2, 5, false, true);
  addMesh(scene, new THREE.BoxGeometry(44, ceilY, 0.6), wallMat, 0, ceilY / 2, 22, false, true);

  // Dark slate baseboard + warm yellow supermarket wall accent stripe (offset cleanly +0.34 from wall center -> ZERO Z-fighting)
  addMesh(scene, new THREE.BoxGeometry(43.2, 0.68, 0.14), trimMat, 0, 0.34, backZ + 0.37, false, true);
  addMesh(scene, new THREE.BoxGeometry(43.2, 0.36, 0.12), warmAccentStripe, 0, 10.6, backZ + 0.36, false, false);

  // Structural retail pillars along the back wall for strong 3D architectural relief
  const pillarMat = phys({ color: "#c9c3b8", roughness: 0.78 });
  for (const px of [-14.2, -5.8, 5.8, 14.2]) {
    addMesh(scene, new RoundedBoxGeometry(1.1, ceilY, 1.1, 2, 0.06), pillarMat, px, ceilY / 2, backZ + 0.6, true, true);
    addMesh(scene, new THREE.BoxGeometry(1.22, 0.85, 1.22), trimMat, px, 0.425, backZ + 0.6, false, true);
  }

  // 3. Giant Iconic "BIG DEAL MART" Banner centered on the back wall (visible behind Brian & Nana in S1/S2/S3!)
  const bannerMat = phys({
    map: makeBigDealBannerTex(),
    roughness: 0.38,
    emissive: "#fff4d0",
    emissiveIntensity: 0.08,
  });
  addMesh(scene, new RoundedBoxGeometry(11.8, 3.6, 0.32, 2, 0.08), trimMat, 0.4, 7.6, backZ + 0.48, true, true);
  addMesh(scene, new THREE.PlaneGeometry(11.3, 3.25), bannerMat, 0.4, 7.6, backZ + 0.68, false, false);

  // 4. Ceiling with recessed LED troffer light fixtures (castShadow=false so Cinema key light illuminates characters!)
  const ceilMat = phys({ color: "#e5e3dc", roughness: 0.92 });
  addMesh(scene, new THREE.PlaneGeometry(46, 40), ceilMat, 0, ceilY, 5, false, false).rotation.x = Math.PI / 2;
  const fixtureFrame = phys({ color: "#9da4ae", roughness: 0.4, metalness: 0.5 });
  const ledGlow = phys({ color: "#ffffff", emissive: "#fff8eb", emissiveIntensity: 1.05, roughness: 0.2 });
  for (const lz of [-8.5, -2.5, 3.5, 9.5]) {
    for (const lx of [-9.5, -3.2, 3.2, 9.5]) {
      addMesh(scene, new THREE.BoxGeometry(3.4, 0.14, 1.15), fixtureFrame, lx, ceilY - 0.08, lz, false, false);
      addMesh(scene, new THREE.BoxGeometry(3.15, 0.08, 0.92), ledGlow, lx, ceilY - 0.16, lz, false, false);
    }
  }

  // Optional hanging aisle signs
  if (p.aisleSigns !== false) {
    const signMat = phys({ map: makeAisleSignTex("4", "GIFTS"), roughness: 0.35 });
    const wireMat = phys({ color: "#4a5260", metalness: 0.8, roughness: 0.3 });
    for (const [sx, sz] of [[-7.2, -5.8], [7.8, -5.8]] as [number, number][]) {
      addMesh(scene, new THREE.BoxGeometry(3.8, 1.4, 0.16), trimMat, sx, 11.4, sz, false, false);
      addMesh(scene, new THREE.PlaneGeometry(3.65, 1.28), signMat, sx, 11.4, sz + 0.11, false, false);
      for (const dx of [-1.4, 1.4]) {
        addMesh(scene, new THREE.CylinderGeometry(0.03, 0.03, 2.5, 6), wireMat, sx + dx, 13.3, sz, false, false);
      }
    }
  }

  // 5. Stocked supermarket shelves framing the aisle in 3 clean depth layers
  // Back wall left & right shelves + low center promo island so the giant "BIG DEAL" banner is 100% unobstructed!
  addRetailShelf(scene, -9.8, backZ + 1.3, 0, 6.2, 101, "BIG DEAL", "SNACKS & CANDY");
  addRetailShelf(scene, 10.2, backZ + 1.3, 0, 6.2, 103, "BIG DEAL", "LOW PRICES!");
  // Low center promotional table below the giant "BIG DEAL" banner (y = 0..2.7 -> leaves banner crystal clear!)
  const promoBase = phys({ color: "#282e38", roughness: 0.48, metalness: 0.35 });
  const promoTop = phys({ color: "#eceae2", roughness: 0.42 });
  addMesh(scene, new RoundedBoxGeometry(9.6, 2.2, 2.0, 2, 0.08), promoBase, 0.4, 1.1, backZ + 1.4, true, true);
  addMesh(scene, new THREE.BoxGeometry(9.8, 0.16, 2.15), promoTop, 0.4, 2.28, backZ + 1.4, true, true);
  const promoColors = ["#e03535", "#f09a24", "#2aa66a", "#2c82d6", "#f2cf2e", "#e8638c", "#26a8b8"];
  for (let i = 0; i < 9; i++) {
    const pm = phys({ color: promoColors[i % promoColors.length], roughness: 0.32, clearcoat: 0.35 });
    const bh = 0.65 + (i % 3) * 0.24;
    addMesh(scene, new RoundedBoxGeometry(0.82, bh, 0.82, 2, 0.06), pm, -3.6 + i * 1.0, 2.38 + bh / 2, backZ + 1.45, true, true);
  }

  // Left & right side aisle gondolas (keep wide open center aisle x in [-6.5, +6.5]!)
  addRetailShelf(scene, -11.5, -2.5, Math.PI / 2, 7.6, 201, "TOYS", "NEW ARRIVALS");
  addRetailShelf(scene, -11.5, 6.5, Math.PI / 2, 7.6, 202, "GIFTS", "SAVE 50%");
  addRetailShelf(scene, 11.5, -2.5, -Math.PI / 2, 7.6, 203, "SNACKS", "2 FOR $3");
  addRetailShelf(scene, 11.5, 6.5, -Math.PI / 2, 7.6, 204, "DRINKS", "ICE COLD!");

  // Background-right shopping cart & red hand-basket stack + potted plants for realistic retail life
  addShoppingCart(scene, 6.8, -6.2, -0.45);
  const basketMat = phys({ color: "#d6242a", roughness: 0.42, clearcoat: 0.25 });
  for (let i = 0; i < 4; i++) {
    addMesh(scene, new RoundedBoxGeometry(1.45, 0.55, 1.0, 2, 0.08), basketMat, -6.4, 0.3 + i * 0.28, -7.8, true, true);
  }
  addCinemaPottedPlant(scene, -13.6, 0, -9.2, 0.9, 501);
  addCinemaPottedPlant(scene, 13.6, 0, -9.2, 0.9, 502);
};
