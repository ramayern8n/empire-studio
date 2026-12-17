"""Writes the shot files of the "ooooo" abduction remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-ooo-abduction/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json.  --board: two frames per shot -> board.json."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

# Brian keeps his own look (the user refused the beard). Josh is the interviewer in white.
brian = copy.deepcopy(studio["brian"])
brian["outfit"]["legs"] = {"color": "#343337", "shoes": "#fbf3e6", "shoeStripes": ["#521179", "#fcaa00"]}
brian.pop("accessories", None)
josh = copy.deepcopy(studio["josh"])
josh.pop("accessories", None)
josh["outfit"]["torso"] = {"kind": "varsity", "color": "#f4f3ef", "strip": "#26262c", "trim": "#26262c", "buttons": "#c9ced6", "ribbing": True}
josh["outfit"]["sleeves"] = {"color": "#f4f3ef", "length": 0.8, "cuff": "#26262c"}
josh["outfit"]["legs"] = {"color": "#2c3242", "shoes": "#f2f0ee"}
walker = copy.deepcopy(studio["nana"])          # the woman in a white beanie who walks past in the real clip
walker["skin"] = "#f0c4a0"
walker["hair"] = {"style": "beanie", "color": "#f2efe8", "hat": "#f2efe8"}
walker["outfit"] = {"torso": {"kind": "coat", "color": "#1d1d22", "trim": "#8d8f96"}, "sleeves": {"color": "#1d1d22"}, "legs": {"color": "#2a2c36", "shoes": "#17171a"}}
cast = {"brian": brian, "josh": josh, "walker": walker}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

HX = 1.5                                   # the action spot (MALL.hole in sets/mall.ts)

def cam(pos, target, fov=44): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def man(pos, yaw, face, clips, **kw):
    return {"character": "brian", "pos": pos, "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": [{"f": 0, "v": face}], **kw}
def host(pos, yaw, face="bigHappy", clip="micOut", **kw):
    return {"character": "josh", "pos": pos, "yaw": yaw, "clips": [{"clip": clip, "at": 0}], "faces": [{"f": 0, "v": face}], "prop": "mic", **kw}
def beam(pos=(HX, 0), **kw):
    return {"type": "tractorBeam", "pos": list(pos), "top": 12.6, "bottom": 0, **kw}
def burst():
    return {"type": "ceilingBurst", "pos": [HX, 0], "y": 12.6, "half": 3.4, "t0": 0, "tile": "#e6e2da", "sky": "#0b0f34"}
def ufo(pos, **kw): return {"type": "ufo", "keys": [{"f": 0, "pos": pos}], **kw}
def alien(pos, yaw, sing=1.0, phase=0.0, scale=1.0):
    return {"type": "alien", "keys": [{"f": 0, "pos": pos}], "yaw": yaw, "sing": [{"f": 0, "v": sing}], "phase": phase, "scale": scale}
def tile(name, set_, look, camera, vfx=None, actors=None, params=None, at=20, focus=(HX, 3, 0)):
    s = {"id": name, "frames": 1, "startAt": at, "set": set_, "look": look, "shadow": {"focus": list(focus), "extent": 14},
         "actors": actors or [], "camera": camera, "vfx": vfx or [], "motionBlur": "off"}
    if params: s["setParams"] = params
    return s

JOSH_AT = [-4.7, 2.0]
tiles = [
    tile("v1_original", "mallDoor", "MALL_DAY", cam([0.2, 5.6, 21.5], [-0.3, 4.5, 0]),
         actors=[man([1.9, 0.2], -16, "thinking", [("rest", 0)]), host(JOSH_AT, 72)]),
    tile("v2_ooo_close", "mallDoor", "MALL_DAY", cam([0.4, 4.6, 10.5], [HX, 4.55, 0], 36),
         vfx=[{"type": "soundRings", "keys": [{"f": 0, "pos": [HX, 4.35, 0.9]}], "from": 0, "every": 6}],
         actors=[man([HX, 0], -6, "ooo", [("oooArms", 0)], blink=False)]),
    tile("v3_set_wide", "mallDoor", "MALL_DAY", cam([11.0, 8.0, 27.0], [-2.0, 5.0, -3.0], 50),
         actors=[man([1.9, 0.2], -10, "surprised", [("rest", 0)])]),
    tile("v4_beam_lift", "mallDoor", "MALL_DAY", cam([-1.0, 4.0, 20.0], [0.4, 4.9, 0], 44),
         vfx=[beam()], at=30,
         actors=[man([HX, 0], -8, "ooo", [("oooArms", 0), ("floatLegs", 0)], y=2.6, blink=False, contactShadow=0.25), host(JOSH_AT, 72, "surprised")]),
    tile("v5_ceiling", "mallDoor", "MALL_DAY", cam([-3.2, 3.0, 14.5], [0.4, 9.0, 0], 54),
         vfx=[burst(), beam(top=30), ufo([HX, 19.5, -1.0], scale=0.55)], params={"hole": True}, at=20,
         actors=[man([HX, 0], -8, "ooo", [("oooArms", 0), ("floatLegs", 0)], y=8.2, blink=False, contactShadow=0), host([-2.6, 1.8], 68, "surprised", "micUp")]),
    tile("v6_roof_ufo", "mallRoof", "UFO_NIGHT", cam([9.0, 3.2, 31.0], [0.0, 9.6, 0], 50),
         vfx=[{"type": "tractorBeam", "pos": [0, 0], "bottom": -1, "top": 16.0, "rBottom": 3.0, "rTop": 1.6}, ufo([0, 17.0, 0])], at=30, focus=(0, 3, 0),
         actors=[man([0, 0], 15, "ooo", [("oooArms", 0), ("floatLegs", 0)], y=6.0, blink=False, contactShadow=0)]),
    tile("v7_bay", "ufoBay", "UFO_BAY", cam([0.0, 5.3, 14.0], [0.0, 3.9, -1.0], 40),
         vfx=[alien([-2.25, 0, -2.2], 18, phase=0.0, scale=1.4), alien([2.3, 0, -2.0], -20, phase=2.1, scale=1.3), alien([0.9, 4.2, -4.6], -6, phase=4.0, scale=1.25)],
         actors=[man([0, 0.6], 0, "hollowShock", [("rest", 0)])], focus=(0, 3, 0)),
    tile("v8_alien", "ufoBay", "UFO_BAY", cam([1.6, 3.2, 8.0], [0.0, 2.1, 0], 34),
         vfx=[alien([0, 0, 0], 8, sing=0.85)], focus=(0, 2, 0)),
]

# ---------------------------------------------------------------- the timed shots (approved gag script)
def Cm(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def move(keys, fov=44, **kw): return {"fov": fov, "keys": keys, **kw}
def shake(f0, f1, amp): return {"f0": f0, "f1": f1, "ampDeg": [amp, amp], "mode": "random", "decay": 0.8}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def K(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def rise(pairs, x=HX, z=0): return [{"f": f, "pos": [x, z], "y": y} for f, y in pairs]
def rings(pairs, t0, t1, x=HX, z=0):
    return {"type": "soundRings", "from": t0, "to": t1, "every": 7, "keys": [{"f": f, "pos": [x, y + 4.35, z + 0.9]} for f, y in pairs]}
def bri(yaw, clips, fs, pos=(HX, 0), **kw):
    return {"character": "brian", "pos": list(pos), "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": fs, **kw}
def jos(clips, fs, pos=(-3.7, 2.6), yaw=72, **kw):
    return {"character": "josh", "pos": list(pos), "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": fs, "prop": "mic", **kw}
def shot(id, frames, set_, look, camera, actors, vfx=None, params=None, focus=(HX, 3, 0), **kw):
    s = {"id": id, "frames": frames, "set": set_, "look": look, "shadow": {"focus": list(focus), "extent": 14}, "actors": actors, "camera": camera, "vfx": vfx or []}
    if params: s["setParams"] = params
    s.update(kw); return s

shots = []
# 1. as in the real clip: the question, a woman walks past, he looks up to think
shots.append(shot("s1_question", 60, "mallDoor", "MALL_DAY",
    move([Cm(0, [0.1, 5.6, 21.2], [-0.3, 4.4, 0]), Cm(59, [0.1, 5.5, 19.4], [-0.2, 4.5, 0], "easeInOutSine")]),
    [bri(-16, [("rest", 0), ("golfLookUp", 34)], faces((0, "blank"), (34, "thinking"), (52, "mouthSmall"))),
     jos([("micOut", 0)], faces((0, "bigHappy"), (34, "dotSmile")), talk=[[2, 30]]),
     {"character": "walker", "pos": [5.5, -1.8], "yaw": -90, "clips": [{"clip": "walk", "at": 0}], "faces": faces((0, "blank")),
      "path": [{"f": 0, "pos": [5.2, -1.8]}, {"f": 59, "pos": [-11.5, -1.8]}]}], motionBlur="off"))
# 2. "ooooo"
shots.append(shot("s2_ooo", 45, "mallDoor", "MALL_DAY",
    move([Cm(0, [0.3, 4.7, 13.0], [HX, 4.5, 0]), Cm(44, [0.7, 4.6, 10.4], [HX, 4.55, 0], "easeInOutSine")], 36, shake=[shake(8, 44, 0.12)]),
    [bri(-6, [("golfLookUp", -20), ("oooArms", 3)], faces((0, "mouthSmall"), (4, "ooo")), blink=False)],
    [rings([(0, 0)], 7, 99)], motionBlur="off"))
# 3. the light comes on and his feet leave the floor
up3 = [(0, 0), (13, 0), (22, 0.5), (33, 1.4), (44, 2.4)]
shots.append(shot("s3_lift", 45, "mallDoor", "MALL_DAY",
    move([Cm(0, [-1.6, 2.7, 18.0], [0.2, 4.4, 0]), Cm(44, [-1.2, 2.5, 17.2], [0.6, 5.7, 0], "easeInOutSine")], 46),
    [bri(-8, [("oooArms", -20), ("floatLegs", 14)], faces((0, "ooo")), path=rise(up3), blink=False, contactShadow=0.3),
     jos([("micOut", 0)], faces((0, "dotSmile"), (16, "surprised")))],
    [beam(keys=K((0, 0), (5, 0), (14, 1))), rings(up3, -14, 99)], motionBlur="off"))
# 4. the voice is the remote control: sings = up, breathes = down, sings louder = shoots up
up4 = [(0, 2.4), (8, 3.3), (15, 3.9), (21, 4.1), (25, 3.5), (28, 2.2), (30, 1.0), (32, 0), (45, 0), (49, 1.4), (54, 4.0), (62, 5.5), (74, 6.3)]
shots.append(shot("s4_breath", 75, "mallDoor", "MALL_DAY",
    move([Cm(0, [-0.6, 4.4, 23.0], [-0.1, 5.3, 0]), Cm(74, [-0.6, 4.2, 21.8], [-0.1, 5.5, 0], "easeInOutSine")], 46, shake=[shake(32, 41, 1.2), shake(48, 60, 0.7)]),
    [bri(-8, [("oooArms", -30), ("floatLegs", -30), ("dropFlail", 22), ("armsDown", 32), ("oooAgain", 44)],
         faces((0, "ooo"), (17, "nervous"), (24, "surprised"), (32, "hollowShock"), (38, "surprised"), (45, "ooo")), path=rise(up4), blink=False, contactShadow=0.3),
     jos([("micOut", 0), ("micUp", 50)], faces((0, "surprised"), (32, "mouthSmall"), (50, "surprised")))],
    [beam(keys=K((0, 1), (20, 1), (26, 0), (43, 0), (48, 1.2))), rings(up4, -20, 17), rings(up4, 47, 99)], motionBlur="off"))
# 5. through the ceiling
up5 = [(0, 5.2), (7, 7.2), (20, 10.6), (32, 13.4), (44, 15.6)]
shots.append(shot("s5_ceiling", 45, "mallDoor", "MALL_DAY",
    move([Cm(0, [-3.1, 2.9, 15.0], [0.3, 8.2, 0]), Cm(44, [-3.0, 2.6, 15.6], [0.5, 10.6, 0], "easeInOutSine")], 56, shake=[shake(7, 22, 1.3)]),
    [bri(-8, [("oooAgain", -20)], faces((0, "ooo")), path=rise(up5), blink=False, contactShadow=0),
     jos([("micUp", -20)], faces((0, "surprised")), pos=(-2.6, 1.8), yaw=68, y=0.25)],
    [{**burst(), "t0": 7}, beam(top=19, keys=K((0, 1.2))), ufo([HX, 18.6, -0.6], scale=0.55), rings(up5, 0, 20)], {"hole": True}, motionBlur="off"))
# 6. the saucer over the roof takes him in
up6 = [(0, -3.6), (10, 0.2), (22, 4.0), (34, 7.6), (46, 10.4), (53, 11.4)]
shots.append(shot("s6_ship", 54, "mallRoof", "UFO_NIGHT",
    move([Cm(0, [10.0, 3.0, 33.0], [0, 8.4, 0]), Cm(53, [7.0, 4.6, 28.5], [0, 11.2, 0], "easeInOutSine")], 50),
    [bri(15, [("oooAgain", -20)], faces((0, "ooo")), pos=(0, 0), path=rise(up6, 0), yawKeys=K((0, 22), (53, -28)), blink=False, contactShadow=0)],
    [{"type": "tractorBeam", "pos": [0, 0], "bottom": -1, "top": 16.0, "rBottom": 3.0, "rTop": 1.6, "keys": K((0, 1), (46, 1), (53, 0.55))},
     {"type": "ufo", "keys": [{"f": 0, "pos": [0, 18.2, 0]}, {"f": 53, "pos": [0, 17.0, 0], "ease": "easeInOutSine"}]}, rings(up6, -14, 40, 0)], focus=(0, 3, 0), motionBlur="off"))
# 7. inside: the aliens sing with him; he stops, they stop, he looks both ways and freezes
def choir(pos, yaw, phase, scale):
    return {"type": "alien", "keys": [{"f": 0, "pos": pos}], "yaw": yaw, "sing": K((0, 1), (15, 1), (19, 0.08)), "phase": phase, "scale": scale}
shots.append(shot("s7_bay", 78, "ufoBay", "UFO_BAY",
    move([Cm(0, [0, 5.3, 15.0], [0, 4.0, -0.5]), Cm(16, [0, 5.2, 14.2], [0, 4.1, -0.3]), Cm(48, [0, 4.9, 12.2], [0, 4.25, 0], "easeInOutSine"), Cm(77, [0, 4.85, 11.6], [0, 4.3, 0])], 36),
    [bri(0, [("oooArms", -20), ("oooStop", 16), ("lookSides", 24)], faces((0, "ooo"), (17, "mouthSmall"), (24, "worried"), (50, "hollowShock")), pos=(0, 0.6), blink=False)],
    [choir([-2.25, 1.7, -2.3], 18, 0.0, 1.3), choir([2.3, 1.55, -2.1], -20, 2.1, 1.25), choir([0.9, 4.2, -4.6], -6, 4.0, 1.25)], focus=(0, 3, 0), motionBlur="off"))

mode = "board" if "--board" in sys.argv else "sheet" if "--sheet" in sys.argv else "final"
def still(sh, f, name):
    t = copy.deepcopy(sh); t["frames"] = 1; t["startAt"] = f; t["id"] = name; t["motionBlur"] = "off"; return t
if mode == "sheet": out = tiles
elif mode == "board": out = [still(sh, int(round(u * (sh["frames"] - 1))), f'{sh["id"]}_{int(u * 100)}') for sh in shots for u in (0.3, 0.85)]
else: out = shots
total = sum(sh["frames"] for sh in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "ooo_roblox_audio.wav")):
    doc["audio"] = "ooo_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s -> {mode}.json")
