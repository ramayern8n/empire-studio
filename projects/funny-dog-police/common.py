"""Shared pieces of the dog-police funny remix: cast, look, helpers. Imported by make_final.py and make_sheets.py."""
import json, copy, os
D = os.path.dirname(os.path.abspath(__file__))
studio = json.load(open(os.path.join(D, "..", "..", "data", "cast.json"), encoding="utf-8"))

def cop(base, hair_color, skin=None):
    c = copy.deepcopy(base)
    if skin: c["skin"] = skin
    c["hair"] = {"style": "sidePart", "color": hair_color}
    c["outfit"] = {"torso": {"kind": "plain", "color": "#27418f"},
                   "sleeves": {"color": "#27418f", "length": 1.0, "cuff": "#1b2f6a"},
                   "legs": {"color": "#1c2238", "shoes": "#0e0e12"}}
    c["accessories"] = {"policeCap": "#1d3680"}
    return c

def brian_cop():
    """Brian as the passenger cop: his own backwards cap with the ES logo, his brown hair, his purple varsity jacket with the ES letters, plus a police badge."""
    c = copy.deepcopy(studio["brian"]); c["accessories"] = {"policeBadge": "#f2c230"}; return c

CAST = {"brianCop": brian_cop(), "kyleCop": cop(studio["kyle"], "#17171b"), "brian": studio["brian"]}
json.dump(CAST, open(os.path.join(D, "cast.json"), "w", encoding="utf-8"), indent=1)

# overcast city day: soft cool light, pale haze, grey cloud (the original is a grey winter morning)
LOOK = "DAY_COOL"
LOOK_O = {
  "sky": {"top": "#aeb7c4", "horizon": "#d7dbe0", "gradientHeight": 0.45, "haze": "#d4d8de", "hazeHeight": 0.05, "cloudLight": "#eef0f3", "cloudDark": "#a7afbb", "cloudCover": 0.6, "cloudScale": 1.0, "cloudSeed": 4},
  "fog": {"color": "#c9cdd3", "density": 0.0022},
  "lights": {"hemi": {"sky": "#e6ebf2", "ground": "#8a8680", "intensity": 1.15}, "key": {"color": "#fff4e4", "intensity": 2.0, "from": [-0.5, 0.85, 0.7], "shadow": True}},
}
def cam(keys, fov=47): return {"fov": fov, "keys": keys}
def shot(id, frames, actors, camera, vfx=None, params=None, **kw):
    s = {"id": id, "frames": frames, "set": "cityAvenue", "setParams": params or {}, "look": LOOK, "lookOverrides": LOOK_O,
         "actors": actors, "camera": camera, "vfx": vfx or []}
    s.update(kw); return s
