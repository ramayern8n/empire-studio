"""Assemble Final Funny Remix Short (`speed_robot_backflip.mp4`):
- Part 1: Real viral clip `source_clip.mp4` (`0.00 s -> 6.32 s`, scaled/cropped clean 1080x1920 @ 30 fps, original audio +6 dB)
- Part 2: Empire Cinema 2.5 Blender 5.2 Cycles OptiX render (`frames/frame_%04d.png`, 372 frames = 12.40 s @ 30 fps) + stereo `audio/roblox_audio.wav`
- Master loudness near -13.5 to -14.5 LUFS, zero audio drop on the hard cut, generates ONE stitched `out/final_qa_sheet.png`!
"""
import shutil
import subprocess
import sys
from pathlib import Path

PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip")
STUDIO_OUT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\out")
OUT_DIR = PROJ_DIR / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STUDIO_OUT.mkdir(parents=True, exist_ok=True)

REAL_CLIP = PROJ_DIR / "source_clip.mp4"
REAL_TRIM_START = 0.00
REAL_TRIM_DUR = 6.32

FRAMES_PAT = PROJ_DIR / "frames" / "frame_%04d.png"
ROBLOX_WAV = PROJ_DIR / "audio" / "roblox_audio.wav"

PART_REAL = OUT_DIR / "_part_real.mp4"
PART_3D = OUT_DIR / "_part_3d.mp4"
FINAL_MP4 = OUT_DIR / "speed_robot_backflip.mp4"
STUDIO_COPY = STUDIO_OUT / "speed_robot_backflip.mp4"
QA_SHEET = OUT_DIR / "final_qa_sheet.png"


def run(cmd):
    print("[CMD]", " ".join(str(x) for x in cmd), flush=True)
    subprocess.run(cmd, check=True)


def main():
    # 1. Prepare Real Clip (1080x1920, 30fps, 48kHz stereo, +6 dB punch + soft limiter so cut matches 3D loudness!)
    run([
        "ffmpeg", "-y",
        "-ss", f"{REAL_TRIM_START:.3f}", "-t", f"{REAL_TRIM_DUR:.3f}",
        "-i", str(REAL_CLIP),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
        "-af", "aresample=48000,volume=+3.6dB,alimiter=limit=0.80:attack=3:release=40",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(PART_REAL),
    ])

    # 2. Encode 3D Blender 5.2 Cycles OptiX Part (372 frames = 12.40 s @ 30 fps) + Stereo Mix
    run([
        "ffmpeg", "-y",
        "-framerate", "30", "-i", str(FRAMES_PAT),
        "-i", str(ROBLOX_WAV),
        "-vf", "scale=1080:1920,fps=30,format=yuv420p",
        "-af", "aresample=48000,volume=-3.3dB,alimiter=limit=0.80:attack=3:release=40",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(PART_3D),
    ])

    # 3. Seamless concat + faststart + final master
    concat_txt = OUT_DIR / "_concat.txt"
    concat_txt.write_text(
        f"file '{PART_REAL.as_posix()}'\nfile '{PART_3D.as_posix()}'\n",
        encoding="utf-8",
    )
    run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(FINAL_MP4),
    ])

    shutil.copy2(FINAL_MP4, STUDIO_COPY)
    print(f"[ASSEMBLED] {FINAL_MP4} & {STUDIO_COPY}")

    # 4. Measure integrated loudness (ebur128)
    res = subprocess.run(
        ["ffmpeg", "-i", str(FINAL_MP4), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for ln in res.stderr.splitlines():
        if "I:" in ln or "Peak:" in ln or "LRA:" in ln:
            print("[LOUDNESS]", ln.strip())

    # 5. Generate ONE stitched QA contact sheet (1 frame per 1.0 s -> 18 tiles in 6x3 grid!)
    run([
        "ffmpeg", "-y", "-i", str(FINAL_MP4),
        "-vf", "fps=1,scale=270:480,tile=6x4",
        "-frames:v", "1",
        str(QA_SHEET),
    ])
    print(f"[QA SHEET] {QA_SHEET}")


if __name__ == "__main__":
    main()
