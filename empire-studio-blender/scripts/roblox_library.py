"""Empire Cinema 2.5 — Permanent Official Roblox Studio Asset Library Loader (146 GLB Assets).
Loads & polishes unpacked Roblox Studio `.glb` assets from `assets/roblox_library/`:
  - `hairs/`     (16 hero Roblox catalog hairs, cat-ear headphones, Speed dreads, blonde/wavy UGC hairs)
  - `creatures/` (5 official Studio models: 99 Nights Deer, 99 Nights Owl, Tung Tung Sahur, Krampus Boss, Adopt Me Frost Dragon)
  - `pack85/`    (85 modern Roblox hairstyles)
  - `anime40/`   (40 anime/Naruto hairstyles)

All assets are normalized cleanly for Cycles OptiX (`AgX - Punchy`), with opaque Alpha unlinked
(zero transparent bounce stalls), Cinema 2.5 silky hair PBR / tinting, and automatic compatibility
with `canonical_cast.enable_hair_motion(char)`!
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector, Euler, Matrix

STUDIO_ROOT = Path(__file__).resolve().parent.parent
ROBLOX_LIB_DIR = STUDIO_ROOT / "assets" / "roblox_library"

# Calibrated default front-facing yaw (so rot_z_deg=0 ALWAYS faces Blender camera at -Y!) and Cinema 2.5 heights (meters)
CREATURE_DEFAULTS = {
    "deer_99nights": {"yaw_fix": -90.0, "height": 2.15, "roughness": 0.62, "coat": 0.05},
    "owl_99nights": {"yaw_fix": -90.0, "height": 1.85, "roughness": 0.58, "coat": 0.08},
    "tungtung_sahur": {"yaw_fix": 180.0, "height": 1.72, "roughness": 0.48, "coat": 0.14},
    "krampus_boss": {"yaw_fix": -90.0, "height": 2.08, "roughness": 0.52, "coat": 0.18},
    "frost_dragon": {"yaw_fix": 32.0, "height": 1.28, "roughness": 0.34, "coat": 0.38},
}


def _polish_roblox_material(
    mat,
    kind: str = "hair",
    tint_rgb=None,
    tint_mode: str = "MULTIPLY",
    tint_fac: float = 1.0,
    val_mult: float = 1.0,
    sat_mult: float = 1.0,
    replace_diffuse_rgb=None,
    roughness_override: float = None,
    coat_override: float = None,
):
    """Upgrade an imported Roblox Studio glTF material for Blender 5.2 Cycles OptiX (AgX - Punchy)."""
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return

    # 1. CRITICAL: Unlink opaque Alpha on Roblox diffuse PNGs so Cycles never stalls on fake transparency!
    if bsdf.inputs["Alpha"].is_linked:
        for lnk in list(bsdf.inputs["Alpha"].links):
            nt.links.remove(lnk)
    bsdf.inputs["Alpha"].default_value = 1.0

    # 2. Optional full diffuse color override (e.g. pure espresso-black Speed dreads preserving 100% of braided normal map!)
    bc_in = bsdf.inputs["Base Color"]
    if replace_diffuse_rgb is not None:
        for lnk in list(bc_in.links):
            nt.links.remove(lnk)
        bc_in.default_value = (*replace_diffuse_rgb, 1.0)
    elif tint_rgb is not None or abs(val_mult - 1.0) > 1e-3 or abs(sat_mult - 1.0) > 1e-3:
        if bc_in.is_linked:
            src_sock = bc_in.links[0].from_socket
            nt.links.remove(bc_in.links[0])
            cur_sock = src_sock

            if abs(val_mult - 1.0) > 1e-3 or abs(sat_mult - 1.0) > 1e-3:
                hsv = nt.nodes.new("ShaderNodeHueSaturation")
                hsv.inputs["Saturation"].default_value = sat_mult
                hsv.inputs["Value"].default_value = val_mult
                nt.links.new(cur_sock, hsv.inputs["Color"])
                cur_sock = hsv.outputs["Color"]

            if tint_rgb is not None:
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.blend_type = tint_mode
                mix.inputs["Factor"].default_value = tint_fac
                nt.links.new(cur_sock, mix.inputs[6])  # A
                mix.inputs[7].default_value = (*tint_rgb, 1.0)  # B
                cur_sock = mix.outputs[2]  # Result

            nt.links.new(cur_sock, bc_in)
        elif tint_rgb is not None:
            bc_in.default_value = (*tint_rgb, 1.0)

    # 3. Cinema 2.5 PBR surface response by asset class
    if kind == "hair":
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = roughness_override if roughness_override is not None else 0.42
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.48
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat_override if coat_override is not None else 0.16
            bsdf.inputs["Coat Roughness"].default_value = 0.34
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = 0.10
    elif kind == "accessory":
        bsdf.inputs["Roughness"].default_value = roughness_override if roughness_override is not None else 0.32
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat_override if coat_override is not None else 0.35
            bsdf.inputs["Coat Roughness"].default_value = 0.25
    elif kind == "creature":
        if not bsdf.inputs["Roughness"].is_linked:
            bsdf.inputs["Roughness"].default_value = roughness_override if roughness_override is not None else 0.54
        if "Coat Weight" in bsdf.inputs and coat_override is not None:
            bsdf.inputs["Coat Weight"].default_value = coat_override
            bsdf.inputs["Coat Roughness"].default_value = 0.32


def _import_glb_meshes(glb_path: Path, col, skip_parts=None):
    """Import a `.glb` cleanly into `col`, dropping any skipped dummy parts and returning mesh objects."""
    if not glb_path.exists():
        raise FileNotFoundError(f"Roblox library GLB not found: {glb_path}")
    before_objs = set(bpy.data.objects)
    before_mats = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    added = [o for o in bpy.data.objects if o not in before_objs]
    new_mats = [m for m in bpy.data.materials if m not in before_mats]

    skip_lower = [s.lower() for s in (skip_parts or [])]
    kept_meshes = []
    for o in added:
        if o.type == "MESH":
            if any(sk in o.name.lower() for sk in skip_lower):
                bpy.data.objects.remove(o, do_unlink=True)
                continue
            # Bake parent transforms into mesh object world matrix before reparenting
            wmat = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = wmat
            for c_u in list(o.users_collection):
                c_u.objects.unlink(o)
            col.objects.link(o)
            for p in o.data.polygons:
                p.use_smooth = True
            kept_meshes.append(o)
        else:
            bpy.data.objects.remove(o, do_unlink=True)

    return kept_meshes, new_mats


def _compute_world_bounds(meshes):
    bpy.context.view_layer.update()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in meshes:
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
    return mins, maxs


def fit_roblox_head_mesh(char: dict, shrink_x: float = 0.86, shrink_y: float = 0.84, shrink_z: float = 0.90):
    """Smoothly taper ONLY the upper/back/side corners of the wide canonical `Av_Head` skin block
    so official Roblox Studio UGC hairs & cat-ear headphones hug the skull 360° (FRONT, SIDES & BACK!)
    with ZERO skull corners poking out — while leaving the front face (`y < -0.42`, `z < 0.94`)
    100.0% UNTOUCHED so `Av_FaceShell` remains razor-flush with zero gap!
    """
    head = char.get("head")
    face_shell = char.get("face_shell")
    if not head:
        return
    # Locate the rounded skin head block (~12996 verts under Av_Head)
    skin_block = None
    for m in head.children_recursive:
        if m.type == "MESH" and m != face_shell and len(m.data.vertices) >= 4000:
            skin_block = m
            break
    if skin_block is None:
        return

    me = skin_block.data
    bpy.context.view_layer.update()
    to_head = head.matrix_world.inverted() @ skin_block.matrix_world
    from_head = to_head.inverted()

    for v in me.vertices:
        p = to_head @ v.co
        # Keep the entire front face zone (y < -0.44 and z < 0.94) 100% frozen so FaceShell never floats!
        wy = max(0.0, min(1.0, (p.y - (-0.42)) / 0.34))  # 0 at front face -> 1 behind mid-ear
        wz = max(0.0, min(1.0, (p.z - 0.92) / 0.24))     # 0 below brow -> 1 on upper crown
        # Smoothstep blend weight: affects crown top & back/side skull corners cleanly
        w = max(wy, wz)
        w = w * w * (3.0 - 2.0 * w)
        if w <= 1e-4:
            continue

        # Target trimmed Roblox head coordinates around anchor (0, -0.14, 0.56)
        nx = p.x * (1.0 - w * (1.0 - shrink_x))
        # Pull back wall (+Y) gently forward toward y = -0.14; keep front untouched
        ny = -0.14 + (p.y - (-0.14)) * (1.0 - wy * (1.0 - shrink_y))
        nz = 0.56 + (p.z - 0.56) * (1.0 - wz * (1.0 - shrink_z))
        v.co = from_head @ Vector((nx, ny, nz))

    me.update()


def load_roblox_hair(
    char: dict,
    glb_name: str,
    subdir: str = "hairs",
    target_width: float = 1.72,
    target_z_top: float = 1.44,
    offset=(0.0, 0.0, 0.0),
    rot_deg=(0.0, 0.0, 0.0),
    scale_xyz=(1.0, 1.0, 1.0),
    tint_rgb=None,
    tint_mode: str = "MULTIPLY",
    tint_fac: float = 1.0,
    val_mult: float = 1.0,
    sat_mult: float = 1.0,
    replace_diffuse_rgb=None,
    roughness_override: float = None,
    coat_override: float = None,
    clear_old: bool = True,
    skip_parts=None,
    back_drape_out: float = 0.0,
    name_prefix: str = "HairLock_Roblox",
):
    """Mount an official Roblox Studio hairstyle `.glb` directly onto `char['head']` (Av_Head local stud space).
    - Av_Head spans X ∈ [-0.68, +0.68], Y ∈ [-0.60, +0.60] (FRONT = -Y), Z ∈ [0.00, 1.28].
    - Normalizes uniform scale by `target_width` and anchors crown top at `target_z_top` + `offset`,
      so BOTH short hairs and shoulder-length UGC hairs sit cleanly on the skull with ZERO guesswork!
    - Mesh names start with `HairLock_Roblox_` -> automatically animated by `cc.enable_hair_motion(char)`!
    """
    from viral_hair_blender import _clear_old_head_hair

    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []

    if clear_old:
        _clear_old_head_hair(char)

    glb_path = ROBLOX_LIB_DIR / subdir / f"{glb_name}.glb"
    meshes, new_mats = _import_glb_meshes(glb_path, col, skip_parts=skip_parts)
    if not meshes:
        return []

    for m in new_mats:
        _polish_roblox_material(
            m,
            kind="hair",
            tint_rgb=tint_rgb,
            tint_mode=tint_mode,
            tint_fac=tint_fac,
            val_mult=val_mult,
            sat_mult=sat_mult,
            replace_diffuse_rgb=replace_diffuse_rgb,
            roughness_override=roughness_override,
            coat_override=coat_override,
        )

    # Apply requested orientation before measuring width/height in canonical Av_Head space
    rot_mat = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    for ob in meshes:
        ob.matrix_world = rot_mat @ ob.matrix_world

    mins, maxs = _compute_world_bounds(meshes)
    sz = maxs - mins
    base_sc = target_width / max(sz.x, 1e-4)
    sx, sy, sz_m = base_sc * scale_xyz[0], base_sc * scale_xyz[1], base_sc * scale_xyz[2]

    cx = 0.5 * (mins.x + maxs.x)
    cy = 0.5 * (mins.y + maxs.y)
    top_z = maxs.z

    # Bake normalized Av_Head-local coordinates directly into vertex data so `enable_hair_motion` & modifiers behave 100% cleanly!
    sc_mat = Matrix.Diagonal((sx, sy, sz_m, 1.0))
    shift = Vector((-cx * sx + offset[0], -cy * sy + offset[1], -top_z * sz_m + target_z_top + offset[2]))
    tx_mat = Matrix.Translation(shift) @ sc_mat

    out_objs = []
    for idx, ob in enumerate(meshes):
        full_local = tx_mat @ ob.matrix_world
        ob.data.transform(full_local)
        if back_drape_out > 0.0:
            # Smoothly drape lower-back long hair waves cleanly OVER a back hoodie hood (+Y direction)!
            for v in ob.data.vertices:
                if v.co.y > 0.20 and v.co.z < 0.35:
                    t_z = max(0.0, min(1.0, (0.35 - v.co.z) / 0.65))
                    t_y = max(0.0, min(1.0, (v.co.y - 0.20) / 0.30))
                    w = t_z * t_z * (3.0 - 2.0 * t_z) * t_y
                    v.co.y += back_drape_out * w
        ob.data.update()
        ob.matrix_world = Matrix.Identity(4)
        ob.parent = head
        ob.location = Vector((0.0, 0.0, 0.0))
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        ob.scale = Vector((1.0, 1.0, 1.0))
        ob.visible_shadow = False
        ob.name = f"{name_prefix}_{glb_name}_{idx:02d}"
        char["objects"].append(ob)
        out_objs.append(ob)

    return out_objs


def load_roblox_accessory(
    char: dict,
    glb_name: str,
    subdir: str = "hairs",
    target_width: float = 2.05,
    target_z_center: float = 1.08,
    offset=(0.0, 0.0, 0.0),
    rot_deg=(0.0, 0.0, 0.0),
    scale_xyz=(1.0, 1.0, 1.0),
    tint_rgb=None,
    tint_mode: str = "MULTIPLY",
    tint_fac: float = 1.0,
    roughness_override: float = None,
    coat_override: float = None,
    skip_parts=None,
    name_prefix: str = "Acc_Roblox",
):
    """Mount an official Roblox Studio head accessory (headphones, hat, etc.) onto `char['head']`.
    Named `Acc_Roblox_` so `cc.enable_hair_motion(char)` keeps solid accessories 100% rigid!
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return []

    glb_path = ROBLOX_LIB_DIR / subdir / f"{glb_name}.glb"
    meshes, new_mats = _import_glb_meshes(glb_path, col, skip_parts=skip_parts)
    if not meshes:
        return []

    for m in new_mats:
        _polish_roblox_material(
            m,
            kind="accessory",
            tint_rgb=tint_rgb,
            tint_mode=tint_mode,
            tint_fac=tint_fac,
            roughness_override=roughness_override,
            coat_override=coat_override,
        )

    rot_mat = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    for ob in meshes:
        ob.matrix_world = rot_mat @ ob.matrix_world

    mins, maxs = _compute_world_bounds(meshes)
    sz = maxs - mins
    base_sc = target_width / max(sz.x, 1e-4)
    sx, sy, sz_m = base_sc * scale_xyz[0], base_sc * scale_xyz[1], base_sc * scale_xyz[2]

    cx = 0.5 * (mins.x + maxs.x)
    cy = 0.5 * (mins.y + maxs.y)
    cz = 0.5 * (mins.z + maxs.z)

    sc_mat = Matrix.Diagonal((sx, sy, sz_m, 1.0))
    shift = Vector((-cx * sx + offset[0], -cy * sy + offset[1], -cz * sz_m + target_z_center + offset[2]))
    tx_mat = Matrix.Translation(shift) @ sc_mat

    out_objs = []
    for idx, ob in enumerate(meshes):
        full_local = tx_mat @ ob.matrix_world
        ob.data.transform(full_local)
        ob.data.update()
        ob.matrix_world = Matrix.Identity(4)
        ob.parent = head
        ob.location = Vector((0.0, 0.0, 0.0))
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        ob.scale = Vector((1.0, 1.0, 1.0))
        ob.visible_shadow = False
        ob.name = f"{name_prefix}_{glb_name}_{idx:02d}"
        char["objects"].append(ob)
        out_objs.append(ob)

    return out_objs


def load_roblox_creature(
    name: str,
    col,
    location=(0.0, 0.0, 0.0),
    rot_z_deg: float = 0.0,
    target_height: float = None,
    yaw_fix_deg: float = None,
):
    """Import an official Roblox Studio creature/boss/pet `.glb` (`assets/roblox_library/creatures/<name>.glb`)
    normalized cleanly onto `Z = 0` ground in real-world meters, facing `-Y` when `rot_z_deg=0`!
    """
    cfg = CREATURE_DEFAULTS.get(name, {"yaw_fix": 0.0, "height": 1.60, "roughness": 0.54, "coat": 0.10})
    h_goal = target_height if target_height is not None else cfg["height"]
    y_fix = yaw_fix_deg if yaw_fix_deg is not None else cfg["yaw_fix"]

    glb_path = ROBLOX_LIB_DIR / "creatures" / f"{name}.glb"
    meshes, new_mats = _import_glb_meshes(glb_path, col)
    if not meshes:
        return None

    for m in new_mats:
        _polish_roblox_material(
            m,
            kind="creature",
            roughness_override=cfg.get("roughness"),
            coat_override=cfg.get("coat"),
        )

    # Creature-specific hero material fixes (e.g. 99 Nights Deer jet-black pupils & crisp white sclera!)
    if name == "deer_99nights":
        for m in new_mats:
            mn = m.name.lower()
            if "361" in mn:  # Deer99nightsp361Mtl -> iconic huge jet-black staring pupils!
                _polish_roblox_material(
                    m, kind="creature", replace_diffuse_rgb=(0.004, 0.004, 0.005),
                    roughness_override=0.12, coat_override=0.65,
                )
            elif "351" in mn:  # Deer99nightsp351Mtl -> crisp bright white eyeballs!
                _polish_roblox_material(
                    m, kind="creature", replace_diffuse_rgb=(0.95, 0.95, 0.95),
                    roughness_override=0.20, coat_override=0.35,
                )

    mins, maxs = _compute_world_bounds(meshes)
    sz = maxs - mins
    sc = h_goal / max(sz.z, 1e-4)
    cx = 0.5 * (mins.x + maxs.x)
    cy = 0.5 * (mins.y + maxs.y)
    min_z = mins.z

    piv = bpy.data.objects.new(f"RobloxCreature_{name}", None)
    col.objects.link(piv)

    yaw_m = Euler((0.0, 0.0, math.radians(y_fix)), "XYZ").to_matrix().to_4x4()
    sc_m = Matrix.Diagonal((sc, sc, sc, 1.0))
    sh_m = Matrix.Translation(Vector((-cx, -cy, -min_z)))
    norm_m = yaw_m @ sc_m @ sh_m

    for idx, ob in enumerate(meshes):
        ob.data.transform(norm_m @ ob.matrix_world)
        ob.data.update()
        ob.matrix_world = Matrix.Identity(4)
        ob.parent = piv
        ob.name = f"RC_{name}_{idx:02d}"

    piv.location = Vector(location)
    piv.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    return piv
