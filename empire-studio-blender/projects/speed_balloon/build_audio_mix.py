"""Empire Studios — Frame-Accurate Stereo Cinema Audio Mix for `speed_balloon` (12.60 s @ 48 kHz).
Combines our 4 custom ElevenLabs SFX (`gen_balloon_pump_strain`, `gen_balloon_bounce`,
`gen_supersonic_kick_boom`, `gen_stadium_siuuu_roar`), free studio SFX library, and clean
NumPy cinematic sub-bass / motor whine / anime sparkle / cosmic space pad!
"""
import math
import subprocess
from pathlib import Path
import numpy as np

STUDIO_SFX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon")
OUT_WAV = PROJ_DIR / "speed_balloon_3d_audio.wav"

SR = 48000
DUR = 378.0 / 30.0  # 12.60 s exact match to 378 Blender frames @ 30 fps!
N = int(round(DUR * SR))


def load_wav(path: Path) -> np.ndarray:
    if not path.exists():
        print(f"[warn] missing sfx: {path}")
        return np.zeros(1, dtype=np.float32)
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    )
    arr = np.frombuffer(p.stdout, dtype=np.float32).copy()
    pk = float(np.max(np.abs(arr))) if len(arr) else 0.0
    if pk > 1e-5:
        arr /= pk
    return arr


def add_mono(buf: np.ndarray, sig: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0, max_dur: float = None, fade_in: float = 0.008, fade_out: float = 0.02):
    if len(sig) == 0:
        return
    s = sig.copy()
    if max_dur is not None:
        s = s[:int(max_dur * SR)]
    fi = min(len(s) // 2, int(fade_in * SR))
    fo = min(len(s) // 2, int(fade_out * SR))
    if fi > 1:
        s[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 1:
        s[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    if i0 < 0:
        s = s[-i0:]
        i0 = 0
    end = min(N, i0 + len(s))
    seg = s[:end - i0] * gain
    gl = math.cos((pan + 1.0) * math.pi * 0.25)
    gr = math.sin((pan + 1.0) * math.pi * 0.25)
    buf[i0:end, 0] += seg * gl
    buf[i0:end, 1] += seg * gr


def synth_pump_whine(dur: float, f0=125.0, f1=410.0) -> np.ndarray:
    """Ramping electric air compressor buzz + motor rattle."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    freq = f0 + (f1 - f0) * (t / dur) ** 1.4
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    sig = 0.55 * np.sin(phase) + 0.30 * np.sin(2.0 * phase) + 0.18 * np.sin(3.0 * phase)
    # Mechanical rattle amplitude modulation
    rattle = 0.72 + 0.28 * np.sin(2.0 * math.pi * (24.0 + 18.0 * (t / dur)) * t)
    sig *= rattle * np.linspace(0.45, 1.0, n, dtype=np.float32)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_sub_drop(dur: float = 0.85, f0=95.0, f1=34.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    freq = f0 * (f1 / f0) ** (t / dur)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 3.8)
    return (np.sin(phase) * env).astype(np.float32)


def synth_sparkle_chime(dur: float = 0.75) -> np.ndarray:
    """Bright starry-eyed anime worship twinkle arpeggio!"""
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)
    notes = [1046.5, 1318.5, 1568.0, 2093.0, 2637.0]
    for idx, f in enumerate(notes):
        st = int(idx * 0.055 * SR)
        ln = min(n - st, int(0.45 * SR))
        if ln <= 0:
            continue
        t = np.linspace(0.0, ln / SR, ln, dtype=np.float32)
        env = np.exp(-t * 8.5) * np.minimum(1.0, t / 0.008)
        out[st:st + ln] += 0.32 * (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(4 * math.pi * f * t)) * env
    return (out / (np.max(np.abs(out)) + 1e-6)).astype(np.float32)


def synth_space_bliss_pad(dur: float = 2.25) -> np.ndarray:
    """Peaceful heavenly cosmic chord for S7 held space reaction contrast!"""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    # Warm major-9 cosmic chord (C4, G4, D5, E5, B5)
    freqs = [261.63, 392.00, 587.33, 659.25, 987.77]
    sig = np.zeros(n, dtype=np.float32)
    for idx, f in enumerate(freqs):
        w = 0.30 if idx < 3 else 0.14
        vib = 1.0 + 0.003 * np.sin(2 * math.pi * (1.2 + idx * 0.3) * t)
        sig += w * np.sin(2 * math.pi * f * vib * t)
    env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.35 + 0.05)
    sig *= env
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def build_mix():
    buf = np.zeros((N, 2), dtype=np.float32)

    # Load ElevenLabs custom SFX + studio library SFX
    el_pump = load_wav(STUDIO_SFX / "gen_balloon_pump_strain.wav")
    el_bounce = load_wav(STUDIO_SFX / "gen_balloon_bounce.wav")
    el_kick = load_wav(STUDIO_SFX / "gen_supersonic_kick_boom.wav")
    el_siuuu = load_wav(STUDIO_SFX / "gen_stadium_siuuu_roar.wav")

    s_creak = load_wav(STUDIO_SFX / "gen_rim_creak_pop.wav")
    s_exp = load_wav(STUDIO_SFX / "explosion.wav")
    s_glass = load_wav(STUDIO_SFX / "glass_rattle.wav")
    s_rock = load_wav(STUDIO_SFX / "rockslide.wav")
    s_riser = load_wav(STUDIO_SFX / "riser.wav")
    s_rfear = load_wav(STUDIO_SFX / "riser_fear.wav")
    s_rburst = load_wav(STUDIO_SFX / "riser_burst.wav")
    s_wair = load_wav(STUDIO_SFX / "whoosh_air.wav")
    s_wquick = load_wav(STUDIO_SFX / "whoosh_quick.wav")
    s_wshort = load_wav(STUDIO_SFX / "whoosh_short.wav")
    s_pop_b = load_wav(STUDIO_SFX / "pop_b.wav")
    s_pop_c = load_wav(STUDIO_SFX / "pop_c.wav")
    s_bell = load_wav(STUDIO_SFX / "bell_pop.wav")
    s_click = load_wav(STUDIO_SFX / "click.wav")
    s_crowd = load_wav(STUDIO_SFX / "crowd_cheer.wav")
    s_steps = load_wav(STUDIO_SFX / "meme_footsteps_run.wav")
    s_rumble = load_wav(STUDIO_SFX / "rumble.wav")

    # S1 (0.00..1.80 s): Balloon wobbles in room & slams red gaming chair at f=30 (0.97s)!
    add_mono(buf, el_pump, 0.02, gain=0.68, pan=-0.15)
    add_mono(buf, s_creak, 0.35, gain=0.52, pan=0.10, max_dur=0.65)
    add_mono(buf, s_wshort, 0.85, gain=0.55, pan=0.25)
    add_mono(buf, s_rock, 0.96, gain=0.72, pan=0.35, max_dur=0.45)
    add_mono(buf, s_pop_b, 0.98, gain=0.62, pan=0.30)
    add_mono(buf, el_pump, 1.32, gain=0.62, pan=-0.10)

    # S2 (1.80..3.40 s): Macro close-up on Air Pump locked on MAX 999 PSI + sparks!
    add_mono(buf, s_pop_c, 1.80, gain=0.55)
    add_mono(buf, synth_pump_whine(1.62, 130.0, 385.0), 1.80, gain=0.44, pan=0.0)
    add_mono(buf, el_pump, 2.05, gain=0.62, pan=-0.08)
    add_mono(buf, el_pump, 2.68, gain=0.70, pan=0.08)
    for st_sp in (2.15, 2.48, 2.82, 3.08, 3.26):
        add_mono(buf, s_click, st_sp, gain=0.55, pan=math.sin(st_sp * 9) * 0.4)
    add_mono(buf, s_riser, 2.15, gain=0.48, max_dur=1.25)

    # S3 (3.40..5.20 s): Swelling -> 0.17 s tense pause (4.43..4.60s) -> WALL EXPLOSION at f=139 (4.60s)!
    add_mono(buf, synth_pump_whine(1.00, 385.0, 620.0), 3.40, gain=0.48, fade_out=0.04)
    add_mono(buf, s_rfear, 3.40, gain=0.62, max_dur=1.02, fade_out=0.03)
    add_mono(buf, el_pump, 3.65, gain=0.72)
    add_mono(buf, s_creak, 4.02, gain=0.76, max_dur=0.40, fade_out=0.02)
    # 4.43..4.60s = DELIBERATE COMEDIC SILENCE / TENSE BREATH before the wall explodes!
    add_mono(buf, s_exp, 4.60, gain=0.95, max_dur=0.85)
    add_mono(buf, s_glass, 4.62, gain=0.68, pan=-0.25, max_dur=0.75)
    add_mono(buf, s_rock, 4.64, gain=0.65, pan=0.25, max_dur=0.70)
    add_mono(buf, s_wair, 4.72, gain=0.78, pan=-0.35, max_dur=0.65)

    # S4 (5.20..7.00 s): Sunlit Stadium — Balloon arcs in & bounces twice onto Penalty Spot!
    add_mono(buf, s_crowd, 5.20, gain=0.18, max_dur=1.80, fade_in=0.15, fade_out=0.25)
    add_mono(buf, s_wquick, 5.22, gain=0.62, pan=-0.45)
    add_mono(buf, el_bounce, 5.56, gain=0.92, pan=-0.20, max_dur=1.42)  # Bounce 1 at f=169 (5.60s) + Bounce 2 at f=188 (6.23s)!
    add_mono(buf, synth_sub_drop(0.32, 115.0, 48.0), 5.60, gain=0.55, pan=-0.25)
    add_mono(buf, synth_sub_drop(0.28, 105.0, 46.0), 6.23, gain=0.46, pan=-0.05)

    # S5A (7.00..8.10 s): Epic Low-Angle CR7 Reveal!
    add_mono(buf, synth_sub_drop(0.95, 88.0, 32.0), 7.00, gain=0.78)
    add_mono(buf, s_rumble, 7.00, gain=0.36, max_dur=1.08)
    add_mono(buf, s_rburst, 7.12, gain=0.58, max_dur=0.96)

    # S5B (8.10..8.80 s): Speed flips to STARRY-EYED JOY inside balloon!
    add_mono(buf, s_wshort, 8.10, gain=0.52)
    add_mono(buf, s_bell, 8.26, gain=0.78)
    add_mono(buf, synth_sparkle_chime(0.60), 8.28, gain=0.62)

    # S6 (8.80..10.40 s): CR7 Run-Up -> 0.16s Wind-up -> SUPERSONIC KICK (f=292 = 9.70s) -> SIIIUUU!
    add_mono(buf, s_steps, 8.80, gain=0.68, max_dur=0.72)
    # 9.54..9.70s = Crisp anticipation breath before boot impact!
    add_mono(buf, el_kick, 9.68, gain=1.00, max_dur=0.80)
    add_mono(buf, synth_sub_drop(0.55, 130.0, 28.0), 9.70, gain=0.82)
    add_mono(buf, s_wair, 9.78, gain=0.80, max_dur=0.62)
    add_mono(buf, el_siuuu, 9.86, gain=0.92, max_dur=0.78)
    add_mono(buf, s_crowd, 9.84, gain=0.52, max_dur=0.60, fade_out=0.06)

    # S7 (10.40..12.60 s — 2.20 s HELD FINAL REACTION IN ORBIT!): Comedic Space Hush + Heavenly Bliss!
    add_mono(buf, synth_space_bliss_pad(2.20), 10.40, gain=0.42, fade_in=0.18, fade_out=0.28)
    add_mono(buf, synth_sparkle_chime(0.75), 10.52, gain=0.34, pan=0.22)
    add_mono(buf, s_bell, 11.45, gain=0.30, pan=-0.18)

    # Soft-clip master limiter & normalize cleanly to -1.5 dBFS
    buf = np.tanh(buf * 0.92) * 0.94
    pcm = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)

    raw_path = PROJ_DIR / "_tmp_mix.raw"
    raw_path.write_bytes(pcm.tobytes())
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", str(raw_path), str(OUT_WAV)],
        check=True,
    )
    raw_path.unlink(missing_ok=True)
    print(f"[audio] Saved stereo master mix: {OUT_WAV} ({DUR:.2f} s)")


if __name__ == "__main__":
    build_mix()
