"""Fetches the four voice takes (audio/raw/<who>.mp3, once) and cuts them into one wav per script line, using ElevenLabs
word timestamps + exact silence-valley cutting so there is zero bleed between adjacent lines.
Writes lines.json and words.json (times relative to each cut file).
Usage: python voices.py [status_json_1 status_json_2 ...]"""
import json, pathlib, re, subprocess, sys, urllib.request, wave
import numpy as np

here = pathlib.Path(__file__).parent
raw, cut = here / "audio/raw", here / "audio/lines"
raw.mkdir(parents=True, exist_ok=True)
cut.mkdir(parents=True, exist_ok=True)
SR = 48000

VOICE = {
    "cIfkIMSXHGM2ae7ndy9C": "brian",
    "IKne3meq5aSn9XLyUdCD": "kyle",
    "jnqK4oKgAruCsCiylRIB": "josh",
    "5u41aNhyCU6hXOcjPPv0": "nana",
}

ORDER = (
    "kyle brian brian "
    "kyle brian brian josh brian josh "
    "kyle brian josh kyle brian kyle "
    "brian kyle brian kyle brian brian kyle "
    "brian kyle josh brian kyle kyle brian kyle josh "
    "brian nana brian brian nana kyle nana"
).split()

def get_ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"

FFMPEG = get_ffmpeg()

take_file = here / "audio/takes.json"
if not take_file.exists():
    got = {}
    for arg in sys.argv[1:]:
        d = json.loads(pathlib.Path(arg).read_text(encoding="utf-8"))
        for m in d.get("media", []):
            vid = m.get("voice", {}).get("voice_id")
            if m.get("words") and vid in VOICE:
                got[VOICE[vid]] = {
                    "url": m["url"],
                    "words": [[w["text"], w["start"], w["end"]] for w in m["words"] if w.get("type") == "word"],
                }
    assert len(got) == 4, ("takes found", list(got))
    take_file.write_text(json.dumps(got, indent=1), encoding="utf-8")

takes = json.loads(take_file.read_text(encoding="utf-8"))

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
spoken = {}
raw_pcm = {}
for who, t in takes.items():
    f = raw / f"{who}.mp3"
    if not f.exists():
        assert t["url"].startswith("https://elevenlabsusercontent.com/")
        urllib.request.urlretrieve(t["url"], f)
    pcm = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True, check=True,
    ).stdout
    raw_pcm[who] = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0

    out, tag = [], False
    lead_tag_start = None
    for w, a, b in t["words"]:
        if w.startswith("["):
            tag = True
            if w.lower() in ("[laughing]", "[gasps]", "[chuckling]", "[groaning]"):
                lead_tag_start = a
        if not tag and norm(w):
            out.append((w, a, b, lead_tag_start))
            lead_tag_start = None
        if w.endswith("]"):
            tag = False
    spoken[who] = out

def find_valley(x, t0, t1):
    """Find the quietest sample index between t0 and t1 seconds."""
    i0 = max(0, int(round(t0 * SR)))
    i1 = min(len(x), int(round(t1 * SR)))
    if i1 <= i0 + 64:
        return (i0 + i1) // 2
    k = min(480, max(32, (i1 - i0) // 4))  # ~10ms sliding mean
    win = np.abs(x[i0:i1])
    cs = np.cumsum(np.insert(win, 0, 0.0))
    mv = (cs[k:] - cs[:-k]) / k
    return i0 + int(np.argmin(mv)) + k // 2

script = [x.strip() for x in (here / "script.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
assert len(script) == len(ORDER) == 38, (len(script), len(ORDER))

# First map every line to its word span per speaker
per_who = {w: [] for w in spoken}
pos = {w: 0 for w in spoken}
line_spans = []
for n, (who, text) in enumerate(zip(ORDER, script), 1):
    ws, i = spoken[who], pos[who]
    exp_norm = norm(text)
    seg, acc, j = [], "", i
    while j < len(ws) and len(acc) < len(exp_norm):
        seg.append(ws[j])
        acc += norm(ws[j][0])
        j += 1
    assert acc == exp_norm, (n, who, text, [w for w, _, _, _ in seg], acc, exp_norm)
    pos[who] = j
    a = seg[0][3] if seg[0][3] is not None else seg[0][1]
    b = seg[-1][2]
    idx_in_who = len(per_who[who])
    per_who[who].append((n, a, b, seg))
    line_spans.append((n, who, text, idx_in_who))

# Compute exact non-overlapping valley cut points between consecutive lines of each speaker
cuts_per_who = {}
for who, spans in per_who.items():
    x = raw_pcm[who]
    bounds = [0]
    for k in range(len(spans) - 1):
        _, _, b_prev, _ = spans[k]
        _, a_next, _, _ = spans[k + 1]
        # Search slightly around [b_prev - 0.02, a_next + 0.02] to catch the true quiet valley
        t0 = max(0.0, b_prev - 0.02)
        t1 = min(len(x) / SR, max(t0 + 0.02, a_next + 0.01))
        bounds.append(find_valley(x, t0, t1))
    bounds.append(len(x))
    cuts_per_who[who] = bounds

lines, words = [], {}
for n, who, text, k in line_spans:
    x = raw_pcm[who]
    _, a, b, seg = per_who[who][k]
    b_lo, b_hi = cuts_per_who[who][k], cuts_per_who[who][k + 1]
    # Also tighten to within [a - 0.25, b + 0.30] inside the valley bounds
    i0 = max(b_lo, int(max(0.0, a - 0.25) * SR))
    i1 = min(b_hi, int(min(len(x) / SR, b + 0.30) * SR))
    seg_x = x[i0:i1]

    # Trim dead silence at edges while keeping a clean 30ms head / 80ms tail (never crossing valley)
    loud = np.flatnonzero(np.abs(seg_x) > 0.012)
    if len(loud):
        a0 = max(0, int(loud[0]) - int(0.03 * SR))
        b0 = min(len(seg_x), int(loud[-1]) + int(0.08 * SR))
    else:
        a0, b0 = 0, len(seg_x)
    y = seg_x[a0:b0].copy()

    # Smooth 8ms fade in/out to guarantee zero clicks
    fade = min(int(0.008 * SR), len(y) // 4)
    if fade > 0:
        y[:fade] *= np.linspace(0.0, 1.0, fade)
        y[-fade:] *= np.linspace(1.0, 0.0, fade)

    f = cut / f"{n:02d}_{who}.wav"
    o = wave.open(str(f), "wb")
    o.setnchannels(1)
    o.setsampwidth(2)
    o.setframerate(SR)
    o.writeframes((np.clip(y, -1.0, 1.0) * 32767).astype(np.int16).tobytes())
    o.close()

    off = (i0 + a0) / SR
    dur = round(len(y) / SR, 2)
    words[str(n)] = {
        "who": who,
        "dur": dur,
        "file": f.name,
        "words": [[w_, round(max(0.0, s - off), 2), round(max(0.0, min(dur, e - off)), 2)] for w_, s, e, _ in seg],
    }
    e0 = float(np.abs(y[:320]).max())
    e1 = float(np.abs(y[-320:]).max())
    edge = round(max(e0, e1), 3)
    rms = round(float(np.sqrt(np.mean(y ** 2))), 3)
    lines.append({"n": n, "who": who, "text": text, "seconds": dur, "file": f.name, "edge": edge, "rms": rms})

(here / "lines.json").write_text(json.dumps(lines, indent=1), encoding="utf-8")
(here / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
print("speech total:", round(sum(x["seconds"] for x in lines), 1), "s")
for x in lines:
    flag = "  <-- check" if x["edge"] > 0.04 else ""
    print(f'{x["n"]:02d} {x["who"]:5s} {x["seconds"]:5.2f}s rms={x["rms"]:.3f} edge={x["edge"]:.3f}  {x["text"]}{flag}')
