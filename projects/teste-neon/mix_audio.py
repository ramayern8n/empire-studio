"""100% free sound mix for projects/teste-neon (14.80 s Roblox part, 48 kHz stereo).
Uses ONLY studio sfx/, real donkey bray snippets from projects/teste-neon/clip_audio.wav,
and light numpy synthesis (footsteps, hoofbeats, hay thud, sub-bass). Zero ElevenLabs.
Reads frame-exact cues from projects/teste-neon/events.json.
Usage (from empire-studio folder): .venv/Scripts/python projects/teste-neon/mix_audio.py
"""
import json
import os
import shutil
import subprocess
import wave
import numpy as np
import imageio_ffmpeg

SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(D, "..", ".."))
FF = imageio_ffmpeg.get_ffmpeg_exe()

events = json.load(open(os.path.join(D, "events.json"), encoding="utf-8"))
DUR = float(events["duration_sec"])
N = int(round(DUR * SR))
cues = events["cues"]


def db(x: float) -> float:
    return 10.0 ** (x / 20.0)


def load_path(path: str) -> np.ndarray:
    raw = subprocess.run(
        [FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def load_sfx(name: str) -> np.ndarray:
    return load_path(os.path.join(STUDIO, "sfx", f"{name}.wav"))


def pitch_shift(x: np.ndarray, rate: float) -> np.ndarray:
    """Resample audio by `rate` (>1 = higher/faster, <1 = deeper/slower)."""
    n_out = max(1, int(len(x) / rate))
    idx = np.linspace(0, len(x) - 1, n_out, dtype=np.float32)
    return np.interp(idx, np.arange(len(x), dtype=np.float32), x).astype(np.float32)


def highpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    X[freqs < cutoff_hz] *= 0.15
    return np.fft.irfft(X, n=len(x)).astype(np.float32)


def lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    mask = 1.0 / (1.0 + (freqs / max(1.0, cutoff_hz)) ** 4)
    return np.fft.irfft(X * mask, n=len(x)).astype(np.float32)


mix = np.zeros(N, np.float32)


def put(x: np.ndarray, t: float, gain: float = 0.0, fade: float = 0.015, ofs: float = 0.0, length: float | None = None):
    a = int(max(0.0, ofs) * SR)
    seg = x[a : a + int(length * SR)] if length is not None else x[a:]
    if len(seg) == 0:
        return
    seg = seg.astype(np.float32).copy() * db(gain)
    f = max(1, min(int(fade * SR), len(seg) // 2))
    seg[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
    seg[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    i = int(round(t * SR))
    if i < 0:
        seg = seg[-i:]
        i = 0
    j = min(N, i + len(seg))
    if i < j:
        mix[i:j] += seg[: j - i]


def duck(t0: float, t1: float, gain_db: float = -45.0, edge: float = 0.02):
    i0 = max(0, int(t0 * SR))
    i1 = min(N, int(t1 * SR))
    if i1 <= i0:
        return
    env = np.full(i1 - i0, db(gain_db), dtype=np.float32)
    e = min(int(edge * SR), (i1 - i0) // 2)
    if e > 1:
        env[:e] = np.linspace(1.0, db(gain_db), e, dtype=np.float32)
        env[-e:] = np.linspace(db(gain_db), 1.0, e, dtype=np.float32)
    mix[i0:i1] *= env


# --- Load free library SFX + real clip audio ---
clip_a = load_path(os.path.join(D, "clip_audio.wav"))
inhale = load_sfx("gen_giant_inhale")
whoosh_air = load_sfx("whoosh_air")
whoosh_s = load_sfx("whoosh_short")
riser_burst = load_sfx("riser_burst")
rockslide = load_sfx("rockslide")
explosion = load_sfx("explosion")
door_creak = load_sfx("door_creak")
pop_b = load_sfx("pop_b")
pop_soft = load_sfx("pop_soft")
munch = load_sfx("gen_sushi_munch")
shock_sting = load_sfx("gen_shock_sting")
giggle = load_sfx("gen_child_giggle")
crowd_panic = load_sfx("crowd_panic")
brian_aaah = load_path(os.path.join(STUDIO, "sfx", "voz", "brian_mmm-aaah-hot.wav"))

# --- Synthesised helpers (light, realistic foley) ---
rng = np.random.default_rng(42)


def make_step(pitch=180.0, dur=0.065) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    thump = np.sin(2 * np.pi * (pitch * np.exp(-t * 18)) * t) * np.exp(-t * 48)
    grit = lowpass(rng.standard_normal(len(t)).astype(np.float32), 1800) * np.exp(-t * 36) * 0.45
    return (thump * 0.7 + grit).astype(np.float32)


def make_hoof(pitch=340.0, dur=0.055) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    clop = (np.sin(2 * np.pi * pitch * t) + 0.5 * np.sin(2 * np.pi * pitch * 1.62 * t)) * np.exp(-t * 62)
    tap = lowpass(rng.standard_normal(len(t)).astype(np.float32), 2600) * np.exp(-t * 70) * 0.4
    return (clop * 0.65 + tap).astype(np.float32)


def make_hay_thud(dur=0.45) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    thump = np.sin(2 * np.pi * (105 * np.exp(-t * 9)) * t) * np.exp(-t * 14)
    rustle = highpass(lowpass(rng.standard_normal(len(t)).astype(np.float32), 4200), 650) * np.exp(-t * 7.5) * 0.55
    return (thump * 0.85 + rustle).astype(np.float32)


def make_sub_drop(dur=0.48) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    f = 92.0 * np.exp(-t * 3.0) + 32.0
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 5.2)).astype(np.float32)


def make_sniff(dur=0.22) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    n = highpass(lowpass(rng.standard_normal(len(t)).astype(np.float32), 2800), 500)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4
    return (n * env * 0.65).astype(np.float32)


# Subtle warm barn room-tone throughout (keeps audio alive & prevents AAC silence bugs)
barn_air = lowpass(rng.standard_normal(N).astype(np.float32), 420) * db(-37.0)
mix += barn_air

# --- S1: Point + excited giggle + steps starting ---
put(pop_soft, cues["point_pop"], gain=-9.0, length=0.35)
put(giggle, cues["giggle"], gain=-11.0, ofs=0.05, length=0.75, fade=0.04)
for k in range(3):
    put(make_step(190 + k * 15), 1.55 + k * 0.22, gain=-15.0, fade=0.005)

# --- S2: Brian runs to stall + offers carrot + donkey leans over fence ---
for k in range(6):
    put(make_step(200 + (k % 2) * 28), cues["walk_start"] + k * 0.17, gain=-13.0, fade=0.005)
put(door_creak, cues["donkey_lean"], gain=-13.0, ofs=0.0, length=0.65, fade=0.06)
put(make_sniff(0.24), cues["donkey_lean"] + 0.35, gain=-10.0)
put(pop_b, cues["donkey_lean"] + 0.55, gain=-14.0, length=0.25)

# --- S3: Inhale anticipation -> brief silence -> 1st REAL DONKEY BRAY + Brian startle ---
put(inhale, cues["inhale1"], gain=-4.5, ofs=0.0, length=0.52, fade=0.03)
# Brief comedic breath silence before the bray hits!
duck(cues["bray1"] - 0.14, cues["bray1"] - 0.01, gain_db=-40.0)
bray_real = highpass(clip_a[int(1.22 * SR) : int(2.72 * SR)], 160.0)
put(bray_real, cues["bray1"], gain=2.5, fade=0.025)
put(whoosh_s, cues["bray1"] + 0.01, gain=-5.5, length=0.45)
put(shock_sting, cues["brian_startle"] + 0.02, gain=-12.0, length=0.65)
put(brian_aaah, cues["brian_startle"] + 0.06, gain=-9.5, ofs=1.18, length=0.45, fade=0.04)

# --- S4: Brian sprints away down the barn + echoing donkey bray ---
put(whoosh_air, cues["flee_start"] - 0.05, gain=-8.5, length=0.65, fade=0.05)
bray_tail = highpass(clip_a[int(2.15 * SR) : int(3.60 * SR)], 180.0)
put(bray_tail, 6.42, gain=-2.5, fade=0.08)
for k in range(11):
    put(make_step(215 + (k % 2) * 35), cues["flee_start"] + k * 0.155, gain=-12.0 - k * 0.35, fade=0.005)

# --- S5A: Colossal inhale charge + creaking stall + dramatic silence ---
inhale_deep = pitch_shift(inhale, 0.78)
put(inhale_deep, cues["charge_start"], gain=-2.5, ofs=0.0, length=0.76, fade=0.04)
put(riser_burst, cues["charge_start"] + 0.05, gain=-6.0, ofs=0.95, length=0.78, fade=0.02)
put(door_creak, cues["charge_start"] + 0.25, gain=-9.0, length=0.55, fade=0.04)
# Deliberate 0.18 s silence right before the MEGA SONIC BRAY!
duck(cues["mega_blast"] - 0.18, cues["mega_blast"] - 0.01, gain_db=-52.0, edge=0.015)

# --- S5B: MEGA SONIC BRAY smashes gate open! ---
mega_bray_hi = highpass(clip_a[int(1.22 * SR) : int(2.68 * SR)], 150.0)
mega_bray_lo = pitch_shift(mega_bray_hi, 0.74)
put(mega_bray_hi, cues["mega_blast"], gain=4.5, fade=0.015)
put(mega_bray_lo, cues["mega_blast"] + 0.02, gain=1.0, length=1.42, fade=0.03)
put(make_sub_drop(0.5), cues["mega_blast"], gain=-1.5, fade=0.01)
put(explosion, cues["mega_blast"] + 0.01, gain=-4.5, length=0.95, fade=0.04)
put(rockslide, cues["mega_blast"] + 0.03, gain=-3.0, length=1.35, fade=0.06)
put(load_sfx("glass_rattle"), cues["mega_blast"] + 0.24, gain=-9.5, length=0.55, fade=0.04)  # wheelbarrow clatter!
put(whoosh_air, cues["mega_blast"] + 0.06, gain=-2.0, length=1.35, fade=0.05)
put(crowd_panic, cues["mega_blast"] + 0.15, gain=-16.5, length=1.1, fade=0.15)

# --- S6: Brian blown into golden hay pile + happy donkey gallops up ---
put(whoosh_s, events["shots"]["s6_hayland"]["sec"] + 0.02, gain=-5.5, length=0.55)
put(make_hay_thud(0.48), cues["hay_land"], gain=-1.5, fade=0.01)
put(pop_soft, cues["hay_land"] + 0.04, gain=-10.0, length=0.2)
# 4-beat cheerful donkey hoofbeats getting closer!
t_hoof = cues["trot_start"]
for k in range(10):
    dt = 0.14 if k % 2 == 0 else 0.18
    gain_h = -17.0 + k * 0.85
    put(make_hoof(310 + (k % 3) * 45), t_hoof, gain=gain_h, fade=0.004)
    t_hoof += dt
    if t_hoof > events["shots"]["s7a_close"]["sec"] - 0.05:
        break

# --- S7A + S7B: Expectant sniff -> CHOMP on carrot -> happy mini-bray -> comic beat ---
put(make_sniff(0.24), events["shots"]["s7a_close"]["sec"] + 0.32, gain=-9.5)
put(munch, cues["chomp"] - 0.02, gain=-1.0, ofs=0.0, length=0.55, fade=0.015)
put(pop_b, cues["chomp"], gain=-7.0, length=0.22)
put(munch, cues["chomp"] + 0.44, gain=-5.5, ofs=0.08, length=0.42, fade=0.02)
mini_happy = pitch_shift(highpass(clip_a[int(1.26 * SR) : int(1.74 * SR)], 200.0), 1.14)
put(mini_happy, cues["happy_mini_bray"], gain=-3.0, fade=0.03)

# --- Soft master limiting & normalize to -1.5 dBFS peak ---
# Gentle tanh soft-clip keeps loud mega-blast punchy without harsh digital clipping
peak = max(1e-6, float(np.abs(mix).max()))
mix = np.tanh((mix / peak) * 1.45) / np.tanh(1.45)
mix *= db(-1.5)

out_proj = os.path.join(D, "roblox_audio.wav")
st = np.stack([mix, mix], axis=1)
with wave.open(out_proj, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(st, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

out_pub = os.path.join(STUDIO, "public", "teste_neon_roblox_audio.wav")
shutil.copyfile(out_proj, out_pub)
active = mix[np.abs(mix) > 1e-4]
rms_db = 20.0 * np.log10(float(np.sqrt((active ** 2).mean())))
print(f"wrote {out_proj} & {out_pub}: {DUR:.2f} s, peak -1.5 dBFS, active RMS {rms_db:.1f} dB")
