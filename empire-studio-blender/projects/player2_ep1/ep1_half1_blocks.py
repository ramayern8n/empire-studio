"""Empire Cinema 2.5 — PLAYER 2 Episode 1: HALF 1 BLOCKS 1-4 (Refined Look Board v2).
Fixes all 6 framing/blocking items caught on v1 contact sheet:
- Clears baked background extras from hero action lanes (`hide_extras_near`)
- Keeps 100% of every Cinema 2.5 `[ ]` HUD comfortably inside 16:9 safe margins
- Shows Brian's hilarious electrocuted face in 2B, full cafeteria spill + Maya in 1B,
  unobstructed crimson Kyle LV.38 in 2D, clean Hallway Intimidate & Cone Chase in 3A/3B,
  and bigger hero Brian overtaking the yellow Sculta School Bus in 4C!
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
HUD_DIR = EP1_DIR / "hud"
BOARD_DIR = EP1_DIR / "half1_board"

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
sys.path.insert(0, str(EP1_DIR))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp
import p2_cinema25 as p2


def hide_baked_extras_in_set(keep_far_from=None, min_dist: float = 4.0):
    """Hide baked secondary students inside sets when they stand inside a hero shot's camera/action lane."""
    for ob in list(bpy.data.objects):
        if ob.name.startswith("Char_student_") or ob.name.startswith("Char_coach_"):
            if keep_far_from is None:
                p2.set_visibility_tree(ob, False)
            else:
                if (ob.location - Vector(keep_far_from)).length < min_dist:
                    p2.set_visibility_tree(ob, False)


def _render_still(out_name: str, cam_loc, cam_tgt, lens=38.0, dof=2.8, roll=0.0,
                  samples=20, w=960, h=540, exposure=0.08, comp=None, disp=0.004, bloom=0.45):
    ed.setup_render_gpu(engine="CYCLES", width=w, height=h, samples=samples, exposure=exposure,
                        look="AgX - Punchy", motion_blur=False)
    bpy.context.scene.cycles.adaptive_threshold = 0.04
    cam = bpy.context.scene.camera or ed.create_camera("Cam_Board", cam_loc, cam_tgt, lens=lens, dof_fstop=dof)
    p2.set_cam(cam, cam_loc, cam_tgt, lens=lens, dof_fstop=dof, roll_deg=roll, f=1)
    p2.set_comp_fx(comp, disp=disp, bloom_str=bloom)
    fp = BOARD_DIR / out_name
    bpy.context.scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print(f"[half1 board v2] {out_name}", flush=True)


def board_block1():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    hide_baked_extras_in_set(keep_far_from=(-3.5, 1.5, 0), min_dist=5.5)
    hide_baked_extras_in_set(keep_far_from=(-2.6, -13.5, 0), min_dist=4.2)
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.42, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B1_Actors")
    bpy.context.scene.collection.children.link(col)

    # 1A: Hallway Lockers — Brian (left) pinned, Kyle (center-right) smug low angle, Marcus filming!
    brian = cc.load_canonical_character("brian", expression="worried", location=(-4.3, 1.95, 0.0), rot_z_deg=55)
    kyle = cc.load_canonical_character("kyle", expression="cocky", location=(-2.9, 1.60, 0.0), rot_z_deg=-55)
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(-2.0, 0.85, 0.0), rot_z_deg=-38)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-5.3, 1.35, 0.0), rot_z_deg=45)
    for ch in (brian, kyle, marcus, josh):
        cc.enable_hair_motion(ch, wind_amp=0.025, speed=0.16)
    cc.pose_joint(brian, "lean", (-10, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (-24, -18, 12)); cc.pose_joint(brian, "shoulder_R", (-24, 18, -12))
    cc.pose_joint(kyle, "lean", (6, 0, 8)); cc.pose_joint(kyle, "shoulder_R", (-74, 18, -14)); cc.pose_joint(kyle, "fore_R", (-22, 0, 0))
    cc.pose_joint(marcus, "shoulder_R", (-68, 12, -8)); cc.pose_joint(marcus, "fore_R", (-42, 0, 0))
    bpy.context.view_layer.update()
    sp.load_prop("prop_smartphone", col, location=cc.get_hand_world_pos(marcus, "R") + Vector((-0.06, 0.0, 0.05)), rot_z_deg=-40, scale=1.15, instance_name="Marcus_Phone")
    ed.add_area_light("B1_HallKey", (-3.8, -1.6, 2.5), (-3.5, 1.6, 1.15), energy=340, size=2.4, color=(1.0, 0.96, 0.90))
    _render_still("b1_01_hallway_bully.png", (-4.8, -1.85, 1.08), (-3.25, 1.55, 1.15), lens=32.0, dof=2.8, roll=1.5, exposure=0.14, comp=comp)

    # 1B: Sunlit Cafeteria — Spaghetti tray spilled clearly on floor, Maya helping Brian, Rope Boy HUD clean!
    maya = cc.load_canonical_character("maya", expression="bigHappy", location=(-4.05, -13.0, 0.0), rot_z_deg=42)
    cc.enable_hair_motion(maya, wind_amp=0.032, speed=0.18)
    brian["world"].location = Vector((-2.95, -13.1, 0.0)); brian["world"].rotation_euler = Euler((0, 0, math.radians(-16)), "XYZ")
    p2.reset_pose(brian); cc.set_canonical_face(brian, "embarrassed")
    cc.pose_joint(brian, "lean", (12, 0, 0)); cc.pose_joint(brian, "head", (6, 0, -14))
    cc.pose_joint(brian, "shoulder_L", (-18, -14, 0)); cc.pose_joint(brian, "shoulder_R", (-38, 16, 0))
    cc.pose_joint(maya, "lean", (8, 0, 0)); cc.pose_joint(maya, "shoulder_R", (-52, 14, -8)); cc.pose_joint(maya, "fore_R", (-24, 0, 0))
    kyle["world"].location = Vector((-1.3, -12.1, 0.0)); kyle["world"].rotation_euler = Euler((0, 0, math.radians(-38)), "XYZ")
    p2.reset_pose(kyle); cc.set_canonical_face(kyle, "laughChevron")
    marcus["world"].location = Vector((-2.0, -11.7, 0.0)); marcus["world"].rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")
    p2.reset_pose(marcus); cc.set_canonical_face(marcus, "bigHappy")
    sp.load_prop("prop_spaghetti_tray", col, location=(-2.85, -13.95, 0.02), rot_z_deg=28, scale=1.25, instance_name="Spilled_Spaghetti")
    hud_phone, _, _ = p2.make_holo_panel(col, "HUD_RopeBoy", HUD_DIR / "b1_phone_ropeboy.png", 0.68, 1.08, emission=2.8)
    hud_phone.location = Vector((-0.85, -13.35, 1.38)); hud_phone.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    ed.add_area_light("B1_CafeHeroKey", (-2.6, -16.6, 2.8), (-2.6, -13.0, 1.0), energy=440, size=2.6, color=(1.0, 0.97, 0.92))
    _render_still("b1_02_cafeteria_maya.png", (-2.75, -16.8, 1.38), (-2.55, -13.0, 1.02), lens=34.0, dof=2.8, exposure=0.14, comp=comp)

    # 1C & 1D: Nana's Kitchen + Brian's Dark Room (already 10/10 — kept crisp!)
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.35, rot_z_deg=15, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.004)
    col = bpy.data.collections.new("B1_HomeActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="sad", location=(-1.28, 0.35, 0.04), rot_z_deg=90)
    nana = cc.load_canonical_character("nana", expression="calm", location=(1.28, 0.35, 0.04), rot_z_deg=-90)
    p2.pose_seated(brian, lean_x=14.0); p2.pose_seated(nana, lean_x=6.0)
    cc.pose_joint(brian, "head", (16, 0, 0)); cc.pose_joint(nana, "head", (4, 0, 10))
    ed.add_area_light("Nana_WarmKey", (0.2, -1.8, 2.2), (0.5, 0.5, 1.15), energy=260, size=1.8, color=(1.0, 0.88, 0.70))
    _render_still("b1_03_nana_kitchen.png", (-2.15, -1.45, 1.48), (0.95, 1.45, 1.28), lens=36.0, dof=2.6, exposure=0.14, comp=comp)

    brian["world"].location = Vector((14.2, 1.05, 0.0)); brian["world"].rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    p2.reset_pose(brian); cc.set_canonical_face(brian, "amazed")
    cc.pose_joint(brian, "lean", (-6, 0, 0)); cc.pose_joint(brian, "shoulder_R", (-74, 18, -12)); cc.pose_joint(brian, "fore_R", (-18, 0, 0))
    hud_yes, _, _ = p2.make_holo_panel(col, "HUD_Accept", HUD_DIR / "b1_accept_yesno.png", 1.50, 0.79, emission=3.6)
    hud_yes.location = Vector((15.25, 0.25, 1.42)); hud_yes.rotation_euler = Euler((0, 0, math.radians(-20)), "XYZ")
    ed.add_area_light("Room_SysGlow", (15.3, 0.0, 1.45), (14.2, 1.05, 1.25), energy=210, size=1.3, color=(0.18, 0.86, 1.0))
    ed.add_area_light("Room_Rim", (13.2, 2.6, 2.3), (14.2, 1.05, 1.2), energy=180, size=1.2, color=(0.45, 0.65, 1.0))
    mat_v = p2.make_emissive_mat("Mat_RoomVox", "#26ecff", strength=18.0, alpha=0.88)
    rng = random.Random(19)
    for i in range(28):
        bpy.ops.mesh.primitive_cube_add(size=rng.uniform(0.015, 0.036), location=(14.0 + rng.uniform(-1.0, 2.2), rng.uniform(-0.8, 2.0), rng.uniform(0.4, 2.3)))
        v = bpy.context.active_object; v.visible_shadow = False; v.data.materials.append(mat_v)
        for c in list(v.users_collection): c.objects.unlink(v)
        col.objects.link(v)
    _render_still("b1_04_bedroom_accept.png", (14.55, -2.25, 1.38), (14.78, 0.65, 1.30), lens=36.0, dof=2.4, exposure=0.12, comp=comp, disp=0.008, bloom=0.58)


def board_block2():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.32, rot_z_deg=15, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.005)
    col = bpy.data.collections.new("B2_Room")
    bpy.context.scene.collection.children.link(col)

    # 2A: Toothbrush poke + 100% uncropped LV.1 Stats HUD!
    brian = cc.load_canonical_character("brian", expression="surprised", location=(14.2, 0.85, 0.0), rot_z_deg=-24)
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.032, speed=0.22)
    cc.pose_joint(brian, "shoulder_R", (-72, 14, -8)); cc.pose_joint(brian, "fore_R", (-24, 0, 0))
    bpy.context.view_layer.update()
    brush = sp.load_prop("prop_toothbrush", col, location=cc.get_hand_world_pos(brian, "R") + Vector((0.06, -0.04, 0.02)), rot_z_deg=-35, scale=1.6, instance_name="Brian_Brush")
    hud_stats, _, _ = p2.make_holo_panel(col, "HUD_Stats", HUD_DIR / "b2_stats_lv1.png", 1.42, 0.94, emission=3.2)
    hud_stats.location = Vector((15.32, 0.35, 1.44)); hud_stats.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    ed.add_area_light("B2_RoomSys", (15.4, -0.4, 1.7), (14.2, 0.85, 1.25), energy=240, size=1.4, color=(0.28, 0.88, 1.0))
    ed.add_area_light("B2_RoomFill", (13.2, -1.6, 2.2), (14.2, 0.85, 1.15), energy=190, size=1.8, color=(1.0, 0.95, 0.88))
    _render_still("b2_01_toothbrush_stats.png", (14.75, -2.55, 1.42), (14.82, 0.55, 1.32), lens=34.0, dof=2.6, exposure=0.14, comp=comp)

    # 2B: Wall Push-up Exploit ZAP! (3/4 front-side angle so Brian's hilarious shocked face + frizzed hair shine!)
    hud_stats.hide_render = True; p2.set_visibility_tree(brush, False)
    brian["world"].location = Vector((16.1, 1.45, 0.0)); brian["world"].rotation_euler = Euler((0, 0, math.radians(-62)), "XYZ")
    p2.reset_pose(brian); cc.set_canonical_face(brian, "hollowShock")
    cc.pose_joint(brian, "lean", (16, 0, 0))
    cc.pose_joint(brian, "head", (-6, 0, 32))  # head snaps shocked toward camera!
    cc.pose_joint(brian, "shoulder_L", (-84, -12, 0)); cc.pose_joint(brian, "shoulder_R", (-84, 12, 0))
    for m in b_hair:
        m.height = 0.125
    shock_root, _ = p2.make_electric_shock_fx(col, "WallZap", n_bolts=12)
    shock_root.location = brian["world"].location
    hud_zap, _, _ = p2.make_holo_panel(col, "HUD_Zap", HUD_DIR / "b2_exploit_zap.png", 1.42, 0.61, emission=3.4)
    hud_zap.location = Vector((14.65, 1.55, 1.56)); hud_zap.rotation_euler = Euler((0, 0, math.radians(16)), "XYZ")
    ed.add_area_light("ZapFlash", (15.5, 0.5, 1.5), (16.1, 1.45, 1.2), energy=220, size=1.0, color=(1.0, 0.90, 0.40))
    _render_still("b2_02_wall_pushup_zap.png", (14.35, -1.65, 1.34), (15.42, 1.48, 1.24), lens=34.0, dof=2.6, roll=-4.0, exposure=0.10, comp=comp, disp=0.022, bloom=0.58)

    # 2C & 2D: School Courtyard (`school_courtyard.blend`) — CLEAR baked extras from Kyle's sightline!
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    hide_baked_extras_in_set(keep_far_from=(0.5, 3.0, 0), min_dist=6.0)
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=65, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.45, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B2_Yard")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(0.95, -2.4, 0.04), rot_z_deg=175)
    josh = cc.load_canonical_character("josh", expression="hollowShock", location=(-1.15, -4.6, 0.12), rot_z_deg=178)
    cc.enable_hair_motion(brian, wind_amp=0.075, speed=0.28)
    p2.pose_run_cycle(brian, phase=1.1, stride=46.0, arm=52.0, lean=26.0)
    p2.pose_seated(josh, lean_x=18.0, arms_table=False)
    cc.pose_joint(josh, "shoulder_L", (-64, -10, 0)); cc.pose_joint(josh, "shoulder_R", (-64, 10, 0))
    sp.load_prop("prop_bicycle", col, location=(-1.15, -4.55, 0.04), rot_z_deg=88.0, scale=1.12, instance_name="Josh_RaceBike")
    trail = p2.make_overclock_trail(col, "Speed9_Trail", color_hex="#26ecff", n_needles=10)
    trail.location = brian["world"].location; trail.rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
    hud_lv5, _, _ = p2.make_holo_panel(col, "HUD_LV5", HUD_DIR / "b2_levelup_lv5.png", 1.70, 0.83, emission=3.4)
    hud_lv5.location = Vector((2.25, -1.6, 1.82)); hud_lv5.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    _render_still("b2_03_bike_race_peak.png", (0.15, -7.8, 1.32), (0.35, -2.5, 1.15), lens=32.0, dof=2.8, roll=-3.0, exposure=0.04, comp=comp, disp=0.008, bloom=0.52)

    # 2D: CLIFF — 100% UNOBSTRUCTED Crimson Kyle LV.38 + Red Eye Flames!
    p2.set_visibility_tree(trail, False); hud_lv5.hide_render = True
    kyle = cc.load_canonical_character("kyle", expression="angryFrown_redeyes", location=(1.2, 5.2, 0.04), rot_z_deg=-10)
    cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=14.0)
    cc.enable_hair_motion(kyle, wind_amp=0.055, speed=0.22)
    kw = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B2_KyleWisp", height=0.28, bevel=0.018)
    p2.animate_eye_wisps(kw, 12, visible=True, scale_mult=1.2)
    hud_kyle, _, _ = p2.make_holo_panel(col, "HUD_AppraiseKyle", HUD_DIR / "b2_appraise_kyle.png", 1.95, 0.87, emission=3.6)
    hud_kyle.location = Vector((1.2, 5.2, 2.28)); hud_kyle.rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
    ed.add_area_light("KyleYardRim", (2.8, 7.2, 2.6), (1.2, 5.2, 1.2), energy=520, size=1.8, color=(1.0, 0.14, 0.20))
    _render_still("b2_04_kyle_lv38_cliff.png", (0.55, 1.45, 1.05), (1.20, 5.2, 1.56), lens=38.0, dof=2.4, roll=3.0, exposure=0.02, comp=comp, disp=0.016, bloom=0.56)


def board_block3():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    hide_baked_extras_in_set()  # Empty corridor as written in script!
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.35, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("B3_Hall")
    bpy.context.scene.collection.children.link(col)

    # 3A: Empty Hallway INTIMIDATE — Brian pinned left, Kyle intimidating right, crimson ring & HUD uncropped!
    brian = cc.load_canonical_character("brian", expression="terror", location=(-2.0, 1.85, 0.0), rot_z_deg=65)
    kyle = cc.load_canonical_character("kyle", expression="cocky_redeyes", location=(0.2, 1.45, 0.0), rot_z_deg=-65)
    cc.set_canonical_face(kyle, "cocky_redeyes", emit_strength=14.0)
    cc.enable_hair_motion(brian, wind_amp=0.065, speed=0.25); cc.enable_hair_motion(kyle, wind_amp=0.060, speed=0.25)
    kw = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="B3_KWisp", height=0.30)
    p2.animate_eye_wisps(kw, 18, visible=True, scale_mult=1.25)
    cc.pose_joint(brian, "lean", (-16, 0, 0)); cc.pose_joint(brian, "shoulder_L", (-42, -20, 14)); cc.pose_joint(brian, "shoulder_R", (-42, 20, -14))
    cc.pose_joint(kyle, "lean", (10, 0, 0)); cc.pose_joint(kyle, "shoulder_R", (-78, 16, -10))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.025, major_segments=64, location=(0.2, 1.45, 0.06))
    ring_i = bpy.context.active_object; ring_i.visible_shadow = False
    ring_i.data.materials.append(p2.make_emissive_mat("Mat_IntimRing", "#ff1c30", strength=18.0, alpha=0.82))
    for c in list(ring_i.users_collection): c.objects.unlink(ring_i)
    col.objects.link(ring_i)
    hud_em, _, _ = p2.make_holo_panel(col, "HUD_Emerg", HUD_DIR / "b3_emergency_60s.png", 1.72, 0.78, emission=3.5)
    hud_em.location = Vector((-0.85, 1.15, 2.02)); hud_em.rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")
    ed.add_area_light("B3_RedKey", (1.2, -1.2, 2.2), (-0.4, 1.5, 1.2), energy=420, size=2.2, color=(1.0, 0.24, 0.30))
    _render_still("b3_01_intimidate_hall.png", (-2.2, -2.15, 1.12), (-0.85, 1.55, 1.42), lens=30.0, dof=2.6, roll=3.5, exposure=0.10, comp=comp, disp=0.018, bloom=0.60)

    # 3B: Hallway Sprint + Flying Yellow Sculta Wet-Floor Cone (ZERO blocking student!)
    ring_i.hide_render = True; hud_em.hide_render = True
    brian["world"].location = Vector((6.2, -0.1, 0.0)); brian["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
    p2.reset_pose(brian); p2.pose_run_cycle(brian, phase=2.0, stride=46, arm=50, lean=24)
    cc.set_canonical_face(brian, "terror")
    kyle["world"].location = Vector((2.8, 0.3, 0.0)); kyle["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
    p2.reset_pose(kyle); p2.pose_run_cycle(kyle, phase=0.6, stride=42, arm=48, lean=22)
    cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=14.0)
    cone1 = sp.load_prop("prop_wet_floor_cone", col, location=(4.7, -0.35, 0.22), rot_z_deg=25, scale=1.12, instance_name="Hall_WetCone1")
    cone1.rotation_euler = Euler((math.radians(42), math.radians(-24), math.radians(25)), "XYZ")
    sp.load_prop("prop_wet_floor_cone", col, location=(7.4, 1.05, 0.0), rot_z_deg=-15, scale=1.10, instance_name="Hall_WetCone2")
    _render_still("b3_02_hallway_cone_chase.png", (9.4, -0.95, 1.15), (4.8, 0.05, 1.05), lens=30.0, dof=2.8, roll=-3.5, exposure=0.14, comp=comp, disp=0.008, bloom=0.46)


def board_block4():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    hide_baked_extras_in_set(keep_far_from=(0.0, -3.5, 0), min_dist=5.0)
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=65, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.004)
    col = bpy.data.collections.new("B4_Yard")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="confident_sysglow", location=(4.6, -11.9, 0.04), rot_z_deg=-90)
    cc.enable_hair_motion(brian, wind_amp=0.085, speed=0.30)
    p2.pose_run_cycle(brian, phase=1.4, stride=48, arm=56, lean=30)
    cc.set_canonical_face(brian, "confident_sysglow", emit_strength=13.5)

    # 4C: PEAK — Closer hero framing of Brian overtaking the massive Sculta Yellow School Bus!
    sp.load_prop("prop_school_bus", col, location=(-1.4, -14.2, 0.02), rot_z_deg=0.0, scale=1.08, instance_name="School_Bus_Hero")
    oc_trail = p2.make_overclock_trail(col, "Bus_OverclockTrail", color_hex="#24ecff", n_needles=12)
    oc_trail.location = brian["world"].location; oc_trail.rotation_euler = Euler((0, 0, 0), "XYZ")
    hud_lv25, _, _ = p2.make_holo_panel(col, "HUD_LV25", HUD_DIR / "b4_lv_25.png", 1.48, 0.57, emission=3.6)
    hud_lv25.location = Vector((5.2, -11.9, 2.08)); hud_lv25.rotation_euler = Euler((0, 0, math.radians(-26)), "XYZ")
    _render_still("b4_03_overtake_bus_peak.png", (8.2, -14.8, 1.15), (2.4, -12.6, 1.28), lens=30.0, dof=2.8, roll=-4.0, exposure=0.04, comp=comp, disp=0.012, bloom=0.56)

    # 4D: CLIFF — 100% UNCROPPED Cracked `HUMANITY : 85%` + Cold Cyan Brian Eyes + Worried Josh!
    p2.set_visibility_tree(oc_trail, False); hud_lv25.hide_render = True
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.45, rot_z_deg=180, bg_visible=True)
    brian["world"].location = Vector((-0.25, -3.5, 0.04)); brian["world"].rotation_euler = Euler((0, 0, math.radians(12)), "XYZ")
    p2.reset_pose(brian); cc.set_canonical_face(brian, "confident_sysglow", emit_strength=14.0)
    bw = p2.make_eye_flame_wisps(col, brian, color_L="#24ecff", color_R="#24ecff", prefix="B4_ColdWisp", height=0.22, bevel=0.014)
    p2.animate_eye_wisps(bw, 10, visible=True, scale_mult=0.9)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-1.55, -1.6, 0.04), rot_z_deg=-24)
    hud_h85, _, _ = p2.make_holo_panel(col, "HUD_Hum85", HUD_DIR / "b4_humanity_85.png", 1.48, 0.65, emission=3.4)
    hud_h85.location = Vector((0.88, -3.45, 1.48)); hud_h85.rotation_euler = Euler((0, 0, math.radians(-16)), "XYZ")
    ed.add_area_light("B4_ColdRim", (-1.8, -1.8, 2.2), (-0.25, -3.5, 1.2), energy=360, size=1.4, color=(0.16, 0.82, 1.0))
    _render_still("b4_04_humanity85_cliff.png", (0.35, -6.25, 1.36), (0.32, -3.45, 1.32), lens=42.0, dof=2.2, exposure=0.06, comp=comp, disp=0.014, bloom=0.58)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=("all", "b1", "b2", "b3", "b4"), default="all")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    BOARD_DIR.mkdir(parents=True, exist_ok=True)
    if args.only in ("all", "b1"):
        board_block1()
    if args.only in ("all", "b2"):
        board_block2()
    if args.only in ("all", "b3"):
        board_block3()
    if args.only in ("all", "b4"):
        board_block4()
    print("[HALF1_BOARD_V2_DONE]")


if __name__ == "__main__":
    main()
