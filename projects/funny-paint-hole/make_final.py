"""Generator for funny-paint-hole ("It's Just Paint... Right?").
Writes cast.json, final.json, events.json (and board.json with --board).
Follows Empire Cinema graphics standard:
  CINEMA_DAY / CINEMA_NIGHT + AgX + PMREM HDRI + PBR londonStreet + cinemaAvatar + zero Z-fighting!
Usage: python projects/funny-paint-hole/make_final.py [--board]
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

PIT_BOTTOM_Y = -28.0


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))
    return {
        "brian": copy.deepcopy(base["brian"]),
        "kyle": copy.deepcopy(base["kyle"]),
        "maya": copy.deepcopy(base["maya"]),
        "josh": copy.deepcopy(base["josh"]),
        "nana": copy.deepcopy(base["nana"]),
        "baker": copy.deepcopy(base["baker"]),
    }


def bystanders(mood_josh="worried", mood_maya="worried", mood_nana="calm", mood_baker="calm"):
    """Lively Empire Studios cast watching from behind the 3D cracked pit on the London promenade."""
    return [
        {
            "character": "josh",
            "pos": [-4.4, -5.6],
            "yaw": 24,
            "clips": [{"clip": "rest", "at": 0}],
            "faces": [{"f": 0, "v": mood_josh}],
            "look": [0.015, 0.02],
        },
        {
            "character": "maya",
            "pos": [4.3, -5.5],
            "yaw": -26,
            "clips": [{"clip": "rest", "at": 0}],
            "faces": [{"f": 0, "v": mood_maya}],
            "look": [-0.015, 0.02],
        },
        {
            "character": "nana",
            "pos": [-2.2, -7.2],
            "yaw": 12,
            "clips": [{"clip": "rest", "at": 0}],
            "faces": [{"f": 0, "v": mood_nana}],
            "look": [0.008, 0.02],
        },
        {
            "character": "baker",
            "pos": [2.2, -7.4],
            "yaw": -14,
            "clips": [{"clip": "rest", "at": 0}],
            "faces": [{"f": 0, "v": mood_baker}],
            "look": [-0.008, 0.02],
        },
    ]


def make_shots():
    shots = []

    # =========================================================================
    # S1: s1_brian_mock (0.00 - 2.60 s, 78 frames)
    # Wide sunlit London promenade: bystanders nervously watch the 3D painted staircase pit.
    # Brian walks confidently to the back edge, points & laughs ("Hehehe... It's FAKE! Haha!"),
    # then winds up and leaps triumphantly straight onto the middle of the pit!
    # =========================================================================
    shots.append({
        "id": "s1_brian_mock",
        "frames": 78,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 2.5, -2.5], "extent": 24},
        "actors": [
            {
                "character": "brian",
                "pos": [5.4, -3.5],
                "contactShadow": 0.0,
                "path": [
                    {"f": 0, "pos": [5.4, -3.5], "y": 0.0},
                    {"f": 18, "pos": [0.0, -3.5], "y": 0.0},
                    {"f": 58, "pos": [0.0, -3.35], "y": 0.0},
                    {"f": 65, "pos": [0.0, -3.25], "y": 0.0},
                    {"f": 71, "pos": [0.0, -1.35], "y": 2.05},
                    {"f": 77, "pos": [0.0, 0.0], "y": 0.15},
                ],
                "yawKeys": [
                    {"f": 0, "v": -90},
                    {"f": 16, "v": -90},
                    {"f": 23, "v": 0, "ease": "easeOutSine"},
                    {"f": 77, "v": 0},
                ],
                "clips": [
                    {"clip": "walk", "at": 0},
                    {"clip": "mockPoint", "at": 20},
                    {"clip": "heroLeapPit", "at": 59},
                ],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 22, "v": "smug"},
                    {"f": 34, "v": "laugh"},
                    {"f": 52, "v": "bigHappy"},
                    {"f": 65, "v": "bigHappy"},
                ],
                "talk": [[23, 30], [32, 46], [48, 56]],
                "look": [0.0, 0.01],
            },
            # Bystanders react to Brian jumping!
            {
                "character": "josh",
                "pos": [-4.4, -5.6],
                "yaw": 24,
                "clips": [{"clip": "rest", "at": 0}, {"clip": "startle", "at": 68}],
                "faces": [{"f": 0, "v": "worried"}, {"f": 68, "v": "surprised"}],
                "look": [0.015, 0.015],
            },
            {
                "character": "maya",
                "pos": [4.3, -5.5],
                "yaw": -26,
                "clips": [{"clip": "rest", "at": 0}, {"clip": "startle", "at": 69}],
                "faces": [{"f": 0, "v": "worried"}, {"f": 69, "v": "fright"}],
                "look": [-0.015, 0.015],
            },
            {
                "character": "nana",
                "pos": [-2.2, -7.2],
                "yaw": 12,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "suspicious"}, {"f": 68, "v": "surprised"}],
                "look": [0.008, 0.015],
            },
            {
                "character": "baker",
                "pos": [2.2, -7.4],
                "yaw": -14,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "calm"}, {"f": 69, "v": "surprised"}],
                "look": [-0.008, 0.015],
            },
        ],
        "camera": {
            "fov": 50,
            "keys": [
                {"f": 0, "pos": [0.0, 5.5, 12.2], "target": [0.0, 2.2, -1.6]},
                {"f": 55, "pos": [0.0, 5.2, 11.2], "target": [0.0, 2.35, -1.8], "ease": "easeInOutSine"},
                {"f": 77, "pos": [0.0, 5.1, 10.8], "target": [0.0, 2.55, -0.6], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "pitDust",
                "life": 14,
                "bursts": [
                    {"f": 65, "pos": [0.0, 0.0, -3.25], "size": 1.15, "count": 8},
                ],
            },
        ],
    })

    # =========================================================================
    # S2: s2_fall_abyss (2.60 - 4.73 s, 64 frames)
    # Dramatic top-down vertigo camera looking STRAIGHT DOWN into the cracked stone pit!
    # Brian drops straight through the "paint" into the endless black abyss, face-up & screaming
    # ("WHOA! AAAAAH!!"), tumbling smaller and smaller until swallowed by the void!
    # =========================================================================
    shots.append({
        "id": "s2_fall_abyss",
        "frames": 64,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, -4.0, 0.0], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "attach": {
                    "to": "world",
                    "offset": [0.0, -2.5, 0.0],
                    "keys": [
                        # Starts cleanly below upper stairs (y = -2.4, z = +0.35) so head & cap clear all treads 100%!
                        {"f": 0, "pos": [0.0, -2.4, 0.35], "rot": [-74, 0, 0]},
                        {"f": 12, "pos": [0.0, -6.5, 0.15], "rot": [-82, 48, 22], "ease": "easeInQuad"},
                        {"f": 32, "pos": [0.0, -20.5, 0.0], "rot": [-96, 195, 110], "ease": "linear"},
                        {"f": 54, "pos": [0.0, -47.0, 0.0], "rot": [-108, 390, 240], "ease": "easeInQuad"},
                        {"f": 63, "pos": [0.0, -60.0, 0.0], "rot": [-115, 490, 310], "ease": "linear"},
                    ],
                },
                "clips": [{"clip": "abyssTumble", "at": -10}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 8, "v": "terror"},
                ],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 52,
            "keys": [
                {"f": 0, "pos": [0.0, 9.8, 1.35], "target": [0.0, -12.0, 0.0]},
                {"f": 24, "pos": [0.0, 7.6, 0.85], "target": [0.0, -24.0, 0.0], "ease": "easeInOutSine"},
                {"f": 63, "pos": [0.0, 6.4, 0.55], "target": [0.0, -42.0, 0.0], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 0, "f1": 22, "ampDeg": [0.65, 0.55], "mode": "random", "decay": 0.45}],
        },
        "vfx": [
            {"type": "worldAnchor"},
        ],
    })

    # =========================================================================
    # S3: s3_respawn_pad (4.73 - 6.43 s, 51 frames)
    # Crisp medium-close shot of Brian respawning onto a classic metallic Roblox Spawn Pad
    # on the sidewalk left of the pit (x = -5.4, z = -3.4), with cyan-white forcefield rings!
    # Stunned -> checks hands -> turns head smoothly LEFT (+headYaw) straight toward the pit!
    # =========================================================================
    shots.append({
        "id": "s3_respawn_pad",
        "frames": 51,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [-5.4, 2.5, -3.4], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [-5.4, -3.4],
                "y": 0.25,
                "yaw": 12,
                "contactShadow": 0.0,
                "squashKeys": [
                    {"f": 0, "v": -0.45},
                    {"f": 5, "v": 0.22, "ease": "easeOutSine"},
                    {"f": 11, "v": 0.0, "ease": "easeInOutSine"},
                ],
                "clips": [{"clip": "respawnLook", "at": 0}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 14, "v": "surprised"},
                    {"f": 32, "v": "uhOh"},
                ],
                "look": [0.0, 0.0],
            },
            # Distant bystanders still in frame behind
            {
                "character": "josh",
                "pos": [-4.4, -8.2],
                "yaw": 20,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "surprised"}],
            },
            {
                "character": "nana",
                "pos": [-1.8, -8.6],
                "yaw": -16,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "worried"}],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [-3.4, 4.45, 6.2], "target": [-5.4, 2.75, -3.4]},
                {"f": 50, "pos": [-3.6, 4.35, 5.5], "target": [-5.4, 2.85, -3.4], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "spawnPad", "pos": [-5.4, 0.0, -3.4], "burstF": 0},
        ],
    })

    # =========================================================================
    # S4: s4_kyle_walk_bounce (6.43 - 9.23 s, 84 frames)
    # 3/4 street angle across the pit: Kyle (wearing his red/black bomber & headphones)
    # casually strolls RIGHT ONTO the middle of the hole as if it's solid concrete,
    # stops dead-center, smirks toward Brian, and does TWO joyful bouncy hops on top of it!
    # =========================================================================
    shots.append({
        "id": "s4_kyle_walk_bounce",
        "frames": 84,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 2.5, -1.0], "extent": 24},
        "actors": [
            {
                "character": "kyle",
                "pos": [5.4, 0.0],
                "contactShadow": 0.55,
                "path": [
                    {"f": 0, "pos": [5.4, 0.0], "y": 0.0},
                    {"f": 28, "pos": [0.0, 0.0], "y": 0.0},
                    # Bounce 1 (f 34..54): squat -> high hop -> solid land
                    {"f": 39, "pos": [0.0, 0.0], "y": 0.0},
                    {"f": 45, "pos": [0.0, 0.0], "y": 1.65},
                    {"f": 52, "pos": [0.0, 0.0], "y": 0.0},
                    # Bounce 2 (f 58..78): squat -> higher hop -> solid land
                    {"f": 63, "pos": [0.0, 0.0], "y": 0.0},
                    {"f": 69, "pos": [0.0, 0.0], "y": 1.85},
                    {"f": 76, "pos": [0.0, 0.0], "y": 0.0},
                    {"f": 83, "pos": [0.0, 0.0], "y": 0.0},
                ],
                "yawKeys": [
                    {"f": 0, "v": -90},
                    {"f": 26, "v": -90},
                    {"f": 33, "v": -28, "ease": "easeOutSine"},
                    {"f": 83, "v": -28},
                ],
                "squashKeys": [
                    {"f": 0, "v": 0.0},
                    {"f": 38, "v": 0.25, "ease": "easeOutSine"},
                    {"f": 43, "v": -0.18, "ease": "easeOutSine"},
                    {"f": 52, "v": 0.28, "ease": "easeOutSine"},
                    {"f": 56, "v": 0.0, "ease": "easeInOutSine"},
                    {"f": 62, "v": 0.25, "ease": "easeOutSine"},
                    {"f": 67, "v": -0.18, "ease": "easeOutSine"},
                    {"f": 76, "v": 0.26, "ease": "easeOutSine"},
                    {"f": 81, "v": 0.0, "ease": "easeInOutSine"},
                ],
                "clips": [
                    {"clip": "walk", "at": 0},
                    {"clip": "holeBounce", "at": 33},
                ],
                "faces": [
                    {"f": 0, "v": "cocky"},
                    {"f": 32, "v": "smug"},
                    {"f": 42, "v": "bigHappy"},
                    {"f": 66, "v": "laugh"},
                ],
                "look": [-0.015, 0.0],
            },
            # Bystanders watching Kyle bounce on thin air in amazement!
            *bystanders(mood_josh="amazed", mood_maya="amazed", mood_nana="surprised", mood_baker="amazed"),
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [-8.0, 4.7, 10.0], "target": [1.2, 2.4, -0.4]},
                {"f": 34, "pos": [-7.0, 4.6, 9.5], "target": [0.0, 2.6, -0.2], "ease": "easeInOutSine"},
                {"f": 83, "pos": [-6.5, 4.5, 9.1], "target": [0.0, 2.75, -0.2], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "pitDust",
                "life": 12,
                "bursts": [
                    {"f": 52, "pos": [0.0, 0.0, 0.0], "size": 1.1, "count": 8},
                    {"f": 76, "pos": [0.0, 0.0, 0.0], "size": 1.2, "count": 9},
                ],
            },
        ],
    })

    # =========================================================================
    # S5: s5_brian_huh (9.23 - 10.63 s, 42 frames)
    # Razor-sharp front close-up on Brian staring in total disbelief ("Huh?!")
    # -> thinking -> determined smirk ("Wait... then it IS solid!").
    # Bright sunlit face, clean headroom, London townhouses & red bus softly behind!
    # =========================================================================
    shots.append({
        "id": "s5_brian_huh",
        "frames": 42,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [-5.4, 3.2, -3.4], "extent": 14},
        "actors": [
            {
                "character": "brian",
                "pos": [-5.4, -3.4],
                "y": 0.25,
                "yaw": 34,
                "contactShadow": 0.0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [
                    {"f": 0, "v": "surprised"},
                    {"f": 18, "v": "suspicious"},
                    {"f": 30, "v": "determined"},
                ],
                "talk": [[5, 16]],
                "look": [0.025, 0.0],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 35,
            "keys": [
                {"f": 0, "pos": [-1.6, 4.55, 2.5], "target": [-5.4, 4.48, -3.4]},
                {"f": 14, "pos": [-2.0, 4.55, 1.9], "target": [-5.4, 4.50, -3.4], "ease": "easeOutSine"},
                {"f": 41, "pos": [-2.15, 4.55, 1.65], "target": [-5.4, 4.50, -3.4], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {"type": "spawnPad", "pos": [-5.4, 0.0, -3.4], "burstF": -100},
        ],
    })

    # =========================================================================
    # S6: s6_cautious_test_fall (10.63 - 13.03 s, 72 frames)
    # Front-3/4 two-shot across the pit:
    # Kyle stands smugly on the LEFT half of the pit (x = -1.25, z = 0.0) on "solid" paint!
    # Brian creeps carefully from the RIGHT rim, taps the surface cautiously with his foot,
    # shifts weight onto x = +1.05, FREEZES for 8 hilarious Looney-Tunes frames ("Uh-oh!"),
    # looking straight at the camera — and PLUMMETS straight through while Kyle bursts out laughing!
    # =========================================================================
    shots.append({
        "id": "s6_cautious_test_fall",
        "frames": 72,
        "set": "londonStreet",
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 2.5, -1.0], "extent": 22},
        "actors": [
            {
                "character": "brian",
                "pos": [4.2, 0.0],
                "contactShadow": 0.0,
                "path": [
                    {"f": 0, "pos": [4.2, 0.0], "y": 0.0},
                    {"f": 16, "pos": [2.85, 0.0], "y": 0.0},
                    # Cautious foot tap at edge (f 16..34)
                    {"f": 34, "pos": [2.85, 0.0], "y": 0.0},
                    # Steps bravely onto the hole next to Kyle (f 34..44)
                    {"f": 44, "pos": [1.1, 0.0], "y": 0.0},
                    # Looney-Tunes gravity hover freeze! (f 44..53)
                    {"f": 53, "pos": [1.1, 0.0], "y": 0.0},
                    # Plummets straight down like a rock! (f 53..71 — timed so f 62 catches him mid-drop!)
                    {"f": 61, "pos": [1.1, 0.0], "y": -3.2},
                    {"f": 71, "pos": [1.1, 0.0], "y": -16.5},
                ],
                "yawKeys": [
                    {"f": 0, "v": -90},
                    {"f": 38, "v": -90},
                    {"f": 45, "v": 0, "ease": "easeOutSine"},
                    {"f": 71, "v": 0},
                ],
                "clips": [
                    {"clip": "walk", "at": 0},
                    {"clip": "cautiousTap", "at": 16},
                    {"clip": "walk", "at": 34},
                    {"clip": "gravityFreeze", "at": 44},
                    {"clip": "abyssTumble", "at": 54},
                ],
                "faces": [
                    {"f": 0, "v": "determined"},
                    {"f": 16, "v": "suspicious"},
                    {"f": 36, "v": "confident"},
                    {"f": 44, "v": "uhOh"},
                    {"f": 54, "v": "terror"},
                ],
                "talk": [[45, 52]],
                "look": [0.0, 0.0],
            },
            {
                "character": "kyle",
                "pos": [-1.1, 0.0],
                "contactShadow": 0.55,
                "yawKeys": [
                    {"f": 0, "v": 75},
                    {"f": 46, "v": 75},
                    {"f": 56, "v": 25, "ease": "easeOutSine"},
                    {"f": 71, "v": 15},
                ],
                "clips": [
                    {"clip": "handsOnHips", "at": -10},
                    {"clip": "laughBelly", "at": 54},
                ],
                "faces": [
                    {"f": 0, "v": "smug"},
                    {"f": 44, "v": "cocky"},
                    {"f": 54, "v": "laugh"},
                ],
                "talk": [[55, 70]],
            },
            *bystanders(mood_josh="suspicious", mood_maya="worried", mood_nana="calm", mood_baker="calm"),
        ],
        "camera": {
            "fov": 50,
            "keys": [
                {"f": 0, "pos": [0.2, 4.9, 12.2], "target": [0.1, 2.45, -0.3]},
                {"f": 44, "pos": [0.1, 4.7, 11.4], "target": [0.0, 2.45, -0.2], "ease": "easeInOutSine"},
                {"f": 71, "pos": [0.0, 4.8, 11.0], "target": [0.0, 2.0, -0.1], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "pitDust",
                "life": 11,
                "bursts": [
                    {"f": 23, "pos": [2.2, 0.0, 0.0], "size": 0.65, "count": 5},
                    {"f": 54, "pos": [1.1, 0.0, 0.0], "size": 1.3, "count": 10},
                ],
            },
        ],
    })

    # =========================================================================
    # S7: s7_brian_bottom_punchline (13.03 - 15.23 s, 66 frames — HELD 2.2s REACTION CLOSE-UP!)
    # Empire Studios punchline twist: Brian sits flat & dazed at the dark stone bottom of the pit
    # inside a dramatic volumetric shaft of London daylight (spilled grey paint bucket, brush &
    # the real guy's dropped smartphone right beside him!).
    # He looks straight up at the distant sunlit shaft while Kyle's laugh echoes from far above,
    # then slowly turns his gaze deadpan straight into the camera with an iconic slow blink!
    # =========================================================================
    shots.append({
        "id": "s7_brian_bottom_punchline",
        "frames": 66,
        "set": "londonStreet",
        "setParams": {"pitBottom": True, "redBus": False},
        "look": "CINEMA_NIGHT",
        "lookOverrides": {
            "fog": {"color": "#111622", "density": 0.004},
            "lights": {
                "hemi": {"sky": "#7c94b8", "ground": "#221e1c", "intensity": 0.42},
                "key": {"color": "#fff0d6", "intensity": 2.35, "from": [0.15, 0.92, 0.42], "shadow": True, "radius": 2.4},
                "rim": {"color": "#94c4ff", "intensity": 0.72, "from": [-0.55, 0.55, -0.68]},
            },
        },
        "motionBlur": "off",
        "shadow": {"focus": [0.0, PIT_BOTTOM_Y + 2.0, 0.0], "extent": 12},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, -0.35],
                "y": PIT_BOTTOM_Y,
                "yaw": 0,
                "contactShadow": 0.65,
                "clips": [{"clip": "pitSitDazed", "at": -10}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 22, "v": "doneStare"},
                    {"f": 46, "v": "doneBlink"},
                    {"f": 52, "v": "doneStare"},
                ],
                "look": [0.0, 0.0],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [0.15, PIT_BOTTOM_Y + 2.85, 8.1], "target": [0.0, PIT_BOTTOM_Y + 2.0, -0.15]},
                {"f": 34, "pos": [0.08, PIT_BOTTOM_Y + 2.70, 7.2], "target": [0.0, PIT_BOTTOM_Y + 2.12, -0.15], "ease": "easeInOutSine"},
                {"f": 65, "pos": [0.0, PIT_BOTTOM_Y + 2.60, 6.6], "target": [0.0, PIT_BOTTOM_Y + 2.18, -0.15], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "sunShaft", "pos": [0.0, PIT_BOTTOM_Y, -0.25], "height": 22.0, "intensity": 0.16},
            {"type": "paintBucketProp", "pos": [1.35, PIT_BOTTOM_Y, 0.72]},
        ],
    })

    return shots


def main():
    board_mode = "--board" in sys.argv
    cast = build_cast()
    shots = make_shots()
    json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=2)

    t = 0
    events = {"fps": 30, "shots": {}}
    for s in shots:
        events["shots"][s["id"]] = {"start": t, "frames": s["frames"], "start_s": round(t / 30.0, 4)}
        t += s["frames"]
    events["total_frames"] = t
    events["total_s"] = round(t / 30.0, 4)

    s1 = events["shots"]["s1_brian_mock"]["start"]
    s2 = events["shots"]["s2_fall_abyss"]["start"]
    s3 = events["shots"]["s3_respawn_pad"]["start"]
    s4 = events["shots"]["s4_kyle_walk_bounce"]["start"]
    s5 = events["shots"]["s5_brian_huh"]["start"]
    s6 = events["shots"]["s6_cautious_test_fall"]["start"]
    s7 = events["shots"]["s7_brian_bottom_punchline"]["start"]

    events["marks"] = {
        "brian_walk_start": s1 + 1,
        "brian_fake_laugh": s1 + 21,
        "brian_leap": s1 + 65,
        "fall_start": s2,
        "fall_scream": s2 + 2,
        "fall_oof_thud": s2 + 54,
        "respawn_chime": s3,
        "kyle_walk_start": s4 + 2,
        "kyle_bounce_1": s4 + 39,
        "kyle_land_1": s4 + 52,
        "kyle_bounce_2": s4 + 63,
        "kyle_land_2": s4 + 76,
        "brian_huh": s5 + 5,
        "cautious_tap": s6 + 22,
        "brian_uh_oh": s6 + 44,
        "brian_fall_2": s6 + 53,
        "kyle_laugh": s6 + 55,
        "pit_bottom_cut": s7,
        "pit_slow_blink": s7 + 46,
    }
    json.dump(events, open(os.path.join(HERE, "events.json"), "w", encoding="utf-8"), indent=2)

    if board_mode:
        # 3 frames per shot (15%, 55%, 88%) -> thorough QA across start, mid & end of every shot!
        board_shots = []
        for s in shots:
            for frac, tag in [(0.15, "15"), (0.55, "55"), (0.88, "88")]:
                st = copy.deepcopy(s)
                st["id"] = f"{s['id']}_{tag}"
                st["startAt"] = max(0, min(s["frames"] - 1, int(round((s["frames"] - 1) * frac))))
                st["frames"] = 1
                board_shots.append(st)
        payload = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": board_shots, "cast": cast},
            "captions": [],
        }
        json.dump(payload, open(os.path.join(HERE, "board.json"), "w", encoding="utf-8"), indent=2)
        print(f"Wrote board.json ({len(board_shots)} board frames across {len(shots)} shots, total {t}f = {t/30:.2f}s)")
    else:
        payload = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast},
            "captions": [],
            "audio": "funny-paint-hole_roblox_audio.wav",
        }
        json.dump(payload, open(os.path.join(HERE, "final.json"), "w", encoding="utf-8"), indent=2)
        print(f"Wrote final.json ({len(shots)} shots, total {t}f = {t/30:.2f}s)")


if __name__ == "__main__":
    main()
