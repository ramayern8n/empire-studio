#!/bin/bash
# Funny Remix look-development board: two frames per shot (25 % and 85 % of each shot), one render, tiled in two rows.
# usage (from the studio folder): scripts/remix_board.sh projects/<name> [out/<name>_board.jpg]
# Needs projects/<name>/make_final.py that understands --board (see the worked example in the funny-remix skill).
# About 70 s for 14 tiles. Look at it BEFORE every full render. Half scale, concurrency 1 (1 GB GPU).
cd "$(dirname "$0")/.." || exit 1
P="${1%/}"; NAME="$(basename "$P")"; OUT="${2:-out/${NAME}_board.jpg}"
[ -f "$P/make_final.py" ] || { echo "no $P/make_final.py"; exit 1; }
python -I "$P/make_final.py" --board > /dev/null || exit 1
N=$(python -I -c "import json;print(len(json.load(open('$P/board.json'))['shots']['shots']))")
COLS=$(( (N + 1) / 2 ))
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"; rm -rf "out/${NAME}_board"
npx remotion render src/index.ts Final "out/${NAME}_board" --props="$P/board.json" --sequence --image-format=jpeg --gl=angle --scale=0.5 --timeout=180000 --concurrency=1 > "out/${NAME}_board.log" 2>&1 || { echo FAIL; tail -5 "out/${NAME}_board.log"; exit 1; }
# Remotion pads the numbers to the width of the last frame number (element-00.jpeg for 14 tiles): take whichever exists
if ls "out/${NAME}_board/element-00.jpeg" > /dev/null 2>&1; then PAT="element-%02d.jpeg"; else PAT="element-%d.jpeg"; fi
ffmpeg -v error -y -framerate 1 -start_number 0 -i "out/${NAME}_board/$PAT" -vf "tile=${COLS}x2" -frames:v 1 "$OUT" && echo "ok $OUT ($N tiles)"
