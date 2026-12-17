"""Empire Cinema 2.5 — PLAYER 2 Episode 1 (HALF 1: Blocks 1-4)
Cinema 48kHz Stereo Audio Mixer, Smart Silence Trimmer, Dynamic Music/SFX Designer,
Master Frame-Accurate Timeline Exporter (`half1_timeline.json`), & 3-Stage Lip-Sync (`lipsync_b1..b4.json`).
"""
import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np

ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos")
STUDIO_BLENDER = ROOT / "empire-studio-blender"
EP1_DIR = STUDIO_BLENDER / "projects" / "player2_ep1"
AUDIO_DIR = EP1_DIR / "audio"
LINES_DIR = AUDIO_DIR / "lines"
PROC_DIR = AUDIO_DIR / "_proc"
PROC_DIR.mkdir(parents=True, exist_ok=True)

SFX_A = STUDIO_BLENDER / "sfx"
SFX_B = ROOT / "empire-studio" / "sfx"
MUSIC_NEW = STUDIO_BLENDER / "sfx" / "music"
MUSIC_OLD = ROOT / "empire-studio" / "projects" / "grandma-soup" / "audio" / "music"

SR = 48000
FPS = 30


def get_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def find_sfx(name: str) -> Path | None:
    for d in (SFX_A, SFX_B):
        p = d / name
        if p.exists():
            return p
    return None


def find_music(name: str) -> Path | None:
    for d in (MUSIC_NEW, MUSIC_OLD):
        p = d / name
        if p.exists():
            return p
    return None


def read_wav_array(path: Path, channels: int = 1) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if channels == 2:
        return arr.reshape(-1, 2)
    return arr


def load_audio(path: Path, channels: int = 1, af: str | None = None, cache_name: str | None = None) -> np.ndarray:
    out_wav = PROC_DIR / (cache_name or f"_tmp_{path.stem}_{channels}ch.wav")
    cmd = [get_ffmpeg(), "-y", "-i", str(path)]
    if af:
        cmd += ["-af", af]
    cmd += ["-ac", str(channels), "-ar", str(SR), "-sample_fmt", "s16", str(out_wav)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    arr = read_wav_array(out_wav, channels=channels)
    if not cache_name:
        out_wav.unlink(missing_ok=True)
    return arr


def trim_edges(x: np.ndarray, thresh: float = 0.012, pad_s: float = 0.04) -> np.ndarray:
    """Trim leading and trailing silence cleanly while preserving internal phrasing."""
    mag = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), axis=-1)
    idx = np.where(mag > thresh)[0]
    if len(idx) < 200:
        return x
    pad = int(pad_s * SR)
    i0 = max(0, int(idx[0]) - pad)
    i1 = min(len(x), int(idx[-1]) + pad)
    y = x[i0:i1].copy()
    # Micro 6ms fade-in/out to prevent clicks
    f = min(int(0.006 * SR), len(y) // 4)
    if f > 4:
        ramp = np.linspace(0.0, 1.0, f, dtype=np.float32)
        if y.ndim == 2:
            ramp = ramp[:, None]
        y[:f] *= ramp
        y[-f:] *= ramp[::-1]
    return y


def normalize_rms(x: np.ndarray, target_rms: float = 0.148, peak_cap: float = 0.88) -> np.ndarray:
    mag = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), axis=-1)
    active = x[mag > 0.012]
    rms = float(np.sqrt(np.mean(active * active))) if len(active) > 100 else float(np.sqrt(np.mean(x * x)) + 1e-6)
    g = target_rms / max(rms, 1e-5)
    y = x * g
    pk = float(np.max(np.abs(y))) + 1e-6
    if pk > peak_cap:
        y = y * (peak_cap / pk)
    return y.astype(np.float32)


def add_at_stereo(mix_st: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0):
    i0 = int(t_sec * SR)
    if i0 < 0:
        clip = clip[-i0:]
        i0 = 0
    if i0 >= len(mix_st) or len(clip) == 0:
        return
    if clip.ndim == 1:
        # Equal-power pan (-1..+1)
        ang = (pan + 1.0) * 0.25 * math.pi
        clip_st = np.stack([clip * math.cos(ang) * 1.414, clip * math.sin(ang) * 1.414], axis=-1)
    else:
        clip_st = clip
    i1 = min(len(mix_st), i0 + len(clip_st))
    if i1 <= i0:
        return
    mix_st[i0:i1] += clip_st[: i1 - i0] * gain


def add_music_segment(bed_st: np.ndarray, music_name: str, t_start: float, t_end: float,
                      gain: float = 0.22, fade_in: float = 0.4, fade_out: float = 0.6,
                      offset_s: float = 0.0):
    p = find_music(music_name)
    if not p:
        print(f"[warn] missing music: {music_name}")
        return
    arr = load_audio(p, channels=2, cache_name=f"_mus_{p.stem}.wav")
    # Normalize music bed baseline RMS so all tracks sit consistently under voice
    arr = normalize_rms(arr, target_rms=0.14, peak_cap=0.85)
    dur = max(0.0, t_end - t_start)
    n_need = int(dur * SR)
    if n_need <= 0:
        return
    off = int(offset_s * SR) % len(arr)
    # Loop cleanly if segment > track duration
    chunks = []
    pos = off
    rem = n_need
    while rem > 0:
        take = min(rem, len(arr) - pos)
        chunks.append(arr[pos:pos + take])
        rem -= take
        pos = 0
    seg = np.concatenate(chunks, axis=0)
    fi = min(int(fade_in * SR), len(seg) // 2)
    fo = min(int(fade_out * SR), len(seg) // 2)
    if fi > 8:
        seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 8:
        seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    add_at_stereo(bed_st, seg, t_start, gain=gain)


def synth_thought_whoosh(dur: float = 0.50, rising: bool = True) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(42 if rising else 99)
    noise = rng.standard_normal(n).astype(np.float32)
    k = 45
    cs = np.cumsum(np.pad(noise, (k, 0)))
    smooth = (cs[k:] - cs[:-k]) / k
    f0, f1 = (180.0, 520.0) if rising else (480.0, 140.0)
    freq = f0 + (f1 - f0) * (t / dur)
    tone = 0.18 * np.sin(2.0 * math.pi * np.cumsum(freq) / SR)
    env = np.sin(math.pi * (t / dur)) ** 1.6
    sig_l = (smooth * 0.55 + tone) * env * 0.22
    sig_r = (np.roll(smooth, 180) * 0.55 + tone * 0.92) * env * 0.22
    return np.stack([sig_l, sig_r], axis=-1).astype(np.float32)


def synth_sub_drop(dur: float = 1.2, amp: float = 0.48) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    phase = 2.0 * math.pi * (108.0 * t - 38.0 * (t ** 1.6))
    env = np.exp(-t * 2.5) * np.minimum(1.0, t / 0.008)
    return (np.sin(phase) * env * amp).astype(np.float32)


def synth_eerie_drone(dur: float = 5.5, amp: float = 0.085) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(1.0, t / 0.35) * np.clip((dur - t) / 0.85, 0.0, 1.0)
    d_l = (0.60 * np.sin(2 * math.pi * 55.0 * t) + 0.35 * np.sin(2 * math.pi * 82.41 * t + 0.2 * np.sin(t)) + 0.15 * np.sin(2 * math.pi * 164.81 * t)) * env * amp
    d_r = (0.60 * np.sin(2 * math.pi * 55.3 * t) + 0.35 * np.sin(2 * math.pi * 82.10 * t) + 0.15 * np.sin(2 * math.pi * 165.40 * t)) * env * amp
    return np.stack([d_l, d_r], axis=-1).astype(np.float32)


def make_cinema_thought_stereo(src_path: Path, stem: str) -> tuple[np.ndarray, np.ndarray]:
    dry = load_audio(
        src_path, channels=1,
        af="highpass=f=185,lowpass=f=4300,equalizer=f=320:t=q:w=1.2:g=2.5,equalizer=f=2400:t=q:w=1.4:g=-1.8",
        cache_name=f"_proc_{stem}_dry.wav",
    )
    dry = normalize_rms(trim_edges(dry, thresh=0.010, pad_s=0.05), target_rms=0.145)
    pad_n = int(1.25 * SR)
    x = np.pad(dry, (0, pad_n), mode="constant")
    taps_l = [(0.048, 0.34), (0.115, 0.28), (0.195, 0.22), (0.295, 0.16), (0.420, 0.11), (0.580, 0.07), (0.760, 0.04)]
    taps_r = [(0.064, 0.34), (0.142, 0.27), (0.238, 0.21), (0.348, 0.15), (0.485, 0.10), (0.650, 0.06), (0.840, 0.035)]
    wet_l = np.zeros_like(x)
    wet_r = np.zeros_like(x)
    for d_s, g in taps_l:
        d = int(d_s * SR)
        wet_l[d:] += x[:-d] * g
    for d_s, g in taps_r:
        d = int(d_s * SR)
        wet_r[d:] += x[:-d] * g
    k = 22
    for arr in (wet_l, wet_r):
        cs = np.cumsum(np.pad(arr, (k, 0)))
        arr[:] = (cs[k:] - cs[:-k]) / k
    out_l = x * 0.86 + wet_l * 0.72 + wet_r * 0.18
    out_r = x * 0.86 + wet_r * 0.72 + wet_l * 0.18
    stereo = normalize_rms(np.stack([out_l, out_r], axis=-1).astype(np.float32), target_rms=0.150, peak_cap=0.86)
    return stereo, dry


def process_voice_line(entry: dict) -> tuple[np.ndarray, float, np.ndarray]:
    """Returns (audio_clip_mono_or_stereo, spoken_dur_sec, mono_ref_for_lipsync)."""
    src = LINES_DIR / entry["file"]
    spk = entry["speaker"]
    stem = src.stem
    if spk == "thought":
        st, dry = make_cinema_thought_stereo(src, stem)
        return st, len(dry) / SR, dry
    if spk in ("system", "system_flat"):
        af = "highpass=f=150,equalizer=f=3300:t=q:w=1.3:g=3.5,aecho=0.88:0.88:16|34:0.20|0.09"
    elif spk == "pa":
        af = "highpass=f=420,lowpass=f=2700,equalizer=f=1600:t=q:w=1.2:g=4.0,aecho=0.85:0.85:45|95:0.26|0.12"
    else:
        af = "highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=1.8"
    clip = load_audio(src, channels=1, af=af, cache_name=f"_proc_{stem}.wav")
    clip = normalize_rms(trim_edges(clip, thresh=0.011, pad_s=0.045), target_rms=0.150, peak_cap=0.88)
    return clip, len(clip) / SR, clip


# Exact per-line pre-gap (pause before this line starts, in seconds) for cinematic anime pacing & beat staging!
PRE_GAPS = {
    # Block 1: Hallway (9-14) -> Cafeteria (15-20) -> Nana Kitchen (21-25) -> Bedroom (26-28)
    9: 0.45, 10: 0.22, 11: 0.28, 12: 0.22, 13: 0.30, 14: 0.18,
    15: 0.95, 16: 0.55, 17: 0.30, 18: 0.45, 19: 0.22, 20: 0.28,
    21: 1.05, 22: 0.32, 23: 0.40, 24: 0.35, 25: 0.28,
    26: 1.15, 27: 0.70, 28: 0.35,
    # Block 2: Bedroom Stats (29-34) -> Exploit Zap (35-39) -> Bike Race (40-46) -> Kyle LV.38 Cliff (47-48)
    29: 0.45, 30: 0.25, 31: 0.22, 32: 0.32, 33: 0.35, 34: 0.22,
    35: 0.50, 36: 0.45, 37: 0.25, 38: 0.95, 39: 0.28,
    40: 0.95, 41: 0.22, 42: 0.25, 43: 0.26, 44: 1.10, 45: 0.45, 46: 0.22,
    47: 0.70, 48: 0.55,
    # Block 3: Empty Hall Standoff (49-57) -> Hall Chase & Gym Barrage (58-60) -> Slow-mo Thought + Counter (61-64)
    49: 0.55, 50: 0.28, 51: 0.24, 52: 0.32, 53: 0.26, 54: 0.24, 55: 0.22, 56: 0.65, 57: 0.20,
    58: 0.90, 59: 0.45, 60: 0.20,
    61: 0.65, 62: 0.45, 63: 0.45, 64: 0.45,
    # Block 4: Overclock Reward (65-66) -> Training Montage & Bus Overtake (67-73) -> PA + LV.25 + Humanity 85% Cliff (74-78)
    65: 0.50, 66: 0.22,
    67: 0.80, 68: 0.65, 69: 0.28, 70: 0.22, 71: 0.70, 72: 0.18, 73: 0.25,
    74: 0.85, 75: 0.45, 76: 0.45, 77: 0.95, 78: 0.60,
}

TAIL_HOLD = {"b1": 1.15, "b2": 1.35, "b3": 1.15, "b4": 1.55}

ON_CAMERA_SPEAKERS = {"brian", "kyle", "josh", "nana", "maya", "marcus"}


def build_block_audio(block_id: str, entries: list[dict]) -> dict:
    # 1. Process every voice line and lay out exact timestamps
    processed = []
    cur_t = 0.0
    for e in entries:
        ln = e["line"]
        clip, dur_s, mono_ref = process_voice_line(e)
        cur_t += PRE_GAPS.get(ln, 0.30)
        t0 = cur_t
        t1 = t0 + dur_s
        processed.append({
            "line": ln,
            "speaker": e["speaker"],
            "prompt": e["prompt"],
            "t0": round(t0, 3),
            "t1": round(t1, 3),
            "dur": round(dur_s, 3),
            "f0": int(round(t0 * FPS)) + 1,
            "f1": int(round(t1 * FPS)) + 1,
            "clip": clip,
            "mono_ref": mono_ref,
        })
        cur_t = t1

    total_dur = math.ceil((cur_t + TAIL_HOLD[block_id]) * FPS) / FPS
    total_frames = int(round(total_dur * FPS))
    n_samples = int(round(total_dur * SR))

    by_line = {p["line"]: p for p in processed}
    bed_st = np.zeros((n_samples, 2), dtype=np.float32)
    voices_st = np.zeros((n_samples, 2), dtype=np.float32)
    duck_env = np.ones(n_samples, dtype=np.float32)
    muffle_ranges = []

    def add_sfx(name: str, t: float, gain: float = 0.65, pan: float = 0.0):
        p = find_sfx(name)
        if not p:
            return
        arr = normalize_rms(load_audio(p, channels=1, cache_name=f"_sfx_{p.stem}.wav"), target_rms=0.14, peak_cap=0.88)
        add_at_stereo(bed_st, arr, t, gain=gain, pan=pan)

    # 2. Block-specific cinema music & SFX choreography!
    if block_id == "b1":
        t_cafe = by_line[15]["t0"] - 0.55
        t_nana = by_line[21]["t0"] - 0.65
        t_room = by_line[26]["t0"] - 0.70
        t_sys = by_line[27]["t0"] - 0.45
        # Music layers
        add_music_segment(bed_st, "happy.mp3", 0.0, t_nana + 0.3, gain=0.22, fade_in=0.25, fade_out=0.75)
        add_music_segment(bed_st, "piano.mp3", t_nana, t_room + 0.4, gain=0.24, fade_in=0.65, fade_out=0.80)
        add_music_segment(bed_st, "p2_system_theme.wav", t_sys, total_dur, gain=0.34, fade_in=0.55, fade_out=0.35)
        # Hallway & Cafeteria SFX
        add_sfx("camera_shutter.wav", by_line[10]["t0"] - 0.10, 0.55, pan=0.35)
        add_sfx("whoosh_quick.wav", by_line[15]["t0"] - 0.55, 0.55)
        add_sfx("gen_flipflop_smack.wav", by_line[15]["t1"] - 0.08, 0.62)  # tray spill splat!
        add_sfx("pop_b.wav", by_line[17]["t0"] - 0.12, 0.58, pan=0.25)  # Rope Boy viral ping
        add_sfx("camera_shutter.wav", by_line[17]["t0"] + 0.65, 0.45, pan=0.25)
        add_sfx("transition.wav", t_nana, 0.48)
        add_sfx("bell_pop.wav", by_line[23]["t1"] - 1.35, 0.36)  # subtle sparkle on "fine print"
        add_sfx("transition.wav", t_room, 0.45)
        # Bedroom Thought + System Awakening!
        t_th0, t_th1 = by_line[26]["t0"], by_line[26]["t1"]
        add_at_stereo(bed_st, synth_thought_whoosh(0.55, rising=True), t_th0 - 0.25, 1.0)
        add_at_stereo(bed_st, synth_thought_whoosh(0.45, rising=False), t_th1 + 0.02, 0.95)
        muffle_ranges.append((t_th0 - 0.10, t_th1 + 0.10))
        add_sfx("bell_pop.wav", by_line[27]["t0"] - 0.32, 0.85)
        add_sfx("pop_soft_in.wav", by_line[27]["t0"] - 0.20, 0.72)
        add_at_stereo(bed_st, synth_sub_drop(1.1, amp=0.40), by_line[27]["t0"] - 0.28, 0.85)
        add_sfx("riser.wav", by_line[28]["t0"] - 0.15, 0.55)

    elif block_id == "b2":
        t_zap = by_line[36]["t1"] - 0.48
        t_lv5 = by_line[38]["t0"] - 0.35
        t_yard = by_line[40]["t0"] - 0.60
        t_race = by_line[43]["t1"] - 0.35
        t_kyle = by_line[47]["t0"] - 0.35
        # Music layers
        add_music_segment(bed_st, "p2_system_theme.wav", 0.0, t_yard + 0.2, gain=0.26, fade_in=0.25, fade_out=0.60)
        add_music_segment(bed_st, "happy.mp3", t_yard, t_race + 0.2, gain=0.20, fade_in=0.45, fade_out=0.45)
        add_music_segment(bed_st, "p2_action_overclock.wav", t_race, t_kyle + 0.15, gain=0.34, fade_in=0.25, fade_out=0.35)
        # Bedroom HUD & Exploit ZAP SFX
        add_sfx("pop_soft_in.wav", by_line[29]["t0"] - 0.15, 0.68)
        add_sfx("click.wav", by_line[33]["t0"] - 0.08, 0.58)
        add_sfx("pop_soft.wav", by_line[34]["t0"] + 0.10, 0.55)
        add_sfx("gen_shock_sting.wav", t_zap, 0.92)
        add_sfx("hiss.wav", t_zap + 0.05, 0.48)
        add_sfx("whoosh_quick.wav", t_lv5 - 0.35, 0.55)
        add_sfx("bell_pop.wav", t_lv5, 0.88)
        add_sfx("money.wav", t_lv5 + 0.22, 0.62)
        add_sfx("click.wav", by_line[39]["t1"] - 0.40, 0.65)
        # Courtyard Bike Race & Appraise SFX
        add_sfx("transition.wav", t_yard, 0.50)
        add_sfx("whoosh_air.wav", t_race + 0.15, 0.90)  # Sonic Speed-9 launch!
        add_sfx("meme_footsteps_run.wav", t_race + 0.30, 0.52)
        add_sfx("pop_soft_in.wav", by_line[45]["t0"] + 1.20, 0.68)  # Appraise Josh ping
        # CLIFF: Kyle LV.38 Reveal!
        add_sfx("riser_fear.wav", t_kyle, 0.88)
        add_sfx("gen_shock_sting.wav", by_line[48]["t0"] - 0.10, 0.95)
        add_at_stereo(bed_st, synth_sub_drop(1.4, amp=0.52), by_line[48]["t0"] - 0.08, 1.0)
        add_at_stereo(bed_st, synth_eerie_drone(total_dur - by_line[48]["t0"] + 0.4, amp=0.075), by_line[48]["t0"] - 0.10, 1.0)

    elif block_id == "b3":
        t_intim = by_line[55]["t0"] - 0.10
        t_chase = by_line[58]["t0"] - 0.55
        t_th0, t_th1 = by_line[61]["t0"], by_line[61]["t1"]
        # Music layers
        add_music_segment(bed_st, "suspense.mp3", 0.35, t_chase + 0.2, gain=0.28, fade_in=0.45, fade_out=0.35)
        add_music_segment(bed_st, "p2_action_overclock.wav", t_chase, total_dur, gain=0.36, fade_in=0.20, fade_out=0.35, offset_s=6.0)
        # Intimidate + Emergency Quest SFX
        add_sfx("riser_fear.wav", t_intim, 0.85)
        add_at_stereo(bed_st, synth_sub_drop(1.3, amp=0.52), by_line[55]["t1"] - 0.18, 1.0)
        add_sfx("rumble.wav", by_line[55]["t1"] - 0.15, 0.55)
        add_sfx("bell_pop.wav", by_line[56]["t0"] - 0.15, 0.78)
        add_sfx("clock_tick.wav", by_line[56]["t1"] - 0.35, 0.65)
        # Hallway Chase + Flying Cone + Dodgeball Barrage
        add_sfx("meme_footsteps_run.wav", t_chase + 0.10, 0.55)
        add_sfx("whoosh_quick.wav", by_line[58]["t0"] + 0.30, 0.72)  # cone kick!
        add_sfx("whoosh_air.wav", by_line[58]["t1"] - 0.25, 0.85)  # dodgeball #1!
        add_sfx("whoosh_air.wav", by_line[59]["t0"] + 0.60, 0.82, pan=-0.35)  # dodgeball #2!
        add_sfx("whoosh_air.wav", by_line[60]["t0"] + 0.55, 0.82, pan=0.35)  # dodgeball #3!
        # Inside-the-Head Cooldown Insight (Thought filter!)
        add_at_stereo(bed_st, synth_thought_whoosh(0.45, rising=True), t_th0 - 0.22, 1.0)
        add_at_stereo(bed_st, synth_thought_whoosh(0.40, rising=False), t_th1 + 0.02, 0.95)
        muffle_ranges.append((t_th0 - 0.10, t_th1 + 0.10))
        add_sfx("pop_soft_in.wav", t_th0 + 0.35, 0.65)  # INT 12 cooldown HUD ping
        # Counter Throw + 3 Seconds Cliff!
        add_sfx("whoosh_air.wav", by_line[62]["t1"] - 0.20, 0.88)
        add_sfx("gen_flipflop_smack.wav", by_line[63]["t0"] - 0.22, 0.72)  # Kyle dodges/grazed smack!
        add_sfx("clock_tick.wav", by_line[64]["t0"] - 0.15, 0.80)
        add_sfx("riser_burst.wav", by_line[64]["t0"] + 0.25, 0.85)

    elif block_id == "b4":
        t_montage = by_line[67]["t0"] - 0.45
        t_pa = by_line[74]["t0"] - 0.55
        t_hum = by_line[77]["t0"] - 0.65
        # Music layers
        add_music_segment(bed_st, "p2_system_theme.wav", 0.0, t_montage + 0.25, gain=0.28, fade_in=0.25, fade_out=0.45)
        add_music_segment(bed_st, "p2_action_overclock.wav", t_montage, t_hum, gain=0.34, fade_in=0.30, fade_out=0.14, offset_s=14.0)
        # Overclock Reward & Training Montage SFX
        add_sfx("bell_pop.wav", by_line[65]["t0"] - 0.18, 0.82)
        add_sfx("click.wav", by_line[66]["t1"] - 0.30, 0.68)
        add_sfx("whoosh_quick.wav", t_montage, 0.62)
        # Bus Overtake Sonic Boom!
        add_sfx("whoosh_air.wav", by_line[68]["t0"] - 0.10, 0.88)
        add_sfx("meme_tire_screech.wav", by_line[68]["t1"] - 0.35, 0.45, pan=-0.25)
        add_sfx("bell_pop.wav", by_line[68]["t1"] + 0.05, 0.65)  # LV.18 ping
        # Nana Groceries Cardio
        add_sfx("whoosh_quick.wav", by_line[71]["t0"] - 0.40, 0.55)
        add_sfx("meme_bag_rustle.wav", by_line[71]["t0"] + 0.15, 0.50)
        # PA Intercom + LV.25
        add_sfx("bell_pop.wav", t_pa + 0.15, 0.62)  # PA chime!
        add_sfx("bell_pop.wav", by_line[76]["t0"] - 0.12, 0.82)
        # HARD SILENCE CUT + HUMANITY 85% CHILL CLIFF!
        add_at_stereo(bed_st, synth_sub_drop(1.3, amp=0.45), t_hum + 0.05, 0.90)
        add_sfx("glass_rattle.wav", by_line[77]["t0"] - 0.18, 0.55)  # subtle cracked HUD glass!
        add_sfx("riser_fear.wav", by_line[77]["t0"] + 0.15, 0.65)
        add_at_stereo(bed_st, synth_eerie_drone(total_dur - t_hum, amp=0.080), t_hum, 1.0)

    # 3. Mix voices + compute 3-stage lip-sync for EVERY on-camera speaker!
    lipsync = {spk: [0] * (total_frames + 3) for spk in sorted(ON_CAMERA_SPEAKERS)}

    for p in processed:
        spk = p["speaker"]
        t0, dur_s = p["t0"], p["dur"]
        gain = 1.12 if spk == "thought" else (0.98 if spk in ("system", "system_flat") else 1.02)
        add_at_stereo(voices_st, p["clip"], t0, gain=gain)

        i0 = max(0, int((t0 - 0.12) * SR))
        i1 = min(n_samples, int((t0 + dur_s + 0.16) * SR))
        target_duck = 0.14 if spk == "thought" else (0.18 if spk == "system_flat" else 0.42)
        if i1 > i0:
            duck_env[i0:i1] = np.minimum(duck_env[i0:i1], target_duck)

        if spk in ON_CAMERA_SPEAKERS:
            ref = p["mono_ref"]
            f_start = max(1, int(t0 * FPS))
            f_end = min(total_frames, int((t0 + dur_s) * FPS) + 1)
            raw_rms = []
            for fr in range(f_start, f_end + 1):
                s0 = max(0, int((fr / FPS - t0) * SR))
                s1 = min(len(ref), s0 + int(SR / FPS))
                val = float(np.sqrt(np.mean(ref[s0:s1] ** 2))) if s1 > s0 else 0.0
                raw_rms.append((fr, val))
            vals = [v for _, v in raw_rms]
            for idx, (fr, _) in enumerate(raw_rms):
                lo = max(0, idx - 1)
                hi = min(len(vals), idx + 2)
                sm = sum(vals[lo:hi]) / (hi - lo)
                if sm > 0.105:
                    lipsync[spk][fr] = 2
                elif sm > 0.032:
                    lipsync[spk][fr] = 1
                else:
                    lipsync[spk][fr] = 0

    # 4. Underwater-muffle bed during inside-the-head thoughts!
    for mt0, mt1 in muffle_ranges:
        ti0 = max(0, int(mt0 * SR))
        ti1 = min(n_samples, int(mt1 * SR))
        if ti1 - ti0 > int(0.6 * SR):
            seg_m = bed_st[ti0:ti1].copy()
            km = 38
            for ch in (0, 1):
                cs = np.cumsum(np.pad(seg_m[:, ch], (km, 0), mode="edge"))
                seg_m[:, ch] = (cs[km:] - cs[:-km]) / km
            xf = int(0.22 * SR)
            w_in = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
            bed_st[ti0:ti0 + xf] = bed_st[ti0:ti0 + xf] * (1.0 - w_in) + seg_m[:xf] * w_in
            bed_st[ti0 + xf:ti1 - xf] = seg_m[xf:-xf]
            bed_st[ti1 - xf:ti1] = seg_m[-xf:] * (1.0 - w_in) + bed_st[ti1 - xf:ti1] * w_in

    # 5. Smooth ducking & final limiter
    win = int(0.16 * SR)
    cs = np.cumsum(np.pad(duck_env, (win, 0), mode="edge"))
    smooth_duck = ((cs[win:] - cs[:-win]) / win)[:, None]
    mix_st = bed_st * smooth_duck + voices_st
    peak = float(np.max(np.abs(mix_st))) + 1e-6
    if peak > 0.90:
        mix_st = mix_st * (0.90 / peak)

    out_wav = AUDIO_DIR / f"{block_id}_mix.wav"
    pcm = np.clip(mix_st * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    ls_path = AUDIO_DIR / f"lipsync_{block_id}.json"
    ls_path.write_text(json.dumps(lipsync), encoding="utf8")

    # Clean timeline metadata (strip numpy arrays)
    lines_meta = [
        {k: v for k, v in p.items() if k not in ("clip", "mono_ref")}
        for p in processed
    ]
    print(f"[{block_id}] saved STEREO {out_wav.name} | dur={total_dur:.2f}s ({total_frames} frames) | lines={len(lines_meta)} | peak={float(np.max(np.abs(mix_st))):.3f}")
    return {
        "block": block_id,
        "dur_s": round(total_dur, 3),
        "total_frames": total_frames,
        "audio_wav": str(out_wav),
        "lipsync_json": str(ls_path),
        "lines": lines_meta,
    }


def main():
    manifest = json.loads((AUDIO_DIR / "half1_voice_manifest.json").read_text(encoding="utf8"))
    by_block = {"b1": [], "b2": [], "b3": [], "b4": []}
    for e in manifest:
        by_block[e["block"]].append(e)

    timeline = {}
    grand_frames = 1200  # Cold Open v3
    for bid in ("b1", "b2", "b3", "b4"):
        info = build_block_audio(bid, by_block[bid])
        timeline[bid] = info
        grand_frames += info["total_frames"]

    tl_path = AUDIO_DIR / "half1_timeline.json"
    tl_path.write_text(json.dumps(timeline, indent=2), encoding="utf8")
    print(f"\n[HALF1 AUDIO COMPLETE] Total Half 1 (Open + B1..B4) = {grand_frames} frames ({grand_frames/FPS:.1f}s = {grand_frames/FPS/60:.2f} min)")
    print(f"Timeline saved -> {tl_path}")


if __name__ == "__main__":
    main()
