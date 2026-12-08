"""Derives croak_deep.wav (the mountain's voice) from the fetched frog croak: slowed to about half speed.
usage (from the studio folder): .venv/Scripts/python projects/mountain-lullaby/make_sfx.py"""
import os, wave, numpy as np
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sfx")
src = os.path.join(SFX, "frog_croak.wav")
if not os.path.exists(src): raise SystemExit("sfx/frog_croak.wav is not there yet: fetch the story-world sounds first")
w = wave.open(src, "rb"); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close()
slow = np.interp(np.arange(0, len(a) - 1, 0.45), np.arange(len(a)), a)
k = 6; slow = np.convolve(slow, np.ones(k) / k, mode="same")
slow = slow / max(1.0, np.abs(slow).max()) * 0.9 * 32767
o = wave.open(os.path.join(SFX, "croak_deep.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(slow.astype(np.int16).tobytes()); o.close()
print(f"croak_deep.wav: {len(slow) / sr:.2f} s")
