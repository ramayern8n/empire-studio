"""Episode 1 "I Have 7 Days to Beat the Richest Studio": writes final.json (props for the Final composition) and
cues.json (for mix.py). The story is a flat list of shots; most carry one spoken line (script.py / lines.json).
usage: python make.py [--vertical --short 1 --out short1]   (--short: a soap-opera cut, see SHORTS below; --blocks: whole blocks)"""
import json, math, re, sys
from pathlib import Path
from script import LINES

here = Path(__file__).parent
FPS = 30
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
VERTICAL = "--vertical" in sys.argv
ONLY = [int(x) for x in arg("--blocks", "").split(",") if x]
OUT = arg("--out", "final")
SHORT = int(arg("--short", "0"))
W, H = (1080, 1920) if VERTICAL else (1920, 1080)

TEXT = {i: (who, t) for i, who, t in LINES}
INFO = json.loads((here / "timing.json").read_text(encoding="utf-8"))   # shot timing: kept when new takes arrive
TAKES = json.loads((here / "lines.json").read_text(encoding="utf-8"))

def caption_words(line):
    """a take recorded after the shots were timed: its own word times, at the speed mix.py plays it"""
    take, slot = TAKES.get(line), INFO[line]
    if not (take and take["voiced"] and not slot["voiced"]):
        return slot["words"]
    k = min(1.3, take["dur"] / slot["dur"]) if take["dur"] > slot["dur"] * 1.03 else 1.0
    return [{**w, "t": w["t"] / k} for w in take["words"]]
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))
r3 = lambda v: [round(float(x), 3) for x in v]

# ------------------------------------------------------------------ places
KYLE_AT = [-106, 2, 343, 1, 0, 0, 0, 1, 0, 0, 0, 1]        # Kyle's level-4 studio across the road, its front facing Brian
HOLE = [[-131, 9, 194, -113, 28, 203], [-136, 17, 195, -133, 22, 199]]   # the sliding door and the wall panel the ball takes out
def near(x, z, rad, *extra, cut=None):
    out = [{"map": "world", "center": [x, z], "radius": rad}, {"map": "boulevard", "center": [x, z], "radius": rad}]
    if cut:
        out[0]["cut"] = cut
    return out + list(extra)

PLACES = {
    "out": dict(maps=near(-108, 250, 300, {"map": "L4", "at": KYLE_AT}, cut=[[-170, 1.6, 276, -45, 90, 430]]), look="SE_DAY", ground=True),
    "outEve": dict(maps=near(-108, 250, 300, {"map": "L4", "at": KYLE_AT}, cut=[[-170, 1.6, 276, -45, 90, 430]]), look="SE_SUNSET", ground=True),
    "in": dict(maps=[{"map": "world", "center": [-108, 150], "radius": 80}], look="SE_STAGE", ground=False, lamps={"near": [-108, 22, 170], "count": 4, "gain": 0.5}),
    "inNight": dict(maps=[{"map": "world", "center": [-108, 150], "radius": 80}], look="SE_STAGE_DARK", ground=False, lamps={"near": [-108, 22, 170], "count": 2, "gain": 0.3}),
    "plaza": dict(maps=near(0, 20, 260), look="SE_DAY", ground=True),
    "blvd": dict(maps=[dict(m, cut=[[-4.5, 2.05, 96, 4.5, 60, 232]]) for m in near(0, 170, 260)], look="SE_SUNSET", ground=True),
    "shop": dict(maps=near(-195, -390, 220), look="SE_MORNING", ground=True),
    "west": dict(maps=near(385, 10, 220), look="SE_SUNSET", ground=True),
    "premiere": dict(maps=near(0, -285, 230), look="SE_NIGHT", ground=True, lamps={"near": [0, 10, -280], "count": 6, "gain": 1.0}),
    "outBroken": dict(maps=near(-108, 250, 300, {"map": "L4", "at": KYLE_AT}, cut=[[-170, 1.6, 276, -45, 90, 430]] + HOLE), look="SE_SUNSET", ground=True),
    "packs": dict(maps=near(-60, -450, 220), look="SE_MORNING", ground=True),
    "packsIn": dict(maps=near(-90, -445, 130), look="SE_MORNING", ground=True),
    "aerial": dict(maps=[{"map": "world"}, {"map": "boulevard"}], look="SE_SUNSET", ground=True),
    # the game's own Backlot film sets (ServerStorage.StudioEmpireAssets.BacklotSets), stood far from the town
    **{key: dict(maps=[{"map": "film_" + name, "at": [x, 2, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]}], look=look, ground=True)
       for key, name, x, look in (("filmCity", "ActionCity", 3000, "SE_DAY"), ("filmWest", "WildWest", 3300, "SE_SUNSET"), ("filmFantasy", "FantasyKingdom", 3600, "SE_DAY"))},
}

def A(x, z, yaw=0, y=1.43, face="calm", **kw):
    return dict(pos=[x, z], yaw=yaw, y=y, face=face, **kw)

# ------------------------------------------------------------------ cameras: each returns f(L, state) -> (camera, focus, extent)
def _cam(fov, p0, t0, p1, t1, L, ease="linear", shake=None):
    cam = {"fov": fov, "keys": [{"f": 0, "pos": r3(p0), "target": r3(t0)}, {"f": L, "pos": r3(p1), "target": r3(t1), "ease": ease}]}
    if shake:
        cam["shake"] = shake
    return cam

def _fit(dist, fov, need):
    """far enough that `need` studs on each side of the target stay in a vertical frame"""
    if not VERTICAL:
        return dist
    return max(dist, need / (math.tan(math.radians(fov) / 2) * 9 / 16))

def _frame(target_xz, ground_y, head, yaw, dist, side, lift, fov, push, L, at=0.36):
    d2r = math.radians
    fx, fz = math.sin(d2r(yaw)), math.cos(d2r(yaw))
    rx, rz = fz, -fx
    height = 2 * dist * math.tan(d2r(fov) / 2)
    ty = ground_y + head - (0.5 - at) * height
    t = (target_xz[0], ty, target_xz[1])
    p = (t[0] + fx * dist + rx * side, ty + lift, t[2] + fz * dist + rz * side)
    q = tuple(t[i] + (p[i] - t[i]) * (1 - push) for i in range(3))
    return _cam(fov, p, t, q, t, L, "easeOutSine"), list(t), max(14, dist * 1.4)

def cu(who, side=0.0, dist=7.6, fov=40, push=0.08, yaw=None, lift=0.4, head=4.85):
    def f(L, st):
        a = st[who]
        return _frame(a["pos"], a["y"], head, a["yaw"] if yaw is None else yaw, _fit(dist, fov, 1.9), side, lift, fov, push, L, 0.38)
    return f

def med(who, side=0.0, dist=12.5, fov=40, push=0.08, yaw=None, lift=1.1, head=4.85):
    def f(L, st):
        a = st[who]
        return _frame(a["pos"], a["y"], head, a["yaw"] if yaw is None else yaw, _fit(dist, fov, 2.6), side, lift, fov, push, L, 0.34)
    return f

def two(a, b, yaw=0, dist=14, side=0.0, fov=42, push=0.08, lift=1.6, head=4.85):
    def f(L, st):
        p, q = st[a]["pos"], st[b]["pos"]
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        need = math.hypot(p[0] - q[0], p[1] - q[1]) / 2 + 2.2
        d = max(_fit(dist, fov, need), need / (math.tan(math.radians(fov) / 2) * (9 / 16 if VERTICAL else 16 / 9)))
        return _frame(mid, max(st[a]["y"], st[b]["y"]), head, yaw, d, side, lift, fov, push, L, 0.34)
    return f

def ots(behind, at, dist=4.6, side=1.9, fov=42, push=0.06):
    """over `behind`'s shoulder, on `at`"""
    def f(L, st):
        a, b = st[behind], st[at]
        dx, dz = a["pos"][0] - b["pos"][0], a["pos"][1] - b["pos"][1]
        n = math.hypot(dx, dz) or 1
        fx, fz = dx / n, dz / n
        t = (b["pos"][0], b["y"] + 4.2, b["pos"][1])
        s = side if not VERTICAL else side * 0.7
        d = n + (dist if not VERTICAL else dist + 2)
        p = (t[0] + fx * d + fz * s, t[1] + 1.6, t[2] + fz * d - fx * s)
        q = tuple(t[i] + (p[i] - t[i]) * (1 - push) for i in range(3))
        return _cam(fov, p, t, q, t, L, "easeOutSine"), list(t), max(16, d * 1.3)
    return f

def low(who, dist=8.5, fov=46, side=1.5, yaw=None, push=0.1):
    """hero angle from the floor"""
    def f(L, st):
        a = st[who]
        y = math.radians(a["yaw"] if yaw is None else yaw)
        d = _fit(dist, fov, 2.0)
        t = (a["pos"][0], a["y"] + 4.1, a["pos"][1])
        p = (t[0] + math.sin(y) * d + math.cos(y) * side, a["y"] + 1.3, t[2] + math.cos(y) * d - math.sin(y) * side)
        q = tuple(t[i] + (p[i] - t[i]) * (1 - push) for i in range(3))
        return _cam(fov, p, t, q, t, L, "easeOutSine"), list(t), 18
    return f

def free(p0, t0, p1=None, t1=None, fov=50, ease="easeInOutSine", extent=60, shake=None, need=4.0):
    def f(L, st):
        a0, b0, a1, b1 = list(p0), list(t0), list(p1 or p0), list(t1 or t0)
        if VERTICAL:  # pull back along the view so the subject still fits the narrow frame
            for p, t in ((a0, b0), (a1, b1)):
                d = math.dist(p, t)
                k = min(1.5, max(1.0, _fit(d, fov, need) / d))
                for i in range(3):
                    p[i] = t[i] + (p[i] - t[i]) * k
        return _cam(fov, a0, b0, a1, b1, L, ease, shake), r3(b0), extent
    return f

def shake(f0, f1, amp):
    return [{"f0": f0, "f1": f1, "ampDeg": [amp, amp * 0.8], "mode": "random", "decay": 0.9}]

def shaken(cam, f0, f1, amp):
    def f(L, st):
        c, t, e = cam(L, st)
        c["shake"] = shake(f0, f1, amp)
        return c, t, e
    return f

# ------------------------------------------------------------------ props (vfx "seProp")
def P(**kw):
    return {"type": "seProp", **kw}

def box(size, pos=(0, 0, 0), color="#8a7a6a", **kw):
    return {"shape": "box", "size": list(size), "pos": list(pos), "color": color, **kw}

def cyl(d, h, pos=(0, 0, 0), color="#8a7a6a", **kw):
    return {"shape": "cyl", "size": [d, h, d], "pos": list(pos), "color": color, **kw}

def ball(d, pos=(0, 0, 0), color="#8a7a6a", **kw):
    return {"shape": "sphere", "size": [d, d, d], "pos": list(pos), "color": color, **kw}

def cone(d, h, pos=(0, 0, 0), color="#8a7a6a", **kw):
    return {"shape": "cone", "size": [d, h, d], "pos": list(pos), "color": color, **kw}

def card(w, h, pos, text="", bg="#c9a36a", textColor="#2a1a0c", border=None, rot=(0, 0, 0), **kw):
    it = {"shape": "card", "size": [w, h, 0.01], "pos": list(pos), "text": text, "textColor": textColor, "rot": list(rot), **kw}
    if bg:
        it["bg"] = bg
    if border:
        it["border"] = border
    return it

GOLD = dict(color="#ffc53d", metal=0.55, rough=0.3, glow=0.18)
def camera_items(gold=True, s=1.0):
    body = GOLD if gold else dict(color="#2c2e36", metal=0.3, rough=0.4)
    dark = "#17181d"
    return [box((1.5 * s, 1.05 * s, 0.9 * s), **body), cyl(0.62 * s, 0.6 * s, (0, 0, 0.72 * s), dark, rot=[90, 0, 0]),
            cyl(0.44 * s, 0.1 * s, (0, 0, 1.05 * s), "#6fc7ff", rot=[90, 0, 0], glow=0.5),
            cyl(0.7 * s, 0.3 * s, (-0.38 * s, 0.86 * s, -0.05 * s), rot=[0, 0, 90], **body), cyl(0.7 * s, 0.3 * s, (0.38 * s, 0.86 * s, -0.05 * s), rot=[0, 0, 90], **body),
            box((0.25 * s, 0.6 * s, 0.25 * s), (0.6 * s, -0.75 * s, 0), dark)]

def box_dragon(head_of, **kw):
    """a cardboard box with a drawn dragon face, worn over the head"""
    c, d = "#b9894f", "#9a6e3a"
    items = [box((2.5, 2.1, 0.12), (0, 0.55, -1.15), d), box((0.12, 2.1, 2.3), (-1.25, 0.55, 0), c), box((0.12, 2.1, 2.3), (1.25, 0.55, 0), c),
             box((2.5, 0.12, 2.4), (0, 1.62, 0), c), box((2.5, 1.25, 0.12), (0, 0.98, 1.16), c), box((2.3, 0.5, 0.9), (0, -0.25, 1.35), c)]
    for k in range(6):
        x = -0.95 + k * 0.38
        items.append(cone(0.28, 0.45, (x, 0.2, 1.3), "#fbf7ec", rot=[180, 0, 0]))
        items.append(cone(0.24, 0.36, (x + 0.19, 0.05, 1.78), "#fbf7ec"))
    for sx in (-0.55, 0.55):
        items += [card(0.72, 0.72, (sx, 1.18, 1.23), "●", "#fbf7ec", "#161416"), box((0.85, 0.16, 0.1), (sx, 1.66, 1.24), "#2e7d32", rot=[0, 0, -18 if sx < 0 else 18])]
    for k, x in enumerate((-0.8, 0, 0.8)):
        items.append(cone(0.55, 0.8, (x, 2.05, -0.2 - 0.3 * (k % 2)), "#3fa34d"))
    return P(on="head", headOf=head_of, items=items, **kw)

def sandwich(at):
    return [box((0.95, 0.16, 0.8), (at[0], at[1] + 0.22, at[2]), "#e0a860"), box((1.05, 0.08, 0.9), (at[0], at[1] + 0.1, at[2]), "#5bbf4a"),
            box((0.98, 0.1, 0.82), (at[0], at[1], at[2]), "#d9606a"), box((0.95, 0.16, 0.8), (at[0], at[1] - 0.14, at[2]), "#e0a860")]

def cowboy_hat(who):
    brown, mid, dark = "#8f5a2e", "#a86c38", "#3a2410"
    return P(on="head", headOf=who, items=[cyl(2.35, 0.13, (0, 1.2, 0), brown),
        box((0.55, 0.13, 1.75), (-1.22, 1.33, 0), brown, rot=[0, 0, -30]), box((0.55, 0.13, 1.75), (1.22, 1.33, 0), brown, rot=[0, 0, 30]),
        cyl(1.45, 0.72, (0, 1.6, 0), mid), {"shape": "sphere", "size": [1.44, 0.42, 1.44], "pos": [0, 1.95, 0], "color": mid},
        box((0.14, 0.12, 1.15), (0, 2.16, 0), brown), cyl(1.52, 0.2, (0, 1.34, 0), dark), card(0.36, 0.36, (0, 1.36, 0.78), "★", None, "#ffd23c")])

def helmet(who):
    """open in front: the face stays visible"""
    st = dict(metal=0.55, rough=0.32)
    return P(on="head", headOf=who, items=[{"shape": "sphere", "size": [1.72, 1.05, 1.68], "pos": [0, 1.22, -0.08], "color": "#c4cbd8", **st},
        box((0.16, 0.95, 1.2), (-0.8, 0.55, -0.2), "#9aa3b2", **st), box((0.16, 0.95, 1.2), (0.8, 0.55, -0.2), "#9aa3b2", **st),
        box((1.55, 1.15, 0.16), (0, 0.6, -0.76), "#9aa3b2", **st), box((1.72, 0.16, 1.66), (0, 1.16, -0.08), "#ffc53d", **st),
        box((0.2, 0.62, 1.0), (0, 1.95, -0.2), "#d8302a")])

def armor(who):
    st = dict(metal=0.55, rough=0.34)
    return P(on="chest", bodyOf=who, items=[box((2.12, 1.6, 1.16), (0, -0.12, -0.47), "#aab2c0", **st), box((0.75, 0.5, 1.25), (-1.3, 0.62, -0.47), "#8b93a1", **st),
        box((0.75, 0.5, 1.25), (1.3, 0.62, -0.47), "#8b93a1", **st), box((2.16, 0.24, 1.2), (0, -0.85, -0.47), "#ffc53d", **st), card(0.85, 0.85, (0, 0.05, 0.14), "♜", "#8b93a1", "#ffc53d")])

def princess(who, wide=1.0, front=0.0):
    """front: extra depth forwards (+z), for a body whose belly pokes through the dress"""
    pink, deep, w = "#ff8fd0", "#ff5fb8", wide
    z, dz = -0.47 + front / 2, front
    face = z + (1.12 * w + dz) / 2 + 0.05                # the front of the bodice, where the bow sits
    return [P(on="head", headOf=who, items=[cone(1.0, 1.55, (0, 1.95, -0.25), deep, rot=[-14, 0, 0]), ball(0.22, (0, 2.72, -0.45), "#ffffff", glow=0.3),
                                            cyl(1.1, 0.16, (0, 1.22, -0.12), "#ffc53d", metal=0.6)]),
            P(on="chest", bodyOf=who, items=[box((2.08 * w, 1.35, 1.12 * w + dz), (0, 0.0, z), pink), ball(0.85 * w, (-1.45 * w, 0.5, -0.47), deep), ball(0.85 * w, (1.45 * w, 0.5, -0.47), deep),
                                             box((0.62, 0.34, 0.12), (-0.42, 0.2, face), "#ffffff", rot=[0, 0, 22]), box((0.62, 0.34, 0.12), (0.42, 0.2, face), "#ffffff", rot=[0, 0, -22]), ball(0.34, (0, 0.2, face + 0.08), "#ffc53d", glow=0.25),
                                             box((2.16 * w, 0.2, 1.18 * w + dz), (0, -0.66, z), "#ffffff"), cyl(2.45 * w + dz, 0.75, (0, -1.05, z), pink),
                                             cone(3.9 * w + dz, 2.9, (0, -2.0, z), pink), cyl(3.3 * w + dz, 0.18, (0, -3.0, z), "#ffffff")])]

def space_helmet(who):
    return P(on="head", headOf=who, items=[ball(2.3, (0, 0.55, 0), "#9fdcff", opacity=0.22, rough=0.05, metal=0.3), {"shape": "torus", "size": [1.9, 0.3, 0.3], "pos": [0, -0.25, 0], "rot": [90, 0, 0], "color": "#e8ecf2"},
        cyl(0.1, 0.6, (0.8, 1.75, 0), "#e8ecf2", rot=[0, 0, -30]), ball(0.24, (0.96, 2.03, 0), "#ff3b30", glow=1.0)])

def fan(pos, on_at=None):
    """the big set fan: already turning, or starting at `on_at`"""
    blades = [box((0.55, 2.4, 0.12), (0, 1.2, 0), "#d8dce4")]
    rotor = {"pos": [0, 4.6, 0], "parts": [{"rot": [0, 0, k * 90], "items": blades} for k in range(4)], "items": [cyl(0.8, 0.5, color="#ffb020", rot=[90, 0, 0])]}
    if on_at is None:
        rotor["spin"] = [0, 0, 47]
    else:
        rotor["keys"] = [{"f": on_at, "rot": [0, 0, 0]}, {"f": on_at + 36, "rot": [0, 0, 760], "ease": "easeInCubic"}, {"f": on_at + 336, "rot": [0, 0, 760 + 47 * 300]}]
    return P(pos=list(pos), parts=[
        {"items": [cyl(2.2, 0.3, (0, 0.15, 0), "#3a3c44"), cyl(0.35, 3.6, (0, 2, 0), "#8b93a1", metal=0.6),
                   {"shape": "torus", "size": [5.4, 0.22, 0.22], "pos": [0, 4.6, 0.25], "color": "#c4c8d4", "metal": 0.6}]},
        rotor])

SWITCH = (-101.6, 1.43, 172.8)
def fan_switch(press_at=None, hand=False):
    """a big red button on a post; with `hand`, Nana's hand comes down on it"""
    down = {"pos": [0, 3.62, 0], "items": [cyl(0.85, 0.42, color="#ef3b30", glow=0.2)]}
    if press_at is not None:
        down["keys"] = [{"f": press_at, "pos": [0, 3.62, 0]}, {"f": press_at + 3, "pos": [0, 3.44, 0]}]
    parts = [{"items": [box((0.4, 2.7, 0.4), (0, 1.35, 0), "#8b93a1", metal=0.5), box((1.7, 0.8, 1.3), (0, 3.0, 0), "#ffc53d"),
                        card(1.3, 0.55, (0, 3.0, 0.67), "FAN", "#16121f", "#ffffff")]}, down]
    if hand:
        skin, sleeve = "#b98562", "#b8506a"
        parts.append({"keys": [{"f": 0, "pos": [0.5, 5.9, 0.9]}, {"f": press_at - 6, "pos": [0.15, 4.75, 0.2]},
                               {"f": press_at + 3, "pos": [0, 4.08, 0.05], "ease": "easeInCubic"}],
                      "items": [box((0.62, 0.45, 0.7), (0, 0.15, 0.1), skin), box((0.2, 0.45, 0.22), (0, -0.12, -0.14), skin),
                                box((0.17, 0.3, 0.2), (-0.22, -0.02, -0.1), skin), box((0.17, 0.3, 0.2), (0.22, -0.02, -0.1), skin),
                                box((0.72, 0.55, 1.5), (0.02, 0.3, 1.15), sleeve, rot=[-22, 0, 0])]})
    return P(pos=list(SWITCH), parts=parts)

def city(x, z, y, fall_at=None, hit=None):
    """a little cardboard city, with painted windows; `hit` {building: frame} knocks single ones over"""
    out = []
    for k, (dx, h, c) in enumerate([(-6.4, 4.2, "#c99a62"), (-4.1, 6.3, "#b9894f"), (4.3, 5.2, "#c99a62"), (6.6, 3.6, "#d1a670")]):
        node = {"pos": [x + dx, y, z - 2.2 - (k % 2)], "items": [box((2.0, h, 0.5), (0, h / 2, 0), c), card(1.6, h - 0.8, (0, h / 2, 0.27), "▦ ▦\n" * int(h / 1.6), None, "#4a2e14")]}
        at = fall_at + k * 7 if fall_at is not None else (hit or {}).get(k)
        if at is not None:
            node["keys"] = [{"f": at, "rot": [0, 0, 0]}, {"f": at + 22, "rot": [-84 if k % 2 else 78, 0, 14], "ease": "easeInCubic"}]
        out.append(node)
    return P(parts=out)

def wrecking_ball(keys, x=-124, z_pivot=228.3, y_pivot=62):
    """`keys`: (frame, swing angle[, ease]); 0 hangs straight down, positive swings toward the studio"""
    L = y_pivot - 9
    swing = [{"f": k[0], "rot": [k[1], 0, 0], **({"ease": k[2]} if len(k) > 2 else {})} for k in keys]
    return P(parts=[
        {"items": [box((3, y_pivot, 3), (-27, y_pivot / 2, 0), "#f0b323"), box((31, 2.4, 2.4), (-12, y_pivot + 0.6, 0), "#f0b323"), box((5, 4, 4), (-30, y_pivot + 0.6, 0), "#3a3c44")]},
        {"pos": [0, y_pivot, 0], "keys": swing,
         "items": [cyl(0.5, L, (0, -L / 2, 0), "#2a2c33", metal=0.6), ball(11, (0, -L - 3, 0), "#2b2d35", metal=0.55, rough=0.4)]}], pos=[x, 0, z_pivot])

WALL = "#cfc8ba"
def broken_wall():
    """the left wall of Soundstage 01 rebuilt around the hole the ball made"""
    b = lambda x0, x1, y0, y1: box((x1 - x0, y1 - y0, 2), ((x0 + x1) / 2, (y0 + y1) / 2, 197), WALL, rough=0.9)
    items = [b(-151, -130.5, 1.2, 37.2), b(-119, -118, 1.2, 37.2), b(-130.5, -119, 19, 37.2), b(-130.5, -119, 1.2, 5)]
    for x, y, w, a in [(-130.6, 17, 2.6, 34), (-130.4, 13, 1.7, -20), (-130.6, 8, 2.3, 48), (-128, 19.2, 2.6, 28), (-124, 19.3, 1.8, -36), (-120.6, 18.6, 2.8, 52),
                       (-119, 14, 2.0, 24), (-119.2, 9.4, 2.4, -42), (-127, 4.8, 2.4, -28), (-122.6, 5, 2.0, 40)]:
        items.append(box((w, w * 0.75, 1.9), (x, y, 197), WALL, rot=[0, 0, a], rough=0.9))
    return P(items=items)

def chunks(hit=None):
    """pieces of wall thrown out by the ball: flying from frame `hit`, or lying where they landed"""
    import random
    rnd, parts, g = random.Random(7), [], 0.045
    for k in range(30):
        w = rnd.uniform(0.7, 2.3)
        x0, y0, z0 = -124 + rnd.uniform(-5, 5), 12 + rnd.uniform(-6, 6), 199.5
        vx, vy, vz = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.05, 0.6), rnd.uniform(0.2, 0.9)
        col = rnd.choice([WALL, WALL, "#8e624a", "#b2ada6"])
        spin, yaw = (rnd.uniform(-14, 14), rnd.uniform(-14, 14)), rnd.uniform(0, 90)
        ground, t = 1.43 + w * 0.35, 1
        while y0 + vy * t - 0.5 * g * t * t > ground:
            t += 1
        land = [x0 + vx * t, ground, z0 + vz * t]
        items = [box((w, w * 0.7, w * 0.8), color=col, rough=0.9)]
        if hit is None:
            parts.append({"pos": r3(land), "rot": [0, round(yaw), 0], "items": items})
            continue
        keys = [{"f": hit + i, "pos": r3((x0 + vx * i, y0 + vy * i - 0.5 * g * i * i, z0 + vz * i)), "rot": r3((spin[0] * i, yaw, spin[1] * i))} for i in range(0, t, 3)]
        keys.append({"f": hit + t, "pos": r3(land), "rot": [0, round(yaw), 0]})
        parts.append({"show": [hit, 100000], "keys": keys, "items": items})
    return P(parts=parts)

def limo(x, z, y=1.43, yaw=90, keys=None):
    dark = dict(color="#0f1014", metal=0.6, rough=0.22)
    items = [box((17, 2.0, 5.2), (0, 2.0, 0), **dark), box((11, 1.7, 4.8), (-0.8, 3.8, 0), **dark), box((9.6, 1.2, 4.95), (-0.8, 3.8, 0), "#7ad0ff", metal=0.5, rough=0.1, glow=0.15),
             box((17.1, 0.25, 5.3), (0, 2.4, 0), "#ffc53d", metal=0.8), card(5, 1.1, (0, 1.9, 2.66), "★ KYLE ★", None, "#ffc53d")]
    for wx in (-5.6, 5.6):
        for wz in (-2.6, 2.6):
            items += [cyl(2.2, 0.8, (wx, 1.1, wz), "#141418", rot=[90, 0, 0]), cyl(1.0, 0.85, (wx, 1.1, wz), "#c4c8d4", rot=[90, 0, 0], metal=0.8)]
    node = dict(pos=[x, y, z], rot=[0, yaw - 90, 0], items=items)
    if keys:
        node["keys"] = keys
    return P(**node)

def castle(x, z, y=1.85, fall_at=None):
    """flats painted as a castle; from `fall_at` they tip over backwards one after another"""
    stone, dark = "#a9a3b8", "#7d7790"
    def fall(node, at):
        if fall_at is not None:
            node["keys"] = [{"f": at, "rot": [0, 0, 0]}, {"f": at + 5, "rot": [3, 0, 0]}, {"f": at + 28, "rot": [-86, 0, 0], "ease": "easeInCubic"}]
        return node
    def tower(dx, k):
        items = [box((6, 17, 1), (0, 8.5, 0), stone), cone(8, 6, (0, 20, 0), "#b0303a"), card(1.6, 2.6, (0, 11, 0.55), "▮", None, "#2a2438"),
                 box((0.4, 14, 0.4), (-2.4, 7, -0.7), "#8a5a2c"), box((0.4, 14, 0.4), (2.4, 7, -0.7), "#8a5a2c")]
        return fall({"pos": [x + dx, y, z], "items": items}, (fall_at or 0) + 12 + k * 12)
    wall = fall({"pos": [x, y, z - 1], "items": [box((16, 11, 1), (0, 5.5, 0), stone), card(6, 8, (0, 4, 0.56), "▓▓▓\n▓▓▓\n▓▓▓", "#4a2e14", "#2a1a0c")] +
                [box((2, 2, 1.2), (-6 + 4 * k, 12, 0), dark) for k in range(4)]}, fall_at or 0)
    return P(parts=[tower(-11, 0), tower(11, 1), wall])

def brace(hit=None):
    """the pole that holds the castle up"""
    node = {"pos": [380, 1.85, 27], "rot": [-38, 0, 0], "items": [box((0.6, 7.4, 0.6), (0, 3.7, 0), "#c9862f"), box((2.4, 0.35, 1.2), (0, 0.2, 0), "#8a5a2c")]}
    if hit is not None:
        node["keys"] = [{"f": hit, "rot": [-38, 0, 0], "pos": [380, 1.85, 27]}, {"f": hit + 10, "rot": [-20, 0, 88], "pos": [377.5, 2.2, 28], "ease": "easeOutCubic"}]
    return P(parts=[node])

def pack(pos, colors, keys=None, spin=True, shake_from=None, show=None, scale=0.75, tint=None, face=0):
    """the game's own talent pack; the light behind it takes the rarity colour (colors: (from, to, colour))"""
    art = {"model": "pack", "rot": [0, face + 180, 0], "scale": scale, "lit": 0.35}
    if tint:
        art["tint"] = tint
    node = dict(pos=list(pos), parts=[art])
    if spin:
        node["swing"] = {"amp": [0, 24, 3], "period": 40}
        node["bob"] = {"amp": [0, 0.18, 0], "period": 34}
    if shake_from is not None:
        node["parts"] = [{"keys": [{"f": shake_from, "rot": [0, 0, 0]}] + [{"f": shake_from + i * 2, "rot": [0, 0, (10 if i % 2 else -10) * min(1.0, 0.25 + i / 18)]} for i in range(1, 45)], "parts": [art]}]
    if keys:
        node["keys"] = keys
    if show:
        node["show"] = show
    rays = [{"type": "seRays", "from": f0, "to": f1, "center": list(pos), "size": 10 * scale, "color": c, "behind": 1.6, "strength": 0.42} for f0, f1, c in colors]
    return [P(**node)] + rays

def confetti(at, center, box_=(24, 6, 16), count=260, colors=None):
    d = {"type": "seConfetti", "from": at, "center": list(center), "box": list(box_), "count": count}
    if colors:
        d["colors"] = colors
    return d

def debris(at, center, **kw):
    return {"type": "seDebris", "from": at, "center": list(center), **kw}

def smoke(at, center, **kw):
    return {"type": "seSmoke", "from": at, "center": list(center), **kw}

def fire(at, center, **kw):
    return {"type": "seFire", "from": at, "center": list(center), **kw}

def sign_brian(y=0.9):
    return P(items=[card(9, 2.6, (-99.2, y + 7.6, 219.9), "BRIAN'S STUDIO\n(please knock)", "#b9894f", "#2a1a0c", "#8a5a2c", rot=(0, 0, -5)),
                    box((0.3, 7.4, 0.2), (-99.2, y + 3.2, 219.6), "#8a5a2c")])

def sign_kyle():
    return P(items=[card(34, 5.8, (-106, 32.3, 279.2), "★ KYLE PICTURES ★", "#16121f", "#ffc53d", "#ffc53d", rot=(0, 180, 0))])

def trash_can(x, z, y=0.9, lid=True):
    items = [cyl(2.4, 3.0, (0, 1.5, 0), "#8f98a6", metal=0.5)]
    if lid:
        items += [cyl(2.7, 0.35, (0, 3.15, 0), "#aab2c0", metal=0.6), box((0.8, 0.3, 0.3), (0, 3.45, 0), "#3a3c44")]
    return P(pos=[x, y, z], items=items)

# ------------------------------------------------------------------ the story
shots, sfx, music, captions, hud, overlays, cues = [], [], [], [], [], [], []
T = 0
block = 0
place_name, state = "out", {}

def scene(place, **actors):
    """a new place and who stands where"""
    global place_name, state
    place_name, state = place, {k: dict(v) for k, v in actors.items()}

def S(cam, line=None, frames=None, faces=None, clips=None, paths=None, set_=None, vfx=None, lead=4, tail=9, vo=False,
      only=None, sounds=None, over=None, board=None, motion="auto", look=None, overrides=None, crowds=None, split=None, extra=None):
    """one shot. `split`: (fraction, second camera) cuts the line's picture in two, the voice carrying over."""
    global T
    who = TEXT[line][0] if line else None
    dur = round(INFO[line]["dur"] * FPS) if line else 0
    L = max(frames or 0, (lead + dur + tail) if line else 0, 12)
    if set_:                                    # lasting changes to the scene
        for k, v in set_.items():
            state.setdefault(k, {}).update(v)
    st = {k: dict(v) for k, v in state.items()}
    for k, v in (extra or {}).items():          # for this shot only
        st.setdefault(k, {}).update(v)
    actors = []
    for name, a in st.items():
        if only is not None and name not in only:
            continue
        spec = {"character": name, "pos": r3(a["pos"]), "y": round(a["y"], 3), "yaw": round(a["yaw"], 2)}
        f = (faces or {}).get(name, a["face"])
        f = [(0, f)] if isinstance(f, str) else f
        spec["faces"] = [{"f": int(k), "v": v} for k, v in f]
        c = (clips or {}).get(name, a.get("clips"))
        if c:
            c = [(0, c)] if isinstance(c, str) else c
            spec["clips"] = [{"clip": n, "at": int(k)} for k, n in c]
        p = (paths or {}).get(name)
        if p:
            spec["path"] = [{"f": int(k[0]), "pos": r3(k[1][:2]), **({"y": round(k[1][2], 3)} if len(k[1]) > 2 else {})} for k in p]
            spec.pop("yaw")
        for key in ("prop", "look", "scale"):
            if a.get(key) is not None:
                spec[key] = a[key]
        spec.update((overrides or {}).get(name, {}))
        if line and name == who and not vo:
            spec["talk"] = [[lead, lead + dur]]
        actors.append(spec)
    order = [a["character"] for a in actors]
    fx = []
    for v in vfx or []:
        v, gone = dict(v), False
        for key in ("headOf", "bodyOf", "handOf", "footOf"):
            if isinstance(v.get(key), str):
                if v[key] in order:
                    v[key] = order.index(v[key])
                else:
                    gone = True
        if not gone:
            fx.append(v)
    pl = PLACES[place_name]
    setp = {"maps": pl["maps"], "ground": pl["ground"]}
    if pl.get("lamps"):
        setp["lamps"] = pl["lamps"]
    cuts = [(0, L, cam)]
    if split:
        k = max(20, round(L * split[0]))
        if L - k >= 20:
            cuts = [(0, k, cam), (k, L - k, split[1])]
    for start, length, c in cuts:
        cm, focus, extent = c(start + length if start else length, st)
        lk = look or pl["look"]
        if lk in ("SE_DAY", "SE_SUNSET", "SE_MORNING") and cm["keys"][0]["target"][2] - cm["keys"][0]["pos"][2] > 4:
            lk += "_N"                     # looking north: keep the sun behind the camera
        shot = {"id": f"b{block}_{len(shots):03d}", "frames": int(length), "set": "roblox", "setParams": setp, "look": lk,
                "actors": actors, "camera": cm, "shadow": {"focus": r3(focus), "extent": round(float(extent), 1)}, "vfx": fx, "motionBlur": motion}
        if crowds:
            shot["crowds"] = crowds
        if start:
            shot["startAt"] = int(start)
        shot["_block"] = block
        shot["_line"] = line or ""
        shots.append(shot)
    if line:
        cues.append((line, T + lead))
        words = caption_words(line)
        for w in words:
            captions.append({"w": caption(w["w"]), "f": T + lead + round(w["t"] * FPS)})
        captions.append({"w": "", "f": T + lead + dur + 7})
    for s in sounds or []:
        name, off = s[0], s[1]
        sfx.append([name, T + off, s[2] if len(s) > 2 else 0.0])
    for o in over or []:
        o = dict(o)
        o["f0"], o["f1"] = T + o.get("f0", 0), T + o.get("f1", L)
        overlays.append(o)
    if board:
        off = board.pop("at", 0)
        hud.append({"f": T + off, **board})
    T += L
    return L


def M(cam, frames, **kw):
    """a picture-only shot (music and sound carry it)"""
    return S(cam, frames=frames, **kw)

def replay(first, last, length=36, tag="REWIND"):
    """short flashbacks: copy earlier shots, keeping their own cameras"""
    global T
    n = 0
    for src in [s for s in shots if s["_line"] and first <= s["_line"] <= last and s["_block"] != block][:6]:
        c = json.loads(json.dumps(src))
        c["id"] = f"b{block}_{len(shots):03d}"
        c["frames"] = min(length, src["frames"])
        c["startAt"] = src.get("startAt", 0) + max(0, (src["frames"] - c["frames"]) // 2)
        c["_block"] = block
        c["_line"] = ""
        for a in c["actors"]:
            a.pop("talk", None)
        shots.append(c)
        overlays.append({"kind": "flash", "f0": T, "f1": T + 6})
        sfx.append(["whoosh_quick", T, 0.0])
        T += c["frames"]
        n += c["frames"]
    overlays.append({"kind": "name", "text": tag, "f0": T - n, "f1": T})

def at_word(line, word, lead=4):
    """the shot frame on which a word of the line starts"""
    for w in INFO[line]["words"]:
        if w["w"].strip(".,!?").lower() == word.lower():
            return lead + round(w["t"] * FPS)
    raise KeyError(f"{word} not in {line}")

NAMES = {"brian": "Brian", "kyle": "Kyle", "nana": "Nana", "bert": "Bert", "josh": "Josh", "roblox": "Roblox", "studio": None}
def caption(w):
    bare = re.sub(r"[^A-Za-z0-9'\-]", "", w.replace("’", "'"))
    low_ = bare.lower()
    if low_ in ("yoink", "rawr", "yee-haw", "briaaaan"):
        return bare.upper()
    if NAMES.get(low_.split("'")[0]):
        return low_[0].upper() + low_[1:]
    if low_ == "i" or low_.startswith("i'"):
        return "I" + low_[1:]
    return low_

def title(text, sub=None, f0=0, f1=None, color=None, kind="banner"):
    o = {"kind": kind, "text": text, "f0": f0}
    if sub:
        o["sub"] = sub
    if f1 is not None:
        o["f1"] = f1
    if color:
        o["color"] = color
    return o

def track(name, f0, f1, gain=-13.0):
    music.append([name, f0, f1, gain])

# =================================================================== BLOCK 1: the bet
block = 1
# cold open: one swing, one hit, a real hole
scene("outEve", brian=A(-104, 232, 200, face="terror"))
yard = [sign_brian(), sign_kyle()]
def at_place(name):
    global place_name
    place_name = name
m0 = T
S(free((-104, 4.0, 212), (-111, 14, 250), (-104.3, 4.4, 214), (-111.5, 13, 250), fov=60, extent=80, need=4) if VERTICAL else
  free((-68, 18, 268), (-120, 15, 218), (-72, 17, 262), (-121, 15, 214), fov=52, extent=80, need=20), "a01",
  extra={"brian": {"yaw": 180}} if VERTICAL else None, vfx=yard + [wrecking_ball([(0, -46), (30, -40, "easeInOutSine"), (80, -16, "easeInSine")])],
  only=["brian"], clips={"brian": "armsUp"}, sounds=[("riser_fear", 0, -4), ("whoosh_air", 34, 0)], look="SE_SUNSET", tail=6)
if VERTICAL:
    shots[-1]["vfx"] = [v for k, v in enumerate(shots[-1]["vfx"]) if k != 0]   # vfx[0] is Brian's sign
S(cu("brian", yaw=186, dist=7.0, push=0.14), frames=20, vfx=yard + [wrecking_ball([(0, -18), (20, -4, "easeInSine")])], only=["brian"], faces={"brian": "terror"}, sounds=[("whoosh_air", 2, 3)])
hit_cam = free((-96, 15, 238), (-122, 12, 198), (-97, 15, 236), (-122, 12, 198), fov=54, extent=60, need=14)
S(hit_cam, frames=17, vfx=yard + [wrecking_ball([(0, -6), (16, 28, "easeInSine")])], only=[], sounds=[("whoosh_air", 0, 5)], motion="off")
at_place("outBroken")
S(shaken(hit_cam, 0, 30, 2.2), frames=54, only=["brian"], extra={"brian": {"pos": [-108, 213], "yaw": 225}}, clips={"brian": "startle"},
  vfx=yard + [broken_wall(), chunks(0), wrecking_ball([(0, 28), (3, 32), (20, 24, "easeOutSine"), (54, 27.5, "easeInOutSine")]),
              debris(0, (-124, 12, 200), count=150, power=1.6, size=1.1, ground=1.3), smoke(0, (-124, 8, 201), spread=10, size=8, count=30, loop=False, life=60)],
  sounds=[("explosion", 0, 4), ("rockslide", 4, 1), ("glass_rattle", 2, -3)], over=[{"kind": "flash", "f0": 0, "f1": 10}], motion="off")
ruin = [sign_brian(), sign_kyle(), broken_wall(), chunks(), wrecking_ball([(0, 27.5)]), smoke(0, (-124, 3, 205), spread=16, size=7)]
after = free((-108, 8.6, 247), (-115.5, 8.6, 214), (-108, 8.4, 245), (-115, 8.4, 214), fov=44, extent=50, need=10)
S(after, "a02", set_={"brian": A(-106.5, 231, -6)}, faces={"brian": "embarrassed"}, only=["brian"], clips={"brian": "shrugOut"}, vfx=ruin,
  split=(0.55, cu("brian", yaw=-6, dist=7.6)), over=[title("MY FAULT", f0=at_word("a02", "fault"), f1=at_word("a02", "fault") + 40, color="#ff6a60")], sounds=[("pop_b", at_word("a02", "fault"), 0)])
S(cu("brian", dist=6.6, yaw=-6, push=0.2), "a03", only=["brian"], faces={"brian": "determined"}, vfx=ruin,
  sounds=[("whoosh_air", 30, 0), ("transition", 40, 0)], tail=18, over=[{"kind": "fade", "f0": 36, "f1": 66, "color": "#000"}])

# 24 hours earlier
scene("out", brian=A(-108, 228, 0, y=0.9, face="happyArcs"), josh=A(-113.4, 227.6, 14, y=0.9), nana=A(-102.6, 227.4, -14, y=0.9, face="dotSmile"))
world_ = [sign_brian(), sign_kyle(), trash_can(-118.5, 228.5)]
S(free((-40, 46, 268), (-108, 16, 210), (-86, 22, 262), (-108, 12, 212), fov=52, extent=90, need=14), frames=62, vfx=world_, only=[],
  over=[title("24 HOURS EARLIER", f0=2, f1=56)], sounds=[("transition", 0, 0), ("pop_b", 6, 0)], board={"day": 1, "level": 0, "cash": 0})
track("happy", T, T + 240, -15)
S(med("brian", dist=13), "a04", vfx=world_, only=["brian"], faces={"brian": "confident"}, clips={"brian": "shrugOut"},
  over=[{"kind": "name", "text": "BRIAN", "sub": "owns one (1) studio", "f0": 4, "f1": 70}], sounds=[("pop_soft_in", 4, 0)])
S(cu("josh", side=-0.8, yaw=28), "a05", vfx=world_, faces={"josh": "thinking"}, over=[{"kind": "name", "text": "JOSH", "sub": "best friend, unpaid", "f0": 2, "f1": 66}], sounds=[("pop_c", 2, 0)])
S(free((-112, 8, 240), (-99.5, 7, 220), (-108, 7.5, 236), (-99.5, 7, 220), fov=45, extent=30, need=5), "a06", vfx=world_, only=["brian"], vo=False,
  sounds=[("door_creak", 8, 0)])
S(two("brian", "nana", yaw=-6, dist=12), "a07", vfx=world_, faces={"brian": "bigHappy", "nana": "happyArcs"}, clips={"brian": "reachForward"})
S(med("nana", yaw=-12, dist=10, head=4.6), "a08", vfx=world_, overrides={"nana": {"prop": "phone"}},
  faces={"nana": "thinking"}, clips={"nana": "showPhone"}, over=[{"kind": "name", "text": "NANA", "sub": "the whole crew", "f0": 2, "f1": 70}, {"kind": "flash", "f0": 62, "f1": 70}], sounds=[("camera_shutter", 62, 0), ("pop_soft", 4, 0)])

# Kyle
S(free((-108, 7, 214), (-108, 24, 300), (-108, 12, 226), (-108, 30, 300), fov=55, extent=110, need=26), "a09", vfx=world_, only=[], vo=True,
  sounds=[("riser_burst", 0, -3), ("whoosh_air", 4, 0)], tail=12)
track("suspense", T - 30, T + 60, -14)
kyle_path = [(0, (-106, 262, 1.43)), (52, (-107.5, 236, 1.43))]
S(free((-110, 5.0, 224), (-107, 5.2, 250), (-109, 5.4, 225), (-107.5, 5.2, 238), fov=42, extent=34), frames=56, only=["kyle"], vfx=world_,
  set_={"kyle": A(-107.5, 236, 180, face="smug")}, paths={"kyle": kyle_path}, clips={"kyle": "walk"},
  over=[{"kind": "name", "text": "KYLE", "sub": "richest studio in town", "f0": 24, "f1": 56, "color": "#ff6a60"}], sounds=[("pop_b", 24, 0), ("money", 30, -4)])
S(ots("brian", "kyle"), "a10", vfx=world_, faces={"kyle": "cocky", "brian": "deadpan"}, clips={"kyle": "wave"}, sounds=[("whoosh_quick", 0, 0)])
S(cu("brian", side=-0.6, yaw=0, push=0.16), "a11", vfx=world_, faces={"brian": "grittedAngry"}, clips={"brian": "fists"}, lead=1, tail=4)
S(cu("kyle", side=0.8, yaw=190), "a12", vfx=world_ + [P(items=[box((0.5, 0.14, 0.8), (-118.3, 4.6, 228.5), "#ffe14a", rot=[20, 40, 0])])], faces={"kyle": "smug"}, sounds=[("pop_c", 44, 0)])
S(med("kyle", yaw=168, dist=11), "a13", vfx=world_, faces={"kyle": "cocky"}, clips={"kyle": "pointUp"}, over=[title("7 DAYS", f0=34, f1=70, color="#ff6a60")], sounds=[("click", 34, 3)])
gold_hand = P(on="hands", handOf="kyle", hands="R", at=[0, 0.7, 0], turn=0, model="goldcam_1", glaze="#a06c10")
S(low("kyle", yaw=168, dist=8), "a14", vfx=world_ + [gold_hand], faces={"kyle": "confident"}, clips={"kyle": "holdUp"},
  sounds=[("bell_pop", 36, 0)])
hero = [P(pos=[-108, 8.1, 232], swing={"amp": [0, 36, 0], "period": 70}, bob={"amp": [0, 0.2, 0], "period": 40}, parts=[{"model": "goldcam", "rot": [0, 180, 0], "glaze": "#a06c10"}]),
        {"type": "seRays", "from": -30, "to": 999, "center": [-108, 8.2, 232], "size": 10, "color": "#ffc53d", "behind": 2.5, "strength": 0.45},
        P(pos=[-108, 1.43, 232], items=[cyl(3.6, 3.6, (0, 1.8, 0), "#8a2ac9"), cyl(4.2, 0.4, (0, 3.8, 0), "#ffc53d", metal=0.6)]), confetti(-30, (-108, 14, 232), (9, 3, 6), 90, ["#ffc53d", "#ffe58a"])]
M(free((-108, 9.6, 248), (-108, 7.2, 232), (-106.5, 9.0, 244), (-108, 7.4, 232), fov=40, extent=24, need=4.2), 54, vfx=hero, only=[], over=[title("GOLDEN CAMERA", f0=4)], sounds=[("bell_pop", 2, 3), ("pop_b", 6, -2)])
S(two("brian", "kyle", yaw=90, dist=14, side=0), "a15", vfx=world_, faces={"kyle": "smug", "brian": "worried"}, clips={"kyle": "rest"},
  over=[{"kind": "name", "text": "IF BRIAN LOSES:", "sub": "trash can studio = Kyle's parking lot", "f0": 8, "f1": 90}])
S(cu("brian", side=0, yaw=0, dist=6.8, push=0.2), "a16", vfx=world_, faces={"brian": "confident"}, clips={"brian": "armsUp"}, sounds=[("bell_pop", 2, 2)], lead=1, tail=8)
# Kyle's studio, level 4: what Brian is up against
M(free((-36, 58, 206), (-106, 16, 300), (-70, 38, 222), (-106, 20, 292), fov=55, extent=150, need=34, ease="linear"), 66, only=[], vfx=[sign_kyle()],
  over=[{"kind": "name", "text": "KYLE'S STUDIO", "sub": "LEVEL 4", "color": "#ff6a60"}], sounds=[("transition", 0, 0), ("bell_pop", 10, 0)])
M(free((-160, 14, 238), (-112, 24, 282), (-120, 17, 232), (-104, 26, 282), fov=55, extent=130, need=24, ease="linear"), 54, only=[], vfx=[sign_kyle()],
  sounds=[("whoosh_air", 0, 0), ("money", 24, -4)], over=[title("LEVEL 4", f0=6, color="#ffd23c", kind="number")])
M(cu("brian", yaw=0, dist=7.0, push=0.16), 40, only=["brian"], faces={"brian": [(0, "amazed"), (22, "disgust")]}, vfx=[sign_kyle()], sounds=[("pop_soft_in", 22, 0)])
paper = P(on="hands", handOf="nana", hands="R", at=[0, 0.25, 0.6], turn=-16, items=[card(1.35, 1.8, (0, 0, 0), "BET\n~~~~~~\n~~~~~~\n~~~~~~\ntiny words", "#fbf7ec", "#2a2438", "#8a7a6a")])
S(med("nana", yaw=-18, dist=11), "a17", vfx=world_ + [paper], faces={"nana": "worried"}, clips={"nana": "holdSmall"}, sounds=[("loading_soft", 0, -6)])
S(cu("brian", side=0, yaw=0), "a18", vfx=world_, faces={"brian": "bigHappy"}, clips={"brian": "wave"})
S(free((-102.9, 6.6, 238.5), (-102.6, 5.0, 228), (-102.8, 6.1, 236), (-102.6, 5.0, 228), fov=34, extent=18, need=2.2), "a19", vfx=world_ + [paper], only=["nana"],
  faces={"nana": "nervous"}, clips={"nana": "holdSmall"}, over=[title("...AND YOU BECOME HIS BUTLER", f0=40, f1=90, color="#ff6a60")], sounds=[("clock_tick", 0, -4)], tail=10)
S(cu("brian", yaw=0, dist=6.2, push=0.24), "a20", vfx=world_, faces={"brian": "terror"}, sounds=[("gen_shock_sting", 0, 0)], tail=14, lead=1)
def glove(sx):
    m = 1 if sx > 0 else -1
    return [box((0.6, 0.24, 0.5), (sx, 0.24, -0.04), "#ffffff"), *[box((0.13, 0.2, 0.42), (sx - 0.23 + 0.153 * k, 0.23, 0.38 - 0.04 * abs(1.5 - k)), "#ffffff") for k in range(4)],
            box((0.16, 0.2, 0.36), (sx + 0.38 * m, 0.23, 0.08), "#ffffff", rot=[0, 34 * m, 0]), box((0.68, 0.3, 0.26), (sx, 0.26, -0.4), "#e8e8f0"), ball(0.15, (sx, 0.44, -0.4), "#ffc53d", metal=0.7)]
gloves = P(on="hands", handOf="kyle", at=[0, 0.25, 0.35], turn=170, scale=1.2, items=[cyl(2.7, 0.14, (0, 0, 0), "#dfe4ee", metal=0.5, rough=0.22), cyl(2.9, 0.08, (0, -0.04, 0), "#aab2c0", metal=0.6)] + glove(-0.58) + glove(0.58))
S(med("kyle", yaw=170, dist=10.5, head=5.6), "a21", vfx=world_ + [gloves], faces={"kyle": "wink"}, clips={"kyle": "holdTray"}, sounds=[("pop_soft", 0, 2)],
  over=[title("BUTLER GLOVES", f0=10, f1=60, color="#ffffff", kind="number")])
# the whole map, as the list of what is at stake
TOUR = [("premiere", (60, 34, -212), (0, 10, -290), (34, 24, -222), (0, 10, -292), "THE PREMIERE", "#ff5ac8"),
        ("filmCity", (2974, 34, -86), (3000, 8, 0), (2982, 26, -68), (3000, 8, 4), "MOVIE SETS", "#ffb02a"),
        ("filmWest", (3278, 30, -80), (3300, 7, 0), (3286, 21, -62), (3300, 7, 4), "WILD WEST", "#ffd23c"),
        ("filmFantasy", (3578, 30, -80), (3600, 8, 0), (3586, 21, -62), (3600, 8, 4), "FANTASY", "#7ae8ae"),
        ("shop", (-150, 22, -368), (-196, 8, -428), (-168, 16, -372), (-198, 8, -430), "EQUIPMENT", "#7ae8ff"),
        ("packs", (24, 40, -370), (-70, 8, -468), (6, 30, -392), (-62, 10, -462), "TALENT PACKS", "#c9a2ff")]
back = place_name, {k: dict(v) for k, v in state.items()}
for where, p0, t0, p1, t1, label, col in TOUR:
    scene(where)
    M(free(p0, t0, p1, t1, fov=55, extent=110, need=26, ease="linear"), 34, over=[title(label, f0=2, color=col, kind="number")], sounds=[("whoosh_quick", 0, 0), ("pop_b", 4, -2)])
place_name, state = back
S(free((-70, 30, 250), (-108, 14, 250), (-66, 36, 254), (-108, 14, 250), fov=55, extent=110, need=30), "a22", vfx=world_, only=["brian", "kyle"], vo=True,
  board={"fans": [0, 1000000], "at": 4}, over=[title("THE BET", "7 days. Most fans wins.", f0=60, f1=140)], sounds=[("money", 30, 0), ("bell_pop", 62, 0)], tail=30)

# =================================================================== BLOCK 2: the cardboard movie
block = 2
scene("in", brian=A(-108, 178, 0, face="determined"), josh=A(-113.5, 172, 14, face="calm"), nana=A(-101, 180, -35, face="dotSmile"))
stage_ = [city(-111, 171, 1.43)]
track("happy", T, T + 280, -14)
S(free((-108, 10, 196), (-108, 5, 174), (-108, 7, 188), (-108, 4.6, 176), fov=50, extent=40, need=7), "b01", vfx=stage_, only=["brian"], faces={"brian": "confident"}, clips={"brian": "pointUp"},
  over=[title("STEP 1", "make a movie", f0=2, f1=50, color="#7ae8ae")], sounds=[("transition", 0, 0), ("pop_b", 4, 0)])
S(med("brian", dist=12), "b02", vfx=stage_ + [P(pos=[-103.5, 1.43, 178], items=[box((3, 2.4, 3), (0, 1.2, 0), "#b9894f"), card(2.4, 1.4, (0, 1.2, 1.52), "BOX", "#b9894f")])],
  only=["brian"], vo=True, faces={"brian": "embarrassed"}, clips={"brian": "shrugOut"},
  over=[title("$0", f0=8, f1=40, color="#ff6a60", kind="number"), title("0 ACTORS", f0=40, f1=70, color="#ff6a60", kind="number")], sounds=[("pop_c", 8, 0), ("pop_soft", 40, 0), ("pop_b", 70, 0)])
S(two("brian", "josh", yaw=10, dist=11), "b03", vfx=stage_, only=["brian", "josh"], faces={"brian": "determined", "josh": "surprised"}, clips={"brian": "pointUp"})
S(cu("josh", yaw=8, dist=9.5, head=5.3), "b04", vfx=stage_ + [box_dragon("josh")], faces={"josh": "deadpan"}, set_={"josh": {"pos": [-111, 176], "yaw": 6}},
  sounds=[("pop_b", 0, 3), ("whoosh_quick", 0, 0)])
S(cu("brian", side=-0.8, yaw=-20), "b05", vfx=stage_ + [box_dragon("josh")], faces={"brian": "bigHappy"}, clips={"brian": "pointUp"}, only=["brian", "josh"])
S(cu("josh", yaw=6, dist=8.2, head=5.3), "b06", vfx=stage_ + [box_dragon("josh")], faces={"josh": "blank"}, only=["josh"], tail=14, sounds=[("click", 18, 0)])
S(med("nana", yaw=-34, dist=11), "b07", overrides={"nana": {"prop": "phone"}}, vfx=stage_, only=["brian", "nana"], faces={"brian": "determined"}, extra={"brian": {"pos": [-105, 178], "yaw": 40}}, clips={"nana": "filmPhone"})
S(cu("nana", yaw=-20, side=0.6), "b08", overrides={"nana": {"prop": "phone"}}, vfx=stage_, only=["nana"], faces={"nana": "thinking"}, clips={"nana": "showPhone"})
rec0 = T
S(low("brian", yaw=16, dist=8), "b09", vfx=stage_, only=["brian"], faces={"brian": "terror"}, clips={"brian": "armsUp"}, sounds=[("click", 0, 4), ("riser", 0, -6)], frames=30,
  over=[{"kind": "flash", "f0": 0, "f1": 8}])
S(free((-111, 5.4, 188), (-111, 6.2, 176), (-111, 5.6, 185), (-111, 6.2, 176), fov=45, extent=24, need=4), "b10", vfx=stage_ + [box_dragon("josh")], only=["josh"],
  clips={"josh": [(0, "armsUp"), (34, "reachOut")]}, faces={"josh": "blank"}, over=[{"kind": "rec"}], sounds=[("croak_deep", 4, -2)], split=(0.5, two("josh", "brian", yaw=4, dist=13)))
S(cu("brian", side=0.6, yaw=8), "b11", vfx=stage_ + [box_dragon("josh")], only=["brian", "josh"], faces={"brian": "bigHappy"}, clips={"brian": "holdUp"})
FAN = (-99.5, 1.43, 169)
take = lambda n, what: [{"kind": "name", "text": f"TAKE {n}", "sub": what, "color": "#ffd23c"}, {"kind": "rec"}]
M(free((-103, 9, 198), (-112, 4.5, 172), (-105, 8, 193), (-113, 4.5, 172), fov=50, extent=40, need=9), 48, only=["josh", "brian"],
  extra={"brian": {"pos": [-106, 179], "yaw": -110}}, paths={"josh": [(0, (-111, 177)), (30, (-115, 171))]}, clips={"josh": "walk", "brian": [(0, "reachOut"), (30, "facepalm")]},
  faces={"brian": [(0, "surprised"), (30, "deadpan")]}, vfx=[city(-111, 171, 1.43, hit={1: 24, 0: 32}), box_dragon("josh"), smoke(40, (-115, 2, 170), spread=7, size=4, loop=False, life=26)],
  over=take(4, "wrong way"), sounds=[("click", 0, 4), ("explosion", 36, -12), ("pop_c", 30, 0)])
M(two("josh", "brian", yaw=0, dist=13), 44, only=["josh", "brian"], extra={"josh": {"pos": [-112, 176], "yaw": 180}, "brian": {"pos": [-105, 179], "yaw": -60}},
  clips={"josh": "armsUp", "brian": "wave"}, faces={"brian": "worried"}, vfx=stage_ + [box_dragon("josh")],
  over=take(9, "roaring at the wall"), sounds=[("click", 0, 4), ("croak_deep", 8, 0)])
M(med("josh", yaw=14, dist=11, head=3.4), 40, only=["josh"], extra={"josh": {"pos": [-111, 176], "yaw": 10}}, clips={"josh": "fallSit"}, faces={"josh": "blank"},
  vfx=stage_ + [box_dragon("josh"), P(pos=[-109.6, 6.2, 177], bob={"amp": [0, 0.3, 0], "period": 30}, items=[card(2.0, 1.1, (0, 0, 0), "Z z z", None, "#7ae8ff")])],
  over=take(17, "the dragon took a nap"), sounds=[("click", 0, 4), ("pop_b", 14, 2)])
M(low("brian", yaw=10, dist=9), 38, vfx=stage_ + [confetti(0, (-108, 13, 176), (10, 3, 8), 110, ["#fbf7ec", "#b9894f"])], only=["brian"], clips={"brian": "cryFists"},
  faces={"brian": "grittedAngry"}, over=take(38, "director crying"), sounds=[("click", 0, 4), ("rumble", 0, -10)])
# the fan, step by step: the button, the hand, the blades
S(free((-99, 7.6, 189), (-101.8, 4.6, 172), (-99.6, 7.0, 185), (-101.8, 4.6, 172), fov=42, extent=30, need=4.5), "b12", vfx=stage_ + [fan(FAN, 9999), fan_switch()], only=["nana"],
  extra={"nana": {"pos": [-103.8, 172.6], "yaw": 62}}, clips={"nana": "reachForward"}, faces={"nana": "dotSmile"}, over=[{"kind": "rec"}], tail=4, sounds=[("pop_soft", 4, 0)])
M(free((-99.4, 7.4, 180), (-101.6, 5.1, 172.8), (-99.8, 7.0, 178.8), (-101.6, 5.0, 172.8), fov=42, extent=14, need=2.2), 30, only=[], vfx=[fan(FAN, 9999), fan_switch(14, hand=True)],
  over=[title("CLICK!", f0=14, color="#ff6a60", kind="number")], sounds=[("click", 14, 8), ("pop_b", 16, 2)])
M(free((-97, 8.0, 187), (-102, 5.2, 170), (-97.6, 7.4, 182), (-101, 5.6, 170), fov=45, extent=30, need=5), 46, only=["nana"], extra={"nana": {"pos": [-104.6, 174], "yaw": 40}},
  faces={"nana": "happyArcs"}, vfx=stage_ + [fan(FAN, 2), fan_switch(0), confetti(14, (-103, 9, 172), (9, 3, 5), 60, ["#fbf7ec", "#d8b27a"])],
  over=[title("FAN: ON", "maximum power", f0=8, color="#7ae8ff")], sounds=[("loading_anim", 2, 0), ("whoosh_air", 12, 4), ("rumble", 20, -8)])
the_fan = fan(FAN)
S(cu("brian", yaw=30, dist=6.6, push=0.18), "b13", vfx=stage_ + [the_fan], only=["brian"], faces={"brian": "terror"}, clips={"brian": "reachOut"}, sounds=[("riser_fear", 0, -6)])
storm = [city(-111, 171, 1.43, fall_at=0), fan((-99.5, 1.43, 169)), {"type": "seConfetti", "from": -40, "center": [-107, 10, 175], "box": [26, 8, 14], "count": 200, "colors": ["#b9894f", "#d8b27a", "#9a6e3a", "#fbf7ec"]}]
track("action", T, T + 330, -12)
S(free((-92, 12, 196), (-108, 6, 174), (-96, 11, 190), (-110, 6, 175), fov=55, extent=50, need=9, shake=shake(0, 60, 0.8)), "b14", vfx=storm + [box_dragon("josh")], only=["josh", "brian", "nana"],
  clips={"josh": "dropFlail", "brian": "windLean", "nana": "windLean"}, faces={"josh": "blank", "brian": "terror", "nana": "surprised"},
  paths={"josh": [(0, (-111, 176, 1.43)), (30, (-114, 174, 4.6)), (60, (-117, 176, 1.43))]}, sounds=[("whoosh_air", 0, 3), ("gen_toddler_wail", 0, -16)], over=[{"kind": "rec"}])
S(med("brian", yaw=34, dist=11), "b15", vfx=storm, only=["brian"], clips={"brian": "bbHold"}, faces={"brian": "terror"}, over=[{"kind": "rec"}], sounds=[("rumble", 0, -8)])
dragon_fire = [fire(0, (-111.0, 8.0, 176.4), width=2.2, height=3.4, count=55), smoke(0, (-111, 10, 176), spread=4, size=4, color="#4a4650")]
S(cu("josh", yaw=6, dist=10, head=5.8), "b16", vfx=storm + [box_dragon("josh")] + dragon_fire, only=["josh"], extra={"josh": {"pos": [-111, 176], "yaw": 6}}, clips={"josh": "cryFists"},
  faces={"josh": "blank"}, sounds=[("fire", 0, -5), ("pop_b", 0, 2)], over=[{"kind": "rec"}])
S(cu("brian", yaw=10, dist=6.0, push=0.22), "b17", vfx=storm, only=["brian"], faces={"brian": "terror"}, lead=1, tail=6, over=[{"kind": "rec"}], sounds=[("gen_shock_sting", 0, -4)])
S(free((-96, 9, 192), (-110, 6, 175), (-99, 8, 188), (-110, 6, 175), fov=50, extent=40, need=8, shake=shake(0, 50, 1.2)), "b18", vfx=storm + [box_dragon("josh")] + dragon_fire,
  only=["josh", "brian", "nana"], paths={"josh": [(0, (-111, 176)), (48, (-116, 186))], "brian": [(0, (-104, 180)), (48, (-101, 188))]},
  clips={"josh": "runLeaning", "brian": "runLeaning"}, faces={"brian": "terror", "josh": "blank", "nana": "dotSmile"}, sounds=[("fire", 0, -6), ("whoosh_short", 10, 2)], over=[{"kind": "rec"}], frames=56)
S(cu("nana", yaw=-14, dist=7.2), "b19", vfx=[fire(0, (-108.5, 1.6, 170), width=4, height=4), smoke(0, (-108, 3, 170), spread=10, size=7, color="#6a6670")], only=["nana"],
  set_={"nana": {"pos": [-101, 180], "yaw": -28}}, faces={"nana": "happyArcs"}, clips={"nana": "showPhone"}, overrides={"nana": {"prop": "phone"}}, over=[{"kind": "rec"}], tail=26, sounds=[("fire", 0, -9)])

# =================================================================== BLOCK 3: viral
block = 3
scene("in", brian=A(-108, 178, 0, face="sad"), josh=A(-113, 176, 16, face="sad"), nana=A(-102.5, 177, -24, face="dotSmile"))
sooty = [smoke(0, (-108, 2, 168), spread=16, size=6, color="#8a8690", opacity=0.45)]
track("piano", T, T + 200, -16)
S(med("brian", dist=12), "c01", vfx=sooty, faces={"brian": "sad", "josh": "deadpan"}, clips={"brian": "sobHead"}, sounds=[("transition", 0, 0)])
S(cu("brian", side=-0.7, yaw=-14), "c02", vfx=sooty, faces={"brian": "disgust"}, only=["brian", "nana"])
buttons = lambda hi: P(items=[card(5.2, 6.4, (-103.4, 6.0, 181.6), "", "#14161f", None, "#3a3c44", rot=(0, -12, 0)),
                              card(4.2, 1.6, (-103.4, 7.6, 181.75), "PUBLISH", "#22c55e", "#ffffff", "#ffffff" if hi == "g" else None, rot=(0, -12, 0)),
                              card(4.2, 1.6, (-103.4, 5.3, 181.75), "DELETE", "#ef4444", "#ffffff", "#ffffff" if hi == "r" else None, rot=(0, -12, 0)),
                              card(1.0, 1.2, (-102.2, 7.0 if hi == "g" else 4.7, 182.0), "👆", None, "#ffd8b0", rot=(0, -12, -20))])
screen_cam = free((-104.6, 7.0, 193), (-103.4, 6.3, 181.6), (-104.2, 6.8, 190.5), (-103.4, 6.3, 181.6), fov=40, extent=20, need=3.0)
S(screen_cam, "c03", vfx=sooty + [buttons("n")], only=[], vo=True)
S(screen_cam, "c04", vfx=sooty + [buttons("r")], only=[], vo=True, sounds=[("click", 6, 0)])
S(cu("nana", yaw=-20, side=0.6), "c05", overrides={"nana": {"prop": "phone"}}, vfx=sooty, only=["nana"], faces={"nana": "happyArcs"}, clips={"nana": "handUpQuick"})
S(screen_cam, frames=26, vfx=sooty + [buttons("g")], only=[], sounds=[("click", 6, 8), ("bell_pop", 10, 0)], over=[{"kind": "flash", "f0": 8, "f1": 20, "color": "#8affb0"}])
S(cu("brian", yaw=0, dist=6.0, push=0.26), "c06", vfx=sooty, only=["brian"], faces={"brian": "terror"}, clips={"brian": "reachOut"}, sounds=[("gen_shock_sting", 0, -3)], lead=1)
S(med("brian", yaw=12, dist=11), "c07", vfx=sooty, faces={"brian": "hollowShock", "nana": "happyArcs", "josh": "surprised"}, vo=False, tail=12)
# what she just published: the movie
filmset = [city(-111, 171, 1.43), fire(0, (-111.0, 8.0, 176.4), width=2.2, height=3.4, count=55), box_dragon("josh")]
cinema = [{"kind": "rec"}, {"kind": "name", "text": "BOX DRAGON", "sub": "a Brian film", "color": "#ff6a60"}]
M(low("josh", yaw=6, dist=12), 44, vfx=filmset, only=["josh"], extra={"josh": {"pos": [-111, 176], "yaw": 6}}, clips={"josh": "armsUp"}, over=cinema, sounds=[("croak_deep", 0, 2), ("fire", 0, -8)])
M(free((-92, 11, 196), (-110, 6, 174), (-98, 9, 188), (-112, 6, 176), fov=55, extent=45, need=8, shake=shake(0, 44, 1.4)), 44, vfx=filmset, only=["josh"],
  paths={"josh": [(0, (-114, 170)), (44, (-105, 186))]}, clips={"josh": "runLeaning"}, over=cinema, sounds=[("whoosh_air", 0, 0), ("fire", 0, -8), ("gen_toddler_wail", 10, -14)])
M(cu("josh", yaw=6, dist=8.0, head=5.3, push=0.2), 40, vfx=filmset + [smoke(0, (-111, 10, 176), spread=6, size=6, color="#2a2630")], only=["josh"],
  extra={"josh": {"pos": [-111, 176], "yaw": 6}}, clips={"josh": "sobHead"}, over=cinema + [title("THE END?", f0=10)], sounds=[("gen_shock_sting", 6, -4)])
feed = [card(10, 7.2, (-108, 6.8, 176), "▶  WORST MOVIE EVER (dragon on fire)", "#10131c", "#ffffff", "#ff3b30")]
feed_vfx = [P(items=feed)]
track("action", T + 40, T + 260, -15)
S(free((-108, 8.0, 192), (-108, 8.0, 176), (-108, 8.0, 189), (-108, 8.0, 176), fov=45, extent=20, need=5.4), "c08", vfx=feed_vfx, only=[], vo=True,
  over=[title("3", "views", f0=0, color="#ff6a60", kind="number")], sounds=[("pop_soft", 0, 0), ("clock_tick", 0, -5)])
S(two("josh", "brian", yaw=10, dist=11), "c09", vfx=sooty + [P(on="hands", handOf="josh", hands="R", items=[box((1.0, 1.6, 0.16), color="#17181f"), card(0.85, 1.35, (0, 0, 0.09), "▶", "#3fb2ff", "#ffffff")])],
  only=["brian", "josh"], faces={"josh": "surprised", "brian": "sad"}, clips={"josh": "filmPhone"}, over=[title("300", "views", f0=2, color="#ffd23c", kind="number")], sounds=[("pop_c", 2, 2)])
S(cu("josh", yaw=20, dist=7.0, push=0.22), "c10", only=["josh"], faces={"josh": "terror"}, clips={"josh": "armsUp"}, vfx=[confetti(0, (-113, 13, 178), (12, 4, 8), 120)],
  over=[title("30,000", "views", f0=2, color="#5dff7a", kind="number")], sounds=[("bell_pop", 0, 3), ("crowd_cheer", 0, -8)], board={"fans": [2000, 1000000], "cash": 0, "at": 10})
S(free((-97, 10, 195), (-108, 6, 177), (-104, 9, 197), (-108, 6, 177), fov=50, extent=36, need=8), "c11", vfx=[confetti(-20, (-108, 14, 178), (20, 4, 10), 220)],
  set_={"brian": {"face": "bigHappy"}}, clips={"brian": "cheerLoop", "josh": "cheerLoop", "nana": "wave"}, faces={"josh": "happyArcs", "nana": "happyArcs"},
  over=[title("VIRAL!", f0=4, color="#ff5ac8"), title("VIRAL!", f0=40, color="#3fb2ff")], sounds=[("crowd_cheer", 0, -6), ("pop_b", 40, 0)], board={"fans": [30000, 1000000], "at": 20})
# the comments arrive
def comment(text, y, rot=0, bg="#fbf7ec"):
    return P(items=[card(10.5, 2.1, (-108, y, 177), text, bg, "#16121f", "#8a2ac9", rot=(0, 0, rot))])
said = [comment("the dragon is me on monday", 8.2, -2), comment("why was the box on FIRE", 5.9, 2), comment("part 2 or i call the police", 3.6, -3), comment("imagine losing to Brian", 8.2, 3, "#ffe0dc")]
cv = free((-108, 7.4, 196), (-108, 7.2, 177), (-108, 7.4, 192), (-108, 7.2, 177), fov=42, extent=20, need=5.6)
M(cv, 30, only=[], vfx=said[:1], sounds=[("pop_b", 0, 0)], over=[title("COMMENTS", f0=0, color="#7ae8ff")])
M(cv, 30, only=[], vfx=said[:2], sounds=[("pop_c", 0, 0)])
M(cv, 30, only=[], vfx=said[:3], sounds=[("pop_soft", 0, 2)])
M(cu("brian", yaw=0, dist=6.8), 30, only=["brian"], faces={"brian": "happyArcs"}, sounds=[("pop_soft_in", 0, 0)])
M(cv, 36, only=[], vfx=said[1:3] + [said[3]], sounds=[("pop_b", 0, 2), ("gen_shock_sting", 8, -6)])
back = place_name, {k: dict(v) for k, v in state.items()}
scene("outEve")
M(low("kyle", yaw=180, dist=9), 40, only=["kyle"], set_={"kyle": A(-108, 262, 180, face="grittedAngry")}, clips={"kyle": "lookAtHand"}, faces={"kyle": "grittedAngry"},
  vfx=[P(on="hands", handOf="kyle", hands="R", items=[box((1.0, 1.6, 0.16), color="#17181f")])], sounds=[("rumble", 0, -10)], over=[{"kind": "name", "text": "MEANWHILE...", "color": "#ff6a60"}])
place_name, state = back
S(med("brian", yaw=0, dist=11), "c12", vfx=[P(items=[card(2.2, 1.15, (-108 + dx * 1.3, 2.6 + dy * 0.5, 180.3), "$100", "#3fbf6a", "#eafff0", "#eafff0", rot=(0, 0, dx * 9)) for dx, dy in ((-2.2, 0.4), (0, 1.0), (2.2, 0.4))])],
  only=["brian"], faces={"brian": "confident"}, clips={"brian": "holdUp"}, board={"cash": 500, "at": 8}, sounds=[("money", 8, 2)],
  split=(0.6, cu("brian", yaw=6, side=0.7)))
back = place_name, {k: dict(v) for k, v in state.items()}
scene("packsIn", brian=A(-112, -446, 90, y=2.72, face="bigHappy"))
tiers = [("COMMON", "#b9c0cc", "Actors"), ("RARE", "#2f8fff", "talent"), ("LEGENDARY", "#ffc53d", "packs")]
offer = [P(pos=[-113, 11.2, -441.6 - 4.4 * k], rot=[0, 90, 0], show=[at_word("c13", w), 9999], bob={"amp": [0, 0.15, 0], "period": 40},
           items=[card(3.4, 4.2, (0, 0, 0), "?", "#16121f", c, c), card(3.4, 0.8, (0, -2.6, 0), n, "#16121f", c, c)]) for k, (n, c, w) in enumerate(tiers)]
spend = at_word("c13", "spent")
S(free((-99, 9.6, -446), (-116, 8.4, -446), (-101, 9.4, -446), (-116, 8.4, -446), fov=48, extent=50, need=8), "c13", vfx=offer, only=["brian"], clips={"brian": [(0, "pointUp"), (spend, "armsUp")]},
  faces={"brian": [(0, "bigHappy"), (spend, "amazed")]}, over=[title("ACTORS COME IN PACKS", f0=4, f1=spend - 4, color="#c9a2ff")], board={"cash": 0, "at": spend + 16},
  sounds=[("pop_b", at_word("c13", "Actors"), 0), ("pop_c", at_word("c13", "talent"), 0), ("bell_pop", at_word("c13", "packs"), 0), ("money", spend, 2)], tail=4)
M(free((-99, 9, -441), (-114, 7.4, -446), (-102, 8.4, -444), (-114, 7.4, -446), fov=44, extent=40, need=5), 46, only=["brian"], clips={"brian": "holdUp"}, faces={"brian": "happyArcs"},
  vfx=pack((-110.5, 8.2, -441.6), [(0, 999, "#c9a2ff")], scale=0.62, face=90) + [confetti(0, (-110, 14, -446), (6, 2, 8), 80)],
  over=[title("DEBUT PACK", "1 new actor inside", f0=4, color="#c9a2ff")], sounds=[("bell_pop", 2, 3), ("money", 6, -4)])
place_name, state = back
# the lucky ritual
step = lambda n, what: [title(f"STEP {n}: {what}", f0=2, color="#c9a2ff")]
M(med("brian", yaw=0, dist=11), 40, only=["brian"], faces={"brian": "happyArcs"}, clips={"brian": "armsUp"}, overrides={"brian": {"yawKeys": [{"f": 4, "v": 0}, {"f": 34, "v": 1080, "ease": "easeInOutSine"}]}},
  over=step(1, "SPIN"), sounds=[("whoosh_quick", 4, 0), ("whoosh_quick", 18, 0), ("pop_b", 34, 0)])
M(two("brian", "josh", yaw=6, dist=11), 40, only=["brian", "josh"], faces={"josh": "ooo", "brian": "thinking"}, set_={"josh": {"pos": [-111.5, 180], "yaw": 20}},
  over=step(2, "BLOW ON IT"), sounds=[("whoosh_air", 6, 0)])
M(med("nana", yaw=-20, dist=11), 40, only=["nana", "brian"], extra={"nana": {"pos": [-103, 179], "yaw": -20}}, faces={"nana": "happyArcs"}, clips={"nana": "wave"},
  vfx=[confetti(0, (-104, 10, 179), (6, 2, 5), 70, ["#c9a2ff", "#ffffff"])], over=step(3, "NANA'S BLESSING"), sounds=[("bell_pop", 2, 0)])
pk = (-108, 6.4, 180)
pack_cam = lambda d0, d1: free((-108, 7.0, 180 + d0), (-108, 6.2, 180), (-108, 6.8, 180 + d1), (-108, 6.2, 180), fov=42, extent=20, need=3.0)
dim = [smoke(0, (-108, 1.5, 176), spread=14, size=8, color="#2a2438", opacity=0.6)]
S(pack_cam(17, 13), "c14", vfx=pack(pk, [(0, at_word("c14", "Gold"), "#8b93a1"), (at_word("c14", "Gold"), 999, "#ffc53d")]) + dim, only=[], vo=True, look="SE_STAGE_DARK",
  over=[{"kind": "rarity", "text": "GREY", "color": "#b9c0cc", "sub": "bad", "f0": at_word("c14", "Grey"), "f1": at_word("c14", "Gold")}, {"kind": "rarity", "text": "GOLD", "color": "#ffc53d", "sub": "everything", "f0": at_word("c14", "Gold"), "f1": 160}],
  sounds=[("pop_c", at_word("c14", "Grey"), 0), ("bell_pop", at_word("c14", "Gold"), 2)])
track("suspense", T, T + 200, -12)
S(cu("brian", yaw=0, dist=6.0, push=0.2), "c15", vfx=dim, only=["brian"], look="SE_STAGE_DARK", faces={"brian": "determined"}, clips={"brian": "holdSmall"}, sounds=[("clock_tick", 0, 0), ("riser", 10, -4)])
S(pack_cam(12, 10.5), "c16", vfx=pack(pk, [(0, 999, "#8b93a1")]) + dim, only=[], vo=True, look="SE_STAGE_DARK", over=[{"kind": "rarity", "text": "GREY", "color": "#b9c0cc", "f0": 2}], tail=12, sounds=[("click", 2, 2)])
S(pack_cam(13, 9.5), "c17", vfx=pack(pk, [(0, at_word("c17", "Green"), "#8b93a1"), (at_word("c17", "Green"), at_word("c17", "blue"), "#35c759"), (at_word("c17", "blue"), 999, "#2f8fff")]) + dim, only=[], vo=True, look="SE_STAGE_DARK",
  over=[{"kind": "rarity", "text": "GREEN", "color": "#5dff7a", "f0": at_word("c17", "Green"), "f1": at_word("c17", "blue")}, {"kind": "rarity", "text": "BLUE", "color": "#5ab4ff", "f0": at_word("c17", "blue")}], sounds=[("pop_c", at_word("c17", "Green"), 2), ("pop_b", at_word("c17", "blue"), 3), ("riser_burst", 30, -4)])
S(free((-114, 7, 193), (-108, 5.5, 180), (-112, 6.5, 190), (-108, 5.5, 180), fov=45, extent=24, need=5), "c18", vfx=pack(pk, [(0, 999, "#2f8fff")], spin=False) + dim,
  set_={"brian": {"pos": [-112, 181], "yaw": 45}, "josh": {"pos": [-103.5, 181], "yaw": -45}}, only=["brian", "josh"], look="SE_STAGE_DARK",
  faces={"brian": "nervous", "josh": "thinking"}, clips={"josh": "lookSides"}, sounds=[("clock_tick", 0, 2)], tail=22)
S(pack_cam(11, 8.5), "c19", vfx=pack(pk, [(0, 999, "#2f8fff")], shake_from=0, spin=False) + dim, only=[], vo=True, look="SE_STAGE_DARK",
  sounds=[("rumble", 0, -2), ("riser_fear", 0, -2)], frames=62, motion="off")

# =================================================================== BLOCK 4: the man in the pack
block = 4
scene("inNight", brian=A(-112.5, 182, 26, face="amazed"), josh=A(-116, 179, 30, face="surprised"), bert=A(-105.5, 179, -18, face="blank"))
track("action", T, T + 210, -10)
S(pack_cam(12, 9), "d01", vfx=pack(pk, [(0, 999, "#ffc53d")], shake_from=0, spin=False, show=[0, 44]) + [{"type": "seRays", "from": 40, "center": [-108, 6.4, 180], "size": 15, "color": "#ffc53d", "behind": 2, "strength": 0.4}, debris(34, (-108, 6, 180), count=50, size=0.5, power=0.8, colors=["#ffe58a", "#ffc53d", "#ffffff"], ground=1.43)],
  only=[], vo=True, over=[{"kind": "flash", "f0": 40, "f1": 70, "color": "#fff3c0"}], sounds=[("riser_burst", 0, 0), ("glass_rattle", 34, 0)], frames=62)
S(free((-108, 2.6, 193), (-108, 6.6, 178), (-108, 3.2, 190), (-108, 6.8, 178), fov=50, extent=40, need=6), "d02",
  vfx=[{"type": "seRays", "from": 0, "center": [-108, 6, 177], "size": 15, "color": "#ffc53d", "behind": 3, "strength": 0.45},
       confetti(0, (-108, 20, 178), (16, 5, 10), 320, ["#ffc53d", "#ffe58a", "#ffffff"]), smoke(0, (-108, 2, 178), spread=10, size=6, color="#ffd86a", opacity=0.55)],
  extra={"shadow": A(-108, 178, 0, face="blank")}, only=["shadow"], sounds=[("explosion", 0, -6), ("crowd_cheer", 6, -10)],
  over=[title("WHO IS IT?!", f0=20, color="#ffd23c", kind="number")])
poof = [smoke(0, (-105.5, 2, 179), spread=4, size=4, loop=False, life=30, count=14, opacity=0.4, color="#a8a0b4")]
bert_food = P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))
S(med("bert", yaw=-8, dist=11), "d03", vfx=poof + [bert_food], only=["bert"], vo=True, faces={"bert": "blank"}, clips={"bert": "lickCone"},
  over=[{"kind": "rarity", "text": "COMMON ACTOR", "color": "#b9c0cc", "sub": "Backlot Bert", "f0": 12}], sounds=[("gen_shock_sting", 0, -3), ("gen_sushi_munch", 22, 0)], tail=26)
S(two("josh", "brian", yaw=28, dist=10), "d04", only=["josh", "brian"], faces={"josh": "deadpan", "brian": "sad"}, tail=10)
S(cu("bert", yaw=-14, side=0.7), "d05", vfx=[bert_food], only=["bert"], faces={"bert": "blank"}, clips={"bert": "holdSmall"}, sounds=[("gen_sushi_munch", 36, -3)])
S(cu("josh", yaw=26, side=-0.7), "d06", only=["josh"], faces={"josh": "sad"}, tail=12, sounds=[("pop_soft", 20, 0)])
S(two("brian", "bert", yaw=6, dist=12), "d07", vfx=[bert_food], faces={"brian": "nervous"}, set_={"brian": {"pos": [-110, 180], "yaw": 40}})
S(cu("bert", yaw=-14), "d08", vfx=[bert_food], only=["bert"], faces={"bert": "deadpan"}, tail=8, sounds=[("click", 14, 0)])
S(cu("brian", yaw=32, side=-0.6), "d09", only=["brian"], faces={"brian": "worried"}, clips={"brian": "shrugOut"})
S(cu("bert", yaw=-10, dist=6.6), "d10", vfx=[bert_food], only=["bert"], faces={"bert": "dotSmile"}, clips={"bert": "lickCone"}, sounds=[("gen_sushi_munch", 18, 0)], tail=14)

# Kyle's legend
scene("outEve", kyle=A(-108, 262, 180, face="laugh"), brian=A(-108, 247, 0, face="sad"))
kworld = [sign_kyle()]
S(ots("brian", "kyle", side=2.2), "d11", vfx=kworld, faces={"kyle": "laugh"}, clips={"kyle": "pointUp"}, sounds=[("transition", 0, 0)])
REX = (-84, 262)
rex_light = [{"type": "seRays", "from": 0, "center": [REX[0], 6.6, REX[1] + 1.5], "size": 13, "color": "#ffc53d", "behind": 3, "strength": 0.36},
             confetti(-20, (REX[0], 17, REX[1]), (12, 5, 8), 260, ["#ffc53d", "#ffffff", "#ff5a50"])]
kyle_pack = pack((-108, 10.4, 262), [(0, 999, "#ffc53d")], scale=0.8, face=180)
reveal = at_word("d12", "Legendary")
d12_len = 4 + round(INFO["d12"]["dur"] * FPS) + 34
S(low("kyle", yaw=180, dist=12), "d12", vfx=kworld + kyle_pack + rex_light, set_={"rex": A(REX[0], REX[1], 180, face="cocky")}, only=["kyle", "rex"],
  faces={"kyle": "cocky"}, clips={"kyle": "armsUp", "rex": "proudUp"}, split=(reveal / d12_len, low("rex", yaw=180, dist=11)), tail=34,
  over=[{"kind": "flash", "f0": reveal, "f1": reveal + 14, "color": "#fff3c0"}, {"kind": "rarity", "text": "LEGENDARY", "color": "#ffc53d", "sub": "REX STARLING, movie star", "f0": reveal + 4}],
  sounds=[("riser", 0, -3), ("bell_pop", reveal, 3), ("crowd_cheer", reveal + 2, -8)], board={"fans": [30000, 1250000], "at": reveal + 10})
# what a legendary can do, against what Bert does
scene("outEve", rex=A(-108, 262, 180, face="cocky"))
glam = [sign_kyle(), confetti(-30, (-108, 17, 262), (14, 5, 8), 200, ["#ffc53d", "#ffffff"]),
        {"type": "seRays", "from": 0, "center": [-108, 6.6, 263], "size": 12, "color": "#ffc53d", "behind": 3, "strength": 0.28}]
M(med("rex", yaw=195, dist=11), 36, vfx=glam, clips={"rex": "wave"}, over=[title("ACTS", f0=4, color="#ffc53d", kind="number")], sounds=[("camera_shutter", 6, 0), ("bell_pop", 4, 0)])
M(low("rex", yaw=150, dist=9), 36, vfx=glam, clips={"rex": "proudUp"}, faces={"rex": "confident"}, over=[title("SINGS", f0=4, color="#ffc53d", kind="number")], sounds=[("camera_shutter", 6, 0), ("crowd_cheer", 0, -12)])
M(cu("rex", yaw=180, side=0.8), 36, vfx=glam, faces={"rex": "wink"}, over=[title("SPARKLES", f0=4, color="#ffc53d", kind="number")], sounds=[("bell_pop", 8, 3), ("camera_shutter", 16, 0)])
scene("inNight", bert=A(-105.5, 180, -10, face="blank"))
M(med("bert", yaw=-8, dist=11), 54, vfx=[P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))], clips={"bert": "lickCone"},
  over=[title("EATS", f0=6, color="#b9c0cc", kind="number")], sounds=[("gen_sushi_munch", 10, 0), ("gen_sushi_munch", 34, 0)])
scene("inNight", brian=A(-108, 180, 0, face="sad"), bert=A(-102.6, 178, -26, face="eyesClosedTalk"), nana=A(-113.5, 179, 24, face="worried"))
chair = [P(pos=[-102.6, 1.43, 178], rot=[0, -26, 0], items=[box((3.4, 0.4, 2.2), (0, 0.9, -0.3), "#8a5a2c"), box((3.4, 2.6, 0.4), (0, 2.2, -1.4), "#8a5a2c")])]
track("piano", T, T + 420, -13)
S(free((-113, 6.6, 191), (-105.5, 3.8, 179), (-111.5, 6.0, 188.5), (-105.5, 3.8, 179), fov=44, extent=24, need=5), "d13", vfx=chair, only=["brian", "bert"], vo=True,
  clips={"brian": "sitLookDown", "bert": "chairSit"}, faces={"brian": "sad", "bert": "eyesClosedTalk"}, sounds=[("snore", 30, -6), ("transition", 0, 0)], tail=14)
S(cu("brian", side=-0.5, yaw=10, dist=7.0, head=3.9), "d14", vfx=chair, only=["brian"], clips={"brian": "sitLookDown"}, faces={"brian": "sad"}, tail=16)
S(two("nana", "brian", yaw=6, dist=11), "d15", vfx=chair, only=["brian", "nana"], clips={"brian": "sitLookUp", "nana": "helpDown"}, faces={"nana": "happyArcs", "brian": "sad"}, tail=12)
S(cu("brian", side=0.4, yaw=-8, dist=6.8), "d16", only=["brian"], faces={"brian": [(0, "sad"), (30, "determined")]}, clips={"brian": "getUp"}, tail=14)
lamp = lambda f0, f1: P(pos=[-108, 0, 180], keys=[{"f": f0, "pos": [-108, 30, 180]}, {"f": f1, "pos": [-108, 7.6 if VERTICAL else 9.4, 180], "ease": "easeInCubic"}],
                        items=[cyl(3.2, 2.4, (0, 0, 0), "#2a2c33", metal=0.6), cyl(2.7, 0.2, (0, -1.25, 0), "#fff6c0", glow=2.2), box((0.3, 3, 0.3), (0, 2.4, 0), "#3a3c44")])
S(cu("josh", yaw=16, dist=7), "d17", only=["josh"], set_={"josh": A(-115, 182, 30, face="terror")}, clips={"josh": "pointUp"}, faces={"josh": "terror"}, sounds=[("riser_fear", 0, -5)], lead=1)
S(free((-108, 6.0, 206), (-108, 11, 180), (-108, 6.0, 202), (-108, 9, 180), fov=50, extent=40, need=4) if VERTICAL else
  free((-108, 3.0, 195), (-108, 18, 180), (-108, 4.5, 193), (-108, 9, 180), fov=50, extent=40, need=5), frames=34, vfx=[lamp(0, 34)], only=["brian"],
  faces={"brian": "terror"}, clips={"brian": "coverHead"}, sounds=[("whoosh_air", 4, 3)])
caught = P(pos=[-105.4, 9.0, 180], items=[cyl(3.2, 2.4, (0, 0, 0), "#2a2c33", metal=0.6, rot=[0, 0, 10]), cyl(2.7, 0.2, (0, -1.25, 0), "#fff6c0", glow=2.2)])
S(low("bert", yaw=-4, dist=10, side=1), "d18", vfx=[caught, smoke(0, (-105.4, 2, 180), spread=6, size=4, loop=False, life=30, count=14, opacity=0.4, color="#a8a0b4")], set_={"bert": A(-104.6, 180, -10, face="determined")},
  only=["bert", "brian"], clips={"bert": "holdUp", "brian": "coverHead"}, faces={"brian": "surprised"}, sounds=[("explosion", 0, -10), ("bell_pop", 2, 0)], tail=20,
  over=[{"kind": "flash", "f0": 0, "f1": 10}])
S(cu("bert", yaw=-4, dist=7.0, push=0.14), "d19", vfx=[caught], only=["bert"], faces={"bert": "confident"}, clips={"bert": "holdUp"}, tail=22,
  over=[{"kind": "name", "text": "BERT", "sub": "???", "f0": 4, "color": "#ffc53d"}])
track("action", T + 20, T + 300, -13)
S(cu("brian", yaw=16, dist=6.4, push=0.2), "d20", only=["brian"], set_={"brian": {"clips": None}}, faces={"brian": "amazed"}, tail=20,
  vfx=[confetti(8, (-108, 18, 178), (14, 5, 8), 160, ["#ffffff", "#ffe58a"])], sounds=[("pop_b", 8, 2), ("riser_burst", 20, -4)])

# =================================================================== BLOCK 5: the stunt genius
block = 5
scene("blvd", brian=A(-11, 168, 25, face="bigHappy"), bert=A(-9, 160, 90, face="blank"), josh=A(-15, 166, 45, face="amazed"))
S(low("bert", yaw=40, dist=9), "e01", only=["bert"], vo=True, faces={"bert": "blank"}, clips={"bert": "holdSmall"}, vfx=[P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))],
  over=[{"kind": "name", "text": "BERT", "sub": "retired stuntman", "f0": 20}], sounds=[("transition", 0, 0), ("whoosh_air", 4, 0)],
  split=(0.5, med("bert", yaw=70, dist=12)))
S(med("brian", yaw=40, dist=11), "e02", only=["brian", "josh"], faces={"brian": "determined"}, clips={"brian": "pointUp"})
S(cu("bert", yaw=55, side=0.6), "e03", only=["bert"], faces={"bert": "thinking"}, tail=10)
def jump(x0, x1, z, f0, f1, high=9.0, y=1.43, n=8):
    pts = [(0, (x0, z, y))]
    for i in range(n + 1):
        u = i / n
        pts.append((int(f0 + (f1 - f0) * u), (x0 + (x1 - x0) * u, z, y + high * 4 * u * (1 - u))))
    return pts
flip = lambda f0, f1, turns=1: {"pitchKeys": [{"f": f0, "v": 0}, {"f": f1, "v": 360 * turns, "ease": "easeInOutSine"}]}
jc = free((0, 7, 198), (0, 7, 160), (0, 8, 194), (0, 7.5, 160), fov=52, extent=40, need=10)
S(jc, frames=58, only=["bert", "brian", "josh"], set_={"brian": {"pos": [-13, 165], "yaw": 70}, "josh": {"pos": [-15, 168], "yaw": 80}},
  paths={"bert": jump(-9, 9, 160, 12, 46, 9.5)}, overrides={"bert": flip(14, 44, 1)}, clips={"bert": "flipTuck"}, faces={"brian": "amazed", "josh": "amazed"},
  sounds=[("whoosh_air", 12, 3), ("pop_b", 46, 2), ("crowd_cheer", 46, -8)], motion="off", over=[title("BACKFLIP!", f0=30)], board={"fans": [40000, 1250000], "at": 40})
S(cu("brian", yaw=60, dist=6.6, push=0.18), "e04", only=["brian"], faces={"brian": "terror"}, lead=1)
S(cu("bert", yaw=-70, side=-0.5), "e05", only=["bert"], set_={"bert": {"pos": [9, 160], "yaw": -80}}, faces={"bert": [(0, "deadpan"), (30, "wink")]}, tail=14)
the_limo = limo(2, 160, yaw=90)
S(free((-18, 9, 184), (2, 6, 160), (-14, 8, 180), (2, 6, 160), fov=52, extent=40, need=11), "e06", vfx=[the_limo], only=["brian"], vo=False, faces={"brian": "determined"}, clips={"brian": "pointUp"},
  extra={"brian": {"pos": [-9, 172], "yaw": 40}}, sounds=[("transition", 0, 0)])
S(free((2, 7, 196), (2, 7, 160), (2, 8, 192), (2, 7.5, 160), fov=52, extent=40, need=12), frames=54, vfx=[limo(2, 160, yaw=90)], only=["bert"],
  paths={"bert": jump(-13, 17, 160, 8, 44, 11)}, overrides={"bert": flip(10, 42, 2)}, clips={"bert": "flipTuck"}, motion="off",
  sounds=[("whoosh_air", 8, 3), ("whoosh_quick", 24, 3), ("pop_b", 44, 3)], over=[title("DOUBLE FLIP!", f0=26, color="#3fb2ff")], board={"fans": [62000, 1250000], "at": 40})
S(low("kyle", yaw=-30, dist=9), "e07", vfx=[limo(2, 160, yaw=90)], set_={"kyle": A(12, 171, -30, face="terror")}, only=["kyle"], clips={"kyle": "armsUp"}, faces={"kyle": "terror"}, lead=1, tail=10, sounds=[("gen_shock_sting", 0, -6)])
ride = [(0, (-24, 120, 8.0)), (20, (-12, 138, 5.0)), (44, (0, 160, 2.4)), (70, (10, 186, 2.4)), (96, (16, 204, 2.4))]
lid_keys = [{"f": f, "pos": [x, y - 0.15, z]} for f, (x, z, y) in ride]
lid = P(pos=[-24, 8, 120], keys=lid_keys, items=[cyl(4.2, 0.35, (0, 0, 0), "#aab2c0", metal=0.6), box((0.9, 0.3, 0.3), (0, -0.3, 0), "#3a3c44")])
S(free((10, 6, 196), (-6, 6, 146), (30, 9, 206), (10, 5, 180), fov=55, extent=50, need=8), "e08", vfx=[lid, {"type": "seDebris", "from": 44, "center": [0, 2.0, 160], "count": 60, "size": 0.35, "power": 0.6, "colors": ["#ffd23c", "#ff9a2a", "#ffffff"], "ground": 1.43}],
  only=["bert"], paths={"bert": [(f, (x, z, y)) for f, (x, z, y) in ride]}, clips={"bert": "lickCone"}, faces={"bert": "dotSmile"}, frames=98, vo=True,
  sounds=[("whoosh_air", 0, 2), ("whoosh_air", 40, 2), ("gen_sushi_munch", 60, 0), ("crowd_cheer", 70, -8)], over=[title("LID SURF!", f0=34, color="#5dff7a")])
S(free((60, 46, 250), (0, 2, 160), (30, 34, 222), (0, 3, 160), fov=55, extent=90, need=14), "e09",
  crowds=[{"palette": "choir", "count": 70, "area": [-16, 138, -7, 188], "cheer": 1, "facing": 90, "seed": 3}, {"palette": "water", "count": 70, "area": [7, 138, 16, 188], "cheer": 1, "facing": -90, "seed": 5}],
  only=["bert"], set_={"bert": {"pos": [0, 162], "yaw": 0, "clips": "armsUp"}}, vo=True, vfx=[confetti(-10, (0, 24, 162), (30, 8, 36), 420)],
  board={"fans": [70000, 1250000], "at": 40}, sounds=[("crowd_cheer", 0, -3), ("money", 40, 0), ("money", 90, 0), ("money", 135, 2), ("pop_b", 90, 0)])
hud.append({"f": T - 80, "fans": [115000, 1250000]})
hud.append({"f": T - 40, "fans": [165000, 1250000], "cash": 2000})

# shopping and level up
# lesson one: Brian tries
scene("blvd", bert=A(-7, 160, 60, face="blank"), brian=A(3, 162, 0, face="confident"), josh=A(9, 160, -40, face="worried"))
lesson = free((0, 8, 188), (0, 4.5, 161), (1, 7, 184), (0, 4.5, 161), fov=50, extent=36, need=9)
M(lesson, 36, clips={"brian": "nod", "bert": "holdSmall"}, vfx=[P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))],
  over=[title("LESSON 1", f0=2, color="#7ae8ae")], sounds=[("transition", 0, 0)])
M(lesson, 44, paths={"brian": jump(3, -2, 162, 6, 24, 3.0)}, overrides={"brian": {"pitchKeys": [{"f": 6, "v": 0}, {"f": 24, "v": 100, "ease": "easeInQuad"}]}}, clips={"brian": "dropFlail"},
  motion="off", vfx=[smoke(22, (-2, 2, 162), spread=6, size=4, loop=False, life=22)], sounds=[("whoosh_air", 6, 2), ("explosion", 24, -14), ("pop_c", 26, 0)], over=[title("FAIL #1", f0=24, color="#ff6a60", kind="number")])
M(lesson, 44, paths={"brian": jump(3, -3, 162, 6, 30, 7.0)}, overrides={"brian": {"pitchKeys": [{"f": 6, "v": 0}, {"f": 30, "v": 540, "ease": "linear"}]}}, clips={"brian": "flipTuck"},
  motion="off", vfx=[smoke(28, (-3, 2, 162), spread=6, size=4, loop=False, life=20)], faces={"brian": "terror"}, sounds=[("whoosh_air", 6, 3), ("explosion", 30, -14)], over=[title("FAIL #14", f0=30, color="#ff6a60", kind="number")])
M(cu("josh", yaw=-30, dist=7.0), 30, only=["josh"], faces={"josh": "shut"}, sounds=[("pop_soft", 0, 0)])
M(lesson, 46, paths={"brian": jump(5, -5, 162, 6, 34, 8.0)}, overrides={"brian": flip(8, 32, 1)}, clips={"brian": "flipTuck", "josh": "armsUp"}, motion="off",
  faces={"brian": "bigHappy", "josh": "amazed"}, sounds=[("whoosh_air", 6, 3), ("crowd_cheer", 34, -6), ("bell_pop", 34, 3)], over=[title("NAILED IT", f0=32, color="#5dff7a")])
# the stunts keep coming
scene("blvd", bert=A(-9, 160, 90, face="deadpan"), brian=A(-14, 186, 140, face="amazed"), josh=A(-11, 189, 150, face="amazed"))
ring = lambda x, z: P(pos=[x, 7.4, z], rot=[0, 52, 0], items=[{"shape": "torus", "size": [9, 0.9, 0.9], "pos": [0, 0, 0], "color": "#ff9a2a", "glow": 1.4}, cyl(0.6, 7, (0, -8, 0), "#3a3c44")])
M(free((-4, 8, 190), (0, 7, 160), (4, 9, 186), (0, 7.5, 160), fov=52, extent=40, need=10), 56, vfx=[ring(0, 160), fire(0, (0, 11.6, 160), width=1.6, height=1.8, count=28), fire(0, (-2.4, 10.2, 163.1), width=0.9, height=1.3, count=12), fire(0, (2.4, 10.2, 156.9), width=0.9, height=1.3, count=12), fire(0, (0, 2.4, 160), width=1.2, height=1.4, count=20)],
  only=["bert"], paths={"bert": jump(-13, 13, 160, 8, 44, 5.0)}, overrides={"bert": flip(10, 42, 1)}, clips={"bert": "flipTuck"}, motion="off",
  over=[title("FIRE RING!", f0=22, color="#ff9a2a")], sounds=[("fire", 0, -6), ("whoosh_air", 10, 3), ("crowd_cheer", 42, -7)])
M(cu("josh", yaw=150, dist=7.0), 30, only=["josh", "brian"], faces={"josh": "terror", "brian": "bigHappy"}, clips={"josh": "armsUp"}, sounds=[("pop_b", 0, 2)])
tower = [P(pos=[0, 1.43, 178], items=[box((5, 24, 5), (0, 12, 0), "#3b2a63"), box((7, 0.8, 7), (0, 24.4, 0), "#ffc53d", metal=0.5)]),
         P(pos=[0, 1.43, 160], items=[box((9, 2.2, 9), (0, 1.1, 0), "#e8506a"), box((8, 0.5, 8), (0, 2.4, 0), "#fbf7ec")])]
M(free((30, 16, 186), (0, 15, 172), (34, 8, 176), (0, 7, 162), fov=55, extent=60, need=14, ease="easeInQuad"), 66, vfx=tower + [smoke(46, (0, 4, 160), spread=8, size=5, loop=False, life=24, color="#fbf7ec"), debris(46, (0, 4.5, 160), count=70, size=0.45, colors=["#fbf7ec", "#e8506a"], ground=1.43)],
  only=["bert"], paths={"bert": [(0, (0, 178, 26.4)), (16, (0, 175, 30.0)), (46, (0, 160, 4.0))]}, overrides={"bert": {"pitchKeys": [{"f": 14, "v": 0}, {"f": 44, "v": 720, "ease": "linear"}]}}, clips={"bert": "flipTuck"}, motion="off",
  over=[title("HIGH DIVE!", f0=30, color="#3fb2ff")], sounds=[("riser", 0, -4), ("whoosh_air", 18, 3), ("explosion", 46, -10), ("crowd_cheer", 48, -5)])
parked = [limo(x, 160, yaw=0) for x in (-6.5, 0, 6.5)]
M(free((2, 10, 198), (0, 6, 160), (-2, 9, 192), (0, 6, 160), fov=55, extent=50, need=13), 62, vfx=parked, only=["bert"], paths={"bert": jump(-17, 18, 160, 8, 50, 9.0)},
  overrides={"bert": flip(12, 46, 1)}, clips={"bert": "flipTuck"}, motion="off", over=[title("3 LIMOS!", f0=28, color="#ff5ac8")], sounds=[("whoosh_air", 8, 3), ("crowd_cheer", 50, -7), ("pop_b", 50, 2)])
cannon = P(pos=[-13, 1.43, 160], items=[box((5, 1.6, 4), (0, 0.8, 0), "#8a5a2c"), cyl(3.4, 8, (1.4, 3.6, 0), "#2a2c33", metal=0.7, rot=[0, 0, -58]),
                                        cyl(2.4, 0.8, (-0.6, 1.2, 2.2), "#ffc53d", metal=0.6, rot=[90, 0, 0])])
M(free((3, 11, 200), (0, 8, 160), (7, 10, 194), (2, 7, 160), fov=55, extent=50, need=14), 66, vfx=[cannon, smoke(14, (-9, 7, 160), spread=4, size=5, loop=False, life=30, count=16, color="#d8d4dc"),
  debris(58, (15, 2.5, 160), count=40, size=0.35, colors=["#ffd23c", "#ff5ac8", "#3fb2ff"], ground=1.43)], only=["bert"],
  paths={"bert": [(0, (-11, 160, -6.0)), (13, (-11, 160, -6.0))] + jump(-10, 15, 160, 14, 58, 14.0, n=10)[1:]}, overrides={"bert": {"pitchKeys": [{"f": 14, "v": 70}, {"f": 58, "v": 360, "ease": "easeOutQuad"}]}},
  clips={"bert": "armsWide"}, motion="off", over=[title("CANNON!", f0=18, color="#ff9a2a")], sounds=[("riser", 0, -5), ("explosion", 14, -4), ("whoosh_air", 18, 2), ("crowd_cheer", 58, -6)])
M(low("bert", yaw=20, dist=9), 36, only=["bert"], extra={"bert": {"pos": [3, 160], "yaw": 20}}, faces={"bert": "wink"}, clips={"bert": "holdSmall"},
  vfx=[P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))], sounds=[("gen_sushi_munch", 10, 0)], board={"fans": [96000, 1250000], "at": 4})
scene("shop", brian=A(-196, -386, 0, y=0.92, face="bigHappy"), bert=A(-189.5, -387, -20, y=0.92, face="blank"), nana=A(-202, -387, 20, y=0.92, face="dotSmile"))
track("happy", T, T + 250, -12)
goods = P(pos=[-193, 4.0, -383], swing={"amp": [0, 35, 0], "period": 70}, parts=[{"model": "cinecam", "rot": [0, 180, 0], "lit": 0.2}])
stands = P(parts=[{"pos": [-200.5 + 0, 0.92, -392], "items": [cyl(0.4, 8, (0, 4, 0), "#3a3c44"), box((2.4, 1.6, 1), (0, 8.4, 0), "#2a2c33"), card(2, 1.3, (0, 8.4, 0.52), "", "#fff6c0")]},
                  {"pos": [-189, 0.92, -392], "items": [cyl(0.4, 8, (0, 4, 0), "#3a3c44"), box((2.4, 1.6, 1), (0, 8.4, 0), "#2a2c33"), card(2, 1.3, (0, 8.4, 0.52), "", "#fff6c0")]}])
S(free((-182, 12, -362), (-196, 7, -392), (-190, 9, -368), (-196, 6, -390), fov=52, extent=40, need=8), "e10", vfx=[goods, stands], vo=True, clips={"brian": "cheerLoop"},
  sounds=[("transition", 0, 0), ("money", 30, 0), ("pop_b", 58, 0), ("pop_c", 84, 0)],
  over=[title("NEW CAMERA", f0=30, f1=56, kind="number"), title("NEW LIGHTS", f0=58, f1=82, kind="number", color="#ffd23c"), title("NEW ROOF", f0=84, f1=120, kind="number", color="#7ae8ff")],
  board={"cash": 120, "at": 40})
tried = lambda n: [{"kind": "name", "text": n, "color": "#ffd23c"}]
M(cu("brian", yaw=0, dist=8.4, head=5.2, push=0.12), 30, vfx=[cowboy_hat("brian")], only=["brian"], faces={"brian": "cocky"}, over=tried("COWBOY?"), sounds=[("pop_b", 0, 2), ("camera_shutter", 6, 0)])
M(cu("bert", yaw=-20, dist=8.4, head=5.2, push=0.12), 30, vfx=[space_helmet("bert")], only=["bert"], faces={"bert": "blank"}, over=tried("ASTRONAUT?"), sounds=[("pop_c", 0, 2), ("camera_shutter", 6, 0)])
M(med("brian", yaw=0, dist=11), 32, vfx=[helmet("brian"), armor("brian")], only=["brian"], faces={"brian": "determined"}, clips={"brian": "fists"}, over=tried("KNIGHT?"), sounds=[("pop_b", 0, 4), ("camera_shutter", 6, 0)])
M(med("bert", yaw=-20, dist=14.5, head=4.9), 40, vfx=princess("bert", wide=1.45, front=0.9), only=["bert"], faces={"bert": "deadpan"}, over=tried("PRINCESS?") + [title("NOPE", f0=16, color="#ff6a60", kind="number")],
  sounds=[("pop_c", 0, 4), ("camera_shutter", 6, 0), ("gen_shock_sting", 16, -8)])
curtain = P(pos=[-202, 0.92, -389.6], items=[box((0.3, 6, 3), (-1.6, 3, 0), "#e8506a"), box((0.3, 6, 3), (1.6, 3, 0), "#e8506a"), box((3.6, 0.4, 0.4), (0, 6.2, 0), "#8a5a2c")])
S(med("nana", yaw=26, dist=11), "e11", vfx=[curtain], only=["nana"], faces={"nana": "happyArcs"}, clips={"nana": "reachForward"}, tail=10, sounds=[("pop_soft", 4, 0)])
scene("out", brian=A(-108, 232, 0, y=0.9, face="bigHappy"), josh=A(-113, 231, 14, y=0.9, face="happyArcs"), bert=A(-102.6, 231, -14, y=0.9, face="blank"))
new_door = P(items=[card(6, 1.9, (-108, 14.2, 220.2), "BRIAN STUDIOS ★", "#521179", "#fcaa00", "#fcaa00"), box((7, 8.6, 0.3), (-108, 5.2, 219.5), "#521179"), box((0.5, 0.5, 0.3), (-105.6, 5, 219.8), "#ffc53d", metal=0.7)])
lvl = [new_door, sign_kyle(), confetti(6, (-108, 20, 230), (20, 6, 10), 300, ["#fcaa00", "#8a2ac9", "#ffffff"])]
S(free((-96, 8, 258), (-108, 9, 224), (-103, 7, 248), (-108, 8, 224), fov=50, extent=45, need=8), "e12", vfx=lvl, clips={"brian": "armsUp", "josh": "cheerLoop", "bert": "wave"},
  over=[title("LEVEL 1!", f0=6, color="#7ae8ff")], sounds=[("transition", 0, 0), ("bell_pop", 6, 3), ("crowd_cheer", 10, -8), ("door_creak", 40, -2)], board={"level": 1, "at": 8}, tail=18)
spy = lambda: P(items=[box((0.1, 0.1, 0.1), (0, -50, 0))])
track("suspense", T, T + 210, -12)
S(cu("kyle", yaw=186, side=1.0, dist=7.0, push=0.14), "e13", vfx=[new_door, sign_kyle()], set_={"kyle": A(-108, 252, 186, face="suspicious")}, only=["kyle"], faces={"kyle": [(0, "smug"), (50, "suspicious")]},
  look="SE_SUNSET", sounds=[("riser_fear", 20, -5)], tail=16)
roof_y = 54.6
S(free((-100, 55, 240), (-108, 57.2, 200), (-105, 57, 228), (-108, 58, 200), fov=34, extent=36, need=5), frames=52, vfx=[new_door], only=["intern"],
  set_={"intern": A(-108, 200.5, 0, y=roof_y, face="suspicious")}, look="SE_SUNSET", clips={"intern": "rest"}, sounds=[("gen_shock_sting", 6, -4), ("whoosh_quick", 30, 2)],
  over=[title("?!", f0=18, color="#ff6a60")])

# =================================================================== BLOCK 6: the Shadow Intern
block = 6
scene("out", brian=A(-108, 232, 0, y=0.9, face="bigHappy"), intern=A(-122, 236, 90, y=1.43, face="smug"), bert=A(-102.6, 231, -14, y=0.9, face="blank"))
cam_in_hand = P(on="hands", handOf="intern", hands="R", at=[0, 0.35, 0], model="cinecam_2", scale=0.6)
track("action", T, T + 900, -11)
S(free((-108, 8, 252), (-108, 5, 232), (-108, 7.5, 249), (-108, 5, 232), fov=52, extent=40, need=9), "f01", vfx=[cam_in_hand, new_door, smoke(12, (-108, 2, 232), spread=4, size=4, loop=False, life=26)],
  only=["intern", "brian", "bert"], paths={"intern": [(0, (-126, 236, 1.43)), (14, (-108, 235, 1.43)), (30, (-92, 236, 1.43))]}, clips={"intern": "runLeaning", "brian": "reachForward"},
  faces={"brian": "surprised"}, frames=36, sounds=[("whoosh_air", 0, 3), ("pop_b", 12, 3)], motion="off")
S(cu("brian", yaw=20, dist=6.6, push=0.2), "f02", only=["brian"], faces={"brian": "terror"}, clips={"brian": "reachOut"}, lead=1, sounds=[("gen_shock_sting", 0, -5)])
pose_cam = P(on="hands", handOf="intern", hands="R", at=[0, 0.5, 0], model="cinecam_2", scale=0.6)
scene("plaza", intern=A(0, 34, 0, y=2.35, face="cocky"))
S(low("intern", yaw=0, dist=9), "f03", vfx=[pose_cam, smoke(0, (0, 2, 34), spread=6, size=5, color="#2a2438"), confetti(60, (0, 16, 34), (10, 4, 6), 90, ["#c4232b", "#17181f"])],
  clips={"intern": [(0, "armsWide"), (30, "holdUp")]}, over=[{"kind": "name", "text": "SHADOW INTERN", "sub": "silent. deadly. unpaid.", "f0": 30, "color": "#ff6a60"}],
  sounds=[("transition", 0, 0), ("pop_b", 30, 0), ("pop_c", 80, 0), ("pop_b", 110, 0)], split=(0.55, cu("intern", yaw=14, side=0.8)), tail=10)
chase = lambda x, z0, z1, L: [(0, (x, z0)), (L, (x, z1))]
runner_cam = lambda x, z, y, back, side: free((x + side, y + 6, z - back), (x, y + 3.5, z + 6), (x + side * 0.6, y + 6, z - back + 22), (x, y + 3.5, z + 30), fov=55, extent=45, need=7, ease="linear")
S(runner_cam(0, 30, 2.35, -34, 9), "f04", vfx=[P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)], only=["intern", "brian", "josh"],
  set_={"brian": A(-1.6, 36, 0, y=2.35, face="grittedAngry"), "josh": A(1.8, 33, 0, y=2.35, face="determined")},
  paths={"intern": chase(0, 46, 76, 36), "brian": chase(-2, 34, 64, 36), "josh": chase(2.4, 30, 60, 36)}, clips={"intern": "runLeaning", "brian": "runLeaning", "josh": "runLeaning"}, frames=36, motion="off",
  sounds=[("whoosh_short", 0, 2)])
S(free((9, 6, 72), (0, 6, 62), (10, 6, 86), (0, 6, 76), fov=48, extent=30, need=5), "f05", vfx=[P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)], only=["intern"],
  paths={"intern": chase(0, 62, 82, 70)}, clips={"intern": "runLeaning"}, faces={"intern": "cocky"}, motion="off")
S(cu("brian", yaw=180, side=0.8, dist=7.5), "f06", only=["brian"], paths={"brian": chase(0, 70, 66, 60)}, clips={"brian": "runLeaning"}, faces={"brian": "grittedAngry"},
  extra={"brian": {"pos": [0, 70], "yaw": 180}}, lead=1)
S(cu("intern", yaw=8, dist=6.6, push=0.18), "f07", only=["intern"], set_={"intern": {"pos": [0, 70], "yaw": 0}}, faces={"intern": "crying"}, clips={"intern": "cryFists"},
  vfx=[{"type": "tears", "headOf": "intern"}], sounds=[("gen_toddler_wail", 0, -18), ("pop_soft", 2, 0)], tail=12)
# round the fountain, past the shop
scene("plaza", intern=A(-16, 30, 90, y=2.35, face="cocky"), brian=A(-24, 30, 90, y=2.35, face="grittedAngry"), bert=A(-30, 33, 90, y=2.35, face="blank"))
M(free((0, 22, 66), (0, 6, 22), (8, 16, 56), (6, 6, 20), fov=55, extent=60, need=16, ease="linear"), 60, vfx=[P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)],
  paths={"intern": [(0, (-26, 30)), (30, (0, 30)), (60, (20, 14))], "brian": [(0, (-34, 30)), (30, (-9, 30)), (60, (12, 20))], "bert": [(0, (-42, 34)), (60, (2, 24))]},
  clips={"intern": "runLeaning", "brian": "runLeaning", "bert": "walk"}, motion="off", sounds=[("whoosh_short", 0, 2), ("whoosh_short", 30, 0)])
M(med("bert", yaw=90, dist=12), 42, only=["bert"], vfx=[P(on="hands", handOf="bert", hands="R", items=sandwich((0, 0.2, 0.3)))], extra={"bert": {"pos": [-6, 34], "yaw": 90}},
  clips={"bert": "lickCone"}, over=[title("STILL WALKING", f0=4, kind="number", color="#ffffff")], sounds=[("gen_sushi_munch", 12, 0)])
scene("plaza", intern=A(-4, 44, 0, y=2.35, face="wink"), brian=A(-4, 26, 0, y=2.35, face="grittedAngry"))
M(free((7, 3.4, 76), (-4, 6, 50), (7, 3.4, 92), (-4, 6, 66), fov=55, extent=40, need=10, ease="linear"), 54, only=["intern", "brian"], vfx=[P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)],
  paths={"intern": [(0, (-4, 44)), (54, (-4, 70))], "brian": [(0, (-4, 30)), (54, (-4, 60))]}, clips={"intern": "runLeaning", "brian": "runLeaning"}, motion="off",
  over=[title("TOO SLOW", f0=8, kind="number", color="#ff6a60")], sounds=[("whoosh_short", 0, 2), ("whoosh_short", 24, 0), ("pop_c", 8, 0)])
scene("shop", intern=A(-196, -388, 90, y=0.92, face="smug"), brian=A(-212, -388, 90, y=0.92, face="determined"))
M(free((-168, 7, -366), (-196, 5, -392), (-206, 7, -368), (-198, 5, -392), fov=55, extent=45, need=12, ease="linear"), 54, vfx=[P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)],
  paths={"intern": [(0, (-216, -386)), (54, (-178, -386))], "brian": [(0, (-226, -386)), (54, (-188, -386))]}, clips={"intern": "runLeaning", "brian": "runLeaning"}, motion="off",
  sounds=[("whoosh_air", 0, 0), ("whoosh_air", 26, 0)], over=[title("SHOP", f0=4, f1=40, kind="number", color="#7ae8ff")])
cart = lambda f1: P(pos=[-214, 0.92, -388], keys=[{"f": 0, "pos": [-214, 0.92, -388]}, {"f": f1, "pos": [-176, 0.92, -388]}],
                    items=[box((5, 2.4, 3.6), (0, 2.2, 0), "#8b93a1", metal=0.6)] + [cyl(1.4, 0.5, (dx, 0.7, dz), "#141418", rot=[90, 0, 0]) for dx in (-1.8, 1.8) for dz in (-2, 2)])
M(free((-184, 5, -368), (-196, 4, -390), (-176, 5, -370), (-188, 4, -390), fov=52, extent=36, need=9), 46, vfx=[cart(46)], only=["brian"],
  paths={"brian": [(0, (-214, -388, 4.3)), (46, (-176, -388, 4.3))]}, clips={"brian": "windLean"}, faces={"brian": "terror"}, motion="off",
  sounds=[("rumble", 0, -6), ("whoosh_air", 8, 2)], over=[title("SHORTCUT!", f0=8, color="#5dff7a")])
# through the western street
scene("west", intern=A(385, -2, 90, y=1.85, face="smug"), brian=A(370, -2, 90, y=1.85, face="determined"), josh=A(366, 1, 90, y=1.85, face="nervous"), bert=A(361, -3, 90, y=1.85, face="blank"))
run_w = lambda L: {"intern": [(0, (372, -2)), (L, (415, -2))], "brian": [(0, (362, -2)), (L, (405, -2))], "josh": [(0, (358, 1.5)), (L, (401, 1.5))], "bert": [(0, (354, -5)), (L, (397, -5))]}
hats = [cowboy_hat("brian"), cowboy_hat("josh"), cowboy_hat("bert")]
S(free((398, 8, 3), (375, 5, -1), (436, 8, 3), (413, 5, -1), fov=55, extent=50, need=10, ease="linear"), "f08", vfx=hats + [P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6),
  smoke(0, (380, 2, -2), spread=26, size=4, color="#d8b27a", opacity=0.45)], paths=run_w(110), clips={"intern": "runLeaning", "brian": "runLeaning", "josh": "runLeaning", "bert": "walk"}, vo=True, motion="off",
  over=[title("WESTERN SET", f0=4, f1=60, color="#ffb02a")], sounds=[("transition", 0, 0), ("pop_b", 4, 0), ("whoosh_air", 40, 0)], frames=110)
still = {"brian": {"pos": [384, -2], "yaw": 20}, "bert": {"pos": [388.5, -2.5], "yaw": -20}, "intern": {"pos": [392, 6], "yaw": -120}, "josh": {"pos": [379, -3], "yaw": 30}}
S(cu("brian", yaw=14, dist=7.6, head=5.4), "f09", vfx=[cowboy_hat("brian")], only=["brian"], set_=still, faces={"brian": "embarrassed"}, clips={"brian": "shrugOut"}, tail=10, sounds=[("bell_pop", 0, 0)])
S(two("brian", "bert", yaw=0, dist=12, head=5.2), "f10", vfx=[cowboy_hat("brian"), cowboy_hat("bert")], only=["brian", "bert"], faces={"bert": "wink"}, tail=12)
S(low("intern", yaw=-50, dist=9), "f11", vfx=[cowboy_hat("intern"), P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)], only=["intern"], faces={"intern": "laugh"}, clips={"intern": "holdUp"}, sounds=[("whoosh_quick", 40, 2)])
# Brian's trap
scene("west", brian=A(378, 6, 100, y=1.85, face="smug"), josh=A(377, -5, 80, y=1.85, face="smug"), intern=A(410, 1, -90, y=1.85, face="cocky"), bert=A(414, -4, -80, y=1.85, face="blank"))
def rope(a, b, sag=0.5, n=34):
    return [ball(0.16, tuple(a[i] + (b[i] - a[i]) * k / n - (sag * 4 * (k / n) * (1 - k / n) if i == 1 else 0) for i in range(3)), "#f0d58a") for k in range(n + 1)]
HAND = (379.6, 5.0, 5.8)
def trap(fall=None, full=False):
    """a giant box hung over a sandwich, the rope in Brian's hand; `fall`: the frame it drops; `full`: already down"""
    low_, high = 1.85, 9.8
    wood = "#8a5a2c"
    gantry = [box((0.8, 15, 0.8), (392, 9.3, -3.6), wood), box((0.8, 15, 0.8), (392, 9.3, 5.6), wood), box((0.9, 0.9, 10.2), (392, 16.8, 1), wood)]
    crate = {"pos": [392, low_ if full else high, 1], "items": [box((5.2, 6.0, 5.2), (0, 3.0, 0), "#b9894f"), box((5.3, 0.4, 5.3), (0, 5.9, 0), "#9a6e3a"),
                                                              card(3.6, 1.5, (-2.66, 3.6, 0), "TRAP", "#fbf7ec", "#b02a22", "#b02a22", rot=(0, -90, 0))]}
    if fall is not None:
        crate["keys"] = [{"f": 0, "pos": [392, high, 1]}, {"f": fall, "pos": [392, high, 1]}, {"f": fall + 8, "pos": [392, low_, 1], "ease": "easeInCubic"}]
    top = low_ + 6 if full else high + 6
    hang = {"pos": [392, 16.4, 1], "items": [cyl(0.16, 16.4 - top, (0, -(16.4 - top) / 2, 0), "#f0d58a")]}
    if fall is not None:
        hang = {"pos": [392, 16.4, 1], "parts": [{"show": [0, fall + 4], "items": hang["items"]}, {"show": [fall + 4, 100000], "items": [cyl(0.16, 8.55, (0, -4.3, 0), "#f0d58a")]}]}
    bait = [] if full else [{"pos": [392, 1.95, 1], "show": [0, 100000 if fall is None else fall + 8], "items": [cyl(2.0, 0.14, (0, 0, 0), "#e8e8ee")] + sandwich((0, 0.25, 0))}]
    return P(parts=[{"items": gantry}, crate, hang, {"items": rope((392, 16.4, 1), HAND, 1.2)}] + bait)
tc = free((360, 12, 3), (388, 7.2, 1.5), (364, 11, 3), (389, 6.8, 1.5), fov=50, extent=40, need=10)
bait_tag = P(pos=[391.4, 5.6, 1], bob={"amp": [0, 0.25, 0], "period": 28}, items=[card(2.6, 1.0, (0, 0, 0), "BAIT", "#ffd23c", "#2a1a0c", "#2a1a0c", rot=(0, -90, 0)),
                                                                              card(0.9, 0.9, (0, -1.0, 0), "▼", None, "#ffd23c", rot=(0, -90, 0))])
S(tc, "f11b", vfx=[trap(), bait_tag], only=["brian", "josh"], clips={"brian": "holdSmall"}, faces={"brian": "confident", "josh": "thinking"},
  over=[title("THE TRAP", f0=4, f1=60, color="#ffd23c")], sounds=[("transition", 0, 0), ("pop_b", 34, 0)])
M(tc, 40, vfx=[trap()], only=["brian", "josh", "intern"], clips={"brian": "holdSmall", "intern": "walk"}, faces={"brian": "smug"},
  paths={"intern": [(0, (412, 4)), (40, (400, 3))]}, sounds=[("clock_tick", 0, 3), ("riser_fear", 0, -6)], over=[title("INCOMING..." if VERTICAL else "HERE HE COMES...", f0=4, color="#ffffff", kind="number")])
M(tc, 54, vfx=[trap(30), smoke(38, (392, 2.4, 1), spread=8, size=4, loop=False, life=24)], only=["brian", "josh", "bert", "intern"],
  extra={"intern": {"pos": [400, 3], "yaw": -90}}, paths={"bert": [(0, (392, -12)), (26, (392, 1))]},
  clips={"brian": [(0, "holdSmall"), (28, "armsUp")], "bert": "walk", "josh": [(28, "armsUp")], "intern": "rest"}, faces={"brian": [(0, "amazed"), (30, "bigHappy")], "josh": "surprised", "intern": "surprised"},
  sounds=[("whoosh_air", 28, 4), ("explosion", 38, -8), ("crowd_cheer", 40, -14), ("click", 28, 4)], motion="off")
peek = P(pos=[389.3, 5.0, 1], items=[card(2.6, 0.9, (0, 0, 0), "◉  ◉", "#141008", "#ffffff", rot=(0, -90, 0))])
S(free((376, 6.4, 0), (391, 4.8, 1), (378.5, 6.0, 0.5), (391, 4.8, 1), fov=42, extent=26, need=5), "f11c", vfx=[trap(full=True), peek], only=[], vo=True,
  split=(0.5, cu("brian", yaw=-60, dist=7.4, head=5.0)), faces={"brian": "deadpan"}, tail=14,
  over=[title("...BERT", f0=16, f1=60, color="#ff6a60", kind="number")], sounds=[("gen_sushi_munch", 10, 2), ("pop_c", 30, 0)])
M(cu("intern", yaw=-60, dist=7.6), 30, only=["intern"], extra={"intern": {"pos": [400, 3], "yaw": -90}}, faces={"intern": "laugh"}, clips={"intern": "wave"}, sounds=[("pop_c", 0, 3)],
  over=[title("HA HA!", f0=2, color="#ff6a60", kind="number")])
# the castle set
scene("west", brian=A(385, 34, 0, y=1.85, face="surprised"), josh=A(391, 34, -10, y=1.85, face="surprised"), intern=A(374, 30, 30, y=1.85, face="cocky"), bert=A(399, 33, -20, y=1.85, face="blank"))
the_castle = lambda f=None, hit=None: castle(385, 22, fall_at=f)
S(free((385, 7, 62), (385, 9, 30), (385, 7.5, 54), (385, 8, 30), fov=52, extent=50, need=9), "f12", vfx=[the_castle(), brace(), armor("brian"), helmet("brian")] + princess("josh"), only=["brian", "josh"],
  faces={"brian": "terror", "josh": "deadpan"}, clips={"brian": "shrugOut"}, over=[title("CASTLE SET", f0=2, f1=40, color="#ff77c8")], sounds=[("transition", 0, 0), ("bell_pop", 2, 2)])
S(cu("josh", yaw=-8, dist=9, head=5.2), "f13", vfx=[the_castle(), brace()] + princess("josh"), only=["josh"], faces={"josh": "terror"}, clips={"josh": "shrugOut"}, sounds=[("pop_b", 0, 0)])
S(free((366, 7, 50), (379, 4.8, 27), (367, 6.6, 46), (380, 4.8, 27), fov=48, extent=36, need=6), "f14", vfx=[the_castle(), brace(34), P(on="hands", handOf="intern", hands="R", model="cinecam_2", scale=0.6)], only=["intern"],
  paths={"intern": [(0, (372, 36)), (34, (379.6, 29)), (52, (390, 27))]}, clips={"intern": "runLeaning"}, frames=58, motion="off",
  sounds=[("whoosh_air", 0, 2), ("explosion", 34, -14), ("door_creak", 38, 3)], over=[title("CRACK!", f0=36, color="#ff6a60", kind="number")])
S(cu("bert", yaw=-20, side=0.5), "f15", vfx=[the_castle(), brace(-20)], only=["bert"], faces={"bert": "deadpan"}, tail=8)
S(cu("brian", yaw=0, dist=7.4, head=5.3, push=0.2), "f16", vfx=[the_castle(), brace(-20), helmet("brian"), armor("brian")], only=["brian"], faces={"brian": "terror"}, sounds=[("riser", 0, -3), ("rumble", 20, -6)], tail=10)
S(free((385, 8, 66), (385, 8, 22), (385, 9, 60), (385, 6, 24), fov=52, extent=55, need=14, shake=shake(10, 60, 1.6)), frames=70, vfx=[brace(-20), the_castle(8),
  smoke(34, (385, 2, 30), spread=26, size=12, loop=False, life=50, count=36), debris(30, (385, 4, 30), count=90, size=1.0, colors=["#a9a3b8", "#b0303a", "#b9894f"], ground=1.85)], only=["brian", "josh"],
  faces={"brian": "terror", "josh": "terror"}, clips={"brian": "coverHead", "josh": "coverHead"}, sounds=[("explosion", 30, -3), ("rockslide", 28, 0)], motion="off")

# =================================================================== BLOCK 7: the choice
block = 7
BEAM = [box((16, 1.0, 2.2), (0, 0, 0), "#8a5a2c")]
scaffold = P(parts=[{"pos": [373, 13, 30], "items": BEAM + [box((1, 13, 1), (-7, -6.5, 0), "#6a4420")]}, {"pos": [398, 13, 30], "items": BEAM + [box((1, 13, 1), (7, -6.5, 0), "#6a4420")]}])
cam_edge = lambda fall=None: P(pos=[391, 14.3, 30], swing=None if fall else {"amp": [0, 0, 13], "period": 26},
                              **({"keys": [{"f": fall, "pos": [391, 14.3, 30], "rot": [0, 0, 0]}, {"f": fall + 20, "pos": [389, 2.6, 30], "rot": [40, 80, 150], "ease": "easeInCubic"}]} if fall else {}),
                              model="cinecam_2", scale=0.85)
scene("west", brian=A(385.5, 36, 0, y=1.85, face="worried"), bert=A(380, 30, 0, y=6.9, face="blank", clips="dangle"), josh=A(391, 37, -12, y=1.85, face="worried"), nana=A(378, 37, 16, y=1.85, face="dotSmile"))
ruin = [castle(385, 6, fall_at=-60), scaffold, smoke(0, (385, 2, 24), spread=30, size=6, opacity=0.35)]
track("suspense", T, T + 260, -10)
S(free((385.5, 9, 70), (385.5, 10, 30), (385.5, 9.5, 62), (385.5, 10, 30), fov=52, extent=50, need=10), "g01", vfx=ruin + [cam_edge()], only=["brian", "bert"],
  faces={"brian": "nervous"}, clips={"brian": "lookSides"}, sounds=[("transition", 0, 0), ("riser_fear", 0, -4)])
S(free((377, 11, 46), (380, 11, 30), (378.5, 12, 42), (380, 12, 30), fov=45, extent=30, need=5), "g02", vfx=ruin, only=["bert"], vo=True, faces={"bert": "nervous"},
  over=[title("2 FINGERS", f0=44, color="#ff6a60", kind="number")], sounds=[("clock_tick", 0, 0), ("door_creak", 40, 2)])
S(free((394, 14, 46), (391, 14, 30), (392.5, 14.5, 41), (391, 14.4, 30), fov=42, extent=26, need=4), "g03", vfx=ruin + [cam_edge()], only=[], vo=True,
  over=[{"kind": "choice", "f0": at_word("g03", "only") - 6}], sounds=[("clock_tick", 0, 2), ("pop_soft", at_word("g03", "only") - 6, 3)])
# every stunt inside that camera
replay("e01", "e09", 30, "INSIDE THE CAMERA")
S(cu("bert", yaw=6, dist=8.5, head=4.6), "g04", vfx=ruin, only=["bert"], faces={"bert": "determined"}, tail=10)
S(cu("brian", yaw=0, dist=6.6), "g05", vfx=ruin, only=["brian"], faces={"brian": "surprised"}, lead=1)
S(cu("bert", yaw=-6, side=-0.6, dist=8.0, head=4.6), "g06", vfx=ruin, only=["bert"], faces={"bert": "sad"}, tail=16)
S(free((398, 6, 52), (386, 9, 31), (392, 5, 48), (386, 9, 31), fov=50, extent=40, need=8), "g07", vfx=ruin + [cam_edge()], only=["brian", "bert"], vo=True,
  faces={"brian": [(0, "worried"), (90, "sad")]}, sounds=[("clock_tick", 0, 3), ("riser", 90, -3)], tail=10,
  split=(0.55, cu("brian", yaw=8, dist=6.4, push=0.16)))
S(low("brian", yaw=-8, dist=8), "g08", vfx=ruin, only=["brian"], faces={"brian": "determined"}, clips={"brian": "fists"}, sounds=[("bell_pop", 6, -3)], tail=14)
track("action", T, T + 80, -10)
S(free((372, 8, 60), (383, 9, 30), (374, 8, 56), (384, 8, 30), fov=52, extent=45, need=10, shake=shake(34, 60, 1.4)), frames=72, vfx=ruin + [cam_edge(22), debris(42, (389, 2.6, 30), count=60, size=0.55,
  colors=["#2c2e36", "#6fc7ff", "#c4c8d4"], ground=1.85)], only=["brian", "bert"], paths={"brian": [(0, (385.5, 36, 1.85)), (20, (382.5, 33, 7.0)), (40, (380, 31, 7.4))]},
  clips={"brian": "leapDive"}, faces={"brian": "grittedAngry", "bert": "surprised"}, sounds=[("whoosh_air", 0, 3), ("glass_rattle", 42, 4), ("explosion", 42, -8)], motion="off")
M(free((404, 9, 52), (387, 9, 32), (401, 10, 47), (387, 8, 31), fov=44, extent=34, need=7), 78, vfx=ruin + [cam_edge(36)], only=["brian", "bert"],
  paths={"brian": [(0, (384, 34, 3.4)), (30, (383, 33, 7.2)), (78, (380.5, 31, 7.6))]}, clips={"brian": "leapDive"}, faces={"brian": "grittedAngry", "bert": "surprised"},
  over=[{"kind": "name", "text": "SLOW MOTION", "color": "#7ae8ff"}], sounds=[("whoosh_air", 0, -4), ("clock_tick", 10, 2), ("riser_fear", 0, -4)], motion="off")
broken = [P(pos=[389, 2.6, 30], rot=[20, 70, 100], model="cinecam_2", scale=0.75), smoke(0, (389, 2.5, 30), spread=2, size=3, color="#4a4650"), scaffold]
track("piano", T, T + 300, -12)
S(med("brian", yaw=0, dist=11, head=4.2), "g09", vfx=broken, set_={"brian": A(386.5, 34, 6, y=1.85, face="sad"), "bert": A(381.5, 34, 14, y=1.85, face="sad", clips=None)},
  only=["brian", "bert"], clips={"brian": "sitFloor"}, tail=26)
S(two("josh", "brian", yaw=-4, dist=10, head=4.6), "g10", vfx=broken, only=["brian", "josh"], clips={"brian": "sitFloor", "josh": "handRight"}, faces={"josh": "sad", "brian": "sad"}, tail=12)
S(cu("nana", yaw=12, dist=7.6), "g11", overrides={"nana": {"prop": "phone"}}, vfx=broken, only=["nana"], faces={"nana": "nervous"}, clips={"nana": "showPhone"}, tail=12, sounds=[("pop_soft_in", 4, 0)])
S(cu("brian", yaw=-14, dist=6.6, head=4.85), "g12", set_={"brian": {"clips": None}}, vfx=broken, only=["brian"], faces={"brian": "blank"}, tail=8)
S(free((379.5, 6.4, 46), (378, 5.6, 37), (379, 6.2, 43.5), (378, 5.6, 37), fov=36, extent=16, need=2.0), "g13", vfx=broken, only=["nana"], faces={"nana": "happyArcs"},
  clips={"nana": "showPhone"}, overrides={"nana": {"prop": "phone"}}, over=[{"kind": "live", "text": "2,143,908", "f0": 60}], sounds=[("riser_burst", 40, -2)], tail=10)
track("happy", T, T + 400, -10)
S(med("josh", yaw=-12, dist=11), "g14", vfx=broken + [confetti(46, (385, 18, 34), (22, 6, 12), 320)], only=["josh", "brian"], faces={"josh": "amazed", "brian": "amazed"}, clips={"josh": "filmPhone"},
  over=[{"kind": "live", "text": "2,306,551"}, title("2,000,000", "live", f0=44, color="#5dff7a", kind="number")], sounds=[("bell_pop", 44, 3), ("crowd_cheer", 50, -5)],
  board={"fans": [400000, 1250000], "at": 60}, tail=34)
S(cu("intern", yaw=-24, side=0.6), "g15", only=["intern"], set_={"intern": A(394, 36, -24, y=1.85, face="worried")}, vfx=[confetti(-30, (394, 16, 36), (8, 4, 6), 90)], faces={"intern": "worried"},
  clips={"intern": "handUpQuick"}, over=[{"kind": "live", "text": "2,410,076"}], tail=22, sounds=[("pop_c", 0, 0)])

# =================================================================== BLOCK 8: the premiere
block = 8
scene("premiere", brian=A(0, -270, 0, y=2.25, face="bigHappy"), bert=A(5.2, -271, -16, y=2.25, face="dotSmile"), nana=A(-5.2, -271, 16, y=2.25, face="happyArcs"), josh=A(-9.6, -270, 22, y=2.25, face="happyArcs"))
carpet = P(items=[box((9, 0.12, 40), (0, 2.34, -260), "#c4232b"), box((0.4, 0.14, 40), (-4.4, 2.35, -260), "#ffc53d"), box((0.4, 0.14, 40), (4.4, 2.35, -260), "#ffc53d"),
                  card(20, 5.2, (0, 14.5, -280), "BRIAN STUDIOS\nPREMIERE", "#521179", "#fcaa00", "#fcaa00")])
fans_crowd = [{"palette": "choir", "count": 60, "area": [-22, -268, -9, -240], "cheer": 1, "facing": 90, "seed": 11}, {"palette": "water", "count": 60, "area": [9, -268, 22, -240], "cheer": 1, "facing": -90, "seed": 12}]
flashes = {"type": "seConfetti", "from": -60, "center": [0, 22, -262], "box": [34, 8, 30], "count": 260, "colors": ["#ffffff", "#ffd23c", "#8a2ac9"]}
S(free((0, 16, -218), (0, 7, -272), (0, 8.5, -246), (0, 6, -270), fov=52, extent=60, need=10), "h01", vfx=[carpet, flashes], crowds=fans_crowd, vo=True,
  clips={"brian": "wave", "bert": "wave", "nana": "wave", "josh": "wave"}, over=[title("THE PREMIERE", f0=6, f1=70)],
  sounds=[("transition", 0, 0), ("crowd_cheer", 4, -5), ("camera_shutter", 30, 0), ("camera_shutter", 52, 0), ("camera_shutter", 80, 0)])
# on the big screen: the movie so far
replay("e04", "e09", 34, "THE STUNT MAN")
replay("f08", "f16", 26, "THE STUNT MAN")
S(cu("nana", yaw=12, side=0.5), "h02", vfx=[carpet], only=["nana"], faces={"nana": "deadpan"}, tail=14, sounds=[("click", 4, 0)])
S(med("brian", yaw=0, dist=14), "h03", vfx=[carpet, flashes], crowds=fans_crowd, vo=True, clips={"brian": "proudUp"}, faces={"brian": "confident"},
  over=[title("400,000", "vs 1,250,000 — 6 days left", f0=20, f1=150, color="#5dff7a", kind="number")], sounds=[("money", 20, 0), ("crowd_cheer", 100, -12), ("camera_shutter", 140, 0)],
  split=(0.5, free((-15, 14, -243), (0, 6, -270), (-11, 12.5, -247), (0, 6, -270), fov=50, extent=40, need=8)))
track("suspense", T, T + 520, -10)
S(ots("brian", "kyle", side=2.2), "h04", set_={"kyle": A(0, -255, 180, y=2.25, face="smug"), "brian": {"face": "deadpan"}}, only=["brian", "kyle", "bert"], vfx=[carpet], clips={"kyle": "walk"},
  paths={"kyle": [(0, (0, -240)), (44, (0, -256))]}, faces={"kyle": "cocky"}, sounds=[("whoosh_air", 0, 0)], look="SE_NIGHT")
S(cu("bert", yaw=-8, side=0.5), "h05", vfx=[carpet], only=["bert"], faces={"bert": "determined"}, set_={"kyle": {"pos": [0, -256], "yaw": 180}}, tail=12)
DARK = (0.9, -256.8)
def secret(y=7.0, label=False):
    """the game's pack, black-green, with its own light"""
    out = pack((DARK[0], y, DARK[1]), [(0, 999, "#39ff7a")], scale=0.8, tint="#4f7a62", face=180)
    if label:
        out.append(P(pos=[DARK[0], y + 3.3, DARK[1]], bob={"amp": [0, 0.2, 0], "period": 30}, items=[card(3.4, 1.1, (0, 0, 0), "? ? ?", "#07120c", "#7dffa0", "#39ff7a", rot=[0, 180, 0])]))
    return out
fog = smoke(0, (DARK[0], 3.6, DARK[1]), spread=5, size=2.4, color="#2f7a4c", opacity=0.25, count=16)
evil = [carpet, fog] + secret(label=True)
S(low("kyle", yaw=180, dist=9, side=-1.5), "h06", vfx=[carpet, fog] + secret(9.9), only=["kyle"], faces={"kyle": "grittedAngry"}, clips={"kyle": "holdUp"}, sounds=[("riser_fear", 0, -3), ("glass_rattle", 30, -4)], tail=16)
S(free((0.9, 7.4, -268), (0.9, 7.4, -256.8), (0.9, 7.2, -264), (0.9, 7.4, -256.8), fov=42, extent=16, need=3), "h07", vfx=evil, only=[], vo=True, tail=14, sounds=[("gen_shock_sting", 0, -3)])
S(cu("bert", yaw=-6, dist=6.4, push=0.22), "h08", vfx=[carpet], only=["bert"], faces={"bert": "terror"}, tail=14, sounds=[("rumble", 0, -6)])
S(two("brian", "bert", yaw=-4, dist=11), "h09", vfx=[carpet], only=["brian", "bert"], vo=True, faces={"brian": "nervous", "bert": "fright"}, tail=10)
eyes = lambda: P(on="head", headOf="shadow", items=[box((0.36, 0.13, 0.08), (-0.3, 0.66, 0.74), "#39ff7a", glow=3.0, rot=[0, 0, -16]),
                                                  box((0.36, 0.13, 0.08), (0.3, 0.66, 0.74), "#39ff7a", glow=3.0, rot=[0, 0, 16])])
behind = lambda f=0: [{"type": "seRays", "from": f, "center": [DARK[0], 9, DARK[1] + 2], "size": 17, "color": "#1fbf5a", "behind": 3, "strength": 0.75},
                      smoke(0, (DARK[0], 3.4, DARK[1]), spread=9, size=5, color="#1d4a30", opacity=0.55, count=30)]
S(cu("kyle", yaw=180, side=-0.7, dist=8.0, push=0.14), "h10", vfx=[carpet, fog], only=["kyle"], faces={"kyle": "smug"}, tail=12)
S(free((6, 3.2, -271), (0.9, 7.0, -256.8), (4.6, 2.8, -269), (0.9, 8.6, -256.8), fov=50, extent=26, need=6), frames=70,
  vfx=[carpet, eyes()] + behind(10) + pack((DARK[0], 7.0, DARK[1] - 1.6), [(0, 12, "#39ff7a")], scale=0.8, tint="#4f7a62", shake_from=0, spin=False, show=[0, 12], face=180) +
      [debris(12, (DARK[0], 7.0, DARK[1] - 1.6), count=70, size=0.35, colors=["#0d1a12", "#39ff7a"], ground=2.25)],
  extra={"shadow": A(DARK[0], DARK[1], 180, y=2.25, face="blank", scale=1.65)}, only=["shadow"],
  paths={"shadow": [(0, (DARK[0], DARK[1], -9)), (12, (DARK[0], DARK[1], -7)), (66, (DARK[0], DARK[1], 2.25))]},
  sounds=[("explosion", 12, -4), ("croak_deep", 22, 2), ("riser_burst", 0, 0), ("rumble", 14, -3)], over=[{"kind": "flash", "f0": 12, "f1": 26, "color": "#7aff9a"}])
S(cu("bert", yaw=-10, dist=6.0, push=0.2), "h11", vfx=[carpet, smoke(0, (0, 2.6, -268), spread=8, size=2.5, color="#3a8a5a", opacity=0.25, count=12)], only=["bert"], faces={"bert": "terror"}, lead=1, tail=16,
  sounds=[("gen_shock_sting", 6, 0)])
M(free((1.5, 9.0, -268), (0.9, 9.7, -256.8), (1.2, 9.5, -263.5), (0.9, 9.8, -256.8), fov=30, extent=18, need=2.0), 34, vfx=[carpet, eyes()] + behind(), only=["shadow"],
  extra={"shadow": A(DARK[0], DARK[1], 180, y=2.25, face="blank", scale=1.65)}, over=[title("WHO IS THAT?", f0=10, color="#7dffa0", kind="number")], sounds=[("croak_deep", 4, 4), ("gen_shock_sting", 0, -4)])
S(med("brian", yaw=0, dist=10), "h12", vfx=[carpet, smoke(0, (0, 2.4, -262), spread=16, size=3.5, color="#3a8a5a", opacity=0.28, count=18)], only=["brian"], vo=True, faces={"brian": "terror"}, clips={"brian": "startle"},
  over=[{"kind": "fade", "f0": 52, "f1": 92, "color": "#000"}], tail=26, sounds=[("rumble", 0, -4), ("transition", 56, 0)])
# next on this channel
track("action", T, T + 190, -11)
scene("west", brian=A(385, 34, 0, y=1.85, face="terror"), bert=A(380, 33, 10, y=1.85, face="blank"))
nxt = [{"kind": "name", "text": "NEXT EPISODE", "color": "#ffd23c"}]
M(free((385, 7, 62), (385, 9, 30), (385, 7.5, 56), (385, 8, 30), fov=52, extent=50, need=9, shake=shake(0, 40, 1.4)), 40, only=["brian", "bert"],
  vfx=[castle(385, 22), fire(0, (378, 2, 30), width=3, height=5), fire(0, (392, 2, 28), width=3, height=5)], clips={"brian": "coverHead"}, over=nxt, sounds=[("explosion", 0, -6), ("fire", 0, -6)], look="SE_NIGHT")
scene("plaza", kyle=A(0, 36, 0, y=2.35, face="cocky"), shadow=A(1.2, 29, 0, y=2.35, face="blank", scale=1.8))
M(low("kyle", yaw=0, dist=11), 40, vfx=[eyes(), smoke(0, (0, 2.6, 31), spread=10, size=3.5, color="#2f7a4c", opacity=0.35, count=18),
  {"type": "seRays", "from": 0, "center": [1.2, 10, 27], "size": 16, "color": "#1fbf5a", "behind": 3, "strength": 0.7}], clips={"kyle": "armsWide"}, over=nxt, sounds=[("croak_deep", 0, 2), ("gen_shock_sting", 6, -3)], look="SE_NIGHT")
scene("premiere", brian=A(0, -262, 0, y=2.25, face="terror"))
M(cu("brian", yaw=0, dist=6.0, push=0.24), 36, vfx=[space_helmet("brian"), confetti(0, (0, 14, -262), (12, 5, 8), 160, ["#ffffff", "#7ae8ff"])], over=nxt, sounds=[("riser_fear", 0, -4)])
track("happy", T, T + 260, -13)
S(free((40, 60, 130), (-60, 8, -40), (-20, 46, 90), (-90, 8, -20), fov=55, extent=300, need=24, ease="linear"), "h13", only=[], vfx=[], vo=True, look="SE_SUNSET",
  over=[{"kind": "end", "text": "Build your own studio", "sub": "PLAY NOW ON ROBLOX", "f0": 40}], sounds=[("bell_pop", 40, 0)], tail=110)
# the last shot shows the whole map, not the premiere's neighbourhood
shots[-1]["setParams"] = {"maps": PLACES["aerial"]["maps"], "ground": True}
hud.append({"f": T - shots[-1]["frames"], "off": True})

# ------------------------------------------------------------------ write
for s in shots:
    for a in s["actors"]:
        if a.get("path") is None:
            a.pop("path", None)
    s["vfx"] = [v for v in s["vfx"]]
# vfx that name an actor by index must point at the right one inside each shot
captions.sort(key=lambda c: c["f"])
starts, t = [], 0
for s in shots:
    starts.append(t)
    t += s["frames"]
assert t == T

# ------------------------------------------------------------------ the Shorts: soap-opera cuts
# Each one stops before its tension resolves; the next one opens on that moment and answers it.
def shots_of(line):
    return [k for k, s in enumerate(shots) if s["_line"] == line]
def first(line, after=0):
    return starts[shots_of(line)[0] + after]
def last(line, after=0):
    k = shots_of(line)[-1] + after
    return starts[k] + shots[k]["frames"]

def short_spec(n):
    """pieces of the episode (global frames), the question over the last beat, the sting that ends it"""
    q = lambda text, back, color="#7dffa0": {"text": text, "back": back, "color": color}
    return [
        # 1: cut in the middle of Nana's sentence, before the word "butler"
        lambda: dict(pieces=[(0, first("a19") + 70)], ask=q("HIS... WHAT?", 16), sfx=[("riser", 54, -3)], bed=170,
                     drop_over=["...AND YOU BECOME HIS BUTLER"], drop_words=["butler"]),
        # 2: the deal, the movie, and Nana about to publish it (the click itself is left for Short 3)
        lambda: dict(pieces=[(first("a19"), last("a21")), (first("a22"), last("c05")), (first("c06"), last("c06"))],
                     ask=q("PRESSED IT?!", 30), sfx=[("riser_fear", 45, -5)], bed=110),
        # 3: the pack starts shaking
        lambda: dict(pieces=[(first("c05"), last("c19"))], ask=q("WHO'S IN IT?", 38, "#ffc53d"), sfx=[("riser", 55, -2)], bed=200),
        # 4: the lamp is still falling on Brian
        lambda: dict(pieces=[(first("c19"), first("d17", 1) + 34)], ask=q("LOOK OUT!", 22, "#ff6a60"), sfx=[("riser", 40, 0)], bed=150),
        # 5: somebody on the roof
        lambda: dict(pieces=[(first("d17"), last("e13", 1))], ask=q("WHO IS THAT?", 36), sfx=[("gen_shock_sting", 30, -3)], bed=150,
                     drop_over=["?!"]),
        # 6: Bert or the camera
        lambda: dict(pieces=[(first("e13"), last("g03"))], ask=None, sfx=[("riser", 50, -3), ("gen_shock_sting", 10, -4)], bed=0),
        # 7: she was live
        lambda: dict(pieces=[(first("g01"), last("g12") - 6)], ask=q("LIVE?!", 24, "#ff6a60"), sfx=[("riser", 45, -2), ("gen_shock_sting", 12, -4)], bed=0),
    ][n - 1]()

def cut_short(n):
    """(shots, overlays, captions, hud, cues) of one Short, its pieces laid end to end"""
    spec = short_spec(n)
    s_, over, caps, hud_, cu_ = [], [], [], [], {"lines": [], "sfx": [], "music": []}
    off, old_shot = 0, None
    for a, b in spec["pieces"]:
        for k, shot in enumerate(shots):
            if a <= starts[k] < b:
                d = {key: v for key, v in shot.items() if not key.startswith("_")}
                d = json.loads(json.dumps(d))
                d["frames"] = min(shot["frames"], b - starts[k])
                s_.append(d)
        here_ = lambda f: f - a + off
        for o in overlays:
            x, y = max(o["f0"], a), min(o["f1"], b)
            if y > x and o.get("text") not in spec.get("drop_over", []):
                over.append({**o, "f0": here_(x), "f1": here_(y)})
        caps.append({"w": "", "f": off})
        caps += [{"w": c["w"], "f": here_(c["f"])} for c in captions if a <= c["f"] < b and c["w"] not in spec.get("drop_words", [])]
        state = {}
        for h in sorted(hud, key=lambda h: h["f"]):
            if h["f"] <= a:
                state.update({k: v for k, v in h.items() if k != "f"})
        if state:
            hud_.append({"f": off, **state})
        hud_ += [{**h, "f": here_(h["f"])} for h in sorted(hud, key=lambda h: h["f"]) if a < h["f"] < b]
        cu_["lines"] += [[i, here_(f)] for i, f in cues if a <= f < b]
        cu_["sfx"] += [[name, here_(f), g] for name, f, g in sfx if a <= f < b]
        for name, f0_, f1_, g in music:
            x, y = max(f0_, a), min(f1_, b)
            if y - x < 45:
                continue
            x, y = here_(x), here_(y)
            prev = next((m for m in cu_["music"] if m[0] == name and m[3] == g and m[2] == x), None)
            if prev:
                prev[2] = y
            else:
                cu_["music"].append([name, x, y, g])
        off += b - a
    total = off
    assert total == sum(s["frames"] for s in s_), (total, sum(s["frames"] for s in s_))
    for name, back, gain in spec["sfx"]:
        cu_["sfx"].append([name, total - back, gain])
    if spec["bed"]:                                   # tension under the last seconds
        cu_["music"].append(["suspense", total - spec["bed"], total, -12])
    if spec["ask"]:
        ask = spec["ask"]
        x = total - ask["back"]
        over = [dict(o, f1=min(o["f1"], x)) if o["kind"] in ("name", "banner", "number", "rarity") and o["f1"] > x else o for o in over]
        over = [o for o in over if o["f1"] > o["f0"]]
        over.append(title(ask["text"], f0=x, f1=total + 15, color=ask["color"], kind="number"))
    over = [dict(o, f1=total + 15) if o["kind"] == "choice" and o["f1"] >= total else o for o in over]
    # the pointer to the long video sits in the first quiet stretch after a third of the Short, never over the cliffhanger
    busy = [(o["f0"], o["f1"]) for o in over if o["kind"] in ("name", "banner", "number", "rarity", "choice", "live")]
    at = next((f for f in range(total // 3, total - 300, 5) if not any(x < f + 75 and y > f for x, y in busy)), None)
    if at is not None:
        over.append({"f0": at, "f1": at + 75, "kind": "name", "text": "FULL EPISODE ON THE CHANNEL", "color": "#ffd23c"})
    caps.sort(key=lambda c: c["f"])
    return s_, over, caps, hud_, dict(total=total, offset=spec["pieces"][0][0], **cu_)

keep = [k for k, s in enumerate(shots) if not ONLY or s["_block"] in ONLY]
f0, f1 = starts[keep[0]], starts[keep[-1]] + shots[keep[-1]]["frames"]
out_shots = [{k: v for k, v in shots[i].items() if not k.startswith("_")} for i in keep]
cut = lambda f: f - f0
state_at = {}
for h in sorted(hud, key=lambda h: h["f"]):
    if h["f"] <= f0:
        state_at.update({k: v for k, v in h.items() if k != "f"})
out_hud = ([{"f": 0, **state_at}] if state_at and ONLY else []) + [{**h, "f": cut(h["f"])} for h in sorted(hud, key=lambda h: h["f"]) if f0 < h["f"] < f1 or (not ONLY and h["f"] <= f0)]
out_over = [{**o, "f0": max(0, cut(o["f0"])), "f1": cut(o["f1"])} for o in overlays if o["f1"] > f0 and o["f0"] < f1]
out_caps = [{"w": c["w"], "f": cut(c["f"])} for c in captions if f0 <= c["f"] < f1]
if SHORT:
    out_shots, out_over, out_caps, out_hud, short_cues = cut_short(SHORT)
    f0, f1 = 0, short_cues["total"]
if VERTICAL:   # pulled back for the narrow frame, a camera can end up against somebody standing in front: that one leaves the shot
    for shot in out_shots:
        cam = [k["pos"] for k in shot["camera"].get("keys", [])]
        for a in shot["actors"]:
            if a.get("path") or a.get("attach") or not cam:
                continue
            x, z = a["pos"]
            if any(math.hypot(c[0] - x, c[2] - z) < 3.2 and c[1] < a.get("y", 0) + 7.5 for c in cam):
                a["y"] = -200
                print("  hidden (on top of the lens):", shot["id"], a["character"])
if VERTICAL and not SHORT:   # every Short sends people to the long video
    out_over.append({"f0": f1 - f0 - 80, "f1": f1 - f0, "kind": "name", "text": "FULL EPISODE ON THE CHANNEL", "color": "#ffd23c"})
props = {"shots": {"fps": FPS, "width": W, "height": H, "cast": CAST, "shots": out_shots}, "captions": out_caps,
         "audio": f"audio/studio-empire-{OUT}.wav", "hud": out_hud, "overlays": out_over}
(here / f"{OUT}.json").write_text(json.dumps(props), encoding="utf-8")
(here / f"cues_{OUT}.json").write_text(json.dumps(short_cues if SHORT else {"total": f1 - f0, "offset": f0, "lines": [[i, cut(f)] for i, f in cues if f0 <= f < f1],
                                                  "sfx": [[n, cut(f), g] for n, f, g in sfx if f0 <= f < f1], "music": [[n, cut(a), cut(b), g] for n, a, b, g in music if b > f0 and a < f1]}), encoding="utf-8")
used = {i for i, _ in cues}
missing = [i for i, _, _ in LINES if i not in used]
print(f"{len(out_shots)} shots, {f1 - f0} frames = {(f1 - f0) / FPS / 60:.2f} min, {W}x{H}; lines placed {len(used)}/{len(LINES)}", f"MISSING {missing}" if missing else "")
block_len = {}
for i, s in enumerate(shots):
    block_len[s["_block"]] = block_len.get(s["_block"], 0) + s["frames"]
print("blocks (s):", {k: round(v / FPS, 1) for k, v in block_len.items()})
