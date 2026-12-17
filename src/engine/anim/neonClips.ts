// Expressive knee-bent Disney-style animation clips for `teste-neon` (no stiff peg-leg walk,
// no ugly protruding blocky finger!). Registered via `clips.ts`.
import type { Key } from "../core/ease";
import type { Clip } from "./clips";

type Arm = [number, number, number, number]; // [shoulderPitch, shoulderRoll, armTwist, elbow]
const NAMES = ["shoulderPitch", "shoulderRoll", "armTwist", "elbow"];
const cycle = (period: number, pts: [number, number][]): Key[] =>
  [...pts, [period, pts[0][1]] as [number, number]].map(([f, v], i) => (i ? { f, v, ease: "sine" } : { f, v }));
const armLoop = (side: "L" | "R", period: number, poses: [number, Arm][]) =>
  Object.fromEntries(NAMES.map((n, i) => [`${side}.${n}`, cycle(period, poses.map(([f, a]) => [f, a[i]] as [number, number]))]));
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

export const NEON_CLIPS: Record<string, Clip> = {
  // Shot 1: Excited kid gesturing happily toward the donkey stall with OPEN HAND (NO ugly finger!),
  // bouncy knees, joyful body sway, and left arm holding the cute carrot naturally tucked near chest!
  neonExcitedPoint: {
    loop: true,
    period: 28,
    tracks: {
      ...armLoop("R", 28, [
        [0, [52, 24, -10, 62]],
        [7, [74, 42, -16, 26]],
        [14, [62, 34, -12, 46]],
        [21, [76, 44, -18, 22]],
      ]),
      ...armLoop("L", 28, [
        [0, [34, 10, 32, 78]],
        [14, [42, 12, 30, 72]],
      ]),
      "R.finger": [{ f: 0, v: 0 }],
      "R.thumb": [{ f: 0, v: 0 }],
      "L.knee": cycle(28, [[0, 6], [7, 18], [14, 4], [21, 16]]),
      "R.knee": cycle(28, [[0, 6], [7, 18], [14, 4], [21, 16]]),
      rootY: cycle(28, [[0, 0.0], [7, -0.08], [14, 0.16], [21, -0.06]]),
      chestYaw: cycle(28, [[0, 4], [14, 12]]),
      chestPitch: cycle(28, [[0, 3], [7, 7], [14, 2], [21, 6]]),
      headRoll: cycle(28, [[0, 5], [14, -5]]),
      headPitch: cycle(28, [[0, -4], [14, 2]]),
    },
  },

  // Shot 2: Natural bouncy kid trot/run with REAL knee bends, springy bounce, eager forward lean & arm swing!
  neonRunHappy: {
    loop: true,
    period: 14,
    tracks: {
      "L.hipPitch": cycle(14, [[0, 52], [7, -42]]),
      "R.hipPitch": cycle(14, [[0, -42], [7, 52]]),
      "L.knee": cycle(14, [[0, 22], [3.5, 16], [7, 68], [10.5, 58]]),
      "R.knee": cycle(14, [[0, 68], [3.5, 58], [7, 22], [10.5, 16]]),
      rootY: cycle(14, [[0, -0.06], [3.5, 0.24], [7, -0.06], [10.5, 0.24]]),
      torsoPitch: cycle(14, [[0, 14], [3.5, 11], [7, 14], [10.5, 11]]),
      chestYaw: cycle(14, [[0, -10], [7, 10]]),
      chestRoll: cycle(14, [[0, 4], [7, -4]]),
      headPitch: cycle(14, [[0, -10], [3.5, -6], [7, -10], [10.5, -6]]),
      ...armLoop("R", 14, [
        [0, [-26, 10, 18, 74]],
        [7, [48, 12, 22, 86]],
      ]),
      ...armLoop("L", 14, [
        [0, [40, 10, 28, 82]],
        [7, [30, 12, 32, 88]],
      ]),
    },
  },

  // Shot 2 end & Shot 3 beat A: Leaning forward eagerly offering the carrot with gentle excited bounce
  neonOfferCarrot: {
    loop: true,
    period: 26,
    tracks: {
      ...armLoop("L", 26, [
        [0, [58, 6, 18, 36]],
        [13, [64, 4, 16, 30]],
      ]),
      ...armLoop("R", 26, [
        [0, [26, 14, 34, 86]],
        [13, [34, 18, 30, 78]],
      ]),
      "L.knee": cycle(26, [[0, 12], [13, 18]]),
      "R.knee": cycle(26, [[0, 12], [13, 18]]),
      rootY: cycle(26, [[0, -0.04], [13, 0.06]]),
      torsoPitch: cycle(26, [[0, 10], [13, 14]]),
      headPitch: cycle(26, [[0, -16], [13, -20]]),
    },
  },

  // Shot 3 beat B: Disney squash -> explosive startle jump -> cushioned knee recoil!
  neonStartleJump: {
    tracks: {
      rootY: [
        { f: 0, v: 0 },
        { f: 2, v: -0.2, ease: "easeOutQuad" },
        { f: 7, v: 0.78, ease: "backOut" },
        { f: 13, v: -0.14, ease: "easeInQuad" },
        { f: 18, v: 0.0, ease: "easeOutQuad" },
      ],
      "L.knee": [
        { f: 0, v: 14 },
        { f: 2, v: 38, ease: "snap" },
        { f: 7, v: 58, ease: "backOut" },
        { f: 13, v: 36, ease: "easeInQuad" },
        { f: 20, v: 18, ease: "easeOutCubic" },
      ],
      "R.knee": [
        { f: 0, v: 14 },
        { f: 2, v: 38, ease: "snap" },
        { f: 7, v: 52, ease: "backOut" },
        { f: 13, v: 36, ease: "easeInQuad" },
        { f: 20, v: 18, ease: "easeOutCubic" },
      ],
      "L.hipPitch": [
        { f: 0, v: 0 },
        { f: 7, v: 36, ease: "backOut" },
        { f: 14, v: 14, ease: "easeOutCubic" },
      ],
      "R.hipPitch": [
        { f: 0, v: 0 },
        { f: 7, v: 24, ease: "backOut" },
        { f: 14, v: -10, ease: "easeOutCubic" },
      ],
      torsoPitch: [
        { f: 0, v: 10 },
        { f: 6, v: -18, ease: "backOut" },
        { f: 16, v: -8, ease: "easeOutCubic" },
      ],
      headPitch: [
        { f: 0, v: -16 },
        { f: 6, v: -24, ease: "snap" },
        { f: 16, v: -14, ease: "easeOutCubic" },
      ],
      "R.shoulderPitch": [{ f: 0, v: 28 }, { f: 5, v: 78, ease: "backOut" }, { f: 16, v: 62 }],
      "R.shoulderRoll": [{ f: 0, v: 14 }, { f: 5, v: 46, ease: "backOut" }, { f: 16, v: 32 }],
      "R.elbow": [{ f: 0, v: 82 }, { f: 5, v: 98, ease: "snap" }, { f: 16, v: 88 }],
      "L.shoulderPitch": [{ f: 0, v: 58 }, { f: 5, v: 48, ease: "backOut" }, { f: 16, v: 44 }],
      "L.shoulderRoll": [{ f: 0, v: 6 }, { f: 5, v: 28, ease: "backOut" }, { f: 16, v: 20 }],
      "L.elbow": [{ f: 0, v: 36 }, { f: 5, v: 88, ease: "snap" }, { f: 16, v: 84 }],
    },
  },

  // Shot 4: Hilarious cartoon high-knee panic sprint (arms flailing wide, real knee lift & bounce!)
  neonSprintPanic: {
    loop: true,
    period: 10,
    tracks: {
      "L.hipPitch": cycle(10, [[0, 68], [5, -52]]),
      "R.hipPitch": cycle(10, [[0, -52], [5, 68]]),
      "L.knee": cycle(10, [[0, 24], [2.5, 16], [5, 82], [7.5, 70]]),
      "R.knee": cycle(10, [[0, 82], [2.5, 70], [5, 24], [7.5, 16]]),
      rootY: cycle(10, [[0, -0.05], [2.5, 0.3], [5, -0.05], [7.5, 0.3]]),
      torsoPitch: cycle(10, [[0, 22], [2.5, 18], [5, 22], [7.5, 18]]),
      chestYaw: cycle(10, [[0, -14], [5, 14]]),
      chestRoll: cycle(10, [[0, 7], [5, -7]]),
      headYaw: cycle(10, [[0, -14], [5, 14]]),
      headPitch: cycle(10, [[0, -18], [2.5, -12], [5, -18], [7.5, -12]]),
      ...armLoop("R", 10, [
        [0, [48, 72, -10, 32]],
        [5, [86, 62, -16, 54]],
      ]),
      ...armLoop("L", 10, [
        [0, [74, 58, 10, 56]],
        [5, [44, 68, 16, 40]],
      ]),
    },
  },

  // Shot 6: Juicy wind-blown slip tumble landing with cushioned bounce onto the hay stack
  neonSlipTumble: {
    tracks: {
      "L.hipPitch": [{ f: 0, v: 46 }, { f: 5, v: 112, ease: "backOut" }, { f: 11, v: 116 }, { f: 16, v: 86, ease: "easeOutCubic" }],
      "R.hipPitch": [{ f: 0, v: -26 }, { f: 6, v: 92, ease: "backOut" }, { f: 11, v: 102 }, { f: 16, v: 86, ease: "easeOutCubic" }],
      "L.knee": [{ f: 0, v: 45 }, { f: 6, v: 26 }, { f: 14, v: 52, ease: "easeOutCubic" }],
      "R.knee": [{ f: 0, v: 60 }, { f: 6, v: 32 }, { f: 14, v: 52, ease: "easeOutCubic" }],
      rootY: [
        { f: 0, v: 0.25 },
        { f: 6, v: 1.35, ease: "easeOutQuad" },
        { f: 14, v: -1.68, ease: "easeInQuad" },
        { f: 18, v: -1.28, ease: "easeOutQuad" },
        { f: 22, v: -1.68, ease: "easeInQuad" },
      ],
      "R.shoulderPitch": [{ f: 0, v: 50 }, { f: 5, v: 162, ease: "backOut" }, { f: 12, v: 138 }, { f: 20, v: -16, ease: "easeOutCubic" }],
      "R.shoulderRoll": [{ f: 0, v: 26 }, { f: 5, v: 66 }, { f: 12, v: 48 }, { f: 20, v: 24 }],
      "R.elbow": [{ f: 0, v: 34 }, { f: 12, v: 28 }, { f: 20, v: 18 }],
      "L.shoulderPitch": [{ f: 0, v: 54 }, { f: 5, v: 146, ease: "backOut" }, { f: 12, v: 116 }, { f: 20, v: 44, ease: "easeOutCubic" }],
      "L.shoulderRoll": [{ f: 0, v: 24 }, { f: 5, v: 54 }, { f: 12, v: 38 }, { f: 20, v: 18 }],
      "L.elbow": [{ f: 0, v: 50 }, { f: 12, v: 58 }, { f: 20, v: 64 }],
      chestPitch: [{ f: 0, v: 6 }, { f: 7, v: -22 }, { f: 14, v: -16 }, { f: 22, v: -8 }],
      headPitch: [{ f: 0, v: -6 }, { f: 7, v: -20 }, { f: 15, v: 12 }, { f: 22, v: -4 }],
    },
  },

  // Shot 7A: Sitting stunned on hay, knees bent, alive breathing, holding carrot comfortably at side
  neonSitShock: {
    loop: true,
    period: 36,
    tracks: {
      ...both("hipPitch", [{ f: 0, v: 86 }]),
      ...both("knee", [{ f: 0, v: 48 }]),
      rootY: [{ f: 0, v: -1.68 }],
      chestPitch: cycle(36, [[0, -8], [18, -5]]),
      headPitch: cycle(36, [[0, -3], [18, -1]]),
      headRoll: cycle(36, [[0, -1.2], [18, 1.2]]),
      ...armLoop("L", 36, [
        [0, [44, 18, 12, 64]],
        [18, [46, 18, 12, 62]],
      ]),
      ...armLoop("R", 36, [
        [0, [-16, 24, 10, 18]],
        [18, [-14, 24, 10, 18]],
      ]),
    },
  },

  // Shot 7B: Startled little flinch when donkey chomps carrot -> hand drops gently -> stunned stare!
  neonSitChompReact: {
    tracks: {
      ...both("hipPitch", [{ f: 0, v: 86 }]),
      ...both("knee", [{ f: 0, v: 48 }]),
      rootY: [{ f: 0, v: -1.68 }],
      chestPitch: [
        { f: 0, v: -8 },
        { f: 4, v: -14, ease: "snap" },
        { f: 14, v: -7, ease: "easeOutCubic" },
        { f: 30, v: -5, ease: "easeInOutSine" },
        { f: 41, v: -7, ease: "easeInOutSine" },
      ],
      headPitch: [
        { f: 0, v: -3 },
        { f: 4, v: -10, ease: "snap" },
        { f: 14, v: 1, ease: "easeOutCubic" },
        { f: 41, v: 0 },
      ],
      "L.shoulderPitch": [{ f: 0, v: 44 }, { f: 7, v: 12, ease: "easeOutCubic" }, { f: 41, v: 10 }],
      "L.shoulderRoll": [{ f: 0, v: 18 }, { f: 7, v: 22, ease: "easeOutCubic" }, { f: 41, v: 22 }],
      "L.armTwist": [{ f: 0, v: 12 }, { f: 7, v: 18 }, { f: 41, v: 18 }],
      "L.elbow": [{ f: 0, v: 64 }, { f: 7, v: 26, ease: "easeOutCubic" }, { f: 41, v: 24 }],
      "R.shoulderPitch": [{ f: 0, v: -16 }, { f: 4, v: -22 }, { f: 14, v: -16 }],
      "R.shoulderRoll": [{ f: 0, v: 24 }],
      "R.elbow": [{ f: 0, v: 18 }],
    },
  },
};
