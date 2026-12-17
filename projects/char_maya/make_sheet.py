"""Generates Round 1 Empire Cinema character review sheet for Maya (Brian's girlfriend)."""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
studio_cast = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))

maya = {
    "model": "detailed",
    "skin": "#f8c8a2",
    "hair": {
        "style": "long",
        "color": "#9a381c",
    },
    "outfit": {
        "torso": {
            "kind": "hoodie",
            "color": "#e85a8a",
            "cord": "#fff6ee",
            "letters": {
                "text": "ES",
                "color": "#fcaa00",
                "outline": "#521179",
            },
        },
        "sleeves": {
            "color": "#e85a8a",
            "length": 0.86,
            "cuff": "#fff6ee",
        },
        "legs": {
            "color": "#33476e",
            "shoes": "#fbf6f0",
            "shoeStripes": ["#e85a8a", "#fcaa00"],
        },
    },
    "face": {
        "brow": "#592212",
        "browWeight": 0.82,
        "eyeScale": 1.12,
        "lashes": True,
        "freckles": True,
        "lips": "#e25d7b",
        "friendly": True,
    },
    "accessories": {
        "hairBow": "#6a2cb0",
    },
}

cast = {
    "maya": maya,
    "brian": copy.deepcopy(studio_cast["brian"]),
}
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=2)

def mk_shot(sid, cam_pos, cam_target, fov, actors):
    return {
        "id": sid,
        "frames": 1,
        "startAt": 10,
        "set": "chocoLivingCinema",
        "setParams": {"chair": False, "plant": True},
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": [0, 2.5, 0], "extent": 10},
        "camera": {"fov": fov, "keys": [{"f": 0, "pos": cam_pos, "target": cam_target}]},
        "actors": actors,
        "vfx": [],
    }

def actor(char, pos, yaw, face, clip="rest"):
    return {
        "character": char,
        "pos": pos,
        "yaw": yaw,
        "clips": [{"clip": clip, "at": -10}],
        "faces": [{"f": 0, "v": face}],
    }

shots = [
    mk_shot("01_front", [0.0, 3.2, 10.2], [0.0, 2.95, 0.0], 42, [actor("maya", [0, 0], 0, "bigHappy")]),
    mk_shot("02_three_q", [5.2, 3.3, 8.6], [0.0, 2.95, 0.0], 42, [actor("maya", [0, 0], 0, "confident")]),
    mk_shot("03_side", [9.4, 3.2, 0.8], [0.0, 3.0, 0.0], 42, [actor("maya", [0, 0], 0, "bigHappy")]),
    mk_shot("04_back", [0.4, 3.3, 9.6], [0.0, 3.0, 0.0], 42, [actor("maya", [0, 0], 180, "bigHappy")]),
    mk_shot("05_couple", [0.0, 3.3, 12.2], [0.0, 2.95, 0.0], 44, [
        actor("brian", [-1.72, 0.0], 10, "bigHappy"),
        actor("maya", [1.72, 0.0], -10, "bigHappy"),
    ]),
    mk_shot("06_cu_happy", [0.2, 4.75, 4.4], [0.0, 4.55, 0.0], 34, [actor("maya", [0, 0], 8, "bigHappy")]),
    mk_shot("07_cu_wink", [-0.3, 4.75, 4.4], [0.0, 4.55, 0.0], 34, [actor("maya", [0, 0], -10, "wink")]),
    mk_shot("08_cu_terror", [0.1, 4.75, 4.6], [0.0, 4.55, 0.0], 34, [actor("maya", [0, 0], 0, "terror", "startle")]),
]

payload = {
    "shots": {
        "fps": 30,
        "width": 720,
        "height": 1280,
        "shots": shots,
        "cast": cast,
    },
    "captions": [],
}
json.dump(payload, open(os.path.join(HERE, "sheet.json"), "w", encoding="utf-8"), indent=2)
print("Wrote projects/char_maya/cast.json and sheet.json (8 views)")
