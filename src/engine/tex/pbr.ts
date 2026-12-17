// Reusable procedural PBR texture pair generators (albedo + bump + roughness maps).
// Deterministic (seeded RNG), designed to give Three.js materials tactile depth like Blender PBR shaders.
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "./textures";

export type PbrMaps = {
  map: THREE.CanvasTexture;
  bumpMap: THREE.CanvasTexture;
  roughnessMap: THREE.CanvasTexture;
};

const toLinearTex = (canvas: HTMLCanvasElement, rx = 1, ry = 1) => {
  const t = new THREE.CanvasTexture(canvas);
  t.colorSpace = THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 8;
  return t;
};

const toColorTex = (canvas: HTMLCanvasElement, rx = 1, ry = 1) => {
  const t = toTexture(canvas, [rx, ry]);
  t.anisotropy = 8;
  return t;
};

/** Diagonal twill denim with subtle fading, realistic golden stitch lines, weave bump & fabric roughness. */
export function makeDenimPbr(baseHex = "#344e78", seed = 101): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  const base = new THREE.Color(baseHex);
  const light = base.clone().offsetHSL(0, -0.04, 0.12);
  const dark = base.clone().offsetHSL(0, 0.04, -0.1);

  g.fillStyle = `#${base.getHexString()}`;
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#d8d8d8"; // mostly matte cotton (~0.85)
  rm.fillRect(0, 0, S, S);

  // Fine diagonal twill lines
  for (let i = -S; i < S * 2; i += 4) {
    const shade = (r() - 0.5) * 0.14;
    g.strokeStyle = shade > 0 ? `rgba(220,235,255,${(shade * 1.1).toFixed(3)})` : `rgba(12,18,32,${(-shade * 1.4).toFixed(3)})`;
    g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i - S, S); g.stroke();

    b.strokeStyle = i % 8 === 0 ? "rgba(255,255,255,0.22)" : "rgba(0,0,0,0.22)";
    b.lineWidth = 1.5;
    b.beginPath(); b.moveTo(i, 0); b.lineTo(i - S, S); b.stroke();
  }
  // Soft vertical wear / knee fade
  const wear = g.createLinearGradient(0, 0, S, 0);
  wear.addColorStop(0, `#${dark.getHexString()}55`);
  wear.addColorStop(0.5, `#${light.getHexString()}44`);
  wear.addColorStop(1, `#${dark.getHexString()}55`);
  g.fillStyle = wear;
  g.fillRect(0, 0, S, S);

  // Micro cotton grain
  for (let i = 0; i < 6000; i++) {
    const x = r() * S, y = r() * S;
    g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.08)";
    g.fillRect(x, y, 2, 2);
    rm.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.12)" : "rgba(180,180,180,0.12)";
    rm.fillRect(x, y, 3, 3);
  }

  // Realistic golden top-stitch hem near bottom
  g.strokeStyle = "#d9a248";
  g.lineWidth = 3;
  g.setLineDash([10, 6]);
  g.beginPath(); g.moveTo(0, S - 36); g.lineTo(S, S - 36); g.stroke();
  g.beginPath(); g.moveTo(0, S - 26); g.lineTo(S, S - 26); g.stroke();
  g.setLineDash([]);

  b.strokeStyle = "#ffffff";
  b.lineWidth = 3;
  b.setLineDash([10, 6]);
  b.beginPath(); b.moveTo(0, S - 36); b.lineTo(S, S - 36); b.stroke();
  b.setLineDash([]);

  return { map: toColorTex(cCol.canvas), bumpMap: toLinearTex(cBmp.canvas), roughnessMap: toLinearTex(cRgh.canvas) };
}

/** Fine vertical-ribbed cream plaster wallpaper (catches grazing window light!). */
export function makeRibbedWallPbr(seed = 201, rx = 4, ry = 2): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#e8dac6";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#e0e0e0";
  rm.fillRect(0, 0, S, S);

  // Fine vertical wallpaper ribs every 16 px
  for (let x = 0; x < S; x += 16) {
    const grd = g.createLinearGradient(x, 0, x + 16, 0);
    grd.addColorStop(0, "rgba(255,250,242,0.28)");
    grd.addColorStop(0.5, "rgba(255,250,242,0.02)");
    grd.addColorStop(1, "rgba(135,108,78,0.16)");
    g.fillStyle = grd;
    g.fillRect(x, 0, 16, S);

    const bGrd = b.createLinearGradient(x, 0, x + 16, 0);
    bGrd.addColorStop(0, "#b8b8b8");
    bGrd.addColorStop(0.5, "#828282");
    bGrd.addColorStop(1, "#4c4c4c");
    b.fillStyle = bGrd;
    b.fillRect(x, 0, 16, S);
  }
  for (let i = 0; i < 4000; i++) {
    const x = r() * S, y = r() * S;
    g.fillStyle = r() < 0.5 ? "rgba(255,252,246,0.08)" : "rgba(120,95,70,0.07)";
    g.fillRect(x, y, 2, 4);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Warm travertine / wood tile floor with deep grout lines & subtle polished stone specular variation. */
export function makeFloorTilePbr(seed = 301, rx = 4, ry = 4): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#6b4e38";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#181818"; // deep grout
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#f2f2f2"; // matte grout
  rm.fillRect(0, 0, S, S);

  const cols = ["#a87b53", "#b2835a", "#9c6f48", "#b88a60", "#a2754d"];
  const rows = 4, tileW = 256, tileH = 128;
  for (let iy = 0; iy < rows; iy++) {
    const off = (iy % 2) * 128;
    for (let ix = -1; ix < 3; ix++) {
      const x = ix * tileW + off, y = iy * tileH;
      g.fillStyle = cols[Math.floor(r() * cols.length)];
      g.fillRect(x + 4, y + 4, tileW - 8, tileH - 8);
      b.fillStyle = "#c8c8c8";
      b.fillRect(x + 5, y + 5, tileW - 10, tileH - 10);
      const roughVal = Math.round(92 + r() * 42); // semi-satin polish (0.36..0.52)
      rm.fillStyle = `rgb(${roughVal},${roughVal},${roughVal})`;
      rm.fillRect(x + 5, y + 5, tileW - 10, tileH - 10);

      // subtle stone/wood vein strokes inside tile
      for (let k = 0; k < 28; k++) {
        const yy = y + 8 + r() * (tileH - 16);
        g.strokeStyle = r() < 0.5 ? "rgba(255,235,210,0.14)" : "rgba(65,38,18,0.16)";
        g.lineWidth = 1 + r() * 2.5;
        g.beginPath(); g.moveTo(x + 6, yy); g.bezierCurveTo(x + 90, yy + (r() - 0.5) * 10, x + 170, yy + (r() - 0.5) * 10, x + tileW - 6, yy); g.stroke();
      }
    }
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Rich vintage brocade / distressed leather armchair upholstery PBR. */
export function makeLeatherPbr(baseHex = "#4f2c1b", seed = 401): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = baseHex;
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#7a7a7a"; // rich semi-gloss leather (~0.48)
  rm.fillRect(0, 0, S, S);

  // Soft cloudy leather patina (lighter worn highlights, darker creases)
  for (let i = 0; i < 420; i++) {
    const x = r() * S, y = r() * S, rad = 14 + r() * 44;
    const warm = r() < 0.52;
    const grd = g.createRadialGradient(x, y, 0, x, y, rad);
    grd.addColorStop(0, warm ? "rgba(155,95,55,0.12)" : "rgba(20,8,4,0.15)");
    grd.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grd;
    g.fillRect(x - rad, y - rad, rad * 2, rad * 2);

    const rv = warm ? 90 : 148;
    rm.fillStyle = `rgba(${rv},${rv},${rv},0.16)`;
    rm.beginPath(); rm.arc(x, y, rad * 0.7, 0, 7); rm.fill();
  }
  // Fine pebble leather grain in bump map
  for (let i = 0; i < 9000; i++) {
    const x = r() * S, y = r() * S;
    const v = Math.round(95 + r() * 75);
    b.fillStyle = `rgb(${v},${v},${v})`;
    b.fillRect(x, y, 2.5, 2.5);
  }
  return {
    map: toColorTex(cCol.canvas, 2, 2),
    bumpMap: toLinearTex(cBmp.canvas, 2, 2),
    roughnessMap: toLinearTex(cRgh.canvas, 2, 2),
  };
}

/** Rich veined tropical monstera leaf texture (color + bump). */
export function makeLeafPbr(seed = 501): { map: THREE.CanvasTexture; bumpMap: THREE.CanvasTexture } {
  const S = 256;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx;
  const r = rng(seed);

  const grd = g.createLinearGradient(0, 0, 0, S);
  grd.addColorStop(0, "#245424");
  grd.addColorStop(0.5, "#34722e");
  grd.addColorStop(1, "#4c8e3c");
  g.fillStyle = grd;
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#787878";
  b.fillRect(0, 0, S, S);

  // Central midrib + branching leaf veins
  g.strokeStyle = "#62a84a";
  g.lineWidth = 6;
  g.beginPath(); g.moveTo(S / 2, S); g.lineTo(S / 2, 16); g.stroke();
  b.strokeStyle = "#e8e8e8";
  b.lineWidth = 6;
  b.beginPath(); b.moveTo(S / 2, S); b.lineTo(S / 2, 16); b.stroke();

  for (let i = 0; i < 8; i++) {
    const y = 36 + i * 26;
    for (const s of [-1, 1]) {
      g.strokeStyle = "rgba(110,180,82,0.55)";
      g.lineWidth = 2.5;
      g.beginPath(); g.moveTo(S / 2, y); g.quadraticCurveTo(S / 2 + s * 48, y - 10, S / 2 + s * 112, y - 28); g.stroke();
      b.strokeStyle = "#c4c4c4";
      b.lineWidth = 2.5;
      b.beginPath(); b.moveTo(S / 2, y); b.quadraticCurveTo(S / 2 + s * 48, y - 10, S / 2 + s * 112, y - 28); b.stroke();
    }
  }
  for (let i = 0; i < 1200; i++) {
    g.fillStyle = r() < 0.5 ? "rgba(255,255,220,0.04)" : "rgba(10,30,10,0.06)";
    g.fillRect(r() * S, r() * S, 3, 3);
  }
  return { map: toColorTex(cCol.canvas), bumpMap: toLinearTex(cBmp.canvas) };
}

/** Rich weathered wood planks (decks, oak floors, fences, furniture) with grain bump & varied satin roughness. */
export function makeWoodPlankPbr(baseHex = "#8c4a2b", seed = 601, rx = 2, ry = 2, planks = 8): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);
  const base = new THREE.Color(baseHex);
  const ph = S / planks;

  g.fillStyle = "#2b140a";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#181818";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#ececec";
  rm.fillRect(0, 0, S, S);

  for (let i = 0; i < planks; i++) {
    const y = i * ph;
    const c = base.clone().offsetHSL((r() - 0.5) * 0.02, (r() - 0.5) * 0.06, (r() - 0.5) * 0.06);
    g.fillStyle = `#${c.getHexString()}`;
    g.fillRect(0, y + 3, S, ph - 6);
    b.fillStyle = "#b8b8b8";
    b.fillRect(0, y + 3, S, ph - 6);
    const rv = Math.round(115 + r() * 48);
    rm.fillStyle = `rgb(${rv},${rv},${rv})`;
    rm.fillRect(0, y + 3, S, ph - 6);

    for (let k = 0; k < 24; k++) {
      const gy = y + 5 + r() * (ph - 10);
      g.strokeStyle = r() < 0.5 ? "rgba(32,12,4,0.22)" : "rgba(235,175,120,0.14)";
      g.lineWidth = 1 + r() * 2.2;
      g.beginPath(); g.moveTo(0, gy); g.bezierCurveTo(170, gy + (r() - 0.5) * 7, 340, gy + (r() - 0.5) * 7, S, gy); g.stroke();
      b.strokeStyle = r() < 0.5 ? "rgba(255,255,255,0.18)" : "rgba(0,0,0,0.22)";
      b.lineWidth = 1.2;
      b.beginPath(); b.moveTo(0, gy); b.bezierCurveTo(170, gy + (r() - 0.5) * 7, 340, gy + (r() - 0.5) * 7, S, gy); b.stroke();
    }
    const butt = Math.floor(r() * 4) * 128 + 36;
    g.fillStyle = "#2b140a"; g.fillRect(butt, y + 3, 3, ph - 6);
    b.fillStyle = "#181818"; b.fillRect(butt, y + 3, 3, ph - 6);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Natural sunlit olive-emerald lawn grass PBR (never cartoon neon lime!) with mottled organic blade noise. */
export function makeGrassPbr(seed = 701, rx = 14, ry = 14): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#5c7d32";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#787878";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#e4e4e4";
  rm.fillRect(0, 0, S, S);

  // Organic sunlit/shaded soil & clover patches (breaks up tiling!)
  for (let i = 0; i < 120; i++) {
    const x = r() * S, y = r() * S, rad = 18 + r() * 52;
    const warm = r() < 0.5;
    const grd = g.createRadialGradient(x, y, 0, x, y, rad);
    grd.addColorStop(0, warm ? "rgba(138,168,62,0.22)" : "rgba(48,74,24,0.22)");
    grd.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grd;
    g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  // Micro grass blades in color & bump
  for (let i = 0; i < 16000; i++) {
    const x = r() * S, y = r() * S, h = 3 + r() * 7;
    g.fillStyle = r() < 0.5 ? "rgba(165,196,82,0.34)" : "rgba(38,62,18,0.34)";
    g.fillRect(x, y, 1.8, h);
    b.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.28)" : "rgba(25,25,25,0.28)";
    b.fillRect(x, y, 1.8, h);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Weathered architectural brick / stone masonry PBR with deep mortar joints & color variation. */
export function makeBrickPbr(baseHex = "#9c513b", seed = 801, rx = 3, ry = 3): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);
  const base = new THREE.Color(baseHex);

  g.fillStyle = "#c8bfb2";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#222222";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#f0f0f0";
  rm.fillRect(0, 0, S, S);

  const rows = 8, bw = 128, bh = S / rows;
  for (let iy = 0; iy < rows; iy++) {
    const off = (iy % 2) * 64;
    for (let ix = -1; ix <= 4; ix++) {
      const x = ix * bw + off, y = iy * bh;
      const c = base.clone().offsetHSL((r() - 0.5) * 0.03, (r() - 0.5) * 0.08, (r() - 0.5) * 0.09);
      g.fillStyle = `#${c.getHexString()}`;
      g.fillRect(x + 4, y + 4, bw - 8, bh - 8);
      b.fillStyle = "#c8c8c8";
      b.fillRect(x + 4, y + 4, bw - 8, bh - 8);
      const rv = Math.round(165 + r() * 45);
      rm.fillStyle = `rgb(${rv},${rv},${rv})`;
      rm.fillRect(x + 4, y + 4, bw - 8, bh - 8);
    }
  }
  for (let i = 0; i < 6000; i++) {
    const x = r() * S, y = r() * S;
    g.fillStyle = r() < 0.5 ? "rgba(255,245,235,0.08)" : "rgba(25,12,8,0.1)";
    g.fillRect(x, y, 2.5, 2.5);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Tactile asphalt / concrete PBR for streets, courts, and sidewalks with fine mineral aggregate. */
export function makeAsphaltPbr(baseHex = "#484c54", seed = 901, rx = 6, ry = 6): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = baseHex;
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#cccccc";
  rm.fillRect(0, 0, S, S);

  for (let i = 0; i < 18000; i++) {
    const x = r() * S, y = r() * S, s = 1 + r() * 2.5;
    const bright = r() < 0.5;
    g.fillStyle = bright ? "rgba(255,255,255,0.09)" : "rgba(0,0,0,0.14)";
    g.fillRect(x, y, s, s);
    b.fillStyle = bright ? "rgba(255,255,255,0.35)" : "rgba(0,0,0,0.35)";
    b.fillRect(x, y, s, s);
    rm.fillStyle = bright ? "rgba(155,155,155,0.22)" : "rgba(235,235,235,0.22)";
    rm.fillRect(x, y, s + 1, s + 1);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}

/** Subtle matte interior/exterior painted plaster wall PBR (never flat plastic!). */
export function makePlasterPbr(baseHex = "#ece2d2", seed = 951, rx = 3, ry = 2): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = baseHex;
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#808080";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#dcdcdc";
  rm.fillRect(0, 0, S, S);

  for (let i = 0; i < 160; i++) {
    const x = r() * S, y = r() * S, rad = 20 + r() * 58;
    const grd = g.createRadialGradient(x, y, 0, x, y, rad);
    grd.addColorStop(0, r() < 0.5 ? "rgba(255,252,245,0.08)" : "rgba(110,95,78,0.07)");
    grd.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grd;
    g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  for (let i = 0; i < 8000; i++) {
    const x = r() * S, y = r() * S;
    const v = Math.round(108 + r() * 44);
    b.fillStyle = `rgb(${v},${v},${v})`;
    b.fillRect(x, y, 2, 2);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}


/** Geometric woven commercial airport terminal carpet tiles (navy, slate & warm gold accents) with loop-pile PBR. */
export function makeAirportCarpetPbr(seed = 971, rx = 7, ry = 7): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);

  g.fillStyle = "#1f2a3e";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#7c7c7c";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#e6e6e6"; // matte woven carpet
  rm.fillRect(0, 0, S, S);

  const cells = 4;
  const step = S / cells;
  const palette = ["#243450", "#2f4364", "#1b2436", "#2a3b58", "#8b744d"];
  for (let gy = 0; gy < cells; gy++) {
    for (let gx = 0; gx < cells; gx++) {
      const idx = (gx + gy * 2) % 5;
      const isAccent = (gx === 1 && gy === 1) || (gx === 3 && gy === 3);
      const col = isAccent ? "#7d6a49" : palette[idx % 4];
      const x0 = gx * step, y0 = gy * step;
      g.fillStyle = col;
      g.fillRect(x0 + 2, y0 + 2, step - 4, step - 4);
      // Subtle directional carpet-tile rib lines alternating by tile
      const horiz = (gx + gy) % 2 === 0;
      for (let k = 4; k < step - 4; k += 5) {
        g.fillStyle = (k % 10 === 4) ? "rgba(255,255,255,0.045)" : "rgba(0,0,0,0.065)";
        b.fillStyle = (k % 10 === 4) ? "#969696" : "#666666";
        if (horiz) {
          g.fillRect(x0 + 2, y0 + k, step - 4, 2);
          b.fillRect(x0 + 2, y0 + k, step - 4, 2);
        } else {
          g.fillRect(x0 + k, y0 + 2, 2, step - 4);
          b.fillRect(x0 + k, y0 + 2, 2, step - 4);
        }
      }
      // Tile seam groove
      g.strokeStyle = "rgba(10,14,22,0.42)";
      g.lineWidth = 3;
      g.strokeRect(x0 + 1.5, y0 + 1.5, step - 3, step - 3);
      b.strokeStyle = "#3a3a3a";
      b.lineWidth = 3;
      b.strokeRect(x0 + 1.5, y0 + 1.5, step - 3, step - 3);
    }
  }
  // Fine woven carpet-pile micro-speckle
  for (let i = 0; i < 14000; i++) {
    const x = r() * S, y = r() * S;
    g.fillStyle = r() < 0.5 ? "rgba(255,252,240,0.05)" : "rgba(8,12,20,0.08)";
    g.fillRect(x, y, 2, 2);
    const bv = Math.round(104 + r() * 52);
    b.fillStyle = `rgb(${bv},${bv},${bv})`;
    b.fillRect(x, y, 2, 2);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}
/** Weathered European/London limestone flagstone pavement PBR with beveled mortar seams & subtle stone variation. */
export function makeFlagstonePbr(baseHex = "#b8b0a2", seed = 981, rx = 4, ry = 4): PbrMaps {
  const S = 512;
  const cCol = makeCanvas(S, S), cBmp = makeCanvas(S, S), cRgh = makeCanvas(S, S);
  const g = cCol.ctx, b = cBmp.ctx, rm = cRgh.ctx;
  const r = rng(seed);
  const base = new THREE.Color(baseHex);

  g.fillStyle = "#5a554d";
  g.fillRect(0, 0, S, S);
  b.fillStyle = "#1c1c1c";
  b.fillRect(0, 0, S, S);
  rm.fillStyle = "#eeeeee";
  rm.fillRect(0, 0, S, S);

  const rows = 4, bh = S / rows, bw = 170;
  for (let iy = 0; iy < rows; iy++) {
    const off = (iy % 2) * 85;
    for (let ix = -1; ix <= 4; ix++) {
      const x = ix * bw + off, y = iy * bh;
      const c = base.clone().offsetHSL((r() - 0.5) * 0.025, (r() - 0.5) * 0.06, (r() - 0.5) * 0.08);
      g.fillStyle = `#${c.getHexString()}`;
      g.fillRect(x + 4, y + 4, bw - 8, bh - 8);
      // Soft inner bevel highlight along top/left edges
      g.strokeStyle = "rgba(255,252,244,0.16)";
      g.lineWidth = 2;
      g.strokeRect(x + 5.5, y + 5.5, bw - 11, bh - 11);

      b.fillStyle = "#c4c4c4";
      b.fillRect(x + 4, y + 4, bw - 8, bh - 8);
      const rv = Math.round(145 + r() * 58);
      rm.fillStyle = `rgb(${rv},${rv},${rv})`;
      rm.fillRect(x + 4, y + 4, bw - 8, bh - 8);
    }
  }
  // Fine limestone mineral speckle & subtle weathered patches
  for (let i = 0; i < 12000; i++) {
    const x = r() * S, y = r() * S, s = 1.2 + r() * 2.2;
    const bright = r() < 0.5;
    g.fillStyle = bright ? "rgba(255,250,242,0.08)" : "rgba(38,34,28,0.10)";
    g.fillRect(x, y, s, s);
    b.fillStyle = bright ? "rgba(255,255,255,0.22)" : "rgba(30,30,30,0.22)";
    b.fillRect(x, y, s, s);
  }
  return {
    map: toColorTex(cCol.canvas, rx, ry),
    bumpMap: toLinearTex(cBmp.canvas, rx, ry),
    roughnessMap: toLinearTex(cRgh.canvas, rx, ry),
  };
}
