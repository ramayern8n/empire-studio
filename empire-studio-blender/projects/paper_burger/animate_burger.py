"""paper_burger — Brian bites a PAPER burger, then pulls the real one out of the MEGA BURGER poster.
Empire Cinema 2.5 · Blender 5.2 · 300 frames @ 30 fps (10.0 s) 1080x1920, followed by the 3.47 s real clip.

Modes (arguments after `--`):
  --mode board   12 key frames  (GPU Cycles OptiX 540x960)       -> board/b_XX_fNNN.png
  --mode render  full sequence  (GPU Cycles OptiX 1080x1920)     -> frames/frame_NNNN.png
  --cpu          CPU-only debug render (no GPU at all, 270x480, 14 spp) -> board_cpu/ or frames_cpu/
  --frames 20,80 render only these frames          --start N --end M   frame range for --mode render

Shots (0-based index i = frame-1):
  S1 0-39 wide bite · S2 40-63 chew close-up · S3 64-82 bitten card (paper edge) · S4 83-105 eyes slide to poster
  S5 106-123 poster insert · S6 124-139 walk · S7 140-167 pull the burger out · S8 168-182 giant burger flies
  S9 183-224 wide, pats the bun · S10 225-299 held smug close-up with bun nudge
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT = STUDIO / "projects" / "paper_burger"
TEX = PROJECT / "textures"
sys.path.insert(0, str(STUDIO / "scripts"))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

TOTAL = 300
BOARD_FRAMES = [8, 22, 48, 72, 94, 112, 132, 152, 172, 196, 236, 268]
LAYOUT = json.loads((TEX / "layout.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- layout constants
BRIAN_START = Vector((0.90, 1.55, 0.0))
BRIAN_POSTER = Vector((3.05, 2.40, 0.0))
BRIAN_FINAL = Vector((0.95, 1.50, 0.0))
BURGER_REST = Vector((1.95, 1.15, 0.0))
BURGER_SCALE = 1.3
POSTER_X, WALL_Y, POSTER_CZ = 3.3, 3.0, 1.72

# ---------------------------------------------------------------- math helpers
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerpv(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def seg(i, a, b):
    """0..1 progress of i inside [a, b] (clamped)."""
    return smooth((i - a) / max(1e-6, (b - a)))


def keys(i, ks):
    """Piecewise smoothstep through [(frame, value-or-tuple), ...]."""
    if i <= ks[0][0]:
        return ks[0][1]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if i <= f1:
            t = smooth((i - f0) / max(1e-6, (f1 - f0)))
            if isinstance(v0, (tuple, list)):
                return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
            return lerp(v0, v1, t)
    return ks[-1][1]


# ---------------------------------------------------------------- arm poses (L/R mirrored, see probe_arms.py)
def arm_pose(sx, fx, sz):
    return {"shoulder_L": (sx, 0, -sz), "fore_L": (fx, 0, 0), "shoulder_R": (sx, 0, sz), "fore_R": (fx, 0, 0)}


POSE_HOLD = arm_pose(-20, -90, 36)
POSE_MOUTH = arm_pose(-60, -90, 36)
POSE_SHOW = arm_pose(-50, -70, 36)
POSE_RELAX = {"shoulder_L": (-6, 0, -6), "fore_L": (-12, 0, 0), "shoulder_R": (6, 0, 6), "fore_R": (-12, 0, 0)}
POSE_REACH = {"shoulder_L": (-95, 0, -14), "fore_L": (-6, 0, 0), "shoulder_R": (-95, 0, 14), "fore_R": (-6, 0, 0)}
POSE_PANIC = {"shoulder_L": (-48, 0, -78), "fore_L": (-24, 0, 0), "shoulder_R": (-52, 0, 74), "fore_R": (-20, 0, 0)}
POSE_PAT_A = {"shoulder_L": (-8, 0, -8), "fore_L": (-14, 0, 0), "shoulder_R": (-52, 0, -4), "fore_R": (-8, 0, 0)}
POSE_PAT_B = {"shoulder_L": (-8, 0, -8), "fore_L": (-14, 0, 0), "shoulder_R": (-52, 0, -4), "fore_R": (-28, 0, 0)}


def blend_pose(a, b, t):
    return {k: lerpv(a[k], b[k], t) for k in a}


# ---------------------------------------------------------------- scene setup
def make_image_obj(col, name, img_path, width_m, loc, alpha=True, emission=0.0):
    img = bpy.data.images.load(str(img_path), check_existing=True)
    aspect = img.size[1] / img.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    ob.scale = (width_m, width_m * aspect, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mat = bpy.data.materials.new(name + "_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.55
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.25
        b.inputs["Coat Roughness"].default_value = 0.25
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def make_plain_obj(col, name, size_xz, loc, color, rough=0.85):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    ob.scale = (size_xz[0], size_xz[1], 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mat = bpy.data.materials.new(name + "_Mat")
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def polish_burger(root):
    for o in root.children_recursive:
        if o.type != "MESH":
            continue
        nm = o.name.lower()
        smooth_ok = not nm.startswith(("pick", "flag", "cheese"))
        for p in o.data.polygons:
            p.use_smooth = smooth_ok
        for m in o.data.materials:
            if not (m and m.use_nodes):
                continue
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:
                continue
            mn = m.name.lower()
            if any(k in mn for k in ("tomato", "lettuce", "cheddar")):
                b.inputs["Roughness"].default_value = 0.22
                if "Coat Weight" in b.inputs:
                    b.inputs["Coat Weight"].default_value = 0.6
                    b.inputs["Coat Roughness"].default_value = 0.12
            if "bun" in mn:
                b.inputs["Roughness"].default_value = 0.34
                if "Coat Weight" in b.inputs:
                    b.inputs["Coat Weight"].default_value = 0.35
                    b.inputs["Coat Roughness"].default_value = 0.25


def setup_scene():
    bpy.ops.wm.open_mainfile(filepath=str(ed.SETS_DIR / "burger_stand.blend"))
    col = bpy.data.collections.new("Actors_PaperBurger")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident", location=tuple(BRIAN_START), rot_z_deg=0.0)
    cc.enable_hair_motion(brian)
    bpy.context.view_layer.update()
    # mouth anchor in head-local space (measured with probe_brian.py: face front at y=-0.19, mouth near z=1.30)
    mouth_local = brian["head"].matrix_world.inverted() @ (BRIAN_START + Vector((0.0, -0.195, 1.285)))

    card_whole = make_image_obj(col, "Card_Whole", TEX / "card_whole.png", 0.30, (0, 0, 0))
    card_bitten = make_image_obj(col, "Card_Bitten", TEX / "card_bitten.png", 0.30, (0, 0, 0))
    wrapper = make_plain_obj(col, "Card_Wrapper", (0.34, 0.26), (0, 0, 0), (0.96, 0.96, 0.94))
    strip = sp.load_prop("prop_paper_strip", col, location=(0, 0, -9), scale=1.0, instance_name="Mouth_PaperStrip")

    giant = sp.load_prop("prop_burger_giant", col, location=(0, 0, -20), scale=BURGER_SCALE, instance_name="Giant_Burger")
    polish_burger(giant)

    rng = random.Random(77)
    crumbs = []
    for k in range(18):
        bpy.ops.mesh.primitive_cube_add(size=0.045, location=(0, 0, -30))
        c = bpy.context.active_object
        c.name = f"Crumb_{k}"
        m = bpy.data.materials.new(f"Crumb_{k}_Mat")
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = rng.choice([(0.93, 0.62, 0.24, 1), (0.98, 0.9, 0.68, 1), (0.36, 0.72, 0.14, 1)])
        c.data.materials.append(m)
        for cc_ in list(c.users_collection):
            cc_.objects.unlink(c)
        col.objects.link(c)
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(1.0, 2.6)
        crumbs.append((c, Vector((math.cos(ang) * spd, math.sin(ang) * spd - 0.6, rng.uniform(1.8, 3.4))), (rng.uniform(-400, 400),) * 3))
    bits = []
    for k in range(7):
        b_ = make_plain_obj(col, f"PaperBit_{k}", (0.05, 0.035), (0, 0, -30), (0.97, 0.97, 0.95))
        ang = rng.uniform(-0.8, 0.8)
        bits.append((b_, Vector((math.sin(ang) * 0.9, -rng.uniform(0.5, 1.2), rng.uniform(0.3, 1.0)))))

    poster_mat = bpy.data.materials["Poster_Mat"]
    poster_tex = poster_mat.node_tree.nodes["ImgTex"]
    img_full = bpy.data.images.load(str(TEX / "poster_full.png"), check_existing=True)
    img_hole = bpy.data.images.load(str(TEX / "poster_hole.png"), check_existing=True)

    cam = ed.create_camera("Cam_Main", (0, -4, 1.5), (0.9, 1.5, 1.4), lens=34.0, dof_fstop=4.0, dof_dist=5.0)
    return {
        "cam": cam, "brian": brian, "mouth_local": mouth_local,
        "card_whole": card_whole, "card_bitten": card_bitten, "wrapper": wrapper, "strip": strip,
        "giant": giant, "crumbs": crumbs, "bits": bits,
        "cutout": bpy.data.objects["Poster_BurgerCutout"], "poster_tex": poster_tex, "img_full": img_full, "img_hole": img_hole,
        "last_face": None, "last_poster": None,
    }


# ---------------------------------------------------------------- shot logic
def shot_of(i):
    edges = [0, 40, 64, 83, 106, 124, 140, 168, 183, 225, 300]
    for n, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        if a <= i < b:
            return n
    return 10


def aim(cam, loc, tgt, lens, fstop, focus=None):
    cam.location = Vector(loc)
    d = Vector(tgt) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = max(0.4, focus if focus else d.length)


def set_face(h, expr):
    if h["last_face"] != expr:
        cc.set_canonical_face(h["brian"], expr)
        h["last_face"] = expr


def walk_pose(b, phase, amp):
    s = math.sin(phase)
    cc.pose_joint(b, "hip_L", (s * 28 * amp, 0, 0))
    cc.pose_joint(b, "hip_R", (-s * 28 * amp, 0, 0))
    cc.pose_joint(b, "knee_L", (max(0, -s) * 34 * amp, 0, 0))
    cc.pose_joint(b, "knee_R", (max(0, s) * 34 * amp, 0, 0))
    cc.pose_joint(b, "upper", (0, 0, s * 4 * amp))


def burger_state(i):
    """(location, rot_deg, scale_xyz, visible) for the giant burger at 0-based frame i."""
    if i < 158:
        return (0, 0, -20), (0, 0, 0), (1, 1, 1), False
    keysL = [(158, (3.30, 2.80, 1.45)), (168, (3.05, 1.95, 1.0)), (174, (2.45, 1.30, 0.85)), (179, (2.04, 1.05, 0.02)),
             (185, (1.97, 1.10, 0.42)), (191, (1.95, 1.15, 0.0)), (196, (1.95, 1.15, 0.11)), (201, (1.95, 1.15, 0.0))]
    keysR = [(158, (0.0, 0.0, 0.0)), (168, (-130.0, 0.0, 0.0)), (174, (-260.0, 0.0, 0.0)), (179, (-330.0, 0.0, 0.0)),
             (185, (-352.0, 0.0, 0.0)), (191, (-360.0, 0.0, 0.0)), (201, (-360.0, 0.0, 0.0))]
    keysS = [(158, 0.62), (170, 1.0), (179, 1.15), (190, BURGER_SCALE * 0.92), (195, BURGER_SCALE * 1.0), (201, BURGER_SCALE)]
    loc = keys(i, keysL)
    rot = keys(i, keysR)
    sc = keys(i, keysS)
    sx = sy = sc
    sz = sc
    if 189 <= i <= 193:   # squash on the second landing
        k = 1.0 - abs(i - 191) / 3.0
        sz = sc * (1.0 - 0.14 * k)
        sx = sy = sc * (1.0 + 0.06 * k)
    # nudge at the end (Brian gets pushed)
    nudge = 0.0
    if 262 <= i <= 275:
        nudge = math.sin(smooth((i - 262) / 13.0) * math.pi) * 0.12
    if i >= 201:
        loc = (BURGER_REST.x - nudge, BURGER_REST.y, 0.0)
        sz = sc * (1.0 - 0.05 * (nudge / 0.12))
        sx = sy = sc * (1.0 + 0.03 * (nudge / 0.12))
        rot = (-360.0, 0.0, 0.0)
    return loc, rot, (sx, sy, sz), True


def apply_frame(h, f):
    i = f - 1
    sh = shot_of(i)
    b = h["brian"]
    cam = h["cam"]
    scene = bpy.context.scene

    # ---- reset joints
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(b, j, (0, 0, 0))

    # ---- Brian placement
    pos = BRIAN_START.copy()
    rz = 0.0
    arms = POSE_HOLD
    head = (0.0, 0.0, 0.0)
    walk_amp = 0.0
    walk_phase = 0.0
    face = "confident"
    card_mode = "none"          # whole | bitten | none
    card_tilt = 0.0
    strip_mode = "off"          # hang | fall | ground | off

    if i < 124:
        pos = BRIAN_START.copy()
        rz = 0.0
        if i < 40:                                                  # S1: raise, bite, chew
            t_raise = seg(i, 4, 18)
            arms = blend_pose(POSE_HOLD, POSE_MOUTH, t_raise)
            bite = seg(i, 17, 21) - seg(i, 22, 30)                    # head lunges at the card then back
            head = (10.0 * bite, 0, 0)
            if i >= 22:
                head = (head[0] + 2.5 * math.sin(i * 1.3), 0, 0)
            arms = blend_pose(arms, POSE_HOLD, seg(i, 24, 38))
            face = "confident" if i < 19 else "doneStare"
            card_mode = "whole" if i < 21 else "bitten"
            card_tilt = -12.0 * t_raise * (1 - seg(i, 24, 38))
            strip_mode = "hang" if i >= 33 else "off"
        elif i < 64:                                                  # S2: chew, strip hangs
            arms = POSE_HOLD
            head = (3.0 * math.sin(i * 1.2), 0, 0)
            face = "doneStare"
            card_mode = "bitten"
            strip_mode = "hang"
        elif i < 83:                                                  # S3: show the bitten card
            arms = blend_pose(POSE_HOLD, POSE_SHOW, seg(i, 64, 72))
            face = "deadpanFlat"
            card_mode = "bitten"
            strip_mode = "hang"
        else:                                                         # S4: eyes slide to the poster, smirk grows
            arms = blend_pose(POSE_SHOW, POSE_HOLD, seg(i, 83, 90))
            turn = seg(i, 86, 98)
            head = (0, 0, -28.0 * turn)
            face = "deadpanFlat" if i < 90 else ("skeptical" if i < 98 else "smug")
            card_mode = "bitten"
            strip_mode = "hang"
    elif i < 140:                                                     # S6: walk to the poster
        t = seg(i, 124, 139)
        pos = Vector(lerpv(tuple(BRIAN_START), (2.75, 2.05, 0.0), t))
        rz = keys(i, [(124, 0.0), (129, 90.0), (135, 90.0), (139, 110.0)])
        walk_amp = 1.0
        walk_phase = i * 0.62
        arms = blend_pose(POSE_HOLD, POSE_RELAX, seg(i, 124, 134))
        face = "playful"
        card_mode = "bitten" if i < 130 else "none"
        strip_mode = "fall" if i < 134 else "ground"
    elif i < 168:                                                     # S7: grab and pull
        pos = Vector(lerpv((2.75, 2.05, 0.0), tuple(BRIAN_POSTER), seg(i, 140, 148)))
        rz = keys(i, [(140, 110.0), (148, 180.0)])
        walk_amp = 1.0 - seg(i, 142, 149)
        walk_phase = i * 0.62
        reach = seg(i, 146, 153)
        arms = blend_pose(POSE_RELAX, POSE_REACH, reach)
        if i >= 156:
            arms = blend_pose(POSE_REACH, POSE_PANIC, seg(i, 156, 164))
        face = "smug" if i < 154 else ("smugTongue" if i < 160 else "hypedPog")
        strip_mode = "ground"
        pos = pos + Vector((0.0, -0.20 * seg(i, 154, 166), 0.0))
        rz = rz if i < 156 else lerp(180.0, 150.0, seg(i, 156, 168))
    elif i < 183:                                                     # S8: stumble to the left, arms out
        t = seg(i, 168, 183)
        pos = Vector(lerpv((BRIAN_POSTER.x, BRIAN_POSTER.y - 0.2, 0.0), (1.55, 1.75, 0.0), t))
        rz = keys(i, [(168, 150.0), (183, 60.0)])
        walk_amp = 0.9
        walk_phase = i * 0.7
        arms = POSE_PANIC
        face = "hypedPog"
        strip_mode = "ground"
    elif i < 225:                                                     # S9: pats the bun
        t = seg(i, 183, 205)
        pos = Vector(lerpv((1.55, 1.75, 0.0), tuple(BRIAN_FINAL), t))
        rz = keys(i, [(183, 60.0), (205, 52.0)])
        walk_amp = 0.8 * (1 - seg(i, 196, 206))
        walk_phase = i * 0.55
        pat = 0.5 + 0.5 * math.sin((i - 208) * 0.55)
        arms = blend_pose(POSE_PANIC, POSE_RELAX, seg(i, 183, 197))
        if i >= 205:
            arms = blend_pose(POSE_PAT_A, POSE_PAT_B, pat) if i < 222 else blend_pose(POSE_PAT_B, POSE_RELAX, seg(i, 222, 225))
        face = "hypedPog" if i < 196 else "smug"
        strip_mode = "ground"
    else:                                                             # S10: held smug close-up
        nudge = 0.0
        if 262 <= i <= 275:
            nudge = math.sin(smooth((i - 262) / 13.0) * math.pi)
        pos = Vector((BRIAN_FINAL.x - 0.09 * nudge, BRIAN_FINAL.y, 0.0))
        rz = 52.0
        arms = POSE_RELAX
        head = (-4.0 * nudge, 0, 10.0 * nudge)
        face = "laugh" if 263 <= i <= 269 else "smug"
        strip_mode = "ground"

    b["world"].location = pos
    b["world"].rotation_euler = Euler((0, 0, math.radians(rz)), "XYZ")
    for j, r in arms.items():
        cc.pose_joint(b, j, r)
    cc.pose_joint(b, "head", head)
    if walk_amp > 0:
        walk_pose(b, walk_phase, walk_amp)
    set_face(h, face)
    bpy.context.view_layer.update()

    # ---- card, wrapper, strip, bits
    for ob in (h["card_whole"], h["card_bitten"], h["wrapper"]):
        ob.hide_render = True
        ob.hide_viewport = True
    if card_mode != "none":
        hl = cc.get_hand_world_pos(b, "L")
        hr = cc.get_hand_world_pos(b, "R")
        mid = (hl + hr) * 0.5 + Vector((0, 0, 0.035))
        rot = Euler((math.radians(card_tilt), 0, math.radians(rz)), "XYZ")
        off = Vector((0.0, -0.025, 0.0))
        off.rotate(Euler((0, 0, math.radians(rz)), "XYZ"))
        card = h["card_whole"] if card_mode == "whole" else h["card_bitten"]
        card.location = mid + off
        card.rotation_euler = rot
        back = Vector((0.0, 0.008, -0.045))
        back.rotate(rot)
        h["wrapper"].location = mid + off + back
        h["wrapper"].rotation_euler = Euler((math.radians(card_tilt + 6), 0, math.radians(rz)), "XYZ")
        for ob in (card, h["wrapper"]):
            ob.hide_render = False
            ob.hide_viewport = False

    s = h["strip"]
    mouth_w = b["head"].matrix_world @ h["mouth_local"]
    if strip_mode == "hang":
        s.location = mouth_w + Vector((0.035, -0.0, -0.01))
        s.rotation_euler = Euler((0, 0, 0), "XYZ")
        s.scale = (1, 1, 1)
        swing = 6.0 * math.sin(i * 0.45)
        s.rotation_euler = Euler((math.radians(swing), 0, 0), "XYZ")
    elif strip_mode == "fall":
        t = (i - 130) / 4.0
        s.location = Vector((1.45, 1.55, max(0.02, 1.22 - 4.9 * (t * 0.4) ** 2 * 2)))
        s.rotation_euler = Euler((math.radians(20 * t), 0, math.radians(30)), "XYZ")
    elif strip_mode == "ground":
        s.location = Vector((1.5, 1.5, 0.012))
        s.rotation_euler = Euler((math.radians(90), 0, math.radians(32)), "XYZ")
    else:
        s.location = Vector((0, 0, -9))

    # paper bits burst out of the mouth at the bite
    for k, (bit, vel) in enumerate(h["bits"]):
        if 21 <= i <= 34:
            t = (i - 21) / 30.0
            p = mouth_w + vel * t + Vector((0, 0, -4.2 * t * t))
            bit.location = p
            bit.rotation_euler = Euler((t * 9 + k, t * 7, t * 5), "XYZ")
            bit.hide_render = False
        else:
            bit.hide_render = True
            bit.location = Vector((0, 0, -30))

    # ---- poster state + giant burger
    want = "hole" if i >= 156 else "full"
    if h["last_poster"] != want:
        h["poster_tex"].image = h["img_hole"] if want == "hole" else h["img_full"]
        h["last_poster"] = want
    cut = h["cutout"]
    rest = Vector(cut["rest_loc"])
    if i < 148:
        cut.location = rest
        cut.scale = (1, 1, 1)
        cut.hide_render = False
    elif i < 157:
        k = seg(i, 148, 157)
        cut.location = rest + Vector((0, -0.55 * k, 0.04 * k))
        cut.rotation_euler = Euler((math.radians(-14 * k), 0, math.radians(5 * k)), "XYZ")
        cut.scale = (1 + 0.15 * k, 1 + 0.15 * k, 1)
        cut.hide_render = False
    else:
        cut.hide_render = True
    loc, rotd, scl, vis = burger_state(i)
    g = h["giant"]
    g.location = Vector(loc)
    g.rotation_euler = Euler(tuple(math.radians(a) for a in rotd), "XYZ")
    g.scale = scl
    for o in g.children_recursive:
        o.hide_render = not vis
    g.hide_render = not vis

    # crumbs burst on the two landings (179 and 191) and on the bump
    for k, (c, v, spin) in enumerate(h["crumbs"]):
        t0 = 179 if k % 2 == 0 else 191
        t = (i - t0) / 30.0
        if 0 <= t <= 0.7:
            base = Vector((1.97, 1.10, 0.08))
            c.location = base + Vector((v.x * t, v.y * t, v.z * t - 4.9 * t * t)) * (1.0 if k < 12 else 0.5)
            c.location.z = max(0.02, c.location.z)
            c.rotation_euler = Euler((spin[0] * t, spin[1] * t, spin[2] * t), "XYZ")
            c.hide_render = False
        else:
            c.hide_render = True
            c.location = Vector((0, 0, -30))

    # ---- camera per shot
    bx, by = pos.x, pos.y
    if sh == 1:
        t = seg(i, 0, 39)
        aim(cam, lerpv((-0.2, -2.9, 1.45), (0.25, -2.5, 1.45), t), (0.90, 1.55, 1.30), 34, 4.0, 4.6)
    elif sh == 2:
        t = seg(i, 40, 63)
        aim(cam, lerpv((1.20, -0.35, 1.52), (1.10, -0.20, 1.50), t), (0.90, 1.35, 1.36), 50, 3.2)
    elif sh == 3:
        t = seg(i, 64, 82)
        aim(cam, lerpv((0.50, -0.40, 1.10), (0.60, -0.55, 1.12), t), (0.90, 1.35, 1.10), 40, 3.0)
    elif sh == 4:
        t = seg(i, 83, 105)
        aim(cam, lerpv((1.45, -0.30, 1.50), (1.20, 0.05, 1.50), t), (0.90, 1.35, 1.38), 55, 3.2)
    elif sh == 5:
        t = seg(i, 106, 123)
        aim(cam, lerpv((3.30, -0.60, 1.70), (3.30, 0.55, 1.70), t), (3.30, 3.0, 1.70), 38, 4.0)
    elif sh == 6:
        t = seg(i, 124, 139)
        aim(cam, lerpv((0.80, -3.40, 1.25), (2.60, -3.30, 1.25), t), (bx + 0.6, by, 1.15), 34, 4.0)
    elif sh == 7:
        t = seg(i, 140, 167)
        aim(cam, lerpv((2.15, -1.30, 1.55), (2.35, -1.05, 1.50), t), (3.30, 2.90, 1.45), 30, 4.0, 4.4)
    elif sh == 8:
        t = seg(i, 168, 182)
        aim(cam, lerpv((0.30, -2.90, 0.95), (0.55, -2.80, 0.95), t), (2.60, 1.40, 0.80), 28, 4.5)
    elif sh == 9:
        t = seg(i, 183, 224)
        aim(cam, lerpv((0.35, -3.40, 1.30), (0.55, -3.10, 1.28), t), (1.40, 1.45, 0.95), 30, 5.0)
    else:
        t = seg(i, 225, 299)
        aim(cam, lerpv((0.50, -0.65, 1.22), (0.58, -0.50, 1.24), t), (1.32, 1.45, 1.22), 38, 3.5)
    if sh in (2, 3, 4):
        # keep eye-line aim stable on Brian's face while he stands at BRIAN_START
        pass


def configure_render(mode, cpu):
    scene = bpy.context.scene
    if cpu:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 14
        scene.cycles.use_denoising = True
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transparent_max_bounces = 16
        scene.render.resolution_x, scene.render.resolution_y = 270, 480
        scene.render.resolution_percentage = 100
        scene.render.fps = 30
        scene.render.image_settings.file_format = "PNG"
        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = "AgX - Punchy"
        except TypeError:
            pass
        return
    if mode == "board":
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=0.04, look="AgX - Punchy", motion_blur=False)
        scene.cycles.adaptive_threshold = 0.045
    else:
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=24, exposure=0.04, look="AgX - Punchy", motion_blur=True, shutter=0.5)
        scene.cycles.adaptive_threshold = 0.04
        ed.setup_cinema_compositor(bloom_threshold=1.2, bloom_strength=0.3, bloom_size=0.6, chroma_disp=0.002)
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 48


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--cpu", action="store_true", help="CPU-only debug render, never touches the GPU")
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL)
    a = ap.parse_args(argv)

    h = setup_scene()
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, TOTAL
    configure_render(a.mode, a.cpu)

    if a.frames:
        frames = [int(x) for x in a.frames.split(",") if x.strip()]
    elif a.mode == "board":
        frames = BOARD_FRAMES
    else:
        frames = list(range(a.start, a.end + 1))

    out_dir = PROJECT / (("board" if a.mode == "board" else "frames") + ("_cpu" if a.cpu else ""))
    out_dir.mkdir(parents=True, exist_ok=True)

    mb_objs = [h["brian"]["world"], h["giant"], h["cutout"]] + [c for c, _, _ in h["crumbs"]]
    for n, f in enumerate(frames, 1):
        use_mb = a.mode == "render" and not a.cpu and 169 <= f <= 190
        for o in mb_objs:
            if o.animation_data:
                o.animation_data_clear()
        if use_mb:
            for kf in (f - 1, f, f + 1):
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
            scene.frame_set(f)
            apply_frame(h, f)
            scene.render.use_motion_blur = False
        name = f"b_{n:02d}_f{f:03d}.png" if a.mode == "board" else f"frame_{f:04d}.png"
        scene.render.filepath = str(out_dir / name)
        if a.mode == "render" and (out_dir / name).exists() and not a.frames:
            continue
        bpy.ops.render.render(write_still=True)
        print(f"[{a.mode}{'-cpu' if a.cpu else ''}] frame {f} -> {name}", flush=True)


if __name__ == "__main__":
    main()
