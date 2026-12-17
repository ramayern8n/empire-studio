"""Sound for the Roblox part of the baby and fish remix (14.0 s). Library sounds plus synthesised ones. Shot starts (s):
s1 0.0, s2 2.0, s3 3.6, s4a 5.8, s4b 6.8, s5 7.6 (blink 7.9, pop 8.17), s6 8.6, s7 10.5, s8 11.7.
usage (from the studio folder): .venv/Scripts/python projects/funny-baby-fish/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(14.0)
rnd = np.random.default_rng(31)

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
def sweep(f0, f1, sec, fade=0.01):
    t = T(sec); p = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR
    return norm(np.sin(p) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / (sec * 0.4)))
def vowel(sec, f0, f1, lo=500, hi=1500):
    t = T(sec); fr = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 8 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    return norm((band(src, lo, hi) + 0.45 * band(src, 2000, 3200)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.1))
def bubble(f=420): return sweep(f, f * 2.4, 0.09)
def blub(): return np.concatenate([sweep(150, 330, 0.12), np.zeros(int(0.05 * SR), np.float32), sweep(190, 450, 0.14)])
def heart(): return norm(np.concatenate([tone(62, 0.16, (1, 2), 22), tone(54, 0.3, (1, 2), 16)]))
def step(): return norm(noise(0.09, 200, 2500) * np.exp(-T(0.09) * 45) + 0.6 * tone(100, 0.09, (1,), 40))

# the hall: filter hum and water, a hushed murmur; it all stops for the staring, and turns muffled under water
water = norm(noise(14.0, 120, 900) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * T(14.0))))
m.loop(water, 0.0, 14.0, m.ramp([(0, -30), (5.5, -30), (5.9, -52), (8.15, -52), (8.4, -30), (11.65, -30), (11.75, -60), (14.0, -60)]))
murmur = norm(noise(14.0, 250, 1100) * (0.5 + 0.5 * np.abs(band(rnd.standard_normal(int(14.0 * SR)), 0.5, 5)).clip(0, 0.05) / 0.05))
m.loop(murmur, 0.0, 14.0, m.ramp([(0, -34), (3.4, -34), (5.8, -60), (8.4, -60), (8.7, -32), (11.6, -32), (11.75, -60), (14.0, -60)]))
deep = norm(noise(2.3, 40, 260))
m.put(deep, 11.7, -17, fade=0.12)
for t0 in (0.35, 1.25, 4.3, 9.6):
    m.put(bubble(380 + rnd.random() * 200), t0, -22)
# s1: a tiny "ooh"
m.put(vowel(0.5, 420, 560), 0.55, -13)
# s2: whip to the tank, the fish: blub
m.put(m.load("whoosh_air"), 2.15, -5)
m.put(tone(130, 0.55, (1, 2.01, 3.0), 4), 2.55, -10)      # a flat "dun" for the grumpy face
m.put(blub(), 3.0, -6)
# s3: creeping closer: rising strings-like tones and the long riser
for i, f in enumerate((220, 247, 262, 294, 311)):
    m.put(tone(f, 0.55, (1, 2.0, 3.0), 3.5), 3.75 + i * 0.4, -17 + i)
riser = m.load("riser_fear")
m.put(riser, 3.6, -15, ofs=max(0.0, len(riser) / SR - 2.2), length=2.2, fade=0.2)
# s4: silence, heartbeat, the trembling eye
m.put(m.load("click"), 5.8, -9)
for t0 in (5.95, 6.55, 7.1, 7.55):
    m.put(heart(), t0, -5)
for t0 in (6.18, 6.4, 6.55):
    m.put(sweep(1500, 1750, 0.07), t0, -24)
m.put(m.load("click"), 6.8, -10)
# s5: the blink, then POP
m.put(sweep(900, 500, 0.12), 7.9, -9)
m.put(m.load("pop_b"), 8.17, 0); m.put(m.load("bell_pop"), 8.17, -6); m.put(m.load("whoosh_short"), 8.14, -6)
for i in range(16):
    m.put(bubble(300 + rnd.random() * 500), 8.22 + i * 0.035 + rnd.random() * 0.02, -12 - i * 0.4)
# s6: a pleased fish, and Josh notices
m.put(m.load("pop_c"), 8.62, -8)
m.put(tone(523, 0.3, (1, 2.0), 9), 8.75, -15); m.put(tone(659, 0.3, (1, 2.0), 9), 8.9, -15); m.put(tone(784, 0.6, (1, 2.0), 6), 9.05, -13)
m.put(blub(), 9.05, -7)
m.put(sweep(700, 300, 0.3), 9.55, -15)
m.put(vowel(0.35, 190, 320, 350, 1100), 9.87, -6)         # "huh?!"
# s7: he walks off with it, the fish waves
for i in range(5):
    m.put(step(), 10.55 + i * 0.23, -12)
m.put(m.load("whoosh_quick"), 10.7, -9)
for i, f in enumerate((880, 988, 880)):
    m.put(tone(f, 0.22, (1, 2.0), 12), 10.8 + i * 0.19, -13)     # "bye bye"
m.put(blub(), 11.35, -10)
# s8: under water: a muffled thump, bubbles, the realisation
m.put(m.load("transition"), 11.62, -10)
m.put(tone(70, 0.6, (1, 2), 6), 11.72, -5)
for t0 in (11.98, 12.15, 12.3, 13.2, 13.4, 13.75):
    m.put(bubble(260 + rnd.random() * 260), t0, -10)
m.put(tone(1320, 0.5, (1, 2.0), 6), 12.7, -13); m.put(m.load("pop_soft"), 12.7, -5)   # the eyes go wide
m.put(band(vowel(0.55, 260, 470), 100, 900), 12.85, -7)    # a muffled "mmm?!"
m.put(blub(), 13.45, -8)

m.write("projects/funny-baby-fish/roblox_audio.wav")
shutil.copy("projects/funny-baby-fish/roblox_audio.wav", "public/funny-baby-fish_roblox_audio.wav")
