"""funny-icecream-river, Roblox part (720x1280, no captions).
usage: python -I projects/funny-icecream-river/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json.  --board: two frames per shot -> board.json.  No flag: final.json."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
cast = {"brian": studio["brian"]}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "RIVER_DAY"
WATER = -3.0

def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def cam(pos, target, fov=47): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def key(pos, rot=None): return [{"f": 0, "pos": pos, **({"rot": rot} if rot else {})}]

def brian(pos, clip, face, y=0, prop=None, yaw=0):
    a = {"character": "brian", "pos": pos, "yaw": yaw, "y": y, "clips": [{"clip": clip, "at": -10}], "faces": faces((0, face))}
    if y < -1: a["contactShadow"] = 0
    if prop: a["prop"] = prop
    return a
def carp(pos, **kw): return {"type": "carp", "keys": key(pos, kw.pop("rot", None)), "scale": 0.92, **kw}
def hand(pos, rot=None): return {"type": "povHand", "keys": key(pos, rot)}

def shot(id, actors, camera, vfx=None, focus=(0, 2, 0), extent=16):
    return {"id": id, "frames": 1, "startAt": 30, "set": "riverWalk", "look": LOOK,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx or []}

SWIM = [0, -9]                 # where Brian surfaces
def swimmer(face, clip="holdCarp"): return brian(SWIM, clip, face, y=-5.2)
FISH = [0, -4.35, -7.55]

tiles = [
    shot("set_wide", [brian([0, 1.8], "lickCone", "lick", prop="softServe")], cam([14, 9.5, 19], [-3, 1.5, -10]), focus=(0, 0, -4), extent=30),
    shot("pov_grab", [brian([0, 1.4], "lickCone", "lick", prop="softServe")], cam([2.6, 5.9, 10.4], [-0.6, 3.4, 0.5]), [hand([-0.55, 3.45, 3.5])]),
    shot("lick_close", [brian([0, 1.4], "lickCone", "lick", prop="softServe")], cam([0.4, 4.9, 8.6], [-0.4, 4.3, 1.4], 40)),
    shot("pov_throw", [], cam([1.4, 6.6, 9.5], [-0.4, 1.0, -4]),
         [{"type": "walkers"}, hand([0.5, 4.3, 3.6], [-8, 0, 0]), {"type": "softServe", "keys": key([0.5, 4.35, 3.6], [-14, 0, 10])}]),
    shot("swim", [swimmer("lick")], cam([0.5, 0.5, -0.7], [0, -1.35, -9], 45), [carp(FISH), {"type": "ripples", "pos": [0, WATER, -9], "radius": 1.7}, {"type": "ripples", "pos": [0, WATER, -7.55], "radius": 0.85}], focus=(0, -2, -9), extent=10),
    shot("fish_front", [], cam([0.2, -1.0, -3.0], [0, -1.55, -7.7], 40), [carp(FISH, lids=[{"f": 0, "v": 0.45}])], focus=(0, -2, -8), extent=8),
    shot("fish_held", [swimmer("hollowShock", "holdCarpStill")], cam([4.6, 0.2, -3.6], [0, -1.4, -8.4], 42), [carp(FISH)], focus=(0, -2, -9), extent=10),
    shot("splash", [], cam([1.5, 4.2, -0.9], [0, -1.2, -9]), [{"type": "splash", "pos": [0, WATER, -9], "at": 18, "size": 1.1}], focus=(0, -2, -9), extent=12),
]

# ---------------------------------------------------------------- the timed shots (30 fps)
def P(f, pos, rot=None, ease=None): return {"f": f, "pos": pos, **({"rot": rot} if rot else {}), **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def move(keys, fov=47, **kw): return {"fov": fov, "keys": keys, **kw}
def who(pos, clips, fs, y=0, yaw=0, **kw):
    a = {"character": "brian", "pos": pos, "yaw": yaw, "y": y, "clips": [{"clip": c, "at": at} for c, at in clips], "faces": faces(*fs), **kw}
    if y < -1: a["contactShadow"] = 0
    return a
def timed(id, frames, actors, camera, vfx, focus=(0, 2, 0), extent=16, **kw):
    s = {"id": id, "frames": frames, "set": "riverWalk", "look": LOOK, "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera, "vfx": vfx}
    s.update(kw); return s

GRIP = [-0.43, 3.61, 2.31]               # where the cone sits in Brian's hand (measured)
HOME = [0, 1.4]
WALK = {"type": "walkers"}
ring = lambda z, radius: {"type": "ripples", "pos": [0, WATER, z], "radius": radius}
def fish(keys, **kw): return {"type": "carp", "keys": keys, "scale": 0.92, **kw}
RINGS = [ring(-9, 1.7), ring(-7.55, 0.85)]

shots = []
SIDE = [1.1, 1.4]                        # between two railing posts
BACK = dict(yaw=180)                     # from the throw on he faces the river
# 1. as the real clip: Brian licks, the friend's hand creeps in and takes it; he checks his empty hand
pull = [P(0, [1.7, 3.0, 7.4]), P(14, [1.45, 3.1, 6.7]), P(30, GRIP, ease="easeInOutSine"), P(36, GRIP), P(62, [1.55, 3.4, 4.5], ease="easeInOutSine")]
shots.append(timed("s1_grab", 64, [who(HOME, [("lickCone", -10), ("checkHand", 36)], [(0, "lick"), (33, "mouthSmall"), (39, "surprised"), (58, "sad")], prop="softServe", propHideAt=36)],
    move([C(0, [2.9, 6.05, 11.0], [-0.55, 3.4, 0.6]), C(63, [2.5, 5.85, 10.1], [-0.55, 3.45, 0.6], "easeInOutSine")]),
    [{"type": "povHand", "keys": pull, "closeAt": 32}, {"type": "softServe", "keys": pull, "showFrom": 36, "scale": 0.95}, WALK]))
# 2. the throw over his head: he never leaves the frame, he turns round to watch it go
arm = [P(0, [1.55, 3.4, 4.5]), P(11, [1.5, 4.4, 5.3], [14, 0, 0], "easeInOutSine"), P(17, [-0.1, 4.8, 2.6], [-26, 0, 0], "easeInCubic"), P(22, [0.2, 3.0, 4.0], [-30, 0, 0], "easeInQuad"), P(30, [1.6, -0.6, 7.6], [-12, 0, 0]), P(50, [3.2, -4.0, 9.0], [-8, 0, 0])]
flight = arm[:3] + [P(23, [-0.6, 6.2, -0.8], [-90, 0, 20]), P(30, [-1.0, 5.4, -4.0], [-190, 0, 40]), P(37, [-1.3, 2.4, -7.2], [-280, 0, 55]), P(44, [-1.6, -3.0, -10.2], [-370, 0, 70])]
shots.append(timed("s2_throw", 56, [who(HOME, [("watchFly", 0)], [(0, "surprised"), (19, "mouthSmall"), (34, "noScream")], yawKeys=[K(0, 0), K(22, 0), K(36, 180, "easeInOutSine")])],
    move([C(0, [2.5, 5.85, 10.1], [-0.55, 3.45, 0.6]), C(17, [2.5, 6.3, 10.4], [-0.6, 4.3, -0.5], "easeInOutSine"), C(30, [4.2, 7.5, 11.2], [-0.8, 3.4, -3.0], "easeInOutSine"), C(44, [5.0, 8.0, 11.0], [-1.1, 1.6, -6.0], "easeInOutSine"), C(55, [5.0, 8.0, 10.8], [-1.1, 1.5, -6.2])]),
    [{"type": "povHand", "keys": arm, "closeAt": 0, "openAt": 17}, {"type": "softServe", "keys": flight, "hideFrom": 45, "scale": 0.95},
     {"type": "splash", "pos": [-1.6, WATER, -10.2], "at": 44, "size": 0.42}, WALK], focus=(0, 0, -5), extent=20))
# 3. NOOOO, both arms after it
shots.append(timed("s3_no", 50, [who(SIDE, [("reachOut", 0)], [(0, "noScream")], **BACK)],
    move([C(0, [5.7, 4.9, -6.8], [1.1, 3.8, 0.8]), C(8, [4.9, 4.8, -5.4], [1.1, 3.95, 0.8], "easeOutCubic"), C(49, [4.1, 4.7, -4.4], [1.1, 4.1, 0.9])], 42),
    [WALK]))
# 4. the cone bobs once, twice, and goes down
bob = [P(0, [-1.6, -2.45, -10.2], [-20, 0, 35]), P(8, [-1.6, -2.75, -10.2], [-6, 0, 22], "easeInOutSine"), P(15, [-1.6, -2.5, -10.2], [-24, 0, 30], "easeInOutSine"), P(33, [-1.6, -5.0, -10.2], [-62, 0, 55], "easeInCubic")]
shots.append(timed("s4_sink", 34, [],
    move([C(0, [0.2, -0.2, -6.4], [-1.6, -2.7, -10.2]), C(33, [-0.2, -0.5, -7.0], [-1.6, -3.0, -10.2], "easeInOutSine")], 40),
    [{"type": "softServe", "keys": bob, "scale": 0.95}, {"type": "ripples", "pos": [-1.6, WATER, -10.2], "radius": 0.5},
     {"type": "splash", "pos": [-1.6, WATER, -10.2], "at": 24, "size": 0.16}], focus=(-1.6, -3, -10), extent=8))
# 5. it builds: eyes down, the lip goes, the tears come, then the whole bawl
shots.append(timed("s5_cry", 104, [who(SIDE, [("sobHead", -10), ("bawl", 60)], [(0, "sad"), (18, "trembling"), (36, "welling"), (60, "wail")], **BACK)],
    move([C(0, [2.8, 5.3, -5.2], [1.1, 4.25, 1.4]), C(58, [2.3, 5.1, -3.9], [1.1, 4.25, 1.4], "easeInOutSine"), C(68, [2.6, 5.4, -5.9], [1.1, 4.15, 1.4], "easeOutCubic"), C(103, [2.5, 5.4, -6.3], [1.1, 4.15, 1.4])], 40),
    [{"type": "tears", "pos": [1.1, 4.62, 0.72], "yaw": 180, "from": 60}, WALK]))
# 6. a sniff, and he has made up his mind
shots.append(timed("s6_mind", 30, [who(SIDE, [("sobHead", -10), ("fists", 9)], [(0, "trembling"), (9, "determined")], **BACK)],
    move([C(0, [2.2, 5.0, -4.6], [1.1, 4.35, 1.4]), C(9, [2.2, 5.0, -4.5], [1.1, 4.35, 1.4]), C(15, [1.8, 4.8, -3.2], [1.1, 4.45, 1.4], "easeOutCubic"), C(29, [1.8, 4.8, -3.1], [1.1, 4.45, 1.4])], 40),
    [WALK]))
# 7. over the railing in slow motion, tongue first (seen from the river)
leap = [(0, 3.6, 0), (8, 2.6, 0), (14, 1.6, 1.0), (22, 0.0, 2.1), (31, -1.6, 2.5), (40, -3.3, 2.1), (48, -5.0, 0.9), (55, -6.7, -1.6), (62, -8.6, -5.4)]
shots.append(timed("s7_leap", 63, [who([0, 3.6], [("fists", -10), ("leapDive", 8)], [(0, "determined"), (9, "lick")], yaw=180,
        path=[{"f": f, "pos": [0, z], "y": y} for f, z, y in leap], pitchKeys=[K(0, 0), K(8, 8), K(22, 58), K(36, 80), K(48, 104), K(62, 142)], contactShadow=0)],
    move([C(0, [6.8, 3.0, -9.0], [0.2, 3.4, 2.2]), C(31, [6.8, 2.8, -10.2], [0, 4.7, -2.0], "easeInOutSine"), C(48, [7.6, 2.6, -12.4], [0, 3.3, -5.8]), C(62, [7.6, 2.8, -13.6], [0, -1.4, -9.0], "easeInQuad")], 50),
    [WALK], focus=(0, 0, -3), extent=18, motionBlur="off"))
# 8. the splash, then nothing but rings
shots.append(timed("s8_splash", 38, [],
    move([C(0, [1.7, 4.6, -0.8], [0, -1.0, -9]), C(37, [1.4, 4.2, -1.2], [0, -1.5, -9], "easeOutQuad")]),
    [{"type": "splash", "pos": [0, WATER, -9], "at": 2, "size": 1.25}, {"type": "ripples", "pos": [0, WATER, -9], "radius": 1.5}, WALK], focus=(0, -2, -9), extent=12))
# 6. he comes up licking, happy; only the pull back shows what he is holding
up = [{"f": 0, "pos": SWIM, "y": -8.4}, {"f": 9, "pos": SWIM, "y": -4.9}, {"f": 15, "pos": SWIM, "y": -5.2}]
rise = [P(0, [0, -7.55, -7.55]), P(9, [0, -4.05, -7.55], ease="easeOutQuad"), P(15, FISH, ease="easeInOutSine")]
shots.append(timed("s9_surface", 72, [who(SWIM, [("holdCarp", -10)], [(0, "lick")], y=-8.4, path=up)],
    move([C(0, [0.2, 0.05, -3.9], [0, -0.45, -8.3]), C(38, [0.2, 0.0, -4.15], [0, -0.5, -8.3]), C(56, [0.55, 0.55, -0.6], [0, -1.35, -9.0], "easeOutCubic"), C(71, [0.55, 0.55, -0.5], [0, -1.35, -9.0])], 42),
    [fish(rise, lids=[K(0, 0.42)]), {"type": "splash", "pos": [0, WATER, -8.6], "at": 2, "size": 0.45}, *RINGS, WALK], focus=(0, -2, -9), extent=10))
# 7. the fish: looks into the lens, one slow blink, one blub
shots.append(timed("s10_fish", 42, [who(SWIM, [("holdCarp", -10)], [(0, "lick")], y=-5.2)],
    move([C(0, [0.2, -1.1, -2.9], [0, -1.6, -7.7]), C(41, [0.1, -1.2, -3.5], [0, -1.65, -7.7], "easeInOutSine")], 40),
    [fish(key(FISH), gazeX=[K(0, -16), K(9, -16), K(14, 0)], lids=[K(0, 0.45), K(19, 0.45), K(24, 1.0), K(27, 1.0), K(33, 0.45)], mouth=[K(0, 0), K(33, 0), K(36, 1.0), K(40, 0.1)]),
     *RINGS], focus=(0, -2, -8), extent=8))
# 8. one more lick, the eyes open, he sees it; held
shots.append(timed("s11_reveal", 68, [who(SWIM, [("holdCarp", -10), ("holdCarpStill", 23)], [(0, "lick"), (23, "mouthSmall"), (31, "hollowShock")], y=-5.2)],
    move([C(0, [0.6, 0.45, -2.3], [0, -1.15, -8.8]), C(30, [0.55, 0.42, -2.4], [0, -1.15, -8.8]), C(36, [0.45, 0.25, -2.6], [0, -1.2, -8.8], "easeOutCubic"), C(44, [0.44, 0.24, -2.7], [0, -1.19, -8.8]), C(52, [0.34, 0.34, -3.45], [0, -1.04, -8.8], "easeOutCubic"), C(67, [0.32, 0.34, -3.55], [0, -1.02, -8.8])], 42),
    [fish(key(FISH), gazeY=[K(0, 0), K(30, 0), K(38, 26)], lids=[K(0, 0.45), K(32, 0.45), K(40, 0.16), K(56, 0.16), K(58, 0.6), K(61, 0.16)]), *RINGS, WALK], focus=(0, -2, -9), extent=10))

# a cut-in on the double take: same moment, longer lens, so his face grows and the fish still stares up from below
last = shots.pop()
shots.append(dict(last, frames=44))
shots.append(dict(last, id="s11b_cutin", frames=24, startAt=44, vfx=[dict(v, keys=key([FISH[0], FISH[1] + 0.14, FISH[2]])) if v["type"] == "carp" else v for v in last["vfx"]],
    camera=move([C(44, [0.34, 0.35, -0.95], [0, -1.22, -8.4]), C(67, [0.32, 0.35, -1.25], [0, -1.2, -8.4])], 28)))

def reel(list_, audio=None):
    out = {"captions": [], "shots": {"fps": 30, "width": 720, "height": 1280, "cast": cast, "shots": list_}}
    if audio: out["audio"] = audio
    return out
def save(name, data): json.dump(data, open(os.path.join(D, name), "w", encoding="utf-8")); print(name)

if "--sheet" in sys.argv:
    save("sheet.json", reel(tiles))
elif "--board" in sys.argv:
    picks = {"s1_grab": (20, 56), "s2_throw": (14, 30, 46, 54), "s3_no": (4, 24, 46), "s4_sink": (4, 24), "s5_cry": (8, 44, 70, 100), "s6_mind": (4, 24), "s7_leap": (26, 50), "s8_splash": (9, 28), "s9_surface": (22, 66), "s10_fish": (24, 37), "s11_reveal": (15, 38), "s11b_cutin": (46, 62)}
    board = [dict(s, id=f"{s['id']}_{f}", frames=1, startAt=f) for s in shots for f in picks[s["id"]]]
    save("board.json", reel(board))
else:
    save("final.json", reel(shots, "icecream_roblox_audio.wav"))
    print("frames", sum(s["frames"] for s in shots))
