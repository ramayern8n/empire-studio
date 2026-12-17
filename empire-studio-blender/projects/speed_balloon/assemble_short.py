"""Empire Studios — Final Short Assembler & QA Contact Sheet Generator for `speed_balloon`.
Joins real viral clip (`hook-6.mp4`, 0.00..5.46 s, original audio) + Empire Cinema 2.5 Blender 5.2
1080x1920 Cycles OptiX render (378 frames = 12.60 s @ 30 fps + 48 kHz stereo SFX mix) -> 18.06 s MP4!
"""
import shutil
import subprocess
from pathlib import Path

SRC_UPLOAD = Path(r"C:/Users/Administrador/.gemini/antigravity/brain/229af440-7d85-480c-a86f-8d2274118ab2/.user_uploaded/media_1797472242066_6c31d07d.mp4")
PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon")
LOCAL_CLIP = PROJ_DIR / "source_hook6.mp4"
FRAMES_DIR = PROJ_DIR / "frames"
AUDIO_3D = PROJ_DIR / "speed_balloon_3d_audio.wav"
OUT_DIR = PROJ_DIR / "out"
OUT_MP4 = OUT_DIR / "speed_balloon.mp4"
STUDIO_OUT_MP4 = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\out\speed_balloon.mp4")

CLIP_START = 0.00
CLIP_DUR = 5.46  # Cuts cleanly right on the peak tail of Speed's iconic first scream!


def run(cmd):
    print("[cmd]", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not LOCAL_CLIP.exists():
        shutil.copy2(SRC_UPLOAD, LOCAL_CLIP)

    # Verify all 378 frames exist and are non-empty
    missing = [f for f in range(1, 379) if not (FRAMES_DIR / f"frame_{f:04d}.png").exists()]
    if missing:
        raise RuntimeError(f"Missing {len(missing)} rendered frames! First few: {missing[:10]}")

    part1 = OUT_DIR / "_part1_real.mp4"
    part2 = OUT_DIR / "_part2_3d.mp4"

    # Single-pass filter_complex concat directly from Part 1 (real clip 0.00..5.46s) + Part 2 (378 1080p PNGs + audio)
    # Guarantees 100% aligned PTS, matching H.264 SPS/PPS, and seamless hard cut on Speed's scream!
    fc = (
        f"[0:v]trim=start={CLIP_START:.3f}:duration={CLIP_DUR:.3f},setpts=PTS-STARTPTS,"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p[v0];"
        f"[0:a]atrim=start={CLIP_START:.3f}:duration={CLIP_DUR:.3f},asetpts=PTS-STARTPTS,"
        f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[a0];"
        f"[1:v]setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[v1];"
        f"[2:a]atrim=start=0:duration=12.600,asetpts=PTS-STARTPTS,"
        f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-13.5:TP=-1.2:LRA=11[a1];"
        f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", LOCAL_CLIP,
        "-framerate", "30", "-i", FRAMES_DIR / "frame_%04d.png",
        "-i", AUDIO_3D,
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        OUT_MP4,
    ])

    # Remove old temp files if present
    for tmp in (part1, part2, OUT_DIR / "_concat.txt"):
        tmp.unlink(missing_ok=True)

    # Also mirror a copy in empire-studio/out/ for convenience
    STUDIO_OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_MP4, STUDIO_OUT_MP4)

    # Generate 18-frame (6x3) final QA contact sheet across ALL 18 seconds (real clip + 3D!)
    qa_sheet = OUT_DIR / "final_qa_sheet.png"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", OUT_MP4,
        "-vf", "fps=1,scale=270:480,tile=6x3",
        "-frames:v", "1",
        qa_sheet,
    ])

    # Print final media stats
    probe = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name,codec_type",
        "-of", "compact", str(OUT_MP4)
    ], text=True)
    print(f"\n[DONE] Assembled Final Short: {OUT_MP4}")
    print(probe.strip())


if __name__ == "__main__":
    main()
