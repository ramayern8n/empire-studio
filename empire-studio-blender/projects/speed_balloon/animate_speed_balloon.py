"""Empire Studios Funny Remix — 'Speed's Human Balloon Goes Orbital' (`speed_balloon`)
Full 378-frame (12.60 s @ 30 fps) Empire Cinema 2.5 (Blender 5.2 Cycles OptiX) Animation!

Shots:
  S1  (1..54)    Faithful Speed Bedroom match — translucent blue balloon slams gaming chair
  S2  (55..102)  Macro close-up on Sculta Air Pump locked on MAX 999 PSI + sparks + swelling balloon
  S3  (103..156) Room inflation -> 0.18s tension -> BOOM wall & window blast outward into sunlit sky!
  S4  (157..210) Sunlit Soccer Stadium — balloon bounces with squash & stretch onto Penalty Spot!
  S5A (211..243) Epic low-angle CR7 reveal in signature free-kick stance (viral_cr7)
  S5B (244..264) Tight close-up inside balloon — Speed flips from shock to STARRY-EYED joy!
  S6  (265..312) Supersonic CR7 free kick (3-frame hit-stop + Mach shockwave + SIIIUUU follow-through!)
  S7  (313..378) Held 2.20 s orbital close-up — Speed floating happily in space above curved Earth!

Usage:
  blender --background --python animate_speed_balloon.py -- --mode board
  blender --background --python animate_speed_balloon.py -- --mode render --start 1 --end 378
  blender --background --python animate_speed_balloon.py -- --mode board --frames 144,232,293,368
"""
import argparse
import math
import random
import subprocess
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_balloon"
TEX_DIR = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
BOARD_DIR = PROJ_DIR / "board"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import canonical_cast as cc

TOTAL_FRAMES = 378  # 12.60 s @ 30 fps (+ 5.48 s real hook-6.mp4 = 18.08 s Short!)
BOARD_FRAMES = [14, 42, 76, 118, 144, 169, 202, 232, 256, 286, 293, 304, 336, 368]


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


def set_col_visible(col, visible: bool):
    if not col:
        return
    col.hide_render = not visible
    col.hide_viewport = not visible


def set_tree_visible(root_obj, visible: bool):
    if not root_obj:
        return
    root_obj.hide_render = not visible
    root_obj.hide_viewport = not visible
    for ch in root_obj.children_recursive:
        ch.hide_render = not visible
        ch.hide_viewport = not visible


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


# ==============================================================================
# PRO MATERIALS: TRANSLUCENT BLUE LATEX BALLOON, EARTH/ATMOSPHERE, VFX
# ==============================================================================
def make_blue_latex_balloon_mat():
    """Pro Cinema 2.5 Fresnel Translucent Blue Latex Shader!
    - Center facing camera: crisp translucent sky-blue rubber so Speed's face & expressions pop clearly!
    - Outer curved rim: deep glossy vibrant blue latex matching hook-6.mp4!
    """
    mat = bpy.data.materials.new("Hero_BlueLatexBalloon")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42

    # Map facing [0..1] -> alpha [0.34 at center .. 0.92 at glossy blue rim]
    ramp_a = nt.nodes.new("ShaderNodeMapRange")
    ramp_a.inputs["From Min"].default_value = 0.05
    ramp_a.inputs["From Max"].default_value = 0.78
    ramp_a.inputs["To Min"].default_value = 0.34
    ramp_a.inputs["To Max"].default_value = 0.92

    # Slight blue tint on transparent rays so Speed looks authentically inside blue rubber
    transp.inputs["Color"].default_value = (0.72, 0.87, 1.0, 1.0)

    # Rich glossy royal-cobalt latex BSDF
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#1668f2")
    bsdf.inputs["Roughness"].default_value = 0.075
    bsdf.inputs["IOR"].default_value = 1.46
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.88
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.25

    nt.links.new(lw.outputs["Facing"], ramp_a.inputs["Value"])
    nt.links.new(ramp_a.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name: str, hex_col: str, strength: float = 8.0, alpha: float = 1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = ed.hex_to_linear(hex_col)
    em.inputs["Strength"].default_value = strength
    if alpha < 0.99:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_earth_surface_mat():
    """Photorealistic procedural Planet Earth (deep oceans + sunlit continents + snow caps)."""
    mat = bpy.data.materials.new("Space_EarthSurface")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 3.8
    ns1.inputs["Detail"].default_value = 8.0
    ns1.inputs["Roughness"].default_value = 0.56
    nt.links.new(tc.outputs["Generated"], ns1.inputs["Vector"])

    # Ocean vs Land mask (sweeping deep blue oceans + large emerald/golden continents!)
    ramp_col = nt.nodes.new("ShaderNodeValToRGB")
    elems = ramp_col.color_ramp.elements
    elems[0].position = 0.45; elems[0].color = ed.hex_to_linear("#06266e")  # deep sapphire ocean
    elems[1].position = 0.52; elems[1].color = ed.hex_to_linear("#0d58b5")  # turquoise coastal shelf
    e2 = ramp_col.color_ramp.elements.new(0.55); e2.color = ed.hex_to_linear("#267a34")  # lush green continents
    e3 = ramp_col.color_ramp.elements.new(0.67); e3.color = ed.hex_to_linear("#a69258")  # Sahara/mountain tan
    e4 = ramp_col.color_ramp.elements.new(0.78); e4.color = ed.hex_to_linear("#eef4fa")  # polar/peak snow
    nt.links.new(ns1.outputs["Fac"], ramp_col.inputs["Fac"])
    nt.links.new(ramp_col.outputs["Color"], bsdf.inputs["Base Color"])

    # Ocean glossy specular, land matte
    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.52; ramp_r.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.56; ramp_r.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    nt.links.new(ns1.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def make_earth_clouds_mat():
    mat = bpy.data.materials.new("Space_EarthClouds")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.6
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 1.85
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.48
    mr.inputs["From Max"].default_value = 0.68
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.92
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])

    bsdf.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(mr.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_earth_atmo_mat():
    """Glowing Fresnel cyan-blue orbital atmosphere rim (Fog Glow Bloom!)."""
    mat = bpy.data.materials.new("Space_EarthAtmosphere")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.2
    em.inputs["Color"].default_value = ed.hex_to_linear("#48b8ff")
    em.inputs["Strength"].default_value = 5.5
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs["Value"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return mat


# ==============================================================================
# SCENE BUILDER: LOAD SETS, CAST, BALLOON, SPACE, LIGHTS & VFX
# ==============================================================================
def build_master_scene(seg: str = "all"):
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=32, exposure=0.05, look="AgX - Punchy", motion_blur=False, shutter=0.45)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.12, bloom_strength=0.42, bloom_size=0.65, chroma_disp=0.003)

    # 1. Append ONLY the set needed for this segment (keeps RTX 4060 VRAM super low & blazing fast!)
    col_room = append_collection(ed.SETS_DIR / "speed_bedroom.blend", "Set_SpeedBedroom") if seg in ("all", "room") else None
    col_brk = append_collection(ed.SETS_DIR / "speed_bedroom.blend", "Set_SpeedWallBreakaway") if seg in ("all", "room") else None
    col_stad = append_collection(ed.SETS_DIR / "soccer_stadium.blend", "Set_SoccerStadium") if seg in ("all", "stadium") else None

    # Apply crisp circular MAX 999 PSI texture plane cleanly in front of Hero_AirPump's dial (ZERO clipping!)
    pump_root = bpy.data.objects.get("Hero_AirPump")
    chair_root = bpy.data.objects.get("Hero_GamingChair")
    if pump_root:
        # Hide Sculta's inner needle so it never fights with our crisp MAX 999 PSI LED screen
        for ch_p in pump_root.children_recursive:
            if "dial_needle" in ch_p.name.lower():
                ch_p.hide_render = True
                ch_p.hide_viewport = True
        bpy.ops.mesh.primitive_plane_add(size=0.090, location=(0, 0, 0))
        gauge = bpy.context.active_object
        gauge.name = "Pump_MaxGaugeDecal"
        m_g = bpy.data.materials.new("Pump_GaugeFace")
        m_g.use_nodes = True
        gnt = m_g.node_tree; gnt.nodes.clear()
        gout = gnt.nodes.new("ShaderNodeOutputMaterial")
        gem = gnt.nodes.new("ShaderNodeEmission")
        gtr = gnt.nodes.new("ShaderNodeBsdfTransparent")
        gmx = gnt.nodes.new("ShaderNodeMixShader")
        gtex = gnt.nodes.new("ShaderNodeTexImage")
        gtex.image = bpy.data.images.load(str(TEX_DIR / "pump_gauge_max.png"), check_existing=True)
        gem.inputs["Strength"].default_value = 3.2
        gnt.links.new(gtex.outputs["Color"], gem.inputs["Color"])
        gnt.links.new(gtex.outputs["Alpha"], gmx.inputs["Fac"])
        gnt.links.new(gtr.outputs["BSDF"], gmx.inputs[1])
        gnt.links.new(gem.outputs["Emission"], gmx.inputs[2])
        gnt.links.new(gmx.outputs["Shader"], gout.inputs["Surface"])
        gauge.data.materials.append(m_g)
        link_to(gauge, col_room)
        gauge.parent = pump_root
        gauge.location = Vector((-0.038, -0.109, 0.135))
        gauge.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")

    # Store original breakaway chunk transforms + deterministic blast vectors
    brk_chunks = []
    rng_brk = random.Random(303)
    if col_brk:
        for ob in col_brk.objects:
            if ob.type == "MESH":
                brk_chunks.append({
                    "obj": ob,
                    "loc0": ob.location.copy(),
                    "rot0": ob.rotation_euler.copy(),
                    "vel": Vector((rng_brk.uniform(-11.5, -5.8), rng_brk.uniform(-3.6, 3.6), rng_brk.uniform(1.2, 5.4))),
                    "ang": Vector((rng_brk.uniform(-8, 8), rng_brk.uniform(-10, 10), rng_brk.uniform(-8, 8))),
                })

    # 2. Load Canonical Viral Cast (`viral_speed` scaled 0.255 so 100% fits cleanly INSIDE the giant balloon!)
    speed = cc.load_canonical_character("viral_speed", expression="terror", location=(0, 0, 0), rot_z_deg=0.0, scale=0.255, col_name="Cast_Speed")
    speed_hair_mods = cc.enable_hair_motion(speed, wind_amp=0.048, speed=0.26, seed=7)
    if seg in ("all", "stadium"):
        cr7 = cc.load_canonical_character("viral_cr7", expression="stoicFocus", location=(0, -3.5, 0), rot_z_deg=180.0, scale=0.30, col_name="Cast_CR7")
        cr7_hair_mods = cc.enable_hair_motion(cr7, wind_amp=0.032, speed=0.18, seed=11)
    else:
        cr7 = None
        cr7_hair_mods = []

    # 3. Build Hero Giant Blue Translucent Latex Balloon + Rubber Knot + Air Hose!
    col_hero = make_col("Hero_Balloon_And_VFX")
    balloon_root = bpy.data.objects.new("Hero_Balloon_Root", None)
    col_hero.objects.link(balloon_root)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0, location=(0, 0, 0))
    balloon_mesh = bpy.context.active_object
    balloon_mesh.name = "Hero_BlueBalloon"
    for p in balloon_mesh.data.polygons:
        p.use_smooth = True
    m_latex = make_blue_latex_balloon_mat()
    balloon_mesh.data.materials.append(m_latex)
    balloon_mesh.visible_shadow = False  # Prevents dark shell from blacking out Speed's face inside!
    link_to(balloon_mesh, col_hero)
    balloon_mesh.parent = balloon_root

    # Subtle blue contact shadow disc underneath balloon on ground (or real opaque core knot)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.14, radius2=0.055, depth=0.18, location=(0, 0, 0))
    knot = bpy.context.active_object
    knot.name = "Hero_BalloonKnot"
    for p in knot.data.polygons:
        p.use_smooth = True
    m_knot = bpy.data.materials.new("Hero_BalloonKnotMat")
    m_knot.use_nodes = True
    kbsdf = m_knot.node_tree.nodes["Principled BSDF"]
    kbsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#0e4cc4")
    kbsdf.inputs["Roughness"].default_value = 0.25
    knot.data.materials.append(m_knot)
    link_to(knot, col_hero)
    knot.parent = balloon_root
    knot.location = Vector((0.0, -0.96, -0.22))
    knot.rotation_euler = Euler((math.radians(78), 0, 0), "XYZ")

    # Soft interior fill light attached to balloon_root (visible_glossy=False -> ZERO ugly white dots on latex!)
    ld_in = bpy.data.lights.new("Light_InsideBalloon", type="POINT")
    ld_in.energy = 32.0
    ld_in.shadow_soft_size = 0.45
    ld_in.color = (0.94, 0.97, 1.0)
    in_light = bpy.data.objects.new("Light_InsideBalloon", ld_in)
    in_light.visible_glossy = False
    col_hero.objects.link(in_light)
    in_light.parent = balloon_root
    in_light.location = Vector((0.0, -0.55, 0.35))

    # Flexible Black Air Hose connecting pump nozzle to balloon neck (visible in S1..S3)
    curve_data = bpy.data.curves.new("AirHose_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.018
    curve_data.bevel_resolution = 6
    spline = curve_data.splines.new("BEZIER")
    spline.bezier_points.add(2)
    hose_pts = [(0.13, -1.21, 0.34), (0.28, -0.95, 0.24), (0.08, -0.45, 0.45)]
    for bp, pt in zip(spline.bezier_points, hose_pts):
        bp.co = Vector(pt)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    hose_obj = bpy.data.objects.new("Hero_AirHose", curve_data)
    m_hose = bpy.data.materials.new("AirHose_BlackRubber")
    m_hose.use_nodes = True
    hbsdf = m_hose.node_tree.nodes["Principled BSDF"]
    hbsdf.inputs["Base Color"].default_value = (0.025, 0.025, 0.03, 1.0)
    hbsdf.inputs["Roughness"].default_value = 0.42
    hose_obj.data.materials.append(m_hose)
    col_hero.objects.link(hose_obj)

    # 4. VFX Objects: Pump Sparks, Turf Clods, Mach Shockwave Ring & Speed Cones/Streaks!
    m_spark = make_emissive_mat("VFX_SparkGold", "#ffbe38", strength=14.0)
    m_shock = make_emissive_mat("VFX_ShockRing", "#ffe89a", strength=12.0, alpha=0.85)
    m_mach = make_emissive_mat("VFX_MachCyan", "#c8f2ff", strength=8.5, alpha=0.52)
    m_turf_clod = bpy.data.materials.new("VFX_TurfClod")
    m_turf_clod.use_nodes = True
    m_turf_clod.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ed.hex_to_linear("#2a5e1e")
    m_turf_clod.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85

    sparks = []
    for i in range(14):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -20))
        sp_o = bpy.context.active_object
        sp_o.name = f"VFX_Spark_{i:02d}"
        sp_o.scale = (0.012, 0.012, 0.055)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        sp_o.data.materials.append(m_spark)
        link_to(sp_o, col_hero)
        sparks.append(sp_o)

    turf_clods = []
    for i in range(18):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.055, location=(0, 0, -20))
        tc_o = bpy.context.active_object
        tc_o.name = f"VFX_Turf_{i:02d}"
        tc_o.scale = (1.3, 0.8, 0.6)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        tc_o.data.materials.append(m_turf_clod)
        link_to(tc_o, col_hero)
        turf_clods.append(tc_o)

    # Sleek translucent Mach air rings & thin speed streaks (NEVER thick solid white hoops!)
    m_shock = make_emissive_mat("VFX_ShockRing", "#ffe48a", strength=11.0, alpha=0.72)
    m_mach = make_emissive_mat("VFX_MachCyan", "#bfefff", strength=6.5, alpha=0.34)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.036, major_segments=48, minor_segments=12, location=(0, 0, -30))
    shock_ring = bpy.context.active_object
    shock_ring.name = "VFX_KickShockRing"
    for p in shock_ring.data.polygons:
        p.use_smooth = True
    shock_ring.data.materials.append(m_shock)
    link_to(shock_ring, col_hero)

    mach_rings = []
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.62 + i * 0.16, minor_radius=0.014, major_segments=40, minor_segments=10, location=(0, 0, -30))
        mr = bpy.context.active_object
        mr.name = f"VFX_MachRing_{i}"
        for p in mr.data.polygons:
            p.use_smooth = True
        mr.data.materials.append(m_mach)
        link_to(mr, col_hero)
        mach_rings.append(mr)

    speed_streaks = []
    for i in range(8):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.022, radius2=0.002, depth=2.2, location=(0, 0, -30))
        st = bpy.context.active_object
        st.name = f"VFX_SpeedStreak_{i}"
        st.data.materials.append(m_mach)
        link_to(st, col_hero)
        speed_streaks.append(st)

    # 5. SPACE SET (S7: Photorealistic Curved Earth + Clouds + Cyan Atmosphere + Starfield!)
    col_space = make_col("Set_OuterSpace")
    earth_center = Vector((0.0, 22.0, -15.3))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=72, ring_count=48, radius=18.0, location=earth_center)
    earth_obj = bpy.context.active_object
    earth_obj.name = "Space_Earth"
    for p in earth_obj.data.polygons:
        p.use_smooth = True
    earth_obj.data.materials.append(make_earth_surface_mat())
    link_to(earth_obj, col_space)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=42, radius=18.22, location=earth_center)
    clouds_obj = bpy.context.active_object
    clouds_obj.name = "Space_EarthClouds"
    for p in clouds_obj.data.polygons:
        p.use_smooth = True
    clouds_obj.data.materials.append(make_earth_clouds_mat())
    clouds_obj.visible_shadow = False
    link_to(clouds_obj, col_space)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=42, radius=18.68, location=earth_center)
    atmo_obj = bpy.context.active_object
    atmo_obj.name = "Space_EarthAtmosphere"
    for p in atmo_obj.data.polygons:
        p.use_smooth = True
    atmo_obj.data.materials.append(make_earth_atmo_mat())
    atmo_obj.visible_shadow = False
    link_to(atmo_obj, col_space)

    # Crisp 3D Starfield points scattered in deep background sky
    rng_st = random.Random(99)
    m_star_w = make_emissive_mat("Space_StarW", "#ffffff", strength=10.0)
    m_star_b = make_emissive_mat("Space_StarB", "#a8d8ff", strength=9.0)
    m_star_y = make_emissive_mat("Space_StarY", "#ffe5a8", strength=9.0)
    star_mats = [m_star_w, m_star_b, m_star_y]
    for i in range(95):
        sx = rng_st.uniform(-42.0, 42.0)
        sy = rng_st.uniform(22.0, 58.0)
        sz = rng_st.uniform(-6.0, 32.0)
        rad = rng_st.uniform(0.035, 0.11)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad, location=(sx, sy, sz))
        st_o = bpy.context.active_object
        st_o.name = f"Space_Star_{i:02d}"
        st_o.data.materials.append(star_mats[i % 3])
        link_to(st_o, col_space)

    # Distant glowing sun flare orb in upper-right corner of space sky
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.25, location=(14.5, 42.0, 12.5))
    sun_orb = bpy.context.active_object
    sun_orb.name = "Space_SunOrb"
    sun_orb.data.materials.append(make_emissive_mat("Space_SunMat", "#fff2cc", strength=26.0))
    link_to(sun_orb, col_space)

    # 6. Dedicated Lighting Rigs per World (toggled cleanly per shot!)
    col_l_room = make_col("Lights_Room")
    col_l_stad = make_col("Lights_Stadium")
    col_l_space = make_col("Lights_Space")

    # Room lights: Overhead soft white + Neon Red/Orange right bounce + Cyan Anime Frame fill + Front soft fill
    # Set visible_glossy=False on studio fill lights so NO ugly white circles reflect on the glossy blue balloon!
    def link_light(obj, c, glossy=True):
        obj.visible_glossy = glossy
        return link_to(obj, c)

    link_light(ed.add_area_light("Room_Overhead", (0.0, 0.2, 2.92), (0.0, 0.1, 0.6), energy=145, size=2.2, color=(1.0, 0.97, 0.94)), col_l_room, glossy=False)
    link_light(ed.add_area_light("Room_NeonRedBounce", (2.35, 0.3, 1.55), (-0.4, 0.0, 0.9), energy=260, size=1.8, color=(1.0, 0.24, 0.14)), col_l_room, glossy=True)
    link_light(ed.add_area_light("Room_AnimeCyanFill", (0.05, 2.20, 2.15), (0.0, -0.5, 0.9), energy=105, size=1.1, color=(0.68, 0.92, 1.0)), col_l_room, glossy=False)
    link_light(ed.add_area_light("Room_CameraFill", (-0.6, -2.5, 1.75), (0.0, 0.2, 0.9), energy=115, size=1.6, color=(0.95, 0.97, 1.0)), col_l_room, glossy=False)
    # Outdoor sun pouring through left breakaway wall in S3!
    s3_sun = ed.add_sun_light("Room_BreakSun", (52, -18, -72), energy=5.2, angle_deg=1.8, color=(1.0, 0.94, 0.82))
    link_light(s3_sun, col_l_room, glossy=True)

    # Stadium golden afternoon sunlight + crisp rim & subtle hero bounce
    link_light(ed.add_sun_light("Stad_Sun", (44, 14, -36), energy=5.0, angle_deg=1.4, color=(1.0, 0.95, 0.85)), col_l_stad, glossy=True)
    link_light(ed.add_area_light("Stad_HeroFill", (-2.2, -3.5, 2.6), (0.0, 0.0, 1.1), energy=180, size=2.4, color=(0.86, 0.93, 1.0)), col_l_stad, glossy=False)
    link_light(ed.add_area_light("Stad_GoldenRim", (2.8, 3.8, 3.2), (0.0, -0.8, 1.1), energy=260, size=2.0, color=(1.0, 0.88, 0.66)), col_l_stad, glossy=False)

    # Outer Space dramatic orbital lighting: crisp sun key + cool cyan Earth-shine from below + face clarity fill!
    link_light(ed.add_sun_light("Space_SunKey", (32, -28, 142), energy=6.4, angle_deg=0.7, color=(1.0, 0.96, 0.88)), col_l_space, glossy=True)
    link_light(ed.add_area_light("Space_EarthShine", (0.0, 0.5, -2.6), (0.0, 0.0, 0.8), energy=220, size=3.4, color=(0.45, 0.82, 1.0)), col_l_space, glossy=False)
    link_light(ed.add_area_light("Space_FaceKey", (-1.1, -2.5, 1.8), (0.0, 0.0, 1.0), energy=155, size=1.4, color=(1.0, 0.98, 0.95)), col_l_space, glossy=False)

    cam = ed.create_camera("Cam_Main", (0.0, -2.65, 1.25), (0.0, 0.2, 0.95), lens=32.0, dof_fstop=3.2)

    return {
        "comp": comp,
        "cam": cam,
        "col_room": col_room,
        "col_brk": col_brk,
        "col_stad": col_stad,
        "col_space": col_space,
        "col_l_room": col_l_room,
        "col_l_stad": col_l_stad,
        "col_l_space": col_l_space,
        "brk_chunks": brk_chunks,
        "pump_root": pump_root,
        "chair_root": chair_root,
        "speed": speed,
        "cr7": cr7,
        "speed_hair": speed_hair_mods,
        "cr7_hair": cr7_hair_mods,
        "balloon_root": balloon_root,
        "balloon_mesh": balloon_mesh,
        "knot": knot,
        "in_light": in_light,
        "hose_obj": hose_obj,
        "sparks": sparks,
        "turf_clods": turf_clods,
        "shock_ring": shock_ring,
        "mach_rings": mach_rings,
        "speed_streaks": speed_streaks,
        "earth_obj": earth_obj,
        "clouds_obj": clouds_obj,
        "world_mode": [None],
    }


def set_world_mode(ctx, mode: str):
    """Switch HDRI/sky background cleanly only when crossing world boundaries."""
    if ctx["world_mode"][0] == mode:
        return
    ctx["world_mode"][0] = mode
    if mode == "room_dark":
        ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.35, rot_z_deg=20.0, bg_visible=False)
    elif mode == "day_sky":
        ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.15, rot_z_deg=35.0, bg_visible=True)
    elif mode == "space":
        scene = bpy.context.scene
        if not scene.world:
            scene.world = bpy.data.worlds.new("SpaceWorld")
        scene.world.use_nodes = True
        nt = scene.world.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Color"].default_value = (0.002, 0.004, 0.012, 1.0)
        bg.inputs["Strength"].default_value = 0.25
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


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


def hide_all_vfx(ctx):
    for o in ctx["sparks"] + ctx["turf_clods"] + ctx["mach_rings"] + ctx["speed_streaks"] + [ctx["shock_ring"]]:
        o.hide_render = True
        o.hide_viewport = True


def update_hose(ctx, p_end):
    hose = ctx["hose_obj"]
    pts = hose.data.splines[0].bezier_points
    p0 = Vector((0.13, -1.21, 0.34))
    p2 = Vector(p_end)
    pm = (p0 + p2) * 0.5 + Vector((0.18, -0.10, -0.12))
    pts[0].co = p0
    pts[1].co = pm
    pts[2].co = p2


# ==============================================================================
# MASTER PER-FRAME CHOREOGRAPHY (f = 1 .. 378)
# ==============================================================================
def apply_frame(ctx, f: int):
    scene = bpy.context.scene
    scene.frame_set(f)
    cam = ctx["cam"]
    speed = ctx["speed"]
    cr7 = ctx["cr7"]
    b_root = ctx["balloon_root"]
    b_mesh = ctx["balloon_mesh"]
    knot = ctx["knot"]
    comp = ctx["comp"]

    # Defaults per frame
    hide_all_vfx(ctx)
    comp["lens"].inputs["Dispersion"].default_value = 0.003
    comp["glare"].inputs["Strength"].default_value = 0.42
    scene.view_settings.exposure = 0.05
    b_root.scale = (1.0, 1.0, 1.0)
    b_root.rotation_euler = Euler((0, 0, 0), "XYZ")
    b_mesh.scale = (1.0, 1.0, 1.0)
    knot.hide_render = False
    ctx["hose_obj"].hide_render = True
    ctx["in_light"].data.energy = 32.0
    reset_character_pose(speed)
    reset_character_pose(cr7)
    speed["world"].scale = (1.0, 1.0, 1.0)

    # Restore breakaway wall chunks to intact positions by default
    for ch in ctx["brk_chunks"]:
        ch["obj"].location = ch["loc0"].copy()
        ch["obj"].rotation_euler = ch["rot0"].copy()
    if ctx["pump_root"]:
        ctx["pump_root"].location = Vector((0.05, -1.25, 0.014))
        ctx["pump_root"].rotation_euler = Euler((0, 0, 0), "XYZ")
    if ctx["chair_root"]:
        ctx["chair_root"].location = Vector((1.42, -0.35, 0.014))
        ctx["chair_root"].rotation_euler = Euler((0, 0, math.radians(142.0)), "XYZ")

    # ==========================================================================
    # SHOT 1 (f 1..54): FAITHFUL SPEED BEDROOM MATCH — Balloon Rolls & Slams Chair!
    # ==========================================================================
    if 1 <= f <= 54:
        set_world_mode(ctx, "room_dark")
        set_col_visible(ctx["col_room"], True)
        set_col_visible(ctx["col_brk"], True)
        set_col_visible(ctx["col_stad"], False)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], True)
        set_col_visible(ctx["col_l_stad"], False)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        if cr7: set_tree_visible(cr7["world"], False)
        ctx["hose_obj"].hide_render = False

        t = (f - 1) / 53.0
        # Giant blue balloon wobbles left -> slams right into red gaming chair at f=30 -> bounces center!
        if f < 30:
            u = smoothstep((f - 1) / 29.0)
            bx = lerp(-0.35, 0.62, u) + 0.08 * math.sin(f * 0.42)
            by = lerp(0.15, -0.18, u)
            r_b = lerp(0.92, 1.02, u)
        else:
            u = ease_out((f - 30) / 24.0)
            bx = lerp(0.62, 0.02, u) + 0.05 * math.sin(f * 0.5)
            by = lerp(-0.18, 0.05, u)
            r_b = lerp(1.02, 1.10, u)

        # Squash & stretch on chair slam at f=30!
        hit_imp = math.exp(-abs(f - 30) / 4.2) if f >= 28 else 0.0
        sq_x = 1.0 - 0.14 * hit_imp + 0.04 * math.sin(f * 0.55)
        sq_z = 1.0 + 0.10 * hit_imp - 0.04 * math.sin(f * 0.55)
        bz = r_b * sq_z + 0.02
        b_root.location = Vector((bx, by, bz))
        b_mesh.scale = (r_b * sq_x, r_b * (1.0 + 0.04 * hit_imp), r_b * sq_z)
        knot.location = Vector((0.0, -r_b * 0.94, -r_b * 0.28))
        update_hose(ctx, (bx, by - r_b * 0.92, bz - r_b * 0.25))

        # Gaming chair knocked spinning at f >= 30!
        if ctx["chair_root"] and f >= 30:
            uc = ease_out((f - 30) / 24.0)
            ctx["chair_root"].location = Vector((lerp(1.42, 2.08, uc), lerp(-0.35, -0.85, uc), 0.014))
            ctx["chair_root"].rotation_euler = Euler((math.radians(lerp(0, 14, uc)), math.radians(lerp(0, -18, uc)), math.radians(lerp(142, 395, uc))), "XYZ")

        # Speed flailing 100% INSIDE the translucent blue balloon (ZERO head/foot clipping!)
        speed["world"].location = Vector((bx, by - 0.08, bz - 0.66))
        speed["world"].rotation_euler = Euler((math.radians(8 * math.sin(f * 0.35)), math.radians(-14 * math.sin(f * 0.28)), math.radians(12 * math.sin(f * 0.22))), "XYZ")
        cc.pose_joint(speed, "lean", (10 + 7 * math.sin(f * 0.45), 0, 10 * math.cos(f * 0.32)))
        cc.pose_joint(speed, "head", (-6 + 8 * math.sin(f * 0.6), 0, 12 * math.sin(f * 0.4)))
        cc.pose_joint(speed, "shoulder_L", (-98 + 18 * math.sin(f * 0.65), 0, 22))
        cc.pose_joint(speed, "shoulder_R", (-104 - 18 * math.sin(f * 0.65), 0, -22))
        cc.pose_joint(speed, "fore_L", (-38, 0, 0))
        cc.pose_joint(speed, "fore_R", (-38, 0, 0))
        cc.pose_joint(speed, "hip_L", (-52 + 22 * math.sin(f * 0.7), 0, 8))
        cc.pose_joint(speed, "hip_R", (-52 - 22 * math.sin(f * 0.7), 0, -8))
        cc.pose_joint(speed, "knee_L", (72, 0, 0))
        cc.pose_joint(speed, "knee_R", (72, 0, 0))
        cc.set_canonical_face(speed, "speedBark" if f < 22 else ("terror" if f < 38 else "sweatPanic"))

        # Handheld match camera wide enough to showcase dark bedroom, Anime Frame, Neon 7, gaming chair & pump!
        shk = 0.06 * math.exp(-max(0, f - 30) / 5.0) if f >= 30 else 0.0
        cam_loc = (lerp(-0.26, 0.16, t) + shk * math.sin(f * 2.8), lerp(-3.12, -2.92, t), 1.46 + 0.03 * math.sin(f * 0.3) + shk * math.cos(f * 3.1))
        aim_camera(cam, cam_loc, (bx * 0.45 + 0.12, 0.85, 1.38), lens=24.0, roll_deg=1.6 * math.sin(f * 0.25), fstop=4.2)

    # ==========================================================================
    # SHOT 2 (f 55..102): MACRO CLOSE-UP ON PUMP LOCKED ON MAX 999 PSI!
    # ==========================================================================
    elif 55 <= f <= 102:
        set_world_mode(ctx, "room_dark")
        set_col_visible(ctx["col_room"], True)
        set_col_visible(ctx["col_brk"], True)
        set_col_visible(ctx["col_stad"], False)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], True)
        set_col_visible(ctx["col_l_stad"], False)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        if cr7: set_tree_visible(cr7["world"], False)
        ctx["hose_obj"].hide_render = False

        t = (f - 55) / 47.0
        # Pump vibrates harder & harder on the green soccer carpet!
        vib = lerp(0.005, 0.022, t)
        px = 0.05 + vib * math.sin(f * 4.5)
        py = -1.25 + vib * math.cos(f * 5.2)
        pz = 0.014 + abs(vib * 0.6 * math.sin(f * 6.0))
        if ctx["pump_root"]:
            ctx["pump_root"].location = Vector((px, py, pz))
            ctx["pump_root"].rotation_euler = Euler((math.radians(vib * 180 * math.sin(f * 4.1)), math.radians(vib * 210 * math.cos(f * 4.7)), math.radians(lerp(-6, 8, t))), "XYZ")

        # Giant blue balloon swells massively in the bokeh background behind the pump!
        r_b = lerp(1.12, 1.68, ease_in(t))
        b_root.location = Vector((0.02, 0.35, r_b + 0.01))
        b_mesh.scale = (r_b * 1.05, r_b, r_b * 0.98)
        knot.location = Vector((0.0, -r_b * 0.96, -r_b * 0.45))
        update_hose(ctx, (0.02, 0.35 - r_b * 0.94, 0.42))

        speed["world"].location = Vector((0.0, 0.15, r_b - 0.65))
        cc.pose_joint(speed, "shoulder_L", (-135, 0, 20))
        cc.pose_joint(speed, "shoulder_R", (-135, 0, -20))
        cc.set_canonical_face(speed, "sweatPanic")

        # Sparks popping from the overheating pump motor!
        for i, sp_o in enumerate(ctx["sparks"]):
            phase = ((f - 55) * 0.24 + i * 0.37) % 1.0
            if t > 0.15 and phase < 0.65:
                ang = i * 2.39996
                rad = 0.08 + phase * 0.42
                sp_o.hide_render = False
                sp_o.location = Vector((px + math.cos(ang) * rad, py - 0.08 + math.sin(ang) * 0.12, 0.18 + phase * 0.34 - 0.42 * phase * phase))
                sp_o.rotation_euler = Euler((ang, phase * 3.0, ang), "XYZ")

        # Push-in macro camera showing full yellow/black pump, glowing MAX 999 PSI dial, sparks & swelling blue balloon behind!
        cam_loc = (lerp(-0.18, -0.05, t) + 0.010 * math.sin(f * 3.7), lerp(-2.18, -1.88, t), lerp(0.36, 0.28, t))
        aim_camera(cam, cam_loc, (px, py - 0.02, 0.22), lens=38.0, roll_deg=lerp(-3.5, 3.5, t), fstop=2.6, focus_dist=(Vector((px, py - 0.10, 0.16)) - Vector(cam_loc)).length)

    # ==========================================================================
    # SHOT 3 (f 103..156): OVER-INFLATION + 0.18s PAUSE + WALL EXPLOSION INTO DAYLIGHT!
    # ==========================================================================
    elif 103 <= f <= 156:
        set_world_mode(ctx, "day_sky")
        set_col_visible(ctx["col_room"], True)
        set_col_visible(ctx["col_brk"], True)
        set_col_visible(ctx["col_stad"], False)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], True)
        set_col_visible(ctx["col_l_stad"], False)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        if cr7: set_tree_visible(cr7["world"], False)

        # f 103..133: Huge swelling inside room; f 134..138: tense creak pause; f 139..156: WALL BURST OUTWARD (-X)!
        if f <= 138:
            ctx["hose_obj"].hide_render = False
            u = ease_in(clamp01((f - 103) / 31.0))
            r_b = lerp(1.45, 2.28, u)
            tremble = 0.035 * u * math.sin(f * 3.8)
            bx = lerp(-0.15, -1.15, u) + tremble
            by = lerp(0.10, -0.15, u)
            bz = min(1.52, r_b * 0.72)
            b_root.location = Vector((bx, by, bz))
            # Balloon squishes flat against ceiling & left wall as pressure peaks!
            b_mesh.scale = (r_b * 0.94, r_b * 1.06, min(1.48, r_b * 0.88))
            knot.location = Vector((r_b * 0.70, -0.65, -0.75))
            update_hose(ctx, (bx + r_b * 0.65, by - 0.60, bz - 0.65))

            # Speed's hilarious squished face pressed right up inside the blue latex!
            speed["world"].location = Vector((bx + 0.35, by - 0.42, bz - 0.72))
            speed["world"].rotation_euler = Euler((0, math.radians(-10), math.radians(-24)), "XYZ")
            cc.pose_joint(speed, "shoulder_L", (-145, 0, 38))
            cc.pose_joint(speed, "shoulder_R", (-145, 0, -38))
            cc.pose_joint(speed, "hip_L", (-32, 0, 18))
            cc.pose_joint(speed, "hip_R", (-32, 0, -18))
            cc.set_canonical_face(speed, "hollowShock" if f >= 122 else "terror")

            # Wall cracks slightly during tense pause (f 134..138)!
            if f >= 133:
                crack = (f - 132) / 6.0
                for ch in ctx["brk_chunks"]:
                    ch["obj"].location = ch["loc0"] + Vector((-0.09 * crack, 0, 0))
                    ch["obj"].rotation_euler = Euler((ch["rot0"].x + 0.05 * crack, ch["rot0"].y - 0.06 * crack, ch["rot0"].z), "XYZ")

            cam_loc = (lerp(1.55, 1.95, u), lerp(-2.25, -1.75, u), lerp(1.18, 1.05, u))
            aim_camera(cam, cam_loc, (bx - 0.45, by, 1.32), lens=24.0, roll_deg=lerp(-8.0, 6.0, u), fstop=3.5)

        else:
            # BOOM!! f 139..156: Wall shatters outward into sunlit yard & balloon rockets out (-X)!
            dt = (f - 138) / 18.0
            t_sec = (f - 138) / 30.0
            # Brief impact flash + chromatic spike right on burst!
            if f in (139, 140):
                comp["lens"].inputs["Dispersion"].default_value = 0.030
                scene.view_settings.exposure = 0.48
            else:
                comp["lens"].inputs["Dispersion"].default_value = lerp(0.022, 0.004, dt)

            for ch in ctx["brk_chunks"]:
                ch["obj"].location = ch["loc0"] + ch["vel"] * t_sec + Vector((0, 0, -4.9 * t_sec * t_sec))
                ch["obj"].rotation_euler = Euler((
                    ch["rot0"].x + ch["ang"].x * t_sec,
                    ch["rot0"].y + ch["ang"].y * t_sec,
                    ch["rot0"].z + ch["ang"].z * t_sec,
                ), "XYZ")

            # Balloon bursts right through the shattered wall into sunny sky (stays HUGE & dramatic through f=144!)
            bx = lerp(-1.45, -7.8, ease_in(dt) * 0.55 + dt * 0.45)
            by = lerp(-0.15, -0.45, dt)
            bz = lerp(1.42, 2.75, dt)
            b_root.location = Vector((bx, by, bz))
            b_mesh.scale = (1.58, 1.14, 1.14)
            knot.location = Vector((1.4, 0, 0))

            speed["world"].location = Vector((bx + 0.10, by - 0.10, bz - 0.62))
            speed["world"].rotation_euler = Euler((math.radians(dt * 95), math.radians(-dt * 185), math.radians(-24)), "XYZ")
            cc.pose_joint(speed, "shoulder_L", (-130, 0, 32))
            cc.pose_joint(speed, "shoulder_R", (-130, 0, -32))
            cc.pose_joint(speed, "hip_L", (-68, 0, 12))
            cc.pose_joint(speed, "hip_R", (-68, 0, -12))
            cc.pose_joint(speed, "knee_L", (85, 0, 0))
            cc.pose_joint(speed, "knee_R", (85, 0, 0))
            cc.set_canonical_face(speed, "speedBark")

            # Exponential blast camera shake!
            shk = 0.22 * math.exp(-(f - 139) / 4.5)
            cam_loc = (1.85 + shk * math.sin(f * 3.1), -1.68 + shk * math.cos(f * 2.7), 1.15 + shk * math.sin(f * 4.2))
            aim_camera(cam, cam_loc, (lerp(-2.5, -5.2, dt), -0.25, lerp(1.45, 2.05, dt)), lens=24.0, roll_deg=lerp(7.0, 2.0, dt), fstop=4.0)

    # ==========================================================================
    # SHOT 4 (f 157..210): SUNLIT SOCCER STADIUM — Balloon Bounces Onto Penalty Spot!
    # ==========================================================================
    elif 157 <= f <= 210:
        set_world_mode(ctx, "day_sky")
        set_col_visible(ctx["col_room"], False)
        set_col_visible(ctx["col_brk"], False)
        set_col_visible(ctx["col_stad"], True)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], False)
        set_col_visible(ctx["col_l_stad"], True)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        if cr7: set_tree_visible(cr7["world"], False)

        r_b = 1.08
        # Parabolic 2-bounce arc landing dead-center on the Penalty Spot (0, 0, r_b)!
        # Bounce 1 at f=169 (x=-3.2), Bounce 2 at f=188 (x=-0.95), rolls to stop at (0,0) by f=205
        if f <= 169:
            u = (f - 157) / 12.0
            bx = lerp(-7.8, -3.2, u)
            by = lerp(1.8, 0.35, u)
            bz = lerp(5.4, r_b, u * u)
            sq_z = 0.70 if f == 169 else (0.84 if f == 168 else 1.08)
        elif f <= 188:
            u = (f - 169) / 19.0
            bx = lerp(-3.2, -0.95, u)
            by = lerp(0.35, 0.08, u)
            bz = r_b + 2.45 * 4.0 * u * (1.0 - u)
            sq_z = 0.74 if f in (170, 188) else (1.14 if 0.25 < u < 0.75 else 0.90)
        else:
            u = ease_out((f - 188) / 22.0)
            bx = lerp(-0.95, 0.0, u)
            by = lerp(0.08, 0.0, u)
            bz = r_b + 0.55 * 4.0 * clamp01((f - 188) / 10.0) * (1.0 - clamp01((f - 188) / 10.0)) if f <= 198 else r_b
            sq_z = 1.0 + 0.08 * math.sin((f - 188) * 0.75) * math.exp(-(f - 188) / 8.0)

        sq_xy = 1.0 / math.sqrt(max(0.5, sq_z))
        b_root.location = Vector((bx, by, max(r_b * sq_z, bz)))
        b_mesh.scale = (r_b * sq_xy, r_b * sq_xy, r_b * sq_z)
        knot.location = Vector((0, 0, -r_b * 0.94))
        knot.rotation_euler = Euler((math.radians(180), 0, 0), "XYZ")

        # Turf clods kick up on Bounce 1 (f 169..182) and Bounce 2 (f 188..199)!
        for b_start, b_cx in ((169, -3.2), (188, -0.95)):
            if b_start <= f <= b_start + 12:
                dt_c = (f - b_start) / 12.0
                for i, tc_o in enumerate(ctx["turf_clods"]):
                    ang = i * 0.75 + b_start
                    rad = 0.4 + dt_c * (1.8 + (i % 4) * 0.45)
                    h = max(0.04, dt_c * 2.1 - 2.3 * dt_c * dt_c)
                    tc_o.hide_render = False
                    tc_o.location = Vector((b_cx + math.cos(ang) * rad, math.sin(ang) * rad * 0.7, h))
                    tc_o.rotation_euler = Euler((dt_c * 6.0, ang, dt_c * 4.0), "XYZ")

        # Speed tucked safely inside the balloon center during bounces (ZERO foot/head clipping on squash!)
        b_cz = max(r_b * sq_z, bz)
        if f < 194:
            rock = 32.0 * math.sin((f - 157) * 0.35)
            # Compress character vertical scale smoothly with extreme squash so limbs NEVER poke out!
            c_sc = min(1.0, sq_z * 1.12)
            speed["world"].scale = (c_sc, c_sc, c_sc)
            speed["world"].location = Vector((bx, by - 0.08, b_cz - 0.56 * c_sc))
            speed["world"].rotation_euler = Euler((math.radians(10), math.radians(rock), math.radians(-12)), "XYZ")
            cc.pose_joint(speed, "lean", (16, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-110, 0, 22))
            cc.pose_joint(speed, "shoulder_R", (-110, 0, -22))
            cc.pose_joint(speed, "fore_L", (-55, 0, 0))
            cc.pose_joint(speed, "fore_R", (-55, 0, 0))
            cc.pose_joint(speed, "hip_L", (-96, 0, 14))
            cc.pose_joint(speed, "hip_R", (-96, 0, -14))
            cc.pose_joint(speed, "knee_L", (112, 0, 0))
            cc.pose_joint(speed, "knee_R", (112, 0, 0))
            cc.set_canonical_face(speed, "sweatPanic")
        else:
            speed["world"].scale = (1.0, 1.0, 1.0)
            u_st = smoothstep((f - 194) / 16.0)
            speed["world"].location = Vector((bx, by - 0.12, r_b - 0.68))
            speed["world"].rotation_euler = Euler((0, 0, math.radians(lerp(-35, 0, u_st))), "XYZ")
            cc.pose_joint(speed, "lean", (6 * math.sin(f * 0.3), 0, 6 * math.cos(f * 0.25)))
            cc.pose_joint(speed, "shoulder_L", (-75, 0, 22))
            cc.pose_joint(speed, "shoulder_R", (-75, 0, -22))
            cc.pose_joint(speed, "hip_L", (-24, 0, 8))
            cc.pose_joint(speed, "hip_R", (-24, 0, -8))
            cc.pose_joint(speed, "knee_L", (34, 0, 0))
            cc.pose_joint(speed, "knee_R", (34, 0, 0))
            cc.set_canonical_face(speed, "surprised" if f >= 202 else "sweatPanic")

        # Tracking telephoto camera following the bounce right onto the white penalty spot!
        t = (f - 157) / 53.0
        cam_loc = (lerp(-2.5, 0.85, smoothstep(t)), lerp(-6.6, -4.7, smoothstep(t)), lerp(1.55, 1.25, smoothstep(t)))
        aim_camera(cam, cam_loc, (lerp(bx, 0.0, 0.25), lerp(by, 1.2, 0.2), lerp(b_cz, 1.10, 0.35)), lens=38.0, fstop=3.5)

    # ==========================================================================
    # SHOT 5A (f 211..243): EPIC LOW-ANGLE CONTRA-PLONGÉE REVEAL OF CR7!
    # ==========================================================================
    elif 211 <= f <= 243:
        set_world_mode(ctx, "day_sky")
        set_col_visible(ctx["col_room"], False)
        set_col_visible(ctx["col_brk"], False)
        set_col_visible(ctx["col_stad"], True)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], False)
        set_col_visible(ctx["col_l_stad"], True)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        set_tree_visible(cr7["world"], True)

        # Balloon sits cleanly on the penalty spot in foreground/behind
        b_root.location = Vector((0.0, 0.0, 1.08))
        b_mesh.scale = (1.08, 1.08, 1.08)
        speed["world"].location = Vector((0.0, -0.14, 0.30))
        cc.set_canonical_face(speed, "surprised")

        # CR7 standing tall in ICONIC FREE-KICK STANCE at (0, -3.6, 0) facing +Y (toward balloon/goal),
        # so camera is placed slightly ahead of him at (0.35, -1.65, z) looking back at his heroic front!
        # Note: viral_cr7 faces -Y when rot_z=0, so rot_z=180 faces +Y!
        t = (f - 211) / 32.0
        cr7["world"].location = Vector((0.0, -3.60, 0.0))
        cr7["world"].rotation_euler = Euler((0.0, 0.0, math.radians(180.0)), "XYZ")
        # Iconic wide-leg free-kick stance + elbows flared hands-on-hips + heroic deep breath!
        breath = math.sin(t * math.pi)
        cc.pose_joint(cr7, "lean", (-4.0 - 2.5 * breath, 0.0, 0.0))
        cc.pose_joint(cr7, "head", (4.0 - 3.0 * t, 0.0, -4.0 + 4.0 * t))
        cc.pose_joint(cr7, "hip_L", (0.0, 0.0, 14.0))
        cc.pose_joint(cr7, "hip_R", (0.0, 0.0, -14.0))
        cc.pose_joint(cr7, "shoulder_L", (-6.0, 0.0, 42.0))
        cc.pose_joint(cr7, "shoulder_R", (-6.0, 0.0, -42.0))
        cc.pose_joint(cr7, "fore_L", (-24.0, 0.0, -56.0))
        cc.pose_joint(cr7, "fore_R", (-24.0, 0.0, 56.0))
        cc.set_canonical_face(cr7, "sigmaSmirk" if f >= 230 else "stoicFocus")

        # Dramatic hero upward crane tilt showing full CR7 + stadium rim!
        u = smoothstep(t)
        cam_loc = (lerp(-0.48, 0.32, u), lerp(-1.35, -1.52, u), lerp(0.32, 1.05, u))
        aim_camera(cam, cam_loc, (0.0, -3.60, lerp(0.55, 1.28, u)), lens=32.0, roll_deg=lerp(-4.0, 2.0, u), fstop=2.4, focus_dist=(Vector((0.0, -3.60, 1.25)) - Vector(cam_loc)).length)

    # ==========================================================================
    # SHOT 5B (f 244..264): COMEDY FLIP! SPEED INSIDE BALLOON -> STARRY-EYED JOY!
    # ==========================================================================
    elif 244 <= f <= 264:
        set_world_mode(ctx, "day_sky")
        set_col_visible(ctx["col_room"], False)
        set_col_visible(ctx["col_brk"], False)
        set_col_visible(ctx["col_stad"], True)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], False)
        set_col_visible(ctx["col_l_stad"], True)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        set_tree_visible(cr7["world"], True)

        t = (f - 244) / 20.0
        b_root.location = Vector((0.0, 0.0, 1.08))
        # Cute excited wiggle bounce when Speed recognizes CR7!
        hop = 0.06 * math.sin(max(0, f - 248) * 0.9) if f >= 249 else 0.0
        b_mesh.scale = (1.08 - hop * 0.4, 1.08 - hop * 0.4, 1.08 + hop * 0.8)
        ctx["in_light"].data.energy = 48.0  # Extra bright clarity on Speed's hilarious face!

        # Position Speed cleanly INSIDE the translucent blue balloon (FULL head + dreads + hands framed!)
        speed["world"].location = Vector((0.0, -0.24, 0.42 + hop))
        speed["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        if f < 249:
            cc.set_canonical_face(speed, "hollowShock")
            cc.pose_joint(speed, "shoulder_L", (-85, 0, 20))
            cc.pose_joint(speed, "shoulder_R", (-85, 0, -20))
        elif f < 256:
            cc.set_canonical_face(speed, "starryEyed")
            cc.pose_joint(speed, "lean", (8, 0, 0))
            cc.pose_joint(speed, "head", (-6, 0, 5 * math.sin(f * 0.8)))
            cc.pose_joint(speed, "shoulder_L", (-105, 0, 16))
            cc.pose_joint(speed, "shoulder_R", (-105, 0, -16))
            cc.pose_joint(speed, "fore_L", (-24, 0, 0))
            cc.pose_joint(speed, "fore_R", (-24, 0, 0))
        else:
            cc.set_canonical_face(speed, "speedCrazyGrin")
            cc.pose_joint(speed, "lean", (10, 0, 4 * math.sin(f * 1.1)))
            cc.pose_joint(speed, "head", (-6, 0, 7 * math.sin(f * 1.1)))
            cc.pose_joint(speed, "shoulder_L", (-118, 0, 22))
            cc.pose_joint(speed, "shoulder_R", (-118, 0, -22))
            cc.pose_joint(speed, "fore_L", (-18, 0, 0))
            cc.pose_joint(speed, "fore_R", (-18, 0, 0))

        # Tight expressive close-up keeping FULL head + dreads + hands + blue balloon rim in frame!
        cam_loc = (lerp(0.16, 0.04, t), lerp(-2.95, -2.55, t), lerp(1.32, 1.38, t))
        aim_camera(cam, cam_loc, (0.0, -0.20, 1.24), lens=44.0, fstop=2.6, focus_dist=(Vector((0.0, -0.24, 1.32)) - Vector(cam_loc)).length)

    # ==========================================================================
    # SHOT 6 (f 265..312): SUPERSONIC CR7 FREE KICK + HIT-STOP + SIIIUUU!
    # ==========================================================================
    elif 265 <= f <= 312:
        set_world_mode(ctx, "day_sky")
        set_col_visible(ctx["col_room"], False)
        set_col_visible(ctx["col_brk"], False)
        set_col_visible(ctx["col_stad"], True)
        set_col_visible(ctx["col_space"], False)
        set_col_visible(ctx["col_l_room"], False)
        set_col_visible(ctx["col_l_stad"], True)
        set_col_visible(ctx["col_l_space"], False)
        set_tree_visible(speed["world"], True)
        set_tree_visible(cr7["world"], True)

        # CR7 sprints from (0, -4.4) -> plants at (-0.35, -1.15) at f=288 -> KICKS at f=292..294 -> SIIIUUU celebration f=295..312!
        if f <= 286:
            # Explosive athletic run-up!
            u = (f - 265) / 21.0
            cy = lerp(-4.45, -1.45, ease_in(u) * 0.4 + u * 0.6)
            cx = lerp(-0.15, -0.30, u)
            stride = math.sin(u * math.pi * 4.5)
            cr7["world"].location = Vector((cx, cy, abs(stride) * 0.14))
            cr7["world"].rotation_euler = Euler((0, 0, math.radians(176)), "XYZ")
            cc.pose_joint(cr7, "lean", (18, 0, -4 * stride))
            cc.pose_joint(cr7, "hip_L", (52 * stride, 0, 0))
            cc.pose_joint(cr7, "hip_R", (-52 * stride, 0, 0))
            cc.pose_joint(cr7, "knee_L", (max(0, -stride) * 65 + 15, 0, 0))
            cc.pose_joint(cr7, "knee_R", (max(0, stride) * 65 + 15, 0, 0))
            cc.pose_joint(cr7, "shoulder_L", (-48 * stride, 0, 12))
            cc.pose_joint(cr7, "shoulder_R", (48 * stride, 0, -12))
            cc.pose_joint(cr7, "fore_L", (-55, 0, 0))
            cc.pose_joint(cr7, "fore_R", (-55, 0, 0))
            cc.set_canonical_face(cr7, "stoicFocus")

            b_root.location = Vector((0.0, 0.0, 1.08))
            b_mesh.scale = (1.08, 1.08, 1.08)
            speed["world"].location = Vector((0.0, -0.14, 0.30))
            speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            cc.set_canonical_face(speed, "speedCrazyGrin")

        elif f <= 291:
            # Anticipation wind-up! Left foot planted hard, right leg cocked ALL the way back!
            u = smoothstep((f - 286) / 5.0)
            cr7["world"].location = Vector((lerp(-0.30, -0.44, u), lerp(-1.45, -1.08, u), 0.0))
            cr7["world"].rotation_euler = Euler((0, 0, math.radians(lerp(176, 165, u))), "XYZ")
            cc.pose_joint(cr7, "lean", (lerp(18, -8, u), lerp(0, -16, u), 0))
            cc.pose_joint(cr7, "hip_L", (-18, 0, 10))
            cc.pose_joint(cr7, "knee_L", (22, 0, 0))
            cc.pose_joint(cr7, "hip_R", (lerp(20, 74, u), 0, -10))
            cc.pose_joint(cr7, "knee_R", (lerp(30, 82, u), 0, 0))
            cc.pose_joint(cr7, "shoulder_L", (-45, 0, 58))
            cc.pose_joint(cr7, "shoulder_R", (32, 0, -25))
            cc.set_canonical_face(cr7, "angryFrown")

            b_root.location = Vector((0.0, 0.0, 1.08))
            b_mesh.scale = (1.08, 1.08, 1.08)
            speed["world"].location = Vector((0.0, -0.14, 0.30))
            cc.pose_joint(speed, "shoulder_L", (-140, 0, 32))
            cc.pose_joint(speed, "shoulder_R", (-140, 0, -32))
            cc.set_canonical_face(speed, "speedSiuuu")

        elif f <= 294:
            # 3-FRAME HIT-STOP + IMPACT FRAMES! Boot SMASHES balloon with extreme concave squash!
            cr7["world"].location = Vector((-0.44, -1.02, 0.04))
            cr7["world"].rotation_euler = Euler((0, 0, math.radians(174)), "XYZ")
            cc.pose_joint(cr7, "lean", (14, -18, 0))
            cc.pose_joint(cr7, "hip_L", (14, 0, 12))
            cc.pose_joint(cr7, "hip_R", (-74, 0, -6))
            cc.pose_joint(cr7, "knee_R", (8, 0, 0))
            cc.pose_joint(cr7, "shoulder_L", (38, 0, 55))
            cc.pose_joint(cr7, "shoulder_R", (-65, 0, -28))
            cc.set_canonical_face(cr7, "sigmaSmirk")

            # Extreme concave kick squash!
            b_root.location = Vector((0.04, 0.32, 1.15))
            b_mesh.scale = (1.42, 0.56, 1.38)
            speed["world"].location = Vector((0.04, 0.25, 0.42))
            cc.pose_joint(speed, "shoulder_L", (-155, 0, 42))
            cc.pose_joint(speed, "shoulder_R", (-155, 0, -42))
            cc.set_canonical_face(speed, "speedSiuuu")

            # Glowing Golden Shockwave Ring centered RIGHT on CR7's boot impact point!
            u_imp = (f - 291) / 3.0
            ctx["shock_ring"].hide_render = False
            ctx["shock_ring"].location = Vector((0.0, -0.25, 1.02))
            ctx["shock_ring"].rotation_euler = Euler((math.radians(74), 0, 0), "XYZ")
            sr_s = lerp(0.55, 1.65, u_imp)
            ctx["shock_ring"].scale = (sr_s, sr_s, sr_s)
            comp["lens"].inputs["Dispersion"].default_value = 0.028
            comp["glare"].inputs["Strength"].default_value = 0.65
            if f in (292, 293):
                scene.view_settings.exposure = 0.36

            # Turf burst particles from the kick!
            for i, tc_o in enumerate(ctx["turf_clods"]):
                ang = i * 0.65
                rad = 0.35 + u_imp * (1.2 + (i % 4) * 0.45)
                tc_o.hide_render = False
                tc_o.location = Vector((math.cos(ang) * rad, -0.4 + math.sin(ang) * rad, 0.15 + u_imp * (0.8 + (i % 3) * 0.5)))

        else:
            # LIFTOFF (f 295..312): Balloon rockets diagonally into the stratosphere + CR7 SIIIUUU celebration!
            u = (f - 294) / 18.0
            bx = lerp(0.05, 3.8, u)
            by = lerp(0.45, 34.0, u * u * 0.5 + u * 0.5)
            bz = lerp(1.25, 22.5, u * 0.85 + u * u * 0.15)
            b_root.location = Vector((bx, by, bz))
            b_root.rotation_euler = Euler((math.radians(-32), 0, math.radians(-6)), "XYZ")
            b_mesh.scale = (0.86, 1.52, 0.86)  # supersonic stretch!
            speed["world"].location = Vector((bx, by, bz - 0.55))
            speed["world"].rotation_euler = Euler((math.radians(-32), 0, 0), "XYZ")
            cc.set_canonical_face(speed, "speedSiuuu")

            # Sleek thin Mach air rings & tapered speed streaks trailing tightly behind the balloon!
            for i, mr in enumerate(ctx["mach_rings"]):
                frac = clamp01(u - i * 0.08)
                if frac > 0.01:
                    mr.hide_render = False
                    mr.location = Vector((lerp(0.05, bx, 0.85 - i * 0.16), lerp(0.45, by, 0.85 - i * 0.16), lerp(1.25, bz, 0.85 - i * 0.16)))
                    mr.rotation_euler = Euler((math.radians(58), 0, math.radians(-6)), "XYZ")
                    sc = 0.85 + i * 0.25 + u * 0.55
                    mr.scale = (sc, sc, sc)
            for i, st in enumerate(ctx["speed_streaks"]):
                ang = i * (math.pi * 2.0 / 8.0)
                st.hide_render = False
                st.location = Vector((bx + math.cos(ang) * 0.65 - 0.10, by - 1.8, bz - 1.1 + math.sin(ang) * 0.65))
                st.rotation_euler = Euler((math.radians(-58), 0, math.radians(-6)), "XYZ")

            # CR7 leaps into his iconic mid-air "SIIIUUU!" spread-arms spin celebration!
            u_cel = smoothstep(clamp01((f - 294) / 14.0))
            jump_z = 0.72 * 4.0 * u_cel * (1.0 - u_cel)
            cr7["world"].location = Vector((-0.35, -0.85, jump_z))
            cr7["world"].rotation_euler = Euler((0, 0, math.radians(lerp(174, 345, u_cel))), "XYZ")
            cc.pose_joint(cr7, "lean", (-10 * u_cel, 0, 0))
            cc.pose_joint(cr7, "shoulder_L", (14, 0, lerp(30, 72, u_cel)))
            cc.pose_joint(cr7, "shoulder_R", (14, 0, lerp(-30, -72, u_cel)))
            cc.pose_joint(cr7, "hip_L", (0, 0, lerp(10, 22, u_cel)))
            cc.pose_joint(cr7, "hip_R", (0, 0, lerp(-10, -22, u_cel)))
            cc.set_canonical_face(cr7, "bigHappy")

            comp["lens"].inputs["Dispersion"].default_value = lerp(0.022, 0.004, u)

        # Dynamic action camera keeping BOTH CR7 & giant blue balloon cleanly in frame on run-up, impact AND SIIIUUU!
        if f <= 291:
            u_c = (f - 265) / 26.0
            cam_loc = (lerp(4.05, 3.65, u_c), lerp(-3.65, -2.55, u_c), lerp(1.08, 0.96, u_c))
            aim_camera(cam, cam_loc, (lerp(-0.20, -0.18, u_c), lerp(-1.55, -0.45, u_c), 1.05), lens=26.0, roll_deg=-3.5, fstop=3.8)
        elif f <= 294:
            shk = 0.16 * math.exp(-(f - 292) / 3.5)
            cam_loc = (3.65 + shk * math.sin(f * 3.9), -2.55, 0.96 + shk * math.cos(f * 4.4))
            aim_camera(cam, cam_loc, (-0.18, -0.25, 1.05), lens=25.0, roll_deg=-5.0, fstop=4.0)
        else:
            u_c = ease_out((f - 294) / 18.0)
            shk = 0.14 * math.exp(-(f - 294) / 4.0)
            cam_loc = (lerp(3.65, 3.15, u_c) + shk * math.sin(f * 3.9), lerp(-2.55, -4.15, u_c), lerp(0.96, 1.15, u_c) + shk * math.cos(f * 4.4))
            aim_camera(cam, cam_loc, (lerp(-0.15, 0.25, u_c), lerp(0.0, 4.2, u_c), lerp(1.05, 3.15, u_c)), lens=24.0, roll_deg=lerp(-4.0, 2.5, u_c), fstop=4.5)

    # ==========================================================================
    # SHOT 7 (f 313..378 — 2.20 s HELD FINAL REACTION CLOSE-UP!): SPEED IN ORBIT!
    # ==========================================================================
    else:
        set_world_mode(ctx, "space")
        set_col_visible(ctx["col_room"], False)
        set_col_visible(ctx["col_brk"], False)
        set_col_visible(ctx["col_stad"], False)
        set_col_visible(ctx["col_space"], True)
        set_col_visible(ctx["col_l_room"], False)
        set_col_visible(ctx["col_l_stad"], False)
        set_col_visible(ctx["col_l_space"], True)
        set_tree_visible(speed["world"], True)
        if cr7: set_tree_visible(cr7["world"], False)

        t = (f - 313) / 65.0
        # Planet Earth & clouds slowly rotate below in low orbit!
        ctx["earth_obj"].rotation_euler = Euler((math.radians(16), math.radians(-12), math.radians(28 + t * 8.0)), "XYZ")
        ctx["clouds_obj"].rotation_euler = Euler((math.radians(16), math.radians(-12), math.radians(32 + t * 11.5)), "XYZ")

        # Giant translucent blue balloon floats gracefully in zero-gravity!
        drift_x = 0.08 * math.sin(t * math.pi * 1.4)
        drift_z = 1.05 + 0.14 * math.sin(t * math.pi * 1.6)
        b_root.location = Vector((drift_x, 0.0, drift_z))
        b_mesh.scale = (1.12, 1.12, 1.12)
        knot.location = Vector((0.38, -0.15, -1.04))
        knot.rotation_euler = Euler((math.radians(165), math.radians(20), 0), "XYZ")
        ctx["in_light"].data.energy = 52.0  # Luminous clear Speed face in orbit!

        # Speed floats blissfully in zero-G cleanly INSIDE the full blue balloon, mini "SIIIUUU!" pose, beaming at camera!
        speed["world"].location = Vector((drift_x, -0.22, drift_z - 0.66 + 0.04 * math.sin(t * math.pi * 2.2)))
        speed["world"].rotation_euler = Euler((math.radians(-6 + 4 * math.sin(t * math.pi * 2.0)), math.radians(6 * math.cos(t * math.pi * 1.5)), math.radians(-4 + 8 * math.sin(t * math.pi * 1.2))), "XYZ")
        cc.pose_joint(speed, "lean", (-4 + 3 * math.sin(t * math.pi * 3.0), 0, 0))
        cc.pose_joint(speed, "head", (-6 + 5 * math.sin(t * math.pi * 2.6), 0, 6 * math.sin(t * math.pi * 1.8)))
        # Arms joyfully spread wide in mini zero-G "SIIIUUU!" victory pose!
        cc.pose_joint(speed, "shoulder_L", (-18, 0, 52 + 8 * math.sin(t * math.pi * 2.5)))
        cc.pose_joint(speed, "shoulder_R", (-18, 0, -52 - 8 * math.sin(t * math.pi * 2.5)))
        cc.pose_joint(speed, "fore_L", (-22, 0, 0))
        cc.pose_joint(speed, "fore_R", (-22, 0, 0))
        cc.pose_joint(speed, "hip_L", (-18 + 6 * math.sin(t * math.pi * 2.0), 0, 12))
        cc.pose_joint(speed, "hip_R", (-18 - 6 * math.sin(t * math.pi * 2.0), 0, -12))
        cc.pose_joint(speed, "knee_L", (34, 0, 0))
        cc.pose_joint(speed, "knee_R", (34, 0, 0))

        # Expression progression held cleanly on pure unhinged joy!
        if f < 326:
            cc.set_canonical_face(speed, "amazed")
        elif f < 350:
            cc.set_canonical_face(speed, "speedSiuuu")
        else:
            cc.set_canonical_face(speed, "speedCrazyGrin")

        # Boost dreads gentle zero-G floating sway
        for m in ctx["speed_hair"]:
            m.height = 0.085

        # Majestic orbital hero framing showing FULL blue balloon + beaming Speed + curved glowing Planet Earth below!
        cam_loc = (lerp(-0.55, 0.45, smoothstep(t)), lerp(-4.25, -3.95, smoothstep(t)), lerp(1.55, 1.62, smoothstep(t)))
        aim_camera(cam, cam_loc, (drift_x * 0.4, 0.0, drift_z - 0.12), lens=36.0, roll_deg=lerp(-3.0, 2.5, t), fstop=3.2, focus_dist=(Vector((drift_x, -0.22, drift_z)) - Vector(cam_loc)).length)


def stitch_board_sheet(frame_paths, out_sheet: Path):
    """Stitch all board PNGs into ONE labeled contact sheet via PowerShell .NET System.Drawing (token economy!)."""
    ps_script = PROJ_DIR / "_stitch_board.ps1"
    paths_str = ",".join(f"'{str(p)}'" for p in frame_paths)
    ps_code = f"""Add-Type -AssemblyName System.Drawing
$files = @({paths_str})
$cols = 7
$rows = [Math]::Ceiling($files.Count / $cols)
$tw = 270; $th = 480
$bmp = New-Object System.Drawing.Bitmap ($cols * $tw), ($rows * $th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(255, 16, 18, 24))
$font = New-Object System.Drawing.Font "Consolas", 18, ([System.Drawing.FontStyle]::Bold)
$brBg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(195, 0, 0, 0))
$brTxt = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 230, 80))
for ($i = 0; $i -lt $files.Count; $i++) {{
    $c = $i % $cols
    $r = [Math]::Floor($i / $cols)
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $g.DrawImage($img, $c * $tw, $r * $th, $tw, $th)
    $img.Dispose()
    $lbl = [System.IO.Path]::GetFileNameWithoutExtension($files[$i])
    $g.FillRectangle($brBg, $c * $tw + 6, $r * $th + 6, 128, 30)
    $g.DrawString($lbl, $font, $brTxt, ($c * $tw + 12), ($r * $th + 8))
}}
$g.Dispose()
$bmp.Save('{str(out_sheet)}', [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"""
    ps_script.write_text(ps_code, encoding="utf-8")
    subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)], check=True)
    print(f"[sheet] Saved {out_sheet}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    ap.add_argument("--seg", choices=("all", "room", "stadium", "space"), default="all")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--stitch", action="store_true")
    args = ap.parse_args(argv)

    if args.stitch:
        all_board = [BOARD_DIR / f"f{f:03d}.png" for f in BOARD_FRAMES if (BOARD_DIR / f"f{f:03d}.png").exists()]
        if all_board:
            stitch_board_sheet(all_board, PROJ_DIR / "board_sheet.png")
        return

    seg_ranges = {"room": (1, 156), "stadium": (157, 312), "space": (313, TOTAL_FRAMES), "all": (1, TOTAL_FRAMES)}
    s_lo, s_hi = seg_ranges[args.seg]

    ctx = build_master_scene(seg=args.seg)
    scene = bpy.context.scene

    if args.mode == "board":
        BOARD_DIR.mkdir(parents=True, exist_ok=True)
        scene.render.resolution_x = 432
        scene.render.resolution_y = 768
        scene.cycles.samples = args.samples if args.samples > 0 else 18
        scene.render.use_motion_blur = False

        if args.frames:
            flist = [int(x) for x in args.frames.split(",") if x.strip()]
        else:
            flist = [f for f in BOARD_FRAMES if s_lo <= f <= s_hi]
        for f in flist:
            apply_frame(ctx, f)
            out_p = BOARD_DIR / f"f{f:03d}.png"
            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            print(f"[board] Rendered f{f:03d}", flush=True)

        all_board = [BOARD_DIR / f"f{f:03d}.png" for f in BOARD_FRAMES if (BOARD_DIR / f"f{f:03d}.png").exists()]
        if all_board:
            stitch_board_sheet(all_board, PROJ_DIR / "board_sheet.png")
    else:
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)
        scene.render.resolution_x = 1080
        scene.render.resolution_y = 1920
        scene.cycles.samples = args.samples if args.samples > 0 else 26
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.42

        if args.frames:
            flist = [int(x) for x in args.frames.split(",") if x.strip()]
        else:
            st = max(args.start, s_lo)
            en = min(args.end, s_hi)
            flist = list(range(st, en + 1))
        for f in flist:
            out_p = FRAMES_DIR / f"frame_{f:04d}.png"
            is_cut_or_hitstop = f in (1, 55, 103, 139, 157, 211, 244, 265, 292, 293, 294, 313)
            scene.render.use_motion_blur = (not is_cut_or_hitstop)
            apply_frame(ctx, f)
            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            if f % 15 == 0 or f == flist[-1]:
                print(f"[render] Frame {f}/{flist[-1]} done", flush=True)


if __name__ == "__main__":
    main()
