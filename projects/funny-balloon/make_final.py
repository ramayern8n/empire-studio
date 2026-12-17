"""Writes final.json (Roblox part, 720x1280) or board.json for the balloon remix.
usage: python -I projects/funny-balloon/make_final.py [--board]"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])          # his cap, hair and ES jacket; grey like the man's in the real clip
brian["outfit"]["torso"].update({"color": "#6d707a", "buttons": "#f2f2f2"})
brian["outfit"]["sleeves"]["color"] = "#6d707a"
brian["outfit"]["legs"]["color"] = "#26262c"
cast = {"brian": brian, "josh": studio["josh"]}

SEAT = 1.6
DIR = [-0.76, 0.64, 0.04]
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def cam(keys, fov=46, **kw): return {"fov": fov, "keys": keys, **kw}
def F(*p): return [{"f": f, "v": v} for f, v in p]
def CL(*p): return [{"clip": c, "at": -30 if t == 0 else t} for c, t in p]
def sitting(cl, fc, **kw):
    return {"character": "brian", "pos": [0, 0], "y": SEAT, "yaw": -55, "contactShadow": 0, "clips": CL(*cl), "faces": F(*fc), **kw}
def floating(keys, fc, yaw, **kw):   # keys: (f, x, y, z)
    return {"character": "brian", "pos": [keys[0][1], keys[0][3]], "y": keys[0][2], "yaw": yaw, "contactShadow": 0,
            "path": [{"f": f, "pos": [x, z], "y": y} for f, x, y, z in keys], "clips": CL(("puffFloat", 0)), "faces": F(*fc),
            "puffKeys": [K(0, 1)], "cheekKeys": [K(0, 1)], **kw}
def josh(x, z, yaw, cl, fc): return {"character": "josh", "pos": [x, z], "yaw": yaw, "prop": "phone", "clips": CL(*cl), "faces": F(*fc)}
def balloon(keys, **kw): return {"type": "balloon", "mouthOf": 0, "dir": DIR, "keys": keys, **kw}
def shot(id, frames, actors, camera, vfx=(), bumps=(), focus=(0, 3, 0), extent=16, **kw):
    s = {"id": id, "frames": frames, "set": "shopLounge", "look": "SHOP_INDOOR", "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": list(vfx), "motionBlur": "off", "setParams": {"bumps": [list(b) for b in bumps]}}
    s.update(kw); return s

shots = [
 # 1 the clip's framing: blowing
 shot("s1_blow", 48, [sitting([("chairSit", 0), ("chairBlow", 0)], [(0, "shut")], cheekKeys=[K(0, 0.3), K(12, 0.55), K(24, 0.3), K(36, 0.6), K(47, 0.4)])],
      cam([C(0, [2, 8, 19], [-0.9, 4.3, 0]), C(47, [1.2, 7.2, 16.5], [-1.0, 4.4, 0], "easeInOutSine")], 46, roll=11),
      [balloon([K(0, 0.4), K(14, 0.75), K(18, 0.68), K(34, 1.05), K(38, 0.98), K(47, 1.2)])]),
 # 2 close: smug, one more breath
 shot("s2_smug", 36, [sitting([("chairSit", 0), ("chairBlow", 0)], [(0, "cocky"), (20, "shut")], cheekKeys=[K(0, 0.45), K(16, 0.7), K(35, 0.95)])],
      cam([C(0, [1.0, 5.2, 14], [-1.3, 4.6, 0.6]), C(35, [0.4, 5.0, 12.6], [-1.3, 4.7, 0.6], "easeInOutSine")], 38, roll=6),
      [balloon([K(0, 1.15), K(20, 1.42, "easeOutSine"), K(35, 1.6)], shiver=[22, 36])]),
 # 3 it should burst: it goes back in
 shot("s3_suck", 42, [sitting([("chairSit", 0), ("chairBlow", 0)], [(0, "surprised"), (26, "hollowShock")], cheekKeys=[K(0, 0.6), K(12, 0.6), K(30, 1.15, "easeInQuad"), K(41, 1)],
                             puffKeys=[K(0, 0), K(30, 0), K(41, 0.14, "easeOutQuad")])],
      cam([C(0, [3.2, 5.0, 12], [-1.2, 4.5, 0.5]), C(12, [3.2, 5.0, 12], [-1.2, 4.5, 0.5]), C(41, [2.0, 4.8, 10], [-0.5, 4.2, 0.2], "easeInQuad")], 40,
          shake=[{"f0": 14, "f1": 32, "ampDeg": [0.6, 0.6], "mode": "random"}]),
      [balloon([K(0, 1.6), K(12, 1.6), K(30, 0.0, "easeInQuad")], shiver=[0, 14]), {"type": "airStream", "mouthOf": 0, "dir": DIR, "f0": 13, "f1": 31}]),
 # 4 three jolts
 shot("s4_inflate", 54, [sitting([("chairSit", 0), ("chairShock", 0)], [(0, "surprised"), (20, "hollowShock"), (36, "surprised")], cheekKeys=[K(0, 1)],
                                puffKeys=[K(0, 0.14), K(4, 0.14), K(10, 0.42, "backOut"), K(20, 0.42), K(26, 0.7, "backOut"), K(36, 0.7), K(44, 1.0, "backOut")]),
                         josh(-3.9, 0.2, 93, [("filmPhone", 0), ("phoneDown", 30)], [(0, "neutralTalk"), (12, "surprised"), (34, "amazed")])],
      cam([C(0, [-7.5, 5.6, 12.5], [0.3, 3.4, 0]), C(36, [-7.8, 5.4, 13.5], [0.5, 3.7, 0], "easeInOutSine"), C(53, [-8, 5.4, 14.5], [0.6, 3.8, 0])], 44,
          shake=[{"f0": 6, "f1": 14, "ampDeg": [0.8, 0.8], "mode": "random", "decay": 0.75}, {"f0": 22, "f1": 30, "ampDeg": [0.9, 0.9], "mode": "random", "decay": 0.75}, {"f0": 40, "f1": 50, "ampDeg": [1.2, 1.2], "mode": "random", "decay": 0.75}])),
 # 5 lift off
 shot("s5_float", 66, [floating([(0, 0, 1.3, 0), (10, 0, 1.2, 0), (34, -0.4, 3.4, 0.3), (65, -1.2, 6.0, 0.3)], [(0, "surprised"), (30, "hollowShock")], -20,
                               pitchKeys=[K(0, -6), K(30, 8, "easeInOutSine"), K(65, -8, "easeInOutSine")]),
                       josh(4.6, 0.7, -97, [("phoneDown", -20), ("lookUpHigh", 24)], [(0, "amazed"), (30, "surprised")])],
      cam([C(0, [1, 3.2, 20], [0.2, 4.4, 0]), C(24, [1, 3.0, 20], [0.1, 5.2, 0], "easeInOutSine"), C(65, [0.8, 3.0, 21], [-0.4, 8.6, 0], "easeInOutSine")], 50), focus=(0, 5, 0), extent=18),
 # 6 the lamps
 shot("s6_lamps", 42, [floating([(0, -2.2, 6.0, 0.4), (41, 2.0, 7.2, 0)], [(0, "surprised"), (18, "shut"), (28, "surprised")], 0,
                               yawKeys=[K(0, -30), K(41, 35, "easeInOutSine")], pitchKeys=[K(0, -10), K(20, 12, "easeInOutSine"), K(41, -10, "easeInOutSine")])],
      cam([C(0, [-1.2, 12.0, 17], [-1.0, 9.8, 0]), C(41, [1.6, 12.2, 16.5], [1.2, 10.4, 0], "easeInOutSine")], 46,
          shake=[{"f0": 6, "f1": 12, "ampDeg": [0.6, 0.6], "mode": "random"}, {"f0": 20, "f1": 26, "ampDeg": [0.6, 0.6], "mode": "random"}]),
      bumps=[(0, 5, -30), (1, 18, 26), (2, 30, 34)], focus=(0, 9, 0), extent=14),
 # 7 wedged in the ceiling, boxes come down
 shot("s7_ceiling", 36, [floating([(0, 1.6, 6.75, 0), (8, 1.8, 7.9, 0), (13, 1.8, 7.45, 0), (20, 1.8, 7.75, 0), (35, 1.8, 7.7, 0)], [(0, "surprised"), (8, "hollowShock")], 5),
                         josh(4.6, 0.8, -97, [("phoneDown", -20), ("lookUpHigh", -10)], [(0, "surprised"), (21, "scream")])],
      cam([C(0, [1.8, 4.5, 21], [2.0, 8.4, 0]), C(35, [1.8, 4.2, 20], [2.1, 8.2, 0], "easeInOutSine")], 45,
          shake=[{"f0": 8, "f1": 22, "ampDeg": [1.6, 1.6], "mode": "random", "decay": 0.8}]),
      [{"type": "fallingBoxes", "items": [{"pos": [4.6, 12.6, 0.9], "land": 5.55, "f": 3, "color": "#e8682c"}, {"pos": [-0.8, 11.5, 0.5], "land": 0.4, "f": 9, "color": "#2f6fd0"},
                                          {"pos": [3.0, 12.0, -1.0], "land": 0.4, "f": 12, "color": "#d8383e"}, {"pos": [-2.6, 10.0, -2.0], "land": 0.4, "f": 7, "color": "#e8a020"}]}],
      bumps=[(1, 8, 30), (2, 8, -36)], focus=(2, 5, 0), extent=18),
 # 8 the face
 shot("s8_face", 66, [floating([(0, 1.8, 7.7, 0), (65, 1.95, 7.6, 0)], [(0, "blank"), (24, "shut"), (28, "blank"), (44, "mouthSmall"), (58, "blank")], -8, blink=False)],
      cam([C(0, [1.8, 12.4, 11.5], [1.85, 13.1, 0]), C(65, [1.8, 12.5, 10], [1.9, 13.25, 0], "easeOutSine")], 32),
      [{"type": "puffs", "keys": [{"f": 0, "pos": [1.9, 1.6]}, {"f": 66, "pos": [1.9, 2.4]}], "f0": 45, "f1": 52, "rate": 1.4, "size": 0.55, "rise": -0.2, "life": 16, "opacity": 0.6, "y": 12.9, "spread": 0.3}],
      focus=(2, 12, 0), extent=10, setParams={"lamps": False}),
]

mode = "board" if "--board" in sys.argv else "final"
def tile(i, f, name):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name; return t
out = [tile(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.3, 0.9)] if mode == "board" else shots
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "balloon_roblox_audio.wav")): doc["audio"] = "balloon_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print(len(out), "shots,", sum(s["frames"] for s in out), "frames")
