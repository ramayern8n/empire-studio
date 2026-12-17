"""Fetches the five voice takes (audio/raw/<who>.mp3, once) and cuts them into one wav per script line, using the
generator's own word timestamps. Writes lines.json and words.json (times relative to each cut file).
usage: python voices.py <session transcript .jsonl with the generation results>"""
import json, pathlib, re, subprocess, sys, urllib.request, wave
import numpy as np

here = pathlib.Path(__file__).parent
raw, cut = here / "audio/raw", here / "audio/lines"
raw.mkdir(parents=True, exist_ok=True); cut.mkdir(parents=True, exist_ok=True)
FLOW = "zrB7ATN6invbqGWkr6gA"
VOICE = {"cIfkIMSXHGM2ae7ndy9C": "brian", "IKne3meq5aSn9XLyUdCD": "kyle", "5u41aNhyCU6hXOcjPPv0": "nana",
         "laPSoOQSrXojk73yMvvq": "judge", "jnqK4oKgAruCsCiylRIB": "josh"}
ORDER = ("kyle brian brian brian josh nana brian nana kyle brian kyle brian brian brian nana judge kyle brian judge nana "
         "kyle judge kyle kyle brian kyle nana kyle brian kyle kyle kyle brian judge judge brian nana nana").split()
REUSE = {24: 1}  # the second "BRIAN! PULL ME DOWN!" is the same recording as the first

take = here / "audio/takes.json"
if not take.exists():
    got = {}
    for ln in open(sys.argv[1], encoding="utf-8"):
        if FLOW not in ln or '"words"' not in ln.replace('\\"', '"'):
            continue
        content = json.loads(ln).get("message", {}).get("content")
        for block in content if isinstance(content, list) else []:
            if not (isinstance(block, dict) and block.get("type") == "tool_result"):
                continue
            t = block.get("content")
            t = t if isinstance(t, str) else "".join(x.get("text", "") for x in t if isinstance(x, dict))
            try:
                j = json.loads(t)
            except Exception:
                continue
            for m in j.get("media", []) if isinstance(j, dict) else []:
                if m.get("words") and m.get("voice", {}).get("voice_id") in VOICE:
                    got[VOICE[m["voice"]["voice_id"]]] = {"url": m["url"], "words": [[w["text"], w["start"], w["end"]] for w in m["words"] if w.get("type") == "word"]}
    assert len(got) == 5, ("takes found", list(got))
    take.write_text(json.dumps(got), encoding="utf-8")
takes = json.loads(take.read_text(encoding="utf-8"))

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
spoken = {}
for who, t in takes.items():
    f = raw / f"{who}.mp3"
    if not f.exists():
        assert t["url"].startswith("https://elevenlabsusercontent.com/")
        urllib.request.urlretrieve(t["url"], f)
    out, tag = [], False
    for w, a, b in t["words"]:  # drop the direction tags, which may span several "words"
        if w.startswith("["):
            tag = True
        if not tag and norm(w):
            out.append((w, a, b))
        if w.endswith("]"):
            tag = False
    spoken[who] = out

script = [x for x in (here / "script.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
assert len(script) == len(ORDER) == 38, (len(script), len(ORDER))
pos = {w: 0 for w in spoken}
lines, words = [], {}
for n, (who, text) in enumerate(zip(ORDER, script), 1):
    if n in REUSE:
        src = words[str(REUSE[n])]
        words[str(n)] = dict(src)
        lines.append({"n": n, "who": who, "text": text, "seconds": src["dur"], "file": src["file"]})
        continue
    ws, i = spoken[who], pos[who]
    k = len(text.split())
    seg = ws[i:i + k]
    assert [norm(w) for w, _, _ in seg] == [norm(w) for w in text.split()], (n, who, text, [w for w, _, _ in seg])
    pos[who] = i + k
    a, b = seg[0][1], seg[-1][2]
    prev_end = ws[i - 1][2] if i else -1
    next_start = ws[i + k][1] if i + k < len(ws) else 1e9
    ss, to = max(0, a - 0.25, prev_end + 0.02), min(b + 0.3, next_start - 0.03)
    f = cut / f"{n:02d}_{who}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", str(raw / f"{who}.mp3"), "-ac", "1", "-ar", "48000", str(f)], check=True)
    w = wave.open(str(f)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; w.close()
    loud = np.flatnonzero(np.abs(x) > 0.015)
    a0, b0 = max(0, loud[0] - int(0.03 * sr)), min(len(x), loud[-1] + int(0.09 * sr))
    y = x[a0:b0]
    o = wave.open(str(f), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
    off, dur = ss + a0 / sr, round(len(y) / sr, 2)
    words[str(n)] = {"who": who, "dur": dur, "file": f.name, "words": [[w_, round(max(0, s - off), 2), round(max(0, min(dur, e - off)), 2)] for w_, s, e in seg]}
    lines.append({"n": n, "who": who, "text": text, "seconds": dur, "file": f.name, "edge": round(float(max(np.abs(x[:480]).max(), np.abs(x[-480:]).max())), 3)})

(here / "lines.json").write_text(json.dumps(lines, indent=1), encoding="utf-8")
(here / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
print("speech", round(sum(x["seconds"] for x in lines), 1), "s")
for x in lines:
    per = x["seconds"] / max(1, len(x["text"].split()))
    flag = "  <-- check" if x.get("edge", 0) > 0.05 or per > 1.0 or per < 0.16 else ""
    print(f'{x["n"]:02d} {x["who"]:6s} {x["seconds"]:5.2f}s {x["text"]}{flag}')
