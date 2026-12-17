"""Empire Studios 'Never Laugh At The Baby Cow' (Funny Remix) — Full 366-frame (12.20s @ 30fps) Blender Cycles OptiX Animation!

Features:
- Canonical Brian (100% preserved geometry, purple ES varsity jacket, classic square blocky hands, canonical expressions)
- Reusable Sunny Pasture Set (Poly Haven 2K blue-sky HDRI, lush 3D tall grass & wildflowers, wooden ranch fence, distant treeline)
- Breakaway Livestock Trailer with glowing white eyes in dark interior + dramatic Beat 5 explosion (flying steel roof/walls/hay/dust!)
- Photorealistic spotted Baby Calf & towering horned Giant Mama Cow with articulated jaw & wet pink tongue
- User-requested comedy gold:
  1. ZERO tongue clipping: giant wet pink tongue sweeps cleanly UPWARD across the front surface of Brian's face!
  2. Wet saliva/water splash droplets bursting outward during the lick + glistening drool drops sliding down Brian's face!
  3. Slicked-back glossy wet hair right after the lick (front bangs flattened/plastered back exposing his drenched forehead!)
  4. Brian's purple 'ES' cap flips off in a spinning arc and lands snugly on top of the cute baby calf's head for the held ending!

Usage:
  --mode board   -> Renders 12 key narrative frames (540x960, fast ~65s) + contact sheet for look review
  --mode render  -> Renders all 366 frames at full 1080x1920 (Cycles OptiX 24 spp + OPTIX denoiser + Motion Blur)
  --start N --end M -> Partial/resumable frame rendering
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "baby_cow"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

TOTAL_FRAMES = 366  # 12.20 s @ 30 fps (+ 3.55 s real clip = 15.75 s total Short!)

# 12 key frames spanning every beat & comedy detail for the Look Board!
BOARD_FRAMES = [10, 24, 42, 62, 86, 118, 168, 214, 244, 281, 294, 348]


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec(v0, v1, t: float):
    return tuple(lerp(a, b, t) for a, b in zip(v0, v1))


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def set_tree_hide(root_obj, hidden: bool):
    if not root_obj:
        return
    root_obj.hide_render = hidden
    root_obj.hide_viewport = hidden
    for ch in root_obj.children_recursive:
        ch.hide_render = hidden
        ch.hide_viewport = hidden


def make_water_saliva_mat(name: str = "Saliva_Water"):
    """Crystal-clear glossy refractive water/saliva droplets (transparent liquid sheen, never milky white!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (0.94, 0.98, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.015
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Alpha"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.96
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.01
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.95
    return mat


def make_snort_steam_mat(name: str = "Cow_SnortSteam"):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (0.95, 0.96, 0.98, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Alpha"].default_value = 0.36
    return mat


def separate_brian_cap_and_hair(brian: dict):
    """Split Brian's Av_Head hair+cap group cleanly into:
    - Brian_Cap_Pivot (purple ES cap, buckle, button, ES embroidered badge -> flies off onto baby calf!)
    - Brian_Hair_Pivot (brown hair strands -> slicks flat & glossy wet straight backward after the lick!)
    - Also finds Brian's head skin material so we can make his face glistening wet after the lick!
    """
    head = brian.get("head")
    if not head:
        return None, None, [], None, []

    hair_cap_group = None
    head_skin_mat = None
    for ch in head.children:
        if ch.type == "EMPTY" and len(ch.children) > 20:
            hair_cap_group = ch
        elif ch.type == "MESH" and ch != brian.get("face_shell") and ch.data and ch.data.materials:
            head_skin_mat = ch.data.materials[0]

    if not hair_cap_group:
        return None, None, [], head_skin_mat, []

    cap_objs = []
    hair_objs = []
    hair_mats = set()

    for o in list(hair_cap_group.children):
        if o.type != "MESH" or not o.data or not o.data.materials:
            continue
        mat = o.data.materials[0]
        is_cap = False
        if mat and mat.use_nodes:
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bc = bsdf.inputs["Base Color"]
                if bsdf.inputs["Alpha"].is_linked:
                    is_cap = True
                elif bc.is_linked:
                    tex_node = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"), None)
                    if tex_node and tex_node.image:
                        img = tex_node.image
                        w, h = img.size[0], img.size[1]
                        if w > 0 and h > 0:
                            px = img.pixels
                            for fx, fy in ((0.5, 0.5), (0.25, 0.25), (0.75, 0.75), (0.5, 0.25), (0.25, 0.5)):
                                idx = (int(fy * (h - 1)) * w + int(fx * (w - 1))) * 4
                                r, g, b, a = px[idx], px[idx + 1], px[idx + 2], px[idx + 3]
                                if (b > g * 1.12) or (a < 0.95) or (r > 0.50 and g > 0.30 and b < 0.15):
                                    is_cap = True
                                    break
                else:
                    r, g, b = bc.default_value[0], bc.default_value[1], bc.default_value[2]
                    if (b > r and b > g) or (r > 0.40 and g > 0.18 and b < 0.05):
                        is_cap = True
        if is_cap:
            cap_objs.append(o)
        else:
            hair_objs.append(o)
            if mat:
                hair_mats.add(mat)

    # Create Cap Pivot and Hair Pivot cleanly at identity inside hair_cap_group
    cap_pivot = bpy.data.objects.new("Brian_Cap_Pivot", None)
    brian["collection"].objects.link(cap_pivot)
    cap_pivot.parent = hair_cap_group
    cap_pivot.location = Vector((0, 0, 0))
    cap_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
    cap_pivot.scale = (1, 1, 1)

    for o in cap_objs:
        ml = o.matrix_local.copy()
        o.parent = cap_pivot
        o.matrix_local = ml

    # Compute exact local bounding-box center & min_z of cap relative to cap_pivot (via world space / 0.30)!
    bpy.context.view_layer.update()
    inv_cp = cap_pivot.matrix_world.inverted()
    cap_pts = []
    for o in cap_objs:
        for c in o.bound_box:
            cap_pts.append(inv_cp @ (o.matrix_world @ Vector(c)))
    cap_meta = {
        "avg_x": sum(p.x for p in cap_pts) / len(cap_pts) if cap_pts else 0.0,
        "avg_y": sum(p.y for p in cap_pts) / len(cap_pts) if cap_pts else 0.0,
        "min_z": min(p.z for p in cap_pts) if cap_pts else 0.0,
        "avg_z": sum(p.z for p in cap_pts) / len(cap_pts) if cap_pts else 0.0,
    }
    print(f"[cap_meta exact local] {cap_meta}")

    # Separate hair into FRONT bangs (cy < -0.05 in Av_Head local, where -Y is Brian's FACE front!)
    hair_pivot = bpy.data.objects.new("Brian_Hair_Pivot", None)
    brian["collection"].objects.link(hair_pivot)
    hair_pivot.parent = hair_cap_group
    hair_pivot.location = Vector((0, 0, 0))
    hair_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
    hair_pivot.scale = (1, 1, 1)

    front_bangs = []
    inv_hp = hair_pivot.matrix_world.inverted()
    for o in hair_objs:
        ml = o.matrix_local.copy()
        o.parent = hair_pivot
        o.matrix_local = ml
        pts = [inv_hp @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
        cy = sum(p.y for p in pts) / len(pts)
        cz = sum(p.z for p in pts) / len(pts)
        if cy < -0.05:  # Front bangs & front-side strands near forehead!
            front_bangs.append((o, ml.copy(), cy, cz))

    print(f"[brian] cap_objs={len(cap_objs)}, hair_objs={len(hair_objs)}, front_bangs={len(front_bangs)}, hair_mats={len(hair_mats)}")
    return cap_pivot, hair_pivot, front_bangs, head_skin_mat, list(hair_mats), cap_meta, hair_cap_group


def build_fx_objects(col, brian_head):
    """Build reusable glossy water/saliva splash droplets, sliding face drool drops, and cow snort puffs!"""
    saliva_mat = make_water_saliva_mat("Saliva_WaterMat")
    steam_mat = make_snort_steam_mat("Cow_SnortSteamMat")
    rng = random.Random(909)

    # 1. 22 Glossy flying saliva / water splash droplets (world space, burst during Beat 6 lick!)
    splashes = []
    for i in range(22):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.016, 0.042), location=(0, 0, -20))
        sp = bpy.context.active_object
        sp.name = f"Saliva_Splash_{i:02d}"
        sp.scale = (0.72, 0.72, rng.uniform(1.45, 2.40))  # Stretched teardrop water droplets!
        sp.data.polygons.foreach_set("use_smooth", [True] * len(sp.data.polygons))
        sp.data.materials.append(saliva_mat)
        for c in list(sp.users_collection):
            c.objects.unlink(sp)
        col.objects.link(sp)
        # Pre-assign ballistic burst velocity vector (spraying radially out from Brian's face!)
        ang = rng.uniform(0, 2 * math.pi)
        spd = rng.uniform(0.95, 2.35)
        vx = math.cos(ang) * spd * 0.9
        vy = rng.uniform(-1.1, 0.5)
        vz = rng.uniform(0.85, 2.55)
        t_delay = rng.uniform(0.0, 9.0)  # Staggered burst along the upward tongue swipe!
        splashes.append((sp, (vx, vy, vz), t_delay))

    # 2. 7 Glistening saliva / drool streaks & beads RIGHT ON BRIAN'S FRONT FACE!
    # Verified exact Av_FaceShell local coords inside Av_Head: x in [-0.64, +0.64], y = -0.604 (front!), z in [0.00, 1.28]!
    drools = []
    drool_specs = [
        # (x_local, y_local, z_start, radius_x, radius_z, drip_speed) — natural glossy clear water beads & streaks!
        (-0.42, -0.62, 1.05, 0.044, 0.105, 0.0022),  # Forehead left wet drip
        (0.38,  -0.62, 1.08, 0.040, 0.095, 0.0020),  # Forehead right wet drip
        (0.06,  -0.62, 1.12, 0.036, 0.088, 0.0018),  # Center forehead bead
        (-0.46, -0.62, 0.56, 0.048, 0.125, 0.0026),  # Left cheek slobber streak
        (0.44,  -0.62, 0.52, 0.045, 0.115, 0.0024),  # Right cheek slobber streak
        (-0.18, -0.62, 0.24, 0.048, 0.130, 0.0030),  # Chin left drool drip
        (0.24,  -0.62, 0.28, 0.042, 0.105, 0.0026),  # Chin right drool drip
    ]
    for i, (dx, dy, dz, rx, rz, spd) in enumerate(drool_specs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0, location=(dx, dy, dz))
        dr = bpy.context.active_object
        dr.name = f"Face_Drool_{i:02d}"
        dr.scale = (rx, 0.045, rz)
        dr.data.polygons.foreach_set("use_smooth", [True] * len(dr.data.polygons))
        dr.data.materials.append(saliva_mat)
        for c in list(dr.users_collection):
            c.objects.unlink(dr)
        col.objects.link(dr)
        dr.parent = brian_head
        dr.hide_render = True
        drools.append((dr, dx, dy, dz, rx, rz, spd))

    # 3. 2 White cartoon-realistic snort steam puffs from Giant Cow's nostrils (Beat 6!)
    snorts = []
    for i, side in enumerate((-1, 1)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=(0, 0, -20))
        sn = bpy.context.active_object
        sn.name = f"Snort_Steam_{i}"
        sn.data.polygons.foreach_set("use_smooth", [True] * len(sn.data.polygons))
        sn.data.materials.append(steam_mat)
        for c in list(sn.users_collection):
            c.objects.unlink(sn)
        col.objects.link(sn)
        sn.hide_render = True
        snorts.append((sn, side))

    return splashes, drools, snorts


def set_wetness(head_skin_mat, hair_mats, wet_amount: float):
    """Gradually make Brian's face & slicked-back hair glistening soaking-wet right as the tongue licks him!"""
    if head_skin_mat and head_skin_mat.use_nodes:
        bsdf = next((n for n in head_skin_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Roughness"].default_value = lerp(0.44, 0.10, wet_amount)
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = lerp(0.0, 1.0, wet_amount)
                bsdf.inputs["Coat Roughness"].default_value = 0.04
    for m in hair_mats:
        if m and m.use_nodes:
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Roughness"].default_value = lerp(0.46, 0.11, wet_amount)
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = lerp(0.12, 1.0, wet_amount)
                    bsdf.inputs["Coat Roughness"].default_value = 0.05


def setup_scene():
    """Open sunny_pasture.blend, append Trailer + Calf + Giant Cow + Canonical Brian + FX, return handles dict."""
    bpy.ops.wm.open_mainfile(filepath=str(ed.SETS_DIR / "sunny_pasture.blend"))

    append_collection(ed.ASSETS_DIR / "props" / "livestock_trailer.blend", "LivestockTrailer")
    append_collection(ed.ASSETS_DIR / "creatures" / "cow_calf.blend", "CowCalf")
    append_collection(ed.ASSETS_DIR / "creatures" / "giant_bull_cow.blend", "GiantCow")

    fx_col = bpy.data.collections.new("FX_BabyCow")
    bpy.context.scene.collection.children.link(fx_col)

    brian = cc.load_canonical_character("brian", expression="confident", location=(0.05, -1.55, 0.0), rot_z_deg=172.0)
    cap_pivot, hair_pivot, front_bangs, head_skin_mat, hair_mats, cap_meta, hair_cap_group = separate_brian_cap_and_hair(brian)
    splashes, drools, snorts = build_fx_objects(fx_col, brian["head"])

    # Prepare explosion debris velocity vectors (deterministic!)
    rng_exp = random.Random(4242)
    debris_root = bpy.data.objects.get("Trailer_ExplosionDebris")
    debris_shards = []
    debris_dusts = []
    if debris_root:
        for ch in debris_root.children:
            if "Shard" in ch.name:
                ang = rng_exp.uniform(-math.pi, math.pi)
                spd = rng_exp.uniform(3.2, 7.5)
                vx = math.cos(ang) * spd
                vy = math.sin(ang) * spd * 0.7 - 1.2
                vz = rng_exp.uniform(3.5, 8.2)
                spin = (rng_exp.uniform(-420, 420), rng_exp.uniform(-420, 420), rng_exp.uniform(-420, 420))
                debris_shards.append((ch, ch.location.copy(), (vx, vy, vz), spin))
            elif "Dust" in ch.name:
                ang = rng_exp.uniform(0, 2 * math.pi)
                rad = rng_exp.uniform(1.2, 4.2)
                tx = math.cos(ang) * rad
                ty = math.sin(ang) * rad * 0.75 - 0.6
                tz = rng_exp.uniform(0.6, 3.6)
                debris_dusts.append((ch, (tx, ty, tz), rng_exp.uniform(0.9, 1.9)))

    # Record rest transforms of breakaway trailer parts
    trailer_parts = {}
    for nm in ("Trailer_Wall_L", "Trailer_Wall_R", "Trailer_Roof", "Trailer_Front", "Trailer_Door_Pivot"):
        o = bpy.data.objects.get(nm)
        if o:
            trailer_parts[nm] = (o, o.location.copy(), o.rotation_euler.copy())

    cam = ed.create_camera("Cam_Main", (0.58, -5.05, 1.15), (0.0, 0.65, 1.50), lens=35.0, dof_fstop=5.0, dof_dist=4.0)

    handles = {
        "cam": cam,
        "brian": brian,
        "cap_pivot": cap_pivot,
        "hair_pivot": hair_pivot,
        "front_bangs": front_bangs,
        "hair_cap_group": hair_cap_group,
        "head_skin_mat": head_skin_mat,
        "hair_mats": hair_mats,
        "cap_meta": cap_meta,
        "splashes": splashes,
        "drools": drools,
        "snorts": snorts,
        "trailer_root": bpy.data.objects.get("Trailer_Root"),
        "trailer_parts": trailer_parts,
        "door_pivot": bpy.data.objects.get("Trailer_Door_Pivot"),
        "eyes_root": bpy.data.objects.get("Trailer_GlowingEyes"),
        "debris_root": debris_root,
        "debris_shards": debris_shards,
        "debris_dusts": debris_dusts,
        "calf_root": bpy.data.objects.get("CowCalf_Root"),
        "calf_body": bpy.data.objects.get("CowCalf_Body"),
        "calf_head": bpy.data.objects.get("CowCalf_Head"),
        "calf_ear_L": bpy.data.objects.get("CowCalf_Ear_L"),
        "calf_ear_R": bpy.data.objects.get("CowCalf_Ear_R"),
        "calf_tail": bpy.data.objects.get("CowCalf_Tail"),
        "calf_legs": {k: bpy.data.objects.get(f"CowCalf_Leg_{k}") for k in ("FL", "FR", "BL", "BR")},
        "giant_root": bpy.data.objects.get("GiantCow_Root"),
        "giant_body": bpy.data.objects.get("GiantCow_Body"),
        "giant_head": bpy.data.objects.get("GiantCow_Head"),
        "giant_jaw": bpy.data.objects.get("GiantCow_Jaw"),
        "giant_tongue": bpy.data.objects.get("GiantCow_Tongue"),
        "giant_ear_L": bpy.data.objects.get("GiantCow_Ear_L"),
        "giant_ear_R": bpy.data.objects.get("GiantCow_Ear_R"),
        "giant_tail": bpy.data.objects.get("GiantCow_Tail"),
        "giant_legs": {k: bpy.data.objects.get(f"GiantCow_Leg_{k}") for k in ("FL", "FR", "BL", "BR")},
        "last_face": None,
    }
    return handles


def set_cam(cam, loc, target, lens: float, dof_fstop: float = 4.0, shake_amp: float = 0.0, f: int = 1):
    sx = shake_amp * math.sin(f * 2.9) if shake_amp > 0 else 0.0
    sy = shake_amp * math.cos(f * 3.7) if shake_amp > 0 else 0.0
    sz = shake_amp * math.sin(f * 4.3 + 1.1) if shake_amp > 0 else 0.0
    cam.location = Vector((loc[0] + sx, loc[1] + sy, loc[2] + sz))
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = dof_fstop
    cam.data.dof.focus_distance = max(0.5, direction.length)


def reset_brian_joints(brian):
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(brian, j, (0, 0, 0))


def set_face_cached(h, expr: str):
    if h["last_face"] != expr:
        cc.set_canonical_face(h["brian"], expr)
        h["last_face"] = expr


def apply_frame(h: dict, f: int):
    """Deterministically evaluate every character, animal, trailer panel, FX, hair-slick, cap arc & camera at frame f!"""
    brian = h["brian"]
    tr = h["trailer_root"]
    door = h["door_pivot"]
    eyes = h["eyes_root"]
    calf = h["calf_root"]
    calf_head = h["calf_head"]
    giant = h["giant_root"]
    giant_head = h["giant_head"]
    giant_jaw = h["giant_jaw"]
    giant_tongue = h["giant_tongue"]
    cap_pivot = h["cap_pivot"]
    hair_pivot = h["hair_pivot"]

    # Base trailer placement (back door at y = -0.30, slightly angled for 3D depth)
    tr.location = Vector((0.0, 1.50, 0.0))
    tr.rotation_euler = Euler((0, 0, math.radians(-8.0)), "XYZ")

    # Reset breakaway trailer parts to intact rest pose first
    for nm, (obj, rloc, rrot) in h["trailer_parts"].items():
        obj.location = rloc.copy()
        obj.rotation_euler = rrot.copy()
        set_tree_hide(obj, False)
    if h["debris_root"]:
        h["debris_root"].scale = (0.001, 0.001, 0.001)
        set_tree_hide(h["debris_root"], True)

    # Reset Brian joints, hair slick, wetness, FX
    reset_brian_joints(brian)
    for sp, _, _ in h["splashes"]:
        sp.location = Vector((0, 0, -20))
        sp.hide_render = True
    for dr, dx, dy, dz, rx, rz, _ in h["drools"]:
        dr.location = Vector((dx, dy, dz))
        dr.scale = (rx, 0.032, rz)
        dr.hide_render = True
    for sn, _ in h["snorts"]:
        sn.hide_render = True

    # Reset calf & giant leg walks
    for lg in h["calf_legs"].values():
        if lg:
            lg.rotation_euler = Euler((0, 0, 0), "XYZ")
    for lg in h["giant_legs"].values():
        if lg:
            lg.rotation_euler = Euler((0, 0, 0), "XYZ")
    if h["calf_body"]:
        h["calf_body"].location = Vector((0, 0, 0))
        h["calf_body"].rotation_euler = Euler((0, 0, 0), "XYZ")
    if h["giant_body"]:
        h["giant_body"].location = Vector((0, 0, 0))
        h["giant_body"].rotation_euler = Euler((0, 0, 0), "XYZ")

    # Default: cap stays natively on Brian's head, hair normal, dry!
    if cap_pivot and h["hair_cap_group"]:
        cap_pivot.parent = h["hair_cap_group"]
        cap_pivot.matrix_parent_inverse.identity()
        cap_pivot.location = Vector((0, 0, 0))
        cap_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
        cap_pivot.scale = (1, 1, 1)
    if hair_pivot:
        hair_pivot.location = Vector((0, 0, 0))
        hair_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
        hair_pivot.scale = (1, 1, 1)
    for bo, rest_ml, _, _ in h["front_bangs"]:
        bo.matrix_local = rest_ml.copy()
    set_wetness(h["head_skin_mat"], h["hair_mats"], 0.0)

    # Default giant cow hidden far behind until explosion (f >= 205)
    giant.location = Vector((0.0, 2.0, -20.0))
    giant.rotation_euler = Euler((0, 0, 0), "XYZ")
    giant_head.rotation_euler = Euler((math.radians(12), 0, 0), "XYZ")
    giant_jaw.rotation_euler = Euler((0, 0, 0), "XYZ")
    giant_tongue.scale = (0.01, 0.01, 0.01)

    # Default glowing eyes off
    set_tree_hide(eyes, True)
    eyes.location = Vector((0.05, 0.78, 1.72))
    eyes.scale = (1.0, 1.0, 1.0)

    # Subtle ambient life on calf ears & tail
    if h["calf_ear_L"]:
        h["calf_ear_L"].rotation_euler = Euler((math.radians(-4), math.radians(8 + 6 * math.sin(f * 0.28)), math.radians(16)), "XYZ")
    if h["calf_ear_R"]:
        h["calf_ear_R"].rotation_euler = Euler((math.radians(-4), math.radians(-8 - 6 * math.sin(f * 0.28 + 0.5)), math.radians(-16)), "XYZ")
    if h["calf_tail"]:
        h["calf_tail"].rotation_euler = Euler((0, math.radians(14 * math.sin(f * 0.35)), 0), "XYZ")

    # =========================================================================
    # BEAT 1 (f 1..46): BRIAN UNLATCHES DOOR & LAUNCHES ONTO TRAILER ROOF!
    # =========================================================================
    if f <= 46:
        set_face_cached(h, "confident" if f < 17 else "scream")
        calf.location = Vector((0.0, 0.85, 0.48))
        calf.rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
        calf_head.rotation_euler = Euler((math.radians(6), 0, math.radians(5)), "XYZ")

        if f <= 13:
            # Standing behind closed trailer reaching out toward left latch handle
            t = smoothstep((f - 1) / 12.0)
            brian["world"].location = Vector((0.05, -1.42, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(172)), "XYZ")
            cc.pose_joint(brian, "shoulder_L", (lerp(10, 58, t), lerp(-6, -18, t), 0))
            cc.pose_joint(brian, "fore_L", (lerp(12, 22, t), 0, 0))
            cc.pose_joint(brian, "shoulder_R", (6, 8, 0))
            door.rotation_euler = Euler((0, 0, 0), "XYZ")
        elif f <= 19:
            # Anticipation crouch squash right before cartoon super-jump!
            t = smoothstep((f - 13) / 6.0)
            brian["world"].location = Vector((0.05, -1.42, lerp(0.0, -0.22, t)))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(172)), "XYZ")
            cc.pose_joint(brian, "lean", (lerp(0, 26, t), 0, 0))
            cc.pose_joint(brian, "hip_L", (lerp(0, -34, t), 0, 0))
            cc.pose_joint(brian, "hip_R", (lerp(0, -34, t), 0, 0))
            cc.pose_joint(brian, "knee_L", (lerp(0, 56, t), 0, 0))
            cc.pose_joint(brian, "knee_R", (lerp(0, 56, t), 0, 0))
            cc.pose_joint(brian, "shoulder_L", (lerp(58, -32, t), -14, 0))
            cc.pose_joint(brian, "shoulder_R", (lerp(6, -32, t), 14, 0))
            # Trailer shakes slightly as door latch pops!
            tr.location = Vector((0.025 * math.sin(f * 3.5), 1.50, 0.0))
            door.rotation_euler = Euler((0, 0, math.radians(-5 * t)), "XYZ")
        elif f <= 34:
            # CARTOON SUPER-LEAP STRAIGHT UP ONTO THE ROOF (heavy motion blur!)
            t = (f - 19) / 15.0  # 0..1
            # Parabolic arc starting at Z=0, peaking at Z=4.15m, landing cleanly on roof Z=2.38m!
            z_arc = lerp(0.0, 2.38, t) + 2.75 * 4.0 * t * (1.0 - t)
            y_pos = lerp(-1.42, 0.35, smoothstep(t))
            brian["world"].location = Vector((0.05, y_pos, z_arc))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(172)), "XYZ")
            cc.pose_joint(brian, "lean", (lerp(-14, 18, t), 0, 0))
            cc.pose_joint(brian, "shoulder_L", (145, -36, 0))
            cc.pose_joint(brian, "shoulder_R", (145, 36, 0))
            cc.pose_joint(brian, "hip_L", (-38, 0, 0))
            cc.pose_joint(brian, "hip_R", (22, 0, 0))
            cc.pose_joint(brian, "knee_L", (62, 0, 0))
            cc.pose_joint(brian, "knee_R", (32, 0, 0))
            # Back door swings wide open as Brian lands!
            td = smoothstep((f - 27) / 14.0)
            door.rotation_euler = Euler((0, 0, math.radians(lerp(-5, -118, td))), "XYZ")
        else:
            # Landed cleanly on trailer roof (Z=2.38) with bouncy crouch-recovery looking down at open door!
            t = smoothstep((f - 34) / 12.0)
            squash = -0.14 * math.sin(min(1.0, (f - 34) / 5.0) * math.pi)
            brian["world"].location = Vector((0.05, 0.35, 2.38 + squash))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(lerp(172, 10, t))), "XYZ")
            cc.pose_joint(brian, "lean", (lerp(28, 18, t), 0, 0))
            cc.pose_joint(brian, "head", (lerp(-22, -26, t), 0, 0))
            cc.pose_joint(brian, "shoulder_L", (lerp(65, 28, t), -22, 0))
            cc.pose_joint(brian, "shoulder_R", (lerp(65, 28, t), 22, 0))
            td = smoothstep((f - 27) / 14.0)
            door.rotation_euler = Euler((0, 0, math.radians(lerp(-5, -118, td))), "XYZ")
            # Baby calf steps forward to edge of trailer floor!
            tc = smoothstep((f - 34) / 12.0)
            calf.location = Vector((0.0, lerp(0.85, -0.05, tc), 0.48))

        # Camera subtly tilts up as Brian rockets onto roof, then frames open door + calf!
        cam_z_aim = 1.55 + (0.65 * math.sin(smoothstep((f - 18) / 18.0) * math.pi) if f >= 18 else 0.0)
        set_cam(h["cam"], (0.62, -5.25, 1.18), (0.02, 0.55, cam_z_aim), lens=34.0, dof_fstop=5.0, f=f)

    # =========================================================================
    # BEAT 2 (f 47..96): DARK TRAILER GLOWING EYES + CUTE BABY CALF HOPS OUT!
    # =========================================================================
    elif f <= 96:
        door.rotation_euler = Euler((0, 0, math.radians(-118)), "XYZ")
        # Eerie glowing white eyes visible deep inside dark trailer!
        set_tree_hide(eyes, False)
        blink = 0.12 if (56 <= f <= 58) else 1.0
        eyes.scale = (1.0, 1.0, blink)
        eyes.location = Vector((0.04, 0.85, 1.70))

        # Brian perched on roof watching down
        brian["world"].location = Vector((0.05, 0.20, 2.38))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(8)), "XYZ")
        cc.pose_joint(brian, "lean", (22, 0, 0))
        cc.pose_joint(brian, "head", (-24, 0, 0))
        set_face_cached(h, "surprised")

        if f <= 62:
            # Cute baby calf peeks out from trailer doorway (f 47..62)
            t = smoothstep((f - 47) / 15.0)
            calf.location = Vector((0.08, lerp(-0.05, -0.32, t), 0.48))
            calf.rotation_euler = Euler((0, 0, math.radians(lerp(-8, -14, t))), "XYZ")
            calf_head.rotation_euler = Euler((math.radians(lerp(8, -6, t)), math.radians(6 * math.sin(f * 0.2)), math.radians(10)), "XYZ")
        elif f <= 74:
            # Playful hop off the trailer floor into the tall sunny grass!
            t = (f - 62) / 12.0
            y_pos = lerp(-0.32, -1.15, t)
            z_hop = lerp(0.48, 0.0, t) + 0.38 * 4.0 * t * (1.0 - t)
            calf.location = Vector((lerp(0.08, 0.34, t), y_pos, z_hop))
            calf.rotation_euler = Euler((0, 0, math.radians(lerp(-14, -22, t))), "XYZ")
            h["calf_body"].rotation_euler = Euler((math.radians(lerp(-18, 14, t)), 0, 0), "XYZ")
            for k in ("FL", "FR"):
                h["calf_legs"][k].rotation_euler = Euler((math.radians(-38 * math.sin(t * math.pi)), 0, 0), "XYZ")
            for k in ("BL", "BR"):
                h["calf_legs"][k].rotation_euler = Euler((math.radians(34 * math.sin(t * math.pi)), 0, 0), "XYZ")
        else:
            # Happy little trot & bounce in the tall wildflowers looking innocently up at Brian!
            t = smoothstep((f - 74) / 22.0)
            hop = 0.08 * abs(math.sin((f - 74) * 0.45)) * (1.0 - 0.6 * t)
            calf.location = Vector((lerp(0.34, 0.46, t), lerp(-1.15, -1.62, t), hop))
            calf.rotation_euler = Euler((0, 0, math.radians(lerp(-22, -26, t))), "XYZ")
            calf_head.rotation_euler = Euler((math.radians(-16), math.radians(8 * math.sin(f * 0.25)), math.radians(18)), "XYZ")
            sw = math.sin((f - 74) * 0.55) * 18.0 * (1.0 - 0.7 * t)
            h["calf_legs"]["FL"].rotation_euler = Euler((math.radians(sw), 0, 0), "XYZ")
            h["calf_legs"]["BR"].rotation_euler = Euler((math.radians(sw), 0, 0), "XYZ")
            h["calf_legs"]["FR"].rotation_euler = Euler((math.radians(-sw), 0, 0), "XYZ")
            h["calf_legs"]["BL"].rotation_euler = Euler((math.radians(-sw), 0, 0), "XYZ")

        # Low-angle camera tracking calf out of dark trailer while keeping glowing eyes visible above!
        tc = smoothstep((f - 47) / 49.0)
        set_cam(h["cam"], lerp_vec((0.18, -3.55, 0.96), (0.28, -3.95, 0.82), tc),
                lerp_vec((0.06, 0.15, 1.05), (0.28, -0.95, 0.86), tc), lens=44.0, dof_fstop=3.4, f=f)

    # =========================================================================
    # BEAT 3 (f 97..132): BRIAN ON TRAILER ROOF — SURPRISED -> CRACKING UP!
    # =========================================================================
    elif f <= 132:
        door.rotation_euler = Euler((0, 0, math.radians(-118)), "XYZ")
        calf.location = Vector((0.46, -1.62, 0.0))
        calf.rotation_euler = Euler((0, 0, math.radians(-26)), "XYZ")

        brian["world"].location = Vector((0.05, 0.10, 2.38))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(10)), "XYZ")

        if f <= 108:
            set_face_cached(h, "surprised")
            cc.pose_joint(brian, "lean", (22, 0, 0))
            cc.pose_joint(brian, "head", (-20, 0, -6))
            cc.pose_joint(brian, "shoulder_L", (34, -20, 0))
            cc.pose_joint(brian, "shoulder_R", (34, 20, 0))
            cc.pose_joint(brian, "fore_L", (30, 0, 0))
            cc.pose_joint(brian, "fore_R", (30, 0, 0))
        else:
            # Laughing hard ("Hahaha!") leaning back & bouncing shoulders!
            set_face_cached(h, "laughChevron")
            bnc = math.sin((f - 108) * 0.85)
            cc.pose_joint(brian, "lean", (-6 + 5 * bnc, 0, 0))
            cc.pose_joint(brian, "head", (-8 + 8 * bnc, 4 * bnc, -6))
            cc.pose_joint(brian, "shoulder_L", (55 + 12 * bnc, -18, 12))  # Pointing down laughing!
            cc.pose_joint(brian, "fore_L", (14, 0, 0))
            cc.pose_joint(brian, "shoulder_R", (30, 22, 0))
            cc.pose_joint(brian, "fore_R", (62 + 10 * bnc, 0, 0))

        # Tight upward hero shot of Brian on roof against vivid sunny blue sky!
        tc = smoothstep((f - 97) / 35.0)
        set_cam(h["cam"], lerp_vec((-0.28, -2.25, 3.05), (-0.18, -1.95, 3.32), tc),
                (0.05, 0.10, 3.55), lens=50.0, dof_fstop=3.2, f=f)

    # =========================================================================
    # BEAT 4 (f 133..204): JUMP DOWN + MOCKING BABY CALF + GLOWING EYES CREEP CLOSER!
    # =========================================================================
    elif f <= 204:
        door.rotation_euler = Euler((0, 0, math.radians(-118)), "XYZ")
        set_tree_hide(eyes, False)

        # Glowing eyes creep CLOSER & GROW LARGER deep inside dark trailer!!
        te = smoothstep((f - 148) / 54.0)
        eyes.location = Vector((0.06, lerp(0.95, -0.05, te), lerp(1.68, 1.88, te)))
        esc = lerp(0.95, 1.48, te)
        eyes.scale = (esc, esc, esc)

        # Baby calf stands cute, then steps aside right before mama explodes out (f 186..204)!
        if f < 186:
            calf.location = Vector((0.46, -1.62, 0.0))
            calf.rotation_euler = Euler((0, 0, math.radians(-26)), "XYZ")
            calf_head.rotation_euler = Euler((math.radians(6), math.radians(6 * math.sin(f * 0.2)), math.radians(14)), "XYZ")
        else:
            tc_move = smoothstep((f - 186) / 18.0)
            calf.location = Vector((lerp(0.46, 1.05, tc_move), lerp(-1.62, -1.52, tc_move), 0.04 * abs(math.sin((f - 186) * 0.6))))
            calf.rotation_euler = Euler((0, 0, math.radians(lerp(-26, -42, tc_move))), "XYZ")
            calf_head.rotation_euler = Euler((math.radians(2), 0, math.radians(22)), "XYZ")

        if f <= 149:
            # Crisp drop-jump off trailer roof into grass (with motion blur!)
            t = (f - 133) / 16.0
            z_drop = lerp(2.38, 0.0, ease_in(t)) + 0.45 * 4.0 * t * (1.0 - t)
            brian["world"].location = Vector((lerp(0.05, -0.58, smoothstep(t)), lerp(0.10, -1.56, smoothstep(t)), max(0.0, z_drop)))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(lerp(10, 26, smoothstep(t)))), "XYZ")
            set_face_cached(h, "bigHappy")
            cc.pose_joint(brian, "shoulder_L", (40, -34, 0))
            cc.pose_joint(brian, "shoulder_R", (40, 34, 0))
            cc.pose_joint(brian, "hip_L", (-24, 0, 0))
            cc.pose_joint(brian, "knee_L", (42, 0, 0))
        elif f <= 185:
            # Pointing & laughing cockily right at the tiny baby calf!
            t = (f - 149) / 36.0
            bnc = math.sin((f - 149) * 0.72)
            brian["world"].location = Vector((-0.58, -1.56, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(26)), "XYZ")
            set_face_cached(h, "laughChevron" if f < 172 else "smug")
            cc.pose_joint(brian, "lean", (14 + 4 * bnc, 0, 0))
            cc.pose_joint(brian, "head", (-6 + 5 * bnc, 0, -16))
            cc.pose_joint(brian, "shoulder_L", (60 + 8 * bnc, -14, 16))  # Pointing right at calf!
            cc.pose_joint(brian, "fore_L", (14, 0, 0))
            cc.pose_joint(brian, "shoulder_R", (24, 18, 0))
            cc.pose_joint(brian, "fore_R", (52, 0, 0))
        else:
            # RUMBLE!! Brian freezes ("Uh-oh..."), glances nervously over shoulder!
            trm = smoothstep((f - 185) / 19.0)
            brian["world"].location = Vector((-0.58, -1.56, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(lerp(26, 48, trm))), "XYZ")
            set_face_cached(h, "worried" if f < 196 else "surprised")
            cc.pose_joint(brian, "lean", (lerp(14, -4, trm), 0, 0))
            cc.pose_joint(brian, "head", (4, 0, lerp(-16, 44, trm)))  # Looking nervously back at dark trailer!
            cc.pose_joint(brian, "shoulder_L", (lerp(60, 16, trm), -14, 0))
            cc.pose_joint(brian, "shoulder_R", (lerp(24, 16, trm), 18, 0))
            # Trailer shudders ominously right before exploding!
            tr.location = Vector((0.05 * math.sin(f * 4.2), 1.50, 0.02 * abs(math.cos(f * 3.8))))

        shake = 0.025 * smoothstep((f - 186) / 18.0) if f >= 186 else 0.0
        set_cam(h["cam"], (-0.06, -4.45, 0.94), (0.04, -0.75, 0.92), lens=40.0, dof_fstop=3.5, shake_amp=shake, f=f)

    # =========================================================================
    # BEAT 5 (f 205..254): MASSIVE TRAILER EXPLOSION!! GIANT HORNED COW EMERGES!
    # =========================================================================
    elif f <= 254:
        t_exp = (f - 205) / 36.0  # 0..1.36
        t_clamped = min(1.0, t_exp)

        # SHATTER ALL 5 BREAKAWAY STEEL PANELS OUTWARD WITH HEAVY SPIN & GRAVITY!
        w_l, rloc_l, rrot_l = h["trailer_parts"]["Trailer_Wall_L"]
        w_r, rloc_r, rrot_r = h["trailer_parts"]["Trailer_Wall_R"]
        rf, rloc_rf, rrot_rf = h["trailer_parts"]["Trailer_Roof"]
        fr, rloc_fr, rrot_fr = h["trailer_parts"]["Trailer_Front"]
        drp, rloc_dr, rrot_dr = h["trailer_parts"]["Trailer_Door_Pivot"]

        dt = (f - 205) / 30.0  # seconds since blast
        g = 9.8
        # Roof blasts straight up & backward spinning wildly!
        rf.location = rloc_rf + Vector((-0.6 * dt, 2.2 * dt, 10.5 * dt - 0.5 * g * dt * dt))
        rf.rotation_euler = Euler((rrot_rf.x + dt * 5.2, rrot_rf.y + dt * 3.4, rrot_rf.z + dt * 2.1), "XYZ")
        # Left wall (+X) blasts right & up!
        w_l.location = rloc_l + Vector((8.2 * dt, -1.2 * dt, 5.4 * dt - 0.5 * g * dt * dt))
        w_l.rotation_euler = Euler((rrot_l.x + dt * 2.5, rrot_l.y - dt * 5.8, rrot_l.z + dt * 3.1), "XYZ")
        # Right wall (-X) blasts left & up!
        w_r.location = rloc_r + Vector((-8.5 * dt, -1.0 * dt, 5.8 * dt - 0.5 * g * dt * dt))
        w_r.rotation_euler = Euler((rrot_r.x - dt * 2.2, rrot_r.y + dt * 5.4, rrot_r.z - dt * 3.5), "XYZ")
        # Front wall blasts far back!
        fr.location = rloc_fr + Vector((1.2 * dt, 9.5 * dt, 4.8 * dt - 0.5 * g * dt * dt))
        fr.rotation_euler = Euler((rrot_fr.x - dt * 4.5, rrot_fr.y + dt * 1.8, rrot_fr.z), "XYZ")
        # Rear door blasts outward right!
        drp.location = rloc_dr + Vector((6.5 * dt, -4.5 * dt, 4.2 * dt - 0.5 * g * dt * dt))
        drp.rotation_euler = Euler((rrot_dr.x + dt * 3.2, rrot_dr.y - dt * 4.8, math.radians(-118) - dt * 5.0), "XYZ")

        # Hide panels once far out of frame (dt > 0.85s) so horizon stays crystal clean
        if dt > 0.85:
            for nm in ("Trailer_Wall_L", "Trailer_Wall_R", "Trailer_Roof", "Trailer_Front", "Trailer_Door_Pivot"):
                set_tree_hide(h["trailer_parts"][nm][0], True)

        # EXPLODING HAY/STEEL SHARDS & BILLOWING DUST CLOUD (clears cleanly before f=236 so nothing blocks Brian!)
        if h["debris_root"] and dt < 1.00:
            set_tree_hide(h["debris_root"], False)
            h["debris_root"].scale = (1.0, 1.0, 1.0)
            for sh, sloc, (vx, vy, vz), (sx, sy, sz) in h["debris_shards"]:
                # Push shards strongly sideways so none hang in front of Brian's face!
                vx_out = vx + (3.2 if vx >= 0 else -3.2)
                sh.location = sloc + Vector((vx_out * dt, vy * dt, max(-0.8, vz * dt - 0.5 * g * dt * dt)))
                sh.rotation_euler = Euler((math.radians(sx * dt), math.radians(sy * dt), math.radians(sz * dt)), "XYZ")
            for puff, (tx, ty, tz), max_sc in h["debris_dusts"]:
                dp = ease_out(min(1.0, dt / 0.85))
                fade = max(0.01, 1.0 - max(0.0, (dt - 0.50) / 0.50))
                puff.location = Vector((tx * dp, ty * dp, 0.8 + tz * dp))
                psc = max_sc * (0.3 + 1.15 * dp) * fade
                puff.scale = (psc, psc, psc * 0.85)

        # GIANT HORNED MAMA COW BURSTS OUT & STEPS FORWARD LOOMING OVER BRIAN!
        t_cow = smoothstep((f - 205) / 38.0)
        # Starts standing on trailer floor (Z=0.46) exploding out, then steps down powerfully toward Brian!
        cow_y = lerp(1.65, 0.25, t_cow)
        cow_z = lerp(0.46, 0.0, smoothstep((f - 224) / 22.0))
        giant.location = Vector((0.05, cow_y, cow_z))
        giant.rotation_euler = Euler((0, 0, math.radians(lerp(-8, -4, t_cow))), "XYZ")
        # Fierce lowered head glare (+rot_x = head DOWN toward Brian!)
        giant_head.rotation_euler = Euler((math.radians(lerp(8, 22, t_cow)), 0, math.radians(4)), "XYZ")
        giant_jaw.rotation_euler = Euler((math.radians(14 * math.sin(t_cow * math.pi)), 0, 0), "XYZ")
        # Heavy stomping stride
        stomp = math.sin((f - 205) * 0.35) * 18.0 * (1.0 - 0.5 * t_cow)
        h["giant_legs"]["FL"].rotation_euler = Euler((math.radians(stomp), 0, 0), "XYZ")
        h["giant_legs"]["BR"].rotation_euler = Euler((math.radians(stomp), 0, 0), "XYZ")
        h["giant_legs"]["FR"].rotation_euler = Euler((math.radians(-stomp), 0, 0), "XYZ")
        h["giant_legs"]["BL"].rotation_euler = Euler((math.radians(-stomp), 0, 0), "XYZ")

        # Brian spins around in absolute terror & stumbles backward!
        tb = smoothstep((f - 207) / 32.0)
        brian["world"].location = Vector((lerp(-0.58, -0.22, tb), lerp(-1.56, -2.05, tb), 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(lerp(48, 174, tb))), "XYZ")
        set_face_cached(h, "scream" if f < 236 else "terror")
        cc.pose_joint(brian, "lean", (lerp(-14, -18, tb), 0, 0))
        cc.pose_joint(brian, "head", (22, 0, 0))  # Looking WAY UP at giant cow!
        cc.pose_joint(brian, "shoulder_L", (54, -42, 0))
        cc.pose_joint(brian, "shoulder_R", (54, 42, 0))
        cc.pose_joint(brian, "fore_L", (55, 0, 0))
        cc.pose_joint(brian, "fore_R", (55, 0, 0))

        # Baby calf watches safely from right side
        calf.location = Vector((1.15, -1.55, 0.0))
        calf.rotation_euler = Euler((0, 0, math.radians(-42)), "XYZ")

        # Massive impact shake on explosion frames 205..222!
        shake = 0.14 * max(0.0, 1.0 - (f - 205) / 18.0)
        set_cam(h["cam"], lerp_vec((-0.35, -5.65, 1.05), (-0.15, -5.10, 1.15), t_clamped),
                (0.02, 0.35, 1.55), lens=30.0, dof_fstop=4.5, shake_amp=shake, f=f)

    # =========================================================================
    # BEAT 6 (f 255..306): SIDE CLOSE-UP — SNORT + ZERO-CLIPPING WET TONGUE LICK
    # + WATER/SALIVA SPLASH + ES CAP FLIES ONTO CALF + HAIR SLICKED WET BACK!!
    # =========================================================================
    elif f <= 306:
        # Shattered trailer walls are already gone offscreen!
        for nm in ("Trailer_Wall_L", "Trailer_Wall_R", "Trailer_Roof", "Trailer_Front", "Trailer_Door_Pivot"):
            set_tree_hide(h["trailer_parts"][nm][0], True)

        # EXACT MATHEMATICAL CLEARANCE FOR ZERO TONGUE PENETRATION:
        # GiantCow at (0.0, 0.25, 0.0) -> tongue tip sweeps cleanly along y = -1.78..-1.88!
        # Brian at (-0.04, -1.96, 0.0) facing Giant Cow (rot_z = 176°) -> front face sits at y = -1.78!
        # Tongue tip brushes RIGHT UP THE FRONT SURFACE of Brian's face with ZERO gap and ZERO penetration!
        giant.location = Vector((0.0, 0.25, 0.0))
        giant.rotation_euler = Euler((0, 0, 0), "XYZ")

        calf.location = Vector((0.88, -1.92, 0.0))
        calf.rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")
        calf_head.rotation_euler = Euler((math.radians(-12), 0, math.radians(16)), "XYZ")

        brian_x, brian_y = -0.04, -1.96
        brian["world"].location = Vector((brian_x, brian_y, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(176)), "XYZ")

        if f <= 270:
            # Tense standoff + dramatic nostril snort!
            t = smoothstep((f - 255) / 15.0)
            snort_nod = 4.0 * math.sin(max(0.0, (f - 262) / 8.0) * math.pi)
            giant_head.rotation_euler = Euler((math.radians(26 + snort_nod), 0, 0), "XYZ")
            giant_jaw.rotation_euler = Euler((math.radians(4), 0, 0), "XYZ")
            giant_tongue.scale = (0.01, 0.01, 0.01)

            set_face_cached(h, "terror")
            cc.pose_joint(brian, "lean", (-10, 0, 0))
            cc.pose_joint(brian, "head", (18, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (24, -22, 0))
            cc.pose_joint(brian, "shoulder_R", (24, 22, 0))
            cc.pose_joint(brian, "fore_L", (48, 0, 0))
            cc.pose_joint(brian, "fore_R", (48, 0, 0))

            # White steam snort puffs shooting from cow's nostrils onto Brian (f 263..270)!
            if 263 <= f <= 270:
                ts = (f - 263) / 7.0
                for sn, side in h["snorts"]:
                    sn.hide_render = False
                    sn.location = Vector((side * 0.14 + side * 0.06 * ts, lerp(-1.75, -2.28, ts), lerp(1.58, 1.44, ts)))
                    sc_s = lerp(0.28, 1.35, ease_out(ts))
                    sn.scale = (sc_s, sc_s * 1.4, sc_s)

        elif f <= 294:
            # THE EPIC UPWARD WET FACE LICK! (f 271..294)
            # Phase A (271..275): Jaw opens & tongue extends cleanly right to Brian's chin (ZERO penetration!)
            # Phase B (275..289): Cow lifts head from +32° -> +12° sweeping tongue UPWARD across Brian's entire face!
            # Phase C (289..294): Tongue retracts cleanly back into mouth!
            if f <= 275:
                t_ext = smoothstep((f - 271) / 4.0)
                head_pitch = lerp(26.0, 30.0, t_ext)
                jaw_open = lerp(4.0, 24.0, t_ext)
                t_len = lerp(0.05, 0.92, t_ext)
                lick_prog = 0.0
            elif f <= 289:
                lick_prog = smoothstep((f - 275) / 14.0)
                head_pitch = lerp(30.0, 10.0, lick_prog)  # Smooth UPWARD sweep along Brian's face!
                jaw_open = 24.0
                t_len = lerp(0.92, 0.96, math.sin(lick_prog * math.pi))
            else:
                t_ret = smoothstep((f - 289) / 5.0)
                head_pitch = lerp(10.0, 18.0, t_ret)
                jaw_open = lerp(24.0, 6.0, t_ret)
                t_len = lerp(0.92, 0.02, t_ret)
                lick_prog = 1.0

            giant_head.rotation_euler = Euler((math.radians(head_pitch), 0, 0), "XYZ")
            giant_jaw.rotation_euler = Euler((math.radians(jaw_open), 0, 0), "XYZ")
            giant_tongue.scale = (0.92, t_len, 0.92)

            # Brian recoils slightly backward from the giant wet slobber (staying right against tongue tip!)
            recoil = math.sin(min(1.0, max(0.0, (f - 274) / 15.0)) * math.pi)
            brian["world"].location = Vector((brian_x, brian_y - 0.08 * recoil, 0.0))
            set_face_cached(h, "disgust" if f >= 275 else "terror")
            cc.pose_joint(brian, "lean", (-10 - 16 * recoil, 0, 0))
            cc.pose_joint(brian, "head", (18 + 14 * recoil, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (24 + 28 * recoil, -22 - 18 * recoil, 0))
            cc.pose_joint(brian, "shoulder_R", (24 + 28 * recoil, 22 + 18 * recoil, 0))
            cc.pose_joint(brian, "fore_L", (48, 0, 0))
            cc.pose_joint(brian, "fore_R", (48, 0, 0))

            # Glossy wet face + slick-back wet hair ramps on smoothly as tongue swipes forehead (f 278..290)!
            wet_t = smoothstep((f - 277) / 11.0)
            set_wetness(h["head_skin_mat"], h["hair_mats"], wet_t)

            # WATER / SALIVA SPLASH DROPLETS BURSTING OFF BRIAN'S FACE!! (f 275..302)
            for sp, (vx, vy, vz), delay in h["splashes"]:
                age_f = (f - 275) - delay
                if 0.0 <= age_f <= 24.0:
                    dt_s = age_f / 30.0
                    sp.hide_render = False
                    sx = brian_x + vx * dt_s
                    sy = brian_y + 0.18 + vy * dt_s
                    sz = 1.28 + 0.22 * (delay / 9.0) + vz * dt_s - 4.9 * dt_s * dt_s
                    sp.location = Vector((sx, sy, max(0.05, sz)))
                    # Align teardrop along flight velocity!
                    vcur = Vector((vx, vy, vz - 9.8 * dt_s))
                    if vcur.length > 0.01:
                        sp.rotation_euler = vcur.to_track_quat("Z", "Y").to_euler()
        else:
            # Brief stunned pause right after lick (f 295..306) — giant cow closes mouth smugly, Brian dripping wet!
            giant_head.rotation_euler = Euler((math.radians(20), 0, math.radians(4)), "XYZ")
            giant_jaw.rotation_euler = Euler((math.radians(4), 0, 0), "XYZ")
            giant_tongue.scale = (0.01, 0.01, 0.01)
            set_face_cached(h, "disgust")
            cc.pose_joint(brian, "lean", (-6, 0, 0))
            cc.pose_joint(brian, "head", (6, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (14, -14, 0))
            cc.pose_joint(brian, "shoulder_R", (14, 14, 0))
            set_wetness(h["head_skin_mat"], h["hair_mats"], 1.0)

        # ---- SLICKED-BACK WET HAIR EFFECT (f >= 281: front bangs plastered straight backward +Y!) ----
        if f >= 281:
            slick_t = smoothstep((f - 281) / 8.0)
            if hair_pivot:
                # +Y in Av_Head local is BACK of head -> tilt & push hair cleanly backward off forehead!
                hair_pivot.location = Vector((0.0, lerp(0.0, 0.22, slick_t), lerp(0.0, 0.02, slick_t)))
                hair_pivot.rotation_euler = Euler((math.radians(lerp(0.0, 22.0, slick_t)), 0, 0), "XYZ")
                hair_pivot.scale = (lerp(1.0, 0.92, slick_t), lerp(1.0, 0.85, slick_t), lerp(1.0, 0.90, slick_t))
            for bo, rest_ml, cy, cz in h["front_bangs"]:
                ml = rest_ml.copy()
                ml.translation.y += 0.36 * slick_t
                ml.translation.z += 0.12 * slick_t
                bo.matrix_local = ml
                bo.scale = (bo.scale.x * lerp(1.0, 0.78, slick_t),
                            bo.scale.y * lerp(1.0, 0.32, slick_t),
                            bo.scale.z * lerp(1.0, 0.65, slick_t))

        # ---- PURPLE "ES" CAP FLIES OFF BRIAN'S HEAD AND LANDS ON BABY CALF! (f >= 283) ----
        if cap_pivot and f >= 283:
            bpy.context.view_layer.update()
            cm = h["cap_meta"]
            cap_scale = 0.26
            if f < 303:
                tf = (f - 283) / 20.0
                cap_pivot.parent = None
                cap_pivot.matrix_parent_inverse.identity()
                p_start = Vector((brian_x, brian_y, 1.56))
                p_end = calf_head.matrix_world @ Vector((0.0, -0.02, 0.145))
                # Compensate for cap's local offset (cm["avg_z"]) so the visible cap itself follows p_start -> p_end!
                pos = p_start.lerp(p_end, tf)
                pos.z += 0.92 * 4.0 * tf * (1.0 - tf) - cm["avg_z"] * lerp(0.30, cap_scale, tf)
                cap_pivot.location = pos
                cap_pivot.scale = (lerp(0.30, cap_scale, tf), lerp(0.30, cap_scale, tf), lerp(0.30, cap_scale, tf))
                cap_pivot.rotation_euler = Euler((math.radians(360 * tf), math.radians(-180 * tf), math.radians(180 * tf)), "XYZ")
            else:
                cap_pivot.parent = calf_head
                cap_pivot.matrix_parent_inverse.identity()
                cap_pivot.scale = (cap_scale, cap_scale, cap_scale)
                bnc_cap = 0.025 * math.sin(min(1.0, (f - 303) / 4.0) * math.pi)
                cap_pivot.rotation_euler = Euler((math.radians(8), math.radians(-6), math.radians(180)), "XYZ")
                cap_pivot.location = Vector((cm["avg_x"] * cap_scale, -0.02 + cm["avg_y"] * cap_scale, 0.138 - cm["min_z"] * cap_scale + bnc_cap))

        # ---- GLISTENING FACE DROOL DROPS SLIDING DOWN BRIAN'S FACE (f >= 282) ----
        if f >= 282:
            d_age = f - 282
            for dr, dx, dy, dz, rx, rz, spd in h["drools"]:
                dr.hide_render = False
                dr.location = Vector((dx, dy, dz - spd * d_age))
                dr.scale = (rx, 0.045, rz * (1.0 + 0.008 * d_age))

        # Dramatic tight side-profile camera framing BOTH Giant Cow snout/tongue (left) AND Brian's face + splashes (right)!
        set_cam(h["cam"], (-3.35, -1.65, 1.46), (0.0, -1.68, 1.38), lens=34.0, dof_fstop=3.8, f=f)

    # =========================================================================
    # BEAT 7 (f 307..366, 2.0s HELD PUNCHLINE!): DEADPAN WET SLICK-BACK BRIAN +
    # TOWERING MOOING COW BEHIND + BABY CALF WEARING PURPLE "ES" CAP!!
    # =========================================================================
    else:
        for nm in ("Trailer_Wall_L", "Trailer_Wall_R", "Trailer_Roof", "Trailer_Front", "Trailer_Door_Pivot"):
            set_tree_hide(h["trailer_parts"][nm][0], True)

        t_turn = smoothstep((f - 307) / 16.0)

        # Giant horned cow towering right behind Brian, opening jaw for booming "MOOOOO!" (f 330..358)!
        giant.location = Vector((0.08, 0.12, 0.0))
        giant.rotation_euler = Euler((0, 0, math.radians(3)), "XYZ")
        moo_env = math.sin(smoothstep((f - 328) / 30.0) * math.pi) if 328 <= f <= 358 else 0.0
        giant_head.rotation_euler = Euler((math.radians(20 - 5 * moo_env), 0, math.radians(4)), "XYZ")
        giant_jaw.rotation_euler = Euler((math.radians(4 + 18 * moo_env), 0, 0), "XYZ")
        giant_tongue.scale = (0.01, 0.01, 0.01)

        # Brian slowly turns defeatedly to face camera (rot_z: 176 -> 0), drenched & slick-haired!
        brian["world"].location = Vector((-0.30, -1.92, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(lerp(176.0, 0.0, t_turn))), "XYZ")
        set_face_cached(h, "doneStare")
        cc.pose_joint(brian, "lean", (0, 0, 0))
        cc.pose_joint(brian, "head", (-3, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (4, -10, 0))
        cc.pose_joint(brian, "shoulder_R", (4, 10, 0))
        cc.pose_joint(brian, "fore_L", (8, 0, 0))
        cc.pose_joint(brian, "fore_R", (8, 0, 0))

        # Keep Brian soaking wet + hair hilariously slicked straight backward (+Y)!
        set_wetness(h["head_skin_mat"], h["hair_mats"], 1.0)
        if hair_pivot:
            hair_pivot.location = Vector((0.0, 0.22, 0.02))
            hair_pivot.rotation_euler = Euler((math.radians(22.0), 0, 0), "XYZ")
            hair_pivot.scale = (0.92, 0.85, 0.90)
        for bo, rest_ml, cy, cz in h["front_bangs"]:
            ml = rest_ml.copy()
            ml.translation.y += 0.36
            ml.translation.z += 0.12
            bo.matrix_local = ml
            bo.scale = (bo.scale.x * 0.78, bo.scale.y * 0.32, bo.scale.z * 0.65)

        # Slow glistening drool beads sliding down Brian's deadpan face & chin!
        d_age = f - 282
        for dr, dx, dy, dz, rx, rz, spd in h["drools"]:
            dr.hide_render = False
            dr.location = Vector((dx, dy, dz - spd * d_age))
            dr.scale = (rx, 0.045, rz * min(1.65, 1.0 + 0.008 * d_age))

        # Baby calf proudly wearing Brian's purple "ES" cap right next to Brian's feet!
        calf.location = Vector((0.50, -1.66, 0.0))
        calf.rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")
        cheeky_nod = 6.0 * math.sin(max(0.0, (f - 332) / 14.0) * math.pi) if 332 <= f <= 346 else 0.0
        calf_head.rotation_euler = Euler((math.radians(4 + cheeky_nod), math.radians(4), math.radians(10)), "XYZ")

        if cap_pivot:
            cm = h["cap_meta"]
            cap_scale = 0.26
            cap_pivot.parent = calf_head
            cap_pivot.matrix_parent_inverse.identity()
            cap_pivot.scale = (cap_scale, cap_scale, cap_scale)
            cap_pivot.rotation_euler = Euler((math.radians(8), math.radians(-6), math.radians(180)), "XYZ")
            cap_pivot.location = Vector((cm["avg_x"] * cap_scale, -0.02 + cm["avg_y"] * cap_scale, 0.138 - cm["min_z"] * cap_scale))

        # Held hero punchline portrait with subtle push-in & rumble during booming MOOOO!
        tp = smoothstep((f - 307) / 59.0)
        shake = 0.014 * moo_env
        set_cam(h["cam"], lerp_vec((0.04, -4.55, 1.28), (0.04, -4.32, 1.26), tp),
                (0.06, -0.75, 1.35), lens=42.0, dof_fstop=3.5, shake_amp=shake, f=f)

    bpy.context.view_layer.update()


def main():
    # Parse args passed after '--'
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    args = ap.parse_args(argv)

    h = setup_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES

    if args.mode == "board":
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=0.04, look="AgX - Punchy", motion_blur=False)
        scene.cycles.denoiser = "OPTIX"
        scene.cycles.adaptive_threshold = 0.045
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transparent_max_bounces = 48

        out_dir = PROJECT_DIR / "board"
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, f in enumerate(BOARD_FRAMES, 1):
            scene.frame_set(f)
            apply_frame(h, f)
            out_p = out_dir / f"b_{idx:02d}_f{f:03d}.png"
            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            print(f"[board {idx:02d}/12] frame {f} -> {out_p.name}", flush=True)
    else:
        # FULL 1080x1920 PRODUCTION RENDER WITH MOTION BLUR!
        # Bake deterministic per-frame animation with real 3D shutter motion blur by stepping f-1 -> f -> f+1?
        # Even cleaner & 100% accurate motion blur: keyframe transforms at f-1, f, f+1 for moving frames,
        # OR bake all 366 frames cleanly onto Blender keyframes ONCE (takes ~2s!), then render seamlessly with native Cycles Motion Blur!
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=24, exposure=0.04, look="AgX - Punchy", motion_blur=True, shutter=0.55)
        scene.cycles.denoiser = "OPTIX"
        scene.cycles.adaptive_threshold = 0.04
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transmission_bounces = 6
        scene.cycles.transparent_max_bounces = 48

        # Render frame by frame (disable motion blur strictly on camera cut frames so cuts never ghost!)
        cut_frames = {1, 47, 97, 133, 205, 255, 307}
        out_dir = PROJECT_DIR / "frames"
        out_dir.mkdir(parents=True, exist_ok=True)

        # For smooth native Cycles Motion Blur on fast-moving beats (roof jump, drop jump, explosion, tongue lick):
        # We enable motion_blur ONLY when we keyframe [f-1, f, f+1] around fast action frames!
        fast_ranges = [(19, 36), (133, 150), (206, 232), (272, 304)]
        def is_fast(fr):
            return any(a <= fr <= b for a, b in fast_ranges) and fr not in cut_frames

        # Collect objects whose transforms move rapidly for 3-frame motion-blur bracketing
        mb_objs = [
            h["brian"]["world"], h["cap_pivot"], h["door_pivot"], h["calf_root"],
            h["giant_root"], h["giant_head"], h["giant_jaw"], h["giant_tongue"],
        ] + [o for o, _, _ in h["trailer_parts"].values()] + [sp for sp, _, _ in h["splashes"]] + [sh for sh, _, _, _ in h["debris_shards"]]
        mb_objs = [o for o in mb_objs if o is not None]

        for f in range(args.start, args.end + 1):
            out_p = out_dir / f"frame_{f:04d}.png"
            if is_fast(f):
                # Clear previous temporary action keys and bracket f-1, f, f+1 so Cycles computes 100% real 3D shutter blur!
                for o in mb_objs:
                    if o.animation_data:
                        o.animation_data_clear()
                for kf in (max(1, f - 1), f, min(TOTAL_FRAMES, f + 1)):
                    scene.frame_set(kf)
                    apply_frame(h, kf)
                    for o in mb_objs:
                        o.keyframe_insert("location", frame=kf)
                        o.keyframe_insert("rotation_euler", frame=kf)
                        o.keyframe_insert("scale", frame=kf)
                scene.frame_set(f)
                apply_frame(h, f)
                scene.render.use_motion_blur = True
            else:
                for o in mb_objs:
                    if o.animation_data:
                        o.animation_data_clear()
                scene.render.use_motion_blur = False
                scene.frame_set(f)
                apply_frame(h, f)

            scene.render.filepath = str(out_p)
            bpy.ops.render.render(write_still=True)
            if f % 10 == 0 or f == args.end:
                print(f"[render] frame {f:04d}/{TOTAL_FRAMES}", flush=True)


if __name__ == "__main__":
    main()
