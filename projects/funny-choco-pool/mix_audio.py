"""Synced audio extractor/master for funny-choco-pool.
Slices the exact Roblox portion (3.90 s .. 18.8667 s = 14.9667 s = 449 frames @ 30 fps)
from reference.webm, applies clean gentle limiting & mastering, and copies to public/.
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
REF = PROJ / "reference.webm"
OUT_WAV = PROJ / "roblox_audio.wav"
PUB_WAV = ROOT / "public" / "funny-choco-pool_roblox_audio.wav"

START_SEC = 3.90
DUR_SEC = 449 / 30.0  # 14.9667 s exact match to final.json


def main():
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{START_SEC:.4f}",
        "-t", f"{DUR_SEC:.4f}",
        "-i", str(REF),
        "-vn",
        "-af", "aresample=48000,alimiter=limit=0.85:level=disabled,afade=t=in:st=0:d=0.015,afade=t=out:st=14.88:d=0.08",
        "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le",
        str(OUT_WAV),
    ]
    subprocess.run(cmd, check=True)
    shutil.copy2(OUT_WAV, PUB_WAV)
    print(f"wrote {OUT_WAV} and copied to {PUB_WAV} ({DUR_SEC:.3f} s)")


if __name__ == "__main__":
    main()
