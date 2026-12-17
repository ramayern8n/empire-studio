#!/bin/bash
# wait for the card, render the Roblox part, assemble the Short (finishes even if the session stops)
cd "$(dirname "$0")/../.." || exit 1
N=funny-field-fails
powershell -NoProfile -ExecutionPolicy Bypass -File projects/$N/wait_gpu.ps1 || { echo "GPU still busy"; exit 1; }
export TMP="$LOCALAPPDATA/empire-render-tmp" TEMP="$LOCALAPPDATA/empire-render-tmp"; mkdir -p "$TMP"
rm -rf "out/${N}_roblox_parts"
.venv/Scripts/python scripts/render_parts.py projects/$N "out/${N}_roblox.mp4" --size 125 --concurrency 1 || exit 1
bash projects/$N/assemble.sh
