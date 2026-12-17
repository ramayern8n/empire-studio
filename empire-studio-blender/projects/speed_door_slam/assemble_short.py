"""Assemble final Funny Remix Short: `speed_door_slam.mp4`
- Real clip: `source_clip.mp4` (0.00 s .. 5.05 s, original audio boosted +5 dB, normalized 1080x1920 @ 30 fps)
- Hard cut into 378-frame Empire Cinema 2.5 Blender 5.2 Cycles OptiX render (`12.60 s @ 30 fps`) + stereo 48 kHz master audio
- Final mastering near -14 LUFS with crisp limiter
- Generates 16-frame stitched QA contact sheet (`out/final_qa_sheet.png`) + frame-integrity check!
"""
import shutil
import subprocess
from pathlib import Path
import numpy as np

PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_door_slam")
STUDIO_OUT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\out")
OUT_DIR = PROJ_DIR / "out"
FRAMES_DIR = PROJ_DIR / "frames"
SRC_CLIP = PROJ_DIR / "source_clip.mp4"
AUDIO_3D = PROJ_DIR / "speed_door_slam_3d_audio.wav"
FINAL_MP4 = OUT_DIR / "speed_door_slam.mp4"

TOTAL_FRAMES = 378
CLIP_DUR = 5.05


def check_frames():
    missing = []
    tiny = []
    for f in range(1, TOTAL_FRAMES + 1):
        p = FRAMES_DIR / f"f_{f:04d}.png"
        if not p.exists():
            missing.append(f)
        elif p.stat().st_size < 35_000:
            tiny.append((f, p.stat().st_size))
    if missing:
        raise RuntimeError(f"Missing {len(missing)} frames: {missing[:15]}")
    if tiny:
        raise RuntimeError(f"Suspicious tiny/blank frames: {tiny[:10]}")
    print(f"[QA] All {TOTAL_FRAMES} PNG frames verified present & non-blank!")


def assemble():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    STUDIO_OUT.mkdir(parents=True, exist_ok=True)
    check_frames()

    part_real = OUT_DIR / "_part_real.mp4"
    part_3d = OUT_DIR / "_part_3d.mp4"
    concat_raw = OUT_DIR / "_concat_raw.mp4"

    # 1. Trim real clip cleanly to 0.00..5.05 s, 1080x1920 @ 30 fps, stereo 48 kHz, +5 dB loudness match
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(SRC_CLIP),
        "-t", f"{CLIP_DUR:.2f}",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
        "-af", "volume=5dB,alimiter=limit=0.86,aresample=48000",
        "-ac", "2", "-ar", "48000",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        str(part_real),
    ], check=True)

    # 2. Encode 378 Blender Cycles OptiX frames + stereo 48 kHz audio mix
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-framerate", "30",
        "-i", str(FRAMES_DIR / "f_%04d.png"),
        "-i", str(AUDIO_3D),
        "-vf", "format=yuv420p",
        "-af", "volume=-1.5dB,alimiter=limit=0.86,aresample=48000",
        "-ac", "2", "-ar", "48000",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(part_3d),
    ], check=True)

    # 3. Seamless concat + final EBU R128 loudness normalization near -14 LUFS!
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(part_real),
        "-i", str(part_3d),
        "-filter_complex",
        "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5:LRA=11[an]",
        "-map", "[v]", "-map", "[an]",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(FINAL_MP4),
    ], check=True)

    # Clean temp parts & mirror copy into empire-studio/out/
    part_real.unlink(missing_ok=True)
    part_3d.unlink(missing_ok=True)
    concat_raw.unlink(missing_ok=True)
    shutil.copy2(FINAL_MP4, STUDIO_OUT / FINAL_MP4.name)

    # 4. Measure final loudness & build ONE 16-tile QA contact sheet across the full Short!
    ebur = subprocess.run([
        "ffmpeg", "-v", "info", "-i", str(FINAL_MP4), "-af", "ebur128", "-f", "null", "-"
    ], capture_output=True, text=True)
    for line in ebur.stderr.splitlines():
        if "I:" in line and "LUFS" in line:
            print(f"[QA] Loudness -> {line.strip()}")

    qa_sheet = OUT_DIR / "final_qa_sheet.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(FINAL_MP4),
        "-vf", "fps=16/17.65,scale=270:480,tile=4x4",
        str(qa_sheet),
    ], check=True)
    sz_mb = FINAL_MP4.stat().st_size / 1e6
    print(f"[DONE] Final Short assembled: {FINAL_MP4} ({sz_mb:.1f} MB) + QA sheet: {qa_sheet}")


if __name__ == "__main__":
    assemble()
