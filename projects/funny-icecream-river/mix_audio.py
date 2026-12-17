"""Sound for the Roblox part of funny-icecream-river (621 frames, 20.7 s): Brian's voice and effects made with
ElevenLabs (sfx_eleven/, voice "Teddy Twinkle"), a few library and synthesised touches.
Shot starts (frames): s1 0, s2 64, s3 120, s4 170, s5 204, s6 308, s7 338, s8 401, s9 439, s10 511, s11 553, cutin 597.
usage (from the studio folder): .venv/Scripts/python projects/funny-icecream-river/mix_audio.py"""
import shutil, subprocess, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

DUR = 621 / 30
m = Mix(DUR)
rnd = np.random.default_rng(41)
F = lambda frame: frame / 30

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
    return norm(np.sin(p) * np.minimum(1, t / fade) * np.minimum(1, (sec - t) / fade))
def vowel(sec, f0, f1, lo=500, hi=1500, wob=0.03):
    t = T(sec); fr = np.linspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 8 * t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    src = sum(np.sin(k * p) / k for k in range(1, 14))
    return norm((band(src, lo, hi) + 0.45 * band(src, 2000, 3200)) * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.08))
def swoosh(sec, lo=300, hi=2500): return norm(noise(sec, lo, hi) * np.sin(np.pi * T(sec) / sec) ** 2)
def lick():
    """a wet slurp: filtered noise sliding up, then a small tongue click"""
    a = swoosh(0.16, 900, 3800) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * T(0.16)))
    b = sweep(900, 380, 0.05)
    return norm(np.concatenate([a, np.zeros(int(0.02 * SR), np.float32), b * 0.7]))
def splash(sec, big):
    """the body of water: a slap, a falling hiss and a shower of drops"""
    t = T(sec)
    body = noise(sec, 120 if big else 500, 5200) * np.exp(-t * (3.2 if big else 7)) * np.minimum(1, t / 0.006)
    low = norm(np.sin(2 * np.pi * np.cumsum(np.geomspace(150, 45, len(t))) / SR) * np.exp(-t * 7)) * (0.9 if big else 0.2)
    drops = np.zeros(len(t), np.float32)
    for _ in range(90 if big else 26):
        s = rnd.uniform(0.12, sec - 0.1); f = rnd.uniform(700, 2600)
        d = sweep(f, f * 1.6, rnd.uniform(0.02, 0.05), 0.004) * rnd.uniform(0.1, 0.45) * (1 - s / sec)
        i = int(s * SR); j = min(len(t), i + len(d)); drops[i:j] += d[:j - i]
    return norm(body + low + drops)
def bubble(f): return sweep(f, f * 2.3, 0.075, 0.008)
def blub(): return norm(np.concatenate([sweep(330, 130, 0.13, 0.015), sweep(150, 420, 0.1, 0.012)]))

def el(name, start=0.0, end=None):
    """an ElevenLabs clip, cut to [start, end] s of the file, silence trimmed off both ends, peak 1"""
    raw = subprocess.run([m.ff, "-v", "error", "-i", f"projects/funny-icecream-river/sfx_eleven/{name}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    x = x[int(start * SR):int(end * SR) if end else None]
    on = np.where(np.abs(x) > 0.03 * np.abs(x).max())[0]
    return norm(x[max(0, on[0] - int(0.02 * SR)):on[-1] + int(0.08 * SR)])

# the river walk under everything, ducked for the crying and the reveal
river = norm(el("river"))
m.loop(river, 0.0, DUR, m.ramp([(0, -19), (F(200), -19), (F(210), -27), (F(336), -27), (F(345), -19), (F(595), -19), (F(600), -60), (DUR, -60)]))

# s1: happy licks and "mmm", the hand slides in, SNATCH, "huh?"
m.put(el("mmm"), F(2), -9)
m.put(el("lick"), F(4), -12, length=1.0)
m.put(swoosh(0.45, 250, 1600), F(16), -17)
m.put(m.load("pop_b"), F(33), -6); m.put(m.load("whoosh_short"), F(35), -9)
m.put(el("huh"), F(40), -5)
# s2: the friend giggles, wind up, throw, the cone spins away over his head, plop
m.put(el("giggle"), F(62), -10, length=1.0)
m.put(swoosh(0.3, 250, 1500), F(68), -13)
m.put(m.load("whoosh_air"), F(79), -4)
m.put(sweep(1500, 520, 0.85, 0.05), F(83), -19)
m.put(el("splash"), F(108), -11, length=0.7)
# s2-s3: NOOOOOO
m.put(el("no_b", 0.6), F(100), -1, fade=0.06, length=2.35)
# s4: the cone bobs and goes down
m.put(el("blub"), F(176), -12, length=0.5)
for i in range(5):
    m.put(bubble(rnd.uniform(260, 560)), F(188) + i * 0.09, -17)
m.put(el("blub"), F(196), -8, length=0.6)
# s5: sniffs, the lip goes, then the whole bawl (the wail lands on frame 264)
m.put(el("cry_b", 0.0, 4.6), F(204), -2, fade=0.1, length=F(306 - 204))
m.put(swoosh(1.3, 1500, 7000), F(264), -24)
# s6: a last sniff, and he has made up his mind
m.put(el("cry_b", 1.6, 2.0), F(310), -12)
m.put(m.load("click"), F(317), -9)
riser = m.load("riser_burst")
m.put(riser, F(318), -10, ofs=max(0.0, len(riser) / SR - 0.9), length=0.9)
# s7: WHEEE, over the railing in slow motion
m.put(m.load("whoosh_quick"), F(345), -5)
m.put(el("whee"), F(350), -6, fade=0.08, length=1.7)
m.put(swoosh(1.9, 120, 900), F(348), -10)
m.put(sweep(1300, 380, 0.45, 0.05), F(387), -19)
# s8: SPLASH, then nothing but bubbles
m.put(el("splash"), F(403), 0)
m.put(splash(1.15, True), F(403), -8)
for i in range(9):
    m.put(bubble(rnd.uniform(240, 620)), F(420) + i * 0.085 + rnd.uniform(0, 0.03), -16)
# s9: up he comes, mmm, licking, and the camera pulls back
m.put(splash(0.6, False), F(440), -10)
m.put(el("mmm"), F(449), -6)
m.put(el("lick"), F(458), -7)
m.put(tone(392, 0.35, (1, 2.0, 3.0), 8), F(486), -18); m.put(tone(370, 0.6, (1, 2.0, 3.0), 5), F(493), -18)   # uh-oh
# s10: the fish: a drip, a blink, one blub
m.put(sweep(900, 1500, 0.05, 0.004), F(517), -16)
m.put(m.load("click"), F(534), -13)
m.put(el("blub"), F(543), -2, length=0.7)
# s11: one more lick, the eyes open, silence, THERE IT IS
m.put(el("lick"), F(555), -8, length=0.7)
m.put(el("sting"), F(584), -3, length=1.3)
m.put(el("huh"), F(587), -4)
m.put(el("blub"), F(609), -8, length=0.4)

m.write("projects/funny-icecream-river/roblox_audio.wav")
shutil.copy("projects/funny-icecream-river/roblox_audio.wav", "public/icecream_roblox_audio.wav")
