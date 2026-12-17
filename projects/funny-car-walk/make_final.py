"""Writes final.json for the car-walk remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-car-walk/make_final.py [--board]
--board: two frames per shot -> board.json."""
import copy, json, math, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

# Brian keeps his cap, hair and jacket: red shorts, then the white pants, then what is left of them
def brian_in(legs):
    c = copy.deepcopy(studio["brian"]); c["outfit"]["legs"] = {"shoes": "#fbf3e6", "shoeStripes": ["#521179", "#fcaa00"], **legs}; return c
cast = {"brian": brian_in({"color": "#d2383e", "length": 0.42}), "brianPants": brian_in({"color": "#f4f2ec"}),
        "brianRagged": brian_in({"color": "#e2ddd0", "length": 0.5, "ragged": True}), "nana": studio["nana"], "josh": studio["josh"]}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

SKY = {"sky": {"top": "#6f9fd8", "horizon": "#c4daf0", "gradientHeight": 0.3, "haze": "#d8e6f4", "hazeHeight": 0.035,
               "cloudLight": "#ffffff", "cloudDark": "#b4bfd2", "cloudCover": 0.52, "cloudScale": 1.3, "cloudSeed": 7}}

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": [round(v, 2) for v in pos], "target": [round(v, 2) for v in target], **({"ease": ease} if ease else {})}
def A(f, pos, rot=0, ease=None): return {"f": f, "pos": pos, "rot": [rot, 0, 0], **({"ease": ease} if ease else {})}
def cam(keys, fov=46, **kw): return {"fov": fov, "keys": keys, **kw}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def clips(*pairs): return [{"clip": c, "at": -10 if t == 0 and c != "fallSit" else t} for c, t in pairs]   # a pose that opens a shot is already held
def who(character, pos, yaw, cl, fc=(), **kw):
    a = {"character": character, "pos": [round(pos[0], 2), round(pos[1], 2)], "yaw": yaw, "clips": clips(*cl), **kw}
    if fc: a["faces"] = faces(*fc)
    return a
def P(f, x, z, y=None): return {"f": f, "pos": [round(x, 2), round(z, 2)], **({"y": y} if y is not None else {})}
def path(character, keys, yaw, cl, fc=(), **kw):
    a = who(character, keys[0]["pos"], yaw, cl, fc, **kw); a["path"] = keys; return a
def tracks(*paths): return [{"type": "tireTracks", "keys": [{"f": k["f"], "pos": k["pos"]} for k in p]} for p in paths]
def old(p): return [{"f": i - len(p) - 1, "pos": k["pos"]} for i, k in enumerate(p)]   # already on the ground
def chips(p, f0, f1, rate=6, power=1.0): return {"type": "woodChips", "keys": p, "f0": f0, "f1": f1, "rate": rate, "power": power}
def puffs(p, f0, f1, rate=1.0, **kw): return {"type": "puffs", "keys": p, "f0": f0, "f1": f1, "rate": rate, **kw}
def shot(id, frames, actors, camera, vfx=(), focus=(0, 1, 1), extent=14, **kw):
    s = {"id": id, "frames": frames, "set": "playground", "look": "DAY_SUN", "lookOverrides": SKY, "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": list(vfx), "motionBlur": "off"}
    s.update(kw); return s

shots = []

# 1. the original: off the swing, a front flip, legs first into the pants they hold open
SIDE = 2.7
holders = lambda cheer: [who("nana", [-SIDE, 0], 90, [("holdPants", 0), ("cheerLoop", cheer)], [(0, "determined"), (30, "surprised"), (cheer, "happyArcs")]),
                         who("josh", [SIDE, 0], -90, [("holdPants", 0), ("cheerLoop", cheer + 3)], [(0, "determined"), (30, "amazed"), (cheer, "laugh")])]
GONE = [0, -300, 0]
seat = who("brian", [0, 0], 0, [("sitRide", 0)], [(0, "cocky")], attach={"to": "seat", "offset": [0, -1.9, 0],
           "keys": [A(0, [0, 0, 0]), A(22, [0, 0, 0]), A(22.5, GONE)]})
air = who("brian", [0, 0], 0, [("flipTuck", 22)], [(0, "determined")], attach={"to": "world", "offset": [0, -2.8, 0], "keys": [
    A(0, GONE), A(22, GONE), A(22.5, [-1.5, 6.6, -7.3]), A(33, [-0.8, 10.8, -4.0], 175, "easeOutSine"), A(42, [-0.2, 8.6, -1.2], 330, "easeInOutSine"),
    A(48, [0, 3.9, 0], 360, "easeInQuad"), A(48.5, GONE, 360)]})
landed = path("brianPants", [P(0, 0, 0, -300), P(47.5, 0, 0, -300), P(48, 0, 0, 1.0), P(52, 0, 0, 0), P(72, 0, 0, 0)], 0,
              [("armsUp", 48)], [(48, "amazed"), (56, "laugh")])
shots.append(shot("s1_jump", 72, holders(52) + [seat, air, landed],
    cam([C(0, [0, 6, 21], [-0.5, 4.6, -5]), C(30, [0, 6, 20], [-0.3, 5.6, -3], "easeInOutSine"), C(52, [0, 5.0, 17], [0, 3.6, 0], "easeInOutSine"), C(71, [0, 4.6, 15.5], [0, 3.3, 0])], 46),
    [{"type": "worldAnchor"}, {"type": "swingSeat", "pos": [-1.5, 13, -14], "keys": [K(0, -34), K(10, 0, "easeInSine"), K(22, 42, "easeOutSine"), K(34, -20, "easeInOutSine"), K(50, 24, "easeInOutSine"), K(72, -14, "easeInOutSine")]},
     {"type": "openPants", "pos": [0, 3.0, 0], "until": 48}, puffs([P(0, 0, 0), P(60, 0, 0)], 50, 56, 2.5, size=1.4, rise=0.5, spread=1.8)],
    focus=(0, 2, -4), extent=20, setParams={"skipSeats": [1]}))

# 2. still faithful: a wobble, down on the seat of the pants, clapping and smiling at the lens
fall = [P(0, 0, 0), P(5, -0.1, 0.3), P(16, 0.2, 1.5), P(48, 0.2, 1.5)]
shots.append(shot("s2_sit", 46, [
    path("brianPants", fall, -48, [("fallSit", 0), ("sitClap", 24), ("lookCam", 24)], [(0, "surprised"), (18, "surprised"), (24, "laugh")]),
    who("nana", [-3.9, -2.2], 40, [("cheerLoop", 0), ("clap", 18)], [(0, "happyArcs")]), who("josh", [3.8, -2.6], -35, [("cheerLoop", 0), ("clap", 22)], [(0, "laugh")])],
    cam([C(0, [0, 5.4, 16], [0, 2.8, 0.5]), C(20, [0, 4.6, 13.5], [-0.2, 1.9, 1.6], "easeInOutSine"), C(45, [0, 3.9, 11.5], [-0.4, 1.8, 1.8], "easeOutSine")], 44,
        shake=[{"f0": 16, "f1": 24, "ampDeg": [0.7, 0.7], "mode": "random", "decay": 0.7}]),
    [chips([P(0, 0.2, 1.5), P(30, 0.2, 1.5)], 15, 18, 14, 0.75), puffs([P(0, 0.2, 1.5), P(30, 0.2, 1.5)], 15, 19, 3, size=1.8, rise=0.7, spread=1.5)]))

# 3. the hands find a wheel: the engine starts
spot = [P(0, 0.2, 1.5), P(44, 0.2, 1.5)]
shots.append(shot("s3_wheel", 44, [
    path("brianPants", spot, -28, [("sitClap", 0), ("sitWheel", 9), ("lookCam", 0)], [(0, "laugh"), (9, "surprised"), (17, "determined"), (30, "cocky")]),
    who("nana", [-4.6, -3.5], 35, [("rest", 0)], [(0, "happyArcs"), (16, "surprised")]), who("josh", [4.6, -3.5], -35, [("rest", 0)], [(0, "laugh"), (20, "thinking")])],
    cam([C(0, [1.6, 3.6, 12], [-0.1, 2.0, 2.0]), C(43, [1.3, 3.2, 10.2], [-0.2, 2.0, 2.2], "easeInOutSine")], 38,
        shake=[{"f0": 12, "f1": 43, "ampDeg": [0.22, 0.22], "mode": "random"}]),
    [puffs([P(0, 0.9, 0.3), P(44, 0.9, 0.3)], 12, 44, 0.7, size=1.5, rise=1.5, life=20, y=0.6, spread=0.5)]))

# 4. burnout: round and round, chips everywhere
def circle(f0, f1, cx, cz, r, t0, turns):
    out = []
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / (f1 - f0); u = u * u * (1.6 - 0.6 * u)   # it winds up
        t = t0 + turns * 2 * math.pi * u
        out.append((f, cx + r * math.sin(t), cz + r * math.cos(t), math.degrees(t) + 90 + 38))
    return out
donut = circle(0, 42, 0.0, 0.6, 2.0, -0.4, 1.7)
dpath = [P(f, x, z) for f, x, z, _ in donut]
spin = path("brianPants", dpath, 0, [("sitWheel", 0)], [(0, "cocky"), (20, "laugh")])
del spin["yaw"]; spin["yawKeys"] = [K(f, round(y, 1)) for f, _, _, y in donut]
shots.append(shot("s4_burnout", 42, [spin,
    who("nana", [-4.6, -3.6], 40, [("startle", 4)], [(0, "surprised")]), who("josh", [4.6, -3.8], -40, [("scared", 8)], [(0, "surprised")])],
    cam([C(0, [0, 8.6, 15.5], [0, 1.0, 0.7]), C(41, [1.2, 7.6, 14], [0, 1.1, 0.8], "easeInOutSine")], 42,
        shake=[{"f0": 0, "f1": 41, "ampDeg": [0.3, 0.3], "mode": "random"}]),
    tracks(dpath) + [chips(dpath, 2, 42, 5, 1.05), puffs(dpath, 2, 42, 0.9, size=1.6, rise=1.0, life=20, opacity=0.35)]))

# 5. a drive round the yard: two tracks, the foot is the turn signal, the nose is the horn
drive = [P(0, 8.0, -3.2), P(16, 4.9, -0.4), P(34, 2.0, 1.4), P(52, -0.8, 2.3), P(68, -3.3, 2.6)]
def follow(f, x, z, o=(-0.6, 4.6, 10.8), up=1.6): return C(f, [x + o[0], o[1], z + o[2]], [x, up, z])
drv = path("brianPants", drive, -62, [("sitWheel", 0), ("lookCamFar", 0), ("sitSignal", 14), ("sitWheel", 38), ("sitHonk", 44), ("sitWheel", 60)],
           [(0, "cocky"), (16, "confident"), (44, "playful"), (50, "laugh"), (60, "cocky")])
del drv["yaw"]; drv["yawKeys"] = [K(0, -48), K(16, -55), K(34, -65), K(52, -78), K(68, -84)]
def left_foot(f, x, z, yaw):   # where the raised left foot is
    a = math.radians(yaw); return P(f, x + 2.0 * math.sin(a) + 0.45 * math.cos(a), z + 2.0 * math.cos(a) - 0.45 * math.sin(a))
blink = [left_foot(0, 8.0, -3.2, -48), left_foot(16, 4.9, -0.4, -55), left_foot(34, 2.0, 1.4, -65), left_foot(52, -0.8, 2.3, -78)]
shots.append(shot("s5_drive", 68, [drv,
    who("nana", [-6.5, -5.5], 25, [("rest", 0)], [(0, "surprised")]), who("josh", [5.5, -6.0], -20, [("facepalm", 30)], [(0, "thinking")])],
    cam([follow(f, x, z) for f, x, z in ((0, 7.4, -2.6), (16, 4.9, -0.4), (34, 2.0, 1.4), (52, -0.8, 2.3), (67, -3.1, 2.6))], 40),
    tracks(drive) + [{"type": "blinker", "keys": blink, "f0": 17, "f1": 37, "y": 1.75}, chips(drive, 0, 68, 1.6, 0.55), puffs([P(k["f"], k["pos"][0] + 0.9, k["pos"][1] - 0.5) for k in drive], 0, 68, 0.6, size=1.2, rise=1.0, life=20, opacity=0.45)],
    focus=(1, 1, 0), extent=18))

# 6. reverse: an arm on the seat that is not there, a look back, and Nana has to jump
back = [P(0, 2.6, 2.0), P(10, 2.2, 2.0), P(44, -1.3, 2.2), P(56, -1.5, 2.2)]
shots.append(shot("s6_reverse", 56, [
    path("brianPants", back, 76, [("sitWheel", 0), ("sitReverse", 4)], [(0, "thinking"), (8, "confident"), (40, "surprised")]),
    path("nana", [P(0, -3.3, 2.0), P(30, -3.3, 2.0), P(36, -4.4, 0.9, 1.6), P(42, -5.0, 0.2, 0.0), P(56, -5.0, 0.2, 0.0)], 62,
         [("rest", 0), ("startle", 28)], [(0, "neutralTalk"), (28, "scream")]),
    who("josh", [3.6, -5.0], -20, [("laughBelly", 30)], [(0, "surprised"), (30, "laugh")])],
    cam([C(0, [0.6, 5.0, 15.8], [0.6, 2.2, 1.6]), C(55, [-0.9, 4.6, 14.5], [-1.4, 2.2, 1.6], "easeInOutSine")], 46),
    tracks(old(drive), back) + [puffs([P(k["f"], k["pos"][0] + 1.2, k["pos"][1]) for k in back], 8, 44, 0.5, size=1.0, rise=0.8, life=18, opacity=0.4)],
    extent=16))

# 7. brake: he comes skidding at the lens and stops dead
brake = [P(0, -2.6, -10.0), P(6, -1.4, -5.6), P(12, -0.2, -1.2), P(17, 0.4, 1.7), P(22, 0.2, 3.3), P(27, 0.0, 4.0), P(38, 0.0, 4.0)]
brk = path("brianPants", brake, 0, [("sitWheel", 0), ("sitRest", 30)], [(0, "determined"), (14, "grittedAngry"), (28, "smug")])
del brk["yaw"]; brk["yawKeys"] = [K(0, 20), K(12, 8), K(19, -48, "easeInOutSine"), K(27, -22, "easeOutSine")]
shots.append(shot("s7_brake", 38, [brk, who("nana", [-6.5, -4.0], 35, [("rest", 0)], [(0, "surprised")]), who("josh", [6.0, -4.5], -35, [("rest", 0)], [(0, "surprised")])],
    cam([C(0, [0.8, 4.6, 16.5], [-0.6, 1.8, -1.5]), C(27, [0.6, 3.9, 14.5], [0, 1.6, 3.4], "easeOutSine"), C(37, [0.5, 3.8, 14.0], [0, 1.6, 3.8])], 42,
        shake=[{"f0": 18, "f1": 32, "ampDeg": [1.0, 1.0], "mode": "random", "decay": 0.82}]),
    tracks(brake[:6]) + [chips(brake, 14, 27, 9, 0.9), puffs(brake, 13, 30, 2.6, size=2.2, rise=1.4, life=22, opacity=0.6, spread=1.4)],
    focus=(0, 1, 0), extent=16))

# 8. what is left of the pants
here = [P(0, 0.0, 4.0), P(40, 0.0, 4.0)]
left = tracks(old(brake[:6])) + [{"type": "scraps", "spots": [[1.3, 2.4, 0.5], [-1.3, 0.6, 2.1], [1.5, -0.8, 1.2], [-2.6, 5.6, 0.9]]}]
shots.append(shot("s8_legs", 36, [path("brianRagged", here, -52, [("sitRest", 0)], [(0, "smug")])],
    cam([C(0, [1.0, 7.0, 12.4], [-0.8, 0.6, 4.3]), C(35, [0.5, 6.0, 11.2], [-1.0, 0.7, 4.6], "easeInOutSine")], 38),
    left + [puffs([P(0, -1.0, 4.6), P(36, -1.0, 4.6)], -20, 30, 0.8, size=0.9, rise=2.6, life=30, opacity=0.7, color="#8d8880", y=0.8, spread=0.9)],
    focus=(0, 1, 4), extent=10))

# 9. he looks down, then at us
shots.append(shot("s9_face", 58, [path("brianRagged", [P(0, 0.0, 4.0), P(58, 0.0, 4.0)], -10, [("sitRest", 0), ("sitLookDown", 6), ("sitLookUp", 30)],
                                       [(0, "smug"), (12, "surprised"), (30, "hollowShock")])],
    cam([C(0, [0.7, 3.4, 13.2], [0.0, 2.15, 4.1]), C(30, [0.5, 3.2, 12.4], [0.0, 2.25, 4.1], "easeInOutSine"), C(40, [0.3, 3.0, 11.0], [0.0, 2.35, 4.1], "easeOutCubic"), C(57, [0.3, 3.0, 10.8], [0.0, 2.35, 4.1])], 32),
    left + [puffs([P(0, -0.9, 3.0), P(58, -0.9, 3.0)], -20, 55, 0.35, size=1.3, rise=3.0, life=34, opacity=0.4, color="#9a958c")],
    focus=(0, 2, 4), extent=10))

mode = "board" if "--board" in sys.argv else "final"
def tile(i, f, name):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name; return t
out = [tile(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.3, 0.85)] + [tile(0, 30, "x_flip1"), tile(0, 38, "x_flip2"), tile(0, 45, "x_flip3"), tile(4, 24, "x_signal"), tile(4, 47, "x_honk"), tile(0, 49, "x_land")] if mode == "board" else shots
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "car-walk_roblox_audio.wav")):
    doc["audio"] = "car-walk_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {sum(s['frames'] for s in out)} frames = {sum(s['frames'] for s in out)/30:.2f} s")
t = 0
for s in shots: print(f"  {s['id']}: {t/30:.2f}"); t += s["frames"]
