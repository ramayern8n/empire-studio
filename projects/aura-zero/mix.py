"""The soundtrack of aura zero: the 40 voice lines at their cue frames, sound effects (the studio's library, and the
missing ones synthesised here) and an original background tune synthesised here. Writes public/audio/aura-zero.wav.
usage: python mix.py [--no-music]   (after make.py; --no-music writes aura-zero-nomusic.wav: voices and effects only)"""
import json, pathlib, sys, wave, numpy as np

NO_MUSIC = "--no-music" in sys.argv

here = pathlib.Path(__file__).parent
root = here.parent.parent
SR, FPS = 48000, 30
cues = json.loads((here / "cues.json").read_text(encoding="utf-8"))
N = int(cues["total"] / FPS * SR)
R = np.random.default_rng(7)


def read(path):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def put(buf, x, start, gain=1.0):
    i = int(start)
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[: j - i] * gain


# ------------------------------------------------------------------ building blocks
def T(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return R.standard_normal(int(d * SR)).astype(np.float32)


def lp(x, hz):
    """one-pole low pass"""
    a = float(np.exp(-2 * np.pi * hz / SR))
    X = np.fft.rfft(x, len(x) * 2)
    w = np.exp(-2j * np.pi * np.arange(len(X)) / (len(x) * 2))
    return np.fft.irfft(X * (1 - a) / (1 - a * w), len(x) * 2)[: len(x)].astype(np.float32)


def hp(x, hz):
    return x - lp(x, hz)


def bp(x, lo, hi):
    return hp(lp(lp(x, hi), hi), lo)


def env(d, a=0.005, decay=0.2):
    t = T(d)
    return np.minimum(1, t / max(1e-4, a)) * np.exp(-np.maximum(0, t - a) / decay)


def sine(freq, d):
    f = np.broadcast_to(np.asarray(freq, np.float64), T(d).shape)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def saw(freq, d, harm=14):
    f = np.broadcast_to(np.asarray(freq, np.float64), T(d).shape)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(np.sin(k * ph) / k for k in range(1, harm)) * 0.6


def bell(freq, d=1.4, decay=0.45):
    return sum(a * sine(freq * r, d) * env(d, 0.002, decay / (1 + i * 0.6)) for i, (r, a) in enumerate([(1, 1.0), (2.76, 0.42), (5.4, 0.18), (8.9, 0.07)])) * 0.55


def seq(parts, d):
    out = np.zeros(int(d * SR), np.float32)
    for at, x, g in parts:
        put(out, x, at * SR, g)
    return out


NOTE = lambda n: 440.0 * 2 ** ((n - 69) / 12)


def brass(n, d, vib=0.0):
    t = T(d)
    f = NOTE(n) * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3))
    return lp(saw(f, d), 1800) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)


def choir(notes, d, rise=0.6):
    t = T(d)
    x = np.zeros_like(t)
    for n in notes:
        for det in (-0.07, 0.0, 0.08):
            f = NOTE(n + det) * (1 + 0.006 * np.sin(2 * np.pi * (4.8 + det * 9) * t + n))
            x += saw(f, d, 10)
    x = (bp(x, 500, 1100) * 1.6 + bp(x, 2200, 3200) * 0.7 + lp(x, 500) * 0.4) / len(notes)
    return (x * np.minimum(1, t / rise) * np.minimum(1, (d - t) / 0.7)).astype(np.float32)


def thud(f0=110, f1=42, d=0.4, click=0.4):
    t = T(d)
    return sine(f1 + (f0 - f1) * np.exp(-t / 0.045), d) * env(d, 0.002, 0.12) + lp(noise(d), 900) * env(d, 0.001, 0.025) * click * 3


def synth(name):
    if name == "splat":
        return lp(noise(0.5), 1400) * env(0.5, 0.004, 0.09) * 2.4 * (1 + 0.8 * np.sin(2 * np.pi * 28 * T(0.5))) + thud(170, 60, 0.5, 0.2) * 0.7
    if name == "glass_clink":
        return seq([(0, bell(2300, 0.5, 0.09), 0.7), (0.06, bell(3100, 0.4, 0.08), 0.5), (0.13, bell(2700, 0.4, 0.06), 0.35)], 0.6)
    if name == "tray_drop":
        clang = sum(sine(f, 0.6) * env(0.6, 0.001, 0.09) for f in (523, 1187, 1873, 2610)) * 0.25 + hp(noise(0.6), 2500) * env(0.6, 0.001, 0.02) * 0.5
        return seq([(0, clang, 1), (0.17, clang, 0.5), (0.27, clang, 0.25)], 0.95)
    if name in ("sad_trombone", "sad_trombone_short"):
        if name.endswith("short"):
            return seq([(0, brass(58, 0.28), 0.6), (0.3, brass(55, 0.55, 0.012), 0.6)], 0.9)
        return seq([(0, brass(58, 0.3), 0.6), (0.34, brass(57, 0.3), 0.6), (0.68, brass(56, 0.3), 0.6), (1.02, brass(55, 0.85, 0.018), 0.65)], 1.9)
    if name in ("buzz_low", "error"):
        b = lp(np.sign(sine(118 if name == "buzz_low" else 155, 0.22)).astype(np.float32), 1800) * np.minimum(1, (0.22 - T(0.22)) / 0.02) * 0.5
        return b if name == "buzz_low" else seq([(0, b, 1), (0.27, b, 1), (0.54, b, 1)], 0.8)
    if name == "ding":
        return bell(NOTE(88), 1.6, 0.55)
    if name == "ding_big":
        return seq([(0, bell(NOTE(84), 2.2, 0.8), 0.8), (0.04, bell(NOTE(88), 2.2, 0.8), 0.6), (0.08, bell(NOTE(91), 2.2, 0.8), 0.55), (0.12, bell(NOTE(96), 2.0, 0.6), 0.4), (0, thud(150, 55, 0.5, 0.2), 0.45)], 2.4)
    if name == "glass_pop":
        return seq([(0, hp(noise(0.3), 3000) * env(0.3, 0.001, 0.05), 1.3), (0, thud(300, 110, 0.2), 0.5), *[(0.02 + R.random() * 0.45, bell(2000 + R.random() * 3500, 0.2, 0.04), 0.3) for _ in range(16)]], 0.8)
    if name == "sparks_fizz":
        x = hp(noise(0.9), 3500)
        return (x * (R.random(len(x)) > 0.985).astype(np.float32) * 6 + x * 0.12) * np.exp(-T(0.9) / 0.4)
    if name == "wings":
        return bp(noise(0.9), 300, 2600) * np.maximum(0, np.sin(2 * np.pi * 9 * T(0.9))) ** 2 * np.linspace(0.3, 1, int(0.9 * SR)) * 1.5
    if name == "bonk":
        t = T(0.55)
        boing = sine(220 + 180 * np.exp(-t / 0.2) + 60 * np.sin(2 * np.pi * 18 * t) * np.exp(-t / 0.18), 0.55) * env(0.55, 0.004, 0.16)
        return sine(300 + 500 * np.exp(-T(0.55) / 0.02), 0.55) * env(0.55, 0.001, 0.05) + boing * 0.6
    if name == "coo":
        def c(d, f0):
            t = T(d)
            return sine(f0 * (1 + 0.08 * np.sin(np.pi * t / d)) * (1 + 0.02 * np.sin(2 * np.pi * 26 * t)), d) * np.sin(np.pi * t / d) ** 1.5
        return seq([(0, c(0.2, 470), 0.6), (0.24, c(0.38, 420), 0.7)], 0.7)
    if name == "thud":
        return thud()
    if name == "phone_ring":
        t = T(0.32)
        r = (sine(1320, 0.32) + sine(1660, 0.32)) * 0.3 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (0.32 - t) / 0.03)
        return seq([(0, r, 1), (0.42, r, 1)], 0.8)
    if name == "sting":
        return seq([(0, brass(n, 0.55), 0.22) for n in (50, 53, 56)] + [(0, thud(90, 38, 0.6), 0.6)], 0.65)
    if name == "fanfare":
        return seq([(0, brass(67, 0.16), 0.45), (0.17, brass(72, 0.16), 0.45), (0.34, brass(76, 0.16), 0.45), (0.51, brass(79, 0.7, 0.008), 0.55), (0.51, brass(72, 0.7), 0.35), (0.51, brass(64, 0.7), 0.3)], 1.3)
    if name == "cheesy_sting":
        return seq([(0, brass(72, 0.14), 0.4), (0.15, brass(79, 0.5, 0.01), 0.45), (0.15, brass(76, 0.5), 0.3)], 0.7)
    if name == "stamp":
        return thud(160, 50, 0.35, 0.9)
    if name == "gulp":
        t = T(0.4)
        return sine(np.where(t < 0.2, 260 - 800 * t, 100 + 700 * (t - 0.2)), 0.4) * np.sin(np.pi * t / 0.4) * 0.8
    if name == "scan_hum":
        t = T(1.4)
        return (sine(180 + 420 * t / 1.4, 1.4) + 0.4 * sine(360 + 840 * t / 1.4, 1.4)) * (0.7 + 0.3 * np.sin(2 * np.pi * 14 * t)) * np.sin(np.pi * t / 1.4) ** 0.6 * 0.5
    if name == "count_up":
        return seq([(i * 0.085 * (1 - i * 0.012), sine(520 * 2 ** (i / 14), 0.06) * env(0.06, 0.002, 0.03), 0.6) for i in range(26)], 2.0)
    if name in ("steps", "steps_slow"):
        gap = 0.27 if name == "steps" else 0.5
        return seq([(i * gap, thud(140, 70, 0.14, 0.7), 0.6) for i in range(5)], gap * 5 + 0.2)
    if name == "paper":
        return seq([(i * 0.07 + R.random() * 0.03, bp(noise(0.12), 1500, 6000) * env(0.12, 0.01, 0.035), 1.2 - i * 0.12) for i in range(8)], 0.8)
    if name == "cardboard":
        return seq([(0, bp(noise(0.18), 250, 1800) * env(0.18, 0.005, 0.06), 2.0), (0.12, bp(noise(0.3), 200, 1500) * env(0.3, 0.05, 0.08), 1.2), (0.42, thud(120, 60, 0.3, 1.0), 0.7)], 0.8)
    if name == "record_scratch":
        t = T(0.5)
        f = 500 + 900 * np.abs(np.sin(2 * np.pi * 4.5 * t)) * (1 - t)
        return (saw(f, 0.5, 6) * 0.5 + bp(noise(0.5), 800, 3000)) * np.abs(np.sin(2 * np.pi * 4.5 * t)) * np.minimum(1, (0.5 - t) / 0.08) * 0.8
    if name == "crowd_gasp":
        t = T(0.8)
        x = noise(0.8)
        return (bp(x, 600, 900) + bp(x, 1100, 1500) * 0.7) * np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 0.3) / 0.18) * 3
    if name == "alarm":
        t = T(1.8)
        return lp(np.sign(sine(np.where((t * 4).astype(int) % 2, 620, 830), 1.8)).astype(np.float32), 2200) * 0.3 * np.minimum(1, (1.8 - t) / 0.3)
    if name == "stone_scrape":
        t = T(1.7)
        return lp(noise(1.7), 420) * 5 * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t) * np.sin(2 * np.pi * 3 * t)) * np.sin(np.pi * t / 1.7) ** 0.5
    if name == "choir":
        return choir([60, 64, 67, 72], 3.6, 1.2)
    if name == "choir_big":
        return choir([48, 60, 64, 67, 72, 76], 4.2, 0.35)
    if name.startswith("chime"):
        return bell(NOTE([72, 74, 76, 79, 81, 84][int(name[5:])]), 1.3, 0.45)
    if name == "boom_holy":
        return seq([(0, thud(120, 30, 1.6, 0.6), 1.0), (0, lp(noise(1.6), 200) * env(1.6, 0.01, 0.5) * 4, 0.6), *[(0.02 * i, bell(NOTE(n), 2.4, 0.9), 0.35) for i, n in enumerate((72, 79, 84, 88))]], 2.6)
    if name == "sparkle":
        return seq([(i * 0.07, bell(NOTE(84 + [0, 4, 7, 12, 16, 19, 24][i]), 0.6, 0.18), 0.4) for i in range(7)], 1.2)
    if name == "whistle_fall":
        t = T(0.62)
        return sine(1900 * np.exp(-t * 1.9) * (1 + 0.012 * np.sin(2 * np.pi * 30 * t)), 0.62) * np.minimum(1, t / 0.05) * np.minimum(1, (0.62 - t) / 0.04) * 0.6
    if name == "crash":
        clang = lambda f: sum(sine(f * r, 1.2) * env(1.2, 0.001, 0.16) for r in (1, 2.31, 3.89)) * 0.2
        return seq([(0, lp(noise(1.8), 2600) * env(1.8, 0.002, 0.35) * 2.2, 1), (0, thud(130, 28, 1.8, 1.0), 1.2), (0.05, clang(310), 1), (0.16, clang(470), 0.8), (0.34, clang(250), 0.6),
                    *[(0.1 + R.random() * 0.9, thud(260, 120, 0.15, 1.5), 0.25) for _ in range(12)]], 2.0)
    if name == "sad_tune":
        return seq([(0, bell(NOTE(72), 1.2, 0.35), 0.5), (0.45, bell(NOTE(68), 1.2, 0.35), 0.5), (0.9, bell(NOTE(65), 1.6, 0.5), 0.55)], 2.5)
    raise KeyError(name)


LIB = {"child_giggle": "gen_child_giggle", "crowd_laugh": "gen_child_giggle", "crowd_cheer_soft": "crowd_cheer"}
# how loud each sound sits (peak), before the cue's own gain
LEVEL = {"crowd_cheer": 0.3, "crowd_cheer_soft": 0.3, "rumble": 0.4, "riser_fear": 0.35, "clock_tick": 0.3, "choir": 0.3, "choir_big": 0.38, "explosion": 0.45, "crash": 0.75, "alarm": 0.25, "ding_big": 0.55, "ding": 0.5}

# ------------------------------------------------------------------ voices
voice = np.zeros(N, np.float32)
for L in cues["lines"]:
    x = read(here / "audio" / "lines" / L["file"])
    loud = x[np.abs(x) > 0.02]
    g = 0.17 / float(np.sqrt((loud ** 2).mean()))           # every line at the same speaking level
    g = min(g, 0.9 / float(np.abs(x).max()))
    fade = int(0.008 * SR)
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    put(voice, x * g, L["f"] / FPS * SR)

# ------------------------------------------------------------------ effects
fx = np.zeros(N, np.float32)
cache = {}
for c in cues["sfx"]:
    name = c["name"]
    if name not in cache:
        lib = root / "sfx" / f"{LIB.get(name, name)}.wav"
        x = read(lib) if lib.exists() else np.asarray(synth(name), np.float32)
        cache[name] = x / max(1e-4, float(np.abs(x).max()))
    x = cache[name]
    if name == "rumble":
        x = x[: int(3.0 * SR)].copy(); x[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    if name == "riser_fear":
        x = x[-int(3.2 * SR):].copy(); x[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    if name == "clock_tick":
        x = x[: int(1.2 * SR)]
    if NO_MUSIC and name in ("sad_tune", "choir", "choir_big"):   # these sound like music
        continue
    put(fx, x, c["f"] / FPS * SR, LEVEL.get(name, 0.42) * 10 ** (c["gain"] / 20))

# ------------------------------------------------------------------ music: an original little tune, by section
BEAT = cues["beats"]
line = {int(L["file"].split("_")[0]): L["f"] for L in cues["lines"]}


def pluck(n, d=0.5, decay=0.16):
    f = NOTE(n)
    return (sine(f, d) * env(d, 0.003, decay) + 0.35 * sine(f * 3.98, d) * env(d, 0.002, decay * 0.25) + 0.15 * sine(f * 2, d) * env(d, 0.003, decay * 0.6)).astype(np.float32)


def bass(n, d=0.4):
    f = NOTE(n)
    return ((sine(f, d) + 0.25 * sine(2 * f, d)) * env(d, 0.008, 0.2) * np.minimum(1, (d - T(d)) / 0.03)).astype(np.float32)


def kick():
    return (sine(48 + 70 * np.exp(-T(0.25) / 0.03), 0.25) * env(0.25, 0.002, 0.09)).astype(np.float32)


def shaker():
    return (hp(noise(0.08), 6000) * env(0.08, 0.012, 0.022)).astype(np.float32)


def clap():
    return (bp(noise(0.18), 900, 3500) * env(0.18, 0.002, 0.05) * 1.8).astype(np.float32)


music = np.zeros(N, np.float32)


def tune(a, b, bpm, chords, melody, drums=True, level=1.0, swing=0.0):
    """a..b in frames; chords = (bass note, triad); melody = 8 steps per bar (None = rest)"""
    beat = 60 / bpm
    out = np.zeros(int((b - a) / FPS * SR), np.float32)
    bar = 0
    while bar * 4 * beat < len(out) / SR:
        t0 = bar * 4 * beat
        root_, triad = chords[bar % len(chords)]
        mel = melody[bar % len(melody)]
        for s in range(8):
            ts = t0 + s * beat / 2 + (swing * beat / 2 if s % 2 else 0)
            if mel[s] is not None:
                put(out, pluck(mel[s]), ts * SR, 0.5)
            if drums:
                put(out, shaker(), ts * SR, 0.22 if s % 2 else 0.12)
        for q in range(4):
            tq = t0 + q * beat
            put(out, bass(root_ + (7 if q == 2 else 0)), tq * SR, 0.55)
            for n in triad:
                put(out, pluck(n, 0.35, 0.09), (tq + beat / 2) * SR, 0.13)
            if drums:
                if q in (0, 2):
                    put(out, kick(), tq * SR, 0.7)
                else:
                    put(out, clap(), tq * SR, 0.2)
        bar += 1
    f = min(len(out) // 2, int(0.12 * SR))
    out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    put(music, out, a / FPS * SR, level)


def pad(a, b, notes, level=0.5):
    d = (b - a) / FPS
    t = T(d)
    x = sum(sine(NOTE(n) * (1 + det), d) for n in notes for det in (-0.003, 0.003)) / (len(notes) * 2)
    x += 0.25 * sum(sine(NOTE(n + 12), d) for n in notes) / len(notes) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t))
    f = min(len(x) // 3, int(0.5 * SR))
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    put(music, x.astype(np.float32), a / FPS * SR, level)


C, Am, F, G = (36, (60, 64, 67)), (33, (57, 60, 64)), (41, (57, 60, 65)), (43, (59, 62, 67))
HAPPY = [[76, None, 79, 76, None, 72, 74, None], [72, None, 76, 72, None, 69, None, 71], [69, 72, None, 77, 76, None, 72, None], [74, None, 79, None, 74, 71, 67, None]]
SNEAKY = [[69, None, None, 72, None, 71, None, None], [69, None, None, 68, None, None, 64, None]]
SAD = [[76, None, None, None, 72, None, None, None], [74, None, None, None, 71, None, None, None]]
yard = BEAT["walk"][0]; phone = BEAT["ring"][0]; gym = line[13] - 22; hall = line[20] - 20; drop = BEAT["diiing"][0]
still = line[24] - 8; roof = BEAT["roof"][0]; friends = line[28] - 4; nana = line[32] - 6; space = BEAT["zoom"][0]; nxt = BEAT["nextday"][0]; stop = BEAT["tiny"][0]

tune(8, phone, 112, [C, Am, F, G], HAPPY, swing=0.12)
tune(phone + 20, gym, 92, [Am, (40, (56, 59, 64))], SNEAKY, drums=False, level=0.7)
tune(gym, hall, 100, [Am, Am, F, (40, (56, 59, 64))], SNEAKY, level=0.85)
tune(hall, drop, 76, [Am, F], SAD, drums=False, level=0.8)
tune(line[22] - 4, still, 96, [Am, (40, (56, 59, 64))], SNEAKY, drums=False, level=0.7)
tune(still, roof, 132, [(33, (57, 60, 63)), (32, (56, 59, 62))], [[69, 72, 75, 72, 69, 72, 75, 78], [68, 71, 74, 71, 68, 71, 74, 77]], level=0.75)
pad(roof, roof + 60, [36, 43, 48], 0.5)
pad(roof + 55, line[27], [48, 55, 60, 64, 71], 0.8)
pad(line[27], friends, [41, 53, 60, 65, 69, 76], 1.0)
tune(friends, nana, 120, [C, F, C, G], HAPPY, swing=0.1, level=0.9)
tune(nana, space, 96, [F, G], [[72, None, 76, None, 77, None, 76, None], [74, None, 71, None, 67, None, None, None]], drums=False, level=0.75)
pad(space, line[36] - 6, [45, 57, 60, 64, 71], 0.9)
tune(line[36] - 6, nxt, 100, [C, F], HAPPY, drums=False, level=0.7)
tune(nxt, stop, 108, [C, Am, F, G], HAPPY, swing=0.14, level=0.9)
pad(stop, stop + 34 + 90, [45, 51, 57, 60], 0.5)

# ------------------------------------------------------------------ mix: the music ducks under the voices
def boxcar(x, w):
    """np.convolve(x, ones(w) / w, "same") in linear time (the direct one took minutes on the old PC)"""
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)]); i = np.arange(len(x))
    return (c[np.clip(i + (w - 1) // 2 + 1, 0, len(x))] - c[np.clip(i - w // 2, 0, len(x))]) / w


win = int(0.05 * SR)
level = np.sqrt(np.maximum(0, boxcar(voice.astype(np.float64) ** 2, win)))
duck = (level > 0.015).astype(np.float32)
k = int(0.25 * SR)
duck = np.minimum(1, boxcar(duck, k) * 2).astype(np.float32)
music *= 0.2 / max(1e-4, float(np.percentile(np.abs(music[np.abs(music) > 1e-4]), 99)))
music *= 1 - 0.58 * duck
if NO_MUSIC:
    music *= 0
fx *= 1 - 0.45 * duck
mix = voice + fx * 0.9 + music
# clarity: how far each line sits above everything else while it is being said (dB)
bg, rows = fx * 0.9 + music, []
for L in cues["lines"]:
    i = int(L["f"] / FPS * SR); j = i + len(read(here / "audio" / "lines" / L["file"]))
    on = np.abs(voice[i:j]) > 0.02
    rows.append((round(float(20 * np.log10(np.sqrt((voice[i:j][on] ** 2).mean()) / max(1e-5, np.sqrt((bg[i:j][on] ** 2).mean())))), 1), L["file"]))
print("clarity: lowest", sorted(rows)[:8])
over = np.where(np.abs(voice + bg) > 0.98)[0]
print("loud spots (s):", sorted(set((over / SR).astype(int).tolist()))[:40])
mix = np.tanh(mix * 1.15) / 1.15                             # soft limit
mix[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
name_ = "aura-zero-nomusic" if NO_MUSIC else "aura-zero"
out = root / "public" / "audio" / f"{name_}.wav"
raw = here / "audio" / f"mix_raw{'_nomusic' if NO_MUSIC else ''}.wav"
w = wave.open(str(raw), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
# bring it up to the loudness of Shorts, with a limiter for the peaks
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "volume=6.2dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True)
print("mix", round(N / SR, 1), "s peak", round(float(np.abs(mix).max()), 2), "| voice rms", round(float(np.sqrt((voice[np.abs(voice) > 0.02] ** 2).mean())), 3),
      "| music rms", (round(float(np.sqrt((music[np.abs(music) > 1e-4] ** 2).mean())), 3) if np.any(np.abs(music) > 1e-4) else 0), "| fx peak", round(float(np.abs(fx).max()), 2), "| sounds", sorted(cache))
