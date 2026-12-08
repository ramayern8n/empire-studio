"""Hand-measured word times around the croaks, which align.py cannot hear. Run again after any re-alignment of
audio/narration.wav. usage (from the studio folder): .venv/Scripts/python projects/mountain-lullaby/fix_timings.py"""
import json
P = "projects/mountain-lullaby/words.json"
FIX = {71: ("Crrk.", 24.14, 24.55), 72: ("Nobody", 24.93, 25.19), 73: ("knows", 25.19, 25.47), 74: ("why.", 25.47, 25.80),
       163: ("perfectly.", 55.34, 56.07), 164: ("Crrk,", 56.45, 56.88), 165: ("went", 57.05, 57.17), 166: ("the", 57.17, 57.33), 167: ("mountain.", 57.33, 57.61),
       264: ("again.", 88.46, 88.86), 265: ("CRRRK.", 89.17, 89.60), 266: ("It", 89.94, 90.10), 267: ("broke", 90.10, 90.36),
       351: ("life.", 116.56, 117.11), 352: ("CRAAAWK!", 117.36, 118.55), 353: ("The", 118.86, 118.94), 354: ("shaking", 118.94, 119.24), 355: ("stopped.", 119.24, 119.76),
       374: ("thousands.", 125.80, 126.53), 375: ("Croak,", 126.72, 127.03), 376: ("croak,", 127.27, 127.54), 377: ("croak.", 127.73, 128.02), 378: ("The", 128.41, 128.47), 379: ("worst", 128.47, 128.78)}
d = json.load(open(P, encoding="utf-8")); w = d["words"]
for i, (text, t, end) in FIX.items():
    assert w[i]["w"] == text, (i, w[i]["w"], text)
    w[i].update(t=t, end=end)
bad = [i for i in range(len(w)) if w[i]["end"] < w[i]["t"] or (i and w[i]["t"] < w[i - 1]["end"] - 0.001)]
assert not bad, [(i, w[i - 1], w[i]) for i in bad]
json.dump(d, open(P, "w", encoding="utf-8"), indent=1)
print(f"{len(FIX)} word times fixed, order checked")
