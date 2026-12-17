"""Generator for funny-egg-catch ("Haaland Catches An Egg — Empire Studios Remix").
Writes cast.json, final.json, events.json (and board.json with --board).
Follows Empire Cinema graphics standard: CINEMA_LIVING (AgX + PMREM HDRI + 4K shadows + GTAO + cinemaAvatar)
+ PBR eggKitchen with golden-purple ES medallion island + permanent cast members marcus (#10) & erik (#9).

Usage:
  python projects/funny-egg-catch/make_final.py [--board]
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

# Island left face = x 4.0, countertop top = y 2.88, front face = z +1.25 (ES medallion at x=6.4, y=1.48, z=1.356).
# Marcus stands behind the island at x=6.2, z=-2.40, y=0.22 so his #10 jersey reads cleanly above the marble edge!
MARCUS_POS = [6.2, -2.40]
MARCUS_Y = 0.22
# Erik stuck inside the broken left island cavity (x=3.92, y=0.86, z=-0.42):
# Head/shoulders/arms hidden 100% cleanly deep inside the 3.0-stud-deep island cavity (z=-1.75..+1.25),
# while his white shorts, knees & sky-blue socks stick cleanly out at x=1.3..3.9!
ERIK_STUCK_POS = [3.92, 0.86, -0.42]
ERIK_STUCK_ROT = [92, 90, 0]
ERIK_SPLAT_POS = [3.10, 1.24, -0.42]


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))
    return {
        "marcus": copy.deepcopy(base["marcus"]),
        "erik": copy.deepcopy(base["erik"]),
    }


def stuck_erik_actor(start_clip_at=-10):
    return {
        "character": "erik",
        "pos": [0.0, 0.0],
        "yaw": 0,
        "contactShadow": 0,
        "attach": {
            "to": "world",
            "offset": [0.0, -2.6, 0.0],
            "keys": [{"f": 0, "pos": ERIK_STUCK_POS, "rot": ERIK_STUCK_ROT}],
        },
        "clips": [{"clip": "stuckTwitch", "at": start_clip_at}],
        "faces": [{"f": 0, "v": "crossEyed"}],
    }


def make_shots():
    shots = []

    # =========================================================================
    # S1: s1_marcus_nudge (global f 0..86 | 0.00 - 2.87 s | 86 frames)
    # Marcus (#10) stands behind the luxury ES-medallion marble island with 2 brown eggs.
    # Smirks mischievously, nudges Egg #1 across the marble right off the viewer-left edge!
    # Audio: piano starts f0, playful roll/boing f14..37.
    # =========================================================================
    shots.append({
        "id": "s1_marcus_nudge",
        "frames": 86,
        "set": "eggKitchen",
        "setParams": {"broken": False},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [5.8, 2.8, -0.8], "extent": 18},
        "actors": [
            {
                "character": "marcus",
                "pos": MARCUS_POS,
                "y": MARCUS_Y,
                "yaw": 0,
                "clips": [{"clip": "eggNudgeFirst", "at": -10}],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 14, "v": "smug"},
                    {"f": 56, "v": "confident"},
                ],
                "look": [-0.025, 0.015],
            },
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [4.4, 4.15, 9.6], "target": [5.75, 2.75, -0.6]},
                {"f": 50, "pos": [4.1, 4.05, 8.9], "target": [5.45, 2.68, -0.5], "ease": "easeInOutSine"},
                {"f": 85, "pos": [4.0, 4.02, 8.7], "target": [5.35, 2.65, -0.5], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            # Egg #1: rolls casually from center-left off the viewer-left edge (x=3.88) and drops!
            {
                "type": "heroEgg",
                "scale": 1.28,
                "xKeys": [
                    {"f": 0, "v": 5.55},
                    {"f": 16, "v": 5.55},
                    {"f": 54, "v": 3.82, "ease": "easeInQuad"},
                    {"f": 72, "v": 3.35, "ease": "linear"},
                ],
                "yKeys": [
                    {"f": 0, "v": 3.08},
                    {"f": 53, "v": 3.08},
                    {"f": 72, "v": 0.45, "ease": "easeInQuad"},
                ],
                "zKeys": [{"f": 0, "v": 0.08}],
                "hideAfter": 74,
            },
            # Egg #2: waits innocently on the right side of the marble counter for the punchline!
            {
                "type": "heroEgg",
                "scale": 1.28,
                "pos": [7.05, 3.08, 0.16],
            },
        ],
    })

    # =========================================================================
    # S2: s2_erik_carton_toss (global f 86..126 | 2.87 - 4.20 s | 40 frames)
    # Cut to Erik (#9) by the sunlit garden windows proudly holding a 12-egg carton!
    # Faces 3/4 toward camera so his shocked face & #9 jersey read crystal clear,
    # flings the entire 12-egg carton backward (scattering loose eggs!), pivots & sprints!
    # =========================================================================
    shots.append({
        "id": "s2_erik_carton_toss",
        "frames": 40,
        "set": "eggKitchen",
        "setParams": {"broken": False},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [-9.5, 2.8, 0.0], "extent": 18},
        "actors": [
            {
                "character": "erik",
                "pos": [-10.8, -0.15],
                "yawKeys": [
                    {"f": 0, "v": 22},
                    {"f": 14, "v": 26, "ease": "easeInOutSine"},
                    {"f": 25, "v": 82, "ease": "easeOutQuad"},
                    {"f": 39, "v": 90},
                ],
                "path": [
                    {"f": 0, "pos": [-10.8, -0.15]},
                    {"f": 25, "pos": [-10.8, -0.15]},
                    {"f": 39, "pos": [-7.4, -0.30]},
                ],
                "clips": [
                    {"clip": "cartonHoldToss", "at": -10},
                    {"clip": "sprintFast", "at": 24},
                ],
                "faces": [
                    {"f": 0, "v": "surprised"},
                    {"f": 14, "v": "determined"},
                ],
                "talk": [[3, 21]],
            },
        ],
        "camera": {
            "fov": 45,
            "keys": [
                {"f": 0, "pos": [-7.6, 3.35, 10.6], "target": [-10.6, 3.05, -0.15]},
                {"f": 22, "pos": [-7.6, 3.35, 10.8], "target": [-10.3, 3.00, -0.15], "ease": "easeInOutSine"},
                {"f": 39, "pos": [-5.2, 3.15, 10.8], "target": [-7.6, 2.75, -0.25], "ease": "easeInQuad"},
            ],
        },
        "vfx": [
            {
                "type": "eggCarton",
                "handOf": 0,
                "hands": "R",
                "throwAt": 14,
                "throwOrigin": [-11.35, 4.95, 0.25],
                "throwVel": [-0.42, 0.28, -0.14],
                "handOffset": [0.02, 0.26, 0.0],
            },
        ],
    })

    # =========================================================================
    # S3a: s3a_erik_sprint (global f 126..144 | 4.20 - 4.80 s | 18 frames)
    # Turbo comic bongo-feet sprint across the sunlit honey-oak kitchen floor!
    # Camera angled slightly ahead-right so Erik's determined face & full body stay centered!
    # =========================================================================
    shots.append({
        "id": "s3a_erik_sprint",
        "frames": 18,
        "set": "eggKitchen",
        "setParams": {"broken": False},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [-5.0, 2.5, -0.3], "extent": 18},
        "actors": [
            {
                "character": "erik",
                "pos": [-7.4, -0.30],
                "yaw": 74,
                "path": [
                    {"f": 0, "pos": [-7.4, -0.30]},
                    {"f": 17, "pos": [-3.0, -0.44]},
                ],
                "clips": [{"clip": "sprintFast", "at": -10}],
                "faces": [{"f": 0, "v": "determined"}],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [-3.2, 2.75, 10.6], "target": [-7.0, 2.55, -0.30]},
                {"f": 17, "pos": [1.0, 2.45, 10.4], "target": [-2.8, 2.35, -0.44], "ease": "linear"},
            ],
        },
    })

    # =========================================================================
    # S3b: s3b_erik_dive (global f 144..162 | 4.80 - 5.40 s | 18 frames)
    # Dynamic low-angle tracking shot angled slightly ahead-right of Erik's Superman belly-dive!
    # =========================================================================
    shots.append({
        "id": "s3b_erik_dive",
        "frames": 18,
        "set": "eggKitchen",
        "setParams": {"broken": False},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [-2.0, 1.8, -0.4], "extent": 18},
        "actors": [
            {
                "character": "erik",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "offset": [0.0, -2.5, 0.0],
                    "keys": [
                        {"f": 0, "pos": [-4.2, 1.55, -0.44], "rot": [68, 90, 0]},
                        {"f": 7, "pos": [-2.4, 0.88, -0.46], "rot": [86, 90, 0], "ease": "easeOutQuad"},
                        {"f": 17, "pos": [-0.4, 0.84, -0.46], "rot": [88, 90, 0], "ease": "linear"},
                    ],
                },
                "clips": [{"clip": "supermanDive", "at": -10}],
                "faces": [{"f": 0, "v": "determined"}, {"f": 10, "v": "surprised"}],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [-0.4, 2.15, 9.8], "target": [-3.4, 1.35, -0.44]},
                {"f": 17, "pos": [3.4, 1.95, 9.6], "target": [0.4, 1.15, -0.46], "ease": "linear"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {
                "type": "diveStreaks",
                "xKeys": [{"f": 0, "v": -4.2}, {"f": 17, "v": -0.4}],
                "y": 0.90,
                "z": -0.46,
                "startF": 0,
            },
        ],
    })

    # =========================================================================
    # S4a: s4a_slide_approach (global f 162..172 | 5.40 - 5.73 s | 10 frames)
    # Back at the ES island (still intact!): Egg #1 drops past the edge, Erik rockets into frame
    # sliding straight toward the left face of the island (fingertips hit x=4.0 right at f=9!).
    # =========================================================================
    shots.append({
        "id": "s4a_slide_approach",
        "frames": 10,
        "set": "eggKitchen",
        "setParams": {"broken": False},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [4.5, 2.4, -0.5], "extent": 18},
        "actors": [
            {
                "character": "marcus",
                "pos": MARCUS_POS,
                "y": MARCUS_Y,
                "yaw": 0,
                "clips": [{"clip": "islandRecoilPeek", "at": 0}],
                "faces": [{"f": 0, "v": "smug"}, {"f": 7, "v": "surprised"}],
                "look": [-0.03, 0.02],
            },
            {
                "character": "erik",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {
                    "to": "world",
                    "offset": [0.0, -2.5, 0.0],
                    "keys": [
                        {"f": 0, "pos": [-1.8, 0.84, -0.46], "rot": [88, 90, 0]},
                        {"f": 9, "pos": [1.05, 0.86, -0.46], "rot": [90, 90, 0], "ease": "linear"},
                    ],
                },
                "clips": [{"clip": "supermanDive", "at": -10}],
                "faces": [{"f": 0, "v": "terror"}],
            },
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [3.5, 4.15, 11.2], "target": [4.65, 2.45, -0.45]},
                {"f": 9, "pos": [3.5, 4.15, 11.2], "target": [4.65, 2.45, -0.45]},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {
                "type": "diveStreaks",
                "xKeys": [{"f": 0, "v": -1.8}, {"f": 9, "v": 1.05}],
                "y": 0.85,
                "z": -0.46,
                "startF": 0,
            },
            # Egg #1 falling right off the edge (misses Erik's hands & splats out of reach!)
            {
                "type": "heroEgg",
                "scale": 1.28,
                "xKeys": [{"f": 0, "v": 3.65}, {"f": 9, "v": 3.48}],
                "yKeys": [{"f": 0, "v": 2.45}, {"f": 9, "v": 1.15, "ease": "easeInQuad"}],
                "zKeys": [{"f": 0, "v": 0.18}],
            },
            # Egg #2 still sitting safely on the right side of the marble counter
            {"type": "heroEgg", "scale": 1.28, "pos": [7.05, 3.08, 0.16]},
        ],
    })

    # =========================================================================
    # S4b: s4b_island_smash (global f 172..226 | 5.73 - 7.53 s | 54 frames)
    # EXACT IMPACT FRAME! broken=True switches on + camera shake + islandSmash chunks/dust!
    # Erik is buried head-first inside the jagged island hole, legs twitching!
    # =========================================================================
    shots.append({
        "id": "s4b_island_smash",
        "frames": 54,
        "set": "eggKitchen",
        "setParams": {"broken": True},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [4.6, 2.4, -0.5], "extent": 18},
        "actors": [
            {
                "character": "marcus",
                "pos": MARCUS_POS,
                "y": MARCUS_Y,
                "yaw": 0,
                "clips": [{"clip": "islandRecoilPeek", "at": -10}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 26, "v": "surprised"},
                    {"f": 40, "v": "thinking"},
                ],
                "look": [-0.03, 0.02],
            },
            stuck_erik_actor(-10),
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [3.5, 4.15, 11.2], "target": [4.65, 2.45, -0.45]},
                {"f": 53, "pos": [3.65, 4.08, 10.8], "target": [4.68, 2.45, -0.45], "ease": "easeInOutSine"},
            ],
            "shake": [
                {"f0": 0, "f1": 10, "ampDeg": [1.8, 1.4], "mode": "random", "decay": 0.76},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "islandSmash", "pos": [4.0, 1.05, -0.42], "t0": 0},
            {"type": "heroEgg", "scale": 1.28, "pos": [7.05, 3.08, 0.16]},
        ],
    })

    # =========================================================================
    # S5: s5_second_egg_splat (global f 226..304 | 7.53 - 10.13 s | 78 frames)
    # Marcus grins cheekily, reaches for Egg #2 (f12..54: rolls across marble & off the left edge),
    # and drops it straight down onto Erik's stuck white shorts -> CRACK & SPLAT at local f 66 (= global f 292 = +9.73 s)!
    # =========================================================================
    shots.append({
        "id": "s5_second_egg_splat",
        "frames": 78,
        "set": "eggKitchen",
        "setParams": {"broken": True},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [4.6, 2.4, -0.5], "extent": 18},
        "actors": [
            {
                "character": "marcus",
                "pos": MARCUS_POS,
                "y": MARCUS_Y,
                "yaw": 0,
                "clips": [{"clip": "eggSecondAndSmug", "at": 0}],
                "faces": [
                    {"f": 0, "v": "thinking"},
                    {"f": 10, "v": "smug"},
                    {"f": 66, "v": "confident"},
                ],
                "look": [-0.03, 0.02],
            },
            stuck_erik_actor(-10),
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [3.65, 4.08, 10.8], "target": [4.68, 2.45, -0.45]},
                {"f": 56, "pos": [3.55, 4.02, 10.4], "target": [4.55, 2.38, -0.45], "ease": "easeInOutSine"},
                {"f": 77, "pos": [3.60, 4.02, 10.3], "target": [4.58, 2.40, -0.45], "ease": "easeOutSine"},
            ],
            "shake": [
                {"f0": 66, "f1": 71, "ampDeg": [0.65, 0.45], "mode": "random", "decay": 0.72},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            # Egg #2: rolls from right side across marble, drops off viewer-left edge, CRACKS & SPLATS on Erik's shorts at f=66!
            {
                "type": "heroEgg",
                "scale": 1.38,
                "xKeys": [
                    {"f": 0, "v": 7.05},
                    {"f": 14, "v": 6.85, "ease": "easeInOutSine"},
                    {"f": 54, "v": 3.85, "ease": "easeInQuad"},
                    {"f": 66, "v": ERIK_SPLAT_POS[0], "ease": "linear"},
                ],
                "yKeys": [
                    {"f": 0, "v": 3.08},
                    {"f": 53, "v": 3.08},
                    {"f": 66, "v": ERIK_SPLAT_POS[1], "ease": "easeInQuad"},
                ],
                "zKeys": [
                    {"f": 0, "v": 0.16},
                    {"f": 54, "v": -0.18, "ease": "easeInOutSine"},
                    {"f": 66, "v": ERIK_SPLAT_POS[2], "ease": "linear"},
                ],
                "crackAt": 66,
                "splatPos": ERIK_SPLAT_POS,
            },
        ],
    })

    # =========================================================================
    # S6: s6_smug_finale (global f 304..350 | 10.13 - 11.67 s | 46 frames)
    # Smooth push-in reaction finale: Marcus turns straight to the camera with an iconic deadpan smug grin!
    # Erik's stuck legs + cracked yolk splat remain clearly visible in lower-left AND golden ES medallion gleams!
    # =========================================================================
    shots.append({
        "id": "s6_smug_finale",
        "frames": 46,
        "set": "eggKitchen",
        "setParams": {"broken": True},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [4.8, 2.6, -0.5], "extent": 16},
        "actors": [
            {
                "character": "marcus",
                "pos": MARCUS_POS,
                "y": MARCUS_Y,
                "yaw": 0,
                "clips": [{"clip": "eggSecondAndSmug", "at": -78}],
                "faces": [
                    {"f": 0, "v": "confident"},
                    {"f": 8, "v": "smug"},
                ],
                "look": [0.0, 0.0],
                "blink": True,
            },
            stuck_erik_actor(-18),
        ],
        "camera": {
            "fov": 43,
            "keys": [
                {"f": 0, "pos": [3.60, 4.02, 10.3], "target": [4.58, 2.40, -0.45]},
                {"f": 24, "pos": [4.25, 4.18, 9.25], "target": [4.95, 2.65, -0.50], "ease": "easeInOutSine"},
                {"f": 45, "pos": [4.38, 4.22, 8.95], "target": [5.02, 2.72, -0.50], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "worldAnchor"},
            {
                "type": "heroEgg",
                "scale": 1.38,
                "pos": ERIK_SPLAT_POS,
                "crackAt": -10,
                "splatPos": ERIK_SPLAT_POS,
            },
        ],
    })

    return shots


def main():
    board_mode = "--board" in sys.argv
    cast = build_cast()
    shots = make_shots()

    total_frames = sum(s["frames"] for s in shots)
    print(f"funny-egg-catch: {len(shots)} shots, {total_frames} frames ({total_frames / 30:.2f} s)")

    # Write cast.json
    with open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8") as f:
        json.dump(cast, f, indent=2)

    # Write events.json for mix_audio.py (exact global frame sync!)
    events = {
        "fps": 30,
        "total_frames": total_frames,
        "egg1_roll": 16,
        "egg1_drop": 54,
        "erik_cut": 86,
        "erik_i_got_it": 89,
        "carton_toss": 100,
        "bongo_sprint_start": 110,
        "dive_launch": 144,
        "island_smash": 172,
        "erik_oof": 217,
        "egg2_roll": 238,
        "egg2_crack_splat": 292,
        "finale_smug": 304,
    }
    with open(os.path.join(HERE, "events.json"), "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)

    if board_mode:
        board_shots = []
        for s in shots:
            n = s["frames"]
            for frac, tag in [(0.25, "25"), (0.85, "85")]:
                b = copy.deepcopy(s)
                b["id"] = f"{s['id']}_{tag}"
                b["frames"] = 1
                b["startAt"] = max(0, min(n - 1, int(round((n - 1) * frac))))
                board_shots.append(b)
        out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": board_shots, "cast": cast}, "captions": []}
        with open(os.path.join(HERE, "board.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        print(f"Wrote board.json ({len(board_shots)} frames)")
    else:
        out = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast},
            "captions": [],
            "audio": "funny-egg-catch_roblox_audio.wav",
        }
        with open(os.path.join(HERE, "final.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        print("Wrote final.json")


if __name__ == "__main__":
    main()
