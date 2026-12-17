"""Writes final.json (both Roblox parts, 720x1280), board.json or the review-sheet tiles.
usage: python -I projects/funny-field-fails/make_final.py [--sheet|--board]"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

def brian_in(torso, sleeves):
    b = copy.deepcopy(studio["brian"])   # his own cap and hair; purple shorts; the shirt follows each real clip
    b["outfit"]["torso"], b["outfit"]["sleeves"] = torso, sleeves
    b["outfit"]["legs"].update({"color": "#521179", "length": 0.5, "stripe": "#ffffff"})
    return b
# the same purple sports kit with his ES monogram in both parts (the user: his own colour and symbol)
es = {"text": "ES", "color": "#fcaa00", "outline": "#3d1262"}
cast = {
    "brian": brian_in({"kind": "jersey", "color": "#521179", "trim": "#fcaa00", "letters": es}, {"color": "#521179", "length": 0.45, "cuff": "#fcaa00"}),
    "nana": studio["nana"], "josh": studio["josh"], "kyle": studio["kyle"],
}

def F(*p): return [{"f": f, "v": v} for f, v in p]
def K(f, **v): return {"f": f, **v}
def cam(pos, target, fov): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def who(c, x, z, yaw, clip, face, **kw):
    return {"character": c, "pos": [x, z], "yaw": yaw, "clips": [{"clip": clip, "at": -40}], "faces": F((0, face)), "blink": False, **kw}
def on(c, anchor, offset, clip, face, yaw=0, rot=(0, 0, 0)):
    return who(c, 0, 0, yaw, clip, face, contactShadow=0, attach={"to": anchor, "offset": offset, "keys": [{"f": 0, "pos": [0, 0, 0], "rot": list(rot)}]})
def stick(**k): return {"type": "crookedStick", "keys": [K(0, **k)], "handOf": 0, "hands": "both"}
def tree(**k): return {"type": "stickTree", "keys": [K(0, **k)]}
def ball(burst=None, swallow=True, **k):
    d = {"type": "sandBall", "keys": [K(0, **k)], "swallow": swallow}
    if burst is not None: d["burstAt"] = burst
    return d
def puffs(x, z, f0, f1, **kw):
    return {"type": "puffs", "keys": [{"f": f0, "pos": [x, z]}, {"f": f1, "pos": [x, z]}], "f0": f0, "f1": f1, "rate": 1.6, "size": 2.6, "rise": 2.0, "life": 40, "color": "#e6d6b0", "spread": 2.0, "y": 0.6, **kw}
def shot(id, night, actors, camera, vfx, focus, extent, frames=1, **kw):
    params = {"night": night, **kw.pop("params", {})}
    return {"id": id, "frames": frames, "set": "sportsField", "setParams": params, "look": "RANGE_NIGHT" if night else "BACKYARD_DAY",
            "shadow": {"focus": focus, "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx, "motionBlur": "off", **kw}

BIG = dict(h=46, r=3.4, leaves=1, roots=1, crown=1, spire=11.5)
HANDS = dict(dx=1, dy=-0.12, dz=0, grip=4, lift=-0.3)
sheet = [
 # 1 the clip's framing: Brian runs in with the crooked stick
 shot("v1_run", True, [who("brian", 0, -6, 0, "vaultRun", "determined")], cam([0, 6.0, 26], [0, 4.6, -6], 34),
      [stick(**HANDS)], [0, 2, -2], 18),
 # 2 the cause: it takes root, leaves pop
 shot("v2_roots", True, [], cam([5.5, 4.6, 15], [0, 3.4, 0], 40),
      [tree(h=8, r=0.16, leaves=0.8, roots=0.6, crown=0, spire=0)], [0, 2, 0], 14, params={"mat": False}),
 # 3 it grows with him hanging from it
 shot("v3_hang", True, [on("brian", "treeTop", [0, -6.2, 0.5], "treeHang", "surprised")], cam([17, 13, 33], [0, 14, 0], 46),
      [tree(h=18, r=1.3, leaves=1, roots=1, crown=0.45, spire=0.1)], [0, 8, 0], 26, params={"mat": False}),
 # 4 bigger than the stadium
 shot("v4_giant", True, [on("brian", "treeTop", [0.7, -4.0, 0.5], "treeHug", "surprised")], cam([22, 14, 108], [0, 30, -10], 50),
      [tree(**BIG)], [0, 20, 0], 60),
 # 5 the face, with the kitten that was already up there
 shot("v5_kitten", True, [on("brian", "treeTop", [1.0, -3.7, 0.9], "treeHug", "hollowShock")], cam([2.4, 50.6, 16.5], [0.8, 54.9, 0.8], 34),
      [tree(**BIG), {"type": "kitten", "attach": "treeTop", "keys": [K(0, pos=[1.0, 1.9, 0.85])], "scale": 0.95, "pose": F((0, "sit")), "face": F((0, "shock"))}], [0, 54, 0], 14),
 # 6 the day side: the jump into the sand
 shot("v6_jump", False, [who("brian", -64, 0.6, 90, "longJump", "laugh", y=2.6, contactShadow=0.4), who("nana", -63.2, -8.5, 6, "cheerLoop", "laugh"),
       who("josh", -59.6, -8, -8, "cheerLoop", "laugh"), who("kyle", -56.6, -8.6, -14, "cheerLoop", "dotSmile")],
      cam([-55, 9.5, 24], [-61, 3.0, -2], 40), [puffs(-66, 0.6, -30, 8)], [-60, 2, -2], 18),
 # 7 the rolling ball
 shot("v7_ball", False, [on("brian", "ballTop", [0, -2.4, 0], "cheerLoop", "surprised", yaw=20), on("josh", "stuckJosh", [0, -2.7, 0], "cheerLoop", "surprised"),
       on("kyle", "stuckKyle", [0, -2.7, 0], "cheerLoop", "nervous"), on("nana", "stuckNana", [0, -2.7, 0], "cheerLoop", "surprised")],
      cam([-10, 9.0, 30], [-13, 5.0, -1], 44), [ball(x=-12, r=5.6, roll=250), puffs(-19, 0, -40, 1, size=4.5)], [-12, 4, 0], 20),
 # 8 the last face: against the trunk, full of sand, the kitten drops on his cap
 shot("v8_crash", False, [who("brian", 0, 5.6, 0, "dazedSit", "hollowShock")], cam([0.8, 6.4, 18], [0, 4.6, 3], 34),
      [tree(**BIG), {"type": "kitten", "keys": [K(0, pos=[0, 3.84, 5.55])], "scale": 0.95, "pose": F((0, "sit")), "face": F((0, "cute"))},
       {"type": "sandBits", "at": [[-0.95, 3.3, 6.3, 0.12], [1.0, 3.3, 6.3, 0.12], [0.35, 3.82, 6.35, 0.05], [-0.4, 0.2, 7.4, 0.45], [1.3, 0.2, 7.0, 0.4]]},
       puffs(-2.5, 6.5, -30, 1, size=2.0, rate=0.7), puffs(3, 6.5, -30, 1, size=2.0, rate=0.7)], [0, 3, 4], 14, params={"mat": False}),
]
# ------------------------------------------------------------------ timed shots (frames at 30 fps, shot-local)
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def cams(keys, fov, *shake):
    return {"fov": fov, "keys": keys, **({"shake": [{"f0": a, "f1": b, "ampDeg": [c, c], "mode": "random", "decay": 0.85} for a, b, c in shake]} if shake else {})}
def KE(f, ease="easeInOutSine", **v): return {"f": f, "ease": ease, **v}
def actor(c, clips, faces, x=0.0, z=0.0, yaw=0, **kw):
    return {"character": c, "pos": [x, z], "yaw": yaw, "clips": [{"clip": n, "at": -40 if t == 0 else t} for n, t in clips], "faces": F(*faces), **kw}
def rider(c, anchor, offset, clips, faces, yaw=0, keys=None):
    return actor(c, clips, faces, 0, 0, yaw, contactShadow=0, attach={"to": anchor, "offset": offset, "keys": keys or [{"f": 0, "pos": [0, 0, 0]}]})
def path(*p): return [{"f": f, "pos": [x, z], "y": y} for f, x, z, y in p]
def treek(*keys): return {"type": "stickTree", "keys": list(keys)}
def ballk(keys, burst=None, swallow=True):
    d = {"type": "sandBall", "keys": keys, "swallow": swallow}
    if burst is not None: d["burstAt"] = burst
    return d
def trail(keys, f0, f1, size=4.0, rate=1.8, color="#e6d6b0", y=0.6):
    return {"type": "puffs", "keys": [{"f": f, "pos": [x, z]} for f, x, z in keys], "f0": f0, "f1": f1, "rate": rate, "size": size, "rise": 2.2, "life": 34, "color": color, "spread": 2.0, "y": y}
def dirt(x, z, f0, f1, size=2.0, rate=1.4): return trail([(f0, x, z), (f1, x, z)], f0, f1, size, rate, "#8a6a45", 0.4)
def kit(keys, poses, faces, **kw): return {"type": "kitten", "keys": keys, "pose": F(*poses), "face": F(*faces), "scale": 0.95, **kw}

GIANT = K(0, **BIG)
def day(id, actors, camera, vfx, focus, extent, frames):
    return shot(id, False, actors, camera, vfx, focus, extent, frames, params={"mat": False})
def people(clips, faces):   # the three friends, waiting where the ball will find them
    return [rider(c, a, [0, -2.7, 0], clips[c], faces[c]) for c, a in (("josh", "stuckJosh"), ("kyle", "stuckKyle"), ("nana", "stuckNana"))]
CHEER = {c: [("cheerLoop", 0)] for c in ("josh", "kyle", "nana")}

timed = [
 # A1 the clip's framing: he runs in, plants the stick and jumps past it
 shot("a1_plant", True, [actor("brian", [("vaultRun", 0), ("vaultPlant", 30), ("longJump", 37)], [(0, "determined"), (28, "strain"), (37, "laugh")], -0.9, -20,
                               path=path((0, -0.9, -21, 0), (32, -0.9, -0.9, 0), (34, -0.9, -0.9, 0), (39, -0.9, 0.3, 1.6)))],
      cams([C(0, [0, 6.0, 26], [0, 4.6, -6]), C(39, [0, 5.6, 22], [0, 4.6, -0.5], "easeInOutSine")], 34, (34, 39, 0.9)),
      [{"type": "crookedStick", "handOf": 0, "hands": "both", "to": 36, "keys": [K(0, dx=1, dy=-0.12, dz=0, grip=4, lift=-0.3, fwd=0), K(22, dx=1, dy=-0.12, grip=4, lift=-0.3, fwd=0), KE(34, "easeInCubic", dx=0.02, dy=1, grip=6.4, lift=0, fwd=0.5, side=0.95)]},
       {"type": "crookedStick", "from": 37, "pos": [0.1, 0, -0.3], "keys": [K(0, dx=0, dy=1, dz=0, grip=0)]},
       dirt(0.1, -0.1, 34, 39, 2.4, 2.0)], [0, 2, -2], 22, frames=40),
 # A2 the cutscene, from the side: he jumps past the stick, the twig hooks his jersey, it stretches and yanks him back
 shot("a2_snag", True, [rider("brian", "treeTop", [-0.9, -7.4, -0.6], [("longJump", 0), ("dangle", 17), ("snagLook", 30)],
                              [(0, "laugh"), (10, "surprised"), (18, "hollowShock"), (32, "nervous")],
                              keys=[K(0, pos=[0, 1.0, 0.3]), KE(9, "easeOutQuad", pos=[0, 1.7, 3.0]), KE(14, "easeOutQuad", pos=[0, 1.8, 3.7]),
                                    KE(19, "easeInCubic", pos=[0, 0.9, 1.0]), KE(25, "easeOutSine", pos=[0, 0.8, 2.2]), KE(30, "easeInOutSine", pos=[0, 0.6, 1.5])])],
      cams([C(0, [18, 5.6, 6.5], [0, 4.6, 1.8]), C(11, [21, 5.6, 7.0], [0, 4.7, 2.7], "easeInOutSine"), C(20, [20, 5.6, 7.0], [0, 4.7, 2.4]), C(43, [15, 6.0, 8.5], [0, 5.0, 1.4], "easeInOutSine")], 34, (17, 24, 1.3)),
      [treek(K(0, h=7.4, r=0.18, leaves=0, roots=0, crown=0, spire=0), K(30, h=7.4, r=0.18, leaves=0, roots=0), KE(43, "easeInOutSine", h=8.2, r=0.2, leaves=0.25, roots=0.3)),
       {"type": "shirtPull", "attach": "treeTop", "from": 4, "keys": [K(0, x=-0.9, y=-3.3, z=-0.8, tight=1), KE(9, "easeOutQuad", y=-2.6, z=1.9), KE(14, "easeOutQuad", y=-2.5, z=2.6),
                                                                KE(19, "easeInCubic", y=-3.4, z=-0.1), KE(25, "easeOutSine", y=-3.5, z=1.1), KE(30, "easeInOutSine", y=-3.6, z=0.4)]},
       dirt(0.1, 0, 30, 43, 1.6, 0.8)], [0, 3, 0], 14, frames=44),
 # A3 it takes root: leaves pop and he is off the ground, hung up by the shirt
 shot("a3_roots", True, [rider("brian", "treeTop", [0, -6.8, 0.95], [("dangle", 0)], [(0, "surprised"), (16, "nervous")])],
      cams([C(0, [7.4, 4.2, 20], [0, 4.0, 0]), C(29, [5.6, 3.8, 17], [0, 4.2, 0], "easeInOutSine")], 42, (0, 10, 0.6), (16, 29, 1.0)),
      [treek(K(0, h=8.2, r=0.2, leaves=0.25, roots=0.3, crown=0, spire=0), KE(29, "easeOutSine", h=9.4, r=0.23, leaves=0.95, roots=0.9)),
       {"type": "shirtPull", "attach": "treeTop", "keys": [K(0, x=0, y=-3.3, z=0.45, tight=1)]},
       dirt(0, 0.6, 2, 26, 2.0, 1.1)], [0, 2, 0], 14, frames=30, params={"mat": False}),
 # A4 it shoots up, he goes with it, swinging from his shirt
 shot("a4_grow", True, [rider("brian", "treeTop", [0, -6.8, 0.95], [("dangle", 0)], [(0, "hollowShock"), (22, "scream")],
                              keys=[K(0, pos=[0, 0, 0]), KE(41, pos=[0, 0, 1.1])])],
      cams([C(0, [8, 5.5, 23], [0, 6.0, 0]), C(41, [18, 9.0, 40], [0, 17.0, 0], "easeInOutSine")], 48, (0, 28, 1.2), (28, 41, 0.5)),
      [treek(K(0, h=9.4, r=0.25, leaves=1, roots=0.9, crown=0, spire=0), KE(41, "easeInOutSine", h=25, r=2.0, roots=1, crown=0.16)),
       {"type": "shirtPull", "attach": "treeTop", "keys": [K(0, x=0, y=-3.3, z=0.45, tight=1), KE(41, z=1.55)]},
       dirt(-2, 2.5, 0, 22, 4.0, 1.8), dirt(3, 1, 4, 24, 3.6, 1.4)], [0, 8, 0], 30, frames=42, params={"mat": False}),
 # A5 the crown bursts out under him and carries him up, still hooked
 shot("a5_rise", True, [rider("brian", "treeTop", [0, -6.8, 0.95], [("dangle", 0)], [(0, "scream"), (18, "hollowShock")])],
      cams([C(0, [8, 29, 31], [0, 34, 0]), C(31, [8, 49, 31], [0, 54, 0], "easeOutSine")], 44, (0, 31, 0.45)),
      [treek(K(0, h=27, r=2.3, leaves=1, roots=1, crown=0.75, spire=11.5), KE(31, "easeOutSine", h=46, r=3.4, crown=1)),
       {"type": "shirtPull", "attach": "treeTop", "keys": [K(0, x=0, y=-3.3, z=0.45, tight=1)]}], [0, 40, 0], 40, frames=32, params={"mat": False}),
 # A6 bigger than the stadium
 shot("a6_giant", True, [rider("brian", "treeTop", [0, -6.8, 0.95], [("dangle", 0)], [(0, "surprised")])],
      cams([C(0, [26, 12, 122], [0, 32, -10]), C(23, [22, 14, 108], [0, 33, -10], "easeOutSine")], 50),
      [treek(GIANT), {"type": "shirtPull", "attach": "treeTop", "keys": [K(0, x=0, y=-3.3, z=0.45, tight=1)]}], [0, 20, 0], 60, frames=24),
 # A7 the face: hanging by his shirt, and a kitten that was already stuck up there climbs on
 shot("a7_kitten", True, [rider("brian", "treeTop", [0, -6.8, 0.95], [("snagStand", 0)], [(0, "nervous"), (13, "blank"), (24, "surprised"), (36, "hollowShock")])],
      cams([C(0, [8.0, 52.8, 18.5], [0.1, 55.0, 0.8]), C(30, [6.6, 53.3, 16.4], [0.1, 55.0, 0.8], "easeOutSine"), C(51, [6.3, 53.4, 16], [0.1, 55.0, 0.8])], 34),
      [treek(GIANT), {"type": "shirtPull", "attach": "treeTop", "keys": [K(0, x=0, y=-3.3, z=0.45, tight=1)]},
       kit([K(0, pos=[3.6, 0.6, -0.4]), K(11, pos=[3.6, 0.6, -0.4]), KE(18, "easeOutQuad", pos=[1.8, 1.2, 0.4]), KE(24, "easeInQuad", pos=[0, -1.15, 0.95]), KE(27, pos=[0, -0.95, 0.95]), KE(30, pos=[0, -1.15, 0.95])],
           [(0, "stand"), (26, "sit")], [(0, "cute"), (32, "happy"), (45, "cute")], attach="treeTop")], [0, 52, 0], 14, frames=52),

 # B1 the clip's framing: run, jump, land in the sand
 day("b1_jump", [actor("brian", [("runLeaning", 0), ("longJump", 15), ("golfOhNo", 34)], [(0, "laugh"), (33, "surprised")], -76, 0.6, 90,
                       path=path((0, -75, 0.6, 0), (16, -67.5, 0.6, 0), (25, -64, 0.6, 3.2), (34, -60.5, 0.6, 0), (41, -59.8, 0.6, 0))),
                 actor("nana", [("cheerLoop", 0)], [(0, "laugh"), (34, "surprised")], -63.2, -8.5, 6), actor("josh", [("cheerLoop", 0)], [(0, "laugh"), (34, "surprised")], -59.6, -8, -8),
                 actor("kyle", [("cheerLoop", 0)], [(0, "dotSmile"), (34, "surprised")], -56.6, -8.6, -14)],
      cams([C(0, [-56, 9.5, 26], [-64, 3.0, -2]), C(41, [-54, 9.2, 24], [-60, 3.0, -2], "easeInOutSine")], 40, (34, 41, 0.9)),
      [trail([(33, -60.5, 0.6), (38, -59.5, 0.6)], 33, 39, 3.4, 3.0)], [-62, 2, -2], 20, 42),
 # B2 the cause: he trips, rolls, and the sand sticks to him
 day("b2_trip", [actor("brian", [("golfOhNo", 0), ("ballCurl", 8)], [(0, "surprised"), (10, "hollowShock")], -59.8, 0.6, 90,
                       path=path((0, -59.8, 0.3, 0), (29, -52.5, 0.3, 0)), pitchKeys=[{"f": 0, "v": 0}, {"f": 6, "v": 40}, {"f": 29, "v": 720, "ease": "easeInSine"}], contactShadow=0.3)],
      cams([C(0, [-55, 4.6, 16], [-59, 2.8, 0]), C(29, [-49, 5.0, 17], [-53, 2.8, 0], "easeInOutSine")], 44, (4, 29, 0.6)),
      [ballk([K(0, x=-61, r=0.05, roll=0), K(6, x=-59.5, r=0.6, roll=60), KE(29, "linear", x=-52.5, r=2.7, roll=420)], swallow=False),
       trail([(0, -60, 0.3), (29, -54, 0.3)], 0, 28, 2.6, 2.4)], [-56, 2, 0], 14, 30),
 # B3 the ball grows and picks things up
 day("b3_roll", [rider("brian", "ballTop", [0, -2.4, 0], [("cheerLoop", 0)], [(0, "surprised"), (24, "scream")], yaw=30),
                 *people(CHEER, {"josh": [(0, "laugh"), (20, "surprised")], "kyle": [(0, "dotSmile"), (26, "surprised")], "nana": [(0, "laugh")]})],
      cams([C(0, [-40, 8, 28], [-49, 4.0, 0]), C(41, [-23, 9, 30], [-32, 4.4, -1], "linear")], 46, (0, 41, 0.5)),
      [ballk([K(0, x=-50, r=3.0, roll=0), KE(41, "linear", x=-32, r=4.4, roll=280)]),
       trail([(0, -53, 0), (41, -36, 0)], -20, 40, 4.0, 1.8), treek(GIANT)], [-40, 4, 0], 24, 42),
 # B4 it swallows the three friends and the goal
 day("b4_swallow", [rider("brian", "ballTop", [0, -2.4, 0], [("cheerLoop", 0)], [(0, "scream"), (26, "hollowShock")], yaw=20),
                    *people(CHEER, {"josh": [(0, "surprised")], "kyle": [(0, "surprised"), (12, "nervous")], "nana": [(0, "laugh"), (18, "surprised")]})],
      cams([C(0, [-25, 9, 33], [-31, 4.6, -1]), C(44, [-6, 10, 34], [-12, 5.2, -1], "linear")], 46, (0, 44, 0.7)),
      [ballk([K(0, x=-32, r=4.4, roll=280), KE(44, "linear", x=-11, r=5.8, roll=520)]),
       trail([(0, -36, 0), (44, -15, 0)], -20, 44, 5.0, 1.8), treek(GIANT)], [-20, 4, 0], 30, 45),
 # B5 from behind it: last night's tree, dead ahead
 day("b5_ahead", [rider("brian", "ballTop", [0, -1.6, -0.8], [("cheerLoop", 0)], [(0, "scream")], yaw=-90),
                  *people(CHEER, {c: [(0, "surprised")] for c in ("josh", "kyle", "nana")})],
      cams([C(0, [-54, 27, 15], [-14, 11, 0]), C(35, [-38, 24, 12], [-5, 10, 0], "easeInOutSine")], 46, (0, 35, 0.5)),
      [ballk([K(0, x=-28, r=5.8, roll=520), KE(35, "linear", x=-13, r=6.0, roll=680)]),
       trail([(0, -32, 0), (35, -17, 0)], -20, 35, 5.0, 1.8), treek(GIANT)], [-10, 6, 0], 40, 36),
 # B6 crash
 day("b6_crash", [rider("brian", "ballTop", [0, -2.4, 0], [("cheerLoop", 0)], [(0, "shut")], yaw=20),
                  *people(CHEER, {c: [(0, "hollowShock")] for c in ("josh", "kyle", "nana")})],
      cams([C(0, [-12, 11, 38], [-7, 7.5, 0]), C(17, [-10, 11, 40], [-5, 7.5, 0])], 48, (6, 17, 2.2)),
      [ballk([K(0, x=-13, r=6.0, roll=680), KE(6, "easeInQuad", x=-9.2, roll=720)], burst=6),
       trail([(6, -7, 1), (12, -7, 1)], 6, 13, 9.0, 5.0, y=3.0), treek(GIANT)], [-8, 4, 0], 26, 18),
 # B7 the last face: covered in sand against the trunk, and the kitten drops in
 day("b7_face", [actor("brian", [("dazedSitAway", 0), ("dazedSit", 30)], [(0, "shut"), (9, "blank"), (20, "surprised"), (30, "blank"), (40, "hollowShock")], 0, 5.6, 0, blink=False)],
      cams([C(0, [1.2, 7.0, 21], [0, 4.6, 3]), C(34, [0.8, 6.4, 17.5], [0, 4.6, 3], "easeOutSine"), C(53, [0.8, 6.3, 17], [0, 4.6, 3])], 34, (19, 26, 0.6)),
      [treek(GIANT),
       kit([K(0, pos=[0, 13.5, 5.55]), K(10, pos=[0, 13.5, 5.55]), KE(19, "easeInQuad", pos=[0, 3.7, 5.55]), KE(22, pos=[0, 4.15, 5.55]), KE(26, pos=[0, 3.84, 5.55])],
           [(0, "hang"), (20, "sit")], [(0, "shock"), (22, "cute"), (42, "happy")]),
       {"type": "sandBits", "at": [[-0.95, 3.3, 6.3, 0.12], [1.0, 3.3, 6.3, 0.12], [0.35, 3.82, 6.35, 0.05], [-0.4, 0.2, 7.4, 0.45], [1.3, 0.2, 7.0, 0.4]]},
       puffs(-2.5, 6.5, -30, 6, size=2.0, rate=0.9), puffs(3, 6.5, -30, 6, size=2.0, rate=0.9)], [0, 3, 4], 14, 54),
]

mode = "sheet" if "--sheet" in sys.argv else "board" if "--board" in sys.argv else "final"
def tile(t, u):
    q = copy.deepcopy(t); q["frames"] = 1; q["startAt"] = int(round(u * (t["frames"] - 1))); q["id"] = f'{t["id"]}_{int(u * 100)}'; return q
out = sheet if mode == "sheet" else [tile(t, u) for t in timed for u in (0.3, 0.92)] if mode == "board" else timed
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "field_roblox_audio.wav")): doc["audio"] = "field_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)
print(len(out), "shots,", sum(t["frames"] for t in out), "frames ->", mode + ".json")
print("shot starts:", {t["id"]: sum(q["frames"] for q in timed[:i]) for i, t in enumerate(timed)})
