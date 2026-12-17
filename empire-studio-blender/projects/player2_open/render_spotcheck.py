"""Quick spot-check render of Cold Open v2 polished frames f24 (shoe dissolve) & f910 (sleek speed-streaks)."""
import sys
from pathlib import Path
import bpy

PROJ = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open")
sys.path.insert(0, str(PROJ))
import animate_open as ao

h = ao.setup_scene()
ao.ed.setup_render_gpu(engine="CYCLES", width=960, height=540, samples=22, exposure=0.14, look="AgX - Punchy")
out_dir = PROJ / "board_v2"
for idx, fr in ((1, 24), (10, 910), (11, 1010)):
    ao.apply_frame(h, fr)
    fp = out_dir / f"board_{idx:02d}_f{fr:04d}.png"
    bpy.context.scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print(f"[spotcheck] {fp.name}")
print("[SPOTCHECK_DONE]")
