"""Cut each speaker's recording (audio/raw/<who>.mp3) into one file per line of script.py, with word times.
Lines of a speaker with no recording get an estimated length, so the picture can be timed now and the voice
dropped in later without a new render. Writes audio/lines/<id>.wav and lines.json."""
import difflib, json, re, subprocess, wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from script import LINES

SR = 48000
here = Path(__file__).parent
(here / "audio" / "lines").mkdir(parents=True, exist_ok=True)
clean = lambda t: re.sub(r"\[[^\]]*\]", "", t).replace("...", " ").split()
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
NUMBERS = {"nineteen": "19", "eightyseven": "87"}

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def quiet_runs(x, floor_db=-42):
    n = len(x) // 480
    rms = np.sqrt((x[:n * 480].reshape(n, 480) ** 2).mean(axis=1) + 1e-12)
    q = 20 * np.log10(rms) < floor_db
    runs, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]:
                j += 1
            runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return runs

model = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for who in sorted({s for _, s, _ in LINES}):
    mine = [(i, t) for i, s, t in LINES if s == who]
    path = here / "audio" / "raw" / f"{who}.mp3"
    if not path.exists():
        for lid, text in mine:
            words = clean(text)
            dur = round(0.35 + sum(len(w) + 1 for w in words) / 14.0, 3)
            step = dur / max(1, len(words))
            out[lid] = {"who": who, "dur": dur, "voiced": False, "words": [{"w": w, "t": round(k * step, 3), "end": round((k + 1) * step, 3)} for k, w in enumerate(words)]}
        print(who, "no recording:", len(mine), "lines timed by estimate")
        continue
    x = load(path)
    segs, _ = model.transcribe(x[::3].copy(), word_timestamps=True, vad_filter=False, language="en", condition_on_previous_text=False)
    heard = [w for s in segs for w in s.words]
    script = [(k, w) for k, (_, t) in enumerate(mine) for w in clean(t)]
    a = [norm(w) for _, w in script]
    b = [norm(w.word) for w in heard]
    times = [None] * len(script)
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                times[i0 + k] = (heard[j0 + k].start, heard[j0 + k].end)
    # first / last heard time of every line
    span = []
    for k in range(len(mine)):
        ts = [times[n] for n, (ln, _) in enumerate(script) if ln == k and times[n]]
        span.append((ts[0][0], ts[-1][1]) if ts else None)
    missing = [mine[k][0] for k in range(len(mine)) if span[k] is None]
    if missing:
        print(who, "WARNING lines not heard:", missing)
        for k in range(len(mine)):
            if span[k] is None:
                p = span[k - 1][1] if k else 0.0
                n = next((span[m][0] for m in range(k + 1, len(mine)) if span[m]), len(x) / SR)
                span[k] = (p + 0.1, max(p + 0.3, n - 0.1))
    runs = quiet_runs(x)
    cuts = [0.0]
    for k in range(len(mine) - 1):
        lo, hi = span[k][1] - 0.25, span[k + 1][0] + 0.25
        inside = [(min(e, hi) - max(s, lo), (max(s, lo) + min(e, hi)) / 2) for s, e in runs if e > lo and s < hi]
        cuts.append(max(inside)[1] if inside else (span[k][1] + span[k + 1][0]) / 2)
    cuts.append(len(x) / SR)
    for k, (lid, text) in enumerate(mine):
        seg = x[int(cuts[k] * SR):int(cuts[k + 1] * SR)]
        loud = np.nonzero(np.abs(seg) > 0.012)[0]
        i0 = max(0, (loud[0] if len(loud) else 0) - int(0.03 * SR))
        i1 = min(len(seg), (loud[-1] if len(loud) else len(seg)) + int(0.12 * SR))
        piece = seg[i0:i1].copy()
        fade = min(len(piece) // 2, int(0.012 * SR))
        piece[:fade] *= np.linspace(0, 1, fade)
        piece[-fade:] *= np.linspace(1, 0, fade)
        with wave.open(str(here / "audio" / "lines" / f"{lid}.wav"), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((np.clip(piece, -1, 1) * 32767).astype(np.int16).tobytes())
        t0 = cuts[k] + i0 / SR
        dur = round(len(piece) / SR, 3)
        words = [w for n, (ln, w) in enumerate(script) if ln == k]
        ws = [times[n] for n, (ln, _) in enumerate(script) if ln == k]
        step = dur / max(1, len(words))
        rec = []
        for m, (w, tm) in enumerate(zip(words, ws)):
            s = tm[0] - t0 if tm else m * step
            e = tm[1] - t0 if tm else (m + 1) * step
            rec.append({"w": w, "t": round(min(max(0.0, s), dur), 3), "end": round(min(max(0.05, e), dur), 3)})
        out[lid] = {"who": who, "dur": dur, "voiced": True, "words": rec}
    print(who, len(mine), "lines,", f"{sum(out[i]['dur'] for i, _ in mine):.1f} s")

(here / "lines.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("total speech", round(sum(v["dur"] for v in out.values()), 1), "s")
