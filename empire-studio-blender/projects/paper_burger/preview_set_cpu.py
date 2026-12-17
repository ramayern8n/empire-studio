"""CPU-only quick look at sets/burger_stand.blend (no GPU). Renders 3 small stills into board/set_preview_*.png"""
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO / "scripts"))
import empire_director as ed
bpy.ops.wm.open_mainfile(filepath=str(STUDIO / "sets" / "burger_stand.blend"))
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except TypeError: pass
out = STUDIO / "projects" / "paper_burger" / "board"; out.mkdir(exist_ok=True)
views = {
  "wide": ((-1.8, -3.6, 1.55), (-0.2, 3.0, 1.9), 32),
  "poster": ((2.2, -2.2, 1.45), (3.2, 3.0, 1.6), 35),
  "street": ((-12.0, 1.2, 1.1), (4.0, 1.5, 1.3), 28),
  "wide2": ((9.0, -5.5, 1.3), (-2.0, 3.0, 2.0), 30),
}
for name, (loc, tgt, lens) in views.items():
    cam = ed.create_camera("Cam_" + name, loc, tgt, lens=lens, dof_fstop=None)
    sc.camera = cam
    sc.render.filepath = str(out / f"set_preview_{name}.png")
    bpy.ops.render.render(write_still=True)
