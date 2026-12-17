"""Sound for the Roblox part of the car-walk remix (15.33 s). Library sounds plus synthesised engine, horn, screech,
reverse beeper, claps and tok. Shot starts (s): s1 0.0, s2 2.40, s3 3.93, s4 5.40, s5 6.80, s6 9.07, s7 10.93,
s8 12.20, s9 13.40.
usage (from the studio folder): .venv/Scripts/python projects/funny-car-walk/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(460 / 30)
rnd = np.random.default_rng(23)
def T(sec): return np.arange(int(sec * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))
def ends(x, f=0.02):
    n = int(f * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

def engine(pts):
    """a mouth-and-motor engine: `pts` [(time from start, firing frequency Hz)], a pulsing buzz with lip flutter"""
    sec = pts[-1][0]; t = T(sec); ts, fs = zip(*pts)
    f = np.interp(t, ts, fs) * (1 + 0.02 * np.sin(2 * np.pi * 11 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    buzz = sum(np.sin(k * p + 0.3 * k) / k ** 0.8 for k in range(1, 14))
    flutter = 0.65 + 0.35 * np.sin(p / 2)                       # "brrrm": every other stroke
    x = band(buzz * flutter, 45, 2600) + 0.12 * noise(sec, 200, 1800) * flutter
    return ends(norm(x), 0.03)

def screech(sec, f0=2300, f1=1800):
    t = T(sec); f = np.linspace(f0, f1, len(t)) * (1 + 0.025 * np.sin(2 * np.pi * 23 * t) + 0.01 * np.sin(2 * np.pi * 57 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(p) + 0.6 * np.sin(1.51 * p) + 0.3 * np.sin(2.02 * p)
    return ends(norm(norm(x) * 0.6 + noise(sec, 1200, 6000) * 0.55), 0.05)

def horn(sec):
    t = T(sec)
    x = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (415, 523))
    return ends(norm(band(x, 250, 3800)), 0.008)
def beep(sec, f=1050): t = T(sec); return ends(norm(np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)), 0.006)
def clap(): return norm(noise(0.07, 700, 6000) * np.exp(-T(0.07) * 60))
def thud(sec=0.35, f0=130, f1=48):
    t = T(sec); p = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR
    return ends(norm(np.sin(p) * np.exp(-t * 9) + 0.4 * noise(sec, 60, 700) * np.exp(-t * 25)), 0.004)
def chips(sec):
    x = np.zeros(int(sec * SR), np.float32)
    for _ in range(int(sec * 55)):
        c = noise(0.03, 900, 5000) * np.exp(-T(0.03) * 140); i = int(rnd.random() * (len(x) - len(c))); x[i:i + len(c)] += c * (0.3 + rnd.random())
    return norm(x)
def yelp(sec, f0, f1):
    t = T(sec); f = np.geomspace(f0, f1, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * 10 * t)); p = 2 * np.pi * np.cumsum(f) / SR
    return ends(norm(band(sum(np.sin(k * p) / k for k in range(1, 9)), 500, 2800)), 0.03)
def tok(): t = T(0.12); return norm((np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1930 * t)) * np.exp(-t * 45))

# the yard: a light breeze under everything, and birds now and then
air = noise(12.0, 150, 900)
m.put(air, 0.0, -34, fade=0.4, length=12.0)
for t0 in (0.35, 1.9, 3.6, 8.9, 13.0, 14.7):
    for i, d in enumerate((0.0, 0.11, 0.2)):
        t = T(0.08); c = ends(norm(np.sin(2 * np.pi * np.cumsum(np.linspace(3400 + i * 350, 4300, len(t))) / SR)), 0.01)
        m.put(c, t0 + d, -30)

# s1: swing creak, release, the flip, into the pants, cheers
m.put(m.load("door_creak"), 0.05, -17, length=0.6, fade=0.1)
m.put(m.load("whoosh_air"), 0.62, -7)
m.put(m.load("whoosh_short"), 1.12, -6)
m.put(thud(0.3, 190, 70), 1.6, -3); m.put(m.load("pop_b"), 1.58, -4)
m.put(m.load("crowd_cheer"), 1.75, -13, length=1.0, fade=0.2)

# s2: the wobble, down he goes, and he claps
m.put(yelp(0.28, 420, 700), 2.45, -16)
m.put(thud(), 2.93, -2); m.put(chips(0.35), 2.95, -12)
for k in range(5): m.put(clap(), 3.22 + k * 0.15, -8 - (k % 2) * 3)

# s3: the key turns, two coughs and it catches
m.put(engine([(0, 16), (0.1, 24), (0.2, 14)]), 4.14, -11)
m.put(engine([(0, 17), (0.1, 26), (0.2, 15)]), 4.40, -10)
m.put(engine([(0, 30), (0.12, 95), (0.3, 48), (0.45, 46), (0.6, 104), (0.78, 50)]), 4.66, -6)

# s4: burnout
m.put(engine([(0, 52), (0.3, 108), (0.7, 96), (1.0, 122), (1.4, 92)]), 5.40, -5)
m.put(screech(0.95, 2000, 2450), 5.62, -14)
m.put(chips(1.3), 5.45, -10)

# s5: cruising, the turn signal on the foot, bi-bi
m.put(engine([(0, 62), (0.5, 70), (1.0, 66), (1.5, 74), (2.27, 68)]), 6.80, -10)
for k in range(5): m.put(beep(0.045, 1900 if k % 2 == 0 else 1450), 6.80 + 17 / 30 + k * 0.14, -9)
m.put(horn(0.13), 8.34, -5); m.put(horn(0.22), 8.53, -5)

# s6: reverse beeper, and Nana
m.put(engine([(0, 40), (0.9, 46), (1.86, 38)]), 9.07, -13)
for k in range(4): m.put(beep(0.2), 9.20 + k * 0.42, -9)
m.put(yelp(0.34, 620, 1150), 10.02, -8); m.put(m.load("whoosh_quick"), 10.22, -12)

# s7: flat out, then the brakes
m.put(engine([(0, 60), (0.45, 125), (0.6, 70), (0.95, 30)]), 10.93, -5)
m.put(screech(0.62), 11.30, -6)
m.put(chips(0.5), 11.38, -11); m.put(thud(0.3, 100, 45), 11.86, -6)

# s8: the engine dies and the pants smoke
m.put(engine([(0, 30), (0.16, 17), (0.32, 9)]), 12.22, -14)
m.put(m.load("hiss"), 12.35, -13, length=0.95, fade=0.25)

# s9: silence, a tok when he looks up, one last cough of the motor
m.put(tok(), 13.40 + 30 / 30, -5)
m.put(engine([(0, 20), (0.08, 28), (0.16, 8)]), 14.86, -15)

m.write("projects/funny-car-walk/roblox_audio.wav")
shutil.copy("projects/funny-car-walk/roblox_audio.wav", "public/car-walk_roblox_audio.wav")
