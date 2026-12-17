#!/bin/bash
# two frames per shot (30 % and 92 %), 6 per row -> out/funny-backyard-fails_board.jpg
cd "$(dirname "$0")/../.." || exit 1
N=funny-backyard-fails
python -I projects/$N/make_final.py --board || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf "out/${N}_board"
npx remotion render src/index.ts Final "out/${N}_board" --props="projects/$N/board.json" --sequence --image-format=jpeg --gl=angle --scale=0.4 --timeout=180000 --concurrency=1 > "out/${N}_board.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/${N}_board.log" | grep -a -i -A3 error | head -20; exit 1; }
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/${N}_board/element-%02d.jpeg" -vf "tile=6x5:padding=4:color=white" -frames:v 1 "out/${N}_board.jpg" && echo "ok out/${N}_board.jpg"
