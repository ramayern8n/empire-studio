"""Empire Studios Funny Remix — 'Speed's 10-Ton Vault Door Prank Backfires' (`speed_door_slam`)
Full 378-frame (12.60 s @ 30 fps) Empire Cinema 2.5 (Blender 5.2 Cycles OptiX) Animation!

Shots:
  S1  (1..54)    Faithful hallway match — Speed holds open white door grinning & beckoning for round 2
  S2  (55..111)  CaseOh earthquake sprint through red-brick kitchen — art rattles & boxes hop!
  S3  (112..150) Tight close-up — Speed hits iconic deadpan side-eye (Vine Boom!) -> evil grin
  S4  (151..204) Escalation — Speed slams a 10-TON TITANIUM VAULT DOOR into the doorway & locks wheel smugly
  S5  (205..240) Full-speed CaseOh charge -> 0.18 s dead silence macro 5 cm from the steel door!
  S6  (241..309) CLIMAX — 3-frame hit-stop + impact frame! CaseOh blasts 10-ton door + Speed into stairs!
  S7  (310..378) Held 2.30 s final reaction close-up — Speed plastered in bent door, spinning wheel drops, final side-eye!

Usage:
  blender --background --python animate_door_slam.py -- --mode board
  blender --background --python animate_door_slam.py -- --mode render --start 1 --end 378
  blender --background --python animate_door_slam.py -- --mode board --frames 24,88,128,192
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_door_slam"
TEX_DIR = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
BOARD_DIR = PROJ_DIR / "board"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

TOTAL_FRAMES = 378  # 12.60 s @ 30 fps (+ 5.05 s real hook-3.mp4 = 17.65 s Short!)
# 12 key frames covering every single shot (25% & 85% checks + climax impact!)
BOARD_FRAMES = [18, 76, 102, 126, 168, 196, 222, 238, 244, 278, 336, 362]


def clamp01(t: float) -> float:
    return max(0.0, min(1.0, t))


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in(t: float) -> float:
    t = clamp01(t)
    return t * t * t


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec(a, b, t: float):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def make_col(name: str):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_tree_visible(root_obj, visible: bool):
    if not root_obj:
        return
    root_obj.hide_render = not visible
    root_obj.hide_viewport = not visible
    for ch in root_obj.children_recursive:
        ch.hide_render = not visible
        ch.hide_viewport = not visible


def make_emissive_mat(name: str, hex_col: str, strength: float = 12.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = ed.hex_to_linear(hex_col)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_image_mat(name: str, img_path: Path, roughness=0.35, emit_strength=0.18):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def aim_camera(cam, loc, target, lens=35.0, roll_deg=0.0, fstop=None, focus_dist=None):
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    quat = direction.to_track_quat("-Z", "Y")
    if abs(roll_deg) > 1e-4:
        quat = quat @ Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam.rotation_euler = quat.to_euler()
    cam.data.lens = lens
    if fstop is not None:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = focus_dist if focus_dist is not None else direction.length
    else:
        cam.data.dof.use_dof = False


def reset_character_pose(ch):
    if not ch:
        return
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R", "ankle_L", "ankle_R"):
        cc.pose_joint(ch, j, (0.0, 0.0, 0.0))


def pose_sprint(ch, phase: float, lean_deg: float = 18.0, stride: float = 52.0, arm_swing: float = 64.0):
    """Dynamic cartoon/cinema sprint stride cycle with clean knee bend & torso twist."""
    s = math.sin(phase)
    c = math.cos(phase)
    cc.pose_joint(ch, "lean", (lean_deg + 3.0 * abs(s), 0.0, 6.0 * s))
    cc.pose_joint(ch, "head", (-lean_deg * 0.65, 0.0, -4.0 * s))
    # Legs (negative X = thigh forward, positive X = knee bend backward)
    cc.pose_joint(ch, "hip_L", (-stride * s, 0.0, 4.0))
    cc.pose_joint(ch, "hip_R", (stride * s, 0.0, -4.0))
    cc.pose_joint(ch, "knee_L", (max(8.0, 58.0 * max(0.0, c) + 22.0 * max(0.0, s)), 0.0, 0.0))
    cc.pose_joint(ch, "knee_R", (max(8.0, 58.0 * max(0.0, -c) + 22.0 * max(0.0, -s)), 0.0, 0.0))
    # Arms opposite to legs
    cc.pose_joint(ch, "shoulder_L", (arm_swing * s - 12.0, 0.0, 14.0))
    cc.pose_joint(ch, "shoulder_R", (-arm_swing * s - 12.0, 0.0, -14.0))
    cc.pose_joint(ch, "fore_L", (-72.0 - 14.0 * max(0.0, -s), 0.0, 0.0))
    cc.pose_joint(ch, "fore_R", (-72.0 - 14.0 * max(0.0, s), 0.0, 0.0))


def pose_calm_walk(ch, phase: float):
    """Relaxed unbothered CaseOh walk cycle after obliterating the 10-ton door."""
    s = math.sin(phase)
    cc.pose_joint(ch, "lean", (3.0, 0.0, 3.0 * s))
    cc.pose_joint(ch, "hip_L", (-24.0 * s, 0.0, 3.0))
    cc.pose_joint(ch, "hip_R", (24.0 * s, 0.0, -3.0))
    cc.pose_joint(ch, "knee_L", (max(4.0, 26.0 * max(0.0, -s)), 0.0, 0.0))
    cc.pose_joint(ch, "knee_R", (max(4.0, 26.0 * max(0.0, s)), 0.0, 0.0))
    cc.pose_joint(ch, "shoulder_L", (18.0 * s, 0.0, 10.0))
    cc.pose_joint(ch, "shoulder_R", (-18.0 * s, 0.0, -10.0))
    cc.pose_joint(ch, "fore_L", (-18.0, 0.0, 0.0))
    cc.pose_joint(ch, "fore_R", (-18.0, 0.0, 0.0))


def build_master_scene():
    ed.clear_scene()
    ed.setup_render_gpu(
        engine="CYCLES", width=1080, height=1920, samples=28,
        exposure=0.08, look="AgX - Punchy", motion_blur=False, shutter=0.45,
    )
    comp = ed.setup_cinema_compositor(bloom_threshold=1.12, bloom_strength=0.40, bloom_size=0.65, chroma_disp=0.003)
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.35, rot_z_deg=25.0, bg_visible=False)

    # 1. Append permanent photorealistic hallway + red-brick apartment set!
    col_set = append_collection(ed.SETS_DIR / "apartment_hallway.blend", "Set_ApartmentHallway")
    col_props = make_col("Hero_Props")
    col_vfx = make_col("Hero_VFX")

    white_door = bpy.data.objects.get("Hallway_WhiteDoor")
    framed_art = bpy.data.objects.get("Kitchen_FramedArt")
    boxes = [bpy.data.objects.get(f"Hallway_Box_{i}") for i in (1, 2, 3)]
    box_rest = [(b.location.copy(), b.rotation_euler.copy()) if b else (Vector(), Euler()) for b in boxes]

    # 2. Load Hero Sculta 10-Ton Titanium Vault Door + Front/Back Spinning Wheels + 10 TONS Signs!
    vault_door = sp.load_prop("prop_vault_door", col_props, location=(-0.55, -0.06, 0.0), rot_z_deg=0.0, scale=1.0, instance_name="Hero_VaultDoor")
    m_sign = make_image_mat("Vault_10TonsSignMat", TEX_DIR / "vault_sign_10tons.png", roughness=0.32, emit_strength=0.22)

    # Crisp 10 TONS warning stencil planes cleanly offset on BOTH faces (-Y hallway & +Y apartment -> ZERO Z-fighting!)
    for sy, rz, tag in ((-0.158, 0.0, "F"), (0.158, 180.0, "B")):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
        pl = bpy.context.active_object
        pl.name = f"Vault_Sign_{tag}"
        pl.scale = (0.86, 0.27, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        pl.data.materials.append(m_sign)
        link_to(pl, col_props)
        pl.parent = vault_door
        pl.location = Vector((0.58, sy, 1.88))
        pl.rotation_euler = Euler((math.radians(90.0), 0.0, math.radians(rz)), "XYZ")

    # Separate front & back vault wheels (front wheel detaches & spins near Speed's face in S7!)
    wheel_f = sp.load_prop("prop_vault_wheel", col_props, location=(0.60, -0.19, 1.12), rot_z_deg=0.0, scale=1.0, instance_name="Hero_VaultWheel_F")
    wheel_f.parent = vault_door
    wheel_f.location = Vector((0.60, -0.19, 1.12))

    wheel_b = sp.load_prop("prop_vault_wheel", col_props, location=(0.60, 0.19, 1.12), rot_z_deg=180.0, scale=1.0, instance_name="Hero_VaultWheel_B")
    wheel_b.parent = vault_door
    wheel_b.location = Vector((0.60, 0.19, 1.12))
    wheel_b.rotation_euler = Euler((0.0, 0.0, math.radians(180.0)), "XYZ")

    # Detached loose wheel specifically for S7 close-up comedy gag!
    wheel_s7 = sp.load_prop("prop_vault_wheel", col_props, location=(0, 0, -5), rot_z_deg=0.0, scale=0.68, instance_name="Hero_VaultWheel_S7")

    # 3. Load Canonical Viral Cast: IShowSpeed (Protagonist) + CaseOh (Unstoppable Tank!)
    speed = cc.load_canonical_character("viral_speed", expression="speedLaughHold", location=(-0.62, -1.02, 0.0), rot_z_deg=115.0)
    caseoh = cc.load_canonical_character("viral_caseoh", expression="stoicFocus", location=(0.04, 4.60, 0.0), rot_z_deg=0.0)
    caseoh["world"].scale = (1.16, 1.16, 1.14)

    speed_hair = cc.enable_hair_motion(speed, wind_amp=0.042, speed=0.24, seed=7)
    caseoh_hair = cc.enable_hair_motion(caseoh, wind_amp=0.028, speed=0.20, seed=19)

    # Extra crisp face key light that gently follows close-ups (never washes out AgX!)
    face_key = ed.add_area_light("Face_HeroKey", (0.2, -1.8, 1.65), (-0.4, -0.9, 1.3), energy=48.0, size=0.9, color=(1.0, 0.98, 0.94))
    face_key.visible_glossy = False
    link_to(face_key, col_vfx)

    # 4. Elegant Cinema 2.5 VFX (Golden Mach shockwave ring + 18 steel sparks + 10 speed streaks!)
    m_shock = make_emissive_mat("VFX_ShockGold", "#ffcf48", strength=16.0)
    m_spark = make_emissive_mat("VFX_SparkOrange", "#ff8c24", strength=22.0)
    m_streak = make_emissive_mat("VFX_SpeedStreak", "#fff4d2", strength=11.0)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.65, minor_radius=0.024, major_segments=40, minor_segments=12, location=(0, 0, -5))
    shock_ring = bpy.context.active_object
    shock_ring.name = "VFX_ShockRing"
    shock_ring.data.materials.append(m_shock)
    link_to(shock_ring, col_vfx)

    sparks = []
    rng_sp = random.Random(707)
    for i in range(18):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -5))
        sp_o = bpy.context.active_object
        sp_o.name = f"VFX_Spark_{i:02d}"
        sp_o.scale = (0.012, rng_sp.uniform(0.08, 0.22), 0.012)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        sp_o.data.materials.append(m_spark)
        link_to(sp_o, col_vfx)
        sparks.append({
            "obj": sp_o,
            "dir": Vector((rng_sp.uniform(-1.2, 1.2), rng_sp.uniform(-2.6, -0.4), rng_sp.uniform(-0.3, 1.4))).normalized(),
            "spd": rng_sp.uniform(3.2, 7.8),
        })

    streaks = []
    rng_st = random.Random(909)
    for i in range(10):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -5))
        st_o = bpy.context.active_object
        st_o.name = f"VFX_Streak_{i:02d}"
        st_o.scale = (0.008, rng_st.uniform(0.45, 0.95), 0.008)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        st_o.data.materials.append(m_streak)
        link_to(st_o, col_vfx)
        streaks.append({
            "obj": st_o,
            "ox": rng_st.uniform(-0.95, 0.95),
            "oz": rng_st.uniform(0.25, 2.05),
            "phase": rng_st.uniform(0.0, 1.0),
        })

    cam = ed.create_camera("Cam_Main", (0.14, -2.55, 1.24), (-0.08, 0.40, 1.18), lens=32.0, dof_fstop=3.2)

    return {
        "comp": comp,
        "cam": cam,
        "col_set": col_set,
        "white_door": white_door,
        "framed_art": framed_art,
        "boxes": boxes,
        "box_rest": box_rest,
        "vault_door": vault_door,
        "wheel_f": wheel_f,
        "wheel_b": wheel_b,
        "wheel_s7": wheel_s7,
        "speed": speed,
        "caseoh": caseoh,
        "speed_hair": speed_hair,
        "caseoh_hair": caseoh_hair,
        "face_key": face_key,
        "shock_ring": shock_ring,
        "sparks": sparks,
        "streaks": streaks,
    }


def set_hair_amp(mods, amp: float):
    for m in mods:
        if "Bounce" in m.name:
            m.height = amp * 1.55
        else:
            m.height = amp * 2.85


def hide_vfx(ctx):
    ctx["shock_ring"].hide_render = True
    ctx["shock_ring"].hide_viewport = True
    for s in ctx["sparks"]:
        s["obj"].hide_render = True
        s["obj"].hide_viewport = True
    for st in ctx["streaks"]:
        st["obj"].hide_render = True
        st["obj"].hide_viewport = True


# ==============================================================================
# MASTER PER-FRAME CHOREOGRAPHY (f = 1 .. 378)
# ==============================================================================
def apply_frame(ctx, f: int):
    scene = bpy.context.scene
    scene.frame_set(f)

    cam = ctx["cam"]
    comp = ctx["comp"]
    speed = ctx["speed"]
    caseoh = ctx["caseoh"]
    white_door = ctx["white_door"]
    vault_door = ctx["vault_door"]
    wheel_f = ctx["wheel_f"]
    wheel_b = ctx["wheel_b"]
    wheel_s7 = ctx["wheel_s7"]
    framed_art = ctx["framed_art"]
    boxes = ctx["boxes"]
    box_rest = ctx["box_rest"]
    face_key = ctx["face_key"]

    # Clean defaults every frame
    hide_vfx(ctx)
    comp["lens"].inputs["Dispersion"].default_value = 0.003
    comp["glare"].inputs["Strength"].default_value = 0.40
    scene.view_settings.exposure = 0.08
    reset_character_pose(speed)
    reset_character_pose(caseoh)
    speed["world"].scale = (1.0, 1.0, 1.0)
    caseoh["world"].scale = (1.16, 1.16, 1.14)
    set_hair_amp(ctx["speed_hair"], 0.036)
    set_hair_amp(ctx["caseoh_hair"], 0.025)
    face_key.data.energy = 42.0

    # Restore set props
    set_tree_visible(white_door, True)
    white_door.location = Vector((-0.54, -0.09, 0.0))
    white_door.rotation_euler = Euler((0.0, 0.0, math.radians(-82.0)), "XYZ")

    set_tree_visible(vault_door, False)
    vault_door.location = Vector((-0.55, -0.06, 0.0))
    vault_door.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    wheel_f.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    wheel_b.rotation_euler = Euler((0.0, 0.0, math.radians(180.0)), "XYZ")
    set_tree_visible(wheel_s7, False)

    if framed_art:
        framed_art.location = Vector((0.82, 5.71, 1.92))
        framed_art.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    for b, (loc0, rot0) in zip(boxes, box_rest):
        if b:
            b.location = loc0.copy()
            b.rotation_euler = rot0.copy()

    # ==========================================================================
    # SHOT 1 (f 1..54): FAITHFUL HALLWAY MATCH — Speed Beckons for Round 2!
    # ==========================================================================
    if 1 <= f <= 54:
        t = (f - 1) / 53.0
        set_tree_visible(speed["world"], True)
        set_tree_visible(caseoh["world"], False)

        # White door held open cleanly into left hallway (-82..-74 deg)
        door_sw = -78.0 + 6.0 * math.sin(t * math.pi * 2.0)
        white_door.rotation_euler = Euler((0.0, 0.0, math.radians(door_sw)), "XYZ")

        # Speed stands cleanly in left-third (100% inside frame, ZERO left-edge crop!)
        speed["world"].location = Vector((-0.26, -1.26, 0.0))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(34.0 - 8.0 * smoothstep(t))), "XYZ")
        breath = math.sin(f * 0.22)
        cc.pose_joint(speed, "lean", (5.0 + 2.0 * breath, 0.0, -6.0))
        cc.pose_joint(speed, "head", (-3.0, 0.0, -24.0 + 5.0 * math.sin(t * math.pi)))
        cc.pose_joint(speed, "shoulder_L", (-52.0, 0.0, 14.0))
        cc.pose_joint(speed, "fore_L", (-28.0, 0.0, 0.0))
        wave = math.sin(f * 0.45)
        cc.pose_joint(speed, "shoulder_R", (-68.0, 0.0, -22.0))
        cc.pose_joint(speed, "fore_R", (-64.0 + 22.0 * wave, 0.0, 10.0))
        cc.set_canonical_face(speed, "speedLaughHold" if f < 28 else "speedCrazyGrin")

        face_key.location = Vector((0.35, -2.05, 1.55))
        face_key.data.energy = 58.0

        # Camera sits cleanly at X=+0.42, Y=-2.46 aiming past the stair handrail with ZERO black bars in frame!
        hx = 0.012 * math.sin(f * 0.19)
        hz = 0.010 * math.cos(f * 0.23)
        cam_loc = (lerp(0.42, 0.34, smoothstep(t)) + hx, lerp(-2.46, -2.30, smoothstep(t)), 1.24 + hz)
        aim_camera(cam, cam_loc, (-0.12, 0.35, 1.15), lens=23.0, roll_deg=0.7 * math.sin(f * 0.15), fstop=3.5, focus_dist=1.65)

    # ==========================================================================
    # SHOT 2 (f 55..111): CASEOH EARTHQUAKE SPRINT IN BRICK KITCHEN!
    # ==========================================================================
    elif 55 <= f <= 111:
        t = (f - 55) / 56.0
        set_tree_visible(speed["world"], False)  # Keep corridor sightline 100% clean on charging CaseOh!
        set_tree_visible(caseoh["world"], True)
        white_door.rotation_euler = Euler((0.0, 0.0, math.radians(-84.0)), "XYZ")

        # CaseOh sprints straight down the center of the exposed-brick kitchen!
        cy = lerp(4.65, 1.65, t)
        phase = (f - 55) * 0.48
        bounce_z = abs(math.sin(phase)) * 0.09
        caseoh["world"].location = Vector((0.04, cy, bounce_z))
        caseoh["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        pose_sprint(caseoh, phase, lean_deg=18.0, stride=52.0, arm_swing=68.0)
        cc.set_canonical_face(caseoh, "stoicFocus" if f < 80 else "angryFrown")
        set_hair_amp(ctx["caseoh_hair"], 0.055)

        # Rhythmic earthquake stomps shake framed art on brick wall & hop cardboard boxes!
        stomp_pulse = max(0.0, math.cos(phase * 2.0)) ** 6
        if framed_art:
            framed_art.rotation_euler = Euler((0.0, math.radians(-12.0 * t + 6.0 * stomp_pulse * math.sin(f * 2.1)), 0.0), "XYZ")
        for idx_b, (b, (loc0, rot0)) in enumerate(zip(boxes, box_rest)):
            if b:
                hop = stomp_pulse * (0.055 + 0.018 * idx_b)
                b.location = Vector((loc0.x, loc0.y, loc0.z + hop))
                b.rotation_euler = Euler((math.radians(4.0 * stomp_pulse), 0.0, rot0.z), "XYZ")

        shake_z = 0.038 * stomp_pulse * math.sin(f * 3.1)
        shake_x = 0.022 * stomp_pulse * math.cos(f * 2.7)
        cam_loc = (0.14 + shake_x, lerp(-1.82, -1.48, smoothstep(t)), 0.78 + shake_z)
        cam_tgt = (0.04, cy, 1.18)
        aim_camera(cam, cam_loc, cam_tgt, lens=28.0, roll_deg=2.4 * stomp_pulse * math.sin(f * 1.9), fstop=3.5, focus_dist=(Vector(cam_tgt) - Vector(cam_loc)).length)

    # ==========================================================================
    # SHOT 3 (f 112..150): TIGHT CLOSE-UP — SPEED SIDE-EYE (VINE BOOM!) -> EVIL GRIN
    # ==========================================================================
    elif 112 <= f <= 150:
        t = (f - 112) / 38.0
        set_tree_visible(speed["world"], True)
        set_tree_visible(caseoh["world"], False)

        # Keep white door swung cleanly to the left wall (-96 deg) so ZERO door edge blocks Speed's face!
        white_door.rotation_euler = Euler((0.0, 0.0, math.radians(-98.0)), "XYZ")

        # Speed centered cleanly in hallway with red-brick doorway bokeh behind his shoulder!
        speed["world"].location = Vector((-0.10, -1.08, 0.0))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(14.0)), "XYZ")
        tremble = 0.010 * math.sin(f * 2.9) if f < 136 else 0.0

        if f < 122:
            cc.set_canonical_face(speed, "sweatPanic")
            cc.pose_joint(speed, "lean", (4.0, 0.0, 0.0))
            cc.pose_joint(speed, "head", (3.0, 0.0, 24.0))
            cc.pose_joint(speed, "shoulder_L", (-36.0, 0.0, 14.0))
            cc.pose_joint(speed, "shoulder_R", (-36.0, 0.0, -14.0))
            lens_val = 50.0
        elif f < 137:
            # VINE BOOM SNAP! Deadpan iconic speedSideEye straight into the lens!
            u_vb = clamp01((f - 122) / 5.0)
            cc.set_canonical_face(speed, "speedSideEye")
            cc.pose_joint(speed, "lean", (-2.0, 0.0, 0.0))
            cc.pose_joint(speed, "head", (0.0, 0.0, lerp(22.0, -10.0, ease_out(u_vb))))
            cc.pose_joint(speed, "shoulder_L", (-18.0, 0.0, 10.0))
            cc.pose_joint(speed, "shoulder_R", (-18.0, 0.0, -10.0))
            lens_val = lerp(52.0, 62.0, ease_out(u_vb))
            if f in (122, 123, 124):
                comp["lens"].inputs["Dispersion"].default_value = 0.016
        else:
            # Evil genius idea! Flips to maniacal speedCrazyGrin & raises mischievous hands
            u_ev = clamp01((f - 137) / 10.0)
            cc.set_canonical_face(speed, "speedCrazyGrin")
            cc.pose_joint(speed, "lean", (7.0 * u_ev, 0.0, 0.0))
            cc.pose_joint(speed, "head", (-4.0 * u_ev, 0.0, -8.0))
            cc.pose_joint(speed, "shoulder_L", (-68.0 * u_ev, 0.0, 18.0))
            cc.pose_joint(speed, "shoulder_R", (-68.0 * u_ev, 0.0, -18.0))
            cc.pose_joint(speed, "fore_L", (-52.0 * u_ev, 0.0, -18.0))
            cc.pose_joint(speed, "fore_R", (-52.0 * u_ev, 0.0, 18.0))
            lens_val = lerp(62.0, 56.0, u_ev)

        set_hair_amp(ctx["speed_hair"], 0.050)
        face_key.location = Vector((0.20, -2.15, 1.55))
        face_key.data.energy = 68.0
        cam_loc = (0.14 + tremble, -2.26, 1.33 + tremble * 0.6)
        aim_camera(cam, cam_loc, (-0.10, -1.08, 1.31), lens=lens_val, roll_deg=-2.5 if 122 <= f < 137 else 0.0, fstop=2.2, focus_dist=1.22)

    # ==========================================================================
    # SHOT 4 (f 151..204): ESCALATION — 10-TON TITANIUM VAULT DOOR SLAM & LOCK!
    # ==========================================================================
    elif 151 <= f <= 204:
        t = (f - 151) / 53.0
        set_tree_visible(white_door, False)
        set_tree_visible(vault_door, True)
        set_tree_visible(speed["world"], True)
        set_tree_visible(caseoh["world"], False)

        # Vault door drops heavy from above into the doorway (f=151..164), angled slightly at -14 deg!
        if f <= 164:
            u_drop = ease_in((f - 151) / 13.0)
            vz = lerp(2.55, 0.0, u_drop)
            shake_amp = 0.0
        else:
            vz = 0.0
            shake_amp = 0.075 * math.exp(-(f - 164) / 5.5)

        vault_door.location = Vector((-0.55, -0.06, vz))
        vault_door.rotation_euler = Euler((0.0, 0.0, math.radians(-14.0)), "XYZ")

        # Landing sparks on slam impact (f=164..174)
        if 164 <= f <= 174:
            dt_sp = (f - 164) / 10.0
            for idx_s, sp_d in enumerate(ctx["sparks"][:10]):
                ob = sp_d["obj"]
                ob.hide_render = False
                ob.hide_viewport = False
                ang = (idx_s / 10.0) * math.pi - math.pi
                ob.location = Vector((0.0 + math.cos(ang) * dt_sp * 0.95, -0.22 - abs(math.sin(ang)) * dt_sp * 0.65, 0.06 + dt_sp * 0.45 - 0.35 * dt_sp * dt_sp))
                ob.rotation_euler = Euler((0.0, 0.0, ang), "XYZ")
            if f in (164, 165):
                comp["lens"].inputs["Dispersion"].default_value = 0.022

        # Speed spins the vault wheel locked (f=165..184), then poses smugly with hands on hips (f=185..204)!
        if f < 165:
            speed["world"].location = Vector((0.56, -0.98, 0.0))
            speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(32.0)), "XYZ")
            cc.set_canonical_face(speed, "speedCrazyGrin")
            cc.pose_joint(speed, "shoulder_L", (-92.0, 0.0, 20.0))
            cc.pose_joint(speed, "shoulder_R", (-92.0, 0.0, -20.0))
        elif f < 185:
            u_spin = smoothstep((f - 165) / 19.0)
            wheel_f.rotation_euler = Euler((0.0, math.radians(540.0 * u_spin), 0.0), "XYZ")
            speed["world"].location = Vector((0.52, -0.82, 0.0))
            speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(46.0)), "XYZ")
            cc.set_canonical_face(speed, "speedCrazyGrin")
            cc.pose_joint(speed, "lean", (10.0, 0.0, 12.0))
            cc.pose_joint(speed, "head", (-6.0, 0.0, -32.0))
            cc.pose_joint(speed, "shoulder_L", (-76.0 + 18.0 * math.sin(u_spin * math.pi * 3.0), 0.0, -10.0))
            cc.pose_joint(speed, "fore_L", (-28.0, 0.0, 0.0))
            cc.pose_joint(speed, "shoulder_R", (-30.0, 0.0, -24.0))
        else:
            u_sm = smoothstep((f - 185) / 12.0)
            wheel_f.rotation_euler = Euler((0.0, math.radians(540.0), 0.0), "XYZ")
            speed["world"].location = Vector((lerp(0.52, 0.56, u_sm), lerp(-0.82, -1.16, u_sm), 0.0))
            speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(46.0, 16.0, u_sm))), "XYZ")
            cc.set_canonical_face(speed, "smug" if f < 195 else "speedCrazyGrin")
            cc.pose_joint(speed, "lean", (-5.0 * u_sm, 0.0, 0.0))
            cc.pose_joint(speed, "head", (-4.0, 0.0, -8.0))
            # Iconic cocky hands-on-hips pose (ZERO chest clipping, Portugal #7 & face 100% clear!)
            cc.pose_joint(speed, "shoulder_L", (-8.0, 0.0, 40.0))
            cc.pose_joint(speed, "shoulder_R", (-8.0, 0.0, -40.0))
            cc.pose_joint(speed, "fore_L", (-24.0, 0.0, -54.0))
            cc.pose_joint(speed, "fore_R", (-24.0, 0.0, 54.0))

        face_key.location = Vector((0.35, -2.35, 1.50))
        face_key.data.energy = 60.0

        sx = shake_amp * math.sin(f * 4.3)
        sz = shake_amp * math.cos(f * 3.7)
        cam_loc = (0.16 + sx, lerp(-2.78, -2.62, smoothstep(t)), lerp(0.66, 0.94, smoothstep(t)) + sz)
        aim_camera(cam, cam_loc, (0.08, -0.20, 1.22), lens=26.0, roll_deg=lerp(-4.0, 2.0, smoothstep(t)), fstop=2.8, focus_dist=2.35)

    # ==========================================================================
    # SHOT 5 (f 205..240): FULL-SPEED CASEOH CHARGE -> 0.18 s DEAD SILENCE MACRO!
    # ==========================================================================
    elif 205 <= f <= 240:
        set_tree_visible(white_door, False)
        set_tree_visible(vault_door, True)
        set_tree_visible(caseoh["world"], True)

        # Vault door locked dead flush across doorway (rot_z = 0 deg)
        vault_door.location = Vector((-0.55, -0.06, 0.0))
        vault_door.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

        if f <= 232:
            # S5A: Kinetic full-body low-angle tracking inside brick apartment as CaseOh rockets toward the door!
            set_tree_visible(speed["world"], False)
            t = (f - 205) / 27.0
            cy = lerp(4.35, 1.35, ease_in(t) * 0.35 + t * 0.65)
            phase = (f - 205) * 0.72
            caseoh["world"].location = Vector((0.04, cy, abs(math.sin(phase)) * 0.11))
            caseoh["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            pose_sprint(caseoh, phase, lean_deg=22.0, stride=56.0, arm_swing=72.0)
            cc.set_canonical_face(caseoh, "angryFrown")
            set_hair_amp(ctx["caseoh_hair"], 0.072)

            # Anime speed streaks zipping past CaseOh!
            for st in ctx["streaks"]:
                ob = st["obj"]
                ob.hide_render = False
                ob.hide_viewport = False
                u_s = (st["phase"] + t * 3.8) % 1.0
                ob.location = Vector((st["ox"], cy + lerp(-0.5, 2.1, u_s), st["oz"]))
                ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

            sh = 0.022 * t
            # Keep camera safely >= 1.9m ahead of CaseOh so his full charging silhouette & angry face read razor-sharp!
            cam_loc = (-0.42 + sh * math.sin(f * 4.1), 0.32, 0.76 + sh * math.cos(f * 3.5))
            aim_camera(cam, cam_loc, (0.04, cy, 1.18), lens=26.0, roll_deg=-5.0 * t, fstop=2.8, focus_dist=(Vector((0.04, cy, 1.18)) - Vector(cam_loc)).length)
        else:
            # S5B (f=233..240): 0.18 s DEAD SILENCE MACRO — CaseOh's deadpan eyes inches from 10-TON STEEL!
            set_tree_visible(speed["world"], False)
            u_fr = (f - 233) / 7.0
            cy = lerp(1.02, 0.86, u_fr)
            caseoh["world"].location = Vector((0.06, cy, 0.02))
            # Positive rot_z (+22 deg) turns CaseOh's front face cleanly toward our right-front camera so his deadpan eyes pop!
            caseoh["world"].rotation_euler = Euler((0.0, 0.0, math.radians(22.0)), "XYZ")
            cc.pose_joint(caseoh, "lean", (14.0, 0.0, 0.0))
            cc.pose_joint(caseoh, "head", (-6.0, 0.0, 12.0))
            cc.pose_joint(caseoh, "shoulder_L", (30.0, 0.0, 14.0))
            cc.pose_joint(caseoh, "shoulder_R", (-34.0, 0.0, -14.0))
            cc.pose_joint(caseoh, "fore_L", (-58.0, 0.0, 0.0))
            cc.pose_joint(caseoh, "fore_R", (-58.0, 0.0, 0.0))
            cc.set_canonical_face(caseoh, "deadpanFlat")
            face_key.location = Vector((1.05, 0.30, 1.78))
            face_key.data.energy = 78.0

            # Camera positioned IN FRONT (Y=0.20, X=+0.95) framing CaseOh's deadpan eyes (right) + 10-TON steel edge (left)!
            cam_loc = (0.98, 0.18, 1.54)
            aim_camera(cam, cam_loc, (-0.12, 0.56, 1.54), lens=32.0, roll_deg=-2.0, fstop=2.8, focus_dist=1.16)

    # ==========================================================================
    # SHOT 6 (f 241..309): CLIMAX — INSTANT KARMA 10-TON VAULT DOOR LAUNCH!
    # ==========================================================================
    elif 241 <= f <= 309:
        set_tree_visible(white_door, False)
        set_tree_visible(vault_door, True)
        set_tree_visible(speed["world"], True)
        set_tree_visible(caseoh["world"], True)

        # 3-frame hit-stop (f=241..243) + impact frame contrast pop (f=242) + Chromatic Glitch!
        if f <= 243:
            t_fly = 0.0
            comp["lens"].inputs["Dispersion"].default_value = 0.032
            comp["glare"].inputs["Strength"].default_value = 0.78
            if f == 242:
                scene.view_settings.exposure = 0.68
        else:
            t_fly = clamp01((f - 243) / 34.0)  # Launches f=244..277, slams onto metal stairs at f=277!
            comp["lens"].inputs["Dispersion"].default_value = 0.003 + 0.026 * math.exp(-(f - 243) / 7.5)

        # Golden shockwave ring expands outward from doorway on impact (f=241..258)
        if 241 <= f <= 258:
            u_sh = (f - 241) / 17.0
            sr = ctx["shock_ring"]
            sr.hide_render = False
            sr.hide_viewport = False
            sr.location = Vector((0.02, -0.18, 1.28))
            sr.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
            sc = lerp(0.32, 2.35, ease_out(u_sh))
            sr.scale = (sc, sc, max(0.08, 1.0 - u_sh))

        # 18 glowing steel sparks erupt down the hallway (f=241..274)
        if 241 <= f <= 274:
            dt = (f - 241) / 30.0
            for sp_d in ctx["sparks"]:
                ob = sp_d["obj"]
                ob.hide_render = False
                ob.hide_viewport = False
                p = Vector((0.0, -0.14, 1.32)) + sp_d["dir"] * (sp_d["spd"] * dt) + Vector((0.0, 0.0, -4.8 * dt * dt))
                ob.location = p
                ob.rotation_euler = sp_d["dir"].to_track_quat("Y", "Z").to_euler()

        # 10-TON VAULT DOOR rips off hinges & rockets backward down the hallway!
        u_d = ease_out(t_fly)
        vd_x = lerp(-0.55, -0.68, u_d)
        vd_y = lerp(-0.06, -1.48, u_d)
        vd_z = lerp(0.0, 0.12, u_d) + 0.18 * math.sin(u_d * math.pi)
        vd_rx = lerp(0.0, -18.0, u_d)
        vd_ry = lerp(0.0, 6.0, u_d)
        vd_rz = lerp(0.0, -10.0, u_d)
        vault_door.location = Vector((vd_x, vd_y, vd_z))
        vault_door.rotation_euler = Euler((math.radians(vd_rx), math.radians(vd_ry), math.radians(vd_rz)), "XYZ")
        wheel_f.rotation_euler = Euler((0.0, math.radians(540.0 + 720.0 * u_d), 0.0), "XYZ")

        # SPEED rockets cleanly IN FRONT of the flying vault door and lands in full view on the hallway/lower stairs!
        if f <= 243:
            speed["world"].location = Vector((0.12, -0.96, 0.04))
            speed["world"].rotation_euler = Euler((math.radians(10.0), 0.0, math.radians(10.0)), "XYZ")
            cc.set_canonical_face(speed, "hollowShock")
            cc.pose_joint(speed, "lean", (-10.0, 0.0, 0.0))
            cc.pose_joint(speed, "shoulder_L", (-115.0, 0.0, 36.0))
            cc.pose_joint(speed, "shoulder_R", (-115.0, 0.0, -36.0))
        else:
            sp_x = lerp(0.14, 0.34, u_d)
            sp_y = vd_y - 0.84
            sp_z = lerp(0.12, 0.16, u_d) + 0.42 * math.sin(u_d * math.pi)
            speed["world"].location = Vector((sp_x, sp_y, sp_z))
            speed["world"].rotation_euler = Euler((math.radians(lerp(12.0, 22.0, u_d)), math.radians(lerp(0.0, -10.0, u_d)), math.radians(lerp(10.0, -14.0, u_d))), "XYZ")
            cc.set_canonical_face(speed, "terror" if f < 282 else "hollowShock")
            flail = math.sin((f - 243) * 0.95) * (1.0 - 0.7 * u_d)
            cc.pose_joint(speed, "lean", (-8.0, 0.0, 10.0 * flail))
            cc.pose_joint(speed, "shoulder_L", (-112.0 + 26.0 * flail, 0.0, 56.0))
            cc.pose_joint(speed, "shoulder_R", (-112.0 - 26.0 * flail, 0.0, -56.0))
            cc.pose_joint(speed, "hip_L", (-42.0 + 20.0 * flail, 0.0, 18.0))
            cc.pose_joint(speed, "hip_R", (-42.0 - 20.0 * flail, 0.0, -18.0))
            cc.pose_joint(speed, "knee_L", (34.0, 0.0, 0.0))
            cc.pose_joint(speed, "knee_R", (34.0, 0.0, 0.0))
            set_hair_amp(ctx["speed_hair"], 0.095 if f < 280 else 0.050)

        # Cardboard boxes explode across the right hallway!
        box_vels = [Vector((0.18, -1.55, 0.85)), Vector((-0.22, -1.25, 1.15)), Vector((0.08, -1.95, 1.45))]
        for idx_b, (b, (loc0, rot0)) in enumerate(zip(boxes, box_rest)):
            if b and f > 243:
                dt_b = min(0.85, (f - 243) / 30.0)
                v = box_vels[idx_b]
                bx = clamp01((loc0.x + v.x * dt_b + 1.0) / 2.0) * 2.0 - 1.0
                by = loc0.y + v.y * dt_b
                bz = max(0.0, loc0.z + v.z * dt_b - 2.6 * dt_b * dt_b)
                b.location = Vector((min(0.98, max(-0.98, bx)), by, bz))
                b.rotation_euler = Euler((rot0.x + dt_b * 3.8, rot0.y + dt_b * 2.9, rot0.z + dt_b * 4.4), "XYZ")

        # CASEOH casually walks straight through the obliterated doorway completely unbothered!
        t_c = clamp01((f - 243) / 65.0)
        caseoh["world"].location = Vector((lerp(0.04, 0.36, smoothstep(t_c)), lerp(0.28, -0.78, t_c), 0.0))
        caseoh["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(0.0, -18.0, smoothstep(t_c)))), "XYZ")
        pose_calm_walk(caseoh, (f - 243) * 0.24)
        cc.pose_joint(caseoh, "head", (0.0, 0.0, lerp(0.0, 26.0, smoothstep(t_c))))
        cc.set_canonical_face(caseoh, "deadpanFlat" if f < 268 else "calm")

        # Camera stays cleanly on RIGHT side of hallway keeping FULL Speed + flying vault door + CaseOh readable!
        sh1 = 0.075 * math.exp(-(f - 241) / 7.0)
        sh2 = 0.055 * math.exp(-(f - 277) / 6.0) if f >= 277 else 0.0
        sh = sh1 + sh2
        cam_loc = (
            lerp(0.76, 0.72, smoothstep(t_c)) + sh * math.sin(f * 4.7),
            lerp(-3.45, -4.25, smoothstep(t_c)),
            lerp(1.08, 1.24, smoothstep(t_fly)) + sh * math.cos(f * 3.9),
        )
        cam_tgt = (lerp(0.0, 0.04, smoothstep(t_fly)), lerp(-0.85, -2.05, smoothstep(t_fly)), 0.98)
        aim_camera(cam, cam_loc, cam_tgt, lens=22.0, roll_deg=lerp(-7.0, 4.0, smoothstep(t_fly)), fstop=3.5, focus_dist=2.30)

    # ==========================================================================
    # SHOT 7 (f 310..378 — HELD 2.30 s FINAL REACTION CLOSE-UP!)
    # Speed slumped cleanly IN FRONT of bent 10-ton vault door on stairs; wheel spins beside cheek & drops!
    # ==========================================================================
    else:
        t = (f - 310) / 68.0
        set_tree_visible(white_door, False)
        set_tree_visible(vault_door, True)
        set_tree_visible(wheel_f, False)
        set_tree_visible(wheel_b, False)
        set_tree_visible(wheel_s7, True)
        set_tree_visible(speed["world"], True)
        set_tree_visible(caseoh["world"], False)

        # Bent 10-ton vault door rests CLEANLY BEHIND Speed on the stairs (X=+0.26..-0.86, top leaning BACKWARD -Y!)
        # With XYZ Euler order: rot_x=-22 tilts +Z toward +Y local -> rot_z=172 flips +Y local to -Y world (away from cam!)
        vault_door.location = Vector((0.26, -2.76, 0.36))
        vault_door.rotation_euler = Euler((math.radians(-22.0), math.radians(6.0), math.radians(172.0)), "XYZ")

        # Speed slumped comfortably IN FRONT (+Y side = -2.20) facing +Y toward camera at Y=-0.92!
        speed["world"].location = Vector((-0.34, -2.22, 0.44))
        speed["world"].rotation_euler = Euler((math.radians(-12.0), math.radians(4.0), math.radians(174.0)), "XYZ")
        breath = math.sin(f * 0.16)
        cc.pose_joint(speed, "lean", (-8.0 + 1.5 * breath, 0.0, 0.0))
        cc.pose_joint(speed, "shoulder_L", (-14.0, 0.0, 54.0))
        cc.pose_joint(speed, "shoulder_R", (-14.0, 0.0, -54.0))
        cc.pose_joint(speed, "fore_L", (-24.0, 0.0, 0.0))
        cc.pose_joint(speed, "fore_R", (-24.0, 0.0, 0.0))
        cc.pose_joint(speed, "hip_L", (-48.0, 0.0, 14.0))
        cc.pose_joint(speed, "hip_R", (-42.0, 0.0, -14.0))

        # Detached crooked vault wheel spins slowly to the right of Speed's cheek (f=310..346), then pops off & drops!
        if f <= 346:
            u_w = (f - 310) / 36.0
            wheel_s7.location = Vector((-0.02, -2.02, 1.48))
            wheel_s7.rotation_euler = Euler((math.radians(8.0), math.radians(240.0 * ease_out(u_w)), math.radians(168.0)), "XYZ")
        else:
            dt_w = (f - 346) / 14.0
            wheel_s7.location = Vector((-0.02 + 0.14 * dt_w, -2.02 + 0.16 * dt_w, 1.48 - 2.6 * dt_w * dt_w))
            wheel_s7.rotation_euler = Euler((math.radians(8.0 + 120.0 * dt_w), math.radians(240.0 + 180.0 * dt_w), math.radians(168.0)), "XYZ")

        # 3-beat comedic expression arc!
        if f < 328:
            cc.set_canonical_face(speed, "hollowShock")
            cc.pose_joint(speed, "head", (3.0, 0.0, 6.0))
        elif f < 353:
            cc.set_canonical_face(speed, "doneStare")
            look_down = clamp01((f - 346) / 6.0)
            cc.pose_joint(speed, "head", (3.0 + 10.0 * look_down, 0.0, 14.0))
        else:
            # Final legendary deadpan speedSideEye straight into the camera!
            u_se = clamp01((f - 353) / 5.0)
            cc.set_canonical_face(speed, "speedSideEye")
            cc.pose_joint(speed, "head", (lerp(11.0, 1.0, u_se), 0.0, lerp(14.0, -4.0, u_se)))
            if f in (353, 354):
                comp["lens"].inputs["Dispersion"].default_value = 0.015

        set_hair_amp(ctx["speed_hair"], 0.032)
        face_key.location = Vector((0.20, -1.10, 1.98))
        face_key.data.energy = 76.0

        # Tight unobstructed held close-up — Speed's full head + dreads + '10 TONS' door behind!
        cam_loc = (lerp(-0.18, -0.26, smoothstep(t)), -0.96, 1.74)
        cam_tgt = (-0.32, -2.20, 1.66)
        aim_camera(cam, cam_loc, cam_tgt, lens=52.0, roll_deg=-2.0, fstop=2.4, focus_dist=(Vector(cam_tgt) - Vector(cam_loc)).length)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    args = ap.parse_args(argv)

    ctx = build_master_scene()
    scene = bpy.context.scene

    if args.mode == "board":
        BOARD_DIR.mkdir(parents=True, exist_ok=True)
        scene.render.resolution_x = 540
        scene.render.resolution_y = 960
        scene.cycles.samples = 20
        scene.cycles.adaptive_threshold = 0.04
        scene.render.use_motion_blur = False
        frames_list = [int(x.strip()) for x in args.frames.split(",") if x.strip()] if args.frames else BOARD_FRAMES
        print(f"[Board] Rendering {len(frames_list)} Look Board frames (540x960, 20 spp OPTIX)...")
        for f in frames_list:
            apply_frame(ctx, f)
            out_p = BOARD_DIR / f"b_{f:04d}.png"
            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            print(f"[Board] Done f={f:04d} -> {out_p.name}")
    else:
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)
        scene.render.resolution_x = 1080
        scene.render.resolution_y = 1920
        scene.cycles.samples = 20
        scene.cycles.adaptive_threshold = 0.048
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.render.motion_blur_shutter = 0.45
        frames_list = [int(x.strip()) for x in args.frames.split(",") if x.strip()] if args.frames else list(range(args.start, args.end + 1))
        print(f"[Render] Rendering {len(frames_list)} frames (1080x1920, 20 spp OPTIX, selective Motion Blur)...")
        for f in frames_list:
            out_p = FRAMES_DIR / f"f_{f:04d}.png"
            if not args.frames and out_p.exists() and out_p.stat().st_size > 150_000:
                continue
            # Enable Motion Blur only on high-speed impact/launch shots (S4 drop, S5A charge, S6 blast) -> ~45% faster!
            scene.render.use_motion_blur = (151 <= f <= 170) or (205 <= f <= 232) or (241 <= f <= 295)
            apply_frame(ctx, f)
            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            if f % 15 == 0 or f == frames_list[-1]:
                print(f"[Render] Done f={f:04d} ({out_p.name})")


if __name__ == "__main__":
    main()
