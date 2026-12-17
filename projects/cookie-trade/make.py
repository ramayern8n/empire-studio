"""cookie trade: builds final.json (shots + captions + counter), board.json (stills) and cues.json (voices and sounds)
from the voice lines. Run: python make.py. Times are global frames at 30 fps until a shot turns them into local ones."""
import copy, json, math, pathlib, re

here = pathlib.Path(__file__).parent
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))
WORDS = {int(k): v for k, v in json.loads((here / "words.json").read_text(encoding="utf-8")).items()}
FPS = 30
CAST["kyleNoPhones"] = copy.deepcopy(CAST["kyle"]); CAST["kyleNoPhones"].pop("accessories", None)
CAST["kyleSockNoPhones"] = copy.deepcopy(CAST["kyleSock"]); CAST["kyleSockNoPhones"].pop("accessories", None)

VOICE_OF = {"kyleSock": "kyle", "kyleNoPhones": "kyle", "kyleSockNoPhones": "kyle", "joshSock": "josh", "manSock": "man",
            "bakerNoHat": "baker", "bakerRich": "baker"}
VO = {2, 3, 29}  # narration and chewing: nobody's mouth follows these

# ------------------------------------------------------------------ timeline: lines (with the pause before) and action beats
TL = [("beat", "open", 20), (1, 0), (2, 8), (3, 6), ("beat", "six", 16),
      ("beat", "rewind", 18), ("beat", "cookie", 50), ("beat", "stare", 28), (4, 4), (5, 6), (6, 4), ("beat", "shoeoff", 38), ("beat", "swap1", 34),
      (7, 4), (8, 8), ("beat", "pocket", 24),
      ("beat", "lake", 46), ("beat", "fish", 40), (9, 2), (10, 8), ("beat", "give", 24), ("beat", "shoeon", 26), (11, 4), ("beat", "rod", 32),
      ("beat", "bakery", 34), (12, 0), ("beat", "cast", 44), ("beat", "reel", 42), (13, 4), ("beat", "cake", 68),
      ("beat", "nana", 30), (14, 2), (15, 10), (16, 6), ("beat", "mount", 28),
      ("beat", "ride", 58), ("beat", "jump", 66),
      ("beat", "stop", 36), (17, 0), (18, 6), ("beat", "look", 20), (19, 0), ("beat", "reveal", 30), ("beat", "crash", 54),
      ("beat", "laugh", 110), ("beat", "stare2", 56), ("beat", "lay", 56), ("beat", "egg", 60),
      (20, 6), ("beat", "m1", 28), ("beat", "m2", 28), ("beat", "m3", 30), ("beat", "m4", 52),
      ("beat", "car", 54), (21, 2), (22, 8), ("beat", "key", 46),
      ("beat", "tourgate", 62), ("beat", "tourhall", 48), ("beat", "tourpool", 52), ("beat", "tourthrone", 42), ("beat", "tourbed", 52),
      ("beat", "fridge", 62), ("beat", "josh", 40), (23, 0), (24, 8), (25, 6), ("beat", "think", 64), ("beat", "keyfly", 36),
      ("beat", "bite", 48), ("beat", "close", 40), (26, 6), (27, 8), ("beat", "end", 56)]
S, E, BEAT = {}, {}, {}
t = 0
for item in TL:
    if item[0] == "beat":
        BEAT[item[1]] = (t, t + item[2]); t += item[2]
    else:
        n, gap = item; t += gap; S[n] = t; t += math.ceil(WORDS[n]["dur"] * FPS); E[n] = t
TOTAL = t
B = {k: v[0] for k, v in BEAT.items()}
for n, at in ((28, B["ride"] + 8), (30, B["laugh"] + 6), (29, B["bite"] + 14)):  # reactions laid over the action
    S[n] = at; E[n] = at + math.ceil(WORDS[n]["dur"] * FPS)


def W(n, i):
    ws = WORDS[n]["words"]
    return S[n] + round(ws[min(i, len(ws) - 1)][1] * FPS)


def speech(who, a, b):
    """local ranges in which `who` is speaking during the shot [a, b)"""
    who = VOICE_OF.get(who, who)
    out = []
    for n, L in WORDS.items():
        if L["who"] != who or n in VO or n not in S or E[n] <= a or S[n] >= b:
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


def push(target, dist, yaw=0.0, pitch=4.0, amount=0.07):
    """the everyday move: a slow push in over the whole shot"""
    return lambda n: [K(0, target, dist, yaw, pitch), K(n, target, dist * (1 - amount), yaw, pitch, "easeOutSine")]


def move(a, b, ease="easeInOutSine"):
    """camera from a to b over the shot; each is (target, dist, yaw, pitch)"""
    return lambda n: [K(0, *a), K(n, *b, ease)]


HEAD = 4.45
MID = 3.75  # a vertical close-up aims below the face, so the face sits in the upper half, clear of the caption


def close(x, z, dist=10.0, yaw=0.0, pitch=3.0, up=0.0, amount=0.08):
    return push((x, MID + up, z), dist, yaw, pitch, amount)


CUES, SHOTS = [], []


def sfx(f, name, gain=0.0):
    CUES.append({"f": int(f), "name": name, "gain": gain})


def shot(a, set_, actors, camera, vfx=(), shake=(), shadow=None, note="", fov=40):
    """a shot that starts at global frame `a` (it ends where the next one starts)"""
    SHOTS.append(dict(a=int(a), set=set_[0], look=set_[1], params=set_[2], actors=actors, camera=camera, vfx=list(vfx), shake=list(shake), shadow=shadow, note=note, fov=fov))


# ------------------------------------------------------------------ places and things
YARD = ("schoolyard", "BACKYARD_DAY", {"name": "SUNNY HILL SCHOOL", "bench": False})
LAKE = ("lake", "BACKYARD_DAY", {})
BAKE = ("bakery", "BACKYARD_DAY", {})
NANA = ("nanaStreet", "BACKYARD_DAY", {})
MANSION = ("mansion", "BACKYARD_DAY", {})
HALL = ("mansionHall", "HALL_DAY", {})
KITCHEN = ("mansionKitchen", "INTERIOR_NEUTRAL", {})


def held(kind, i, **kw):
    return {"type": kind, "handOf": i, **kw}


def rodfish(i, tip, **kw):
    """the fishing rod sits in the right hand, not between the two"""
    return held("fishingRod", i, hands="R", offset=[0, -0.28, 0], tip=tip, **kw)


def thing(kind, pos, **kw):
    return {"type": kind, "pos": list(pos), **kw}


def fly(kind, a, b, when, dur, arc=2.0, **kw):
    """the thing leaves a at local frame `when` and lands on b `dur` frames later"""
    return {"type": kind, "from": [round(v, 2) for v in a], "pos": [round(v, 2) for v in b], "moveAt": int(when), "moveDur": int(dur), "arc": arc, **kw}


def hands(x, z, yaw=0, h=3.0):
    """roughly where something held low in both hands sits"""
    return [x + 1.1 * math.sin(math.radians(yaw)), h, z + 1.1 * math.cos(math.radians(yaw))]


def text(at, pos, words, color="#ffffff", size=1.0, dur=24, **kw):
    return {"type": "popText", "at": int(at), "pos": list(pos), "text": words, "color": color, "size": size, "dur": int(dur), **kw}


def burst(at, pos, colors, count=30, speed=0.25, size=0.22, gravity=0.008):
    return {"type": "burst", "at": int(at), "pos": list(pos), "colors": colors, "count": count, "size": size, "speed": speed, "gravity": gravity}


HOLD = [("holdSmall", -1)]
HEN_HOLD = {"offset": [0, -1.65, 0.75], "scale": 0.85}
SPLASH = ["#ffffff", "#9ad8ff", "#4ab0e0"]
GOLD = ["#ffd23c", "#fff2a8", "#ffffff"]
COUNTER = []


def count(f, label, value, off=False):
    COUNTER.append({"f": int(f), "label": label, "value": value, **({"off": True} if off else {})})


# =================================================================== 1. hook: the mansion gate
GATE_Z = 1.0


def hop(n, x, z, y=0.9, period=12):
    """a boy hopping on one foot"""
    return [{"f": f, "pos": [x, z], "y": y if (f // (period // 2)) % 2 else 0.0} for f in range(0, n + period, period // 2)]


shot(0, MANSION, [A("brian", 1.3, -4.2, 180, "dotSmile", HOLD, [(24, "surprised")]), A("kyleSock", -1.5, 2.8, 180, "scream", [("armsUp", -1)], _hop=True)],
     move(((0.1, 3.8, -0.8), 19, 180, 6), ((0.0, 3.9, -0.4), 16.5, 177, 5)), [thing("goldGate", (0, 0, GATE_Z), shakeAt=0, shakeDur=120), held("cookie", 0)], note="gate")
sfx(2, "door_creak", -6); sfx(8, "crash", -12); sfx(30, "thud", -8); sfx(48, "thud", -8)
shot(S[1] - 2, MANSION, [A("kyleSock", 1.0, 3.6, -8, "scream", [("armsUp", -1)], _hop=True)], close(1.0, 3.6, 12.0, -6, 2, 0.1, 0.1),
     [thing("goldGate", (0, 0, GATE_Z), shakeAt=0, shakeDur=90)], shake=[(S[1], E[1], [0.8, 0.7])], note="let me in")
shot(S[2] - 4, MANSION, [A("brian", -1.6, -1.4, 8, "dotSmile", HOLD, [(W(2, 3), "bigHappy")])], push((-1.6, 3.4, -1.4), 11.5, 8, 4, 0.1), [held("cookie", 0)], note="one cookie")
sfx(W(2, 4), "bell_pop", -8)
shot(S[3] - 3, MANSION, [A("brian", 0.0, -1.0, 0, "bigHappy", [("armsUp", S[3] + 2)])],
     move(((0, 4.0, -2), 17, -5, 5), ((0, 7.0, -12), 46, 3, 10)), [], note="had a mansion")
sfx(S[3] + 2, "sparkle", -8)
shot(W(3, 4) - 2, MANSION, [A("brian", 0.0, -1.0, 0, "deadpan")], close(0.0, -1.0, 9.4, 0, 2, 0.1, 0.12), note="six minutes")
sfx(W(3, 4), "sad_trombone_short", -8)

# =================================================================== 2. trade one: a cookie for a shoe
r0 = B["rewind"]
shot(r0, YARD, [], move(((0, 7, -8), 44, -10, 10), ((0, 5.0, -2), 28, 0, 8)), [text(1, (0, 7.4, 0), "YESTERDAY", "#ffffff", 1.4, 30)], note="yesterday")
sfx(r0, "transition"); sfx(r0 + 4, "whoosh_air", -6)
ck = B["cookie"]
BR, JO = (-1.5, 0.2), (1.5, 0.2)
count(ck, "MY STUFF", 1)
shot(ck, YARD, [A("brian", *BR, 18, "happyArcs", HOLD), A("josh", JO[0], JO[1], None, "neutralTalk", [("walk", ck)], [(ck + 38, "amazed")], path=[{"f": 0, "pos": [8.0, 1.2]}, {"f": 36, "pos": list(JO)}, {"f": 90, "pos": list(JO)}])],
     move(((-1.0, 3.3, 0), 14, -4, 6), ((0, 3.2, 0), 15.5, 2, 6)), [held("cookie", 0)], note="josh walks in")
sfx(ck + 2, "steps", -8); sfx(ck + 8, "bell_pop", -10)
st = B["stare"]
shot(st, YARD, [A("josh", *JO, -28, "amazed", faces=[(st + 14, "yum")])], close(*JO, 9.6, -24, 2, 0.1, 0.2), note="he stares")
sfx(st + 4, "riser_fear", -12); sfx(st + 16, "gulp", -2)


def pair(a="neutralTalk", b="neutralTalk", ca=HOLD, cb=(), fa=(), fb=()):
    return [A("brian", *BR, 24, a, list(ca), list(fa)), A("josh", *JO, -24, b, list(cb), list(fb))]


shot(S[4] - 3, YARD, pair("surprised", "bigHappy"), push((0, 3.2, 0), 15.0, 0, 6, 0.06), [held("cookie", 0)], note="my shoe")
shot(S[5] - 3, YARD, [A("brian", *BR, 14, "suspicious", HOLD)], close(*BR, 10.0, 14, 3, 0.0, 0.1), [held("cookie", 0)], note="one shoe")
shot(S[6] - 3, YARD, [A("josh", *JO, -14, "confident", faces=[(W(6, 2), "wink")])], close(*JO, 10.0, -14, 3, 0.0, 0.08), note="the good one")
so = B["shoeoff"]
foot = [JO[0] + 0.55, 0.45, JO[1] + 0.25]
shot(so, YARD, [A("joshSock", *JO, -8, "bigHappy", [("holdSmall", so + 20)])], move(((JO[0], 1.6, 0), 10, -8, 6), ((JO[0], 2.6, 0.4), 12, -6, 5)),
     [fly("sneaker", foot, hands(*JO, -8), 8, 18, 2.4, rotY=60, spin=1)], note="shoe comes off")
sfx(so + 6, "pop_soft", 2); sfx(so + 9, "whoosh_short", -2)
sw = B["swap1"]
h_br, h_jo = hands(*BR, 24), hands(*JO, -24)
shot(sw, YARD, [A("brian", *BR, 24, "surprised", HOLD, [(sw + 22, "deadpan")]), A("joshSock", *JO, -24, "bigHappy", HOLD, [(sw + 20, "happyArcs")])],
     push((0, 3.3, 0), 14.5, 0, 5, 0.05),
     [fly("cookie", h_br, h_jo, 4, 16, 2.6, spin=1, hideAt=20), held("cookie", 1, at=20), fly("sneaker", h_jo, h_br, 4, 16, 4.0, rotY=60, hideAt=20), held("sneaker", 0, at=20, rotY=70)], note="the swap")
sfx(sw + 4, "whoosh_quick"); sfx(sw + 20, "pop_soft", 0); sfx(sw + 22, "money", -6)
count(sw + 20, "TRADE 1/6", 1)
shot(S[7] - 4, YARD, [A("kyle", -1.2, 1.0, 14, "surprised", [("pointUp", W(7, 3))], [(W(7, 5), "laugh")])], close(-1.2, 1.0, 11.0, 12, 4, 0.0, 0.1), note="half of shoes")
sfx(S[7] - 4, "record_scratch", -10)
shot(S[8] - 3, YARD, [A("joshSock", *JO, -12, "confident", HOLD, [(W(8, 2), "wink"), (E[8] - 2, "happyArcs")])], close(*JO, 10.8, -12, 3, -0.4, 0.1),
     [fly("cookie", hands(*JO, -12), [JO[0] - 0.9, 2.1, JO[1] + 0.5], E[8] - S[8] - 16, 14, 0.8, hideAt=E[8] - S[8] + 1)], note="for later")
sfx(E[8] - 1, "pop_soft", -4)
pk = B["pocket"]
shot(pk, YARD, [A("brian", *BR, 0, "deadpan", HOLD, [(pk + 12, "thinking")])], close(*BR, 10.2, 0, 6, -0.4, 0.1), [held("sneaker", 0, rotY=70)], note="one shoe in hand")
sfx(pk + 12, "bonk", -12)

# =================================================================== 3. trade two: a shoe for a fishing rod
lk = B["lake"]
LB, LM = (-1.6, 0.4), (1.6, -0.4)
shot(lk, LAKE, [A("brian", LB[0], LB[1], None, "neutralTalk", [("walk", lk), ("holdSmall", -1)], path=[{"f": 0, "pos": [-9, 1.0]}, {"f": 46, "pos": list(LB)}]),
                A("manSock", *LM, -20, "worried", [("armsUp", lk + 20)], _hop=True)],
     move(((-0.5, 4.2, -4), 32, -8, 9), ((0, 3.3, -0.5), 17, 2, 6)), [held("sneaker", 0, rotY=70)], note="the lake")
sfx(lk, "transition", -4); sfx(lk + 4, "steps", -8); sfx(lk + 16, "frog_croak", -10)
fs = B["fish"]
P0, P1 = (-3.8, -0.8, -12.0), (2.8, -0.8, -12.0)
shot(fs, LAKE, [], move(((-0.6, 3.6, -11), 24, -5, 7), ((0.6, 3.8, -11), 21, 3, 6)),
     [fly("bigFish", P0, P1, 4, 30, 7.0, scale=2.2, rotZ=12), fly("sneaker", (P0[0] + 1.7, P0[1], P0[2] + 0.3), (P1[0] + 1.7, P1[1], P1[2] + 0.3), 4, 30, 7.0, scale=1.6, rotY=60, spin=1),
      burst(5, (-3.4, 0.4, -12), SPLASH, 45, 0.3, 0.3), burst(32, (3.6, 0.4, -12), SPLASH, 45, 0.3, 0.3)], note="the fish has the shoe")
sfx(fs + 4, "gen_splash_dive", 0); sfx(fs + 33, "gen_splash_dive", -4)
shot(S[9] - 3, LAKE, [A("manSock", *LM, -10, "scream", [("pointUp", W(9, 3))], [(W(9, 4), "fright")])], close(*LM, 11.0, -10, 3, 0.0, 0.1), shake=[(S[9], W(9, 3), [0.6, 0.5])], note="my left shoe")
shot(S[10] - 4, LAKE, [A("brian", *LB, 30, "bigHappy", HOLD), A("manSock", *LM, -30, "worried", faces=[(S[10] + 6, "amazed")])], push((0, 3.3, 0), 15.5, 0, 5, 0.08), [held("sneaker", 0, rotY=70)], note="trade you")
gv = B["give"]
shot(gv, LAKE, [A("brian", *LB, 30, "bigHappy", HOLD), A("manSock", *LM, -30, "bigHappy")], push((0, 2.8, 0), 15.0, 0, 8, 0.05),
     [fly("sneaker", hands(*LB, 30), (LM[0] + 0.55, 0.45, LM[1] + 0.25), 3, 18, 3.4, rotY=70, spin=1, hideAt=22)], note="shoe flies to the foot")
sfx(gv + 3, "whoosh_short"); sfx(gv + 21, "thud", -8); sfx(gv + 22, "ding", -8)
sn = B["shoeon"]
shot(sn, LAKE, [A("man", *LM, -10, "happyArcs", [("armsUp", sn)], path=[{"f": f, "pos": list(LM), "y": y} for f, y in ((0, 0), (7, 1.4), (14, 0), (20, 0.9), (26, 0))])],
     push((LM[0], 3.2, LM[1]), 13.5, -12, 6, 0.06), [burst(2, (LM[0], 0.6, LM[1] + 0.6), GOLD, 18, 0.16, 0.18)], note="two shoes again")
sfx(sn + 2, "chime3", -8)
shot(S[11] - 3, LAKE, [A("brian", *LB, 30, "surprised"), A("man", *LM, -26, "grittedAngry", [("castForward", -1)], [(W(11, 3), "deadpan")])],
     push((0, 3.5, 0), 16.0, -4, 5, 0.06), [rodfish(1, [-1.7, 2.9, -0.4])], note="take the rod")
rd = B["rod"]
shot(rd, LAKE, [A("brian", *LB, 18, "bigHappy", [("castForward", -1)], [(rd + 16, "confident")])], move(((LB[0] + 0.3, 4.1, 0.4), 15, 12, 4), ((LB[0] + 0.5, 4.2, 0.4), 13, 22, 3)),
     [rodfish(0, [1.5, 3.1, -0.3])], note="now he has a rod")
sfx(rd + 1, "whoosh_air", -6); sfx(rd + 4, "money", -6)
count(rd + 4, "TRADE 2/6", 5)

# =================================================================== 4. trade three: the rod for a giant cake
bk = B["bakery"]
HAT = (4.4, 10.0, -5.6)
BB, BA = (-1.6, 0.6), (1.8, -1.0)
shot(bk, BAKE, [A("brian", BB[0], BB[1], None, "neutralTalk", [("walk", bk)], path=[{"f": 0, "pos": [-9, 1.4]}, {"f": 34, "pos": list(BB)}]),
                A("bakerNoHat", *BA, 20, "worried", [("armsUp", -1)], _hop=True)],
     move(((0, 6.4, -5), 36, -6, 6), ((0.8, 5.8, -3), 27, 0, 5)), [thing("chefHat", HAT, rotZ=18)], note="the bakery")
sfx(bk, "transition", -4); sfx(bk + 4, "steps", -8)
shot(S[12] - 2, BAKE, [A("bakerNoHat", *BA, 0, "crying", [("armsUp", -1)], [(W(12, 2), "scream"), (W(12, 6), "crying")])],
     move(((2.9, 6.6, -2.6), 20, -8, -2), ((2.3, 5.2, -1.4), 14, -5, 0)), [thing("chefHat", HAT, rotZ=18)], note="my hat")
cs = B["cast"]
TIP = [1.9, 3.6, -1.2]
rod_at = [BB[0] + 0.9, 3.4, BB[1] + 0.6]
shot(cs, BAKE, [A("brian", *BB, 45, "determined", [("castForward", cs + 6)]), A("bakerNoHat", *BA, 16, "surprised")],
     move(((-0.2, 4.6, 0), 21, 10, 6), ((1.4, 6.4, -2.4), 25, 3, 3)),
     [rodfish(0, TIP, tipFrom=[-1.8, 3.2, -0.4], swingAt=8, line=[rod_at[0] + 1, 2.4, rod_at[2] + 1], lineTo=[HAT[0], HAT[1] + 0.8, HAT[2]], pullAt=13, pullDur=19), thing("chefHat", HAT, rotZ=18), text(30, (HAT[0] - 0.6, 12.0, HAT[2] + 0.6), "GOT IT!", "#ffd23c", 0.9, 16)], note="he casts")
sfx(cs + 8, "whoosh_quick"); sfx(cs + 14, "whoosh_air", -6); sfx(cs + 32, "bell_pop", -2)
rl = B["reel"]
HEADPOS = (BA[0], 5.55, BA[1])
shot(rl, BAKE, [A("brian", *BB, 45, "bigHappy", [("castForward", -1)]), A("bakerNoHat", *BA, -10, "amazed", faces=[(rl + 28, "happyArcs")])],
     push((0.7, 5.4, -1.6), 23, 5, 4, 0.08),
     [rodfish(0, TIP, line=[HAT[0], HAT[1] + 0.8, HAT[2]], lineTo=[HEADPOS[0], HEADPOS[1] + 0.9, HEADPOS[2]], pullAt=4, pullDur=24), fly("chefHat", HAT, HEADPOS, 4, 24, 1.2, rotZ=0),
      burst(29, (BA[0], 6.6, BA[1] + 0.4), GOLD, 20, 0.16, 0.18)], note="hat lands")
sfx(rl + 4, "count_up", -12); sfx(rl + 28, "pop_soft", 2); sfx(rl + 30, "ding", -6)
shot(S[13] - 3, BAKE, [A("brian", -1.9, -0.4, 24, "surprised", faces=[(W(13, 3), "amazed")]), A("baker", 1.9, -0.8, -22, "bigHappy", [("shrugOut", S[13] + 4)])],
     push((0, 3.5, 0), 18.5, -2, 6, 0.06), [thing("giantCake", (0.0, 0, 1.8), popAt=W(13, 3) - S[13] + 3, scale=0.72)], note="take the cake")
sfx(W(13, 3), "boom_holy", -12)
ca = B["cake"]
shot(ca, BAKE, [A("brian", 0, 1.0, None, "neutralTalk", [("walk", ca), ("holdSmall", -1)], path=[{"f": 0, "pos": [1.0, 1.4]}, {"f": 68, "pos": [-7.0, 1.4]}]), A("baker", 2.8, -1.4, -40, "bigHappy", [("wave", ca + 6)])],
     move(((0.8, 3.8, 0.6), 18, 6, 5), ((-4.6, 3.8, 1.2), 17, -6, 5)), [held("giantCake", 0, scale=0.9)], note="walking cake")
sfx(ca, "steps_slow", -6); sfx(ca + 30, "steps_slow", -8); sfx(ca + 3, "money", -6)
count(ca + 3, "TRADE 3/6", 40)

# =================================================================== 5. trade four: the cake for Nana's scooter
nn = B["nana"]
NA, NB = (-1.7, -0.8), (1.5, 0.2)
SCOOT = (0.6, 0, 3.2)
shot(nn, NANA, [A("nana", *NA, 30, "neutralTalk", faces=[(nn + 14, "amazed")]), A("brian", NB[0], NB[1], None, "neutralTalk", [("walk", nn), ("holdSmall", -1)], path=[{"f": 0, "pos": [9, 1.0]}, {"f": 30, "pos": list(NB)}])],
     move(((0, 6, -5), 36, 8, 8), ((0, 3.4, 0), 20, 0, 7)), [held("giantCake", 1, scale=0.85), thing("pinkScooter", SCOOT, rotY=-10)], note="nana's porch")
sfx(nn, "transition", -4); sfx(nn + 4, "steps_slow", -8)
shot(S[14] - 3, NANA, [A("nana", *NA, 12, "amazed", faces=[(W(14, 3), "bigHappy")])], close(*NA, 10.4, 12, 3, 0.1, 0.12), note="for me")
shot(S[15] - 4, NANA, [A("brian", 1.4, 0.6, -14, "bigHappy", faces=[(W(15, 2), "wink")])], push((0.2, 3.4, 0.6), 15.5, -6, 5, 0.06),
     [thing("giantCake", (-1.6, 0, 0.6), scale=0.75), thing("pinkScooter", (0.8, 0, 3.0), rotY=-12)], note="for your scooter")
sfx(W(15, 2), "bell_pop", -8)
shot(S[16] - 4, NANA, [A("nana", -1.0, -0.4, 10, "bigHappy", [("shrugOut", W(16, 1))], [(W(16, 1), "confident"), (W(16, 5), "wink")])], move(((-0.2, 3.5, 0.2), 16, 8, 6), ((-0.9, 3.8, -0.4), 12, 5, 4)),
     [thing("pinkScooter", (0.4, 0, 2.4), rotY=165)], note="no brakes")
sfx(W(16, 5), "sting", -12)


def rider(x=0.0, face="surprised", clips=(("holdBars", -10),), faces=(), who="brian"):
    d = A(who, x, 0, 90, face, list(clips), list(faces))
    d["attach"] = {"to": "scooter", "keys": [{"f": 0, "pos": [0, 0, 0]}]}
    return d


mt = B["mount"]
shot(mt, NANA, [rider(face="confident", faces=[(mt + 16, "fright")]), A("nana", -3.1, -2.2, 30, "happyArcs", [("wave", mt)])],
     push((0.2, 3.4, 0.4), 18, 14, 7, 0.05), [{"type": "pinkScooter", "from": [-0.6, 0, 1.2], "pos": [0.6, 0, 1.2], "moveAt": 16, "moveDur": 12, "easing": "easeInSine"}], note="on the scooter")
sfx(mt + 2, "money", -6); sfx(mt + 16, "whoosh_quick")
count(mt + 2, "TRADE 4/6", 300)
rdx = B["ride"]
# the camera rides along at the scooter's speed: the scooter stays in frame and the street rushes past
shot(rdx, NANA, [rider(face="scream")], lambda n: [K(0, (-15.6, 3.4, 8), 17, 34, 7), K(n, (16.4, 3.4, 8), 16, 22, 6, "linear")],
     [{"type": "pinkScooter", "from": [-16, 0, 8], "pos": [16, 0, 8], "moveAt": 0, "moveDur": 58}], shake=[(rdx, rdx + 58, [0.25, 0.25])], note="no brakes")
sfx(rdx, "whoosh_air", 0); sfx(rdx + 20, "whoosh_quick", -2); sfx(rdx + 40, "whoosh_air", -2)
jp = B["jump"]
shot(jp, NANA, [A("kyle", 0, 2.0, 0, "cocky", [("startle", jp + 6), ("sitFloor", jp + 14)], [(jp + 6, "fright"), (jp + 24, "scream")]), rider(face="scream", clips=(("armsUp", -10),))],
     move(((0, 4.8, 2), 24, -16, 5), ((0, 5.0, 2), 23, 4, 3)),
     [{"type": "pinkScooter", "from": [-9, 0, 2.8], "pos": [9, 0, 2.8], "moveAt": 0, "moveDur": 64, "jumpAt": 13, "jumpDur": 36, "jumpHeight": 6.2}], note="over kyle")
sfx(jp + 16, "whoosh_air", 0); sfx(jp + 20, "bonk", -10); sfx(jp + 46, "thud", -2); sfx(jp + 62, "crash", -6)

# =================================================================== 6. trade five: the scooter for a hen
sp = B["stop"]
SM, SB = (2.2, 0.0), (-1.6, 0.6)
shot(sp, LAKE, [rider(face="fright", faces=[(sp + 28, "neutralTalk")]), A("man", *SM, -40, "worried", faces=[(sp + 22, "surprised")])],
     push((-0.1, 3.5, 0.6), 19, -4, 6, 0.06), [{"type": "pinkScooter", "from": [-13, 0, 1.2], "pos": [-1.7, 0, 1.2], "moveAt": 0, "moveDur": 30, "easing": "easeOutSine"},
                                          burst(28, (1.0, 0.4, 1.4), ["#d8c8a8", "#f0e6d0"], 24, 0.14, 0.24, 0.004)], note="he stops by the lake")
sfx(sp, "transition", -4); sfx(sp + 18, "record_scratch", -8)
shot(S[17] - 2, LAKE, [A("man", *SM, -14, "grittedAngry", [("pointUp", W(17, 2))], [(W(17, 4), "angryTalk")])], move(((SM[0], MID, SM[1]), 12, -14, 3), ((SM[0], MID + 0.2, SM[1]), 9.6, -10, 1)), note="i need that")
sfx(W(17, 4), "thud", -8)
shot(S[18] - 3, LAKE, [A("brian", *SB, 24, "suspicious")], close(*SB, 10.2, 24, 3, 0.0, 0.08), note="what do you have")
lo = B["look"]
shot(lo, LAKE, [A("man", *SM, -14, "thinking", [("lookDownSlow", lo)])], close(*SM, 10.8, -14, 6, -0.3, 0.06), note="he thinks")
sfx(lo + 2, "clock_tick", -6)
shot(S[19] - 2, LAKE, [A("man", *SM, -8, "dotSmile")], close(*SM, 9.4, -8, 2, 0.1, 0.14), note="barbara")
rv = B["reveal"]
shot(rv, LAKE, [A("man", *SM, -24, "happyArcs", HOLD)], move(((SM[0] - 0.2, 3.3, SM[1]), 13, -26, 5), ((SM[0] - 0.3, 3.2, SM[1] + 0.6), 10, -22, 4)),
     [held("hen", 0, popAt=4, stareAt=18, **HEN_HOLD), burst(5, (SM[0] - 0.6, 3.2, SM[1] + 1.2), ["#ffffff", "#f4ead0"], 26, 0.14, 0.2, 0.004)], note="the hen")
sfx(rv + 4, "pop_soft", 3); sfx(rv + 8, "coo", 0); sfx(rv + 10, "wings", -10)
cr = B["crash"]
shot(cr, LAKE, [A("brian", -1.2, 1.4, 8, "deadpan", HOLD, [(cr + 34, "sad")]), rider(who="man", face="bigHappy")],
     push((0.7, 3.4, 0.4), 18, 6, 6, 0.06),
     [held("hen", 0, stareAt=30, **HEN_HOLD), {"type": "pinkScooter", "from": [1.2, 0, -2.2], "pos": [20, 0, -2.2], "moveAt": 6, "moveDur": 44, "easing": "easeInSine"}], note="man leaves; counter falls")
sfx(cr + 4, "whoosh_air", -2); sfx(cr + 20, "sad_trombone", -2)
count(cr + 18, "TRADE 5/6", 2)
la = B["laugh"]
shot(la, LAKE, [A("kyle", 1.7, 0.4, -18, "laugh", [("pointUp", la + 4), ("cryFists", la + 56)], [(la + 56, "crying"), (la + 72, "laugh")], path=[{"f": f, "pos": [1.7, 0.4], "y": 0.25 if (f // 7) % 2 else 0.0} for f in range(0, 120, 7)]),
                A("brian", -1.6, 0.6, 18, "deadpan", HOLD)],
     lambda n: [K(0, (0.1, 3.3, 0.6), 16, -4, 5), K(56, (1.85, 3.6, 0.6), 10.5, -8, 4, "easeInOutSine"), K(n, (0, 3.3, 0.6), 16.5, 2, 5, "easeInOutSine")],
     [held("hen", 1, **HEN_HOLD), text(12, (1.7, 5.85, 0.6), "HA HA HA!", "#ffd23c", 0.65, 50, rise=0)], note="kyle cries laughing")
sfx(la + 40, "crowd_laugh", -12)
s2 = B["stare2"]
shot(s2, LAKE, [A("brian", -1.0, 0.6, 0, "deadpan", HOLD)], push((-1.0, 3.1, 1.2), 10.4, 0, 3, 0.1), [held("hen", 0, stareAt=0, **HEN_HOLD)], note="the hen stares")
shot(s2 + 28, LAKE, [A("brian", -1.0, 0.6, 0, "suspicious", HOLD)], push((-1.0, 3.6, 0.8), 9.2, 0, 2, 0.12), [held("hen", 0, stareAt=0, **HEN_HOLD)], note="brian stares back")
sfx(s2, "clock_tick", -4); sfx(s2 + 28, "riser_fear", -8)
ly = B["lay"]
HEN = (0.1, 0.0, 1.6)
shot(ly, LAKE, [A("brian", -0.9, -1.6, 16, "worried", faces=[(ly + 42, "amazed")])], move(((0.1, 2.8, 0.4), 16, 4, 9), ((0.6, 1.8, 1.6), 11.5, -3, 8)),
     [thing("hen", HEN, rotY=-12, layAt=42), fly("goldenEgg", (HEN[0], 0.7, HEN[2] - 0.9), (HEN[0] + 1.5, 0.62, HEN[2] + 0.9), 44, 10, 0.9, at=44),
      text(43, (HEN[0] + 1.0, 3.3, 1.8), "PLOP!", "#ffd23c", 0.8, 14)], shake=[(ly + 22, ly + 42, [0.35, 0.3])], note="she strains")
sfx(ly + 16, "riser_burst", -8); sfx(ly + 43, "pop_soft", 4); sfx(ly + 46, "ding_big", -2)
eg = B["egg"]
shot(eg, LAKE, [A("brian", -1.2, 0.8, 8, "amazed", HOLD, [(eg + 30, "bigHappy")]), A("kyle", 1.9, -0.8, -26, "laugh", faces=[(eg + 8, "surprised"), (eg + 30, "amazed")])],
     move(((-1.1, 3.3, 1.4), 10, 3, 3), ((0.2, 3.4, 0.4), 16, -3, 5)),
     [held("goldenEgg", 0), burst(2, (-1.2, 3.4, 2.0), GOLD, 30, 0.34, 0.22, 0.006), text(16, (-0.8, 6.5, 0.8), "GOLD!", "#ffd23c", 0.95, 34)], shake=[(eg, eg + 12, [1.0, 0.9])], note="golden egg")
sfx(eg, "boom_holy", -4); sfx(eg + 4, "choir", -8); sfx(eg + 18, "money", -2)
count(eg + 6, "GOLDEN EGG", 1000000)

# =================================================================== 7. Kyle copies
shot(S[20] - 6, YARD, [A("kyle", 0.0, 0.0, 0, "cocky", [("pointUp", W(20, 8))], [(W(20, 9), "confident")])], move(((0, 3.6, 0), 14, -12, 4), ((0, 3.8, 0), 10.5, 2, 2)), note="one trade")
sfx(S[20] - 6, "transition", -4)
count(S[20] - 6, "GOLDEN EGG", 1000000, off=True)   # this part is Kyle's: Brian's counter steps aside
count(B["car"], "GOLDEN EGG", 1000000)
for i, (beat, who, things, face, label) in enumerate((
        ("m1", "kyleNoPhones", [held("jacket", 0)], "bigHappy", "TRADE 1"),
        ("m2", "kyleNoPhones", [held("bigFish", 0)], "confident", "TRADE 2"),
        ("m3", "kyleNoPhones", [held("sneaker", 0, hands="L", offset=[0, 0.1, 0.5], rotY=70), held("sneaker", 0, hands="R", offset=[0, 0.1, 0.5], rotY=-70)], "smug", "TRADE 3"),
        ("m4", "kyleSockNoPhones", [held("sneaker", 0, rotY=70)], "deadpan", "TRADE 4"))):
    a = B[beat]
    x = (-1.6, 1.6, -1.0, 0.0)[i]
    shot(a, YARD, [A(who, x, 0.0, (10, -10, 6, 0)[i], face, HOLD, [(a + 26, "crying")] if beat == "m4" else [])],
         push((x, 3.3, 0.4), (13.5, 13.0, 12.5, 12.0)[i], (8, -8, 4, 0)[i], 6, 0.1), [*things, text(1, (x, 6.4, 0.4), label, "#ffd23c", 0.85, 24)], note=f"kyle {beat}")
    sfx(a, "whoosh_short", -4); sfx(a + 3, "pop_soft", -2)
sfx(B["m4"] + 14, "sad_trombone_short", -2)

# =================================================================== 8. trade six: the egg for the mansion
cr2 = B["car"]
CB, CA = (1.5, 1.6), (-1.5, 0.8)
CAR = (-1.0, 0, -4.6)
shot(cr2, LAKE, [A("brian", *CB, -20, "surprised", HOLD)], move(((-4.5, 3.6, -2), 30, 8, 8), ((0, 3.4, -1), 22, 0, 7)),
     [{"type": "blackCar", "from": [-26, 0, -4.6], "pos": list(CAR), "moveAt": 0, "moveDur": 40}, held("goldenEgg", 0)], note="black car")
sfx(cr2, "rumble", -10); sfx(cr2 + 40, "thud", -6)
shot(S[21] - 3, LAKE, [A("bakerRich", *CA, 8, "thinking", faces=[(W(21, 5), "amazed")])], move(((CA[0], MID, CA[1]), 12.5, 10, 4), ((CA[0], MID + 0.2, CA[1]), 10, 8, 2)),
     [{"type": "blackCar", "pos": list(CAR)}], note="ten years")
shot(S[22] - 4, LAKE, [A("bakerRich", *CA, 34, "bigHappy", [("holdSmall", -1)]), A("brian", *CB, -30, "surprised", HOLD, [(W(22, 3), "amazed")])],
     push((0, 3.3, 1.2), 15.5, 0, 5, 0.06), [{"type": "blackCar", "pos": list(CAR)}, held("bigKey", 0, scale=1.3), held("goldenEgg", 1)], note="the house is yours")
sfx(W(22, 1), "choir", -12)
ky = B["key"]
h_ca, h_cb = hands(*CA, 34), hands(*CB, -30)
shot(ky, LAKE, [A("bakerRich", *CA, 34, "happyArcs", HOLD), A("brian", *CB, -30, "amazed", HOLD, [(ky + 26, "bigHappy")])],
     push((0, 3.3, 1.2), 15.0, 0, 6, 0.05),
     [{"type": "blackCar", "pos": list(CAR)}, fly("goldenEgg", h_cb, h_ca, 4, 18, 3.6, hideAt=22), held("goldenEgg", 0, at=22), fly("bigKey", h_ca, h_cb, 4, 18, 2.0, spin=1, scale=1.3, hideAt=22), held("bigKey", 1, at=22, scale=1.3),
      burst(23, (CB[0] - 0.4, 3.4, CB[1] + 0.8), GOLD, 40, 0.28, 0.22, 0.008)], note="egg for key")
sfx(ky + 4, "whoosh_quick"); sfx(ky + 22, "money", 0); sfx(ky + 24, "fanfare", -4)
count(ky + 24, "TRADE 6/6", 2000000)

tg = B["tourgate"]
shot(tg, MANSION, [A("brian", 0, 0, None, "amazed", [("walk", tg)], [(tg + 30, "bigHappy")], path=[{"f": 0, "pos": [0, 9.0]}, {"f": 62, "pos": [0, -3.0]}])],
     move(((0, 5.5, -8), 36, 0, 6), ((0, 7.0, -18), 44, 0, 13)), [thing("goldGate", (0, 0, GATE_Z), open=0.95), text(14, (0, 13.2, -4), "MY MANSION!", "#ffd23c", 1.2, 44)], note="my mansion")
sfx(tg, "transition"); sfx(tg + 6, "choir_big", -6)
th = B["tourhall"]
shot(th, HALL, [A("brian", 0, 1, None, "bigHappy", [("walk", th), ("armsUp", th + 24)], path=[{"f": 0, "pos": [0, 9]}, {"f": 24, "pos": [0, 2]}, {"f": 60, "pos": [0, 2]}])],
     move(((0, 7, -8), 34, 0, 9), ((0, 5.2, -1), 23, 0, 5)), note="the stairs", fov=44)
sfx(th + 24, "sparkle", -6)
tp = B["tourpool"]
shot(tp, MANSION, [A("brian", 11, -6, 90, "happyArcs", [("ballCurl", tp + 14)], path=[{"f": 0, "pos": [10.5, -7.0], "y": 0}, {"f": 12, "pos": [11.5, -7.2], "y": 0}, {"f": 24, "pos": [14.0, -7.6], "y": 5.2}, {"f": 36, "pos": [16.6, -8.0], "y": -0.4}, {"f": 52, "pos": [16.8, -8.0], "y": -3.4}])],
     move(((12.4, 4.0, -7.3), 19, -20, 13), ((16.0, 2.8, -8), 18, -8, 16)),
     [burst(35, (16.8, 1.0, -8), SPLASH, 90, 0.42, 0.34, 0.012), text(36, (16.6, 6.4, -8), "SPLASH!", "#9ad8ff", 1.1, 16)], note="cannonball")
sfx(tp + 14, "whoosh_air", -4); sfx(tp + 35, "gen_splash_dive", 3)
tt = B["tourthrone"]
shot(tt, HALL, [A("brian", -13.0, -6.6, 0, "smug", [("chairSit", -1)], [(tt + 22, "happyArcs")], y=2.5, contactShadow=0)],
     move(((-13, 5.2, -7), 19, 12, 4), ((-13, 5.2, -7), 14.5, 4, 3)), note="the throne", fov=42)
sfx(tt + 2, "fanfare", -10)
tb = B["tourbed"]
shot(tb, HALL, [A("brian", 13.5, -6.0, 0, "happyArcs", [("armsUp", -1)], [(tb + 20, "bigHappy")], path=[{"f": f, "pos": [13.5, -6.0], "y": 2.4 if (f % 18) == 0 else 5.4} for f in range(0, 63, 9)], contactShadow=0)],
     move(((13.5, 6.0, -6), 22, -14, 6), ((13.5, 6.2, -6), 19, -6, 5)), [text(10, (13.5, 11.8, -5), "BOING!", "#ff8ab0", 1.2, 30)], note="jumping on the bed", fov=42)
sfx(tb, "bonk", -6); sfx(tb + 18, "bonk", -6); sfx(tb + 36, "bonk", -8)

# =================================================================== 9. the empty fridge and Josh
fr = B["fridge"]
shot(fr, KITCHEN, [A("brian", -2.2, -0.6, 18, "neutralTalk", faces=[(fr + 22, "deadpan"), (fr + 42, "sad")])],
     move(((-0.4, 4.6, -3), 26, 4, 7), ((-1.0, 4.4, -3), 21, 9, 6)),
     [{"type": "fridge", "openAt": 10}, text(30, (-2.2, 7.3, -0.2), "GRRRR...", "#ffffff", 1.1, 28)], note="empty fridge", fov=42)
sfx(fr, "transition"); sfx(fr + 10, "door_creak", -4); sfx(fr + 26, "sad_tune", -8); sfx(fr + 32, "rumble", -4)
js = B["josh"]
B9, J9 = (-1.3, -1.4), (1.4, 3.2)
shot(js, MANSION, [A("josh", J9[0], J9[1], None, "bigHappy", [("walk", js), ("holdSmall", -1)], path=[{"f": 0, "pos": [6.0, 3.6]}, {"f": 26, "pos": list(J9)}]), A("brian", *B9, 24, "sad", faces=[(js + 26, "surprised")])],
     move(((0.6, 3.8, 1), 21, 6, 8), ((0.1, 3.5, 1), 18, 2, 7)), [thing("goldGate", (0, 0, 0.5), open=0.7), held("cookie", 0), text(16, (J9[0] + 0.4, 7.4, J9[1]), "?!", "#ffffff", 1.1, 24)], note="josh at the gate")
sfx(js + 2, "steps", -8); sfx(js + 16, "choir", -10)
shot(S[23] - 3, MANSION, [A("brian", *B9, 16, "amazed", faces=[(W(23, 1), "ooo")])], move(((B9[0], MID, B9[1]), 11, 16, 3), ((B9[0], MID + 0.3, B9[1]), 8.6, 14, 2)), note="is that")
shot(S[24] - 4, MANSION, [A("josh", *J9, -12, "confident", HOLD)], push((J9[0], 3.5, J9[1]), 11.0, -12, 4, 0.12), [held("cookie", 0, scale=1.1), burst(2, (J9[0] - 0.4, 3.2, J9[1] + 1.4), GOLD, 14, 0.1, 0.14, 0.001)], note="saved it")
sfx(S[24], "sparkle", -4)
shot(S[25] - 3, MANSION, [A("brian", *B9, 24, "gulp", HOLD), A("josh", *J9, -30, "wink", HOLD)], push((0, 3.3, 1), 16.5, 4, 5, 0.06),
     [thing("goldGate", (0, 0, -4.0), open=0.9), held("bigKey", 0, scale=1.3), held("cookie", 1)], note="wanna trade")
tk = B["think"]
shot(tk, MANSION, [], move(((0, 7.5, -20), 44, -8, 9), ((0, 8.5, -22), 40, 5, 8)), [], note="look at the mansion")
shot(tk + 28, MANSION, [A("josh", *J9, -12, "dotSmile", HOLD)], move(((J9[0] - 0.2, 3.3, J9[1] + 1.2), 8.0, -12, 6), ((J9[0] - 0.2, 3.2, J9[1] + 1.2), 5.4, -10, 4)), [held("cookie", 0, scale=1.1)], note="look at the cookie")
sfx(tk, "riser_fear", -6); sfx(tk + 28, "choir", -6); sfx(tk + 30, "gulp", -4)
kf = B["keyfly"]
h_b9, h_j9 = hands(*B9, 36), hands(*J9, -40)
shot(kf, MANSION, [A("brian", *B9, 36, "determined", HOLD, [(kf + 22, "happyArcs")]), A("josh", *J9, -40, "surprised", HOLD, [(kf + 20, "bigHappy")])],
     push((0, 3.3, 0.8), 16.5, -10, 6, 0.05),
     [fly("bigKey", h_b9, h_j9, 3, 18, 3.6, spin=2, scale=1.3, hideAt=21), held("bigKey", 1, at=21, scale=1.3), fly("cookie", h_j9, h_b9, 3, 18, 2.0, spin=1, hideAt=21), held("cookie", 0, at=21)], note="deal")
sfx(kf + 3, "whoosh_quick"); sfx(kf + 21, "pop_soft", 2); sfx(kf + 24, "sad_trombone_short", -10)
count(kf + 22, "COOKIE", 1)
bt = B["bite"]
shot(bt, MANSION, [A("brian", -0.6, 1.8, 8, "bigHappy", HOLD, [(bt + 12, "yumChew"), (bt + 26, "happyArcs"), (bt + 34, "yumChew")])],
     push((-0.6, 3.5, 2.2), 9.6, 8, 4, 0.14), [held("cookie", 0, scale=1.15, biteAt=14, offset=[0, 0.5, 0.45]), burst(14, (-0.6, 3.8, 3.4), ["#d89a4e", "#4a2410"], 16, 0.12, 0.12, 0.012)], note="happy bite")
sfx(bt + 13, "gen_sushi_munch", 0); sfx(bt + 4, "ding", -12)
cl = B["close"]
IN, OUT = (1.2, -2.4), (-1.0, 4.2)
shot(cl, MANSION, [A("josh", *IN, -12, "wink", [("wave", cl + 16)]), A("brian", *OUT, 192, "yumChew", HOLD)],
     push((0, 3.4, 0), 18, 9, 8, 0.05), [thing("goldGate", (0, 0, 0.5), open=0.8, closeAt=8, closeDur=16), held("cookie", 1, biteAt=0)], note="josh closes the gate")
sfx(cl + 8, "door_creak", -4); sfx(cl + 22, "crash", -10); sfx(cl + 24, "thud", 0)
shot(S[26] - 6, MANSION, [A("brian", -1.4, 4.2, 6, "yumChew", HOLD, [(S[26] - 1, "surprised")])], push((-1.4, 3.5, 4.6), 10.2, 8, 3, 0.1),
     [thing("goldGate", (0, 0, 0.5)), held("cookie", 0, biteAt=0, offset=[0, -0.2, 0.45])], note="wait")
sfx(S[26] - 2, "record_scratch", -8)
shot(S[27] - 8, MANSION, [A("kyleSock", 1.5, 4.6, None, "bigHappy", [("walk", S[27] - 8), ("holdSmall", -1)], path=[{"f": 0, "pos": [9.0, 5.2]}, {"f": 18, "pos": [2.5, 4.6]}, {"f": 40, "pos": [2.5, 4.6]}]), A("brian", -1.8, 4.0, 34, "surprised", HOLD)],
     move(((0.6, 3.3, 4), 18.5, -8, 7), ((0.35, 3.3, 4), 17, 0, 6)), [thing("goldGate", (0, 0, 0.5)), held("sneaker", 0, rotY=70), held("cookie", 1, biteAt=0)], note="kyle runs in")
sfx(S[27] - 7, "steps", -4)
shot(W(27, 1) + 6, MANSION, [A("kyleSock", 2.5, 4.6, -8, "bigHappy", HOLD, [(W(27, 3), "laugh")])], push((2.5, 3.5, 4.6), 11.0, -8, 4, 0.12),
     [thing("goldGate", (0, 0, 0.5)), held("sneaker", 0, rotY=70, scale=1.15)], note="i have a shoe")
en = B["end"]
shot(en, MANSION, [A("brian", -1.4, 4.2, 0, "deadpan", HOLD, [(en + 34, "suspicious")])], push((-1.4, 3.6, 4.2), 9.2, 0, 2, 0.1),
     [thing("goldGate", (0, 0, 0.5)), held("cookie", 0, biteAt=0, offset=[0, -0.2, 0.45])], note="to camera")
sfx(en + 4, "bonk", -8); sfx(en + 30, "chime1", -10)


# =================================================================== build
def settle(d):
    """move the start of a walk that stops, so the distance ends where the legs are together (stride 4.6 / 6.5)"""
    path, clips = d.get("path"), [c for c, _ in d.get("_clips", [])]
    stride = 4.6 if "walk" in clips else 6.5 if "runLeaning" in clips else None
    if not path or stride is None or len(path) < 2 or path[-1]["pos"] != path[-2]["pos"] and "walk" not in clips:
        return
    moves = [i for i in range(1, len(path)) if path[i]["pos"] != path[i - 1]["pos"]]
    last = path[moves[-1]]["pos"]
    total = sum(math.dist(path[i]["pos"], path[i - 1]["pos"]) for i in moves)
    step = stride / 2
    want = stride / 4 + step * max(0, round((total - stride / 4) / step))
    first = path[0]["pos"]
    k = want / total
    path[0]["pos"] = [round(last[0] + (first[0] - last[0]) * k, 3), round(last[1] + (first[1] - last[1]) * k, 3)]


def build():
    out = []
    for i, s in enumerate(SHOTS):
        a, b = s["a"], (SHOTS[i + 1]["a"] if i + 1 < len(SHOTS) else TOTAL)
        n = b - a
        assert n > 0, (i, s["note"], a, b)
        actors = []
        for d in s["actors"]:
            d = dict(d)
            who, face, faces, clips = d["character"], d.pop("_face"), d.pop("_faces"), d.pop("_clips")
            if d.pop("_hop", False):
                x, z = d["pos"]
                d["path"] = hop(n, x, z)
            if d.get("path"):
                d["path"] = copy.deepcopy(d["path"])
                settle({**d, "_clips": clips})
            d["faces"] = [{"f": 0, "v": face}] + [{"f": max(0, f - a), "v": v} for f, v in faces if f < b]
            if clips:
                d["clips"] = [{"clip": c, "at": (max(0, at - a) if at >= 0 else -10)} for c, at in clips if at < b]
            talk = speech(who, a, b)
            if talk:
                d["talk"] = talk
            actors.append(d)
        cam_ = {"fov": s["fov"], "keys": s["camera"](n)}
        if s["shake"]:
            cam_["shake"] = [{"f0": f0 - a, "f1": f1 - a, "ampDeg": amp, "mode": "random", "decay": 0.1} for f0, f1, amp in s["shake"]]
        focus = cam_["keys"][-1]["target"]
        out.append({"id": f"s{i:02d}", "frames": n, "set": s["set"], "look": s["look"], "setParams": s["params"], "actors": actors,
                    "camera": cam_, "vfx": [dict(v) for v in s["vfx"]], "shadow": s["shadow"] or {"focus": [focus[0], 0, focus[2]], "extent": 28}})
    return out


shots = build()


def caption_text(w):
    bare = re.sub(r"[^A-Za-z0-9'’-]", "", w).replace("’", "'")
    if re.fullmatch(r"(?i)a{3,}h*|m{3,}|(ha)+", bare):
        return ""
    if len(bare) > 1 and bare.isupper():
        return bare
    return bare.upper() if bare in ("I",) else bare.lower() if bare not in ("Brian", "Barbara", "Barbara's") else bare


captions = []
for n in sorted(WORDS, key=lambda k: S[k]):
    if n in (28, 29, 30):
        continue
    for w, s, e in WORDS[n]["words"]:
        c = caption_text(w)
        if c:
            captions.append({"w": c, "f": S[n] + round(s * FPS)})
    nxt = min((S[m] for m in S if S[m] > S[n] and m not in (28, 29, 30)), default=TOTAL + 99)
    if nxt - E[n] > 14:
        captions.append({"w": "", "f": E[n] + 5})
captions.sort(key=lambda c: c["f"])
COUNTER.sort(key=lambda c: c["f"])

base = {"fps": FPS, "width": 720, "height": 1280, "cast": CAST}
(here / "final.json").write_text(json.dumps({"audio": "audio/cookie-trade.wav", "captions": captions, "counter": COUNTER, "shots": {**base, "shots": shots}}), encoding="utf-8")
board = []
for i, s in enumerate(shots):
    for k, frac in enumerate((0.3, 0.85)):
        t_ = dict(s); t_["startAt"] = int(s["frames"] * frac); t_["frames"] = 1; t_["id"] = f"{s['id']}_{k}"
        board.append(t_)
(here / "board.json").write_text(json.dumps({"captions": [], "shots": {**base, "shots": board}}), encoding="utf-8")
(here / "cues.json").write_text(json.dumps({"total": TOTAL, "lines": [{"f": S[n], "file": WORDS[n]["file"], "who": WORDS[n]["who"]} for n in sorted(S, key=S.get)], "sfx": sorted(CUES, key=lambda c: c["f"]), "beats": BEAT}, indent=1), encoding="utf-8")
print(f"{len(shots)} shots, {TOTAL} frames = {TOTAL / FPS:.1f} s, {len(CUES)} sound cues")
for i, s in enumerate(SHOTS):
    print(i, s["a"], s["note"])
