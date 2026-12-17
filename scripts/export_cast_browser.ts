// Browser-side exporter bundled by export_cast_glb.ts:
// 1. Exports all main cast (cast.json -> cast/glb/*.glb) + reusable secondary students (extras_cast.json -> cast/extras/*.glb)
// 2. Exports all 26 canonical faces + 3-stage expression-consistent lip-sync variants (talkE, talkA, blink)
// 3. Exports glowing crimson-red-eye Kyle face variants + matching emission mask PNGs (zero 3D sphere clipping!)
import * as THREE from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import castJson from "../data/cast.json";
import extrasJson from "../data/extras_cast.json";
import viralJson from "../data/viral_cast.json";
import { Avatar } from "../src/engine/avatar/build";
import { detailedFaceTexture } from "../src/engine/avatar/detailed/face";
import type { CharacterDef } from "../src/schema/cast";

const EXPRESSIONS_TO_EXPORT = [
  "confident", "neutralTalk", "calm", "laugh", "laughChevron", "bigHappy",
  "smug", "smugTongue", "smugSweat", "hollowShock", "surprised", "doneStare",
  "terror", "scream", "crying", "angryFrown", "worried", "disgust",
  "amazed", "playful", "wink", "lick", "sad", "embarrassed", "cocky", "blank",
  // Expanded Cinema 2.5 Expression Pack (+18 iconic faces!)
  "creepyGrin", "manicGlitch", "beastGrin", "sigmaSmirk", "stoicFocus",
  "ballerCocky", "goofyCleetus", "starryEyed", "heartEyes", "moneyEyes",
  "evilLaugh", "catSmug", "skeptical", "deadpanFlat", "sweatPanic",
  "knockedOut", "hypedPog", "blushShy",
  // Iconic IShowSpeed Unhinged Caretas Pack (+6 -> 50 total canonical expressions!)
  "speedBark", "speedCrazyGrin", "speedSiuuu", "speedLaughHold", "speedSideEye", "speedDerpCrazy",
];

// Expressions that get full 4-stage voice-matched lip-sync (closed=base, mid=talkE, open=talkA, round=talkO, hype=talkShout, blink=blink)
const LIPSYNC_EXPRESSIONS = [
  "confident", "calm", "cocky", "smug", "smugSweat", "playful",
  "worried", "angryFrown", "bigHappy", "surprised", "sad", "embarrassed", "doneStare",
  "beastGrin", "sigmaSmirk", "stoicFocus", "ballerCocky", "skeptical", "deadpanFlat", "blushShy",
  // Voice-matched hype, cute, panic & villain dialogue expressions!
  "hypedPog", "starryEyed", "catSmug", "goofyCleetus", "heartEyes", "moneyEyes",
  "sweatPanic", "evilLaugh", "laugh", "amazed",
  "speedCrazyGrin", "speedSiuuu", "speedSideEye",
];

// Villain glowing red-eye expressions (each gets base, talkE, talkA + matching emission mask!)
const KYLE_REDEYE_EXPRESSIONS = ["cocky", "smug", "angryFrown", "confident", "manicGlitch", "evilLaugh"];

function tagAvatarJoints(av: Avatar) {
  const a = av as unknown as Record<string, any>;
  if (a.root) a.root.name = "Av_Root";
  if (a.lean) a.lean.name = "Av_Lean";
  if (a.upper) a.upper.name = "Av_Upper";
  if (a.head) {
    a.head.name = "Av_Head";
    for (const ch of a.head.children) {
      if ((ch as THREE.Mesh).isMesh && (ch as THREE.Mesh).material === a.faceMat) {
        ch.name = "Av_FaceShell";
      }
    }
  }
  for (const s of ["L", "R"] as const) {
    if (a.shoulder?.[s]) a.shoulder[s].name = `Av_Shoulder_${s}`;
    if (a.arm?.[s]?.upper) a.arm[s].upper.name = `Av_ArmUpper_${s}`;
    if (a.arm?.[s]?.fore) a.arm[s].fore.name = `Av_Fore_${s}`;
    if (a.hip?.[s]) a.hip[s].name = `Av_Hip_${s}`;
    if (a.knee?.[s]?.bend) a.knee[s].bend.name = `Av_Knee_${s}`;
    if (a.knee?.[s]?.ankle) a.knee[s].ankle.name = `Av_Ankle_${s}`;
  }
}

async function postBinary(path: string, buf: ArrayBuffer) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/octet-stream" },
    body: buf,
  });
  if (!res.ok) throw new Error(`POST ${path} failed: ${res.status}`);
}

async function exportCanvas(kind: string, name: string, canvas: HTMLCanvasElement) {
  const blob = await new Promise<Blob>((resolve) => canvas.toBlob((b) => resolve(b!), "image/png"));
  await postBinary(`/save?kind=${kind}&name=${encodeURIComponent(name)}`, await blob.arrayBuffer());
}

/** Paint glowing crimson villain eyes directly onto the canonical 768x768 eye coordinates + matching emission mask! */
function paintRedEyesOnCanonical(baseCanvas: HTMLCanvasElement): { colorCanvas: HTMLCanvasElement; emitCanvas: HTMLCanvasElement } {
  const S = baseCanvas.width; // 768
  const PX = S / 1.28;
  const X = (x: number) => S / 2 + x * PX;
  const Y = (y: number) => S - y * PX;
  // Exact canonical EYE coords from detailed/face.ts
  const EX = 0.158, EY = 0.62, RX = 0.059, RY = 0.12;

  const col = document.createElement("canvas");
  col.width = col.height = S;
  const gc = col.getContext("2d")!;
  gc.drawImage(baseCanvas, 0, 0);

  const em = document.createElement("canvas");
  em.width = em.height = S;
  const ge = em.getContext("2d")!;
  ge.fillStyle = "#000000";
  ge.fillRect(0, 0, S, S);

  for (const s of [-1, 1]) {
    const cx = X(s * EX);
    const cy = Y(EY);
    const rx = RX * PX;
    const ry = RY * PX;

    // 1. Soft crimson outer aura right around the eye oval
    for (const ctx of [gc, ge]) {
      const aura = ctx.createRadialGradient(cx, cy, rx * 0.4, cx, cy, ry * 1.45);
      aura.addColorStop(0.0, "rgba(255, 22, 36, 0.85)");
      aura.addColorStop(0.45, "rgba(235, 10, 28, 0.35)");
      aura.addColorStop(1.0, "rgba(235, 10, 28, 0.0)");
      ctx.fillStyle = aura;
      ctx.beginPath();
      ctx.ellipse(cx, cy, rx * 1.9, ry * 1.45, 0, 0, Math.PI * 2);
      ctx.fill();
    }

    // 2. Crisp dark crimson-ink outer rim + intense glowing ruby iris core
    gc.fillStyle = "#3a0408";
    gc.beginPath();
    gc.ellipse(cx, cy, rx * 1.04, ry * 1.02, 0, 0, Math.PI * 2);
    gc.fill();

    for (const ctx of [gc, ge]) {
      const grad = ctx.createRadialGradient(cx, cy + ry * 0.15, rx * 0.1, cx, cy, ry * 0.92);
      grad.addColorStop(0.0, "#ff6870");
      grad.addColorStop(0.45, "#ff1a2c");
      grad.addColorStop(1.0, "#a80412");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.ellipse(cx, cy, rx * 0.86, ry * 0.88, 0, 0, Math.PI * 2);
      ctx.fill();

      // White-hot anime specular catchlight
      ctx.fillStyle = "#fff2f4";
      ctx.beginPath();
      ctx.ellipse(cx + 0.017 * PX, cy - 0.045 * PX, 0.022 * PX, 0.028 * PX, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,215,220,0.85)";
      ctx.beginPath();
      ctx.ellipse(cx - 0.018 * PX, cy + 0.045 * PX, 0.009 * PX, 0.011 * PX, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  return { colorCanvas: col, emitCanvas: em };
}

async function exportCastDict(exporter: GLTFExporter, dict: Record<string, CharacterDef>, kind: string, status: HTMLElement) {
  for (const [id, def] of Object.entries(dict)) {
    if (!def || typeof def !== "object" || !def.outfit) continue;
    status.textContent = `Exporting ${kind}: ${id}`;
    const av = new Avatar(def, "confident");
    tagAvatarJoints(av);
    av.root.updateMatrixWorld(true);
    const glb = await new Promise<ArrayBuffer>((resolve, reject) => {
      exporter.parse(
        av.root,
        (result) => resolve(result as ArrayBuffer),
        (err) => reject(err),
        { binary: true, onlyVisible: true }
      );
    });
    await postBinary(`/save?kind=${kind}&name=${encodeURIComponent(id)}.glb`, glb);
  }
}

async function run() {
  const status = document.getElementById("status")!;
  const exporter = new GLTFExporter();
  const params = new URLSearchParams(location.search);
  const onlyFace = params.get("onlyFace");
  const onlyViral = params.get("onlyViral");
  if (onlyViral) {
    const wanted = new Set(onlyViral.split(",").map((s) => s.trim()).filter(Boolean));
    const filtered: Record<string, CharacterDef> = {};
    for (const [k, v] of Object.entries(viralJson as Record<string, CharacterDef>)) {
      if (wanted.has(k)) filtered[k] = v;
    }
    await exportCastDict(exporter, filtered, "viral", status);
    await fetch("/done", { method: "POST" });
    return;
  }
  if (onlyFace) {
    const faceList = onlyFace.split(",").map((s) => s.trim()).filter(Boolean);
    for (const f of faceList) {
      status.textContent = `Exporting face: ${f}`;
      const tex = detailedFaceTexture(f);
      await exportCanvas("face", `face_${f}.png`, tex.image as HTMLCanvasElement);
      if (LIPSYNC_EXPRESSIONS.includes(f)) {
        for (const m of ["talkE", "talkA", "talkO", "talkShout"] as const) {
          const t2 = detailedFaceTexture(f, { mouth: m });
          await exportCanvas("face", `face_${f}_${m}.png`, t2.image as HTMLCanvasElement);
        }
        const bt = detailedFaceTexture(f, { blink: true });
        await exportCanvas("face", `face_${f}_blink.png`, bt.image as HTMLCanvasElement);
      }
    }
    await fetch("/done", { method: "POST" });
    return;
  }

  // 1. Export all main canonical cast + all 11 reusable secondary students + 9 viral cameo characters!
  await exportCastDict(exporter, castJson as Record<string, CharacterDef>, "cast", status);
  await exportCastDict(exporter, extrasJson as Record<string, CharacterDef>, "extra", status);
  await exportCastDict(exporter, viralJson as Record<string, CharacterDef>, "viral", status);

  // 2. Export all 26 base canonical expressions
  for (const expr of EXPRESSIONS_TO_EXPORT) {
    status.textContent = `Exporting face: ${expr}`;
    const tex = detailedFaceTexture(expr);
    await exportCanvas("face", `face_${expr}.png`, tex.image as HTMLCanvasElement);
  }

  // 3. Export expression-consistent 4-stage voice-matched lip-sync (talkE, talkA, talkO, talkShout) + blink!
  // Eyes, eyebrows, blush, wink, and sweat stay 100% LOCKED — ZERO flickering!
  for (const expr of LIPSYNC_EXPRESSIONS) {
    status.textContent = `Exporting lipsync: ${expr}`;
    for (const m of ["talkE", "talkA", "talkO", "talkShout"] as const) {
      const tex = detailedFaceTexture(expr, { mouth: m });
      await exportCanvas("face", `face_${expr}_${m}.png`, tex.image as HTMLCanvasElement);
    }
    const blinkTex = detailedFaceTexture(expr, { blink: true });
    await exportCanvas("face", `face_${expr}_blink.png`, blinkTex.image as HTMLCanvasElement);
  }

  // 4. Export villain glowing crimson red-eye variants + emission mask PNGs (base, talkE, talkA, talkO, talkShout)!
  for (const expr of KYLE_REDEYE_EXPRESSIONS) {
    status.textContent = `Exporting red-eyes: ${expr}`;
    for (const [suffix, opts] of [
      ["", undefined],
      ["_talkE", { mouth: "talkE" as const }],
      ["_talkA", { mouth: "talkA" as const }],
      ["_talkO", { mouth: "talkO" as const }],
      ["_talkShout", { mouth: "talkShout" as const }],
    ] as const) {
      const tex = detailedFaceTexture(expr, opts);
      const { colorCanvas, emitCanvas } = paintRedEyesOnCanonical(tex.image as HTMLCanvasElement);
      await exportCanvas("face", `face_${expr}${suffix}_redeyes.png`, colorCanvas);
      await exportCanvas("face", `face_${expr}${suffix}_redeyes_emit.png`, emitCanvas);
    }
  }

  status.textContent = "EXPORT_ALL_DONE";
  await fetch("/done", { method: "POST" });
}

run().catch(async (err) => {
  document.getElementById("status")!.textContent = "ERROR: " + String(err);
  await fetch("/error", { method: "POST", body: String(err) });
});
