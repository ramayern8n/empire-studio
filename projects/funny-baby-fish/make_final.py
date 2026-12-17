"""Writes the shot files of the baby and fish remix (Roblox part, 720x1280, no captions).
usage: python -I projects/funny-baby-fish/make_final.py [--sheet | --board]
no option: final.json.  --board: two frames per shot -> board.json.  --sheet: the fish review sheet -> sheet.json."""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
baby = copy.deepcopy(studio["brian"]); baby.setdefault("accessories", {})["fishBib"] = "#fdf4e8"
cast = {"baby": baby, "josh": studio["josh"], "nana": studio["nana"], "kyle": studio["kyle"]}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "AQUARIUM"
SAND = 3.0                                   # the tank floor above the hall's carpet
IN = [0, SAND + 0.18, -0.35]                 # the fish's seat in the tube
OUT = [0, SAND + 0.18, 1.22]                 # leaning out of the tube toward the glass
BS, BY = 0.62, 1.55                          # baby size and feet height: its eyes level with the fish's
BZ = 3.9                                     # where the baby is held, in front of the glass (z = 2.7)

def Cm(f, pos, target, ease=None): return {"f": f, "pos": pos, "target": target, **({"ease": ease} if ease else {})}
def move(keys, fov=32, **kw): return {"fov": fov, "keys": keys, **kw}
def K(f, v, ease=None): return {"f": f, "v": v, **({"ease": ease} if ease else {})}
def P(f, pos, ease=None): return {"f": f, "pos": pos, **({"ease": ease} if ease else {})}
def faces(*pairs): return [{"f": f, "v": v} for f, v in pairs]
def fish(keys, **kw): return {"type": "fish", "keys": keys, "scale": kw.pop("scale", 0.92), **kw}
def hero(fs, pos=None, z=BZ, lean=None, clips=None, **kw):
    a = {"character": "baby", "pos": pos or [0, z], "y": BY, "scale": BS, "yaw": 180, "clips": [{"clip": c, "at": t} for c, t in (clips or [("babyHeld", 0)])],
         "faces": fs, "blink": False, "contactShadow": 0, **kw}
    if lean: a["pitchKeys"] = lean
    return a
def josh(fs, pos=None, yaw=180, clips=None, **kw):
    return {"character": "josh", "pos": pos or [0, BZ + 1.75], "yaw": yaw, "clips": [{"clip": c, "at": t} for c, t in (clips or [("holdBaby", 0)])], "faces": fs, **kw}
def visitors():
    return [{"character": "nana", "pos": [-10.4, 3.9], "yaw": 100, "faces": faces((0, "neutralTalk"))},
            {"character": "kyle", "pos": [-10.6, 7.6], "yaw": 80, "clips": [{"clip": "pointUp", "at": 4}], "faces": faces((0, "bigHappy"))}]
def shot(id, frames, camera, vfx, actors=None, tank=None, **kw):
    s = {"id": id, "frames": frames, "set": "aquarium", "setParams": {"sand": SAND, "hall": True, **(tank or {})}, "look": LOOK,
         "shadow": {"focus": [0, 3.5, 3], "extent": 9}, "actors": actors or [], "camera": camera, "vfx": vfx, "motionBlur": "off"}
    s.update(kw); return s
def lean(f0, f1, a, b): return [K(0, a), K(f0, a), K(f1, b, "easeInOutSine")]
def shake(f0, f1, amp): return [{"f0": f0, "f1": f1, "ampDeg": [amp, amp], "mode": "random", "decay": 0.8}]

SIDE_POS, SIDE_AT = [8.3, 4.9, 1.3], [0, 4.25, 3.5]
shots = []
# 1. as in the real clip: the baby in profile, staring
shots.append(shot("s1_stare", 60, move([Cm(0, SIDE_POS, SIDE_AT), Cm(59, [7.6, 4.85, 1.4], SIDE_AT, "easeOutSine")], 28),
    [fish([P(0, IN)])],
    [hero(faces((0, "pouting"), (34, "pout")), lean=lean(20, 50, 6, 11), clips=[("babyHeld", 0), ("lookRightABit", 0)]), josh(faces((0, "neutralTalk")))] + visitors()))
# 2. the whip to the tank: the grumpy fish
gone = lambda x, z: [{"f": 0, "pos": [x, z]}, {"f": 9, "pos": [x, z]}, {"f": 10, "pos": [40, 40]}]
shots.append(shot("s2_reveal", 48,
    move([Cm(0, SIDE_POS, SIDE_AT), Cm(6, SIDE_POS, SIDE_AT), Cm(15, [3.2, 8.3, 9.6], [0, 4.0, 0], "easeOutCubic"), Cm(47, [1.6, 6.2, 7.0], [0, 4.25, 0], "easeInOutSine")], 34),
    [fish([P(0, IN)], mouth=[K(0, 0), K(30, 0), K(35, 0.8), K(42, 0)])],
    [hero(faces((0, "pout")), path=gone(0, BZ), yawKeys=[K(0, 180)], clips=[("babyHeld", 0), ("lookRightABit", 0)]), josh(faces((0, "neutralTalk")), path=gone(0, BZ + 1.75), yawKeys=[K(0, 180)])], motionBlur=[[6, 15]]))
# 3. face to face through the glass, both creeping closer
shots.append(shot("s3_closer", 66, move([Cm(0, [12.6, 5.35, 5.0], [0, 4.2, 2.65]), Cm(65, [11.4, 5.0, 4.5], [0, 4.35, 2.55], "easeInSine")], 34),
    [fish([P(0, [0, SAND + 0.18, 0.45]), P(8, [0, SAND + 0.18, 0.45]), P(62, OUT, "easeInOutSine")])],
    [hero(faces((0, "pout"), (40, "strain")), z=4.1, lean=lean(8, 62, 8, 20), clips=[("babyHeld", 0), ("lookRightABit", 0)], path=[{"f": 0, "pos": [0, 4.1]}, {"f": 8, "pos": [0, 4.1]}, {"f": 62, "pos": [0, 3.62]}], yawKeys=[K(0, 180)]),
     josh(faces((0, "neutralTalk")), path=[{"f": 0, "pos": [0, 5.85]}, {"f": 8, "pos": [0, 5.85]}, {"f": 62, "pos": [0, 5.37]}], yawKeys=[K(0, 180)])]))
# 4. eyes. The baby's trembles; the fish's does not move at all
twitch = faces((0, "strain"), (11, "pouting"), (13, "strain"), (18, "pouting"), (20, "strain"), (23, "pouting"), (25, "strain"))
FACE = dict(z=3.5, lean=[K(0, 16)])
shots.append(shot("s4a_eyes", 30, move([Cm(0, [0.3, 4.35, -0.2], [0, 4.2, 3.3]), Cm(29, [0.25, 4.35, 0.2], [0, 4.2, 3.3])], 27, shake=shake(10, 29, 0.25)),
    [], [hero(twitch, **FACE)], tank={"tube": False, "kelp": False}))
shots.append(shot("s4b_fisheyes", 24, move([Cm(0, [0.15, 4.62, 5.6], [0, 4.4, 1.4]), Cm(23, [0.12, 4.6, 5.3], [0, 4.4, 1.4])], 33),
    [fish([P(0, OUT)], wag=-1)], tank={"glass": True}))
# 5. he blinks
BLINK = 9
shots.append(shot("s5_blink", 30, move([Cm(0, [0.5, 4.55, -1.6], [0, 4.4, 3.4]), Cm(29, [0.45, 4.55, -1.2], [0, 4.4, 3.4])], 29, shake=shake(17, 28, 1.6)),
    [{"type": "popFlash", "pos": [0, 4.4, 2.6], "t0": 17, "size": 1.5}, {"type": "bubbles", "pos": [0, 3.9, 2.3], "box": [2.2, 1.6, 0.3], "t0": 17, "every": 0.3, "count": 36, "rise": 0.11, "size": 0.075}],
    [hero(faces((0, "strain"), (BLINK, "shut"), (BLINK + 7, "poutShock")), **FACE), josh(faces((0, "neutralTalk")), pos=[0, 5.25])], tank={"tube": False, "kelp": False}))
# 6. swapped: Josh is holding a very pleased fish in Brian's cap and bib. Then he looks down
HOLD = [1.75, 2.2, 7.0]
shots.append(shot("s6_swapped", 57, move([Cm(0, [10.6, 5.0, 7.9], [0.55, 3.9, 6.75]), Cm(34, [9.6, 4.9, 7.8], [0.6, 3.95, 6.75], "easeOutSine"), Cm(56, [8.9, 4.8, 7.6], [0.65, 3.8, 6.75], "easeInOutSine")], 33),
    [fish([P(0, HOLD)], scale=0.74, cap=True, bib="#fdf4e8", yaw=[K(0, 62)], lids=[K(0, 0.46), K(20, 0.55)], mouth=[K(0, 0), K(12, 0), K(17, 0.7), K(23, 0)], wag=1.5),
     {"type": "popFlash", "pos": [1.9, 3.1, 7.0], "t0": -2, "size": 2.0},
     {"type": "bubbles", "pos": [1.6, 3.2, 7.0], "box": [1.8, 1.2, 1.8], "t0": -6, "every": 0.5, "count": 18, "rise": 0.09, "size": 0.09, "life": 30}],
    [josh(faces((0, "happyArcs"), (32, "blank"), (38, "hollowShock")), pos=[0, 7.0], yaw=90, clips=[("holdFish", 0), ("lookDownSlow", 26)])], shadow={"focus": [0.5, 3, 7], "extent": 7}))
# 7. Josh walks off with it; over his shoulder, the fish waves goodbye
walk = lambda x0, x1: [{"f": 0, "pos": [x0, 6.5]}, {"f": 35, "pos": [x1, 6.5]}]
shots.append(shot("s7_bye", 36, move([Cm(0, [9.6, 5.2, 6.4], [-0.6, 4.35, 6.0]), Cm(35, [9.6, 5.2, 6.4], [-1.2, 4.35, 6.0])], 31),
    [fish([P(0, [1.25, 3.7, 5.3]), P(35, [-0.95, 3.7, 5.3], "linear")], scale=0.74, cap=True, bib="#fdf4e8", yaw=[K(0, 90)], lids=[K(0, 0.45)], wave=[K(0, 0), K(6, 1, "backOut")], wag=1)],
    [josh(faces((0, "happyArcs")), pos=[0.2, 6.5], yaw=-90, clips=[("walk", 0), ("carryShoulder", 0)], path=walk(0.2, -2.0))], shadow={"focus": [-0.5, 3, 6], "extent": 7}))
# 8. and Brian is in the tube, under water, with the same face. Then he understands
UNDER = {"fog": {"color": "#1d6374", "density": 0.022}, "lights": {"hemi": {"sky": "#b4f0ff", "ground": "#3a5a58", "intensity": 1.45}, "key": {"color": "#e4fbff", "intensity": 2.0, "from": [-0.3, 0.75, 0.8], "shadow": True}}}
inside = {"character": "baby", "pos": [0, -0.2], "y": 0.2, "scale": 0.9, "yaw": 0, "contactShadow": 0, "blink": False, "clips": [{"clip": "rest", "at": 0}],
          "faces": faces((0, "pout"), (30, "poutShock"))}
shots.append(shot("s8_tube", 69, move([Cm(0, [0.7, 5.5, 8.6], [0, 4.3, 0.2]), Cm(29, [0.5, 5.2, 7.6], [0, 4.4, 0.2], "easeInOutSine"), Cm(35, [0.35, 4.95, 5.9], [0, 4.45, 0.2], "easeOutCubic"), Cm(68, [0.3, 4.9, 5.5], [0, 4.45, 0.2], "easeOutSine")], 30),
    [{"type": "bubbles", "pos": [0.8, 4.0, 0.75], "box": [0.2, 0.1, 0.2], "t0": 8, "every": 5, "count": 12, "rise": 0.055, "size": 0.085},
     {"type": "bubbles", "pos": [0, 4.5, 1.8], "box": [4.5, 3.0, 1.0], "t0": -60, "every": 4, "count": 26, "rise": 0.03, "size": 0.045, "loop": True, "life": 60}],
    [inside], tank={"hall": False, "glass": False}, lookOverrides=UNDER))

def write(name, list_):
    j = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": list_, "cast": cast}, "captions": [], "audio": "funny-baby-fish_roblox_audio.wav"}
    if name != "final.json": j.pop("audio")
    json.dump(j, open(os.path.join(D, name), "w", encoding="utf-8"))

if "--sheet" in sys.argv:
    def view(n, pos, target, fov, vfx, tube=True, kelp=True):
        return {"id": n, "frames": 1, "startAt": 20, "set": "aquarium", "setParams": {"tube": tube, "kelp": kelp}, "look": LOOK,
                "shadow": {"focus": [0, 1.5, 0], "extent": 9}, "actors": [], "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}, "vfx": vfx, "motionBlur": "off"}
    at, FREE = [0, 0.18, -0.35], [0, 0.5, 0.6]
    one = lambda p, s=0.92, **kw: fish([P(0, p)], scale=s, **kw)
    write("sheet.json", [
        view("v1", [3.4, 5.6, 9.6], [0, 1.2, 0], 36, [one(at)]), view("v2", [0.5, 2.0, 6.2], [0, 1.15, 0], 32, [one(at)]),
        view("v3", [2.6, 2.3, 5.2], [0, 1.1, 0.2], 34, [one(at)]), view("v4", [-1.2, 1.9, 5.6], [0, 1.1, 0], 32, [one(at, mouth=[K(0, 1)])]),
        view("v5", [15.5, 3.4, 0.6], [0, 1.2, -0.1], 34, [one(FREE, 1)], False), view("v6", [4.0, 3.8, 10.8], [0.2, 1.3, -0.3], 34, [one(FREE, 1, wave=[K(0, 1)], yaw=[K(0, -20)])], False),
        view("v7", [0.8, 2.9, 8.2], [0, 1.2, 0], 34, [one(FREE, 1, cap=True, bib="#fdf4e8", lids=[K(0, 0.42)])], False),
        view("v8", [10.5, 5.0, -7.0], [0, 1.3, -0.3], 34, [one(FREE, 1, cap=True, bib="#fdf4e8")], False, False)])
    print("sheet.json")
elif "--board" in sys.argv:
    tiles = []
    for s in shots:
        for k, q in enumerate((0.3, 0.95)):
            t = copy.deepcopy(s); t["startAt"] = int((s["frames"] - 1) * q); t["frames"] = 1; t["id"] = f"{s['id']}_{k}"; tiles.append(t)
    write("board.json", tiles); print("board.json", len(tiles))
else:
    write("final.json", shots); print("final.json", sum(s["frames"] for s in shots), "frames")
