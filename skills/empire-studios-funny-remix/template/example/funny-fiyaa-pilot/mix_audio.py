"""Sound for the Roblox part of the FIYAA pilot (12.5 s). Events are placed by hand against the shot timeline
(shot starts: s1 0.0, s2 2.0, s3 3.5, s4 5.0, s5 6.5, s6 9.0, s7 10.5 s). Writes projects/funny-fiyaa-pilot/roblox_audio.wav (48 kHz stereo).
usage (from the studio folder): .venv/Scripts/python projects/funny-fiyaa-pilot/mix_audio.py"""
import subprocess, wave, os
import numpy as np, imageio_ffmpeg
SR = 48000; DUR = 12.5; N = int(DUR * SR)
FF = imageio_ffmpeg.get_ffmpeg_exe()
def load(name):
    raw = subprocess.run([FF, "-v", "error", "-i", f"sfx/{name}.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
def db(x): return 10 ** (x / 20)
mix = np.zeros(N, np.float32)
def put(x, t, gain=0.0, fade=0.02, ofs=0.0, length=None):
    """add sound x at time t (s): skip `ofs` s of the file, play `length` s, gain in dB, short fades"""
    a = int(ofs * SR); x = x[a:a + int(length * SR)] if length else x[a:]
    x = x.copy() * db(gain); f = max(1, int(fade * SR)); f = min(f, len(x) // 2)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    i = int(t * SR); j = min(N, i + len(x))
    if i < N: mix[i:j] += x[:j - i]
def loop(x, t0, t1, env):
    """a background layer from t0 to t1; env(t) gives the gain in dB at each second"""
    n = int((t1 - t0) * SR); y = np.resize(x, n)
    tt = t0 + np.arange(n) / SR
    g = np.array([db(env(float(t))) for t in tt[::480]], np.float32); g = np.interp(np.arange(n), np.arange(0, n, 480)[:len(g)], g)
    i = int(t0 * SR); mix[i:i + n] += y * g
def ramp(pts):
    ts, gs = zip(*pts); return lambda t: float(np.interp(t, ts, gs))

fire, hiss, whoosh, whoosh_q = load("fire"), load("hiss"), load("whoosh_air"), load("whoosh_short")
boom, rocks, panic, cheer = load("explosion"), load("rockslide"), load("crowd_panic"), load("crowd_cheer")
burst, glass, pop = load("riser_burst"), load("glass_rattle"), load("pop_b")

# 0.0-2.0 s1: the chef squirts (a short hiss), room tone is the quiet fire-less hush
put(hiss, 0.7, -8, ofs=0.3, length=0.7, fade=0.15)
# s2: ignition on frame 17 of the shot = 2.57 s
put(whoosh_q, 2.52, -2); put(pop, 2.55, -8); put(boom, 2.55, -14, length=0.9, fade=0.3)
# fire bed: starts at the ignition, swells with the fireball (3.5-5.0), ducks on the whip, roars again, then DIES for the silence
loop(fire, 2.55, 9.2, ramp([(2.55, -24), (3.5, -16), (5.0, -6), (5.2, -14), (6.5, -10), (7.2, -3), (7.35, -60), (8.2, -60), (8.6, -26), (9.2, -34)]))
# s4: whip pan at 5.0 s and the crowd's gasp
put(whoosh, 4.98, -1)
put(cheer, 5.1, -12, length=1.6, fade=0.4)
# s5: the build and the break at frame 22 of the shot = 7.23 s
put(burst, 6.03, -4, ofs=1.1, length=1.2, fade=0.01)
put(boom, 7.2, 0, length=2.2, fade=0.05); put(rocks, 7.3, -5, length=2.4, fade=0.1)
put(panic, 7.3, -9, length=1.5, fade=0.25)
# silence ~7.9-8.3 then embers and a falling-metal plink in s6
put(glass, 9.55, -8, length=0.5, fade=0.01)
# s7: a baby's delighted "ooooh": a sine glide with vibrato and a formant-ish second partial (synthesised; no recording exists)
t = np.arange(int(1.0 * SR)) / SR
f0 = 520 + 260 * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) + 12 * np.sin(2 * np.pi * 6.5 * t)
ph = 2 * np.pi * np.cumsum(f0) / SR
ooh = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.sin(np.pi * np.clip(t / 1.0, 0, 1)) ** 1.5
put(ooh.astype(np.float32), 11.1, -17, fade=0.05)
loop(fire, 10.5, 12.5, ramp([(10.5, -30), (12.5, -26)]))
# master: peak to -1.5 dBFS (the original is loud, about -13 dB RMS in the fire)
mix *= db(-1.5) / max(1e-6, float(np.abs(mix).max()))
out = os.path.join("projects", "funny-fiyaa-pilot", "roblox_audio.wav")
st = np.stack([mix, mix], 1); w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
rms = float(np.sqrt((mix[np.abs(mix) > 1e-4] ** 2).mean()))
print(f"wrote {out}: {DUR} s, peak -1.5 dBFS, RMS while sounding {20 * np.log10(rms):.1f} dB")
