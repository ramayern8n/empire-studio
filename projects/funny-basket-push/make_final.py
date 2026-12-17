"""funny-basket-push "Brian becomes the ball", Roblox part (720x1280, no captions).
usage: python -I projects/funny-basket-push/make_final.py --sheet   (8 review tiles -> sheet.json)
The timed shots are written after the sheet is approved."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

def player(skin, hair, color, shirt, number, shorts):
    return {"model": "detailed", "skin": skin, "hair": {"style": hair, "color": color},
            "outfit": {"torso": {"kind": "plain", "color": shirt, "number": number}, "legs": {"color": shorts, "length": 0.5, "shoes": "#f2f2f4"}}}

brian = json.loads(json.dumps(studio["brian"]))
brian["accessories"] = {"wristbands": "#e8313c"}
cast = {
    "brian": brian,
    "bigBob": {"model": "detailed", "build": "big", "skin": "#ffc29a", "hair": {"style": "crop", "color": "#a9522a"},
               "outfit": {"torso": {"kind": "plain", "color": "#f4f4f2", "number": "23"}, "sleeves": {"color": "#f4f4f2", "length": 0.42},
                          "legs": {"color": "#17171d", "shoes": "#f6f6f8"}},
               "accessories": {"headband": "#e8313c", "wristbands": "#e8313c"}},
    "blueA": player("#8a5a3a", "tufts", "#17120f", "#2f7fe0", "13", "#2f7fe0"),
    "blueB": player("#c98f66", "spikyTop", "#1c1410", "#2f7fe0", "11", "#2f7fe0"),
    "blueC": player("#5a3426", "bald", "#17120f", "#2f7fe0", "5", "#2f7fe0"),
    "whiteA": player("#f0d2b4", "curly", "#3a2418", "#f4f4f2", "10", "#1c1c24"),
    "whiteB": player("#d7a07c", "messy", "#17120f", "#f4f4f2", "4", "#1c1c24"),
}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "GYM_DAY"
RIM = [0, 8.4, -11.6]

def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def cam(pos, target, fov=47): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def who(c, pos, clip=None, face="neutralTalk", yaw=0, y=0, **kw):
    a = {"character": c, "pos": pos, "yaw": yaw, "faces": faces((0, face)), "blink": False, **kw}
    if clip: a["clips"] = [{"clip": clip, "at": -20}]
    if y: a["y"] = y; a["contactShadow"] = 0
    return a
def hoop(**kw): return {"type": "hoop", "pos": RIM, **kw}
def ball(pos): return {"type": "basketball", "keys": [{"f": 0, "pos": pos}]}
def shot(id, actors, camera, vfx=None, focus=(0, 2, 0), extent=16):
    return {"id": id, "frames": 1, "startAt": 30, "set": "gym", "look": LOOK,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx or [hoop()]}

# players along the back, as in the real clip
BACK = [who("blueA", [-6.2, -10.5], "armsWide", "bigHappy", yaw=20), who("blueB", [-3.4, -11.8], None, "neutralTalk", yaw=8),
        who("whiteA", [3.6, -10.8], None, "surprised", yaw=-12), who("blueC", [6.0, -9.2], "armsWide", "laugh", yaw=-30),
        who("whiteB", [-9.0, -7.0], None, "neutralTalk", yaw=55)]

tiles = [
    shot("set_wide", [who("bigBob", [2.3, 1.0], "shootUp", "determined", yaw=180), who("brian", [-3.0, -3.0], "armsWide", "bigHappy", yaw=60), *BACK],
         cam([0.6, 6.2, 19.5], [0, 5.0, -3]), [hoop(), ball([1.2, 9.2, -4.0])], focus=(0, 0, -5), extent=24),
    shot("bob_front", [who("bigBob", [0, 0], None, "bigHappy")], cam([0.2, 4.2, 13.5], [0, 3.0, 0], 36)),
    shot("bob_side", [who("bigBob", [0, 0], None, "smug", yaw=55)], cam([0.2, 4.2, 14.5], [0, 3.0, 0], 36)),
    shot("bob_back", [who("bigBob", [0, 0], "shootUp", "determined", yaw=180)], cam([1.6, 4.8, 13.5], [0, 3.7, 0], 38)),
    shot("bob_face", [who("bigBob", [0, 0], None, "laugh", yaw=8)], cam([0.5, 5.1, 7.4], [0, 4.6, 0], 34)),
    shot("pair", [who("bigBob", [1.6, 0], None, "smug", yaw=-18), who("brian", [-1.6, 0.2], None, "bigHappy", yaw=18)], cam([0, 4.4, 17], [0, 3.1, 0], 34)),
    shot("hoop", [], cam([3.4, 7.2, -3.4], [0, 8.7, -11.8], 44), [hoop(), ball([0.4, 9.6, -11.2])], focus=(0, 2, -11), extent=10),
    shot("stuck", [who("brian", [0, -11.6], "stuckNet", "hollowShock", y=5.9)], cam([2.6, 9.6, -2.6], [0, 8.6, -11.6], 40), [hoop(bulge=[{"f": 0, "v": 1}])], focus=(0, 2, -11), extent=10),
]

# ---------------------------------------------------------------- the timed shots (30 fps)
import math
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def B(f, pos, arc=0, spin=0, ease=None): return {"f": f, "pos": pos, "arc": arc, "spin": spin, **({"ease": ease} if ease else {})}
def jolt(f, a=0.8, n=7): return {"f0": f, "f1": f + n, "ampDeg": [a * 0.4, a], "mode": "alt", "decay": 0.7}
def move(keys, fov=47, shake=None): return {"fov": fov, "keys": keys, **({"shake": shake} if shake else {})}
def act(c, pos, clips, fs, y=None, yaw=None, path=None, **kw):
    a = {"character": c, "pos": pos, "clips": [{"clip": n, "at": at} for n, at in clips], "faces": faces(*fs), "blink": False, **kw}
    if yaw is not None: a["yaw"] = yaw
    if path: a["path"] = [{"f": f, "pos": [x, z], "y": yy} for f, x, z, yy in path]
    if y is not None: a["y"] = y
    if (y or 0) != 0 or path: a["contactShadow"] = 0
    return a
def timed(id, frames, actors, camera, vfx, focus=(0, 2, 0), extent=16, **kw):
    s = {"id": id, "frames": frames, "set": "gym", "look": LOOK, "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": vfx}
    s.update(kw); return s

def fans(at=None, names=("blueA", "blueB", "whiteA", "blueC", "whiteB")):
    spots = {"blueA": ([-6.2, -10.5], 20), "blueB": ([-3.4, -11.8], 8), "whiteA": ([3.6, -10.8], -12), "blueC": ([6.0, -9.2], -30), "whiteB": ([-8.2, -6.0], 55)}
    out = []
    for i, n in enumerate(names):
        pos, yaw = spots[n]
        clips = [("rest", -10)] + ([("armsWide" if i % 2 else "armsUp", at + i)] if at is not None else [])
        out.append(act(n, pos, clips, [(0, "neutralTalk")] + ([(at + i, "bigHappy" if i % 2 else "laugh")] if at is not None else []), yaw=yaw))
    return out

shots = []
# 1. as the real clip: seen from the sideline, Big Bob shoots, swish
flight = [B(0, [-2.05, 4.3, 0.55]), B(12, [-2.05, 4.2, 0.55]), B(19, [-1.95, 6.5, 0.1], spin=0.3, ease="easeInQuad"),
          B(42, [0, 9.4, -11.6], arc=3.3, spin=2.6), B(48, [0, 7.0, -11.6], spin=3, ease="easeInQuad"), B(57, [0.2, 0.55, -11.2], spin=3.3, ease="easeInQuad"), B(59, [0.3, 1.1, -11.0], spin=3.4)]
shots.append(timed("s1_shot", 60,
    [act("bigBob", [-2.2, 1.5], [("bbHold", -10), ("shootUp", 13)], [(0, "determined"), (43, "bigHappy")], yaw=170),
     act("brian", [3.3, -1.8], [("rest", -10), ("armsWide", 46)], [(0, "neutralTalk"), (44, "laugh")], yaw=-48), *fans(at=44)],
    move([C(0, [0.6, 6.2, 19.8], [0, 5.0, -3]), C(19, [0.55, 6.15, 19.2], [0, 5.3, -3]), C(59, [0.4, 6.0, 17.4], [0, 5.5, -3], "easeInOutSine")]),
    [hoop(swish=[43], shake=[{"f": 43, "amp": 0.5}]), {"type": "basketball", "keys": flight}], focus=(0, 0, -4), extent=24))
# 2. he sees Brian, opens his arms and charges: the floor shakes
run = act("bigBob", [-6.4, 2.0], [("armsWide", -8), ("runLeaning", 13)], [(0, "bigHappy"), (13, "laugh")], path=[(0, -6.4, 2.0, 0), (13, -6.4, 2.0, 0), (53, -0.5, 2.0, 0)], yawKeys=[K(0, 40), K(8, 40), K(16, 90, "easeInOutSine")])
run["contactShadow"] = 0.7
shots.append(timed("s2_charge", 54, [run, *fans(at=-10, names=("blueB", "blueA"))],
    move([C(0, [5.4, 2.3, 9.8], [-4.6, 3.6, 1.4]), C(13, [5.4, 2.3, 9.8], [-4.6, 3.6, 1.4]), C(53, [5.8, 2.3, 11.0], [-0.5, 3.5, 2.0], "easeInOutSine")],
         shake=[jolt(20, 0.5), jolt(28, 0.7), jolt(36, 0.9), jolt(44, 1.2)]),
    [hoop()], focus=(-3, 0, 2), extent=14, motionBlur="off"))
# 3a. Brian, arms open and happy; then he understands
shots.append(timed("s3a_face", 27, [act("brian", [3.0, 2.0], [("armsWide", -10)], [(0, "bigHappy"), (9, "mouthSmall"), (15, "surprised")], yaw=-28)],
    move([C(0, [0.4, 4.9, 9.4], [2.95, 4.55, 2.0]), C(14, [0.55, 4.9, 9.0], [2.95, 4.6, 2.0]), C(19, [1.1, 4.85, 7.6], [2.95, 4.65, 2.0], "easeOutCubic"), C(26, [1.15, 4.85, 7.5], [2.95, 4.65, 2.0])], 32, shake=[jolt(3, 0.5), jolt(12, 0.8), jolt(21, 1.0)]),
    [hoop()], focus=(3, 0, 2), extent=8, motionBlur="off"))
# 3b. the jump, in slow motion, belly first
shots.append(timed("s3b_jump", 33, [
    act("bigBob", [-2.7, 2.0], [("armsWide", -10), ("bellyBump", 0)], [(0, "laugh")], yaw=90, path=[(0, -2.7, 2.0, 0.0), (6, -2.1, 2.0, 1.0), (14, -1.2, 2.0, 1.9), (24, -0.2, 2.0, 2.3), (32, 0.6, 2.0, 2.2)]),
    act("brian", [3.0, 2.0], [("armsWide", -10)], [(0, "surprised"), (18, "noScream")], yaw=-52)],
    move([C(0, [0.6, 3.0, 17.8], [0.1, 4.2, 2.0]), C(32, [1.0, 3.2, 16.4], [0.9, 4.4, 2.0], "easeInOutSine")], 47),
    [hoop()], focus=(0, 0, 2), extent=12, motionBlur="off"))
# 4. BOOM: a short freeze on contact, then Brian is launched
fly = [(0, 3.0, 2.0, 0.0), (5, 3.0, 2.0, 0.0), (8, 3.25, 2.0, 0.1), (11, 4.3, 2.0, 1.2), (17, 6.8, 2.0, 2.9), (23, 9.3, 2.0, 3.9), (29, 11.8, 2.0, 4.2)]
shots.append(timed("s4_boom", 30, [
    act("bigBob", [0.7, 2.0], [("bellyBump", -20)], [(0, "laugh"), (16, "bigHappy")], yaw=90, path=[(0, 0.7, 2.0, 2.2), (4, 1.55, 2.0, 1.9), (8, 1.75, 2.0, 1.6), (17, 2.2, 2.0, 0.0), (29, 2.3, 2.0, 0.0)]),
    act("brian", [3.0, 2.0], [("armsWide", -20), ("dropFlail", 5)], [(0, "noScream"), (4, "hollowShock")], yaw=-70, path=fly, pitchKeys=[K(0, 0), K(8, 0), K(29, -330)])],
    move([C(0, [2.4, 3.9, 17.0], [2.4, 3.9, 2.0]), C(8, [2.4, 3.9, 16.2], [2.6, 3.9, 2.0], "easeOutCubic"), C(12, [3.2, 4.0, 17.0], [4.0, 4.3, 2.0]), C(17, [4.8, 4.4, 17.4], [6.0, 5.3, 2.0]), C(23, [6.6, 4.8, 17.8], [8.2, 6.0, 2.0]), C(29, [8.2, 5.0, 18.2], [10.2, 6.3, 2.0])], 44, shake=[jolt(5, 2.2, 12)]),
    [hoop(), {"type": "popFlash", "pos": [2.65, 3.7, 3.2], "t0": 5, "size": 1.5}], focus=(4, 0, 2), extent=16, motionBlur="off"))
# 5. he is the ball now: three bounces across the court, players leap out of the way
def arcs(pts, top):   # pts = bounce points (f, x, z, y); between them a parabola `top` studs high
    out = []
    for (f0, x0, z0, y0), (f1, x1, z1, y1), h in zip(pts, pts[1:], top):
        for f in range(f0, f1):
            u = (f - f0) / (f1 - f0)
            out.append((f, round(x0 + (x1 - x0) * u, 3), round(z0 + (z1 - z0) * u, 3), round(y0 + (y1 - y0) * u + h * 4 * u * (1 - u), 3)))
    out.append(pts[-1]); return out
hops = [(0, 7.6, 3.2, 3.6), (10, 5.2, 1.0, -0.9), (28, 2.8, -2.4, -0.9), (45, 1.2, -5.6, -0.9), (59, 0.4, -8.4, 4.4)]
ball_path = arcs(hops, [0.4, 3.4, 3.0, 0.8])
track = [C(f, [x + 3.6, max(y, 0) * 0.35 + 5.4, z + 11.5], [x - 0.2, max(y, 0) * 0.45 + 2.6, z]) for f, x, z, y in ((0, 7.0, 2.8, 3.0), (10, 5.2, 1.0, -0.9), (19, 4.0, -0.7, 2.4), (28, 2.8, -2.4, -0.9), (37, 2.0, -4.0, 2.0), (45, 1.2, -5.6, -0.9), (59, 0.4, -8.6, 7.0))]
shots.append(timed("s5_bounce", 60, [
    act("brian", [7.6, 3.2], [("ballCurl", -20)], [(0, "hollowShock"), (10, "noScream"), (14, "hollowShock"), (28, "noScream"), (32, "hollowShock"), (45, "noScream"), (49, "hollowShock")], path=ball_path, yaw=-35, pitchKeys=[K(0, 0), K(59, 1350)]),
    act("whiteA", [0.4, -2.6], [("rest", -10), ("dropFlail", 16)], [(0, "neutralTalk"), (14, "surprised")], yaw=20, path=[(0, 0.4, -2.6, 0), (18, 0.4, -2.6, 0), (24, -1.0, -2.6, 1.5), (30, -2.2, -2.6, 0), (59, -2.2, -2.6, 0)]),
    act("blueB", [3.4, -6.4], [("rest", -10), ("dropFlail", 32)], [(0, "neutralTalk"), (30, "surprised")], yaw=25, path=[(0, 3.4, -6.4, 0), (34, 3.4, -6.4, 0), (40, 4.8, -6.4, 1.4), (46, 6.0, -6.4, 0), (59, 6.0, -6.4, 0)]),
    *fans(at=-10, names=("blueA", "blueC"))],
    move(track, 47, shake=[jolt(10, 1.0), jolt(28, 1.0), jolt(45, 1.0)]),
    [hoop()], focus=(3, 0, -3), extent=20, motionBlur="off"))
# 6. off the board, round the rim, a long pause... and in
rim = [(0, 0.5, -8.2, 4.6), (4, 0.4, -10.2, 7.2), (9, 0.2, -12.3, 7.4)]
for f in range(10, 37):   # round the rim, slowing down
    u = (f - 9) / 27; a = -math.pi / 2 + (1 - (1 - u) ** 2) * math.pi * 3
    rim.append((f, round(math.cos(a) * 1.05, 3), round(-11.6 + math.sin(a) * 1.05, 3), round(6.35 + 0.14 * abs(math.sin(f * 1.1)) * (1 - u), 3)))
rim += [(40, 0.0, -10.55, 6.1), (43, 0.0, -10.7, 6.1), (48, 0.0, -11.6, 5.7), (51, 0.0, -11.6, 6.05), (53, 0.0, -11.6, 5.9)]
shots.append(timed("s6_rim", 54, [
    act("brian", [0.5, -8.2], [("ballCurl", -20), ("stuckNet", 43)], [(0, "hollowShock"), (9, "noScream"), (14, "hollowShock"), (48, "surprised")], path=rim,
        yawKeys=[K(0, -35), K(36, 720, "easeOutQuad"), K(53, 720)], pitchKeys=[K(0, 1350), K(9, 1500), K(36, 2120, "easeOutQuad"), K(43, 2145), K(48, 2160)])],
    move([C(0, [5.4, 6.4, 0.2], [0.1, 8.0, -11.2]), C(12, [4.9, 6.8, -0.6], [0, 8.9, -11.6], "easeOutCubic"), C(40, [3.9, 7.6, -1.8], [0, 8.9, -11.6]), C(53, [3.2, 8.4, -2.0], [0, 8.6, -11.6], "easeInOutSine")], 44, shake=[jolt(9, 1.3, 9), jolt(48, 0.9)]),
    [hoop(shake=[{"f": 9, "amp": 1.8}, {"f": 47, "amp": 1.3}], bulge=[K(0, 0), K(43, 0), K(50, 1)], swish=[45])], focus=(0, 2, -11), extent=12, motionBlur="off"))
# 7. he hangs there, high up; down below Big Bob celebrates... and starts running to him
shots.append(timed("s7_below", 42, [
    act("brian", [0.0, -11.6], [("stuckNet", -10), ("lookDownSlow", 2)], [(0, "surprised")], y=5.9, yaw=20),
    act("bigBob", [-0.3, -2.8], [("armsUp", -6), ("runLeaning", 20)], [(0, "laugh")], path=[(0, -0.3, -2.8, 0), (5, -0.3, -2.8, 1.3), (10, -0.3, -2.8, 0), (14, -0.3, -2.8, 0.9), (19, -0.3, -2.8, 0), (41, -0.9, -8.6, 0)], yaw=180, yawKeys=[K(0, 40), K(14, 40), K(21, 186, "easeInOutSine")]),
    *fans(at=-10, names=("blueA", "blueB"))],
    move([C(0, [5.6, 5.4, 7.2], [-0.5, 5.4, -8.0]), C(41, [5.0, 5.0, 5.4], [-0.6, 5.7, -9.0], "easeInOutSine")], 47, shake=[jolt(10, 0.6), jolt(19, 0.6), jolt(28, 0.8), jolt(36, 1.0)]),
    [hoop(bulge=[K(0, 1)])], focus=(-0.5, 2, -7), extent=16, motionBlur="off"))
# 8. held close-up: the steps are coming and he cannot get out
STEPS = [6, 18, 30, 41, 50]
bob_y = [(0, 0.0, -11.6, 5.9)]
for i, f in enumerate(STEPS): bob_y += [(f - 1, 0.0, -11.6, 5.9), (f + 1, 0.0, -11.6, 5.9 + 0.07 + 0.025 * i), (f + 5, 0.0, -11.6, 5.9)]
bob_y += [(61, 0.0, -11.6, 5.9)]
shots.append(timed("s8_close", 60, [
    act("brian", [0.0, -11.6], [("stuckNet", -10), ("sitLookDown", 6), ("sitLookUp", 33)], [(0, "mouthSmall"), (10, "trembling"), (34, "surprised")], path=bob_y, yaw=0)],
    move([C(0, [0.9, 10.1, -4.6], [0, 9.75, -11.6]), C(33, [0.75, 10.05, -5.0], [0, 9.8, -11.6]), C(39, [0.5, 10.0, -6.1], [0, 9.95, -11.6], "easeOutCubic"), C(59, [0.45, 10.0, -6.5], [0, 9.95, -11.6])], 40,
         shake=[jolt(f, 0.3 + 0.18 * i) for i, f in enumerate(STEPS)]),
    [hoop(bulge=[K(0, 1)], shake=[{"f": f, "amp": 0.35 + 0.25 * i} for i, f in enumerate(STEPS)])], focus=(0, 2, -11), extent=8, motionBlur="off"))

def reel(list_, audio=None):
    out = {"captions": [], "shots": {"fps": 30, "width": 720, "height": 1280, "cast": cast, "shots": list_}}
    if audio: out["audio"] = audio
    return out
def save(name, data): json.dump(data, open(os.path.join(D, name), "w", encoding="utf-8")); print(name)

if "--sheet" in sys.argv:
    save("sheet.json", reel(tiles))
elif "--board" in sys.argv:
    picks = {"s1_shot": (17, 52), "s2_charge": (6, 46), "s3a_face": (4, 22), "s3b_jump": (8, 28), "s4_boom": (5, 20), "s5_bounce": (11, 37), "s6_rim": (22, 52), "s7_below": (6, 34), "s8_close": (16, 46)}
    save("board.json", reel([dict(s, id=f"{s['id']}_{f}", frames=1, startAt=f) for s in shots for f in picks[s["id"]]]))
else:
    save("final.json", reel(shots, "basket_roblox_audio.wav"))
    print("frames", sum(s["frames"] for s in shots))
