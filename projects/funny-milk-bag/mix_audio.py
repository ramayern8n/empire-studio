"""Sound for the Roblox part of funny-milk-bag (v2). Every time comes from events.json, written by make_final.py,
so picture and sound share the same frames. Library sounds, synthesis and two reused voices.
usage (from the studio folder): .venv/Scripts/python projects/funny-milk-bag/mix_audio.py"""
import json, shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

EV = json.load(open("projects/funny-milk-bag/events.json", encoding="utf-8"))
m = Mix(EV["end"] / 30)
F = lambda frame: frame / 30
rng = np.random.default_rng(7)
def norm(x): return (x / max(1e-6, float(np.abs(x).max()))).astype(np.float32)
def lib(name, a=0.0, b=None):
    x = m.load(name)
    return norm(x[int(a * SR):int(b * SR) if b else None])
def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.01, r=0.05):
    e = np.ones(n); i, j = min(n, int(a * SR)), min(n, int(r * SR)); e[:i] *= np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return e
def band(d, lo, hi):
    x = rng.standard_normal(int(d * SR)); X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.exp(-((np.log(np.maximum(f, 1)) - np.log(np.sqrt(lo * hi))) / (np.log(hi / lo) / 2)) ** 4)
    return norm(np.fft.irfft(X, len(x)))
def sweep(f0, f1, d, wob=0.0, rate=0.0):
    t = t_(d); f = f0 * (f1 / f0) ** (t / d) * (1 + wob * np.sin(2 * np.pi * rate * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR)

def squeak(f0, f1, d):       # a rubbery squeeze
    y = sweep(f0, f1, d, 0.06, 32); return norm((y + 0.4 * y ** 3) * env(len(y), 0.01, 0.06))
def glug(f, d=0.13):         # one bubble
    y = sweep(f, f * 2.3, d); return norm(y * env(len(y), 0.008, d * 0.7))
def blip(f=900): y = sweep(f, f * 1.5, 0.06); return norm(y * env(len(y), 0.004, 0.045))
def thud(): y = sweep(150, 60, 0.18); return norm(y * env(len(y), 0.003, 0.15) + 0.25 * band(0.18, 200, 900) * env(len(y), 0.002, 0.16))
def crunch(d=0.28, n=9):     # a cookie between the teeth: a burst of dry clicks
    out = np.zeros(int(d * SR))
    for k in range(n):
        a = 0 if k == 0 else int(rng.uniform(0, d * 0.75) * SR); c = band(0.035, 1400, 6500) * np.exp(-t_(0.035) * 140) * (1.0 if k == 0 else rng.uniform(0.3, 0.8))
        e = min(len(out), a + len(c)); out[a:e] += c[:e - a]
    body = band(d, 350, 1500) * np.exp(-t_(d) * 16)
    return norm(out + 0.35 * body)

pop, bell, splash = lib("pop_b"), lib("bell_pop"), lib("gen_splash_dive")
whoosh, short = lib("whoosh_air"), lib("whoosh_short")

# 1: three squeezes (each squeak lasts as long as the hand is pressing), then the pop
for n, (a, b) in enumerate(EV["press"]): m.put(squeak(480 + n * 110, 700 + n * 190, F(b - a) + 0.08), F(a), -11 + n)
m.put(pop, F(EV["pop"]), 0)
m.put(splash, F(EV["pop"]), -4, length=0.85, fade=0.06)
# 2: two blinks, licking, "mmm"
m.put(blip(760), F(66 + 4), -18); m.put(blip(820), F(66 + 9), -19)
for f in EV["lick"]: m.put(glug(300, 0.07), F(f), -18)
m.put(lib("voz/brian_mmm-aaah-hot", 0.08, 0.92), F(EV["mmm"]), -3)
# 3: "One more!" (the take starts on the word, the laugh before it is cut off), then two presses
m.put(lib("voz/josh_one-more", 0.95, 2.04), F(EV["onemore"]), 0, fade=0.06)
for n, (a, b) in enumerate(EV["bag"]):
    m.put(squeak(300 + n * 90, 640 + n * 260, F(b - a) + 0.1), F(a), -8)
    m.put(glug(150 + n * 40, 0.2), F(b), -5); m.put(glug(105 + n * 30, 0.24), F(b) + 0.05, -8)
grow = EV["burst"] - EV["bag"][1][1]
m.put(squeak(320, 1150, F(grow)), F(EV["bag"][1][1]), -14, fade=0.05)
m.put(lib("riser_burst"), F(EV["burst"]) - 0.9, -13, ofs=1.4, length=0.9, fade=0.03)
# 4: the geyser
m.put(pop, F(EV["burst"]), -1)
m.put(splash, F(EV["burst"]), -2, length=1.2, fade=0.2)
rush = band(F(EV["flood"] - EV["burst"]), 250, 4200)
m.put(norm(rush * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t_(len(rush) / SR)))), F(EV["burst"]), -14, fade=0.15)
m.put(squeak(420, 960, 0.6), F(EV["burst"] + 5), -11, fade=0.05)          # Josh going up
m.put(whoosh, F(EV["burst"] + 22), -11, length=0.6, fade=0.06)
# 5: the milk rises, Brian hops to the table
m.put(lib("rumble", 0.0, 3.2), F(EV["flood"]), -13, length=2.1, fade=0.4)
m.put(splash, F(EV["flood"] + 2), -9, length=1.2, fade=0.3)
m.put(splash, F(EV["flood"] + 40), -12, ofs=0.45, length=0.8, fade=0.2)
m.put(short, F(EV["hop"]), -6); m.put(squeak(380, 900, 0.3), F(EV["hop"]), -13)
m.put(thud(), F(EV["land"]), -5); m.put(glug(240, 0.14), F(EV["land"]) + 0.08, -12)
# the sea lapping, from the flood to the end
lap = band(F(EV["end"] - EV["flood"] - 30), 300, 1600)
m.put(norm(lap * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t_(len(lap) / SR))) ** 2), F(EV["flood"] + 30), -24, fade=0.5)
# 6: Nana sails in with the cookie
m.put(bell, F(EV["nana"]), -7); m.put(whoosh, F(EV["nana"] + 2), -15, length=0.6, fade=0.1)
m.put(blip(1100), F(EV["reach"]), -15)
# 7: dip, drips, CRUNCH, chewing, giggle
m.put(blip(980), F(EV["look"] + 6), -16)
m.put(glug(190, 0.22), F(EV["plop"]), -4); m.put(splash, F(EV["plop"]), -13, ofs=0.3, length=0.45, fade=0.12)
m.put(glug(280, 0.1), F(EV["plop"] + 7), -14)
for k, f in enumerate((4, 9, 13)): m.put(glug(620 + k * 90, 0.05), F(EV["lift"] + f), -17)
m.put(crunch(0.34, 12), F(EV["bite"]), 0)
for k, f in enumerate(EV["chew"]): m.put(crunch(0.16, 5), F(f), -10 - k * 2)
m.put(lib("gen_child_giggle"), F(EV["giggle"]), -6, length=0.6, fade=0.1)

m.write("projects/funny-milk-bag/roblox_audio.wav", peak_db=-2.5)
shutil.copy("projects/funny-milk-bag/roblox_audio.wav", "public/milk_roblox_audio.wav")
