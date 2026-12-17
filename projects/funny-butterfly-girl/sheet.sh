#!/bin/bash
# review sheet of the butterfly remix: 8 tiles, 4x2, half scale
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-butterfly-girl/make_final.py --sheet || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/butterfly_sheet
npx remotion render src/index.ts Final out/butterfly_sheet --props=projects/funny-butterfly-girl/sheet.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/butterfly_sheet.log 2>&1 || { echo FAIL; tr -d '\033' < out/butterfly_sheet.log | grep -a -i -A3 error | head -20; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/butterfly_sheet/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 out/butterfly_sheet.jpg && echo "ok out/butterfly_sheet.jpg"
