"""Sound for the Roblox part of the "ooooo" remix (13.4 s). Brian's voice is the real clip's own "ooooo", looped and
bent in pitch; the rest is library sounds plus synthesised ones. Shot starts (s): s1 0.0, s2 2.0, s3 3.5, s4 5.0,
s5 7.5, s6 9.0, s7 10.8.
usage (from the studio folder): .venv/Scripts/python projects/funny-ooo-abduction/mix_audio.py"""
import shutil, subprocess, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

CLIP = r"C:\Users\Administrador\Downloads\ssstik.io_1797089945408.mp4"
m = Mix(13.4)
rnd = np.random.default_rng(31)

def T(sec): return np.arange(int(sec * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))
def swoosh(sec, lo=300, hi=2500): return norm(noise(sec, lo, hi) * np.sin(np.pi * T(sec) / sec) ** 2)
def thud():
    t = T(0.6); p = 2 * np.pi * np.cumsum(np.geomspace(130, 38, len(t))) / SR
    return norm(np.sin(p) * np.exp(-t * 7) + 0.55 * noise(0.6, 200, 3000) * np.exp(-t * 18))
def step(): return norm(noise(0.09, 800, 5000) * np.exp(-T(0.09) * 45) + 0.6 * np.sin(2 * np.pi * 110 * T(0.09)) * np.exp(-T(0.09) * 40))
def blip(f0, f1, sec=0.14):
    t = T(sec); p = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR
    return norm(np.sin(p) * np.minimum(1, t / 0.006) * np.exp(-t * 22))
def hum(sec, f, wob=5.5):
    """the saucer: two beating tones with a slow warble"""
    t = T(sec); w = 1 + 0.035 * np.sin(2 * np.pi * wob * t)
    p = 2 * np.pi * np.cumsum(f * w) / SR
    return norm((np.sin(p) + 0.6 * np.sin(1.503 * p) + 0.35 * np.sin(4.01 * p)) * np.minimum(1, t / 0.15) * np.minimum(1, (sec - t) / 0.12))

# ---- the voice: a steady stretch of the clip's own "ooooo", made endless, then read at a varying speed
raw = subprocess.run([m.ff, "-v", "error", "-ss", "5.15", "-t", "1.95", "-i", CLIP, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
seg = norm(band(np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0, 110, 6000))
X = int(0.25 * SR)
loop = seg.copy()
while len(loop) < SR * 30:
    k = np.linspace(0, np.pi / 2, X)
    loop = np.concatenate([loop[:-X], loop[-X:] * np.cos(k) + seg[:X] * np.sin(k), seg[X:]])

def voice(dur, pts, start=0.3, attack=0.05, release=0.08):
    """pts: [(t, pitch ratio)] inside the sound"""
    t = T(dur); ts, rs = zip(*pts)
    pos = start * SR + np.cumsum(np.interp(t, ts, rs))
    y = np.interp(pos, np.arange(len(loop)), loop)
    return (y * np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release)).astype(np.float32)

def echo(x, delay=0.11, k=0.45, n=4):
    d = int(delay * SR); out = np.zeros(len(x) + d * n, np.float32)
    for i in range(n + 1): out[i * d:i * d + len(x)] += x * k ** i
    return out

# ---- the mall: air, a little crowd murmur; it dies when the roof goes
air = noise(13.4, 120, 700)
m.loop(air, 0.0, 9.0, m.ramp([(0, -33), (5.6, -33), (5.9, -44), (7.5, -36), (9.0, -38)]))
for t0 in (0.12, 0.45, 0.8, 1.14, 1.48):                    # the woman walking past
    m.put(step(), t0, -19)
m.put(m.load("pop_soft"), 0.04, -9)                         # the microphone goes up
m.put(blip(520, 390), 0.12, -14); m.put(blip(440, 610), 0.34, -14); m.put(blip(600, 500), 0.55, -14); m.put(blip(480, 700), 0.76, -14)
m.put(m.load("pop_b"), 1.55, -10)                           # thinking

# s2: "ooooo"
m.put(m.load("whoosh_short"), 2.05, -10)
m.put(voice(3.95, [(0, 1.0), (1.5, 1.0), (3.0, 1.1), (3.6, 1.16), (3.95, 0.72)], release=0.25), 2.1, -3)
for t0 in np.arange(2.25, 5.4, 0.233):                      # the sound rings
    m.put(blip(1500, 1900, 0.09), float(t0), -27)

# s3: the beam
m.put(m.load("riser"), 3.3, -12, ofs=0.0, length=1.2, fade=0.2)
m.put(hum(2.2, 150), 3.66, -13)
m.put(swoosh(1.2, 200, 1800), 3.95, -11)

# s4: out of breath, the fall, the gasp, louder
m.put(swoosh(0.4, 400, 3500)[::-1].copy(), 5.78, -8)
m.put(thud(), 6.05, -1)
gasp = norm(noise(0.32, 900, 5200) * np.linspace(0, 1, int(0.32 * SR)) ** 2)
m.put(gasp, 6.2, -12)
m.put(voice(2.6, [(0, 1.18), (0.3, 1.36), (2.6, 1.55)], attack=0.03, release=0.2), 6.52, 0)
m.put(hum(1.4, 205, 7), 6.55, -11)
m.put(m.load("whoosh_air"), 6.55, -5)

# s5: through the ceiling
m.put(m.load("explosion"), 7.71, -4, length=1.3, fade=0.2)
m.put(m.load("glass_rattle"), 7.78, -10)
m.put(m.load("rockslide"), 7.95, -14, length=1.1, fade=0.3)

# s6: the saucer over the roof, the voice going away up the beam
m.put(m.load("transition"), 8.93, -9)
m.put(hum(1.85, 92, 4), 9.0, -7)
m.put(echo(voice(1.45, [(0, 1.5), (1.45, 1.72)], release=0.2)), 9.05, -9)
m.put(m.load("whoosh_air"), 10.2, -9)
m.put(m.load("click"), 10.62, -4)                           # hatch

# s7: the aliens sing with him; everything stops at once; two looks; silence
END = 0.55
m.put(voice(END, [(0, 1.0)], attack=0.02, release=0.03), 10.8, -6)
for r, g in ((1.5, -9), (1.89, -10), (2.25, -12)):
    m.put(voice(END, [(0, r)], start=0.7 * r, attack=0.02, release=0.03), 10.8, g)
m.put(blip(700, 380), 11.62, -13)
m.put(blip(420, 760), 12.0, -13)
m.put(blip(230, 150, 0.3), 12.47, -8)                       # the penny drops
m.put(hum(1.0, 62, 2), 12.4, -27)

out = "projects/funny-ooo-abduction/roblox_audio.wav"
m.write(out)
shutil.copy(out, "public/ooo_roblox_audio.wav")
