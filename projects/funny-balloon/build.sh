#!/bin/bash
# sound, full render and assembly in one go (from anywhere)
cd "$(dirname "$0")/../.." || exit 1
set -e
.venv/Scripts/python projects/funny-balloon/mix_audio.py
python -I projects/funny-balloon/make_final.py
rm -rf out/funny-balloon_roblox_parts
.venv/Scripts/python scripts/render_parts.py projects/funny-balloon out/funny-balloon_roblox.mp4 --size 130 --concurrency 1
bash scripts/remix_assemble.sh "C:/Users/Administrador/Downloads/ssstik.io_1797090039406.mp4" 1.2 4.2 out/funny-balloon_roblox.mp4 out/funny-balloon.mp4
ffmpeg -v error -y -i out/funny-balloon.mp4 -vf "fps=2,scale=150:-1,tile=9x4" -frames:v 1 out/funny-balloon_final_sheet.jpg
ffmpeg -hide_banner -i out/funny-balloon.mp4 -af volumedetect -vn -f null - 2>&1 | grep -E "Duration|mean_volume|max_volume" || true
echo DONE
