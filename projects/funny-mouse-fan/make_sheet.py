"""Renders an 8-view Empire Cinema review sheet for mouseLiving, cartoonMouse (+ cheese), ceilingFan, and Nana's cinemaMop."""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
studio_cast = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))

cast = {
    "brian": copy.deepcopy(studio_cast["brian"]),
    "maya": copy.deepcopy(studio_cast["maya"]),
    "nana": copy.deepcopy(studio_cast["nana"]),
}
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=2)

FAN_POS = [0.0, 15.8, 1.8]

def mk_shot(sid, cam, actors, vfx_list, focus=(0, 3, 0), extent=18):
    return {
        "id": sid,
        "frames": 1,
        "startAt": 12,
        "set": "mouseLiving",
        "look": "CINEMA_LIVING",
        "motionBlur": "off",
        "shadow": {"focus": list(focus), "extent": extent},
        "camera": cam,
        "actors": actors,
        "vfx": vfx_list,
    }

shots = [
    # 1. Wide establishing view of living room + couple on sofa + mouse + ceiling fan
    mk_shot(
        "01_establishing",
        {"fov": 48, "keys": [{"f": 0, "pos": [0.0, 5.4, 15.6], "target": [0.0, 5.8, -2.5]}]},
        [
            {"character": "brian", "pos": [-2.15, -2.65], "y": 0.0, "yaw": 5, "clips": [{"clip": "sofaWave", "at": -10}], "faces": [{"f": 0, "v": "bigHappy"}]},
            {"character": "maya", "pos": [2.15, -2.65], "y": 0.0, "yaw": -6, "clips": [{"clip": "sofaChill", "at": -10}], "faces": [{"f": 0, "v": "bigHappy"}]},
        ],
        [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 25}]},
            {"type": "cartoonMouse", "scale": 1.12, "keys": [{"f": 0, "pos": [0.0, 0.0, 2.2], "yaw": 180}], "sit": 0.25, "lookUp": 0.45},
        ],
        focus=(0, 4, -1), extent=22,
    ),
    # 2. Closer shot of Brian & Maya seated comfortably side-by-side on the beige sectional sofa
    mk_shot(
        "02_sofa_couple",
        {"fov": 42, "keys": [{"f": 0, "pos": [0.0, 4.1, 7.6], "target": [0.0, 3.0, -2.6]}]},
        [
            {"character": "brian", "pos": [-2.15, -2.65], "y": 0.0, "yaw": 6, "clips": [{"clip": "sofaChill", "at": -10}], "faces": [{"f": 0, "v": "bigHappy"}]},
            {"character": "maya", "pos": [2.15, -2.65], "y": 0.0, "yaw": -8, "clips": [{"clip": "sofaChill", "at": -10}], "faces": [{"f": 0, "v": "bigHappy"}]},
        ],
        [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 25}]},
        ],
        focus=(0, 3, -2.5), extent=14,
    ),
    # 3. Hero close-up of our sculpted SDF cartoonMouse sitting innocently on the glossy travertine tiles!
    mk_shot(
        "03_mouse_cute",
        {"fov": 36, "keys": [{"f": 0, "pos": [2.45, 1.95, 5.85], "target": [0.0, 0.72, 2.2]}]},
        [],
        [
            {"type": "cartoonMouse", "scale": 1.15, "keys": [{"f": 0, "pos": [0.0, 0.0, 2.2], "yaw": 28}], "sit": 0.2, "lookUp": 0.3},
        ],
        focus=(0, 0.8, 2.2), extent=6,
    ),
    # 4. Hero close-up of cartoonMouse sitting upright munching the golden Swiss cheese wedge with smug look!
    mk_shot(
        "04_mouse_cheese",
        {"fov": 36, "keys": [{"f": 0, "pos": [1.85, 2.05, 5.65], "target": [0.0, 0.92, 2.2]}]},
        [],
        [
            {"type": "cartoonMouse", "scale": 1.15, "keys": [{"f": 0, "pos": [0.0, 0.0, 2.2], "yaw": 18}], "sit": 0.95, "cheese": 1.0, "smug": 0.95, "chew": 1.0},
        ],
        focus=(0, 0.9, 2.2), extent=6,
    ),
    # 5. Nana gripping the realistic turquoise-blue microfiber cinemaMop cleanly with BOTH hands + looking up!
    mk_shot(
        "05_nana_mop",
        {"fov": 42, "keys": [{"f": 0, "pos": [-0.6, 3.6, 11.4], "target": [-3.0, 3.0, 2.4]}]},
        [
            {"character": "nana", "pos": [-3.8, 2.4], "yaw": 58, "clips": [{"clip": "mopLookUp", "at": 0}], "faces": [{"f": 0, "v": "suspicious"}]},
        ],
        [
            {"type": "cinemaMop", "handOf": 0, "hands": "both", "offset": [0.0, 0.0, 0.0]},
            {"type": "cartoonMouse", "scale": 1.1, "keys": [{"f": 0, "pos": [-0.4, 0.0, 2.7], "yaw": -28}], "sit": 0.95, "cheese": 1.0, "smug": 0.95, "chew": 1.0},
        ],
        focus=(-3.0, 2.5, 2.4), extent=12,
    ),
    # 6. Hero upward view of ceilingFan with Brian gripping outer wooden Blade #0!
    mk_shot(
        "06_ceiling_fan",
        {"fov": 48, "keys": [{"f": 0, "pos": [0.0, 6.2, 14.2], "target": [0.0, 11.4, 1.8]}]},
        [
            {
                "character": "brian",
                "pos": [0, 0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {"to": "blade", "keys": [{"f": 0, "pos": [0.68, -4.65, 0.0], "rot": [0, 0, 0]}]},
                "clips": [{"clip": "fanHang", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
            },
            {"character": "maya", "pos": [2.2, -5.05], "y": 3.85, "yaw": -10, "clips": [{"clip": "sofaPerch", "at": -10}], "faces": [{"f": 0, "v": "fright"}]},
        ],
        [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": -75}], "streakKeys": [{"f": 0, "v": 0.7}]},
        ],
        focus=(0, 11.0, 1.8), extent=22,
    ),
    # 7. Fan-attached spinning close-up on Brian's face + raised hand gripping walnut fan blade!
    mk_shot(
        "07_fan_pov_cu",
        {"fov": 44, "attach": "blade", "keys": [{"f": 0, "pos": [0.55, -1.25, 6.6], "target": [0.45, -1.15, 0.0]}]},
        [
            {
                "character": "brian",
                "pos": [0, 0],
                "yaw": 0,
                "contactShadow": 0,
                "attach": {"to": "blade", "keys": [{"f": 0, "pos": [0.68, -4.65, 0.0], "rot": [0, 0, 0]}]},
                "clips": [{"clip": "fanHang", "at": -10}],
                "faces": [{"f": 0, "v": "hollowShock"}],
            },
        ],
        [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 25}]},
        ],
        focus=(0, 12.0, 1.8), extent=18,
    ),
    # 8. Side sunlit window + drapes + potted plant + rear media wall check
    mk_shot(
        "08_window_side",
        {"fov": 50, "keys": [{"f": 0, "pos": [7.5, 4.8, 10.5], "target": [-7.5, 4.2, 0.2]}]},
        [],
        [
            {"type": "ceilingFan", "pos": FAN_POS, "angleKeys": [{"f": 0, "v": 25}]},
        ],
        focus=(-4, 4, 0), extent=24,
    ),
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
print("Wrote projects/funny-mouse-fan/sheet.json (8 views)")
