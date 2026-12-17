"""Empire Cinema 2.0 (v2) — Build ALL Upgraded Photorealistic Episode 1 Sets + Sculta Props + Secondary Cast!
Hybrid Sculta + Blender 5.2 Cycles OptiX pipeline:
- Detailed reusable props & Antivirus Boss modeled cleanly in Sculta (assets/props/sculta/*.glb)
- Real American High School proportions, bright inviting architecture & lived-in storytelling props
- Real canonical secondary students (cast/extras/*.glb — ZERO purple!) bringing sets to life
- Real Poly Haven 2K PBR textures, 2K HDRIs, and 3D photogrammetric trees/shrubs/grass
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

PREV_DIR = ed.RENDERS_DIR / "player2_preview"
PREV_DIR.mkdir(parents=True, exist_ok=True)
TEX_DIR = ed.SETS_DIR / "textures"


def make_mat(name, hex_color, roughness=0.5, metallic=0.0, coat=0.0, alpha=1.0, trans=0.0, emit_hex=None, emit_str=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if trans > 0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if emit_hex and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear(emit_hex)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_image_mat(name, img_path: Path, roughness=0.45, emit_str=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if emit_str > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def add_box(col, name, loc, size, mat, rot_deg=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    if mat:
        o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def add_cyl(col, name, loc, radius, depth, mat, rot_deg=(0, 0, 0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def add_panel(col, name, loc, width, height, mat, rot_deg=(90, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = (width, height, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = Vector(loc)
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def append_foliage_asset(col, asset_folder: str, location, scale=1.0, rot_z=0.0, tag="", sub_dir="foliage"):
    fdir = ed.ASSETS_DIR / sub_dir / asset_folder
    gltfs = list(fdir.glob("*.gltf")) + list(fdir.glob("*.glb")) if fdir.exists() else []
    if not gltfs:
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltfs[0]))
    new_objs = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(f"Fol_{asset_folder}_{tag}", None)
    col.objects.link(root)
    root.location = Vector(location)
    root.rotation_euler = Euler((0, 0, math.radians(rot_z)), "XYZ")
    root.scale = (scale, scale, scale)
    for o in new_objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.parent = root
    return root


def place_student(col, cid, expr, loc, rot_z=0.0, seated=False):
    ch = cc.load_canonical_character(cid, expression=expr, location=loc, rot_z_deg=rot_z, col_name=col.name)
    if seated:
        cc.pose_joint(ch, "hip_L", (-80, 0, 4))
        cc.pose_joint(ch, "hip_R", (-80, 0, -4))
        cc.pose_joint(ch, "knee_L", (80, 0, 0))
        cc.pose_joint(ch, "knee_R", (80, 0, 0))
        cc.pose_joint(ch, "shoulder_L", (-28, -10, 0))
        cc.pose_joint(ch, "shoulder_R", (-28, 10, 0))
        cc.pose_joint(ch, "fore_L", (-36, 0, 0))
        cc.pose_joint(ch, "fore_R", (-36, 0, 0))
    else:
        cc.pose_joint(ch, "shoulder_L", (8, -6, 0))
        cc.pose_joint(ch, "shoulder_R", (-14, 10, 0))
        cc.pose_joint(ch, "fore_R", (-22, 0, 0))
    return ch


def render_preview(filename: str, cam_loc, cam_target, lens=30.0, exposure=0.08):
    ed.setup_render_gpu(engine="CYCLES", width=1280, height=720, samples=26, exposure=exposure, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    bpy.context.scene.cycles.adaptive_threshold = 0.04
    bpy.context.scene.cycles.max_bounces = 6
    bpy.context.scene.cycles.transparent_max_bounces = 32
    ed.create_camera("Cam_Preview", cam_loc, cam_target, lens=lens, dof_fstop=4.5, dof_dist=(Vector(cam_target) - Vector(cam_loc)).length)
    out_p = PREV_DIR / filename
    bpy.context.scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print(f"[preview] {out_p.name}")


# =============================================================================
# 1. REAL AMERICAN HIGH SCHOOL HALLWAY + GRAND SUNLIT CAFETERIA COMMONS
# =============================================================================
def build_hallway_cafeteria():
    ed.clear_scene()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.55, rot_z_deg=35, bg_visible=False)
    col = bpy.data.collections.new("SchoolHallwayCafeteria")
    bpy.context.scene.collection.children.link(col)

    mat_tile = ed.make_polyhaven_pbr_mat("Hall_Tile", "grey_tiles", uv_scale=(18, 8), roughness_mult=0.38, normal_strength=0.25, tint=(0.98, 0.97, 0.94, 1.0))
    bsdf_t = next(n for n in mat_tile.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Coat Weight" in bsdf_t.inputs:
        bsdf_t.inputs["Coat Weight"].default_value = 0.78
        bsdf_t.inputs["Coat Roughness"].default_value = 0.10
    mat_brick = ed.make_polyhaven_pbr_mat("Hall_Brick", "red_brick_03", uv_scale=(12, 2.5), roughness_mult=0.88, tint=(0.90, 0.84, 0.78, 1.0))
    mat_wall = ed.make_polyhaven_pbr_mat("Hall_Wall", "beige_wall_001", uv_scale=(12, 2.8), roughness_mult=0.84, tint=(0.98, 0.96, 0.92, 1.0))
    mat_wood = ed.make_polyhaven_pbr_mat("School_Wood", "oak_wood_planks", uv_scale=(3, 2), roughness_mult=0.48)
    mat_wainscot = make_mat("Hall_WainscotBlue", "#2b4d80", roughness=0.45, coat=0.22)
    mat_locker = make_mat("Locker_Navy", "#245494", roughness=0.34, metallic=0.60, coat=0.25)
    mat_locker_trim = make_mat("Locker_Trim", "#17345e", roughness=0.42, metallic=0.72)
    mat_steel = make_mat("School_Steel", "#3c4654", roughness=0.35, metallic=0.84)
    mat_chrome = make_mat("School_Chrome", "#dce3ec", roughness=0.18, metallic=0.92)
    mat_ceil = make_mat("School_Ceil", "#eef1f5", roughness=0.86)
    mat_ceil_grid = make_mat("School_CeilGrid", "#c4cbd4", roughness=0.50, metallic=0.40)
    mat_lamp = make_mat("School_Lamp", "#fffef8", roughness=0.1, emit_hex="#fff9eb", emit_str=14.0)
    mat_glass = make_mat("School_Glass", "#d8f0ff", roughness=0.04, alpha=0.22, trans=0.92)
    mat_cork = make_mat("Hall_Cork", "#b8824a", roughness=0.88)
    mat_sun_sky = make_mat("Cafe_DaySky", "#d8f0ff", roughness=0.1, emit_hex="#e6f5ff", emit_str=6.5)
    mat_table_top = make_mat("Cafe_TableTop", "#f0e8da", roughness=0.32, coat=0.42)
    mat_chair_teal = make_mat("Cafe_ChairTeal", "#1e7c94", roughness=0.38, coat=0.25)
    mat_chair_gold = make_mat("Cafe_ChairGold", "#d9921e", roughness=0.38, coat=0.25)
    mat_food_red = make_mat("Food_Pasta", "#c83822", roughness=0.42)
    mat_food_grn = make_mat("Food_Salad", "#2e8b42", roughness=0.58)
    mat_food_ylw = make_mat("Food_Mac", "#f0b428", roughness=0.42)

    # --- A. GRAND AMERICAN HIGH SCHOOL HALLWAY (30m long x 6.2m wide x 4.0m high!) ---
    add_box(col, "Hall_Floor", (0, 0, -0.10), (32.0, 6.4, 0.20), mat_tile)
    # Center accent terrazzo stripe down the corridor
    add_box(col, "Hall_FloorStripe", (0, 0, 0.002), (31.6, 0.55, 0.004), mat_wainscot)
    add_box(col, "Hall_Ceiling", (0, 0, 4.05), (32.0, 6.6, 0.20), mat_ceil)
    # Acoustic drop-ceiling cross-grid ribs
    for gx in range(-14, 15, 2):
        add_box(col, f"CeilGridX_{gx}", (gx, 0, 3.94), (0.04, 6.2, 0.03), mat_ceil_grid)
    for gy in (-2.0, 0.0, 2.0):
        add_box(col, f"CeilGridY_{gy:.0f}", (0, gy, 3.94), (31.6, 0.04, 0.03), mat_ceil_grid)

    # Walls with blue wainscoting + warm cream upper plaster
    add_box(col, "Hall_BackWall_Low", (0, 3.25, 0.65), (32.0, 0.25, 1.3), mat_wainscot)
    add_box(col, "Hall_BackWall_High", (0, 3.27, 2.65), (32.0, 0.25, 2.75), mat_wall)
    add_box(col, "Hall_FrontWall_Low", (0, -3.25, 0.65), (32.0, 0.25, 1.3), mat_wainscot)
    add_box(col, "Hall_FrontWall_High", (0, -3.27, 2.65), (32.0, 0.25, 2.75), mat_wall)
    add_box(col, "Hall_EndWall", (15.8, 0, 2.0), (0.35, 6.6, 4.1), mat_brick)

    # Double Gym Doors at far end (+X = 15.6) with wired-glass windows & glowing Sculta EXIT sign overhead!
    add_box(col, "GymDoor_Frame", (15.58, 0, 1.40), (0.14, 2.65, 2.80), mat_locker_trim)
    for sy in (-0.60, 0.60):
        add_box(col, f"GymDoor_{sy:.1f}", (15.54, sy, 1.35), (0.08, 1.14, 2.65), mat_wood, bevel=0.01)
        add_box(col, f"GymDoorWin_{sy:.1f}", (15.49, sy, 1.85), (0.03, 0.48, 0.78), mat_glass)
        add_box(col, f"GymDoorBar_{sy:.1f}", (15.46, sy, 1.05), (0.05, 0.84, 0.08), mat_chrome)
    sp.load_prop("prop_exit_sign", col, location=(15.30, 0.0, 3.25), rot_z_deg=90.0, scale=1.25, instance_name="Hall_ExitSign")
    sp.load_prop("prop_school_clock", col, location=(15.52, -2.15, 2.85), rot_z_deg=90.0, scale=1.15, instance_name="Hall_WallClock")

    # Hanging Overhead "EMPIRE HIGH TITANS" Spirit Banner (visible facing down hallway toward -X!)
    if (TEX_DIR / "hall_banner.png").exists():
        bmat = make_image_mat("Mat_HallBanner", TEX_DIR / "hall_banner.png", roughness=0.55)
        add_panel(col, "Hall_OverheadBanner", (4.5, 0.0, 3.22), 3.4, 0.96, bmat, rot_deg=(90, 0, -90))
        add_cyl(col, "Hall_BannerRod", (4.5, 0.0, 3.74), 0.02, 3.6, mat_chrome, rot_deg=(90, 0, 0))

    # 24 Detailed Recessed American High School Lockers along +Y wall (leaving center for Trophy Case!)
    locker_xs = [x * 0.56 for x in range(-18, -4)] + [x * 0.56 for x in range(5, 21)]
    for i, lx in enumerate(locker_xs):
        add_box(col, f"Locker_Body_{i}", (lx, 2.86, 1.10), (0.52, 0.48, 2.08), mat_locker, bevel=0.012)
        add_box(col, f"Locker_Base_{i}", (lx, 2.88, 0.05), (0.54, 0.46, 0.10), mat_locker_trim)
        add_box(col, f"Locker_Handle_{i}", (lx + 0.17, 2.60, 1.14), (0.04, 0.05, 0.14), mat_chrome)
        add_box(col, f"Locker_Tag_{i}", (lx, 2.60, 1.56), (0.09, 0.015, 0.045), mat_chrome)
        for vz in (1.78, 1.86, 1.94):
            add_box(col, f"Locker_Vent_{i}_{vz:.2f}", (lx, 2.60, vz), (0.28, 0.02, 0.022), mat_locker_trim)

    # Illuminated Glass Trophy Display Case with REAL Sculta Gold Championship Trophy Cups!
    add_box(col, "TrophyCase_Back", (0, 3.02, 1.38), (3.8, 0.14, 2.48), mat_wood)
    add_box(col, "TrophyCase_Top", (0, 2.75, 2.62), (3.88, 0.62, 0.12), mat_locker_trim)
    add_box(col, "TrophyCase_Bot", (0, 2.75, 0.36), (3.88, 0.62, 0.72), mat_locker_trim)
    add_box(col, "TrophyCase_Glass", (0, 2.45, 1.62), (3.76, 0.03, 1.86), mat_glass)
    for sz in (1.02, 1.78):
        add_box(col, f"TrophyShelf_{sz:.2f}", (0, 2.74, sz), (3.72, 0.46, 0.04), mat_glass)
    for tx, tz, sc in ((-1.15, 1.04, 1.15), (0.0, 1.04, 1.45), (1.15, 1.04, 1.10), (-0.65, 1.80, 1.15), (0.65, 1.80, 1.25)):
        sp.load_prop("prop_trophy_cup", col, location=(tx, 2.76, tz), rot_z_deg=0.0, scale=sc, instance_name=f"HallTrophy_{tx:.1f}_{tz:.1f}")
    ed.add_area_light("TrophyCase_Glow", (0, 2.68, 2.50), (0, 2.75, 1.1), energy=95, size=2.4, color=(1.0, 0.94, 0.78))

    # Right Wall (-Y = -3.12): Classroom Doors with Glass Sidelights, Elkay Water Fountain, Cork Bulletin Boards & Bench!
    for dx in (-6.5, 1.5, 9.5):
        add_box(col, f"ClassDoorFrame_{dx:.0f}", (dx, -3.12, 1.25), (1.85, 0.12, 2.50), mat_locker_trim)
        add_box(col, f"ClassDoor_{dx:.0f}", (dx - 0.32, -3.09, 1.20), (1.04, 0.07, 2.38), mat_wood, bevel=0.01)
        add_box(col, f"ClassDoorWin_{dx:.0f}", (dx - 0.32, -3.04, 1.70), (0.48, 0.03, 0.72), mat_glass)
        # Classroom glass sidelight pane!
        add_box(col, f"ClassSideGlass_{dx:.0f}", (dx + 0.54, -3.06, 1.45), (0.55, 0.03, 1.88), mat_glass)
    # Sculta Elkay Drinking Fountain + Bottle Filler mounted on right wall!
    sp.load_prop("prop_water_fountain", col, location=(-2.5, -3.10, 0.0), rot_z_deg=180.0, scale=1.05, instance_name="Hall_WaterFountain")
    # Wooden/steel hallway bench & bulletin board
    add_box(col, "Hall_BenchSeat", (5.5, -2.72, 0.46), (2.2, 0.48, 0.07), mat_wood, bevel=0.015)
    for bx_l in (4.65, 6.35):
        add_box(col, f"Hall_BenchLeg_{bx_l:.1f}", (bx_l, -2.72, 0.23), (0.08, 0.44, 0.44), mat_steel)
    for bx in (-2.5, 5.5):
        if bx == 5.5:
            add_box(col, f"BullFrame_{bx:.0f}", (bx, -3.10, 1.82), (2.15, 0.06, 1.22), mat_wood)
            add_box(col, f"BullCork_{bx:.0f}", (bx, -3.06, 1.82), (2.00, 0.03, 1.08), mat_cork)
            add_box(col, f"BullFlyer1_{bx:.0f}", (bx - 0.55, -3.03, 1.90), (0.42, 0.01, 0.52), mat_chair_gold)
            add_box(col, f"BullFlyer2_{bx:.0f}", (bx + 0.05, -3.03, 1.82), (0.48, 0.01, 0.56), mat_chair_teal)
            add_box(col, f"BullFlyer3_{bx:.0f}", (bx + 0.62, -3.03, 1.88), (0.40, 0.01, 0.46), make_mat("FlyerRed", "#d94238", roughness=0.55))

    # Realistic Sculta School Backpacks leaning cleanly by lockers (ZERO ugly yellow V signs!)
    sp.load_prop("prop_backpack", col, location=(-3.2, 2.38, 0.0), rot_z_deg=22.0, scale=1.05, instance_name="Hall_Backpack_1")
    sp.load_prop("prop_backpack", col, location=(6.4, 2.38, 0.0), rot_z_deg=-18.0, scale=1.05, instance_name="Hall_Backpack_2")

    # Real Canonical Secondary Students bringing the American High School hallway to life!
    place_student(col, "student_chloe", "bigHappy", (-2.1, 1.70, 0.0), rot_z=-130.0)
    place_student(col, "student_liam",  "confident", (-0.5, 1.55, 0.0), rot_z=125.0)
    place_student(col, "student_noah",  "calm",      (7.2, -1.25, 0.0), rot_z=-80.0)
    place_student(col, "student_sofia", "playful",   (8.4, 1.40, 0.0), rot_z=-110.0)

    # Bright recessed LED hallway troffer lights
    for lx in (-10.0, -5.0, 0.0, 5.0, 10.0, 14.0):
        add_box(col, f"CeilLamp_{lx:.0f}", (lx, 0.0, 3.93), (1.75, 0.58, 0.04), mat_lamp)
        ed.add_area_light(f"HallLight_{lx:.0f}", (lx, 0.0, 3.82), (lx, 0.0, 0.0), energy=260, size=1.8, color=(1.0, 0.98, 0.94))

    # --- B. GRAND SUNLIT AMERICAN HIGH SCHOOL CAFETERIA ("THE COMMONS") ---
    # Soaring double-height room: X in [-13.0, 13.0] (26m wide!), Y in [-24.0, -6.0] (18m deep!), Z in [0, 6.2m]!
    cy0 = -15.0
    add_box(col, "Cafe_Floor", (0, cy0, -0.10), (26.4, 18.4, 0.20), mat_tile)
    add_box(col, "Cafe_Ceiling", (0, cy0, 6.30), (26.4, 18.4, 0.22), mat_ceil)
    add_box(col, "Cafe_BackWall", (0, -24.1, 3.1), (26.4, 0.35, 6.3), mat_wall)
    add_box(col, "Cafe_FrontWall", (0, -5.9, 3.1), (26.4, 0.35, 6.3), mat_wall)
    add_box(col, "Cafe_LeftWall", (-13.1, cy0, 3.1), (0.35, 18.4, 6.3), mat_brick)
    add_box(col, "Cafe_RightWall", (13.1, cy0, 3.1), (0.35, 18.4, 6.3), mat_wall)

    # Exposed architectural steel roof trusses + hanging warm industrial pendant lights!
    for tx in (-9.0, -3.0, 3.0, 9.0):
        add_box(col, f"CafeTrussTop_{tx:.0f}", (tx, cy0, 5.95), (0.24, 18.0, 0.22), mat_steel)
        add_box(col, f"CafeTrussBot_{tx:.0f}", (tx, cy0, 5.30), (0.18, 18.0, 0.16), mat_steel)
        for py in (-19.5, -14.5, -9.5):
            add_cyl(col, f"CafePendCord_{tx:.0f}_{py:.0f}", (tx, py, 4.75), 0.015, 1.1, mat_steel)
            add_cyl(col, f"CafePendShade_{tx:.0f}_{py:.0f}", (tx, py, 4.18), 0.34, 0.22, mat_locker_trim)
            add_cyl(col, f"CafePendBulb_{tx:.0f}_{py:.0f}", (tx, py, 4.06), 0.26, 0.05, mat_lamp)

    # MASSIVE FLOOR-TO-CEILING SUNLIT GLASS CURTAIN WALL along far -Y wall (-23.85)!
    for wx in (-9.0, -4.5, 0.0, 4.5, 9.0):
        add_box(col, f"CafeWinGlass_{wx:.1f}", (wx, -23.88, 3.15), (4.1, 0.08, 4.8), mat_sun_sky)
        add_box(col, f"CafeWinMulV_{wx:.1f}", (wx + 2.15, -23.80, 3.15), (0.14, 0.18, 5.0), mat_steel)
    add_box(col, "CafeWinMulH1", (0, -23.80, 2.35), (24.0, 0.18, 0.14), mat_steel)
    add_box(col, "CafeWinMulH2", (0, -23.80, 4.65), (24.0, 0.18, 0.14), mat_steel)
    add_box(col, "CafeWinBase", (0, -23.78, 0.38), (24.0, 0.26, 0.76), mat_wainscot)

    # FULL STAINLESS-STEEL SERVING LINE + GLASS SNEEZE GUARDS + DIGITAL MENU BOARDS along +X right wall!
    add_box(col, "Cafe_ServBase", (10.6, -15.0, 0.48), (1.35, 11.6, 0.96), mat_wainscot, bevel=0.02)
    add_box(col, "Cafe_ServTop", (10.6, -15.0, 0.99), (1.50, 11.8, 0.06), mat_chrome)
    add_box(col, "Cafe_TrayRail", (9.72, -15.0, 0.92), (0.18, 11.6, 0.03), mat_chrome)
    # Recessed steam food pans (pasta, salad, mac & cheese!) + curved glass sneeze guards!
    for idx, (fy, fmat) in enumerate([(-18.6, mat_food_red), (-16.8, mat_food_ylw), (-15.0, mat_food_grn), (-13.2, mat_food_red), (-11.4, mat_food_ylw)]):
        add_box(col, f"SteamPanRim_{idx}", (10.55, fy, 1.03), (0.72, 1.15, 0.04), mat_chrome)
        add_box(col, f"SteamFood_{idx}", (10.55, fy, 1.045), (0.60, 1.02, 0.03), fmat)
    add_box(col, "SneezeGuardGlass", (10.20, -15.0, 1.38), (0.04, 11.2, 0.56), mat_glass, rot_deg=(0, 18, 0))
    for sy in (-20.4, -17.7, -15.0, -12.3, -9.6):
        add_cyl(col, f"SneezePost_{sy:.1f}", (10.12, sy, 1.28), 0.022, 0.58, mat_chrome)
    # Illuminated Digital Menu Boards mounted above the serving counter (facing cleanly into room toward -X!)
    if (TEX_DIR / "cafe_menu_board.png").exists():
        mmat = make_image_mat("Mat_CafeMenu", TEX_DIR / "cafe_menu_board.png", roughness=0.22, emit_str=1.6)
        add_box(col, "MenuBoardFrame", (12.82, -15.0, 3.25), (0.14, 7.2, 2.65), mat_steel)
        add_panel(col, "MenuBoardScreen", (12.68, -15.0, 3.25), 6.9, 2.48, mmat, rot_deg=(90, 0, -90))

    # 2 Sculta Red Vending Machines + Wall Clock + EXIT Sign along back-right corner!
    sp.load_prop("prop_vending_machine", col, location=(11.9, -7.2, 0.0), rot_z_deg=-90.0, scale=1.05, instance_name="Cafe_Vending1")
    sp.load_prop("prop_vending_machine", col, location=(11.9, -8.35, 0.0), rot_z_deg=-90.0, scale=1.05, instance_name="Cafe_Vending2")
    sp.load_prop("prop_school_clock", col, location=(12.82, -19.8, 4.2), rot_z_deg=-90.0, scale=1.45, instance_name="Cafe_Clock")
    sp.load_prop("prop_exit_sign", col, location=(0.0, -6.25, 3.85), rot_z_deg=0.0, scale=1.25, instance_name="Cafe_ExitSign")

    # 8 Lively Cafeteria Tables (long tables + round tables!) stocked with Sculta Lunch Trays (Pizza + Milk + Apple!)
    table_coords = [(-6.8, -10.5), (-1.2, -10.5), (4.4, -10.5), (-6.8, -15.2), (-1.2, -15.2), (4.4, -15.2), (-6.8, -19.8), (-1.2, -19.8)]
    for idx, (tx, ty) in enumerate(table_coords):
        add_box(col, f"CafeTab_{idx}", (tx, ty, 0.76), (3.4, 1.15, 0.07), mat_table_top, bevel=0.015)
        add_box(col, f"CafeBenchA_{idx}", (tx, ty - 0.88, 0.45), (3.2, 0.36, 0.06), mat_chair_teal if idx % 2 == 0 else mat_chair_gold, bevel=0.012)
        add_box(col, f"CafeBenchB_{idx}", (tx, ty + 0.88, 0.45), (3.2, 0.36, 0.06), mat_chair_teal if idx % 2 == 0 else mat_chair_gold, bevel=0.012)
        for lx_o in (-1.25, 1.25):
            add_cyl(col, f"CafeLeg_{idx}_{lx_o:.1f}", (tx + lx_o, ty, 0.38), 0.045, 0.74, mat_chrome)
        # Drop Sculta Pizza Lunch Trays on tables!
        sp.load_prop("prop_cafeteria_tray", col, location=(tx - 0.75, ty - 0.25, 0.798), rot_z_deg=idx * 15 - 10, scale=1.0, instance_name=f"TrayA_{idx}")
        sp.load_prop("prop_cafeteria_tray", col, location=(tx + 0.65, ty + 0.22, 0.798), rot_z_deg=180 + idx * 12, scale=1.0, instance_name=f"TrayB_{idx}")

    # Real Canonical Secondary Students enjoying lunch in the Cafeteria (hips resting cleanly ON bench top!)
    place_student(col, "student_zoe",   "bigHappy",  (-1.8, -14.32, 0.04), rot_z=0.0,   seated=True)
    place_student(col, "student_ethan", "cocky",     (-0.4, -16.08, 0.04), rot_z=180.0, seated=True)
    place_student(col, "student_lily",  "calm",      (3.8,  -14.32, 0.04), rot_z=0.0,   seated=True)
    place_student(col, "student_tyler", "confident", (5.0,  -16.08, 0.04), rot_z=180.0, seated=True)
    place_student(col, "student_mia",   "wink",      (-6.2, -16.08, 0.04), rot_z=180.0, seated=True)
    place_student(col, "student_sam",   "amazed",    (3.6,  -11.38, 0.04), rot_z=180.0, seated=True)

    # Bright, inviting warm sunlit illumination pouring through the huge glass curtain wall + overhead pendants!
    ed.add_area_light("Cafe_SunPour1", (-4.5, -22.5, 4.2), (-2.0, -13.0, 0.8), energy=1450, size=7.5, color=(1.0, 0.97, 0.90))
    ed.add_area_light("Cafe_SunPour2", (5.5, -22.5, 4.2), (4.0, -13.0, 0.8), energy=1350, size=7.5, color=(1.0, 0.97, 0.90))
    ed.add_area_light("Cafe_CeilFill", (0.0, -14.5, 5.2), (0.0, -14.5, 0.5), energy=850, size=10.0, color=(0.95, 0.97, 1.0))

    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "school_hallway_cafeteria.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest.name} ({len(col.objects)} objects)")
    render_preview("set_01_hallway.png", (-8.8, -0.45, 1.58), (5.5, 0.65, 1.40), lens=28.0, exposure=0.14)
    render_preview("set_01b_cafeteria.png", (-9.8, -8.2, 2.35), (3.8, -16.2, 1.25), lens=24.0, exposure=0.14)


# =============================================================================
# 2. BRIGHT SUNNY AMERICAN SCHOOL COURTYARD, MARQUEE, FLAGPOLE & SCULTA BIKES
# =============================================================================
def build_school_courtyard():
    ed.clear_scene()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.22, rot_z_deg=65, bg_visible=True)
    col = bpy.data.collections.new("SchoolCourtyard")
    bpy.context.scene.collection.children.link(col)

    sd = bpy.data.lights.new("Courtyard_Sun", type="SUN")
    sd.energy = 4.6
    sd.angle = math.radians(1.0)
    sd.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new("Courtyard_Sun", sd)
    col.objects.link(so)
    so.rotation_euler = Euler((math.radians(44), math.radians(16), math.radians(-36)), "XYZ")

    mat_grass = ed.make_polyhaven_pbr_mat("Yard_Grass", "leafy_grass", uv_scale=(18, 18), roughness_mult=0.90, normal_strength=0.75)
    mat_asphalt = ed.make_polyhaven_pbr_mat("Yard_Asphalt", "asphalt_02", uv_scale=(12, 4), roughness_mult=0.84, normal_strength=0.65)
    mat_conc = ed.make_polyhaven_pbr_mat("Yard_Concrete", "concrete_floor_02", uv_scale=(8, 8), roughness_mult=0.78, tint=(0.98, 0.96, 0.92, 1.0))
    mat_brick = ed.make_polyhaven_pbr_mat("Yard_Brick", "red_brick_03", uv_scale=(10, 4), roughness_mult=0.88, tint=(0.96, 0.90, 0.86, 1.0))
    mat_stone = ed.make_polyhaven_pbr_mat("Yard_Stone", "beige_wall_001", uv_scale=(4, 2), roughness_mult=0.78, tint=(0.98, 0.96, 0.92, 1.0))
    mat_iron = make_mat("Gate_Iron", "#1c212b", roughness=0.32, metallic=0.86)
    mat_chrome = make_mat("Yard_Chrome", "#dce3ed", roughness=0.20, metallic=0.92)
    mat_win = make_mat("School_Win", "#3d6b9c", roughness=0.05, metallic=0.22, coat=0.95)
    mat_gold = make_mat("School_SignGold", "#fcaa00", roughness=0.24, metallic=0.82)
    mat_flag = make_mat("School_FlagNavy", "#1b3a72", roughness=0.72)

    add_box(col, "Yard_Lawn", (0, 0, -0.15), (75.0, 75.0, 0.30), mat_grass)
    add_box(col, "Yard_Road", (0, -14.0, 0.005), (75.0, 8.0, 0.02), mat_asphalt)
    add_box(col, "Yard_WalkwayMain", (0, 0.0, 0.020), (6.4, 22.0, 0.03), mat_conc)
    # Crisp stone curbs bordering walkway!
    add_box(col, "Yard_CurbL", (-3.32, -0.5, 0.06), (0.22, 18.0, 0.12), mat_stone, bevel=0.02)
    add_box(col, "Yard_CurbR", (3.32, -0.5, 0.06), (0.22, 18.0, 0.12), mat_stone, bevel=0.02)
    add_box(col, "Yard_Plaza", (0, 7.5, 0.024), (24.0, 8.0, 0.03), mat_conc)

    # Grand American High School Brick Facade + Portico + Windows
    add_box(col, "School_MainBldg", (0, 16.5, 5.2), (34.0, 8.0, 10.4), mat_brick)
    add_box(col, "School_Cornice", (0, 12.35, 10.45), (34.6, 0.65, 0.45), mat_stone, bevel=0.03)
    add_box(col, "School_PorticoRoof", (0, 11.4, 4.9), (9.6, 2.8, 0.55), mat_stone, bevel=0.04)
    for cx in (-4.0, -1.7, 1.7, 4.0):
        add_cyl(col, f"School_Col_{cx:.1f}", (cx, 10.35, 2.6), 0.26, 4.4, mat_stone)
    for st in range(4):
        add_box(col, f"School_Step_{st}", (0, 9.8 + st * 0.42, 0.09 + st * 0.16), (8.8, 0.46, 0.18), mat_stone)
    for wx in (-13.0, -9.4, -6.0, 6.0, 9.4, 13.0):
        for wz in (2.8, 6.8):
            add_box(col, f"WinFrame_{wx:.0f}_{wz:.0f}", (wx, 12.48, wz), (2.2, 0.22, 2.45), mat_stone)
            add_box(col, f"WinGlass_{wx:.0f}_{wz:.0f}", (wx, 12.34, wz), (1.92, 0.06, 2.18), mat_win)
    add_box(col, "School_CrestBar", (0, 10.02, 4.92), (5.6, 0.14, 0.42), mat_gold, bevel=0.02)

    # Iconic Illuminated Brick-Base School Marquee Sign on front lawn!
    add_box(col, "Marquee_Base", (5.4, -5.8, 0.55), (3.4, 0.55, 1.10), mat_brick, rot_deg=(0, 0, -18), bevel=0.02)
    add_box(col, "Marquee_Cab", (5.4, -5.8, 1.68), (3.55, 0.42, 1.25), mat_iron, rot_deg=(0, 0, -18), bevel=0.02)
    if (TEX_DIR / "school_marquee.png").exists():
        mq_mat = make_image_mat("Mat_SchoolMarquee", TEX_DIR / "school_marquee.png", roughness=0.25, emit_str=0.8)
        # Offset cleanly 24cm along rotated front normal (-sin(-18), -cos(-18)) -> (+0.074, -0.228)!
        add_panel(col, "Marquee_Face", (5.4 - 0.08, -5.8 - 0.23, 1.68), 3.35, 1.12, mq_mat, rot_deg=(90, 0, -18))

    # Tall Flagpole with Waving School Banner + Concrete Courtyard Benches
    add_cyl(col, "Flagpole", (-5.2, 3.8, 4.6), 0.065, 9.2, mat_chrome)
    add_box(col, "Flag_Banner", (-4.4, 3.8, 8.35), (1.55, 0.04, 0.92), mat_flag, rot_deg=(0, 0, 8))
    add_box(col, "Flag_Stripe", (-4.4, 3.77, 8.35), (1.55, 0.02, 0.22), mat_gold, rot_deg=(0, 0, 8))
    for side in (-1, 1):
        add_box(col, f"YardBench_{side}", (side * 4.4, 0.5, 0.46), (0.62, 2.2, 0.10), mat_stone, bevel=0.02)
        add_box(col, f"YardBenchLegA_{side}", (side * 4.4, -0.35, 0.22), (0.50, 0.16, 0.44), mat_stone)
        add_box(col, f"YardBenchLegB_{side}", (side * 4.4, 1.35, 0.22), (0.50, 0.16, 0.44), mat_stone)

    # Wrought-Iron Front Gate
    for side in (-1, 1):
        add_box(col, f"GatePillar_{side}", (side * 3.8, -9.2, 1.45), (0.78, 0.78, 2.9), mat_brick, bevel=0.02)
        add_box(col, f"GateCap_{side}", (side * 3.8, -9.2, 2.96), (0.90, 0.90, 0.16), mat_stone, bevel=0.02)
        add_box(col, f"FenceRailT_{side}", (side * 14.0, -9.2, 2.15), (19.6, 0.08, 0.08), mat_iron)
        add_box(col, f"FenceRailB_{side}", (side * 14.0, -9.2, 0.35), (19.6, 0.08, 0.08), mat_iron)
        for p in range(18):
            add_cyl(col, f"FenceBar_{side}_{p}", (side * (4.6 + p * 1.05), -9.2, 1.25), 0.028, 2.0, mat_iron, verts=8)

    # Sculta Detailed Commuter Bicycles parked by the walkway & bike rack!
    sp.load_prop("prop_bicycle", col, location=(-2.3, -4.6, 0.03), rot_z_deg=82.0, scale=1.08, instance_name="Courtyard_Bike_Josh")
    sp.load_prop("prop_bicycle", col, location=(-5.6, 6.2, 0.03), rot_z_deg=12.0, scale=1.05, instance_name="Courtyard_Bike_2")
    sp.load_prop("prop_bicycle", col, location=(-6.5, 6.2, 0.03), rot_z_deg=16.0, scale=1.05, instance_name="Courtyard_Bike_3")

    # Students walking into campus
    place_student(col, "student_chloe", "bigHappy", (-1.1, 2.2, 0.03), rot_z=165.0)
    place_student(col, "student_liam",  "confident", (0.2, 2.5, 0.03), rot_z=-160.0)

    # Real 3D Photogrammetric Poly Haven Trees, Shrubs & Grass
    append_foliage_asset(col, "jacaranda_tree", (-8.8, 3.8, 0.0), scale=0.88, rot_z=25, tag="L1")
    append_foliage_asset(col, "jacaranda_tree", (9.2, 3.2, 0.0), scale=0.92, rot_z=-40, tag="R1")
    append_foliage_asset(col, "tree_small_02", (-13.5, -3.0, 0.0), scale=1.15, rot_z=75, tag="L2")
    append_foliage_asset(col, "tree_small_02", (13.2, -2.5, 0.0), scale=1.10, rot_z=-15, tag="R2")
    for idx, (sx, sy, sc) in enumerate([(-5.2, 5.2, 1.4), (5.2, 5.2, 1.35), (-5.8, -7.2, 1.3), (6.5, -7.2, 1.35)]):
        append_foliage_asset(col, "shrub_01", (sx, sy, 0.0), scale=sc, rot_z=idx * 65, tag=f"S{idx}")
    for idx, (gx, gy) in enumerate([(-4.5, -2.5), (-5.2, 1.2), (4.5, -1.8), (5.2, 2.2), (-4.2, -6.2), (4.5, -5.8)]):
        append_foliage_asset(col, "grass_medium_01", (gx, gy, 0.0), scale=1.4, rot_z=idx * 47, tag=f"G{idx}")

    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "school_courtyard.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest.name} ({len(col.objects)} objects)")
    render_preview("set_02_courtyard.png", (-0.8, -12.6, 2.05), (0.6, 5.5, 2.6), lens=26.0, exposure=0.04)


# =============================================================================
# 3. COZY SUNLIT LIVED-IN NANA'S KITCHEN (SCULTA STOVE + 1985 TROPHY + PROPS!)
# =============================================================================
def build_nana_house():
    ed.clear_scene()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.45, rot_z_deg=15, bg_visible=False)
    col = bpy.data.collections.new("NanaHouse")
    bpy.context.scene.collection.children.link(col)

    mat_wood_flr = ed.make_polyhaven_pbr_mat("Home_WoodFlr", "oak_wood_planks", uv_scale=(6, 6), roughness_mult=0.50)
    mat_wall_warm = ed.make_polyhaven_pbr_mat("Home_WallWarm", "beige_wall_001", uv_scale=(4, 2), roughness_mult=0.84, tint=(1.0, 0.96, 0.88, 1.0))
    mat_tile_back = ed.make_polyhaven_pbr_mat("Home_Backsplash", "grey_tiles", uv_scale=(8, 3), roughness_mult=0.30, tint=(0.94, 0.97, 0.98, 1.0))
    mat_wall_room = ed.make_polyhaven_pbr_mat("Brian_WallBlue", "beige_wall_001", uv_scale=(4, 2), roughness_mult=0.88, tint=(0.64, 0.74, 0.90, 1.0))
    mat_cab = make_mat("Kitchen_Cab", "#f0e8da", roughness=0.38, coat=0.20)
    mat_cab_sage = make_mat("Kitchen_CabSage", "#6a8a78", roughness=0.45, coat=0.18)
    mat_counter = make_mat("Kitchen_Counter", "#59402c", roughness=0.32, coat=0.40)
    mat_wood_dark = make_mat("Home_DarkWood", "#634028", roughness=0.42, coat=0.18)
    mat_chrome = make_mat("Home_Chrome", "#dce3eb", roughness=0.18, metallic=0.92)
    mat_brass = make_mat("Home_Brass", "#d8a836", roughness=0.24, metallic=0.90)
    mat_bowl = make_mat("Soup_Bowl", "#f7f8fa", roughness=0.18, coat=0.65)
    mat_soup = make_mat("Nana_Soup", "#df7822", roughness=0.14, coat=0.85)
    mat_mug_blue = make_mat("Mug_Blue", "#2c6ea8", roughness=0.22, coat=0.6)
    mat_mug_red = make_mat("Mug_Red", "#c93842", roughness=0.22, coat=0.6)
    mat_placemat = make_mat("Placemat_Linen", "#d6a45c", roughness=0.84)
    mat_curtain = make_mat("Curtain_Cream", "#f7ecd8", roughness=0.82)
    mat_lamp_warm = make_mat("Home_WarmBulb", "#ffe4a8", roughness=0.1, emit_hex="#ffd27d", emit_str=18.0)
    mat_sun_win = make_mat("Kit_SunWin", "#e6f5ff", roughness=0.1, emit_hex="#e8f6ff", emit_str=5.5)
    mat_purple_bed = make_mat("Brian_Blanket", "#5a2496", roughness=0.84)
    mat_white_sheet = make_mat("Brian_Sheet", "#f0eff4", roughness=0.82)
    mat_night_win = make_mat("Night_Sky", "#0b162e", roughness=0.1, emit_hex="#13254a", emit_str=1.8)

    # --- WING A: Warm, Sunlit, Lived-In Kitchen ---
    add_box(col, "Kit_Floor", (0, 0, -0.08), (10.2, 8.2, 0.16), mat_wood_flr)
    add_box(col, "Kit_Ceiling", (0, 0, 3.25), (10.2, 8.2, 0.16), mat_cab)
    add_box(col, "Kit_BackWall", (0, 4.0, 1.6), (10.2, 0.25, 3.3), mat_wall_warm)
    add_box(col, "Kit_LeftWall", (-5.0, 0, 1.6), (0.25, 8.2, 3.3), mat_wall_warm)
    add_box(col, "Kit_RightWall", (5.0, 0, 1.6), (0.25, 8.2, 3.3), mat_wall_warm)
    # Tiled backsplash behind counter!
    add_box(col, "Kit_Backsplash", (-0.4, 3.84, 1.38), (7.6, 0.04, 0.85), mat_tile_back)

    # Lower sage-green shaker cabinets (left & right of the Sculta Stove!) + brass drawer pulls
    add_box(col, "Kit_CabL", (-2.6, 3.45, 0.45), (2.4, 0.72, 0.90), mat_cab_sage, bevel=0.015)
    add_box(col, "Kit_CounterL", (-2.6, 3.43, 0.93), (2.48, 0.78, 0.06), mat_counter, bevel=0.01)
    # Sculta Stove/Oven with cute Red Tea Kettle nestled cleanly in the counter gap!
    sp.load_prop("prop_kitchen_stove", col, location=(-0.95, 3.46, 0.0), rot_z_deg=0.0, scale=1.0, instance_name="Kit_Stove")
    # Right counter with stainless sink & chrome curved faucet!
    add_box(col, "Kit_CabR", (1.2, 3.45, 0.45), (3.4, 0.72, 0.90), mat_cab_sage, bevel=0.015)
    add_box(col, "Kit_CounterR", (1.2, 3.43, 0.93), (3.48, 0.78, 0.06), mat_counter, bevel=0.01)
    for hx in (-3.3, -2.5, -1.7, 0.1, 1.0, 1.9, 2.6):
        add_box(col, f"CabPull_{hx:.1f}", (hx, 3.07, 0.76), (0.14, 0.03, 0.02), mat_brass)
    # Stainless sink basin & chrome faucet
    add_box(col, "Kit_SinkRim", (0.45, 3.42, 0.965), (0.82, 0.52, 0.025), mat_chrome)
    add_cyl(col, "Kit_FaucetPost", (0.45, 3.66, 1.12), 0.018, 0.30, mat_chrome)
    add_cyl(col, "Kit_FaucetSpout", (0.45, 3.56, 1.24), 0.014, 0.22, mat_chrome, rot_deg=(85, 0, 0))

    # Upper hanging cabinets + Sunny Backyard Window with Curtains + Wooden Shelf with Sculta 1985 Gold Trophy!
    add_box(col, "Kit_UpperCabL", (-2.6, 3.62, 2.30), (2.35, 0.42, 0.95), mat_cab, bevel=0.015)
    add_box(col, "Kit_WinFrame", (0.45, 3.84, 1.95), (1.75, 0.12, 1.28), mat_cab)
    add_box(col, "Kit_WinGlass", (0.45, 3.80, 1.95), (1.56, 0.04, 1.10), mat_sun_win)
    add_box(col, "Kit_WinMulV", (0.45, 3.76, 1.95), (0.05, 0.04, 1.12), mat_cab)
    add_box(col, "Kit_WinMulH", (0.45, 3.76, 1.95), (1.58, 0.04, 0.05), mat_cab)
    add_box(col, "Kit_CurtainL", (-0.36, 3.72, 1.96), (0.34, 0.12, 1.38), mat_curtain, bevel=0.04)
    add_box(col, "Kit_CurtainR", (1.26, 3.72, 1.96), (0.34, 0.12, 1.38), mat_curtain, bevel=0.04)

    # Nana's iconic Wooden Shelf holding her gleaming Sculta "1985 ARCADE CHAMP" Gold Trophy Cup!
    add_box(col, "Nana_TrophyShelf", (2.35, 3.64, 1.92), (1.45, 0.34, 0.06), mat_wood_dark, bevel=0.01)
    sp.load_prop("prop_trophy_cup", col, location=(2.25, 3.62, 1.95), rot_z_deg=-10.0, scale=1.18, instance_name="Nana_Trophy1985")

    # Fridge covered with colorful family magnets & photos!
    mat_fridge = make_mat("Kit_Fridge", "#e6ecf2", roughness=0.20, metallic=0.32, coat=0.65)
    add_box(col, "Kit_Fridge", (3.85, 3.35, 1.05), (0.96, 0.85, 2.08), mat_fridge, bevel=0.03)
    add_box(col, "Kit_FridgeSplit", (3.85, 2.92, 1.48), (0.94, 0.02, 0.02), mat_chrome)
    add_cyl(col, "Kit_FridgeHandle1", (3.48, 2.88, 1.72), 0.016, 0.36, mat_chrome)
    add_cyl(col, "Kit_FridgeHandle2", (3.48, 2.88, 1.15), 0.016, 0.44, mat_chrome)
    for mx, mz, mcol in ((3.78, 1.78, "#f0b428"), (4.05, 1.66, "#3b82c4"), (3.88, 1.24, "#e05a68"), (4.10, 1.08, "#3da86e")):
        add_box(col, f"FridgeNote_{mx:.2f}_{mz:.2f}", (mx, 2.915, mz), (0.16, 0.008, 0.18), make_mat(f"Note_{mcol}", mcol, roughness=0.65))

    # Real 3D Potted Plant + Cozy Kitchen Table set with Placemats, Steaming Soup Bowl, Mugs & Fruit Bowl!
    append_foliage_asset(col, "potted_plant_01", (2.68, 3.45, 0.96), scale=0.68, rot_z=30, tag="KitPlant", sub_dir="props")
    add_box(col, "Kit_TableTop", (0.0, 0.35, 0.78), (2.25, 1.38, 0.07), mat_wood_dark, bevel=0.02)
    for lx in (-0.95, 0.95):
        for ly in (-0.52, 0.52):
            add_cyl(col, f"Kit_TLeg_{lx:.1f}_{ly:.1f}", (lx, 0.35 + ly, 0.38), 0.04, 0.76, mat_wood_dark)
    for side in (-1, 1):
        cx_k = side * 1.28
        add_box(col, f"Kit_ChairSeat_{side}", (cx_k, 0.35, 0.46), (0.48, 0.48, 0.06), mat_wood_dark, bevel=0.015)
        add_box(col, f"Kit_ChairBack_{side}", (cx_k + side * 0.22, 0.35, 0.86), (0.06, 0.46, 0.74), mat_wood_dark, bevel=0.015)
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                add_cyl(col, f"Kit_CLeg_{side}_{dx:.1f}_{dy:.1f}", (cx_k + dx, 0.35 + dy, 0.23), 0.022, 0.45, mat_wood_dark, verts=8)
    # Table setting: placemats, soup bowl, 2 coffee mugs, center fruit bowl with apples/oranges!
    add_box(col, "Placemat_L", (-0.65, 0.35, 0.818), (0.52, 0.38, 0.008), mat_placemat)
    add_box(col, "Placemat_R", (0.65, 0.35, 0.818), (0.52, 0.38, 0.008), mat_placemat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.135, depth=0.09, end_fill_type="NOTHING", location=(-0.62, 0.35, 0.865))
    bw = bpy.context.active_object; bw.name = "Nana_SoupBowl"; bw.data.materials.append(mat_bowl)
    for c in list(bw.users_collection): c.objects.unlink(bw)
    col.objects.link(bw)
    add_cyl(col, "Nana_SoupLiquid", (-0.62, 0.35, 0.88), 0.122, 0.02, mat_soup)
    add_cyl(col, "Kit_Mug1", (-0.38, 0.54, 0.87), 0.045, 0.10, mat_mug_blue)
    add_cyl(col, "Kit_Mug2", (0.55, 0.22, 0.87), 0.045, 0.10, mat_mug_red)
    add_cyl(col, "FruitBowl", (0.05, 0.42, 0.86), 0.16, 0.08, mat_bowl)
    for fx, fy, fc in ((0.0, 0.40, "#d92228"), (0.09, 0.46, "#f29418"), (0.05, 0.36, "#4ca632")):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.045, location=(fx, fy, 0.91))
        fr = bpy.context.active_object; fr.name = f"Fruit_{fx:.2f}"; fr.data.materials.append(make_mat(f"Fr_{fc}", fc, roughness=0.28))
        for c in list(fr.users_collection): c.objects.unlink(fr)
        col.objects.link(fr)

    # Warm hanging kitchen pendant + bright sunlit window spill!
    add_cyl(col, "Kit_LampCord", (0, 0.35, 2.75), 0.012, 0.85, mat_wood_dark)
    add_cyl(col, "Kit_LampShade", (0, 0.35, 2.28), 0.30, 0.20, mat_cab)
    add_cyl(col, "Kit_LampBulb", (0, 0.35, 2.20), 0.08, 0.08, mat_lamp_warm)
    ed.add_area_light("Kit_WarmPendant", (0, 0.35, 2.08), (0, 0.35, 0.75), energy=280, size=0.85, color=(1.0, 0.88, 0.68))
    ed.add_area_light("Kit_WindowSun", (0.45, 3.55, 1.95), (-0.4, 0.0, 0.7), energy=360, size=1.6, color=(1.0, 0.96, 0.88))
    ed.add_area_light("Kit_WarmFill", (-2.6, -2.6, 2.4), (0.6, 1.8, 1.1), energy=190, size=2.6, color=(0.94, 0.95, 1.0))

    # --- WING B: Brian's Bedroom ---
    bx0 = 15.0
    add_box(col, "Bed_Floor", (bx0, 0, -0.08), (6.4, 6.4, 0.16), mat_wood_flr)
    add_box(col, "Bed_Ceiling", (bx0, 0, 3.1), (6.4, 6.4, 0.16), mat_cab)
    add_box(col, "Bed_BackWall", (bx0, 3.1, 1.5), (6.4, 0.22, 3.1), mat_wall_room)
    add_box(col, "Bed_LeftWall", (bx0 - 3.1, 0, 1.5), (0.22, 6.4, 3.1), mat_wall_room)
    add_box(col, "Bed_RightWall", (bx0 + 3.1, 0, 1.5), (0.22, 6.4, 3.1), mat_wall_room)
    add_box(col, "Brian_BedFrame", (bx0 - 1.35, 1.65, 0.24), (1.45, 2.25, 0.42), mat_wood_dark, bevel=0.02)
    add_box(col, "Brian_Mattress", (bx0 - 1.35, 1.65, 0.54), (1.36, 2.14, 0.24), mat_white_sheet, bevel=0.04)
    add_box(col, "Brian_Blanket", (bx0 - 1.35, 1.25, 0.58), (1.40, 1.45, 0.24), mat_purple_bed, bevel=0.05)
    add_box(col, "Brian_Pillow", (bx0 - 1.35, 2.40, 0.72), (0.86, 0.42, 0.16), mat_white_sheet, bevel=0.05)
    add_box(col, "Brian_Desk", (bx0 + 1.45, 2.45, 0.74), (1.65, 0.78, 0.06), mat_wood_dark, bevel=0.01)
    add_box(col, "Brian_NightWindow", (bx0 + 0.3, 2.96, 1.95), (1.75, 0.08, 1.35), mat_night_win)
    ed.add_area_light("Brian_RoomBlue", (bx0 - 0.5, 0.2, 1.6), (bx0 - 1.3, 1.5, 0.9), energy=95, size=1.0, color=(0.24, 0.82, 1.0))

    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "nana_house_brian_room.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest.name} ({len(col.objects)} objects)")
    render_preview("set_03_nana_kitchen.png", (-2.6, -2.7, 1.62), (0.5, 2.1, 1.22), lens=28.0, exposure=0.14)


# =============================================================================
# 4. KYLE'S GRAND MANSION DINING HALL (SCULTA CHANDELIERS + 3-TIER CAKE + RICH WALLS!)
# =============================================================================
def build_kyle_mansion():
    ed.clear_scene()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.28, rot_z_deg=0, bg_visible=False)
    col = bpy.data.collections.new("KyleMansion")
    bpy.context.scene.collection.children.link(col)

    mat_marble = ed.make_polyhaven_pbr_mat("Mansion_Marble", "concrete_floor_02", uv_scale=(10, 14), roughness_mult=0.22, normal_strength=0.22, tint=(0.34, 0.36, 0.42, 1.0))
    bsdf_m = next(n for n in mat_marble.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Coat Weight" in bsdf_m.inputs:
        bsdf_m.inputs["Coat Weight"].default_value = 0.92
        bsdf_m.inputs["Coat Roughness"].default_value = 0.06
    # Rich architectural navy-slate paneled walls (never crushed pure black!)
    mat_panel = make_mat("Mansion_NavyWall", "#242e42", roughness=0.46, coat=0.18)
    mat_wainscot = make_mat("Mansion_Wainscot", "#34221a", roughness=0.34, coat=0.45)
    mat_mahog = make_mat("Mansion_Mahogany", "#452216", roughness=0.24, coat=0.70)
    mat_velvet = make_mat("Mansion_ChairVelvet", "#7a1826", roughness=0.80)
    mat_gold = make_mat("Mansion_Gold", "#e8b93c", roughness=0.20, metallic=0.94)
    mat_silver = make_mat("Mansion_Silver", "#dde4ee", roughness=0.16, metallic=0.95)
    mat_moon_win = make_mat("Mansion_MoonWin", "#284980", roughness=0.08, emit_hex="#4678c4", emit_str=4.2)
    mat_sconce = make_mat("Mansion_SconceGlow", "#ffd88a", roughness=0.1, emit_hex="#ffcb6b", emit_str=16.0)
    mat_tablet_screen = make_mat("Tablet_MissedCall", "#ff2a3c", roughness=0.1, emit_hex="#ff3b4e", emit_str=7.5)

    add_box(col, "Mans_Floor", (0, 0, -0.1), (17.5, 24.5, 0.2), mat_marble)
    add_box(col, "Mans_Ceiling", (0, 0, 7.3), (17.5, 24.5, 0.2), mat_panel)
    add_box(col, "Mans_BackWall", (0, 12.1, 3.6), (17.5, 0.4, 7.4), mat_panel)
    add_box(col, "Mans_LeftWall", (-8.6, 0, 3.6), (0.4, 24.5, 7.4), mat_panel)
    add_box(col, "Mans_RightWall", (8.6, 0, 3.6), (0.4, 24.5, 7.4), mat_panel)
    # Rich mahogany wainscoting & gold dado rail all around the hall!
    add_box(col, "Mans_WainBack", (0, 11.86, 0.85), (17.0, 0.12, 1.70), mat_wainscot)
    add_box(col, "Mans_WainLeft", (-8.36, 0, 0.85), (0.12, 24.0, 1.70), mat_wainscot)
    add_box(col, "Mans_WainRight", (8.36, 0, 0.85), (0.12, 24.0, 1.70), mat_wainscot)
    add_box(col, "Mans_GoldRailR", (8.28, 0, 1.72), (0.08, 24.0, 0.08), mat_gold)
    add_box(col, "Mans_GoldRailB", (0, 11.78, 1.72), (17.0, 0.08, 0.08), mat_gold)

    # Tall Moonlit Windows + Velvet Curtains + Gilded Columns + Warm Wall Sconces on Right Wall!
    for wy in (-6.0, 0.0, 6.0):
        add_box(col, f"Mans_WinL_{wy:.0f}", (-8.35, wy, 3.8), (0.10, 2.4, 4.6), mat_moon_win)
        add_box(col, f"Mans_WinMulV_{wy:.0f}", (-8.28, wy, 3.8), (0.08, 0.09, 4.6), mat_panel)
        add_box(col, f"Mans_WinMulH_{wy:.0f}", (-8.28, wy, 3.8), (0.08, 2.4, 0.09), mat_panel)
        add_box(col, f"Mans_DrapeL_{wy:.0f}", (-8.15, wy - 1.32, 3.8), (0.24, 0.38, 4.9), mat_velvet, bevel=0.04)
        add_box(col, f"Mans_DrapeR_{wy:.0f}", (-8.15, wy + 1.32, 3.8), (0.24, 0.38, 4.9), mat_velvet, bevel=0.04)
        add_cyl(col, f"Mans_ColL_{wy:.0f}", (-8.12, wy + 2.6, 3.6), 0.26, 7.2, mat_gold)
        add_cyl(col, f"Mans_ColR_{wy:.0f}", (8.12, wy + 2.6, 3.6), 0.26, 7.2, mat_gold)
        # Framed gold gallery art + glowing warm wall sconces on right wall so right side has rich luxury depth!
        add_box(col, f"Mans_FrameR_{wy:.0f}", (8.32, wy, 3.8), (0.10, 2.1, 2.8), mat_gold, bevel=0.02)
        add_box(col, f"Mans_ArtR_{wy:.0f}", (8.26, wy, 3.8), (0.04, 1.82, 2.52), make_mat(f"MansArt_{wy:.0f}", "#3b4c6b", roughness=0.55))
        add_cyl(col, f"Mans_Sconce_{wy:.0f}", (8.20, wy - 1.45, 3.4), 0.08, 0.28, mat_sconce)
    for wx in (-3.6, 0.0, 3.6):
        add_box(col, f"Mans_WinB_{wx:.0f}", (wx, 11.82, 4.0), (2.2, 0.10, 4.4), mat_moon_win)
        add_box(col, f"Mans_WinBMulV_{wx:.0f}", (wx, 11.75, 4.0), (0.09, 0.08, 4.4), mat_panel)
        add_box(col, f"Mans_WinBMulH_{wx:.0f}", (wx, 11.75, 4.0), (2.2, 0.08, 0.09), mat_panel)

    # Massive 20-Chair Banquet Table + Silver Place Settings & Goblets!
    add_box(col, "Banquet_Top", (0, 0.0, 0.84), (2.30, 13.4, 0.10), mat_mahog, bevel=0.025)
    add_box(col, "Banquet_GoldTrim", (0, 0.0, 0.78), (2.22, 13.3, 0.05), mat_gold)
    for ty in (-5.4, -1.8, 1.8, 5.4):
        add_cyl(col, f"Banquet_Ped_{ty:.1f}", (0, ty, 0.39), 0.26, 0.78, mat_mahog)

    for side in (-1, 1):
        for i in range(10):
            cy = -5.6 + i * 1.24
            cx = side * 1.48
            add_box(col, f"Chair_Seat_{side}_{i}", (cx, cy, 0.48), (0.52, 0.52, 0.08), mat_velvet, bevel=0.02)
            add_box(col, f"Chair_Back_{side}_{i}", (cx + side * 0.24, cy, 0.96), (0.08, 0.48, 0.92), mat_velvet, bevel=0.02)
            add_box(col, f"Chair_GoldTop_{side}_{i}", (cx + side * 0.24, cy, 1.44), (0.09, 0.50, 0.05), mat_gold)
            for dx in (-0.20, 0.20):
                for dy in (-0.20, 0.20):
                    add_cyl(col, f"Chair_Leg_{side}_{i}_{dx:.1f}_{dy:.1f}", (cx + dx, cy + dy, 0.24), 0.024, 0.46, mat_mahog, verts=8)
            # gleaming silver dinner charger plate + goblet at each empty seat!
            add_cyl(col, f"Plate_{side}_{i}", (side * 0.76, cy, 0.90), 0.16, 0.018, mat_silver, verts=18)
            add_cyl(col, f"Goblet_{side}_{i}", (side * 0.52, cy + 0.18, 0.97), 0.042, 0.14, mat_gold, verts=12)

    # Sculta 3-Tier Frosted Birthday Cake with 8 Lit Glowing Candles + Missed-Call Tablet!
    sp.load_prop("prop_birthday_cake", col, location=(0.0, 5.15, 0.89), rot_z_deg=0.0, scale=1.22, instance_name="Mansion_BirthdayCake")
    add_box(col, "Tablet_Body", (0.62, 5.55, 1.02), (0.34, 0.03, 0.24), mat_panel, rot_deg=(-18, 0, -25), bevel=0.01)
    add_box(col, "Tablet_Glow", (0.60, 5.52, 1.02), (0.30, 0.01, 0.20), mat_tablet_screen, rot_deg=(-18, 0, -25))

    # 2 Grand Sculta Gold & Crystal Chandeliers hanging over the banquet table!
    sp.load_prop("prop_chandelier", col, location=(0.0, -2.5, 4.55), rot_z_deg=0.0, scale=1.55, instance_name="Mansion_Chandelier1")
    sp.load_prop("prop_chandelier", col, location=(0.0,  3.5, 4.55), rot_z_deg=22.0, scale=1.55, instance_name="Mansion_Chandelier2")

    # Balanced Luxury Cinema Lighting (moody moonlight + warm golden chandelier & sconce pools — NO crushed black!)
    ed.add_area_light("Mans_MoonKey", (-7.6, 1.5, 4.4), (0.0, 2.5, 0.9), energy=680, size=4.2, color=(0.56, 0.76, 1.0))
    ed.add_area_light("Mans_CakeGlow", (0.0, 5.15, 1.75), (0.0, 5.15, 0.9), energy=95, size=0.55, color=(1.0, 0.78, 0.44))
    ed.add_area_light("Mans_Chand1", (0.0, -2.5, 4.45), (0.0, -2.5, 0.8), energy=420, size=2.4, color=(1.0, 0.86, 0.62))
    ed.add_area_light("Mans_Chand2", (0.0,  3.5, 4.45), (0.0,  3.5, 0.8), energy=420, size=2.4, color=(1.0, 0.86, 0.62))
    ed.add_area_light("Mans_WallBounce", (6.5, 0.0, 3.5), (0.0, 2.0, 2.0), energy=260, size=4.5, color=(1.0, 0.84, 0.64))

    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "kyle_mansion.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest.name} ({len(col.objects)} objects)")
    render_preview("set_04_kyle_mansion.png", (3.2, -7.8, 2.35), (0.0, 3.2, 1.55), lens=26.0, exposure=0.22)


# =============================================================================
# 5. ANTIVIRUS BOSS "THE TRIAL" (SCULTA SCULPTED MECHA!) + CYBER ARENA + PE CART
# =============================================================================
def build_boss_and_gym_props():
    ed.clear_scene()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.30, rot_z_deg=0, bg_visible=False)
    col = bpy.data.collections.new("Player2_Boss_And_Props")
    bpy.context.scene.collection.children.link(col)

    # Sculpted Sci-Fi Mecha Boss from Sculta (3.8m tall!)
    boss_root = sp.load_prop("boss_the_trial", col, location=(0.0, 0.0, 0.25), rot_z_deg=0.0, scale=1.08, instance_name="Boss_TheTrial_Root")
    # Sculta Rolling PE Dodgeball Cart + Stacked Blue Safety Mats!
    sp.load_prop("prop_pe_dodgeball_cart", col, location=(-3.6, 0.6, 0.0), rot_z_deg=18.0, scale=1.08, instance_name="Prop_DodgeballCart")

    mat_gym_mat = make_mat("Gym_MatBlue", "#1c56a8", roughness=0.52, coat=0.18)
    mats_root = bpy.data.objects.new("Prop_GymMats", None)
    col.objects.link(mats_root)
    mats_root.location = Vector((3.8, 0.6, 0.0))
    for k in range(3):
        m = add_box(col, f"GymMat_{k}", (0, 0, 0.12 + k * 0.245), (2.2, 1.4, 0.24), mat_gym_mat, rot_deg=(0, 0, k * 2.5), bevel=0.04)
        m.parent = mats_root

    # Dramatic Cyber-Grid Arena Stage just for the Boss Preview (removed cleanly before saving reusable .blend)
    stage_objs = []
    mat_flr = make_mat("BossFlr", "#141a26", roughness=0.18, coat=0.90)
    mat_grid_c = make_mat("GridCyan", "#24dcff", roughness=0.1, emit_hex="#24dcff", emit_str=8.0)
    mat_grid_r = make_mat("GridRed", "#ff2438", roughness=0.1, emit_hex="#ff2438", emit_str=10.0)
    stage_objs.append(add_box(col, "_PreviewFloor", (0, 0, -0.05), (28, 28, 0.1), mat_flr))
    # Glowing hexagonal/concentric boss summoning rings on the floor!
    bpy.ops.mesh.primitive_torus_add(major_radius=2.6, minor_radius=0.025, major_segments=64, location=(0, 0, 0.015))
    r1 = bpy.context.active_object; r1.data.materials.append(mat_grid_c)
    for c in list(r1.users_collection): c.objects.unlink(r1)
    col.objects.link(r1); stage_objs.append(r1)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.020, major_segments=64, location=(0, 0, 0.015))
    r2 = bpy.context.active_object; r2.data.materials.append(mat_grid_r)
    for c in list(r2.users_collection): c.objects.unlink(r2)
    col.objects.link(r2); stage_objs.append(r2)
    # Cyber hologram data pillars behind the Boss!
    for px, py, ph in ((-4.8, 3.8, 5.2), (4.8, 3.8, 5.2), (-2.6, 5.2, 6.0), (2.6, 5.2, 6.0)):
        stage_objs.append(add_box(col, f"_Pillar_{px:.1f}", (px, py, ph / 2), (0.45, 0.45, ph), make_mat("PilDark", "#182233", roughness=0.35, metallic=0.8)))
        stage_objs.append(add_box(col, f"_PillarStrip_{px:.1f}", (px, py - 0.24, ph / 2), (0.08, 0.04, ph * 0.88), mat_grid_c))

    ed.add_area_light("BossFront", (0.0, -7.2, 3.4), (0, 0, 2.3), energy=950, size=4.2, color=(0.90, 0.96, 1.0))
    ed.add_area_light("BossCyanKey", (-4.4, -4.2, 4.5), (0, 0, 2.3), energy=650, size=2.8, color=(0.35, 0.88, 1.0))
    ed.add_area_light("BossRedRim", (4.2, 4.2, 4.5), (0, 0, 2.5), energy=780, size=2.8, color=(1.0, 0.20, 0.28))

    render_preview("set_05_boss_trial.png", (1.2, -7.6, 2.15), (0.0, 0.0, 2.25), lens=32.0, exposure=0.14)
    for o in stage_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "player2_boss_trial.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[saved] {dest.name} ({len(col.objects)} objects)")


if __name__ == "__main__":
    build_hallway_cafeteria()
    build_school_courtyard()
    build_nana_house()
    build_kyle_mansion()
    build_boss_and_gym_props()
    print("ALL 5 UPGRADED EPISODE 1 SETS + SCULTA BOSS BUILT & PREVIEWED OK!")
