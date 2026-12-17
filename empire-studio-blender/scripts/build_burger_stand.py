"""Build the reusable BIG BUN BURGERS street set (sets/burger_stand.blend) for the paper_burger short.
Empire Cinema 2.5, built WITHOUT touching the GPU: no render settings, no Cycles device queries.
Run:  blender -b --python build_burger_stand.py   (CPU, ~2 GB RAM)

Layout (metres, Z up, camera side = -Y, characters face -Y):
  y = +3.0 is the face of the shopfront wall (brick below z=4.4, cream plaster above)
  sidewalk  y -3.0 .. +3.0  (Poly Haven herringbone_brick_02, warm tint, top at z = 0)
  curb      y = -3.12,  road y -3.24 .. -9.0 (asphalt_02, top z = -0.12),  far sidewalk y -9.4 .. -14 (z = 0)
  far block y -14.5 .. -19 (cream plaster, window grid)
Poster: black frame at x = 3.3, poster plane 1.25 x 1.83 m (centre z = 1.72). Two image states (full / hole) are swapped
by animate_burger.py; Poster_BurgerCutout is the printed burger that peels off.
"""
import json
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO / "scripts"))
import empire_director as ed
import sculta_props as sp
from build_london_promenade import make_box_uv_mat, make_simple_pbr, add_box, link_only, scatter_gltf

TEX = STUDIO / "projects" / "paper_burger" / "textures"
LAYOUT = json.loads((TEX / "layout.json").read_text(encoding="utf-8"))

WALL_Y = 3.0
POSTER_X = 3.3
POSTER_CZ = 1.72
POSTER_W, POSTER_H = LAYOUT["poster_m"]


def make_image_mat(name, img_path, roughness=0.55, emission=0.0, coat=0.0, alpha=False):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "ImgTex"
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.2
    if emission > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def add_plane_facing_minus_y(col, name, size_xz, loc, mat):
    """Plane whose normal is -Y (faces the street) with upright UVs."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    ob.scale = (size_xz[0], size_xz[1], 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    ob.data.materials.append(mat)
    link_only(ob, col)
    return ob


def build():
    ed.clear_scene()
    # World + sun: pure scene data, no GPU involved
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.0, rot_z_deg=200.0, bg_visible=True)
    ed.add_sun_light("Sun_Burger", (56, 0, -38), energy=5.6, angle_deg=1.2, color=(1.0, 0.95, 0.86))

    col = bpy.data.collections.new("Set_BurgerStand")
    bpy.context.scene.collection.children.link(col)
    prop_col = bpy.data.collections.new("Props_BurgerStand")
    bpy.context.scene.collection.children.link(prop_col)

    # ---------------- materials ----------------
    pave = make_box_uv_mat("Burger_Herringbone", "herringbone_brick_02", scale_m=1.5, roughness_mult=1.0, normal_strength=1.0, tint=(0.96, 0.66, 0.42, 1.0))
    brick = make_box_uv_mat("Burger_RedBrick", "red_brick_03", scale_m=2.2, roughness_mult=1.0, normal_strength=1.2)
    plaster = make_box_uv_mat("Burger_CreamPlaster", "beige_wall_001", scale_m=2.6, roughness_mult=0.95, normal_strength=0.85, tint=(0.97, 0.93, 0.82, 1.0))
    trim = make_box_uv_mat("Burger_Trim", "beige_wall_001", scale_m=2.0, roughness_mult=0.9, normal_strength=0.6, tint=(0.98, 0.97, 0.94, 1.0))
    asphalt = make_box_uv_mat("Burger_Asphalt", "asphalt_02", scale_m=3.6, roughness_mult=0.95, normal_strength=1.1)
    concrete = make_box_uv_mat("Burger_Curb", "concrete_floor_02", scale_m=2.2, roughness_mult=1.0, normal_strength=1.0, tint=(0.92, 0.9, 0.86, 1.0))
    wood = make_box_uv_mat("Burger_CounterWood", "oak_wood_planks", scale_m=1.2, roughness_mult=0.9, normal_strength=1.0, tint=(0.85, 0.62, 0.40, 1.0))
    glass_dark = make_simple_pbr("Burger_WindowDark", ed.hex_to_linear("#101418"), roughness=0.05, metallic=0.2, coat=1.0, coat_rough=0.03)
    frame_black = make_simple_pbr("Burger_FrameBlack", ed.hex_to_linear("#0d0d0f"), roughness=0.38, metallic=0.5)
    stripe = make_simple_pbr("Burger_RoadStripe", ed.hex_to_linear("#ece6d6"), roughness=0.82)
    interior = make_simple_pbr("Burger_Interior", ed.hex_to_linear("#3a1f14"), roughness=0.7)
    warm_glow = make_simple_pbr("Burger_WarmStrip", ed.hex_to_linear("#ffc27a"), roughness=0.4, emission=ed.hex_to_linear("#ffb866"), emission_strength=14.0)
    open_mat = make_image_mat("Burger_OpenNeon", TEX / "open_sign.png", roughness=0.4, emission=7.0)

    # ---------------- ground ----------------
    add_box(col, "Sidewalk", (100.0, 6.0, 0.30), (0.0, 0.0, -0.15), pave, bevel=0.006)
    add_box(col, "Curb", (100.0, 0.24, 0.24), (0.0, -3.12, -0.06), concrete, bevel=0.02)
    add_box(col, "Road", (140.0, 5.76, 0.24), (0.0, -6.12, -0.24), asphalt)
    for i, x in enumerate(range(-46, 48, 4)):
        add_box(col, f"RoadDash_{i}", (1.9, 0.16, 0.014), (x, -6.12, -0.113), stripe)
    add_box(col, "FarCurb", (100.0, 0.24, 0.24), (0.0, -9.12, -0.06), concrete, bevel=0.02)
    add_box(col, "FarSidewalk", (140.0, 4.6, 0.30), (0.0, -11.7, -0.15), pave)

    # ---------------- shopfront wall (pieces around the serving window) ----------------
    WALL_T = 0.40
    wy = WALL_Y + WALL_T * 0.5
    win_x0, win_x1, win_z0, win_z1 = -2.4, 0.0, 1.0, 2.6
    # Left of window: x -8 .. win_x0
    add_box(col, "Wall_Left", (win_x0 + 8.0, WALL_T, 4.4), ((win_x0 - 8.0) * 0.5, wy, 2.2), brick)
    add_box(col, "Wall_Right", (8.0 - win_x1, WALL_T, 4.4), ((8.0 + win_x1) * 0.5, wy, 2.2), brick)
    add_box(col, "Wall_BelowWindow", (win_x1 - win_x0, WALL_T, win_z0), ((win_x0 + win_x1) * 0.5, wy, win_z0 * 0.5), brick)
    add_box(col, "Wall_AboveWindow", (win_x1 - win_x0, WALL_T, 4.4 - win_z1), ((win_x0 + win_x1) * 0.5, wy, (win_z1 + 4.4) * 0.5), brick)
    # Upper storeys (cream plaster) + cornice
    add_box(col, "Upper_Storeys", (16.0, WALL_T, 5.6), (0.0, wy, 4.4 + 2.8), plaster)
    add_box(col, "Cornice", (16.4, 0.55, 0.28), (0.0, WALL_Y - 0.075 + 0.1, 10.14), trim, bevel=0.02)
    add_box(col, "StoreyBand", (16.1, 0.12, 0.22), (0.0, WALL_Y - 0.06, 4.52), trim, bevel=0.015)
    for i, x in enumerate([-6.0, -3.0, 0.0, 3.0, 6.0]):
        for j, z in enumerate([6.4, 8.8]):
            add_box(col, f"UpWin_Frame_{i}_{j}", (1.32, 0.10, 1.72), (x, WALL_Y - 0.05, z), trim, bevel=0.01)
            add_box(col, f"UpWin_Glass_{i}_{j}", (1.14, 0.05, 1.54), (x, WALL_Y - 0.11, z), glass_dark)


    # Flanking plaster buildings so the street keeps going left and right (side shots)
    for side, cx in (("L", -28.0), ("R", 28.0)):
        add_box(col, f"Flank_{side}", (40.0, WALL_T, 10.2), (cx, wy, 5.1), plaster)
        for i in range(13):
            x = cx + (i - 6) * 3.0
            for j, z in enumerate([1.9, 6.4, 8.8]):
                add_box(col, f"FlankWin_{side}_{i}_{j}", (1.1, 0.06, 1.5), (x, WALL_Y - 0.03, z), glass_dark)

    # Interior room behind the serving window (dark, warm light)
    add_box(col, "Interior_Back", (2.4, 0.1, 3.0), ((win_x0 + win_x1) * 0.5, WALL_Y + 2.2, 1.5), interior)
    add_box(col, "Interior_Floor", (2.4, 2.2, 0.1), ((win_x0 + win_x1) * 0.5, WALL_Y + 1.1, 0.95), interior)
    add_box(col, "Interior_Ceiling", (2.4, 2.2, 0.1), ((win_x0 + win_x1) * 0.5, WALL_Y + 1.1, 2.6), interior)
    add_box(col, "Interior_SideL", (0.1, 2.2, 1.7), (win_x0 + 0.05, WALL_Y + 1.1, 1.8), interior)
    add_box(col, "Interior_SideR", (0.1, 2.2, 1.7), (win_x1 - 0.05, WALL_Y + 1.1, 1.8), interior)
    add_box(col, "Interior_Strip", (1.6, 0.06, 0.05), ((win_x0 + win_x1) * 0.5, WALL_Y + 0.6, 2.52), warm_glow)
    ed.add_area_light("Light_Interior", ((win_x0 + win_x1) * 0.5, WALL_Y + 0.9, 2.4), ((win_x0 + win_x1) * 0.5, WALL_Y - 1.0, 1.1), energy=260, size=1.4, color=(1.0, 0.72, 0.42))

    # Window frame (black) + counter shelf (oak)
    fx, fz = (win_x0 + win_x1) * 0.5, (win_z0 + win_z1) * 0.5
    add_box(col, "WinFrame_T", (win_x1 - win_x0 + 0.2, 0.12, 0.10), (fx, WALL_Y - 0.06, win_z1 + 0.05), frame_black)
    add_box(col, "WinFrame_L", (0.10, 0.12, win_z1 - win_z0 + 0.2), (win_x0 - 0.05, WALL_Y - 0.06, fz), frame_black)
    add_box(col, "WinFrame_R", (0.10, 0.12, win_z1 - win_z0 + 0.2), (win_x1 + 0.05, WALL_Y - 0.06, fz), frame_black)
    add_box(col, "Counter_Shelf", (win_x1 - win_x0 + 0.5, 0.56, 0.06), (fx, WALL_Y - 0.28, win_z0 + 0.03 + 0.0), wood, bevel=0.01)
    add_box(col, "Counter_BracketL", (0.06, 0.45, 0.06), (win_x0 + 0.1, WALL_Y - 0.25, win_z0 - 0.08), frame_black)
    add_box(col, "Counter_BracketR", (0.06, 0.45, 0.06), (win_x1 - 0.1, WALL_Y - 0.25, win_z0 - 0.08), frame_black)

    # Door (left) with neon OPEN
    door_x = -5.4
    add_box(col, "Door_Frame", (1.22, 0.10, 2.42), (door_x, WALL_Y - 0.05, 1.21), frame_black)
    add_box(col, "Door_Glass", (1.0, 0.05, 2.2), (door_x, WALL_Y - 0.11, 1.12), glass_dark)
    add_plane_facing_minus_y(col, "Neon_Open", (0.46, 0.23), (door_x, WALL_Y - 0.15, 1.62), open_mat)
    ed.add_area_light("Light_Neon", (door_x, WALL_Y - 0.5, 1.6), (door_x, WALL_Y - 2.0, 1.2), energy=35, size=0.5, color=(1.0, 0.35, 0.5))

    # ---------------- poster (two image states) + peel-off cutout ----------------
    bw = 0.05  # frame border width
    add_box(col, "Poster_FrameT", (POSTER_W + 2 * bw, 0.05, bw), (POSTER_X, WALL_Y - 0.025, POSTER_CZ + POSTER_H * 0.5 + bw * 0.5), frame_black, bevel=0.004)
    add_box(col, "Poster_FrameB", (POSTER_W + 2 * bw, 0.05, bw), (POSTER_X, WALL_Y - 0.025, POSTER_CZ - POSTER_H * 0.5 - bw * 0.5), frame_black, bevel=0.004)
    add_box(col, "Poster_FrameL", (bw, 0.05, POSTER_H), (POSTER_X - POSTER_W * 0.5 - bw * 0.5, WALL_Y - 0.025, POSTER_CZ), frame_black, bevel=0.004)
    add_box(col, "Poster_FrameR", (bw, 0.05, POSTER_H), (POSTER_X + POSTER_W * 0.5 + bw * 0.5, WALL_Y - 0.025, POSTER_CZ), frame_black, bevel=0.004)
    poster_mat = make_image_mat("Poster_Mat", TEX / "poster_full.png", roughness=0.42, coat=0.25)
    add_plane_facing_minus_y(col, "Poster_Board", (POSTER_W, POSTER_H), (POSTER_X, WALL_Y - 0.016, POSTER_CZ), poster_mat)
    cut_w, cut_h = LAYOUT["burger_size_m"]
    cx_m, cz_m = LAYOUT["burger_center_m"]
    cut_mat = make_image_mat("Poster_CutoutMat", TEX / "burger_cutout.png", roughness=0.35, coat=0.3, alpha=True)
    try:
        cut_mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    cut = add_plane_facing_minus_y(col, "Poster_BurgerCutout", (cut_w, cut_h), (POSTER_X + cx_m, WALL_Y - 0.032, POSTER_CZ + cz_m), cut_mat)
    cut["rest_loc"] = list(cut.location)
    # backing wall piece so the poster never floats: thin dark board behind it
    add_box(col, "Poster_Backing", (POSTER_W + 0.02, 0.01, POSTER_H + 0.02), (POSTER_X, WALL_Y - 0.004, POSTER_CZ), frame_black)

    # ---------------- Sculta dressing ----------------
    sign = sp.load_prop("prop_burger_sign", prop_col, location=(-1.2, WALL_Y - 0.12, 3.62), scale=1.3, instance_name="Shop_Sign")
    awn = sp.load_prop("prop_burger_awning", prop_col, location=(-1.2, WALL_Y - 0.02, 2.16), scale=1.2, instance_name="Shop_Awning")
    menu = sp.load_prop("prop_menu_board", prop_col, location=(-3.5, WALL_Y - 0.045, 0.80), scale=1.0, instance_name="Menu_Board")
    cat = sp.load_prop("pet_adoptme_ginger_cat", prop_col, location=(-1.6, WALL_Y - 0.30, win_z0 + 0.06), scale=0.55, instance_name="Easter_GingerCat")
    duck = sp.load_prop("prop_rubber_duck", prop_col, location=(-0.55, WALL_Y - 0.28, win_z0 + 0.06), scale=0.9, instance_name="Easter_RubberDuck")
    cone_ice = sp.load_prop("prop_icecream_dirty", prop_col, location=(1.35, 0.55, 0.05), rot_z_deg=35.0, scale=1.0, instance_name="Easter_DirtyIceCream")
    cone_ice.rotation_euler = Euler((math.radians(86.0), 0.0, math.radians(35.0)), "XYZ")
    pump = sp.load_prop("prop_air_pump", prop_col, location=(6.3, -2.55, 0.0), rot_z_deg=18.0, scale=1.7, instance_name="Easter_AirPumpMAX")
    wet = sp.load_prop("prop_wet_floor_cone", prop_col, location=(2.45, 2.55, 0.0), rot_z_deg=-12.0, scale=1.0, instance_name="Easter_WetPaintCone")

    # ---------------- far block across the street + trees for depth ----------------
    add_box(col, "FarBlock", (140.0, 5.0, 12.0), (0.0, -16.7, 6.0), plaster)
    for i, x in enumerate(range(-48, 50, 3)):
        for j, z in enumerate([2.4, 5.4, 8.4]):
            add_box(col, f"FarWin_{i}_{j}", (1.1, 0.06, 1.5), (x, -14.17, z), glass_dark)
    fol = ed.ASSETS_DIR / "foliage"
    scatter_gltf(fol / "tree_small_02" / "tree_small_02.gltf", col, [((-9.0, -10.4, 0.0), 1.15, 20), ((-1.5, -10.2, 0.0), 1.05, 75), ((7.5, -10.5, 0.0), 1.2, 140), ((14.0, -10.3, 0.0), 1.1, 200)])
    scatter_gltf(fol / "shrub_01" / "shrub_01.gltf", col, [((-12.0, -9.9, 0.0), 1.0, 10), ((4.0, -9.9, 0.0), 0.95, 50), ((11.0, -9.9, 0.0), 1.0, 120)])

    ed.SETS_DIR.mkdir(parents=True, exist_ok=True)
    out_blend = ed.SETS_DIR / "burger_stand.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[saved] {out_blend} ({out_blend.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build()
