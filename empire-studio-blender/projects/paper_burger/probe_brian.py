import sys
from pathlib import Path
import bpy
from mathutils import Vector
STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO / "scripts"))
import canonical_cast as cc
bpy.ops.wm.read_factory_settings(use_empty=True)
b = cc.load_canonical_character("brian", expression="smug", location=(0, 0, 0), rot_z_deg=0)
bpy.context.view_layer.update()
print("KEYS", sorted(b.keys()))
for k, v in b.items():
    if hasattr(v, "matrix_world"):
        print("JOINT", k, v.name, tuple(round(x, 3) for x in v.matrix_world.translation))
def bbox(ob):
    pts=[ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return tuple(round(min(p[i] for p in pts),3) for i in range(3)), tuple(round(max(p[i] for p in pts),3) for i in range(3))
for m in cc.get_descendant_meshes(b["head"]):
    print("HEADMESH", m.name, bbox(m))
fm = b.get("face_mat")
print("FACE_MAT", fm.name if fm else None)
for k in ("fore_R","fore_L"):
    print("HAND", k, tuple(round(x,3) for x in cc.get_hand_world_pos(b, k[-1])))
