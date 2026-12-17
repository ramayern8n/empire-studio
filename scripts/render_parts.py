"""Renders a long video in parts so that a shutdown only costs the part in progress. Run it again to carry on.
usage (from the studio folder): .venv/Scripts/python scripts/render_parts.py projects/<name> out/<name>.mp4 [--size 500] [--concurrency 2] [--scale 1.5]
A props file may be given instead of the project folder (projects/<name>/short1.json) to render that one.

Parts go to out/<name>_parts/ without sound; finished parts are skipped on the next run. When all are there they are
joined without re-encoding and the mixed audio is laid under them. If final.json changed since the parts were made,
the script stops: delete the parts folder to render the new version."""
import sys, os, json, glob, time, hashlib, shutil, subprocess
import imageio_ffmpeg, cv2

args = sys.argv[1:]; size = 500; conc = 2; scale = "1"
if "--size" in args: i = args.index("--size"); size = int(args[i + 1]); del args[i:i + 2]
if "--concurrency" in args: i = args.index("--concurrency"); conc = int(args[i + 1]); del args[i:i + 2]   # 1 when Chrome runs out of memory on heavy fire shots
if "--scale" in args: i = args.index("--scale"); scale = args[i + 1]; del args[i:i + 2]   # 1.5 on a 720x1280 project gives 1080x1920
if len(args) != 2: sys.exit(__doc__)
proj, out = args
final = (proj if proj.endswith(".json") else os.path.join(proj, "final.json")).replace("\\", "/")
fin = json.load(open(final, encoding="utf-8"))
total = sum(s["frames"] for s in fin["shots"]["shots"])
audio = os.path.join("public", fin["audio"])
if not os.path.exists(audio): sys.exit(f"mixed audio not found: {audio}")
parts = os.path.splitext(out)[0] + "_parts"; os.makedirs(parts, exist_ok=True)

digest = hashlib.sha1(open(final, "rb").read()).hexdigest() + f" size={size} scale={scale}"
mark = os.path.join(parts, "final.sha1")
if os.path.exists(mark) and open(mark).read() != digest: sys.exit(f"final.json or --size changed since these parts were rendered. Delete {parts} and run again.")
open(mark, "w").write(digest)

# its own temp folder: a part once failed at the last step because Remotion's folder in %TEMP% had disappeared
tmpdir = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "empire-render-tmp"); os.makedirs(tmpdir, exist_ok=True)
env = dict(os.environ, TMP=tmpdir, TEMP=tmpdir)

def frames_in(path):
    c = cv2.VideoCapture(path); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release(); return n

ranges = [(a, min(total, a + size) - 1) for a in range(0, total, size)]
files = []
for k, (a, b) in enumerate(ranges):
    path = f"{parts}/part_{k:02d}.mp4".replace("\\", "/"); files.append(path)
    if os.path.exists(path) and frames_in(path) == b - a + 1:
        print(f"part {k + 1}/{len(ranges)} already done", flush=True); continue
    tmp = path[:-4] + ".tmp.mp4"; t0 = time.time()
    print(f"part {k + 1}/{len(ranges)}: frames {a}-{b} started {time.strftime('%H:%M')}", flush=True)
    cmd = f'npx remotion render src/index.ts Final "{tmp}" --props={final} --gl=angle --crf=16 --concurrency={conc} --timeout=180000 --muted --scale={scale} --frames={a}-{b}'
    with open(f"{parts}/part_{k:02d}.log", "w", encoding="utf-8") as log:
        r = subprocess.run(cmd, shell=True, stdout=log, stderr=subprocess.STDOUT, env=env)
    if r.returncode: sys.exit(f"part {k + 1} failed; see {parts}/part_{k:02d}.log")
    if frames_in(tmp) != b - a + 1: sys.exit(f"part {k + 1} has {frames_in(tmp)} frames, expected {b - a + 1}")
    os.replace(tmp, path)
    print(f"part {k + 1}/{len(ranges)} done in {(time.time() - t0) / 60:.1f} min", flush=True)

listing = f"{parts}/list.txt"
open(listing, "w", encoding="utf-8").write("".join(f"file '{os.path.basename(f)}'\n" for f in files))
ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-i", audio, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ac", "2", "-movflags", "+faststart", out], check=True)
n = frames_in(out)
if n != total: sys.exit(f"joined video has {n} frames, expected {total}")
print(f"DONE: {out} ({n} frames, {os.path.getsize(out) / 1e6:.1f} MB). Now run scripts/glitch_check.py on it. Parts are in {parts}")
