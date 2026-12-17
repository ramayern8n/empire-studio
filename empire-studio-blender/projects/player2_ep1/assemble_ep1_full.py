"""Empire Cinema 2.5 — PLAYER 2 Ep1 FULL EPISODE Muxer, Master Assembler & Loudness/QC Builder.
Covers Cold Open v3 + Blocks 1..9 (19,979 frames = 11m06s at 30fps, 1920x1080, 48kHz stereo).
"""
import argparse
import subprocess
from pathlib import Path

EP1_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1")
OPEN_AUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\audio\player2_open_mix.wav")
OUT_DIR = EP1_DIR / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


SEGMENTS = [
    ("00_open_v3", EP1_DIR / "open_v3_frames", OPEN_AUDIO, 1200, "half1"),
    ("01_block1",  EP1_DIR / "b1_frames",      EP1_DIR / "audio" / "b1_mix.wav", 2547, "half1"),
    ("02_block2",  EP1_DIR / "b2_frames",      EP1_DIR / "audio" / "b2_mix.wav", 2869, "half1"),
    ("03_block3",  EP1_DIR / "b3_frames",      EP1_DIR / "audio" / "b3_mix.wav", 1559, "half1"),
    ("04_block4",  EP1_DIR / "b4_frames",      EP1_DIR / "audio" / "b4_mix.wav", 1727, "half1"),
    ("05_block5",  EP1_DIR / "b5_frames",      EP1_DIR / "audio" / "b5_mix.wav", 1423, "half2"),
    ("06_block6",  EP1_DIR / "b6_frames",      EP1_DIR / "audio" / "b6_mix.wav", 2700, "half2"),
    ("07_block7",  EP1_DIR / "b7_frames",      EP1_DIR / "audio" / "b7_mix.wav", 1177, "half2"),
    ("08_block8",  EP1_DIR / "b8_frames",      EP1_DIR / "audio" / "b8_mix.wav", 2747, "half2"),
    ("09_block9",  EP1_DIR / "b9_frames",      EP1_DIR / "audio" / "b9_mix.wav", 2030, "half2"),
]


def mux_segment(tag: str, frames_dir: Path, audio_wav: Path, expected_frames: int) -> Path:
    found = len(list(frames_dir.glob("frame_*.png"))) if frames_dir.exists() else 0
    if found < expected_frames:
        raise RuntimeError(f"[{tag}] incomplete frames: {found}/{expected_frames} in {frames_dir}")
    out_mp4 = OUT_DIR / f"ep1_{tag}.mp4"
    cmd = [
        get_ffmpeg(), "-y",
        "-framerate", "30",
        "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(audio_wav),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    print(f"[MUX OK] {out_mp4.name} ({out_mp4.stat().st_size // 1024} KB)")
    return out_mp4


def assemble(scope: str = "all"):
    ff = get_ffmpeg()
    chosen = [s for s in SEGMENTS if scope == "all" or s[4] == scope]
    mp4s = []
    total_frames = 0
    for tag, fdir, awav, nfr, _ in chosen:
        mp4s.append(mux_segment(tag, fdir, awav, nfr))
        total_frames += nfr

    concat_txt = OUT_DIR / f"ep1_{scope}_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in mp4s) + "\n", encoding="utf8")

    out_name = {
        "all": "player2_ep1_full_master.mp4",
        "half1": "player2_ep1_half1_master.mp4",
        "half2": "player2_ep1_half2_master.mp4",
    }[scope]
    master = EP1_DIR / out_name
    subprocess.run([
        ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(master),
    ], check=True)
    print(f"\n[MASTER READY] {master} ({master.stat().st_size / (1024*1024):.1f} MB, {total_frames}f / {total_frames/30:.1f}s)")

    # Audio loudness & duration verification
    res = subprocess.run(
        [ff, "-i", str(master), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for ln in res.stderr.splitlines():
        if "mean_volume" in ln or "max_volume" in ln or "Duration:" in ln:
            print(" ", ln.strip())

    # Extract 24 evenly spaced QC stills across the assembled master
    qc_dir = EP1_DIR / f"{scope}_qc_frames"
    qc_dir.mkdir(parents=True, exist_ok=True)
    for old in qc_dir.glob("*.png"):
        old.unlink()
    dur_sec = max(1.0, total_frames / 30.0)
    subprocess.run([
        ff, "-y", "-i", str(master),
        "-vf", f"fps=24/{dur_sec:.2f},scale=640:360",
        "-frames:v", "24",
        str(qc_dir / "qc_%02d.png"),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[QC FRAMES] extracted {len(list(qc_dir.glob('*.png')))} stills -> {qc_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mux-one", type=str, default="")
    ap.add_argument("--scope", choices=("all", "half1", "half2"), default="all")
    args = ap.parse_args()
    if args.mux_one:
        for tag, fdir, awav, nfr, _ in SEGMENTS:
            if args.mux_one in tag:
                mux_segment(tag, fdir, awav, nfr)
                return
        raise RuntimeError(f"Unknown segment: {args.mux_one}")
    assemble(args.scope)


if __name__ == "__main__":
    main()
