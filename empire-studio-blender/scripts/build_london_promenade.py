"""Build permanent reusable Photorealistic London Promenade & 3D Painted Pit Set (sets/london_promenade.blend).
Empire Cinema 2.0 Standard (Blender 5.2 Cycles OptiX on RTX 4060):
- Poly Haven 2K real sky HDRI (kloofendal_48d_partly_cloudy_puresky_2k.exr) + golden afternoon sun
- Real Poly Haven 2K PBR textures: grey_tiles (paving stones), red_brick_03 (London Victorian brick),
  beige_wall_001 (Bath stone plaster), dark_brick_wall (pit shaft & cellar), asphalt_02 (avenue),
  concrete_floor_02 (steps, curbs & cracked rim), oak_wood_planks (benches)
- Real 3D photogrammetric Poly Haven trees & foliage (jacaranda_tree, tree_small_02, shrub_01,
  grass_medium_01, potted_plant_01) in stone urban tree-pits casting real lacy leaf shadows!
- Physical 4-slab non-overlapping sidewalk opening (ZERO Z-fighting!) around the 3D cracked staircase pit
- Iconic glossy red London double-decker bus across the avenue + British K6 red telephone box + Victorian lamps
- Toggleable Pit_BottomChamber collection (for S7 punchline at Z = -14.0m) + Pit_AbyssShaft collection (S1-S6)
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed

HOLE_HW = 0.95  # X: -0.95 .. +0.95 m (1.90 m wide)
HOLE_HD = 0.78  # Y: -0.78 .. +0.78 m (1.56 m deep)
PIT_BOTTOM_Z = -14.0


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_simple_pbr(name: str, base_rgba, roughness=0.4, metallic=0.0, coat=0.0, coat_rough=0.1, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_box_uv_mat(name: str, folder_name: str, scale_m: float = 2.0, roughness_mult: float = 1.0, normal_strength: float = 0.95, tint=None):
    """Poly Haven 2K PBR material using Object-space Box projection -> 100% consistent real-world texel density on every box/slab (ZERO stretched UVs!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    inv = 1.0 / max(0.05, scale_m)
    mp.inputs["Scale"].default_value = (inv, inv, inv)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    tex_dir = ed.ASSETS_DIR / "textures" / folder_name

    def find_map(tag):
        for p in tex_dir.glob(f"*_{tag}_*"):
            return p
        return None

    diff_p = find_map("diffuse")
    nor_p = find_map("nor_gl")
    rough_p = find_map("rough")
    ao_p = find_map("ao")

    def add_img(path, non_color=False):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path), check_existing=True)
        if non_color:
            node.image.colorspace_settings.name = "Non-Color"
        node.projection = "BOX"
        node.projection_blend = 0.15
        nt.links.new(mp.outputs["Vector"], node.inputs["Vector"])
        return node

    if diff_p:
        tex_d = add_img(diff_p, False)
        col_out = tex_d.outputs["Color"]
        if ao_p:
            tex_ao = add_img(ao_p, True)
            mix_ao = nt.nodes.new("ShaderNodeMix")
            mix_ao.data_type = "RGBA"
            mix_ao.blend_type = "MULTIPLY"
            mix_ao.inputs["Factor"].default_value = 0.50
            nt.links.new(col_out, mix_ao.inputs["A"])
            nt.links.new(tex_ao.outputs["Color"], mix_ao.inputs["B"])
            col_out = mix_ao.outputs["Result"]
        if tint is not None:
            mix_t = nt.nodes.new("ShaderNodeMix")
            mix_t.data_type = "RGBA"
            mix_t.blend_type = "MULTIPLY"
            mix_t.inputs["Factor"].default_value = 0.55
            nt.links.new(col_out, mix_t.inputs["A"])
            mix_t.inputs["B"].default_value = tint
            col_out = mix_t.outputs["Result"]
        nt.links.new(col_out, bsdf.inputs["Base Color"])

    if rough_p:
        tex_r = add_img(rough_p, True)
        if roughness_mult != 1.0:
            m_node = nt.nodes.new("ShaderNodeMath")
            m_node.operation = "MULTIPLY"
            m_node.use_clamp = True
            m_node.inputs[1].default_value = roughness_mult
            nt.links.new(tex_r.outputs["Color"], m_node.inputs[0])
            nt.links.new(m_node.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])

    if nor_p:
        tex_n = add_img(nor_p, True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def add_box(col, name, dims, loc, mat, rot_deg=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = dims
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    if mat:
        ob.data.materials.append(mat)
    link_only(ob, col)
    if parent:
        ob.parent = parent
    return ob


def add_cyl(col, name, radius, depth, loc, mat, rot_deg=(0, 0, 0), verts=20, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    if mat:
        ob.data.materials.append(mat)
    link_only(ob, col)
    if parent:
        ob.parent = parent
    return ob


def scatter_gltf(gltf_path: Path, col, placements):
    """Import a Poly Haven glTF botanical model ONCE and instance its mesh data across all placements."""
    if not gltf_path.exists() or not placements:
        print(f"  [warn] missing gltf: {gltf_path}")
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    imported = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in imported if o.type == "MESH"]

    for idx, (loc, sc, rz) in enumerate(placements):
        if idx == 0:
            root = bpy.data.objects.new(f"{gltf_path.stem}_0", None)
            col.objects.link(root)
            for o in imported:
                link_only(o, col)
                if o.parent is None:
                    o.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")
        else:
            root = bpy.data.objects.new(f"{gltf_path.stem}_{idx}", None)
            col.objects.link(root)
            for src in mesh_objs:
                dup = bpy.data.objects.new(f"{src.name}_i{idx}", src.data)
                dup.matrix_local = src.matrix_local.copy()
                col.objects.link(dup)
                dup.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")


def build_london_bus(col, loc, rot_z_deg=0.0):
    """Realistic glossy red London double-decker bus across the background avenue!"""
    root = bpy.data.objects.new("LondonBus_Root", None)
    col.objects.link(root)
    root.location = Vector(loc)
    root.rotation_euler = Euler((0, 0, math.radians(rot_z_deg)), "XYZ")

    red = make_simple_pbr("Bus_Red", ed.hex_to_linear("#ba161e"), roughness=0.14, metallic=0.18, coat=1.0, coat_rough=0.06)
    cream = make_simple_pbr("Bus_Cream", ed.hex_to_linear("#ece3cf"), roughness=0.35, coat=0.4)
    glass = make_simple_pbr("Bus_Glass", ed.hex_to_linear("#0e1620"), roughness=0.04, metallic=0.25, coat=1.0, coat_rough=0.03)
    rubber = make_simple_pbr("Bus_Tire", ed.hex_to_linear("#16171b"), roughness=0.88)
    chrome = make_simple_pbr("Bus_Rim", ed.hex_to_linear("#cfd4dc"), roughness=0.18, metallic=0.92)
    glow_hl = make_simple_pbr("Bus_Headlight", (1, 0.96, 0.85, 1), roughness=0.1, emission=(1.0, 0.94, 0.78, 1), emission_strength=4.0)
    glow_sign = make_simple_pbr("Bus_Route", (1, 0.78, 0.18, 1), roughness=0.3, emission=(1.0, 0.72, 0.12, 1), emission_strength=2.5)

    # Length along X = 9.2m, Width along Y = 2.45m, Height = 4.35m (authentic Routemaster proportions!)
    add_box(col, "Bus_Lower", (9.2, 2.42, 1.85), (0, 0, 1.48), red, bevel=0.10, parent=root)
    add_box(col, "Bus_Upper", (9.0, 2.38, 1.85), (-0.05, 0, 3.30), red, bevel=0.14, parent=root)
    add_box(col, "Bus_Stripe", (9.26, 2.48, 0.18), (0, 0, 2.42), cream, bevel=0.02, parent=root)
    # Side window strips (offset clearly outside body)
    for sy in (-1, 1):
        for wx in (-3.2, -1.6, 0.0, 1.6, 3.2):
            add_box(col, f"Bus_WinL_{sy}_{wx}", (1.32, 0.06, 0.92), (wx, sy * 1.22, 1.68), glass, bevel=0.02, parent=root)
            add_box(col, f"Bus_WinU_{sy}_{wx}", (1.32, 0.06, 0.98), (wx, sy * 1.20, 3.40), glass, bevel=0.02, parent=root)
    # Front windshield + amber route box + headlights + bumper
    add_box(col, "Bus_FrontGlassL", (0.08, 2.1, 0.96), (4.62, 0, 1.72), glass, bevel=0.02, parent=root)
    add_box(col, "Bus_FrontGlassU", (0.08, 2.1, 0.98), (4.50, 0, 3.42), glass, bevel=0.02, parent=root)
    add_box(col, "Bus_RouteBox", (0.08, 1.6, 0.30), (4.58, 0, 2.66), glow_sign, bevel=0.02, parent=root)
    add_box(col, "Bus_Bumper", (0.24, 2.50, 0.24), (4.62, 0, 0.66), rubber, bevel=0.04, parent=root)
    for sy in (-0.82, 0.82):
        add_cyl(col, f"Bus_HL_{sy}", 0.13, 0.08, (4.62, sy, 0.96), glow_hl, rot_deg=(0, 90, 0), parent=root)
    # 4 Wheels
    for sx in (-2.75, 2.65):
        for sy in (-1.14, 1.14):
            add_cyl(col, f"Bus_Tire_{sx}_{sy}", 0.54, 0.28, (sx, sy, 0.54), rubber, rot_deg=(90, 0, 0), parent=root)
            add_cyl(col, f"Bus_Rim_{sx}_{sy}", 0.28, 0.31, (sx, sy, 0.54), chrome, rot_deg=(90, 0, 0), parent=root)


def build_phone_booth(col, loc, rot_z_deg=0.0):
    """Authentic British K6 Red Telephone Box."""
    root = bpy.data.objects.new("PhoneBooth_Root", None)
    col.objects.link(root)
    root.location = Vector(loc)
    root.rotation_euler = Euler((0, 0, math.radians(rot_z_deg)), "XYZ")

    red = make_simple_pbr("K6_Red", ed.hex_to_linear("#b8141b"), roughness=0.22, metallic=0.15, coat=0.85, coat_rough=0.12)
    base_m = make_simple_pbr("K6_Base", ed.hex_to_linear("#1d1f24"), roughness=0.65)
    glass = make_simple_pbr("K6_Glass", ed.hex_to_linear("#1c2b3a"), roughness=0.05, metallic=0.2, coat=1.0)
    sign_m = make_simple_pbr("K6_Sign", (0.98, 0.95, 0.88, 1), roughness=0.3, emission=(1.0, 0.92, 0.72, 1), emission_strength=1.2)

    add_box(col, "K6_Plinth", (0.98, 0.98, 0.14), (0, 0, 0.07), base_m, bevel=0.02, parent=root)
    for sx in (-0.40, 0.40):
        for sy in (-0.40, 0.40):
            add_box(col, f"K6_Col_{sx}_{sy}", (0.12, 0.12, 2.22), (sx, sy, 1.24), red, bevel=0.015, parent=root)
    add_box(col, "K6_Kick", (0.88, 0.88, 0.52), (0, 0, 0.40), red, bevel=0.015, parent=root)
    add_box(col, "K6_Core", (0.74, 0.74, 1.62), (0, 0, 1.48), glass, parent=root)
    for mz in (0.92, 1.28, 1.64, 2.00):
        add_box(col, f"K6_Bar_{mz}", (0.88, 0.88, 0.035), (0, 0, mz), red, parent=root)
    add_box(col, "K6_Crown", (0.98, 0.98, 0.24), (0, 0, 2.38), red, bevel=0.025, parent=root)
    add_box(col, "K6_SignX", (0.70, 1.01, 0.13), (0, 0, 2.38), sign_m, parent=root)
    add_box(col, "K6_SignY", (1.01, 0.70, 0.13), (0, 0, 2.38), sign_m, parent=root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.49, location=(0, 0, 2.46))
    dome = bpy.context.active_object
    dome.name = "K6_Dome"
    dome.scale = (1.0, 1.0, 0.44)
    dome.data.polygons.foreach_set("use_smooth", [True] * len(dome.data.polygons))
    dome.data.materials.append(red)
    link_only(dome, col)
    dome.parent = root


def build_victorian_lamp(col, loc, name_idx: int):
    iron = make_simple_pbr("London_Iron", ed.hex_to_linear("#1b1f26"), roughness=0.34, metallic=0.84)
    lantern = make_simple_pbr("London_Lantern", (1.0, 0.95, 0.84, 1), roughness=0.14, coat=0.9, emission=(1.0, 0.88, 0.62, 1), emission_strength=1.4)
    root = bpy.data.objects.new(f"VictorianLamp_{name_idx}", None)
    col.objects.link(root)
    root.location = Vector(loc)
    add_cyl(col, f"VL_Base_{name_idx}", 0.15, 0.72, (0, 0, 0.36), iron, verts=14, parent=root)
    add_cyl(col, f"VL_Pole_{name_idx}", 0.055, 3.4, (0, 0, 2.35), iron, verts=12, parent=root)
    add_box(col, f"VL_Bar_{name_idx}", (0.48, 0.05, 0.05), (0, 0, 3.82), iron, bevel=0.01, parent=root)
    add_cyl(col, f"VL_Glass_{name_idx}", 0.17, 0.46, (0, 0, 4.24), lantern, verts=6, parent=root)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.25, depth=0.28, location=(0, 0, 4.58))
    cap = bpy.context.active_object
    cap.name = f"VL_Cap_{name_idx}"
    cap.data.materials.append(iron)
    link_only(cap, col)
    cap.parent = root


def build_townhouse_block(col, side: int, y_center: float, len_y: float, stories: int, wall_mat, shop_hex: str, trim_mat, glass_mat, roof_mat, iron_mat, idx: int):
    """Detailed Victorian/Georgian London townhouse storefront (side = -1 left at X=-5.4, +1 right at X=+5.4)."""
    root = bpy.data.objects.new(f"Townhouse_{side}_{idx}", None)
    col.objects.link(root)
    front_x = side * 5.4
    depth_x = 4.6
    total_h = 3.2 + (stories - 1) * 2.7
    root.location = Vector((front_x + side * (depth_x * 0.5), y_center, 0.0))

    face_x = -side * (depth_x * 0.5)
    add_box(col, f"TH_Body_{side}_{idx}", (depth_x, len_y - 0.04, total_h), (0, 0, total_h * 0.5), wall_mat, bevel=0.03, parent=root)

    # Ground-floor timber shopfront + recessed glossy glass display + warm backlit interior!
    shop_mat = make_simple_pbr(f"ShopMat_{side}_{idx}", ed.hex_to_linear(shop_hex), roughness=0.38, coat=0.35)
    warm_back = make_simple_pbr(f"ShopWarm_{side}_{idx}", ed.hex_to_linear("#f5dcb4"), roughness=0.75, emission=(1.0, 0.86, 0.62, 1), emission_strength=0.45)
    add_box(col, f"TH_Shop_{side}_{idx}", (0.24, len_y - 0.14, 3.1), (face_x - side * 0.08, 0, 1.55), shop_mat, bevel=0.02, parent=root)
    win_len = len_y * 0.68
    add_box(col, f"TH_Warm_{side}_{idx}", (0.06, win_len, 1.85), (face_x - side * 0.18, 0, 1.52), warm_back, parent=root)
    add_box(col, f"TH_Glass_{side}_{idx}", (0.04, win_len - 0.08, 1.78), (face_x - side * 0.22, 0, 1.52), glass_mat, parent=root)
    for dy in (-win_len * 0.25, 0.0, win_len * 0.25):
        add_box(col, f"TH_Mul_{side}_{idx}_{dy:.1f}", (0.08, 0.07, 1.86), (face_x - side * 0.23, dy, 1.52), shop_mat, parent=root)
    # Sloped cafe awning extending over the sidewalk (casts real sunlight shadows!)
    awn_mat = make_simple_pbr(f"AwnMat_{side}_{idx}", ed.hex_to_linear(shop_hex), roughness=0.78)
    add_box(col, f"TH_Awn_{side}_{idx}", (1.15, len_y - 0.45, 0.07), (face_x - side * 0.62, 0, 2.52), awn_mat, rot_deg=(0, side * 18, 0), bevel=0.015, parent=root)

    # Bath stone cornices & mansard roof
    add_box(col, f"TH_Cornice1_{side}_{idx}", (0.34, len_y + 0.04, 0.22), (face_x - side * 0.12, 0, 3.16), trim_mat, bevel=0.02, parent=root)
    add_box(col, f"TH_Cornice2_{side}_{idx}", (0.44, len_y + 0.06, 0.30), (face_x - side * 0.16, 0, total_h + 0.08), trim_mat, bevel=0.03, parent=root)
    add_box(col, f"TH_Roof_{side}_{idx}", (depth_x - 0.3, len_y - 0.12, 1.3), (side * 0.12, 0, total_h + 0.72), roof_mat, bevel=0.04, parent=root)

    # Upper recessed Georgian sash windows with Bath-stone sills, headers & black iron Juliet balconies
    win_ys = (-1.85, 0.0, 1.85) if len_y >= 5.6 else (-1.35, 1.35)
    for fl in range(1, stories):
        wz = 3.2 + (fl - 1) * 2.7 + 1.45
        for wy in win_ys:
            add_box(col, f"TH_WF_{side}_{idx}_{fl}_{wy:.1f}", (0.12, 1.02, 1.58), (face_x - side * 0.05, wy, wz), trim_mat, parent=root)
            add_box(col, f"TH_WG_{side}_{idx}_{fl}_{wy:.1f}", (0.08, 0.86, 1.42), (face_x - side * 0.10, wy, wz), glass_mat, parent=root)
            add_box(col, f"TH_WS1_{side}_{idx}_{fl}_{wy:.1f}", (0.06, 0.88, 0.05), (face_x - side * 0.14, wy, wz + 0.06), trim_mat, parent=root)
            add_box(col, f"TH_WS2_{side}_{idx}_{fl}_{wy:.1f}", (0.06, 0.05, 1.44), (face_x - side * 0.14, wy, wz), trim_mat, parent=root)
            add_box(col, f"TH_Sill_{side}_{idx}_{fl}_{wy:.1f}", (0.26, 1.18, 0.14), (face_x - side * 0.12, wy, wz - 0.82), trim_mat, bevel=0.015, parent=root)
            add_box(col, f"TH_Head_{side}_{idx}_{fl}_{wy:.1f}", (0.24, 1.20, 0.16), (face_x - side * 0.11, wy, wz + 0.84), trim_mat, bevel=0.015, parent=root)
            if fl == 1:
                add_box(col, f"TH_Bal_{side}_{idx}_{wy:.1f}", (0.04, 1.16, 0.04), (face_x - side * 0.28, wy, wz - 0.30), iron_mat, parent=root)
                for b in range(-3, 4):
                    add_box(col, f"TH_Bar_{side}_{idx}_{wy:.1f}_{b}", (0.025, 0.025, 0.48), (face_x - side * 0.28, wy + b * 0.17, wz - 0.54), iron_mat, parent=root)


def build_london_promenade():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=32, exposure=-0.08, look="AgX - Punchy")

    # 1. Real Photographic Poly Haven 2K Blue Sky HDRI + crisp golden afternoon sunlight!
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=28.0, bg_visible=True)
    ed.add_sun_light("Sun_London", (44, 18, -32), energy=5.2, angle_deg=1.5, color=(1.0, 0.96, 0.89))

    set_col = bpy.data.collections.new("Set_LondonPromenade")
    bpy.context.scene.collection.children.link(set_col)

    abyss_col = bpy.data.collections.new("Pit_AbyssShaft")
    bpy.context.scene.collection.children.link(abyss_col)

    bottom_col = bpy.data.collections.new("Pit_BottomChamber")
    bpy.context.scene.collection.children.link(bottom_col)

    # ---- Authentic Poly Haven 2K PBR Materials (Object-space Box UV -> ZERO stretching!) ----
    paving_mat = make_box_uv_mat("London_Paving", "grey_tiles", scale_m=2.0, roughness_mult=0.95, normal_strength=1.05, tint=(0.94, 0.92, 0.88, 1.0))
    concrete_mat = make_box_uv_mat("London_Concrete", "concrete_floor_02", scale_m=2.2, roughness_mult=1.0, normal_strength=1.0, tint=(0.92, 0.91, 0.89, 1.0))
    chalk_mat = make_box_uv_mat("London_ChalkRim", "concrete_floor_02", scale_m=1.6, roughness_mult=1.08, normal_strength=0.9, tint=(0.96, 0.96, 0.94, 1.0))
    brick_red = make_box_uv_mat("London_RedBrick", "red_brick_03", scale_m=2.2, roughness_mult=1.0, normal_strength=1.15)
    brick_warm = make_box_uv_mat("London_WarmBrick", "red_brick_03", scale_m=2.3, roughness_mult=1.0, normal_strength=1.1, tint=(0.92, 0.82, 0.68, 1.0))
    plaster_cream = make_box_uv_mat("London_CreamPlaster", "beige_wall_001", scale_m=2.6, roughness_mult=0.95, normal_strength=0.85, tint=(0.96, 0.92, 0.84, 1.0))
    plaster_sage = make_box_uv_mat("London_SagePlaster", "beige_wall_001", scale_m=2.6, roughness_mult=0.95, normal_strength=0.85, tint=(0.82, 0.85, 0.78, 1.0))
    pit_brick = make_box_uv_mat("Pit_DarkBrick", "dark_brick_wall", scale_m=1.7, roughness_mult=1.05, normal_strength=1.25)
    pit_deep = make_box_uv_mat("Pit_DeepBrick", "dark_brick_wall", scale_m=1.9, roughness_mult=1.15, normal_strength=1.15, tint=(0.24, 0.24, 0.27, 1.0))
    asphalt_mat = make_box_uv_mat("London_Asphalt", "asphalt_02", scale_m=3.6, roughness_mult=0.95, normal_strength=1.1)
    wood_mat = make_box_uv_mat("London_BenchWood", "oak_wood_planks", scale_m=1.4, roughness_mult=0.92, normal_strength=1.0)
    trim_mat = make_box_uv_mat("London_BathStone", "beige_wall_001", scale_m=2.0, roughness_mult=0.9, normal_strength=0.65, tint=(0.96, 0.93, 0.86, 1.0))
    roof_mat = make_simple_pbr("London_SlateRoof", ed.hex_to_linear("#2b303a"), roughness=0.72)
    iron_mat = make_simple_pbr("London_WroughtIron", ed.hex_to_linear("#1a1e24"), roughness=0.34, metallic=0.84)
    glass_mat = make_simple_pbr("London_ArchGlass", ed.hex_to_linear("#16283a"), roughness=0.04, metallic=0.28, coat=1.0, coat_rough=0.03)
    soil_mat = make_box_uv_mat("TreePit_Soil", "leafy_grass", scale_m=1.2, roughness_mult=1.15, normal_strength=1.1, tint=(0.45, 0.35, 0.24, 1.0))
    stripe_mat = make_simple_pbr("Road_Stripe", ed.hex_to_linear("#ece6d6"), roughness=0.82)

    # =========================================================================
    # 1. SIDEWALK PROMENADE (4 EXACT NON-OVERLAPPING PAVING SLABS -> ZERO Z-FIGHTING!)
    # =========================================================================
    # Hole opening: X in [-0.95, +0.95], Y in [-0.78, +0.78], top surface at Z = 0.0!
    # Promenade spans X in [-7.5, +7.5], Y in [-12.0, +18.0], thickness = 0.30 m (Z = -0.30 .. 0.0)
    hw, hd = HOLE_HW, HOLE_HD
    add_box(set_col, "Paving_Left", (7.5 - hw, 30.0, 0.30), (-(7.5 + hw) * 0.5, 3.0, -0.15), paving_mat, bevel=0.008)
    add_box(set_col, "Paving_Right", (7.5 - hw, 30.0, 0.30), ((7.5 + hw) * 0.5, 3.0, -0.15), paving_mat, bevel=0.008)
    add_box(set_col, "Paving_Back", (hw * 2.0, 18.0 - hd, 0.30), (0.0, (18.0 + hd) * 0.5, -0.15), paving_mat, bevel=0.008)
    add_box(set_col, "Paving_Front", (hw * 2.0, 12.0 - hd, 0.30), (0.0, -(12.0 + hd) * 0.5, -0.15), paving_mat, bevel=0.008)

    # Granite curb along the cross-avenue edge (Y = +18.12 m)
    add_box(set_col, "Avenue_Curb", (24.0, 0.24, 0.24), (0.0, 18.12, -0.06), concrete_mat, bevel=0.02)
    # Cross-avenue real 2K asphalt road (Y = +18.24 .. +26.8 m, top Z = -0.12 m)
    add_box(set_col, "Avenue_Road", (64.0, 9.0, 0.24), (0.0, 22.7, -0.24), asphalt_mat)
    # Far sidewalk across the avenue (Y = +27.2 .. +42.0 m)
    add_box(set_col, "Far_Sidewalk", (64.0, 15.0, 0.30), (0.0, 34.7, -0.15), paving_mat)
    for sx in range(-18, 20, 4):
        add_box(set_col, f"Road_Dash_{sx}", (1.9, 0.16, 0.014), (sx, 22.6, -0.112), stripe_mat)

    # =========================================================================
    # 2. THE HERO 3D CRACKED STONE STAIRCASE PIT (X: ±0.95m, Y: ±0.78m)
    # =========================================================================
    # Upper brick shaft (Z = -0.12 .. -3.2m) — ALWAYS visible!
    uh = 3.1
    add_box(set_col, "Pit_Up_Back", (hw * 2 + 0.32, 0.16, uh), (0, hd + 0.08, -0.12 - uh * 0.5), pit_brick)
    add_box(set_col, "Pit_Up_Front", (hw * 2 + 0.32, 0.16, uh), (0, -hd - 0.08, -0.12 - uh * 0.5), pit_brick)
    add_box(set_col, "Pit_Up_Left", (0.16, hd * 2, uh), (-hw - 0.08, 0, -0.12 - uh * 0.5), pit_brick)
    add_box(set_col, "Pit_Up_Right", (0.16, hd * 2, uh), (hw + 0.08, 0, -0.12 - uh * 0.5), pit_brick)

    # Descending 3D carved stone staircase steps along the +Y back wall & side ledges (matches the viral 3D painted staircase!)
    for i in range(4):
        sz = -0.18 - i * 0.24
        sw = 0.22 - i * 0.025
        add_box(set_col, f"Pit_StepL_{i}", (sw, hd * 2 - 0.04, 0.16), (-hw + sw * 0.5, 0, sz), concrete_mat, bevel=0.012)
        add_box(set_col, f"Pit_StepR_{i}", (sw, hd * 2 - 0.04, 0.16), (hw - sw * 0.5, 0, sz), concrete_mat, bevel=0.012)
        ty = hd - 0.10 - i * 0.06
        add_box(set_col, f"Pit_StepBack_{i}", (hw * 2 - 0.44, 0.18, 0.14), (0, ty, sz + 0.04), concrete_mat, bevel=0.012)

    # Jagged cracked concrete/chalk fracture shards around the rim (staggered heights -> ZERO Z-fighting!)
    rim_specs = [
        (-0.88, 0.86, 0.42, 0.19, 5), (-0.42, 0.88, 0.46, 0.21, -4), (0.04, 0.86, 0.50, 0.18, 3),
        (0.50, 0.88, 0.44, 0.20, -6), (0.90, 0.85, 0.40, 0.18, 7),
        (-0.88, -0.86, 0.44, 0.19, -5), (-0.40, -0.88, 0.48, 0.21, 4), (0.06, -0.86, 0.48, 0.18, -3),
        (0.52, -0.88, 0.44, 0.20, 5), (0.90, -0.86, 0.40, 0.19, -6),
        (-1.05, 0.52, 0.20, 0.42, -5), (-1.07, 0.08, 0.22, 0.46, 4), (-1.05, -0.38, 0.20, 0.44, -4), (-1.04, -0.72, 0.18, 0.28, 6),
        (1.05, 0.52, 0.20, 0.42, 5), (1.07, 0.08, 0.22, 0.46, -4), (1.05, -0.38, 0.20, 0.44, 4), (1.04, -0.72, 0.18, 0.28, -6),
    ]
    for idx, (rx, ry, rw, rd, rot) in enumerate(rim_specs):
        rh = 0.024 + (idx % 3) * 0.008
        add_box(set_col, f"Pit_Rim_{idx:02d}", (rw, rd, rh), (rx, ry, rh * 0.5 + 0.002), chalk_mat if idx % 3 != 0 else concrete_mat, rot_deg=(0, 0, rot), bevel=0.006)

    # Deep Abyss Shaft (collection Pit_AbyssShaft — visible in S1..S6, hidden in S7!)
    dh = 22.0
    add_box(abyss_col, "Pit_Deep_Back", (hw * 2 + 0.32, 0.16, dh), (0, hd + 0.08, -3.2 - dh * 0.5), pit_deep)
    add_box(abyss_col, "Pit_Deep_Front", (hw * 2 + 0.32, 0.16, dh), (0, -hd - 0.08, -3.2 - dh * 0.5), pit_deep)
    add_box(abyss_col, "Pit_Deep_Left", (0.16, hd * 2, dh), (-hw - 0.08, 0, -3.2 - dh * 0.5), pit_deep)
    add_box(abyss_col, "Pit_Deep_Right", (0.16, hd * 2, dh), (hw + 0.08, 0, -3.2 - dh * 0.5), pit_deep)
    for k, rz in enumerate(range(-4, -22, -2)):
        add_box(abyss_col, f"Pit_RibB_{k}", (hw * 2 - 0.02, 0.09, 0.10), (0, hd - 0.045, rz), pit_brick)
        add_box(abyss_col, f"Pit_RibF_{k}", (hw * 2 - 0.02, 0.09, 0.10), (0, -hd + 0.045, rz), pit_brick)
        add_box(abyss_col, f"Pit_RibL_{k}", (0.09, hd * 2 - 0.18, 0.10), (-hw + 0.045, 0, rz), pit_brick)
        add_box(abyss_col, f"Pit_RibR_{k}", (0.09, hd * 2 - 0.18, 0.10), (hw - 0.045, 0, rz), pit_brick)
    void_mat = make_simple_pbr("Pit_Void", (0.005, 0.006, 0.008, 1.0), roughness=1.0)
    add_box(abyss_col, "Pit_VoidCap", (hw * 2.4, hd * 2.4, 0.1), (0, 0, -25.0), void_mat)

    # =========================================================================
    # 3. PIT BOTTOM CHAMBER (collection Pit_BottomChamber — Z = -14.0m for S7!)
    # =========================================================================
    pz = PIT_BOTTOM_Z
    cellar_floor = make_box_uv_mat("Cellar_Floor", "grey_tiles", scale_m=1.6, roughness_mult=0.92, normal_strength=1.15, tint=(0.62, 0.60, 0.58, 1.0))
    add_box(bottom_col, "Cellar_Floor", (6.4, 7.6, 0.30), (0, -0.6, pz - 0.15), cellar_floor)
    add_box(bottom_col, "Cellar_WallBack", (6.4, 0.30, 5.6), (0, 1.8, pz + 2.8), pit_brick)
    add_box(bottom_col, "Cellar_WallL", (0.30, 7.6, 5.6), (-2.6, -0.6, pz + 2.8), pit_brick)
    add_box(bottom_col, "Cellar_WallR", (0.30, 7.6, 5.6), (2.6, -0.6, pz + 2.8), pit_brick)
    add_box(bottom_col, "Cellar_CeilBack", (6.4, 1.5, 0.30), (0, 1.4, pz + 5.5), pit_deep)
    add_box(bottom_col, "Cellar_CeilFront", (6.4, 2.8, 0.30), (0, -2.5, pz + 5.5), pit_deep)

    # Realistic spilled metallic grey paint can + glossy wet grey paint puddle + wooden paintbrush + dropped smartphone!
    tin_mat = make_simple_pbr("PaintCan_Tin", ed.hex_to_linear("#cfd4dc"), roughness=0.22, metallic=0.92)
    label_mat = make_simple_pbr("PaintCan_Label", ed.hex_to_linear("#d93226"), roughness=0.42, coat=0.25)
    wet_paint = make_simple_pbr("Paint_WetGrey", ed.hex_to_linear("#828890"), roughness=0.06, coat=1.0, coat_rough=0.04)
    phone_body = make_simple_pbr("Phone_Case", ed.hex_to_linear("#16181e"), roughness=0.25, metallic=0.65)
    phone_scr = make_simple_pbr("Phone_Screen", (0.62, 0.84, 1.0, 1), roughness=0.08, coat=1.0, emission=(0.55, 0.80, 1.0, 1), emission_strength=1.4)

    can_root = bpy.data.objects.new("PaintBucket_Root", None)
    bottom_col.objects.link(can_root)
    can_root.location = Vector((0.58, -0.28, pz + 0.145))
    can_root.rotation_euler = Euler((math.radians(88), math.radians(12), math.radians(-38)), "XYZ")
    add_cyl(bottom_col, "PaintCan_Body", 0.14, 0.28, (0, 0, 0), tin_mat, verts=28, parent=can_root)
    add_cyl(bottom_col, "PaintCan_Label", 0.143, 0.16, (0, 0, -0.01), label_mat, verts=28, parent=can_root)
    add_cyl(bottom_col, "PaintCan_PoolIn", 0.125, 0.02, (0, 0, 0.135), wet_paint, verts=24, parent=can_root)
    # Glossy spilled paint puddle (clean Z clearance above cellar floor!)
    puddle = add_cyl(bottom_col, "Paint_Puddle", 0.34, 0.012, (0.34, -0.40, pz + 0.008), wet_paint, verts=32)
    puddle.scale = (1.25, 0.82, 1.0)
    # Paintbrush beside puddle
    add_box(bottom_col, "Brush_Handle", (0.28, 0.035, 0.022), (0.38, -0.56, pz + 0.015), wood_mat, rot_deg=(0, 0, 32), bevel=0.006)
    add_box(bottom_col, "Brush_Tip", (0.10, 0.085, 0.024), (0.52, -0.47, pz + 0.016), wet_paint, rot_deg=(0, 0, 32), bevel=0.006)
    # Dropped smartphone on left of Brian
    ph_root = bpy.data.objects.new("DroppedPhone_Root", None)
    bottom_col.objects.link(ph_root)
    ph_root.location = Vector((-0.62, -0.34, pz + 0.012))
    ph_root.rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")
    add_box(bottom_col, "Phone_Shell", (0.12, 0.24, 0.016), (0, 0, 0), phone_body, bevel=0.006, parent=ph_root)
    add_box(bottom_col, "Phone_Glass", (0.105, 0.22, 0.004), (0, 0, 0.010), phone_scr, parent=ph_root)

    # Dramatic sunlit shaft Spotlight + clean face fill inside Pit_BottomChamber!
    sp_data = bpy.data.lights.new("Pit_SunSpot", type="SPOT")
    sp_data.energy = 850.0
    sp_data.color = (1.0, 0.94, 0.80)
    sp_data.spot_size = math.radians(38.0)
    sp_data.spot_blend = 0.55
    sp_data.shadow_soft_size = 0.35
    sp_obj = bpy.data.objects.new("Pit_SunSpot", sp_data)
    bottom_col.objects.link(sp_obj)
    sp_obj.location = Vector((0.0, -0.45, pz + 5.1))
    sp_obj.rotation_euler = (Vector((0.0, 0.0, pz + 0.45)) - sp_obj.location).to_track_quat("-Z", "Y").to_euler()

    fl_data = bpy.data.lights.new("Pit_FrontFill", type="AREA")
    fl_data.energy = 32.0
    fl_data.color = (0.82, 0.90, 1.0)
    fl_data.size = 1.6
    fl_obj = bpy.data.objects.new("Pit_FrontFill", fl_data)
    bottom_col.objects.link(fl_obj)
    fl_obj.location = Vector((0.25, -2.4, pz + 1.35))
    fl_obj.rotation_euler = (Vector((0.0, 0.0, pz + 0.72)) - fl_obj.location).to_track_quat("-Z", "Y").to_euler()

    # =========================================================================
    # 4. REALISTIC LONDON VICTORIAN TOWNHOUSES (LEFT, RIGHT & FAR AVENUE SKYLINE)
    # =========================================================================
    left_blocks = [
        (14.0, 6.2, 4, brick_red, "#1e3d2f"),
        (7.5, 6.4, 4, plaster_cream, "#24344e"),
        (0.8, 6.6, 4, brick_warm, "#5a2229"),
        (-5.8, 6.2, 3, plaster_sage, "#283640"),
    ]
    for i, (yc, ly, st, wm, sc) in enumerate(left_blocks):
        build_townhouse_block(set_col, -1, yc, ly, st, wm, sc, trim_mat, glass_mat, roof_mat, iron_mat, i)

    right_blocks = [
        (14.0, 6.2, 4, plaster_cream, "#4a2538"),
        (7.5, 6.4, 4, brick_red, "#1e4438"),
        (0.8, 6.6, 4, plaster_sage, "#243448"),
        (-5.8, 6.2, 3, brick_warm, "#3e2e24"),
    ]
    for i, (yc, ly, st, wm, sc) in enumerate(right_blocks):
        build_townhouse_block(set_col, 1, yc, ly, st, wm, sc, trim_mat, glass_mat, roof_mat, iron_mat, i)

    # Far Georgian skyline buildings across the avenue (Y = +30m -> authentic urban depth & bokeh!)
    for idx, (fx, fw, fh, fm) in enumerate([(-13.5, 7.6, 12.5, brick_red), (-5.4, 8.0, 14.5, plaster_cream), (3.0, 8.2, 13.5, brick_warm), (11.6, 7.8, 12.0, plaster_sage)]):
        add_box(set_col, f"Skyline_Bld_{idx}", (fw - 0.15, 6.0, fh), (fx, 31.5, fh * 0.5), fm, bevel=0.04)
        add_box(set_col, f"Skyline_Corn_{idx}", (fw + 0.1, 6.3, 0.35), (fx, 31.5, fh + 0.12), trim_mat)
        add_box(set_col, f"Skyline_Roof_{idx}", (fw - 0.5, 5.4, 1.5), (fx, 31.5, fh + 0.95), roof_mat)
        for fz in (2.4, 5.1, 7.8, 10.5):
            if fz < fh - 1.2:
                for wx in (-2.4, 0.0, 2.4):
                    add_box(set_col, f"Skyline_W_{idx}_{fz:.0f}_{wx:.0f}", (0.95, 0.12, 1.45), (fx + wx, 28.46, fz), glass_mat)
                    add_box(set_col, f"Skyline_S_{idx}_{fz:.0f}_{wx:.0f}", (1.15, 0.20, 0.14), (fx + wx, 28.42, fz - 0.76), trim_mat)

    # =========================================================================
    # 5. ICONIC LONDON PROPS (RED DOUBLE-DECKER BUS, RED PHONE BOX, LAMPS, BENCHES)
    # =========================================================================
    build_london_bus(set_col, loc=(-1.2, 21.4, -0.12), rot_z_deg=-4.0)
    build_phone_booth(set_col, loc=(4.15, 4.9, 0.0), rot_z_deg=-22.0)

    lamp_idx = 0
    for ly in (14.5, 6.8, -1.5, -8.5):
        build_victorian_lamp(set_col, (-4.3, ly, 0.0), lamp_idx); lamp_idx += 1
        build_victorian_lamp(set_col, (4.3, ly, 0.0), lamp_idx); lamp_idx += 1

    # Cast-iron bollards separating promenade from avenue
    for i, bx in enumerate((-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.5)):
        add_cyl(set_col, f"Bollard_{i}", 0.085, 0.92, (bx, 17.55, 0.46), iron_mat, verts=12)

    # Wooden promenade benches
    for idx, (bx, by, ry) in enumerate([(-4.45, 3.2, 90), (4.45, 10.6, -90)]):
        bg = bpy.data.objects.new(f"Bench_{idx}", None)
        set_col.objects.link(bg)
        bg.location = Vector((bx, by, 0.0))
        bg.rotation_euler = Euler((0, 0, math.radians(ry)), "XYZ")
        add_box(set_col, f"Bench_Seat_{idx}", (1.65, 0.48, 0.07), (0, 0, 0.46), wood_mat, bevel=0.015, parent=bg)
        add_box(set_col, f"Bench_Back_{idx}", (1.65, 0.06, 0.42), (0, 0.22, 0.72), wood_mat, rot_deg=(-12, 0, 0), bevel=0.015, parent=bg)
        for sx in (-0.68, 0.68):
            add_box(set_col, f"Bench_Leg_{idx}_{sx}", (0.08, 0.44, 0.46), (sx, 0, 0.23), iron_mat, bevel=0.01, parent=bg)

    # =========================================================================
    # 6. PHOTOREALISTIC 3D POLY HAVEN TREES, SHRUBS, GRASS & CAFE POTTED PLANTS!
    #    (Exact Empire Cinema 2.0 real botanical assets — ZERO fake cartoon trees!)
    # =========================================================================
    fol = ed.ASSETS_DIR / "foliage"
    props = ed.ASSETS_DIR / "props"

    # Stone-bordered urban London tree pits with soil + real photogrammetric trees & lush foliage!
    tree_spots = [
        (-4.15, 9.8, 0.92, 18),
        (4.15, 12.2, 0.88, -42),
        (-8.2, 27.6, 1.15, 75),
        (8.4, 27.8, 1.12, -110),
        (-2.2, 27.8, 0.95, 140),
        (3.8, 27.9, 1.02, -25),
    ]
    for i, (tx, ty, sc, rz) in enumerate(tree_spots[:2]):
        # Low beveled granite tree-pit curb + dark soil bed (clean Z clearance -> zero Z-fighting!)
        add_box(set_col, f"TreePit_Curb_{i}", (1.55, 1.55, 0.14), (tx, ty, 0.07), concrete_mat, bevel=0.02)
        add_box(set_col, f"TreePit_Soil_{i}", (1.32, 1.32, 0.12), (tx, ty, 0.095), soil_mat)

    # Real photogrammetric Poly Haven Jacaranda & leafy trees (casting gorgeous real leaf shadows!)
    scatter_gltf(fol / "jacaranda_tree" / "jacaranda_tree.gltf", set_col, [
        ((-4.15, 9.8, 0.05), 0.72, 24),
        ((4.15, 12.2, 0.05), 0.68, -68),
        ((-7.6, 27.6, 0.0), 0.92, 110),
        ((7.8, 27.8, 0.0), 0.88, -40),
    ])
    scatter_gltf(fol / "tree_small_02" / "tree_small_02.gltf", set_col, [
        ((-2.6, 27.8, 0.0), 1.15, 45),
        ((4.2, 27.9, 0.0), 1.10, -85),
        ((-4.3, 16.2, 0.05), 0.85, 130),
        ((4.3, 16.4, 0.05), 0.82, -15),
    ])
    # Real 3D shrubs & tall grass tufts growing neatly inside the stone tree pits & boulevard planters!
    scatter_gltf(fol / "shrub_01" / "shrub_01.gltf", set_col, [
        ((-4.45, 15.8, 0.02), 0.72, 12),
        ((4.45, 15.9, 0.02), 0.70, 95),
        ((-4.15, 9.3, 0.12), 0.45, 40),
        ((4.15, 11.7, 0.12), 0.42, -55),
    ])
    scatter_gltf(fol / "grass_medium_01" / "grass_medium_01.gltf", set_col, [
        ((-3.85, 9.5, 0.13), 0.65, 20), ((-4.45, 10.1, 0.13), 0.62, 110),
        ((3.85, 11.9, 0.13), 0.65, -30), ((4.42, 12.5, 0.13), 0.60, 80),
        ((-4.6, 16.5, 0.02), 0.75, 45), ((4.6, 16.5, 0.02), 0.75, 135),
    ])
    # Real 3D Poly Haven potted plants flanking London shop doorways!
    scatter_gltf(props / "potted_plant_01" / "potted_plant_01.gltf", set_col, [
        ((-4.55, 5.2, 0.0), 1.15, 18),
        ((-4.55, -0.6, 0.0), 1.05, 84),
        ((4.55, 2.2, 0.0), 1.12, -32),
        ((4.55, -2.2, 0.0), 1.05, 145),
    ])

    # Hide Pit_BottomChamber by default (S1..S6 use Pit_AbyssShaft; animate script toggles for S7!)
    bottom_col.hide_render = True
    bottom_col.hide_viewport = True

    ed.SETS_DIR.mkdir(parents=True, exist_ok=True)
    out_blend = ed.SETS_DIR / "london_promenade.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[saved] {out_blend} ({out_blend.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_london_promenade()
