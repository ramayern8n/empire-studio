"""Empire Cinema 2.0 — Canonical Cast Loader & Non-Destructive Cycles Material Upgrader.
Imports our EXACT original Empire Studios characters (.glb exported from empire-studio/data/cast.json)
— 100% identical geometry, hair, cap, varsity jacket, square blocky hands, and canonical face style —
and upgrades their materials for Blender 5.2 Cycles/EEVEE cinema rendering.
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed

GLB_DIR = ed.CAST_DIR / "glb"
EXTRAS_DIR = ed.CAST_DIR / "extras"
VIRAL_DIR = ed.CAST_DIR / "viral"
FACES_CANONICAL_DIR = ed.CAST_DIR / "faces_canonical"


def _set_material_face_image(mat, img_path: Path, emit_path: Path = None, emit_strength: float = 0.0):
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.name != "FaceEmitTex"), None)
    if not tex:
        tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(img_path), check_existing=True)
    tex.image = img
    tex.extension = "CLIP"
    # Three.js CanvasTexture (flipY=true) maps V inverted relative to raw PNG in Blender -> flip V cleanly!
    tc = next((n for n in nt.nodes if n.type == "TEX_COORD"), None) or nt.nodes.new("ShaderNodeTexCoord")
    mp = next((n for n in nt.nodes if n.type == "MAPPING"), None) or nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.0, 1.0, 0.0)
    mp.inputs["Scale"].default_value = (1.0, -1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    # Cleanly link Color and Alpha
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    # Optional glowing eye emission mask (e.g. Kyle's glowing crimson eyes — ZERO 3D sphere clipping!)
    emit_tex = nt.nodes.get("FaceEmitTex")
    if emit_path and emit_path.exists() and emit_strength > 0.0:
        if not emit_tex:
            emit_tex = nt.nodes.new("ShaderNodeTexImage")
            emit_tex.name = "FaceEmitTex"
        emit_tex.image = bpy.data.images.load(str(emit_path), check_existing=True)
        emit_tex.extension = "CLIP"
        nt.links.new(mp.outputs["Vector"], emit_tex.inputs["Vector"])
        nt.links.new(emit_tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    else:
        for lnk in list(bsdf.inputs["Emission Color"].links):
            nt.links.remove(lnk)
        bsdf.inputs["Emission Strength"].default_value = 0.0


def _upgrade_material_for_cinema(mat, is_face_shell=False):
    """Non-destructive Cycles cinema shader polish preserving 100% of original colors & textures."""
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf or is_face_shell:
        return

    # Check if this material has an image texture, vertex-color hair, or solid color
    bc_in = bsdf.inputs["Base Color"]
    has_tex = bc_in.is_linked
    src_node_type = bc_in.links[0].from_node.type if has_tex else None
    is_vertex_color_hair = src_node_type in ("VERTEX_COLOR", "ATTRIBUTE")
    metallic = bsdf.inputs["Metallic"].default_value
    rough = bsdf.inputs["Roughness"].default_value

    if metallic > 0.3:
        # Gold buttons, cap buckle, brass details -> crisp metallic shine
        bsdf.inputs["Metallic"].default_value = max(0.62, metallic)
        bsdf.inputs["Roughness"].default_value = min(0.28, rough)
        return

    if is_vertex_color_hair:
        # Sculpted tapered hair locks (Brian, Kyle, Maya, Josh, Bacon, etc.) -> silky cinema hair sheen!
        # Previously fell into fabric branch and got noisy cloth bump!
        bsdf.inputs["Roughness"].default_value = 0.42
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.55
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.18
            bsdf.inputs["Coat Roughness"].default_value = 0.34
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = 0.14
            if "Sheen Tint" in bsdf.inputs and bc_in.links:
                nt.links.new(bc_in.links[0].from_socket, bsdf.inputs["Sheen Tint"])
        return

    if not has_tex:
        col = bc_in.default_value
        r, g, b = col[0], col[1], col[2]
        # Detect warm skin tones (peach/tan/brown where R > G > B and R > 0.20)
        is_skin = (r > g > b) and (r > 0.18) and ((r - b) > 0.08) and (rough < 0.80)
        if is_skin:
            bsdf.inputs["Roughness"].default_value = 0.44
            if "Subsurface Weight" in bsdf.inputs:
                bsdf.inputs["Subsurface Weight"].default_value = 0.14
            if "Subsurface Scale" in bsdf.inputs:
                bsdf.inputs["Subsurface Scale"].default_value = 0.014
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.42
        else:
            # Hair or solid cloth accent
            if "Coat Weight" in bsdf.inputs and (r > g > b) and r < 0.35:
                # Warm chestnut/brown hair subtle natural sheen
                bsdf.inputs["Roughness"].default_value = 0.46
                bsdf.inputs["Coat Weight"].default_value = 0.12
                bsdf.inputs["Coat Roughness"].default_value = 0.36
    else:
        # Textured fabric (varsity jacket, cap cloth, denim jeans, striped cuffs, sneakers)
        # Keep 100% of original texture; add subtle tactile cloth bump + hue-safe sheen!
        bsdf.inputs["Roughness"].default_value = min(0.86, max(0.52, rough))
        if "Sheen Weight" in bsdf.inputs and rough > 0.70:
            bsdf.inputs["Sheen Weight"].default_value = 0.18
            # Tint sheen with texture color itself so dark purple NEVER washes out to lilac!
            if "Sheen Tint" in bsdf.inputs and bc_in.links:
                nt.links.new(bc_in.links[0].from_socket, bsdf.inputs["Sheen Tint"])
        # Add ultra-subtle fabric micro-grain bump if no normal is linked yet
        if not bsdf.inputs["Normal"].is_linked and rough > 0.65:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 260.0
            noise.inputs["Detail"].default_value = 5.0
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.045
            bump.inputs["Distance"].default_value = 0.0015
            nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def load_canonical_character(
    char_id: str = "brian",
    expression: str = "confident",
    location=(0, 0, 0),
    rot_z_deg: float = 0.0,
    scale: float = 0.30,
    col_name: str = None,
):
    """Import an exact canonical Empire Studios character (.glb) into Blender with cinema shader polish.
    Default scale=0.30 converts 5.5 studs -> 1.65 m real-world scale.
    Character faces -Y (directly toward a Blender camera at negative Y looking toward +Y)!
    """
    glb_path = GLB_DIR / f"{char_id}.glb"
    if not glb_path.exists():
        glb_path = EXTRAS_DIR / f"{char_id}.glb"
    if not glb_path.exists():
        glb_path = VIRAL_DIR / f"{char_id}.glb"
    if not glb_path.exists():
        raise FileNotFoundError(f"Canonical GLB not found in glb/, extras/, or viral/: {char_id}.glb")

    cname = col_name or f"Cast_{char_id}"
    col = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)

    before_objs = set(bpy.data.objects)
    before_mats = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    new_mats = [m for m in bpy.data.materials if m not in before_mats]

    # Move all imported objects cleanly into the character's collection
    for o in new_objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)

    # Locate exact named joint nodes (handling Blender .001 suffixes when multiple chars exist)
    def find_joint(prefix):
        for o in new_objs:
            if o.name == prefix or o.name.startswith(prefix + "."):
                return o
        return None

    root = find_joint("Av_Root")
    face_shell = find_joint("Av_FaceShell")
    face_mat = face_shell.data.materials[0] if (face_shell and face_shell.data and face_shell.data.materials) else None

    # Prevent face decal mesh and logo decals from casting ghost shadows onto face/clothes!
    if face_shell:
        face_shell.visible_shadow = False

    # Upgrade all character materials non-destructively for Cycles cinema realism
    for m in new_mats:
        _upgrade_material_for_cinema(m, is_face_shell=(m == face_mat))
        # Also disable shadow casting on any transparent embroidered decal planes
        if m != face_mat and m.use_nodes:
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and bsdf.inputs["Alpha"].is_linked:
                for o in new_objs:
                    if o.type == "MESH" and o.data and m in list(o.data.materials):
                        o.visible_shadow = False

    # Note: glTF +Z front imports to Blender +Y! Rotate Av_Root by 180 deg Z so +Z_gltf faces -Y (camera)!
    # Wrap Av_Root in a clean world placement empty so user rot_z_deg=0 ALWAYS faces the camera (-Y)!
    wrapper = bpy.data.objects.new(f"Char_{char_id}_World", None)
    col.objects.link(wrapper)
    if root:
        root.parent = wrapper
        root.location = Vector((0, 0, 0))
        root.rotation_euler = Euler((0, 0, math.radians(180.0)), "XYZ")
        root.scale = (scale, scale, scale)

    wrapper.location = Vector(location)
    wrapper.rotation_euler = Euler((0, 0, math.radians(rot_z_deg)), "XYZ")

    char = {
        "id": char_id,
        "collection": col,
        "world": wrapper,
        "root": root,
        "lean": find_joint("Av_Lean"),
        "upper": find_joint("Av_Upper"),
        "head": find_joint("Av_Head"),
        "face_shell": face_shell,
        "face_mat": face_mat,
        "shoulder_L": find_joint("Av_Shoulder_L"),
        "shoulder_R": find_joint("Av_Shoulder_R"),
        "arm_upper_L": find_joint("Av_ArmUpper_L"),
        "arm_upper_R": find_joint("Av_ArmUpper_R"),
        "fore_L": find_joint("Av_Fore_L"),
        "fore_R": find_joint("Av_Fore_R"),
        "hip_L": find_joint("Av_Hip_L"),
        "hip_R": find_joint("Av_Hip_R"),
        "knee_L": find_joint("Av_Knee_L"),
        "knee_R": find_joint("Av_Knee_R"),
        "ankle_L": find_joint("Av_Ankle_L"),
        "ankle_R": find_joint("Av_Ankle_R"),
        "objects": new_objs,
    }

    # Universal Cinema 2.5 Rig Fix: glTF exporter attached lower-leg shin meshes under Av_Hip instead of Av_Knee,
    # which detached sneakers from pants whenever knees bent (running/sitting/biking)!
    # Re-parent every mesh under Av_Hip whose vertical midpoint lies below Av_Knee cleanly onto Av_Knee!
    bpy.context.view_layer.update()
    for side in ("L", "R"):
        hip = char.get(f"hip_{side}")
        knee = char.get(f"knee_{side}")
        if not hip or not knee:
            continue
        knee_z = (knee.matrix_world @ Vector((0.0, 0.0, 0.0))).z
        knee_desc = set(knee.children_recursive)
        knee_desc.add(knee)
        for ob in list(hip.children_recursive):
            if ob.type != "MESH" or ob in knee_desc:
                continue
            zs = [(ob.matrix_world @ Vector(c)).z for c in ob.bound_box]
            z_mid = 0.5 * (min(zs) + max(zs))
            if z_mid < knee_z + 0.01:
                wmat = ob.matrix_world.copy()
                ob.parent = knee
                ob.matrix_parent_inverse = knee.matrix_world.inverted()
                ob.matrix_world = wmat

    # Universal Cinema 2.5 Solid Joint-Bridge Fix (LOCAL-SPACE ALIGNED — ZERO PROTRUDING BRICKS!):
    # Creates smooth rounded internal joint plugs strictly aligned to each joint's LOCAL coordinate frame,
    # tucked safely INSIDE the limb cross-section (0.76x local width) so they are 100% invisible when straight
    # at ANY character rot_z_deg and cleanly seal hollow gaps when knees/elbows bend 90 deg!
    def _local_bounds(parent_j, ob):
        inv_p = parent_j.matrix_world.inverted()
        to_p = inv_p @ ob.matrix_world
        pts = [to_p @ Vector(c) for c in ob.bound_box]
        return (
            min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts),
        )

    def _add_local_plug(parent_j, bname, loc_center, loc_size, mat_ref):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.5, location=(0, 0, 0))
        plug = bpy.context.active_object
        plug.name = bname
        plug.scale = loc_size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in plug.data.polygons:
            p.use_smooth = True
        if mat_ref is not None:
            plug.data.materials.append(mat_ref)
        for c_u in list(plug.users_collection):
            c_u.objects.unlink(plug)
        col.objects.link(plug)
        plug.parent = parent_j
        plug.location = Vector(loc_center)
        plug.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        new_objs.append(plug)
        return plug

    bpy.context.view_layer.update()
    for side in ("L", "R"):
        knee = char.get(f"knee_{side}")
        ankle = char.get(f"ankle_{side}")
        fore = char.get(f"fore_{side}")
        arm_up = char.get(f"arm_upper_{side}")

        if knee:
            shin_meshes = [o for o in knee.children if o.type == "MESH"]
            if shin_meshes:
                shin = max(shin_meshes, key=lambda o: (_local_bounds(knee, o)[5] - _local_bounds(knee, o)[4]))
                x0, x1, y0, y1, z0, z1 = _local_bounds(knee, shin)
                smat = shin.data.materials[0] if shin.data.materials else None
                wx, wy = (x1 - x0) * 0.78, (y1 - y0) * 0.78
                # 1) Internal rounded knee plug at local origin of Av_Knee (zero protrusion!)
                _add_local_plug(
                    knee, f"{char_id}_KneeCap_{side}",
                    (0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.0),
                    (wx, wy, min(wx, wy) * 0.92),
                    smat,
                )
                # 2) Internal rounded ankle plug tucked cleanly inside bottom of shin/shoe heel
                if ankle:
                    _add_local_plug(
                        knee, f"{char_id}_AnkleBridge_{side}",
                        (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0 + 0.02),
                        (wx * 0.88, wy * 0.88, min(wx, wy) * 0.85),
                        smat,
                    )

        if fore:
            fore_meshes = [o for o in fore.children if o.type == "MESH"]
            if fore_meshes:
                # Find lowest mesh (hand) and highest mesh (forearm sleeve) in Av_Fore local space
                hand_m = min(fore_meshes, key=lambda o: _local_bounds(fore, o)[4])
                sleeve_m = max(fore_meshes, key=lambda o: _local_bounds(fore, o)[5])
                hx0, hx1, hy0, hy1, hz0, hz1 = _local_bounds(fore, hand_m)
                sx0, sx1, sy0, sy1, sz0, sz1 = _local_bounds(fore, sleeve_m)
                hmat = hand_m.data.materials[0] if hand_m.data.materials else None
                slmat = sleeve_m.data.materials[0] if sleeve_m.data.materials else hmat
                hwx, hwy = (hx1 - hx0) * 0.74, (hy1 - hy0) * 0.74
                swx, swy = (sx1 - sx0) * 0.74, (sy1 - sy0) * 0.74
                # 3) Internal wrist plug tucked right inside top of hand (NEVER pokes through cuffs!)
                _add_local_plug(
                    fore, f"{char_id}_WristBridge_{side}",
                    (0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1), hz1 - 0.01),
                    (hwx, hwy, min(hwx, hwy) * 0.75),
                    hmat,
                )
                # 4) Internal elbow plug at local origin of Av_Fore
                up_mat = slmat
                if arm_up:
                    up_meshes = [o for o in arm_up.children if o.type == "MESH"]
                    if up_meshes and up_meshes[0].data.materials:
                        up_mat = up_meshes[0].data.materials[0]
                _add_local_plug(
                    fore, f"{char_id}_ElbowCap_{side}",
                    (0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1), 0.0),
                    (swx, swy, min(swx, swy) * 0.82),
                    up_mat,
                )

    if char_id.startswith("viral_"):
        try:
            import viral_hair_blender as vhb
            vhb.upgrade_viral_character_in_blender(char)
        except Exception as exc:
            print(f"[warn] viral_hair_blender upgrade failed for {char_id}: {exc}")

    if expression:
        set_canonical_face(char, expression)

    return char


def set_canonical_face(char: dict, expression: str, emit_strength: float = 11.0):
    """Swap canonical character face (including 4-stage _talkE/_talkA/_talkO/_talkShout/_blink & _redeyes glow masks!)."""
    img_path = FACES_CANONICAL_DIR / f"face_{expression}.png"
    if not img_path.exists():
        raise FileNotFoundError(f"Canonical expression not found: {img_path}")
    emit_path = FACES_CANONICAL_DIR / f"face_{expression}_emit.png"
    _set_material_face_image(
        char.get("face_mat"),
        img_path,
        emit_path=emit_path if emit_path.exists() else None,
        emit_strength=emit_strength if emit_path.exists() else 0.0,
    )


# Voice-Matched Facial Expression & 4-Stage Lip-Sync Profiles (matches ElevenLabs / VO archetypes!)
VOICE_PROFILES = {
    "hype_streamer": {
        "idle": "speedSiuuu", "listen": "speedCrazyGrin", "calm": "speedCrazyGrin",
        "caretas": ["speedBark", "speedLaughHold", "speedSideEye", "speedDerpCrazy"],
        "talk_map": {"closed": "speedCrazyGrin", "E": "speedSiuuu_talkE", "A": "speedSiuuu_talkA", "O": "speedSiuuu_talkO", "shout": "speedBark", "blink": "speedSiuuu_blink"},
    },
    "hero_brian": {
        "idle": "confident", "listen": "calm", "calm": "confident",
        "talk_map": {"closed": "confident", "E": "confident_talkE", "A": "confident_talkA", "O": "confident_talkO", "shout": "confident_talkShout", "blink": "confident_blink"},
    },
    "youtuber_charisma": {
        "idle": "beastGrin", "listen": "bigHappy", "calm": "beastGrin",
        "talk_map": {"closed": "beastGrin", "E": "beastGrin_talkE", "A": "beastGrin_talkA", "O": "beastGrin_talkO", "shout": "beastGrin_talkShout", "blink": "beastGrin_blink"},
    },
    "sigma_pro": {
        "idle": "sigmaSmirk", "listen": "stoicFocus", "calm": "stoicFocus",
        "talk_map": {"closed": "sigmaSmirk", "E": "sigmaSmirk_talkE", "A": "sigmaSmirk_talkA", "O": "sigmaSmirk_talkO", "shout": "sigmaSmirk_talkShout", "blink": "sigmaSmirk_blink"},
    },
    "cute_bubbly": {
        "idle": "catSmug", "listen": "starryEyed", "calm": "blushShy",
        "talk_map": {"closed": "catSmug", "E": "catSmug_talkE", "A": "catSmug_talkA", "O": "catSmug_talkO", "shout": "starryEyed_talkShout", "blink": "catSmug_blink"},
    },
    "comedy_goofy": {
        "idle": "goofyCleetus", "listen": "laugh", "calm": "playful",
        "talk_map": {"closed": "goofyCleetus", "E": "goofyCleetus_talkE", "A": "goofyCleetus_talkA", "O": "goofyCleetus_talkO", "shout": "goofyCleetus_talkShout", "blink": "goofyCleetus_blink"},
    },
    "panic_comedy": {
        "idle": "sweatPanic", "listen": "surprised", "calm": "worried",
        "talk_map": {"closed": "sweatPanic", "E": "sweatPanic_talkE", "A": "sweatPanic_talkA", "O": "sweatPanic_talkO", "shout": "sweatPanic_talkShout", "blink": "sweatPanic_blink"},
    },
    "villain_horror": {
        "idle": "evilLaugh_redeyes", "listen": "cocky_redeyes", "calm": "smug_redeyes",
        "talk_map": {"closed": "evilLaugh_redeyes", "E": "evilLaugh_talkE_redeyes", "A": "evilLaugh_talkA_redeyes", "O": "evilLaugh_talkO_redeyes", "shout": "evilLaugh_talkShout_redeyes", "blink": "angryFrown_blink"},
    },
}


def set_voice_face(char: dict, voice_profile: str = "hero_brian", syllable: str = "closed", base_expr: str = None, emit_strength: float = 13.0):
    """Apply voice-matched expression & 4-stage lip-sync (`closed` / `E` / `A` / `O` / `shout` / `blink`).
    If `base_expr` is supplied (e.g. 'angryFrown'), automatically maps to `<base_expr>_talk<syllable>` when available!
    """
    if base_expr:
        is_red = base_expr.endswith("_redeyes")
        core = base_expr[:-8] if is_red else base_expr
        suffix = {"closed": "", "E": "_talkE", "A": "_talkA", "O": "_talkO", "shout": "_talkShout", "blink": "_blink"}.get(syllable, "")
        cand = f"{core}{suffix}{'_redeyes' if is_red else ''}"
        if (FACES_CANONICAL_DIR / f"face_{cand}.png").exists():
            set_canonical_face(char, cand, emit_strength=emit_strength)
            return cand
        set_canonical_face(char, base_expr, emit_strength=emit_strength)
        return base_expr

    prof = VOICE_PROFILES.get(voice_profile, VOICE_PROFILES["hero_brian"])
    expr = prof["talk_map"].get(syllable, prof["idle"])
    set_canonical_face(char, expr, emit_strength=emit_strength)
    return expr


def get_descendant_meshes(root_obj):
    """Collect all mesh objects nested beneath a canonical joint (e.g., Av_Ankle_L -> left sneaker!)."""
    if not root_obj:
        return []
    out = []
    stack = [root_obj]
    while stack:
        cur = stack.pop()
        if cur.type == "MESH":
            out.append(cur)
        stack.extend(list(cur.children))
    return out


def get_hand_world_pos(char: dict, side: str = "R") -> Vector:
    """Return the exact world-space center of a character's blocky hand (bottom tip of Av_Fore_L/R)."""
    bpy.context.view_layer.update()
    fore = char.get(f"fore_{side}")
    if not fore:
        return char["world"].location + Vector((0, 0, 1.0))
    # Compute world-space lowest point (along local -Z of forearm) across all meshes under Av_Fore
    meshes = get_descendant_meshes(fore)
    if not meshes:
        return fore.matrix_world @ Vector((0.0, 0.0, -0.95))
    # Find the mesh with lowest local Z (the hand block at the end of the forearm)
    pts = []
    for m in meshes:
        for c in m.bound_box:
            pts.append(m.matrix_world @ Vector(c))
    # Hand tip is the point furthest along forearm's local -Z axis!
    fore_inv = fore.matrix_world.inverted()
    local_pts = [(fore_inv @ p) for p in pts]
    min_z = min(p.z for p in local_pts)
    tip_pts = [p for p in local_pts if p.z <= min_z + 0.35]
    cx = sum(p.x for p in tip_pts) / len(tip_pts)
    cy = sum(p.y for p in tip_pts) / len(tip_pts)
    cz = sum(p.z for p in tip_pts) / len(tip_pts)
    return fore.matrix_world @ Vector((cx, cy, cz))


def pose_joint(char: dict, joint_key: str, rot_deg):
    """Apply local Euler rotation in degrees to a canonical character joint."""
    ob = char.get(joint_key)
    if ob:
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")


def save_all_canonical_blends_and_preview():
    """Save upgraded canonical .blend files for Brian + full cast, and render a crisp cinema lineup preview."""
    out_dir = ed.RENDERS_DIR / "poc_canonical"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Save each canonical character as a self-contained .blend in cast/
    for cid in ("brian", "nana", "kyle", "josh", "baker", "guard"):
        if not (GLB_DIR / f"{cid}.glb").exists():
            continue
        ed.clear_scene()
        load_canonical_character(cid, expression="confident")
        bpy.ops.file.pack_all()
        dest = ed.CAST_DIR / f"{cid}_canonical.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(dest))
        print(f"[saved] {dest.name}")

    # Render Canonical Brian Cinema Close-up & Full-Body + Cast Lineup (Brian, Kyle, Nana)!
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1350, samples=64, exposure=0.10, look="AgX - Punchy")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.45, rot_z_deg=25.0, bg_visible=False)

    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.data.materials.append(ed.make_polyhaven_pbr_mat("StudioConc", "concrete_floor_02", uv_scale=(4, 4), roughness_mult=0.9))

    ed.add_area_light("Key", (-2.0, -2.5, 2.8), (0, 0, 1.0), energy=190, size=1.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Fill", (2.4, -2.0, 1.8), (0, 0, 1.0), energy=65, size=1.8, color=(0.82, 0.90, 1.0))
    ed.add_area_light("Rim", (0.6, 2.4, 2.5), (0, 0, 1.2), energy=160, size=1.3, color=(0.90, 0.95, 1.0))

    brian = load_canonical_character("brian", expression="confident", location=(0, 0, 0), rot_z_deg=-8)
    ed.create_camera("Cam_BrianHero", (0.35, -2.85, 1.08), (0.0, 0.0, 0.92), lens=55.0, dof_fstop=4.0, dof_dist=2.88)
    bpy.context.scene.render.filepath = str(out_dir / "brian_canonical_hero.png")
    bpy.ops.render.render(write_still=True)

    # Close-up of Brian's face & cap & varsity jacket in Cycles!
    set_canonical_face(brian, "smugTongue")
    ed.create_camera("Cam_BrianClose", (0.18, -1.55, 1.32), (0.0, 0.0, 1.24), lens=70.0, dof_fstop=3.2, dof_dist=1.55)
    bpy.context.scene.render.filepath = str(out_dir / "brian_canonical_closeup.png")
    bpy.ops.render.render(write_still=True)

    # Full Cast Trio Shot (Kyle, Brian, Nana) showing ALL canonical characters preserved!
    set_canonical_face(brian, "bigHappy")
    brian["world"].location = Vector((0.0, 0.0, 0.0))
    brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
    kyle = load_canonical_character("kyle", expression="cocky", location=(-0.95, 0.15, 0.0), rot_z_deg=12)
    nana = load_canonical_character("nana", expression="amazed", location=(0.95, 0.15, 0.0), rot_z_deg=-12)
    ed.setup_render_gpu(engine="CYCLES", width=1600, height=1080, samples=56, exposure=0.10, look="AgX - Punchy")
    ed.create_camera("Cam_Cast", (0.0, -3.45, 1.08), (0.0, 0.05, 0.92), lens=50.0, dof_fstop=5.0, dof_dist=3.48)
    bpy.context.scene.render.filepath = str(out_dir / "cast_canonical_trio.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    save_all_canonical_blends_and_preview()



def _is_hair_lock_mesh(mobj, face_shell) -> bool:
    """Accurately identify sculpted hair strands/locks/dreads under Av_Head while strictly excluding
    cap fabric, cap seams, buckles, skin head block, face shell, glasses, headphones, and hats!
    """
    if mobj == face_shell or not mobj.data or len(mobj.data.vertices) < 12:
        return False
    nm = mobj.name.lower()
    if any(k in nm for k in ("hairlock", "hairstrand", "dread", "ringlet", "hairtail")):
        return True
    if any(k in nm for k in ("cap", "hat", "helm", "visor", "glass", "brow", "beard", "stache", "bow", "whistle")):
        return False

    mats = [m for m in mobj.data.materials if m and m.use_nodes]
    for m in mats:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        bc = bsdf.inputs["Base Color"]
        if bc.is_linked:
            src_type = bc.links[0].from_node.type
            # Sculpted tapered locks in detailed/cap.ts & detailed/hair.ts ALWAYS use VERTEX_COLOR / ATTRIBUTE!
            if src_type in ("VERTEX_COLOR", "ATTRIBUTE"):
                return True
            # Image-textured meshes under Av_Head are cap fabric, logo patches, beanies, or face decals -> NEVER wave!
            return False
    return False


def enable_hair_motion(char: dict, wind_amp: float = 0.045, speed: float = 0.22, seed: int = 1):
    """Add Hollywood-grade procedural Secondary Hair Motion (wind flutter + tip sway + bounce) to a canonical character!
    Fixed for Blender 5.2 glTF imports:
    - Properly targets ALL sculpted VERTEX_COLOR/ATTRIBUTE hair locks (all 52 locks on Brian, plus Kyle, Maya,
      Josh, Speed's dreads, Bacon Hair, etc.) while strictly excluding cap seams, buckles, hats & skin!
    - Weights each lock from true root (closest to scalp center / highest crown) = 0.0 -> tip = 1.0 with
      smooth cubic falloff so roots NEVER detach from head/cap.
    - Applies dual organic displacement:
        1. `HairFlutter` (WAVE along surface normal) -> horizontal/outward anime wind sway of bangs & locks!
        2. `HairBounce`  (WAVE along vertical Z)     -> subtle bouncy lift during sprints, jumps & energy surges!
    Returns list of Wave modifiers (`mod.height` scales cleanly in existing series scripts!).
    """
    head = char.get("head")
    face_shell = char.get("face_shell")
    if not head:
        return []

    bpy.context.view_layer.update()
    head_inv = head.matrix_world.inverted()
    # Scalp anchor center in Av_Head local space (glTF studs: crown center sits near (0, 0, 1.05))
    scalp_core = Vector((0.0, 0.0, 1.05))

    head_meshes = get_descendant_meshes(head)
    mods = []
    idx = 0
    for mobj in head_meshes:
        if not _is_hair_lock_mesh(mobj, face_shell):
            continue

        verts = mobj.data.vertices
        # Convert vertices into Av_Head local space to find the true root vs free tip reliably!
        to_head = head_inv @ mobj.matrix_world
        h_pts = [to_head @ v.co for v in verts]

        is_full_roblox_hair = mobj.name.startswith("HairLock_Roblox_")
        vg = mobj.vertex_groups.get("HairTips") or mobj.vertex_groups.new(name="HairTips")
        if is_full_roblox_hair:
            # Full-head official Roblox mesh: lock the ENTIRE upper crown/scalp (top 38% of Z span = 0.0!)
            # and smoothly ramp flutter down to the free hanging lower tips & bangs!
            z_vals = [p.z for p in h_pts]
            z_min, z_max = min(z_vals), max(z_vals)
            z_span = max(0.20, z_max - z_min)
            amp_scale = 0.52 if z_span < 1.55 else 0.92
            for v, p in zip(verts, h_pts):
                t = max(0.0, min(1.0, (z_max - p.z) / z_span))
                t_adj = max(0.0, (t - 0.38) / 0.62)
                w = t_adj * t_adj * (3.0 - 2.0 * t_adj)
                vg.add([v.index], w, "REPLACE")
        else:
            # Individual sculpted lock mesh: root is closest to scalp core, tip is furthest along lock
            amp_scale = 1.0
            root_pt = min(h_pts, key=lambda p: (p - scalp_core).length - 0.35 * p.z)
            dists = [(p - root_pt).length for p in h_pts]
            d_max = max(0.05, max(dists))
            for v, d in zip(verts, dists):
                t = max(0.0, min(1.0, d / d_max))
                t_adj = max(0.0, (t - 0.18) / 0.82)
                w = t_adj * t_adj * (3.0 - 2.0 * t_adj)
                vg.add([v.index], w, "REPLACE")

        # 1. Primary outward/lateral wind flutter along lock normal (calibrated for local stud space * 0.30 world scale!)
        m_flut = mobj.modifiers.get("HairFlutter") or mobj.modifiers.new("HairFlutter", "WAVE")
        m_flut.use_x = True
        m_flut.use_y = True
        m_flut.use_normal = True
        m_flut.use_normal_x = True
        m_flut.use_normal_y = True
        m_flut.use_normal_z = False
        m_flut.vertex_group = "HairTips"
        m_flut.height = wind_amp * 2.85 * amp_scale
        m_flut.width = 0.72
        m_flut.narrowness = 1.65
        m_flut.speed = speed
        m_flut.time_offset = (seed * 7.3 + idx * 1.9)
        mods.append(m_flut)

        # 2. Secondary vertical bounce / lift (adds lively weight on walks, runs & power surges!)
        m_bnc = mobj.modifiers.get("HairBounce") or mobj.modifiers.new("HairBounce", "WAVE")
        m_bnc.use_x = True
        m_bnc.use_y = False
        m_bnc.use_normal = False
        m_bnc.vertex_group = "HairTips"
        m_bnc.height = wind_amp * 1.55 * amp_scale
        m_bnc.width = 0.92
        m_bnc.narrowness = 1.45
        m_bnc.speed = speed * 0.85
        m_bnc.time_offset = (seed * 11.1 + idx * 2.7)
        mods.append(m_bnc)

        idx += 1

    return mods
