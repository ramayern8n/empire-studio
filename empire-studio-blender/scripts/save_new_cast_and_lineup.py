"""Save canonical Blender 5.2 .blend files for Maya, Marcus & Erik, and render PLAYER 2 Full Cast Cinema Lineup!"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc


def main():
    out_dir = ed.RENDERS_DIR / "player2_preview"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Save standalone upgraded .blend files for Maya, Marcus & Erik (plus refresh all)
    for cid in ("maya", "marcus", "erik"):
        if not (cc.GLB_DIR / f"{cid}.glb").exists():
            print("[skip missing]", cid)
            continue
        ed.clear_scene()
        cc.load_canonical_character(cid, expression="bigHappy" if cid == "maya" else "confident")
        bpy.ops.file.pack_all()
        dest = ed.CAST_DIR / f"{cid}_canonical.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(dest))
        print(f"[saved] {dest.name}")

    # 2. Render Full PLAYER 2 Cast Lineup (1920x1080 Cycles OptiX AgX - Punchy)
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1920, height=1080, samples=48, exposure=0.08, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.45, rot_z_deg=25.0, bg_visible=False)

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("CastFloor", "concrete_floor_02", uv_scale=(6, 6), roughness_mult=0.82))

    ed.add_area_light("Key", (-2.6, -4.2, 3.6), (0, 0, 1.0), energy=380, size=2.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Fill", (3.2, -3.5, 2.2), (0, 0, 1.0), energy=140, size=2.6, color=(0.82, 0.90, 1.0))
    ed.add_area_light("Rim", (0.0, 3.8, 3.0), (0, 0, 1.2), energy=360, size=4.0, color=(0.70, 0.88, 1.0))

    lineup = [
        ("nana", "bigHappy", (-2.70, 0.35, 0.0), 14),
        ("josh", "laugh", (-1.80, 0.15, 0.0), 10),
        ("maya", "bigHappy", (-0.88, 0.02, 0.0), 6),
        ("brian", "confident", (0.00, -0.05, 0.0), 0),
        ("kyle", "cocky", (0.92, 0.02, 0.0), -8),
        ("marcus", "smug", (1.82, 0.18, 0.0), -12),
        ("erik", "surprised", (2.70, 0.35, 0.0), -16),
    ]
    chars = {}
    for cid, expr, loc, rot in lineup:
        c = cc.load_canonical_character(cid, expression=expr, location=loc, rot_z_deg=rot)
        chars[cid] = c

    # Friendly natural poses
    cc.pose_joint(chars["brian"], "shoulder_R", (-24, 14, -8))
    cc.pose_joint(chars["maya"], "shoulder_L", (-32, -16, 12))
    cc.pose_joint(chars["kyle"], "shoulder_L", (14, -18, 0))
    cc.pose_joint(chars["kyle"], "shoulder_R", (14, 18, 0))
    cc.pose_joint(chars["josh"], "shoulder_L", (-42, -14, 10))

    ed.create_camera("Cam_Lineup", (0.0, -7.25, 1.18), (0.0, 0.10, 0.94), lens=42.0, dof_fstop=6.3, dof_dist=7.3)
    bpy.context.scene.render.filepath = str(out_dir / "player2_cast_lineup.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] player2_cast_lineup.png")

    # 3. Close-up Hero Duo: Brian & Maya!
    ed.create_camera("Cam_BrianMaya", (-0.42, -2.25, 1.24), (-0.44, 0.0, 1.15), lens=56.0, dof_fstop=3.2, dof_dist=2.25)
    bpy.context.scene.render.filepath = str(out_dir / "brian_and_maya_hero.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] brian_and_maya_hero.png")


if __name__ == "__main__":
    main()
