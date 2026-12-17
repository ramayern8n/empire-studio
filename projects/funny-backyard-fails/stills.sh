#!/bin/bash
# single frames to look closely: stills.sh shot_id:frame ... -> out/funny-backyard-fails_stills.jpg (side by side)
cd "$(dirname "$0")/../.." || exit 1
N=funny-backyard-fails
python -I projects/$N/make_final.py > /dev/null || exit 1
python -I - "$@" <<'PY'
import json, sys, copy
d = json.load(open("projects/funny-backyard-fails/final.json", encoding="utf-8"))
by = {s["id"]: s for s in d["shots"]["shots"]}
out = []
for a in sys.argv[1:]:
    i, f = a.split(":"); s = copy.deepcopy(by[i]); s["frames"] = 1; s["startAt"] = int(f); s["id"] = f"{i}_{f}"; out.append(s)
d["shots"]["shots"] = out; d.pop("audio", None)
json.dump(d, open("projects/funny-backyard-fails/stills.json", "w", encoding="utf-8"))
PY
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; rm -rf "out/${N}_stills"
npx remotion render src/index.ts Final "out/${N}_stills" --props="projects/$N/stills.json" --sequence --image-format=jpeg --gl=angle --scale=0.75 --timeout=180000 --concurrency=1 > "out/${N}_stills.log" 2>&1 || { echo FAIL; tail -5 "out/${N}_stills.log"; exit 1; }
if ls "out/${N}_stills/element-00.jpeg" >/dev/null 2>&1; then PAT="element-%02d.jpeg"; else PAT="element-%d.jpeg"; fi
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/${N}_stills/$PAT" -vf "tile=$#x1:padding=4:color=white" -frames:v 1 "out/${N}_stills.jpg" && echo ok
