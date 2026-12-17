"""Sound for the Roblox part of the golf remix (14.9 s). Library sounds plus synthesised ones: club hit, ball
whistle, net-pole ping, bonk, growl, moon tink, falling whistle. Shot starts (s): s1 0.0, s2 3.6, s3 4.8, s4 7.0,
s5 8.4, s6 10.2, s7 12.4.
usage (from the studio folder): .venv/Scripts/python projects/funny-golf/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(14.9)
rnd = np.random.default_rng(11)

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
def sweep(f0, f1, sec, fade=0.05):
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + 0.012 * np.sin(2 * np.pi * 9 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / fade))
def vowel(sec, f0, f1, lo=500, hi=1500):
    t = T(sec); fr = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 8 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    return norm((band(src, lo, hi) + 0.45 * band(src, 2000, 3200)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.1))
def crack(): return norm(noise(0.09, 900, 7000) * np.exp(-T(0.09) * 55) + 0.6 * tone(1500, 0.09, (1, 2.4), 40))
def swoosh(sec, lo=300, hi=2500): return norm(noise(sec, lo, hi) * np.sin(np.pi * T(sec) / sec) ** 2)
def bonk():
    t = T(0.42)
    p = 2 * np.pi * np.cumsum(np.geomspace(420, 150, len(t))) / SR
    return norm(np.sin(p) * np.exp(-t * 11) + 0.5 * np.sin(2.3 * p) * np.exp(-t * 22) + 0.35 * noise(0.42, 150, 1500) * np.exp(-t * 60))
def rumble_like(sec): return norm(noise(sec, 25, 160) + 0.35 * noise(sec, 160, 500))

# night air: a low town hum and crickets, all the way until the Moon takes over
air = noise(12.0, 120, 700)
m.put(air, 0.0, -30, fade=0.3, length=10.2)
for t0 in np.arange(0.25, 9.0, 0.62):
    chirp = norm(np.sin(2 * np.pi * 4300 * T(0.16)) * (np.sin(2 * np.pi * 28 * T(0.16)) > 0))
    m.put(chirp, float(t0), -31 if 7.0 <= t0 < 8.4 else -35)

# s1: wind-up, hit, the ball goes, pings off a far pole, comes back: BONK
m.put(swoosh(0.45, 200, 900), 0.85, -12)
m.put(swoosh(0.22, 700, 5000), 1.34, -4); m.put(crack(), 1.5, -3)
m.put(sweep(2400, 1100, 0.52), 1.52, -18)
m.put(tone(1760, 0.55, (1, 2.76, 5.4), 7), 2.07, -9)
m.put(sweep(900, 2600, 0.76), 2.1, -15)
m.put(swoosh(0.3, 400, 3000), 2.6, -10)
m.put(bonk(), 2.87, 0); m.put(m.load("pop_b"), 2.93, -6)
m.put(vowel(0.2, 330, 180), 2.98, -9)
m.put(m.load("click"), 3.45, -14)

# s2: a growl through gritted teeth, and the riser toward the big hit
t = T(0.8)
growl = norm(vowel(0.8, 95, 130, 250, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)))
m.put(growl, 3.85, -9)
riser = m.load("riser_burst")
m.put(riser, 4.5, -7, ofs=max(0.0, len(riser) / SR - 1.3), length=1.3)
# s3: the smash: crack, boom, the ball screaming up into the sky
m.put(swoosh(0.25, 600, 6000), 5.62, -3); m.put(crack(), 5.8, 0)
m.put(m.load("explosion"), 5.8, -5, length=0.9, fade=0.2)
m.put(m.load("whoosh_air"), 5.82, -2)
m.put(sweep(600, 3200, 1.15), 5.85, -13, fade=0.02)

# s4: silence; a smug little "hm-hm"
m.put(vowel(0.13, 210, 230, 300, 900), 7.85, -13); m.put(vowel(0.24, 270, 300, 300, 900), 8.03, -12)

# s5: far away: tink... then the Moon breaks
m.put(sweep(1500, 3000, 0.6), 8.45, -24)
m.put(tone(2350, 1.1, (1, 2.0, 3.01), 4), 9.07, -3); m.put(crack(), 9.07, -6)
m.put(m.load("explosion"), 9.3, -2, length=1.3, fade=0.2)
m.put(m.load("rockslide"), 9.36, -5, length=1.7, fade=0.3)

# s6: it is coming: rumble that grows, a riser, the town panics, he turns round
low = rumble_like(4.4)
m.loop(low, 9.6, 14.0, m.ramp([(9.6, -18), (10.2, -10), (12.4, -3), (13.3, -9), (13.75, -34), (14.0, -40)]))
fear = m.load("riser_fear")
m.put(fear, 10.2, -8, ofs=max(0.0, len(fear) / SR - 2.2), length=2.2, fade=0.2)
m.put(m.load("crowd_panic"), 10.4, -13, length=2.4, fade=0.5)
m.put(m.load("whoosh_air"), 11.25, -7)
m.put(vowel(0.4, 300, 520), 11.55, -7)

# s7: everything hushes; one tiny whistle falling... tok. Then the rumble comes back for the last beat
m.put(vowel(0.35, 520, 500), 12.55, -18)
m.put(sweep(2900, 1300, 0.4), 13.73, -14, fade=0.02)
m.put(bonk(), 14.13, -3); m.put(crack(), 14.13, -12); m.put(m.load("pop_soft"), 14.17, -8)
m.put(vowel(0.16, 250, 190), 14.3, -13)
m.loop(low, 14.4, 14.9, m.ramp([(14.4, -26), (14.9, -6)]))

m.write("projects/funny-golf/roblox_audio.wav")
shutil.copy("projects/funny-golf/roblox_audio.wav", "public/golf_roblox_audio.wav")
