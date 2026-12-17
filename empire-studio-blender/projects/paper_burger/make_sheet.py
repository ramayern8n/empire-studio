"""Stitch board images into ONE contact sheet. usage: python make_sheet.py <folder> <out.png> [cols]"""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); out = Path(sys.argv[2]); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
frames = sys.argv[4].split(",") if len(sys.argv) > 4 else None
if frames:
    paths = []
    for fr in frames:
        c = sorted(d.glob(f"b_*_f{int(fr):03d}.png"), key=lambda q: q.stat().st_mtime)
        paths.append(c[-1])
else:
    paths = sorted(d.glob("b_*.png"))
ims = [Image.open(p).convert("RGB") for p in paths]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), (0, 0, 0))
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * w, (k // cols) * h))
sheet.save(out)
print(out, sheet.size)
