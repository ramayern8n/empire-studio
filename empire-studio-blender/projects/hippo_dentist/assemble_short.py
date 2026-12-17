"""Assemble final Hippo Dentist Short (`out/hippo_dentist.mp4`) using the EXACT original audio from source_clip.webm!
- Real clip: source_clip.webm [0.000s .. 3.467s] (104 frames @ 30 fps)
- 3D Cinema 2.5 part: frames/frame_0001..0270.png (270 frames = 9.000s @ 30 fps -> 3.467s..12.467s)
- Audio: 100% original stereo 48 kHz audio track from source_clip.webm, normalized gently to ~-14 LUFS!
- Generates 1 single QA contact sheet (`out/final_qa_sheet.png`) for verification.
"""
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "source_clip.webm"
FRAMES_DIR = PROJ / "frames"
OUT_DIR = PROJ / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

STUDIO_OUT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\out")
STUDIO_OUT.mkdir(parents=True, exist_ok=True)

REAL_DUR = 3.467  # 104 frames @ 30 fps (exact cut before competitor's 3D frame at 3.500s!)
TOTAL_3D = 270    # 9.000 s -> total 12.467 s (matches source_clip.webm 12.50 s audio!)


def run(cmd):
    print(">>", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-1200:])
        raise RuntimeError(f"Command failed ({r.returncode})")
    return r


def main():
    # Verify all 270 rendered frames exist
    missing = [f for f in range(1, TOTAL_3D + 1) if not (FRAMES_DIR / f"frame_{f:04d}.png").exists()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} rendered frames (first few: {missing[:10]})")

    part_real = OUT_DIR / "part_real.mp4"
    part_3d = OUT_DIR / "part_3d.mp4"
    orig_audio = OUT_DIR / "orig_audio.wav"
    final_mp4 = OUT_DIR / "hippo_dentist.mp4"
    studio_copy = STUDIO_OUT / "hippo_dentist.mp4"
    qa_sheet = OUT_DIR / "final_qa_sheet.png"

    # 1. Trim real hook video cleanly to 1080x1920 @ 30 fps (0.000s -> 3.467s)
    run([
        "ffmpeg", "-y", "-i", str(SRC), "-t", f"{REAL_DUR:.3f}",
        "-vf", "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(part_real),
    ])

    # 2. Encode 3D Blender Cycles OptiX sequence (270 frames @ 30 fps)
    run([
        "ffmpeg", "-y", "-framerate", "30", "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-vf", "setsar=1",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(part_3d),
    ])

    # 3. Extract original viral video stereo audio (48 kHz, loudnorm to -14 LUFS, forced -ar 48000 per lesson 041!)
    run([
        "ffmpeg", "-y", "-i", str(SRC), "-vn",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.85",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(orig_audio),
    ])

    # 4. Concat real video + 3D video via filter_complex (zero DTS warning!) + mux original stereo audio!
    run([
        "ffmpeg", "-y",
        "-i", str(part_real), "-i", str(part_3d), "-i", str(orig_audio),
        "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ])

    # Copy to empire-studio/out/
    studio_copy.write_bytes(final_mp4.read_bytes())

    # 5. Generate 1 single QA contact sheet (every 0.5s -> 5x5 grid)
    run([
        "ffmpeg", "-y", "-i", str(final_mp4),
        "-vf", "fps=2,scale=270:480,tile=5x5", "-frames:v", "1",
        str(qa_sheet),
    ])
    print(f"[DONE] {final_mp4} ({final_mp4.stat().st_size / (1024*1024):.1f} MB) + QA sheet: {qa_sheet}")


if __name__ == "__main__":
    main()
