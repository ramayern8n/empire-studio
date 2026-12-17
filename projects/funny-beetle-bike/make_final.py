"""funny-beetle-bike "He only wanted the bike", Roblox part (720x1280, no captions, 13 s).
usage: python -I projects/funny-beetle-bike/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json. --board: two frames per shot -> board.json. No flag: final.json."""
import copy, json, math, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])
brian["outfit"]["legs"].update({"color": "#9652cc", "length": 0.5, "stripe": "#ffffff"})   # purple shorts
cast = {"brian": brian, "nana": copy.deepcopy(studio["nana"])}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "PATIO_DAY"
SEAT = [0, 2.0, -0.55]          # where Brian's soles go, in the bike's frame (beetleBike.ts SEAT_TOP)
CHAIR = [-20, -1.9]             # houseSidewalk.ts
BAR = [0, -0.1, -0.05]          # the beetle on the handlebar, in the bar's frame (+z = the way the bike goes)

def V(*p): return [{"f": f, "v": v} for f, v in p]
def P(*p): return [{"f": f, "pos": list(pos)} for f, pos in p]
def cam(pos, target, fov=40): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def move(fov, *keys, shake=None):
    c = {"fov": fov, "keys": [{"f": f, "pos": p, "target": t, "ease": "easeInOutSine"} for f, p, t in keys]}
    if shake: c["shake"] = shake
    return c
def jolt(f, a=0.8, n=8): return {"f0": f, "f1": f + n, "ampDeg": [a * 0.4, a], "mode": "alt", "decay": 0.7}
def bike(keys=((0, (0, 0, 0)),), yaw=-90, **kw):
    return {"type": "balanceBike", "keys": P(*keys), "yaw": V((0, yaw)), **kw}
def beetle(keys, yaw=0, scale=1.0, **kw):
    v = {"type": "beetle", "keys": P(*keys), "yaw": yaw if isinstance(yaw, list) else V((0, yaw)), "scale": scale, "blink": False}
    for k in ("pitch", "lookUp", "lookSide", "lids", "lidL", "lidR", "feelers", "grip"):
        if k in kw: v[k] = kw[k] if isinstance(kw[k], list) else V((0, kw[k]))
        kw.pop(k, None)
    v.update(kw); return v
def pilot(yaw=0, keys=((0, BAR),), **kw):
    kw.setdefault("pitch", 24); kw.setdefault("grip", 1)
    return beetle(keys, yaw, 1.02, attach="bar", **kw)
def rider(clips, faces):
    return {"character": "brian", "pos": [0, 0], "attach": {"to": "bike", "keys": [{"f": 0, "pos": SEAT}]},
            "clips": [{"clip": c, "at": at} for c, at in clips], "faces": V(*faces), "blink": False}
def still(clip, face): return rider([(clip, -10)], [(0, face)])
def nana(clips=(("lawnSit", -10),), faces=((0, "mouthSmall"),), yaw=28):
    return {"character": "nana", "pos": CHAIR, "y": 0.9, "yaw": yaw, "prop": "lemonade", "contactShadow": 0,
            "clips": [{"clip": c, "at": at} for c, at in clips], "faces": V(*faces), "blink": False}
def shot(id, frames, actors, camera, vfx, focus=(0, 3, 0), extent=14, **kw):
    s = {"id": id, "frames": frames, "set": "houseSidewalk", "look": LOOK, "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off"}
    s.update(kw); return s

BUG = (-2.4, 0, 1.15)
# ---------------------------------------------------------------- review tiles
def tile(name, camera, vfx, actors=None, focus=(0, 3, 0), extent=14): return shot(name, 1, actors or [], camera, vfx, focus, extent, startAt=20)
tiles = [
    tile("v1_real_framing", cam([-3.5, 4.2, 15], [-0.9, 2.8, 0], 28), [bike(), beetle(((0, BUG),), 70)], [still("squatPeek", "worried")]),
    tile("v2_set", cam([-18, 8, 36], [-7.5, 5.0, -3], 48), [bike(), beetle(((0, BUG),), 70)], [still("squatPeek", "worried"), nana()], (-9, 3, 0), 28),
    tile("v3_side", cam([-1.0, 4.0, 13.5], [-0.1, 3.3, 0], 30), [bike()], [still("squatPeek", "worried")]),
    tile("v4_recoil", cam([-9.0, 5.2, 7.4], [-0.3, 3.9, 0], 32), [bike()], [still("squatRecoil", "hollowShock")]),
    tile("v5_beetle", cam([-1.6, 1.5, 7.2], [-2.6, 0.7, 1.2], 30), [bike(), beetle(((0, BUG),), 20, lookUp=18, feelers=1)], [still("squatPeek", "worried")]),
    tile("v6_face_off", cam([-4.6, 4.9, 8.6], [-0.6, 3.9, 0], 32), [bike(), pilot(180, lids=0.28, feelers=1)], [still("squatPerch", "uhOh")]),
    tile("v7_ride", cam([-17.5, 4.6, 9.5], [-8.4, 3.7, 0.2], 36), [bike(((0, (-8, 0, 0)),), shake=V((0, 1)), wheelie=V((0, 9))), pilot(feelers=0.6)], [still("squatRide", "noScream")], (-9, 3, 0)),
    tile("v8_nana", cam([-18.6, 4.6, 13], [-19.3, 2.9, -1.2], 38), [], [nana(faces=((0, "surprised"),))], (-19, 2, -1), 10),
]

# ---------------------------------------------------------------- the timed shots (30 fps, 390 frames)
shots = []
# 1. the real clip again: squatting on the seat, the beetle walking up to the wheel
shots.append(shot("s1_faithful", 48,
    [rider([("squatPeek", -10)], [(0, "worried"), (26, "nervous")])],
    move(28, (0, [-3.6, 4.2, 15.4], [-0.95, 2.8, 0]), (47, [-3.3, 4.1, 14.4], [-1.0, 2.75, 0])),
    [bike(), beetle(((0, (-2.9, 0, 1.4)), (8, (-2.86, 0, 1.38)), (47, (-2.4, 0, 1.15))), 70, feelers=0.3)]))
# 2. macro: it stops, turns to the lens, raises its antennae and looks up at him
shots.append(shot("s2_macro", 42,
    [rider([("squatPeek", -10)], [(0, "nervous")])],
    move(30, (0, [-1.4, 1.5, 8.2], [-2.45, 0.75, 1.15]), (41, [-1.75, 1.35, 7.2], [-2.45, 0.78, 1.15])),
    [bike(), beetle(((0, BUG),), V((0, 72), (8, 72), (18, 18)), feelers=V((0, 0.3), (14, 0.3), (19, 1)), lookUp=V((0, 0), (20, 0), (26, 22)), lids=V((0, 0.12), (27, 0.12), (30, 0.3)))],
    focus=(-2, 1, 1), extent=8))
# 3. he understands: eyes wide, pulls himself up
shots.append(shot("s3_recoil", 30,
    [rider([("squatPeek", -10), ("squatRecoil", 7)], [(0, "nervous"), (7, "hollowShock")])],
    move(31, (0, [-8.4, 5.0, 8.6], [-0.3, 3.9, 0]), (6, [-8.4, 5.0, 8.6], [-0.3, 3.9, 0]), (11, [-7.2, 4.9, 7.4], [-0.25, 4.1, 0]), (29, [-7.0, 4.9, 7.2], [-0.25, 4.1, 0]), shake=[jolt(8, 1.2)]),
    [bike(), beetle(((0, BUG),), 40, lookUp=18, feelers=1)]))
# 4. up the front wheel, the stem, onto the handlebar; then silence
climb = ((0, (-2.75, 0, 0.8)), (9, (-2.2, 0, 0.48)), (16, (-2.14, 0.7, 0.46)), (23, (-1.85, 1.38, 0.45)), (30, (-1.36, 1.6, 0.4)), (37, (-1.48, 2.35, 0.2)), (45, (-1.27, 3.12, 0.05)))
shots.append(shot("s4_climb", 60,
    [rider([("squatPerch", -10), ("squatRecoil", 40)], [(0, "uhOh"), (30, "hollowShock")])],
    move(32, (0, [-3.5, 2.8, 11.4], [-1.65, 1.9, 0.3]), (14, [-3.5, 2.9, 11.4], [-1.6, 2.0, 0.3]), (46, [-3.8, 4.7, 11.2], [-0.9, 3.75, 0]), (59, [-3.8, 4.75, 10.9], [-0.85, 3.85, 0])),
    [bike(), beetle(climb, 90, pitch=V((0, 0), (9, 0), (16, 80), (23, 45), (30, 0), (37, 72), (45, 10)), feelers=V((0, 0.9), (45, 0.4), (52, 1)), lids=V((0, 0.12), (46, 0.12), (50, 0.4)))]))
# 5. face to face; it turns to the bell and rings it
shots.append(shot("s5_bell", 42,
    [rider([("squatRecoil", -10)], [(0, "uhOh"), (28, "surprised")])],
    move(32, (0, [-4.8, 5.0, 9.4], [-0.75, 3.95, 0]), (16, [-4.8, 5.0, 9.4], [-0.75, 3.95, 0]), (27, [-5.0, 4.7, 7.8], [-1.0, 3.8, 0.1]), (41, [-5.0, 4.7, 7.6], [-1.0, 3.8, 0.1])),
    [bike(rings=[28]), pilot(V((0, 180), (12, 180), (20, 50)), ((0, (0, -0.1, -0.35)), (12, (0, -0.1, -0.35)), (20, (-0.72, -0.1, -0.38))),
          grip=0, pitch=14, tap=[28], lids=V((0, 0.32), (15, 0.32), (20, 0.1)), feelers=1)]))
# 6. it grabs the grips, lifts the front wheel and goes
def x6(f):
    t = max(0, f - 8)
    return -(0.34 * t * t / 36 if t < 18 else 0.34 * 9 + 0.34 * (t - 18))
ride6 = tuple((f, (round(x6(f), 3), 0, 0)) for f in range(66))
cam6 = [(f, [round(x6(f - 6) - 9.6, 3), 4.6, 9.8], [round(x6(f - 2) - 0.5, 3), 3.7, 0]) for f in range(66)]
shots.append(shot("s6_takeoff", 66,
    [rider([("squatRecoil", -10), ("squatRide", 9)], [(0, "uhOh"), (9, "noScream")])],
    {"fov": 36, "keys": [{"f": f, "pos": p, "target": t, "ease": "linear"} for f, p, t in cam6], "shake": [jolt(2, 0.4), jolt(10, 1.1), jolt(30, 0.5), jolt(48, 0.5)]},
    [bike(ride6, shake=V((0, 0), (2, 0.6), (8, 1)), wheelie=V((0, 0), (8, 0), (17, 17), (32, 7), (46, 0)), rings=[3]),
     pilot(V((0, 50), (6, 0)), ((0, (-0.72, -0.1, -0.38)), (7, BAR)), grip=V((0, 0), (7, 1)), pitch=V((0, 14), (8, 24)), feelers=V((0, 1), (10, 0.3)), lids=V((0, 0.1), (8, 0.3))),
     {"type": "bikeDust", "keys": P(*ride6), "yaw": V((0, -90)), "t0": 6, "t1": 62, "every": 1.6}],
    focus=(-7, 3, 0), extent=22))
# 7. past Nana in her lawn chair
ride7 = tuple((f, (round(-13.0 - 0.45 * f, 3), 0, 1.3)) for f in range(42))
shots.append(shot("s7_nana", 42,
    [rider([("squatRide", -10)], [(0, "noScream")]),
     nana((("lawnSit", -10), ("lawnWatch", 1)), ((0, "mouthSmall"), (9, "surprised")), yaw=8)],
    move(40, (0, [-24.6, 4.8, 14.0], [-19.3, 3.1, -0.3]), (24, [-24.8, 4.8, 13.8], [-19.8, 3.1, -0.4]), (41, [-23.6, 4.5, 11.8], [-19.9, 3.0, -0.8])),
    [bike(ride7, shake=V((0, 1))), pilot(feelers=0.3, lids=0.3), {"type": "bikeDust", "keys": P(*ride7), "yaw": V((0, -90)), "t0": -10, "t1": 30, "every": 1.6}],
    focus=(-19, 3, 0), extent=16))
# 8. held close-up: Brian in shock; the beetle looks round and winks
def x8(f): return -23 - 0.3 * f
ride8 = tuple((f, (round(x8(f), 3), 0, 0)) for f in range(60))
cam8 = [(f, [round(x8(f) - 7.6 + 0.9 * min(1, f / 40), 3), 4.95, round(7.6 - 0.9 * min(1, f / 40), 3)], [round(x8(f) - 0.45, 3), 3.95, 0]) for f in range(60)]
shots.append(shot("s8_final", 60,
    [rider([("squatRecoil", -10)], [(0, "hollowShock"), (44, "nervous")])],
    {"fov": 30, "keys": [{"f": f, "pos": p, "target": t, "ease": "linear"} for f, p, t in cam8]},
    [bike(ride8, shake=V((0, 0.55)), rings=[46]),
     pilot(V((0, 0), (18, 0), (27, 50)), feelers=V((0, 0.3), (27, 0.3), (31, 1)), lids=0.14, lidL=V((0, 0.14), (33, 0.14), (36, 1), (45, 1), (48, 0.14))),
     {"type": "bikeDust", "keys": P(*ride8), "yaw": V((0, -90)), "t0": -10, "t1": 58, "every": 1.6}],
    focus=(-32, 3, 0), extent=24))

def reel(list_, audio=None):
    out = {"captions": [], "shots": {"fps": 30, "width": 720, "height": 1280, "cast": cast, "shots": list_}}
    if audio: out["audio"] = audio
    return out
def save(name, data): json.dump(data, open(os.path.join(D, name), "w", encoding="utf-8")); print(name)

if "--sheet" in sys.argv:
    save("sheet.json", reel(tiles))
elif "--board" in sys.argv:
    picks = {"s1_faithful": (8, 40), "s2_macro": (6, 32), "s3_recoil": (3, 20), "s4_climb": (17, 55), "s5_bell": (6, 29), "s6_takeoff": (18, 52), "s7_nana": (14, 27), "s8_final": (10, 40)}
    save("board.json", reel([dict(s, id=f"{s['id']}_{f}", frames=1, startAt=f) for s in shots for f in picks[s["id"]]]))
else:
    save("final.json", reel(shots, "beetle_roblox_audio.wav"))
    print("frames", sum(s["frames"] for s in shots))
