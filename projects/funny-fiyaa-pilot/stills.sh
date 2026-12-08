#!/bin/bash
# usage: stills.sh f1 f2 ... -> out/fiyaa_stills/f_<frame>.png (half scale, GPU via angle)
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out/fiyaa_stills
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"
for f in "$@"; do
  npx remotion still src/index.ts Final out/fiyaa_stills/f_$(printf %03d $f).png --props=projects/funny-fiyaa-pilot/final.json --frame=$f --gl=angle --scale=0.5 --timeout=180000 > out/fiyaa_stills/log_$f.txt 2>&1 && echo "done $f" || echo "FAIL $f"
done
