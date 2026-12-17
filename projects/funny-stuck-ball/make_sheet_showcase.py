"""Round 1 Review Sheet scene for funny-stuck-ball: places nightCourt, outdoorHoop, stuck basketball,
cast (Brian, Kyle, Josh) and all hero objects (slipper, gymBag, bottle, bench) so views.json inspects everything."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
studio = json.loads((ROOT / "data" / "cast.json").read_text(encoding="utf-8"))

es = {"text": "ES", "color": "#fcaa00", "outline": "#3d1262"}

def make_cast():
    brian = copy.deepcopy(studio["brian"])
    brian["outfit"]["torso"] = {
        "kind": "jersey", "color": "#521179", "trim": "#fcaa00", "letters": es,
    }
    brian["outfit"]["sleeves"] = {"color": "#521179", "length": 0.42, "cuff": "#fcaa00"}
    brian["outfit"]["legs"].update({"color": "#521179", "length": 0.5, "stripe": "#ffffff", "shoes": "#1b1c22"})

    kyle = copy.deepcopy(studio["kyle"])
    kyle["outfit"]["torso"] = {
        "kind": "jersey", "color": "#4f1a24", "trim": "#f0e8dc",
        "letters": {"text": "23", "color": "#f4ede0", "outline": "#240a10"},
    }
    kyle["outfit"]["sleeves"] = {"color": "#4f1a24", "length": 0.35, "cuff": "#f0e8dc"}
    kyle["outfit"]["legs"].update({"color": "#1a1b22", "length": 0.5, "stripe": "#f0e8dc", "shoes": "#e8e4dc"})
    kyle.pop("accessories", None)

    josh = copy.deepcopy(studio["josh"])
    josh["outfit"]["torso"] = {
        "kind": "jersey", "color": "#ebeae4", "trim": "#2b6f88",
        "letters": {"text": "07", "color": "#2b6f88", "outline": "#163a48"},
    }
    josh["outfit"]["sleeves"] = {"color": "#ebeae4", "length": 0.4, "cuff": "#2b6f88"}
    josh["outfit"]["legs"].update({"color": "#1b1e26", "length": 0.5, "shoes": "#202228"})
    josh.pop("accessories", None)

    return {"brian": brian, "kyle": kyle, "josh": josh}

HOOP_POS = [0, 9.2, -10.8]

shot0 = {
    "id": "sheet_showcase",
    "frames": 60,
    "set": "nightCourt",
    "setParams": {"sideBench": True, "rightPole": True, "tents": True, "truss": True},
    "look": "COURT_NIGHT",
    "shadow": {"focus": [0, 4, -6], "extent": 24},
    "camera": {"fov": 46, "keys": [{"f": 0, "pos": [-9.5, 5.4, 7.5], "target": [0.4, 6.2, -10.0]}]},
    "actors": [
        # 0: Brian (foreground left, ready to flick slide)
        {
            "character": "brian", "pos": [-4.4, -1.0], "yaw": 146,
            "clips": [{"clip": "rest", "at": -20}],
            "faces": [{"f": 0, "v": "smug"}], "blink": False,
        },
        # 1: Kyle (standing hands-on-hips under hoop, just like real clip)
        {
            "character": "kyle", "pos": [1.8, -9.2], "yaw": -16,
            "clips": [{"clip": "handsOnHips", "at": -20}],
            "faces": [{"f": 0, "v": "confident"}], "blink": False,
        },
        # 2: Josh (right of key, looking up at stuck ball)
        {
            "character": "josh", "pos": [4.2, -5.0], "yaw": -138,
            "clips": [{"clip": "watchUp", "at": -20}],
            "faces": [{"f": 0, "v": "surprised"}], "blink": False,
        },
    ],
    "vfx": [
        # Outdoor park hoop with white weathered board & net
        {"type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28, "sag": [{"f": 0, "v": 0}]},
        # Basketball wedged tightly between rim and backboard!
        {"type": "basketball", "radius": 0.54, "keys": [{"f": 0, "pos": [-0.08, 9.52, -11.92]}]},
        # Hero slides on Brian's feet + one floating hero showcase slipper at [-6.8, 2.0, -3.0] for 3/4 close-up inspection
        {"type": "slipper", "footOf": 0, "foot": "R", "footYaw": 146, "scale": 1.05},
        {"type": "slipper", "footOf": 0, "foot": "L", "footYaw": 146, "scale": 1.05},
        {"type": "slipper", "pos": [-6.8, 2.0, -3.0], "rot": [18, 52, -12], "scale": 1.35},
        # Hero thrown props showcase neatly arranged near sideline for review view #7
        {"type": "courtProp", "kind": "gymBag", "pos": [8.6, 0.72, -3.5], "rot": [0, -28, 0], "scale": 1.05},
        {"type": "courtProp", "kind": "bottle", "pos": [7.2, 0.0, -2.6], "rot": [0, 15, 0], "scale": 1.05},
    ],
}

cast = make_cast()
(PROJ / "cast.json").write_text(json.dumps(cast, indent=2), encoding="utf-8")
(PROJ / "final.json").write_text(
    json.dumps({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": [shot0], "cast": cast}, "captions": []}, indent=2),
    encoding="utf-8",
)
print("wrote showcase final.json")
