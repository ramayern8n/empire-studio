"""Frame-accurate synced audio mix for funny-paint-hole ("It's Just Paint... Right?").
Combines:
  - Approved Empire Studios ElevenLabs vocal clips ALREADY in sfx/voz/ (0 extra credits!):
      * brian_its_fake_laugh.wav ("Hehehe... It's FAKE! Haha!")
      * brian_whoa_scream.wav    ("WHOA! AAAAAH!!" with falling shaft Doppler/echo fade!)
      * brian_huh.wav            ("Huh?")
      * brian_uh_oh.wav          ("Uh-oh!", trimmed cleanly to exact speech onset ofs=0.50!)
      * kyle_huh-haha.wav        (Kyle's belly laugh "HA HA HA!", ofs=1.44 + distant pit echo in S7!)
  - Iconic viral cartoon SFX & mischievous pizzicato from source_clip.webm
  - Studio sfx/ pack (whoosh_air, whoosh_short, whoosh_quick, bell_pop, pop_soft_in, pop_soft, click, gen_river_city)
  - Crisp bespoke foley (flagstone footsteps, cartoon slide-whistle drop, Roblox respawn shimmer chime, stone thud)
Writes:
  - projects/funny-paint-hole/roblox_audio.wav
  - public/funny-paint-hole_roblox_audio.wav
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

HERE = os.path.join(STUDIO, "projects", "funny-paint-hole")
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


def normalize_peak(x: np.ndarray, peak_db: float = -2.0) -> np.ndarray:
    pk = float(np.max(np.abs(x))) if len(x) else 1.0
    return (x * (db(peak_db) / pk)).astype(np.float32) if pk > 1e-5 else x


def apply_falling_echo(x: np.ndarray) -> np.ndarray:
    """Descending shaft Doppler fade + cavernous stone-well multi-tap echo for Brian falling into the abyss!"""
    n = len(x)
    tt = np.linspace(0.0, 1.0, n)
    # Volume gently recedes as Brian plummets deeper into the shaft
    env = 1.0 - 0.55 * (tt ** 1.35)
    dry = x * env
    pad = int(0.65 * SR)
    y = np.zeros(n + pad, np.float32)
    y[:n] += dry
    for delay_s, g in [(0.11, 0.38), (0.23, 0.24), (0.37, 0.14), (0.52, 0.08)]:
        d = int(delay_s * SR)
        y[d:d + n] += dry * g
    return y


def apply_distant_pit_echo(x: np.ndarray) -> np.ndarray:
    """Muffled overhead cavern reverb so Kyle's laugh echoes down from the street opening 28 studs above!"""
    # Gentle low-pass via cumsum (distance muffling)
    win = 28
    pad_w = np.pad(x, (win, 0))
    cs = np.cumsum(pad_w)
    lp = (cs[win:] - cs[:-win]) / float(win)
    n = len(lp)
    out = np.zeros(n + int(0.7 * SR), np.float32)
    out[:n] += lp * 0.72
    for delay_s, g in [(0.14, 0.42), (0.29, 0.26), (0.46, 0.15)]:
        d = int(delay_s * SR)
        out[d:d + n] += lp * g
    return out


def synth_footsteps(count: int, step_s: float = 0.16, seed: int = 11) -> np.ndarray:
    """Crisp rubber sneakers tapping on London limestone flagstones."""
    dur = count * step_s + 0.1
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    for k in range(count):
        i = int(k * step_s * SR)
        L = int(0.055 * SR)
        tt = np.arange(L) / SR
        env = np.exp(-tt * 95.0)
        thud = np.sin(2 * np.pi * (155 + rng.uniform(-18, 22)) * tt) * 0.65
        grit = rng.normal(0, 0.25, L) * np.exp(-tt * 140.0)
        seg = (thud + grit) * env
        j = min(n, i + L)
        y[i:j] += seg[:j - i]
    return y


def synth_respawn_chime() -> np.ndarray:
    """Crisp crystalline rising Roblox ForceField respawn chord shimmer."""
    dur = 0.85
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = np.zeros(n, np.float32)
    freqs = [523.25, 659.25, 783.99, 1046.50, 1318.51]
    for idx, f0 in enumerate(freqs):
        t0 = idx * 0.045
        mask = tt >= t0
        dt = np.maximum(0.0, tt - t0)
        env = np.exp(-dt * 4.8) * (1.0 - np.exp(-dt * 90.0))
        y += np.where(mask, np.sin(2 * np.pi * f0 * dt) * env * (0.28 / (1 + idx * 0.18)), 0.0)
    return normalize_peak(y, -3.0)


def synth_cartoon_boing(pitch_mult: float = 1.0) -> np.ndarray:
    """Bouncy springy Looney-Tunes cartoon BOING!"""
    dur = 0.55
    n = int(dur * SR)
    tt = np.arange(n) / SR
    # Rising pitch bend + vibrato wobble
    f_inst = (190.0 + 360.0 * (1.0 - np.exp(-tt * 9.5)) + 52.0 * np.sin(2 * np.pi * 19.0 * tt) * np.exp(-tt * 2.5)) * pitch_mult
    phase = 2 * np.pi * np.cumsum(f_inst) / SR
    env = np.exp(-tt * 4.8) * (1.0 - np.exp(-tt * 120.0))
    y = (np.sin(phase) * 0.72 + np.sin(phase * 2.0) * 0.22 + np.sin(phase * 3.0) * 0.08) * env
    return normalize_peak(y, -2.5)


def synth_slide_whistle_drop(dur: float = 0.72) -> np.ndarray:
    """Classic falling cartoon slide-whistle descending smoothly down the pit!"""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f_inst = 1380.0 * np.exp(-tt * 2.35) + 170.0
    phase = 2 * np.pi * np.cumsum(f_inst) / SR
    env = np.sin(np.minimum(1.0, tt / 0.04) * np.pi / 2) * np.exp(-tt * 1.4)
    y = (np.sin(phase) * 0.8 + np.sin(phase * 2.0) * 0.14) * env
    return normalize_peak(y, -3.0)


def synth_stone_thud(deep: bool = False) -> np.ndarray:
    """Solid shoe landing or distant pit bottom crash thud."""
    dur = 0.36 if deep else 0.16
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(71 if deep else 73)
    f0 = 78.0 if deep else 130.0
    body = np.sin(2 * np.pi * (f0 * np.exp(-tt * 6.5)) * tt) * np.exp(-tt * (9.5 if deep else 26.0))
    grit = rng.normal(0, 0.22, n) * np.exp(-tt * (14.0 if deep else 45.0))
    return normalize_peak(body * 0.85 + grit * 0.35, -3.0)


def main():
    m = Mix(DUR)
    t_of = lambda key: MARKS[key] / float(FPS)

    # ---- Load Approved Empire Studios Voice Clips (sfx/voz/) ----
    v_fake = normalize_peak(m.load("voz/brian_its_fake_laugh"), -1.5)
    v_whoa = normalize_peak(m.load("voz/brian_whoa_scream"), -1.5)
    v_huh = normalize_peak(m.load("voz/brian_huh"), -1.5)
    v_uh_oh = normalize_peak(m.load("voz/brian_uh_oh"), -1.5)
    v_kyle_laugh = normalize_peak(m.load("voz/kyle_huh-haha"), -1.5)

    # ---- Load Studio SFX Pack ----
    city_amb = m.load("gen_river_city")
    whoosh_air = m.load("whoosh_air")
    whoosh_short = m.load("whoosh_short")
    whoosh_quick = m.load("whoosh_quick")
    bell_pop = m.load("bell_pop")
    pop_soft_in = m.load("pop_soft_in")
    pop_soft = m.load("pop_soft")
    click = m.load("click")
    crowd_panic = m.load("crowd_panic")

    # ---- Extract Crisp Viral Sound Hits from source_clip.webm ----
    pizz_bed_1 = load_clip_slice(3.32, 4.54)   # playful sneaky pizzicato bed
    oof_crash = load_clip_slice(7.76, 8.48)    # iconic Roblox OOF + crash impact!
    pizz_bed_2 = load_clip_slice(8.84, 9.60)   # light playful plucks
    viral_boing_1 = load_clip_slice(9.64, 10.02)  # pure boing ONLY (stops before 10.2s!)

    # ---- Subtle London Street Ambience (S1, S3, S4, S5, S6 — ducked during pit shots S2 & S7) ----
    m.loop(city_amb, 0.0, t_of("fall_start"), m.ramp([(0.0, -24), (2.4, -24), (2.6, -34)]))
    m.loop(city_amb, t_of("respawn_chime"), t_of("pit_bottom_cut"), m.ramp([(4.7, -25), (12.8, -25), (13.0, -34)]))

    # ---- S1 (0.00 - 2.60 s): Brian mocks the "painted" pit & leaps in! ----
    m.put(pizz_bed_1, 0.02, gain=-15.5, fade=0.06)
    m.put(synth_footsteps(4, 0.14, seed=11), t_of("brian_walk_start"), gain=-12.0, fade=0.02)
    # Brian: "Hehehe... It's FAKE! Haha!" synced dead-on mouth talk ranges!
    m.put(v_fake, t_of("brian_fake_laugh") - 0.15, gain=-1.2, fade=0.02, length=1.72)
    # Triumphant leap + dust + quick bystander gasp
    t_leap = t_of("brian_leap")
    m.put(whoosh_quick, t_leap, gain=-6.5, fade=0.015)
    m.put(synth_cartoon_boing(1.18), t_leap, gain=-9.5, fade=0.01, length=0.35)
    m.put(crowd_panic, t_leap + 0.08, gain=-17.5, ofs=0.4, length=0.45, fade=0.06)

    # ---- S2 (2.60 - 4.73 s): Brian falls straight down into the endless abyss! ----
    t_fall = t_of("fall_start")
    m.put(whoosh_air, t_fall, gain=-8.0, fade=0.04)
    # Brian's iconic scream echoing down the deep stone shaft!
    m.put(apply_falling_echo(v_whoa), t_of("fall_scream"), gain=-1.0, fade=0.02, ofs=0.04)
    # Distant Roblox OOF + cavern thud right after Brian vanishes into the dark!
    t_oof = t_of("fall_oof_thud")
    m.put(oof_crash, t_oof, gain=-2.8, fade=0.015)
    m.put(synth_stone_thud(deep=True), t_oof + 0.04, gain=-6.0, fade=0.01)

    # ---- S3 (4.73 - 6.43 s): Classic Roblox Spawn Pad respawn shimmer! ----
    t_resp = t_of("respawn_chime")
    m.put(synth_respawn_chime(), t_resp, gain=-3.2, fade=0.015)
    m.put(bell_pop, t_resp, gain=-9.5, fade=0.015, length=0.55)
    m.put(pop_soft_in, t_resp + 0.95, gain=-12.5, fade=0.01)  # head snaps toward pit

    # ---- S4 (6.43 - 9.23 s): Kyle casually walks onto the pit & bounces on solid air! ----
    t_s4 = t_of("kyle_walk_start")
    m.put(pizz_bed_2, t_s4, gain=-15.0, fade=0.06)
    m.put(pizz_bed_1, t_s4 + 0.78, gain=-16.0, fade=0.06, length=1.2)
    m.put(synth_footsteps(6, 0.145, seed=22), t_s4, gain=-11.0, fade=0.02)
    # Bounce 1 & Bounce 2: layered viral boing + crisp cartoon spring + solid flagstone landing!
    m.put(synth_cartoon_boing(1.0), t_of("kyle_bounce_1"), gain=-4.8, fade=0.01)
    m.put(viral_boing_1, t_of("kyle_bounce_1"), gain=-7.5, fade=0.015)
    m.put(synth_stone_thud(deep=False), t_of("kyle_land_1"), gain=-7.5, fade=0.01)
    m.put(synth_cartoon_boing(1.16), t_of("kyle_bounce_2"), gain=-4.2, fade=0.01)
    m.put(viral_boing_1, t_of("kyle_bounce_2"), gain=-8.0, fade=0.015)
    m.put(synth_stone_thud(deep=False), t_of("kyle_land_2"), gain=-7.5, fade=0.01)

    # ---- S5 (9.23 - 10.63 s): Brian close-up "Huh?!" -> determined smirk ----
    t_huh = t_of("brian_huh")
    m.put(whoosh_short, t_huh - 0.14, gain=-8.5, fade=0.01)
    m.put(v_huh, t_huh, gain=-0.8, fade=0.01, ofs=0.02)
    m.put(pop_soft, t_huh + 0.82, gain=-10.0, fade=0.01)  # determined smirk pop!

    # ---- S6 (10.63 - 13.03 s): Cautious tap -> gravity freeze "Uh-oh!" -> drop #2 + Kyle laughs! ----
    m.put(synth_footsteps(3, 0.16, seed=33), t_of("cautious_tap") - 0.65, gain=-12.0, fade=0.02)
    # Cautious sneaker tap on edge
    m.put(click, t_of("cautious_tap"), gain=-8.5, fade=0.01)
    m.put(pop_soft_in, t_of("cautious_tap") + 0.25, gain=-12.0, fade=0.01)
    # Deliberate micro-silence -> Brian "Uh-oh!" (trimmed cleanly at ofs=0.50 to exact speech start!)
    m.put(v_uh_oh, t_of("brian_uh_oh"), gain=-0.8, fade=0.015, ofs=0.50, length=0.40)
    # Slide-whistle plummet + whoosh!
    t_f2 = t_of("brian_fall_2")
    m.put(synth_slide_whistle_drop(0.68), t_f2, gain=-4.5, fade=0.015)
    m.put(whoosh_air, t_f2, gain=-9.5, fade=0.03, length=0.62)
    # Kyle bursts out belly-laughing ("HA HA HA!") right as Brian drops beside him!
    m.put(v_kyle_laugh, t_of("kyle_laugh"), gain=-1.5, fade=0.02, ofs=1.44, length=0.72)

    # ---- S7 (13.03 - 15.23 s): Pit bottom punchline — distant Kyle echo + deadpan slow blink! ----
    t_s7 = t_of("pit_bottom_cut")
    # Crisp landing thud right at S7 entrance
    m.put(synth_stone_thud(deep=True), t_s7, gain=-3.5, fade=0.01)
    m.put(oof_crash, t_s7 + 0.02, gain=-7.5, fade=0.02, length=0.45)
    # Kyle's laugh echoing muffled from 28 studs up the sunlit shaft while Brian stares up!
    m.put(apply_distant_pit_echo(v_kyle_laugh[int(1.44 * SR):int(2.45 * SR)]), t_s7 + 0.18, gain=-6.5, fade=0.04)
    # Tiny deadpan blink sound right on Brian's iconic slow blink (f 46 of S7)!
    m.put(pop_soft, t_of("pit_slow_blink"), gain=-7.5, fade=0.008)
    m.put(click, t_of("pit_slow_blink") + 0.16, gain=-11.0, fade=0.008)

    # Warm soft-clip master push so RMS lands right around -14 to -15 dBFS (matches the punchy real clip!)
    pk = float(np.max(np.abs(m.mix))) or 1.0
    m.mix = np.tanh((m.mix / pk) * 2.55).astype(np.float32)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-paint-hole_roblox_audio.wav")
    m.write(out_proj, peak_db=-1.5)
    shutil.copy2(out_proj, out_pub)
    print(f"Copied synced mix to {out_pub}")


if __name__ == "__main__":
    main()
