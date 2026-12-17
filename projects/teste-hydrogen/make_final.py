"""Writes final.json (and board.json with --board) for teste-hydrogen (Roblox part, 720x1280, 30 fps).
usage (from studio root): .venv/Scripts/python -I projects/teste-hydrogen/make_final.py [--board]"""
import copy
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(D, "..", ".."))
studio_cast = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))

# Brian ALWAYS wears his purple ES varsity jacket, ES logo, backwards ES cap and brown hair
cast = {
    "brian": copy.deepcopy(studio_cast["brian"]),
    "nana": copy.deepcopy(studio_cast["nana"]),
    "josh": copy.deepcopy(studio_cast["josh"]),
}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "PATIO_DAY"
LOOK_O = {
    "lights": {
        "hemi": {"sky": "#fff0dc", "ground": "#7c654e", "intensity": 1.65},
        "key": {"color": "#ffe8c6", "intensity": 2.0, "from": [-0.35, 0.45, 0.82], "shadow": True},
    },
    "fog": {"color": "#d8ceb8", "density": 0.0022},
}


def cam(keys, fov=48, shake=None):
    c = {"fov": fov, "keys": keys}
    if shake:
        c["shake"] = shake
    return c


def shot(sid, frames, actors, camera, vfx=None, gate="closed", start_at=None, focus=None):
    s = {
        "id": sid,
        "frames": frames,
        "set": "barn",
        "setParams": {"gate": gate, "wheelbarrow": True, "fan": True, "lights": True},
        "look": LOOK,
        "lookOverrides": LOOK_O,
        "shadow": {"focus": focus or [1, 3, -4], "extent": 32},
        "actors": actors,
        "camera": camera,
        "vfx": vfx or [],
    }
    if start_at is not None:
        s["startAt"] = start_at
    return s


def mini_brian(pos, yaw=0, faces=None, clips=None, **kw):
    a = {
        "character": "brian",
        "pos": list(pos),
        "scale": 0.65,
        "yaw": yaw,
        "faces": faces or [{"f": 0, "v": "amazed"}],
        "clips": clips or [{"clip": "rest", "at": -10}],
    }
    a.update(kw)
    return a


def carrot(hide_at=None, offset=None, scale=0.9):
    v = {"type": "carrot", "handOf": 0, "hands": "L", "scale": scale, "offset": offset or [0.0, 0.14, 0.0]}
    if hide_at is not None:
        v["hideAt"] = hide_at
    return v


NANA_EXIT = {"character": "nana", "pos": [-2.4, -24.5], "yaw": 20, "faces": [{"f": 0, "v": "laugh"}], "clips": [{"clip": "rest", "at": -10}]}
JOSH_EXIT = {"character": "josh", "pos": [-0.4, -25.2], "yaw": -25, "faces": [{"f": 0, "v": "bigHappy"}], "clips": [{"clip": "explainOne", "at": -10}]}

shots = []

# S1 (0.0-2.0 s, 60 f): Faithful opening — Mini Brian faces 3/4 toward camera+stall, pointing right & holding carrot
shots.append(
    shot(
        "s1_point",
        60,
        [
            mini_brian(
                [1.7, 4.6],
                yawKeys=[
                    {"f": 0, "v": 42},
                    {"f": 16, "v": 16, "ease": "easeInOutSine"},
                    {"f": 34, "v": 16},
                    {"f": 52, "v": 48, "ease": "easeInOutSine"},
                ],
                faces=[{"f": 0, "v": "amazed"}, {"f": 14, "v": "bigHappy"}],
                clips=[{"clip": "pointViewer", "at": -12}, {"clip": "handLeft", "at": -10}],
            )
        ],
        cam([{"f": 0, "pos": [-1.2, 2.35, 8.6], "target": [2.2, 2.1, 4.4]}, {"f": 59, "pos": [-1.0, 2.4, 8.2], "target": [2.4, 2.15, 4.2]}], 50),
        vfx=[
            carrot(),
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [8.4, 0, 0.9], "yaw": -105}],
                "neckPitchKeys": [{"f": 0, "v": -4}, {"f": 59, "v": 4}],
                "headYawKeys": [{"f": 0, "v": 12}],
                "earKeys": [{"f": 0, "v": 0.15}, {"f": 59, "v": 0.3}],
                "face": "curious",
            },
        ],
        focus=[3, 2.5, 3],
    )
)

# S2 (2.0-4.0 s, 60 f): Faithful wide pull-back — corridor, lights, Nana/Josh outside, donkey & Brian both in frame
shots.append(
    shot(
        "s2_reveal",
        60,
        [
            mini_brian(
                [1.8, 4.6],
                yaw=108,
                path=[{"f": 0, "pos": [1.8, 4.6]}, {"f": 44, "pos": [3.4, 2.4]}, {"f": 59, "pos": [3.4, 2.4]}],
                faces=[{"f": 0, "v": "bigHappy"}, {"f": 36, "v": "amazed"}],
                clips=[{"clip": "walk", "at": -12}, {"clip": "handLeft", "at": -10}, {"clip": "rest", "at": 44}, {"clip": "handLeft", "at": 45}],
            ),
            NANA_EXIT,
            JOSH_EXIT,
        ],
        cam(
            [
                {"f": 0, "pos": [-2.2, 2.9, 9.2], "target": [3.0, 2.7, 2.6]},
                {"f": 59, "pos": [-3.2, 4.3, 14.5], "target": [2.6, 3.2, -1.2], "ease": "easeInOutSine"},
            ],
            52,
        ),
        vfx=[
            carrot(),
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [8.4, 0, 0.9], "yaw": -105}],
                "neckPitchKeys": [{"f": 0, "v": -4}, {"f": 45, "v": 8}],
                "headYawKeys": [{"f": 0, "v": 15}, {"f": 45, "v": 5}],
                "earKeys": [{"f": 0, "v": 0.1}, {"f": 50, "v": 0.4}],
                "face": "curious",
            },
        ],
        focus=[3, 3, -2],
    )
)

# S3 (4.0-5.8 s, 54 f): Donkey inhales & blasts giant bray (soundRings), Mini Brian startles & turns to run (both in frame)
shots.append(
    shot(
        "s3_bray",
        54,
        [
            mini_brian(
                [3.4, 2.4],
                yawKeys=[{"f": 0, "v": 108}, {"f": 16, "v": 108}, {"f": 26, "v": 192, "ease": "easeOutCubic"}, {"f": 53, "v": 182}],
                path=[{"f": 0, "pos": [3.4, 2.4]}, {"f": 17, "pos": [3.2, 2.2]}, {"f": 28, "pos": [2.0, 1.2]}, {"f": 53, "pos": [0.4, -1.6]}],
                faces=[{"f": 0, "v": "bigHappy"}, {"f": 16, "v": "terror"}],
                clips=[{"clip": "rest", "at": -10}, {"clip": "handLeft", "at": -10}, {"clip": "startle", "at": 15}, {"clip": "runLeaning", "at": 24}],
            ),
            NANA_EXIT,
            JOSH_EXIT,
        ],
        cam(
            [
                {"f": 0, "pos": [-3.4, 3.2, 6.8], "target": [3.8, 3.0, 1.2]},
                {"f": 53, "pos": [-4.4, 3.3, 8.0], "target": [2.6, 2.9, -0.2]},
            ],
            52,
        ),
        vfx=[
            carrot(),
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [8.4, 0, 0.9], "yaw": -108}],
                "chestPuffKeys": [{"f": 0, "v": 0}, {"f": 14, "v": 1.0}, {"f": 22, "v": 0.25}],
                "neckPitchKeys": [{"f": 0, "v": 6}, {"f": 13, "v": -8}, {"f": 20, "v": 10, "ease": "backOut"}],
                "jawKeys": [{"f": 0, "v": 0}, {"f": 13, "v": 0}, {"f": 19, "v": 1.0, "ease": "backOut"}, {"f": 53, "v": 0.9}],
                "earKeys": [{"f": 0, "v": 0.2}, {"f": 18, "v": 0.7}],
                "face": [{"f": 0, "v": "curious"}, {"f": 15, "v": "bray"}],
            },
            {
                "type": "soundRings",
                "keys": [{"f": 0, "pos": [5.4, 4.1, 0.4]}, {"f": 53, "pos": [5.4, 4.1, 0.4]}],
                "from": 16,
                "to": 52,
                "every": 6,
                "color": "#ffd86b",
            },
        ],
        focus=[4, 3, 1],
    )
)

# S4 (5.8-8.0 s, 66 f): ESCALATION — split into s4a (f 0..23 closed gate kick) & s4b (f 24..65 broken gate + splinters)
S4_CAM = cam(
    [
        {"f": 0, "pos": [-5.4, 3.6, 8.6], "target": [3.2, 2.4, -0.4]},
        {"f": 28, "pos": [-4.8, 3.5, 7.0], "target": [2.8, 2.4, -1.2]},
        {"f": 65, "pos": [-3.6, 3.4, 2.8], "target": [0.4, 2.3, -7.8], "ease": "easeInOutSine"},
    ],
    56,
    shake=[{"f0": 24, "f1": 35, "ampDeg": [1.8, 1.4], "decay": 0.14}],
)
S4_BRIAN = mini_brian(
    [0.2, -1.6],
    yaw=180,
    path=[{"f": 0, "pos": [0.2, -1.6]}, {"f": 65, "pos": [0.0, -12.8]}],
    faces=[{"f": 0, "v": "terror"}],
    clips=[{"clip": "runLeaning", "at": -10}, {"clip": "lookCamFar", "at": -10}],
)
S4_DONKEY = {
    "type": "donkey",
    "keys": [
        {"f": 0, "pos": [8.2, 0, 0.8], "yaw": -95, "pitch": 0},
        {"f": 14, "pos": [7.8, 0, 0.8], "yaw": -95, "pitch": -14},
        {"f": 24, "pos": [6.8, 0, 0.8], "yaw": -102, "pitch": 4, "ease": "snap"},
        {"f": 44, "pos": [2.8, 0, -1.6], "yaw": -150, "pitch": 0},
        {"f": 65, "pos": [0.7, 0, -7.4], "yaw": -178, "pitch": 0},
    ],
    "kickKeys": [{"f": 0, "v": 0}, {"f": 14, "v": 0.85}, {"f": 24, "v": 1.0, "ease": "snap"}, {"f": 30, "v": 0}],
    "gallop": [{"f": 0, "v": 0}, {"f": 24, "v": 0}, {"f": 29, "v": 1}],
    "neckPitchKeys": [{"f": 0, "v": 6}, {"f": 24, "v": 18}, {"f": 65, "v": 12}],
    "jawKeys": [{"f": 0, "v": 0.4}, {"f": 24, "v": 0.9}, {"f": 65, "v": 0.75}],
    "face": "excited",
}

shots.append(
    shot(
        "s4a_kick",
        24,
        [S4_BRIAN, NANA_EXIT, JOSH_EXIT],
        S4_CAM,
        vfx=[carrot(), S4_DONKEY],
        gate="closed",
        focus=[2, 2.5, -2],
    )
)
shots.append(
    shot(
        "s4b_burst",
        42,
        [S4_BRIAN, NANA_EXIT, JOSH_EXIT],
        S4_CAM,
        vfx=[
            carrot(),
            S4_DONKEY,
            {"type": "splinters", "pos": [6.3, 2.2, 0.8], "spread": [0.6, 1.8, 3.4], "n": 36, "f0": 24, "up": 0.42, "out": 0.36, "floor": 0.08},
            {"type": "shockRing", "pos": [6.3, 2.2, 0.8], "t0": 24, "radius": 3.4},
        ],
        gate="broken",
        start_at=24,
        focus=[2, 2.5, -4],
    )
)

# S5 (8.0-10.0 s, 60 f): Tracking frontal chase down corridor; donkey gains fast; carrot visible in hand
shots.append(
    shot(
        "s5_chase",
        60,
        [
            mini_brian(
                [0.0, -13.0],
                yaw=180,
                path=[{"f": 0, "pos": [0.0, -13.0]}, {"f": 59, "pos": [0.1, -19.6]}],
                faces=[{"f": 0, "v": "terror"}],
                clips=[{"clip": "runLeaning", "at": -10}, {"clip": "handLeft", "at": -8}],
            ),
            {"character": "nana", "pos": [-2.7, -23.5], "yaw": 15, "faces": [{"f": 0, "v": "surprised"}, {"f": 18, "v": "hollowShock"}], "clips": [{"clip": "armsUp", "at": 14}]},
            {"character": "josh", "pos": [2.8, -24.5], "yaw": -20, "faces": [{"f": 0, "v": "surprised"}], "clips": [{"clip": "startle", "at": 18}]},
        ],
        cam(
            [
                {"f": 0, "pos": [0.2, 2.35, -18.8], "target": [0.2, 2.3, -12.0]},
                {"f": 59, "pos": [0.4, 2.55, -24.8], "target": [0.3, 2.5, -18.0]},
            ],
            52,
        ),
        vfx=[
            carrot(),
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [0.5, 0, -7.4], "yaw": 180}, {"f": 59, "pos": [0.4, 0, -16.4], "yaw": 180}],
                "gallop": True,
                "neckPitchKeys": [{"f": 0, "v": 10}, {"f": 59, "v": 16}],
                "jawKeys": [{"f": 0, "v": 0.75}, {"f": 20, "v": 0.95}, {"f": 40, "v": 0.7}, {"f": 59, "v": 0.9}],
                "face": "excited",
            },
            {
                "type": "soundRings",
                "keys": [{"f": 0, "pos": [0.5, 3.8, -9.2]}, {"f": 59, "pos": [0.4, 3.8, -18.2]}],
                "from": 4,
                "to": 58,
                "every": 8,
                "color": "#ffd86b",
            },
        ],
        gate="broken",
        focus=[0, 2.5, -16],
    )
)

# S6 (10.0-11.5 s, 45 f): Donkey catches up beside Brian & chomps the carrot at f=22 (front-left 3/4 view, Nana clear!)
shots.append(
    shot(
        "s6_snatch",
        45,
        [
            mini_brian(
                [-0.5, -19.8],
                yaw=162,
                faces=[{"f": 0, "v": "terror"}, {"f": 22, "v": "hollowShock"}],
                clips=[{"clip": "scared", "at": -10}, {"clip": "handLeft", "at": -8}],
            ),
            {"character": "nana", "pos": [-3.8, -26.2], "yaw": 15, "faces": [{"f": 0, "v": "hollowShock"}], "clips": [{"clip": "armsUp", "at": -10}]},
        ],
        cam(
            [
                {"f": 0, "pos": [-2.8, 2.65, -24.6], "target": [0.4, 2.45, -19.2]},
                {"f": 44, "pos": [-2.4, 2.6, -24.0], "target": [0.4, 2.45, -19.2]},
            ],
            46,
        ),
        vfx=[
            carrot(hide_at=22, offset=[0.12, 0.14, 0.0]),
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [1.65, 0, -16.8], "yaw": 192}, {"f": 18, "pos": [1.65, 0, -18.0], "yaw": 212, "ease": "easeOutCubic"}],
                "gallop": [{"f": 0, "v": 1}, {"f": 16, "v": 0}],
                "neckPitchKeys": [{"f": 0, "v": 8}, {"f": 14, "v": 28}, {"f": 22, "v": 32, "ease": "snap"}, {"f": 38, "v": 18}],
                "headYawKeys": [{"f": 0, "v": 0}, {"f": 18, "v": -4}],
                "jawKeys": [{"f": 0, "v": 0.8}, {"f": 16, "v": 0.92}, {"f": 22, "v": 0.05, "ease": "snap"}, {"f": 34, "v": 0.45}, {"f": 44, "v": 0.15}],
                "face": [{"f": 0, "v": "excited"}, {"f": 24, "v": "happy"}],
            },
            {"type": "splinters", "pos": [0.2, 2.2, -19.2], "spread": [0.4, 0.3, 0.4], "n": 18, "f0": 22, "up": 0.25, "out": 0.22, "floor": 0.05, "colors": ["#f2781c", "#43a334", "#f89838"]},
            {"type": "shockRing", "pos": [0.2, 2.2, -19.2], "t0": 22, "radius": 1.8},
        ],
        gate="broken",
        focus=[0, 2.5, -19],
    )
)

# S7 (11.5-13.5 s, 60 f): HELD CLOSE-UP REACTION (2.0 s) — Mini Brian in right foreground, donkey's full smiling face & carrot clearly framed over his shoulder on left!
shots.append(
    shot(
        "s7_reaction",
        60,
        [
            mini_brian(
                [-0.65, -20.0],
                yaw=180,
                faces=[{"f": 0, "v": "surprised"}, {"f": 16, "v": "hollowShock"}],
                clips=[{"clip": "rest", "at": -10}],
                look=[0.02, -0.02],
            ),
            {"character": "nana", "pos": [-3.6, -16.8], "yaw": 175, "faces": [{"f": 0, "v": "hollowShock"}], "clips": [{"clip": "scared", "at": -10}]},
        ],
        cam(
            [
                {"f": 0, "pos": [-0.15, 2.85, -25.9], "target": [0.22, 2.75, -19.2]},
                {"f": 59, "pos": [-0.1, 2.85, -25.3], "target": [0.22, 2.75, -19.2]},
            ],
            48,
        ),
        vfx=[
            {
                "type": "donkey",
                "keys": [{"f": 0, "pos": [1.55, 0, -17.4], "yaw": 182}],
                "neckPitchKeys": [{"f": 0, "v": 40}],
                "headPitchKeys": [{"f": 0, "v": 10}],
                "headYawKeys": [{"f": 0, "v": 6}],
                "chew": True,
                "carrotInMouth": True,
                "face": "derpy",
            }
        ],
        gate="broken",
        focus=[0, 2.6, -19],
    )
)

if "--board" in sys.argv:
    tiles = []
    for sh in shots:
        for u in (0.25, 0.85):
            t = copy.deepcopy(sh)
            t["frames"] = 1
            t["startAt"] = int(round(u * (sh["frames"] - 1))) + (sh.get("startAt") or 0)
            t["id"] += f"_{t['startAt']}"
            tiles.append(t)
    shots = tiles

total = sum(s["frames"] for s in shots)
is_board = "--board" in sys.argv
out_name = "board.json" if is_board else "final.json"
payload = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast}, "captions": []}
if not is_board:
    payload["audio"] = "hydrogen_roblox_audio.wav"
json.dump(payload, open(os.path.join(D, out_name), "w", encoding="utf-8"), indent=1)
print(f"wrote {out_name}: {len(shots)} shots, {total} frames = {total / 30:.2f} s")
