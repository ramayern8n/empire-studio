"""Assemble 'Brian Just Wanted A Quiet Walk' = real clip hook (0-3.867 s, original audio) + 3D frames (320 @ 30 fps).
Run:  python assemble_short.py            -> out/brian_bath_flood.mp4
"""
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent
SRC = P / "source_clip.webm"
FR = P / "frames"
OUT = P / "out"
OUT.mkdir(exist_ok=True)
CUT = 116 / 30.0          # real clip -> 3D cut (scene change detected at 3.867 s)


def run(cmd):
    print(" ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


real = OUT / "part_real.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-t", f"{CUT:.4f}", "-vf", "fps=30,scale=1080:1920,setsar=1", "-an",
     "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", real])
d3 = OUT / "part_3d.mp4"
run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", FR / "frame_%03d.png", "-vf", "scale=1080:1920,setsar=1",
     "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", d3])
lst = OUT / "concat.txt"
lst.write_text(f"file '{real.as_posix()}'\nfile '{d3.as_posix()}'\n", encoding="utf-8")
vid = OUT / "video_only.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
final = OUT / "brian_bath_flood.mp4"
# original audio of the clip, normalised for Shorts (-14 LUFS, true peak limited)
run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", SRC, "-map", "0:v:0", "-map", "1:a:0", "-af",
     "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
     "-shortest", "-movflags", "+faststart", final])
print("DONE", final)
