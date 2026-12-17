"""Empire Cinema 2.5 — Build & Save Permanent Photorealistic Kitchen Set (`sets/festive_kitchen.blend`)
Collection: `Set_FestiveKitchen`

Designed specifically for `speed_foam_cups` (and reusable in future kitchen/food Shorts!):
- Warm sunlit interior HDRI (`kiara_interior_2k.exr`) + window daylight key
- Poly Haven 2K PBR: `oak_wood_planks` floor, `beige_wall_001` plaster walls, `marble_01` counters, `grey_tiles` backsplash
- Hero dining table at `(0, 0, Z=0.80)` with festive red-and-white snowflake tablecloth (`tablecloth_festive.png`) matching `hook-2.mp4`
- Brushed stainless-steel double-door refrigerator at `(0, +2.05, front face Y=+1.72)` right behind Speed for the epic wall-splat finale!
- Sage-green kitchen cabinets, Sculta `prop_kitchen_stove.glb`, pendant lamp, window with outdoor sunlight, zero Z-fighting!
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_foam_cups"
TEX_DIR = PROJ_DIR / "textures"
SETS_DIR = STUDIO_ROOT / "sets"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import sculta_props as sp


def make_col(name: str, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    root = parent or bpy.context.scene.collection
    if c.name not in root.children:
        root.children.link(c)
    return c


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_box(name, size, loc, col, mat=None, rot_deg=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0.0:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel_w
        bv.segments = 2
        bpy.ops.object.modifier_apply(modifier=bv.name)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    return link_to(ob, col)


def add_cyl(name, radius, depth, loc, col, mat=None, rot_deg=(0, 0, 0), segs=28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    for p in ob.data.polygons:
        p.use_smooth = True
    if mat:
        ob.data.materials.append(mat)
    return link_to(ob, col)


def add_plane(name, size_xy, loc, col, mat=None, rot_deg=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size_xy[0], size_xy[1], 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    return link_to(ob, col)


def make_solid_mat(name, hex_col, roughness=0.45, metallic=0.0, coat=0.0, emit=0.0):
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
    if emit > 0.0:
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat


def make_image_mat(name, img_path: Path, roughness=0.55, bump_strength=0.0, bump_scale=220.0, uv_scale=(1.0, 1.0)):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if bump_strength > 0.0:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.003
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_festive_kitchen():
    ed.clear_scene()
    col = make_col("Set_FestiveKitchen")

    # Poly Haven 2K PBR materials
    mat_floor = ed.make_polyhaven_pbr_mat("FK_OakFloor", "oak_wood_planks", uv_scale=(3.2, 3.2), roughness_mult=0.72, normal_strength=0.8)
    mat_wall = ed.make_polyhaven_pbr_mat("FK_PlasterWall", "beige_wall_001", uv_scale=(2.6, 1.5), roughness_mult=0.92, normal_strength=0.65)
    mat_marble = ed.make_polyhaven_pbr_mat("FK_MarbleCounter", "marble_01", uv_scale=(2.2, 0.8), roughness_mult=0.32, normal_strength=0.35)
    mat_tiles = ed.make_polyhaven_pbr_mat("FK_BacksplashTiles", "grey_tiles", uv_scale=(4.0, 1.4), roughness_mult=0.35, normal_strength=0.75)

    # Custom materials
    mat_trim_white = make_solid_mat("FK_WhiteTrim", "#f3f0e8", roughness=0.32, coat=0.15)
    mat_sage_cab = make_solid_mat("FK_SageCabinet", "#6f8d7b", roughness=0.34, coat=0.12)
    mat_sage_dark = make_solid_mat("FK_SageRecess", "#587363", roughness=0.40)
    mat_brass = make_solid_mat("FK_Brass", "#d9b052", roughness=0.22, metallic=0.92)
    mat_steel = make_solid_mat("FK_BrushedSteel", "#cfd4da", roughness=0.26, metallic=0.88)
    mat_steel_dark = make_solid_mat("FK_SteelDark", "#252930", roughness=0.32, metallic=0.65)
    mat_oak_dark = make_solid_mat("FK_OakDark", "#5d3b22", roughness=0.42, coat=0.15)
    mat_ceiling = make_solid_mat("FK_Ceiling", "#f7f4ec", roughness=0.75)
    mat_warm_lamp = make_solid_mat("FK_LampGlow", "#fff2d0", roughness=0.2, emit=10.0)
    mat_window_sky = make_solid_mat("FK_WindowDaylight", "#e8f3ff", roughness=0.1, emit=4.5)
    mat_platter = make_solid_mat("FK_WhitePlatter", "#f6f6f4", roughness=0.09, coat=0.85)
    mat_tablecloth = make_image_mat("FK_FestiveTablecloth", TEX_DIR / "tablecloth_festive.png", roughness=0.78, bump_strength=0.12, bump_scale=280.0)
    mat_straw_y = make_image_mat("FK_StrawYellow", TEX_DIR / "straw_yellow.png", roughness=0.52)
    mat_straw_g = make_image_mat("FK_StrawGreen", TEX_DIR / "straw_green.png", roughness=0.52)
    mat_fridge_note = make_image_mat("FK_FridgeNoteCR7", TEX_DIR / "fridge_note_cr7.png", roughness=0.38)

    # 1. Room shell (X: -3.2..+3.2, Y: -2.6..+2.5, Z: 0..3.05)
    add_plane("FK_Floor", (6.6, 5.4), (0.0, -0.05, 0.0), col, mat_floor)
    add_plane("FK_Ceiling", (6.6, 5.4), (0.0, -0.05, 3.05), col, mat_ceiling, rot_deg=(180, 0, 0))
    add_box("FK_WallBack", (6.6, 0.16, 3.10), (0.0, 2.58, 1.55), col, mat_wall)
    add_box("FK_WallFront", (6.6, 0.16, 3.10), (0.0, -2.68, 1.55), col, mat_wall)
    add_box("FK_WallRight", (0.16, 5.4, 3.10), (3.28, -0.05, 1.55), col, mat_wall)
    # Left wall with sunlit window opening (built from 4 non-overlapping slabs -> zero Z-fighting!)
    add_box("FK_WallLeft_Bot", (0.16, 5.4, 1.00), (-3.28, -0.05, 0.50), col, mat_wall)
    add_box("FK_WallLeft_Top", (0.16, 5.4, 0.70), (-3.28, -0.05, 2.70), col, mat_wall)
    add_box("FK_WallLeft_S1", (0.16, 2.0, 1.40), (-3.28, -1.75, 1.70), col, mat_wall)
    add_box("FK_WallLeft_S2", (0.16, 1.6, 1.40), (-3.28, 1.85, 1.70), col, mat_wall)
    # Window frame & bright daylight backing
    add_plane("FK_WindowGlow", (1.90, 1.45), (-3.42, 0.15, 1.70), col, mat_window_sky, rot_deg=(0, 90, 0))
    add_box("FK_WinSill", (0.26, 2.00, 0.05), (-3.22, 0.15, 1.00), col, mat_trim_white, bevel_w=0.008)
    add_box("FK_WinMullV", (0.06, 0.05, 1.38), (-3.24, 0.15, 1.70), col, mat_trim_white)
    add_box("FK_WinMullH", (0.06, 1.84, 0.05), (-3.24, 0.15, 1.70), col, mat_trim_white)

    # Baseboards & crown molding (offset slightly off walls -> zero Z-fighting)
    add_box("FK_BaseBack", (6.4, 0.03, 0.12), (0.0, 2.485, 0.06), col, mat_trim_white)
    add_box("FK_CrownBack", (6.4, 0.06, 0.10), (0.0, 2.47, 2.99), col, mat_trim_white)

    # 2. HERO BRUSHED STAINLESS-STEEL REFRIGERATOR (right behind Speed at X=0, front face Y=+1.72!)
    # Placed cleanly in front of rear wall so Speed splats right into it in S6 & S7!
    fridge_y = 2.09
    add_box("FK_FridgeBody", (0.98, 0.72, 2.16), (0.0, fridge_y, 1.08), col, mat_steel, bevel_w=0.015)
    # Upper double French doors (front face at Y = 2.09 - 0.36 - 0.04 = 1.69..1.71!)
    add_box("FK_FridgeDoorL", (0.475, 0.055, 1.32), (-0.245, 1.705, 1.46), col, mat_steel, bevel_w=0.010)
    add_box("FK_FridgeDoorR", (0.475, 0.055, 1.32), (0.245, 1.705, 1.46), col, mat_steel, bevel_w=0.010)
    # Lower freezer drawer
    add_box("FK_FridgeFreezer", (0.96, 0.055, 0.72), (0.0, 1.705, 0.40), col, mat_steel, bevel_w=0.010)
    # Chrome handles (cleanly outside doors at Y=1.645)
    add_cyl("FK_FridgeHandleL", 0.012, 0.62, (-0.045, 1.645, 1.40), col, mat_brass)
    add_cyl("FK_FridgeHandleR", 0.012, 0.62, (0.045, 1.645, 1.40), col, mat_brass)
    add_cyl("FK_FridgeHandleF", 0.012, 0.68, (0.0, 1.645, 0.66), col, mat_brass, rot_deg=(0, 90, 0))
    # Ice/water dispenser recess on left door
    add_box("FK_Dispenser", (0.18, 0.02, 0.28), (-0.25, 1.676, 1.38), col, mat_steel_dark, bevel_w=0.005)
    # Fun CR7 #7 magnet note on upper right fridge door (Y=1.674)
    add_plane("FK_FridgeCR7Note", (0.20, 0.25), (0.28, 1.674, 1.74), col, mat_fridge_note, rot_deg=(90, 0, -4))
    add_cyl("FK_FridgeMagnet", 0.014, 0.010, (0.28, 1.670, 1.84), col, make_solid_mat("FK_MagRed", "#e52222", roughness=0.25), rot_deg=(90, 0, 0))
    # Over-fridge cabinet
    add_box("FK_OverFridgeCab", (1.02, 0.68, 0.68), (0.0, 2.13, 2.54), col, mat_sage_cab, bevel_w=0.008)

    # 3. Flanking Kitchen Cabinets, Marble Countertops & Backsplash (Left X=-1.85..-0.55, Right X=+0.55..+2.85)
    # Left counter + lower/upper cabinets
    add_box("FK_CabLeftBase", (1.65, 0.64, 0.88), (-1.40, 2.15, 0.44), col, mat_sage_cab, bevel_w=0.008)
    add_box("FK_CounterLeft", (1.72, 0.70, 0.05), (-1.40, 2.13, 0.905), col, mat_marble, bevel_w=0.006)
    add_box("FK_BacksplashL", (1.70, 0.03, 0.66), (-1.40, 2.48, 1.26), col, mat_tiles)
    add_box("FK_CabLeftUpper", (1.65, 0.38, 0.90), (-1.40, 2.28, 2.04), col, mat_sage_cab, bevel_w=0.008)
    # Cabinet door panels & brass knobs (left)
    for dx in (-1.95, -1.40, -0.85):
        add_box(f"FK_DoorLB_{dx:.1f}", (0.48, 0.025, 0.72), (dx, 1.82, 0.45), col, mat_sage_dark, bevel_w=0.005)
        add_cyl(f"FK_KnobLB_{dx:.1f}", 0.012, 0.022, (dx + 0.16, 1.80, 0.72), col, mat_brass, rot_deg=(90, 0, 0))
        add_box(f"FK_DoorLU_{dx:.1f}", (0.48, 0.025, 0.80), (dx, 2.08, 2.04), col, mat_sage_dark, bevel_w=0.005)
        add_cyl(f"FK_KnobLU_{dx:.1f}", 0.012, 0.022, (dx + 0.16, 2.06, 1.72), col, mat_brass, rot_deg=(90, 0, 0))

    # Right counter + cabinets + reusable Sculta stove
    add_box("FK_CabRightBase", (1.05, 0.64, 0.88), (1.08, 2.15, 0.44), col, mat_sage_cab, bevel_w=0.008)
    add_box("FK_CounterRight", (1.10, 0.70, 0.05), (1.08, 2.13, 0.905), col, mat_marble, bevel_w=0.006)
    add_box("FK_BacksplashR", (2.15, 0.03, 0.66), (1.60, 2.48, 1.26), col, mat_tiles)
    add_box("FK_CabRightUpper", (1.95, 0.38, 0.90), (1.58, 2.28, 2.04), col, mat_sage_cab, bevel_w=0.008)
    for dx in (0.82, 1.34):
        add_box(f"FK_DoorRB_{dx:.1f}", (0.46, 0.025, 0.72), (dx, 1.82, 0.45), col, mat_sage_dark, bevel_w=0.005)
        add_cyl(f"FK_KnobRB_{dx:.1f}", 0.012, 0.022, (dx - 0.15, 1.80, 0.72), col, mat_brass, rot_deg=(90, 0, 0))
    for dx in (0.90, 1.56, 2.20):
        add_box(f"FK_DoorRU_{dx:.1f}", (0.56, 0.025, 0.80), (dx, 2.08, 2.04), col, mat_sage_dark, bevel_w=0.005)
        add_cyl(f"FK_KnobRU_{dx:.1f}", 0.012, 0.022, (dx - 0.18, 2.06, 1.72), col, mat_brass, rot_deg=(90, 0, 0))

    # Load reusable Sculta kitchen stove at X=+2.05, Y=+2.05
    try:
        sp.load_prop("prop_kitchen_stove", col, location=(2.05, 2.08, 0.0), rot_z_deg=180.0, scale=1.0, instance_name="FK_Stove")
    except Exception as ex:
        print("Stove skip:", ex)

    # Under-cabinet warm LED glow strips
    add_box("FK_UnderLedL", (1.45, 0.03, 0.015), (-1.40, 2.28, 1.58), col, mat_warm_lamp)
    add_box("FK_UnderLedR", (1.65, 0.03, 0.015), (1.55, 2.28, 1.58), col, mat_warm_lamp)

    # 4. HERO DINING TABLE AT (0, 0, Z=0.80 m) WITH FESTIVE SNOWFLAKE TABLECLOTH
    add_box("FK_TableTopBase", (1.66, 1.06, 0.045), (0.0, 0.0, 0.770), col, mat_oak_dark, bevel_w=0.008)
    for lx in (-0.72, 0.72):
        for ly in (-0.42, 0.42):
            add_box(f"FK_TableLeg_{lx:.1f}_{ly:.1f}", (0.07, 0.07, 0.75), (lx, ly, 0.375), col, mat_oak_dark, bevel_w=0.008)

    # Festive Tablecloth top surface at Z=0.800 (strictly 7.5 mm above wooden top -> zero Z-fighting!)
    add_plane("FK_TableclothTop", (1.72, 1.12), (0.0, 0.0, 0.800), col, mat_tablecloth)
    # Draped tablecloth skirts on all 4 sides
    add_plane("FK_ClothSkirtF", (1.72, 0.30), (0.0, -0.562, 0.650), col, mat_tablecloth, rot_deg=(90, 0, 0))
    add_plane("FK_ClothSkirtB", (1.72, 0.30), (0.0, 0.562, 0.650), col, mat_tablecloth, rot_deg=(-90, 0, 0))
    add_plane("FK_ClothSkirtL", (1.12, 0.30), (-0.862, 0.0, 0.650), col, mat_tablecloth, rot_deg=(90, 0, -90))
    add_plane("FK_ClothSkirtR", (1.12, 0.30), (0.862, 0.0, 0.650), col, mat_tablecloth, rot_deg=(90, 0, 90))

    # Glossy white serving platter matching hook-2.mp4 (center at X=0, Y=-0.02, top Z=0.816 -> zero Z-fighting!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.31, depth=0.016, location=(0.0, -0.02, 0.809))
    platter = bpy.context.active_object
    platter.name = "FK_WhitePlatter"
    platter.scale = (1.15, 0.72, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = platter.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.006
    bv.segments = 3
    bpy.ops.object.modifier_apply(modifier=bv.name)
    for p in platter.data.polygons:
        p.use_smooth = True
    platter.data.materials.append(mat_platter)
    link_to(platter, col)

    # Extra decorative striped paper straws lying behind the platter (just like hook-2.mp4!)
    straw_specs = [
        ("FK_DecoStraw1", (-0.18, 0.25, 0.808), (0, 90, 6), mat_straw_y),
        ("FK_DecoStraw2", (-0.12, 0.29, 0.808), (0, 90, -3), mat_straw_g),
        ("FK_DecoStraw3", (0.14, 0.27, 0.808), (0, 90, 4), mat_straw_y),
        ("FK_DecoStraw4", (0.20, 0.31, 0.808), (0, 90, -5), mat_straw_g),
    ]
    for sname, sloc, srot, smat in straw_specs:
        add_cyl(sname, 0.0055, 0.22, sloc, col, smat, rot_deg=srot, segs=16)

    # 5. Hanging warm brass & opal-glass pendant lamp over table (high enough not to block cameras!)
    add_cyl("FK_PendantCord", 0.006, 0.72, (0.0, 0.0, 2.68), col, mat_steel_dark, segs=12)
    add_cyl("FK_PendantShade", 0.22, 0.14, (0.0, 0.0, 2.30), col, mat_brass, segs=32)
    add_cyl("FK_PendantBulb", 0.16, 0.04, (0.0, 0.0, 2.23), col, mat_warm_lamp, segs=24)

    # 6. Countertop decor, warm bokeh fairy lights, floating right-wall shelves, framed art & dining chairs!
    potted_gltf = STUDIO_ROOT / "assets" / "props" / "potted_plant_01" / "potted_plant_01_2k.gltf"
    if potted_gltf.exists():
        ed.import_gltf_to_collection(potted_gltf, "Set_FestiveKitchen", location=(-1.85, 2.08, 0.93), rotation_deg=(0, 0, 25), scale=0.85)
        ed.import_gltf_to_collection(potted_gltf, "Set_FestiveKitchen", location=(3.02, 1.05, 1.88), rotation_deg=(0, 0, -45), scale=0.58)
    # Ceramic bowl + coffee canister on right counter
    add_cyl("FK_DecorBowl", 0.13, 0.09, (1.12, 2.02, 0.975), col, make_solid_mat("FK_BowlCream", "#ece6d8", roughness=0.18, coat=0.5))
    add_cyl("FK_CoffeeJar1", 0.055, 0.15, (-0.98, 2.18, 1.005), col, make_solid_mat("FK_JarRed", "#b8242a", roughness=0.16, coat=0.7))
    add_cyl("FK_CoffeeJar2", 0.048, 0.12, (-0.82, 2.22, 0.990), col, make_solid_mat("FK_JarGold", "#d9a83c", roughness=0.22, metallic=0.85))

    # Rich wooden floating shelves on Right Wall (X=+3.10) so side shots (S6 f=236..276) look 100% lived-in & cinematic!
    add_box("FK_RightShelf1", (0.24, 1.65, 0.042), (3.08, 0.65, 1.84), col, mat_oak_dark, bevel_w=0.006)
    add_box("FK_RightShelf2", (0.24, 1.65, 0.042), (3.08, 0.65, 1.38), col, mat_oak_dark, bevel_w=0.006)
    # Decorative jars, stacked plates & mugs on right shelves
    mat_cer_w = make_solid_mat("FK_ShelfWhite", "#f2efe8", roughness=0.15, coat=0.7)
    mat_cer_g = make_solid_mat("FK_ShelfGreen", "#267a48", roughness=0.18, coat=0.6)
    mat_cer_r = make_solid_mat("FK_ShelfRed", "#c4242c", roughness=0.16, coat=0.7)
    for j_i, (jy, jz, jr, jh, jm) in enumerate([
        (0.10, 1.46, 0.055, 0.13, mat_cer_w),
        (0.28, 1.45, 0.050, 0.11, mat_cer_r),
        (0.55, 1.43, 0.10, 0.045, mat_cer_w),
        (0.85, 1.46, 0.052, 0.12, mat_cer_g),
        (0.25, 1.92, 0.058, 0.14, mat_cer_g),
        (0.52, 1.90, 0.050, 0.10, mat_cer_r),
    ]):
        add_cyl(f"FK_ShelfDecor_{j_i}", jr, jh, (3.06, jy, jz), col, jm)

    # Framed wall painting / Speed #7 art on Right Wall + cozy wooden sideboard below shelves
    add_box("FK_RightSideboard", (0.44, 1.55, 0.82), (2.98, 0.65, 0.41), col, mat_sage_cab, bevel_w=0.010)
    add_box("FK_RightSideTop", (0.48, 1.62, 0.04), (2.98, 0.65, 0.84), col, mat_marble, bevel_w=0.006)
    add_box("FK_WallArtFrame", (0.03, 0.56, 0.68), (3.18, -0.55, 1.62), col, mat_oak_dark, bevel_w=0.006)
    add_plane("FK_WallArtCanvas", (0.48, 0.60), (3.162, -0.55, 1.62), col, mat_fridge_note, rot_deg=(90, 0, -90))

    # Warm golden festive fairy string lights draped along upper cabinets (creates gorgeous cinematic bokeh orbs!)
    mat_fairy = make_solid_mat("FK_FairyBulbGlow", "#ffda82", roughness=0.15, emit=14.0)
    for fi in range(18):
        fx = -2.15 + fi * 0.255
        if -0.48 < fx < 0.48:
            # Arch slightly higher over the fridge cabinet
            fz = 2.22 + 0.06 * math.sin(fi * 1.1)
            fy = 1.78
        else:
            fz = 1.62 - 0.08 * abs(math.sin(fi * 0.75))
            fy = 2.04
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.016, location=(fx, fy, fz))
        bulb = bpy.context.active_object
        bulb.name = f"FK_FairyBulb_{fi:02d}"
        bulb.data.materials.append(mat_fairy)
        link_to(bulb, col)

    # Reusable Sculta dining chairs tucked on left & right ends of table (out of blast path, rich realism!)
    try:
        sp.load_prop("prop_restaurant_chair", col, location=(-1.12, 0.0, 0.0), rot_z_deg=90.0, scale=0.95, instance_name="FK_ChairLeft")
        sp.load_prop("prop_restaurant_chair", col, location=(1.12, 0.0, 0.0), rot_z_deg=-90.0, scale=0.95, instance_name="FK_ChairRight")
    except Exception as ex:
        print("Chair skip:", ex)

    # Pack all textures cleanly into permanent reusable .blend
    bpy.ops.file.pack_all()
    out_blend = SETS_DIR / "festive_kitchen.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"SAVED PERMANENT SET: {out_blend}")


if __name__ == "__main__":
    build_festive_kitchen()
