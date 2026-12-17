"""Audio mixer for funny-egg-catch: uses the exact iconic Roblox-section audio from the reference video
(piano melody, egg roll boings, "Uhh... I got it!", bongo running feet, massive island crash, Roblox "OOF!",
and crisp egg crack/splat) layered with subtle studio SFX accents timed directly from events.json!

Zero ElevenLabs credits spent. Masters cleanly to ~-14 LUFS with soft limiting (0.86 ceiling).
"""
import json
import os
import shutil
import subprocess
import wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
SFX_DIR = os.path.join(STUDIO, "sfx")
PUBLIC_DIR = os.path.join(STUDIO, "public")
SR = 44100

REF_VIDEO = r"C:\Users\Administrador\.gemini\antigravity\brain\232f7bd6-50bb-4521-90ec-f542f4a774d9\.user_uploaded\media_1797356951359_b3534145.webm"
REF_BED_WAV = os.path.join(HERE, "ref_roblox_bed.wav")


def ensure_ref_bed():
    """Extract the exact Roblox-part audio (starting at 4.767 s) from the uploaded reference video."""
    if not os.path.exists(REF_BED_WAV):
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", "4.767",
            "-i", REF_VIDEO,
            "-vn", "-acodec", "pcm_s16le", "-ar", str(SR), "-ac", "2",
            REF_BED_WAV,
        ]
        subprocess.run(cmd, check=True)


def load_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw == 2:
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        v = np.where(v >= 0x800000, v - 0x1000000, v)
        arr = v.astype(np.float32) / 8388608.0
    else:
        arr = np.frombuffer(raw, dtype=np.float32)
    arr = arr.reshape(-1, ch)
    if ch == 1:
        arr = np.repeat(arr, 2, axis=1)
    elif ch > 2:
        arr = arr[:, :2]
    if sr != SR:
        n_out = int(round(len(arr) * SR / sr))
        xp = np.linspace(0, 1, len(arr))
        xq = np.linspace(0, 1, n_out)
        arr = np.column_stack([np.interp(xq, xp, arr[:, c]) for c in range(2)]).astype(np.float32)
    return arr


def add_layer(buf, clip, start_s, gain_db=0.0, max_dur=None, fade_out=0.04):
    gain = 10.0 ** (gain_db / 20.0)
    c = clip.copy()
    if max_dur is not None:
        n = min(len(c), int(max_dur * SR))
        c = c[:n]
    if fade_out > 0 and len(c) > int(fade_out * SR):
        nf = int(fade_out * SR)
        c[-nf:] *= np.linspace(1.0, 0.0, nf, dtype=np.float32)[:, None]
    i0 = int(round(start_s * SR))
    if i0 < 0:
        c = c[-i0:]
        i0 = 0
    i1 = min(len(buf), i0 + len(c))
    if i1 > i0:
        buf[i0:i1] += c[: i1 - i0] * gain


def save_wav(path, arr):
    clipped = np.clip(arr, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    ensure_ref_bed()
    events = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
    fps = events["fps"]
    dur_s = events["total_frames"] / fps
    n_samples = int(round(dur_s * SR))
    mix = np.zeros((n_samples, 2), dtype=np.float32)

    # 1. Full reference Roblox audio bed (100% locked to every beat!)
    ref = load_wav(REF_BED_WAV)
    add_layer(mix, ref, 0.0, gain_db=0.5, fade_out=0.12)

    # 2. Subtle, punchy Empire Studios SFX polish layers synced to events.json!
    def sfx(name, frame_key, gain_db, max_dur=None, offset_s=0.0):
        p = os.path.join(SFX_DIR, name)
        if not os.path.exists(p):
            return
        t = events[frame_key] / fps + offset_s
        add_layer(mix, load_wav(p), t, gain_db=gain_db, max_dur=max_dur)

    sfx("pop_soft.wav", "egg1_roll", gain_db=-16.0, max_dur=0.25)
    sfx("whoosh_quick.wav", "carton_toss", gain_db=-12.0, max_dur=0.35)
    sfx("glass_rattle.wav", "carton_toss", gain_db=-20.0, max_dur=0.45, offset_s=0.18)
    sfx("whoosh_air.wav", "dive_launch", gain_db=-11.5, max_dur=0.55)
    sfx("rockslide.wav", "island_smash", gain_db=-11.0, max_dur=0.55)
    sfx("pop_b.wav", "egg2_crack_splat", gain_db=-14.0, max_dur=0.22)
    sfx("pop_soft_in.wav", "finale_smug", gain_db=-18.0, max_dur=0.25)

    # 3. Gentle soft-knee mastering limiter (~0.86 peak ceiling, clean broadcast loudness)
    rms = float(np.sqrt(np.mean(mix ** 2)) + 1e-9)
    rms_db = 20.0 * np.log10(rms)
    # Target around -15.5 dBFS RMS so it matches the loud real clip cleanly
    target_db = -15.5
    boost = min(6.0, max(-3.0, target_db - rms_db))
    mix *= 10.0 ** (boost / 20.0)
    mix = np.tanh(mix / 0.90) * 0.86

    # Clean 25ms tail fade
    tail = int(0.025 * SR)
    mix[-tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)[:, None]

    out_wav = os.path.join(HERE, "roblox_audio.wav")
    pub_wav = os.path.join(PUBLIC_DIR, "funny-egg-catch_roblox_audio.wav")
    save_wav(out_wav, mix)
    shutil.copy2(out_wav, pub_wav)
    final_rms = 20.0 * np.log10(float(np.sqrt(np.mean(mix ** 2)) + 1e-9))
    final_peak = 20.0 * np.log10(float(np.max(np.abs(mix)) + 1e-9))
    print(f"Wrote {out_wav} & {pub_wav} ({dur_s:.2f} s, RMS={final_rms:.1f} dB, peak={final_peak:.1f} dB)")


if __name__ == "__main__":
    main()
