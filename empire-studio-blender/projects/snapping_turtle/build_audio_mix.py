"""Cut Brian's ElevenLabs take into 7 permanent reusable WAV clips in sfx/voz/ and mix frame-synced roblox_audio.wav."""
import shutil
import subprocess
import sys
from pathlib import Path

PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\snapping_turtle")
sys.path.insert(0, str(PROJ_DIR))
import mix_and_assemble as ma

RAW_WAV = ma.AUDIO_DIR / "brian_raw_take.wav"
SFX = ma.SFX_DIR
VOZ_B = ma.VOZ_DIR_B
VOZ_OLD = ma.VOZ_DIR_OLD


def cut_and_save(name: str, t0: float, t1: float, speed: float = 1.0):
    dst_b = VOZ_B / f"{name}.wav"
    dst_o = VOZ_OLD / f"{name}.wav"
    af = f"atempo={speed:.3f}" if abs(speed - 1.0) > 0.01 else "anull"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(RAW_WAV),
         "-af", af, "-ar", "48000", "-ac", "1", str(dst_b)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    shutil.copy2(dst_b, dst_o)
    print(f"  [saved reusable voice] {dst_b.name} ({t1 - t0:.2f}s)")
    return dst_b


if __name__ == "__main__":
    print("Saving 7 reusable Brian voice clips to sfx/voz/ ...")
    v_scream  = cut_and_save("brian_scream_playful", 0.04, 1.98, speed=1.22)  # crisp 1.55s playful scream
    v_fake    = cut_and_save("brian_its_fake_laugh", 2.36, 4.62, speed=1.15)  # snappy ~1.95s "It's fake! Hahaha!"
    v_taunt   = cut_and_save("brian_nyah_taunt",     5.02, 6.34, speed=1.00)  # 1.32s "Nyah nyah nyah nyah nyah!"
    v_huh     = cut_and_save("brian_huh",            6.96, 7.22, speed=1.00)  # 0.26s "Huh?"
    v_meh     = cut_and_save("brian_meh",            7.74, 8.04, speed=1.00)  # 0.30s "Meh."
    v_nice    = cut_and_save("brian_ooh_nice",       8.46, 9.48, speed=1.15)  # ~0.88s "Ooh, nice!"
    v_chuckle = cut_and_save("brian_smug_chuckle",  10.02, 11.20, speed=1.00) # 1.18s "Hehehe, ooh!"
    v_giggle  = cut_and_save("brian_short_laugh",    3.86, 4.46, speed=1.15)  # 0.52s cocky laugh before head lunge

    # Exact frame-synced timeline (331 frames @ 30fps = 11.033s)
    timeline = [
        (0.04, v_scream,  +1.5),                # f1:   Mock scream during fake bite
        (1.60, v_fake,    +2.0),                # f48:  "It's fake! Hahaha!"
        (3.00, SFX / "whoosh_quick.wav", -2.5), # f90:  Tossing fake arm offscreen
        (3.62, v_taunt,   +2.0),                # f109: "Nyah nyah nyah nyah nyah!"
        (5.16, SFX / "bite_snap_clean.wav", +3.0), # f155: Clean turtle CHOMP on real hand!
        (5.24, SFX / "pop_c.wav", +1.5),        # f157: Smoke puff + hand detaches!
        (5.85, SFX / "pop_soft.wav", -3.0),     # f176: Detached square hand hits concrete floor
        (6.24, v_huh,     +2.5),                # f187: "Huh?"
        (6.92, v_meh,     +2.5),                # f208: "Meh."
        (7.58, SFX / "pop_c.wav", +2.5),        # f227: Clean Foley POP as fake arm attaches to wrist!
        (7.72, v_nice,    +2.5),                # f232: "Ooh, nice!"
        (8.28, v_giggle,  +1.8),                # f248: Cocky laugh leaning over turtle
        (8.74, SFX / "whoosh_short.wav", -1.0), # f262: Rocket neck shooting up!
        (8.84, SFX / "bite_chomp_clean.wav", +3.5), # f265: Clean BIG HEAD CHOMP!
        (9.04, SFX / "pop_b.wav", +1.5),        # f271: Head-swap white smoke puff!
        (9.35, v_chuckle, +2.5),                # f280: Turtle-Brian "Hehehe, ooh!"
        (9.85, SFX / "whoosh_quick.wav", -9.5), # f295: Headless Brian waving fake arm
        (10.50, SFX / "whoosh_quick.wav", -9.5),# f315: Headless Brian waving fake arm
    ]
    ma.mix_roblox_audio(timeline)
