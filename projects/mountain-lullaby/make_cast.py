"""Writes this video's cast.json: studio characters copied unchanged from data/cast.json, plus one-off characters.
usage (from the studio folder): .venv/Scripts/python projects/mountain-lullaby/make_cast.py"""
import json
studio = json.load(open("data/cast.json", encoding="utf-8"))
def C(skin, hair, hair_colour, torso, sleeves, legs):
    return {"skin": skin, "hair": {"style": hair, "color": hair_colour}, "outfit": {"torso": torso, "sleeves": sleeves, "legs": legs}}
def choir(skin, hair, hair_colour):
    return C(skin, hair, hair_colour, {"kind": "plain", "color": "#3f9a4a"}, {"color": "#3f9a4a", "cuff": "#f1e8d6"}, {"color": "#2b2726", "shoes": "#1c1a1a"})
cast = {
    "brian": studio["brian"],
    "nana": studio["nana"],
    "cora": C("#e2ae86", "long", "#e8c25a", {"kind": "plain", "color": "#22c4ea"}, {"color": "#22c4ea", "length": 0.5}, {"color": "#f1eee6", "shoes": "#22c4ea"}),
    "mayor": C("#d7a07c", "sidePart", "#d6d2c8", {"kind": "coat", "color": "#2352b4", "trim": "#e8b02c"}, {"color": "#2352b4", "cuff": "#f1eee6"}, {"color": "#20242e", "shoes": "#141416"}),
    "baker": studio["baker"],
    "guard": studio["guard"],
    "barber": C("#a96e48", "sidePart", "#17120f", {"kind": "stripes", "color": "#2b2726", "color2": "#efe9e2", "bands": 5}, {"color": "#2b2726", "length": 0.4}, {"color": "#33312f", "shoes": "#efe9e2"}),
    "baby": C("#f0c6a6", "bald", "#c9a878", {"kind": "plain", "color": "#f6d96a"}, {"color": "#f6d96a"}, {"color": "#f6d96a", "shoes": "#fbf3d8"}),
    "choirA": choir("#f0d2b4", "bob", "#3a2418"),
    "choirB": choir("#8a5a3a", "bun", "#17120f"),
}
json.dump(cast, open("projects/mountain-lullaby/cast.json", "w", encoding="utf-8"), indent=1)
for name, keys in (("main", ["brian", "nana", "cora", "mayor"]), ("support", ["baker", "barber", "baby", "choirA", "choirB"])):
    json.dump({"program": "sheet.cast", "props": {"cast": {k: cast[k] for k in keys}}}, open(f"projects/mountain-lullaby/sheet_{name}.json", "w", encoding="utf-8"))
assert cast["brian"] == studio["brian"]
print(len(cast), "characters written")
