"""Sound for the Roblox part of the swing ride remix (13.1 s). Library sounds plus synthesised ones: a fairground
organ waltz that speeds up with the ride, hand slaps, a motor whine, rotor chop, wind and a chain creak.
Shot starts (s): s1 0.0, s2 2.0, s3 3.5, s3b 4.9, s4 5.7, s5 7.5, s6 8.6, s7 11.1.
usage (from the studio folder): .venv/Scripts/python projects/funny-swing-ride/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR, db

m = Mix(13.1)
rnd = np.random.default_rng(7)

def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)

def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))

def organ(freq, sec):
    t = np.arange(int(sec * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 6 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    y = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.18 * np.sin(4 * ph)
    env = np.minimum(1, t / 0.012) * np.minimum(1, (sec - t) / 0.03)
    return norm(y * env)

# our own little waltz (semitones from C5): one bar = bass note, two chords, melody on each beat
TUNE = [(7, 4, 7), (12, 7, 4), (9, 5, 9), (7, 11, 7), (5, 2, 5), (11, 7, 2), (4, 0, 4), (12, 12, 12)]
BASS = [-24, -24, -19, -17, -22, -17, -24, -24]
hz = lambda s: 523.25 * 2 ** (s / 12)

def waltz(t0, t1, beat_at, gain):
    """play the tune from t0 to t1 with the beat length given by beat_at(t)"""
    t, i = t0, 0
    while t < t1:
        b = beat_at(t)
        m.put(organ(hz(TUNE[(i // 3) % 8][i % 3]), b * 0.85), t, gain)
        if i % 3 == 0: m.put(organ(hz(BASS[(i // 3) % 8]), b * 0.9), t, gain - 1)
        else: m.put(organ(hz(TUNE[(i // 3) % 8][0] - 8), b * 0.4), t, gain - 7)
        t += b; i += 1

waltz(0.0, 2.1, lambda t: 0.30, -17)
waltz(3.55, 8.45, lambda t: float(np.interp(t, [3.55, 5.7, 8.45], [0.26, 0.13, 0.075])), -16)
waltz(9.3, 11.1, lambda t: 0.09, -24)

def slap():
    x = noise(0.07, 250, 2600) * np.exp(-np.linspace(0, 9, int(0.07 * SR)))
    return x.astype(np.float32)

# Kyle's hands on the floor: a walk (every 11 frames), then a sprint that gets faster
for k in range(6): m.put(slap(), 0.05 + k * 11 / 30, -9)
t = 3.55
while t < 8.45:
    m.put(slap(), t, -8 if t > 7.4 else -10)
    t += float(np.interp(t, [3.55, 5.0, 7.5], [0.2, 0.11, 0.085]))

# the grab: two hands on the metal seat
def ting(freq, sec=0.5):
    tt = np.arange(int(sec * SR)) / SR
    return norm(sum(np.sin(2 * np.pi * freq * k * tt) * np.exp(-tt * (7 * k)) for k in (1, 2.76, 5.4)))
m.put(ting(520), 0.75, -11); m.put(slap(), 0.75, -5); m.put(m.load("glass_rattle"), 0.78, -16, length=0.45, fade=0.05)
# s2: everything drops away; a blink and a smug little "hm-hm"
m.put(m.load("pop_soft"), 2.45, -8)
m.put(organ(hz(-12), 0.14), 2.98, -15); m.put(organ(hz(-5), 0.22), 3.14, -14)
m.put(m.load("click"), 3.36, -6)

# s3: launch, motor whine climbing, Brian yanked off his feet
m.put(m.load("whoosh_air"), 3.48, -1)
tt = np.arange(int((8.45 - 3.5) * SR)) / SR
f = np.interp(tt, [0, 2.2, 4.0, 4.95], [55, 150, 330, 620])
ph = 2 * np.pi * np.cumsum(f) / SR
motor = norm(np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)) * np.clip(tt / 0.4, 0, 1) * np.interp(tt, [0, 3, 4.95], [0.35, 0.8, 1.0])
m.put(motor.astype(np.float32), 3.5, -17, fade=0.03)

def yell(sec, f0, f1):
    tt = np.arange(int(sec * SR)) / SR
    fr = np.linspace(f0, f1, len(tt)) * (1 + 0.03 * np.sin(2 * np.pi * 8 * tt))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    y = band(src, 500, 1500) * 0.8 + band(src, 2000, 3200) * 0.5      # an "aah" vowel
    return norm(y * np.minimum(1, tt / 0.03) * np.minimum(1, (sec - tt) / 0.12))
m.put(yell(0.55, 260, 430), 4.05, -9)
m.put(m.load("whoosh_quick"), 4.88, -3)
m.put(yell(0.75, 430, 330), 4.92, -6)
m.put(m.load("whoosh_air"), 5.68, -2)
m.put(m.load("crowd_panic"), 5.7, -9, length=2.2, fade=0.3)
# wind rising with the speed, then the passes of the seats
wind = noise(3.4, 180, 1400) * np.linspace(0.3, 1.0, int(3.4 * SR))
m.put(wind.astype(np.float32), 5.0, -15, fade=0.1)
for k in range(6): m.put(m.load("whoosh_short"), 5.9 + k * 0.27, -7)
# s5: sparks
m.put(m.load("hiss"), 7.5, -7, length=0.95, fade=0.05)
m.put(m.load("riser_burst"), 7.25, -3, ofs=1.11, length=1.2, fade=0.01)
# 8.45 - 8.62: silence, then the take-off
m.put(m.load("explosion"), 8.63, -1, length=1.6, fade=0.05)
m.put(m.load("whoosh_air"), 8.62, 0)
# rotor chop: low noise pulsed faster and faster, far away in the close-up
n = int((13.1 - 8.75) * SR); tt = np.arange(n) / SR
rate = np.interp(tt, [0, 1.5, 4.35], [5, 13, 13])
pulse = np.clip(np.sin(2 * np.pi * np.cumsum(rate) / SR), 0, 1) ** 3
chop = norm(band(rnd.standard_normal(n), 40, 420)) * pulse * np.interp(tt, [0, 0.6, 2.3, 2.45, 4.35], [0.2, 1.0, 0.9, 0.4, 0.3])
m.put(chop.astype(np.float32), 8.75, -5, fade=0.05)
m.put(m.load("crowd_cheer"), 9.0, -10, length=2.1, fade=0.35)
# s7: high up: wind, a creaking chain, one small squeak of fear held over the silence
gust = noise(2.0, 250, 900) * (0.6 + 0.4 * np.sin(np.linspace(0, 3 * np.pi, int(2.0 * SR))) ** 2)
m.put(gust.astype(np.float32), 11.1, -13, fade=0.15)
def creak(sec):
    tt = np.arange(int(sec * SR)) / SR
    fr = 210 + 70 * np.sin(np.pi * tt / sec)
    p = 2 * np.pi * np.cumsum(fr) / SR
    gate = (np.sin(2 * np.pi * 34 * tt) > 0.2).astype(float)
    return norm(band(np.sign(np.sin(p)) * gate, 300, 2500) * np.sin(np.pi * tt / sec))
m.put(creak(0.5), 11.35, -14); m.put(creak(0.4), 12.25, -16)
m.put(yell(0.3, 620, 760), 12.6, -13)

m.write("projects/funny-swing-ride/roblox_audio.wav")
shutil.copy("projects/funny-swing-ride/roblox_audio.wav", "public/swing_roblox_audio.wav")
