#!/bin/bash
# real A (2.0 s) + Roblox A (frames 0-264) + real B (3.0 s) + Roblox B (264-531) -> out/funny-field-fails.mp4
cd "$(dirname "$0")/../.." || exit 1
N=funny-field-fails
A="../Cortes variosfunny/04_escorrega_no_campo.mp4"; B="../Cortes variosfunny/20_salto_em_distancia.mp4"
R="out/${N}_roblox.mp4"; W="projects/$N/roblox_audio.wav"
V="scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280,fps=30,setsar=1,format=yuv420p"
AF="aresample=48000,aformat=channel_layouts=stereo"
ffmpeg -v error -y -i "$A" -i "$R" -i "$B" -i "$W" -filter_complex "
[0:v]$V,trim=end_frame=60,setpts=PTS-STARTPTS[a0];[0:a]$AF,apad,atrim=0:2.0,asetpts=PTS-STARTPTS,volume=9dB,alimiter=limit=0.8:level=false,afade=t=out:st=1.96:d=0.04[s0];
[1:v]split[x][y];
[x]trim=start_frame=0:end_frame=264,setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[a1];[3:a]asplit[p][q];[p]atrim=0:8.8,asetpts=PTS-STARTPTS,$AF,afade=t=out:st=8.74:d=0.06[s1];
[2:v]$V,trim=end_frame=90,setpts=PTS-STARTPTS[a2];[2:a]$AF,apad,atrim=0:3.0,asetpts=PTS-STARTPTS,volume=1dB,alimiter=limit=0.8:level=false,afade=t=out:st=2.94:d=0.06[s2];
[y]trim=start_frame=264:end_frame=531,setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[a3];[q]atrim=8.8:17.7,asetpts=PTS-STARTPTS,$AF[s3];
[a0][s0][a1][s1][a2][s2][a3][s3]concat=n=4:v=1:a=1[v][m];[m]alimiter=limit=0.82:level=false[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k -movflags +faststart "out/$N.mp4" || exit 1
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "out/$N.mp4"
ffmpeg -hide_banner -i "out/$N.mp4" -af volumedetect -vn -f null - 2>&1 | grep -E "mean_volume|max_volume"
ffmpeg -v error -y -i "out/$N.mp4" -vf "fps=2,scale=180:-1,tile=9x5" -frames:v 1 "out/${N}_check.jpg"
