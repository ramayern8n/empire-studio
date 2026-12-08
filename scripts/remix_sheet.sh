#!/bin/bash
# Funny Remix REVIEW SHEET for a set (or any hero object): 8 views of the first shot's scene, one render, tiled 4x2.
# This is the sheet you show the user in every refinement round ("good, or refine?").
# usage (from the studio folder): scripts/remix_sheet.sh projects/<name> projects/<name>/views.json [out/<name>_sheet.jpg]
# views.json: [{"name":"establishing","pos":[x,y,z],"target":[x,y,z],"fov":47}, ...]  (up to 8, the first shot of final.json supplies set, look and actors)
cd "$(dirname "$0")/.." || exit 1
P="${1%/}"; V="$2"; NAME="$(basename "$P")"; OUT="${3:-out/${NAME}_sheet.jpg}"
[ -f "$P/final.json" ] && [ -f "$V" ] || { echo "need $P/final.json and the views file"; exit 1; }
python -I - "$P" "$V" <<'PY'
import json, copy, sys
p, v = sys.argv[1], sys.argv[2]
j = json.load(open(p + "/final.json", encoding="utf-8")); base = j["shots"]["shots"][0]; views = json.load(open(v, encoding="utf-8"))
tiles = []
for w in views[:8]:
    t = copy.deepcopy(base); t["frames"] = 1; t["startAt"] = 30; t["id"] = w["name"]
    t["camera"] = {"fov": w.get("fov", 47), "keys": [{"f": 0, "pos": w["pos"], "target": w["target"]}]}; tiles.append(t)
j["shots"]["shots"] = tiles; j.pop("audio", None)
json.dump(j, open(p + "/sheet.json", "w", encoding="utf-8"))
PY
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf "out/${NAME}_sheet"
npx remotion render src/index.ts Final "out/${NAME}_sheet" --props="$P/sheet.json" --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/${NAME}_sheet.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/${NAME}_sheet.log" | grep -a -i error | head -3; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/${NAME}_sheet/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 "$OUT" && echo "ok $OUT"
