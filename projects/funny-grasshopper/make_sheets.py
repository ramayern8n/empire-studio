"""Writes the grasshopper remix files. usage: python -I projects/funny-grasshopper/make_final.py --sheet
(--sheet: sheet_a.json and sheet_b.json, 8 review views each; the timed shots come after the sheets are approved)"""
import copy, json, os
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])          # his cap, hair and ES jacket; purple shorts
brian["outfit"]["legs"].update({"color": "#7b34b5", "length": 0.5, "stripe": "#ffffff"})
joshCap = copy.deepcopy(studio["josh"]); joshCap["hair"] = {"style": "backwardsCap", "color": "#432414", "hat": "#1d6e8c"}
mini = copy.deepcopy(studio["brian"]); mini["model"] = "mini"   # library/miniBrian: the approved child Brian
cast = {"mini": mini, "brian": brian, "josh": studio["josh"], "joshCap": joshCap, "nana": studio["nana"]}
KID = 1.4

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def C(f, pos, target): return {"f": f, "pos": pos, "target": target}
def F(*p): return [{"f": f, "v": v} for f, v in p]
def CL(*p): return [{"clip": c, "at": -30 if t == 0 else t} for c, t in p]
def kid(clip, face, **kw):
    return {"character": "mini", "pos": [0, 0], "scale": KID, "clips": CL((clip, 0)), "faces": F((0, face)), "blink": False, **kw}
def bug(keys, **kw): return {"type": "grasshopper", "bodyOf": 0, "keys": keys, **kw}
ON_SHIRT = {"f": 0, "on": "chest", "pos": [-0.42, -0.2, 0.02], "scale": 0.56, "yaw": 16}
ON_NOSE = {"f": 0, "on": "nose", "pos": [0.0, -0.16, 0.08], "scale": 0.46, "yaw": 58}
def parts(t0=1e9, **kw): return {"type": "garageParts", "t0": t0, **kw}
def shot(id, actors, camera, vfx, at=20, set="laundryGarage", setParams=None, focus=(0, 3, 0), extent=16):
    return {"id": id, "frames": 1, "startAt": at, "set": set, "setParams": setParams or {}, "look": "PATIO_DAY",
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off"}
def cam(pos, target, fov): return {"fov": fov, "keys": [C(0, pos, target)]}

sucking = {"type": "junkStorm", "mode": "suck", "mouthOf": 0, "t0": 0, "capFrom": [3.0, 5.1, 0.3], "capAt": 20}
wail = {"type": "junkStorm", "mode": "blast", "mouthOf": 0, "t0": 6}
A = [
 # 1 the hero bug, three-quarter view, standing on the floor in front of the toy car
 shot("a1_bug", [], cam([-2.6, 1.8, 7.0], [0, 0.55, 3.6], 28), [{"type": "grasshopper", "keys": [{"f": 0, "pos": [0, 0, 3.6], "yaw": -18}]}, parts()]),
 shot("a2_bug_side", [], cam([5.2, 1.25, 3.5], [0, 0.45, 3.45], 34), [{"type": "grasshopper", "keys": [{"f": 0, "pos": [0, 0, 3.6]}]}, parts()]),
 # 3 the clip's framing: on the shirt
 shot("a3_shirt", [kid("cryFists", "sad")], cam([-1.8, 3.1, 7.6], [-0.1, 2.4, 0], 34), [bug([ON_SHIRT]), parts()], extent=10),
 shot("a4_silent", [kid("cryFists", "silentCry", flushKeys=[K(0, 0.45)])], cam([0.7, 2.9, 7.4], [0, 2.7, 0], 29), [bug([ON_SHIRT]), parts()], extent=10),
 # 5 the breath: belly and cheeks out, everything flies in, Josh's cap too
 shot("a5_gulp", [kid("gulpArch", "gulp", puffKeys=[K(0, 0.55)], cheekKeys=[K(0, 0.5)]),
                  {"character": "josh", "pos": [3.1, 0.4], "yaw": -55, "clips": CL(("rest", 0)), "faces": F((0, "surprised")), "blink": False}],
      cam([-0.3, 4.0, 16], [0.8, 2.8, 0], 43), [bug([ON_SHIRT], grip=[K(0, 1)]), dict(sucking), parts()], at=30),
 # 6 the bug looks up at that mouth and holds on
 shot("a6_brace", [kid("gulpArch", "gulp", puffKeys=[K(0, 0.55)], cheekKeys=[K(0, 0.5)])], cam([-2.2, 2.6, 4.4], [-0.2, 2.05, 0.7], 30),
      [bug([ON_SHIRT], grip=[K(0, 1)], lookUp=[K(0, 38)], gape=[K(0, 0.7)]), parts()], at=44, extent=10),
 # 7 on the nose
 shot("a7_nose", [kid("rest", "crossEyed")], cam([0.4, 3.1, 7.2], [0, 2.85, 0], 27), [bug([ON_NOSE]), parts()], extent=10, setParams={"wrecked": True}),
 # 8 the wail
 shot("a8_wail", [kid("wailOut", "cryOpen", flushKeys=[K(0, 0.6)])], cam([2.0, 3.0, 11.5], [0, 2.3, 0], 40),
      [bug([ON_SHIRT], grip=[K(0, 1)], cling=[K(0, 1)], lids=[K(0, 0.6)]), dict(wail), parts(8)], at=17),
]
nana = {"character": "nana", "pos": [-4.6, 5.6], "yaw": 25, "clips": CL(("windLean", 0)), "faces": F((0, "surprised")), "blink": False}
B = [
 shot("b1_garage", [kid("cryFists", "sad")], cam([0, 6.0, 25], [0.4, 4.2, -2], 40), [bug([ON_SHIRT]), parts()]),
 shot("b2_high", [], cam([-12, 11, 18], [1.5, 2.5, -3], 46), [parts()]),
 shot("b3_machines", [], cam([1.5, 5.2, 7.5], [-0.1, 3.6, -4.2], 38), [parts()]),
 shot("b4_car", [], cam([0.2, 3.4, 5.2], [-4.4, 1.0, -2.2], 34), [parts()]),
 shot("b5_wall", [], cam([-3.0, 7.0, 10], [-5.0, 6.4, -5], 46), [parts()]),
 shot("b6_door_blown", [kid("wailOut", "cryOpen", flushKeys=[K(0, 0.6)])], cam([-7, 6.5, 20], [2.6, 3.6, -3], 44),
      [bug([ON_SHIRT], cling=[K(0, 1)]), dict(wail), parts(8)], at=21),
 shot("b7_wrecked", [kid("rest", "hollowShock")], cam([0, 6.0, 24], [1.2, 3.6, -2], 42), [bug([ON_SHIRT])], setParams={"wrecked": True}),
 shot("b8_street", [nana], cam([-5.5, 6.5, 27], [-0.6, 5.6, -6], 46), [], at=16, set="garageStreet", setParams={"t0": 0}, focus=(0, 3, -4), extent=28),
]
for name, tiles in (("sheet_a", A), ("sheet_b", B)):
    json.dump({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": tiles, "cast": cast}, "captions": []}, open(os.path.join(D, name + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print("sheets written")
