"""Sound for the Roblox part of the dog-police remix (12.5 s, 375 frames). Everything not in sfx/ is synthesised with numpy.
Shot starts (s): s1 0.0, s2 2.0, s3 3.5, s4 5.0, s5 6.5, s6 8.5, s7 10.0. Launch at frame 165 = 5.5 s, car brakes 205-235 = 6.83-7.83 s.
usage (from the studio folder): .venv/Scripts/python projects/funny-dog-police/mix_audio.py"""
import sys, shutil
sys.path.insert(0, "scripts")
import numpy as np
from remix_audio import Mix, SR
DUR = 12.5
m = Mix(DUR)
t_ = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x)).astype(np.float32)
rs = np.random.RandomState(7)
def noise(d): return rs.randn(int(d * SR)).astype(np.float32)
def norm(x): return x / max(1e-6, float(np.abs(x).max()))
def env(d, a=0.01, r=0.1):
    n = int(d * SR); e = np.ones(n, np.float32); na, nr = max(1, int(a * SR)), max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

# ---- synthesised sounds
def siren(d):                    # two-tone wail: a sweep between 650 and 1250 Hz, 0.55 Hz
    t = t_(d); f = 950 + 300 * np.sin(2 * np.pi * 0.55 * t - 1.2); ph = 2 * np.pi * np.cumsum(f) / SR
    return norm(np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)).astype(np.float32)
def engine(d, f0, f1):           # a rough saw/pulse hum whose pitch moves from f0 to f1, plus low rumble
    t = t_(d); f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f) / SR
    x = (2 * (ph % 1) - 1) * 0.6 + np.sign(np.sin(2 * np.pi * ph * 0.5)) * 0.25
    return norm(bp(x.astype(np.float32), 40, 700) + 0.4 * bp(noise(d), 30, 180)).astype(np.float32)
def chain(d, rate0, rate1):      # small clicks that speed up
    n = int(d * SR); y = np.zeros(n, np.float32); t = 0.0
    while t < d:
        i = int(t * SR); k = bp(noise(0.012), 2500, 7000) * np.hanning(int(0.012 * SR)); y[i:i + len(k)] += k[:n - i] * (0.6 + 0.4 * rs.rand()); t += 1 / (rate0 + (rate1 - rate0) * t / d)
    return norm(y)
def bell(d=0.7):
    t = t_(d); x = np.sin(2 * np.pi * 2350 * t) + 0.7 * np.sin(2 * np.pi * 3170 * t) + 0.35 * np.sin(2 * np.pi * 4900 * t)
    return (x * np.exp(-t * 5.5) * (1 + 0.25 * np.sin(2 * np.pi * 14 * t))).astype(np.float32) * 0.6
def boing(d=0.7):                # a spring: pitch glides up then wobbles down
    t = t_(d); f = 180 + 520 * np.clip(t / 0.18, 0, 1) ** 0.6 - 260 * np.clip((t - 0.18) / 0.5, 0, 1) + 40 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4)
    ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + 0.4 * np.sin(2 * ph)).astype(np.float32) * np.exp(-t * 3.2) * 0.8
def prop(d):                     # helicopter chop: noise amplitude pulsed at 17 Hz over a low hum
    t = t_(d); pulse = np.clip(np.sin(2 * np.pi * 17 * t), 0, 1) ** 1.5
    return norm(bp(noise(d), 80, 900) * (0.25 + 0.75 * pulse) + 0.5 * np.sin(2 * np.pi * 95 * t)).astype(np.float32)
def screech(d):                  # tyres: filtered noise with a slowly bending whine
    t = t_(d); w = np.sin(2 * np.pi * (1500 - 500 * t / d) * t) * 0.35
    return norm(bp(noise(d), 1800, 5200) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) + w).astype(np.float32)
def wind(d): return norm(bp(noise(d), 120, 1400)).astype(np.float32)
def shout(d, f0, f1):            # a megaphone voice: buzzy saw through two vowel formants, tinny band, a little grit
    t = t_(d); f = f0 + (f1 - f0) * (t / d); ph = np.cumsum(f) / SR; x = (2 * (ph % 1) - 1).astype(np.float32)
    v = bp(x, 600, 900) * 1.0 + bp(x, 1100, 1700) * 0.7; v = np.tanh(3 * v / max(1e-6, np.abs(v).max())); v = bp(v, 450, 3600)
    return norm(v * env(d, 0.02, 0.08)).astype(np.float32)
def ooh(d=1.0):                  # a kid's delighted "ooooh": a sine glide with vibrato (as in the pilot)
    t = t_(d); f0 = 520 + 260 * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) + 12 * np.sin(2 * np.pi * 6.5 * t); ph = 2 * np.pi * np.cumsum(f0) / SR
    return ((np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5).astype(np.float32)
def tweet(d=0.25):
    t = t_(d); f = 3200 + 1800 * np.sin(2 * np.pi * 9 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)).astype(np.float32) * 0.5

def whistle(d=0.8):
    t = t_(d); f = 2100 - 1500 * (t / d) ** 0.8 + 25 * np.sin(2 * np.pi * 8 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6).astype(np.float32) * 0.5
bark, whoosh, whoosh_s, burst, pop = m.load("dog_bark"), m.load("whoosh_air"), m.load("whoosh_short"), m.load("riser_burst"), m.load("pop_b")

# ---- beds
m.loop(engine(9.0, 70, 125), 0.0, 8.2, Mix.ramp([(0, -17), (3.5, -15), (5.4, -13), (6.3, -14), (7.2, -24), (7.5, -60)]))
m.loop(engine(3.5, 55, 50), 7.1, 10.6, Mix.ramp([(7.1, -34), (8.0, -30), (10.6, -40)]))        # the car idles after it stops
m.loop(siren(11.0), 0.0, 11.0, Mix.ramp([(0, -22), (3.5, -19), (6.5, -21), (8.4, -20), (11, -28)]))
m.loop(chain(5.6, 7, 16), 0.0, 5.6, Mix.ramp([(0, -26), (2.0, -17), (3.5, -15), (5.0, -16), (5.5, -24), (5.6, -60)]))
m.loop(wind(12.5), 5.5, 12.5, Mix.ramp([(5.5, -34), (7.0, -18), (8.4, -24), (9.0, -40), (12.5, -36)]))
m.loop(prop(3.3), 5.55, 8.85, Mix.ramp([(5.55, -40), (5.9, -17), (7.8, -15), (8.4, -22), (8.85, -60)]))
# ---- events
m.put(bell(), 1.0, -14); m.put(bell(), 1.12, -17)                                              # ring ring: the dog's bell
m.put(whoosh_s, 1.98, -8)                                                                      # s2 cut
m.put(shout(0.42, 150, 190), 3.72, -8); m.put(shout(0.55, 140, 105), 4.2, -6)                  # "HEY!" "STOP!"
m.put(bark, 4.62, -7, length=0.39)                                                             # the dog's smug woof
m.put(whoosh, 4.85, -7, length=0.8, fade=0.2)                                                  # he speeds up
m.put(boing(), 5.5, -8); m.put(burst, 5.05, -14, ofs=1.2, length=1.15, fade=0.01)             # ramp: boing; the riser builds into it
m.put(pop, 5.58, -10)                                                                          # propeller pops out
m.put(screech(1.0), 6.3, -10, fade=0.08); m.put(whoosh_s, 6.2, -9)                            # car brakes (frames 205-235)
m.put(tweet(), 7.0, -14); m.put(tweet(0.2), 7.25, -16)                                         # a bird squeaks past
m.put(m.load("pop_b"), 9.1, -16, length=0.4)                                                   # tiny plink: silence is the joke
m.put(ooh(1.0), 10.65, -15, fade=0.05)                                                         # kids' "ooooh" in the close-up
m.put(whistle(0.8), 11.45, -17, fade=0.03)                                                   # a slide whistle falls: "whoa, what was that?"
m.write("projects/funny-dog-police/roblox_audio.wav")
shutil.copy("projects/funny-dog-police/roblox_audio.wav", "public/dogpolice_roblox_audio.wav")
