"""funny-sushi-cat, Roblox part (720x1280, no captions).
usage: python -I projects/funny-sushi-cat/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json.  --board: frames of every shot -> board.json.  No flag: final.json."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
cast = {"brian": studio["brian"], "kyle": studio["kyle"]}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

SET, LOOK = "sushiDesk", "INTERIOR_NEUTRAL"
BED_Y, BED_Z = 6.9, -1.25
CAT = 0.8
SEAT_Y = -0.65
HOOK = [0, 1.68 * CAT, -0.46 * CAT]          # harness ring above the kitten's feet (kitten facing +z)

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, ease=None): return {"f": f, "pos": pos, **({"ease": ease} if ease else {})}
def hook(pos, back=1): return [pos[0], pos[1] + HOOK[1], pos[2] + HOOK[2] * back]
def cam(pos, target, fov=42): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}

def brian(clip, face, prop="rod", **kw):
    return {"character": "brian", "pos": [0, BED_Z], "y": BED_Y, "yaw": 0, "contactShadow": 0,
            "clips": [{"clip": clip, "at": -10}], "faces": [{"f": 0, "v": face}], **({"prop": prop} if prop else {}), **kw}
def kitten(pos, pose, mouth="none", **kw):
    return {"type": "kitten", "keys": [P(0, pos)], "pose": [K(0, pose)], "mouth": [K(0, mouth)], "scale": CAT, "blink": False, **kw}
def line(to): return {"type": "fishLine", "tipOf": 0, "from": [P(0, [-0.45, 10, 2.5])], "to": [P(0, to)]}

def shot(id, actors, camera, vfx, set_params=None, focus=(0, 2, 0), extent=16):
    return {"id": id, "frames": 1, "startAt": 30, "set": SET, "setParams": set_params or {}, "look": LOOK,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx}

def kyle(clip, face, at=-10, **kw):
    return {"character": "kyle", "pos": [4.4, 0.7], "y": SEAT_Y, "yaw": -40, "scale": 1.2, "contactShadow": 0, "prop": "chopsticks",
            "clips": [{"clip": clip, "at": at}], "faces": [{"f": 0, "v": face}], **kw}
def face(v): return [K(0, v)]
def tilt(v): return [K(0, v)]

HOME = [0, 0, 0.5]
tiles = [
    shot("cat_cute", [], cam([1.0, 3.0, 6.4], [0, 1.6, 0.5], 32), [kitten(HOME, "stand", "none", face=face("cute"), headRoll=tilt(9))], {"seat": False}, extent=8),
    shot("cat_maki", [], cam([0.6, 3.4, 7.0], [0, 1.55, 0.6], 32), [kitten(HOME, "stand", "maki", face=face("cute"), headRoll=tilt(-8))], extent=8),
    shot("cat_happy", [], cam([0.4, 3.0, 6.4], [0, 1.65, 0.5], 32), [kitten(HOME, "stand", "none", face=face("happy"), headRoll=tilt(10))], {"seat": False}, extent=8),
    shot("cat_cheeky", [], cam([0.4, 3.0, 6.4], [0, 1.65, 0.5], 32), [kitten(HOME, "stand", "maki", face=face("cheeky"), headRoll=tilt(-12))], {"seat": False}, extent=8),
    shot("steal", [kyle("seatReach", "lick")], cam([-1.6, 6.0, 14.6], [2.3, 1.5, 0.9], 41),
         [kitten([0.2, 0.9, 1.0], "hang", "maki", harness=0, yaw=[K(0, 18)], face=face("cheeky")), {"type": "fishLine", "from": [P(0, [-0.5, 10, 3.4])], "to": [P(0, hook([0.2, 0.9, 1.0]))]}], focus=(2, 0, 1)),
    shot("confused", [kyle("seatLook", "suspicious", at=-7)], cam([-0.6, 5.0, 15.6], [3.1, 2.7, 0.6], 40),
         [kitten([2.9, 3.3, 0.2], "hang", "maki", harness=0, yaw=[K(0, -10)], face=face("happy")), {"type": "fishLine", "from": [P(0, [0.4, 11, 1.5])], "to": [P(0, hook([2.9, 3.3, 0.2]))]}], focus=(3, 1, 0)),
    shot("wide", [brian("fishReel", "smug"), kyle("seatUp", "surprised")], cam([1.6, 8.8, 25], [1.6, 4.3, 0], 41),
         [kitten([0.4, 3.0, 2.6], "hang", "maki", harness=0, face=face("cheeky")), line(hook([0.4, 3.0, 2.6]))], focus=(1, 3, 0), extent=24),
    shot("revenge", [kyle("seatReach", "cocky")], cam([-1.0, 4.4, 13.4], [2.8, 1.6, 0.8], 36),
         [kitten([1.0, 0, 0.9], "stand", "wasabi", harness=0, yaw=[K(0, 20)], face=face("happy"))], focus=(2, 0, 1)),
]


# ---------------------------------------------------------------- the timed shots (30 fps)
import math
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def move(keys, fov=42): return {"fov": fov, "keys": keys}
def keys(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def hooked(cat_keys, yaw=0):
    """line end keys: the harness ring of a kitten that follows cat_keys and faces yaw"""
    r = math.radians(yaw); b = 0.46 * CAT
    return [dict(k, pos=[k["pos"][0] - math.sin(r) * b, k["pos"][1] + HOOK[1], k["pos"][2] - math.cos(r) * b]) for k in cat_keys]
def cat(path, pose, mouth, face, yaw=0, harness=None, roll=None, pitch=None, eyes=None, hyaw=None, swing=None):
    c = {"type": "kitten", "keys": path, "pose": pose, "mouth": mouth, "face": face, "scale": CAT, "yaw": [K(0, yaw)]}
    if harness is not None: c["harness"] = harness
    if roll: c["headRoll"] = roll
    if pitch: c["headPitch"] = pitch
    if eyes: c["eyes"] = eyes
    if hyaw: c["headYaw"] = hyaw
    if swing: c["swing"] = swing
    return c
def rope(path, top=None, yaw=0, show=0):
    """a taut line: from a point high above the kitten, or from the tip of Brian's rod (top=None, actor 0)"""
    r = {"type": "fishLine", "to": hooked(path, yaw), "showFrom": show}
    if top: r["from"] = [P(0, top)]
    else: r.update({"tipOf": 0, "reel": 0.9, "from": [P(0, [-0.45, 10, 2.5])]})
    return r
def loose(kind, path, a=0, b=1e9, scale=1.0, rot=(75, 0, 0)): return {"type": "sushi", "kind": kind, "keys": path, "from": a, "to": b, "scale": scale, "rot": list(rot)}
def actor(who, clips, faces, **kw):
    if who == "brian":
        a = {"character": "brian", "pos": [0, BED_Z], "y": BED_Y, "yaw": 0, "contactShadow": 0, "prop": "rod"}
    else:
        a = {"character": "kyle", "pos": [4.4, 0.7], "y": SEAT_Y, "yaw": -40, "scale": 1.2, "contactShadow": 0, "prop": "chopsticks"}
    a.update({"clips": [{"clip": c, "at": at} for c, at in clips], "faces": keys(*faces), **kw})
    a = {k: v for k, v in a.items() if v is not None}
    return a
def timed(id, frames, actors, camera, vfx, focus=(0, 2, 0), extent=16, set_params=None):
    return {"id": id, "frames": frames, "set": SET, "setParams": set_params or {}, "look": LOOK,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx}

shots = []
# 1. as the real clip: the kitten bites a maki, stands up with it, looks at us and starts to lift off
p1 = [P(0, [0, 0, 0.75]), P(16, [0, 0, 0.75]), P(32, [0, 0, 0.5], "easeInOutSine"), P(50, [0, 0, 0.5]), P(56, [0, 0.45, 0.55], "easeOutCubic"), P(66, [0, 2.9, 0.8], "easeInCubic")]
shots.append(timed("s1_grab", 66, [], move([C(0, [0.3, 7.0, 8.8], [0, 1.35, 1.2]), C(16, [0.3, 7.0, 8.8], [0, 1.35, 1.2]), C(38, [0.3, 5.6, 9.6], [0.05, 1.9, 0.6], "easeInOutSine"), C(50, [0.3, 5.5, 9.5], [0.05, 1.95, 0.6]), C(65, [0.3, 5.5, 9.5], [0, 3.1, 0.7], "easeInCubic")], 40),
    [cat(p1, [K(0, "eat"), K(14, "eat"), K(22, "grab"), K(32, "stand"), K(50, "stand"), K(57, "hang")], keys((0, "none"), (12, "maki")), keys((0, "cute")),
         harness=50, eyes=keys((0, 0.0), (20, 0.0), (28, 1.0)), roll=keys((0, 0), (32, 0), (40, 12), (48, 12), (52, 0))),
     rope(p1, top=[-0.3, 12, 2.0], show=50)]))
# 2. Kyle, eyes shut, goes for his sushi: the kitten is already going up with it, he pinches the air
p2 = [P(0, [0.3, 0.5, 1.0]), P(12, [0.25, 0.8, 1.0], "easeInOutSine"), P(50, [0.5, 3.3, 0.8], "easeInOutSine")]
shots.append(timed("s2_pinch", 51, [actor("kyle", [("seatChill", -10), ("seatPinch", 6)], [(0, "lick"), (34, "mouthSmall"), (42, "surprised")])],
    move([C(0, [-1.6, 6.0, 14.6], [2.3, 1.5, 0.9]), C(50, [-1.4, 5.8, 14.0], [2.4, 1.7, 0.9], "easeInOutSine")], 41),
    [cat(p2, [K(0, "hang")], keys((0, "maki")), keys((0, "cheeky")), yaw=18, harness=0, swing=keys((0, 5))), rope(p2, top=[-0.3, 12, 2.6], yaw=18)], focus=(2, 0, 1)))
# 3. huh? he looks left and right; it hangs right over his head, very pleased
p3 = [P(0, [3.1, 3.7, 0.2]), P(20, [3.7, 3.95, 0.2], "easeInOutSine"), P(41, [3.3, 3.8, 0.2], "easeInOutSine")]
shots.append(timed("s3_huh", 42, [actor("kyle", [("seatLook", -4)], [(0, "suspicious"), (26, "thinking")])],
    move([C(0, [1.0, 4.6, 13.2], [3.8, 3.5, 0.6]), C(41, [1.2, 4.5, 12.4], [3.8, 3.5, 0.6])], 40),
    [cat(p3, [K(0, "hang")], keys((0, "maki")), keys((0, "happy")), yaw=-8, harness=0, roll=keys((0, -10), (20, 10), (41, -6)), swing=keys((0, 4))),
     rope(p3, top=[1.0, 13, 1.4], yaw=-8)], focus=(3, 1, 0)))
# 4. up the line: Brian on the loft bed, reeling in
p4 = [P(0, [0.2, 2.3, 2.5]), P(53, [-0.4, 5.3, 2.9], "easeInOutSine")]
shots.append(timed("s4_reveal", 54, [actor("brian", [("fishReel", -10)], [(0, "determined"), (30, "smug")])],
    move([C(0, [3.0, 4.2, 14.0], [0.1, 3.9, 1.6]), C(12, [3.0, 4.4, 14.0], [0.1, 4.2, 1.6]), C(36, [5.6, 9.6, 13.0], [-0.3, 7.9, 0.4], "easeInOutSine"), C(53, [5.2, 9.5, 12.0], [-0.3, 8.1, 0.3], "easeOutQuad")], 42),
    [cat(p4, [K(0, "hang")], keys((0, "maki")), keys((0, "happy")), yaw=0, harness=0, swing=keys((0, 6))), rope(p4)], focus=(0, 5, 0), extent=18))
# 5. he takes the maki from its mouth and eats it, very pleased with himself
SIDE = [1.9, 7.0, -0.2]
p5 = [P(0, [2.5, 5.9, 0.3]), P(9, SIDE, "easeOutCubic")]
MOUTH_CAT, HAND, MOUTH_B = [1.45, 8.66, 0.5], [0.8, 8.85, 1.25], [0.08, 9.1, -0.3]
shots.append(timed("s5_eat", 48, [actor("brian", [("fishSit", -10), ("fishPluck", 8), ("fishChew", 26)], [(0, "smug"), (28, "yum"), (33, "yumChew"), (37, "yum"), (41, "yumChew"), (45, "yum")],
                                        cheekKeys=keys((0, 0), (28, 0), (32, 0.95), (36, 0.55), (40, 0.95), (44, 0.6), (47, 0.85)))],
    move([C(0, [2.3, 9.9, 7.7], [0.7, 8.75, -0.8]), C(47, [2.1, 9.8, 7.0], [0.55, 8.85, -0.8], "easeInOutSine")], 44),
    [cat(p5, [K(0, "hang")], keys((0, "maki"), (16, "none")), keys((0, "cute"), (20, "happy")), yaw=-40, harness=0, roll=keys((0, 0), (20, 0), (26, 12))),
     rope(p5, top=[1.9, 16, -0.6], yaw=-40),
     loose("maki", [P(16, MOUTH_CAT), P(21, HAND), P(28, MOUTH_B, "easeInOutSine")], a=16, b=28, scale=1.15)], focus=(0, 8, -1), extent=8))
# 6. Kyle has seen the line: a wasabi ball goes into the kitten's mouth, and up it goes
p6 = [P(0, [1.0, 1.9, 0.9]), P(10, [1.0, 0.0, 0.9], "easeOutCubic"), P(30, [1.0, 0.0, 0.9]), P(47, [0.9, 2.6, 0.9], "easeInCubic")]
shots.append(timed("s6_wasabi", 48, [actor("kyle", [("seatUp", -10), ("seatReach", 8)], [(0, "suspicious"), (10, "cocky")])],
    move([C(0, [-1.0, 4.4, 13.4], [2.8, 1.8, 0.8]), C(47, [-0.7, 4.2, 12.4], [2.7, 1.8, 0.8], "easeInOutSine")], 36),
    [cat(p6, [K(0, "hang"), K(10, "stand"), K(30, "stand"), K(36, "hang")], keys((0, "none"), (22, "wasabi")), keys((0, "cute"), (24, "happy")), yaw=20, harness=0,
         roll=keys((0, 0), (24, 0), (29, 12))),
     rope(p6, top=[-0.2, 12, 2.4], yaw=20),
     loose("wasabi", [P(8, [2.55, 1.25, 1.65]), P(16, [2.2, 1.9, 1.7], "easeOutQuad"), P(22, [1.2, 1.62, 1.42], "easeInOutSine")], a=0, b=22, scale=1.0, rot=(0, 0, 0))], focus=(2, 0, 1)))
# 7. he eats it without looking, chews happily... and stops
p7 = [P(0, [2.5, 5.9, 0.3]), P(9, SIDE, "easeOutCubic")]
shots.append(timed("s7_eat", 60, [actor("brian", [("fishSit", -10), ("fishPluck", 5), ("fishChew", 22), ("fishSit", 38)],
                                        [(0, "yum"), (26, "yumChew"), (30, "yum"), (34, "yumChew"), (38, "uhOh"), (52, "hollowShock")],
                                        cheekKeys=keys((0, 0), (23, 0), (27, 0.95), (31, 0.55), (35, 0.95), (39, 0.8), (59, 0.8)),
                                        flushKeys=keys((0, 0), (42, 0), (59, 0.6)))],
    move([C(0, [2.3, 9.9, 7.7], [0.7, 8.75, -0.8]), C(36, [2.0, 9.8, 7.0], [0.5, 8.85, -0.8]), C(59, [0.9, 9.6, 5.0], [0.0, 9.2, -1.1], "easeInOutSine")], 44),
    [cat(p7, [K(0, "hang")], keys((0, "wasabi"), (13, "none")), keys((0, "happy"), (40, "cute")), yaw=-40, harness=0),
     rope(p7, top=[1.9, 16, -0.6], yaw=-40),
     loose("wasabi", [P(13, MOUTH_CAT), P(17, HAND), P(23, MOUTH_B, "easeInOutSine")], a=13, b=23, scale=1.1, rot=(0, 0, 0))], focus=(0, 8, -1), extent=8))
# 8. Kyle is crying with laughter
shots.append(timed("s8_laugh", 30, [actor("kyle", [("seatLaugh", -10)], [(0, "laugh")], prop=None)],
    move([C(0, [1.9, 3.3, 9.6], [4.25, 2.0, 0.8]), C(29, [2.1, 3.2, 8.6], [4.3, 2.1, 0.8], "easeOutQuad")], 34),
    [], focus=(4, 1, 1), extent=8))
# 9. the burn, held on his face; the kitten sits beside him and watches
shots.append(timed("s9_burn", 87, [actor("brian", [("wasabiPanic", -10)], [(0, "burning")], flushKeys=keys((0, 0.65), (12, 1.0)), prop=None)],
    move([C(0, [0.9, 9.9, 8.6], [0.5, 9.2, -1.2]), C(8, [0.9, 9.9, 7.2], [0.45, 9.25, -1.2], "easeOutCubic"), C(86, [0.75, 9.85, 6.4], [0.4, 9.3, -1.2])], 43),
    [{"type": "earSteam", "pos": [-0.05, 9.7, -0.9], "from": 4, "gain": 1.0, "gap": 0.72},
     cat([P(0, [1.55, 8.85, -0.7])], [K(0, "hang")], keys((0, "none")), keys((0, "shock"), (30, "happy")), yaw=-22, harness=0, roll=keys((0, 0), (30, 0), (38, 12)), swing=keys((0, 4))),
     rope([P(0, [1.55, 8.85, -0.7])], top=[1.6, 17, -1.0], yaw=-22)],
    focus=(0, 8, -1), extent=8))
for q in shots[0:1]: q["actors"] = []

def reel(list_, audio=None):
    out = {"captions": [], "shots": {"fps": 30, "width": 720, "height": 1280, "cast": cast, "shots": list_}}
    if audio: out["audio"] = audio
    return out
def save(name, data): json.dump(data, open(os.path.join(D, name), "w", encoding="utf-8")); print(name)

if "--sheet" in sys.argv:
    save("sheet.json", reel(tiles))
elif "--board" in sys.argv:
    picks = {"s5_eat": (20, 40), "s7_eat": (19, 32), "s8_laugh": (15,), "s9_burn": (16, 66)}
    board = [dict(s, id=f"{s['id']}_{f}", frames=1, startAt=f) for s in shots if s["id"] in picks for f in picks[s["id"]]]
    save("board.json", reel(board))
else:
    save("final.json", reel(shots, "sushi_roblox_audio.wav"))
    print("frames", sum(s["frames"] for s in shots))
