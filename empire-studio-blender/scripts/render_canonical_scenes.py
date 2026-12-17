"""Render all 4 Empire Cinema 2.0 showcase scenes starring OUR EXACT CANONICAL BRIAN
(imported directly from empire-studio GLB — exact hair, cap, jacket, square blocky hands & canonical expressions!)
inside realistic Blender 5.2 Cycles OptiX worlds (Outdoor Meadow + Reptile Room).
Local axes inside Av_Root (rotated 180 deg Z):
  +X = Brian's Left (viewer right), -X = Brian's Right (viewer left)
  +Y = Brian's Front (toward camera), +Z = Up
  Arms hang along -Z -> +rot_x swings arm FORWARD toward camera; +rot_y lifts Right arm OUTWARD (-X); -rot_y lifts Left arm OUTWARD (+X).
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed
import canonical_cast as cc
import build_snapping_turtle as turtle_mod
import build_reptile_room as rr_mod

OUT_DIR = ed.RENDERS_DIR / "poc_canonical"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def render_outdoor_with_canonical_brian():
    """Load our saved realistic Outdoor Meadow set and place EXACT canonical Brian inside it!"""
    meadow_blend = ed.SETS_DIR / "outdoor_meadow.blend"
    bpy.ops.wm.open_mainfile(filepath=str(meadow_blend))
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=64, exposure=-0.12, look="AgX - Punchy")

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-0.10, 0.15, 0.0), rot_z_deg=10.0)
    cc.pose_joint(brian, "upper", (0, 0, -6))
    cc.pose_joint(brian, "head", (4, -5, -8))
    cc.pose_joint(brian, "shoulder_R", (22, 128, 0))   # Right arm raised outward & up waving!
    cc.pose_joint(brian, "fore_R", (18, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (-8, -14, 0))   # Left arm relaxed outward at side!
    cc.pose_joint(brian, "hip_R", (8, 0, 0))
    cc.pose_joint(brian, "hip_L", (-8, 0, 0))

    ed.create_camera("Cam_OutdoorCanon", (0.14, -3.10, 0.86), (0.04, 0.15, 0.96), lens=48.0, dof_fstop=2.8, dof_dist=3.22)
    bpy.context.scene.render.filepath = str(OUT_DIR / "scene4_canonical_outdoor.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] scene4_canonical_outdoor.png")


def render_reptile_room_with_canonical_brian():
    """Load our saved Reptile Room set and render all 3 Snapping Turtle shots with EXACT canonical Brian!"""
    rr_blend = ed.SETS_DIR / "reptile_room.blend"
    bpy.ops.wm.open_mainfile(filepath=str(rr_blend))
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=64, exposure=0.22, look="AgX - Punchy")

    set_col = bpy.data.collections.get("Set_ReptileRoom") or bpy.context.scene.collection
    brian = cc.load_canonical_character("brian", expression="laughChevron", location=(0.44, 0.12, 0.0), rot_z_deg=-10.0)
    turtle = turtle_mod.build_snapping_turtle("SnappingTurtle")
    fake_arm = rr_mod.build_fake_prank_arm(set_col)

    def pose_t(nm, rot_deg):
        o = bpy.data.objects.get(nm)
        if o:
            o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    # =========================================================================
    # SCENE 1: Faithful Setup — Exact Brian (laughChevron) holding Fake Prank Arm inside Turtle jaws!
    # =========================================================================
    cc.pose_joint(brian, "upper", (-3, 0, 4))
    cc.pose_joint(brian, "head", (6, 4, 10))
    cc.pose_joint(brian, "shoulder_R", (24, 34, 0))    # Reaches OUTWARD (-X toward turtle) & slightly forward!
    cc.pose_joint(brian, "fore_R", (14, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (-6, -10, 0))   # Left arm relaxed outward

    # Attach fake prank arm directly to Brian's classic blocky right hand!
    fore_r = brian["fore_R"]
    fake_arm.parent = fore_r
    fake_arm.location = Vector((0.0, 0.0, -0.82))
    fake_arm.scale = (3.33, 3.33, 3.33)
    fake_arm.rotation_euler = Euler((math.radians(-6), math.radians(-18), 0), "XYZ")

    turtle["root"].location = Vector((-0.80, 0.04, 0.0))
    turtle["root"].rotation_euler = Euler((0, 0, math.radians(-16)), "XYZ")
    turtle["root"].scale = (1.18, 1.18, 1.18)
    pose_t("Turtle_NeckPivot", (0, -32, 6))
    pose_t("Turtle_HeadPivot", (0, -6, 0))
    pose_t("Turtle_LowerJawPivot", (0, 30, 0))

    ed.create_camera("Cam_RR1", (0.04, -2.72, 1.05), (0.04, 0.35, 1.04), lens=44.0, dof_fstop=4.2, dof_dist=2.80)
    bpy.context.scene.render.filepath = str(OUT_DIR / "scene1_canonical_fake_bite.png")
    bpy.ops.render.render(write_still=True)

    # =========================================================================
    # SCENE 2: Punch-in Zoom — Exact Brian (smugTongue) dangling his square blocky hand over jaws!
    # =========================================================================
    cc.set_canonical_face(brian, "smugTongue")
    cc.pose_joint(brian, "upper", (7, 0, 8))
    cc.pose_joint(brian, "head", (-10, -5, 16))
    cc.pose_joint(brian, "shoulder_R", (32, 34, 0))    # Real arm reaches forward & outward toward turtle!
    cc.pose_joint(brian, "fore_R", (-24, 0, 0))        # Forearm angled gently down-forward so square hand dangles clearly over jaws!
    cc.pose_joint(brian, "shoulder_L", (8, -12, 0))

    fake_arm.parent = None
    fake_arm.scale = (1.0, 1.0, 1.0)
    fake_arm.location = Vector((6.0, 6.0, -3.0))

    turtle["root"].location = Vector((-0.74, 0.02, 0.0))
    pose_t("Turtle_NeckPivot", (0, -38, 10))
    pose_t("Turtle_HeadPivot", (0, -14, 4))
    pose_t("Turtle_LowerJawPivot", (0, 48, 0))

    ed.create_camera("Cam_RR2", (0.12, -2.14, 1.06), (0.12, 0.25, 1.02), lens=50.0, dof_fstop=3.2, dof_dist=2.22)
    bpy.context.scene.render.filepath = str(OUT_DIR / "scene2_canonical_taunt.png")
    bpy.ops.render.render(write_still=True)

    # =========================================================================
    # SCENE 3: Punchline — Turtle wears EXACT Brian's head+cap (smugSweat), headless Brian waves fake arm!
    # =========================================================================
    cc.set_canonical_face(brian, "smugSweat")
    cc.pose_joint(brian, "upper", (0, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (12, 134, 0))   # Raised HIGH & OUTWARD waving fake orange arm!
    cc.pose_joint(brian, "fore_R", (8, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (14, -22, 0))

    fake_arm.parent = fore_r
    fake_arm.location = Vector((0.0, 0.0, -0.82))
    fake_arm.scale = (3.33, 3.33, 3.33)
    fake_arm.rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")

    for hpart in ("Turtle_UpperJaw", "Turtle_LowerJaw", "Turtle_Tongue", "Turtle_Eye_L", "Turtle_Eye_R", "Turtle_Brow_L", "Turtle_Brow_R"):
        ob = bpy.data.objects.get(hpart)
        if ob:
            ob.hide_render = True

    turtle["root"].location = Vector((-0.56, 0.06, 0.0))
    turtle["root"].rotation_euler = Euler((0, 0, math.radians(-58)), "XYZ")
    pose_t("Turtle_NeckPivot", (0, -68, 0))

    # Move EXACT Brian head (with exact hair, cap, buckle, ES logo & smugSweat face!) onto the turtle's neck!
    b_head = brian["head"]
    if b_head:
        b_head.parent = None
        b_head.location = Vector((-0.37, -0.32, 0.60))
        b_head.rotation_euler = Euler((math.radians(4), math.radians(-6), math.radians(8)), "XYZ")
        b_head.scale = (0.315, 0.315, 0.315)

    ed.create_camera("Cam_RR3", (0.04, -2.98, 1.05), (0.04, 0.25, 0.98), lens=41.0, dof_fstop=4.5, dof_dist=3.00)
    bpy.context.scene.render.filepath = str(OUT_DIR / "scene3_canonical_punchline.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render_outdoor_with_canonical_brian()
    render_reptile_room_with_canonical_brian()
