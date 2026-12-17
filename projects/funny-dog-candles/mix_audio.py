"""Sound for the Roblox part of the dog-candles remix (13.1 s). Library sounds plus synthesised ones.
Shot starts (s): s1 0.0, s2 2.0, s3 2.8, s4 4.6, s5 6.2, s6 7.0, s7 8.6, s8 10.4.
usage (from the studio folder): .venv/Scripts/python projects/funny-dog-candles/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(13.1)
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
def sweep(f0, f1, sec, fade=0.04, wob=0.012):
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 9 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    return norm((np.sin(p) + 0.3 * np.sin(2 * p)) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / fade))
def voice(sec, f0, f1, lo=500, hi=1500):
    t = T(sec); fr = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 8 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    return norm((band(src, lo, hi) + 0.45 * band(src, 2000, 3200)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.08))
def fart(sec, f0, f1, rough=0.55):
    """a buzzy lip-flap: a falling saw, chopped unevenly"""
    t = T(sec); fr = np.geomspace(f0, f1, len(t)) * (1 + 0.16 * band(rnd.standard_normal(len(t)), 2, 22) / 0.05 * 0.1)
    p = np.cumsum(fr) / SR
    saw = 2 * (p % 1) - 1
    flap = 1 - rough * (np.sin(2 * np.pi * p * 0.5) > 0.3)
    return norm((band(saw * flap, 60, 900) + 0.25 * band(saw * flap, 900, 2600)) * np.minimum(1, t / 0.015) * np.minimum(1, (sec - t) / 0.05))
def step(): return norm(noise(0.09, 500, 4000) * np.exp(-T(0.09) * 45) + 0.8 * tone(105, 0.09, (1,), 40))
def plink(f): return tone(f, 0.18, (1, 2.7), 24)
def thud():
    t = T(0.6); p = 2 * np.pi * np.cumsum(np.geomspace(130, 40, len(t))) / SR
    return norm(np.sin(p) * np.exp(-t * 7) + 0.55 * noise(0.6, 200, 3000) * np.exp(-t * 18))

# room tone, gone in the silence before the blast
air = noise(13.1, 120, 900)
m.loop(air, 0.0, 6.2, m.ramp([(0, -34), (6.0, -34), (6.2, -52)]))
m.loop(air, 8.6, 13.1, m.ramp([(8.6, -36), (13.1, -36)]))
fire, hiss = m.load("fire"), m.load("hiss")
# s1: smoke, the last of the gas, Brian's steps, a gasp
m.put(hiss, 0.0, -20, length=1.1, fade=0.3)
m.put(fart(0.3, 130, 75), 0.02, -13)
for t0 in (0.1, 0.43, 0.77, 1.1): m.put(step(), t0, -9)
m.put(m.load("pop_soft"), 1.46, -8); m.put(voice(0.3, 330, 470), 1.5, -12)
# s2: wow... an idea
m.put(voice(0.34, 300, 560), 2.02, -8)
m.put(plink(1568), 2.36, -11); m.put(plink(2093), 2.44, -12)
m.put(m.load("click"), 2.62, -5)
# s3: seven candles catch, each a little higher
for i, t0 in enumerate((3.0, 3.2, 3.4, 3.6, 3.8, 4.0, 4.2)):
    m.put(noise(0.16, 700, 5000) * np.sin(np.pi * T(0.16) / 0.16).astype(np.float32), t0 - 0.02, -16)
    m.put(tone(520 * 2 ** (i / 7), 0.22, (1, 2), 14), t0, -13)
for i, t0 in enumerate((4.24, 4.38, 4.5)): m.put(voice(0.11, 420 + 30 * i, 360), t0, -11)     # he laughs
# s4: the corgi hops round and aims; the other dog tiptoes off; tension
m.put(sweep(240, 620, 0.22), 4.74, -13); m.put(m.load("whoosh_short"), 4.78, -9); m.put(step(), 5.12, -9)
riser = m.load("riser_fear")
m.put(riser, 4.95, -12, ofs=max(0.0, len(riser) / SR - 1.45), length=1.3, fade=0.12)
m.put(voice(0.22, 380, 620), 5.2, -13)
for i, t0 in enumerate((5.52, 5.66, 5.80, 5.94, 6.08)): m.put(plink(880 * 2 ** (i / 12)), t0, -13)
m.put(sweep(90, 150, 0.7, 0.2, 0.05), 5.4, -17)                                                  # the strain
# s5: hush... the squeak that grows... and it catches
m.put(fart(0.42, 210, 70), 6.48, -3)
m.put(m.load("whoosh_air"), 6.74, -4)
m.put(noise(0.4, 300, 7000) * (T(0.4) / 0.4).astype(np.float32), 6.66, -10)
# s6: BOOM, glass, the roof comes back down
boom = m.load("explosion")
m.put(boom, 7.18, 1); m.put(thud(), 7.2, -2)
m.put(m.load("glass_rattle"), 7.3, -5, length=1.0, fade=0.2)
m.put(m.load("rockslide"), 7.45, -12, length=1.0, fade=0.3)
m.put(sweep(1500, 420, 0.55), 7.55, -18)                                                        # something falling
m.put(thud(), 8.08, -4)
# s7: crackle, a very pleased dog, one blink
m.put(hiss, 8.6, -19, length=1.6, fade=0.4)
m.loop(fire, 8.6, 13.1, m.ramp([(8.6, -24), (10.4, -30), (13.1, -38)]))
for t0 in (8.72, 8.9, 9.08, 9.26): m.put(noise(0.11, 900, 4500) * np.sin(np.pi * T(0.11) / 0.11).astype(np.float32), t0, -15)   # panting
m.put(m.load("dog_bark"), 9.36, -13, length=0.45, fade=0.05)
for t0 in (8.8, 9.05, 9.3, 9.55): m.put(tone(95, 0.12, (1, 2), 30), t0, -12)                    # tail on the floor
m.put(plink(1318), 9.73, -10)
# s8: blink... blink... and one more little squeak
m.put(plink(1318), 11.07, -9); m.put(plink(1046), 11.78, -9)
m.put(voice(0.3, 190, 150, 300, 1200), 11.2, -17)
m.put(fart(0.34, 240, 420, 0.4), 12.4, -6)

m.write("projects/funny-dog-candles/roblox_audio.wav")
shutil.copy("projects/funny-dog-candles/roblox_audio.wav", "public/dog_candles_roblox_audio.wav")
