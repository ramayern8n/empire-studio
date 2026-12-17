"""Empire Cinema 2.5 — Unpack Roblox Studio OBJ exports into clean standalone `.glb` assets!
Splits grouped Studio exports (`01_EXPORTAR_CABELOS_E_ACESSORIOS.obj`, `02_EXPORTAR_CRIATURAS_E_PETS.obj`,
`03_EXPORTAR_PACK_85_CABELOS.obj`, `04_EXPORTAR_PACK_40_ANIME.obj`) by their clean prefix,
centers/normalizes each asset, polishes PBR materials (preserving all diff/nmap/spec/emap textures),
and exports individual self-contained `.glb` files into `assets/roblox_library/` for instant reuse!
"""
import math
import re
import sys
from pathlib import Path
import bpy
from mathutils import Vector

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EXPORTS_DIR = STUDIO_ROOT / "assets" / "roblox_exports"
LIB_DIR = STUDIO_ROOT / "assets" / "roblox_library"
LIB_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def extract_prefix(obj_name: str, mode: str) -> str:
    """Roblox Studio OBJ exporter strips underscores sometimes (e.g. Baconpalhairp011 -> bacon_palhair)
    or keeps them. Match cleanly case-insensitively!
    """
    low = re.sub(r"[^a-z0-9]", "", obj_name.lower())
    if mode == "01":
        known = [
            ("baconpalhair", "bacon_palhair"),
            ("kreekbaseballcap", "kreek_baseballcap"),
            ("kreekmousehat", "kreek_mousehat"),
            ("kreekcap", "kreek_cap"),
            ("kreekhair", "kreek_hair"),
            ("leahcatphoneoff", "leah_catphone_off"),
            ("leahcatphone2", "leah_catphone_2"),
            ("leahkatehair", "leah_kate_hair"),
            ("messicoolhair", "messi_coolhair"),
            ("browncharmer", "brown_charmer"),
            ("acornbun", "acorn_bun"),
            ("speeddreads", "speed_dreads"),
            ("blondesidepart", "blonde_sidepart"),
            ("lushwavyhair", "lush_wavy_hair"),
            ("cutecathair", "cute_cat_hair"),
            ("extraaccessory", "extra_accessory"),
        ]
        for k, tag in known:
            if k in low:
                return tag
    elif mode == "02":
        known = [
            ("deer99nights", "deer_99nights"),
            ("owl99nights", "owl_99nights"),
            ("tungtungsahur", "tungtung_sahur"),
            ("krampusboss", "krampus_boss"),
            ("frostdragon", "frost_dragon"),
        ]
        for k, tag in known:
            if k in low:
                return tag
    elif mode == "03":
        m = re.search(r"pack85h(\d+)", low)
        if m:
            return f"pack85_h{int(m.group(1)):02d}"
    elif mode == "04":
        m = re.search(r"anime40h(\d+)", low)
        if m:
            return f"anime40_h{int(m.group(1)):02d}"
    return low[:24] or "unknown"


def polish_roblox_material(mat, is_hair=False):
    """Upgrade imported Roblox MTL material to crisp Cinema 2.5 Principled BSDF while preserving diff/nmap/spec."""
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    # Roblox OBJ sometimes imports with Roughness=0 or Specular=1 -> clamp to tasteful Cinema PBR!
    if not bsdf.inputs["Roughness"].is_linked:
        bsdf.inputs["Roughness"].default_value = 0.44 if is_hair else 0.48
    if "Specular IOR Level" in bsdf.inputs and not bsdf.inputs["Specular IOR Level"].is_linked:
        bsdf.inputs["Specular IOR Level"].default_value = 0.46 if is_hair else 0.42
    if is_hair and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.14
        bsdf.inputs["Coat Roughness"].default_value = 0.36
    # Fix alpha clip / transparent accidental settings from MTL d=0
    if not bsdf.inputs["Alpha"].is_linked and bsdf.inputs["Alpha"].default_value < 0.05:
        bsdf.inputs["Alpha"].default_value = 1.0


def world_bbox(objs):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type != "MESH" or not ob.data or len(ob.data.vertices) == 0:
            continue
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
    return mins, maxs


def unpack_obj(obj_path: Path, mode: str, out_subdir: Path, is_hair=True, ground_bottom=False):
    if not obj_path.exists():
        print(f"[SKIP] Missing {obj_path}")
        return
    out_subdir.mkdir(parents=True, exist_ok=True)
    clear_scene()
    print(f"=== Importing {obj_path.name} ===")
    # Clean any stray single-merged glb from prior run
    for old in out_subdir.glob("0*exportar*.glb"):
        old.unlink()
    # Roblox Studio OBJ uses `g <PartName>` groups -> MUST pass use_split_groups=True!
    bpy.ops.wm.obj_import(filepath=str(obj_path), use_split_objects=True, use_split_groups=True)

    groups = {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != "MESH" or not ob.data or len(ob.data.vertices) == 0:
            continue
        tag = extract_prefix(ob.name, mode)
        groups.setdefault(tag, []).append(ob)

    print(f"  Found {len(groups)} groups in {obj_path.name}")
    bpy.context.view_layer.update()

    for tag, objs in sorted(groups.items()):
        # Ensure clean world transforms & smooth shading
        for ob in objs:
            for p in ob.data.polygons:
                p.use_smooth = True
            for m in ob.data.materials:
                polish_roblox_material(m, is_hair=is_hair)

        mins, maxs = world_bbox(objs)
        size = maxs - mins
        if size.length < 1e-4:
            continue

        # Shift group so XY is centered at (0,0) and Z is bottom=0 (creatures) or center=0 (hairs/hats)
        cx = 0.5 * (mins.x + maxs.x)
        cy = 0.5 * (mins.y + maxs.y)
        cz = mins.z if ground_bottom else 0.5 * (mins.z + maxs.z)
        shift = Vector((-cx, -cy, -cz))

        bpy.ops.object.select_all(action="DESELECT")
        for ob in objs:
            ob.select_set(True)
            ob.location = ob.location + shift
        bpy.context.view_layer.objects.active = objs[0]
        bpy.context.view_layer.update()

        dest = out_subdir / f"{tag}.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(dest),
            export_format="GLB",
            use_selection=True,
            export_materials="EXPORT",
            export_texcoords=True,
            export_normals=True,
        )
        # Restore shift just in case
        print(f"  [unpacked] {dest.name} | parts={len(objs)} | raw_size=({size.x:.2f}, {size.y:.2f}, {size.z:.2f}) | {dest.stat().st_size // 1024} KB")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = set(argv) if argv else {"01", "02"}
    if "01" in only:
        unpack_obj(EXPORTS_DIR / "01_EXPORTAR_CABELOS_E_ACESSORIOS.obj", "01", LIB_DIR / "hairs", is_hair=True, ground_bottom=False)
    if "02" in only:
        unpack_obj(EXPORTS_DIR / "02_EXPORTAR_CRIATURAS_E_PETS.obj", "02", LIB_DIR / "creatures", is_hair=False, ground_bottom=True)
    if "03" in only:
        unpack_obj(EXPORTS_DIR / "03_EXPORTAR_PACK_85_CABELOS.obj", "03", LIB_DIR / "pack85", is_hair=True, ground_bottom=False)
    if "04" in only:
        unpack_obj(EXPORTS_DIR / "04_EXPORTAR_PACK_40_ANIME.obj", "04", LIB_DIR / "anime40", is_hair=True, ground_bottom=False)
    print("[UNPACK_DONE]")
