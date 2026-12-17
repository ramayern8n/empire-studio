"""Word timings of every line, from the voice generator's own timestamps (saved results), shifted to the cut files."""
import json, re, pathlib, subprocess, numpy as np
here = pathlib.Path(__file__).parent
VOICE = {"cIfkIMSXHGM2ae7ndy9C": "brian", "IKne3meq5aSn9XLyUdCD": "kyle", "jnqK4oKgAruCsCiylRIB": "josh", "5u41aNhyCU6hXOcjPPv0": "nana", "wXZKk4EhEzHawTjXbicB": "principal"}
src = (here/"cut_voices.py").read_text(encoding="utf-8")
ns = {}; exec(src[src.index("T = {"):src.index("script = ")], ns); T, ORDER = ns["T"], ns["ORDER"]
take = here/"audio/takes_words.json"
if not take.exists():
    log = pathlib.Path.home()/".claude/projects/C--Users-Administrador-Desktop-Empire-studio-videos/28fd7011-56b9-4e03-b5ad-088d851d3d94.jsonl"
    got = {}
    for ln in open(log, encoding="utf-8"):
        if "lc0nfnGKXeYDM3T5yxIl" not in ln: continue
        c = json.loads(ln).get("message", {}).get("content")
        if not isinstance(c, list): continue
        for b in c:
            if isinstance(b, dict) and b.get("type") == "tool_result":
                t = b.get("content"); t = t if isinstance(t, str) else "".join(x.get("text", "") for x in t if isinstance(x, dict))
                try: j = json.loads(t)
                except Exception: continue
                for m in j.get("media", []) if isinstance(j, dict) else []:
                    if m.get("words"): got[VOICE[m["voice"]["voice_id"]]] = [[w["text"], w["start"], w["end"]] for w in m["words"] if w.get("type") == "word"]
    assert len(got) == 5, list(got)
    take.write_text(json.dumps(got), encoding="utf-8")
words = json.loads(take.read_text(encoding="utf-8"))
spoken = {}
for who, ws in words.items():   # drop the direction tags, which may span several "words"
    out, tag = [], False
    for w, a, b in ws:
        if w.startswith("["): tag = True
        if not tag and re.search(r"[A-Za-z0-9]", w): out.append((w, a, b))
        if w.rstrip().endswith("]"): tag = False
    spoken[who] = out
lines = json.loads((here/"lines.json").read_text(encoding="utf-8"))
nxt = {w: 0 for w in T}; res = {}
for L, who in zip(lines, ORDER):
    k = nxt[who]; nxt[who] += 1
    a, b = T[who][k]; prev_end = T[who][k-1][1] if k else -1; next_start = T[who][k+1][0] if k+1 < len(T[who]) else 1e9
    ss = max(0, a-0.1, prev_end+0.03); to = min(b+0.26, next_start-0.04)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", str(here/f"audio/raw/{who}.mp3"), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float)/32768
    a0 = max(0, np.flatnonzero(np.abs(x) > 0.015)[0]-int(0.03*48000))
    off = ss + a0/48000
    ws = [[w, round(max(0, s-off), 2), round(min(L["seconds"], e-off), 2)] for w, s, e in spoken[who] if a-0.06 <= s <= b]
    res[L["n"]] = {"who": who, "dur": L["seconds"], "file": L["file"], "words": ws}
    said = " ".join(w for w, _, _ in ws); norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    if norm(said) != norm(L["text"]): print("CHECK", L["n"], who, "| script:", L["text"], "| got:", said)
(here/"words.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("ok", len(res))
