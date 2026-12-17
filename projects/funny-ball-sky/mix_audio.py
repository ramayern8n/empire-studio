"""Roblox part of funny-ball-sky: 15.4 s. Library sounds plus synthesis (ball, glass, china, birds); no paid sounds.
run from the studio folder: .venv/Scripts/python projects/funny-ball-sky/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR, db

m = Mix(15.4)
rng = np.random.default_rng(17)
def t_(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.uniform(-1, 1, int(d * SR)).astype(np.float32)
def lowpass(x, k):
    """moving average, k samples"""
    return np.convolve(x, np.ones(k) / k, mode="same").astype(np.float32)
def thud(f0=190, f1=60, d=0.16, click=0.5):
    """a ball being struck"""
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t * 38)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26)
    return (body + click * lowpass(noise(d), 9) * np.exp(-t * 90)).astype(np.float32)
def ping(freqs, d, decay):
    t = t_(d)
    return (sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in freqs) / len(freqs) * np.exp(-t * decay)).astype(np.float32)
def shatter(d=1.3):
    """a burst of bright noise, then many little tinkles thinning out"""
    out = np.zeros(int(d * SR), np.float32)
    hiss = noise(0.22); hiss = (hiss - lowpass(hiss, 12)) * np.exp(-t_(0.22) * 20); out[:len(hiss)] += hiss
    for _ in range(90):
        at = float(rng.random() ** 2 * (d - 0.2)); p = ping(rng.uniform(2600, 9000, 3), 0.14, rng.uniform(30, 70))
        i = int(at * SR); out[i:i + len(p)] += p * float(rng.uniform(0.15, 0.6) * (1 - at / d))
    return out
def clink(): return ping([2100, 3350, 5200], 0.35, 16)
def chirp(f0, f1, d=0.11):
    t = t_(d); f = f0 + (f1 - f0) * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def flaps(n, gap=0.055):
    out = np.zeros(int((n * gap + 0.1) * SR), np.float32)
    for k in range(n):
        x = lowpass(noise(0.05), 30) * np.sin(np.pi * t_(0.05) / 0.05) * 3; i = int(k * gap * SR); out[i:i + len(x)] += x
    return out
def whistle(d, f0, f1):
    t = t_(d); f = f0 * (f1 / f0) ** (t / d) * (1 + 0.012 * np.sin(2 * np.pi * 11 * t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 14) * (1 - t / d) ** 0.7).astype(np.float32)
def poof(d=0.45): return (lowpass(noise(d), 60) * 5 * np.exp(-t_(d) * 9)).astype(np.float32)

L = m.load
whoosh, quick, short, riser, boom, rocks, creak, bell, sting = (L(n) for n in
    ("whoosh_air", "whoosh_quick", "whoosh_short", "riser", "explosion", "rockslide", "door_creak", "bell_pop", "gen_shock_sting"))
s = lambda frame: frame / 30.0   # global frame -> seconds

# a low room tone so the quiet moments are not dead digital silence
room = lowpass(noise(2.0), 220).astype(np.float32) * 3
for a, b, g in ((0.0, 4.5, -34), (6.4, 8.1, -34), (10.3, 15.4, -36)):
    m.loop(room, a, b, m.ramp([(a, g), (b, g)]))

# 1 keepy-ups, the kick, the lamp
for f in (6, 18, 30): m.put(thud(170, 80, 0.12, 0.35), s(f), -10)
m.put(quick, s(40), -12); m.put(thud(230, 55, 0.22, 0.7), s(44), -2)
m.put(short, s(47), -10)
m.put(shatter(1.4), s(56), -3); m.put(thud(150, 60, 0.12), s(56), -8); m.put(clink(), s(56), -8)
for f, g in ((72, -14), (79, -17), (84, -19)): m.put(clink(), s(f), g)

# 2 the ball comes bouncing back; he has had enough
m.put(thud(150, 70, 0.13, 0.3), s(90 + 12), -9); m.put(thud(150, 70, 0.13, 0.3), s(90 + 36), -12)
m.put(riser, s(138 + 24) - 1.84, -13, fade=0.05)

# 3 the volley
m.put(whoosh, s(138 + 14), -7, length=0.4, fade=0.08)
m.put(thud(260, 40, 0.4, 1.0), s(138 + 24), 0); m.put(boom, s(138 + 24), -5, length=1.1, fade=0.12)
m.put(whoosh, s(138 + 26), -6)
m.put(rocks, s(138 + 34), -8, length=1.0, fade=0.15); m.put(thud(120, 38, 0.35, 0.9), s(138 + 34), -3)

# 4 tea upstairs, then the floor
m.put(clink(), s(192 + 4), -16); m.put(clink(), s(192 + 13), -20)
m.put(thud(130, 35, 0.4, 1.0), s(192 + 22), -1); m.put(rocks, s(192 + 22), -10, length=0.8, fade=0.15)
m.put(quick, s(192 + 23), -8); m.put(clink(), s(192 + 24), -7); m.put(clink(), s(192 + 27), -10)
m.put(thud(120, 45, 0.3, 0.9), s(192 + 32), -6)

# 5 out of the roof, birds, cloud, gone
m.put(boom, s(246), -9, length=0.9, fade=0.2); m.put(shatter(0.8), s(246), -12)
m.put(whistle(1.65, 420, 2300), s(246), -15)
for k, f in enumerate((16, 18, 19, 22, 24, 27)): m.put(chirp(2600 + 260 * (k % 3), 4200 - 180 * k), s(246 + f), -11 - k)
m.put(flaps(12), s(246 + 16), -12)
m.put(poof(), s(246 + 30), -7); m.put(short, s(246 + 30), -12)
m.put(ping([2637, 3951, 5274], 0.9, 5), s(246 + 50), -8); m.put(bell, s(246 + 50), -16)

# 6 silence: a little plaster trickles, he grins
for f, g in ((306 + 8, -19), (306 + 13, -22), (306 + 19, -24)): m.put(thud(900, 500, 0.05, 1.0), s(f), g)
m.put(ping([1568, 2093], 0.3, 9), s(306 + 22), -20)

# 7 the floor above gives way, the ball lands in her lap
m.put(creak, s(354), -6); m.put(rocks, s(354 + 6), -13, length=0.7, fade=0.15)
m.put(whoosh, s(354 + 9), -10, length=0.45, fade=0.1)
m.put(thud(110, 34, 0.5, 1.0), s(354 + 22), 0); m.put(boom, s(354 + 22), -10, length=0.9, fade=0.2)
m.put(clink(), s(354 + 23), -9); m.put(thud(90, 40, 0.14, 0.4), s(354 + 30), -10)
m.put(thud(320, 120, 0.11, 0.5), s(354 + 36), -5)   # "toc"

# 8 the face, the piece slides off
m.put(sting, s(402 + 18), -13, length=1.2, fade=0.3)
m.put(short, s(402 + 46), -18); m.put(clink(), s(402 + 57), -10)

m.write("projects/funny-ball-sky/roblox_audio.wav")
shutil.copy("projects/funny-ball-sky/roblox_audio.wav", "public/ballsky_roblox_audio.wav")
print("copied to public/ballsky_roblox_audio.wav")
