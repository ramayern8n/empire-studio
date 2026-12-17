"""Renders the 48-shot full storyboard (out/sc_board.jpg) AND the 15%/50%/85% action-check sheets
(out/sc_action_1.jpg, out/sc_action_2.jpg) in safe batches so we can visually verify EVERY shot and action!
Usage: .venv\\Scripts\\python.exe projects\\secret-closet\\render_boards.py"""
import json, math, pathlib, shutil, subprocess, sys

here = pathlib.Path(__file__).parent
root = here.parent.parent
out_dir = root / "out"
out_dir.mkdir(exist_ok=True)

def get_ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

FFMPEG = get_ffmpeg()

def render_picked(props_file, name, tile_cols, tile_rows, split_half=False):
    props = json.loads((here / props_file).read_text(encoding="utf-8"))
    n_frames = len(props["pick"])
    frames_dir = out_dir / f"{name}_f"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    # Render in safe batches of 24 frames to stay well within GPU/memory limits
    batch = 24
    for start in range(0, n_frames, batch):
        end = min(n_frames - 1, start + batch - 1)
        bdir = out_dir / f"{name}_b_{start}"
        if bdir.exists():
            shutil.rmtree(bdir)
        cmd = [
            "npx.cmd", "remotion", "render", "src/index.ts", "Final", str(bdir),
            f"--props={here / props_file}", "--sequence", "--image-format=jpeg",
            f"--frames={start}-{end}", "--gl=angle", "--scale=0.34",
            "--concurrency=1", "--timeout=180000",
        ]
        print(f"Rendering {name} frames {start}-{end} / {n_frames - 1} ...")
        r = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
        if r.returncode != 0:
            print("FAILED", name, start, end)
            print(r.stdout[-1200:])
            print(r.stderr[-1200:])
            sys.exit(1)
        for f in sorted(bdir.glob("*.jpeg")) + sorted(bdir.glob("*.jpg")):
            # Extract numeric frame index
            digits = "".join(ch for ch in f.stem if ch.isdigit())
            idx = int(digits)
            shutil.move(str(f), str(frames_dir / f"t{idx:04d}.jpg"))
        shutil.rmtree(bdir)

    if not split_half:
        sheet = out_dir / f"{name}.jpg"
        subprocess.run(
            [FFMPEG, "-v", "error", "-y", "-framerate", "1", "-i", str(frames_dir / "t%04d.jpg"),
             "-vf", f"tile={tile_cols}x{tile_rows}:padding=6:color=white", "-frames:v", "1", str(sheet)],
            check=True,
        )
        print(f"OK -> {sheet} ({n_frames} frames)")
    else:
        half = (n_frames + 1) // 2
        # Split cleanly at multiple of 3 (each action shot = 3 frames: 15%, 50%, 85%)
        half = (half // 3) * 3
        for part, (a, b) in enumerate([(0, half), (half, n_frames)], 1):
            pdir = out_dir / f"{name}_p{part}"
            if pdir.exists():
                shutil.rmtree(pdir)
            pdir.mkdir()
            for k, idx in enumerate(range(a, b)):
                shutil.copy(str(frames_dir / f"t{idx:04d}.jpg"), str(pdir / f"p{k:04d}.jpg"))
            rows = math.ceil((b - a) / tile_cols)
            sheet = out_dir / f"{name}_{part}.jpg"
            subprocess.run(
                [FFMPEG, "-v", "error", "-y", "-framerate", "1", "-i", str(pdir / "p%04d.jpg"),
                 "-vf", f"tile={tile_cols}x{rows}:padding=6:color=white", "-frames:v", "1", str(sheet)],
                check=True,
            )
            shutil.rmtree(pdir)
            print(f"OK -> {sheet} ({b - a} frames)")

render_picked("board.json", "sc_board", 8, 6, split_half=False)
render_picked("action_check.json", "sc_action", 6, 6, split_half=True)
