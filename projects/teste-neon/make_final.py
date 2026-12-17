"""Generator v2 for projects/teste-neon (Funny Remix: Donkey & Carrot Sonic Bray).
Upgrades in v2:
- `barnNeon`: volumetric sunbeams, floating dust motes, swaying Edison/red lights, spinning fan,
  brass lantern, rustic sign, rope & horseshoe, sculpted hay stack, tipping wheelbarrow on blast.
- `donkeyNeon` & `carrotNeon`: Pixar-inspired sculpted donkey with shaggy forelock, rosy nose,
  dynamic eye-pupil tracking, flaring nostrils, puffing cheeks, plush ears + sleek natural carrot.
- `neonClips`: real knee-bent bouncy walk/run/sprint, NO ugly blocky finger, Disney startle jump,
  juicy slip tumble, alive shocked breathing & chomp flinch.
- Rich golden afternoon cinematic lighting & contrast.
Usage (from empire-studio folder):
  python -I projects/teste-neon/make_final.py
  python -I projects/teste-neon/make_final.py --board
"""
import copy
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(D, "..", ".."))
studio_cast = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))

# Brian ALWAYS keeps his official purple ES varsity jacket, backwards cap & hair
cast = {
    "brian": copy.deepcopy(studio_cast["brian"]),
    "nana": copy.deepcopy(studio_cast["nana"]),
    "josh": copy.deepcopy(studio_cast["josh"]),
}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=2)

# Cinematic warm golden-afternoon barn lighting with crisp shadow contrast & warm glow
LOOK = "BACKYARD_DAY"
LOOK_O = {
    "lights": {
        "hemi": {"sky": "#f7ead6", "ground": "#5c4836", "intensity": 1.06},
        "key": {"color": "#ffe2b2", "intensity": 2.45, "from": [-0.42, 0.76, 0.56], "shadow": True},
    },
    "fog": {"color": "#dfcaa4", "density": 0.0014},
    "post": {
        "bloom": {"strength": 0.15, "radius": 0.48, "threshold": 0.96},
        "ao": {"radius": 1.05, "intensity": 1.05},
        "grade": {
            "saturation": 1.14,
            "contrast": 1.06,
            "lift": [0.001, 0.0, -0.003],
            "gain": [1.03, 1.0, 0.95],
            "gamma": 1.0,
            "vignette": 0,
        },
    },
}

SHADOW_STALL = {"focus": [3.5, 2.8, 1.5], "extent": 26}
SHADOW_EXIT = {"focus": [-0.5, 2.5, -17.5], "extent": 26}

MINI_SCALE = 0.72
DONKEY_SCALE = 1.24


def cam(keys, fov=46, shake=None):
    c = {"fov": fov, "keys": keys}
    if shake:
        c["shake"] = shake
    return c


def shot(
    id,
    frames,
    actors,
    camera,
    vfx=None,
    gate="closed",
    wind=0.08,
    wb_blast=-1,
    shadow=None,
    look_o=None,
    motion_blur="off",
):
    s = {
        "id": id,
        "frames": frames,
        "set": "barnNeon",
        "setParams": {
            "gate": gate,
            "wheelbarrow": True,
            "wheelbarrowBlastAt": wb_blast,
            "wind": wind,
            "hayPile": True,
            "sunbeams": True,
        },
        "look": LOOK,
        "lookOverrides": look_o or LOOK_O,
        "shadow": shadow or SHADOW_STALL,
        "actors": actors,
        "camera": camera,
        "vfx": vfx or [],
    }
    if motion_blur is not None:
        s["motionBlur"] = motion_blur
    return s


def nana_bg(x=-2.3, z=-21.8, yaw=10, face="bigHappy", clips=None):
    return {
        "character": "nana",
        "pos": [x, z],
        "yaw": yaw,
        "faces": face if isinstance(face, list) else [{"f": 0, "v": face}],
        "clips": clips or [{"clip": "waveHi", "at": -10}],
    }


def josh_bg(x=-0.2, z=-22.5, yaw=6, face="bigHappy", clips=None):
    return {
        "character": "josh",
        "pos": [x, z],
        "scale": 0.78,
        "yaw": yaw,
        "faces": face if isinstance(face, list) else [{"f": 0, "v": face}],
        "clips": clips or [{"clip": "rest", "at": -10}],
    }


def held_carrot(actor_idx=0, hand="L", scale=0.72, offset=None, rot=None, hide_at=None):
    v = {"type": "carrotNeon", "handOf": actor_idx, "hands": hand, "scale": scale}
    if offset is not None:
        v["offset"] = offset
    if rot is not None:
        v["rot"] = rot
    if hide_at is not None:
        v["hideAt"] = hide_at
    return v


shots = []

# ==============================================================================
# SHOT 1 (0.00 - 2.20 s, 66 frames) — Faithful to 0.0 s + NO ugly finger + natural carrot!
# Brian smiles happily, gestures excitedly with open hand toward the stall, bounces on
# bent knees, holds sleek cute carrot tucked naturally in his bent left hand, then steps off!
# ==============================================================================
s1_brian = {
    "character": "brian",
    "pos": [0.85, 6.4],
    "scale": MINI_SCALE,
    "yawKeys": [
        {"f": 0, "v": -14},
        {"f": 18, "v": 20, "ease": "easeOutCubic"},
        {"f": 44, "v": 48, "ease": "easeInOutSine"},
        {"f": 65, "v": 94, "ease": "easeInOutSine"},
    ],
    "path": [
        {"f": 0, "pos": [0.85, 6.4]},
        {"f": 44, "pos": [0.95, 6.2]},
        {"f": 65, "pos": [1.65, 5.0]},
    ],
    "faces": [
        {"f": 0, "v": "amazed"},
        {"f": 10, "v": "bigHappy"},
        {"f": 44, "v": "playful"},
    ],
    "clips": [
        {"clip": "neonExcitedPoint", "at": -10},
        {"clip": "neonRunHappy", "at": 44},
    ],
}
s1_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [{"f": 0, "pos": [8.65, 0, 0.75], "yaw": -90}],
    "neckPitchKeys": [{"f": 0, "v": 8}, {"f": 38, "v": 16}, {"f": 65, "v": 24, "ease": "easeInOutSine"}],
    "headYawKeys": [{"f": 0, "v": -20}, {"f": 45, "v": -32, "ease": "easeInOutSine"}],
    "eyeLookX": [{"f": 0, "v": -14}, {"f": 65, "v": -20}],
    "earKeys": [{"f": 0, "v": 0.12}, {"f": 34, "v": 0.48}, {"f": 65, "v": 0.28}],
    "face": "curious",
}
shots.append(shot(
    "s1_point", 66,
    [s1_brian, nana_bg(), josh_bg()],
    cam([
        {"f": 0, "pos": [0.35, 2.95, 13.5], "target": [1.75, 2.55, 5.6]},
        {"f": 65, "pos": [-0.45, 3.15, 12.2], "target": [2.35, 2.75, 4.4], "ease": "easeInOutSine"},
    ], fov=45),
    vfx=[held_carrot(0, "L", 0.7, [0.02, 0.05, 0.04], [12, 10, -36]), s1_donkey],
))

# ==============================================================================
# SHOT 2 (2.20 - 4.40 s, 66 frames) — Bouncy knee-bent run down the sunlit corridor!
# Brian trots joyfully up to the stall & offers the carrot; adorable donkey leans right out!
# ==============================================================================
s2_brian = {
    "character": "brian",
    "pos": [1.45, 5.0],
    "scale": MINI_SCALE,
    "path": [
        {"f": 0, "pos": [1.45, 5.0]},
        {"f": 28, "pos": [2.45, 1.65]},
        {"f": 35, "pos": [2.6, 1.1]},
        {"f": 65, "pos": [2.6, 1.1]},
    ],
    "yawKeys": [
        {"f": 0, "v": 152},
        {"f": 24, "v": 132, "ease": "easeInOutSine"},
        {"f": 35, "v": 90, "ease": "easeOutCubic"},
        {"f": 65, "v": 90},
    ],
    "faces": [
        {"f": 0, "v": "bigHappy"},
        {"f": 35, "v": "amazed"},
        {"f": 52, "v": "bigHappy"},
    ],
    "clips": [
        {"clip": "neonRunHappy", "at": -10},
        {"clip": "neonOfferCarrot", "at": 34},
    ],
}
s2_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [
        {"f": 0, "pos": [8.9, 0, 0.75], "yaw": -90},
        {"f": 20, "pos": [8.55, 0, 0.75], "yaw": -90, "ease": "easeInOutSine"},
        {"f": 48, "pos": [8.1, 0, 0.75], "yaw": -90, "ease": "backOut"},
        {"f": 65, "pos": [8.1, 0, 0.75], "yaw": -90},
    ],
    "neckPitchKeys": [
        {"f": 0, "v": 8},
        {"f": 20, "v": 14, "ease": "easeInOutSine"},
        {"f": 46, "v": 40, "ease": "backOut"},
        {"f": 65, "v": 42, "ease": "easeInOutSine"},
    ],
    "headPitchKeys": [{"f": 0, "v": 0}, {"f": 46, "v": 14, "ease": "easeOutCubic"}, {"f": 65, "v": 10}],
    "eyeLookY": [{"f": 0, "v": 4}, {"f": 42, "v": 16, "ease": "easeOutCubic"}],
    "jawKeys": [{"f": 0, "v": 0.0}, {"f": 42, "v": 0.06}, {"f": 65, "v": 0.18, "ease": "easeOutCubic"}],
    "earKeys": [{"f": 0, "v": 0.15}, {"f": 38, "v": 0.58, "ease": "backOut"}, {"f": 65, "v": 0.36}],
    "face": [{"f": 0, "v": "curious"}, {"f": 36, "v": "excited"}],
}
shots.append(shot(
    "s2_approach", 66,
    [s2_brian, nana_bg(), josh_bg()],
    cam([
        {"f": 0, "pos": [-2.95, 4.35, 12.4], "target": [2.5, 3.1, 1.2]},
        {"f": 65, "pos": [-2.15, 3.9, 9.6], "target": [3.55, 3.3, 0.8], "ease": "easeInOutSine"},
    ], fov=48),
    vfx=[held_carrot(0, "L", 0.74, [0, 0.08, 0.04], [18, 0, -24]), s2_donkey],
))

# ==============================================================================
# SHOT 3 (4.40 - 6.40 s, 60 frames) — Profile side-angle: INHALE -> 1st BRAY -> STARTLE JUMP!
# Both Brian & donkey cleanly framed; donkey's cheeks puff & nostrils flare before booming bray!
# ==============================================================================
s3_brian = {
    "character": "brian",
    "pos": [2.6, 0.9],
    "scale": MINI_SCALE,
    "yaw": 90,
    "path": [
        {"f": 0, "pos": [2.6, 0.9]},
        {"f": 24, "pos": [2.6, 0.9]},
        {"f": 38, "pos": [1.85, 0.9]},
        {"f": 59, "pos": [1.65, 0.9]},
    ],
    "faces": [
        {"f": 0, "v": "bigHappy"},
        {"f": 12, "v": "uhOh"},
        {"f": 22, "v": "terror"},
    ],
    "clips": [
        {"clip": "neonOfferCarrot", "at": -10},
        {"clip": "neonStartleJump", "at": 22},
    ],
}
s3_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [
        {"f": 0, "pos": [8.1, 0, 0.75], "yaw": -90},
        {"f": 18, "pos": [8.45, 0, 0.75], "yaw": -90, "ease": "easeInOutSine"},
        {"f": 24, "pos": [7.82, 0, 0.75], "yaw": -90, "ease": "backOut"},
        {"f": 59, "pos": [7.82, 0, 0.75], "yaw": -90},
    ],
    "chestPuffKeys": [
        {"f": 0, "v": 0.0},
        {"f": 18, "v": 1.1, "ease": "easeOutCubic"},
        {"f": 23, "v": 0.15, "ease": "snap"},
        {"f": 59, "v": 0.05},
    ],
    "neckPitchKeys": [
        {"f": 0, "v": 40},
        {"f": 18, "v": 12, "ease": "easeInOutSine"},
        {"f": 24, "v": 44, "ease": "snap"},
        {"f": 42, "v": 38, "ease": "easeInOutSine"},
        {"f": 59, "v": 44, "ease": "easeInOutSine"},
    ],
    "headPitchKeys": [
        {"f": 0, "v": 8},
        {"f": 18, "v": -22, "ease": "easeInOutSine"},
        {"f": 24, "v": 10, "ease": "snap"},
        {"f": 59, "v": 6},
    ],
    "eyeLookY": [{"f": 0, "v": 14}, {"f": 22, "v": 4}],
    "jawKeys": [
        {"f": 0, "v": 0.12},
        {"f": 18, "v": 0.02},
        {"f": 23, "v": 1.02, "ease": "backOut"},
        {"f": 38, "v": 0.85, "ease": "easeInOutSine"},
        {"f": 48, "v": 1.02, "ease": "easeInOutSine"},
        {"f": 59, "v": 0.92},
    ],
    "earKeys": [{"f": 0, "v": 0.3}, {"f": 18, "v": -0.3}, {"f": 24, "v": -0.68, "ease": "snap"}, {"f": 59, "v": -0.45}],
    "face": [{"f": 0, "v": "excited"}, {"f": 22, "v": "bray"}],
}
s3_rings = {
    "type": "soundRings",
    "keys": [{"f": 22, "pos": [4.55, 3.85, 0.75]}, {"f": 59, "pos": [3.8, 3.6, 0.75]}],
    "from": 22,
    "to": 57,
    "every": 6,
    "color": "#ffe27a",
}
s3_puffs = {
    "type": "puffs",
    "keys": [{"f": 22, "pos": [4.4, 0.75]}, {"f": 50, "pos": [1.8, 0.9]}],
    "f0": 22,
    "f1": 46,
    "rate": 0.9,
    "life": 18,
    "y": 3.5,
    "size": 1.35,
    "rise": 0.4,
    "spread": 0.8,
    "opacity": 0.42,
    "color": "#f6ecd8",
}
shots.append(shot(
    "s3_bray1", 60,
    [s3_brian],
    cam([
        {"f": 0, "pos": [2.05, 3.85, 11.7], "target": [3.65, 3.15, 0.8]},
        {"f": 21, "pos": [2.15, 3.85, 11.3], "target": [3.8, 3.2, 0.8], "ease": "easeInOutSine"},
        {"f": 28, "pos": [1.55, 3.85, 12.2], "target": [3.3, 3.15, 0.8], "ease": "easeOutCubic"},
        {"f": 59, "pos": [1.35, 3.8, 12.4], "target": [3.2, 3.15, 0.8], "ease": "easeInOutSine"},
    ], fov=46, shake=[{"f0": 22, "f1": 54, "ampDeg": [0.85, 0.65], "decay": 0.94}]),
    vfx=[held_carrot(0, "L", 0.74, [0, 0.08, 0.04], [18, 0, -24]), s3_donkey, s3_rings, s3_puffs],
    wind=0.22,
))

# ==============================================================================
# SHOT 4 (6.40 - 8.40 s, 60 frames) — High-knee cartoon panic sprint down the sunlit barn!
# ==============================================================================
s4_brian = {
    "character": "brian",
    "pos": [1.2, 0.8],
    "scale": MINI_SCALE,
    "yawKeys": [
        {"f": 0, "v": 90},
        {"f": 8, "v": 182, "ease": "easeOutCubic"},
        {"f": 59, "v": 182},
    ],
    "path": [
        {"f": 0, "pos": [1.2, 0.8]},
        {"f": 8, "pos": [0.7, -0.3]},
        {"f": 59, "pos": [-0.35, -11.8]},
    ],
    "faces": [{"f": 0, "v": "terror"}, {"f": 28, "v": "fright"}],
    "clips": [{"clip": "neonSprintPanic", "at": -10}],
}
s4_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [{"f": 0, "pos": [7.95, 0, 0.75], "yaw": -90}],
    "neckPitchKeys": [{"f": 0, "v": 42}, {"f": 30, "v": 34}, {"f": 59, "v": 42, "ease": "easeInOutSine"}],
    "headYawKeys": [{"f": 0, "v": 0}, {"f": 59, "v": 28, "ease": "easeInOutSine"}],
    "jawKeys": [{"f": 0, "v": 0.95}, {"f": 28, "v": 0.78}, {"f": 59, "v": 0.95}],
    "earKeys": [{"f": 0, "v": -0.4}, {"f": 59, "v": -0.2}],
    "face": "bray",
}
s4_run_dust = {
    "type": "puffs",
    "keys": [{"f": 6, "pos": [0.7, -0.3]}, {"f": 59, "pos": [-0.35, -11.8]}],
    "f0": 8,
    "f1": 56,
    "rate": 0.85,
    "life": 18,
    "y": 0.35,
    "size": 1.1,
    "rise": 0.72,
    "spread": 0.55,
    "opacity": 0.45,
    "color": "#dfcfb6",
}
s4_rings = {
    "type": "soundRings",
    "keys": [{"f": 0, "pos": [4.6, 3.8, 0.75]}, {"f": 59, "pos": [4.4, 3.8, 0.2]}],
    "from": 0,
    "to": 54,
    "every": 8,
    "color": "#ffe27a",
}
shots.append(shot(
    "s4_flee", 60,
    [
        s4_brian,
        nana_bg(face=[{"f": 0, "v": "surprised"}, {"f": 24, "v": "worried"}], clips=[{"clip": "startle", "at": 20}]),
        josh_bg(face="surprised"),
    ],
    cam([
        {"f": 0, "pos": [-1.25, 4.25, 10.4], "target": [0.85, 2.7, -2.5]},
        {"f": 59, "pos": [-0.8, 3.85, 5.2], "target": [-0.2, 2.5, -11.5], "ease": "easeInOutSine"},
    ], fov=50),
    vfx=[held_carrot(0, "L", 0.72, [0, 0.08, 0.04], [18, 0, -24]), s4_donkey, s4_run_dust, s4_rings],
    wind=0.25,
))

# ==============================================================================
# SHOT 5A (8.40 - 9.40 s, 30 f) + SHOT 5B (9.40 - 10.80 s, 42 f) — MEGA SONIC BRAY!
# 5A: Colossal inhale (cheeks & chest puff HUGE, lights begin swaying, gate closed).
# 5B: BOOM! Gate smashes open, WHEELBARROW TIPS & SLIDES, string lights & lantern whip,
#     splinters, woodChips, strawBurst, windGust, shockRing & soundRings roar down barn!
# ==============================================================================
s5a_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [
        {"f": 0, "pos": [8.1, 0, 0.75], "yaw": -90},
        {"f": 29, "pos": [8.6, 0, 0.75], "yaw": -90, "ease": "easeInOutSine"},
    ],
    "chestPuffKeys": [
        {"f": 0, "v": 0.1},
        {"f": 24, "v": 1.4, "ease": "easeOutCubic"},
        {"f": 29, "v": 1.48},
    ],
    "neckPitchKeys": [{"f": 0, "v": 34}, {"f": 25, "v": 4, "ease": "easeInOutSine"}, {"f": 29, "v": 2}],
    "headPitchKeys": [{"f": 0, "v": 4}, {"f": 26, "v": -28, "ease": "easeInOutSine"}, {"f": 29, "v": -30}],
    "jawKeys": [{"f": 0, "v": 0.35}, {"f": 14, "v": 0.04}, {"f": 29, "v": 0.02}],
    "earKeys": [{"f": 0, "v": -0.2}, {"f": 26, "v": 0.65, "ease": "easeOutCubic"}],
    "face": "excited",
}
s5a_brian = {
    "character": "brian",
    "pos": [-0.35, -11.8],
    "scale": MINI_SCALE,
    "yaw": 182,
    "path": [{"f": 0, "pos": [-0.35, -11.8]}, {"f": 29, "pos": [-0.4, -13.4]}],
    "faces": [{"f": 0, "v": "fright"}],
    "clips": [{"clip": "neonSprintPanic", "at": -10}],
}
s5a_suck_dust = {
    "type": "puffs",
    "keys": [{"f": 0, "pos": [4.5, 0.75]}, {"f": 26, "pos": [6.3, 0.75]}],
    "f0": 4,
    "f1": 27,
    "rate": 1.15,
    "life": 14,
    "y": 3.4,
    "size": 1.3,
    "rise": 0.3,
    "spread": 1.4,
    "opacity": 0.4,
    "color": "#e8d9be",
}
shots.append(shot(
    "s5a_charge", 30,
    [s5a_brian, nana_bg(face="worried", clips=[{"clip": "scared", "at": -10}]), josh_bg(face="worried")],
    cam([
        {"f": 0, "pos": [-3.6, 4.2, 9.8], "target": [5.4, 3.45, 0.8]},
        {"f": 29, "pos": [-3.1, 4.1, 8.8], "target": [5.7, 3.55, 0.8], "ease": "easeInOutSine"},
    ], fov=48, shake=[{"f0": 12, "f1": 29, "ampDeg": [0.38, 0.34]}]),
    vfx=[held_carrot(0, "L", 0.72, [0, 0.08, 0.04]), s5a_donkey, s5a_suck_dust],
    gate="closed",
    wind=0.22,
))

s5b_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [
        {"f": 0, "pos": [8.4, 0, 0.75], "yaw": -90},
        {"f": 7, "pos": [7.2, 0, 0.75], "yaw": -90, "ease": "snap"},
        {"f": 41, "pos": [6.8, 0, 0.75], "yaw": -96, "ease": "easeOutCubic"},
    ],
    "chestPuffKeys": [{"f": 0, "v": 1.48}, {"f": 8, "v": 0.05, "ease": "snap"}, {"f": 41, "v": 0.0}],
    "neckPitchKeys": [{"f": 0, "v": 4}, {"f": 5, "v": 48, "ease": "snap"}, {"f": 24, "v": 42}, {"f": 41, "v": 46}],
    "headPitchKeys": [{"f": 0, "v": -26}, {"f": 5, "v": 12, "ease": "snap"}, {"f": 41, "v": 8}],
    "jawKeys": [{"f": 0, "v": 0.15}, {"f": 4, "v": 1.15, "ease": "backOut"}, {"f": 20, "v": 1.0}, {"f": 41, "v": 1.1}],
    "earKeys": [{"f": 0, "v": 0.5}, {"f": 4, "v": -0.85, "ease": "snap"}, {"f": 41, "v": -0.65}],
    "kickKeys": [{"f": 0, "v": 0.0}, {"f": 6, "v": 0.55, "ease": "backOut"}, {"f": 18, "v": 0.0, "ease": "easeOutCubic"}],
    "face": "bray",
}
s5b_brian = {
    "character": "brian",
    "pos": [-0.4, -13.4],
    "scale": MINI_SCALE,
    "yaw": 182,
    "path": [{"f": 0, "pos": [-0.4, -13.4]}, {"f": 41, "pos": [-0.45, -15.6]}],
    "faces": [{"f": 0, "v": "terror"}],
    "clips": [{"clip": "neonSprintPanic", "at": -10}],
}
s5b_vfx = [
    held_carrot(0, "L", 0.72, [0, 0.08, 0.04]),
    s5b_donkey,
    {"type": "shockRing", "pos": [4.9, 3.65, 0.75], "t0": 0, "radius": 6.8},
    {
        "type": "soundRings",
        "keys": [{"f": 0, "pos": [4.8, 3.65, 0.75]}, {"f": 41, "pos": [1.8, 3.2, -2.5]}],
        "from": 0,
        "to": 38,
        "every": 4,
        "color": "#fff2a8",
    },
    {
        "type": "splinters",
        "pos": [6.1, 2.2, 0.75],
        "spread": [0.9, 1.8, 4.6],
        "n": 46,
        "f0": 0,
        "up": 0.42,
        "out": 0.34,
    },
    {
        "type": "woodChips",
        "keys": [{"f": 0, "pos": [5.8, 0.75]}, {"f": 14, "pos": [2.2, -0.5]}],
        "f0": 0,
        "f1": 14,
        "rate": 4.2,
        "power": 1.6,
    },
    {"type": "strawBurst", "pos": [6.4, 2.1, 0.75], "count": 250, "t0": 0},
    {
        "type": "windGust",
        "pos": [4.8, 3.2, 1.0],
        "dir": [-0.48, 0.0, -0.88],
        "size": [14, 7.5, 9],
        "power": [{"f": 0, "v": 0.6}, {"f": 5, "v": 2.5}, {"f": 32, "v": 1.8}, {"f": 41, "v": 1.3}],
        "lines": 14,
        "n": 95,
    },
]
shots.append(shot(
    "s5b_sonic", 42,
    [s5b_brian, nana_bg(face="hollowShock", clips=[{"clip": "coverHead", "at": 2}]), josh_bg(face="terror", clips=[{"clip": "coverHead", "at": 3}])],
    cam([
        {"f": 0, "pos": [-3.1, 4.1, 8.8], "target": [5.7, 3.55, 0.8]},
        {"f": 14, "pos": [-4.4, 4.35, 10.9], "target": [4.2, 3.3, 0.4], "ease": "easeOutCubic"},
        {"f": 41, "pos": [-4.8, 4.45, 11.8], "target": [3.4, 3.15, -0.4], "ease": "easeInOutSine"},
    ], fov=52, shake=[{"f0": 0, "f1": 24, "ampDeg": [1.35, 1.05], "decay": 0.9}]),
    vfx=s5b_vfx,
    gate="broken",
    wind=1.0,
    wb_blast=0,
))

# ==============================================================================
# SHOT 6 (10.80 - 12.60 s, 54 frames) — Brian tumbles into sculpted hay stack + Happy Donkey trots up!
# ==============================================================================
s6_brian = {
    "character": "brian",
    "pos": [-0.45, -14.2],
    "scale": MINI_SCALE,
    "yaw": 180,
    "path": [
        {"f": 0, "pos": [-0.45, -14.2], "y": 0.95},
        {"f": 12, "pos": [-0.5, -17.3], "y": 1.02},
        {"f": 20, "pos": [-0.5, -18.3], "y": 0.95},
        {"f": 53, "pos": [-0.5, -18.3], "y": 0.95},
    ],
    "faces": [
        {"f": 0, "v": "terror"},
        {"f": 18, "v": "hollowShock"},
        {"f": 38, "v": "surprised"},
    ],
    "clips": [
        {"clip": "neonSlipTumble", "at": 0},
        {"clip": "neonSitShock", "at": 23},
    ],
}
s6_donkey = {
    "type": "donkeyNeon",
    "scale": DONKEY_SCALE,
    "keys": [
        {"f": 0, "pos": [4.8, 0, -1.5], "yaw": -160},
        {"f": 18, "pos": [2.4, 0, -6.5], "yaw": -166, "ease": "easeInOutSine"},
        {"f": 53, "pos": [-1.2, 0, -14.2], "yaw": -176, "ease": "easeOutCubic"},
    ],
    "gallop": [{"f": 0, "v": 1.0}, {"f": 42, "v": 0.85}, {"f": 53, "v": 0.35}],
    "neckPitchKeys": [{"f": 0, "v": 16}, {"f": 53, "v": 22}],
    "jawKeys": [{"f": 0, "v": 0.14}, {"f": 53, "v": 0.18}],
    "earKeys": [{"f": 0, "v": 0.45}, {"f": 53, "v": 0.58}],
    "face": "happy",
}
s6_vfx = [
    held_carrot(0, "L", 0.72, [0, 0.08, 0.04], [18, 0, -24]),
    s6_donkey,
    {"type": "strawBurst", "pos": [-0.5, 0.85, -18.1], "count": 200, "t0": 13},
    {
        "type": "windGust",
        "pos": [0.0, 2.5, -11.0],
        "dir": [0.0, 0.0, -1.0],
        "size": [10, 5.5, 10],
        "power": [{"f": 0, "v": 1.8}, {"f": 18, "v": 0.5}, {"f": 30, "v": 0.0}],
        "lines": 8,
        "n": 50,
    },
    {
        "type": "puffs",
        "keys": [{"f": 0, "pos": [4.8, -1.5]}, {"f": 53, "pos": [-1.2, -14.2]}],
        "f0": 4,
        "f1": 50,
        "rate": 0.75,
        "life": 18,
        "y": 0.35,
        "size": 1.1,
        "rise": 0.65,
        "spread": 0.6,
        "opacity": 0.38,
        "color": "#dfd0b8",
    },
]
shots.append(shot(
    "s6_hayland", 54,
    [
        s6_brian,
        nana_bg(x=-4.4, z=-19.8, yaw=28, face="hollowShock", clips=[{"clip": "scared", "at": -10}]),
        josh_bg(x=-3.2, z=-21.2, yaw=18, face="surprised", clips=[{"clip": "startle", "at": 14}]),
    ],
    cam([
        {"f": 0, "pos": [2.2, 2.95, -24.7], "target": [-0.3, 2.38, -15.2]},
        {"f": 53, "pos": [1.4, 2.7, -23.7], "target": [-0.45, 2.42, -16.8], "ease": "easeInOutSine"},
    ], fov=46, shake=[{"f0": 13, "f1": 21, "ampDeg": [0.8, 0.6], "decay": 0.85}]),
    vfx=s6_vfx,
    gate="broken",
    wind=0.45,
    wb_blast=-1,
    shadow=SHADOW_EXIT,
))

# ==============================================================================
# SHOT 7A (12.60 - 13.40 s, 24 f) + SHOT 7B (13.40 - 14.80 s, 42 f) = 2.20 s HELD CLOSE-UP!
# Warm cinema key from lens side (-Z); Brian sits stunned on the hay holding the cute carrot
# naturally at chest-side -> adorable shaggy-forelock donkey leans down looking AT the carrot,
# CHOMPS it cleanly at f=24 -> Brian flinches & widens to `surprised` as donkey looks happily
# at the camera chewing the half-carrot with wiggling ears!
# ==============================================================================
CLOSE_LOOK_O = copy.deepcopy(LOOK_O)
CLOSE_LOOK_O["lights"]["key"] = {"color": "#ffe8c6", "intensity": 1.55, "from": [0.35, 0.58, -0.78], "shadow": True}
CLOSE_LOOK_O["lights"]["hemi"] = {"sky": "#f7ebd8", "ground": "#6e5840", "intensity": 0.98}
CLOSE_LOOK_O["post"]["bloom"] = {"strength": 0.1, "radius": 0.4, "threshold": 0.98}

s7_cam_start = [-0.82, 3.42, -25.45]
s7_cam_mid = [-0.94, 3.42, -25.25]
s7_cam_end = [-1.08, 3.41, -25.00]
s7_tgt = [-1.02, 3.12, -18.0]

s7a_brian = {
    "character": "brian",
    "pos": [-0.22, -18.3],
    "y": 0.95,
    "scale": MINI_SCALE,
    "yaw": 180,
    "look": [0.0, 0.0],
    "faces": [{"f": 0, "v": "hollowShock"}],
    "clips": [{"clip": "neonSitShock", "at": -10}],
}
s7a_donkey = {
    "type": "donkeyNeon",
    "scale": 1.12,
    "keys": [
        {"f": 0, "pos": [-1.96, -0.35, -15.65], "yaw": 176},
        {"f": 20, "pos": [-1.88, -0.4, -16.12], "yaw": 172, "ease": "easeOutCubic"},
        {"f": 23, "pos": [-1.88, -0.4, -16.12], "yaw": 172},
    ],
    "neckPitchKeys": [
        {"f": 0, "v": 34},
        {"f": 16, "v": 50, "ease": "easeInOutSine"},
        {"f": 23, "v": 54, "ease": "snap"},
    ],
    "headYawKeys": [{"f": 0, "v": 8}, {"f": 18, "v": 16, "ease": "easeInOutSine"}, {"f": 23, "v": 14}],
    "headPitchKeys": [{"f": 0, "v": 6}, {"f": 23, "v": 14}],
    "eyeLookY": [{"f": 0, "v": 14}, {"f": 20, "v": 20}],
    "jawKeys": [{"f": 0, "v": 0.14}, {"f": 14, "v": 0.65, "ease": "easeOutCubic"}, {"f": 23, "v": 0.14, "ease": "snap"}],
    "earKeys": [{"f": 0, "v": 0.48}, {"f": 23, "v": 0.68}],
    "face": "happy",
}
shots.append(shot(
    "s7a_close", 24,
    [s7a_brian],
    cam([
        {"f": 0, "pos": s7_cam_start, "target": s7_tgt},
        {"f": 23, "pos": s7_cam_mid, "target": s7_tgt, "ease": "easeInOutSine"},
    ], fov=43),
    vfx=[held_carrot(0, "L", 0.72, [0.02, 0.08, 0.04], [14, 0, -18]), s7a_donkey],
    gate="broken",
    wind=0.1,
    shadow=SHADOW_EXIT,
    look_o=CLOSE_LOOK_O,
))

s7b_brian = {
    "character": "brian",
    "pos": [-0.22, -18.3],
    "y": 0.95,
    "scale": MINI_SCALE,
    "yaw": 180,
    "look": [0.0, -0.02],
    "faces": [{"f": 0, "v": "surprised"}],
    "clips": [{"clip": "neonSitChompReact", "at": 0}],
}
s7b_donkey = {
    "type": "donkeyNeon",
    "scale": 1.12,
    "keys": [{"f": 0, "pos": [-1.88, -0.4, -16.12], "yaw": 172}],
    "neckPitchKeys": [
        {"f": 0, "v": 54},
        {"f": 12, "v": 40, "ease": "backOut"},
        {"f": 41, "v": 38, "ease": "easeInOutSine"},
    ],
    "headYawKeys": [{"f": 0, "v": 14}, {"f": 14, "v": 4, "ease": "easeOutCubic"}, {"f": 41, "v": 2}],
    "headPitchKeys": [{"f": 0, "v": 14}, {"f": 12, "v": 4, "ease": "easeOutCubic"}, {"f": 41, "v": 2}],
    "eyeLookY": [{"f": 0, "v": 14}, {"f": 14, "v": 0, "ease": "easeOutCubic"}],
    "eyeLookX": [{"f": 0, "v": 8}, {"f": 14, "v": 0, "ease": "easeOutCubic"}],
    "earKeys": [{"f": 0, "v": 0.68}, {"f": 20, "v": 0.52}, {"f": 41, "v": 0.74}],
    "chew": True,
    "carrotInMouth": True,
    "face": "derpy",
}
s7b_crumbs = {
    "type": "puffs",
    "keys": [{"f": 0, "pos": [-1.42, -18.4]}, {"f": 18, "pos": [-1.42, -18.4]}],
    "f0": 0,
    "f1": 10,
    "rate": 1.2,
    "life": 16,
    "y": 2.9,
    "size": 0.6,
    "rise": 0.35,
    "spread": 0.35,
    "opacity": 0.55,
    "color": "#f69438",
}
shots.append(shot(
    "s7b_chomp", 42,
    [s7b_brian],
    cam([
        {"f": 0, "pos": s7_cam_mid, "target": s7_tgt},
        {"f": 41, "pos": s7_cam_end, "target": s7_tgt, "ease": "easeInOutSine"},
    ], fov=43, shake=[{"f0": 0, "f1": 6, "ampDeg": [0.42, 0.38], "decay": 0.8}]),
    vfx=[s7b_donkey, s7b_crumbs],
    gate="broken",
    wind=0.06,
    shadow=SHADOW_EXIT,
    look_o=CLOSE_LOOK_O,
))

# Write exact timeline events for mix_audio.py
starts = {}
cursor = 0
for sh in shots:
    starts[sh["id"]] = {"frame": cursor, "sec": round(cursor / 30.0, 4), "frames": sh["frames"]}
    cursor += sh["frames"]

events = {
    "fps": 30,
    "total_frames": cursor,
    "duration_sec": round(cursor / 30.0, 4),
    "shots": starts,
    "cues": {
        "point_pop": round((starts["s1_point"]["frame"] + 12) / 30.0, 4),
        "giggle": round((starts["s1_point"]["frame"] + 20) / 30.0, 4),
        "walk_start": round((starts["s2_approach"]["frame"] + 2) / 30.0, 4),
        "donkey_lean": round((starts["s2_approach"]["frame"] + 26) / 30.0, 4),
        "inhale1": round((starts["s3_bray1"]["frame"] + 3) / 30.0, 4),
        "bray1": round((starts["s3_bray1"]["frame"] + 22) / 30.0, 4),
        "brian_startle": round((starts["s3_bray1"]["frame"] + 23) / 30.0, 4),
        "flee_start": round((starts["s4_flee"]["frame"] + 6) / 30.0, 4),
        "charge_start": round((starts["s5a_charge"]["frame"] + 1) / 30.0, 4),
        "mega_blast": round((starts["s5b_sonic"]["frame"] + 0) / 30.0, 4),
        "hay_land": round((starts["s6_hayland"]["frame"] + 14) / 30.0, 4),
        "trot_start": round((starts["s6_hayland"]["frame"] + 6) / 30.0, 4),
        "chomp": round((starts["s7b_chomp"]["frame"] + 0) / 30.0, 4),
        "happy_mini_bray": round((starts["s7b_chomp"]["frame"] + 14) / 30.0, 4),
    },
}
json.dump(events, open(os.path.join(D, "events.json"), "w", encoding="utf-8"), indent=2)

if "--board" in sys.argv:
    tiles = []
    for sh in shots:
        for u in (0.25, 0.85):
            t = copy.deepcopy(sh)
            t["frames"] = 1
            t["startAt"] = int(round(u * (sh["frames"] - 1)))
            t["id"] = f"{sh['id']}_{t['startAt']}"
            tiles.append(t)
    out_shots = tiles
    out_name = "board.json"
else:
    out_shots = shots
    out_name = "final.json"

payload = {
    "shots": {"fps": 30, "width": 720, "height": 1280, "shots": out_shots, "cast": cast},
    "captions": [],
}
if "--board" not in sys.argv:
    payload["audio"] = "teste_neon_roblox_audio.wav"

json.dump(payload, open(os.path.join(D, out_name), "w", encoding="utf-8"), indent=1)
print(f"wrote {out_name} (v2): {len(out_shots)} shots, {cursor} total frames = {cursor/30:.2f} s")
