"""settest.json: one still per set view and per object, for the review sheet (16:9)"""
import json, pathlib

here = pathlib.Path(__file__).parent
cast = json.loads((here / "cast.json").read_text(encoding="utf-8"))
shots = []


def shot(set_, pos, target, actors=(), vfx=(), params=None, fov=38, look="BACKYARD_DAY", at=40, extent=24):
    acts = []
    for a in actors:
        who, x, z = a[:3]
        d = {"character": who, "pos": [x, z], "yaw": 0, "faces": [{"f": 0, "v": "neutralTalk"}]}
        d.update(a[3] if len(a) > 3 else {})
        acts.append(d)
    shots.append({"id": f"t{len(shots)}", "frames": 1, "startAt": at, "set": set_, "look": look, "setParams": params or {},
                  "shadow": {"focus": [target[0], 0, target[2]], "extent": extent}, "actors": acts, "vfx": list(vfx),
                  "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}})


def hold(clip, **kw):
    return {"clips": [{"clip": clip, "at": 0}], **kw}


SCH = {"name": "SUNNY HILL SCHOOL", "bench": False}
# 0-1: the hook at the mansion gate
shot("mansion", [1.5, 6, 19], [0, 4.6, -3], [("brian", -1.6, -1.4, hold("holdSmall")), ("kyleSock", 3.2, 3.6, {"yaw": -28, "faces": [{"f": 0, "v": "surprised"}]})],
     [{"type": "goldGate", "pos": [0, 0, 1]}, {"type": "cookie", "handOf": 0}])
shot("mansion", [0, 17, 46], [0, 8, -20], fov=44, extent=50)
# 2-4: the school yard, cookie and shoe
shot("schoolyard", [0, 5.4, 16], [0, 3.8, -1], [("brian", -2.4, 0, hold("holdSmall", yaw=25)), ("josh", 2.4, 0, {"yaw": -25, "faces": [{"f": 0, "v": "bigHappy"}]})], [{"type": "cookie", "handOf": 0}], SCH)
shot("schoolyard", [0, 5, 14], [0, 3.6, 0], [("joshSock", -2, 0, hold("holdSmall", yaw=20)), ("brian", 2.2, 0, hold("holdSmall", yaw=-20))], [{"type": "sneaker", "handOf": 0, "rotY": 70}, {"type": "cookie", "handOf": 1}], SCH)
shot("schoolyard", [0, 1.7, 6.6], [0, 0.9, 0], [("joshSock", 0, 0)], (), SCH)
# 5-7: the lake
shot("lake", [0, 11, 30], [0, 2.5, -12], fov=44, extent=40)
shot("lake", [0, 5.6, 17], [1, 3.8, -2], [("brian", -3, 0, hold("holdSmall", yaw=25)), ("manSock", 3, -0.5, {"yaw": -25, "faces": [{"f": 0, "v": "surprised"}]})], [{"type": "sneaker", "handOf": 0, "rotY": 70}])
shot("lake", [-5, 6, 16], [2, 4, -4], [("brian", -1, -1, hold("castForward", yaw=60))], [{"type": "fishingRod", "handOf": 0, "tip": [3.4, 2.8, -0.8], "line": [8, 0.2, -12]}])
# 8-10: the bakery
shot("bakery", [0, 8, 32], [0, 5.5, -7], vfx=[{"type": "chefHat", "pos": [6.4, 10, -5.4], "rotZ": 18}], fov=42, extent=34)
shot("bakery", [0, 6, 17], [0, 4.6, -3], [("bakerNoHat", 3, -1, {"yaw": -20, "faces": [{"f": 0, "v": "surprised"}]}), ("brian", -3, 0, hold("castForward", yaw=60))],
     [{"type": "fishingRod", "handOf": 1, "tip": [3, 4.6, -1.4], "line": [6.4, 10.6, -5.4]}, {"type": "chefHat", "pos": [6.4, 10, -5.4], "rotZ": 18}])
shot("bakery", [0, 5.4, 16], [0, 3.8, -1], [("brian", -1.4, -0.4, hold("holdSmall")), ("baker", 4.2, 0, {"yaw": -25, "faces": [{"f": 0, "v": "bigHappy"}]})], [{"type": "giantCake", "handOf": 0}])
# 11-14: Nana's street and the scooter
shot("nanaStreet", [0, 8, 30], [-2, 4, -4], fov=42, extent=34)
shot("nanaStreet", [0, 5.4, 17], [0.5, 3.6, -1], [("nana", -3, -0.6, {"yaw": 25, "faces": [{"f": 0, "v": "dotSmile"}]})], [{"type": "giantCake", "pos": [-6.6, 0, 0]}, {"type": "pinkScooter", "pos": [3.4, 0, 0.6], "rotY": -20}])
shot("nanaStreet", [2, 6, 17], [0, 4, 0], [("brian", 0, 0, {"attach": {"to": "scooter", "keys": [{"f": 0, "pos": [0, 0, 0]}]}, "yaw": 90, "clips": [{"clip": "reachForward", "at": 0}], "faces": [{"f": 0, "v": "surprised"}]})], [{"type": "pinkScooter", "pos": [0, 0, 2]}])
shot("nanaStreet", [0, 6, 20], [0, 4.6, 1], [("kyle", 0, 2, {"faces": [{"f": 0, "v": "surprised"}]}), ("brian", 0, 0, {"attach": {"to": "scooter", "keys": [{"f": 0, "pos": [0, 0, 0]}]}, "yaw": 90, "clips": [{"clip": "armsUp", "at": 0}]})],
     [{"type": "pinkScooter", "from": [-9, 0, 2.6], "pos": [9, 0, 2.6], "moveAt": 0, "moveDur": 80, "jumpAt": 27, "jumpHeight": 4.5}])
# 15-18: Barbara and the golden egg
shot("lake", [0, 2.6, 8], [0, 1.4, 0], vfx=[{"type": "hen", "pos": [-1.7, 0, 0], "rotY": 20}, {"type": "hen", "pos": [1.7, 0, 0], "rotY": -55, "layAt": 30}], fov=34)
shot("lake", [0, 5.2, 14], [0, 3.6, 0], [("man", -2.6, 0, hold("holdSmall", yaw=25)), ("brian", 2.6, 0, {"yaw": -30, "faces": [{"f": 0, "v": "deadpan"}]})], [{"type": "hen", "handOf": 0, "stareAt": 0}])
shot("lake", [0, 4, 11], [0, 2.4, 0], [("brian", -2.2, 0, hold("holdSmall", yaw=20, faces=[{"f": 0, "v": "surprised"}]))], [{"type": "goldenEgg", "handOf": 0}, {"type": "hen", "pos": [1.6, 0, 0.6], "rotY": -30}])
shot("schoolyard", [0, 5.4, 17], [0, 3.6, 0], [("kyle", -3.6, 0, hold("holdSmall", yaw=15)), ("kyle", 0, 0, hold("holdSmall")), ("kyleSock", 3.8, 0, hold("holdSmall", yaw=-15))],
     [{"type": "jacket", "handOf": 0}, {"type": "bigFish", "handOf": 1}, {"type": "sneaker", "handOf": 2, "rotY": 70}], SCH)
# 19-25: the car, the hall, the fridge
shot("mansion", [2, 6, 22], [0, 3.6, 2], [("bakerRich", 2.6, 4.5, {"yaw": -10})], [{"type": "blackCar", "pos": [-5, 0, 3], "rotY": 8}])
shot("mansion", [1.5, 5, 13], [0, 3.6, 2], [("bakerRich", -2.4, 2, hold("holdSmall", yaw=25)), ("brian", 2.4, 2, hold("holdSmall", yaw=-25))], [{"type": "bigKey", "handOf": 0, "scale": 1.3}, {"type": "goldenEgg", "handOf": 1}])
shot("mansion", [6, 9, 12], [15, 1.5, -8], fov=42)
shot("mansionHall", [0, 8, 27], [0, 6, -8], [("brian", 0, 1, hold("armsUp", faces=[{"f": 0, "v": "bigHappy"}]))], look="HALL_DAY", fov=44, extent=34)
shot("mansionHall", [-8, 5.5, 9], [-12, 3.6, -7], look="HALL_DAY", fov=44)
shot("mansionHall", [7, 6, 10], [13, 3.6, -7], look="HALL_DAY", fov=44)
shot("mansionKitchen", [0, 6.4, 19], [0, 5, -5], [("brian", -5.4, -1, {"yaw": 30, "faces": [{"f": 0, "v": "deadpan"}]})], [{"type": "fridge", "openAt": 0}], look="INTERIOR_NEUTRAL", fov=42)
shot("mansion", [0, 5.6, 17], [0, 4, -2], [("brian", -3, -1.5, hold("holdSmall", yaw=20, faces=[{"f": 0, "v": "surprised"}])), ("josh", 2.8, 3, hold("holdSmall", yaw=-20, faces=[{"f": 0, "v": "bigHappy"}]))],
     [{"type": "goldGate", "pos": [0, 0, 0.5], "open": 0.7}, {"type": "cookie", "handOf": 1}])

(here / "settest.json").write_text(json.dumps({"captions": [], "counter": [{"f": 0, "label": "TRADE 1/6", "value": 1}], "shots": {"fps": 30, "width": 1280, "height": 720, "cast": cast, "shots": shots}}), encoding="utf-8")
print(len(shots))

# close looks
base = json.loads((here / "settest.json").read_text(encoding="utf-8"))
pick = [0, 2, 3, 9, 10, 17, 20, 26]
base["shots"]["shots"] = [base["shots"]["shots"][i] for i in pick]
(here / "closetest.json").write_text(json.dumps(base), encoding="utf-8")
