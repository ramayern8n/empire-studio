"""Sound for the two Roblox parts of funny-backyard-fails (537 frames, 17.9 s): library sounds plus synthesised
rubber, twang, thuds, birds and rotor. No voice (no ElevenLabs credits spent).
Shot starts (frames): a1 0, a2 42, a3 78, a4 132, a5 168, a6 198 | b1 246, wind 276, b2 321, b3 351, b4 393, b5 441, b6 477.
usage (from the studio folder): .venv/Scripts/python projects/funny-backyard-fails/mix_audio.py"""
import sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(537 / 30)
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
def wind(sec):
    """blowing air: a low body that surges, plus a thin whistle that comes and goes"""
    t = T(sec)
    body = noise(sec, 140, 900) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * t + 1.0) * np.sin(2 * np.pi * 0.37 * t))
    whistle = noise(sec, 900, 1300) * np.clip(np.sin(2 * np.pi * 0.55 * t + 0.4), 0, 1) ** 2
    high = noise(sec, 2200, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.7 * t))
    return norm(body + 0.45 * whistle + 0.18 * high).astype(np.float32)
m.loop(wind(F(510 - 258)), F(258), F(510), m.ramp([(F(258), -40), (F(276), -17), (F(292), -8), (F(321), -5), (F(441), -6), (F(477), -11), (F(492), -24), (F(510), -50)]))

m.put(L("transition"), F(246), -16, length=0.4)
for t in (8.35, 8.75):
    m.put(chirp(), t, -24)
m.put(creak(16, 9, 0.6), F(252), -18)
# b1w: the gust, the hammock swings wider each time, the towel flaps past
m.put(L("whoosh_air"), F(272), -9)
for i, f in enumerate((278, 287, 297, 309)):
    m.put(creak(10 + i * 3, 22 + i * 7, 0.42), F(f), -17 + i * 2.5)
for i in range(11):
    m.put(swoosh(0.09, 500, 3200), F(284) + i * 0.1 + rnd.uniform(0, 0.02), -15 + 4 * np.sin(np.pi * i / 10))
m.put(clack(), F(304), -14)
# b2: over it goes
m.put(creak(30, 70, 0.3), F(322), -10)
m.put(L("whoosh_quick"), F(326), -4)
m.put(L("whoosh_short"), F(336), -7)
m.put(L("pop_b"), F(329), -10)
# b3: faster and faster
at, gap = F(351), 0.30
while at < F(393):
    m.put(swoosh(gap * 0.95, 350, 2600), at, -9)
    at += gap; gap = max(0.075, gap * 0.82)
m.put(creak(40, 160, 1.3), F(353), -16)
m.put(sweep(260, 900, 1.35, 0.2), F(352), -22)
# b4: helicopter, the patio goes flying
m.put(rotor(1.75, 9, 22), F(393), -3)
m.put(L("whoosh_air"), F(401), -6, length=0.8)
for f, g in ((404, -8), (411, -10), (422, -11)):
    m.put(thud(0.3, 130, 1.0), F(f), g); m.put(clack(), F(f) + 0.05, g)
m.put(sweep(300, 1400, 1.2, 0.1), F(403), -19)
# b5: over the roofs
m.put(rotor(1.2, 20, 18), F(441), -10)
m.put(sweep(900, 700, 1.1, 0.2), F(442), -24)
# b6: the wind drops... hangs... he sees it
for i, t in enumerate((0.0, 0.11, 0.25, 0.43)):
    m.put(swoosh(0.12, 300, 1800), F(477) + t, -13 - i * 3)
m.put(creak(20, 7, 0.55), F(491), -14)
m.put(L("click"), F(495), -15)
m.put(creak(8, 12, 0.35), F(507), -20)
m.put(L("gen_shock_sting"), F(513), -5, length=0.8, fade=0.08)

m.write("projects/funny-backyard-fails/roblox_audio.wav")
