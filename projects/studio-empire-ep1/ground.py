"""Floor height and obstacles of the map at a point (x, z), from the parts of the map files."""
import json
from pathlib import Path

base = Path(__file__).resolve().parents[2] / "public" / "map"
rows = []
for name in ("world", "boulevard"):
    rows += json.loads((base / f"{name}.json").read_text(encoding="utf-8"))["parts"]

def inside(p, x, z):
    c, s = p[1], p[2]
    dx, dz, dy = x - c[0], z - c[2], 0.0
    # world -> part space (rotation is orthonormal: its transpose)
    lx = c[3] * dx + c[6] * dy + c[9] * dz
    lz = c[5] * dx + c[8] * dy + c[11] * dz
    return abs(lx) <= s[0] / 2 + 0.01 and abs(lz) <= s[2] / 2 + 0.01

def top(p):
    c, s = p[1], p[2]
    return c[1] + (abs(c[6]) * s[0] + abs(c[7]) * s[1] + abs(c[8]) * s[2]) / 2

def ground(x, z, limit=3.0):
    return max((top(p) for p in rows if p[4] < 0.6 and top(p) <= limit and inside(p, x, z)), default=0.0)

def blockers(x0, z0, x1, z1, above=1.5, below=8.0):
    """parts standing in a rectangle between those heights: what an actor or a camera would hit"""
    out = []
    for p in rows:
        c = p[1]
        if x0 <= c[0] <= x1 and z0 <= c[2] <= z1 and above < top(p) and c[1] < below:
            out.append((round(c[0]), round(c[1], 1), round(c[2]), [round(v, 1) for v in p[2]], p[5]))
    return out
