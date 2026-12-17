"""paper_burger — frame-accurate stereo SFX mix for the 3D part (300 frames = 10.00 s @ 48 kHz). CPU/NumPy only, 0 ElevenLabs credits.
Run with the studio venv:  empire-studio/.venv/Scripts/python build_audio_mix.py
Output: audio/paper_burger_3d_audio.wav  (the real clip keeps its own sound; assemble_short.py joins them)
Silence beats are deliberate: frames 64-82 (card reveal) and 140-147 (before the peel).
"""
import math
import subprocess
from pathlib import Path
import numpy as np

SFX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJ = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\paper_burger")
OUT = PROJ / "audio" / "paper_burger_3d_audio.wav"
OUT.parent.mkdir(exist_ok=True)
SR = 48000
FPS = 30.0
DUR = 300 / FPS
N = int(DUR * SR)
rng = np.random.default_rng(2026)


def fr(f):  # 0-based frame index -> seconds
    return f / FPS


def load_wav(name):
    p = SFX / name
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def lowpass(x, k):
    return np.convolve(x, np.ones(k, dtype=np.float32) / k, mode="same")


def highpass(x, k):
    return x - lowpass(x, k)


def env(n, attack=0.002, decay=8.0):
    t = np.arange(n, dtype=np.float32) / SR
    a = np.minimum(1.0, t / max(1e-4, attack))
    return a * np.exp(-t * decay)


def crunch(dur=0.28, grit=1.0):
    """Dry papery crunch: filtered noise with random crackle clicks."""
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    body = highpass(noise, 24) * env(n, 0.001, 9.0)
    clicks = np.zeros(n, dtype=np.float32)
    for _ in range(int(14 * grit)):
        p = int(rng.uniform(0, 0.8) * n)
        w = int(rng.uniform(0.0006, 0.002) * SR)
        clicks[p:p + w] += rng.uniform(-1, 1) * rng.standard_normal(min(w, n - p)).astype(np.float32)
    thump = np.sin(2 * np.pi * 120 * np.arange(n) / SR).astype(np.float32) * env(n, 0.002, 30.0) * 0.5
    return (body * 0.9 + clicks * 0.8 + thump) * 0.8


def chew(dur=0.13):
    n = int(dur * SR)
    noise = lowpass(rng.standard_normal(n).astype(np.float32), 18)
    return noise * env(n, 0.003, 24.0) * 0.9


def step(dur=0.09):
    n = int(dur * SR)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * 95 * t) * env(n, 0.001, 38.0)
    tick = lowpass(rng.standard_normal(n).astype(np.float32), 6) * env(n, 0.0008, 70.0)
    return (thud * 0.7 + tick * 0.5).astype(np.float32)


def tone(freq, dur, vol=0.3, glide=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + (glide - 1) * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.sin(np.pi * t / dur) ** 0.6 * vol).astype(np.float32)


def peel(dur=0.32):
    """Sticker / tape peel: rising-pitch ripping noise with a ticking texture."""
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    t = np.arange(n) / SR
    rip = highpass(noise, 10) * (0.35 + 0.65 * (t / dur)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * t)))
    return rip * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.04) * 0.55


def pop(dur=0.20):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 90 + 520 * np.exp(-t * 38)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * env(n, 0.0005, 22.0) * 0.95).astype(np.float32)


def thud(dur=0.75, low=48.0, vol=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = low + 70 * np.exp(-t * 16)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env(n, 0.001, 5.0)
    slap = lowpass(rng.standard_normal(n).astype(np.float32), 30) * env(n, 0.001, 26.0) * 0.7
    squish = highpass(rng.standard_normal(n).astype(np.float32), 40) * env(n, 0.004, 14.0) * 0.18
    return ((body * 0.95 + slap + squish) * vol).astype(np.float32)


def rumble(dur=0.55, vol=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    base = lowpass(rng.standard_normal(n).astype(np.float32), 400)
    pulse = 0.6 + 0.4 * np.sin(2 * np.pi * 7.5 * t)
    return (base * pulse * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.12) * vol * 6.0).astype(np.float32)


def pat(dur=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    hollow = np.sin(2 * np.pi * 150 * t) * env(n, 0.001, 20.0)
    skin = lowpass(rng.standard_normal(n).astype(np.float32), 12) * env(n, 0.001, 40.0)
    return (hollow * 0.7 + skin * 0.6).astype(np.float32)


def squeak(dur=0.22):
    return tone(620, dur, 0.18, glide=1.6) + tone(940, dur, 0.08, glide=1.5)


L = np.zeros(N, dtype=np.float32)
R = np.zeros(N, dtype=np.float32)


def put(sig, t, vol=1.0, pan=0.0):
    """Place a mono signal at time t (s) with equal-power pan (-1 left .. +1 right)."""
    i0 = int(t * SR)
    if i0 >= N:
        return
    i1 = min(N, i0 + len(sig))
    seg = sig[: i1 - i0] * vol
    ang = (pan + 1) * math.pi / 4
    L[i0:i1] += seg * math.cos(ang)
    R[i0:i1] += seg * math.sin(ang)


# --- ambience: soft street bed (kept low so the hits read)
amb = lowpass(rng.standard_normal(N).astype(np.float32), 220) * 0.9 + lowpass(rng.standard_normal(N).astype(np.float32), 40) * 0.5
t_all = np.arange(N) / SR
amb *= 0.012 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t_all))
L += amb
R += np.roll(amb, 480)

# --- S1: the bite (frame 21) and chewing
put(crunch(0.34, 1.2), fr(21), 0.95)
put(chew(), fr(27), 0.55)
put(chew(), fr(32), 0.45)
# --- S2 chewing (frames 40-63)
for f in (42, 47, 52, 57):
    put(chew(0.14), fr(f), 0.5, pan=0.05)
# --- S3 (64-82): near silence on purpose (card reveal)
# --- S4: eyes slide, tiny "idea" tone at the smirk (frame 98)
put(tone(523.25, 0.32, 0.20, 1.0), fr(97), 1.0)
put(tone(659.25, 0.40, 0.20, 1.0), fr(100), 1.0)
# --- S5: poster whoosh (frame 106)
try:
    w = load_wav("whoosh_quick.wav")
    put(w[: int(0.7 * SR)], fr(104), 0.75)
except Exception as e:
    print("whoosh fallback", e)
    put(highpass(rng.standard_normal(int(0.4 * SR)).astype(np.float32), 8) * env(int(0.4 * SR), 0.1, 6.0), fr(104), 0.6)
# --- S6: footsteps while he walks (frames 124-148)
for k, f in enumerate(range(126, 149, 5)):
    put(step(), fr(f), 0.55, pan=-0.2 + 0.1 * k)
# --- S7: peel (frames 149-157) then the pop (158). Frames 140-147 stay quiet.
put(peel(0.30), fr(149), 0.8, pan=0.3)
put(pop(), fr(158), 0.9, pan=0.2)
# --- S8: grave whoosh + rolling rumble + landings
try:
    w2 = load_wav("whoosh_air.wav")
    put(w2[: int(0.9 * SR)], fr(159), 0.8)
except Exception:
    pass
put(rumble(0.62, 0.55), fr(163), 0.8, pan=0.1)
put(thud(0.85, 46, 1.0), fr(179), 1.0, pan=0.05)
put(crunch(0.2, 0.5), fr(179), 0.35)
try:
    b = load_wav("gen_balloon_bounce.wav")
    put(b[: int(0.6 * SR)], fr(185), 0.28)
except Exception:
    pass
put(thud(0.6, 52, 0.75), fr(191), 0.9)
put(thud(0.4, 60, 0.35), fr(196), 0.8)
# --- S9: two pats on the bun (frames 207 and 214)
put(pat(), fr(207), 0.7, pan=-0.1)
put(pat(), fr(214), 0.65, pan=-0.1)
# --- S10: the bun nudges him (frame 263): squish + squeak; the rest stays quiet
put(thud(0.5, 55, 0.55), fr(263), 0.9)
put(squeak(), fr(264), 0.7)
put(squeak(0.18), fr(268), 0.4)

# gentle tail fade so the held smirk ends clean
fade = int(0.35 * SR)
L[-fade:] *= np.linspace(1, 0.35, fade, dtype=np.float32)
R[-fade:] *= np.linspace(1, 0.35, fade, dtype=np.float32)

peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
scale = 0.89 / peak
pcm = np.stack([L * scale, R * scale], axis=1)
pcm = np.clip(pcm * 32767.0, -32767, 32767).astype(np.int16)
raw = OUT.with_suffix(".raw")
raw.write_bytes(pcm.tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", str(raw), str(OUT)], check=True)
raw.unlink(missing_ok=True)
print("wrote", OUT, f"{DUR:.2f}s")
