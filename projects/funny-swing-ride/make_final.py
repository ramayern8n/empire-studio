"""Writes final.json for the swing ride remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-swing-ride/make_final.py [--sheet | --board]
--sheet: 8 review tiles (set, ride, poses) -> sheet.json.  --board: two frames per shot -> board.json."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
cast = {k: studio[k] for k in ("brian", "kyle", "nana")}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "FAIR_NIGHT"
SHADOW = {"focus": [0, 2, 0], "extent": 26}
R, SEAT_Y = 8, 2.1            # hero seat at rest: x 0, z R in the ride's frame; it travels toward +x
RIDERS = [2, 3, 4, 5, 6, 7, 8, 9]   # seat0 = Kyle and Brian, seat1 = Nana (actors)

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, rot=None, ease=None): return {"f": f, "pos": pos, **({"rot": rot} if rot else {}), **({"ease": ease} if ease else {})}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def cam(keys, fov=47, attach=None, **kw): return {"fov": fov, "keys": keys, **({"attach": attach} if attach else {}), **kw}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}

def ride(angle, flare=None, lift=None, face="bigHappy", chains=None, skip=None, streaks=None):
    return {"type": "swingRide", "angleKeys": angle, "flareKeys": flare or [K(0, 4)], "liftKeys": lift or [K(0, 0)],
            "riders": RIDERS, "riderFace": face, "chains": chains or [], "skip": skip or [], "streakKeys": streaks or [K(0, 0)]}

# Kyle: knees hooked over the back of the seat, hanging head down, hands on the floor, face toward the camera behind
def kyle(clip, fs, extra=None):
    return {"character": "kyle", "pos": [0, 0], "scale": 0.75, "clips": [{"clip": clip, "at": 0}], "faces": fs,
            "attach": {"to": "seat0", "offset": [0, -1.76, 0], "keys": [P(0, [-1.05, 0.35, 0], [180, 90, 0])]}}
# Brian standing on the floor beside the seat (ride frame)
def brian_floor(keys, clips, fs):
    return {"character": "brian", "pos": [0, 0], "yaw": 0, "clips": clips, "faces": fs, "attach": {"to": "rig", "keys": keys}}
# Brian hanging from the seat: the pivot is his hands
def brian_hang(keys, fs, yaw=90, flap=None):
    return {"character": "brian", "pos": [0, 0], "yaw": yaw, "clips": [{"clip": "flagHang", "at": 0}], "faces": fs,
            "attach": {"to": "seat0", "offset": [0, -5.45, 0], "keys": keys, **({"flap": flap} if flap else {})}}
def nana(fs):
    return {"character": "nana", "pos": [0, 0], "yaw": 90, "clips": [{"clip": "sitRide", "at": 0}], "faces": fs,
            "attach": {"to": "seat1", "offset": [0, -2.35, 0], "keys": [P(0, [0.1, 0.45, 0])]}}

def shot(id, frames, actors, camera, vfx, **kw):
    s = {"id": id, "frames": frames, "set": "fairNight", "look": LOOK, "shadow": SHADOW, "actors": actors, "camera": camera, "vfx": vfx}
    s.update(kw); return s

FRONT_CHAIN = [{"from": [-7.0, 17, 7.5], "to": [-7.4, -1.0, 8.25], "size": 0.9}]
FLAG = [-0.95, 2.15, 0]        # the top rail of the back rest

shots = []
# 1. like the original: behind the seat, a chain in the foreground; Brian runs in and grabs the seat
shots.append(shot("s1_grab", 60, [
    brian_floor([P(0, [-1.4, 0, 16.5], [0, 196, 0]), P(22, [0.3, 0, 11.3], [0, 180, 0], "easeOutQuad")],
                [{"clip": "walk", "at": 0}, {"clip": "grabSeat", "at": 22}], faces((0, "worried"), (24, "determined"))),
    kyle("handWalk", faces((0, "worried"))), nana(faces((0, "worried")))],
    cam([C(0, [-14.0, 6.8, 10.4], [0, 2.8, 9.0]), C(59, [-12.6, 6.3, 10.2], [0, 2.6, 8.9])], 47, "rig"),
    [ride([K(0, 0), K(59, 26)], chains=FRONT_CHAIN, skip=[9, 8])]))
# 2. Kyle, upside down, looks at the camera and smirks
shots.append(shot("s2_smirk", 45, [
    brian_floor([P(0, [0.3, 0, 11.3], [0, 180, 0])], [{"clip": "grabSeat", "at": -20}], faces((0, "neutralTalk"), (22, "suspicious"))),
    kyle("handWalk", faces((0, "worried"), (14, "thinking"), (24, "cocky")))],
    cam([C(0, [-8.4, 1.7, 8.3], [-1.0, 1.2, 8.1]), C(44, [-6.6, 1.5, 8.2], [-1.0, 1.1, 8.0])], 42, "rig"),
    [ride([K(0, 0), K(44, 8)], skip=[9, 8])]))
# 3. Kyle bolts on the hands; Brian is yanked off the ground
shots.append(shot("s3_sprint", 42, [
    brian_hang([P(0, FLAG, [0, 0, -16]), P(8, FLAG, [0, 0, -30]), P(30, FLAG, [0, 0, -84], "backOut")], faces((0, "surprised"), (16, "scream")),
               flap={"amp": [0, 0, 5], "period": 11}),
    kyle("handSprint", faces((0, "determined"), (26, "laugh")))],
    cam([C(0, [-7.0, 2.6, 22.0], [-1.2, 2.6, 8.0]), C(41, [-10.0, 3.0, 21.0], [-2.4, 2.6, 8.0])], 48, "rig"),
    [ride([K(0, 0), K(41, 150, "easeInQuad")], [K(0, 4), K(41, 30, "easeInQuad")], face="surprised", skip=[9, 1, 2, 8]),
     {"type": "sparks", "attach": "rig", "pos": [-1.0, 0.1, 8.0], "count": 26, "rateKeys": [K(0, 0), K(14, 0.3), K(41, 1)]}]))
# 4. Brian's face as he flies behind the seat
shots.append(shot("s3b_brian", 24, [
    brian_hang([P(0, FLAG, [0, 0, -68])], faces((0, "surprised"), (12, "hollowShock")), yaw=28, flap={"amp": [3, 0, 7], "period": 8}),
    kyle("handSprint", faces((0, "laugh")))],
    cam([C(0, [1.7, 1.5, 6.6], [-1.75, 1.75, 0.0]), C(23, [1.4, 1.4, 6.0], [-1.75, 1.75, 0.0])], 46, "seat0",
        shake=[{"f0": 0, "f1": 23, "ampDeg": [0.6, 0.6], "mode": "random"}]),
    [ride([K(0, 150), K(23, 300)], [K(0, 45)], face="scream", skip=[9, 8], streaks=[K(0, 1)])],
    motionBlur=[[0, 23]]))
# 5. the whole ride spins far too fast: the camera rides along, the world smears past
shots.append(shot("s4_fast", 54, [
    brian_hang([P(0, FLAG, [0, 0, -82])], faces((0, "scream")), yaw=55, flap={"amp": [0, 0, 8], "period": 9}),
    kyle("handSprint", faces((0, "laugh"))), nana(faces((0, "scream")))],
    cam([C(0, [-8.0, 4.6, 22.0], [-2.0, 4.6, 6.0]), C(53, [-6.0, 7.0, 25.5], [-1.0, 6.6, 4.0])], 64, "rig"),
    [ride([K(0, 0), K(53, 430)], [K(0, 50), K(53, 72, "easeOutQuad")], face="scream", streaks=[K(0, 0.6), K(53, 1)])],
    motionBlur=[[0, 53]]))
# 6. the hands: a blur and two showers of sparks
shots.append(shot("s5_hands", 33, [
    kyle("handSprint", faces((0, "determined")))],
    cam([C(0, [-11.6, 2.9, 9.6], [-1.05, 1.1, 8.0]), C(32, [-9.8, 2.3, 9.2], [-1.05, 0.95, 8.0])], 42, "rig",
        shake=[{"f0": 0, "f1": 32, "ampDeg": [0.4, 0.4], "mode": "random"}]),
    [ride([K(0, 0), K(32, 420)], [K(0, 60)], face="scream", skip=[9, 1, 8])] +
    [{"type": "sparks", "attach": "rig", "pos": [-1.1, 0.08, 8.0 + s * 0.95], "dir": [-0.2, 0.55, s], "count": 60, "life": 11, "speed": 0.42,
      "light": 4, "rateKeys": [K(0, 1)]} for s in (-1, 1)],
    motionBlur=[[0, 32]]))
# 6. ESCALATION: the crown takes off like a helicopter, past the Ferris wheel
shots.append(shot("s6_liftoff", 75, [
    brian_hang([P(0, FLAG, [0, 0, -66])], faces((0, "scream")), flap={"amp": [0, 0, 10], "period": 10}),
    kyle("handSprint", faces((0, "laugh"))), nana(faces((0, "scream")))],
    cam([C(0, [-27.5, 4.0, 7], [0, 8, 0]), C(20, [-27.5, 4.0, 7], [0, 9, 0]), C(74, [-28.5, 5.0, 7], [1, 31, -1], "easeInOutSine")], 76),
    [ride([K(0, 270), K(40, 810), K(74, 990, "easeOutSine")], [K(0, 66), K(74, 42)], [K(0, 0), K(14, 0.4), K(74, 36, "easeInQuad")], face="scream", streaks=[K(0, 1), K(74, 0.35)])],
    motionBlur="off"))
# 7. Brian, hanging on high above the fair; held shocked face
HANG = [0.75, 1.0, 1.75]
HEAD = [0.33, 0.2, 1.75]
shots.append(shot("s7_close", 60, [
    brian_hang([P(0, HANG, [0, 0, -26])], faces((0, "surprised")), yaw=0, flap={"amp": [0, 0, 3], "period": 13}),
    kyle("handSprint", faces((0, "laugh")))],
    cam([C(0, [1.7, 4.0, 12.6], [HEAD[0] - 0.4, HEAD[1] - 0.6, HEAD[2]]), C(59, [1.3, 3.0, 11.0], [HEAD[0] - 0.3, HEAD[1] - 0.3, HEAD[2]])], 42, "seat0"),
    [ride([K(0, 90), K(59, 210)], [K(0, 40)], [K(0, 38)], face="scream")]))

mode = "sheet" if "--sheet" in sys.argv else "board" if "--board" in sys.argv else "final"
def tile(i, f, name, camera=None):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name
    if t.get("motionBlur") == "off" or "motionBlur" not in t: t["motionBlur"] = "off"
    if camera: t["camera"] = camera
    return t
if mode == "sheet":
    out = [tile(0, 45, "v1_original"),
           tile(0, 45, "v2_establishing", cam([C(0, [-27, 13, 34], [0, 7, 0])], 58)),
           tile(1, 32, "v3_kyle"),
           tile(2, 36, "v4_yank"),
           tile(3, 12, "v4b_brian"),
           tile(4, 30, "v5_fast"),
           tile(5, 18, "v6_hands")]
elif mode == "board":
    out = [tile(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.25, 0.85)]
else:
    out = shots
total = sum(s["frames"] for s in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "swing_roblox_audio.wav")):
    doc["audio"] = "swing_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s")
