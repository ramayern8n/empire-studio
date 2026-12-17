"""Empire Cinema 2.5 — PLAYER 2 Ep1 HALF 1 Muxer, Master Assembler & Loudness/QC Sheet Builder."""
import subprocess
import sys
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
    ("00_open_v3", EP1_DIR / "open_v3_frames", OPEN_AUDIO, 1200),
    ("01_block1",  EP1_DIR / "b1_frames",      EP1_DIR / "audio" / "b1_mix.wav", 2547),
    ("02_block2",  EP1_DIR / "b2_frames",      EP1_DIR / "audio" / "b2_mix.wav", 2869),
    ("03_block3",  EP1_DIR / "b3_frames",      EP1_DIR / "audio" / "b3_mix.wav", 1559),
    ("04_block4",  EP1_DIR / "b4_frames",      EP1_DIR / "audio" / "b4_mix.wav", 1727),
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


def assemble_half1():
    ff = get_ffmpeg()
    mp4s = []
    for tag, fdir, awav, nfr in SEGMENTS:
        mp4s.append(mux_segment(tag, fdir, awav, nfr))

    concat_txt = OUT_DIR / "half1_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in mp4s) + "\n", encoding="utf8")

    master = EP1_DIR / "player2_ep1_half1_master.mp4"
    subprocess.run([
        ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(master),
    ], check=True)
    print(f"\n[MASTER READY] {master} ({master.stat().st_size / (1024*1024):.1f} MB)")

    # Audio loudness & peak check
    res = subprocess.run(
        [ff, "-i", str(master), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for ln in res.stderr.splitlines():
        if "mean_volume" in ln or "max_volume" in ln or "Duration:" in ln:
            print(" ", ln.strip())

    # Extract 20 evenly spaced QC frames across the entire ~5m30s Half 1 master
    qc_dir = EP1_DIR / "half1_qc_frames"
    qc_dir.mkdir(parents=True, exist_ok=True)
    for old in qc_dir.glob("*.png"):
        old.unlink()
    subprocess.run([
        ff, "-y", "-i", str(master),
        "-vf", "fps=20/330,scale=640:360",
        "-frames:v", "20",
        str(qc_dir / "qc_%02d.png"),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[QC FRAMES] extracted {len(list(qc_dir.glob('*.png')))} stills -> {qc_dir}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--mux-one":
        want = sys.argv[2]
        for tag, fdir, awav, nfr in SEGMENTS:
            if want in tag:
                mux_segment(tag, fdir, awav, nfr)
    else:
        assemble_half1()
