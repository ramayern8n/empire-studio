"""Sound of the Roblox part (14.0 s): library effects plus synthesised gym sounds.
usage (from the studio folder): .venv/Scripts/python projects/funny-basket-push/mix_audio.py"""
import os, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR, db

rng = np.random.default_rng(23)
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.clip((f - lo) / (lo * 0.3 + 1), 0, 1) * np.clip((hi - f) / (hi * 0.3 + 1), 0, 1)
    return np.fft.irfft(X, len(x)).astype(np.float32)
def norm(x): return (x / max(1e-9, np.abs(x).max())).astype(np.float32)
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)

def step(d=0.34):        # a heavy foot on a wooden floor
    t = T(d); body = np.sin(2 * np.pi * (48 * t + 30 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 13)
    wood = band(noise(d), 120, 900) * np.exp(-t * 34)
    return norm(body + 0.45 * norm(wood))
def bounce(d=0.6):       # a basketball on the gym floor: the pop and the hollow ring, then the hall
    t = T(d); f = 92 + 70 * np.exp(-t * 40)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    ring = np.sin(2 * np.pi * 415 * t) * np.exp(-t * 22) * 0.35
    slap = band(noise(d), 500, 3500) * np.exp(-t * 60)
    x = norm(body + ring + 0.5 * norm(slap))
    echo = np.zeros_like(x); k = int(0.085 * SR); echo[k:] = x[:-k] * 0.22
    return norm(x + echo)
def swish(d=0.45):
    t = T(d); return norm(band(noise(d), 2200, 9000) * np.minimum(t / 0.05, 1) * np.exp(-t * 9))
def clank(d=0.8, k=1.0):
    t = T(d); x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for f, a, r in ((322, 1.0, 7), (771, 0.7, 9), (1243, 0.45, 12), (2090, 0.25, 18)))
    return norm(x + 0.8 * norm(band(noise(d), 200, 2500)) * np.exp(-t * 45))
def squeak(d=0.14, f0=2100):
    t = T(d); f = f0 + 600 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return norm((np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 0.6)
def thump(d=0.9):        # the belly: a deep, soft, huge hit
    t = T(d); x = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 18)) / SR) * np.exp(-t * 5.5)
    return norm(x + 0.55 * norm(band(noise(d), 80, 1400)) * np.exp(-t * 22))
def boing(d=0.5):
    t = T(d); f = 150 + 260 * np.minimum(t * 3, 1) + 40 * np.sin(2 * np.pi * 13 * t)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * np.minimum(t / 0.015, 1))

m = Mix(14.0)
# the hall: a low murmur all the way, gone during the slow-motion jump
room = norm(band(noise(4.0), 90, 700))
m.loop(room, 0.0, 14.0, m.ramp([(0, -30), (4.3, -30), (4.8, -44), (5.9, -44), (6.1, -30), (12.0, -32), (14.0, -34)]))
# 1. the shot
for t, f in ((0.12, 2200), (0.34, 1900)): m.put(squeak(f0=f), t, -20)
m.put(m.load("whoosh_quick"), 0.60, -14)
m.put(clank(0.35, 1.7), 1.40, -22)
m.put(swish(), 1.44, -5)
m.put(m.load("crowd_cheer"), 1.55, -14, length=0.9, fade=0.15)
# 2. the charge (shot starts at 2.0): steps closer and louder
for i, f in enumerate((16, 22, 28, 34, 40, 46, 52)): m.put(step(), 2.0 + f / 30, -13 + i * 1.7)
m.put(squeak(0.18, 2400), 2.36, -14)
# 3a. Brian understands (3.8)
for i, t in enumerate((3.90, 4.18, 4.46)): m.put(step(), t, -3 + i * 0.8)
m.put(m.load("gen_shock_sting"), 4.25, -12, length=0.55, fade=0.1)
# 3b. slow motion (4.7): almost silence, a long low rush of air
slow = m.load("whoosh_air"); slow = np.interp(np.arange(int(len(slow) * 1.8)) / 1.8, np.arange(len(slow)), slow).astype(np.float32)
m.put(slow, 4.78, -11, length=1.15, fade=0.2)
# 4. BOOM (5.8 + 5 frames)
m.put(thump(), 5.96, 0)
m.put(m.load("explosion"), 5.96, -9, length=0.9, fade=0.2)
m.put(boing(), 6.14, -9)
m.put(m.load("whoosh_short"), 6.20, -6)
# 5. the bounces (6.8)
for t in (7.13, 7.73, 8.30):
    m.put(bounce(), t, -1)
for t in (6.82, 7.34, 7.96, 8.52): m.put(m.load("whoosh_quick"), t, -13)
m.put(squeak(0.16, 2000), 7.46, -12); m.put(squeak(0.12, 2500), 8.02, -13)
# 6. board, rim, pause, in (8.8)
m.put(clank(1.0), 9.10, -1)
t, gap = 9.22, 0.06
while t < 10.0:
    m.put(clank(0.16, 1.35 + 0.1 * rng.random()), t, -13 - (t - 9.2) * 7); t += gap; gap *= 1.16
m.put(clank(0.3, 1.5), 10.18, -16)
m.put(swish(0.5), 10.30, -3)
m.put(thump(0.5), 10.42, -12)
m.put(m.load("crowd_cheer"), 10.40, -5, length=2.0, fade=0.3)
# 7. he is coming (10.6)
for i, f in enumerate((5, 14)): m.put(step(), 10.6 + f / 30, -10)          # the little jumps
for i, f in enumerate((22, 28, 34, 40)): m.put(step(), 10.6 + f / 30, -8 + i * 1.3)
# 8. held close-up (12.0): each step rattles the rim
for i, f in enumerate((6, 18, 30, 41, 50)):
    m.put(step(0.45), 12.0 + f / 30, -7 + i * 1.7)
    m.put(clank(0.3, 1.45), 12.02 + f / 30, -22 + i * 2.2)
m.put(m.load("riser_fear"), 12.4, -17, length=1.6, fade=0.2)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roblox_audio.wav")
m.write(out)
os.makedirs("public", exist_ok=True)
import shutil; shutil.copy(out, "public/basket_roblox_audio.wav")
