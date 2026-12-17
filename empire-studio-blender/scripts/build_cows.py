"""Build photorealistic, anatomically organic Holstein Cattle assets for Empire Studios:
1. assets/creatures/cow_calf.blend       — Cute spotted baby calf (~0.76m shoulder height, poseable)
2. assets/creatures/giant_bull_cow.blend — Massive towering horned Holstein cow (~2.45m shoulder height,
                                           poseable head/neck/jaw/ears/legs/tail + long glossy wet pink tongue!)

Uses metaball/organic muscle-mass union -> Voxel Remesh -> Corrective Smooth -> Subsurf
for seamless, realistic organic animal anatomy (zero glued-sphere seams!), plus procedural
3D Holstein cow-hide fur shader, pebbled wet muzzle shader, curved ringed horns, and glossy 3-layer eyes.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def smooth_mesh(obj):
    if obj.type == "MESH" and obj.data and len(obj.data.polygons) > 0:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))


def make_holstein_hide_mat(name: str, spot_scale: float = 1.65, spot_seed: float = 0.0, black_thresh: float = 0.50):
    """Realistic 3D-mapped Holstein black-and-white short-fur cow hide (seamless over remeshed bodies!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Organic cow-patch pattern: distorted 3D noise with crisp-yet-soft furry border
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (spot_seed * 3.7, spot_seed * 1.9, spot_seed * 2.3)
    mp.inputs["Scale"].default_value = (1.15, 0.85, 1.05)  # Slight elongation along body
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise_spots = nt.nodes.new("ShaderNodeTexNoise")
    noise_spots.inputs["Scale"].default_value = spot_scale
    noise_spots.inputs["Detail"].default_value = 4.5
    noise_spots.inputs["Roughness"].default_value = 0.52
    noise_spots.inputs["Distortion"].default_value = 0.42
    nt.links.new(mp.outputs["Vector"], noise_spots.inputs["Vector"])

    ramp_spots = nt.nodes.new("ShaderNodeValToRGB")
    ramp_spots.color_ramp.elements[0].position = max(0.05, black_thresh - 0.012)
    ramp_spots.color_ramp.elements[0].color = (0.008, 0.008, 0.009, 1.0)  # Crisp deep Holstein black
    ramp_spots.color_ramp.elements[1].position = min(0.95, black_thresh + 0.012)
    ramp_spots.color_ramp.elements[1].color = (0.85, 0.82, 0.77, 1.0)     # Clean warm cream-white fur
    nt.links.new(noise_spots.outputs["Fac"], ramp_spots.inputs["Fac"])

    # Subtle natural fur shading variation (light enough to preserve crisp black/white contrast!)
    noise_var = nt.nodes.new("ShaderNodeTexNoise")
    noise_var.inputs["Scale"].default_value = 14.0
    noise_var.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise_var.inputs["Vector"])

    mix_var = nt.nodes.new("ShaderNodeMix")
    mix_var.data_type = "RGBA"
    mix_var.blend_type = "MULTIPLY"
    mix_var.inputs["Factor"].default_value = 0.08
    nt.links.new(ramp_spots.outputs["Color"], mix_var.inputs["A"])
    nt.links.new(noise_var.outputs["Color"], mix_var.inputs["B"])
    nt.links.new(mix_var.outputs["Result"], bsdf.inputs["Base Color"])

    # Fine short-coat fur micro-bump (stretched slightly along gravity/body)
    mp_fur = nt.nodes.new("ShaderNodeMapping")
    mp_fur.inputs["Scale"].default_value = (1.0, 0.45, 1.8)
    nt.links.new(tc.outputs["Object"], mp_fur.inputs["Vector"])

    fur_noise = nt.nodes.new("ShaderNodeTexNoise")
    fur_noise.inputs["Scale"].default_value = 68.0
    fur_noise.inputs["Detail"].default_value = 10.0
    fur_noise.inputs["Roughness"].default_value = 0.72
    nt.links.new(mp_fur.outputs["Vector"], fur_noise.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(fur_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.62
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.45
    if "Sheen Roughness" in bsdf.inputs:
        bsdf.inputs["Sheen Roughness"].default_value = 0.55
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.05
    return mat


def make_solid_fur_mat(name: str, color_rgba, roughness: float = 0.62):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 75.0
    n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = color_rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.40
    return mat


def make_muzzle_mat(name: str, pink_tint=(0.56, 0.27, 0.27, 1.0), dark_mottle=(0.14, 0.10, 0.10, 1.0), mottle_amt=0.35):
    """Moist, pebbled realistic cow snout with natural mottled pigmentation & damp sheen."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Mottled nose pigmentation
    n_col = nt.nodes.new("ShaderNodeTexNoise")
    n_col.inputs["Scale"].default_value = 5.5
    n_col.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_col.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = dark_mottle
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = pink_tint
    nt.links.new(n_col.outputs["Fac"], ramp.inputs["Fac"])
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs["Factor"].default_value = mottle_amt
    mix_c.inputs["A"].default_value = pink_tint
    nt.links.new(ramp.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    # Pebbled wet leather nose pores (Voronoi)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 52.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.20
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.25
        bsdf.inputs["Subsurface Scale"].default_value = 0.025
    return mat


def make_wet_tongue_mat(name: str):
    """Glossy, wet, rough-papillae realistic cow tongue (pink/coral with heavy saliva clearcoat!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 78.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Base Color"].default_value = (0.66, 0.16, 0.20, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.12
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.35
        bsdf.inputs["Subsurface Scale"].default_value = 0.03
    return mat


def make_horn_mat(name: str):
    """Realistic keratin cow horn: warm ivory base transitioning to dark charcoal tips with growth rings."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.48, 0.39, 0.26, 1.0)  # Warm aged ivory base
    e_mid = ramp.color_ramp.elements.new(0.62)
    e_mid.color = (0.16, 0.12, 0.09, 1.0)                        # Dark horn brown
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.03, 0.025, 0.022, 1.0)  # Charcoal horn tip
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 14.0
    wave.inputs["Distortion"].default_value = 2.5
    nt.links.new(tc.outputs["Generated"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(wave.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.36
    return mat


def make_hoof_mat(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.038, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.38
    return mat


def make_eye_mats(prefix: str, angry_amber: bool = False):
    sclera = bpy.data.materials.new(f"{prefix}_Sclera")
    sclera.use_nodes = True
    b = sclera.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.82, 0.78, 0.72, 1.0)
    b.inputs["Roughness"].default_value = 0.10
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.9

    iris = bpy.data.materials.new(f"{prefix}_Iris")
    iris.use_nodes = True
    bi = iris.node_tree.nodes.get("Principled BSDF")
    bi.inputs["Base Color"].default_value = (0.09, 0.04, 0.015, 1.0) if not angry_amber else (0.14, 0.045, 0.015, 1.0)
    bi.inputs["Roughness"].default_value = 0.04
    if "Coat Weight" in bi.inputs:
        bi.inputs["Coat Weight"].default_value = 1.0
        bi.inputs["Coat Roughness"].default_value = 0.02

    pupil = bpy.data.materials.new(f"{prefix}_Pupil")
    pupil.use_nodes = True
    bp = pupil.node_tree.nodes.get("Principled BSDF")
    bp.inputs["Base Color"].default_value = (0.005, 0.005, 0.006, 1.0)
    bp.inputs["Roughness"].default_value = 0.02
    if "Coat Weight" in bp.inputs:
        bp.inputs["Coat Weight"].default_value = 1.0
        bp.inputs["Coat Roughness"].default_value = 0.01
    return sclera, iris, pupil


def build_organic_voxel_part(name: str, parts_spec, voxel_size: float, smooth_iters: int, mat, col):
    """Fuse multiple sculpted/ellipsoid muscle masses into ONE seamless organic mesh via Voxel Remesh + Smooth."""
    objs = []
    for i, spec in enumerate(parts_spec):
        kind = spec.get("kind", "sphere")
        loc = spec["loc"]
        scale = spec["scale"]
        rot = spec.get("rot", (0, 0, 0))
        if kind == "sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=loc)
        elif kind == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=2.0, location=loc)
        o = bpy.context.active_object
        o.scale = scale
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        objs.append(o)

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    merged = bpy.context.active_object
    merged.name = name

    # Fuse seamlessly with Voxel Remesh + Corrective Smooth!
    rem = merged.modifiers.new("Remesh", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = voxel_size
    rem.use_smooth_shade = True

    sm = merged.modifiers.new("Smooth", "SMOOTH")
    sm.factor = 0.55
    sm.iterations = smooth_iters

    bpy.ops.object.modifier_apply(modifier="Remesh")
    bpy.ops.object.modifier_apply(modifier="Smooth")
    smooth_mesh(merged)

    if mat:
        merged.data.materials.clear()
        merged.data.materials.append(mat)
    link_only(merged, col)
    return merged


def build_curved_loft(name: str, ring_specs, mat, col, cap_ends=True):
    """Build a smooth organic curved tube/horn/tongue/tail from a list of (center, rx, ry, rot_x_deg, rot_y_deg, rot_z_deg)."""
    bm = bmesh.new()
    segs = 18
    rings = []
    for center, rx, ry, rot_deg in ring_specs:
        c = Vector(center)
        rot_m = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
        ring = []
        for s in range(segs):
            th = (2.0 * math.pi * s) / segs
            p_local = Vector((math.cos(th) * rx, math.sin(th) * ry, 0.0))
            v = bm.verts.new(c + rot_m @ p_local)
            ring.append(v)
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
    smooth_mesh(obj)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    if mat:
        obj.data.materials.append(mat)
    return obj


def build_cow_ear(name: str, side: int, scale_f: float, hide_mat, inner_mat, col):
    """Sculpted broad leaf-shaped floppy cow ear (dark/spotted fur outside, soft pink inner hollow)."""
    bm = bmesh.new()
    segs = 16
    # Broad, natural leaf-shaped bovine ear drooping softly outward & slightly down
    profile = [
        (0.00, 0.048, 0.052, 0.00, 0.00),
        (0.11, 0.075, 0.095, 0.025, -0.020),
        (0.26, 0.082, 0.118, 0.045, -0.055),
        (0.41, 0.068, 0.092, 0.050, -0.095),
        (0.52, 0.038, 0.048, 0.040, -0.125),
        (0.58, 0.010, 0.012, 0.025, -0.140),
    ]
    rings = []
    for dist, thick_y, height_z, fwd_y, drop_z in profile:
        ring = []
        for s in range(segs):
            th = (2.0 * math.pi * s) / segs
            # Thin flat leaf cross-section: narrow in Y (front-back), tall in Z (top-bottom)!
            y_val = math.cos(th) * thick_y * 0.55
            z_val = math.sin(th) * height_z
            if y_val < 0:
                y_val *= 0.45  # Concave inner ear hollow facing forward (-Y)
            v = bm.verts.new(Vector((
                side * dist * scale_f,
                (y_val - fwd_y) * scale_f,
                (z_val + drop_z) * scale_f,
            )))
            ring.append(v)
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]) if side > 0 else (r0[sn], r0[s], r1[s], r1[sn]))
            # Only small inner-lower hollow gets subtle pink; outer/top rim stays furry black/white!
            if 0.35 * segs < s < 0.65 * segs and 1 <= i <= 3:
                f.material_index = 1
    bm.faces.new(rings[-1] if side > 0 else list(reversed(rings[-1])))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
    smooth_mesh(obj)
    obj.modifiers.new("Subsurf", "SUBSURF").render_levels = 2
    obj.data.materials.append(hide_mat)
    obj.data.materials.append(inner_mat)
    return obj


def build_realistic_eye(prefix: str, side: int, radius: float, mats, col, angry: bool = False):
    """3-layer realistic glossy cow eye (sclera + dark iris + horizontal bovine pupil + upper eyelid)."""
    sclera_m, iris_m, pupil_m = mats
    root = bpy.data.objects.new(f"{prefix}_EyePivot_{'L' if side > 0 else 'R'}", None)
    link_only(root, col)

    # Eyeball sclera
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=radius, location=(0, 0, 0))
    ball = bpy.context.active_object
    ball.name = f"{prefix}_EyeBall_{'L' if side > 0 else 'R'}"
    smooth_mesh(ball)
    ball.data.materials.append(sclera_m)
    link_only(ball, col)
    ball.parent = root

    # Glossy large dark-brown iris dome facing -Y (front) + slightly outward along side*X
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius * 0.84, location=(side * radius * 0.24, -radius * 0.34, 0))
    ir = bpy.context.active_object
    ir.name = f"{prefix}_EyeIris_{'L' if side > 0 else 'R'}"
    ir.scale = (0.85, 0.75, 0.92)
    smooth_mesh(ir)
    ir.data.materials.append(iris_m)
    link_only(ir, col)
    ir.parent = root

    # Deep black glossy pupil
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=radius * 0.56, location=(side * radius * 0.35, -radius * 0.55, 0))
    pu = bpy.context.active_object
    pu.name = f"{prefix}_EyePupil_{'L' if side > 0 else 'R'}"
    pu.scale = (0.78, 0.58, 0.72)
    smooth_mesh(pu)
    pu.data.materials.append(pupil_m)
    link_only(pu, col)
    pu.parent = root

    return root


def build_cow_leg(prefix: str, tag: str, hip_loc, leg_len: float, thickness: float, is_front: bool, hide_mat, hoof_mat, col):
    """Organic remeshed cow leg with muscular thigh/shoulder, bony knee/hock, slender cannon, fetlock & dark cloven hoof."""
    pivot = bpy.data.objects.new(f"{prefix}_Leg_{tag}", None)
    link_only(pivot, col)
    pivot.location = Vector(hip_loc)

    s = leg_len
    t = thickness
    if is_front:
        parts = [
            {"loc": (0, 0.0, -0.08 * s), "scale": (1.18 * t, 1.35 * t, 0.26 * s)},   # Upper forearm
            {"loc": (0, 0.02 * s, -0.34 * s), "scale": (0.82 * t, 0.92 * t, 0.22 * s)},
            {"loc": (0, 0.01 * s, -0.52 * s), "scale": (0.76 * t, 0.82 * t, 0.11 * s)},  # Knee
            {"loc": (0, 0.02 * s, -0.72 * s), "scale": (0.58 * t, 0.64 * t, 0.22 * s)},  # Cannon bone
            {"loc": (0, 0.04 * s, -0.89 * s), "scale": (0.64 * t, 0.70 * t, 0.09 * s)},  # Fetlock
        ]
    else:
        parts = [
            {"loc": (0, 0.02 * s, -0.10 * s), "scale": (1.28 * t, 1.55 * t, 0.28 * s)},  # Muscular thigh
            {"loc": (0, 0.08 * s, -0.36 * s), "scale": (0.88 * t, 1.05 * t, 0.22 * s), "rot": (-14, 0, 0)},
            {"loc": (0, 0.14 * s, -0.53 * s), "scale": (0.76 * t, 0.92 * t, 0.12 * s)},  # Hock joint
            {"loc": (0, 0.09 * s, -0.73 * s), "scale": (0.60 * t, 0.68 * t, 0.22 * s), "rot": (12, 0, 0)},
            {"loc": (0, 0.06 * s, -0.89 * s), "scale": (0.65 * t, 0.72 * t, 0.09 * s)},
        ]

    leg_mesh = build_organic_voxel_part(f"{prefix}_LegMesh_{tag}", parts, voxel_size=max(0.012, 0.16 * t), smooth_iters=8, mat=hide_mat, col=col)
    leg_mesh.parent = pivot

    # Cloven dark hoof (two slightly separated toes!)
    y_hoof = 0.04 * s if is_front else 0.06 * s
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.42 * t, depth=0.11 * s, location=(side * 0.30 * t, y_hoof - 0.14 * t, -0.955 * s))
        toe = bpy.context.active_object
        toe.name = f"{prefix}_Hoof_{tag}_{'L' if side > 0 else 'R'}"
        toe.scale = (0.95, 1.48, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        smooth_mesh(toe)
        toe.data.materials.append(hoof_mat)
        link_only(toe, col)
        toe.parent = pivot

    return pivot


def build_cow(
    name: str,
    is_calf: bool,
    save_path: Path,
):
    """Build either the adorable spotted baby calf OR the massive intimidating horned giant cow!
    Faces -Y (towards camera at -Y, matching canonical Empire Studios avatars!).
    Feet sit cleanly at Z = 0.0.
    """
    ed.clear_scene()
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)

    root = bpy.data.objects.new(f"{name}_Root", None)
    link_only(root, col)

    if is_calf:
        # Adorable ~0.78m shoulder height Holstein baby calf!
        S = 0.56
        hide_mat = make_holstein_hide_mat(f"{name}_Hide", spot_scale=2.2, spot_seed=1.4, black_thresh=0.46)
        muzzle_mat = make_muzzle_mat(f"{name}_Muzzle", pink_tint=(0.66, 0.34, 0.34, 1.0), mottle_amt=0.18)
        ear_in_mat = make_solid_fur_mat(f"{name}_EarInner", (0.62, 0.32, 0.32, 1.0), roughness=0.55)
        tail_tuft_mat = make_solid_fur_mat(f"{name}_TailTuft", (0.02, 0.02, 0.02, 1.0), roughness=0.72)
        eye_mats = make_eye_mats(name, angry_amber=False)
        hoof_mat = make_hoof_mat(f"{name}_Hoof")
        horn_mat = make_horn_mat(f"{name}_Horn")
        vox = 0.015
    else:
        # GIANT towering ~2.45m shoulder height muscular horned Holstein mama/papa cow!
        S = 1.62
        hide_mat = make_holstein_hide_mat(f"{name}_Hide", spot_scale=1.15, spot_seed=4.8, black_thresh=0.51)
        muzzle_mat = make_muzzle_mat(f"{name}_Muzzle", pink_tint=(0.54, 0.25, 0.26, 1.0), dark_mottle=(0.10, 0.08, 0.08, 1.0), mottle_amt=0.45)
        ear_in_mat = make_solid_fur_mat(f"{name}_EarInner", (0.50, 0.24, 0.24, 1.0), roughness=0.58)
        tail_tuft_mat = make_solid_fur_mat(f"{name}_TailTuft", (0.018, 0.018, 0.018, 1.0), roughness=0.70)
        eye_mats = make_eye_mats(name, angry_amber=True)
        hoof_mat = make_hoof_mat(f"{name}_Hoof")
        horn_mat = make_horn_mat(f"{name}_Horn")
        tongue_mat = make_wet_tongue_mat(f"{name}_Tongue")
        vox = 0.032

    body_pivot = bpy.data.objects.new(f"{name}_Body", None)
    link_only(body_pivot, col)
    body_pivot.parent = root

    # Proportions (facing -Y, Z=0 is ground)
    leg_len = 0.78 * S if is_calf else 0.82 * S
    body_z = leg_len + 0.24 * S
    chest_y = -0.38 * S
    rump_y = 0.44 * S

    # 1. SEAMLESS ORGANIC TORSO + MUSCULAR SHOULDERS + HIPS + NECK + DEWLAP!
    torso_parts = [
        # Barrel ribcage
        {"loc": (0, 0.02 * S, body_z), "scale": (0.34 * S, 0.56 * S, 0.35 * S)},
        # Broad muscular chest / brisket
        {"loc": (0, chest_y, body_z + 0.04 * S), "scale": (0.32 * S, 0.34 * S, 0.36 * S)},
        # Prominent wither / shoulder hump (huge & intimidating on giant cow!)
        {"loc": (0, chest_y + 0.08 * S, body_z + (0.28 if is_calf else 0.36) * S),
         "scale": (0.22 * S, 0.28 * S, (0.18 if is_calf else 0.26) * S)},
        # Muscular hindquarters / rump
        {"loc": (0, rump_y, body_z + 0.06 * S), "scale": (0.33 * S, 0.34 * S, 0.34 * S)},
        # Pelvic hip bones
        {"loc": (-0.20 * S, rump_y - 0.08 * S, body_z + 0.20 * S), "scale": (0.15 * S, 0.18 * S, 0.16 * S)},
        {"loc": (0.20 * S, rump_y - 0.08 * S, body_z + 0.20 * S), "scale": (0.15 * S, 0.18 * S, 0.16 * S)},
        # Lower belly curve
        {"loc": (0, 0.08 * S, body_z - 0.18 * S), "scale": (0.30 * S, 0.44 * S, 0.22 * S)},
        # Thick arched muscular neck transitioning forward to head pivot
        {"loc": (0, chest_y - 0.22 * S, body_z + 0.18 * S),
         "scale": ((0.19 if is_calf else 0.25) * S, 0.32 * S, (0.24 if is_calf else 0.32) * S),
         "rot": (24, 0, 0)},
        # Dewlap fold hanging below throat (classic bovine silhouette!)
        {"loc": (0, chest_y - 0.18 * S, body_z - 0.10 * S),
         "scale": (0.11 * S, 0.24 * S, 0.22 * S),
         "rot": (-18, 0, 0)},
    ]
    torso_obj = build_organic_voxel_part(f"{name}_TorsoMesh", torso_parts, voxel_size=vox, smooth_iters=10, mat=hide_mat, col=col)
    torso_obj.parent = body_pivot

    # Subtle udder on giant mama cow (adds instant unmistakable "mama cow" silhouette!)
    if not is_calf:
        udder_mat = make_muzzle_mat(f"{name}_Udder", pink_tint=(0.68, 0.44, 0.44, 1.0), mottle_amt=0.08)
        udder_parts = [
            {"loc": (0, rump_y - 0.14 * S, body_z - 0.28 * S), "scale": (0.18 * S, 0.22 * S, 0.15 * S)},
            {"loc": (-0.07 * S, rump_y - 0.18 * S, body_z - 0.41 * S), "scale": (0.032 * S, 0.032 * S, 0.07 * S)},
            {"loc": (0.07 * S, rump_y - 0.18 * S, body_z - 0.41 * S), "scale": (0.032 * S, 0.032 * S, 0.07 * S)},
            {"loc": (-0.06 * S, rump_y - 0.08 * S, body_z - 0.40 * S), "scale": (0.030 * S, 0.030 * S, 0.065 * S)},
            {"loc": (0.06 * S, rump_y - 0.08 * S, body_z - 0.40 * S), "scale": (0.030 * S, 0.030 * S, 0.065 * S)},
        ]
        udder = build_organic_voxel_part(f"{name}_UdderMesh", udder_parts, voxel_size=0.025, smooth_iters=6, mat=udder_mat, col=col)
        udder.parent = body_pivot

    # 2. ARTICULATED 4 LEGS (feet cleanly resting at Z = 0.0, shoulders tucked organically into chest!)
    leg_t = 0.088 * S if is_calf else 0.120 * S
    leg_specs = [
        ("FL", (0.19 * S, chest_y + 0.05 * S, leg_len + 0.04 * S), True),
        ("FR", (-0.19 * S, chest_y + 0.05 * S, leg_len + 0.04 * S), True),
        ("BL", (0.20 * S, rump_y - 0.04 * S, leg_len + 0.04 * S), False),
        ("BR", (-0.20 * S, rump_y - 0.04 * S, leg_len + 0.04 * S), False),
    ]
    for tag, hloc, is_f in leg_specs:
        lp = build_cow_leg(name, tag, hloc, leg_len + 0.04 * S, leg_t, is_f, hide_mat, hoof_mat, col)
        lp.parent = body_pivot

    # 3. HEAD PIVOT + ORGANIC SCULPTED BOVINE SKULL + WET PEBBLED MUZZLE + NOSTRILS + EYES + EARS + HORNS!
    head_pivot = bpy.data.objects.new(f"{name}_Head", None)
    link_only(head_pivot, col)
    head_pivot.parent = body_pivot
    head_pivot.location = Vector((0, chest_y - 0.42 * S, body_z + (0.34 if is_calf else 0.30) * S))

    hs = 1.24 * S if is_calf else 1.04 * S  # Cute slightly bigger head on baby calf!

    # Skull & cheeks (hide material)
    skull_parts = [
        # Cranium / forehead poll
        {"loc": (0, 0.02 * hs, 0.10 * hs), "scale": (0.19 * hs, 0.22 * hs, 0.18 * hs)},
        # Broad bovine forehead bridge tapering down toward nose
        {"loc": (0, -0.14 * hs, 0.02 * hs), "scale": (0.16 * hs, 0.24 * hs, 0.15 * hs), "rot": (24, 0, 0)},
        # Cheeks / jawbone sides
        {"loc": (0.12 * hs, -0.04 * hs, -0.04 * hs), "scale": (0.11 * hs, 0.18 * hs, 0.13 * hs)},
        {"loc": (-0.12 * hs, -0.04 * hs, -0.04 * hs), "scale": (0.11 * hs, 0.18 * hs, 0.13 * hs)},
        # Eye-socket bony brow ridges (fierce & heavy on giant cow, soft & cute on calf!)
        {"loc": (0.15 * hs, -0.10 * hs, 0.11 * hs), "scale": (0.075 * hs, 0.095 * hs, (0.045 if is_calf else 0.068) * hs),
         "rot": (0, (0 if is_calf else -16), 0)},
        {"loc": (-0.15 * hs, -0.10 * hs, 0.11 * hs), "scale": (0.075 * hs, 0.095 * hs, (0.045 if is_calf else 0.068) * hs),
         "rot": (0, (0 if is_calf else 16), 0)},
        # Lower chin base
        {"loc": (0, -0.16 * hs, -0.12 * hs), "scale": (0.12 * hs, 0.19 * hs, 0.09 * hs), "rot": (16, 0, 0)},
    ]
    skull_obj = build_organic_voxel_part(f"{name}_SkullMesh", skull_parts, voxel_size=max(0.012, 0.022 * hs), smooth_iters=9, mat=hide_mat, col=col)
    skull_obj.parent = head_pivot

    # Broad damp pebbled cow snout / muzzle
    muzzle_parts = [
        {"loc": (0, -0.34 * hs, -0.07 * hs), "scale": (0.165 * hs, 0.135 * hs, 0.125 * hs)},
        {"loc": (0.08 * hs, -0.36 * hs, -0.05 * hs), "scale": (0.085 * hs, 0.095 * hs, 0.085 * hs)},
        {"loc": (-0.08 * hs, -0.36 * hs, -0.05 * hs), "scale": (0.085 * hs, 0.095 * hs, 0.085 * hs)},
        {"loc": (0, -0.34 * hs, -0.13 * hs), "scale": (0.135 * hs, 0.11 * hs, 0.065 * hs)},  # Upper lip pad
    ]
    muzzle_obj = build_organic_voxel_part(f"{name}_MuzzleMesh", muzzle_parts, voxel_size=max(0.010, 0.018 * hs), smooth_iters=8, mat=muzzle_mat, col=col)
    muzzle_obj.parent = head_pivot

    # Flared dark nostrils clearly visible on the pebbled snout!
    nostril_mat = make_hoof_mat(f"{name}_NostrilDark")
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.034 * hs,
                                             location=(side * 0.086 * hs, -0.456 * hs, -0.056 * hs))
        nos = bpy.context.active_object
        nos.name = f"{name}_Nostril_{'L' if side > 0 else 'R'}"
        nos.scale = (0.76, 0.36, 1.08)
        nos.rotation_euler = Euler((math.radians(8), math.radians(side * 22), math.radians(side * -22)), "XYZ")
        smooth_mesh(nos)
        nos.data.materials.append(nostril_mat)
        link_only(nos, col)
        nos.parent = head_pivot

    # Glossy 3-layer realistic eyes + eyelids
    eye_r = (0.056 if is_calf else 0.048) * hs
    for side in (-1, 1):
        ep = build_realistic_eye(name, side, eye_r, eye_mats, col, angry=(not is_calf))
        ep.parent = head_pivot
        ep.location = Vector((side * 0.165 * hs, -0.138 * hs, 0.058 * hs))

        # Sculpted upper eyelid: high & open for adorable bright-eyed baby calf, low & fierce for giant cow!
        lid_z_off = (0.044 if is_calf else 0.018) * hs
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=eye_r * 1.12,
                                             location=(side * 0.165 * hs, -0.138 * hs, 0.058 * hs + lid_z_off))
        lid = bpy.context.active_object
        lid.name = f"{name}_Eyelid_{'L' if side > 0 else 'R'}"
        lid.scale = (1.02, 1.02, 0.45 if is_calf else 0.76)
        if not is_calf:
            lid.rotation_euler = Euler((math.radians(14), math.radians(side * -24), 0), "XYZ")
        smooth_mesh(lid)
        lid.data.materials.append(hide_mat)
        link_only(lid, col)
        lid.parent = head_pivot

    # Articulated broad floppy ears! (Use dark hide outer color so ears read cleanly as real Holstein ears!)
    ear_outer_mat = make_solid_fur_mat(f"{name}_EarOuter", (0.015, 0.015, 0.017, 1.0), roughness=0.60)
    for side in (-1, 1):
        ear_piv = bpy.data.objects.new(f"{name}_Ear_{'L' if side > 0 else 'R'}", None)
        link_only(ear_piv, col)
        ear_piv.parent = head_pivot
        ear_piv.location = Vector((side * 0.145 * hs, 0.02 * hs, 0.135 * hs))
        ear_piv.rotation_euler = Euler((math.radians(-4), math.radians(side * (8 if is_calf else 4)), math.radians(side * 16)), "XYZ")
        ear_mesh = build_cow_ear(f"{name}_EarMesh_{'L' if side > 0 else 'R'}", side, (0.62 if is_calf else 0.54) * hs, ear_outer_mat, ear_in_mat, col)
        ear_mesh.parent = ear_piv

    # Curved realistic horns! (Tiny cute horn buds on calf; BIG sweeping menacing ivory-to-black horns on giant cow!)
    for side in (-1, 1):
        if is_calf:
            ring_specs = [
                ((side * 0.105 * hs, 0.04 * hs, 0.21 * hs), 0.026 * hs, 0.026 * hs, (0, side * 18, 0)),
                ((side * 0.125 * hs, 0.03 * hs, 0.255 * hs), 0.018 * hs, 0.018 * hs, (0, side * 24, 0)),
                ((side * 0.135 * hs, 0.02 * hs, 0.285 * hs), 0.006 * hs, 0.006 * hs, (0, side * 28, 0)),
            ]
        else:
            # Iconic curved outward-then-forward-and-up cattle horns!
            ring_specs = [
                ((side * 0.135 * hs, 0.04 * hs, 0.20 * hs), 0.068 * hs, 0.062 * hs, (0, side * 72, 0)),
                ((side * 0.255 * hs, 0.02 * hs, 0.23 * hs), 0.056 * hs, 0.052 * hs, (-8, side * 62, 0)),
                ((side * 0.375 * hs, -0.04 * hs, 0.29 * hs), 0.044 * hs, 0.042 * hs, (-18, side * 42, 0)),
                ((side * 0.455 * hs, -0.14 * hs, 0.40 * hs), 0.030 * hs, 0.030 * hs, (-26, side * 18, 0)),
                ((side * 0.475 * hs, -0.25 * hs, 0.53 * hs), 0.016 * hs, 0.016 * hs, (-22, side * 4, 0)),
                ((side * 0.460 * hs, -0.32 * hs, 0.62 * hs), 0.004 * hs, 0.004 * hs, (-15, side * -5, 0)),
            ]
        horn = build_curved_loft(f"{name}_Horn_{'L' if side > 0 else 'R'}", ring_specs, horn_mat, col)
        horn.parent = head_pivot

    # Articulated Lower Jaw + LONG WET PINK LICKING TONGUE (on giant cow for Beat 6 epic face-lick!)
    jaw_pivot = bpy.data.objects.new(f"{name}_Jaw", None)
    link_only(jaw_pivot, col)
    jaw_pivot.parent = head_pivot
    jaw_pivot.location = Vector((0, -0.14 * hs, -0.12 * hs))

    jaw_parts = [
        {"loc": (0, -0.16 * hs, -0.04 * hs), "scale": (0.115 * hs, 0.16 * hs, 0.055 * hs)},
    ]
    jaw_obj = build_organic_voxel_part(f"{name}_JawMesh", jaw_parts, voxel_size=max(0.010, 0.018 * hs), smooth_iters=6, mat=muzzle_mat, col=col)
    jaw_obj.parent = jaw_pivot

    if not is_calf:
        # Articulated long glossy wet pink cow tongue! Emerges cleanly from open mouth forward (-Y)
        # and curls upward at the tip to swipe across Brian's face in Beat 6!
        tongue_root = bpy.data.objects.new(f"{name}_Tongue", None)
        link_only(tongue_root, col)
        tongue_root.parent = jaw_pivot
        tongue_root.location = Vector((0, -0.16 * hs, -0.025 * hs))

        t_rings = [
            ((0, 0.00, 0.00), 0.085 * hs, 0.038 * hs, (90, 0, 0)),
            ((0, -0.15 * hs, -0.02 * hs), 0.095 * hs, 0.036 * hs, (88, 0, 0)),
            ((0, -0.32 * hs, -0.02 * hs), 0.098 * hs, 0.032 * hs, (80, 0, 0)),
            ((0, -0.48 * hs, 0.02 * hs), 0.088 * hs, 0.026 * hs, (66, 0, 0)),
            ((0, -0.60 * hs, 0.09 * hs), 0.062 * hs, 0.020 * hs, (48, 0, 0)),
            ((0, -0.66 * hs, 0.16 * hs), 0.024 * hs, 0.010 * hs, (36, 0, 0)),
        ]
        tongue_obj = build_curved_loft(f"{name}_TongueMesh", t_rings, tongue_mat, col)
        tongue_obj.parent = tongue_root
        # Default tucked away inside closed mouth; animation scales it up to (1,1,1) for the lick!
        tongue_root.scale = (0.01, 0.01, 0.01)

    # 4. ARTICULATED SWISHING TAIL + BLACK HAIR TUFT
    tail_pivot = bpy.data.objects.new(f"{name}_Tail", None)
    link_only(tail_pivot, col)
    tail_pivot.parent = body_pivot
    tail_pivot.location = Vector((0, rump_y + 0.30 * S, body_z + 0.16 * S))

    tail_rings = [
        ((0, 0.00, 0.00), 0.038 * S, 0.038 * S, (25, 0, 0)),
        ((0, 0.06 * S, -0.18 * S), 0.028 * S, 0.028 * S, (12, 0, 0)),
        ((0, 0.08 * S, -0.44 * S), 0.022 * S, 0.022 * S, (4, 0, 0)),
        ((0, 0.09 * S, -0.68 * S), 0.018 * S, 0.018 * S, (0, 0, 0)),
    ]
    tail_mesh = build_curved_loft(f"{name}_TailMesh", tail_rings, hide_mat, col)
    tail_mesh.parent = tail_pivot

    tuft_rings = [
        ((0, 0.09 * S, -0.66 * S), 0.022 * S, 0.022 * S, (0, 0, 0)),
        ((0, 0.09 * S, -0.76 * S), 0.052 * S, 0.052 * S, (0, 0, 0)),
        ((0, 0.09 * S, -0.88 * S), 0.038 * S, 0.038 * S, (0, 0, 0)),
        ((0, 0.09 * S, -0.96 * S), 0.006 * S, 0.006 * S, (0, 0, 0)),
    ]
    tuft_mesh = build_curved_loft(f"{name}_TailTuftMesh", tuft_rings, tail_tuft_mat, col)
    tuft_mesh.parent = tail_pivot

    save_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(save_path))
    print(f"[saved] {name} -> {save_path}")


if __name__ == "__main__":
    build_cow("CowCalf", is_calf=True, save_path=ed.ASSETS_DIR / "creatures" / "cow_calf.blend")
    build_cow("GiantCow", is_calf=False, save_path=ed.ASSETS_DIR / "creatures" / "giant_bull_cow.blend")
