"""Build a photorealistic, poseable 3D Snapping Turtle (.blend) for Empire Cinema 2.0.
Round 2 anatomical upgrade: webbed clawed paws with deeply embedded dark curved horn claws,
flared fleshy neck collar seamlessly merging into broad armored snapping skull, recessed fierce eyes,
darker mossy ridged carapace with jagged dorsal keels, wet swamp specular sheen.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed

CREATURES_DIR = ed.ASSETS_DIR / "creatures"
CREATURES_DIR.mkdir(parents=True, exist_ok=True)


def make_turtle_skin_mat():
    mat = bpy.data.materials.new("Turtle_Skin_Mat")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")

    vor1 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor1.feature = "F1"
    vor1.inputs["Scale"].default_value = 54.0
    nt.links.new(tc.outputs["Object"], vor1.inputs["Vector"])

    vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor2.feature = "F1"
    vor2.inputs["Scale"].default_value = 135.0
    nt.links.new(tc.outputs["Object"], vor2.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 11.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix_h = nt.nodes.new("ShaderNodeMix")
    mix_h.data_type = "FLOAT"
    mix_h.inputs["Factor"].default_value = 0.44
    nt.links.new(vor1.outputs["Distance"], mix_h.inputs["A"])
    nt.links.new(vor2.outputs["Distance"], mix_h.inputs["B"])

    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(mix_h.outputs["Result"], inv.inputs[1])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "FLOAT"
    mix_col.inputs["Factor"].default_value = 0.46
    nt.links.new(inv.outputs["Value"], mix_col.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_col.inputs["B"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    elems = ramp.color_ramp.elements
    elems[0].position = 0.20
    elems[0].color = (0.012, 0.009, 0.004, 1.0)
    elems[1].position = 0.54
    elems[1].color = (0.10, 0.072, 0.022, 1.0)
    e2 = ramp.color_ramp.elements.new(0.75)
    e2.color = (0.27, 0.195, 0.062, 1.0)
    e3 = ramp.color_ramp.elements.new(0.91)
    e3.color = (0.44, 0.34, 0.125, 1.0)
    nt.links.new(mix_col.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    r_ramp = nt.nodes.new("ShaderNodeValToRGB")
    r_ramp.color_ramp.elements[0].position = 0.25
    r_ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.82
    r_ramp.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1.0)
    nt.links.new(inv.outputs["Value"], r_ramp.inputs["Fac"])
    nt.links.new(r_ramp.outputs["Color"], bsdf.inputs["Roughness"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.36
        bsdf.inputs["Coat Roughness"].default_value = 0.24

    bump1 = nt.nodes.new("ShaderNodeBump")
    bump1.inputs["Strength"].default_value = 0.92
    bump1.inputs["Distance"].default_value = 0.014
    nt.links.new(inv.outputs["Value"], bump1.inputs["Height"])

    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.52
    bump2.inputs["Distance"].default_value = 0.008
    nt.links.new(noise.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_turtle_shell_mat():
    """Rich weathered dark swamp-brown snapping turtle carapace with fine grit, algae crevices & scute grooves."""
    mat = bpy.data.materials.new("Turtle_Shell_Mat")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 11.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    noise_big = nt.nodes.new("ShaderNodeTexNoise")
    noise_big.inputs["Scale"].default_value = 12.0
    noise_big.inputs["Detail"].default_value = 12.0
    noise_big.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], noise_big.inputs["Vector"])

    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.inputs["Scale"].default_value = 85.0
    noise_fine.inputs["Detail"].default_value = 10.0
    noise_fine.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], noise_fine.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (0.028, 0.022, 0.011, 1.0)  # deep muddy swamp brown
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.095, 0.074, 0.032, 1.0)  # olive-brown shell plate
    e2 = ramp.color_ramp.elements.new(0.88)
    e2.color = (0.18, 0.14, 0.062, 1.0)                             # worn ochre keel crest
    nt.links.new(noise_big.outputs["Fac"], ramp.inputs["Fac"])

    seam_ramp = nt.nodes.new("ShaderNodeValToRGB")
    seam_ramp.color_ramp.elements[0].position = 0.0
    seam_ramp.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    seam_ramp.color_ramp.elements[1].position = 0.09
    seam_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], seam_ramp.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.85
    nt.links.new(ramp.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(seam_ramp.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness variation from fine grit
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.2
    r_map.inputs["From Max"].default_value = 0.8
    r_map.inputs["To Min"].default_value = 0.36
    r_map.inputs["To Max"].default_value = 0.82
    nt.links.new(noise_fine.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.28
        bsdf.inputs["Coat Roughness"].default_value = 0.34

    bump1 = nt.nodes.new("ShaderNodeBump")
    bump1.inputs["Strength"].default_value = 0.85
    bump1.inputs["Distance"].default_value = 0.018
    nt.links.new(vor.outputs["Distance"], bump1.inputs["Height"])

    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.72
    bump2.inputs["Distance"].default_value = 0.012
    nt.links.new(noise_fine.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_simple_pbr(name, color, roughness=0.35, coat=0.3, sss=0.0):
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.16
    if sss > 0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Scale"].default_value = 0.01
    return mat


def add_displace_modifier(obj, name, strength=0.012, scale=0.09):
    tex = bpy.data.textures.new(f"{name}_Tex", type="CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 5
    mod = obj.modifiers.new(name, "DISPLACE")
    mod.texture = tex
    mod.strength = strength
    mod.mid_level = 0.5


def build_carapace(col, shell_mat):
    mesh = bpy.data.meshes.new("Turtle_Carapace")
    bm = bmesh.new()
    nu, nv = 48, 32
    grid = []
    for j in range(nv + 1):
        v = j / nv
        row = []
        for i in range(nu):
            ang = (i / nu) * 2.0 * math.pi
            ca, sa = math.cos(ang), math.sin(ang)
            serr = 1.0 + (0.055 * abs(math.sin(ang * 7.0)) if ca < -0.2 else 0.0) * (1.0 - v)
            rx, ry = 0.44 * serr, 0.35 * serr
            r_fac = (1.0 - v ** 1.72) ** 0.50
            x = ca * rx * r_fac
            y = sa * ry * r_fac
            z = 0.21 + 0.26 * (v ** 0.66) * (1.0 - 0.14 * (ca ** 2))
            # Pronounced jagged snapping-turtle scute ridges along 3 keels
            keel_c = math.exp(-((y / 0.044) ** 2)) * (0.048 + 0.022 * abs(math.sin(x * 16.0)))
            keel_s = math.exp(-(((abs(y) - 0.148) / 0.042) ** 2)) * (0.036 + 0.018 * abs(math.sin(x * 15.0 + 0.7)))
            ridge_fade = math.sin(v * math.pi * 0.88) * (1.0 - 0.45 * (ca ** 4))
            z += (keel_c + keel_s) * max(0.0, ridge_fade)
            if j == 0:
                z -= 0.030
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for j in range(nv):
        for i in range(nu):
            inext = (i + 1) % nu
            f = bm.faces.new((grid[j][i], grid[j][inext], grid[j + 1][inext], grid[j + 1][i]))
            f.smooth = True

    apex = bm.verts.new((0.0, 0.0, 0.49))
    belly_c = bm.verts.new((0.0, 0.0, 0.16))
    for i in range(nu):
        inext = (i + 1) % nu
        bm.faces.new((grid[-1][i], grid[-1][inext], apex)).smooth = True
        bm.faces.new((grid[0][inext], grid[0][i], belly_c)).smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Turtle_Carapace", mesh)
    obj.data.materials.append(shell_mat)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    add_displace_modifier(obj, "ShellRough", strength=0.018, scale=0.11)
    col.objects.link(obj)
    return obj


def build_tube_limb(name, pts, radii, col, mat, n_ring=16, disp_strength=0.012):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for idx, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        p_prev = Vector(pts[max(0, idx - 1)])
        p_next = Vector(pts[min(len(pts) - 1, idx + 1)])
        tang = (p_next - p_prev).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        side = tang.cross(up).normalized()
        norm = side.cross(tang).normalized()
        ring = []
        rx, ry = rad if isinstance(rad, tuple) else (rad, rad)
        for j in range(n_ring):
            phi = (j / n_ring) * 2.0 * math.pi
            wrinkle = 1.0 + 0.065 * math.sin(idx * 2.5 + phi * 3.0)
            ring.append(bm.verts.new(p + (side * math.cos(phi) * rx + norm * math.sin(phi) * ry) * wrinkle))
        rings.append(ring)

    for i in range(len(rings) - 1):
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j])).smooth = True

    for ring, flip in ((rings[0], True), (rings[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            bm.faces.new((ring[jn], ring[j], c) if flip else (ring[j], ring[jn], c)).smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    if disp_strength > 0:
        add_displace_modifier(obj, f"{name}_Skin", strength=disp_strength, scale=0.055)
    col.objects.link(obj)
    return obj


def build_turtle_jaw_half(name, is_upper: bool, col, skin_mat, mouth_mat):
    """Armored broad snapping-turtle skull/beak that overlaps cleanly into the neck collar."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    steps = 14
    n_arc = 16
    rings = []
    for i in range(steps + 1):
        t = i / steps
        x = -0.05 + t * 0.31  # extends -0.05 back into neck so seam is 100% seamless!
        # Broad cheek/jaw flare behind, fierce narrow hooked beak in front
        cheek = math.sin(min(1.0, t * 2.2) * math.pi * 0.5)
        half_w = (0.108 * (1.0 - 0.74 * (t ** 1.3)) + 0.011) * (0.88 + 0.16 * cheek)
        arch_h = ((0.084 if is_upper else 0.062) * (1.0 - 0.62 * (t ** 1.25)) + 0.008)
        z_off = (-0.028 * (t ** 3.0)) if is_upper else (0.022 * (t ** 3.0))
        ring = []
        for j in range(n_arc + 1):
            u = j / n_arc
            ang = u * math.pi
            y = -math.cos(ang) * half_w
            # Flatten skull crown slightly for real snapping-turtle predator silhouette
            z_raw = math.sin(ang) ** 0.82
            z = (z_raw * arch_h if is_upper else -z_raw * arch_h) + z_off
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    for i in range(steps):
        for j in range(n_arc):
            vs = (rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1])
            if not is_upper:
                vs = tuple(reversed(vs))
            f = bm.faces.new(vs)
            f.smooth = True
            f.material_index = 0

    for i in range(steps):
        vs = (rings[i][0], rings[i][-1], rings[i + 1][-1], rings[i + 1][0])
        if not is_upper:
            vs = tuple(reversed(vs))
        f = bm.faces.new(vs)
        f.smooth = True
        f.material_index = 1

    bm.faces.new(list(rings[0]) if not is_upper else list(reversed(rings[0]))).smooth = True
    bm.faces.new(list(rings[-1]) if not is_upper else list(reversed(rings[-1]))).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(skin_mat)
    obj.data.materials.append(mouth_mat)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    add_displace_modifier(obj, f"{name}_Bumps", strength=0.009, scale=0.045)
    col.objects.link(obj)
    return obj


def build_snapping_turtle(col_name="SnappingTurtle"):
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    skin_mat = make_turtle_skin_mat()
    shell_mat = make_turtle_shell_mat()
    claw_mat = make_simple_pbr("Turtle_Claw_Mat", (0.09, 0.068, 0.032, 1.0), roughness=0.34, coat=0.35)
    mouth_mat = make_simple_pbr("Turtle_Mouth_Mat", (0.36, 0.20, 0.14, 1.0), roughness=0.22, coat=0.65, sss=0.25)
    tongue_mat = make_simple_pbr("Turtle_Tongue_Mat", (0.50, 0.22, 0.19, 1.0), roughness=0.20, coat=0.72, sss=0.30)
    eye_mat = make_simple_pbr("Turtle_Eye_Mat", (0.035, 0.022, 0.008, 1.0), roughness=0.04, coat=1.0)

    def make_piv(name, loc, parent=None):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.06
        e.location = Vector(loc)
        col.objects.link(e)
        if parent:
            e.parent = parent
        return e

    root = make_piv("Turtle_Root", (0, 0, 0))
    body = make_piv("Turtle_Body", (0, 0, 0), root)

    carapace = build_carapace(col, shell_mat)
    carapace.parent = body

    # Thick bent reptilian legs + broad webbed paw pad + deeply embedded dark curved claws!
    leg_specs = [
        ("FL", (0.23, -0.20, 0.22), (0.31, -0.29, 0.13), (0.33, -0.30, 0.048), 1.0,  -0.65),
        ("FR", (0.23,  0.20, 0.22), (0.31,  0.29, 0.13), (0.33,  0.30, 0.048), 1.0,   0.65),
        ("BL", (-0.24, -0.19, 0.21), (-0.30, -0.27, 0.12), (-0.29, -0.28, 0.046), 0.92, -2.35),
        ("BR", (-0.24,  0.19, 0.21), (-0.30,  0.27, 0.12), (-0.29,  0.28, 0.046), 0.92,  2.35),
    ]
    for lname, p0, p1, p2, sc, paw_ang in leg_specs:
        leg = build_tube_limb(
            f"Turtle_Leg_{lname}",
            [p0, p1, p2],
            [0.098 * sc, 0.080 * sc, 0.072 * sc],
            col, skin_mat, n_ring=14, disp_strength=0.013
        )
        leg.parent = body

        # Broad flat scaly paw pad firmly touching Z=0.005 so toes/claws emerge organically!
        foot = Vector(p2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.082 * sc, location=(foot.x, foot.y, 0.036))
        paw = bpy.context.active_object
        paw.name = f"Turtle_Paw_{lname}"
        paw.scale = (1.18, 1.05, 0.48)
        paw.rotation_euler = Euler((0, 0, paw_ang), "XYZ")
        paw.data.polygons.foreach_set("use_smooth", [True] * len(paw.data.polygons))
        paw.data.materials.append(skin_mat)
        for c in list(paw.users_collection):
            c.objects.unlink(paw)
        col.objects.link(paw)
        paw.parent = body

        # 5 thick dark curved claws rooted DEEP inside the paw (zero floating gap!)
        for c_idx in range(5):
            ang = paw_ang + (c_idx - 2) * 0.34
            dir_v = Vector((math.cos(ang), math.sin(ang), 0.0))
            cp0 = Vector((foot.x, foot.y, 0.032)) + dir_v * (0.042 * sc)  # embedded inside paw!
            cp1 = Vector((foot.x, foot.y, 0.024)) + dir_v * (0.090 * sc)
            cp2 = Vector((foot.x, foot.y, 0.004)) + dir_v * (0.122 * sc)
            claw = build_tube_limb(
                f"Turtle_Claw_{lname}_{c_idx}",
                [cp0, cp1, cp2],
                [0.017 * sc, 0.011 * sc, 0.002],
                col, claw_mat, n_ring=8, disp_strength=0.0
            )
            claw.parent = body

    # Long ridged snapping-turtle tail
    tail = build_tube_limb(
        "Turtle_Tail",
        [(-0.36, 0, 0.20), (-0.54, 0.02, 0.13), (-0.70, 0.05, 0.07), (-0.86, 0.08, 0.028)],
        [0.080, 0.054, 0.032, 0.009],
        col, skin_mat, n_ring=12, disp_strength=0.012
    )
    tail.parent = body

    # Seamless fleshy wrinkled neck + spiky dermal collar
    neck_piv = make_piv("Turtle_NeckPivot", (0.31, 0, 0.24), body)
    neck_mesh = build_tube_limb(
        "Turtle_Neck",
        [(-0.04, 0, -0.01), (0.07, 0, 0.025), (0.19, 0, 0.068), (0.31, 0, 0.115), (0.35, 0, 0.128)],
        [(0.125, 0.112), (0.112, 0.100), (0.102, 0.092), (0.094, 0.084), (0.078, 0.068)],
        col, skin_mat, n_ring=18, disp_strength=0.018
    )
    neck_mesh.parent = neck_piv

    # Poseable snapping head overlapping neck tip seamlessly
    head_piv = make_piv("Turtle_HeadPivot", (0.32, 0, 0.122), neck_piv)
    upper_jaw = build_turtle_jaw_half("Turtle_UpperJaw", True, col, skin_mat, mouth_mat)
    upper_jaw.parent = head_piv

    # Fierce smaller recessed eyes + scaly brow ridges
    for side, sy in (("L", -0.054), ("R", 0.054)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.013, location=(0.115, sy, 0.042))
        eye = bpy.context.active_object
        eye.name = f"Turtle_Eye_{side}"
        eye.data.polygons.foreach_set("use_smooth", [True] * len(eye.data.polygons))
        eye.data.materials.append(eye_mat)
        for c in list(eye.users_collection):
            c.objects.unlink(eye)
        col.objects.link(eye)
        eye.parent = head_piv

        # Heavy predatory brow ridge over eye
        brow = build_tube_limb(
            f"Turtle_Brow_{side}",
            [(0.085, sy * 1.05, 0.056), (0.118, sy * 1.08, 0.060), (0.148, sy * 0.92, 0.050)],
            [0.015, 0.016, 0.011],
            col, skin_mat, n_ring=8, disp_strength=0.004
        )
        brow.parent = head_piv

    jaw_piv = make_piv("Turtle_LowerJawPivot", (0.015, 0, -0.010), head_piv)
    lower_jaw = build_turtle_jaw_half("Turtle_LowerJaw", False, col, skin_mat, mouth_mat)
    lower_jaw.parent = jaw_piv

    tongue = build_tube_limb(
        "Turtle_Tongue",
        [(0.03, 0, -0.012), (0.10, 0, -0.010), (0.16, 0, -0.008)],
        [(0.036, 0.018), (0.026, 0.014), (0.010, 0.006)],
        col, tongue_mat, n_ring=10, disp_strength=0.003
    )
    tongue.parent = jaw_piv

    jaw_piv.rotation_euler = Euler((0, math.radians(36), 0), "XYZ")

    return {
        "collection": col,
        "root": root,
        "body": body,
        "neck": neck_piv,
        "head": head_piv,
        "jaw": jaw_piv,
    }


def save_and_preview():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1080, samples=48, exposure=0.1, look="AgX - Punchy")
    build_snapping_turtle("SnappingTurtle")

    out_blend = CREATURES_DIR / "snapping_turtle.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[saved] Snapping Turtle v2 -> {out_blend}")

    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.6, rot_z_deg=20.0, bg_visible=False)
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("ConcretePrev", "concrete_floor_02", uv_scale=(3, 3)))
    ed.add_area_light("Key", (1.8, -1.6, 2.0), (0.2, 0, 0.25), energy=140, size=1.2, color=(1.0, 0.94, 0.85))
    ed.add_area_light("Rim", (-1.5, 1.5, 1.8), (0.2, 0, 0.25), energy=90, size=1.0, color=(0.85, 0.92, 1.0))

    ed.create_camera("Cam_Turtle", (1.35, -1.35, 0.65), (0.22, 0.0, 0.24), lens=65.0)
    out_dir = ed.RENDERS_DIR / "poc_cinema_v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(out_dir / "turtle_preview.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    save_and_preview()
