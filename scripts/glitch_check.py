"""Finds frames the GPU got wrong, which are not in final.json: run it on every finished video.
usage (from the studio folder): .venv/Scripts/python scripts/glitch_check.py <video.mp4> <project dir> [storyboard frames dir] [first frame]
 - black / white: a dark or blown-out patch that appears inside a shot
 - blip: one frame that differs over much of the picture from both its neighbours (a whip does not do this)
 - storyboard: a shot where something lit in the storyboard is dark in the video all the way through
"first frame" is for checking a single part from render_parts.py. A hit is confirmed by rendering that frame alone
with `npx remotion still`: if the still is clean, delete that part and run render_parts.py again."""
import sys, json, glob, os, cv2, numpy as np
video, proj = sys.argv[1:3]; board_dir = sys.argv[3] if len(sys.argv) > 3 else ""; first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
shots = json.load(open(os.path.join(proj, "final.json"), encoding="utf-8"))["shots"]["shots"]
st = np.cumsum([0] + [s["frames"] for s in shots]); cuts = {int(x) for x in st}
def small(f):
    s = cv2.resize(f, (180, 240), interpolation=cv2.INTER_AREA); s[148:184] = 128; return s  # caption band out
def luma(s): return cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(int)
files = sorted(glob.glob(os.path.join(board_dir, "*.jp*g"))) if board_dir else []
board = [luma(small(cv2.imread(f))) for f in files] if len(files) == len(shots) else None
if board_dir and board is None: print(f"storyboard check skipped: {len(files)} pictures for {len(shots)} shots")
cap = cv2.VideoCapture(video); win, black, white, dark, hits = [], {}, {}, {}, []; n = first
while True:
    ok, f = cap.read()
    if not ok: break
    s = small(f); k = int(np.searchsorted(st, n, side="right") - 1)
    black.setdefault(k, []).append((n, float((s.max(axis=2) < 6).mean())))
    white.setdefault(k, []).append((n, float((s.min(axis=2) > 250).mean())))
    if board is not None: dark.setdefault(k, []).append(float(((board[k] > 70) & (luma(s) < 28)).mean()))
    win = (win + [s.astype(np.float32)])[-3:]
    if len(win) == 3 and not ({n - 1, n} & cuts):
        a, b, c = win
        odd = np.minimum(np.abs(b - a).mean(axis=2), np.abs(b - c).mean(axis=2)) - np.abs(a - c).mean(axis=2)
        blocks = int((cv2.resize(np.clip(odd, 0, None), (9, 12), interpolation=cv2.INTER_AREA) > 30).sum())
        if blocks >= 12: hits.append(f"blip at frame {n - 1} ({(n - 1) / 30:.1f} s): {blocks} of 108 blocks, shot {shots[k]['id']}")
    n += 1
for kind, data, step in (("black", black, 0.04), ("white", white, 0.15)):
    for k, v in data.items():
        base = np.percentile([x for _, x in v], 20); bad = [i for i, x in v if x > base + step]
        if bad: hits.append(f"{kind} patch in shot {shots[k]['id']}: {len(bad)} frames, {bad[0]}-{bad[-1]}")
for k, v in dark.items():
    if min(v) > 0.07: hits.append(f"storyboard: shot {shots[k]['id']} (frames {st[k]}-{st[k + 1] - 1}) is dark where the storyboard is lit ({min(v) * 100:.0f} % of the picture)")
print("\n".join(hits) if hits else "no glitches found")
