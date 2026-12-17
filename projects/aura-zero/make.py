"""aura zero: builds final.json (shots + captions), board.json (stills) and cues.json (voices and sounds) from the
voice lines. Run: python make.py. Times are global frames at 30 fps until a shot turns them into local ones."""
import json, math, pathlib, re

here = pathlib.Path(__file__).parent
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))
WORDS = {int(k): v for k, v in json.loads((here / "words.json").read_text(encoding="utf-8")).items()}
FPS = 30

# ------------------------------------------------------------------ timeline: lines (with the pause before) and action beats
TL = [("beat", "open", 14), (1, 0), (2, 8), ("beat", "lunch", 16), (3, 8), (4, 8), (5, 8), (6, 12),
      ("beat", "cookie", 112), (7, 4), (8, 8),
      ("beat", "walk", 46), (9, 4), (10, 8), ("beat", "ring", 26), (11, 4), (12, 6),
      (13, 26), (14, 10), (15, 14), (16, 12), (17, 8), (18, 8), ("beat", "stepon", 62), (19, 4), ("beat", "expel", 30),
      (20, 24), ("beat", "trip", 70), (21, 8), ("beat", "pull", 26), ("beat", "diiing", 66), (22, 4), (23, 8), (24, 14), (25, 12),
      ("beat", "roof", 112), (26, 0), (27, 14), ("beat", "awe", 30),
      (28, 6), (29, 10), (30, 8), (31, 12), ("beat", "party", 34),
      (32, 6), (33, 10), (34, 8), ("beat", "zoom", 66), (35, 0), (36, 12),
      ("beat", "nextday", 44), (37, 4), (38, 10), ("beat", "tiny", 34), (39, 2), (40, 8), ("beat", "crash", 66)]
S, E, BEAT = {}, {}, {}
t = 0
for item in TL:
    if item[0] == "beat":
        BEAT[item[1]] = (t, t + item[2]); t += item[2]
    else:
        n, gap = item; t += gap; S[n] = t; t += math.ceil(WORDS[n]["dur"] * FPS); E[n] = t
TOTAL = t


def W(n, i):
    """global frame of word i of line n"""
    ws = WORDS[n]["words"]
    return S[n] + round(ws[min(i, len(ws) - 1)][1] * FPS)


def speech(who, a, b):
    """local ranges in which `who` is speaking during the shot [a, b)"""
    out = []
    for n, L in WORDS.items():
        if L["who"] != who or E[n] <= a or S[n] >= b:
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


# ------------------------------------------------------------------ actors, camera, tags, sounds
def A(who, x, z, yaw=0, face="neutralTalk", clips=(), faces=(), **kw):
    d = {"character": who, "pos": [x, z], "_face": face, "_faces": list(faces), "_clips": list(clips)}
    if yaw is not None:  # walkers face the way they go
        d["yaw"] = yaw
    d.update(kw)
    return d


def cam(target, dist, yaw=0.0, pitch=4.0, fov=47):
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


def tag(i, text, color="#ffd23c", **kw):
    return {"type": "auraTag", "headOf": i, "text": text, "color": color, **kw}


ZERO = "#ff5148"
NUMBER = {"brian": "0", "josh": "312", "principal": "8,500", "lunchlady": "40", "kid": "57", "s1": "740", "s2": "215", "s3": "1,300", "s4": "96+4", "s5": "480", "s6": "620"}

SHOTS = []


def shot(a, set_, look, actors, camera, vfx=(), params=None, shake=(), over=None, shadow=None, tags=True, kyle="card", fov=47, note=""):
    """a shot that starts at global frame `a` (it ends where the next one starts)"""
    SHOTS.append(dict(a=a, set=set_, look=look, actors=actors, camera=camera, vfx=vfx if callable(vfx) else list(vfx), params=params or {}, shake=list(shake), over=over, shadow=shadow, tags=tags, kyle=kyle, fov=fov, note=note))


def build():
    out = []
    for i, s in enumerate(SHOTS):
        a, b = s["a"], (SHOTS[i + 1]["a"] if i + 1 < len(SHOTS) else TOTAL)
        n = b - a
        assert n > 0, (i, s["note"], a, b)
        val = lambda v: v(n) if callable(v) else v
        actors, vfx = [], [dict(v) for v in val(s["vfx"])]
        for k, d in enumerate(s["actors"]):
            d = dict(d)
            who, face, faces, clips = d["character"], d.pop("_face"), d.pop("_faces"), d.pop("_clips")
            d["faces"] = [{"f": 0, "v": face}] + [{"f": max(0, f - a), "v": v} for f, v in faces if f < b]
            if clips:
                d["clips"] = [{"clip": c, "at": (at - a if at >= 0 else 0)} for c, at in clips]
            talk = speech(who, a, b)
            if talk and d.pop("mute", False) is False:
                d["talk"] = talk
            d.pop("mute", None)
            hidden_tag = d.pop("notag", False)
            actors.append(d)
            if s["tags"] and not hidden_tag:
                if who == "kyle":
                    if s["kyle"] == "card":
                        vfx.append(tag(k, "0", ZERO, sticker="9,000"))
                    elif s["kyle"] == "zero":
                        vfx.append(tag(k, "0", ZERO))
                elif who in NUMBER:
                    vfx.append(tag(k, NUMBER[who], ZERO if who == "brian" else "#ffd23c", size=1.5 if who == "brian" else 1.15))
        shot_ = {"id": f"s{i:02d}", "frames": n, "set": s["set"], "look": s["look"], "setParams": s["params"], "actors": actors,
                 "camera": {"fov": s["fov"], "keys": val(s["camera"])}, "vfx": vfx,
                 "shadow": s["shadow"] or {"focus": [0, 0, -3], "extent": 24}}
        if s["shake"]:
            shot_["camera"]["shake"] = [{"f0": f0 - a, "f1": f1 - a, "ampDeg": amp, "mode": "random", "decay": 0.1} for f0, f1, amp in s["shake"]]
        if s["over"]:
            shot_["lookOverrides"] = s["over"]
        out.append(shot_)
    return out


HEAD = 4.45          # camera height that puts a standing face a little above the middle of the frame

# =================================================================== 1. cafeteria: the tray
CAF, HL = "cafeteria", "HALL_DAY"


def room(*extra):
    return [A("lunchlady", -3.2, -11.3, 8, "neutralTalk"),
            A("s1", -8.4, -6.5, 12, "laugh", [("chairSit", -1)], notag=True), A("s2", 8.2, -6.5, -12, "surprised", [("chairSit", -1)], notag=True), *extra]


a0 = 0
shot(a0, CAF, HL, [A("brian", 0, 0, 8, "neutralTalk", [("startle", 16)], faces=[(8, "surprised"), (17, "shut"), (46, "deadpan")]),
                   A("kyle", 3.1, -0.9, -38, "cocky", [("holdTray", 0), ("throwTray", 7), ("pointUp", W(1, 0) + 6)], faces=[(W(1, 0), "laugh"), (W(1, 3), "cocky")]), *room()],
     lambda n: [K(0, (1.2, 3.9, -0.4), 15.5, -4, 5), K(16, (1.0, 4.0, -0.3), 13.2, -4, 5, "easeOutCubic"), K(n, (1.3, 4.1, -0.4), 14.2, 3, 5, "easeInOutSine")],
     [{"type": "trayFly", "at": 0, "dur": 9999, "from": [1.9, 3.2, 0.45], "to": [1.9, 3.2, 0.45], "arc": 0, "hideAt": 11},
      {"type": "trayFly", "at": 11, "dur": 5, "from": [1.9, 3.9, 0.4], "to": [0.2, 6.2, 0.4], "arc": 0.6, "hideAt": 16},
      {"type": "trayFly", "at": 16, "dur": 12, "from": [0.2, 6.2, 0.4], "to": [-2.2, 0.1, 2.0], "arc": 0.8},
      {"type": "spaghetti", "headOf": 0, "at": 16},
      {"type": "burst", "at": 16, "pos": [0, 5.9, 0.5], "colors": ["#f6cf5a", "#c8321e", "#f6cf5a"], "count": 60, "kind": "strip", "size": 0.13, "speed": 0.34},
      {"type": "popText", "at": 16, "pos": [0.8, 8.1, 0.5], "text": "SPLAT!", "color": "#ff8a3c", "size": 1.15, "dur": 26}],
     shake=[(16, 28, [1.4, 1.2])], note="tray hits brian")
sfx(9, "whoosh_air"); sfx(16, "splat"); sfx(18, "glass_clink", -4); sfx(28, "tray_drop", -2); sfx(W(1, 3), "crowd_laugh", -6)

# his face, the lunch on it, the zero
shot(S[2] - 4, CAF, HL, [A("brian", 0, 0, 4, "deadpan", faces=[(W(2, 2), "sad")]), *room(A("kyle", 6.5, -3, -40, "laugh", [("cheerLoop", -1)], notag=True))],
     lambda n: push(n, (0, HEAD + 0.25, 0), 9.6, -6, 3), [{"type": "spaghetti", "headOf": 0}], note="wearing lunch")
sfx(E[2] + 1, "sad_trombone_short", -6)

# everyone has a number
def crowd_row(f0):
    return [A("s3", -2.8, -3.2, 25, "bigHappy", [("wave", f0 + 30)]), A("s4", 2.9, -3.0, -28, "smug"), A("s5", -1.9, -7.0, 8, "laugh"), A("s6", 2.0, -7.4, -10, "neutralTalk")]


cr = S[3] - 4
shot(cr, CAF, HL, [A("brian", 0, 0.6, 0, "neutralTalk", faces=[(W(3, 7), "worried")]), *crowd_row(cr)],
     lambda n: [K(0, (0, 5.0, -3), 21, 9, 8), K(n, (0, 4.7, -2.4), 18.5, -5, 6, "easeInOutSine")],
     [{"type": "spaghetti", "headOf": 0}], tags=False, note="numbers everywhere")
# the numbers pop one after another on the word
pops = [(1, "740", W(3, 3)), (2, "96+4", W(3, 4)), (3, "1,300", W(3, 5)), (4, "480", W(3, 6)), (0, "0", W(3, 9))]
SHOTS[-1]["vfx"] += [tag(i, v, ZERO if v == "0" else "#ffd23c", at=max(0, f - cr), size=1.4 if i == 0 else 0.95, up={0: 2.75, 1: 2.5, 2: 2.5, 3: 4.3, 4: 4.3}[i]) for i, v, f in pops]
for i, v, f in pops:
    sfx(f, "pop_b" if i % 2 else "pop_c", -3)
sfx(pops[-1][2] + 4, "buzz_low", -6)

# kyle: nine thousand
shot(S[4] - 4, CAF, HL, [A("kyle", 0, 0, -10, "cocky", [("armsWide", W(4, 2))], faces=[(W(4, 2), "smug")], mute=True), A("s1", -8.4, -6.5, 12, "amazed", [("chairSit", -1)], notag=True)],
     lambda n: push(n, (0, HEAD + 0.55, 0), 10.8, 10, -3, 0.1), note="kyle 9000")
sfx(W(4, 2), "money", -4); sfx(W(4, 2), "bell_pop", -6)
# the lunch lady: forty
shot(W(4, 4) - 3, CAF, HL, [A("lunchlady", -3.0, -8.2, 0, "neutralTalk", [("wave", W(4, 6))], faces=[(W(4, 8), "bigHappy")])],
     lambda n: push(n, (-3.0, HEAD + 0.6, -8.2), 10.5, 6, 6, 0.08), note="lunch lady 40")
sfx(W(4, 7), "pop_soft_in")
# the bin: one
shot(W(4, 9) - 3, CAF, HL, [A("s6", 8.4, -6.0, -20, "neutralTalk", notag=True)],
     lambda n: push(n, (4.4, 3.2, -8), 10.5, -8, 12, 0.14),
     lambda n: [{"type": "auraTag", "pos": [4.4, 2.3, -7.9], "up": 2.6, "text": "1", "color": "#7ae0ff", "size": 1.5, "at": W(4, 13) - (W(4, 9) - 3)}], note="trash can 1")
sfx(W(4, 13), "bell_pop", -5)
# less than the trash can
shot(S[5] - 4, CAF, HL, [A("brian", 2.0, -6.4, -12, "deadpan", faces=[(W(5, 3), "sad")])],
     lambda n: push(n, (2.9, 4.6, -6.8), 12.6, 2, 5, 0.06),
     [{"type": "spaghetti", "headOf": 0}, {"type": "auraTag", "pos": [4.4, 2.3, -7.9], "up": 2.6, "text": "1", "color": "#7ae0ff", "size": 1.3}], note="less than the bin")
sfx(E[5] - 4, "sad_trombone", -4)
# say thank you, zero
shot(S[6] - 6, CAF, HL, [A("kyle", 1.3, 0.3, -22, "smug", [("presentPlate", W(6, 4))], faces=[(W(6, 4), "cocky"), (W(6, 9), "laugh")]),
                        A("brian", -2.1, -0.8, 40, "deadpan"), *room(A("josh", -6, -3, 30, "worried", notag=True))],
     lambda n: push(n, (-0.2, 4.4, -0.2), 13.4, -10, 4, 0.08), [{"type": "spaghetti", "headOf": 1}], note="say thank you")
sfx(E[6], "pop_soft", -4)

# =================================================================== 2. the first ding
c0, c1 = BEAT["cookie"]
# brian has one cookie left, the little kid has none
shot(c0, CAF, HL, [A("brian", 0.9, 0, -48, "neutralTalk", [("reachOut", c0 + 24)], faces=[(c0 + 20, "confident")]),
                   A("kid", -1.7, 0.7, 62, "crying", [("cryFists", c0 - 10), ("reachForward", c0 + 28)], faces=[(c0 + 26, "surprised"), (c0 + 36, "bigHappy")], scale=0.78),
                   A("josh", -5.6, -3.4, 30, "neutralTalk")],
     lambda n: push(n, (-0.5, 3.7, 0.3), 11.8, 8, 6, 0.1),
     [{"type": "snack", "kind": "cookie", "handOf": 0, "hands": "R", "hideAt": 34, "scale": 0.8},
      {"type": "snack", "kind": "cookie", "handOf": 1, "hands": "R", "at": 34, "scale": 0.8},
      {"type": "trayFly", "at": -40, "dur": 10, "from": [-1.0, 0.16, 2.6], "to": [-1.0, 0.16, 2.6], "arc": 0},
      {"type": "props", "items": [{"size": [0.9, 0.09, 0.16], "color": "#f6cf5a", "pos": [-2.3, 0.06, 2.4], "rotY": 30}, {"size": [0.7, 0.09, 0.14], "color": "#f6cf5a", "pos": [-2.0, 0.08, 3.0], "rotY": -50}, {"size": [0.6, 0.09, 0.14], "color": "#c8321e", "pos": [-0.1, 0.05, 3.1], "rotY": 70}, {"size": [0.34, 0.3, 0.34], "color": "#8a3a20", "pos": [-2.6, 0.16, 2.9], "rotY": 20}]},
      {"type": "popText", "at": 1, "pos": [-1.0, 7.0, 0.9], "text": "MY LUNCH!", "color": "#7ae0ff", "size": 0.62, "dur": 26},
      {"type": "popText", "at": 36, "pos": [-1.2, 7.0, 0.9], "text": "THANKS!", "color": "#ffffff", "size": 0.62, "dur": 24}], note="the last cookie")
sfx(c0, "transition", -3); sfx(c0 + 34, "pop_soft", 0); sfx(c0 + 38, "child_giggle", -6)
# DING
shot(c0 + 46, CAF, HL, [A("brian", 0, 0, 0, "neutralTalk", [("startle", c0 + 50)], faces=[(c0 + 50, "surprised")])],
     lambda n: [K(0, (0, 5.0, 0), 12.5, 0, 2), K(8, (0, 5.2, 0), 10.2, 0, 0, "easeOutCubic"), K(n, (0, 5.3, 0), 10.6, 4, -2)],
     [{"type": "ding", "headOf": 0, "at": 4, "up": 1.0, "radius": 4.5}, {"type": "popText", "headOf": 0, "at": 4, "offset": [0, 3.9, 0], "text": "DING!", "size": 1.5, "dur": 40}],
     note="ding")
sfx(c0 + 50, "ding", 1)
# the lamp pops
shot(c0 + 76, CAF, HL, [A("brian", 2.0, -0.6, 10, "surprised", [("lookUpHigh", -1), ("startle", c0 + 82)], notag=True), A("josh", -2.4, -0.4, 30, "surprised", [("lookUpHigh", -1), ("startle", c0 + 82)], notag=True)],
     lambda n: [K(0, (2.2, 7.4, -2.5), 17, -6, -6), K(n, (2.8, 8.2, -3.0), 14.5, -4, -10, "easeOutSine")],
     [{"type": "burst", "at": 6, "pos": [3.4, 10.3, -3.5], "colors": ["#fff6c0", "#ffd23c", "#dff6ff"], "count": 90, "size": 0.14, "speed": 0.3, "glow": 1.2},
      {"type": "popFlash", "at": 6, "pos": [3.4, 10.3, -3.5]},
      {"type": "popText", "at": 7, "pos": [0.6, 10.6, -2], "text": "POP!", "color": "#ffffff", "size": 1.4, "dur": 22}],
     params={"deadLamp": True}, shake=[(c0 + 82, c0 + 96, [1.0, 0.8])], note="lamp pops")
sfx(c0 + 82, "glass_pop", 1); sfx(c0 + 86, "sparks_fizz", -5)

shot(S[7] - 4, CAF, HL, [A("josh", 0, 0, -12, "suspicious", [("lookUpHigh", -1)], faces=[(W(7, 1), "worried")])],
     lambda n: push(n, (0, HEAD + 0.4, 0), 9.6, -14, -2, 0.08), [{"type": "burst", "at": -20, "pos": [-2.5, 9, -2], "colors": ["#fff6c0", "#dff6ff"], "count": 30, "size": 0.09, "speed": 0.12, "glow": 1.2}],
     params={"deadLamp": True}, note="third light")
shot(S[8] - 4, CAF, HL, [A("brian", 0, 0, 6, "sad", [("shrugOut", S[8] + 2)])],
     lambda n: push(n, (0, HEAD + 0.35, 0), 10.0, 8, 3), params={"deadLamp": True}, note="zeros are unlucky")

# =================================================================== 3. the yard: the pigeon
YD, BD = "schoolyard", "BACKYARD_DAY"
w0, w1 = BEAT["walk"]
bonk = w0 + 30
def walkers_(a, b, z0, z1, bf="neutralTalk", jf="bigHappy", clips_b=(), clips_j=()):
    return [A("brian", -1.3, z0, None, bf, [("walk", a), *clips_b], path=[{"f": 0, "pos": [-1.3, z0]}, {"f": b - a, "pos": [-1.3, z1]}]),
            A("josh", 1.5, z0 - 0.5, None, jf, [("walk", a), *clips_j], path=[{"f": 0, "pos": [1.5, z0 - 0.5]}, {"f": b - a, "pos": [1.5, z1 - 0.5]}])]


shot(w0, YD, BD, [A("brian", -1.3, -1.5, None, "neutralTalk", [("walk", w0), ("startle", bonk)], faces=[(bonk, "surprised"), (bonk + 10, "shut")], path=[{"f": 0, "pos": [-1.3, -9]}, {"f": 30, "pos": [-1.3, -1.8]}]),
                  A("josh", 1.5, -2, None, "bigHappy", [("walk", w0)], faces=[(bonk, "surprised")], path=[{"f": 0, "pos": [1.5, -9.5]}, {"f": 30, "pos": [1.5, -2.3]}])],
     lambda n: [K(0, (0, 4.6, -7), 17, 0, 5), K(30, (0, 4.6, -1.2), 14.5, -6, 3, "linear"), K(n, (-0.4, 4.6, -1), 13.6, -8, 3)],
     [{"type": "pigeon", "bonkAt": bonk - w0, "keys": [{"f": 4, "pos": [-8, 9.4, 1.5]}, {"f": bonk - w0, "pos": [-1.5, 7.3, -1.4]}, {"f": bonk - w0 + 16, "pos": [-3.4, 0.6, 0.5]}]},
      {"type": "burst", "at": bonk - w0, "pos": [-1.4, 7.4, -1.3], "colors": ["#c2cadc", "#ffffff", "#8a94aa"], "count": 34, "kind": "flat", "size": 0.26, "speed": 0.2, "gravity": 0.004},
      {"type": "popText", "at": bonk - w0, "pos": [0.9, 8.6, -1], "text": "BONK!", "color": "#ffffff", "size": 1.35, "dur": 24}],
     shake=[(bonk, bonk + 8, [0.8, 0.6])], note="pigeon bonk")
sfx(w0, "transition", -2); sfx(w0 + 4, "wings", -3); sfx(bonk, "bonk", 1); sfx(bonk + 4, "coo", -4); sfx(bonk + 16, "thud", -6)

shot(S[9] - 4, YD, BD, [A("brian", -1.4, 0, 30, "shut", [("lookDownSlow", -1)]), A("josh", 1.5, -0.1, -35, "surprised", [("pointUp", W(9, 3))], faces=[(W(9, 4), "worried")])],
     lambda n: push(n, (0.1, 4.6, 0), 13.0, 8, 3), [{"type": "pigeon", "scale": 0.95, "keys": [{"f": 0, "pos": [0.1, 0.55, 2.0]}, {"f": 2, "pos": [0.1, 0.55, 2.0]}]}], note="bird hit your zero")
shot(S[10] - 4, YD, BD, [A("brian", 0, 0, -6, "deadpan", faces=[(W(10, 1), "sad")])], lambda n: push(n, (0, HEAD + 0.35, 0), 9.6, -10, 2, 0.08),
     [{"type": "pigeon", "scale": 0.8, "keys": [{"f": 0, "pos": [1.9, 5.4, -0.2]}, {"f": n, "pos": [1.9, 5.45, -0.2]}]}], note="birds hate me")
sfx(S[10] + 20, "coo", -6)

# the phone rings
r0, r1 = BEAT["ring"]
shot(r0, YD, BD, [A("brian", 0, 0, 10, "surprised", [("holdUp", -1)], prop="phone")],
     lambda n: push(n, (0, HEAD + 0.1, 0), 10.2, 14, 4, 0.05), [{"type": "popText", "headOf": 0, "at": 2, "offset": [1.5, 1.0, 0.6], "text": "RING!", "color": "#7ae0ff", "size": 0.8, "dur": 22}], note="ring")
sfx(r0 + 2, "phone_ring", -2)
shot(S[11] - 4, "livingRoom", "CURTAIN_ROOM_DAY", [A("nana", 0, 0, 10, "worried", [("holdUp", -1)], prop="phone", faces=[(W(11, 4), "angryTalk"), (W(11, 8), "worried")])],
     lambda n: push(n, (0, HEAD + 0.2, 0), 10.6, -12, 3, 0.12), tags=False, note="nana: do NOT")
sfx(S[11] - 4, "whoosh_quick"); sfx(W(11, 7), "sting", -6)
shot(S[12] - 3, YD, BD, [A("brian", 0, 0, 10, "surprised", [("holdUp", -1)], prop="phone")],
     lambda n: push(n, (0, HEAD + 0.2, 0), 9.4, 14, 3, 0.05), note="what scanner")

# =================================================================== 4. Aura Day
GY, GD = "auraGym", "GYM_DAY"
SC = (0.0, 0.0, -7.0)


def scanner(states, **kw):
    return {"type": "scanner", "pos": list(SC), "states": states, **kw}


def bleachers():
    return [A("s1", -10.5, -7, 55, "amazed", notag=True), A("s2", -10.8, -3.5, 65, "neutralTalk", notag=True), A("s5", 10.6, -6.5, -55, "bigHappy", [("cheerLoop", -1)], notag=True), A("s6", 10.8, -3.2, -65, "smug", notag=True)]


g0 = S[13] - 22
shot(g0, GY, GD, [A("principal", -4.6, -3.4, 22, "angryTalk"), *bleachers()],
     lambda n: [K(0, (0, 6.6, -7), 30, 0, 9), K(22, (-1.6, 5.8, -6), 23, -6, 7, "easeOutSine"), K(n, (-2.6, 5.4, -5), 19, -10, 6, "easeInOutSine")],
     [scanner([[0, "AURA DAY", "#60f0ff"]])], note="aura day wide")
sfx(g0, "transition"); sfx(g0 + 6, "crowd_cheer_soft", -10); sfx(g0 + 10, "fanfare", -7)
shot(W(13, 4) - 3, GY, GD, [A("principal", -1.0, -0.6, 8, "angryTalk", [("pointUp", W(13, 7))], faces=[(W(13, 7), "grittedAngry")])],
     lambda n: push(n, (-1.0, HEAD + 0.55, -0.6), 10.4, -8, -4, 0.14),
     [scanner([[0, "UNDER 100 = OUT", "#ff6050"]]), {"type": "popText", "at": 0, "pos": [-1.0, 1.7, 2.0], "text": "", "dur": 1}], note="expelled")
sfx(W(13, 8), "stamp", 0); sfx(W(13, 8) + 2, "sting", -5)
shot(S[14] - 4, GY, GD, [A("brian", 0, 0, 16, "uhOh", faces=[(W(14, 2), "fright")])],
     lambda n: push(n, (0, HEAD + 0.3, 0), 9.6, 16, 2, 0.1), [scanner([[0, "AURA SCAN", "#60f0ff"]])], note="that scanner")
sfx(S[14] - 10, "gulp", -3)

# kyle shows off
k0 = S[15] - 8
count_to = W(15, 6)
shot(k0, GY, GD, [A("kyle", 0, -6.6, 6, "cocky", [("armsWide", W(15, 4))], faces=[(W(15, 3), "smug"), (count_to, "laugh")], y=0.3), *bleachers()],
     lambda n: [K(0, (0, 5.4, -7), 20, 8, 5), K(count_to - k0, (0, 6.8, -7), 21.5, 0, 3, "easeInOutSine"), K(n, (0, 6.6, -7), 20.0, -4, 3, "easeOutSine")],
     [scanner([[0, "AURA SCAN", "#60f0ff"]], count=[0, 9001, W(15, 3) - k0, count_to - k0], scan=[4, count_to - k0]),
      {"type": "burst", "at": count_to - k0 + 2, "pos": [0, 12.5, -5], "colors": ["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0"], "count": 130, "kind": "flat", "size": 0.3, "speed": 0.42, "gravity": 0.008}],
     kyle="none", note="kyle counts 9001")
sfx(k0, "scan_hum", -8); sfx(W(15, 3), "count_up", -10); sfx(E[15] - 2, "ding", -4); sfx(E[15], "crowd_cheer", -7)
shot(S[16] - 4, GY, GD, [A("kyle", 0.4, 0, -14, "smug", [("presentPlate", W(16, 3))], faces=[(W(16, 3), "laugh"), (E[16] - 4, "cocky")])],
     lambda n: push(n, (0.4, HEAD + 0.55, 0), 10.6, -14, -3, 0.09), [scanner([[0, "9,001", "#ffd23c"]])], note="your turn zero")
shot(S[17] - 4, GY, GD, [A("brian", 0, 0, 8, "nervous", [("shrugOut", S[17] + 4)])], lambda n: push(n, (0, HEAD + 0.35, 0), 9.8, 8, 3),
     [scanner([[0, "NEXT", "#60f0ff"]])], note="nana said no")
shot(S[18] - 4, GY, GD, [A("principal", -0.6, -0.4, 12, "grittedAngry", [("pointUp", W(18, 7))], faces=[(W(18, 3), "angryTalk"), (W(18, 7), "grittedAngry")])],
     lambda n: push(n, (-0.6, HEAD + 0.55, -0.4), 10.2, 10, -5, 0.1), [scanner([[0, "NEXT", "#60f0ff"]])], note="step on")
sfx(W(18, 7), "stamp", -3)

# brian steps on
p0, p1 = BEAT["stepon"]
shot(p0, GY, GD, [A("brian", 0, -6.6, None, "nervous", [("walk", p0)], path=[{"f": 0, "pos": [-3.2, 0.5], "y": 0}, {"f": 20, "pos": [-0.6, -4.6], "y": 0}, {"f": 26, "pos": [0, -6.6], "y": 0.3}]),
                  A("principal", -5.2, -4.6, 35, "suspicious"), *bleachers()],
     lambda n: [K(0, (-1.0, 5.0, -3), 17, 14, 7), K(n, (0, 6.0, -6), 19, 6, 4, "easeInOutSine")],
     [scanner([[0, "NEXT", "#60f0ff"]])], note="walk to the scanner")
shot(p0 + 26, GY, GD, [A("brian", 0, -6.6, 0, "uhOh", faces=[(p0 + 36, "fright"), (p0 + 44, "shut"), (p0 + 54, "uhOh")], y=0.3)],
     lambda n: [K(0, (0, 4.7, -6.8), 17.5, 0, 1), K(n, (0, 4.8, -6.8), 14.8, 0, 0, "easeOutSine")],
     [scanner([[0, "NEXT", "#60f0ff"], [2, "SCANNING...", "#7ae0ff"], [20, "0", "#ff6050"]], scan=[2, 20])], note="scanning")
sfx(p0 + 2, "steps", -4); sfx(p0 + 28, "scan_hum", -4); sfx(p0 + 46, "buzz_low", -2); sfx(p0 + 50, "crowd_laugh", -8)
shot(S[19] - 4, GY, GD, [A("principal", -2.7, -2.6, 16, "smug", [("presentPlate", W(19, 3))], faces=[(W(19, 3), "angryTalk")]),
                         A("brian", 0, -6.6, 0, "sad", [("lookDownSlow", -1)], y=0.3)],
     lambda n: push(n, (-0.8, 6.2, -4.6), 17.0, -6, 3, 0.09),
     [scanner([[0, "0", "#ff6050"], [E[19] - S[19] + 6, "ERROR", "#ff6050"]]),
      {"type": "popText", "at": E[19] - S[19] + 12, "pos": [-0.9, 2.7, -1.5], "text": "EXPELLED", "color": "#ff5148", "size": 1.1, "dur": 80, "tilt": 0.14, "rise": 0}],
     note="zero as expected")
sfx(E[19] + 2, "error", -4); sfx(E[19] + 16, "stamp", 1)

# =================================================================== 5. the hallway
HW = "hallway"
h0 = S[20] - 20
BANANA = [2.0, 0.02, -1.0]
BOXDOWN = {"type": "snack", "kind": "box", "pos": [-3.1, 0.6, -1.6], "offset": [0, 0, 0]}
# Kyle's cardboard at a fixed height, so it stays above Brian's head while Kyle is on the floor
CARD = {"type": "auraTag", "headOf": 1, "sticker": "9,000", "text": "0", "color": ZERO, "y": 6.75}
shot(h0, HW, HL, [A("brian", 0, -5, None, "sad", [("walk", h0)], faces=[(W(20, 2), "deadpan")], path=[{"f": 0, "pos": [-0.3, -9]}, {"f": E[20] - h0, "pos": [-0.3, -1.2]}]),
                  A("kyle", 3.6, -11, -12, "cocky", [("pointUp", h0 + 24)], faces=[(h0 + 24, "laugh")], notag=True)],
     lambda n: [K(0, (0.3, 4.0, -8.4), 12.5, -8, 8), K(n, (0.2, 3.9, -1.4), 11.8, -5, 10, "linear")],
     [{"type": "snack", "kind": "box", "handOf": 0, "hands": "both", "offset": [0, -0.1, 0.55]}, {"type": "banana", "pos": BANANA}], note="kept walking")
sfx(h0, "transition"); sfx(h0 + 1, "sad_tune", -10); sfx(h0 + 6, "steps_slow", -6)

# Kyle runs in to laugh at him, steps on the peel and lands on the floor
t0, t1 = BEAT["trip"]
slip = t0 + 20
shot(t0, HW, HL, [A("brian", -2.4, -0.8, 62, "surprised", [("startle", slip + 2)], faces=[(t0, "deadpan"), (slip, "surprised"), (slip + 34, "worried")]),
                  A("kyle", 1.8, -1.0, None, "laugh", [("runLeaning", t0), ("slipFall", slip), ("sitFloor", slip + 24)], faces=[(slip, "terror"), (slip + 15, "shut"), (slip + 36, "embarrassed")],
                    path=[{"f": 0, "pos": [6.6, -3.6]}, {"f": 20, "pos": [2.2, -1.0]}, {"f": 28, "pos": [1.8, -0.8]}])],
     lambda n: [K(0, (0.3, 3.5, -1.6), 17.5, -6, 11), K(20, (-0.1, 3.0, -0.9), 14.8, -5, 13, "easeInOutSine"), K(n, (-0.4, 2.8, -0.8), 14.0, -3, 13, "easeOutSine")],
     [{"type": "snack", "kind": "box", "handOf": 0, "hands": "both", "offset": [0, -0.1, 0.55]},
      {"type": "banana", "pos": BANANA, "slipAt": 20, "vx": -0.05, "vz": 0.42},
      {"type": "popText", "at": 2, "pos": [1.9, 6.6, -2], "text": "HA HA!", "color": "#ffd23c", "size": 0.9, "dur": 18},
      {"type": "popText", "at": 20, "pos": [-0.2, 5.5, 0.6], "text": "SLIP!", "color": "#7ae0ff", "size": 1.2, "dur": 13},
      {"type": "popText", "at": 34, "pos": [1.4, 5.2, -0.3], "text": "BAM!", "color": "#ffffff", "size": 1.4, "dur": 24},
      {"type": "burst", "at": 34, "pos": [1.6, 0.4, -0.4], "colors": ["#ffffff", "#f2f2e6", "#d9c9a0"], "count": 40, "size": 0.2, "speed": 0.22, "gravity": 0.006}, CARD],
     kyle="none", shake=[(slip + 14, slip + 26, [1.4, 1.2])], note="kyle slips")
sfx(t0 + 1, "steps", -4); sfx(t0 + 4, "crowd_laugh", -12); sfx(slip, "whoosh_quick", 0); sfx(slip + 1, "whistle_fall", -6); sfx(slip + 14, "thud", 3); sfx(slip + 16, "bonk", -5)

# he puts the box down, offers his hand, Kyle takes it and is pulled up: one shot, so it reads as one action
p0 = BEAT["pull"][0]
BR, KY = (-1.55, -0.7), (1.5, -0.5)
shot(S[21] - 4, HW, HL, [A("brian", *BR, 66, "worried", [("helpDown", W(21, 2) - 6), ("pullUp", p0 + 8)], faces=[(W(21, 2), "confident"), (p0 + 10, "bigHappy")]),
                         A("kyle", *KY, -66, "embarrassed", [("sitFloor", S[21] - 16), ("sitReach", p0 - 6), ("getUp", p0 + 8)], faces=[(W(21, 3), "surprised"), (p0 + 8, "amazed")])],
     lambda n: [K(0, (0.0, 2.9, -0.3), 15.0, -3, 9), K(p0 - (S[21] - 4), (0.1, 3.0, -0.3), 13.2, 0, 8, "easeInOutSine"), K(n, (0.1, 3.6, -0.3), 13.6, 0, 6, "easeInOutSine")],
     [BOXDOWN, CARD], kyle="none", note="take my hand")
sfx(p0 + 3, "pop_soft", 0); sfx(p0 + 9, "whoosh_short", -4)

d0, d1 = BEAT["diiing"]
fall = d0 + 30
shot(d0, HW, HL, [A("brian", *BR, 56, "bigHappy", [("handRight", d0 - 12), ("startle", d0 + 4)], faces=[(d0 + 4, "surprised")]),
                  A("kyle", *KY, -46, "amazed", [("handLeft", d0 - 12), ("armsDown", d0 + 8)], faces=[(d0 + 4, "surprised"), (fall, "terror")])],
     lambda n: [K(0, (-0.3, 4.4, -0.5), 13.5, 0, 8), K(16, (-0.2, 4.6, -0.5), 14.5, 0, 6, "easeOutCubic"), K(30, (1.0, 4.2, -0.8), 11.4, -8, 6, "easeInOutSine"), K(n, (1.25, 4.1, -0.8), 10.4, -10, 6)],
     [BOXDOWN, {"type": "ding", "headOf": 0, "at": 4, "up": 1.0, "radius": 6.5, "stars": 26},
      {"type": "popText", "at": 4, "pos": [0.1, 8.7, -0.6], "text": "DIIIING!", "size": 1.1, "dur": 24, "grow": True},
      {"type": "auraTag", "headOf": 1, "sticker": "9,000", "fallAt": fall - d0, "text": "0", "color": ZERO, "size": 1.6}],
     kyle="none", shake=[(d0 + 4, d0 + 16, [0.9, 0.7])], note="diiing, cardboard falls")
sfx(d0 + 4, "ding_big", 2); sfx(fall - 2, "cardboard", 2); sfx(fall + 4, "record_scratch", -3); sfx(fall + 12, "crowd_gasp", -5)
shot(S[22] - 4, HW, HL, [A("josh", 0, 0, -14, "suspicious", [("pointUp", W(22, 2))], faces=[(W(22, 3), "worried")])],
     lambda n: push(n, (0, HEAD + 0.3, 0), 9.8, -16, 2, 0.09), note="why cardboard")
shot(S[23] - 4, HW, HL, [A("kyle", 0.2, -0.4, 6, "terror", [("coverHead", W(23, 1))], faces=[(W(23, 2), "crying")])],
     lambda n: push(n, (0.2, HEAD + 0.35, -0.4), 9.6, 12, -3, 0.12), kyle="zero", shake=[(S[23], S[23] + 14, [0.5, 0.5])], note="don't look at me")
m0 = S[24] - 8
shot(m0, GY, GD, [A("principal", -2.2, -3.2, 34, "surprised", [("startle", m0 + 4), ("shrugOut", W(24, 3))], faces=[(W(24, 3), "scream")])],
     lambda n: push(n, (-1.2, 6.3, -5.0), 16.5, -14, 1, 0.1),
     [scanner([[0, "ERROR", "#ff6050"]], count=[0, 999999999, 0, 140], countColor="#60ffb0"),
      {"type": "burst", "at": 30, "pos": [3.4, 9, -6], "colors": ["#fff6c0", "#ff9a3c"], "count": 40, "size": 0.12, "speed": 0.22, "glow": 1.4}],
     shake=[(m0, E[24], [0.35, 0.3])], note="still counting")
sfx(m0, "count_up", -5); sfx(m0 + 4, "alarm", -9); sfx(W(24, 3), "sting", -4)
shot(S[25] - 4, HW, HL, [A("josh", 1.2, 0.4, -35, "fright", [("lookUpHigh", -1)]), A("brian", -1.6, -1.0, 30, "uhOh", [("frozen", -1)], faces=[(W(25, 3), "nervous")])],
     lambda n: push(n, (-0.1, 4.8, -0.2), 12.6, 6, -2, 0.12), shake=[(S[25], E[25], [0.3, 0.3])], note="don't move")
sfx(S[25] - 4, "riser_fear", -8); sfx(S[25], "rumble", -5)

# =================================================================== 6. the turn: the roof opens
DUSK = {"sky": {"top": "#1c3f8c", "horizon": "#ffb45a", "gradientHeight": 0.42, "haze": "#ffcf8a", "hazeHeight": 0.05, "cloudLight": "#ffe0b0", "cloudDark": "#d8786a", "cloudCover": 0.34, "cloudScale": 1.2, "cloudSeed": 6},
        "fog": {"color": "#f2b680", "density": 0.0006},
        "lights": {"hemi": {"sky": "#e4eeff", "ground": "#c09070", "intensity": 1.6}, "key": {"color": "#ffe2b4", "intensity": 2.1, "from": [0.35, 0.6, 0.65], "shadow": True}}}
o0, o1 = BEAT["roof"]
# the camera that looks up past brian at the chain of zeros
LOOKUP = dict(pos=(0.0, 2.0, 12.0))


def chain(d, elev, side=0.0):
    e = math.radians(elev)
    return [round(side, 2), round(2 + d * math.sin(e), 2), round(12 - d * math.cos(e), 2)]


ZEROS = [(26, 21.5, -0.3), (34, 26.5, 0.9), (43, 31.0, -1.1), (53, 35.2, 1.2), (64, 39.0, -1.2), (76, 42.4, 1.0)]
ONE = dict(pos=chain(92, 46.4, -2.0), size=10.5)


def zeros_fx(appear, one_at):
    items = [{"pos": chain(d, e, x), "size": round(d * (0.115 - 0.007 * i), 2), "at": appear[i]} for i, (d, e, x) in enumerate(ZEROS)]
    return {"type": "skyZeros", "items": items, "one": {**ONE, "at": one_at}}


roof = lambda at: {"type": "roofOpen", "at": at, "y": 16.5, "dur": 34}
shot(o0, GY, "FLIGHT_DAY", [A("brian", 0, 0, 0, "surprised", [("lookUpHigh", o0 + 14)]), A("josh", -4.2, -2.5, 20, "amazed", [("lookUpHigh", -1)], notag=True), A("kyle", 4.3, -2.8, -20, "surprised", [("lookUpHigh", -1)]),
                            A("principal", -6.5, -6, 25, "surprised", [("lookUpHigh", -1)], notag=True)],
     lambda n: [K(0, (0, 4.8, -1), 17, 0, 9), K(18, (0, 7.5, -3), 19, 0, -6, "easeInOutSine"), K(n, (0, 9.2, -6), 21, 0, -17, "easeInOutSine")],
     [roof(8)], params={"open": True, "party": True}, over=DUSK, kyle="zero", shake=[(o0, o0 + 48, [0.6, 0.6])], note="the roof opens")
sfx(o0, "rumble", 0); sfx(o0 + 8, "stone_scrape", -2); sfx(o0 + 26, "choir", -8)
z0 = o0 + 44
appear = [4, 14, 24, 34, 44, 54]
shot(z0, GY, "FLIGHT_DAY", [A("brian", 0, 0, 180, "surprised", [("lookUpHigh", -1)])],
     lambda n: [K(0, (0, 13.0, -12), 26.2, 0, -25), K(56, (0, 17.0, -14.8), 30.4, 0, -29.5, "easeOutSine"), K(n, (0, 17.4, -15.2), 30.4, 0, -30)],
     [zeros_fx(appear, 999), {"type": "burst", "at": 0, "rain": True, "pos": [0, 4, -8], "area": [22, 26, 14], "count": 80, "kind": "flat", "size": 0.18, "colors": ["#ffd23c", "#fff2a8"], "glow": 1.0, "floor": -20}],
     params={"open": True, "party": True}, over=DUSK, note="zeros appear")
for i, f in enumerate(appear):
    sfx(z0 + f, f"chime{i}", -2)
# never a zero
shot(S[26] - 2, GY, "FLIGHT_DAY", [A("brian", 0, 0, 6, "amazed", [("lookUpHigh", -1)], faces=[(W(26, 2), "surprised"), (W(26, 4), "confident")])],
     lambda n: push(n, (0, 5.1, 0), 10.4, 10, -10, 0.1),
     [zeros_fx([-30] * 6, 999), {"type": "ding", "headOf": 0, "at": W(26, 4) - S[26], "up": 2.6, "radius": 2.2, "stars": 10}],
     params={"open": True, "party": True}, over=DUSK, note="never a zero")
sfx(S[26], "choir", -9)
s27 = S[27] - 4
shot(s27, GY, "FLIGHT_DAY", [A("brian", 0, 0, 180, "amazed", [("lookUpHigh", -1), ("armsWide", W(27, 3))])],
     lambda n: [K(0, (0, 15.0, -13), 27.4, 0, -28.4), K(W(27, 3) - s27, (0, 20.0, -16), 34.0, 0, -32.0, "easeInOutSine"), K(n, (0, 21.2, -17.2), 34.0, 0, -33.5, "easeOutSine")],
     [zeros_fx([-30] * 6, W(27, 3) - s27), {"type": "burst", "at": W(27, 3) - s27, "pos": [-1.5, 58, -50], "colors": ["#ffd23c", "#ffffff"], "count": 22, "size": 0.5, "speed": 1.5, "glow": 1.4, "gravity": 0.004, "floor": -50}],
     params={"open": True, "party": True}, over=DUSK, shake=[(W(27, 3), W(27, 3) + 16, [0.6, 0.5])], note="the LAST zero")
sfx(W(27, 3), "boom_holy", 0); sfx(W(27, 3) + 4, "choir_big", -4)
aw0, aw1 = BEAT["awe"]
shot(aw0, GY, "FLIGHT_DAY", [A("josh", -2.0, 0, 16, "amazed", [("lookUpHigh", -1)]), A("kyle", 1.9, -0.3, -16, "surprised", [("lookUpHigh", -1)], faces=[(aw0 + 14, "bigHappy")])],
     lambda n: push(n, (0, 5.2, 0), 13.0, 0, -8, 0.1), params={"open": True, "party": True}, over=DUSK, kyle="zero", note="awe")

# =================================================================== 7. suddenly everyone is a friend
OPEN = dict(params={"open": True, "party": True}, over=DUSK)
ZSKY = lambda: zeros_fx([-30] * 6, -30)
shot(S[28] - 4, GY, "FLIGHT_DAY", [A("kyle", 0.7, 0.2, -18, "bigHappy", [("armsWide", S[28]), ("cheerLoop", W(28, 3))], faces=[(W(28, 4), "amazed"), (W(28, 6), "bigHappy")]),
                                   A("brian", -2.0, -0.8, 40, "deadpan")],
     lambda n: push(n, (-0.2, 4.6, -0.1), 12.6, -8, -4, 0.12), [ZSKY()], kyle="zero", note="best friend", **OPEN)
sfx(S[28] - 4, "pop_c"); sfx(S[28], "cheesy_sting", -7)
shot(S[29] - 4, GY, "FLIGHT_DAY", [A("brian", 0, 0, 8, "deadpan", faces=[(W(29, 2), "suspicious")])], lambda n: push(n, (0, HEAD + 0.35, 0), 9.6, 12, -2, 0.07),
     [ZSKY(), {"type": "spaghetti", "headOf": 0, "at": 999}], note="you threw spaghetti", **OPEN)
shot(S[30] - 4, GY, "FLIGHT_DAY", [A("kyle", 0, 0, -10, "wink", [("presentPlate", -1)])], lambda n: push(n, (0, HEAD + 0.55, 0), 9.8, -12, -3, 0.12),
     [ZSKY(), {"type": "trayFly", "at": -30, "dur": 10, "from": [1.1, 3.0, 1.2], "to": [1.1, 3.0, 1.2], "arc": 0}], kyle="zero", note="special spaghetti", **OPEN)
sfx(W(30, 1), "pop_soft", -2); sfx(E[30] - 6, "bell_pop", -7)
shot(S[31] - 6, GY, "FLIGHT_DAY", [A("principal", 0.5, -0.4, 4, "worried", [("shrugOut", S[31]), ("presentPlate", W(31, 4))], faces=[(W(31, 4), "bigHappy")]),
                                   A("brian", -3.0, -2.0, 36, "surprised")],
     lambda n: push(n, (-0.8, 5.0, -0.8), 14.0, 8, -3, 0.1), [ZSKY()], note="you're the principal", **OPEN)
sfx(W(31, 8), "fanfare", -5)
py0, py1 = BEAT["party"]
shot(py0, GY, "FLIGHT_DAY", [A("brian", 0, 0, 0, "surprised", [("startle", py0 + 4)], faces=[(py0 + 14, "embarrassed")]),
                             A("kyle", 2.35, -0.8, -20, "bigHappy", [("cheerLoop", -1)]), A("principal", -2.4, -1.0, 20, "bigHappy", [("cheerLoop", -1)]),
                             A("josh", -4.6, -3.5, 25, "laugh", [("cheerLoop", -1)], notag=True), A("s5", 4.8, -3.8, -30, "amazed", [("cheerLoop", -1)], notag=True)],
     lambda n: [K(0, (0, 4.6, -1), 17.5, 0, 3), K(n, (0, 5.0, -1), 15.5, 0, 1, "easeOutSine")],
     [ZSKY(), {"type": "burst", "at": 2, "rain": True, "pos": [0, 2, 0], "area": [13, 11, 8], "count": 170, "kind": "flat", "size": 0.28, "colors": ["#ffd23c", "#e2574c", "#48b06a", "#3f9fe0", "#ff8ac0"]},
      {"type": "popText", "at": 4, "pos": [0, 9.2, 0], "text": "PRINCIPAL BRIAN!", "color": "#ffd23c", "size": 0.95, "dur": 32}],
     kyle="zero", note="party", **OPEN)
sfx(py0 + 2, "crowd_cheer", -4)

# =================================================================== 8. nana
shot(S[32] - 6, GY, "FLIGHT_DAY", [A("nana", 0, 0, 6, "angryTalk", [("presentPlate", W(32, 3))], faces=[(W(32, 6), "grittedAngry")])],
     lambda n: push(n, (0, HEAD + 0.3, 0), 10.2, 8, -2, 0.1), [ZSKY()], tags=False, note="I told you", **OPEN)
sfx(S[32] - 6, "stamp", -5); sfx(S[32] - 6, "whoosh_air", -3)
shot(S[33] - 4, GY, "FLIGHT_DAY", [A("brian", -1.6, 0.2, 48, "surprised", [("lookAtHand", W(33, 4))], faces=[(W(33, 2), "suspicious")]), A("nana", 1.7, 0.0, -45, "neutralTalk")],
     lambda n: push(n, (0, 4.8, 0), 14.2, 0, 0, 0.09), [ZSKY()], note="where's YOUR number", **OPEN)
shot(S[34] - 4, GY, "FLIGHT_DAY", [A("nana", 0, 0, -8, "smug", faces=[(W(34, 2), "wink")])], lambda n: push(n, (0, HEAD + 0.3, 0), 9.4, -12, -2, 0.14),
     [ZSKY()], tags=False, note="look down", **OPEN)
sfx(W(34, 1), "sparkle", -6)
q0, q1 = BEAT["zoom"]
SPACE_OVER = {"fog": {"color": "#050a20", "density": 0.00001}, "lights": {"hemi": {"sky": "#e0ecff", "ground": "#405080", "intensity": 1.3}, "key": {"color": "#fff2da", "intensity": 2.0, "from": [-0.5, 0.5, 0.7], "shadow": False}}}
# down on the school, then out, out, out
shot(q0, "schoolyard", "BACKYARD_DAY", [A("brian", 0, 0, 0, "surprised", [("lookDownSlow", -1)]), A("nana", 2.4, -0.4, -20, "smug")],
     lambda n: [K(0, (0.8, 4.2, 0), 13, 0, 20), K(n, (0.8, 2.0, -2), 62, 0, 66, "easeInCubic")], tags=False, shadow={"focus": [0, 0, -4], "extent": 40}, note="zoom out 1")
sfx(q0, "riser_burst", -5); sfx(q0 + 4, "whoosh_air", -2)
q_mid = q0 + 28
shot(q_mid, "space", "UFO_NIGHT", [], lambda n: [K(0, (0, 17, 0), 46, 0, 20), K(S[35] - q_mid, (0, 3, 0), 118, 0, 9, "easeOutCubic"), K(n, (0, 1, 0), 128, 4, 7, "easeOutSine")],
     over=SPACE_OVER, shadow={"focus": [0, 20, 0], "extent": 30}, tags=False, fov=44, note="the planet in a zero")
sfx(q_mid, "boom_holy", -3); sfx(q_mid + 6, "choir_big", -7)
shot(S[36] - 6, "schoolyard", "BACKYARD_DAY", [A("nana", 0, 0, 4, "neutralTalk", [("presentPlate", W(36, 4))], faces=[(W(36, 4), "happyArcs")])],
     lambda n: push(n, (0, HEAD + 0.3, 0), 10.0, -10, 3, 0.1), tags=False, note="eat your lunch")
sfx(W(36, 4), "pop_soft", -3)

# =================================================================== 9. the next day
nd0, nd1 = BEAT["nextday"]


def lunch(brian_face="neutralTalk", kyle_face="sad", bc=(), kc=(), bfaces=(), kfaces=()):
    return [A("brian", -1.55, -1.0, 24, brian_face, bc, faces=bfaces), A("kyle", 1.65, -1.0, -24, kyle_face, kc, faces=kfaces)]


MID = dict(params={"midTable": True, "deadLamp": False}, kyle="zero")
shot(nd0, CAF, HL, [*lunch("confident", "sad", kc=[("lookDownSlow", -1)], bc=[("reachOut", nd0 + 26)]), A("josh", -5.6, -4.4, 30, "bigHappy", [("chairSit", -1)], notag=True), A("s2", 8.2, -6.5, -12, "laugh", [("chairSit", -1)], notag=True)],
     lambda n: [K(0, (0, 4.6, -2.5), 20, 16, 12), K(n, (0, 4.1, -0.6), 13.6, 0, 9, "easeInOutSine")],
     [{"type": "popText", "at": 0, "pos": [0, 8.4, -1], "text": "THE NEXT DAY", "color": "#ffd23c", "size": 0.9, "dur": 36, "rise": 0},
      {"type": "snack", "kind": "sandwich", "handOf": 0, "hands": "R", "scale": 0.95}], note="next day", **MID)
sfx(nd0, "transition"); sfx(nd0 + 6, "clock_tick", -10); sfx(nd0 + 28, "whoosh_short", -4)
shot(S[37] - 4, CAF, HL, lunch("confident", "suspicious", bc=[("reachOut", -1)], kfaces=[(W(37, 2), "worried")]),
     lambda n: push(n, (0, 4.3, -0.8), 11.8, -5, 8, 0.07), [{"type": "snack", "kind": "sandwich", "handOf": 0, "hands": "R"}], note="what are you doing", **MID)
shot(S[38] - 4, CAF, HL, [A("brian", -1.55, -1.0, 12, "happyArcs", [("reachOut", -1)])], lambda n: push(n, (-1.4, HEAD + 0.1, -1.0), 9.4, 12, 6, 0.08),
     [{"type": "snack", "kind": "sandwich", "handOf": 0, "hands": "R"}], note="just sharing", **MID)
ti0, ti1 = BEAT["tiny"]
shot(ti0, CAF, HL, lunch("surprised", "terror", bc=[("reachOut", -1), ("lookUpHigh", ti0 + 8)], kc=[("startle", ti0 + 6), ("lookUpHigh", ti0 + 10)]),
     lambda n: push(n, (0, 5.0, -0.8), 13.6, 0, 3, 0.05),
     [{"type": "ding", "headOf": 0, "at": 2, "up": 1.0, "radius": 4.5}, {"type": "popText", "headOf": 0, "at": 2, "offset": [0.4, 3.7, 0], "text": "DING!", "size": 1.4, "dur": 30},
      {"type": "snack", "kind": "sandwich", "handOf": 0, "hands": "R"}], shake=[(ti0 + 10, ti1, [0.5, 0.45])], note="ding again", **MID)
sfx(ti0 + 2, "ding_big", 0); sfx(ti0 + 8, "rumble", -3)
shot(S[39] - 2, CAF, HL, [A("kyle", 1.65, -1.0, -8, "grittedAngry", [("cryFists", -1)], faces=[(W(39, 2), "scream")])],
     lambda n: [K(0, (1.65, HEAD + 0.4, -1.0), 9.8, -12, 2), K(n, (1.65, HEAD + 0.5, -1.0), 7.8, -8, 0, "easeOutCubic")],
     shake=[(S[39], E[39], [0.8, 0.7])], note="STOP BEING NICE", **MID)
sfx(S[39], "rumble", -5)
shot(S[40] - 4, CAF, HL, [A("brian", -1.55, -1.0, 6, "worried", [("shrugOut", S[40] + 2)], faces=[(W(40, 0), "scream")])],
     lambda n: push(n, (-1.55, HEAD + 0.4, -1.0), 9.2, 10, -2, 0.1), note="I can't", **MID)
x0, x1 = BEAT["crash"]
hit = x0 + 26
def stand(hit_):
    return [A("brian", -2.9, -1.5, 40, "surprised", [("lookUpHigh", x0 - 10), ("startle", x0 + 8)], faces=[(x0 + 14, "fright")]),
            A("kyle", 2.9, -1.5, -40, "terror", [("lookUpHigh", x0 - 10), ("startle", x0 + 8)], faces=[(x0 + 14, "scream")])]


shot(x0, CAF, HL, stand(hit),
     lambda n: [K(0, (0, 5.6, -0.5), 19, 0, 1), K(n, (0, 4.8, 0.4), 18.5, 0, 6, "easeInSine")],
     [{"type": "popText", "at": 2, "pos": [0, 6.6, 0.6], "text": "DIIING!", "size": 1.3, "dur": 18},
      {"type": "giantZero", "at": hit - x0, "pos": [0, 3.1, 0.6], "size": 6.6, "from": 17, "fall": 15}],
     params={"midTable": True}, kyle="zero", note="the zero is coming")
TABLE = [{"size": [3.6, 0.24, 2.0], "color": "#eccb92", "pos": [-2.9, 0.55, 2.4], "rotZ": 15, "rotY": 10}, {"size": [3.6, 0.24, 2.0], "color": "#eccb92", "pos": [2.9, 0.55, 2.4], "rotZ": -15, "rotY": -10},
         {"size": [2.8, 0.22, 0.75], "color": "#e2574c", "pos": [-2.6, 0.25, 4.4], "rotZ": 6, "rotY": 24}, {"size": [2.8, 0.22, 0.75], "color": "#e2574c", "pos": [2.7, 0.25, 4.3], "rotZ": -7, "rotY": -28},
         {"size": [0.18, 1.6, 0.18], "color": "#8a8f9c", "pos": [-1.9, 0.4, 3.5], "rotZ": 70}, {"size": [0.18, 1.6, 0.18], "color": "#8a8f9c", "pos": [2.0, 0.35, 3.6], "rotZ": -64}]
shot(hit, CAF, HL, [A("brian", -3.25, -0.6, 36, "fright", [("slipFall", hit - 6), ("sitFloor", hit + 20)], faces=[(hit + 12, "shut"), (hit + 30, "embarrassed")]),
                    A("kyle", 3.25, -0.6, -36, "scream", [("slipFall", hit - 4), ("sitFloor", hit + 22)], faces=[(hit + 12, "shut"), (hit + 30, "sootStare")])],
     lambda n: [K(0, (0, 4.2, 0.6), 20, 0, 10), K(n, (0, 4.0, 0.6), 22, 3, 11, "easeOutCubic")],
     [{"type": "giantZero", "at": 0, "pos": [0, 3.1, 0.6], "size": 6.6, "from": 0, "fall": 1},
      {"type": "props", "items": TABLE},
      {"type": "burst", "at": 0, "pos": [0, 1.4, 1.8], "colors": ["#eccb92", "#e2574c", "#f6cf5a", "#ffd23c"], "count": 150, "size": 0.26, "speed": 0.6},
      {"type": "popText", "at": 3, "pos": [0, 9.0, 1], "text": "KABOOM!", "color": "#ffd23c", "size": 1.8, "dur": 80, "rise": 0}],
     params={"midTable": False}, kyle="zero", shake=[(hit, hit + 26, [2.6, 2.2])], note="the zero falls")
sfx(x0 + 2, "ding_big", 1); sfx(x0 + 10, "whistle_fall", -2); sfx(hit, "crash", 3); sfx(hit + 2, "explosion", -4); sfx(hit + 24, "coo", -5)


# =================================================================== captions
def caption_text(w):
    bare = re.sub(r"[^A-Za-z0-9'’-]", "", w).replace("’", "'")
    if bare in ("ZERO", "ONE", "NOT", "STOP", "BEING", "NICE", "LAST", "SPECIAL", "YOUR", "BRIAN", "WHAT"):
        return bare
    low = bare.lower()
    if low in ("kyle", "nana", "brian", "aura"):
        return low.capitalize() if low != "aura" else low
    if low == "i" or low.startswith("i'"):
        return "I" + low[1:]
    return low


captions = []
for n in sorted(WORDS):
    for i, (w, s, e) in enumerate(WORDS[n]["words"]):
        c = caption_text(w)
        if c:
            captions.append({"w": c, "f": S[n] + round(s * FPS)})
    nxt = min((S[m] for m in S if S[m] > S[n]), default=TOTAL + 99)
    if nxt - E[n] > 14:
        captions.append({"w": "", "f": E[n] + 5})
captions.sort(key=lambda c: c["f"])

shots = build()
assert sum(s["frames"] for s in shots) == TOTAL
base = {"fps": FPS, "width": 720, "height": 1280, "cast": CAST}
(here / "final.json").write_text(json.dumps({"audio": "audio/aura-zero.wav", "captions": captions, "shots": {**base, "shots": shots}}), encoding="utf-8")
# stills for review: every shot at two moments
board = []
for i, s in enumerate(shots):
    for k, frac in enumerate((0.3, 0.85)):
        t_ = dict(s); t_["startAt"] = int(s["frames"] * frac); t_["frames"] = 1; t_["id"] = f"{s['id']}_{k}"
        board.append(t_)
(here / "board.json").write_text(json.dumps({"captions": [], "shots": {**base, "shots": board}}), encoding="utf-8")
(here / "cues.json").write_text(json.dumps({"total": TOTAL, "lines": [{"f": S[n], "file": WORDS[n]["file"], "who": WORDS[n]["who"]} for n in sorted(S)], "sfx": sorted(CUES, key=lambda c: c["f"]), "beats": BEAT}, indent=1), encoding="utf-8")
print(f"{len(shots)} shots, {TOTAL} frames = {TOTAL / FPS:.1f} s, {len(CUES)} sound cues")
for i, s in enumerate(SHOTS):
    print(i, s["a"], s["note"], end="; ")
print()
