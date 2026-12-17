"""Empire Cinema 2.5 — 48 kHz Stereo Audio Mix for `speed_robot_backflip` (0 ElevenLabs Credits!)
Exact frame-synced timeline (372 frames = 12.40 s @ 30 fps):
  - S1 (0.00-1.60s): transition cut + subtle arena ambience + VINE BOOM at f=26 (0.87s) on Speed's side-eye!
  - S2 (1.60-3.70s): quick whoosh + double dog_bark (f=56, 61) + jump whoosh_air (f=74) + clean landing thud + bell_pop (f=95)!
  - S3 (3.70-5.00s): sci-fi visor scan sweep (f=112) + 999% OVERDRIVE crimson power-up + steam hiss + gen_shock_sting (f=127)!
  - S4 (5.00-7.60s): 0.15s DEAD SILENCE (f=151..155 = 5.00-5.17s!) -> accelerating supersonic backflip turbine + riser_burst + truss sparks/glass_rattle!
  - S5 (7.60-9.70s): meteor drop whoosh (f=233) -> MEGATON IMPACT at f=244 (8.13s): gen_supersonic_kick_boom + gen_stadium_siuuu_roar + sub explosion + metallic chain-link fence slam (f=262)!
  - S6 (9.70-10.40s): crowd_cheer + meme_cool_beat_drop triumphant sting as BOT #7 takes the crown!
  - S7 (10.40-12.40s): quiet arena echo + chain-link slide squeak + tiny pop_soft (confetti on nose f=350) + final VINE BOOM & meme_wow (f=352)!
"""
import math
import wave
from pathlib import Path
import numpy as np

SR = 48000
FPS = 30.0
TOTAL_FRAMES = 372
DUR = TOTAL_FRAMES / FPS  # 12.40 s
N_SAMPLES = int(round(DUR * SR))

SFX_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio\sfx")
PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip")
OUT_WAV = PROJ_DIR / "audio" / "roblox_audio.wav"


def read_wav_stereo(path: Path) -> np.ndarray:
    """Read any PCM WAV (16/24-bit, mono/stereo) resampled linearly to 48 kHz float32 stereo (N, 2)."""
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        fr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        ints = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        ints = np.where(ints >= 0x800000, ints - 0x1000000, ints)
        data = ints.astype(np.float32) / 8388608.0
    else:
        raise ValueError(f"Unsupported sample width {sw} in {path}")
    data = data.reshape(-1, ch)
    if ch == 1:
        data = np.repeat(data, 2, axis=1)
    elif ch > 2:
        data = data[:, :2]
    if fr != SR:
        new_n = int(round(len(data) * SR / fr))
        x_old = np.linspace(0.0, 1.0, len(data), endpoint=False)
        x_new = np.linspace(0.0, 1.0, new_n, endpoint=False)
        out = np.zeros((new_n, 2), dtype=np.float32)
        out[:, 0] = np.interp(x_new, x_old, data[:, 0])
        out[:, 1] = np.interp(x_new, x_old, data[:, 1])
        data = out
    return data


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def place(mix: np.ndarray, sig: np.ndarray, t_sec: float, gain_db: float = 0.0,
          pan: float = 0.0, trim_dur: float = None, fade_in: float = 0.005, fade_out: float = 0.015,
          pitch: float = 1.0):
    if sig.ndim == 1:
        sig = np.stack([sig, sig], axis=1)
    if abs(pitch - 1.0) > 1e-3:
        new_n = max(16, int(round(len(sig) / pitch)))
        xo = np.linspace(0, 1, len(sig), endpoint=False)
        xn = np.linspace(0, 1, new_n, endpoint=False)
        sig = np.stack([np.interp(xn, xo, sig[:, 0]), np.interp(xn, xo, sig[:, 1])], axis=1).astype(np.float32)
    if trim_dur is not None:
        sig = sig[:int(round(trim_dur * SR))].copy()
    else:
        sig = sig.copy()

    n = len(sig)
    if n == 0:
        return
    fi = min(n // 2, int(round(fade_in * SR)))
    fo = min(n // 2, int(round(fade_out * SR)))
    if fi > 1:
        sig[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        sig[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # Constant-power stereo pan (-1=L, 0=C, +1=R)
    ang = (pan + 1.0) * 0.25 * math.pi
    g = db_to_lin(gain_db)
    sig[:, 0] *= g * math.cos(ang) * math.sqrt(2.0)
    sig[:, 1] *= g * math.sin(ang) * math.sqrt(2.0)

    i0 = int(round(t_sec * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    i1 = min(len(mix), i0 + len(sig))
    if i1 > i0:
        mix[i0:i1] += sig[:i1 - i0]


def place_sfx(mix, name: str, t_sec: float, gain_db: float = 0.0, pan: float = 0.0,
              trim_dur: float = None, fade_in: float = 0.005, fade_out: float = 0.02, pitch: float = 1.0):
    p = SFX_DIR / f"{name}.wav"
    if not p.exists():
        print(f"[WARN] Missing SFX: {p}")
        return
    sig = read_wav_stereo(p)
    place(mix, sig, t_sec, gain_db=gain_db, pan=pan, trim_dur=trim_dur, fade_in=fade_in, fade_out=fade_out, pitch=pitch)


# ==============================================================================
# 48 kHz NUMPY SCI-FI ROBOTIC & METALLIC SYNTHESIS (0 CREDITS!)
# ==============================================================================
def synth_visor_scan(dur=0.45):
    t = np.linspace(0, dur, int(dur * SR), endpoint=False, dtype=np.float32)
    f_sweep = 720.0 + 1400.0 * (t / dur) + 180.0 * np.sin(2.0 * np.pi * 22.0 * t)
    ph = 2.0 * np.pi * np.cumsum(f_sweep) / SR
    sig = 0.28 * np.sin(ph) + 0.12 * np.sin(2.0 * ph)
    env = np.sin(np.pi * t / dur) ** 0.6
    out = np.stack([sig * env, sig * env * (0.85 + 0.15 * np.sin(2 * np.pi * 6 * t))], axis=1)
    return out.astype(np.float32)


def synth_overdrive_alarm(dur=0.72):
    """Deep cyber power-up bass surge + dual high-tech alert chirps for 999% OVERDRIVE!"""
    t = np.linspace(0, dur, int(dur * SR), endpoint=False, dtype=np.float32)
    # Rising sub-synth power surge
    f_sub = 55.0 + 115.0 * (t / dur) ** 1.6
    ph_sub = 2.0 * np.pi * np.cumsum(f_sub) / SR
    sub = 0.55 * np.tanh(1.8 * np.sin(ph_sub))
    # Two sharp futuristic warning beeps (1320 Hz -> 1760 Hz)
    beep = np.zeros_like(t)
    for b0, freq in ((0.02, 1320.0), (0.20, 1760.0), (0.38, 2200.0)):
        m = (t >= b0) & (t < b0 + 0.11)
        lt = t[m] - b0
        beep[m] = 0.25 * np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 14.0)
    mono = (sub * np.minimum(1.0, t / 0.06) + beep) * np.minimum(1.0, (dur - t) / 0.08)
    return np.stack([mono, mono], axis=1).astype(np.float32)


def synth_supersonic_turbine(dur=2.40):
    """Accelerating 1 -> 20 flips/sec robotic buzzsaw whoosh + plasma jet whine!"""
    t = np.linspace(0, dur, int(dur * SR), endpoint=False, dtype=np.float32)
    u = t / dur
    rng = np.random.default_rng(77)
    noise = rng.standard_normal(len(t)).astype(np.float32)
    # Simple moving-average smooth for aerodynamic roar
    k = 14
    roar = np.convolve(noise, np.ones(k, dtype=np.float32) / k, mode="same")
    # Chopping rate climbs from 4 Hz to 28 Hz (supersonic backflip buzzsaw!)
    chop_freq = 4.0 + 26.0 * (u ** 1.7)
    chop_ph = 2.0 * np.pi * np.cumsum(chop_freq) / SR
    chop_l = 0.55 + 0.45 * np.sin(chop_ph)
    chop_r = 0.55 + 0.45 * np.sin(chop_ph + 1.1)  # stereo spinning width!
    # Jet turbine whine climbing 180 Hz -> 1450 Hz
    whine_f = 180.0 + 1280.0 * (u ** 2.1)
    whine_ph = 2.0 * np.pi * np.cumsum(whine_f) / SR
    whine = 0.22 * np.sin(whine_ph) + 0.10 * np.sin(2.0 * whine_ph)
    env = np.minimum(1.0, t / 0.12) * (0.45 + 0.65 * u) * np.minimum(1.0, (dur - t) / 0.08)
    left = (roar * 0.95 * chop_l + whine) * env
    right = (roar * 0.95 * chop_r + whine * 0.96) * env
    return np.stack([left, right], axis=1).astype(np.float32)


def synth_chainlink_slam(dur=0.65):
    """Metallic chain-link fence crash + vibrating steel wire ring when Speed slams into the cage!"""
    t = np.linspace(0, dur, int(dur * SR), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(109)
    # Low body thud (120 -> 42 Hz)
    f_thud = 42.0 + 85.0 * np.exp(-t * 28.0)
    thud = 0.65 * np.sin(2 * np.pi * np.cumsum(f_thud) / SR) * np.exp(-t * 14.0)
    # Metallic wire ring (inharmonic steel modes)
    ring = np.zeros_like(t)
    for fm, amp, dec in ((412.0, 0.22, 7.5), (685.0, 0.18, 9.0), (1140.0, 0.15, 11.0), (1920.0, 0.12, 13.0)):
        ring += amp * np.sin(2 * np.pi * fm * t + rng.uniform(0, 6.28)) * np.exp(-t * dec)
    # High metallic rattle burst
    rattle = rng.standard_normal(len(t)).astype(np.float32) * 0.28 * np.exp(-t * 9.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 42 * t))
    left = thud + ring + rattle
    right = thud + ring * 0.92 + rattle * 1.05
    return np.stack([left, right], axis=1).astype(np.float32)


def synth_shoe_thud(dur=0.18):
    t = np.linspace(0, dur, int(dur * SR), endpoint=False, dtype=np.float32)
    f = 48.0 + 110.0 * np.exp(-t * 36.0)
    s = 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22.0)
    return np.stack([s, s], axis=1).astype(np.float32)


def build_mix():
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float32)

    # Subtle arena crowd bed in S1-S3 (cuts completely for S4 dead silence!)
    place_sfx(mix, "crowd_cheer", 0.00, gain_db=-20.0, trim_dur=4.95, fade_in=0.05, fade_out=0.12)

    # S1 (f=1..48 | 0.00-1.60 s): Hard cut transition + VINE BOOM at f=26 (0.87s)!
    place_sfx(mix, "transition",     0.00, gain_db=-4.0, trim_dur=0.45)
    place_sfx(mix, "meme_vine_boom", 26 / FPS, gain_db=+1.5, pan=-0.12)

    # S2 (f=49..111 | 1.63-3.70 s): Double bark + 360 SIUUUU! jump & smug flex!
    place_sfx(mix, "whoosh_quick", 49 / FPS, gain_db=-5.0, pan=-0.2)
    place_sfx(mix, "dog_bark",     56 / FPS, gain_db=-2.0, pan=-0.15, pitch=1.12, trim_dur=0.22)
    place_sfx(mix, "dog_bark",     62 / FPS, gain_db=-1.5, pan=-0.10, pitch=1.18, trim_dur=0.24)
    place_sfx(mix, "whoosh_air",   74 / FPS, gain_db=-3.0, pan=-0.05, trim_dur=0.65, pitch=1.15)
    place(mix, synth_shoe_thud(),  94 / FPS, gain_db=-2.0, pan=-0.10)
    place_sfx(mix, "bell_pop",     96 / FPS, gain_db=-3.5, pan=-0.08, trim_dur=0.55)

    # S3 (f=112..150 | 3.73-5.00 s): Visor COPYING scan -> 999% OVERDRIVE + steam hiss!
    place_sfx(mix, "click",        112 / FPS, gain_db=-4.0, pan=0.18)
    place(mix, synth_visor_scan(0.46), 113 / FPS, gain_db=-4.5, pan=0.18)
    place_sfx(mix, "gen_shock_sting", 127 / FPS, gain_db=-5.5, pan=0.12, trim_dur=0.55)
    place(mix, synth_overdrive_alarm(0.75), 127 / FPS, gain_db=-3.0, pan=0.10)
    place_sfx(mix, "hiss",         129 / FPS, gain_db=-7.5, pan=0.15, trim_dur=0.68)

    # S4 (f=151..228 | 5.03-7.60 s):
    # *** 0.15 s PURE DEAD SILENCE at f=151..155 (5.00 - 5.17 s)! ***
    # Zero audio added between 5.00 s and 5.17 s (hard duck envelope below enforces pure silence!)
    place(mix, synth_supersonic_turbine(2.42), 156 / FPS, gain_db=-2.5, pan=0.05)
    place_sfx(mix, "riser_burst",  (229 / FPS) - 2.31, gain_db=-4.0, pan=0.0)
    place_sfx(mix, "glass_rattle", 194 / FPS, gain_db=-7.0, pan=0.12, trim_dur=1.15)
    place_sfx(mix, "crowd_panic",  172 / FPS, gain_db=-12.5, trim_dur=1.80)

    # S5 (f=229..291 | 7.63-9.70 s): Meteor drop -> MEGATON SIUUUU! IMPACT at f=244 (8.13 s)!
    place_sfx(mix, "whoosh_air",   233 / FPS, gain_db=-1.0, trim_dur=0.45, pitch=1.35)
    # Massive layered impact at f=244 (8.133 s)
    t_hit = 244 / FPS
    place_sfx(mix, "gen_supersonic_kick_boom", t_hit, gain_db=+2.0, pan=0.0)
    place_sfx(mix, "gen_stadium_siuuu_roar",   t_hit + 0.04, gain_db=+1.0, pan=0.0)
    place_sfx(mix, "explosion",    t_hit, gain_db=-4.5, trim_dur=1.20)
    # Speed slams into chain-link fence at f=261 (8.70 s)!
    place(mix, synth_chainlink_slam(0.68), 261 / FPS, gain_db=+0.5, pan=-0.35)

    # S6 (f=292..312 | 9.73-10.40 s): BOT #7 crown reveal!
    place_sfx(mix, "crowd_cheer",         282 / FPS, gain_db=-6.5, trim_dur=2.40)
    place_sfx(mix, "meme_cool_beat_drop", 292 / FPS, gain_db=-3.5, trim_dur=0.95)

    # S7 (f=313..372 | 10.43-12.40 s): Held 2.00 s comedy finale on Speed sliding down fence!
    place_sfx(mix, "door_creak",     316 / FPS, gain_db=-13.0, pan=-0.10, trim_dur=0.75, pitch=1.35)
    place_sfx(mix, "pop_soft",       349 / FPS, gain_db=-3.5,  pan=-0.05)  # golden confetti hits nose!
    place_sfx(mix, "meme_vine_boom", 352 / FPS, gain_db=+1.8,  pan=0.0)    # final devastated side-eye!
    place_sfx(mix, "meme_wow",       356 / FPS, gain_db=-3.0,  pan=0.15)

    # Enforce razor-clean 0.15 s DEAD SILENCE gate right before launch (5.00 s .. 5.165 s)!
    s0 = int(round(5.00 * SR))
    s1 = int(round(5.165 * SR))
    fade_n = int(round(0.015 * SR))
    mix[s0 - fade_n:s0] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
    mix[s0:s1] = 0.0

    # Soft cinema limiter so peak sits cleanly at -1.5 dBFS (no digital clipping, punchy Shorts loudness!)
    peak = float(np.max(np.abs(mix))) + 1e-9
    mix = mix / max(1.0, peak / 0.92)
    mix = np.tanh(mix * 1.18) / math.tanh(1.18) * 0.88

    OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(mix ** 2))) + 1e-9)
    print(f"[AUDIO MIX SAVED] {OUT_WAV} ({DUR:.2f} s, 48 kHz stereo, RMS {rms_db:.1f} dBFS)")


if __name__ == "__main__":
    build_mix()
