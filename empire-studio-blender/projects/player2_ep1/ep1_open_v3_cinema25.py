"""Empire Cinema 2.5 — PLAYER 2 Episode 1: COLD OPEN v3 (40.0s · 1200 frames @ 30fps · 1920x1080 16:9).
Upgrades from v2 -> v3 Cinema 2.5:
1. Blender 5.2 Compositor (`ed.setup_cinema_compositor()`): real Fog Glow Bloom + dynamic Chromatic Glitch spikes!
2. Live Secondary Hair Motion (`cc.enable_hair_motion`) on BOTH Brian AND Kyle (power-wind bursts on throw & shock!)
3. Vertical Glowing Crimson Eye-Flame Wisps on Kyle (igniting in dramatic low-key lighting!)
4. Minimalist Cinema 2.5 `[ ]` Translucent HUDs + Chromatic Title Card (`player2_ep1/hud/`) + Floating Digital Embers!
5. True Motion Blur (`motion_blur=True, shutter=0.45`) + Hit-Stop & Impact Chromatic Flash on Kyle's blazing fastball!
6. Reuses the 8 approved stereo voices (`player2_open/audio/player2_open_mix.wav` + `lipsync.json`) at ZERO extra credit cost!

Usage:
  --mode board                   -> Renders 12 key frames at 960x540 (~25s!)
  --mode render [--engine CYCLES|EEVEE] [--start 1] [--end 1200]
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
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
OPEN_V2_DIR = STUDIO_ROOT / "projects" / "player2_open"
AUDIO_DIR = OPEN_V2_DIR / "audio"
HUD_DIR = EP1_DIR / "hud"

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
sys.path.insert(0, str(EP1_DIR))
import empire_director as ed
import canonical_cast as cc
import p2_cinema25 as p2

TOTAL_FRAMES = 1200
BOARD_FRAMES = [24, 100, 180, 260, 315, 395, 510, 680, 845, 910, 1015, 1135]

_LIPSYNC = None
def get_lipsync():
    global _LIPSYNC
    if _LIPSYNC is None:
        lp = AUDIO_DIR / "lipsync.json"
        _LIPSYNC = json.loads(lp.read_text(encoding="utf8")) if lp.exists() else {"brian": [], "kyle": []}
    return _LIPSYNC


def setup_brian_shoe_dissolve(col, brian: dict):
    """True progressive transparency dissolve + glowing cyan digital burn edge + peeling pixels on Brian's left sneaker."""
    ankle_l = brian.get("ankle_L")
    shoe_meshes = cc.get_descendant_meshes(ankle_l)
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

            tc = nt.nodes.new("ShaderNodeTexCoord")
            tc.object = dissolve_ref
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

            add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
            nt.links.new(sep.outputs["X"], add_xy.inputs[0])
            mul_y = nt.nodes.new("ShaderNodeMath"); mul_y.operation = "MULTIPLY"
            mul_y.inputs[1].default_value = 0.45
            nt.links.new(sep.outputs["Y"], mul_y.inputs[0])
            nt.links.new(mul_y.outputs["Value"], add_xy.inputs[1])

            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.inputs["Scale"].default_value = 9.5
            vor.inputs["Randomness"].default_value = 0.28
            nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

            mul_n = nt.nodes.new("ShaderNodeMath"); mul_n.operation = "MULTIPLY"
            mul_n.inputs[1].default_value = 0.36
            nt.links.new(vor.outputs["Distance"], mul_n.inputs[0])

            field = nt.nodes.new("ShaderNodeMath"); field.operation = "ADD"
            nt.links.new(add_xy.outputs["Value"], field.inputs[0])
            nt.links.new(mul_n.outputs["Value"], field.inputs[1])

            thresh = nt.nodes.new("ShaderNodeValue")
            thresh.name = "DissolveThreshold"
            thresh.outputs[0].default_value = 0.16
            threshold_nodes.append(thresh)

            diff = nt.nodes.new("ShaderNodeMath"); diff.operation = "SUBTRACT"
            nt.links.new(field.outputs["Value"], diff.inputs[0])
            nt.links.new(thresh.outputs[0], diff.inputs[1])

            mr_alpha = nt.nodes.new("ShaderNodeMapRange"); mr_alpha.clamp = True
            mr_alpha.inputs["From Min"].default_value = -0.04
            mr_alpha.inputs["From Max"].default_value = 0.04
            nt.links.new(diff.outputs["Value"], mr_alpha.inputs["Value"])

            abs_d = nt.nodes.new("ShaderNodeMath"); abs_d.operation = "ABSOLUTE"
            nt.links.new(diff.outputs["Value"], abs_d.inputs[0])

            mr_edge = nt.nodes.new("ShaderNodeMapRange"); mr_edge.clamp = True
            mr_edge.inputs["From Min"].default_value = 0.0
            mr_edge.inputs["From Max"].default_value = 0.13
            mr_edge.inputs["To Min"].default_value = 1.0
            mr_edge.inputs["To Max"].default_value = 0.0
            nt.links.new(abs_d.outputs["Value"], mr_edge.inputs["Value"])

            emit_edge = nt.nodes.new("ShaderNodeEmission")
            emit_edge.inputs["Color"].default_value = ed.hex_to_linear("#26ecff")
            emit_edge.inputs["Strength"].default_value = 22.0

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

    root = bpy.data.objects.new("Brian_ShoePixels_Root", None)
    col.objects.link(root)
    mat_px_bright = p2.make_emissive_mat("Mat_ShoePixelBright", "#3ef2ff", strength=20.0, alpha=0.90)
    mat_px_soft = p2.make_emissive_mat("Mat_ShoePixelSoft", "#7bf8ff", strength=13.0, alpha=0.60)
    voxels = []
    rng = random.Random(108)
    for i in range(48):
        sz = rng.uniform(0.010, 0.028)
        bpy.ops.mesh.primitive_cube_add(size=sz, location=(0, 0, 0))
        vx = bpy.context.active_object
        vx.name = f"ShoePixel_{i:02d}"
        vx.visible_shadow = False
        vx.data.materials.append(mat_px_bright if i % 2 == 0 else mat_px_soft)
        for c in list(vx.users_collection):
            c.objects.unlink(vx)
        col.objects.link(vx)
        vx.parent = root
        voxels.append((vx, rng.uniform(-0.08, 0.14), rng.uniform(-0.14, 0.14),
                       rng.uniform(0.0, 1.0), rng.uniform(0.24, 0.72), rng.uniform(0.016, 0.034)))

    ld = bpy.data.lights.new("Light_ShoeGlitch", type="POINT")
    ld.energy = 28.0
    ld.color = (0.18, 0.88, 1.0)
    ld.shadow_soft_size = 0.16
    lo = bpy.data.objects.new("Light_ShoeGlitch", ld)
    col.objects.link(lo)
    lo.parent = root
    lo.location = Vector((0.08, 0, 0.10))
    return root, voxels, threshold_nodes


def make_dodgeball(col):
    """Deep-crimson textured rubber dodgeball + sleek razor-thin plasma filaments + supersonic speed wake."""
    root = bpy.data.objects.new("Dodgeball_Root", None)
    col.objects.link(root)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.142, location=(0, 0, 0))
    ball = bpy.context.active_object
    ball.name = "Dodgeball_Mesh"
    for p in ball.data.polygons:
        p.use_smooth = True

    mat = bpy.data.materials.new("Mat_Dodgeball_C25")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#b8101c")
    bsdf.inputs["Roughness"].default_value = 0.40
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.28
        bsdf.inputs["Coat Roughness"].default_value = 0.24
    bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear("#ff1828")
    bsdf.inputs["Emission Strength"].default_value = 0.24
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 64.0
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.0035
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    ball.data.materials.append(mat)
    for c in list(ball.users_collection):
        c.objects.unlink(ball)
    col.objects.link(ball)
    ball.parent = root

    arc_mat = p2.make_emissive_mat("Mat_BallPlasmaArc", "#ff2638", strength=26.0, alpha=0.88)
    core_mat = p2.make_emissive_mat("Mat_BallPlasmaHot", "#ff963c", strength=32.0, alpha=0.92)
    arcs = []
    rng = random.Random(77)
    for i in range(10):
        cd = bpy.data.curves.new(f"BallArcData_{i:02d}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = rng.uniform(0.0032, 0.0055)
        cd.bevel_resolution = 2
        sp_c = cd.splines.new("POLY")
        n_pts = 7
        sp_c.points.add(n_pts - 1)
        rad = rng.uniform(0.165, 0.225)
        span = rng.uniform(0.95, 1.65)
        for j in range(n_pts):
            u = j / (n_pts - 1)
            ang = (u - 0.5) * span
            zig = rng.uniform(-0.018, 0.018) if 0 < j < n_pts - 1 else 0.0
            sp_c.points[j].co = (math.cos(ang) * (rad + zig), math.sin(ang) * (rad + zig),
                                 rng.uniform(-0.025, 0.025) if 0 < j < n_pts - 1 else 0.0, 1.0)
            sp_c.points[j].radius = math.sin(u * math.pi)
        arc_ob = bpy.data.objects.new(f"BallArc_{i:02d}", cd)
        arc_ob.visible_shadow = False
        arc_ob.data.materials.append(arc_mat if i % 3 != 0 else core_mat)
        col.objects.link(arc_ob)
        arc_ob.parent = root
        arcs.append((arc_ob, rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0.12, 0.28)))

    wake = bpy.data.objects.new("Ball_SpeedWake", None)
    col.objects.link(wake)
    streak_mat = p2.make_emissive_mat("Mat_SpeedStreak", "#ff4858", strength=20.0, alpha=0.72)
    ring_mat = p2.make_emissive_mat("Mat_SpeedRing", "#ff2e42", strength=15.0, alpha=0.34)
    for idx, (ox, rad) in enumerate(((0.18, 0.22), (0.46, 0.32))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad, minor_radius=0.005, major_segments=48, minor_segments=8,
            location=(ox, 0, 0), rotation=(0, math.radians(90), 0),
        )
        rg = bpy.context.active_object
        rg.name = f"SpeedRing_{idx}"
        rg.visible_shadow = False
        rg.data.materials.append(ring_mat)
        for c in list(rg.users_collection):
            c.objects.unlink(rg)
        col.objects.link(rg)
        rg.parent = wake
    rng_s = random.Random(303)
    for idx in range(10):
        ang = idx * (2.0 * math.pi / 10.0) + rng_s.uniform(-0.12, 0.12)
        rad = rng_s.uniform(0.14, 0.26)
        length = rng_s.uniform(0.60, 1.15)
        cd = bpy.data.curves.new(f"StreakData_{idx}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.0055
        cd.bevel_resolution = 2
        sp_c = cd.splines.new("POLY")
        sp_c.points.add(2)
        py, pz = math.cos(ang) * rad, math.sin(ang) * rad
        sp_c.points[0].co = (0.04, py * 0.72, pz * 0.72, 1.0); sp_c.points[0].radius = 0.2
        sp_c.points[1].co = (length * 0.35, py, pz, 1.0); sp_c.points[1].radius = 1.0
        sp_c.points[2].co = (length, py * 1.15, pz * 1.15, 1.0); sp_c.points[2].radius = 0.0
        so = bpy.data.objects.new(f"SpeedStreak_{idx}", cd)
        so.visible_shadow = False
        so.data.materials.append(streak_mat)
        col.objects.link(so)
        so.parent = wake
    p2.set_visibility_tree(wake, False)

    ld = bpy.data.lights.new("Light_Dodgeball", type="POINT")
    ld.energy = 75.0
    ld.color = (1.0, 0.16, 0.22)
    ld.shadow_soft_size = 0.20
    lo = bpy.data.objects.new("Light_Dodgeball", ld)
    col.objects.link(lo)
    lo.parent = root
    return root, arcs, wake, lo


def place_ball_in_kyle_hand(h):
    kyle = h["kyle"]
    hand_pos = cc.get_hand_world_pos(kyle, "R")
    fore_r = kyle.get("fore_R")
    if fore_r:
        palm_dir = (fore_r.matrix_world.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
        ball_pos = hand_pos + palm_dir * 0.105
    else:
        ball_pos = hand_pos + Vector((-0.10, -0.05, 0.0))
    h["ball_root"].location = ball_pos


def setup_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.20, rot_z_deg=20.0, bg_visible=False)
    # EMPIRE CINEMA 2.5 COMPOSITOR: Real Fog Glow Bloom + Dynamic Chromatic Glitch!
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.44, bloom_size=0.66, chroma_disp=0.004)

    fx_col = bpy.data.collections.new("Player2_OpenC25_FX")
    bpy.context.scene.collection.children.link(fx_col)

    ed.add_area_light("Gym_Overhead_Main", (0.0, -1.0, 6.8), (0.0, 0.0, 0.8), energy=1050, size=4.5, color=(1.0, 0.95, 0.88))
    ed.add_area_light("Gym_Overhead_Back", (0.0, 7.5, 6.8), (0.0, 4.0, 1.0), energy=620, size=5.0, color=(0.88, 0.93, 1.0))
    light_brian_key = ed.add_area_light("Brian_FaceKey", (-2.6, -3.2, 2.6), (-2.1, 0.0, 1.15), energy=260, size=1.4, color=(0.94, 0.97, 1.0))
    ed.add_area_light("Brian_CyanRim", (-3.8, 2.2, 2.8), (-2.1, 0.0, 1.1), energy=480, size=1.8, color=(0.18, 0.84, 1.0))
    light_kyle_key = ed.add_area_light("Kyle_FaceKey", (2.8, -3.0, 2.9), (2.2, 0.0, 1.35), energy=210, size=1.4, color=(1.0, 0.92, 0.88))
    ed.add_area_light("Kyle_RedRim", (4.0, 2.2, 3.0), (2.2, 0.0, 1.3), energy=620, size=1.8, color=(1.0, 0.14, 0.22))

    # Canonical Cast + LIVE SECONDARY HAIR MOTION on Brian & Kyle!
    brian = cc.load_canonical_character("brian", expression="worried", location=(-2.1, 0.0, 0.0), rot_z_deg=68)
    kyle = cc.load_canonical_character("kyle", expression="cocky_redeyes", location=(2.2, 0.0, 0.0), rot_z_deg=-68)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-8.1, 2.2, 0.26), rot_z_deg=90)
    p2.pose_seated(josh, lean_x=6.0, arms_table=False)
    cc.pose_joint(josh, "shoulder_L", (22, -10, 0))
    cc.pose_joint(josh, "shoulder_R", (22, 10, 0))

    brian_hair = cc.enable_hair_motion(brian, wind_amp=0.036, speed=0.20, seed=3)
    kyle_hair = cc.enable_hair_motion(kyle, wind_amp=0.042, speed=0.24, seed=7)
    print(f"[cinema25] live hair enabled: brian={len(brian_hair)} tufts, kyle={len(kyle_hair)} tufts")

    # Kyle's vertical crimson anime eye-flame wisps (Cinema 2.5 signature!)
    kyle_wisps = p2.make_eye_flame_wisps(fx_col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="KyleWisp", height=0.28, bevel=0.018)

    # Ambient arena holographic embers (cyan + crimson floating micro-voxels for depth & title card!)
    embers = []
    mat_ec = p2.make_emissive_mat("Mat_ArenaEmberC", "#24ecff", strength=16.0, alpha=0.85)
    mat_er = p2.make_emissive_mat("Mat_ArenaEmberR", "#ff2a3c", strength=16.0, alpha=0.85)
    mat_eg = p2.make_emissive_mat("Mat_ArenaEmberG", "#ffbe28", strength=18.0, alpha=0.88)
    rng_e = random.Random(404)
    for i in range(42):
        bpy.ops.mesh.primitive_cube_add(size=rng_e.uniform(0.018, 0.046), location=(0, 0, 0))
        em = bpy.context.active_object
        em.name = f"ArenaEmber_{i:02d}"
        em.visible_shadow = False
        em.data.materials.append(mat_ec if i % 3 == 0 else (mat_er if i % 3 == 1 else mat_eg))
        for c in list(em.users_collection):
            c.objects.unlink(em)
        fx_col.objects.link(em)
        embers.append((em, rng_e.uniform(-5.0, 5.0), rng_e.uniform(-3.0, 3.8), rng_e.uniform(0.0, 1.0),
                       rng_e.uniform(2.6, 4.6), rng_e.uniform(0.004, 0.011)))

    # Glowing floor arena ring around Brian & Kyle during duel!
    bpy.ops.mesh.primitive_torus_add(major_radius=3.45, minor_radius=0.018, major_segments=64, location=(0.05, 0.0, 0.018))
    arena_ring = bpy.context.active_object
    arena_ring.name = "Arena_HoloRing"
    arena_ring.visible_shadow = False
    arena_ring.data.materials.append(p2.make_emissive_mat("Mat_ArenaRing", "#22e0ff", strength=11.0, alpha=0.65))
    for c in list(arena_ring.users_collection):
        c.objects.unlink(arena_ring)
    fx_col.objects.link(arena_ring)

    ball_root, ball_arcs, ball_wake, ball_light = make_dodgeball(fx_col)
    shoe_root, shoe_voxels, shoe_thresh = setup_brian_shoe_dissolve(fx_col, brian)

    # Upgraded Cinema 2.5 Minimalist `[ ]` HUD panels!
    hud_clock, hud_clock_tex, _ = p2.make_holo_panel(fx_col, "HUD_Clock", HUD_DIR / "hud_clock_09.png", 4.3, 1.85, emission=3.1)
    hud_hp, _, _ = p2.make_holo_panel(fx_col, "HUD_HP", HUD_DIR / "hud_hp_critical.png", 1.18, 0.50, emission=2.7)
    hud_warn, _, _ = p2.make_holo_panel(fx_col, "HUD_Warning", HUD_DIR / "hud_warning_deleted.png", 1.92, 0.78, emission=3.0)
    hud_title, _, _ = p2.make_holo_panel(fx_col, "HUD_Title", HUD_DIR / "hud_title_player2.png", 3.55, 1.52, emission=3.5)

    cam = ed.create_camera("Cam_Main", (0, -6, 1.8), (0, 0, 1.2), lens=40.0, dof_fstop=3.0, dof_dist=6.0)

    return {
        "cam": cam, "comp": comp,
        "brian": brian, "kyle": kyle, "josh": josh,
        "brian_hair": brian_hair, "kyle_hair": kyle_hair, "kyle_wisps": kyle_wisps,
        "embers": embers, "arena_ring": arena_ring,
        "ball_root": ball_root, "ball_arcs": ball_arcs, "ball_wake": ball_wake, "ball_light": ball_light,
        "shoe_root": shoe_root, "shoe_voxels": shoe_voxels, "shoe_thresh": shoe_thresh,
        "hud_clock": hud_clock, "hud_clock_tex": hud_clock_tex,
        "hud_hp": hud_hp, "hud_warn": hud_warn, "hud_title": hud_title,
        "light_brian_key": light_brian_key, "light_kyle_key": light_kyle_key,
    }


def update_shoe_vfx(h, f: int, frozen_frame: int = None):
    tf = frozen_frame if frozen_frame is not None else f
    prog = p2.clamp01(tf / 900.0)
    thresh_val = p2.lerp(0.18, -0.14, prog) + 0.015 * math.sin(tf * 0.45)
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
    bpy.context.scene.frame_set(f)
    ls = get_lipsync()
    brian = h["brian"]
    kyle = h["kyle"]
    cam = h["cam"]
    p2.reset_pose(brian)
    p2.reset_pose(kyle)

    # Default Cinema 2.5 compositor & hair wind
    disp = 0.004
    bloom_str = 0.44
    b_wind = 0.036
    k_wind = 0.044
    kyle_wisp_scale = 0.85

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
    p2.set_holo_image(h["hud_clock_tex"], HUD_DIR / sec_img)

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
    p2.set_visibility_tree(h["ball_wake"], False)

    cc.pose_joint(h["josh"], "head", (4 * math.sin(f * 0.07), 0, -8 + 5 * math.sin(f * 0.05)))
    h["arena_ring"].rotation_euler = Euler((0, 0, f * 0.015), "XYZ")

    # Ambient embers floating gently (frozen during Spider-Verse freeze-frame!)
    ef = 885 if (885 <= f <= 1058) else f
    for em, ex, ey, ph, mh, spd in h["embers"]:
        p = (ph + ef * spd) % 1.0
        sc = math.sin(p * math.pi)
        em.location = Vector((ex + 0.18 * math.sin(ef * 0.03 + ph * 8), ey, 0.12 + p * mh))
        em.rotation_euler = Euler((ef * 0.05 + ph * 4, ef * 0.07, ef * 0.04), "XYZ")
        em.scale = (sc, sc, sc)

    # Default stances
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
    cc.pose_joint(kyle, "shoulder_R", (-52, 18, -12))
    cc.pose_joint(kyle, "fore_R", (-34, 0, 0))
    cc.pose_joint(kyle, "head", (6, 0, 6))

    h["ball_root"].rotation_euler = Euler((f * 0.06, f * 0.05, 0), "XYZ")
    h["ball_light"].data.energy = 75.0
    h["light_brian_key"].data.energy = 260.0
    h["light_kyle_key"].data.energy = 210.0
    ball_in_hand = True
    arc_intensity = 0.80
    frozen = None

    # SHOT 1 (1..54): HOOK — Brian's left sneaker dissolving + cyan glitch pulse!
    if f <= 54:
        t = p2.smoothstep((f - 1) / 53.0)
        brian["world"].rotation_euler = Euler((0, 0, math.radians(32)), "XYZ")
        cc.set_canonical_face(brian, "terror")
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=13.0)
        cc.pose_joint(brian, "head", (22, 0, -8))
        disp = 0.005 + 0.012 * math.exp(-f / 14.0)
        p2.set_cam(
            cam,
            p2.lerp_vec((-1.18, -1.38, 0.32), (-1.38, -1.92, 0.66), t),
            p2.lerp_vec((-1.98, -0.05, 0.22), (-2.05, 0.0, 0.50), t),
            lens=48.0, dof_fstop=2.6, shake_amp=0.004, f=f,
        )

    # SHOT 2 (55..147): EPIC WIDE DUEL REVEAL + 00:09 OVERHEAD + REAL CROWD + ARENA RING!
    elif f <= 147:
        t = p2.smoothstep((f - 55) / 92.0)
        cc.set_canonical_face(brian, "worried")
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=13.0)
        p2.set_cam(
            cam,
            p2.lerp_vec((0.0, -5.8, 1.35), (0.0, -7.8, 2.05), t),
            p2.lerp_vec((0.0, 0.2, 1.45), (0.0, 0.8, 2.15), t),
            lens=26.0, dof_fstop=4.2, f=f,
        )

    # SHOT 3 (148..213): KYLE DRAMATIC SHADOW LOW-ANGLE — RED EYE FLAMES + LIVE HAIR + LIP-SYNC!
    elif f <= 213:
        t = p2.smoothstep((f - 148) / 65.0)
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-30)), "XYZ")
        cc.pose_joint(kyle, "head", (5 + 2 * math.sin(f * 0.14), 2, -6))
        cc.pose_joint(kyle, "shoulder_R", (-66, 20, -10))
        cc.pose_joint(kyle, "fore_R", (-28, 0, 0))
        p2.apply_lipsync_face(kyle, "cocky", "kyle", f, ls, redeyes=True, emit_strength=14.0)
        # Drop Kyle's front key slightly so glowing red eyes & eye-flames + crimson rim pop!
        h["light_kyle_key"].data.energy = 115.0
        h["ball_light"].data.energy = 125.0
        arc_intensity = 0.95
        k_wind = 0.068
        kyle_wisp_scale = 1.15
        p2.set_cam(
            cam,
            p2.lerp_vec((0.75, -2.55, 0.96), (0.98, -2.18, 1.06), t),
            p2.lerp_vec((2.05, -0.08, 1.50), (2.08, -0.05, 1.54), t),
            lens=38.0, dof_fstop=2.2, roll_deg=3.5, f=f,
        )

    # SHOT 4 (214..345): CINEMA 2.5 SYSTEM WARNING POPUP + GLITCH SPIKE + BRIAN TERROR!
    elif f <= 345:
        t = p2.smoothstep((f - 214) / 131.0)
        sc_w = p2.pop_scale(f, 214, base_scale=0.86, dur=11.0)
        h["hud_warn"].hide_render = False
        h["hud_warn"].location = Vector((-0.38, -0.85, 1.34 + 0.025 * math.sin(f * 0.14)))
        h["hud_warn"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")
        h["hud_warn"].scale = (sc_w, sc_w, sc_w)

        spike = math.exp(-(f - 214) / 8.0)
        disp = 0.004 + 0.022 * spike
        b_wind = 0.040 + 0.035 * spike

        brian["world"].rotation_euler = Euler((0, 0, math.radians(18)), "XYZ")
        cc.pose_joint(brian, "lean", (-5, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-24 + 4 * math.sin(f * 0.25), -22, 14))
        cc.pose_joint(brian, "shoulder_R", (-24 - 4 * math.sin(f * 0.25), 22, -14))
        cc.pose_joint(brian, "head", (-4, 0, -10 + 4 * math.sin(f * 0.1)))
        cc.set_canonical_face(brian, "terror" if f < 285 else "hollowShock")
        h["hud_hp"].location = Vector((-2.95, 0.35, 1.88))
        h["hud_hp"].scale = (0.78, 0.78, 0.78)
        p2.set_cam(
            cam,
            p2.lerp_vec((-1.15, -4.35, 1.40), (-1.28, -3.95, 1.38), t),
            p2.lerp_vec((-1.25, -0.35, 1.34), (-1.28, -0.25, 1.34), t),
            lens=38.0, dof_fstop=3.0, shake_amp=p2.exp_shake(f, 214, 0.016, 6.0), f=f,
        )

    # SHOT 5 (346..441): OTS PAST BRIAN TOWARD KYLE STEPPING IN — EYE FLAMES + RED RIM!
    elif f <= 441:
        t = p2.smoothstep((f - 346) / 95.0)
        kz = p2.lerp(0.18, 0.0, p2.ease_out((f - 346) / 22.0))
        kx = p2.lerp(2.15, 1.50, t)
        kyle["world"].location = Vector((kx, 0.0, kz))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-70)), "XYZ")
        cc.pose_joint(kyle, "hip_L", (-14 * math.sin(t * 4.5), 0, 0))
        cc.pose_joint(kyle, "hip_R", (14 * math.sin(t * 4.5), 0, 0))
        cc.pose_joint(kyle, "shoulder_R", (-68, 16, -6))
        cc.pose_joint(kyle, "fore_R", (-26, 0, 0))
        cc.pose_joint(kyle, "head", (4, 0, -6))
        p2.apply_lipsync_face(kyle, "smug", "kyle", f, ls, redeyes=True, emit_strength=13.5)
        h["hud_hp"].hide_render = True
        arc_intensity = 0.90
        k_wind = 0.062
        kyle_wisp_scale = 1.05
        p2.set_cam(
            cam,
            p2.lerp_vec((-2.65, -2.10, 1.46), (-2.35, -1.85, 1.44), t),
            p2.lerp_vec((1.55, 0.05, 1.36), (1.38, 0.02, 1.38), t),
            lens=44.0, dof_fstop=2.2, f=f,
        )

    # SHOT 6 (442..585): BRIAN COMEDY PUNCH-IN ("pizza today?") — LIVE HAIR + 3-STAGE LIP-SYNC!
    elif f <= 585:
        t = p2.smoothstep((f - 442) / 143.0)
        brian["world"].rotation_euler = Euler((0, 0, math.radians(16)), "XYZ")
        cc.pose_joint(brian, "lean", (3, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (14, -18, 6))
        cc.pose_joint(brian, "shoulder_R", (-46 + 8 * math.sin(f * 0.16), 22, -10))
        cc.pose_joint(brian, "fore_R", (-35, 0, 0))
        cc.pose_joint(brian, "head", (-2, 4 * math.sin(f * 0.16), -8))
        base_f = "smugSweat" if f < 510 else "playful"
        p2.apply_lipsync_face(brian, base_f, "brian", f, ls, redeyes=False)
        h["hud_hp"].location = Vector((-1.36, 0.35, 1.54))
        h["hud_hp"].rotation_euler = Euler((0, 0, math.radians(14)), "XYZ")
        h["hud_hp"].scale = (0.66, 0.66, 0.66)
        b_wind = 0.042
        p2.set_cam(
            cam,
            p2.lerp_vec((-1.72, -2.55, 1.38), (-1.78, -2.20, 1.38), t),
            p2.lerp_vec((-1.86, 0.0, 1.34), (-1.88, 0.0, 1.35), t),
            lens=52.0, dof_fstop=2.4, f=f,
        )

    # SHOT 7 (586..804): INNER THOUGHT — DREAMY CLOSE ORBIT (MOUTH CLOSED, LIVE HAIR, SOFT BLOOM!)
    elif f <= 804:
        t = p2.smoothstep((f - 586) / 218.0)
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
            cc.pose_joint(brian, "head", (0, 0, -2))
        h["hud_hp"].location = Vector((-1.42, 0.35, 1.54))
        h["hud_hp"].rotation_euler = Euler((0, 0, math.radians(12)), "XYZ")
        h["hud_hp"].scale = (0.64, 0.64, 0.64)
        bloom_str = 0.56
        ang = p2.lerp(-0.22, 0.18, t)
        rad = p2.lerp(2.25, 1.95, t)
        p2.set_cam(
            cam,
            (-1.86 + math.sin(ang) * rad, -math.cos(ang) * rad, p2.lerp(1.36, 1.30, t)),
            (-1.90, 0.0, 1.30),
            lens=54.0, dof_fstop=2.0, f=f,
        )

    # SHOT 8 (805..884): KYLE POWER WINDUP & BLAZING LAUNCH + IMPACT CHROMATIC FLASH!
    elif f <= 884:
        t = p2.clamp01((f - 805) / 79.0)
        kyle["world"].location = Vector((1.70, 0.0, 0.0))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-62)), "XYZ")
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=15.0)
        h["light_kyle_key"].data.energy = 105.0
        k_wind = 0.092
        kyle_wisp_scale = 1.45
        h["hud_clock"].location = Vector((0.20, 2.0, 2.72))
        h["hud_clock"].rotation_euler = Euler((0, 0, math.radians(14)), "XYZ")
        h["hud_clock"].scale = (0.58, 0.58, 0.58)
        h["hud_hp"].hide_render = True

        if f < 850:
            wt = p2.smoothstep((f - 805) / 45.0)
            cc.pose_joint(kyle, "lean", (p2.lerp(-6, -24, wt), 0, p2.lerp(0, -34, wt)))
            cc.pose_joint(kyle, "shoulder_R", (p2.lerp(-60, -138, wt), 28, -22))
            cc.pose_joint(kyle, "fore_R", (-24, 0, 0))
            ball_in_hand = True
            h["ball_light"].data.energy = p2.lerp(120, 280, wt)
            arc_intensity = p2.lerp(1.0, 1.55, wt)
        else:
            ft = p2.ease_out((f - 850) / 34.0)
            cc.pose_joint(kyle, "lean", (p2.lerp(-24, 24, ft), 0, p2.lerp(-34, 28, ft)))
            cc.pose_joint(kyle, "shoulder_R", (p2.lerp(-138, -26, ft), 14, 18))
            cc.pose_joint(kyle, "fore_R", (-10, 0, 0))
            ball_in_hand = False
            h["ball_root"].location = Vector((p2.lerp(1.30, -1.02, ft), 0.0, p2.lerp(1.42, 1.32, ft)))
            p2.set_visibility_tree(h["ball_wake"], True)
            h["ball_wake"].location = h["ball_root"].location
            h["ball_wake"].rotation_euler = Euler((0, 0, 0), "XYZ")
            h["ball_light"].data.energy = 260.0
            arc_intensity = 1.45
            # Impact chromatic glitch & bloom burst on launch frame 850!
            sp_imp = math.exp(-(f - 850) / 7.0)
            disp = 0.005 + 0.028 * sp_imp
            bloom_str = 0.46 + 0.42 * sp_imp

        p2.set_cam(
            cam,
            p2.lerp_vec((0.85, -3.15, 1.05), (0.35, -2.95, 1.18), t),
            p2.lerp_vec((1.65, 0.0, 1.35), (1.05, 0.0, 1.32), t),
            lens=34.0, dof_fstop=2.4, roll_deg=-4.5,
            shake_amp=p2.exp_shake(f, 850, 0.036, 6.5) + (0.006 if f < 850 else 0.0), f=f,
        )

    # SHOT 9 (885..1058): SPIDER-VERSE FREEZE-FRAME 3D ORBIT — BALL 25cm FROM BRIAN'S NOSE!
    elif f <= 1058:
        t = p2.smoothstep((f - 885) / 173.0)
        frozen = 885
        ball_in_hand = False
        h["hud_clock"].hide_render = True
        h["hud_hp"].location = Vector((-2.95, 0.40, 1.98))
        h["hud_hp"].scale = (0.72, 0.72, 0.72)

        brian["world"].location = Vector((-2.1, 0.0, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(62)), "XYZ")
        cc.pose_joint(brian, "lean", (-18, 0, -10))
        cc.pose_joint(brian, "head", (-6, 0, -10))
        cc.pose_joint(brian, "shoulder_L", (-78, -22, 16))
        cc.pose_joint(brian, "shoulder_R", (-74, 22, -16))
        cc.set_canonical_face(brian, "hollowShock")
        b_wind = 0.085  # hair whipped back by supersonic ball shockwave!

        kyle["world"].location = Vector((1.70, 0.0, 0.0))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(-62)), "XYZ")
        cc.pose_joint(kyle, "lean", (24, 0, 28))
        cc.pose_joint(kyle, "shoulder_R", (-26, 14, 18))
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=14.0)

        h["ball_root"].location = Vector((-1.15, 0.0, 1.32))
        p2.set_visibility_tree(h["ball_wake"], True)
        h["ball_wake"].location = h["ball_root"].location
        h["ball_light"].data.energy = 240.0
        arc_intensity = 1.35

        # Sharp freeze-hit chromatic burst on f=885!
        sp_frz = math.exp(-(f - 885) / 9.0)
        disp = 0.005 + 0.026 * sp_frz
        bloom_str = 0.50 + 0.35 * sp_frz

        ang = p2.lerp(math.radians(-24), math.radians(48), t)
        rad = p2.lerp(2.25, 2.55, t)
        cx, cy = -1.60 + math.sin(ang) * rad, -math.cos(ang) * rad
        p2.set_cam(
            cam, (cx, cy, p2.lerp(1.28, 1.56, t)), (-1.62, 0.0, 1.28),
            lens=44.0, dof_fstop=2.2, roll_deg=p2.lerp(-2.5, 4.0, t),
            shake_amp=p2.exp_shake(f, 885, 0.025, 5.0), f=f,
        )

    # SHOT 10 (1059..1200): CINEMA 2.5 TITLE CARD "PLAYER 2" + CHROMATIC SLAM + FLOATING EMBERS!
    else:
        t = p2.smoothstep((f - 1059) / 141.0)
        frozen = 885
        ball_in_hand = False
        sc_t = p2.pop_scale(f, 1059, base_scale=1.0, dur=12.0)

        brian["world"].rotation_euler = Euler((0, 0, math.radians(62)), "XYZ")
        cc.pose_joint(brian, "lean", (-16, 0, -10))
        cc.set_canonical_face(brian, "hollowShock")
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=13.5)
        h["ball_root"].location = Vector((-1.15, 0.0, 1.32))
        h["hud_hp"].hide_render = True
        h["hud_clock"].hide_render = True

        h["hud_title"].hide_render = False
        h["hud_title"].location = Vector((0.0, -2.55, 1.48))
        h["hud_title"].rotation_euler = Euler((0, 0, 0), "XYZ")
        h["hud_title"].scale = (sc_t, sc_t, sc_t)

        sp_t = math.exp(-(f - 1059) / 10.0)
        disp = 0.005 + 0.028 * sp_t
        bloom_str = 0.52 + 0.35 * sp_t

        # Whip-pan out into Episode 1 Block 1 on last 14 frames!
        whip = p2.clamp01((f - 1184) / 16.0)
        cam_loc = p2.lerp_vec((0.0, -7.2, 1.52), (0.0, -6.35, 1.50), t)
        cam_tgt = (whip * 6.5, -2.2, 1.48)
        p2.set_cam(
            cam, cam_loc, cam_tgt,
            lens=36.0, dof_fstop=3.8,
            shake_amp=p2.exp_shake(f, 1059, 0.022, 6.0), f=f,
        )

    # Apply hair motion amplitudes, eye wisps, compositor FX, shoe dissolve & dodgeball hand socket!
    for m in h["brian_hair"]:
        m.height = b_wind
    for m in h["kyle_hair"]:
        m.height = k_wind
    p2.animate_eye_wisps(h["kyle_wisps"], frozen if frozen else f, visible=True, scale_mult=kyle_wisp_scale)
    p2.set_comp_fx(h["comp"], disp=disp, bloom_str=bloom_str)

    if ball_in_hand:
        place_ball_in_kyle_hand(h)
    update_shoe_vfx(h, f, frozen_frame=frozen)
    update_ball_arcs(h, f, frozen_frame=frozen, intensity=arc_intensity)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    ap.add_argument("--engine", choices=("CYCLES", "EEVEE"), default="CYCLES")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=22)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    h = setup_scene()
    eng = "CYCLES" if args.engine == "CYCLES" else "BLENDER_EEVEE"

    if args.mode == "board":
        out_dir = EP1_DIR / "open_v3_board"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine=eng, width=960, height=540, samples=20, exposure=0.06, look="AgX - Punchy", motion_blur=False)
        for idx, fr in enumerate(BOARD_FRAMES, 1):
            apply_frame(h, fr)
            fp = out_dir / f"open_v3_{idx:02d}_f{fr:04d}.png"
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            print(f"[open_v3 board {idx}/{len(BOARD_FRAMES)}] f{fr}")
        print("[OPEN_V3_BOARD_DONE]")
    else:
        out_dir = EP1_DIR / "open_v3_frames"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine=eng, width=1920, height=1080, samples=args.samples, exposure=0.06,
                            look="AgX - Punchy", motion_blur=True, shutter=0.45)
        if eng == "CYCLES":
            bpy.context.scene.cycles.adaptive_threshold = 0.035
        else:
            bpy.context.scene.eevee.taa_render_samples = args.samples
        for fr in range(args.start, args.end + 1):
            fp = out_dir / f"frame_{fr:04d}.png"
            if fp.exists() and fp.stat().st_size > 10000:
                continue
            apply_frame(h, fr)
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            if fr % 40 == 0 or fr == args.end:
                print(f"[open_v3 render {args.engine}] {fr}/{args.end}", flush=True)
        print("[OPEN_V3_RENDER_DONE]")


if __name__ == "__main__":
    main()
