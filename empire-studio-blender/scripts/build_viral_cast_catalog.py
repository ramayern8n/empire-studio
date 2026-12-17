"""Empire Cinema 2.5 — Viral Cast v5 (19 Humanoids + Official Roblox Studio Hairs/Accessories & 5 Official Creatures + 11 Sculta Pets) Catalog Builder & QA!
1. Saves self-contained Cinema 2.5 `.blend` files for ALL 19 viral humanoids in `cast/viral/` + refreshes `brian_canonical.blend`.
2. Renders Cycles OptiX showcase images (`AgX - Punchy` + `setup_cinema_compositor()`):
   - `lineup1_classicos_v5.png` (Classic & Creators + Official Bacon Hair, Speed Dreads, Sleek Kreek Cap!)
   - `lineup2_estrelas_v5.png` (10 Stars: CR7, Official-Hair Messi & MrBeast, Official-Wavy-Pink & Cat-Headset Leah, NEW Blonde Girl `viral_blondie`, Ninja Bunny, Cleetus, Baller, c00lkidd, 1x1x1x1!)
   - `pets_criaturas_v5.png` (Official Roblox Studio 99 Nights Deer, 99 Nights Owl, Krampus Boss, Tung Tung Sahur & Adopt Me Frost Dragon + 11 Sculta Adopt Me Pets/Eggs/DOORS Figure!)
   - `qa_closeups_v5/*.png` (Close-up QA portraits for every upgraded character!)
   - `03_hair_motion_f01/f12/f24.png` (Live hair motion proof: Brian + Leah + Blondie!)
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp
import roblox_library as rl

OUT_DIR = ed.RENDERS_DIR / "viral_cast"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIRAL_HUMANOIDS = [
    ("viral_speed", "speedBark"),
    ("viral_noob", "starryEyed"),
    ("viral_bacon", "confident"),
    ("viral_acorn", "blushShy"),
    ("viral_guest", "evilLaugh_redeyes"),
    ("viral_builderman", "calm"),
    ("viral_caseoh", "sweatPanic"),
    ("viral_kreek", "laughChevron"),
    ("viral_archer", "wink"),
    ("viral_cr7", "sigmaSmirk"),
    ("viral_messi", "stoicFocus"),
    ("viral_mrbeast", "beastGrin"),
    ("viral_leah", "catSmug"),
    ("viral_blondie", "starryEyed"),
    ("viral_cleetus", "goofyCleetus"),
    ("viral_baller", "ballerCocky"),
    ("viral_c00lkidd", "creepyGrin"),
    ("viral_1x1x1x1", "manicGlitch_redeyes"),
    ("viral_bunny_npc", "confident"),
]

# Front row: Official Roblox Frost Dragon + 8 Cute Adopt Me Sculta Pets
# Back row: 2 Eggs + Official 99 Nights Deer, Official 99 Nights Owl, Official Krampus Boss, DOORS Figure, Official Tung Tung Sahur!
VIRAL_SCULTA = [
    ("pet_adoptme_bat_dragon", (-2.75, -0.82, 0.0), 12, 1.02),
    ("pet_adoptme_strawberry_dragon", (-1.75, -0.82, 0.0), 8, 1.02),
    ("pet_adoptme_unicorn", (-0.82, -0.86, 0.0), 4, 1.12),
    ("pet_adoptme_dog", (0.06, -0.88, 0.0), 0, 1.15),
    ("pet_adoptme_ginger_cat", (0.94, -0.88, 0.0), -4, 1.15),
    ("pet_adoptme_blue_dog", (1.82, -0.86, 0.0), -8, 1.12),
    ("pet_adoptme_bunny", (2.68, -0.86, 0.0), -12, 1.12),
    ("pet_adoptme_cow", (3.58, -0.84, 0.0), -16, 1.12),
    ("prop_steal_egg_tiny", (-3.55, 1.18, 0.16), 14, 1.85),
    ("prop_steal_egg_golden", (-2.68, 1.24, 0.16), 10, 0.94),
    ("creature_doors_figure", (2.65, 1.32, 0.16), -10, 0.94),
]

VIRAL_ROBLOX_CREATURES = [
    # (name, location, rot_z_deg, target_height_meters)
    ("frost_dragon", (-4.12, -0.82, 0.0), 18, 1.12),
    ("deer_99nights", (-1.52, 1.32, 0.16), 8, 2.05),
    ("owl_99nights", (-0.05, 1.32, 0.16), 0, 1.78),
    ("krampus_boss", (1.35, 1.32, 0.16), -6, 1.98),
    ("tungtung_sahur", (3.85, 1.24, 0.16), -14, 1.68),
]


def _count_non_manifold(objs):
    bad = 0
    for ob in objs:
        if ob.type != "MESH" or not ob.data or not (ob.name.startswith("HairLock_") or ob.name.startswith("Acc_")):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bad += sum(1 for e in bm.edges if not e.is_manifold)
        bm.free()
    return bad


def save_viral_blends(only_ids=None):
    print("=== Saving Cinema 2.5 .blend files for ALL 18 viral humanoids + refreshing Brian ===")
    for cid, expr in VIRAL_HUMANOIDS:
        if only_ids and cid not in only_ids:
            continue
        ed.clear_scene()
        ch = cc.load_canonical_character(cid, expression=expr)
        if expr.endswith("_redeyes"):
            cc.set_canonical_face(ch, expr, emit_strength=13.5)
        mods = cc.enable_hair_motion(ch, wind_amp=0.042, speed=0.22)
        nm = _count_non_manifold(ch["objects"])
        bpy.ops.file.pack_all()
        dest = cc.VIRAL_DIR / f"{cid}_canonical.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(dest))
        print(f"[saved] {dest.name} | objs={len(ch['objects'])} | hair_mods={len(mods)} | NM={nm}")

    if not only_ids or "brian" in only_ids:
        ed.clear_scene()
        ch = cc.load_canonical_character("brian", expression="confident")
        mods = cc.enable_hair_motion(ch, wind_amp=0.042, speed=0.22)
        bpy.ops.file.pack_all()
        dest = ed.CAST_DIR / "brian_canonical.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(dest))
        print(f"[refreshed] {dest.name} | hair_mods={len(mods)}")


def setup_showcase_stage(width=1920, height=1080, samples=32):
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=width, height=height, samples=samples, exposure=0.10, look="AgX - Punchy", motion_blur=False)
    bpy.context.scene.cycles.denoiser = "OPTIX"
    bpy.context.scene.cycles.adaptive_threshold = 0.035
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.52, rot_z_deg=25.0, bg_visible=False)
    ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.40, bloom_size=0.60, chroma_disp=0.002)

    bpy.ops.mesh.primitive_plane_add(size=42.0, location=(0, 2.0, 0))
    flr = bpy.context.active_object
    flr.name = "ShowcaseFloor"
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("StageFloor", "oak_wood_planks", uv_scale=(9, 9), roughness_mult=0.58))

    bpy.ops.mesh.primitive_plane_add(size=36.0, location=(0, 6.5, 6.0), rotation=(math.radians(90), 0, 0))
    bg = bpy.context.active_object
    bg.name = "StageBack"
    bg_mat = bpy.data.materials.new("Mat_StageBack")
    bsdf = next(n for n in bg_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.055, 0.085, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bg.data.materials.append(bg_mat)

    ed.add_area_light("Key", (-3.4, -6.2, 4.6), (0, 0.2, 1.0), energy=720, size=3.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Fill", (4.5, -4.8, 3.0), (0, 0.2, 1.0), energy=280, size=3.8, color=(0.82, 0.90, 1.0))
    ed.add_area_light("RimCyan", (-3.2, 4.6, 3.6), (0, 0.2, 1.2), energy=500, size=3.6, color=(0.55, 0.86, 1.0))
    ed.add_area_light("RimGold", (3.2, 4.6, 3.6), (0, 0.2, 1.2), energy=460, size=3.6, color=(1.0, 0.82, 0.48))


def _add_riser(x, y, w, h=0.48, d=1.18):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, h * 0.5))
    riser = bpy.context.active_object
    riser.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    riser.data.materials.append(ed.make_polyhaven_pbr_mat("RiserConc", "concrete_floor_02", uv_scale=(4, 1), roughness_mult=0.65, tint=(0.22, 0.24, 0.30, 1.0)))


def render_humanoids_lineup_1():
    print("=== Rendering 01_viral_humanoids_lineup.png (Lineup 1: Classic & Creators v3) ===")
    setup_showcase_stage(1920, 1080, samples=32)
    _add_riser(-0.55, 1.15, 7.6, h=0.48)

    front = [
        ("viral_noob", "starryEyed", (-2.42, -0.58, 0.0), 12),
        ("viral_bacon", "confident", (-1.20, -0.58, 0.0), 6),
        ("viral_speed", "speedBark", (0.00, -0.66, 0.0), 0),
        ("brian", "confident", (1.20, -0.58, 0.0), -6),
        ("viral_acorn", "blushShy", (2.42, -0.58, 0.0), -12),
    ]
    back = [
        ("viral_guest", "evilLaugh_redeyes", (-3.05, 1.05, 0.48), 14),
        ("viral_builderman", "calm", (-1.78, 1.05, 0.48), 8),
        ("viral_caseoh", "sweatPanic", (-0.56, 1.08, 0.48), 3),
        ("viral_kreek", "laughChevron", (0.64, 1.05, 0.48), -4),
        ("viral_archer", "wink", (1.88, 1.05, 0.48), -10),
    ]

    chars = {}
    for cid, expr, loc, rot in front + back:
        ch = cc.load_canonical_character(cid, expression=expr, location=loc, rot_z_deg=rot)
        if expr.endswith("_redeyes"):
            cc.set_canonical_face(ch, expr, emit_strength=13.5)
        chars[cid] = ch

    cc.pose_joint(chars["viral_speed"], "lean", (6, 0, -4))
    cc.pose_joint(chars["viral_speed"], "shoulder_L", (-52, -26, 12))
    cc.pose_joint(chars["viral_speed"], "fore_L", (-36, 0, 0))
    cc.pose_joint(chars["viral_speed"], "shoulder_R", (-58, 28, -12))
    cc.pose_joint(chars["viral_speed"], "fore_R", (-32, 0, 0))
    cc.pose_joint(chars["viral_noob"], "shoulder_L", (-42, -16, 8))
    cc.pose_joint(chars["brian"], "shoulder_R", (-24, 14, -8))
    cc.pose_joint(chars["viral_caseoh"], "shoulder_L", (-24, -22, 8))
    cc.pose_joint(chars["viral_caseoh"], "shoulder_R", (-24, 22, -8))

    ed.create_camera("Cam_ViralHumans1", (-0.15, -7.45, 1.72), (-0.15, 0.25, 1.18), lens=42.0, dof_fstop=7.1, dof_dist=7.7)
    bpy.context.scene.render.filepath = str(OUT_DIR / "01_viral_humanoids_lineup.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] 01_viral_humanoids_lineup.png")


def render_humanoids_lineup_2():
    print("=== Rendering 01b_viral_new_stars_lineup.png (Lineup 2: 10 Stars — CR7, Messi, MrBeast, Leah, NEW Blondie, Bunny, Cleetus, Baller, c00lkidd, 1x1x1x1!) ===")
    setup_showcase_stage(1920, 1080, samples=32)
    _add_riser(0.0, 1.15, 8.2, h=0.48)

    front = [
        ("viral_cr7", "sigmaSmirk", (-2.44, -0.58, 0.0), 12),
        ("viral_messi", "stoicFocus", (-1.22, -0.58, 0.0), 6),
        ("viral_mrbeast", "beastGrin", (0.00, -0.64, 0.0), 0),
        ("viral_leah", "catSmug", (1.22, -0.58, 0.0), -6),
        ("viral_blondie", "starryEyed", (2.44, -0.58, 0.0), -12),
    ]
    back = [
        ("viral_cleetus", "goofyCleetus", (-2.68, 1.08, 0.48), 12),
        ("viral_baller", "ballerCocky", (-1.34, 1.05, 0.48), 6),
        ("viral_bunny_npc", "confident", (0.00, 1.05, 0.48), 0),
        ("viral_c00lkidd", "creepyGrin", (1.34, 1.05, 0.48), -6),
        ("viral_1x1x1x1", "manicGlitch_redeyes", (2.68, 1.05, 0.48), -12),
    ]

    chars = {}
    for cid, expr, loc, rot in front + back:
        ch = cc.load_canonical_character(cid, expression=expr, location=loc, rot_z_deg=rot)
        if expr.endswith("_redeyes"):
            cc.set_canonical_face(ch, expr, emit_strength=13.5)
        chars[cid] = ch

    # Iconic poses: Baller raising his red dodgeball, c00lkidd raising arm/sword, CR7 confident, Cleetus hyped!
    cc.pose_joint(chars["viral_baller"], "shoulder_R", (-132, 22, -10))
    cc.pose_joint(chars["viral_baller"], "shoulder_L", (-78, -14, 6))
    cc.pose_joint(chars["viral_c00lkidd"], "shoulder_L", (-138, -24, 10))
    cc.pose_joint(chars["viral_c00lkidd"], "shoulder_R", (-46, 18, -8))
    cc.pose_joint(chars["viral_cr7"], "shoulder_L", (-24, -18, 6))
    cc.pose_joint(chars["viral_cr7"], "shoulder_R", (-24, 18, -6))
    cc.pose_joint(chars["viral_cleetus"], "shoulder_L", (-32, -24, 8))
    cc.pose_joint(chars["viral_cleetus"], "shoulder_R", (-32, 24, -8))
    cc.pose_joint(chars["viral_bunny_npc"], "shoulder_L", (-28, -16, 8))
    cc.pose_joint(chars["viral_bunny_npc"], "shoulder_R", (-38, 18, -8))
    cc.pose_joint(chars["viral_bunny_npc"], "fore_R", (-42, 0, 0))

    ed.create_camera("Cam_ViralHumans2", (0.0, -7.55, 1.74), (0.0, 0.25, 1.22), lens=42.0, dof_fstop=7.1, dof_dist=7.8)
    bpy.context.scene.render.filepath = str(OUT_DIR / "01b_viral_new_stars_lineup.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] 01b_viral_new_stars_lineup.png")


def render_pets_creatures_catalog():
    print("=== Rendering 02_viral_pets_creatures_catalog.png (5 Official Roblox Studio Creatures + 11 Sculta Pets/Eggs!) ===")
    setup_showcase_stage(1920, 1080, samples=32)

    col = bpy.data.collections.new("ViralPropsCatalog")
    bpy.context.scene.collection.children.link(col)

    _add_riser(0.0, 1.32, 10.6, h=0.16, d=1.65)

    for pname, loc, rot, sc in VIRAL_SCULTA:
        sp.load_prop(pname, col, location=loc, rot_z_deg=rot, scale=sc)
        print(f"  [loaded sculta] {pname} at {loc} scale={sc}")

    for cname, loc, rot, th in VIRAL_ROBLOX_CREATURES:
        rl.load_roblox_creature(cname, col, location=loc, rot_z_deg=rot, target_height=th)
        print(f"  [loaded roblox creature] {cname} at {loc} h={th}m")

    ed.create_camera("Cam_ViralCreatures", (0.0, -10.35, 2.02), (0.0, 0.35, 1.08), lens=34.0, dof_fstop=7.1, dof_dist=10.6)
    bpy.context.scene.render.filepath = str(OUT_DIR / "02_viral_pets_creatures_catalog.png")
    bpy.ops.render.render(write_still=True)
    print("[rendered] 02_viral_pets_creatures_catalog.png")


def render_hair_motion_proof():
    print("=== Rendering 03_hair_motion_proof (Brian + Leah Ashe + NEW Blondie across frames 1, 12, 24) ===")
    setup_showcase_stage(1280, 720, samples=28)

    brian = cc.load_canonical_character("brian", expression="confident", location=(-0.82, 0.0, 0.0), rot_z_deg=12)
    leah = cc.load_canonical_character("viral_leah", expression="catSmug", location=(0.0, -0.06, 0.0), rot_z_deg=0)
    blondie = cc.load_canonical_character("viral_blondie", expression="starryEyed", location=(0.82, 0.0, 0.0), rot_z_deg=-12)

    m_b = cc.enable_hair_motion(brian, wind_amp=0.075, speed=0.28, seed=3)
    m_l = cc.enable_hair_motion(leah, wind_amp=0.080, speed=0.28, seed=7)
    m_bl = cc.enable_hair_motion(blondie, wind_amp=0.080, speed=0.28, seed=11)
    print(f"[hair_proof] Brian={len(m_b)} mods | Leah={len(m_l)} mods | Blondie={len(m_bl)} mods")

    ed.create_camera("Cam_HairClose", (0.0, -3.25, 1.38), (0.0, 0.0, 1.30), lens=48.0, dof_fstop=3.5, dof_dist=3.25)

    for fr in (1, 12, 24):
        bpy.context.scene.frame_set(fr)
        fp = OUT_DIR / f"03_hair_motion_f{fr:02d}.png"
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        print(f"  [rendered] {fp.name}")


def render_qa_closeups(only_ids=None):
    print("=== Rendering close-up QA portraits for rebuilt hairs & new stars ===")
    setup_showcase_stage(512, 512, samples=20)
    ed.create_camera("Cam_QA", (0.55, -2.35, 1.34), (0.0, 0.0, 1.15), lens=48.0, dof_fstop=5.6, dof_dist=2.4)

    targets = [
        ("viral_bacon", "confident", -16),
        ("viral_kreek", "laughChevron", -16),
        ("viral_speed", "hypedPog", -14),
        ("viral_messi", "stoicFocus", -16),
        ("viral_mrbeast", "beastGrin", -16),
        ("viral_leah", "catSmug", -16),
        ("viral_blondie", "starryEyed", -16),
        ("viral_cr7", "sigmaSmirk", -16),
        ("viral_caseoh", "sweatPanic", -14),
        ("viral_acorn", "blushShy", -16),
        ("viral_c00lkidd", "creepyGrin", -14),
        ("viral_baller", "ballerCocky", -16),
    ]
    qa_dir = OUT_DIR / "qa_closeups"
    qa_dir.mkdir(parents=True, exist_ok=True)

    for cid, expr, rot in targets:
        if only_ids and cid not in only_ids:
            continue
        ch = cc.load_canonical_character(cid, expression=expr, location=(0.0, 0.0, 0.0), rot_z_deg=rot)
        if expr.endswith("_redeyes"):
            cc.set_canonical_face(ch, expr, emit_strength=13.5)
        fp = qa_dir / f"{cid}_closeup.png"
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        print(f"  [rendered] {fp.name}")
        for ob in list(ch["objects"]):
            if ob and ob.name in bpy.data.objects:
                bpy.data.objects.remove(ob, do_unlink=True)
        if ch["collection"] and ch["collection"].name in bpy.data.collections:
            bpy.data.collections.remove(ch["collection"])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    refresh_ids = None
    if "--refresh" in argv:
        idx = argv.index("--refresh")
        if idx + 1 < len(argv):
            refresh_ids = set(x.strip() for x in argv[idx + 1].split(",") if x.strip())

    if "--qa-calibrate" in argv:
        cal_ids = {"viral_bacon", "viral_kreek", "viral_speed", "viral_messi", "viral_mrbeast", "viral_leah", "viral_blondie"}
        render_qa_closeups(only_ids=cal_ids)
    elif refresh_ids:
        save_viral_blends(only_ids=refresh_ids)
        render_qa_closeups(only_ids=refresh_ids)
        render_humanoids_lineup_1()
        render_humanoids_lineup_2()
        render_pets_creatures_catalog()
    else:
        save_viral_blends()
        render_humanoids_lineup_1()
        render_humanoids_lineup_2()
        render_pets_creatures_catalog()
        render_hair_motion_proof()
        render_qa_closeups()
    print("[ALL_VIRAL_CATALOG_DONE]")
