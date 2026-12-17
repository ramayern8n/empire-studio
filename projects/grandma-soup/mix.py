"""The soundtrack of grandma soup: the voice lines at their cue frames and the sound effects (the studio's library, and
the missing ones synthesised here). Music plays only in the key moments, from real tracks in audio/music/ (see MUSIC).
Writes public/audio/grandma-soup.wav.   usage: python mix.py [--no-music]   (after make.py)"""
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

# ------------------------------------------------------------------ music: only in the key moments, 12 dB under the voice
BEAT = cues["beats"]
line = {int(L["file"].split("_")[0]): L["f"] for L in cues["lines"]}
line[24] = line.get(24, BEAT["sky"][1] + 4)
# (track file in audio/music, from frame, to frame, level dB against the voice, second of the track to start at)
MUSIC = [
    ("action", 0, line[3], -13, 0.0),                                   # the hook: stops on "grandma's fault"
    ("suspense", BEAT["stir"][0], BEAT["chug"][0], -14, 0.0),           # stirring the angry soup
    ("action", BEAT["launch"][0], BEAT["cardfall"][0], -11, 8.0),       # through the roof
    ("action", BEAT["sky"][0], BEAT["quiet"][0], -14, 13.0),      # 13: the track ends at 28 s            # up in the sky; stops for the truth
    ("piano", line[30] - 20, BEAT["hat"][0] + 30, -14, 0.0),            # the confession
    ("happy", BEAT["rocks"][0] + 20, cues["total"], -12, 3.3),           # 3.3: its last hit falls on the end          # nana takes off
]
music = np.zeros(N, np.float32)
used = []
for name, a, b, db, skip in MUSIC:
    f = here / "audio" / "music" / f"{name}.mp3"
    if NO_MUSIC or not f.exists():
        continue
    x = read(f)[int(skip * SR):][: int((b - a) / FPS * SR)].copy()
    loud = x[np.abs(x) > 0.01]
    x *= 0.17 * 10 ** (db / 20) / max(1e-4, float(np.sqrt((loud ** 2).mean())))
    i, o = min(len(x) // 4, int(0.08 * SR)), min(len(x) // 3, int((0.12 if name != "piano" else 1.2) * SR))
    x[:i] *= np.linspace(0, 1, i); x[-o:] *= np.linspace(1, 0, o)
    put(music, x, a / FPS * SR)
    used.append((name, round(a / FPS, 1), round(b / FPS, 1)))


# ------------------------------------------------------------------ mix: everything else ducks under the voices
def boxcar(x, w):
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)]); i = np.arange(len(x))
    return (c[np.clip(i + (w - 1) // 2 + 1, 0, len(x))] - c[np.clip(i - w // 2, 0, len(x))]) / w


level = np.sqrt(np.maximum(0, boxcar(voice.astype(np.float64) ** 2, int(0.05 * SR))))
duck = np.minimum(1, boxcar((level > 0.015).astype(np.float32), int(0.25 * SR)) * 2).astype(np.float32)
music *= 1 - 0.45 * duck
fx *= 1 - 0.45 * duck
mix = voice + fx * 0.9 + music
bg, rows = fx * 0.9 + music, []
for L in cues["lines"]:
    i = int(L["f"] / FPS * SR); j = i + len(read(here / "audio" / "lines" / L["file"]))
    on = np.abs(voice[i:j]) > 0.02
    rows.append((round(float(20 * np.log10(np.sqrt((voice[i:j][on] ** 2).mean()) / max(1e-5, np.sqrt((bg[i:j][on] ** 2).mean())))), 1), L["file"]))
print("clarity: lowest", sorted(rows)[:6])
mix = np.tanh(mix * 1.15) / 1.15
mix[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
out = root / "public" / "audio" / "grandma-soup.wav"
raw = here / "audio" / "mix_raw.wav"
w = wave.open(str(raw), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "volume=6.2dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True)
print("mix", round(N / SR, 1), "s peak", round(float(np.abs(mix).max()), 2), "| music", used or "none", "| sounds", sorted(cache))
