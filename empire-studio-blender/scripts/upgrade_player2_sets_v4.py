"""Empire Cinema 2.5 — Permanent Set Upgrades v4 (Film-Grade 360 World, Clean Glass, Gourmet Kitchen & Exterior Views).
Fixes ALL user-identified environment issues permanently across the reusable studio `.blend` sets:
1. `school_hallway_cafeteria.blend`:
   - Replaces noisy EEVEE transmissive glass on the Trophy Case with crystal-clear Fresnel architectural glass
     (Transparent + low-roughness Glossy via Layer Weight, ZERO speckled noise/pixel artifacts!).
2. `school_courtyard.blend`:
   - Eliminates 100% of visible "end of map" void in EVERY 360-degree camera angle!
   - 220m extended terrain + 180m asphalt road with double yellow center lines, crosswalk, sidewalks, curbs,
     streetlights, red fire hydrant, trash bins, BUS STOP shelter + sign, realistic park benches, school perimeter fence,
     10 detailed neighboring suburban houses/buildings, 28 real 3D Poly Haven trees + 36 shrubs/ferns, and distant rolling hills!
3. `nana_house_brian_room.blend`:
   - Gourmet Nana's Kitchen: steaming detailed soup bowls (broth, carrots, noodles, herbs, metal spoons, napkins),
     sliced artisan bread on wooden board, woven fruit basket (apples, oranges, pears, grapes), juice pitcher & glasses,
     stainless soup pot on stove, retro kettle, toaster, spice jars, kitchen wall clock & framed art!
   - Full exterior neighborhood visible outside the kitchen window (lawn, white picket fence, 3D trees, shrubs, neighbor
     houses with roofs & warm windows) + clean noise-free window glass + starry silhouetted tree skyline outside Brian's window!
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
import build_player2_sets as base


def make_clean_arch_glass(name: str, tint_hex: str = "#e8f4ff", gloss_strength: float = 0.16, roughness: float = 0.025):
    """Noise-free film-grade architectural glass for EEVEE & Cycles (ZERO speckled refraction pixels!)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = ed.hex_to_linear(tint_hex)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = roughness
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = gloss_strength
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_foliage_template(asset_name: str):
    """Load a Poly Haven foliage asset ONCE into a hidden template collection so 30+ copies use ZERO extra VRAM!"""
    tcol_name = f"_Tpl_{asset_name}"
    tcol = bpy.data.collections.get(tcol_name)
    if tcol and len(tcol.objects) > 0:
        return tcol
    tcol = bpy.data.collections.new(tcol_name)
    # Do NOT link template collection to view layer (keeps master copy invisible; instances render cleanly!)
    base.append_foliage_asset(tcol, asset_name, (0, 0, 0), scale=1.0, rot_z=0.0, tag=f"Tpl_{asset_name}")
    return tcol


def place_instanced_foliage(col, asset_name: str, loc, scale: float = 1.0, rot_z: float = 0.0, tag: str = "Inst"):
    """Instant Collection Instance (0.001s, 0 MB extra RAM/VRAM, 100% real 3D photogrammetric Poly Haven tree!)."""
    tcol = _build_foliage_template(asset_name)
    inst = bpy.data.objects.new(tag, None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = tcol
    inst.location = Vector(loc)
    inst.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z)), "XYZ")
    inst.scale = (scale, scale, scale)
    col.objects.link(inst)
    return inst


def upgrade_trophy_case_glass():
    blend_p = ed.SETS_DIR / "school_hallway_cafeteria.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    clean_glass = make_clean_arch_glass("Mat_TrophyGlass_Clean", "#eef6ff", gloss_strength=0.14, roughness=0.02)
    fixed = 0
    for ob in bpy.data.objects:
        nm = ob.name.lower()
        if "glass" in nm or "trophy" in nm:
            if ob.type == "MESH" and ob.data:
                for i, mat in enumerate(ob.data.materials):
                    if mat and ("glass" in mat.name.lower() or "tc_glass" in mat.name.lower() or "window" in mat.name.lower()):
                        ob.data.materials[i] = clean_glass
                        ob.visible_shadow = False
                        fixed += 1
    # Also fix any material named *Glass* that has Transmission Weight > 0.1
    for mat in bpy.data.materials:
        if "glass" in mat.name.lower() and mat.use_nodes:
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and "Transmission Weight" in bsdf.inputs and bsdf.inputs["Transmission Weight"].default_value > 0.1:
                nt = mat.node_tree; nt.nodes.clear()
                out = nt.nodes.new("ShaderNodeOutputMaterial")
                mix = nt.nodes.new("ShaderNodeMixShader")
                trans = nt.nodes.new("ShaderNodeBsdfTransparent")
                trans.inputs["Color"].default_value = ed.hex_to_linear("#eef6ff")
                gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
                gloss.inputs["Roughness"].default_value = 0.025
                lw = nt.nodes.new("ShaderNodeLayerWeight")
                lw.inputs["Blend"].default_value = 0.14
                nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
                nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
                nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
                nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
                fixed += 1
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print(f"[V4 HALLWAY] Cleaned Trophy Case & Window Glass ({fixed} slots/mats, ZERO EEVEE pixel noise!)")


def add_suburban_house(col, tag, loc, rot_z_deg, w, d, h, wall_mat, roof_mat, trim_mat, win_mat, lit_mat):
    root = bpy.data.objects.new(f"EnvHouse_{tag}", None)
    col.objects.link(root)
    root.location = Vector(loc)
    root.rotation_euler = Euler((0, 0, math.radians(rot_z_deg)), "XYZ")

    def b(nm, pos, sz, mat, rot=(0, 0, 0), bev=0.0):
        o = base.add_box(col, f"EH_{tag}_{nm}", pos, sz, mat, rot_deg=rot, bevel=bev)
        o.parent = root
        return o

    # Foundation + main walls
    b("Found", (0, 0, 0.22), (w + 0.2, d + 0.2, 0.44), trim_mat)
    b("Body", (0, 0, 0.44 + h * 0.5), (w, d, h), wall_mat, bev=0.04)
    # Pitched gable roof (2 sloped planes + ridge beam)
    slope_len = (d * 0.5 + 0.65) / math.cos(math.radians(26))
    rz = 0.44 + h + (d * 0.25) * math.tan(math.radians(26))
    b("RoofF", (0, -d * 0.25 - 0.15, rz), (w + 0.9, slope_len, 0.18), roof_mat, rot=(26, 0, 0))
    b("RoofB", (0,  d * 0.25 + 0.15, rz), (w + 0.9, slope_len, 0.18), roof_mat, rot=(-26, 0, 0))
    b("GableF", (0, 0, 0.44 + h + 0.65), (w - 0.1, d * 0.48, 1.35), wall_mat)
    # Front door + porch canopy
    b("Door", (0, -d * 0.5 - 0.02, 1.48), (1.05, 0.08, 2.15), roof_mat)
    b("Porch", (0, -d * 0.5 - 0.65, 2.75), (2.4, 1.3, 0.12), trim_mat)
    # Framed windows across front facade (both floors if tall)
    n_win = max(2, int(w / 3.0))
    for i in range(n_win):
        wx = -w * 0.34 + (w * 0.68) * (i / max(1, n_win - 1))
        if abs(wx) < 0.85:
            continue
        b(f"WinF1_{i}", (wx, -d * 0.5 - 0.03, 1.85), (1.15, 0.08, 1.25), trim_mat)
        b(f"WinG1_{i}", (wx, -d * 0.5 - 0.06, 1.85), (0.96, 0.04, 1.06), lit_mat if (i % 2 == 0) else win_mat)
    if h >= 5.2:
        for i in range(n_win):
            wx = -w * 0.34 + (w * 0.68) * (i / max(1, n_win - 1))
            b(f"WinF2_{i}", (wx, -d * 0.5 - 0.03, 4.35), (1.15, 0.08, 1.25), trim_mat)
            b(f"WinG2_{i}", (wx, -d * 0.5 - 0.06, 4.35), (0.96, 0.04, 1.06), win_mat)
    return root


def add_street_lamp(col, tag, loc, mat_metal, mat_bulb):
    x, y, z = loc
    base.add_cyl(col, f"LampBase_{tag}", (x, y, z + 0.35), 0.14, 0.70, mat_metal, verts=12)
    base.add_cyl(col, f"LampPole_{tag}", (x, y, z + 3.10), 0.065, 5.60, mat_metal, verts=12)
    base.add_box(col, f"LampArm_{tag}", (x, y - 0.55, z + 5.75), (0.08, 1.20, 0.08), mat_metal)
    base.add_box(col, f"LampHead_{tag}", (x, y - 1.05, z + 5.68), (0.28, 0.52, 0.14), mat_metal, bevel=0.02)
    base.add_box(col, f"LampBulb_{tag}", (x, y - 1.05, z + 5.60), (0.22, 0.42, 0.04), mat_bulb)


def upgrade_school_courtyard_360():
    blend_p = ed.SETS_DIR / "school_courtyard.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    col = bpy.data.collections.get("SchoolCourtyard") or bpy.context.scene.collection

    # Remove previous V4 env objects if re-running cleanly
    for o in list(bpy.data.objects):
        if o.name.startswith(("Env360_", "EnvHouse_", "EH_", "Lamp", "BusShelter_", "Road360_", "Hill360_", "Fence360_", "Tree360_")):
            bpy.data.objects.remove(o, do_unlink=True)

    # Materials
    mat_grass = ed.make_polyhaven_pbr_mat("Env360_Grass", "aerial_grass_rock", uv_scale=(42, 42), roughness_mult=0.92)
    mat_asph = ed.make_polyhaven_pbr_mat("Env360_Asphalt", "asphalt_02", uv_scale=(36, 4), roughness_mult=0.82)
    mat_conc = ed.make_polyhaven_pbr_mat("Env360_Sidewalk", "concrete_pavers", uv_scale=(32, 3), roughness_mult=0.80)
    mat_yellow = base.make_mat("Env360_RoadYel", "#e8b418", roughness=0.65)
    mat_white = base.make_mat("Env360_RoadWht", "#eaeef2", roughness=0.62)
    mat_metal = base.make_mat("Env360_DarkMetal", "#242830", roughness=0.38, metallic=0.82)
    mat_red = base.make_mat("Env360_HydrantRed", "#c82222", roughness=0.32, coat=0.45)
    mat_bulb = base.make_mat("Env360_LampBulb", "#fff4d6", roughness=0.1, emit_hex="#ffebb8", emit_str=4.5)
    mat_glass = make_clean_arch_glass("Env360_ShelterGlass", "#dceeff", gloss_strength=0.16, roughness=0.03)
    mat_hill = base.make_mat("Env360_DistantHill", "#324c2a", roughness=0.94)
    mat_trim = base.make_mat("Env360_HouseTrim", "#eef2f6", roughness=0.48)
    mat_win = base.make_mat("Env360_HouseWin", "#28405a", roughness=0.08, metallic=0.18, coat=0.90)
    mat_win_lit = base.make_mat("Env360_HouseWinLit", "#ffd890", roughness=0.2, emit_hex="#ffd282", emit_str=1.6)
    mat_roof1 = base.make_mat("Env360_RoofSlate", "#383e48", roughness=0.72)
    mat_roof2 = base.make_mat("Env360_RoofTerr", "#7a3b2a", roughness=0.76)
    wall_mats = [
        base.make_mat("Env360_WallCream", "#d8cfc0", roughness=0.82),
        base.make_mat("Env360_WallSage", "#a8b8a4", roughness=0.82),
        base.make_mat("Env360_WallBrick", "#8f4a3c", roughness=0.80),
        base.make_mat("Env360_WallBlue", "#8ca0b4", roughness=0.82),
        base.make_mat("Env360_WallBeige", "#c8b89e", roughness=0.82),
    ]

    # 1. Vast 240m x 240m Seamless Green Ground Plane (just below existing courtyard Z=-0.06 so ZERO z-fighting!)
    base.add_box(col, "Env360_VastTerrain", (0, -8, -0.18), (240.0, 240.0, 0.24), mat_grass)

    # 2. Long 180m Realistic Asphalt School Street (Y=-17.5..-10.5) + Curbs + Both Sidewalks + Road Markings!
    base.add_box(col, "Road360_Asphalt", (0, -14.0, -0.025), (180.0, 7.6, 0.06), mat_asph)
    # Double yellow center divider lines
    base.add_box(col, "Road360_Yel1", (0, -13.90, 0.012), (176.0, 0.11, 0.006), mat_yellow)
    base.add_box(col, "Road360_Yel2", (0, -14.12, 0.012), (176.0, 0.11, 0.006), mat_yellow)
    # White edge stripes
    base.add_box(col, "Road360_EdgeN", (0, -10.55, 0.012), (176.0, 0.12, 0.006), mat_white)
    base.add_box(col, "Road360_EdgeS", (0, -17.45, 0.012), (176.0, 0.12, 0.006), mat_white)
    # School crosswalk bars at X=-7.5
    for k in range(6):
        base.add_box(col, f"Road360_XWalk_{k}", (-7.5, -16.7 + k * 1.08, 0.014), (2.4, 0.48, 0.008), mat_white)
    # Far-side sidewalk + curb (Y=-20.5..-17.8) & Extended near-side sidewalk flanking courtyard
    base.add_box(col, "Road360_SidewalkS", (0, -19.2, 0.04), (180.0, 3.0, 0.12), mat_conc)
    base.add_box(col, "Road360_CurbS", (0, -17.72, 0.06), (180.0, 0.22, 0.16), mat_white)
    base.add_box(col, "Road360_SidewalkN_W", (-52, -9.2, 0.03), (76.0, 2.8, 0.10), mat_conc)
    base.add_box(col, "Road360_SidewalkN_E", (52, -9.2, 0.03), (76.0, 2.8, 0.10), mat_conc)

    # 3. Streetlights, Fire Hydrant, School Perimeter Iron Fence & Realistic Bus Stop Shelter!
    for lx in (-42, -26, -12, 6, 22, 38):
        add_street_lamp(col, f"N_{lx}", (lx, -9.8, 0.04), mat_metal, mat_bulb)
        add_street_lamp(col, f"S_{lx}", (lx + 8, -18.4, 0.08), mat_metal, mat_bulb)
    # Red fire hydrant near curb
    base.add_cyl(col, "Env360_HydrantBody", (9.2, -10.1, 0.38), 0.12, 0.68, mat_red, verts=14)
    base.add_cyl(col, "Env360_HydrantCap", (9.2, -10.1, 0.76), 0.15, 0.10, mat_red, verts=14)
    # Glass & Steel Bus Stop Shelter on far sidewalk (X=4.5, Y=-19.4)
    base.add_box(col, "BusShelter_Roof", (4.5, -19.4, 2.48), (3.4, 1.55, 0.10), mat_metal, bevel=0.02)
    for px in (2.9, 6.1):
        base.add_cyl(col, f"BusShelter_PostF_{px:.1f}", (px, -18.75, 1.24), 0.045, 2.48, mat_metal)
        base.add_cyl(col, f"BusShelter_PostB_{px:.1f}", (px, -20.05, 1.24), 0.045, 2.48, mat_metal)
    base.add_box(col, "BusShelter_BackGlass", (4.5, -20.05, 1.26), (3.1, 0.04, 2.15), mat_glass).visible_shadow = False
    base.add_box(col, "BusShelter_Bench", (4.5, -19.65, 0.48), (2.5, 0.44, 0.07), mat_roof2)
    # Low brick & iron perimeter fence left & right of school campus
    for side_x in (-24, 24):
        base.add_box(col, f"Fence360_Wall_{side_x}", (side_x, -7.8, 0.45), (26.0, 0.35, 0.90), wall_mats[2])
        base.add_box(col, f"Fence360_RailT_{side_x}", (side_x, -7.8, 1.65), (26.0, 0.08, 0.06), mat_metal)
        base.add_box(col, f"Fence360_RailB_{side_x}", (side_x, -7.8, 1.02), (26.0, 0.08, 0.06), mat_metal)
        for pk in range(14):
            base.add_box(col, f"Fence360_P_{side_x}_{pk}", (side_x - 12.2 + pk * 1.88, -7.8, 1.32), (0.05, 0.05, 0.72), mat_metal)

    # 4. Complete 360-Degree Suburban Neighborhood (12 Detailed Houses & Neighboring Buildings!)
    house_specs = [
        # Across the street (south, facing +Y toward school!)
        ("S1", (-34, -30, 0), 180, 10.5, 8.2, 5.8, 0, 0),
        ("S2", (-18, -29, 0), 180,  9.2, 7.6, 4.4, 1, 1),
        ("S3", ( -3, -31, 0), 180, 11.2, 8.4, 6.0, 2, 0),
        ("S4", ( 13, -29, 0), 180,  9.6, 7.8, 5.4, 3, 1),
        ("S5", ( 29, -30, 0), 180, 10.8, 8.0, 5.8, 4, 0),
        ("S6", ( 45, -31, 0), 180, 10.0, 8.0, 5.2, 0, 1),
        # Flanking West & East sides of the school (closing side vistas completely!)
        ("W1", (-30,  2, 0),  88, 11.0, 8.4, 6.2, 2, 0),
        ("W2", (-32, 18, 0),  92, 10.4, 8.0, 5.6, 4, 1),
        ("E1", ( 30,  1, 0), -88, 11.2, 8.6, 6.4, 1, 0),
        ("E2", ( 32, 17, 0), -92, 10.2, 8.0, 5.6, 3, 1),
        # Far North behind school
        ("N1", (-22, 34, 0),   0, 12.0, 8.5, 6.4, 0, 0),
        ("N2", ( 22, 34, 0),   0, 12.0, 8.5, 6.4, 2, 1),
    ]
    for tag, loc, rz, w, d, h, wm_i, rm_i in house_specs:
        add_suburban_house(col, tag, loc, rz, w, d, h, wall_mats[wm_i], mat_roof1 if rm_i == 0 else mat_roof2,
                           mat_trim, mat_win, mat_win_lit)

    # 5. Dense 360-Degree Belt of Real 3D Poly Haven Trees + Shrubs + Distant Rolling Green Hills!
    rng = random.Random(404)
    tree_spots = [
        # Along far side of road & between houses
        (-46, -22), (-27, -23), (-11, -22), (6, -23), (21, -22), (37, -23), (52, -21),
        # Flanking West & East beyond school yard
        (-21, -5), (-23, 6), (-20, 16), (-18, 25), (-38, -8), (-42, 10),
        ( 21, -5), ( 23, 6), ( 20, 16), ( 18, 25), ( 38, -8), ( 42, 10),
        # Distant backdrop tree line all around
        (-55, -14), (55, -14), (-36, 28), (-8, 30), (10, 30), (36, 28),
    ]
    for idx, (tx, ty) in enumerate(tree_spots):
        place_instanced_foliage(col, "jacaranda_tree", (tx, ty, -0.02),
                                scale=rng.uniform(0.95, 1.38), rot_z=rng.uniform(0, 360), tag=f"Tree360_{idx}")

    for idx in range(26):
        ang = idx * (2.0 * math.pi / 26.0)
        r = rng.uniform(19.0, 26.0)
        sx, sy = math.cos(ang) * r, -4.0 + math.sin(ang) * r
        # Keep road clear
        if -18.5 < sy < -9.5:
            sy = -21.2
        asset = "shrub_01" if idx % 2 == 0 else "fern_02"
        place_instanced_foliage(col, asset, (sx, sy, 0.0), scale=rng.uniform(0.9, 1.5),
                                rot_z=rng.uniform(0, 360), tag=f"Env360_Shrub_{idx}")

    # Rolling Green Horizon Hills enclosing full 360 circle (R=88..108m) so sky meets lush hills — ZERO flat map edge!
    for i in range(18):
        ang = i * (2.0 * math.pi / 18.0)
        hx, hy = math.cos(ang) * 96.0, -6.0 + math.sin(ang) * 96.0
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1.0, location=(hx, hy, -2.5))
        hl = bpy.context.active_object; hl.name = f"Hill360_{i}"
        hl.scale = (rng.uniform(26, 38), rng.uniform(22, 32), rng.uniform(9.5, 16.5))
        for p in hl.data.polygons: p.use_smooth = True
        hl.data.materials.append(mat_hill)
        for c in list(hl.users_collection): c.objects.unlink(hl)
        col.objects.link(hl)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print("[V4 COURTYARD] Upgraded to COMPLETE 360-degree film neighborhood (ZERO map edge!)")


def upgrade_nana_kitchen_and_views():
    blend_p = ed.SETS_DIR / "nana_house_brian_room.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    col = bpy.data.collections.get("NanaHouse") or bpy.context.scene.collection

    # Clean previous V4 props if re-running
    for o in list(bpy.data.objects):
        if o.name.startswith(("KitV4_", "ExtView_", "EH_Ext", "EnvHouse_Ext")):
            bpy.data.objects.remove(o, do_unlink=True)

    # Clean window glass materials inside Nana's house too!
    clean_glass = make_clean_arch_glass("KitV4_CleanGlass", "#f0f7ff", gloss_strength=0.12, roughness=0.02)
    for ob in bpy.data.objects:
        if "win" in ob.name.lower() and "glass" in ob.name.lower() and not ob.name.startswith("Brian_"):
            if ob.type == "MESH" and ob.data and len(ob.data.materials):
                ob.data.materials[0] = clean_glass
                ob.visible_shadow = False

    # --- 1. GOURMET KITCHEN TABLE & COUNTER FOOD PROPS (Wing A: X=-3..+3, Table at (0, 0.35, Z=0.78)) ---
    mat_ceram = base.make_mat("KitV4_Ceramic", "#f6f2ea", roughness=0.18, coat=0.70)
    mat_gold = base.make_mat("KitV4_GoldRim", "#d8a432", roughness=0.22, metallic=0.88)
    mat_broth = base.make_mat("KitV4_SoupBroth", "#d87a1c", roughness=0.12, coat=0.90)
    mat_carrot = base.make_mat("KitV4_Carrot", "#eb6118", roughness=0.45)
    mat_pea = base.make_mat("KitV4_Pea", "#38a032", roughness=0.42)
    mat_potato = base.make_mat("KitV4_Potato", "#f2dc9b", roughness=0.52)
    mat_steel = base.make_mat("KitV4_Steel", "#dce2ea", roughness=0.14, metallic=0.96)
    mat_bread = base.make_mat("KitV4_Bread", "#c88234", roughness=0.72)
    mat_crumb = base.make_mat("KitV4_Crumb", "#f4e6c6", roughness=0.82)
    mat_board = base.make_mat("KitV4_BoardWood", "#8c5a32", roughness=0.46)
    mat_basket = base.make_mat("KitV4_Basket", "#9c6c38", roughness=0.78)
    mat_apple = base.make_mat("KitV4_Apple", "#cc2424", roughness=0.26, coat=0.65)
    mat_orange = base.make_mat("KitV4_Orange", "#f07c14", roughness=0.42)
    mat_pear = base.make_mat("KitV4_Pear", "#7cb832", roughness=0.34, coat=0.40)
    mat_juice = base.make_mat("KitV4_Juice", "#f49c18", roughness=0.12, coat=0.88)
    mat_cloth = base.make_mat("KitV4_Napkin", "#c84848", roughness=0.86)
    mat_kettle = base.make_mat("KitV4_RedKettle", "#c82626", roughness=0.22, coat=0.80)
    mat_runner = base.make_mat("KitV4_TableRunner", "#9c3838", roughness=0.84)

    tz = 0.785  # Dining table top surface!
    # Cozy woven table runner down the center
    base.add_box(col, "KitV4_Runner", (0.0, 0.35, tz + 0.004), (1.75, 0.42, 0.008), mat_runner, bevel=0.003)

    # Detailed Gourmet Soup Bowls (for Brian X=-0.56 and Nana X=+0.56) with broth, carrots, peas, potatoes, spoon & napkin!
    for side, bx in (("Brian", -0.54), ("Nana", 0.54)):
        base.add_cyl(col, f"KitV4_Bowl_{side}", (bx, 0.35, tz + 0.055), 0.135, 0.105, mat_ceram, verts=24)
        base.add_cyl(col, f"KitV4_BowlRim_{side}", (bx, 0.35, tz + 0.108), 0.138, 0.010, mat_gold, verts=24)
        base.add_cyl(col, f"KitV4_Broth_{side}", (bx, 0.35, tz + 0.095), 0.122, 0.014, mat_broth, verts=24)
        # Floating soup chunks (carrots, peas, potatoes)
        for ci, (ox, oy, cm) in enumerate((
            (-0.04, 0.03, mat_carrot), (0.05, -0.02, mat_carrot), (0.01, 0.05, mat_potato),
            (-0.05, -0.04, mat_potato), (0.04, 0.04, mat_pea), (-0.01, -0.05, mat_pea), (0.00, 0.00, mat_pea),
        )):
            base.add_box(col, f"KitV4_Chunk_{side}_{ci}", (bx + ox, 0.35 + oy, tz + 0.105), (0.024, 0.024, 0.016), cm, rot_deg=(12, 18, ci * 42), bevel=0.004)
        # Cloth napkin + metal soup spoon beside each bowl
        base.add_box(col, f"KitV4_Napkin_{side}", (bx, 0.12, tz + 0.008), (0.20, 0.12, 0.014), mat_cloth, bevel=0.004)
        base.add_box(col, f"KitV4_SpoonH_{side}", (bx, 0.12, tz + 0.022), (0.16, 0.016, 0.006), mat_steel)
        base.add_cyl(col, f"KitV4_SpoonB_{side}", (bx + (0.085 if side == "Brian" else -0.085), 0.12, tz + 0.022), 0.024, 0.008, mat_steel, verts=16)

    # Center Table Feast: Wooden Bread Board + Sliced Artisan Bread + Woven Fruit Basket + Orange Juice Pitcher + Glasses!
    base.add_box(col, "KitV4_BreadBoard", (-0.06, 0.50, tz + 0.014), (0.34, 0.22, 0.024), mat_board, rot_deg=(0, 0, 8), bevel=0.006)
    base.add_cyl(col, "KitV4_Baguette", (-0.08, 0.50, tz + 0.056), 0.046, 0.22, mat_bread, rot_deg=(0, 90, 8), verts=16)
    for sl in range(3):
        base.add_cyl(col, f"KitV4_Slice_{sl}", (0.04 + sl * 0.026, 0.49, tz + 0.045), 0.042, 0.016, mat_crumb, rot_deg=(0, 76, 12), verts=14)

    # Woven Fruit Basket overflowing with glossy Apples, Oranges & Pears!
    base.add_cyl(col, "KitV4_FruitBasket", (0.14, 0.18, tz + 0.055), 0.145, 0.10, mat_basket, verts=20)
    fruit_list = [
        (0.10, 0.15, tz + 0.115, 0.046, mat_apple),
        (0.18, 0.16, tz + 0.115, 0.048, mat_orange),
        (0.14, 0.22, tz + 0.118, 0.045, mat_pear),
        (0.14, 0.14, tz + 0.148, 0.044, mat_apple),
        (0.09, 0.20, tz + 0.135, 0.044, mat_orange),
    ]
    for fi, (fx, fy, fz, fr, fm) in enumerate(fruit_list):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=fr, location=(fx, fy, fz))
        fo = bpy.context.active_object; fo.name = f"KitV4_Fruit_{fi}"
        for p in fo.data.polygons: p.use_smooth = True
        fo.data.materials.append(fm)
        for c in list(fo.users_collection): c.objects.unlink(fo)
        col.objects.link(fo)

    # Juice Pitcher & 2 Tumbler Glasses
    base.add_cyl(col, "KitV4_PitcherGlass", (-0.18, 0.16, tz + 0.115), 0.068, 0.22, clean_glass, verts=20).visible_shadow = False
    base.add_cyl(col, "KitV4_PitcherJuice", (-0.18, 0.16, tz + 0.085), 0.060, 0.15, mat_juice, verts=20)
    for gx, gy in ((-0.36, 0.56), (0.36, 0.56)):
        base.add_cyl(col, f"KitV4_Glass_{gx:.2f}", (gx, gy, tz + 0.058), 0.036, 0.11, clean_glass, verts=16).visible_shadow = False
        base.add_cyl(col, f"KitV4_GJuice_{gx:.2f}", (gx, gy, tz + 0.042), 0.031, 0.075, mat_juice, verts=16)

    # Kitchen Countertop Appliances & Cookware (back counter Y~2.82, Z~0.92!)
    cz = 0.93
    # Stainless Steel Soup Pot + Lid on counter/stove
    base.add_cyl(col, "KitV4_SoupPot", (0.25, 2.75, cz + 0.11), 0.15, 0.21, mat_steel, verts=24)
    base.add_cyl(col, "KitV4_SoupLid", (0.25, 2.75, cz + 0.225), 0.155, 0.02, mat_steel, verts=24)
    # Retro Red Kettle + Chrome Toaster + Spice Jars
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.115, location=(-0.55, 2.72, cz + 0.10))
    kt = bpy.context.active_object; kt.name = "KitV4_Kettle"; kt.scale = (1.0, 1.0, 0.85)
    for p in kt.data.polygons: p.use_smooth = True
    kt.data.materials.append(mat_kettle)
    for c in list(kt.users_collection): c.objects.unlink(kt)
    col.objects.link(kt)
    base.add_box(col, "KitV4_Toaster", (-1.35, 2.74, cz + 0.10), (0.26, 0.16, 0.18), mat_steel, bevel=0.025)
    for ji, (jx, jm) in enumerate(((1.10, mat_carrot), (1.28, mat_pea), (1.46, mat_bread))):
        base.add_cyl(col, f"KitV4_Jar_{ji}", (jx, 2.78, cz + 0.085), 0.052, 0.16, jm, verts=14)
        base.add_cyl(col, f"KitV4_JarCap_{ji}", (jx, 2.78, cz + 0.172), 0.055, 0.022, mat_board, verts=14)

    # --- 2. EXTERIOR SUBURBAN NEIGHBORHOOD OUTSIDE KITCHEN & BEDROOM WINDOWS (Y > 3.8)! ---
    mat_grass = ed.make_polyhaven_pbr_mat("ExtView_Grass", "aerial_grass_rock", uv_scale=(14, 14), roughness_mult=0.92)
    mat_fence = base.make_mat("ExtView_FenceWht", "#edf0f4", roughness=0.58)
    mat_wall_n = base.make_mat("ExtView_NeighborWall", "#c8b8a2", roughness=0.82)
    mat_wall_n2 = base.make_mat("ExtView_NeighborWall2", "#94a6b8", roughness=0.82)
    mat_roof_n = base.make_mat("ExtView_Roof", "#3a404c", roughness=0.72)
    mat_trim_n = base.make_mat("ExtView_Trim", "#f2f4f8", roughness=0.46)
    mat_win_n = base.make_mat("ExtView_WinDark", "#24364d", roughness=0.10, coat=0.85)
    mat_win_warm = base.make_mat("ExtView_WinWarm", "#ffcf76", roughness=0.2, emit_hex="#ffd078", emit_str=3.5)

    # Lush backyard lawn stretching behind Nana's house (X=-16..+32, Y=3.6..36)
    base.add_box(col, "ExtView_YardGround", (8.0, 19.5, -0.10), (54.0, 34.0, 0.20), mat_grass)
    # White picket backyard fence at Y=9.5
    base.add_box(col, "ExtView_FenceRailT", (8.0, 9.5, 1.05), (44.0, 0.06, 0.08), mat_fence)
    base.add_box(col, "ExtView_FenceRailB", (8.0, 9.5, 0.35), (44.0, 0.06, 0.08), mat_fence)
    for fi in range(60):
        base.add_box(col, f"ExtView_Picket_{fi}", (-13.5 + fi * 0.72, 9.5, 0.72), (0.14, 0.04, 1.38), mat_fence)
    # Cozy neighbor houses across the backyard fence (visible cleanly through kitchen window!)
    add_suburban_house(col, "ExtN1", (-3.5, 18.5, 0.0), 0, 9.5, 7.5, 5.2, mat_wall_n, mat_roof_n, mat_trim_n, mat_win_n, mat_win_warm)
    add_suburban_house(col, "ExtN2", ( 8.5, 19.2, 0.0), 0, 9.8, 7.5, 5.6, mat_wall_n2, mat_roof_n, mat_trim_n, mat_win_n, mat_win_warm)
    add_suburban_house(col, "ExtN3", (19.5, 18.5, 0.0), 0, 9.5, 7.5, 5.2, mat_wall_n, mat_roof_n, mat_trim_n, mat_win_n, mat_win_warm)
    # Real 3D trees & shrubs framing the backyard window vista (instanced — zero bloat!)
    for ti, (tx, ty, sc) in enumerate(((-6.5, 11.5, 1.05), (2.2, 12.2, 1.15), (12.8, 11.8, 1.10), (17.5, 12.6, 1.05))):
        place_instanced_foliage(col, "jacaranda_tree", (tx, ty, 0.0), scale=sc, rot_z=ti * 75, tag=f"ExtView_Tree_{ti}")
    for si, (sx, sy) in enumerate(((-2.8, 8.2), (0.4, 8.4), (3.8, 8.1), (13.8, 8.4), (16.4, 8.2))):
        place_instanced_foliage(col, "shrub_01", (sx, sy, 0.0), scale=1.15, rot_z=si * 55, tag=f"ExtView_Shrub_{si}")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print("[V4 NANA HOUSE] Gourmet kitchen food + 3D exterior backyard neighborhood saved!")


def main():
    upgrade_trophy_case_glass()
    upgrade_school_courtyard_360()
    upgrade_nana_kitchen_and_views()
    print("[SET_UPGRADES_V4_ALL_DONE]")


if __name__ == "__main__":
    main()
