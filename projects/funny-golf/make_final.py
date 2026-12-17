"""Writes final.json for the golf remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-golf/make_final.py [--sheet | --board]
--sheet: 8 review tiles -> sheet.json.  --board: two frames per shot -> board.json."""
import copy, json, math, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

# Brian keeps his cap and hair; the clothes are the real player's: black hoodie, grey jeans, tan boots
golf = copy.deepcopy(studio["brian"])
golf["outfit"] = {"torso": {"kind": "hoodie", "color": "#26252c", "cord": "#f4f2ee"}, "sleeves": {"color": "#26252c"},
                  "legs": {"color": "#63666f", "shoes": "#c8862e", "boots": True}}
lumped = copy.deepcopy(golf); lumped["accessories"] = {"bump": "#ff5a62"}
cast = {"brian": golf, "brianLump": lumped}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "RANGE_NIGHT"
BX, BZ, YAW = 1.2, 0.0, -34.0          # where Brian stands and the way he faces at address
BALL = [round(BX + 3.1 * math.sin(math.radians(YAW)), 2), 0.22, round(BZ + 3.1 * math.cos(math.radians(YAW)), 2)]
HEAD = [BX - 0.2, 6.15, BZ + 0.2]      # top of the lump
MOON = [-70, 100, -230]

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def B(f, pos, arc=None, ease=None, scale=None): return {"f": f, "pos": pos, **({"arc": arc} if arc else {}), **({"ease": ease} if ease else {}), **({"scale": scale} if scale else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def cam(keys, fov=48, **kw): return {"fov": fov, "keys": keys, **kw}
def brian(clips, fs, who="brian", yaw=YAW, club=True, **kw):
    a = {"character": who, "pos": [BX, BZ], "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": fs, **kw}
    if club: a["prop"] = "golfClub"
    return a
def ball(keys, **kw): return {"type": "golfBall", "keys": keys, **kw}
def moon(keys, radius=16, **kw): return {"type": "moon", "keys": keys, "radius": radius, **kw}
def sparks(pos, f0, f1, count=40, speed=0.4, d=None):
    return {"type": "sparks", "pos": pos, "count": count, "speed": speed, "life": 10, "light": 3, "dir": d or [0, 0.8, 0],
            "rateKeys": [K(0, 0), K(f0, 0), K(f0 + 1, 1), K(f1, 1), K(f1 + 2, 0)]}
def shot(id, frames, actors, camera, vfx, **kw):
    s = {"id": id, "frames": frames, "set": "golfRange", "look": LOOK, "shadow": {"focus": [1, 1, 1], "extent": 14}, "actors": actors, "camera": camera, "vfx": vfx}
    s.update(kw); return s

MAIN = [-5.7, 6.8, 11.0], [0.2, 2.5, 0.8]
shots = []
# 1. the original: address, swing, spin, the ball bounces off the far net and comes back onto his head
BOUNCE = [-15, 8, -32]
shots.append(shot("s1_swing", 108, [
    brian([("golfAddress", 0), ("golfSwing", 23), ("golfStand", 66), ("golfLookUp", 72), ("golfBonk", 86)],
          faces((0, "determined"), (50, "cocky"), (76, "surprised"), (86, "hollowShock")), "brianLump", bumpAt=87,
          yawKeys=[K(0, YAW), K(48, YAW), K(74, YAW - 360, "easeOutQuad")])],
    cam([C(0, MAIN[0], MAIN[1]), C(44, [-5.5, 6.6, 10.6], [0.2, 2.5, 0.8]), C(58, [-5.6, 7.0, 11.0], [-0.8, 3.2, -0.5], "easeOutCubic"),
         C(84, [-5.2, 6.8, 10.4], [0.8, 3.4, 0.3], "easeInOutSine"), C(107, [-4.4, 6.4, 9.2], [1.1, 3.8, 0.1])], 48,
        shake=[{"f0": 86, "f1": 96, "ampDeg": [0.9, 0.9], "mode": "random", "decay": 0.78}]),
    [ball([B(45, BALL), B(62, BOUNCE, 3, "easeOutQuad", 2.4), B(86, HEAD, 3.5, "easeInQuad"), B(104, [-2.6, 0.22, 4.2], 3.2)]),
     sparks(BOUNCE, 62, 64, 60, 0.6), sparks(HEAD, 86, 87, 24, 0.25)]))
# 2. close: the lump, and he is furious
shots.append(shot("s2_angry", 36, [brian([("golfStand", 0), ("headShake", 16)], faces((0, "hollowShock"), (10, "grittedAngry")), "brianLump", yaw=-16)],
    cam([C(0, [-1.4, 5.3, 8.6], [1.1, 4.7, 0.1]), C(35, [-1.0, 5.1, 7.4], [1.1, 4.8, 0.1])], 38), []))
# 3. the angry swing: the ball leaves for the sky
shots.append(shot("s3_smash", 66, [brian([("golfSmash", 0)], faces((0, "grittedAngry"), (30, "determined"), (44, "amazed")), "brianLump")],
    cam([C(0, [-4.6, 1.3, 9.0], [0.6, 3.5, 0.6]), C(30, [-4.0, 1.3, 8.0], [0.6, 3.6, 0.6]),
         C(58, [-4.0, 1.4, 8.0], [-16, 24, -40], "easeInOutSine")], 54,
        shake=[{"f0": 30, "f1": 42, "ampDeg": [1.2, 1.2], "mode": "random", "decay": 0.8}]),
    [ball([B(30, BALL), B(38, [-7, 8, -10]), B(66, [-62, 96, -200], None, "easeOutQuad", 9)], trail=26, radius=0.26),
     sparks([BALL[0], 0.2, BALL[2]], 30, 33, 90, 0.55, [-0.5, 0.7, -0.5]),
     moon([B(0, MOON)])], setParams={"dispenser": False}))
# 4. silence: he looks for it, and thinks he won
shots.append(shot("s4_watch", 42, [brian([("golfLookFar", 0), ("handsOnHips", 24)], faces((0, "thinking"), (24, "smug")), "brianLump", yaw=-22)],
    cam([C(0, [-2.6, 3.4, 9.6], [1.0, 4.3, 0.1]), C(41, [-2.2, 3.4, 8.8], [1.0, 4.4, 0.1])], 46), [], motionBlur="off"))
# 5. the Moon: tink, dent, cracks, and it comes loose
HIT = [MOON[0], MOON[1], MOON[2] + 17]
SPACE = {"fog": {"color": "#07060c", "density": 0.0}}
shots.append(shot("s5_moon", 54, [],
    cam([C(0, [MOON[0] + 6, MOON[1] - 40, MOON[2] + 90], MOON), C(18, [MOON[0] + 3, MOON[1] - 36, MOON[2] + 80], MOON, "easeOutSine"),
         C(53, [MOON[0], MOON[1] - 36, MOON[2] + 84], [MOON[0] + 1, MOON[1] - 4, MOON[2]])], 44,
        shake=[{"f0": 20, "f1": 34, "ampDeg": [1.4, 1.4], "mode": "random", "decay": 0.85}]),
    [moon([B(0, MOON), B(30, MOON), B(53, [MOON[0] + 3, MOON[1] - 11, MOON[2] + 12], None, "easeInQuad")], hitAt=20),
     ball([B(0, [MOON[0] + 15, MOON[1] - 34, MOON[2] + 44]), B(20, HIT, None, "easeOutQuad"), B(44, [MOON[0] - 16, MOON[1] - 20, MOON[2] + 40], 6)], radius=1.0)],
    lookOverrides=SPACE))
# 6. it is coming: the cracked Moon swells behind the nets; he turns round to us with it at his back
shots.append(shot("s6_fall", 66, [brian([("golfLookUp", 0), ("golfOhNo", 40)], faces((0, "surprised"), (40, "hollowShock")), "brianLump", yaw=192,
                                        yawKeys=[K(0, 192), K(30, 192), K(42, 354, "easeInOutQuad")])],
    cam([C(0, [2.0, 4.6, 13.0], [-3.4, 9.4, -12]), C(30, [1.9, 4.3, 12.4], [-3.2, 9.6, -12]), C(65, [1.5, 4.2, 11.0], [-0.6, 8.2, -12], "easeInOutSine")], 60,
        shake=[{"f0": 0, "f1": 40, "ampDeg": [0.25, 0.25], "mode": "random"}, {"f0": 41, "f1": 65, "ampDeg": [0.55, 0.55], "mode": "random"}]),
    [moon([B(0, [-44, 66, -205], scale=1.2), B(65, [-14, 36, -146], ease="easeInQuad", scale=3.6)], halo=0.55, cracked=True, shards=40)], motionBlur="off"))
# 7. close: his face, the Moon filling the sky behind him; the little ball arrives last: tok
MOONLIT = {"lights": {"hemi": {"sky": "#b4c4ff", "ground": "#463c58", "intensity": 1.5}, "key": {"color": "#dbe6ff", "intensity": 2.4, "from": [-0.45, 0.7, 0.6], "shadow": True}}}
shots.append(shot("s7_close", 75, [brian([("golfLookUp", 0), ("golfBonk", 52)], faces((0, "hollowShock"), (52, "surprised"), (62, "hollowShock")), "brianLump", yaw=-6, club=False)],
    cam([C(0, [0.2, 5.1, 9.6], [1.1, 4.85, 0.1]), C(52, [0.5, 5.0, 7.7], [1.1, 5.0, 0.1], "easeOutSine"), C(74, [0.55, 5.0, 7.5], [1.1, 4.95, 0.1])], 38,
        shake=[{"f0": 0, "f1": 74, "ampDeg": [0.18, 0.18], "mode": "random"}]),
    [moon([B(0, [13, 33, -146], scale=1.8), B(74, [11, 30, -136], scale=2.1)], halo=0.4, cracked=True, shards=30, tint="#97a2c4"),
     ball([B(40, [HEAD[0] - 0.3, 11.5, HEAD[2]]), B(52, HEAD, ease="easeInQuad"), B(70, [HEAD[0] - 3.2, 3.0, HEAD[2] + 1.0], 1.6)], trail=8)],
    lookOverrides=MOONLIT, motionBlur="off"))

mode = "sheet" if "--sheet" in sys.argv else "board" if "--board" in sys.argv else "final"
def tile(i, f, name, camera=None):
    t = copy.deepcopy(shots[i]); t["frames"] = 1; t["startAt"] = f; t["id"] = name; t["motionBlur"] = "off"
    if camera: t["camera"] = camera
    return t
if mode == "sheet":
    out = [tile(0, 6, "v1_original"),
           tile(0, 6, "v2_wide", cam([C(0, [-16, 15, 26], [0, 0, -10])], 52)),
           tile(0, 0, "v3_front", cam([C(0, [-4.2, 4.0, 8.6], [1.2, 3.0, 0])], 40)),
           tile(0, 90, "v4_bonk"),
           tile(0, 38, "v5_swing"),
           tile(1, 24, "v6_lump"),
           tile(4, 31, "v7_moon"),
           tile(5, 60, "v8_fall")]
elif mode == "board":
    out = [tile(i, int(round(u * (s["frames"] - 1))), f'{s["id"]}_{int(u * 100)}') for i, s in enumerate(shots) for u in (0.3, 0.85)]
else:
    out = shots
total = sum(s["frames"] for s in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "golf_roblox_audio.wav")):
    doc["audio"] = "golf_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s")
