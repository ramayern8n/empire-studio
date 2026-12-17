"""Empire Cinema 2.0 — Reusable Sculta GLB Prop Importer & Cycles Material Polisher.
Loads any watertight .glb built in empire-studio-blender/assets/props/sculta/ cleanly into a target
collection, enhances emissive & glass materials for Blender 5.2 Cycles OptiX, and returns a clean root Empty!
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector, Euler

SCULTA_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\assets\props\sculta")


def _polish_sculta_material(mat):
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    nm = mat.name.lower()
    # ONLY boost emission on materials that are actually emissive (glTF defaults Emission Color to white with Strength=0!)
    em_str = bsdf.inputs["Emission Strength"].default_value
    is_emissive_name = any(k in nm for k in ("glow", "led", "flame", "holo", "corered", "exitred", "signglow", "sparkwhite"))
    if em_str > 0.05 or is_emissive_name:
        if is_emissive_name:
            bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
        bsdf.inputs["Emission Strength"].default_value = 9.5 if ("holo" in nm or "core" in nm or "flame" in nm) else (3.5 if "spark" in nm else 6.0)
    else:
        bsdf.inputs["Emission Strength"].default_value = 0.0
    # Crisp refractive glass / crystal
    if any(k in nm for k in ("glass", "crystal")):
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["Alpha"].default_value = 0.30
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88


def load_prop(
    prop_name: str,
    col,
    location=(0, 0, 0),
    rot_z_deg: float = 0.0,
    scale: float = 1.0,
    instance_name: str = None,
):
    """Import a reusable Sculta GLB prop into `col` wrapped under a clean placement Empty."""
    glb = SCULTA_DIR / f"{prop_name}.glb"
    if not glb.exists():
        raise FileNotFoundError(f"Sculta GLB not found: {glb}")

    before_objs = set(bpy.data.objects)
    before_mats = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    new_mats = [m for m in bpy.data.materials if m not in before_mats]

    for m in new_mats:
        _polish_sculta_material(m)

    root = bpy.data.objects.new(instance_name or f"Prop_{prop_name}", None)
    col.objects.link(root)

    is_organic = prop_name.startswith(("pet_", "creature_", "prop_steal_egg_", "boss_steal_egg_"))
    top_objs = [o for o in new_objs if o.parent not in new_objs]
    for o in new_objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.type == "MESH" and o.data:
            # Smooth shading on organic curved pets/creatures/eggs while keeping crisp bevels on blocky props!
            use_sm = is_organic and len(o.data.polygons) >= 48
            for p in o.data.polygons:
                p.use_smooth = use_sm

    for o in top_objs:
        o.parent = root

    root.location = Vector(location)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    root.scale = (scale, scale, scale)
    return root
