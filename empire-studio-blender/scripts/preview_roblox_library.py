"""Quick orientation & quality preview sheet of unpacked Roblox Library GLBs (hairs + creatures)."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed

LIB_DIR = STUDIO_ROOT / "assets" / "roblox_library"
OUT_DIR = ed.RENDERS_DIR / "viral_cast" / "roblox_lib_preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_stage():
    ed.clear_scene()
    ed.setup_render_gpu(engine="BLENDER_EEVEE", width=480, height=480, samples=16, exposure=0.12, look="AgX - Punchy", motion_blur=False)
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.65, rot_z_deg=25.0, bg_visible=False)
    ed.add_area_light("Key", (-2.5, -4.5, 3.5), (0, 0, 0), energy=420, size=2.5, color=(1.0, 0.97, 0.92))
    ed.add_area_light("Fill", (3.0, -3.5, 2.0), (0, 0, 0), energy=200, size=3.0, color=(0.85, 0.92, 1.0))
    ed.create_camera("Cam", (0.65, -3.1, 0.75), (0.0, 0.0, 0.0), lens=48.0)


def render_glb(glb_path: Path, out_png: Path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    added = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in added if o.type == "MESH"]
    # Unlink opaque Alpha on Roblox diffuse textures so shaders never render invisible!
    for ob in meshes:
        for m in ob.data.materials:
            if m and m.node_tree:
                bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf and bsdf.inputs["Alpha"].is_linked:
                    for lnk in list(bsdf.inputs["Alpha"].links):
                        m.node_tree.links.remove(lnk)
                    bsdf.inputs["Alpha"].default_value = 1.0
    # Normalize size to ~1.5m max dim centered at (0,0,0) for crystal-clear inspection!
    bpy.context.view_layer.update()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in meshes:
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
    sz = maxs - mins
    m_dim = max(sz.x, sz.y, sz.z, 1e-4)
    sc = 1.55 / m_dim
    ctr = 0.5 * (mins + maxs)
    piv = bpy.data.objects.new("TmpPiv", None)
    bpy.context.scene.collection.objects.link(piv)
    for o in added:
        if o.parent is None:
            o.parent = piv
    piv.scale = (sc, sc, sc)
    piv.location = -ctr * sc
    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    for o in added + [piv]:
        if o and o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)


if __name__ == "__main__":
    setup_stage()
    targets = [
        ("hairs", "bacon_palhair"),
        ("hairs", "kreek_cap"),
        ("hairs", "kreek_baseballcap"),
        ("hairs", "kreek_mousehat"),
        ("hairs", "kreek_hair"),
        ("hairs", "leah_catphone_off"),
        ("hairs", "leah_catphone_2"),
        ("hairs", "leah_kate_hair"),
        ("hairs", "messi_coolhair"),
        ("hairs", "brown_charmer"),
        ("hairs", "acorn_bun"),
        ("hairs", "speed_dreads"),
        ("hairs", "blonde_sidepart"),
        ("hairs", "lush_wavy_hair"),
        ("hairs", "cute_cat_hair"),
        ("creatures", "deer_99nights"),
        ("creatures", "owl_99nights"),
        ("creatures", "tungtung_sahur"),
        ("creatures", "krampus_boss"),
        ("creatures", "frost_dragon"),
    ]
    for sub, name in targets:
        p = LIB_DIR / sub / f"{name}.glb"
        if p.exists():
            render_glb(p, OUT_DIR / f"{name}.png")
            print(f"[previewed] {name}")
    print("[PREVIEW_ALL_DONE]")
