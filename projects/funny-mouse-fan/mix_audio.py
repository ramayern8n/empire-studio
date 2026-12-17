"""Frame-accurate synced audio mix for funny-mouse-fan (0 ElevenLabs credits!).
Reads projects/funny-mouse-fan/events.json, extracts the iconic viral sounds from source_clip.webm
(mouse squeak, 2 cartoon screams, cartoon boing, OIIA OIIA spinning meme), layers studio sfx/ & crisp foley
(mouse tile patter, mop thud, cheese crunch, accelerating ceiling-fan blade whir), and writes:
  - projects/funny-mouse-fan/roblox_audio.wav
  - public/funny-mouse-fan_roblox_audio.wav
"""
import json
import os
import shutil
import subprocess
import sys
import numpy as np
import imageio_ffmpeg

STUDIO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(STUDIO, "scripts"))
os.chdir(STUDIO)

from remix_audio import Mix, SR, db

HERE = os.path.join(STUDIO, "projects", "funny-mouse-fan")
SRC = os.path.join(HERE, "source_clip.webm")
EVENTS = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
FPS = EVENTS["fps"]
DUR = EVENTS["total_s"]
MARKS = EVENTS["marks"]


def load_clip_slice(t0: float, t1: float) -> np.ndarray:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, "-v", "error",
        "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}",
        "-i", SRC,
        "-ac", "1", "-ar", str(SR), "-f", "s16le", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    # Normalize slice gently to -3 dBFS peak so mix gains are predictable
    pk = float(np.max(np.abs(x))) if len(x) else 1.0
    if pk > 1e-5:
        x = x * (db(-3.0) / pk)
    return x


def speed_shift(x: np.ndarray, factor: float) -> np.ndarray:
    """Resample audio by `factor` (>1 = faster & slightly higher pitch for comedic turbo spin!)."""
    n_out = max(1, int(len(x) / factor))
    idx = np.linspace(0, len(x) - 1, n_out)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


def synth_mouse_patter(dur_s: float) -> np.ndarray:
    """Tiny cute rhythmic mouse paws tapping across travertine tiles."""
    n = int(dur_s * SR)
    y = np.zeros(n, np.float32)
    rng = np.random.default_rng(42)
    step = 0.065
    t = 0.02
    while t < dur_s - 0.04:
        i = int(t * SR)
        L = int(0.028 * SR)
        tt = np.arange(L) / SR
        env = np.exp(-tt * 140.0)
        tap = (np.sin(2 * np.pi * (1650 + rng.uniform(-220, 260)) * tt) * 0.55 +
               rng.normal(0, 0.25, L)) * env
        j = min(n, i + L)
        y[i:j] += tap[:j - i]
        t += step + rng.uniform(-0.008, 0.01)
    return y


def synth_mop_thud() -> np.ndarray:
    """Soft muffled microfiber mop-head thud on ceramic tile."""
    L = int(0.22 * SR)
    tt = np.arange(L) / SR
    rng = np.random.default_rng(99)
    body = np.sin(2 * np.pi * (120 * np.exp(-tt * 8.0)) * tt) * np.exp(-tt * 24.0)
    brush = rng.normal(0, 0.18, L) * np.exp(-tt * 38.0)
    return (body * 0.85 + brush * 0.35).astype(np.float32)


def synth_cheese_crunch() -> np.ndarray:
    """Cute cartoon crisp nibble crunch on Swiss cheese."""
    L = int(0.18 * SR)
    tt = np.arange(L) / SR
    rng = np.random.default_rng(77)
    noise = rng.normal(0, 1.0, L)
    # Two rapid crisp bite bursts
    env = np.exp(-((tt - 0.03) / 0.022) ** 2) + 0.75 * np.exp(-((tt - 0.095) / 0.025) ** 2)
    # High-pass emphasize crisp nibble
    hp = np.diff(noise, prepend=0)
    return (hp * env * 0.55).astype(np.float32)


def synth_fan_whir(dur_s: float, hz_start: float, hz_end: float) -> np.ndarray:
    """Rhythmic airy ceiling-fan blade chopping whoosh that speeds up smoothly."""
    n = int(dur_s * SR)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(123)
    # Smoothly ramping blade-pass frequency
    freq = np.linspace(hz_start, hz_end, n)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    mod = 0.55 + 0.45 * np.sin(phase)
    # Soft filtered airy rush (simple moving-average low-pass via cumsum — instant!)
    w = rng.normal(0, 1.0, n + 40)
    cs = np.cumsum(w)
    air = (cs[40:] - cs[:-40]) / 40.0
    hum = 0.22 * np.sin(phase * 0.5)
    y = (air * 0.85 * mod + hum) * 0.35
    fade = int(0.12 * SR)
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y.astype(np.float32)


def main():
    m = Mix(DUR)
    t_of = lambda key: MARKS[key] / float(FPS)

    # Extract iconic viral sound hits from the reference upload
    room_amb = load_clip_slice(3.96, 4.54)
    squeak = load_clip_slice(4.56, 4.94)
    scream_maya = load_clip_slice(5.65, 6.13)
    scream_brian = load_clip_slice(6.13, 6.64)
    boing = load_clip_slice(6.99, 7.55)
    oiia_phrase = load_clip_slice(7.56, 10.80)  # ~3.24 s viral OIIA OIIA loop!

    # Studio sfx/ punctuation
    whoosh_air = m.load("whoosh_air")
    whoosh_short = m.load("whoosh_short")
    pop_soft_in = m.load("pop_soft_in")
    pop_b = m.load("pop_b")

    # 1. S1 (0.00 - 2.10 s): calm sunlit room + mouse scurrying patter + cute squeak!
    m.put(room_amb, 0.0, gain=-18.0, fade=0.08)
    m.put(synth_mouse_patter(0.95), t_of("mouse_run_start"), gain=-11.5, fade=0.05)
    m.put(squeak, t_of("mouse_squeak"), gain=-2.5, fade=0.015)
    m.put(pop_soft_in, t_of("mouse_squeak") + 0.14, gain=-12.0, fade=0.01)

    # 2. S2 & S3: Maya's cartoon scream + Brian's cartoon scream (dead-on cut frames!)
    m.put(scream_maya, t_of("maya_scream"), gain=-1.8, fade=0.01)
    m.put(scream_brian, t_of("brian_scream"), gain=-1.5, fade=0.01)

    # 3. S4: 0.23 s deliberate silence -> BOING + whoosh rocket launch up to the ceiling fan!
    t_boing = t_of("boing_jump")
    m.put(boing, t_boing, gain=-1.2, fade=0.01)
    m.put(whoosh_air, t_boing + 0.10, gain=-6.5, fade=0.04, length=0.65)

    # 4. S5 + S6 + S7: Iconic OIIA OIIA spinning meme track + accelerating ceiling-fan air whir!
    t_oiia = t_of("fan_grab_oiia")
    # First full OIIA cycle across S5 & into S6
    m.put(oiia_phrase, t_oiia, gain=-2.2, fade=0.02)
    # Second OIIA cycle seamlessly continuing across S6 & start of S7
    t_oiia2 = t_oiia + len(oiia_phrase) / SR - 0.08
    m.put(oiia_phrase, t_oiia2, gain=-2.0, fade=0.04)
    # Final turbo-accelerated OIIA climax for the last ~1.5 s of S7!
    t_oiia3 = t_oiia2 + len(oiia_phrase) / SR - 0.08
    if t_oiia3 < DUR - 0.1:
        turbo = speed_shift(oiia_phrase, 1.14)
        m.put(turbo, t_oiia3, gain=-1.6, fade=0.04, length=max(0.1, DUR - t_oiia3))

    # Crisp fan-blade grab whoosh + continuous accelerating ceiling-fan blade whir underneath!
    m.put(whoosh_short, t_oiia, gain=-5.5, fade=0.01)
    m.put(synth_fan_whir(DUR - t_oiia, 4.5, 9.5), t_oiia, gain=-11.5, fade=0.10)

    # Extra-twist foley punctuation (cheese pop, Nana's mop thud, smug mouse cheese crunches!)
    m.put(pop_b, t_of("cheese_pop"), gain=-9.5, fade=0.015)
    m.put(synth_mop_thud(), t_of("nana_mop_thud"), gain=-7.5, fade=0.01)
    m.put(synth_cheese_crunch(), t_of("cheese_crunch_1"), gain=-6.5, fade=0.01)
    m.put(synth_cheese_crunch(), t_of("cheese_crunch_2"), gain=-6.5, fade=0.01)
    m.put(whoosh_short, t_of("fan_cu_cut"), gain=-6.0, fade=0.01)

    # Gentle warm soft-clip master push so RMS lands right around -15 dBFS (matches the punchy real clip!)
    pk = float(np.max(np.abs(m.mix))) or 1.0
    m.mix = np.tanh((m.mix / pk) * 2.1).astype(np.float32)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-mouse-fan_roblox_audio.wav")
    m.write(out_proj, peak_db=-1.5)
    shutil.copy2(out_proj, out_pub)
    print(f"Copied synced mix to {out_pub}")


if __name__ == "__main__":
    main()
