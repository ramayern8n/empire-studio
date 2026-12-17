"""Writes final.json for the dog-candles remix (Roblox part only, 720x1280, no captions).
usage: python -I projects/funny-dog-candles/make_final.py --sheet
--sheet: 8 review tiles -> sheet.json.  (timed shots come after the sheet is approved)"""
import copy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

brian = copy.deepcopy(studio["brian"])
# after the blast: the same Brian, covered in soot
soot = copy.deepcopy(brian)
soot["skin"] = "#54392c"
soot["hair"]["color"] = "#2a1a14"; soot["hair"]["hat"] = "#2e1048"
t = soot["outfit"]["torso"]; t["color"] = "#2e1048"; t["strip"] = "#8d8078"; t["trim"] = "#7a6e66"
soot["outfit"]["sleeves"].update({"color": "#2e1048", "cuff": "#7a6e66"})
soot["accessories"] = {"soot": True}
cast = {"brian": brian, "brianSoot": soot}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "PARTY_EVENING"
RED, CORGI = [-1.4, 0, -0.5], [1.4, 0, -0.5]
CAKE = [-0.25, 0.95, 2.0]
BUTT_YAW = 146                                   # the corgi's rear points at the cake
def K(f, v): return {"f": f, "v": v}
def dog(kind, pos, yaw, face, **kw):
    d = {"type": "pupDog", "kind": kind, "scale": 0.84, "keys": [{"f": 0, "pos": pos}], "yaw": [K(0, yaw)], "faces": [K(0, face)], "blink": False}
    d.update({k: ([K(0, v)] if k in ("headYaw", "headPitch", "headRoll", "aim", "look") else v) for k, v in kw.items()})
    return d
def cake(**kw): return {"type": "birthdayCake", "pos": CAKE, "scale": 0.92, **kw}
def cam(pos, target, fov): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
MAIN = cam([0, 4.5, 12.4], [0, 2.15, 0], 42)
def tile(name, camera, vfx, actors=(), **kw):
    return {"id": name, "frames": 1, "startAt": 30, "set": "livingRoom", "look": LOOK, "shadow": {"focus": [0, 1, 0], "extent": 11},
            "actors": list(actors), "camera": camera, "vfx": vfx, "motionBlur": "off", **kw}
def actor(who, pos, clips, face, yaw=0, **kw):
    return {"character": who, "pos": pos, "yaw": yaw, "clips": [{"clip": c, "at": a} for c, a in clips], "faces": [{"f": 0, "v": face}], "blink": False, **kw}

tiles = [
    # 1. the moment of the real clip: the brown dog stares, the corgi's rear is at the candles
    tile("v1_original", MAIN, [dog("red", RED, 8, "serious", headPitch=8, look=[8, 12]), dog("corgi", CORGI, BUTT_YAW, "cheeky", headYaw=-95), cake()]),
    # 2. both facing us
    tile("v2_faces", cam([0, 4.3, 13.0], [0, 2.3, 0], 40), [dog("red", RED, 10, "serious"), dog("corgi", CORGI, -12, "curious", headRoll=7), cake()]),
    # 3 and 4. faces up close
    tile("v3_red", cam([-0.3, 3.5, 6.2], [-1.4, 3.15, -0.1], 33), [dog("red", RED, 14, "wow"), cake()]),
    tile("v4_corgi", cam([0.2, 2.9, 6.0], [1.35, 2.45, 0], 33), [dog("corgi", CORGI, -16, "happy", headRoll=-6), cake()]),
    # 5. taking aim
    tile("v5_aim", cam([-0.6, 3.6, 11.0], [0.1, 2.0, 0], 40),
         [dog("red", RED, 24, "scared", look=[20, 6]), dog("corgi", CORGI, BUTT_YAW, "effort", aim=1, headYaw=-126), cake(lean=26),
          {"type": "fartPuff", "pos": [0.75, 1.55, 0.55], "dir": [-0.75, 0.3, 0.75], "t0": 18, "dur": 9}]),
    # 6. Brian walks in with the present: the candles are out
    tile("v6_brian", cam([0, 4.9, 13.0], [0, 2.9, -0.5], 44),
         [dog("red", RED, 8, "wow", headYaw=30, headPitch=-14), dog("corgi", CORGI, BUTT_YAW, "happy", headYaw=-95, wag=1), cake(outAt=8)],
         [actor("brian", [0.0, -2.05], [("holdGift", -20)], "surprised", prop="gift")]),
    # 7. he lights every candle again
    tile("v7_relight", cam([-2.6, 3.8, 9.8], [0.0, 2.7, 0.4], 42),
         [dog("red", [-2.1, 0, -0.6], 24, "curious", look=[18, 8]), dog("corgi", [2.0, 0, -0.5], -30, "happy", wag=1), cake()],
         [actor("brian", [0.75, -0.2], [("reachForward", -20), ("leanIn", -20)], "amazed", yaw=-4, prop="lighter")]),
    # 8. after the blast
    tile("v8_soot", cam([0.3, 4.9, 7.0], [-0.15, 4.5, -1.9], 34),
         [cake(roast=True), {"type": "steam", "pos": [0.0, 6.0, -1.2], "count": 11, "spread": 1.1, "rise": 1.7, "size": 1.2, "color": "#4e4844", "opacity": 0.9, "period": 50}],
         [actor("brianSoot", [0.0, -1.9], [("holdUp", -20)], "sootStare", prop="lighter")]),
]
sys.path.insert(0, D)
from shots import SHOTS
mode = "sheet" if "--sheet" in sys.argv else "board" if "--board" in sys.argv else "final"
if mode == "sheet":
    out = tiles
elif mode == "board":
    out = []
    for sh in SHOTS:
        for u in (0.3, 0.85):
            t2 = copy.deepcopy(sh); t2["startAt"] = int(round(u * (sh["frames"] - 1))); t2["frames"] = 1; t2["id"] = f'{sh["id"]}_{int(u * 100)}'; t2["motionBlur"] = "off"; out.append(t2)
else:
    out = SHOTS
total = sum(x["frames"] for x in out)
doc = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": out, "cast": cast}, "captions": []}
if mode == "final" and os.path.exists(os.path.join(D, "..", "..", "public", "dog_candles_roblox_audio.wav")):
    doc["audio"] = "dog_candles_roblox_audio.wav"
json.dump(doc, open(os.path.join(D, mode + ".json"), "w", encoding="utf-8"), indent=1)
print(f"{len(out)} shots, {total} frames = {total/30:.2f} s")
