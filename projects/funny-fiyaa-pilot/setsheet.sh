#!/bin/bash
# usage: setsheet.sh -> out/fiyaa_setsheet.jpg : 8 views of the hibachi set (set review sheet), half scale, tiled 4x2
cd "$(dirname "$0")/../.." || exit 1
python -I - <<'PY'
import json, copy
j = json.load(open("projects/funny-fiyaa-pilot/final.json")); sh = j["shots"]["shots"][0]
views = [("establishing", [14.6,4.0,2.0], [2.5,4.3,3.4], 47), ("wide", [17,7.5,10], [0,3.5,0], 50), ("place settings", [-1.5,5.8,-0.2], [-4,3.2,-3.65], 45),
         ("food on the griddle", [-0.5,6.2,7.2], [-3.8,3.2,0.3], 48), ("hood", [10,3.8,-3.5], [3.6,10.5,1.8], 55), ("back of the room", [8,6,3], [-24,5,-2], 55),
         ("chairs and diners", [-9,7,-4], [-20,4,-9.5], 50), ("chef bottle", [6.2,5.0,-0.2], [4.3,4.1,3.2], 40)]
tiles = []
for name, pos, tgt, fov in views:
    t = copy.deepcopy(sh); t["frames"] = 1; t["startAt"] = 30; t["id"] = name; t["camera"] = {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]}; tiles.append(t)
j["shots"]["shots"] = tiles; json.dump(j, open("projects/funny-fiyaa-pilot/setsheet.json", "w"))
PY
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/fiyaa_set
npx remotion render src/index.ts Final out/fiyaa_set --props=projects/funny-fiyaa-pilot/setsheet.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/fiyaa_set.log 2>&1 || { echo FAIL; tr -d '\033' < out/fiyaa_set.log | grep -a -i error | head -3; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i out/fiyaa_set/element-%d.jpeg -vf "tile=4x2" -frames:v 1 out/fiyaa_setsheet.jpg && echo ok
