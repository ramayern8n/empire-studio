"""Empire Studios Funny Remix — 'Speed's Giant SIUUU Foam Cup' (`speed_foam_cups`)
Full 378-frame (12.60 s @ 30 fps) Empire Cinema 2.5 (Blender 5.2 Cycles OptiX) Animation!

Shots:
  S1 (1..63)     Faithful match to hook-2.mp4 (overhead 3 foam cups -> pull back to Speed's deadpan side-eye)
  S2 (64..129)   Speed sweeps tray, slams MASSIVE XL #7 Mega Foam Mug + hoists Red Turbo Leaf Blower on MAX!
  S3 (130..186)  Macro on Mega Mug: blower wind streaks carve huge vibrating cocoa mouth + bulging googly eyes!
  S4 (187..210)  Tight close-up on hyped Speed (starryEyed -> speedSiuuu, dreads whipping) ready for SIUUU!
  S5 (211..228)  0.18 s DEAD SILENCE -> extreme macro: foam mouth sucks air in + giant googly eyes lock onto Speed!
  S6 (229..306)  CLIMAX: 3-frame hit-stop + golden Mach rings + colossal foam cannon blasts Speed into the fridge!
  S7 (307..378)  HELD 2.40 s FINAL REACTION: Speed plastered on fridge drenched in foam + 2 googly eyes on forehead!

Usage:
  blender --background --python animate_foam_cups.py -- --mode board
  blender --background --python animate_foam_cups.py -- --mode board --frames 14,52,236,368
  blender --background --python animate_foam_cups.py -- --mode render --start 1 --end 378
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
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_foam_cups"
TEX_DIR = PROJ_DIR / "textures"
FRAMES_DIR = PROJ_DIR / "frames"
BOARD_DIR = PROJ_DIR / "board"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

TOTAL_FRAMES = 378  # 12.60 s @ 30 fps (+ 5.55 s hook-2.mp4 = 18.15 s Short!)
BOARD_FRAMES = [14, 52, 84, 118, 150, 178, 200, 222, 236, 276, 328, 368]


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


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def set_tree_visible(root_obj, visible: bool):
    if not root_obj:
        return
    root_obj.hide_render = not visible
    root_obj.hide_viewport = not visible
    for ch in root_obj.children_recursive:
        ch.hide_render = not visible
        ch.hide_viewport = not visible


# ==============================================================================
# CINEMA 2.5 PRO MATERIALS: CREAMY FOAM, RICH COCOA, GOOGLY EYES, VFX
# ==============================================================================
def make_foam_mat(name="Hero_CreamFoam"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#fcf9f2")
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.55
        bsdf.inputs["Subsurface Scale"].default_value = 0.018
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    # Fine micro-bubble foam bump
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vn = nt.nodes.new("ShaderNodeTexVoronoi")
    vn.inputs["Scale"].default_value = 95.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], vn.inputs["Vector"])
    nt.links.new(vn.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_solid_mat(name, hex_col, roughness=0.2, metallic=0.0, coat=0.0, emit=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    lin = ed.hex_to_linear(hex_col)
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emit > 0.0:
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat


def make_emissive_alpha_mat(name: str, hex_col: str, strength: float = 9.0, alpha: float = 0.65):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    em.inputs["Color"].default_value = ed.hex_to_linear(hex_col)
    em.inputs["Strength"].default_value = strength
    mx.inputs["Fac"].default_value = alpha
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_clear_dome_mat():
    mat = bpy.data.materials.new("Googly_ClearPlastic")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.49
    nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_image_mat(name, img_path: Path, roughness=0.20, coat=0.65):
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
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def override_prop_color(root_obj, hex_col: str, rim_hex: str = "#f5f5f5", metallic_rim: float = 0.0):
    m_body = make_solid_mat(f"Ceramic_{hex_col}", hex_col, roughness=0.12, coat=0.85)
    m_rim = make_solid_mat(f"Rim_{rim_hex}", rim_hex, roughness=0.14, metallic=metallic_rim, coat=0.75)
    for ch in root_obj.children_recursive:
        if ch.type == "MESH" and ch.data:
            for p in ch.data.polygons:
                p.use_smooth = True
            nm = ch.name.lower()
            ch.data.materials.clear()
            if "rim" in nm:
                ch.data.materials.append(m_rim)
            else:
                ch.data.materials.append(m_body)


def build_googly_eye(name: str, radius: float, col, mat_white, mat_black, mat_clear, parent=None, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    """Build a crisp physical googly eye (white base disc + movable shiny black pupil + clear dome)."""
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)
    if parent:
        root.parent = parent
    root.location = Vector(loc)
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    # White backing disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=radius, depth=radius * 0.24, location=(0, 0, 0))
    back = bpy.context.active_object
    back.name = f"{name}_Back"
    for p in back.data.polygons:
        p.use_smooth = True
    back.data.materials.append(mat_white)
    link_to(back, col)
    back.parent = root

    # Movable glossy black pupil sitting cleanly above backing (+Z local)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius * 0.56, depth=radius * 0.14, location=(0, 0, radius * 0.16))
    pupil = bpy.context.active_object
    pupil.name = f"{name}_Pupil"
    for p in pupil.data.polygons:
        p.use_smooth = True
    pupil.data.materials.append(mat_black)
    link_to(pupil, col)
    pupil.parent = root

    # Clear plastic shiny hemisphere dome over pupil
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=radius * 1.02, location=(0, 0, radius * 0.08))
    dome = bpy.context.active_object
    dome.name = f"{name}_Dome"
    dome.scale = (1.0, 1.0, 0.42)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in dome.data.polygons:
        p.use_smooth = True
    dome.data.materials.append(mat_clear)
    dome.visible_shadow = False
    link_to(dome, col)
    dome.parent = root

    return {"root": root, "pupil": pupil, "radius": radius}


def build_foam_cup_assembly(
    name: str,
    col,
    cup_hex: str,
    scale: float,
    loc,
    mat_foam,
    mat_cocoa,
    mat_white,
    mat_black,
    mat_clear,
    is_mega: bool = False,
):
    """Build a complete foam cup with Sculta mug, lush foam dome, animated cocoa O-mouth, and 2 googly eyes!"""
    root = bpy.data.objects.new(f"{name}_Root", None)
    col.objects.link(root)
    root.location = Vector(loc)

    # Sculta ceramic mug
    mug = sp.load_prop("prop_foam_cup", col, location=(0, 0, 0), rot_z_deg=0.0, scale=scale, instance_name=f"{name}_Mug")
    mug.parent = root
    if is_mega:
        override_prop_color(mug, "#b8121e", rim_hex="#eab836", metallic_rim=0.88)
        # Add clean cylindrical Portugal #7 SIUUU MAX wrap decal (+3.5 mm outside outer taper -> zero Z-fighting!)
        bpy.ops.mesh.primitive_cone_add(
            vertices=48,
            radius1=0.0475 * scale,
            radius2=0.0568 * scale,
            depth=0.088 * scale,
            end_fill_type="NOTHING",
            location=(0, 0, 0.062 * scale),
        )
        wrap = bpy.context.active_object
        wrap.name = f"{name}_WrapDecal"
        wrap.rotation_euler = Euler((0, 0, math.radians(-90.0)), "XYZ")
        for p in wrap.data.polygons:
            p.use_smooth = True
        wrap.data.materials.append(make_image_mat("MegaMug_Portugal7Wrap", TEX_DIR / "mega_mug_wrap.png", roughness=0.14, coat=0.85))
        link_to(wrap, col)
        wrap.parent = root
    else:
        override_prop_color(mug, cup_hex, rim_hex="#f6f6f6", metallic_rim=0.0)

    # Main creamy foam dome sitting proudly on top of mug rim
    dome_z = 0.114 * scale
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=22, radius=0.056 * scale, location=(0, 0, dome_z))
    foam_dome = bpy.context.active_object
    foam_dome.name = f"{name}_FoamDome"
    foam_dome.scale = (1.02, 1.02, 0.42 if not is_mega else 0.56)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in foam_dome.data.polygons:
        p.use_smooth = True
    foam_dome.data.materials.append(mat_foam)
    link_to(foam_dome, col)
    foam_dome.parent = root

    # Extra lush overflowing foam puffs around the Mega Mug rim (LOCAL to foam_dome -> Z near 0!)
    puffs = []
    if is_mega:
        rng = random.Random(77)
        for i in range(14):
            ang = (i / 14.0) * math.tau
            rad = 0.046 * scale * rng.uniform(0.88, 1.04)
            px = math.cos(ang) * rad
            py = math.sin(ang) * rad
            pz = rng.uniform(-0.004, 0.007) * scale
            bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.017 * scale * rng.uniform(0.85, 1.18), location=(px, py, pz))
            pf = bpy.context.active_object
            pf.name = f"{name}_Puff_{i:02d}"
            for p in pf.data.polygons:
                p.use_smooth = True
            pf.data.materials.append(mat_foam)
            link_to(pf, col)
            pf.parent = foam_dome
            puffs.append(pf)

    # Animated "O" Mouth Assembly (sits cleanly ABOVE foam dome surface -> ZERO clipping / ZERO Z-fighting!)
    mouth_root = bpy.data.objects.new(f"{name}_MouthRoot", None)
    col.objects.link(mouth_root)
    mouth_root.parent = foam_dome
    if is_mega:
        mouth_root.location = Vector((0.0, -0.020 * scale, 0.0315 * scale))
        mouth_root.rotation_euler = Euler((math.radians(22.0), 0.0, 0.0), "XYZ")
    else:
        mouth_root.location = Vector((0.0, -0.014 * scale, 0.0242 * scale))
        mouth_root.rotation_euler = Euler((math.radians(12.0), 0.0, 0.0), "XYZ")

    # Raised creamy foam lip torus around the mouth cavity
    m_rad = 0.0155 * scale
    bpy.ops.mesh.primitive_torus_add(
        major_radius=m_rad,
        minor_radius=m_rad * 0.28,
        major_segments=32,
        minor_segments=14,
        location=(0, 0, 0.0015 * scale),
    )
    lip = bpy.context.active_object
    lip.name = f"{name}_MouthLip"
    for p in lip.data.polygons:
        p.use_smooth = True
    lip.data.materials.append(mat_foam)
    link_to(lip, col)
    lip.parent = mouth_root

    # Glossy deep rich brown cocoa inner hole (sits inside lip ring, slightly recessed below lip crest)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=m_rad * 0.92, depth=0.004 * scale, location=(0, 0, 0.0005 * scale))
    cocoa = bpy.context.active_object
    cocoa.name = f"{name}_CocoaMouth"
    for p in cocoa.data.polygons:
        p.use_smooth = True
    cocoa.data.materials.append(mat_cocoa)
    link_to(cocoa, col)
    cocoa.parent = mouth_root

    # Inner dark espresso core center for extra 3D depth inside the open O-mouth!
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=m_rad * 0.56, depth=0.002 * scale, location=(0, 0, 0.0024 * scale))
    core = bpy.context.active_object
    core.name = f"{name}_CocoaDeep"
    for p in core.data.polygons:
        p.use_smooth = True
    core.data.materials.append(make_solid_mat(f"{name}_DeepEspresso", "#2a1408", roughness=0.08, coat=0.9))
    link_to(core, col)
    core.parent = mouth_root

    # Two expressive Googly Eyes perched cleanly ABOVE the foam dome surface so they POP clearly!
    eye_r = (0.0095 if not is_mega else 0.0145) * scale
    if is_mega:
        eye_l = build_googly_eye(f"{name}_EyeL", eye_r, col, mat_white, mat_black, mat_clear, parent=foam_dome, loc=(-0.021 * scale, 0.014 * scale, 0.0345 * scale), rot_deg=(16, -14, 0))
        eye_r_obj = build_googly_eye(f"{name}_EyeR", eye_r, col, mat_white, mat_black, mat_clear, parent=foam_dome, loc=(0.021 * scale, 0.014 * scale, 0.0345 * scale), rot_deg=(16, 14, 0))
    else:
        eye_l = build_googly_eye(f"{name}_EyeL", eye_r, col, mat_white, mat_black, mat_clear, parent=foam_dome, loc=(-0.018 * scale, 0.014 * scale, 0.0260 * scale), rot_deg=(8, -10, 0))
        eye_r_obj = build_googly_eye(f"{name}_EyeR", eye_r, col, mat_white, mat_black, mat_clear, parent=foam_dome, loc=(0.018 * scale, 0.014 * scale, 0.0260 * scale), rot_deg=(8, 10, 0))

    return {
        "root": root,
        "mug": mug,
        "foam": foam_dome,
        "mouth": mouth_root,
        "eye_l": eye_l,
        "eye_r": eye_r_obj,
        "scale": scale,
    }


def set_cup_mouth(cup: dict, open_amt: float, tall: float = 1.15):
    """Scale cup mouth cleanly from closed dimple (0.0) to gaping cavernous O-mouth (1.0..1.85)."""
    sx = max(0.08, open_amt)
    sy = max(0.08, open_amt * tall)
    cup["mouth"].scale = (sx, sy, 1.0)


def set_eye_look(eye: dict, dx: float, dy: float):
    """Move googly eye pupil inside its clear plastic housing (dx, dy in [-1..+1])."""
    max_off = eye["radius"] * 0.34
    eye["pupil"].location = Vector((dx * max_off, dy * max_off, eye["radius"] * 0.16))


# ==============================================================================
# BUILD MASTER SCENE
# ==============================================================================
def build_master_scene(is_board: bool = True):
    ed.clear_scene()
    if is_board:
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=-0.12, look="AgX - Punchy", motion_blur=False)
    else:
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=20, exposure=-0.12, look="AgX - Punchy", motion_blur=False, shutter=0.45)
        bpy.context.scene.cycles.adaptive_threshold = 0.04
        bpy.context.scene.cycles.max_bounces = 5
        bpy.context.scene.cycles.diffuse_bounces = 2
        bpy.context.scene.cycles.glossy_bounces = 2
        bpy.context.scene.cycles.transmission_bounces = 4

    comp = ed.setup_cinema_compositor(bloom_threshold=1.18, bloom_strength=0.36, bloom_size=0.62, chroma_disp=0.003)
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=35.0, bg_visible=True)

    # 1. Append permanent photorealistic Festive Kitchen set!
    col_set = append_collection(ed.SETS_DIR / "festive_kitchen.blend", "Set_FestiveKitchen")
    platter_obj = bpy.data.objects.get("FK_WhitePlatter")

    # Warm balanced cinematic kitchen lighting (crisp highlights on white foam, rich Portugal crimson jersey!)
    ed.add_area_light("L_WindowKey", (-2.75, -0.35, 1.85), (0.0, 0.35, 1.05), energy=220, size=1.4, size_y=1.1, color=(1.0, 0.96, 0.88))
    ed.add_area_light("L_OverheadWarm", (0.0, -0.10, 2.15), (0.0, 0.0, 0.85), energy=95, size=0.85, color=(1.0, 0.92, 0.78))
    ed.add_area_light("L_FrontFill", (1.35, -1.55, 1.55), (0.0, 0.55, 1.15), energy=85, size=1.3, color=(0.90, 0.95, 1.0))
    ed.add_area_light("L_FridgeRim", (0.85, 1.25, 2.25), (0.0, 1.55, 1.05), energy=95, size=0.95, color=(1.0, 0.94, 0.84))

    # 2. Load Canonical Viral IShowSpeed (`viral_speed`) + Live Dread Hair Motion!
    speed = cc.load_canonical_character("viral_speed", expression="speedCrazyGrin", location=(0.0, 0.66, 0.0), rot_z_deg=0.0)
    speed_hair = cc.enable_hair_motion(speed, wind_amp=0.032, speed=0.22, seed=7)

    # 3. Build Hero Props & VFX Collection
    col_hero = make_col("Hero_Cups_Blower_VFX")

    mat_foam = make_foam_mat()
    mat_cocoa = make_solid_mat("Hero_CocoaBrown", "#6b4328", roughness=0.14, coat=0.75)
    mat_eye_w = make_solid_mat("Googly_White", "#f7f7f7", roughness=0.22)
    mat_eye_b = make_solid_mat("Googly_Black", "#050506", roughness=0.12, coat=0.85)
    mat_eye_c = make_clear_dome_mat()
    mat_straw_y = make_image_mat("Hero_StrawYellow", TEX_DIR / "straw_yellow.png", roughness=0.45, coat=0.1)

    # 3A. Three faithful small foam cups sitting on the white platter (Z=0.816)!
    small_tray_root = bpy.data.objects.new("Hero_SmallCups_Group", None)
    col_hero.objects.link(small_tray_root)
    cup_lime = build_foam_cup_assembly("Cup_Lime", col_hero, "#84c626", 1.0, (0.155, -0.02, 0.816), mat_foam, mat_cocoa, mat_eye_w, mat_eye_b, mat_eye_c)
    cup_pink = build_foam_cup_assembly("Cup_Pink", col_hero, "#d6227a", 1.0, (0.000, -0.02, 0.816), mat_foam, mat_cocoa, mat_eye_w, mat_eye_b, mat_eye_c)
    cup_green = build_foam_cup_assembly("Cup_Green", col_hero, "#1b8b42", 1.0, (-0.155, -0.02, 0.816), mat_foam, mat_cocoa, mat_eye_w, mat_eye_b, mat_eye_c)
    for c in (cup_lime, cup_pink, cup_green):
        c["root"].parent = small_tray_root

    # Active Yellow-and-White Striped Straw (held by Speed in S1!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0068, depth=0.34, location=(0, 0, 0))
    hero_straw = bpy.context.active_object
    hero_straw.name = "Hero_ActiveStraw"
    for p in hero_straw.data.polygons:
        p.use_smooth = True
    hero_straw.data.materials.append(mat_straw_y)
    link_to(hero_straw, col_hero)

    # 3B. MASSIVE XL #7 MEGA FOAM MUG (scale = 3.2 -> ~38 cm tall so Speed's face is 100% visible above it!)
    mega_cup = build_foam_cup_assembly(
        "Cup_Mega7", col_hero, "#b8121e", 3.2, (0.0, -0.14, 0.800),
        mat_foam, mat_cocoa, mat_eye_w, mat_eye_b, mat_eye_c, is_mega=True
    )

    # 3C. RED TURBO LEAF BLOWER (Sculta watertight GLB — 0.92x scale so nozzle hovers cleanly above the Mega Mug foam!)
    blower = sp.load_prop("prop_leaf_blower", col_hero, location=(0.35, 0.40, 1.32), rot_z_deg=180.0, scale=0.92, instance_name="Hero_LeafBlower")

    # 3D. Air Blast Streaks (S3 — fine translucent cyan-white curves, ZERO blocky cones!)
    m_air = make_emissive_alpha_mat("VFX_AirStreak", "#d8f5ff", strength=5.5, alpha=0.45)
    air_streaks = []
    for i in range(10):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.005, depth=0.32, location=(0, 0, -20))
        st = bpy.context.active_object
        st.name = f"VFX_AirStreak_{i:02d}"
        st.data.materials.append(m_air)
        st.visible_shadow = False
        link_to(st, col_hero)
        air_streaks.append(st)

    # 3E. Golden Mach Shockwave Rings (S6 Climax — Fog Glow Bloom!)
    m_mach = make_emissive_alpha_mat("VFX_MachGold", "#ffe074", strength=11.0, alpha=0.78)
    mach_rings = []
    for i in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.018, major_segments=42, minor_segments=12, location=(0, 0, -25))
        rg = bpy.context.active_object
        rg.name = f"VFX_MachRing_{i:02d}"
        for p in rg.data.polygons:
            p.use_smooth = True
        rg.data.materials.append(m_mach)
        rg.visible_shadow = False
        link_to(rg, col_hero)
        mach_rings.append(rg)

    # 3F. Pressurized Foam Tsunami Jet & Flying Globs (S6 Climax — 42 glossy creamy globs!)
    rng_jet = random.Random(606)
    foam_jet = []
    for i in range(42):
        r = rng_jet.uniform(0.032, 0.115)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=r, location=(0, 0, -25))
        gb = bpy.context.active_object
        gb.name = f"VFX_FoamGlob_{i:02d}"
        gb.scale = (rng_jet.uniform(0.85, 1.35), rng_jet.uniform(1.1, 2.2), rng_jet.uniform(0.8, 1.25))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in gb.data.polygons:
            p.use_smooth = True
        gb.data.materials.append(mat_foam)
        link_to(gb, col_hero)
        foam_jet.append({
            "obj": gb,
            "delay": (i / 42.0) * 0.55,
            "ox": rng_jet.uniform(-0.34, 0.34),
            "oz": rng_jet.uniform(-0.22, 0.36),
            "speed": rng_jet.uniform(0.82, 1.35),
        })

    # 3G. Finale Foam Splats on Fridge & Speed + 2 Stuck Googly Eyes + Nose Foam Bubble (S7!)
    splat_root = bpy.data.objects.new("Hero_FinaleSplats_Root", None)
    col_hero.objects.link(splat_root)
    rng_sp = random.Random(909)
    # Fridge wall splats (at Y = 1.665, right on stainless steel fridge surface behind Speed!)
    fridge_splats = [
        (-0.34, 1.665, 1.36, 0.15, 0.035, 0.13),
        (0.32, 1.665, 1.42, 0.17, 0.035, 0.14),
        (-0.26, 1.665, 1.05, 0.13, 0.030, 0.18),
        (0.36, 1.665, 0.98, 0.14, 0.030, 0.16),
        (0.02, 1.665, 1.54, 0.22, 0.038, 0.12),
        (-0.42, 1.665, 1.22, 0.09, 0.028, 0.10),
        (0.42, 1.665, 1.24, 0.08, 0.028, 0.11),
        (-0.18, 1.665, 1.48, 0.11, 0.032, 0.10),
        (0.18, 1.665, 1.46, 0.12, 0.032, 0.11),
        (-0.32, 1.665, 0.78, 0.10, 0.026, 0.15),
        (0.28, 1.665, 0.72, 0.11, 0.026, 0.14),
        # Dripping streaks down the fridge
        (-0.34, 1.664, 1.20, 0.038, 0.020, 0.19),
        (0.32, 1.664, 1.22, 0.042, 0.020, 0.22),
        (0.12, 1.664, 1.36, 0.035, 0.020, 0.18),
    ]
    for idx_s, (sx, sy, sz, rx, ry, rz) in enumerate(fridge_splats):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=(sx, sy, sz))
        sp_o = bpy.context.active_object
        sp_o.name = f"Finale_FridgeSplat_{idx_s:02d}"
        sp_o.scale = (rx, ry, rz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in sp_o.data.polygons:
            p.use_smooth = True
        sp_o.data.materials.append(mat_foam)
        link_to(sp_o, col_hero)
        sp_o.parent = splat_root

    # Foam blobs clinging to Speed's shoulders, chest & crown (calibrated for Speed at Y=1.44, Z=-0.06 -> head Z=1.18..1.35!)
    # Strictly OUTSIDE Speed's real eyes/mouth on Av_FaceShell so his hilarious expression reads 100% clearly!
    body_splats = [
        (-0.26, 1.41, 0.94, 0.085, 0.065, 0.052),  # left shoulder foam dollop
        (0.26, 1.41, 0.93, 0.088, 0.065, 0.054),   # right shoulder foam dollop
        (-0.11, 1.28, 0.82, 0.058, 0.032, 0.048),  # upper chest foam splat
        (0.14, 1.28, 0.72, 0.052, 0.032, 0.044),   # lower chest splat
        (0.00, 1.44, 1.43, 0.165, 0.125, 0.065),   # fluffy foam pile sitting on top of dreads!
        (-0.19, 1.40, 1.35, 0.075, 0.068, 0.055),  # left dread foam tuft
        (0.19, 1.40, 1.34, 0.072, 0.068, 0.052),   # right dread foam tuft
    ]
    for idx_b, (bx, by, bz, rx, ry, rz) in enumerate(body_splats):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=(bx, by, bz))
        bo = bpy.context.active_object
        bo.name = f"Finale_BodyFoam_{idx_b:02d}"
        bo.scale = (rx, ry, rz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in bo.data.polygons:
            p.use_smooth = True
        bo.data.materials.append(mat_foam)
        link_to(bo, col_hero)
        bo.parent = splat_root

    # Two Giant Googly Eyes stuck comedically HIGH ON SPEED'S FOREHEAD/HAIR FOAM CROWN (Z=1.39 -> real eyes 100% clear!)
    finale_eye_l = build_googly_eye("Finale_StuckEyeL", 0.040, col_hero, mat_eye_w, mat_eye_b, mat_eye_c, parent=splat_root, loc=(-0.092, 1.270, 1.385), rot_deg=(82, 0, 12))
    finale_eye_r = build_googly_eye("Finale_StuckEyeR", 0.040, col_hero, mat_eye_w, mat_eye_b, mat_eye_c, parent=splat_root, loc=(0.095, 1.270, 1.375), rot_deg=(82, 0, -14))

    # Cute little foam bubble sitting on Speed's lower cheek that swells and pops at f=350!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.022, location=(0.088, 1.245, 1.155))
    nose_bubble = bpy.context.active_object
    nose_bubble.name = "Finale_NoseBubble"
    for p in nose_bubble.data.polygons:
        p.use_smooth = True
    nose_bubble.data.materials.append(mat_foam)
    link_to(nose_bubble, col_hero)
    nose_bubble.parent = splat_root

    cam = ed.create_camera("Cam_Main", (0.0, -0.85, 1.35), (0.0, 0.0, 0.90), lens=40.0, dof_fstop=3.2)

    return {
        "comp": comp,
        "cam": cam,
        "speed": speed,
        "speed_hair": speed_hair,
        "platter": platter_obj,
        "small_group": small_tray_root,
        "cup_lime": cup_lime,
        "cup_pink": cup_pink,
        "cup_green": cup_green,
        "hero_straw": hero_straw,
        "mega_cup": mega_cup,
        "blower": blower,
        "air_streaks": air_streaks,
        "mach_rings": mach_rings,
        "foam_jet": foam_jet,
        "splat_root": splat_root,
        "finale_eye_l": finale_eye_l,
        "finale_eye_r": finale_eye_r,
        "nose_bubble": nose_bubble,
    }


def aim_camera(cam, loc, target, lens=42.0, dof_fstop=3.2, roll_deg=0.0, shake_amp=0.0, f=1):
    lx, ly, lz = loc
    tx, ty, tz = target
    if shake_amp > 0.0001:
        lx += math.sin(f * 3.7) * shake_amp
        lz += math.cos(f * 5.1) * shake_amp * 0.8
        tx += math.cos(f * 4.3) * shake_amp * 0.6
        tz += math.sin(f * 6.1) * shake_amp * 0.6
    cam.location = Vector((lx, ly, lz))
    direction = Vector((tx, ty, tz)) - cam.location
    q = direction.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if abs(roll_deg) > 0.01:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll_deg))
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = dof_fstop
    cam.data.dof.focus_distance = direction.length


def reset_speed_joints(speed):
    for j in ("lean", "upper", "head", "shoulder_L", "fore_L", "shoulder_R", "fore_R", "hip_L", "knee_L", "hip_R", "knee_R"):
        cc.pose_joint(speed, j, (0, 0, 0))


# ==============================================================================
# PER-FRAME DIRECTOR (FRAMES 1..378)
# ==============================================================================
def apply_frame(S: dict, f: int):
    bpy.context.scene.frame_set(f)
    speed = S["speed"]
    cam = S["cam"]
    comp = S["comp"]
    reset_speed_joints(speed)

    # Defaults (hidden unless active in current shot)
    comp["lens"].inputs["Dispersion"].default_value = 0.003
    set_tree_visible(S["small_group"], False)
    set_tree_visible(S["hero_straw"], False)
    set_tree_visible(S["mega_cup"]["root"], False)
    set_tree_visible(S["blower"], False)
    set_tree_visible(S["splat_root"], False)
    if S["platter"]:
        S["platter"].hide_render = True
        S["platter"].hide_viewport = True
    for o in S["air_streaks"]:
        o.location = Vector((0, 0, -20))
    for o in S["mach_rings"]:
        o.location = Vector((0, 0, -25))
    for g in S["foam_jet"]:
        g["obj"].location = Vector((0, 0, -25))

    # Hair motion default gentle breath
    for m in S["speed_hair"]:
        m.height = 0.040

    breath = math.sin(f * 0.16) * 1.4

    # ------------------------------------------------------------------
    # S1 (1..63): FAITHFUL MATCH TO HOOK-2.MP4 -> REVEAL SPEED SIDE-EYE
    # ------------------------------------------------------------------
    if 1 <= f <= 63:
        set_tree_visible(S["small_group"], True)
        set_tree_visible(S["hero_straw"], True)
        if S["platter"]:
            S["platter"].hide_render = False
            S["platter"].hide_viewport = False
            S["platter"].location = Vector((0.0, -0.02, 0.809))
            S["platter"].rotation_euler = Euler((0, 0, 0), "XYZ")
        S["small_group"].location = Vector((0.0, 0.0, 0.0))

        # Speed stands behind table leaning lightly to blow into Cup 3 (left green cup at X=-0.155)
        speed["world"].location = Vector((-0.04, 0.72, 0.0))
        speed["world"].rotation_euler = Euler((0, 0, math.radians(-5.0)), "XYZ")

        if f <= 36:
            # Blowing softly into Cup 3 with yellow striped straw entering from bottom-right (exact match to hook-2.mp4!)
            blow_t = math.sin(clamp01((f - 6) / 22.0) * math.pi)
            set_cup_mouth(S["cup_green"], 0.14 + 0.58 * blow_t)
            set_cup_mouth(S["cup_pink"], 0.10)
            set_cup_mouth(S["cup_lime"], 0.10)
            set_eye_look(S["cup_green"]["eye_l"], 0.0, -0.35 * blow_t)
            set_eye_look(S["cup_green"]["eye_r"], 0.0, -0.35 * blow_t)

            cc.pose_joint(speed, "lean", (14.0 + breath, 0, 0))
            cc.pose_joint(speed, "head", (-14.0, 0, 0))
            cc.pose_joint(speed, "shoulder_R", (-54.0, 14.0, -10.0))
            cc.pose_joint(speed, "fore_R", (-38.0, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-24.0, -14.0, 0))
            cc.set_canonical_face(speed, "confident")

            # Align yellow-striped straw from bottom-right straight into Cup 3's open cocoa mouth!
            p_mouth = Vector((-0.148, -0.028, 0.952))
            p_tip = Vector((0.085, -0.145, 1.075))
            S["hero_straw"].location = (p_mouth + p_tip) * 0.5
            S["hero_straw"].rotation_euler = (p_tip - p_mouth).to_track_quat("Z", "Y").to_euler()
        else:
            # Weak puff ends -> Speed straightens up holding straw in right hand & hits iconic DEADPAN SIDE-EYE!
            snap_t = ease_out((f - 36) / 10.0)
            set_cup_mouth(S["cup_green"], 0.12)
            set_cup_mouth(S["cup_pink"], 0.10)
            set_cup_mouth(S["cup_lime"], 0.10)
            cc.pose_joint(speed, "lean", (lerp(14.0, 4.0, snap_t) + breath, 0, 0))
            cc.pose_joint(speed, "head", (lerp(-14.0, 4.0, snap_t), lerp(0.0, -8.0, snap_t), lerp(0.0, 14.0, snap_t)))
            cc.pose_joint(speed, "shoulder_R", (lerp(-54.0, -40.0, snap_t), 12.0, -10.0))
            cc.pose_joint(speed, "fore_R", (-34.0, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-14.0, -16.0, 0))
            cc.set_canonical_face(speed, "speedSideEye")

            # Physically lock straw to Speed's actual right hand!
            hand_r = cc.get_hand_world_pos(speed, "R")
            p_end = Vector((-0.155, -0.02, 0.96))
            S["hero_straw"].location = hand_r.lerp(p_end, 0.32)
            S["hero_straw"].rotation_euler = (hand_r - p_end).to_track_quat("Z", "Y").to_euler()

        # Camera starts matching hook-2.mp4 overhead macro on Cup 3 (f=1..22), then smoothly arcs back to reveal Speed!
        t_cam = smoothstep((f - 18) / 34.0)
        c_loc = lerp_vec((-0.12, -0.34, 1.42), (0.14, -1.32, 1.32), t_cam)
        c_tgt = lerp_vec((-0.14, -0.02, 0.91), (-0.02, 0.45, 1.15), t_cam)
        lens = lerp(48.0, 38.0, t_cam)
        shake = 0.012 * math.exp(-(f - 40) / 5.0) if f >= 40 else 0.0
        aim_camera(cam, c_loc, c_tgt, lens=lens, dof_fstop=3.2, shake_amp=shake, f=f)

    # ------------------------------------------------------------------
    # S2 (64..129): SWEEP SMALL CUPS -> SLAM GIANT #7 MUG + LEAF BLOWER!
    # ------------------------------------------------------------------
    elif 64 <= f <= 129:
        set_tree_visible(S["mega_cup"]["root"], True)
        speed["world"].location = Vector((0.0, 0.72, 0.0))
        speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")

        # Phase 2A (64..92): Small tray swept away + Giant #7 Mega Mug SLAMS onto table!
        if f <= 92:
            if f <= 74:
                set_tree_visible(S["small_group"], True)
                if S["platter"]:
                    S["platter"].hide_render = False
                    S["platter"].hide_viewport = False
                sw = ease_in((f - 64) / 10.0)
                S["small_group"].location = Vector((-1.6 * sw, 0.0, 0.12 * sw))
                if S["platter"]:
                    S["platter"].location = Vector((-1.6 * sw, -0.02, 0.809 + 0.12 * sw))

            # Mega mug drops/slams onto tabletop at f=74..80!
            drop_t = clamp01((f - 70) / 10.0)
            drop_z = lerp(1.55, 0.800, ease_in(drop_t))
            if f >= 80:
                bt = clamp01((f - 80) / 8.0)
                sq = 1.0 - 0.10 * math.sin(bt * math.pi)
                S["mega_cup"]["root"].scale = (1.0 + 0.07 * math.sin(bt * math.pi), 1.0 + 0.07 * math.sin(bt * math.pi), sq)
            else:
                S["mega_cup"]["root"].scale = (1.0, 1.0, 1.0)
            S["mega_cup"]["root"].location = Vector((0.0, -0.14, drop_z))
            set_cup_mouth(S["mega_cup"], 0.18)
            set_eye_look(S["mega_cup"]["eye_l"], 0.0, -0.2)
            set_eye_look(S["mega_cup"]["eye_r"], 0.0, -0.2)

            cc.pose_joint(speed, "lean", (10.0 + breath, 0, 0))
            cc.pose_joint(speed, "head", (-4.0, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-68.0, -24.0, 0))
            cc.pose_joint(speed, "shoulder_R", (-68.0, 24.0, 0))
            cc.pose_joint(speed, "fore_L", (-24.0, 0, 0))
            cc.pose_joint(speed, "fore_R", (-24.0, 0, 0))
            cc.set_canonical_face(speed, "speedCrazyGrin")

            shake = 0.025 * math.exp(-(f - 80) / 4.5) if f >= 80 else 0.0
            aim_camera(cam, (0.34, -1.62, 1.44), (0.0, 0.22, 1.15), lens=34.0, dof_fstop=3.2, shake_amp=shake, f=f)

        # Phase 2B (93..129): Speed PHYSICALLY GRIPS Red Turbo Leaf Blower WITH BOTH HANDS aimed at Mega Mug!
        else:
            set_tree_visible(S["blower"], True)
            S["mega_cup"]["root"].location = Vector((0.0, -0.14, 0.800))
            S["mega_cup"]["root"].scale = (1.0, 1.0, 1.0)
            set_cup_mouth(S["mega_cup"], 0.20)

            lift_t = ease_out((f - 93) / 18.0)
            rev_j = 0.006 * math.sin(f * 4.5) if f >= 112 else 0.0

            # Pose Speed cleanly: Left arm raised HIGH & swung OUTWARD (+34° Y!) so hand NEVER blocks face & barrel aims cleanly ABOVE foam!
            cc.pose_joint(speed, "lean", (4.0 + breath, 0, -8.0))
            cc.pose_joint(speed, "head", (-4.0, 0, 8.0))
            cc.pose_joint(speed, "shoulder_L", (lerp(-40.0, -132.0, lift_t), 34.0, -10.0))
            cc.pose_joint(speed, "fore_L", (lerp(-12.0, -10.0, lift_t), 0, 0))
            cc.pose_joint(speed, "shoulder_R", (-46.0, -16.0, 8.0))
            cc.pose_joint(speed, "fore_R", (-20.0, 0, 0))
            cc.set_canonical_face(speed, "speedCrazyGrin" if f < 114 else "speedSiuuu")
            if f >= 114:
                for m in S["speed_hair"]:
                    m.height = 0.075

            # MILLIMETER HAND-TO-HANDLE LOCK:
            # Speed's palm sits cleanly ON TOP of h_grip (local Z=0.385), nozzle aims cleanly ABOVE the white foam O-mouth!
            hand_l = cc.get_hand_world_pos(speed, "L") + Vector((rev_j, 0.0, rev_j * 0.6))
            b_tgt = Vector((0.0, -0.14, lerp(1.52, 1.38, lift_t)))
            q_bl = (b_tgt - hand_l).to_track_quat("Y", "Z")
            S["blower"].rotation_euler = q_bl.to_euler()
            S["blower"].location = hand_l - (q_bl @ Vector((0.0, -0.025 * 0.92, 0.385)))

            # Hero RIGHT 3/4 angle (+X) framing Speed's full unobstructed face, his hand gripping the top handle, the full blower ABOVE the mug & the #7 Mega Mug!
            t_push = smoothstep((f - 93) / 36.0)
            c_loc = lerp_vec((0.34, -1.62, 1.44), (1.42, -1.48, 1.56), t_push)
            c_tgt = lerp_vec((0.0, 0.22, 1.15), (0.14, 0.16, 1.28), t_push)
            aim_camera(cam, c_loc, c_tgt, lens=30.0, dof_fstop=3.8, shake_amp=0.005 if f >= 114 else 0.0, f=f)

    # ------------------------------------------------------------------
    # S3 (130..186): MACRO ON MEGA MUG — BLOWER BLAST OPENS HUGE MOUTH!
    # ------------------------------------------------------------------
    elif 130 <= f <= 186:
        set_tree_visible(S["mega_cup"]["root"], True)
        set_tree_visible(S["blower"], True)
        t3 = clamp01((f - 130) / 56.0)

        speed["world"].location = Vector((0.0, 0.72, 0.0))
        speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
        cc.pose_joint(speed, "lean", (12.0, 0, -8.0))
        cc.pose_joint(speed, "shoulder_L", (-132.0, 34.0, -10.0))
        cc.pose_joint(speed, "fore_L", (-10.0, 0, 0))
        cc.pose_joint(speed, "shoulder_R", (-46.0, -16.0, 8.0))
        cc.pose_joint(speed, "fore_R", (-20.0, 0, 0))
        cc.set_canonical_face(speed, "speedSiuuu")
        for m in S["speed_hair"]:
            m.height = lerp(0.08, 0.14, t3)

        # Leaf blower cleanly gripped by top handle ABOVE mug, vibrating at MAX aimed straight into Mega Mug foam!
        j_amp = lerp(0.005, 0.014, t3)
        hand_l = cc.get_hand_world_pos(speed, "L") + Vector((math.sin(f * 5.2) * j_amp, 0.0, math.cos(f * 6.3) * j_amp))
        b_tgt = Vector((0.0, -0.14, 1.38))
        q_bl = (b_tgt - hand_l).to_track_quat("Y", "Z")
        S["blower"].rotation_euler = q_bl.to_euler()
        S["blower"].location = hand_l - (q_bl @ Vector((0.0, -0.025 * 0.92, 0.385)))

        # Mega mug rattles violently & swells slightly under extreme air pressure!
        cup_jx = math.sin(f * 7.1) * lerp(0.002, 0.010, t3)
        cup_jy = math.cos(f * 8.3) * lerp(0.002, 0.008, t3)
        swell = 1.0 + 0.09 * t3
        S["mega_cup"]["root"].location = Vector((cup_jx, -0.14 + cup_jy, 0.800))
        S["mega_cup"]["root"].scale = (swell, swell, 1.0 + 0.04 * t3)

        # Mouth carves GIGANTIC open (0.45 -> 1.72) with rapid tremor!
        m_open = lerp(0.45, 1.72, ease_out(t3)) + math.sin(f * 3.8) * 0.08 * t3
        set_cup_mouth(S["mega_cup"], m_open, tall=1.18)

        # Giant googly eye pupils spin & rattle wildly!
        set_eye_look(S["mega_cup"]["eye_l"], math.sin(f * 1.9) * 0.9, math.cos(f * 2.3) * 0.9)
        set_eye_look(S["mega_cup"]["eye_r"], math.cos(f * 2.1) * 0.9, math.sin(f * 1.7) * 0.9)

        # Air blast streaks shooting down from blower nozzle into mega foam!
        for idx_a, st in enumerate(S["air_streaks"]):
            prog = ((f * 0.18 + idx_a / len(S["air_streaks"])) % 1.0)
            p0 = Vector((0.12, 0.04, 1.54))
            p1 = Vector((0.0, -0.14, 1.24))
            pos = p0.lerp(p1, prog) + Vector((math.sin(idx_a * 2.1) * 0.045, math.cos(idx_a * 1.7) * 0.035, 0.0))
            st.location = pos
            st.rotation_euler = Euler((math.radians(32.0), math.radians(22.0), math.radians(18.0)), "XYZ")

        # Elevated 3/4 macro showing BOTH huge vibrating O-mouth AND both rattling giant googly eyes!
        c_loc = lerp_vec((-0.24, -0.82, 1.66), (-0.12, -0.72, 1.60), t3)
        c_tgt = (0.0, -0.12, 1.24)
        aim_camera(cam, c_loc, c_tgt, lens=lerp(46.0, 52.0, t3), dof_fstop=2.8, roll_deg=lerp(0.0, -5.0, t3), shake_amp=lerp(0.004, 0.015, t3), f=f)

    # ------------------------------------------------------------------
    # S4 (187..210): HYPED SPEED CLOSE-UP READY FOR THE ULTIMATE SIUUU!
    # ------------------------------------------------------------------
    elif 187 <= f <= 210:
        set_tree_visible(S["mega_cup"]["root"], True)
        set_tree_visible(S["blower"], True)
        t4 = clamp01((f - 187) / 23.0)

        speed["world"].location = Vector((0.0, 0.72, 0.0))
        speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
        cc.pose_joint(speed, "lean", (lerp(8.0, 14.0, t4), 0, 0))
        cc.pose_joint(speed, "head", (-6.0, 0, math.sin(f * 0.6) * 4.0))
        cc.pose_joint(speed, "shoulder_L", (-78.0, -34.0, 0))
        cc.pose_joint(speed, "shoulder_R", (-68.0, 22.0, 0))
        cc.set_canonical_face(speed, "starryEyed" if f < 198 else "speedSiuuu")
        for m in S["speed_hair"]:
            m.height = 0.145

        S["mega_cup"]["root"].location = Vector((0.0, -0.14, 0.800))
        S["mega_cup"]["root"].scale = (1.09, 1.09, 1.04)
        set_cup_mouth(S["mega_cup"], 1.75)
        # Lock leaf blower cleanly to Speed's hand in S4 too (zero clipping)!
        hand_l = cc.get_hand_world_pos(speed, "L")
        q_bl = (Vector((0.0, -0.14, 1.24)) - hand_l).to_track_quat("Y", "Z")
        S["blower"].rotation_euler = q_bl.to_euler()
        S["blower"].location = hand_l - (q_bl @ Vector((0.0, -0.025 * 0.92, 0.395)))

        # Clean razor-sharp tight close-up on Speed's hyped face (full face + waving dreads + shoulders!)
        c_loc = lerp_vec((0.18, -0.68, 1.48), (0.12, -0.54, 1.45), t4)
        c_tgt = (0.0, 0.72, 1.26)
        aim_camera(cam, c_loc, c_tgt, lens=lerp(46.0, 50.0, t4), dof_fstop=3.2, shake_amp=0.005, f=f)

    # ------------------------------------------------------------------
    # S5 (211..228): 0.18s DEAD SILENCE + MEGA MUG INHALES & EYE-LOCKS!
    # ------------------------------------------------------------------
    elif 211 <= f <= 228:
        set_tree_visible(S["mega_cup"]["root"], True)
        speed["world"].location = Vector((0.0, 0.72, 0.0))
        cc.set_canonical_face(speed, "surprised")

        t5 = clamp01((f - 211) / 17.0)
        inh = smoothstep((f - 216) / 12.0)
        S["mega_cup"]["root"].location = Vector((0.0, -0.14, 0.800))
        S["mega_cup"]["root"].scale = (1.09 + 0.16 * inh, 1.09 + 0.16 * inh, 1.04 + 0.10 * inh)
        set_cup_mouth(S["mega_cup"], lerp(1.55, 0.58, inh), tall=1.05)

        # BOTH GIANT GOOGLY EYES SNAP HARD LOCKED TOWARD SPEED (+Y)!
        eye_snap = ease_out((f - 214) / 5.0)
        set_eye_look(S["mega_cup"]["eye_l"], 0.18 * eye_snap, 0.92 * eye_snap)
        set_eye_look(S["mega_cup"]["eye_r"], -0.18 * eye_snap, 0.92 * eye_snap)

        # Crisp high-angle macro showing BOTH giant googly eyes snapping onto Speed + puckering mouth!
        c_loc = lerp_vec((0.0, -0.78, 1.72), (0.0, -0.66, 1.66), t5)
        c_tgt = (0.0, -0.12, 1.28)
        aim_camera(cam, c_loc, c_tgt, lens=lerp(52.0, 60.0, t5), dof_fstop=2.6, shake_amp=0.0, f=f)

    # ------------------------------------------------------------------
    # S6 (229..306): CLIMAX — NUCLEAR SIUUU FOAM CANNON BLASTS SPEED INTO FRIDGE!
    # ------------------------------------------------------------------
    elif 229 <= f <= 306:
        set_tree_visible(S["mega_cup"]["root"], True)
        set_tree_visible(S["blower"], True)

        if f <= 231:
            t_blast = 0.02
            comp["lens"].inputs["Dispersion"].default_value = 0.032
        else:
            t_blast = clamp01((f - 231) / 56.0)
            if f <= 244:
                comp["lens"].inputs["Dispersion"].default_value = lerp(0.032, 0.004, (f - 231) / 13.0)

        S["mega_cup"]["root"].location = Vector((0.0, -0.14 - 0.05 * math.sin(min(1.0, t_blast * 3.0) * math.pi), 0.800))
        S["mega_cup"]["root"].scale = (1.16, 1.16, 1.05)
        set_cup_mouth(S["mega_cup"], 1.85, tall=1.22)
        set_eye_look(S["mega_cup"]["eye_l"], 0.0, 0.95)
        set_eye_look(S["mega_cup"]["eye_r"], 0.0, 0.95)

        for idx_r, rg in enumerate(S["mach_rings"]):
            rt = clamp01((t_blast * 2.6) - idx_r * 0.14)
            if 0.01 < rt < 0.98:
                ry = lerp(-0.04, 1.55, rt)
                rz = lerp(1.26, 1.24, rt)
                rscale = lerp(0.45, 2.35, rt)
                rg.location = Vector((0.0, ry, rz))
                rg.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
                rg.scale = (rscale, rscale, rscale)

        for g in S["foam_jet"]:
            gt = clamp01((t_blast * 2.2 - g["delay"]) * g["speed"])
            if 0.01 < gt < 1.0:
                gy = lerp(-0.08, 1.70, gt)
                gz = lerp(1.26, 1.22, gt) + g["oz"] * math.sin(gt * math.pi * 0.85) + 0.10 * gt
                gx = g["ox"] * (0.25 + 1.25 * gt)
                g["obj"].location = Vector((gx, gy, gz))

        # Leaf blower flies out of Speed's hands backward-right onto the floor (natural ballistic tumble, never hovering!)
        bt = clamp01((f - 231) / 34.0)
        S["blower"].location = Vector((lerp(0.32, 1.65, bt), lerp(0.42, 1.45, bt), lerp(1.18, 0.18, bt * bt) + 0.25 * math.sin(bt * math.pi)))
        S["blower"].rotation_euler = Euler((math.radians(-20 + 260 * bt), math.radians(140 * bt), math.radians(145 + 190 * bt)), "XYZ")

        fly_t = clamp01((f - 232) / 42.0)
        if f < 274:
            sy = lerp(0.72, 1.48, ease_out(fly_t))
            sz = 0.24 * math.sin(fly_t * math.pi)
            speed["world"].location = Vector((0.0, sy, sz))
            speed["world"].rotation_euler = Euler((math.radians(lerp(0.0, -24.0, math.sin(fly_t * math.pi))), 0, 0), "XYZ")
            cc.pose_joint(speed, "lean", (-24.0, 0, 0))
            cc.pose_joint(speed, "head", (-16.0, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-135.0, -32.0, 0))
            cc.pose_joint(speed, "shoulder_R", (-135.0, 32.0, 0))
            cc.pose_joint(speed, "hip_L", (-42.0, 0, 0))
            cc.pose_joint(speed, "hip_R", (-24.0, 0, 0))
            cc.set_canonical_face(speed, "hollowShock" if f < 246 else "terror")
        else:
            # IMPACT ON FRIDGE DOOR (f=274..306) + big foam splats ride smoothly with Speed's slump!
            set_tree_visible(S["splat_root"], True)
            imp_t = clamp01((f - 274) / 32.0)
            slump_z = lerp(0.08, -0.06, ease_out(imp_t))
            S["splat_root"].location = Vector((0.0, 0.0, slump_z + 0.06))
            speed["world"].location = Vector((0.0, 1.44, slump_z))
            speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            cc.pose_joint(speed, "lean", (-8.0, 0, 0))
            cc.pose_joint(speed, "head", (6.0, 0, 0))
            cc.pose_joint(speed, "shoulder_L", (-24.0, -38.0, 0))
            cc.pose_joint(speed, "shoulder_R", (-24.0, 38.0, 0))
            cc.set_canonical_face(speed, "hollowShock")
            if f <= 280:
                comp["lens"].inputs["Dispersion"].default_value = lerp(0.026, 0.004, (f - 274) / 6.0)

        for m in S["speed_hair"]:
            m.height = 0.18

        # Wider kinetic side-3/4 tracking camera so BOTH Mega Mug erupting AND Speed's FULL head/body flying fit cleanly!
        cam_t = smoothstep((f - 229) / 60.0)
        c_loc = lerp_vec((-2.95, 1.02, 1.24), (-1.92, 0.72, 1.18), cam_t)
        c_tgt = lerp_vec((0.0, 0.84, 1.12), (0.0, 1.38, 1.14), cam_t)
        sh_blast = 0.040 * math.exp(-(f - 231) / 8.0) if f >= 231 else 0.0
        sh_wall = 0.034 * math.exp(-(f - 274) / 6.0) if f >= 274 else 0.0
        aim_camera(cam, c_loc, c_tgt, lens=22.0, dof_fstop=3.6, roll_deg=-4.0 * (1.0 - cam_t), shake_amp=sh_blast + sh_wall, f=f)

    # ------------------------------------------------------------------
    # S7 (307..378): HELD 2.40s FINAL REACTION CLOSE-UP ON FOAM-COVERED SPEED!
    # ------------------------------------------------------------------
    else:
        set_tree_visible(S["splat_root"], True)
        S["splat_root"].location = Vector((0.0, 0.0, 0.0))
        t7 = clamp01((f - 307) / 71.0)

        speed["world"].location = Vector((0.0, 1.44, -0.06))
        speed["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
        cc.pose_joint(speed, "lean", (-8.0 + breath * 0.5, 0, 0))
        cc.pose_joint(speed, "shoulder_L", (-14.0, -24.0, 0))
        cc.pose_joint(speed, "shoulder_R", (-14.0, 24.0, 0))
        for m in S["speed_hair"]:
            m.height = 0.025

        # Right googly eye slowly slides 2.2 cm down Speed's foam crown for comic timing!
        slide = smoothstep((f - 314) / 38.0)
        S["finale_eye_l"]["root"].location = Vector((-0.092, 1.270, 1.385))
        S["finale_eye_r"]["root"].location = Vector((0.095, 1.270, 1.375 - 0.024 * slide))
        set_eye_look(S["finale_eye_l"], 0.25, -0.55)
        set_eye_look(S["finale_eye_r"], -0.45, -0.65)

        if f < 330:
            S["nose_bubble"].scale = (0.35, 0.35, 0.35)
        elif f < 350:
            bt = (f - 330) / 20.0
            bs = lerp(0.35, 1.35, ease_out(bt))
            S["nose_bubble"].scale = (bs, bs, bs)
        else:
            S["nose_bubble"].scale = (0.001, 0.001, 0.001)

        if f < 330:
            cc.pose_joint(speed, "head", (4.0, 0, 0))
            cc.set_canonical_face(speed, "hollowShock")
        elif f < 352:
            cc.pose_joint(speed, "head", (6.0, 0, 0))
            cc.set_canonical_face(speed, "doneStare")
        else:
            sn = ease_out((f - 352) / 6.0)
            cc.pose_joint(speed, "head", (6.0, -6.0 * sn, 10.0 * sn))
            cc.set_canonical_face(speed, "speedSideEye")

        # Iconic viral portrait close-up showing foam-splattered fridge, foam crown + 2 googly eyes, AND 100% clear Speed face!
        c_loc = lerp_vec((0.04, 0.16, 1.24), (0.02, 0.28, 1.22), t7)
        c_tgt = (0.0, 1.44, 1.18)
        aim_camera(cam, c_loc, c_tgt, lens=lerp(46.0, 50.0, t7), dof_fstop=2.8, shake_amp=0.0, f=f)


def stitch_board_sheet(frame_list):
    """Stitch all Look Board PNGs into ONE crisp 4x3 contact sheet (`board_sheet.png`) for 1-image QA!"""
    ps_script = PROJ_DIR / "_stitch_board.ps1"
    paths_ps = ", ".join(f'"{BOARD_DIR / f"frame_{fr:04d}.png"}"' for fr in frame_list)
    labels_ps = ", ".join(f'"f={fr}"' for fr in frame_list)
    ps_code = f'''Add-Type -AssemblyName System.Drawing
$files = @({paths_ps})
$labels = @({labels_ps})
$cols = 4
$rows = [int][Math]::Ceiling($files.Count / [double]$cols)
$tw = 270; $th = 480; $pad = 10
$W = $cols * $tw + ($cols + 1) * $pad
$H = $rows * $th + ($rows + 1) * $pad
$bmp = New-Object System.Drawing.Bitmap($W, $H)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18, 20, 26))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Consolas", 16, [System.Drawing.FontStyle]::Bold)
$bgBr = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(190, 0, 0, 0))
$fgBr = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 224, 90))
for ($i = 0; $i -lt $files.Count; $i++) {{
    if (!(Test-Path $files[$i])) {{ continue }}
    $c = $i % $cols; $r = [int][Math]::Floor($i / $cols)
    $x = $pad + $c * ($tw + $pad); $y = $pad + $r * ($th + $pad)
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $g.DrawImage($img, $x, $y, $tw, $th)
    $img.Dispose()
    $g.FillRectangle($bgBr, $x + 6, $y + 6, 92, 28)
    $g.DrawString($labels[$i], $font, $fgBr, ($x + 12), ($y + 9))
}}
$g.Dispose()
$outPath = "{PROJ_DIR / 'board_sheet.png'}"
$bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Write-Output "STITCHED BOARD: $outPath"
'''
    ps_script.write_text(ps_code, encoding="utf-8")
    subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)], check=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    args = ap.parse_args(argv)

    is_board = (args.mode == "board")
    S = build_master_scene(is_board=is_board)

    if is_board:
        BOARD_DIR.mkdir(parents=True, exist_ok=True)
        frame_list = [int(x.strip()) for x in args.frames.split(",") if x.strip()] if args.frames else BOARD_FRAMES
        for fr in frame_list:
            apply_frame(S, fr)
            bpy.context.scene.render.filepath = str(BOARD_DIR / f"frame_{fr:04d}.png")
            bpy.ops.render.render(write_still=True)
        stitch_board_sheet(BOARD_FRAMES)
    else:
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)
        for fr in range(args.start, args.end + 1):
            out_png = FRAMES_DIR / f"frame_{fr:04d}.png"
            if out_png.exists() and out_png.stat().st_size > 50000:
                continue
            # Enable Cinema Motion Blur ONLY during high-speed S6 foam blast (229..276) -> saves ~35% VRAM & render time!
            bpy.context.scene.render.use_motion_blur = (229 <= fr <= 276)
            apply_frame(S, fr)
            bpy.context.scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
