"""Frame-accurate synced audio mix for funny-skeleton-backflip ("His Skeleton Took His Flight!").
Combines:
  - Exact verified viral audio slices from source_clip.webm:
      * 5.00-7.20 s: "Spooky Scary Skeletons" (S1 X-ray kiosk test!)
      * 7.65-8.02 s & 8.52-8.78 s: Backflip whoosh & sneaker landing thud (S2!)
      * 9.98-11.32 s: Bad-to-the-Bone electric guitar riff (S4 skeleton steps out & steals suitcase!)
      * 11.45-12.02 s: Cute squeaky "Bye!" (S4 skeleton cheeky wave!)
      * 12.25-13.05 s: Cartoon boneless deflate / boing-splat (S5 Brian melts flat!)
      * 13.55-15.10 s: Soft comedic piano resolution (S6-S7 Gate B7 boarding!)
  - 3 crisp ElevenLabs Brian (Geno) vocal lines saved permanently in sfx/voz/
  - Studio sfx/ punctuation + custom airport portal shimmer, boarding-pass scanner beep, suitcase roll & carpet thump
Writes:
  - projects/funny-skeleton-backflip/roblox_audio.wav
  - public/funny-skeleton-backflip_roblox_audio.wav
"""
import json
import os
import shutil
import subprocess
import sys
import numpy as np
import imageio_ffmpeg

STUDIO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(STUDIO, "scripts"))
os.chdir(STUDIO)

from remix_audio import Mix, SR, db

HERE = os.path.join(STUDIO, "projects", "funny-skeleton-backflip")
SRC = os.path.join(HERE, "source_clip.webm")
EVENTS = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
FPS = EVENTS["fps"]
DUR = EVENTS["total_s"]
MARKS = EVENTS["marks"]


def load_clip_slice(t0: float, t1: float) -> np.ndarray:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, "-v", "error",
        "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}",
        "-i", SRC,
        "-ac", "1", "-ar", str(SR), "-f", "s16le", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    pk = float(np.max(np.abs(x))) if len(x) else 1.0
    if pk > 1e-5:
        x = x * (db(-3.0) / pk)
    return x


def trim_silence(x: np.ndarray, thresh: float = 0.02) -> np.ndarray:
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    i0 = max(0, int(idx[0]) - int(0.015 * SR))
    i1 = min(len(x), int(idx[-1]) + int(0.05 * SR))
    return x[i0:i1]


def synth_portal_shimmer(dur_s: float = 0.85) -> np.ndarray:
    n = int(dur_s * SR)
    tt = np.arange(n) / SR
    f1 = np.linspace(380.0, 1180.0, n)
    f2 = np.linspace(620.0, 1740.0, n)
    p1 = 2 * np.pi * np.cumsum(f1) / SR
    p2 = 2 * np.pi * np.cumsum(f2) / SR
    env = np.sin(np.pi * tt / dur_s) ** 1.3
    y = (0.55 * np.sin(p1) + 0.35 * np.sin(p2) + 0.18 * np.sin(p2 * 1.5)) * env
    return (y * 0.45).astype(np.float32)


def synth_gate_beep() -> np.ndarray:
    L = int(0.36 * SR)
    tt = np.arange(L) / SR
    b1 = np.sin(2 * np.pi * 1568.0 * tt) * np.exp(-((tt - 0.06) / 0.045) ** 2)
    b2 = np.sin(2 * np.pi * 2093.0 * tt) * np.exp(-((tt - 0.18) / 0.065) ** 2)
    return ((b1 + b2) * 0.52).astype(np.float32)


def synth_suitcase_roll(dur_s: float = 0.9) -> np.ndarray:
    n = int(dur_s * SR)
    rng = np.random.default_rng(707)
    w = rng.normal(0, 1.0, n + 64)
    cs = np.cumsum(w)
    low = (cs[64:] - cs[:-64]) / 64.0
    tt = np.arange(n) / SR
    rattle = 0.65 + 0.35 * np.sin(2 * np.pi * 18.0 * tt)
    y = low * rattle * 0.45
    fade = int(0.08 * SR)
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y.astype(np.float32)


def synth_carpet_thump() -> np.ndarray:
    L = int(0.24 * SR)
    tt = np.arange(L) / SR
    body = np.sin(2 * np.pi * (105.0 * np.exp(-tt * 9.0)) * tt) * np.exp(-tt * 20.0)
    return (body * 0.82).astype(np.float32)


def main():
    m = Mix(DUR)
    t_of = lambda key: MARKS[key] / float(FPS)

    # ---- Verified viral sound clips from source_clip.webm ----
    spooky_s1 = load_clip_slice(5.00, 7.18)       # "Spooky Scary Skeletons!" (2.18 s)
    flip_whoosh = load_clip_slice(7.65, 8.02)     # Crisp backflip jump whoosh
    flip_land = load_clip_slice(8.52, 8.78)       # Crisp sneaker landing thud
    guitar_riff = load_clip_slice(9.98, 11.32)    # Bad-to-the-Bone skeleton guitar riff!
    cute_bye = load_clip_slice(11.45, 12.02)      # Iconic squeaky "Bye!"
    boneless_boing = load_clip_slice(12.25, 13.05)# Rubbery boneless collapse / boing-splat!
    piano_end = load_clip_slice(13.55, 15.10)     # Soft comedic sad piano resolution!

    # ---- Studio library SFX ----
    whoosh_air = m.load("whoosh_air")
    whoosh_short = m.load("whoosh_short")
    pop_soft_in = m.load("pop_soft_in")
    pop_b = m.load("pop_b")
    bell_pop = m.load("bell_pop")

    # ---- Brian's 3 ElevenLabs vocal lines (saved permanently in sfx/voz/) ----
    v_too_easy = trim_silence(m.load("voz/brian_too-easy"))
    v_wait_back = trim_silence(m.load("voz/brian_wait-come-back"))
    v_my_flight = trim_silence(m.load("voz/brian_my-flight"))

    # 1. S1 (0.00 - 2.20 s): Iconic "Spooky Scary Skeletons!" while Brian tests the X-ray kiosk!
    m.put(spooky_s1, t_of("s1_start"), gain=-3.2, fade=0.03, length=2.16)
    m.put(pop_b, t_of("crouch_start"), gain=-11.5, fade=0.01)

    # 2. S2 (2.20 - 3.50 s): Athletic 360 backflip whoosh + crisp sneaker landing thud!
    m.put(flip_whoosh, t_of("backflip_launch"), gain=-2.2, fade=0.01)
    m.put(whoosh_air, t_of("backflip_launch") + 0.04, gain=-6.5, fade=0.03, length=0.65)
    m.put(flip_land, t_of("backflip_land"), gain=-1.8, fade=0.01)

    # 3. S3 (3.50 - 4.70 s): Triumphant chime + Brian: "Too easy!" + smug hands-on-hips pop!
    m.put(bell_pop, t_of("brag_start"), gain=-9.5, fade=0.01, length=0.42)
    m.put(v_too_easy, t_of("brag_line"), gain=0.2, fade=0.01)
    m.put(pop_soft_in, t_of("brag_hips"), gain=-9.5, fade=0.01)

    # 4. S4 (4.70 - 7.50 s): Cyan portal shimmer -> Bad-to-the-Bone guitar riff -> squeaky "Bye!" -> Brian "Wait, hey! Come back!"
    m.put(synth_portal_shimmer(0.92), t_of("portal_open") - 0.15, gain=-7.2, fade=0.04)
    m.put(guitar_riff, t_of("portal_open") + 0.25, gain=-2.2, fade=0.015)
    m.put(cute_bye, t_of("skel_bye"), gain=-0.8, fade=0.01)
    # Place Brian's "Wait, hey! Come back!" cleanly right after "Bye!" with full unclipped "back!" before boneless splat!
    t_wait = t_of("skel_bye") + 0.46
    m.put(v_wait_back, t_wait, gain=0.4, fade=0.01, length=1.45)
    m.put(synth_suitcase_roll(0.75), t_wait + 0.10, gain=-11.0, fade=0.04)

    # 5. S5 (7.50 - 9.20 s): Exact boneless collapse -> hilarious rubbery boing-splat + warm carpet thump!
    m.put(boneless_boing, t_of("boneless_splat"), gain=-1.0, fade=0.01)
    m.put(synth_carpet_thump(), t_of("boneless_splat") + 0.18, gain=-3.5, fade=0.01)

    # 6. S6 (9.20 - 10.80 s): Gate B7 boarding-pass scanner BEEP-BEEP! + suitcase roll + soft comedic sad piano!
    m.put(whoosh_short, t_of("s6_gate_start"), gain=-8.0, fade=0.01)
    m.put(synth_gate_beep(), t_of("gate_scan_beep"), gain=-3.2, fade=0.01)
    m.put(synth_suitcase_roll(0.95), t_of("gate_scan_beep") + 0.25, gain=-11.0, fade=0.05)
    m.put(piano_end, t_of("s6_gate_start") + 0.72, gain=-5.5, fade=0.04)

    # 7. S7 (10.80 - 12.50 s): Held close-up reaction -> Brian stunned whisper "My flight..." + gentle piano tail!
    m.put(whoosh_short, t_of("s7_cu_start"), gain=-9.0, fade=0.01)
    m.put(v_my_flight, t_of("s7_cu_start") + 0.35, gain=0.8, fade=0.01)
    m.put(piano_end, t_of("s7_cu_start") + 0.95, gain=-8.0, fade=0.06, length=0.72)

    # Warm soft-clip master push so RMS lands around -14 dBFS matching the punchy real viral clip!
    pk = float(np.max(np.abs(m.mix))) or 1.0
    m.mix = np.tanh((m.mix / pk) * 1.9).astype(np.float32)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-skeleton-backflip_roblox_audio.wav")
    m.write(out_proj, peak_db=-1.5)
    shutil.copy2(out_proj, out_pub)
    print(f"Copied synced mix v2 to {out_pub} (dur={DUR:.2f}s)")


if __name__ == "__main__":
    main()
