"""Build permanent reusable Photorealistic Sunny Cattle Pasture Set (sets/sunny_pasture.blend).
Designed to match & surpass DailyRoblox's viral outdoor pasture look:
- Poly Haven 2K crisp sunny blue sky HDRI (kloofendal_48d_partly_cloudy_puresky_2k.exr)
- Warm golden afternoon sun casting real leaf/grass/trailer shadows
- 64m x 64m rolling meadow terrain with Poly Haven 2K leafy_grass PBR (flat hero clearing at Z=0)
- 450+ instanced 3D Poly Haven 2K tall grass clumps, wild weeds, dandelions & yellow celandine wildflowers
- Rustic weathered wooden ranch post-and-rail fence (Poly Haven 2K oak_wood_planks PBR)
- Dense lush green countryside treeline behind the fence (tree_small_02, jacaranda_tree, shrub_01)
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


def scatter_gltf(gltf_path: Path, col, placements):
    """Import a Poly Haven glTF botanical model ONCE and instance its mesh data across all placements."""
    if not gltf_path.exists() or not placements:
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    imported = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in imported if o.type == "MESH"]

    for idx, (loc, sc, rz) in enumerate(placements):
        if idx == 0:
            root = bpy.data.objects.new(f"{gltf_path.stem}_0", None)
            col.objects.link(root)
            for o in imported:
                link_only(o, col)
                if o.parent is None:
                    o.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")
        else:
            root = bpy.data.objects.new(f"{gltf_path.stem}_{idx}", None)
            col.objects.link(root)
            for src in mesh_objs:
                dup = bpy.data.objects.new(f"{src.name}_i{idx}", src.data)
                dup.matrix_local = src.matrix_local.copy()
                col.objects.link(dup)
                dup.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")


def ground_height(wx: float, wy: float) -> float:
    """Flat hero arena around trailer & Brian (x in [-4.5,4.5], y in [-6.5,5.5]), gently rolling meadow beyond."""
    dx = max(0.0, abs(wx) - 4.5)
    dy = max(0.0, max(-6.5 - wy, wy - 5.5))
    dist = math.hypot(dx, dy)
    if dist <= 0.01:
        return 0.0
    fade = min(1.0, dist / 6.0)
    return fade * (0.42 * math.sin(wx * 0.16) * math.cos(wy * 0.14) + 0.18 * math.sin(wx * 0.35 + wy * 0.25))


def build_wooden_ranch_fence(col, wood_mat):
    """Rustic 3-rail wooden cattle ranch fence across back pasture (y=8.8m) & far side wing."""
    fence_root = bpy.data.objects.new("Ranch_Fence_Root", None)
    col.objects.link(fence_root)
    rng = random.Random(303)

    # Back fence posts from x = -22m to +22m every 2.4m
    post_xs = [x for x in range(-22, 24, 2)]
    post_tops = []
    for i, px in enumerate(post_xs):
        py = 8.8 + rng.uniform(-0.08, 0.08)
        gz = ground_height(px, py)
        ph = 1.48 + rng.uniform(-0.04, 0.05)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, gz + ph * 0.5 - 0.08))
        post = bpy.context.active_object
        post.name = f"FencePost_{i:02d}"
        post.scale = (0.13, 0.13, ph + 0.16)
        post.rotation_euler = Euler((math.radians(rng.uniform(-1.8, 1.8)),
                                     math.radians(rng.uniform(-1.8, 1.8)),
                                     math.radians(rng.uniform(-3.0, 3.0))), "XYZ")
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bv = post.modifiers.new("Bevel", "BEVEL")
        bv.width = 0.008
        bv.segments = 2
        post.data.materials.append(wood_mat)
        link_only(post, col)
        post.parent = fence_root
        post_tops.append((px, py, gz))

    # 3 horizontal weathered ranch rails connecting posts
    for i in range(len(post_tops) - 1):
        x0, y0, z0 = post_tops[i]
        x1, y1, z1 = post_tops[i + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0) + 0.08
        mx, my, mz = (x0 + x1) * 0.5, (y0 + y1) * 0.5 - 0.075, (z0 + z1) * 0.5
        ang_z = math.atan2(y1 - y0, x1 - x0)
        for r_idx, rz in enumerate((0.42, 0.84, 1.24)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, my, mz + rz))
            rail = bpy.context.active_object
            rail.name = f"FenceRail_{i:02d}_{r_idx}"
            rail.scale = (seg_len, 0.042, 0.125)
            rail.rotation_euler = Euler((0, 0, ang_z), "XYZ")
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            rail.data.materials.append(wood_mat)
            link_only(rail, col)
            rail.parent = fence_root


def build_sunny_pasture():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=32, exposure=-0.10, look="AgX - Punchy")

    # 1. Crisp Sunny Blue Sky HDRI with soft white clouds!
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.22, rot_z_deg=35.0, bg_visible=True)

    # Strong crisp sunny afternoon directional sunlight (matches real field clip!)
    ed.add_sun_light("Sun_Pasture", (42, 18, -34), energy=5.5, angle_deg=1.4, color=(1.0, 0.96, 0.89))

    set_col = bpy.data.collections.new("Set_SunnyPasture")
    bpy.context.scene.collection.children.link(set_col)

    # 2. Rolling sunlit green meadow terrain (80m x 80m) with LUSH vibrant green pasture grass tint!
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=56, size=80.0, location=(0, 12.0, 0))
    ground = bpy.context.active_object
    ground.name = "Pasture_Ground"
    for v in ground.data.vertices:
        wx, wy = v.co.x, v.co.y + 12.0
        v.co.z = ground_height(wx, wy)
    ground.data.polygons.foreach_set("use_smooth", [True] * len(ground.data.polygons))
    grass_mat = ed.make_polyhaven_pbr_mat(
        "Pasture_LeafyGrass", "leafy_grass", uv_scale=(28.0, 28.0), roughness_mult=0.92, normal_strength=1.10,
        tint=(0.45, 0.72, 0.24, 1.0)
    )
    ground.data.materials.append(grass_mat)
    link_only(ground, set_col)

    # 3. Rustic Wooden Ranch Fence across mid-background!
    wood_mat = ed.make_polyhaven_pbr_mat(
        "Pasture_FenceWood", "oak_wood_planks", uv_scale=(1.5, 1.5), roughness_mult=1.12, normal_strength=1.0,
        tint=(0.68, 0.58, 0.48, 1.0)
    )
    build_wooden_ranch_fence(set_col, wood_mat)

    # 4. ULTRA-LUSH MULTI-LAYER 3D TALL GRASS, WILD WEEDS & YELLOW WILDFLOWERS!
    rng = random.Random(202605)
    fol = ed.ASSETS_DIR / "foliage"

    def in_trailer_footprint(x, y):
        # Trailer sits around x in [-1.25, 1.25], y in [-0.35, 3.35] (back door at y = -0.30)
        return (-1.30 < x < 1.30) and (-0.25 < y < 3.45)

    # Layer A: Lush 100% green sunlit meadow grass (grass_medium_01 + grass_medium_02 have clean 3D grass blades!)
    g1_pts, g2_pts = [], []
    for _ in range(195):
        x = rng.uniform(-7.2, 7.2)
        y = rng.uniform(-5.2, 8.0)
        if in_trailer_footprint(x, y):
            continue
        near_hero = math.hypot(x, y + 1.55) < 0.62
        sc = rng.uniform(0.95, 1.30) if near_hero else rng.uniform(1.30, 2.20)
        g1_pts.append(((x, y, ground_height(x, y) - 0.02), sc, rng.uniform(0, 360)))

    for _ in range(175):
        x = rng.uniform(-7.0, 7.0)
        y = rng.uniform(-5.0, 8.0)
        if in_trailer_footprint(x, y):
            continue
        near_hero = math.hypot(x, y + 1.55) < 0.62
        sc = rng.uniform(0.90, 1.25) if near_hero else rng.uniform(1.30, 2.25)
        g2_pts.append(((x, y, ground_height(x, y) - 0.02), sc, rng.uniform(0, 360)))

    # Layer C: Golden yellow meadow wildflowers (dandelion_01 + celandine_01) scattered naturally!
    cel_pts, dan_pts = [], []
    for _ in range(55):
        x = rng.uniform(-5.8, 5.8)
        y = rng.uniform(-4.5, 6.5)
        if in_trailer_footprint(x, y):
            continue
        cel_pts.append(((x, y, ground_height(x, y) - 0.01), rng.uniform(1.05, 1.65), rng.uniform(0, 360)))

    for _ in range(95):
        x = rng.uniform(-6.0, 6.0)
        y = rng.uniform(-4.8, 6.8)
        if in_trailer_footprint(x, y):
            continue
        dan_pts.append(((x, y, ground_height(x, y) - 0.01), rng.uniform(1.10, 1.85), rng.uniform(0, 360)))

    scatter_gltf(fol / "grass_medium_01" / "grass_medium_01.gltf", set_col, g1_pts)
    scatter_gltf(fol / "grass_medium_02" / "grass_medium_02.gltf", set_col, g2_pts)
    scatter_gltf(fol / "celandine_01" / "celandine_01.gltf", set_col, cel_pts)
    scatter_gltf(fol / "dandelion_01" / "dandelion_01.gltf", set_col, dan_pts)

    # Give all grass/leaf materials lush backlit green subsurface glow & keep normal strength gentle (no dark backfaces!)
    for m in bpy.data.materials:
        if m.use_nodes and any(k in m.name.lower() for k in ("grass", "dandelion", "celandine", "leaf", "leaves")):
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and "Subsurface Weight" in bsdf.inputs:
                bsdf.inputs["Subsurface Weight"].default_value = 0.25
                bsdf.inputs["Subsurface Scale"].default_value = 0.02
            for nd in m.node_tree.nodes:
                if nd.type == "NORMAL_MAP":
                    nd.inputs["Strength"].default_value = 0.35

    # 5. DISTANT HORIZON TREELINE (y = 32..42m, low canopy!) so CRISP SUNNY BLUE SKY fills the top half of frame!
    tree_sm_pts = []
    for tx in (-32.0, -24.0, -17.0, -11.0, -5.5, 0.5, 6.5, 12.5, 18.5, 25.0, 32.0):
        # Push center trees extra far back so bright blue sky frames the trailer top cleanly!
        ty = rng.uniform(36.0, 44.0) if abs(tx) < 10.0 else rng.uniform(28.0, 36.0)
        sc = rng.uniform(0.48, 0.68)
        tree_sm_pts.append(((tx, ty, ground_height(tx, ty) - 0.05), sc, rng.uniform(0, 360)))
    # Distant side pasture framing trees (visible in side shots, never blocking trailer sky!)
    for tx, ty, sc in ((-22.0, 8.5, 0.72), (22.0, 9.2, 0.75), (-22.0, -6.5, 0.72), (22.0, -5.5, 0.72)):
        tree_sm_pts.append(((tx, ty, ground_height(tx, ty) - 0.05), sc, rng.uniform(0, 360)))
    scatter_gltf(fol / "tree_small_02" / "tree_small_02.gltf", set_col, tree_sm_pts)

    jac_pts = []
    for tx in (-26.0, -14.0, 14.0, 26.0):
        ty = rng.uniform(32.0, 40.0)
        jac_pts.append(((tx, ty, ground_height(tx, ty) - 0.05), rng.uniform(0.75, 0.98), rng.uniform(0, 360)))
    scatter_gltf(fol / "jacaranda_tree" / "jacaranda_tree.gltf", set_col, jac_pts)

    shrub_pts = []
    for tx in (-20.0, -14.0, -8.5, -3.5, 2.2, 7.5, 13.0, 19.0):
        ty = rng.uniform(16.5, 20.5)
        shrub_pts.append(((tx, ty, ground_height(tx, ty) - 0.02), rng.uniform(1.3, 1.9), rng.uniform(0, 360)))
    scatter_gltf(fol / "shrub_01" / "shrub_01.gltf", set_col, shrub_pts)

    save_path = ed.SETS_DIR / "sunny_pasture.blend"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(save_path))
    print(f"[saved] Sunny Pasture Set -> {save_path}")


if __name__ == "__main__":
    build_sunny_pasture()
