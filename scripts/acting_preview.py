"""Renders a labelled video of Brian's gestures and expressions on the studio sweep.
usage (from the studio folder): .venv/Scripts/python scripts/acting_preview.py [--stills] [--only name,name]
  --stills  one picture per segment in out/acting/grid.jpg (quick check)  otherwise out/acting/brian_acting.mp4"""
import json, os, subprocess, sys, glob, shutil, imageio_ffmpeg
OUT = "out/acting"; os.makedirs(OUT, exist_ok=True)
cast = json.load(open("data/cast.json", encoding="utf-8"))
def talk(n): return [[a, a + w] for a, w in ((6, 8), (17, 5), (25, 11), (40, 7), (51, 9), (64, 6)) if a + w < n]
def seg(label, clip, face, n=60, speak=True, close=False, at=0, face2=None):
    s = {"label": label, "frames": n, "faces": [{"f": -1, "v": face}] + ([{"f": n // 2, "v": face2}] if face2 else []), "close": close}
    if clip: s["clips"] = [{"clip": clip, "at": at}]
    if speak: s["talk"] = talk(n)
    return s
SHOTS = [
    seg("Aceno", "waveHi", "confident"), seg("Explicando", "explain", "neutralTalk", 75), seg("Uma mao", "explainOne", "smug"),
    seg("Um detalhe importante", "fingerUp", "confident"), seg("Pensando", "thinking", "thinking", speak=False), seg("Apontando para voce", "pointViewer", "determined"),
    seg("Eu", "pointSelf", "wink"), seg("Joinha", "thumbsUp", "wink", 54, face2="amazed"), seg("Sei la", "shrugBig", "deadpan", face2="suspicious"),
    seg("Facepalm", "facepalm", "embarrassed", speak=False), seg("Segredo", "whisper", "suspicious"), seg("Susto", "startle", "surprised", 45, False),
    seg("Com medo", "scared", "nervous", 45), seg("Gargalhada", "laughBelly", "laugh", 45, False), seg("Palmas", "clap", "amazed", 45, False),
    seg("Maos na cintura", "handsOnHips", "determined"), seg("Triste", "sadSlump", "sad", 54, face2="crying"),
    seg("Rosto - surpreso", "rest", "surprised", 30, False, True), seg("Rosto - encantado", None, "amazed", 30, False, True),
    seg("Rosto - piscada", None, "playful", 30, False, True), seg("Rosto - pensativo", None, "thinking", 30, False, True),
    seg("Rosto - desconfiado", None, "suspicious", 30, False, True), seg("Rosto - sem graca", None, "embarrassed", 30, False, True),
    seg("Rosto - chorando", None, "crying", 30, False, True), seg("Rosto - falando", None, "confident", 75, True, True),
]
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
if only: SHOTS = [s for s in SHOTS if s["label"] in only]
labels = [s.pop("label") for s in SHOTS]
json.dump({"program": "sheet.acting", "props": {"cast": cast, "character": "brian", "shots": SHOTS}}, open(f"{OUT}/props.json", "w", encoding="utf-8"))
tmp = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "empire-render-tmp"); os.makedirs(tmp, exist_ok=True)
frames = f"{OUT}/frames"; shutil.rmtree(frames, ignore_errors=True)
starts = [sum(s["frames"] for s in SHOTS[:i]) for i in range(len(SHOTS))]
ff, font = imageio_ffmpeg.get_ffmpeg_exe(), "C\\:/Windows/Fonts/arialbd.ttf"
base = f"npx remotion {{}} src/index.ts ActingSheet {{}} --props={OUT}/props.json --gl=angle --timeout=180000"
def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, errors="replace", env=dict(os.environ, TMP=tmp, TEMP=tmp))
    if r.returncode: sys.exit(r.stdout[-3000:] + r.stderr[-2000:])
def text(t, y=22, size=30): return f"drawtext=fontfile='{font}':text='{t}':fontsize={size}:fontcolor=0x3C1E5A:x=(w-tw)/2:y={y}"
if "--stills" in sys.argv:
    # one picture from the middle of each segment: render every frame list once as a sparse sequence
    pick = [st + int(s["frames"] * 0.62) for st, s in zip(starts, SHOTS)]
    json.dump({"program": "sheet.acting", "props": {"cast": cast, "character": "brian", "shots": SHOTS, "pick": pick}}, open(f"{OUT}/props.json", "w", encoding="utf-8"))
    run(base.format("render", frames) + " --sequence --image-format=jpeg --concurrency=1")
    files = sorted(glob.glob(frames + "/*.jpeg"), key=lambda p: int(p.split("-")[-1].split(".")[0]))
    cmd = [ff, "-y", "-loglevel", "error"]
    for p in files: cmd += ["-i", p]
    cols = 6
    g = "".join(f"[{i}]scale=270:360,{text(l, 6, 18)}[s{i}];" for i, l in enumerate(labels)) + "".join(f"[s{i}]" for i in range(len(pick)))
    g += f"xstack=inputs={len(pick)}:fill=white:layout=" + "|".join(f"{(i % cols) * 270}_{(i // cols) * 360}" for i in range(len(pick))) if len(pick) > 1 else "null"
    subprocess.run(cmd + ["-filter_complex", g, "-frames:v", "1", "-q:v", "3", f"{OUT}/grid.jpg"], check=True)
else:
    run(base.format("render", frames) + " --sequence --image-format=jpeg --jpeg-quality=90 --concurrency=1")
    files = sorted(glob.glob(frames + "/*.jpeg"), key=lambda p: int(p.split("-")[-1].split(".")[0]))
    open(f"{OUT}/list.txt", "w").write("".join(f"file 'frames/{os.path.basename(p)}'\nduration {1/30}\n" for p in files))
    vf = ",".join(text(l) + f":enable='between(n\\,{st}\\,{st + s['frames'] - 1})'" for l, st, s in zip(labels, starts, SHOTS))
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-vf", vf, "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", f"{OUT}/brian_acting.mp4"], check=True)
print("done", len(files), "frames")
