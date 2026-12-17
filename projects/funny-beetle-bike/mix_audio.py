"""Sound for the Roblox part of funny-beetle-bike (390 frames, 13 s): library sounds, synthesised bike, beetle and
garden, and Brian's "AAAH" already made (approved Geno voice, from funny-sushi-cat). No new ElevenLabs credits.
Shot starts (frames): s1 0, s2 48, s3 90, s4 120, s5 180, s6 222, s7 288, s8 330.
usage (from the studio folder): .venv/Scripts/python projects/funny-beetle-bike/mix_audio.py"""
import subprocess, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(390 / 30)
rnd = np.random.default_rng(212)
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
def chirp():
    a = sweep(3200, 4600, 0.07); b = sweep(4400, 3000, 0.09)
    return norm(np.concatenate([a, np.zeros(int(0.03 * SR), np.float32), b]))
def tick(f=1900):
    """one little hard foot on the ground or on a tyre"""
    t = T(0.035); return norm(noise(0.035, 1500, 7000) * np.exp(-t * 160) + 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 120))
def squeak(f0, f1, sec=0.13):
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * 38 * t)); p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.sin(np.pi * t / sec) ** 0.7)
def bell(sec=1.3, f=2150):
    """a bicycle bell: two strikes of a few partials that do not quite agree"""
    def one(s):
        t = T(s); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 3.6), (1.006, 0.8, 3.9), (2.73, 0.55, 6), (4.1, 0.25, 9)))
    x = one(sec); y = one(sec - 0.11); x[-len(y):] += 0.9 * y
    return norm(x)
def motor(sec, f0, f1, puff=17):
    """a toy engine: a buzzy saw that climbs, chopped into put-puts"""
    t = T(sec); fr = np.interp(t, [0, min(0.7, sec * 0.5), sec], [f0, f1, f1 * 0.94]); ph = np.cumsum(fr) / SR
    saw = 2 * (ph % 1) - 1; chop = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(np.full(len(t), puff) + fr * 0.03) / SR))
    return norm(band(saw * chop, 60, 1500) + 0.25 * noise(sec, 200, 1800) * chop) * np.minimum(1, t / 0.05) * np.minimum(1, (sec - t) / 0.08)
def clink():
    t = T(0.5); return norm(np.sin(2 * np.pi * 3300 * t) * np.exp(-t * 14) + 0.6 * np.sin(2 * np.pi * 5100 * t) * np.exp(-t * 20))
def thump(sec=0.35, f=80):
    t = T(sec); return norm(np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 2, f * 0.6, len(t))) / SR) * np.exp(-t * 11) + 0.5 * noise(sec, 120, 2500) * np.exp(-t * 18))
L = m.load
def voice(name, a, b):
    raw = subprocess.run([m.ff, "-v", "error", "-i", f"sfx/{name}.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return norm(np.frombuffer(raw, np.int16).astype(np.float32)[int(a * SR):int(b * SR)])

# ---------------- the garden: a soft breeze and a few birds, gone before the big moment
m.loop(noise(2.0, 150, 700), 0, F(206), m.ramp([(0, -34), (F(120), -34), (F(165), -38), (F(174), -60), (F(206), -60)]))
for t, g in ((0.12, -23), (0.95, -27), (2.45, -25), (3.6, -29)):
    m.put(chirp(), t, g)

# s1: the beetle walks up (feet in a quick patter), a small squeak as it arrives
for i, f in enumerate(range(6, 47, 3)):
    m.put(tick(1600 + 300 * (i % 3)), F(f) + rnd.uniform(0, 0.012), -19 + 4 * i / 14)
m.put(squeak(900, 760, 0.18), F(27), -22)
# s2: it stops; antennae up, eyes up
for f in (49, 52, 56):
    m.put(tick(), F(f), -14)
m.put(L("pop_soft"), F(62), -8)
m.put(squeak(1500, 2500), F(65), -13)
m.put(squeak(2100, 1700, 0.09), F(72), -16)
# s3: he understands
m.put(L("gen_shock_sting"), F(97), -6, length=0.75, fade=0.08)
m.put(L("pop_b"), F(98), -9)
# s4: tic tic tic up the wheel, faster, then nothing
f, gap, k = 122.0, 4.6, 0
while f < 165:
    m.put(tick(1700 + 55 * k), F(f), -11); f += gap; gap = max(2.4, gap * 0.91); k += 1
m.put(L("click"), F(166), -9)
# s5: face to face, the turn, the BELL
m.put(squeak(1100, 1400, 0.11), F(184), -17)
for f in (193, 196, 199):
    m.put(tick(), F(f), -15)
m.put(bell(), F(208), -2)
# s6: rev, wheelie, gone
m.put(bell(0.5), F(225), -13)
m.put(motor(F(14), 55, 120), F(224), -7)
m.put(thump(), F(231), -1)
m.put(L("whoosh_air"), F(231), -3, length=0.8)
m.put(motor(F(390 - 234), 95, 175), F(234), -12)
wind = noise(3.0, 180, 1100) + 0.35 * noise(3.0, 1800, 5000)
m.loop(norm(wind), F(234), F(390), m.ramp([(F(234), -30), (F(252), -17), (F(288), -15), (F(330), -18), (F(372), -20), (F(390), -28)]))
aaah = voice("voz/brian_mmm-aaah-hot", 1.12, 3.45)
m.put(aaah, F(232), -1, fade=0.06, length=F(288 - 232))
# s7: past Nana: whoosh in, the cry going by, her glass, whoosh out
m.put(L("whoosh_air"), F(290), -3)
m.put(voice("voz/brian_mmm-aaah-hot", 1.5, 2.6), F(291), -5, fade=0.12)
m.put(L("whoosh_quick"), F(300), -5)
m.put(clink(), F(312), -11)
m.put(L("pop_soft"), F(297), -12)
# s8: wind and engine; the beetle looks round, winks, rings once more
m.put(L("pop_c"), F(337), -12)
m.put(squeak(1200, 1900), F(350), -15)
m.put(squeak(2300, 2900, 0.09), F(365), -9)
m.put(bell(0.7), F(376), -5)

m.write("projects/funny-beetle-bike/roblox_audio.wav", peak_db=-4.5)   # the real clip is quiet: no jump at the cut
