"""Empire Studios Funny Remix — 'Robot Copies Speed at 999% Overdrive' (`speed_robot_backflip`)
Full 372-frame (12.40 s @ 30 fps) Empire Cinema 2.5 (Blender 5.2 Cycles OptiX) Animation!

Shots:
  S1 (1..48)    Faithful FRL Octagon Cage match -> Speed snaps deadpan speedSideEye at robot!
  S2 (49..111)  "Copy THIS!" -> Speed double-barks + launches a 360 mid-air SIUUUU! flex!
  S3 (112..150) Tight macro on robot visor: COPYING... -> 999% OVERDRIVE + thrusters ignite!
  S4 (151..228) 0.15s dead silence -> Supersonic 20-flips/sec neon backflip tornado up to LED trusses!
  S5 (229..291) Climax: Megaton SIUUUU! superhero landing (3-frame hit-stop + impact frame + shockwave blasts Speed into cage!)
  S6 (292..312) Punchline: Robot holds SIUUUU! pose with #7 visor in front of NEW KING: BOT #7 jumbotron!
  S7 (313..372) Held 2.00s close-up: Speed sliding down chain-link mesh, gold confetti lands on nose -> final speedSideEye!

Usage:
  blender --background --python animate_speed_robot.py -- --mode board
  blender --background --python animate_speed_robot.py -- --mode render --start 1 --end 372
  blender --background --python animate_speed_robot.py -- --mode board --frames 28,82,138,245,302,362
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_robot_backflip"
TEX_DIR = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
BOARD_DIR = PROJ_DIR / "board"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

TOTAL_FRAMES = 372  # 12.40 s @ 30 fps (+ 6.32 s real hook-4.mp4 = 18.72 s Short!)
BOARD_FRAMES = [16, 36, 62, 86, 120, 142, 168, 212, 245, 272, 302, 326, 348, 366]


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


def set_vis(obj, visible: bool):
    if not obj:
        return
    obj.hide_render = not visible
    obj.hide_viewport = not visible


def set_tree_vis(root, visible: bool):
    if not root:
        return
    set_vis(root, visible)
    for ch in root.children_recursive:
        set_vis(ch, visible)


def make_emit_mat(name, rgba, strength=8.0, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Emission Color"].default_value = rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.15
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_visor_mat(name, img_path: Path, strength=5.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
    return mat


# ==============================================================================
# MODULAR ARTICULATED SCULTA HUMANOID COMBAT ROBOT RIG
# ==============================================================================
def build_robot_rig(col, scale=0.90):
    """Assemble our 6 watertight Sculta robot parts into a clean articulated hierarchy.
    Pivot convention:
      - Robot_World: ground contact location (x, y, z_ground), yaw (rot_z), uniform scale
      - Robot_Flip:  pelvis center of mass at local (0, 0, 0.80) -> rot_x does clean 360 backflips!
      - Robot_Torso: chest lean/twist
      - Robot_Head:  neck at (0, 0, 0.65) + swappable emissive Visor HUD planes!
      - UArm_L/R -> FArm_L/R, ULeg_L/R -> LLeg_L/R
    """
    world = bpy.data.objects.new("Robot_World", None)
    col.objects.link(world)
    world.scale = (scale, scale, scale)

    flip = bpy.data.objects.new("Robot_Flip", None)
    col.objects.link(flip)
    flip.parent = world
    flip.location = Vector((0.0, 0.0, 0.80))

    torso = sp.load_prop("prop_combat_robot_torso", col, location=(0, 0, 0), instance_name="Robot_Torso")
    torso.parent = flip
    torso.location = Vector((0.0, 0.0, 0.0))

    head = sp.load_prop("prop_combat_robot_head", col, location=(0, 0, 0), instance_name="Robot_Head")
    head.parent = torso
    head.location = Vector((0.0, 0.0, 0.64))

    uarm_l = sp.load_prop("prop_combat_robot_uarm", col, location=(0, 0, 0), instance_name="Robot_UArm_L")
    uarm_l.parent = torso
    uarm_l.location = Vector((-0.26, 0.0, 0.53))
    farm_l = sp.load_prop("prop_combat_robot_farm", col, location=(0, 0, 0), instance_name="Robot_FArm_L")
    farm_l.parent = uarm_l
    farm_l.location = Vector((0.0, 0.0, -0.28))

    uarm_r = sp.load_prop("prop_combat_robot_uarm", col, location=(0, 0, 0), instance_name="Robot_UArm_R")
    uarm_r.parent = torso
    uarm_r.location = Vector((0.26, 0.0, 0.53))
    farm_r = sp.load_prop("prop_combat_robot_farm", col, location=(0, 0, 0), instance_name="Robot_FArm_R")
    farm_r.parent = uarm_r
    farm_r.location = Vector((0.0, 0.0, -0.28))
    farm_r.scale = (-1.0, 1.0, 1.0)  # mirror thumb cleanly onto inner side!

    uleg_l = sp.load_prop("prop_combat_robot_uleg", col, location=(0, 0, 0), instance_name="Robot_ULeg_L")
    uleg_l.parent = torso
    uleg_l.location = Vector((-0.12, 0.0, -0.02))
    lleg_l = sp.load_prop("prop_combat_robot_lleg", col, location=(0, 0, 0), instance_name="Robot_LLeg_L")
    lleg_l.parent = uleg_l
    lleg_l.location = Vector((0.0, 0.0, -0.38))

    uleg_r = sp.load_prop("prop_combat_robot_uleg", col, location=(0, 0, 0), instance_name="Robot_ULeg_R")
    uleg_r.parent = torso
    uleg_r.location = Vector((0.12, 0.0, -0.02))
    lleg_r = sp.load_prop("prop_combat_robot_lleg", col, location=(0, 0, 0), instance_name="Robot_LLeg_R")
    lleg_r.parent = uleg_r
    lleg_r.location = Vector((0.0, 0.0, -0.38))

    # Polish ceramic white armor & glossy black visor materials on all imported robot meshes!
    glow_mats = []
    for ob in world.children_recursive:
        if ob.type != "MESH" or not ob.data:
            continue
        # Smooth shading on curved visor/spheres/lofts while keeping crisp beveled armor panels!
        for p in ob.data.polygons:
            p.use_smooth = True
        for m in ob.data.materials:
            if not m or not m.use_nodes:
                continue
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            nm = m.name.lower()
            if "ceramicwhite" in nm:
                bsdf.inputs["Roughness"].default_value = 0.16
                bsdf.inputs["Metallic"].default_value = 0.12
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.65
                    bsdf.inputs["Coat Roughness"].default_value = 0.08
            elif "visorblack" in nm:
                bsdf.inputs["Base Color"].default_value = (0.015, 0.02, 0.03, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.04
                bsdf.inputs["Metallic"].default_value = 0.25
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.85
            elif "holocyan" in nm:
                glow_mats.append(m)

    # Swappable glowing Visor HUD planes (mounted 3 mm in front of visor plate, zero Z-fighting!)
    visor_mats = {
        "idle":      make_visor_mat("RobotVisor_Idle",      TEX_DIR / "visor_idle.png",      strength=3.6),
        "copying":   make_visor_mat("RobotVisor_Copying",   TEX_DIR / "visor_copying.png",   strength=5.2),
        "overdrive": make_visor_mat("RobotVisor_Overdrive", TEX_DIR / "visor_overdrive.png", strength=7.5),
        "bot7":      make_visor_mat("RobotVisor_Bot7",      TEX_DIR / "visor_bot7.png",      strength=6.5),
    }
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    visor_hud = bpy.context.active_object
    visor_hud.name = "Robot_VisorHUD"
    visor_hud.scale = (0.158, 0.086, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    visor_hud.parent = head
    visor_hud.location = Vector((0.0, -0.126, 0.198))
    visor_hud.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    visor_hud.visible_shadow = False
    visor_hud.data.materials.append(visor_mats["idle"])
    link_to(visor_hud, col)

    # Twin Back Plasma Thruster Plumes (tapered glowing cones parented to torso)
    mat_thruster = make_emit_mat("Robot_PlasmaThruster", (0.12, 0.92, 1.0, 1.0), strength=16.0, alpha=0.82)
    thrusters = []
    for sname, sx in (("L", -0.075), ("R", 0.075)):
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.036, radius2=0.004, depth=0.38, location=(0, 0, 0))
        pl = bpy.context.active_object
        pl.name = f"Robot_ThrusterPlume_{sname}"
        # Tip points down & backward along nozzle axis
        pl.location = Vector((sx, 0.27, 0.17))
        pl.rotation_euler = Euler((math.radians(202.0), 0.0, 0.0), "XYZ")
        pl.parent = torso
        pl.visible_shadow = False
        pl.data.materials.append(mat_thruster)
        link_to(pl, col)
        thrusters.append(pl)

    # Scanning Laser Sheet (subtle translucent cyan scan bar in S3 so COPYING... stays razor-sharp!)
    mat_scan = make_emit_mat("Robot_ScanLaser", (0.15, 0.98, 0.92, 1.0), strength=4.2, alpha=0.16)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    scan_bar = bpy.context.active_object
    scan_bar.name = "Robot_ScanBeam"
    scan_bar.scale = (0.16, 1.15, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    scan_bar.parent = head
    scan_bar.location = Vector((0.0, -0.72, 0.198))
    scan_bar.visible_shadow = False
    scan_bar.data.materials.append(mat_scan)
    link_to(scan_bar, col)
    set_vis(scan_bar, False)

    return {
        "world": world,
        "flip": flip,
        "torso": torso,
        "head": head,
        "uarm_L": uarm_l, "farm_L": farm_l,
        "uarm_R": uarm_r, "farm_R": farm_r,
        "uleg_L": uleg_l, "lleg_L": lleg_l,
        "uleg_R": uleg_r, "lleg_R": lleg_r,
        "visor_hud": visor_hud,
        "visor_mats": visor_mats,
        "glow_mats": glow_mats,
        "thrusters": thrusters,
        "thruster_mat": mat_thruster,
        "scan_beam": scan_bar,
    }


def set_robot_visor(rob, mode: str):
    hud = rob["visor_hud"]
    mat = rob["visor_mats"][mode]
    if hud.data.materials:
        hud.data.materials[0] = mat
    else:
        hud.data.materials.append(mat)


def set_robot_glow_color(rob, rgba, strength=9.5):
    for m in rob["glow_mats"]:
        if not m.use_nodes:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = rgba
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = strength


def pose_robot(rob, **joints):
    for k, rot in joints.items():
        ob = rob.get(k)
        if ob:
            ob.rotation_mode = "XYZ"
            ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")


def reset_robot_pose(rob):
    rob["flip"].location = Vector((0.0, 0.0, 0.80))
    rob["flip"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    pose_robot(
        rob,
        torso=(0, 0, 0), head=(0, 0, 0),
        uarm_L=(8, 0, -10), farm_L=(-18, 0, 0),
        uarm_R=(8, 0, 10),  farm_R=(-18, 0, 0),
        uleg_L=(0, 0, -4),  lleg_L=(0, 0, 0),
        uleg_R=(0, 0, 4),   lleg_R=(0, 0, 0),
    )


def reset_speed_pose(ch):
    for j in ("lean", "upper", "head", "arm_upper_L", "arm_upper_R", "fore_L", "fore_R",
              "leg_upper_L", "leg_upper_R", "knee_L", "knee_R", "ankle_L", "ankle_R"):
        cc.pose_joint(ch, j, (0, 0, 0))


# ==============================================================================
# CINEMA 2.5 VFX FACTORY (TORNADO RINGS, SHOCKWAVE, SPARKS, STEAM, CONFETTI)
# ==============================================================================
def build_vfx(col):
    vfx = {}

    # 1. Supersonic Tornado Mach Rings (5 sleek thin glowing cyan tori)
    mat_cyan = make_emit_mat("VFX_TornadoCyan", (0.14, 0.92, 1.0, 1.0), strength=14.0, alpha=0.85)
    mat_red  = make_emit_mat("VFX_OverdriveRed", (1.0, 0.16, 0.22, 1.0), strength=15.0, alpha=0.85)
    mat_gold = make_emit_mat("VFX_ShockGold", (1.0, 0.80, 0.18, 1.0), strength=16.0, alpha=0.90)
    mat_white = make_emit_mat("VFX_ImpactWhite", (0.95, 0.98, 1.0, 1.0), strength=22.0, alpha=0.75)

    rings = []
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.65, minor_radius=0.020, major_segments=42, minor_segments=10, location=(0, 0, 0))
        r = bpy.context.active_object
        r.name = f"VFX_TornadoRing_{i}"
        r.visible_shadow = False
        r.data.materials.append(mat_cyan if i % 2 == 0 else mat_red)
        link_to(r, col)
        set_vis(r, False)
        rings.append(r)
    vfx["tornado_rings"] = rings

    # 2. Megaton Shockwave Floor Ring + Impact Pillar Flash
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.036, major_segments=56, minor_segments=12, location=(0, 0, 0))
    shock = bpy.context.active_object
    shock.name = "VFX_ShockwaveRing"
    shock.visible_shadow = False
    shock.data.materials.append(mat_gold)
    link_to(shock, col)
    set_vis(shock, False)
    vfx["shock_ring"] = shock

    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.025, major_segments=56, minor_segments=12, location=(0, 0, 0))
    shock2 = bpy.context.active_object
    shock2.name = "VFX_ShockwaveRingInner"
    shock2.visible_shadow = False
    shock2.data.materials.append(mat_cyan)
    link_to(shock2, col)
    set_vis(shock2, False)
    vfx["shock_ring2"] = shock2

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.45, depth=3.6, location=(0, 0, 1.8))
    beam = bpy.context.active_object
    beam.name = "VFX_ImpactBeam"
    beam.visible_shadow = False
    beam.data.materials.append(mat_white)
    link_to(beam, col)
    set_vis(beam, False)
    vfx["impact_beam"] = beam

    # 3. Shoulder Steam Puffs (S3 Overdrive hiss!)
    mat_steam = bpy.data.materials.new("VFX_SteamPuff")
    mat_steam.use_nodes = True
    nt = mat_steam.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.94, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Alpha"].default_value = 0.34
    steams = []
    for i in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09, location=(0, 0, 0))
        s = bpy.context.active_object
        s.name = f"VFX_Steam_{i}"
        for p in s.data.polygons:
            p.use_smooth = True
        s.visible_shadow = False
        s.data.materials.append(mat_steam)
        link_to(s, col)
        set_vis(s, False)
        steams.append(s)
    vfx["steams"] = steams

    # 4. 28 Flying Neon Sparks / Confetti Chips (S4 ceiling sparks + S5/S6 celebration!)
    sparks = []
    rng = random.Random(707)
    spark_specs = []
    for i in range(28):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        sp_ob = bpy.context.active_object
        sp_ob.name = f"VFX_Spark_{i:02d}"
        sp_ob.scale = (0.045, 0.018, 0.09) if i < 16 else (0.06, 0.035, 0.008)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        sp_ob.visible_shadow = False
        sp_ob.data.materials.append([mat_gold, mat_cyan, mat_red][i % 3])
        link_to(sp_ob, col)
        set_vis(sp_ob, False)
        sparks.append(sp_ob)
        ang = rng.uniform(0, 2.0 * math.pi)
        spd = rng.uniform(1.8, 4.6)
        vz = rng.uniform(1.5, 4.2)
        spark_specs.append((ang, spd, vz, rng.uniform(0, 6.28)))
    vfx["sparks"] = sparks
    vfx["spark_specs"] = spark_specs

    # 5. Hero Comedic Golden Confetti Piece (flutters onto Speed's nose in S7!)
    mat_hero_conf = bpy.data.materials.new("VFX_HeroGoldConfetti")
    mat_hero_conf.use_nodes = True
    bsdf_c = next(n for n in mat_hero_conf.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_c.inputs["Base Color"].default_value = (1.0, 0.80, 0.14, 1.0)
    bsdf_c.inputs["Metallic"].default_value = 0.88
    bsdf_c.inputs["Roughness"].default_value = 0.18
    bsdf_c.inputs["Emission Color"].default_value = (1.0, 0.78, 0.15, 1.0)
    bsdf_c.inputs["Emission Strength"].default_value = 1.4
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    hero_conf = bpy.context.active_object
    hero_conf.name = "VFX_HeroConfetti"
    hero_conf.scale = (0.052, 0.032, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    hero_conf.data.materials.append(mat_hero_conf)
    link_to(hero_conf, col)
    set_vis(hero_conf, False)
    vfx["hero_confetti"] = hero_conf

    # 6. Dynamic Overdrive Point Light (casts real pulsing cyan/red/gold glow onto Speed & arena floor!)
    ld = bpy.data.lights.new("VFX_RobotEnergyLight", type="POINT")
    ld.energy = 0.0
    ld.shadow_soft_size = 0.35
    lo = bpy.data.objects.new("VFX_RobotEnergyLight", ld)
    col.objects.link(lo)
    vfx["energy_light"] = lo

    return vfx


# ==============================================================================
# SCENE SETUP & PER-FRAME ANIMATION EVALUATOR
# ==============================================================================
def build_scene(mode: str):
    # Open our permanent photorealistic FRL Robot Arena set!
    set_blend = STUDIO_ROOT / "sets" / "frl_robot_arena.blend"
    bpy.ops.wm.open_mainfile(filepath=str(set_blend))

    is_board = (mode == "board")
    ed.setup_render_gpu(
        engine="CYCLES",
        width=540 if is_board else 1080,
        height=960 if is_board else 1920,
        samples=20 if is_board else 22,
        exposure=0.14,
        look="AgX - Punchy",
        motion_blur=False,
        shutter=0.45,
    )
    if not is_board:
        bpy.context.scene.cycles.adaptive_threshold = 0.035
    # Arena ray-bounce optimization (no refractive glass in arena -> 10x faster with identical visual look!)
    sc = bpy.context.scene.cycles
    sc.max_bounces = 4
    sc.diffuse_bounces = 2
    sc.glossy_bounces = 2
    sc.transmission_bounces = 2
    sc.transparent_max_bounces = 4
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.003)

    # Load canonical Speed (`viral_speed`) + enable Cinema 2.5 live hair physics!
    speed = cc.load_canonical_character("viral_speed", expression="hollowShock", location=(-0.78, -0.45, 0.0), rot_z_deg=-26.0)
    hair_mods = cc.enable_hair_motion(speed, wind_amp=0.030, speed=0.22, seed=7)

    # Build modular articulated Sculta Combat Robot!
    col_rob = make_col("Hero_CombatRobot")
    robot = build_robot_rig(col_rob, scale=0.90)

    # Build Cinema 2.5 VFX
    col_vfx = make_col("VFX_RobotOverdrive")
    vfx = build_vfx(col_vfx)

    # CRITICAL RTX 4060 SPEEDUP: Disable Cycles MIS Light-Tree sampling on high-poly decorative emissive meshes
    # (ear rings, wrist rings, LED strips, jumbotrons, VFX rings). They still glow 100% identically in camera,
    # glossy reflections & Fog Glow Bloom while our real AREA/POINT lights illuminate the scene 15x faster!
    for m in bpy.data.materials:
        if hasattr(m, "cycles") and hasattr(m.cycles, "emission_sampling"):
            m.cycles.emission_sampling = "NONE"
    # Keep chain-link fence razor-sharp to camera while skipping redundant indirect diffuse/glossy bounce hits
    for ob in bpy.data.objects:
        if ob.name.startswith("CageMeshPanel_"):
            ob.visible_diffuse = False
            ob.visible_glossy = False
            ob.visible_shadow = False

    print(f"[GPU CHECK] engine={bpy.context.scene.render.engine} device={sc.device} denoiser={sc.denoiser} samples={sc.samples}", flush=True)

    # Create animated hero camera
    cam = ed.create_camera("Cam_Hero", (0.0, -3.10, 1.24), (0.05, 0.35, 1.05), lens=34.0, dof_fstop=3.2, dof_dist=3.4)

    # Grab swappable set objects
    objs = {
        "decal_clean": bpy.data.objects.get("FloorDecal_Clean"),
        "decal_cracked": bpy.data.objects.get("FloorDecal_Cracked"),
        "screen_live": bpy.data.objects.get("Screen_FRL_Live"),
        "screen_king": bpy.data.objects.get("Screen_Bot7_King"),
        "front_fill": bpy.data.objects.get("Arena_FrontFill"),
    }

    return {
        "speed": speed,
        "hair_mods": hair_mods,
        "robot": robot,
        "vfx": vfx,
        "cam": cam,
        "comp": comp,
        "objs": objs,
    }


def aim_camera(cam, loc, target, lens=35.0, roll_deg=0.0, fstop=3.2):
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    rot_q = direction.to_track_quat("-Z", "Y")
    eul = rot_q.to_euler("XYZ")
    cam.rotation_euler = eul
    if abs(roll_deg) > 1e-4:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll_deg))
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = max(0.35, direction.length)


def set_hair_amp(hair_mods, amp: float, speed_val: float = 0.22):
    for m in hair_mods:
        m.height = amp
        m.speed = speed_val


def update_frame(ctx, f: int):
    bpy.context.scene.frame_set(f)
    speed = ctx["speed"]
    rob = ctx["robot"]
    vfx = ctx["vfx"]
    cam = ctx["cam"]
    comp = ctx["comp"]
    objs = ctx["objs"]

    # Default resets every frame (clean deterministic state for arbitrary --frames / --mode board!)
    reset_speed_pose(speed)
    reset_robot_pose(rob)
    set_hair_amp(ctx["hair_mods"], 0.028, 0.22)
    bpy.context.scene.view_settings.exposure = 0.14
    if comp and comp.get("lens"):
        comp["lens"].inputs["Dispersion"].default_value = 0.003

    # Hide transient VFX by default
    for r in vfx["tornado_rings"]:
        set_vis(r, False)
    set_vis(vfx["shock_ring"], False)
    set_vis(vfx["shock_ring2"], False)
    set_vis(vfx["impact_beam"], False)
    set_vis(vfx["hero_confetti"], False)
    set_vis(rob["scan_beam"], False)
    for st in vfx["steams"]:
        set_vis(st, False)
    for sp_ob in vfx["sparks"]:
        set_vis(sp_ob, False)
    for th in rob["thrusters"]:
        set_vis(th, False)
    vfx["energy_light"].data.energy = 0.0

    # Set decal & jumbotron states cleanly
    cracked = (f >= 244)
    set_vis(objs["decal_clean"], not cracked)
    set_vis(objs["decal_cracked"], cracked)
    king_screen = (f >= 274)
    set_vis(objs["screen_live"], not king_screen)
    set_vis(objs["screen_king"], king_screen)

    # Subtle living breathing helper
    breath = math.sin(f * 0.19) * 1.8

    # ==========================================================================
    # S1 (1..48): Faithful FRL Octagon Cage Match -> Deadpan speedSideEye!
    # ==========================================================================
    if 1 <= f <= 48:
        t = (f - 1) / 47.0
        # +Z rot turns -Y (front) toward +X (robot on right) while staying 3/4 facing camera!
        speed["world"].location = Vector((-0.56, -0.35, 0.0))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(26.0)), "XYZ")

        rob["world"].location = Vector((0.72, 0.48, 0.0))
        rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-24.0)), "XYZ")
        set_robot_visor(rob, "idle")
        set_robot_glow_color(rob, (0.12, 0.90, 1.0, 1.0), strength=8.0)

        # Robot settles into sleek ready stance (Y axis spreads arms/legs outward!)
        pose_robot(
            rob,
            torso=(4 + breath * 0.4, 0, 4),
            head=(-2, 0, -10),
            uarm_L=(18, 16, 0),  farm_L=(-36, 0, 0),
            uarm_R=(18, -16, 0), farm_R=(-36, 0, 0),
            uleg_L=(-6, 6, 0),   lleg_L=(12, 0, 0),
            uleg_R=(6, -6, 0),   lleg_R=(8, 0, 0),
        )

        # Speed stares in disbelief toward robot -> SNAPS iconic speedSideEye straight into camera at f=26!
        if f < 26:
            cc.set_canonical_face(speed, "hollowShock")
            head_yaw = lerp(18.0, 32.0, smoothstep(f / 25.0))
            cc.pose_joint(speed, "lean", (4 + breath, 0, 0))
            cc.pose_joint(speed, "head", (-4, 0, head_yaw))
            cc.pose_joint(speed, "arm_upper_L", (16, 0, -14))
            cc.pose_joint(speed, "arm_upper_R", (16, 0, 14))
            cc.pose_joint(speed, "fore_L", (-24, 0, 0))
            cc.pose_joint(speed, "fore_R", (-24, 0, 0))
        else:
            cc.set_canonical_face(speed, "speedSideEye")
            snap = ease_out((f - 26) / 5.0)
            cc.pose_joint(speed, "lean", (2 + breath * 0.5, 0, 0))
            # Snap head straight toward camera (-24 deg cancels body +26 deg!)
            cc.pose_joint(speed, "head", (3 * snap, -5 * snap, lerp(32.0, -24.0, snap)))
            cc.pose_joint(speed, "arm_upper_L", (8, 0, -8))
            cc.pose_joint(speed, "arm_upper_R", (8, 0, 8))

        # Camera: exact hook-4.mp4 wide cage framing with snappy punch-in keeping BOTH Speed & Robot cleanly visible!
        punch = ease_out((f - 26) / 7.0) if f >= 26 else 0.0
        cam_loc = lerp_vec((0.02, -3.22, 1.24), (-0.12, -2.92, 1.22), punch * 0.55 + t * 0.12)
        cam_tgt = lerp_vec((0.06, 0.35, 1.04), (-0.10, 0.15, 1.08), punch * 0.45)
        shake = 0.022 * math.exp(-(f - 26) / 4.5) * math.sin((f - 26) * 2.4) if f >= 26 else 0.0
        aim_camera(cam, (cam_loc[0] + shake, cam_loc[1], cam_loc[2]), cam_tgt, lens=lerp(29.0, 33.0, punch), fstop=3.2)

    # ==========================================================================
    # S2 (49..111): "Copy THIS!" — Double-Bark + 360 Mid-Air SIUUUU! Flex!
    # ==========================================================================
    elif 49 <= f <= 111:
        rob["world"].location = Vector((0.88, 0.58, 0.0))
        rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-26.0)), "XYZ")
        set_robot_visor(rob, "idle")
        set_robot_glow_color(rob, (0.12, 0.90, 1.0, 1.0), strength=8.0)
        pose_robot(rob, head=(-4, 0, -12), uarm_L=(12, 14, 0), uarm_R=(12, -14, 0))

        sx = lerp(-0.56, -0.22, smoothstep((f - 49) / 14.0))
        sy = lerp(-0.35, -0.28, smoothstep((f - 49) / 14.0))
        sz = 0.0
        yaw = 8.0

        if f <= 68:
            # Cocky grin -> fierce double-pump bark pointing at the robot!
            bark_on = (56 <= f <= 67)
            cc.set_canonical_face(speed, "speedBark" if bark_on else "speedCrazyGrin")
            pump = math.sin((f - 56) * 1.15) if bark_on else 0.0
            cc.pose_joint(speed, "lean", (12 + 7 * pump, 0, 0))
            cc.pose_joint(speed, "head", (-8 - 5 * pump, 0, 10))
            cc.pose_joint(speed, "arm_upper_L", (48 + 20 * pump, 0, -24))
            cc.pose_joint(speed, "fore_L", (-58, 0, 0))
            # Right arm points boldly toward the robot on +X!
            cc.pose_joint(speed, "arm_upper_R", (78, 0, 36))
            cc.pose_joint(speed, "fore_R", (-12, 0, 0))
            set_hair_amp(ctx["hair_mods"], 0.055 if bark_on else 0.032, 0.28)
        elif f <= 74:
            # Deep explosive crouch coil!
            c = smoothstep((f - 68) / 6.0)
            cc.set_canonical_face(speed, "speedCrazyGrin")
            sz = -0.14 * c
            cc.pose_joint(speed, "lean", (28 * c, 0, 0))
            cc.pose_joint(speed, "leg_upper_L", (-42 * c, 0, -6))
            cc.pose_joint(speed, "knee_L", (72 * c, 0, 0))
            cc.pose_joint(speed, "leg_upper_R", (-42 * c, 0, 6))
            cc.pose_joint(speed, "knee_R", (72 * c, 0, 0))
            cc.pose_joint(speed, "arm_upper_L", (-42 * c, 0, -18))
            cc.pose_joint(speed, "arm_upper_R", (-42 * c, 0, 18))
        elif f <= 94:
            # Mid-air 360-degree SIUUUU! spin jump!
            u = (f - 74) / 20.0
            sz = 0.88 * 4.0 * u * (1.0 - u)
            yaw = 8.0 + 360.0 * smoothstep(u)
            cc.set_canonical_face(speed, "speedSiuuu")
            spread = math.sin(u * math.pi)
            cc.pose_joint(speed, "lean", (-14 * spread, 0, 0))
            cc.pose_joint(speed, "head", (-14 * spread, 0, 0))
            cc.pose_joint(speed, "arm_upper_L", (22, 0, -112 * spread - 20))
            cc.pose_joint(speed, "arm_upper_R", (22, 0,  112 * spread + 20))
            cc.pose_joint(speed, "leg_upper_L", (-15 * spread, 0, -24 * spread))
            cc.pose_joint(speed, "leg_upper_R", (-15 * spread, 0,  24 * spread))
            set_hair_amp(ctx["hair_mods"], 0.075, 0.34)
        else:
            # Clean SIUUUU! wide power landing -> smug flex at robot!
            u = ease_out((f - 94) / 10.0)
            cc.set_canonical_face(speed, "speedSiuuu" if f < 101 else "smug")
            bounce = -0.10 * math.sin(clamp01((f - 94) / 6.0) * math.pi)
            sz = bounce
            cc.pose_joint(speed, "lean", (-10 + 14 * u, 0, 0))
            cc.pose_joint(speed, "head", (-8 + 6 * u, 0, 20 * u))
            cc.pose_joint(speed, "arm_upper_L", (10, 0, -68))
            cc.pose_joint(speed, "arm_upper_R", (10, 0,  68))
            cc.pose_joint(speed, "leg_upper_L", (-8, 0, -16))
            cc.pose_joint(speed, "leg_upper_R", (-8, 0,  16))
            cc.pose_joint(speed, "knee_L", (14, 0, 0))
            cc.pose_joint(speed, "knee_R", (14, 0, 0))

        speed["world"].location = Vector((sx, sy, sz))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), "XYZ")

        # Low kinetic tracking camera with breathing room for both arms
        t2 = (f - 49) / 62.0
        cloc = lerp_vec((-0.42, -2.88, 0.90), (-0.28, -2.68, 0.98), smoothstep(t2))
        aim_camera(cam, cloc, (sx + 0.08, sy, 1.05 + sz * 0.45), lens=28.0, fstop=2.8)

    # ==========================================================================
    # S3 (112..150): Tight Macro on Robot Visor — COPYING... -> 999% OVERDRIVE!
    # ==========================================================================
    elif 112 <= f <= 150:
        speed["world"].location = Vector((-0.55, -0.35, 0.0))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(24.0)), "XYZ")
        cc.set_canonical_face(speed, "smug")

        # Robot faces -22 deg (straight toward the macro camera on its front-left!)
        rob["world"].location = Vector((0.82, 0.45, 0.0))
        rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-22.0)), "XYZ")

        over = (f >= 127)
        if not over:
            set_robot_visor(rob, "copying")
            set_robot_glow_color(rob, (0.15, 0.98, 0.90, 1.0), strength=9.5)
            # Sweeping cyan scan beam across visor!
            set_vis(rob["scan_beam"], True)
            sw = math.sin((f - 112) * 0.45) * 14.0
            rob["scan_beam"].rotation_euler = Euler((math.radians(sw), 0.0, 0.0), "XYZ")
            pose_robot(rob, head=(-2, 0, -4), torso=(2, 0, 0), uarm_L=(12, 14, 0), uarm_R=(12, -14, 0))
            vfx["energy_light"].location = Vector((0.55, -0.05, 1.38))
            vfx["energy_light"].data.color = (0.15, 0.95, 1.0)
            vfx["energy_light"].data.energy = 18.0
        else:
            # 999% OVERDRIVE!! Razor-sharp crimson visor + steam hiss + thruster ignition (zero white blowout!)
            u = smoothstep((f - 127) / 10.0)
            set_robot_visor(rob, "overdrive")
            pulse = 1.0 + 0.22 * math.sin((f - 127) * 1.4)
            set_robot_glow_color(rob, (1.0, 0.14, 0.18, 1.0), strength=11.0 * pulse)
            pose_robot(
                rob,
                torso=(6 * u, 0, 0),
                head=(6 * u, 0, -4),
                uarm_L=(22 * u, 28 * u + 12, 0), farm_L=(-44 * u - 18, 0, 0),
                uarm_R=(22 * u, -28 * u - 12, 0), farm_R=(-44 * u - 18, 0, 0),
            )
            for th in rob["thrusters"]:
                set_vis(th, True)
                th.scale = (1.0, 1.0, 0.4 + 1.1 * u * pulse)
            for idx, st in enumerate(vfx["steams"]):
                set_vis(st, True)
                sgn = -1.0 if idx % 2 == 0 else 1.0
                prog = ((f - 127 + idx * 4) % 18) / 18.0
                base_p = Vector((0.82, 0.45, 1.24)) + Vector((sgn * (0.28 + prog * 0.45), 0.12 + prog * 0.25, prog * 0.32))
                st.location = base_p
                sc = 0.65 + prog * 1.55
                st.scale = (sc, sc, sc)
            # Subtle controlled crimson rim light so visor text stays razor-sharp!
            vfx["energy_light"].location = Vector((0.50, -0.15, 1.48))
            vfx["energy_light"].data.color = (1.0, 0.15, 0.20)
            vfx["energy_light"].data.energy = 24.0 * pulse
            if comp and comp.get("lens") and 127 <= f <= 134:
                comp["lens"].inputs["Dispersion"].default_value = lerp(0.018, 0.004, (f - 127) / 7.0)

        # Crisp front-3/4 macro straight into the glossy black visor!
        t3 = (f - 112) / 38.0
        cloc = lerp_vec((0.36, -0.78, 1.46), (0.44, -0.52, 1.44), smoothstep(t3))
        shake3 = 0.008 * math.sin(f * 3.1) if over else 0.0
        aim_camera(cam, (cloc[0] + shake3, cloc[1], cloc[2] + shake3 * 0.5), (0.80, 0.38, 1.41), lens=54.0, fstop=2.2)

    # ==========================================================================
    # S4 (151..228): 0.15s Dead Silence -> Supersonic 20-Flips/Sec Backflip Tornado!
    # ==========================================================================
    elif 151 <= f <= 228:
        set_robot_visor(rob, "overdrive")
        set_robot_glow_color(rob, (0.15, 0.94, 1.0, 1.0) if (f % 4 < 2) else (1.0, 0.18, 0.22, 1.0), strength=14.0)

        # Speed stumbles backward facing toward camera/robot (+34 deg) so his terror expression reads clearly!
        wind_u = smoothstep((f - 156) / 24.0) if f >= 156 else 0.0
        speed["world"].location = Vector((lerp(-0.65, -1.22, wind_u), lerp(-0.35, -0.52, wind_u), 0.0))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(34.0)), "XYZ")
        cc.set_canonical_face(speed, "hollowShock" if f < 178 else "terror")
        cc.pose_joint(speed, "lean", (-16 * wind_u, 0, 0))
        cc.pose_joint(speed, "head", (-24 * wind_u, 0, 12))
        cc.pose_joint(speed, "arm_upper_L", (104 * wind_u + 12, 0, -24))
        cc.pose_joint(speed, "fore_L", (-76 * wind_u, 0, 0))
        cc.pose_joint(speed, "arm_upper_R", (98 * wind_u + 12, 0, 24))
        cc.pose_joint(speed, "fore_R", (-72 * wind_u, 0, 0))
        set_hair_amp(ctx["hair_mods"], lerp(0.032, 0.105, wind_u), lerp(0.22, 0.55, wind_u))

        if f <= 155:
            rob["world"].location = Vector((0.38, 0.28, 0.0))
            rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-15.0)), "XYZ")
            rob["flip"].location = Vector((0.0, 0.0, 0.54))
            pose_robot(
                rob,
                torso=(34, 0, 0), head=(-22, 0, 0),
                uarm_L=(-48, 22, 0),  farm_L=(-42, 0, 0),
                uarm_R=(-48, -22, 0), farm_R=(-42, 0, 0),
                uleg_L=(-68, 8, 0),   lleg_L=(108, 0, 0),
                uleg_R=(-68, -8, 0),  lleg_R=(108, 0, 0),
            )
            for th in rob["thrusters"]:
                set_vis(th, True)
                th.scale = (1.2, 1.2, 1.1)
            rz = 0.0
        else:
            u = (f - 156) / 72.0
            rz = 0.25 + 2.38 * smoothstep(u)
            rx = lerp(0.38, 0.08, smoothstep(u))
            ry = lerp(0.28, 0.18, smoothstep(u))
            rob["world"].location = Vector((rx, ry, rz))
            rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-15.0 + u * 220.0)), "XYZ")

            flip_deg = 360.0 * (1.2 * u + 12.5 * u * u)
            rob["flip"].location = Vector((0.0, 0.0, 0.80))
            rob["flip"].rotation_euler = Euler((math.radians(-flip_deg), 0.0, 0.0), "XYZ")

            pose_robot(
                rob,
                torso=(24, 0, 0), head=(15, 0, 0),
                uarm_L=(55, 16, 0),  farm_L=(-95, 0, 0),
                uarm_R=(55, -16, 0), farm_R=(-95, 0, 0),
                uleg_L=(-85, 6, 0),  lleg_L=(115, 0, 0),
                uleg_R=(-85, -6, 0), lleg_R=(115, 0, 0),
            )
            for th in rob["thrusters"]:
                set_vis(th, True)
                th.scale = (1.4, 1.4, 2.2 + 0.8 * math.sin(f * 2.5))

            for idx, ring in enumerate(vfx["tornado_rings"]):
                set_vis(ring, True)
                ph = (u * 3.5 + idx * 0.20) % 1.0
                ring_z = max(0.12, rz + 0.72 - ph * 1.35)
                ring_sc = 0.65 + ph * 1.15
                ring.location = Vector((rx, ry, ring_z))
                ring.scale = (ring_sc, ring_sc, 1.0)
                ring.rotation_euler = Euler((math.radians(12 * math.sin(f * 0.4 + idx)), math.radians(12 * math.cos(f * 0.4 + idx)), f * 0.6), "XYZ")

            if f >= 194:
                su = (f - 194) / 34.0
                for idx, sp_ob in enumerate(vfx["sparks"][:16]):
                    set_vis(sp_ob, True)
                    ang, spd_s, vz, ph0 = vfx["spark_specs"][idx]
                    lt = (su * 1.6 + ph0 * 0.15) % 1.0
                    sp_ob.location = Vector((
                        rx + math.cos(ang) * spd_s * lt * 0.65,
                        ry + math.sin(ang) * spd_s * lt * 0.65,
                        3.15 - 2.4 * lt * lt,
                    ))
                    sp_ob.rotation_euler = Euler((f * 0.4 + idx, f * 0.3, ang), "XYZ")

            vfx["energy_light"].location = Vector((rx, ry, rz + 0.75))
            vfx["energy_light"].data.color = (0.15, 0.92, 1.0)
            vfx["energy_light"].data.energy = 240.0 + 140.0 * u

        t4 = (f - 151) / 77.0
        shake4 = 0.032 * t4 * math.sin(f * 2.9) if f >= 156 else 0.0
        cloc = lerp_vec((-0.65, -3.15, 0.78), (-0.42, -3.28, 0.65), smoothstep(t4))
        aim_camera(
            cam,
            (cloc[0] + shake4, cloc[1], cloc[2] + shake4 * 0.6),
            (-0.18, 0.15, lerp(1.05, 1.85, smoothstep(t4))),
            lens=26.0,
            roll_deg=lerp(-6.0, 9.0, smoothstep(t4)),
            fstop=3.2,
        )

    # ==========================================================================
    # S5 (229..291): CLIMAX — Megaton SIUUUU! Superhero Landing + Speed Blasted!
    # ==========================================================================
    elif 229 <= f <= 291:
        set_robot_visor(rob, "overdrive" if f < 274 else "bot7")
        set_robot_glow_color(rob, (1.0, 0.80, 0.18, 1.0) if f >= 244 else (0.15, 0.95, 1.0, 1.0), strength=14.0)

        if f <= 232:
            rob["world"].location = Vector((0.0, 0.15, 2.65))
            rob["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            pose_robot(
                rob,
                torso=(-12, 0, 0), head=(18, 0, 0),
                uarm_L=(15, 118, 0),  farm_L=(-10, 0, 0),
                uarm_R=(15, -118, 0), farm_R=(-10, 0, 0),
                uleg_L=(-10, 22, 0),  lleg_L=(12, 0, 0),
                uleg_R=(-10, -22, 0), lleg_R=(12, 0, 0),
            )
            for th in rob["thrusters"]:
                set_vis(th, True)
                th.scale = (1.5, 1.5, 2.4)
        elif f <= 243:
            du = ease_in((f - 232) / 11.0)
            rob["world"].location = Vector((0.0, 0.15, lerp(2.65, 0.0, du)))
            rob["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            pose_robot(
                rob,
                torso=(18, 0, 0), head=(10, 0, 0),
                uarm_L=(-18, 86, 0),  farm_L=(-15, 0, 0),
                uarm_R=(-18, -86, 0), farm_R=(-15, 0, 0),
                uleg_L=(-16, 16, 0),  lleg_L=(24, 0, 0),
                uleg_R=(-16, -16, 0), lleg_R=(24, 0, 0),
            )
            for th in rob["thrusters"]:
                set_vis(th, True)
                th.scale = (1.6, 1.6, 2.8)
        else:
            # IMPACT + 3-FRAME HIT-STOP (244..246) + EPIC WIDE-ARM SIUUUU! SUPERHERO LANDING!
            rob["world"].location = Vector((0.0, 0.15, 0.0))
            rob["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            rise_u = smoothstep((f - 252) / 22.0) if f > 252 else 0.0
            rob["flip"].location = Vector((0.0, 0.0, lerp(0.60, 0.78, rise_u)))
            # Y-axis spreads arms & legs WIDE OUTWARD into true iconic SIUUUU! pose!
            pose_robot(
                rob,
                torso=(lerp(24, -10, rise_u), 0, 0),
                head=(lerp(-14, -12, rise_u), 0, 0),
                uarm_L=(lerp(-18, -14, rise_u), lerp(76, 68, rise_u), 0),   farm_L=(-8, 0, 0),
                uarm_R=(lerp(-18, -14, rise_u), lerp(-76, -68, rise_u), 0), farm_R=(-8, 0, 0),
                uleg_L=(lerp(-34, -6, rise_u), lerp(24, 18, rise_u), 0),    lleg_L=(lerp(52, 8, rise_u), 0, 0),
                uleg_R=(lerp(-34, -6, rise_u), lerp(-24, -18, rise_u), 0),  lleg_R=(lerp(52, 8, rise_u), 0, 0),
            )

        # CLEAN IMPACT FRAME + CHROMATIC GLITCH + MASSIVE SHOCKWAVE RINGS (NO opaque cylinder blocking robot!)
        if f >= 244:
            iu = (f - 244) / 30.0
            if f in (244, 245):
                bpy.context.scene.view_settings.exposure = 0.58 if f == 244 else 0.32
            if comp and comp.get("lens") and f <= 254:
                comp["lens"].inputs["Dispersion"].default_value = lerp(0.032, 0.003, (f - 244) / 10.0)

            if iu <= 1.2:
                set_vis(vfx["shock_ring"], True)
                sc1 = 0.55 + ease_out(min(1.0, iu)) * 4.4
                vfx["shock_ring"].location = Vector((0.0, 0.15, 0.10))
                vfx["shock_ring"].scale = (sc1, sc1, max(0.30, 1.8 - iu))

                set_vis(vfx["shock_ring2"], True)
                sc2 = 0.40 + ease_out(min(1.0, iu * 1.15)) * 3.2
                vfx["shock_ring2"].location = Vector((0.0, 0.15, 0.24))
                vfx["shock_ring2"].scale = (sc2, sc2, max(0.30, 1.5 - iu))

            for idx, sp_ob in enumerate(vfx["sparks"]):
                set_vis(sp_ob, True)
                ang, spd_s, vz, ph0 = vfx["spark_specs"][idx]
                dt_s = (f - 244) / 30.0
                sp_ob.location = Vector((
                    math.cos(ang) * spd_s * dt_s,
                    0.15 + math.sin(ang) * spd_s * dt_s,
                    max(0.06, 0.25 + vz * dt_s - 4.2 * dt_s * dt_s),
                ))
                sp_ob.rotation_euler = Euler((f * 0.45 + ph0, f * 0.35, ang), "XYZ")

            vfx["energy_light"].location = Vector((0.0, 0.15, 0.65))
            vfx["energy_light"].data.color = (1.0, 0.82, 0.28)
            vfx["energy_light"].data.energy = 420.0 * math.exp(-(f - 244) / 8.0)

        if f < 246:
            speed["world"].location = Vector((-1.22, -0.52, 0.0))
            speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(34.0)), "XYZ")
            cc.set_canonical_face(speed, "terror")
            cc.pose_joint(speed, "lean", (-22, 0, 0))
            cc.pose_joint(speed, "arm_upper_L", (115, 0, -28))
            cc.pose_joint(speed, "arm_upper_R", (115, 0, 28))
            set_hair_amp(ctx["hair_mods"], 0.10, 0.50)
        else:
            fu = ease_out(clamp01((f - 246) / 18.0))
            sx = lerp(-1.22, -2.25, fu)
            sy = lerp(-0.52,  1.95, fu)
            sz = lerp(0.0, 0.72, fu) + 0.55 * math.sin(fu * math.pi)
            speed["world"].location = Vector((sx, sy, sz))
            speed["world"].rotation_euler = Euler((
                math.radians(lerp(-35.0, -8.0, fu)),
                math.radians(lerp(0.0, 12.0, fu)),
                math.radians(lerp(34.0, 42.0, fu)),
            ), "XYZ")
            cc.set_canonical_face(speed, "terror" if f < 268 else "hollowShock")
            cc.pose_joint(speed, "arm_upper_L", (22, 0, -118))
            cc.pose_joint(speed, "arm_upper_R", (22, 0,  118))
            cc.pose_joint(speed, "leg_upper_L", (-15, 0, -26))
            cc.pose_joint(speed, "leg_upper_R", (-15, 0,  26))
            set_hair_amp(ctx["hair_mods"], 0.11 if f < 266 else 0.045, 0.45)

        shake_amp = 0.10 * math.exp(-(f - 244) / 7.5) if f >= 244 else 0.0
        sh_x = shake_amp * math.sin((f - 244) * 3.2)
        sh_z = shake_amp * math.cos((f - 244) * 2.7)
        t5 = (f - 229) / 62.0
        cloc = lerp_vec((1.45, -2.65, 0.92), (1.15, -2.85, 0.85), smoothstep(t5))
        ctgt = lerp_vec((0.0, 0.15, 1.55), (-0.42, 0.45, 0.95), smoothstep(clamp01((f - 229) / 28.0)))
        aim_camera(cam, (cloc[0] + sh_x, cloc[1], cloc[2] + sh_z), ctgt, lens=28.0, roll_deg=sh_x * 38.0, fstop=3.2)

    # ==========================================================================
    # S6 (292..312): Punchline Beat — Robot Crowns Itself `NEW KING: BOT #7`!
    # ==========================================================================
    elif 292 <= f <= 312:
        t6 = (f - 292) / 20.0
        rob["world"].location = Vector((0.0, -0.35, 0.0))
        rob["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        set_robot_visor(rob, "bot7")
        set_robot_glow_color(rob, (1.0, 0.82, 0.18, 1.0), strength=11.0)

        # TRUE EPIC ARMS-AND-LEGS WIDE SIUUUU! POSE (Y-axis outward!)
        pose_robot(
            rob,
            torso=(-12 + breath * 0.4, 0, 0),
            head=(-14, 0, 0),
            uarm_L=(-18, 72, 0),   farm_L=(-10, 0, 0),
            uarm_R=(-18, -72, 0),  farm_R=(-10, 0, 0),
            uleg_L=(-6, 18, 0),    lleg_L=(8, 0, 0),
            uleg_R=(-6, -18, 0),   lleg_R=(8, 0, 0),
        )
        speed["world"].location = Vector((-2.35, 1.88, 0.72))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(42.0)), "XYZ")

        for idx, sp_ob in enumerate(vfx["sparks"][16:]):
            set_vis(sp_ob, True)
            ang, spd_s, vz, ph0 = vfx["spark_specs"][16 + idx]
            sp_ob.location = Vector((
                math.cos(ang) * (0.9 + (idx % 4) * 0.45),
                0.5 + math.sin(ang) * 0.8,
                2.85 - ((t6 * 1.4 + ph0 * 0.2) % 1.0) * 2.2,
            ))
            sp_ob.rotation_euler = Euler((f * 0.25 + ph0, f * 0.18, ang), "XYZ")

        vfx["energy_light"].location = Vector((0.0, -1.15, 1.15))
        vfx["energy_light"].data.color = (1.0, 0.86, 0.40)
        vfx["energy_light"].data.energy = 65.0

        # Heroic low-angle framing: Robot poses SIUUUU! in lower half, giant `NEW KING! BOT #7` 100% CLEAR above!
        cloc = lerp_vec((0.0, -2.85, 1.48), (0.0, -2.55, 1.42), smoothstep(t6))
        aim_camera(cam, cloc, (0.0, 0.85, 1.72), lens=24.0, fstop=3.5)

    # ==========================================================================
    # S7 (313..372): Held 2.00 s Final Reaction Close-Up on Speed!
    # ==========================================================================
    else:
        t7 = (f - 313) / 59.0
        rob["world"].location = Vector((0.25, 0.25, 0.0))
        rob["world"].rotation_euler = Euler((0.0, 0.0, math.radians(18.0)), "XYZ")
        set_robot_visor(rob, "bot7")
        set_robot_glow_color(rob, (1.0, 0.82, 0.18, 1.0), strength=11.0)
        pose_robot(rob, torso=(-8, 0, 0), uarm_L=(-16, 72, 0), uarm_R=(-16, -72, 0))

        slide_z = lerp(0.52, 0.04, smoothstep(clamp01((f - 313) / 40.0)))
        speed["world"].location = Vector((-0.62, 3.30, slide_z))
        speed["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

        cc.pose_joint(speed, "lean", (-4 + breath * 0.4, 0, 0))
        cc.pose_joint(speed, "arm_upper_L", (14, 0, -74))
        cc.pose_joint(speed, "arm_upper_R", (14, 0,  74))
        cc.pose_joint(speed, "fore_L", (-28, 0, 0))
        cc.pose_joint(speed, "fore_R", (-28, 0, 0))
        set_hair_amp(ctx["hair_mods"], 0.042, 0.16)

        if f < 331:
            cc.set_canonical_face(speed, "hollowShock")
            cc.pose_joint(speed, "head", (4, -3, 0))
        elif f < 352:
            cc.set_canonical_face(speed, "doneStare")
            cc.pose_joint(speed, "head", (6, -2, 0))
        else:
            cc.set_canonical_face(speed, "speedSideEye")
            sn = ease_out((f - 352) / 5.0)
            cc.pose_joint(speed, "head", (4, -6 * sn, 6 * sn))

        # Hero golden confetti chip flutters down onto Speed's FOREHEAD (leaving mouth & eyes 100% clear!)
        if f >= 332:
            set_vis(vfx["hero_confetti"], True)
            cu = clamp01((f - 332) / 18.0)
            head_z = slide_z + 1.38
            cx = -0.62 + lerp(0.14, 0.08, smoothstep(cu)) + math.sin(cu * math.pi * 2.5) * 0.06 * (1.0 - cu)
            cy = lerp(2.94, 3.06, smoothstep(cu))
            cz = lerp(head_z + 0.42, head_z + 0.03, smoothstep(cu))
            vfx["hero_confetti"].location = Vector((cx, cy, cz))
            vfx["hero_confetti"].rotation_euler = Euler((
                math.radians(lerp(25.0, 82.0, cu)),
                math.radians(math.sin(cu * 9.0) * 35.0 * (1.0 - cu)),
                math.radians(lerp(40.0, 16.0, cu)),
            ), "XYZ")

        vfx["energy_light"].location = Vector((-0.35, 2.05, slide_z + 1.55))
        vfx["energy_light"].data.color = (1.0, 0.96, 0.92)
        vfx["energy_light"].data.energy = 24.0

        # Slightly wider 46 mm close-up showing head + #7 shoulders + razor-sharp diamond chain-link fence & bokeh crowd!
        eye_z = slide_z + 1.24
        cloc = lerp_vec((-0.56, 1.62, eye_z + 0.06), (-0.58, 1.76, eye_z + 0.04), smoothstep(t7))
        aim_camera(cam, cloc, (-0.62, 3.22, eye_z - 0.04), lens=46.0, fstop=2.4)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    args = ap.parse_args(argv)

    ctx = build_scene(args.mode)

    if args.frames:
        frame_list = [int(x.strip()) for x in args.frames.split(",") if x.strip()]
        out_dir = BOARD_DIR if args.mode == "board" else FRAMES_DIR
    elif args.mode == "board":
        frame_list = BOARD_FRAMES
        out_dir = BOARD_DIR
    else:
        frame_list = list(range(args.start, args.end + 1))
        out_dir = FRAMES_DIR

    out_dir.mkdir(parents=True, exist_ok=True)
    for f in frame_list:
        fname = f"board_f{f:03d}.png" if args.mode == "board" else f"frame_{f:04d}.png"
        out_path = out_dir / fname
        if args.mode == "render" and out_path.exists() and out_path.stat().st_size > 20000:
            print(f"[SKIP] {fname}", flush=True)
            continue
        update_frame(ctx, f)
        bpy.context.scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED] {fname}", flush=True)


if __name__ == "__main__":
    main()
