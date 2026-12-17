"""Writes three one-shot scratch projects (dog on the road, dog in the air, police car with Brian and Kyle, the avenue) for review sheets.
usage: python projects/funny-dog-police/make_sheets.py ; then scripts/remix_sheet.sh projects/funny-dog-police/sheets/<name> projects/funny-dog-police/sheets/<name>/views.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S = os.path.join(D, "sheets")
def write(name, sh, views):
    d = os.path.join(S, name); os.makedirs(d, exist_ok=True)
    json.dump({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": [sh], "cast": CAST}, "captions": []}, open(os.path.join(d, "final.json"), "w"), indent=1)
    json.dump(views, open(os.path.join(d, "views.json"), "w"), indent=1)

def around(cx, cy, cz, r=18, h=5, fov=40):
    import math
    out = []
    for name, ang in [("side (near)", 90), ("front 3/4", 40), ("front", 0), ("back 3/4", 150)]:
        a = math.radians(ang); out.append({"name": name, "pos": [cx + math.sin(a) * r * 0.0 + math.cos(a) * r, h, cz + math.sin(a) * r], "target": [cx, cy, cz], "fov": fov})
    return out

# dog on the road (backpack closed), pedalling; at the sheet frame (30) it is at x=10
dogkeys = [{"f": 0, "pos": [0, 0, 4.5]}, {"f": 60, "pos": [20, 0, 4.5]}]
v = around(10, 3.6, 4.5, 15, 4.5, 38) + [
  {"name": "face", "pos": [16.5, 5.6, 8.5], "target": [10.5, 5.0, 4.5], "fov": 30},
  {"name": "legs and pedals", "pos": [10, 2.2, 11.5], "target": [10, 2.3, 4.5], "fov": 34},
  {"name": "backpack", "pos": [2.5, 5.2, 9.0], "target": [9.4, 4.6, 4.5], "fov": 34},
  {"name": "with road", "pos": [-6, 5.0, 14], "target": [20, 3.5, 2], "fov": 47}]
write("dog", shot("dog", 1, [], cam([{"f": 0, "pos": [0, 5, 10], "target": [10, 4, 4.5]}]), vfx=[{"type": "dogCyclist", "keys": dogkeys, "faces": [{"f": 0, "v": "cheeky"}], "looks": [{"f": 0, "v": [0.9, 0]}]}]), v)

# dog flying with the propeller open
fk = [{"f": 0, "pos": [0, 14, 4.5], "pitch": 18}, {"f": 60, "pos": [30, 22, 4.5], "pitch": 18}]
v = around(15, 18, 4.5, 15, 18, 38) + [
  {"name": "face happy", "pos": [22, 20.5, 9.5], "target": [15.6, 19.2, 4.5], "fov": 30},
  {"name": "propeller from above", "pos": [10, 30, 12], "target": [14, 20.5, 4.5], "fov": 40},
  {"name": "from the street", "pos": [8, 2, 20], "target": [18, 20, 4.5], "fov": 47},
  {"name": "propeller side", "pos": [14.5, 21, 14], "target": [14.5, 20.5, 4.5], "fov": 32}]
write("dogfly", shot("dogfly", 1, [], cam([{"f": 0, "pos": [0, 5, 10], "target": [10, 4, 4.5]}]),
      vfx=[{"type": "dogCyclist", "keys": fk, "propOpen": -100, "faces": [{"f": 0, "v": "happy"}]}]), v)

# police car with Brian (passenger, near side) and Kyle (driver)
ck = [{"f": 0, "pos": [0, 0, 0]}, {"f": 60, "pos": [20, 0, 0]}]
def rider(ch, dz, face, clip="sitRest", yaw=90, prop=None, y=-0.2): r = {"character": ch, "pos": [0.4, dz], "y": y, "yaw": yaw, "faces": [{"f": 0, "v": face}], "clips": [{"clip": clip, "at": 0}],
    "path": [{"f": 0, "pos": [0.4, dz]}, {"f": 60, "pos": [20.4, dz]}]}; (r.update({"prop": prop}) if prop else None); return r
v = around(10, 3, 0, 24, 7, 40) + [
  {"name": "cop at the window", "pos": [10, 5.2, 9.5], "target": [10.4, 4.6, 1.35], "fov": 36},
  {"name": "windscreen", "pos": [24, 5.5, 4], "target": [10, 4.5, 0], "fov": 42},
  {"name": "Brian close-up", "pos": [11.5, 4.9, 6.6], "target": [10.4, 4.7, 1.35], "fov": 22},
  {"name": "seating from above", "pos": [10, 12, 6], "target": [10, 3.6, 0.3], "fov": 36}]
write("car", shot("car", 1, [rider("brianCop", 1.35, "hollowShock", "sitShout", 90, "megaphone", 0.1), rider("kyleCop", -1.35, "confident", "sitDrive")], cam([{"f": 0, "pos": [0, 5, 10], "target": [10, 4, 0]}]),
      vfx=[{"type": "policeCar", "keys": ck}]), v)

# the avenue
v = [{"name": "from the road", "pos": [0, 4.5, 13], "target": [30, 6, -8], "fov": 47},
     {"name": "far row", "pos": [30, 5, 10], "target": [30, 8, -22], "fov": 50},
     {"name": "near row", "pos": [40, 5, -6], "target": [40, 9, 22], "fov": 50},
     {"name": "high wide", "pos": [-10, 30, 60], "target": [50, 5, -5], "fov": 55},
     {"name": "along the road", "pos": [-60, 3.5, 4], "target": [60, 4, 0], "fov": 50},
     {"name": "shop fronts", "pos": [60, 3.0, 10], "target": [62, 3.5, -20], "fov": 40},
     {"name": "crosswalk", "pos": [66, 5, 9], "target": [74, 0, -2], "fov": 45},
     {"name": "street from low", "pos": [20, 1.5, 14], "target": [60, 6, -10], "fov": 55}]
write("avenue", shot("avenue", 1, [], cam([{"f": 0, "pos": [0, 5, 10], "target": [10, 4, 0]}])), v)
print("ok")

# the dog's expressions: eight dogs in a row, one close-up each
names = ["serious", "smirk", "cheeky", "happy", "determined", "wow", "scared", "silly"]
vf = [{"type": "dogCyclist", "keys": [{"f": 0, "pos": [i * 9, 0, 4.5]}, {"f": 60, "pos": [i * 9 + 0.01, 0, 4.5]}], "faces": [{"f": 0, "v": n}], "looks": [{"f": 0, "v": [0.9, 0] if n in ("smirk", "cheeky", "determined") else [0, 0]}]} for i, n in enumerate(names)]
v = [{"name": n, "pos": [i * 9 + 8.5, 5.9, 8.2], "target": [i * 9 + 0.4, 5.2, 4.5], "fov": 28} for i, n in enumerate(names)]
write("dogfaces", shot("dogfaces", 1, [], cam([{"f": 0, "pos": [0, 5, 10], "target": [10, 4, 4.5]}]), vfx=vf), v)
print("ok2")
