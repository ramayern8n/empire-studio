# the timed shots of the Roblox part (imported by make_final.py)
RED, CORGI = [-1.4, 0, -0.5], [1.4, 0, -0.5]
CAKE = [-0.25, 0.95, 2.0]
BUTT_YAW = 146
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, ease=None): return {"f": f, "pos": pos, **({"ease": ease} if ease else {})}
def C(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def faces(*p): return [{"f": f, "v": v} for f, v in p]
def dog(kind, keys, yaw, fc, **kw):
    return {"type": "pupDog", "kind": kind, "scale": 0.84, "keys": keys, "yaw": yaw, "faces": fc, **kw}
def cake(**kw): return {"type": "birthdayCake", "pos": CAKE, "scale": 0.92, **kw}
def cam(keys, fov, **kw): return {"fov": fov, "keys": keys, **kw}
def shake(f0, f1, a, decay=0.85): return {"f0": f0, "f1": f1, "ampDeg": [a, a], "mode": "random", "decay": decay}
def brian(who, pos, clips, fc, yaw=0, **kw):
    a = {"character": who, "pos": pos, "clips": [{"clip": c, "at": t} for c, t in clips], "faces": fc, "blink": False, **kw}
    if "yawKeys" not in kw: a["yaw"] = yaw
    return a
def shot(id, frames, vfx, camera, actors=(), set="livingRoom", look="PARTY_EVENING", **kw):
    return {"id": id, "frames": frames, "set": set, "look": look, "shadow": {"focus": [0, 1, 0], "extent": 11 if set == "livingRoom" else 24},
            "actors": list(actors), "camera": camera, "vfx": vfx, **kw}

# lighter tip = Brian's feet + (-1.57, 2.4, 4.07): the x of each candle gives where he stands while lighting it
CANDLE_X = [-0.32, -0.17, -0.08, 0.04, 0.16, 0.24, 0.36]
LIT_AT = [6, 12, 18, 24, 30, 36, 42]
light_x = [round(CAKE[0] + 0.92 * x + 1.57, 2) for x in CANDLE_X]
LZ = -2.05
# turned 40 degrees, the same tip sits (-3.82, +2.11) from his feet
side_x = [round(CAKE[0] + 0.92 * x + 3.82, 2) for x in CANDLE_X]
SZ = -0.1

def hops(x0, z0, x1, z1, f0, f1, n=5, up=0.22):
    keys = [P(0, [x0, 0, z0])]
    for i in range(n * 2 + 1):
        u = i / (n * 2)
        keys.append(P(int(round(f0 + (f1 - f0) * u)), [round(x0 + (x1 - x0) * u, 2), up if i % 2 else 0, round(z0 + (z1 - z0) * u, 2)]))
    return keys

SHOTS = [
    # 1. the same moment as the real clip; Brian walks in behind with a present
    shot("s1_same", 60,
         [dog("red", [P(0, RED)], [K(0, 8)], faces((0, "serious"), (40, "curious")), headPitch=[K(0, 9), K(30, 9), K(44, -12)], headYaw=[K(0, 0), K(30, 0), K(44, 34)], look=[K(0, [8, 12]), K(32, [8, 12]), K(42, [14, -6])]),
          dog("corgi", [P(0, CORGI)], [K(0, BUTT_YAW)], faces((0, "cheeky"), (44, "happy")), headYaw=[K(0, -95)], wag=[K(0, 0), K(36, 0), K(44, 1)]),
          cake(outAt=-8), {"type": "fartPuff", "pos": [0.75, 1.55, 0.55], "dir": [-0.75, 0.1, 0.75], "t0": -18, "dur": 9, "count": 16}],
         cam([C(0, [0, 4.5, 12.4], [0, 2.15, 0]), C(30, [0, 4.55, 12.5], [0, 2.3, 0]), C(59, [0, 4.8, 12.2], [0, 2.8, -0.5], "easeInOutSine")], 43),
         [brian("brian", [6.05, -2.1], [("walk", 0), ("holdGift", -20)], faces((0, "neutralTalk"), (44, "surprised")), prop="gift",
                path=[{"f": 0, "pos": [6.05, -2.1]}, {"f": 40, "pos": [0.3, -2.1]}], yawKeys=[K(0, -90), K(34, -90), K(44, 0)])]),
    # 2. close: amazed, then an idea: the lighter
    shot("s2_idea", 24, [cake(outAt=-90), dog("corgi", [P(0, [2.4, 0, -0.6])], [K(0, -20)], faces((0, "happy")))],
         cam([C(0, [0.0, 5.0, 6.8], [0.05, 4.5, -2.1]), C(23, [0.0, 4.95, 6.1], [0.0, 4.55, -2.1])], 36),
         [brian("brian", [0.3, -2.1], [("holdUp", 8)], faces((0, "amazed"), (11, "cocky")), prop="lighter")]),
    # 3. he lights every candle again (from the side of the table, so the lighter shows in profile)
    shot("s3_relight", 54,
         [dog("red", [P(0, [-1.35, 0, -0.8])], [K(0, 30)], faces((0, "curious"), (30, "serious")), look=[K(0, [18, 8])], headPitch=[K(0, 6)]),
          dog("corgi", [P(0, [2.1, 0, -0.9])], [K(0, -18)], faces((0, "happy")), wag=[K(0, 1)], headRoll=[K(0, -7)]),
          cake(outAt=-90, relight=LIT_AT)],
         cam([C(0, [-0.6, 3.9, 12.0], [0.95, 2.6, 0.4]), C(53, [-0.2, 3.7, 10.8], [0.9, 2.65, 0.4], "easeInOutSine")], 44),
         [brian("brian", [side_x[0], SZ], [("lightCandles", -20)], faces((0, "determined"), (16, "amazed"), (44, "laugh")), yaw=-40, prop="lighter",
                path=[{"f": 0, "pos": [side_x[0], SZ]}] + [{"f": f - 2, "pos": [x, SZ]} for f, x in zip(LIT_AT, side_x)])]),
    # 4. the corgi turns round and takes aim; the other dog knows what is coming and tiptoes away
    shot("s4_aim", 48,
         [dog("red", hops(-1.55, -0.55, -4.3, -1.5, 27, 47), [K(0, 24), K(24, 24), K(34, -40)], faces((0, "curious"), (16, "wow"), (25, "scared")), headYaw=[K(0, 0), K(30, 0), K(38, 55)], look=[K(0, [20, 6])]),
          dog("corgi", [P(0, CORGI), P(4, [1.4, 0, -0.5]), P(10, [1.4, 0.45, -0.5], "easeOutQuad"), P(16, [1.4, 0, -0.5], "easeInQuad")],
              [K(0, -20), K(4, -20), K(16, BUTT_YAW)], faces((0, "happy"), (8, "cheeky"), (30, "effort")),
              headYaw=[K(0, 0), K(8, 0), K(20, -122)], aim=[K(0, 0), K(20, 0), K(36, 1)]),
          cake()],
         cam([C(0, [-0.5, 3.8, 11.8], [0.0, 2.55, 0]), C(47, [-0.1, 3.5, 10.2], [0.1, 2.35, 0.1], "easeInOutSine")], 42),
         [brian("brian", [light_x[3], LZ], [("lightCandles", -20)], faces((0, "amazed"), (20, "bigHappy"), (38, "surprised")), prop="lighter")]),
    # 5. silence, the strain... and the gas meets the flame
    shot("s5_strain", 24,
         [dog("corgi", [P(0, CORGI)], [K(0, BUTT_YAW)], faces((0, "effort")), headYaw=[K(0, -122)], aim=[K(0, 1)]),
          cake(lean=24), {"type": "fartPuff", "pos": [0.75, 1.6, 0.55], "dir": [-0.75, 0.32, 0.75], "t0": 9, "dur": 8, "count": 30},
          {"type": "gasFlash", "pos": [-0.25, 2.4, 2.0], "t0": 18}],
         cam([C(0, [-1.5, 2.9, 7.6], [0.45, 1.95, 0.7]), C(23, [-1.25, 2.75, 6.7], [0.4, 1.95, 0.8])], 40,
             shake=[{"f0": 0, "f1": 17, "ampDeg": [0.25, 0.25], "mode": "random"}, shake(18, 23, 1.6, 0.95)]), motionBlur="off"),
    # 6. from the street
    shot("s6_outside", 48, [{"type": "houseBlast", "t0": 7}],
         cam([C(0, [1.0, 4.4, 33], [0, 6.4, -4]), C(47, [0.4, 4.6, 36], [0, 7.2, -4], "easeOutSine")], 46,
             shake=[shake(7, 30, 2.2, 0.86)]), set="houseNight", look="TOAD_NIGHT", motionBlur="off"),
    # 7. the aftermath
    shot("s7_after", 54,
         [dog("red", [P(0, [-2.5, 0, -1.0])], [K(0, 30)], faces((0, "wow"), (26, "serious")), headRoll=[K(0, 8)], look=[K(0, [16, -4]), K(30, [16, -4]), K(38, [4, 0])]),
          dog("corgi", [P(0, [1.6, 0, -0.3])], [K(0, -14)], faces((0, "proud"), (30, "happy")), wag=[K(0, 1)], headRoll=[K(0, -8)]),
          cake(roast=True)],
         cam([C(0, [0, 4.7, 13.4], [0, 2.75, -0.5]), C(53, [0, 4.6, 12.0], [0, 2.95, -0.5], "easeOutSine")], 43),
         [brian("brianSoot", [0.05, -2.0], [("holdUp", -20)], faces((0, "sootStare"), (34, "sootBlink"), (38, "sootStare")), prop="lighter")],
         setParams={"scorched": True}),
    # 8. his face
    shot("s8_close", 81,
         [{"type": "steam", "pos": [0.0, 6.0, -1.3], "count": 11, "spread": 1.2, "rise": 1.7, "size": 1.25, "color": "#4e4844", "opacity": 0.9, "period": 46}],
         cam([C(0, [0.25, 4.85, 7.4], [-0.15, 4.5, -1.9]), C(52, [0.2, 4.8, 6.3], [-0.1, 4.55, -1.9], "easeOutSine"), C(80, [0.2, 4.8, 6.2], [-0.1, 4.55, -1.9])], 34),
         [brian("brianSoot", [0.0, -1.9], [("holdUp", -20)], faces((0, "sootStare"), (20, "sootBlink"), (24, "sootStare"), (41, "sootBlink"), (45, "sootStare")), yaw=12, prop="lighter")],
         setParams={"scorched": True}),
]
