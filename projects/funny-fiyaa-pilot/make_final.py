"""Writes final.json for the FIYAA pilot (Roblox part only, 720x1280, no audio, no captions).
usage: python -I projects/funny-fiyaa-pilot/make_final.py  -> projects/funny-fiyaa-pilot/final.json (+ cast.json)
Shots are hand-timed in frames (the funny-remix format has no narration, so no words.json)."""
import json, copy, os
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))
def tint(c, skin, hairc=None, torso=None):
    c = copy.deepcopy(c); c["skin"] = skin
    if hairc: c["hair"]["color"] = hairc
    return c
brian = copy.deepcopy(studio["brian"]); brian["accessories"] = {"bib": "#ffe066"}
nana = studio["nana"]
cast = {
  "brian": brian,
  "brianSoot": tint(brian, "#6e5a4c", "#2b1a10"),
  "nana": nana,
  "nanaSoot": tint(nana, "#7a5a48", "#6a6560"),
  "chef": {"model": "detailed", "skin": "#e0a878",
           "hair": {"style": "bakerHat", "color": "#fbfaf6", "hat": "#fbfaf6"},
           "outfit": {"torso": {"kind": "baker", "color": "#f6f4ee", "apron": "#c8281e"}, "sleeves": {"color": "#f6f4ee", "length": 0.8, "cuff": "#ebe7dc"}, "legs": {"color": "#2b2b30", "shoes": "#1a1a1e"}}},
  "chefBurnt": {"model": "detailed", "skin": "#7a5a46",
           "hair": {"style": "sidePart", "color": "#1a1410"},
           "outfit": {"torso": {"kind": "baker", "color": "#bdb9b2", "apron": "#6a2018"}, "sleeves": {"color": "#bdb9b2", "length": 0.8, "cuff": "#a8a49c"}, "legs": {"color": "#2b2b30", "shoes": "#1a1a1e"}}},
  "josh": studio["josh"], "kyle": studio["kyle"], "guard": studio["guard"],
}
json.dump(cast, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

LOOK = "INTERIOR_NEUTRAL"
LOOK_O = {"lights": {"hemi": {"sky": "#c4aedc", "ground": "#40303a", "intensity": 1.25}, "key": {"color": "#ffd9a8", "intensity": 1.5, "from": [0.5, 0.9, 0.4], "shadow": True}},
          "fog": {"color": "#2a1e30", "density": 0.0006}}
SHADOW = {"focus": [0, 3, 0], "extent": 30}
Y_SIT = -0.8
def diner(ch, x, z, yaw, face="smug", clips=None, **kw):
    a = {"character": ch, "pos": [x, z], "y": Y_SIT, "yaw": yaw, "faces": [{"f": 0, "v": face}], "clips": clips or [{"clip": "rest", "at": 0}]}
    a.update(kw); return a
CHEF = dict(x=3.0, z=5.3)
def chef(ch="chef", faces=None, clips=None):
    return {"character": ch, "pos": [CHEF["x"], CHEF["z"]], "yaw": 180, "prop": "bottle", "faces": faces or [{"f": 0, "v": "confident"}], "clips": clips or [{"clip": "reachForward", "at": 0}]}
BASE_DINERS = [diner("josh", -3, 5.8, 180), diner("kyle", -7.5, 5.8, 180), diner("guard", -5, -5.8, 0)]
FIRE0 = [3.6, 3.12, 1.7]  # flame base on the plate
def cam(keys, fov=47): return {"fov": fov, "keys": keys}
def shot(id, frames, actors, camera, vfx=None, params=None, **kw):
    s = {"id": id, "frames": frames, "set": "hibachi", "setParams": params or {}, "look": LOOK, "lookOverrides": LOOK_O, "shadow": SHADOW, "actors": actors, "camera": camera, "vfx": vfx or []}
    s.update(kw); return s
BRIAN = (8.5, -5.8); NANA = (6.0, -5.8)

shots = []
# 1. wide, low, like the original: the chef squirts the plate
shots.append(shot("s1_wide", 60, [chef(), diner("nana", *NANA, 0, "worried"), diner("brian", *BRIAN, 0, "neutralTalk")] + BASE_DINERS,
    cam([{"f": 0, "pos": [14.6, 4.0, 2.0], "target": [2.5, 4.3, 3.4]}, {"f": 59, "pos": [13.4, 4.0, 2.0], "target": [2.5, 4.3, 3.4]}])))
# 2. detail: nozzle and the first small flame
shots.append(shot("s2_ignite", 45, [chef()] + BASE_DINERS[:2],
    cam([{"f": 0, "pos": [6.4, 5.0, -2.2], "target": [4.2, 4.3, 2.8]}, {"f": 44, "pos": [6.0, 4.9, -1.6], "target": [4.2, 4.3, 2.8]}], 40),
    vfx=[{"type": "fireColumn", "pos": [5.0, 3.75, 1.9], "radius": 0.5, "puffs": 26, "gain": 1.0, "light": 6, "reach": 14, "heightKeys": [{"f": 0, "h": 0}, {"f": 14, "h": 0}, {"f": 17, "h": 1.4}, {"f": 44, "h": 2.2}]}]))
# 3. the fireball rises to the hood
shots.append(shot("s3_fireball", 45, [chef()] + BASE_DINERS[:2],
    cam([{"f": 0, "pos": [15.5, 3.9, 3.4], "target": [0, 4.5, 3.2]}, {"f": 44, "pos": [14.5, 3.7, 3.4], "target": [0, 8.0, 3.2]}]),
    vfx=[{"type": "fireColumn", "pos": FIRE0, "radius": 1.8, "light": 30, "heightKeys": [{"f": 0, "h": 3}, {"f": 30, "h": 10.5}, {"f": 44, "h": 11.5}]}]))
# 4. whip pan to Brian in the bib
shots.append(shot("s4_brian", 45, [diner("nana", *NANA, 0, "hollowShock"), diner("brian", *BRIAN, 0, "amazed", [{"clip": "cheerLoop", "at": 14}])],
    cam([{"f": -1, "pos": [12.6, 4.5, 3.0], "target": [-2, 5.0, 2.0]}, {"f": 5, "pos": [12.6, 4.5, 3.0], "target": [7.6, 4.0, -5.8], "ease": "easeOutCubic"}, {"f": 44, "pos": [12.2, 4.4, 2.6], "target": [7.6, 4.0, -5.8]}], 45),
    vfx=[{"type": "fireColumn", "pos": FIRE0, "radius": 1.8, "light": 30, "heightKeys": [{"f": 0, "h": 11.5}, {"f": 44, "h": 11.5}]}]))
# 5. ESCALATION: the column punches through the ceiling
HOLE = [3.6, 1.8, 4.5]
shots.append(shot("s5_burst", 75, [chef(faces=[{"f": 0, "v": "confident"}, {"f": 20, "v": "scream"}])] + [dict(d, faces=[{"f": 0, "v": "smug"}, {"f": 22, "v": "scream"}], clips=[{"clip": "rest", "at": 0}, {"clip": "scared", "at": 22}]) for d in BASE_DINERS],
    cam([{"f": 0, "pos": [17.0, 2.8, 5.5], "target": [3.6, 7.0, 2.2]}, {"f": 24, "pos": [16.5, 2.8, 5.5], "target": [3.6, 9.0, 2.2]}, {"f": 44, "pos": [16.0, 2.8, 5.5], "target": [3.6, 15.0, 2.2]}, {"f": 74, "pos": [15.0, 2.8, 5.5], "target": [3.6, 19.0, 2.2]}], 56),
    params={"hole": HOLE, "hood": False},
    vfx=[{"type": "ceilingBurst", "pos": [HOLE[0], HOLE[1]], "y": 14, "half": HOLE[2], "t0": 22, "hood": {"y": 11, "size": [8.5, 2.6, 6.5], "pos": [3.6, 1.8]}},
         {"type": "fireColumn", "pos": FIRE0, "radius": 1.5, "puffs": 70, "gain": 0.42, "coreFrac": 0.12, "light": 45, "reach": 45, "heightKeys": [{"f": 0, "h": 11.5}, {"f": 22, "h": 12}, {"f": 34, "h": 40}, {"f": 74, "h": 60}]},
         {"type": "embers", "count": 500, "box": [24, 30, 24], "centre": [0, 16, 2], "size": 0.3}]))
# 6. the chef, hat gone, looks at the empty bottle
shots.append(shot("s6_chef", 45, [chef("chefBurnt", faces=[{"f": 0, "v": "hollowShock"}], clips=[{"clip": "rest", "at": 0}])],
    cam([{"f": 0, "pos": [4.6, 5.3, -1.6], "target": [3.0, 4.9, 5.8]}, {"f": 44, "pos": [4.2, 5.2, -0.8], "target": [3.0, 4.9, 5.8]}], 45),
    params={"hole": HOLE, "hood": False},
    vfx=[{"type": "ceilingBurst", "pos": [HOLE[0], HOLE[1]], "y": 14, "half": HOLE[2], "t0": -200, "hood": {"y": 11, "size": [8.5, 2.6, 6.5], "pos": [3.6, 1.8]}},
         {"type": "embers", "count": 300, "box": [14, 14, 14], "centre": [3, 6, 4], "size": 0.1, "rise": -0.5}]))
# 7. Brian, sooty and delighted, held
shots.append(shot("s7_close", 60, [diner("nanaSoot", 6.1, -5.8, 0, "hollowShock"), diner("brianSoot", *BRIAN, 0, "amazed", [{"clip": "rest", "at": 0}], look=[0, -0.03], faces=[{"f": 0, "v": "amazed"}, {"f": 24, "v": "laugh"}])],
    cam([{"f": 0, "pos": [8.7, 4.3, 3.2], "target": [7.4, 4.3, -5.8]}, {"f": 59, "pos": [8.5, 4.3, 2.4], "target": [7.4, 4.3, -5.8]}], 40),
    params={"hole": HOLE, "hood": False},
    vfx=[{"type": "ceilingBurst", "pos": [HOLE[0], HOLE[1]], "y": 14, "half": HOLE[2], "t0": -200, "hood": {"y": 11, "size": [8.5, 2.6, 6.5], "pos": [3.6, 1.8]}},
         {"type": "fireColumn", "pos": [2, 3.1, 0], "radius": 1.5, "light": 16, "heightKeys": [{"f": 0, "h": 6}]},
         {"type": "embers", "count": 260, "box": [12, 12, 12], "centre": [8, 7, -2], "size": 0.1, "rise": -0.5}]))

import sys
if "--board" in sys.argv:   # one frame per tile: for the look check (render with --sequence, then tile)
    picks = [int(x) for x in sys.argv[sys.argv.index("--board") + 1:]] if len(sys.argv) > sys.argv.index("--board") + 1 else []
    tiles = []
    for sh in shots:
        for u in (0.25, 0.85):
            t = copy.deepcopy(sh); t["frames"] = 1; t["startAt"] = int(round(u * (sh["frames"] - 1))); t["id"] += f"_{t['startAt']}"; tiles.append(t)
    shots = tiles
total = sum(s["frames"] for s in shots)
json.dump({"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast}, "captions": [], "audio": "fiyaa_roblox_audio.wav"}, open(os.path.join(D, "board.json" if "--board" in sys.argv else "final.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots, {total} frames = {total/30:.2f} s")
