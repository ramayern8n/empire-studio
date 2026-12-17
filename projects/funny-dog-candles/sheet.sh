#!/bin/bash
# review sheet of the dog-candles remix: 8 tiles, 4x2, half scale
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-dog-candles/make_final.py --sheet || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/dog_candles_sheet
npx remotion render src/index.ts Final out/dog_candles_sheet --props=projects/funny-dog-candles/sheet.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/dog_candles_sheet.log 2>&1 || { echo FAIL; tr -d '\033' < out/dog_candles_sheet.log | grep -a -i -A3 error | head -20; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/dog_candles_sheet/element-%d.jpeg" -vf "tile=4x2" -frames:v 1 out/dog_candles_sheet.jpg && echo "ok out/dog_candles_sheet.jpg"
