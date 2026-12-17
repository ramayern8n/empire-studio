"""Full 8-shot generator for funny-choco-pool ("Now THAT'S Family Size!").
Writes:
  - projects/funny-choco-pool/cast.json
  - projects/funny-choco-pool/final.json
  - projects/funny-choco-pool/events.json  (exact audio sync timeline)
  - projects/funny-choco-pool/sheet.json   (with --sheet: 8-panel asset & set review sheet)
  - projects/funny-choco-pool/board.json   (with --board: 16-panel 4x4 look board covering all 8 shots)
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
studio = json.loads((ROOT / "data" / "cast.json").read_text(encoding="utf-8"))

FPS = 30

LIVING_LOOK = "CINEMA_LIVING"
LIVING_OVR = {}

POOL_LOOK = "CINEMA_DAY"
POOL_OVR = {}


def make_cast():
    # Exact studio Brian — signature purple ES varsity jacket, backwards cap & detailed hair!
    return {"brian": copy.deepcopy(studio["brian"])}


def F(*pairs):
    return [{"f": f, "v": v} for f, v in pairs]


def C(f, pos, target, ease=None):
    k = {"f": f, "pos": pos, "target": target}
    if ease:
        k["ease"] = ease
    return k


def K(f, pos, rot=None, ease=None):
    d = {"f": f, "pos": pos}
    if rot is not None:
        d["rot"] = rot
    if ease is not None:
        d["ease"] = ease
    return d


def RK(f, rot, ease=None):
    d = {"f": f, "rot": rot}
    if ease is not None:
        d["ease"] = ease
    return d


# Shared submerged giant bag & giant pitcher resting states in pool (matched to reference S5-S8 layout!)
GIANT_BAG_IN_POOL = {
    "type": "chocoBag",
    "scale": 2.55,
    "open": True,
    "pos": [-6.75, -0.35, -1.1],
    "rot": [6, -12, -80],
}

GIANT_PITCHER_IN_POOL = {
    "type": "milkPitcher",
    "scale": 2.75,
    "pos": [6.35, -0.35, -1.25],
    "rot": [6, 16, 76],
}


def build_shots():
    shots = []
    events = {}
    cur = 0

    def add_shot(spec, ev_map):
        nonlocal cur
        shots.append(spec)
        for name, lf in ev_map.items():
            g = cur + lf
            events[name] = {"shot": spec["id"], "local": lf, "global": g, "sec": round(g / FPS, 4)}
        cur += spec["frames"]

    # =========================================================================
    # S1: couch_pour (42 frames = 1.40 s, ref 3.90-5.30 s)
    # Brian sits on leather armchair pouring milk pitcher into red CHOCO BALLS bag!
    # =========================================================================
    add_shot({
        "id": "s1_couch_pour",
        "frames": 42,
        "set": "chocoLivingCinema",
        "setParams": {"chair": True, "plant": True},
        "look": LIVING_LOOK,
        "lookOverrides": LIVING_OVR,
        "shadow": {"focus": [-0.5, 2.8, -0.9], "extent": 12},
        "camera": {
            "fov": 42,
            "keys": [
                C(0, [-1.85, 4.15, 8.35], [-0.45, 2.85, -0.95]),
                C(42, [-1.55, 4.18, 7.65], [-0.35, 2.95, -0.95], "easeInOutSine"),
            ],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, -0.85],
                "y": 0.95,
                "yaw": -10,
                "contactShadow": 0,
                "clips": [{"clip": "couchPour", "at": -10}],
                "faces": F((0, "confident"), (18, "bigHappy")),
                "look": [-0.06, -0.05],
            },
        ],
        "vfx": [
            # Open CHOCO BALLS bag in left hand (aligned directly under pitcher spout!)
            {
                "type": "chocoBag",
                "scale": 0.64,
                "open": True,
                "handOf": 0,
                "hands": "L",
                "offset": [-0.66, -1.06, 0.36],
                "rot": [6, -14, -4],
                "milkKeys": F((0, 0.1), (10, 0.2), (42, 0.92)),
            },
            # White ceramic milk pitcher in right hand: spout cleanly above open bag mouth!
            {
                "type": "milkPitcher",
                "scale": 0.52,
                "handOf": 0,
                "hands": "R",
                "offset": [0.22, 0.22, 0.36],
                "rotKeys": [
                    RK(0, [0, 180, 42]),
                    RK(10, [0, 180, 56], "easeInOutSine"),
                    RK(42, [0, 180, 64], "easeInOutSine"),
                ],
                "pourKeys": F((0, 0.0), (8, 0.0), (14, 1.0), (42, 1.0)),
                "pourLen": 0.68,
                "pourRadius": 0.92,
            },
        ],
    }, {"pour_start": 10})

    # =========================================================================
    # S2: bag_closeup (22 frames = 0.73 s, ref 5.30-6.03 s)
    # Extreme top-down macro close-up inside the open red snack bag!
    # =========================================================================
    add_shot({
        "id": "s2_bag_closeup",
        "frames": 22,
        "set": "chocoLivingCinema",
        "setParams": {"chair": False, "plant": False},
        "look": LIVING_LOOK,
        "lookOverrides": LIVING_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [0, 3.0, 0], "extent": 10},
        "camera": {
            "fov": 46,
            "keys": [
                C(0, [0.0, 9.6, 5.2], [0.0, 2.35, 0.0]),
                C(22, [0.0, 8.8, 4.6], [0.0, 2.45, 0.0], "easeInOutSine"),
            ],
        },
        "actors": [],
        "vfx": [
            {"type": "chocoBagCloseup", "pos": [0.0, 3.0, 0.0]},
        ],
    }, {"macro_pour": 0})

    # =========================================================================
    # S3: gulp_and_idea (70 frames = 2.33 s, ref 6.03-8.37 s)
    # Chugs entire bag -> shocked empty -> shakes upside-down sad -> smug IDEA grin!
    # =========================================================================
    add_shot({
        "id": "s3_gulp_and_idea",
        "frames": 70,
        "set": "chocoLivingCinema",
        "setParams": {"chair": True, "plant": True},
        "look": LIVING_LOOK,
        "lookOverrides": LIVING_OVR,
        "shadow": {"focus": [0, 3.6, -0.8], "extent": 12},
        "camera": {
            "fov": 40,
            "keys": [
                C(0, [-0.15, 4.75, 5.55], [0.0, 4.35, -0.85]),
                C(44, [-0.12, 4.72, 5.25], [0.0, 4.38, -0.85], "easeInOutSine"),
                C(70, [-0.08, 4.75, 4.55], [0.0, 4.52, -0.85], "easeOutSine"),
            ],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, -0.85],
                "y": 0.95,
                "yaw": 2,
                "contactShadow": 0,
                "clips": [{"clip": "couchChug", "at": -10}],
                "faces": F(
                    (0, "bigHappy"),
                    (12, "gulp"),
                    (26, "surprised"),
                    (36, "sad"),
                    (52, "thinking"),
                    (58, "smug"),
                ),
                "look": [0.0, 0.0],
            },
        ],
        "vfx": [
            # Snack bag held in left hand: tilts upside-down directly into Brian's mouth f=0..22, held & shaken empty f=28..52!
            {
                "type": "chocoBag",
                "scale": 0.68,
                "open": True,
                "empty": True,
                "handOf": 0,
                "hands": "L",
                "offsetKeys": [
                    K(0, [-0.15, 0.92, 0.38]),
                    K(20, [-0.18, 0.96, 0.42]),
                    K(28, [-0.08, -0.58, 0.28], ease="easeOutCubic"),
                    K(70, [-0.08, -0.58, 0.28]),
                ],
                "rotKeys": [
                    RK(0, [-12, 8, 128]),
                    RK(20, [-14, 10, 138]),
                    RK(28, [8, 14, -12], "easeOutCubic"),
                    RK(38, [12, 16, 165], "easeInOutSine"),
                    RK(52, [10, 16, 175]),
                    RK(62, [6, 10, -8], "easeInOutSine"),
                ],
                "shake": F((0, 0), (37, 0), (41, 0.14), (50, 0.14), (54, 0)),
            },
        ],
    }, {"gulp": 6, "empty_shock": 26, "shake_empty": 38, "idea_smug": 58})

    # =========================================================================
    # S4: push_giant_bag (62 frames = 2.07 s, ref 8.37-10.43 s)
    # Sunny backyard pool: Brian shoves a GIANT red CHOCO BALLS bag into the turquoise pool!
    # =========================================================================
    add_shot({
        "id": "s4_push_giant_bag",
        "frames": 62,
        "set": "backyardPool",
        "setParams": {"defaultWater": False, "furniture": True},
        "look": POOL_LOOK,
        "lookOverrides": POOL_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [-2.0, 2.0, 0.0], "extent": 28},
        "camera": {
            "fov": 52,
            "keys": [
                C(0, [-14.2, 15.8, 26.8], [-3.8, 1.8, -1.2]),
                C(62, [-12.8, 14.8, 25.0], [-3.2, 1.4, -1.0], "easeInOutSine"),
            ],
            "shake": [{"f0": 36, "f1": 45, "ampDeg": [0.9, 0.7], "mode": "random", "decay": 0.72}],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [-12.4, -1.1],
                "yaw": 90,
                "path": [
                    {"f": 0, "pos": [-12.4, -1.1]},
                    {"f": 22, "pos": [-11.3, -1.1]},
                    {"f": 62, "pos": [-11.3, -1.1]},
                ],
                "clips": [{"clip": "pushHeavy", "at": -10}],
                "faces": F((0, "strain"), (24, "determined"), (40, "smug")),
            },
        ],
        "vfx": [
            # Pool is COMPLETELY EMPTY (dry mosaic tiles)! Giant bag crashes in & spills chocolate balls across the dry pool floor!
            {
                "type": "chocoPoolFill",
                "level": 0.0,
                "milk": 1.0,
                "ballsKeys": F((0, 0.0), (35, 0.0), (62, 0.58)),
            },
            # GIANT red CHOCO BALLS bag standing upright on left coping -> shoved over & tumbles down into EMPTY pool!
            {
                "type": "chocoBag",
                "scale": 2.55,
                "open": True,
                "keys": [
                    K(0, [-8.2, 0.05, -1.1], rot=[0, -12, 0]),
                    K(16, [-8.0, 0.05, -1.1], rot=[0, -12, -12], ease="easeInOutSine"),
                    K(26, [-7.4, -0.25, -1.1], rot=[4, -12, -46], ease="easeInQuad"),
                    K(38, [-6.55, -2.55, -1.1], rot=[6, -12, -84], ease="easeInQuad"),
                    K(45, [-6.55, -2.30, -1.1], rot=[6, -12, -80], ease="easeOutSine"),
                    K(62, [-6.55, -2.48, -1.1], rot=[6, -12, -82], ease="easeInOutSine"),
                ],
            },
            # GIANT white FRESH MILK pitcher already waiting visibly on the far side of the empty pool!
            {
                "type": "milkPitcher",
                "scale": 2.75,
                "pos": [4.8, 0.05, -5.8],
                "rot": [0, 12, 0],
            },
        ],
    }, {"bag_grunt": 6, "bag_splash": 36})

    # =========================================================================
    # S5: push_giant_pitcher (62 frames = 2.07 s, ref 10.43-12.50 s)
    # Brian shoves the GIANT white FRESH MILK pitcher -> whole pool floods with creamy milk & chocolate balls!
    # =========================================================================
    add_shot({
        "id": "s5_push_giant_pitcher",
        "frames": 62,
        "set": "backyardPool",
        "setParams": {"defaultWater": False, "furniture": True},
        "look": POOL_LOOK,
        "lookOverrides": POOL_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [2.0, 2.0, 0.0], "extent": 28},
        "camera": {
            "fov": 52,
            "keys": [
                C(0, [1.5, 15.8, 27.0], [3.6, 1.6, -1.2]),
                C(62, [2.2, 14.8, 25.2], [2.8, 1.2, -1.0], "easeInOutSine"),
            ],
            "shake": [{"f0": 34, "f1": 44, "ampDeg": [1.1, 0.85], "mode": "random", "decay": 0.72}],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [12.4, -1.25],
                "yaw": -90,
                "path": [
                    {"f": 0, "pos": [12.4, -1.25]},
                    {"f": 22, "pos": [11.3, -1.25]},
                    {"f": 62, "pos": [11.3, -1.25]},
                ],
                "clips": [{"clip": "pushHeavy", "at": -10}],
                "faces": F((0, "strain"), (22, "determined"), (38, "bigHappy")),
            },
        ],
        "vfx": [
            # Giant bag starts on empty dry pool floor, then FLOATS UP smoothly as creamy white milk fills the pool!
            {
                "type": "chocoBag",
                "scale": 2.55,
                "open": True,
                "keys": [
                    K(0, [-6.55, -2.48, -1.1], rot=[6, -12, -82]),
                    K(28, [-6.55, -2.48, -1.1], rot=[6, -12, -82]),
                    K(58, [-6.75, -0.35, -1.1], rot=[6, -12, -80], ease="easeInOutSine"),
                ],
            },
            # Pool starts EMPTY with chocolate balls on dry bottom -> creamy white milk RISES from floor to brim & floats all balls!
            {
                "type": "chocoPoolFill",
                "milk": 1.0,
                "levelKeys": F((0, 0.0), (26, 0.0), (58, 1.0)),
                "ballsKeys": F((0, 0.58), (28, 0.62), (60, 1.0)),
                "splashes": [{"at": 34, "pos": [3.5, -1.2, -1.25], "scale": 1.75, "milky": 1, "dur": 28}],
            },
            # GIANT white FRESH MILK pitcher shoved into EMPTY pool -> dumps massive milk waterfall -> floats up with rising milk!
            {
                "type": "milkPitcher",
                "scale": 2.75,
                "keys": [
                    K(0, [8.2, 0.05, -1.25], rot=[0, 16, 0]),
                    K(16, [8.0, 0.05, -1.25], rot=[0, 16, 14], ease="easeInOutSine"),
                    K(26, [7.5, -0.25, -1.25], rot=[4, 16, 48], ease="easeInQuad"),
                    K(36, [6.35, -1.95, -1.25], rot=[6, 16, 80], ease="easeInQuad"),
                    K(58, [6.35, -0.35, -1.25], rot=[6, 16, 76], ease="easeInOutSine"),
                ],
                "pourKeys": F((0, 0), (16, 0), (24, 1.0), (44, 1.0), (54, 0.0)),
                "pourLen": 2.8,
                "pourRadius": 2.4,
            },
        ],
    }, {"pitcher_grunt": 6, "pitcher_splash": 34})

    # =========================================================================
    # S6: donut_cannonball (70 frames = 2.33 s, ref 12.50-14.83 s)
    # Brian wearing pink sprinkled donut floatie leaps off the back edge into the choco-milk pool -> HUGE SPLASH!
    # =========================================================================
    add_shot({
        "id": "s6_donut_cannonball",
        "frames": 70,
        "set": "backyardPool",
        "setParams": {"defaultWater": False, "furniture": True},
        "look": POOL_LOOK,
        "lookOverrides": POOL_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [0, 3.0, 0.0], "extent": 20},
        "camera": {
            "fov": 50,
            "keys": [
                C(0, [0.0, 4.8, 10.6], [0.0, 3.6, -3.6]),
                C(26, [0.0, 6.8, 10.6], [0.0, 5.9, -1.8], "easeOutSine"),
                C(44, [0.0, 3.8, 8.6], [0.0, 1.3, 0.0], "easeInQuad"),
                C(70, [0.0, 3.6, 7.8], [0.0, 1.6, 0.0], "easeOutSine"),
            ],
            "shake": [{"f0": 40, "f1": 52, "ampDeg": [1.6, 1.3], "mode": "random", "decay": 0.7}],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, -4.55],
                "yaw": 0,
                "contactShadow": 0,
                "path": [
                    {"f": 0, "pos": [0.0, -4.55], "y": 0.14},
                    {"f": 14, "pos": [0.0, -4.55], "y": 0.14},
                    {"f": 26, "pos": [0.0, -2.1], "y": 4.4},
                    {"f": 40, "pos": [0.0, 0.0], "y": -2.45},
                    {"f": 52, "pos": [0.0, 0.0], "y": -2.85},
                    {"f": 70, "pos": [0.0, 0.0], "y": -2.18},
                ],
                "clips": [{"clip": "poolJump", "at": -10}],
                "faces": F((0, "bigHappy"), (24, "amazed"), (42, "bigHappy")),
            },
        ],
        "vfx": [
            GIANT_BAG_IN_POOL,
            GIANT_PITCHER_IN_POOL,
            {
                "type": "chocoPoolFill",
                "milk": 1.0,
                "balls": 1.0,
                "clearCenter": [0.0, 0.0, 2.35],
                "splashes": [{"at": 40, "pos": [0.0, -0.35, 0.0], "scale": 1.65, "milky": 1, "dur": 30}],
            },
            # Pink sprinkled donut floatie locked around Brian's waist!
            {"type": "donutFloat", "bodyOf": 0, "offset": [0.0, -1.02, 0.0], "scale": 1.04, "bob": 0.05},
        ],
    }, {"jump_leap": 16, "cannonball_splash": 40})

    # =========================================================================
    # S7: float_snack (68 frames = 2.27 s, ref 14.83-17.10 s)
    # Close-medium shot: Brian bobs happily in pink donut floatie, scoops a chocolate ball, eats it, smirks smugly!
    # =========================================================================
    add_shot({
        "id": "s7_float_snack",
        "frames": 68,
        "set": "backyardPool",
        "setParams": {"defaultWater": False, "furniture": True},
        "look": POOL_LOOK,
        "lookOverrides": POOL_OVR,
        "shadow": {"focus": [0, 1.5, 0], "extent": 16},
        "camera": {
            "fov": 44,
            "keys": [
                C(0, [-1.5, 4.1, 7.6], [0.0, 1.15, 0.0]),
                C(68, [-1.35, 3.95, 7.1], [0.0, 1.25, 0.0], "easeInOutSine"),
            ],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 0.0],
                "y": -2.18,
                "yaw": -10,
                "contactShadow": 0,
                "clips": [{"clip": "donutFloatEat", "at": -10}],
                "faces": F((0, "confident"), (22, "bigHappy"), (28, "yum"), (38, "yumChew"), (50, "smug")),
                "look": [0.0, 0.0],
            },
        ],
        "vfx": [
            GIANT_BAG_IN_POOL,
            GIANT_PITCHER_IN_POOL,
            {
                "type": "chocoPoolFill",
                "milk": 1.0,
                "balls": 1.0,
                "clearCenter": [0.0, 0.0, 2.35],
            },
            {"type": "donutFloat", "bodyOf": 0, "offset": [0.0, -1.02, 0.0], "scale": 1.04, "bob": 0.06},
            # Glossy chocolate ball picked up in right hand f=14..32 -> eaten at f=32!
            {"type": "chocoBallSingle", "handOf": 0, "hands": "R", "showFrom": 14, "hideFrom": 32, "offset": [0.16, 0.16, 0.34], "scale": 1.35},
        ],
    }, {"scoop_ball": 14, "crunch_bite": 30, "smug_hold": 50})

    # =========================================================================
    # S8: family_size_reveal (53 frames = 1.77 s, ref 17.10-18.86 s)
    # Holds Brian's smug reaction briefly then cranes up & pulls back revealing the ENTIRE choco-milk pool!
    # =========================================================================
    add_shot({
        "id": "s8_family_size_reveal",
        "frames": 53,
        "set": "backyardPool",
        "setParams": {"defaultWater": False, "furniture": True},
        "look": POOL_LOOK,
        "lookOverrides": POOL_OVR,
        "shadow": {"focus": [0, 1.5, 0], "extent": 28},
        "camera": {
            "fov": 44,
            "keys": [
                C(0, [-1.35, 3.95, 7.1], [0.0, 1.25, 0.0]),
                C(10, [-1.2, 4.35, 7.6], [0.0, 1.15, 0.0], "easeInOutSine"),
                C(53, [0.0, 18.2, 18.8], [0.0, -0.2, -0.4], "easeOutCubic"),
            ],
        },
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 0.0],
                "y": -2.18,
                "yaw": -4,
                "contactShadow": 0,
                "clips": [{"clip": "donutChill", "at": -20}],
                "faces": F((0, "smug")),
                "talk": [[0, 34]],
                "look": [0.0, 0.0],
            },
        ],
        "vfx": [
            GIANT_BAG_IN_POOL,
            GIANT_PITCHER_IN_POOL,
            {
                "type": "chocoPoolFill",
                "milk": 1.0,
                "balls": 1.0,
                "clearCenter": [0.0, 0.0, 2.35],
            },
            {"type": "donutFloat", "bodyOf": 0, "offset": [0.0, -1.02, 0.0], "scale": 1.04, "bob": 0.06},
        ],
    }, {"family_size_line": 0})

    return shots, events, cur


def build_asset_sheet(cast):
    """8-panel review sheet covering BOTH sets + ALL hero props & liquid/splash VFX (4x2)."""
    tiles = [
        # 1. chocoLiving wide establishing
        {
            "id": "v1_living_wide", "frames": 1, "startAt": 0,
            "set": "chocoLiving", "setParams": {"chair": True, "plant": True},
            "look": LIVING_LOOK, "lookOverrides": LIVING_OVR,
            "shadow": {"focus": [0, 3, -1], "extent": 18},
            "camera": {"fov": 52, "keys": [C(0, [-2.4, 5.2, 10.2], [0.2, 3.6, -2.5])]},
            "actors": [], "vfx": [],
        },
        # 2. chocoLiving hero: Brian seated pouring milk into CHOCO BALLS bag
        {
            "id": "v2_living_brian", "frames": 1, "startAt": 24,
            "set": "chocoLiving", "setParams": {"chair": True, "plant": True},
            "look": LIVING_LOOK, "lookOverrides": LIVING_OVR,
            "shadow": {"focus": [0, 3, -0.8], "extent": 14},
            "camera": {"fov": 44, "keys": [C(0, [-0.5, 4.2, 7.1], [0.0, 3.4, -0.7])]},
            "actors": [{
                "character": "brian", "pos": [0.0, -0.85], "y": 0.95, "yaw": 4, "contactShadow": 0,
                "clips": [{"clip": "couchPour", "at": -10}], "faces": F((0, "smug")), "look": [0.05, -0.25],
            }],
            "vfx": [
                {"type": "chocoBag", "scale": 0.68, "open": True, "handOf": 0, "hands": "L", "offset": [-0.36, -0.82, 0.34], "rot": [6, -14, -4], "milkLevel": 0.65},
                {"type": "milkPitcher", "scale": 0.62, "handOf": 0, "hands": "R", "offset": [0.42, 0.12, 0.44], "rotKeys": [RK(0, [0, 180, 62])], "pourKeys": F((0, 1.0)), "pourLen": 1.85, "pourRadius": 0.85},
            ],
        },
        # 3. Hero props close-up: chocoBag + milkPitcher side by side!
        {
            "id": "v3_hero_props", "frames": 1, "startAt": 0,
            "set": "chocoLiving", "setParams": {"chair": False, "plant": False},
            "look": LIVING_LOOK, "lookOverrides": LIVING_OVR,
            "shadow": {"focus": [0, 2, 0], "extent": 12},
            "camera": {"fov": 40, "keys": [C(0, [0.0, 2.35, 6.8], [0.0, 1.15, 0.0])]},
            "actors": [],
            "vfx": [
                {"type": "chocoBag", "scale": 1.1, "open": True, "pos": [-1.25, 0.02, 0.0], "rot": [0, 10, 0], "milkLevel": 0.45},
                {"type": "milkPitcher", "scale": 1.1, "pos": [1.15, 0.02, 0.0], "rot": [0, -14, 0]},
            ],
        },
        # 4. Macro inside-bag close-up (chocoBagCloseup)
        {
            "id": "v4_bag_macro", "frames": 1, "startAt": 14,
            "set": "chocoLiving", "setParams": {"chair": False, "plant": False},
            "look": LIVING_LOOK, "lookOverrides": LIVING_OVR,
            "shadow": {"focus": [0, 3, 0], "extent": 10},
            "camera": {"fov": 46, "keys": [C(0, [0.0, 9.2, 4.9], [0.0, 2.4, 0.0])]},
            "actors": [],
            "vfx": [{"type": "chocoBagCloseup", "pos": [0.0, 3.0, 0.0]}],
        },
        # 5. backyardPool wide establishing (crystal clear turquoise pool + redwood deck + fence + trees + umbrella)
        {
            "id": "v5_pool_wide", "frames": 1, "startAt": 0,
            "set": "backyardPool", "setParams": {"defaultWater": True, "furniture": True},
            "look": POOL_LOOK, "lookOverrides": POOL_OVR,
            "shadow": {"focus": [0, 1, 0], "extent": 30},
            "camera": {"fov": 50, "keys": [C(0, [-13.5, 13.5, 20.5], [0.0, 0.8, -1.0])]},
            "actors": [], "vfx": [],
        },
        # 6. backyardPool giant scale check: Giant Bag + Giant Pitcher + Brian
        {
            "id": "v6_giant_scale", "frames": 1, "startAt": 0,
            "set": "backyardPool", "setParams": {"defaultWater": True, "furniture": True},
            "look": POOL_LOOK, "lookOverrides": POOL_OVR,
            "shadow": {"focus": [0, 2, 0], "extent": 28},
            "camera": {"fov": 52, "keys": [C(0, [-14.2, 12.6, 23.2], [-5.2, 2.2, -1.0])]},
            "actors": [{"character": "brian", "pos": [-12.1, -1.2], "yaw": 90, "clips": [{"clip": "pushHeavy", "at": -10}], "faces": F((0, "strain"))}],
            "vfx": [
                {"type": "chocoBag", "scale": 2.65, "open": True, "pos": [-8.4, 0.05, -1.2], "rot": [0, -12, 0]},
                {"type": "milkPitcher", "scale": 2.85, "pos": [8.4, 0.05, -1.35], "rot": [0, 18, 0]},
            ],
        },
        # 7. Pink frosted sprinkled donut floatie on Brian close-up
        {
            "id": "v7_donut_float", "frames": 1, "startAt": 12,
            "set": "backyardPool", "setParams": {"defaultWater": False, "furniture": True},
            "look": POOL_LOOK, "lookOverrides": POOL_OVR,
            "shadow": {"focus": [0, 1.5, 0], "extent": 16},
            "camera": {"fov": 44, "keys": [C(0, [-1.5, 4.1, 7.6], [0.0, 1.15, 0.0])]},
            "actors": [{"character": "brian", "pos": [0.0, 0.0], "y": -2.18, "yaw": -8, "contactShadow": 0, "clips": [{"clip": "donutChill", "at": -20}], "faces": F((0, "smug"))}],
            "vfx": [
                GIANT_BAG_IN_POOL, GIANT_PITCHER_IN_POOL,
                {"type": "chocoPoolFill", "milk": 1.0, "balls": 1.0, "clearCenter": [0.0, 0.0, 2.35]},
                {"type": "donutFloat", "bodyOf": 0, "offset": [0.0, -1.02, 0.0], "scale": 1.04, "bob": 0.0},
            ],
        },
        # 8. 3D sculpted white milk splash + choco-milk pool effect check!
        {
            "id": "v8_milk_splash", "frames": 1, "startAt": 46,
            "set": "backyardPool", "setParams": {"defaultWater": False, "furniture": True},
            "look": POOL_LOOK, "lookOverrides": POOL_OVR,
            "shadow": {"focus": [0, 2, 0], "extent": 20},
            "camera": {"fov": 48, "keys": [C(0, [0.0, 4.4, 9.6], [0.0, 1.4, 0.0])]},
            "actors": [{"character": "brian", "pos": [0.0, 0.0], "y": -2.32, "yaw": 0, "contactShadow": 0, "clips": [{"clip": "poolJump", "at": -10}], "faces": F((0, "bigHappy"))}],
            "vfx": [
                GIANT_BAG_IN_POOL, GIANT_PITCHER_IN_POOL,
                {"type": "chocoPoolFill", "milk": 1.0, "balls": 1.0, "clearCenter": [0.0, 0.0, 2.35], "splashes": [{"at": 40, "pos": [0.0, -0.35, 0.0], "scale": 1.65, "milky": 1, "dur": 30}]},
                {"type": "donutFloat", "bodyOf": 0, "offset": [0.0, -1.02, 0.0], "scale": 1.04, "bob": 0.0},
            ],
        },
    ]
    return {"shots": {"fps": FPS, "width": 720, "height": 1280, "shots": tiles, "cast": cast}, "captions": []}


def main():
    cast = make_cast()
    shots, events, total_frames = build_shots()
    (PROJ / "cast.json").write_text(json.dumps(cast, indent=2), encoding="utf-8")
    (PROJ / "events.json").write_text(
        json.dumps({"fps": FPS, "total_frames": total_frames, "total_sec": round(total_frames / FPS, 3), "events": events}, indent=2),
        encoding="utf-8",
    )

    final_doc = {
        "shots": {"fps": FPS, "width": 720, "height": 1280, "shots": shots, "cast": cast},
        "captions": [],
    }
    audio_path = ROOT / "public" / "funny-choco-pool_roblox_audio.wav"
    if audio_path.exists():
        final_doc["audio"] = "funny-choco-pool_roblox_audio.wav"
    (PROJ / "final.json").write_text(json.dumps(final_doc, indent=2), encoding="utf-8")
    print(f"wrote final.json: {len(shots)} shots, {total_frames} frames ({total_frames / FPS:.2f} s)")

    if "--sheet" in sys.argv:
        sheet_doc = build_asset_sheet(cast)
        (PROJ / "sheet.json").write_text(json.dumps(sheet_doc, indent=2), encoding="utf-8")
        print("wrote sheet.json: 8 review panels (4x2)")

    if "--board" in sys.argv:
        # 16 curated frames (2 per shot across all 8 shots, 4x4 grid!)
        picks = [
            (0, 12, "s1_a"), (0, 36, "s1_b"),
            (1, 6, "s2_a"), (1, 18, "s2_b"),
            (2, 12, "s3_chug"), (2, 44, "s3_empty"),
            (2, 64, "s3_idea"), (3, 18, "s4_push"),
            (3, 40, "s4_splash"), (4, 18, "s5_push"),
            (4, 42, "s5_milk"), (5, 26, "s6_leap"),
            (5, 46, "s6_splash"), (6, 26, "s7_eat"),
            (6, 58, "s7_smug"), (7, 48, "s8_reveal"),
        ]
        board_shots = []
        for si, lf, label in picks:
            s = copy.deepcopy(shots[si])
            s["id"] = label
            s["frames"] = 1
            s["startAt"] = lf
            board_shots.append(s)
        board_doc = {"shots": {"fps": FPS, "width": 720, "height": 1280, "shots": board_shots, "cast": cast}, "captions": []}
        (PROJ / "board.json").write_text(json.dumps(board_doc, indent=2), encoding="utf-8")
        print(f"wrote board.json: {len(board_shots)} frames (4x4)")


if __name__ == "__main__":
    main()
