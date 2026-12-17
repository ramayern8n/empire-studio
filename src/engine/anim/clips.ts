// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// The detailed model also has: elbow 0 = straight, + bends forward; armTwist + turns the bent forearm in toward the body;
// thumb / finger 0..1 show the thumb or index finger; chestPitch / chestYaw / chestRoll move chest, arms and head.
// The classic avatar ignores those. hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
// seated in a car: legs straight forward, then what the hands do (hipPitch + = leg forward)
const sit = { "L.hipPitch": [{ f: 0, v: 88 }], "R.hipPitch": [{ f: 0, v: 88 }] };
clips.add("sitRest", { tracks: { ...sit, ...both("shoulderPitch", [{ f: 0, v: 20 }]), ...both("elbow", [{ f: 0, v: 55 }]) } });
clips.add("sitDrive", { tracks: { ...sit, ...both("shoulderPitch", [{ f: 0, v: 64 }]), ...both("elbow", [{ f: 0, v: 28 }]) } });
clips.add("sitShout", { tracks: { ...sit, chestYaw: [{ f: 0, v: 0 }, { f: 6, v: -42, ease: "backOut" }], headYaw: [{ f: 0, v: 0 }, { f: 6, v: -16, ease: "backOut" }], "L.shoulderPitch": [{ f: 0, v: 20 }], "L.elbow": [{ f: 0, v: 55 }], "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 5, v: 52, ease: "snap" }], "R.elbow": [{ f: 0, v: 0 }, { f: 5, v: 14, ease: "snap" }] } });
clips.add("sitReact", { tracks: { ...sit, chestYaw: [{ f: 0, v: -40 }, { f: 8, v: -64, ease: "backOut" }], headYaw: [{ f: 0, v: 0 }, { f: 8, v: -10, ease: "backOut" }], headPitch: [{ f: 0, v: -10 }, { f: 10, v: -22, ease: "backOut" }, { f: 60, v: -8, ease: "settle" }], ...both("shoulderPitch", [{ f: 0, v: 20 }]), ...both("elbow", [{ f: 0, v: 55 }]) } });
clips.add("sitLookUp", { tracks: { ...sit, ...both("shoulderPitch", [{ f: 0, v: 20 }]), ...both("elbow", [{ f: 0, v: 55 }]), headPitch: [{ f: 0, v: 0 }, { f: 6, v: -26, ease: "backOut" }] } });
clips.add("sitCheek", { tracks: { ...sit, ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 150, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 120, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: 25, ease: "backOut" }]) } });

clips.add("shrugOut", { tracks: { ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 40, ease: "backOut" }, { f: 3, v: 42 }, { f: 15, v: 35, ease: "settle" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 4, v: 45, ease: "backOut" }]), ...both("armTwist", [{ f: 0, v: 0 }, { f: 4, v: -30, ease: "snap" }]) } });
clips.add("wave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 165, ease: "snap" }, { f: 26, v: 165 }, { f: 28, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 72, ease: "snap" }, { f: 8.75, v: 24, ease: "sine" }, { f: 14.5, v: 72, ease: "sine" }, { f: 20.25, v: 24, ease: "sine" }, { f: 26, v: 72, ease: "sine" }, { f: 28, v: 0, ease: "snap" }],
  },
});
clips.add("handUpQuick", { tracks: { "R.elbow": [{ f: 0, v: 0 }, { f: 3, v: 45, ease: "backOut" }], "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
clips.add("pointUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 135, ease: "snap" }, { f: 3, v: 145, ease: "backOut" }, { f: 5, v: 140 }, { f: 18, v: 140 }, { f: 20, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 20, ease: "snap" }, { f: 18, v: 20 }, { f: 20, v: 0, ease: "snap" }],
    "R.finger": [{ f: 0, v: 0 }, { f: 2, v: 1, ease: "backOut" }, { f: 18, v: 1 }, { f: 20, v: 0 }],
  },
});
clips.add("armsUp", { tracks: { ...both("elbow", [{ f: 0, v: 0 }, { f: 4, v: 14, ease: "backOut" }]), ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 160, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }]) } });
clips.add("castForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 95, ease: "snap" }, { f: 9, v: 90 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: 0 }, { f: 11, v: -10, ease: "snap" }] } });
clips.add("castUpBoth", { tracks: { ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 14, ease: "snap" }]), ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "snap" }]) } });
clips.add("reachForward", { tracks: { "R.elbow": [{ f: 0, v: 0 }, { f: 4, v: 22, ease: "snap" }], "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }] } }); // arm held forward and down, as in S24
clips.add("presentPlate", { tracks: { "R.elbow": [{ f: 0, v: 0 }, { f: 14, v: 28, ease: "smooth" }], "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 14, v: 80, ease: "smooth" }] } });
clips.add("cheerLoop", {
  loop: true, period: 12,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 175, ease: "sine" }, { f: 12, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 6, v: 150, ease: "sine" }, { f: 12, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 20 }]),
    "L.elbow": [{ f: 0, v: 45 }, { f: 6, v: 8, ease: "sine" }, { f: 12, v: 45, ease: "sine" }],
    "R.elbow": [{ f: 0, v: 8 }, { f: 6, v: 45, ease: "sine" }, { f: 12, v: 8, ease: "sine" }],
    rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.15, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: 0.15, ease: "sine" }, { f: 12, v: 0, ease: "sine" }],
  },
});
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: -30 }, { f: 10, v: 30, ease: "sine" }, { f: 20, v: -30, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 30 }, { f: 10, v: -30, ease: "sine" }, { f: 20, v: 30, ease: "sine" }],
    ...both("elbow", [{ f: 0, v: 22 }]),
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 10, v: -35, ease: "sine" }, { f: 20, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -35 }, { f: 10, v: 35, ease: "sine" }, { f: 20, v: -35, ease: "sine" }],
  },
});
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    ...both("elbow", [{ f: 0, v: 80 }]), torsoPitch: [{ f: 0, v: 28 }], ...both("shoulderPitch", [{ f: 0, v: -40 }]), headPitch: [{ f: 0, v: -25 }],
    "L.hipPitch": [{ f: 0, v: 55 }, { f: 7, v: -55, ease: "sine" }, { f: 14, v: 55, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -55 }, { f: 7, v: 55, ease: "sine" }, { f: 14, v: -55, ease: "sine" }],
  },
});

// ---- storytelling gestures, made for the detailed model (its elbows carry them) ----------------------------------
/** [shoulderPitch, shoulderRoll, armTwist, elbow] */
type Arm = [number, number, number, number];
const NAMES = ["shoulderPitch", "shoulderRoll", "armTwist", "elbow"];
/** a looping gesture: each track is a list of [frame, value]; the first value comes back at the end of the loop */
const cycle = (period: number, pts: [number, number][]): Key[] => [...pts, [period, pts[0][1]] as [number, number]].map(([f, v], i) => (i ? { f, v, ease: "sine" } : { f, v }));
/** arm held at one set of angles, or moving round several: [[frame, arm], ...] */
const armLoop = (side: "L" | "R", period: number, poses: [number, Arm][]) =>
  Object.fromEntries(NAMES.map((n, i) => [`${side}.${n}`, cycle(period, poses.map(([f, a]) => [f, a[i]] as [number, number]))]));
const hold = (side: "L" | "R", a: Arm) => armLoop(side, 30, [[0, a]]);
const loop = (name: string, period: number, tracks: Record<string, Key[]>) => clips.add(name, { loop: true, period, tracks });
const still = (period: number, v: number) => cycle(period, [[0, v]]);

// explaining: open hands that beat with the sentence
loop("explain", 48, {
  ...armLoop("R", 48, [[0, [14, 2, -14, 70]], [10, [24, 6, -22, 90]], [18, [18, 4, -18, 74]], [32, [12, 10, -26, 82]]]),
  ...armLoop("L", 48, [[0, [10, 8, -22, 80]], [14, [14, 3, -14, 68]], [30, [24, 6, -22, 92]], [40, [16, 4, -18, 74]]]),
  chestPitch: cycle(48, [[0, 0], [10, 3], [20, 0], [32, 2]]), headRoll: cycle(48, [[0, -3], [24, 3]]),
});
loop("explainOne", 40, {
  ...armLoop("R", 40, [[0, [18, 4, -8, 78]], [8, [34, 8, -16, 96]], [16, [22, 5, -10, 80]], [26, [28, 14, -24, 88]]]),
  chestYaw: cycle(40, [[0, 4], [20, 8]]), headRoll: cycle(40, [[0, 3], [20, 5]]),
});
// hand on the chin, the other arm across the belly
loop("thinking", 60, {
  ...armLoop("R", 60, [[0, [75, -30, 80, 82]], [30, [75, -30, 80, 90]]]), ...hold("L", [30, -14, 80, 58]),
  headRoll: still(60, -9), headPitch: cycle(60, [[0, -4], [30, -7]]), headYaw: still(60, 7), chestRoll: still(60, -2),
});
loop("handsOnHips", 60, { ...hold("L", [-10, 15, 60, 55]), ...hold("R", [-10, 15, 60, 55]), chestPitch: cycle(60, [[0, -4], [30, -2]]), headPitch: still(60, -4), headRoll: still(60, 3) });
loop("pointSelf", 28, { ...armLoop("R", 28, [[0, [45, -20, 80, 68]], [7, [45, -20, 80, 80]], [14, [45, -20, 80, 68]]]), headRoll: still(28, 6), chestPitch: still(28, -3), "R.thumb": still(28, 1) });
loop("thumbsUp", 36, { ...armLoop("R", 36, [[0, [38, 20, 4, 62]], [8, [46, 20, 4, 70]], [16, [38, 20, 4, 62]]]), "R.thumb": still(36, 1), chestYaw: still(36, 9), headRoll: still(36, 7) });
loop("pointViewer", 30, {
  ...armLoop("R", 30, [[0, [76, 24, 22, 22]], [6, [86, 22, 22, 10]], [12, [76, 24, 22, 22]]]), "R.finger": still(30, 1), ...hold("L", [-10, 15, 60, 55]),
  chestYaw: still(30, 12), chestPitch: cycle(30, [[0, 5], [6, 9], [12, 5]]), headYaw: still(30, -9), headPitch: still(30, 3),
});
// one finger up: "here is the thing"
loop("fingerUp", 30, { ...armLoop("R", 30, [[0, [20, 12, -20, 122]], [7, [26, 12, -20, 134]], [14, [20, 12, -20, 122]]]), "R.finger": still(30, 1), headRoll: still(30, -6), chestYaw: still(30, 6) });
loop("shrugBig", 50, {
  ...armLoop("L", 50, [[0, [6, 8, -42, 78]], [12, [10, 18, -48, 84]], [34, [6, 10, -44, 80]]]),
  ...armLoop("R", 50, [[0, [6, 8, -42, 78]], [12, [10, 18, -48, 84]], [34, [6, 10, -44, 80]]]),
  headRoll: cycle(50, [[0, 8], [12, 13], [34, 9]]), chestPitch: still(50, -4), rootY: cycle(50, [[0, 0], [12, 0.07], [34, 0]]),
});
loop("facepalm", 70, { ...hold("R", [84, 62, 4, 76]), headPitch: cycle(70, [[0, 15], [35, 19]]), headYaw: cycle(70, [[0, -5], [18, 6], [35, -5], [52, 6]]), chestPitch: still(70, 7), chestRoll: still(70, 2) });
loop("whisper", 40, { ...armLoop("R", 40, [[0, [75, 5, 40, 86]], [20, [78, 5, 40, 90]]]), chestPitch: still(40, 12), chestYaw: still(40, -10), headYaw: cycle(40, [[0, -12], [20, -6]]), headRoll: still(40, 7) });
loop("clap", 9, { ...armLoop("L", 9, [[0, [45, -14, 48, 55]], [4, [50, -30, 72, 50]]]), ...armLoop("R", 9, [[0, [45, -14, 48, 55]], [4, [50, -30, 72, 50]]]), headRoll: still(9, 4), rootY: cycle(9, [[0, 0.03], [4, 0]]) });
loop("waveHi", 18, { ...armLoop("R", 18, [[0, [8, 70, -85, 88]], [9, [8, 70, -85, 136]]]), headRoll: still(18, 6), chestRoll: cycle(18, [[0, 1], [9, 4]]) });
loop("scared", 8, {
  ...hold("L", [66, 28, 46, 92]), ...hold("R", [66, 28, 46, 92]), chestPitch: still(8, -8), headPitch: still(8, -3),
  headYaw: cycle(8, [[0, -3], [4, 3]]), chestRoll: cycle(8, [[0, 1.2], [4, -1.2]]),
});
loop("laughBelly", 10, {
  ...armLoop("L", 10, [[0, [15, -5, 50, 68]], [5, [18, -5, 50, 74]]]), ...armLoop("R", 10, [[0, [15, -5, 50, 68]], [5, [18, -5, 50, 74]]]),
  chestPitch: cycle(10, [[0, -10], [5, -3]]), headPitch: cycle(10, [[0, -10], [5, -3]]), rootY: cycle(10, [[0, 0], [3, 0.07], [6, 0]]),
});
loop("sadSlump", 80, { ...hold("L", [9, -3, 12, 10]), ...hold("R", [9, -3, 12, 10]), headPitch: cycle(80, [[0, 18], [40, 22]]), chestPitch: cycle(80, [[0, 8], [40, 11]]), headRoll: still(80, 5) });
// a jump of surprise: up, hands to the cheeks, and stay there
const jolt = (a: number, b: number): Key[] => [{ f: 0, v: a }, { f: 4, v: b, ease: "backOut" }];
clips.add("startle", { tracks: {
  ...both("shoulderPitch", jolt(0, 55)), ...both("shoulderRoll", jolt(0, 8)), ...both("armTwist", jolt(0, 18)), ...both("elbow", jolt(0, 112)),
  chestPitch: [{ f: 0, v: 0 }, { f: 3, v: -13, ease: "snap" }, { f: 14, v: -6, ease: "settle" }], headPitch: jolt(0, -7),
  rootY: [{ f: 0, v: 0 }, { f: 4, v: 0.6, ease: "snap" }, { f: 9, v: 0, ease: "smooth" }],
} });
clips.add("nod", { tracks: { headPitch: [{ f: 0, v: 0 }, { f: 5, v: 15, ease: "sine" }, { f: 10, v: -2, ease: "sine" }, { f: 15, v: 12, ease: "sine" }, { f: 21, v: 0, ease: "sine" }] } });
loop("headShake", 20, { headYaw: cycle(20, [[0, 0], [5, 18], [15, -18]]), headPitch: still(20, 4) });

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
