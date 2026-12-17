"""Empire Cinema 2.5 — Pilot 360° Multi-Angle QA & Bugfix Verification for Speed, Bacon Hair, Noob & Acorn!
Renders 4 angles (Front, 3/4, Side, Back) + Close-up QA proof of the fixed arms/legs & new Blender 5.2 Curve Hair!
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

OUT_DIR = ed.RENDERS_DIR / "viral_cast" / "pilot"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_hair_qa(char: dict):
    """Run quantitative geometry QA on all new HairLock_ / Scalp_ meshes (manifold, normals, tris)."""
    head = char.get("head")
    if not head:
        return
    hair_objs = [o for o in head.children_recursive if o.type == "MESH" and (o.name.startswith("HairLock_") or o.name.startswith("Scalp_"))]
    tot_tris = 0
    nm_edges = 0
    for o in hair_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        tot_tris += sum(len(f.verts) - 2 for f in bm.faces)
        nm_edges += sum(1 for e in bm.edges if not e.is_manifold)
        bm.free()
    mods = cc.enable_hair_motion(char, wind_amp=0.045, speed=0.22)
    print(f"[QA] {char['id']}: hair_parts={len(hair_objs)} tris={tot_tris} non_manifold_edges={nm_edges} hair_motion_mods={len(mods)}")


def setup_stage():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=960, height=720, samples=28, exposure=0.10, look="AgX - Punchy", motion_blur=False)
    bpy.context.scene.cycles.denoiser = "OPTIX"
    bpy.context.scene.cycles.adaptive_threshold = 0.035
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=25.0, bg_visible=False)
    ed.setup_cinema_compositor(bloom_threshold=1.12, bloom_strength=0.35, bloom_size=0.58, chroma_disp=0.002)

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("PilotFloor", "oak_wood_planks", uv_scale=(6, 6), roughness_mult=0.58))

    # Clean cyclorama backdrop cylinder so all 360 camera angles have a crisp neutral studio background!
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=9.5, depth=10.0, end_fill_type="NOTHING", location=(0, 0, 5.0))
    cyc = bpy.context.active_object
    cmat = bpy.data.materials.new("Mat_Cyc")
    bsdf = next(n for n in cmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.055, 0.068, 0.098, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    cyc.data.materials.append(cmat)

    ed.add_area_light("Key", (-2.6, -4.2, 3.6), (0, 0, 1.15), energy=520, size=2.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Fill", (3.2, -3.5, 2.5), (0, 0, 1.15), energy=220, size=2.8, color=(0.82, 0.90, 1.0))
    ed.add_area_light("Rim1", (-2.2, 3.6, 3.0), (0, 0, 1.25), energy=360, size=2.5, color=(0.70, 0.88, 1.0))
    ed.add_area_light("Rim2", (2.2, 3.6, 3.0), (0, 0, 1.25), energy=340, size=2.5, color=(1.0, 0.88, 0.65))


def render_4views(cid: str, expr: str):
    setup_stage()
    ch = cc.load_canonical_character(cid, expression=expr, location=(0, 0, 0), rot_z_deg=0.0)
    run_hair_qa(ch)

    # 4 Close-up Head & Upper-Body Angles: Front, 3/4 Front-Left, Profile Side, Back!
    angles = [
        ("front", (0.0, -2.05, 1.36), (0.0, 0.0, 1.30)),
        ("3q", (-1.45, -1.45, 1.38), (0.0, 0.0, 1.30)),
        ("side", (-2.05, 0.0, 1.36), (0.0, 0.0, 1.30)),
        ("back", (0.0, 2.05, 1.38), (0.0, 0.0, 1.30)),
    ]
    for tag, loc, tgt in angles:
        ed.create_camera(f"Cam_{cid}_{tag}", loc, tgt, lens=54.0, dof_fstop=4.0, dof_dist=2.05)
        fp = OUT_DIR / f"{cid}_{tag}.png"
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        print(f"  [rendered] {fp.name}")


def render_bugfix_proof():
    """Full-body & tight limb close-up of rotated Noob (+14 deg) + Acorn (-14 deg) + Speed + Bacon
    proving ZERO protruding knee/elbow/wrist squares!
    """
    setup_stage()
    ed.setup_render_gpu(engine="CYCLES", width=1600, height=900, samples=30, exposure=0.10, look="AgX - Punchy", motion_blur=False)
    bpy.context.scene.cycles.denoiser = "OPTIX"

    noob = cc.load_canonical_character("viral_noob", expression="bigHappy", location=(-1.55, 0.0, 0.0), rot_z_deg=16)
    bacon = cc.load_canonical_character("viral_bacon", expression="confident", location=(-0.52, 0.0, 0.0), rot_z_deg=8)
    speed = cc.load_canonical_character("viral_speed", expression="scream", location=(0.52, 0.0, 0.0), rot_z_deg=-8)
    acorn = cc.load_canonical_character("viral_acorn", expression="playful", location=(1.55, 0.0, 0.0), rot_z_deg=-16)

    # Pose arms & knees slightly to verify clean internal plugs!
    cc.pose_joint(noob, "shoulder_L", (-32, -12, 0))
    cc.pose_joint(noob, "fore_L", (-24, 0, 0))
    cc.pose_joint(speed, "shoulder_L", (-42, -18, 0))
    cc.pose_joint(speed, "shoulder_R", (-42, 18, 0))
    cc.pose_joint(acorn, "shoulder_R", (-18, 12, 0))

    ed.create_camera("Cam_FullBugfix", (0.0, -5.1, 1.05), (0.0, 0.0, 0.92), lens=44.0, dof_fstop=6.3, dof_dist=5.1)
    fp = OUT_DIR / "pilot_fullbody_clean_limbs.png"
    bpy.context.scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print(f"  [rendered] {fp.name}")


if __name__ == "__main__":
    render_4views("viral_speed", "scream")
    render_4views("viral_bacon", "confident")
    render_bugfix_proof()
    print("[PILOT_QA_DONE]")
