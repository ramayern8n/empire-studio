// What an actor does on one frame: layered clips, the talking mouth, blinks and, on the detailed model, soft
// transitions between gestures and a little idle life. Pure function of the frame. The classic avatar behaves as
// it always has.
import type { Avatar } from "../avatar/build";
import type { FaceOpts, Mouth } from "../avatar/faces";
import { evalStep } from "../core/ease";
import { hash01 } from "../core/rng";
import { clips, evalClip, type Pose } from "./clips";

export type Performance = {
  clips?: { clip: string; at: number }[];
  faces?: { f: number; v: string }[];
  talk?: [number, number][];
  blink?: boolean;
  look?: [number, number];
};

const TALK: Mouth[] = ["bigD", "smallD", "o", "smallD"];                    // classic: cycled while a word is spoken, 3 frames each
const SYLLABLES: Mouth[] = ["talkA", "talkE", "o", "smallD", "talkA", "talkE"]; // detailed: picked per syllable, closed in between
const BLEND = 6; // frames a new gesture takes to take over from the one before
const ARM = ["shoulderPitch", "shoulderRoll", "armTwist", "elbow", "thumb", "finger"];
const BODY = ["headPitch", "headYaw", "headRoll", "chestPitch", "chestYaw", "chestRoll"];

/** a new gesture replaces the head, the chest and every channel of each arm it moves; `w` blends it in */
const takeOver = (pose: Pose, next: Pose, w: number) => {
  const keys = new Set([...Object.keys(next), ...BODY]);
  for (const s of ["L", "R"]) if (ARM.some((c) => `${s}.${c}` in next)) for (const c of ARM) keys.add(`${s}.${c}`);
  for (const k of keys) pose[k] = (pose[k] ?? 0) * (1 - w) + (next[k] ?? 0) * w;
};

/** breathing, a slow shift of weight, and a head that moves with the voice */
const idle = (pose: Pose, f: number, seed: number, talking: boolean) => {
  const wave = (period: number, k: number) => Math.sin((f / period) * Math.PI * 2 + hash01(k, seed) * Math.PI * 2);
  const add = (k: string, v: number) => (pose[k] = (pose[k] ?? 0) + v);
  add("chestPitch", 0.7 * wave(84, 1)); add("chestRoll", 0.8 * wave(151, 2)); add("chestYaw", 1.2 * wave(197, 3));
  add("headRoll", 1.3 * wave(113, 4)); add("headYaw", 1.4 * wave(173, 5)); add("headPitch", 0.8 * wave(84, 6));
  for (const s of ["L", "R"]) { add(`${s}.shoulderRoll`, 1.2 * wave(84, 1)); add(`${s}.elbow`, 7 + 2 * wave(97, s === "L" ? 7 : 8)); }
  if (talking) { add("headPitch", 1.6 * wave(17, 9)); add("headRoll", 1.4 * wave(31, 10)); add("chestYaw", 1.1 * wave(43, 11)); }
};

export const perform = (av: Avatar, a: Performance, local: number, seed: number, index: number, timeOf: (c: { clip: string; at: number }) => number = (c) => local - c.at) => {
  const pose: Pose = {};
  const over = (c: { clip: string }) => (clips.get(c.clip).over ? 1 : 0);
  for (const c of [...(a.clips ?? [])].sort((p, q) => over(p) - over(q) || p.at - q.at)) if (local >= c.at) {
    const next = evalClip(c.clip, timeOf(c));
    if (!av.detailed || over(c)) Object.assign(pose, next);
    else { const t = Math.min(1, (local - c.at) / BLEND); takeOver(pose, next, t * t * (3 - 2 * t)); }
  }
  const k = Math.ceil(local); // faces change on whole frames
  const n = (a.talk ?? []).findIndex(([f0, f1]) => k >= f0 && k < f1), word = n < 0 ? undefined : a.talk![n];
  let mouth: Mouth | undefined;
  if (word) {
    const into = k - word[0];
    if (!av.detailed) mouth = TALK[(Math.floor(into / 3) + (word[1] - word[0] > 9 ? 0 : 1)) % TALK.length];
    else {
      const syl = Math.floor(into / 3);
      mouth = word[1] - k <= 1 || (syl % 3 === 2 && into % 3 === 2) ? "talkM" : SYLLABLES[Math.floor(hash01(n * 37 + syl * 13 + 1, seed) * SYLLABLES.length)];
    }
    if (into < 3) pose.headPitch = (pose.headPitch ?? 0) + (av.detailed ? 4 * Math.sin(((into + 1) / 4) * Math.PI) : 4); // a small nod on each word
  }
  const period = 78 + Math.floor(hash01(index * 17 + 3, seed) * 44), off = Math.floor(hash01(index * 29 + 11, seed) * period);
  const blink = a.blink !== false && ((k + off) % period) < 3;
  if (av.detailed) idle(pose, local, seed + index * 53, !!word);
  av.setPose(pose);
  const face: FaceOpts | undefined = mouth || blink || a.look ? { mouth, blink, look: a.look } : undefined;
  av.setExpression(a.faces?.length ? evalStep(a.faces, k) : "neutralTalk", face);
};
