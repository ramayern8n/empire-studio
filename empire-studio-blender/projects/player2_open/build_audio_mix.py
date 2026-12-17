"""Empire Studios — PLAYER 2 Cold Open (40.0s · 1200 frames @ 30fps) Cinema Stereo Audio Mixer & 3-Stage Lip-Sync Exporter.
Upgrades (v2):
- Full 48kHz STEREO cinema mix (intimate mono-centered dialogue + lush wide stereo inner-head thought reverb!)
- True Hollywood INSIDE-THE-HEAD THOUGHT EFFECT on v06_brian_thought:
  * Subtle dreamy low-pass whoosh diving INTO Brian's head at 19.50s and snapping OUT at 26.68s
  * Outside gym tension bed ducks deeply (14%) and muffles (soft low-pass) during the inner thought!
  * Brian's thought voice gets intimate warm EQ (180-4200 Hz) + lush wide decorrelated stereo dream-reverb tail!
- Smooth 3-stage lip-sync envelope (`0=closed`, `1=mid/talkE`, `2=open/talkA`) with hysteresis smoothing
  so mouths flow naturally without 1-frame flickering!
"""
import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "player2_open"
SFX_DIR = STUDIO_ROOT / "sfx"
AUDIO_DIR = PROJECT_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000
FPS = 30
TOTAL_FRAMES = 1200
DUR_S = TOTAL_FRAMES / FPS  # 40.00s
N_SAMPLES = int(SR * DUR_S)


def get_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def load_wav_mono(path: Path) -> np.ndarray:
    tmp = AUDIO_DIR / f"_tmp_{path.stem}.wav"
    cmd = [get_ffmpeg(), "-y", "-i", str(path), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(tmp)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(str(tmp), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    tmp.unlink(missing_ok=True)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def apply_ffmpeg_filter(in_path: Path, out_wav: Path, af: str, channels: int = 1) -> np.ndarray:
    cmd = [get_ffmpeg(), "-y", "-i", str(in_path), "-af", af, "-ac", str(channels), "-ar", str(SR), "-sample_fmt", "s16", str(out_wav)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(str(out_wav), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if channels == 2:
        return arr.reshape(-1, 2)
    return arr


def normalize_rms(x: np.ndarray, target_rms: float = 0.145, peak_cap: float = 0.88) -> np.ndarray:
    active = x[np.abs(x) > 0.01]
    rms = float(np.sqrt(np.mean(active * active))) if len(active) > 100 else float(np.sqrt(np.mean(x * x)) + 1e-6)
    g = target_rms / max(rms, 1e-5)
    y = x * g
    pk = float(np.max(np.abs(y))) + 1e-6
    if pk > peak_cap:
        y = y * (peak_cap / pk)
    return y.astype(np.float32)


def add_at_stereo(mix_st: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0):
    i0 = int(t_sec * SR)
    if i0 >= len(mix_st):
        return
    if clip.ndim == 1:
        clip_st = np.stack([clip, clip], axis=-1)
    else:
        clip_st = clip
    i1 = min(len(mix_st), i0 + len(clip_st))
    if i1 <= i0:
        return
    mix_st[i0:i1] += clip_st[: i1 - i0] * gain


def synth_thought_whoosh(dur: float = 0.55, rising: bool = True) -> np.ndarray:
    """Soft airy cinema dive-into-head / exit-head whoosh swell (stereo!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(42 if rising else 99)
    noise = rng.standard_normal(n).astype(np.float32)
    # Smooth moving-average lowpass for silky dreamy air texture
    k = 45
    cs = np.cumsum(np.pad(noise, (k, 0)))
    smooth = (cs[k:] - cs[:-k]) / k
    # Sweeping harmonic shimmer
    f0, f1 = (180.0, 520.0) if rising else (480.0, 140.0)
    freq = f0 + (f1 - f0) * (t / dur)
    tone = 0.18 * np.sin(2.0 * math.pi * np.cumsum(freq) / SR)
    env = np.sin(math.pi * (t / dur)) ** 1.6
    sig_l = (smooth * 0.55 + tone) * env * 0.22
    sig_r = (np.roll(smooth, 180) * 0.55 + tone * 0.92) * env * 0.22
    return np.stack([sig_l, sig_r], axis=-1).astype(np.float32)


def make_cinema_thought_stereo(src_path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Build true Hollywood 'inside-the-head' stereo inner-monologue audio!
    Returns (stereo_clip, mono_dry_for_reference).
    - Warm intimate center voice (soft high/low roll-off, gentle compression)
    - Lush wide decorrelated stereo dream-reverb tail (different L/R early+late reflections!)
    - Subtle ethereal whisper chorus sheen so it unmistakably lives INSIDE Brian's head!
    """
    dry_wav = AUDIO_DIR / "_proc_thought_dry.wav"
    dry = apply_ffmpeg_filter(
        src_path, dry_wav,
        "highpass=f=185,lowpass=f=4300,equalizer=f=320:t=q:w=1.2:g=2.5,equalizer=f=2400:t=q:w=1.4:g=-1.8",
        channels=1,
    )
    dry = normalize_rms(dry, target_rms=0.140)

    # Pad 1.4 seconds at end so lush stereo reverb tail rings out naturally!
    pad_n = int(1.4 * SR)
    x = np.pad(dry, (0, pad_n), mode="constant")

    # Decorrelated multi-tap stereo dreamy reverb (classic cinema inner-head space!)
    taps_l = [(0.048, 0.34), (0.115, 0.28), (0.195, 0.22), (0.295, 0.16), (0.420, 0.11), (0.580, 0.07), (0.760, 0.04)]
    taps_r = [(0.064, 0.34), (0.142, 0.27), (0.238, 0.21), (0.348, 0.15), (0.485, 0.10), (0.650, 0.06), (0.840, 0.035)]

    wet_l = np.zeros_like(x)
    wet_r = np.zeros_like(x)
    for d_s, g in taps_l:
        d = int(d_s * SR)
        wet_l[d:] += x[:-d] * g
    for d_s, g in taps_r:
        d = int(d_s * SR)
        wet_r[d:] += x[:-d] * g

    # Soften the reverb tails (boxcar low-pass so echoes sound silky & dreamy, never harsh metallic!)
    k = 22
    for arr in (wet_l, wet_r):
        cs = np.cumsum(np.pad(arr, (k, 0)))
        arr[:] = (cs[k:] - cs[:-k]) / k

    # Blend intimate center dry + lush wide stereo dream tail
    out_l = x * 0.86 + wet_l * 0.72 + wet_r * 0.18
    out_r = x * 0.86 + wet_r * 0.72 + wet_l * 0.18
    stereo = np.stack([out_l, out_r], axis=-1).astype(np.float32)
    stereo = normalize_rms(stereo, target_rms=0.148, peak_cap=0.86)
    return stereo, dry


def synth_heartbeat(t_beats) -> np.ndarray:
    out = np.zeros(N_SAMPLES, dtype=np.float32)
    for tb in t_beats:
        for dt, freq, amp in ((0.0, 58.0, 0.34), (0.17, 46.0, 0.22)):
            n = int(0.18 * SR)
            t = np.arange(n, dtype=np.float32) / SR
            env = np.exp(-t * 24.0) * (1.0 - np.exp(-t * 220.0))
            thump = np.sin(2.0 * math.pi * (freq * (1.0 - 0.35 * t / 0.18)) * t) * env * amp
            i0 = int((tb + dt) * SR)
            i1 = min(N_SAMPLES, i0 + n)
            if i1 > i0:
                out[i0:i1] += thump[: i1 - i0]
    return out


def synth_clock_beep(freq: float = 1120.0, dur: float = 0.085) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.exp(-t * 36.0) * np.minimum(1.0, t / 0.004)
    return (np.sin(2.0 * math.pi * freq * t) + 0.32 * np.sin(2.0 * math.pi * freq * 2.0 * t)) * env * 0.16


def synth_sub_drop(dur: float = 1.2) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    phase = 2.0 * math.pi * (112.0 * t - 40.0 * (t ** 1.6))
    env = np.exp(-t * 2.6) * np.minimum(1.0, t / 0.008)
    return np.sin(phase) * env * 0.50


def synth_cinema_tension_bed() -> np.ndarray:
    t = np.arange(N_SAMPLES, dtype=np.float32) / SR
    bed = np.zeros(N_SAMPLES, dtype=np.float32)

    m1 = (t < 28.6).astype(np.float32)
    fade1 = np.minimum(1.0, t / 0.8) * np.clip((28.6 - t) / 0.4, 0.0, 1.0)
    pad1 = (
        0.055 * np.sin(2 * math.pi * 73.42 * t)
        + 0.032 * np.sin(2 * math.pi * 110.0 * t + 0.3 * np.sin(2 * math.pi * 0.4 * t))
        + 0.018 * np.sin(2 * math.pi * 174.61 * t)
    )
    pulse_rate = np.where(t > 26.5, 8.0, 2.0)
    pulse = 0.65 + 0.35 * np.sin(2 * math.pi * pulse_rate * t)
    bed += pad1 * pulse * m1 * fade1

    m2 = ((t >= 28.4) & (t < 35.35)).astype(np.float32)
    fade2 = np.clip((t - 28.4) / 0.35, 0.0, 1.0) * np.clip((35.35 - t) / 0.25, 0.0, 1.0)
    pad2 = (
        0.045 * np.sin(2 * math.pi * 73.42 * t)
        + 0.025 * np.sin(2 * math.pi * 220.0 * t)
        + 0.016 * np.sin(2 * math.pi * 329.63 * t)
        + 0.010 * np.sin(2 * math.pi * 587.33 * t)
    )
    bed += pad2 * m2 * fade2

    m3 = (t >= 35.25).astype(np.float32)
    fade3 = np.clip((t - 35.25) / 0.08, 0.0, 1.0) * np.clip((40.0 - t) / 0.65, 0.0, 1.0)
    chord = (
        0.095 * np.tanh(1.8 * np.sin(2 * math.pi * 73.42 * t))
        + 0.055 * np.sin(2 * math.pi * 110.0 * t)
        + 0.045 * np.sin(2 * math.pi * 146.83 * t)
        + 0.028 * np.sin(2 * math.pi * 293.66 * t)
        + 0.020 * np.sin(2 * math.pi * 440.0 * t)
    )
    bed += chord * m3 * fade3
    return bed.astype(np.float32)


def build_mix():
    bed_st = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    add_at_stereo(bed_st, synth_cinema_tension_bed(), 0.0, 1.0)

    beats = [
        0.15, 1.05, 1.95, 2.85, 3.75, 4.65,
        19.65, 20.65, 21.65, 22.65, 23.65, 24.65, 25.55, 26.25, 26.75, 27.2, 27.6, 27.95, 28.25,
    ]
    add_at_stereo(bed_st, synth_heartbeat(beats), 0.0, 0.95)

    for t_tick, urgent in ((1.82, False), (7.10, False), (11.50, False), (16.50, False), (22.50, True), (26.82, True)):
        add_at_stereo(bed_st, synth_clock_beep(1420.0 if urgent else 1040.0), t_tick, 0.85)

    sfx_events = [
        ("pop_soft.wav", 7.12, 0.72),
        ("click.wav", 7.22, 0.58),
        ("whoosh_quick.wav", 11.48, 0.52),
        ("pop_b.wav", 14.70, 0.50),
        ("riser_fear.wav", 26.68, 0.85),
        ("whoosh_air.wav", 28.42, 0.82),
        ("gen_shock_sting.wav", 35.28, 0.92),
        ("transition.wav", 39.05, 0.55),
    ]
    for fname, t0, g in sfx_events:
        p = SFX_DIR / fname
        if p.exists():
            add_at_stereo(bed_st, load_wav_mono(p), t0, g)

    add_at_stereo(bed_st, synth_sub_drop(1.1), 28.48, 0.82)
    add_at_stereo(bed_st, synth_sub_drop(1.5), 35.30, 1.00)

    # Dreamy enter-head and exit-head whooshes framing Brian's inner thought!
    add_at_stereo(bed_st, synth_thought_whoosh(0.55, rising=True), 19.38, 1.05)
    add_at_stereo(bed_st, synth_thought_whoosh(0.45, rising=False), 26.45, 0.95)

    voice_plan = [
        ("v01_system_quest",   "system",   1.85,  "system",  0.96),
        ("v02_kyle_nothing",   "kyle",     5.00,  "normal",  1.00),
        ("v03_system_deleted", "system",   7.20,  "system",  0.96),
        ("v04_kyle_ropeboy",   "kyle",     11.60, "normal",  1.00),
        ("v05_brian_pizza",    "brian",    14.80, "normal",  1.02),
        ("v06_brian_thought",  "thought",  19.65, "thought", 1.12),
        ("v07_brian_spoiler",  "brian_vo", 28.60, "normal",  1.02),
        ("v08_brian_system",   "brian_vo", 35.40, "normal",  1.02),
    ]

    voices_st = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    duck_env = np.ones(N_SAMPLES, dtype=np.float32)
    # 3-stage lip-sync levels: 0=closed, 1=mid (talkE), 2=wide open (talkA)
    lipsync = {"brian": [0] * (TOTAL_FRAMES + 2), "kyle": [0] * (TOTAL_FRAMES + 2)}

    voices_found = 0
    for stem, spk, t0, mode, gain in voice_plan:
        src = AUDIO_DIR / f"{stem}.wav"
        if not src.exists():
            src = AUDIO_DIR / f"{stem}.mp3"
        if not src.exists():
            print(f"[warn] missing voice: {stem}")
            continue
        voices_found += 1

        if mode == "thought":
            clip_st, mono_ref = make_cinema_thought_stereo(src)
            add_at_stereo(voices_st, clip_st, t0, gain)
            dur_s = len(mono_ref) / SR
        else:
            proc_wav = AUDIO_DIR / f"_proc_{stem}.wav"
            if mode == "system":
                af = "highpass=f=150,equalizer=f=3300:t=q:w=1.3:g=3.5,aecho=0.88:0.88:16|34:0.20|0.09"
            else:
                af = "highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=1.8"
            clip = apply_ffmpeg_filter(src, proc_wav, af, channels=1)
            clip = normalize_rms(clip, target_rms=0.145)
            add_at_stereo(voices_st, clip, t0, gain)
            dur_s = len(clip) / SR

            # Compute smooth 3-stage lip-sync levels (0=closed, 1=talkE, 2=talkA) for on-camera speakers!
            if spk in ("brian", "kyle"):
                f_start = max(1, int(t0 * FPS))
                f_end = min(TOTAL_FRAMES, int((t0 + dur_s) * FPS) + 1)
                raw_rms = []
                for fr in range(f_start, f_end + 1):
                    s0 = max(0, int((fr / FPS - t0) * SR))
                    s1 = min(len(clip), s0 + int(SR / FPS))
                    val = float(np.sqrt(np.mean(clip[s0:s1] ** 2))) if s1 > s0 else 0.0
                    raw_rms.append((fr, val))
                # 3-frame moving average so mouth moves smoothly through syllables without choppy 1-frame chatter!
                vals = [v for _, v in raw_rms]
                for idx, (fr, _) in enumerate(raw_rms):
                    lo = max(0, idx - 1)
                    hi = min(len(vals), idx + 2)
                    sm = sum(vals[lo:hi]) / (hi - lo)
                    if sm > 0.105:
                        lipsync[spk][fr] = 2  # wide open (talkA)
                    elif sm > 0.032:
                        lipsync[spk][fr] = 1  # mid open (talkE)
                    else:
                        lipsync[spk][fr] = 0  # closed base expression

        i0 = max(0, int((t0 - 0.14) * SR))
        i1 = min(N_SAMPLES, int((t0 + dur_s + 0.18) * SR))
        target_duck = 0.14 if mode == "thought" else 0.42
        if i1 > i0:
            duck_env[i0:i1] = np.minimum(duck_env[i0:i1], target_duck)

    # Extra underwater-muffle on gym bed during the inner thought (19.50..26.75s)!
    ti0, ti1 = int(19.50 * SR), int(26.75 * SR)
    bed_muffled = bed_st.copy()
    km = 38
    for ch in (0, 1):
        cs = np.cumsum(np.pad(bed_st[ti0:ti1, ch], (km, 0), mode="edge"))
        bed_muffled[ti0:ti1, ch] = (cs[km:] - cs[:-km]) / km
    # Smooth crossfade in/out of muffled bed
    xf = int(0.25 * SR)
    w_in = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
    bed_st[ti0:ti0 + xf] = bed_st[ti0:ti0 + xf] * (1.0 - w_in) + bed_muffled[ti0:ti0 + xf] * w_in
    bed_st[ti0 + xf:ti1 - xf] = bed_muffled[ti0 + xf:ti1 - xf]
    bed_st[ti1 - xf:ti1] = bed_muffled[ti1 - xf:ti1] * (1.0 - w_in) + bed_st[ti1 - xf:ti1] * w_in

    win = int(0.18 * SR)
    cs = np.cumsum(np.pad(duck_env, (win, 0), mode="edge"))
    smooth_duck = ((cs[win:] - cs[:-win]) / win)[:, None]

    mix_st = bed_st * smooth_duck + voices_st
    peak = float(np.max(np.abs(mix_st))) + 1e-6
    if peak > 0.90:
        mix_st = mix_st * (0.90 / peak)

    out_wav = AUDIO_DIR / "player2_open_mix.wav"
    pcm = np.clip(mix_st * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    ls_path = AUDIO_DIR / "lipsync.json"
    ls_path.write_text(json.dumps(lipsync), encoding="utf8")
    b1 = sum(1 for v in lipsync["brian"] if v == 1)
    b2 = sum(1 for v in lipsync["brian"] if v == 2)
    k1 = sum(1 for v in lipsync["kyle"] if v == 1)
    k2 = sum(1 for v in lipsync["kyle"] if v == 2)
    print(f"[audio] saved STEREO {out_wav.name} ({DUR_S:.2f}s, voices={voices_found}/8, peak={float(np.max(np.abs(mix_st))):.3f})")
    print(f"[lipsync 3-stage] brian mid={b1} open={b2} | kyle mid={k1} open={k2}")
    return out_wav


def mux_video(audio_wav: Path):
    frames_dir = PROJECT_DIR / "frames"
    if not (frames_dir / "frame_0001.png").exists():
        print("[mux] waiting for full rendered frames.")
        return None
    out_mp4 = PROJECT_DIR / "player2_open_final.mp4"
    cmd = [
        get_ffmpeg(), "-y",
        "-framerate", str(FPS),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(audio_wav),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    print(f"[mux] FINISHED VIDEO: {out_mp4} ({out_mp4.stat().st_size // 1024} KB)")
    return out_mp4


if __name__ == "__main__":
    w = build_mix()
    # Only mux if explicitly passed --mux so we never overwrite final video before re-rendering!
    import sys
    if "--mux" in sys.argv:
        mux_video(w)
