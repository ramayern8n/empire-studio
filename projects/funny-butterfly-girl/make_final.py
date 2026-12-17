"""Writes final.json for the butterfly remix "each scream brings more" (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-butterfly-girl/make_final.py [--board]"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
brian = copy.deepcopy(studio["brian"])                    # his own cap, hair and jacket
brian["outfit"]["legs"]["color"] = "#5b2a86"              # purple shorts, as in the other remixes
cast = {"brian": brian}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

ROOM, RL, RS, SKY, SL = "curtainRoom", "CURTAIN_ROOM_DAY", "CURTAIN_ROOM_SWARM", "flightSky", "FLIGHT_DAY"
WIN, UP = [-0.6, 6.0, -5.9], 30.0
ON_MOUTH = [0.04, -0.17, 0.22]                            # offset of the butterfly from his lips

def C(f, pos, target): return {"f": f, "pos": pos, "target": target, "ease": "easeInOutSine"}
def move(keys, fov=44, **kw): return {"fov": fov, "keys": keys, **kw}
def shake(f0, f1, amp): return [{"f0": f0, "f1": f1, "ampDeg": [amp, amp], "mode": "random", "decay": 0.8}]
def K(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def P(f, pos, arc=None, ease=None): return {"f": f, "pos": pos, **({"arc": arc} if arc else {}), **({"ease": ease} if ease else {})}
def hero(pos, yaw, clips, faces, **kw):
    return {"character": "brian", "pos": pos, "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": K(*faces), **kw}
def fly(keys, yaw, pitch, flap, scale=0.6, **kw): return {"type": "butterfly", "keys": keys, "yaw": K(*yaw), "pitch": K(*pitch), "flap": K(*flap), "scale": scale, **kw}
def swarm(count, keys, radius, src, size=(0.3, 0.55), **kw): return {"type": "butterflySwarm", "count": count, "keys": keys, "radius": radius, "from": src, "size": list(size), **kw}
def held(count, pos, radius, size=(0.28, 0.55), **kw):   # a cloud that is already there when the shot starts
    return swarm(count, [P(0, pos)], radius, [pos[0], pos[1], pos[2] - 3], size, t0=-60, stagger=1, **kw)
def carried(path, cloud=150, low=90):
    """butterflies that hold him: four knots at hands and shoulders, a cloud above, a few around; path = [(f, x, y, z)]"""
    at = lambda dx, dy, dz: [P(f, [x + dx, y + dy, z + dz], ease="linear") for f, x, y, z in path]
    top = lambda keys, **kw: dict(keys=keys, t0=-60, stagger=1, **kw)
    out = [swarm(14, at(dx, dy, 0.5), [0.45, 0.38, 0.3], [0, 30, -3], (0.42, 0.56), t0=-60, stagger=1, swirl=0.0) for dx, dy in ((-1.75, 5.05), (1.75, 5.05), (-1.3, 3.95), (1.3, 3.95))]
    out.append(swarm(cloud, at(0, 6.5, -0.6), [2.8, 1.2, 1.3], [0, 30, -3], (0.4, 0.62), t0=-60, stagger=1))
    out.append(swarm(low, at(0, 2.6, -1.2), [4.8, 4.4, 2.0], [0, 30, -5], (0.28, 0.5), hole=0.62, t0=-60, stagger=1))
    return out
def shot(id, frames, set_, look, camera, vfx, actors, focus=(0, 3, 0), **kw):
    return {"id": id, "frames": frames, "set": set_, "look": look, "shadow": {"focus": list(focus), "extent": 14}, "actors": actors, "camera": camera, "vfx": vfx, **kw}

shots = []
# 1. as in the clip: happy, the blue butterfly on his hand
shots.append(shot("s1_hand", 48, ROOM, RL,
    move([C(0, [-0.9, 5.5, 11.8], [-0.9, 4.3, 0]), C(47, [-1.0, 5.4, 10.4], [-0.9, 4.3, 0])], 40),
    [fly([P(0, [-0.05, 0.42, 0.15])], [(0, 200)], [(0, -60)], [(0, 0.15), (18, 0.15), (24, 0.8), (34, 0.15)], 0.85, handOf=0, hands="R")],
    [hero([0.3, 0], -32, [("reachForward", -20), ("lookDownSlow", -20)], [(0, "bigHappy"), (30, "happyArcs")])]))
# 2. it hops to his chest, the camera dips with it
shots.append(shot("s2_hop", 36, ROOM, RL,
    move([C(0, [-0.3, 5.9, 10.4], [-0.6, 4.3, 0]), C(35, [0, 5.6, 8.6], [0, 3.9, 0])], 40),
    [fly([P(0, [-1.7, 4.0, 0.9]), P(4, [-1.7, 4.0, 0.9]), P(24, [0.05, 3.15, 0.72], arc=1.3)], [(0, 200), (24, 180)], [(0, -60), (10, -52), (25, -68)], [(0, 0.2), (4, 1), (20, 1), (27, 0.1)], 0.66)],
    [hero([0.3, 0], -32, [("reachForward", -20), ("rest", 14), ("lookDownSlow", 14)], [(0, "happyArcs"), (24, "bigHappy")], yawKeys=K((0, -32), (8, -32), (26, 0)),
          path=[{"f": 0, "pos": [0.3, 0]}, {"f": 8, "pos": [0.3, 0]}, {"f": 26, "pos": [0, 0]}])]))
# 3. it climbs up to his face; the smile goes
shots.append(shot("s3_climb", 54, ROOM, RL,
    move([C(0, [0.05, 5.0, 8.6], [0, 4.2, 0]), C(53, [0.05, 4.95, 6.8], [0, 4.35, 0])], 36),
    [fly([P(0, [0.05, 3.15, 0.72]), P(14, [0.05, 3.15, 0.72]), P(21, [0.02, 3.6, 0.88], ease="easeOutSine"), P(30, [0.02, 3.6, 0.88]), P(39, [0.04, 4.09, 0.92], ease="easeOutSine")],
         [(0, 180)], [(0, -68), (39, -78)], [(0, 0.1), (13, 0.1), (16, 0.9), (22, 0.1), (31, 0.9), (41, 0.05)], 0.57)],
    [hero([0, 0], 0, [("rest", -10)], [(0, "happyArcs"), (14, "dotSmile"), (24, "uhOh"), (34, "worried"), (42, "hollowShock")])]))
# 4. first scream: it takes off, and three more pop in
shots.append(shot("s4_aaah1", 48, ROOM, RS,
    move([C(0, [0.1, 5.0, 7.2], [0, 4.4, 0]), C(12, [0.1, 5.3, 9.8], [0, 4.6, 0]), C(47, [0.1, 5.4, 10.6], [0, 4.6, 0])], 40, shake=shake(5, 24, 1.1)),
    [fly([P(0, ON_MOUTH), P(5, ON_MOUTH), P(22, [1.5, 1.1, 0.7], arc=0.5), P(47, [1.9, 1.4, 0.5])], [(0, 180), (22, 150)], [(0, -78), (20, -20)], [(0, 0), (5, 1)], 0.58, mouthOf=0),
     swarm(3, [P(0, [0, 6.6, -0.3])], [2.4, 0.9, 0.4], [[-4.5, 9, -1], [4.5, 9, -1], [0, 10, -2]], (0.75, 0.9), hole=0.85, t0=12, stagger=14, dur=12, swirl=0.1)],
    [hero([0, 0], 0, [("rest", -10), ("startle", 5)], [(0, "hollowShock"), (5, "fright"), (30, "terror"), (40, "terror")])]))
# 5. second scream: he runs, a cloud behind him
RUN = [(0, 2.2, -2.2), (53, -0.7, 2.6)]
shots.append(shot("s5_run", 54, ROOM, RS,
    move([{"f": f, "pos": [x - 2.6, 5.7, z + 13.5], "target": [x, 4.1, z], "ease": "linear"} for f, x, z in RUN], 44, shake=shake(0, 30, 0.6)),
    [swarm(70, [P(0, [3.6, 5.2, -4.2], ease="linear"), P(53, [0.8, 5.2, 0.4], ease="linear")], [2.2, 2.2, 1.6], WIN, (0.34, 0.6), t0=-24, stagger=10, dur=14),
     fly([P(0, [3.0, 5.8, -2.0], ease="linear"), P(53, [0.4, 5.6, 2.4], ease="linear")], [(0, -30)], [(0, 0)], [(0, 1)], 0.62)],
    [hero([2.2, -2.2], -30, [("runLeaning", 0)], [(0, "terror"), (22, "fright"), (38, "terror")], path=[{"f": f, "pos": [x, z]} for f, x, z in RUN])], focus=(0, 3, 0)))
# 6. third scream: the window bursts with hundreds
shots.append(shot("s6_burst", 54, ROOM, RS,
    move([C(0, [0.8, 5.2, 14.5], [0, 4.6, 0]), C(20, [1.6, 5.3, 19.0], [-0.2, 4.9, 0]), C(53, [1.2, 5.4, 18.0], [-0.2, 5.0, 0])], 44, shake=shake(10, 34, 1.3)),
    [swarm(340, [P(0, [-0.2, 5.6, -1.6])], [4.8, 3.9, 2.6], WIN, t0=9, stagger=22, dur=20, fromSpread=[2.4, 2.4, 0.2])],
    [hero([0, 0.6], 0, [("startle", 2), ("coverHead", 24)], [(0, "terror"), (16, "fright"), (36, "terror")])]))
# 7. they take him: off the floor and out towards the window
LIFT = [(0, 0.0, 0.0, 0.6), (10, 0.0, 0.0, 0.6), (26, -0.1, 1.2, 0.0), (47, -0.5, 4.6, -3.4)]
shots.append(shot("s7_lift", 48, ROOM, RS,
    move([C(0, [1.4, 5.2, 17.5], [-0.2, 4.8, 0]), C(47, [0.8, 6.6, 17.0], [-0.4, 7.4, -1.8])], 44),
    carried(LIFT, cloud=170, low=110),
    [hero([0, 0.6], 0, [("dropFlail", -20), ("floatLegs", 8)], [(0, "fright"), (28, "fright")], contactShadow=0, yawKeys=K((0, 0)),
          path=[{"f": f, "pos": [x, z], "y": y} for f, x, y, z in LIFT])]))
# 8. flying over the town: scared, looks down... and starts to love it
FLY = [(0, 0.0, UP, 8.0), (71, 0.0, UP + 1.6, -12.0)]
shots.append(shot("s8_flight", 72, SKY, SL,
    move([C(0, [4.5, UP + 6.0, 24.0], [0, UP + 3.2, 7.0]), C(36, [1.0, UP + 5.0, 14.0], [0, UP + 3.6, -2.0]), C(71, [-2.6, UP + 4.6, 3.0], [0, UP + 4.4, -12.0])], 46),
    carried(FLY, cloud=80, low=130),
    [hero([0, 8.0], 8, [("dropFlail", -20), ("floatLegs", -20), ("lookDownSlow", 10), ("armsUp", 42)], [(0, "terror"), (14, "worried"), (32, "dotSmile"), (42, "bigHappy"), (54, "laugh")],
          contactShadow=0, yawKeys=K((0, 8)), path=[{"f": f, "pos": [x, z], "y": y} for f, x, y, z in FLY])], focus=(0, UP + 2, 0)))
# 9. ...until one lands on his mouth again
shots.append(shot("s9_again", 66, SKY, SL,
    move([C(0, [0.1, UP + 5.4, 8.6], [0, UP + 4.6, 0]), C(24, [0.1, UP + 5.3, 7.6], [0, UP + 4.6, 0]), C(65, [0.1, UP + 5.1, 6.6], [0, UP + 4.55, 0])], 38),
    [fly([P(0, [2.6, 1.3, 0.8]), P(26, ON_MOUTH, arc=0.5)], [(0, 140), (26, 180)], [(0, -15), (26, -78)], [(0, 1), (22, 1), (28, 0.02)], 0.58, mouthOf=0),
     held(150, [0, UP + 4.0, -2.4], [3.6, 3.4, 1.4], hole=0.55)],
    [hero([0, 0], 0, [("rest", -10)], [(0, "laugh"), (16, "bigHappy"), (27, "fright"), (44, "hollowShock")], y=UP, contactShadow=0)], focus=(0, UP + 2, 0)))

mode = "board" if "--board" in sys.argv else "final"
def still(i, f, name):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name; t["motionBlur"] = "off"; return t
out = [still(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.3, 0.85)] if mode == "board" else shots
total = sum(s["frames"] for s in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "butterfly_roblox_audio.wav")):
    doc["audio"] = "butterfly_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s")
