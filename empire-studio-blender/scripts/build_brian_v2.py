"""Build canonical Empire Studios Brian v2 (.blend) for Empire Cinema 2.0 + render a 3-view review sheet.
Upgraded round 2: zero cap poke-through, full layered hair volume, centered jeans fly/button across legs,
larger expressive DailyRoblox-scale face, smooth beveled R15 limbs & detachable sculpted C-hands.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed

CAST_DIR = ed.CAST_DIR
FACES_DIR = CAST_DIR / "faces"
TEX_DIR = CAST_DIR / "textures"


def make_beveled_box(name, size, bevel=0.025, segments=4, col=None, location=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=bevel,
        offset_type="OFFSET",
        segments=segments,
        profile=0.55,
        affect="EDGES",
        clamp_overlap=True,
    )
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def assign_leg_jeans_uv(obj, side: str):
    """Map left/right leg cleanly to half of the jeans texture on front, and clean denim on sides/back."""
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    dx = max(max_x - min_x, 1e-5)
    dy = max(max_y - min_y, 1e-5)
    dz = max(max_z - min_z, 1e-5)

    for poly in mesh.polygons:
        n = poly.normal
        is_front = n.y < -0.5
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index].co
            vv = (v.z - min_z) / dz
            if is_front:
                u_local = (v.x - min_x) / dx
                # Viewer left = Brian's Right leg (-X) gets u: 0.0..0.5; Brian's Left leg (+X) gets u: 0.5..1.0
                u = (u_local * 0.49) if side == "R" else (0.51 + u_local * 0.49)
            else:
                # Sides & back sample clean lower-mid denim twill (no duplicate front pockets/button!)
                u_local = (v.y - min_y) / dy if abs(n.x) > abs(n.y) else (v.x - min_x) / dx
                u = 0.12 + u_local * 0.25
                vv = 0.0 if vv < 0.08 else (0.28 + vv * 0.55)
            uv_layer[li].uv = (u, vv)


def make_skin_mat():
    mat = bpy.data.materials.new("Brian_Skin")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#ffa966")
    bsdf.inputs["Roughness"].default_value = 0.40
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.14
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.015
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.44
    return mat


def make_cloth_mat(name, hex_color, roughness=0.82, sheen_tint_hex=None, bump_scale=180.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base_col = ed.hex_to_linear(hex_color)
    bsdf.inputs["Base Color"].default_value = base_col
    bsdf.inputs["Roughness"].default_value = roughness
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.26
    if "Sheen Tint" in bsdf.inputs:
        st = ed.hex_to_linear(sheen_tint_hex) if sheen_tint_hex else (
            min(1.0, base_col[0] * 1.4 + 0.04),
            min(1.0, base_col[1] * 1.4 + 0.04),
            min(1.0, base_col[2] * 1.4 + 0.04),
            1.0,
        )
        bsdf.inputs["Sheen Tint"].default_value = st

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = bump_scale
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_gold_mat():
    mat = bpy.data.materials.new("Brian_Gold")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#fcaa00")
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.24
    return mat


def make_hair_mat():
    mat = bpy.data.materials.new("Brian_Hair")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#7a3e22")
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.14
        bsdf.inputs["Coat Roughness"].default_value = 0.34
    return mat


def make_jeans_mat():
    mat = bpy.data.materials.new("Brian_Jeans")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.80

    tex_d = nt.nodes.new("ShaderNodeTexImage")
    tex_d.image = bpy.data.images.load(str(TEX_DIR / "brian_jeans_diffuse.png"), check_existing=True)
    nt.links.new(tex_d.outputs["Color"], bsdf.inputs["Base Color"])

    tex_b = nt.nodes.new("ShaderNodeTexImage")
    tex_b.image = bpy.data.images.load(str(TEX_DIR / "brian_jeans_bump.png"), check_existing=True)
    tex_b.image.colorspace_settings.name = "Non-Color"
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.003
    nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_decal_mat(name, image_path: Path, roughness=0.45):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(image_path), check_existing=True)
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_curved_patch(name, w, h, radius_x, col, mat, flip_x=False):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    nx, ny = 14, 10
    verts = []
    for j in range(ny + 1):
        v = j / ny
        z = (v - 0.5) * h
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * w
            ang = x / max(radius_x, 0.05)
            y = radius_x * (1.0 - math.cos(ang))
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            f.smooth = True
            for loop in f.loops:
                co = loop.vert.co
                u = (co.x / w) + 0.5
                if flip_x:
                    u = 1.0 - u
                vv = (co.z / h) + 0.5
                loop[uv_layer].uv = (u, vv)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def make_sculpted_c_hand(name, side: int, col, skin_mat):
    """Smooth DailyRoblox-style curved C-hand with rounded palm and tips."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    arc_steps = 16
    ring_steps = 12
    r_major = 0.058
    r_minor_x = 0.025
    r_minor_y = 0.038

    a0 = math.radians(-110)
    a1 = math.radians(130)
    rings = []
    for i in range(arc_steps + 1):
        t = i / arc_steps
        ang = a0 + t * (a1 - a0)
        tip_taper = 0.74 + 0.26 * math.sin(t * math.pi) ** 0.45
        cx = side * math.sin(ang) * r_major
        cz = -0.056 + math.cos(ang) * r_major
        nx = side * math.sin(ang)
        nz = math.cos(ang)
        ring = []
        for j in range(ring_steps):
            phi = (j / ring_steps) * 2 * math.pi
            lx = math.cos(phi) * r_minor_x * tip_taper
            ly = math.sin(phi) * r_minor_y * tip_taper
            ring.append(bm.verts.new(Vector((cx + nx * lx, ly, cz + nz * lx))))
        rings.append(ring)

    for i in range(arc_steps):
        for j in range(ring_steps):
            jn = (j + 1) % ring_steps
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
            f.smooth = True

    for ring, flip in ((rings[0], True), (rings[-1], False)):
        center = sum((v.co for v in ring), Vector()) / len(ring)
        cv = bm.verts.new(center)
        for j in range(ring_steps):
            jn = (j + 1) % ring_steps
            f = bm.faces.new((ring[jn], ring[j], cv) if flip else (ring[j], ring[jn], cv))
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(skin_mat)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    col.objects.link(obj)
    return obj


def make_hair_lock(name, pts, widths, col, hair_mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    samples = []
    n = 10
    for i in range(n + 1):
        t = i / n
        p = (1 - t) ** 2 * Vector(pts[0]) + 2 * (1 - t) * t * Vector(pts[1]) + t ** 2 * Vector(pts[2])
        samples.append((p, t))

    rings = []
    for idx, (p, t) in enumerate(samples):
        p_prev = samples[max(0, idx - 1)][0]
        p_next = samples[min(len(samples) - 1, idx + 1)][0]
        tang = (p_next - p_prev).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.9 else Vector((1, 0, 0))
        side = tang.cross(up).normalized()
        norm = side.cross(tang).normalized()
        w = widths[0] * (1.0 - t ** 1.5) + widths[1] * (t ** 1.5)
        thick = w * 0.52
        sec = [
            p + side * w,
            p + side * (w * 0.45) + norm * thick,
            p - side * (w * 0.45) + norm * thick,
            p - side * w,
            p - side * (w * 0.45) - norm * (thick * 0.65),
            p + side * (w * 0.45) - norm * (thick * 0.65),
        ]
        rings.append([bm.verts.new(v) for v in sec])

    for i in range(len(rings) - 1):
        for j in range(6):
            jn = (j + 1) % 6
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
            f.smooth = True
    bm.faces.new(list(reversed(rings[0]))).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(hair_mat)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    col.objects.link(obj)
    return obj


def build_cap_and_hair(head_pivot, col, purple_mat, dark_purple_mat, gold_mat, hair_mat, es_mat):
    """Build roomy zero-poke backwards purple ES cap + lush layered chestnut spiky hair."""
    # 1. Roomy Superquadric Cap Crown (completely encloses upper head corners!)
    mesh = bpy.data.meshes.new("Brian_CapCrown")
    bm = bmesh.new()
    cols, rows = 56, 26
    rx, ry, rz = 0.214, 0.204, 0.195
    z0 = 0.228

    grid = []
    for j in range(rows + 1):
        v = j / rows
        th = v * (math.pi * 0.5)
        rad = (max(0.0, math.cos(th))) ** 0.56  # fuller shoulders so upper head corners stay cleanly inside!
        h = (math.sin(th)) ** 0.85
        row = []
        for i in range(cols):
            phi = (i / cols) * 2.0 * math.pi
            sx = math.copysign(abs(math.sin(phi)) ** 0.74, math.sin(phi))
            sy = math.copysign(abs(math.cos(phi)) ** 0.74, math.cos(phi))
            x = sx * rx * rad
            y = -sy * ry * rad + 0.006
            z = z0 + h * rz
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for j in range(rows):
        for i in range(cols):
            inext = (i + 1) % cols
            vs = (grid[j][i], grid[j][inext], grid[j + 1][inext], grid[j + 1][i])
            mid = sum((v.co for v in vs), Vector()) / 4.0
            # Arch cutout on forehead (-Y side)
            if mid.y < -0.05 and ((mid.x / 0.088) ** 2 + ((mid.z - z0) / 0.082) ** 2) < 1.0:
                continue
            f = bm.faces.new(vs)
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    crown = bpy.data.objects.new("Brian_CapCrown", mesh)
    crown.data.materials.append(purple_mat)
    sol = crown.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.012
    sol.offset = 1.0
    col.objects.link(crown)
    crown.parent = head_pivot

    # Top cap button
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.023, location=(0, 0.006, z0 + rz + 0.012))
    btn = bpy.context.active_object
    btn.name = "Brian_CapButton"
    btn.scale = (1.0, 1.0, 0.52)
    btn.data.polygons.foreach_set("use_smooth", [True] * len(btn.data.polygons))
    btn.data.materials.append(purple_mat)
    for c in list(btn.users_collection):
        c.objects.unlink(btn)
    col.objects.link(btn)
    btn.parent = head_pivot

    # Front snapback strap & gold buckle
    strap = make_beveled_box("Brian_CapStrap", (0.195, 0.020, 0.032), bevel=0.005, segments=3, col=col, location=(0, -0.200, z0 + 0.018))
    strap.data.materials.append(dark_purple_mat)
    strap.parent = head_pivot

    buckle = make_beveled_box("Brian_CapBuckle", (0.048, 0.028, 0.044), bevel=0.006, segments=3, col=col, location=(0.018, -0.208, z0 + 0.018))
    buckle.data.materials.append(gold_mat)
    buckle.parent = head_pivot

    # Backwards curved visor (+Y)
    vmesh = bpy.data.meshes.new("Brian_CapVisor")
    bm = bmesh.new()
    nx, ny = 20, 10
    vgrid = []
    for j in range(ny + 1):
        t = j / ny
        row = []
        for i in range(nx + 1):
            u = (i / nx) * 2.0 - 1.0
            half_w = 0.195 * (1.0 - 0.34 * (t ** 1.7))
            x = u * half_w
            y = 0.165 + t * 0.21 * math.cos(u * 0.72)
            z = z0 + 0.012 - 0.038 * (u * u) - 0.036 * (t ** 1.6)
            row.append(bm.verts.new((x, y, z)))
        vgrid.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vgrid[j][i], vgrid[j][i + 1], vgrid[j + 1][i + 1], vgrid[j + 1][i]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(vmesh)
    bm.free()
    visor = bpy.data.objects.new("Brian_CapVisor", vmesh)
    visor.data.materials.append(purple_mat)
    vsol = visor.modifiers.new("Solidify", "SOLIDIFY")
    vsol.thickness = 0.014
    vsol.offset = 0.0
    vbev = visor.modifiers.new("Bevel", "BEVEL")
    vbev.width = 0.004
    vbev.segments = 2
    col.objects.link(visor)
    visor.parent = head_pivot

    # Crisp embroidered ES logos proud of the crown surface (zero clipping!)
    es_front = make_curved_patch("Brian_CapLogoFront", 0.135, 0.078, 0.23, col, es_mat)
    es_front.location = Vector((0.0, -0.196, z0 + 0.125))
    es_front.rotation_euler = Euler((math.radians(-28), 0, 0), "XYZ")
    es_front.parent = head_pivot

    es_back = make_curved_patch("Brian_CapLogoBack", 0.155, 0.090, 0.23, col, es_mat)
    es_back.location = Vector((0.0, 0.214, z0 + 0.105))
    es_back.rotation_euler = Euler((math.radians(24), 0, math.radians(180)), "XYZ")
    es_back.parent = head_pivot

    # 2. Lush Chestnut Hair Volume (back-of-head hair shell + 18 sculpted spiky locks!)
    # Hair back-cap hugging rear of head so back view looks full & natural
    back_hair = make_beveled_box("Brian_HairBackBase", (0.345, 0.14, 0.21), bevel=0.045, segments=3, col=col, location=(0, 0.105, 0.195))
    back_hair.data.materials.append(hair_mat)
    back_hair.parent = head_pivot

    locks_spec = [
        # Forehead bangs sweeping cleanly above eyes
        ("Bang_C",   [(0.01, -0.15, 0.295), (-0.01, -0.205, 0.268), (-0.068, -0.198, 0.232)], (0.052, 0.007)),
        ("Bang_L1",  [(-0.04, -0.145, 0.295), (-0.108, -0.202, 0.262), (-0.158, -0.192, 0.205)], (0.052, 0.007)),
        ("Bang_R1",  [(0.05, -0.145, 0.295), (0.115, -0.202, 0.262), (0.165, -0.188, 0.212)], (0.052, 0.007)),
        ("Bang_Tft", [(0.00, -0.150, 0.285), (0.048, -0.204, 0.278), (0.088, -0.210, 0.244)], (0.044, 0.007)),
        # Left flared layered locks
        ("SideL_1",  [(-0.15, -0.10, 0.25), (-0.228, -0.11, 0.210), (-0.262, -0.09, 0.145)], (0.054, 0.007)),
        ("SideL_2",  [(-0.16, -0.02, 0.245), (-0.242, -0.02, 0.192), (-0.272, 0.00, 0.118)], (0.056, 0.007)),
        ("SideL_3",  [(-0.155, 0.06, 0.245), (-0.238, 0.08, 0.185), (-0.260, 0.11, 0.108)], (0.056, 0.007)),
        ("SideL_4",  [(-0.12, 0.14, 0.24), (-0.185, 0.195, 0.175), (-0.205, 0.225, 0.085)], (0.056, 0.008)),
        ("SideL_Low",[(-0.15, 0.02, 0.19), (-0.210, 0.04, 0.135), (-0.215, 0.06, 0.072)], (0.046, 0.007)),
        # Right flared layered locks
        ("SideR_1",  [(0.15, -0.10, 0.25), (0.228, -0.11, 0.210), (0.262, -0.09, 0.145)], (0.054, 0.007)),
        ("SideR_2",  [(0.16, -0.02, 0.245), (0.242, -0.02, 0.192), (0.272, 0.00, 0.118)], (0.056, 0.007)),
        ("SideR_3",  [(0.155, 0.06, 0.245), (0.238, 0.08, 0.185), (0.260, 0.11, 0.108)], (0.056, 0.007)),
        ("SideR_4",  [(0.12, 0.14, 0.24), (0.185, 0.195, 0.175), (0.205, 0.225, 0.085)], (0.056, 0.008)),
        ("SideR_Low",[(0.15, 0.02, 0.19), (0.210, 0.04, 0.135), (0.215, 0.06, 0.072)], (0.046, 0.007)),
        # Full back locks under visor
        ("Back_L",   [(-0.085, 0.165, 0.23), (-0.10, 0.220, 0.16), (-0.115, 0.230, 0.068)], (0.062, 0.009)),
        ("Back_C",   [(0.00, 0.170, 0.23), (0.00, 0.225, 0.155), (0.00, 0.232, 0.062)], (0.066, 0.009)),
        ("Back_R",   [(0.085, 0.165, 0.23), (0.10, 0.220, 0.16), (0.115, 0.230, 0.068)], (0.062, 0.009)),
    ]
    for lname, pts, widths in locks_spec:
        lk = make_hair_lock(f"Brian_Hair_{lname}", pts, widths, col, hair_mat)
        lk.parent = head_pivot


def build_brian(col_name="Brian_V2", face_name="confident"):
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    skin_mat = make_skin_mat()
    purple_mat = make_cloth_mat("Brian_PurpleVarsity", "#521179", roughness=0.82)
    dark_purple_mat = make_cloth_mat("Brian_PurpleDark", "#3a0b58", roughness=0.86)
    cream_mat = make_cloth_mat("Brian_Cream", "#fff7ec", roughness=0.80, sheen_tint_hex="#fff7ec")
    gold_mat = make_gold_mat()
    hair_mat = make_hair_mat()
    jeans_mat = make_jeans_mat()
    shoe_mat = make_cloth_mat("Brian_ShoeWhite", "#fbf3e6", roughness=0.45, sheen_tint_hex="#fbf3e6", bump_scale=90.0)
    sole_mat = make_cloth_mat("Brian_ShoeSole", "#e4dccf", roughness=0.70, sheen_tint_hex="#e4dccf", bump_scale=220.0)
    es_mat = make_decal_mat("Brian_ES_Logo", TEX_DIR / "es_logo.png", roughness=0.38)
    face_mat = make_decal_mat("Brian_FaceMat", FACES_DIR / f"face_{face_name}.png", roughness=0.45)

    def make_pivot(name, loc, parent=None):
        emp = bpy.data.objects.new(name, None)
        emp.empty_display_size = 0.08
        emp.location = Vector(loc)
        col.objects.link(emp)
        if parent:
            emp.parent = parent
        return emp

    root = make_pivot("Brian_Root", (0, 0, 0))
    pelvis = make_pivot("Brian_Pelvis", (0, 0, 0.72), root)
    torso_piv = make_pivot("Brian_TorsoPivot", (0, 0, 0.0), pelvis)

    # --- LEGS & SNEAKERS ---
    for side, sgn in (("R", -1), ("L", 1)):
        hip = make_pivot(f"Brian_Hip_{side}", (sgn * 0.118, 0, 0.0), pelvis)
        leg = make_beveled_box(f"Brian_Leg_{side}", (0.214, 0.228, 0.58), bevel=0.024, segments=4, col=col, location=(0, 0, -0.29))
        assign_leg_jeans_uv(leg, side)
        leg.data.materials.append(jeans_mat)
        leg.parent = hip

        shoe = make_beveled_box(f"Brian_Shoe_{side}", (0.222, 0.295, 0.118), bevel=0.038, segments=4, col=col, location=(0, -0.028, -0.635))
        shoe.data.materials.append(shoe_mat)
        shoe.parent = hip

        sole = make_beveled_box(f"Brian_Sole_{side}", (0.228, 0.302, 0.036), bevel=0.012, segments=3, col=col, location=(0, -0.028, -0.702))
        sole.data.materials.append(sole_mat)
        sole.parent = hip

        stripe_p = make_beveled_box(f"Brian_ShoeStripeP_{side}", (0.230, 0.042, 0.056), bevel=0.006, segments=2, col=col, location=(0, -0.01, -0.635))
        stripe_p.data.materials.append(purple_mat)
        stripe_p.parent = hip

        stripe_g = make_beveled_box(f"Brian_ShoeStripeG_{side}", (0.230, 0.022, 0.056), bevel=0.005, segments=2, col=col, location=(0, -0.048, -0.635))
        stripe_g.data.materials.append(gold_mat)
        stripe_g.parent = hip

    # --- TORSO (VARSITY JACKET) ---
    torso = make_beveled_box("Brian_Torso", (0.465, 0.258, 0.54), bevel=0.032, segments=4, col=col, location=(0, 0, 0.27))
    torso.data.materials.append(purple_mat)
    torso.parent = torso_piv

    placket = make_beveled_box("Brian_Placket", (0.145, 0.022, 0.515), bevel=0.006, segments=3, col=col, location=(0, -0.125, 0.272))
    placket.data.materials.append(cream_mat)
    placket.parent = torso_piv

    for idx, bz in enumerate((0.40, 0.30, 0.20)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.016, location=(-0.055, -0.138, bz))
        b = bpy.context.active_object
        b.name = f"Brian_Button_{idx}"
        b.scale = (1.0, 0.5, 1.0)
        b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons))
        b.data.materials.append(gold_mat)
        for c in list(b.users_collection):
            c.objects.unlink(b)
        col.objects.link(b)
        b.parent = torso_piv

    for sgn, nm in ((-1, "R"), (1, "L")):
        lapel = make_beveled_box(f"Brian_Collar_{nm}", (0.095, 0.038, 0.068), bevel=0.009, segments=3, col=col, location=(sgn * 0.088, -0.118, 0.525))
        lapel.rotation_euler = Euler((0, sgn * math.radians(28), 0), "XYZ")
        lapel.data.materials.append(cream_mat)
        lapel.parent = torso_piv

        pocket = make_beveled_box(f"Brian_Pocket_{nm}", (0.024, 0.018, 0.115), bevel=0.005, segments=2, col=col, location=(sgn * 0.145, -0.126, 0.15))
        pocket.rotation_euler = Euler((0, sgn * math.radians(24), 0), "XYZ")
        pocket.data.materials.append(cream_mat)
        pocket.parent = torso_piv

    hem = make_beveled_box("Brian_HemTrim", (0.474, 0.266, 0.042), bevel=0.010, segments=3, col=col, location=(0, 0, 0.025))
    hem.data.materials.append(cream_mat)
    hem.parent = torso_piv

    es_chest = make_curved_patch("Brian_ChestLogo", 0.125, 0.075, 2.5, col, es_mat)
    es_chest.location = Vector((0.142, -0.135, 0.37))
    es_chest.parent = torso_piv

    es_back_t = make_curved_patch("Brian_BackLogo", 0.25, 0.148, 2.5, col, es_mat)
    es_back_t.location = Vector((0.0, 0.135, 0.31))
    es_back_t.rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
    es_back_t.parent = torso_piv

    # --- ARMS & DETACHABLE SCULPTED C-HANDS ---
    for side, sgn in (("R", -1), ("L", 1)):
        sh = make_pivot(f"Brian_Shoulder_{side}", (sgn * 0.315, 0, 0.455), torso_piv)
        sleeve = make_beveled_box(f"Brian_Sleeve_{side}", (0.175, 0.185, 0.32), bevel=0.032, segments=4, col=col, location=(0, 0, -0.11))
        sleeve.data.materials.append(purple_mat)
        sleeve.parent = sh

        cuff = make_beveled_box(f"Brian_Cuff_{side}", (0.184, 0.194, 0.055), bevel=0.012, segments=3, col=col, location=(0, 0, -0.255))
        cuff.data.materials.append(cream_mat)
        cuff.parent = sh
        cuff_stripe = make_beveled_box(f"Brian_CuffStripe_{side}", (0.188, 0.198, 0.016), bevel=0.004, segments=2, col=col, location=(0, 0, -0.255))
        cuff_stripe.data.materials.append(purple_mat)
        cuff_stripe.parent = sh

        elb = make_pivot(f"Brian_Elbow_{side}", (0, 0, -0.27), sh)
        forearm = make_beveled_box(f"Brian_Forearm_{side}", (0.158, 0.168, 0.185), bevel=0.032, segments=4, col=col, location=(0, 0, -0.08))
        forearm.data.materials.append(skin_mat)
        forearm.parent = elb

        hand_piv = make_pivot(f"Brian_HandPivot_{side}", (0, 0, -0.165), elb)
        hand_mesh = make_sculpted_c_hand(f"Brian_Hand_{side}", sgn, col, skin_mat)
        hand_mesh.parent = hand_piv

    # --- HEAD, BOLD FACE DECAL, HAIR & BACKWARDS ES CAP ---
    neck = make_beveled_box("Brian_Neck", (0.13, 0.13, 0.09), bevel=0.03, segments=3, col=col, location=(0, 0, 0.56))
    neck.data.materials.append(skin_mat)
    neck.parent = torso_piv

    head_piv = make_pivot("Brian_HeadPivot", (0, 0, 0.56), torso_piv)
    head = make_beveled_box("Brian_Head", (0.340, 0.318, 0.345), bevel=0.078, segments=5, col=col, location=(0, 0, 0.172))
    head.data.materials.append(skin_mat)
    head.parent = head_piv

    # Bold expressive DailyRoblox-sized face decal!
    face = make_curved_patch("Brian_FacePlane", 0.325, 0.325, 0.34, col, face_mat)
    face.location = Vector((0.0, -0.165, 0.145))
    face.parent = head_piv

    build_cap_and_hair(head_piv, col, purple_mat, dark_purple_mat, gold_mat, hair_mat, es_mat)

    return {
        "collection": col,
        "root": root,
        "pelvis": pelvis,
        "torso": torso_piv,
        "head": head_piv,
        "face_mat": face_mat,
    }


def set_brian_face(face_name: str):
    mat = bpy.data.materials.get("Brian_FaceMat")
    if not mat:
        return
    img_path = FACES_DIR / f"face_{face_name}.png"
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.load(str(img_path), check_existing=True)
            break


def render_turnaround():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1350, samples=48, exposure=0.1, look="AgX - Punchy")
    build_brian(col_name="Brian_V2", face_name="confident")

    bpy.ops.file.pack_all()
    blend_out = CAST_DIR / "brian_v2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
    print(f"[saved] Canonical Brian v2 -> {blend_out}")

    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.45, rot_z_deg=30.0, bg_visible=False)
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr_mat = bpy.data.materials.new("StudioFloor")
    bsdf = next(n for n in flr_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.14, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    flr.data.materials.append(flr_mat)

    ed.add_area_light("Key", (-2.2, -2.6, 2.8), (0, 0, 1.0), energy=180, size=1.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Fill", (2.4, -2.0, 1.8), (0, 0, 1.0), energy=65, size=1.8, color=(0.82, 0.90, 1.0))
    ed.add_area_light("Rim", (0.8, 2.4, 2.4), (0, 0, 1.15), energy=150, size=1.2, color=(0.88, 0.94, 1.0))

    out_dir = ed.RENDERS_DIR / "poc_cinema_v2"
    out_dir.mkdir(parents=True, exist_ok=True)

    ed.create_camera("Cam_Front", (0.55, -2.85, 1.12), (0, 0, 0.95), lens=55.0)
    bpy.context.scene.render.filepath = str(out_dir / "brian_v2_front34.png")
    bpy.ops.render.render(write_still=True)

    ed.create_camera("Cam_Back", (-0.85, 2.75, 1.15), (0, 0, 0.95), lens=55.0)
    bpy.context.scene.render.filepath = str(out_dir / "brian_v2_back34.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render_turnaround()
