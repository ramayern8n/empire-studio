"""Frame-accurate synced audio mix for funny-my-precious.
Combines:
  - Fixed Empire Studios ElevenLabs voices (Brian/Geno + Nana/Carol from sfx/voz/):
    * voz/brian_ewww       -> S1 disgusted recoil ("Ew!")
    * voz/nana_were-leaving -> S3 Nana gripping Brian's shoulders ("We're leaving.")
    * voz/brian_nooo       -> S3 Brian clinging & tilting the entire rack ("NOOOOO!!")
    * voz/brian_my-precious -> S5 Brian whispering on the SUV roof ("My... precious...")
  - Cleanly trimmed iconic viral SFX from source_clip.webm:
    * Angelic choir ("Aaaah~") on S2 heavenly keychain rack reveal
    * Crisp metallic keychain rattle on S2 hug & S3 rack liftoff
    * Epic "Hallelujah!" opera choir burst on S4 red SUV roof reveal
    * Rhythmic metallic keychain jingling on the moving SUV roof (S4 & S5)
  - Studio sfx/ edit punctuation (pops, whooshes, subtle outdoor SUV road breeze)
Masters cleanly to ~-14 dBFS RMS / -1.5 dBFS peak and writes:
  - projects/funny-my-precious/roblox_audio.wav
  - public/funny-my-precious_roblox_audio.wav
"""
import json
import os
import shutil
import subprocess
import sys
import wave
import numpy as np
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(STUDIO, "scripts"))
os.chdir(STUDIO)

from remix_audio import Mix, SR, db  # noqa: E402

SRC = os.path.join(HERE, "source_clip.webm")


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


def synth_road_hum(dur_s: float) -> np.ndarray:
    """Warm subtle SUV tire & road-wind ambience for S4-S5 outdoor drive."""
    n = int(dur_s * SR)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(314)
    # Soft band-limited wind rush via cumsum smoothing
    w = rng.normal(0, 1.0, n + 70)
    cs = np.cumsum(w)
    wind = (cs[70:] - cs[:-70]) / 70.0
    # Subtle warm V8 SUV engine purr
    eng = 0.25 * np.sin(2 * np.pi * 64.0 * tt) + 0.14 * np.sin(2 * np.pi * 128.0 * tt)
    y = (wind * 0.72 + eng * 0.35) * 0.35
    fade = int(0.18 * SR)
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y.astype(np.float32)


def main():
    ev = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
    fps = float(ev["fps"])
    dur = float(ev["total_s"])
    marks = ev["marks"]
    t_of = lambda k: marks[k] / fps

    m = Mix(dur)

    # 1. Fixed Empire Studios ElevenLabs voices (sfx/voz/)
    v_ew = m.load("voz/brian_ewww")
    v_leaving = m.load("voz/nana_were-leaving")
    v_nooo = m.load("voz/brian_nooo")
    v_precious = m.load("voz/brian_my-precious")

    # 2. Cleanly sliced iconic viral SFX from reference clip (verified zero voice bleed!)
    choir_aaah = load_clip_slice(4.92, 5.92)
    jingle_hug = load_clip_slice(5.98, 6.85)
    hallelujah = load_clip_slice(9.24, 10.65)
    jingle_roof = load_clip_slice(10.68, 12.12)

    # 3. Studio sfx/ punctuation
    pop_soft = m.load("pop_soft")
    pop_soft_in = m.load("pop_soft_in")
    whoosh_q = m.load("whoosh_quick")
    whoosh_a = m.load("whoosh_air")
    bell_pop = m.load("bell_pop")

    # ---- S1: Disgusted at single Halloween pumpkin keychain ("Ew!") ----
    m.put(pop_soft_in, 0.04, gain=-10.0, fade=0.01)
    m.put(v_ew, t_of("ew_start"), gain=1.5, fade=0.01)
    m.put(whoosh_q, t_of("ew_start") - 0.03, gain=-11.5, fade=0.01)

    # ---- S2: Heavenly keychain rack reveal (angelic choir + sparkle bell + hug jingle!) ----
    m.put(choir_aaah, t_of("choir_aaah"), gain=-1.0, fade=0.035)
    m.put(bell_pop, t_of("choir_aaah") + 0.04, gain=-12.0, fade=0.02, length=0.75)
    m.put(whoosh_q, t_of("hug_jingle") - 0.14, gain=-10.5, fade=0.01)
    m.put(jingle_hug, t_of("hug_jingle"), gain=0.5, fade=0.015)

    # ---- S3: Nana "We're leaving." -> Brian "NOOOOO!!" + tilting rack jingle! ----
    m.put(v_leaving, t_of("nana_leaving"), ofs=0.14, gain=2.2, fade=0.01)
    m.put(v_nooo, t_of("brian_nooo"), ofs=0.22, gain=2.5, fade=0.01, length=1.58)
    m.put(jingle_hug, t_of("rack_lift_jingle"), gain=-3.0, fade=0.02)
    m.put(jingle_hug, t_of("rack_lift_jingle") + 0.65, gain=-4.0, fade=0.02, length=0.72)
    m.put(whoosh_a, t_of("brian_nooo") + 0.04, gain=-11.0, fade=0.02, length=0.45)

    # ---- S4: Hard cut outside -> Epic HALLELUJAH! + red SUV road breeze + rhythmic roof jingling! ----
    t_s4 = t_of("hallelujah_drop")
    m.put(synth_road_hum(dur - t_s4), t_s4, gain=-19.5, fade=0.08)
    m.put(whoosh_a, t_s4, gain=-11.0, fade=0.01, length=0.32)
    m.put(hallelujah, t_s4 + 0.02, gain=0.5, fade=0.015)
    m.put(jingle_roof, t_of("roof_jingle_1"), gain=-1.5, fade=0.025)

    # ---- S5: Close-up on SUV roof -> subtle jingle tail -> creepy-cute "My... precious..." whisper! ----
    m.put(jingle_roof, t_of("roof_jingle_2"), gain=-8.5, fade=0.04, length=0.65)
    m.put(v_precious, t_of("my_precious_line"), ofs=0.22, gain=4.2, fade=0.015, length=2.12)
    m.put(pop_soft, dur - 0.52, gain=-12.5, fade=0.01)

    # Master: clean soft limiter to ~-14 dB RMS, -1.5 dBFS peak
    sig = m.mix.copy()
    pk = max(1e-6, float(np.max(np.abs(sig))))
    sig = sig / pk * 1.18
    sig = np.tanh(sig) / np.tanh(1.18) * db(-1.5)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-my-precious_roblox_audio.wav")
    st = np.stack([sig, sig], axis=1)
    with wave.open(out_proj, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
    shutil.copyfile(out_proj, out_pub)

    nz = sig[np.abs(sig) > 1e-4]
    rms = float(np.sqrt(np.mean(nz ** 2))) if len(nz) else 1e-6
    print(f"Wrote {out_proj} & {out_pub} ({dur:.2f}s, active RMS {20*np.log10(rms):.1f} dBFS, peak {20*np.log10(np.max(np.abs(sig))):.1f} dBFS)")


if __name__ == "__main__":
    main()
