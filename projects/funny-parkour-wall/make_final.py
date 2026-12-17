"""Generator for funny-parkour-wall ("He Didn't Stop At The Wall").
Writes cast.json, final.json, events.json (and board.json with --board, sheet.json with --sheet).
Follows Empire Cinema graphics standard (CINEMA_DAY + AgX + PMREM HDRI + PBR parkourAlley + cinemaAvatar).
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

ALLEY_WALL_R = 5.6
HERO_FLOOR_Y = 93.0
HERO_WIN_Z = -18.0


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))

    # Brian: canonical purple ES varsity jacket + ES backwards cap + yellow thermal deliveryPack on top!
    brian = copy.deepcopy(base["brian"])
    brian.setdefault("accessories", {})
    brian["accessories"]["deliveryPack"] = "#f6b818"

    # Officer Kyle ("Caio"): Kyle's face/skin/black hair/mean attitude in dark navy police uniform + policeCap
    kyle_cop = copy.deepcopy(base["kyle"])
    kyle_cop["hair"] = {"style": "policeCap", "color": "#17171b", "hat": "#172746"}
    kyle_cop["outfit"] = {
        "torso": {"kind": "police", "color": "#1a2b4c", "badge": "#f4c236", "tag": "OFC. KYLE", "belt": "#14161c"},
        "sleeves": {"color": "#1a2b4c", "length": 0.44},
        "legs": {"color": "#162036", "shoes": "#14151a", "sole": "#2c303a"},
    }
    kyle_cop["face"] = {"mean": True, "browWeight": 1.35}
    kyle_cop.pop("accessories", None)

    # Officer Kyle blowing the glossy red police whistle (Shot 3)
    kyle_whistle = copy.deepcopy(kyle_cop)
    kyle_whistle["accessories"] = {"whistle": "#e22b24"}

    # Officer Guard (secondary partner cop): studio guard in matching navy police uniform ("OFC. DONUT")
    guard_cop = copy.deepcopy(base["guard"])
    guard_cop["hair"] = {"style": "policeCap", "color": "#2b2118", "hat": "#172746"}
    guard_cop["outfit"] = {
        "torso": {"kind": "police", "color": "#1a2b4c", "badge": "#f4c236", "tag": "OFC. DONUT", "belt": "#14161c"},
        "sleeves": {"color": "#1a2b4c", "length": 0.44},
        "legs": {"color": "#162036", "shoes": "#14151a", "sole": "#2c303a"},
    }
    guard_cop["face"] = {"friendly": True}
    guard_cop.pop("accessories", None)

    # Josh: exact studio Josh upstairs in his 20th-floor apartment
    josh = copy.deepcopy(base["josh"])

    return {
        "brian": brian,
        "kyleCop": kyle_cop,
        "kyleWhistle": kyle_whistle,
        "guardCop": guard_cop,
        "josh": josh,
    }


def make_shots():
    shots = []

    # ---- S1: alley_skid (0.00 - 1.60 s, 48 frames) ----
    # Chase cam slightly high behind Brian so Kyle & Guard bursting out of the tunnel are 100% visible above Brian!
    shots.append({
        "id": "s1_alley_skid",
        "frames": 48,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 3.0, -8.0], "extent": 28},
        "actors": [
            {
                "character": "brian",
                "pos": [0.35, 11.0],
                "yaw": 180,
                "path": [
                    {"f": 0, "pos": [0.35, 11.0]},
                    {"f": 28, "pos": [0.35, -3.4]},
                    {"f": 42, "pos": [0.35, -5.8]},
                    {"f": 48, "pos": [0.35, -5.8]},
                ],
                "clips": [
                    {"clip": "parkourRunBag", "at": 0},
                    {"clip": "skidStop", "at": 28},
                ],
                "faces": [
                    {"f": 0, "v": "determined"},
                    {"f": 27, "v": "surprised"},
                ],
            },
            {
                "character": "kyleCop",
                "pos": [-1.35, -34.5],
                "yaw": 0,
                "path": [
                    {"f": 0, "pos": [-1.35, -34.5]},
                    {"f": 48, "pos": [-1.35, -21.0]},
                ],
                "clips": [{"clip": "copChaseRun", "at": 0}],
                "faces": [{"f": 0, "v": "angryFrown"}],
            },
            {
                "character": "guardCop",
                "pos": [1.45, -36.0],
                "yaw": 0,
                "path": [
                    {"f": 0, "pos": [1.45, -36.0]},
                    {"f": 48, "pos": [1.45, -22.5]},
                ],
                "clips": [{"clip": "copChaseRun", "at": 4}],
                "faces": [{"f": 0, "v": "determined"}],
            },
        ],
        "camera": {
            "fov": 52,
            "keys": [
                {"f": 0, "pos": [0.15, 6.2, 18.2], "target": [0.1, 3.5, -14.0]},
                {"f": 30, "pos": [0.15, 6.0, 3.6], "target": [0.1, 3.5, -22.0], "ease": "linear"},
                {"f": 48, "pos": [0.15, 5.8, 1.4], "target": [0.1, 3.5, -23.0], "ease": "easeOutQuad"},
            ],
        },
        "vfx": [
            {"type": "takeoutBag", "handOf": 0, "hands": "R", "offset": [0.0, -0.05, 0.0], "rot": [0, 90, 0], "swing": 0.14},
            {
                "type": "wallDust",
                "life": 14,
                "bursts": [
                    {"f": 29, "pos": [0.75, 0.35, -3.9], "dir": [0.3, 0.45, -0.8], "size": 1.0},
                    {"f": 32, "pos": [-0.15, 0.35, -4.6], "dir": [-0.4, 0.4, -0.7], "size": 1.15},
                    {"f": 36, "pos": [0.65, 0.35, -5.4], "dir": [0.35, 0.5, -0.6], "size": 1.1},
                    {"f": 40, "pos": [-0.05, 0.35, -5.9], "dir": [-0.3, 0.35, -0.5], "size": 0.9},
                ],
            },
        ],
    })

    # ---- S2: brian_smirk (1.60 - 2.30 s, 21 frames) ----
    # Tight front close-up on Brian: shocked eyes -> confident smug smirk! Front-side Cinema key light + headroom!
    shots.append({
        "id": "s2_brian_smirk",
        "frames": 21,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "lookOverrides": {
            "lights": {
                "hemi": {"sky": "#d8ebff", "ground": "#5c5438", "intensity": 0.38},
                "key": {"color": "#fff0d4", "intensity": 3.15, "from": [-0.52, 0.58, -0.64], "shadow": True, "radius": 2.4},
                "rim": {"color": "#bfe0ff", "intensity": 0.72, "from": [0.58, 0.48, 0.72]},
            }
        },
        "shadow": {"focus": [0.35, 3.2, -5.8], "extent": 14},
        "actors": [
            {
                "character": "brian",
                "pos": [0.35, -5.8],
                "yaw": 180,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [
                    {"f": 0, "v": "surprised"},
                    {"f": 9, "v": "smug"},
                ],
                "look": [0.015, -0.005],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 38,
            "keys": [
                {"f": 0, "pos": [0.35, 4.45, -13.2], "target": [0.35, 4.32, -5.8]},
                {"f": 21, "pos": [0.35, 4.48, -12.6], "target": [0.35, 4.35, -5.8], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "takeoutBag", "handOf": 0, "hands": "R", "offset": [0.0, -0.05, 0.0], "rot": [0, 90, 0]},
        ],
    })

    # ---- S3: kyle_whistle (2.30 - 2.90 s, 18 frames) ----
    # Tight close-up on Officer Kyle blowing sleek red whistle fiercely + subtle side sonic lines (eyes 100% clear!)
    shots.append({
        "id": "s3_kyle_whistle",
        "frames": 18,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "shadow": {"focus": [-1.2, 3.2, -23.0], "extent": 16},
        "actors": [
            {
                "character": "kyleWhistle",
                "pos": [-1.2, -23.0],
                "yaw": 0,
                "clips": [{"clip": "blowWhistle", "at": -10}],
                "faces": [{"f": 0, "v": "angryFrown"}],
                "blink": False,
            },
            {
                "character": "guardCop",
                "pos": [1.5, -26.5],
                "yaw": 0,
                "path": [
                    {"f": 0, "pos": [1.5, -26.5]},
                    {"f": 18, "pos": [1.5, -23.2]},
                ],
                "clips": [{"clip": "copChaseRun", "at": 0}],
                "faces": [{"f": 0, "v": "determined"}],
            },
        ],
        "camera": {
            "fov": 38,
            "keys": [
                {"f": 0, "pos": [-1.15, 4.10, -15.6], "target": [-1.2, 4.26, -23.0]},
                {"f": 18, "pos": [-1.15, 4.14, -15.1], "target": [-1.2, 4.28, -23.0], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 2, "f1": 16, "ampDeg": [0.35, 0.28], "mode": "alt", "decay": 0.4}],
        },
        "vfx": [
            {"type": "whistleWaves", "pos": [-1.2, 4.10, -21.85], "f0": 1},
        ],
    })

    # ---- S4: wall_launch (2.90 - 4.40 s, 45 frames — "PARKOUR!") ----
    # Brian leaps sideways onto right sheer wall & sprints horizontally STRAIGHT UP past both cops clearly framed below!
    shots.append({
        "id": "s4_wall_launch",
        "frames": 45,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [2.0, 12.0, -13.0], "extent": 32},
        "actors": [
            {
                "character": "brian",
                "pos": [0.4, -6.0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [
                        {"f": 0, "pos": [0.4, 0.0, -6.2], "rot": [0, 90, 0]},
                        {"f": 6, "pos": [3.5, 1.9, -8.4], "rot": [-45, 45, 48], "ease": "easeOutQuad"},
                        {"f": 11, "pos": [ALLEY_WALL_R, 4.8, -10.4], "rot": [-90, 0, 90], "ease": "easeInOutSine"},
                        {"f": 45, "pos": [ALLEY_WALL_R, 36.0, -15.2], "rot": [-90, 0, 90], "ease": "easeInQuad"},
                    ],
                },
                "clips": [{"clip": "wallSprint", "at": 0}],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 3, "v": "bigHappy"},
                    {"f": 18, "v": "determined"},
                ],
                "talk": [[2, 16]],
            },
            {
                "character": "kyleCop",
                "pos": [-1.1, -21.0],
                "yaw": 0,
                "path": [
                    {"f": 0, "pos": [-1.1, -21.0]},
                    {"f": 24, "pos": [-0.9, -12.5]},
                    {"f": 45, "pos": [-0.9, -12.5]},
                ],
                "clips": [
                    {"clip": "copChaseRun", "at": 0},
                    {"clip": "copLookUp", "at": 24},
                ],
                "faces": [
                    {"f": 0, "v": "angryFrown"},
                    {"f": 22, "v": "hollowShock"},
                ],
            },
            {
                "character": "guardCop",
                "pos": [1.3, -22.2],
                "yaw": 0,
                "path": [
                    {"f": 0, "pos": [1.3, -22.2]},
                    {"f": 25, "pos": [1.3, -13.6]},
                    {"f": 45, "pos": [1.3, -13.6]},
                ],
                "clips": [
                    {"clip": "copChaseRun", "at": 3},
                    {"clip": "copLookUp", "at": 25},
                ],
                "faces": [
                    {"f": 0, "v": "determined"},
                    {"f": 23, "v": "surprised"},
                ],
            },
        ],
        "camera": {
            "fov": 54,
            "keys": [
                {"f": 0, "pos": [-2.6, 3.8, 4.6], "target": [1.4, 3.6, -12.0]},
                {"f": 18, "pos": [-3.0, 3.6, 2.2], "target": [2.2, 6.8, -13.0], "ease": "easeOutSine"},
                {"f": 45, "pos": [-3.4, 3.4, 0.2], "target": [3.2, 22.0, -15.0], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "takeoutBag", "handOf": 0, "hands": "R", "offset": [0.0, -0.04, 0.0], "rot": [0, 0, 90], "swing": 0.16},
            {
                "type": "wallDust",
                "life": 12,
                "bursts": [
                    {"f": 11, "pos": [5.3, 5.0, -10.5], "dir": [-0.9, -0.3, 0.2], "size": 1.15},
                    {"f": 16, "pos": [5.3, 9.2, -11.2], "dir": [-0.85, -0.4, 0.1], "size": 1.05},
                    {"f": 22, "pos": [5.3, 14.5, -12.0], "dir": [-0.9, -0.4, 0.1], "size": 1.0},
                    {"f": 28, "pos": [5.3, 20.5, -13.0], "dir": [-0.85, -0.5, 0.1], "size": 1.0},
                    {"f": 34, "pos": [5.3, 27.0, -14.0], "dir": [-0.85, -0.5, 0.1], "size": 0.95},
                ],
            },
        ],
    })

    # ---- S5: tower_climb (4.40 - 6.00 s, 48 frames) ----
    # Extreme low angle over shoulders of Kyle & Guard (caps & POLICE backs framing bottom!) looking straight up 21 stories!
    shots.append({
        "id": "s5_tower_climb",
        "frames": 48,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [2.0, 20.0, -14.0], "extent": 44},
        "actors": [
            {
                "character": "brian",
                "pos": [ALLEY_WALL_R, -16.2],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [
                        {"f": 0, "pos": [ALLEY_WALL_R, 28.0, -16.2], "rot": [-90, 0, 90]},
                        {"f": 48, "pos": [ALLEY_WALL_R, 74.0, -16.2], "rot": [-90, 0, 90], "ease": "linear"},
                    ],
                },
                "clips": [{"clip": "wallSprint", "at": 0}],
                "faces": [{"f": 0, "v": "determined"}],
            },
            {
                "character": "kyleCop",
                "pos": [-1.2, -7.8],
                "yaw": 146,
                "clips": [{"clip": "copLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
            },
            {
                "character": "guardCop",
                "pos": [0.7, -8.8],
                "yaw": 138,
                "clips": [{"clip": "copLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "surprised"}],
            },
        ],
        "camera": {
            "fov": 60,
            "keys": [
                {"f": 0, "pos": [-2.2, 3.6, -4.4], "target": [2.2, 10.5, -15.5]},
                {"f": 48, "pos": [-2.5, 3.3, -4.0], "target": [3.5, 34.0, -16.0], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "takeoutBag", "handOf": 0, "hands": "R", "offset": [0.0, -0.04, 0.0], "rot": [0, 0, 90]},
            {
                "type": "wallDust",
                "life": 12,
                "bursts": [
                    {"f": 4, "pos": [5.2, 32.0, -16.2], "dir": [-1.0, -0.5, 0], "size": 1.2},
                    {"f": 12, "pos": [5.2, 40.0, -16.2], "dir": [-1.0, -0.5, 0], "size": 1.2},
                    {"f": 20, "pos": [5.2, 48.0, -16.2], "dir": [-1.0, -0.5, 0], "size": 1.2},
                    {"f": 28, "pos": [5.2, 56.0, -16.2], "dir": [-1.0, -0.5, 0], "size": 1.2},
                    {"f": 36, "pos": [5.2, 64.0, -16.2], "dir": [-1.0, -0.5, 0], "size": 1.2},
                ],
            },
        ],
    })

    # ---- S6: guard_wow (6.00 - 6.60 s, 18 frames — "Wow.") ----
    # Close-up on Officer Guard looking slightly upward totally mesmerized! Low camera lifts visor clear of eyes!
    shots.append({
        "id": "s6_guard_wow",
        "frames": 18,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "shadow": {"focus": [1.5, 3.2, -12.6], "extent": 14},
        "actors": [
            {
                "character": "guardCop",
                "pos": [1.5, -12.6],
                "yaw": 0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [
                    {"f": 0, "v": "amazed"},
                    {"f": 5, "v": "ooo"},
                    {"f": 13, "v": "amazed"},
                ],
                "talk": [[3, 14]],
                "look": [0.0, -0.04],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 38,
            "keys": [
                {"f": 0, "pos": [1.45, 3.72, -6.2], "target": [1.5, 4.44, -12.6]},
                {"f": 18, "pos": [1.45, 3.76, -5.8], "target": [1.5, 4.46, -12.6], "ease": "easeOutSine"},
            ],
        },
        "vfx": [],
    })

    # ---- S7: facade_sprint (6.60 - 8.10 s, 45 frames — sprint up past windows, brake & knock-knock!) ----
    # Brian turns smoothly from facing straight UP (rx=-90) to facing 3/4 UP+CAMERA (rx=-48) right beside Josh's window!
    shots.append({
        "id": "s7_facade_sprint",
        "frames": 45,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [4.0, 96.0, -15.5], "extent": 26},
        "actors": [
            {
                "character": "brian",
                "pos": [ALLEY_WALL_R, -13.6],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [
                        {"f": 0, "pos": [ALLEY_WALL_R, 71.0, -14.0], "rot": [-90, 0, 90]},
                        {"f": 25, "pos": [ALLEY_WALL_R, 96.6, -13.5], "rot": [-90, 0, 90], "ease": "easeOutQuad"},
                        {"f": 32, "pos": [ALLEY_WALL_R, 96.6, -13.5], "rot": [-48, 0, 90], "ease": "easeInOutSine"},
                        {"f": 45, "pos": [ALLEY_WALL_R, 96.6, -13.5], "rot": [-48, 0, 90]},
                    ],
                },
                "clips": [
                    {"clip": "wallSprint", "at": 0},
                    {"clip": "wallKnock", "at": 29},
                ],
                "faces": [
                    {"f": 0, "v": "determined"},
                    {"f": 26, "v": "confident"},
                ],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [-5.2, 71.5, -7.2], "target": [2.8, 72.0, -14.2]},
                {"f": 26, "pos": [-5.2, 97.4, -7.6], "target": [3.2, 97.0, -14.8], "ease": "easeOutQuad"},
                {"f": 45, "pos": [-4.8, 97.6, -8.2], "target": [3.6, 97.0, -15.2], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "slidingWindow", "open": 0.0},
            {"type": "takeoutBag", "handOf": 0, "hands": "R", "offset": [0.0, -0.05, 0.0], "rot": [0, 0, 90], "swing": 0.12},
            {
                "type": "wallDust",
                "life": 11,
                "bursts": [
                    {"f": 3, "pos": [5.3, 74.5, -14.0], "dir": [-0.9, -0.5, 0.2], "size": 1.0},
                    {"f": 9, "pos": [5.3, 81.5, -13.8], "dir": [-0.9, -0.5, 0.2], "size": 1.0},
                    {"f": 16, "pos": [5.3, 89.0, -13.6], "dir": [-0.9, -0.5, 0.2], "size": 1.0},
                    {"f": 24, "pos": [5.3, 96.4, -13.5], "dir": [-1.1, 0.3, 0.3], "size": 1.25},
                ],
            },
        ],
    })

    # ---- S8: josh_window (8.10 - 8.85 s, 23 frames — Josh slides window open & freezes in shock!) ----
    # Clean framing: Josh's FULL face unobstructed above the sill, sliding glass opens smoothly, sunlit room behind!
    shots.append({
        "id": "s8_josh_window",
        "frames": 23,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "shadow": {"focus": [5.8, 97.0, -17.0], "extent": 16},
        "actors": [
            {
                "character": "josh",
                "pos": [6.65, -16.8],
                "y": HERO_FLOOR_Y,
                "yaw": -90,
                "clips": [{"clip": "windowSlideOpen", "at": -10}],
                "faces": [
                    {"f": 0, "v": "thinking"},
                    {"f": 8, "v": "surprised"},
                    {"f": 13, "v": "hollowShock"},
                ],
                "look": [-0.025, 0.0],
                "blink": False,
            },
            {
                "character": "brian",
                "pos": [ALLEY_WALL_R, -13.2],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [{"f": 0, "pos": [ALLEY_WALL_R, 96.6, -13.2], "rot": [-44, 0, 90]}],
                },
                "clips": [{"clip": "handOrder", "at": 0}],
                "faces": [{"f": 0, "v": "confident"}],
            },
        ],
        "camera": {
            "fov": 42,
            "keys": [
                {"f": 0, "pos": [-0.6, 98.1, -21.6], "target": [6.2, 97.5, -16.9]},
                {"f": 23, "pos": [-0.1, 98.05, -21.0], "target": [6.2, 97.5, -16.9], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "slidingWindow", "openKeys": [{"f": 0, "v": 0.0}, {"f": 10, "v": 1.0, "ease": "snap"}]},
            {"type": "takeoutBag", "handOf": 1, "hands": "L", "offset": [0.0, -0.05, 0.0], "rot": [0, 90, 0]},
        ],
    })

    # ---- S9: hand_order (8.85 - 10.45 s, 48 frames — "Your order." + ZERO-OVERLAP bag hand-off!) ----
    # Both Josh (left, inside window, knees 100% behind wall!) and Brian (right, full body horizontal!) cleanly framed!
    shots.append({
        "id": "s9_hand_order",
        "frames": 48,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "shadow": {"focus": [4.6, 97.0, -15.0], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [ALLEY_WALL_R, -13.4],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [{"f": 0, "pos": [ALLEY_WALL_R, 96.4, -13.4], "rot": [-78, 0, 90]}],
                },
                "clips": [{"clip": "handOrder", "at": 0}],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 18, "v": "bigHappy"},
                    {"f": 34, "v": "wink"},
                ],
                "talk": [[3, 21]],
            },
            {
                "character": "josh",
                "pos": [6.85, -17.0],
                "y": HERO_FLOOR_Y,
                "yaw": -90,
                "clips": [{"clip": "windowHoldBag", "at": -10}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 30, "v": "surprised"},
                ],
                "look": [-0.03, 0.0],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 50,
            "keys": [
                {"f": 0, "pos": [-6.8, 102.2, -12.6], "target": [4.2, 96.6, -15.0]},
                {"f": 48, "pos": [-6.2, 101.9, -13.0], "target": [4.4, 96.6, -15.1], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "slidingWindow", "open": 1.0},
            {
                # Smooth transfer from Brian's outstretched LEFT hand directly into Josh's hands right at the sill!
                "type": "takeoutBag",
                "handOf": 0,
                "hands": "L",
                "handUntil": 22,
                "offset": [0.0, -0.05, 0.0],
                "rot": [0, 90, 0],
                "keys": [
                    {"f": 22, "pos": [3.55, 97.15, -15.35], "rot": [0, 90, 0]},
                    {"f": 32, "pos": [5.25, 96.95, -16.95], "rot": [0, 90, 0], "ease": "easeOutQuad"},
                    {"f": 48, "pos": [5.45, 96.90, -16.95], "rot": [0, 90, 0]},
                ],
            },
        ],
    })

    # ---- S10: vertigo_finale (10.45 - 12.65 s, 66 frames = 2.20 s HELD VERTIGO REACTION FINALE!) ----
    # High-angle vertigo reveal: FULL stunned Josh holding bag in window (top-left) + smug upward-facing Brian (rot=[-76,0,90]) + 20-story drop to tiny cops!
    shots.append({
        "id": "s10_vertigo_finale",
        "frames": 66,
        "set": "parkourAlley",
        "look": "CINEMA_DAY",
        "shadow": {"focus": [4.4, 97.0, -15.2], "extent": 20},
        "actors": [
            {
                "character": "brian",
                "pos": [ALLEY_WALL_R, -13.4],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "keys": [{"f": 0, "pos": [ALLEY_WALL_R, 96.4, -13.4], "rot": [-64, 0, 90]}],
                },
                "clips": [{"clip": "wallChill", "at": -10}],
                "faces": [
                    {"f": 0, "v": "smug"},
                    {"f": 36, "v": "confident"},
                ],
                "look": [0.0, -0.02],
                "blink": True,
            },
            {
                "character": "josh",
                "pos": [6.85, -17.0],
                "y": HERO_FLOOR_Y,
                "yaw": -90,
                "clips": [{"clip": "windowHoldBag", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
                "look": [-0.03, 0.01],
                "blink": False,
            },
            # Tiny cops 95 stories below on the sunlit alley asphalt!
            {
                "character": "kyleCop",
                "pos": [-0.8, -12.0],
                "yaw": 150,
                "clips": [{"clip": "copLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
            },
            {
                "character": "guardCop",
                "pos": [1.5, -13.2],
                "yaw": 140,
                "clips": [{"clip": "copLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "surprised"}],
            },
        ],
        "camera": {
            "fov": 60,
            "roll": 6,
            "keys": [
                {"f": 0, "pos": [-5.8, 106.8, -14.2], "target": [3.8, 90.0, -15.5]},
                {"f": 66, "pos": [-5.2, 106.2, -14.6], "target": [4.0, 91.2, -15.5], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "slidingWindow", "open": 1.0},
            {
                "type": "takeoutBag",
                "keys": [{"f": 0, "pos": [5.45, 96.90, -16.95], "rot": [0, 90, 0]}],
            },
        ],
    })

    return shots


def make_sheet_shots(shots):
    """8-view Empire Cinema review sheet inspecting every key asset, outfit, set zone & hero angle."""
    s1, s2, s3, s4, s5, s8, s9, s10 = shots[0], shots[1], shots[2], shots[3], shots[4], shots[7], shots[8], shots[9]

    def tile(src, name, start_at, pos=None, target=None, fov=None, roll=None):
        t = copy.deepcopy(src)
        t["id"] = name
        t["frames"] = 1
        t["startAt"] = start_at
        if pos is not None:
            cam = {"fov": fov or 47, "keys": [{"f": 0, "pos": pos, "target": target}]}
            if roll is not None:
                cam["roll"] = roll
            t["camera"] = cam
        return t

    return [
        tile(s1, "v1_alley_chase", 20),                                                                          # 1. Upgraded brick alley + Brian back/deliveryPack + tunnel cops
        tile(s2, "v2_brian_cu", 14),                                                                             # 2. Brian close-up (ES cap + purple jacket + straps + smirk)
        tile(s3, "v3_kyle_whistle", 8),                                                                          # 3. Officer Kyle (policeCap + OFC. KYLE + gold badge + red whistle)
        tile(s4, "v4_wall_parkour", 24),                                                                         # 4. Brian running horizontally straight up the right skyscraper wall
        tile(s5, "v5_tower_scale", 24),                                                                          # 5. Low-angle 21-story sandstone-and-steel skyscraper & skyline
        tile(s8, "v6_josh_apt", 18),                                                                             # 6. Josh's 20th-floor apartment interior + open sliding window + plant
        tile(s9, "v7_hand_order", 20),                                                                           # 7. Horizontal wall hand-off of ES Express takeout bag to Josh
        tile(s10, "v8_vertigo", 30),                                                                             # 8. High-angle vertigo finale with tiny cops & botanical boulevard below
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
    # Key exact action moments (in global seconds) for mix_audio.py
    ev["cues"] = {
        "run_start": round(starts["s1_alley_skid"] / fps, 3),
        "skid_start": round((starts["s1_alley_skid"] + 27) / fps, 3),
        "smirk_pop": round((starts["s2_brian_smirk"] + 9) / fps, 3),
        "whistle_start": round((starts["s3_kyle_whistle"] + 1) / fps, 3),
        "parkour_shout": round((starts["s4_wall_launch"] + 2) / fps, 3),
        "chase_beat_start": round((starts["s4_wall_launch"] + 15) / fps, 3),
        "chase_beat_end": round((starts["s6_guard_wow"] - 1) / fps, 3),
        "guard_wow": round((starts["s6_guard_wow"] + 2) / fps, 3),
        "facade_beat_start": round((starts["s7_facade_sprint"] + 0) / fps, 3),
        "facade_brake": round((starts["s7_facade_sprint"] + 22) / fps, 3),
        "window_knock": round((starts["s7_facade_sprint"] + 33) / fps, 3),
        "window_slide": round((starts["s8_josh_window"] + 1) / fps, 3),
        "your_order": round((starts["s9_hand_order"] + 3) / fps, 3),
        "bag_rustle": round((starts["s9_hand_order"] + 25) / fps, 3),
        "cool_beat_drop": round((starts["s10_vertigo_finale"] + 0) / fps, 3),
    }
    return ev


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    cast = build_cast()
    shots = make_shots()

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
                c["startAt"] = max(0, min(s["frames"] - 1, int(round(s["frames"] * frac))))
                c["frames"] = 1
                board_shots.append(c)
        out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": board_shots, "cast": cast}, "captions": []}
        with open(os.path.join(HERE, "board.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"wrote board.json ({len(board_shots)} frames)")
    elif mode == "--sheet":
        sheet_shots = make_sheet_shots(shots)
        out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": sheet_shots, "cast": cast}, "captions": []}
        with open(os.path.join(HERE, "sheet.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"wrote sheet.json ({len(sheet_shots)} views)")
    else:
        out = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast},
            "captions": [],
            "audio": "funny-parkour-wall_roblox_audio.wav",
        }
        with open(os.path.join(HERE, "final.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(f"wrote final.json ({len(shots)} shots, {ev['totalFrames']} frames = {ev['totalSec']} s)")


if __name__ == "__main__":
    main()
