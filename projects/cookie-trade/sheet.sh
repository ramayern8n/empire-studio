#!/bin/bash
# usage: projects/cookie-trade/sheet.sh <props.json> <name> [cols] [rows] [scale]  -> out/ck_<name>.jpg
cd "$(dirname "$0")/../.." || exit 1
rm -rf "out/ck_$2_f"
npx remotion render src/index.ts Final "out/ck_$2_f" --props="$1" --sequence --image-format=jpeg --gl=angle --scale=${5:-0.4} --concurrency=1 --timeout=180000 > "out/ck_$2.log" 2>&1 || { echo FAIL; tr -d '\033' < "out/ck_$2.log" | grep -a -i -A6 "error" | head -16; exit 1; }
n=0; for f in $(ls "out/ck_$2_f" | sort -t- -k2 -n); do mv "out/ck_$2_f/$f" "out/ck_$2_f/t$(printf %04d $n).jpg"; n=$((n+1)); done
ffmpeg -v error -y -framerate 1 -i "out/ck_$2_f/t%04d.jpg" -vf "tile=${3:-4}x${4:-3}:padding=4:color=white" -frames:v 1 "out/ck_$2.jpg" && echo "ok out/ck_$2.jpg ($n frames)"
