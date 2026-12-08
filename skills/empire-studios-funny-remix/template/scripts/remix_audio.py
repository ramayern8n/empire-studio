"""Funny Remix sound helper: place library sounds against the shot timeline by hand, write one 48 kHz stereo wav.
usage in a project's own mix script (from the studio folder):
    import sys; sys.path.insert(0, "scripts")
    from remix_audio import Mix
    m = Mix(12.5)                                   # length of the Roblox part in seconds
    fire, hiss = m.load("fire"), m.load("hiss")     # sfx/<name>.wav
    m.put(hiss, 0.7, -8, ofs=0.3, length=0.7, fade=0.15)          # sound, time s, gain dB
    m.loop(fire, 2.5, 9.2, m.ramp([(2.5, -24), (5.0, -6), (9.2, -34)]))   # a bed whose level follows a curve
    m.write("projects/<name>/roblox_audio.wav")     # master: peak -1.5 dBFS
Then copy the wav to public/ and name it in final.json ("audio"). Place every event on a shot start or on the frame
of the action it belongs to (shot start s = frame / 30); aim for one sound hit every 1.2-2 s, silence is a tool too
(drop the bed for 0.3 s before the big moment). The library is in sfx/ (see docs/catalogue.md); anything missing is synthesised."""
import subprocess, wave
import numpy as np, imageio_ffmpeg

SR = 48000
def db(x): return 10 ** (x / 20)

class Mix:
    def __init__(self, dur):
        self.dur = dur; self.n = int(dur * SR); self.mix = np.zeros(self.n, np.float32); self.ff = imageio_ffmpeg.get_ffmpeg_exe()
    def load(self, name):
        raw = subprocess.run([self.ff, "-v", "error", "-i", f"sfx/{name}.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    def put(self, x, t, gain=0.0, fade=0.02, ofs=0.0, length=None):
        """add sound x at t seconds: skip `ofs` s of the file, play `length` s, gain in dB, short fades at both ends"""
        a = int(ofs * SR); x = x[a:a + int(length * SR)] if length else x[a:]
        x = x.copy() * db(gain); f = min(max(1, int(fade * SR)), len(x) // 2)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i = int(t * SR); j = min(self.n, i + len(x))
        if i < self.n: self.mix[i:j] += x[:j - i]
    def loop(self, x, t0, t1, env):
        """a bed from t0 to t1 s; env(t) gives the gain in dB at second t"""
        n = int((t1 - t0) * SR); y = np.resize(x, n); tt = t0 + np.arange(n) / SR
        g = np.array([db(env(float(t))) for t in tt[::480]], np.float32); g = np.interp(np.arange(n), np.arange(0, n, 480)[:len(g)], g)
        i = int(t0 * SR); self.mix[i:i + n] += y * g
    @staticmethod
    def ramp(pts):
        ts, gs = zip(*pts); return lambda t: float(np.interp(t, ts, gs))
    def write(self, path, peak_db=-1.5):
        m = self.mix * db(peak_db) / max(1e-6, float(np.abs(self.mix).max()))
        st = np.stack([m, m], 1); w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
        rms = float(np.sqrt((m[np.abs(m) > 1e-4] ** 2).mean())); print(f"wrote {path}: {self.dur} s, peak {peak_db} dBFS, RMS while sounding {20 * np.log10(rms):.1f} dB")
