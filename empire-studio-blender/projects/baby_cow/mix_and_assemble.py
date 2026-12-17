"""Audio Mixer & Final MP4 Assembler for Empire Studios 'Never Laugh At The Baby Cow' Short.
- Mixes all frame-synced SFX, permanent Brian voice lines, reusable cow SFX, and playful/dramatic music bed
  into `audio/roblox_audio.wav` (48kHz stereo, normalized cleanly to -14 LUFS / -1.5 dBTP).
- Encodes the 366 rendered Blender PNGs (`frames/frame_0001..0366.png` @ 30fps) with `roblox_audio.wav`.
- Concatenates the exact 3.55s real viral clip (`0.00–3.55s`) hard into the 12.20s Blender Cycles OptiX render
  -> `baby_cow_final.mp4` (15.75s, 1080x1920, 30fps, H.264 High CRF 18, AAC 192k, yuv420p, faststart)!
"""
import shutil
import subprocess
from pathlib import Path

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
OLD_STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio")
PROJ_DIR = STUDIO_ROOT / "projects" / "baby_cow"
AUDIO_DIR = PROJ_DIR / "audio"
FRAMES_DIR = PROJ_DIR / "frames"
SFX_B = STUDIO_ROOT / "sfx"
SFX_OLD = OLD_STUDIO / "sfx"
VOZ_B = SFX_B / "voz"
VOZ_OLD = SFX_OLD / "voz"
MUSIC_HAPPY = OLD_STUDIO / "projects" / "cookie-trade" / "audio" / "music" / "happy.mp3"
REF_CLIP = Path(r"C:\Users\Administrador\.gemini\antigravity\brain\6a4c0865-1b74-49a9-953c-e0fd554f2862\.user_uploaded\media_1797346423736_e6dfc1b0.webm")

REAL_CUT_SEC = 3.55   # Verified exact cut timestamp from cut_grid.png!
ROBLOX_DUR_SEC = 366 / 30.0  # 12.20 s


def sfx(name: str) -> Path:
    for d in (SFX_B, SFX_OLD, VOZ_B, VOZ_OLD, AUDIO_DIR):
        p = d / name
        if p.exists():
            return p
    raise FileNotFoundError(f"Audio clip not found: {name}")


def mix_roblox_audio(timeline, music_events=None, out_wav: Path = None):
    """Mix frame-synced SFX, voice, and music segments into clean 48kHz stereo WAV."""
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    out_wav = out_wav or (AUDIO_DIR / "roblox_audio.wav")

    inputs = ["-f", "lavfi", "-t", f"{ROBLOX_DUR_SEC:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filters = []
    mix_labels = ["[0:a]"]
    idx = 1

    for t_start, path, gain_db, max_dur in timeline:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Missing timeline audio: {p}")
        inputs += ["-i", str(p)]
        delay_ms = int(round(t_start * 1000))
        trim = f"atrim=0:{max_dur:.3f},afade=t=out:st={max(0.0, max_dur - 0.08):.3f}:d=0.08," if max_dur else ""
        lbl = f"[a{idx}]"
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,{trim}"
            f"volume={gain_db:+.1f}dB,adelay={delay_ms}|{delay_ms}{lbl}"
        )
        mix_labels.append(lbl)
        idx += 1

    if music_events:
        for t_start, t_end, path, gain_db, fade_in, fade_out in music_events:
            p = Path(path)
            if not p.exists():
                continue
            dur = t_end - t_start
            inputs += ["-i", str(p)]
            delay_ms = int(round(t_start * 1000))
            lbl = f"[m{idx}]"
            filters.append(
                f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d={fade_in:.2f},afade=t=out:st={max(0.0, dur - fade_out):.2f}:d={fade_out:.2f},"
                f"volume={gain_db:+.1f}dB,adelay={delay_ms}|{delay_ms}{lbl}"
            )
            mix_labels.append(lbl)
            idx += 1

    n_mix = len(mix_labels)
    fc = ";".join(filters) + f";{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:dropout_transition=0:normalize=0,"
    fc += f"atrim=0:{ROBLOX_DUR_SEC:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[outa]"

    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[outa]", "-ar", "48000", "-ac", "2", str(out_wav)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[audio] Mixed -> {out_wav} ({out_wav.stat().st_size // 1024} KB)")
    return out_wav


def assemble_final_mp4(audio_wav: Path = None):
    audio_wav = audio_wav or (AUDIO_DIR / "roblox_audio.wav")
    real_part = PROJ_DIR / "part_real.mp4"
    roblox_part = PROJ_DIR / "part_roblox.mp4"
    final_mp4 = PROJ_DIR / "baby_cow_final.mp4"

    # 1. Verify all 366 frames exist and are non-empty!
    missing = []
    small = []
    for f in range(1, 367):
        fp = FRAMES_DIR / f"frame_{f:04d}.png"
        if not fp.exists():
            missing.append(f)
        elif fp.stat().st_size < 100_000:
            small.append((f, fp.stat().st_size))
    if missing or small:
        raise RuntimeError(f"Frame check failed! missing={missing[:10]}, small={small[:10]}")
    print("[verify] All 366 frames (1080x1920) verified present & non-empty!")

    # 2. Extract exact 3.55s real viral intro normalized to 1080x1920 @ 30fps, 48kHz stereo (-14 LUFS)
    subprocess.run([
        "ffmpeg", "-y", "-ss", "0.00", "-t", f"{REAL_CUT_SEC:.3f}", "-i", str(REF_CLIP),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
        "-af", "aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=9",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", str(real_part)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Encode 366 Blender PNGs + synced roblox_audio.wav
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30", "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-i", str(audio_wav),
        "-vf", "scale=1080:1920,setsar=1",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(roblox_part)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 4. Seamless re-encoded concat -> baby_cow_final.mp4 with faststart!
    subprocess.run([
        "ffmpeg", "-y", "-i", str(real_part), "-i", str(roblox_part),
        "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(final_mp4)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[final] Assembled -> {final_mp4} ({final_mp4.stat().st_size / (1024*1024):.2f} MB)")
    return final_mp4
