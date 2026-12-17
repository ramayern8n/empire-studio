#!/bin/bash
# look board: 24 frames of the timed shots, two sheets of 6x2
cd "$(dirname "$0")/../.." || exit 1
python -I projects/funny-ball-sky/make_final.py --board || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf out/funny-ball-sky_board
npx remotion render src/index.ts Final out/funny-ball-sky_board --props=projects/funny-ball-sky/board.json --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > out/funny-ball-sky_board.log 2>&1 || { echo FAIL; grep -i error out/funny-ball-sky_board.log | head -8; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i out/funny-ball-sky_board/element-%02d.jpeg -vf "tile=6x2:padding=6" -frames:v 1 out/funny-ball-sky_board1.jpg
ffmpeg -v error -y -framerate 1 -start_number 12 -i out/funny-ball-sky_board/element-%02d.jpeg -vf "tile=6x2:padding=6" -frames:v 1 out/funny-ball-sky_board2.jpg
echo ok
