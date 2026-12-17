"""Synthesizes the Ice Cream Fix sound effects with NumPy only (no GPU, no paid credits).
Output: empire-studio/sfx/gen_icecream_*.wav  (44.1 kHz mono 16-bit)"""
import os, wave, numpy as np
SR = 44100
rng = np.random.default_rng(7)
OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "empire-studio", "sfx"))

def t(d): return np.arange(int(SR * d)) / SR
def lp(x, fc):                      # one-pole low-pass
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def env(n, a=0.002, d=0.1):
    e = np.exp(-np.arange(n) / SR / d); k = int(a * SR); e[:k] *= np.linspace(0, 1, k); return e
def mix(parts, d):
    y = np.zeros(int(SR * d))
    for at, s, g in parts:
        i = int(at * SR); s = s[: max(0, len(y) - i)]; y[i:i + len(s)] += s * g
    return y
def save(name, y, peak=0.7):
    y = y / (np.abs(y).max() + 1e-9) * peak
    y = np.concatenate([y[:-200], y[-200:] * np.linspace(1, 0, 200)])
    p = os.path.join(OUT, name + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype(np.int16).tobytes())
    print(name, f"{len(y)/SR:.2f}s")

def thump(f0=110, d=0.18):
    x = t(d); return np.sin(2 * np.pi * (f0 * np.exp(-x * 14) + 45) * x) * env(len(x), 0.001, d / 3)
def noise(d, fc_lo, fc_hi=None):
    n = rng.standard_normal(int(SR * d)); n = lp(n, fc_hi) if fc_hi else n
    return hp(n, fc_lo) if fc_lo else n
def bubbles(d, n, f=(300, 900)):
    y = np.zeros(int(SR * d))
    for _ in range(n):
        at = rng.uniform(0, d * 0.8); fr = rng.uniform(*f); x = t(0.05)
        s = np.sin(2 * np.pi * fr * (1 + 4 * x) * x) * env(len(x), 0.001, 0.012)
        i = int(at * SR); s = s[: len(y) - i]; y[i:i + len(s)] += s * rng.uniform(0.3, 0.8)
    return y

# 1) cone drop onto sidewalk: soft thump + tiny wafer tick
d = 0.5
save("gen_icecream_drop_plop", mix([(0, thump(95, 0.25), 1.0),
     (0.02, noise(0.08, 1500, 5000) * env(int(SR * 0.08), 0.001, 0.02), 0.35)], d))
# 2) wet splat with spreading drops
d = 0.9
splat = noise(0.25, 200, 2500) * env(int(SR * 0.25), 0.001, 0.07)
save("gen_icecream_splat_wet", mix([(0, thump(140, 0.2), 0.7), (0, splat, 0.9),
     (0.05, bubbles(0.7, 14), 0.5)], d))
# 3) squish: smashing mulch and sticks into the scoop
d = 1.3
sq = lp(rng.standard_normal(int(SR * d)), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t(d))) * env(int(SR * d), 0.01, 0.5)
clicks = np.zeros(int(SR * d))
for _ in range(16):
    i = int(rng.uniform(0.05, 1.1) * SR); c = noise(0.012, 2500, 7000) * env(int(SR * 0.012), 0.0005, 0.004)
    clicks[i:i + len(c)] += c * rng.uniform(0.4, 1)
save("gen_icecream_squish_mulch", sq * 0.9 + clicks * 0.6 + bubbles(d, 8, (200, 500)) * 0.4)
# 4) worm squeak: rising chirp with a little wobble
d = 0.45; x = t(d)
f = 900 + 700 * (x / d) + 40 * np.sin(2 * np.pi * 22 * x)
sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.01, 0.2) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.01, 0.1)
save("gen_icecream_worm_squeak", sq)
# 5) big bite: crunch + wet chomp
d = 0.8
crunch = np.zeros(int(SR * d))
for _ in range(26):
    i = int(rng.uniform(0.02, 0.6) * SR); c = noise(0.02, 1200, 6000) * env(int(SR * 0.02), 0.0005, 0.007)
    crunch[i:i + len(c)] += c * rng.uniform(0.3, 1)
save("gen_icecream_big_bite", crunch * 0.8 + mix([(0, thump(180, 0.1), 0.6), (0.02, noise(0.3, 300, 2200) * env(int(SR * 0.3), 0.002, 0.1), 0.5)], d))
# 6) shock stinger: dissonant drop for the final close-up
d = 1.1; x = t(d)
st = (np.sin(2 * np.pi * 220 * x) + np.sin(2 * np.pi * 233 * x) + 0.6 * np.sin(2 * np.pi * 110 * x * (1 - 0.15 * x))) * env(len(x), 0.005, 0.5)
save("gen_icecream_shock_stinger", st + np.pad(thump(70, 0.35), (0, len(x) - int(SR * 0.35))) * 1.2)
# 7) near-silence beat: faint outdoor air + one drip
d = 0.6
save("gen_icecream_silence_drip", noise(d, 300, 900) * 0.04 + mix([(0.25, bubbles(0.1, 1, (900, 1200)), 1.0)], d), peak=0.12)
