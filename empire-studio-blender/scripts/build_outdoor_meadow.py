"""Build permanent Outdoor Realistic Nature Meadow set (sets/outdoor_meadow.blend)
and render Shot 4 (1080x1920): Canonical Brian v2 outdoors in real Poly Haven 360 HDRI sunlight,
scattered 3D realistic grass clumps, scanned tree stump, real Jacaranda trees casting dappled shadows
across Brian's face and jacket, and creamy optical Depth of Field!
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed
import build_brian_v2 as brian_mod


def scatter_gltf_collection(gltf_path: Path, col_name: str, positions_scales_rots):
    """Import a Poly Haven botanical model once and instance its meshes across many positions (fast & low VRAM!)."""
    col = bpy.data.collections.get(col_name)
    if not col:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    imported = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in imported if o.type == "MESH"]

    # Place original at first slot, instance mesh data for the rest!
    for idx, (loc, sc, rz) in enumerate(positions_scales_rots):
        if idx == 0:
            root = bpy.data.objects.new(f"{gltf_path.stem}_0", None)
            col.objects.link(root)
            for o in imported:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                col.objects.link(o)
                if o.parent is None:
                    o.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")
        else:
            root = bpy.data.objects.new(f"{gltf_path.stem}_{idx}", None)
            col.objects.link(root)
            for src in mesh_objs:
                dup = bpy.data.objects.new(f"{src.name}_inst_{idx}", src.data)
                dup.matrix_local = src.matrix_local.copy()
                col.objects.link(dup)
                dup.parent = root
            root.location = Vector(loc)
            root.scale = (sc, sc, sc)
            root.rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")


def build_outdoor_meadow():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=64, exposure=-0.15, look="AgX - Punchy")

    # 1. Real Poly Haven 2K Sunny Meadow HDRI (visible sky & distant treeline!)
    ed.setup_hdri_world("autumn_meadow_2k.exr", strength=0.95, rot_z_deg=118.0, bg_visible=True)

    # Strong golden afternoon sun matching HDRI angle -> casts gorgeous dappled leaf shadows across Brian!
    ed.add_sun_light("Sun_Main", (52, 18, -36), energy=4.8, angle_deg=1.6, color=(1.0, 0.94, 0.82))

    set_col = bpy.data.collections.new("Set_OutdoorMeadow")
    bpy.context.scene.collection.children.link(set_col)

    # 2. Gently undulating realistic grass terrain with Poly Haven 2K leafy_grass PBR!
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=36.0, location=(0, 6.0, 0))
    ground = bpy.context.active_object
    ground.name = "Meadow_Ground"
    # Keep hero standing zone flat (r < 2.2m), gently roll hills further out
    for v in ground.data.vertices:
        wx, wy = v.co.x, v.co.y + 6.0
        dist = math.hypot(wx, wy)
        if dist > 2.0:
            fade = min(1.0, (dist - 2.0) / 5.0)
            v.co.z = fade * (0.28 * math.sin(wx * 0.35) * math.cos(wy * 0.28) + 0.14 * math.sin(wx * 0.8 + wy * 0.5))
    ground.data.polygons.foreach_set("use_smooth", [True] * len(ground.data.polygons))
    grass_mat = ed.make_polyhaven_pbr_mat(
        "Meadow_LeafyGrass", "leafy_grass", uv_scale=(14.0, 14.0), roughness_mult=0.95, normal_strength=1.1
    )
    ground.data.materials.append(grass_mat)
    for c in list(ground.users_collection):
        c.objects.unlink(ground)
    set_col.objects.link(ground)

    # 3. Scatter REALISTIC 3D Poly Haven Grass Clumps, Ferns & Shrubs!
    rng = random.Random(2026)
    g1_path = ed.ASSETS_DIR / "foliage" / "grass_medium_01" / "grass_medium_01.gltf"
    g2_path = ed.ASSETS_DIR / "foliage" / "grass_medium_02" / "grass_medium_02.gltf"
    fern_path = ed.ASSETS_DIR / "foliage" / "fern_02" / "fern_02.gltf"
    shrub_path = ed.ASSETS_DIR / "foliage" / "shrub_01" / "shrub_01.gltf"
    stump_path = ed.ASSETS_DIR / "foliage" / "tree_stump_01" / "tree_stump_01.gltf"
    tree_path = ed.ASSETS_DIR / "foliage" / "jacaranda_tree" / "jacaranda_tree.gltf"

    # Dense natural grass field around foreground, midground, and background
    g1_pts = []
    for _ in range(95):
        x = rng.uniform(-5.5, 5.5)
        y = rng.uniform(-1.2, 8.5)
        if abs(x) < 0.45 and abs(y) < 0.45:
            continue
        sc = rng.uniform(0.85, 1.55)
        g1_pts.append(((x, y, -0.01), sc, rng.uniform(0, 360)))
    if g1_path.exists():
        scatter_gltf_collection(g1_path, "Set_OutdoorMeadow", g1_pts)

    g2_pts = []
    for _ in range(75):
        x = rng.uniform(-5.0, 5.0)
        y = rng.uniform(-0.8, 7.5)
        if abs(x) < 0.55 and abs(y) < 0.55:
            continue
        sc = rng.uniform(0.90, 1.65)
        g2_pts.append(((x, y, -0.01), sc, rng.uniform(0, 360)))
    if g2_path.exists():
        scatter_gltf_collection(g2_path, "Set_OutdoorMeadow", g2_pts)

    if fern_path.exists():
        fern_pts = [
            ((-1.25, 0.85, 0.0), 1.15, 25),
            ((1.18, 1.20, 0.0), 1.25, 140),
            ((-0.95, 2.55, 0.02), 1.35, 80),
            ((1.55, 2.85, 0.02), 1.20, 210),
            ((-1.85, 1.80, 0.0), 1.30, 310),
        ]
        scatter_gltf_collection(fern_path, "Set_OutdoorMeadow", fern_pts)

    if shrub_path.exists():
        shrub_pts = [
            ((-2.4, 3.6, 0.0), 1.25, 20),
            ((2.2, 4.2, 0.0), 1.4, 150),
            ((-0.4, 6.4, 0.05), 1.6, 75),
        ]
        scatter_gltf_collection(shrub_path, "Set_OutdoorMeadow", shrub_pts)

    # Scanned realistic tree stump in right-foreground (just like DailyRoblox panda meadow shot!)
    if stump_path.exists():
        ed.import_gltf_to_collection(stump_path, "Set_OutdoorMeadow", location=(0.56, -0.25, -0.02), rotation_deg=(0, 0, 42), scale=0.88)

    # Real 3D Jacaranda trees framing the shot AND overhanging slightly to cast dappled shadows!
    if tree_path.exists():
        # Hero overhanging tree on upper-right/front-right casting real leafy dappled shadow on ground & Brian
        ed.import_gltf_to_collection(tree_path, "Set_OutdoorMeadow", location=(2.25, 0.95, -0.05), rotation_deg=(0, 0, 35), scale=1.05)
        # Background trees creating lush layered forest depth
        ed.import_gltf_to_collection(tree_path, "Set_OutdoorMeadow", location=(-3.4, 5.2, 0.0), rotation_deg=(0, 0, 140), scale=1.18)
        ed.import_gltf_to_collection(tree_path, "Set_OutdoorMeadow", location=(3.8, 7.5, 0.05), rotation_deg=(0, 0, 240), scale=1.25)

    # Save reusable Outdoor Meadow set before adding hero!
    set_blend = ed.SETS_DIR / "outdoor_meadow.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(set_blend))
    print(f"[saved] Reusable Outdoor Meadow Set -> {set_blend}")

    # 4. Place Canonical Brian v2 in dynamic friendly wave pose!
    brian = brian_mod.build_brian("Brian_V2", face_name="happy")
    brian["root"].location = Vector((-0.12, 0.15, 0.0))
    brian["root"].rotation_euler = Euler((0, 0, math.radians(10)), "XYZ")

    def pose(nm, rot):
        o = bpy.data.objects.get(nm)
        if o:
            o.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")

    pose("Brian_TorsoPivot", (0, 0, -6))
    pose("Brian_HeadPivot", (-4, 5, -8))
    pose("Brian_Shoulder_R", (18, 128, -10))  # Outward & upward cheerful wave!
    pose("Brian_Elbow_R", (24, 0, 0))
    pose("Brian_Shoulder_L", (-6, -16, 0))    # Relaxed outward at side (zero clipping!)
    pose("Brian_Hip_R", (10, 0, 0))
    pose("Brian_Hip_L", (-8, 0, 0))

    # Cinematic low-angle portrait camera showing Brian, stump, lush 3D grass, overhanging trees & creamy DoF!
    ed.create_camera("Cam_Outdoor", (0.14, -3.05, 0.84), (0.06, 0.15, 0.98), lens=48.0, dof_fstop=2.8, dof_dist=3.18)

    out_dir = ed.RENDERS_DIR / "poc_cinema_v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(out_dir / "scene4_outdoor_nature.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] scene4_outdoor_nature.png")


if __name__ == "__main__":
    build_outdoor_meadow()
