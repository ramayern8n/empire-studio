"""grandma soup: builds final.json (shots + captions), board.json (stills) and cues.json (voices and sounds) from the
voice lines. Run: python make.py. Times are global frames at 30 fps until a shot turns them into local ones."""
import copy, json, math, pathlib, re

here = pathlib.Path(__file__).parent
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))
WORDS = {int(k): v for k, v in json.loads((here / "words.json").read_text(encoding="utf-8")).items()}
FPS = 30

# Kyle washing the cart in the last part: the same boy, in an apron
CAST["kyleApron"] = copy.deepcopy(CAST["kyle"])
CAST["kyleApron"]["outfit"]["torso"] = {"kind": "baker", "color": "#c4232b", "apron": "#f2ead8"}
CAST["kyleApron"].pop("accessories", None)
CAST["kyleApron"]["face"] = {"friendly": True, "brow": "#0e0b0b"}

VOICE_OF = {"stranger": "judge", "kyleApron": "kyle"}
VO = {2, 3, 4, 12, 13}  # Brian narrating: nobody's mouth moves

# ------------------------------------------------------------------ timeline: lines (with the pause before) and action beats
TL = [(1, 0), (2, 6), (3, 5), ("beat", "rewind", 12),
      (4, 4), ("beat", "sip", 30), (5, 2), ("beat", "float", 24), ("beat", "stranger", 76), (6, 4), (7, 6), (8, 8),
      ("beat", "stomp", 34), (9, 2), ("beat", "kick", 58), (10, 2), ("beat", "card", 44), (11, 2), ("beat", "leave", 20),
      (12, 8), (13, 6), (14, 14), ("beat", "smile", 12), (15, 6), ("beat", "note", 30),
      ("beat", "foodday", 34), (16, 2), (17, 8), (18, 4), (19, 8), (20, 8),
      ("beat", "stir", 46), (21, 4), (22, 6), (23, 6), ("beat", "chug", 46), ("beat", "puff", 30), ("beat", "launch", 56),
      ("beat", "cardfall", 40), ("beat", "read", 56), ("beat", "sky", 20),
      (24, 4), (25, 8), (26, 4), ("beat", "higher", 34), (27, 6), (28, 6), ("beat", "plane", 70), (29, 4), ("beat", "quiet", 36),
      (30, 2), (31, 14), ("beat", "down", 34), (32, 6), ("beat", "drop", 40), (33, 8), ("beat", "land", 22),
      ("beat", "hat", 40), (34, 2), (35, 12), ("beat", "cheer", 44), ("beat", "wash", 56), ("beat", "bowl", 62),
      (36, 4), (37, 12), ("beat", "rocks", 26), ("beat", "lift", 40), (38, 0), ("beat", "end", 56)]
S, E, BEAT = {}, {}, {}
t = 0
for item in TL:
    if item[0] == "beat":
        BEAT[item[1]] = (t, t + item[2]); t += item[2]
    else:
        n, gap = item; t += gap; S[n] = t; t += math.ceil(WORDS[n]["dur"] * FPS); E[n] = t
TOTAL = t
B = {k: v[0] for k, v in BEAT.items()}


def W(n, i):
    """global frame of word i of line n"""
    ws = WORDS[n]["words"]
    return S[n] + round(ws[min(i, len(ws) - 1)][1] * FPS)


def speech(who, a, b):
    """local ranges in which `who` is speaking during the shot [a, b)"""
    who = VOICE_OF.get(who, who)
    out = []
    for n, L in WORDS.items():
        if L["who"] != who or n in VO or E[n] <= a or S[n] >= b:
            continue
        runs = []
        for _, s, e in L["words"]:
            f0, f1 = S[n] + round(s * FPS), S[n] + round(e * FPS)
            if runs and f0 - runs[-1][1] <= 3:
                runs[-1][1] = max(runs[-1][1], f1)
            else:
                runs.append([f0, f1])
        out += [[max(0, f0 - a), min(b - a, f1 - a)] for f0, f1 in runs if f1 > a and f0 < b]
    return out


# ------------------------------------------------------------------ actors, camera, sounds
def A(who, x, z, yaw=0, face="neutralTalk", clips=(), faces=(), **kw):
    d = {"character": who, "pos": [x, z], "_face": face, "_faces": list(faces), "_clips": list(clips)}
    if yaw is not None:  # walkers face the way they go
        d["yaw"] = yaw
    d.update(kw)
    return d


def cam(target, dist, yaw=0.0, pitch=4.0):
    y, p = math.radians(yaw), math.radians(pitch)
    return [round(target[0] + dist * math.sin(y) * math.cos(p), 3), round(target[1] + dist * math.sin(p), 3), round(target[2] + dist * math.cos(y) * math.cos(p), 3)]


def K(f, target, dist, yaw=0.0, pitch=4.0, ease=None):
    d = {"f": f, "pos": cam(target, dist, yaw, pitch), "target": [round(v, 3) for v in target]}
    if ease:
        d["ease"] = ease
    return d


def push(n, target, dist, yaw=0.0, pitch=4.0, amount=0.07):
    """the everyday move: a slow push in over the whole shot"""
    return [K(0, target, dist, yaw, pitch), K(n, target, dist * (1 - amount), yaw, pitch, "easeOutSine")]


CUES = []


def sfx(f, name, gain=0.0):
    CUES.append({"f": int(f), "name": name, "gain": gain})


SHOTS = []


def shot(a, set_, actors, camera, vfx=(), shake=(), shadow=None, note="", look=None, params=None):
    """a shot that starts at global frame `a` (it ends where the next one starts)"""
    SHOTS.append(dict(a=a, set=set_[0], look=look or set_[1], actors=actors, camera=camera, vfx=vfx if callable(vfx) else list(vfx), params=set_[2] if params is None else params, shake=list(shake), shadow=shadow, note=note))


def build():
    out = []
    for i, s in enumerate(SHOTS):
        a, b = s["a"], (SHOTS[i + 1]["a"] if i + 1 < len(SHOTS) else TOTAL)
        n = b - a
        assert n > 0, (i, s["note"], a, b)
        val = lambda v: v(n) if callable(v) else v
        actors = []
        for d in s["actors"]:
            d = dict(d)
            who, face, faces, clips = d["character"], d.pop("_face"), d.pop("_faces"), d.pop("_clips")
            d["faces"] = [{"f": 0, "v": face}] + [{"f": max(0, f - a), "v": v} for f, v in faces if f < b]
            if clips:
                d["clips"] = [{"clip": c, "at": (at - a if at >= 0 else 0)} for c, at in clips]
            talk = speech(who, a, b)
            if talk and not d.pop("mute", False):
                d["talk"] = talk
            d.pop("mute", None)
            actors.append(d)
        shot_ = {"id": f"s{i:02d}", "frames": n, "set": s["set"], "look": s["look"], "setParams": s["params"], "actors": actors,
                 "camera": {"fov": 47, "keys": val(s["camera"])}, "vfx": [dict(v) for v in val(s["vfx"])],
                 "shadow": s["shadow"] or {"focus": [0, 0, -3], "extent": 26}}
        if s["shake"]:
            shot_["camera"]["shake"] = [{"f0": f0 - a, "f1": f1 - a, "ampDeg": amp, "mode": "random", "decay": 0.1} for f0, f1, amp in s["shake"]]
        out.append(shot_)
    return out


HEAD = 4.45  # camera height that puts a standing face a little above the middle of the frame


def close(x, z, dist=9.6, yaw=0.0, pitch=3.0, up=0.3, amount=0.08):
    return lambda n: push(n, (x, HEAD + up, z), dist, yaw, pitch, amount)


# ------------------------------------------------------------------ places
YARD = ("schoolyard", "BACKYARD_DAY", {"name": "SUNNY HILL SCHOOL", "bench": False, "fair": True})
GYM = ("auraGym", "GYM_DAY", {"banner": ["FOOD DAY", "the winner sells lunch ALL YEAR"], "food": True})
SKY = ("flightSky", "BACKYARD_DAY", {})

CART = (-0.6, -2.0)
DOWN = -200  # a tipAt this far in the past = the cart already lies on its side


def cart(**kw):
    return {"type": "soupCart", "pos": [CART[0], 0, CART[1]], **kw}


def pot(i, **kw):
    return {"type": "soupPot", "handOf": i, "radius": 1.02, "height": 1.1, "offset": [0, 0, 0.35], **kw}


def bowl(i, **kw):
    return {"type": "soupBowl", "handOf": i, "scale": 1.3, **kw}


def text(at, pos, words, color="#ffffff", size=1.0, dur=24, **kw):
    return {"type": "popText", "at": at, "pos": pos, "text": words, "color": color, "size": size, "dur": dur, **kw}


ROOF_Y = 8.4
ROOF = {"type": "props", "items": [
    {"size": [13, 8, 7], "color": "#b8604a", "pos": [0, 4, -1]}, {"size": [13.8, 0.4, 7.8], "color": "#9aa0ac", "pos": [0, 8.2, -1]},
    {"size": [13.8, 1.0, 0.45], "color": "#e8dcc4", "pos": [0, 8.9, -4.75]}, {"size": [0.45, 1.0, 7.8], "color": "#e8dcc4", "pos": [-6.7, 8.9, -1]}, {"size": [0.45, 1.0, 7.8], "color": "#e8dcc4", "pos": [6.7, 8.9, -1]},
    *[{"size": [1.7, 1.9, 0.12], "color": "#bfe4ff", "pos": [x, y, 2.56], "glow": 0.2} for x in (-4.2, -1.4, 1.4, 4.2) for y in (2.4, 5.6)]]}


def flyer(y0, y1=None, x=0.0, z=-1.0, face="terror", pitch=180, clips=(("dropFlail", -1),), faces=(), who="kyle", yaw=0, keys=None, pkeys=None, yawKeys=None):
    """Kyle in the air; y is where his feet would be if he stood upright, so upside down his head is near y + 1.2"""
    start = pkeys[0]["v"] if pkeys else pitch  # upside down, he turns round so that his face stays to the camera
    d = A(who, x, z, yaw + (180 if start == 180 else 0), face, list(clips), list(faces))
    d["_air"] = (x, z, y0, y0 + 0.8 if y1 is None else y1)
    d["pitchKeys"] = pkeys or [{"f": 0, "v": pitch - 6}, {"f": 45, "v": pitch + 8, "ease": "easeInOutSine"}, {"f": 90, "v": pitch - 6, "ease": "easeInOutSine"}]
    d["contactShadow"] = 0
    if yawKeys:
        d["yawKeys"] = yawKeys
    d["_keys"] = keys
    return d


def air(d, n):
    """the flight path over a shot of n frames"""
    x, z, y0, y1 = d.pop("_air")
    keys = d.pop("_keys") or [(0, y0), (n, y1)]
    d["path"] = [{"f": f, "pos": [x, z], "y": y} for f, y in keys]
    d["pos"] = [x, z]
    return d


def ladle(i, **kw):
    return {"type": "ladle", "handOf": i, "hands": "R", **kw}


# =================================================================== 1. hook: Kyle is flying
shot(0, YARD, [flyer(6.2, 8.0, z=-2, face="scream")],
     lambda n: [K(0, (0, 8.8, -2), 17.5, 0, -16), K(n, (0, 9.8, -2), 12.5, 4, -16, "easeOutSine")],
     [ladle(0), text(4, [-1.8, 13.2, -2], "HELP!", "#ffd23c", 0.9, 30)], shake=[(W(1, 1), E[1], [0.7, 0.6])], note="kyle flies")
sfx(0, "whistle_fall", -8); sfx(2, "whoosh_air", -3)
shot(S[2] - 3, YARD, [A("brian", 0.4, 0, 0, "surprised", [("lookUpHigh", -1)], faces=[(W(2, 2), "worried")])], close(0.4, 0, 9.4, -6, -2), note="thats my bully")
shot(S[3] - 3, YARD, [A("nana", 2.9, -2.4, -12, "bigHappy", [("wave", S[3] + 2)])],
     lambda n: push(n, (2.2, HEAD - 0.2, -2.4), 12.5, -8, 5, 0.1), [cart()], note="grandmas fault")
sfx(S[3] + 4, "bell_pop", -8)

# =================================================================== 2. yesterday: the soup cart
r0 = B["rewind"]
JOSH = (-3.7, 0.6)
shot(r0, YARD, [A("nana", 2.9, -2.4, -18, "bigHappy"), A("josh", *JOSH, None, "neutralTalk", [("walk", r0)], path=[{"f": 0, "pos": [-8.5, 1.6]}, {"f": E[4] - r0, "pos": list(JOSH)}])],
     lambda n: [K(0, (0, 4.6, -3), 27, -10, 9), K(n, (-0.4, 4.2, -2), 21, 4, 7, "easeInOutSine")],
     [cart(), text(2, [0, 12.6, -2], "YESTERDAY", "#ffffff", 1.15, 40)], note="yesterday")
sfx(r0, "transition"); sfx(r0 + 4, "bell_pop", -6)
si = B["sip"]
shot(si, YARD, [A("josh", *JOSH, 22, "yum", [("holdBowl", -1)], faces=[(si + 16, "shut"), (S[5] - 2, "amazed")], path=[{"f": 0, "pos": list(JOSH), "y": 0}, {"f": 14, "pos": list(JOSH), "y": 0}, {"f": E[5] - si, "pos": list(JOSH), "y": 1.1}])],
     lambda n: [K(0, (JOSH[0], HEAD, JOSH[1]), 10.5, 16, 3), K(n, (JOSH[0], HEAD + 0.9, JOSH[1]), 11.0, 12, 1, "easeInOutSine")],
     [bowl(0)], note="josh sips and floats")
sfx(si + 4, "gulp", -4); sfx(si + 16, "sparkle", -6)
fl = B["float"]
shot(fl, YARD, [A("nana", 2.9, -2.4, -30, "happyArcs"), A("josh", *JOSH, 40, "amazed", [("holdBowl", -1), ("floatLegs", -1)], path=[{"f": 0, "pos": list(JOSH), "y": 1.1}, {"f": 24, "pos": list(JOSH), "y": 2.3}])],
     lambda n: push(n, (-0.6, 4.6, -1.0), 19.5, 10, 5, 0.06), [cart(), bowl(1), text(4, [-2.4, 9.0, 0.6], "FLOAT!", "#7ae0ff", 0.8, 20)], note="josh in the air")
sfx(fl + 3, "chime3", -8)
st = B["stranger"]
ST = (-3.6, 0.8)
shot(st, YARD, [A("nana", 2.9, -2.4, -30, "bigHappy"), A("stranger", *ST, None, "neutralTalk", [("walk", st + 38), ("holdBowl", -1), ("walk", st + 52)], faces=[(st + 14, "yum"), (st + 30, "dotSmile")],
                                                        path=[{"f": 0, "pos": list(ST), "y": 0}, {"f": 18, "pos": list(ST), "y": 0}, {"f": 32, "pos": list(ST), "y": 0.45}, {"f": 44, "pos": list(ST), "y": 0.45}, {"f": 52, "pos": list(ST), "y": 0}, {"f": 80, "pos": [-8.6, 1.8], "y": 0}])],
     lambda n: [K(0, (-2.9, 4.2, 0), 14.5, 22, 5), K(n, (-3.4, 4.0, 0.4), 15.5, 12, 6, "easeInOutSine")], [cart(), bowl(1, hideAt=52)], note="the man in the brown hat")
sfx(st + 4, "money", -6); sfx(st + 18, "gulp", -8); sfx(st + 30, "chime1", -10); sfx(st + 54, "steps_slow", -10)
shot(S[6] - 4, YARD, [A("nana", 1.6, -0.4, -8, "bigHappy", faces=[(W(6, 3), "happyArcs")])], close(1.6, -0.4, 9.8, -10, 4, 0.2), [cart()], note="cook it happy")
shot(S[7] - 3, YARD, [A("brian", -1.6, 1.2, 12, "thinking")], close(-1.6, 1.2, 9.4, 12, 3), note="angry?")
shot(S[8] - 3, YARD, [A("nana", 1.6, -0.4, -4, "suspicious")], lambda n: [K(0, (1.6, HEAD + 0.2, -0.4), 8.6, -6, 3), K(n, (1.6, HEAD + 0.25, -0.4), 7.0, -4, 2, "easeOutCubic")], [cart()], note="dont")
sfx(S[8] - 2, "thud", -10)

# =================================================================== 3. the kick
so = B["stomp"]
KICK = (3.3, -1.5)
shot(so, YARD, [A("nana", 4.9, -3.6, -30, "neutralTalk", faces=[(so + 20, "worried")]), A("kyle", 4.0, 0.2, None, "cocky", [("walk", so)], path=[{"f": 0, "pos": [9.0, 1.4]}, {"f": 34, "pos": [3.9, 0.1]}])],
     lambda n: [K(0, (2.4, 4.0, -1.0), 20, 10, 6), K(n, (2.6, 4.2, -0.8), 17, 2, 6, "easeInOutSine")], [cart()], note="kyle arrives")
sfx(so, "transition", -4); sfx(so + 3, "steps", -6)
shot(S[9] - 3, YARD, [A("kyle", 3.6, 0.2, -14, "smug", [("pointUp", W(9, 4))], faces=[(W(9, 4), "cocky")])], close(3.6, 0.2, 9.8, -16, 0, 0.35), [cart()], note="move it soup lady")
ki = B["kick"]
hit = ki + 14
shot(ki, YARD, [A("kyle", *KICK, -90, "grittedAngry", [("bigKick", ki + 1)], faces=[(hit + 6, "laugh")]), A("nana", 4.7, -3.8, -40, "surprised")],
     lambda n: [K(0, (0.6, 3.4, -1.2), 22, 14, 9), K(14, (0.2, 3.2, -1.2), 21, 12, 9, "linear"), K(n, (-1.4, 3.0, -1.2), 23, 8, 10, "easeOutSine")],
     [cart(tipAt=hit - ki), text(hit - ki, [1.6, 6.6, -0.4], "KICK!", "#ffffff", 1.2, 16), text(hit - ki + 14, [-3.0, 4.6, 0], "SPLASH!", "#ffd23c", 1.2, 24),
      {"type": "burst", "at": hit - ki, "pos": [1.9, 2.0, -1.2], "colors": ["#c8874a", "#8a5530", "#ffffff"], "count": 40, "kind": "flat", "size": 0.22, "speed": 0.32, "gravity": 0.008}],
     shake=[(hit, hit + 18, [1.8, 1.5])], note="the kick")
sfx(ki + 5, "whoosh_quick"); sfx(hit, "cardboard", 2); sfx(hit + 8, "crash", -1); sfx(hit + 16, "splat", 0)
shot(S[10] - 3, YARD, [A("brian", 3.0, 2.0, -20, "angryTalk", [("startle", S[10]), ("pointUp", W(10, 2))], faces=[(W(10, 2), "grittedAngry")])], close(3.0, 2.0, 9.4, -16, 3), [cart(tipAt=DOWN)], note="our recipe")
cd = B["card"]
PICK = (2.7, 0.8)
shot(cd, YARD, [A("kyle", PICK[0] + 0.9, PICK[1] - 1.0, -25, "suspicious", faces=[(cd + 26, "smug")], clips=[("lookDownSlow", -1)])],
     lambda n: [K(0, (2.6, 3.0, 0.6), 13, -4, 10), K(n, (2.8, 2.6, 0.8), 11, -2, 12, "easeInOutSine")],
     [cart(tipAt=DOWN), {"type": "recipeCard", "from": [0.6, 6.6, 1.0], "pos": [PICK[0], 0.75, 2.0], "at": 2, "fallDur": 30, "scale": 0.8}], note="the card falls")
sfx(cd + 3, "paper", -2); sfx(cd + 32, "pop_soft", -4)
shot(S[11] - 3, YARD, [A("kyle", 3.2, 0.6, -10, "cocky", [("holdUp", -1)], faces=[(W(11, 2), "laugh")])], close(3.2, 0.6, 10.4, -8, 2, -0.1),
     [cart(tipAt=DOWN), {"type": "recipeCard", "handOf": 0, "hands": "R", "scale": 0.8, "offset": [0, 0.2, 0.5]}], note="finders keepers")
sfx(S[11] + 2, "paper", -6)
lv = B["leave"]
shot(lv, YARD, [A("kyle", 4.2, 0.6, None, "laugh", [("walk", lv)], path=[{"f": 0, "pos": [4.0, 0.6]}, {"f": 24, "pos": [9.4, 1.0]}])], lambda n: push(n, (4.6, 4.0, 0.4), 15, -6, 6, 0.03), [cart(tipAt=DOWN)], note="kyle leaves")
sfx(lv + 2, "steps", -8)
NANA2 = (2.6, -0.4)
shot(S[12] - 4, YARD, [A("nana", *NANA2, -10, "deadpan", faces=[(W(12, 3), "bigHappy")]), A("brian", 5.3, 0.4, -55, "worried")],
     lambda n: [K(0, (-1.2, 3.6, -1.0), 27, -4, 8), K(n, (1.4, 4.2, -0.6), 17, -6, 5, "easeInOutSine")], [cart(tipAt=DOWN)], note="she smiled")
shot(S[13] - 3, YARD, [A("nana", *NANA2, -6, "happyArcs")], lambda n: push(n, (NANA2[0], HEAD + 0.2, NANA2[1]), 8.0, -6, 1, 0.16), [cart(tipAt=DOWN)], note="thats bad")
sfx(S[13], "rumble", -12)
shot(S[14] - 4, YARD, [A("brian", 2.8, 1.8, -12, "worried", [("shrugOut", S[14] + 2)], faces=[(W(14, 2), "scream"), (W(14, 4), "worried")])], close(2.8, 1.8, 9.8, -10, 3), [cart(tipAt=DOWN)], note="he stole your recipe")
shot(B["smile"], YARD, [A("nana", *NANA2, -8, "dotSmile", faces=[(W(15, 3), "bigHappy"), (W(15, 7), "wink")])],
     lambda n: [K(0, (NANA2[0], HEAD + 0.25, NANA2[1]), 10.0, 6, 3), K(n, (NANA2[0], HEAD + 0.25, NANA2[1]), 7.6, -4, 1, "easeInOutSine")], [cart(tipAt=DOWN)], note="only the front")
sfx(W(15, 6), "sting", -10); sfx(E[15] + 6, "chime0", -12)

# =================================================================== 4. Food Day in the gym
fd = B["foodday"]
KY, JU, BR, NA = (-2.2, 0.0), (5.3, -5.9), (2.4, 1.0), (-5.4, -1.6)


def kyle_pot(face="smug", faces=(), x=KY[0], z=KY[1], yaw=15, clips=(), **kw):
    return A("kyle", x, z, yaw, face, [("holdPot", -1), *clips], faces, **kw)


def judge(face="neutralTalk", clips=(), faces=(), yaw=-22):
    return A("judge", *JU, yaw, face, clips, faces)


shot(fd, GYM, [kyle_pot(), judge(), A("brian", *BR, -30, "worried"), A("nana", *NA, 35, "dotSmile")],
     lambda n: [K(0, (0, 6.6, -7), 30, 0, 10), K(n, (0, 4.8, -3.5), 22, -6, 8, "easeInOutSine")], [pot(0), text(6, [0, 12.6, -5], "NEXT DAY", "#ffffff", 0.9, 26)], note="food day")
sfx(fd, "transition"); sfx(fd + 4, "crowd_cheer", -14); sfx(fd + 8, "fanfare", -10)
shot(S[16] - 4, GYM, [judge("neutralTalk", [("pointUp", W(16, 7))], [(W(16, 7), "bigHappy")])], close(*JU, 10.6, -16, 4, 0.5), note="all year")
sfx(W(16, 8), "bell_pop", -8)
shot(S[17] - 4, GYM, [kyle_pot("cocky", [(W(17, 3), "laugh"), (W(17, 4), "smug")])], close(*KY, 11.8, 12, 5, -0.2), [pot(0)], note="my recipe")
shot(S[18] - 3, GYM, [A("brian", *BR, -22, "angryTalk", [("pointUp", S[18] + 2)])], close(*BR, 9.6, -18, 2), note="thats grandmas")
shot(S[19] - 4, GYM, [judge("suspicious")], close(*JU, 9.0, -20, 2, 0.5), note="prove it")
shot(S[20] - 4, GYM, [A("nana", *NA, 25, "dotSmile", faces=[(W(20, 2), "wink")])], close(*NA, 9.8, 20, 3, 0.2), note="let him cook")
sfx(W(20, 2), "pop_soft", -6)

# stirring: angry soup
sr = B["stir"]
red = sr + 14
shot(sr, GYM, [kyle_pot("determined", [(sr + 16, "strain"), (sr + 32, "grittedAngry")])],
     lambda n: [K(0, (KY[0], 4.0, KY[1]), 12.5, 4, 12), K(n, (KY[0], 3.9, KY[1]), 9.8, -8, 14, "easeInOutSine")],
     [pot(0, stirAt=2, angryAt=red - sr, angryDur=40), text(30, [KY[0] + 1.6, 7.4, 0], "STIR!", "#ff8a3c", 0.75, 18)], shake=[(sr + 24, sr + 46, [0.3, 0.3])], note="stirring")
sfx(sr, "riser_fear", -8); sfx(red, "rumble", -10)
shot(S[21] - 3, GYM, [kyle_pot("grittedAngry", [(W(21, 2), "burning"), (W(21, 5), "scream")], flushKeys=[{"f": 0, "v": 0.2}, {"f": 80, "v": 0.85}])],
     lambda n: push(n, (KY[0], HEAD, KY[1]), 9.8, -6, 2, 0.16), [pot(0, stirAt=-60, anger=1)], shake=[(W(21, 3), E[21], [0.9, 0.8])], note="I HAVE to WIN")
sfx(W(21, 3), "rumble", -5)
shot(S[22] - 4, GYM, [judge("suspicious", faces=[(W(22, 2), "disgust"), (W(22, 2) + 16, "worried")]), A("kyle", 1.0, -7.4, 30, "determined")],
     close(*JU, 9.4, -30, 4, 0.45), note="smells angry")
shot(S[23] - 4, GYM, [kyle_pot("laugh", [(W(23, 2), "cocky")])], close(*KY, 11.0, 8, 4, -0.1), [pot(0, anger=1)], note="its perfect")

# drinks the whole pot, puffs up, takes off
ch = B["chug"]
shot(ch, GYM, [kyle_pot("yum", [(ch + 6, "shut")], yaw=0), A("brian", 3.0, -2.2, -40, "surprised", [("startle", ch + 12)])],
     lambda n: push(n, (KY[0] + 0.4, 4.2, KY[1]), 14.0, 10, 4, 0.1), [pot(0, anger=1, drinkAt=6), text(12, [KY[0] + 1.2, 7.6, 0.4], "GLUG GLUG", "#ff8a3c", 0.7, 30)], note="drinks it all")
sfx(ch + 8, "gulp", 0); sfx(ch + 20, "gulp", -1); sfx(ch + 32, "gulp", -2)
pu = B["puff"]
shot(pu, GYM, [A("kyle", KY[0], KY[1], 0, "strain", [("armsDown", -1)], faces=[(pu + 14, "scream")], puffKeys=[{"f": 0, "v": 0}, {"f": 22, "v": 0.7}, {"f": 30, "v": 0.95}], cheekKeys=[{"f": 0, "v": 0.2}, {"f": 20, "v": 1}], flushKeys=[{"f": 0, "v": 0.6}, {"f": 24, "v": 1}])],
     lambda n: push(n, (KY[0], HEAD - 0.2, KY[1]), 11.0, 0, 2, 0.12), [{"type": "earSteam", "headOf": 0, "at": 4}], shake=[(pu + 4, pu + 30, [1.2, 1.1])], note="puffs up")
sfx(pu + 2, "riser", -6); sfx(pu + 6, "sparks_fizz", -6)
la = B["launch"]
shot(la, GYM, [A("kyle", KY[0], KY[1], 0, "scream", [("armsUp", -1)], puffKeys=[{"f": 0, "v": 0.7}, {"f": 30, "v": 0.3}], path=[{"f": 0, "pos": list(KY), "y": 0}, {"f": 8, "pos": list(KY), "y": 0.6}, {"f": 16, "pos": list(KY), "y": 4}, {"f": 24, "pos": list(KY), "y": 10}, {"f": 34, "pos": list(KY), "y": 20}, {"f": 56, "pos": list(KY), "y": 36}], contactShadow=0),
               A("brian", 2.6, 0.6, -40, "fright", [("lookUpHigh", -1), ("startle", la + 8)])],
     lambda n: [K(0, (KY[0], 4.6, KY[1]), 20, 8, -4), K(20, (KY[0], 9.5, KY[1]), 23, 6, -14, "easeInSine"), K(n, (KY[0], 13, KY[1]), 25, 4, -22, "easeOutSine")],
     [{"type": "ceilingBurst", "pos": [KY[0], KY[1]], "y": 15, "half": 13, "t0": 25, "tile": "#cfc6b2"}, {"type": "burst", "at": 6, "pos": [KY[0], 0.6, KY[1]], "colors": ["#ffffff", "#ff8a3c", "#ffd23c"], "count": 90, "size": 0.3, "speed": 0.5},
      text(10, [KY[0] + 2.6, 8.4, 2], "FWOOOM!", "#ffd23c", 1.4, 30)], shake=[(la + 6, la + 44, [2.2, 1.9])], note="through the roof")
sfx(la + 4, "whoosh_air", 2); sfx(la + 6, "explosion", -3); sfx(la + 25, "crash", 1); sfx(la + 34, "whoosh_air", -2)

# =================================================================== 5. the back of the card, and up in the sky
cf = B["cardfall"]
shot(cf, GYM, [A("brian", 2.0, -1.6, -20, "surprised", [("lookUpHigh", -1)])],
     lambda n: [K(0, (0.4, 5.6, 0.4), 16, 0, 2), K(n, (0.1, 3.4, 1.4), 12, 0, 8, "easeInOutSine")],
     [{"type": "recipeCard", "from": [0.6, 11, 1.6], "pos": [0, 3.2, 2.0], "fallDur": 38, "side": "back", "scale": 1.4}], note="the card comes down")
sfx(cf + 2, "paper", 0); sfx(cf + 20, "paper", -4)
rd = B["read"]
shot(rd, GYM, [A("brian", 0, -5.0, 0, "fright")], lambda n: [K(0, (0, 4.6, 2.0), 11.4, 0, 0), K(12, (0, 4.6, 2.0), 9.2, 0, 0, "easeOutCubic"), K(n, (0, 4.6, 2.0), 8.6, 0, 0)],
     [{"type": "recipeCard", "pos": [0, 4.6, 2.0], "side": "back", "scale": 2.0}], note="never cook it angry")
sfx(rd + 2, "sting", -2); sfx(rd + 3, "ding_big", -6)
shot(rd + 30, GYM, [A("brian", 0, 0, 0, "fright", [("lookUpHigh", rd + 40)], faces=[(rd + 44, "uhOh")])], close(0, 0, 8.8, 0, 2), note="oh no")
sfx(rd + 40, "gulp", -5)

SK = {"focus": [0, 8, -2], "extent": 30}
sk = B["sky"]
shot(sk, SKY, [flyer(14, 15.2), A("brian", -3.4, 1.0, 20, "surprised", [("lookUpHigh", -1)], y=ROOF_Y), A("nana", 3.8, 0.0, -25, "dotSmile", y=ROOF_Y)],
     lambda n: [K(0, (0, 12.6, -1), 30, 0, 0), K(n, (0, 13.8, -1), 24, 0, -2, "easeInOutSine")], [ROOF, ladle(0)], shadow=SK, note="up over the roof")
sfx(sk, "transition", -2); sfx(sk + 2, "wings", -8)


def sky_close(y, dist=9.6, yaw=8, z=-1.0, x=0.0, amount=0.1):
    return lambda n: push(n, (x, y + 1.4, z), dist, yaw, -2, amount)


shot(S[24] - 3, SKY, [flyer(15.2, 16.2, face="scream")], sky_close(15.6), [ROOF, ladle(0)], shadow=SK, note="pull me down")
shot(S[25] - 3, SKY, [A("brian", -2.0, 1.2, 14, "suspicious", [("lookUpHigh", -1)], y=ROOF_Y)], lambda n: push(n, (-2.0, ROOF_Y + HEAD + 0.3, 1.2), 9.4, 12, -4, 0.08), [ROOF], shadow=SK, note="say sorry")
shot(S[26] - 3, SKY, [flyer(16.2, 17.2, face="scream", faces=[(S[26] + 14, "nervous")])], sky_close(16.4, 8.8, -10), [ROOF, ladle(0)], shadow=SK, note="sorry")
hi = B["higher"]
shot(hi, SKY, [flyer(17.2, 23.0, face="terror", keys=[(0, 17.2), (8, 17.4), (34, 23.0)]), A("brian", -3.4, 1.0, 20, "surprised", [("lookUpHigh", -1)], y=ROOF_Y)],
     lambda n: [K(0, (0, 15, -1), 26, 6, -4), K(n, (0, 19, -1), 29, 6, -10, "easeInSine")], [ROOF, ladle(0), text(10, [2.6, 22, -1], "HIGHER!", "#ff5148", 1.2, 22)], shadow=SK, note="goes higher")
sfx(hi + 6, "whoosh_air", -2); sfx(hi + 8, "whistle_fall", -12)
shot(S[27] - 3, SKY, [A("nana", 2.2, 0.6, -14, "deadpan", faces=[(W(27, 3), "dotSmile")], y=ROOF_Y), A("brian", -3.0, 1.0, 40, "worried", y=ROOF_Y)],
     lambda n: push(n, (2.2, ROOF_Y + HEAD + 0.2, 0.6), 10.2, -10, -2, 0.08), [ROOF], shadow=SK, note="he has to mean it")
shot(S[28] - 3, SKY, [flyer(23, 25.5, face="scream", faces=[(W(28, 3), "nervous")])], sky_close(23.6, 10.4, 0), [ROOF, ladle(0)], shadow=SK, note="very sorry maam")
sfx(E[28], "whoosh_short", -6)
pl = B["plane"]
shot(pl, SKY, [flyer(27.6, 28.4, x=-1.6, z=0.0, face="neutralTalk", faces=[(pl + 24, "surprised"), (pl + 46, "nervous")])],
     lambda n: [K(0, (0.2, 29.0, -2), 25, 0, -2), K(n, (0, 29.4, -2), 23, 0, -2, "easeInOutSine")],
     [ladle(0), {"type": "plane", "from": [-11, 26.0, -3], "to": [11, 26.6, -3], "at": 2, "dur": 66}], shadow=SK, note="a plane")
sfx(pl + 6, "rumble", -9); sfx(pl + 30, "ding", -10)
shot(S[29] - 3, SKY, [A("brian", -2.0, 1.2, 10, "angryFrown", [("lookUpHigh", -1)], faces=[(W(29, 3), "angryTalk")], y=ROOF_Y)], lambda n: push(n, (-2.0, ROOF_Y + HEAD + 0.3, 1.2), 9.0, 8, -3, 0.1), [ROOF], shadow=SK, note="why did you kick it")
# the truth: he stops flailing, turns the right way up
q = B["quiet"]
shot(q, SKY, [flyer(26, 26, face="nervous", clips=[("armsDown", q + 4)], faces=[(q + 18, "sad")], pkeys=[{"f": 0, "v": 180}, {"f": 4, "v": 180}, {"f": 34, "v": 0, "ease": "easeInOutSine"}], yawKeys=[{"f": 0, "v": 180}, {"f": 4, "v": 180}, {"f": 34, "v": 0, "ease": "easeInOutSine"}])],
     lambda n: push(n, (0, 28.8, -1), 13, 6, -2, 0.06), [], shadow=SK, note="he turns upright")
sfx(q + 6, "whoosh_short", -10)
shot(S[30] - 2, SKY, [flyer(26, 25.2, face="sad", clips=[("lookDownSlow", -1)], pitch=0, pkeys=[{"f": 0, "v": 0}])], lambda n: push(n, (0, 25.6 + HEAD, -1), 9.6, 6, 0, 0.1), shadow=SK, note="smells like somebody made it")
shot(S[31] - 6, SKY, [flyer(25.2, 24.6, face="welling", clips=[("lookDownSlow", -1)], pitch=0, pkeys=[{"f": 0, "v": 0}])], lambda n: push(n, (0, 24.9 + HEAD, -1), 8.2, -6, 0, 0.1), shadow=SK, note="out of a machine")
dn = B["down"]
shot(dn, SKY, [flyer(19, 14.5, face="sad", clips=[("floatLegs", -1)], pkeys=[{"f": 0, "v": 0}]), A("brian", -3.0, 1.0, 30, "surprised", [("lookUpHigh", -1)], faces=[(dn + 8, "sad")], y=ROOF_Y)],
     lambda n: push(n, (-1.2, 15.6, 0), 20, 8, -4, 0.04), [ROOF], shadow=SK, note="comes down a little")
sfx(dn + 4, "chime2", -10)
shot(S[32] - 3, SKY, [flyer(14.5, 13.4, face="welling", faces=[(W(32, 2), "sad")], clips=[("floatLegs", -1)], pkeys=[{"f": 0, "v": 0}])], lambda n: push(n, (0, 13.9 + HEAD, -1), 9.4, 4, -2, 0.1), [ROOF], shadow=SK, note="sorry I kicked your soup")
sfx(E[32] - 2, "sparkle", -8)
dr = B["drop"]
LAND = (0.0, 0.0)
crash_at = dr + 24
shot(dr, SKY, [flyer(ROOF_Y + 1.6, z=LAND[1], x=LAND[0], face="surprised", faces=[(dr + 10, "scream"), (crash_at + 4, "shut")], clips=[("floatLegs", -1), ("dropFlail", dr + 10), ("sitFloor", crash_at)], pkeys=[{"f": 0, "v": 0}],
                     keys=[(0, 13.4), (10, 13.6), (17, 12.6), (24, ROOF_Y + 1.1), (30, ROOF_Y + 1.6), (36, ROOF_Y + 1.1)]),
               A("brian", -0.2, 1.0, 0, "surprised", [("lookUpHigh", -1), ("sitFloor", crash_at - 2)], faces=[(dr + 12, "fright"), (crash_at, "shut")], y=ROOF_Y)],
     lambda n: [K(0, (0, 14.4, 0), 19, 10, 0), K(24, (0, 11.6, 0.4), 15.5, 8, 6, "easeInQuad"), K(n, (0, 11.2, 0.4), 14.5, 6, 8, "easeOutSine")],
     [ROOF, text(24, [2.4, ROOF_Y + 5.6, 1], "BAM!", "#ffffff", 1.4, 30), {"type": "burst", "at": 24, "pos": [0, ROOF_Y + 0.6, 1.0], "colors": ["#ffffff", "#d9c9a0", "#c9ced8"], "count": 50, "size": 0.2, "speed": 0.28, "gravity": 0.006}],
     shake=[(crash_at, crash_at + 12, [1.8, 1.5])], shadow=SK, note="he falls on brian")
sfx(dr + 10, "whistle_fall", -4); sfx(crash_at, "thud", 3); sfx(crash_at + 2, "bonk", -4)
shot(S[33] - 8, SKY, [A("brian", -0.6, 0.8, 0, "deadpan", [("sitFloor", -40)], y=ROOF_Y), A("kyle", 1.7, 0.2, -30, "embarrassed", [("sitFloor", -40)], y=ROOF_Y)],
     lambda n: push(n, (-0.2, ROOF_Y + 2.6, 0.6), 10.8, 4, 6, 0.06), [ROOF], shadow=SK, note="ow")

# =================================================================== 6. the winner
ha = B["hat"]
shot(ha, GYM, [judge("thinking", [("holdUp", ha + 4)], yaw=-10), A("nana", 2.4, -6.2, 20, "dotSmile")], lambda n: push(n, (JU[0] - 0.3, HEAD + 0.5, JU[1]), 10.6, -12, 4, 0.12), note="the hat comes off")
sfx(ha, "transition", -3); sfx(ha + 6, "paper", -8)
shot(ha + 20, GYM, [A("stranger", *JU, -10, "dotSmile", [("startle", -1)], faces=[(ha + 28, "wink")])], lambda n: push(n, (JU[0], HEAD + 0.5, JU[1]), 9.6, -8, 3, 0.08),
     [{"type": "popFlash", "at": 0, "pos": [JU[0], 5.6, JU[1] + 1.4]}, text(3, [JU[0] + 0.2, 8.0, JU[1]], "IT'S HIM!", "#ffd23c", 0.8, 24)], note="the man with the brown hat")
sfx(ha + 20, "crowd_gasp", -2); sfx(ha + 21, "ding", -3)
ST2 = (1.6, -2.6)
shot(S[34] - 2, GYM, [A("stranger", *ST2, -6, "neutralTalk", [("holdBowl", -1)], faces=[(W(34, 8), "happyArcs"), (W(34, 9), "dotSmile")])], close(*ST2, 10.6, -8, 3, 0.1), [bowl(0)], note="every day for a year")
shot(S[35] - 4, GYM, [A("stranger", *ST2, -10, "bigHappy", [("pointUp", W(35, 2) - 4)]), A("nana", -2.4, -1.6, 25, "surprised", faces=[(W(35, 2), "bigHappy")])],
     lambda n: push(n, (-0.4, 4.6, -2.2), 17.5, 4, 5, 0.08), note="first place grandma")
sfx(W(35, 2), "fanfare", -5)
ce = B["cheer"]
shot(ce, GYM, [A("nana", -1.0, -1.0, 6, "happyArcs", [("cheerLoop", -1)]), A("brian", 2.0, -0.6, -20, "bigHappy", [("cheerLoop", -1)]), A("josh", -4.0, -2.6, 25, "laugh", [("cheerLoop", -1)])],
     lambda n: push(n, (-0.7, 4.3, -1.2), 19, -6, 7, 0.1),
     [{"type": "burst", "at": 2, "pos": [-1, 9.5, -1], "colors": ["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0", "#ff8ac0"], "count": 160, "kind": "flat", "size": 0.3, "speed": 0.45, "gravity": 0.007}, text(6, [-0.6, 9.4, 0], "GRANDMA!", "#ffffff", 1.1, 30)], note="everybody cheers")
sfx(ce, "crowd_cheer", -3); sfx(ce + 2, "pop_b", -4)
wa = B["wash"]
WSH = (2.9, -1.2)
shot(wa, YARD, [A("kyleApron", *WSH, -62, "deadpan", [("scrub", -1)], faces=[(wa + 30, "neutralTalk")]), A("nana", 4.8, 1.0, -40, "dotSmile")],
     lambda n: [K(0, (1.6, 3.8, -1.2), 17, 22, 8), K(n, (2.0, 3.9, -1.0), 15, 14, 7, "easeInOutSine")], [cart(), {"type": "sponge", "handOf": 0, "hands": "R"}], note="washing the cart")
sfx(wa, "transition", -3); sfx(wa + 10, "paper", -8); sfx(wa + 24, "paper", -8); sfx(wa + 38, "paper", -8)
bw = B["bowl"]
KB = (1.6, 0.8)
shot(bw, YARD, [A("kyleApron", *KB, 0, "neutralTalk", [("holdBowl", -1)], faces=[(bw + 14, "yum"), (bw + 30, "surprised"), (bw + 42, "dotSmile")], path=[{"f": 0, "pos": list(KB), "y": 0}, {"f": 24, "pos": list(KB), "y": 0}, {"f": 44, "pos": list(KB), "y": 0.8}, {"f": 90, "pos": list(KB), "y": 0.9}]),
               A("nana", 4.2, -0.4, -30, "happyArcs")],
     lambda n: [K(0, (2.2, HEAD - 0.1, 0.6), 12.5, -6, 3), K(n, (2.0, HEAD + 0.5, 0.6), 11.4, -2, 1, "easeInOutSine")], [cart(), bowl(0)], note="kyle floats a finger")
sfx(bw + 14, "gulp", -5); sfx(bw + 30, "chime3", -8); sfx(bw + 44, "sparkle", -8)

# =================================================================== 7. why nana never floats
shot(S[36] - 4, YARD, [A("brian", -1.6, 1.4, 16, "thinking", faces=[(W(36, 3), "neutralTalk")])], close(-1.6, 1.4, 9.4, 14, 3), [cart()], note="why dont you float")
NR = (1.2, 0.2)


def rocks(drop):
    return [{"type": "pocketRock", "handOf": 0, "hands": "L", "dropAt": drop, "dropFrom": [NR[0] + 1.7, 2.7, NR[1] + 0.7], "radius": 0.66},
            {"type": "pocketRock", "handOf": 0, "hands": "R", "dropAt": drop, "dropFrom": [NR[0] - 1.7, 2.7, NR[1] + 0.7], "radius": 0.66}]


ro = B["rocks"]
r37 = S[37] - 4
shot(r37, YARD, [A("nana", *NR, 0, "dotSmile", [("shrugOut", S[37])], faces=[(W(37, 1), "bigHappy"), (ro + 14, "happyArcs")],
                   path=[{"f": 0, "pos": list(NR), "y": 0}, {"f": ro + 10 - r37, "pos": list(NR), "y": 0}, {"f": ro + 34 - r37, "pos": list(NR), "y": 1.6}, {"f": S[38] - r37, "pos": list(NR), "y": 9}])],
     lambda n: [K(0, (NR[0], 3.8, NR[1]), 13, 0, 4), K(ro + 14 - r37, (NR[0], 3.8, NR[1]), 14.5, 0, 5, "linear"), K(n, (NR[0], 8.6, NR[1]), 18, 0, -12, "easeInSine")],
     [cart(), *rocks(ro - r37 + 2), text(ro - r37 + 14, [NR[0] + 1.6, 2.0, 1.4], "THUD!", "#ffffff", 0.9, 16), {"type": "burst", "at": ro - r37 + 14, "pos": [NR[0], 0.3, 1.0], "colors": ["#c9bfae", "#e8e0d0"], "count": 40, "size": 0.2, "speed": 0.2, "gravity": 0.004}],
     shake=[(ro + 14, ro + 24, [1.1, 0.9])], note="rocks sweetie")
sfx(ro + 16, "thud", 2); sfx(ro + 18, "thud", -2); sfx(ro + 24, "whoosh_air", -3); sfx(ro + 30, "sparkle", -6)
en = B["end"]
shot(S[38] - 3, SKY, [A("nana", -3.0, -1.0, 8, "bigHappy", [("wave", -1), ("floatLegs", -1)], path=[{"f": 0, "pos": [-2.4, -1], "y": 14}, {"f": en - S[38] + 8, "pos": [2.0, -6], "y": 17}], contactShadow=0)],
     lambda n: [K(0, (-2.2, 18.4, -1), 10.5, 8, -4), K(n, (0.4, 20.4, -4), 14, 0, -6, "easeInOutSine")], [], shadow=SK, note="dinners at six")
sfx(S[38], "fanfare", -8)
shot(en, YARD, [A("brian", -1.7, 1.2, 12, "amazed", [("lookUpHigh", -1)], faces=[(en + 24, "happyArcs")]), A("kyleApron", 1.7, 1.2, -12, "amazed", [("lookUpHigh", -1), ("wave", en + 20)], faces=[(en + 24, "bigHappy")])],
     lambda n: push(n, (0, HEAD + 0.6, 1.2), 14.5, 0, -6, 0.1), [cart()], note="end")
sfx(en + 6, "sparkle", -10); sfx(en + 30, "chime5", -10)


# =================================================================== captions
def caption_text(w):
    bare = re.sub(r"[^A-Za-z0-9'’-]", "", w).replace("’", "'")
    if len(bare) > 1 and bare.isupper():
        return bare
    low = bare.lower()
    if low in ("kyle", "nana", "brian", "grandma"):
        return low.capitalize()
    if low == "i" or low.startswith("i'"):
        return "I" + low[1:]
    return low


captions = []
for n in sorted(WORDS):
    for w, s, e in WORDS[n]["words"]:
        c = caption_text(w)
        if c:
            captions.append({"w": c, "f": S[n] + round(s * FPS)})
    nxt = min((S[m] for m in S if S[m] > S[n]), default=TOTAL + 99)
    if nxt - E[n] > 14:
        captions.append({"w": "", "f": E[n] + 5})
captions.sort(key=lambda c: c["f"])

for s in SHOTS:  # flight paths need the length of their shot
    s["a"] = int(s["a"])
for i, s in enumerate(SHOTS):
    b = SHOTS[i + 1]["a"] if i + 1 < len(SHOTS) else TOTAL
    s["actors"] = [air(dict(d), b - s["a"]) if "_air" in d else d for d in s["actors"]]
shots = build()
assert sum(s["frames"] for s in shots) == TOTAL
base = {"fps": FPS, "width": 720, "height": 1280, "cast": CAST}
(here / "final.json").write_text(json.dumps({"audio": "audio/grandma-soup.wav", "captions": captions, "shots": {**base, "shots": shots}}), encoding="utf-8")
# stills for review: every shot at two moments
board = []
for i, s in enumerate(shots):
    for k, frac in enumerate((0.35, 0.85)):
        t_ = dict(s); t_["startAt"] = int(s["frames"] * frac); t_["frames"] = 1; t_["id"] = f"{s['id']}_{k}"
        board.append(t_)
(here / "board.json").write_text(json.dumps({"captions": [], "shots": {**base, "shots": board}}), encoding="utf-8")
(here / "cues.json").write_text(json.dumps({"total": TOTAL, "lines": [{"f": S[n], "file": WORDS[n]["file"], "who": WORDS[n]["who"]} for n in sorted(S)], "sfx": sorted(CUES, key=lambda c: c["f"]), "beats": BEAT}, indent=1), encoding="utf-8")
print(f"{len(shots)} shots, {TOTAL} frames = {TOTAL / FPS:.1f} s, {len(CUES)} sound cues")
for i, s in enumerate(SHOTS):
    print(i, s["a"], s["note"], end="; ")
print()
