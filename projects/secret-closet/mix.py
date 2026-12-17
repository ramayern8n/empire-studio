"""Audio mixer for "My Secret Closet Upgraded Every Time Kyle Bullied Me".
Reuses the 4 approved music tracks from projects/grandma-soup/audio/music/ (0 credits) + studio sfx/ library,
levels all 38 voice lines cleanly (keeping whispers intimate yet phone-audible), applies fast cumulative-sum ducking,
synthesizes crisp barrier_bonk / barrier_zap / kick_slam, and masters to ~-14 LUFS.
Writes public/audio/secret-closet.wav.
Usage: .venv\\Scripts\\python.exe projects\\secret-closet\\mix.py"""
import json, pathlib, subprocess, wave
import numpy as np

here = pathlib.Path(__file__).parent
root = here.parent.parent
SR = 48000
cues = json.loads((here / "cues.json").read_text(encoding="utf-8"))
FPS = cues["fps"]
N = int(round(cues["total"] / FPS * SR))
RNG = np.random.default_rng(42)

def get_ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

FFMPEG = get_ffmpeg()

def load_audio(path):
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def put(buf, x, start, gain=1.0):
    i = int(start)
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[:j - i] * float(gain)

def db(v):
    return float(10.0 ** (v / 20.0))

def smooth_env(x, win_sec):
    """Fast O(N) sliding average using cumulative sum (never slow np.convolve on full track!)."""
    k = max(1, int(win_sec * SR))
    pad = np.pad(x, (k // 2, k - 1 - k // 2), mode="edge")
    cs = np.cumsum(np.insert(pad, 0, 0.0), dtype=np.float64)
    return ((cs[k:] - cs[:-k]) / k).astype(np.float32)

# ---- Synthesized punchy physical SFX (0 credits!) ----
def synth_kick_slam():
    d = 0.42
    t = np.arange(int(d * SR)) / SR
    # Low solid wooden door kick thump + bright woody crack + latch rattle
    f_thud = 145 * np.exp(-t * 22) + 42
    thud = np.sin(2 * np.pi * np.cumsum(f_thud) / SR) * np.exp(-t * 14) * 0.85
    crack = RNG.standard_normal(len(t)) * np.exp(-t * 48) * 0.45
    rattle = np.sin(2 * np.pi * 620 * t) * np.exp(-np.maximum(0, t - 0.04) * 28) * (t > 0.04) * 0.22
    return (thud + crack + rattle).astype(np.float32)

def synth_barrier_bonk():
    d = 0.65
    t = np.arange(int(d * SR)) / SR
    # Deep rubbery/glass face-BONK + pitched forcefield resonant ring + crisp electric shimmer!
    f_bonk = 210 * np.exp(-t * 18) + 88 + 38 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 6)
    body = np.sin(2 * np.pi * np.cumsum(f_bonk) / SR) * np.exp(-t * 8.5) * 0.78
    ring = (np.sin(2 * np.pi * 540 * t) * 0.28 + np.sin(2 * np.pi * 815 * t) * 0.16) * np.exp(-t * 7.5)
    spark = RNG.standard_normal(len(t)) * np.exp(-t * 32) * 0.35
    # High-pass spark gently via simple diff
    spark_hi = np.diff(spark, prepend=0.0) * 1.4
    out = body + ring + spark_hi
    return np.tanh(out * 1.15).astype(np.float32)

def synth_barrier_zap():
    d = 0.30
    t = np.arange(int(d * SR)) / SR
    f = 920 - 520 * (t / d) + 140 * np.sin(2 * np.pi * 55 * t)
    z = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) * 0.5
    crack = np.diff(RNG.standard_normal(len(t)), prepend=0.0) * np.exp(-t * 22) * 0.45
    return np.tanh((z + crack) * 1.2).astype(np.float32)

SYNTH = {
    "kick_slam": synth_kick_slam(),
    "barrier_bonk": synth_barrier_bonk(),
    "barrier_zap": synth_barrier_zap(),
}

# ---- 1. VOICES (leveled cleanly; whispered/emotional lines kept intimate yet crisp) ----
voice_buf = np.zeros(N, np.float32)
voice_mask = np.zeros(N, np.float32)
QUIET_LINES = {15, 27, 28}  # whispered/soft emotional lines: slightly softer (-3.2 dB) than regular speech

for v in cues["voices"]:
    x = load_audio(here / "audio/lines" / v["file"])
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-6)
    target_rms = 0.075 if v["n"] in QUIET_LINES else 0.115
    gain = min(5.5, max(0.45, target_rms / rms))
    y = np.tanh(x * gain * 1.05) / 1.05
    f0 = int(round(v["f"] / FPS * SR))
    put(voice_buf, y, f0, 1.0)
    i0 = max(0, f0)
    i1 = min(N, f0 + len(y))
    if i1 > i0:
        voice_mask[i0:i1] = np.maximum(voice_mask[i0:i1], np.minimum(1.0, np.abs(y[:i1 - i0]) * 8.0))

# Smooth voice activity envelope for musical ducking (O(N) cumulative sum!)
duck_env = smooth_env(voice_mask, 0.24)
duck_gain = 1.0 - 0.48 * np.clip(duck_env, 0.0, 1.0)  # ducks music ~-5.5 dB during speech

# ---- 2. MUSIC (reused from grandma-soup, smooth crossfades + purposeful silences) ----
music_dir = root / "projects/grandma-soup/audio/music"
music_cache = {}
music_buf = np.zeros(N, np.float32)

for seg in cues["music"]:
    tr = seg["track"]
    if tr not in music_cache:
        m = load_audio(music_dir / f"{tr}.mp3")
        # Normalize each music track to consistent baseline RMS before applying gain_db
        m_rms = float(np.sqrt(np.mean(m ** 2)) + 1e-6)
        music_cache[tr] = m * (0.11 / m_rms)
    src = music_cache[tr]
    i0 = max(0, int(round(seg["f0"] / FPS * SR)))
    i1 = min(N, int(round(seg["f1"] / FPS * SR)))
    L = i1 - i0
    if L <= 0:
        continue
    # Seamless loop with 0.35s crossfade if segment exceeds track length
    xf = min(int(0.35 * SR), len(src) // 4)
    if L <= len(src):
        clip = src[:L].copy()
    else:
        clip = np.zeros(L, np.float32)
        pos = 0
        while pos < L:
            chunk = src[:min(len(src), L - pos)].copy()
            if pos > 0 and xf > 0 and len(chunk) > xf:
                chunk[:xf] *= np.linspace(0, 1, xf, dtype=np.float32)
            put(clip, chunk, pos, 1.0)
            pos += max(1, len(src) - xf)
    fi = min(int(seg.get("fade_in", 0.2) * SR), L // 3)
    fo = min(int(seg.get("fade_out", 0.25) * SR), L // 3)
    if fi > 0:
        clip[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 0:
        clip[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    put(music_buf, clip, i0, db(seg.get("gain_db", -12.5)))

music_buf *= duck_gain

# ---- 3. SOUND EFFECTS (studio sfx/ library + synthesized physical impacts) ----
sfx_dir = root / "sfx"
sfx_cache = dict(SYNTH)
sfx_buf = np.zeros(N, np.float32)

for c in cues["sfx"]:
    name = c["name"]
    if name not in sfx_cache:
        p = sfx_dir / f"{name}.wav"
        if not p.exists():
            print(f"WARNING: missing SFX {p}, skipping")
            continue
        sfx_cache[name] = load_audio(p)
    x = sfx_cache[name]
    f0 = int(round(c["f"] / FPS * SR))
    # Cap long riser_burst cleanly so it peaks sharply without muddying subsequent speech
    if name == "riser_burst":
        # Peak of riser_burst is near the end (~1.55s); align peak near f0!
        lead = int(1.35 * SR)
        put(sfx_buf, x, f0 - lead, db(c.get("gain", 0.0)) * 0.42)
    elif name == "riser":
        lead = int(1.1 * SR)
        put(sfx_buf, x, f0 - lead, db(c.get("gain", 0.0)) * 0.35)
    elif name == "crowd_cheer":
        y = x[:min(len(x), int(2.0 * SR))].copy()
        y[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR), dtype=np.float32)
        put(sfx_buf, y, f0, db(c.get("gain", 0.0)) * 0.45)
    else:
        put(sfx_buf, x, f0, db(c.get("gain", 0.0)) * 0.55)

# ---- 4. MASTER MIX TO EXACT -14.0 LUFS / <= -1.2 dBTP (broadcast clean, zero overs!) ----
mix = voice_buf + music_buf + sfx_buf
rms_total = float(np.sqrt(np.mean(mix ** 2)) + 1e-6)
mix = np.tanh((mix * (0.16 / rms_total)) * 1.04) * 0.88

out_wav = root / "public/audio/secret-closet.wav"
tmp_wav = here / "audio/mix_raw.wav"
out_wav.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(tmp_wav), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1.0, 1.0) * 32767).astype(np.int16).tobytes())

# Two-pass EBU R128 loudnorm via imageio_ffmpeg -> exact -14.0 LUFS, TP -1.2 dBTP!
p1 = subprocess.run(
    [FFMPEG, "-v", "info", "-i", str(tmp_wav), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
    capture_output=True, text=True,
)
js_txt = p1.stderr[p1.stderr.rfind("{"):p1.stderr.rfind("}") + 1]
st = json.loads(js_txt)
af2 = (
    f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:"
    f"measured_I={st['input_i']}:measured_LRA={st['input_lra']}:"
    f"measured_TP={st['input_tp']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
)
subprocess.run(
    [FFMPEG, "-v", "error", "-y", "-i", str(tmp_wav), "-af", af2, "-ac", "1", "-ar", str(SR), str(out_wav)],
    check=True,
)
tmp_wav.unlink(missing_ok=True)

probe = subprocess.run(
    [FFMPEG, "-v", "info", "-i", str(out_wav), "-af", "loudnorm=print_format=summary", "-f", "null", "-"],
    capture_output=True, text=True,
)
lufs = [ln.strip() for ln in probe.stderr.splitlines() if "Input Integrated:" in ln or "Input True Peak:" in ln]
print(f"Wrote {out_wav} ({N / SR:.2f} s)")
for ln in lufs:
    print(" ", ln)
