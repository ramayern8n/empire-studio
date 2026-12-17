"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 3: '33 LEVELS BEHIND' (51.97s · 1559 frames @ 30fps · 1920x1080).
Short 3 arc:
- 3A Empty School Hallway (f 1..1015, L49-L58): Standoff -> Kyle activates SKILL: INTIMIDATE (expanding crimson floor ring,
  chromatic glitch, wind-blown hair, Emergency Quest 01:00!) -> Hallway Sprint + flying yellow Sculta Wet-Floor Cone!
- 3B School Gym Dodgeball Barrage (f 1016..1559, L59-L64): Josh shouting from sideline -> 3 blazing red dodgeballs ->
  ANIME SLOW-MO BULLET TIME `INT 12` Cooldown Realization (inside-the-head thought!) -> Brian counter-throws cyan-charged
  dodgeball -> 3 seconds remaining CLIFF!
"""
import argparse
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
AUDIO_DIR = EP1_DIR / "audio"
HUD_DIR = EP1_DIR / "hud"

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
sys.path.insert(0, str(EP1_DIR))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp
import p2_cinema25 as p2

TOTAL_FRAMES = 1559
SPLIT_GYM = 1016  # f 1..1015 = school_hallway_cafeteria.blend | f 1016..1559 = school_gym.blend
BOARD_FRAMES = [50, 390, 600, 740, 965, 1060, 1255, 1515]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b3.json").read_text(encoding="utf8"))
    return _LS


def make_dodgeball(col, name="B3_Dodgeball", color_hex="#e61c24"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.145, location=(0, 0, -5))
    ob = bpy.context.active_object
    ob.name = name
    for p in ob.data.polygons:
        p.use_smooth = True
    mat = bpy.data.materials.new(f"Mat_{name}")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = ed.hex_to_linear(color_hex)
        bsdf.inputs["Roughness"].default_value = 0.42
        bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear(color_hex)
        bsdf.inputs["Emission Strength"].default_value = 2.6
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob, bsdf


def setup_hall_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()  # Empty tense corridor as scripted!
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.36, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("B3_HallActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="worried", location=(-2.05, 1.80, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="cocky_redeyes", location=(0.25, 1.45, 0.0))
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.045, speed=0.22)
    k_hair = cc.enable_hair_motion(kyle, wind_amp=0.045, speed=0.22)
    k_wisps = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B3_HallKWisp", height=0.30, bevel=0.020)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.022, major_segments=64, location=(0.25, 1.45, 0.06))
    ring_i = bpy.context.active_object; ring_i.name = "B3_IntimRing"; ring_i.visible_shadow = False
    ring_i.data.materials.append(p2.make_emissive_mat("Mat_B3IntimRing", "#ff1c30", strength=20.0, alpha=0.84))
    for c in list(ring_i.users_collection): c.objects.unlink(ring_i)
    col.objects.link(ring_i)
    ring_i.hide_render = True

    cone1 = sp.load_prop("prop_wet_floor_cone", col, location=(4.7, -0.35, 0.0), scale=1.12, instance_name="B3_Cone1")
    cone2 = sp.load_prop("prop_wet_floor_cone", col, location=(7.4, 1.05, 0.0), rot_z_deg=-15, scale=1.10, instance_name="B3_Cone2")
    p2.set_visibility_tree(cone1, False); p2.set_visibility_tree(cone2, False)

    hud_em, _, _ = p2.make_holo_panel(col, "B3_HUD_Emerg", HUD_DIR / "b3_emergency_60s.png", 1.66, 0.75, emission=3.5)
    hud_em.hide_render = True

    hall_key = ed.add_area_light("B3_HallKey", (-1.5, -1.8, 2.5), (-0.8, 1.5, 1.2), energy=300, size=2.4, color=(0.95, 0.96, 1.0))
    red_key = ed.add_area_light("B3_RedIntimKey", (1.2, -1.2, 2.2), (-0.4, 1.5, 1.2), energy=60.0, size=2.2, color=(1.0, 0.18, 0.24))

    cam = ed.create_camera("Cam_B3Hall", (-2.2, -2.0, 1.15), (-0.85, 1.55, 1.35), lens=32.0, dof_fstop=2.6)
    return {
        "kind": "hall", "cam": cam, "comp": comp, "col": col,
        "brian": brian, "kyle": kyle, "b_hair": b_hair, "k_hair": k_hair,
        "k_wisps": k_wisps, "ring_i": ring_i, "cone1": cone1, "cone2": cone2,
        "hud_em": hud_em, "hall_key": hall_key, "red_key": red_key,
    }


def apply_hall_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, cam = h["brian"], h["kyle"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(kyle)

    if f <= 915:
        # === EMPTY HALLWAY STANDOFF + SKILL: INTIMIDATE + EMERGENCY QUEST 60s (L49-L57) ===
        p2.set_visibility_tree(h["cone1"], False); p2.set_visibility_tree(h["cone2"], False)
        step = p2.smoothstep((f - 315) / 180.0) * 0.45
        bx, by = -2.05, 1.80
        kx, ky = 0.45 - step, 1.45
        brian["world"].location = Vector((bx, by, 0.0))
        kyle["world"].location = Vector((kx, ky, 0.0))

        p2.face_toward(brian, (kx, ky))
        p2.face_toward(kyle, (bx, by))

        intim = f >= 571
        if not intim:
            p2.pose_idle_alive(brian, f, seed=1.1, mood="scared", talking=(93 <= f <= 159 or 284 <= f <= 310 or 500 <= f <= 564))
            p2.pose_idle_alive(kyle, f, seed=2.2, mood="cocky", talking=(17 <= f <= 85 or 166 <= f <= 275 or 318 <= f <= 493))
            if f >= 500:
                cc.pose_joint(brian, "shoulder_L", (-52, -16, 10)); cc.pose_joint(brian, "shoulder_R", (-52, 16, -10))
            h["ring_i"].hide_render = True
            h["hud_em"].hide_render = True
            h["red_key"].data.energy = 80.0 if f < 315 else 180.0
            p2.animate_eye_wisps(h["k_wisps"], f, visible=(f >= 166), scale_mult=0.95 if f < 318 else 1.15)
            for m in h["b_hair"]: m.height = 0.028
            for m in h["k_hair"]: m.height = 0.038
            disp, bloom = 0.005, 0.48
        else:
            # SKILL: INTIMIDATE!! Crimson shockwave expands across floor, Brian staggers back!
            dt = f - 571
            r_sc = 0.35 + min(2.4, dt * 0.085)
            h["ring_i"].hide_render = False
            h["ring_i"].location = Vector((kx, ky, 0.06))
            h["ring_i"].scale = (r_sc, r_sc, 1.0)
            h["red_key"].data.energy = 480.0
            p2.animate_eye_wisps(h["k_wisps"], f, visible=True, scale_mult=1.38)
            cc.pose_joint(brian, "lean", (-18, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (-48, -22, 14)); cc.pose_joint(brian, "fore_L", (-36, 0, 0))
            cc.pose_joint(brian, "shoulder_R", (-48, 22, -14)); cc.pose_joint(brian, "fore_R", (-36, 0, 0))
            cc.pose_joint(kyle, "lean", (12, 0, 0))
            cc.pose_joint(kyle, "shoulder_R", (-78, 16, -10)); cc.pose_joint(kyle, "fore_R", (-18, 0, 0))
            for m in h["b_hair"]: m.height = 0.095
            for m in h["k_hair"]: m.height = 0.072
            disp = 0.024 * math.exp(-dt / 12.0) + 0.010
            bloom = 0.62

            if f >= 653:
                h["hud_em"].hide_render = False
                sc = p2.pop_scale(f, 653, 1.0, dur=10.0)
                h["hud_em"].scale = (sc, sc, sc)
                h["hud_em"].location = Vector((-0.85, 1.15, 1.98 + 0.02 * math.sin(f * 0.14)))
                h["hud_em"].rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")
            else:
                h["hud_em"].hide_render = True

        p2.look_at_head(brian, (kx, ky, 1.54))
        p2.look_at_head(kyle, (bx, by, 1.48))

        b_expr = "scream" if (849 <= f <= 905) else ("terror" if intim else ("embarrassed" if 280 <= f <= 316 else "worried"))
        k_expr = "laughChevron" if (318 <= f <= 410) else ("angryFrown" if intim else "cocky")
        p2.apply_lipsync_face(brian, b_expr, "brian", f, ls)
        p2.apply_lipsync_face(kyle, k_expr, "kyle", f, ls, redeyes=(f >= 166), emit_strength=14.5)

        # Dynamic anime camera cutting!
        if f <= 88:
            t = p2.smoothstep((f - 1) / 87.0)
            p2.set_cam(cam, p2.lerp_vec((-1.15, -0.35, 1.28), (-0.85, -0.10, 1.32), t),
                       (kx, ky, 1.44), lens=48.0, dof_fstop=2.2, f=f)
        elif f <= 162:
            t = p2.smoothstep((f - 89) / 73.0)
            p2.set_cam(cam, p2.lerp_vec((-0.25, 0.25, 1.34), (-0.55, 0.45, 1.34), t),
                       (bx, by, 1.38), lens=48.0, dof_fstop=2.2, f=f)
        elif f <= 279:
            t = p2.smoothstep((f - 163) / 116.0)
            p2.set_cam(cam, p2.lerp_vec((-1.45, -0.55, 1.12), (-1.10, -0.25, 1.18), t),
                       (kx, ky, 1.42), lens=50.0, dof_fstop=2.0, roll_deg=2.2, f=f)
        elif f <= 314:
            # Tiny comedic voice: "Five."
            p2.set_cam(cam, (-0.75, 0.25, 1.36), (bx, by, 1.40), lens=56.0, dof_fstop=1.9, f=f)
        elif f <= 567:
            # Wide dramatic 2-shot gliding around Kyle stepping closer
            t = p2.smoothstep((f - 315) / 252.0)
            p2.set_cam(cam, p2.lerp_vec((-2.35, -1.95, 1.14), (-1.95, -1.55, 1.18), t),
                       (-0.85, 1.60, 1.28), lens=32.0, dof_fstop=2.8, roll_deg=2.0, f=f)
        elif f <= 845:
            # INTIMIDATE wide crimson shockwave + Emergency Quest HUD!
            t = p2.smoothstep((f - 568) / 277.0)
            p2.set_cam(cam, p2.lerp_vec((-2.25, -2.15, 1.10), (-2.05, -2.05, 1.14), t),
                       (-0.85, 1.55, 1.44), lens=30.0, dof_fstop=2.6, roll_deg=3.5,
                       shake_amp=p2.exp_shake(f, 575, 0.042, 10.0), f=f)
        else:
            # Panicked Brian close-up ("SIXTY SECONDS?!") -> spins & bolts!
            t = p2.smoothstep((f - 846) / 69.0)
            p2.set_cam(cam, p2.lerp_vec((-0.65, 0.35, 1.32), (-0.85, 0.55, 1.34), t),
                       (bx, by, 1.42), lens=48.0, dof_fstop=2.0,
                       shake_amp=p2.exp_shake(f, 849, 0.025, 7.0), f=f)
        p2.set_comp_fx(h["comp"], disp=disp, bloom_str=bloom)

    else:
        # === HALLWAY CONE CHASE (f 916..1015, L58) ===
        h["ring_i"].hide_render = True; h["hud_em"].hide_render = True
        h["red_key"].data.energy = 160.0
        p2.set_visibility_tree(h["cone1"], True); p2.set_visibility_tree(h["cone2"], True)

        u = p2.clamp01((f - 916) / 99.0)
        bx = p2.lerp(2.2, 8.8, u)
        kx = p2.lerp(-1.2, 5.2, u)
        brian["world"].location = Vector((bx, -0.1, 0.0))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
        kyle["world"].location = Vector((kx, 0.25, 0.0))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")

        p2.pose_run_cycle(brian, (f - 916) * 0.62, stride=48, arm=52, lean=24)
        p2.pose_run_cycle(kyle, (f - 916) * 0.58 + 1.4, stride=46, arm=50, lean=24)
        for m in h["b_hair"]: m.height = 0.075
        for m in h["k_hair"]: m.height = 0.072
        p2.animate_eye_wisps(h["k_wisps"], f, visible=True, scale_mult=1.25)

        cc.set_canonical_face(brian, "terror")
        p2.apply_lipsync_face(kyle, "angryFrown", "kyle", f, ls, redeyes=True, emit_strength=14.5)

        # Flying yellow Sculta Wet-Floor Cone kicked into midair at f=940!
        if f < 940:
            h["cone1"].location = Vector((4.6, -0.25, 0.0))
            h["cone1"].rotation_euler = Euler((0, 0, math.radians(15)), "XYZ")
        else:
            cu = p2.clamp01((f - 940) / 36.0)
            h["cone1"].location = Vector((p2.lerp(4.6, 3.1, cu), p2.lerp(-0.25, 0.15, cu), 0.78 * math.sin(cu * math.pi)))
            h["cone1"].rotation_euler = Euler((cu * 4.5, -cu * 3.2, cu * 2.4), "XYZ")
        h["cone2"].location = Vector((8.2, 1.05, 0.0))

        # High-speed tracking camera ahead looking back down the hall!
        p2.set_cam(cam, (bx + 3.2, -0.95, 1.15), ((bx + kx) * 0.5, 0.08, 1.05),
                   lens=30.0, dof_fstop=2.8, roll_deg=-3.5,
                   shake_amp=p2.exp_shake(f, 940, 0.028, 7.0) + 0.006, f=f)
        p2.set_comp_fx(h["comp"], disp=0.009, bloom_str=0.50)


def setup_gym_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.26, rot_z_deg=20, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("B3_GymActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="terror", location=(-2.4, 0.0, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="angryFrown_redeyes", location=(3.2, 0.0, 0.0))
    josh = cc.load_canonical_character("josh", expression="scream", location=(-7.6, 2.2, 0.26))
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.055, speed=0.24)
    k_hair = cc.enable_hair_motion(kyle, wind_amp=0.055, speed=0.24)
    j_hair = cc.enable_hair_motion(josh, wind_amp=0.025, speed=0.18)

    k_wisps = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B3_GymKWisp", height=0.30, bevel=0.020)
    b_wisps = p2.make_eye_flame_wisps(col, brian, color_L="#26ecff", color_R="#26ecff", prefix="B3_GymBWisp", height=0.20, bevel=0.014)

    ball, ball_bsdf = make_dodgeball(col, "B3_GymBall", "#ff1a24")
    hud_int, _, _ = p2.make_holo_panel(col, "B3_HUD_INT12", HUD_DIR / "b3_int12_cooldown.png", 1.56, 0.68, emission=3.6)
    hud_c03, _, _ = p2.make_holo_panel(col, "B3_HUD_Clk03", HUD_DIR / "hud_clock_03.png", 1.25, 0.54, emission=3.6)
    hud_int.hide_render = True; hud_c03.hide_render = True

    ov_main = ed.add_area_light("B3_GymMain", (0.0, -1.0, 6.8), (0.0, 0.0, 0.8), energy=1050, size=4.5, color=(1.0, 0.95, 0.88))
    ed.add_area_light("B3_GymCyan", (-3.8, 2.2, 2.8), (-2.2, 0.0, 1.1), energy=480, size=1.8, color=(0.18, 0.86, 1.0))
    red_rim = ed.add_area_light("B3_GymRed", (4.2, 2.2, 3.0), (2.8, 0.0, 1.3), energy=620, size=1.8, color=(1.0, 0.14, 0.22))

    cam = ed.create_camera("Cam_B3Gym", (0.0, -6.5, 1.45), (0.0, 0.0, 1.15), lens=34.0, dof_fstop=2.8)
    return {
        "kind": "gym", "cam": cam, "comp": comp, "col": col,
        "brian": brian, "kyle": kyle, "josh": josh,
        "b_hair": b_hair, "k_hair": k_hair, "j_hair": j_hair,
        "k_wisps": k_wisps, "b_wisps": b_wisps,
        "ball": ball, "ball_bsdf": ball_bsdf, "hud_int": hud_int, "hud_c03": hud_c03,
        "ov_main": ov_main, "red_rim": red_rim,
    }


def apply_gym_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, josh, cam = h["brian"], h["kyle"], h["josh"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(kyle); p2.reset_pose(josh)

    # Josh always reacting from the gym sideline!
    josh["world"].location = Vector((-7.6, 2.2, 0.26))
    p2.face_toward(josh, (-2.2, 0.0))
    p2.pose_idle_alive(josh, f, mood="excited", talking=(1026 <= f <= 1093))
    if 1026 <= f <= 1093:
        cc.pose_joint(josh, "shoulder_L", (-112, -18, 0))  # pointing wildly left!
    p2.apply_lipsync_face(josh, "scream" if (1026 <= f <= 1093) else "worried", "josh", f, ls)

    h["hud_int"].hide_render = True
    h["hud_c03"].hide_render = True
    p2.animate_eye_wisps(h["b_wisps"], f, visible=False)
    h["ov_main"].data.energy = 1050.0
    h["red_rim"].data.energy = 620.0

    if f <= 1182:
        # === DODGEBALL BARRAGE (3 BLAZING THROWS! L59-L60) ===
        # Brian weaving dynamically across court dodging Kyle's blazing red fastballs!
        by = 1.6 * math.sin((f - 1016) * 0.085)
        brian["world"].location = Vector((-2.4, by, 0.0))
        kyle["world"].location = Vector((3.2, 0.0, 0.0))
        p2.face_toward(brian, (3.2, 0.0)); p2.face_toward(kyle, (-2.4, by))

        # Dodgeball flight cycles (throw 1: 1020..1065, throw 2: 1075..1125, throw 3: 1135..1178)
        h["ball_bsdf"].inputs["Base Color"].default_value = ed.hex_to_linear("#ff1a24")
        h["ball_bsdf"].inputs["Emission Color"].default_value = ed.hex_to_linear("#ff1a24")
        h["ball_bsdf"].inputs["Emission Strength"].default_value = 4.5
        if 1020 <= f <= 1068:
            bu = (f - 1020) / 48.0
            h["ball"].location = Vector((p2.lerp(2.7, -4.5, bu), p2.lerp(0.0, by - 0.55, bu), 1.25))
            k_throw = True
        elif 1075 <= f <= 1125:
            bu = (f - 1075) / 50.0
            h["ball"].location = Vector((p2.lerp(2.7, -4.5, bu), p2.lerp(0.0, by + 0.55, bu), 1.18))
            k_throw = True
        elif 1135 <= f <= 1180:
            bu = (f - 1135) / 45.0
            h["ball"].location = Vector((p2.lerp(2.7, -4.5, bu), p2.lerp(0.0, by - 0.45, bu), 1.32))
            k_throw = True
        else:
            h["ball"].location = Vector((2.6, 0.0, 1.35))
            k_throw = False

        p2.pose_run_cycle(brian, (f - 1016) * 0.55, stride=42, arm=48, lean=26)
        cc.pose_joint(kyle, "lean", (22 if k_throw else -14, 0, -24 if k_throw else 22))
        cc.pose_joint(kyle, "shoulder_R", (-92 if k_throw else -135, 22, -10))
        p2.animate_eye_wisps(h["k_wisps"], f, visible=True, scale_mult=1.3)
        p2.apply_lipsync_face(brian, "terror", "brian", f, ls)
        cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=14.5)

        if f <= 1096:
            # Cut briefly onto Josh shouting from sideline (1026..1062), then wide barrage!
            if 1026 <= f <= 1062:
                p2.set_cam(cam, (-5.4, 0.35, 1.38), (-7.6, 2.2, 1.38), lens=44.0, dof_fstop=2.2, f=f)
            else:
                p2.set_cam(cam, (-1.2, -5.6, 1.32), (0.3, 0.2, 1.18), lens=32.0, dof_fstop=2.8, roll_deg=-2.5,
                           shake_amp=p2.exp_shake(f, 1065, 0.022, 6.0), f=f)
        else:
            # Dynamic low tracking shot on Brian dodging!
            p2.set_cam(cam, (-4.6, by - 2.6, 1.12), (-1.2, by * 0.4, 1.18), lens=32.0, dof_fstop=2.6, roll_deg=3.5,
                       shake_amp=p2.exp_shake(f, 1118, 0.025, 6.0) + p2.exp_shake(f, 1172, 0.028, 6.0), f=f)
        p2.set_comp_fx(h["comp"], disp=0.008, bloom_str=0.52)

    elif f <= 1326:
        # === ANIME SLOW-MO BULLET TIME: `INT 12` COOLDOWN REALIZATION! (L61 Thought!) ===
        h["ov_main"].data.energy = 420.0  # Dramatic dark focus!
        # Kyle's red eye-flames FLICKER WEAKLY after throw #3 (cooldown exposed!)
        flicker = 0.22 + 0.30 * (1 if (f % 7 < 2) else 0)
        h["red_rim"].data.energy = 160.0 * flicker
        p2.animate_eye_wisps(h["k_wisps"], f, visible=(f % 5 != 0), scale_mult=flicker)
        p2.animate_eye_wisps(h["b_wisps"], f, visible=True, scale_mult=0.85)

        brian["world"].location = Vector((-2.2, 0.2, 0.0))
        kyle["world"].location = Vector((3.0, 0.0, 0.0))
        p2.face_toward(brian, (3.0, 0.0)); p2.face_toward(kyle, (-2.2, 0.2))
        cc.pose_joint(brian, "lean", (14, 0, 0)); cc.pose_joint(brian, "shoulder_R", (-42, 16, 0))
        cc.pose_joint(kyle, "lean", (24, 0, 0))  # Kyle panting momentarily during cooldown!
        p2.look_at_head(brian, (3.0, 0.0, 1.45))

        # Mouth CLOSED (inside-the-head thought!), glowing sharp cyan eyes!
        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=13.5)
        cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=5.5 * flicker)
        h["ball"].location = Vector((-1.75, 0.45, 0.145))  # ball resting right at Brian's feet!
        h["ball_bsdf"].inputs["Base Color"].default_value = ed.hex_to_linear("#26ecff")
        h["ball_bsdf"].inputs["Emission Color"].default_value = ed.hex_to_linear("#26ecff")
        h["ball_bsdf"].inputs["Emission Strength"].default_value = 3.5

        h["hud_int"].hide_render = False
        sc = p2.pop_scale(f, 1202, 1.0, dur=12.0)
        h["hud_int"].scale = (sc, sc, sc)
        h["hud_int"].location = Vector((-0.65, 0.10, 1.72))
        h["hud_int"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

        t = p2.smoothstep((f - 1183) / 143.0)
        p2.set_cam(cam, p2.lerp_vec((-1.15, -3.45, 1.32), (-1.45, -2.85, 1.36), t),
                   (-1.25, 0.15, 1.44), lens=38.0, dof_fstop=2.0, f=f)
        p2.set_comp_fx(h["comp"], disp=0.008, bloom_str=0.58)

    else:
        # === COUNTER-THROW ("My turn! Catch!") + 3 SECONDS REMAINING CLIFF! (L62-L64) ===
        brian["world"].location = Vector((-2.2, 0.2, 0.0))
        kyle["world"].location = Vector((3.0, 0.0, 0.0))
        p2.face_toward(brian, (3.0, 0.0)); p2.face_toward(kyle, (-2.2, 0.2))
        p2.animate_eye_wisps(h["b_wisps"], f, visible=True, scale_mult=1.05)
        p2.animate_eye_wisps(h["k_wisps"], f, visible=(f >= 1425), scale_mult=1.35)

        h["ball_bsdf"].inputs["Base Color"].default_value = ed.hex_to_linear("#24ecff")
        h["ball_bsdf"].inputs["Emission Color"].default_value = ed.hex_to_linear("#24ecff")
        h["ball_bsdf"].inputs["Emission Strength"].default_value = 8.0

        if f <= 1418:
            # Brian winds up and HURLS cyan-charged dodgeball straight at Kyle!
            wind = p2.smoothstep((f - 1327) / 52.0)
            thrown = f >= 1392
            if not thrown:
                cc.pose_joint(brian, "lean", (-14 * wind, 0, 26 * wind))
                cc.pose_joint(brian, "shoulder_R", (-138 * wind, 24, 0))
                bpy.context.view_layer.update()
                h["ball"].location = cc.get_hand_world_pos(brian, "R") + Vector((0.06, 0.0, 0.04))
            else:
                bu = p2.clamp01((f - 1392) / 26.0)
                cc.pose_joint(brian, "lean", (24, 0, -24))
                cc.pose_joint(brian, "shoulder_R", (-88, 18, -14))
                h["ball"].location = Vector((p2.lerp(-1.6, 3.0, bu), p2.lerp(0.2, 0.05, bu), 1.32))
            p2.apply_lipsync_face(brian, "smug", "brian", f, ls, sysglow=True, emit_strength=13.0)
            cc.set_canonical_face(kyle, "surprised")
            t = p2.smoothstep((f - 1327) / 91.0)
            p2.set_cam(cam, p2.lerp_vec((-0.65, -2.55, 1.24), (-0.85, -2.25, 1.28), t),
                       (-2.1, 0.2, 1.34), lens=42.0, dof_fstop=2.2, roll_deg=-2.5,
                       shake_amp=p2.exp_shake(f, 1392, 0.028, 7.0), f=f)
            p2.set_comp_fx(h["comp"], disp=0.012, bloom_str=0.58)
        elif f <= 1474:
            # SMACK / GRAZE on Kyle! Kyle reels furious ("Get back here!")
            h["ball"].location = Vector((3.0 + (f - 1418) * 0.14, -0.35 - (f - 1418) * 0.08, 1.42))
            cc.pose_joint(kyle, "lean", (-16, 0, 18))
            cc.pose_joint(kyle, "shoulder_L", (-62, -22, 0)); cc.pose_joint(kyle, "shoulder_R", (-52, 22, 0))
            p2.apply_lipsync_face(kyle, "angryFrown", "kyle", f, ls, redeyes=True, emit_strength=15.0)
            cc.set_canonical_face(brian, "confident_sysglow", emit_strength=12.0)
            p2.set_cam(cam, (1.15, -2.45, 1.26), (3.0, 0.0, 1.38), lens=44.0, dof_fstop=2.2, roll_deg=3.5,
                       shake_amp=p2.exp_shake(f, 1419, 0.042, 8.0), f=f)
            p2.set_comp_fx(h["comp"], disp=0.022 * math.exp(-(f - 1419) / 8.0) + 0.008, bloom_str=0.62)
        else:
            # CLIFF: "Three seconds remaining!" — Countdown 00:03 pulses overhead as Kyle charges & Brian dashes!
            du = p2.clamp01((f - 1475) / 84.0)
            brian["world"].location = Vector((-2.2 - du * 1.4, 0.2 + du * 1.8, 0.0))
            kyle["world"].location = Vector((3.0 - du * 3.4, 0.0 + du * 1.1, 0.0))
            p2.face_toward(brian, (-4.2, 3.2)); p2.face_toward(kyle, (brian["world"].location.x, brian["world"].location.y))
            p2.pose_run_cycle(brian, (f - 1475) * 0.65, stride=46, arm=52, lean=28)
            p2.pose_run_cycle(kyle, (f - 1475) * 0.62, stride=48, arm=54, lean=28)
            cc.set_canonical_face(brian, "confident_sysglow", emit_strength=13.5)
            cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=15.0)
            h["ball"].location = Vector((0, 0, -5))
            h["hud_c03"].hide_render = False
            sc = p2.pop_scale(f, 1479, 1.0, dur=8.0)
            h["hud_c03"].scale = (sc, sc, sc)
            h["hud_c03"].location = Vector((0.0, 0.4, 2.25))
            h["hud_c03"].rotation_euler = Euler((0, 0, 0), "XYZ")
            p2.set_cam(cam, (0.0, -5.2, 1.38), (0.0, 0.5, 1.48), lens=32.0, dof_fstop=2.8, roll_deg=-2.5,
                       shake_amp=p2.exp_shake(f, 1479, 0.025, 8.0), f=f)
            p2.set_comp_fx(h["comp"], disp=0.014, bloom_str=0.60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b3_board" if args.mode == "board" else "b3_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b3_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = "hall" if fr < SPLIT_GYM else "gym"
        if cur_h is None or cur_h["kind"] != need:
            cur_h = setup_hall_scene() if need == "hall" else setup_gym_scene()
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(engine=args.engine, width=w, height=h_px,
                                     samples=18 if args.mode == "board" else args.samples,
                                     exposure=0.12 if need == "hall" else 0.06,
                                     motion_blur=(args.mode == "render"))
        if need == "hall":
            apply_hall_frame(cur_h, fr)
        else:
            apply_gym_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        if fr % 50 == 0 or fr == frames[-1]:
            print(f"[b3 {args.mode} {args.engine}] frame {fr}/{frames[-1]}", flush=True)
    print("[B3_DONE]")


if __name__ == "__main__":
    main()
