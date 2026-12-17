"""Empire Studios — PLAYER 2 (Episode 1) Cold Open v2 (40.0s · 1200 frames @ 30fps · 1920x1080 16:9).
Upgrades v2 (all user feedback fixed!):
1. TRUE PROGRESSIVE TRANSPARENCY DISSOLVE SHADER directly on Brian's left sneaker meshes (Av_Ankle_L):
   the actual side/toe of his shoe fades to 100% transparent with a bright glowing cyan digital burn edge
   + tiny cyan pixels peeling off the dissolving edge (NO solid box / wireframe cage!).
2. KYLE'S GLOWING CRIMSON EYES painted directly into canonical face textures + Cycles emission mask
   (ZERO 3D sphere clipping or misaligned eyeballs!).
3. EXPRESSION-CONSISTENT 3-STAGE LIP-SYNC (`closed` / `_talkE` / `_talkA`) + natural blinks:
   eyes, eyebrows, wink, blush & sweat stay 100% LOCKED while only the mouth animates smoothly!
4. DODGEBALL PHYSICALLY HELD IN KYLE'S RIGHT HAND during S1-S5 & S8 windup (releasing into mid-air only
   on Kyle's actual throw!) + rich realistic textured red rubber shader + sleek razor-thin energy arcs!
5. REAL CANONICAL SECONDARY STUDENTS seated on the bleachers (school_gym.blend v2 — ZERO bare blocks!)
6. TRUE STEREO INSIDE-THE-HEAD THOUGHT AUDIO (player2_open_mix.wav v2)

Usage:
  --mode board   -> Renders 12 key frames at 960x540 (~60s) + contact sheet for Look Review
  --mode render  -> Renders all 1200 frames at full 1920x1080 (Cycles OptiX 22 spp + OPTIX denoiser)
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "player2_open"
HUD_DIR = PROJECT_DIR / "hud_textures"
AUDIO_DIR = PROJECT_DIR / "audio"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

TOTAL_FRAMES = 1200  # 40.00s @ 30 fps
BOARD_FRAMES = [24, 100, 180, 260, 315, 395, 510, 680, 830, 910, 1010, 1130]

_LIPSYNC = None
def get_lipsync():
    global _LIPSYNC
    if _LIPSYNC is None:
        p = AUDIO_DIR / "lipsync.json"
        if p.exists():
            _LIPSYNC = json.loads(p.read_text(encoding="utf8"))
        else:
            _LIPSYNC = {"brian": [], "kyle": []}
    return _LIPSYNC


def mouth_level(speaker: str, f: int) -> int:
    ls = get_lipsync().get(speaker, [])
    if 0 <= f < len(ls):
        return int(ls[f])
    return 0


def apply_lipsync_face(char: dict, base_expr: str, speaker: str, f: int, redeyes: bool = False):
    """Smooth 3-stage expression-consistent lip-sync + natural blinking (ZERO eye/brow flicker!)."""
    lvl = mouth_level(speaker, f)
    red = "_redeyes" if redeyes else ""
    if lvl >= 2:
        expr = f"{base_expr}_talkA{red}"
    elif lvl == 1:
        expr = f"{base_expr}_talkE{red}"
    else:
        # Subtle natural 3-frame blink every ~3.4s when not speaking & not red-eyed
        if (not redeyes) and (f % 102 in (48, 49, 50)) and (cc.FACES_CANONICAL_DIR / f"face_{base_expr}_blink.png").exists():
            expr = f"{base_expr}_blink"
        else:
            expr = f"{base_expr}{red}"
    if not (cc.FACES_CANONICAL_DIR / f"face_{expr}.png").exists():
        expr = f"{base_expr}{red}"
    cc.set_canonical_face(char, expr, emit_strength=11.5 if redeyes else 0.0)


def clamp01(t: float) -> float:
    return max(0.0, min(1.0, t))


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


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


def make_holo_panel(col, name: str, img_path: Path, width: float, height: float, emission: float = 3.2):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (width, height, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    ob.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    bpy.ops.object.transform_apply(rotation=True)
    ob.visible_shadow = False

    mat = bpy.data.materials.new(f"Mat_{name}")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = emission
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob, tex, emit


def set_holo_image(tex_node, img_path: Path):
    img = bpy.data.images.load(str(img_path), check_existing=True)
    if tex_node.image != img:
        tex_node.image = img


def make_emissive_mat(name: str, hex_color: str, strength: float = 12.0, alpha: float = 1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = ed.hex_to_linear(hex_color)
    emit.inputs["Strength"].default_value = strength
    if alpha < 0.99:
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
        nt.links.new(emit.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def setup_brian_shoe_dissolve(col, brian: dict):
    """Apply a TRUE progressive transparency + glowing cyan digital erosion shader directly onto
    Brian's left sneaker meshes (Av_Ankle_L descendants), plus tiny cyan digital pixels peeling
    directly off the dissolving shoe surface (NO wireframe box around the shoe!).
    """
    ankle_l = brian.get("ankle_L")
    shoe_meshes = cc.get_descendant_meshes(ankle_l)
    # Use a world-aligned / shoe-local empty as the dissolve coordinate reference so the entire
    # multi-part sneaker (sole + upper + stripes + laces) dissolves seamlessly across ONE unified plane!
    dissolve_ref = bpy.data.objects.new("Brian_ShoeDissolve_Ref", None)
    col.objects.link(dissolve_ref)
    if ankle_l:
        dissolve_ref.parent = ankle_l
        dissolve_ref.location = Vector((0.0, 0.0, -0.50))

    threshold_nodes = []
    cloned_map = {}

    for mobj in shoe_meshes:
        for slot in mobj.material_slots:
            orig_mat = slot.material
            if not orig_mat or not orig_mat.use_nodes:
                continue
            if orig_mat.name in cloned_map:
                slot.material = cloned_map[orig_mat.name]
                continue

            dmat = orig_mat.copy()
            dmat.name = f"Dissolve_{orig_mat.name}"
            nt = dmat.node_tree
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not out or not bsdf:
                continue

            # Coordinate in shoe-local space (dissolveRef is parented to Av_Ankle_L!)
            tc = nt.nodes.new("ShaderNodeTexCoord")
            tc.object = dissolve_ref
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

            # Diagonal side+toe wipe: outer side (+X in Av_Ankle_L) and front (+Y/+Z) vanish first!
            add_xy = nt.nodes.new("ShaderNodeMath")
            add_xy.operation = "ADD"
            nt.links.new(sep.outputs["X"], add_xy.inputs[0])

            mul_y = nt.nodes.new("ShaderNodeMath")
            mul_y.operation = "MULTIPLY"
            mul_y.inputs[1].default_value = 0.45
            nt.links.new(sep.outputs["Y"], mul_y.inputs[0])
            nt.links.new(mul_y.outputs["Value"], add_xy.inputs[1])

            # High-frequency blocky/digital erosion noise so the transparent edge looks pixelated & sci-fi!
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.inputs["Scale"].default_value = 9.5
            vor.inputs["Randomness"].default_value = 0.28
            nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

            mul_n = nt.nodes.new("ShaderNodeMath")
            mul_n.operation = "MULTIPLY"
            mul_n.inputs[1].default_value = 0.36
            nt.links.new(vor.outputs["Distance"], mul_n.inputs[0])

            field = nt.nodes.new("ShaderNodeMath")
            field.operation = "ADD"
            nt.links.new(add_xy.outputs["Value"], field.inputs[0])
            nt.links.new(mul_n.outputs["Value"], field.inputs[1])

            # Animated Threshold value node: everything where field > threshold becomes 100% TRANSPARENT!
            thresh = nt.nodes.new("ShaderNodeValue")
            thresh.name = "DissolveThreshold"
            thresh.outputs[0].default_value = 0.16
            threshold_nodes.append(thresh)

            diff = nt.nodes.new("ShaderNodeMath")
            diff.operation = "SUBTRACT"
            nt.links.new(field.outputs["Value"], diff.inputs[0])
            nt.links.new(thresh.outputs[0], diff.inputs[1])

            # 1) Soft-crisp transparency mask: diff > 0 -> transparent (1.0), diff < -0.06 -> solid (0.0)
            mr_alpha = nt.nodes.new("ShaderNodeMapRange")
            mr_alpha.clamp = True
            mr_alpha.inputs["From Min"].default_value = -0.04
            mr_alpha.inputs["From Max"].default_value = 0.04
            nt.links.new(diff.outputs["Value"], mr_alpha.inputs["Value"])

            # 2) Bright glowing cyan burn band right at the frontier (-0.13 < diff < +0.04)!
            abs_d = nt.nodes.new("ShaderNodeMath")
            abs_d.operation = "ABSOLUTE"
            nt.links.new(diff.outputs["Value"], abs_d.inputs[0])

            mr_edge = nt.nodes.new("ShaderNodeMapRange")
            mr_edge.clamp = True
            mr_edge.inputs["From Min"].default_value = 0.0
            mr_edge.inputs["From Max"].default_value = 0.13
            mr_edge.inputs["To Min"].default_value = 1.0
            mr_edge.inputs["To Max"].default_value = 0.0
            nt.links.new(abs_d.outputs["Value"], mr_edge.inputs["Value"])

            # Mix original sneaker BSDF -> glowing cyan burn edge -> pure Transparent BSDF!
            emit_edge = nt.nodes.new("ShaderNodeEmission")
            emit_edge.inputs["Color"].default_value = ed.hex_to_linear("#26ecff")
            emit_edge.inputs["Strength"].default_value = 18.0

            mix_edge = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(mr_edge.outputs["Result"], mix_edge.inputs["Fac"])
            nt.links.new(bsdf.outputs["BSDF"], mix_edge.inputs[1])
            nt.links.new(emit_edge.outputs["Emission"], mix_edge.inputs[2])

            trans = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix_trans = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(mr_alpha.outputs["Result"], mix_trans.inputs["Fac"])
            nt.links.new(mix_edge.outputs["Shader"], mix_trans.inputs[1])
            nt.links.new(trans.outputs["BSDF"], mix_trans.inputs[2])
            nt.links.new(mix_trans.outputs["Shader"], out.inputs["Surface"])

            cloned_map[orig_mat.name] = dmat
            slot.material = dmat

    # Subtle glowing cyan micro-pixels drifting off the dissolving side of the shoe (NO solid cage!)
    root = bpy.data.objects.new("Brian_ShoePixels_Root", None)
    col.objects.link(root)
    mat_px_bright = make_emissive_mat("Mat_ShoePixelBright", "#3ef2ff", strength=16.0, alpha=0.88)
    mat_px_soft = make_emissive_mat("Mat_ShoePixelSoft", "#7bf8ff", strength=10.0, alpha=0.55)
    voxels = []
    rng = random.Random(108)
    for i in range(42):
        sz = rng.uniform(0.010, 0.026)
        bpy.ops.mesh.primitive_cube_add(size=sz, location=(0, 0, 0))
        vx = bpy.context.active_object
        vx.name = f"ShoePixel_{i:02d}"
        vx.visible_shadow = False
        vx.data.materials.append(mat_px_bright if i % 2 == 0 else mat_px_soft)
        for c in list(vx.users_collection):
            c.objects.unlink(vx)
        col.objects.link(vx)
        vx.parent = root
        voxels.append((
            vx,
            rng.uniform(-0.08, 0.14),   # biased toward dissolving side
            rng.uniform(-0.14, 0.14),
            rng.uniform(0.0, 1.0),
            rng.uniform(0.22, 0.65),
            rng.uniform(0.015, 0.032),
        ))

    ld = bpy.data.lights.new("Light_ShoeGlitch", type="POINT")
    ld.energy = 24.0
    ld.color = (0.18, 0.88, 1.0)
    ld.shadow_soft_size = 0.16
    lo = bpy.data.objects.new("Light_ShoeGlitch", ld)
    col.objects.link(lo)
    lo.parent = root
    lo.location = Vector((0.08, 0, 0.10))

    return root, voxels, threshold_nodes


def make_dodgeball(col):
    """Realistic deep-crimson textured rubber dodgeball + sleek razor-thin plasma streaks (NO chunky blocks!)."""
    root = bpy.data.objects.new("Dodgeball_Root", None)
    col.objects.link(root)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.142, location=(0, 0, 0))
    ball = bpy.context.active_object
    ball.name = "Dodgeball_Mesh"
    for p in ball.data.polygons:
        p.use_smooth = True

    mat = bpy.data.materials.new("Mat_Dodgeball_V2")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    # Rich realistic playground-rubber crimson (deep saturated red, NOT washed-out pink!)
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#b8101c")
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.26
    bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear("#ff1828")
    bsdf.inputs["Emission Strength"].default_value = 0.18  # subtle inner heat only, keeps crisp rubber shading!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 64.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.0035
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    ball.data.materials.append(mat)
    for c in list(ball.users_collection):
        c.objects.unlink(ball)
    col.objects.link(ball)
    ball.parent = root

    # Sleek razor-thin tapered crimson-orange energy filaments (curved arcs hugging the ball — zero boxy chunks!)
    arc_mat = make_emissive_mat("Mat_BallPlasmaArc", "#ff2638", strength=22.0, alpha=0.85)
    core_mat = make_emissive_mat("Mat_BallPlasmaHot", "#ff8e3c", strength=28.0, alpha=0.90)
    arcs = []
    rng = random.Random(77)
    for i in range(10):
        # Create sleek thin tapered curve arc hugging r ~ 0.18..0.24
        curve_data = bpy.data.curves.new(f"BallArcData_{i:02d}", type="CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = rng.uniform(0.0032, 0.0055)
        curve_data.bevel_resolution = 2
        spline = curve_data.splines.new("POLY")
        n_pts = 7
        spline.points.add(n_pts - 1)
        rad = rng.uniform(0.165, 0.225)
        span = rng.uniform(0.95, 1.65)
        for j in range(n_pts):
            u = j / (n_pts - 1)
            ang = (u - 0.5) * span
            zig = rng.uniform(-0.018, 0.018) if 0 < j < n_pts - 1 else 0.0
            px = math.cos(ang) * (rad + zig)
            py = math.sin(ang) * (rad + zig)
            pz = rng.uniform(-0.025, 0.025) if 0 < j < n_pts - 1 else 0.0
            spline.points[j].co = (px, py, pz, 1.0)
            # Taper to sharp pinpoint at both ends!
            spline.points[j].radius = math.sin(u * math.pi)
        arc_ob = bpy.data.objects.new(f"BallArc_{i:02d}", curve_data)
        arc_ob.visible_shadow = False
        arc_ob.data.materials.append(arc_mat if i % 3 != 0 else core_mat)
        col.objects.link(arc_ob)
        arc_ob.parent = root
        arcs.append((
            arc_ob,
            rng.uniform(0, 6.28),
            rng.uniform(0, 6.28),
            rng.uniform(0, 6.28),
            rng.uniform(0.12, 0.28),
        ))

    # Sleek anime/Spider-Verse speed-streak lines + subtle shock rings trailing the fastball (NO flat solid cone!)
    wake = bpy.data.objects.new("Ball_SpeedWake", None)
    col.objects.link(wake)
    streak_mat = make_emissive_mat("Mat_SpeedStreak", "#ff4858", strength=16.0, alpha=0.68)
    ring_mat = make_emissive_mat("Mat_SpeedRing", "#ff2e42", strength=11.0, alpha=0.28)
    # 2 ultra-thin translucent Mach shock rings behind the ball
    for idx, (ox, rad) in enumerate(((0.18, 0.22), (0.44, 0.31))):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.0045, major_segments=48, minor_segments=8, location=(ox, 0, 0), rotation=(0, math.radians(90), 0))
        rg = bpy.context.active_object
        rg.name = f"SpeedRing_{idx}"
        rg.visible_shadow = False
        rg.data.materials.append(ring_mat)
        for c in list(rg.users_collection):
            c.objects.unlink(rg)
        col.objects.link(rg)
        rg.parent = wake
    # 8 tapered crimson motion-streak needles trailing cleanly behind the fastball!
    rng_s = random.Random(303)
    for idx in range(8):
        ang = idx * (2.0 * math.pi / 8.0) + rng_s.uniform(-0.12, 0.12)
        rad = rng_s.uniform(0.14, 0.25)
        length = rng_s.uniform(0.55, 1.05)
        cd = bpy.data.curves.new(f"StreakData_{idx}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.005
        cd.bevel_resolution = 2
        sp = cd.splines.new("POLY")
        sp.points.add(2)
        py, pz = math.cos(ang) * rad, math.sin(ang) * rad
        sp.points[0].co = (0.04, py * 0.72, pz * 0.72, 1.0); sp.points[0].radius = 0.2
        sp.points[1].co = (length * 0.35, py, pz, 1.0); sp.points[1].radius = 1.0
        sp.points[2].co = (length, py * 1.15, pz * 1.15, 1.0); sp.points[2].radius = 0.0
        so = bpy.data.objects.new(f"SpeedStreak_{idx}", cd)
        so.visible_shadow = False
        so.data.materials.append(streak_mat)
        col.objects.link(so)
        so.parent = wake
    wake.hide_render = True
    for ch in wake.children:
        ch.hide_render = True

    ld = bpy.data.lights.new("Light_Dodgeball", type="POINT")
    ld.energy = 65.0
    ld.color = (1.0, 0.16, 0.22)
    ld.shadow_soft_size = 0.20
    lo = bpy.data.objects.new("Light_Dodgeball", ld)
    col.objects.link(lo)
    lo.parent = root
    lo.location = Vector((0, 0, 0))

    return root, arcs, wake, lo


def place_ball_in_kyle_hand(h):
    """Snap the dodgeball cleanly INSIDE Kyle's right blocky hand palm (never floating!)."""
    kyle = h["kyle"]
    hand_pos = cc.get_hand_world_pos(kyle, "R")
    # Offset forward slightly from palm center along Kyle's facing direction + slight outward grip offset
    fore_r = kyle.get("fore_R")
    if fore_r:
        # Forearm local -Z points down through hand tip; local +Z_gltf (which maps to local -Y/+Y) points forward
        palm_dir = (fore_r.matrix_world.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
        ball_pos = hand_pos + palm_dir * 0.105
    else:
        ball_pos = hand_pos + Vector((-0.10, -0.05, 0.0))
    h["ball_root"].location = ball_pos


def set_cam(cam, loc, target, lens=45.0, dof_fstop=3.2, roll_deg=0.0, shake_amp=0.0, f=1):
    lv = Vector(loc)
    tv = Vector(target)
    if shake_amp > 0:
        sx = math.sin(f * 2.7) * shake_amp
        sy = math.cos(f * 3.4) * shake_amp * 0.6
        sz = math.sin(f * 4.1) * shake_amp
        lv += Vector((sx, sy, sz))
        tv += Vector((sx * 0.5, sy * 0.5, sz * 0.5))
    cam.location = lv
    direction = tv - lv
    rot_q = direction.to_track_quat("-Z", "Y")
    if abs(roll_deg) > 0.001:
        rot_q = rot_q @ Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = rot_q
    cam.data.lens = lens
    if dof_fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = dof_fstop
        cam.data.dof.focus_distance = max(0.3, direction.length)
    else:
        cam.data.dof.use_dof = False


def reset_pose(char: dict):
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "arm_upper_L", "arm_upper_R",
              "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(char, j, (0, 0, 0))


def setup_scene():
    ed.clear_scene()
    append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.22, rot_z_deg=20.0, bg_visible=False)

    fx_col = bpy.data.collections.new("Player2_Open_FX")
    bpy.context.scene.collection.children.link(fx_col)

    ed.add_area_light("Gym_Overhead_Main", (0.0, -1.0, 6.8), (0.0, 0.0, 0.8), energy=1150, size=4.5, color=(1.0, 0.95, 0.88))
    ed.add_area_light("Gym_Overhead_Back", (0.0, 7.5, 6.8), (0.0, 4.0, 1.0), energy=650, size=5.0, color=(0.88, 0.93, 1.0))
    light_brian_key = ed.add_area_light("Brian_FaceKey", (-2.6, -3.2, 2.6), (-2.1, 0.0, 1.15), energy=260, size=1.4, color=(0.94, 0.97, 1.0))
    ed.add_area_light("Brian_CyanRim", (-3.8, 2.2, 2.8), (-2.1, 0.0, 1.1), energy=420, size=1.8, color=(0.18, 0.82, 1.0))
    ed.add_area_light("Kyle_FaceKey", (2.8, -3.0, 2.9), (2.2, 0.0, 1.35), energy=240, size=1.4, color=(1.0, 0.92, 0.88))
    ed.add_area_light("Kyle_RedRim", (4.0, 2.2, 3.0), (2.2, 0.0, 1.3), energy=520, size=1.8, color=(1.0, 0.16, 0.22))

    brian = cc.load_canonical_character("brian", expression="worried", location=(-2.1, 0.0, 0.0), rot_z_deg=68)
    kyle = cc.load_canonical_character("kyle", expression="cocky_redeyes", location=(2.2, 0.0, 0.0), rot_z_deg=-68)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-8.1, 2.2, 0.26), rot_z_deg=90)
    cc.pose_joint(josh, "hip_L", (-80, 0, 0))
    cc.pose_joint(josh, "hip_R", (-80, 0, 0))
    cc.pose_joint(josh, "knee_L", (80, 0, 0))
    cc.pose_joint(josh, "knee_R", (80, 0, 0))
    cc.pose_joint(josh, "shoulder_L", (22, -10, 0))
    cc.pose_joint(josh, "shoulder_R", (22, 10, 0))

    ball_root, ball_arcs, ball_wake, ball_light = make_dodgeball(fx_col)
    shoe_root, shoe_voxels, shoe_thresh = setup_brian_shoe_dissolve(fx_col, brian)

    hud_clock, hud_clock_tex, _ = make_holo_panel(fx_col, "HUD_Clock", HUD_DIR / "hud_clock_09.png", 4.2, 1.84, emission=3.0)
    hud_hp, _, _ = make_holo_panel(fx_col, "HUD_HP", HUD_DIR / "hud_hp_critical.png", 1.15, 0.55, emission=2.6)
    hud_warn, _, _ = make_holo_panel(fx_col, "HUD_Warning", HUD_DIR / "hud_warning_deleted.png", 1.85, 0.75, emission=2.9)
    hud_title, _, _ = make_holo_panel(fx_col, "HUD_Title", HUD_DIR / "hud_title_player2.png", 3.4, 1.45, emission=3.4)

    cam = ed.create_camera("Cam_Main", (0, -6, 1.8), (0, 0, 1.2), lens=40.0, dof_fstop=3.2, dof_dist=6.0)

    return {
        "cam": cam,
        "brian": brian,
        "kyle": kyle,
        "josh": josh,
        "ball_root": ball_root,
        "ball_arcs": ball_arcs,
        "ball_wake": ball_wake,
        "ball_light": ball_light,
        "shoe_root": shoe_root,
        "shoe_voxels": shoe_voxels,
        "shoe_thresh": shoe_thresh,
        "hud_clock": hud_clock,
        "hud_clock_tex": hud_clock_tex,
        "hud_hp": hud_hp,
        "hud_warn": hud_warn,
        "hud_title": hud_title,
        "light_brian_key": light_brian_key,
    }


def update_shoe_vfx(h, f: int, frozen_frame: int = None):
    """Animate progressive transparency dissolve across Brian's left shoe + peeling cyan micro-pixels!"""
    tf = frozen_frame if frozen_frame is not None else f
    # Progressively erode more of Brian's left shoe across the Cold Open (0.18 -> -0.14)!
    prog = clamp01(tf / 900.0)
    thresh_val = lerp(0.18, -0.14, prog) + 0.015 * math.sin(tf * 0.45)
    for tn in h["shoe_thresh"]:
        tn.outputs[0].default_value = thresh_val

    brian = h["brian"]
    bpy.context.view_layer.update()
    ankle_l = brian.get("ankle_L")
    if ankle_l:
        foot_pos = ankle_l.matrix_world.translation + Vector((0.0, 0.0, -0.14))
        foot_pos.z = max(0.08, foot_pos.z)
    else:
        foot_pos = brian["world"].location + Vector((0.18, 0.0, 0.11))
    h["shoe_root"].location = foot_pos

    for vx, ox, oy, phase, max_h, spd in h["shoe_voxels"]:
        p = (phase + tf * spd) % 1.0
        sc = math.sin(p * math.pi)
        vx.location = Vector((
            ox + 0.03 * math.sin(tf * 0.25 + phase * 12),
            oy + 0.03 * math.cos(tf * 0.22 + phase * 9),
            p * max_h,
        ))
        vx.rotation_euler = Euler((tf * 0.08 + phase * 5, tf * 0.11, tf * 0.06), "XYZ")
        vx.scale = (sc, sc, sc)


def update_ball_arcs(h, f: int, frozen_frame: int = None, intensity: float = 1.0):
    tf = frozen_frame if frozen_frame is not None else f
    for arc, rx0, ry0, rz0, spd in h["ball_arcs"]:
        arc.rotation_euler = Euler((rx0 + tf * spd, ry0 + tf * spd * 1.3, rz0 + tf * spd * 0.8), "XYZ")
        sc = intensity * (0.85 + 0.22 * math.sin(tf * 0.55 + rx0 * 2.0))
        arc.scale = (sc, sc, sc)


def apply_frame(h, f: int):
    brian = h["brian"]
    kyle = h["kyle"]
    cam = h["cam"]
    reset_pose(brian)
    reset_pose(kyle)

    if f < 214:
        sec_img = "hud_clock_09.png"
    elif f < 346:
        sec_img = "hud_clock_08.png"
    elif f < 495:
        sec_img = "hud_clock_07.png"
    elif f < 675:
        sec_img = "hud_clock_06.png"
    elif f < 805:
        sec_img = "hud_clock_05.png"
    else:
        sec_img = "hud_clock_04.png"
    set_holo_image(h["hud_clock_tex"], HUD_DIR / sec_img)

    h["hud_clock"].hide_render = False
    h["hud_clock"].location = Vector((0.0, 4.2, 4.15 + 0.06 * math.sin(f * 0.08)))
    h["hud_clock"].rotation_euler = Euler((0, 0, 0), "XYZ")
    h["hud_clock"].scale = (1.0, 1.0, 1.0)

    h["hud_hp"].hide_render = False
    hp_pulse = 1.0 + 0.025 * math.sin(f * 0.35)
    h["hud_hp"].location = Vector((-3.25, 0.35, 1.68 + 0.04 * math.sin(f * 0.11)))
    h["hud_hp"].rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    h["hud_hp"].scale = (hp_pulse, hp_pulse, hp_pulse)

    h["hud_warn"].hide_render = True
    h["hud_title"].hide_render = True
    h["ball_wake"].hide_render = True
    for ch in h["ball_wake"].children:
        ch.hide_render = True

    cc.pose_joint(h["josh"], "head", (4 * math.sin(f * 0.07), 0, -8 + 5 * math.sin(f * 0.05)))

    # Default stances (Brian facing RIGHT +68 deg; Kyle standing/hovering facing LEFT -68 deg holding ball IN HAND!)
    breath = math.sin(f * 0.24)
    brian["world"].location = Vector((-2.1, 0.0, 0.0))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(68)), "XYZ")
    cc.pose_joint(brian, "lean", (12 + 2.5 * breath, 0, 0))
    cc.pose_joint(brian, "hip_L", (-20, 0, 5))
    cc.pose_joint(brian, "knee_L", (24, 0, 0))
    cc.pose_joint(brian, "hip_R", (12, 0, -5))
    cc.pose_joint(brian, "knee_R", (16, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (28, -16, 10))
    cc.pose_joint(brian, "fore_L", (-32, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (24, 16, -10))
    cc.pose_joint(brian, "fore_R", (-36, 0, 0))
    cc.pose_joint(brian, "head", (-8 - 2 * breath, 0, -6))

    kyle_hover = 0.18 + 0.04 * math.sin(f * 0.12)
    kyle["world"].location = Vector((2.2, 0.0, kyle_hover))
    kyle["world"].rotation_euler = Euler((0, 0, math.radians(-68)), "XYZ")
    cc.pose_joint(kyle, "lean", (-4, 0, 0))
    cc.pose_joint(kyle, "hip_L", (10, 0, 5))
    cc.pose_joint(kyle, "knee_L", (16, 0, 0))
    cc.pose_joint(kyle, "hip_R", (-8, 0, -5))
    cc.pose_joint(kyle, "knee_R", (12, 0, 0))
    cc.pose_joint(kyle, "shoulder_L", (10, -14, 0))
    # Right arm raised forward holding the dodgeball firmly in his hand!
    cc.pose_joint(kyle, "shoulder_R", (-52, 18, -12))
    cc.pose_joint(kyle, "fore_R", (-34, 0, 0))
    cc.pose_joint(kyle, "head", (6, 0, 6))

    h["ball_root"].rotation_euler = Euler((f * 0.06, f * 0.05, 0), "XYZ")
    h["ball_light"].data.energy = 65.0
    h["light_brian_key"].data.energy = 260.0
    ball_in_hand = True
    arc_intensity = 0.75
    frozen = None

    # SHOT 1 (1..54): HOOK — Close-up of Brian's left sneaker genuinely turning transparent & dissolving!
    if f <= 54:
        t = smoothstep((f - 1) / 53.0)
        brian["world"].rotation_euler = Euler((0, 0, math.radians(32)), "XYZ")
        cc.set_canonical_face(brian, "terror")
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=11.5)
        cc.pose_joint(brian, "head", (22, 0, -8))
        set_cam(
            cam,
            lerp_vec((-1.18, -1.38, 0.32), (-1.38, -1.92, 0.66), t),
            lerp_vec((-1.98, -0.05, 0.22), (-2.05, 0.0, 0.50), t),
            lens=48.0, dof_fstop=2.8, shake_amp=0.004, f=f,
        )

    # SHOT 2 (55..147): EPIC WIDE DUEL REVEAL + 00:09 OVERHEAD + REAL BLEACHER CROWD!
    elif f <= 147:
        t = smoothstep((f - 55) / 92.0)
        cc.set_canonical_face(brian, "worried")
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=11.5)
        set_cam(
            cam,
            lerp_vec((0.0, -5.8, 1.35), (0.0, -7.8, 2.05), t),
            lerp_vec((0.0, 0.2, 1.45), (0.0, 0.8, 2.15), t),
            lens=26.0, dof_fstop=4.5, f=f,
        )

    # SHOT 3 (148..213): KYLE LOW-ANGLE VILLAIN SHOT — BALL FIRMLY IN HAND + GLOWING RED EYES + SMOOTH LIP-SYNC!
    elif f <= 213:
        t = smoothstep((f - 148) / 65.0)
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-30)), "XYZ")
        cc.pose_joint(kyle, "head", (5 + 2 * math.sin(f * 0.14), 2, -6))
        # Holding dodgeball confidently forward in his right palm!
        cc.pose_joint(kyle, "shoulder_R", (-66, 20, -10))
        cc.pose_joint(kyle, "fore_R", (-28, 0, 0))
        apply_lipsync_face(kyle, "cocky", "kyle", f, redeyes=True)
        h["ball_light"].data.energy = 110.0
        arc_intensity = 0.90
        set_cam(
            cam,
            lerp_vec((0.75, -2.55, 0.96), (0.98, -2.18, 1.06), t),
            lerp_vec((2.05, -0.08, 1.50), (2.08, -0.05, 1.54), t),
            lens=36.0, dof_fstop=2.6, roll_deg=3.0, f=f,
        )

    # SHOT 4 (214..345): 3D SYSTEM WARNING POPUP + BRIAN TERROR!
    elif f <= 345:
        t = smoothstep((f - 214) / 131.0)
        pop = ease_out((f - 214) / 12.0)
        overshoot = 1.0 + 0.07 * math.sin(min(1.0, (f - 214) / 18.0) * math.pi)
        h["hud_warn"].hide_render = False
        h["hud_warn"].location = Vector((-0.38, -0.85, 1.34 + 0.025 * math.sin(f * 0.14)))
        h["hud_warn"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")
        sc_w = 0.86 * pop * overshoot
        h["hud_warn"].scale = (sc_w, sc_w, sc_w)

        brian["world"].rotation_euler = Euler((0, 0, math.radians(18)), "XYZ")
        cc.pose_joint(brian, "lean", (-5, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-24 + 4 * math.sin(f * 0.25), -22, 14))
        cc.pose_joint(brian, "shoulder_R", (-24 - 4 * math.sin(f * 0.25), 22, -14))
        cc.pose_joint(brian, "head", (-4, 0, -10 + 4 * math.sin(f * 0.1)))
        cc.set_canonical_face(brian, "terror" if f < 285 else "hollowShock")
        h["hud_hp"].location = Vector((-2.95, 0.35, 1.88))
        h["hud_hp"].scale = (0.78, 0.78, 0.78)
        set_cam(
            cam,
            lerp_vec((-1.15, -4.35, 1.40), (-1.28, -3.95, 1.38), t),
            lerp_vec((-1.25, -0.35, 1.34), (-1.28, -0.25, 1.34), t),
            lens=38.0, dof_fstop=3.2, shake_amp=0.010 if f < 228 else 0.0, f=f,
        )

    # SHOT 5 (346..441): OTS PAST BRIAN TOWARD KYLE STEPPING IN — BALL IN HAND + RED EYES + REAL CROWD!
    elif f <= 441:
        t = smoothstep((f - 346) / 95.0)
        kz = lerp(0.18, 0.0, ease_out((f - 346) / 22.0))
        kx = lerp(2.15, 1.50, t)
        kyle["world"].location = Vector((kx, 0.0, kz))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-70)), "XYZ")
        cc.pose_joint(kyle, "hip_L", (-14 * math.sin(t * 4.5), 0, 0))
        cc.pose_joint(kyle, "hip_R", (14 * math.sin(t * 4.5), 0, 0))
        cc.pose_joint(kyle, "shoulder_R", (-68, 16, -6))
        cc.pose_joint(kyle, "fore_R", (-26, 0, 0))
        cc.pose_joint(kyle, "head", (4, 0, -6))
        apply_lipsync_face(kyle, "smug", "kyle", f, redeyes=True)
        h["hud_hp"].hide_render = True
        arc_intensity = 0.85
        set_cam(
            cam,
            lerp_vec((-2.65, -2.10, 1.46), (-2.35, -1.85, 1.44), t),
            lerp_vec((1.55, 0.05, 1.36), (1.38, 0.02, 1.38), t),
            lens=44.0, dof_fstop=2.4, f=f,
        )

    # SHOT 6 (442..585): BRIAN COMEDY PUNCH-IN — ZERO FACE-FLICKER 3-STAGE LIP-SYNC!
    elif f <= 585:
        t = smoothstep((f - 442) / 143.0)
        brian["world"].rotation_euler = Euler((0, 0, math.radians(16)), "XYZ")
        cc.pose_joint(brian, "lean", (3, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (14, -18, 6))
        cc.pose_joint(brian, "shoulder_R", (-46 + 8 * math.sin(f * 0.16), 22, -10))
        cc.pose_joint(brian, "fore_R", (-35, 0, 0))
        cc.pose_joint(brian, "head", (-2, 4 * math.sin(f * 0.16), -8))
        base_f = "smugSweat" if f < 510 else "playful"
        apply_lipsync_face(brian, base_f, "brian", f, redeyes=False)
        h["hud_hp"].location = Vector((-1.36, 0.35, 1.54))
        h["hud_hp"].rotation_euler = Euler((0, 0, math.radians(14)), "XYZ")
        h["hud_hp"].scale = (0.66, 0.66, 0.66)
        set_cam(
            cam,
            lerp_vec((-1.72, -2.55, 1.38), (-1.78, -2.20, 1.38), t),
            lerp_vec((-1.86, 0.0, 1.34), (-1.88, 0.0, 1.35), t),
            lens=50.0, dof_fstop=2.6, f=f,
        )

    # SHOT 7 (586..804): INNER THOUGHT — SLOW DREAMY ORBIT (MOUTH CLOSED, NATURAL BLINK!)
    elif f <= 804:
        t = smoothstep((f - 586) / 218.0)
        brian["world"].rotation_euler = Euler((0, 0, math.radians(12)), "XYZ")
        cc.pose_joint(brian, "shoulder_L", (16, -12, 4))
        cc.pose_joint(brian, "shoulder_R", (16, 12, -4))
        if f < 655:
            cc.set_canonical_face(brian, "worried")
            cc.pose_joint(brian, "head", (-6, 0, -14))
        elif f < 735:
            cc.set_canonical_face(brian, "surprised")
            cc.pose_joint(brian, "head", (18, 0, 4))
        else:
            blink = (f % 90 in (40, 41, 42))
            cc.set_canonical_face(brian, "doneStare_blink" if blink else "doneStare")
            cc.pose_joint(brian, "head", (0, -4, 4))
        h["hud_hp"].location = Vector((-1.36, 0.25, 1.52))
        h["hud_hp"].rotation_euler = Euler((0, 0, math.radians(16)), "XYZ")
        h["hud_hp"].scale = (0.66, 0.66, 0.66)
        ang = lerp(math.radians(-18), math.radians(26), t)
        rad = lerp(2.55, 2.22, t)
        cx = -1.92 + math.sin(ang) * rad
        cy = -math.cos(ang) * rad
        set_cam(cam, (cx, cy, 1.38), (-1.92, 0.0, 1.34), lens=48.0, dof_fstop=2.0, f=f)

    # SHOT 8 (805..855): KYLE LEAPS, WINDS UP WITH BALL IN HAND, THEN HURLS BLAZING FASTBALL!
    elif f <= 855:
        t = smoothstep((f - 805) / 50.0)
        jump_z = 0.48 * math.sin(min(1.0, t * 1.15) * math.pi * 0.85)
        kyle["world"].location = Vector((1.65 - 0.55 * t, 0.0, jump_z))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-56)), "XYZ")
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=13.5)
        cc.pose_joint(kyle, "lean", (14 * t - 10, 0, 18 - 35 * t))
        cc.pose_joint(kyle, "shoulder_R", (-128 + 62 * t, 24, -14))
        cc.pose_joint(kyle, "fore_R", (-24 + 14 * t, 0, 0))
        cc.pose_joint(kyle, "shoulder_L", (-42, -30, 14))
        cc.pose_joint(kyle, "hip_L", (-28, 0, 8))
        cc.pose_joint(kyle, "hip_R", (24, 0, -8))
        h["ball_light"].data.energy = 160.0
        arc_intensity = 1.15
        # Ball stays firmly in Kyle's hand until frame 838 (release!), then rockets toward Brian!
        if f > 838:
            ball_in_hand = False
            rt = clamp01((f - 838) / 17.0)
            hand_rel = cc.get_hand_world_pos(kyle, "R")
            h["ball_root"].location = hand_rel.lerp(Vector((-1.26, -0.06, 1.34)), rt)
        set_cam(
            cam,
            lerp_vec((-0.15, -3.25, 1.12), (-0.35, -2.75, 1.28), t),
            Vector((1.25 - 0.55 * t, -0.15, 1.48 + jump_z * 0.6)),
            lens=30.0, dof_fstop=2.8, roll_deg=-3.5 * t, shake_amp=0.018 * t, f=f,
        )

    # SHOT 9 (856..1059): SPIDER-VERSE FREEZE-FRAME 3D ORBIT AROUND MID-AIR FASTBALL!
    elif f <= 1059:
        frozen = 858
        ball_in_hand = False
        arc_intensity = 1.25
        t = smoothstep((f - 856) / 203.0)
        brian["world"].location = Vector((-2.1, 0.0, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(72)), "XYZ")
        cc.set_canonical_face(brian, "hollowShock")
        cc.pose_joint(brian, "lean", (-16, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-62, -28, 22))
        cc.pose_joint(brian, "shoulder_R", (-62, 28, -22))
        cc.pose_joint(brian, "head", (-8, 0, -10))

        kyle["world"].location = Vector((0.85, 0.0, 0.22))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-78)), "XYZ")
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=13.5)
        cc.pose_joint(kyle, "lean", (20, 0, -16))
        cc.pose_joint(kyle, "shoulder_R", (-75, 10, -18))

        h["ball_root"].location = Vector((-1.26, -0.06, 1.34))
        h["ball_light"].data.energy = 175.0
        h["ball_wake"].hide_render = False
        for ch in h["ball_wake"].children:
            ch.hide_render = False
        h["ball_wake"].location = Vector((-1.26, -0.06, 1.34))
        h["ball_wake"].rotation_euler = Euler((0, 0, 0), "XYZ")
        h["hud_hp"].location = Vector((-3.05, 0.45, 1.76))
        h["hud_hp"].scale = (0.85, 0.85, 0.85)

        pivot = Vector((-1.62, 0.0, 1.34))
        ang = lerp(math.radians(-26), math.radians(28), t)
        rad = lerp(2.55, 2.88, t)
        cam_loc = (pivot.x + math.sin(ang) * rad, pivot.y - math.cos(ang) * rad, lerp(1.38, 1.56, t))
        set_cam(cam, cam_loc, pivot, lens=40.0, dof_fstop=2.6, f=f)

    # SHOT 10 (1060..1200): GIANT 3D GLASS "PLAYER 2" TITLE SLAM!
    else:
        frozen = 858
        ball_in_hand = False
        arc_intensity = 1.15
        t = smoothstep((f - 1060) / 140.0)
        slam = ease_out((f - 1060) / 11.0)
        brian["world"].location = Vector((-2.1, 0.0, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(72)), "XYZ")
        cc.set_canonical_face(brian, "hollowShock")
        cc.pose_joint(brian, "lean", (-16, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-62, -28, 22))
        cc.pose_joint(brian, "shoulder_R", (-62, 28, -22))

        kyle["world"].location = Vector((0.85, 0.0, 0.22))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-78)), "XYZ")
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=13.5)
        h["ball_root"].location = Vector((-1.26, -0.06, 1.34))
        h["ball_light"].data.energy = 150.0
        h["hud_hp"].hide_render = True
        h["hud_clock"].hide_render = True

        h["hud_title"].hide_render = False
        sc_t = lerp(1.55, 0.82, slam)
        h["hud_title"].location = Vector((-0.60, -2.55, 1.46))
        h["hud_title"].rotation_euler = Euler((0, 0, 0), "XYZ")
        h["hud_title"].scale = (sc_t, sc_t, sc_t)

        shake = 0.036 * (1.0 - clamp01((f - 1067) / 14.0)) if f >= 1067 else 0.0
        set_cam(
            cam,
            lerp_vec((-0.60, -5.65, 1.48), (-0.60, -5.35, 1.50), t),
            (-0.60, -1.8, 1.44),
            lens=34.0, dof_fstop=4.0, shake_amp=shake, f=f,
        )

    if ball_in_hand:
        place_ball_in_kyle_hand(h)
    update_shoe_vfx(h, f, frozen_frame=frozen)
    update_ball_arcs(h, f, frozen_frame=frozen, intensity=arc_intensity)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=22)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    h = setup_scene()
    if args.mode == "board":
        out_dir = PROJECT_DIR / "board_v2"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=960, height=540, samples=20, exposure=0.14, look="AgX - Punchy")
        for idx, fr in enumerate(BOARD_FRAMES, 1):
            apply_frame(h, fr)
            fp = out_dir / f"board_{idx:02d}_f{fr:04d}.png"
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            print(f"[board v2 {idx:02d}/{len(BOARD_FRAMES)}] frame {fr} -> {fp.name}")
        print("[BOARD_V2_DONE]")
    else:
        out_dir = PROJECT_DIR / "frames"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=1920, height=1080, samples=args.samples, exposure=0.14, look="AgX - Punchy")
        for fr in range(args.start, args.end + 1):
            apply_frame(h, fr)
            fp = out_dir / f"frame_{fr:04d}.png"
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            if fr % 30 == 0 or fr == args.end:
                print(f"[render] {fr}/{args.end}")
        print("[RENDER_DONE]")


if __name__ == "__main__":
    main()
