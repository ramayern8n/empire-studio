"""Sound for the Roblox part of funny-grasshopper (396 frames, 13.2 s).
ElevenLabs (33 credits charged): voz/josh_breathe-dude, gen_toddler_wail, gen_giant_inhale. The rest: library and synthesis.
Shot starts (frames): s1 0, s2 48, s3 114, s4 180, s5 204, s6 228, s7 264, s8 312, s9 342.
usage (from the studio folder): .venv/Scripts/python projects/funny-grasshopper/mix_audio.py"""
import subprocess, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(396 / 30)
rnd = np.random.default_rng(31)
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
    one = np.concatenate([sweep(4200, 5200, 0.045), np.zeros(int(0.025 * SR), np.float32)])
    return norm(np.concatenate([one, one, one, one]))
def sniff(sec=0.22):
    t = T(sec); return norm(noise(sec, 900, 4200) * np.sin(np.pi * t / sec) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t)))
def squeak(f0, f1, sec=0.13):
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + 0.05 * np.sin(2 * np.pi * 34 * t)); p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.sin(np.pi * t / sec) ** 0.7)
def thump(sec=0.45, f=70):
    t = T(sec); return norm(np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 2, f * 0.6, len(t))) / SR) * np.exp(-t * 9) + 0.5 * noise(sec, 100, 2200) * np.exp(-t * 16))
def clatter(sec=1.4, n=26):
    """loose wood, tin and tiles coming down"""
    out = np.zeros(int(sec * SR), np.float32)
    for _ in range(n):
        d = 0.03 + rnd.random() * 0.09; t = T(d); f = 300 + rnd.random() * 2200
        hit = norm(noise(d, f * 0.7, f * 2.4) + 0.5 * np.sin(2 * np.pi * f * t)) * np.exp(-t * (30 + rnd.random() * 40))
        i = int(rnd.random() ** 1.4 * (sec - d) * SR); out[i:i + len(hit)] += hit * (0.35 + 0.65 * rnd.random())
    return norm(out)
def alarm(sec=1.3):
    t = T(sec); hi = (t * 4.6).astype(int) % 2; fr = np.where(hi == 0, 960, 720)
    x = np.tanh(2.4 * np.sin(2 * np.pi * np.cumsum(fr) / SR)); return norm(band(x, 500, 4500) * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.1))
def speed(x, k):
    """k < 1: slower and lower, k > 1: faster and higher"""
    return np.interp(np.arange(int(len(x) / k)) * k, np.arange(len(x)), x).astype(np.float32)
def suction(sec):
    t = T(sec); u = t / sec
    air = noise(sec, 250, 2600) * (1 - u) + noise(sec, 1200, 7000) * u
    flut = 0.75 + 0.25 * np.sin(2 * np.pi * np.cumsum(9 + 14 * u) / SR)
    return norm((air * flut + 0.25 * sweep(180, 1100, sec) * u) * (0.08 + 0.92 * u ** 1.6))
L = m.load
wail, inhale, josh = norm(L("gen_toddler_wail")), norm(L("gen_giant_inhale")), norm(L("voz/josh_breathe-dude"))

# room tone of the garage, gone for the silence before the wail
room = noise(2.0, 90, 600)
m.loop(room, 0, F(180), m.ramp([(0, -38), (F(114), -38), (F(150), -44), (F(180), -50)]))
m.loop(room, F(312), F(396), m.ramp([(F(312), -40), (F(396), -42)]))

# s1: the insect walks on the shirt and chirps; he sniffs
for i, f in enumerate(range(2, 16, 3)):
    m.put(noise(0.03, 2500, 8000) * np.exp(-T(0.03) * 150).astype(np.float32), F(f), -20)
m.put(chirp(), F(20), -13)
m.put(sniff(), F(29), -14); m.put(sniff(0.16), F(38), -16)
# s2: the cry with no sound: only tiny broken squeaks and air, then Josh
m.put(sniff(0.3), F(50), -15)
m.put(squeak(1250, 1500, 0.09), F(54), -20); m.put(squeak(1400, 1150, 0.07), F(58), -22)
m.put(L("whoosh_quick"), F(60), -10)                                   # Josh leans in
m.put(josh, F(62), -5, ofs=0.0, length=2.15, fade=0.05)
# s3: the breath
m.put(suction(F(180) - F(114)), F(114), -7, fade=0.005)
m.put(speed(inhale, 0.55), F(180) - len(inhale) / 0.55 / SR, -4, fade=0.01)
for f, name in ((121, "whoosh_short"), (130, "whoosh_air"), (139, "whoosh_quick"), (147, "whoosh_short"), (156, "whoosh_air")):
    m.put(L(name), F(f), -11)
for f, g in ((134, "pop_soft"), (150, "pop_c"), (164, "pop_b")):
    m.put(L(g), F(f), -12)
# s4: dead silence, one scared little squeak
m.put(squeak(1900, 2600, 0.16), F(188), -21)
# s5 + s6: the wail
m.put(wail, F(204), 0.0, fade=0.004)
m.put(speed(wail, 0.9), F(204), -5, fade=0.004)
m.put(speed(wail, 0.86), F(231), -3, fade=0.08)
m.put(thump(0.6, 55), F(204), -1, fade=0.003)
m.put(L("explosion"), F(205), -9, length=1.6, fade=0.2)
m.loop(noise(2.0, 200, 3500), F(204), F(262), m.ramp([(F(204), -12), (F(228), -18), (F(262), -24)]))
m.put(clatter(1.3, 30), F(231), -8)                                    # the door and the shelves
m.put(thump(0.4, 90), F(229), -6); m.put(L("whoosh_air"), F(252), -6)  # Josh goes
# s7: the street
m.put(speed(wail, 0.8), F(264), -11, fade=0.05)
m.put(L("whoosh_air"), F(269), -8); m.put(thump(0.5, 48), F(270), -5)  # the roofs jump
m.put(alarm(1.35), F(276), -15)
m.put(clatter(1.0, 18), F(290), -13)
# s8: quiet again; the insect is still there
m.put(clatter(0.5, 5), F(313), -20)                                    # one last thing falls
m.put(chirp(), F(325), -12)
m.put(L("pop_soft"), F(329), -12)                                      # he sees it
# s9: onto the nose, and the next breath
m.put(L("whoosh_quick"), F(347), -7); m.put(squeak(1100, 2300, 0.16), F(347), -17)
m.put(L("pop_b"), F(357), -8)
m.put(L("pop_soft_in"), F(358), -10)
m.put(chirp(), F(364), -12)
m.put(suction(F(396) - F(379)), F(379), -9, fade=0.004)
m.put(speed(inhale, 1.0), F(396) - len(inhale) / SR, -5, fade=0.01)
m.write("public/grasshopper_roblox_audio.wav")
