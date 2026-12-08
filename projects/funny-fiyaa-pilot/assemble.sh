#!/bin/bash
# Joins the real clip (1.1 s -> 5.1 s, its own sound) with the Roblox part (out/fiyaa_roblox.mp4, our sound): hard cut, 720x1280, 30 fps.
# usage: assemble.sh "<original clip>" out/funny_fiyaa_pilot.mp4
cd "$(dirname "$0")/../.." || exit 1
ORIG="$1"; OUT="${2:-out/funny_fiyaa_pilot.mp4}"
ffmpeg -v error -y -i "$ORIG" -i out/fiyaa_roblox.mp4 -filter_complex \
"[0:v]trim=start=1.1:duration=4.0,setpts=PTS-STARTPTS,scale=720:1280:flags=lanczos,fps=30,setsar=1,format=yuv420p[ov];\
[0:a]atrim=start=1.1:duration=4.0,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[oa];\
[1:v]fps=30,setsar=1,format=yuv420p[rv];[1:a]aresample=48000,aformat=channel_layouts=stereo[ra];\
[ov][oa][rv][ra]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k -movflags +faststart "$OUT" && ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
