"""Slice Brian's new cow-reaction voice take & Giant Cow snort/moo into permanent reusable clips
in empire-studio-blender/sfx/ and empire-studio/sfx/, then mix the complete frame-synced
12.20s (366 frames @ 30fps) audio track `audio/roblox_audio.wav`.
"""
import shutil
import subprocess
import sys
from pathlib import Path

PROJ_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\baby_cow")
sys.path.insert(0, str(PROJ_DIR))
import mix_and_assemble as ma

RAW_BRIAN = ma.AUDIO_DIR / "brian_cow_raw.wav"
RAW_GIANT = ma.AUDIO_DIR / "cow_giant_moo.wav"
RAW_CALF = ma.AUDIO_DIR / "cow_calf_moo.wav"


def cut_save(src: Path, name: str, t0: float, t1: float, dest_dirs, speed: float = 1.0):
    af = f"atempo={speed:.3f}" if abs(speed - 1.0) > 0.01 else "anull"
    first_dst = dest_dirs[0] / f"{name}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(src),
         "-af", af, "-ar", "48000", "-ac", "1", str(first_dst)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    for d in dest_dirs[1:]:
        shutil.copy2(first_dst, d / f"{name}.wav")
    print(f"  [saved] {first_dst.name} ({t1 - t0:.2f}s @ {speed:.2f}x)")
    return first_dst


if __name__ == "__main__":
    print("Saving permanent reusable voice & cow SFX clips...")
    voz_dirs = [ma.VOZ_B, ma.VOZ_OLD]
    sfx_dirs = [ma.SFX_B, ma.SFX_OLD]

    # Exact timestamps verified from silencedetect + listening to brian_cow_raw.wav:
    v_whoa_scream = cut_save(RAW_BRIAN, "brian_whoa_scream", 0.00, 1.98, voz_dirs, speed=1.15)  # ~1.72s "Whoa! Aaaah!"
    v_haha_calf   = cut_save(RAW_BRIAN, "brian_laugh_baby_cow", 2.02, 5.58, voz_dirs, speed=1.18)  # ~3.01s "Haha! Wait! It's just a tiny baby cow!"
    v_uhoh        = cut_save(RAW_BRIAN, "brian_uh_oh", 6.26, 7.22, voz_dirs, speed=1.05)  # ~0.91s "Uh-oh..."
    v_ewww        = cut_save(RAW_BRIAN, "brian_ewww", 7.72, 8.54, voz_dirs, speed=1.00)  # ~0.82s "Ewww!"

    # Giant cow snort (0.38..0.72s) & booming moo (0.68..2.92s)
    s_snort       = cut_save(RAW_GIANT, "cow_giant_snort", 0.36, 0.72, sfx_dirs, speed=1.00)
    s_giant_moo   = cut_save(RAW_GIANT, "cow_giant_moo_clean", 0.68, 2.95, sfx_dirs, speed=1.00)
    s_calf_moo    = cut_save(RAW_CALF,  "cow_calf_moo_clean", 0.00, 1.45, sfx_dirs, speed=1.00)

    # Frame-to-seconds helper (30 fps): sec = (frame - 1) / 30.0
    # Beat 1 (f1..46 = 0.00..1.53s): Unlatch (f10=0.30s) -> Super leap onto roof (f19=0.60s) -> Land (f34=1.10s) + door opens (f28=0.90s)
    # Beat 2 (f47..96 = 1.53..3.20s): Glowing eyes appear (f47=1.53s) + Baby calf hops out (f62=2.03s) + cute calf moo!
    # Beat 3 (f97..132 = 3.20..4.40s): Brian on roof surprised -> bursts out laughing "Haha, wait! It's just a tiny baby cow!"
    # Beat 4 (f133..204 = 4.40..6.80s): Jump down (f133=4.40s) + mocking calf + rumble (f186=6.17s) + "Uh-oh..." (f190=6.30s)
    # Beat 5 (f205..254 = 6.80..8.46s): MASSIVE TRAILER EXPLOSION! (f205=6.80s) + Giant Cow emerges + terrified scream!
    # Beat 6 (f255..306 = 8.46..10.20s): Giant cow SNORT (f263=8.73s) -> HUGE WET FACE LICK + SALIVA SPLASH (f273=9.07s) -> Cap flips off (f283=9.40s) -> "Ewww!" (f292=9.70s)
    # Beat 7 (f307..366 = 10.20..12.20s): Deadpan wet slick-back Brian turns to camera -> Giant Cow booming "MOOOOO!" (f328=10.90s) + cap lands cute pop!

    timeline = [
        # (t_start_sec, path, gain_db, max_dur_sec_or_None)
        (0.28, ma.sfx("click.wav"),           +1.0, 0.25),   # f10: Latch pop
        (0.55, ma.sfx("whoosh_quick.wav"),    +2.5, 0.50),   # f18: Cartoon super-leap upward!
        (0.56, v_whoa_scream,                 +2.0, 1.35),   # f18: Brian "Whoa! Aaaah!"
        (0.92, ma.sfx("door_creak.wav"),      -1.0, 0.70),   # f29: Steel trailer door swings wide open
        (1.10, ma.sfx("pop_b.wav"),           +0.5, 0.35),   # f34: Lands on steel roof!
        (1.62, s_calf_moo,                    +2.5, 1.35),   # f50: Cute baby calf peeks out & moos!
        (2.05, ma.sfx("pop_soft.wav"),        +1.0, 0.35),   # f62: Cute hop off trailer floor into tall grass!
        (3.28, v_haha_calf,                   +2.8, 3.05),   # f99: "Haha! Wait! It's just a tiny baby cow!" (carries smoothly across roof -> jump down!)
        (4.42, ma.sfx("whoosh_short.wav"),    +0.5, 0.40),   # f134: Jumps down off roof
        (4.92, ma.sfx("pop_soft.wav"),        +0.0, 0.30),   # f149: Lands in grass
        (5.75, ma.sfx("riser_fear.wav"),      -3.0, 1.05),   # f173: Glowing eyes creep forward + ominous tension riser!
        (6.05, ma.sfx("rumble.wav"),          -2.5, 0.90),   # f183: Ground starts shaking (leaves room for Uh-oh!)
        (6.02, v_uhoh,                        +4.8, 0.85),   # f181: Brian crystal-clear nervous "Uh-oh..."
        (6.80, ma.sfx("explosion.wav"),       +4.0, 1.80),   # f205: MASSIVE TRAILER EXPLOSION!!
        (6.86, ma.sfx("rockslide.wav"),       +1.0, 1.50),   # f207: Flying steel panels & debris crash!
        (6.92, ma.sfx("gen_shock_sting.wav"), +0.5, 1.20),   # f209: Dramatic reveal sting for Giant Cow!
        (7.18, ma.sfx("brian_scream_playful.wav"), +1.5, 1.10),  # f216: Brian panicking seeing Giant Cow!
        (8.68, s_snort,                       +4.5, 0.45),   # f261: Giant cow angry SNORT right in Brian's face!
        (9.05, ma.sfx("gen_lick.wav"),        +4.0, 0.95),   # f272: HUGE WET TONGUE LICK UP BRIAN'S FACE!
        (9.18, ma.sfx("gen_splash_dive.wav"), -2.5, 0.65),   # f276: Wet water/saliva splash droplets!
        (9.42, ma.sfx("whoosh_quick.wav"),    +0.5, 0.40),   # f284: Purple ES cap flips spinning off Brian's head!
        (9.65, v_ewww,                        +3.5, 0.85),   # f291: Brian grossed out "Ewww!"
        (10.08, ma.sfx("pop_c.wav"),          +2.5, 0.30),   # f303: Purple ES cap plops snugly onto Baby Calf's head!
        (10.62, s_giant_moo,                  +4.8, 1.55),   # f320: Deep booming GIANT COW "MOOOOOO!!" during held ending!
    ]

    # Playful upbeat farm comedy music bed ONLY during the cute calf / laughing beats (1.60s..6.10s),
    # cutting dead silent right when the rumble / "Uh-oh..." hits for maximum comedy contrast!
    music_events = [
        (1.60, 6.15, ma.MUSIC_HAPPY, -13.5, 0.25, 0.30),
    ]

    out_wav = ma.mix_roblox_audio(timeline, music_events=music_events)
    print(f"[ready] Audio mix ready for inspection -> {out_wav}")
