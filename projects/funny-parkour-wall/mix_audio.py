"""Synced meme audio mix for funny-parkour-wall.
Reads frame-exact cues from events.json, places our 11 auditioned sfx/meme_*.wav files + studio sfx sweeteners,
masters to ~-14.5 LUFS with soft limiting (-1.5 dBFS peak), and copies to public/funny-parkour-wall_roblox_audio.wav.
"""
import json
import os
import shutil
import sys
import wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(STUDIO, "scripts"))
os.chdir(STUDIO)

from remix_audio import Mix, SR, db  # noqa: E402


def main():
    ev = json.load(open(os.path.join(HERE, "events.json"), encoding="utf-8"))
    dur = float(ev["totalSec"])
    c = ev["cues"]

    m = Mix(dur)

    # Load our auditioned reusable meme SFX pack + studio sweeteners
    footsteps = m.load("meme_footsteps_run")
    screech = m.load("meme_tire_screech")
    whistle = m.load("meme_police_whistle")
    parkour = m.load("meme_parkour")
    chase_beat = m.load("meme_parkour_beat")
    wow = m.load("meme_wow")
    knock = m.load("meme_window_knock")
    win_slide = m.load("meme_window_slide")
    your_order = m.load("meme_your_order")
    bag_rustle = m.load("meme_bag_rustle")
    cool_drop = m.load("meme_cool_beat_drop")

    whoosh_q = m.load("whoosh_quick")
    whoosh_a = m.load("whoosh_air")
    pop_soft = m.load("pop_soft")
    pop_b = m.load("pop_b")
    shutter = m.load("camera_shutter")
    city_bed = m.load("gen_river_city")

    # Subtle sunlit urban ambience in quiet alleys & 20th-floor moments (ducked completely for comedy pauses & finale beat)
    m.loop(city_bed, 0.0, dur, m.ramp([
        (0.0, -28.0),
        (2.8, -28.0),
        (3.2, -48.0),
        (5.9, -48.0),
        (6.6, -29.0),
        (10.3, -29.0),
        (10.5, -52.0),
        (dur, -52.0),
    ]))

    # S1: Fast alley footsteps -> hard cartoon brake screech skid!
    m.put(footsteps, c["run_start"], gain=-1.5, fade=0.015, length=0.82)
    m.put(footsteps, c["run_start"] + 0.72, gain=-2.5, fade=0.02, length=0.25)
    m.put(screech, c["skid_start"], gain=0.5, fade=0.015)
    m.put(whoosh_q, c["skid_start"] + 0.02, gain=-7.5, fade=0.01)

    # S2: Brian shocked -> smug smirk pop!
    m.put(pop_soft, c["smirk_pop"], gain=-2.5, fade=0.008)

    # S3: Officer Kyle shrill police whistle blast!
    m.put(whistle, c["whistle_start"], gain=0.0, fade=0.012, length=0.62)

    # S4: Brian leaps sideways onto wall -> iconic "PARKOUR!" shout + upbeat chase beat!
    m.put(parkour, c["parkour_shout"], gain=2.0, fade=0.01)
    m.put(whoosh_a, c["parkour_shout"] + 0.04, gain=-6.5, fade=0.02, length=0.65)

    # S4-S5: Energetic parkour climb chase beat (loops seamlessly across wall launch & 21-story climb)
    beat_start = c["chase_beat_start"]
    beat_end = c["chase_beat_end"]
    t = beat_start
    while t < beat_end:
        rem = beat_end - t
        m.put(chase_beat, t, gain=-1.0, fade=0.02, length=min(len(chase_beat) / SR, rem))
        t += len(chase_beat) / SR - 0.03

    # S6: Comedic pause -> Officer Guard mesmerized "Wow."
    m.put(wow, c["guard_wow"], gain=2.0, fade=0.01)

    # S7: High-speed vertical facade sprint -> crisp brake screech -> knock-knock on 20th-floor window!
    m.put(chase_beat, c["facade_beat_start"], gain=-2.0, fade=0.02, length=0.92)
    m.put(whoosh_q, c["facade_beat_start"], gain=-7.0, fade=0.01)
    m.put(screech, c["facade_brake"], gain=-3.0, fade=0.015, ofs=0.05, length=0.38)
    m.put(knock, c["window_knock"], gain=1.5, fade=0.01)

    # S8: Josh slides window open & freezes in shock!
    m.put(win_slide, c["window_slide"], gain=0.5, fade=0.012)
    m.put(pop_b, c["window_slide"] + 0.34, gain=-7.0, fade=0.01)

    # S9: Brian casually hands over the bag -> "Your order." + crisp paper bag rustle!
    m.put(your_order, c["your_order"], gain=2.0, fade=0.01)
    m.put(bag_rustle, c["bag_rustle"], gain=1.0, fade=0.01)

    # S10: Iconic cool Thug-Life beat drop on the held vertigo finale!
    m.put(cool_drop, c["cool_beat_drop"], gain=2.0, fade=0.01)
    m.put(shutter, c["cool_beat_drop"], gain=-11.0, fade=0.01, length=0.25)

    # Master: gentle soft-clip saturation / loudness polish (~ -14 dB RMS, -1.5 dBFS peak)
    sig = m.mix.copy()
    pk = max(1e-6, float(np.max(np.abs(sig))))
    sig = sig / pk * 1.15
    sig = np.tanh(sig) / np.tanh(1.15) * db(-1.5)

    out_proj = os.path.join(HERE, "roblox_audio.wav")
    out_pub = os.path.join(STUDIO, "public", "funny-parkour-wall_roblox_audio.wav")
    st = np.stack([sig, sig], axis=1)
    with wave.open(out_proj, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
    shutil.copyfile(out_proj, out_pub)
    rms = float(np.sqrt(np.mean(sig[np.abs(sig) > 1e-4] ** 2)))
    print(f"wrote {out_proj} & {out_pub}: {dur:.2f} s, peak -1.5 dBFS, RMS {20*np.log10(rms):.1f} dB")


if __name__ == "__main__":
    main()
