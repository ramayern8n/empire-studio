"""writes cast.json: the studio's characters plus the variants this story needs (one shoe, no hat, rich suit)"""
import copy, json, pathlib

here = pathlib.Path(__file__).parent
base = json.loads((here.parent / "grandma-soup" / "cast.json").read_text(encoding="utf-8"))
CAST = {k: copy.deepcopy(base[k]) for k in ("brian", "kyle", "josh", "nana")}


def variant(name, of, **legs):
    CAST[name] = copy.deepcopy(of)
    CAST[name]["outfit"]["legs"].update(legs)
    return CAST[name]


variant("joshSock", base["josh"], sockL=True)
variant("kyleSock", base["kyle"], sockR=True)
CAST["man"] = copy.deepcopy(base["stranger"])
variant("manSock", base["stranger"], sockL=True)
CAST["baker"] = copy.deepcopy(base["judge"])
CAST["bakerNoHat"] = copy.deepcopy(base["judge"])
CAST["bakerNoHat"]["hair"] = {"style": "short", "color": "#6b4a2f"}
rich = CAST["bakerRich"] = copy.deepcopy(CAST["bakerNoHat"])
rich["outfit"] = {"torso": {"kind": "coat", "color": "#1c1d24", "trim": "#f2c23c"}, "sleeves": {"color": "#1c1d24", "cuff": "#f4f4f0"},
                  "legs": {"color": "#1c1d24", "shoes": "#0e0e10"}}
rich["accessories"] = {"glasses": "#0a0a0c"}
(here / "cast.json").write_text(json.dumps(CAST, indent=1), encoding="utf-8")
