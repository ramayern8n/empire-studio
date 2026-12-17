"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 5: 'PAYBACK' (47.43s · 1423 frames @ 30fps · 1920x1080).
Short 5 arc:
- 5A Sunlit Cafeteria Payback (f 1..478, L79-L83): Kyle sticks his foot out -> Brian calmly vaults OVER it ->
  Kyle faceplants right into the Sculta spaghetti tray! Marcus laughs filming!
- 5B 360 School Courtyard Gate-to-Gate Race (f 479..1423, L84-L91):
  * School crowd lining walkway, Marcus filming live, Maya watching warmly!
  * Brian activates `SKILL: OVERCLOCK` -> supersonic cyan Mach trail rockets past panicked Kyle!
  * Crowd cheers "BRIAN! BRIAN!" -> 1s quiet lonely shot of Kyle on grass with dimmed eyes ->
  * Cliff: `POST THE CLIP? (+1,000 XP)` HUD cleanly separated above Brian's phone!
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

TOTAL_FRAMES = 1423
SPLIT_YARD = 479
BOARD_FRAMES = [55, 138, 250, 520, 710, 840, 1040, 1330]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b5.json").read_text(encoding="utf8"))
    return _LS


def setup_cafe_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.44, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B5_CafeActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident", location=(-3.6, -12.6, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="cocky", location=(-2.0, -12.8, 0.0))
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(-1.2, -11.9, 0.0))
    ex1 = cc.load_canonical_character("student_chloe", expression="surprised", location=(-4.9, -11.4, 0.0))
    ex2 = cc.load_canonical_character("student_liam", expression="laugh", location=(-0.5, -10.8, 0.0))
    for ch in (brian, kyle, marcus, ex1, ex2):
        cc.enable_hair_motion(ch, wind_amp=0.032, speed=0.20)

    tray = sp.load_prop("prop_spaghetti_tray", col, location=(-2.1, -13.6, 0.02), scale=1.25, instance_name="B5_SpaghettiTray")
    phone = sp.load_prop("prop_smartphone", col, location=(0, 0, -5), scale=1.18, instance_name="B5_MarcusPhone")

    ed.add_area_light("B5_CafeKey", (-2.6, -16.6, 2.8), (-2.4, -13.0, 1.0), energy=450, size=2.6, color=(1.0, 0.97, 0.92))
    cam = ed.create_camera("Cam_B5Cafe", (-2.6, -16.4, 1.34), (-2.4, -13.0, 1.05), lens=34.0, dof_fstop=2.8)
    return {
        "kind": "cafe", "cam": cam, "comp": comp,
        "brian": brian, "kyle": kyle, "marcus": marcus, "ex1": ex1, "ex2": ex2,
        "tray": tray, "phone": phone,
    }


def apply_cafe_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, marcus, ex1, ex2, cam = h["brian"], h["kyle"], h["marcus"], h["ex1"], h["ex2"], h["cam"]
    for ch in (brian, kyle, marcus, ex1, ex2):
        p2.reset_pose(ch)

    ex1["world"].location = Vector((-4.9, -11.4, 0.0))
    ex2["world"].location = Vector((0.55, -11.2, 0.0))
    p2.face_toward(ex1, (-2.2, -13.1)); p2.face_toward(ex2, (-2.2, -13.1))
    p2.pose_idle_alive(ex1, f, seed=1.2); p2.pose_idle_alive(ex2, f, seed=2.4)
    marcus["world"].location = Vector((-1.15, -11.8, 0.0))
    p2.face_toward(marcus, (-2.1, -13.2))
    cc.pose_joint(marcus, "shoulder_R", (-74, 12, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))

    if f <= 116:
        # Kyle sneers & sticks foot out! Brian approaches calm & confident!
        u = p2.clamp01((f - 1) / 115.0)
        brian["world"].location = Vector((p2.lerp(-4.2, -2.95, u), -13.0, 0.0))
        kyle["world"].location = Vector((-2.0, -12.75, 0.0))
        p2.face_toward(brian, (-1.0, -13.0))
        p2.face_toward(kyle, (-3.2, -13.0), offset_deg=-18)
        p2.pose_walk_cycle(brian, f * 0.22, stride=22, arm=18)
        p2.pose_idle_alive(kyle, f, mood="cocky", talking=(15 <= f <= 113))
        cc.pose_joint(kyle, "hip_L", (-42, 0, 14))  # tripping leg extended!
        p2.apply_lipsync_face(kyle, "cocky", "kyle", f, ls)
        cc.set_canonical_face(brian, "confident")
        cc.set_canonical_face(marcus, "bigHappy")
        cc.set_canonical_face(ex1, "worried"); cc.set_canonical_face(ex2, "surprised")
        h["tray"].location = Vector((-2.0, -13.65, 0.02))
        p2.set_cam(cam, (-2.85, -16.2, 1.32), (-2.45, -13.0, 1.05), lens=34.0, dof_fstop=2.8, f=f)
    elif f <= 165:
        # Brian vaults cleanly HIGH OVER Kyle's leg ("Not today.") -> Kyle loses balance & faceplants into spaghetti!
        u = p2.clamp01((f - 117) / 48.0)
        bx = p2.lerp(-3.25, -0.55, u)
        bz = 1.02 * math.sin(u * math.pi)
        brian["world"].location = Vector((bx, -12.65, bz))
        p2.face_toward(brian, (1.0, -12.65))
        cc.pose_joint(brian, "lean", (26, 0, 0))
        cc.pose_joint(brian, "hip_L", (-52, 0, 0)); cc.pose_joint(brian, "knee_L", (64, 0, 0))
        cc.pose_joint(brian, "hip_R", (22, 0, 0)); cc.pose_joint(brian, "knee_R", (46, 0, 0))
        p2.apply_lipsync_face(brian, "smug", "brian", f, ls)

        # Kyle topples cleanly in open aisle (Y=-12.8..-13.4, completely clear of foreground cafeteria tables!)
        kf = p2.ease_out(max(0.0, (f - 134) / 26.0))
        kyle["world"].location = Vector((-2.0, p2.lerp(-12.85, -13.35, kf), p2.lerp(0.0, 0.24, kf)))
        kyle["world"].rotation_euler = Euler((math.radians(78 * kf), 0, math.radians(-14)), "XYZ")
        cc.pose_joint(kyle, "shoulder_L", (-78 * kf, -20, 0)); cc.pose_joint(kyle, "shoulder_R", (-78 * kf, 20, 0))
        cc.set_canonical_face(kyle, "hollowShock")
        cc.set_canonical_face(marcus, "surprised")
        cc.set_canonical_face(ex1, "amazed"); cc.set_canonical_face(ex2, "laughChevron")
        h["tray"].location = Vector((-2.0, -13.55, 0.02))
        p2.set_cam(cam, (-2.35, -17.45, 1.48), (-1.95, -13.05, 1.38), lens=30.0, dof_fstop=2.8,
                   shake_amp=p2.exp_shake(f, 158, 0.036, 7.0), f=f)
    else:
        # Kyle spluttering in spaghetti ("That was luck!") + Marcus cracking up filming + Brian smirking cool!
        brian["world"].location = Vector((-3.55, -13.05, 0.0))
        p2.face_toward(brian, (-2.0, -13.55), offset_deg=-18)
        p2.pose_idle_alive(brian, f, mood="cocky")
        cc.set_canonical_face(brian, "smug")

        kyle["world"].location = Vector((-2.0, -13.55, 0.24))
        kyle["world"].rotation_euler = Euler((math.radians(78), 0, math.radians(-16)), "XYZ")
        cc.pose_joint(kyle, "head", (-48, 0, 12))
        p2.apply_lipsync_face(kyle, "angryFrown", "kyle", f, ls)
        p2.apply_lipsync_face(marcus, "laughChevron", "marcus", f, ls)
        cc.set_canonical_face(ex1, "laugh"); cc.set_canonical_face(ex2, "laughChevron")
        h["tray"].location = Vector((-2.0, -13.72, 0.02))

        if f <= 220:
            p2.set_cam(cam, (-2.55, -15.65, 0.72), (-2.0, -13.55, 0.36), lens=42.0, dof_fstop=2.2, f=f)
        elif f <= 340:
            p2.set_cam(cam, (-2.45, -15.2, 1.32), (-1.35, -12.1, 1.28), lens=38.0, dof_fstop=2.4, f=f)
        else:
            t = p2.smoothstep((f - 341) / 137.0)
            p2.set_cam(cam, p2.lerp_vec((-3.0, -16.4, 1.32), (-2.6, -15.8, 1.32), t),
                       (-2.65, -13.1, 1.15), lens=34.0, dof_fstop=2.6, f=f)

    bpy.context.view_layer.update()
    h["phone"].location = cc.get_hand_world_pos(marcus, "R") + Vector((-0.04, -0.02, 0.04))
    h["phone"].rotation_euler = Euler((0, 0, math.radians(-20)), "XYZ")
    p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.44)


def setup_yard_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=65, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.48, bloom_size=0.66, chroma_disp=0.004)
    col = bpy.data.collections.new("B5_YardActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident", location=(-1.1, -6.5, 0.04))
    kyle = cc.load_canonical_character("kyle", expression="angryFrown_redeyes", location=(1.1, -6.5, 0.04))
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(3.6, -4.5, 0.04))
    maya = cc.load_canonical_character("maya", expression="bigHappy", location=(-3.6, 2.2, 0.04))
    josh = cc.load_canonical_character("josh", expression="bigHappy", location=(-3.2, 0.8, 0.04))
    st1 = cc.load_canonical_character("student_chloe", expression="amazed", location=(-4.0, -2.5, 0.04))
    st2 = cc.load_canonical_character("student_liam", expression="bigHappy", location=(4.0, -1.5, 0.04))
    st3 = cc.load_canonical_character("student_zoe", expression="amazed", location=(3.8, 2.5, 0.04))

    hairs = {}
    for nm, ch in (("brian", brian), ("kyle", kyle), ("marcus", marcus), ("maya", maya), ("josh", josh), ("st1", st1), ("st2", st2), ("st3", st3)):
        hairs[nm] = cc.enable_hair_motion(ch, wind_amp=0.036, speed=0.22)

    b_wisps = p2.make_eye_flame_wisps(col, brian, color_L="#24ecff", color_R="#24ecff", prefix="B5_BWisp", height=0.22, bevel=0.014)
    k_wisps = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B5_KWisp", height=0.24, bevel=0.016)
    trail = p2.make_overclock_trail(col, "B5_OCTrail", color_hex="#24ecff", n_needles=12)
    p2.set_visibility_tree(trail, False)

    phone_m = sp.load_prop("prop_smartphone", col, location=(0, 0, -5), scale=1.18, instance_name="B5_LivePhone")
    phone_b = sp.load_prop("prop_smartphone", col, location=(0, 0, -5), scale=1.15, instance_name="B5_BrianPhone")
    hud_post, _, _ = p2.make_holo_panel(col, "B5_HUD_PostClip", HUD_DIR / "b5_post_clip.png", 1.34, 0.62, emission=3.4)
    hud_post.hide_render = True

    cam = ed.create_camera("Cam_B5Yard", (0.0, -10.0, 1.32), (0.0, -6.0, 1.25), lens=34.0, dof_fstop=2.8)
    return {
        "kind": "yard", "cam": cam, "comp": comp, "hairs": hairs,
        "brian": brian, "kyle": kyle, "marcus": marcus, "maya": maya, "josh": josh,
        "st1": st1, "st2": st2, "st3": st3,
        "b_wisps": b_wisps, "k_wisps": k_wisps, "trail": trail,
        "phone_m": phone_m, "phone_b": phone_b, "hud_post": hud_post,
    }


def apply_yard_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, marcus, maya, josh = h["brian"], h["kyle"], h["marcus"], h["maya"], h["josh"]
    st1, st2, st3, cam = h["st1"], h["st2"], h["st3"], h["cam"]
    for ch in (brian, kyle, marcus, maya, josh, st1, st2, st3):
        p2.reset_pose(ch)

    p2.set_visibility_tree(h["trail"], False)
    h["hud_post"].hide_render = True
    p2.set_visibility_tree(h["phone_b"], False)
    p2.set_visibility_tree(h["phone_m"], True)
    p2.animate_eye_wisps(h["b_wisps"], f, visible=False)
    p2.animate_eye_wisps(h["k_wisps"], f, visible=False)

    # Crowd cheering wide along both sides of the courtyard (clear of race tracking cam!)
    maya["world"].location = Vector((-5.2, 2.4, 0.04))
    josh["world"].location = Vector((-5.0, 0.6, 0.04))
    st1["world"].location = Vector((-5.4, -2.5, 0.04))
    st2["world"].location = Vector((5.0, -1.5, 0.04))
    st3["world"].location = Vector((4.8, 2.5, 0.04))
    marcus["world"].location = Vector((3.8, -4.4, 0.04))

    if f <= 744:
        # === STARTING LINE: KYLE CHALLENGES -> MARCUS LIVE -> BRIAN: "SKILL: OVERCLOCK." (L84-L86) ===
        brian["world"].location = Vector((-1.15, -6.2, 0.04))
        kyle["world"].location = Vector((1.15, -6.2, 0.04))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
        for c in (marcus, maya, josh, st1, st2, st3):
            p2.face_toward(c, (0.0, -6.2))
            p2.pose_idle_alive(c, f, mood="excited")
        cc.pose_joint(marcus, "shoulder_R", (-74, 12, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))

        # Both crouch for race start; Brian activates Overclock at f=682!
        oc = f >= 682
        cc.pose_joint(brian, "lean", (34 if oc else 24, 0, 0))
        cc.pose_joint(brian, "hip_L", (-36, 0, 0)); cc.pose_joint(brian, "knee_L", (42, 0, 0))
        cc.pose_joint(kyle, "lean", (26, 0, 0))
        p2.apply_lipsync_face(kyle, "angryFrown", "kyle", f, ls, redeyes=True, emit_strength=14.0)
        p2.apply_lipsync_face(marcus, "bigHappy", "marcus", f, ls)
        p2.apply_lipsync_face(brian, "confident", "brian", f, ls, sysglow=oc, emit_strength=14.0)
        p2.animate_eye_wisps(h["b_wisps"], f, visible=oc, scale_mult=1.05)
        p2.animate_eye_wisps(h["k_wisps"], f, visible=True, scale_mult=1.15)
        cc.set_canonical_face(maya, "bigHappy"); cc.set_canonical_face(josh, "bigHappy")
        cc.set_canonical_face(st1, "amazed"); cc.set_canonical_face(st2, "bigHappy"); cc.set_canonical_face(st3, "amazed")

        if f <= 562:
            p2.set_cam(cam, (0.4, -3.5, 1.24), (1.15, -6.2, 1.32), lens=42.0, dof_fstop=2.4, f=f)
        elif f <= 676:
            p2.set_cam(cam, (1.4, -7.8, 1.34), (3.3, -4.4, 1.32), lens=40.0, dof_fstop=2.4, f=f)
        else:
            # Close dramatic push onto Brian's glowing cyan eyes ("Skill: Overclock.")!
            t = p2.smoothstep((f - 677) / 67.0)
            p2.set_cam(cam, p2.lerp_vec((-1.15, -3.4, 1.22), (-1.15, -4.1, 1.24), t),
                       (-1.15, -6.2, 1.32), lens=48.0, dof_fstop=2.0,
                       shake_amp=p2.exp_shake(f, 682, 0.025, 8.0), f=f)
        p2.set_comp_fx(h["comp"], disp=0.014 if oc else 0.004, bloom_str=0.58 if oc else 0.45)

    elif f <= 985:
        # === GATE-TO-GATE OVERCLOCK BLUR RACE! (L87-L88) ===
        u = p2.clamp01((f - 745) / 240.0)
        by = p2.lerp(-6.2, 6.2, p2.ease_out(u))
        ky = p2.lerp(-6.2, 1.8, u)
        brian["world"].location = Vector((-1.0, by, 0.04))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
        kyle["world"].location = Vector((1.1, ky, 0.04))
        kyle["world"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")

        p2.pose_run_cycle(brian, (f - 745) * 0.80, stride=50, arm=58, lean=32)
        p2.pose_run_cycle(kyle, (f - 745) * 0.56, stride=44, arm=48, lean=24)
        for m in h["hairs"]["brian"]: m.height = 0.095
        p2.set_visibility_tree(h["trail"], True)
        h["trail"].location = brian["world"].location
        h["trail"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
        p2.animate_eye_wisps(h["b_wisps"], f, visible=True, scale_mult=1.15)
        p2.animate_eye_wisps(h["k_wisps"], f, visible=(f < 920), scale_mult=0.9)

        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=14.0)
        p2.apply_lipsync_face(kyle, "terror" if f >= 906 else "angryFrown", "kyle", f, ls, redeyes=(f < 920))
        p2.apply_lipsync_face(marcus, "hollowShock", "marcus", f, ls)
        for c in (marcus, maya, josh, st1, st2, st3):
            p2.face_toward(c, (-1.0, by))
            p2.pose_idle_alive(c, f, mood="excited")
            cc.set_canonical_face(c, "amazed" if c != maya else "bigHappy")

        p2.set_cam(cam, (-2.65, by - 3.65, 1.24), (0.05, by + 0.55, 1.18),
                   lens=32.0, dof_fstop=3.0, roll_deg=-3.5,
                   shake_amp=p2.exp_shake(f, 748, 0.032, 9.0) + 0.006, f=f)
        p2.set_comp_fx(h["comp"], disp=0.012, bloom_str=0.56)

    elif f <= 1238:
        # === CROWD CHANTING "BRIAN!" + HERO VICTORY ORBIT + 1s LONELY DIMMED KYLE! (L89-L90) ===
        brian["world"].location = Vector((0.0, 3.8, 0.04))
        kyle["world"].location = Vector((1.6, 1.2, 0.04))
        p2.face_toward(brian, (1.6, 1.2))
        p2.face_toward(kyle, (0.0, 3.8))
        p2.pose_idle_alive(brian, f, mood="cocky", talking=(1082 <= f <= 1230))
        p2.apply_lipsync_face(brian, "smug", "brian", f, ls, sysglow=True, emit_strength=11.0)

        # Kyle on his knees, red eye glow GONE, looking small & shaken!
        kyle["world"].location = Vector((1.6, 1.2, -0.18))
        cc.pose_joint(kyle, "lean", (22, 0, 0))
        cc.pose_joint(kyle, "hip_L", (-78, 0, 0)); cc.pose_joint(kyle, "knee_L", (95, 0, 0))
        cc.pose_joint(kyle, "hip_R", (-78, 0, 0)); cc.pose_joint(kyle, "knee_R", (95, 0, 0))
        cc.set_canonical_face(kyle, "sad")

        for c in (marcus, maya, josh, st1, st2, st3):
            p2.face_toward(c, (0.0, 3.8))
            p2.pose_idle_alive(c, f, mood="excited")
            cc.pose_joint(c, "shoulder_L", (-135, -18, 0)); cc.pose_joint(c, "shoulder_R", (-135, 18, 0))
            cc.set_canonical_face(c, "bigHappy")

        if f <= 1075:
            # Hero orbit around cheering school!
            ang = p2.lerp(-0.4, 0.45, (f - 986) / 89.0)
            p2.set_cam(cam, (math.sin(ang) * 4.2, 3.8 - math.cos(ang) * 4.2, 1.38),
                       (0.0, 3.8, 1.32), lens=32.0, dof_fstop=2.8, f=f)
        elif f <= 1185:
            p2.set_cam(cam, (2.2, 0.2, 1.15), (0.0, 3.8, 1.36), lens=42.0, dof_fstop=2.2, f=f)
        else:
            # Quiet 1.5s cut onto lonely Kyle on the grass, eyes dimmed!
            p2.set_cam(cam, (0.4, -0.8, 0.92), (1.6, 1.2, 0.98), lens=50.0, dof_fstop=2.0, f=f)
        p2.set_comp_fx(h["comp"], disp=0.005, bloom_str=0.48)

    else:
        # === CLIFF: `POST THE CLIP? (+1,000 XP)` ABOVE BRIAN'S PHONE! (L91) ===
        p2.set_visibility_tree(h["phone_m"], False)
        p2.set_visibility_tree(h["phone_b"], True)
        brian["world"].location = Vector((-0.65, 3.2, 0.04))
        p2.face_toward(brian, (0.68, 2.85), offset_deg=-16)
        p2.pose_idle_alive(brian, f, mood="neutral")
        cc.pose_joint(brian, "shoulder_L", (-62, -10, 8)); cc.pose_joint(brian, "fore_L", (-42, 0, 0))
        cc.pose_joint(brian, "shoulder_R", (-66, 14, -8)); cc.pose_joint(brian, "fore_R", (-32, 0, 0))
        p2.look_at_head(brian, (0.68, 2.85, 1.44))
        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=12.5)

        h["hud_post"].hide_render = False
        sc = p2.pop_scale(f, 1249, 0.96, dur=10.0)
        h["hud_post"].scale = (sc, sc, sc)
        # Cleanly separated 40cm right of Brian's face — ZERO modal overlap!
        h["hud_post"].location = Vector((0.68, 2.85, 1.46 + 0.015 * math.sin(f * 0.12)))
        h["hud_post"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

        bpy.context.view_layer.update()
        h["phone_b"].location = cc.get_hand_world_pos(brian, "L") + Vector((0.05, -0.02, 0.04))
        h["phone_b"].rotation_euler = Euler((math.radians(24), 0, math.radians(32)), "XYZ")

        t = p2.smoothstep((f - 1239) / 184.0)
        p2.set_cam(cam, p2.lerp_vec((0.12, -0.15, 1.40), (0.06, 0.25, 1.40), t),
                   (0.05, 3.05, 1.38), lens=36.0, dof_fstop=2.4, f=f)
        p2.set_comp_fx(h["comp"], disp=0.008, bloom_str=0.54)

    if not h["phone_m"].hide_render:
        bpy.context.view_layer.update()
        h["phone_m"].location = cc.get_hand_world_pos(marcus, "R") + Vector((-0.04, 0.02, 0.04))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=20)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b5_board" if args.mode == "board" else "b5_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b5_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = "cafe" if fr < SPLIT_YARD else "yard"
        if cur_h is None or cur_h["kind"] != need:
            cur_h = setup_cafe_scene() if need == "cafe" else setup_yard_scene()
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(args.engine, w, h_px, 18 if args.mode == "board" else args.samples,
                                     0.14 if need == "cafe" else 0.04, motion_blur=(args.mode == "render"))
        if need == "cafe":
            apply_cafe_frame(cur_h, fr)
        else:
            apply_yard_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
    print("[B5_DONE]")


if __name__ == "__main__":
    main()
