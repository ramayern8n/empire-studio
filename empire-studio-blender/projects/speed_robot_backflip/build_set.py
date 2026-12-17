"""Empire Cinema 2.5 — Build & Save Permanent Photorealistic Set:
`empire-studio-blender/sets/frl_robot_arena.blend` (Collection: `Set_FRLArena`)

Faithful recreation of the FRL Humanoid Robot Fighting Octagon Cage from `hook-4.mp4`:
- Dark speckled rubber MMA octagon floor (`concrete_floor_02` tuned) + swappable mint `F : R L` clean/cracked decals
- 8 padded black steel octagon posts + realistic metallic diamond chain-link fence panels (procedural alpha cutout)
- Overhead aluminum Sculta stage lighting truss square (`prop_arena_truss.glb`) + bright LED softboxes
- Giant rear FRL LED jumbotron (swappable `FRL LIVE` -> `NEW KING: BOT #7`) + flanking `ENERGY SUPPLY` banners
- Packed arena crowd behind the cage using canonical `cast/extras/*.glb` via Collection Instancing (zero purple!)
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_robot_backflip"
TEX_DIR = PROJ_DIR / "textures"
SETS_DIR = STUDIO_ROOT / "sets"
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


def add_cyl(name, radius, depth, loc, col, mat=None, rot_deg=(0, 0, 0), segs=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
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


def make_solid_mat(name, hex_col, roughness=0.45, metallic=0.0, emit_strength=0.0, coat=0.0):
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


def make_image_mat(name, img_path: Path, emit_strength=0.0, roughness=0.35, use_alpha=False):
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
    bsdf.inputs["Roughness"].default_value = roughness
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def make_chainlink_mat():
    """Realistic dark metallic diamond chain-link cage mesh (Cycles sharp alpha cutout, 100% see-through holes!)."""
    mat = bpy.data.materials.new("FRL_ChainLinkMesh")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])

    bsdf.inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.28

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # Rotate UV 45 deg and tile cleanly for authentic MMA cage diamond chain-link (~6-7 cm diamonds)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    mp.inputs["Scale"].default_value = (26.0, 20.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Brick texture with Mortar = White (1.0) and Bricks = Black (0.0) -> Color output is crisp diamond wire mask!
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.065
    brick.inputs["Mortar Smooth"].default_value = 0.02
    brick.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1.0)
    brick.inputs["Color2"].default_value = (0.0, 0.0, 0.0, 1.0)
    brick.inputs["Mortar"].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])

    # Color output = 1.0 on metallic wire, 0.0 inside transparent diamond holes!
    nt.links.new(brick.outputs["Color"], mix.inputs["Fac"])
    return mat


def make_rubber_mat_floor():
    """Speckled medium-dark rubber MMA cage floor using Poly Haven concrete_floor_02 PBR + speckled micro-grain."""
    mat = ed.make_polyhaven_pbr_mat(
        "FRL_RubberMatFloor",
        "concrete_floor_02",
        uv_scale=(7.0, 7.0),
        roughness_mult=1.08,
        normal_strength=0.35,
    )
    # Slightly darken/cool tint to match the iconic grey rubber mat in hook-4.mp4
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf and bsdf.inputs["Base Color"].is_linked:
        src = bsdf.inputs["Base Color"].links[0].from_socket
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.55
        hsv.inputs["Value"].default_value = 0.72
        nt.links.new(src, hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def build_frl_arena():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=28, exposure=0.12, look="AgX - Punchy")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.14, rot_z_deg=20.0, bg_visible=False)

    col_set = make_col("Set_FRLArena")
    col_crowd = make_col("Set_FRLCrowd", parent=col_set)

    # Materials
    mat_floor = make_rubber_mat_floor()
    mat_outer_floor = ed.make_polyhaven_pbr_mat("FRL_OuterConcrete", "asphalt_02", uv_scale=(10.0, 10.0), roughness_mult=1.15)
    mat_wall_dark = ed.make_polyhaven_pbr_mat("FRL_ArenaWall", "asphalt_02", uv_scale=(5.0, 3.0), roughness_mult=1.20)
    # Darken arena walls to cool industrial charcoal-slate matching hook-4.mp4
    w_nt = mat_wall_dark.node_tree
    w_bsdf = next((n for n in w_nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if w_bsdf and w_bsdf.inputs["Base Color"].is_linked:
        w_src = w_bsdf.inputs["Base Color"].links[0].from_socket
        w_hsv = w_nt.nodes.new("ShaderNodeHueSaturation")
        w_hsv.inputs["Saturation"].default_value = 0.25
        w_hsv.inputs["Value"].default_value = 0.28
        w_nt.links.new(w_src, w_hsv.inputs["Color"])
        w_nt.links.new(w_hsv.outputs["Color"], w_bsdf.inputs["Base Color"])
    mat_steel_black = make_solid_mat("FRL_SteelBlack", "#14171D", roughness=0.32, metallic=0.82)
    mat_pad_black = make_solid_mat("FRL_PadBlack", "#121418", roughness=0.58, metallic=0.05)
    mat_mint_neon = make_solid_mat("FRL_MintNeon", "#5EF5A8", roughness=0.15, emit_strength=6.5)
    mat_cyan_neon = make_solid_mat("FRL_CyanNeon", "#24E2FF", roughness=0.15, emit_strength=7.0)
    mat_bezel = make_solid_mat("FRL_ScreenBezel", "#0C0E12", roughness=0.35, metallic=0.65)
    mat_chainlink = make_chainlink_mat()

    # 1. Outer Arena Floor + Dark Industrial Arena Enclosure (18m x 18m x 6.8m)
    add_plane("OuterArenaFloor", (20.0, 20.0), (0.0, 0.0, -0.04), col_set, mat_outer_floor)
    add_box("ArenaWall_Back",  (20.0, 0.35, 7.2), (0.0,  7.2, 3.55), col_set, mat_wall_dark)
    add_box("ArenaWall_Front", (20.0, 0.35, 7.2), (0.0, -7.2, 3.55), col_set, mat_wall_dark)
    add_box("ArenaWall_Left",  (0.35, 16.0, 7.2), (-7.8, 0.0, 3.55), col_set, mat_wall_dark)
    add_box("ArenaWall_Right", (0.35, 16.0, 7.2), ( 7.8, 0.0, 3.55), col_set, mat_wall_dark)
    add_plane("ArenaCeiling",  (18.0, 16.0), (0.0, 0.0, 6.8), col_set, mat_steel_black, rot_deg=(180, 0, 0))

    # 2. Octagonal MMA Fighting Floor Platform (R = 4.10 m, top surface at EXACT z = 0.0!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=4.15, depth=0.08, location=(0.0, 0.0, -0.04))
    oct_flr = bpy.context.active_object
    oct_flr.name = "FRL_OctagonFloor"
    oct_flr.rotation_euler = Euler((0.0, 0.0, math.radians(22.5)), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    oct_flr.data.materials.append(mat_floor)
    link_to(oct_flr, col_set)

    # Outer rubber trim curb around octagon edge
    mat_decal_clean = make_image_mat("FRL_FloorDecal_Clean", TEX_DIR / "floor_frl_clean.png", emit_strength=0.18, roughness=0.45, use_alpha=True)
    mat_decal_cracked = make_image_mat("FRL_FloorDecal_Cracked", TEX_DIR / "floor_frl_cracked.png", emit_strength=0.85, roughness=0.40, use_alpha=True)
    decal_clean = add_plane("FloorDecal_Clean", (5.4, 5.4), (0.0, 0.15, 0.006), col_set, mat_decal_clean)
    decal_clean.visible_shadow = False
    decal_cracked = add_plane("FloorDecal_Cracked", (5.4, 5.4), (0.0, 0.15, 0.008), col_set, mat_decal_cracked)
    decal_cracked.visible_shadow = False
    decal_cracked.hide_render = True
    decal_cracked.hide_viewport = True

    # 3. 8 Octagon Posts + Top/Bottom Rails + Realistic Chain-Link Panels (R = 3.85 m, H = 1.78 m matching hook-4.mp4!)
    cage_r = 3.85
    cage_h = 1.78
    verts = []
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        verts.append(Vector((cage_r * math.cos(ang), cage_r * math.sin(ang), 0.0)))

    for i in range(8):
        p0 = verts[i]
        p1 = verts[(i + 1) % 8]
        # Corner steel post + padded corner sleeve + mint neon ring
        add_cyl(f"CagePost_{i}", 0.068, cage_h + 0.12, (p0.x, p0.y, (cage_h + 0.12) * 0.5), col_set, mat_steel_black, segs=14)
        add_cyl(f"CagePad_{i}",  0.095, cage_h - 0.18, (p0.x, p0.y, cage_h * 0.5), col_set, mat_pad_black, segs=12)
        add_cyl(f"CageRing_{i}", 0.102, 0.045, (p0.x, p0.y, cage_h - 0.12), col_set, mat_mint_neon, segs=14)

        # Panel between p0 and p1
        mid = (p0 + p1) * 0.5
        edge = p1 - p0
        span = edge.length
        yaw = math.degrees(math.atan2(edge.y, edge.x))

        # Top padded rail + bottom steel rail + mid vertical brace
        add_box(f"CageRailTop_{i}", (span, 0.095, 0.095), (mid.x, mid.y, cage_h), col_set, mat_pad_black, rot_deg=(0, 0, yaw), bevel_w=0.015)
        add_box(f"CageRailBot_{i}", (span, 0.085, 0.12),  (mid.x, mid.y, 0.06),   col_set, mat_steel_black, rot_deg=(0, 0, yaw))
        # Chain-link wire panel (plane facing inward/outward along edge)
        mesh_panel = add_plane(
            f"CageMeshPanel_{i}",
            (span - 0.12, cage_h - 0.16),
            (mid.x, mid.y, cage_h * 0.5 + 0.02),
            col_set,
            mat_chainlink,
            rot_deg=(90.0, 0.0, yaw),
        )
        mesh_panel.visible_shadow = False  # clean light transmission while casting crisp metallic specular highlights!

    # 4. Overhead Sculta Aluminum Lighting Truss Square (z = 3.42 m) — matching hook-4.mp4's iconic light rig!
    truss_z = 3.42
    truss_off = 2.08
    sp.load_prop("prop_arena_truss", col_set, location=(0.0,  truss_off, truss_z), rot_z_deg=0.0,   scale=1.0, instance_name="Truss_Back")
    sp.load_prop("prop_arena_truss", col_set, location=(0.0, -truss_off, truss_z), rot_z_deg=180.0, scale=1.0, instance_name="Truss_Front")
    sp.load_prop("prop_arena_truss", col_set, location=(-truss_off, 0.0, truss_z), rot_z_deg=90.0,  scale=1.0, instance_name="Truss_Left")
    sp.load_prop("prop_arena_truss", col_set, location=( truss_off, 0.0, truss_z), rot_z_deg=-90.0, scale=1.0, instance_name="Truss_Right")

    # 4 corner suspension chains/cables up to ceiling
    for sx in (-truss_off, truss_off):
        for sy in (-truss_off, truss_off):
            add_cyl(f"TrussHanger_{sx:.0f}_{sy:.0f}", 0.028, 3.4, (sx, sy, truss_z + 1.7), col_set, mat_steel_black, segs=8)

    # 5. Giant Rear LED Jumbotrons + Flanking "ENERGY SUPPLY" Banners (y = +5.6 m)
    mat_scr_live = make_image_mat("FRL_Screen_Live", TEX_DIR / "screen_frl_live.png", emit_strength=2.2, roughness=0.22)
    mat_scr_king = make_image_mat("FRL_Screen_Bot7", TEX_DIR / "screen_bot7_king.png", emit_strength=3.0, roughness=0.22)
    mat_banner_es = make_image_mat("FRL_Banner_Energy", TEX_DIR / "banner_energy_supply.png", emit_strength=2.0, roughness=0.25)

    # Main Jumbotron housing + swappable screens (offset 2 cm to avoid Z-fighting; raised cleanly above cage rail!)
    add_box("Jumbotron_Frame", (4.95, 0.24, 2.75), (0.0, 5.75, 2.85), col_set, mat_bezel, bevel_w=0.03)
    scr_live = add_plane("Screen_FRL_Live", (4.65, 2.50), (0.0, 5.61, 2.85), col_set, mat_scr_live, rot_deg=(90.0, 0.0, 0.0))
    scr_king = add_plane("Screen_Bot7_King", (4.65, 2.50), (0.0, 5.59, 2.85), col_set, mat_scr_king, rot_deg=(90.0, 0.0, 0.0))
    scr_king.hide_render = True
    scr_king.hide_viewport = True

    # Flanking ENERGY SUPPLY banners (angled inward like hook-4.mp4!)
    for side, sgn in (("Left", -1.0), ("Right", 1.0)):
        bx = sgn * 3.85
        by = 4.65
        yaw = -sgn * 26.0
        add_box(f"SideBannerFrame_{side}", (2.65, 0.16, 0.72), (bx, by + 0.08, 3.05), col_set, mat_bezel, rot_deg=(0, 0, yaw))
        add_plane(f"SideBanner_{side}", (2.50, 0.62), (bx - sgn * 0.04, by - 0.02, 3.05), col_set, mat_banner_es, rot_deg=(90.0, 0.0, yaw))
        # Glowing vertical neon light pillars framing the jumbotron
        add_box(f"NeonPillar_{side}", (0.10, 0.10, 4.6), (sgn * 2.68, 5.52, 2.3), col_set, mat_cyan_neon if sgn > 0 else mat_mint_neon)

    # 6. Arena Crowd Behind the Cage (14 canonical extras via Collection Instancing — ZERO purple!)
    extra_ids = ["student_liam", "student_chloe", "student_noah", "student_zoe", "student_ethan", "student_sofia", "student_tyler"]
    proto_cols = {}
    proto_root = make_col("_CrowdPrototypes", parent=col_set)
    for eid in extra_ids:
        ch = cc.load_canonical_character(eid, expression="amazed", location=(0, 0, 0), rot_z_deg=0.0)
        pcol = ch["collection"]
        if pcol.name in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.unlink(pcol)
        if pcol.name not in proto_root.children:
            proto_root.children.link(pcol)
        # Raise arms slightly on half the crowd for hype cheering silhouette!
        if eid in ("student_liam", "student_noah", "student_tyler"):
            cc.pose_joint(ch, "arm_upper_L", (135, 0, -18))
            cc.pose_joint(ch, "arm_upper_R", (135, 0, 18))
        else:
            cc.pose_joint(ch, "arm_upper_L", (35, 0, -10))
            cc.pose_joint(ch, "arm_upper_R", (35, 0, 10))
        proto_cols[eid] = pcol
    # Hide prototypes from render (only instanced Empties render!)
    proto_root.hide_render = True
    proto_root.hide_viewport = True

    rng = random.Random(42)
    # Place 14 spectators around the rear & left/right outside the cage (angles 15..165 deg = behind & sides!)
    for idx in range(14):
        ang_deg = 12.0 + idx * (156.0 / 13.0) + rng.uniform(-3.0, 3.0)
        rad = rng.uniform(4.25, 4.85)
        ang = math.radians(ang_deg)
        cx = rad * math.cos(ang)
        cy = rad * math.sin(ang)
        # Face toward center (0, 0): characters face -Y at rot_z=0, so facing (0,0) from (cx,cy) is atan2(-cy,-cx) + 90 deg
        face_yaw = math.degrees(math.atan2(-cy, -cx)) + 90.0 + rng.uniform(-12.0, 12.0)
        eid = extra_ids[idx % len(extra_ids)]
        inst = bpy.data.objects.new(f"Crowd_{idx:02d}_{eid}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = proto_cols[eid]
        inst.location = Vector((cx, cy, -0.04))
        inst.rotation_euler = Euler((0.0, 0.0, math.radians(face_yaw)), "XYZ")
        sc = rng.uniform(0.94, 1.08)
        inst.scale = (sc, sc, sc)
        col_crowd.objects.link(inst)

    # 7. Cinema Arena Lighting (matching hook-4.mp4 bright overhead softboxes + cool cyan/mint rim depth!)
    l_key = ed.add_area_light("Arena_TopSoft_Main", (0.0, -0.8, 3.25), (0.0, 0.2, 0.8), energy=420, size=2.4, color=(1.0, 0.98, 0.94))
    l_top2 = ed.add_area_light("Arena_TopSoft_Rear", (0.0, 1.6, 3.25), (0.0, 0.5, 0.9), energy=340, size=2.2, color=(0.94, 0.98, 1.0))
    l_rim_l = ed.add_area_light("Arena_Rim_Mint", (-3.2, 2.2, 2.4), (0.0, 0.2, 1.0), energy=190, size=1.4, color=(0.45, 1.0, 0.78))
    l_rim_r = ed.add_area_light("Arena_Rim_Cyan", (3.2, 2.2, 2.4), (0.0, 0.2, 1.0), energy=190, size=1.4, color=(0.35, 0.88, 1.0))
    l_front_fill = ed.add_area_light("Arena_FrontFill", (-0.6, -3.2, 1.9), (0.0, 0.3, 1.1), energy=120, size=1.8, color=(0.96, 0.97, 1.0))
    l_crowd_fill = ed.add_area_light("Arena_CrowdLight", (0.0, 4.4, 2.9), (0.0, 4.2, 1.0), energy=220, size=3.2, color=(0.75, 0.92, 1.0))
    for lobj in (l_key, l_top2, l_rim_l, l_rim_r, l_front_fill, l_crowd_fill):
        link_to(lobj, col_set)

    # Save permanent reusable set!
    SETS_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    dest = SETS_DIR / "frl_robot_arena.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[SAVED PERMANENT SET] {dest}")

    # Render quick 540x960 preview to verify framing, lighting, chain-link fence, and crowd!
    ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=0.12, look="AgX - Punchy", motion_blur=False)
    ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.40, bloom_size=0.60, chroma_disp=0.002)
    ed.create_camera("Cam_SetPreview", (0.0, -3.25, 1.38), (0.0, 0.8, 1.15), lens=28.0, dof_fstop=4.0, dof_dist=3.9)
    prev_path = PROJ_DIR / "set_preview.png"
    bpy.context.scene.render.filepath = str(prev_path)
    bpy.ops.render.render(write_still=True)
    print(f"[SET PREVIEW] {prev_path}")


if __name__ == "__main__":
    build_frl_arena()
