"""Frame-accurate synced audio mix for funny-grandpa-ramp ("Grandpa Didn't Even Run").
Reads projects/funny-grandpa-ramp/events.json, combines:
  1) Brian's real approved studio voice lines (sfx/voz/brian_watch-this, brian_whoa_scream, brian_huh, brian_smug_chuckle)
  2) Iconic viral comedic grooves, slip whistles, Grandpa swagger funk, shock boom & trophy sting from source_clip.webm
  3) Studio sfx/ foley & splashes (gen_splash_dive, crowd_cheer, meme_footsteps_run, whoosh_air, bell_pop, money)
Writes:
  - projects/funny-grandpa-ramp/roblox_audio.wav
  - public/funny-grandpa-ramp_roblox_audio.wav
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

HERE = os.path.join(STUDIO, "projects", "funny-grandpa-ramp")
SRC = os.path.join(HERE, "source_clip.webm")
EVENTS = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
FPS = float(EVENTS["fps"])
DUR = float(EVENTS["totalSec"])
MARKS = EVENTS["marks"]


def load_clip_slice(t0: float, t1: float, peak_db: float = -3.0) -> np.ndarray:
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
        x = x * (db(peak_db) / pk)
    return x


def trim_silence(x: np.ndarray, thresh: float = 0.015, pad_s: float = 0.015) -> np.ndarray:
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    pad = int(pad_s * SR)
    i0 = max(0, int(idx[0]) - pad)
    i1 = min(len(x), int(idx[-1]) + pad)
    return x[i0:i1]


def synth_pier_thud() -> np.ndarray:
    """Punchy hollow wooden cedar pier body-slam thud when Brian hits the planks flat on his back!"""
    L = int(0.36 * SR)
    tt = np.arange(L) / SR
    rng = np.random.default_rng(42)
    sub = np.sin(2 * np.pi * (92.0 * np.exp(-tt * 7.5)) * tt) * np.exp(-tt * 14.0)
    wood = np.sin(2 * np.pi * 215.0 * tt) * np.exp(-tt * 28.0) * 0.45
    slap = rng.normal(0, 0.32, L) * np.exp(-tt * 42.0)
    y = sub * 0.95 + wood + slap
    pk = float(np.max(np.abs(y))) or 1.0
    return (y / pk * db(-1.5)).astype(np.float32)


def synth_wink_ding() -> np.ndarray:
    """Crisp magical golden sparkle chime right on Grandpa's legendary trophy wink!"""
    L = int(0.65 * SR)
    tt = np.arange(L) / SR
    y = (
        np.sin(2 * np.pi * 1567.98 * tt) * np.exp(-tt * 6.5) * 0.55 +
        np.sin(2 * np.pi * 2093.00 * tt) * np.exp(-tt * 8.0) * 0.40 +
        np.sin(2 * np.pi * 3135.96 * tt) * np.exp(-tt * 11.0) * 0.25
    )
    attack = int(0.008 * SR)
    y[:attack] *= np.linspace(0, 1, attack)
    return y.astype(np.float32)


def main():
    m = Mix(DUR)
    t_of = lambda key: MARKS[key] / FPS

    # ---- 1. Studio SFX & Brian's approved voice lines ----
    brian_watch = trim_silence(m.load("voz/brian_watch-this"))
    brian_whoa = trim_silence(m.load("voz/brian_whoa_scream"))
    brian_huh = trim_silence(m.load("voz/brian_huh"))
    brian_chuckle = trim_silence(m.load("voz/brian_smug_chuckle"))

    splash_dive = trim_silence(m.load("gen_splash_dive"))
    crowd_cheer = m.load("crowd_cheer")
    footsteps = m.load("meme_footsteps_run")
    whoosh_air = m.load("whoosh_air")
    whoosh_short = m.load("whoosh_short")
    bell_pop = m.load("bell_pop")
    money_chime = m.load("money")
    shock_sting = trim_silence(m.load("gen_shock_sting"))
    cool_drop = m.load("meme_cool_beat_drop")
    river_amb = m.load("gen_river_city")

    # ---- 2. Viral comedic grooves & cartoon foley from source_clip.webm ----
    # S1 upbeat cheeky chase groove (after "Easy!", before slip)
    s1_groove = load_clip_slice(3.45, 4.55, peak_db=-4.0)
    # S2 energetic war-cry + cartoon slide whistle + splash sequence
    s2_charge = load_clip_slice(6.25, 9.55, peak_db=-3.0)
    # S3+S4 iconic cool swaggering Grandpa groove + triumphant gold trophy chord!
    grandpa_groove = load_clip_slice(9.85, 14.32, peak_db=-2.8)
    # S5 dramatic shock boom!
    shock_boom = load_clip_slice(14.32, 15.22, peak_db=-2.2)
    # S6 cheeky tiptoe pizzicato + "Whoa whoa — NO!!" cartoon banana slip!
    s6_tiptoe = load_clip_slice(15.38, 16.45, peak_db=-4.5)
    s6_slip_no = load_clip_slice(16.45, 18.02, peak_db=-2.2)
    # S7 cool triumphant wink brass/sparkle chord!
    s7_ending = load_clip_slice(18.00, 18.78, peak_db=-2.5)

    # Subtle outdoor fjord lakeside ambience under everything
    t_amb = 0.0
    while t_amb < DUR:
        m.put(river_amb, t_amb, gain=-21.0, fade=0.15, length=min(5.5, DUR - t_amb))
        t_amb += 5.2

    # ---- SHOT 1 (0.00 - 3.00 s): "Watch this!" -> Sprint -> Slip -> Splash ----
    m.put(brian_watch, t_of("s1_watch_this"), gain=-1.2, fade=0.01)
    m.put(s1_groove, t_of("s1_run_start") - 0.05, gain=-7.0, fade=0.04, length=1.12)
    m.put(footsteps, t_of("s1_run_start"), gain=-7.5, fade=0.02, length=0.82)
    m.put(footsteps, t_of("s1_run_start") + 0.68, gain=-8.0, fade=0.02, length=0.45)
    m.put(whoosh_air, t_of("s1_slip"), gain=-6.5, fade=0.02, length=0.55)
    m.put(brian_whoa, t_of("s1_slip") + 0.04, gain=-1.0, fade=0.01, length=0.95)
    m.put(splash_dive, t_of("s1_splash") - 0.04, gain=-2.8, fade=0.01, length=0.90)

    # ---- SHOT 2 (3.00 - 6.33 s): Full-speed "RAAAH!" charge -> Slip & slide -> MEGA Splash! ----
    m.put(s2_charge, t_of("s2_start") + 0.04, gain=-3.2, fade=0.03, length=3.20)
    m.put(footsteps, t_of("s2_start"), gain=-6.5, fade=0.02, length=0.82)
    m.put(footsteps, t_of("s2_start") + 0.72, gain=-7.0, fade=0.02, length=0.55)
    m.put(whoosh_short, t_of("s2_slip"), gain=-5.0, fade=0.01)
    m.put(whoosh_air, t_of("s2_slide"), gain=-5.5, fade=0.02, length=0.75)
    m.put(splash_dive, t_of("s2_splash") - 0.04, gain=-1.2, fade=0.01, length=1.35)
    m.put(crowd_cheer, t_of("s2_splash") + 0.15, gain=-15.5, fade=0.10, length=0.80)

    # ---- SHOT 3 + SHOT 4 (6.33 - 11.00 s): Grandpa's legendary effortless vertical walk + Trophy grab! ----
    t_gp = t_of("s3_start")
    t_gp_end = t_of("s5_shock_cut") - 0.04
    m.put(grandpa_groove, t_gp, gain=-2.8, fade=0.04, length=min(len(grandpa_groove) / SR, t_gp_end - t_gp))
    # Subtle extra sparkle & cheer right as Grandpa lifts the golden trophy!
    m.put(money_chime, t_of("s4_trophy_grab"), gain=-6.5, fade=0.01, length=0.65)
    m.put(bell_pop, t_of("s4_trophy_grab") + 0.05, gain=-9.0, fade=0.01)
    m.put(crowd_cheer, t_of("s4_trophy_grab") + 0.12, gain=-14.0, fade=0.08, length=0.85)

    # ---- SHOT 5 (11.00 - 11.93 s): Smash-cut to Brian bobbing in water ("BWAAAM! ... Huh?!") ----
    t_s5 = t_of("s5_shock_cut")
    m.put(shock_boom, t_s5, gain=-4.5, fade=0.01, length=0.85)
    m.put(shock_sting, t_s5, gain=-12.0, fade=0.01, length=0.55)
    m.put(brian_huh, t_s5 + 0.22, gain=0.4, fade=0.01, length=0.62)

    # ---- SHOT 6 (11.93 - 15.00 s): Cheeky slow-walk -> Smug chuckle -> INSTANT KARMA SLIP & SLAM! ----
    t_s6 = t_of("s6_start")
    m.put(s6_tiptoe, t_s6 + 0.05, gain=-4.8, fade=0.04, length=1.05)
    m.put(s6_tiptoe, t_s6 + 0.98, gain=-5.0, fade=0.04, length=0.85)
    m.put(brian_chuckle, t_of("s6_smug_chuckle"), gain=-1.5, fade=0.01, length=0.80)
    # Instant karma slip ("Whoa whoa— NO!!") + heavy wooden pier slam!
    m.put(s6_slip_no, t_of("s6_slip") - 0.05, gain=-1.4, fade=0.01, length=1.50)
    m.put(whoosh_short, t_of("s6_slip"), gain=-4.5, fade=0.01)
    m.put(synth_pier_thud(), t_of("s6_slam"), gain=-1.0, fade=0.005)

    # ---- SHOT 7 (15.00 - 16.80 s): Grandpa holds gleaming golden trophy + iconic WINK! ----
    t_s7 = t_of("s7_wink_cut")
    m.put(s7_ending, t_s7, gain=-3.0, fade=0.02, length=0.75)
    m.put(cool_drop, t_s7 + 0.08, gain=-5.5, fade=0.04, length=max(0.2, DUR - (t_s7 + 0.08)))
    m.put(synth_wink_ding(), t_of("s7_wink_ping"), gain=-2.0, fade=0.005)
    m.put(bell_pop, t_of("s7_wink_ping"), gain=-7.5, fade=0.01)
    m.put(crowd_cheer, t_of("s7_wink_ping") + 0.12, gain=-15.5, fade=0.12, length=0.90)

    # Warm master soft-clip push so RMS lands right around -14 to -15 dBFS (punchy YouTube Shorts loudness!)
    pk = float(np.max(np.abs(m.mix))) or 1.0
    m.mix = np.tanh((m.mix / pk) * 2.15).astype(np.float32)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-grandpa-ramp_roblox_audio.wav")
    m.write(out_proj, peak_db=-1.5)
    shutil.copy2(out_proj, out_pub)
    rms = 20.0 * np.log10(float(np.sqrt(np.mean(m.mix ** 2) + 1e-12)))
    print(f"Wrote synced mix ({DUR:.2f}s, RMS={rms:.1f} dBFS) -> {out_pub}")


if __name__ == "__main__":
    main()
