"""Cuts the five voice takes (audio/raw) into one wav per line (audio/lines), in script order.
Times are the first and last spoken word of each line, from the generator's word timestamps."""
import json, subprocess, wave, numpy as np, pathlib
here = pathlib.Path(__file__).parent
T = {
 "brian": [(0.16,2.28),(3.92,7.44),(8.32,13.14),(14.80,16.84),(18.08,19.38),(20.40,22.20),(23.28,24.36),(24.96,26.28),(27.36,28.50),(29.60,30.68),(31.68,33.48),(34.56,36.30),(36.64,38.60),(38.80,40.18),(41.25,43.08),(44.13,45.52),(46.48,47.15),(48.14,48.80)],
 "kyle": [(0.16,2.72),(4.43,7.79),(9.20,12.04),(13.64,15.52),(17.02,18.04),(19.51,23.44),(24.72,25.88),(27.36,28.26),(29.93,31.28)],
 "josh": [(0.00,2.64),(4.60,6.26),(7.68,10.43),(12.10,14.64)],
 "nana": [(0.16,4.40),(5.76,8.12),(9.28,10.49),(11.60,13.84)],
 "principal": [(0.16,4.36),(5.73,8.60),(10.29,13.00),(14.08,16.57),(18.08,21.84)],
}
# script order: who speaks each of the 40 lines
ORDER = "kyle brian brian brian brian kyle josh brian josh brian nana brian principal brian kyle kyle brian principal principal brian brian josh kyle principal josh brian brian kyle brian kyle principal nana brian nana brian nana kyle brian kyle brian".split()
script = (here/"script.txt").read_text(encoding="utf-8").splitlines()
assert len(script) == len(ORDER) == 40
assert all(ORDER.count(w) == len(t) for w, t in T.items()), {w: (ORDER.count(w), len(t)) for w, t in T.items()}
nxt = {w: 0 for w in T}; out = []
for i, (who, text) in enumerate(zip(ORDER, script)):
    k = nxt[who]; a, b = T[who][k]; nxt[who] += 1
    prev_end = T[who][k-1][1] if k else -1; next_start = T[who][k+1][0] if k+1 < len(T[who]) else 1e9
    ss = max(0, a-0.1, prev_end+0.03); to = min(b+0.26, next_start-0.04)   # never reach into the neighbouring line
    f = here/"audio/lines"/f"{i+1:02d}_{who}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ss:.3f}","-to",f"{to:.3f}","-i",str(here/f"audio/raw/{who}.mp3"),"-ac","1","-ar","48000",str(f)], check=True)
    w = wave.open(str(f)); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768; sr = w.getframerate()
    loud = np.flatnonzero(np.abs(x) > 0.015)
    a0, b0 = max(0, loud[0]-int(0.03*sr)), min(len(x), loud[-1]+int(0.09*sr))   # trim the silence at both ends
    edge = max(np.abs(x[:int(0.01*sr)]).max(), np.abs(x[-int(0.01*sr):]).max())  # loud at the raw cut = a clipped word
    y = x[a0:b0]; w.close()
    o = wave.open(str(f), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y*32767).astype(np.int16).tobytes()); o.close()
    out.append({"n": i+1, "who": who, "text": text, "seconds": round(len(y)/sr, 2), "file": f.name, "edge": round(float(edge), 3)})
(here/"lines.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("total speech", round(sum(o["seconds"] for o in out), 1), "s")
for o in out:
    flag = "  <-- check" if o["edge"] > 0.05 or o["seconds"]/max(1,len(o["text"].split())) > 0.8 or o["seconds"]/max(1,len(o["text"].split())) < 0.16 else ""
    print(f'{o["n"]:02d} {o["who"]:9s} {o["seconds"]:5.2f}s edge {o["edge"]:.3f} {o["text"]}{flag}')
