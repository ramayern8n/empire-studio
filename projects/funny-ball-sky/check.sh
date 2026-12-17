#!/bin/bash
# a few chosen frames in one strip: bash projects/funny-ball-sky/check.sh 2:36,4:8
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-ball-sky/make_final.py --board --check "$1" || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/funny-ball-sky_check
npx remotion render src/index.ts Final out/funny-ball-sky_check --props=projects/funny-ball-sky/board.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/funny-ball-sky_check.log 2>&1 || { echo FAIL; grep -i error out/funny-ball-sky_check.log | head -8; exit 1; }
N=$(ls out/funny-ball-sky_check/*.jpeg | wc -l)
ffmpeg -v error -y -pattern_type sequence -start_number 0 -i "out/funny-ball-sky_check/element-%d.jpeg" -vf "tile=${N}x1:padding=6" -frames:v 1 out/funny-ball-sky_check.jpg
echo ok
