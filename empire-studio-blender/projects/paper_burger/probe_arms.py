import sys, itertools
from pathlib import Path
import bpy
from mathutils import Vector
STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO / "scripts"))
import canonical_cast as cc
bpy.ops.wm.read_factory_settings(use_empty=True)
b = cc.load_canonical_character("brian", expression="smug", location=(0, 0, 0), rot_z_deg=0)
targets = {"hold": Vector((-0.13, -0.32, 1.00)), "mouth": Vector((-0.12, -0.30, 1.24)), "show": Vector((-0.15, -0.42, 1.12))}
res = {k: [] for k in targets}
for sx in range(-130, -9, 10):
    for fx in range(-130, 1, 10):
        for sz in (0, 12, 24, 36):
            cc.pose_joint(b, "shoulder_R", (sx, 0, sz)); cc.pose_joint(b, "fore_R", (fx, 0, 0))
            p = cc.get_hand_world_pos(b, "R")
            for k, t in targets.items():
                res[k].append(((p - t).length, sx, fx, sz, tuple(round(v, 3) for v in p)))
for k in targets:
    res[k].sort()
    print("TARGET", k, targets[k][:])
    for r in res[k][:4]:
        print("  ", [round(r[0], 3)] + list(r[1:]))
