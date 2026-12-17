"""Empire Cinema 2.5 — Build & Save Permanent Photorealistic Sets for `speed_balloon` (and future videos!):
1. `empire-studio-blender/sets/speed_bedroom.blend` (Collection: `Set_SpeedBedroom` + `Set_SpeedWallBreakaway`)
2. `empire-studio-blender/sets/soccer_stadium.blend` (Collection: `Set_SoccerStadium`)

Uses Poly Haven 2K PBR textures, 3D photogrammetric foliage, Sculta watertight props,
canonical extras via Collection Instancing (zero purple), and zero Z-fighting!
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_balloon"
TEX_DIR = PROJ_DIR / "textures"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))

import empire_director as ed
import sculta_props as sp
import canonical_cast as cc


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


def make_solid_mat(name, hex_col, roughness=0.5, metallic=0.0, emit_strength=0.0, coat=0.0):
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
    if emit_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def make_image_mat(name, img_path: Path, roughness=0.45, emit_strength=0.0, bump_strength=0.0, bump_scale=180.0):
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
    if bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.004
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def import_polyhaven_foliage(folder_name: str, col_name: str, loc, rot_z=0.0, scale=1.0):
    fdir = ed.ASSETS_DIR / "foliage" / folder_name
    gltfs = list(fdir.glob("*.gltf")) + list(fdir.glob("*.glb"))
    if not gltfs:
        return None
    return ed.import_gltf_to_collection(gltfs[0], col_name, location=loc, rotation_deg=(0, 0, rot_z), scale=scale)


# ==============================================================================
# SET 1: ISHOWSPEED'S STREAMING BEDROOM (matches hook-6.mp4 + breakaway left wall!)
# ==============================================================================
def build_speed_bedroom():
    print("[Set 1] Building speed_bedroom.blend ...")
    ed.clear_scene()
    col = make_col("Set_SpeedBedroom")
    col_brk = make_col("Set_SpeedWallBreakaway")

    # Materials (Poly Haven 2K PBR + bespoke room graphics)
    m_wood = ed.make_polyhaven_pbr_mat("SpeedRoom_WoodFloor", "oak_wood_planks", uv_scale=(3.5, 3.5), roughness_mult=0.85, tint=(0.35, 0.28, 0.22, 1.0))
    m_wall = ed.make_polyhaven_pbr_mat("SpeedRoom_DarkWall", "beige_wall_001", uv_scale=(3.0, 2.0), roughness_mult=1.0, normal_strength=0.40, tint=(0.015, 0.017, 0.024, 1.0))
    # Force deep matte charcoal walls matching hook-6.mp4!
    for nd in m_wall.node_tree.nodes:
        if nd.type == "MIX" and nd.blend_type == "MULTIPLY":
            nd.inputs["Factor"].default_value = 0.94
    m_brick_ext = ed.make_polyhaven_pbr_mat("SpeedRoom_ExtBrick", "red_brick_03", uv_scale=(3.0, 2.2), roughness_mult=0.95)
    m_ceil = make_solid_mat("SpeedRoom_Ceiling", "#e6e8ec", roughness=0.82)
    m_trim = make_solid_mat("SpeedRoom_TrimWhite", "#d8dce2", roughness=0.42)
    m_black_wood = make_solid_mat("SpeedRoom_ShelfBlack", "#121318", roughness=0.38)
    m_bed_frame = make_solid_mat("SpeedRoom_BedFrame", "#2a2c34", roughness=0.68)
    m_bed_sheet = make_solid_mat("SpeedRoom_BedDuvet", "#525662", roughness=0.86)
    m_pillow = make_solid_mat("SpeedRoom_Pillow", "#8a8f9a", roughness=0.88)
    m_throw = make_solid_mat("SpeedRoom_ThrowBlanket", "#dcdde2", roughness=0.90)
    m_neon_red = make_solid_mat("SpeedRoom_NeonRed", "#ff2a20", roughness=0.15, emit_strength=9.0)
    m_neon_orange = make_solid_mat("SpeedRoom_NeonOrange", "#ff7714", roughness=0.15, emit_strength=7.5)
    m_neon_cyan = make_solid_mat("SpeedRoom_NeonCyan", "#78e0ff", roughness=0.15, emit_strength=7.5)
    m_glass = make_solid_mat("SpeedRoom_WinGlass", "#d8ecff", roughness=0.05)
    m_glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.24
    if "Transmission Weight" in m_glass.node_tree.nodes["Principled BSDF"].inputs:
        m_glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.90

    m_carpet = make_image_mat("SpeedRoom_SoccerCarpet", TEX_DIR / "speed_carpet_pitch.png", roughness=0.92, bump_strength=0.18, bump_scale=320.0)
    m_anime = make_image_mat("SpeedRoom_AnimeFrame", TEX_DIR / "speed_anime_frame.png", roughness=0.22, emit_strength=1.55)
    m_neon_panel = make_image_mat("SpeedRoom_NeonPanel", TEX_DIR / "speed_neon_wall.png", roughness=0.28, emit_strength=2.40)
    m_jersey = make_image_mat("SpeedRoom_JerseyFrame", TEX_DIR / "speed_jersey_frame.png", roughness=0.35, emit_strength=0.25)

    # Room floor (Z = -0.05..0.0) + soccer carpet (Z = 0.002..0.014 — ZERO Z-fighting!)
    add_box("Room_WoodFloor", (6.2, 6.4, 0.10), (0.0, -0.2, -0.05), col, m_wood)
    add_box("Room_SoccerCarpet", (4.5, 4.6, 0.012), (0.0, -0.15, 0.008), col, m_carpet, bevel_w=0.004)

    # Ceiling + crown molding + recessed LED cove strip (matches hook-6.mp4 white coffered ceiling!)
    add_box("Room_Ceiling", (6.2, 6.4, 0.14), (0.0, -0.2, 3.12), col, m_ceil)
    add_box("Room_Crown_Back", (5.7, 0.14, 0.12), (0.0, 2.53, 2.99), col, m_trim)
    add_box("Room_Crown_Right", (0.14, 5.8, 0.12), (2.73, -0.2, 2.99), col, m_trim)
    add_box("Room_Baseboard_Back", (5.6, 0.03, 0.11), (0.0, 2.57, 0.055), col, m_black_wood)

    # Back Wall (Y = +2.65)
    add_box("Room_Wall_Back", (5.9, 0.16, 3.15), (0.0, 2.66, 1.55), col, m_wall)
    # Right Wall (X = +2.85) with ISHOWSPEED + 7 Neon Sign!
    add_box("Room_Wall_Right", (0.16, 6.0, 3.15), (2.86, -0.2, 1.55), col, m_wall)
    # Front Wall behind camera (Y = -3.35) so reflections on glossy blue balloon look like a real room!
    add_box("Room_Wall_Front", (6.0, 0.16, 3.15), (0.0, -3.35, 1.55), col, m_wall)

    # RIGHT WALL NEON SIGNAGE ("ISHOWSPEED" + Giant "7"!) angled cleanly into camera view!
    add_box("Sign_NeonBackFrame", (0.06, 2.15, 2.10), (2.74, 0.85, 1.62), col, m_black_wood, bevel_w=0.012)
    add_plane("Sign_NeonArt", (2.06, 2.02), (2.705, 0.85, 1.62), col, m_neon_panel, rot_deg=(90, 0, -90))
    # Glowing red/orange perimeter neon tubes
    add_box("NeonTube_Top", (0.028, 2.16, 0.035), (2.70, 0.85, 2.67), col, m_neon_red)
    add_box("NeonTube_Bot", (0.028, 2.16, 0.035), (2.70, 0.85, 0.57), col, m_neon_orange)
    add_box("NeonTube_L", (0.028, 0.035, 2.10), (2.70, -0.23, 1.62), col, m_neon_red)
    add_box("NeonTube_R", (0.028, 0.035, 2.10), (2.70, 1.93, 1.62), col, m_neon_orange)

    # Also mount a vivid compact "ISHOWSPEED 7" neon poster on back-right wall (visible right in S1!)
    add_box("Sign_BackNeonFrame", (1.02, 0.06, 1.06), (1.58, 2.545, 2.04), col, m_black_wood, bevel_w=0.012)
    add_plane("Sign_BackNeonArt", (0.94, 0.98), (1.58, 2.505, 2.04), col, m_neon_panel, rot_deg=(90, 0, 0))
    add_box("BackNeon_Top", (1.02, 0.025, 0.025), (1.58, 2.50, 2.57), col, m_neon_red)
    add_box("BackNeon_Bot", (1.02, 0.025, 0.025), (1.58, 2.50, 1.51), col, m_neon_orange)

    # BACK WALL: MODERN BED + ICONIC GLOWING ANIME STRAW-HAT FRAME!
    add_box("Bed_Base", (1.92, 2.05, 0.34), (0.05, 1.52, 0.18), col, m_bed_frame, bevel_w=0.018)
    add_box("Bed_Headboard", (1.98, 0.12, 1.18), (0.05, 2.50, 0.62), col, m_bed_frame, bevel_w=0.025)
    add_box("Bed_Mattress", (1.84, 1.96, 0.24), (0.05, 1.50, 0.44), col, m_bed_sheet, bevel_w=0.045)
    add_box("Bed_Duvet", (1.88, 1.42, 0.18), (0.05, 1.24, 0.54), col, m_bed_sheet, bevel_w=0.055)
    add_box("Bed_Throw", (1.15, 0.52, 0.11), (-0.18, 0.95, 0.63), col, m_throw, rot_deg=(0, 0, 12), bevel_w=0.035)
    add_box("Bed_Pillow_L", (0.68, 0.38, 0.18), (-0.36, 2.18, 0.65), col, m_pillow, rot_deg=(18, 0, 4), bevel_w=0.055)
    add_box("Bed_Pillow_R", (0.68, 0.38, 0.18), (0.46, 2.18, 0.65), col, m_pillow, rot_deg=(18, 0, -5), bevel_w=0.055)

    # Glowing Anime Straw-Hat Wall Art centered directly above the bed (raised cleanly so visible above balloon!)
    add_box("AnimeFrame_Box", (1.16, 0.07, 1.16), (0.05, 2.545, 2.22), col, m_black_wood, bevel_w=0.015)
    add_plane("AnimeFrame_Art", (1.06, 1.06), (0.05, 2.505, 2.22), col, m_anime, rot_deg=(90, 0, 0))
    # Bright cyan-white LED rim strips around the portrait
    add_box("AnimeLED_T", (1.16, 0.03, 0.03), (0.05, 2.50, 2.79), col, m_neon_cyan)
    add_box("AnimeLED_B", (1.16, 0.03, 0.03), (0.05, 2.50, 1.65), col, m_neon_cyan)
    add_box("AnimeLED_L", (0.03, 0.03, 1.16), (-0.52, 2.50, 2.22), col, m_neon_cyan)
    add_box("AnimeLED_R", (0.03, 0.03, 1.16), (0.62, 2.50, 2.22), col, m_neon_cyan)

    # BACK-LEFT DISPLAY SHELF WITH FRAMED CR7 #7 JERSEY & SOCCER BALL (matches hook-6.mp4!)
    add_box("Shelf_Back", (1.05, 0.04, 2.25), (-1.92, 2.54, 1.15), col, m_black_wood)
    add_box("Shelf_SideL", (0.05, 0.42, 2.25), (-2.42, 2.35, 1.15), col, m_black_wood)
    add_box("Shelf_SideR", (0.05, 0.42, 2.25), (-1.42, 2.35, 1.15), col, m_black_wood)
    for sz in (0.06, 0.58, 1.72, 2.25):
        add_box(f"Shelf_Board_{int(sz*100)}", (1.00, 0.40, 0.04), (-1.92, 2.35, sz), col, m_black_wood)
    add_box("Shelf_LedGlow", (0.94, 0.03, 0.025), (-1.92, 2.22, 1.69), col, m_neon_orange)
    add_plane("Jersey_Art", (0.76, 0.96), (-1.92, 2.50, 1.15), col, m_jersey, rot_deg=(90, 0, 0))
    # Soccer ball on top shelf
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.14, location=(-1.92, 2.32, 1.88))
    sball = bpy.context.active_object
    sball.name = "Shelf_SoccerBall"
    for p in sball.data.polygons:
        p.use_smooth = True
    sball.data.materials.append(make_solid_mat("SoccerBall_W", "#f2f4f7", roughness=0.28, coat=0.35))
    link_to(sball, col)

    # Right nightstand + glowing warm table lamp
    add_box("Nightstand_R", (0.58, 0.48, 0.56), (1.58, 2.28, 0.28), col, m_black_wood, bevel_w=0.012)
    add_box("Lamp_Base", (0.14, 0.14, 0.22), (1.58, 2.28, 0.67), col, m_black_wood)
    add_box("Lamp_Shade", (0.28, 0.28, 0.24), (1.58, 2.28, 0.90), col, make_solid_mat("Lamp_Warm", "#ffca85", roughness=0.6, emit_strength=3.2), bevel_w=0.02)

    # LEFT WALL (X = -2.85): SOLID FRAME + BREAKAWAY BRICK/WINDOW SECTION FOR SHOT 3 EXPLOSION!
    # Permanent wall strips around the breakaway opening (Y = [-1.6, +1.2], Z = [0.2, 2.65])
    add_box("LeftWall_BackPillar", (0.22, 1.55, 3.15), (-2.85, 1.98, 1.55), col, m_wall)
    add_box("LeftWall_FrontPillar", (0.22, 1.85, 3.15), (-2.85, -2.52, 1.55), col, m_wall)
    add_box("LeftWall_Header", (0.22, 2.85, 0.48), (-2.85, -0.20, 2.89), col, m_wall)
    add_box("LeftWall_SillBase", (0.22, 2.85, 0.24), (-2.85, -0.20, 0.12), col, m_wall)

    # Breakaway wall bricks & window glass pieces (moved outward during Shot 3 explosion!)
    # Organized into 18 discrete chunks inside `Set_SpeedWallBreakaway` so animation can blast each with velocity + spin!
    idx = 0
    for row in range(4):
        for col_i in range(4):
            wy = -1.25 + col_i * 0.70
            wz = 0.52 + row * 0.56
            is_win = (row in (1, 2) and col_i in (1, 2))
            if is_win:
                ch = add_box(f"Break_Glass_{idx:02d}", (0.04, 0.66, 0.52), (-2.85, wy, wz), col_brk, m_glass, bevel_w=0.004)
            else:
                mat_c = m_brick_ext if (row + col_i) % 2 == 0 else m_wall
                ch = add_box(f"Break_Brick_{idx:02d}", (0.20, 0.67, 0.53), (-2.85, wy, wz), col_brk, mat_c, bevel_w=0.012)
            idx += 1
    # Window frame mullions (also breakaway!)
    add_box("Break_WinFrame_H", (0.09, 1.44, 0.07), (-2.82, -0.20, 1.36), col_brk, m_trim)
    add_box("Break_WinFrame_V", (0.09, 0.07, 1.14), (-2.82, -0.20, 1.36), col_brk, m_trim)

    # Exterior sunlit lush green yard right outside the breakaway wall (X < -3.5) with open sky gap!
    m_ext_grass = ed.make_polyhaven_pbr_mat("SpeedRoom_ExtGrass", "leafy_grass", uv_scale=(6.0, 6.0), roughness_mult=0.95, tint=ed.hex_to_linear("#2e7424"))
    add_plane("Ext_YardGround", (24.0, 28.0), (-14.0, 0.0, -0.05), col, m_ext_grass)
    import_polyhaven_foliage("jacaranda_tree", "Set_SpeedBedroom", loc=(-9.5, 4.2, -0.05), rot_z=35, scale=1.05)
    import_polyhaven_foliage("tree_small_02", "Set_SpeedBedroom", loc=(-8.8, -4.6, -0.05), rot_z=-20, scale=1.15)
    import_polyhaven_foliage("shrub_01", "Set_SpeedBedroom", loc=(-5.8, -2.2, -0.05), rot_z=15, scale=1.2)

    # Sculta Hero Props loaded right inside bedroom (will be animated by name in animate script!)
    sp.load_prop("prop_gaming_chair", col, location=(1.42, -0.35, 0.014), rot_z_deg=142.0, scale=1.08, instance_name="Hero_GamingChair")
    sp.load_prop("prop_air_pump", col, location=(0.05, -1.25, 0.014), rot_z_deg=0.0, scale=1.15, instance_name="Hero_AirPump")

    # Pack & save permanent reusable set
    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "speed_bedroom.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest}")


# ==============================================================================
# SET 2: SUNLIT PHOTOREALISTIC SOCCER STADIUM (Penalty Spot at (0,0,0), Goal at Y=+11!)
# ==============================================================================
def build_soccer_stadium():
    print("[Set 2] Building soccer_stadium.blend ...")
    ed.clear_scene()
    col = make_col("Set_SoccerStadium")

    # 1. Realistic Striped Stadium Turf Shader (Poly Haven `leafy_grass` micro-normal/roughness + mowed grass stripes!)
    m_turf = bpy.data.materials.new("Stadium_StripedTurf")
    m_turf.use_nodes = True
    nt = m_turf.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Sine wave stripes along Y every ~3.2m
    mul_y = nt.nodes.new("ShaderNodeMath"); mul_y.operation = "MULTIPLY"; mul_y.inputs[1].default_value = 1.95
    sin_y = nt.nodes.new("ShaderNodeMath"); sin_y.operation = "SINE"
    gt = nt.nodes.new("ShaderNodeMapRange"); gt.inputs["From Min"].default_value = -0.15; gt.inputs["From Max"].default_value = 0.15
    nt.links.new(sep.outputs["Y"], mul_y.inputs[0])
    nt.links.new(mul_y.outputs["Value"], sin_y.inputs[0])
    nt.links.new(sin_y.outputs["Value"], gt.inputs["Value"])

    # Noise variation for natural organic grass patches
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.55; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix_s = nt.nodes.new("ShaderNodeMix"); mix_s.data_type = "RGBA"
    mix_s.inputs["A"].default_value = ed.hex_to_linear("#265c1f")  # dark rich mowed emerald
    mix_s.inputs["B"].default_value = ed.hex_to_linear("#3b7d2b")  # sunlit bright mowed emerald
    nt.links.new(gt.outputs["Result"], mix_s.inputs["Factor"])

    # Blend subtle organic patch noise
    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = "RGBA"; mix_n.blend_type = "MULTIPLY"
    mix_n.inputs["Factor"].default_value = 0.18
    nt.links.new(mix_s.outputs["Result"], mix_n.inputs["A"])
    nt.links.new(ns.outputs["Fac"], mix_n.inputs["B"])
    nt.links.new(mix_n.outputs["Result"], bsdf.inputs["Base Color"])

    # Poly Haven leafy_grass normal + roughness detail
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (18.0, 22.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    gdir = ed.ASSETS_DIR / "textures" / "leafy_grass"
    nor_p = next(gdir.glob("*_nor_gl_*"), None)
    rgh_p = next(gdir.glob("*_rough_*"), None)
    if nor_p:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(str(nor_p), check_existing=True)
        tn.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.72
        nt.links.new(tn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if rgh_p:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = bpy.data.images.load(str(rgh_p), check_existing=True)
        tr.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.84

    add_plane("Stadium_Pitch", (46.0, 56.0), (0.0, 4.0, 0.0), col, m_turf)

    # Crisp White Chalk Pitch Lines raised cleanly 6mm above turf (ZERO Z-fighting!)
    m_chalk = make_solid_mat("Stadium_ChalkWhite", "#f4f6f2", roughness=0.92)
    z_l = 0.006
    # Goal line at Y = +11.0
    add_plane("Line_Goal", (34.0, 0.14), (0.0, 11.0, z_l), col, m_chalk)
    # 6-yard box
    add_plane("Line_6yd_Front", (11.2, 0.12), (0.0, 6.2, z_l), col, m_chalk)
    add_plane("Line_6yd_L", (0.12, 4.8), (-5.6, 8.6, z_l), col, m_chalk)
    add_plane("Line_6yd_R", (0.12, 4.8), (5.6, 8.6, z_l), col, m_chalk)
    # 18-yard penalty box (Y = -3.8 to +11.0)
    add_plane("Line_Pen_Front", (24.0, 0.14), (0.0, -3.8, z_l), col, m_chalk)
    add_plane("Line_Pen_L", (0.14, 14.8), (-12.0, 3.6, z_l), col, m_chalk)
    add_plane("Line_Pen_R", (0.14, 14.8), (12.0, 3.6, z_l), col, m_chalk)
    # White Penalty Spot right at (0, 0, 0.007)!
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=0.008, location=(0.0, 0.0, 0.006))
    pspot = bpy.context.active_object
    pspot.name = "Pitch_PenaltySpot"
    pspot.data.materials.append(m_chalk)
    link_to(pspot, col)

    # 2. Hero Sculta Soccer Goal at Y = +11.0 + 3D Woven Net!
    sp.load_prop("prop_soccer_goal", col, location=(0.0, 11.0, 0.0), rot_z_deg=0.0, scale=1.0, instance_name="Stadium_GoalFrame")
    # Crisp translucent diamond-wire goal net mesh (zero Z-fighting, physical thin net bars!)
    m_net = make_solid_mat("Stadium_GoalNet", "#eef1f4", roughness=0.65)
    # Back net vertical + horizontal cords
    for gx in [x * 0.36 for x in range(-9, 10)]:
        add_box(f"Net_BackV_{gx:.2f}", (0.012, 0.012, 2.48), (gx, 12.82, 1.24), col, m_net, rot_deg=(13, 0, 0))
    for gz in [0.22 + z * 0.28 for z in range(8)]:
        y_off = 13.06 - (gz / 2.45) * 0.52
        add_box(f"Net_BackH_{gz:.2f}", (6.58, 0.012, 0.012), (0.0, y_off, gz), col, m_net)
    # Top net cords
    for gx in [x * 0.44 for x in range(-7, 8)]:
        add_box(f"Net_TopY_{gx:.2f}", (0.012, 1.54, 0.012), (gx, 11.77, 2.45), col, m_net)
    # Side net cords (left & right)
    for sx in (-3.30, 3.30):
        for gz in [0.28 + z * 0.32 for z in range(7)]:
            add_box(f"Net_SideH_{sx:.0f}_{gz:.2f}", (0.012, 1.75, 0.012), (sx, 11.92, gz), col, m_net)

    # 3. Glowing Pitch-Side Stadium LED Ad Boards!
    m_ad = make_image_mat("Stadium_AdBoard", TEX_DIR / "stadium_ad_boards.png", roughness=0.25, emit_strength=1.65)
    m_dark_metal = make_solid_mat("Stadium_DarkSteel", "#1d222a", roughness=0.38, metallic=0.72)
    for bx in (-10.0, 0.0, 10.0):
        add_box(f"AdFrame_{bx:.0f}", (9.8, 0.24, 1.15), (bx, 15.6, 0.58), col, m_dark_metal)
        add_plane(f"AdPanel_{bx:.0f}", (9.6, 1.05), (bx, 15.46, 0.58), col, m_ad, rot_deg=(90, 0, 0))

    # 4. Concrete Tiered Stadium Bleachers + Colorful Seats + Steel Roof Canopy + Floodlight Towers!
    m_conc = ed.make_polyhaven_pbr_mat("Stadium_Concrete", "concrete_floor_02", uv_scale=(8.0, 4.0), roughness_mult=0.95)
    m_roof = make_solid_mat("Stadium_RoofWhite", "#e4e8ee", roughness=0.35, metallic=0.30)
    m_flood = make_solid_mat("Stadium_FloodLED", "#fff6e2", roughness=0.10, emit_strength=14.0)
    seat_mats = [
        make_solid_mat("Seat_Blue", "#1c4a9c", roughness=0.45),
        make_solid_mat("Seat_Red", "#b8242c", roughness=0.45),
        make_solid_mat("Seat_Gold", "#d9a520", roughness=0.45),
    ]
    # Back grandstand (Y = 17.5 to 26.5)
    for tier in range(8):
        ty = 17.8 + tier * 1.05
        tz = 0.65 + tier * 0.68
        add_box(f"Stand_Step_{tier}", (36.0, 1.15, 0.72), (0.0, ty, tz - 0.36), col, m_conc)
        add_box(f"Stand_SeatRow_{tier}", (34.0, 0.36, 0.28), (0.0, ty - 0.15, tz + 0.14), col, seat_mats[tier % len(seat_mats)])
    # Back stadium wall & sweeping cantilevered roof
    add_box("Stand_BackWall", (38.0, 0.6, 9.5), (0.0, 26.8, 4.75), col, m_conc)
    add_box("Stand_RoofCanopy", (38.0, 11.5, 0.45), (0.0, 21.8, 9.6), col, m_roof, rot_deg=(-8, 0, 0))
    # Side stands (left & right for wide angle framing!)
    for side in (-1, 1):
        for tier in range(5):
            sx = side * (17.5 + tier * 1.1)
            sz = 0.6 + tier * 0.65
            add_box(f"SideStand_{side}_{tier}", (1.2, 34.0, 0.70), (sx, 5.0, sz - 0.35), col, m_conc)
            add_box(f"SideSeat_{side}_{tier}", (0.38, 32.0, 0.26), (sx - side * 0.18, 5.0, sz + 0.13), col, seat_mats[(tier + 1) % 3])

    # 2 Iconic Stadium Floodlight Towers left & right behind stands (Fog Glow Bloom!)
    for side in (-1, 1):
        tx = side * 16.5
        add_box(f"FloodTower_Pole_{side}", (0.75, 0.75, 16.5), (tx, 23.0, 8.25), col, m_dark_metal)
        add_box(f"FloodTower_Head_{side}", (4.4, 0.65, 2.2), (tx, 22.6, 16.4), col, m_dark_metal, rot_deg=(24, 0, -side * 16))
        add_box(f"FloodTower_LED_{side}", (4.0, 0.12, 1.85), (tx - side * 0.1, 22.25, 16.25), col, m_flood, rot_deg=(24, 0, -side * 16))

    # 5. Instanced Canonical Extras Cheering in the Grandstand (ZERO purple — Collection Instancing!)
    extras_col = make_col("Stadium_Extras_Src")
    extras_col.hide_render = True
    extras_col.hide_viewport = True
    extra_ids = ["student_liam", "student_chloe", "student_noah", "student_zoe", "student_ethan", "student_sofia", "student_tyler", "student_lily"]
    src_cols = []
    for eid in extra_ids:
        try:
            ec = make_col(f"Src_{eid}", parent=extras_col)
            ch = cc.load_canonical_character(eid, expression="bigHappy", location=(0, 0, 0), rot_z_deg=0.0, scale=0.30, col_name=ec.name)
            cc.pose_joint(ch, "shoulder_L", (-135, 0, 14))
            cc.pose_joint(ch, "shoulder_R", (-140, 0, -14))
            src_cols.append(ec)
        except Exception as exc:
            print(f"[warn] extra {eid}: {exc}")

    rng = random.Random(77)
    if src_cols:
        for i in range(34):
            tier = rng.randint(0, 6)
            cx = rng.uniform(-14.5, 14.5)
            cy = 17.8 + tier * 1.05
            cz = 0.65 + tier * 0.68
            sc = src_cols[i % len(src_cols)]
            inst = bpy.data.objects.new(f"Fan_{i:02d}", None)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = sc
            inst.location = Vector((cx, cy, cz))
            inst.rotation_euler = Euler((0, 0, math.radians(rng.uniform(-18, 18))), "XYZ")
            col.objects.link(inst)

    # 6. Photogrammetric 3D Poly Haven Grass Tufts & Distant Trees via Collection Instancing (1x VRAM!)
    fol_src = make_col("Stadium_Foliage_Src")
    fol_src.hide_render = True
    fol_src.hide_viewport = True

    def instance_foliage(folder_name, tag, placements):
        src_c = make_col(f"SrcFol_{tag}", parent=fol_src)
        root_o = import_polyhaven_foliage(folder_name, src_c.name, loc=(0, 0, 0), rot_z=0.0, scale=1.0)
        if not root_o:
            return
        for idx_p, (px, py, sc) in enumerate(placements):
            inst = bpy.data.objects.new(f"Inst_{tag}_{idx_p:02d}", None)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = src_c
            inst.location = Vector((px, py, 0.0))
            inst.rotation_euler = Euler((0, 0, math.radians(rng.uniform(0, 360))), "XYZ")
            inst.scale = (sc, sc, sc)
            col.objects.link(inst)

    instance_foliage("grass_bermuda_01", "Grass", [
        (-4.8, -1.6, 1.3), (4.6, -1.2, 1.25), (-6.2, 3.8, 1.4), (6.5, 4.4, 1.35),
        (-3.2, -3.5, 1.1), (3.4, -3.2, 1.1), (-8.5, 9.8, 1.5), (8.8, 9.5, 1.5),
    ])
    instance_foliage("jacaranda_tree", "Tree", [
        (-24.0, 24.0, 1.35), (24.0, 24.0, 1.4), (-22.0, -8.0, 1.25), (22.0, -8.0, 1.25),
    ])

    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "soccer_stadium.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest}")


if __name__ == "__main__":
    build_speed_bedroom()
    build_soccer_stadium()
    print("ALL_SETS_BUILT_OK")
