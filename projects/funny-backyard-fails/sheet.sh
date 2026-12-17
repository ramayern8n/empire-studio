#!/bin/bash
# review sheet: 8 states of the new set, house, band and hammock, tiled 4x2 -> out/funny-backyard-fails_sheet.jpg
cd "$(dirname "$0")/../.." || exit 1
N=funny-backyard-fails
python -I projects/$N/make_final.py --sheet || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf "out/${N}_sheet"
npx remotion render src/index.ts Final "out/${N}_sheet" --props="projects/$N/sheet.json" --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/${N}_sheet.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/${N}_sheet.log" | grep -a -i -A3 error | head -20; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/${N}_sheet/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 "out/${N}_sheet.jpg" && echo "ok out/${N}_sheet.jpg"
