"""Audio splitter, synced SFX/voice mixer, and final 1080x1920 MP4 assembler for Snapping Turtle Short.
1) Splits Brian's ElevenLabs take into clean reusable WAV clips in sfx/voz/
2) Mixes Brian's micro-lines + crisp Foley SFX (bite snaps, pop, whoosh) synced to the exact 331-frame timeline
3) Encodes the 331 Cycles OptiX PNG frames -> snapping_turtle_roblox.mp4 (1080x1920 @ 30fps, H.264 high)
4) Hard-cuts the real viral clip (0.00s .. 4.77s) cleanly into the Roblox Blender escalation (11.03s) -> final 15.8s Short!
"""
import argparse
import math
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

STUDIO_BLENDER = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
STUDIO_OLD = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio")
PROJ_DIR = STUDIO_BLENDER / "projects" / "snapping_turtle"
FRAMES_DIR = PROJ_DIR / "frames"
AUDIO_DIR = PROJ_DIR / "audio"
SFX_DIR = STUDIO_BLENDER / "sfx"
VOZ_DIR_B = SFX_DIR / "voz"
VOZ_DIR_OLD = STUDIO_OLD / "sfx" / "voz"
REAL_CLIP = Path(r"C:\Users\Administrador\.gemini\antigravity\brain\6a4c0865-1b74-49a9-953c-e0fd554f2862\.user_uploaded\media_1797338564963_51c08049.webm")

for d in (AUDIO_DIR, VOZ_DIR_B, VOZ_DIR_OLD):
    d.mkdir(parents=True, exist_ok=True)

SR = 48000
DURATION_S = 331 / 30.0  # 11.033s


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def detect_speech_segments(wav_path: Path, thresh_db=-34.0, min_silence_s=0.16, min_seg_s=0.12):
    """Detect non-silent speech segments inside a mono/stereo 48kHz WAV file."""
    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        n = w.getnframes()
        raw = struct.unpack(f"<{n * ch}h", w.readframes(n))
    # Mono RMS in 20ms windows
    win = int(sr * 0.02)
    step = win
    active = []
    for i in range(0, n, step):
        s_end = min(n, i + win)
        acc = 0.0
        cnt = 0
        for k in range(i * ch, s_end * ch, ch):
            v = raw[k] / 32768.0
            acc += v * v
            cnt += 1
        rms = math.sqrt(acc / max(1, cnt))
        db = 20.0 * math.log10(max(rms, 1e-6))
        active.append((i / sr, db > thresh_db))

    # Merge short silences and extract segments
    segs = []
    in_seg = False
    seg_start = 0.0
    last_on = 0.0
    for t, on in active:
        if on:
            if not in_seg:
                in_seg = True
                seg_start = max(0.0, t - 0.04)
            last_on = t
        else:
            if in_seg and (t - last_on) >= min_silence_s:
                seg_end = min(n / sr, last_on + 0.08)
                if seg_end - seg_start >= min_seg_s:
                    segs.append((seg_start, seg_end))
                in_seg = False
    if in_seg:
        seg_end = min(n / sr, last_on + 0.08)
        if seg_end - seg_start >= min_seg_s:
            segs.append((seg_start, seg_end))
    return segs


def split_voice_take(raw_mp3: Path):
    """Convert raw ElevenLabs take to 48kHz WAV and inspect/save speech segments."""
    full_wav = AUDIO_DIR / "brian_raw_take.wav"
    run(["ffmpeg", "-y", "-i", str(raw_mp3), "-ar", "48000", "-ac", "1", str(full_wav)])
    segs = detect_speech_segments(full_wav, thresh_db=-33.0, min_silence_s=0.18, min_seg_s=0.12)
    print(f"Detected {len(segs)} voice segments:")
    for idx, (a, b) in enumerate(segs):
        out = AUDIO_DIR / f"seg_{idx:02d}.wav"
        run(["ffmpeg", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(full_wav), "-ar", "48000", "-ac", "1", str(out)])
        print(f"  seg_{idx:02d}: {a:.2f}s -> {b:.2f}s ({b - a:.2f}s)")
    return segs


def mix_roblox_audio(clip_map: dict):
    """Mix Brian's timed micro-lines + crisp Foley SFX into 11.033s stereo 48kHz WAV!
    clip_map: list of (start_sec, Path, gain_db)
    """
    n_samples = int(round(DURATION_S * SR))
    buf_l = [0.0] * n_samples
    buf_r = [0.0] * n_samples

    def load_stereo_float(p: Path):
        tmp = AUDIO_DIR / f"_tmp_{p.stem}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(p), "-ar", str(SR), "-ac", "2", "-sample_fmt", "s16", str(tmp)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        with wave.open(str(tmp), "rb") as w:
            nf = w.getnframes()
            data = struct.unpack(f"<{nf * 2}h", w.readframes(nf))
        tmp.unlink(missing_ok=True)
        return data, nf

    for start_s, path, gain_db in clip_map:
        if not path.exists():
            print(f"  [warn] missing audio: {path}")
            continue
        data, nf = load_stereo_float(path)
        gain = 10.0 ** (gain_db / 20.0)
        off = int(round(start_s * SR))
        for i in range(nf):
            idx = off + i
            if 0 <= idx < n_samples:
                buf_l[idx] += (data[2 * i] / 32768.0) * gain
                buf_r[idx] += (data[2 * i + 1] / 32768.0) * gain
        print(f"  [mix] @{start_s:5.2f}s ({gain_db:+4.1f} dB) <- {path.name} ({nf / SR:.2f}s)")

    # Soft limiter so peaks never clip harshly
    peak = max(max(abs(x) for x in buf_l), max(abs(x) for x in buf_r), 1e-6)
    norm = min(1.0, 0.92 / peak)
    out_wav = AUDIO_DIR / "roblox_audio.wav"
    pcm = bytearray()
    for l, r in zip(buf_l, buf_r):
        il = max(-32767, min(32767, int(round(l * norm * 32767))))
        ir = max(-32767, min(32767, int(round(r * norm * 32767))))
        pcm += struct.pack("<hh", il, ir)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)
    print(f"[saved] Mixed Roblox audio -> {out_wav}")
    return out_wav


def assemble_final_short():
    """Encode Blender frames + audio and hard-cut after 4.77s real viral clip -> final 1080x1920 Short!"""
    roblox_mp4 = PROJ_DIR / "snapping_turtle_roblox.mp4"
    real_trim = PROJ_DIR / "real_clip_trim.mp4"
    final_mp4 = PROJ_DIR / "snapping_turtle_final.mp4"
    audio_wav = AUDIO_DIR / "roblox_audio.wav"

    # 1) Encode Blender PNG sequence + synced audio -> 1080x1920 @ 30fps H.264
    run([
        "ffmpeg", "-y",
        "-framerate", "30",
        "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-i", str(audio_wav),
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(roblox_mp4),
    ])

    # 2) Trim real clip cleanly to 4.77s normalized to exact 1080x1920 @ 30fps, 48kHz stereo, loudness matched
    run([
        "ffmpeg", "-y",
        "-ss", "0", "-t", "4.77",
        "-i", str(REAL_CLIP),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
        "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(real_trim),
    ])

    # 3) Hard cut concat (re-encoded seamlessly with loudnorm consistency)
    run([
        "ffmpeg", "-y",
        "-i", str(real_trim),
        "-i", str(roblox_mp4),
        "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(final_mp4),
    ])
    print(f"[FINAL SHORT READY] {final_mp4}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", type=str, help="Path to downloaded ElevenLabs MP3 to split")
    ap.add_argument("--assemble", action="store_true")
    args = ap.parse_args()
    if args.split:
        split_voice_take(Path(args.split))
    if args.assemble:
        assemble_final_short()
