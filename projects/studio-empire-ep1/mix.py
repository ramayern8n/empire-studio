"""The episode's one audio track: voices at their cues, library sounds, music only in the key scenes (about 12 dB
under the voice, faded). Reads cues_<name>.json (make.py), writes public/audio/studio-empire-<name>.wav.
usage: ../../.venv/Scripts/python mix.py [final|short1 ...]"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

here = Path(__file__).parent
root = here.parents[1]
SR, FPS = 48000, 30
MUSIC = root / "projects" / "grandma-soup" / "audio" / "music"

def load(path, filters=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)] + (["-af", filters] if filters else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()

db = lambda x: 10 ** (x / 20)

def speech_rms(a):
    """level of the loud half of a clip: pauses do not count"""
    n = SR // 20
    r = np.sqrt([np.mean(a[i:i + n] ** 2) for i in range(0, max(1, len(a) - n), n)])
    return float(np.sqrt(np.mean(np.sort(r)[len(r) // 2:] ** 2))) or 1e-6

def fade(a, fin, fout):
    fin, fout = min(fin, len(a)), min(fout, len(a))
    a[:fin] *= np.linspace(0, 1, fin)[:, None]
    a[len(a) - fout:] *= np.linspace(1, 0, fout)[:, None]
    return a

def put(track, clip, at):
    at = max(0, at)
    n = min(len(clip), len(track) - at)
    if n > 0:
        track[at:at + n] += clip[:n]

VOICE = db(-18)          # RMS of the loud half of every line

def main(name):
    cues = json.loads((here / f"cues_{name}.json").read_text(encoding="utf-8"))
    timing = json.loads((here / "timing.json").read_text(encoding="utf-8"))
    total = int(cues["total"] / FPS * SR)
    voice, sfx, music = (np.zeros((total, 2), np.float32) for _ in range(3))
    missing = []
    for line, f in cues["lines"]:
        path = here / "audio" / "lines" / f"{line}.wav"
        if not path.exists():
            missing.append(line)
            continue
        a = load(path)
        slot, have = timing[line]["dur"], len(a) / SR
        if have > slot * 1.03:                     # a take longer than the shot was timed for: speed it up
            a = load(path, f"atempo={min(1.3, have / slot):.3f}")
        a *= VOICE / speech_rms(a)
        put(voice, fade(a, 240, 480), int(f / FPS * SR))
    cache = {}
    for n, f, gain in cues["sfx"]:
        path = root / "sfx" / f"{n}.wav"
        if not path.exists():
            raise SystemExit(f"no sound {n}")
        if n not in cache:
            a = load(path)[: SR * 4]
            a *= db(-13) / (float(np.abs(a).max()) or 1.0)
            cache[n] = fade(a, 0, SR // 5)
        put(sfx, cache[n] * db(min(gain, 3.0)), int(f / FPS * SR))
    for n, f0, f1, gain in cues["music"]:
        src = load(MUSIC / f"{n}.mp3")
        length = int((f1 - f0) / FPS * SR)
        a = np.tile(src, (length // len(src) + 1, 1))[:length].copy()
        a *= VOICE * db(gain) / speech_rms(src)
        put(music, fade(a, SR // 2, SR), int(f0 / FPS * SR))
    # music steps back a little while somebody talks
    env = np.abs(voice).max(axis=1)
    n = SR // 10
    env = np.convolve((env > db(-40)).astype(np.float32), np.ones(n) / n, mode="same")
    music *= (1 - (1 - db(-4)) * np.clip(env * 2, 0, 1))[:, None]
    mix = voice + sfx + music
    if name.startswith("short"):               # a Short is cut mid-beat: no click at the cut
        fade(mix, 0, int(SR * 0.03))
    out = root / "public" / "audio" / f"studio-empire-{name}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = here / "audio" / f"mix_{name}.f32"
    mix.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw),
                    "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True)
    raw.unlink()
    print(f"{out.name}: {total / SR:.1f} s, {len(cues['lines']) - len(missing)} lines, {len(cues['sfx'])} sounds, {len(cues['music'])} music cues; "
          f"silent lines (no recording): {len(missing)} {missing[:30]}")

if __name__ == "__main__":
    for name in sys.argv[1:] or ["final"]:
        main(name)
