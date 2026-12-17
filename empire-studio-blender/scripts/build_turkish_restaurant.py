"""Empire Cinema 2.5 — Permanent Photorealistic Turkish Upscale Restaurant Set (`sets/turkish_restaurant.blend`).
Inspired by the iconic Istanbul restaurant in the Speed Turkish tea prank clip:
- Round 2K PBR marble tables with brass trim, Turkish tulip tea glasses, water glasses, plates & cutlery
- Cream upholstered armchairs (Sculta `prop_restaurant_chair`)
- Fluted cream limestone columns with carved brass capitals & warm wall sconces
- Slatted oak-wood coffered ceiling with warm cove LED strips & gold chandeliers
- Arched sunlit garden windows in the background with real 3D Poly Haven foliage (`potted_plant_01`, `fern_02`)
- Secondary background tables & canonical extras (`cast/extras/*.glb`) for authentic restaurant depth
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
import sculta_props as sp
import canonical_cast as cc


def _link(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_mat_solid(name, color, roughness=0.5, metallic=0.0, coat=0.0, emission=None, em_strength=0.0, alpha=1.0, transmission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0) if len(color) == 3 else color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if "Transmission Weight" in bsdf.inputs and transmission > 0:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and em_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0) if len(emission) == 3 else emission
        bsdf.inputs["Emission Strength"].default_value = em_strength
    return mat


def add_box(name, loc, size, mat, col, rot_deg=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_w
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    return _link(ob, col)


def add_cyl(name, loc, radius, depth, mat, col, segs=32, rot_deg=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    return _link(ob, col)


def add_uv_box(name, loc, size, mat, col, rot_deg=(0, 0, 0)):
    ob = add_box(name, loc, size, mat, col, rot_deg=rot_deg)
    # Clean box projection UVs proportional to meters
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * 0.5, co.y * 0.5)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * 0.5, co.z * 0.5)
            else:
                loop[uv_layer].uv = (co.x * 0.5, co.z * 0.5)
    bm.to_mesh(me)
    bm.free()
    return ob


def build_ornate_column(name, x, y, col, mat_stone, mat_brass, mat_sconce_glass, mat_warm_bulb, add_sconce_side=None):
    """Build an upscale Turkish restaurant fluted column with moulded plinth, carved brass capital & optional warm sconce."""
    # Plinth base
    add_uv_box(f"{name}_Plinth", (x, y, 0.22), (0.64, 0.64, 0.44), mat_stone, col)
    add_box(f"{name}_PlinthTrim", (x, y, 0.46), (0.68, 0.68, 0.05), mat_brass, col, bevel_w=0.008)
    # Main stone shaft
    add_uv_box(f"{name}_Shaft", (x, y, 2.05), (0.52, 0.52, 3.12), mat_stone, col)
    # Decorative vertical recessed flutes (protruding ribs around perimeter, zero Z-fighting!)
    for i in (-0.16, 0.0, 0.16):
        add_box(f"{name}_RibF_{i:.2f}", (x + i, y - 0.275, 2.05), (0.045, 0.03, 2.85), mat_stone, col)
        add_box(f"{name}_RibB_{i:.2f}", (x + i, y + 0.275, 2.05), (0.045, 0.03, 2.85), mat_stone, col)
        add_box(f"{name}_RibL_{i:.2f}", (x - 0.275, y + i, 2.05), (0.03, 0.045, 2.85), mat_stone, col)
        add_box(f"{name}_RibR_{i:.2f}", (x + 0.275, y + i, 2.05), (0.03, 0.045, 2.85), mat_stone, col)
    # Ornate stepped Ottoman capital
    add_box(f"{name}_Cap1", (x, y, 3.65), (0.60, 0.60, 0.10), mat_brass, col, bevel_w=0.01)
    add_box(f"{name}_Cap2", (x, y, 3.79), (0.72, 0.72, 0.18), mat_stone, col, bevel_w=0.015)
    add_box(f"{name}_Cap3", (x, y, 3.92), (0.80, 0.80, 0.08), mat_brass, col, bevel_w=0.01)

    if add_sconce_side == "-Y":
        sy = y - 0.30
        add_box(f"{name}_SconceBase", (x, sy, 2.30), (0.10, 0.04, 0.18), mat_brass, col, bevel_w=0.005)
        add_cyl(f"{name}_SconceArm", (x, sy - 0.08, 2.30), 0.012, 0.16, mat_brass, col, rot_deg=(90, 0, 0))
        add_cyl(f"{name}_SconceShade", (x, sy - 0.14, 2.37), 0.065, 0.18, mat_sconce_glass, col, segs=20)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.038, location=(x, sy - 0.14, 2.37))
        bulb = bpy.context.active_object
        bulb.name = f"{name}_SconceBulb"
        bulb.data.materials.append(mat_warm_bulb)
        _link(bulb, col)


def build_dining_table(name, x, y, radius, col, mat_marble, mat_brass, mat_walnut, mat_plate, mat_food, mat_glass, mat_water, is_hero=False):
    """Build a round marble restaurant table (`top Z = 0.740 m`) with plates, Turkish tea glasses, water glasses & cutlery."""
    # Pedestal foot & column
    add_cyl(f"{name}_Base", (x, y, 0.03), radius * 0.42, 0.06, mat_walnut, col)
    add_cyl(f"{name}_BaseRim", (x, y, 0.065), radius * 0.36, 0.015, mat_brass, col)
    add_cyl(f"{name}_Post", (x, y, 0.38), 0.075, 0.66, mat_walnut, col)
    # Marble slab top (Z=0.700..0.740)
    top = add_cyl(f"{name}_MarbleTop", (x, y, 0.720), radius, 0.040, mat_marble, col, segs=48)
    # Fix planar UV for marble top so veins flow naturally!
    bm = bmesh.new()
    bm.from_mesh(top.data)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = (co.x * 0.65 + 0.5, co.y * 0.65 + 0.5)
    bm.to_mesh(top.data)
    bm.free()
    # Brass edge ring slightly wider than marble (zero Z-fighting: Z=0.718, height 0.036, r=radius+0.004)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius + 0.002, minor_radius=0.014,
        major_segments=48, minor_segments=12,
        location=(x, y, 0.720)
    )
    rim = bpy.context.active_object
    rim.name = f"{name}_BrassRim"
    for p in rim.data.polygons:
        p.use_smooth = True
    rim.data.materials.append(mat_brass)
    _link(rim, col)

    top_z = 0.742
    # Ceramic plate with Turkish flatbread/salad
    px, py = (x + 0.16, y + 0.24) if is_hero else (x, y + 0.18)
    add_cyl(f"{name}_Plate", (px, py, top_z + 0.008), 0.145, 0.016, mat_plate, col, segs=28)
    add_cyl(f"{name}_Food", (px, py, top_z + 0.020), 0.095, 0.014, mat_food, col, segs=20)
    # Fork & knife beside plate
    add_box(f"{name}_Knife", (px + 0.18, py, top_z + 0.005), (0.014, 0.20, 0.006), mat_brass, col)
    add_box(f"{name}_Fork", (px - 0.18, py, top_z + 0.005), (0.014, 0.19, 0.006), mat_brass, col)

    # Sculta Turkish tulip tea glasses!
    sp.load_prop("prop_turkish_teaglass", col, location=(x - 0.22, y - 0.18, top_z), scale=1.05, instance_name=f"{name}_TeaGlass1")
    sp.load_prop("prop_turkish_teaglass", col, location=(x + 0.28, y - 0.08, top_z), scale=1.05, instance_name=f"{name}_TeaGlass2")

    # Clear water tumbler glass
    wx, wy = x - 0.04, y + 0.12
    add_cyl(f"{name}_WaterGlass", (wx, wy, top_z + 0.055), 0.036, 0.11, mat_glass, col, segs=24)
    add_cyl(f"{name}_WaterFill", (wx, wy, top_z + 0.042), 0.032, 0.072, mat_water, col, segs=20)

    if is_hero:
        # Second plate on foreground side + smartphone on table just like the real Speed clip!
        add_cyl(f"{name}_Plate2", (x - 0.28, y + 0.22, top_z + 0.008), 0.135, 0.016, mat_plate, col, segs=28)
        add_cyl(f"{name}_Food2", (x - 0.28, y + 0.22, top_z + 0.020), 0.085, 0.014, mat_food, col, segs=18)
        phone = sp.load_prop("prop_smartphone", col, location=(x - 0.24, y + 0.02, top_z + 0.006), rot_z_deg=22, scale=1.15, instance_name="Hero_TablePhone")
        phone.rotation_euler = Euler((math.radians(90), 0.0, math.radians(22)), "XYZ")


def build_turkish_restaurant_set():
    ed.clear_scene()
    col = bpy.data.collections.new("Set_TurkishRestaurant")
    bpy.context.scene.collection.children.link(col)

    # --- Materials (2K PBR Poly Haven + Cinema Metals/Glass) ---
    mat_marble = ed.make_polyhaven_pbr_mat(
        "TR_MarbleTop", "marble_01", uv_scale=(1.4, 1.4), roughness_mult=0.35, normal_strength=0.45,
        tint=(0.92, 0.90, 0.87, 1.0)
    )
    mat_floor = ed.make_polyhaven_pbr_mat(
        "TR_MarbleFloor", "grey_tiles", uv_scale=(4.0, 4.0), roughness_mult=0.38, normal_strength=0.55,
        tint=(0.86, 0.80, 0.72, 1.0)
    )
    mat_stone = ed.make_polyhaven_pbr_mat(
        "TR_Limestone", "beige_wall_001", uv_scale=(1.5, 1.5), roughness_mult=0.88, normal_strength=0.85,
        tint=(0.88, 0.82, 0.72, 1.0)
    )
    mat_wood = ed.make_polyhaven_pbr_mat(
        "TR_CeilingOak", "oak_wood_planks", uv_scale=(2.2, 2.2), roughness_mult=0.65, normal_strength=0.70,
        tint=(0.76, 0.58, 0.40, 1.0)
    )
    mat_brass = make_mat_solid("TR_AntiquedBrass", (0.76, 0.58, 0.24), roughness=0.24, metallic=0.92)
    mat_walnut = make_mat_solid("TR_DarkWalnut", (0.14, 0.09, 0.06), roughness=0.38, metallic=0.0, coat=0.25)
    mat_cove_led = make_mat_solid("TR_CoveLED", (1.0, 0.78, 0.40), roughness=0.2, emission=(1.0, 0.76, 0.36), em_strength=6.5)
    mat_warm_bulb = make_mat_solid("TR_WarmBulb", (1.0, 0.84, 0.50), roughness=0.2, emission=(1.0, 0.80, 0.42), em_strength=11.0)
    mat_sconce_glass = make_mat_solid("TR_SconceAmber", (0.98, 0.74, 0.38), roughness=0.18, alpha=0.55, transmission=0.65, emission=(1.0, 0.70, 0.28), em_strength=1.8)
    mat_window_day = make_mat_solid("TR_WindowGlow", (0.96, 0.98, 1.0), roughness=0.1, emission=(0.94, 0.97, 1.0), em_strength=3.2)
    mat_plate = make_mat_solid("TR_CeramicPlate", (0.94, 0.91, 0.84), roughness=0.18, coat=0.5)
    mat_food = make_mat_solid("TR_TurkishMeze", (0.76, 0.54, 0.24), roughness=0.72)
    mat_glass = make_mat_solid("TR_ClearGlass", (0.94, 0.98, 1.0), roughness=0.04, alpha=0.32, transmission=0.90)
    mat_water = make_mat_solid("TR_Water", (0.88, 0.95, 1.0), roughness=0.02, alpha=0.36, transmission=0.92)
    mat_frame_dark = make_mat_solid("TR_WindowFrame", (0.12, 0.11, 0.10), roughness=0.40, metallic=0.45)

    # --- Room Shell (11 m wide X=-5.5..5.5, 12 m deep Y=-4.5..7.5, height Z=4.1 m) ---
    # Floor at Z=0.00 (top face at Z=0)
    add_uv_box("TR_Floor", (0, 1.5, -0.05), (12.0, 13.0, 0.10), mat_floor, col)
    # Ceiling main slab at Z=4.15
    add_uv_box("TR_CeilingSlab", (0, 1.5, 4.20), (12.0, 13.0, 0.10), mat_wood, col)
    # Coffered ceiling beams + warm cove lighting (iconic look of the Speed clip!)
    for y_beam in (-2.5, 0.0, 2.5, 5.0):
        add_uv_box(f"TR_BeamY_{y_beam:.1f}", (0, y_beam, 3.96), (11.2, 0.36, 0.36), mat_stone, col)
        add_box(f"TR_CoveStrip_{y_beam:.1f}", (0, y_beam - 0.19, 4.02), (10.6, 0.03, 0.05), mat_cove_led, col)
    for x_beam in (-3.6, -1.2, 1.2, 3.6):
        add_uv_box(f"TR_BeamX_{x_beam:.1f}", (x_beam, 1.5, 3.96), (0.32, 12.2, 0.36), mat_stone, col)

    # Side walls (X=-5.4 and X=+5.4) & rear wall behind camera (Y=-4.2) for true 360° reflections!
    add_uv_box("TR_WallLeft", (-5.5, 1.5, 2.05), (0.24, 13.0, 4.2), mat_stone, col)
    add_uv_box("TR_WallRight", (5.5, 1.5, 2.05), (0.24, 13.0, 4.2), mat_stone, col)
    add_uv_box("TR_WallFrontCam", (0.0, -4.3, 2.05), (11.4, 0.24, 4.2), mat_stone, col)
    # Wainscoting wood trim on side walls
    add_uv_box("TR_WainscotL", (-5.32, 1.5, 0.55), (0.08, 12.4, 1.10), mat_walnut, col)
    add_uv_box("TR_WainscotR", (5.32, 1.5, 0.55), (0.08, 12.4, 1.10), mat_walnut, col)

    # Back wall at Y=7.0 with 5 tall sunlit windows + mullion frames + sunlit garden outside!
    add_uv_box("TR_BackWallLow", (0, 7.0, 0.45), (11.4, 0.28, 0.90), mat_stone, col)
    add_uv_box("TR_BackWallHigh", (0, 7.0, 3.72), (11.4, 0.28, 0.85), mat_stone, col)
    for x_pier in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):
        add_uv_box(f"TR_BackPier_{x_pier:.0f}", (x_pier, 7.0, 2.15), (0.48, 0.32, 2.55), mat_stone, col)
    for x_win in (-4.0, -2.0, 0.0, 2.0, 4.0):
        # Bright sunlit sky/garden backing behind glass
        add_box(f"TR_WinGlow_{x_win:.0f}", (x_win, 7.65, 2.15), (1.75, 0.04, 2.65), mat_window_day, col)
        # Elegant arched-top dark iron mullion grid
        add_box(f"TR_WinFrameV_{x_win:.0f}", (x_win, 7.02, 2.15), (0.05, 0.06, 2.45), mat_frame_dark, col)
        add_box(f"TR_WinFrameH1_{x_win:.0f}", (x_win, 7.02, 1.75), (1.55, 0.06, 0.05), mat_frame_dark, col)
        add_box(f"TR_WinFrameH2_{x_win:.0f}", (x_win, 7.02, 2.65), (1.55, 0.06, 0.05), mat_frame_dark, col)

    # --- 4 Ornate Fluted Turkish Columns (matching the exact iconic columns behind Speed!) ---
    build_ornate_column("TR_Col_BL", -1.45, 2.55, col, mat_stone, mat_brass, mat_sconce_glass, mat_warm_bulb, add_sconce_side="-Y")
    build_ornate_column("TR_Col_BR",  1.65, 2.55, col, mat_stone, mat_brass, mat_sconce_glass, mat_warm_bulb, add_sconce_side="-Y")
    build_ornate_column("TR_Col_FL", -2.95, 5.10, col, mat_stone, mat_brass, mat_sconce_glass, mat_warm_bulb, add_sconce_side="-Y")
    build_ornate_column("TR_Col_FR",  2.95, 5.10, col, mat_stone, mat_brass, mat_sconce_glass, mat_warm_bulb, add_sconce_side="-Y")

    # --- Gold Chandeliers hanging from coffered ceiling ---
    sp.load_prop("prop_chandelier", col, location=(0.0, 1.35, 3.05), scale=0.82, instance_name="TR_Chandelier_Center")
    sp.load_prop("prop_chandelier", col, location=(0.0, 4.45, 3.10), scale=0.78, instance_name="TR_Chandelier_Back")

    # --- Real 3D Poly Haven Potted Plants & Ferns along the sunlit back windows! ---
    potted_gltf = ed.ASSETS_DIR / "props" / "potted_plant_01" / "potted_plant_01.gltf"
    fern_gltf = ed.ASSETS_DIR / "foliage" / "fern_02" / "fern_02.gltf"
    if potted_gltf.exists():
        for i, (px, py, sc, rz) in enumerate([
            (-3.8, 6.2, 1.65, 25), (-1.9, 6.3, 1.55, 110),
            (0.2, 6.35, 1.70, 60), (2.1, 6.25, 1.60, 195), (4.0, 6.1, 1.75, 310),
            (-4.6, 2.4, 1.45, 45), (4.6, 2.4, 1.50, 210),
        ]):
            ed.import_gltf_to_collection(potted_gltf, col.name, location=(px, py, 0.0), rotation_deg=(0, 0, rz), scale=sc)
    if fern_gltf.exists():
        for fx, fy, sc in [(-2.6, 6.5, 1.1), (1.1, 6.5, 1.2), (3.2, 6.5, 1.0)]:
            ed.import_gltf_to_collection(fern_gltf, col.name, location=(fx, fy, 0.88), rotation_deg=(0, 0, 35), scale=sc)

    # --- HERO TABLE (center at X=0.0, Y=-0.45, radius=0.78 m -> Speed sits behind it at Y=+0.52 facing -Y camera!) ---
    build_dining_table(
        "HeroTable", 0.0, -0.45, 0.78, col,
        mat_marble, mat_brass, mat_walnut, mat_plate, mat_food, mat_glass, mat_water, is_hero=True
    )
    # Companion chair at Hero Table (left side, slightly angled) — Speed's own chair will be loaded in animate_speed.py so it can tip over!
    sp.load_prop("prop_restaurant_chair", col, location=(-1.02, -0.15, 0.0), rot_z_deg=-62, scale=1.02, instance_name="HeroTable_SideChairL")
    sp.load_prop("prop_restaurant_chair", col, location=(1.05, -0.25, 0.0), rot_z_deg=68, scale=1.02, instance_name="HeroTable_SideChairR")

    # --- Secondary Background Tables & Chairs (rich layered restaurant depth!) ---
    bg_tables = [
        ("BgTable_L1", -2.85, 1.65, 0.62),
        ("BgTable_R1",  2.95, 1.75, 0.62),
        ("BgTable_MidL", -1.45, 4.55, 0.62),
        ("BgTable_MidR",  1.55, 4.65, 0.62),
    ]
    for tname, tx, ty, tr in bg_tables:
        build_dining_table(
            tname, tx, ty, tr, col,
            mat_marble, mat_brass, mat_walnut, mat_plate, mat_food, mat_glass, mat_water, is_hero=False
        )
        sp.load_prop("prop_restaurant_chair", col, location=(tx - 0.78, ty, 0.0), rot_z_deg=-90, scale=0.98, instance_name=f"{tname}_ChL")
        sp.load_prop("prop_restaurant_chair", col, location=(tx + 0.78, ty, 0.0), rot_z_deg=90, scale=0.98, instance_name=f"{tname}_ChR")

    # --- Canonical Restaurant Diners in Background (seated extras, ZERO purple!) ---
    diners = [
        ("student_liam",  "bigHappy",  (-2.85 + 0.72, 1.65, -0.34), 90),
        ("student_sofia", "playful",   (-2.85 - 0.72, 1.65, -0.34), -90),
        ("student_noah",  "confident", ( 2.95 - 0.72, 1.75, -0.34), -90),
        ("student_mia",   "amazed",    ( 1.55 + 0.72, 4.65, -0.34), 90),
    ]
    for cid, expr, loc, rz in diners:
        try:
            d = cc.load_canonical_character(cid, expression=expr, location=loc, rot_z_deg=rz, scale=0.29, col_name=col.name)
            cc.pose_joint(d, "hip_L", (-86, 0, 0))
            cc.pose_joint(d, "hip_R", (-86, 0, 0))
            cc.pose_joint(d, "knee_L", (84, 0, 0))
            cc.pose_joint(d, "knee_R", (84, 0, 0))
            cc.pose_joint(d, "shoulder_L", (-32, 0, 10))
            cc.pose_joint(d, "shoulder_R", (-38, 0, -12))
            cc.pose_joint(d, "fore_L", (-42, 0, 0))
            cc.pose_joint(d, "fore_R", (-48, 0, 0))
        except Exception as e:
            print(f"[warn] extra {cid}: {e}")

    # --- Save reusable self-contained .blend ---
    bpy.ops.file.pack_all()
    dest = ed.SETS_DIR / "turkish_restaurant.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
    print(f"[SAVED SET] {dest} ({dest.stat().st_size / 1e6:.1f} MB)")

    # --- Quick single-frame preview render to verify set lighting & framing ---
    ed.setup_render_gpu(engine="CYCLES", width=720, height=1280, samples=20, exposure=0.12, look="AgX - Punchy", motion_blur=False)
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.32, rot_z_deg=35.0, bg_visible=False)
    ed.setup_cinema_compositor(bloom_threshold=1.18, bloom_strength=0.32, bloom_size=0.60, chroma_disp=0.002)

    ed.add_area_light("Key_Warm", (-1.4, -2.4, 2.75), (0.0, 0.25, 1.05), energy=150, size=1.6, color=(1.0, 0.93, 0.82))
    ed.add_area_light("Fill_Day", (2.6, -1.6, 2.2), (0.0, 0.3, 1.0), energy=65, size=2.2, color=(0.88, 0.94, 1.0))
    ed.add_area_light("Back_WindowSun", (0.0, 6.2, 2.6), (0.0, 0.5, 0.9), energy=280, size=5.5, size_y=2.0, color=(1.0, 0.97, 0.90))
    ed.add_area_light("Rim_Gold", (-0.8, 2.0, 2.8), (0.0, 0.45, 1.2), energy=95, size=1.2, color=(1.0, 0.86, 0.62))

    ed.create_camera("Cam_Preview", (0.08, -2.45, 1.38), (0.0, 0.55, 1.15), lens=36.0, dof_fstop=4.0, dof_dist=2.95)
    prev_out = STUDIO_ROOT / "projects" / "speed_tea_prank" / "set_preview.png"
    prev_out.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(prev_out)
    bpy.ops.render.render(write_still=True)
    print(f"[PREVIEW] {prev_out}")


if __name__ == "__main__":
    build_turkish_restaurant_set()
