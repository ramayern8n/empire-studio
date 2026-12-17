#!/bin/bash
# review sheets of the grasshopper remix: usage sheet.sh [a|b] (default both), 8 tiles each, 4x2, half scale
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-grasshopper/make_sheets.py || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"
for S in ${1:-a b}; do
  rm -rf "out/grasshopper_sheet_$S"
  npx remotion render src/index.ts Final "out/grasshopper_sheet_$S" --props="projects/funny-grasshopper/sheet_$S.json" --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/grasshopper_sheet_$S.log" 2>&1 || { echo FAIL $S; tr -d '\033' < "out/grasshopper_sheet_$S.log" | grep -a -i -A4 error | head -30; exit 1; }
  ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/grasshopper_sheet_$S/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 "out/grasshopper_sheet_$S.jpg" && echo "ok out/grasshopper_sheet_$S.jpg"
done
