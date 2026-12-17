// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// The detailed model also has: elbow 0 = straight, + bends forward; armTwist + turns the bent forearm in toward the body;
// thumb / finger 0..1 show the thumb or index finger; chestPitch / chestYaw / chestRoll move chest, arms and head.
// The classic avatar ignores those. hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; /** applied last, on top of the gestures, touching only its own channels */ over?: boolean; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
// funny-grasshopper: crying with the fists up by the shoulders, the huge breath, and the wail
clips.add("lookDownShirt", { over: true, tracks: { headPitch: [{ f: 0, v: 24 }], chestPitch: [{ f: 0, v: 6 }] } });
clips.add("cryFists", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 30 }]), ...both("shoulderRoll", [{ f: 0, v: 2 }]), ...both("armTwist", [{ f: 0, v: 74 }]), ...both("elbow", [{ f: 0, v: 132 }]), headPitch: [{ f: 0, v: 12 }], chestPitch: [{ f: 0, v: 4 }] } });
clips.add("windLean", { tracks: { torsoPitch: [{ f: 0, v: -13 }], headPitch: [{ f: 0, v: -6 }], "R.shoulderPitch": [{ f: 0, v: 158 }], "R.shoulderRoll": [{ f: 0, v: 24 }], "R.elbow": [{ f: 0, v: 92 }], "L.shoulderRoll": [{ f: 0, v: 62 }], "L.shoulderPitch": [{ f: 0, v: -24 }], "L.elbow": [{ f: 0, v: 20 }] } });
clips.add("gulpArch", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 20 }, { f: 40, v: -10, ease: "sine" }]), ...both("shoulderRoll", [{ f: 0, v: 24 }, { f: 40, v: 66, ease: "sine" }]), ...both("elbow", [{ f: 0, v: 120 }, { f: 40, v: 30, ease: "sine" }]), headPitch: [{ f: 0, v: 8 }, { f: 40, v: -14, ease: "sine" }], chestPitch: [{ f: 0, v: 2 }, { f: 40, v: -10, ease: "sine" }] } });
clips.add("wailOut", { tracks: { ...both("shoulderPitch", [{ f: 0, v: -18 }]), ...both("shoulderRoll", [{ f: 0, v: 66 }]), ...both("elbow", [{ f: 0, v: 26 }]), headPitch: [{ f: 0, v: -8 }], chestPitch: [{ f: 0, v: 8 }] } });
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

// ---- upside down on the hands (funny-remix swing ride): arms overhead are the legs, the real legs hang over the seat
const hands = (name: string, period: number, reach: number, kick: number) => clips.add(name, {
  loop: true, period,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 180 - reach }, { f: period / 2, v: 180 + reach, ease: "sine" }, { f: period, v: 180 - reach, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 180 + reach }, { f: period / 2, v: 180 - reach, ease: "sine" }, { f: period, v: 180 + reach, ease: "sine" }],
    "L.elbow": [{ f: 0, v: 4 }, { f: period * 0.25, v: 30, ease: "sine" }, { f: period / 2, v: 4, ease: "sine" }, { f: period, v: 4 }],
    "R.elbow": [{ f: 0, v: 4 }, { f: period / 2, v: 4 }, { f: period * 0.75, v: 30, ease: "sine" }, { f: period, v: 4, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 8 }]),
    "L.hipPitch": [{ f: 0, v: -88 - kick }, { f: period / 2, v: -88 + kick, ease: "sine" }, { f: period, v: -88 - kick, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -88 + kick }, { f: period / 2, v: -88 - kick, ease: "sine" }, { f: period, v: -88 + kick, ease: "sine" }],
    headPitch: [{ f: 0, v: -12 }],
  },
});
hands("handWalk", 22, 17, 7);
hands("handSprint", 6, 36, 20);
// both hands on the seat rail, knees bent, leaning into it
clips.add("grabSeat", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 82, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 18 }]), torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: 14 }], headPitch: [{ f: 0, v: 0 }, { f: 6, v: 8 }], "L.hipPitch": [{ f: 0, v: 0 }, { f: 6, v: 24 }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 6, v: -18 }] } });
// hanging on for dear life: arms straight over the head, legs flailing
clips.add("flagHang", { loop: true, period: 9, tracks: { ...both("shoulderPitch", [{ f: 0, v: 172 }]), ...both("shoulderRoll", [{ f: 0, v: 6 }]), headPitch: [{ f: 0, v: -30 }],
  "L.hipPitch": [{ f: 0, v: 26 }, { f: 4.5, v: -30, ease: "sine" }, { f: 9, v: 26, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -30 }, { f: 4.5, v: 26, ease: "sine" }, { f: 9, v: -30, ease: "sine" }] } });

// sitting on a ride seat, holding the chains
clips.add("sitRide", { tracks: { ...both("hipPitch", [{ f: 0, v: 90 }]), ...both("shoulderPitch", [{ f: 0, v: 58 }]), ...both("shoulderRoll", [{ f: 0, v: 22 }]), ...both("elbow", [{ f: 0, v: 40 }]) } });

// ---- funny-remix baby and fish: a baby held up under the arms, legs dangling and kicking a little; and the arms that hold it
clips.add("babyHeld", { loop: true, period: 48, tracks: {
  "L.hipPitch": [{ f: 0, v: 30 }, { f: 24, v: 46, ease: "sine" }, { f: 48, v: 30, ease: "sine" }],
  "R.hipPitch": [{ f: 0, v: 46 }, { f: 24, v: 28, ease: "sine" }, { f: 48, v: 46, ease: "sine" }],
  ...both("shoulderPitch", [{ f: 0, v: 10 }]), ...both("shoulderRoll", [{ f: 0, v: 9 }]), ...both("elbow", [{ f: 0, v: 22 }]),
} });
clips.add("lookRightABit", { over: true, tracks: { headYaw: [{ f: 0, v: -22 }] } });
clips.add("holdFish", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 40 }]), ...both("shoulderRoll", [{ f: 0, v: 4 }]), ...both("armTwist", [{ f: 0, v: 28 }]), ...both("elbow", [{ f: 0, v: 46 }]) } });
clips.add("holdBaby", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 74 }]), ...both("shoulderRoll", [{ f: 0, v: 0 }]), ...both("armTwist", [{ f: 0, v: 24 }]), ...both("elbow", [{ f: 0, v: 14 }]) } });

clips.add("lookDownSlow", { tracks: { headPitch: [{ f: 0, v: 0 }, { f: 9, v: 26, ease: "easeInOutSine" }] } });
clips.add("carryShoulder", { over: true, tracks: { "R.shoulderPitch": [{ f: 0, v: 52 }], "R.shoulderRoll": [{ f: 0, v: 6 }], "R.elbow": [{ f: 0, v: 108 }] } });

// ---- golf (funny-remix golf): arms in front, the chest does the turning; + chestYaw winds up to the character's left
type Golf = [number, number, number, number, number, number, number]; // shoulderPitch, shoulderRoll, elbow, chestYaw, torsoPitch, headYaw, headPitch
const golfTracks = (poses: [number, Golf, string?][], legs = 1): Record<string, Key[]> => {
  const track = (i: number): Key[] => poses.map(([f, p, e]) => ({ f, v: p[i], ease: e ?? "sine" }));
  return { ...both("shoulderPitch", track(0)), ...both("shoulderRoll", track(1)), ...both("elbow", track(2)), chestYaw: track(3), torsoPitch: track(4), headYaw: track(5), headPitch: track(6),
    "L.hipPitch": [{ f: 0, v: 14 * legs }], "R.hipPitch": [{ f: 0, v: -12 * legs }] };
};
const ADDRESS: Golf = [42, -27, 8, 0, 15, 0, 4];
clips.add("golfAddress", { loop: true, period: 36, tracks: golfTracks([[0, ADDRESS], [9, [46, -27, 8, 5, 15, 0, 4]], [18, ADDRESS], [36, ADDRESS]]) });
// hit at frame 22
clips.add("golfSwing", { tracks: golfTracks([[0, ADDRESS], [15, [100, -14, 66, 52, 8, -34, 8]], [18, [104, -14, 70, 56, 8, -36, 8]], [22, [40, -27, 4, -4, 20, 0, 18], "easeInCubic"], [30, [138, -20, 34, -86, -4, 46, -16], "easeOutCubic"], [60, [130, -18, 40, -80, -6, 40, -20]]]) });
// the angry one: a long wind-up, hit at frame 30
clips.add("golfSmash", { tracks: golfTracks([[0, ADDRESS], [22, [172, 2, 52, 52, -6, -30, 0]], [26, [178, 4, 58, 56, -8, -34, 0]], [30, [36, -27, 0, -8, 30, 4, 20], "easeInCubic"], [38, [170, -14, 40, -112, -14, 60, -30], "easeOutCubic"], [70, [160, -14, 46, -100, -12, 50, -34]]], 1.6) });
// standing with the club hanging from the right hand
clips.add("golfStand", { tracks: { "R.shoulderPitch": [{ f: 0, v: 10 }], "R.shoulderRoll": [{ f: 0, v: 8 }], "R.elbow": [{ f: 0, v: 14 }], "L.shoulderRoll": [{ f: 0, v: 6 }] } });
// clubbed on the head by the ball
clips.add("golfBonk", { tracks: {
  "L.shoulderPitch": [{ f: 0, v: 20 }, { f: 4, v: 40, ease: "backOut" }], "L.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: 58, ease: "backOut" }], "L.elbow": [{ f: 0, v: 20 }, { f: 4, v: 70, ease: "backOut" }],
  "R.shoulderPitch": [{ f: 0, v: 20 }, { f: 4, v: 8, ease: "backOut" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: 46, ease: "backOut" }], "R.elbow": [{ f: 0, v: 14 }],
  headPitch: [{ f: 0, v: 0 }, { f: 3, v: 30, ease: "snap" }, { f: 10, v: -4, ease: "sine" }, { f: 18, v: 8, ease: "sine" }], headRoll: [{ f: 0, v: 0 }, { f: 3, v: -16, ease: "snap" }, { f: 12, v: 12, ease: "sine" }, { f: 22, v: -5, ease: "sine" }],
  chestPitch: [{ f: 0, v: 0 }, { f: 4, v: 12, ease: "snap" }, { f: 14, v: 3 }], "L.hipPitch": [{ f: 0, v: 0 }, { f: 5, v: 34 }, { f: 16, v: 0 }], rootY: [{ f: 0, v: 0 }, { f: 3, v: -0.22, ease: "snap" }, { f: 10, v: 0, ease: "smooth" }] } });
// a hand shading the eyes, looking far up
clips.add("golfLookFar", { tracks: { "L.shoulderPitch": [{ f: 0, v: 0 }, { f: 8, v: 104, ease: "backOut" }], "L.shoulderRoll": [{ f: 0, v: 0 }, { f: 8, v: 56 }], "L.elbow": [{ f: 0, v: 0 }, { f: 8, v: 90 }], "L.armTwist": [{ f: 0, v: 0 }, { f: 8, v: 14 }],
  "R.shoulderPitch": [{ f: 0, v: 10 }], "R.elbow": [{ f: 0, v: 14 }], chestPitch: [{ f: 0, v: 0 }, { f: 10, v: -7 }], headPitch: [{ f: 0, v: 0 }, { f: 10, v: -16 }] } });
clips.add("golfLookUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 14 }], "R.elbow": [{ f: 0, v: 14 }], "R.shoulderRoll": [{ f: 0, v: 14 }], "L.shoulderRoll": [{ f: 0, v: 16 }], chestPitch: [{ f: 0, v: -6 }], headPitch: [{ f: 0, v: -20 }] } });

// "oh no": arms thrown a little wide and low, so the face stays clear
clips.add("golfOhNo", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 8 }, { f: 5, v: 22, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 5, v: 48, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 14 }, { f: 5, v: 34, ease: "backOut" }]), chestPitch: [{ f: 0, v: 0 }, { f: 5, v: -9, ease: "snap" }], headPitch: [{ f: 0, v: -14 }, { f: 6, v: -4 }] } });

// ---- funny-remix toad flip: the take-off of a backflip, and legs kicking the air after landing on the head
clips.add("jumpFlip", { tracks: { ...both("shoulderPitch", [{ f: 0, v: -30 }, { f: 6, v: 165, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 8 }, { f: 6, v: 24 }]), ...both("elbow", [{ f: 0, v: 40 }, { f: 6, v: 14 }]),
  "L.hipPitch": [{ f: 0, v: 0 }, { f: 9, v: 78, ease: "backOut" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 9, v: 62, ease: "backOut" }] } });
clips.add("plantKick", { loop: true, period: 16, tracks: { ...both("shoulderPitch", [{ f: 0, v: 150 }]), ...both("shoulderRoll", [{ f: 0, v: 62 }]), ...both("elbow", [{ f: 0, v: 20 }]),
  "L.hipPitch": [{ f: 0, v: 40 }, { f: 8, v: -22, ease: "sine" }, { f: 16, v: 40, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -30 }, { f: 8, v: 34, ease: "sine" }, { f: 16, v: -30, ease: "sine" }] } });

// flat on his back: limbs spread; and the jolt when something lands on his belly
clips.add("sprawl", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 14 }]), ...both("shoulderRoll", [{ f: 0, v: 74 }]), ...both("elbow", [{ f: 0, v: 24 }]), "L.hipPitch": [{ f: 0, v: 14 }], "R.hipPitch": [{ f: 0, v: 2 }] } });
clips.add("winded", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 14 }, { f: 3, v: 64, ease: "snap" }, { f: 14, v: 22, ease: "settle" }]), ...both("shoulderRoll", [{ f: 0, v: 74 }, { f: 3, v: 58 }, { f: 14, v: 74 }]),
  ...both("elbow", [{ f: 0, v: 24 }, { f: 3, v: 70, ease: "snap" }, { f: 14, v: 30 }]), "L.hipPitch": [{ f: 0, v: 14 }, { f: 3, v: 56, ease: "snap" }, { f: 15, v: 12, ease: "settle" }], "R.hipPitch": [{ f: 0, v: 2 }, { f: 3, v: 44, ease: "snap" }, { f: 15, v: 2, ease: "settle" }] } });

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
// basketball (funny-remix basket-push)
clips.add("shootUp", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 60 }, { f: 6, v: 140, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 80 }, { f: 6, v: 34, ease: "easeOutCubic" }]), ...both("shoulderRoll", [{ f: 0, v: 4 }]), ...both("armTwist", [{ f: 0, v: 20 }]), headPitch: [{ f: 0, v: -6 }], chestPitch: [{ f: 0, v: -4 }] } });
clips.add("armsWide", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 6, v: 46, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 6, v: 72, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 6, v: 20 }]), chestPitch: [{ f: 0, v: 0 }, { f: 6, v: -8 }] } });
clips.add("stuckNet", { loop: true, period: 30, tracks: { ...both("shoulderPitch", [{ f: 0, v: 20 }]), ...both("shoulderRoll", [{ f: 0, v: 66 }]), ...both("elbow", [{ f: 0, v: 30 }]), "L.hipPitch": [{ f: 0, v: 24 }, { f: 15, v: 6, ease: "sine" }, { f: 30, v: 24, ease: "sine" }], "R.hipPitch": [{ f: 0, v: 6 }, { f: 15, v: 24, ease: "sine" }, { f: 30, v: 6, ease: "sine" }] } });

clips.add("bbHold", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 46 }]), ...both("shoulderRoll", [{ f: 0, v: -6 }]), ...both("armTwist", [{ f: 0, v: 30 }]), ...both("elbow", [{ f: 0, v: 72 }]), headPitch: [{ f: 0, v: -4 }] } });
clips.add("bellyBump", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 8, v: -38, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 40 }, { f: 8, v: 46 }]), ...both("elbow", [{ f: 0, v: 30 }]), chestPitch: [{ f: 0, v: 0 }, { f: 9, v: -20 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: -9 }], headPitch: [{ f: 0, v: 0 }, { f: 9, v: 12 }], "L.hipPitch": [{ f: 0, v: 0 }, { f: 9, v: -20 }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 9, v: 26 }] } });
clips.add("ballCurl", { tracks: { ...both("hipPitch", [{ f: 0, v: 108 }]), ...both("shoulderPitch", [{ f: 0, v: 62 }]), ...both("shoulderRoll", [{ f: 0, v: 8 }]), ...both("armTwist", [{ f: 0, v: 34 }]), ...both("elbow", [{ f: 0, v: 64 }]), chestPitch: [{ f: 0, v: 34 }], headPitch: [{ f: 0, v: 24 }], rootY: [{ f: 0, v: -0.25 }] } });

export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};

// ---- funny-remix "car walk": pants held open, a front flip into them, and driving while sitting on the ground ------
const SIT = -1.9; // rootY that puts the seat of the pants on the ground
const sit = (period: number, chest = -8) => ({ "L.hipPitch": still(period, 90), "R.hipPitch": still(period, 90), rootY: still(period, SIT), chestPitch: still(period, chest) });
const WHEEL_L: Arm = [48, 8, 24, 30], WHEEL_R: Arm = [48, 8, 24, 30];
/** both hands on a wheel that is not there; turning it, with the engine shaking him */
const steer = (period: number) => ({
  ...armLoop("L", period, [[0, [38, 8, 24, 30]], [period / 2, [58, 8, 24, 30]]]), ...armLoop("R", period, [[0, [58, 8, 24, 30]], [period / 2, [38, 8, 24, 30]]]),
});
const shiver = (period: number) => cycle(period, Array.from({ length: period / 2 }, (_, i) => [i * 2, SIT + (i % 2) * 0.07] as [number, number]));
loop("sitClap", 9, { ...armLoop("L", 9, [[0, [36, -12, 46, 60]], [4, [40, -30, 70, 56]]]), ...armLoop("R", 9, [[0, [36, -12, 46, 60]], [4, [40, -30, 70, 56]]]), ...sit(9), headRoll: still(9, 4) });
loop("sitWheel", 16, { ...steer(16), ...sit(16), rootY: shiver(16), headRoll: cycle(16, [[0, -5], [8, 5]]) });
loop("sitSignal", 16, { ...hold("L", WHEEL_L), ...hold("R", WHEEL_R), ...sit(16), rootY: shiver(16),
  "L.hipPitch": cycle(16, [[0, 90], [3, 124], [9, 124], [12, 90]]) });
loop("sitHonk", 14, { ...hold("L", WHEEL_L), ...sit(14), rootY: shiver(14),
  ...armLoop("R", 14, [[0, [72, 30, 20, 60]], [3, [86, -14, 74, 118]], [6, [72, 30, 20, 60]]]) });
loop("sitReverse", 16, { ...hold("L", [78, 4, 20, 24]), ...hold("R", [-48, 46, 0, 14]), ...sit(16, -4), rootY: shiver(16), headYaw: still(16, -72), chestYaw: still(16, -22) });
loop("sitRest", 60, { ...hold("L", [16, 22, 8, 20]), ...hold("R", [16, 22, 8, 20]), ...sit(60, -6) });
clips.add("sitLookDown", { tracks: { headPitch: [{ f: 0, v: 0 }, { f: 9, v: 17, ease: "easeOutQuad" }], chestPitch: [{ f: 0, v: -6 }, { f: 9, v: 7 }] } });
clips.add("sitLookUp", { tracks: { headPitch: [{ f: 0, v: 17 }, { f: 4, v: -2, ease: "snap" }], chestPitch: [{ f: 0, v: 7 }, { f: 5, v: -10, ease: "snap" }],
  ...both("shoulderPitch", [{ f: 0, v: 16 }, { f: 5, v: 26, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 22 }, { f: 5, v: 46, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 20 }, { f: 5, v: 36 }]) } });
// the two who hold the pants open
clips.add("holdPants", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 66 }]), ...both("shoulderRoll", [{ f: 0, v: 0 }]), ...both("elbow", [{ f: 0, v: 14 }]), torsoPitch: [{ f: 0, v: 4 }], headPitch: [{ f: 0, v: -8 }] } });
// tuck for the flip, then legs straight down into the waistband with the arms up
clips.add("flipTuck", { tracks: {
  ...both("hipPitch", [{ f: 0, v: 60 }, { f: 6, v: 108, ease: "easeOutQuad" }, { f: 16, v: 108 }, { f: 23, v: 2, ease: "easeInOutSine" }]),
  ...both("shoulderPitch", [{ f: 0, v: 110 }, { f: 6, v: 70 }, { f: 16, v: 70 }, { f: 23, v: 168, ease: "backOut" }]),
  ...both("shoulderRoll", [{ f: 0, v: 24 }, { f: 23, v: 18 }]), ...both("elbow", [{ f: 0, v: 20 }, { f: 6, v: 72 }, { f: 16, v: 72 }, { f: 23, v: 10 }]),
} });
// a wobble, a little hop, and down onto the seat of the pants
clips.add("fallSit", { tracks: {
  "L.hipPitch": [{ f: 0, v: 0 }, { f: 5, v: 36 }, { f: 9, v: -18 }, { f: 16, v: 90, ease: "easeInQuad" }],
  "R.hipPitch": [{ f: 0, v: 0 }, { f: 5, v: -22 }, { f: 9, v: 44 }, { f: 16, v: 90, ease: "easeInQuad" }],
  rootY: [{ f: 0, v: 0 }, { f: 5, v: 0.5, ease: "easeOutQuad" }, { f: 10, v: 0.7 }, { f: 16, v: SIT, ease: "easeInQuad" }, { f: 19, v: SIT + 0.35, ease: "easeOutQuad" }, { f: 22, v: SIT, ease: "easeInQuad" }],
  ...both("shoulderPitch", [{ f: 0, v: 30 }, { f: 5, v: 110 }, { f: 10, v: 150 }, { f: 18, v: 40 }]),
  ...both("shoulderRoll", [{ f: 0, v: 20 }, { f: 5, v: 70 }, { f: 10, v: 44 }, { f: 18, v: 30 }]),
  ...both("elbow", [{ f: 0, v: 10 }, { f: 8, v: 40 }, { f: 18, v: 20 }]),
  chestPitch: [{ f: 0, v: 0 }, { f: 5, v: 14 }, { f: 10, v: -16 }, { f: 16, v: -20 }, { f: 22, v: -8 }],
} });
// the head turned to the lens while the body drives past
clips.add("lookCam", { over: true, tracks: { headYaw: [{ f: 0, v: 34 }] } });
clips.add("lookCamFar", { over: true, tracks: { headYaw: [{ f: 0, v: 56 }] } });
// a present held low in front; a lighter still held up after the blast (funny-remix dog candles)
clips.add("holdGift", { tracks: { "R.shoulderPitch": [{ f: 0, v: 58 }], "R.elbow": [{ f: 0, v: 58 }] } });
clips.add("holdUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 20 }], "R.shoulderRoll": [{ f: 0, v: -7 }], "R.elbow": [{ f: 0, v: 112 }] } });
// the lighter held out to a candle: the flame tip lands about 2.4 up, 4.1 ahead and 1.6 to the right of the feet
clips.add("lightCandles", { tracks: { torsoPitch: [{ f: 0, v: 20 }], headPitch: [{ f: 0, v: -12 }], "R.shoulderPitch": [{ f: 0, v: 59 }], "R.elbow": [{ f: 0, v: 30 }] } });
// bending over to look at something on a low table (funny-remix dog candles)
clips.add("leanIn", { tracks: { torsoPitch: [{ f: 0, v: 0 }, { f: 14, v: 30, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 14, v: -18, ease: "smooth" }] } });

// ---- funny-remix balloon: in an armchair (actor y = the cushion top), both hands holding the neck at the mouth
clips.add("chairSit", { tracks: { ...both("hipPitch", [{ f: 0, v: 74 }]), rootY: [{ f: 0, v: -1.9 }], chestPitch: [{ f: 0, v: -10 }] } });
clips.add("chairBlow", { loop: true, period: 24, tracks: {
  ...both("shoulderPitch", [{ f: 0, v: 74 }]), ...both("shoulderRoll", [{ f: 0, v: -14 }]), ...both("armTwist", [{ f: 0, v: 62 }]), ...both("elbow", [{ f: 0, v: 92 }]),
  headPitch: [{ f: 0, v: -16 }, { f: 12, v: -11, ease: "sine" }, { f: 24, v: -16, ease: "sine" }],
  chestPitch: [{ f: 0, v: -13 }, { f: 12, v: -5, ease: "sine" }, { f: 24, v: -13, ease: "sine" }],
} });


// ---- funny-ooo-abduction: arms opening with the "ooooo", head back; legs dangling while lifted; the mic held high
clips.add("oooArms", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 10, v: 34, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 10, v: 56, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 10, v: 34 }]),
  headPitch: [{ f: 0, v: 0 }, { f: 9, v: -19, ease: "smooth" }], chestPitch: [{ f: 0, v: 0 }, { f: 10, v: -7, ease: "smooth" }] } });
clips.add("floatLegs", { tracks: { "L.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: 22, ease: "smooth" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: -12, ease: "smooth" }] } });
clips.add("micOut", { tracks: { "R.shoulderPitch": [{ f: 0, v: 84 }], "R.elbow": [{ f: 0, v: 10 }], "R.shoulderRoll": [{ f: 0, v: 6 }] } });
clips.add("micUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 84 }, { f: 9, v: 156, ease: "backOut" }], "R.elbow": [{ f: 0, v: 10 }, { f: 9, v: 6 }], "R.shoulderRoll": [{ f: 0, v: 8 }], headPitch: [{ f: 0, v: 0 }, { f: 9, v: -24, ease: "smooth" }], chestPitch: [{ f: 0, v: 0 }, { f: 9, v: -8 }] } });

// ---- grandma soup: one big kick with the right leg
clips.add("bigKick", { tracks: { "R.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: -38, ease: "sine" }, { f: 13, v: 92, ease: "snap" }, { f: 24, v: 78 }, { f: 36, v: 0, ease: "smooth" }],
  "R.knee": [{ f: 0, v: 0 }, { f: 8, v: 70 }, { f: 13, v: 4, ease: "snap" }, { f: 36, v: 0 }], ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 8, v: 44 }, { f: 36, v: 10, ease: "smooth" }]), ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 13, v: 24 }, { f: 36, v: 0, ease: "smooth" }]),
  chestPitch: [{ f: 0, v: 0 }, { f: 13, v: -13, ease: "snap" }, { f: 36, v: 0, ease: "smooth" }] } });

// washing: the right hand rubs from side to side in front of the body
clips.add("scrub", { loop: true, period: 14, tracks: { "R.shoulderPitch": [{ f: 0, v: 66 }], "R.elbow": [{ f: 0, v: 34 }], "R.shoulderRoll": [{ f: 0, v: -22 }, { f: 7, v: 20, ease: "sine" }, { f: 14, v: -22, ease: "sine" }],
  torsoPitch: [{ f: 0, v: 9 }], headPitch: [{ f: 0, v: 15 }] } });

// ---- funny-remix ice cream: licking a cone, holding a fish up like a cone, diving after it
clips.add("lickCone", { loop: true, period: 22, tracks: { "R.shoulderPitch": [{ f: 0, v: 22 }], "R.shoulderRoll": [{ f: 0, v: -30 }], "R.armTwist": [{ f: 0, v: 46 }], "R.elbow": [{ f: 0, v: 92 }],
  headPitch: [{ f: 0, v: 4 }, { f: 8, v: 17, ease: "easeInOutSine" }, { f: 16, v: 2, ease: "easeInOutSine" }, { f: 22, v: 4 }], headRoll: [{ f: 0, v: 5 }] } });
clips.add("holdCarp", { loop: true, period: 24, tracks: { ...both("shoulderPitch", [{ f: 0, v: 46 }]), ...both("shoulderRoll", [{ f: 0, v: -18 }]), ...both("armTwist", [{ f: 0, v: 40 }]), ...both("elbow", [{ f: 0, v: 66 }]),
  torsoPitch: [{ f: 0, v: 5 }], headPitch: [{ f: 0, v: 5 }, { f: 9, v: 15, ease: "easeInOutSine" }, { f: 18, v: 3, ease: "easeInOutSine" }, { f: 24, v: 5 }] } });
clips.add("holdCarpStill", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 46 }]), ...both("shoulderRoll", [{ f: 0, v: -18 }]), ...both("armTwist", [{ f: 0, v: 40 }]), ...both("elbow", [{ f: 0, v: 66 }]), torsoPitch: [{ f: 0, v: 4 }], headPitch: [{ f: 0, v: 7 }] } });
clips.add("leapDive", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 170 }]), ...both("shoulderRoll", [{ f: 0, v: 8 }]), ...both("elbow", [{ f: 0, v: 6 }]), "L.hipPitch": [{ f: 0, v: -8 }], "R.hipPitch": [{ f: 0, v: -22 }], headPitch: [{ f: 0, v: -30 }] } });
// the breath runs out: arms fly up in the fall, settle on the ground, open again with the next "OOOO"; a look both ways
clips.add("dropFlail", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 34 }, { f: 5, v: 150, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 56 }, { f: 5, v: 30 }]), ...both("elbow", [{ f: 0, v: 34 }, { f: 5, v: 10 }]), headPitch: [{ f: 0, v: -19 }, { f: 5, v: 8 }], chestPitch: [{ f: 0, v: -7 }, { f: 5, v: 2 }] } });
clips.add("armsDown", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 150 }, { f: 4, v: 8, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 30 }, { f: 4, v: 6 }]), ...both("elbow", [{ f: 0, v: 10 }, { f: 4, v: 10 }]), headPitch: [{ f: 0, v: 8 }, { f: 3, v: 14 }, { f: 8, v: 0 }], chestPitch: [{ f: 0, v: 2 }, { f: 3, v: 12 }, { f: 8, v: 0 }],
  "L.hipPitch": [{ f: 0, v: 22 }, { f: 3, v: 0 }], "R.hipPitch": [{ f: 0, v: -12 }, { f: 3, v: 0 }] } });
clips.add("oooAgain", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 8 }, { f: 6, v: 34, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 6, v: 62, ease: "backOut" }]), ...both("elbow", [{ f: 0, v: 10 }, { f: 6, v: 34 }]), headPitch: [{ f: 0, v: 0 }, { f: 6, v: -21 }], chestPitch: [{ f: 0, v: 0 }, { f: 6, v: -9 }],
  "L.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: 24, ease: "smooth" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: -12, ease: "smooth" }] } });
clips.add("oooStop", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 34 }, { f: 6, v: 6, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 56 }, { f: 6, v: 6, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 34 }, { f: 6, v: 12 }]), headPitch: [{ f: 0, v: -19 }, { f: 6, v: 0 }], chestPitch: [{ f: 0, v: -7 }, { f: 6, v: 0 }] } });
clips.add("lookSides", { tracks: { headYaw: [{ f: 0, v: 0 }, { f: 5, v: -30, ease: "snap" }, { f: 11, v: -30 }, { f: 17, v: 30, ease: "snap" }, { f: 23, v: 30 }, { f: 29, v: 0, ease: "smooth" }] } });
clips.add("chairShock", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 55 }]), ...both("shoulderRoll", [{ f: 0, v: 55 }]), ...both("elbow", [{ f: 0, v: 40 }]), ...both("armTwist", [{ f: 0, v: 0 }]), headPitch: [{ f: 0, v: -6 }], chestPitch: [{ f: 0, v: -8 }] } });
clips.add("puffFloat", { loop: true, period: 12, tracks: {
  ...both("shoulderRoll", [{ f: 0, v: 66 }, { f: 6, v: 108, ease: "sine" }, { f: 12, v: 66, ease: "sine" }]), ...both("shoulderPitch", [{ f: 0, v: 12 }]), ...both("elbow", [{ f: 0, v: 12 }]), ...both("armTwist", [{ f: 0, v: 0 }]),
  "L.hipPitch": [{ f: 0, v: 26 }, { f: 6, v: -8, ease: "sine" }, { f: 12, v: 26, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -8 }, { f: 6, v: 26, ease: "sine" }, { f: 12, v: -8, ease: "sine" }],
  rootY: [{ f: 0, v: 0 }], chestPitch: [{ f: 0, v: 0 }], headPitch: [{ f: 0, v: 0 }],
} });
clips.add("filmPhone", { tracks: { "R.shoulderPitch": [{ f: 0, v: 88 }], "R.shoulderRoll": [{ f: 0, v: -6 }], "R.elbow": [{ f: 0, v: 56 }], "R.armTwist": [{ f: 0, v: 26 }], headPitch: [{ f: 0, v: -4 }] } });
clips.add("showPhone", { tracks: { "R.shoulderPitch": [{ f: 0, v: 50 }], "R.shoulderRoll": [{ f: 0, v: -10 }], "R.elbow": [{ f: 0, v: 40 }], "R.armTwist": [{ f: 0, v: 26 }] } });
clips.add("phoneDown", { tracks: { "R.shoulderPitch": [{ f: 0, v: 88 }, { f: 12, v: 8, ease: "easeInOutSine" }], "R.elbow": [{ f: 0, v: 56 }, { f: 12, v: 14, ease: "easeInOutSine" }], "R.armTwist": [{ f: 0, v: 26 }, { f: 12, v: 0 }], headPitch: [{ f: 0, v: -4 }, { f: 12, v: -14 }] } });
clips.add("lookUpHigh", { tracks: { headPitch: [{ f: 0, v: -30 }], chestPitch: [{ f: 0, v: -10 }] } });
// the hand still up where the cone was, then two clenched fists (funny-remix ice cream)
clips.add("emptyHand", { tracks: { "R.shoulderPitch": [{ f: 0, v: 22 }], "R.shoulderRoll": [{ f: 0, v: -30 }], "R.armTwist": [{ f: 0, v: 46 }], "R.elbow": [{ f: 0, v: 92 }] } });
// looks down at the empty hand, then up at whoever took it
clips.add("checkHand", { tracks: { "R.shoulderPitch": [{ f: 0, v: 22 }], "R.shoulderRoll": [{ f: 0, v: -30 }], "R.armTwist": [{ f: 0, v: 46 }], "R.elbow": [{ f: 0, v: 92 }],
  headPitch: [{ f: 0, v: 4 }, { f: 8, v: 24, ease: "easeInOutSine" }, { f: 17, v: 24 }, { f: 24, v: -2, ease: "easeInOutSine" }] } });
// watches something fly over his head, then follows it down
clips.add("watchFly", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 16 }]), ...both("elbow", [{ f: 0, v: 40 }]), headPitch: [{ f: 0, v: -2 }, { f: 18, v: -4 }, { f: 27, v: -30, ease: "easeInOutSine" }, { f: 34, v: -18 }, { f: 46, v: 14, ease: "easeInOutSine" }] } });
clips.add("reachOut", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 40 }, { f: 7, v: 96, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 4 }]), ...both("elbow", [{ f: 0, v: 40 }, { f: 7, v: 6 }]), headPitch: [{ f: 0, v: 6 }, { f: 7, v: -10, ease: "backOut" }], chestPitch: [{ f: 0, v: 0 }, { f: 7, v: 9 }] } });
// holding it in: head down, shoulders hitching
clips.add("sobHead", { loop: true, period: 20, tracks: { ...both("shoulderPitch", [{ f: 0, v: 6 }, { f: 5, v: 14, ease: "easeOutQuad" }, { f: 20, v: 6, ease: "easeInOutSine" }]), ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 5, v: 13 }, { f: 20, v: 6 }]), ...both("elbow", [{ f: 0, v: 14 }]),
  headPitch: [{ f: 0, v: 17 }, { f: 5, v: 9, ease: "easeOutQuad" }, { f: 20, v: 17, ease: "easeInOutSine" }] } });
// the full bawl: head back, fists low and out, the whole body pumping
clips.add("bawl", { loop: true, period: 14, tracks: { ...both("shoulderPitch", [{ f: 0, v: 16 }, { f: 7, v: 34, ease: "easeInOutSine" }, { f: 14, v: 16, ease: "easeInOutSine" }]), ...both("shoulderRoll", [{ f: 0, v: 26 }, { f: 7, v: 40 }, { f: 14, v: 26 }]), ...both("elbow", [{ f: 0, v: 62 }]),
  headPitch: [{ f: 0, v: -16 }, { f: 7, v: -23, ease: "easeInOutSine" }, { f: 14, v: -16, ease: "easeInOutSine" }], headRoll: [{ f: 0, v: -4 }, { f: 7, v: 4, ease: "easeInOutSine" }, { f: 14, v: -4, ease: "easeInOutSine" }], chestPitch: [{ f: 0, v: -4 }, { f: 7, v: -9 }, { f: 14, v: -4 }] } });
clips.add("fists", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 18 }]), ...both("shoulderRoll", [{ f: 0, v: 10 }]), ...both("elbow", [{ f: 0, v: 108 }]), headPitch: [{ f: 0, v: 0 }, { f: 5, v: 14, ease: "easeInOutSine" }, { f: 11, v: 6, ease: "easeInOutSine" }] } });

// ---- funny-remix sushi cat: fishing from the edge of a loft bed (actor y = the mattress top, legs dangling) ------
const perch = (period: number, chest = -3, kick = 0) => ({
  "L.hipPitch": cycle(period, [[0, 34], [period / 2, 34 + kick]]), "R.hipPitch": cycle(period, [[0, 34 + kick], [period / 2, 34]]),
  rootY: still(period, -1.9), chestPitch: still(period, chest),
});
const ROD: Arm = [36, 10, 24, 54], REEL: Arm = [44, -4, 48, 66], ROD_LOW: Arm = [8, 20, 8, 58];
loop("fishSit", 40, { ...hold("R", ROD), ...hold("L", REEL), ...perch(40, 2, 9), headPitch: cycle(40, [[0, 12], [20, 16]]) });
loop("fishReel", 8, { ...armLoop("R", 8, [[0, ROD], [4, [42, 10, 24, 58]]]), ...armLoop("L", 8, [[0, [36, -4, 48, 58]], [2, [46, -10, 52, 66]], [4, [52, -2, 46, 74]], [6, [42, 4, 42, 64]]]), ...perch(8, -5), headPitch: still(8, 14), headRoll: cycle(8, [[0, -3], [4, 3]]) });
/** takes something from in front of him with the left hand */
clips.add("fishPluck", { tracks: { ...hold("R", ROD), "L.shoulderPitch": [{ f: 0, v: 44 }, { f: 8, v: 90, ease: "easeOutCubic" }, { f: 11, v: 90 }], "L.shoulderRoll": [{ f: 0, v: -4 }, { f: 8, v: -8 }], "L.armTwist": [{ f: 0, v: 48 }, { f: 8, v: 24 }], "L.elbow": [{ f: 0, v: 66 }, { f: 8, v: 14 }],
  "L.hipPitch": [{ f: 0, v: 34 }], "R.hipPitch": [{ f: 0, v: 34 }], rootY: [{ f: 0, v: -1.9 }], chestPitch: [{ f: 0, v: 2 }, { f: 8, v: 10 }] } });
loop("fishChew", 10, { ...hold("R", ROD_LOW), ...armLoop("L", 10, [[0, [52, -12, 62, 118]], [5, [56, -12, 62, 122]]]), ...perch(10, -6, 0), headRoll: cycle(10, [[0, -5], [5, 5]]), headPitch: cycle(10, [[0, -4], [5, 2]]) });
/** both hands fanning the mouth, head shaking, legs kicking */
loop("wasabiPanic", 6, { ...armLoop("R", 6, [[0, [14, 38, 4, 92]], [3, [30, 52, 0, 68]]]), ...armLoop("L", 6, [[0, [30, 52, 0, 68]], [3, [14, 38, 4, 92]]]),
  "L.hipPitch": cycle(6, [[0, 22], [3, 62]]), "R.hipPitch": cycle(6, [[0, 62], [3, 22]]), rootY: cycle(6, [[0, -1.9], [3, -1.72]]), chestPitch: still(6, -8),
  headYaw: cycle(6, [[0, -9], [3, 9]]), headPitch: still(6, -12) });

// funny-remix backyard fails
clips.add("bandPull", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 70 }]), ...both("shoulderRoll", [{ f: 0, v: -30 }]), ...both("armTwist", [{ f: 0, v: 90 }]), ...both("elbow", [{ f: 0, v: 80 }]), torsoPitch: [{ f: 0, v: 10 }], headPitch: [{ f: 0, v: -6 }], headYaw: [{ f: 0, v: 30 }], "L.hipPitch": [{ f: 0, v: 12 }], "R.hipPitch": [{ f: 0, v: -10 }] } });
clips.add("bandHaul", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 70 }, { f: 14, v: 56, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: -30 }]), ...both("armTwist", [{ f: 0, v: 90 }]), ...both("elbow", [{ f: 0, v: 80 }, { f: 14, v: 66, ease: "smooth" }]), torsoPitch: [{ f: 0, v: 10 }, { f: 14, v: -20, ease: "smooth" }], headPitch: [{ f: 0, v: -6 }, { f: 14, v: 6 }], headYaw: [{ f: 0, v: 30 }], "L.hipPitch": [{ f: 0, v: 12 }, { f: 14, v: 34 }], "R.hipPitch": [{ f: 0, v: -10 }, { f: 14, v: -8 }] } });
clips.add("holdHandle", { tracks: { "R.shoulderPitch": [{ f: 0, v: 38 }], "R.shoulderRoll": [{ f: 0, v: -12 }], "R.elbow": [{ f: 0, v: 100 }] } });
clips.add("loungeHammock", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 12 }]), ...both("shoulderRoll", [{ f: 0, v: 8 }]), ...both("armTwist", [{ f: 0, v: 30 }]), ...both("elbow", [{ f: 0, v: 30 }]), "L.hipPitch": [{ f: 0, v: 40 }], "R.hipPitch": [{ f: 0, v: 30 }], headPitch: [{ f: 0, v: 32 }], headYaw: [{ f: 0, v: -36 }] } });
clips.add("wrapped", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 4 }]), ...both("shoulderRoll", [{ f: 0, v: -3 }]), "L.hipPitch": [{ f: 0, v: 18 }], "R.hipPitch": [{ f: 0, v: 18 }], headPitch: [{ f: 0, v: 16 }], headYaw: [{ f: 0, v: -62 }] } });

// ---- funny-remix sushi cat: Kyle in a gamer chair, eating with chopsticks (actor y = the chair seat) -------------
const chair = (period: number, chest = 4) => ({ "L.hipPitch": still(period, 78), "R.hipPitch": still(period, 78), rootY: still(period, -1.9), chestPitch: still(period, chest) });
const STICKS: Arm = [34, 8, 14, 62], LAP: Arm = [26, 12, 34, 52];
loop("seatChill", 40, { ...hold("L", LAP), ...armLoop("R", 40, [[0, STICKS], [20, [38, 8, 14, 68]]]), ...chair(40, -2), headRoll: cycle(40, [[0, -5], [20, 5]]), headPitch: cycle(40, [[0, -4], [20, 3]]) });
clips.add("seatReach", { tracks: { "L.shoulderPitch": [{ f: 0, v: 26 }], "L.elbow": [{ f: 0, v: 52 }], "L.armTwist": [{ f: 0, v: 34 }], "R.shoulderPitch": [{ f: 0, v: 34 }, { f: 9, v: 66, ease: "easeOutCubic" }], "R.elbow": [{ f: 0, v: 62 }, { f: 9, v: 12 }], "R.shoulderRoll": [{ f: 0, v: 8 }],
  "L.hipPitch": [{ f: 0, v: 78 }], "R.hipPitch": [{ f: 0, v: 78 }], rootY: [{ f: 0, v: -1.9 }], chestPitch: [{ f: 0, v: 4 }, { f: 9, v: 16 }], headPitch: [{ f: 0, v: 0 }, { f: 9, v: 8 }] } });
loop("seatLook", 36, { ...hold("L", LAP), ...hold("R", [52, 6, 20, 88]), ...chair(36, 6), headYaw: cycle(36, [[0, 0], [7, 40], [14, 40], [22, -40], [30, -40]]), headPitch: still(36, 8) });
loop("seatUp", 40, { ...hold("L", LAP), ...hold("R", [44, 8, 14, 74]), ...chair(40, -10), headPitch: still(40, -24) });
loop("seatLaugh", 10, { ...armLoop("R", 10, [[0, [40, 16, 50, 84]], [5, [48, 16, 50, 92]]]), ...armLoop("L", 10, [[0, [40, 16, 50, 84]], [5, [48, 16, 50, 92]]]), ...chair(10, -12), chestPitch: cycle(10, [[0, -14], [5, -4]]), headPitch: cycle(10, [[0, -16], [5, -4]]) });
clips.add("peekDown", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 4 }]), ...both("shoulderRoll", [{ f: 0, v: -3 }]), "L.hipPitch": [{ f: 0, v: 18 }], "R.hipPitch": [{ f: 0, v: 18 }], headPitch: [{ f: 0, v: 36 }], headYaw: [{ f: 0, v: 6 }] } });
clips.add("stareCam", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 4 }]), ...both("shoulderRoll", [{ f: 0, v: -3 }]), "L.hipPitch": [{ f: 0, v: 18 }], "R.hipPitch": [{ f: 0, v: 18 }], headPitch: [{ f: 0, v: 2 }], headYaw: [{ f: 0, v: 0 }] } });
clips.add("lookAtHand", { over: true, tracks: { headPitch: [{ f: 0, v: 24 }], headYaw: [{ f: 0, v: -22 }] } });
// reaches in and pinches twice at nothing
clips.add("seatPinch", { tracks: { "L.shoulderPitch": [{ f: 0, v: 26 }], "L.elbow": [{ f: 0, v: 52 }], "L.armTwist": [{ f: 0, v: 34 }], "R.shoulderPitch": [{ f: 0, v: 34 }, { f: 12, v: 66, ease: "easeOutCubic" }, { f: 18, v: 56 }, { f: 23, v: 68 }, { f: 29, v: 58 }, { f: 40, v: 50 }], "R.elbow": [{ f: 0, v: 62 }, { f: 12, v: 12 }, { f: 18, v: 26 }, { f: 23, v: 10 }, { f: 29, v: 28 }, { f: 40, v: 62 }], "R.shoulderRoll": [{ f: 0, v: 8 }],
  "L.hipPitch": [{ f: 0, v: 78 }], "R.hipPitch": [{ f: 0, v: 78 }], rootY: [{ f: 0, v: -1.9 }], chestPitch: [{ f: 0, v: 4 }, { f: 12, v: 16 }, { f: 40, v: 2 }], headPitch: [{ f: 0, v: 0 }, { f: 12, v: 8 }, { f: 34, v: 8 }, { f: 40, v: 20 }] } });

// ---- funny-remix beetle bike: squatting with both feet on a bike seat (knees: detailed model) -------------------------
const squat = (period: number, hip = 94, knee = 126) => ({ "L.hipPitch": still(period, hip), "R.hipPitch": still(period, hip), "L.knee": still(period, knee), "R.knee": still(period, knee) });
const SQUAT = -1.04; // rootY that leaves the soles at the actor's y
const BAR_ARM: Arm = [65, 3, 8, 6];
/** perched and worried: hands on the handlebar */
loop("squatPerch", 30, { ...squat(30), rootY: still(30, SQUAT), ...hold("L", BAR_ARM), ...hold("R", BAR_ARM), chestPitch: still(30, 20), headPitch: still(30, -6) });
/** peeking down and to his left at something on the ground */
loop("squatPeek", 40, { ...squat(40), rootY: still(40, SQUAT), ...hold("L", BAR_ARM), ...hold("R", BAR_ARM), chestPitch: still(40, 21), chestYaw: still(40, 8), headPitch: still(40, 14), headYaw: still(40, 38), headRoll: still(40, -4) });
/** he pulls himself up and away from it, hands drawn to his chest, trembling */
loop("squatRecoil", 12, { ...squat(12, 114, 144), rootY: cycle(12, [[0, -1.3], [2, -1.25], [4, -1.3], [6, -1.25], [8, -1.3], [10, -1.25]]),
  ...hold("L", [30, 22, 40, 112]), ...hold("R", [30, 22, 40, 112]), chestPitch: still(12, 2), headPitch: still(12, 10), headYaw: still(12, 20) });
/** the bike runs away with him: bouncing, both arms thrown up and flailing */
loop("squatRide", 12, { ...squat(12, 102, 132), rootY: cycle(12, [[0, -1.14], [3, -0.94], [6, -1.16], [9, -1.02]]),
  ...armLoop("L", 12, [[0, [150, 46, 0, 26]], [6, [118, 70, 0, 60]]]), ...armLoop("R", 12, [[0, [118, 70, 0, 60]], [6, [150, 46, 0, 26]]]),
  chestPitch: cycle(12, [[0, -6], [6, 0]]), headPitch: still(12, -6), headRoll: cycle(12, [[0, -6], [6, 6]]) });
/** sitting back in a low lawn chair, feet on the ground, a glass in the right hand (actor y = the seat top, 0.9) */
loop("lawnSit", 90, { "L.hipPitch": still(90, 88), "R.hipPitch": still(90, 88), "L.knee": still(90, 82), "R.knee": still(90, 82), rootY: still(90, -1.75), chestPitch: still(90, -9), ...hold("L", [30, 6, 16, 44]), ...hold("R", [28, 5, 34, 70]) });
/** the glass comes down as she sees what goes by */
clips.add("lawnLower", { tracks: { "R.shoulderPitch": [{ f: 0, v: 26 }, { f: 12, v: 6, ease: "easeInOutSine" }], "R.shoulderRoll": [{ f: 0, v: 14 }, { f: 12, v: 16 }], "R.armTwist": [{ f: 0, v: 30 }, { f: 12, v: 0 }], "R.elbow": [{ f: 0, v: 68 }, { f: 12, v: 30, ease: "easeInOutSine" }], headPitch: [{ f: 0, v: 0 }, { f: 8, v: -8 }] } });
/** the same, turning her head to follow it from one side to the other */
clips.add("lawnWatch", { tracks: { "R.shoulderPitch": [{ f: 0, v: 26 }, { f: 10, v: 26 }, { f: 22, v: 6, ease: "easeInOutSine" }], "R.elbow": [{ f: 0, v: 68 }, { f: 10, v: 68 }, { f: 22, v: 30, ease: "easeInOutSine" }], headYaw: [{ f: 0, v: 0 }, { f: 7, v: 40, ease: "easeInOutSine" }, { f: 11, v: 30 }, { f: 24, v: -42, ease: "easeInOutSine" }], headPitch: [{ f: 0, v: 0 }, { f: 16, v: -6 }] } });

// ---- funny-remix ball sky: keepy-ups, the big kick, covering the head, the volley, and a calm neighbour in her chair
{
  type P = Record<string, number>;
  // every clip writes the legs, the lean and the height, so nothing of the pose before it stays behind
  const ZERO: P = { "L.hipPitch": 0, "R.hipPitch": 0, "L.knee": 0, "R.knee": 0, torsoPitch: 0, rootY: 0, headPitch: 0, headYaw: 0, chestPitch: 0, chestYaw: 0,
    "L.shoulderPitch": 0, "R.shoulderPitch": 0, "L.shoulderRoll": 6, "R.shoulderRoll": 6, "L.elbow": 8, "R.elbow": 8, "L.armTwist": 0, "R.armTwist": 0 };
  const arms = (pitch: number, roll: number, elbow: number, twist = 0): P => ({ "L.shoulderPitch": pitch, "R.shoulderPitch": pitch, "L.shoulderRoll": roll, "R.shoulderRoll": roll, "L.elbow": elbow, "R.elbow": elbow, "L.armTwist": twist, "R.armTwist": twist });
  const seq = (poses: [number, P, string?][]): Record<string, Key[]> => Object.fromEntries(Object.keys(ZERO).map((k) => [k, poses.map(([f, p, ease]) => ({ f, v: p[k] ?? ZERO[k], ...(ease ? { ease } : {}) }))]));
  const down: P = { ...arms(10, 34, 40), headPitch: 15, chestPitch: 6 };
  const tapR: P = { ...down, "R.hipPitch": 46, "R.knee": 44, "L.knee": 8, rootY: -0.04 }, tapL: P = { ...down, "L.hipPitch": 40, "L.knee": 46, "R.knee": 8, rootY: -0.04 };
  clips.add("keepUps", { loop: true, period: 24, tracks: seq([[0, down], [6, tapR, "sine"], [12, down, "sine"], [18, tapL, "sine"], [24, down, "sine"]]) });
  // contact on frame 10
  clips.add("skyKick", { tracks: seq([[0, down], [6, { ...arms(6, 48, 36), "R.hipPitch": -30, "R.knee": 62, torsoPitch: 8, headPitch: 28 }, "sine"],
    [10, { ...arms(14, 62, 30), "R.hipPitch": 58, "R.knee": 14, torsoPitch: -8, headPitch: 14 }, "snap"],
    [15, { ...arms(18, 66, 30), "R.hipPitch": 92, torsoPitch: -13, headPitch: -18 }, "easeOutCubic"],
    [28, { ...arms(8, 30, 24), "R.hipPitch": 12, "R.knee": 10, headPitch: -30, chestPitch: -6 }, "sine"]]) });
  clips.add("watchUp", { tracks: seq([[0, { ...arms(4, 12, 16), headPitch: -34, chestPitch: -9 }]]) });
  const cover: P = { ...arms(158, 46, 100, 40), chestPitch: 14, headPitch: 6, "L.hipPitch": 30, "R.hipPitch": 24, "L.knee": 44, "R.knee": 40, rootY: -0.26 };
  clips.add("coverHead", { tracks: seq([[0, { ...arms(4, 12, 16), headPitch: -34 }], [6, cover, "backOut"]]) });
  clips.add("fedUp", { tracks: seq([[0, { ...arms(-10, 22, 38), torsoPitch: 9, headPitch: 12, "L.hipPitch": 10, "R.hipPitch": -10 }]]) });
  // wind up, hold, strike on frame 20, follow through
  const wind: P = { ...arms(0, 78, 18), "L.shoulderPitch": 46, "R.shoulderPitch": -34, "R.hipPitch": -50, "R.knee": 100, "L.knee": 16, torsoPitch: 12, headPitch: 22, chestYaw: -16, rootY: -0.1 };
  clips.add("skyVolley", { tracks: seq([[0, { ...arms(-10, 22, 38), headPitch: 12 }], [9, wind, "sine"], [16, { ...wind, "R.hipPitch": -56, "R.knee": 110 }, "sine"],
    [20, { ...arms(10, 70, 16), "L.shoulderPitch": -20, "R.shoulderPitch": 50, "R.hipPitch": 66, "R.knee": 8, torsoPitch: -10, headPitch: 6, chestYaw: 10 }, "easeInCubic"],
    [25, { ...arms(24, 82, 12), "L.shoulderPitch": -30, "R.shoulderPitch": 80, "R.hipPitch": 122, torsoPitch: -13, chestPitch: -12, headPitch: -18, chestYaw: 18, rootY: 0.18 }, "easeOutCubic"],
    [44, { ...arms(18, 72, 14), "R.hipPitch": 112, torsoPitch: -11, chestPitch: -10, headPitch: -26, chestYaw: 14, rootY: 0.05 }, "sine"]]) });
  clips.add("proudUp", { tracks: seq([[0, { ...arms(-8, 40, 96, 72), headPitch: -36, chestPitch: -8, "L.hipPitch": 6, "R.hipPitch": -6 }]]) });
  clips.add("frozen", { tracks: seq([[0, { ...arms(6, 14, 22), headPitch: 2 }]]) });
  // Nana: seated, a cup in the right hand
  const sit: P = { "L.hipPitch": 88, "R.hipPitch": 88, "L.knee": 86, "R.knee": 86, "L.shoulderPitch": 20, "L.shoulderRoll": 12, "L.elbow": 52, "R.shoulderPitch": 34, "R.shoulderRoll": 4, "R.elbow": 80, "R.armTwist": 28, headPitch: 6 };
  const sip: P = { ...sit, "R.shoulderPitch": 62, "R.elbow": 112, "R.armTwist": 40, headPitch: 2 };
  clips.add("chairTea", { tracks: seq([[0, sit]]) });
  clips.add("chairSip", { tracks: seq([[0, sit], [12, sip, "sine"], [34, sip], [46, sit, "sine"]]) });
  clips.add("chairBall", { tracks: seq([[0, { ...sit, "L.shoulderPitch": 30, "L.shoulderRoll": -8, "L.elbow": 66, "L.armTwist": 76, headPitch: 4 }]]) });
}

// funny-remix field fails: running with the stick held over the shoulders, planting it, hanging and hugging the
// treetop, the long jump, and sitting dazed against the trunk
const runLegs = { "L.hipPitch": [{ f: 0, v: 50 }, { f: 7, v: -40, ease: "sine" }, { f: 14, v: 50, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -40 }, { f: 7, v: 50, ease: "sine" }, { f: 14, v: -40, ease: "sine" }] };
clips.add("vaultRun", { loop: true, period: 14, tracks: { ...both("shoulderPitch", [{ f: 0, v: 122 }]), ...both("shoulderRoll", [{ f: 0, v: 44 }]), ...both("elbow", [{ f: 0, v: 62 }]), torsoPitch: [{ f: 0, v: 8 }], headPitch: [{ f: 0, v: -6 }], ...runLegs, rootY: [{ f: 0, v: 0 }, { f: 3.5, v: 0.22, ease: "sine" }, { f: 7, v: 0, ease: "sine" }, { f: 10.5, v: 0.22, ease: "sine" }, { f: 14, v: 0, ease: "sine" }] } });
clips.add("vaultPlant", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 160 }]), ...both("shoulderRoll", [{ f: 0, v: -6 }]), ...both("elbow", [{ f: 0, v: 14 }]), torsoPitch: [{ f: 0, v: 12 }], headPitch: [{ f: 0, v: -10 }], "L.hipPitch": [{ f: 0, v: 36 }], "R.hipPitch": [{ f: 0, v: -30 }] } });
clips.add("treeHang", { loop: true, period: 16, tracks: { ...both("shoulderPitch", [{ f: 0, v: 172 }]), ...both("shoulderRoll", [{ f: 0, v: 10 }]), ...both("elbow", [{ f: 0, v: 8 }]), headPitch: [{ f: 0, v: 14 }],
  "L.hipPitch": [{ f: 0, v: 44 }, { f: 8, v: -26, ease: "sine" }, { f: 16, v: 44, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -26 }, { f: 8, v: 44, ease: "sine" }, { f: 16, v: -26, ease: "sine" }] } });
const hug = { ...both("shoulderPitch", [{ f: 0, v: 84 }]), ...both("shoulderRoll", [{ f: 0, v: -16 }]), ...both("armTwist", [{ f: 0, v: 62 }]), ...both("elbow", [{ f: 0, v: 66 }]), "L.hipPitch": [{ f: 0, v: 62 }], "R.hipPitch": [{ f: 0, v: 50 }] };
clips.add("treeHug", { tracks: { ...hug, headPitch: [{ f: 0, v: 0 }] } });
clips.add("treeHugDown", { tracks: { ...hug, headPitch: [{ f: 0, v: 30 }], headYaw: [{ f: 0, v: 30 }] } });
clips.add("longJump", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 112 }]), ...both("shoulderRoll", [{ f: 0, v: 58 }]), ...both("elbow", [{ f: 0, v: 20 }]), "L.hipPitch": [{ f: 0, v: 70 }], "R.hipPitch": [{ f: 0, v: -16 }], torsoPitch: [{ f: 0, v: 8 }] } });
clips.add("dazedSit", { tracks: { ...both("hipPitch", [{ f: 0, v: 90 }]), rootY: [{ f: 0, v: -1.9 }], ...both("shoulderPitch", [{ f: 0, v: 14 }]), ...both("shoulderRoll", [{ f: 0, v: 18 }]), ...both("elbow", [{ f: 0, v: 24 }]), chestPitch: [{ f: 0, v: -6 }] } });
clips.add("dazedSitAway", { tracks: { ...both("hipPitch", [{ f: 0, v: 90 }]), rootY: [{ f: 0, v: -1.9 }], ...both("shoulderPitch", [{ f: 0, v: 14 }]), ...both("shoulderRoll", [{ f: 0, v: 18 }]), ...both("elbow", [{ f: 0, v: 24 }]), chestPitch: [{ f: 0, v: -6 }], headYaw: [{ f: 0, v: 46 }], headPitch: [{ f: 0, v: 10 }] } });

// ---- funny-remix milk bag: a kid at a snack bar table (actor y = the chair seat), and the milk captain --------------
const kid = (period: number, chest = 2) => ({ "L.hipPitch": still(period, 82), "R.hipPitch": still(period, 82), "L.knee": still(period, 80), "R.knee": still(period, 80), rootY: still(period, -1.9), chestPitch: still(period, chest) });
const REST_ARM: Arm = [46, 6, 24, 60];
loop("tableSit", 60, { ...hold("L", REST_ARM), ...hold("R", REST_ARM), ...kid(60), headRoll: cycle(60, [[0, -2], [30, 2]]), headPitch: cycle(60, [[0, 3], [30, 6]]) });
loop("tableShock", 40, { ...hold("L", [58, 40, 20, 92]), ...hold("R", [58, 40, 20, 92]), ...kid(40, -8), headPitch: still(40, -4) });
loop("tableYum", 24, { ...hold("L", REST_ARM), ...hold("R", REST_ARM), ...kid(24, -3), headRoll: cycle(24, [[0, -7], [12, 7]]), headPitch: cycle(24, [[0, -3], [12, 2]]) });
// both hands at the mouth, holding the toy trumpet, sitting on the table top
loop("trumpetSit", 16, { ...both("shoulderPitch", [{ f: 0, v: 74 }]), ...both("shoulderRoll", [{ f: 0, v: -14 }]), ...both("armTwist", [{ f: 0, v: 62 }]), ...both("elbow", [{ f: 0, v: 92 }]),
  ...kid(16, -12), headPitch: cycle(16, [[0, -12], [8, -6]]), chestRoll: cycle(16, [[0, -4], [8, 4]]) });
// a cookie dunked and bitten: the right hand goes down, then up to the mouth
clips.add("cookieDunk", { tracks: { "L.shoulderPitch": [{ f: 0, v: 46 }], "L.elbow": [{ f: 0, v: 60 }], "L.armTwist": [{ f: 0, v: 24 }],
  "R.shoulderPitch": [{ f: 0, v: 62 }, { f: 10, v: 40, ease: "smooth" }, { f: 20, v: 72, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: -16 }], "R.armTwist": [{ f: 0, v: 48 }], "R.elbow": [{ f: 0, v: 70 }, { f: 10, v: 40, ease: "smooth" }, { f: 20, v: 104, ease: "smooth" }],
  "L.hipPitch": [{ f: 0, v: 82 }], "R.hipPitch": [{ f: 0, v: 82 }], "L.knee": [{ f: 0, v: 80 }], "R.knee": [{ f: 0, v: 80 }], rootY: [{ f: 0, v: -1.9 }] } });
// Josh squeezing with both hands in front of the chest, and hanging on to the jet
loop("squeezeBag", 8, { ...armLoop("L", 8, [[0, [36, 6, 30, 66]], [4, [36, -9, 30, 72]]]), ...armLoop("R", 8, [[0, [36, 6, 30, 66]], [4, [36, -9, 30, 72]]]), torsoPitch: cycle(8, [[0, 3], [4, 7]]), headPitch: still(8, -2) });
loop("hangOn", 14, { ...both("shoulderPitch", [{ f: 0, v: 158 }]), ...both("shoulderRoll", [{ f: 0, v: -6 }]), ...both("elbow", [{ f: 0, v: 14 }]),
  "L.hipPitch": cycle(14, [[0, 40], [7, -30]]), "R.hipPitch": cycle(14, [[0, -30], [7, 40]]), headPitch: still(14, -16) });
// sipping in a chair that floats (actor y = the seat top)
loop("floatSip", 46, { ...armLoop("L", 46, [[0, [30, 8, 12, 60]]]), ...armLoop("R", 46, [[0, [34, 4, 28, 80]], [12, [62, 4, 40, 112]], [30, [62, 4, 40, 112]]]), ...kid(46, -6), headPitch: cycle(46, [[0, 4], [12, -3], [30, -3]]) });
// caught on a branch by the back of the jersey: standing, looking over the shoulder, and dangling with limbs going
clips.add("snagStand", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 8 }]), ...both("shoulderRoll", [{ f: 0, v: 14 }]), ...both("elbow", [{ f: 0, v: 18 }]) } });
clips.add("snagLook", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 6 }]), ...both("shoulderRoll", [{ f: 0, v: 18 }]), ...both("elbow", [{ f: 0, v: 26 }]), headYaw: [{ f: 0, v: 8 }, { f: 7, v: 82, ease: "easeOutCubic" }], headPitch: [{ f: 0, v: -6 }] } });
clips.add("dangle", { loop: true, period: 16, tracks: { "L.shoulderPitch": [{ f: 0, v: 40 }, { f: 8, v: -6, ease: "sine" }, { f: 16, v: 40, ease: "sine" }], "R.shoulderPitch": [{ f: 0, v: -6 }, { f: 8, v: 40, ease: "sine" }, { f: 16, v: -6, ease: "sine" }],
  ...both("shoulderRoll", [{ f: 0, v: 56 }]), ...both("elbow", [{ f: 0, v: 34 }]), "L.hipPitch": [{ f: 0, v: 34 }, { f: 8, v: -20, ease: "sine" }, { f: 16, v: 34, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -20 }, { f: 8, v: 34, ease: "sine" }, { f: 16, v: -20, ease: "sine" }], headPitch: [{ f: 0, v: 8 }] } });

/* funny-milk-bag v2: one-shot arm moves with named poses [pitch, roll, twist, elbow] at chosen frames */
const POSE_KEYS = ["shoulderPitch", "shoulderRoll", "armTwist", "elbow"] as const;
const armPoses = (poses: [number, number[]][], sides: ("L" | "R")[] = ["L", "R"]) =>
  Object.fromEntries(sides.flatMap((s) => POSE_KEYS.map((n, i) => [`${s}.${n}`, poses.map(([f, a]) => ({ f, v: a[i], ease: "smooth" as const }))])));
const sitting = { "L.hipPitch": [{ f: 0, v: 82 }], "R.hipPitch": [{ f: 0, v: 82 }], "L.knee": [{ f: 0, v: 80 }], "R.knee": [{ f: 0, v: 80 }], rootY: [{ f: 0, v: -1.9 }] };
const OPEN = [36, 6, 30, 66], PRESS = [38, -11, 30, 76];
// Josh: holds still while he talks, then two clear presses (peaks on frames 52 and 68)
clips.add("bagPress", { tracks: { ...armPoses([[10, OPEN], [54, OPEN], [62, PRESS], [70, OPEN], [78, PRESS], [86, OPEN], [93, PRESS]]),
  torsoPitch: [{ f: 10, v: 3 }, { f: 54, v: 1 }, { f: 62, v: 9, ease: "smooth" }, { f: 70, v: 2, ease: "smooth" }, { f: 78, v: 10, ease: "smooth" }, { f: 93, v: 6, ease: "smooth" }] } });
// Brian with the big cookie: look at it, dunk, lift, bite, lower it and grin
const HOLD = [56, -8, 32, 72], DOWN = [34, -8, 24, 22], BITE = [74, -14, 46, 100], LOW = [38, -6, 30, 62];
clips.add("cookieEat", { tracks: { ...armPoses([[10, HOLD], [22, HOLD], [36, DOWN], [46, DOWN], [57, HOLD], [67, BITE], [74, BITE], [88, LOW]]), ...sitting,
  torsoPitch: [{ f: 10, v: 0 }, { f: 22, v: 0 }, { f: 36, v: 20, ease: "smooth" }, { f: 46, v: 20 }, { f: 60, v: 0, ease: "smooth" }],
  headPitch: [{ f: 10, v: 8 }, { f: 36, v: 20, ease: "smooth" }, { f: 46, v: 20 }, { f: 62, v: -4, ease: "smooth" }, { f: 70, v: 6, ease: "smooth" }, { f: 86, v: -3, ease: "smooth" }],
  headRoll: [{ f: 10, v: 0 }, { f: 72, v: 0 }, { f: 80, v: -6, ease: "smooth" }, { f: 88, v: 6, ease: "smooth" }, { f: 98, v: 0, ease: "smooth" }] } });
// reaching for something handed over (starts from the table rest pose)
clips.add("takeCookie", { tracks: { ...armPoses([[0, [46, 6, 24, 60]], [14, [84, 0, 12, 16]]]), ...sitting, torsoPitch: [{ f: 0, v: 0 }, { f: 14, v: 3, ease: "smooth" }] } });
// Nana in her floating chair, holding the cookie out
clips.add("floatOffer", { tracks: { ...armPoses([[0, [80, 2, 10, 18]]], ["R"]), ...armPoses([[0, [30, 8, 12, 60]]], ["L"]), ...sitting } });

// ---- aura zero: slipping on a banana peel, sitting on the floor, being helped up, the thrown tray
// feet shoot forward, arms windmill, and down onto the seat of the pants
clips.add("slipFall", { tracks: {
  "L.hipPitch": [{ f: 0, v: 40 }, { f: 5, v: 108, ease: "backOut" }, { f: 10, v: 118 }, { f: 14, v: 90 }],
  "R.hipPitch": [{ f: 0, v: -30 }, { f: 6, v: 86, ease: "backOut" }, { f: 10, v: 100 }, { f: 14, v: 90 }],
  rootY: [{ f: 0, v: 0 }, { f: 7, v: 1.3, ease: "easeOutQuad" }, { f: 14, v: SIT, ease: "easeInQuad" }, { f: 17, v: SIT + 0.45, ease: "easeOutQuad" }, { f: 20, v: SIT, ease: "easeInQuad" }],
  ...both("shoulderPitch", [{ f: 0, v: 40 }, { f: 5, v: 165, ease: "backOut" }, { f: 11, v: 150 }, { f: 17, v: -22 }]),
  ...both("shoulderRoll", [{ f: 0, v: 20 }, { f: 5, v: 66 }, { f: 11, v: 50 }, { f: 17, v: 20 }]),
  ...both("elbow", [{ f: 0, v: 20 }, { f: 17, v: 8 }]),
  chestPitch: [{ f: 0, v: 0 }, { f: 7, v: -20 }, { f: 14, v: -16 }, { f: 20, v: -8 }],
  headPitch: [{ f: 0, v: 0 }, { f: 7, v: -18 }, { f: 14, v: 14 }, { f: 22, v: -8 }],
} });
const FLOOR = { ...both("hipPitch", [{ f: 0, v: 90 }]), rootY: [{ f: 0, v: SIT }], chestPitch: [{ f: 0, v: -8 }], headPitch: [{ f: 0, v: -12 }] };
// on the floor, leaning back on his hands, looking up
clips.add("sitFloor", { tracks: { ...FLOOR, ...both("shoulderPitch", [{ f: 0, v: -22 }]), ...both("shoulderRoll", [{ f: 0, v: 20 }]), ...both("elbow", [{ f: 0, v: 8 }]) } });
// the left hand comes up to take the offered one
clips.add("sitReach", { tracks: { ...FLOOR, "R.shoulderPitch": [{ f: 0, v: -22 }], "R.shoulderRoll": [{ f: 0, v: 20 }], "R.elbow": [{ f: 0, v: 8 }],
  "L.shoulderPitch": [{ f: 0, v: -22 }, { f: 9, v: 116, ease: "backOut" }], "L.shoulderRoll": [{ f: 0, v: 20 }, { f: 9, v: 2 }], "L.elbow": [{ f: 0, v: 8 }] } });
// pulled to his feet by the left hand
clips.add("getUp", { tracks: {
  ...both("hipPitch", [{ f: 0, v: 90 }, { f: 13, v: 0, ease: "easeInOutSine" }]), rootY: [{ f: 0, v: SIT }, { f: 13, v: 0, ease: "easeInOutSine" }],
  "R.shoulderPitch": [{ f: 0, v: -22 }, { f: 13, v: 4 }], "R.shoulderRoll": [{ f: 0, v: 20 }, { f: 13, v: 8 }], "R.elbow": [{ f: 0, v: 8 }],
  "L.shoulderPitch": [{ f: 0, v: 116 }, { f: 13, v: 72, ease: "easeInOutSine" }], "L.shoulderRoll": [{ f: 0, v: 2 }], "L.elbow": [{ f: 0, v: 8 }, { f: 13, v: 20 }],
  torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: 14 }, { f: 13, v: 0 }], chestPitch: [{ f: 0, v: -8 }, { f: 13, v: 0 }], headPitch: [{ f: 0, v: -12 }, { f: 13, v: 0 }],
} });
// bending down with the right hand out, then pulling the other one up
clips.add("helpDown", { tracks: { torsoPitch: [{ f: 0, v: 0 }, { f: 10, v: 24, ease: "smooth" }], "R.shoulderPitch": [{ f: 0, v: 10 }, { f: 10, v: 66, ease: "backOut" }], "R.elbow": [{ f: 0, v: 20 }, { f: 10, v: 4 }], "R.shoulderRoll": [{ f: 0, v: 2 }], headPitch: [{ f: 0, v: 0 }, { f: 10, v: -12 }], headYaw: [{ f: 0, v: 0 }, { f: 10, v: -16 }] } });
clips.add("pullUp", { tracks: { torsoPitch: [{ f: 0, v: 24 }, { f: 13, v: -5, ease: "easeInOutSine" }], "R.shoulderPitch": [{ f: 0, v: 66 }, { f: 13, v: 74 }], "R.elbow": [{ f: 0, v: 4 }, { f: 13, v: 22 }], "R.shoulderRoll": [{ f: 0, v: 2 }], headPitch: [{ f: 0, v: -12 }, { f: 13, v: 0 }], headYaw: [{ f: 0, v: -16 }, { f: 13, v: -8 }] } });
// standing, still holding hands
clips.add("handRight", { tracks: { "R.shoulderPitch": [{ f: 0, v: 74 }], "R.elbow": [{ f: 0, v: 22 }], "R.shoulderRoll": [{ f: 0, v: 2 }] } });
clips.add("handLeft", { tracks: { "L.shoulderPitch": [{ f: 0, v: 72 }], "L.elbow": [{ f: 0, v: 20 }], "L.shoulderRoll": [{ f: 0, v: 2 }] } });
// the tray held in both hands, then flung
// grandma soup: both hands closed on the sides of a pot, and cupped under a bowl
clips.add("holdPot", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 54 }]), ...both("shoulderRoll", [{ f: 0, v: -9 }]), ...both("armTwist", [{ f: 0, v: 14 }]), ...both("elbow", [{ f: 0, v: 44 }]) } });
// cookie trade: both fists close together, low on the chest, so a small thing sits between them
clips.add("holdSmall", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 34 }]), ...both("shoulderRoll", [{ f: 0, v: -20 }]), ...both("armTwist", [{ f: 0, v: 62 }]), ...both("elbow", [{ f: 0, v: 64 }]) } });
clips.add("holdBars", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 41 }]), ...both("elbow", [{ f: 0, v: 4 }]), ...both("shoulderRoll", [{ f: 0, v: 3 }]) } });
clips.add("holdBowl", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 44 }]), ...both("shoulderRoll", [{ f: 0, v: -12 }]), ...both("armTwist", [{ f: 0, v: 40 }]), ...both("elbow", [{ f: 0, v: 62 }]) } });
clips.add("holdTray", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 52 }]), ...both("elbow", [{ f: 0, v: 46 }]), ...both("shoulderRoll", [{ f: 0, v: 2 }]) } });
clips.add("throwTray", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 52 }, { f: 3, v: 26 }, { f: 7, v: 124, ease: "snap" }]), ...both("elbow", [{ f: 0, v: 46 }, { f: 3, v: 84 }, { f: 7, v: 6 }]), ...both("shoulderRoll", [{ f: 0, v: 2 }]), torsoPitch: [{ f: 0, v: 0 }, { f: 3, v: -8 }, { f: 7, v: 16 }, { f: 14, v: 4 }] } });

// teste-neon: bouncy knee-bent clips
import { NEON_CLIPS } from "./neonClips";
for (const [k, v] of Object.entries(NEON_CLIPS)) clips.add(k, v);

// ---- funny-stuck-ball: athletic night-court animations (anticipation, knee bend, follow-through)
// Run-up crouch -> explosive leap reaching for rim -> land & slump
clips.add("jumpReach", {
  tracks: {
    rootY: [{ f: 0, v: 0 }, { f: 7, v: -0.52, ease: "easeOutQuad" }, { f: 19, v: 3.1, ease: "easeOutQuad" }, { f: 31, v: 0, ease: "easeInQuad" }, { f: 35, v: -0.25, ease: "easeOutQuad" }, { f: 42, v: 0, ease: "smooth" }],
    ...both("knee", [{ f: 0, v: 8 }, { f: 7, v: 64, ease: "easeOutQuad" }, { f: 14, v: 4, ease: "snap" }, { f: 24, v: 22 }, { f: 35, v: 42, ease: "easeOutQuad" }, { f: 42, v: 6, ease: "smooth" }]),
    "L.hipPitch": [{ f: 0, v: 10 }, { f: 7, v: 42 }, { f: 19, v: -24, ease: "smooth" }, { f: 35, v: 26 }, { f: 42, v: 0 }],
    "R.hipPitch": [{ f: 0, v: -10 }, { f: 7, v: 36 }, { f: 19, v: 34, ease: "smooth" }, { f: 35, v: 22 }, { f: 42, v: 0 }],
    torsoPitch: [{ f: 0, v: 6 }, { f: 7, v: 24, ease: "smooth" }, { f: 18, v: -8, ease: "snap" }, { f: 35, v: 18 }, { f: 42, v: 8 }],
    headPitch: [{ f: 0, v: -22 }, { f: 7, v: -28 }, { f: 19, v: -36 }, { f: 35, v: -8 }, { f: 42, v: -20 }],
    "R.shoulderPitch": [{ f: 0, v: -18 }, { f: 7, v: -46, ease: "smooth" }, { f: 17, v: 176, ease: "backOut" }, { f: 24, v: 174 }, { f: 35, v: 24, ease: "smooth" }, { f: 42, v: 6 }],
    "R.shoulderRoll": [{ f: 0, v: 12 }, { f: 17, v: 8 }, { f: 35, v: 16 }],
    "R.elbow": [{ f: 0, v: 26 }, { f: 7, v: 42 }, { f: 17, v: 4, ease: "snap" }, { f: 35, v: 36 }],
    "L.shoulderPitch": [{ f: 0, v: 12 }, { f: 7, v: -38 }, { f: 17, v: 125, ease: "backOut" }, { f: 35, v: 18 }],
    "L.shoulderRoll": [{ f: 0, v: 14 }, { f: 17, v: 34 }, { f: 35, v: 14 }],
    "L.elbow": [{ f: 0, v: 28 }, { f: 17, v: 45 }, { f: 35, v: 30 }],
  },
});

// Heroic anime slipper flick off right foot -> smooth mid-air catch in right hand -> confident wind-up!
// Starts at f=0 standing smug, kicks at f=16..26, catches at f=38, winds up at f=48..64
clips.add("slipperKick", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 14, v: 4 }, { f: 22, v: -14, ease: "snap" }, { f: 34, v: 2, ease: "smooth" }, { f: 48, v: -8, ease: "smooth" }, { f: 62, v: -14, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 0 }, { f: 22, v: -12 }, { f: 38, v: 6 }, { f: 62, v: -34, ease: "smooth" }],
    headPitch: [{ f: 0, v: -10 }, { f: 18, v: 14, ease: "smooth" }, { f: 28, v: -26, ease: "snap" }, { f: 40, v: -8, ease: "smooth" }, { f: 62, v: -18 }],
    headYaw: [{ f: 0, v: 0 }, { f: 62, v: 28, ease: "smooth" }],
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 14, v: -18, ease: "smooth" }, { f: 22, v: 96, ease: "backOut" }, { f: 30, v: 24, ease: "smooth" }, { f: 38, v: 0, ease: "smooth" }, { f: 62, v: -20 }],
    "R.knee": [{ f: 0, v: 4 }, { f: 14, v: 38 }, { f: 22, v: 10, ease: "snap" }, { f: 34, v: 12 }, { f: 62, v: 16 }],
    "L.knee": [{ f: 0, v: 4 }, { f: 22, v: 14 }, { f: 38, v: 6 }, { f: 62, v: 18 }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 62, v: 22, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 6 }, { f: 20, v: -16 }, { f: 34, v: 98, ease: "backOut" }, { f: 42, v: 86, ease: "smooth" }, { f: 54, v: 138, ease: "smooth" }, { f: 64, v: 148, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 8 }, { f: 20, v: 24 }, { f: 36, v: 14 }, { f: 54, v: 42, ease: "smooth" }, { f: 64, v: 48 }],
    "R.elbow": [{ f: 0, v: 16 }, { f: 34, v: 44, ease: "smooth" }, { f: 42, v: 58 }, { f: 54, v: 86, ease: "smooth" }, { f: 64, v: 92 }],
    "L.shoulderPitch": [{ f: 0, v: 6 }, { f: 22, v: 26 }, { f: 42, v: 18 }, { f: 62, v: 92, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 8 }, { f: 22, v: 38 }, { f: 62, v: 18 }],
    "L.elbow": [{ f: 0, v: 16 }, { f: 22, v: 24 }, { f: 62, v: 14 }],
  },
});

// Explosive overhand pitch throw (matches end of slipperKick -> release at f=8 -> follow-through)
clips.add("pitchThrow", {
  tracks: {
    torsoPitch: [{ f: 0, v: -14 }, { f: 8, v: 24, ease: "snap" }, { f: 16, v: 14, ease: "settle" }],
    chestYaw: [{ f: 0, v: -34 }, { f: 8, v: 30, ease: "snap" }, { f: 16, v: 16, ease: "settle" }],
    headYaw: [{ f: 0, v: 28 }, { f: 8, v: -20, ease: "snap" }, { f: 16, v: -12 }],
    headPitch: [{ f: 0, v: -18 }, { f: 8, v: -16 }, { f: 16, v: -22 }],
    "R.shoulderPitch": [{ f: 0, v: 148 }, { f: 4, v: 162, ease: "easeOutQuad" }, { f: 8, v: 56, ease: "snap" }, { f: 16, v: 36, ease: "settle" }],
    "R.shoulderRoll": [{ f: 0, v: 48 }, { f: 8, v: -12, ease: "snap" }, { f: 16, v: 6 }],
    "R.elbow": [{ f: 0, v: 92 }, { f: 8, v: 10, ease: "snap" }, { f: 16, v: 24 }],
    "L.shoulderPitch": [{ f: 0, v: 92 }, { f: 8, v: -28, ease: "snap" }, { f: 16, v: -14 }],
    "L.shoulderRoll": [{ f: 0, v: 18 }, { f: 8, v: 36 }],
    "L.hipPitch": [{ f: 0, v: 22 }, { f: 8, v: 34, ease: "snap" }],
    "R.hipPitch": [{ f: 0, v: -20 }, { f: 8, v: -24 }],
    "L.knee": [{ f: 0, v: 18 }, { f: 8, v: 28 }],
  },
});

// Getting smacked dead in the face by a flying slide: recoil snap + hands fly to face + woozy stagger!
clips.add("faceSmack", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 4, v: -26, ease: "snap" }, { f: 14, v: -14, ease: "smooth" }, { f: 28, v: 6, ease: "smooth" }],
    headPitch: [{ f: 0, v: -14 }, { f: 3, v: -44, ease: "snap" }, { f: 12, v: -24, ease: "smooth" }, { f: 26, v: 12, ease: "smooth" }],
    headRoll: [{ f: 0, v: 0 }, { f: 4, v: 18, ease: "snap" }, { f: 16, v: -10, ease: "smooth" }, { f: 28, v: 8, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: -8 }, { f: 4, v: 105, ease: "backOut" }, { f: 16, v: 88, ease: "smooth" }, { f: 28, v: 48, ease: "smooth" }]),
    ...both("shoulderRoll", [{ f: 0, v: 32 }, { f: 4, v: 24, ease: "snap" }, { f: 16, v: 12 }, { f: 28, v: 28 }]),
    ...both("armTwist", [{ f: 0, v: 38 }, { f: 4, v: 66, ease: "snap" }, { f: 28, v: 24 }]),
    ...both("elbow", [{ f: 0, v: 84 }, { f: 4, v: 112, ease: "snap" }, { f: 16, v: 106 }, { f: 28, v: 60 }]),
    ...both("knee", [{ f: 0, v: 4 }, { f: 6, v: 22 }, { f: 18, v: 14 }]),
  },
});

// Two-handed heavy overhead heave (for hurling gym bag, park bench, and Kyle!)
clips.add("heaveUp", {
  tracks: {
    rootY: [{ f: 0, v: -0.35 }, { f: 7, v: -0.45 }, { f: 13, v: 0.12, ease: "snap" }, { f: 20, v: 0, ease: "settle" }],
    ...both("knee", [{ f: 0, v: 44 }, { f: 7, v: 52 }, { f: 13, v: 6, ease: "snap" }, { f: 20, v: 10 }]),
    torsoPitch: [{ f: 0, v: 26 }, { f: 7, v: 16 }, { f: 13, v: -14, ease: "snap" }, { f: 20, v: -4, ease: "settle" }],
    headPitch: [{ f: 0, v: -14 }, { f: 13, v: -32, ease: "snap" }, { f: 20, v: -26 }],
    ...both("shoulderPitch", [{ f: 0, v: 48 }, { f: 7, v: 86, ease: "smooth" }, { f: 13, v: 168, ease: "backOut" }, { f: 20, v: 146, ease: "settle" }]),
    ...both("shoulderRoll", [{ f: 0, v: 16 }, { f: 13, v: 24 }]),
    ...both("elbow", [{ f: 0, v: 58 }, { f: 7, v: 42 }, { f: 13, v: 10, ease: "snap" }, { f: 20, v: 22 }]),
  },
});

// Kyle wedged UPSIDE-DOWN in the rim pile: frantic kicking legs & flailing arms!
loop("rimFlail", 14, {
  "L.hipPitch": cycle(14, [[0, 36], [7, -38]]),
  "R.hipPitch": cycle(14, [[0, -38], [7, 36]]),
  "L.knee": cycle(14, [[0, 56], [7, 14]]),
  "R.knee": cycle(14, [[0, 14], [7, 56]]),
  "L.shoulderPitch": cycle(14, [[0, 140], [7, 88]]),
  "R.shoulderPitch": cycle(14, [[0, 88], [7, 140]]),
  "L.shoulderRoll": cycle(14, [[0, 52], [7, 22]]),
  "R.shoulderRoll": cycle(14, [[0, 22], [7, 52]]),
  "L.elbow": cycle(14, [[0, 48], [7, 16]]),
  "R.elbow": cycle(14, [[0, 16], [7, 48]]),
  headPitch: cycle(14, [[0, -18], [7, 14]]),
  headRoll: cycle(14, [[0, -14], [7, 14]]),
});

// Dizzy swaying idle (Kyle after getting smacked in S5)
loop("dizzySway", 28, {
  torsoPitch: cycle(28, [[0, 6], [14, -6]]),
  chestYaw: cycle(28, [[0, -10], [14, 10]]),
  headRoll: cycle(28, [[0, 16], [14, -16]]),
  headPitch: cycle(28, [[0, 14], [14, 2]]),
  ...armLoop("R", 28, [[0, [26, 24, 10, 48]], [14, [14, 34, -8, 36]]]),
  ...armLoop("L", 28, [[0, [14, 34, -8, 36]], [14, [26, 24, 10, 48]]]),
});

// ---- funny-choco-pool clips ------------------------------------------------------------------------------------
// S1: Sitting on leather armchair, left hand holding choco bag steady, right hand pouring milk pitcher into it
clips.add("couchPour", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 88 }]),
    ...both("knee", [{ f: 0, v: 84 }]),
    torsoPitch: [{ f: 0, v: 2 }, { f: 28, v: 4, ease: "smooth" }, { f: 52, v: 3, ease: "smooth" }],
    headPitch: [{ f: 0, v: 1 }, { f: 24, v: 3, ease: "smooth" }, { f: 52, v: 2, ease: "smooth" }],
    headYaw: [{ f: 0, v: 4 }, { f: 30, v: 0, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 48 }, { f: 52, v: 50 }],
    "L.shoulderRoll": [{ f: 0, v: -12 }],
    "L.armTwist": [{ f: 0, v: 38 }],
    "L.elbow": [{ f: 0, v: 68 }],
    "R.shoulderPitch": [{ f: 0, v: 48 }, { f: 24, v: 54, ease: "smooth" }, { f: 52, v: 52 }],
    "R.shoulderRoll": [{ f: 0, v: 22 }, { f: 24, v: 26, ease: "smooth" }],
    "R.armTwist": [{ f: 0, v: 32 }, { f: 24, v: 38, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 56 }, { f: 24, v: 62, ease: "smooth" }],
  },
});

// S3: Sitting on armchair — chug entire bag (f 10..34), shock & shake empty (f 34..60), smug idea (f 60..82)
// Call with at: -10 so shot frame 0 is clip frame 10!
clips.add("couchChug", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 88 }]),
    ...both("knee", [{ f: 0, v: 84 }]),
    torsoPitch: [
      { f: 0, v: -6 }, { f: 12, v: -12, ease: "smooth" }, { f: 28, v: -14 },
      { f: 38, v: 4, ease: "smooth" }, { f: 56, v: 10, ease: "smooth" }, { f: 68, v: 2, ease: "smooth" },
    ],
    headPitch: [
      { f: 0, v: -18 }, { f: 14, v: -32, ease: "smooth" }, { f: 28, v: -34 },
      { f: 38, v: 10, ease: "snap" }, { f: 52, v: 16, ease: "smooth" }, { f: 66, v: 2, ease: "smooth" },
    ],
    headYaw: [
      { f: 0, v: 0 }, { f: 36, v: 0 }, { f: 42, v: 14, ease: "smooth" },
      { f: 56, v: 12 }, { f: 68, v: -4, ease: "smooth" },
    ],
    headRoll: [
      { f: 0, v: 0 }, { f: 44, v: -6 }, { f: 60, v: -10 }, { f: 70, v: 6, ease: "smooth" },
    ],
    "L.shoulderPitch": [
      { f: 0, v: 112 }, { f: 14, v: 124, ease: "smooth" }, { f: 28, v: 126 },
      { f: 38, v: 62, ease: "snap" }, { f: 46, v: 78, ease: "smooth" }, { f: 56, v: 62, ease: "smooth" }, { f: 68, v: 44, ease: "smooth" },
    ],
    "L.shoulderRoll": [{ f: 0, v: -22 }, { f: 28, v: -22 }, { f: 38, v: 14 }, { f: 68, v: -4 }],
    "L.armTwist": [{ f: 0, v: 74 }, { f: 28, v: 76 }, { f: 38, v: 24 }, { f: 52, v: -12 }, { f: 68, v: 32 }],
    "L.elbow": [
      { f: 0, v: 96 }, { f: 14, v: 108 }, { f: 28, v: 110 },
      { f: 38, v: 52, ease: "snap" }, { f: 54, v: 46 }, { f: 68, v: 64 },
    ],
    "R.shoulderPitch": [{ f: 0, v: 24 }, { f: 38, v: 30 }, { f: 68, v: 28 }],
    "R.shoulderRoll": [{ f: 0, v: 12 }, { f: 38, v: 18 }, { f: 68, v: 10 }],
    "R.elbow": [{ f: 0, v: 56 }, { f: 38, v: 42 }, { f: 68, v: 58 }],
  },
});

// S4 & S5: Heavy two-handed shove (call with at: -10 so shot frame 0 = clip frame 10!)
clips.add("pushHeavy", {
  tracks: {
    torsoPitch: [
      { f: 0, v: 32 }, { f: 18, v: 38, ease: "smooth" }, { f: 26, v: 46, ease: "snap" },
      { f: 36, v: 16, ease: "smooth" }, { f: 52, v: 6, ease: "smooth" },
    ],
    headPitch: [
      { f: 0, v: -16 }, { f: 26, v: -22 }, { f: 38, v: 6, ease: "smooth" }, { f: 56, v: 12 },
    ],
    ...both("shoulderPitch", [
      { f: 0, v: 84 }, { f: 18, v: 90 }, { f: 28, v: 104, ease: "snap" },
      { f: 42, v: 32, ease: "smooth" }, { f: 58, v: 16, ease: "smooth" },
    ]),
    ...both("shoulderRoll", [{ f: 0, v: 14 }, { f: 28, v: 20 }, { f: 46, v: 14 }]),
    ...both("elbow", [
      { f: 0, v: 56 }, { f: 18, v: 66 }, { f: 28, v: 14, ease: "snap" },
      { f: 46, v: 28, ease: "smooth" },
    ]),
    "L.hipPitch": [{ f: 0, v: 32 }, { f: 28, v: 42 }, { f: 46, v: 8, ease: "smooth" }],
    "R.hipPitch": [{ f: 0, v: -26 }, { f: 28, v: -34 }, { f: 46, v: -6, ease: "smooth" }],
    "L.knee": [{ f: 0, v: 34 }, { f: 28, v: 44 }, { f: 46, v: 8, ease: "smooth" }],
    "R.knee": [{ f: 0, v: 14 }, { f: 28, v: 18 }, { f: 46, v: 6, ease: "smooth" }],
  },
});

// S6: Joyful crouch -> huge cannonball jump -> buoyant bob in pink donut floatie! (call with at: -10)
clips.add("poolJump", {
  tracks: {
    rootY: [
      { f: 0, v: 0 }, { f: 14, v: -0.45, ease: "smooth" }, { f: 24, v: 0.25, ease: "snap" },
      { f: 44, v: 0, ease: "smooth" }, { f: 56, v: -0.25, ease: "smooth" }, { f: 72, v: 0.08, ease: "smooth" },
    ],
    torsoPitch: [
      { f: 0, v: 4 }, { f: 14, v: 18, ease: "smooth" }, { f: 26, v: -8, ease: "backOut" },
      { f: 46, v: 6, ease: "smooth" }, { f: 68, v: 0, ease: "smooth" },
    ],
    headPitch: [
      { f: 0, v: 0 }, { f: 14, v: 8 }, { f: 26, v: -12 }, { f: 48, v: 4 }, { f: 68, v: 0 },
    ],
    ...both("shoulderPitch", [
      { f: 0, v: 14 }, { f: 14, v: -22, ease: "smooth" }, { f: 26, v: 132, ease: "backOut" },
      { f: 44, v: 142 }, { f: 56, v: 38, ease: "smooth" }, { f: 72, v: 26, ease: "smooth" },
    ]),
    ...both("shoulderRoll", [
      { f: 0, v: 26 }, { f: 14, v: 32 }, { f: 26, v: 58, ease: "backOut" },
      { f: 44, v: 54 }, { f: 58, v: 34, ease: "smooth" },
    ]),
    ...both("elbow", [
      { f: 0, v: 24 }, { f: 14, v: 44 }, { f: 26, v: 18 }, { f: 58, v: 48, ease: "smooth" },
    ]),
    ...both("hipPitch", [
      { f: 0, v: 4 }, { f: 14, v: 42, ease: "smooth" }, { f: 26, v: 18, ease: "snap" },
      { f: 42, v: 44, ease: "smooth" }, { f: 62, v: 22, ease: "smooth" },
    ]),
    ...both("knee", [
      { f: 0, v: 6 }, { f: 14, v: 56, ease: "smooth" }, { f: 26, v: 22, ease: "snap" },
      { f: 42, v: 62, ease: "smooth" }, { f: 62, v: 28, ease: "smooth" },
    ]),
  },
});

// S7: Floating in donut tube, reaching down to scoop a chocolate ball (f 18..34), lifting to mouth (f 34..48), relaxing smug (f 48..80)
// Call with at: -10 so shot frame 0 = clip frame 10!
clips.add("donutFloatEat", {
  tracks: {
    rootY: [
      { f: 0, v: 0 }, { f: 22, v: 0.12, ease: "sine" }, { f: 44, v: -0.06, ease: "sine" },
      { f: 66, v: 0.1, ease: "sine" }, { f: 84, v: -0.04, ease: "sine" },
    ],
    ...both("hipPitch", [{ f: 0, v: 24 }]),
    ...both("knee", [{ f: 0, v: 34 }]),
    headPitch: [
      { f: 0, v: 6 }, { f: 20, v: 22, ease: "smooth" }, { f: 34, v: -4, ease: "smooth" },
      { f: 48, v: 4, ease: "smooth" }, { f: 78, v: 2 },
    ],
    headYaw: [
      { f: 0, v: 0 }, { f: 20, v: -14, ease: "smooth" }, { f: 36, v: 0, ease: "smooth" }, { f: 78, v: 0 },
    ],
    "L.shoulderPitch": [{ f: 0, v: 28 }, { f: 40, v: 32 }, { f: 78, v: 28 }],
    "L.shoulderRoll": [{ f: 0, v: 34 }],
    "L.elbow": [{ f: 0, v: 52 }],
    "R.shoulderPitch": [
      { f: 0, v: 28 }, { f: 22, v: 62, ease: "smooth" }, { f: 36, v: 122, ease: "backOut" },
      { f: 48, v: 118 }, { f: 60, v: 30, ease: "smooth" }, { f: 78, v: 28 },
    ],
    "R.shoulderRoll": [
      { f: 0, v: 34 }, { f: 22, v: 20, ease: "smooth" }, { f: 36, v: -12, ease: "smooth" },
      { f: 48, v: -10 }, { f: 60, v: 34, ease: "smooth" },
    ],
    "R.armTwist": [
      { f: 0, v: 18 }, { f: 22, v: 20 }, { f: 36, v: 64, ease: "smooth" },
      { f: 48, v: 62 }, { f: 60, v: 18, ease: "smooth" },
    ],
    "R.elbow": [
      { f: 0, v: 52 }, { f: 22, v: 36, ease: "smooth" }, { f: 36, v: 118, ease: "backOut" },
      { f: 48, v: 114 }, { f: 60, v: 52, ease: "smooth" },
    ],
  },
});

// S8: Relaxed smug bobbing in donut floatie while camera cranes up
loop("donutChill", 36, {
  rootY: cycle(36, [[0, 0.08], [18, -0.08]]),
  headRoll: cycle(36, [[0, 3], [18, -3]]),
  ...both("hipPitch", [{ f: 0, v: 24 }]),
  ...both("knee", [{ f: 0, v: 34 }]),
  ...armLoop("R", 36, [[0, [28, 36, 18, 52]], [18, [32, 34, 18, 56]]]),
  ...armLoop("L", 36, [[0, [32, 34, 18, 56]], [18, [28, 36, 18, 52]]]),
});

// ---- dog-overtook-car clips (Brian driving Empire G-Wagon SUV) ------------------------------------------------
clips.add("suvDrive", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 74 }]),
    torsoPitch: [{ f: 0, v: 3 }, { f: 24, v: 4.5, ease: "smooth" }, { f: 48, v: 3, ease: "smooth" }],
    headPitch: [{ f: 0, v: 1 }, { f: 24, v: 2.5, ease: "smooth" }, { f: 48, v: 1, ease: "smooth" }],
    headYaw: [{ f: 0, v: 2 }, { f: 24, v: -2, ease: "smooth" }, { f: 48, v: 2, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 44 }]),
    ...both("shoulderRoll", [{ f: 0, v: -14 }]),
    ...both("armTwist", [{ f: 0, v: 28 }]),
    ...both("elbow", [{ f: 0, v: 46 }]),
  },
});

// S6: Driving along, then turning head sharply left out the open driver window (call with at: -10 so shot f=0 is clip f=10!)
clips.add("suvDriveLookLeft", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 74 }]),
    torsoPitch: [{ f: 0, v: 3 }, { f: 24, v: 4.5, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 0 }, { f: 20, v: 0 }, { f: 28, v: 16, ease: "snap" }, { f: 44, v: 20 }],
    headYaw: [{ f: 0, v: 2 }, { f: 18, v: 6, ease: "smooth" }, { f: 26, v: 68, ease: "snap" }, { f: 44, v: 74 }],
    headPitch: [{ f: 0, v: 1 }, { f: 26, v: 2.5, ease: "smooth" }, { f: 44, v: 3 }],
    ...both("shoulderPitch", [{ f: 0, v: 44 }]),
    ...both("shoulderRoll", [{ f: 0, v: -14 }]),
    ...both("armTwist", [{ f: 0, v: 28 }]),
    ...both("elbow", [{ f: 0, v: 46 }]),
  },
});

// S7: Shocked close-up at driver window — leaning slightly toward window looking straight out left!
clips.add("suvDriveShock", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 74 }]),
    torsoPitch: [{ f: 0, v: 2 }, { f: 10, v: -2, ease: "snap" }, { f: 28, v: -1 }],
    chestYaw: [{ f: 0, v: 18 }],
    headYaw: [{ f: 0, v: 72 }],
    headPitch: [{ f: 0, v: 1 }, { f: 10, v: 2, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 40 }]),
    ...both("shoulderRoll", [{ f: 0, v: -14 }]),
    ...both("armTwist", [{ f: 0, v: 28 }]),
    ...both("elbow", [{ f: 0, v: 48 }]),
  },
});

// S10: Held defeated reaction at driver window — staring ahead/slightly left in deadpan slow-blink disbelief!
clips.add("suvDriveDone", {
  tracks: {
    rootY: [{ f: 0, v: -0.95 }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 74 }]),
    torsoPitch: [{ f: 0, v: 3 }, { f: 34, v: 5, ease: "smooth" }, { f: 68, v: 4.5, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 14 }],
    headYaw: [{ f: 0, v: 44 }, { f: 36, v: 40, ease: "smooth" }, { f: 68, v: 42, ease: "smooth" }],
    headPitch: [{ f: 0, v: 1 }, { f: 30, v: 2, ease: "smooth" }, { f: 68, v: 1.5, ease: "smooth" }],
    headRoll: [{ f: 0, v: 0 }, { f: 32, v: -2, ease: "smooth" }, { f: 68, v: -1.5 }],
    ...both("shoulderPitch", [{ f: 0, v: 42 }]),
    ...both("shoulderRoll", [{ f: 0, v: -14 }]),
    ...both("armTwist", [{ f: 0, v: 28 }]),
    ...both("elbow", [{ f: 0, v: 46 }]),
  },
});


// ---- funny-parkour-wall clips (delivery runner Brian, Officer Kyle & Guard, upstairs Josh) --------------------
// Energetic run carrying a takeout bag cleanly in the right hand (clear of legs)
loop("parkourRunBag", 12, {
  torsoPitch: still(12, 16),
  headPitch: still(12, -10),
  rootY: cycle(12, [[0, 0.16], [3, 0.0], [6, 0.16], [9, 0.0]]),
  "L.hipPitch": cycle(12, [[0, 52], [6, -48]]),
  "R.hipPitch": cycle(12, [[0, -48], [6, 52]]),
  "L.knee": cycle(12, [[0, 18], [6, 62]]),
  "R.knee": cycle(12, [[0, 62], [6, 18]]),
  "L.shoulderPitch": cycle(12, [[0, -48], [6, 54]]),
  "L.shoulderRoll": still(12, 14),
  "L.elbow": still(12, 74),
  "R.shoulderPitch": cycle(12, [[0, 26], [6, 12]]),
  "R.shoulderRoll": still(12, 22),
  "R.elbow": still(12, 42),
});

// Sudden hard braking skid stop (arms flung out wide, heels digging in, slight recoil)
clips.add("skidStop", {
  tracks: {
    torsoPitch: [{ f: 0, v: 14 }, { f: 5, v: -18, ease: "snap" }, { f: 14, v: -12, ease: "settle" }],
    rootY: [{ f: 0, v: 0 }, { f: 5, v: -0.26, ease: "snap" }, { f: 14, v: -0.18, ease: "settle" }],
    headPitch: [{ f: 0, v: -6 }, { f: 6, v: 10, ease: "snap" }, { f: 14, v: 6, ease: "settle" }],
    "R.hipPitch": [{ f: 0, v: 20 }, { f: 5, v: 36, ease: "snap" }, { f: 14, v: 32 }],
    "L.hipPitch": [{ f: 0, v: -18 }, { f: 5, v: -26, ease: "snap" }, { f: 14, v: -22 }],
    "R.knee": [{ f: 0, v: 12 }, { f: 5, v: 22, ease: "snap" }],
    "L.knee": [{ f: 0, v: 20 }, { f: 5, v: 46, ease: "snap" }],
    "L.shoulderPitch": [{ f: 0, v: 10 }, { f: 5, v: 26, ease: "backOut" }],
    "L.shoulderRoll": [{ f: 0, v: 18 }, { f: 5, v: 68, ease: "backOut" }, { f: 14, v: 58, ease: "settle" }],
    "L.elbow": [{ f: 0, v: 42 }, { f: 5, v: 22, ease: "snap" }],
    "R.shoulderPitch": [{ f: 0, v: 18 }, { f: 5, v: 24, ease: "backOut" }],
    "R.shoulderRoll": [{ f: 0, v: 20 }, { f: 5, v: 54, ease: "backOut" }, { f: 14, v: 46, ease: "settle" }],
    "R.elbow": [{ f: 0, v: 34 }, { f: 5, v: 20, ease: "snap" }],
  },
});

// Officer pursuit sprint
loop("copChaseRun", 12, {
  torsoPitch: still(12, 18),
  headPitch: still(12, -12),
  rootY: cycle(12, [[0, 0.14], [3, 0.0], [6, 0.14], [9, 0.0]]),
  "L.hipPitch": cycle(12, [[0, 50], [6, -46]]),
  "R.hipPitch": cycle(12, [[0, -46], [6, 50]]),
  "L.knee": cycle(12, [[0, 16], [6, 58]]),
  "R.knee": cycle(12, [[0, 58], [6, 16]]),
  "L.shoulderPitch": cycle(12, [[0, -46], [6, 56]]),
  "R.shoulderPitch": cycle(12, [[0, 56], [6, -46]]),
  ...both("shoulderRoll", still(12, 12)),
  ...both("elbow", still(12, 82)),
});

// Intense officer stance blasting the police whistle & pointing forward (call at -10 for held start)
clips.add("blowWhistle", {
  tracks: {
    torsoPitch: [{ f: 0, v: 6 }, { f: 12, v: 10, ease: "snap" }, { f: 28, v: 9 }],
    chestPitch: [{ f: 0, v: 2 }, { f: 12, v: 5, ease: "snap" }, { f: 18, v: 2 }, { f: 24, v: 5 }],
    headPitch: [{ f: 0, v: 2 }, { f: 12, v: 4, ease: "snap" }, { f: 28, v: 3 }],
    headRoll: [{ f: 0, v: 0 }, { f: 13, v: -3, ease: "snap" }, { f: 19, v: 3 }, { f: 25, v: -2 }],
    "R.shoulderPitch": [{ f: 0, v: 78 }, { f: 13, v: 92, ease: "backOut" }, { f: 28, v: 88 }],
    "R.shoulderRoll": [{ f: 0, v: 16 }],
    "R.elbow": [{ f: 0, v: 22 }, { f: 13, v: 12, ease: "snap" }],
    "R.finger": [{ f: 0, v: 1 }],
    "L.shoulderPitch": [{ f: 0, v: 20 }],
    "L.shoulderRoll": [{ f: 0, v: 24 }],
    "L.elbow": [{ f: 0, v: 72 }],
  },
});

// Ultra-fast gravity-defying vertical parkour sprint along sheer building wall
loop("wallSprint", 10, {
  torsoPitch: still(10, 22),
  headPitch: still(10, -14),
  rootY: cycle(10, [[0, 0.14], [2.5, 0.0], [5, 0.14], [7.5, 0.0]]),
  "L.hipPitch": cycle(10, [[0, 62], [5, -56]]),
  "R.hipPitch": cycle(10, [[0, -56], [5, 62]]),
  "L.knee": cycle(10, [[0, 14], [5, 72]]),
  "R.knee": cycle(10, [[0, 72], [5, 14]]),
  "L.shoulderPitch": cycle(10, [[0, -58], [5, 68]]),
  "L.shoulderRoll": still(10, 16),
  "L.elbow": still(10, 84),
  "R.shoulderPitch": cycle(10, [[0, 32], [5, 16]]),
  "R.shoulderRoll": still(10, 28),
  "R.elbow": still(10, 36),
});

// Stunned cops craning heads straight up at the 20-story skyscraper
clips.add("copLookUp", {
  tracks: {
    chestPitch: [{ f: 0, v: -12 }],
    headPitch: [{ f: 0, v: -38 }, { f: 24, v: -44, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 14 }]),
    ...both("shoulderRoll", [{ f: 0, v: 22 }]),
    ...both("elbow", [{ f: 0, v: 36 }]),
  },
});

// Brian braking sideways beside the 20th-floor window and knocking twice on the glass
clips.add("wallKnock", {
  tracks: {
    torsoPitch: [{ f: 0, v: 4 }],
    headPitch: [{ f: 0, v: 2 }],
    headYaw: [{ f: 0, v: 12 }],
    "L.shoulderPitch": [{ f: 0, v: 74 }, { f: 4, v: 88, ease: "snap" }, { f: 7, v: 72, ease: "snap" }, { f: 10, v: 88, ease: "snap" }, { f: 14, v: 64, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 12 }],
    "L.elbow": [{ f: 0, v: 82 }, { f: 4, v: 52, ease: "snap" }, { f: 7, v: 84, ease: "snap" }, { f: 10, v: 52, ease: "snap" }, { f: 14, v: 68, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 34 }],
    "R.shoulderRoll": [{ f: 0, v: 20 }],
    "R.elbow": [{ f: 0, v: 30 }],
  },
});

// Brian standing horizontally on sheer wall (chest facing +Y/+Z camera!) extending LEFT arm across to hand bag to Josh!
clips.add("handOrder", {
  tracks: {
    torsoPitch: [{ f: 0, v: 2 }, { f: 18, v: 5, ease: "smooth" }, { f: 46, v: 3 }],
    chestYaw: [{ f: 0, v: 12 }, { f: 18, v: 20, ease: "smooth" }, { f: 46, v: 12 }],
    headPitch: [{ f: 0, v: 2 }],
    headYaw: [{ f: 0, v: 24 }, { f: 18, v: 28, ease: "smooth" }, { f: 38, v: 8, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 32 }, { f: 18, v: 52, ease: "backOut" }, { f: 34, v: 50 }, { f: 46, v: 18, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 58 }, { f: 18, v: 86, ease: "backOut" }, { f: 34, v: 84 }, { f: 46, v: 26, ease: "smooth" }],
    "L.elbow": [{ f: 0, v: 26 }, { f: 18, v: 12, ease: "smooth" }, { f: 46, v: 34, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: -8 }],
    "R.shoulderRoll": [{ f: 0, v: 18 }],
    "R.armTwist": [{ f: 0, v: 55 }],
    "R.elbow": [{ f: 0, v: 58 }],
  },
});

// Iconic cool smug pose on sheer vertical wall for Shot 10 vertigo finale (right hand casually behind head, left on hip)
clips.add("wallChill", {
  tracks: {
    torsoPitch: [{ f: 0, v: -4 }, { f: 36, v: -1, ease: "smooth" }, { f: 68, v: -4, ease: "smooth" }],
    chestYaw: [{ f: 0, v: -6 }],
    headYaw: [{ f: 0, v: -4 }, { f: 32, v: 4, ease: "smooth" }, { f: 68, v: -2, ease: "smooth" }],
    headPitch: [{ f: 0, v: 1 }, { f: 36, v: 3, ease: "smooth" }],
    headRoll: [{ f: 0, v: -3 }, { f: 36, v: 3, ease: "smooth" }, { f: 68, v: -2, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 142 }],
    "R.shoulderRoll": [{ f: 0, v: 44 }],
    "R.armTwist": [{ f: 0, v: 40 }],
    "R.elbow": [{ f: 0, v: 108 }],
    "L.shoulderPitch": [{ f: 0, v: -10 }],
    "L.shoulderRoll": [{ f: 0, v: 20 }],
    "L.armTwist": [{ f: 0, v: 58 }],
    "L.elbow": [{ f: 0, v: 58 }],
    "L.hipPitch": [{ f: 0, v: 8 }],
    "L.knee": [{ f: 0, v: 14 }],
    "R.hipPitch": [{ f: 0, v: -6 }],
  },
});

// Josh sliding the window open (f=10..20 when called at -10), keeping arms cleanly at sill height below his face!
clips.add("windowSlideOpen", {
  tracks: {
    torsoPitch: [{ f: 0, v: 6 }, { f: 14, v: 10, ease: "smooth" }, { f: 22, v: 16, ease: "backOut" }, { f: 34, v: 15 }],
    headPitch: [{ f: 0, v: 1 }, { f: 22, v: 3, ease: "smooth" }],
    headYaw: [{ f: 0, v: 4 }, { f: 18, v: -16, ease: "snap" }, { f: 34, v: -20 }],
    "R.shoulderPitch": [{ f: 0, v: 46 }, { f: 18, v: 48 }, { f: 24, v: 44, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: -6 }, { f: 18, v: 32, ease: "smooth" }, { f: 24, v: 22, ease: "snap" }],
    "R.elbow": [{ f: 0, v: 52 }, { f: 24, v: 68, ease: "snap" }],
    "L.shoulderPitch": [{ f: 0, v: 42 }, { f: 22, v: 48, ease: "snap" }],
    "L.shoulderRoll": [{ f: 0, v: 14 }],
    "L.elbow": [{ f: 0, v: 62 }],
  },
});

// Josh leaning slightly out over the window sill holding the delivered takeout bag cleanly right on the sill!
clips.add("windowHoldBag", {
  tracks: {
    torsoPitch: [{ f: 0, v: 12 }, { f: 32, v: 11, ease: "smooth" }],
    headPitch: [{ f: 0, v: -8 }],
    headYaw: [{ f: 0, v: -12 }, { f: 28, v: -18, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 54 }, { f: 24, v: 50, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: -6 }],
    "R.armTwist": [{ f: 0, v: 24 }],
    "R.elbow": [{ f: 0, v: 58 }, { f: 24, v: 68, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 50 }],
    "L.shoulderRoll": [{ f: 0, v: 8 }],
    "L.armTwist": [{ f: 0, v: 24 }],
    "L.elbow": [{ f: 0, v: 62 }],
  },
});

// ---- funny-mouse-fan clips ----
// Relaxed sitting on the beige sectional sofa (seat top y = 1.65 -> actor y = 0.0, rootY = -0.35 sits hips cleanly at y ~ 2.0!)
clips.add("sofaChill", {
  loop: true, period: 36,
  tracks: {
    rootY: [{ f: 0, v: -0.45 }, { f: 18, v: -0.41, ease: "sine" }, { f: 36, v: -0.45, ease: "sine" }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 84 }]),
    torsoPitch: [{ f: 0, v: -4 }, { f: 18, v: -2, ease: "sine" }, { f: 36, v: -4, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 18 }],
    "L.shoulderRoll": [{ f: 0, v: 10 }],
    "L.elbow": [{ f: 0, v: 42 }],
    "R.shoulderPitch": [{ f: 0, v: 22 }, { f: 18, v: 28, ease: "sine" }, { f: 36, v: 22, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 10 }],
    "R.elbow": [{ f: 0, v: 46 }],
  },
});

// Sitting on sofa waving / chatting cheerfully (Brian in S1!)
clips.add("sofaWave", {
  loop: true, period: 24,
  tracks: {
    rootY: [{ f: 0, v: -0.45 }],
    ...both("hipPitch", [{ f: 0, v: 86 }]),
    ...both("knee", [{ f: 0, v: 84 }]),
    torsoPitch: [{ f: 0, v: -4 }],
    "R.shoulderPitch": [{ f: 0, v: 128 }, { f: 12, v: 142, ease: "sine" }, { f: 24, v: 128, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 28 }, { f: 12, v: 52, ease: "sine" }, { f: 24, v: 28, ease: "sine" }],
    "R.elbow": [{ f: 0, v: 26 }],
    "L.shoulderPitch": [{ f: 0, v: 20 }],
    "L.shoulderRoll": [{ f: 0, v: 18 }],
    "L.elbow": [{ f: 0, v: 30 }],
  },
});

// Seated panic scream: both arms thrown up beside head, shaking in pure terror!
clips.add("sofaScream", {
  loop: true, period: 8,
  tracks: {
    rootY: [{ f: 0, v: -0.42 }, { f: 4, v: -0.34, ease: "sine" }, { f: 8, v: -0.42, ease: "sine" }],
    ...both("hipPitch", [{ f: 0, v: 88 }]),
    ...both("knee", [{ f: 0, v: 82 }]),
    torsoPitch: [{ f: 0, v: -8 }, { f: 4, v: -12, ease: "sine" }, { f: 8, v: -8, ease: "sine" }],
    headPitch: [{ f: 0, v: 2 }, { f: 4, v: -4, ease: "sine" }, { f: 8, v: 2, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 132 }, { f: 4, v: 152, ease: "sine" }, { f: 8, v: 132, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 152 }, { f: 4, v: 132, ease: "sine" }, { f: 8, v: 152, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 42 }, { f: 4, v: 52, ease: "sine" }, { f: 8, v: 42, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 64 }, { f: 4, v: 44, ease: "sine" }, { f: 8, v: 64, ease: "sine" }]),
  },
});

// Perched trembling on top of the sofa backrest! (Maya in S4 & S5)
clips.add("sofaPerch", {
  loop: true, period: 10,
  tracks: {
    rootY: [{ f: 0, v: -0.48 }, { f: 5, v: -0.44, ease: "sine" }, { f: 10, v: -0.48, ease: "sine" }],
    ...both("hipPitch", [{ f: 0, v: 52 }]),
    ...both("knee", [{ f: 0, v: 98 }]),
    torsoPitch: [{ f: 0, v: 14 }],
    headPitch: [{ f: 0, v: 8 }],
    "L.shoulderPitch": [{ f: 0, v: 78 }, { f: 5, v: 88, ease: "sine" }, { f: 10, v: 78, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 88 }, { f: 5, v: 78, ease: "sine" }, { f: 10, v: 88, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 26 }]),
    ...both("armTwist", [{ f: 0, v: 36 }]),
    ...both("elbow", [{ f: 0, v: 95 }]),
  },
});

// Rocket skyward leap reaching straight up for the ceiling fan!
clips.add("fanJump", {
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 168 }]),
    ...both("shoulderRoll", [{ f: 0, v: 18 }]),
    ...both("elbow", [{ f: 0, v: 14 }]),
    "L.hipPitch": [{ f: 0, v: 28 }, { f: 10, v: -14, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -14 }, { f: 10, v: 28, ease: "sine" }],
    ...both("knee", [{ f: 0, v: 24 }]),
    torsoPitch: [{ f: 0, v: -8 }],
    headPitch: [{ f: 0, v: -16 }],
  },
});

// Hanging for dear life from the spinning ceiling fan blade! Right hand locked straight up onto blade,
// left arm flailing out in panic, legs kicking frantically as centrifugal force swings Brian!
clips.add("fanHang", {
  loop: true, period: 12,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 174 }],
    "R.shoulderRoll": [{ f: 0, v: 8 }],
    "R.elbow": [{ f: 0, v: 8 }],
    "L.shoulderPitch": [{ f: 0, v: 146 }, { f: 6, v: 168, ease: "sine" }, { f: 12, v: 146, ease: "sine" }],
    "L.shoulderRoll": [{ f: 0, v: 38 }, { f: 6, v: 58, ease: "sine" }, { f: 12, v: 38, ease: "sine" }],
    "L.elbow": [{ f: 0, v: 42 }, { f: 6, v: 18, ease: "sine" }, { f: 12, v: 42, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 34 }, { f: 6, v: -26, ease: "sine" }, { f: 12, v: 34, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -26 }, { f: 6, v: 34, ease: "sine" }, { f: 12, v: -26, ease: "sine" }],
    "L.knee": [{ f: 0, v: 48 }, { f: 6, v: 18, ease: "sine" }, { f: 12, v: 48, ease: "sine" }],
    "R.knee": [{ f: 0, v: 18 }, { f: 6, v: 48, ease: "sine" }, { f: 12, v: 18, ease: "sine" }],
    torsoPitch: [{ f: 0, v: -8 }, { f: 6, v: -14, ease: "sine" }, { f: 12, v: -8, ease: "sine" }],
    headPitch: [{ f: 0, v: 2 }],
  },
});

// Nana walking in calmly holding the upright blue microfiber mop cleanly with BOTH hands in front of her!
clips.add("mopWalk", {
  loop: true, period: 20,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 46 }],
    "R.shoulderRoll": [{ f: 0, v: -28 }],
    "R.armTwist": [{ f: 0, v: 86 }],
    "R.elbow": [{ f: 0, v: 74 }],
    "L.shoulderPitch": [{ f: 0, v: 64 }],
    "L.shoulderRoll": [{ f: 0, v: -28 }],
    "L.armTwist": [{ f: 0, v: 86 }],
    "L.elbow": [{ f: 0, v: 74 }],
    "L.hipPitch": [{ f: 0, v: 24 }, { f: 10, v: -24, ease: "sine" }, { f: 20, v: 24, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -24 }, { f: 10, v: 24, ease: "sine" }, { f: 20, v: -24, ease: "sine" }],
    headPitch: [{ f: 0, v: 4 }],
  },
});

// Nana stopped dead in her tracks holding the mop with both hands, craning her head ALL THE WAY UP at the ceiling fan!
clips.add("mopLookUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 46 }],
    "R.shoulderRoll": [{ f: 0, v: -28 }],
    "R.armTwist": [{ f: 0, v: 86 }],
    "R.elbow": [{ f: 0, v: 74 }],
    "L.shoulderPitch": [{ f: 0, v: 64 }],
    "L.shoulderRoll": [{ f: 0, v: -28 }],
    "L.armTwist": [{ f: 0, v: 86 }],
    "L.elbow": [{ f: 0, v: 74 }],
    torsoPitch: [{ f: 0, v: 0 }, { f: 14, v: -10, ease: "smooth" }],
    headPitch: [{ f: 0, v: 4 }, { f: 14, v: -34, ease: "smooth" }],
  },
});

// ---- funny-paint-hole clips ----
// Smug mocking point down at the "painted" hole while chuckling (eyes 100% clear of bangs: headPitch 3..5 deg!)
clips.add("mockPoint", {
  loop: true, period: 24,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 52 }, { f: 12, v: 64, ease: "sine" }, { f: 24, v: 52, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 14 }],
    "R.elbow": [{ f: 0, v: 26 }, { f: 12, v: 16, ease: "sine" }, { f: 24, v: 26, ease: "sine" }],
    "R.finger": [{ f: 0, v: 1 }],
    "L.shoulderPitch": [{ f: 0, v: -8 }],
    "L.shoulderRoll": [{ f: 0, v: 18 }],
    "L.armTwist": [{ f: 0, v: 58 }],
    "L.elbow": [{ f: 0, v: 58 }],
    chestPitch: [{ f: 0, v: -4 }, { f: 6, v: 2, ease: "sine" }, { f: 12, v: -4, ease: "sine" }, { f: 18, v: 2, ease: "sine" }, { f: 24, v: -4, ease: "sine" }],
    headPitch: [{ f: 0, v: 4 }, { f: 12, v: 1, ease: "sine" }, { f: 24, v: 4, ease: "sine" }],
    headRoll: [{ f: 0, v: -4 }, { f: 12, v: 5, ease: "sine" }, { f: 24, v: -4, ease: "sine" }],
    rootY: [{ f: 0, v: 0 }, { f: 6, v: 0.05, ease: "sine" }, { f: 12, v: 0, ease: "sine" }, { f: 18, v: 0.05, ease: "sine" }, { f: 24, v: 0, ease: "sine" }],
  },
});

// Confident wind-up crouch -> triumphant star-leap forward onto the "painted" hole! (total 18 frames)
clips.add("heroLeapPit", {
  tracks: {
    rootY: [{ f: 0, v: 0 }, { f: 6, v: -0.34, ease: "sine" }, { f: 10, v: 0.12, ease: "snap" }, { f: 18, v: 0.0 }],
    ...both("hipPitch", [{ f: 0, v: 0 }, { f: 6, v: 36, ease: "sine" }, { f: 11, v: -18, ease: "snap" }, { f: 18, v: 28, ease: "sine" }]),
    ...both("knee", [{ f: 0, v: 0 }, { f: 6, v: 64, ease: "sine" }, { f: 11, v: 12, ease: "snap" }, { f: 18, v: 42, ease: "sine" }]),
    ...both("shoulderPitch", [{ f: 0, v: 10 }, { f: 6, v: -34, ease: "sine" }, { f: 11, v: 162, ease: "backOut" }, { f: 18, v: 155 }]),
    ...both("shoulderRoll", [{ f: 0, v: 8 }, { f: 6, v: 18, ease: "sine" }, { f: 11, v: 36, ease: "backOut" }, { f: 18, v: 44 }]),
    ...both("elbow", [{ f: 0, v: 16 }, { f: 6, v: 30 }, { f: 11, v: 12 }, { f: 18, v: 20 }]),
    torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: 16, ease: "sine" }, { f: 11, v: -10, ease: "snap" }, { f: 18, v: 6 }],
    headPitch: [{ f: 0, v: 2 }, { f: 6, v: 8 }, { f: 11, v: -8 }, { f: 18, v: 2 }],
  },
});

// Frantic flailing mid-air tumble while plummeting down the abyss shaft!
clips.add("abyssTumble", {
  loop: true, period: 10,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 145 }, { f: 5, v: 175, ease: "sine" }, { f: 10, v: 145, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 5, v: 145, ease: "sine" }, { f: 10, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 48 }, { f: 5, v: 70, ease: "sine" }, { f: 10, v: 48, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 24 }, { f: 5, v: 52, ease: "sine" }, { f: 10, v: 24, ease: "sine" }]),
    "L.hipPitch": [{ f: 0, v: 42 }, { f: 5, v: -36, ease: "sine" }, { f: 10, v: 42, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -36 }, { f: 5, v: 42, ease: "sine" }, { f: 10, v: -36, ease: "sine" }],
    "L.knee": [{ f: 0, v: 58 }, { f: 5, v: 20, ease: "sine" }, { f: 10, v: 58, ease: "sine" }],
    "R.knee": [{ f: 0, v: 20 }, { f: 5, v: 58, ease: "sine" }, { f: 10, v: 20, ease: "sine" }],
    headPitch: [{ f: 0, v: -14 }],
  },
});

// Stunned respawn on Spawn Pad: checks hands in disbelief -> turns head smoothly left (+headYaw) toward the pit!
clips.add("respawnLook", {
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 38 }, { f: 12, v: 56, ease: "sine" }, { f: 28, v: 20, ease: "smooth" }, { f: 50, v: 12 }]),
    ...both("shoulderRoll", [{ f: 0, v: 16 }, { f: 12, v: 12 }, { f: 28, v: 18 }, { f: 50, v: 10 }]),
    ...both("elbow", [{ f: 0, v: 64 }, { f: 12, v: 88, ease: "sine" }, { f: 28, v: 36, ease: "smooth" }, { f: 50, v: 20 }]),
    ...both("armTwist", [{ f: 0, v: 14 }, { f: 12, v: 22 }, { f: 28, v: 0 }]),
    headPitch: [{ f: 0, v: 2 }, { f: 10, v: 12, ease: "sine" }, { f: 22, v: 12 }, { f: 34, v: 2, ease: "smooth" }, { f: 50, v: 2 }],
    headYaw: [{ f: 0, v: 0 }, { f: 22, v: 0 }, { f: 36, v: 36, ease: "easeInOutSine" }, { f: 50, v: 36 }],
    chestYaw: [{ f: 0, v: 0 }, { f: 22, v: 0 }, { f: 36, v: 14, ease: "easeInOutSine" }, { f: 50, v: 14 }],
  },
});

// Cocky joyful hop-bounce right on top of the "solid" painted pit! (loop 24 frames, sync with path y arc!)
clips.add("holeBounce", {
  loop: true, period: 24,
  tracks: {
    ...both("hipPitch", [{ f: 0, v: 30 }, { f: 5, v: 42, ease: "sine" }, { f: 10, v: -12, ease: "snap" }, { f: 15, v: 22, ease: "sine" }, { f: 20, v: 34, ease: "sine" }, { f: 24, v: 30 }]),
    ...both("knee", [{ f: 0, v: 46 }, { f: 5, v: 74, ease: "sine" }, { f: 10, v: 18, ease: "snap" }, { f: 15, v: 58, ease: "sine" }, { f: 20, v: 54, ease: "sine" }, { f: 24, v: 46 }]),
    ...both("shoulderPitch", [{ f: 0, v: 12 }, { f: 5, v: -18, ease: "sine" }, { f: 11, v: 148, ease: "backOut" }, { f: 17, v: 126, ease: "sine" }, { f: 24, v: 12, ease: "sine" }]),
    ...both("shoulderRoll", [{ f: 0, v: 16 }, { f: 5, v: 20 }, { f: 11, v: 42, ease: "backOut" }, { f: 24, v: 16 }]),
    ...both("elbow", [{ f: 0, v: 24 }, { f: 11, v: 16 }, { f: 24, v: 24 }]),
    headPitch: [{ f: 0, v: 4 }, { f: 11, v: -6, ease: "sine" }, { f: 24, v: 4, ease: "sine" }],
    rootY: [{ f: 0, v: -0.18 }, { f: 5, v: -0.34, ease: "sine" }, { f: 10, v: 0.0, ease: "snap" }, { f: 19, v: 0.0 }, { f: 24, v: -0.18, ease: "sine" }],
  },
});

// Brian cautiously leaning forward to test/tap the painted hole with his right sneaker!
clips.add("cautiousTap", {
  tracks: {
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 7, v: 44, ease: "easeOutSine" }, { f: 12, v: 30, ease: "sine" }, { f: 16, v: 46, ease: "sine" }, { f: 22, v: 0, ease: "smooth" }],
    "R.knee": [{ f: 0, v: 0 }, { f: 7, v: 18 }, { f: 16, v: 12 }, { f: 22, v: 0 }],
    ...both("shoulderPitch", [{ f: 0, v: 8 }, { f: 7, v: 28, ease: "sine" }, { f: 22, v: 14 }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }, { f: 7, v: 54, ease: "sine" }, { f: 22, v: 36 }]),
    ...both("elbow", [{ f: 0, v: 18 }, { f: 7, v: 26 }, { f: 22, v: 22 }]),
    torsoPitch: [{ f: 0, v: 0 }, { f: 7, v: 10, ease: "sine" }, { f: 16, v: 10 }, { f: 22, v: 2 }],
    headPitch: [{ f: 0, v: 2 }, { f: 7, v: 14, ease: "sine" }, { f: 16, v: 14 }, { f: 22, v: 2 }],
  },
});

// Looney-Tunes gravity-delay freeze right before plummeting! Arms wide, looking straight at camera!
clips.add("gravityFreeze", {
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 64 }]),
    ...both("shoulderRoll", [{ f: 0, v: 68 }]),
    ...both("elbow", [{ f: 0, v: 18 }]),
    "L.hipPitch": [{ f: 0, v: 18 }],
    "R.hipPitch": [{ f: 0, v: -12 }],
    ...both("knee", [{ f: 0, v: 28 }]),
    torsoPitch: [{ f: 0, v: -4 }],
    headPitch: [{ f: 0, v: 2 }],
  },
});

// Brian sitting flat & dazed at the bottom of the pit: looks straight UP at the distant opening (f 0..22),
// then slowly lowers his gaze deadpan straight into the camera (f 22..38) and holds!
clips.add("pitSitDazed", {
  tracks: {
    rootY: [{ f: 0, v: -1.88 }],
    "L.hipPitch": [{ f: 0, v: 88 }],
    "R.hipPitch": [{ f: 0, v: 84 }],
    "L.knee": [{ f: 0, v: 14 }],
    "R.knee": [{ f: 0, v: 18 }],
    ...both("shoulderPitch", [{ f: 0, v: 26 }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }]),
    ...both("elbow", [{ f: 0, v: 46 }]),
    torsoPitch: [{ f: 0, v: -2 }, { f: 22, v: -2 }, { f: 38, v: 4, ease: "easeInOutSine" }],
    headPitch: [{ f: 0, v: -24 }, { f: 20, v: -24 }, { f: 38, v: 2, ease: "easeInOutSine" }],
    headRoll: [{ f: 0, v: -4 }, { f: 20, v: -4 }, { f: 38, v: 3, ease: "easeInOutSine" }],
  },
});

// ---- funny-egg-catch: football strikers Marcus (#10) & Erik (#9) in the Empire Cinema kitchen ----
// Marcus behind the marble island nudging Egg #1 casually toward the viewer-left (-X) edge and watching it drop
clips.add("eggNudgeFirst", {
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 34 }, { f: 20, v: 36, ease: "sine" }, { f: 70, v: 34, ease: "sine" }],
    "L.shoulderRoll": [{ f: 0, v: 8 }],
    "L.armTwist": [{ f: 0, v: 18 }],
    "L.elbow": [{ f: 0, v: 56 }],
    "R.shoulderPitch": [{ f: 0, v: 36 }, { f: 14, v: 52, ease: "smooth" }, { f: 34, v: 58, ease: "smooth" }, { f: 52, v: 36, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 8 }, { f: 14, v: -6, ease: "smooth" }, { f: 34, v: 26, ease: "smooth" }, { f: 52, v: 10, ease: "smooth" }],
    "R.armTwist": [{ f: 0, v: 18 }, { f: 14, v: 34, ease: "smooth" }, { f: 34, v: 6, ease: "smooth" }, { f: 52, v: 18, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 54 }, { f: 14, v: 42, ease: "smooth" }, { f: 34, v: 22, ease: "smooth" }, { f: 52, v: 54, ease: "smooth" }],
    torsoPitch: [{ f: 0, v: 4 }, { f: 22, v: 9, ease: "smooth" }, { f: 55, v: 6, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 0 }, { f: 14, v: 5, ease: "smooth" }, { f: 38, v: -14, ease: "smooth" }, { f: 75, v: -10, ease: "smooth" }],
    headYaw: [{ f: 0, v: 2 }, { f: 14, v: -8, ease: "smooth" }, { f: 40, v: -24, ease: "smooth" }, { f: 68, v: -16, ease: "smooth" }, { f: 86, v: -4, ease: "smooth" }],
    headPitch: [{ f: 0, v: 4 }, { f: 24, v: 15, ease: "smooth" }, { f: 55, v: 16, ease: "smooth" }, { f: 86, v: 4, ease: "smooth" }],
  },
});

// Erik holding the 12-egg carton raised high in his right hand, gasping ("I got it!"), and flinging it carelessly away!
clips.add("cartonHoldToss", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 166 }, { f: 12, v: 170, ease: "sine" }, { f: 18, v: 196, ease: "snap" }, { f: 26, v: 45, ease: "smooth" }, { f: 36, v: -36, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 14 }, { f: 14, v: 24, ease: "smooth" }, { f: 22, v: 68, ease: "snap" }, { f: 34, v: 16, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 14 }, { f: 18, v: 8 }, { f: 28, v: 62, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 12 }, { f: 16, v: 48, ease: "smooth" }, { f: 28, v: 78, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 14 }, { f: 18, v: 28, ease: "smooth" }],
    "L.elbow": [{ f: 0, v: 22 }, { f: 28, v: 78, ease: "smooth" }],
    torsoPitch: [{ f: 0, v: 0 }, { f: 14, v: -6, ease: "smooth" }, { f: 24, v: 14, ease: "snap" }, { f: 34, v: 22, ease: "smooth" }],
    chestYaw: [{ f: 0, v: -18 }, { f: 14, v: -6, ease: "smooth" }, { f: 22, v: 24, ease: "snap" }, { f: 34, v: 6, ease: "smooth" }],
    headYaw: [{ f: 0, v: 14 }, { f: 12, v: 0, ease: "snap" }, { f: 34, v: 0 }],
    headPitch: [{ f: 0, v: 0 }, { f: 14, v: -6, ease: "smooth" }, { f: 34, v: -12, ease: "smooth" }],
  },
});

// Turbo comic bongo-feet sprint across the kitchen floor!
clips.add("sprintFast", {
  loop: true, period: 10,
  tracks: {
    torsoPitch: [{ f: 0, v: 24 }],
    headPitch: [{ f: 0, v: -18 }],
    "L.shoulderPitch": [{ f: 0, v: 74 }, { f: 5, v: -58, ease: "sine" }, { f: 10, v: 74, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: -58 }, { f: 5, v: 74, ease: "sine" }, { f: 10, v: -58, ease: "sine" }],
    ...both("elbow", [{ f: 0, v: 86 }]),
    ...both("shoulderRoll", [{ f: 0, v: 14 }]),
    "L.hipPitch": [{ f: 0, v: 68 }, { f: 5, v: -54, ease: "sine" }, { f: 10, v: 68, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -54 }, { f: 5, v: 68, ease: "sine" }, { f: 10, v: -54, ease: "sine" }],
    "L.knee": [{ f: 0, v: 18 }, { f: 5, v: 74, ease: "sine" }, { f: 10, v: 18, ease: "sine" }],
    "R.knee": [{ f: 0, v: 74 }, { f: 5, v: 18, ease: "sine" }, { f: 10, v: 74, ease: "sine" }],
    rootY: [{ f: 0, v: 0.24 }, { f: 2.5, v: 0.0, ease: "sine" }, { f: 5, v: 0.24, ease: "sine" }, { f: 7.5, v: 0.0, ease: "sine" }, { f: 10, v: 0.24, ease: "sine" }],
  },
});

// Full outstretched horizontal Superman belly-dive save across the wood floor!
clips.add("supermanDive", {
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 168 }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }]),
    ...both("elbow", [{ f: 0, v: 8 }]),
    ...both("hipPitch", [{ f: 0, v: -12 }]),
    ...both("knee", [{ f: 0, v: 14 }]),
    torsoPitch: [{ f: 0, v: -6 }],
    headPitch: [{ f: 0, v: -36 }],
  },
});

// Helpless stuck legs sticking out of the smashed island hole, twitching comically!
// Arms stretched straight forward along +X AND pulled slightly inward (shoulderRoll -24) so total width < 1.3 studs
// and NOTHING ever pokes through the front or back faces of the kitchen island!
clips.add("stuckTwitch", {
  loop: true, period: 26,
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 175 }]),
    ...both("shoulderRoll", [{ f: 0, v: -24 }]),
    ...both("armTwist", [{ f: 0, v: 0 }]),
    ...both("elbow", [{ f: 0, v: 8 }]),
    "L.hipPitch": [{ f: 0, v: -8 }, { f: 6, v: 14, ease: "sine" }, { f: 13, v: -6, ease: "sine" }, { f: 20, v: 8, ease: "sine" }, { f: 26, v: -8, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: 12 }, { f: 6, v: -8, ease: "sine" }, { f: 13, v: 14, ease: "sine" }, { f: 20, v: -4, ease: "sine" }, { f: 26, v: 12, ease: "sine" }],
    "L.knee": [{ f: 0, v: 16 }, { f: 6, v: 36, ease: "sine" }, { f: 13, v: 14, ease: "sine" }, { f: 26, v: 16, ease: "sine" }],
    "R.knee": [{ f: 0, v: 32 }, { f: 6, v: 14, ease: "sine" }, { f: 13, v: 34, ease: "sine" }, { f: 26, v: 32, ease: "sine" }],
  },
});

// Marcus recoils in shock at the island crash, hands up, then leans over to peek down at Erik's stuck legs!
clips.add("islandRecoilPeek", {
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 42 }, { f: 10, v: 42 }, { f: 14, v: 78, ease: "backOut" }, { f: 34, v: 74 }, { f: 52, v: 44, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 42 }, { f: 10, v: 42 }, { f: 14, v: 78, ease: "backOut" }, { f: 34, v: 74 }, { f: 52, v: 48, ease: "smooth" }],
    ...both("shoulderRoll", [{ f: 0, v: 14 }, { f: 10, v: 14 }, { f: 14, v: 38, ease: "backOut" }, { f: 34, v: 34 }, { f: 52, v: 14, ease: "smooth" }]),
    ...both("elbow", [{ f: 0, v: 56 }, { f: 10, v: 56 }, { f: 14, v: 82, ease: "backOut" }, { f: 34, v: 76 }, { f: 52, v: 54, ease: "smooth" }]),
    torsoPitch: [{ f: 0, v: 6 }, { f: 10, v: 6 }, { f: 14, v: -12, ease: "snap" }, { f: 32, v: -8 }, { f: 54, v: 15, ease: "smooth" }],
    chestYaw: [{ f: 0, v: -8 }, { f: 14, v: -6 }, { f: 34, v: -8 }, { f: 54, v: -20, ease: "smooth" }],
    headYaw: [{ f: 0, v: -12 }, { f: 14, v: -24, ease: "snap" }, { f: 34, v: -20 }, { f: 54, v: -32, ease: "smooth" }],
    headPitch: [{ f: 0, v: 8 }, { f: 14, v: -6, ease: "snap" }, { f: 34, v: -2 }, { f: 54, v: 26, ease: "smooth" }],
  },
});

// Marcus leans over, calmly nudges Egg #2 off the edge onto Erik's stuck shorts, watches it splat, then turns smugly to camera!
clips.add("eggSecondAndSmug", {
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 44 }, { f: 52, v: 44 }, { f: 78, v: 40, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 14 }, { f: 78, v: 16, ease: "smooth" }],
    "L.armTwist": [{ f: 0, v: 26 }, { f: 78, v: 32, ease: "smooth" }],
    "L.elbow": [{ f: 0, v: 56 }, { f: 78, v: 62, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 48 }, { f: 14, v: 60, ease: "smooth" }, { f: 38, v: 68, ease: "smooth" }, { f: 58, v: 44, ease: "smooth" }, { f: 78, v: 40, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 14 }, { f: 14, v: -10, ease: "smooth" }, { f: 38, v: 36, ease: "smooth" }, { f: 58, v: 16, ease: "smooth" }],
    "R.armTwist": [{ f: 0, v: 24 }, { f: 14, v: 42, ease: "smooth" }, { f: 38, v: 8, ease: "smooth" }, { f: 58, v: 30, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 54 }, { f: 14, v: 42, ease: "smooth" }, { f: 38, v: 22, ease: "smooth" }, { f: 58, v: 60, ease: "smooth" }],
    torsoPitch: [{ f: 0, v: 14 }, { f: 42, v: 14 }, { f: 68, v: 12 }, { f: 84, v: 4, ease: "smooth" }],
    chestYaw: [{ f: 0, v: -18 }, { f: 14, v: 4, ease: "smooth" }, { f: 42, v: -18, ease: "smooth" }, { f: 68, v: -16 }, { f: 84, v: 0, ease: "smooth" }],
    headYaw: [{ f: 0, v: -28 }, { f: 14, v: -8, ease: "smooth" }, { f: 44, v: -30, ease: "smooth" }, { f: 68, v: -28 }, { f: 84, v: 0, ease: "smooth" }],
    headPitch: [{ f: 0, v: 24 }, { f: 14, v: 14, ease: "smooth" }, { f: 46, v: 26, ease: "smooth" }, { f: 68, v: 26 }, { f: 84, v: 1, ease: "smooth" }],
    headRoll: [{ f: 0, v: 0 }, { f: 68, v: 0 }, { f: 84, v: 6, ease: "smooth" }],
  },
});

// ---- funny-grandpa-ramp: Norwegian fjord greased wooden ramp ("Grandpa didn't even run") ----
// Brian's cocky overhead wave ("Watch this! Easy!") before sprinting at the greased ramp
clips.add("rampCockyWave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 158 }, { f: 14, v: 162 }, { f: 22, v: 30, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 58 }, { f: 5, v: 26, ease: "sine" }, { f: 10, v: 64, ease: "sine" }, { f: 15, v: 30, ease: "sine" }, { f: 22, v: 8, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 36 }, { f: 14, v: 28 }, { f: 22, v: 42 }],
    "L.shoulderPitch": [{ f: 0, v: -8 }],
    "L.shoulderRoll": [{ f: 0, v: 14 }],
    "L.elbow": [{ f: 0, v: 46 }],
    chestYaw: [{ f: 0, v: -12 }, { f: 14, v: -8 }, { f: 22, v: 0, ease: "smooth" }],
    headYaw: [{ f: 0, v: -10 }, { f: 18, v: 0, ease: "smooth" }],
    headPitch: [{ f: 0, v: -8 }, { f: 18, v: 0, ease: "smooth" }],
  },
});

// High-energy athletic sprint up the wooden ramp (fast leg drive, bent knees, pumping arms!)
clips.add("rampSprint", {
  loop: true, period: 10,
  tracks: {
    torsoPitch: [{ f: 0, v: 20 }],
    headPitch: [{ f: 0, v: -14 }],
    "L.hipPitch": [{ f: 0, v: 58 }, { f: 5, v: -48, ease: "sine" }, { f: 10, v: 58, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -48 }, { f: 5, v: 58, ease: "sine" }, { f: 10, v: -48, ease: "sine" }],
    "L.knee": [{ f: 0, v: 22 }, { f: 3, v: 62, ease: "sine" }, { f: 7, v: 16, ease: "sine" }, { f: 10, v: 22, ease: "sine" }],
    "R.knee": [{ f: 0, v: 16 }, { f: 5, v: 22, ease: "sine" }, { f: 8, v: 62, ease: "sine" }, { f: 10, v: 16, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: -48 }, { f: 5, v: 68, ease: "sine" }, { f: 10, v: -48, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 68 }, { f: 5, v: -48, ease: "sine" }, { f: 10, v: 68, ease: "sine" }],
    ...both("elbow", [{ f: 0, v: 86 }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }]),
    rootY: [{ f: 0, v: 0.14 }, { f: 2.5, v: 0.0, ease: "sine" }, { f: 5, v: 0.14, ease: "sine" }, { f: 7.5, v: 0.0, ease: "sine" }, { f: 10, v: 0.14, ease: "sine" }],
  },
});

// Wild arms-windmilling slip panic on the greased wooden ramp!
clips.add("rampFlail", {
  loop: true, period: 8,
  tracks: {
    torsoPitch: [{ f: 0, v: -18 }, { f: 4, v: -26, ease: "sine" }, { f: 8, v: -18, ease: "sine" }],
    headPitch: [{ f: 0, v: -10 }],
    "L.shoulderPitch": [{ f: 0, v: 145 }, { f: 4, v: 88, ease: "sine" }, { f: 8, v: 145, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 88 }, { f: 4, v: 145, ease: "sine" }, { f: 8, v: 88, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 54 }, { f: 4, v: 74, ease: "sine" }, { f: 8, v: 54, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 24 }]),
    "L.hipPitch": [{ f: 0, v: 52 }, { f: 4, v: 14, ease: "sine" }, { f: 8, v: 52, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: 14 }, { f: 4, v: 52, ease: "sine" }, { f: 8, v: 14, ease: "sine" }],
    ...both("knee", [{ f: 0, v: 26 }]),
  },
});

// Sliding helplessly flat on his back down the greased ramp & tumbling off into the fjord!
clips.add("rampSlideBack", {
  loop: true, period: 10,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 72 }, { f: 5, v: 112, ease: "sine" }, { f: 10, v: 72, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 112 }, { f: 5, v: 72, ease: "sine" }, { f: 10, v: 112, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 68 }]),
    ...both("elbow", [{ f: 0, v: 20 }]),
    "L.hipPitch": [{ f: 0, v: 42 }, { f: 5, v: 18, ease: "sine" }, { f: 10, v: 42, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: 18 }, { f: 5, v: 42, ease: "sine" }, { f: 10, v: 18, ease: "sine" }],
    ...both("knee", [{ f: 0, v: 32 }]),
    headPitch: [{ f: 0, v: 18 }],
  },
});

// LEGENDARY GRANDPA WALK: ultra-calm, dignified slow stroll with hands casually clasped behind his back!
clips.add("grandpaCalmWalk", {
  loop: true, period: 22,
  tracks: {
    torsoPitch: [{ f: 0, v: 4 }],
    headPitch: [{ f: 0, v: -2 }],
    ...both("shoulderPitch", [{ f: 0, v: -24 }]),
    ...both("shoulderRoll", [{ f: 0, v: -14 }]),
    ...both("armTwist", [{ f: 0, v: 46 }]),
    ...both("elbow", [{ f: 0, v: 60 }]),
    "L.hipPitch": [{ f: 0, v: 28 }, { f: 11, v: -28, ease: "sine" }, { f: 22, v: 28, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -28 }, { f: 11, v: 28, ease: "sine" }, { f: 22, v: -28, ease: "sine" }],
    "L.knee": [{ f: 0, v: 6 }, { f: 16, v: 26, ease: "sine" }, { f: 22, v: 6, ease: "sine" }],
    "R.knee": [{ f: 0, v: 26 }, { f: 11, v: 6, ease: "sine" }, { f: 22, v: 26, ease: "sine" }],
    rootY: [{ f: 0, v: 0.05 }, { f: 5.5, v: 0.0, ease: "sine" }, { f: 11, v: 0.05, ease: "sine" }, { f: 16.5, v: 0.0, ease: "sine" }, { f: 22, v: 0.05, ease: "sine" }],
  },
});

// Grandpa reaches out calmly with his right hand to pick up the gleaming golden trophy off the pedestal!
clips.add("grandpaGrabTrophy", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: -22 }, { f: 10, v: 74, ease: "smooth" }, { f: 22, v: 88, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: -12 }, { f: 10, v: 6, ease: "smooth" }, { f: 22, v: 12, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 56 }, { f: 10, v: 24, ease: "smooth" }, { f: 22, v: 52, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: -24 }],
    "L.shoulderRoll": [{ f: 0, v: -14 }],
    "L.armTwist": [{ f: 0, v: 46 }],
    "L.elbow": [{ f: 0, v: 60 }],
    headPitch: [{ f: 0, v: 4 }, { f: 10, v: 8, ease: "smooth" }, { f: 22, v: 0, ease: "smooth" }],
  },
});

// Grandpa close-up finale: forearm bent cleanly so his RIGHT FIST grips the NARROW GOLD STEM below the trophy cup!
// Zero fist-through-cup clipping — the entire gleaming chalice rises cleanly above his hand beside his winking face!
clips.add("grandpaPresentTrophy", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 36 }, { f: 24, v: 40, ease: "sine" }, { f: 54, v: 36, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 22 }],
    "R.armTwist": [{ f: 0, v: -6 }],
    "R.elbow": [{ f: 0, v: 78 }],
    "L.shoulderPitch": [{ f: 0, v: -18 }],
    "L.shoulderRoll": [{ f: 0, v: -10 }],
    "L.armTwist": [{ f: 0, v: 40 }],
    "L.elbow": [{ f: 0, v: 52 }],
    headPitch: [{ f: 0, v: 2 }, { f: 26, v: 1, ease: "smooth" }, { f: 40, v: 3, ease: "smooth" }],
    headRoll: [{ f: 0, v: 0 }, { f: 26, v: 0 }, { f: 38, v: -5, ease: "backOut" }, { f: 54, v: -4 }],
  },
});

// Brian bobbing in the sparkling fjord water staring straight UP in jaw-dropped disbelief!
clips.add("waterBobShock", {
  loop: true, period: 24,
  tracks: {
    rootY: [{ f: 0, v: 0.0 }, { f: 12, v: 0.16, ease: "sine" }, { f: 24, v: 0.0, ease: "sine" }],
    headPitch: [{ f: 0, v: -12 }, { f: 12, v: -15, ease: "sine" }, { f: 24, v: -12, ease: "sine" }],
    ...both("shoulderPitch", [{ f: 0, v: 14 }]),
    ...both("shoulderRoll", [{ f: 0, v: 32 }, { f: 12, v: 42, ease: "sine" }, { f: 24, v: 32, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 30 }]),
  },
});

// Brian carefully copying Grandpa's "slow walk" — one smug slow step onto the grease + cheeky glance at camera!
clips.add("sneakTipToe", {
  tracks: {
    // Starts with cautious crouch-step forward, glances cheekily right toward camera (f 18..42), takes big step onto oil!
    torsoPitch: [{ f: 0, v: 10 }, { f: 22, v: 4, ease: "smooth" }, { f: 46, v: 8, ease: "smooth" }],
    headYaw: [{ f: 0, v: 0 }, { f: 18, v: 0 }, { f: 28, v: -52, ease: "smooth" }, { f: 46, v: -46 }, { f: 56, v: 0, ease: "snap" }],
    headPitch: [{ f: 0, v: 14 }, { f: 24, v: 2, ease: "smooth" }, { f: 52, v: 4 }],
    "L.shoulderPitch": [{ f: 0, v: -18 }, { f: 24, v: -22 }, { f: 46, v: -18 }],
    "R.shoulderPitch": [{ f: 0, v: -18 }, { f: 24, v: -22 }, { f: 46, v: -18 }],
    ...both("shoulderRoll", [{ f: 0, v: -10 }]),
    ...both("armTwist", [{ f: 0, v: 42 }]),
    ...both("elbow", [{ f: 0, v: 56 }]),
    "L.hipPitch": [{ f: 0, v: 16 }, { f: 22, v: -12, ease: "sine" }, { f: 44, v: 22, ease: "sine" }, { f: 56, v: -10, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -14 }, { f: 22, v: 24, ease: "sine" }, { f: 44, v: -12, ease: "sine" }, { f: 56, v: 34, ease: "sine" }],
    "L.knee": [{ f: 0, v: 14 }, { f: 22, v: 8 }, { f: 44, v: 22 }, { f: 56, v: 10 }],
    "R.knee": [{ f: 0, v: 10 }, { f: 22, v: 24 }, { f: 44, v: 10 }, { f: 56, v: 28 }],
  },
});

// Classic cartoon instant-karma banana slip! Feet kick high into the sky, arms fly wide, slams flat on back!
clips.add("pierBananaSlip", {
  tracks: {
    "R.hipPitch": [{ f: 0, v: 34 }, { f: 6, v: 88, ease: "snap" }, { f: 16, v: 56, ease: "smooth" }, { f: 26, v: 14, ease: "smooth" }],
    "L.hipPitch": [{ f: 0, v: -10 }, { f: 6, v: 64, ease: "snap" }, { f: 16, v: 38, ease: "smooth" }, { f: 26, v: 10, ease: "smooth" }],
    ...both("knee", [{ f: 0, v: 20 }, { f: 6, v: 10 }, { f: 18, v: 46, ease: "smooth" }, { f: 28, v: 22, ease: "smooth" }]),
    "L.shoulderPitch": [{ f: 0, v: -18 }, { f: 5, v: 138, ease: "snap" }, { f: 18, v: 82, ease: "smooth" }, { f: 28, v: 28, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: -18 }, { f: 5, v: 122, ease: "snap" }, { f: 18, v: 94, ease: "smooth" }, { f: 28, v: 24, ease: "smooth" }],
    ...both("shoulderRoll", [{ f: 0, v: -10 }, { f: 5, v: 66, ease: "snap" }, { f: 24, v: 58 }]),
    ...both("elbow", [{ f: 0, v: 56 }, { f: 5, v: 18, ease: "snap" }, { f: 24, v: 22 }]),
    headPitch: [{ f: 0, v: 4 }, { f: 6, v: -14, ease: "snap" }, { f: 22, v: 18, ease: "smooth" }],
    headYaw: [{ f: 0, v: 0 }],
  },
});

// Wild cartoon treadmill slip-in-place! Feet spin furiously on the yellow grease while leaning back & arms windmilling!
clips.add("rampSlipInPlace", {
  loop: true, period: 6,
  tracks: {
    torsoPitch: [{ f: 0, v: -20 }, { f: 3, v: -28, ease: "sine" }, { f: 6, v: -20, ease: "sine" }],
    headPitch: [{ f: 0, v: -12 }, { f: 3, v: -6, ease: "sine" }, { f: 6, v: -12, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 66 }, { f: 3, v: -44, ease: "sine" }, { f: 6, v: 66, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -44 }, { f: 3, v: 66, ease: "sine" }, { f: 6, v: -44, ease: "sine" }],
    "L.knee": [{ f: 0, v: 26 }, { f: 2, v: 74, ease: "sine" }, { f: 4, v: 22, ease: "sine" }, { f: 6, v: 26, ease: "sine" }],
    "R.knee": [{ f: 0, v: 22 }, { f: 3, v: 26, ease: "sine" }, { f: 5, v: 74, ease: "sine" }, { f: 6, v: 22, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 152 }, { f: 3, v: 84, ease: "sine" }, { f: 6, v: 152, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 84 }, { f: 3, v: 152, ease: "sine" }, { f: 6, v: 84, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 58 }, { f: 3, v: 76, ease: "sine" }, { f: 6, v: 58, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 26 }]),
    rootY: [{ f: 0, v: 0.12 }, { f: 1.5, v: 0.02, ease: "sine" }, { f: 3, v: 0.14, ease: "sine" }, { f: 4.5, v: 0.02, ease: "sine" }, { f: 6, v: 0.12, ease: "sine" }],
  },
});

// Spectator cheering / amazed look up on the pier!
clips.add("pierWatchUp", {
  tracks: {
    headPitch: [{ f: 0, v: -20 }, { f: 16, v: -28, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 18 }, { f: 14, v: 78, ease: "backOut" }],
    "R.shoulderPitch": [{ f: 0, v: 18 }, { f: 14, v: 74, ease: "backOut" }],
    ...both("shoulderRoll", [{ f: 0, v: 10 }, { f: 14, v: 36, ease: "backOut" }]),
    ...both("elbow", [{ f: 0, v: 35 }, { f: 14, v: 68, ease: "backOut" }]),
  },
});

// ---- funny-skeleton-backflip: airport X-ray kiosk test, tucked 360° backflip, brag, reach & boneless pancake collapse! ----
clips.add("kioskTest", {
  tracks: {
    // Use with at: -10 so f=0 in shot corresponds to f=10 here (eliminating stand-pose blend-in)
    "R.hipPitch": [{ f: 0, v: 32 }, { f: 10, v: 42 }, { f: 24, v: 44, ease: "sine" }, { f: 38, v: 0, ease: "smooth" }, { f: 58, v: 0 }, { f: 72, v: 40, ease: "smooth" }],
    "R.knee": [{ f: 0, v: 26 }, { f: 10, v: 36 }, { f: 24, v: 40, ease: "sine" }, { f: 38, v: 0, ease: "smooth" }, { f: 58, v: 0 }, { f: 72, v: 64, ease: "smooth" }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 58, v: 0 }, { f: 72, v: 40, ease: "smooth" }],
    "L.knee": [{ f: 0, v: 0 }, { f: 58, v: 0 }, { f: 72, v: 64, ease: "smooth" }],
    "L.shoulderPitch": [{ f: 0, v: 112 }, { f: 18, v: 132, ease: "sine" }, { f: 38, v: 156, ease: "backOut" }, { f: 54, v: 148, ease: "sine" }, { f: 72, v: -38, ease: "smooth" }],
    "R.shoulderPitch": [{ f: 0, v: 126 }, { f: 18, v: 108, ease: "sine" }, { f: 38, v: 156, ease: "backOut" }, { f: 54, v: 148, ease: "sine" }, { f: 72, v: -38, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 28 }, { f: 22, v: 44, ease: "sine" }, { f: 42, v: 24, ease: "sine" }, { f: 56, v: 40, ease: "sine" }, { f: 72, v: 10, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 32 }, { f: 22, v: 20, ease: "sine" }, { f: 42, v: 40, ease: "sine" }, { f: 56, v: 22, ease: "sine" }, { f: 72, v: 10, ease: "smooth" }],
    ...both("elbow", [{ f: 0, v: 32 }, { f: 38, v: 24 }, { f: 58, v: 20 }, { f: 72, v: 28 }]),
    torsoPitch: [{ f: 0, v: 0 }, { f: 58, v: 0 }, { f: 72, v: 20, ease: "smooth" }],
    rootY: [{ f: 0, v: 0 }, { f: 58, v: 0 }, { f: 72, v: -0.52, ease: "smooth" }],
    headRoll: [{ f: 0, v: 6 }, { f: 26, v: -6, ease: "sine" }, { f: 50, v: 6, ease: "sine" }, { f: 72, v: 0, ease: "smooth" }],
  },
});

clips.add("backflipAir", {
  tracks: {
    // Use with at: -10 (shot f=0..39 -> clip f=10..49)
    ...both("hipPitch", [{ f: 0, v: 40 }, { f: 10, v: 40 }, { f: 15, v: 0, ease: "snap" }, { f: 24, v: 78, ease: "smooth" }, { f: 34, v: 64, ease: "smooth" }, { f: 40, v: 34, ease: "snap" }, { f: 48, v: 0, ease: "smooth" }]),
    ...both("knee", [{ f: 0, v: 64 }, { f: 10, v: 64 }, { f: 15, v: 6, ease: "snap" }, { f: 24, v: 96, ease: "smooth" }, { f: 34, v: 74, ease: "smooth" }, { f: 40, v: 52, ease: "snap" }, { f: 48, v: 0, ease: "smooth" }]),
    ...both("shoulderPitch", [{ f: 0, v: -38 }, { f: 10, v: -38 }, { f: 15, v: 162, ease: "snap" }, { f: 25, v: 82, ease: "smooth" }, { f: 36, v: 112, ease: "smooth" }, { f: 42, v: 28, ease: "smooth" }, { f: 48, v: 8, ease: "smooth" }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }, { f: 15, v: 26, ease: "snap" }, { f: 25, v: 16 }, { f: 40, v: 34, ease: "smooth" }, { f: 48, v: 12, ease: "smooth" }]),
    ...both("elbow", [{ f: 0, v: 28 }, { f: 15, v: 14 }, { f: 25, v: 82, ease: "smooth" }, { f: 40, v: 30, ease: "smooth" }, { f: 48, v: 16 }]),
    torsoPitch: [{ f: 0, v: 20 }, { f: 10, v: 20 }, { f: 16, v: -10, ease: "snap" }, { f: 26, v: 16, ease: "smooth" }, { f: 40, v: 14, ease: "smooth" }, { f: 48, v: 0, ease: "smooth" }],
    rootY: [{ f: 0, v: -0.52 }, { f: 10, v: -0.52 }, { f: 15, v: 0, ease: "snap" }, { f: 37, v: 0 }, { f: 41, v: -0.34, ease: "snap" }, { f: 48, v: 0, ease: "smooth" }],
    headPitch: [{ f: 0, v: -8 }, { f: 15, v: -14 }, { f: 40, v: 4 }, { f: 48, v: 0 }],
  },
});

clips.add("bragCelebrate", {
  tracks: {
    // Use with at: -10 (shot f=0..36 -> clip f=10..46). Keeps headPitch near 1 deg so bangs never cover eyes!
    ...both("shoulderPitch", [{ f: 0, v: 158 }, { f: 24, v: 162, ease: "sine" }, { f: 32, v: -10, ease: "backOut" }, { f: 46, v: -10 }]),
    ...both("shoulderRoll", [{ f: 0, v: 28 }, { f: 24, v: 32, ease: "sine" }, { f: 32, v: 22, ease: "backOut" }, { f: 46, v: 22 }]),
    ...both("armTwist", [{ f: 0, v: 0 }, { f: 24, v: 0 }, { f: 32, v: 64, ease: "snap" }, { f: 46, v: 64 }]),
    ...both("elbow", [{ f: 0, v: 18 }, { f: 24, v: 16 }, { f: 32, v: 58, ease: "backOut" }, { f: 46, v: 58 }]),
    chestPitch: [{ f: 0, v: -3 }, { f: 24, v: -4 }, { f: 34, v: -6, ease: "smooth" }, { f: 46, v: -5 }],
    headPitch: [{ f: 0, v: 1 }, { f: 46, v: 1 }],
    headRoll: [{ f: 0, v: -4 }, { f: 24, v: 2, ease: "sine" }, { f: 34, v: 5, ease: "smooth" }, { f: 46, v: 5 }],
    rootY: [{ f: 0, v: 0 }, { f: 16, v: 0.14, ease: "sine" }, { f: 24, v: 0, ease: "sine" }, { f: 46, v: 0 }],
  },
});

clips.add("kioskReach", {
  tracks: {
    // Use with at: -10 (shot f=0..84 -> clip f=10..94)
    "R.shoulderPitch": [{ f: 0, v: 10 }, { f: 34, v: 12 }, { f: 48, v: 88, ease: "backOut" }, { f: 76, v: 78, ease: "smooth" }, { f: 94, v: 64, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 10 }, { f: 34, v: 12 }, { f: 48, v: 22, ease: "smooth" }, { f: 94, v: 28, ease: "smooth" }],
    "R.elbow": [{ f: 0, v: 22 }, { f: 34, v: 24 }, { f: 48, v: 18, ease: "smooth" }, { f: 94, v: 26 }],
    "L.shoulderPitch": [{ f: 0, v: 10 }, { f: 34, v: 14 }, { f: 48, v: 46, ease: "backOut" }, { f: 94, v: 32, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 10 }, { f: 48, v: 26, ease: "smooth" }, { f: 94, v: 20 }],
    "L.elbow": [{ f: 0, v: 22 }, { f: 48, v: 54, ease: "smooth" }, { f: 94, v: 42 }],
    torsoPitch: [{ f: 0, v: 0 }, { f: 34, v: 2 }, { f: 48, v: -8, ease: "snap" }, { f: 94, v: -4, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 0 }, { f: 48, v: -6, ease: "smooth" }, { f: 76, v: -18, ease: "smooth" }, { f: 94, v: -24, ease: "smooth" }],
    headYaw: [{ f: 0, v: 0 }, { f: 46, v: -10, ease: "smooth" }, { f: 74, v: -28, ease: "smooth" }, { f: 94, v: -36, ease: "smooth" }],
    headRoll: [{ f: 0, v: 4 }, { f: 34, v: -6, ease: "smooth" }, { f: 94, v: -4 }],
  },
});

clips.add("bonelessSlump", {
  tracks: {
    // Use with at: -10 (shot f=0..51 -> clip f=10..61). Pair with squashKeys 0 -> 0.92 at f24..34!
    ...both("hipPitch", [{ f: 0, v: 0 }, { f: 28, v: 0 }, { f: 38, v: 88, ease: "backOut" }, { f: 61, v: 88 }]),
    ...both("knee", [{ f: 0, v: 0 }, { f: 28, v: 12 }, { f: 38, v: 6, ease: "smooth" }, { f: 61, v: 6 }]),
    ...both("shoulderPitch", [{ f: 0, v: 36 }, { f: 20, v: 58, ease: "smooth" }, { f: 28, v: 44, ease: "smooth" }, { f: 38, v: 14, ease: "backOut" }, { f: 61, v: 12 }]),
    ...both("shoulderRoll", [{ f: 0, v: 16 }, { f: 20, v: 10 }, { f: 28, v: 26 }, { f: 38, v: 76, ease: "backOut" }, { f: 61, v: 78 }]),
    ...both("elbow", [{ f: 0, v: 42 }, { f: 20, v: 56 }, { f: 28, v: 40 }, { f: 38, v: 12, ease: "smooth" }, { f: 61, v: 10 }]),
    rootY: [{ f: 0, v: 0 }, { f: 28, v: -0.08 }, { f: 38, v: -1.78, ease: "backOut" }, { f: 44, v: -1.68, ease: "sine" }, { f: 52, v: -1.78, ease: "sine" }, { f: 61, v: -1.78 }],
    headYaw: [{ f: 0, v: -20 }, { f: 18, v: 0, ease: "smooth" }, { f: 61, v: 0 }],
    headPitch: [{ f: 0, v: 2 }, { f: 20, v: 10, ease: "smooth" }, { f: 28, v: 1, ease: "snap" }, { f: 61, v: 1 }],
    headRoll: [{ f: 0, v: 0 }, { f: 28, v: -6 }, { f: 40, v: 6, ease: "backOut" }, { f: 61, v: 4 }],
  },
});

clips.add("bonelessPancake", {
  loop: true, period: 48,
  tracks: {
    ...both("hipPitch", [{ f: 0, v: 88 }]),
    ...both("knee", [{ f: 0, v: 6 }]),
    ...both("shoulderPitch", [{ f: 0, v: 12 }]),
    ...both("shoulderRoll", [{ f: 0, v: 78 }, { f: 24, v: 81, ease: "sine" }, { f: 48, v: 78, ease: "sine" }]),
    ...both("elbow", [{ f: 0, v: 10 }]),
    rootY: [{ f: 0, v: -1.78 }],
    headPitch: [{ f: 0, v: 1 }],
    headRoll: [{ f: 0, v: 4 }, { f: 24, v: 2, ease: "sine" }, { f: 48, v: 4, ease: "sine" }],
  },
});

clips.add("gateAgentCheckin", {
  tracks: {
    // Use with at: -10 (shot f=0..48 -> clip f=10..58). Scans boarding pass & waves skeleton happily toward jetbridge!
    "R.shoulderPitch": [{ f: 0, v: 56 }, { f: 22, v: 64, ease: "smooth" }, { f: 34, v: 82, ease: "backOut" }, { f: 58, v: 76, ease: "smooth" }],
    "R.shoulderRoll": [{ f: 0, v: 10 }, { f: 22, v: 12 }, { f: 34, v: 44, ease: "backOut" }, { f: 58, v: 40 }],
    "R.elbow": [{ f: 0, v: 54 }, { f: 22, v: 48 }, { f: 34, v: 16, ease: "smooth" }, { f: 58, v: 20 }],
    "L.shoulderPitch": [{ f: 0, v: 46 }, { f: 30, v: 32, ease: "smooth" }, { f: 58, v: 24 }],
    "L.shoulderRoll": [{ f: 0, v: 14 }],
    "L.elbow": [{ f: 0, v: 58 }, { f: 34, v: 38, ease: "smooth" }],
    headPitch: [{ f: 0, v: 6 }, { f: 24, v: 14, ease: "sine" }, { f: 34, v: 2, ease: "smooth" }, { f: 58, v: 2 }],
    headYaw: [{ f: 0, v: 6 }, { f: 34, v: -14, ease: "smooth" }, { f: 58, v: -18 }],
  },
});

// ---- funny-my-precious: Brian & Nana in BIG DEAL MART & on top of the red SUV ----
// S1: Brian glances unimpressed at the dangling Halloween pumpkin keychain on his left (+X in world / viewer right),
// then recoils slightly with scrunched shoulders & tilted head ("Ewww!") — use with at: -10!
clips.add("ewRecoil", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 28, v: 0 }, { f: 36, v: -7, ease: "backOut" }, { f: 64, v: -5, ease: "sine" }],
    chestYaw: [{ f: 0, v: 4 }, { f: 28, v: 4 }, { f: 36, v: -10, ease: "backOut" }, { f: 64, v: -8 }],
    headYaw: [{ f: 0, v: 12 }, { f: 28, v: 12 }, { f: 35, v: -14, ease: "backOut" }, { f: 64, v: -11 }],
    headPitch: [{ f: 0, v: 2 }, { f: 28, v: 2 }, { f: 36, v: -4, ease: "backOut" }, { f: 64, v: -2 }],
    headRoll: [{ f: 0, v: 0 }, { f: 28, v: 0 }, { f: 36, v: 10, ease: "backOut" }, { f: 64, v: 8 }],
    ...both("shoulderPitch", [{ f: 0, v: 4 }, { f: 28, v: 4 }, { f: 36, v: 26, ease: "backOut" }, { f: 64, v: 22 }]),
    ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 28, v: 6 }, { f: 36, v: 22, ease: "backOut" }, { f: 64, v: 18 }]),
    ...both("elbow", [{ f: 0, v: 16 }, { f: 28, v: 16 }, { f: 36, v: 66, ease: "backOut" }, { f: 64, v: 58 }]),
  },
});

// S2: Brian spots the glowing keychain rack to his right (viewer left), gasps in starry awe, then walks over and hugs it!
clips.add("spotRackAwe", {
  tracks: {
    // Use with at: -10. f 10..28: eyes lock onto rack, hands lift softly in awe
    torsoPitch: [{ f: 0, v: 0 }, { f: 16, v: 4, ease: "smooth" }, { f: 30, v: 8, ease: "smooth" }],
    chestYaw: [{ f: 0, v: 6 }, { f: 22, v: -18, ease: "smooth" }],
    headYaw: [{ f: 0, v: 6 }, { f: 18, v: -26, ease: "backOut" }, { f: 30, v: -24 }],
    headPitch: [{ f: 0, v: 2 }, { f: 20, v: -4, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 10 }, { f: 22, v: 46, ease: "backOut" }]),
    ...both("shoulderRoll", [{ f: 0, v: 10 }, { f: 22, v: 24, ease: "backOut" }]),
    ...both("elbow", [{ f: 0, v: 24 }, { f: 22, v: 64, ease: "backOut" }]),
  },
});

// S2 & S3: Brian wrapping BOTH arms lovingly around the tall metal keychain rack, resting his cheek near the keychains!
clips.add("hugRack", {
  loop: true, period: 36,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 56 }, { f: 18, v: 60, ease: "sine" }, { f: 36, v: 56, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 56 }, { f: 18, v: 60, ease: "sine" }, { f: 36, v: 56, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 18 }]),
    ...both("armTwist", [{ f: 0, v: 58 }]),
    ...both("elbow", [{ f: 0, v: 68 }, { f: 18, v: 74, ease: "sine" }, { f: 36, v: 68, ease: "sine" }]),
    ...both("hipPitch", [{ f: 0, v: 0 }]),
    ...both("knee", [{ f: 0, v: 0 }]),
    torsoPitch: [{ f: 0, v: 6 }, { f: 18, v: 8, ease: "sine" }, { f: 36, v: 6, ease: "sine" }],
    headPitch: [{ f: 0, v: 2 }],
    headRoll: [{ f: 0, v: -6 }, { f: 18, v: -3, ease: "sine" }, { f: 36, v: -6, ease: "sine" }],
    headYaw: [{ f: 0, v: 30 }],
  },
});

// S2: Nana holding the rejected pumpkin keychain out casually, then putting free hand on hip looking unimpressed
clips.add("nanaHoldKeychain", {
  loop: true, period: 48,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 58 }, { f: 24, v: 62, ease: "sine" }, { f: 48, v: 58, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 12 }],
    "R.elbow": [{ f: 0, v: 32 }],
    "L.shoulderPitch": [{ f: 0, v: -10 }],
    "L.shoulderRoll": [{ f: 0, v: 16 }],
    "L.armTwist": [{ f: 0, v: 58 }],
    "L.elbow": [{ f: 0, v: 56 }],
    headPitch: [{ f: 0, v: 3 }],
    headYaw: [{ f: 0, v: 14 }],
  },
});

// S3: Nana grips Brian's shoulders firmly ("We're leaving."), then leans WAY back yanking him away! (use with at: -10!)
clips.add("nanaPullBack", {
  tracks: {
    // f 0..42 (shot f -10..32): hands firmly on Brian's shoulders; f 42..56: hard comic tug backward!
    ...both("shoulderPitch", [{ f: 0, v: 78 }, { f: 42, v: 78 }, { f: 52, v: 92, ease: "snap" }, { f: 76, v: 96, ease: "sine" }, { f: 88, v: 92 }]),
    ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 42, v: 6 }, { f: 52, v: 14, ease: "snap" }]),
    ...both("elbow", [{ f: 0, v: 30 }, { f: 42, v: 30 }, { f: 52, v: 16, ease: "snap" }, { f: 76, v: 24, ease: "sine" }]),
    torsoPitch: [{ f: 0, v: 8 }, { f: 42, v: 8 }, { f: 52, v: -20, ease: "snap" }, { f: 68, v: -25, ease: "sine" }, { f: 88, v: -22 }],
    headPitch: [{ f: 0, v: 4 }, { f: 42, v: 4 }, { f: 52, v: 10, ease: "snap" }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 28, ease: "snap" }],
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: -20, ease: "snap" }],
    "L.knee": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 22, ease: "snap" }],
    "R.knee": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 16, ease: "snap" }],
  },
});

// S3: Brian clinging stubbornly to the keychain rack as Nana pulls him & the whole rack tilts off the floor! (use with at: -10!)
clips.add("brianClingTug", {
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 56 }, { f: 42, v: 56 }, { f: 52, v: 62, ease: "snap" }, { f: 88, v: 60 }]),
    ...both("shoulderRoll", [{ f: 0, v: 18 }, { f: 42, v: 18 }, { f: 52, v: 14, ease: "snap" }]),
    ...both("armTwist", [{ f: 0, v: 58 }, { f: 42, v: 58 }, { f: 52, v: 66, ease: "snap" }]),
    ...both("elbow", [{ f: 0, v: 68 }, { f: 42, v: 68 }, { f: 52, v: 74, ease: "snap" }]),
    torsoPitch: [{ f: 0, v: 6 }, { f: 42, v: 6 }, { f: 52, v: -12, ease: "snap" }, { f: 70, v: -16, ease: "sine" }, { f: 88, v: -14 }],
    headYaw: [{ f: 0, v: 26 }, { f: 32, v: 32, ease: "smooth" }, { f: 46, v: 40, ease: "snap" }, { f: 88, v: 36 }],
    headPitch: [{ f: 0, v: 2 }, { f: 42, v: 2 }, { f: 52, v: -8, ease: "snap" }, { f: 88, v: -6 }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 24, ease: "snap" }],
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: -14, ease: "snap" }],
    "L.knee": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 32, ease: "snap" }],
    "R.knee": [{ f: 0, v: 0 }, { f: 42, v: 0 }, { f: 52, v: 16, ease: "snap" }],
  },
});

// S4: Nana driving the red SUV with both hands on the steering wheel looking utterly exhausted/defeated!
clips.add("driveTired", {
  loop: true, period: 36,
  tracks: {
    rootY: [{ f: 0, v: -0.68 }],
    ...both("hipPitch", [{ f: 0, v: 88 }]),
    ...both("knee", [{ f: 0, v: 78 }]),
    ...both("shoulderPitch", [{ f: 0, v: 62 }, { f: 18, v: 64, ease: "sine" }, { f: 36, v: 62, ease: "sine" }]),
    ...both("shoulderRoll", [{ f: 0, v: -12 }]),
    ...both("armTwist", [{ f: 0, v: 42 }]),
    ...both("elbow", [{ f: 0, v: 38 }]),
    torsoPitch: [{ f: 0, v: 4 }],
    headPitch: [{ f: 0, v: 3 }, { f: 18, v: 5, ease: "sine" }, { f: 36, v: 3, ease: "sine" }],
  },
});

// S4: Brian riding belly-down on top of the horizontal keychain rack strapped to the red SUV roof!
// On `roofBrian` anchor (+82 deg X pitch), negative headPitch lifts Brian's face UP to look cleanly forward!
clips.add("roofHugRide", {
  loop: true, period: 28,
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 76 }, { f: 14, v: 82, ease: "sine" }, { f: 28, v: 76, ease: "sine" }]),
    ...both("shoulderRoll", [{ f: 0, v: 16 }]),
    ...both("armTwist", [{ f: 0, v: 48 }]),
    ...both("elbow", [{ f: 0, v: 64 }, { f: 14, v: 70, ease: "sine" }, { f: 28, v: 64, ease: "sine" }]),
    "L.hipPitch": [{ f: 0, v: -4 }, { f: 14, v: 6, ease: "sine" }, { f: 28, v: -4, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: 6 }, { f: 14, v: -4, ease: "sine" }, { f: 28, v: 6, ease: "sine" }],
    "L.knee": [{ f: 0, v: 32 }, { f: 14, v: 52, ease: "sine" }, { f: 28, v: 32, ease: "sine" }],
    "R.knee": [{ f: 0, v: 52 }, { f: 14, v: 32, ease: "sine" }, { f: 28, v: 52, ease: "sine" }],
    torsoPitch: [{ f: 0, v: -8 }],
    headPitch: [{ f: 0, v: -62 }, { f: 14, v: -58, ease: "sine" }, { f: 28, v: -62, ease: "sine" }],
    headRoll: [{ f: 0, v: -4 }, { f: 14, v: 4, ease: "sine" }, { f: 28, v: -4, ease: "sine" }],
  },
});

// S5: Tight close-up on Brian gently stroking/petting the keychains on the moving SUV roof ("My... precious...")!
clips.add("roofPetPrecious", {
  loop: true, period: 44,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 84 }, { f: 14, v: 98, ease: "sine" }, { f: 28, v: 82, ease: "sine" }, { f: 44, v: 84, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 10 }, { f: 22, v: 18, ease: "sine" }, { f: 44, v: 10, ease: "sine" }],
    "R.armTwist": [{ f: 0, v: 42 }],
    "R.elbow": [{ f: 0, v: 46 }, { f: 14, v: 34, ease: "sine" }, { f: 28, v: 62, ease: "sine" }, { f: 44, v: 46, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 80 }, { f: 22, v: 86, ease: "sine" }, { f: 44, v: 80, ease: "sine" }],
    "L.shoulderRoll": [{ f: 0, v: 14 }],
    "L.armTwist": [{ f: 0, v: 48 }],
    "L.elbow": [{ f: 0, v: 58 }, { f: 22, v: 68, ease: "sine" }, { f: 44, v: 58, ease: "sine" }],
    "L.knee": [{ f: 0, v: 26 }],
    "R.knee": [{ f: 0, v: 38 }],
    torsoPitch: [{ f: 0, v: -10 }],
    headPitch: [{ f: 0, v: -64 }, { f: 22, v: -60, ease: "sine" }, { f: 44, v: -64, ease: "sine" }],
    headYaw: [{ f: 0, v: -8 }, { f: 22, v: 6, ease: "sine" }, { f: 44, v: -8, ease: "sine" }],
    headRoll: [{ f: 0, v: -5 }, { f: 22, v: 5, ease: "sine" }, { f: 44, v: -5, ease: "sine" }],
  },
});

// ---- paper_burger (acting from the reference: two hands on the card, a real bite with the head, chewing, showing the card, pulling the poster burger)
const CARD_CHEST = [62, -8, 30, 82], CARD_MOUTH = [94, -12, 40, 118], CARD_SHOW = [72, -10, 28, 66], REACH_UP = [100, -4, 8, 14], PULL_BACK = [64, -8, 18, 78];
const sm = (a: [number, number][]) => a.map(([f, v]) => ({ f, v, ease: "smooth" as const }));
clips.add("burgerBite", { tracks: { ...armPoses([[0, CARD_CHEST], [6, CARD_CHEST], [14, CARD_MOUTH], [19, CARD_MOUTH], [28, CARD_CHEST], [39, CARD_CHEST]]),
  headPitch: sm([[0, 0], [8, -5], [14, 16], [18, 16], [23, -2], [32, 3], [39, 2]]), headRoll: sm([[0, 0], [11, -9], [18, -9], [26, 0]]), torsoPitch: sm([[0, 0], [12, 7], [18, 7], [26, 0]]) } });
clips.add("burgerChew", { tracks: { ...armPoses([[0, CARD_CHEST]]),
  headPitch: [{ f: 0, v: 4 }, { f: 3, v: 7, ease: "sine" }, { f: 6, v: 3, ease: "sine" }, { f: 9, v: 7, ease: "sine" }, { f: 12, v: 3, ease: "sine" }, { f: 15, v: 7, ease: "sine" }, { f: 18, v: 3, ease: "sine" }, { f: 23, v: 5, ease: "sine" }],
  headRoll: [{ f: 0, v: -4 }, { f: 12, v: 4, ease: "sine" }, { f: 23, v: -3, ease: "sine" }] } });
clips.add("burgerShow", { tracks: { ...armPoses([[0, CARD_SHOW], [10, CARD_SHOW], [18, CARD_SHOW]]), headPitch: sm([[0, 12], [18, 10]]), torsoPitch: sm([[0, 4], [18, 6]]) } });
clips.add("burgerEyeSide", { tracks: { ...armPoses([[0, CARD_CHEST]]), headYaw: sm([[0, 0], [8, 0], [16, 34], [22, 34]]), headRoll: sm([[0, 0], [16, -4]]), headPitch: sm([[0, 2], [16, -1]]) } });
clips.add("burgerPull", { tracks: { ...armPoses([[0, REACH_UP], [10, REACH_UP], [24, PULL_BACK], [27, PULL_BACK]]), torsoPitch: sm([[0, 6], [10, 8], [24, -8], [27, -6]]), headPitch: sm([[0, 0], [24, -6]]) } });
clips.add("burgerPat", { tracks: { ...armPoses([[0, [30, -8, 20, 30]], [6, [64, -8, 20, 36]], [10, [78, -8, 20, 36]], [14, [64, -8, 20, 36]], [18, [78, -8, 20, 36]], [24, [40, -8, 20, 30]]], ["R"]),
  "L.shoulderPitch": sm([[0, 0], [8, 22]]), "L.elbow": sm([[0, 10], [8, 70]]), headRoll: sm([[0, 0], [10, 5]]) } });

// ---- paper_burger v4: ONE continuous acting take (frames count from the start of the first shot; later shots start the clip with a negative `at`)
// the burger is held low with both hands, lifted to the mouth, bitten once at ~f25 (original audio crunch 4.3 s), lowered, chewed (loud chew f66-76), eyes slide to the poster ~f85-100
const BH = [56, -10, 30, 84], BMOUTH = [98, -12, 40, 122], BLOW = [52, -10, 30, 78];
clips.add("burgerSeq", { tracks: { ...armPoses([[0, BH], [9, BH], [21, BMOUTH], [27, BMOUTH], [38, BH], [100, BH], [112, BLOW]]),
  headPitch: sm([[0, 14], [9, 12], [14, -6], [22, -6], [27, 15], [34, 4], [40, 6], [62, 5], [66, 9], [70, 4], [74, 9], [78, 5], [100, 4]]),
  headRoll: sm([[0, 0], [10, 0], [18, -8], [27, -8], [36, 0], [66, 3], [72, -3], [78, 2], [90, 0], [100, -4]]),
  headYaw: sm([[0, 0], [80, 0], [90, 30], [112, 30]]),
  torsoPitch: sm([[0, 2], [12, -3], [24, 8], [34, 0], [100, 0]]) } });

// paper_burger v4: S10, he turns to the giant burger next to him and bites it (original at ~12.4-12.6 s = local f43-50 of the last shot)
clips.add("burgerGiantBite", { tracks: { ...armPoses([[0, [4, -6, 20, 14]]]),
  headYaw: sm([[0, 0], [38, 0], [44, 12], [49, 12], [56, 0]]),
  headPitch: sm([[0, 2], [38, 2], [44, 22], [48, 34], [51, 18], [55, 10], [58, 16], [61, 8], [64, 14], [68, 6], [76, 2]]),
  headRoll: sm([[0, 0], [40, 0], [46, -2], [56, 0]]),
  torsoPitch: sm([[0, 0], [38, 0], [46, 14], [49, 11], [53, 6], [60, 0]]) } });
