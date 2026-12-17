"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 4: 'THE FINE PRINT' (57.57s · 1727 frames @ 30fps · 1920x1080).
Short 4 arc & HALF 1 GRAND CLIFFHANGER:
- 4A School Gym Overclock Reward (f 1..305, L65-L66): Quest complete -> Overclock HUD + fast fine print -> Brian taps Accept!
- 4B Courtyard 4-Day Training Montage & HERO BUS OVERTAKE (f 306..818, L67-L70):
  * LV.12 sprint montage -> FILM-GRADE REALISTIC YELLOW SCHOOL BUS (`SchoolBus_Hero`) rolling down courtyard road with
    spinning tires & shocked passengers while Overclock Brian rockets past (`LV.18` -> `LV.25`)!
  * Comedy beat: Josh lounging on courtyard bench eating chips ("Coaching burns mental calories, Brian.")!
- 4C Nana's House Grocery Cardio (f 819..1108, L71-L73): Brian zipping in circles carrying two Sculta `prop_grocery_bag`s
  while Nana chuckles warmly (`BOND +1` glimmer)!
- 4D Courtyard Dusk PA Announcement + LV.25 + CHILLING `HUMANITY: 85%` CLIFF (f 1109..1727, L74-L78):
  * PA intercom tournament warning -> Brian "Friday. I'm ready." -> LV.25 -> HARD SILENCE TWILIGHT SHIFT ->
    Cracked `HUMANITY : 85%` HUD (100% uncropped!) + cold glowing cyan Brian eyes + worried Josh staring in dread!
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

TOTAL_FRAMES = 1727
BOARD_FRAMES = [120, 265, 390, 520, 680, 940, 1365, 1650]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b4.json").read_text(encoding="utf8"))
    return _LS


def scene_kind_for(f: int) -> str:
    if f <= 305:
        return "gym"
    if f <= 818:
        return "yard_day"
    if f <= 1108:
        return "nana"
    return "yard_dusk"


def make_chip_bag(col, name="Josh_Chips"):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -5))
    ob = bpy.context.active_object; ob.name = name
    ob.scale = (0.14, 0.06, 0.22)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mat = bpy.data.materials.new(f"Mat_{name}")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#f2b618")
        bsdf.inputs["Roughness"].default_value = 0.28
        bsdf.inputs["Metallic"].default_value = 0.25
    ob.data.materials.append(mat)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def setup_gym_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.28, rot_z_deg=20, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.66, chroma_disp=0.005)
    col = bpy.data.collections.new("B4_GymActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-1.2, 0.0, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="angryFrown", location=(4.2, 1.4, 0.0))
    cc.enable_hair_motion(brian, wind_amp=0.036, speed=0.20)
    cc.enable_hair_motion(kyle, wind_amp=0.025, speed=0.18)

    hud_oc, _, _ = p2.make_holo_panel(col, "B4_HUD_Overclock", HUD_DIR / "b4_overclock_reward.png", 1.56, 0.84, emission=3.5)
    hud_oc.location = Vector((0.35, -0.10, 1.48))
    hud_oc.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")

    ed.add_area_light("B4_GymTop", (0.0, -1.0, 6.8), (0.0, 0.0, 0.8), energy=1050, size=4.5, color=(1.0, 0.96, 0.90))
    ed.add_area_light("B4_GymCyan", (0.5, -1.2, 1.8), (-1.2, 0.0, 1.2), energy=320, size=1.4, color=(0.20, 0.88, 1.0))
    cam = ed.create_camera("Cam_B4Gym", (-0.35, -3.25, 1.38), (-0.35, 0.0, 1.34), lens=34.0, dof_fstop=2.6)
    return {"kind": "gym", "cam": cam, "comp": comp, "brian": brian, "kyle": kyle, "hud_oc": hud_oc}


def apply_gym_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, cam = h["brian"], h["kyle"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(kyle)

    brian["world"].location = Vector((-1.2, 0.0, 0.0))
    kyle["world"].location = Vector((4.2, 1.4, 0.0))
    p2.face_toward(brian, (0.35, -0.10), offset_deg=-14)
    p2.face_toward(kyle, (-1.2, 0.0))

    p2.pose_idle_alive(brian, f, mood="excited", talking=(238 <= f <= 291))
    p2.pose_idle_alive(kyle, f, mood="cocky")
    if f >= 238:
        # Brian impatiently slaps [ ACCEPT ]!
        tap = 14.0 * math.sin((f - 238) * 0.55)
        cc.pose_joint(brian, "shoulder_R", (-78 + tap * 0.4, 14, -8))
        cc.pose_joint(brian, "fore_R", (-18 - tap, 0, 0))
    p2.look_at_head(brian, (0.35, -0.10, 1.48))

    p2.apply_lipsync_face(brian, "bigHappy" if f >= 200 else "amazed", "brian", f, ls,
                          sysglow=(f >= 255), emit_strength=12.5)
    cc.set_canonical_face(kyle, "angryFrown")

    sc = p2.pop_scale(f, 16, 1.0, dur=12.0)
    h["hud_oc"].scale = (sc, sc, sc)
    h["hud_oc"].location = Vector((0.35, -0.10, 1.48 + 0.02 * math.sin(f * 0.12)))

    t = p2.smoothstep((f - 1) / 304.0)
    p2.set_cam(cam, p2.lerp_vec((0.15, -3.45, 1.38), (-0.15, -2.95, 1.38), t),
               (-0.35, 0.05, 1.36), lens=34.0, dof_fstop=2.6,
               shake_amp=p2.exp_shake(f, 265, 0.025, 8.0), f=f)
    p2.set_comp_fx(h["comp"], disp=0.015 * math.exp(-max(0, f - 265) / 8.0) + 0.005, bloom_str=0.54)


def setup_yard_day_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=65, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.004)
    col = bpy.data.collections.new("B4_YardDayActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident_sysglow", location=(0, -15.0, 0.04))
    josh = cc.load_canonical_character("josh", expression="smug", location=(-3.6, -5.2, 0.04))
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.085, speed=0.30)
    j_hair = cc.enable_hair_motion(josh, wind_amp=0.025, speed=0.16)

    bus_root, bus_wheels = p2.load_school_bus_hero(location=(-3.5, -13.0, 0.02), rot_z_deg=0.0)
    trail = p2.make_overclock_trail(col, "B4_OverclockTrail", color_hex="#24ecff", n_needles=12)
    chips = make_chip_bag(col, "B4_JoshChips")
    clipb = sp.load_prop("prop_coach_clipboard", col, location=(0, 0, -5), scale=1.05, instance_name="B4_JoshClipboard")

    # Realistic Slatted Wooden + Cast-Iron Park Bench (seat top exact Z=0.38m -> matches Josh seated thigh Z=0.373m & shoes on ground Z=0.04m!)
    m_wd = bpy.data.materials.new("Mat_B4BenchWood")
    bsdf_w = m_wd.node_tree.nodes["Principled BSDF"]
    bsdf_w.inputs["Base Color"].default_value = ed.hex_to_linear("#6e4326")
    bsdf_w.inputs["Roughness"].default_value = 0.52
    m_iron = bpy.data.materials.new("Mat_B4BenchIron")
    bsdf_i = m_iron.node_tree.nodes["Principled BSDF"]
    bsdf_i.inputs["Base Color"].default_value = ed.hex_to_linear("#1c2028")
    bsdf_i.inputs["Metallic"].default_value = 0.85
    bsdf_i.inputs["Roughness"].default_value = 0.36

    bench_parts = []
    # 3 wooden seat slats (top Z = 0.38m)
    for sy in (-5.06, -4.90, -4.74):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-3.6, sy, 0.36))
        o = bpy.context.active_object; o.scale = (1.75, 0.13, 0.04); o.data.materials.append(m_wd); bench_parts.append(o)
    # 3 wooden backrest slats
    for sz in (0.56, 0.72, 0.88):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-3.6, -4.64, sz))
        o = bpy.context.active_object; o.scale = (1.75, 0.045, 0.12); o.data.materials.append(m_wd); bench_parts.append(o)
    # Cast-iron side legs + armrests
    for lx in (-4.38, -2.82):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, -5.08, 0.21))
        o = bpy.context.active_object; o.scale = (0.06, 0.07, 0.34); o.data.materials.append(m_iron); bench_parts.append(o)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, -4.66, 0.48))
        o = bpy.context.active_object; o.scale = (0.06, 0.07, 0.88); o.data.materials.append(m_iron); bench_parts.append(o)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, -4.88, 0.56))
        o = bpy.context.active_object; o.scale = (0.07, 0.50, 0.045); o.data.materials.append(m_iron); bench_parts.append(o)
    for o in bench_parts:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)

    hud_lv12, _, _ = p2.make_holo_panel(col, "B4_HUD_LV12", HUD_DIR / "b4_lv_12.png", 1.42, 0.55, emission=3.5)
    hud_lv18, _, _ = p2.make_holo_panel(col, "B4_HUD_LV18", HUD_DIR / "b4_lv_18.png", 1.42, 0.55, emission=3.5)
    hud_lv25, _, _ = p2.make_holo_panel(col, "B4_HUD_LV25", HUD_DIR / "b4_lv_25.png", 1.45, 0.56, emission=3.6)
    for ho in (hud_lv12, hud_lv18, hud_lv25):
        ho.hide_render = True

    cam = ed.create_camera("Cam_B4YardDay", (4.0, -18.0, 1.35), (0.0, -13.6, 1.35), lens=32.0, dof_fstop=3.2)
    return {
        "kind": "yard_day", "cam": cam, "comp": comp,
        "brian": brian, "josh": josh, "b_hair": b_hair, "j_hair": j_hair,
        "bus_root": bus_root, "bus_wheels": bus_wheels, "trail": trail,
        "chips": chips, "clipb": clipb,
        "hud_lv12": hud_lv12, "hud_lv18": hud_lv18, "hud_lv25": hud_lv25,
    }


def apply_yard_day_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, josh, cam = h["brian"], h["josh"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(josh)

    h["hud_lv12"].hide_render = True
    h["hud_lv18"].hide_render = True
    h["hud_lv25"].hide_render = True

    if f <= 455:
        # === TRAINING MONTAGE SPRINT (LV.12! L67) ===
        p2.set_visibility_tree(h["bus_root"], False)
        p2.set_visibility_tree(josh["world"], False)
        h["chips"].hide_render = True; p2.set_visibility_tree(h["clipb"], False)
        p2.set_visibility_tree(h["trail"], True)

        u = p2.clamp01((f - 306) / 149.0)
        by = p2.lerp(-4.2, 5.2, u)
        brian["world"].location = Vector((0.4, by, 0.04))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")
        p2.pose_run_cycle(brian, (f - 306) * 0.72, stride=48, arm=56, lean=30)
        for m in h["b_hair"]: m.height = 0.088
        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=13.5)

        h["trail"].location = brian["world"].location
        h["trail"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")

        if f >= 340:
            h["hud_lv12"].hide_render = False
            sc = p2.pop_scale(f, 340, 1.0, dur=10.0)
            h["hud_lv12"].scale = (sc, sc, sc)
            h["hud_lv12"].location = Vector((1.75, by + 0.3, 1.95))
            h["hud_lv12"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

        p2.set_cam(cam, (-2.6, by - 3.6, 1.18), (0.6, by + 0.6, 1.25),
                   lens=32.0, dof_fstop=3.0, roll_deg=-3.5, shake_amp=0.006, f=f)
        p2.set_comp_fx(h["comp"], disp=0.010, bloom_str=0.54)

    elif f <= 580:
        # === PEAK: OVERCLOCK BRIAN ROCKETS PAST FILM-GRADE REALISTIC YELLOW SCHOOL BUS! (L68) ===
        p2.set_visibility_tree(h["bus_root"], True)
        p2.set_visibility_tree(josh["world"], False)
        h["chips"].hide_render = True; p2.set_visibility_tree(h["clipb"], False)
        p2.set_visibility_tree(h["trail"], True)

        u = p2.clamp01((f - 456) / 124.0)
        bus_x = p2.lerp(-4.2, 2.8, u)
        brian_x = p2.lerp(-3.8, 7.6, p2.ease_out(u))
        h["bus_root"].location = Vector((bus_x, -13.0, 0.02))
        p2.spin_bus_wheels(h["bus_wheels"], bus_x + 4.2)

        brian["world"].location = Vector((brian_x, -15.05, 0.04))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
        p2.pose_run_cycle(brian, (f - 456) * 0.78, stride=50, arm=58, lean=32)
        for m in h["b_hair"]: m.height = 0.095
        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=14.0)

        h["trail"].location = brian["world"].location
        h["trail"].rotation_euler = Euler((0, 0, 0), "XYZ")

        # HUD cleanly angled toward camera!
        cam_loc = Vector((brian_x + 4.0, -18.2, 1.35))
        hud_ob = h["hud_lv18"] if f < 530 else h["hud_lv25"]
        hud_ob.hide_render = False
        hud_ob.location = Vector((brian_x + 0.25, -14.7, 2.08))
        # Face HUD squarely toward camera so text is 100% crisp & unskewed!
        ang_hud = p2.angle_to_target((hud_ob.location.x, hud_ob.location.y), (cam_loc.x, cam_loc.y))
        hud_ob.rotation_euler = Euler((0, 0, math.radians(ang_hud)), "XYZ")

        p2.set_cam(cam, cam_loc, (brian_x - 2.6, -13.6, 1.48),
                   lens=32.0, dof_fstop=3.4, roll_deg=-3.5,
                   shake_amp=p2.exp_shake(f, 468, 0.028, 9.0) + 0.006, f=f)
        p2.set_comp_fx(h["comp"], disp=0.013, bloom_str=0.56)

    else:
        # === COMEDY BEAT: JOSH EATING CHIPS ON A BENCH! (L69-L70) ===
        p2.set_visibility_tree(h["bus_root"], False)
        p2.set_visibility_tree(h["trail"], False)
        p2.set_visibility_tree(josh["world"], True)
        h["chips"].hide_render = False; p2.set_visibility_tree(h["clipb"], True)

        brian["world"].location = Vector((-1.55, -5.85, 0.04))
        p2.face_toward(brian, (-3.6, -5.2))
        p2.pose_idle_alive(brian, f, mood="sad", talking=(585 <= f <= 726))
        cc.pose_joint(brian, "lean", (8 + 2 * math.sin(f * 0.32), 0, 0))  # slight tired lean, natural posture!
        p2.look_at_head(brian, (-3.6, -5.2, 1.38))
        for m in h["b_hair"]: m.height = 0.032

        # Josh seated FLUSH ON TOP of slatted wooden bench (Z=-0.18 -> thighs at Z=0.38m on wood, full shins connected, sneakers planted at Z=0.04m!)
        josh["world"].location = Vector((-3.55, -4.92, -0.18))
        p2.face_toward(josh, (-1.55, -5.85), offset_deg=-25)
        p2.pose_seated(josh, lean_x=-4.0, arms_table=False)
        munch = 16.0 * math.sin(f * 0.25) if (600 <= f <= 720) else 0.0
        cc.pose_joint(josh, "shoulder_L", (-42, -14, 0)); cc.pose_joint(josh, "fore_L", (-42, 0, 0))
        cc.pose_joint(josh, "shoulder_R", (-54 + munch, 12, 0)); cc.pose_joint(josh, "fore_R", (-64 - munch, 0, 0))
        p2.look_at_head(josh, (-1.55, -5.85, 1.40))

        bpy.context.view_layer.update()
        h["chips"].location = cc.get_hand_world_pos(josh, "L") + Vector((0.02, -0.04, 0.02))
        # Clipboard resting cleanly FLAT on the wooden bench slats beside Josh (ZERO clipping!)
        h["clipb"].location = Vector((-4.10, -4.90, 0.39))
        h["clipb"].rotation_euler = Euler((0.0, 0.0, math.radians(-18)), "XYZ")

        p2.apply_lipsync_face(brian, "doneStare", "brian", f, ls)
        p2.apply_lipsync_face(josh, "smug" if f >= 730 else "playful", "josh", f, ls)

        if f <= 728:
            t = p2.smoothstep((f - 581) / 147.0)
            p2.set_cam(cam, p2.lerp_vec((-2.25, -8.55, 1.32), (-2.45, -8.15, 1.32), t),
                       (-2.65, -5.50, 1.20), lens=36.0, dof_fstop=2.6, f=f)
        else:
            # Smug close-up on Josh ("Coaching burns mental calories, Brian.")
            t = p2.smoothstep((f - 729) / 89.0)
            p2.set_cam(cam, p2.lerp_vec((-2.65, -7.15, 1.34), (-2.85, -6.95, 1.34), t),
                       (-3.60, -5.22, 1.28), lens=46.0, dof_fstop=2.2, f=f)
        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.45)


def setup_nana_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.45, rot_z_deg=45, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.004)
    col = bpy.data.collections.new("B4_NanaActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-1.4, -0.8, 0.04))
    nana = cc.load_canonical_character("nana", expression="playful", location=(1.1, 0.8, 0.04))
    cc.enable_hair_motion(brian, wind_amp=0.055, speed=0.26)
    cc.enable_hair_motion(nana, wind_amp=0.015, speed=0.14)

    bag_l = sp.load_prop("prop_grocery_bag", col, location=(0, 0, -5), scale=1.05, instance_name="B4_GroceryL")
    bag_r = sp.load_prop("prop_grocery_bag", col, location=(0, 0, -5), scale=1.05, instance_name="B4_GroceryR")
    hud_bond, _, _ = p2.make_holo_panel(col, "B4_HUD_Bond", HUD_DIR / "b4_bond_plus1.png", 1.38, 0.56, emission=3.2)
    hud_bond.hide_render = True

    ed.add_area_light("B4_NanaKey", (0.0, -2.5, 2.6), (0.0, 0.4, 1.1), energy=340, size=2.2, color=(1.0, 0.92, 0.80))
    cam = ed.create_camera("Cam_B4Nana", (0.2, -3.55, 1.42), (0.1, 0.25, 1.24), lens=34.0, dof_fstop=2.8)
    return {
        "kind": "nana", "cam": cam, "comp": comp,
        "brian": brian, "nana": nana, "bag_l": bag_l, "bag_r": bag_r, "hud_bond": hud_bond,
    }


def apply_nana_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, nana, cam = h["brian"], h["nana"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(nana)

    # Brian cheerfully walks/jogs in front of the kitchen table cradling ONE full grocery bag in BOTH hands (zero clipping!)
    ang = (f - 819) * 0.055
    bx = -0.75 + 0.55 * math.sin(ang)
    by = -1.05 + 0.25 * math.cos(ang)
    brian["world"].location = Vector((bx, by, 0.04))
    p2.face_toward(brian, (1.45, 0.85), offset_deg=-20)
    p2.pose_walk_cycle(brian, (f - 819) * 0.34, stride=22, arm=6)
    # Both forearms lifted cleanly in front cradling the paper grocery bag from its sides!
    cc.pose_joint(brian, "shoulder_L", (-36, -12, 10)); cc.pose_joint(brian, "fore_L", (-52, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (-36, 12, -10)); cc.pose_joint(brian, "fore_R", (-52, 0, 0))

    nana["world"].location = Vector((1.55, 0.85, 0.04))
    p2.face_toward(nana, (bx, by))
    p2.pose_idle_alive(nana, f, mood="neutral", talking=(828 <= f <= 920 or 981 <= f <= 1094))
    p2.look_at_head(nana, (bx, by, 1.48))

    bpy.context.view_layer.update()
    mid_h = (cc.get_hand_world_pos(brian, "L") + cc.get_hand_world_pos(brian, "R")) * 0.5
    h["bag_l"].location = mid_h + Vector((0.0, 0.0, -0.22))
    h["bag_l"].rotation_euler = brian["world"].rotation_euler
    # Place 2nd grocery bag neatly upright on the kitchen table (already unpacked!)
    h["bag_r"].location = Vector((-0.68, 0.55, 0.80))
    h["bag_r"].rotation_euler = Euler((0, 0, math.radians(18)), "XYZ")

    p2.apply_lipsync_face(brian, "bigHappy", "brian", f, ls)
    p2.apply_lipsync_face(nana, "bigHappy" if f >= 981 else "playful", "nana", f, ls)

    if f >= 1005:
        h["hud_bond"].hide_render = False
        sc = p2.pop_scale(f, 1005, 1.0, dur=12.0)
        h["hud_bond"].scale = (sc, sc, sc)
        h["hud_bond"].location = Vector((1.45, 0.95, 2.15))
        h["hud_bond"].rotation_euler = Euler((0, 0, math.radians(-12)), "XYZ")
    else:
        h["hud_bond"].hide_render = True

    t = p2.smoothstep((f - 819) / 289.0)
    p2.set_cam(cam, p2.lerp_vec((-0.05, -4.05, 1.44), (0.35, -3.75, 1.42), t),
               (0.35, 0.15, 1.28), lens=32.0, dof_fstop=2.8, f=f)
    p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.46)


def setup_yard_dusk_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.62, rot_z_deg=175, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("B4_DuskActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident", location=(-0.35, -3.5, 0.04))
    josh = cc.load_canonical_character("josh", expression="worried", location=(-1.55, -1.65, 0.04))
    kyle = cc.load_canonical_character("kyle", expression="smug", location=(1.8, 5.2, 0.04))
    st1 = cc.load_canonical_character("student_chloe", expression="worried", location=(-3.8, 1.8, 0.04))
    st2 = cc.load_canonical_character("student_liam", expression="surprised", location=(3.8, 1.6, 0.04))

    for ch in (brian, josh, kyle, st1, st2):
        cc.enable_hair_motion(ch, wind_amp=0.036, speed=0.18)

    b_wisps = p2.make_eye_flame_wisps(col, brian, color_L="#24ecff", color_R="#24ecff", prefix="B4_ColdWisp", height=0.22, bevel=0.014)
    p2.animate_eye_wisps(b_wisps, 1, visible=False)

    hud_lv25, _, _ = p2.make_holo_panel(col, "B4_Dusk_LV25", HUD_DIR / "b4_lv_25.png", 1.40, 0.54, emission=3.5)
    hud_h85, _, _ = p2.make_holo_panel(col, "B4_Dusk_Hum85", HUD_DIR / "b4_humanity_85.png", 1.28, 0.56, emission=3.5)
    hud_lv25.hide_render = True; hud_h85.hide_render = True

    cold_rim = ed.add_area_light("B4_ColdRim", (-1.8, -1.8, 2.2), (-0.35, -3.5, 1.2), energy=220, size=1.4, color=(0.16, 0.84, 1.0))
    cam = ed.create_camera("Cam_B4Dusk", (0.28, -6.35, 1.38), (0.28, -3.55, 1.34), lens=42.0, dof_fstop=2.4)
    return {
        "kind": "yard_dusk", "cam": cam, "comp": comp,
        "brian": brian, "josh": josh, "kyle": kyle, "st1": st1, "st2": st2,
        "b_wisps": b_wisps, "hud_lv25": hud_lv25, "hud_h85": hud_h85, "cold_rim": cold_rim,
    }


def apply_yard_dusk_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, josh, kyle, st1, st2, cam = h["brian"], h["josh"], h["kyle"], h["st1"], h["st2"], h["cam"]
    for ch in (brian, josh, kyle, st1, st2):
        p2.reset_pose(ch)

    brian["world"].location = Vector((-0.68, -3.55, 0.04))
    josh["world"].location = Vector((-1.78, -1.70, 0.04))
    kyle["world"].location = Vector((1.8, 5.2, 0.04))
    p2.face_toward(josh, (-0.68, -3.55))
    p2.face_toward(kyle, (-0.68, -3.55))
    p2.face_toward(st1, (1.8, 5.2)); p2.face_toward(st2, (1.8, 5.2))
    p2.pose_idle_alive(josh, f, mood="scared")
    p2.pose_idle_alive(kyle, f, mood="cocky")
    p2.pose_idle_alive(st1, f, mood="scared"); p2.pose_idle_alive(st2, f, mood="neutral")
    cc.set_canonical_face(josh, "worried")
    cc.set_canonical_face(kyle, "smug_redeyes", emit_strength=12.0)
    cc.set_canonical_face(st1, "worried"); cc.set_canonical_face(st2, "surprised")

    h["hud_lv25"].hide_render = True
    h["hud_h85"].hide_render = True

    if f <= 1338:
        # === PA INTERCOM ANNOUNCEMENT — DUSK COURTYARD TENSION (L74) ===
        p2.face_toward(brian, (1.8, 5.2))  # Brian gazing steadily up at Kyle on the steps!
        p2.pose_idle_alive(brian, f, mood="neutral")
        p2.look_at_head(brian, (1.8, 5.2, 1.54))
        cc.set_canonical_face(brian, "confident")
        p2.animate_eye_wisps(h["b_wisps"], f, visible=False)
        h["cold_rim"].data.energy = 160.0
        t = p2.smoothstep((f - 1109) / 229.0)
        p2.set_cam(cam, p2.lerp_vec((-2.6, -6.2, 1.85), (-0.8, -5.2, 1.48), t),
                   p2.lerp_vec((0.8, 1.8, 1.45), (0.6, 2.6, 1.45), t), lens=34.0, dof_fstop=3.0, f=f)
        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.46)

    elif f <= 1525:
        # === "FRIDAY. I'M READY." + LEVEL 25 REACHED! (L75-L76) ===
        p2.face_toward(brian, (0.68, -3.95))
        p2.pose_idle_alive(brian, f, mood="neutral", talking=(1344 <= f <= 1401))
        p2.look_at_head(brian, (0.68, -3.95, 1.44))
        p2.apply_lipsync_face(brian, "confident", "brian", f, ls, sysglow=(f >= 1414), emit_strength=12.0)
        p2.animate_eye_wisps(h["b_wisps"], f, visible=(f >= 1430), scale_mult=0.75)
        h["cold_rim"].data.energy = 280.0

        if f >= 1414:
            h["hud_lv25"].hide_render = False
            sc = p2.pop_scale(f, 1414, 1.0, dur=10.0)
            h["hud_lv25"].scale = (sc, sc, sc)
            h["hud_lv25"].location = Vector((0.68, -3.85, 1.48))
            h["hud_lv25"].rotation_euler = Euler((0, 0, math.radians(-16)), "XYZ")

        t = p2.smoothstep((f - 1339) / 186.0)
        p2.set_cam(cam, p2.lerp_vec((0.35, -6.45, 1.38), (0.25, -6.15, 1.38), t),
                   (0.22, -3.55, 1.34), lens=42.0, dof_fstop=2.4, f=f)
        p2.set_comp_fx(h["comp"], disp=0.006, bloom_str=0.52)

    else:
        # === HALF 1 GRAND CLIFFHANGER: HARD SILENCE + CRACKED `HUMANITY : 85%`! (L77-L78) ===
        # Shift world dimmer into eerie cold twilight!
        w_bg = bpy.context.scene.world.node_tree.nodes.get("Background")
        if w_bg:
            w_bg.inputs["Strength"].default_value = 0.34
        p2.face_toward(brian, (0.64, -3.72), offset_deg=-12)
        p2.pose_idle_alive(brian, f, mood="neutral", talking=(1629 <= f <= 1681))
        if 1629 <= f <= 1681:
            # Casual unbothered shrug ("Cool. Whatever that means.")
            sh = math.sin(p2.clamp01((f - 1629) / 48.0) * math.pi)
            cc.pose_joint(brian, "shoulder_L", (-14 * sh, -18 * sh, 0))
            cc.pose_joint(brian, "shoulder_R", (-14 * sh, 18 * sh, 0))
        p2.look_at_head(brian, (0.64, -3.72, 1.44))
        p2.look_at_head(josh, (-0.68, -3.55, 1.48))

        p2.apply_lipsync_face(brian, "confident", "brian", f, ls, sysglow=True, emit_strength=14.5)
        p2.animate_eye_wisps(h["b_wisps"], f, visible=True, scale_mult=0.95)
        h["cold_rim"].data.energy = 390.0

        # Cracked `HUMANITY : 85%` cleanly separated from Brian's cap/face (ZERO clipping into modal!)
        h["hud_h85"].hide_render = False
        sc = p2.pop_scale(f, 1532, 0.96, dur=8.0)
        h["hud_h85"].scale = (sc, sc, sc)
        h["hud_h85"].location = Vector((0.64, -3.72, 1.44 + 0.014 * math.sin(f * 0.12)))
        h["hud_h85"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

        t = p2.smoothstep((f - 1526) / 201.0)
        p2.set_cam(cam, p2.lerp_vec((0.08, -6.65, 1.38), (0.04, -6.20, 1.38), t),
                   (0.02, -3.58, 1.34), lens=36.0, dof_fstop=2.4,
                   shake_amp=p2.exp_shake(f, 1532, 0.022, 8.0), f=f)
        p2.set_comp_fx(h["comp"], disp=0.022 * math.exp(-max(0, f - 1532) / 9.0) + 0.011, bloom_str=0.58)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b4_board" if args.mode == "board" else "b4_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b4_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = scene_kind_for(fr)
        if cur_h is None or cur_h["kind"] != need:
            if need == "gym":
                cur_h = setup_gym_scene(); exp = 0.06
            elif need == "yard_day":
                cur_h = setup_yard_day_scene(); exp = 0.04
            elif need == "nana":
                cur_h = setup_nana_scene(); exp = 0.14
            else:
                cur_h = setup_yard_dusk_scene(); exp = 0.06
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(engine=args.engine, width=w, height=h_px,
                                     samples=18 if args.mode == "board" else args.samples,
                                     exposure=exp, motion_blur=(args.mode == "render"))
        if need == "gym":
            apply_gym_frame(cur_h, fr)
        elif need == "yard_day":
            apply_yard_day_frame(cur_h, fr)
        elif need == "nana":
            apply_nana_frame(cur_h, fr)
        else:
            apply_yard_dusk_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        if fr % 50 == 0 or fr == frames[-1]:
            print(f"[b4 {args.mode} {args.engine}] frame {fr}/{frames[-1]}", flush=True)
    print("[B4_DONE]")


if __name__ == "__main__":
    main()
