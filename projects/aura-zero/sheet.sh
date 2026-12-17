#!/bin/bash
# usage: projects/aura-zero/sheet.sh <props.json> <name> [cols] [rows] [scale]  -> out/az_<name>.jpg
cd "$(dirname "$0")/../.." || exit 1
rm -rf "out/az_$2_f"
npx remotion render src/index.ts Final "out/az_$2_f" --props="$1" --sequence --image-format=jpeg --gl=angle --scale=${5:-0.4} --concurrency=1 --timeout=180000 > "out/az_$2.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/az_$2.log" | grep -a -i -A3 "error" | head -8; exit 1; }
n=0; for f in $(ls "out/az_$2_f" | sort -t- -k2 -n); do cp "out/az_$2_f/$f" "out/az_$2_f/t$(printf %04d $n).jpg"; n=$((n+1)); done
ffmpeg -v error -y -framerate 1 -i "out/az_$2_f/t%04d.jpg" -vf "tile=${3:-5}x${4:-2}:padding=4:color=white" -frames:v 1 "out/az_$2.jpg" && echo "ok out/az_$2.jpg ($n frames)"
