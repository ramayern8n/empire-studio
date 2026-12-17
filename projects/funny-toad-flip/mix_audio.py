"""Sound for the Roblox part of the toad remix (14.8 s). Library sounds plus synthesised ones. Shot starts (s):
s1 0.0, s2 1.2, s3 3.2, s4 4.6, s5 5.6, s6 7.4, s7 9.2, s8 10.8, s9 12.3.
usage (from the studio folder): .venv/Scripts/python projects/funny-toad-flip/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(14.8)
rnd = np.random.default_rng(23)

def T(sec): return np.arange(int(sec * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))
def tone(freq, sec, partials=(1,), decay=8.0):
    t = T(sec)
    return norm(sum(np.sin(2 * np.pi * freq * k * t) * np.exp(-t * decay * (i + 1)) for i, k in enumerate(partials)))
def sweep(f0, f1, sec, fade=0.05, wob=0.012):
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 9 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / fade))
def vowel(sec, f0, f1, lo=500, hi=1500):
    t = T(sec); fr = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 8 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    return norm((band(src, lo, hi) + 0.45 * band(src, 2000, 3200)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.1))
def boing(sec=0.45):
    t = T(sec); fr = np.geomspace(150, 620, len(t)) * (1 + 0.22 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.4 * np.sin(2 * p)) * np.exp(-t * 5) * np.minimum(1, t / 0.008))
def swoosh(sec, lo=300, hi=2500): return norm(noise(sec, lo, hi) * np.sin(np.pi * T(sec) / sec) ** 2)
def knock(): return norm(tone(190, 0.22, (1, 2.3, 3.9), 22) + 0.5 * noise(0.22, 300, 2500) * np.exp(-T(0.22) * 60))
def thud():
    t = T(0.6); p = 2 * np.pi * np.cumsum(np.geomspace(130, 40, len(t))) / SR
    return norm(np.sin(p) * np.exp(-t * 7) + 0.55 * noise(0.6, 200, 3000) * np.exp(-t * 18))
def rustle(sec): return norm(noise(sec, 1500, 8000) * (0.4 + 0.6 * (rnd.random(int(sec * SR)) > 0.985)) * np.exp(-T(sec) * 3.5))
def step(): return norm(noise(0.09, 800, 6000) * np.exp(-T(0.09) * 45) + 0.6 * tone(110, 0.09, (1,), 40))

# the night: crickets and a far frog chorus, hushed while Brian hangs in the air
air = noise(14.8, 150, 800)
m.loop(air, 0.0, 14.8, m.ramp([(0, -31), (9.0, -31), (9.3, -50), (9.95, -50), (10.7, -31), (14.8, -31)]))
for t0 in np.arange(0.15, 14.6, 0.58):
    if 9.1 < t0 < 10.6: continue
    chirp = norm(np.sin(2 * np.pi * 4300 * T(0.15)) * (np.sin(2 * np.pi * 28 * T(0.15)) > 0))
    m.put(chirp, float(t0), -32)
chorus = m.load("frog_chorus")
m.put(chorus, 0.0, -26, length=8.8, fade=0.6)

croak, deep = m.load("frog_croak"), m.load("croak_deep")
# s1: croak, crouch, BOING
m.put(croak, 0.02, -6, length=0.5, fade=0.05)
m.put(boing(), 0.5, -4); m.put(m.load("whoosh_short"), 0.55, -5)
# s2: slow motion: a long soft swoosh, a shimmer of notes going up
m.put(m.load("whoosh_air"), 1.25, -6)
m.put(swoosh(1.5, 150, 900), 1.5, -12)
for i, f in enumerate((660, 784, 988, 1175, 1319, 1568)):
    m.put(tone(f, 0.7, (1, 2.0), 6), 1.45 + i * 0.22, -17)
m.put(sweep(500, 1400, 0.45), 2.9, -18)
# s3: lands on the plank: knock, ta-da, a satisfied croak
m.put(knock(), 3.46, -2); m.put(m.load("pop_soft"), 3.5, -9)
m.put(tone(784, 0.5, (1, 2.0, 3.0), 7), 3.72, -13); m.put(tone(1175, 0.8, (1, 2.0, 3.0), 5), 3.86, -12)
m.put(deep, 3.98, -5, length=0.6, fade=0.06)
# s4: Brian is amazed
m.put(m.load("pop_b"), 4.62, -7)
m.put(vowel(0.55, 300, 520), 4.72, -8)
m.put(m.load("crowd_cheer"), 4.8, -20, length=0.9, fade=0.3)
# s5: "you" ... "down there"
m.put(swoosh(0.2, 500, 4000), 5.8, -12); m.put(m.load("pop_soft"), 5.95, -5)
m.put(swoosh(0.2, 300, 2500), 6.55, -12); m.put(m.load("pop_c"), 6.72, -6)
m.put(deep, 6.82, -4, length=0.6, fade=0.06)
# s6: cocky "hm-hm", steps, riser, the jump
m.put(vowel(0.13, 210, 230, 300, 900), 7.52, -10); m.put(vowel(0.24, 270, 310, 300, 900), 7.7, -9)
for i, t0 in enumerate((8.0, 8.17, 8.33, 8.49, 8.63)):
    m.put(step(), t0, -11 + i)
riser = m.load("riser_burst")
m.put(riser, 7.95, -10, ofs=max(0.0, len(riser) / SR - 1.2), length=1.2)
m.put(swoosh(0.4, 300, 4000), 8.66, -4)
# s7: a hush, a falling whistle... flat on his back
def ribbit():
    def part(f0, f1, sec):
        t = T(sec); ph = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR
        src = sum(np.sin(k * ph) / k for k in range(1, 18)) * (0.55 + 0.45 * np.sin(2 * np.pi * 62 * t))
        return norm((band(src, 350, 1300) + 0.6 * band(src, 1700, 2800)) * np.minimum(1, t / 0.012) * np.minimum(1, (sec - t) / 0.03))
    return np.concatenate([part(190, 250, 0.13), np.zeros(int(0.045 * SR), np.float32), part(280, 560, 0.2)])
m.put(sweep(1900, 500, 0.6, 0.04, 0.02), 9.45, -13)
m.put(thud(), 10.07, 0); m.put(m.load("explosion"), 10.07, -12, length=0.6, fade=0.15)
m.put(rustle(0.8), 10.08, -7)
m.put(vowel(0.4, 200, 110), 10.22, -9)          # "oof"
m.put(croak, 10.5, -10, length=0.45, fade=0.05)
# s8: the toad's turn again: boing, a spinning swoosh, whistle down, SPLAT on his belly
m.put(boing(), 11.02, -4); m.put(m.load("whoosh_short"), 11.06, -6)
m.put(swoosh(0.55, 250, 1800), 11.15, -10); m.put(sweep(700, 1600, 0.3), 11.1, -18); m.put(sweep(1600, 600, 0.32), 11.45, -16)
m.put(thud(), 11.8, -3); m.put(rustle(0.4), 11.81, -13); m.put(m.load("pop_b"), 11.82, -7)
m.put(vowel(0.32, 420, 160), 11.86, -7)
# s9: a beat of quiet... RIBBIT (zoom), and RIBBIT again
m.put(vowel(0.16, 250, 200), 12.5, -16)
rb = ribbit()
m.put(swoosh(0.22, 500, 5000), 12.86, -11)
m.put(rb, 12.9, -1); m.put(deep, 12.9, -14, length=0.5, fade=0.05)
m.put(vowel(0.22, 300, 450), 13.4, -13)         # tiny squeak from underneath
m.put(swoosh(0.18, 500, 4000), 13.96, -15)
m.put(rb, 13.97, -2); m.put(m.load("pop_soft"), 14.4, -12)

m.write("projects/funny-toad-flip/roblox_audio.wav")
shutil.copy("projects/funny-toad-flip/roblox_audio.wav", "public/toad_roblox_audio.wav")
