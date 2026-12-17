#!/bin/bash
# stills of every shot (board.json), tiled 6x2 into out/gs_board/page_NN.jpg. usage: board.sh [frames e.g. 0-23]
cd "$(dirname "$0")/../.." || exit 1
rm -rf out/gs_board_f out/gs_board; mkdir -p out/gs_board
npx remotion render src/index.ts Final out/gs_board_f --props=projects/grandma-soup/${PROPS:-board.json} --sequence --image-format=jpeg --gl=angle --scale=0.34 --concurrency=1 --timeout=180000 ${1:+--frames=$1} > out/gs_board.log 2>&1 || { echo FAIL; tr -d '\033' < out/gs_board.log | grep -a -i -A5 "error" | head -12; exit 1; }
n=0; for f in $(ls out/gs_board_f | sort -t- -k2 -n); do mv "out/gs_board_f/$f" "out/gs_board_f/t$(printf %04d $n).jpg"; n=$((n+1)); done
ffmpeg -v error -y -framerate 1 -i out/gs_board_f/t%04d.jpg -vf "tile=6x2:padding=4:color=white" out/gs_board/page_%02d.jpg
echo "ok $n stills"
