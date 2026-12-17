"""Empire Cinema 2.5 — Pro Blender 5.2 Stylized Hair & Character Polish Engine.
Replaces raw Three.js placeholder hair on viral cameo characters with true Blender 5.2 Bezier Curve +
Custom Bevel Profile + Helix Twist + Taper + Normal Transfer + PBR Melanin/Stylized Shading!

Coordinate frame: parented directly to `Av_Head` (glTF stud units, scaled 0.30 by Av_Root):
  Head block: X in [-0.68, +0.68], Y in [-0.60, +0.60] (FRONT = -Y, BACK = +Y), Z in [0.00, 1.28].
  Eyebrows sit around Z = 0.86..0.92; hairline sits around Z = 1.02..1.06; crown top = 1.28.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler


# ---------------------------------------------------------------------------
# Head surface helper in Av_Head local space (FRONT = -Y, BACK = +Y, UP = +Z)
# ---------------------------------------------------------------------------
def _rr_xy(phi: float, hx: float, hy: float, c: float):
    """Point on rounded rectangle boundary at angle phi (0 = front/-Y, +pi/2 = +X, pi = back/+Y)."""
    c = max(0.001, min(c, hx, hy))
    dx = math.sin(phi)
    dy = -math.cos(phi)  # phi=0 points to -Y (front face!)
    tx = hx / max(1e-6, abs(dx))
    ty = hy / max(1e-6, abs(dy))
    t_box = min(tx, ty)
    px, py = dx * t_box, dy * t_box
    cx = (1.0 if dx >= 0 else -1.0) * (hx - c)
    cy = (1.0 if dy >= 0 else -1.0) * (hy - c)
    if abs(px) <= hx - c or abs(py) <= hy - c:
        return px, py
    b = dx * cx + dy * cy
    disc = max(0.0, b * b - (cx * cx + cy * cy) + c * c)
    t = b + math.sqrt(disc)
    return dx * t, dy * t


def head_pt(phi: float, z: float, off: float = 0.0, dome_h: float = 0.22) -> Vector:
    """Exact point hugging the canonical detailed rounded head block (X:+-0.68, Y:+-0.60, Z:0..1.28)."""
    TOP = 1.28
    if z <= TOP:
        q = 0.34 if z <= 0.94 else math.sqrt(max(0.0, 0.34 * 0.34 - (z - 0.94) ** 2))
        hx, hy, c = 0.34 + q, 0.26 + q, q
    else:
        u = min(0.999, max(0.0, (z - TOP) / max(0.01, dome_h)))
        s = math.sqrt(max(0.0, 1.0 - u * u))
        hx, hy, c = 0.34 * s, 0.26 * s, (1.0 - s) * 0.26
    x, y = _rr_xy(phi, hx + off, hy + off, c + off)
    return Vector((x, y, z))


def _clear_old_head_hair(char: dict):
    """Remove old Three.js placeholder hair meshes from Av_Head while strictly keeping the skin head block & FaceShell!"""
    head = char.get("head")
    face_shell = char.get("face_shell")
    if not head:
        return
    # Identify the main rounded skin head block (largest vertex count mesh under head that isn't face_shell, ~12996 verts)
    all_desc = [o for o in head.children_recursive if o.type == "MESH"]
    skin_block = None
    for m in all_desc:
        if m == face_shell:
            continue
        if len(m.data.vertices) >= 8000:
            skin_block = m
            break
    if skin_block is None:
        # Fallback: pick mesh with warm skin material near center
        for m in all_desc:
            if m != face_shell:
                skin_block = m
                break

    keep = {face_shell, skin_block}
    to_del = [o for o in head.children_recursive if o.type == "MESH" and o not in keep]
    for o in to_del:
        if o in char["objects"]:
            char["objects"].remove(o)
        bpy.data.objects.remove(o, do_unlink=True)


def _eval_catmull(pts, t: float) -> Vector:
    """Evaluate smooth centripetal Catmull-Rom spline through Vector control points (t in [0, 1])."""
    n = len(pts)
    if n == 1:
        return pts[0].copy()
    if n == 2:
        return pts[0].lerp(pts[1], t)
    u = max(0.0, min(0.999999, t)) * (n - 1)
    i = int(u)
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n - 1, i + 1)]
    p3 = pts[min(n - 1, i + 2)]
    f2, f3 = f * f, f * f * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _interp_scalar(vals, t: float) -> float:
    n = len(vals)
    if n == 1:
        return vals[0]
    u = max(0.0, min(0.999999, t)) * (n - 1)
    i = int(u)
    f = u - i
    return vals[i] * (1.0 - f) + vals[min(n - 1, i + 1)] * f


def _sweep_profile_bmesh(name: str, points, radii, tilts, prof_2d, mat, parent, col, steps: int = 22):
    """Build a 100% watertight, smooth-shaded, UV-mapped 3D hair lock mesh by sweeping a custom 2D cross-section
    (`prof_2d`) along a smooth Catmull-Rom spline with parallel-transport frame, progressive helix `tilt`,
    smooth radius taper, and closed rounded dome caps! Zero Curve-conversion issues & guaranteed NM=0!
    """
    pts_v = [Vector(p) for p in points]
    # Sample spine positions & tangents
    spine = [_eval_catmull(pts_v, s / steps) for s in range(steps + 1)]
    tangents = []
    for s in range(steps + 1):
        if s == 0:
            T = (spine[1] - spine[0]).normalized()
        elif s == steps:
            T = (spine[-1] - spine[-2]).normalized()
        else:
            T = (spine[s + 1] - spine[s - 1]).normalized()
        if T.length < 1e-6:
            T = Vector((0, 0, -1))
        tangents.append(T)

    # Initial outward radial normal from head center (0, 0, 0.85) so flat strips always face OUTWARD cleanly!
    c_head = Vector((0.0, 0.0, 0.85))
    N0 = (spine[0] - c_head)
    N0 -= tangents[0] * N0.dot(tangents[0])
    if N0.length < 1e-4:
        N0 = Vector((0, -1, 0)) - tangents[0] * tangents[0].y * (-1.0)
    if N0.length < 1e-4:
        N0 = Vector((1, 0, 0))
    N0.normalize()

    # Parallel-transport frame along spline (zero sudden twisting flips!)
    normals = [N0]
    for s in range(1, steps + 1):
        prev_T = tangents[s - 1]
        cur_T = tangents[s]
        rot_q = prev_T.rotation_difference(cur_T)
        N = (rot_q @ normals[-1])
        N -= cur_T * N.dot(cur_T)
        if N.length < 1e-5:
            N = normals[-1].copy()
        N.normalize()
        normals.append(N)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_p = len(prof_2d)
    rings = []

    for s in range(steps + 1):
        t = s / steps
        P = spine[s]
        T = tangents[s]
        N = normals[s]
        B = T.cross(N).normalized()
        rad = _interp_scalar(radii, t)
        tlt = _interp_scalar(tilts, t)
        ct, st = math.cos(tlt), math.sin(tlt)
        # Rotate frame around tangent T by tilt angle
        B_r = B * ct + N * st
        N_r = -B * st + N * ct
        ring = []
        for px, py in prof_2d:
            pos = P + B_r * (px * rad) + N_r * (py * rad)
            ring.append(bm.verts.new(pos))
        rings.append(ring)

    # Closed rounded dome caps at root & tip (watertight NM=0!)
    root_cap = bm.verts.new(spine[0] - tangents[0] * (radii[0] * 0.03))
    tip_cap = bm.verts.new(spine[-1] + tangents[-1] * (radii[-1] * 0.06))

    for s in range(steps):
        v0 = s / steps
        v1 = (s + 1) / steps
        for j in range(n_p):
            jn = (j + 1) % n_p
            u0 = j / n_p
            u1 = (j + 1) / n_p
            f = bm.faces.new((rings[s][j], rings[s][jn], rings[s + 1][jn], rings[s + 1][j]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    for j in range(n_p):
        jn = (j + 1) % n_p
        u0, u1 = j / n_p, (j + 1) / n_p
        f0 = bm.faces.new((rings[0][jn], rings[0][j], root_cap))
        f0.smooth = True
        f0.loops[0][uv_layer].uv = (u1, 0.0)
        f0.loops[1][uv_layer].uv = (u0, 0.0)
        f0.loops[2][uv_layer].uv = (0.5, 0.0)

        f1 = bm.faces.new((rings[-1][j], rings[-1][jn], tip_cap))
        f1.smooth = True
        f1.loops[0][uv_layer].uv = (u0, 1.0)
        f1.loops[1][uv_layer].uv = (u1, 1.0)
        f1.loops[2][uv_layer].uv = (0.5, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"M_{name}")
    bm.to_mesh(me)
    bm.free()

    mobj = bpy.data.objects.new(name, me)
    mobj.data.materials.append(mat)
    col.objects.link(mobj)
    mobj.parent = parent
    mobj.location = Vector((0, 0, 0))
    mobj.rotation_euler = Euler((0, 0, 0), "XYZ")
    mobj.visible_shadow = False
    return mobj


def _make_scalp_cap(name: str, z_front: float, z_side: float, z_back: float, off: float, dome_h: float, mat, parent, col):
    """Build a smooth closed scalp dome hugging the rounded head block cleanly (zero gaps under locks!)."""
    cols_n, rows_n = 64, 24
    bm = bmesh.new()
    verts_grid = []
    top_z = 1.28 + dome_h

    def hairline_z(phi):
        a = abs(phi)
        if a < 0.85:
            return z_front
        elif a < 1.75:
            t = (a - 0.85) / 0.90
            return z_front + (z_side - z_front) * (t * t * (3 - 2 * t))
        else:
            t = min(1.0, (a - 1.75) / 1.39)
            return z_side + (z_back - z_side) * (t * t * (3 - 2 * t))

    for j in range(rows_n):
        v = j / rows_n
        row = []
        for i in range(cols_n):
            phi = -math.pi + (i / cols_n) * (2.0 * math.pi)
            zb = hairline_z(phi)
            z = zb + math.sin(v * math.pi * 0.5) * (top_z - zb)
            p = head_pt(phi, z, off=off, dome_h=dome_h)
            row.append(bm.verts.new(p))
        verts_grid.append(row)

    top_v = bm.verts.new((0.0, 0.0, top_z))
    bot_v = bm.verts.new((0.0, 0.0, min(z_front, z_side, z_back) + 0.04))

    for j in range(rows_n - 1):
        for i in range(cols_n):
            inext = (i + 1) % cols_n
            bm.faces.new((verts_grid[j][i], verts_grid[j][inext], verts_grid[j + 1][inext], verts_grid[j + 1][i]))
    for i in range(cols_n):
        inext = (i + 1) % cols_n
        bm.faces.new((verts_grid[-1][i], verts_grid[-1][inext], top_v))
        bm.faces.new((verts_grid[0][inext], verts_grid[0][i], bot_v))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"M_{name}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True

    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    col.objects.link(ob)
    ob.parent = parent
    ob.visible_shadow = False
    return ob


def _apply_sphere_normal_transfer(objs, center_local, radius_xyz, parent, col, name_prefix="NormProxy"):
    """Pro Anime/Roblox Hair Lighting Trick (`blender-stylized-npr`) — Fast, Zero-Hang Direct Custom Normals!
    Blends each vertex normal 45% toward the smooth outward ellipsoid normal around the head, giving
    silky unified cinema highlights across overlapping stylized locks with ZERO DataTransfer depsgraph stall!
    """
    c = Vector(center_local)
    rx, ry, rz = radius_xyz
    for ob in objs:
        me = ob.data
        if not me or len(me.loops) == 0:
            continue
        me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
        verts = me.vertices
        loop_normals = []
        for lp in me.loops:
            v = verts[lp.vertex_index]
            # Smooth outward ellipsoid normal at this vertex position
            rel = v.co - c
            sph = Vector((rel.x / (rx * rx), rel.y / (ry * ry), rel.z / (rz * rz)))
            if sph.length > 1e-6:
                sph.normalize()
            else:
                sph = Vector((0, 0, 1))
            vn = v.normal.copy()
            blended = (vn * 0.58 + sph * 0.42)
            if blended.length > 1e-6:
                blended.normalize()
            loop_normals.append(tuple(blended))
        try:
            me.normals_split_custom_set(loop_normals)
        except Exception:
            pass
    return None


# ---------------------------------------------------------------------------
# MATERIALS (Cycles AgX-calibrated PBR Hair Shaders — ZERO washed-out grey!)
# ---------------------------------------------------------------------------
def _make_dread_material(name: str = "Mat_Speed_BlackLocs"):
    """Rich deep jet-black / dark-espresso natural twisted locs material for Cycles AgX.
    Uses longitudinal fibrous micro-bump + controlled roughness (0.48..0.66) + subtle groove darkening via UV,
    with ZERO glossy grey-washing clearcoat and ZERO redundant ShaderNodeAmbientOcclusion!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    # Subtle groove depth along the 3-lobed twisted rope UV (u in 0..1 -> 3 dark twist crevices!)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 0.8

    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.25
    col_ramp.color_ramp.elements[0].color = (0.008, 0.006, 0.005, 1.0)  # deep twist groove
    col_ramp.color_ramp.elements[1].position = 0.78
    col_ramp.color_ramp.elements[1].color = (0.022, 0.016, 0.013, 1.0)  # rich warm espresso-black crest

    # Fibrous matted loc micro-texture (breaks up plastic CG specular into tactile coiled hair!)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 18.0, 42.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.72

    rough_ramp = nt.nodes.new("ShaderNodeMapRange")
    rough_ramp.inputs["From Min"].default_value = 0.25
    rough_ramp.inputs["From Max"].default_value = 0.75
    rough_ramp.inputs["To Min"].default_value = 0.48
    rough_ramp.inputs["To Max"].default_value = 0.66

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rough_ramp.inputs["Value"])
    nt.links.new(rough_ramp.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0  # NEVER coat black locs -> prevents grey look!
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.10
        if "Sheen Tint" in bsdf.inputs:
            bsdf.inputs["Sheen Tint"].default_value = (0.14, 0.10, 0.08, 1.0)

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_fade_scalp_material(name: str = "Mat_Speed_TaperFade"):
    """Crisp buzzed taper-fade scalp: deep espresso-black buzz with fine tight hair-grain texture."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 140.0
    noise.inputs["Detail"].default_value = 8.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.012, 0.009, 0.008, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.030, 0.021, 0.016, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.68
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_bacon_hair_material(name: str = "Mat_Bacon_PalHair"):
    """Authentic Cinema 2.5 Roblox Pal Hair (Bacon Hair) material:
    Rich silky warm chestnut-brown with subtle root-to-tip tonal depth & soft golden-chestnut sheen
    (matching Brian's cinema hair quality — ZERO noisy zebra stripes!).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")

    # Root-to-tip smooth warm chestnut gradient (V=0 root darker cocoa -> V=1 tip warm chestnut!)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (0.085, 0.036, 0.015, 1.0)  # deep chestnut root
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (0.235, 0.102, 0.042, 1.0)  # warm glossy chestnut tip
    emid = ramp.color_ramp.elements.new(0.45)
    emid.color = (0.145, 0.062, 0.025, 1.0)

    # Ultra-subtle silky directional sheen grain along length (V axis)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.0, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.003

    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.40
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.16
        bsdf.inputs["Coat Roughness"].default_value = 0.34
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.10
        if "Sheen Tint" in bsdf.inputs:
            bsdf.inputs["Sheen Tint"].default_value = (0.28, 0.14, 0.07, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# HAIR STYLE BUILDERS (True Blender 5.2 Curve-Bevel-Taper Geometry!)
# ---------------------------------------------------------------------------
def apply_speed_dreads_blender(char: dict):
    """Build authentic IShowSpeed 3D Twisted Freeform Locs + Crisp Taper Fade in Blender 5.2!
    - 60 individual twisted cylindrical rope-profile locs (3-lobe bevel profile + 600 deg helix twist + rounded blunt tips)
    - Natural dense rounded afro-loc crown volume, forehead-framing fringe above brows, clean taper fade at temples & drop nape
    - Rich jet-black/espresso PBR loc material with AO crevices & fibrous bump (ZERO grey-banana tentacles!)
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []

    _clear_old_head_hair(char)
    mat_locs = _make_dread_material()
    mat_fade = _make_fade_scalp_material()

    # 1. Clean high-taper fade scalp cap (crisp forehead lineup at Z=1.05, high fade sides Z=0.92, drop nape Z=0.78)
    scalp = _make_scalp_cap(
        "Scalp_Speed_Fade", z_front=1.045, z_side=0.92, z_back=0.78,
        off=0.028, dome_h=0.14, mat=mat_fade, parent=head, col=col,
    )
    char["objects"].append(scalp)

    # 2. Custom 3-lobed twisted rope cross-section profile (creates real helical dreadlock ridges when twisted!)
    prof_pts = []
    n_p = 15
    for i in range(n_p):
        ang = (i / n_p) * 2.0 * math.pi
        r = 0.068 * (1.0 + 0.17 * math.cos(ang * 3.0))
        prof_pts.append((math.cos(ang) * r, math.sin(ang) * r))

    rng = random.Random(707)
    locs = []
    idx = 0

    def add_loc(pts, rad_scale=1.0, twist_turns=2.2):
        nonlocal idx
        n = len(pts)
        # Chunky natural loc radius: snug root -> full organic body -> rounded blunt tip!
        base_r = [0.82, 1.05, 1.08, 0.96, 0.72, 0.35][:n]
        if len(base_r) < n:
            base_r = [0.85 + 0.20 * math.sin((k / max(1, n - 1)) * math.pi) for k in range(n)]
            base_r[-1] = 0.35
        radii = [r * rad_scale * rng.uniform(0.90, 1.12) for r in base_r]
        tilts = [(k / max(1, n - 1)) * twist_turns * 2.0 * math.pi for k in range(n)]
        ob = _sweep_profile_bmesh(
            f"HairLock_SpeedDread_{idx:02d}", pts, radii, tilts,
            prof_pts, mat_locs, head, col, steps=22,
        )
        locs.append(ob)
        char["objects"].append(ob)
        idx += 1

    # Layer A — Dense Crown Core (16 locs in a smooth, natural rounded dome — no bunny peaks!)
    for i in range(16):
        phi = (i / 16.0) * 2.0 * math.pi + rng.uniform(-0.12, 0.12)
        rad0 = 0.07 + (i % 3) * 0.10
        sx, sy = math.sin(phi), -math.cos(phi)  # -Y is front!
        z_peak = 1.50 + rng.uniform(0.01, 0.07)
        reach = 0.64 + rng.uniform(0.04, 0.14)
        drop_z = 1.02 + rng.uniform(-0.06, 0.08) if sy < -0.2 else 0.88 + rng.uniform(-0.10, 0.08)
        w1 = rng.uniform(-0.05, 0.05)
        w2 = rng.uniform(-0.05, 0.05)
        pts = [
            Vector((sx * rad0, sy * rad0 * 0.88, 1.30)),
            Vector((sx * (rad0 + 0.24) + w1, sy * (rad0 + 0.22) * 0.90, z_peak)),
            Vector((sx * (reach * 0.82) - w1, sy * (reach * 0.78), z_peak - 0.12)),
            Vector((sx * reach + w2, sy * (reach * 0.92), drop_z + 0.12)),
            Vector((sx * (reach + 0.03) - w2 * 0.5, sy * (reach * 0.94), drop_z)),
        ]
        add_loc(pts, rad_scale=1.04, twist_turns=2.4)

    # Layer B — Signature Front Forehead Fringe Locs (14 locs framing forehead, bouncing just above brows!)
    for i in range(14):
        u = i / 13.0
        phi = (-0.98 + u * 1.96) + rng.uniform(-0.05, 0.05)
        edge = abs(phi) / 1.0
        z_root = 1.24 + (1.0 - edge) * 0.12
        p0 = head_pt(phi, z_root, off=0.02, dome_h=0.14)
        p1 = head_pt(phi * 0.96, z_root + 0.14 + rng.uniform(0.0, 0.06), off=0.14, dome_h=0.18)
        # Keep center front locs slightly higher (Z=0.92..1.00) so eyes & brows stay 100% expressive!
        tip_z = 0.93 - edge * 0.14 + rng.uniform(-0.04, 0.05)
        drift = rng.uniform(-0.09, 0.09)
        p2 = head_pt(phi + drift * 0.5, (z_root + tip_z) * 0.54, off=0.22 + rng.uniform(0.0, 0.05), dome_h=0.18)
        p3 = head_pt(phi + drift, tip_z + 0.08, off=0.21 + rng.uniform(-0.02, 0.04), dome_h=0.18)
        p4 = head_pt(phi + drift * 1.15, tip_z, off=0.17 + rng.uniform(-0.02, 0.04), dome_h=0.18)
        add_loc([p0, p1, p2, p3, p4], rad_scale=0.94, twist_turns=2.2)

    # Layer C — Mid-Sides & Temples (20 fuller/wider locs framing cheeks like real IShowSpeed photo!)
    for side in (-1, 1):
        for i in range(10):
            u = i / 9.0
            phi = side * (0.94 + u * 1.24) + rng.uniform(-0.05, 0.05)
            z_root = 1.20 + (i % 2) * 0.10
            tip_z = 0.62 + (1.0 - u) * 0.14 + rng.uniform(-0.07, 0.07)
            p0 = head_pt(phi, z_root, off=0.02, dome_h=0.14)
            p1 = head_pt(phi, z_root + 0.09, off=0.18, dome_h=0.16)
            p2 = head_pt(phi + rng.uniform(-0.08, 0.08), (z_root + tip_z) * 0.56, off=0.28 + rng.uniform(0.0, 0.05), dome_h=0.16)
            p3 = head_pt(phi + rng.uniform(-0.10, 0.10), tip_z + 0.08, off=0.26, dome_h=0.16)
            p4 = head_pt(phi + rng.uniform(-0.10, 0.10), tip_z, off=0.21, dome_h=0.16)
            add_loc([p0, p1, p2, p3, p4], rad_scale=0.98, twist_turns=2.3)

    # Layer D — Back Cascade Locs (20 medium locs cascading densely down the back over the drop fade!)
    for row in range(2):
        n_row = 10
        for i in range(n_row):
            u = i / (n_row - 1)
            phi = math.pi + (u - 0.5) * (2.05 + row * 0.25) + rng.uniform(-0.04, 0.04)
            z_root = 1.24 - row * 0.16
            tip_z = 0.60 - row * 0.14 + rng.uniform(-0.06, 0.06)
            p0 = head_pt(phi, z_root, off=0.02, dome_h=0.14)
            p1 = head_pt(phi, z_root + 0.05, off=0.16 + row * 0.02, dome_h=0.16)
            p2 = head_pt(phi + rng.uniform(-0.06, 0.06), (z_root + tip_z) * 0.55, off=0.25 + row * 0.03, dome_h=0.16)
            p3 = head_pt(phi + rng.uniform(-0.07, 0.07), tip_z + 0.09, off=0.23 + row * 0.02, dome_h=0.16)
            p4 = head_pt(phi + rng.uniform(-0.07, 0.07), tip_z, off=0.19, dome_h=0.16)
            add_loc([p0, p1, p2, p3, p4], rad_scale=1.00, twist_turns=2.5)

    return locs


def apply_bacon_pal_hair_blender(char: dict):
    """Build 100% AUTHENTIC Roblox Pal Hair (Bacon Hair) matching the user's reference photo!
    ZERO 'morrinho' (NO tall rounded dome bump on top!):
    - Low, sleek dark-amber scalp hugging the flat Roblox top (dome_h=0.06)
    - Warm golden-amber-chestnut glossy gradient (matching authentic Roblox Bacon Hair color!)
    - Chunky flat-ribbed 'bacon strips' hanging straight down around the face:
      * Unmistakable iconic CENTER forehead lock hanging between the brows
      * Chunky golden-brown side curtain strips hugging cheeks & flaring gently at tips (down to Z=0.45)
      * Flat low-arched crown strips (Z_max ~ 1.38) with zero tall bump
      * Clean stacked back strips
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []

    _clear_old_head_hair(char)
    # Warm golden-chestnut-amber Roblox Pal Hair shader (matching user's Photo #3!)
    mat_bacon = _make_silky_hair_material(
        "Mat_Bacon_PalHair_v3",
        (0.14, 0.052, 0.012),   # deep caramel-chestnut root
        (0.32, 0.135, 0.028),   # iconic golden-amber bacon mid
        (0.46, 0.215, 0.048),   # warm glossy amber highlight tip
        (0.52, 0.26, 0.07),
    )

    # 1. LOW snug scalp cap (dome_h=0.065 -> ZERO morrinho!)
    scalp = _make_scalp_cap(
        "Scalp_Bacon_Base", z_front=1.08, z_side=0.76, z_back=0.58,
        off=0.032, dome_h=0.065, mat=mat_bacon, parent=head, col=col,
    )
    char["objects"].append(scalp)

    # 2. Chunky flat-ribbon 'bacon strip' cross-section (distinct beveled Roblox Pal Hair strip!)
    w_s, h_s = 0.165, 0.062
    prof_pts = [
        (-w_s, -h_s * 0.25),
        (-w_s * 0.72, h_s * 0.72),
        (0.0, h_s * 1.05),
        (w_s * 0.72, h_s * 0.72),
        (w_s, -h_s * 0.25),
        (w_s * 0.72, -h_s * 0.72),
        (0.0, -h_s * 0.80),
        (-w_s * 0.72, -h_s * 0.72),
    ]

    strips = []
    idx = 0

    def add_strip(pts, width_scale=1.0, tilt_deg=0.0, blunt_tip=0.42):
        nonlocal idx
        n = len(pts)
        radii = []
        for k in range(n):
            t = k / max(1, n - 1)
            # Authentic Pal Hair: stays chunky along the length, tapers cleanly only near the blunt-cut tip!
            r = width_scale * (0.90 + 0.14 * math.sin(t * math.pi)) * (1.0 - (1.0 - blunt_tip) * (t ** 3.0))
            radii.append(max(blunt_tip * width_scale * 0.65, r))
        tilts = [math.radians(tilt_deg) for _ in range(n)]
        ob = _sweep_profile_bmesh(
            f"HairLock_Bacon_{idx:02d}", pts, radii, tilts,
            prof_pts, mat_bacon, head, col, steps=20,
        )
        strips.append(ob)
        char["objects"].append(ob)
        idx += 1

    # 1. THE ICONIC CENTER FOREHEAD BACON STRIP (right down the middle of the forehead!)
    add_strip([
        Vector((0.0, 0.05, 1.34)),
        Vector((0.02, -0.34, 1.38)),
        Vector((0.03, -0.66, 1.24)),
        Vector((0.02, -0.71, 1.02)),
        Vector((0.00, -0.69, 0.87)),
    ], width_scale=0.92, tilt_deg=0.0, blunt_tip=0.45)

    # 2. Iconic Parted Front Side-Framing Bacon Strips (framing left & right forehead cleanly like Photo #3!)
    for side in (-1, 1):
        # Inner front cheek curtain (parts out from top, hangs down outside eyes!)
        add_strip([
            Vector((side * 0.14, 0.02, 1.34)),
            Vector((side * 0.44, -0.32, 1.36)),
            Vector((side * 0.64, -0.58, 1.14)),
            Vector((side * 0.72, -0.56, 0.80)),
            Vector((side * 0.74, -0.50, 0.50)),
        ], width_scale=1.08, tilt_deg=side * 28.0, blunt_tip=0.48)
        # Outer front side strip (thick iconic flare beside cheeks!)
        add_strip([
            Vector((side * 0.24, 0.06, 1.33)),
            Vector((side * 0.62, -0.18, 1.33)),
            Vector((side * 0.78, -0.36, 1.04)),
            Vector((side * 0.84, -0.34, 0.72)),
            Vector((side * 0.85, -0.28, 0.45)),
        ], width_scale=1.12, tilt_deg=side * 58.0, blunt_tip=0.50)

    # 3. Sleek Flat-Arched Crown Strips (Z_max = 1.38 — ZERO morrinho bump!)
    for i in range(5):
        u = i / 4.0 - 0.5
        xl = u * 0.82
        add_strip([
            Vector((xl * 0.80, 0.44, 1.24)),
            Vector((xl * 0.90, 0.14, 1.37 - 0.04 * abs(u))),
            Vector((xl * 0.96, -0.20, 1.36 - 0.04 * abs(u))),
            Vector((xl * 1.02, -0.50, 1.24 - 0.06 * abs(u))),
        ], width_scale=1.02, tilt_deg=u * 12.0, blunt_tip=0.55)

    # 4. Chunky Hanging Side Strips (3 per side hugging cleanly down to Z=0.42..0.48!)
    for side in (-1, 1):
        for k, (phi, z_bot, flare) in enumerate([
            (1.38, 0.44, 0.13),
            (1.74, 0.46, 0.14),
            (2.10, 0.48, 0.13),
        ]):
            p = side * phi
            add_strip([
                head_pt(p * 0.90, 1.26, off=0.04, dome_h=0.07),
                head_pt(p, 1.06, off=flare, dome_h=0.07),
                head_pt(p, 0.78, off=flare + 0.03, dome_h=0.07),
                head_pt(p, z_bot + 0.08, off=flare + 0.04, dome_h=0.07),
                head_pt(p, z_bot, off=flare + 0.02, dome_h=0.07),
            ], width_scale=1.10, tilt_deg=side * (78.0 - k * 10.0), blunt_tip=0.52)

    # 5. Clean Flat Stacked Back Strips (6 overlapping strips down to nape Z=0.40)
    for i in range(6):
        u = i / 5.0 - 0.5
        phi = math.pi + u * 2.15
        add_strip([
            head_pt(phi, 1.28, off=0.04, dome_h=0.07),
            head_pt(phi, 1.02, off=0.13, dome_h=0.07),
            head_pt(phi, 0.72, off=0.14, dome_h=0.07),
            head_pt(phi, 0.44, off=0.11, dome_h=0.07),
        ], width_scale=1.16, tilt_deg=u * 24.0, blunt_tip=0.52)

    _apply_sphere_normal_transfer(
        strips, center_local=(0.0, 0.02, 0.86), radius_xyz=(0.94, 0.86, 0.76),
        parent=head, col=col, name_prefix="Bacon",
    )
    return strips


def polish_classic_noob_blender(char: dict):
    """Make pure-blocky classic Roblox avatars (Noob, Baller, c00lkidd, 1x1x1x1) 100% sleek & authentic:
    - Strip trouser hem cuffs at ankles AND sleeve shoulder seams / sleeve cuff bands on upper arms!
    - Zero stray rings, bands, or cloth ridges on pure blocky limbs!
    """
    for side in ("L", "R"):
        # 1. Clean shins (remove thin trouser hem cuff band)
        knee = char.get(f"knee_{side}")
        if knee:
            for ob in list(knee.children):
                if ob.type != "MESH" or "KneeCap" in ob.name or "AnkleBridge" in ob.name:
                    continue
                zs = [(ob.matrix_world @ Vector(c)).z for c in ob.bound_box]
                if (max(zs) - min(zs)) < 0.075 and len(ob.data.vertices) > 100:
                    if ob in char["objects"]:
                        char["objects"].remove(ob)
                    bpy.data.objects.remove(ob, do_unlink=True)
        # 2. Clean upper arms (remove thin shoulder seam strip + lower sleeve ribbed cuff band!)
        for jkey in (f"shoulder_{side}", f"arm_{side}"):
            arm_j = char.get(jkey)
            if not arm_j:
                continue
            for ob in list(arm_j.children):
                if ob.type != "MESH" or any(tag in ob.name for tag in ("Cap", "Bridge", "Acc_", "Plug")):
                    continue
                # Measure height along local Z of the mesh bbox (shoulder seam ~0.03 studs, cuff ~0.10 studs, main upper arm ~0.95 studs!)
                lzs = [c[2] for c in ob.bound_box]
                lz_span = max(lzs) - min(lzs)
                if lz_span < 0.22:
                    if ob in char["objects"]:
                        char["objects"].remove(ob)
                    bpy.data.objects.remove(ob, do_unlink=True)


def _make_silky_hair_material(name: str, col_root, col_mid, col_tip, sheen_tint):
    """Reusable silky Cinema 2.5 stylized hair shader (root->tip gradient + soft sheen, zero noise)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.06
    ramp.color_ramp.elements[0].color = (*col_root, 1.0)
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (*col_tip, 1.0)
    emid = ramp.color_ramp.elements.new(0.48)
    emid.color = (*col_mid, 1.0)

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.0, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.032
    bump.inputs["Distance"].default_value = 0.003

    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.40
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.15
        bsdf.inputs["Coat Roughness"].default_value = 0.35
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.10
        if "Sheen Tint" in bsdf.inputs:
            bsdf.inputs["Sheen Tint"].default_value = (*sheen_tint, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_simple_pbr(name: str, color_rgb, roughness=0.45, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def apply_acorn_bun_blender(char: dict):
    """Authentic Roblox Chestnut Bun ('Acorn Hair') in Blender 5.2:
    Sleek mid-parted chestnut bob framing cheeks + iconic bulbous glossy coiled top-bun with crisp teal tie!
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []
    _clear_old_head_hair(char)
    mat_h = _make_silky_hair_material(
        "Mat_Acorn_Chestnut",
        (0.068, 0.028, 0.012), (0.125, 0.052, 0.022), (0.195, 0.085, 0.036), (0.24, 0.12, 0.06),
    )
    mat_tie = _make_simple_pbr("Mat_Acorn_Tie", (0.04, 0.48, 0.42), roughness=0.48)

    scalp = _make_scalp_cap("Scalp_Acorn", 1.02, 0.72, 0.56, 0.042, 0.17, mat_h, head, col)
    char["objects"].append(scalp)

    w_s, h_s = 0.155, 0.065
    prof = [(-w_s, 0.0), (-w_s * 0.6, h_s * 0.8), (0.0, h_s * 1.08), (w_s * 0.6, h_s * 0.8),
            (w_s, 0.0), (w_s * 0.6, -h_s * 0.6), (0.0, -h_s * 0.7), (-w_s * 0.6, -h_s * 0.6)]
    locks = []
    idx = 0

    def add_l(pts, wsc=1.0, tilt=0.0):
        nonlocal idx
        n = len(pts)
        radii = [max(0.16 * wsc, wsc * (0.82 + 0.24 * math.sin((k / max(1, n - 1)) * math.pi)) * (1.0 - 0.72 * ((k / max(1, n - 1)) ** 2.3))) for k in range(n)]
        tilts = [math.radians(tilt) for _ in range(n)]
        ob = _sweep_profile_bmesh(f"HairLock_Acorn_{idx:02d}", pts, radii, tilts, prof, mat_h, head, col, steps=20)
        locks.append(ob)
        char["objects"].append(ob)
        idx += 1

    # Mid-parted curtain bangs & sleek cheek-framing bob locks
    for side in (-1, 1):
        for k, (p0, p1, zbot, flare) in enumerate([
            (0.08, 0.76, 0.72, 0.11),
            (0.18, 0.96, 0.42, 0.12),
            (0.32, 1.18, 0.28, 0.13),
        ]):
            pts = [
                head_pt(side * p0, 1.38, off=0.04, dome_h=0.18),
                head_pt(side * (p0 + p1) * 0.52, 1.16, off=flare, dome_h=0.18),
                head_pt(side * p1, (1.16 + zbot) * 0.5, off=flare + 0.02, dome_h=0.18),
                head_pt(side * (p1 + 0.04), zbot + 0.08, off=flare, dome_h=0.18),
                head_pt(side * (p1 + 0.02), zbot, off=flare - 0.03, dome_h=0.18),
            ]
            add_l(pts, wsc=0.95 + k * 0.05, tilt=side * (-18.0 + k * 25.0))

    # Sleek chin-length bob back & sides
    for i in range(12):
        u = i / 11.0 - 0.5
        phi = math.pi + u * 3.4
        pts = [
            head_pt(phi, 1.24, off=0.045, dome_h=0.18),
            head_pt(phi, 0.90, off=0.125, dome_h=0.18),
            head_pt(phi, 0.56, off=0.135, dome_h=0.18),
            head_pt(phi, 0.28, off=0.11, dome_h=0.18),
            head_pt(phi, 0.18, off=0.06, dome_h=0.18),
        ]
        add_l(pts, wsc=1.15, tilt=u * 35.0)

    # Iconic plump round "acorn" top-bun + coiled wrap + teal hair tie!
    bun_c = Vector((0.0, 0.16, 1.72))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.38, location=(0, 0, 0))
    bun_core = bpy.context.active_object
    bun_core.name = "Scalp_Acorn_BunCore"
    bun_core.scale = (1.06, 0.98, 0.92)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in bun_core.data.polygons:
        p.use_smooth = True
    bun_core.data.materials.append(mat_h)
    for c_u in list(bun_core.users_collection):
        c_u.objects.unlink(bun_core)
    col.objects.link(bun_core)
    bun_core.parent = head
    bun_core.location = bun_c
    bun_core.visible_shadow = False
    char["objects"].append(bun_core)

    # Spiral wrapped strands hugging the acorn bun for sculptural richness!
    for i in range(5):
        a0 = (i / 5.0) * 2.0 * math.pi
        pts = []
        for s in range(6):
            a = a0 + s * 0.52
            z = bun_c.z - 0.22 + (s / 5.0) * 0.44
            r = 0.38 * math.sqrt(max(0.15, 1.0 - ((z - bun_c.z) / 0.36) ** 2)) + 0.03
            pts.append(Vector((bun_c.x + math.cos(a) * r, bun_c.y + math.sin(a) * r * 0.94, z)))
        add_l(pts, wsc=0.72, tilt=0.0)

    # Teal hair band around base of bun
    bpy.ops.mesh.primitive_torus_add(major_radius=0.30, minor_radius=0.072, major_segments=32, minor_segments=12, location=(0, 0, 0))
    tie = bpy.context.active_object
    tie.name = "Acc_Acorn_HairTie"
    for p in tie.data.polygons:
        p.use_smooth = True
    tie.data.materials.append(mat_tie)
    for c_u in list(tie.users_collection):
        c_u.objects.unlink(tie)
    col.objects.link(tie)
    tie.parent = head
    tie.location = Vector((0.0, 0.14, 1.44))
    tie.rotation_euler = Euler((math.radians(-10), 0, 0), "XYZ")
    tie.visible_shadow = False
    char["objects"].append(tie)

    _apply_sphere_normal_transfer(locks, (0.0, 0.04, 0.88), (0.94, 0.88, 0.82), head, col, "Acorn")
    return locks


def apply_kreek_cap_and_hair_blender(char: dict):
    """KreekCraft Iconic Look in Blender 5.2:
    Signature crimson-red baseball cap worn forward + silky golden-brown messy bangs poking cleanly out beneath!
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []
    _clear_old_head_hair(char)
    mat_h = _make_silky_hair_material(
        "Mat_Kreek_Hair",
        (0.11, 0.055, 0.020), (0.21, 0.115, 0.042), (0.34, 0.195, 0.075), (0.38, 0.24, 0.10),
    )
    mat_cap = _make_simple_pbr("Mat_Kreek_RedCap", (0.58, 0.035, 0.045), roughness=0.72)
    mat_dark = _make_simple_pbr("Mat_Kreek_CapDark", (0.04, 0.04, 0.05), roughness=0.58)
    mat_white = _make_simple_pbr("Mat_Kreek_BadgeWhite", (0.92, 0.92, 0.94), roughness=0.35)

    # 1. Hair base visible on sides & nape below cap + silky poking bangs & side tufts!
    scalp = _make_scalp_cap("Scalp_Kreek", 1.04, 0.78, 0.62, 0.038, 0.12, mat_h, head, col)
    char["objects"].append(scalp)

    w_s, h_s = 0.14, 0.065
    prof = [(-w_s, 0.0), (-w_s * 0.55, h_s * 0.7), (0.0, h_s * 1.1), (w_s * 0.55, h_s * 0.7),
            (w_s, 0.0), (w_s * 0.55, -h_s * 0.65), (0.0, -h_s * 0.75), (-w_s * 0.55, -h_s * 0.65)]
    locks = []
    idx = 0

    def add_l(pts, wsc=1.0, tilt=0.0):
        nonlocal idx
        n = len(pts)
        radii = [max(0.08 * wsc, wsc * (0.78 + 0.30 * math.sin((k / max(1, n - 1)) * math.pi)) * (1.0 - 0.90 * ((k / max(1, n - 1)) ** 2.0))) for k in range(n)]
        tilts = [math.radians(tilt) for _ in range(n)]
        ob = _sweep_profile_bmesh(f"HairLock_Kreek_{idx:02d}", pts, radii, tilts, prof, mat_h, head, col, steps=18)
        locks.append(ob)
        char["objects"].append(ob)
        idx += 1

    # Swept golden-brown bangs peeking under the red visor (above brows!) + tousled side/nape tufts
    for pr, pt, zt, om, wsc in [
        (0.32, -0.45, 0.90, 0.13, 0.92),
        (0.12, -0.10, 0.93, 0.13, 0.85),
        (-0.15, 0.35, 0.92, 0.13, 0.88),
        (-0.42, 0.75, 0.84, 0.14, 0.90),
        (0.55, -0.82, 0.82, 0.14, 0.90),
    ]:
        pm = 0.5 * (pr + pt)
        add_l([head_pt(pr, 1.16, 0.05), head_pt(pm, 1.06, om), head_pt(pt, zt + 0.04, om + 0.02), head_pt(pt * 1.04, zt, om - 0.01)], wsc=wsc)
    for side in (-1, 1):
        for phi in (1.15, 1.48, 1.82):
            p = side * phi
            add_l([head_pt(p, 1.08, 0.05), head_pt(p, 0.86, 0.14), head_pt(p + side * 0.06, 0.64, 0.15), head_pt(p + side * 0.08, 0.56, 0.12)], wsc=0.95, tilt=side * 65.0)
    for i in range(6):
        phi = math.pi + (i / 5.0 - 0.5) * 2.1
        add_l([head_pt(phi, 1.06, 0.05), head_pt(phi, 0.78, 0.14), head_pt(phi, 0.54, 0.13), head_pt(phi, 0.46, 0.09)], wsc=1.05)

    # 2. Iconic KreekCraft Red Baseball Cap (snug fitted cap crown + TRUE forward baseball bill + sleek streamer logo patch!)
    cap_crown = _make_scalp_cap("Acc_Kreek_CapCrown", 1.07, 1.03, 0.99, 0.095, 0.34, mat_cap, head, col)
    char["objects"].append(cap_crown)

    # Top button sitting flush on crown peak
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.075, location=(0, 0, 0))
    btn = bpy.context.active_object
    btn.name = "Acc_Kreek_CapBtn"
    btn.scale = (1.0, 1.0, 0.45)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in btn.data.polygons:
        p.use_smooth = True
    btn.data.materials.append(mat_cap)
    for c_u in list(btn.users_collection):
        c_u.objects.unlink(btn)
    col.objects.link(btn)
    btn.parent = head
    btn.location = Vector((0.0, 0.0, 1.63))
    btn.visible_shadow = False
    char["objects"].append(btn)

    # TRUE forward-only curved baseball cap bill pointing cleanly toward -Y (front, NOT wrap-around sun hat!)
    bm = bmesh.new()
    nu, nv = 24, 8
    grid_t, grid_b = [], []
    for j in range(nv + 1):
        v = j / nv
        rt, rb = [], []
        for i in range(nu + 1):
            u = (i / nu) * 2.0 - 1.0  # -1..+1 across front brow only
            ang = u * 0.72
            r_in = 0.62
            # Smooth rounded baseball bill outline peaking cleanly in center front
            r_out = 1.24 - 0.34 * (u * u)
            rad = r_in + v * (r_out - r_in)
            x = math.sin(ang) * rad * 1.04
            y = -math.cos(ang) * rad * 0.96
            z_top = 1.09 - 0.11 * v - 0.075 * (u * u) * (0.35 + 0.65 * v)
            rt.append(bm.verts.new((x, y, z_top)))
            rb.append(bm.verts.new((x, y, z_top - 0.048)))
        grid_t.append(rt)
        grid_b.append(rb)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid_t[j][i], grid_t[j][i + 1], grid_t[j + 1][i + 1], grid_t[j + 1][i]))
            bm.faces.new((grid_b[j][i + 1], grid_b[j][i], grid_b[j + 1][i], grid_b[j + 1][i + 1]))
    for i in range(nu):
        bm.faces.new((grid_t[nv][i], grid_t[nv][i + 1], grid_b[nv][i + 1], grid_b[nv][i]))
        bm.faces.new((grid_b[0][i], grid_b[0][i + 1], grid_t[0][i + 1], grid_t[0][i]))
    for j in range(nv):
        bm.faces.new((grid_t[j][0], grid_t[j + 1][0], grid_b[j + 1][0], grid_b[j][0]))
        bm.faces.new((grid_t[j + 1][nu], grid_t[j][nu], grid_b[j][nu], grid_b[j + 1][nu]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v_me = bpy.data.meshes.new("M_Kreek_Visor")
    bm.to_mesh(v_me)
    bm.free()
    for p in v_me.polygons:
        p.use_smooth = True
    visor = bpy.data.objects.new("Acc_Kreek_Visor", v_me)
    visor.data.materials.append(mat_cap)
    col.objects.link(visor)
    visor.parent = head
    visor.visible_shadow = False
    char["objects"].append(visor)

    # Sleek framed dark+white emblem patch sitting snugly on Kreek's red cap front!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    patch_bg = bpy.context.active_object
    patch_bg.name = "Acc_Kreek_CapBadgeFrame"
    patch_bg.scale = (0.30, 0.045, 0.20)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev0 = patch_bg.modifiers.new("Bevel", "BEVEL")
    bev0.width = 0.025
    bev0.segments = 2
    patch_bg.data.materials.append(mat_dark)
    for c_u in list(patch_bg.users_collection):
        c_u.objects.unlink(patch_bg)
    col.objects.link(patch_bg)
    patch_bg.parent = head
    patch_bg.location = Vector((0.0, -0.69, 1.30))
    patch_bg.rotation_euler = Euler((math.radians(16), 0, 0), "XYZ")
    patch_bg.visible_shadow = False
    char["objects"].append(patch_bg)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    patch = bpy.context.active_object
    patch.name = "Acc_Kreek_CapBadge"
    patch.scale = (0.22, 0.045, 0.12)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = patch.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.018
    bev.segments = 2
    patch.data.materials.append(mat_white)
    for c_u in list(patch.users_collection):
        c_u.objects.unlink(patch)
    col.objects.link(patch)
    patch.parent = head
    patch.location = Vector((0.0, -0.71, 1.30))
    patch.rotation_euler = Euler((math.radians(16), 0, 0), "XYZ")
    patch.visible_shadow = False
    char["objects"].append(patch)

    _apply_sphere_normal_transfer(locks, (0.0, 0.04, 0.90), (0.92, 0.86, 0.80), head, col, "Kreek")
    return locks


def apply_caseoh_hair_beard_blender(char: dict):
    """CaseOh Cinema 2.5 Upgrade:
    Cohesive fiery ginger swept quiff + neat head-hugging sides + sleek contoured ginger jawline beard (ZERO ear-flare or bumpy balls!).
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []
    _clear_old_head_hair(char)
    mat_g = _make_silky_hair_material(
        "Mat_CaseOh_Ginger",
        (0.22, 0.052, 0.012), (0.42, 0.112, 0.022), (0.58, 0.175, 0.036), (0.65, 0.22, 0.055),
    )
    scalp = _make_scalp_cap("Scalp_CaseOh", 1.04, 0.78, 0.60, 0.038, 0.16, mat_g, head, col)
    char["objects"].append(scalp)

    w_s, h_s = 0.195, 0.064
    prof = [(-w_s, -h_s * 0.12), (-w_s * 0.55, h_s * 0.68), (0.0, h_s * 1.05), (w_s * 0.55, h_s * 0.68),
            (w_s, -h_s * 0.12), (w_s * 0.55, -h_s * 0.65), (0.0, -h_s * 0.75), (-w_s * 0.55, -h_s * 0.65)]
    locks = []
    idx = 0

    def add_l(pts, wsc=1.0, tilt=0.0):
        nonlocal idx
        n = len(pts)
        radii = [max(0.10 * wsc, wsc * (0.80 + 0.26 * math.sin((k / max(1, n - 1)) * math.pi)) * (1.0 - 0.86 * ((k / max(1, n - 1)) ** 2.2))) for k in range(n)]
        tilts = [math.radians(tilt) for _ in range(n)]
        ob = _sweep_profile_bmesh(f"HairLock_CaseOh_{idx:02d}", pts, radii, tilts, prof, mat_g, head, col, steps=20)
        locks.append(ob)
        char["objects"].append(ob)
        idx += 1

    # Overlapping cohesive ginger crown sweep (hugs rounded dome, ZERO gaps or wing-flares!)
    for i in range(7):
        u = i / 6.0 - 0.5
        xl = u * 0.92
        z_arch = 1.50 - 0.12 * (u * u * 4.0)
        add_l([
            Vector((xl * 0.78, 0.36, 1.32)),
            Vector((xl * 0.88, 0.04, z_arch)),
            Vector((xl * 0.92 + 0.05, -0.32, z_arch - 0.06)),
            Vector((xl * 0.94 + 0.08, -0.60, 1.12 - 0.06 * abs(u))),
        ], wsc=1.06, tilt=u * 14.0)

    # Soft swept ginger front bangs framing upper forehead (clear above eyebrows!)
    for pr, pt, zt, om, wsc in [
        (0.32, -0.46, 0.94, 0.095, 0.94),
        (0.12, -0.06, 0.97, 0.105, 0.96),
        (-0.14, 0.32, 0.96, 0.100, 0.94),
        (-0.36, 0.68, 0.90, 0.095, 0.90),
    ]:
        pm = 0.5 * (pr + pt)
        add_l([head_pt(pr, 1.38, 0.04), head_pt(pm, 1.24, om), head_pt(pt, zt + 0.06, om + 0.015), head_pt(pt * 1.03, zt, om - 0.02)], wsc=wsc)

    # Close-hugging neat sides blending cleanly into sideburns (no wide ear-puffs!)
    for side in (-1, 1):
        for phi in (1.12, 1.46, 1.82):
            p = side * phi
            add_l([head_pt(p * 0.92, 1.26, 0.04), head_pt(p, 0.96, 0.082), head_pt(p, 0.68, 0.075), head_pt(p, 0.52, 0.045)], wsc=0.88, tilt=side * 82.0)

    # Clean back taper
    for i in range(6):
        phi = math.pi + (i / 5.0 - 0.5) * 2.1
        add_l([head_pt(phi, 1.24, 0.04), head_pt(phi, 0.86, 0.095), head_pt(phi, 0.52, 0.070)], wsc=1.02)

    # Sleek contoured full ginger jawline beard (hugs jaw snugly, flat front thickness, connects cleanly to sideburns!)
    beard_pts = []
    for i in range(15):
        u = (i / 14.0) * 2.0 - 1.0
        phi = u * 1.28
        z = 0.045 + 0.48 * (abs(u) ** 2.3)
        p = head_pt(phi, z, off=0.024)
        beard_pts.append(p)
    b_prof = [(-0.078, 0.0), (-0.052, 0.062), (0.0, 0.082), (0.052, 0.062), (0.078, 0.0), (0.052, -0.058), (0.0, -0.072), (-0.052, -0.058)]
    b_rads = [0.62 + 0.44 * (1.0 - abs((k / 14.0) * 2.0 - 1.0)) for k in range(15)]
    beard = _sweep_profile_bmesh("Acc_CaseOh_FullBeard", beard_pts, b_rads, [0.0] * 15, b_prof, mat_g, head, col, steps=28)
    char["objects"].append(beard)

    # Subtle flush chin goatee pad blending seamlessly under lower lip
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.18, location=(0, 0, 0))
    chin_b = bpy.context.active_object
    chin_b.name = "Acc_CaseOh_ChinBeard"
    chin_b.scale = (1.85, 0.36, 0.56)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in chin_b.data.polygons:
        p.use_smooth = True
    chin_b.data.materials.append(mat_g)
    for c_u in list(chin_b.users_collection):
        c_u.objects.unlink(chin_b)
    col.objects.link(chin_b)
    chin_b.parent = head
    chin_b.location = Vector((0.0, -0.59, 0.055))
    chin_b.visible_shadow = False
    char["objects"].append(chin_b)

    _apply_sphere_normal_transfer(locks, (0.0, 0.04, 0.88), (0.94, 0.88, 0.82), head, col, "CaseOh")
    return locks


def apply_guest666_horns_blender(char: dict):
    """Add iconic sleek curved dark-crimson Guest 666 demon horns piercing out of his classic cap!"""
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []
    mat_horn = _make_simple_pbr("Mat_Guest666_Horn", (0.16, 0.015, 0.020), roughness=0.26, coat=0.55)
    n_p = 12
    prof = [(math.cos((i / n_p) * 2 * math.pi) * 0.11, math.sin((i / n_p) * 2 * math.pi) * 0.11) for i in range(n_p)]
    horns = []
    for side, tag in ((-1, "L"), (1, "R")):
        pts = [
            Vector((side * 0.42, -0.10, 1.48)),
            Vector((side * 0.68, -0.14, 1.72)),
            Vector((side * 0.80, -0.22, 1.98)),
            Vector((side * 0.72, -0.34, 2.22)),
        ]
        radii = [1.0, 0.76, 0.44, 0.06]
        h = _sweep_profile_bmesh(f"Acc_Guest666_Horn_{tag}", pts, radii, [0.0] * 4, prof, mat_horn, head, col, steps=18)
        horns.append(h)
        char["objects"].append(h)
    return horns


def apply_archer_hair_blender(char: dict):
    """Robin Hood Gamer Style — Lush Cohesive Cinema 2.5 Stylized Swept Chestnut Hair (matches Brian & Bacon!)."""
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []
    _clear_old_head_hair(char)
    mat_h = _make_silky_hair_material(
        "Mat_Archer_Chestnut",
        (0.065, 0.028, 0.012), (0.125, 0.056, 0.023), (0.210, 0.098, 0.040), (0.26, 0.14, 0.065),
    )
    scalp = _make_scalp_cap("Scalp_Archer", 1.04, 0.76, 0.56, 0.042, 0.18, mat_h, head, col)
    char["objects"].append(scalp)

    # Wide lush ribbon profile so crown locks overlap seamlessly with zero spiky finger gaps!
    w_s, h_s = 0.215, 0.068
    prof = [(-w_s, -h_s * 0.10), (-w_s * 0.55, h_s * 0.68), (0.0, h_s * 1.05), (w_s * 0.55, h_s * 0.68),
            (w_s, -h_s * 0.10), (w_s * 0.55, -h_s * 0.65), (0.0, -h_s * 0.75), (-w_s * 0.55, -h_s * 0.65)]
    locks = []
    idx = 0

    def add_l(pts, wsc=1.0, tilt=0.0):
        nonlocal idx
        n = len(pts)
        radii = [max(0.09 * wsc, wsc * (0.82 + 0.26 * math.sin((k / max(1, n - 1)) * math.pi)) * (1.0 - 0.88 * ((k / max(1, n - 1)) ** 2.2))) for k in range(n)]
        tilts = [math.radians(tilt) for _ in range(n)]
        ob = _sweep_profile_bmesh(f"HairLock_Archer_{idx:02d}", pts, radii, tilts, prof, mat_h, head, col, steps=20)
        locks.append(ob)
        char["objects"].append(ob)
        idx += 1

    # 7 overlapping lush diagonal-swept crown locks hugging a smooth heroic dome (ZERO separated upright sticks!)
    for i in range(7):
        u = i / 6.0 - 0.5
        xl = u * 0.98
        z_arch = 1.52 - 0.13 * (u * u * 4.0)
        add_l([
            Vector((xl * 0.80 - 0.06, 0.36, 1.32)),
            Vector((xl * 0.90, 0.02, z_arch)),
            Vector((xl * 0.94 + 0.08, -0.34, z_arch - 0.07)),
            Vector((xl * 0.96 + 0.14, -0.62, 1.08 - 0.08 * abs(u))),
        ], wsc=1.06, tilt=u * 12.0)

    # Stylish heroic side-swept bangs framing forehead cleanly above eyebrows
    for pr, pt, zt, om, wsc, tlt in [
        (0.48, -0.52, 0.91, 0.125, 0.96, 14.0),
        (0.32, -0.18, 0.94, 0.130, 0.94, 8.0),
        (0.16,  0.18, 0.94, 0.125, 0.90, 2.0),
        (0.40,  0.74, 0.86, 0.115, 0.88, -14.0),
        (-0.34, -0.82, 0.84, 0.115, 0.88, 16.0),
    ]:
        pm = 0.5 * (pr + pt)
        add_l([head_pt(pr, 1.38, 0.045), head_pt(pm, 1.24, om), head_pt(pt, zt + 0.06, om + 0.015), head_pt(pt * 1.04, zt, om - 0.02)], wsc=wsc, tilt=tlt)

    # Layered side locks & tidy tapered back
    for side in (-1, 1):
        for phi in (1.12, 1.46, 1.82):
            p = side * phi
            add_l([head_pt(p * 0.92, 1.26, 0.045), head_pt(p, 0.92, 0.105), head_pt(p, 0.62, 0.098), head_pt(p, 0.50, 0.065)], wsc=0.92, tilt=side * 76.0)
    for i in range(6):
        phi = math.pi + (i / 5.0 - 0.5) * 2.1
        add_l([head_pt(phi, 1.26, 0.045), head_pt(phi, 0.84, 0.11), head_pt(phi, 0.50, 0.08)], wsc=1.04)

    _apply_sphere_normal_transfer(locks, (0.0, 0.04, 0.88), (0.94, 0.88, 0.82), head, col, "Archer")
    return locks


def apply_kreek_sleek_cap_blender(char: dict):
    """KreekCraft v5: Official Roblox `kreek_hair.glb` peeking out cleanly under a sleek, low-profile
    curved Crimson Red Baseball Cap (ZERO chunky dome, ZERO flat plank brim, clean white K crest!).
    """
    import roblox_library as rl

    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []

    # 1. Replace old Three.js cap/hair with clean Official Roblox warm-brown hair tucked cleanly UNDER the red cap!
    hair_objs = rl.load_roblox_hair(
        char, "brown_charmer",
        target_width=1.74, target_z_top=1.24, offset=(0.0, 0.08, 0.0), rot_deg=(0, 0, 180),
        scale_xyz=(1.00, 0.94, 0.78),
        val_mult=1.22, sat_mult=1.12, clear_old=True,
    )
    # Matching warm-brown hairline nape/side scalp so hair flows seamlessly out from beneath the cap (zero skin gap!)
    scalp_k = _make_scalp_cap(
        "Scalp_Kreek_Under", 1.05, 0.80, 0.62, 0.045, 0.07,
        _make_simple_pbr("Mat_Kreek_ScalpUnder", (0.20, 0.10, 0.040), roughness=0.48), head, col,
    )
    char["objects"].append(scalp_k)

    # 2. Sleek low-profile Crimson Red Baseball Cap hugging crown cleanly ABOVE hair!
    mat_cap = _make_simple_pbr("Mat_Kreek_RedCap_v5", (0.66, 0.030, 0.040), roughness=0.58, coat=0.10)
    mat_under = _make_simple_pbr("Mat_Kreek_VisorUnder", (0.045, 0.045, 0.052), roughness=0.68)
    mat_white = _make_simple_pbr("Mat_Kreek_CrestWhite", (0.95, 0.96, 0.98), roughness=0.35)

    cap_crown = _make_scalp_cap("Acc_Kreek_CapCrown", 1.04, 0.98, 0.94, 0.148, 0.30, mat_cap, head, col)
    char["objects"].append(cap_crown)

    # Low flush top button
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.068, location=(0, 0, 0))
    btn = bpy.context.active_object
    btn.name = "Acc_Kreek_CapBtn"
    btn.scale = (1.0, 1.0, 0.38)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in btn.data.polygons:
        p.use_smooth = True
    btn.data.materials.append(mat_cap)
    for c_u in list(btn.users_collection):
        c_u.objects.unlink(btn)
    col.objects.link(btn)
    btn.parent = head
    btn.location = Vector((0.0, 0.0, 1.58))
    btn.visible_shadow = False
    char["objects"].append(btn)

    # Curved athletic baseball visor (arches gently down at edges & forward — sleek Nike/NewEra silhouette!)
    bm = bmesh.new()
    nu, nv = 28, 10
    grid_t, grid_b = [], []
    for j in range(nv + 1):
        v = j / nv
        rt, rb = [], []
        for i in range(nu + 1):
            u = (i / nu) * 2.0 - 1.0
            ang = u * 0.78
            r_in = 0.65
            r_out = 1.30 - 0.38 * (u * u)
            rad = r_in + v * (r_out - r_in)
            x = math.sin(ang) * rad * 1.03
            y = -math.cos(ang) * rad * 0.96
            # Natural arched sport visor curve (higher center bridge, gently curving down at temples & tip!)
            z_top = 1.115 - 0.13 * (v ** 1.15) - 0.10 * (u * u) * (0.25 + 0.75 * v)
            rt.append(bm.verts.new((x, y, z_top)))
            rb.append(bm.verts.new((x, y, z_top - 0.036)))
        grid_t.append(rt)
        grid_b.append(rb)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid_t[j][i], grid_t[j][i + 1], grid_t[j + 1][i + 1], grid_t[j + 1][i]))
            bm.faces.new((grid_b[j][i + 1], grid_b[j][i], grid_b[j + 1][i], grid_b[j + 1][i + 1]))
    for i in range(nu):
        bm.faces.new((grid_t[nv][i], grid_t[nv][i + 1], grid_b[nv][i + 1], grid_b[nv][i]))
        bm.faces.new((grid_b[0][i], grid_b[0][i + 1], grid_t[0][i + 1], grid_t[0][i]))
    for j in range(nv):
        bm.faces.new((grid_t[j][0], grid_t[j + 1][0], grid_b[j + 1][0], grid_b[j][0]))
        bm.faces.new((grid_t[j + 1][nu], grid_t[j][nu], grid_b[j][nu], grid_b[j + 1][nu]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v_me = bpy.data.meshes.new("M_Kreek_Visor_v5")
    bm.to_mesh(v_me)
    bm.free()
    for p in v_me.polygons:
        p.use_smooth = True
    visor = bpy.data.objects.new("Acc_Kreek_Visor", v_me)
    visor.data.materials.append(mat_cap)
    col.objects.link(visor)
    visor.parent = head
    visor.visible_shadow = False
    char["objects"].append(visor)

    # Sleek thin rounded dark-oval + white emblem crest hugging front crown (zero blocky rectangle!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.14, depth=0.028, location=(0, 0, 0))
    crest = bpy.context.active_object
    crest.name = "Acc_Kreek_Crest"
    crest.scale = (1.28, 0.88, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in crest.data.polygons:
        p.use_smooth = True
    crest.data.materials.append(mat_under)
    for c_u in list(crest.users_collection):
        c_u.objects.unlink(crest)
    col.objects.link(crest)
    crest.parent = head
    crest.location = Vector((0.0, -0.715, 1.29))
    crest.rotation_euler = Euler((math.radians(72), 0, 0), "XYZ")
    crest.visible_shadow = False
    char["objects"].append(crest)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.092, depth=0.028, location=(0, 0, 0))
    crest_in = bpy.context.active_object
    crest_in.name = "Acc_Kreek_CrestIn"
    crest_in.scale = (1.24, 0.84, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in crest_in.data.polygons:
        p.use_smooth = True
    crest_in.data.materials.append(mat_white)
    for c_u in list(crest_in.users_collection):
        c_u.objects.unlink(crest_in)
    col.objects.link(crest_in)
    crest_in.parent = head
    crest_in.location = Vector((0.0, -0.725, 1.29))
    crest_in.rotation_euler = Euler((math.radians(72), 0, 0), "XYZ")
    crest_in.visible_shadow = False
    char["objects"].append(crest_in)

    return hair_objs


def upgrade_viral_character_in_blender(char: dict):
    """Auto-dispatch Cinema 2.5 v6 Official Roblox Studio hairs/accessories + 360°-clean head fit + Blender sculpted details!
    - `viral_bacon`:   Trimmed Roblox skull fit + 100% Official `bacon_palhair.glb` (centered cleanly, ZERO tilt/poke!)
    - `viral_speed`:   Trimmed Roblox skull fit + fuller rich jet-black braided `speed_dreads.glb` (zero grey dust!) + buzz taper fade!
    - `viral_leah`:    Trimmed Roblox skull fit + snug `lush_wavy_hair.glb` (pastel pink) + properly sized `leah_catphone_2.glb` (`width=1.74`)!
    - `viral_blondie`: Trimmed Roblox skull fit + golden-honey `lush_wavy_hair.glb` (ZERO skull poke front OR back!)
    - `viral_kreek`, `viral_messi`, `viral_mrbeast`, `viral_cr7`: Keep 360°-watertight canonical studio hairstyles & Brian-grade 6-panel embroidered `"K"` cap!
    """
    import viral_accessories_blender as vab
    import roblox_library as rl

    cid = char.get("id", "")
    if cid == "viral_speed":
        # Clean Blender 5.2 3-lobed twisted locs + high taper fade — forehead & eyes 100% open and expressive!
        apply_speed_dreads_blender(char)
    elif cid == "viral_bacon":
        rl.fit_roblox_head_mesh(char, shrink_x=0.86, shrink_y=0.84, shrink_z=0.88)
        # 100% OFFICIAL Roblox Pal Hair (`bacon_palhair.glb`) — dead-center, snug natural height, ZERO skull peek front/back!
        rl.load_roblox_hair(
            char, "bacon_palhair",
            target_width=1.80, target_z_top=1.46, offset=(0.01, -0.01, 0.0), rot_deg=(0, 0, 180),
            scale_xyz=(1.00, 1.04, 1.04),
            val_mult=1.10, sat_mult=1.10, roughness_override=0.40, coat_override=0.18,
            clear_old=True,
        )
    elif cid == "viral_leah":
        rl.fit_roblox_head_mesh(char, shrink_x=0.76, shrink_y=0.68, shrink_z=0.80)
        rl.load_roblox_hair(
            char, "lush_wavy_hair",
            target_width=1.84, target_z_top=1.42, offset=(0.0, -0.04, 0.0), rot_deg=(0, 0, 0),
            scale_xyz=(1.02, 1.12, 1.00),
            tint_rgb=(1.0, 0.56, 0.78), tint_mode="MULTIPLY", tint_fac=0.92,
            val_mult=1.08, sat_mult=0.42, roughness_override=0.38, coat_override=0.18,
            clear_old=True,
        )
        # Properly proportioned snug cat-ear headphones hugging her head & crown cleanly (NOT oversized!)
        rl.load_roblox_accessory(
            char, "leah_catphone_2",
            target_width=1.80, target_z_center=1.04, offset=(0.0, -0.05, 0.0), rot_deg=(0, 0, 0),
            scale_xyz=(1.00, 1.00, 0.96),
            roughness_override=0.30, coat_override=0.38,
        )
    elif cid == "viral_blondie":
        rl.fit_roblox_head_mesh(char, shrink_x=0.74, shrink_y=0.66, shrink_z=0.78)
        rl.load_roblox_hair(
            char, "lush_wavy_hair",
            target_width=1.88, target_z_top=1.42, offset=(0.0, -0.05, 0.0), rot_deg=(0, 0, 0),
            scale_xyz=(1.04, 1.16, 1.00),
            tint_rgb=(1.0, 0.88, 0.56), tint_mode="MULTIPLY", tint_fac=0.62,
            val_mult=1.12, sat_mult=1.18, roughness_override=0.36, coat_override=0.20,
            back_drape_out=0.34,
            clear_old=True,
        )
    elif cid in ("viral_noob", "viral_baller", "viral_c00lkidd", "viral_1x1x1x1"):
        polish_classic_noob_blender(char)

    if cid == "viral_caseoh":
        vab.apply_beard_blender(char, (0.48, 0.14, 0.03), "CaseOh", full_jaw=True, mustache=False, thick=0.92)
    elif cid == "viral_guest":
        apply_guest666_horns_blender(char)
    elif cid == "viral_cr7":
        vab.apply_cr7_details_blender(char)
    elif cid == "viral_messi":
        vab.apply_messi_details_blender(char)
    elif cid == "viral_mrbeast":
        vab.apply_mrbeast_details_blender(char)
    elif cid == "viral_cleetus":
        vab.apply_cleetus_cowboy_hat_blender(char)
    elif cid == "viral_baller":
        vab.apply_baller_dodgeball_blender(char)
    elif cid == "viral_c00lkidd":
        vab.apply_c00lkidd_sword_blender(char)
    elif cid == "viral_1x1x1x1":
        vab.apply_1x1x1x1_blender(char)
    elif cid == "viral_bunny_npc":
        vab.apply_bunny_npc_blender(char)
