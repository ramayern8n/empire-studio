"""Sound for the Roblox part of the balloon remix (13.0 s). Shot starts (s): 0, 1.6, 2.8, 4.2, 6.0, 8.2, 9.6, 10.8.
usage (from the studio folder): .venv/Scripts/python projects/funny-balloon/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(13.0)
rnd = np.random.default_rng(31)
def T(s): return np.arange(int(s * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(s, lo, hi): return norm(band(rnd.standard_normal(int(s * SR)), lo, hi))
def tone(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def breath(s): u = T(s) / s; return norm(noise(s, 300, 2600) * np.sin(np.pi * u) ** 1.5)
def squeak(s, f0, f1):
    t = T(s); f = np.linspace(f0, f1, len(t)) * (1 + 0.06 * np.sin(2 * np.pi * 27 * t))
    return norm((tone(f) + 0.4 * tone(f * 2.02)) * np.sin(np.pi * t / s) ** 0.6)
def suck(s):
    u = T(s) / s
    return norm((noise(s, 500, 5000) * 0.8 + 0.5 * tone(180 + 900 * u ** 2)) * u ** 2 * np.clip((1 - u) * 30, 0, 1))
def creak(s): t = T(s); return norm(tone(140 + 25 * np.sin(2 * np.pi * 3 * t)) * np.sign(np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * t / s))
def whistle(s):
    t = T(s); f = 320 + 900 * (t / s) ** 1.4 + 18 * np.sin(2 * np.pi * 7 * t)
    return norm(tone(f) * np.sin(np.pi * t / s) ** 0.5)
def boing(f0):
    t = T(0.55); f = f0 * (1 + 0.35 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 6))
    return norm((tone(f) + 0.35 * tone(f * 2)) * np.exp(-t * 6))
def thud():
    t = T(0.7); return norm(tone(110 * np.exp(-t * 5) + 38) * np.exp(-t * 6) + noise(0.7, 40, 700) * np.exp(-t * 16) * 0.8)
def tap(): t = T(0.22); return norm(noise(0.22, 150, 2200) * np.exp(-t * 26) + 0.6 * tone(np.full(len(t), 190.0)) * np.exp(-t * 30))
def pfff():
    t = T(0.6); trem = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (34 - 18 * t) * t))
    return norm(noise(0.6, 250, 3200) * trem * np.exp(-t * 4) * np.clip(t * 60, 0, 1))

# 1-2: blowing
for t, s in ((0.05, 0.5), (0.75, 0.55), (1.65, 0.45), (2.25, 0.45)): m.put(breath(s), t, -8)
for t, s, a, b in ((0.5, 0.2, 700, 950), (1.2, 0.25, 800, 1150), (2.05, 0.18, 1100, 1350), (2.5, 0.28, 1200, 1700)): m.put(squeak(s, a, b), t, -11)
m.put(m.load("riser"), 1.85, -16, ofs=1.0, length=0.9, fade=0.08)
# 3: a beat of silence, then everything goes back in
m.put(suck(0.75), 3.12, -2)
m.put(m.load("pop_c"), 3.83, -6)
# 4: three jolts
for t, snd, g in ((4.33, "pop_b", -3), (4.87, "pop_c", -2), (5.4, "pop_b", 0)):
    m.put(m.load(snd), t, g); m.put(boing(150 + (t - 4.3) * 70), t, -9)
m.put(creak(0.5), 4.55, -13); m.put(creak(0.6), 5.55, -12)
# 5: up he goes
m.put(whistle(2.1), 6.1, -13); m.put(m.load("whoosh_air"), 6.3, -8)
# 6: the lamps
for t, f in ((8.37, 260), (8.8, 320), (9.2, 390)):
    m.put(boing(f), t, -4); m.put(m.load("glass_rattle"), t, -13, length=0.45, fade=0.1)
# 7: wedged, boxes down
m.put(thud(), 9.87, 0); m.put(m.load("glass_rattle"), 9.9, -12, length=0.5, fade=0.15)
for t, g in ((10.25, -3), (10.56, -8), (10.72, -10)): m.put(tap(), t, g)
# 8: the face
m.put(m.load("pop_soft"), 11.6, -10)
m.put(squeak(0.3, 520, 430), 10.95, -20)
m.put(pfff(), 12.28, -3)
m.write("projects/funny-balloon/roblox_audio.wav")
shutil.copy("projects/funny-balloon/roblox_audio.wav", "public/balloon_roblox_audio.wav")
