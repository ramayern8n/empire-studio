"""Empire Cinema 2.5 — Shared Director, Animation, Lip-Sync, Compositor & VFX Library for PLAYER 2 (Episode 1).
Zero repeated boilerplate across Cold Open, Blocks 1-9, and 9:16 Shorts!
"""
import json
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
HUD_DIR = EP1_DIR / "hud"
CODE_WALL_IMG = STUDIO_ROOT / "projects" / "brian_cinema25_test" / "code_wall_cyan_gold.png"

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp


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


def exp_shake(f: int, f_hit: int, amp: float = 0.032, tau: float = 7.0) -> float:
    if f < f_hit:
        return 0.0
    dt = f - f_hit
    if dt > tau * 5.0:
        return 0.0
    return amp * math.exp(-dt / tau)


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def make_emissive_mat(name: str, hex_color: str, strength: float = 14.0, alpha: float = 1.0):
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


def make_holo_panel(col, name: str, img_path: Path, width: float, height: float, emission: float = 3.2):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (width, height, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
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


def pop_scale(f: int, f_start: int, base_scale: float = 1.0, dur: float = 10.0) -> float:
    """Elastic Cinema 2.5 HUD pop-in overshoot (0 -> 1.07 -> 1.00)."""
    dt = f - f_start
    if dt <= 0:
        return 0.001
    p = ease_out(dt / dur)
    overshoot = 1.0 + 0.075 * math.sin(min(1.0, dt / (dur * 1.6)) * math.pi)
    return base_scale * p * overshoot


def reset_pose(char: dict):
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "arm_upper_L", "arm_upper_R",
              "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(char, j, (0, 0, 0))


def pose_seated(char: dict, lean_x: float = 4.0, arms_table: bool = True):
    cc.pose_joint(char, "lean", (lean_x, 0, 0))
    cc.pose_joint(char, "hip_L", (-84, 0, 4))
    cc.pose_joint(char, "hip_R", (-84, 0, -4))
    cc.pose_joint(char, "knee_L", (84, 0, 0))
    cc.pose_joint(char, "knee_R", (84, 0, 0))
    if arms_table:
        cc.pose_joint(char, "shoulder_L", (-32, -12, 0))
        cc.pose_joint(char, "shoulder_R", (-32, 12, 0))
        cc.pose_joint(char, "fore_L", (-38, 0, 0))
        cc.pose_joint(char, "fore_R", (-38, 0, 0))


def pose_run_cycle(char: dict, phase: float, stride: float = 38.0, arm: float = 44.0, lean: float = 18.0):
    s = math.sin(phase)
    c = math.cos(phase)
    cc.pose_joint(char, "lean", (lean + 3.0 * abs(c), 0, -5.0 * s))
    cc.pose_joint(char, "hip_L", (stride * s, 0, 0))
    cc.pose_joint(char, "knee_L", (max(0.0, -stride * s * 1.15) + 12.0, 0, 0))
    cc.pose_joint(char, "hip_R", (-stride * s, 0, 0))
    cc.pose_joint(char, "knee_R", (max(0.0, stride * s * 1.15) + 12.0, 0, 0))
    cc.pose_joint(char, "shoulder_L", (-arm * s, -12, 0))
    cc.pose_joint(char, "fore_L", (-52 - 14 * max(0.0, s), 0, 0))
    cc.pose_joint(char, "shoulder_R", (arm * s, 12, 0))
    cc.pose_joint(char, "fore_R", (-52 - 14 * max(0.0, -s), 0, 0))
    cc.pose_joint(char, "head", (-lean * 0.45, 0, 4.0 * s))


def apply_lipsync_face(char: dict, base_expr: str, speaker: str, f: int, lipsync_map: dict,
                       redeyes: bool = False, sysglow: bool = False, emit_strength: float = 12.5):
    """Smooth 3-stage expression-consistent lip-sync + natural blink + glowing eye masks."""
    ls = lipsync_map.get(speaker, []) if lipsync_map else []
    lvl = int(ls[f]) if (0 <= f < len(ls)) else 0
    suffix = "_redeyes" if redeyes else ("_sysglow" if sysglow else "")
    if lvl >= 2:
        expr = f"{base_expr}_talkA{suffix}"
    elif lvl == 1:
        expr = f"{base_expr}_talkE{suffix}"
    else:
        if (not redeyes) and (not sysglow) and (f % 104 in (48, 49, 50)):
            blink_cand = f"{base_expr}_blink"
            if (cc.FACES_CANONICAL_DIR / f"face_{blink_cand}.png").exists():
                expr = blink_cand
            else:
                expr = base_expr
        else:
            expr = f"{base_expr}{suffix}"
    if not (cc.FACES_CANONICAL_DIR / f"face_{expr}.png").exists():
        expr = f"{base_expr}{suffix}"
    if not (cc.FACES_CANONICAL_DIR / f"face_{expr}.png").exists():
        expr = base_expr
    cc.set_canonical_face(char, expr, emit_strength=emit_strength if (redeyes or sysglow) else 0.0)


def make_eye_flame_wisps(col, char: dict, color_L: str = "#ff2035", color_R: str = "#ff2035",
                         prefix: str = "EyeWisp", height: float = 0.34, bevel: float = 0.022):
    """Attach 2 sleek vertical anime energy flame wisps rising cleanly from a character's glowing eyes!"""
    head = char.get("head")
    fs = char.get("face_shell")
    if not head or not fs:
        return []
    bpy.context.view_layer.update()
    inv_h = head.matrix_world.inverted()
    pts = [inv_h @ (fs.matrix_world @ Vector(c)) for c in fs.bound_box]
    cx = sum(p.x for p in pts) / len(pts)
    max_y, min_y = max(p.y for p in pts), min(p.y for p in pts)
    min_z, max_z = min(p.z for p in pts), max(p.z for p in pts)
    wx = max(p.x for p in pts) - min(p.x for p in pts)
    hz = max_z - min_z
    front_y = max_y if abs(max_y) > abs(min_y) else min_y
    sign_y = 1.0 if front_y >= 0 else -1.0

    wisps = []
    for side, col_hex, tag in ((-1, color_L, "L"), (1, color_R, "R")):
        nm = f"{prefix}_{tag}"
        mat = make_emissive_mat(f"Mat_{nm}", col_hex, strength=24.0, alpha=0.84)
        cd = bpy.data.curves.new(f"Curve_{nm}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = bevel
        cd.bevel_resolution = 3
        sp_c = cd.splines.new("POLY")
        n = 6
        sp_c.points.add(n - 1)
        for j in range(n):
            u = j / (n - 1)
            ox = side * (0.028 * u + 0.020 * math.sin(u * 4.5))
            oy = sign_y * (0.018 + 0.026 * u)
            oz = u * height
            sp_c.points[j].co = (ox, oy, oz, 1.0)
            sp_c.points[j].radius = (math.sin(u * math.pi) ** 0.7) * (1.0 - 0.62 * u)
        ob = bpy.data.objects.new(nm, cd)
        ob.visible_shadow = False
        ob.data.materials.append(mat)
        col.objects.link(ob)
        ob.parent = head
        ob.location = Vector((cx + side * wx * 0.145, front_y + sign_y * 0.015, min_z + hz * 0.56))
        wisps.append((ob, side))
    return wisps


def animate_eye_wisps(wisps, f: int, visible: bool = True, scale_mult: float = 1.0):
    for ob, side in wisps:
        ob.hide_render = not visible
        if visible:
            sc_z = scale_mult * (0.85 + 0.34 * math.sin(f * 0.52 + side * 1.4))
            ob.scale = (scale_mult, scale_mult, sc_z)
            ob.rotation_euler = Euler((0, math.radians(6.5 * math.sin(f * 0.42 + side)), 0), "XYZ")


def make_overclock_trail(col, name: str = "OverclockTrail", color_hex: str = "#26ecff", n_needles: int = 10):
    """Sleek tapered supersonic energy needles + twin Mach rings trailing behind Brian during Overclock!"""
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)
    mat_n = make_emissive_mat(f"Mat_{name}_Needle", color_hex, strength=20.0, alpha=0.78)
    mat_r = make_emissive_mat(f"Mat_{name}_Ring", color_hex, strength=14.0, alpha=0.35)
    for idx, (ox, rad) in enumerate(((-0.25, 0.55), (-0.75, 0.72))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad, minor_radius=0.012, major_segments=48, minor_segments=8,
            location=(ox, 0, 0.92), rotation=(0, math.radians(90), 0),
        )
        rg = bpy.context.active_object
        rg.name = f"{name}_Ring_{idx}"
        rg.visible_shadow = False
        rg.data.materials.append(mat_r)
        for c in list(rg.users_collection):
            c.objects.unlink(rg)
        col.objects.link(rg)
        rg.parent = root
    rng = random.Random(505)
    for i in range(n_needles):
        ang = i * (2.0 * math.pi / n_needles) + rng.uniform(-0.15, 0.15)
        rad = rng.uniform(0.26, 0.62)
        length = rng.uniform(1.1, 2.3)
        cd = bpy.data.curves.new(f"{name}_Nd_{i}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.010
        cd.bevel_resolution = 2
        sp_c = cd.splines.new("POLY")
        sp_c.points.add(2)
        py, pz = math.cos(ang) * rad, 0.92 + math.sin(ang) * rad * 0.85
        sp_c.points[0].co = (-0.05, py * 0.7, pz, 1.0); sp_c.points[0].radius = 0.25
        sp_c.points[1].co = (-length * 0.35, py, pz, 1.0); sp_c.points[1].radius = 1.0
        sp_c.points[2].co = (-length, py * 1.12, pz, 1.0); sp_c.points[2].radius = 0.0
        ob = bpy.data.objects.new(f"{name}_Needle_{i}", cd)
        ob.visible_shadow = False
        ob.data.materials.append(mat_n)
        col.objects.link(ob)
        ob.parent = root
    return root


def make_electric_shock_fx(col, name: str = "ElectricShock", n_bolts: int = 10):
    """Jagged glowing electric shock bolts around Brian (Block 2 wall push-up ZAP!)."""
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)
    mat_y = make_emissive_mat(f"Mat_{name}_Gold", "#ffdf38", strength=26.0, alpha=0.92)
    mat_c = make_emissive_mat(f"Mat_{name}_Cyan", "#34f0ff", strength=22.0, alpha=0.88)
    rng = random.Random(909)
    bolts = []
    for i in range(n_bolts):
        cd = bpy.data.curves.new(f"{name}_B_{i}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.012
        cd.bevel_resolution = 2
        sp_c = cd.splines.new("POLY")
        n_pts = 7
        sp_c.points.add(n_pts - 1)
        ang = i * (2.0 * math.pi / n_bolts)
        for j in range(n_pts):
            u = j / (n_pts - 1)
            r = 0.28 + 0.22 * math.sin(u * math.pi) + rng.uniform(-0.08, 0.08)
            a = ang + rng.uniform(-0.35, 0.35)
            z = 0.25 + u * 1.35
            sp_c.points[j].co = (math.cos(a) * r, math.sin(a) * r, z, 1.0)
            sp_c.points[j].radius = math.sin(u * math.pi)
        ob = bpy.data.objects.new(f"{name}_Bolt_{i}", cd)
        ob.visible_shadow = False
        ob.data.materials.append(mat_y if i % 2 == 0 else mat_c)
        col.objects.link(ob)
        ob.parent = root
        bolts.append(ob)
    return root, bolts


def set_cam(cam, loc, target, lens: float = 45.0, dof_fstop: float = 3.0,
            roll_deg: float = 0.0, shake_amp: float = 0.0, f: int = 1):
    lv = Vector(loc)
    tv = Vector(target)
    if shake_amp > 0:
        sx = math.sin(f * 2.9) * shake_amp
        sy = math.cos(f * 3.7) * shake_amp * 0.65
        sz = math.sin(f * 4.3) * shake_amp
        lv += Vector((sx, sy, sz))
        tv += Vector((sx * 0.45, sy * 0.45, sz * 0.45))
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


def set_comp_fx(comp: dict, disp: float = 0.004, bloom_str: float = 0.46):
    if not comp:
        return
    if "lens" in comp and "Dispersion" in comp["lens"].inputs:
        comp["lens"].inputs["Dispersion"].default_value = disp
    if "glare" in comp and "Strength" in comp["glare"].inputs:
        comp["glare"].inputs["Strength"].default_value = bloom_str


def set_visibility_tree(root_obj, visible: bool):
    root_obj.hide_render = not visible
    for ch in root_obj.children_recursive:
        ch.hide_render = not visible


def hide_baked_extras_in_set(keep_far_from=None, min_dist: float = 4.0):
    """Hide baked secondary students inside sets when they intrude on hero camera/action lanes."""
    for ob in list(bpy.data.objects):
        if ob.name.startswith("Char_student_") or ob.name.startswith("Char_coach_"):
            if keep_far_from is None:
                set_visibility_tree(ob, False)
            else:
                if (ob.location - Vector(keep_far_from)).length < min_dist:
                    set_visibility_tree(ob, False)


def angle_to_target(origin_xy, target_xy) -> float:
    """Exact canonical Roblox rot_z_deg so character's front (-Y at rot_z=0) faces target_xy."""
    dx = target_xy[0] - origin_xy[0]
    dy = target_xy[1] - origin_xy[1]
    if abs(dx) < 1e-5 and abs(dy) < 1e-5:
        return 0.0
    return math.degrees(math.atan2(dx, -dy))


def face_toward(char: dict, target_xy, offset_deg: float = 0.0) -> float:
    """Turn character's body cleanly toward target_xy (NEVER accidental camera-staring!)."""
    loc = char["world"].location
    ang = angle_to_target((loc.x, loc.y), target_xy) + offset_deg
    char["world"].rotation_euler = Euler((0.0, 0.0, math.radians(ang)), "XYZ")
    return ang


def look_at_head(char: dict, target_xyz, max_yaw: float = 34.0, max_pitch: float = 20.0,
                 add_pitch: float = 0.0, add_roll: float = 0.0):
    """Turn character's head (yaw + pitch) naturally toward a 3D eye-height or HUD center."""
    loc = char["world"].location
    body_deg = math.degrees(char["world"].rotation_euler.z)
    tgt_deg = angle_to_target((loc.x, loc.y), (target_xyz[0], target_xyz[1]))
    diff = ((tgt_deg - body_deg + 180.0) % 360.0) - 180.0
    yaw = max(-max_yaw, min(max_yaw, diff))
    horiz = max(0.25, math.hypot(target_xyz[0] - loc.x, target_xyz[1] - loc.y))
    eye_z = loc.z + 1.48
    dz = target_xyz[2] - eye_z
    # Positive head X rotation pitches head DOWN in canonical Roblox rig; negative pitches UP!
    pitch = max(-max_pitch, min(max_pitch, -math.degrees(math.atan2(dz, horiz)))) + add_pitch
    cc.pose_joint(char, "head", (pitch, add_roll, yaw))


def pose_idle_alive(char: dict, f: int, seed: float = 0.0, mood: str = "neutral", talking: bool = False):
    """Natural upright anime breathing, subtle posture & expressive dialogue gestures (never over-tilted!)."""
    t = f / 30.0 + seed
    breath = math.sin(t * 2.4)
    sway = math.sin(t * 1.15)
    if mood == "scared":
        cc.pose_joint(char, "lean", (-3.0 + 0.9 * breath, 0.0, 1.0 * sway))
        cc.pose_joint(char, "shoulder_L", (-22.0, -14.0, 8.0))
        cc.pose_joint(char, "shoulder_R", (-22.0, 14.0, -8.0))
        cc.pose_joint(char, "fore_L", (-32.0, 0.0, 0.0))
        cc.pose_joint(char, "fore_R", (-32.0, 0.0, 0.0))
    elif mood == "cocky":
        cc.pose_joint(char, "lean", (-1.0 + 0.7 * breath, 0.0, -1.5 + 1.0 * sway))
        cc.pose_joint(char, "shoulder_L", (4.0, -12.0, 0.0))
        cc.pose_joint(char, "fore_L", (-14.0, 0.0, 0.0))
        if talking:
            g = math.sin(t * 6.5) * 12.0
            cc.pose_joint(char, "shoulder_R", (-40.0 + g, 14.0, -6.0))
            cc.pose_joint(char, "fore_R", (-28.0 - g * 0.4, 0.0, 0.0))
        else:
            cc.pose_joint(char, "shoulder_R", (4.0, 12.0, 0.0))
            cc.pose_joint(char, "fore_R", (-14.0, 0.0, 0.0))
    elif mood == "excited":
        cc.pose_joint(char, "lean", (2.5 + 1.0 * breath, 0.0, 1.2 * sway))
        g = math.sin(t * 7.2) * (16.0 if talking else 5.0)
        cc.pose_joint(char, "shoulder_L", (-26.0 - g * 0.5, -12.0, 0.0))
        cc.pose_joint(char, "fore_L", (-38.0, 0.0, 0.0))
        cc.pose_joint(char, "shoulder_R", (-34.0 + g, 12.0, 0.0))
        cc.pose_joint(char, "fore_R", (-42.0, 0.0, 0.0))
    elif mood == "sad":
        cc.pose_joint(char, "lean", (3.2 + 0.7 * breath, 0.0, 0.6 * sway))
        cc.pose_joint(char, "shoulder_L", (3.0, -7.0, 0.0))
        cc.pose_joint(char, "shoulder_R", (3.0, 7.0, 0.0))
        cc.pose_joint(char, "fore_L", (-10.0, 0.0, 0.0))
        cc.pose_joint(char, "fore_R", (-10.0, 0.0, 0.0))
    else:
        cc.pose_joint(char, "lean", (0.6 + 0.7 * breath, 0.0, 0.8 * sway))
        if talking:
            g = math.sin(t * 6.0) * 12.0
            cc.pose_joint(char, "shoulder_L", (-14.0 - g * 0.35, -10.0, 0.0))
            cc.pose_joint(char, "fore_L", (-24.0, 0.0, 0.0))
            cc.pose_joint(char, "shoulder_R", (-32.0 + g, 12.0, 0.0))
            cc.pose_joint(char, "fore_R", (-34.0 - g * 0.35, 0.0, 0.0))
        else:
            cc.pose_joint(char, "shoulder_L", (1.5 * breath, -7.0, 0.0))
            cc.pose_joint(char, "shoulder_R", (-1.5 * breath, 7.0, 0.0))
            cc.pose_joint(char, "fore_L", (-10.0, 0.0, 0.0))
            cc.pose_joint(char, "fore_R", (-10.0, 0.0, 0.0))


def pose_walk_cycle(char: dict, phase: float, stride: float = 22.0, arm: float = 20.0):
    s = math.sin(phase)
    c = math.cos(phase)
    cc.pose_joint(char, "lean", (3.0 + 0.9 * abs(c), 0.0, -1.4 * s))
    cc.pose_joint(char, "hip_L", (stride * s, 0.0, 0.0))
    cc.pose_joint(char, "knee_L", (max(0.0, -stride * s * 0.85) + 4.0, 0.0, 0.0))
    cc.pose_joint(char, "hip_R", (-stride * s, 0.0, 0.0))
    cc.pose_joint(char, "knee_R", (max(0.0, stride * s * 0.85) + 4.0, 0.0, 0.0))
    cc.pose_joint(char, "shoulder_L", (-arm * s, -8.0, 0.0))
    cc.pose_joint(char, "fore_L", (-18.0 - 8.0 * max(0.0, s), 0.0, 0.0))
    cc.pose_joint(char, "shoulder_R", (arm * s, 8.0, 0.0))
    cc.pose_joint(char, "fore_R", (-18.0 - 8.0 * max(0.0, -s), 0.0, 0.0))


def pose_bike_rider(char: dict, bike_obj, bike_loc, bike_rot_z_deg: float, pedal_phase: float,
                    standing: bool = False, look_yaw_deg: float = 0.0, look_pitch_deg: float = -6.0):
    """Mathematically lock a canonical character onto `prop_bicycle` (scale=1.12).
    - `prop_bicycle` local front is +X; saddle top is (-0.30, 0, 1.04), grips at (+0.39, +-0.26, 1.09).
    - `standing=False`: cleanly seated ON the saddle with hands gripping handlebars and feet pedaling.
    - `standing=True`: dynamic anime out-of-the-saddle sprint pedaling with hip sway & powerful leg pumps!
    """
    bx, by, bz = bike_loc
    rad = math.radians(bike_rot_z_deg)
    fwd_x, fwd_y = math.cos(rad), math.sin(rad)
    right_x, right_y = math.sin(rad), -math.cos(rad)

    if bike_obj is not None:
        bike_obj.location = Vector((bx, by, bz))
        tilt = math.radians(4.5 * math.sin(pedal_phase)) if standing else math.radians(1.5 * math.sin(pedal_phase))
        bike_obj.rotation_euler = Euler((tilt, 0.0, rad), "XYZ")

    s = math.sin(pedal_phase)
    c = math.cos(pedal_phase)
    if standing:
        # Standing-pedaling forward cleanly ABOVE saddle with energetic anime side-to-side bike sway!
        fwd_off = -0.20
        z_off = 0.44 + 0.05 * abs(s)
        sway_off = 0.042 * s
        lean_x = 32.0 + 3.0 * abs(c)
        hip_l = -40.0 - 22.0 * s
        knee_l = 42.0 + 24.0 * s
        hip_r = -40.0 + 22.0 * s
        knee_r = 42.0 - 24.0 * s
        sh_x = -62.0
        fore_x = -10.0
    else:
        # Cleanly seated FLUSH ON TOP of saddle (-0.34 along bike local +X, Z=1.067)
        fwd_off = -0.34
        z_off = 0.34
        sway_off = 0.0
        lean_x = 24.0
        hip_l = -54.0 - 18.0 * s
        knee_l = 56.0 + 20.0 * s
        hip_r = -54.0 + 18.0 * s
        knee_r = 56.0 - 20.0 * s
        sh_x = -66.0
        fore_x = -12.0

    cx = bx + fwd_x * fwd_off + right_x * sway_off
    cy = by + fwd_y * fwd_off + right_y * sway_off
    cz = bz + z_off
    char["world"].location = Vector((cx, cy, cz))
    # Character front is -Y at rot_z=0, so facing bike +X means rot_z = bike_rot_z + 90 deg!
    char["world"].rotation_euler = Euler((0.0, 0.0, math.radians(bike_rot_z_deg + 90.0)), "XYZ")

    reset_pose(char)
    cc.pose_joint(char, "lean", (lean_x, 0.0, -4.0 * s if standing else 0.0))
    cc.pose_joint(char, "hip_L", (hip_l, 0.0, 6.0))
    cc.pose_joint(char, "knee_L", (max(8.0, knee_l), 0.0, 0.0))
    cc.pose_joint(char, "hip_R", (hip_r, 0.0, -6.0))
    cc.pose_joint(char, "knee_R", (max(8.0, knee_r), 0.0, 0.0))
    cc.pose_joint(char, "shoulder_L", (sh_x, -14.0, 8.0))
    cc.pose_joint(char, "fore_L", (fore_x, 0.0, 0.0))
    cc.pose_joint(char, "shoulder_R", (sh_x, 14.0, -8.0))
    cc.pose_joint(char, "fore_R", (fore_x, 0.0, 0.0))
    cc.pose_joint(char, "head", (look_pitch_deg - lean_x * 0.45, 0.0, look_yaw_deg))


def load_school_bus_hero(location=(0.0, 0.0, 0.0), rot_z_deg: float = 0.0):
    """Append the permanent film-grade realistic yellow American School Bus (`school_bus_hero.blend`).
    Returns (bus_root, wheels_list) for smooth driving and spinning tires!
    """
    blend_p = STUDIO_ROOT / "assets" / "props" / "school_bus_hero.blend"
    append_collection(blend_p, "SchoolBus_Hero")
    root = bpy.data.objects.get("SchoolBus_Hero_Root")
    if root:
        root.location = Vector(location)
        root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    # Fix driver facing forward (+X = rot_z +90 deg)
    drv = bpy.data.objects.get("Char_coach_miller")
    if drv:
        drv.rotation_euler = Euler((0.0, 0.0, math.radians(90.0)), "XYZ")
    wheels = [bpy.data.objects.get(nm) for nm in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR")]
    wheels = [w for w in wheels if w is not None]
    return root, wheels


def spin_bus_wheels(wheels: list, distance_traveled: float, wheel_radius: float = 0.50):
    ang = distance_traveled / max(0.1, wheel_radius)
    for w in wheels:
        w.rotation_euler = Euler((0.0, ang, 0.0), "XYZ")


def setup_eevee_or_cycles(engine: str = "EEVEE", width: int = 1920, height: int = 1080,
                          samples: int = 24, exposure: float = 0.06, motion_blur: bool = True):
    """Configure RTX 4060 render engine cleanly (allowing custom EEVEE sample count without 32 clamp)."""
    ed.setup_render_gpu(
        engine="BLENDER_EEVEE" if engine == "EEVEE" else "CYCLES",
        width=width, height=height, samples=samples, exposure=exposure,
        look="AgX - Punchy", motion_blur=motion_blur, shutter=0.45,
    )
    sc = bpy.context.scene
    if engine == "EEVEE":
        sc.eevee.taa_render_samples = samples
    else:
        sc.cycles.adaptive_threshold = 0.035
