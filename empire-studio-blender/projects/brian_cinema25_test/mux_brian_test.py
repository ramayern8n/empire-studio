"""Quick cinema audio + MP4 muxer for Brian Cinema 2.5 5-second test showcase (0 ElevenLabs credits!)."""
import math
import subprocess
import wave
from pathlib import Path
import numpy as np

STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ = STUDIO / "projects" / "brian_cinema25_test"
SFX = STUDIO / "sfx"
SR, FPS, FRAMES = 48000, 30, 150
N = int(SR * FRAMES / FPS)
t = np.arange(N, dtype=np.float32) / SR

# Dark cinematic bass drone + dramatic surge hit at frame 51 (t=1.70s)!
mix = np.zeros((N, 2), dtype=np.float32)
drone = (0.14 * np.sin(2 * math.pi * 65.41 * t) + 0.08 * np.sin(2 * math.pi * 130.81 * t) + 0.04 * np.sin(2 * math.pi * 196.0 * t))
env = np.minimum(1.0, t / 0.35) * np.clip((5.0 - t) / 0.45, 0.0, 1.0)
mix[:, 0] += drone * env
mix[:, 1] += drone * env

# Sub bass drop right at frame 51 (t=1.68s) when the 3D code walls erupt!
i0 = int(1.68 * SR)
tn = np.arange(int(1.6 * SR), dtype=np.float32) / SR
sub = np.sin(2 * math.pi * (120.0 * tn - 48.0 * (tn ** 1.4))) * np.exp(-tn * 2.4) * 0.55
mix[i0:i0 + len(sub), 0] += sub
mix[i0:i0 + len(sub), 1] += sub

def add_sfx(fname, t_s, gain):
    p = SFX / fname
    if not p.exists():
        return
    tmp = PROJ / "_tmp.wav"
    subprocess.run(["ffmpeg", "-y", "-i", str(p), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(tmp)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(str(tmp), "rb") as wf:
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    tmp.unlink(missing_ok=True)
    s0 = int(t_s * SR); s1 = min(N, s0 + len(arr))
    if s1 > s0:
        mix[s0:s1, 0] += arr[:s1 - s0] * gain
        mix[s0:s1, 1] += arr[:s1 - s0] * gain

add_sfx("riser_fear.wav", 0.25, 0.72)
add_sfx("gen_shock_sting.wav", 1.66, 0.90)
add_sfx("whoosh_air.wav", 1.72, 0.65)

pk = float(np.max(np.abs(mix))) + 1e-6
if pk > 0.9:
    mix *= 0.9 / pk

wav_p = PROJ / "brian_25_audio.wav"
with wave.open(str(wav_p), "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(np.clip(mix * 32767.0, -32768, 32767).astype(np.int16).tobytes())

out_mp4 = PROJ / "brian_cinema25_test.mp4"
subprocess.run([
    "ffmpeg", "-y", "-framerate", str(FPS), "-i", str(PROJ / "frames" / "frame_%04d.png"),
    "-i", str(wav_p), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
    "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4)
], check=True)
print(f"[DONE] {out_mp4} ({out_mp4.stat().st_size // 1024} KB)")
