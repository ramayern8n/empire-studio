"""Generate review sheet props for Marcus & Erik character turnarounds + eggKitchen set & hero props."""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")
BASE_CAST = json.load(open(CAST_PATH, encoding="utf-8"))
CAST = {
    "marcus": copy.deepcopy(BASE_CAST["marcus"]),
    "erik": copy.deepcopy(BASE_CAST["erik"]),
}

# ---- Sheet 1: Character turnaround (8 views: 4 for Marcus, 4 for Erik) ----
char_shots = [
    # Marcus: front, 3/4, back, close-up
    {
        "id": "m_front", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "marcus", "pos": [-2.0, 2.0], "yaw": 0, "faces": [{"f": 0, "v": "confident"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "m_3q", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "marcus", "pos": [-2.0, 2.0], "yaw": 38, "faces": [{"f": 0, "v": "smug"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "m_back", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "marcus", "pos": [-2.0, 2.0], "yaw": 165, "faces": [{"f": 0, "v": "calm"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "m_face", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 4.0, 2.0], "extent": 10},
        "actors": [{"character": "marcus", "pos": [-2.0, 2.0], "yaw": 12, "faces": [{"f": 0, "v": "smug"}]}],
        "camera": {"fov": 36, "keys": [{"f": 0, "pos": [-1.8, 4.55, 6.2], "target": [-2.0, 4.38, 2.0]}]},
    },
    # Erik: front, 3/4, back, close-up
    {
        "id": "e_front", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "erik", "pos": [-2.0, 2.0], "yaw": 0, "faces": [{"f": 0, "v": "determined"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "e_3q", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "erik", "pos": [-2.0, 2.0], "yaw": 48, "faces": [{"f": 0, "v": "surprised"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "e_back", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 2.5, 2.0], "extent": 14},
        "actors": [{"character": "erik", "pos": [-2.0, 2.0], "yaw": 152, "faces": [{"f": 0, "v": "calm"}]}],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [-2.0, 3.2, 10.6], "target": [-2.0, 2.75, 2.0]}]},
    },
    {
        "id": "e_face", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-2.0, 4.0, 2.0], "extent": 10},
        "actors": [{"character": "erik", "pos": [-2.0, 2.0], "yaw": 16, "faces": [{"f": 0, "v": "surprised"}]}],
        "camera": {"fov": 36, "keys": [{"f": 0, "pos": [-1.8, 4.55, 6.2], "target": [-2.0, 4.38, 2.0]}]},
    },
]

# ---- Sheet 2: Kitchen Set, ES Medallion Island, Egg Carton, Dive, Broken Hole & Egg Splat ----
set_shots = [
    # 1. Establishing shot of Marcus behind ES marble island + 2 eggs
    {
        "id": "k_island_main", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [5.5, 2.8, -1.0], "extent": 18},
        "actors": [
            {"character": "marcus", "pos": [6.3, -2.25], "yaw": 0, "clips": [{"clip": "eggNudgeFirst", "at": -10}], "faces": [{"f": 0, "v": "smug"}]},
        ],
        "camera": {"fov": 44, "keys": [{"f": 0, "pos": [4.2, 4.2, 9.6], "target": [5.8, 2.9, -0.8]}]},
        "vfx": [
            {"type": "heroEgg", "pos": [5.3, 3.06, 0.05], "scale": 1.25},
            {"type": "heroEgg", "pos": [6.9, 3.06, 0.25], "scale": 1.25},
        ],
    },
    # 2. Close-up on golden ES medallion + marble countertop & eggs
    {
        "id": "k_es_logo", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [6.4, 2.2, 0.5], "extent": 12},
        "actors": [
            {"character": "marcus", "pos": [6.3, -2.25], "yaw": 0, "clips": [{"clip": "eggNudgeFirst", "at": -10}], "faces": [{"f": 0, "v": "confident"}]},
        ],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [5.4, 2.6, 6.4], "target": [6.35, 2.15, 0.4]}]},
        "vfx": [
            {"type": "heroEgg", "pos": [5.1, 3.06, 0.15], "scale": 1.25},
        ],
    },
    # 3. Sunlit garden windows + Erik holding 12-egg carton
    {
        "id": "k_window_erik", "frames": 1, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-9.5, 2.8, 0.0], "extent": 18},
        "actors": [
            {"character": "erik", "pos": [-10.5, 0.0], "yaw": 90, "clips": [{"clip": "cartonHoldToss", "at": -10}], "faces": [{"f": 0, "v": "surprised"}]},
        ],
        "camera": {"fov": 45, "keys": [{"f": 0, "pos": [-6.2, 3.4, 8.8], "target": [-10.8, 3.0, -0.2]}]},
        "vfx": [
            {"type": "eggCarton", "handOf": 0, "hands": "R", "throwAt": 16, "throwOrigin": [-10.5, 4.7, 0.0], "handOffset": [0.0, 0.28, 0.0]},
        ],
    },
    # 4. Erik flinging 12-egg carton with scattering eggs!
    {
        "id": "k_carton_toss", "frames": 1, "startAt": 24, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-9.5, 2.8, 0.0], "extent": 18},
        "actors": [
            {"character": "erik", "pos": [-10.5, 0.0], "yaw": 90, "clips": [{"clip": "cartonHoldToss", "at": 0}], "faces": [{"f": 0, "v": "determined"}]},
        ],
        "camera": {"fov": 46, "keys": [{"f": 0, "pos": [-6.0, 3.5, 9.6], "target": [-10.8, 3.0, -0.2]}]},
        "vfx": [
            {"type": "eggCarton", "handOf": 0, "hands": "R", "throwAt": 16, "throwOrigin": [-10.5, 4.7, 0.0]},
        ],
    },
    # 5. Erik Superman belly-dive across sunlit oak floor!
    {
        "id": "k_dive", "frames": 1, "startAt": 12, "set": "eggKitchen", "look": "CINEMA_LIVING",
        "shadow": {"focus": [-3.0, 2.0, 0.0], "extent": 18},
        "actors": [
            {
                "character": "erik", "pos": [0.0, 0.0], "yaw": 0, "contactShadow": 0,
                "attach": {"to": "world", "offset": [0.0, -2.5, 0.0], "keys": [{"f": 0, "pos": [-2.5, 0.82, -0.24], "rot": [86, 90, 0]}]},
                "clips": [{"clip": "supermanDive", "at": -10}], "faces": [{"f": 0, "v": "determined"}],
            },
        ],
        "camera": {"fov": 46, "keys": [{"f": 0, "pos": [-2.2, 2.4, 8.8], "target": [-2.8, 1.4, -0.2]}]},
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "diveStreaks", "xKeys": [{"f": 0, "v": -6.0}, {"f": 20, "v": 1.0}], "y": 0.72, "z": -0.24, "startF": 0},
        ],
    },
    # 6. Broken island hole + Erik stuck inside + Marcus shocked!
    {
        "id": "k_broken_hole", "frames": 1, "startAt": 16, "set": "eggKitchen", "setParams": {"broken": True}, "look": "CINEMA_LIVING",
        "shadow": {"focus": [4.5, 2.4, -0.5], "extent": 16},
        "actors": [
            {"character": "marcus", "pos": [6.3, -2.25], "yaw": 0, "clips": [{"clip": "islandRecoilPeek", "at": 0}], "faces": [{"f": 0, "v": "hollowShock"}]},
            {
                "character": "erik", "pos": [0.0, 0.0], "yaw": 0, "contactShadow": 0,
                "attach": {"to": "world", "offset": [0.0, -2.6, 0.0], "keys": [{"f": 0, "pos": [4.15, 0.86, -0.24], "rot": [92, 90, 0]}]},
                "clips": [{"clip": "stuckTwitch", "at": -10}], "faces": [{"f": 0, "v": "crossEyed"}],
            },
        ],
        "camera": {"fov": 44, "keys": [{"f": 0, "pos": [3.5, 4.1, 9.6], "target": [4.8, 2.4, -0.4]}]},
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "islandSmash", "pos": [4.0, 1.05, -0.24], "t0": 10},
        ],
    },
    # 7. Close-up on cracked egg yolk splat right on Erik's stuck shorts!
    {
        "id": "k_egg_splat", "frames": 1, "startAt": 20, "set": "eggKitchen", "setParams": {"broken": True}, "look": "CINEMA_LIVING",
        "shadow": {"focus": [3.4, 1.6, -0.2], "extent": 12},
        "actors": [
            {
                "character": "erik", "pos": [0.0, 0.0], "yaw": 0, "contactShadow": 0,
                "attach": {"to": "world", "offset": [0.0, -2.6, 0.0], "keys": [{"f": 0, "pos": [4.15, 0.86, -0.24], "rot": [92, 90, 0]}]},
                "clips": [{"clip": "stuckTwitch", "at": -10}], "faces": [{"f": 0, "v": "crossEyed"}],
            },
        ],
        "camera": {"fov": 40, "keys": [{"f": 0, "pos": [2.2, 3.0, 4.8], "target": [3.2, 1.1, -0.24]}]},
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "heroEgg", "pos": [3.25, 1.24, -0.24], "scale": 1.35, "crackAt": 10, "splatPos": [3.25, 1.26, -0.24]},
        ],
    },
    # 8. Finale smug Marcus with stuck Erik + splat + ES medallion visible!
    {
        "id": "k_finale", "frames": 1, "startAt": 88, "set": "eggKitchen", "setParams": {"broken": True}, "look": "CINEMA_LIVING",
        "shadow": {"focus": [5.2, 2.6, -0.5], "extent": 16},
        "actors": [
            {"character": "marcus", "pos": [6.3, -2.25], "yaw": 0, "clips": [{"clip": "eggSecondAndSmug", "at": 0}], "faces": [{"f": 0, "v": "smug"}]},
            {
                "character": "erik", "pos": [0.0, 0.0], "yaw": 0, "contactShadow": 0,
                "attach": {"to": "world", "offset": [0.0, -2.6, 0.0], "keys": [{"f": 0, "pos": [4.15, 0.86, -0.24], "rot": [92, 90, 0]}]},
                "clips": [{"clip": "stuckTwitch", "at": -10}], "faces": [{"f": 0, "v": "crossEyed"}],
            },
        ],
        "camera": {"fov": 42, "keys": [{"f": 0, "pos": [4.6, 4.0, 8.8], "target": [5.2, 2.55, -0.6]}]},
        "vfx": [
            {"type": "worldAnchor"},
            {"type": "heroEgg", "pos": [3.25, 1.24, -0.24], "scale": 1.35, "crackAt": 10, "splatPos": [3.25, 1.26, -0.24]},
        ],
    },
]

for name, shots in [("chars_sheet", char_shots), ("set_sheet", set_shots)]:
    out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": CAST}, "captions": []}
    with open(os.path.join(HERE, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
print("Wrote chars_sheet.json and set_sheet.json")
