#!/bin/bash
# stills of every shot (board.json), tiled 6x2 into out/az_board/page_NN.jpg. usage: board.sh [frames e.g. 0-23]
cd "$(dirname "$0")/../.." || exit 1
rm -rf out/az_board_f out/az_board; mkdir -p out/az_board
npx remotion render src/index.ts Final out/az_board_f --props=projects/aura-zero/${PROPS:-board.json} --sequence --image-format=jpeg --gl=angle --scale=0.34 --concurrency=1 --timeout=180000 ${1:+--frames=$1} > out/az_board.log 2>&1 || { echo FAIL; tr -d '\033' < out/az_board.log | grep -a -i -A5 "error" | head -12; exit 1; }
n=0; for f in $(ls out/az_board_f | sort -t- -k2 -n); do mv "out/az_board_f/$f" "out/az_board_f/t$(printf %04d $n).jpg"; n=$((n+1)); done
ffmpeg -v error -y -framerate 1 -i out/az_board_f/t%04d.jpg -vf "tile=6x2:padding=4:color=white" out/az_board/page_%02d.jpg
echo "ok $n stills"
