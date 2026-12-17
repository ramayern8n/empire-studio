"""Writes final.json (both Roblox parts, 720x1280), board.json or the review-sheet tiles.
usage: python -I projects/funny-backyard-fails/make_final.py [--sheet]"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])          # his cap, hair and ES jacket; the red striped shorts of the real clip
brian["outfit"]["legs"].update({"color": "#521179", "length": 0.5, "stripe": "#ffffff"})
cast = {"brian": brian}

def F(*p): return [{"f": f, "v": v} for f, v in p]
def CL(*p): return [{"clip": c, "at": -40} for c in p]
def cam(pos, target, fov): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def standing(x, z, yaw, clips, face): return {"character": "brian", "pos": [x, z], "yaw": yaw, "clips": CL(*clips), "faces": F((0, face))}
def lying(clips, face, x=-0.1):
    return {"character": "brian", "pos": [30, 0], "contactShadow": 0, "clips": CL(*clips), "faces": F((0, face)),
            "attach": {"to": "bed", "offset": [0, -2.6, 0], "keys": [{"f": 0, "pos": [x, 0.6, 0], "rot": [-90, 90, 0]}]}}
def house(keys=None, wall=0, **kw): return {"type": "brickHouse", "keys": keys or [{"f": 0}], "wall": [{"f": 0, "v": wall}], **kw}
def band(b, keys=None, **kw): return {"type": "resistanceBand", "house": keys or [{"f": 0}], "keys": [{"f": 0, "b": b, **kw}]}
def hammock(**k): 
    extra = {n: k.pop(n) for n in ("blur", "rotor") if n in k}
    if "blur" in extra: extra["blur"] = [{"f": 0, "v": extra["blur"]}]
    return {"type": "hammock", "pos": [30, 0, 0], "keys": [{"f": 0, **k}], **extra}
def loose(f0=1e9): return {"type": "yardLoose", "f0": f0, "pos": [30, 0, 0]}
def shot(id, actors, camera, vfx, focus, extent, frames=1):
    return {"id": id, "frames": frames, "set": "backyard", "look": "BACKYARD_DAY", "shadow": {"focus": focus, "extent": extent},
            "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off"}

HAND = [-1.4, 3.7, 0.95]
UP = [{"f": 0, "y": 5.5, "rz": 7, "rx": -4}]
sheet = [
 shot("v1_clip_A", [standing(0.4, 0, -62, ["bandPull"], "cocky")], cam([0.3, 4.2, 16], [-0.4, 3.6, 0], 38),
      [house(), band(HAND), hammock(), loose()], [0, 3, -2], 16),
 shot("v2_house", [standing(0.4, 0, -62, ["bandPull"], "cocky")], cam([7, 8, 27], [-1.5, 7.5, -8], 52),
      [house(crackAt=-200), band(HAND)], [-1, 6, -8], 24),
 shot("v3_house_up", [standing(2.0, 0.5, -64, ["bandHaul"], "strain")], cam([9, 6, 30], [-1.5, 8.5, -6], 55),
      [house(UP, crackAt=-200), band([0.3, 3.4, 1.4], UP, buzz=0.05), {"type": "puffs", "keys": [{"f": -40, "pos": [-9, -2]}, {"f": 0, "pos": [8, -3]}], "f0": -40, "f1": 0, "rate": 1.6, "size": 4.2, "rise": 2.4, "life": 46, "color": "#d9c2a0", "spread": 2.5, "y": 0.6}, {"type": "rubble", "pos": [-1, 1.5, -8], "spread": [15, 2, 6], "n": 70, "f0": -12, "power": 0.8}], [-1, 6, -6], 26),
 shot("v4_window", [standing(0, 0, 0, ["holdHandle"], "blank")], cam([1.4, 11.5, 14.5], [-0.1, 1.6, -0.6], 40),
      [house(wall=90), {"type": "resistanceBand", "a": [-4.2, 0.75, 2.6], "keys": [{"f": 0, "b": [-1.2, 3.6, 1.2], "sag": 1.2}]}, {"type": "rubble", "pos": [0, 1, 0], "spread": [13, 0.5, 9], "n": 60, "f0": -60, "power": 0.6}], [0, 1, -1], 18),
 shot("v5_clip_B", [lying(["loungeHammock"], "shut")], cam([30, 11, 13.5], [30, 1.9, -0.5], 42),
      [hammock(), loose(), house()], [30, 2, 0], 14),
 shot("v6_spinning", [lying(["loungeHammock"], "surprised")], cam([33, 7, 13], [30, 3, 0], 40),
      [hammock(roll=148, wrap=0.6, blur=1.0), loose(), house()], [30, 3, 0], 14),
 shot("v7_copter", [lying(["wrapped"], "hollowShock", -0.8)], cam([31, 6, 19], [30, 7, 0], 46),
      [hammock(y=5.5, yaw=28, wrap=1.0, roll=12, blur=1.0, rotor=True), loose(-22), house()], [30, 5, 0], 16),
 shot("v8_above", [lying(["wrapped"], "surprised", -0.8)], cam([32, 31, 24], [6, 4, -8], 52),
      [hammock(x=-15, y=17, z=-1, yaw=20, wrap=1.0), house(wall=90), loose(-60),
       {"type": "rubble", "pos": [0, 1, -3], "spread": [17, 0.5, 14], "n": 130, "f0": -90, "power": 0.7}], [4, 4, -6], 40),
]

# ------------------------------------------------------------------ timed shots
def K(f, ease=None, **v): return {"f": f, **v, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def cams(keys, fov, *shake): return {"fov": fov, "keys": keys, **({"shake": [{"f0": a, "f1": b, "ampDeg": [c, c], "mode": "random", "decay": 0.85} for a, b, c in shake]} if shake else {})}
def acts(clips, faces, x=0.0, z=0.0, yaw=0, **kw):
    return {"character": "brian", "pos": [x, z], "yaw": yaw, "clips": [{"clip": c, "at": -40 if t == 0 else t} for c, t in clips], "faces": F(*faces), **kw}
def bandv(house_keys, keys): return {"type": "resistanceBand", "house": house_keys, "keys": keys, "handOf": 0, "hands": "both"}
def torn(b): return {"type": "resistanceBand", "a": [-4.2, 0.75, 2.6], "keys": [{"f": 0, "b": b, "sag": 1.2}], "handOf": 0, "hands": "R"}
def V(*p): return [{"f": f, "v": v} for f, v in p]
def gust(power, **kw): return {"type": "windGust", "pos": [30, 3.4, 0.5], "dir": [1, -0.02, 0.3], "size": [15, 8, 9], "power": V(*power), **kw}
def windy(shot_, *p): shot_["setParams"] = {"wind": V(*p)}; return shot_
def dust(x0, x1, z, f0, f1, size=4.0, rate=1.6, y=0.6): return {"type": "puffs", "keys": [{"f": f0, "pos": [x0, z]}, {"f": f1, "pos": [x1, z]}], "f0": f0, "f1": f1, "rate": rate, "size": size, "rise": 2.4, "life": 40, "color": "#d9c2a0", "spread": 2.2, "y": y}
def bricks(pos, spread, n, f0, power): return {"type": "rubble", "pos": pos, "spread": spread, "n": n, "f0": f0, "power": power}
def rider(clips, faces, x=-0.1):
    x = -1.5 if x == -0.8 else x
    a = lying([], "shut", x); a["clips"] = [{"clip": c, "at": -40 if t == 0 else t} for c, t in clips]; a["faces"] = F(*faces); return a
def ham(keys, **kw): return {"type": "hammock", "pos": [30, 0, 0], "keys": keys, **kw}

STILL = [K(0)]
HH = [K(0, y=6.0, rz=8, rx=-5, z=0)]
timed = [
 # A1 the clip's framing: he pulls, it holds, he pulls harder
 shot("a1_pull", [acts([("bandPull", 0), ("bandHaul", 26)], [(0, "determined"), (16, "cocky"), (30, "strain")], 0.4, 0, -62)],
      cams([C(0, [0.3, 4.2, 16], [-0.3, 3.6, 0]), C(41, [0.4, 4.2, 15.6], [-0.15, 3.6, 0], "easeInOutSine")], 38, (30, 41, 0.25)),
      [house(), bandv(STILL, [K(0, b=HAND, buzz=0), K(26, b=HAND, buzz=0), K(38, "easeOutCubic", b=[-0.7, 3.0, 0.95], buzz=0.07)])], [0, 3, -2], 16, 42),
 # A2 the eye in the wall starts to give
 shot("a2_crack", [], cams([C(0, [-4.6, 9.4, -0.6], [-6.9, 9.1, -8]), C(35, [-5.4, 9.3, -2.2], [-7.1, 9.15, -8], "easeInOutSine")], 36, (6, 14, 0.5), (18, 35, 0.9)),
      [house(crackAt=2), {"type": "resistanceBand", "house": STILL, "keys": [K(0, b=[-0.6, 3.1, 0.9], buzz=0.04), K(35, b=[0.0, 3.05, 1.0], buzz=0.12)]},
       bricks([-7.4, 9.2, -7.4], [1.4, 1.4, 0.3], 14, 18, 0.55), dust(-8, -6.6, -7.4, 14, 34, 1.3, 1.0, 8.8)], [-6, 8, -8], 8, 36),
 # A3 the whole house comes out of the ground
 shot("a3_lift", [acts([("bandHaul", 0)], [(0, "strain")], 1.0, 0.4, -64, path=[{"f": 0, "pos": [1.0, 0.4]}, {"f": 53, "pos": [3.0, 0.6]}])],
      cams([C(0, [5, 5.5, 25], [-1.5, 6.0, -6]), C(53, [8.5, 6.0, 31], [-1.5, 9.0, -6], "easeInOutSine")], 55, (4, 20, 1.1), (20, 53, 0.4)),
      [house([K(0), K(6, y=0.25, rz=-1.0), K(10, y=0.1, rz=0.8), K(48, "easeInOutSine", y=6.0, rz=8, rx=-5)], crackAt=-200),
       bandv([K(0), K(6, y=0.25, rz=-1.0), K(10, y=0.1, rz=0.8), K(48, "easeInOutSine", y=6.0, rz=8, rx=-5)], [K(0, b=[-0.4, 3.1, 1.4], buzz=0.1), K(53, b=[1.6, 3.05, 1.6], buzz=0.05)]),
       bricks([-1, 1.0, -7], [15, 1.6, 6], 70, 8, 0.8), dust(-9, 8, -2, 6, 46)], [-1, 6, -6], 26, 54),
 # A4 silence... the band snaps back and the house comes with it
 shot("a4_snap", [acts([("bandHaul", 0)], [(0, "nervous"), (17, "surprised")], 3.0, 0.6, -40)],
      cams([C(0, [4.5, 1.6, 17], [0.0, 7.0, -4]), C(35, [4.5, 1.4, 17.5], [0.4, 9.0, -2], "easeInOutSine")], 58, (14, 24, 1.0)),
      [house([K(0, y=6.0, rz=8, rx=-5, z=0), K(14, y=6.3, rz=9, z=0), K(28, "easeInCubic", y=12, rz=-12, rx=16, z=6), K(35, "easeInQuad", y=7.5, rz=-4, rx=8, z=8)], crackAt=-200, hole=True),
       bandv([K(0, y=6.0, rz=8, rx=-5, z=0), K(14, y=6.3, rz=9, z=0), K(28, "easeInCubic", y=12, rz=-12, rx=16, z=6), K(35, "easeInQuad", y=7.5, rz=-4, rx=8, z=8)],
             [K(0, b=[1.6, 3.05, 1.6], sag=0, buzz=0.03), K(14, b=[1.6, 3.05, 1.6], sag=0), K(18, b=[1.3, 3.1, 1.5], sag=1.6, buzz=0.25), K(35, b=[1.0, 2.9, 1.4], sag=2.6, buzz=0.1)])], [1, 4, -2], 26, 36),
 # A5 it lands behind him and the front wall falls over him
 shot("a5_land", [acts([("holdHandle", 0)], [(0, "shut")], 0, 0, 0)],
      cams([C(0, [6.5, 9.0, 21], [-0.3, 4.0, -4]), C(29, [5.0, 10.0, 18], [-0.2, 2.6, -2], "easeInOutSine")], 48, (5, 14, 1.8), (21, 29, 2.0)),
      [house([K(0, y=9, z=0, rz=-5), K(6, "easeInQuad", y=0, z=0, rz=0)], crackAt=-200) | {"wall": [{"f": 0, "v": 0}, {"f": 9, "v": 0}, {"f": 22, "v": 90, "ease": "easeInQuad"}]},
       torn([-1.2, 3.6, 1.2]), bricks([0, 1.0, -6], [15, 1, 3], 40, 6, 0.9), bricks([0, 0.6, 2], [13, 0.4, 5], 46, 22, 0.8), dust(-8, 8, -6, 4, 12, 4.5, 2.4), dust(-7, 7, 2, 21, 27, 4.0, 2.2, 0.3)], [0, 2, -2], 20, 30),
 # A6 the face
 shot("a6_face", [acts([("holdHandle", 0)], [(0, "blank"), (14, "shut"), (17, "blank"), (32, "shut"), (35, "blank")], 0, 0, 0) | {"look": [0, 0], "blink": False}],
      cams([C(0, [0.4, 8.0, 12.0], [-0.1, 3.1, 0]), C(26, [0.1, 5.4, 9.0], [-0.1, 4.25, 0], "easeInOutSine"), C(47, [0.1, 5.3, 8.6], [-0.1, 4.3, 0])], 34),
      [house(wall=90), torn([-1.2, 3.6, 1.2]), bricks([0, 1.0, 0], [11, 0.5, 8], 50, -90, 0.5), bricks([1.5, 9.0, 0.5], [0.2, 0.2, 0.2], 1, 34, 0.15)], [0, 2, 0], 14, 48),

 # B1 the clip's framing: nap time, the first leaves drift in
 shot("b1_nap", [rider([("loungeHammock", 0)], [(0, "shut"), (16, "dotSmile"), (22, "shut")])],
      cams([C(0, [29.6, 11, 13.8], [29.6, 1.9, -0.5]), C(29, [29.6, 10.7, 13.3], [29.6, 2.0, -0.5], "easeInOutSine")], 42),
      [ham([K(0, roll=-6), K(16, "easeInOutSine", roll=6), K(29, "easeInOutSine", roll=-5)]), loose(), house(wall=90), gust([(0, 0), (14, 0), (29, 0.35)])], [30, 2, 0], 14, 30),
 # B1w the wind gets up: trees bend, the bulbs swing, a towel flies past, the hammock swings more and more
 windy(shot("b1_wind", [rider([("loungeHammock", 0)], [(0, "shut"), (13, "blank"), (23, "surprised"), (34, "nervous")])],
      cams([C(0, [28.0, 7.2, 20.5], [30, 4.1, -2]), C(44, [28.8, 6.4, 18.5], [30, 3.7, -1.5], "easeInOutSine")], 46, (26, 44, 0.45)),
      [ham([K(0, roll=-5), K(9, "easeInOutSine", roll=13), K(19, "easeInOutSine", roll=-22), K(31, "easeInOutSine", roll=36), K(44, "easeInOutSine", roll=-52)]), loose(), house(wall=90),
       gust([(0, 0.3), (12, 0.9), (44, 1.0)], towel={"f0": 8, "dur": 34, "y": 6.3, "z": 1.0}, lines=12, leaf=1.6, n=150),
       dust(22, 36, 2, 8, 42, 2.6, 0.8, 0.3)], [30, 3, 0], 18, 45), (0, 0.15), (14, 0.8), (44, 1.0)),
 # B2 over it goes
 windy(shot("b2_flip", [rider([("loungeHammock", 0)], [(0, "nervous"), (6, "surprised"), (18, "hollowShock")])],
      cams([C(0, [29.6, 10.6, 13.1], [29.6, 2.0, -0.5]), C(29, [29.6, 10.4, 13.3], [29.6, 2.4, -0.5])], 42, (6, 22, 0.6)),
      [ham([K(0, roll=-52), K(5, roll=-66), K(29, "easeInQuad", roll=360, wrap=0.25)], blur=V((0, 0), (14, 0), (29, 0.7))), loose(), house(wall=90),
       gust([(0, 1.0)], lines=12)], [30, 3, 0], 14, 30), (0, 1.0), (29, 1.0)),
 # B3 and it does not stop: the gust turns into a whirlwind
 windy(shot("b3_spin", [rider([("wrapped", 0)], [(0, "surprised"), (22, "scream")], -0.8)],
      cams([C(0, [34.4, 8.5, 17], [29.0, 2.8, 0]), C(41, [32.9, 7.5, 15.4], [28.8, 3.0, 0], "easeInOutSine")], 40, (18, 41, 0.5)),
      [ham([K(0, roll=0, wrap=0.25), K(21, roll=430, wrap=1.0), K(41, "easeInSine", roll=1440)], blur=V((0, 0.6), (21, 1.0))), loose(), house(wall=90),
       gust([(0, 1.0)], swirl=V((0, 0.1), (36, 1.0))), dust(27, 33, 1, 8, 40, 2.2, 0.9, 0.3)], [30, 3, 0], 14, 42), (0, 1.0), (41, 1.0)),
 # B4 helicopter
 windy(shot("b4_lift", [rider([("wrapped", 0)], [(0, "scream"), (20, "hollowShock"), (32, "scream")], -0.8)],
      cams([C(0, [31, 6.0, 20], [30, 3.5, 0]), C(14, [31, 6.0, 20], [30, 4.0, 0]), C(47, [31.5, 5.0, 21], [30, 11.0, 0], "easeInOutSine")], 48, (6, 40, 0.7)),
      [ham([K(0, roll=0, wrap=1.0, y=0, yaw=0), K(8, y=0.3, yaw=50), K(47, "easeInQuad", roll=720, y=12, yaw=760)], blur=V((0, 1.0)), rotor=True), loose(8), house(wall=90),
       gust([(0, 1.0)], swirl=V((0, 1.0))), dust(26, 34, 0.5, 4, 40, 4.5, 2.0, 0.4)], [30, 5, 0], 18, 48), (0, 1.0), (47, 1.0)),
 # B5 over the neighbourhood, past the wreck of the house
 shot("b5_above", [rider([("wrapped", 0)], [(0, "scream")], -0.8)],
      cams([C(0, [34, 30, 25], [10, 8, -7]), C(35, [26, 32, 25], [1, 4, -8], "easeInOutSine")], 52),
      [ham([K(0, roll=0, wrap=1.0, x=-11, y=19, z=-1, yaw=0), K(35, "easeInOutSine", roll=360, x=-22, y=15, z=-2, yaw=520)], blur=V((0, 0.8)), rotor=True), house(wall=90), loose(-90),
       bricks([0, 1, -3], [17, 0.5, 14], 130, -90, 0.7)], [0, 4, -6], 44, 36),
 # B6 the wind drops and it stops in mid-air
 shot("b6_stare", [rider([("wrapped", 0), ("peekDown", 16), ("stareCam", 36)], [(0, "surprised"), (18, "blank"), (36, "hollowShock")], -0.8) | {"blink": False}],
      cams([C(0, [31.0, 20.2, 15.5], [30, 18.3, 2.0]), C(18, [30.6, 19.5, 12.5], [30, 18.2, 2.4], "easeOutSine"), C(59, [30.3, 19.2, 11.0], [30, 18.35, 2.4], "easeOutSine")], 34),
      [ham([K(0, roll=-300, wrap=1.0, y=16, yaw=-300, tilt=-20), K(15, "easeOutCubic", roll=0, yaw=-90, tilt=-90), K(29, "easeInOutSine", yaw=-84, tilt=-93), K(44, "easeInOutSine", yaw=-94, tilt=-88), K(59, "easeInOutSine", yaw=-90, tilt=-90)],
           blur=V((0, 0.7), (14, 0)), bare=True), house(wall=90), loose(-90),
       {"type": "windGust", "pos": [30, 19, 1], "dir": [0.25, -0.12, 0], "size": [9, 7, 3], "n": 26, "lines": 0, "power": V((0, 1.0), (59, 1.0))}], [30, 19, 2], 12, 60),
]

mode = "sheet" if "--sheet" in sys.argv else "board" if "--board" in sys.argv else "final"
def tile(t, u):
    q = copy.deepcopy(t); q["frames"] = 1; q["startAt"] = int(round(u * (t["frames"] - 1))); q["id"] = f'{t["id"]}_{int(u * 100)}'; return q
out = sheet if mode == "sheet" else [tile(t, u) for t in timed for u in (0.3, 0.92)] if mode == "board" else timed
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "backyard_roblox_audio.wav")): doc["audio"] = "backyard_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print(len(out), "shots,", sum(t["frames"] for t in out), "frames ->", mode + ".json")
