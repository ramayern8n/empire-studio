"""Empire Studios — Frame-Accurate Stereo Cinema Audio Mix for `speed_door_slam` (12.60 s @ 48 kHz).
Zero ElevenLabs credits! Also generates & saves permanent reusable viral meme WAVs into `empire-studio/sfx/`:
  - `meme_vine_boom.wav`  (punchy iconic Vine Boom!)
  - `meme_metal_pipe.wav` (iconic resonant steel Metal Pipe clang!)
Layered frame-exact with our studio SFX library + 0.18 s dead silence before the 10-ton vault door climax!
"""
import math
import subprocess
from pathlib import Path
import numpy as np

STUDIO_SFX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_door_slam")
OUT_WAV = PROJ_DIR / "speed_door_slam_3d_audio.wav"

SR = 48000
DUR = 378.0 / 30.0  # 12.60 s exact match to 378 frames @ 30 fps!
N = int(round(DUR * SR))


def save_mono_wav(path: Path, sig: np.ndarray):
    s = sig.astype(np.float32)
    pk = float(np.max(np.abs(s))) if len(s) else 0.0
    if pk > 1e-5:
        s = s / pk * 0.94
    pcm = np.clip(s * 32767.0, -32767, 32767).astype(np.int16)
    tmp = path.with_suffix(".raw")
    tmp.write_bytes(pcm.tobytes())
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", str(tmp), str(path)],
        check=True,
    )
    tmp.unlink(missing_ok=True)


def synth_vine_boom(dur: float = 1.45) -> np.ndarray:
    """Iconic deep cinematic Vine Boom (sub-bass drop + punchy transient thump + warm saturation)."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    # Rapid pitch drop from 128 Hz down to deep 38 Hz sub rumble
    freq = 38.0 + 90.0 * np.exp(-t * 14.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 2.35)
    body = 0.55 * np.sin(2.0 * phase + 0.2) * np.exp(-t * 4.5)
    # Crisp low-mid chest punch transient in first 35 ms
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(n).astype(np.float32)
    # Simple low-pass via short moving average on punch burst
    k = 14
    lpn = np.convolve(noise, np.ones(k, dtype=np.float32) / k, mode="same")
    punch = lpn * np.exp(-t * 42.0) * 0.72
    sig = np.tanh((sub * 1.15 + body + punch) * 1.65)
    # Crisp 4 ms fade-in to avoid DC click
    fi = int(0.004 * SR)
    sig[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    sig[-int(0.06 * SR):] *= np.linspace(1.0, 0.0, int(0.06 * SR), dtype=np.float32)
    return (sig / (np.max(np.abs(sig)) + 1e-6)).astype(np.float32)


def synth_metal_pipe(dur: float = 1.90) -> np.ndarray:
    """Iconic hollow steel Metal Pipe Falling clang (inharmonic metallic modes + secondary clatter bounces!)."""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    # Real hollow steel pipe modal ratios (bright clanging ring!)
    modes = [
        (468.0, 1.00, 2.2),
        (892.0, 0.85, 2.6),
        (1347.0, 0.92, 3.1),
        (1985.0, 0.78, 3.6),
        (2640.0, 0.66, 4.2),
        (3415.0, 0.52, 5.0),
        (4290.0, 0.36, 6.2),
        (5620.0, 0.24, 7.5),
    ]
    out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(1337)
    # Main impact + 2 quick metallic bounce clatters (0.00 s, 0.16 s, 0.30 s)
    hits = [(0.00, 1.00), (0.155, 0.52), (0.295, 0.28)]
    for t0, amp in hits:
        i0 = int(t0 * SR)
        ln = n - i0
        if ln <= 0:
            continue
        tt = np.linspace(0.0, ln / SR, ln, dtype=np.float32)
        hit = np.zeros(ln, dtype=np.float32)
        for f_hz, w, dec in modes:
            # Slight metallic pitch shimmer
            detune = 1.0 + 0.002 * np.sin(2.0 * math.pi * 6.5 * tt)
            hit += w * np.sin(2.0 * math.pi * f_hz * detune * tt) * np.exp(-tt * dec)
        # Sharp bright steel impact crack (first 12 ms)
        crack = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 140.0) * 1.4
        hit = np.tanh((hit * 0.42 + crack) * 1.35) * amp
        out[i0:] += hit
    out[:int(0.002 * SR)] *= np.linspace(0.0, 1.0, int(0.002 * SR), dtype=np.float32)
    out[-int(0.08 * SR):] *= np.linspace(1.0, 0.0, int(0.08 * SR), dtype=np.float32)
    return (out / (np.max(np.abs(out)) + 1e-6)).astype(np.float32)


def synth_heavy_stomp(dur: float = 0.28, f0: float = 82.0, f1: float = 34.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    freq = f1 + (f0 - f1) * np.exp(-t * 18.0)
    ph = 2.0 * math.pi * np.cumsum(freq) / SR
    sig = np.sin(ph) * np.exp(-t * 9.5) + 0.35 * np.sin(2.0 * ph) * np.exp(-t * 15.0)
    return (np.tanh(sig * 1.5) / 1.0).astype(np.float32)


def synth_metal_clink(dur: float = 0.42) -> np.ndarray:
    """Crisp little steel wheel drop 'clink-tink' for S7 comedy beat!"""
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    s = np.zeros(n, dtype=np.float32)
    for t0, amp in ((0.0, 1.0), (0.11, 0.45)):
        i0 = int(t0 * SR)
        tt = np.linspace(0.0, (n - i0) / SR, n - i0, dtype=np.float32)
        s[i0:] += amp * (
            0.7 * np.sin(2 * math.pi * 1740.0 * tt) * np.exp(-tt * 14.0)
            + 0.5 * np.sin(2 * math.pi * 2890.0 * tt) * np.exp(-tt * 18.0)
            + 0.3 * np.sin(2 * math.pi * 4320.0 * tt) * np.exp(-tt * 24.0)
        )
    return (s / (np.max(np.abs(s)) + 1e-6)).astype(np.float32)


def load_wav(path: Path) -> np.ndarray:
    if not path.exists():
        print(f"[warn] missing sfx: {path}")
        return np.zeros(1, dtype=np.float32)
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    )
    arr = np.frombuffer(p.stdout, dtype=np.float32).copy()
    pk = float(np.max(np.abs(arr))) if len(arr) else 0.0
    if pk > 1e-5:
        arr /= pk
    return arr


def add_mono(buf: np.ndarray, sig: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0, max_dur: float = None, fade_in: float = 0.006, fade_out: float = 0.02, start_ofs: float = 0.0):
    if len(sig) == 0:
        return
    s = sig[int(start_ofs * SR):].copy()
    if max_dur is not None:
        s = s[:int(max_dur * SR)]
    if len(s) < 4:
        return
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


def build_mix():
    # 1. Save reusable viral meme WAVs permanently into empire-studio/sfx/!
    vine_path = STUDIO_SFX / "meme_vine_boom.wav"
    pipe_path = STUDIO_SFX / "meme_metal_pipe.wav"
    vine_sig = synth_vine_boom()
    pipe_sig = synth_metal_pipe()
    save_mono_wav(vine_path, vine_sig)
    save_mono_wav(pipe_path, pipe_sig)
    print(f"[audio] Saved reusable SFX: {vine_path.name}, {pipe_path.name}")

    buf = np.zeros((N, 2), dtype=np.float32)

    # Load free studio SFX library
    s_trans = load_wav(STUDIO_SFX / "transition.wav")
    s_creak = load_wav(STUDIO_SFX / "door_creak.wav")
    s_click = load_wav(STUDIO_SFX / "click.wav")
    s_pop_b = load_wav(STUDIO_SFX / "pop_b.wav")
    s_bell = load_wav(STUDIO_SFX / "bell_pop.wav")
    s_wshort = load_wav(STUDIO_SFX / "whoosh_short.wav")
    s_wair = load_wav(STUDIO_SFX / "whoosh_air.wav")
    s_rumble = load_wav(STUDIO_SFX / "rumble.wav")
    s_steps = load_wav(STUDIO_SFX / "meme_footsteps_run.wav")
    s_glass = load_wav(STUDIO_SFX / "glass_rattle.wav")
    s_shock = load_wav(STUDIO_SFX / "gen_shock_sting.wav")
    s_exp = load_wav(STUDIO_SFX / "explosion.wav")
    s_rburst = load_wav(STUDIO_SFX / "riser_burst.wav")
    s_kick = load_wav(STUDIO_SFX / "gen_supersonic_kick_boom.wav")
    s_smack = load_wav(STUDIO_SFX / "gen_flipflop_smack.wav")
    s_rock = load_wav(STUDIO_SFX / "rockslide.wav")
    s_wow = load_wav(STUDIO_SFX / "meme_wow.wav")
    s_stomp = synth_heavy_stomp()
    s_clink = synth_metal_clink()

    # ==========================================================================
    # S1 (f=1..54 -> 0.00..1.80 s): Faithful Hallway Match — Speed beckons!
    # ==========================================================================
    add_mono(buf, s_trans, 0.00, gain=0.62, max_dur=0.55)
    add_mono(buf, s_creak, 0.28, gain=0.54, pan=-0.25, max_dur=0.72)
    add_mono(buf, s_wshort, 0.88, gain=0.45, pan=0.15)
    add_mono(buf, s_click, 1.32, gain=0.48, pan=-0.10)

    # ==========================================================================
    # S2 (f=55..111 -> 1.80..3.70 s): CaseOh Earthquake Sprint in Brick Kitchen!
    # ==========================================================================
    add_mono(buf, s_shock, 1.82, gain=0.58, max_dur=0.85)  # Comedic reveal sting!
    add_mono(buf, s_rumble, 1.82, gain=0.52, max_dur=1.86)
    add_mono(buf, s_steps, 1.92, gain=0.64, max_dur=0.82)
    add_mono(buf, s_steps, 2.74, gain=0.72, max_dur=0.85)
    add_mono(buf, s_glass, 2.08, gain=0.44, pan=0.30, max_dur=1.45)  # Framed painting & hallway rattling!
    for t_st in (1.98, 2.38, 2.78, 3.16, 3.52):
        add_mono(buf, s_stomp, t_st, gain=0.84, pan=0.0)

    # ==========================================================================
    # S3 (f=112..150 -> 3.70..5.00 s): Speed Tight Close-Up — VINE BOOM SIDE-EYE!
    # ==========================================================================
    add_mono(buf, s_rumble, 3.70, gain=0.28, max_dur=0.35, fade_out=0.04)
    # f=122 (4.03 s): DEAD-ON VINE BOOM on Speed's iconic side-eye snap!
    add_mono(buf, vine_sig, 4.03, gain=0.98, pan=0.0, max_dur=0.72)
    # f=137 (4.53 s): Evil genius idea pop + quick whoosh!
    add_mono(buf, s_pop_b, 4.53, gain=0.76, pan=-0.10)
    add_mono(buf, s_wshort, 4.80, gain=0.58, pan=0.15)

    # ==========================================================================
    # S4 (f=151..204 -> 5.00..6.80 s): 10-TON TITANIUM VAULT DOOR SLAM & LOCK!
    # ==========================================================================
    add_mono(buf, s_wair, 5.02, gain=0.78, max_dur=0.46)  # Giant steel door dropping from above!
    # f=164 (5.43 s): MASSIVE METALLIC SLAM into the doorway!
    add_mono(buf, s_exp, 5.43, gain=0.86, max_dur=0.55)
    add_mono(buf, pipe_sig, 5.44, gain=0.58, pan=-0.10, max_dur=0.85)
    add_mono(buf, s_stomp, 5.43, gain=0.88)
    # f=166..184 (5.50..6.10 s): Chrome wheel spinning & heavy bolts clicking locked!
    for t_ck in (5.56, 5.72, 5.88, 6.04):
        add_mono(buf, s_click, t_ck, gain=0.68, pan=-0.18)
    # f=185 (6.13 s): Smug gleam bell_pop!
    add_mono(buf, s_bell, 6.16, gain=0.74, pan=0.15)

    # ==========================================================================
    # S5 (f=205..240 -> 6.80..8.00 s): FULL-SPEED CHARGE -> 0.18 s DEAD SILENCE!
    # ==========================================================================
    # S5A (6.80..7.73 s): Accelerating sprint + riser_burst cutting COLD at 7.77 s!
    add_mono(buf, s_steps, 6.80, gain=0.76, max_dur=0.82)
    add_mono(buf, s_rburst, 6.80, gain=0.68, max_dur=0.96, start_ofs=1.20, fade_out=0.025)
    for t_st in (6.92, 7.18, 7.44, 7.66):
        add_mono(buf, s_stomp, t_st, gain=0.76, max_dur=0.12)
    # 7.77 s .. 8.00 s (f=234..240): PURE 0.23 s COMEDIC DEAD SILENCE ON CASEOH'S DEADPAN FACE!

    # ==========================================================================
    # S6 (f=241..309 -> 8.00..10.30 s): CLIMAX — METAL PIPE + SUPERSONIC BOOM!
    # ==========================================================================
    # f=241 (8.00 s): CaseOh obliterates the 10-ton titanium door!
    add_mono(buf, s_kick, 8.00, gain=1.00, max_dur=0.90)
    add_mono(buf, pipe_sig, 8.01, gain=0.96, pan=-0.15, max_dur=1.65)  # ICONIC METAL PIPE CLANG!
    add_mono(buf, vine_sig, 8.00, gain=0.72, max_dur=0.80)
    add_mono(buf, s_wair, 8.16, gain=0.75, pan=0.25, max_dur=0.65)
    # f=277 (9.20 s): Secondary stair crash + flying cardboard boxes!
    add_mono(buf, s_smack, 9.18, gain=0.88, pan=-0.20, max_dur=0.72)
    add_mono(buf, s_rock, 9.20, gain=0.68, pan=0.25, max_dur=0.82)

    # ==========================================================================
    # S7 (f=310..378 -> 10.30..12.60 s): HELD FINAL REACTION (2.30 s)!
    # ==========================================================================
    # f=315..345 (10.46..11.46 s): Loose chrome vault wheel squeaking slowly beside Speed's cheek
    add_mono(buf, s_creak, 10.48, gain=0.46, pan=-0.30, max_dur=0.92)
    # f=347 (11.53 s): Wheel pops off & drops with tiny metallic clink!
    add_mono(buf, s_clink, 11.52, gain=0.74, pan=-0.25)
    # f=353 (11.73 s): Final legendary deadpan speedSideEye -> VINE BOOM + WOW!
    add_mono(buf, vine_sig, 11.73, gain=0.92, pan=0.0, max_dur=0.82)
    add_mono(buf, s_wow, 11.88, gain=0.72, pan=0.10, max_dur=0.65)

    # Soft-clip master limiter & normalize cleanly to -1.5 dBFS
    buf = np.tanh(buf * 0.90) * 0.94
    pcm = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)

    raw_path = PROJ_DIR / "_tmp_mix.raw"
    raw_path.write_bytes(pcm.tobytes())
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", str(raw_path), str(OUT_WAV)],
        check=True,
    )
    raw_path.unlink(missing_ok=True)
    print(f"[audio] Saved stereo master mix: {OUT_WAV} ({DUR:.2f} s)")


if __name__ == "__main__":
    build_mix()
