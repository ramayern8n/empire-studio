cd "$(dirname "$0")/../.." || exit 1
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"
powershell -NoProfile -ExecutionPolicy Bypass -File projects/funny-field-fails/wait_gpu.ps1 || exit 1
python -I projects/funny-field-fails/make_final.py && python -I projects/funny-field-fails/board_a.py || exit 1
rm -rf out/field_boardA; npx remotion render src/index.ts Final out/field_boardA --props=projects/funny-field-fails/board_a.json --sequence --image-format=jpeg --gl=angle --scale=0.4 --timeout=180000 --concurrency=1 > out/field_boardA.log 2>&1 && ffmpeg -v error -y -framerate 1 -start_number 0 -i out/field_boardA/element-%02d.jpeg -vf "tile=5x4:padding=4:color=white" -frames:v 1 out/field_boardA.jpg && echo ok || { grep -a -i -A3 error out/field_boardA.log | head; }
