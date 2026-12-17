"""Empire Cinema 2.0 — Reusable Photorealistic School Gymnasium Set (Blender 5.2 Cycles/EEVEE).
Saves permanently to empire-studio-blender/sets/school_gym.blend so EVERY episode of PLAYER 2
(and future school stories) shares a movie-grade, zero-Z-fighting gymnasium:
- Polished oak parquet court (Poly Haven 2K PBR + sports clearcoat varnish reflections)
- Clean painted court lines elevated +4 mm (ZERO Z-fighting!)
- Real brick walls (Poly Haven red_brick_03 & beige_wall_001) + navy padded baseline safety mats
- Multi-tier wooden bleachers with aluminum rails & cheering stylized crowd silhouettes on both sides
- Hanging tempered-glass basketball hoops, steel roof trusses, industrial stadium spotlights
- Championship banners ("EMPIRE HIGH", "DODGEBALL FINALS", "STATE CHAMPS") + glowing wall scoreboard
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

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def _get_font(size: int, bold: bool = True):
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\impact.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def generate_gym_2d_textures():
    """Return existing banner & LED scoreboard PNGs in sets/textures/ (generating via PIL if available)."""
    tex_dir = ed.SETS_DIR / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)
    names = ["gym_banner_finals.png", "gym_banner_champs.png", "gym_banner_spirit.png", "gym_scoreboard.png"]
    existing = {n: tex_dir / n for n in names if (tex_dir / n).exists()}
    if len(existing) == len(names):
        return existing
    if not HAS_PIL:
        return existing

    paths = {}
    banners = [
        ("gym_banner_finals.png", "#182442", "#fcaa00", "DODGEBALL", "FINALS", "EMPIRE HIGH"),
        ("gym_banner_champs.png", "#4d1273", "#fcaa00", "STATE", "CHAMPS", "2024 · 2025"),
        ("gym_banner_spirit.png", "#8f1822", "#ffffff", "GO", "TITANS!", "HOME COURT"),
    ]
    for fname, bg_hex, acc_hex, line1, line2, sub in banners:
        p = tex_dir / fname
        img = Image.new("RGBA", (512, 768), bg_hex)
        dr = ImageDraw.Draw(img)
        # Double gold/white border
        dr.rectangle([18, 18, 494, 750], outline=acc_hex, width=10)
        dr.rectangle([34, 34, 478, 734], outline="#ffffff", width=3)
        # Chevron accent at bottom
        dr.polygon([(50, 620), (256, 700), (462, 620), (462, 648), (256, 728), (50, 648)], fill=acc_hex)
        f_big = _get_font(68, True)
        f_mid = _get_font(58, True)
        f_sub = _get_font(34, True)
        dr.text((256, 210), line1, fill="#ffffff", font=f_big, anchor="mm")
        dr.text((256, 310), line2, fill=acc_hex, font=f_mid, anchor="mm")
        dr.line([(90, 390), (422, 390)], fill=acc_hex, width=5)
        dr.text((256, 470), sub, fill="#e8eef8", font=f_sub, anchor="mm")
        img.save(p)
        paths[fname] = p

    # Glowing LED Wall Scoreboard
    sb_p = tex_dir / "gym_scoreboard.png"
    sb = Image.new("RGBA", (1024, 384), "#0d1017")
    dr = ImageDraw.Draw(sb)
    dr.rectangle([10, 10, 1014, 374], outline="#3c4659", width=8)
    f_lbl = _get_font(42, True)
    f_num = _get_font(120, True)
    f_clk = _get_font(128, True)
    # Center clock box
    dr.rectangle([340, 48, 684, 215], fill="#05070a", outline="#2a3242", width=4)
    dr.text((512, 134), "00:09", fill="#ff3b30", font=f_clk, anchor="mm")
    dr.text((512, 275), "FINAL ROUND", fill="#fcaa00", font=_get_font(44, True), anchor="mm")
    # Home / Guest
    dr.text((170, 72), "BRIAN", fill="#c89eff", font=f_lbl, anchor="mm")
    dr.rectangle([60, 115, 280, 275], fill="#05070a", outline="#2a3242", width=4)
    dr.text((170, 198), "01", fill="#38d4ff", font=f_num, anchor="mm")

    dr.text((854, 72), "KYLE", fill="#ff7373", font=f_lbl, anchor="mm")
    dr.rectangle([744, 115, 964, 275], fill="#05070a", outline="#2a3242", width=4)
    dr.text((854, 198), "38", fill="#ff3b30", font=f_num, anchor="mm")
    sb.save(sb_p)
    paths["gym_scoreboard.png"] = sb_p
    return paths


def make_solid_pbr(name, hex_color, roughness=0.5, metallic=0.0, coat=0.0, emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emission_hex and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear(emission_hex)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_image_panel_mat(name, img_path: Path, roughness=0.55, emission_strength=0.0):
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
    if emission_strength > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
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


def add_cyl(col, name, loc, radius, depth, mat, rot_deg=(0, 0, 0), verts=24):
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


def build_school_gym(save_blend: bool = True):
    ed.clear_scene()
    tex_paths = generate_gym_2d_textures()

    col = bpy.data.collections.new("SchoolGym")
    bpy.context.scene.collection.children.link(col)

    # --- Materials (Real Poly Haven 2K PBR + Movie Sports Varnish) ---
    mat_court = ed.make_polyhaven_pbr_mat(
        "Gym_Parquet", "oak_wood_planks", uv_scale=(9.0, 12.0), roughness_mult=0.42, normal_strength=0.35,
        tint=(1.0, 0.88, 0.72, 1.0)
    )
    bsdf_c = next(n for n in mat_court.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Coat Weight" in bsdf_c.inputs:
        bsdf_c.inputs["Coat Weight"].default_value = 0.88
        bsdf_c.inputs["Coat Roughness"].default_value = 0.09

    mat_border = ed.make_polyhaven_pbr_mat(
        "Gym_BorderWood", "oak_wood_planks", uv_scale=(12.0, 14.0), roughness_mult=0.58, normal_strength=0.45,
        tint=(0.45, 0.50, 0.62, 1.0)
    )
    mat_brick = ed.make_polyhaven_pbr_mat(
        "Gym_RedBrick", "red_brick_03", uv_scale=(8.0, 3.2), roughness_mult=0.92, normal_strength=0.85,
        tint=(0.82, 0.76, 0.72, 1.0)
    )
    mat_upper_wall = ed.make_polyhaven_pbr_mat(
        "Gym_UpperWall", "beige_wall_001", uv_scale=(8.0, 3.0), roughness_mult=0.88, normal_strength=0.55,
        tint=(0.74, 0.76, 0.80, 1.0)
    )
    mat_bleacher_wood = ed.make_polyhaven_pbr_mat(
        "Gym_BleacherWood", "oak_wood_planks", uv_scale=(5.0, 1.5), roughness_mult=0.55, normal_strength=0.45,
        tint=(0.86, 0.72, 0.54, 1.0)
    )
    mat_pad_navy = make_solid_pbr("Gym_PadNavy", "#1b2b4a", roughness=0.62, coat=0.12)
    mat_steel = make_solid_pbr("Gym_Steel", "#2a303b", roughness=0.38, metallic=0.82)
    mat_aluminum = make_solid_pbr("Gym_Aluminum", "#aeb8c7", roughness=0.28, metallic=0.88)
    mat_ceiling = make_solid_pbr("Gym_Ceiling", "#181c24", roughness=0.85)
    mat_line_white = make_solid_pbr("Gym_LineWhite", "#f4f6fa", roughness=0.25, coat=0.6)
    mat_line_blue = make_solid_pbr("Gym_LineBlue", "#1e9bff", roughness=0.18, emission_hex="#24b6ff", emission_strength=1.8)
    mat_line_red = make_solid_pbr("Gym_LineRed", "#ff2a3c", roughness=0.18, emission_hex="#ff3045", emission_strength=1.8)
    mat_rim_orange = make_solid_pbr("Gym_RimOrange", "#e85418", roughness=0.30, metallic=0.45)
    mat_lamp_glow = make_solid_pbr("Gym_LampGlow", "#fff7e8", roughness=0.1, emission_hex="#fff5e0", emission_strength=16.0)
    mat_net = make_solid_pbr("Gym_NetWhite", "#f0f2f5", roughness=0.75)

    # Clear tempered glass backboard
    mat_glass = bpy.data.materials.new("Gym_BackboardGlass")
    mat_glass.use_nodes = True
    nt = mat_glass.node_tree
    bsdf_g = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_g.inputs["Base Color"].default_value = (0.90, 0.96, 1.0, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.04
    bsdf_g.inputs["Alpha"].default_value = 0.28
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.90

    # --- 1. Floor (Outer Border + Inner Maple Court at +0.002m — ZERO Z-fighting!) ---
    # Dimensions: X in [-13.5, 13.5] (27m wide), Y in [-15.0, 15.0] (30m long), Z in [0, 8.6]
    add_box(col, "Gym_FloorOuter", (0, 0, -0.10), (27.2, 30.2, 0.20), mat_border)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0.002))
    court = bpy.context.active_object
    court.name = "Gym_CourtParquet"
    court.scale = (14.4, 23.6, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    court.data.materials.append(mat_court)
    for c in list(court.users_collection):
        c.objects.unlink(court)
    col.objects.link(court)

    # Court Painted & Subtle Neon Duel Lines (strictly at z = 0.006m, thin 2mm slabs)
    lz = 0.006
    # Outer boundary lines
    add_box(col, "Line_SideL", (-7.0, 0, lz), (0.09, 22.8, 0.003), mat_line_white)
    add_box(col, "Line_SideR", (7.0, 0, lz), (0.09, 22.8, 0.003), mat_line_white)
    add_box(col, "Line_EndN", (0, 11.4, lz), (14.09, 0.09, 0.003), mat_line_white)
    add_box(col, "Line_EndS", (0, -11.4, lz), (14.09, 0.09, 0.003), mat_line_white)
    # Center duel line splitting Brian (-X) and Kyle (+X) — glowing subtle blue/red duel energy!
    add_box(col, "Line_CenterGlow_L", (-0.06, 0, lz + 0.002), (0.07, 22.6, 0.003), mat_line_blue)
    add_box(col, "Line_CenterGlow_R", (0.06, 0, lz + 0.002), (0.07, 22.6, 0.003), mat_line_red)
    # Center circle ring (24 clean segments, zero overlap with center line by raising +0.001)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.1, minor_radius=0.045, major_segments=48, minor_segments=8,
        location=(0, 0, lz + 0.003)
    )
    ring = bpy.context.active_object
    ring.name = "Line_CenterCircle"
    ring.scale = (1.0, 1.0, 0.08)
    bpy.ops.object.transform_apply(scale=True)
    ring.data.materials.append(mat_line_white)
    for c in list(ring.users_collection):
        c.objects.unlink(ring)
    col.objects.link(ring)

    # --- 2. Architecture: Walls, Lower Brick, Upper Acoustic Wall, Padded Mats, Ceiling & Steel Trusses ---
    # Back (+Y = 14.8), Front (-Y = -14.8), Left (-X = -13.4), Right (+X = 13.4)
    # Lower brick (z = 0..3.6), Upper wall (z = 3.6..8.6)
    add_box(col, "Wall_Back_Low", (0, 14.8, 1.8), (27.2, 0.4, 3.6), mat_brick)
    add_box(col, "Wall_Back_High", (0, 14.85, 6.1), (27.2, 0.35, 5.0), mat_upper_wall)
    add_box(col, "Wall_Front_Low", (0, -14.8, 1.8), (27.2, 0.4, 3.6), mat_brick)
    add_box(col, "Wall_Front_High", (0, -14.85, 6.1), (27.2, 0.35, 5.0), mat_upper_wall)
    add_box(col, "Wall_Left_Low", (-13.4, 0, 1.8), (0.4, 30.0, 3.6), mat_brick)
    add_box(col, "Wall_Left_High", (-13.45, 0, 6.1), (0.35, 30.0, 5.0), mat_upper_wall)
    add_box(col, "Wall_Right_Low", (13.4, 0, 1.8), (0.4, 30.0, 3.6), mat_brick)
    add_box(col, "Wall_Right_High", (13.45, 0, 6.1), (0.35, 30.0, 5.0), mat_upper_wall)
    # Dark industrial ceiling
    add_box(col, "Gym_Ceiling", (0, 0, 8.7), (27.4, 30.4, 0.25), mat_ceiling)

    # Navy padded safety wall mats along both baselines (with clean 6cm gap between panels!)
    for y_sign, y_pos in ((1, 14.52), (-1, -14.52)):
        for i in range(-6, 7):
            add_box(col, f"WallPad_{y_sign}_{i}", (i * 1.48, y_pos, 1.25), (1.38, 0.14, 2.35), mat_pad_navy, bevel=0.025)

    # Structural pilasters along side walls (architectural depth!)
    for x_s in (-13.15, 13.15):
        for y_p in (-10.0, -5.0, 0.0, 5.0, 10.0):
            add_box(col, f"Pilaster_{x_s:.0f}_{y_p:.0f}", (x_s, y_p, 4.3), (0.32, 0.45, 8.6), mat_steel)

    # Steel Roof Trusses & Industrial Stadium Lights
    for y_p in (-10.0, -5.0, 0.0, 5.0, 10.0):
        add_box(col, f"Truss_Top_{y_p:.0f}", (0, y_p, 8.2), (26.4, 0.24, 0.22), mat_steel)
        add_box(col, f"Truss_Bot_{y_p:.0f}", (0, y_p, 7.55), (26.4, 0.20, 0.16), mat_steel)
        for x_d in (-10, -6, -2, 2, 6, 10):
            add_box(col, f"Truss_V_{y_p:.0f}_{x_d}", (x_d, y_p, 7.88), (0.10, 0.12, 0.60), mat_steel)
        # Hanging stadium light fixtures along trusses
        for x_l in (-5.5, 0.0, 5.5):
            add_cyl(col, f"LampHood_{y_p:.0f}_{x_l:.0f}", (x_l, y_p, 7.30), 0.36, 0.22, mat_steel)
            add_cyl(col, f"LampBulb_{y_p:.0f}_{x_l:.0f}", (x_l, y_p, 7.18), 0.30, 0.04, mat_lamp_glow)

    # --- 3. Multi-Tier Wooden Bleachers on Left (-X) & Right (+X) + REAL Canonical Secondary Student Crowd! ---
    rng = random.Random(42)
    extra_defs = [
        ("student_chloe", "amazed",    (-24, -18, 0), (-24, 18, 0)),
        ("student_liam",  "surprised", (18, -10, 0),  (18, 10, 0)),
        ("student_zoe",   "bigHappy",  (-55, -20, 0), (-55, 20, 0)),
        ("student_noah",  "worried",   (22, -12, 0),  (22, 12, 0)),
        ("student_sofia", "amazed",    (-42, -18, 0), (20, 12, 0)),
        ("student_ethan", "cocky",     (-68, -22, 0), (-68, 22, 0)),
        ("student_lily",  "surprised", (16, -10, 0),  (16, 10, 0)),
        ("student_tyler", "confident", (24, -14, 0),  (24, 14, 0)),
        ("student_mia",   "bigHappy",  (-48, -16, 0), (-48, 16, 0)),
        ("student_sam",   "amazed",    (14, -12, 0),  (-50, 18, 0)),
    ]
    # Build 10 seated canonical student template collections (ZERO purple; instanced cheaply across bleachers!)
    tpl_root = bpy.data.collections.new("GymCrowdTemplates")
    # Note: do NOT link tpl_root directly to scene collection so originals stay hidden & only instances render!
    crowd_tpls = []
    for cid, expr, sh_l, sh_r in extra_defs:
        tcol = bpy.data.collections.new(f"Tpl_{cid}")
        tpl_root.children.link(tcol)
        ch = cc.load_canonical_character(cid, expression=expr, location=(0, 0, 0), rot_z_deg=0.0, col_name=tcol.name)
        # Move out of main scene collection into hidden template collection only
        if tcol.name in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.unlink(tcol)
        cc.pose_joint(ch, "hip_L", (-80, 0, 4))
        cc.pose_joint(ch, "hip_R", (-80, 0, -4))
        cc.pose_joint(ch, "knee_L", (80, 0, 0))
        cc.pose_joint(ch, "knee_R", (80, 0, 0))
        cc.pose_joint(ch, "shoulder_L", sh_l)
        cc.pose_joint(ch, "shoulder_R", sh_r)
        cc.pose_joint(ch, "fore_L", (-24, 0, 0))
        cc.pose_joint(ch, "fore_R", (-24, 0, 0))
        crowd_tpls.append(tcol)

    for side in (-1, 1):
        # 5 tiers rising from x=8.4 to x=11.92
        for tier in range(5):
            tx = side * (8.4 + tier * 0.88)
            tz = 0.42 + tier * 0.52
            add_box(col, f"Bleacher_Plank_{side}_{tier}", (tx, 0, tz), (0.62, 22.0, 0.08), mat_bleacher_wood, bevel=0.01)
            add_box(col, f"Bleacher_Step_{side}_{tier}", (tx - side * 0.36, 0, tz - 0.24), (0.34, 22.0, 0.06), mat_aluminum)
            add_box(col, f"Bleacher_Riser_{side}_{tier}", (tx - side * 0.28, 0, tz - 0.14), (0.05, 22.0, 0.38), mat_steel)

            # Seat real canonical secondary students along visible bleachers (leaving room for Josh at -8.1, 2.2!)
            for row_y in [y for y in range(-6, 9, 2)]:
                if side == -1 and tier == 0 and abs(row_y - 2) <= 1:
                    continue
                if rng.random() < 0.28:
                    continue
                sy = row_y * 1.15 + rng.uniform(-0.22, 0.22)
                sx = tx - side * 0.10
                yaw = 90.0 if side == -1 else -90.0
                yaw += rng.uniform(-14.0, 14.0)
                tcol = rng.choice(crowd_tpls)
                inst = bpy.data.objects.new(f"GymStudent_{side}_{tier}_{row_y}", None)
                inst.instance_type = "COLLECTION"
                inst.instance_collection = tcol
                # Lower slightly so seated hips rest cleanly on plank top (tz + 0.04)
                inst.location = Vector((sx, sy, tz - 0.18))
                inst.rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), "XYZ")
                col.objects.link(inst)

        # Front bleacher guardrail
        add_box(col, f"Bleacher_RailTop_{side}", (side * 7.82, 0, 0.96), (0.06, 22.0, 0.06), mat_aluminum)
        for py in (-10.5, -5.2, -1.0, 1.0, 5.2, 10.5):
            add_cyl(col, f"Bleacher_Post_{side}_{py:.1f}", (side * 7.82, py, 0.48), 0.03, 0.96, mat_aluminum)

    # Reusable Sculta Gym Props (PE Dodgeball Cart parked by sideline, Wall Clock & Glowing EXIT Signs!)
    sp.load_prop("prop_pe_dodgeball_cart", col, location=(-6.2, 7.6, 0.005), rot_z_deg=24.0, scale=1.05, instance_name="Gym_PE_Cart")
    sp.load_prop("prop_school_clock", col, location=(-3.6, 14.55, 5.2), rot_z_deg=0.0, scale=1.55, instance_name="Gym_WallClock")
    sp.load_prop("prop_exit_sign", col, location=(6.8, 14.50, 3.05), rot_z_deg=0.0, scale=1.15, instance_name="Gym_ExitSign_R")
    sp.load_prop("prop_exit_sign", col, location=(-6.8, 14.50, 3.05), rot_z_deg=0.0, scale=1.15, instance_name="Gym_ExitSign_L")

    # --- 4. Basketball Hoops on Both Ends (+Y and -Y) ---
    for y_sign in (1, -1):
        hy = y_sign * 11.15
        # Steel ceiling drop frame
        add_box(col, f"Hoop_Mast_{y_sign}", (0, hy + y_sign * 0.45, 5.8), (0.20, 0.20, 4.6), mat_steel)
        add_box(col, f"Hoop_Arm_{y_sign}", (0, hy + y_sign * 0.22, 3.65), (0.16, 0.55, 0.16), mat_steel)
        # Tempered glass backboard + aluminum frame
        add_box(col, f"Hoop_Glass_{y_sign}", (0, hy, 3.65), (1.84, 0.04, 1.12), mat_glass)
        add_box(col, f"Hoop_FrameT_{y_sign}", (0, hy, 4.21), (1.90, 0.07, 0.06), mat_aluminum)
        add_box(col, f"Hoop_FrameB_{y_sign}", (0, hy, 3.09), (1.90, 0.07, 0.06), mat_aluminum)
        add_box(col, f"Hoop_FrameL_{y_sign}", (-0.92, hy, 3.65), (0.06, 0.07, 1.16), mat_aluminum)
        add_box(col, f"Hoop_FrameR_{y_sign}", (0.92, hy, 3.65), (0.06, 0.07, 1.16), mat_aluminum)
        # Orange rim torus
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.24, minor_radius=0.018, major_segments=28, minor_segments=10,
            location=(0, hy - y_sign * 0.32, 3.16)
        )
        rim = bpy.context.active_object
        rim.name = f"Hoop_Rim_{y_sign}"
        rim.data.materials.append(mat_rim_orange)
        for c in list(rim.users_collection):
            c.objects.unlink(rim)
        col.objects.link(rim)
        # Conical open-ended net mesh
        bpy.ops.mesh.primitive_cone_add(
            vertices=16, radius1=0.14, radius2=0.23, depth=0.42, end_fill_type="NOTHING",
            location=(0, hy - y_sign * 0.32, 2.94)
        )
        net = bpy.context.active_object
        net.name = f"Hoop_Net_{y_sign}"
        wf = net.modifiers.new("WireNet", "WIREFRAME")
        wf.thickness = 0.012
        net.data.materials.append(mat_net)
        for c in list(net.users_collection):
            c.objects.unlink(net)
        col.objects.link(net)

    # --- 5. Championship Banners & Glowing LED Wall Scoreboard (+Y Back Wall) ---
    if tex_paths:
        sb_mat = make_image_panel_mat("Gym_ScoreboardMat", tex_paths["gym_scoreboard.png"], roughness=0.22, emission_strength=2.2)
        add_box(col, "Gym_ScoreboardHousing", (0, 14.55, 5.95), (4.6, 0.22, 1.78), mat_steel)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 14.42, 5.95))
        sb_face = bpy.context.active_object
        sb_face.name = "Gym_ScoreboardScreen"
        sb_face.scale = (4.42, 1.62, 1.0)
        sb_face.rotation_euler = Euler((math.radians(90), 0, 0), "XYZ")
        bpy.ops.object.transform_apply(scale=True)
        sb_face.data.materials.append(sb_mat)
        for c in list(sb_face.users_collection):
            c.objects.unlink(sb_face)
        col.objects.link(sb_face)

        banner_specs = [
            (-5.4, "gym_banner_champs.png"),
            (5.4, "gym_banner_finals.png"),
            (-9.2, "gym_banner_spirit.png"),
            (9.2, "gym_banner_champs.png"),
        ]
        for bx, bkey in banner_specs:
            bmat = make_image_panel_mat(f"Mat_{bkey}_{bx:.0f}", tex_paths[bkey], roughness=0.72)
            bpy.ops.mesh.primitive_plane_add(size=1.0, location=(bx, 14.48, 5.75))
            bp = bpy.context.active_object
            bp.name = f"Gym_Banner_{bx:.0f}"
            bp.scale = (1.65, 2.45, 1.0)
            bp.rotation_euler = Euler((math.radians(90), 0, 0), "XYZ")
            bpy.ops.object.transform_apply(scale=True)
            bp.data.materials.append(bmat)
            for c in list(bp.users_collection):
                c.objects.unlink(bp)
            col.objects.link(bp)

    if save_blend:
        ed.SETS_DIR.mkdir(parents=True, exist_ok=True)
        bpy.ops.file.pack_all()
        out_p = ed.SETS_DIR / "school_gym.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(out_p))
        print(f"[saved] {out_p} ({len(col.objects)} objects)")


if __name__ == "__main__":
    build_school_gym(save_blend=True)
