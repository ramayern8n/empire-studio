"""One-sheet preview of viral cameos + 99-Nights creatures (static, fit-to-height, 1 PNG)."""
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
R = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(R / "scripts"))
import empire_director as ed

ITEMS = [
    ("cast/viral/viral_speed.glb", 1.7), ("cast/viral/viral_cr7.glb", 1.7),
    ("cast/viral/viral_mrbeast.glb", 1.7), ("assets/roblox_library/creatures/deer_99nights.glb", 2.4),
    ("assets/roblox_library/creatures/owl_99nights.glb", 1.2), ("assets/roblox_library/creatures/krampus_boss.glb", 2.4),
]
ed.clear_scene()
ed.setup_render_gpu(engine="CYCLES", width=1800, height=520, samples=16, exposure=0.15, look="AgX - Punchy")
ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.7, rot_z_deg=20, bg_visible=False)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ed.add_area_light("Key", (-2, -8, 6), (0, 0, 1), 900, 5)
ed.add_area_light("Rim", (3, 6, 5), (0, 0, 1), 500, 5)
x = -7.0
for rel, h in ITEMS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(R / rel))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("r", None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
    cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
    s = h / max(0.01, zmax - zmin)
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, math.radians(180))
    root.location = (x - cx * s * -1 * 0 , 0, -zmin * s)
    root.location.x = x
    x += 2.8
ed.create_camera("C", (0, -13, 1.5), (0, 0, 1.15), lens=45)
bpy.context.scene.render.filepath = str(R / "renders" / "player2_preview" / "cameo_creature_sheet.png")
bpy.ops.render.render(write_still=True)
print("[DONE]")
