#!/bin/bash
# board: two frames per shot, 8 tiles per row, small
cd "$(dirname "$0")/../.." || exit 1
python -I -B projects/funny-dog-candles/make_final.py --board || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/dog_candles_board
npx remotion render src/index.ts Final out/dog_candles_board --props=projects/funny-dog-candles/board.json --sequence --image-format=jpeg --gl=angle --scale=0.34 --timeout=180000 --concurrency=1 > out/dog_candles_board.log 2>&1 || { echo FAIL; tr -d '\033' < out/dog_candles_board.log | grep -a -i -A3 error | head -20; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/dog_candles_board/element-%02d.jpeg" -vf "tile=8x2" -frames:v 1 out/dog_candles_board.jpg && echo ok
