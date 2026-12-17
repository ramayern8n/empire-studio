"""Generator for funny-mouse-fan ("When You See A Mouse — Brian On The Ceiling Fan").
Writes cast.json, final.json, events.json (and board.json with --board).
Follows Empire Cinema graphics standard (CINEMA_LIVING + AgX + PMREM HDRI + PBR mouseLiving + SDF cartoonMouse + cinemaAvatar).
Usage: python projects/funny-mouse-fan/make_final.py [--board]
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

FAN_POS = [0.0, 15.8, 1.8]
# Blade #0 grip point sits at [0, 13.73, 4.95] when fan angle = 0 deg.
# Putting Brian at [0.68, -5.00, 0.0] in `blade` anchor space puts his raised Right fist right on the walnut blade!
BRIAN_ON_BLADE = [0.68, -5.18, 0.0]


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))
    return {
        "brian": copy.deepcopy(base["brian"]),
        "maya": copy.deepcopy(base["maya"]),
        "nana": copy.deepcopy(base["nana"]),
    }


def make_shots():
    shots = []

    # ---- S1: mouse_arrives (0.00 - 2.10 s, 63 frames) ----
    # Brian & Maya relax happily on the oatmeal-beige sectional sofa; our sculpted Pixar mouse scurries in from left,
    # stops dead-center on the glossy travertine tiles, sits up & squeaks! Both spot it and freeze in horror.
    shots.append({
        "id": "s1_mouse_arrives",
        "frames": 63,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 3.2, -1.0], "extent": 20},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.15, -2.65],
                "y": 0.0,
                "yaw": 6,
                "clips": [{"clip": "sofaWave", "at": -10}, {"clip": "sofaChill", "at": 36}],
                "faces": [
                    {"f": 0, "v": "bigHappy"},
                    {"f": 36, "v": "surprised"},
                    {"f": 48, "v": "uhOh"},
                ],
                "look": [0.02, 0.02],
            },
            {
                "character": "maya",
                "pos": [2.15, -2.65],
                "y": 0.0,
                "yaw": -8,
                "clips": [{"clip": "sofaChill", "at": -10}],
                "faces": [
                    {"f": 0, "v": "bigHappy"},
                    {"f": 38, "v": "surprised"},
                    {"f": 50, "v": "fright"},
                ],
                "look": [-0.02, 0.02],
            },
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [0.0, 4.7, 13.8], "target": [0.0, 2.75, -1.5]},
                {"f": 34, "pos": [0.0, 4.4, 12.6], "target": [0.0, 2.45, -1.0], "ease": "easeInOutSine"},
                {"f": 62, "pos": [0.0, 4.2, 11.4], "target": [0.0, 2.35, -0.6], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 0}, {"f": 62, "v": 90, "ease": "linear"}]},
            {
                "type": "cartoonMouse",
                "scale": 1.12,
                "keys": [
                    {"f": 0, "pos": [-6.4, 0.0, 2.1], "yaw": 90},
                    {"f": 28, "pos": [0.0, 0.0, 1.9], "yaw": 90, "ease": "easeOutQuad"},
                    {"f": 36, "pos": [0.0, 0.0, 1.9], "yaw": 180, "ease": "easeInOutSine"},
                    {"f": 62, "pos": [0.0, 0.0, 1.9], "yaw": 180},
                ],
                "sitKeys": [{"f": 0, "v": 0.0}, {"f": 30, "v": 0.0}, {"f": 40, "v": 0.65, "ease": "backOut"}, {"f": 62, "v": 0.65}],
                "lookUpKeys": [{"f": 0, "v": 0.0}, {"f": 30, "v": 0.0}, {"f": 40, "v": 0.8, "ease": "easeOutSine"}, {"f": 62, "v": 0.8}],
            },
        ],
    })

    # ---- S2: maya_scream (2.10 - 2.60 s, 15 frames) ----
    # Punchy reaction close-up on Maya screaming in terror!
    shots.append({
        "id": "s2_maya_scream",
        "frames": 15,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [2.15, 3.2, -2.65], "extent": 12},
        "actors": [
            {
                "character": "maya",
                "pos": [2.15, -2.65],
                "y": 0.0,
                "yaw": -10,
                "clips": [{"clip": "sofaScream", "at": -10}],
                "faces": [{"f": 0, "v": "terror"}],
                "blink": False,
            },
            {
                "character": "brian",
                "pos": [-2.15, -2.65],
                "y": 0.0,
                "yaw": 6,
                "clips": [{"clip": "sofaChill", "at": -10}],
                "faces": [{"f": 0, "v": "uhOh"}],
            },
        ],
        "camera": {
            "fov": 36,
            "keys": [
                {"f": 0, "pos": [1.65, 3.9, 4.2], "target": [2.15, 3.4, -2.65]},
                {"f": 14, "pos": [1.75, 3.85, 3.6], "target": [2.15, 3.45, -2.65], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 1, "f1": 14, "ampDeg": [0.9, 0.7], "mode": "random", "decay": 0.2}],
        },
        "vfx": [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 90}, {"f": 14, "v": 115, "ease": "linear"}]},
        ],
    })

    # ---- S3: brian_scream (2.60 - 3.10 s, 15 frames) ----
    # Punchy reaction close-up on Brian throwing hands up & screaming!
    shots.append({
        "id": "s3_brian_scream",
        "frames": 15,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [-2.15, 3.2, -2.65], "extent": 12},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.15, -2.65],
                "y": 0.0,
                "yaw": 10,
                "clips": [{"clip": "sofaScream", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}, {"f": 5, "v": "terror"}],
                "blink": False,
            },
            {
                "character": "maya",
                "pos": [2.15, -2.65],
                "y": 0.0,
                "yaw": -10,
                "clips": [{"clip": "sofaScream", "at": -10}],
                "faces": [{"f": 0, "v": "terror"}],
            },
        ],
        "camera": {
            "fov": 36,
            "keys": [
                {"f": 0, "pos": [-1.65, 3.9, 4.2], "target": [-2.15, 3.4, -2.65]},
                {"f": 14, "pos": [-1.75, 3.85, 3.6], "target": [-2.15, 3.45, -2.65], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 1, "f1": 14, "ampDeg": [0.95, 0.75], "mode": "random", "decay": 0.2}],
        },
        "vfx": [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 115}, {"f": 14, "v": 140, "ease": "linear"}]},
        ],
    })

    # ---- S4: giant_leap (3.10 - 4.03 s, 28 frames) ----
    # 0.23 s silence beat (f 0..6), then BOING! Maya leaps onto the sofa backrest while Brian rockets ALL the way up
    # toward the spinning ceiling fan blade!
    shots.append({
        "id": "s4_giant_leap",
        "frames": 28,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 5.5, 0.0], "extent": 24},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.15, -2.65],
                "y": 0.0,
                "yaw": 6,
                "contactShadow": 0,
                "path": [
                    {"f": 0, "pos": [-2.15, -2.65], "y": 0.0},
                    {"f": 7, "pos": [-2.15, -2.65], "y": 0.0},
                    {"f": 16, "pos": [-0.65, 1.4], "y": 5.6},
                    {"f": 27, "pos": [0.68, 4.95], "y": 8.75},
                ],
                "clips": [{"clip": "sofaScream", "at": -10}, {"clip": "fanJump", "at": 7}],
                "faces": [{"f": 0, "v": "terror"}, {"f": 12, "v": "hollowShock"}],
            },
            {
                "character": "maya",
                "pos": [2.15, -2.65],
                "y": 0.0,
                "yaw": -8,
                "path": [
                    {"f": 0, "pos": [2.15, -2.65], "y": 0.0},
                    {"f": 7, "pos": [2.15, -2.65], "y": 0.0},
                    {"f": 15, "pos": [2.15, -3.95], "y": 5.35},
                    {"f": 22, "pos": [2.15, -5.05], "y": 3.85},
                    {"f": 27, "pos": [2.15, -5.05], "y": 3.85},
                ],
                "clips": [{"clip": "sofaScream", "at": -10}, {"clip": "fanJump", "at": 7}, {"clip": "sofaPerch", "at": 19}],
                "faces": [{"f": 0, "v": "terror"}, {"f": 19, "v": "fright"}],
            },
        ],
        "camera": {
            "fov": 52,
            "keys": [
                {"f": 0, "pos": [0.0, 4.8, 14.2], "target": [0.0, 3.6, -1.5]},
                {"f": 8, "pos": [0.0, 4.9, 14.5], "target": [0.0, 4.0, -1.2], "ease": "easeInOutSine"},
                {"f": 27, "pos": [0.0, 5.8, 16.4], "target": [0.0, 9.6, 0.8], "ease": "easeOutQuad"},
            ],
        },
        "vfx": [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": -60}, {"f": 27, "v": 0, "ease": "linear"}]},
            {
                "type": "cartoonMouse",
                "scale": 1.12,
                "keys": [{"f": 0, "pos": [0.0, 0.0, 1.9], "yaw": 180}],
                "sit": 0.65,
                "lookUpKeys": [{"f": 0, "v": 0.7}, {"f": 27, "v": 1.0}],
            },
        ],
    })

    # ---- S5: fan_orbit_nana (4.03 - 6.63 s, 78 frames) ----
    # Brian locks onto the ceiling fan blade & orbits overhead (OIIA OIIA!) while Maya trembles on the sofa backrest.
    # EXTRA TWIST: Nana calmly walks in from left gripping her blue microfiber mop, stops, and cranes her neck straight
    # up at the ceiling fan while the mouse pulls out a Swiss cheese wedge and snacks smugly on the floor!
    shots.append({
        "id": "s5_fan_orbit_nana",
        "frames": 78,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 6.5, 1.0], "extent": 26},
        "actors": [
            {
                "character": "brian",
                "pos": [0, 0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {"to": "blade", "keys": [{"f": 0, "pos": BRIAN_ON_BLADE, "rot": [0, 0, 0]}]},
                "clips": [{"clip": "fanHang", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}, {"f": 38, "v": "surprised"}, {"f": 56, "v": "hollowShock"}],
            },
            {
                "character": "maya",
                "pos": [2.25, -5.05],
                "y": 3.85,
                "yaw": -10,
                "clips": [{"clip": "sofaPerch", "at": -10}],
                "faces": [{"f": 0, "v": "fright"}, {"f": 40, "v": "hollowShock"}],
            },
            {
                "character": "nana",
                "pos": [-7.4, 3.1],
                "y": 0.0,
                "yaw": 74,
                "path": [
                    {"f": 0, "pos": [-7.4, 3.1]},
                    {"f": 34, "pos": [-2.35, 3.0]},
                    {"f": 77, "pos": [-2.35, 3.0]},
                ],
                "yawKeys": [
                    {"f": 0, "v": 78},
                    {"f": 32, "v": 72},
                    {"f": 46, "v": 38, "ease": "easeInOutSine"},
                    {"f": 77, "v": 38},
                ],
                "clips": [{"clip": "mopWalk", "at": 0}, {"clip": "mopLookUp", "at": 34}],
                "faces": [{"f": 0, "v": "calm"}, {"f": 34, "v": "surprised"}, {"f": 44, "v": "suspicious"}],
            },
        ],
        "camera": {
            "fov": 58,
            "keys": [
                {"f": 0, "pos": [-0.3, 6.2, 19.4], "target": [-0.3, 8.2, 0.6]},
                {"f": 36, "pos": [-0.6, 5.9, 19.6], "target": [-0.5, 7.6, 0.8], "ease": "easeInOutSine"},
                {"f": 77, "pos": [-0.6, 5.8, 19.2], "target": [-0.5, 7.8, 0.8], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "ceilingFan",
                "pos": FAN_POS,
                "angleKeys": [
                    {"f": 0, "v": 0},
                    {"f": 77, "v": 1260, "ease": "linear"},
                ],
                "streakKeys": [
                    {"f": 0, "v": 0.2},
                    {"f": 20, "v": 0.8, "ease": "easeOutSine"},
                    {"f": 77, "v": 0.9},
                ],
            },
            {
                "type": "cinemaMop",
                "handOf": 2,
                "hands": "both",
                "offset": [0.18, 0.0, 0.14],
            },
            {
                "type": "cartoonMouse",
                "scale": 1.14,
                "keys": [
                    {"f": 0, "pos": [0.4, 0.0, 2.5], "yaw": 170},
                    {"f": 22, "pos": [0.4, 0.0, 2.5], "yaw": 24, "ease": "easeInOutSine"},
                    {"f": 77, "pos": [0.4, 0.0, 2.5], "yaw": 24},
                ],
                "sitKeys": [{"f": 0, "v": 0.65}, {"f": 24, "v": 1.0, "ease": "backOut"}, {"f": 77, "v": 1.0}],
                "cheeseKeys": [{"f": 0, "v": 0.0}, {"f": 20, "v": 0.0}, {"f": 28, "v": 1.0, "ease": "backOut"}, {"f": 77, "v": 1.0}],
                "smugKeys": [{"f": 0, "v": 0.0}, {"f": 24, "v": 0.0}, {"f": 34, "v": 1.0, "ease": "easeOutSine"}, {"f": 77, "v": 1.0}],
                "chewKeys": [{"f": 0, "v": 0.0}, {"f": 28, "v": 0.0}, {"f": 32, "v": 1.0}, {"f": 77, "v": 1.0}],
            },
        ],
    })

    # ---- S6: mouse_cheese_nana (6.63 - 8.03 s, 42 frames) ----
    # Low-angle comedic two-shot spotlighting our extra twist: the cute SDF mouse munching Swiss cheese smugly in the
    # foreground right while Nana holds her blue microfiber mop looking straight up at the ceiling in total disbelief!
    shots.append({
        "id": "s6_mouse_cheese_nana",
        "frames": 42,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [-0.8, 2.4, 2.8], "extent": 14},
        "actors": [
            {
                "character": "nana",
                "pos": [-1.35, 1.95],
                "y": 0.0,
                "yaw": 20,
                "clips": [{"clip": "mopLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "suspicious"}, {"f": 22, "v": "deadpan"}],
                "look": [0.0, -0.05],
            },
            {
                "character": "brian",
                "pos": [0, 0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {"to": "blade", "keys": [{"f": 0, "pos": BRIAN_ON_BLADE, "rot": [0, 0, 0]}]},
                "clips": [{"clip": "fanHang", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
            },
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [0.05, 2.75, 12.2], "target": [-0.35, 2.30, 2.4]},
                {"f": 41, "pos": [-0.05, 2.60, 11.4], "target": [-0.30, 2.15, 2.6], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "ceilingFan",
                "pos": FAN_POS,
                "angleKeys": [{"f": 0, "v": 1260}, {"f": 41, "v": 2040, "ease": "linear"}],
                "streakKeys": [{"f": 0, "v": 0.9}],
            },
            {
                "type": "cinemaMop",
                "handOf": 0,
                "hands": "both",
                "offset": [0.32, 0.0, 0.16],
            },
            {
                "type": "cartoonMouse",
                "scale": 1.12,
                "keys": [{"f": 0, "pos": [0.35, 0.0, 5.25], "yaw": -16}],
                "sit": 1.0,
                "cheese": 1.0,
                "smug": 1.0,
                "chew": 1.0,
            },
        ],
    })

    # ---- S7: fan_spin_cu (8.03 - 11.40 s, 101 frames = 3.37 s) ----
    # ICONIC SIGNATURE ENDING! Camera attaches directly to the spinning ceiling fan blade facing Brian's panicked face!
    # The warm ceiling light dome & 360-degree Empire Cinema living room whirl dramatically behind him, throwing real
    # bright-to-dark light sweeps across his shocked face as he clings to the walnut blade all the way to the final frame!
    shots.append({
        "id": "s7_fan_spin_cu",
        "frames": 101,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 11.5, 1.8], "extent": 20},
        "actors": [
            {
                "character": "brian",
                "pos": [0, 0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {"to": "blade", "keys": [{"f": 0, "pos": BRIAN_ON_BLADE, "rot": [0, 0, 0]}]},
                "clips": [{"clip": "fanHang", "at": -10}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 32, "v": "surprised"},
                    {"f": 56, "v": "fright"},
                    {"f": 76, "v": "hollowShock"},
                ],
                "blink": True,
            },
            {
                "character": "maya",
                "pos": [2.25, -5.05],
                "y": 3.85,
                "yaw": -10,
                "clips": [{"clip": "sofaPerch", "at": -10}],
                "faces": [{"f": 0, "v": "fright"}],
            },
            {
                "character": "nana",
                "pos": [-3.4, 3.2],
                "y": 0.0,
                "yaw": 46,
                "clips": [{"clip": "mopLookUp", "at": -10}],
                "faces": [{"f": 0, "v": "suspicious"}],
            },
        ],
        "camera": {
            "fov": 42,
            "attach": "blade",
            "keys": [
                {"f": 0, "pos": [0.65, -1.65, 6.7], "target": [0.55, -1.45, 0.0]},
                {"f": 55, "pos": [0.62, -1.48, 6.1], "target": [0.58, -1.30, 0.0], "ease": "easeInOutSine"},
                {"f": 100, "pos": [0.60, -1.36, 5.55], "target": [0.60, -1.20, 0.0], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 0, "f1": 100, "ampDeg": [0.28, 0.24], "mode": "random", "decay": 0.0}],
        },
        "vfx": [
            {
                "type": "ceilingFan",
                "pos": FAN_POS,
                "light": 32,
                "angleKeys": [
                    {"f": 0, "v": 20},
                    {"f": 55, "v": 1100, "ease": "linear"},
                    {"f": 100, "v": 2180, "ease": "easeInQuad"},
                ],
                "streakKeys": [{"f": 0, "v": 0.75}, {"f": 100, "v": 1.0}],
            },
            {
                "type": "cinemaMop",
                "handOf": 2,
                "hands": "both",
                "offset": [0.18, 0.0, 0.14],
            },
        ],
    })

    return shots


def main():
    board_mode = "--board" in sys.argv
    cast = build_cast()
    shots = make_shots()
    json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=2)

    # Compute exact global frame offsets & write events.json for rock-solid audio sync!
    t = 0
    events = {"fps": 30, "shots": {}}
    for s in shots:
        events["shots"][s["id"]] = {"start": t, "frames": s["frames"], "start_s": round(t / 30.0, 4)}
        t += s["frames"]
    events["total_frames"] = t
    events["total_s"] = round(t / 30.0, 4)

    # Key audio sync markers (in global Roblox frames)
    s1 = events["shots"]["s1_mouse_arrives"]["start"]
    s2 = events["shots"]["s2_maya_scream"]["start"]
    s3 = events["shots"]["s3_brian_scream"]["start"]
    s4 = events["shots"]["s4_giant_leap"]["start"]
    s5 = events["shots"]["s5_fan_orbit_nana"]["start"]
    s6 = events["shots"]["s6_mouse_cheese_nana"]["start"]
    s7 = events["shots"]["s7_fan_spin_cu"]["start"]

    events["marks"] = {
        "mouse_run_start": s1 + 2,
        "mouse_squeak": s1 + 34,
        "maya_scream": s2,
        "brian_scream": s3,
        "silence_start": s4,
        "boing_jump": s4 + 7,
        "fan_grab_oiia": s5,
        "nana_steps_start": s5 + 4,
        "cheese_pop": s5 + 24,
        "nana_mop_thud": s5 + 36,
        "cheese_crunch_1": s6 + 6,
        "cheese_crunch_2": s6 + 24,
        "fan_cu_cut": s7,
        "fan_turbo_ramp": s7 + 50,
    }
    json.dump(events, open(os.path.join(HERE, "events.json"), "w", encoding="utf-8"), indent=2)

    if board_mode:
        # 2 frames per shot: 25% and 85%
        board_shots = []
        for s in shots:
            for frac, tag in [(0.25, "25"), (0.85, "85")]:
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
            "audio": "funny-mouse-fan_roblox_audio.wav",
        }
        json.dump(payload, open(os.path.join(HERE, "final.json"), "w", encoding="utf-8"), indent=2)
        print(f"Wrote final.json ({len(shots)} shots, total {t}f = {t/30:.2f}s)")


if __name__ == "__main__":
    main()
