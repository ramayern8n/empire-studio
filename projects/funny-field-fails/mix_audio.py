"""Sound for the two Roblox parts of funny-field-fails (531 frames, 17.7 s): library sounds (including the kitten
meow already paid for) plus synthesised steps, wood creaks, pops, rolling sand and crickets. No new credits.
Shot starts (frames): a1 0, a2 40, a3 84, a4 114, a5 156, a6 188, a7 212 | b1 264, b2 306, b3 336, b4 378, b5 423, b6 459, b7 477.
usage (from the studio folder): .venv/Scripts/python projects/funny-field-fails/mix_audio.py"""
import sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(531 / 30)
rnd = np.random.default_rng(41)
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
    """bending wood: a ratchet of little stick-slip clicks that changes speed"""
    t = T(sec); rate = np.geomspace(f0, f1, len(t)); ph = np.cumsum(rate * (1 + 0.25 * rnd.standard_normal(len(t)).cumsum() / 400)) / SR
    saw = (ph % 1.0) ** 8
    return norm((band(saw, 180, 1800) + 0.25 * band(saw, 1800, 4200)) * np.minimum(1, t / 0.04) * np.minimum(1, (sec - t) / 0.05))
def thud(sec, f=70, grit=0.6):
    t = T(sec)
    low = np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 2, f * 0.6, len(t))) / SR) * np.exp(-t * 7)
    return norm(low + grit * noise(sec, 120, 3200) * np.exp(-t * 11))
def clack(): return norm(noise(0.09, 700, 4200) * np.exp(-T(0.09) * 55) + 0.5 * sweep(260, 120, 0.09) * np.exp(-T(0.09) * 30))
def pop(f): return norm(sweep(f, f * 2.4, 0.09, 0.003) * np.exp(-T(0.09) * 25))
def clang(f, sec=0.6):
    t = T(sec); return norm(sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (5 + 3 * i)) / (i + 1) for i, k in enumerate((1, 2.76, 5.4, 8.9))) * np.minimum(1, t / 0.002))
def cricket():
    one = norm(np.concatenate([np.concatenate([sweep(4600, 4550, 0.018, 0.004), np.zeros(int(0.014 * SR), np.float32)]) for _ in range(3)]))
    return one
L = m.load

# ---------------- part A: the stick
for n, f in enumerate((2, 9, 16, 23, 29)):
    m.put(thud(0.14, 120, 1.2), F(f), -15 + n)                    # his steps
m.put(thud(0.5, 60, 0.9), F(35), -2); m.put(clack(), F(35), -6)   # planted
m.put(L("whoosh_short"), F(37), -8)                               # he jumps past it
# a2: the twig hooks his jersey, it stretches, and yanks him back
def stretch(sec):
    """pulled cloth: a squeak that climbs and trembles"""
    t = T(sec); f = np.geomspace(240, 900, len(t)) * (1 + 0.05 * np.sin(2 * np.pi * 34 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    return norm((np.sin(p) + 0.45 * np.sin(2.01 * p)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.02) * (0.35 + 0.65 * t / sec))
def boing(f, sec=0.55):
    t = T(sec); fr = f * (1 + 0.45 * np.exp(-t * 4) * np.sin(2 * np.pi * 13 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.exp(-t * 5) * np.minimum(1, t / 0.005))
m.put(clack(), F(44), -4); m.put(noise(0.12, 1500, 6000) * np.exp(-T(0.12) * 30).astype(np.float32), F(44), -12)
m.put(stretch(0.5), F(45), -9); m.put(creak(20, 55, 0.5), F(45), -15)
m.put(boing(170), F(58), -3); m.put(L("whoosh_air"), F(57), -10, length=0.35)
m.put(boing(230, 0.4), F(65), -10); m.put(boing(260, 0.3), F(70), -15)
m.put(L("pop_soft"), F(72), -9)                                   # he looks back at it
# a2/a3: the stick takes root: wood creaks, the ground cracks, the leaves pop one by one
m.put(creak(9, 30, 1.4), F(70), -8)
for f, g in ((86, -9), (92, -8), (102, -6)):
    m.put(clack(), F(f), g)
for n, f in enumerate((87, 91, 95, 99, 103, 106, 109, 112)):
    m.put(pop(380 + n * 90), F(f), -11)
# a4: up it goes
m.put(L("rumble"), F(114), -5, ofs=1.0, length=F(188 - 114), fade=0.2)
m.put(L("rockslide"), F(116), -10, length=1.3, fade=0.1)
m.put(creak(30, 80, 1.4), F(115), -9)
m.put(sweep(130, 520, 1.4, 0.2), F(114), -18)
m.put(L("whoosh_air"), F(130), -10, length=0.9)
# a5: past the floodlights
m.put(sweep(350, 1100, 1.05, 0.15), F(156), -20)
m.put(L("whoosh_air"), F(158), -4, length=1.0)
for f in (161, 168, 175, 182):
    m.put(creak(40, 60, 0.18), F(f), -12)
# a6: silence, a cricket
for t in (F(191), F(199), F(206)):
    m.put(cricket(), t, -21)
# a7: the kitten
m.put(L("pop_soft"), F(224), -10)
m.put(sweep(500, 1300, 0.22, 0.02), F(230), -20)                  # it hops
m.put(thud(0.25, 140, 0.5), F(237), -8)                           # onto his head
m.put(L("gen_kitten_meow"), F(244), -3, length=0.6, fade=0.06)
m.put(creak(8, 13, 0.3), F(254), -16)

# ---------------- part B: the jump and the ball
B = lambda frame: (frame + 6) / 30   # part B starts 6 frames later than when these were written
m.put(L("transition"), B(258), -14, length=0.4)
m.put(L("crowd_cheer"), B(260), -13, length=1.2, fade=0.2)
for k, f in enumerate((260, 265, 270)):
    m.put(thud(0.14, 120, 1.2), B(f), -13 + k)
m.put(L("whoosh_short"), B(274), -5)
m.put(sweep(320, 820, 0.3, 0.02), B(274), -19)                    # wheee
m.put(thud(0.55, 62, 1.3), B(292), -1)                            # into the sand
# b2: he trips and rolls
m.put(L("pop_b"), B(301), -9)
at, gap = B(304), 0.26
while at < B(330):
    m.put(swoosh(gap * 0.95, 180, 1500), at, -9); m.put(thud(0.16, 90, 1.4), at, -13)
    at += gap; gap = max(0.13, gap * 0.85)
# the rolling bed grows until the crash
m.loop(noise(2.0, 45, 420), B(312), B(459), m.ramp([(B(312), -30), (B(330), -15), (B(372), -10), (B(430), -7), (B(452), -5), (B(459), -40)]))
at, gap = B(330), 0.30
while at < B(452):
    m.put(thud(0.22, 65, 0.8), at, -9)                            # each turn of the ball
    at += gap; gap = max(0.14, gap * 0.93)
# b3: things stick to it
for f, fr in ((333, 260), (341, 330), (350, 400), (358, 300), (366, 450)):
    m.put(pop(fr), B(f), -7); m.put(clack(), B(f) + 0.04, -11)
# b4: it swallows the friends and the goal
m.put(L("crowd_panic"), B(372), -10, length=1.6, fade=0.2)
for f, fr in ((377, 300), (390, 380), (402, 470)):
    m.put(pop(fr), B(f), -4); m.put(sweep(700, 1500, 0.2, 0.02), B(f), -18)
m.put(clang(230), B(408), -10); m.put(L("glass_rattle"), B(408), -14, length=0.6, fade=0.1)
# b5: the tree, dead ahead
r = L("riser"); m.put(r, B(417), -9, ofs=max(0.0, len(r) / SR - 1.15), length=1.15)
# b6: crash
m.put(L("explosion"), B(459), -3, length=0.9, fade=0.15)
m.put(thud(0.8, 48, 1.0), B(459), 0)
m.put(clang(180, 0.8), B(460), -12)
m.put(L("rockslide"), B(461), -12, length=0.4, fade=0.1)
# b7: quiet... something falls... meow
for i in range(5):
    m.put(clack(), B(472) + i * 0.09 + rnd.uniform(0, 0.03), -18 - i * 2)   # sand settling
m.put(sweep(1700, 600, 0.3, 0.03), B(481), -16)
m.put(thud(0.3, 130, 0.5), B(490), -7)
m.put(L("pop_soft"), B(490), -11)
m.put(L("gen_shock_sting"), B(510), -9, length=0.6, fade=0.08)
m.put(L("gen_kitten_meow"), B(513), -1, length=12 / 30, fade=0.05)

m.write("projects/funny-field-fails/roblox_audio.wav")
