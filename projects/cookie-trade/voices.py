"""Fetches the voice takes (audio/raw/<who>.mp3, once) and cuts them into one wav per script line, using the generator's
own word timestamps. The man at the lake shares the judge voice with the baker and is pitched up a little.
usage: python voices.py <session transcript .jsonl with the generation results>"""
import json, pathlib, re, subprocess, sys, urllib.request, wave
import numpy as np

here = pathlib.Path(__file__).parent
raw, cut = here / "audio/raw", here / "audio/lines"
raw.mkdir(parents=True, exist_ok=True); cut.mkdir(parents=True, exist_ok=True)
FLOW = "D2kwIQNoWCXItydeZNr3"
VOICE = {"cIfkIMSXHGM2ae7ndy9C": "brian", "IKne3meq5aSn9XLyUdCD": "kyle", "5u41aNhyCU6hXOcjPPv0": "nana", "laPSoOQSrXojk73yMvvq": "judge", "jnqK4oKgAruCsCiylRIB": "josh"}
SCRIPT = [  # (who, take, text) in the order of the story
    ("kyle", "BRIAN! LET ME IN!"), ("brian", "Yesterday I had one cookie."), ("brian", "Today I had a mansion. For six minutes."),
    ("josh", "I'll give you my shoe for that."), ("brian", "One shoe?"), ("josh", "It's the good one."), ("kyle", "You traded food for half of shoes?!"), ("josh", "I'm saving it for later."),
    ("man", "My left shoe! A fish took it!"), ("brian", "Trade you."), ("man", "Take the rod. I'm done with fish."),
    ("baker", "My hat! I can't bake without my hat!"), ("baker", "Take the cake. Take ANY cake."),
    ("nana", "Is that cake for me?"), ("brian", "For your scooter."), ("nana", "Deal. I never needed the brakes anyway."),
    ("man", "I need that scooter. NOW."), ("brian", "What do you have?"), ("man", "...Barbara."),
    ("kyle", "If Brian can do it, I can do it in ONE trade."),
    ("baker", "I have been looking for Barbara's egg for ten years."), ("baker", "The house is yours."),
    ("brian", "Is that..."), ("josh", "Saved it."), ("josh", "Wanna trade?"), ("brian", "Wait."), ("kyle", "BRIAN! I HAVE A SHOE!"),
    ("brian", "Aaaaaaaah!"), ("brian", "Mmmmm!"), ("kyle", "Hahaha! Hahahaha!"),
]
TAKE = {"man": "judge", "baker": "judge"}
PITCH = {"man": 1.09}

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

pos = {w: 0 for w in spoken}
pos["man"] = 0
pos["baker"] = sum(len(t.split()) for w, t in SCRIPT if w == "man")  # in the judge take the man comes first, then the baker
words = {}
FULL = {}


def quiet(src, end, start):
    """the quietest moment between one line's last word and the next line's first (the generator's times are a bit early)"""
    if src not in FULL:
        out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw / f"{src}.mp3"), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(out, np.int16).astype(float) / 32768
        FULL[src] = np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same"))
    e = FULL[src]
    lo, hi = max(0, int((end - 0.08) * 8000)), min(len(e) - 1, int((start + 0.12) * 8000))
    return (lo + int(np.argmin(e[lo:hi]))) / 8000


for n, (who, text) in enumerate(SCRIPT, 1):
    src = TAKE.get(who, who)
    key = who if who in TAKE else src
    ws, i, k = spoken[src], pos[key], len(text.split())
    seg = ws[i:i + k]
    assert [norm(w) for w, _, _ in seg] == [norm(w) for w in text.split()], (n, who, text, [w for w, _, _ in seg])
    pos[key] = i + k
    a, b = seg[0][1], seg[-1][2]
    ss = quiet(src, ws[i - 1][2], seg[0][1]) if i else 0.0
    to = quiet(src, seg[-1][2], ws[i + k][1]) if i + k < len(ws) else b + 0.6
    f = cut / f"{n:02d}_{who}.wav"
    r = PITCH.get(who, 1.0)
    af = [] if r == 1.0 else ["-af", f"aresample=48000,asetrate={int(48000 * r)},aresample=48000,atempo={1 / r:.4f}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", str(raw / f"{src}.mp3"), *af, "-ac", "1", "-ar", "48000", str(f)], check=True)
    w = wave.open(str(f)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; w.close()
    loud = np.flatnonzero(np.abs(x) > 0.015)
    a0, b0 = max(0, loud[0] - int(0.03 * sr)), min(len(x), loud[-1] + int(0.09 * sr))
    y = x[a0:b0]
    o = wave.open(str(f), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
    off, dur = ss + a0 / sr, round(len(y) / sr, 2)
    words[str(n)] = {"who": who, "text": text, "dur": dur, "file": f.name, "words": [[w_, round(max(0, s - off), 2), round(max(0, min(dur, e - off)), 2)] for w_, s, e in seg]}
    head, tail = np.abs(x[:480]).max(), np.abs(x[-480:]).max()
    print(f'{n:02d} {who:6s} {dur:5.2f}s {text}' + (f"  <-- cut head {head:.2f}" if head > 0.08 else "") + (f"  <-- cut tail {tail:.2f}" if tail > 0.08 else ""))

(here / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
print("speech", round(sum(x["dur"] for x in words.values()), 1), "s")
