"""funny-milk-bag, Roblox part (720x1280, no captions).
usage: python -I projects/funny-milk-bag/make_final.py --sheet | --items
--sheet: 8 views of the snack bar -> sheet.json.  --items: 8 tiles of the milk and the props -> items.json."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
cast = {k: studio[k] for k in ("brian", "josh", "nana")}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

SET, LOOK = "snackBar", "INTERIOR_NEUTRAL"
TABLE_Y, CHAIR_Y, SEAT_Z = 2.45, 1.5, -2.35
KID = 0.85
LIGHT = {"lights": {"hemi": {"sky": "#fff2e2", "ground": "#8a7060", "intensity": 1.1},
                    "key": {"color": "#fff0da", "intensity": 2.0, "from": [-0.45, 0.75, 0.6], "shadow": True}}}

def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, rot=None, ease=None): return {"f": f, "pos": pos, **({"rot": rot} if rot else {}), **({"ease": ease} if ease else {})}
def cam(pos, target, fov=42): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}

def actor(who, pos, clip, face, y=0, yaw=0, **kw):
    return {"character": who, "pos": pos, "y": y, "yaw": yaw, "clips": [{"clip": clip, "at": -10}], "faces": [{"f": 0, "v": face}], **kw}
def kid(clip="tableSit", face="dotSmile", pos=None, y=CHAIR_Y, **kw):
    return actor("brian", pos or [0, SEAT_Z], clip, face, y=y, scale=KID, contactShadow=0, **kw)

def bag(pos, squeeze=0, swell=1, shake=0, **kw):
    return {"type": "milkBag", "keys": [P(0, pos)], "squeeze": [K(0, squeeze)], "swell": [K(0, swell)], "shake": [K(0, shake)], **kw}
def hand(pos, rot=None): return {"type": "povHand", "keys": [P(0, [pos[0], pos[1] - 0.3, pos[2]], rot)], "closeAt": -1, "sleeve": "#1d6e8c", "scale": 1.15}
def trumpet(pos, yaw, **kw): return {"type": "toyTrumpet", "keys": [P(0, pos)], "yaw": yaw, **kw}
TOY = trumpet([-1.55, TABLE_Y + 0.13, -0.5], -65, scale=0.85)
def flood(level, wave=0.34): return {"type": "milkFlood", "level": [K(0, level)], "wave": [K(0, wave)]}
def chairs(level, lst, wave=0.22): return {"type": "floatChairs", "list": lst, "level": [K(0, level)], "wave": [K(0, wave)]}
ADRIFT = [[-4.4, -1.6, 40], [4.6, -3.4, -70], [-3.2, -7.0, 160], [3.8, 3.0, 200]]

def shot(id, actors, camera, vfx, set_params=None, focus=(0, 2, -1), extent=14, at=30):
    return {"id": id, "frames": 1, "startAt": at, "set": SET, "setParams": set_params or {}, "look": LOOK, "lookOverrides": LIGHT,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx}

BAG = [0.95, TABLE_Y + 0.66, 0.45]
def write(name, shots):
    json.dump({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast}, "captions": []},
              open(os.path.join(D, name), "w", encoding="utf-8"), indent=1)
    print(name, len(shots), "tiles")

if "--sheet" in sys.argv:
    base = [kid(), actor("josh", [6.4, -1.4], "handsOnHips", "bigHappy", yaw=-75)]
    def view(id, pos, target, fov=47, extent=26):
        return shot(id, base, cam(pos, target, fov), [bag(BAG), hand(BAG), TOY], focus=(0, 2, -3), extent=extent)
    write("sheet.json", [
        view("opening", [0.3, 6.6, 8.8], [0.1, 3.0, -1.4], 42),
        view("wide", [0, 9, 24], [0, 4, -5], 50),
        view("table", [0, 7.6, 3.6], [0, 2.3, -0.8], 50),
        view("counter", [-2, 6, -2], [0.6, 4.6, -15], 55),
        view("window", [-3, 6.5, 1], [-9.4, 6, -16], 50),
        view("chair", [-1.6, 4.8, 3.8], [-5.4, 2.0, -1.4], 40),
        view("side", [14, 8, 8], [-2, 3, -6], 55),
        view("hero", [1.6, 4.4, 3.6], [0, 3.4, -2.3], 36),
    ])

if "--items" in sys.argv:
    write("items.json", [
        shot("1-squeeze", [kid(face="blank")], cam([0.5, 5.6, 7.0], [0.2, 3.2, -0.8], 36), [bag(BAG, 0.85), hand(BAG), TOY]),
        shot("2-swell", [kid(face="surprised"), actor("josh", [3.0, -0.5], "squeezeBag", "laugh", yaw=-68)],
             cam([-0.6, 6.0, 10.5], [0.7, 3.6, -0.8], 40), [bag([1.3, TABLE_Y + 1.6, 0.1], 0.6, 2.2, 0.05), TOY]),
        shot("3-burst", [kid("tableShock", "surprised")], cam([0.5, 5.6, 7.0], [0.2, 3.2, -0.8], 36),
             [bag(BAG, 1, until=0), hand(BAG), {"type": "milkBurst", "pos": [0.4, TABLE_Y + 1.35, 0.1], "dir": [-0.15, 0.1, -1], "at": 24, "size": 0.75, "spread": 0.75}, TOY]),
        shot("4-face", [kid("tableSit", "blank", blink=False)], cam([0.25, 4.3, 3.6], [0, 3.6, -2.3], 32),
             [{"type": "milkFace", "headOf": 0}]),
        shot("5-jet", [kid("tableShock", "surprised"), actor("josh", [2.0, -0.6], "hangOn", "scream", y=6.6, yaw=-25, contactShadow=0)],
             cam([0.5, 6.0, 17], [0.7, 7.0, -0.5], 48),
             [bag([1.7, TABLE_Y + 2.1, 0.1], 0.5, 1.6), {"type": "milkJet", "pos": [1.7, TABLE_Y + 2.9, 0.1], "to": [0.3, 14.5, -2.0], "at": 0, "width": 0.6}], extent=20),
        shot("6-flood", [kid("tableShock", "surprised", y=CHAIR_Y + 0.5), actor("nana", [2.9, -4.3], "chairSip", "bigHappy", y=2.3, yaw=-20, contactShadow=0)],
             cam([0.5, 8.5, 17], [0.3, 3.0, -3], 48),
             [flood(2.25, 0.38), chairs(2.25, ADRIFT + [[2.9, -4.4, -20]], 0.1), {"type": "teacup", "handOf": 1, "hands": "R"}], {"chairs": False, "tables": False}, extent=22),
        shot("7-captain", [kid("trumpetSit", "bigHappy", pos=[0, -0.3], y=TABLE_Y - 0.1)], cam([2.6, 5.4, 7.0], [0, 3.6, 0], 40),
             [flood(2.2), chairs(2.25, ADRIFT), {"type": "toyTrumpet", "mouthOf": 0, "scale": 0.85, "yaw": 62}], {"chairs": False, "tables": False}),
        shot("8-cookie", [kid("cookieDunk", "smug", pos=[0, -0.3], y=TABLE_Y - 0.1, blink=False)], cam([0.2, 4.9, 4.6], [0, 4.0, -0.3], 34),
             [flood(2.2), {"type": "milkFace", "headOf": 0, "kind": "mustache"},
              {"type": "bigCookie", "handOf": 0, "hands": "R", "scale": 0.55, "bite": 0, "offset": [0, 0.15, 0.25], "rot": [78, 0, 0]}], {"chairs": False, "tables": False}),
    ])


# ====================================================================== the 7 shots of the video, v2 (501 frames, 16.7 s)
def F_(*a): return [{"f": f, "v": v} for f, v in a]
def keys(*a): return [{"f": f, "pos": p} for f, p in a]
def move(fov, *k): return {"fov": fov, "keys": [{"f": f, "pos": p, "target": t, **({"ease": "easeInOutSine"} if f else {})} for f, p, t in k]}
def clips_(*a): return [{"clip": c, "at": at} for c, at in a]
def faces(*a): return [{"f": f, "v": v} for f, v in a]
def film(id, frames, actors, camera, vfx, set_params=None, focus=(0, 2, -1), extent=14, **kw):
    return {"id": id, "frames": frames, "set": SET, "setParams": set_params or {}, "look": LOOK, "lookOverrides": LIGHT,
            "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera, "vfx": vfx, **kw}
def who(name, pos, cl, fc, y=0, yaw=0, **kw):
    return {"character": name, "pos": pos, "y": y, "yaw": yaw, "clips": clips_(*cl), "faces": faces(*fc), "contactShadow": 0, **kw}
def brian_(cl, fc, pos=None, y=CHAIR_Y, **kw): return who("brian", pos or [0, SEAT_Z], cl, fc, y=y, scale=KID, **kw)
def sea(level, rings=None, wave=0.34): return {"type": "milkFlood", "level": level, "wave": wave if isinstance(wave, list) else F_((0, wave)), **({"rings": rings} if rings else {})}
def ride(*a): return {"to": "raft", "keys": [{"f": f, "pos": p, "ease": "easeInOutSine"} for f, p in a]}
FULL = {"type": "milkFace", "headOf": 0}
LIP = {"type": "milkFace", "headOf": 0, "kind": "mustache"}
HELD_BAG = lambda **kw: {"type": "milkBag", "handOf": 1, "hands": "both", **kw}
SEATED = TABLE_Y - 0.1

# every sound is placed from these (global frames), so picture and sound cannot drift apart
LEN = {"s1": 66, "s2": 51, "s3": 84, "s4": 48, "s5": 93, "s6": 54, "s7": 105}
START = {}
_t = 0
for _k, _n in LEN.items(): START[_k] = _t; _t += _n
EV = {"press": [(2, 8), (18, 24), (34, 44)], "pop": 46, "lick": [66 + 12, 66 + 18], "mmm": 66 + 24,
      "onemore": START["s3"] + 14, "bag": [(START["s3"] + 44, START["s3"] + 52), (START["s3"] + 60, START["s3"] + 68)], "burst": START["s4"] + 1,
      "flood": START["s5"], "hop": START["s5"] + 30, "land": START["s5"] + 50, "nana": START["s6"] + 8, "reach": START["s6"] + 34,
      "look": START["s7"] + 2, "plop": START["s7"] + 25, "lift": START["s7"] + 38, "bite": START["s7"] + 60, "chew": [START["s7"] + f for f in (68, 75, 82)],
      "giggle": START["s7"] + 86, "end": _t}

def shots():
    out = []
    # 1. as in the real clip: three slow squeezes, then it pops in his face
    squeeze = F_((0, 0.0), (2, 0.0), (8, 0.6), (16, 0.05), (18, 0.05), (24, 0.75), (32, 0.1), (34, 0.1), (44, 1.0))
    out.append(film("s1_pop", LEN["s1"], [brian_([("tableSit", -10), ("tableShock", 46)], [(0, "dotSmile"), (30, "uhOh"), (48, "blank")])],
        move(42, (0, [0.35, 6.7, 9.2], [0.15, 3.05, -1.2]), (45, [0.3, 6.4, 8.2], [0.15, 3.1, -1.2]), (49, [0.3, 6.5, 8.7], [0.1, 3.15, -1.3]), (65, [0.3, 6.4, 8.4], [0.05, 3.2, -1.4])),
        [{"type": "milkBag", "keys": keys((0, BAG), (34, BAG), (44, [BAG[0] - 0.15, BAG[1] + 0.2, BAG[2] - 0.2])), "squeeze": squeeze, "shake": F_((0, 0), (36, 0), (45, 0.05)), "until": 46},
         {**hand(BAG)},
         {"type": "milkBurst", "pos": [0.45, TABLE_Y + 1.45, 0.05], "dir": [-0.2, 0.12, -1], "at": 46, "size": 0.85, "spread": 0.75},
         {"type": "milkFace", "headOf": 0, "from": 50}, TOY], startAt=0))
    # 2. white face: he blinks, licks, likes it
    out.append(film("s2_face", LEN["s2"], [brian_([("tableSit", -10), ("tableYum", 24)], [(0, "blank"), (12, "lick"), (24, "yum")])],
        move(32, (0, [0.3, 4.45, 4.0], [0, 3.55, -2.3]), (50, [0.2, 4.2, 3.1], [0, 3.6, -2.3])), [FULL, TOY]))
    # 3. the cause: Josh holds it up, "One more!", and two clear squeezes blow it up like a balloon
    josh = who("josh", [2.85, -2.55], [("bagPress", -10)], [(0, "bigHappy"), (46, "laugh"), (70, "surprised")], yaw=-24, talk=[[14, 25], [29, 44]])
    out.append(film("s3_more", LEN["s3"], [brian_([("tableSit", -10), ("tableShock", 58)], [(0, "yum"), (30, "uhOh"), (60, "surprised")]), josh],
        move(43, (0, [0.6, 6.0, 11.4], [1.35, 3.9, -1.6]), (83, [0.7, 5.8, 10.0], [1.35, 4.05, -1.5])),
        [FULL, HELD_BAG(offset=[-0.3, -0.05, 0.35], squeeze=F_((0, 0.1), (44, 0.1), (52, 1.0), (60, 0.2), (68, 1.0), (76, 0.45), (83, 0.7)),
                        swell=F_((0, 1), (50, 1), (56, 1.4), (62, 1.35), (70, 1.85), (76, 1.9), (83, 2.35)), shake=F_((0, 0), (66, 0.0), (83, 0.12))), TOY]))
    # 4. geyser: Josh goes up with it, one slow turn
    fly = [{"f": 0, "pos": [2.85, -2.55], "y": 0}, {"f": 10, "pos": [2.6, -2.2], "y": 0.9}, {"f": 47, "pos": [1.7, -1.1], "y": 5.6}]
    whip = keys((0, [1.0, 15, -2.0]), (24, [-2.5, 14, -1.0]), (47, [2.5, 15, -2.0]))
    flyer = who("josh", [2.85, -2.55], [("hangOn", -10)], [(0, "scream")], path=fly, yawKeys=F_((0, -30), (10, -15), (47, 250)))
    out.append(film("s4_jet", LEN["s4"], [brian_([("tableShock", -10)], [(0, "surprised"), (24, "hollowShock")]), flyer],
        move(48, (0, [0.3, 5.6, 14.0], [0.9, 4.0, -0.6]), (47, [0.5, 6.0, 17.5], [0.8, 7.0, -0.7])),
        [FULL, HELD_BAG(offset=[0, 0.3, 0.1], swell=F_((0, 1.9), (10, 1.5)), shake=F_((0, 0.07)), squeeze=F_((0, 0.6))),
         {"type": "milkJet", "handOf": 1, "hands": "both", "offset": [0, 1.1, 0.1], "pos": [2.9, 5, -0.6], "to": [1.0, 15, -2.0], "toKeys": whip, "at": 2, "width": 0.55},
         {"type": "milkBurst", "pos": [2.6, 4.4, -0.3], "dir": [0, 1, 0.2], "at": 1, "size": 0.55, "spread": 0.8}, TOY],
        focus=(1, 3, -1), extent=18))
    # 5. one take: the milk rises, the chairs lift off, Brian hops from his chair onto the table, which starts to float
    up = F_((0, 0.05), (62, 2.05), (92, 2.2))
    calm = F_((0, 0.06), (48, 0.1), (72, 0.3))
    chairs = [[0, SEAT_Z - 0.15, 0, 0], [-4.6, -1.4, 40, -0.25], [4.8, -1.8, -70, 0.2], [-3.8, -6.8, 160, -0.2], [4.6, 2.6, 200, 0.2]]
    hop = ride((0, [0, CHAIR_Y, SEAT_Z]), (30, [0, CHAIR_Y, SEAT_Z]), (40, [0, TABLE_Y + 1.5, -1.45]), (50, [0, SEATED, -0.35]))
    out.append(film("s5_rise", LEN["s5"], [brian_([("tableShock", -10), ("hangOn", 30), ("tableSit", 50)], [(0, "surprised"), (28, "determined"), (52, "amazed"), (72, "bigHappy")], pos=[0, 0], attach=hop)],
        move(45, (0, [0.4, 6.8, 13.5], [0.2, 2.1, -1.4]), (48, [0.6, 7.0, 12.5], [0.1, 3.0, -1.0]), (92, [1.4, 7.4, 12.0], [0.0, 3.3, -0.6])),
        [FULL, {"type": "raftTable", "keys": keys((0, [0, 0, 0])), "level": up, "wave": calm},
         sea(up, [[0, 0, 4.2], [-4.6, -1.4, 1.4], [4.8, -1.8, 1.4]], wave=calm), {"type": "floatChairs", "list": chairs, "level": up, "wave": calm}, TOY],
        {"chairs": False, "tables": True, "hero": False}, extent=22))
    # 6. Nana sails by on a chair and hands him a giant cookie
    flat = F_((0, 2.2))
    nx = lambda f: 6.0 - 2.1 * min(1, f / 40)
    nana = who("nana", [5.0, 0.5], [("floatOffer", -10)], [(0, "happyArcs"), (30, "bigHappy")], yaw=-78,
               path=[{"f": 0, "pos": [5.0, 0.5], "y": 2.25}, {"f": 30, "pos": [3.8, 0.5], "y": 2.25}])
    out.append(film("s6_nana", LEN["s6"], [brian_([("tableSit", -10), ("takeCookie", 34)], [(0, "dotSmile"), (16, "amazed"), (40, "bigHappy")], pos=[0, 0], attach=ride((0, [-0.1, SEATED, 0.4])), yaw=55), nana],
        move(45, (0, [1.2, 6.8, 13.6], [1.7, 3.3, 0.3]), (53, [1.4, 6.6, 12.8], [1.6, 3.4, 0.3])),
        [LIP, {"type": "raftTable", "keys": keys((0, [0, 0, 0])), "level": flat},
         sea(flat), {"type": "floatChairs", "list": [[5.0, 0.5, -78, -1.2, 30]], "level": flat, "wave": F_((0, 0.05))},
         {"type": "bigCookie", "handOf": 1, "hands": "R", "scale": 0.72, "offset": [-0.7, 0.55, 0.7], "rot": [90, 90, 0]}],
        {"chairs": False, "tables": True, "hero": False}))
    # 7. he dips it in the sea, takes a big bite, chews, grins
    dip = [0.1, 2.4, 3.15]
    out.append(film("s7_cookie", LEN["s7"], [brian_([("cookieEat", -10)], [(0, "amazed"), (20, "playful"), (50, "scream"), (60, "yumChew"), (86, "smug")], pos=[0, 0], attach=ride((0, [0, SEATED, 1.35])), blink=False)],
        move(36, (0, [2.6, 6.2, 9.8], [0.1, 3.5, 1.6]), (22, [5.2, 6.4, 9.0], [0.1, 3.0, 2.2]), (38, [5.0, 6.3, 9.0], [0.1, 3.1, 2.2]), (58, [1.2, 5.1, 8.0], [0, 3.85, 1.5]), (104, [0.5, 4.9, 7.2], [0, 3.9, 1.5])),
        [LIP, {"type": "raftTable", "keys": keys((0, [0, 0, 0])), "level": flat}, sea(flat, [[0.1, 3.15, 0.8]]),
         {"type": "bigCookie", "handOf": 0, "headOf": 0, "hands": "both", "scale": 0.6, "offset": [0, -0.25, 0.32], "dip": dip, "wet": 33, "bite": 60,
          "path": [{"f": 0, "at": "hold"}, {"f": 12, "at": "hold"}, {"f": 26, "at": "dip"}, {"f": 36, "at": "dip"}, {"f": 47, "at": "hold"}, {"f": 58, "at": "mouth"}, {"f": 64, "at": "mouth"}, {"f": 78, "at": "hold"}]},
         {"type": "milkBurst", "pos": [0.1, 2.3, 3.15], "dir": [0, 1, 0.2], "at": 24, "size": 0.45, "spread": 0.9, "count": 70, "crown": False}],
        {"chairs": False, "tables": True, "hero": False}))
    return out

if not ({"--sheet", "--items"} & set(sys.argv)):
    film_shots = shots()
    total = sum(s["frames"] for s in film_shots)
    assert total == EV["end"], total
    json.dump(EV, open(os.path.join(D, "events.json"), "w", encoding="utf-8"), indent=1)
    if "--board" in sys.argv:
        only = [a.split("=")[1] for a in sys.argv if a.startswith("--only=")]
        picks = only[0].split(",") if only else None
        board = []
        for s in film_shots:
            for u in (0.3, 0.85):
                t = json.loads(json.dumps(s)); t["startAt"] = int(s["frames"] * u); t["frames"] = 1; t["id"] = f"{s['id']}_{int(u * 100)}"; board.append(t)
        if picks:   # --only=s7_cookie:26,s7_cookie:58
            by = {s["id"]: s for s in film_shots}; board = []
            for p in picks:
                sid, f = p.split(":"); t = json.loads(json.dumps(by[sid])); t["startAt"] = int(f); t["frames"] = 1; t["id"] = f"{sid}_{f}"; board.append(t)
        write("board.json", board)
    else:
        json.dump({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": film_shots, "cast": cast}, "captions": [], "audio": "milk_roblox_audio.wav"},
                  open(os.path.join(D, "final.json"), "w", encoding="utf-8"), indent=1)
        print("final.json", len(film_shots), "shots", total, "frames")
