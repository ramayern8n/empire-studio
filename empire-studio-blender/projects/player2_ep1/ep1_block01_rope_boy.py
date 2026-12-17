"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 1: 'ROPE BOY' (84.90s · 2547 frames @ 30fps · 1920x1080).
Short 1 arc:
- 1A Hallway Lockers (f 1..575, L9-L14): Kyle & Marcus mock Brian; Marcus angled STRAIGHT at Brian filming;
  upgraded glass Trophy Case gleaming behind; reactive background students!
- 1B Sunlit Cafeteria (f 576..1412, L15-L20): Kyle trips Brian -> Sculta spaghetti tray spills on purple jacket;
  4,200 views trending HUD; Maya warms up & defends Brian; Josh jokes about meatball + hands cookie!
- 1C Nana's Kitchen (f 1413..2068, L21-L25): Cozy warm soup talk; Nana's mysterious 'read the fine print' line!
- 1D Brian's Lived-In Bedroom (f 2069..2547, L26-L28): Inside-the-head wish -> Cyan System Awakening right in front
  of Brian (cleanly seated on bed edge, ZERO clipping, staring STRAIGHT at `[ YES ]` HUD)!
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
AUDIO_DIR = EP1_DIR / "audio"
HUD_DIR = EP1_DIR / "hud"

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
sys.path.insert(0, str(EP1_DIR))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp
import p2_cinema25 as p2

TOTAL_FRAMES = 2547
SPLIT_HOME = 1413  # f 1..1412 = school_hallway_cafeteria.blend | f 1413..2547 = nana_house_brian_room.blend
BOARD_FRAMES = [60, 190, 520, 720, 1040, 1340, 1790, 2410]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b1.json").read_text(encoding="utf8"))
    return _LS


def make_cookie(col, name="Josh_Cookie"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.062, depth=0.018, location=(0, 0, -5))
    ob = bpy.context.active_object
    ob.name = name
    mat = bpy.data.materials.new(f"Mat_{name}")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#c88a42")
        bsdf.inputs["Roughness"].default_value = 0.72
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def make_meatball(col, name="Brian_Meatball"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.044, location=(0, 0, -5))
    ob = bpy.context.active_object
    ob.name = name
    mat = bpy.data.materials.new(f"Mat_{name}")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#6e2418")
        bsdf.inputs["Roughness"].default_value = 0.42
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def setup_school_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.42, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B1_SchoolActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="worried", location=(-4.25, 1.85, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="cocky", location=(-2.75, 1.65, 0.0))
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(-1.85, 0.85, 0.0))
    josh = cc.load_canonical_character("josh", expression="worried", location=(-5.15, 1.20, 0.0))
    maya = cc.load_canonical_character("maya", expression="bigHappy", location=(-4.05, -13.0, 0.0))
    ex1 = cc.load_canonical_character("student_chloe", expression="surprised", location=(1.8, 1.95, 0.0))
    ex2 = cc.load_canonical_character("student_noah", expression="worried", location=(2.6, 1.65, 0.0))
    ex3 = cc.load_canonical_character("student_liam", expression="surprised", location=(-0.8, -10.6, 0.0))

    hairs = {}
    for nm, ch in (("brian", brian), ("kyle", kyle), ("marcus", marcus), ("josh", josh), ("maya", maya), ("ex1", ex1), ("ex2", ex2), ("ex3", ex3)):
        hairs[nm] = cc.enable_hair_motion(ch, wind_amp=0.025, speed=0.16)

    phone = sp.load_prop("prop_smartphone", col, location=(0, 0, -5), scale=1.18, instance_name="B1_MarcusPhone")
    tray = sp.load_prop("prop_spaghetti_tray", col, location=(0, 0, -5), scale=1.22, instance_name="B1_SpaghettiTray")
    cookie = make_cookie(col, "B1_JoshCookie")
    meatball = make_meatball(col, "B1_Meatball")
    hud_phone, _, _ = p2.make_holo_panel(col, "B1_HUD_RopeBoy", HUD_DIR / "b1_phone_ropeboy.png", 0.68, 1.08, emission=2.9)
    hud_phone.hide_render = True

    ed.add_area_light("B1_HallKey", (-4.2, -1.5, 2.5), (-3.2, 1.6, 1.15), energy=360, size=2.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("B1_TrophyGlow", (0.5, -1.2, 2.3), (0.8, 2.2, 1.3), energy=220, size=2.0, color=(1.0, 0.94, 0.82))
    ed.add_area_light("B1_CafeKey", (-2.6, -16.6, 2.8), (-2.6, -13.0, 1.0), energy=450, size=2.6, color=(1.0, 0.97, 0.92))
    ed.add_area_light("B1_CafeMayaRim", (-5.4, -11.5, 2.4), (-3.5, -13.1, 1.2), energy=240, size=1.8, color=(1.0, 0.92, 0.78))

    cam = ed.create_camera("Cam_B1School", (-4.9, -1.65, 1.12), (-2.35, 1.68, 1.24), lens=32.0, dof_fstop=3.0)
    return {
        "kind": "school", "cam": cam, "comp": comp, "col": col, "hairs": hairs,
        "brian": brian, "kyle": kyle, "marcus": marcus, "josh": josh, "maya": maya,
        "ex1": ex1, "ex2": ex2, "ex3": ex3,
        "phone": phone, "tray": tray, "cookie": cookie, "meatball": meatball, "hud_phone": hud_phone,
    }


def apply_school_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, marcus, josh, maya = h["brian"], h["kyle"], h["marcus"], h["josh"], h["maya"]
    ex1, ex2, ex3 = h["ex1"], h["ex2"], h["ex3"]
    cam = h["cam"]

    if f <= 575:
        # === SCENE 1A: SCHOOL HALLWAY LOCKERS (L9-L14) ===
        p2.set_visibility_tree(maya["world"], False)
        p2.set_visibility_tree(ex3["world"], False)
        p2.set_visibility_tree(h["tray"], False)
        h["cookie"].hide_render = True
        h["meatball"].hide_render = True
        h["hud_phone"].hide_render = True
        p2.set_visibility_tree(h["phone"], True)
        for ch in (brian, kyle, marcus, josh, ex1, ex2):
            p2.set_visibility_tree(ch["world"], True)
            p2.reset_pose(ch)

        # Base positions
        bx, by = -4.25, 1.85
        kx, ky = -2.75, 1.65
        mx, my = -1.85, 0.85
        jx, jy = -5.15, 1.20
        if f >= 482:
            # Comedy tug beat: Brian tries walking left-forward while Kyle holds his backpack!
            bx = -4.25 - 0.14 * math.sin((f - 482) * 0.28)
            kx = -3.35
        brian["world"].location = Vector((bx, by, 0.0))
        kyle["world"].location = Vector((kx, ky, 0.0))
        marcus["world"].location = Vector((mx, my, 0.0))
        josh["world"].location = Vector((jx, jy, 0.0))
        ex1["world"].location = Vector((1.8, 1.95, 0.0))
        ex2["world"].location = Vector((2.6, 1.65, 0.0))

        # Mathematically locked anime eye-lines (Marcus aims STRAIGHT AT BRIAN!)
        p2.face_toward(brian, (kx, ky), offset_deg=-8)
        p2.face_toward(kyle, (bx, by), offset_deg=6)
        p2.face_toward(marcus, (bx, by), offset_deg=0)
        p2.face_toward(josh, (bx, by) if (409 <= f <= 481) else (kx, ky), offset_deg=-6)
        p2.face_toward(ex1, (-3.4, 1.7)); p2.face_toward(ex2, (-3.4, 1.7))

        # Living poses & dialogue gestures
        if f >= 482:
            p2.pose_walk_cycle(brian, (f - 482) * 0.34, stride=26, arm=24)
            p2.pose_idle_alive(kyle, f, mood="cocky", talking=False)
            cc.pose_joint(kyle, "shoulder_L", (-68, -16, 10)); cc.pose_joint(kyle, "fore_L", (-14, 0, 0))
        else:
            p2.pose_idle_alive(brian, f, seed=1.1, mood="scared", talking=(261 <= f <= 334))
            p2.pose_idle_alive(kyle, f, seed=2.3, mood="cocky", talking=(15 <= f <= 122 or 340 <= f <= 404))
            if f < 340:
                cc.pose_joint(kyle, "shoulder_R", (-74, 18, -14)); cc.pose_joint(kyle, "fore_R", (-20, 0, 0))
        p2.pose_idle_alive(josh, f, seed=3.7, mood="scared", talking=(413 <= f <= 479))
        # Marcus filming straight at Brian with energetic bounce while laughing
        bounce = 4.0 * math.sin(f * 0.45) if (128 <= f <= 253) else 0.0
        cc.pose_joint(marcus, "lean", (6 + bounce * 0.5, 0, 0))
        cc.pose_joint(marcus, "shoulder_R", (-76, 10, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))
        cc.pose_joint(marcus, "shoulder_L", (-52, -16, 12)); cc.pose_joint(marcus, "fore_L", (-42, 0, 0))
        p2.pose_idle_alive(ex1, f, seed=5.1, mood="scared")
        p2.pose_idle_alive(ex2, f, seed=6.4, mood="neutral")

        # Head look-at
        p2.look_at_head(brian, (jx, jy, 1.48) if (409 <= f <= 481) else (kx, ky, 1.54))
        p2.look_at_head(kyle, (bx, by, 1.48))
        p2.look_at_head(marcus, (bx, by, 1.45))
        p2.look_at_head(josh, (bx, by, 1.48) if (409 <= f <= 481) else (kx, ky, 1.52))
        p2.look_at_head(ex1, (-3.4, 1.7, 1.48)); p2.look_at_head(ex2, (-3.4, 1.7, 1.48))

        # Lip-sync & rich emotional faces
        b_expr = "doneStare" if f >= 482 else ("playful" if 261 <= f <= 334 else "worried")
        k_expr = "smug" if (340 <= f <= 404 or f >= 482) else "cocky"
        m_expr = "laughChevron" if (128 <= f <= 253) else "bigHappy"
        p2.apply_lipsync_face(brian, b_expr, "brian", f, ls)
        p2.apply_lipsync_face(kyle, k_expr, "kyle", f, ls)
        p2.apply_lipsync_face(marcus, m_expr, "marcus", f, ls)
        p2.apply_lipsync_face(josh, "worried", "josh", f, ls)
        cc.set_canonical_face(ex1, "surprised" if f < 300 else "worried")
        cc.set_canonical_face(ex2, "worried" if f < 250 else "surprised")

        bpy.context.view_layer.update()
        hp = cc.get_hand_world_pos(marcus, "R")
        h["phone"].location = hp + Vector((-0.05, 0.03, 0.04))
        h["phone"].rotation_euler = Euler((0, 0, math.radians(p2.angle_to_target((mx, my), (bx, by)))), "XYZ")

        # Anime Camera Choreography (cuts every ~2-3s!)
        if f <= 125:
            t = p2.smoothstep((f - 1) / 124.0)
            p2.set_cam(cam, p2.lerp_vec((-5.45, -1.95, 1.14), (-5.10, -1.55, 1.18), t),
                       (-2.85, 1.68, 1.24), lens=30.0, dof_fstop=3.2, roll_deg=1.5, f=f)
        elif f <= 256:
            # Cut onto Marcus laughing & aiming smartphone STRAIGHT AT BRIAN!
            t = p2.smoothstep((f - 126) / 130.0)
            p2.set_cam(cam, p2.lerp_vec((-3.55, -0.85, 1.26), (-3.30, -0.60, 1.28), t),
                       (-2.05, 0.95, 1.32), lens=44.0, dof_fstop=2.4,
                       shake_amp=p2.exp_shake(f, 128, 0.015, 6.0), f=f)
        elif f <= 337:
            # OTS over Kyle's right shoulder onto Brian forced-smiling!
            t = p2.smoothstep((f - 257) / 80.0)
            p2.set_cam(cam, p2.lerp_vec((-2.15, 0.55, 1.38), (-2.35, 0.72, 1.36), t),
                       (-4.25, 1.85, 1.36), lens=48.0, dof_fstop=2.2, f=f)
        elif f <= 408:
            # Tight intimidating low-angle close-up on Kyle's smug smirk!
            t = p2.smoothstep((f - 338) / 70.0)
            p2.set_cam(cam, p2.lerp_vec((-4.15, 0.55, 1.16), (-3.85, 0.85, 1.22), t),
                       (-2.75, 1.65, 1.44), lens=54.0, dof_fstop=2.0, roll_deg=2.2, f=f)
        elif f <= 481:
            # Intimate two-shot on Josh whispering to Brian
            t = p2.smoothstep((f - 409) / 72.0)
            p2.set_cam(cam, p2.lerp_vec((-4.65, -0.75, 1.34), (-4.55, -0.55, 1.34), t),
                       (-4.68, 1.52, 1.36), lens=46.0, dof_fstop=2.4, f=f)
        else:
            # Pull-back comedy reveal: Brian walking in place while Kyle holds his backpack!
            t = p2.smoothstep((f - 482) / 93.0)
            p2.set_cam(cam, p2.lerp_vec((-4.65, -1.65, 1.22), (-4.95, -2.05, 1.28), t),
                       (-3.55, 1.65, 1.24), lens=34.0, dof_fstop=3.2, f=f)

        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.42)

    else:
        # === SCENE 1B: SUNLIT CAFETERIA (f 576..1412, L15-L20) ===
        for ch in (brian, kyle, marcus, josh, maya, ex1, ex3):
            p2.set_visibility_tree(ch["world"], True)
            p2.reset_pose(ch)
        p2.set_visibility_tree(ex2["world"], False)
        p2.set_visibility_tree(h["tray"], True)

        # Reactive cafeteria background extras: ex1 cleanly SEATED on CafeBenchA_0 (X=-5.75, Y=-11.38, top Z=0.48 -> root Z=-0.08)!
        ex1["world"].location = Vector((-5.75, -11.38, -0.08))
        ex1["world"].rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
        p2.pose_seated(ex1, lean_x=2.0, arms_table=False)
        p2.look_at_head(ex1, (-3.2, -13.1, 1.38), max_yaw=30.0)
        ex3["world"].location = Vector((-0.6, -10.8, 0.0))
        p2.face_toward(ex3, (-2.9, -13.1))
        p2.pose_idle_alive(ex3, f, seed=7.1, mood="excited")

        if f <= 660:
            # Kyle casually trips Brian -> spaghetti tray flies onto the floor at f=635!
            u = p2.clamp01((f - 576) / 60.0)
            bx, by = p2.lerp(-3.55, -2.95, u), p2.lerp(-12.5, -13.1, u)
            brian["world"].location = Vector((bx, by, 0.0))
            kyle["world"].location = Vector((-1.95, -12.6, 0.0))
            marcus["world"].location = Vector((-1.35, -11.9, 0.0))
            josh["world"].location = Vector((-4.55, -12.4, 0.0))
            p2.set_visibility_tree(maya["world"], False)

            p2.face_toward(brian, (-2.4, -14.4))
            p2.face_toward(kyle, (bx, by))
            p2.face_toward(marcus, (bx, by))
            p2.face_toward(josh, (bx, by))

            if f < 620:
                p2.pose_walk_cycle(brian, (f - 576) * 0.24, stride=20, arm=12)
                cc.pose_joint(brian, "shoulder_L", (-52, -8, 0)); cc.pose_joint(brian, "fore_L", (-38, 0, 0))
                cc.pose_joint(brian, "shoulder_R", (-52, 8, 0)); cc.pose_joint(brian, "fore_R", (-38, 0, 0))
                p2.pose_idle_alive(kyle, f, mood="cocky", talking=(591 <= f <= 649))
                cc.pose_joint(kyle, "hip_L", (-42, 0, 18))  # sticking foot out!
                bpy.context.view_layer.update()
                h["tray"].location = (cc.get_hand_world_pos(brian, "L") + cc.get_hand_world_pos(brian, "R")) * 0.5 + Vector((0, -0.10, 0.06))
                h["tray"].rotation_euler = Euler((0, 0, math.radians(15)), "XYZ")
                b_expr = "neutralTalk"
            else:
                # Slip & splatter impact!
                s = p2.ease_out((f - 620) / 22.0)
                cc.pose_joint(brian, "lean", (36 * s, 0, 12 * s))
                cc.pose_joint(brian, "shoulder_L", (-92 * s, -22, 0)); cc.pose_joint(brian, "shoulder_R", (-92 * s, 22, 0))
                p2.pose_idle_alive(kyle, f, mood="cocky", talking=(591 <= f <= 649))
                h["tray"].location = Vector((p2.lerp(-3.0, -2.85, s), p2.lerp(-13.3, -13.95, s), p2.lerp(0.95, 0.02, s * s)))
                h["tray"].rotation_euler = Euler((math.radians(14 * (1 - s)), math.radians(18 * (1 - s)), math.radians(28)), "XYZ")
                b_expr = "hollowShock"

            p2.apply_lipsync_face(brian, b_expr, "brian", f, ls)
            p2.apply_lipsync_face(kyle, "cocky", "kyle", f, ls)
            cc.set_canonical_face(marcus, "laughChevron")
            cc.set_canonical_face(josh, "surprised")
            cc.set_canonical_face(ex1, "surprised"); cc.set_canonical_face(ex3, "laugh")
            h["cookie"].hide_render = True; h["meatball"].hide_render = True; h["hud_phone"].hide_render = True
            p2.set_visibility_tree(h["phone"], False)
            p2.set_cam(cam, (-2.65, -16.2, 1.32), (-2.65, -13.0, 1.02), lens=34.0, dof_fstop=2.8,
                       shake_amp=p2.exp_shake(f, 635, 0.030, 6.0), f=f)

        elif f <= 952:
            # Deadpan Brian over spilled spaghetti (661..802) -> Marcus & Kyle viral Rope Boy clip HUD (803..952)
            brian["world"].location = Vector((-2.95, -13.1, 0.0))
            kyle["world"].location = Vector((-1.25, -12.1, 0.0))
            marcus["world"].location = Vector((-2.05, -11.75, 0.0))
            josh["world"].location = Vector((-4.25, -12.8, 0.0))
            p2.set_visibility_tree(maya["world"], False)

            p2.face_toward(brian, (-2.85, -14.2))
            p2.face_toward(kyle, (-2.95, -13.1))
            p2.face_toward(marcus, (-2.95, -13.1))
            p2.face_toward(josh, (-2.95, -13.1))

            p2.pose_idle_alive(brian, f, mood="sad")
            cc.pose_joint(brian, "lean", (18, 0, 0)); cc.pose_joint(brian, "head", (24, 0, 0))
            p2.pose_idle_alive(kyle, f, mood="cocky")
            p2.pose_idle_alive(marcus, f, mood="excited", talking=(807 <= f <= 945))
            cc.pose_joint(marcus, "shoulder_R", (-74, 14, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))
            p2.pose_idle_alive(josh, f, mood="scared")

            h["tray"].location = Vector((-2.85, -13.95, 0.02))
            h["tray"].rotation_euler = Euler((0, 0, math.radians(28)), "XYZ")
            h["meatball"].hide_render = False
            h["meatball"].location = Vector((-2.95, -13.10, 1.72))  # tiny hilarious meatball on Brian's head!
            h["cookie"].hide_render = True

            p2.set_visibility_tree(h["phone"], True)
            bpy.context.view_layer.update()
            h["phone"].location = cc.get_hand_world_pos(marcus, "R") + Vector((-0.04, -0.02, 0.05))
            h["phone"].rotation_euler = Euler((0, 0, math.radians(-20)), "XYZ")

            cc.set_canonical_face(brian, "doneStare")
            cc.set_canonical_face(kyle, "laughChevron")
            p2.apply_lipsync_face(marcus, "bigHappy", "marcus", f, ls)
            cc.set_canonical_face(josh, "worried")
            cc.set_canonical_face(ex1, "worried"); cc.set_canonical_face(ex3, "laugh")

            if f <= 802:
                h["hud_phone"].hide_render = True
                t = p2.smoothstep((f - 661) / 141.0)
                p2.set_cam(cam, p2.lerp_vec((-2.85, -16.55, 1.36), (-2.90, -15.85, 1.28), t),
                           (-2.90, -13.45, 0.72), lens=34.0, dof_fstop=2.8, f=f)
            else:
                h["hud_phone"].hide_render = False
                sc = p2.pop_scale(f, 807, 1.0, dur=10.0)
                h["hud_phone"].location = Vector((-0.82, -13.15, 1.42))
                h["hud_phone"].rotation_euler = Euler((0, 0, math.radians(-16)), "XYZ")
                h["hud_phone"].scale = (sc, sc, sc)
                t = p2.smoothstep((f - 803) / 149.0)
                p2.set_cam(cam, p2.lerp_vec((-1.75, -15.2, 1.38), (-1.55, -14.7, 1.40), t),
                           (-1.45, -12.3, 1.32), lens=38.0, dof_fstop=2.6, f=f)

        else:
            # Maya warmly defends Brian (953..1257) + Josh meatball joke & cookie (1258..1412)
            h["hud_phone"].hide_render = True
            p2.set_visibility_tree(h["phone"], False)
            p2.set_visibility_tree(maya["world"], True)
            p2.set_visibility_tree(kyle["world"], True); p2.set_visibility_tree(marcus["world"], True)

            brian["world"].location = Vector((-2.95, -13.1, 0.0))
            maya["world"].location = Vector((-4.05, -13.0, 0.0))
            josh["world"].location = Vector((-2.05, -13.35, 0.0))
            kyle["world"].location = Vector((-1.15, -11.4, 0.0))
            marcus["world"].location = Vector((-1.95, -11.1, 0.0))

            p2.face_toward(maya, (-2.95, -13.1), offset_deg=-16)
            p2.face_toward(brian, (-2.05, -13.35) if f >= 1258 else (-4.05, -13.0), offset_deg=16 if f < 1258 else -22)
            p2.face_toward(josh, (-2.95, -13.1), offset_deg=22)
            p2.face_toward(kyle, (-2.95, -13.1)); p2.face_toward(marcus, (-2.95, -13.1))

            p2.pose_idle_alive(maya, f, seed=1.5, mood="neutral", talking=(958 <= f <= 1128))
            p2.pose_idle_alive(brian, f, seed=2.2, mood="excited" if (1135 <= f <= 1253) else "neutral", talking=(1135 <= f <= 1253))
            p2.pose_idle_alive(josh, f, seed=3.1, mood="neutral", talking=(1261 <= f <= 1399))
            p2.pose_idle_alive(kyle, f, mood="cocky"); p2.pose_idle_alive(marcus, f, mood="neutral")
            if f >= 1330:
                # Josh extends cookie toward Brian!
                cc.pose_joint(josh, "shoulder_L", (-64, -12, 8)); cc.pose_joint(josh, "fore_L", (-24, 0, 0))

            p2.look_at_head(maya, (-2.95, -13.1, 1.48))
            p2.look_at_head(brian, (-2.05, -13.35, 1.48) if f >= 1258 else (-4.05, -13.0, 1.48))
            p2.look_at_head(josh, (-2.95, -13.1, 1.62))  # eyeing the meatball on Brian's head!

            b_expr = "embarrassed" if (1030 <= f <= 1257) else ("surprised" if f >= 1290 else "sad")
            p2.apply_lipsync_face(maya, "bigHappy", "maya", f, ls)
            p2.apply_lipsync_face(brian, b_expr, "brian", f, ls)
            p2.apply_lipsync_face(josh, "playful" if f < 1340 else "wink", "josh", f, ls)
            cc.set_canonical_face(kyle, "smug"); cc.set_canonical_face(marcus, "bigHappy")
            cc.set_canonical_face(ex1, "bigHappy"); cc.set_canonical_face(ex3, "neutralTalk")

            h["tray"].location = Vector((-2.85, -13.95, 0.02))
            h["meatball"].hide_render = False
            h["meatball"].location = Vector((-2.95, -13.10, 1.72))
            bpy.context.view_layer.update()
            if f >= 1320:
                h["cookie"].hide_render = False
                h["cookie"].location = cc.get_hand_world_pos(josh, "L") + Vector((-0.05, 0.0, 0.02))
            else:
                h["cookie"].hide_render = True

            if f <= 1131:
                # Warm Maya 2-shot
                t = p2.smoothstep((f - 953) / 178.0)
                p2.set_cam(cam, p2.lerp_vec((-3.35, -16.45, 1.38), (-3.55, -15.95, 1.38), t),
                           (-3.52, -13.05, 1.30), lens=34.0, dof_fstop=2.4, f=f)
            elif f <= 1257:
                # Cute flustered Brian close-up
                t = p2.smoothstep((f - 1132) / 125.0)
                p2.set_cam(cam, p2.lerp_vec((-3.75, -15.05, 1.36), (-3.55, -14.75, 1.38), t),
                           (-2.95, -13.10, 1.42), lens=50.0, dof_fstop=2.0, f=f)
            else:
                # Comedy two-shot: Josh pointing at meatball & sliding cookie!
                t = p2.smoothstep((f - 1258) / 154.0)
                p2.set_cam(cam, p2.lerp_vec((-2.45, -15.55, 1.38), (-2.55, -15.05, 1.40), t),
                           (-2.50, -13.20, 1.38), lens=42.0, dof_fstop=2.4, f=f)

        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.44)


def setup_home_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.36, rot_z_deg=35, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("B1_HomeActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="sad", location=(-1.28, 0.35, 0.04), rot_z_deg=90)
    nana = cc.load_canonical_character("nana", expression="calm", location=(1.28, 0.35, 0.04), rot_z_deg=-90)
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.028, speed=0.18)
    n_hair = cc.enable_hair_motion(nana, wind_amp=0.015, speed=0.14)

    hud_yes, _, hud_emit = p2.make_holo_panel(col, "B1_HUD_Accept", HUD_DIR / "b1_accept_yesno.png", 1.36, 0.71, emission=3.5)
    hud_yes.location = Vector((15.42, 0.96, 1.36))
    hud_yes.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    hud_yes.hide_render = True

    # Floating cyan voxels for System awakening!
    mat_v = p2.make_emissive_mat("Mat_B1RoomVox", "#26ecff", strength=18.0, alpha=0.88)
    rng = random.Random(42)
    voxels = []
    for i in range(28):
        pos = Vector((14.2 + rng.uniform(-0.8, 2.2), rng.uniform(-0.4, 2.0), rng.uniform(0.4, 2.2)))
        bpy.ops.mesh.primitive_cube_add(size=rng.uniform(0.014, 0.032), location=pos)
        v = bpy.context.active_object; v.name = f"B1_Vox_{i}"; v.visible_shadow = False; v.data.materials.append(mat_v)
        for c in list(v.users_collection): c.objects.unlink(v)
        col.objects.link(v)
        v.hide_render = True
        voxels.append((v, pos, rng.uniform(0.4, 1.2), rng.uniform(0, 6.28)))

    ed.add_area_light("B1_NanaWarm", (0.2, -1.8, 2.2), (0.3, 0.4, 1.1), energy=260, size=1.8, color=(1.0, 0.88, 0.70))
    ed.add_area_light("B1_NanaRim", (2.4, 1.8, 2.2), (1.28, 0.35, 1.25), energy=180, size=1.4, color=(1.0, 0.84, 0.62))
    sys_light = ed.add_area_light("B1_RoomSysGlow", (15.35, 0.45, 1.40), (13.62, 1.15, 1.15), energy=0.0, size=1.4, color=(0.18, 0.88, 1.0))
    ed.add_area_light("B1_BedLamp", (14.0, 2.5, 1.5), (14.6, 1.2, 1.0), energy=140, size=0.9, color=(1.0, 0.82, 0.56))
    ed.add_area_light("B1_BedPurple", (17.5, 0.6, 1.6), (15.2, 1.1, 1.2), energy=140, size=1.3, color=(0.64, 0.35, 1.0))

    cam = ed.create_camera("Cam_B1Home", (-2.15, -1.45, 1.48), (0.95, 1.45, 1.28), lens=36.0, dof_fstop=2.6)
    return {
        "kind": "home", "cam": cam, "comp": comp, "col": col,
        "brian": brian, "nana": nana, "b_hair": b_hair, "n_hair": n_hair,
        "hud_yes": hud_yes, "hud_emit": hud_emit, "voxels": voxels, "sys_light": sys_light,
    }


def apply_home_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, nana, cam = h["brian"], h["nana"], h["cam"]

    if f <= 2068:
        # === SCENE 1C: NANA'S WARM KITCHEN (f 1413..2068, L21-L25) ===
        p2.set_visibility_tree(nana["world"], True)
        h["hud_yes"].hide_render = True
        h["sys_light"].data.energy = 0.0
        for v, _, _, _ in h["voxels"]:
            v.hide_render = True

        brian["world"].location = Vector((-1.28, 0.35, -0.10))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
        nana["world"].location = Vector((1.28, 0.35, -0.10))
        nana["world"].rotation_euler = Euler((0, 0, math.radians(-90)), "XYZ")

        p2.reset_pose(brian); p2.reset_pose(nana)
        p2.pose_seated(brian, lean_x=14.0 if f < 1865 else 6.0, arms_table=True)
        p2.pose_seated(nana, lean_x=6.0, arms_table=True)
        # Subtle wise hand gesture from Nana during Three Rules
        if 1557 <= f <= 1859:
            g = math.sin((f - 1557) * 0.14) * 10.0
            cc.pose_joint(nana, "shoulder_L", (-38 + g, -10, 0)); cc.pose_joint(nana, "fore_L", (-42, 0, 0))

        # Head look-at: Brian stares down at soup until Nana says 'game' -> snaps up confused!
        if f < 1865:
            cc.pose_joint(brian, "head", (18 + 2 * math.sin(f * 0.08), 0, 0))
        else:
            p2.look_at_head(brian, (1.28, 0.35, 1.38))
        p2.look_at_head(nana, (-1.28, 0.35, 1.34))

        b_expr = "surprised" if (1869 <= f <= 1998) else ("worried" if f >= 1999 else "sad")
        n_expr = "bigHappy" if f >= 2006 else ("wink" if 1785 <= f <= 1862 else "calm")
        p2.apply_lipsync_face(brian, b_expr, "brian", f, ls)
        p2.apply_lipsync_face(nana, n_expr, "nana", f, ls)

        if f <= 1490:
            t = p2.smoothstep((f - 1413) / 77.0)
            p2.set_cam(cam, p2.lerp_vec((-2.05, -1.65, 1.48), (-1.75, -1.55, 1.46), t),
                       (0.35, 0.45, 1.24), lens=36.0, dof_fstop=2.6, f=f)
        elif f <= 1552:
            # OTS over Nana onto Brian quiet
            t = p2.smoothstep((f - 1491) / 61.0)
            p2.set_cam(cam, p2.lerp_vec((1.65, -0.55, 1.46), (1.45, -0.45, 1.44), t),
                       (-1.28, 0.35, 1.22), lens=48.0, dof_fstop=2.2, f=f)
        elif f <= 1720:
            # OTS over Brian onto Nana speaking Three Rules
            t = p2.smoothstep((f - 1553) / 167.0)
            p2.set_cam(cam, p2.lerp_vec((-1.75, -0.55, 1.44), (-1.45, -0.42, 1.42), t),
                       (1.28, 0.35, 1.30), lens=46.0, dof_fstop=2.2, f=f)
        elif f <= 1864:
            # Dramatic warm medium close-up onto Nana's knowing wink + gourmet table & sunny kitchen window behind!
            t = p2.smoothstep((f - 1721) / 143.0)
            p2.set_cam(cam, p2.lerp_vec((-0.95, -1.55, 1.42), (-0.55, -1.25, 1.40), t),
                       (1.05, 0.35, 1.32), lens=42.0, dof_fstop=2.2, f=f)
        elif f <= 2002:
            # Reverse onto Brian snapping up puzzled!
            t = p2.smoothstep((f - 1865) / 137.0)
            p2.set_cam(cam, p2.lerp_vec((0.45, -0.65, 1.40), (0.20, -0.50, 1.38), t),
                       (-1.28, 0.35, 1.32), lens=50.0, dof_fstop=2.0, f=f)
        else:
            # Warm smile Nana: "Eat your soup."
            t = p2.smoothstep((f - 2003) / 65.0)
            p2.set_cam(cam, p2.lerp_vec((-0.35, -0.70, 1.38), (-0.15, -0.55, 1.38), t),
                       (1.28, 0.35, 1.32), lens=52.0, dof_fstop=2.0, f=f)

        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.45)

    else:
        # === SCENE 1D: BRIAN'S LIVED-IN DARK BEDROOM — SYSTEM AWAKENING CLIFF (f 2069..2547, L26-L28) ===
        p2.set_visibility_tree(nana["world"], False)
        # Brian seated FLUSH ON TOP of mattress edge (X=13.28 inside mattress X=11.95..13.45, Z=+0.08 -> thighs rest at Z=0.64m on blanket!)
        brian["world"].location = Vector((13.28, 1.15, 0.08))
        p2.reset_pose(brian)
        p2.pose_seated(brian, lean_x=8.0, arms_table=False)
        p2.face_toward(brian, (15.42, 0.96), offset_deg=-14)

        awake = f >= 2308
        if not awake:
            # Inside-the-head quiet wish (mouth closed!)
            cc.pose_joint(brian, "shoulder_L", (-14, -10, 0)); cc.pose_joint(brian, "fore_L", (-24, 0, 0))
            cc.pose_joint(brian, "shoulder_R", (-14, 10, 0)); cc.pose_joint(brian, "fore_R", (-24, 0, 0))
            cc.pose_joint(brian, "head", (8 + 2.5 * math.sin(f * 0.06), 0, -6))
            cc.set_canonical_face(brian, "sad" if f < 2240 else "calm")
            h["hud_yes"].hide_render = True
            h["sys_light"].data.energy = 0.0
            for v, _, _, _ in h["voxels"]:
                v.hide_render = True
            for m in h["b_hair"]:
                m.height = 0.022
            t = p2.smoothstep((f - 2069) / 238.0)
            # Slow anime sweep across lived-in teen bedroom (posters, starry moon window, PC desk) onto Brian!
            p2.set_cam(cam, p2.lerp_vec((15.45, -2.25, 1.48), (14.45, -1.65, 1.38), t),
                       p2.lerp_vec((14.65, 1.15, 1.28), (13.95, 1.15, 1.26), t), lens=32.0, dof_fstop=2.8, f=f)
            p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.46)
        else:
            # SYSTEM IGNITION! Hologram materializes right in front of Brian's eyes!
            p_aw = p2.ease_out((f - 2308) / 22.0)
            h["hud_yes"].hide_render = False
            sc = p2.pop_scale(f, 2308, 1.0, dur=12.0)
            h["hud_yes"].scale = (sc, sc, sc)
            h["hud_yes"].location = Vector((15.42, 0.96, 1.36 + 0.022 * math.sin(f * 0.10)))
            h["sys_light"].data.energy = 270.0 * p_aw

            for v, p0, spd, ph in h["voxels"]:
                v.hide_render = False
                v.location = p0 + Vector((0.03 * math.sin(f * 0.06 + ph), 0.03 * math.cos(f * 0.05 + ph), ((f - 2308) * 0.005 * spd) % 1.4))

            # Brian leans forward in awe reaching toward [ YES ] staring STRAIGHT AT the HUD!
            reach = p2.smoothstep((f - 2345) / 55.0)
            cc.pose_joint(brian, "lean", (10.0 + 4.0 * reach, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (-26, -12, 0)); cc.pose_joint(brian, "fore_L", (-38, 0, 0))
            cc.pose_joint(brian, "shoulder_R", (-24 - 52 * reach, 14, -8))
            cc.pose_joint(brian, "fore_R", (-38 + 20 * reach, 0, 0))
            p2.look_at_head(brian, (15.42, 0.96, 1.36))

            use_glow = f >= 2320
            b_expr = "surprised" if (2470 <= f <= 2515) else "amazed"
            p2.apply_lipsync_face(brian, b_expr, "brian", f, ls, sysglow=use_glow, emit_strength=11.0)
            for m in h["b_hair"]:
                m.height = 0.042 + 0.015 * math.exp(-(f - 2308) / 14.0)

            glitch = 0.022 * math.exp(-(f - 2308) / 9.0) + 0.007
            p2.set_comp_fx(h["comp"], disp=glitch, bloom_str=0.58)

            if f <= 2468:
                # Anime 3/4 reverse push: BOTH Brian's amazed 3/4 face (left) looking STRAIGHT AT System HUD (right) + starry moon window!
                t = p2.smoothstep((f - 2308) / 160.0)
                p2.set_cam(cam, p2.lerp_vec((15.25, -1.95, 1.38), (15.05, -1.65, 1.36), t),
                           (14.68, 1.05, 1.28), lens=32.0, dof_fstop=2.8,
                           shake_amp=p2.exp_shake(f, 2308, 0.024, 7.0), f=f)
            else:
                # Tight dramatic cliff push into Brian's cyan-lit amazed face ("...Who's there?!")
                t = p2.smoothstep((f - 2469) / 78.0)
                p2.set_cam(cam, p2.lerp_vec((14.95, -0.45, 1.32), (14.68, -0.15, 1.32), t),
                           (13.62, 1.15, 1.24), lens=50.0, dof_fstop=1.9, f=f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b1_board" if args.mode == "board" else "b1_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b1_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = "school" if fr < SPLIT_HOME else "home"
        if cur_h is None or cur_h["kind"] != need:
            cur_h = setup_school_scene() if need == "school" else setup_home_scene()
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(engine=args.engine, width=w, height=h_px,
                                     samples=18 if args.mode == "board" else args.samples,
                                     exposure=0.14 if need == "school" else 0.14,
                                     motion_blur=(args.mode == "render"))
        if need == "school":
            apply_school_frame(cur_h, fr)
        else:
            apply_home_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        if fr % 50 == 0 or fr == frames[-1]:
            print(f"[b1 {args.mode} {args.engine}] frame {fr}/{frames[-1]}", flush=True)
    print("[B1_DONE]")


if __name__ == "__main__":
    main()
