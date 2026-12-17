"""The lines added after the first cut (audio/raw/brian_extra.mp3): one file each with word times, added to lines.json
and timing.json; and "Coming soon," taken out of the last line, since the game is out when the video is."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from script import LINES

SR = 48000
here = Path(__file__).parent
text = {i: (w, t) for i, w, t in LINES}
NEW = ["c13", "g03", "f11b", "f11c"]

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def save(lid, piece):
    with wave.open(str(here / "audio" / "lines" / f"{lid}.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(piece, -1, 1) * 32767).astype(np.int16).tobytes())

def fade(a):
    k = min(len(a) // 2, int(0.012 * SR))
    a[:k] *= np.linspace(0, 1, k)
    a[-k:] *= np.linspace(1, 0, k)
    return a

x = load(here / "audio" / "raw" / "brian_extra.mp3")
model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(x[::3].copy(), word_timestamps=True, vad_filter=False, language="en", condition_on_previous_text=False)
heard = [w for s in segs for w in s.words]
print(" ".join(f"{w.word.strip()}@{w.start:.2f}" for w in heard))
lines = json.loads((here / "lines.json").read_text(encoding="utf-8"))
timing = json.loads((here / "timing.json").read_text(encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# the longest pauses in the recording separate the four lines
gaps = sorted(range(len(heard) - 1), key=lambda k: heard[k + 1].start - heard[k].end, reverse=True)[:3]
groups, start = [], 0
for g in sorted(gaps):
    groups.append(heard[start:g + 1]); start = g + 1
groups.append(heard[start:])
for lid, words in zip(NEW, groups):
    want = text[lid][1].split()
    got = [norm(w.word) for w in words]
    print(lid, "heard:", " ".join(got))
    i0 = int(max(0.0, words[0].start - 0.15) * SR)
    i1 = int(min(len(x) / SR, words[-1].end + 0.35) * SR)
    seg = x[i0:i1]
    loud = np.nonzero(np.abs(seg) > 0.012)[0]
    a = max(0, loud[0] - int(0.03 * SR)); b = min(len(seg), loud[-1] + int(0.12 * SR))
    piece = fade(seg[a:b].copy())
    save(lid, piece)
    t0, dur = (i0 + a) / SR, round(len(piece) / SR, 3)
    step = dur / len(want)
    rec = []
    for k, w in enumerate(want):
        s, e = (words[k].start - t0, words[k].end - t0) if len(words) == len(want) else (k * step, (k + 1) * step)
        rec.append({"w": w, "t": round(min(max(0.0, s), dur), 3), "end": round(min(max(0.05, e), dur), 3)})
    entry = {"who": "brian", "dur": dur, "voiced": True, "words": rec}
    lines[lid] = entry
    timing[lid] = entry

# h13 without "Coming soon,"
if len(lines["h13"]["words"]) == 10:
    h = load(here / "audio" / "lines" / "h13.wav")
    w = lines["h13"]["words"]
    cut0, cut1 = w[6]["t"] - 0.12, w[8]["t"] - 0.04       # before "Coming" ... before "on"
    k = int(0.02 * SR)
    head, tail = h[:int(cut0 * SR)].copy(), h[int(cut1 * SR):].copy()
    head[-k:] *= np.linspace(1, 0, k); tail[:k] *= np.linspace(0, 1, k)
    out = np.concatenate([head, tail])
    save("h13", out)
    gone = cut1 - cut0
    words = w[:6] + [{**q, "t": round(q["t"] - gone, 3), "end": round(q["end"] - gone, 3)} for q in w[8:]]
    entry = {"who": "brian", "dur": round(len(out) / SR, 3), "voiced": True, "words": words}
    lines["h13"] = entry
    timing["h13"] = entry
    print("h13", entry["dur"], [(q["w"], q["t"]) for q in words])

(here / "lines.json").write_text(json.dumps(lines, indent=1), encoding="utf-8")
(here / "timing.json").write_text(json.dumps(timing, indent=1), encoding="utf-8")
for lid in NEW:
    print(lid, timing[lid]["dur"], [(q["w"], q["t"]) for q in timing[lid]["words"]])
