"""Empire Cinema 2.5 — Permanent Film-Grade Realistic American Yellow School Bus (`school_bus_hero.blend`).
Inspired by real Blue Bird Vision / IC Bus CE Series school buses:
- Smooth contoured automotive clearcoat body, sloped aerodynamic fiberglass hood, wheel-arch cutouts, roof ribs
- Recessed chrome radiator grille louvers, dual round glass headlights with bezels, steel bumper + crossing arm
- Angled split windshield + wipers + sun visor + glowing "SCHOOL BUS" header sign + 4 red/amber roof warning lamps
- Recessed framed tinted passenger windows + bifold curb door + interior vinyl seats + canonical student passengers!
- Octagonal red STOP sign paddle, chrome West-Coast & fender crossover mirrors, deep-tread lug-nut dual rear wheels!
Saved permanently to `empire-studio-blender/assets/props/school_bus_hero.blend` (Collection `SchoolBus_Hero`).
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

TEX_DIR = ed.SETS_DIR / "textures"
OUT_BLEND = ed.ASSETS_DIR / "props" / "school_bus_hero.blend"
PREV_IMG = ed.RENDERS_DIR / "player2_preview" / "school_bus_hero_preview.png"


def make_mat(name, hex_col, rough=0.35, metal=0.0, coat=0.0, alpha=1.0, trans=0.0, emit_hex=None, emit_str=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear(hex_col)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Alpha"].default_value = alpha
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if trans > 0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if emit_hex and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear(emit_hex)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def make_img_mat(name, img_path: Path, rough=0.25, coat=0.5, emit_str=0.0, use_alpha=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rough
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emit_str > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def add_box(col, parent, name, loc, size, mat, rot_deg=(0, 0, 0), bevel=0.0, smooth=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = Vector(loc)
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if bevel > 0:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = bevel; b.segments = 3
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    if parent: o.parent = parent
    return o


def add_cyl(col, parent, name, loc, r, depth, mat, rot_deg=(0, 0, 0), verts=28, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    if parent: o.parent = parent
    return o


def add_plane(col, parent, name, loc, w, h, mat, rot_deg=(90, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    o.scale = (w, h, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = Vector(loc)
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    o.data.materials.append(mat)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    if parent: o.parent = parent
    return o


def build_wheel(col, parent, name, loc, dual=False, mat_tire=None, mat_rim=None, mat_chrome=None):
    wroot = bpy.data.objects.new(name, None)
    col.objects.link(wroot); wroot.parent = parent; wroot.location = Vector(loc)
    offsets = (-0.17, 0.17) if dual else (0.0,)
    for idx, oy in enumerate(offsets):
        # Outer sculpted rubber tire + rounded sidewall torus!
        add_cyl(col, wroot, f"{name}_Tread_{idx}", (0, oy, 0), 0.50, 0.28, mat_tire, rot_deg=(90, 0, 0), verts=32)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.39, minor_radius=0.11, major_segments=32, minor_segments=14,
                                         location=(0, oy, 0), rotation=(math.radians(90), 0, 0))
        sw = bpy.context.active_object; sw.name = f"{name}_Sidewall_{idx}"
        for p in sw.data.polygons: p.use_smooth = True
        sw.data.materials.append(mat_tire)
        for c in list(sw.users_collection): c.objects.unlink(sw)
        col.objects.link(sw); sw.parent = wroot
    # Steel yellow/silver dish rim + center hub + 8 chrome lug nuts
    add_cyl(col, wroot, f"{name}_Rim", (0, 0, 0), 0.29, 0.34 if not dual else 0.64, mat_rim, rot_deg=(90, 0, 0), verts=24)
    sign_y = -1.0 if loc[1] < 0 else 1.0
    face_y = sign_y * (0.34 if dual else 0.175)
    add_cyl(col, wroot, f"{name}_Hub", (0, face_y, 0), 0.11, 0.08, mat_chrome, rot_deg=(90, 0, 0), verts=18)
    for k in range(8):
        a = k * (2.0 * math.pi / 8.0)
        add_cyl(col, wroot, f"{name}_Lug_{k}", (math.cos(a) * 0.18, face_y + sign_y * 0.01, math.sin(a) * 0.18),
                0.018, 0.05, mat_chrome, rot_deg=(90, 0, 0), verts=8)
    return wroot


def build_school_bus_hero():
    ed.clear_scene()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.15, rot_z_deg=45, bg_visible=True)
    ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.42, bloom_size=0.62, chroma_disp=0.003)

    col = bpy.data.collections.new("SchoolBus_Hero")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("SchoolBus_Hero_Root", None)
    col.objects.link(root)

    # Automotive School Bus PBR Materials
    mat_yellow = make_mat("Bus_AutoYellow", "#f2a400", rough=0.20, metal=0.14, coat=0.96)
    mat_yellow_roof = make_mat("Bus_WhiteRoof", "#f0f2f4", rough=0.28, metal=0.08, coat=0.72)
    mat_black = make_mat("Bus_SteelBlack", "#14161a", rough=0.38, metal=0.45, coat=0.22)
    mat_rubber = make_mat("Bus_Rubber", "#101114", rough=0.84, metal=0.0)
    mat_chrome = make_mat("Bus_Chrome", "#e2e8f0", rough=0.10, metal=0.98)
    mat_rim = make_mat("Bus_RimSteel", "#c8ced8", rough=0.26, metal=0.85)
    mat_glass = make_mat("Bus_TintedGlass", "#122030", rough=0.04, metal=0.12, coat=0.95, alpha=0.52, trans=0.48)
    mat_wind = make_mat("Bus_Windshield", "#1b3048", rough=0.03, metal=0.10, coat=0.98, alpha=0.42, trans=0.62)
    mat_seat = make_mat("Bus_VinylSeat", "#254238", rough=0.55)
    mat_floor = make_mat("Bus_IntFloor", "#1e2024", rough=0.78)
    mat_head = make_mat("Bus_Headlight", "#fff9e6", rough=0.08, emit_hex="#fff4cc", emit_str=16.0)
    mat_amber = make_mat("Bus_AmberLamp", "#ff8408", rough=0.12, emit_hex="#ff8c12", emit_str=12.0)
    mat_red = make_mat("Bus_RedLamp", "#ff141c", rough=0.12, emit_hex="#ff1a24", emit_str=13.0)
    mat_stop = make_img_mat("Bus_StopSign", TEX_DIR / "bus_stop_sign.png", rough=0.26, coat=0.5, use_alpha=True)
    mat_hdr = make_img_mat("Bus_HeaderSign", TEX_DIR / "bus_header_sign.png", rough=0.24, coat=0.4, emit_str=0.35)
    mat_side = make_img_mat("Bus_SideSign", TEX_DIR / "bus_side_sign.png", rough=0.22, coat=0.85)

    # --- 1. CHASSIS & FLOOR DECK (Bus faces +X, length ~9.2m, width 2.44m, height 3.05m) ---
    add_box(col, root, "Bus_Chassis", (-0.5, 0, 0.62), (8.4, 1.95, 0.24), mat_black, bevel=0.02)
    add_box(col, root, "Bus_IntFloor", (-1.1, 0, 0.86), (6.8, 2.28, 0.08), mat_floor)

    # --- 2. LOWER BODY SKIRTS (split around wheel wells for authentic bus silhouette!) ---
    for sy in (-1.18, 1.18):
        # Behind rear wheel (X: -4.55..-3.15), Middle long skirt (X: -1.75..1.85), Front cowl step (X: 1.85..2.35)
        add_box(col, root, f"Bus_SkirtR_{sy:.1f}", (-3.85, sy, 1.15), (1.35, 0.08, 0.96), mat_yellow, bevel=0.025)
        add_box(col, root, f"Bus_SkirtM_{sy:.1f}", (0.05, sy, 1.15), (3.55, 0.08, 0.96), mat_yellow, bevel=0.025)
        # Sculpted black rubber wheel-well fender flares over rear axle (X=-2.45) & front axle (X=3.20)!
        add_box(col, root, f"Bus_ArchR_Top_{sy:.1f}", (-2.45, sy, 1.48), (1.42, 0.14, 0.30), mat_yellow, bevel=0.03)
        add_box(col, root, f"Bus_ArchR_Trim_{sy:.1f}", (-2.45, sy * 1.03, 1.24), (1.42, 0.06, 0.08), mat_rubber, bevel=0.02)
        # Black steel rub rails (3 authentic horizontal crash rails along side!)
        for rz in (0.76, 1.14, 1.56):
            add_box(col, root, f"Bus_RubRail_{sy:.1f}_{rz:.2f}", (-1.15, sy * 1.03, rz), (6.72, 0.05, 0.075), mat_black, bevel=0.015)

    # Side district lettering panels ("EMPIRE UNIFIED SCHOOL DISTRICT · BUS 42") on BOTH sides!
    add_plane(col, root, "Bus_SideLabel_L", (-0.9, -1.255, 1.35), 4.6, 0.34, mat_side, rot_deg=(90, 0, 0))
    add_plane(col, root, "Bus_SideLabel_R", (-0.9,  1.255, 1.35), 4.6, 0.34, mat_side, rot_deg=(90, 0, 180))

    # --- 3. WINDOW BELT, ALUMINUM PILLARS, GLASS WINDOWS & ROOF CROWN ---
    # Back wall & rear emergency exit door
    add_box(col, root, "Bus_RearWallL", (-4.52, -0.78, 1.82), (0.12, 0.88, 1.98), mat_yellow, bevel=0.03)
    add_box(col, root, "Bus_RearWallR", (-4.52,  0.78, 1.82), (0.12, 0.88, 1.98), mat_yellow, bevel=0.03)
    add_box(col, root, "Bus_RearDoor", (-4.53, 0.0, 1.80), (0.10, 0.72, 1.88), mat_yellow, bevel=0.02)
    add_box(col, root, "Bus_RearWin", (-4.56, 0.0, 2.08), (0.04, 0.56, 0.72), mat_glass)

    # 8 Window bays per side with real pillars, tinted glass & sliding upper sash bar!
    pillar_xs = [-4.45, -3.55, -2.65, -1.75, -0.85, 0.05, 0.95, 1.85, 2.32]
    for sy in (-1.18, 1.18):
        # Upper header rail above windows
        add_box(col, root, f"Bus_WinHeader_{sy:.1f}", (-1.06, sy, 2.58), (6.88, 0.12, 0.34), mat_yellow, bevel=0.03)
        for px in pillar_xs:
            add_box(col, root, f"Bus_Pillar_{sy:.1f}_{px:.2f}", (px, sy, 2.04), (0.12, 0.11, 0.84), mat_yellow, bevel=0.015)
        for i in range(len(pillar_xs) - 1):
            wx = 0.5 * (pillar_xs[i] + pillar_xs[i + 1])
            ww = (pillar_xs[i + 1] - pillar_xs[i]) - 0.10
            # Skip curb-side front bay for bifold glass entry door!
            if sy > 0 and i == len(pillar_xs) - 2:
                add_box(col, root, "Bus_EntryDoorFrame", (wx, sy, 1.62), (ww, 0.10, 1.72), mat_black)
                add_box(col, root, "Bus_EntryDoorGlass", (wx, sy + 0.02, 1.68), (ww - 0.10, 0.04, 1.48), mat_wind)
                continue
            add_box(col, root, f"Bus_WinFrame_{sy:.1f}_{i}", (wx, sy, 2.04), (ww, 0.09, 0.76), mat_black)
            add_box(col, root, f"Bus_WinGlass_{sy:.1f}_{i}", (wx, sy * 0.99, 2.04), (ww - 0.07, 0.03, 0.68), mat_glass)
            add_box(col, root, f"Bus_WinSash_{sy:.1f}_{i}", (wx, sy * 1.02, 2.16), (ww - 0.05, 0.03, 0.035), mat_black)

    # Rounded White Heat-Reflective Roof Crown + Ribbing + 2 Emergency Roof Hatches
    add_box(col, root, "Bus_RoofBase", (-1.06, 0, 2.82), (6.92, 2.34, 0.24), mat_yellow, bevel=0.08, smooth=True)
    add_box(col, root, "Bus_RoofCrown", (-1.06, 0, 2.98), (6.65, 1.92, 0.18), mat_yellow_roof, bevel=0.07, smooth=True)
    for hx in (-2.5, 0.5):
        add_box(col, root, f"Bus_Hatch_{hx:.1f}", (hx, 0, 3.10), (0.68, 0.68, 0.08), mat_yellow_roof, bevel=0.02)

    # --- 4. AERODYNAMIC FRONT COWL, SLOPED HOOD, GRILLE, WINDSHIELD & "SCHOOL BUS" MARQUEE ---
    # Angled split windshield + center mullion + dual wiper blades + visor brow!
    add_box(col, root, "Bus_WindshieldFrame", (2.36, 0, 2.04), (0.14, 2.32, 0.88), mat_black, rot_deg=(0, -14, 0))
    add_box(col, root, "Bus_WindshieldGlass", (2.40, 0, 2.04), (0.06, 2.16, 0.76), mat_wind, rot_deg=(0, -14, 0))
    add_box(col, root, "Bus_WindCenterPost", (2.44, 0, 2.04), (0.06, 0.07, 0.82), mat_black, rot_deg=(0, -14, 0))
    for wy in (-0.52, 0.52):
        add_box(col, root, f"Bus_Wiper_{wy:.2f}", (2.46, wy, 1.82), (0.03, 0.52, 0.03), mat_black, rot_deg=(12, -14, 0))
    # Front forehead header ("SCHOOL BUS") + 4 alternating red/amber flashing roof lights!
    add_box(col, root, "Bus_Forehead", (2.32, 0, 2.74), (0.28, 2.34, 0.44), mat_yellow, bevel=0.05)
    add_plane(col, root, "Bus_HeaderText", (2.485, 0, 2.74), 1.32, 0.28, mat_hdr, rot_deg=(90, 0, 90))
    for ly, lmat in ((-0.94, mat_red), (-0.76, mat_amber), (0.76, mat_amber), (0.94, mat_red)):
        add_cyl(col, root, f"Bus_Flasher_{ly:.2f}", (2.48, ly, 2.75), 0.075, 0.08, mat_black, rot_deg=(0, 90, 0), verts=18)
        add_cyl(col, root, f"Bus_FlashBulb_{ly:.2f}", (2.51, ly, 2.75), 0.062, 0.05, lmat, rot_deg=(0, 90, 0), verts=16)

    # Sloped fiberglass front engine hood + curved fenders + chrome grille louvers!
    add_box(col, root, "Bus_HoodMain", (3.24, 0, 1.36), (1.76, 1.56, 0.78), mat_yellow, rot_deg=(0, 7, 0), bevel=0.14, smooth=True)
    add_box(col, root, "Bus_HoodLower", (3.12, 0, 0.96), (1.68, 1.54, 0.42), mat_yellow, bevel=0.06)
    # Sculpted curved wheel fenders hugging front tires (X=3.20)
    for sy in (-0.98, 0.98):
        add_box(col, root, f"Bus_FenderTop_{sy:.1f}", (3.26, sy, 1.24), (1.42, 0.48, 0.16), mat_yellow, rot_deg=(0, 5, 0), bevel=0.06, smooth=True)
        add_box(col, root, f"Bus_FenderFront_{sy:.1f}", (3.94, sy, 0.98), (0.22, 0.48, 0.56), mat_yellow, bevel=0.05, smooth=True)
        # Dual Headlight housing + chrome bezel + amber turn lamp!
        add_cyl(col, root, f"Bus_HeadBezel_{sy:.1f}", (4.06, sy, 1.02), 0.125, 0.06, mat_chrome, rot_deg=(0, 90, 0), verts=20)
        add_cyl(col, root, f"Bus_HeadLight_{sy:.1f}", (4.09, sy, 1.02), 0.105, 0.04, mat_head, rot_deg=(0, 90, 0), verts=20)
        add_box(col, root, f"Bus_TurnLamp_{sy:.1f}", (4.06, sy * 1.12, 1.22), (0.06, 0.14, 0.07), mat_amber, bevel=0.015)

    # Recessed Radiator Grille Frame + 7 Chrome Horizontal Louvers + Heavy Front Bumper + Crossing Arm!
    add_box(col, root, "Bus_GrilleRecess", (4.08, 0, 1.12), (0.14, 1.22, 0.62), mat_black, bevel=0.02)
    for gz in range(7):
        add_box(col, root, f"Bus_GrilleBar_{gz}", (4.15, 0, 0.88 + gz * 0.08), (0.04, 1.14, 0.028), mat_chrome, bevel=0.008)
    add_box(col, root, "Bus_FrontBumper", (4.24, 0, 0.58), (0.26, 2.44, 0.30), mat_black, bevel=0.04)
    add_box(col, root, "Bus_RearBumper", (-4.64, 0, 0.58), (0.22, 2.44, 0.28), mat_black, bevel=0.04)
    # Yellow pedestrian crossing-control arm folded neatly along front bumper
    add_box(col, root, "Bus_CrossArm", (4.38, 0.25, 0.60), (0.05, 1.35, 0.06), mat_yellow, bevel=0.015)

    # --- 5. WEST-COAST MIRRORS, CROSSOVER MIRRORS, OCTAGONAL STOP SIGN & TAIL LIGHTS ---
    for sy in (-1, 1):
        add_box(col, root, f"Bus_MirrorArmT_{sy}", (2.48, sy * 1.32, 2.26), (0.04, 0.34, 0.04), mat_chrome)
        add_box(col, root, f"Bus_MirrorArmB_{sy}", (2.48, sy * 1.32, 1.84), (0.04, 0.34, 0.04), mat_chrome)
        add_box(col, root, f"Bus_MirrorHead_{sy}", (2.48, sy * 1.48, 2.05), (0.08, 0.14, 0.44), mat_black, bevel=0.02)
        # Front fender convex crossover mirror on slender chrome tripod!
        add_cyl(col, root, f"Bus_CrossPost_{sy}", (3.82, sy * 1.26, 1.48), 0.014, 0.52, mat_chrome, rot_deg=(sy * -16, 0, 0), verts=10)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.11, location=(3.82, sy * 1.34, 1.72))
        cm = bpy.context.active_object; cm.name = f"Bus_CrossMirror_{sy}"; cm.scale = (0.45, 1.0, 1.0)
        for p in cm.data.polygons: p.use_smooth = True
        cm.data.materials.append(mat_chrome)
        for c in list(cm.users_collection): c.objects.unlink(cm)
        col.objects.link(cm); cm.parent = root

    # Iconic Red Octagonal STOP Paddle on Driver Side (-Y)
    add_box(col, root, "Bus_StopHinge", (1.95, -1.24, 1.66), (0.12, 0.08, 0.24), mat_black)
    add_plane(col, root, "Bus_StopFaceF", (1.98, -1.48, 1.66), 0.48, 0.48, mat_stop, rot_deg=(90, 0, 90))
    add_plane(col, root, "Bus_StopFaceB", (1.94, -1.48, 1.66), 0.48, 0.48, mat_stop, rot_deg=(90, 0, -90))

    # Rear brake/tail lights & side amber marker LEDs
    for ry in (-0.94, 0.94):
        add_cyl(col, root, f"Bus_TailRed1_{ry:.2f}", (-4.59, ry, 1.32), 0.085, 0.04, mat_red, rot_deg=(0, 90, 0), verts=16)
        add_cyl(col, root, f"Bus_TailRed2_{ry:.2f}", (-4.59, ry, 1.08), 0.085, 0.04, mat_amber, rot_deg=(0, 90, 0), verts=16)

    # --- 6. INTERIOR BENCH SEATS + SHOCKED CANONICAL STUDENT PASSENGERS LOOKING OUT! ---
    for r in range(6):
        sx = -3.4 + r * 0.95
        for sy in (-0.68, 0.68):
            add_box(col, root, f"Bus_SeatBase_{r}_{sy:.1f}", (sx, sy, 1.20), (0.48, 0.86, 0.14), mat_seat, bevel=0.03)
            add_box(col, root, f"Bus_SeatBack_{r}_{sy:.1f}", (sx - 0.20, sy, 1.62), (0.12, 0.86, 0.86), mat_seat, bevel=0.04)

    # Place 3 canonical extras seated near the -Y/-X windows staring out in shock as Brian overtakes!
    for cid, sx, sy, rotz in (
        ("student_chloe",  0.40, -0.78, 0.0),
        ("student_liam",  -0.55, -0.78, 0.0),
        ("student_zoe",   -1.50, -0.78, 0.0),
        ("coach_miller",   1.75, -0.66, -90.0),  # bus driver!
    ):
        ch = cc.load_canonical_character(cid, expression="hollowShock" if cid != "coach_miller" else "surprised",
                                         location=(sx, sy, 0.88), rot_z_deg=rotz, scale=0.28, col_name=col.name)
        cc.pose_joint(ch, "hip_L", (-84, 0, 0)); cc.pose_joint(ch, "hip_R", (-84, 0, 0))
        cc.pose_joint(ch, "knee_L", (84, 0, 0)); cc.pose_joint(ch, "knee_R", (84, 0, 0))
        ch["world"].parent = root

    # --- 7. SCULPTED DEEP-TREAD WHEELS (Front X=3.20, Rear Duals X=-2.45) ---
    build_wheel(col, root, "Wheel_FL", (3.20, -1.04, 0.50), dual=False, mat_tire=mat_rubber, mat_rim=mat_rim, mat_chrome=mat_chrome)
    build_wheel(col, root, "Wheel_FR", (3.20,  1.04, 0.50), dual=False, mat_tire=mat_rubber, mat_rim=mat_rim, mat_chrome=mat_chrome)
    build_wheel(col, root, "Wheel_RL", (-2.45, -0.96, 0.50), dual=True, mat_tire=mat_rubber, mat_rim=mat_rim, mat_chrome=mat_chrome)
    build_wheel(col, root, "Wheel_RR", (-2.45,  0.96, 0.50), dual=True, mat_tire=mat_rubber, mat_rim=mat_rim, mat_chrome=mat_chrome)

    # Save permanently to reusable assets/props library!
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[SAVED PERMANENT HERO ASSET] {OUT_BLEND} ({len(col.objects)} objects)")

    # Quick studio preview render on asphalt ground to visually inspect!
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("BusPrevAsphalt", "asphalt_02", uv_scale=(10, 10), roughness_mult=0.82))
    ed.add_sun_light("PrevSun", (46, 18, -38), energy=4.5, angle_deg=1.2)
    ed.setup_render_gpu(engine="CYCLES", width=1280, height=720, samples=26, exposure=0.05, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    ed.create_camera("Cam_BusPrev", (7.8, -6.2, 2.05), (0.3, 0.0, 1.48), lens=36.0, dof_fstop=4.0, dof_dist=9.8)
    PREV_IMG.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(PREV_IMG)
    bpy.ops.render.render(write_still=True)
    print(f"[BUS PREVIEW SAVED] {PREV_IMG}")


if __name__ == "__main__":
    build_school_bus_hero()
