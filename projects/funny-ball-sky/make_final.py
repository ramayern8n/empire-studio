"""funny-ball-sky generator: review sheets (--sheet), look board (--board) or the timed Roblox part (--final).
usage: python -I projects/funny-ball-sky/make_final.py --final"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])          # his cap, hair and ES jacket; purple shorts
brian["outfit"]["legs"].update({"color": "#521179", "length": 0.5, "stripe": "#ffffff"})
cast = {"brian": brian, "nana": copy.deepcopy(studio["nana"])}

H, HOLE = 10.6, {"x": 0.5, "z": 0.0, "half": 1.6}
LAMP = [0.5, 7.9, 0.0]

def F(*p): return [{"f": f, "v": v} for f, v in p]
def cam(pos, target, fov): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def brianAt(x, z, yaw, clips, face, **kw):
    """clips: [(name, at)]"""
    return {"character": "brian", "pos": [x, z], "yaw": yaw, "clips": [{"clip": c, "at": a} for c, a in clips], "faces": F((0, face)), "blink": False, **kw}
def nanaOn(clips, face, **kw):
    """Nana riding the armchair's seat"""
    return {"character": "nana", "pos": [40, 40], "yaw": 0, "contactShadow": 0, "clips": [{"clip": c, "at": a} for c, a in clips], "faces": F((0, face)), "blink": False,
            "attach": {"to": "seat", "offset": [0, -1.9, 0.0], "keys": [{"f": 0, "pos": [0, 0, 0]}]}, **kw}
def lamp(hitAt=1e9, **kw): return {"type": "bowlLamp", "pos": LAMP, "ceil": H, "hitAt": hitAt, **kw}
def ball(keys, **kw): return {"type": "soccerBall", "keys": keys, **kw}
def K(f, pos, **kw): return {"f": f, "pos": pos, **kw}
def chairAt(keys): return {"type": "armchair", "keys": keys}
def cup(actor, **kw): return {"type": "teacup", "handOf": actor, "hands": "R", **kw}
def burst(t0): return {"type": "ceilingBurst", "pos": [HOLE["x"], HOLE["z"]], "y": H, "half": HOLE["half"], "t0": t0, "tile": "#cbb795", "sky": "#8cc4f2"}
def shot(id, set_, actors, camera, vfx, focus=(0, 3, 0), extent=15, look="HALL_DAY", startAt=0, params=None):
    s = {"id": id, "frames": 1, "startAt": startAt, "set": set_, "look": look, "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off"}
    if params: s["setParams"] = params
    return s

CLIP = cam([0, 3.5, 17.5], [0, 2.9, 0], 40)     # the framing of the real clip
HOLED = {"hole": True}

sheet = [
 # ---- sheet 1: the hall, the ball, the lamp, the kicks
 shot("v01_clip", "hall", [brianAt(1.5, 0, -56, [("keepUps", -6)], "determined")], CLIP,
      [lamp(), ball([K(0, [0.2, 1.2, 0.4])], contacts=[{"f": 0, "foot": "R"}], footOf=0)]),
 shot("v02_wide", "hall", [brianAt(1.5, 0, -40, [("rest", -10)], "cocky")], cam([9, 6.5, 22], [-1.5, 4.0, -4], 46), [lamp()]),
 shot("v03_lamp_bursts", "hall", [brianAt(1.5, 0, -52, [("coverHead", -10)], "grittedAngry")], CLIP,
      [lamp(hitAt=-7), ball([K(0, [-1.6, 6.4, 0.4])])]),
 shot("v04_volley", "hall", [brianAt(1.5, 0, -74, [("skyVolley", -20)], "grittedAngry")], cam([-3.6, 2.4, 11.5], [0.2, 3.2, 0], 44),
      [lamp(hitAt=-300, cables=True), ball([K(0, [-0.4, 2.0, 0.3])], contacts=[{"f": 0, "foot": "R"}], footOf=0),
       {"type": "shockRing", "pos": [-0.6, 2.2, 0.2], "t0": -3, "radius": 3.4}]),
 shot("v05_ceiling", "hall", [brianAt(1.5, 0, -62, [("skyVolley", -34)], "smug")], cam([-2.0, 2.0, 16], [0.4, 6.6, 0], 52),
      [lamp(hitAt=-300, cables=False), burst(-9), ball([K(0, [0.55, 9.6, 0.0]), K(10, [0.55, 20, 0])]),
       {"type": "splinters", "pos": [0.5, 10.3, 0], "spread": [3, 0.2, 3], "n": 44, "f0": -9, "up": 0.04, "out": 0.11, "colors": ["#dccaa8", "#cbb795", "#8a5a34", "#e8dcc0"]}], params=HOLED, startAt=0),
 shot("v06_from_above", "hall", [brianAt(0.6, 0.2, 0, [("proudUp", -10)], "smug")], cam([0.55, 17.6, 1.35], [0.55, 4.0, 0.0], 50),
      [lamp(hitAt=-300, cables=False), burst(-500)], focus=(0, 3, 0), params=HOLED),
 shot("v07_upstairs", "upstairs", [nanaOn([("chairSip", -24)], "dotSmile")], cam([-2.4, 9.6, 16.5], [0.3, 3.1, 0], 42),
      [chairAt([K(0, [0, 0, -1.8])]), cup(0), ball([K(-6, [0, -0.6, 0.6]), K(0, [0, 2.6, 0.6]), K(6, [0, 6.0, 0.6])]),
       {"type": "splinters", "pos": [0, 0.15, 0.6], "spread": [2.0, 0.2, 2.0], "n": 22, "f0": -5, "up": 0.34, "out": 0.13}],
      params={"floorHole": True}, focus=(0, 2, -1), extent=13),
 shot("v08_roof", "rooftop", [], cam([5, 10, 34], [0.6, 16.5, -3], 46),
      [ball([K(-8, [0, 14.6, -2.6]), K(0, [1.4, 20.0, -1], scale=2.0), K(8, [2.8, 28.0, -1])]),
       {"type": "splinters", "pos": [0, 14.4, -1.6], "spread": [2.2, 0.6, 1.6], "n": 54, "f0": -6, "up": 0.5, "out": 0.24, "colors": ["#8a4a52", "#6a3640", "#a85a62", "#8a5a34"]},
       {"type": "birds", "pos": [3.6, 22.5, 0], "hitAt": 30, "n": 6}],
      params={"hole": True}, look="BACKYARD_DAY", focus=(0, 6, -4), extent=28),
 # ---- sheet 2: Nana, the chair, the sky, the faces
 shot("v09_nana", "upstairs", [nanaOn([("chairTea", -10)], "dotSmile")], cam([3.6, 4.6, 9.8], [0, 3.0, -1.4], 40),
      [chairAt([K(0, [0, 0, -1.8])]), cup(0)], focus=(0, 2, -1), extent=10),
 shot("v10_nana_drops", "hall", [brianAt(2.9, 0.6, -62, [("watchUp", -10)], "surprised"), nanaOn([("chairSip", -24)], "eyesClosedTalk")],
      cam([-0.5, 4.2, 21], [0, 4.6, 0], 44), [burst(-500), chairAt([K(0, [-1.8, 4.2, 0], rot=[0, 24, -7])]), cup(1)], params=HOLED),
 shot("v11_ball_in_lap", "hall", [brianAt(2.9, 0.6, -40, [("frozen", -10)], "hollowShock"), nanaOn([("chairBall", -10)], "angryFrown")],
      cam([0.3, 4.4, 17.5], [0.3, 3.2, 0], 42),
      [burst(-500), chairAt([K(0, [-1.6, 0, 0], rot=[0, 18, 0])]), cup(1), ball([K(0, [0, 0, 0])], handOf=1, hands="L", holdFrom=0, holdOffset=[0.0, 0.36, 0.16]),
       {"type": "splinters", "pos": [-0.6, 0.6, 0.4], "spread": [4, 0.3, 2.4], "n": 34, "f0": -90, "up": 0.08, "out": 0.09, "colors": ["#cbb795", "#9c6a3e", "#e8dcc0"]}], params=HOLED),
 shot("v12_close", "hall", [brianAt(1.05, 1.2, -8, [("frozen", -10)], "hollowShock", look=[0, 0]), nanaOn([("chairBall", -10)], "angryFrown")],
      cam([0.3, 4.8, 13.0], [0.3, 3.9, 1.0], 33),
      [burst(-500), chairAt([K(0, [-1.3, 0, -0.4], rot=[0, 26, 0])]), cup(1), ball([K(0, [0, 0, 0])], handOf=1, hands="L", holdFrom=0, holdOffset=[0.0, 0.36, 0.16])], params=HOLED),
 shot("v13_shard", "hall", [brianAt(1.5, 0, -30, [("fedUp", -10)], "grittedAngry")], cam([-0.4, 4.6, 9.6], [1.2, 3.9, 0], 40),
      [lamp(hitAt=-300), {"type": "headShard", "headOf": 0}, ball([K(0, [-0.6, 1.5, 0.9])])]),
 shot("v14_objects", "hall", [], cam([0.2, 7.3, 8.6], [0.2, 7.5, 0], 34), [lamp(), ball([K(0, [-0.75, 6.2, 0.9])], radius=0.46)]),
 shot("v15_sky", "rooftop", [], cam([2, 17, 40], [2, 34, -10], 44),
      [{"type": "birds", "pos": [-2.5, 30, -6], "hitAt": -9, "n": 7, "size": 1.3}, {"type": "punchCloud", "pos": [5, 39, -12], "radius": 5, "hitAt": -14},
       ball([K(-10, [2, 26, -8]), K(0, [5.0, 39, -12]), K(10, [8, 50, -14])])], look="BACKYARD_DAY", focus=(0, 6, -4), extent=28),
 shot("v16_house", "rooftop", [], cam([-6, 12, 42], [0, 9, -6], 48), [], look="BACKYARD_DAY", focus=(0, 6, -4), extent=28),
]

# ------------------------------------------------------------------ timed shots (30 fps, 462 frames = 15.4 s)
def C(f, pos, target, ease="easeInOutSine"): return {"f": f, "pos": pos, "target": target, "ease": ease}
def cams(fov, keys, *shake): return {"fov": fov, "keys": keys, **({"shake": [{"f0": a, "f1": b, "ampDeg": [c, c], "mode": "random", "decay": 0.85} for a, b, c in shake]} if shake else {})}
def acts(x, z, yaw, clips, faces, **kw):
    return {"character": "brian", "pos": [x, z], "yaw": yaw, "clips": [{"clip": c, "at": a} for c, a in clips], "faces": F(*faces), "blink": False, **kw}
def nana(clips, faces):
    n = nanaOn(clips, "dotSmile"); n["faces"] = F(*faces); return n
def splinters(pos, spread, n, f0, up, out, colors=None):
    return {"type": "splinters", "pos": pos, "spread": spread, "n": n, "f0": f0, "up": up, "out": out, **({"colors": colors} if colors else {})}
def upburst(t0): return {"type": "ceilingBurst", "pos": [0, 0.4], "y": 9, "half": 1.25, "t0": t0, "tile": "#e8ddc4", "sky": "#8cc4f2"}
def shard(**kw): return {"type": "headShard", "headOf": 0, **kw}
def gone(**kw): return lamp(hitAt=-300, **kw)

def parts(id, frames, set_, actors, camera, vfx, cuts=((0, None),), focus=(0, 3, 0), extent=15, look="HALL_DAY"):
    """one shot, cut into segments where the set itself changes (a hole opens): same camera, same clock"""
    out = []
    for i, (start, params) in enumerate(cuts):
        end = cuts[i + 1][0] if i + 1 < len(cuts) else frames
        q = shot(f"{id}_{i}" if len(cuts) > 1 else id, set_, actors, camera, vfx, focus, extent, look, start, params)
        q["frames"] = end - start; out.append(q)
    return out

FOOT = [0.5, 1.35, 0.75]
CHIPS = ["#dccaa8", "#cbb795", "#8a5a34", "#e8dcc0"]
timed = [
 # 1 the real clip's framing: keepy-ups, the kick, the lamp
 parts("a1_keepups", 90, "hall",
   [acts(1.5, 0, -56, [("keepUps", 0), ("skyKick", 34), ("coverHead", 58)], [(0, "determined"), (30, "cocky"), (48, "surprised"), (60, "grittedAngry")])],
   cams(40, [C(0, [0, 3.5, 17.5], [0, 2.9, 0]), C(44, [0, 3.5, 17.2], [0, 3.0, 0]), C(56, [0, 3.5, 17.6], [0, 4.0, 0]), C(90, [0, 3.5, 16.8], [0, 3.6, 0])], (56, 70, 0.8)),
   [lamp(hitAt=56), ball([K(0, [0.4, 3.0, 0.7]), K(6, FOOT, ease="easeInQuad"), K(18, FOOT, arc=1.5), K(30, FOOT, arc=1.5), K(44, FOOT, arc=1.7),
                          K(56, [0.45, 6.9, 0.2], ease="easeOutQuad"), K(68, [-1.3, 8.0, 0.7], arc=0.4), K(90, [-1.7, 1.6, 1.2], ease="easeInQuad")],
                         contacts=[{"f": 6, "foot": "R"}, {"f": 18, "foot": "L"}, {"f": 30, "foot": "R"}, {"f": 44, "foot": "R"}], footOf=0)]),
 # 2 a shard stays on his cap, the ball comes bouncing back
 parts("a2_shard", 48, "hall",
   [acts(1.5, 0, -30, [("fedUp", -10)], [(0, "blank"), (14, "grittedAngry")])],
   cams(40, [C(0, [-0.4, 4.6, 9.6], [1.2, 3.9, 0]), C(48, [-0.2, 4.55, 8.5], [1.3, 4.0, 0])]),
   [gone(cables=True), shard(), ball([K(0, [-0.6, 4.4, 0.9]), K(12, [-0.6, 0.46, 0.9], ease="easeInQuad"), K(24, [-0.6, 2.6, 0.9], ease="easeOutQuad"),
                                     K(36, [-0.6, 0.46, 0.9], ease="easeInQuad"), K(48, [-0.6, 2.0, 0.9], ease="easeOutQuad")])]),
 # 3 the volley, with everything he has
 parts("a3_volley", 54, "hall",
   [acts(1.5, 0, -74, [("skyVolley", 4)], [(0, "determined"), (12, "grittedAngry"), (38, "smug")])],
   cams(46, [C(0, [-3.6, 2.4, 11.5], [0.2, 3.3, 0]), C(24, [-3.4, 2.3, 11.0], [0.1, 3.2, 0]), C(38, [-3.0, 2.0, 14.5], [0.3, 7.2, 0]), C(54, [-2.8, 2.0, 15.2], [0.4, 7.7, 0])], (24, 30, 1.6), (34, 48, 1.1)),
   [gone(cables=False), shard(), burst(-500), {"type": "shockRing", "pos": [-0.6, 2.2, 0.2], "t0": 24, "radius": 3.4},
    ball([K(0, [-0.7, 1.7, 0.6]), K(10, [-0.6, 0.46, 0.6], ease="easeInQuad"), K(24, [-0.4, 2.0, 0.3], ease="easeOutQuad"), K(29, [-0.3, 5.6, 0.2]), K(34, [0.4, 10.4, 0.0]), K(38, [0.5, 13.5, 0.0]), K(54, [0.6, 34, 0.0])],
         contacts=[{"f": 24, "foot": "R"}], footOf=0),
    splinters([-0.4, 0.15, 0.6], [1.6, 0.1, 1.6], 30, 24, 0.3, 0.15, ["#8a827c", "#6a6260", "#a89c92"]),
    splinters([0.5, 10.3, 0.0], [3.0, 0.2, 3.0], 46, 34, 0.04, 0.12, CHIPS)],
   cuts=((0, {"hole": False}), (34, {"hole": True}))),
 # 4 upstairs, the neighbour's tea
 parts("a4_tea", 54, "upstairs",
   [nana([("chairSip", -4)], [(0, "eyesClosedTalk"), (10, "dotSmile"), (23, "surprised"), (44, "angryFrown")])],
   cams(42, [C(0, [-2.4, 9.2, 16.8], [0.3, 3.1, 0]), C(21, [-2.3, 9.1, 16.4], [0.3, 3.1, 0]), C(34, [-2.4, 7.6, 17.0], [0.2, 4.6, 0]), C(54, [-2.4, 7.6, 17.0], [0.2, 4.4, 0])], (22, 34, 1.8)),
   [chairAt([K(0, [0, 0, -1.8]), K(21, [0, 0, -1.8]), K(26, [0, 0.55, -1.8], ease="easeOutQuad"), K(32, [0, 0, -1.8], ease="easeInQuad")]), cup(0, spillAt=23), upburst(-500), splinters([0, 8.7, 0.4], [2.0, 0.2, 2.0], 26, 32, 0.03, 0.1, CHIPS),
    ball([K(0, [0, -6, 0.6]), K(18, [0, -3, 0.6]), K(22, [0, 0.3, 0.6]), K(27, [0, 3.8, 0.6]), K(32, [0, 9.2, 0.6]), K(42, [0, 24, 0.6])]),
    splinters([0, 0.15, 0.6], [2.0, 0.2, 2.0], 22, 22, 0.34, 0.14)],
   cuts=((0, {"floorHole": False}), (22, {"floorHole": True}), (32, {"floorHole": True, "ceilingHole": True})), focus=(0, 2, -1), extent=13),
 # 5 out of the house, through the birds and the cloud
 parts("a5_sky", 60, "rooftop", [],
   cams(46, [C(0, [5, 10, 34], [0.6, 15.5, -3]), C(8, [5, 10.2, 34.5], [1.0, 18.0, -3]), C(30, [4, 12, 40], [3.0, 31.0, -9]), C(48, [3, 14, 42], [4.4, 40.0, -15]), C(60, [3, 14, 42], [4.6, 42.0, -16])], (0, 8, 0.9), (30, 36, 0.7)),
   [ball([K(0, [0, 14.2, -2.4], scale=1.8), K(16, [1.8, 23, -2], scale=1.9), K(30, [3.2, 33, -9], scale=2.0), K(46, [4.4, 42, -16], scale=1.4), K(54, [4.9, 45.5, -18], scale=0.3), K(60, [5.0, 46, -18], scale=0.1)], twinkle=50),
    splinters([0, 14.4, -1.6], [2.2, 0.6, 1.6], 60, 0, 0.5, 0.24, ["#8a4a52", "#6a3640", "#a85a62", "#8a5a34"]),
    {"type": "birds", "pos": [1.8, 23.2, -2], "hitAt": 16, "n": 7, "size": 1.2},
    {"type": "punchCloud", "pos": [3.2, 33, -11], "radius": 4.2, "hitAt": 30}],
   cuts=((0, {"hole": True}),), focus=(0, 6, -4), extent=28, look="BACKYARD_DAY"),
 # 6 silence: he looks up through the hole and grins
 parts("a6_smug", 48, "hall",
   [acts(0.6, 0.2, 0, [("proudUp", -10)], [(0, "surprised"), (20, "smug")])],
   cams(50, [C(0, [0.55, 17.6, 1.35], [0.55, 4.0, 0.0]), C(48, [0.55, 15.8, 1.25], [0.58, 4.0, 0.0])]),
   [gone(cables=False), burst(-500), shard()], cuts=((0, {"hole": True}),)),
 # 7 ...and the floor above gives way
 parts("a7_drop", 48, "hall",
   [acts(2.55, 0.6, -62, [("watchUp", -10), ("frozen", 30)], [(0, "smug"), (5, "surprised"), (28, "hollowShock")]),
    nana([("chairSip", -24), ("chairBall", 28)], [(0, "eyesClosedTalk"), (30, "angryFrown")])],
   cams(43, [C(0, [-0.4, 4.2, 20.5], [0.0, 6.0, 0]), C(10, [-0.4, 4.2, 20.5], [0.0, 6.0, 0]), C(23, [0.1, 4.4, 18.0], [0.2, 3.4, 0]), C(48, [0.3, 4.4, 17.5], [0.3, 3.2, 0])], (22, 34, 2.0)),
   [gone(cables=False), burst(-500), shard(),
    chairAt([K(0, [0.4, 16, 0], rot=[0, 24, -7]), K(8, [0.3, 11.2, 0], rot=[0, 24, -7]), K(22, [-1.6, 0, 0], ease="easeInQuad", rot=[0, 20, 0]), K(26, [-1.6, 0.45, 0], ease="easeOutQuad", rot=[0, 18, 0]), K(30, [-1.6, 0, 0], ease="easeInQuad", rot=[0, 18, 0])]),
    cup(1),
    ball([K(0, [0.5, 40, 0.5]), K(26, [-0.2, 13, 0.7]), K(36, [-0.8, 2.7, 1.1], ease="easeInQuad")], handOf=1, hands="L", holdFrom=36, holdOffset=[0.0, 0.36, 0.16]),
    splinters([-1.2, 0.3, 0.4], [3.4, 0.2, 2.4], 36, 22, 0.2, 0.13, ["#cbb795", "#9c6a3e", "#e8dcc0"]),
    splinters([0.4, 10.4, 0.0], [2.6, 0.3, 2.6], 14, 4, 0.02, 0.05, CHIPS)], cuts=((0, {"hole": True}),)),
 # 8 the face
 parts("a8_face", 60, "hall",
   [acts(1.05, 1.2, -8, [("frozen", -10)], [(0, "dotSmile"), (10, "blank"), (20, "hollowShock"), (36, "shut"), (39, "hollowShock")], look=[0, 0]),
    nana([("chairBall", -20)], [(0, "angryFrown")])],
   cams(33, [C(0, [0.3, 4.8, 13.0], [0.3, 3.9, 1.0]), C(60, [0.42, 4.85, 12.0], [0.42, 4.05, 1.05])]),
   [gone(cables=False), burst(-500), shard(drop=44),
    chairAt([K(0, [-1.3, 0, -0.4], rot=[0, 26, 0])]), cup(1), ball([K(0, [0, 0, 0])], handOf=1, hands="L", holdFrom=0, holdOffset=[0.0, 0.36, 0.16]),
    splinters([-0.6, 0.6, 0.4], [4, 0.3, 2.4], 34, -90, 0.08, 0.09, ["#cbb795", "#9c6a3e", "#e8dcc0"])], cuts=((0, {"hole": True}),)),
]
for group in timed:
    for q in group:
        hole = (q.get("setParams") or {})
        if not (hole.get("hole") or hole.get("ceilingHole")):
            q["vfx"] = [v for v in q["vfx"] if v["type"] != "ceilingBurst"]
flat_timed = [q for group in timed for q in group]

# frames shown on the look board, per shot
BOARD = [[6, 44, 56, 72], [4, 36], [12, 24, 36, 50], [8, 25, 40], [4, 20, 33, 52], [6, 36], [14, 24, 44], [4, 30, 52]]

def tile(group, f):
    q = [s for s in group if s["startAt"] <= f][-1]
    q = copy.deepcopy(q); q["frames"] = 1; q["startAt"] = f; q["id"] = f'{q["id"]}_{f}'; return q

mode = "final" if "--final" in sys.argv else "board" if "--board" in sys.argv else "sheet"
if "--check" in sys.argv:   # --board --check 2:36,4:8 = only these (shot number, frame)
    pick = [tuple(map(int, x.split(":"))) for x in sys.argv[sys.argv.index("--check") + 1].split(",")]
    BOARD = [[f for s, f in pick if s == i + 1] for i in range(len(timed))]
out = sheet if mode == "sheet" else [tile(g, f) for g, fs in zip(timed, BOARD) for f in fs] if mode == "board" else flat_timed
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "ballsky_roblox_audio.wav")): doc["audio"] = "ballsky_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print(len(out), "shots,", sum(q["frames"] for q in out), "frames ->", mode + ".json")
