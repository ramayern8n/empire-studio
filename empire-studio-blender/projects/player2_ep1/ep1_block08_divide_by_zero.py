"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 8: 'DIVIDE BY ZERO' (91.57s · 2747 frames @ 30fps · 1920x1080).
THE HOLLYWOOD CLIMAX:
- Packed School Gym bleachers (Josh holding backpack, Maya, Marcus, Erik, Chloe, Noah, Zoe)!
- L121-L123: Final Quest 0:09 -> Brian spots Josh in stands -> Cold Mode shatters!
- L124-L131: INT 12 loophole ("Same team = no loser!") -> `INVITE TO PARTY: KYLE!` -> "...Accept." -> Golden Merge!
- L132-L135: `DIVIDE BY ZERO` -> Colossal Sculta Boss `boss_the_trial.glb` spawns -> Kyle LV.38 blocked (`0 DMG`)!
- L136-L140: Unpredictable Chaos! Erik throws Sculta `prop_tuna_sandwich` (`CRIT 9,999 DMG!`), Maya blind shot,
  Josh charges on Sculta `prop_office_chair`!
- L141-L145: `[CO-OP SKILL: BEST FRIENDS]` golden beam obliterates THE TRIAL into golden digital confetti!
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

TOTAL_FRAMES = 2747
BOARD_FRAMES = [70, 220, 710, 1260, 1585, 1920, 2165, 2565]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b8.json").read_text(encoding="utf8"))
    return _LS


def make_beam(col, name="B8_CoopBeam"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.45, depth=8.0, location=(0, 0, -20), rotation=(0, math.radians(90), 0))
    ob = bpy.context.active_object; ob.name = name; ob.visible_shadow = False
    ob.data.materials.append(p2.make_emissive_mat("Mat_B8GoldBeam", "#ffde42", strength=30.0, alpha=0.88))
    for c in list(ob.users_collection): c.objects.unlink(ob)
    col.objects.link(ob)
    ob.hide_render = True
    return ob


def make_ball(col, name, color_hex):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.145, location=(0, 0, -10))
    ob = bpy.context.active_object; ob.name = name
    for p in ob.data.polygons: p.use_smooth = True
    mat = bpy.data.materials.new(f"Mat_{name}")
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear(color_hex)
    bsdf.inputs["Emission Color"].default_value = ed.hex_to_linear(color_hex)
    bsdf.inputs["Emission Strength"].default_value = 3.5
    ob.data.materials.append(mat)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def setup_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.22, rot_z_deg=20, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.52, bloom_size=0.70, chroma_disp=0.005)
    col = bpy.data.collections.new("B8_ClimaxActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="blank", location=(-2.4, 0.0, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="sad", location=(2.4, 0.0, 0.0))
    # Bleacher crowd!
    josh = cc.load_canonical_character("josh", expression="worried", location=(-7.4, 2.0, 0.26))
    maya = cc.load_canonical_character("maya", expression="worried", location=(-7.4, 0.4, 0.26))
    marcus = cc.load_canonical_character("marcus", expression="surprised", location=(-7.4, -1.2, 0.26))
    erik = cc.load_canonical_character("student_liam", expression="worried", location=(-7.4, -2.8, 0.26))
    st1 = cc.load_canonical_character("student_chloe", expression="surprised", location=(7.4, 1.5, 0.26))
    st2 = cc.load_canonical_character("student_zoe", expression="amazed", location=(7.4, -0.5, 0.26))

    hairs = {}
    for nm, ch in (("brian", brian), ("kyle", kyle), ("josh", josh), ("maya", maya), ("marcus", marcus), ("erik", erik), ("st1", st1), ("st2", st2)):
        hairs[nm] = cc.enable_hair_motion(ch, wind_amp=0.040, speed=0.22)

    b_wisps = p2.make_eye_flame_wisps(col, brian, color_L="#24ecff", color_R="#24ecff", prefix="B8_BWisp", height=0.24, bevel=0.015)
    k_wisps = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B8_KWisp", height=0.26, bevel=0.016)

    # Colossal Sculta Boss: THE TRIAL!
    boss = sp.load_prop("boss_the_trial", col, location=(0.0, 4.2, 0.0), rot_z_deg=0.0, scale=1.35, instance_name="B8_BossTheTrial")
    p2.set_visibility_tree(boss, False)

    # Sculta Props: Tuna Sandwich, Office Chair, Backpack, Phone + Dodgeball/Basketball + Co-op Gold Beam!
    tuna = sp.load_prop("prop_tuna_sandwich", col, location=(0, 0, -10), scale=1.65, instance_name="B8_TunaSandwich")
    chair = sp.load_prop("prop_office_chair", col, location=(0, 0, -10), scale=1.18, instance_name="B8_OfficeChair")
    bpack = sp.load_prop("prop_backpack", col, location=(-7.4, 2.55, 0.45), rot_z_deg=90, scale=1.0, instance_name="B8_BrianPack")
    phone = sp.load_prop("prop_smartphone", col, location=(0, 0, -10), scale=1.15, instance_name="B8_MarcusPhone")
    rball = make_ball(col, "B8_RedBall", "#ff1a24")
    bball = make_ball(col, "B8_BasketBall", "#e86818")
    beam = make_beam(col, "B8_CoopBeam")

    # Golden Confetti Voxels (for Boss Defeat!)
    confetti = []
    rng = random.Random(808)
    mat_g = p2.make_emissive_mat("Mat_B8ConfGold", "#ffde40", strength=18.0, alpha=0.92)
    mat_c = p2.make_emissive_mat("Mat_B8ConfCyan", "#32eeff", strength=16.0, alpha=0.90)
    for i in range(44):
        bpy.ops.mesh.primitive_cube_add(size=rng.uniform(0.05, 0.14), location=(0, 4.2, 2.2))
        cf = bpy.context.active_object; cf.name = f"B8_Conf_{i}"; cf.visible_shadow = False
        cf.data.materials.append(mat_g if i % 2 == 0 else mat_c)
        for c in list(cf.users_collection): c.objects.unlink(cf)
        col.objects.link(cf); cf.hide_render = True
        confetti.append((cf, Vector((rng.uniform(-4.5, 4.5), rng.uniform(-3.5, 3.5), rng.uniform(-1.0, 3.5))), rng.uniform(0.4, 1.4)))

    # Cinema 2.5 Climax HUDs
    huds = {}
    for k, fn, w, ht in (
        ("clk09", "hud_clock_09.png", 1.25, 0.54),
        ("party", "b8_party_invite.png", 1.56, 0.74),
        ("div0",  "b8_divide_by_zero.png", 1.72, 0.80),
        ("dmg0",  "b8_zero_dmg.png", 1.25, 0.52),
        ("tuna",  "b8_crit_tuna.png", 1.62, 0.70),
        ("bf",    "b8_best_friends.png", 1.76, 0.80),
    ):
        ob, _, _ = p2.make_holo_panel(col, f"B8_HUD_{k}", HUD_DIR / fn, w, ht, emission=3.6)
        ob.hide_render = True
        huds[k] = ob

    ed.add_area_light("B8_GymMain", (0.0, -1.0, 6.8), (0.0, 0.5, 1.0), energy=920, size=4.5, color=(1.0, 0.96, 0.90))
    boss_light = ed.add_area_light("B8_BossLight", (0.0, 1.5, 4.8), (0.0, 4.2, 2.0), energy=0.0, size=2.6, color=(1.0, 0.18, 0.24))
    gold_light = ed.add_area_light("B8_GoldLight", (0.0, -1.5, 3.2), (0.0, 0.2, 1.4), energy=0.0, size=2.4, color=(1.0, 0.84, 0.28))
    cam = ed.create_camera("Cam_B8Gym", (0.0, -6.5, 1.42), (0.0, 0.5, 1.32), lens=34.0, dof_fstop=2.8)
    return {
        "cam": cam, "comp": comp, "hairs": hairs,
        "brian": brian, "kyle": kyle, "josh": josh, "maya": maya, "marcus": marcus, "erik": erik, "st1": st1, "st2": st2,
        "b_wisps": b_wisps, "k_wisps": k_wisps, "boss": boss, "tuna": tuna, "chair": chair, "bpack": bpack,
        "phone": phone, "rball": rball, "bball": bball, "beam": beam, "confetti": confetti,
        "huds": huds, "boss_light": boss_light, "gold_light": gold_light,
    }


def apply_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, josh, maya, marcus, erik = h["brian"], h["kyle"], h["josh"], h["maya"], h["marcus"], h["erik"]
    st1, st2, cam = h["st1"], h["st2"], h["cam"]
    for ch in (brian, kyle, josh, maya, marcus, erik, st1, st2):
        p2.reset_pose(ch)
    for ob in h["huds"].values():
        ob.hide_render = True
    p2.set_visibility_tree(h["boss"], False)
    p2.set_visibility_tree(h["tuna"], False)
    p2.set_visibility_tree(h["chair"], False)
    h["rball"].location = Vector((0, 0, -10))
    h["bball"].location = Vector((0, 0, -10))
    h["beam"].hide_render = True
    for cf, _, _ in h["confetti"]: cf.hide_render = True
    h["boss_light"].data.energy = 0.0
    h["gold_light"].data.energy = 0.0
    p2.animate_eye_wisps(h["b_wisps"], f, visible=False)
    p2.animate_eye_wisps(h["k_wisps"], f, visible=False)

    # Default bleacher crowd positions
    josh["world"].location = Vector((-7.4, 2.0, 0.26))
    maya["world"].location = Vector((-7.4, 0.4, 0.26))
    marcus["world"].location = Vector((-7.4, -1.2, 0.26))
    erik["world"].location = Vector((-7.4, -2.8, 0.26))
    st1["world"].location = Vector((7.4, 1.5, 0.26))
    st2["world"].location = Vector((7.4, -0.5, 0.26))
    for c in (josh, maya, marcus, erik, st1, st2):
        p2.face_toward(c, (0.0, 1.0))
        p2.pose_idle_alive(c, f, mood="excited" if f >= 1160 else "neutral")
    cc.set_canonical_face(st1, "amazed" if f >= 1160 else "worried")
    cc.set_canonical_face(st2, "surprised" if f >= 1160 else "worried")
    p2.apply_lipsync_face(marcus, "hollowShock" if f >= 1380 else "surprised", "marcus", f, ls)
    p2.apply_lipsync_face(erik, "scream" if (1804 <= f <= 1875) else "worried", "erik", f, ls)
    p2.apply_lipsync_face(maya, "bigHappy" if f >= 2000 else "worried", "maya", f, ls)
    p2.apply_lipsync_face(josh, "bigHappy" if f >= 2100 else "worried", "josh", f, ls)

    if f <= 265:
        # === FINAL QUEST 0:09 -> BRIAN SPOTS JOSH IN STANDS! (L121-L123) ===
        brian["world"].location = Vector((-2.3, 0.0, 0.0))
        kyle["world"].location = Vector((2.3, 0.0, 0.0))
        p2.face_toward(brian, (-7.4, 2.0) if f >= 180 else (2.3, 0.0))
        p2.face_toward(kyle, (-2.3, 0.0))
        p2.pose_idle_alive(kyle, f, mood="sad", talking=(120 <= f <= 169))
        p2.apply_lipsync_face(kyle, "sad", "kyle", f, ls, redeyes=(f < 120))
        cc.set_canonical_face(brian, "surprised" if f >= 210 else "blank")
        h["rball"].location = Vector((1.95, -0.1, 1.25))

        if f <= 115:
            h["huds"]["clk09"].hide_render = False
            h["huds"]["clk09"].location = Vector((0.0, 0.0, 2.38))
            p2.set_cam(cam, (0.0, -5.8, 1.38), (0.0, 0.0, 1.44), lens=34.0, dof_fstop=2.8, f=f)
        elif f <= 178:
            p2.set_cam(cam, (0.4, -2.2, 1.34), (2.3, 0.0, 1.38), lens=48.0, dof_fstop=2.0, f=f)
        else:
            # Cut to Josh standing in the bleachers holding Brian's backpack ("...Josh. You still came.")
            p2.set_cam(cam, (-4.8, 1.2, 1.48), (-7.4, 2.0, 1.52), lens=44.0, dof_fstop=2.2, f=f)
        p2.set_comp_fx(h["comp"], disp=0.005, bloom_str=0.48)

    elif f <= 1155:
        # === INT 12 LOOPHOLE -> `INVITE TO PARTY: KYLE!` -> "...ACCEPT." (L124-L131) ===
        brian["world"].location = Vector((-2.1, 0.0, 0.0))
        kyle["world"].location = Vector((2.1, 0.0, 0.0))
        p2.face_toward(brian, (2.1, 0.0)); p2.face_toward(kyle, (-2.1, 0.0))
        p2.pose_idle_alive(brian, f, mood="excited" if f < 1020 else "neutral", talking=(274 <= f <= 378 or 466 <= f <= 746 or 1024 <= f <= 1092))
        p2.pose_idle_alive(kyle, f, mood="scared", talking=(385 <= f <= 457 or 874 <= f <= 1010 or 1116 <= f <= 1141))
        if f >= 667:
            cc.pose_joint(brian, "shoulder_R", (-74, 14, -8)); cc.pose_joint(brian, "fore_R", (-18, 0, 0))
            h["huds"]["party"].hide_render = False
            sc = p2.pop_scale(f, 667, 1.0, dur=10.0)
            h["huds"]["party"].scale = (sc, sc, sc)
            h["huds"]["party"].location = Vector((0.0, 0.25, 1.88))
            h["gold_light"].data.energy = 380.0 if f >= 1116 else 180.0

        p2.apply_lipsync_face(brian, "confident" if f < 1020 else "calm", "brian", f, ls, sysglow=(667 <= f <= 865))
        p2.apply_lipsync_face(kyle, "sad" if f >= 1095 else "surprised", "kyle", f, ls)

        if f <= 382:
            p2.set_cam(cam, (-0.2, -2.5, 1.32), (-2.1, 0.0, 1.38), lens=44.0, dof_fstop=2.2, f=f)
        elif f <= 462:
            p2.set_cam(cam, (0.2, -2.5, 1.32), (2.1, 0.0, 1.38), lens=44.0, dof_fstop=2.2, f=f)
        elif f <= 870:
            t = p2.smoothstep((f - 463) / 407.0)
            p2.set_cam(cam, p2.lerp_vec((0.0, -5.8, 1.34), (0.0, -5.0, 1.38), t),
                       (0.0, 0.1, 1.48), lens=32.0, dof_fstop=2.8, f=f)
        elif f <= 1095:
            p2.set_cam(cam, (-0.1, -4.6, 1.36), (0.0, 0.1, 1.38), lens=36.0, dof_fstop=2.4, f=f)
        else:
            # Emotional whisper: "...Accept." -> Golden burst!
            t = p2.smoothstep((f - 1096) / 59.0)
            p2.set_cam(cam, p2.lerp_vec((0.5, -2.0, 1.36), (0.8, -1.7, 1.36), t),
                       (2.1, 0.0, 1.38), lens=50.0, dof_fstop=2.0, f=f)
        p2.set_comp_fx(h["comp"], disp=0.018 if f >= 1116 else 0.005, bloom_str=0.64 if f >= 1116 else 0.48)

    elif f <= 1615:
        # === DIVIDE BY ZERO -> COLOSSAL SCULTA GUARDIAN `THE TRIAL` SPAWNS -> KYLE LV.38 `0 DMG`! (L132-L135) ===
        p2.set_visibility_tree(h["boss"], True)
        desc = p2.ease_out(p2.clamp01((f - 1163) / 75.0))
        # Guardian dynamically hovers & lunges forward slightly when swatting Kyle's fastball at f>=1545!
        lunge = p2.smoothstep((f - 1542) / 14.0) * (1.0 - p2.smoothstep((f - 1562) / 28.0)) if f >= 1542 else 0.0
        h["boss"].location = Vector((0.0, 4.4 - 0.55 * lunge, p2.lerp(4.2, 0.22, desc) + 0.14 * math.sin(f * 0.08)))
        h["boss"].rotation_euler = Euler((math.radians(10 * lunge), math.radians(4 * math.sin(f * 0.05)), math.radians(180)), "XYZ")
        h["boss_light"].data.energy = 720.0

        brian["world"].location = Vector((-1.35, -1.6, 0.0))
        kyle["world"].location = Vector((1.35, -1.6, 0.0))
        p2.face_toward(brian, (0.0, 4.4)); p2.face_toward(kyle, (0.0, 4.4))
        p2.pose_idle_alive(brian, f, mood="scared")
        p2.pose_idle_alive(kyle, f, mood="excited", talking=(1499 <= f <= 1610))
        p2.animate_eye_wisps(h["k_wisps"], f, visible=(1495 <= f <= 1565), scale_mult=1.35)
        p2.apply_lipsync_face(kyle, "angryFrown" if f < 1565 else "hollowShock", "kyle", f, ls, redeyes=(1495 <= f <= 1565))
        cc.set_canonical_face(brian, "amazed" if f < 1565 else "surprised")

        if f <= 1382:
            # Place DIVIDE BY ZERO banner cleanly ABOVE Guardian's glowing visor so Guardian's face & core shine 100% unobstructed!
            h["huds"]["div0"].hide_render = False
            sc = p2.pop_scale(f, 1168, 1.15, dur=10.0)
            h["huds"]["div0"].scale = (sc, sc, sc)
            h["huds"]["div0"].location = Vector((0.0, 1.45, 3.68))
            p2.set_cam(cam, (0.0, -5.85, 1.18), (0.0, 3.8, 2.55), lens=26.0, dof_fstop=3.2, roll_deg=-2.0,
                       shake_amp=p2.exp_shake(f, 1165, 0.045, 10.0), f=f)
        elif f <= 1492:
            # Marcus screaming filming from bleachers!
            p2.set_visibility_tree(h["phone"], True)
            cc.pose_joint(marcus, "shoulder_R", (-76, 14, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))
            bpy.context.view_layer.update()
            h["phone"].location = cc.get_hand_world_pos(marcus, "R") + Vector((0.05, 0.0, 0.04))
            p2.set_cam(cam, (-4.8, -1.6, 1.48), (-7.4, -1.2, 1.50), lens=44.0, dof_fstop=2.2, f=f)
        else:
            # Kyle throws Level 38 red fastball -> Guardian catches it & floats `[ PREDICTED ] 0 DMG` cleanly ABOVE its visor!
            bu = p2.clamp01((f - 1518) / 36.0)
            h["rball"].location = Vector((p2.lerp(1.35, 0.0, bu), p2.lerp(-1.2, 3.1, bu), p2.lerp(1.35, 2.0, bu)))
            if f >= 1558:
                h["huds"]["dmg0"].hide_render = False
                h["huds"]["dmg0"].scale = (1.18, 1.18, 1.18)
                h["huds"]["dmg0"].location = Vector((0.0, 1.55, 3.62))
            p2.set_cam(cam, (0.0, -5.65, 1.24), (0.0, 3.6, 2.38), lens=28.0, dof_fstop=3.0,
                       shake_amp=p2.exp_shake(f, 1556, 0.030, 7.0), f=f)
        p2.set_comp_fx(h["comp"], disp=0.016, bloom_str=0.60)

    elif f <= 2198:
        # === CHAOS ATTACKS! ERIK'S TUNA SANDWICH (`CRIT 9,999!`), MAYA BLIND SHOT, JOSH OFFICE CHAIR! (L136-L140) ===
        p2.set_visibility_tree(h["boss"], True)
        hit = 1870 <= f <= 2005
        stagger = 0.35 * math.sin(f * 1.4) if hit else 0.0
        h["boss"].location = Vector((stagger, 4.4 + (0.45 if hit else 0.0), 0.22 + 0.12 * math.sin(f * 0.10)))
        h["boss"].rotation_euler = Euler((math.radians(-22 if hit else 0), math.radians(14 * math.sin(f * 0.9) if hit else 0), math.radians(180)), "XYZ")
        h["boss_light"].data.energy = 620.0

        brian["world"].location = Vector((-1.35, -1.6, 0.0))
        kyle["world"].location = Vector((1.35, -1.6, 0.0))
        p2.face_toward(brian, (0.0, 4.4)); p2.face_toward(kyle, (0.0, 4.4))
        p2.pose_idle_alive(brian, f, mood="excited", talking=(1618 <= f <= 1794))
        p2.pose_idle_alive(kyle, f, mood="neutral")
        p2.apply_lipsync_face(brian, "bigHappy", "brian", f, ls, sysglow=True, emit_strength=12.0)
        cc.set_canonical_face(kyle, "amazed")

        if f <= 1798:
            p2.set_cam(cam, (-0.3, -4.0, 1.32), (-1.35, -1.6, 1.38), lens=40.0, dof_fstop=2.2, f=f)
        elif f <= 2003:
            # ERIK'S HEROIC TUNA SANDWICH CRIT HIT -> HUD cleanly ABOVE Guardian's recoiling head!
            p2.set_visibility_tree(h["tuna"], True)
            tu = p2.clamp01((f - 1835) / 42.0)
            h["tuna"].location = Vector((p2.lerp(-6.8, 0.0, tu), p2.lerp(-2.5, 3.4, tu), p2.lerp(1.5, 2.2, tu) + 0.85 * math.sin(tu * math.pi)))
            h["tuna"].rotation_euler = Euler((tu * 8.0, tu * 5.0, 0), "XYZ")
            if f >= 1878:
                h["huds"]["tuna"].hide_render = False
                sc = p2.pop_scale(f, 1878, 1.18, dur=8.0)
                h["huds"]["tuna"].scale = (sc, sc, sc)
                h["huds"]["tuna"].location = Vector((0.0, 1.45, 3.68))
            p2.set_cam(cam, (-1.8, -5.25, 1.34), (0.0, 3.6, 2.45), lens=28.0, dof_fstop=2.8,
                       shake_amp=p2.exp_shake(f, 1878, 0.042, 9.0), f=f)
        elif f <= 2125:
            # MAYA BACKWARDS BLIND BASKETBALL SHOT!
            bu = p2.clamp01((f - 2040) / 50.0)
            h["bball"].location = Vector((p2.lerp(-6.8, 0.0, bu), p2.lerp(0.4, 3.8, bu), p2.lerp(1.5, 2.3, bu) + 1.2 * math.sin(bu * math.pi)))
            p2.set_cam(cam, (-4.5, -0.4, 1.48), (-7.4, 0.4, 1.50), lens=40.0, dof_fstop=2.2, f=f)
        else:
            # JOSH ZOOMING ACROSS COURT ON ROLLING OFFICE CHAIR! ("Brian! Kyle! NOW!") — Unobstructed hero tracking shot!
            p2.set_visibility_tree(h["chair"], True)
            brian["world"].location = Vector((-2.8, -2.6, 0.0))
            kyle["world"].location = Vector((2.6, -2.6, 0.0))
            ju = p2.clamp01((f - 2126) / 72.0)
            jx = p2.lerp(-5.8, -0.6, ju)
            h["chair"].location = Vector((jx, 1.1, 0.0))
            h["chair"].rotation_euler = Euler((0, 0, math.radians(-90)), "XYZ")
            josh["world"].location = Vector((jx, 1.1, -0.02))
            p2.face_toward(josh, (4.0, 1.1))
            p2.pose_seated(josh, lean_x=12.0, arms_table=False)
            cc.pose_joint(josh, "shoulder_L", (-42, -16, -22)); cc.pose_joint(josh, "fore_L", (-34, 0, 0))
            cc.pose_joint(josh, "shoulder_R", (-42, 16, 22)); cc.pose_joint(josh, "fore_R", (-34, 0, 0))
            p2.apply_lipsync_face(josh, "bigHappy", "josh", f, ls)
            p2.set_cam(cam, (jx + 2.4, -2.2, 1.38), (jx, 1.1, 1.05), lens=34.0, dof_fstop=2.6, roll_deg=-3.5, f=f)
        p2.set_comp_fx(h["comp"], disp=0.015, bloom_str=0.58)

    else:
        # === CO-OP SKILL: `BEST FRIENDS` GOLDEN BEAM OBLITERATES THE TRIAL! (L141-L145) ===
        brian["world"].location = Vector((-0.65, -1.6, 0.0))
        kyle["world"].location = Vector((0.65, -1.6, 0.0))
        p2.face_toward(brian, (0.0, 4.4)); p2.face_toward(kyle, (0.0, 4.4))
        p2.animate_eye_wisps(h["b_wisps"], f, visible=True, scale_mult=1.25)
        p2.animate_eye_wisps(h["k_wisps"], f, visible=True, scale_mult=1.25)
        for m in h["hairs"]["brian"]: m.height = 0.085
        for m in h["hairs"]["kyle"]: m.height = 0.085

        cc.pose_joint(brian, "lean", (14, 0, 0)); cc.pose_joint(brian, "shoulder_R", (-88, 12, -16))
        cc.pose_joint(kyle, "lean", (14, 0, 0)); cc.pose_joint(kyle, "shoulder_L", (-88, -12, 16))
        p2.apply_lipsync_face(brian, "bigHappy", "brian", f, ls)
        p2.apply_lipsync_face(kyle, "embarrassed" if f < 2520 else "scream", "kyle", f, ls, redeyes=(f >= 2520))

        fired = f >= 2575
        exploded = f >= 2635
        h["gold_light"].data.energy = 850.0 if fired else 480.0

        if not exploded:
            p2.set_visibility_tree(h["boss"], True)
            h["boss"].location = Vector((0.0, 4.4, 0.15))
            h["boss"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
            h["huds"]["bf"].hide_render = False
            sc = p2.pop_scale(f, 2204, 1.18, dur=10.0)
            h["huds"]["bf"].scale = (sc, sc, sc)
            h["huds"]["bf"].location = Vector((0.0, -0.85, 2.52))
            if fired:
                h["beam"].hide_render = False
                h["beam"].location = Vector((0.0, 1.5, 1.35))
                h["beam"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
                b_rad = 1.0 + 0.35 * math.sin(f * 1.6)
                h["beam"].scale = (1.0, b_rad, b_rad)
            p2.set_cam(cam, (0.45, -5.65, 1.28), (0.0, 1.4, 1.72), lens=30.0, dof_fstop=2.8, roll_deg=-2.0,
                       shake_amp=p2.exp_shake(f, 2575, 0.050, 12.0), f=f)
            p2.set_comp_fx(h["comp"], disp=0.026 if fired else 0.012, bloom_str=0.72 if fired else 0.58)
        else:
            # BOSS EXPLODES INTO MILLION GOLDEN DIGITAL CONFETTI VOXELS! ("Quest... complete.")
            eu = (f - 2635) / 112.0
            for cf, vel, spn in h["confetti"]:
                cf.hide_render = False
                cf.location = Vector((0.0, 4.0, 2.2)) + vel * eu + Vector((0, 0, -1.8 * eu * eu))
                cf.rotation_euler = Euler((f * 0.12 * spn, f * 0.16 * spn, 0), "XYZ")
            p2.set_cam(cam, (0.0, -5.8, 1.42), (0.0, 2.2, 1.85), lens=32.0, dof_fstop=3.0,
                       shake_amp=p2.exp_shake(f, 2635, 0.045, 10.0), f=f)
            p2.set_comp_fx(h["comp"], disp=0.018 * math.exp(-(f - 2635) / 12.0) + 0.004, bloom_str=0.64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=20)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b8_board" if args.mode == "board" else "b8_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    h = setup_scene()
    w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
    p2.setup_eevee_or_cycles(args.engine, w, h_px, 18 if args.mode == "board" else args.samples, 0.06, motion_blur=(args.mode == "render"))
    for fr in frames:
        fp = out_dir / (f"b8_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        apply_frame(h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
    print("[B8_DONE]")


if __name__ == "__main__":
    main()
