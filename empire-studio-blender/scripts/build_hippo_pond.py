"""Build permanent Photorealistic Marsh/River Hippo Pond set (sets/hippo_pond.blend)
Empire Cinema 2.5 — Blender 5.2 Cycles OptiX:
- Real Poly Haven 2K Sky HDRI (kloofendal_48d_partly_cloudy_puresky_2k.exr) + warm sunlight
- Realistic reflective dark-green marsh pond water (Z=0.0) over deep muddy bed (Z=-0.95)
- Poly Haven 2K leafy_grass PBR undulating marsh banks (flat standing shore at X=+0.85..+3.0, Z=0.08)
- Instanced Poly Haven 3D reeds/grass clumps, ferns, shrubs, and dense background forest treeline
- Sculta floating lily pads + white lotus flowers (prop_lilypad.glb)
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed
import sculta_props as sp


def scatter_gltf_collection(gltf_path: Path, col, positions_scales_rots, prefix: str = None):
    if not gltf_path.exists() or not positions_scales_rots:
        return []
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    imported = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in imported if o.type == "MESH"]
    roots = []
    stem = prefix or gltf_path.stem

    for idx, (loc, sc, rz) in enumerate(positions_scales_rots):
        if idx == 0:
            root = bpy.data.objects.new(f"{stem}_0", None)
            col.objects.link(root)
            for o in imported:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                col.objects.link(o)
                if o.parent is None:
                    o.parent = root
        else:
            root = bpy.data.objects.new(f"{stem}_{idx}", None)
            col.objects.link(root)
            for src in mesh_objs:
                dup = bpy.data.objects.new(f"{src.name}_i{idx}", src.data)
                dup.matrix_local = src.matrix_local.copy()
                col.objects.link(dup)
                dup.parent = root
        root.location = Vector(loc)
        root.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
        root.rotation_euler = Euler((0.0, 0.0, math.radians(rz)), "XYZ")
        roots.append(root)
    return roots


def make_pond_water_mat():
    mat = bpy.data.materials.new("Pond_MarshWater")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.055, 0.022, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.065
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.04

    # Dual-scale organic ripples (micro wavelets + gentle marsh drift)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 18.0
    n1.inputs["Detail"].default_value = 5.0
    n1.inputs["Roughness"].default_value = 0.55

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 65.0
    n2.inputs["Detail"].default_value = 3.0

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.35

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.065
    bump.inputs["Distance"].default_value = 0.012

    # Subtle murky algae color variation across the pond
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.018, 0.042, 0.016, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (0.048, 0.082, 0.030, 1.0)

    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], mix.inputs["A"])
    nt.links.new(n2.outputs["Fac"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_mud_mat():
    mat = bpy.data.materials.new("Pond_MuddyBed")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.052, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    return mat


def build_hippo_pond():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=32, exposure=-0.10, look="AgX - Punchy")

    # 1. Realistic Sky HDRI + Natural Sunlight
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.92, rot_z_deg=35.0, bg_visible=True)
    ed.add_sun_light("Sun_Marsh", (44, 18, -32), energy=4.2, angle_deg=2.2, color=(1.0, 0.96, 0.88))

    set_col = bpy.data.collections.new("Set_HippoPond")
    bpy.context.scene.collection.children.link(set_col)

    # 2. Sculpted Marsh Terrain with Central Pond Channel (X < +0.55 is pond water, X >= +0.85 is grassy bank)
    # Also gentle far shoreline beyond Y = +4.2 so the pond sits naturally in a lush river marsh!
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=64, size=34.0, location=(0.0, 6.0, 0.0))
    terrain = bpy.context.active_object
    terrain.name = "Marsh_Terrain"
    for v in terrain.data.vertices:
        wx = v.co.x
        wy = v.co.y + 6.0
        # Water channel runs along X in [-3.8, +0.42] for Y in [-6.5, +4.2]
        # Smooth right grassy bank rises from Z=-0.45 at X=0.25 up to Z=+0.08 at X=0.82 (flat hero standing zone!)
        t_right = max(0.0, min(1.0, (wx - 0.18) / 0.68))
        t_right_s = t_right * t_right * (3.0 - 2.0 * t_right)

        # Left grassy bank rises beyond X = -2.4
        t_left = max(0.0, min(1.0, (-2.1 - wx) / 1.4))
        t_left_s = t_left * t_left * (3.0 - 2.0 * t_left)

        # Far marsh meadow bank rises gently beyond Y = +4.4
        t_far = max(0.0, min(1.0, (wy - 4.0) / 2.2))
        t_far_s = t_far * t_far * (3.0 - 2.0 * t_far)

        bank_h = max(t_right_s, t_left_s, t_far_s)
        z = -0.82 + bank_h * 0.90  # -0.82 underwater bed -> +0.08 marsh bank!

        # Keep hero bank around Brian (X in [0.78..2.2], Y in [-1.2..1.4]) flat at Z=0.08
        if not (0.72 <= wx <= 2.3 and -1.4 <= wy <= 1.6):
            ripple = 0.06 * math.sin(wx * 0.7) * math.cos(wy * 0.55)
            far_hill = 0.55 * max(0.0, (wy - 8.0) / 12.0) * (0.6 + 0.4 * math.sin(wx * 0.25))
            z += ripple * bank_h + far_hill
        v.co.z = z

    terrain.data.polygons.foreach_set("use_smooth", [True] * len(terrain.data.polygons))
    grass_mat = ed.make_polyhaven_pbr_mat(
        "Marsh_LeafyGrass", "leafy_grass", uv_scale=(14.0, 14.0), roughness_mult=0.92, normal_strength=1.15
    )
    terrain.data.materials.append(grass_mat)
    for c in list(terrain.users_collection):
        c.objects.unlink(terrain)
    set_col.objects.link(terrain)

    # 3. Reflective Pond Water Surface at Z = 0.0 (zero Z-fighting — terrain is at -0.82 in channel!)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=18.0, location=(-1.0, 1.0, 0.0))
    water = bpy.context.active_object
    water.name = "Pond_WaterSurface"
    water.data.polygons.foreach_set("use_smooth", [True] * len(water.data.polygons))
    water.data.materials.append(make_pond_water_mat())
    for c in list(water.users_collection):
        c.objects.unlink(water)
    set_col.objects.link(water)

    # 4. Floating Sculta Lily Pads + White Lotus Flowers on the pond surface (Z = 0.004)
    lily_spots = [
        ((-1.45, -1.65, 0.004), 0.92, 24.0),
        ((-0.78, -2.05, 0.004), 0.76, 145.0),
        ((-1.95, -0.85, 0.004), 0.85, 210.0),
        ((-0.25, -1.55, 0.004), 0.68, 72.0),
        ((-1.60, 1.45, 0.004), 0.88, 305.0),
        ((-0.35, 2.15, 0.004), 0.78, 18.0),
        ((-1.25, 2.75, 0.004), 0.95, 160.0),
        ((0.05, 1.35, 0.004), 0.65, 255.0),
    ]
    for idx, (loc, sc, rz) in enumerate(lily_spots):
        sp.load_prop("prop_lilypad", set_col, location=loc, rot_z_deg=rz, scale=sc, instance_name=f"LilyPad_{idx}")

    # 5. Real 3D Poly Haven Tall Marsh Grass, Reeds, Ferns & Shrubs!
    rng = random.Random(4207)
    fol = ed.ASSETS_DIR / "foliage"
    g1_path = fol / "grass_medium_01" / "grass_medium_01.gltf"
    g2_path = fol / "grass_medium_02" / "grass_medium_02.gltf"
    weed_path = fol / "weed_plant_02" / "weed_plant_02.gltf"
    fern_path = fol / "fern_02" / "fern_02.gltf"
    shrub_path = fol / "shrub_01" / "shrub_01.gltf"
    tree_jac = fol / "jacaranda_tree" / "jacaranda_tree.gltf"
    tree_sm = fol / "tree_small_02" / "tree_small_02.gltf"
    stump_path = fol / "tree_stump_01" / "tree_stump_01.gltf"

    # Dense marsh reeds lining the right shore edge (X = 0.62..3.6), left edge (X = -3.6..-2.2), and far bank (Y = 4.2..9.5)
    # Strictly keep Brian's hero action clearing (X in [0.70..1.55], Y in [-0.65..0.55]) low & unobstructed!
    g1_pts = []
    for _ in range(130):
        zone = rng.choice(["right_edge", "right_mid", "far_marsh", "left_edge"])
        if zone == "right_edge":
            x = rng.uniform(0.56, 1.45)
            y = rng.uniform(-3.0, 4.4)
            if 0.62 <= x <= 1.65 and -0.75 <= y <= 0.65:
                continue
            z = 0.02 if x < 0.78 else 0.06
            sc = (rng.uniform(0.9, 1.4), rng.uniform(0.9, 1.4), rng.uniform(1.35, 2.25))  # tall reed silhouette!
        elif zone == "right_mid":
            x = rng.uniform(1.45, 4.6)
            y = rng.uniform(-2.6, 6.2)
            z = 0.06
            sc = (rng.uniform(1.0, 1.6), rng.uniform(1.0, 1.6), rng.uniform(1.2, 2.0))
        elif zone == "far_marsh":
            x = rng.uniform(-5.5, 5.5)
            y = rng.uniform(3.9, 9.5)
            z = 0.04
            sc = (rng.uniform(1.1, 1.8), rng.uniform(1.1, 1.8), rng.uniform(1.4, 2.4))
        else:
            x = rng.uniform(-4.5, -2.1)
            y = rng.uniform(-2.6, 5.5)
            z = 0.03
            sc = (rng.uniform(1.0, 1.6), rng.uniform(1.0, 1.6), rng.uniform(1.4, 2.3))
        g1_pts.append(((x, y, z), sc, rng.uniform(0, 360)))
    scatter_gltf_collection(g1_path, set_col, g1_pts, prefix="MarshReedA")

    g2_pts = []
    for _ in range(95):
        x = rng.uniform(-4.8, 4.8)
        y = rng.uniform(-2.5, 8.5)
        # Keep pond water open (X < 0.62 and Y < 3.8) and keep Brian's hero spot clean!
        if x < 0.62 and y < 3.8 and x > -2.1:
            continue
        if 0.62 <= x <= 1.65 and -0.75 <= y <= 0.65:
            continue
        z = 0.05
        sc = (rng.uniform(0.95, 1.55), rng.uniform(0.95, 1.55), rng.uniform(1.25, 2.1))
        g2_pts.append(((x, y, z), sc, rng.uniform(0, 360)))
    scatter_gltf_collection(g2_path, set_col, g2_pts, prefix="MarshReedB")

    # Broad marsh weeds & ferns near waterline & far shore
    weed_pts = [
        ((0.66, -1.25, 0.02), 1.35, 20),
        ((0.72, 1.05, 0.04), 1.45, 145),
        ((1.85, 0.85, 0.06), 1.30, 80),
        ((-2.25, 0.55, 0.02), 1.55, 210),
        ((-2.15, -1.15, 0.02), 1.40, 320),
        ((-0.85, 4.15, 0.04), 1.65, 55),
        ((1.35, 4.35, 0.05), 1.60, 190),
    ]
    scatter_gltf_collection(weed_path, set_col, weed_pts, prefix="MarshWeed")

    fern_pts = [
        ((1.75, -1.45, 0.06), 1.25, 40),
        ((1.95, 1.55, 0.06), 1.35, 175),
        ((-2.55, 1.85, 0.05), 1.45, 290),
        ((-1.75, 4.65, 0.06), 1.50, 95),
        ((0.45, 4.85, 0.06), 1.45, 230),
        ((2.65, 3.85, 0.06), 1.35, 15),
    ]
    scatter_gltf_collection(fern_path, set_col, fern_pts, prefix="MarshFern")

    # Lush bushes forming midground jungle edge
    shrub_pts = [
        ((-4.2, 5.8, 0.05), 1.75, 25),
        ((-1.8, 6.4, 0.06), 1.85, 110),
        ((0.8, 6.6, 0.06), 1.80, 215),
        ((3.4, 6.0, 0.06), 1.70, 310),
        ((4.4, 2.6, 0.06), 1.55, 65),
        ((-4.6, 2.2, 0.05), 1.65, 160),
    ]
    scatter_gltf_collection(shrub_path, set_col, shrub_pts, prefix="MarshShrub")

    # Mossy tree stump on far-right edge for natural riverfront detail
    if stump_path.exists():
        ed.import_gltf_to_collection(stump_path, "Set_HippoPond", location=(2.45, 1.95, 0.02), rotation_deg=(0, 0, 52), scale=0.95)

    # 6. Dense Photogrammetric 3D Background Forest Canopy (matches reference dark green treeline!)
    jac_pts = [
        ((-5.2, 8.8, 0.0), 1.28, 15),
        ((-1.6, 9.8, 0.0), 1.36, 132),
        ((2.1, 9.4, 0.0), 1.32, 245),
        ((5.6, 8.6, 0.0), 1.25, 78),
        ((-3.6, 13.5, 0.15), 1.52, 195),
        ((0.4, 14.2, 0.15), 1.55, 42),
        ((4.4, 13.4, 0.15), 1.48, 305),
    ]
    scatter_gltf_collection(tree_jac, set_col, jac_pts, prefix="ForestTreeBig")

    sm_pts = [
        ((-3.2, 7.6, 0.04), 1.25, 64),
        ((0.1, 8.2, 0.04), 1.30, 188),
        ((3.6, 7.8, 0.04), 1.22, 290),
        ((-6.4, 6.4, 0.04), 1.35, 112),
        ((6.2, 6.2, 0.04), 1.30, 18),
    ]
    scatter_gltf_collection(tree_sm, set_col, sm_pts, prefix="ForestTreeSmall")

    # Pack textures & save reusable permanent set
    bpy.ops.file.pack_all()
    out_blend = ed.SETS_DIR / "hippo_pond.blend"
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[SAVED] {out_blend} ({out_blend.stat().st_size / (1024*1024):.1f} MB)")


if __name__ == "__main__":
    build_hippo_pond()
