"""Assemble paper_burger.mp4: real clip (0-3.47 s, own audio) + 300 Blender frames with our SFX mix. Needs only ffmpeg + Python.
Run (after the render):  python assemble_short.py
Output: out/paper_burger.mp4 (+ out/final_qa_sheet.png). Not saved to Videos finais until the user approves it.
"""
import shutil
import subprocess
from pathlib import Path

PROJ = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\paper_burger")
STUDIO_OUT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\out")
OUT = PROJ / "out"
FRAMES = PROJ / "frames"
SRC = PROJ / "source_clip.mp4"
AUDIO = PROJ / "audio" / "paper_burger_3d_audio.wav"
FINAL = OUT / "paper_burger.mp4"
TOTAL = 300


def run(cmd):
    subprocess.run(cmd, check=True)


def check_frames():
    bad = [f for f in range(1, TOTAL + 1) if not (FRAMES / f"frame_{f:04d}.png").exists() or (FRAMES / f"frame_{f:04d}.png").stat().st_size < 35_000]
    if bad:
        raise RuntimeError(f"{len(bad)} missing/blank frames, first: {bad[:12]}")
    print(f"[QA] all {TOTAL} frames present")


def main():
    OUT.mkdir(exist_ok=True)
    STUDIO_OUT.mkdir(parents=True, exist_ok=True)
    check_frames()
    real, part3d = OUT / "_real.mp4", OUT / "_3d.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(SRC),
         "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
         "-af", "alimiter=limit=0.9,aresample=48000", "-ac", "2", "-ar", "48000",
         "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(real)])
    run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(FRAMES / "frame_%04d.png"), "-i", str(AUDIO),
         "-vf", "format=yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "-ar", "48000",
         "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-shortest", str(part3d)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(real), "-i", str(part3d),
         "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "192k", str(FINAL)])
    real.unlink(missing_ok=True)
    part3d.unlink(missing_ok=True)
    shutil.copy2(FINAL, STUDIO_OUT / FINAL.name)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(FINAL), "-vf", "fps=16/13.5,scale=270:480,tile=4x4", "-frames:v", "1", str(OUT / "final_qa_sheet.png")])
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(FINAL), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "I:" in line and "LUFS" in line:
            print("[QA] loudness", line.strip())
    print("[DONE]", FINAL, f"{FINAL.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
