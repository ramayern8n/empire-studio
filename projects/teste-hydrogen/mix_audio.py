"""Sound mix for teste-hydrogen Roblox part (13.50 s, 48 kHz stereo).
Uses ONLY existing sfx/ files, numpy synthesis, and a short bray excerpt from the source clip (zero paid APIs).
Shot timeline: s1 0.00, s2 2.00, s3 4.00, s4a 5.80 (kick), s4b 6.60 (gate break f24), s5 8.00, s6 10.00 (chomp 10.73), s7 11.50-13.50 s.
usage (from studio root): .venv/Scripts/python projects/teste-hydrogen/mix_audio.py"""
import os
import subprocess
import wave
import imageio_ffmpeg
import numpy as np

SR = 48000
DUR = 13.50
N = int(DUR * SR)
FF = imageio_ffmpeg.get_ffmpeg_exe()
CLIP = r"C:\Users\Administrador\.gemini\antigravity\brain\09e24855-b154-4725-8dce-7ad0eb082862\.user_uploaded\media_1797278739882_69797e51.mp4"


def load(rel):
    raw = subprocess.run(
        [FF, "-v", "error", "-i", rel, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def db(x):
    return 10.0 ** (x / 20.0)


def bp_filter(x, f_lo, f_hi):
    """Band-pass via numpy FFT mask (no scipy in venv)."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(x)
    mask = ((freqs >= f_lo) & (freqs <= f_hi)).astype(np.float32)
    return np.fft.irfft(spec * mask, n=n).astype(np.float32)


mix = np.zeros(N, np.float32)


def put(x, t, gain=0.0, fade=0.02, ofs=0.0, length=None):
    a = int(ofs * SR)
    seg = x[a : a + int(length * SR)] if length else x[a:]
    if len(seg) < 4:
        return
    seg = seg.copy() * db(gain)
    f = max(1, min(int(fade * SR), len(seg) // 2))
    seg[:f] *= np.linspace(0, 1, f, dtype=np.float32)
    seg[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    i = int(t * SR)
    j = min(N, i + len(seg))
    if 0 <= i < N:
        mix[i:j] += seg[: j - i]


def synth_bray(duration=1.1, pitch_scale=1.0):
    """Synthesised comedic two-part donkey HEE-HAW with nasal harmonics + breath rasp."""
    n = int(duration * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(42)
    # "HEE" (0..0.42s high rising) + "HAW" (0.45..1.1s loud falling bray)
    f0 = np.where(
        t < 0.42,
        (360 + 220 * np.sin(np.pi * np.clip(t / 0.42, 0, 1))) * pitch_scale,
        (480 - 240 * np.clip((t - 0.42) / (duration - 0.42), 0, 1) ** 0.7) * pitch_scale,
    )
    f0 += 14 * np.sin(2 * np.pi * 19 * t)  # rough donkey vibrato
    ph = 2 * np.pi * np.cumsum(f0) / SR
    voice = 0.55 * np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.32 * np.sin(3 * ph) + 0.18 * np.sin(5 * ph)
    voice = np.tanh(voice * 1.4)  # nasal brassy edge
    rasp = bp_filter(rng.standard_normal(n).astype(np.float32), 450, 2200) * 0.28
    env1 = np.exp(-((t - 0.22) / 0.14) ** 2) * 0.75
    env2 = np.exp(-((t - 0.72) / 0.28) ** 2) * 1.0
    env = np.clip(env1 + env2, 0, 1)
    return ((voice + rasp) * env).astype(np.float32)


def synth_hoof(seed=1):
    """Sharp clack + low thud of a donkey hoof on barn concrete."""
    n = int(0.11 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    thud = np.sin(2 * np.pi * (120 * np.exp(-t * 28)) * t) * np.exp(-t * 36)
    clack = bp_filter(rng.standard_normal(n).astype(np.float32), 900, 3400) * np.exp(-t * 55) * 1.4
    return (thud * 0.7 + clack * 0.85).astype(np.float32)


def synth_footstep(seed=10):
    """Soft sneaker tap on barn floor."""
    n = int(0.08 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    tap = np.sin(2 * np.pi * 165 * np.exp(-t * 22) * t) * np.exp(-t * 45)
    scuff = bp_filter(rng.standard_normal(n).astype(np.float32), 600, 2400) * np.exp(-t * 60) * 0.5
    return (tap * 0.55 + scuff).astype(np.float32)


def synth_crunch(seed=77):
    """Crisp carrot chomp/chew crunch."""
    n = int(0.22 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n).astype(np.float32)
    hi = bp_filter(noise, 1100, 4800)
    lo = bp_filter(noise, 220, 700)
    burst = (np.exp(-((t - 0.04) / 0.025) ** 2) + 0.8 * np.exp(-((t - 0.11) / 0.03) ** 2))
    return ((hi * 1.3 + lo * 0.7) * burst).astype(np.float32)


def synth_snort():
    """Happy satisfied donkey snort/chuckle at end."""
    n = int(0.38 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(99)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)
    noise = bp_filter(rng.standard_normal(n).astype(np.float32), 300, 1600)
    grunt = np.sin(2 * np.pi * 115 * t) * 0.4
    env = np.sin(np.pi * t / 0.38) ** 1.2
    return ((noise * 0.8 + grunt) * flutter * env).astype(np.float32)


# Load studio sfx & clip audio
giggle = load("sfx/gen_child_giggle.wav")
inhale = load("sfx/gen_giant_inhale.wav")
sting = load("sfx/gen_shock_sting.wav")
scream = load("sfx/voz/brian_mmm-aaah-hot.wav")
whoosh_air = load("sfx/whoosh_air.wav")
whoosh_q = load("sfx/whoosh_quick.wav")
riser_b = load("sfx/riser_burst.wav")
riser = load("sfx/riser.wav")
boom = load("sfx/explosion.wav")
rocks = load("sfx/rockslide.wav")
panic = load("sfx/crowd_panic.wav")
pop_b = load("sfx/pop_b.wav")
pop_c = load("sfx/pop_c.wav")
pop_s = load("sfx/pop_soft.wav")

# Extract the donkey's bray segment from the real clip (1.22..2.65 s = peak bray)
clip_audio = load(CLIP)
clip_bray = clip_audio[int(1.22 * SR) : int(2.65 * SR)]

# S1 (0.00-2.00 s): Pointing excitedly + smiling at camera
put(pop_b, 0.06, -9)
put(giggle, 0.45, -7, length=0.95, fade=0.1)
put(pop_s, 1.55, -10)

# S2 (2.00-4.00 s): Camera pulls back wide, Mini Brian walks toward stall, donkey leans out
put(whoosh_air, 2.00, -7, length=0.75, fade=0.12)
for k, wt in enumerate([2.25, 2.60, 2.95, 3.30]):
    put(synth_footstep(10 + k), wt, -11)
put(pop_s, 3.15, -9)

# S3 (4.00-5.80 s): Donkey inhales (4.02) -> HEE-HAW bray (4.48, f=15) -> Brian terror & bolt (4.55)
put(inhale, 4.02, -4, length=0.45, fade=0.06)
put(clip_bray, 4.46, -5, length=1.25, fade=0.08)
put(synth_bray(1.15, 1.0), 4.48, -3)
put(sting, 4.53, -5, length=0.75, fade=0.15)
put(whoosh_q, 4.82, -4)
for k, rt in enumerate([4.95, 5.18, 5.40, 5.62]):
    put(synth_footstep(20 + k), rt, -9)

# S4 (5.80-8.00 s): Brian runs screaming; 6.20-6.58 riser into 6.60 GATE SMASH (f24); gallop begins
put(scream, 5.82, -5, ofs=1.18, length=0.72, fade=0.08)
for k, rt in enumerate([5.84, 6.04, 6.24]):
    put(synth_footstep(30 + k), rt, -10)
put(riser_b, 5.88, -6, ofs=1.1, length=0.72, fade=0.02)
# Impact at 6.60 s
put(boom, 6.60, -1, length=1.35, fade=0.12)
put(rocks, 6.64, -3, length=1.35, fade=0.15)
put(panic, 6.68, -11, length=1.1, fade=0.2)
# Donkey hooves start galloping out (6.95-7.95 s)
for k, ht in enumerate([6.95, 7.09, 7.25, 7.38, 7.56, 7.70, 7.86, 7.98]):
    put(synth_hoof(40 + k), ht, -5)

# S5 (8.00-10.00 s): Fast tracking chase — hooves + footsteps + excited bray + riser to catch
for k, ht in enumerate([8.12, 8.24, 8.40, 8.52, 8.68, 8.80, 8.96, 9.08, 9.24, 9.36, 9.52, 9.64, 9.80, 9.92]):
    put(synth_hoof(60 + k), ht, -4 + min(2.5, k * 0.2))
for k, rt in enumerate([8.05, 8.25, 8.45, 8.65, 8.85, 9.05, 9.25, 9.45, 9.65, 9.85]):
    put(synth_footstep(80 + k), rt, -10)
put(synth_bray(0.95, 1.08), 8.22, -4)
put(riser, 9.10, -7, ofs=0.8, length=0.9, fade=0.05)

# S6 (10.00-11.50 s): Skid & CHOMP carrot at f=22 (10.73 s)
for k, ht in enumerate([10.06, 10.20, 10.36]):
    put(synth_hoof(100 + k), ht, -5)
put(whoosh_q, 10.42, -4)
put(synth_crunch(77), 10.72, 1.0)
put(pop_c, 10.73, -2)
put(sting, 10.78, -5, length=0.7, fade=0.15)

# S7 (11.50-13.50 s): Held close-up reaction — brief comedic beat, happy crunch-crunch + donkey snort
put(synth_crunch(88), 11.78, -4)
put(synth_crunch(89), 12.30, -4)
put(synth_snort(), 12.88, -5)

# Soft-limit loud transients and master to -1.5 dBFS peak so active RMS matches the real clip
peak = max(1e-6, float(np.abs(mix).max()))
mix = np.tanh((mix / peak) * 1.65)
mix *= db(-1.5) / max(1e-6, float(np.abs(mix).max()))

out_proj = os.path.join("projects", "teste-hydrogen", "roblox_audio.wav")
out_pub = os.path.join("public", "hydrogen_roblox_audio.wav")
os.makedirs("public", exist_ok=True)
st = np.stack([mix, mix], 1)
pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()
for p in (out_proj, out_pub):
    w = wave.open(p, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm)
    w.close()

rms = float(np.sqrt((mix[np.abs(mix) > 1e-4] ** 2).mean()))
print(f"wrote {out_proj} & {out_pub}: {DUR} s, peak -1.5 dBFS, active RMS {20 * np.log10(rms):.1f} dB")
