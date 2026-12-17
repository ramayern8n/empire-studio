"""Build permanent reusable Breakaway Livestock Trailer asset (assets/props/livestock_trailer.blend).
Modeled for photorealistic sunny ranch / pasture scenes:
- Cream-white ribbed painted steel body with subtle lower dust/weathering & metallic sheen
- Upper horizontal cattle ventilation slots, black latch/hinges, red/amber corner tail lights
- Dual heavy rubber tires, alloy rims, curved fenders, steel chassis & wooden plank floor
- Golden hay bedding inside + dark interior shadow baffle + eerie glowing white eyes (`Trailer_GlowingEyes`)
- 6 separate breakaway rigid groups (`Trailer_Wall_L`, `Trailer_Wall_R`, `Trailer_Roof`, `Trailer_Front`,
  `Trailer_Door_Pivot`, `Trailer_Chassis`) + burst hay/dust debris pack so the giant cow can SMASH it apart!

Coordinate convention:
- Back door faces -Y (towards camera & Brian).
- Ground level = Z = 0.0.
- Roof top sits cleanly at Z = 2.38m (exact landing surface for Brian!).
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def smooth_mesh(obj):
    if obj.type == "MESH" and obj.data and len(obj.data.polygons) > 0:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))


def add_box(name, loc, dim, mat, col, parent, bevel=0.008, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = dim
    o.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel > 0:
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    smooth_mesh(o)
    if mat:
        o.data.materials.append(mat)
    link_only(o, col)
    o.parent = parent
    return o


def make_painted_steel_mat(name: str):
    """Cream-white painted ranch trailer steel with subtle bottom rural dirt & micro paint texture."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Subtle grime noise
    n_grime = nt.nodes.new("ShaderNodeTexNoise")
    n_grime.inputs["Scale"].default_value = 3.8
    n_grime.inputs["Detail"].default_value = 6.0
    n_grime.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_grime.inputs["Vector"])

    # Warm cream steel mixed with subtle dust near lower edges
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (0.76, 0.72, 0.64, 1.0)  # Clean warm cream-white steel
    mix_col.inputs["B"].default_value = (0.42, 0.37, 0.29, 1.0)  # Rural dust/weathering
    ramp_g = nt.nodes.new("ShaderNodeValToRGB")
    ramp_g.color_ramp.elements[0].position = 0.38
    ramp_g.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_g.color_ramp.elements[1].position = 0.78
    ramp_g.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1.0)
    nt.links.new(n_grime.outputs["Fac"], ramp_g.inputs["Fac"])
    nt.links.new(ramp_g.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Micro paint roughness variation
    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.25
    ramp_r.color_ramp.elements[0].color = (0.26, 0.26, 0.26, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.75
    ramp_r.color_ramp.elements[1].color = (0.46, 0.46, 0.46, 1.0)
    nt.links.new(n_grime.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = 0.35
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.30
        bsdf.inputs["Coat Roughness"].default_value = 0.22

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(n_grime.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_dark_steel_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.042, 0.045, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.75
    bsdf.inputs["Roughness"].default_value = 0.42
    return mat


def make_rubber_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.028, 0.028, 0.030, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    return mat


def make_alloy_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.62, 0.64, 0.66, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.28
    return mat


def make_emissive_mat(name: str, color_rgba, strength: float):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color_rgba
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_hay_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.36, 0.25, 0.08, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.68, 0.52, 0.16, 1.0)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    return mat


def make_dark_interior_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.014, 0.013, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    return mat


def build_livestock_trailer():
    ed.clear_scene()
    col = bpy.data.collections.new("LivestockTrailer")
    bpy.context.scene.collection.children.link(col)

    root = bpy.data.objects.new("Trailer_Root", None)
    link_only(root, col)

    steel_m = make_painted_steel_mat("Trailer_PaintedSteel")
    dark_m = make_dark_steel_mat("Trailer_DarkSteel")
    rubber_m = make_rubber_mat("Trailer_TireRubber")
    alloy_m = make_alloy_mat("Trailer_RimAlloy")
    wood_m = ed.make_polyhaven_pbr_mat("Trailer_WoodFloor", "oak_wood_planks", uv_scale=(2.0, 2.0), roughness_mult=1.1, normal_strength=0.8)
    hay_m = make_hay_mat("Trailer_HayStraw")
    dark_in_m = make_dark_interior_mat("Trailer_DarkInterior")
    red_led = make_emissive_mat("Trailer_TailRed", (0.95, 0.04, 0.02, 1.0), 3.5)
    amber_led = make_emissive_mat("Trailer_TailAmber", (1.0, 0.42, 0.02, 1.0), 3.0)
    eye_glow = make_emissive_mat("Trailer_EyeGlow", (1.0, 0.98, 0.92, 1.0), 16.0)

    # Dimensions: W=2.24m (-1.12..+1.12), L=3.60m (back=-1.80, front=+1.80), floor_z=0.46, roof_z=2.36
    W = 2.24
    L = 3.60
    floor_z = 0.46
    wall_h = 1.86
    roof_z = floor_z + wall_h  # 2.32m; roof thickness 0.06 -> top at 2.38m!
    half_w = W * 0.5
    half_l = L * 0.5

    # ==================== 1. CHASSIS, WHEELS, FLOOR & HAY ====================
    chassis = bpy.data.objects.new("Trailer_Chassis", None)
    link_only(chassis, col)
    chassis.parent = root

    # Heavy black steel perimeter chassis frame & rear bumper
    add_box("Chassis_BeamL", (-half_w + 0.06, 0, floor_z - 0.09), (0.10, L + 0.06, 0.14), dark_m, col, chassis)
    add_box("Chassis_BeamR", (half_w - 0.06, 0, floor_z - 0.09), (0.10, L + 0.06, 0.14), dark_m, col, chassis)
    add_box("Chassis_RearBumper", (0, -half_l - 0.04, floor_z - 0.10), (W + 0.08, 0.12, 0.14), dark_m, col, chassis)
    add_box("Chassis_FrontBumper", (0, half_l + 0.02, floor_z - 0.10), (W + 0.04, 0.12, 0.14), dark_m, col, chassis)

    # Front A-frame hitch tongue extending along +Y
    add_box("Chassis_HitchL", (-0.42, half_l + 0.65, floor_z - 0.10), (0.09, 1.45, 0.10), dark_m, col, chassis, rot=(0, 0, 22))
    add_box("Chassis_HitchR", (0.42, half_l + 0.65, floor_z - 0.10), (0.09, 1.45, 0.10), dark_m, col, chassis, rot=(0, 0, -22))
    add_box("Chassis_Jack", (0.0, half_l + 1.12, 0.24), (0.08, 0.08, 0.52), dark_m, col, chassis)

    # Red & amber corner taillights on rear bumper (just like reference cut_grid.png!)
    for side in (-1, 1):
        add_box(f"TailLight_Red_{side}", (side * (half_w - 0.16), -half_l - 0.105, floor_z - 0.10), (0.14, 0.03, 0.075), red_led, col, chassis, bevel=0.004)
        add_box(f"TailLight_Amb_{side}", (side * (half_w - 0.34), -half_l - 0.105, floor_z - 0.10), (0.10, 0.03, 0.075), amber_led, col, chassis, bevel=0.004)

    # Wooden plank floor inside trailer
    add_box("Floor_Planks", (0, 0, floor_z - 0.02), (W - 0.06, L - 0.06, 0.055), wood_m, col, chassis, bevel=0.004)

    # Dual tandem ranch wheels (4 heavy tires on left & right sides, touching Z = 0.0!)
    wheel_r = 0.37
    for side in (-1, 1):
        # Tandem fender arch
        add_box(f"Fender_Top_{side}", (side * (half_w + 0.12), 0.15, wheel_r * 2.0 + 0.06), (0.26, 1.80, 0.05), steel_m, col, chassis)
        add_box(f"Fender_F_{side}", (side * (half_w + 0.12), 1.12, wheel_r * 1.55), (0.26, 0.05, 0.44), steel_m, col, chassis, rot=(-32, 0, 0))
        add_box(f"Fender_B_{side}", (side * (half_w + 0.12), -0.82, wheel_r * 1.55), (0.26, 0.05, 0.44), steel_m, col, chassis, rot=(32, 0, 0))
        for wy in (-0.30, 0.60):
            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=wheel_r, depth=0.22,
                                                 location=(side * (half_w + 0.10), wy, wheel_r),
                                                 rotation=(0, math.radians(90), 0))
            tire = bpy.context.active_object
            tire.name = f"Tire_{side}_{wy:.1f}"
            bv = tire.modifiers.new("Bevel", "BEVEL")
            bv.width = 0.035
            bv.segments = 3
            smooth_mesh(tire)
            tire.data.materials.append(rubber_m)
            link_only(tire, col)
            tire.parent = chassis

            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=wheel_r * 0.56, depth=0.235,
                                                 location=(side * (half_w + 0.10), wy, wheel_r),
                                                 rotation=(0, math.radians(90), 0))
            rim = bpy.context.active_object
            rim.name = f"Rim_{side}_{wy:.1f}"
            smooth_mesh(rim)
            rim.data.materials.append(alloy_m)
            link_only(rim, col)
            rim.parent = chassis

    # Golden hay bedding scattered on trailer floor
    rng = random.Random(77)
    hay_grp = bpy.data.objects.new("Trailer_HayBedding", None)
    link_only(hay_grp, col)
    hay_grp.parent = chassis
    for i in range(65):
        hx = rng.uniform(-half_w + 0.18, half_w - 0.18)
        hy = rng.uniform(-half_l + 0.16, half_l - 0.25)
        hz = floor_z + 0.015 + rng.uniform(0.0, 0.025)
        hlen = rng.uniform(0.22, 0.52)
        add_box(f"Hay_{i:02d}", (hx, hy, hz), (0.022, hlen, 0.012), hay_m, col, hay_grp, bevel=0.0,
                rot=(rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(0, 180)))

    # ==================== 2. BREAKAWAY LEFT & RIGHT SIDE WALLS (WITH VENT SLOTS!) ====================
    for side, wname in ((-1, "Trailer_Wall_R"), (1, "Trailer_Wall_L")):
        wall = bpy.data.objects.new(wname, None)
        link_only(wall, col)
        wall.parent = root
        wall.location = Vector((side * (half_w - 0.035), 0.0, floor_z + wall_h * 0.5))

        # Lower solid ribbed steel wall (bottom 62% of wall height)
        add_box(f"{wname}_Lower", (0, 0, -wall_h * 0.19), (0.065, L, wall_h * 0.62), steel_m, col, wall)
        # Upper horizontal divider strips creating 2 crisp rows of realistic cattle ventilation slots!
        add_box(f"{wname}_MidBar", (0, 0, wall_h * 0.23), (0.065, L, 0.16), steel_m, col, wall)
        add_box(f"{wname}_TopBar", (0, 0, wall_h * 0.45), (0.065, L, 0.18), steel_m, col, wall)
        # Vertical structural steel ribs (5 ribs dividing the ventilation slots cleanly!)
        for ry in (-half_l + 0.05, -0.90, 0.0, 0.90, half_l - 0.05):
            add_box(f"{wname}_Rib_{ry:.1f}", (side * 0.015, ry, 0.0), (0.09, 0.10, wall_h), steel_m, col, wall, bevel=0.006)
        # Dark interior wall backing behind lower half so inside stays deeply shadowed
        add_box(f"{wname}_InnerShade", (-side * 0.038, 0, -wall_h * 0.19), (0.012, L - 0.08, wall_h * 0.60), dark_in_m, col, wall, bevel=0.0)

    # ==================== 3. BREAKAWAY FRONT WALL ====================
    front = bpy.data.objects.new("Trailer_Front", None)
    link_only(front, col)
    front.parent = root
    front.location = Vector((0.0, half_l - 0.035, floor_z + wall_h * 0.5))
    add_box("Trailer_FrontPanel", (0, 0, 0), (W, 0.07, wall_h), steel_m, col, front)
    add_box("Trailer_FrontInnerDark", (0, -0.042, 0), (W - 0.12, 0.015, wall_h - 0.08), dark_in_m, col, front, bevel=0.0)

    # ==================== 4. BREAKAWAY ROOF (BRIAN'S LANDING PLATFORM AT Z = 2.38!) ====================
    roof = bpy.data.objects.new("Trailer_Roof", None)
    link_only(roof, col)
    roof.parent = root
    roof.location = Vector((0.0, 0.0, roof_z + 0.03))
    add_box("Trailer_RoofPlate", (0, 0, 0), (W + 0.06, L + 0.06, 0.06), steel_m, col, roof)
    # Dark trim rail along roof perimeter (exact visual match to reference!)
    add_box("Roof_TrimRear", (0, -half_l - 0.01, 0.04), (W + 0.06, 0.06, 0.04), dark_m, col, roof, bevel=0.005)
    add_box("Roof_TrimFront", (0, half_l + 0.01, 0.04), (W + 0.06, 0.06, 0.04), dark_m, col, roof, bevel=0.005)
    # Subtle transverse roof ribs
    for ry in (-1.2, -0.4, 0.4, 1.2):
        add_box(f"Roof_Rib_{ry:.1f}", (0, ry, 0.032), (W - 0.04, 0.06, 0.025), steel_m, col, roof, bevel=0.004)
    # Dark ceiling underside so interior stays pitch-black for glowing eyes!
    add_box("Trailer_CeilingDark", (0, 0, -0.038), (W - 0.12, L - 0.12, 0.012), dark_in_m, col, roof, bevel=0.0)

    # ==================== 5. HINGED REAR DOOR (OPENS WIDE OUTWARD FROM RIGHT HINGE!) ====================
    # Right side looking at back (-Y) is +X (viewer's right, matching cut_grid.png tile 16!).
    door_pivot = bpy.data.objects.new("Trailer_Door_Pivot", None)
    link_only(door_pivot, col)
    door_pivot.parent = root
    door_pivot.location = Vector((half_w - 0.04, -half_l, floor_z + wall_h * 0.5))

    door_w = W - 0.12
    # Main rear door panel (extends from hinge at 0 to -door_w along X)
    add_box("Door_LowerPanel", (-door_w * 0.5, 0, -wall_h * 0.18), (door_w, 0.065, wall_h * 0.62), steel_m, col, door_pivot)
    add_box("Door_MidBar", (-door_w * 0.5, 0, wall_h * 0.23), (door_w, 0.065, 0.16), steel_m, col, door_pivot)
    add_box("Door_TopBar", (-door_w * 0.5, 0, wall_h * 0.44), (door_w, 0.065, 0.20), steel_m, col, door_pivot)
    # Vertical door stiles (left edge, center brace, right hinge stile)
    for dx in (-door_w + 0.05, -door_w * 0.5, -0.04):
        add_box(f"Door_Stile_{dx:.2f}", (dx, -0.012, 0), (0.09, 0.085, wall_h - 0.02), steel_m, col, door_pivot)
    # Black steel locking bar & latch handle on left side of door!
    add_box("Door_LatchHandle", (-door_w + 0.22, -0.065, -0.14), (0.32, 0.045, 0.055), dark_m, col, door_pivot, bevel=0.005)
    add_box("Door_LockPlate", (-door_w + 0.08, -0.052, -0.14), (0.14, 0.03, 0.16), dark_m, col, door_pivot, bevel=0.004)
    # Hinges on right edge
    for hz in (-0.65, 0.0, 0.65):
        add_box(f"Door_Hinge_{hz:.1f}", (0.02, -0.04, hz), (0.09, 0.06, 0.10), dark_m, col, door_pivot, bevel=0.004)

    # ==================== 6. EERIE GLOWING WHITE EYES DEEP IN DARK SHADOWS! ====================
    eyes_root = bpy.data.objects.new("Trailer_GlowingEyes", None)
    link_only(eyes_root, col)
    eyes_root.parent = root
    eyes_root.location = Vector((0.0, 0.85, floor_z + 1.18))  # High & menacing deep inside the dark trailer!
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.058, location=(side * 0.22, 0.0, 0.0))
        ey = bpy.context.active_object
        ey.name = f"Trailer_EyeGlow_{'L' if side > 0 else 'R'}"
        ey.scale = (1.38, 0.55, 0.68)  # Intense narrow glowing predator slit-eyes!
        ey.rotation_euler = Euler((0, math.radians(side * -14), 0), "XYZ")
        smooth_mesh(ey)
        ey.data.materials.append(eye_glow)
        link_only(ey, col)
        ey.parent = eyes_root

    # ==================== 7. EXPLOSION DEBRIS PACK (HIDDEN UNTIL BEAT 5!) ====================
    debris_root = bpy.data.objects.new("Trailer_ExplosionDebris", None)
    link_only(debris_root, col)
    debris_root.parent = root

    # 12 breakaway steel shards & wood splinters
    for i in range(12):
        add_box(f"Debris_Shard_{i:02d}", (0, 0, floor_z + 1.0),
                (rng.uniform(0.18, 0.55), rng.uniform(0.25, 0.72), 0.035),
                steel_m if i % 2 == 0 else wood_m, col, debris_root, bevel=0.004)

    # 14 soft translucent warm dust puffs (for realistic explosion cloud!)
    dust_mat = bpy.data.materials.new("Trailer_DustCloud")
    dust_mat.use_nodes = True
    nt = dust_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.65, 0.54, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Alpha"].default_value = 0.42
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for i in range(14):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.55, location=(0, 0, floor_z + 0.9))
        puff = bpy.context.active_object
        puff.name = f"Debris_Dust_{i:02d}"
        smooth_mesh(puff)
        puff.data.materials.append(dust_mat)
        link_only(puff, col)
        puff.parent = debris_root

    # Hide debris pack by default (scale 0) until Beat 5 explosion!
    debris_root.scale = (0.001, 0.001, 0.001)

    save_path = ed.ASSETS_DIR / "props" / "livestock_trailer.blend"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(save_path))
    print(f"[saved] Livestock Trailer -> {save_path}")


if __name__ == "__main__":
    build_livestock_trailer()
