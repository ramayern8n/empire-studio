"""Storyboard of the real video: one frame per shot, in contact sheets.
usage: python board.py [final|short1...] [--blocks 1,2] [--at 0.6]   -> out/se_board_<name>_NN.jpg"""
import json, subprocess, sys, shutil
from pathlib import Path

here = Path(__file__).parent
root = here.parents[1]
name = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "final"
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
blocks = [f"b{x}_" for x in arg("--blocks", "").split(",") if x]
ids = [x for x in arg("--shots", "").split(",") if x]
at = float(arg("--at", "0.6"))
tag = name + ("_b" + arg("--blocks", "").replace(",", "") if blocks else "") + ("_pick" if ids else "")
props = json.loads((here / f"{name}.json").read_text(encoding="utf-8"))
pick, names, t = [], [], 0
for s in props["shots"]["shots"]:
    if (not blocks or any(s["id"].startswith(b) for b in blocks)) and (not ids or s["id"][3:] in ids):
        pick.append(t + int((s["frames"] - 1) * at))
        names.append(s["id"])
    t += s["frames"]
(here / "board.json").write_text(json.dumps({**props, "pick": pick}), encoding="utf-8")
out = root / "out" / "se_board"
shutil.rmtree(out, ignore_errors=True)
subprocess.run(["npx.cmd", "remotion", "render", "src/index.ts", "Final", "out/se_board", "--props=projects/studio-empire-ep1/board.json", "--sequence", f"--frames=0-{len(pick) - 1}",
                "--image-format=jpeg", "--gl=angle", "--concurrency=" + arg("--concurrency", "1"), "--timeout=600000"], cwd=root, check=True, stdout=subprocess.DEVNULL)
files = sorted(out.glob("*.jp*g"), key=lambda p: int("".join(c for c in p.stem if c.isdigit())))
wide = props["shots"]["width"] > props["shots"]["height"]
cols, rows, w = (4, 6, 480) if wide else (8, 3, 270)
for old in (root / "out").glob(f"se_board_{tag}_0*.jpg"):
    old.unlink()
for n in range(0, len(files), cols * rows):
    part = root / "out" / "se_board_part"
    shutil.rmtree(part, ignore_errors=True)
    part.mkdir()
    for k, f in enumerate(files[n:n + cols * rows]):
        shutil.copy(f, part / f"{k:03d}.jpg")
    page = n // (cols * rows) + 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(part / "%03d.jpg"), "-vf", f"scale={w}:-1,tile={cols}x{rows}:padding=4:color=black",
                    "-frames:v", "1", "-q:v", "3", str(root / "out" / f"se_board_{tag}_{page:02d}.jpg")], check=True)
    print(f"sheet {page:02d}:", " ".join(x.split("_", 1)[1] + "" for x in names[n:n + cols * rows]))
print(len(files), "frames")
