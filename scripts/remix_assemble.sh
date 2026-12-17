#!/bin/bash
# Funny Remix Short: the real clip (trimmed, its own sound) + hard cut + our Roblox part (our sound). 720x1280, 30 fps.
# usage (from the studio folder): scripts/remix_assemble.sh "<original clip>" <start s> <duration s> out/<name>_roblox.mp4 out/<name>.mp4
# Rules from the 14-video analysis: original 3-5 s, cut on the strongest reaction frame, total 13-20 s.
cd "$(dirname "$0")/.." || exit 1
ORIG="$1"; ST="$2"; DU="$3"; RBX="$4"; OUT="$5"
[ -n "$OUT" ] || { sed -n 2,5p "$0"; exit 1; }
ffmpeg -v error -y -i "$ORIG" -i "$RBX" -filter_complex \
"[0:v]trim=start=$ST:duration=$DU,setpts=PTS-STARTPTS,scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280,fps=30,setsar=1,format=yuv420p[ov];\
[0:a]atrim=start=$ST:duration=$DU,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[oa];\
[1:v]fps=30,setsar=1,format=yuv420p[rv];[1:a]aresample=48000,aformat=channel_layouts=stereo[ra];\
[ov][oa][rv][ra]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k -movflags +faststart "$OUT" && ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
ffmpeg -hide_banner -i "$OUT" -af volumedetect -vn -f null - 2>&1 | grep -E "mean_volume|max_volume"
