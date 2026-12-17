"""Render Cinema Lineup Preview of all 11 reusable secondary characters (cast/extras/*.glb)
and also save self-contained .blend files in cast/extras/ for instant reuse across series & Shorts!
"""
import sys
from pathlib import Path
import bpy

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

EXTRAS = [
    ("student_chloe", "bigHappy"),
    ("student_liam", "confident"),
    ("student_zoe", "playful"),
    ("student_noah", "calm"),
    ("student_sofia", "bigHappy"),
    ("student_ethan", "cocky"),
    ("student_lily", "calm"),
    ("student_tyler", "confident"),
    ("student_mia", "wink"),
    ("student_sam", "amazed"),
    ("coach_miller", "confident"),
]

ed.clear_scene()
ed.setup_render_gpu(engine="CYCLES", width=1600, height=900, samples=28, exposure=0.12, look="AgX - Punchy")
ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.65, rot_z_deg=20.0, bg_visible=False)

bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0, 0, 0))
flr = bpy.context.active_object
flr.data.materials.append(ed.make_polyhaven_pbr_mat("LineupFloor", "oak_wood_planks", uv_scale=(6, 6), roughness_mult=0.5))

ed.add_area_light("Key", (-3.5, -5.0, 4.2), (0, 0.5, 1.0), energy=650, size=3.2, color=(1.0, 0.96, 0.90))
ed.add_area_light("Fill", (4.5, -4.0, 3.0), (0, 0.5, 1.0), energy=260, size=3.5, color=(0.86, 0.92, 1.0))
ed.add_area_light("Rim", (0.0, 4.5, 3.8), (0, 0.5, 1.2), energy=420, size=4.0, color=(0.94, 0.96, 1.0))

# Two neat rows: front row (6 students) + back row (5 students & Coach Miller slightly elevated on riser)
for idx, (cid, expr) in enumerate(EXTRAS):
    if idx < 6:
        x = (idx - 2.5) * 0.92
        y = -0.35
        z = 0.0
    else:
        x = ((idx - 6) - 2.0) * 1.02
        y = 0.85
        z = 0.16
    cc.load_canonical_character(cid, expression=expr, location=(x, y, z), rot_z_deg=0.0)

# Low wooden riser behind front row
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.95, 0.08))
riser = bpy.context.active_object
riser.scale = (6.6, 0.95, 0.16)
bpy.ops.object.transform_apply(scale=True)
riser.data.materials.append(ed.make_polyhaven_pbr_mat("RiserWood", "oak_wood_planks", uv_scale=(3, 1), roughness_mult=0.6))

out_dir = ed.RENDERS_DIR / "player2_preview"
out_dir.mkdir(parents=True, exist_ok=True)
ed.create_camera("Cam_Extras", (0.0, -5.6, 1.48), (0.0, 0.25, 1.02), lens=44.0, dof_fstop=5.6, dof_dist=5.8)
bpy.context.scene.render.filepath = str(out_dir / "secondary_cast_lineup.png")
bpy.ops.render.render(write_still=True)
print("[DONE] secondary_cast_lineup.png")
