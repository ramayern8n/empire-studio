"""Empire Cinema 2.5 — Build & Save Permanent Photorealistic Set:
`empire-studio-blender/sets/apartment_hallway.blend` (Collection: `Set_ApartmentHallway`)

Matches `hook-3.mp4` faithfully with Cinema 2.5 photorealistic materials:
- Bright white plaster apartment hallway (`beige_wall_001`) + scuffed concrete floor (`concrete_floor_02`)
- Brushed aluminum diamond-plate metal staircase & tubular handrail on left-rear
- Stacked Sculta taped cardboard boxes (`prop_cardboard_box.glb`) + brown woven doormat
- Physical doorway cutout with beveled wood casing + separate pivoted `Hallway_WhiteDoor`
- Exposed red-brick NYC loft kitchen (`red_brick_03`) + warm honey-oak wood floor (`oak_wood_planks`)
- Stainless-steel fridge, cabinets, countertop, warm tungsten pendant, & rattling `Kitchen_FramedArt`
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "speed_door_slam"
TEX_DIR = PROJ_DIR / "textures"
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


def add_box(name, size, loc, col, mat=None, rot_deg=(0, 0, 0), bevel_w=0.0, parent=None):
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
    link_to(ob, col)
    if parent:
        ob.parent = parent
    return ob


def add_cyl(name, radius, depth, loc, col, mat=None, rot_deg=(0, 0, 0), segs=20, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    link_to(ob, col)
    if parent:
        ob.parent = parent
    return ob


def add_plane(name, size_xy, loc, col, mat=None, rot_deg=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size_xy[0], size_xy[1], 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    link_to(ob, col)
    if parent:
        ob.parent = parent
    return ob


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


def make_image_mat(name, img_path: Path, roughness=0.42, emit_strength=0.0):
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
    return mat


def build_apartment_hallway():
    print("[Set] Building apartment_hallway.blend ...")
    ed.clear_scene()
    col = make_col("Set_ApartmentHallway")

    # ==========================================================================
    # POLY HAVEN 2K PBR MATERIALS (ZERO flat plastic walls!)
    # ==========================================================================
    m_hall_wall = ed.make_polyhaven_pbr_mat(
        "Hall_WhitePlaster", "beige_wall_001", uv_scale=(2.4, 2.0), roughness_mult=0.95, normal_strength=0.45,
        tint=(0.88, 0.87, 0.84, 1.0),
    )
    m_hall_floor = ed.make_polyhaven_pbr_mat(
        "Hall_ConcreteFloor", "concrete_floor_02", uv_scale=(2.2, 3.2), roughness_mult=0.92, normal_strength=0.65,
        tint=(0.76, 0.74, 0.70, 1.0),
    )
    m_apt_brick = ed.make_polyhaven_pbr_mat(
        "Apt_RedBrick", "red_brick_03", uv_scale=(3.4, 2.2), roughness_mult=0.95, normal_strength=0.95,
    )
    m_apt_wood = ed.make_polyhaven_pbr_mat(
        "Apt_OakFloor", "oak_wood_planks", uv_scale=(3.0, 3.6), roughness_mult=0.72, normal_strength=0.60,
        tint=(0.78, 0.56, 0.36, 1.0),
    )
    m_trim_white = make_solid_mat("Hall_TrimWhite", "#eae8e2", roughness=0.38, coat=0.15)
    m_door_white = make_solid_mat("Hall_DoorWhite", "#eceae4", roughness=0.40, coat=0.18)
    m_door_recess = make_solid_mat("Hall_DoorRecess", "#e2dfd8", roughness=0.44)
    m_ceil = make_solid_mat("Hall_Ceiling", "#efeee9", roughness=0.86)
    m_brass = make_solid_mat("Hall_Brass", "#d4a644", roughness=0.22, metallic=0.92)
    m_alum = make_solid_mat("Hall_StairAluminum", "#9da4ae", roughness=0.28, metallic=0.88)
    m_stair_dark = make_solid_mat("Hall_StairRail", "#2a2d33", roughness=0.38, metallic=0.72)
    m_mat_brown = make_solid_mat("Hall_Doormat", "#7a5330", roughness=0.96)
    m_stainless = make_solid_mat("Apt_StainlessSteel", "#b8bec6", roughness=0.24, metallic=0.92)
    m_cab_wood = make_solid_mat("Apt_CabinetWood", "#8a5a32", roughness=0.44, coat=0.12)
    m_counter = make_solid_mat("Apt_CounterTop", "#d9d4cb", roughness=0.30, coat=0.20)
    m_frame_wood = make_solid_mat("Apt_FrameWood", "#5a381e", roughness=0.45)
    m_dark_acc = make_solid_mat("Apt_DarkAccent", "#1c1e22", roughness=0.40, metallic=0.25)
    m_led_cool = make_solid_mat("Hall_LEDWarmWhite", "#fff8eb", roughness=0.15, emit_strength=6.5)
    m_led_warm = make_solid_mat("Apt_PendantWarm", "#ffcf8c", roughness=0.15, emit_strength=8.5)
    m_art_mat = make_image_mat("Apt_FramedArtTex", TEX_DIR / "kitchen_art_frame.png", roughness=0.48)

    # ==========================================================================
    # 1. WHITE APARTMENT HALLWAY (Y = -4.60 .. -0.09, X = -1.25 .. +1.25)
    # ==========================================================================
    # Floor & Ceiling (separated cleanly at Y=-0.09 from apartment floor at Y=+0.09 -> ZERO overlap!)
    add_box("Hall_Floor", (2.54, 4.60, 0.12), (0.0, -2.35, -0.06), col, m_hall_floor)
    add_box("Hall_Threshold", (1.16, 0.18, 0.016), (0.0, 0.0, 0.008), col, m_cab_wood, bevel_w=0.004)
    add_box("Hall_Ceiling", (2.70, 4.80, 0.14), (0.0, -2.35, 2.97), col, m_ceil)

    # Left & Right Hallway Walls (thick 0.16m)
    add_box("Hall_WallLeft", (0.16, 4.76, 2.94), (-1.33, -2.35, 1.47), col, m_hall_wall)
    add_box("Hall_WallRight", (0.16, 4.76, 2.94), (1.33, -2.35, 1.47), col, m_hall_wall)
    add_box("Hall_WallBack", (2.74, 0.16, 2.94), (0.0, -4.68, 1.47), col, m_hall_wall)

    # Baseboards (offset cleanly 1.5 cm inward from walls!)
    add_box("Hall_BaseLeft", (0.025, 4.50, 0.13), (-1.235, -2.35, 0.065), col, m_trim_white, bevel_w=0.004)
    add_box("Hall_BaseRight", (0.025, 4.50, 0.13), (1.235, -2.35, 0.065), col, m_trim_white, bevel_w=0.004)
    add_box("Hall_BaseBack", (2.46, 0.025, 0.13), (0.0, -4.585, 0.065), col, m_trim_white, bevel_w=0.004)

    # Neighbor closed white door on rear wall (matches hook-3.mp4 tile 19-20!)
    add_box("Hall_RearDoorFrame", (0.98, 0.04, 2.22), (0.58, -4.58, 1.11), col, m_trim_white, bevel_w=0.005)
    add_box("Hall_RearDoorSlab", (0.86, 0.04, 2.14), (0.58, -4.555, 1.07), col, m_door_white, bevel_w=0.005)
    add_cyl("Hall_RearDoorKnob", 0.035, 0.06, (0.24, -4.51, 1.00), col, m_brass, rot_deg=(90, 0, 0))
    add_box("Hall_RearDoorPlaque", (0.12, 0.012, 0.07), (0.58, -4.528, 1.56), col, m_brass, bevel_w=0.003)

    # Brown woven doormat in front of doorway (offset cleanly Z=0.008 -> ZERO Z-fighting!)
    add_box("Hall_Doormat", (0.86, 0.56, 0.016), (0.04, -0.78, 0.008), col, m_mat_brown, bevel_w=0.004)

    # ==========================================================================
    # 2. METAL STAIRCASE ON LEFT-REAR (exact match to Speed's stairs in hook-3!)
    # ==========================================================================
    stair_root = bpy.data.objects.new("Hall_MetalStairs", None)
    link_to(stair_root, col)
    num_steps = 8
    step_w = 1.12
    step_d = 0.28
    step_h = 0.20
    y_start = -2.15
    for i in range(num_steps):
        sy = y_start - i * step_d
        sz = (i + 1) * step_h
        # Brushed aluminum tread + grip strips
        add_box(f"Stair_Tread_{i}", (step_w, step_d + 0.02, 0.032), (-0.68, sy, sz - 0.016), col, m_alum, bevel_w=0.004, parent=stair_root)
        add_box(f"Stair_Riser_{i}", (step_w, 0.022, step_h), (-0.68, sy + step_d * 0.5 - 0.01, sz - step_h * 0.5), col, m_stair_dark, parent=stair_root)
        # Anti-slip ridges on each aluminum step
        for r_idx in (-0.07, 0.0, 0.07):
            add_box(f"Stair_Grip_{i}_{r_idx:.2f}", (step_w - 0.08, 0.012, 0.006), (-0.68, sy + r_idx, sz + 0.003), col, m_stair_dark, parent=stair_root)
    # Side steel stringer beam
    add_box("Stair_Stringer", (0.06, 2.55, 0.22), (-0.11, -3.15, 0.72), col, m_stair_dark, rot_deg=(-35.5, 0, 0), bevel_w=0.005, parent=stair_root)
    # Handrail + balusters
    add_cyl("Stair_Handrail", 0.024, 2.55, (-0.10, -3.15, 1.56), col, m_stair_dark, rot_deg=(54.5, 0, 0), parent=stair_root)
    for b_i in (0, 2, 4, 6):
        by = y_start - b_i * step_d
        bz = (b_i + 1) * step_h
        add_cyl(f"Stair_Post_{b_i}", 0.018, 0.90, (-0.10, by, bz + 0.45), col, m_stair_dark, parent=stair_root)

    # ==========================================================================
    # 3. DOORWAY PARTITION WALL (PHYSICAL CUTOUT — ZERO Z-FIGHTING!)
    # Opening: X = -0.56 .. +0.56 (1.12m wide), Z = 0.0 .. 2.26m tall
    # ==========================================================================
    add_box("DoorWall_Left", (0.72, 0.18, 2.94), (-0.92, 0.0, 1.47), col, m_hall_wall)
    add_box("DoorWall_Right", (0.72, 0.18, 2.94), (0.92, 0.0, 1.47), col, m_hall_wall)
    add_box("DoorWall_Header", (1.12, 0.18, 0.68), (0.0, 0.0, 2.60), col, m_hall_wall)

    # Crisp Door Frame Jambs & Architrave Trim (Hallway -Y and Apartment +Y)
    add_box("DoorJamb_L", (0.04, 0.21, 2.26), (-0.56, 0.0, 1.13), col, m_trim_white, bevel_w=0.004)
    add_box("DoorJamb_R", (0.04, 0.21, 2.26), (0.56, 0.0, 1.13), col, m_trim_white, bevel_w=0.004)
    add_box("DoorJamb_T", (1.16, 0.21, 0.045), (0.0, 0.0, 2.26), col, m_trim_white, bevel_w=0.004)
    for side_y in (-0.105, 0.105):
        tag = "F" if side_y < 0 else "B"
        add_box(f"DoorTrim_L_{tag}", (0.09, 0.022, 2.34), (-0.60, side_y, 1.17), col, m_trim_white, bevel_w=0.004)
        add_box(f"DoorTrim_R_{tag}", (0.09, 0.022, 2.34), (0.60, side_y, 1.17), col, m_trim_white, bevel_w=0.004)
        add_box(f"DoorTrim_T_{tag}", (1.30, 0.022, 0.095), (0.0, side_y, 2.31), col, m_trim_white, bevel_w=0.004)

    # Light switch plate on right hallway wall
    add_box("Hall_SwitchPlate", (0.015, 0.08, 0.12), (1.24, -0.45, 1.24), col, m_trim_white, bevel_w=0.003)
    add_box("Hall_SwitchToggle", (0.024, 0.018, 0.032), (1.232, -0.45, 1.24), col, m_trim_white, rot_deg=(0, 16, 0))

    # ==========================================================================
    # 4. ANIMATABLE WHITE APARTMENT DOOR (Pivoted at left hinge (-0.54, -0.09, 0))
    # rot_z = 0 -> CLOSED across doorway; rot_z = -84 deg -> OPEN into hallway!
    # ==========================================================================
    white_door = bpy.data.objects.new("Hallway_WhiteDoor", None)
    white_door.location = Vector((-0.54, -0.09, 0.0))
    link_to(white_door, col)
    add_box("WhiteDoor_Slab", (1.08, 0.048, 2.22), (0.54, 0.0, 1.11), col, m_door_white, bevel_w=0.005, parent=white_door)
    # Recessed decorative panels (offset cleanly +-0.026 so zero Z-fighting!)
    for sy in (-0.026, 0.026):
        s_tag = "F" if sy < 0 else "B"
        add_box(f"WhiteDoor_PanTop_{s_tag}", (0.76, 0.010, 0.84), (0.54, sy, 1.56), col, m_door_recess, bevel_w=0.003, parent=white_door)
        add_box(f"WhiteDoor_PanBot_{s_tag}", (0.76, 0.010, 0.72), (0.54, sy, 0.60), col, m_door_recess, bevel_w=0.003, parent=white_door)
    # Brass doorknob & deadbolt on BOTH faces (matching hook-3.mp4 tile 4!)
    add_cyl("WhiteDoor_KnobStem", 0.014, 0.16, (0.96, 0.0, 0.98), col, m_brass, rot_deg=(90, 0, 0), parent=white_door)
    add_cyl("WhiteDoor_KnobF", 0.034, 0.032, (0.96, -0.075, 0.98), col, m_brass, rot_deg=(90, 0, 0), parent=white_door)
    add_cyl("WhiteDoor_KnobB", 0.034, 0.032, (0.96, 0.075, 0.98), col, m_brass, rot_deg=(90, 0, 0), parent=white_door)
    add_cyl("WhiteDoor_DeadboltF", 0.032, 0.028, (0.96, -0.036, 1.14), col, m_brass, rot_deg=(90, 0, 0), parent=white_door)
    add_cyl("WhiteDoor_DeadboltB", 0.032, 0.028, (0.96, 0.036, 1.14), col, m_brass, rot_deg=(90, 0, 0), parent=white_door)
    # Default resting pose = open into hallway matching hook-3.mp4!
    white_door.rotation_euler = Euler((0.0, 0.0, math.radians(-82.0)), "XYZ")

    # ==========================================================================
    # 5. STACKED SCULTA CARDBOARD BOXES IN HALLWAY (right side, ready to fly!)
    # ==========================================================================
    sp.load_prop("prop_cardboard_box", col, location=(0.94, -0.92, 0.0), rot_z_deg=12.0, scale=1.05, instance_name="Hallway_Box_1")
    sp.load_prop("prop_cardboard_box", col, location=(0.96, -1.42, 0.0), rot_z_deg=-6.0, scale=0.96, instance_name="Hallway_Box_2")
    sp.load_prop("prop_cardboard_box", col, location=(0.93, -0.95, 0.36), rot_z_deg=-18.0, scale=0.84, instance_name="Hallway_Box_3")

    # ==========================================================================
    # 6. EXPOSED RED-BRICK NYC APARTMENT KITCHEN (Y = +0.09 .. +5.80)
    # ==========================================================================
    add_box("Apt_Floor", (4.90, 5.80, 0.12), (0.0, 2.98, -0.06), col, m_apt_wood)
    add_box("Apt_Ceiling", (5.00, 5.90, 0.14), (0.0, 2.98, 2.97), col, m_ceil)
    # Iconic exposed red-brick back wall!
    add_box("Apt_BrickBackWall", (5.00, 0.18, 3.00), (0.0, 5.82, 1.48), col, m_apt_brick)
    # Side walls of apartment
    add_box("Apt_WallLeft", (0.18, 5.90, 3.00), (-2.48, 2.95, 1.48), col, m_hall_wall)
    add_box("Apt_WallRight", (0.18, 5.90, 3.00), (2.48, 2.95, 1.48), col, m_hall_wall)
    # Wing walls flanking doorway inside apartment
    add_box("Apt_FrontLeftWing", (1.26, 0.18, 2.94), (-1.88, 0.0, 1.47), col, m_hall_wall)
    add_box("Apt_FrontRightWing", (1.26, 0.18, 2.94), (1.88, 0.0, 1.47), col, m_hall_wall)

    # Stainless-steel double-door refrigerator on back-left (visible in hook-3.mp4!)
    add_box("Apt_FridgeBody", (0.86, 0.76, 1.92), (-1.08, 5.26, 0.96), col, m_stainless, bevel_w=0.015)
    add_box("Apt_FridgeSplit", (0.88, 0.02, 0.02), (-1.08, 4.88, 1.32), col, m_dark_acc)
    add_cyl("Apt_FridgeHandleT", 0.016, 0.44, (-0.76, 4.85, 1.56), col, m_alum)
    add_cyl("Apt_FridgeHandleB", 0.016, 0.48, (-0.76, 4.85, 0.96), col, m_alum)

    # Kitchen lower counter, cabinets & upper shelf along brick wall
    add_box("Apt_CounterBase", (1.68, 0.64, 0.88), (0.28, 5.36, 0.44), col, m_cab_wood, bevel_w=0.008)
    add_box("Apt_CounterTop", (1.74, 0.70, 0.055), (0.28, 5.34, 0.905), col, m_counter, bevel_w=0.008)
    add_box("Apt_UpperCab", (1.10, 0.38, 0.72), (-0.06, 5.50, 2.08), col, m_cab_wood, bevel_w=0.008)
    # Microwave & coffee maker silhouette on counter
    add_box("Apt_Microwave", (0.50, 0.34, 0.30), (-0.18, 5.34, 1.08), col, m_dark_acc, bevel_w=0.008)
    add_box("Apt_MicroGlass", (0.32, 0.012, 0.20), (-0.23, 5.168, 1.08), col, m_alum)
    add_box("Apt_CoffeeMaker", (0.22, 0.24, 0.34), (0.52, 5.36, 1.10), col, m_dark_acc, bevel_w=0.008)

    # Small kitchen side table on right (out of CaseOh's central running lane X=-0.5..+0.5!)
    add_box("Apt_SideConsole", (0.44, 1.15, 0.82), (2.10, 3.60, 0.41), col, m_cab_wood, bevel_w=0.008)

    # Animatable Framed Art on red brick wall (matches hook-3.mp4 tile 1 & 4 — rattles in S2!)
    art_root = bpy.data.objects.new("Kitchen_FramedArt", None)
    art_root.location = Vector((0.82, 5.71, 1.92))
    link_to(art_root, col)
    add_box("Art_Frame", (0.44, 0.036, 0.54), (0.0, 0.0, 0.0), col, m_frame_wood, bevel_w=0.006, parent=art_root)
    add_plane("Art_Canvas", (0.37, 0.47), (0.0, -0.022, 0.0), col, m_art_mat, rot_deg=(90, 0, 0), parent=art_root)

    # Ceiling light fixtures (visual practicals)
    add_box("Hall_LightFix1", (0.46, 0.46, 0.04), (0.0, -0.95, 2.88), col, m_led_cool, bevel_w=0.006)
    add_box("Hall_LightFix2", (0.46, 0.46, 0.04), (0.0, -3.10, 2.88), col, m_led_cool, bevel_w=0.006)
    add_cyl("Apt_PendantCord", 0.010, 0.55, (0.0, 3.20, 2.62), col, m_dark_acc)
    add_cyl("Apt_PendantShade", 0.24, 0.16, (0.0, 3.20, 2.34), col, m_dark_acc)
    add_cyl("Apt_PendantBulb", 0.08, 0.08, (0.0, 3.20, 2.26), col, m_led_warm)

    # ==========================================================================
    # 7. CINEMA LIGHTING & INTERIOR HDRI
    # ==========================================================================
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.35, rot_z_deg=25.0, bg_visible=False)

    def add_area(name, loc, target, energy, color, size_x, size_y):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.color = color
        ld.shape = "RECTANGLE"
        ld.size = size_x
        ld.size_y = size_y
        lo = bpy.data.objects.new(name, ld)
        link_to(lo, col)
        lo.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lo

    # Crisp bright apartment hallway overhead lights (matching hook-3.mp4 bright white hall)
    add_area("Light_HallKeyFront", (0.0, -1.05, 2.74), (0.0, -0.45, 0.80), 220.0, (1.0, 0.98, 0.94), 0.9, 1.2)
    add_area("Light_HallStairs", (-0.15, -3.05, 2.72), (-0.30, -2.50, 0.90), 175.0, (0.96, 0.98, 1.0), 0.9, 1.2)
    add_area("Light_HallSoftFill", (0.20, -2.05, 1.65), (0.0, -0.20, 1.25), 55.0, (0.94, 0.97, 1.0), 1.0, 1.0)
    # Warm inviting golden apartment kitchen lights (rich warm contrast on exposed red brick!)
    add_area("Light_AptWarmMain", (0.0, 3.10, 2.20), (0.0, 3.60, 0.80), 290.0, (1.0, 0.86, 0.66), 1.4, 1.4)
    add_area("Light_AptBrickWash", (0.0, 4.45, 2.55), (0.0, 5.70, 1.40), 150.0, (1.0, 0.82, 0.60), 1.6, 0.8)
    add_area("Light_AptWindowBounce", (2.15, 2.40, 1.65), (-0.40, 2.20, 1.00), 120.0, (0.86, 0.93, 1.0), 1.2, 1.6)

    # Pack all textures cleanly so apartment_hallway.blend is 100% self-contained!
    bpy.ops.file.pack_all()
    out_blend = ed.SETS_DIR / "apartment_hallway.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[Set] Saved permanent set: {out_blend} ({out_blend.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    build_apartment_hallway()
