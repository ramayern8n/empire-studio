#!/bin/bash
# usage: board.sh  -> out/fiyaa_board.jpg : two frames per shot (25 % and 85 %) tiled 4x4, half scale
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-fiyaa-pilot/make_final.py --board > /dev/null
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/fiyaa_board
npx remotion render src/index.ts Final out/fiyaa_board --props=projects/funny-fiyaa-pilot/board.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/fiyaa_board.log 2>&1 || { echo FAIL; tail -5 out/fiyaa_board.log; exit 1; }
ffmpeg -v error -y -framerate 1 -i out/fiyaa_board/element-%02d.jpeg -vf "tile=7x2" -frames:v 1 out/fiyaa_board.jpg && echo ok
