"""Funny Remix step 1: measures a short real clip so the gag script can be written from numbers.
usage (from the studio folder): .venv/Scripts/python scripts/remix_analyze.py "<clip>" projects/<name>

Writes into projects/<name>/: contact_sheet_4fps.png (one frame per 0.25 s, read left to right, top to bottom),
and prints: duration and size, scene cuts, the motion curve (max frame difference per 0.5 s) and the sound level
per 0.25 s (peak RMS). It measures levels only: it cannot hear what the sound is, so say so in analysis.md."""
import sys, os, re, math, shutil, subprocess, collections
import imageio_ffmpeg

if len(sys.argv) != 3: sys.exit(__doc__)
clip, proj = sys.argv[1], sys.argv[2]
os.makedirs(proj, exist_ok=True)
FF = shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()

def run(args):
    return subprocess.run([FF, "-hide_banner", "-v", "error", "-y"] + args, capture_output=True, text=True)

info = subprocess.run([FF, "-hide_banner", "-i", clip], capture_output=True, text=True).stderr
m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info); dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
size = re.search(r"Video:.*?, (\d{3,5})x(\d{3,5})", info)
print(f"duration {dur:.2f} s, size {size[1]}x{size[2]}" if size else f"duration {dur:.2f} s")
print("rule of thumb: the real clip should be at most about 10 s and its joke understood in the first 1-2 s")

n = math.ceil(dur * 4); cols = 8; rows = math.ceil(n / cols)
sheet = os.path.join(proj, "contact_sheet_4fps.png")
run(["-i", clip, "-vf", f"fps=4,scale=180:-1,tile={cols}x{rows}", "-frames:v", "1", sheet])
print("contact sheet:", sheet, f"({n} frames, each = 0.25 s)")

tmp = os.path.join(proj, "_measure"); os.makedirs(tmp, exist_ok=True)
mot = os.path.join(tmp, "motion.txt").replace("\\", "/"); aud = os.path.join(tmp, "rms.txt").replace("\\", "/"); sc = os.path.join(tmp, "scene.txt").replace("\\", "/")
def esc(p): return p.replace(":", "\\:")
run(["-i", clip, "-vf", f"fps=10,scale=108:-1,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file='{esc(mot)}'", "-f", "null", "-"])
run(["-i", clip, "-vf", f"select='gt(scene,0.25)',metadata=print:file='{esc(sc)}'", "-f", "null", "-"])
run(["-i", clip, "-af", f"astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file='{esc(aud)}'", "-f", "null", "-"])

def pairs(path, key):
    t = None; out = []
    if not os.path.exists(path): return out
    for l in open(path):
        a = re.search(r"pts_time:([\d.]+)", l)
        if a: t = float(a[1])
        b = re.search(key + r"=(\S+)", l)
        if b and t is not None:
            try: out.append((t, float(b[1])))
            except ValueError: out.append((t, -90.0))
    return out

cuts = sorted({t for t, _ in pairs(sc, "scene")} | {float(x) for x in re.findall(r"pts_time:([\d.]+)", open(sc).read())}) if os.path.exists(sc) else []
print("scene cuts at:", ", ".join(f"{c:.2f}s" for c in cuts) if cuts else "none (one continuous take)")

print("\nmotion (max per 0.5 s):")
b = collections.defaultdict(list)
for t, v in pairs(mot, "lavfi.signalstats.YAVG"): b[int(t * 2) / 2].append(v)
for k in sorted(b): print(f"{k:4.1f}s {max(b[k]):5.1f} " + "#" * int(max(b[k]) * 2))

print("\nsound (peak RMS per 0.25 s, dB; louder = nearer 0):")
b = collections.defaultdict(list)
for t, v in pairs(aud, "lavfi.astats.Overall.RMS_level"): b[int(t * 4) / 4].append(v)
for k in sorted(b): print(f"{k:5.2f}s {max(b[k]):6.1f} dB")

shutil.rmtree(tmp, ignore_errors=True)
print("\nnext: look at the contact sheet, then write projects/<name>/analysis.md (premise in one sentence + moments table)")
