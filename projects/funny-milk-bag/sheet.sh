#!/bin/bash
# review sheets of the milk bag remix: the snack bar (8 views) and the milk and props (8 tiles), 4x2, half scale
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-milk-bag/make_final.py --sheet --items || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"
for n in ${1:-sheet items}; do
  rm -rf "out/milk_$n"
  npx remotion render src/index.ts Final "out/milk_$n" --props=projects/funny-milk-bag/$n.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/milk_$n.log" 2>&1 || { echo FAIL $n; tr -d '\033' < "out/milk_$n.log" | grep -a -i -A3 error | head -20; exit 1; }
  ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/milk_$n/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 "out/milk_$n.jpg" && echo "ok out/milk_$n.jpg"
done
