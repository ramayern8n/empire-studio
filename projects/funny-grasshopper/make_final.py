"""Writes final.json (the Roblox part, 720x1280) or board.json (two frames per shot) for the grasshopper remix.
usage: python -I projects/funny-grasshopper/make_final.py [--board]
Shot starts (frames at 30 fps): s1 0, s2 48, s3 114, s4 180, s5 204, s6 228, s7 264, s8 312, s9 342, end 396."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
mini = copy.deepcopy(studio["brian"]); mini["model"] = "mini"          # library/miniBrian: the approved child Brian
joshCap = copy.deepcopy(studio["josh"]); joshCap["hair"] = {"style": "backwardsCap", "color": "#432414", "hat": "#1d6e8c"}
cast = {"mini": mini, "josh": studio["josh"], "joshCap": joshCap, "nana": studio["nana"]}
KID = 1.4

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def cam(keys, fov, **kw): return {"fov": fov, "keys": keys, **kw}
def F(*p): return [{"f": f, "v": v} for f, v in p]
def CL(*p): return [{"clip": c, "at": -30 if t == 0 else t} for c, t in p]
def kid(clips, faces, **kw):
    return {"character": "mini", "pos": [0, 0], "scale": KID, "clips": CL(*clips), "faces": F(*faces), "blink": False, **kw}
def josh(who, x, z, yaw, clips, faces, y=-1.2, **kw):
    return {"character": who, "pos": [x, z], "y": y, "yaw": yaw, "clips": CL(*clips), "faces": F(*faces), "contactShadow": 0, **kw}
def bug(keys, **kw): return {"type": "grasshopper", "bodyOf": 0, "keys": keys, **kw}
def onShirt(f=0, **kw): return {"f": f, "on": "chest", "pos": [-0.42, -0.2, 0.02], "scale": 0.56, "yaw": 16, **kw}
def onNose(f, **kw): return {"f": f, "on": "nose", "pos": [0.0, -0.16, 0.08], "scale": 0.46, "yaw": 58, **kw}
def parts(t0=1e9, **kw): return {"type": "garageParts", "t0": t0, **kw}
def shk(f0, f1, a, decay=None): return {"f0": f0, "f1": f1, "ampDeg": [a, a], "mode": "random", **({"decay": decay} if decay else {})}
def wailFaces(n, step=3): return [(i, "cryOpen" if (i // step) % 2 == 0 else "silentCry") for i in range(0, n, step)]
def shot(id, frames, actors, camera, vfx, set="laundryGarage", setParams=None, focus=(0, 3, 0), extent=14, **kw):
    s = {"id": id, "frames": frames, "set": set, "setParams": setParams or {}, "look": "PATIO_DAY",
         "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off"}
    s.update(kw); return s

suck = lambda t0, **kw: {"type": "junkStorm", "mode": "suck", "mouthOf": 0, "t0": t0, **kw}
wail = lambda t0: {"type": "junkStorm", "mode": "blast", "mouthOf": 0, "t0": t0}
PUFF = {"puffKeys": [K(0, 0.62)], "cheekKeys": [K(0, 0.55)]}

shots = [
 # 1 the clip's own framing: the insect on the shirt, then up to the face
 shot("s1_bug", 48, [kid([("cryFists", 0)], [(0, "sad"), (26, "welling")])],
      cam([C(0, [-1.8, 2.9, 7.0], [-0.2, 2.15, 0.2]), C(16, [-1.8, 2.9, 7.0], [-0.2, 2.2, 0.2]), C(47, [-1.3, 3.2, 8.2], [-0.05, 2.45, 0], "easeInOutSine")], 30),
      [bug([onShirt()], walk=[K(0, 1), K(14, 1), K(18, 0)], chirp=[[20, 30]], lookUp=[K(0, 4), K(28, 4), K(36, 26)]), parts()]),
 # 2 the cry with no sound; Josh leans in: "Breathe, dude!"
 shot("s2_silent", 66, [kid([("cryFists", 0)], [(0, "silentCry")], flushKeys=[K(0, 0.15), K(60, 0.75)]),
                        josh("joshCap", 4.6, -0.2, -34, [("windLean", 300)], [(0, "surprised")], talk=[[21, 48], [59, 66]],
                             path=[{"f": 0, "pos": [4.6, -0.2], "y": -1.2}, {"f": 12, "pos": [4.6, -0.2], "y": -1.2}, {"f": 22, "pos": [1.85, -0.2], "y": -1.2}])],
      cam([C(0, [0.4, 2.8, 7.2], [0, 2.65, 0]), C(14, [0.35, 2.8, 6.7], [0, 2.7, 0]), C(24, [1.0, 3.3, 12.4], [0.95, 2.9, 0], "easeOutCubic"), C(65, [1.0, 3.3, 11.8], [0.95, 2.9, 0])], 31),
      [bug([onShirt()], lookUp=[K(0, 30)]), parts()]),
 # 3 he does breathe: everything comes to the mouth
 shot("s3_suck", 66, [kid([("gulpArch", 1)], [(0, "cryOpen"), (6, "gulp")], puffKeys=[K(0, 0), K(8, 0.08), K(58, 0.8, "easeInSine")], cheekKeys=[K(0, 0), K(20, 0.3), K(58, 0.75)], flushKeys=[K(0, 0.7), K(20, 0.2)]),
                      josh("joshCap", 2.7, -0.3, -50, [("windLean", 8)], [(0, "surprised"), (30, "scream")], y=0, path=[{"f": 0, "pos": [2.7, -0.3], "y": 0}, {"f": 24, "pos": [2.7, -0.3], "y": 0}, {"f": 24.01, "pos": [2.7, -0.3], "y": -300}]),
                      josh("josh", 2.7, -0.3, -50, [("windLean", 8)], [(0, "scream")], y=-300, path=[{"f": 0, "pos": [2.7, -0.3], "y": -300}, {"f": 24, "pos": [2.7, -0.3], "y": -300}, {"f": 24.01, "pos": [2.7, -0.3], "y": 0}, {"f": 65, "pos": [2.2, -0.1], "y": 0}])],
      cam([C(0, [-0.4, 3.6, 13], [0.6, 2.6, 0]), C(65, [-0.3, 4.2, 16.5], [0.7, 2.9, 0], "easeInOutSine")], 42, shake=[shk(6, 40, 0.25), shk(40, 65, 0.6)]),
      [bug([onShirt()], grip=[K(0, 0), K(12, 1)], lookUp=[K(0, 30)], lids=[K(0, 0)]), suck(4, capFrom=[2.55, 5.25, -0.1], capAt=24), parts(rattle=[[10, 0.35], [36, 1]])], focus=(1, 3, 0), extent=18),
 # 4 one second of silence: the insect looks up at that mouth and holds on
 shot("s4_brace", 24, [kid([("gulpArch", -40)], [(0, "gulp")], **PUFF)],
      cam([C(0, [-2.2, 2.6, 4.5], [-0.2, 2.05, 0.7]), C(23, [-1.9, 2.55, 3.9], [-0.25, 2.05, 0.75])], 30),
      [bug([onShirt()], grip=[K(0, 1)], lookUp=[K(0, 36)], gape=[K(0, 0), K(8, 0.8)], lids=[K(0, 0)], feelers=[K(0, 0.1)], blink=False), parts()]),
 # 5 the wail, right in the lens
 shot("s5_wail", 24, [kid([("wailOut", -30)], wailFaces(24), flushKeys=[K(0, 0.7)], puffKeys=[K(0, 0.6), K(10, 0.0, "easeOutCubic")], cheekKeys=[K(0, 0.5), K(8, 0)])],
      cam([C(0, [0.3, 2.7, 7.0], [0, 2.5, 0]), C(23, [0.3, 2.6, 9.0], [0, 2.45, 0], "easeOutCubic")], 36, shake=[shk(0, 23, 1.6)]),
      [bug([onShirt()], grip=[K(0, 1)], cling=[K(0, 0), K(5, 1)], lids=[K(0, 0.55)], blink=False), wail(1), parts(4)]),
 # 6 the garage gives up; Josh goes with it
 shot("s6_garage", 36, [kid([("wailOut", -30)], wailFaces(60), flushKeys=[K(0, 0.6)]),
                        josh("josh", 2.2, -0.1, -50, [("windLean", -30)], [(0, "scream")], y=0,
                             path=[{"f": 0, "pos": [2.2, -0.1], "y": 0}, {"f": 24, "pos": [2.2, -0.1], "y": 0}, {"f": 59, "pos": [6.5, 1.5], "y": 4.5}], pitchKeys=[K(0, 0), K(24, 0), K(59, -200)])],
      cam([C(0, [-4.5, 5.2, 16], [1.6, 3.2, -2]), C(59, [-5.5, 5.8, 19], [2.0, 3.6, -2], "easeOutSine")], 46, shake=[shk(0, 59, 0.9)]),
      [bug([onShirt()], grip=[K(0, 1)], cling=[K(0, 1)], lids=[K(0, 0.55)], blink=False), wail(-22), parts(-18)], focus=(1, 3, -1), extent=20, startAt=22),
 # 7 the whole street
 shot("s7_street", 48, [{"character": "nana", "pos": [-3.9, 5.6], "yaw": 25, "clips": CL(("rest", 0), ("windLean", 8)), "faces": F((0, "neutralTalk"), (8, "surprised"), (28, "scream")), "blink": False}],
      cam([C(0, [-4.6, 6.0, 25], [-0.5, 4.6, -6]), C(47, [-5.8, 7.6, 31], [-0.6, 6.0, -6], "easeOutSine")], 50, shake=[shk(6, 40, 0.9, 0.9)]),
      [], set="garageStreet", setParams={"t0": 6}, focus=(0, 3, -4), extent=28),
 # 8 quiet again. it is still there
 shot("s8_still", 30, [kid([("rest", 0), ("lookDownShirt", -30)], [(0, "shut"), (8, "blank"), (17, "hollowShock")])],
      cam([C(0, [-1.7, 3.0, 7.4], [-0.15, 2.25, 0]), C(29, [-1.6, 2.9, 6.8], [-0.15, 2.2, 0])], 32),
      [bug([onShirt()], lookUp=[K(0, 10), K(10, 32)], chirp=[[13, 24]], lids=[K(0, 0.1)])], setParams={"wrecked": True}),
 # 9 onto the nose, and here comes another breath
 shot("s9_nose", 54, [kid([("rest", 0)], [(0, "hollowShock"), (16, "crossEyed"), (38, "crossGulp")], cheekKeys=[K(0, 0), K(38, 0), K(53, 0.5)], puffKeys=[K(0, 0), K(40, 0), K(53, 0.28)])],
      cam([C(0, [0.4, 2.7, 8.4], [0, 2.45, 0]), C(18, [0.4, 3.0, 7.0], [0, 2.75, 0], "easeOutSine"), C(53, [0.35, 3.0, 6.3], [0, 2.8, 0])], 27),
      [bug([onShirt(), onShirt(5), onNose(15, arc=0.9, ease="easeInOutSine")], lookUp=[K(0, 20), K(15, 0)], chirp=[[22, 30]], lids=[K(0, 0.05)])], setParams={"wrecked": True}),
]

mode = "board" if "--board" in sys.argv else "final"
def tile(s, u):
    t = copy.deepcopy(s); t["startAt"] = s.get("startAt", 0) + int(round(u * (s["frames"] - 1))); t["frames"] = 1; t["id"] = f'{s["id"]}_{int(u * 100)}'; return t
out = [tile(s, u) for s in shots for u in (0.3, 0.9)] if mode == "board" else shots
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "grasshopper_roblox_audio.wav")): doc["audio"] = "grasshopper_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print(len(out), "shots,", sum(s["frames"] for s in out), "frames")
