"""Audio mixer for funny-stuck-ball ("The Rim Ate Everything").
Reads exact frame-synced events from projects/funny-stuck-ball/events.json, combines:
  - studio sfx/ pack (whooshes, pops, riser, rockslide, shock sting)
  - 5 ElevenLabs voice lines & signature SFX saved in sfx/voz/ and sfx/gen_*.wav
  - crisp procedural basketball bounces, sneaker squeak, and metallic rim twangs
Masters to ~ -14 LUFS with soft limiting, writes projects/funny-stuck-ball/roblox_audio.wav
and copies it to public/funny-stuck-ball_roblox_audio.wav.
"""
import json
import shutil
import sys
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
from remix_audio import Mix, SR, db  # noqa: E402


def synth_basketball_bounce(dur=0.28, pitch=148.0):
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    # Hollow rubber basketball thump + ring
    freq = pitch * (0.64 + 0.36 * np.exp(-t * 28.0))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 16.0)
    overtone = 0.38 * np.sin(phase * 2.15) * np.exp(-t * 24.0)
    slap = np.random.default_rng(7).standard_normal(len(t)).astype(np.float32) * np.exp(-t * 110.0) * 0.45
    y = body + overtone + slap
    return (y / max(1e-6, np.abs(y).max())).astype(np.float32)


def synth_rim_clang(dur=0.45, f0=360.0):
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    y = (
        0.55 * np.sin(2 * np.pi * f0 * t) * np.exp(-t * 11.0)
        + 0.35 * np.sin(2 * np.pi * f0 * 2.18 * t) * np.exp(-t * 15.0)
        + 0.22 * np.sin(2 * np.pi * f0 * 3.47 * t) * np.exp(-t * 20.0)
        + 0.35 * np.random.default_rng(13).standard_normal(len(t)).astype(np.float32) * np.exp(-t * 85.0)
    )
    return (y / max(1e-6, np.abs(y).max())).astype(np.float32)


def synth_sneaker_squeak(dur=0.14):
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    f = 2250.0 + 420.0 * np.sin(2 * np.pi * 12.0 * t)
    env = np.sin(np.pi * t / dur) ** 0.7
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env
    return (y * 0.5).astype(np.float32)


def synth_thud(dur=0.22, f0=95.0):
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    freq = f0 * np.exp(-t * 14.0) + 38.0
    y = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 18.0)
    n = np.random.default_rng(21).standard_normal(len(t)).astype(np.float32) * np.exp(-t * 55.0) * 0.4
    out = y + n
    return (out / max(1e-6, np.abs(out).max())).astype(np.float32)


def synth_night_bed(dur):
    """Very subtle warm outdoor night park air + soft distant crickets."""
    rng = np.random.default_rng(99)
    n = int(dur * SR)
    # Soft band-limited breeze via cumulative-sum box filter (fast!)
    white = rng.standard_normal(n).astype(np.float32)
    cs = np.cumsum(np.insert(white, 0, 0.0))
    win = 48
    breeze = (cs[win:] - cs[:-win]) / win
    breeze = np.pad(breeze, (0, n - len(breeze)))
    breeze /= max(1e-6, np.abs(breeze).max())

    # Very gentle distant park crickets (4.2 kHz pulsed softly)
    t = np.arange(n, dtype=np.float32) / SR
    pulse = np.clip(np.sin(2 * np.pi * 2.2 * t), 0, 1) * np.clip(np.sin(2 * np.pi * 26.0 * t), 0, 1)
    crickets = 0.08 * np.sin(2 * np.pi * 4250.0 * t) * pulse
    return (0.45 * breeze + crickets).astype(np.float32)


def normalize_peak(x, target_db=-3.0):
    pk = float(np.abs(x).max())
    return x * (db(target_db) / max(1e-6, pk))


def main():
    ev_doc = json.loads((PROJ / "events.json").read_text(encoding="utf-8"))
    dur = float(ev_doc["total_sec"])
    ev = {k: float(v["sec"]) for k, v in ev_doc["events"].items()}

    m = Mix(dur)

    # Load studio library sounds
    whoosh_quick = m.load("whoosh_quick")
    whoosh_short = m.load("whoosh_short")
    whoosh_air = m.load("whoosh_air")
    pop_b = m.load("pop_b")
    pop_c = m.load("pop_c")
    pop_soft = m.load("pop_soft")
    pop_soft_in = m.load("pop_soft_in")
    riser_burst = m.load("riser_burst")
    rockslide = m.load("rockslide")
    explosion = m.load("explosion")
    shock_sting = m.load("gen_shock_sting")

    # Load our 5 new ElevenLabs audios (cached in sfx/ so never paid twice!)
    v_watch = normalize_peak(m.load("voz/brian_watch-this"), -1.5)
    v_ow = normalize_peak(m.load("voz/kyle_ow"), -1.0)
    v_wait = normalize_peak(m.load("voz/kyle_wait-no-aaah"), -1.0)
    sfx_smack = normalize_peak(m.load("gen_flipflop_smack"), -1.5)
    sfx_creak_pop = normalize_peak(m.load("gen_rim_creak_pop"), -2.0)

    # Procedural accents
    bounce1 = synth_basketball_bounce(0.30, 152.0)
    bounce2 = synth_basketball_bounce(0.24, 162.0)
    clang_sm = synth_rim_clang(0.36, 420.0)
    clang_big = synth_rim_clang(0.55, 290.0)
    squeak = synth_sneaker_squeak(0.14)
    thud = synth_thud(0.22, 95.0)
    thud_heavy = synth_thud(0.32, 68.0)

    # 1. Subtle outdoor night bed — ducked under speech AND silenced before S6's ball drop!
    bed = synth_night_bed(dur)
    bed_env = Mix.ramp([
        (0.0, -24),
        (ev["brian_watch_this"] - 0.1, -24),
        (ev["brian_watch_this"], -36),
        (ev["brian_watch_this"] + 1.0, -36),
        (ev["brian_watch_this"] + 1.2, -24),
        (ev["kyle_wait_no"] - 0.1, -24),
        (ev["kyle_wait_no"], -36),
        (ev["kyle_stuck"], -26),
        (11.15, -26),
        (11.22, -54),   # 0.35 s deliberate silence in S6 before the creak!
        (11.60, -54),
        (12.20, -28),
        (dur, -28),
    ])
    m.loop(bed, 0.0, dur - 0.02, bed_env)

    # 2. S1: jump_miss
    m.put(squeak, ev["josh_jump"] - 0.12, -10.0, fade=0.01)
    m.put(whoosh_quick, ev["josh_jump"] - 0.04, -5.0, fade=0.01)
    m.put(thud, ev["josh_land"], -8.0, fade=0.01)

    # 3. S2: slipper_kick — Brian "Watch this!" + flick + catch + wind-up riser
    # "Watch" begins at 0.16s in the wav -> trim ofs=0.12 so it syncs cleanly with mouth `talk`!
    m.put(v_watch, ev["brian_watch_this"], 1.5, fade=0.015, ofs=0.12, length=1.10)
    m.put(whoosh_short, ev["slipper_kick"] - 0.02, -4.5, fade=0.01)
    m.put(pop_soft_in, ev["slipper_kick"], -6.0, fade=0.01)
    m.put(pop_c, ev["slipper_catch"], -4.0, fade=0.01)
    m.put(riser_burst, max(0.0, ev["throw1"] - 1.15), -9.5, fade=0.04, ofs=1.15, length=1.16)

    # 4. S3: smack_and_stick — Throw -> ElevenLabs flip-flop face smack + Kyle "OW!" -> slide sticks on rim!
    m.put(whoosh_air, ev["throw1"] - 0.05, -4.0, fade=0.02, length=0.45)
    m.put(sfx_smack, ev["smack_kyle"] - 0.03, 0.5, fade=0.01, length=0.95)
    # In kyle_ow.wav, [gasps] is 0.0..0.64 and "OW!" starts at 0.72 -> trim ofs=0.66 so "OW!" hits DEAD ON smack!
    m.put(v_ow, ev["kyle_ow"], 2.0, fade=0.015, ofs=0.66, length=0.90)
    m.put(pop_b, ev["slide1_stick"], -4.5, fade=0.01, length=0.4)
    m.put(clang_sm, ev["slide1_stick"], -6.5, fade=0.01)

    # 5. S4: pile_grows — 3 crisp escalating throws: slide 2 -> bottle+bag -> PARK BENCH!
    m.put(whoosh_quick, ev["throw_slide2"] - 0.02, -5.0, fade=0.01)
    m.put(pop_c, ev["stick_slide2"], -4.5, fade=0.01)
    m.put(clang_sm, ev["stick_slide2"], -7.5, fade=0.01)

    m.put(whoosh_short, ev["throw_bag"] - 0.03, -4.0, fade=0.01)
    m.put(thud, ev["stick_bag"], -4.5, fade=0.01)
    m.put(pop_b, ev["stick_bag"], -5.0, fade=0.01, length=0.35)
    m.put(clang_big, ev["stick_bag"], -6.5, fade=0.01)

    m.put(whoosh_air, ev["throw_bench"] - 0.05, -3.5, fade=0.02, length=0.5)
    m.put(thud_heavy, ev["stick_bench"], -2.0, fade=0.01)
    m.put(rockslide, ev["stick_bench"], -7.5, fade=0.02, ofs=0.1, length=0.55)
    m.put(clang_big, ev["stick_bench"], -4.5, fade=0.01)

    # 6. S5: throw_kyle — Kyle "Wait, no— AAAH!" -> heave -> POF upside-down into the rim pile!
    # "Wait," starts at 0.16s, "AAAH!" 1.20..2.00s -> ofs=0.12 lands "Wait, no—" on lift and "AAAH!" on flight!
    m.put(v_wait, ev["kyle_wait_no"], 2.2, fade=0.015, ofs=0.12, length=1.82)
    m.put(whoosh_air, ev["throw_kyle"] - 0.04, -5.0, fade=0.02, length=0.55)
    m.put(thud_heavy, ev["kyle_stuck"], -1.5, fade=0.01)
    m.put(explosion, ev["kyle_stuck"], -9.5, fade=0.02, ofs=0.04, length=0.6)
    m.put(clang_big, ev["kyle_stuck"], -4.0, fade=0.01)
    m.put(pop_soft, ev["kyle_stuck"] + 0.04, -5.0, fade=0.01)

    # 7. S6: ball_drops — deliberate silence -> ElevenLabs rim creak + pop -> two crisp basketball bounces!
    m.put(sfx_creak_pop, ev["rim_creak"] - 0.05, 0.5, fade=0.02, length=1.55)
    m.put(bounce1, ev["bounce1"], -2.0, fade=0.005)
    m.put(bounce2, ev["bounce2"], -4.5, fade=0.005)

    # 8. S7: final_reaction — crisp comedic shock sting on Brian's expression snap!
    m.put(shock_sting, ev["shock_sting"], -3.5, fade=0.02, length=1.45)

    # Master to ~ -14 LUFS with gentle soft-clipping limiter so speech & impacts punch cleanly alongside the real clip!
    sig = m.mix.copy()
    active = sig[np.abs(sig) > 1e-4]
    rms = float(np.sqrt((active ** 2).mean())) if len(active) else 1e-3
    target_rms = db(-15.5)  # ~ -14 LUFS perceived
    sig = sig * (target_rms / max(1e-6, rms))
    # Smooth tanh soft limiter (ceiling -1.2 dBFS = 0.87)
    ceil = db(-1.2)
    sig = ceil * np.tanh(sig / ceil)

    out_wav = PROJ / "roblox_audio.wav"
    st = np.stack([sig, sig], 1)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())

    pub_wav = ROOT / "public" / "funny-stuck-ball_roblox_audio.wav"
    shutil.copy2(out_wav, pub_wav)
    final_rms = float(np.sqrt((sig[np.abs(sig) > 1e-4] ** 2).mean()))
    final_pk = float(np.abs(sig).max())
    print(f"wrote {out_wav} & {pub_wav}: {dur:.2f} s, peak {20 * np.log10(final_pk):.1f} dBFS, active RMS {20 * np.log10(final_rms):.1f} dB")


if __name__ == "__main__":
    main()
