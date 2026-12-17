"""Sound for the two Roblox parts of funny-backyard-fails (522 frames, 17.4 s): library sounds plus synthesised
rubber, twang, thuds, birds and rotor. No voice (no ElevenLabs credits spent).
Shot starts (frames): a1 0, a2 42, a3 78, a4 132, a5 168, a6 198 | b1 246, b2 288, b3 318, b4 366, b5 414, b6 456.
usage (from the studio folder): .venv/Scripts/python projects/funny-backyard-fails/mix_audio.py"""
import sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(522 / 30)
rnd = np.random.default_rng(73)
F = lambda frame: frame / 30
def T(sec): return np.arange(int(sec * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))
def sweep(f0, f1, sec, fade=0.01):
    t = T(sec); p = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR
    return norm(np.sin(p) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / fade))
def swoosh(sec, lo=300, hi=2500): return norm(noise(sec, lo, hi) * np.sin(np.pi * T(sec) / sec) ** 2)
def creak(f0, f1, sec):
    """stretched rubber / rope: a ratchet of little stick-slip clicks that speeds up and rises"""
    t = T(sec); rate = np.geomspace(f0, f1, len(t)); ph = np.cumsum(rate * (1 + 0.25 * rnd.standard_normal(len(t)).cumsum() / 400)) / SR
    saw = (ph % 1.0) ** 8
    return norm((band(saw, 300, 2600) + 0.3 * band(saw, 2600, 5200)) * np.minimum(1, t / 0.05) * np.minimum(1, (sec - t) / 0.05) * np.linspace(0.45, 1, len(t)))
def twang(f, sec):
    """a plucked band whose pitch wobbles as it dies"""
    t = T(sec); fr = f * (1 + 0.28 * np.exp(-t * 5) * np.sin(2 * np.pi * 13 * t) + 0.5 * np.exp(-t * 18))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm(sum(np.sin(k * p) / k ** 1.3 * np.exp(-t * (3 + k)) for k in range(1, 8)) * np.minimum(1, t / 0.003))
def thud(sec, f=70, grit=0.6):
    t = T(sec)
    low = np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 2, f * 0.6, len(t))) / SR) * np.exp(-t * 7)
    return norm(low + grit * noise(sec, 120, 3200) * np.exp(-t * 11))
def clack(): return norm(noise(0.09, 700, 4200) * np.exp(-T(0.09) * 55) + 0.5 * sweep(260, 120, 0.09) * np.exp(-T(0.09) * 30))
def chirp():
    a = sweep(3200, 4600, 0.07); b = sweep(4400, 3000, 0.09)
    return norm(np.concatenate([a, np.zeros(int(0.03 * SR), np.float32), b]))
def rotor(sec, r0, r1):
    t = T(sec); ph = 2 * np.pi * np.cumsum(np.linspace(r0, r1, len(t))) / SR
    return norm(noise(sec, 90, 900) * (0.5 + 0.5 * np.sin(ph)) ** 3 * np.minimum(1, t / 0.2) * np.minimum(1, (sec - t) / 0.1))
L = m.load

# ---------------- part A: the band
for k, t in enumerate((0.15, 0.55, 2.9, 3.5)):
    m.put(chirp(), t, -27 - k)
m.put(creak(14, 34, 0.75), F(1), -15)                    # he pulls
m.put(creak(30, 90, 0.5), F(27), -9)                     # harder
# a2: the eye gives way
m.put(creak(55, 110, 1.15), F(42), -14)
for f, g in ((45, -9), (53, -7), (58, -5)):
    m.put(clack(), F(f), g)
m.put(L("rockslide"), F(60), -12, length=0.6, fade=0.08)
# a3: up comes the house
m.put(L("rumble"), F(78), -4, ofs=1.0, length=F(132 - 78), fade=0.15)
m.put(L("rockslide"), F(84), -7, length=1.5, fade=0.1)
m.put(creak(60, 190, 1.7), F(80), -12)
r = L("riser"); m.put(r, F(92), -12, ofs=max(0.0, len(r) / SR - 1.35), length=1.35)
for i in range(14):
    m.put(clack(), F(86) + i * 0.11 + rnd.uniform(0, 0.05), -14)
# a4: silence... TWANG... and it flies
m.put(creak(120, 150, 0.3), F(136), -22)
m.put(L("click"), F(147), -10)
m.put(twang(98, 0.9), F(148), 0)
m.put(L("whoosh_air"), F(150), -2, length=0.7)
m.put(sweep(900, 220, 0.6, 0.05), F(153), -18)
# a5: it lands, then the wall comes down round him
m.put(L("explosion"), F(174), -4, length=1.0, fade=0.1)
m.put(thud(0.6, 55), F(174), -2)
m.put(L("glass_rattle"), F(175), -12, length=0.7, fade=0.1)
m.put(L("whoosh_short"), F(183), -8)
m.put(thud(0.7, 75, 1.0), F(190), 0)
for i in range(9):
    m.put(clack(), F(191) + i * 0.06 + rnd.uniform(0, 0.04), -10 - i)
# a6: quiet; a blink, one brick
m.put(L("pop_soft"), F(212), -13)
m.put(L("click"), F(230), -16)
m.put(clack(), F(233), -5)
m.put(chirp(), F(237), -22)

# ---------------- part B: the hammock
m.put(L("transition"), F(246), -16, length=0.4)
for t in (8.35, 8.9, 9.35):
    m.put(chirp(), t, -24)
m.put(creak(16, 9, 0.6), F(252), -18)
m.put(creak(9, 17, 0.6), F(270), -18)
# b2: over it goes
m.put(creak(30, 70, 0.3), F(289), -10)
m.put(L("whoosh_quick"), F(293), -4)
m.put(L("whoosh_short"), F(303), -7)
m.put(L("pop_b"), F(296), -10)
# b3: faster and faster
at, gap = F(318), 0.30
while at < F(366):
    m.put(swoosh(gap * 0.95, 350, 2600), at, -9)
    at += gap; gap = max(0.075, gap * 0.82)
m.put(creak(40, 160, 1.5), F(320), -16)
m.put(sweep(260, 900, 1.55, 0.2), F(319), -22)
# b4: helicopter, the patio goes flying
m.put(rotor(1.75, 9, 22), F(366), -3)
m.put(L("whoosh_air"), F(374), -6, length=0.8)
for f, g in ((377, -8), (384, -10), (395, -11)):
    m.put(thud(0.3, 130, 1.0), F(f), g); m.put(clack(), F(f) + 0.05, g)
m.put(sweep(300, 1400, 1.2, 0.1), F(376), -19)
# b5: over the roofs
m.put(rotor(1.4, 20, 18), F(414), -10)
m.put(noise(1.4, 200, 1400) * np.sin(np.pi * T(1.4) / 1.4).astype(np.float32), F(414), -16)
m.put(sweep(900, 700, 1.3, 0.2), F(415), -24)
# b6: it winds down... hangs... he sees it
for i, t in enumerate((0.0, 0.11, 0.25, 0.43)):
    m.put(swoosh(0.12, 300, 1800), F(456) + t, -13 - i * 3)
m.put(creak(20, 7, 0.55), F(470), -14)
m.put(L("click"), F(476), -15)
m.put(creak(8, 12, 0.35), F(488), -20)
m.put(L("gen_shock_sting"), F(496), -5, length=0.85, fade=0.08)

m.write("projects/funny-backyard-fails/roblox_audio.wav")
