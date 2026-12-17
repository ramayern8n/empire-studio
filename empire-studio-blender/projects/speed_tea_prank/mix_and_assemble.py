"""Empire Studios — Audio Mix, 3-Stage Lip-Sync Schedule & Final Short Assembler
for 'Nice Try! It's Empty!' (Speed Turkish Tea Prank Remix).

Timeline (3D Blender part = 396 frames @ 30 fps = 13.20 s):
  S1 (0.00-2.20 s, F1-66):    Brian enters -> "For our tradition..." (at 0.70 s) + hot steam hiss
  S2 (2.20-3.70 s, F67-111):  Fake trip whoosh (2.35 s) + Speed catches pot CLANG! (3.06 s = F92)
  S3 (3.70-6.30 s, F112-189): Speed: "Nah bro! You can't prank me twice! It's EMPTY!" (3.85 s) + metallic shake
  S4 (6.30-7.40 s, F190-222): Silence -> single tea drip PLIP! (6.83 s = F205) -> pressure glug/rumble (6.93-7.40 s)
  S5 (7.40-10.00 s, F223-300): Lid POP! (7.43 s) + pressurized tea geyser blast + Speed: "AAAHH! HOT! HOT! HOT!" + chair crash (8.40 s)
  S6 (10.00-11.30 s, F301-339): Tea slurp (10.20 s) + Brian: "Oops. Wrong pot." (10.50 s)
  S7 (11.30-13.20 s, F340-396): Sizzling steam + angry Speed bark/growl (12.25 s = F368)

Usage:
  python mix_and_assemble.py --mix-only     -> Builds stereo 48kHz `audio/roblox_mix.wav` + `audio/lipsync.json`
  python mix_and_assemble.py --assemble     -> Muxes real clip (0.00-3.95s) + 1080x1920 Blender render + stereo mix -> `out_final.mp4`
"""
import argparse
import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
LEGACY_SFX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJECT_DIR = STUDIO_ROOT / "projects" / "speed_tea_prank"
AUDIO_DIR = PROJECT_DIR / "audio"

SR = 48000
FPS = 30
TOTAL_FRAMES = 490  # 16.33 s @ 30 fps (+ 3.65 s real clip = 19.98 s total!)
DUR_3D = TOTAL_FRAMES / FPS
CLIP_START = 0.0
CLIP_DUR = 3.65


def load_wav_mono(path: Path, target_sr: int = SR, tempo: float = 1.0) -> np.ndarray:
    """Load any wav/mp3 cleanly as float32 mono array at 48 kHz using ffmpeg (with optional pitch-safe atempo)."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if abs(tempo - 1.0) > 0.01:
        cmd += ["-af", f"atempo={tempo:.3f}"]
    cmd += ["-ac", "1", "-ar", str(target_sr), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_leading_silence(x: np.ndarray, thresh: float = 0.012, pad_s: float = 0.015) -> np.ndarray:
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    start = max(0, int(idx[0]) - int(pad_s * SR))
    return x[start:]


def synth_drip(dur: float = 0.14) -> np.ndarray:
    """Crisp comedy water-drop 'PLIP!' upward pitch chirp."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f0, f1 = 520.0, 1680.0
    phase = 2.0 * np.pi * (f0 * t + (f1 - f0) * (t ** 2) / (2.0 * dur))
    env = np.exp(-t * 28.0) * np.minimum(1.0, t / 0.004)
    return (0.75 * np.sin(phase) * env).astype(np.float32)


def synth_metal_catch(dur: float = 0.35) -> np.ndarray:
    """Punchy stainless teapot catch CLANG! (ringing steel partials + dry slap)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(42)
    slap = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 65.0) * 0.55
    ring = (
        0.40 * np.sin(2 * np.pi * 840 * t) * np.exp(-t * 14.0)
        + 0.30 * np.sin(2 * np.pi * 1590 * t) * np.exp(-t * 18.0)
        + 0.20 * np.sin(2 * np.pi * 2410 * t) * np.exp(-t * 24.0)
        + 0.35 * np.sin(2 * np.pi * 115 * t) * np.exp(-t * 22.0)
    )
    return (slap + ring).astype(np.float32)


def synth_glug_pressure(dur: float = 0.52) -> np.ndarray:
    """Rising ominous boiling pot rumble + glug bubbles right before explosion."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    freq = 68.0 + 135.0 * (t / dur) ** 2
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    rumble = 0.45 * np.sin(phase) * (0.35 + 0.65 * (t / dur))
    glug = 0.35 * np.sin(2 * np.pi * (240 + 180 * np.sin(2 * np.pi * 11 * t)) * t) * (0.4 + 0.6 * (t / dur))
    return (rumble + glug).astype(np.float32)


def synth_hydrant_jet(dur: float = 2.15) -> np.ndarray:
    """High-pressure fire-hydrant boiling tea geyser roar (filtered noise + frothy splash modulation)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(101)
    wn = rng.standard_normal(n).astype(np.float32)
    # Fast 1-pole band smoothing via cumulative sum
    cs = np.cumsum(wn)
    k = 18
    lp = np.empty_like(wn)
    lp[:k] = cs[:k] / np.arange(1, k + 1)
    lp[k:] = (cs[k:] - cs[:-k]) / k
    froth = 0.72 + 0.28 * np.sin(2 * np.pi * 17.0 * t + 0.7 * np.sin(2 * np.pi * 5.0 * t))
    env = np.minimum(1.0, t / 0.04) * np.where(t < 1.35, 1.0, np.exp(-(t - 1.35) * 2.8))
    return (0.85 * lp * froth * env + 0.25 * wn * env).astype(np.float32)


def synth_slurp(dur: float = 0.36) -> np.ndarray:
    """Crisp comedic tea sip slurp for Brian."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(9)
    wn = rng.standard_normal(n).astype(np.float32)
    mod = np.sin(2 * np.pi * (950 + 1600 * (t / dur)) * t)
    env = np.sin(np.pi * (t / dur)) ** 0.7
    return (0.28 * wn * (0.4 + 0.6 * np.abs(mod)) * env).astype(np.float32)


def place_stereo(buf: np.ndarray, sig: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0, max_dur: float = None):
    """Mix mono signal into stereo buffer (N, 2) at t_sec with constant-power pan (-1=L, +1=R)."""
    if max_dur is not None:
        sig = sig[:int(max_dur * SR)]
    start = int(round(t_sec * SR))
    if start >= len(buf) or len(sig) == 0:
        return
    end = min(len(buf), start + len(sig))
    seg = sig[:end - start] * gain
    ang = (pan + 1.0) * 0.25 * math.pi
    buf[start:end, 0] += seg * math.cos(ang)
    buf[start:end, 1] += seg * math.sin(ang)


def compute_lipsync_from_wav(sig: np.ndarray, start_sec: float, total_frames: int) -> dict:
    """Compute smooth 3-frame moving-average RMS lip-sync syllables (`closed`/`E`/`A`/`O`/`shout`) per frame."""
    rms = np.zeros(total_frames, dtype=np.float32)
    for f in range(1, total_frames + 1):
        t0 = (f - 1) / FPS - start_sec
        t1 = f / FPS - start_sec
        i0, i1 = int(t0 * SR), int(t1 * SR)
        if i1 <= 0 or i0 >= len(sig):
            continue
        seg = sig[max(0, i0):min(len(sig), i1)]
        if len(seg) > 0:
            rms[f - 1] = float(np.sqrt(np.mean(seg ** 2)))

    # 3-frame moving average to kill 1-frame mouth jitter
    smooth = np.convolve(rms, np.array([0.25, 0.50, 0.25]), mode="same")
    peak = max(1e-4, float(np.max(smooth)))
    out = {}
    for f in range(1, total_frames + 1):
        v = smooth[f - 1] / peak
        if v < 0.08:
            syl = "closed"
        elif v < 0.28:
            syl = "E"
        elif v < 0.58:
            syl = "O" if (f % 4 == 0) else "A"
        else:
            syl = "shout" if v > 0.80 else "A"
        out[str(f)] = syl
    return out


def build_mix():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    n_samples = int(round(DUR_3D * SR))
    mix = np.zeros((n_samples, 2), dtype=np.float32)
    lipsync = {"brian": {}, "speed": {}}

    def sfx(name: str):
        p = LEGACY_SFX / name
        return load_wav_mono(p) if p.exists() else None

    # 1. Continuous gentle steam hiss in S1-S2 & S7
    hiss = sfx("hiss.wav")
    if hiss is not None:
        place_stereo(mix, hiss, 0.05, gain=0.14, pan=0.22, max_dur=2.6)
        place_stereo(mix, hiss, 14.30, gain=0.20, pan=0.0, max_dur=2.00)

    # 2. S2 Fake trip whoosh + metal catch CLANG! (F92 = 3.06s)
    whoosh = sfx("whoosh_quick.wav")
    if whoosh is not None:
        place_stereo(mix, whoosh, 2.32, gain=0.45, pan=0.15, max_dur=0.65)
    place_stereo(mix, synth_metal_catch(), 3.04, gain=0.80, pan=-0.05)

    # 3. S3 Teapot rattle/shake while Speed brags (3.70-8.20s = F112-246)
    rattle = sfx("glass_rattle.wav")
    if rattle is not None:
        place_stereo(mix, rattle, 4.45, gain=0.20, pan=0.0, max_dur=0.55)
    pop_s = sfx("pop_soft.wav")
    if pop_s is not None:
        place_stereo(mix, pop_s, 6.85, gain=0.35, pan=0.0, max_dur=0.25)

    # 4. S4 Silence Beat (F247-282 = 8.20-9.40s) -> Single Tea Drip PLIP! (F262 = 8.73s) -> Pressure Glug Rumble!
    place_stereo(mix, synth_drip(), 8.72, gain=0.95, pan=0.0)
    place_stereo(mix, synth_glug_pressure(0.56), 8.84, gain=0.72, pan=0.0)
    rumble = sfx("rumble.wav")
    if rumble is not None:
        place_stereo(mix, rumble, 8.86, gain=0.34, pan=0.0, max_dur=0.52)

    # 5. S5 TEA HYDRANT EXPLOSION! (F283-372 = 9.40-12.40s)
    pop_b = sfx("pop_b.wav")
    if pop_b is not None:
        place_stereo(mix, pop_b, 9.42, gain=0.95, pan=0.0, max_dur=0.30)
    expl = sfx("explosion.wav")
    if expl is not None:
        place_stereo(mix, expl, 9.44, gain=0.52, pan=0.0, max_dur=0.85)
    splash = sfx("gen_splash_dive.wav")
    if splash is not None:
        place_stereo(mix, splash, 9.52, gain=0.72, pan=-0.08, max_dur=1.40)
    place_stereo(mix, synth_hydrant_jet(2.35), 9.45, gain=0.62, pan=0.0)
    if rattle is not None:
        place_stereo(mix, rattle, 10.65, gain=0.52, pan=0.25, max_dur=0.65)

    # 6. S6 Brian calm tea slurp (F373-430 = 12.40-14.33s)
    place_stereo(mix, synth_slurp(0.32), 12.46, gain=0.68, pan=0.12)

    # 7. Voices (ElevenLabs generated files saved in `audio/vo_*.wav`, timed frame-exact to shots!)
    voice_cues = [
        ("brian", AUDIO_DIR / "vo_brian_tradition.wav", 0.30, 1.08, 0.12, 1.02),
        ("speed", AUDIO_DIR / "vo_speed_empty.wav",     3.74, 1.18, -0.05, 1.12),
        ("speed", AUDIO_DIR / "vo_speed_hot.wav",       9.62, 1.24, 0.0,  1.05),
        ("brian", AUDIO_DIR / "vo_brian_wrongpot.wav", 12.78, 1.10, 0.10, 1.12),
        ("speed", AUDIO_DIR / "vo_speed_bark.wav",     14.78, 1.18, 0.0,  1.15),
    ]
    for who, vpath, t_on, gain, pan, tempo in voice_cues:
        if not vpath.exists():
            print(f"[warn] voice file missing (skipping): {vpath.name}")
            continue
        sig = trim_leading_silence(load_wav_mono(vpath, tempo=tempo))
        # Normalize voice peak cleanly to 0.86 before applying cue gain
        pk = float(np.max(np.abs(sig)))
        if pk > 1e-4:
            sig = sig * (0.86 / pk)
        place_stereo(mix, sig, t_on, gain=gain, pan=pan)
        ls_map = compute_lipsync_from_wav(sig, t_on, TOTAL_FRAMES)
        for fk, sv in ls_map.items():
            if sv != "closed":
                lipsync[who][fk] = sv
        print(f"[voice] {vpath.name}: dur={len(sig)/SR:.2f}s @ {t_on:.2f}s -> ends {t_on + len(sig)/SR:.2f}s")

    # Optional subtle dog_bark fallback if vo_speed_bark.wav not present
    if not (AUDIO_DIR / "vo_speed_bark.wav").exists():
        bark = sfx("dog_bark.wav")
        if bark is not None:
            place_stereo(mix, bark, 12.22, gain=0.65, pan=0.0, max_dur=0.65)

    # Soft-clip limiter + loudness polish (~ -14 LUFS target)
    mix = np.tanh(mix * 1.15) * 0.94
    wav_out = AUDIO_DIR / "roblox_mix.wav"
    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(wav_out), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    ls_out = AUDIO_DIR / "lipsync.json"
    ls_out.write_text(json.dumps(lipsync, indent=2), encoding="utf-8")
    print(f"[MIX SAVED] {wav_out} ({DUR_3D:.2f}s stereo 48kHz) + {ls_out}")


def assemble_final():
    src_clip = PROJECT_DIR / "source_clip.mp4"
    frames_pat = PROJECT_DIR / "frames" / "frame_%03d.png"
    wav_in = AUDIO_DIR / "roblox_mix.wav"
    part_real = PROJECT_DIR / "_part_real.mp4"
    part_3d = PROJECT_DIR / "_part_3d.mp4"
    out_mp4 = PROJECT_DIR / "speed_tea_prank_final.mp4"

    # 1. Normalize real clip segment (0.00 -> 3.95s, 1080x1920, 30 fps, stereo 48kHz, loudnorm -14 LUFS)
    subprocess.run([
        "ffmpeg", "-y", "-ss", str(CLIP_START), "-t", str(CLIP_DUR), "-i", str(src_clip),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
        "-af", "aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", str(part_real)
    ], check=True)

    # 2. Encode Blender 1080x1920 Cycles OptiX sequence + stereo audio mix
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", str(frames_pat), "-i", str(wav_in),
        "-vf", "setsar=1",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(part_3d)
    ], check=True)

    # 3. Seamless concat real clip + Blender Cinema 2.5 remix!
    concat_txt = PROJECT_DIR / "_concat.txt"
    concat_txt.write_text(f"file '{part_real.name}'\nfile '{part_3d.name}'\n", encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(out_mp4)
    ], check=True)
    print(f"[FINAL SHORT] {out_mp4}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mix-only", action="store_true")
    ap.add_argument("--assemble", action="store_true")
    args = ap.parse_args()
    if args.mix_only or not args.assemble:
        build_mix()
    if args.assemble:
        assemble_final()
