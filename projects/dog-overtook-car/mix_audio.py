"""Synced audio extractor & master for dog-overtook-car.
Slices the exact Roblox portion (3.1333 s .. 15.5000 s = 12.3667 s = 371 frames @ 30 fps)
from reference.webm, applies clean gentle limiting & fades, and copies to public/.
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
REF = PROJ / "reference.webm"
OUT_WAV = PROJ / "roblox_audio.wav"
PUB_WAV = ROOT / "public" / "dog-overtook-car_roblox_audio.wav"

START_SEC = 94 / 30.0   # 3.1333 s exact hard cut from real clip to Roblox
DUR_SEC = 371 / 30.0    # 12.3667 s exact match to final.json (371 frames @ 30 fps)


def main():
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{START_SEC:.4f}",
        "-t", f"{DUR_SEC:.4f}",
        "-i", str(REF),
        "-vn",
        "-af", f"aresample=48000,alimiter=limit=0.85:level=disabled,afade=t=in:st=0:d=0.015,afade=t=out:st={DUR_SEC - 0.08:.3f}:d=0.08",
        "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le",
        str(OUT_WAV),
    ]
    subprocess.run(cmd, check=True)
    shutil.copy2(OUT_WAV, PUB_WAV)
    print(f"wrote {OUT_WAV} and copied to {PUB_WAV} ({DUR_SEC:.4f} s)")


if __name__ == "__main__":
    main()
