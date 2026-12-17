"""python pick.py 0,2,5-8 [fracs 0.3,0.85] -> board_sel.json with just those shots"""
import json, pathlib, sys
here = pathlib.Path(__file__).parent
d = json.loads((here / "final.json").read_text(encoding="utf-8"))["shots"]
ids = []
pairs = [tuple(map(int, p.split(":"))) for p in sys.argv[1].split(",") if ":" in p]
for part in [p for p in sys.argv[1].split(",") if ":" not in p]:
    a, _, b = part.partition("-"); ids += range(int(a), int(b or a) + 1)
fracs = [float(f) for f in (sys.argv[2] if len(sys.argv) > 2 else "0.3,0.85").split(",")]
out = [{**d["shots"][i], "startAt": int(d["shots"][i]["frames"] * f), "frames": 1, "id": f"s{i:02d}_{k}"} for i in ids for k, f in enumerate(fracs)]
out += [{**d["shots"][i], "startAt": f, "frames": 1, "id": f"s{i:02d}_f{f}"} for i, f in pairs]
(here / "board_sel.json").write_text(json.dumps({"captions": [], "shots": {**d, "shots": out}}), encoding="utf-8")
print(len(out), "stills")
