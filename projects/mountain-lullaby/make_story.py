"""Writes story.json for 'The Mountain Needs A Lullaby'. Shots are listed in order with the word index they start on.
usage (from the studio folder): .venv/Scripts/python projects/mountain-lullaby/make_story.py"""
import json, os, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
def sky(top, horizon, haze, light, dark, cover, seed=5):
    return {"top": top, "horizon": horizon, "gradientHeight": 0.5, "haze": haze, "hazeHeight": 0.06, "cloudLight": light, "cloudDark": dark, "cloudCover": cover, "cloudScale": 1.3, "cloudSeed": seed}
def lights(hs, hg, hi, kc, ki, frm):
    return {"hemi": {"sky": hs, "ground": hg, "intensity": hi}, "key": {"color": kc, "intensity": ki, "from": frm, "shadow": True}}
def post(exposure, bloom, threshold, gain, sat=1.05):
    return {"toneMapping": "none", "exposure": exposure, "bloom": {"strength": bloom, "radius": 0.65, "threshold": threshold}, "ao": {"radius": 1.3, "intensity": 1.0},
            "grade": {"saturation": sat, "contrast": 1.0, "lift": [0, 0, 0], "gain": gain, "gamma": 1, "vignette": 0}}
BLUE = sky("#4f86d8", "#b4d2f4", "#e2edf9", "#ffffff", "#aebcd8", 0.36)
DAYL = lights("#dfe6ff", "#9a948c", 0.95, "#fff0d8", 3.1, [0.55, 0.62, 0.6])
FOG = {"sky": BLUE, "fog": {"color": "#cfdcf2", "density": 0.0036}, "lights": DAYL, "post": post(0.95, 0.3, 0.93, [1, 1, 1])}
FOG_FAR = {**FOG, "fog": {"color": "#c4d4f0", "density": 0.0019}}
DUSK = {"sky": sky("#6f5390", "#e8a0a0", "#eab0a8", "#f6c8c0", "#8f6488", 0.5, 4), "lights": lights("#c79ab4", "#4a2a30", 1.0, "#ffc4a4", 2.2, [0.4, 0.5, 0.8])}
DUSK_FAR = {**DUSK, "fog": {"color": "#c890a0", "density": 0.0020}}
NIGHT = {"post": post(1.0, 0.36, 0.92, [1.0, 0.97, 0.94]), "lights": lights("#8a6a74", "#32201c", 1.45, "#ffd8c0", 2.7, [0.35, 0.6, 0.8])}
NIGHT_FAR = {**NIGHT, "fog": {"color": "#4a2824", "density": 0.0021}}
LATE_POST = post(0.84, 0.26, 0.95, [1.03, 0.99, 0.94])
LATE = {"sky": sky("#5c78b8", "#f0c49c", "#f4d4b4", "#ffe4c8", "#a890a8", 0.38, 6), "lights": lights("#e8cdb8", "#8a6a58", 0.8, "#ffe0bc", 2.4, [0.5, 0.42, 0.7]), "post": LATE_POST}
LATE_FAR = {**LATE, "fog": {"color": "#dcb8a8", "density": 0.0019}}
def indoor(hemi=1.55, key=2.4, warm="#ffe6c0", p=None):
    d = {"lights": lights("#e6ddd2", "#8a7a6a", hemi, warm, key, [-0.45, 0.6, 0.65])}
    if p: d["post"] = p
    return d

# ---------------------------------------------------------------- places
def kitchen(wall, dark, tile, tiledark, look=None):
    return dict(set="kitchen", setParams={"chairs": [], "table": None, "wall": wall, "wallDark": dark, "tile": tile, "tileDark": tiledark}, look="INTERIOR_NEUTRAL", lookOverrides=look or indoor(), shadow={"focus": [-2, 3, -5], "extent": 28})
def volcano(look, over, glow, erupt=False, lit=0.3):
    return dict(set="volcano", setParams={"lavaGlow": glow, "erupt": erupt, "houses": {"count": 30, "wall": "#cfc8bc", "roof": "#8a3a30", "lit": lit}}, look=look, lookOverrides=over, shadow={"focus": [0, 0, -34], "extent": 60})
def street(look, over, lit=0.4):
    return dict(set="fireStreet", setParams={"bowls": None, "houses": {"lit": lit}}, look=look, lookOverrides=over, shadow={"focus": [0, 0, -8], "extent": 44})
def court(name, look, over, **sp):
    return dict(set=name, setParams=sp, look=look, lookOverrides=over, shadow={"focus": [0, 0, -8], "extent": 50})
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "mtn":       volcano("DAY_SUN", FOG_FAR, 0.7),
    "mtnDusk":   volcano("DUSK_MAGENTA", DUSK_FAR, 1.4, lit=0.6),
    "mtnNight":  volcano("NIGHT_EMBER", NIGHT_FAR, 2.4, lit=0.7),
    "mtnBoom":   volcano("NIGHT_EMBER", NIGHT_FAR, 3.0, True, lit=0.7),
    "mtnCalm":   volcano("NIGHT_EMBER", NIGHT_FAR, 0.8, lit=0.8),
    "street":    street("DAY_SUN", FOG),
    "streetDusk": street("DUSK_MAGENTA", DUSK, 0.6),
    "streetNight": street("NIGHT_EMBER", NIGHT, 0.8),
    "home":      kitchen("#c4ae9a", "#a8927e", "#7d8fae", "#62728e"),
    "homeNight": kitchen("#b89a86", "#9a7e6c", "#6a7892", "#505c74", indoor(1.1, 2.0, "#ffd4a8")),
    "bakery":    kitchen("#dcb184", "#c0946a", "#b8603e", "#96492c"),
    "bakeryLate": kitchen("#dcb184", "#c0946a", "#b8603e", "#96492c", indoor(1.3, 2.0, "#ffcc98", LATE_POST)),
    "shop":      kitchen("#a9c2cc", "#8ca8b4", "#b8443c", "#8e2e2a"),
    "school":    kitchen("#c9d2a4", "#adb88a", "#8a6a48", "#6c5034"),
    "schoolLate": kitchen("#c9d2a4", "#adb88a", "#8a6a48", "#6c5034", indoor(1.3, 2.0, "#ffcc98", LATE_POST)),
    "plaza":     dict(set="tabletPlaza", setParams={**SIGN_AWAY, "ground": {"dark": "#8c8078", "light": "#b6aa9c", "straw": "#c8bca6", "strawCount": 0, "repeat": 30, "roughness": 0.95}}, look="DAY_COOL", lookOverrides={"sky": BLUE, "lights": lights("#dfe6ff", "#9a948c", 1.0, "#fff0d8", 2.8, [0.5, 0.62, 0.62])}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "square":    court("waterCourtyard", "DAY_SUN", FOG),
    "squareLate": court("waterCourtyard", "DAY_SUN", LATE),
    "throne":    court("fireCourtyard", "DAY_SUN", LATE),
    "townNight": court("fireCourtyard", "NIGHT_EMBER", NIGHT),
}

# ---------------------------------------------------------------- actors and cameras
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk",
        "disgust": "deadpan", "eyesClosedTalk": "neutralTalk", "mouthSmall": "neutralTalk"}
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    """clips: (name, word) starts on that word; (name, None) is already held when the shot starts"""
    a = {"character": ch, "pos": [x, z], "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if yaw is not None: a["yaw"] = yaw
    if clips: a["clips"] = [{"clip": c, "at": -100} if w is None else {"clip": c, "word": w} for c, w in clips]
    a.update(kw); return a

def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, rise=0, to=None, pan=None):
    t, p0 = list(target), list(frm)
    near = math.dist(p0, t) < 9.5                       # a close-up barely pushes, or the head leaves the frame
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.07) if near else push) for i in range(3)]
    p1[1] += rise
    if not to: p1[0] += (0.45 if near else 0.9) * (1 if len(shots) % 2 else -1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys.append({"u": 1, "pos": p1, "target": list(pan) if pan else t, "ease": "linear"})
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, y=0, side=3.0, dist=11.8, h=4.4, ty=3.9, push=0.22, **kw): return cam([x, y + ty, z], [x + side, y + h, z + dist], push=push, **kw)
def close(x, z, y=0, side=1.5, dist=8.2, h=4.8, ty=4.65, push=0.07, **kw): return cam([x, y + ty, z], [x + side, y + h, z + dist], push=push, **kw)
def wide(x, z, y=0, side=7, dist=28, h=9, ty=4.5, push=0.2, **kw): return cam([x, y + ty, z], [x + side, y + h, z + dist], push=push, **kw)
def track(target, frm, delta, push=0.06, **kw):
    """the camera travels with a walker: position and target move by delta"""
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] for i in range(3)]
    p1 = [p1[i] + (t1[i] - p1[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    c.update({k: v for k, v in kw.items() if k == "shake" and v}); return c
def mountain(push=0.16, shake=None, whip=None):      # the whole mountain over the town
    return cam([0, 74, -240], [0, 9, 46], push=push, fov=56, shake=shake, whip=whip)
def crater(push=0.14, shake=None, whip=None):        # the top of the mountain
    return cam([0, 163, -255], [10, 34, -40], push=push, fov=33, shake=shake, whip=whip)
def low(push=0.12, shake=None):                      # from the foot, looking up: the threat
    return cam([0, 96, -240], [-16, 2.2, -62], push=push, fov=52, shake=shake)
IMPACT = lambda f=0, a=0.6: [{"f0": f, "f1": f + 12, "ampDeg": [a, a], "mode": "alt", "decay": 0.76}]
RUMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.05, 0.45], "mode": "alt", "bursts": 3}]
TREMBLE = lambda f=0, n=45: [{"f0": f, "f1": f + n, "ampDeg": [0.22, 0.3], "mode": "random"}]

# ---------------------------------------------------------------- effects and things
def props(*groups): return {"type": "props", "items": [i for g in groups for i in g]}
def B(pos, size, color, **kw): return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)
def C(pos, r, h, color, **kw): return dict(shape="cyl", pos=list(pos), size=[r, h], color=color, **kw)
def note(x, y, z, color, s=1.0, tilt=0):
    return [C((x, y, z), 0.34 * s, 0.2 * s, color, rotX=90, glow=0.55), B((x + 0.27 * s, y + 0.62 * s, z), (0.12 * s, 1.25 * s, 0.12 * s), color, glow=0.55, rotZ=tilt),
            B((x + 0.52 * s, y + 1.12 * s, z), (0.5 * s, 0.2 * s, 0.12 * s), color, glow=0.55, rotZ=-28 + tilt)]
PERFECT, CROAKY = "#fff2b0", "#8ee05a"
def notes(cx, cy, cz, color=PERFECT, n=5, spread=(7, 3.5, 3), s=1.0, seed=3):
    r = random.Random(seed); out = []
    for k in range(n):
        side = -1 if k % 2 else 1
        out += note(cx + side * (1.8 + r.random() * spread[0] / 2), cy + (r.random() - 0.3) * spread[1], cz + (r.random() - 0.5) * spread[2], color, s * (0.75 + r.random() * 0.5), r.uniform(-14, 14))
    return out
def motes(centre, color, n=70, box=(14, 12, 8), size=0.2):   # rising sparkles around a singer: the moving part of a song
    return {"type": "embers", "count": n, "box": list(box), "centre": list(centre), "size": size, "hot": color, "cool": color, "gain": 1.5, "rise": 2.2, "wind": [0.4, 0.2]}
EMBERS = lambda c=(0, 14, -20), n=320, size=0.2: {"type": "embers", "count": n, "box": [64, 34, 60], "centre": list(c), "size": size}
STEAM = lambda pos, n=12, size=3, color="#d8d4d0", op=0.4, spread=4, rise=7: {"type": "steam", "pos": list(pos), "count": n, "spread": spread, "rise": rise, "size": size, "color": color, "opacity": op}
PUFF = lambda: STEAM((6, 172, -255), 14, 30, "#efe8e4", 0.75, 30, 44)
def frogs(area, n, toward=None, appear=-2000, stagger=0, size=1.1, stop=3, ring=3, y=0, glow=0.25, **kw):
    v = {"type": "critters", "kind": "frog", "count": n, "area": list(area), "appear": appear, "stagger": stagger, "size": size, "stop": stop, "ring": ring, "y": y, "glow": glow, **kw}
    if toward: v["toward"] = list(toward)
    return v
def sit(x, z, y=0, size=1.1, seed_n=1):               # frogs that stay where they are (they puff, and hop on the spot)
    return frogs([x - 0.01, z - 0.01, x + 0.01, z + 0.01], seed_n, toward=(x, z + 3), stop=99, size=size, y=y)
def dogs(area, n, facing, speed=0.34, size=1.15, appear=0, stagger=0): return {"type": "critters", "kind": "dog", "count": n, "area": list(area), "facing": facing, "speed": speed, "size": size, "appear": appear, "stagger": stagger}

TOPY, HZ = 9.1, -32                                    # the singing hill: height of its top and where a singer stands
def hill(path=True, glow=0):
    v = {"type": "mound", "pos": [0, -35], "top": [15, 9], "height": 9, "slope": 0.75, "color": "#85706a", "dark": "#3a2e30"}
    if path: v["ramps"] = [{"from": [5, 0, -13], "to": [2.5, 9, -30.5], "width": 4.2}]
    return v
RUBBLE = [B((4.6, 0.6, -15), (3.4, 1.2, 2.4), "#6a5652", rotY=25, rotZ=8), B((5.6, 0.5, -19), (2.2, 1.0, 2.0), "#54423e", rotY=-30, rotZ=-12),
          B((2.8, 0.7, -22), (2.8, 1.4, 2.2), "#6a5652", rotY=50, rotZ=14), B((4.8, 1.1, -25), (1.8, 2.2, 1.8), "#54423e", rotY=12, rotZ=-9), B((2.2, 1.3, -27), (3.0, 2.6, 2.0), "#6a5652", rotY=-18, rotZ=6)]
def crack(x0, z0, x1, z1, y=0.05, n=7, width=0.75, seed=5):
    r = random.Random(seed); pts = [(x0 + (x1 - x0) * k / n + (r.uniform(-1.1, 1.1) if 0 < k < n else 0), z0 + (z1 - z0) * k / n + (r.uniform(-1.1, 1.1) if 0 < k < n else 0)) for k in range(n + 1)]
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L, ang = math.hypot(bx - ax, bz - az), math.degrees(math.atan2(bx - ax, bz - az))
        out += [B(((ax + bx) / 2, y, (az + bz) / 2), (width * 1.9, 0.08, L + 0.4), "#140a08", rotY=ang), B(((ax + bx) / 2, y + 0.06, (az + bz) / 2), (width * 0.65, 0.06, L + 0.2), "#ff7a1c", rotY=ang, glow=1.7)]
    return out
def clock(x, z, hour, y=0):
    th = math.radians(hour * 30)
    return [C((x, y + 3.2, z - 0.35), 0.28, 6.4, "#4a3a32"), C((x, y + 7.6, z - 0.1), 2.0, 0.45, "#5a4030", rotX=90), C((x, y + 7.6, z + 0.08), 1.72, 0.3, "#f6f0e0", rotX=90),
            B((x + math.sin(th) * 0.45, y + 7.6 + math.cos(th) * 0.45, z + 0.3), (0.24, 1.0, 0.1), "#1c1818", rotZ=-hour * 30), B((x, y + 8.3, z + 0.3), (0.15, 1.45, 0.1), "#1c1818"), C((x, y + 7.6, z + 0.34), 0.17, 0.12, "#8a2a20", rotX=90)]
def zees(x, y, z, s=1.0):
    out = []
    for k, (dx, dy, q) in enumerate(((0, 0, 1.0), (13, 17, 1.35), (30, 37, 1.75))):
        u = q * s * 5; cx, cy = x + dx * s, y + dy * s
        out += [B((cx, cy + u, z), (u * 2, u * 0.45, 1.5), "#f4f0ff", glow=0.8), B((cx, cy - u, z), (u * 2, u * 0.45, 1.5), "#f4f0ff", glow=0.8), B((cx, cy, z), (u * 0.45, u * 2.55, 1.5), "#f4f0ff", glow=0.8, rotZ=-45)]
    return out
def loaf(x, y, z, s=1.0):
    return [C((x, y + 0.42 * s, z), 0.45 * s, 1.5 * s, "#c07c30", rotZ=90), C((x, y + 0.6 * s, z), 0.33 * s, 1.3 * s, "#e0a44c", rotZ=90)] + [B((x + d * s, y + 0.92 * s, z), (0.1 * s, 0.06, 0.5 * s), "#8a4c1c", rotY=28) for d in (-0.4, 0, 0.4)]
def table(x, z, length=6, top=2.3, color="#a87a48"):
    return [B((x, top, z), (length, 0.28, 2.2), color)] + [B((x + sx * (length / 2 - 0.35), top / 2, z + sz * 0.8), (0.3, top, 0.3), "#7a5632") for sx in (-1, 1) for sz in (-1, 1)]
def shelf(x, y, z, n=3): return [B((x, y, z), (5.2, 0.22, 0.9), "#6a4a30")] + [i for k in range(n) for i in loaf(x - 1.7 + k * 1.7, y + 0.1, z, 0.8)]
BAKERY = table(0, -2.6, 8) + loaf(-1.9, 2.45, -2.4, 1.2) + loaf(1.9, 2.45, -2.5, 1.0) + loaf(3.3, 2.45, -2.9, 0.8) + shelf(-6.5, 5.2, -10.5) + shelf(5.6, 5.2, -10.5) + shelf(5.6, 7.6, -10.5, 2) + [
    B((-10.5, 2.4, -9.6), (4.6, 4.8, 2.4), "#8a5040"), B((-10.5, 2.2, -8.35), (2.4, 1.6, 0.1), "#ff9a3c", glow=1.2), C((8.5, 1.0, -8.8), 0.9, 2.0, "#c8b090"), C((10.4, 0.8, -9.0), 0.8, 1.6, "#d8c4a0")]
SHOP = [B((-2.2, 6.0, -10.75), (4.2, 4.4, 0.2), "#6a4a30"), B((-2.2, 6.0, -10.6), (3.6, 3.8, 0.15), "#d4ecf4", glow=0.25), B((4.6, 6.0, -10.75), (4.2, 4.4, 0.2), "#6a4a30"), B((4.6, 6.0, -10.6), (3.6, 3.8, 0.15), "#d4ecf4", glow=0.25),
        B((1.2, 2.5, -10.2), (13, 0.25, 1.4), "#8a5a3a"), C((-3.4, 3.1, -10.1), 0.3, 0.9, "#c8382c"), C((-1.4, 3.0, -10.1), 0.35, 0.7, "#3a9a8a"), C((4.0, 3.15, -10.1), 0.28, 1.0, "#e8b83a"),
        C((9.2, 4.0, -9.8), 0.55, 6.0, "#f4f0e8"), C((9.2, 3.0, -9.8), 0.58, 0.8, "#c8382c"), C((9.2, 5.0, -9.8), 0.58, 0.8, "#2a5ab0")]
SCISSORS = lambda x, y, z: [B((x, y, z), (1.15, 0.13, 0.1), "#d4d8e0", rotZ=24), B((x, y, z), (1.15, 0.13, 0.1), "#d4d8e0", rotZ=-24), C((x - 0.58, y + 0.27, z), 0.2, 0.1, "#2a2420", rotX=90), C((x - 0.58, y - 0.27, z), 0.2, 0.1, "#2a2420", rotX=90)]
RUG = [B((0, 0.04, -4), (11, 0.08, 7), "#9a3a34"), B((0, 0.07, -4), (9.4, 0.06, 5.6), "#c8a46a"), B((-4.4, 0.5, -5.4), (1.0, 1.0, 1.0), "#3a8ac0", rotY=20), B((-3.4, 0.4, -3.2), (0.8, 0.8, 0.8), "#d8483a", rotY=-25), B((4.4, 0.55, -5.2), (1.1, 1.1, 1.1), "#e8b83a", rotY=40)]
HOME = RUG + [B((-10.5, 3.2, -10), (5, 6.4, 1.4), "#8a5a3a"), B((-10.5, 4.3, -9.25), (4.6, 0.15, 0.2), "#5a3a26"), B((-10.5, 2.1, -9.25), (4.6, 0.15, 0.2), "#5a3a26"), B((4.6, 7.0, -10.8), (2.8, 2.1, 0.15), "#e8d8a8"), B((4.6, 7.0, -10.72), (2.2, 1.5, 0.1), "#5a8ab0"),
             B((8.6, 1.6, -9.6), (3.4, 3.2, 2), "#3a3a40"), C((8.0, 3.55, -9.6), 0.6, 0.7, "#b0b4ba"), C((9.4, 3.45, -9.6), 0.45, 0.5, "#c8502a")]
def door(x, z, swing):
    a = math.radians(swing)
    return [B((x, 3.6, z - 0.15), (3.5, 7.2, 0.15), "#17131a"), B((x - 1.95, 3.7, z), (0.4, 7.4, 0.5), "#6a4a30"), B((x + 1.95, 3.7, z), (0.4, 7.4, 0.5), "#6a4a30"), B((x, 7.55, z), (4.3, 0.4, 0.5), "#6a4a30"),
            B((x - 1.75 + math.cos(a) * 1.7, 3.55, z + 0.2 + math.sin(a) * 1.7), (3.4, 7.1, 0.25), "#a8662e", rotY=-swing), C((x - 1.75 + math.cos(a) * 2.9, 3.5, z + 0.42 + math.sin(a) * 2.9), 0.18, 0.2, "#e8c050", rotX=90)]
def stand(x, z): return [C((x, 1.5, z), 0.09, 3.0, "#3a3438"), B((x, 3.15, z), (1.6, 1.15, 0.1), "#3a3438", rotX=-22), B((x, 3.18, z + 0.07), (1.35, 0.95, 0.05), "#f6f2ea", rotX=-22)]
SCHOOL = [B((-4.5, 6.2, -10.8), (8.4, 4.2, 0.2), "#6a4a30"), B((-4.5, 6.2, -10.65), (7.8, 3.6, 0.15), "#24463a")] + note(-6.4, 5.7, -10.5, "#e8f0e0", 1.2) + note(-3.4, 6.4, -10.5, "#e8f0e0", 1.0) + [i for p in ((-9, -4), (-1.2, -9.2)) for i in stand(*p)]
CROWN = lambda x, z, y=0: [B((x, y + 5.42, z), (1.0, 0.35, 1.0), "#e8b02c", glow=0.3)] + [B((x + dx, y + 5.78, z + dz), (0.22, 0.42, 0.22), "#e8b02c", glow=0.3) for dx in (-0.38, 0.38) for dz in (-0.38, 0.38)]
def stall(x, z, col, rot=0):
    return [B((x, 1.3, z), (4.2, 2.6, 2.2), "#7a5a3c", rotY=rot), B((x, 2.75, z), (4.4, 0.3, 2.4), "#c9a878", rotY=rot), B((x - 2, 3.6, z - 1), (0.25, 7.2, 0.25), "#5a4030"), B((x + 2, 3.6, z - 1), (0.25, 7.2, 0.25), "#5a4030"),
            B((x, 7.3, z - 0.2), (5.2, 0.35, 3.4), col, rotX=14, rotY=rot), B((x - 1, 3.2, z), (0.9, 0.7, 0.9), "#d84a3a"), B((x + 0.6, 3.2, z), (1.1, 0.6, 0.9), "#e8b83a")]
def barrel(x, z): return [C((x, 0.9, z), 0.75, 1.8, "#6a4a30"), C((x, 1.5, z), 0.78, 0.14, "#2a2420")]
def banner(x, z, col): return [C((x, 5, z), 0.14, 10, "#4a3a30"), B((x + 0.9, 8.2, z), (1.7, 3.2, 0.08), col)]
STREET = stall(-6.6, -24, "#c8382c", 8) + stall(7.8, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a") + [B((-7.8, 0.7, -9), (1.4, 1.4, 1.4), "#8a6a48", rotY=20), B((-7.6, 1.9, -9.1), (1.0, 1.0, 1.0), "#9a7a54", rotY=-15)]
PLAZA = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#e8b83a") + banner(13.5, -24, "#c8382c")
FOOT = barrel(-12, -22) + barrel(-10.8, -23) + stall(-17, -30, "#c8382c", 24) + stall(17, -28, "#2f8f83", -24) + banner(-13, -18, "#e8b83a") + banner(14, -20, "#c8382c") + [B((11.5, 0.8, -12), (1.6, 1.6, 1.6), "#8a6a48", rotY=25)]
DRESS = {"street": STREET, "streetDusk": STREET, "streetNight": STREET, "plaza": PLAZA, "home": HOME, "homeNight": HOME, "bakery": BAKERY, "bakeryLate": BAKERY, "shop": SHOP, "school": SCHOOL, "schoolLate": SCHOOL}

# ---------------------------------------------------------------- crowds
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4, run=False):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 30, "water", 0, cheer, seed, **w), crowd([-8, z0, 12, z1], 24, "fire", 0, cheer, seed + 7, **w), crowd([-8, z0 - 70, 14, z0 - 4], 26, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 8], 5, "fire", -40, cheer, seed + 5, mood=mood)]
def CHEERS(seed=1, cheer=0.3, mood="calm", z0=-18, z1=-8):       # people behind the subject in a courtyard or plaza
    return [crowd([-15, z0, -4, z1], 16, "water", 20, cheer, seed, mood=mood), crowd([4, z0, 15, z1], 16, "fire", -20, cheer, seed + 3, mood=mood), crowd([-10, z0 - 3, 10, z0], 18, "water", 0, cheer, seed + 6, mood=mood)]
def WATCH(seed=1, mood="calm", cheer=0.0):                       # the town at the foot of the hill, looking up at it
    return [crowd([-17, -24, -9, -10], 20, "water", 160, cheer, seed, mood=mood), crowd([10, -26, 18, -10], 18, "fire", 200, cheer, seed + 2, mood=mood)]
CHOIR = lambda area, n=40, facing=0, **kw: crowd(area, n, "choir", facing, 0.0, 9, **kw)

def S(id, cue, scene, actors=(), camera=None, vfx=(), crowds=(), things=(), sound=None, dress=True, **over):
    items = list(things) + (DRESS.get(scene, []) if dress else [])
    vfx = list(vfx) + ([props(items)] if items else [])
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": list(actors), "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        s[k] = {**s[k], **v} if isinstance(v, dict) and isinstance(s.get(k), dict) else v
    shots.append(s)
at = lambda cue, w: fr(w) - fr(cue)                              # local frame of word w in a shot that starts on word cue
FARSHADOW = {"focus": [0, 0, -200], "extent": 280}

# ================================================================ 1. the law (words 0-56)
S("world", 0, "mtn", camera=mountain(whip=-14), vfx=[PUFF()], sound="whoosh", shadow=FARSHADOW)
S("sleeps", 3, "mtn", camera=crater(0.2), vfx=[PUFF()], shadow=FARSHADOW)
S("sings", 7, "mtn", [A("cora", 0, HZ, 180, "eyesClosedTalk", clips=[("castUpBoth", None)], y=TOPY, talk=True)], cam([-4, 12.8, -60], [4.5, 15.4, -13], push=0.18),
  vfx=[hill(), motes((0, 15, -35), PERFECT)], things=notes(0, 15.5, -35) + FOOT, crowds=WATCH(3))
S("yousee", 12, "street", [A("brian", 0, -6, 12, "smug", clips=[("shrugOut", 13)], talk=True)], med(0, -6, whip=9), crowds=TOWN(2), sound="whoosh")
S("baker", 14, "bakery", [A("baker", 0, -4.8, 6, "eyesClosedTalk", faces=[(17, "bigHappy")], clips=[("reachForward", None)], talk=True)], cam([0, 3.9, -4], [3.4, 5.3, 6.8], push=0.2),
  vfx=[motes((0, 6, -4), PERFECT, 30, (8, 6, 4), 0.14)], things=notes(0, 5.9, -4.5, n=4, spread=(4, 2.5, 1), s=0.8))
S("barber", 19, "shop", [A("barber", -2.6, -5, 55, "dotSmile", clips=[("reachForward", 20)], talk=True), A("brian", 0.6, -4.4, 0, "blank", look=[-0.045, 0])], med(-0.8, -4.8, dist=11, side=2.4),
  things=SCISSORS(-1.1, 5.9, -3.9) + notes(-1.5, 6.4, -5.5, n=3, spread=(5, 2, 1), s=0.7))
S("ears", 22, "shop", [A("barber", -1.9, -4.9, 70, "eyesClosedTalk", talk=True), A("brian", 0.5, -4.4, -4, "disgust", faces=[(23, "hollowShock")], look=[-0.05, 0])], close(-0.3, -4.6, side=1.8, dist=7.8, whip=5),
  things=note(-0.95, 5.6, -3.6, PERFECT, 0.7) + note(-2.9, 6.1, -4.4, PERFECT, 0.6), sound="whoosh")
S("babies", 25, "home", [A("baby", 0, -3.6, 0, "eyesClosedTalk", faces=[(26, "happyArcs"), (27, "eyesClosedTalk")], scale=0.48, talk=True), A("nana", 2.7, -5.4, -28, "dotSmile", look=[-0.03, 0.04])],
  cam([1.2, 3.0, -4.4], [1.8, 4.3, 5.8], push=0.12), things=notes(0, 3.4, -3.8, n=3, spread=(2.5, 1.5, 0.5), s=0.5))
S("crawl", 28, "home", [A("baby", 0, -3.6, 0, "bigHappy", faces=[(30, "laugh")], clips=[("armsUp", 29)], scale=0.48, talk=True), A("nana", 2.9, -5.4, -30, "bigHappy", clips=[("handUpQuick", 30)])],
  wide(1.2, -4, side=4, dist=14.5, h=7, ty=2.8), things=notes(0, 4.2, -4, n=5, spread=(6, 2.5, 1), s=0.7, seed=8))
S("every8", 31, "streetDusk", camera=cam([-2.5, 6.4, -9], [3.5, 4.2, 8], push=0.24, whip=8), crowds=TOWN(4, walk=0.8, z1=-12), things=clock(-2.5, -9, 8), sound="whoosh")
S("best", 35, "streetDusk", [A("cora", 0, -6, 10, "bigHappy", faces=[(37, "happyArcs"), (39, "dotSmile")], clips=[("wave", 36)])], med(0, -6, side=-3), crowds=TOWN(5, 0.5, mood="cheer"), vfx=[motes((0, 7, -7), PERFECT, 40)])
S("climbs", 40, "mtnDusk", [A("cora", 4, -16, None, "happyArcs", faces=[(42, "dotSmile")], clips=[("walk", None)], path=[{"u": 0, "pos": [4.4, -17], "y": 2.3}, {"u": 1, "pos": [3.1, -26.5], "y": 7}])],
  track([4.2, 6.6, -18], [14, 8.2, -3], [-1.2, 4.4, -9]), vfx=[hill()], things=FOOT, crowds=WATCH(5, "calm", 0.3))
S("tosleep", 43, "mtnDusk", [A("cora", 0, HZ, 180, "eyesClosedTalk", clips=[("castUpBoth", 44)], y=TOPY, talk=True)], cam([3, 15.5, -66], [-5, 14.2, -12], push=0.2, rise=1.5),
  vfx=[hill(), motes((0, 16, -37), PERFECT, 90), PUFF()], things=notes(0, 16.5, -37, n=7, seed=11) + FOOT, crowds=WATCH(6))
S("onerule", 49, "plaza", [A("mayor", 0, -2, 8, "angryTalk", clips=[("pointUp", 52)], talk=True)], med(0, -2, whip=-9), crowds=CHEERS(7, 0.0, z0=-20, z1=-10), sound="whoosh")
RED_X = [B((2.1, 6.3, -1.6), (2.2, 0.34, 0.2), "#e0301c", rotZ=45, glow=0.6), B((2.1, 6.3, -1.6), (2.2, 0.34, 0.2), "#e0301c", rotZ=-45, glow=0.6)]
S("nowrong", 54, "plaza", [A("mayor", 0, -2, 4, "angryFrown", faces=[(55, "grittedAngry")], clips=[("pointUp", None)], talk=True)], close(0.6, -2, side=1.2, dist=8.8, shake=IMPACT(at(54, 55))),
  things=RED_X + note(2.0, 5.9, -2.0, "#2a2420", 1.05), sound="hit")

# ================================================================ 2. the weird part (words 57-74)
S("weird", 57, "plaza", [A("brian", 0, -1, 10, "smug", faces=[(60, "neutralTalk")], clips=[("handUpQuick", 60)], talk=True)], med(0, -1, side=-3, whip=9, dist=10.5), crowds=CHEERS(8, 0.0), sound="whoosh")
S("aftersong", 62, "mtnDusk", [A("cora", -1, HZ, 12, "eyesClosedTalk", faces=[(64, "happyArcs")], clips=[("castUpBoth", None), ("rest", 64)], y=TOPY, talk=True)], med(-1, HZ, TOPY, side=2.5, dist=12.5),
  vfx=[hill(), motes((-1, 15, -33), PERFECT, 40)], things=notes(-1, 15, -33.5, n=4, s=0.8))
S("tiny", 65, "mtnDusk", camera=mountain(0.22), shadow=FARSHADOW, vfx=[PUFF()])
S("crrk", 71, "mtnDusk", camera=crater(0.1, shake=IMPACT(1, 0.45)), vfx=[PUFF(), {"type": "embers", "count": 90, "box": [60, 40, 20], "centre": [0, 184, -250], "size": 2.0}], shadow=FARSHADOW, sound="hit")
S("nobody", 72, "streetDusk", [A("baker", -3.2, -7, 22, "blank", faces=[(74, "worried")], clips=[("shrugOut", 73)]), A("nana", 0.4, -8.4, 0, "worried", faces=[(74, "blank")], clips=[("shrugOut", 74)], look=[0, -0.045]), A("barber", 3.9, -7, -22, "blank", clips=[("shrugOut", 73)])],
  med(0.3, -7.6, side=1.2, dist=17, h=5.2), crowds=TOWN(6, z1=-18))

# ================================================================ 3. the narrator (words 75-145)
S("andme", 75, "plaza", [A("brian", 0, -1, 8, "deadpan")], close(0, -1, whip=-8), crowds=CHEERS(9, 0.0), sound="whoosh")
S("frog", 77, "plaza", [A("brian", 1.1, -1, -6, "neutralTalk", faces=[(80, "disgust"), (82, "deadpan")], talk=True)], cam([-0.4, 4.1, -1], [0.8, 5.0, 11.0], push=0.16),
  vfx=[sit(-2.1, -0.8, 3.05, 1.05), sit(3.9, -3.4, 0, 1.0)], things=barrel(-2.1, -0.8) + [C((-2.1, 2.4, -0.8), 0.78, 1.25, "#6a4a30")], crowds=CHEERS(9, 0.0))
S("whensing", 85, "home", [A("brian", 0, -4, 8, "scream", faces=[(86, "bigHappy")], clips=[("armsUp", 86)], talk=True), A("nana", 3.4, -6, -25, "worried", look=[-0.04, 0])], med(0.9, -4.8, side=2, dist=12.6), things=notes(0, 6.6, -4.4, CROAKY, 4, s=0.8))
S("windows", 88, "home", [A("brian", -7, -3.5, -105, "scream", clips=[("armsUp", None)], talk=True)], cam([-11, 5.0, -5], [1.5, 6.0, 3.0], push=0.2, shake=RUMBLE(0, 30)), things=notes(-10, 7.5, -5, CROAKY, 3, s=0.8, seed=5), sound="hit")
S("dogsleave", 90, "street", [A("brian", -1.5, -4, 40, "eyesClosedTalk", clips=[("armsUp", None)], talk=True)], cam([-0.4, 2.8, -7], [4.8, 5.8, 8.8], push=0.1),
  vfx=[dogs((-1.2, -7.5, 2.2, -3.5), 5, 150, 0.26, 1.4)], things=notes(-1.7, 6.4, -4.2, CROAKY, 3, s=0.8, seed=9), crowds=TOWN(7, walk=0.5, z1=-30, mood="worried"))
S("frogsanswer", 92, "street", [A("brian", 0, -4, 8, "bigHappy", faces=[(95, "blank")], look=[0, 0.04], talk=True)], cam([0, 2.7, -6], [3.5, 7.2, 8.5], push=0.14),
  vfx=[frogs((-7, -22, 9, -10), 26, (0, -4), appear=-40, stagger=40, size=1.2), frogs((-4, -3, -3, 0), 3, (0, -3), appear=-10, stagger=25, stop=2.2, ring=1)], crowds=TOWN(7, z1=-34))

# ---- Cora and the nickname
S("cora", 97, "square", [A("cora", 0, -3, 8, "bigHappy", faces=[(100, "happyArcs")], clips=[("wave", 99)])], med(0, -3, side=-3, whip=9, dist=11), crowds=CHEERS(11, 0.6, "cheer"), sound="whoosh")
S("sweetest", 101, "square", [A("cora", 0, -3, 0, "eyesClosedTalk", faces=[(104, "bigHappy")], clips=[("castUpBoth", 103)], talk=True)], cam([0, 4.4, -4], [-6.5, 6.4, 11], to=[4.5, 5.8, 10.5]),
  vfx=[motes((0, 8, -4), PERFECT, 80)], things=notes(0, 7.6, -4, n=6, seed=14), crowds=CHEERS(12, 0.2, "stunned"))
S("callsme", 107, "square", [A("cora", -2.2, -3, 58, "smug", faces=[(109, "laugh")], clips=[("reachForward", 108)], talk=True), A("brian", 2.3, -3, -30, "deadpan", faces=[(110, "blank")])], med(0, -3, side=0.6, dist=14.2), crowds=CHEERS(13, 0.2, "cheer"))
S("everyone", 111, "square", [A("brian", 0, -2, 4, "deadpan", faces=[(114, "blank")], look=[0.03, 0]), A("barber", -4.4, -4, 40, "laugh", clips=[("reachForward", 112)]), A("baker", 4.4, -4, -40, "laugh", clips=[("reachForward", 113)]), A("cora", 3.1, -7, -15, "laugh", clips=[("handUpQuick", 114)])],
  cam([0, 3.9, -3.5], [1.5, 7.6, 15], push=0.2), crowds=CHEERS(14, 0.8, "cheer", z0=-17, z1=-10), sound="hit")
S("class", 116, "school", [A("cora", -2.2, -4.4, 20, "eyesClosedTalk", faces=[(118, "bigHappy")], clips=[("castUpBoth", None)], talk=True), A("brian", 3.9, -6.8, -30, "deadpan", look=[-0.04, 0])], cam([0.7, 3.8, -5.6], [3.2, 7.0, 9.5], push=0.18),
  crowds=[crowd([-9.5, -2.5, -4.6, 1.5], 6, "water", 150, 0.0, 15), crowd([-8, -10.5, 1.5, -8.2], 8, "fire", 10, 0.0, 16)], things=notes(-2.2, 6.8, -4.4, n=4, s=0.75))
S("thedoor", 119, "school", [A("brian", 3.2, -8.0, -8, "deadpan", faces=[(123, "blank"), (125, "deadpan")], clips=[("reachForward", 122)], talk=True)], cam([4.5, 3.9, -9], [5.3, 5.1, 4.2], push=0.16),
  things=door(6.2, -10.5, 38))

# ---- Nana
S("nanasays", 126, "home", [A("nana", -1.8, -5, 30, "dotSmile", faces=[(130, "neutralTalk")]), A("brian", 3.0, -4.6, -40, "blank", look=[-0.045, -0.02])], med(0.6, -5, side=1.2, dist=14.2, whip=-8), sound="whoosh")
S("nobodylikes", 132, "home", [A("nana", -1.8, -5, 12, "neutralTalk", faces=[(134, "eyesClosedTalk"), (136, "dotSmile")], clips=[("pointUp", 133)], talk=True)], close(-1.8, -5, side=1.4, dist=8.4))
S("neverknew", 137, "home", [A("brian", 3.0, -4.6, -8, "blank", faces=[(140, "worried"), (143, "deadpan")], clips=[("shrugOut", 141)], talk=True)], med(3.0, -4.6, side=-2.2, dist=10, ty=4.1, h=4.7))

# ================================================================ 4. the turn (words 146-234)
S("onenight", 146, "mtnNight", camera=mountain(0.2, whip=14), vfx=[EMBERS((0, 20, -50), 200, 0.35)], sound="whoosh", shadow=FARSHADOW)
S("didnt", 149, "mtnBoom", camera=low(0.18, shake=RUMBLE(at(149, 151), 40)), vfx=[EMBERS((-8, 14, -55), 320)], sound="hit", shadow=FARSHADOW)
S("corasturn", 154, "mtnNight", [A("cora", 4, -20, None, "worried", faces=[(156, "dotSmile")], clips=[("walk", None)], path=[{"u": 0, "pos": [4.2, -19.5], "y": 3.3}, {"u": 1, "pos": [3.2, -26], "y": 6.9}])],
  track([4, 7.4, -20], [13, 9.5, -6], [-0.9, 3.4, -6]), vfx=[hill(), EMBERS()], things=FOOT, crowds=WATCH(17, "worried"))
S("perfectly", 158, "mtnNight", [A("cora", 0, HZ, 8, "eyesClosedTalk", faces=[(162, "bigHappy")], clips=[("castUpBoth", 159)], y=TOPY, talk=True)], close(0, HZ, TOPY, side=1.8, dist=9.2),
  vfx=[hill(), motes((0, 15, -33), PERFECT, 70), EMBERS()], things=notes(0, 14.6, -33.5, n=5, s=0.8))
S("crrk2", 164, "mtnNight", camera=crater(0.08, shake=IMPACT(0, 0.55)), vfx=[PUFF()], sound="hit", shadow=FARSHADOW)
S("went", 165, "mtnNight", [A("cora", 0, HZ, 180, "worried", y=TOPY)], cam([-4, 16, -62], [3.5, 14.2, -15], push=0.14), vfx=[hill(), EMBERS()], things=FOOT, crowds=WATCH(18, "worried"))
S("better", 168, "mtnNight", [A("cora", 0, HZ, 6, "bigHappy", faces=[(171, "scream")], clips=[("armsUp", 170)], y=TOPY, talk=True)], med(0, HZ, TOPY, side=-3, dist=12, h=3.2, ty=4.3),
  vfx=[hill(), motes((0, 16, -33), PERFECT, 120), EMBERS()], things=notes(0, 16, -33.5, n=9, spread=(8, 5, 3), seed=21))
S("split", 173, "mtnBoom", [A("baker", -3.3, -8, 35, "scream", clips=[("armsUp", 175)]), A("nana", 3.3, -10.5, -35, "hollowShock", clips=[("shrugOut", 175)]), A("brian", 3.3, -3.8, -50, "worried", faces=[(175, "hollowShock")], look=[-0.04, 0.04])],
  cam([0, 2.4, -10], [1.2, 10.8, 11], push=0.07, shake=IMPACT(at(173, 175), 0.8)), vfx=[hill(), EMBERS()], things=crack(-1.5, 1, 1.0, -26, n=9, width=1.0) + FOOT, crowds=WATCH(19, "panic"), sound="hit")
S("choir", 178, "mtnNight", [A("choirA", -2.2, -2, None, "happyArcs", faces=[(181, "neutralTalk")], clips=[("walk", None)], path=[{"u": 0, "pos": [-2.4, -3]}, {"u": 1, "pos": [-2.2, -11]}]),
                              A("choirB", 2.2, -2.8, None, "dotSmile", faces=[(182, "happyArcs")], clips=[("walk", None)], path=[{"u": 0, "pos": [2.2, -3.8]}, {"u": 1, "pos": [2.4, -11.8]}])],
  track([0, 3.6, -5], [7.5, 6.5, 8], [0, 0, -8], push=0.04), vfx=[hill(), EMBERS()], things=FOOT, crowds=[CHOIR([-7, -26, 7, -9], 30, 180, walk=1.0, walkDir=180, bothWays=False)])
SHEET = lambda x, z: [B((x, 3.25, z), (1.5, 1.1, 0.1), "#f8f4e8", rotX=-18, glow=0.25), B((x, 3.45, z + 0.12), (1.1, 0.09, 0.04), "#3a3430", rotX=-18), B((x, 3.15, z + 0.2), (1.1, 0.09, 0.04), "#3a3430", rotX=-18)]
SINGERS = lambda face, faces=(), clips=(("reachForward", None),): [A("choirA", -2.3, -8, 6, face, faces=faces, clips=clips, talk=True), A("choirB", 2.3, -8, -6, face, faces=faces, clips=clips, talk=True)]
S("intune", 184, "mtnNight", SINGERS("eyesClosedTalk", [(186, "bigHappy")]), cam([0, 4.0, -9], [2.2, 6.2, 5.5], push=0.2),
  vfx=[hill(), motes((0, 7, -9), PERFECT, 60), EMBERS()], things=SHEET(-1.7, -6.2) + SHEET(1.7, -6.2) + notes(0, 7.6, -9, n=6, s=0.75, seed=23), crowds=[CHOIR([-10, -19, 10, -10.5], 38, 0)])
S("shook", 189, "mtnBoom", camera=low(0.14, shake=RUMBLE(0, 45)), vfx=[EMBERS((-8, 14, -55), 360), {"type": "rocks", "count": 14, "from": [-4, 52, -135], "spread": [34, 10, 14], "velocity": [0, 0.1, 0.5], "size": [1.6, 3.4], "start": -40, "every": 4, "glow": 0.25}], shadow=FARSHADOW, sound="hit")
S("sheetsfire", 192, "mtnBoom", SINGERS("nervous", [(196, "scream")], (("reachForward", None), ("armsUp", 196))), cam([0, 4.2, -8], [-2.5, 5.6, 3.8], push=0.16),
  vfx=[hill(), {"type": "flame", "pos": [-1.7, 3.5, -6.1], "size": 1.4, "light": 6}, {"type": "flame", "pos": [1.7, 3.5, -6.1], "size": 1.4, "light": 6}, EMBERS((0, 9, -8), 260, 0.22)],
  things=SHEET(-1.7, -6.2) + SHEET(1.7, -6.2), crowds=[CHOIR([-10, -19, 10, -10.5], 38, 0, mood="panic")])

# ---- the mayor
S("mayor", 198, "mtnNight", [A("mayor", 0, -8, None, "smug", faces=[(200, "dotSmile")], clips=[("walk", None)], path=[{"u": 0, "pos": [0, -11]}, {"u": 1, "pos": [0, -7]}])],
  track([0, 3.9, -11], [2.8, 3.4, -0.5], [0, 0, 4], whip=None), vfx=[hill(), EMBERS()], things=FOOT, crowds=WATCH(24, "cheer", 0.6), sound="whoosh")
S("king", 202, "throne", [A("mayor", -1.9, -5, 40, "eyesClosedTalk", faces=[(205, "bigHappy")], clips=[("castUpBoth", None)], talk=True), A("guard", 3.0, -6, -35, "happyArcs", faces=[(206, "bigHappy")], clips=[("wave", 206)])],
  med(0.4, -5.5, side=0.5, dist=16.4), things=CROWN(3.0, -6) + notes(-2.4, 6.8, -5.4, n=4, s=0.8) + [B((3.0, 3.4, -7.0), (3.2, 6.8, 0.5), "#8e1622"), B((3.0, 7.0, -7.0), (3.6, 0.4, 0.7), "#e8b02c")], crowds=CHEERS(25, 0.6, "cheer"), sound="whoosh")
S("highnote", 208, "mtnNight", [A("mayor", 0, HZ, 6, "neutralTalk", faces=[(211, "bigHappy"), (212, "scream"), (215, "grittedAngry")], clips=[("armsUp", 210)], y=TOPY, talk=True)], cam([0, 13.6, HZ], [3.2, 11.2, HZ + 12.5], push=0.36),
  vfx=[hill(), motes((0, 16, -33), PERFECT, 130), EMBERS()], things=notes(0, 16.2, -33.5, n=10, spread=(9, 6, 3), seed=27))
S("boom", 217, "mtnBoom", camera=crater(0.18, shake=IMPACT(0, 1.1)), vfx=[{"type": "fireballs", "count": 6, "from": [0, 176, -245], "velocity": [1.4, 0.8, 0.8], "spread": [40, 10, 20], "size": 7, "every": 5, "life": 60}, {"type": "flame", "pos": [0, 160, -245], "size": 46, "light": 0, "gain": 2.0}], sound="hit", shadow=FARSHADOW)
ROCKS = lambda start=-34, x=0, every=6, n=16, **kw: {"type": "rocks", "count": n, "from": [x, 24, -44], "spread": [11, 5, 5], "velocity": [0, 0.05, 0.5], "size": [1.2, 2.5], "start": start, "every": every, "glow": 0.1, **kw}
S("rocks", 218, "mtnBoom", camera=cam([0, 7, -30], [4.5, 2.6, 7], push=0.12, shake=RUMBLE(4, 60)), vfx=[hill(False), ROCKS(-40, every=5, n=20), STEAM((-5, 1, -18), 8, 4, "#8a6a58", 0.5), EMBERS()], things=FOOT)
S("ran", 225, "mtnBoom", [A("mayor", -2, -9, None, "scream", clips=[("runLeaning", None)], path=[{"u": 0, "pos": [-5, -10]}, {"u": 1, "pos": [6, -7]}]), A("choirA", -6, -13, None, "scream", clips=[("runLeaning", None)], path=[{"u": 0, "pos": [-9, -13]}, {"u": 1, "pos": [2, -12]}]),
                          A("baker", -9, -6.5, None, "hollowShock", clips=[("runLeaning", None)], path=[{"u": 0, "pos": [-12, -5.5]}, {"u": 1, "pos": [0, -4.5]}])],
  track([-4, 3.6, -9], [-3, 6.0, 9.5], [9, 0, 0], shake=RUMBLE(0, 30)), vfx=[hill(False), ROCKS(-50, -4), EMBERS()], things=FOOT, dress=False,
  crowds=[crowd([-18, -22, 18, -13], 28, "water", 90, 0, 28, mood="panic", walk=1.0, walkDir=90, run=True), CHOIR([-18, -18, 18, -2], 16, 90, mood="panic", walk=1.0, walkDir=90, run=True)])
S("exceptcora", 227, "mtnBoom", [A("cora", -1, HZ, 10, "worried", faces=[(228, "hollowShock")], look=[0, 0.02], y=TOPY)], close(-1, HZ, TOPY, side=1.6, dist=8.6, whip=-7, shake=TREMBLE(6, 30)),
  vfx=[hill(False), ROCKS(-30, 10, 8, 10), EMBERS()], sound="whoosh")
S("pathgone", 229, "mtnBoom", [A("cora", 2.5, -31.5, 70, "hollowShock", faces=[(233, "scream")], look=[0, 0.045], y=TOPY)], cam([3.5, 7.6, -24], [19, 14, -3], push=0.2),
  vfx=[hill(False), ROCKS(-90, 4, 4, 12), STEAM((5, 1, -20), 12, 4, "#9a7a68", 0.55)], things=RUBBLE + FOOT)

# ================================================================ 5. the bottom of the hill (words 235-264)
BEHIND = [hill(False), EMBERS()]
S("bottom", 235, "mtnNight", [A("cora", 0, HZ, 0, "worried", y=TOPY), A("brian", -1.8, -8, 10, "worried", faces=[(238, "blank")], talk=True), A("nana", 2.6, -9, -14, "worried", look=[-0.045, 0])],
  cam([-0.9, 6.2, -14], [2.4, 4.7, 7], push=0.14), vfx=BEHIND, things=RUBBLE + FOOT, crowds=WATCH(29, "worried"))
S("thought", 240, "mtnNight", [A("brian", -1.8, -8, 4, "deadpan", faces=[(242, "angryFrown"), (244, "deadpan")], look=[0.03, -0.04], talk=True)], close(-1.8, -8, side=-1.5, dist=8), vfx=BEHIND, things=FOOT)
S("calledfrog", 246, "plaza", [A("cora", 0, -2, -6, "laugh", faces=[(248, "smug"), (249, "laugh")], clips=[("reachForward", None)], talk=True)], close(0, -2, side=1.2, dist=8.4, whip=8), things=notes(0, 6, -2.6, CROAKY, 2, s=0.7), crowds=CHEERS(30, 0.7, "cheer"), sound="whoosh")
S("whileago", 250, "mtnNight", [A("brian", -1.8, -8, 14, "deadpan", faces=[(253, "eyesClosedTalk"), (255, "blank"), (257, "deadpan")], look=[0.035, 0.01], talk=True)], med(-1.8, -8, side=3.4, dist=10.6, h=4.6, ty=4.1, push=0.28),
  vfx=[hill(False), EMBERS(), ROCKS(10, 9, 16, 4)], things=RUBBLE + FOOT)

# ================================================================ 6. the reframe (words 258-311)
S("again", 258, "mtnNight", camera=mountain(0.22), vfx=[EMBERS((0, 20, -50), 220, 0.35), PUFF()], shadow=FARSHADOW)
S("crrrk", 265, "mtnBoom", camera=crater(0.12, shake=IMPACT(0, 1.0)), vfx=[PUFF()], sound="hit", shadow=FARSHADOW)
def split_note(x, y, z, s):    # one big note snapped in the middle of its stem: the voice cracking
    return [C((x, y, z), 0.34 * s, 0.2 * s, CROAKY, rotX=90, glow=0.45), B((x + 0.27 * s, y + 0.47 * s, z), (0.13 * s, 0.86 * s, 0.13 * s), CROAKY, glow=0.45),
            B((x + 0.8 * s, y + 1.33 * s, z), (0.13 * s, 0.68 * s, 0.13 * s), CROAKY, glow=0.45, rotZ=-38), B((x + 1.18 * s, y + 1.47 * s, z), (0.52 * s, 0.21 * s, 0.13 * s), CROAKY, glow=0.45, rotZ=-66),
            B((x + 0.33 * s, y + 0.96 * s, z), (0.08 * s, 0.2 * s, 0.1 * s), CROAKY, glow=0.45, rotZ=34), B((x + 0.2 * s, y + 0.94 * s, z), (0.07 * s, 0.14 * s, 0.1 * s), CROAKY, glow=0.45, rotZ=-30),
            B((x + 0.62 * s, y + 0.94 * s, z), (0.22 * s, 0.07 * s, 0.1 * s), "#ffd23c", glow=1.0, rotZ=-8), B((x - 0.12 * s, y + 1.12 * s, z), (0.22 * s, 0.07 * s, 0.1 * s), "#ffd23c", glow=1.0, rotZ=-34)]
S("broke", 266, "mtnNight", camera=crater(0.22), vfx=[PUFF()], things=split_note(-12, 176, -222, 21), shadow=FARSHADOW)
S("myvoice", 271, "mtnNight", [A("brian", 0, -8, 6, "blank", faces=[(274, "hollowShock")], look=[0, -0.045], talk=True)], close(0, -8, side=1.4, dist=8.2), vfx=BEHIND, things=FOOT)
S("understood", 276, "mtnNight", [A("brian", 0, -8, 2, "hollowShock", faces=[(279, "bigHappy")], talk=True)], cam([0, 4.7, -8], [0.8, 4.0, 1.6], push=0.07, shake=IMPACT(at(276, 279), 0.4)), vfx=BEHIND, sound="hit")
S("growling", 280, "mtnNight", camera=low(0.16), vfx=[EMBERS((-8, 14, -55), 240), PUFF()], shadow=FARSHADOW)
GREEN_SKY = lambda s=8.2, seed=31: [i for k, (x, y) in enumerate(((-52, 168), (-30, 196), (24, 190), (50, 166), (2, 214))) for i in note(x, y, -232, CROAKY, s * (0.8 + 0.1 * (k % 3)), (k % 3) * 12 - 12)]
S("along", 283, "mtnCalm", camera=crater(0.2), vfx=[PUFF(), {"type": "embers", "count": 130, "box": [110, 70, 20], "centre": [0, 190, -236], "size": 2.0, "hot": CROAKY, "cool": CROAKY, "rise": 9}], things=GREEN_SKY(), shadow=FARSHADOW, sound="whoosh")
S("300years", 287, "mtn", [A("baker", -1, HZ, 180, "eyesClosedTalk", clips=[("castUpBoth", None)], y=TOPY), A("nana", 3.4, HZ - 1, 180, "dotSmile", clips=[("handUpQuick", 288)], y=TOPY)], cam([4, 15.5, -62], [-1, 14.2, -12], push=0.18),
  vfx=[hill(), motes((0, 16, -35), PERFECT, 70), PUFF()], things=notes(0, 15.5, -35, n=6, seed=33) + FOOT, crowds=WATCH(34), lookOverrides={"post": post(0.9, 0.3, 0.93, [1.08, 0.98, 0.84], 0.75)})
S("joinin", 290, "mtn", camera=crater(0.2), vfx=[PUFF(), {"type": "embers", "count": 90, "box": [110, 70, 20], "centre": [0, 190, -236], "size": 2.0, "hot": CROAKY, "cool": CROAKY, "rise": 9}], things=GREEN_SKY(7.0), shadow=FARSHADOW,
  lookOverrides={"post": post(0.9, 0.3, 0.93, [1.08, 0.98, 0.84], 0.75)})
S("sentsome", 296, "mtnNight", [A("cora", 0, HZ, -8, "bigHappy", faces=[(299, "eyesClosedTalk"), (301, "scream")], clips=[("castUpBoth", None)], y=TOPY, talk=True)], close(0, HZ, TOPY, side=-1.8, dist=9, whip=8),
  vfx=[hill(), motes((0, 15, -33), PERFECT, 80), EMBERS()], things=notes(0, 14.8, -33.5, n=7, s=0.85, seed=35), sound="whoosh")
WHITE_SKY = [i for k in range(16) for i in note(-62 + (k * 37) % 124, 148 + (k * 23) % 66, -228 - (k % 3), PERFECT, 5.2 + (k % 4), (k % 5) * 9 - 18)]
S("drown", 302, "mtnNight", camera=crater(0.24, shake=TREMBLE(at(302, 304), 24)), vfx=[PUFF()], things=WHITE_SKY + note(2, 176, -236, CROAKY, 4.0, 18), shadow=FARSHADOW)
S("alone", 307, "mtnNight", [A("nana", 2.6, -9, -6, "dotSmile", faces=[(309, "eyesClosedTalk"), (311, "happyArcs")], talk=True)], close(2.6, -9, side=-1.4, dist=8.2), vfx=BEHIND, things=FOOT, crowds=WATCH(36, "stunned"))

# ================================================================ 7. the act (words 312-406)
S("iran", 312, "mtnBoom", [A("brian", 4, -16, None, "grittedAngry", faces=[(315, "angryTalk")], clips=[("runLeaning", None)], path=[{"u": 0, "pos": [6.4, -12], "y": 0.2}, {"u": 1, "pos": [3.8, -24], "y": 4.8}])],
  track([5.6, 3.6, -14], [15, 6.8, -3], [-2.2, 3.8, -10]), vfx=[hill(False), EMBERS(), ROCKS(0, -9, 8, 8)], things=barrel(-12, -22) + stall(-17, -30, "#c8382c", 24), sound="whoosh")
S("cracks", 318, "mtnBoom", [A("brian", 0, -12, None, "angryFrown", clips=[("runLeaning", None)], path=[{"u": 0, "pos": [-5.5, -9]}, {"u": 1, "pos": [4.5, -13]}])],
  track([-4.2, 2.4, -9.6], [-3.2, 2.0, 1.8], [10, 0, -4], push=0.0), vfx=[hill(False), EMBERS((0, 8, -8), 260, 0.2)], things=crack(-9, -7, 9, -12, n=8) + crack(-3, 0, 2, -22, n=8, seed=11) + FOOT)
S("tocora", 321, "mtnBoom", [A("cora", -2.2, HZ, 45, "hollowShock", faces=[(323, "bigHappy")], y=TOPY), A("brian", 2.4, HZ, None, "bigHappy", clips=[("walk", None), ("rest", 323)], y=TOPY, path=[{"u": 0, "pos": [4.6, HZ + 1]}, {"u": 0.8, "pos": [2.2, HZ]}, {"u": 1, "pos": [2.2, HZ]}])],
  med(0.3, HZ, TOPY, side=1, dist=15.8, h=4.8, push=0.1), vfx=[hill(False), EMBERS()], things=RUBBLE)
S("opened", 324, "mtnBoom", [A("brian", 1.6, HZ, -4, "mouthSmall", faces=[(326, "scream")], y=TOPY, talk=True)], close(1.6, HZ, TOPY, side=1.4, dist=8.4), vfx=[hill(False), EMBERS()])
S("squeak", 328, "mtnBoom", [A("brian", 1.6, HZ, 4, "mouthSmall", faces=[(328, "deadpan")], look=[0.04, 0.02], y=TOPY)], close(1.6, HZ, TOPY, side=-1.2, dist=7.8), vfx=[hill(False), EMBERS()], things=note(2.7, 13.5, HZ + 1.9, "#8e8884", 0.42))
S("smoke", 329, "mtnBoom", [A("brian", 1.6, HZ, 8, "worried", faces=[(332, "disgust")], clips=[("handUpQuick", 332)], y=TOPY, talk=True)], med(1.6, HZ, TOPY, side=2.6, dist=11, h=4.6, ty=4.1),
  vfx=[hill(False), STEAM((-1.4, 10.5, HZ + 2.2), 12, 2.6, "#a89c98", 0.5, 3, 7), STEAM((4.4, 10.5, HZ + 1), 12, 2.8, "#8a7e7a", 0.5, 3, 7), EMBERS()])
S("wiped", 335, "mtnBoom", [A("cora", -2.2, HZ, 20, "eyesClosedTalk", faces=[(337, "worried"), (338, "dotSmile")], clips=[("handUpQuick", 336)], y=TOPY)], close(-2.2, HZ, TOPY, side=-1.4, dist=8.2), vfx=[hill(False), EMBERS(), STEAM((4, 9.5, HZ - 3), 8, 3, "#564642", 0.4)])
S("comeon", 339, "mtnNight", [A("brian", 1.9, HZ + 0.4, -45, "worried", faces=[(341, "blank")], y=TOPY), A("cora", -2.0, HZ, 48, "dotSmile", faces=[(341, "bigHappy")], clips=[("reachForward", 340)], y=TOPY, talk=True)],
  med(0, HZ, TOPY, side=-0.6, dist=14.6, h=4.9), vfx=[hill(False), EMBERS()])
S("worstnote", 342, "mtnNight", [A("brian", 1.6, HZ, 6, "angryFrown", faces=[(345, "eyesClosedTalk"), (347, "grittedAngry"), (350, "scream")], clips=[("shrugOut", 346), ("armsUp", 350)], y=TOPY, talk=True)],
  cam([1.6, 13.6, HZ], [4.4, 10.6, HZ + 13.5], push=0.38), vfx=[hill(False), motes((1.6, 14, HZ - 1), CROAKY, 50), EMBERS()])
S("craaawk", 352, "mtnNight", [A("brian", 1.6, HZ, 0, "scream", clips=[("armsUp", None)], y=TOPY, talk=True)], cam([1.6, 14.3, HZ], [2.6, 13.2, HZ + 10], push=0.07, shake=[{"f0": 0, "f1": 34, "ampDeg": [0.8, 0.8], "mode": "alt", "decay": 0.93}]),
  vfx=[hill(False), motes((1.6, 14.5, HZ - 1), CROAKY, 160, (18, 14, 8), 0.26)], things=notes(1.6, 15.4, HZ - 1.5, CROAKY, 10, (10, 6, 3), 1.05, 39), sound="hit")
S("stopped", 353, "mtnCalm", camera=mountain(0.1), vfx=[PUFF()], shadow=FARSHADOW, motionBlur="off")
S("croakback", 356, "mtnCalm", camera=crater(0.16, shake=IMPACT(at(356, 359), 0.9)), vfx=[PUFF(), {"type": "embers", "count": 150, "box": [120, 80, 20], "centre": [0, 192, -236], "size": 2.2, "hot": CROAKY, "cool": CROAKY, "rise": 12}], things=GREEN_SKY(9.0), sound="hit", shadow=FARSHADOW)
S("windows2", 361, "streetNight", [A("baker", -3, -9, 25, "hollowShock", faces=[(364, "scream")], clips=[("armsUp", 365)])], cam([-8, 5.2, -20], [5, 4.2, 4], push=0.18, shake=RUMBLE(2, 40)), vfx=[EMBERS((0, 10, -14), 160, 0.16)], crowds=TOWN(40, z1=-20, mood="stunned", walk=0.1), sound="hit")
S("dogleft", 366, "streetNight", camera=cam([1, 1.8, -10], [4.2, 5.0, 8], push=0.08), vfx=[dogs((-4, -3, 6, 3), 7, 180, 0.42, 1.45)], crowds=[crowd([-8, -50, -4.5, -10], 14, "water", 60, 0, 41, mood="stunned"), crowd([7.5, -50, 13, -10], 14, "fire", -60, 0, 42, mood="stunned")])
S("thousands", 369, "streetNight", [A("brian", 0, -6, 0, "bigHappy", faces=[(372, "laugh")], clips=[("armsUp", 371)])], cam([0, 3.4, -6], [1.5, 5.0, 4], to=[3.5, 15, 15]),
  vfx=[frogs((-9, -70, 14, -12), 420, (0, -6), appear=-120, stagger=130, size=1.15, ring=30), frogs((-9, -10, 13, 8), 130, (0, -6), appear=-60, stagger=90, size=1.1, ring=7), frogs((-9, -150, 14, -70), 260, (0, -40), appear=-200, stagger=150, ring=40)], sound="whoosh")
S("croak1", 375, "streetNight", camera=cam([0, 1.5, -5], [1.3, 2.8, 1.4], push=0.07, shake=IMPACT(0, 0.35)), vfx=[sit(0, -5, 0, 1.7), frogs((-7, -22, 9, -9), 60, (0, -5), ring=9, stop=4)], things=note(1.7, 3.5, -5, CROAKY, 0.7), sound="hit")
S("croak2", 376, "mtnCalm", [A("brian", 1.6, HZ, -6, "scream", clips=[("armsUp", None)], y=TOPY, talk=True)], close(1.6, HZ, TOPY, side=1.6, dist=8.4), vfx=[hill(False), motes((1.6, 14, HZ - 1), CROAKY, 60)], things=notes(1.6, 15, HZ - 1, CROAKY, 4, s=0.8, seed=43))
S("croak3", 377, "mtnCalm", camera=crater(0.06, shake=IMPACT(0, 0.8)), vfx=[PUFF()], things=GREEN_SKY(9.5), sound="hit", shadow=FARSHADOW)
S("threehours", 378, "mtnCalm", [A("brian", 2.6, HZ, -12, "bigHappy", faces=[(381, "eyesClosedTalk"), (383, "scream"), (385, "laugh")], clips=[("armsUp", None), ("rest", 383), ("castUpBoth", 384)], y=TOPY, talk=True), A("cora", -3, HZ, 18, "worried", faces=[(381, "blank"), (384, "dotSmile")], look=[0.045, 0], y=TOPY)],
  cam([-0.5, 13.4, HZ], [-7, 15.4, HZ + 20], to=[5, 14.2, HZ + 17]), vfx=[hill(False), motes((0, 15, HZ - 1), CROAKY, 90, (22, 12, 8)), frogs((-6.5, -38.5, 6.5, -34.5), 20, y=TOPY, toward=(0, HZ), stop=99, size=1.0)],
  things=clock(-0.2, HZ - 2.6, 11, TOPY) + notes(0, 16, HZ - 2, CROAKY, 6, (12, 5, 3), 0.85, 45))
S("snoring", 386, "mtnCalm", camera=crater(0.1), vfx=[PUFF()], things=zees(18, 172, -225, 1.05), setParams={"lavaGlow": 0.25, "erupt": False, "houses": {"count": 30, "wall": "#cfc8bc", "roof": "#8a3a30", "lit": 0.8}}, shadow=FARSHADOW, motionBlur="off")
S("downtown", 390, "townNight", [A("nana", -2.2, -1.5, 8, "blank", look=[0, -0.045]), A("mayor", 1.2, -2.6, -6, "hollowShock", look=[0, -0.045]), A("barber", 4.2, -1.2, -16, "blank", look=[0, -0.045])], med(1.0, -2, side=2.0, dist=15.6, h=4.4),
  crowds=CHEERS(46, 0.0, "stunned", z0=-16, z1=-6))
S("stared", 394, "townNight", camera=cam([0, 2.6, -8], [0, 8, 14], to=[0, 23, 31]), crowds=[crowd([-24, -19, 24, 8], 190, "water", 0, 0.0, 47, mood="stunned"), crowd([-24, -19, 24, 8], 130, "fire", 0, 0.0, 48, mood="stunned"), crowd([-30, -2, 30, 16], 70, "choir", 0, 0.0, 49, mood="stunned")], sound="hit")
S("cleared", 398, "mtnCalm", [A("cora", -2.4, HZ, 14, "dotSmile", faces=[(400, "eyesClosedTalk"), (402, "smug")], clips=[("handUpQuick", 400)], y=TOPY)], close(-2.4, HZ, TOPY, side=1.6, dist=8.4), vfx=[hill(False), motes((-2.4, 14, HZ - 1), CROAKY, 20)], sound="whoosh")
S("shecroaked", 404, "mtnCalm", [A("cora", -2.4, HZ, 20, "eyesClosedTalk", faces=[(406, "scream")], clips=[("armsUp", 406)], y=TOPY, talk=True), A("brian", 2.6, HZ, -30, "blank", faces=[(406, "laugh")], look=[-0.045, 0], y=TOPY)],
  med(0, HZ, TOPY, side=-1, dist=14.4, h=4.5, shake=IMPACT(at(404, 406), 0.6)), vfx=[hill(False), motes((-2.4, 15, HZ - 1), CROAKY, 110)], things=notes(-2.4, 15.8, HZ - 2, CROAKY, 6, s=0.9, seed=51), sound="hit")

# ================================================================ 8. now (words 407-429)
S("bakerscroak", 407, "bakeryLate", [A("baker", 0.4, -4.8, 0, "scream", faces=[(410, "eyesClosedTalk"), (411, "bigHappy")], clips=[("reachForward", None)], talk=True)], cam([0, 3.8, -4], [-3.6, 5.2, 6.8], push=0.2, whip=8),
  vfx=[sit(-2.5, -1.9, 3.35, 0.85), sit(2.9, -2.4, 3.2, 0.75), motes((0, 6, -4), CROAKY, 30, (8, 6, 4), 0.14)], things=notes(0.4, 6.2, -4.4, CROAKY, 4, (4, 2, 1), 0.75, 53), sound="whoosh")
S("badly", 413, "squareLate", [A("brian", 0, -2, 0, "scream", faces=[(417, "bigHappy"), (419, "scream")], clips=[("armsUp", 415)], talk=True), A("nana", -4.2, -3.4, 22, "eyesClosedTalk", clips=[("castUpBoth", 416)], talk=True), A("mayor", 4.2, -3.4, -22, "scream", clips=[("armsUp", 417)], talk=True)],
  cam([0, 3.9, -3], [2.4, 4.6, 8.5], to=[5, 11.5, 17]), vfx=[sit(-2.2, 0.4, 0, 1.1), sit(2.6, 0.9, 0, 0.9), motes((0, 9, -8), CROAKY, 120, (30, 14, 12), 0.24)],
  things=notes(0, 8.4, -7, CROAKY, 12, (18, 6, 5), 1.0, 55), crowds=CHEERS(56, 0.8, "cheer", z0=-18, z1=-7))
S("musicclass", 422, "schoolLate", [A("brian", -1.6, -4.4, 12, "scream", faces=[(424, "bigHappy")], clips=[("castUpBoth", None)], talk=True)], cam([-0.8, 3.8, -5.4], [3.6, 6.4, 7.4], push=0.14),
  crowds=[crowd([-9.5, -2.5, -4.4, 1.5], 6, "water", 150, 0.4, 57, mood="cheer"), crowd([1.8, -9.6, 7, -5.6], 7, "fire", -25, 0.4, 58, mood="cheer"), crowd([-8, -10.5, -2.5, -8], 5, "water", 15, 0.4, 60, mood="cheer")], things=notes(-1.6, 6.8, -4.4, CROAKY, 5, s=0.8, seed=59))
S("thedoor2", 426, "schoolLate", [A("cora", 3.6, -8.0, -8, "deadpan", faces=[(428, "blank"), (429, "dotSmile")], clips=[("reachForward", 427)])], cam([4.6, 3.9, -9], [5.9, 5.1, 4.2], push=0.14), things=door(6.2, -10.5, 42) + note(1.2, 6.6, -9.4, CROAKY, 0.7))

# ---------------------------------------------------------------- live faces: nobody holds one expression for long
for i, s in enumerate(shots):
    end = fr(shots[i + 1]["cue"]) if i + 1 < len(shots) else fr(len(W) - 1) + 45
    n = end - fr(s["cue"])
    for a in s["actors"]:
        if len(a["faces"]) == 1 and n > 32:
            v = a["faces"][0]["v"]
            a["faces"].append({"f": int(n * 0.55), "v": PAIR.get(v, v)})

# ---------------------------------------------------------------- sound
import sounds_plan
placed, missing = sounds_plan.apply(shots)
print(f"{len(placed)} recorded sounds placed" + (f"; not in sfx/ yet: {', '.join(missing)}" if missing else ""))

story = {"audio": "audio/mountain-lullaby.wav", "names": ["Nana", "Cora", "Frog"], "sfx": ["Boom"], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots written")
