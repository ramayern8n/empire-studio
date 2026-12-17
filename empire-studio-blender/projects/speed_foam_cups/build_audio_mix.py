"""Empire Studios — Viral Meme-Packed Stereo Cinema Audio Mix for `speed_foam_cups` (12.60 s @ 48 kHz, 0 credits!).
Layers our studio's viral meme SFX pack (`meme_vine_boom`, `meme_parkour_beat`, `meme_tire_screech`, `meme_wow`,
`dog_bark` Speed Easter egg, `gen_stadium_siuuu_roar`, `gen_supersonic_kick_boom`, `gen_giant_inhale`,
`gen_shock_sting`, `gen_splash_dive`, `gen_fish_blub`) + clean NumPy comic slam & turbo leaf blower!
"""
import math
import subprocess
from pathlib import Path
import numpy as np

STUDIO_SFX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups")
SRC_CLIP = PROJ_DIR / "source_clip.mp4"
OUT_WAV = PROJ_DIR / "speed_foam_cups_3d_audio.wav"

SR = 48000
DUR = 378.0 / 30.0  # 12.60 s exact match to 378 frames @ 30 fps
N = int(round(DUR * SR))


def load_wav(path: Path, start_sec: float = None, dur_sec: float = None, speed_ratio: float = 1.0) -> np.ndarray:
    if not path.exists():
        print(f"[warn] missing sfx: {path}")
        return np.zeros(1, dtype=np.float32)
    cmd = ["ffmpeg", "-v", "error"]
    if start_sec is not None:
        cmd += ["-ss", f"{start_sec:.3f}"]
    cmd += ["-i", str(path)]
    if dur_sec is not None:
        cmd += ["-t", f"{dur_sec:.3f}"]
    if abs(speed_ratio - 1.0) > 0.01:
        cmd += ["-af", f"asetrate={int(SR * speed_ratio)},aresample={SR}"]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    arr = np.frombuffer(p.stdout, dtype=np.float32).copy()
    pk = float(np.max(np.abs(arr))) if len(arr) else 0.0
    if pk > 1e-5:
        arr /= pk
    return arr


def save_mono_wav(path: Path, sig: np.ndarray):
    s = np.clip(sig, -0.98, 0.98).astype(np.float32)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-",
         "-c:a", "pcm_s16le", str(path)],
        input=s.tobytes(), check=True,
    )


def add_mono(buf: np.ndarray, sig: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0, max_dur: float = None, fade_in: float = 0.005, fade_out: float = 0.02):
    if len(sig) == 0:
        return
    s = sig.copy()
    if max_dur is not None:
        s = s[:int(max_dur * SR)]
    fi = min(len(s) // 2, int(fade_in * SR))
    fo = min(len(s) // 2, int(fade_out * SR))
    if fi > 1:
        s[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 1:
        s[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    if i0 < 0:
        s = s[-i0:]
        i0 = 0
    end = min(N, i0 + len(s))
    seg = s[:end - i0] * gain
    gl = math.cos((pan + 1.0) * math.pi * 0.25)
    gr = math.sin((pan + 1.0) * math.pi * 0.25)
    buf[i0:end, 0] += seg * gl
    buf[i0:end, 1] += seg * gr


def synth_vine_boom(dur: float = 1.15) -> np.ndarray:
    """Iconic punchy viral Vine Boom (sharp knock + deep reverberant 92->32 Hz sub-bass drop)."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    freq = 32.0 + 62.0 * np.exp(-t * 9.5)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 2.8)
    harm = 0.45 * np.sin(2.0 * phase) * np.exp(-t * 5.8)
    knock = 0.72 * np.sin(2.0 * math.pi * 160.0 * t) * np.exp(-t * 36.0)
    rng = np.random.default_rng(42)
    thump_noise = 0.28 * rng.standard_normal(n).astype(np.float32) * np.exp(-t * 42.0)
    sig = np.tanh((sub + harm + knock + thump_noise) * 1.85)
    att = int(0.002 * SR)
    sig[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_bass_boost_impact(dur: float = 1.05) -> np.ndarray:
    """Meme-style bass-boosted distorted comic shock slam (hard metallic fridge thud + saturated brassy drop)."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    f = 42.0 + 130.0 * np.exp(-t * 14.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    # Rich brassy/distorted meme sting harmonics
    raw = (np.sin(ph) + 0.65 * np.sin(2 * ph) + 0.45 * np.sin(3 * ph) + 0.30 * np.sin(5 * ph)) * np.exp(-t * 3.4)
    # Metallic fridge clang overtone
    clang = 0.35 * np.sin(2 * math.pi * 310.0 * t) * np.exp(-t * 18.0)
    sig = np.tanh((raw + clang) * 2.4)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_leaf_blower(dur: float = 3.25) -> np.ndarray:
    """Realistic electric turbo leaf blower turbine whine + pressurized air rush."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    ramp = np.minimum(1.0, t / 0.60) ** 1.1
    f_turb = 215.0 + 440.0 * ramp + 120.0 * (t / dur) ** 2
    ph = 2.0 * math.pi * np.cumsum(f_turb) / SR
    whine = (0.48 * np.sin(ph) + 0.25 * np.sin(2.0 * ph) + 0.14 * np.sin(3.0 * ph))
    rng = np.random.default_rng(77)
    raw = rng.standard_normal(n).astype(np.float32)
    kernel = np.ones(14, dtype=np.float32) / 14.0
    wind = np.convolve(raw, kernel, mode="same")
    sig = (0.55 * whine + 0.65 * wind) * (0.25 + 0.75 * ramp)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_table_slam(dur: float = 0.45) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    f = 48.0 + 95.0 * np.exp(-t * 28.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 9.5)
    rng = np.random.default_rng(11)
    slap = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 38.0)
    sig = np.tanh((body + 0.48 * slap) * 1.55)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_sparkle_chime(dur: float = 0.65) -> np.ndarray:
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)
    for idx, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):
        st = int(idx * 0.052 * SR)
        ln = min(n - st, int(0.38 * SR))
        if ln <= 0:
            continue
        t = np.linspace(0.0, ln / SR, ln, dtype=np.float32)
        env = np.exp(-t * 9.0) * np.minimum(1.0, t / 0.008)
        out[st:st + ln] += 0.35 * (np.sin(2 * math.pi * f * t) + 0.3 * np.sin(4 * math.pi * f * t)) * env
    return (out / (np.max(np.abs(out)) + 1e-6)).astype(np.float32)


def build_mix():
    buf = np.zeros((N, 2), dtype=np.float32)

    # Save crisp permanent Vine Boom to studio library
    vine_boom = synth_vine_boom(1.15)
    save_mono_wav(STUDIO_SFX / "meme_vine_boom.wav", vine_boom)

    # Load full viral meme & foley library (0 credits!)
    sfx_trans = load_wav(STUDIO_SFX / "transition.wav")
    sfx_blub = load_wav(STUDIO_SFX / "gen_fish_blub.wav")
    sfx_whoosh_q = load_wav(STUDIO_SFX / "whoosh_quick.wav")
    sfx_whoosh_a = load_wav(STUDIO_SFX / "whoosh_air.wav")
    sfx_bell = load_wav(STUDIO_SFX / "bell_pop.wav")
    sfx_click = load_wav(STUDIO_SFX / "click.wav")
    sfx_pop_s = load_wav(STUDIO_SFX / "pop_soft.wav")
    sfx_pump = load_wav(STUDIO_SFX / "gen_balloon_pump_strain.wav")
    sfx_rumble = load_wav(STUDIO_SFX / "rumble.wav")
    sfx_rattle = load_wav(STUDIO_SFX / "glass_rattle.wav")
    sfx_riser_b = load_wav(STUDIO_SFX / "riser_burst.wav")
    sfx_inhale = load_wav(STUDIO_SFX / "gen_giant_inhale.wav")
    sfx_shock = load_wav(STUDIO_SFX / "gen_shock_sting.wav")
    sfx_siuuu = load_wav(STUDIO_SFX / "gen_stadium_siuuu_roar.wav")
    sfx_boom = load_wav(STUDIO_SFX / "gen_supersonic_kick_boom.wav")
    sfx_hiss = load_wav(STUDIO_SFX / "hiss.wav")
    sfx_splash = load_wav(STUDIO_SFX / "gen_splash_dive.wav")
    sfx_wow = load_wav(STUDIO_SFX / "meme_wow.wav")
    sfx_screech = load_wav(STUDIO_SFX / "meme_tire_screech.wav")
    sfx_beat = load_wav(STUDIO_SFX / "meme_parkour_beat.wav")
    sfx_bark = load_wav(STUDIO_SFX / "dog_bark.wav")
    sfx_cool_drop = load_wav(STUDIO_SFX / "meme_cool_beat_drop.wav")

    # Optional future drop-in for user's FAHHH! mp3/wav
    fahhh_path = STUDIO_SFX / "meme_fahhh.wav"
    sfx_fahhh = load_wav(fahhh_path) if fahhh_path.exists() else None

    # Sample tiny hilarious "suu..." from hook-2.mp4 Cup 2 (2.22..2.86 s, pitched slightly higher for comedy!)
    tiny_suu = load_wav(SRC_CLIP, start_sec=2.22, dur_sec=0.64, speed_ratio=1.22)

    # === S1 (0.00..2.10 s | f=1..63): Weak straw puff "suu..." -> VINE BOOM on Speed's deadpan side-eye! ===
    add_mono(buf, sfx_trans, 0.00, gain=0.22, max_dur=0.40)
    add_mono(buf, tiny_suu, 0.25, gain=0.68, pan=-0.12)
    add_mono(buf, sfx_blub, 0.80, gain=0.48, pan=-0.10)
    # f=40 (1.33 s): HUGE VIRAL VINE BOOM on side-eye snap!
    add_mono(buf, vine_boom, 1.32, gain=1.00, pan=0.0)

    # === S2 (2.10..4.30 s | f=64..129): Upbeat meme energy kicks in -> SLAM Giant #7 Mug -> Speed Bark + Leaf Blower! ===
    # Low upbeat comedic rhythm bed under S2..S4 that cuts COLD on 7.00 s silence!
    add_mono(buf, sfx_beat, 2.25, gain=0.22, pan=0.0, max_dur=2.05)
    add_mono(buf, sfx_beat, 4.30, gain=0.26, pan=0.0, max_dur=2.68, fade_out=0.02)

    add_mono(buf, sfx_whoosh_q, 2.13, gain=0.58, pan=-0.45)
    # f=80 (2.66 s): Giant #7 Mega Mug SLAMS onto table!
    add_mono(buf, synth_table_slam(), 2.65, gain=0.95, pan=0.0)
    add_mono(buf, sfx_bell, 2.72, gain=0.52, pan=0.10, max_dur=0.65)
    # f=95 (3.16 s): Hoist Red Turbo Leaf Blower + iconic Speed hype BARK Easter egg + MAX switch!
    add_mono(buf, sfx_whoosh_a, 3.16, gain=0.48, pan=0.35, max_dur=0.50)
    add_mono(buf, sfx_bark, 3.38, gain=0.46, pan=-0.05)
    add_mono(buf, sfx_click, 3.68, gain=0.72, pan=0.18)
    add_mono(buf, sfx_pump, 3.74, gain=0.56, pan=0.15)

    # === S3 & S4 (4.30..7.00 s | f=130..210): MAX Leaf Blower roar + table rattle + riser peaking at 7.00 s! ===
    blower_sig = synth_leaf_blower(3.22)
    add_mono(buf, blower_sig, 3.76, gain=0.54, pan=0.10, max_dur=3.20, fade_out=0.02)
    add_mono(buf, sfx_rumble, 4.35, gain=0.48, pan=0.0, max_dur=2.62, fade_out=0.02)
    add_mono(buf, sfx_rattle, 4.75, gain=0.42, pan=-0.20, max_dur=2.22, fade_out=0.02)
    # riser_burst (2.31 s) peaks DEAD ON 7.00 s (f=211)!
    add_mono(buf, sfx_riser_b, 4.69, gain=0.66, pan=0.0, max_dur=2.30, fade_out=0.02)
    # f=187 (6.23 s): Starry-eyed anime hype sparkle!
    add_mono(buf, synth_sparkle_chime(), 6.23, gain=0.48, pan=0.0)

    # === S5 (7.00..7.60 s | f=211..228): 0.18 s PURE DEAD SILENCE -> SCREECH + GIANT INHALE & EYE LOCK! ===
    buf[int(7.00 * SR):int(7.18 * SR), :] = 0.0
    add_mono(buf, sfx_screech, 7.18, gain=0.44, pan=0.0, max_dur=0.22, fade_out=0.03)
    add_mono(buf, sfx_inhale, 7.20, gain=0.96, pan=0.0, max_dur=0.42, fade_out=0.02)
    add_mono(buf, sfx_shock, 7.24, gain=0.38, pan=0.0, max_dur=0.36, fade_out=0.03)

    # === S6 (7.60..10.20 s | f=229..306): NUCLEAR SIUUU FOAM CANNON BLAST + FRIDGE SPLAT SLAM! ===
    add_mono(buf, sfx_boom, 7.62, gain=0.98, pan=0.0)
    add_mono(buf, sfx_siuuu, 7.66, gain=0.95, pan=0.0)
    add_mono(buf, sfx_hiss, 7.66, gain=0.52, pan=0.15, max_dur=1.42)
    # f=274 (9.13 s): Speed SMASHES flat into the stainless-steel fridge!
    add_mono(buf, sfx_splash, 9.12, gain=0.98, pan=0.0)
    if sfx_fahhh is not None:
        add_mono(buf, sfx_fahhh, 9.12, gain=1.00, pan=0.0)
    else:
        add_mono(buf, synth_bass_boost_impact(), 9.12, gain=0.92, pan=0.0)
        add_mono(buf, vine_boom, 9.15, gain=0.65, pan=0.0)

    # === S7 (10.20..12.60 s | f=307..378): HELD 2.40 s REACTION — drip, nose bubble pop "suu...", meme "Wow!" ===
    add_mono(buf, sfx_pop_s, 10.72, gain=0.28, pan=0.25)
    # f=350 (11.66 s): Nose bubble pops -> tiny pathetic "suu..." -> iconic meme "Wow!" + micro Vine Boom punch!
    add_mono(buf, sfx_blub, 11.62, gain=0.68, pan=0.05)
    add_mono(buf, tiny_suu, 11.72, gain=0.58, pan=0.0, max_dur=0.45)
    add_mono(buf, sfx_wow, 11.98, gain=0.78, pan=0.0, max_dur=0.58)
    add_mono(buf, sfx_cool_drop, 12.15, gain=0.24, pan=0.0, max_dur=0.44, fade_in=0.03)

    # Crisp punchy mastering near -13.5 LUFS
    pk = float(np.max(np.abs(buf)))
    if pk > 0.92:
        buf = np.tanh(buf / pk * 1.15) * 0.88

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
         "-af", "alimiter=limit=0.86:attack=3:release=50",
         "-c:a", "pcm_s16le", str(OUT_WAV)],
        input=buf.astype(np.float32).tobytes(), check=True,
    )
    print(f"[DONE] Built viral meme-packed 48 kHz stereo mix: {OUT_WAV} ({DUR:.2f} s)")


if __name__ == "__main__":
    build_mix()
