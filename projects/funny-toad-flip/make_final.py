"""Writes final.json for the toad remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-toad-flip/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json.  --board: two frames per shot -> board.json."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
cast = {"brian": studio["brian"]}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "TOAD_NIGHT"
TOP = 4.2                       # top of the fence planks (fenceNight.ts)
SEAT = [0, TOP, 0.0]            # the toad sits on the plank at x = 0

def C(f, pos, target): return {"f": f, "pos": pos, "target": target}
def cam(pos, target, fov=44): return {"fov": fov, "keys": [C(0, pos, target)]}
def toad(pose="sit", pos=None, yaw=0, flip=0, **kw):
    v = {"type": "toad", "keys": [{"f": 0, "pos": pos or SEAT}], "pose": [{"f": 0, "v": pose}], "yaw": [{"f": 0, "v": yaw}], "flip": [{"f": 0, "v": flip}], "blink": False}
    v.update(kw); return v
def brian(pos, yaw, face, clip="rest", **kw):
    return {"character": "brian", "pos": pos, "yaw": yaw, "clips": [{"clip": clip, "at": 0}], "faces": [{"f": 0, "v": face}], **kw}
def tile(name, camera, vfx, actors=None):
    return {"id": name, "frames": 1, "startAt": 20, "set": "fenceNight", "look": LOOK, "shadow": {"focus": [0, 3, 1], "extent": 12},
            "actors": actors or [], "camera": camera, "vfx": vfx, "motionBlur": "off"}

tiles = [
    tile("v1_original", cam([-3.0, 6.1, 11.0], [0.7, 3.8, 0]), [toad()]),
    tile("v2_scale", cam([-3.0, 5.6, 20.0], [0.4, 3.7, 0], 40), [toad()], [brian([-2.7, 2.4], 50, "amazed")]),
    tile("v3_face", cam([0.55, 6.15, 5.8], [0, 5.55, 0.2], 34), [toad()]),
    tile("v4_side", cam([4.2, 5.8, 8.0], [0, 4.6, 0], 40), [toad(croaks=[12])]),
    tile("v5_takeoff", cam([1.5, 5.5, 13.0], [0, 5.5, 0]), [toad("leap", [0, 6.0, -0.2])]),
    tile("v6_flip", cam([5.5, 6.4, 9.0], [0, 7.5, 0], 38), [toad("flip", [0, 6.8, 0], flip=-55)]),
    tile("v7_your_turn", cam([1.8, 5.6, 9.0], [0, 4.9, 0.3], 40), [toad("point")]),
    tile("v8_on_head", cam([0.6, 6.0, 12.0], [0, 5.5, 2.5], 40), [toad("perch", [0, 5.68, 2.45], scale=0.78)], [brian([0, 2.6], 4, "hollowShock")]),
]

# ---------------------------------------------------------------- the timed shots (approved gag script)
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, arc=None, ease=None): return {"f": f, "pos": pos, **({"arc": arc} if arc else {}), **({"ease": ease} if ease else {})}
def Cm(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def move(keys, fov=44, **kw): return {"fov": fov, "keys": keys, **kw}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def hero(pos, yaw, clips, fs, **kw):
    return {"character": "brian", "pos": pos, "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": fs, **kw}
def frog(keys, **kw): return {"type": "toad", "keys": keys, **kw}
def shot(id, frames, camera, vfx, actors=None, **kw):
    s = {"id": id, "frames": frames, "set": "fenceNight", "look": LOOK, "shadow": {"focus": [0, 3, 1.5], "extent": 14}, "actors": actors or [], "camera": camera, "vfx": vfx}
    s.update(kw); return s
def shake(f0, f1, amp): return [{"f0": f0, "f1": f1, "ampDeg": [amp, amp], "mode": "random", "decay": 0.8}]

PERCH = [-2.3, TOP, 0.0]        # the plank he lands on
shots = []
# 1. as in the real clip: he stares, crouches and takes off
shots.append(shot("s1_takeoff", 36,
    move([Cm(0, [0.3, 6.0, 10.0], [0, 4.5, 0]), Cm(13, [0.3, 5.9, 9.4], [0, 4.5, 0]), Cm(35, [0.3, 5.0, 10.6], [-0.2, 6.6, 0], "easeInOutSine")], 44),
    [frog([P(0, SEAT), P(15, SEAT), P(35, [-0.2, 6.9, -0.15], ease="easeOutQuad")],
          pose=[K(0, "sit"), K(7, "sit"), K(14, "crouch"), K(19, "leap")], flip=[K(0, 0), K(20, 0), K(35, -50, "easeInSine")], croaks=[0], lids=[K(0, 0.28), K(14, 0.05)], blink=False)]))
# 2. the backflip in slow motion, in front of the Moon
shots.append(shot("s2_flip", 60,
    move([Cm(0, [1.8, 4.6, 12.0], [-0.4, 7.2, 0]), Cm(30, [1.4, 4.4, 11.2], [-1.2, 8.0, 0], "easeInOutSine"), Cm(59, [0.6, 4.8, 12.0], [-2.0, 6.0, 0], "easeInOutSine")], 44),
    [frog([P(0, [-0.2, 6.9, -0.15]), P(30, [-1.25, 8.3, 0.1], ease="easeOutSine"), P(59, [-2.25, 5.4, 0.0], ease="easeInSine")],
          pose=[K(0, "leap"), K(16, "flip"), K(36, "flip"), K(58, "leap")], flip=[K(0, -50), K(59, -325, "easeInOutSine")], yaw=[K(0, 0), K(18, 72, "easeInOutSine"), K(40, 72), K(59, 0, "easeInOutSine")], lids=[K(0, 0.05), K(30, 0.75), K(52, 0.2)], blink=False)], motionBlur="off"))
# 3. the landing: same pose, as if nothing had happened
shots.append(shot("s3_land", 42,
    move([Cm(0, [-2.0, 6.0, 9.8], [-2.3, 4.8, 0]), Cm(41, [-2.1, 5.9, 8.8], [-2.3, 4.8, 0], "easeOutSine")], 42, shake=shake(8, 16, 0.6)),
    [frog([P(0, [-2.25, 5.6, 0]), P(8, PERCH, ease="easeInQuad")],
          pose=[K(0, "leap"), K(8, "crouch"), K(18, "sit")], flip=[K(0, -325), K(7, -360, "easeOutSine")], croaks=[24], lids=[K(0, 0.2), K(20, 0.2), K(30, 0.45)])]))
# 4. Brian
shots.append(shot("s4_amazed", 30,
    move([Cm(0, [0.3, 5.2, 11.4], [0, 4.5, 3.2]), Cm(29, [0.3, 5.2, 10.9], [0, 4.55, 3.2])], 36),
    [frog([P(0, PERCH)], yaw=[K(0, 25)])],
    [hero([0, 3.2], 6, [("rest", 0), ("startle", 2)], faces((0, "surprised"), (6, "amazed")))]))
# 5. "your turn"
shots.append(shot("s5_turn", 54,
    move([Cm(0, [-1.2, 5.6, 10.2], [-2.3, 4.7, 0.3]), Cm(53, [-1.5, 5.6, 9.2], [-2.3, 4.7, 0.3], "easeInOutSine")], 42),
    [frog([P(0, PERCH)], pose=[K(0, "sit"), K(5, "sit"), K(11, "point"), K(27, "point"), K(34, "down"), K(53, "down")], croaks=[36], lids=[K(0, 0.45), K(34, 0.3)], yaw=[K(0, 8)])]))
# 6. Brian accepts: smug, a run-up, the jump
shots.append(shot("s6_run", 54,
    move([Cm(0, [0.6, 5.2, 21.0], [0.6, 3.8, 1.5]), Cm(34, [0.2, 5.0, 20.0], [0.2, 3.8, 1.5]), Cm(53, [-0.4, 4.4, 20.0], [-0.4, 4.8, 1.5], "easeInOutSine")], 46),
    [frog([P(0, PERCH)], yaw=[K(0, 40)], lids=[K(0, 0.4)])],
    [hero([3.6, 3.0], 0, [("handsOnHips", 0), ("nod", 4), ("runLeaning", 17), ("jumpFlip", 38)], faces((0, "smug"), (15, "determined")),
          yawKeys=[K(0, -12), K(14, -12), K(19, -90, "easeInOutQuad")],
          path=[{"f": 0, "pos": [3.6, 3.0]}, {"f": 17, "pos": [3.6, 3.0]}, {"f": 38, "pos": [1.0, 3.0]}, {"f": 46, "pos": [0.3, 3.0], "y": 2.5}, {"f": 53, "pos": [-0.1, 3.0], "y": 3.2}],
          pitchKeys=[K(0, 0), K(39, 0), K(53, -100, "easeInSine")], contactShadow=0)]))
# 7. silence in the air... one spin too many, and flat on his back
HIT = 26
LIE = [-0.5, 4.0]              # the middle of his body once he is down (head towards the fence)
LY = -2.1                      # feet height that puts a body turned flat on the ground
shots.append(shot("s7_splat", 48,
    move([Cm(0, [-0.6, 4.8, 19.0], [-0.6, 4.4, 2.0]), Cm(18, [-0.6, 5.2, 18.0], [-0.6, 4.0, 2.5]), Cm(HIT, [-0.6, 6.6, 16.5], [-0.6, 1.8, 3.5], "easeInQuad"), Cm(47, [-0.6, 7.6, 14.5], [-0.6, 1.0, 3.8], "easeOutSine")], 46,
         shake=shake(HIT, HIT + 12, 1.5)),
    [frog([P(0, PERCH)], yaw=[K(0, 40)], lids=[K(0, 0.1), K(HIT, 0.1), K(HIT + 6, 0.5)], croaks=[38]),
     {"type": "strawBurst", "pos": [LIE[0], 0.4, LIE[1]], "t0": HIT, "count": 260}],
    [hero([-0.1, 3.0], -90, [("jumpFlip", -10), ("sprawl", HIT - 3)], faces((0, "surprised"), (HIT, "hollowShock")),
          yawKeys=[K(0, -90), K(12, -90), K(HIT, 0, "easeInOutSine")],
          path=[{"f": 0, "pos": [-0.1, 3.0], "y": 3.2}, {"f": 10, "pos": [-0.3, 3.3], "y": 3.9}, {"f": 17, "pos": [-0.4, 3.7], "y": 3.2}, {"f": HIT, "pos": LIE, "y": LY}],
          pitchKeys=[K(0, -100), K(HIT, -450, "easeInOutSine")], contactShadow=0)], motionBlur="off"))

def down(fs, clips, **kw):   # Brian lying on his back
    return hero(LIE, 0, clips, fs, y=LY, pitchKeys=[K(0, -90)], contactShadow=0, **kw)
CHEST = [-0.5, 1.34, 5.05]     # the toad's seat on his belly
LAND = 30
# 8. the toad's turn again: a front flip off the fence, straight onto him
shots.append(shot("s8_frontflip", 45,
    move([Cm(0, [6.0, 6.4, 15.5], [-1.2, 4.0, 2.0]), Cm(16, [6.0, 7.0, 15.0], [-1.2, 5.0, 2.4], "easeInOutSine"), Cm(LAND, [4.6, 7.4, 13.5], [-0.6, 2.0, 3.8], "easeInOutSine"), Cm(44, [4.3, 7.0, 12.8], [-0.6, 1.9, 3.8], "easeOutSine")], 44,
         shake=shake(LAND, LAND + 9, 0.9)),
    [frog([P(0, PERCH), P(8, PERCH), P(LAND, CHEST, arc=4.6)], scale=0.76,
          pose=[K(0, "sit"), K(3, "sit"), K(7, "crouch"), K(12, "leap"), K(18, "tuck"), K(25, "flip"), K(LAND, "crouch"), K(40, "perch")],
          flip=[K(0, 0), K(9, 0), K(LAND - 1, 360, "easeInOutSine")], yaw=[K(0, 25), K(8, 8), K(LAND, 0)], lids=[K(0, 0.45), K(12, 0.1), K(LAND, 0.25)], blink=False),
     {"type": "strawBurst", "pos": [LIE[0], 1.0, LIE[1]], "t0": LAND, "count": 90}],
    [down(faces((0, "hollowShock"), (14, "surprised"), (LAND, "hollowShock")), [("sprawl", 0), ("winded", LAND)])], motionBlur="off"))
# 9. ribbit, and the zoom into their faces
RIB = 18
STRAW = [{"shape": "box", "size": [0.04, 0.03, 0.5], "color": c, "pos": p, "rotY": ry, "rotX": rx} for c, p, ry, rx in (
    ("#e0b878", [-1.35, 1.6, 1.5], 60, 10), ("#c99a5a", [0.35, 1.55, 1.3], -50, -15), ("#e0b878", [-1.7, 1.15, 3.2], 25, 0),
    ("#a5723c", [0.75, 1.2, 2.9], 75, 5), ("#c99a5a", [-0.1, 1.5, 5.1], 40, 0), ("#e0b878", [-1.2, 1.5, 5.4], -65, 0))]
shots.append(shot("s9_ribbit", 75,
    move([Cm(0, [-0.5, 10.4, 11.0], [-0.5, 1.6, 3.6]), Cm(RIB - 1, [-0.5, 10.1, 10.7], [-0.5, 1.65, 3.6]), Cm(RIB + 6, [-0.5, 8.7, 9.3], [-0.5, 1.75, 3.55], "easeOutCubic"),
          Cm(48, [-0.5, 8.6, 9.2], [-0.5, 1.75, 3.55]), Cm(55, [-0.5, 6.85, 7.55], [-0.5, 1.95, 3.65], "easeOutCubic"), Cm(74, [-0.5, 6.75, 7.45], [-0.5, 1.95, 3.65])], 36,
         shake=shake(RIB, RIB + 10, 0.7)),
    [frog([P(0, CHEST)], scale=0.76, flip=[K(0, -16)], pose=[K(0, "perch")], croaks=[RIB, RIB + 8, 50, 58], sac=1.55, lids=[K(0, 0.2), K(RIB, 0.05), K(36, 0.05), K(44, 0.24)]),
     {"type": "props", "items": STRAW}],
    [down(faces((0, "hollowShock"), (RIB, "surprised"), (40, "hollowShock"), (58, "surprised")), [("sprawl", 0)], look=[0, 0.035])], motionBlur="off"))

mode = "board" if "--board" in sys.argv else "sheet" if "--sheet" in sys.argv else "final"
def still(i, f, name):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name; t["motionBlur"] = "off"; return t
if mode == "sheet": out = tiles
elif mode == "board": out = [still(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.3, 0.85)]
else: out = shots
total = sum(s["frames"] for s in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "toad_roblox_audio.wav")):
    doc["audio"] = "toad_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s")
