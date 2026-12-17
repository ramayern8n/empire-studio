"""Sound for the Roblox part of funny-butterfly-girl (480 frames, 16 s): library sounds, synthesised wings, steps and
chimes, and Brian's "mmm / AAAH" already made (approved Geno voice, from funny-sushi-cat). No new ElevenLabs credits.
Shot starts (frames): s1 0, s2 48, s3 84, s4 138, s5 186, s6 240, s7 294, s8 342, s9 414.
usage (from the studio folder): .venv/Scripts/python projects/funny-butterfly-girl/mix_audio.py"""
import subprocess, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(480 / 30)
rnd = np.random.default_rng(611)
F = lambda frame: frame / 30
def T(sec): return np.arange(int(sec * SR)) / SR
def norm(x): return (x / max(1e-6, np.abs(x).max())).astype(np.float32)
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(f, len(x)).astype(np.float32)
def noise(sec, lo, hi): return norm(band(rnd.standard_normal(int(sec * SR)), lo, hi))
def flutter(sec, rate, lo=250, hi=2600):
    """one pair of paper wings: short puffs of air, `rate` beats a second"""
    t = T(sec); beat = np.clip(np.sin(2 * np.pi * rate * t + rnd.uniform(0, 6)), 0, 1) ** 3
    return norm(noise(sec, lo, hi) * beat)
def swarm(sec, n):
    x = np.zeros(int(sec * SR), np.float32)
    for _ in range(n):
        y = flutter(sec, rnd.uniform(9, 17), rnd.uniform(200, 700), rnd.uniform(1800, 5000)); x += y * rnd.uniform(0.4, 1.0)
    return norm(x)
def chime(f, sec=0.7):
    t = T(sec); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 6), (2.76, 0.4, 9), (5.4, 0.15, 14))))
def thump(sec=0.2, f=90):
    t = T(sec); return norm(np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 2, f * 0.6, len(t))) / SR) * np.exp(-t * 18) + 0.4 * noise(sec, 150, 2000) * np.exp(-t * 30))
L = m.load
def voice(a, b, pitch=1.0):
    raw = subprocess.run([m.ff, "-v", "error", "-i", "sfx/voz/brian_mmm-aaah-hot.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)[int(a * SR):int(b * SR)]
    return norm(np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x))

# s1: happy: the wings, a small giggle, two chimes
m.put(flutter(1.5, 6), F(2), -17, fade=0.15)
m.put(L("gen_child_giggle"), F(8), -12, length=1.0, fade=0.08)
m.put(chime(1320), F(3), -19); m.put(chime(1760), F(10), -20)
# s2: the hop
m.put(L("whoosh_short"), F(52), -10)
m.put(flutter(0.75, 13), F(52), -9, fade=0.05)
m.put(L("pop_soft"), F(72), -12)
# s3: it climbs: two hops, then nothing, then the sting
m.put(flutter(0.3, 14), F(97), -10); m.put(chime(880, 0.3), F(99), -20)
m.put(flutter(0.35, 14), F(114), -8); m.put(chime(988, 0.3), F(116), -19)
m.put(L("pop_b"), F(123), -8)
m.put(L("gen_shock_sting"), F(125), -6, length=0.6, fade=0.08)
# s4: first scream, three more pop in
m.put(voice(1.12, 2.0), F(143), -6, fade=0.06)
m.put(flutter(0.6, 15), F(145), -10)
for f, n, g in ((151, "pop_b", -7), (157, "pop_c", -7), (163, "pop_soft", -6)):
    m.put(L(n), F(f), g)
# s5: second scream, running
m.put(voice(1.12, 2.75, 1.07), F(188), -3, fade=0.08)
for f in range(188, 240, 7):
    m.put(thump(), F(f), -9)
m.loop(swarm(2.0, 7), F(186), F(246), m.ramp([(F(186), -24), (F(232), -15), (F(246), -24)]))
# s6: third scream, the window bursts
m.put(voice(1.12, 2.95, 1.14), F(241), -1, fade=0.1)
m.put(L("riser_burst"), F(249), -6, length=1.6, fade=0.2)
m.put(L("whoosh_air"), F(249), -3)
m.put(L("glass_rattle"), F(251), -12, length=0.9, fade=0.2)
# the swarm from here on, thinning out into the last shot
m.loop(swarm(3.0, 22), F(249), F(441), m.ramp([(F(249), -18), (F(268), -8), (F(342), -10), (F(366), -15), (F(414), -19), (F(440), -26)]))
# s7: lift off
m.put(L("whoosh_air"), F(309), -5)
m.put(L("pop_c"), F(312), -10)
# s8: wind over the town; he starts to like it: rising chimes and a giggle
m.put(L("transition"), F(340), -8)
wind = noise(3.0, 180, 1100) + 0.3 * noise(3.0, 1800, 5000)
m.loop(norm(wind), F(342), F(441), m.ramp([(F(342), -28), (F(354), -17), (F(400), -18), (F(430), -24), (F(441), -60)]))
for i, f in enumerate((372, 377, 382, 387, 393)):
    m.put(chime((1047, 1319, 1568, 2093, 2637)[i]), F(f), -13)
m.put(L("gen_child_giggle"), F(389), -6, length=1.1, fade=0.1)
# s9: one comes back... pop. Silence. "mmm?"
m.put(flutter(0.85, 11), F(416), -9, fade=0.2)
m.put(L("pop_soft"), F(440), -3)
m.put(voice(0.0, 0.95, 1.08), F(458), -5, fade=0.08)

m.write("projects/funny-butterfly-girl/roblox_audio.wav", peak_db=-3)
