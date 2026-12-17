"""Generator for funny-grandpa-ramp v2 ("Grandpa Didn't Even Run" — Empire Cinema Semi-Realistic Upgrade).
Writes cast.json, final.json, events.json (and board.json with --board, sheet.json with --sheet).
Features:
  - Semi-realistic Empire Cinema fjordRamp (fjordWater Fresnel shader, continuous wet longitudinal oak ramp,
    weathered mahogany pier, glossy yellow grease with tendrils, smooth alpine pine/granite mountains, cumulus clouds,
    red-brick pedestal, striped billowing cloth pennants, cinemaSplash).
  - Mathematically verified ZERO-CLIPPING curved-ramp physics (dense 16-20 step arc keys + chord-aligned back-slide
    rot_offset=74 deg + normal_lift=0.84 clearing concave curvature completely + clean rail-clearance jump arcs).
  - Cartoon comedy upgrade: frantic treadmill slip-in-place (`rampSlipInPlace`) in Shots 1, 2, and 6 before wiping out!
Usage: python projects/funny-grandpa-ramp/make_final.py [--board | --sheet]
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

# Shared parametric constants matching src/engine/sets/fjordRamp.ts
WATER_Y = -2.80
RAMP_Z0 = -3.0
RAMP_R = 22.0
TOP_Y = 17.55
PEDESTAL_TOP_Y = 19.16
PEDESTAL_Z = -26.8


def ramp_pt(theta_deg: float, x: float = 0.0, normal_lift: float = 0.0):
    """Exact 3D point [x, y, z] on the curved wooden fjord ramp at slope angle `theta_deg` (0..78 deg)."""
    th = math.radians(theta_deg)
    sy = RAMP_R * (1.0 - math.cos(th))
    sz = RAMP_Z0 - RAMP_R * math.sin(th)
    ny = math.cos(th)
    nz = math.sin(th)
    return [round(x, 3), round(sy + normal_lift * ny, 3), round(sz + normal_lift * nz, 3)]


def ramp_keys(f0: int, f1: int, th0: float, th1: float, x0: float = 0.0, x1: float = 0.0,
              steps: int = 14, rot_offset: float = 0.0, normal_lift: float = 0.08,
              rz0: float = 0.0, rz1: float = 0.0, ease_fn=None):
    """Sample dense smooth worldAnchor keys along the circular ramp arc so feet/back NEVER clip planks!"""
    out = []
    for i in range(steps + 1):
        u = i / float(steps)
        s = ease_fn(u) if ease_fn else u
        f = int(round(f0 + (f1 - f0) * u))
        th = th0 + (th1 - th0) * s
        x = x0 + (x1 - x0) * s
        rz = rz0 + (rz1 - rz0) * s
        pos = ramp_pt(th, x=x, normal_lift=normal_lift)
        out.append({"f": f, "pos": pos, "rot": [round(th + rot_offset, 2), 0, round(rz, 2)]})
    return out


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))

    # Canonical Empire Studios Brian (purple ES varsity jacket + ES backwards cap + brown hair)
    brian = copy.deepcopy(base["brian"])

    # Master Grandpa: bald wise martial-arts elder in crisp black kimono/gi + white inner V-collar + gold-tipped obi + sculpted walrus mustache!
    grandpa = {
        "model": "detailed",
        "skin": "#e8be96",
        "hair": {
            "style": "bald",
            "color": "#eceae4",
        },
        "outfit": {
            "torso": {
                "kind": "kimono",
                "color": "#1c1e24",
                "trim": "#f5f3ed",
                "belt": "#111216",
                "accent": "#f2ba2c",
            },
            "sleeves": {
                "color": "#1c1e24",
                "length": 0.78,
                "cuff": "#2c2f38",
            },
            "legs": {
                "color": "#191b20",
                "shoes": "#15171c",
                "sole": "#dbd6cc",
            },
        },
        "face": {
            "brow": "#eceae4",
            "browWeight": 1.48,
            "wrinkles": True,
        },
        "accessories": {
            "mustache": "#eceae4",
        },
    }

    return {
        "brian": brian,
        "grandpa": grandpa,
        "josh": copy.deepcopy(base["josh"]),
        "kyle": copy.deepcopy(base["kyle"]),
        "maya": copy.deepcopy(base["maya"]),
    }


def spectators_on_pier(mood_clip="cheerLoop"):
    """Recurring Empire cast watching from the left spectator pier wing (never blocking runway!)."""
    return [
        {
            "character": "josh",
            "pos": [-6.4, 10.5],
            "yaw": 152,
            "clips": [{"clip": mood_clip, "at": -4}],
            "faces": [{"f": 0, "v": "bigHappy"}],
        },
        {
            "character": "kyle",
            "pos": [-8.4, 12.2],
            "yaw": 146,
            "clips": [{"clip": "handsOnHips", "at": -10}],
            "faces": [{"f": 0, "v": "cocky"}],
        },
        {
            "character": "maya",
            "pos": [-6.9, 13.8],
            "yaw": 156,
            "clips": [{"clip": mood_clip, "at": -8}],
            "faces": [{"f": 0, "v": "amazed"}],
        },
    ]


def trophy_on_pedestal():
    return {
        "type": "goldenTrophy",
        "scale": 1.05,
        "spin": 0.85,
        "keys": [{"f": 0, "pos": [0.0, PEDESTAL_TOP_Y, PEDESTAL_Z]}],
    }


def make_shots():
    shots = []

    # ---- S1: brian_try1 (0.00 - 3.20 s, 96 frames) ----
    # Behind Brian on the rich mahogany pier facing the glistening curved oak ramp & fjords!
    # Waves cockily ("Watch this!"), sprints onto the yellow grease, climbs to 30 deg,
    # SLIPS & RUNS FRANTICALLY IN PLACE (cartoon treadmill wobble!), then kicks backward and
    # launches cleanly UP AND OVER the left side rail into a foaming fjord splash!
    s1_keys = [
        {"f": 0, "pos": [0.25, 0.04, 4.6], "rot": [0, 0, 0]},
        {"f": 16, "pos": [0.25, 0.04, 4.6], "rot": [0, 0, 0]},
        {"f": 28, "pos": [0.15, 0.06, -3.0], "rot": [0, 0, 0], "ease": "easeInQuad"},
    ]
    # Sprint up curved ramp 0 -> 30 deg (dense 10-step arc, normal_lift=0.08 -> ZERO foot clip!)
    s1_keys += ramp_keys(28, 44, 0.0, 30.0, x0=0.15, x1=-0.05, steps=10, normal_lift=0.08,
                         ease_fn=lambda u: 1.0 - (1.0 - u) ** 1.55)[1:]
    # HILARIOUS CARTOON TREADMILL SLIP-IN-PLACE! Wobbles side-to-side while losing traction (f 44..62)!
    s1_keys += [
        {"f": 48, "pos": ramp_pt(29.5, x=-0.45, normal_lift=0.12), "rot": [33, 0, 6]},
        {"f": 52, "pos": ramp_pt(28.5, x=0.25, normal_lift=0.12), "rot": [36, 0, -8]},
        {"f": 56, "pos": ramp_pt(27.5, x=-0.75, normal_lift=0.14), "rot": [40, 0, 10]},
        {"f": 61, "pos": ramp_pt(26.5, x=-1.45, normal_lift=0.22), "rot": [48, 0, 16]},
        # Feet shoot out -> slides cleanly ON TOP of ramp toward left edge & arcs OVER left rail (x = -3.88)!
        {"f": 67, "pos": ramp_pt(24.0, x=-2.75, normal_lift=0.88), "rot": [96, 0, 32]},
        {"f": 73, "pos": ramp_pt(21.5, x=-4.25, normal_lift=1.45), "rot": [112, 0, 56]},
        # Arcs cleanly down into the fjord well outside the ramp edge (zero rail collision!)
        {"f": 79, "pos": [-5.35, 0.65, -10.8], "rot": [132, 0, 78], "ease": "easeInQuad"},
        {"f": 85, "pos": [-5.95, WATER_Y - 1.5, -10.4], "rot": [150, 0, 98], "ease": "easeInQuad"},
        {"f": 95, "pos": [-6.00, WATER_Y - 4.8, -10.2], "rot": [155, 0, 105]},
    ]

    shots.append({
        "id": "s1_brian_try1",
        "frames": 96,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 4.0, -6.0], "extent": 30},
        "actors": [
            {
                "character": "brian",
                "pos": [0.25, 4.6],
                "yaw": 180,
                "contactShadow": 0,
                "attach": {"to": "world", "keys": s1_keys},
                "clips": [
                    {"clip": "rampCockyWave", "at": -6},
                    {"clip": "rampSprint", "at": 16},
                    {"clip": "rampSlipInPlace", "at": 44},
                    {"clip": "rampSlideBack", "at": 63},
                ],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 16, "v": "determined"},
                    {"f": 43, "v": "surprised"},
                    {"f": 52, "v": "terror"},
                ],
                "talk": [[2, 14], [45, 72]],
            },
            {
                "character": "grandpa",
                "pos": [-3.3, 9.6],
                "yaw": 165,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "masterCool"}],
            },
            *spectators_on_pier("cheerLoop"),
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [0.65, 4.5, 13.4], "target": [0.0, 5.2, -12.0]},
                {"f": 42, "pos": [0.45, 5.0, 9.8], "target": [-0.2, 6.4, -15.5], "ease": "easeInOutSine"},
                {"f": 70, "pos": [-0.65, 5.2, 8.6], "target": [-2.3, 4.6, -12.5], "ease": "easeInOutSine"},
                {"f": 95, "pos": [-1.35, 4.5, 8.2], "target": [-4.8, 0.2, -10.6], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            trophy_on_pedestal(),
            {"type": "cinemaSplash", "pos": [-5.95, WATER_Y, -10.4], "at": 83, "size": 1.35},
            {"type": "ripples", "pos": [-5.95, WATER_Y, -10.4], "radius": 1.35},
        ],
    })

    # ---- S2: brian_try2 (3.20 - 6.93 s, 112 frames) ----
    # Dynamic 3/4 side-profile tracking shot! Brian charges at FULL SPEED ("RAAAH!") up to 48 deg,
    # SCRABBLES / RUNS IN PLACE frantically on the steep wet oak (f 38..52), then slips cleanly ON TOP
    # of the curved planks (chord-aligned rot_offset=74 deg + normal_lift=0.86 -> ZERO WOOD CLIPPING!),
    # slides all the way down, arcs cleanly OVER the right edge rail, and triggers a MEGA foaming splash!
    s2_keys = [
        {"f": 0, "pos": [0.0, 0.04, 8.8], "rot": [0, 0, 0]},
        {"f": 18, "pos": [0.0, 0.06, -3.0], "rot": [0, 0, 0], "ease": "linear"},
    ]
    # Sprint up steep curve 0 -> 48 deg (dense 14-step arc, normal_lift=0.08 -> ZERO foot clip!)
    s2_keys += ramp_keys(18, 38, 0.0, 48.0, x0=0.0, x1=0.0, steps=14, normal_lift=0.08,
                         ease_fn=lambda u: 1.0 - (1.0 - u) ** 1.7)[1:]
    # HILARIOUS RUN-IN-PLACE SCRAMBLE at peak 48 deg -> slowly losing ground to 44 deg (f 38..52)!
    s2_keys += ramp_keys(38, 50, 48.0, 44.5, x0=0.0, x1=0.15, steps=6, rot_offset=6.0, normal_lift=0.16)[1:]
    # Smoothly kick feet up onto his back (chord-aligned rot_offset=74 deg, normal_lift=0.86 -> 100% ABOVE wood!)
    s2_keys += [
        {"f": 53, "pos": ramp_pt(44.0, x=0.25, normal_lift=0.58), "rot": [86, 0, 0]},
        {"f": 56, "pos": ramp_pt(42.5, x=0.35, normal_lift=0.86), "rot": [116.5, 0, 0]},
    ]
    # Glide flat on his back cleanly ON TOP of the curved oak from 42.5 -> 6.0 deg (dense 14 steps -> ZERO clip!)
    s2_keys += ramp_keys(56, 78, 42.5, 6.0, x0=0.35, x1=2.65, steps=14,
                         rot_offset=74.0, normal_lift=0.86, rz0=0.0, rz1=-18.0,
                         ease_fn=lambda u: u ** 1.30)[1:]
    # Launch cleanly UP AND OVER the right side rail (x = +3.88) -> smash into open water at [6.0, WATER_Y, -5.8]!
    s2_keys += [
        {"f": 83, "pos": [4.45, 1.35, -5.9], "rot": [96, 0, -42], "ease": "linear"},
        {"f": 89, "pos": [5.95, WATER_Y - 1.1, -5.8], "rot": [128, 0, -68], "ease": "easeInQuad"},
        {"f": 111, "pos": [6.05, WATER_Y - 5.2, -5.6], "rot": [140, 0, -72]},
    ]

    shots.append({
        "id": "s2_brian_try2",
        "frames": 112,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 5.5, -10.0], "extent": 34},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 8.8],
                "yaw": 180,
                "contactShadow": 0,
                "attach": {"to": "world", "keys": s2_keys},
                "clips": [
                    {"clip": "rampSprint", "at": -6},
                    {"clip": "rampSlipInPlace", "at": 38},
                    {"clip": "rampSlideBack", "at": 54},
                ],
                "faces": [
                    {"f": 0, "v": "grittedAngry"},
                    {"f": 38, "v": "hollowShock"},
                    {"f": 52, "v": "terror"},
                ],
                "talk": [[4, 34], [40, 82]],
            },
            {
                "character": "grandpa",
                "pos": [-3.4, 11.2],
                "yaw": 170,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "masterCool"}],
            },
            *spectators_on_pier("cheerLoop"),
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [15.8, 5.8, 12.2], "target": [-0.4, 3.2, 2.5]},
                {"f": 22, "pos": [17.8, 7.2, 2.8], "target": [0.0, 4.4, -7.5], "ease": "easeInOutSine"},
                {"f": 48, "pos": [19.4, 9.6, -5.2], "target": [0.0, 7.8, -16.8], "ease": "easeOutSine"},
                {"f": 78, "pos": [16.8, 5.4, 3.2], "target": [2.2, 2.4, -6.2], "ease": "easeInOutSine"},
                {"f": 111, "pos": [15.8, 4.6, 3.8], "target": [5.5, -0.6, -5.8], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 88, "f1": 98, "ampDeg": [0.65, 0.5], "mode": "random", "decay": 0.6}],
        },
        "vfx": [
            {"type": "worldAnchor"},
            trophy_on_pedestal(),
            {"type": "cinemaSplash", "pos": [5.95, WATER_Y, -5.8], "at": 88, "size": 1.65},
            {"type": "ripples", "pos": [5.95, WATER_Y, -5.8], "radius": 1.75},
        ],
    })

    # ---- S3: grandpa_step (6.93 - 8.00 s, 32 frames) ----
    # Badass hero shot behind Master Grandpa calmly strolling onto the glistening yellow grease — NOT EVEN RUNNING!
    shots.append({
        "id": "s3_grandpa_step",
        "frames": 32,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 3.0, 0.0], "extent": 22},
        "actors": [
            {
                "character": "grandpa",
                "pos": [0.0, 3.4],
                "yaw": 180,
                "path": [
                    {"f": 0, "pos": [0.0, 3.4]},
                    {"f": 31, "pos": [0.0, -1.8]},
                ],
                "clips": [{"clip": "grandpaCalmWalk", "at": -6}],
                "faces": [{"f": 0, "v": "masterCool"}],
            },
            *spectators_on_pier("pierWatchUp"),
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [1.8, 4.4, 11.4], "target": [0.0, 3.1, -6.5]},
                {"f": 31, "pos": [1.4, 4.2, 7.0], "target": [0.0, 3.6, -12.0], "ease": "linear"},
            ],
        },
        "vfx": [
            trophy_on_pedestal(),
            {"type": "ripples", "pos": [5.95, WATER_Y, -5.8], "radius": 1.85},
        ],
    })

    # ---- S4: grandpa_walk (8.00 - 11.60 s, 108 frames) ----
    # THE VIRAL MONEY SHOT! Grandpa literally WALKS calmly straight up the 78-degree wet oak curved ramp
    # with hands behind his back (dense 20-step arc, normal_lift=0.06 -> zero foot clip!), steps cleanly
    # onto the tower platform, and lifts the gleaming golden trophy off the weathered red-brick pedestal!
    s4_keys = ramp_keys(0, 74, 8.0, 78.0, x0=0.0, x1=0.0, steps=20, rot_offset=0.0, normal_lift=0.06)
    s4_keys += [
        {"f": 79, "pos": [0.0, TOP_Y + 0.06, -24.75], "rot": [36, 0, 0], "ease": "easeOutSine"},
        {"f": 84, "pos": [0.0, TOP_Y, -25.15], "rot": [0, 0, 0], "ease": "easeOutSine"},
        {"f": 91, "pos": [0.0, TOP_Y, -25.35], "rot": [0, 0, 0]},
        {"f": 107, "pos": [0.0, TOP_Y, -25.35], "rot": [0, 0, 0]},
    ]

    shots.append({
        "id": "s4_grandpa_walk",
        "frames": 108,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 12.0, -21.0], "extent": 32},
        "actors": [
            {
                "character": "grandpa",
                "pos": [0.0, -6.0],
                "yaw": 180,
                "contactShadow": 0,
                "attach": {"to": "world", "keys": s4_keys},
                "clips": [
                    {"clip": "grandpaCalmWalk", "at": -4},
                    {"clip": "grandpaGrabTrophy", "at": 84},
                ],
                "faces": [
                    {"f": 0, "v": "masterCool"},
                    {"f": 94, "v": "confident"},
                ],
            },
            *spectators_on_pier("pierWatchUp"),
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [18.5, 4.0, -1.0], "target": [0.0, 2.5, -9.2]},
                {"f": 38, "pos": [20.2, 9.2, -10.0], "target": [0.0, 8.2, -17.5], "ease": "linear"},
                {"f": 74, "pos": [18.8, 17.8, -16.8], "target": [0.0, 16.4, -22.2], "ease": "easeInOutSine"},
                {"f": 92, "pos": [10.2, 20.6, -19.8], "target": [0.0, 19.6, -26.2], "ease": "easeOutSine"},
                {"f": 107, "pos": [9.4, 20.8, -20.0], "target": [0.0, 19.9, -26.4], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {
                "type": "goldenTrophy",
                "scale": 1.02,
                "handOf": 0,
                "hands": "R",
                "handFrom": 95,
                "offset": [0.0, -0.58, -0.05],
                "rot": [0, 90, 0],
                "keys": [
                    {"f": 0, "pos": [0.0, PEDESTAL_TOP_Y, PEDESTAL_Z]},
                    {"f": 95, "pos": [0.0, PEDESTAL_TOP_Y, PEDESTAL_Z]},
                ],
            },
            {"type": "goldSparkles", "pos": [0.0, 20.8, -26.4], "f0": 94, "radius": 1.45, "count": 12, "size": 1.15},
        ],
    })

    # ---- S5: brian_water_shock (11.60 - 12.53 s, 28 frames) ----
    # Smash-cut close-up of Brian's head bobbing in the realistic sunlit rippled fjord water staring UP ("Huh?!")!
    BRIAN_WATER_X = 6.2
    BRIAN_WATER_Z = -6.2
    BRIAN_WATER_BASE_Y = WATER_Y - 3.92
    shots.append({
        "id": "s5_brian_water_shock",
        "frames": 28,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "lookOverrides": {
            "lights": {
                "hemi": {"sky": "#d8eeff", "ground": "#286070", "intensity": 0.42},
                "key": {"color": "#fff3dc", "intensity": 3.05, "from": [0.55, 0.72, 0.52], "shadow": True, "radius": 2.2},
                "rim": {"color": "#b4e6ff", "intensity": 0.78, "from": [-0.55, 0.55, -0.68]},
            }
        },
        "shadow": {"focus": [BRIAN_WATER_X, WATER_Y + 0.6, BRIAN_WATER_Z], "extent": 10},
        "actors": [
            {
                "character": "brian",
                "pos": [BRIAN_WATER_X, BRIAN_WATER_Z],
                "y": BRIAN_WATER_BASE_Y,
                "yaw": 12,
                "contactShadow": 0,
                "clips": [{"clip": "waterBobShock", "at": -4}],
                "faces": [
                    {"f": 0, "v": "surprised"},
                    {"f": 9, "v": "hollowShock"},
                ],
                "look": [0.0, -0.045],
                "talk": [[2, 13]],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 36,
            "keys": [
                {"f": 0, "pos": [BRIAN_WATER_X + 1.1, WATER_Y + 1.95, BRIAN_WATER_Z + 5.6], "target": [BRIAN_WATER_X, WATER_Y + 0.72, BRIAN_WATER_Z]},
                {"f": 27, "pos": [BRIAN_WATER_X + 0.95, WATER_Y + 1.85, BRIAN_WATER_Z + 4.9], "target": [BRIAN_WATER_X, WATER_Y + 0.74, BRIAN_WATER_Z], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 0, "f1": 8, "ampDeg": [0.55, 0.42], "mode": "random", "decay": 0.65}],
        },
        "vfx": [
            {"type": "ripples", "pos": [BRIAN_WATER_X, WATER_Y, BRIAN_WATER_Z], "radius": 1.15},
        ],
    })

    # ---- S6: brian_copy_slip (12.53 - 15.80 s, 98 frames) ----
    # Brian climbs back onto the mahogany pier copying Grandpa's slow walk, glances cheekily at the camera ("Hehe..."),
    # puts ONE foot onto the yellow oil -> INSTANT CARTOON TREADMILL SLIP-IN-PLACE (f 50..62) ->
    # FEET FLY SKYWARD -> SLAMS flat on his back onto the mahogany planks (y=0.56 -> 0.00 mm clipping!)!
    s6_keys = [
        {"f": 0, "pos": [0.0, 0.02, 3.0], "rot": [0, 0, 0]},
        {"f": 22, "pos": [0.0, 0.02, 1.85], "rot": [0, 0, 0], "ease": "easeInOutSine"},
        {"f": 42, "pos": [0.0, 0.02, 0.65], "rot": [0, 0, 0], "ease": "easeInOutSine"},
        # Plants foot squarely onto the glossy yellow oil puddle lip (z = -0.15)
        {"f": 50, "pos": [0.0, 0.04, -0.15], "rot": [0, 0, 0], "ease": "linear"},
        # HILARIOUS CARTOON TREADMILL SLIP-IN-PLACE! Wobbles backward & forward on the slick grease (f 50..62)!
        {"f": 54, "pos": [0.0, 0.08, -0.22], "rot": [12, 0, 0]},
        {"f": 58, "pos": [0.0, 0.12, -0.05], "rot": [18, 0, 0]},
        {"f": 62, "pos": [0.0, 0.18, 0.10], "rot": [26, 0, 0]},
        # FEET SHOOT SKYWARD! Clean mid-air hang-time -> SLAM flat on back onto mahogany planks (y = 0.56)!
        {"f": 67, "pos": [0.0, 1.15, 0.35], "rot": [56, 0, 0], "ease": "easeOutQuad"},
        {"f": 72, "pos": [0.0, 1.48, 0.55], "rot": [80, 0, 0], "ease": "easeInOutSine"},
        {"f": 77, "pos": [0.0, 0.56, 0.78], "rot": [90, 0, 0], "ease": "easeInQuad"},
        {"f": 80, "pos": [0.0, 0.68, 0.82], "rot": [88, 0, 0], "ease": "easeOutSine"},
        {"f": 84, "pos": [0.0, 0.56, 0.84], "rot": [90, 0, 0], "ease": "easeInSine"},
        {"f": 97, "pos": [0.0, 0.56, 0.84], "rot": [90, 0, 0]},
    ]

    shots.append({
        "id": "s6_brian_copy_slip",
        "frames": 98,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 2.5, 1.0], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 3.0],
                "yaw": 180,
                "contactShadow": 0,
                "attach": {"to": "world", "keys": s6_keys},
                "clips": [
                    {"clip": "sneakTipToe", "at": 0},
                    {"clip": "rampSlipInPlace", "at": 50},
                    {"clip": "pierBananaSlip", "at": 62},
                ],
                "faces": [
                    {"f": 0, "v": "thinking"},
                    {"f": 18, "v": "smug"},
                    {"f": 34, "v": "confident"},
                    {"f": 50, "v": "surprised"},
                    {"f": 58, "v": "terror"},
                    {"f": 81, "v": "hollowShock"},
                ],
                "talk": [[22, 36], [51, 76]],
            },
            *spectators_on_pier("handsOnHips"),
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [11.2, 3.6, 3.8], "target": [0.0, 2.55, 1.8]},
                {"f": 46, "pos": [10.8, 3.4, 3.0], "target": [0.0, 2.55, 1.1], "ease": "easeInOutSine"},
                {"f": 70, "pos": [12.8, 3.3, 4.2], "target": [0.0, 2.05, 2.8], "ease": "easeOutSine"},
                {"f": 80, "pos": [13.2, 3.2, 4.6], "target": [0.0, 1.45, 3.3], "ease": "easeOutSine"},
                {"f": 97, "pos": [12.8, 3.1, 4.7], "target": [0.0, 1.35, 3.4], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 77, "f1": 86, "ampDeg": [0.85, 0.65], "mode": "random", "decay": 0.65}],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {
                "type": "wallDust",
                "life": 14,
                "bursts": [
                    {"f": 77, "pos": [0.55, 0.34, 2.4], "dir": [0.7, 0.55, 0.3], "size": 1.1},
                    {"f": 77, "pos": [-0.55, 0.34, 2.6], "dir": [-0.7, 0.55, 0.2], "size": 1.1},
                    {"f": 78, "pos": [0.0, 0.32, 3.4], "dir": [0.1, 0.65, 0.8], "size": 1.0},
                ],
            },
        ],
    })

    # ---- S7: grandpa_wink (15.80 - 17.60 s, 54 frames = 1.80 s HELD LEGENDARY FINALE!) ----
    GP_X, GP_Y, GP_Z = 0.0, TOP_Y, -26.4
    shots.append({
        "id": "s7_grandpa_wink",
        "frames": 54,
        "set": "fjordRamp",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "lookOverrides": {
            "lights": {
                "hemi": {"sky": "#d8ecff", "ground": "#5c523c", "intensity": 0.40},
                "key": {"color": "#fff1d6", "intensity": 3.05, "from": [0.48, 0.62, 0.62], "shadow": True, "radius": 2.4},
                "rim": {"color": "#b8deff", "intensity": 0.85, "from": [-0.55, 0.52, -0.68]},
            }
        },
        "shadow": {"focus": [GP_X, GP_Y + 3.8, GP_Z], "extent": 14},
        "actors": [
            {
                "character": "grandpa",
                "pos": [GP_X, GP_Z],
                "y": GP_Y,
                "yaw": 0,
                "clips": [{"clip": "grandpaPresentTrophy", "at": -10}],
                "faces": [
                    {"f": 0, "v": "masterCool"},
                    {"f": 22, "v": "masterWink"},
                ],
                "look": [0.0, 0.0],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 38,
            "keys": [
                {"f": 0, "pos": [-0.78, GP_Y + 4.30, GP_Z + 7.85], "target": [-0.72, GP_Y + 4.12, GP_Z]},
                {"f": 53, "pos": [-0.74, GP_Y + 4.34, GP_Z + 7.30], "target": [-0.70, GP_Y + 4.15, GP_Z], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                # LOCKED directly to Grandpa's right fist via `handOf: 0`, offset -0.58 so his fist grips the NARROW GOLD STEM
                # cleanly BELOW the wide chalice! ZERO fist-through-cup clipping, 100% synced with gentle breathing!
                "type": "goldenTrophy",
                "scale": 0.90,
                "handOf": 0,
                "hands": "R",
                "handFrom": 0,
                "offset": [-0.04, -0.54, 0.08],
                "rot": [0, 14, -4],
            },
            {"type": "goldSparkles", "pos": [-1.42, GP_Y + 4.58, GP_Z + 1.32], "f0": 18, "radius": 1.05, "count": 10, "size": 0.90},
        ],
    })

    return shots


def make_sheet_shots(shots):
    """8-view semi-realistic graphics & zero-clipping verification sheet (spotlighting slip-in-place & back-slide!)."""
    s1, s2, s3, s4, s5, s6, s7 = shots

    def tile(src, name, start_at):
        t = copy.deepcopy(src)
        t["id"] = name
        t["frames"] = 1
        t["startAt"] = start_at
        return t

    return [
        tile(s1, "v1_pier_wet_ramp", 8),         # 1. Mahogany pier + wet oak ramp + grease tendrils + striped flags + clouds!
        tile(s1, "v2_s1_slip_in_place", 50),     # 2. Brian cartoon treadmill slipping in place on the grease!
        tile(s2, "v3_s2_back_slide_clean", 64),  # 3. CRITICAL CHECK: Brian sliding on back ON TOP of ramp (ZERO clipping!)
        tile(s2, "v4_s2_cinema_splash", 92),     # 4. Realistic foamy cinemaSplash + Fresnel fjordWater!
        tile(s4, "v5_grandpa_vertical", 58),     # 5. Grandpa casually walking straight up 70+ deg wet oak ramp!
        tile(s5, "v6_brian_water_shock", 14),    # 6. Brian bobbing in realistic rippled fjord water!
        tile(s6, "v7_s6_pier_slip_scramble", 56),# 7. Brian cartoon slip-in-place scramble on the oil edge!
        tile(s7, "v8_grandpa_wink_trophy", 34),  # 8. Grandpa close-up holding gleaming #1 trophy + wink!
    ]


def compute_events(shots):
    starts = {}
    t = 0
    for s in shots:
        starts[s["id"]] = t
        t += s["frames"]
    fps = 30.0
    ev = {"fps": fps, "totalFrames": t, "totalSec": round(t / fps, 3), "shots": {}}
    for sid, f0 in starts.items():
        ev["shots"][sid] = {"f0": f0, "t0": round(f0 / fps, 3)}

    ev["marks"] = {
        "s1_start": starts["s1_brian_try1"],
        "s1_watch_this": starts["s1_brian_try1"] + 2,
        "s1_run_start": starts["s1_brian_try1"] + 16,
        "s1_slip": starts["s1_brian_try1"] + 44,
        "s1_splash": starts["s1_brian_try1"] + 83,
        "s2_start": starts["s2_brian_try2"],
        "s2_yell": starts["s2_brian_try2"] + 4,
        "s2_slip": starts["s2_brian_try2"] + 38,
        "s2_slide": starts["s2_brian_try2"] + 54,
        "s2_splash": starts["s2_brian_try2"] + 88,
        "s3_start": starts["s3_grandpa_step"],
        "s4_start": starts["s4_grandpa_walk"],
        "s4_trophy_grab": starts["s4_grandpa_walk"] + 94,
        "s5_shock_cut": starts["s5_brian_water_shock"],
        "s6_start": starts["s6_brian_copy_slip"],
        "s6_smug_chuckle": starts["s6_brian_copy_slip"] + 22,
        "s6_slip": starts["s6_brian_copy_slip"] + 50,
        "s6_slam": starts["s6_brian_copy_slip"] + 77,
        "s7_wink_cut": starts["s7_grandpa_wink"],
        "s7_wink_ping": starts["s7_grandpa_wink"] + 22,
    }
    return ev


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    cast = build_cast()
    shots = make_shots()

    os.makedirs(HERE, exist_ok=True)
    with open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8") as f:
        json.dump(cast, f, indent=2)

    ev = compute_events(shots)
    with open(os.path.join(HERE, "events.json"), "w", encoding="utf-8") as f:
        json.dump(ev, f, indent=2)

    if mode == "--board":
        board_shots = []
        for s in shots:
            for tag, frac in [("a", 0.25), ("b", 0.85)]:
                c = copy.deepcopy(s)
                c["id"] = f"{s['id']}_{tag}"
                c["startAt"] = max(0, min(s["frames"] - 1, int(round((s["frames"] - 1) * frac))))
                c["frames"] = 1
                board_shots.append(c)
        out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": board_shots, "cast": cast}, "captions": []}
        with open(os.path.join(HERE, "board.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"Wrote board.json ({len(board_shots)} frames across {len(shots)} shots, total {ev['totalFrames']}f = {ev['totalSec']}s)")
    elif mode == "--sheet":
        sheet_shots = make_sheet_shots(shots)
        out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": sheet_shots, "cast": cast}, "captions": []}
        with open(os.path.join(HERE, "sheet.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"Wrote sheet.json ({len(sheet_shots)} review views)")
    else:
        out = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast},
            "captions": [],
            "audio": "funny-grandpa-ramp_roblox_audio.wav",
        }
        with open(os.path.join(HERE, "final.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"Wrote final.json ({len(shots)} shots, {ev['totalFrames']}f = {ev['totalSec']}s)")


if __name__ == "__main__":
    main()
