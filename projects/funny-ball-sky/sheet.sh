#!/bin/bash
# review sheets of funny-ball-sky: 16 views, two 4x2 sheets -> out/funny-ball-sky_sheet1.jpg and _sheet2.jpg
cd "$(dirname "$0")/../.." || exit 1
N=funny-ball-sky
python -I projects/$N/make_final.py --sheet || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf "out/${N}_sheet"
npx remotion render src/index.ts Final "out/${N}_sheet" --props="projects/$N/sheet.json" --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/${N}_sheet.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/${N}_sheet.log" | grep -a -i -A3 error | head -20; exit 1; }
for i in 1 2; do ffmpeg -v error -y -framerate 1 -start_number $(( (i-1)*8 )) -i "out/${N}_sheet/element-%02d.jpeg" -frames:v 1 -vf "tile=4x2:padding=6:color=black" "out/${N}_sheet$i.jpg" && echo "ok out/${N}_sheet$i.jpg"; done
