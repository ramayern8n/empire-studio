"""Empire Cinema 2.5 — PLAYER 2 Ep1 Half 1 Look Board v3 (8 Anime Staging & Upgraded Asset Verification Shots).
Verifies EVERY user fix before full 1080p animation render:
1. Hallway bully: Marcus angled AT Brian filming (zero camera-staring), gleaming glass Trophy Case, reactive extras!
2. Bedroom Awakening: Brian cleanly seated on bed edge (ZERO clipping), facing STRAIGHT AT System HUD, starry moon window + PC desk + posters!
3. Bedroom Stats Poke: Brian cleanly on rug facing STRAIGHT AT Stats HUD with toothbrush!
4. Bike Seated: Josh cleanly ON saddle, hands on handlebars, feet on pedals!
5. Bike Standing-Pedaling: Dynamic anime out-of-saddle sprint!
6. Kyle LV.38 Reveal: Unobstructed crimson aura + eye flames + reactive background students!
7. Film-Grade `SchoolBus_Hero`: Realistic American yellow bus + shocked passengers + Brian Overclock overtake!
8. Humanity 85% Cliff: Cold cyan Brian + cracked HUD + worried Josh!
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
HUD_DIR = EP1_DIR / "hud"
OUT_DIR = EP1_DIR / "board_v3"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
sys.path.insert(0, str(EP1_DIR))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp
import p2_cinema25 as p2


def snap(name: str, cam_loc, cam_tgt, lens=36.0, dof=2.8, roll=0.0, exposure=0.08, comp=None, disp=0.004, bloom=0.45):
    p2.setup_eevee_or_cycles(engine="EEVEE", width=960, height=540, samples=24, exposure=exposure, motion_blur=False)
    cam = bpy.context.scene.camera or ed.create_camera("Cam_V3", cam_loc, cam_tgt, lens=lens, dof_fstop=dof)
    p2.set_cam(cam, cam_loc, cam_tgt, lens=lens, dof_fstop=dof, roll_deg=roll, f=1)
    p2.set_comp_fx(comp, disp=disp, bloom_str=bloom)
    bpy.context.scene.render.filepath = str(OUT_DIR / name)
    bpy.ops.render.render(write_still=True)
    print(f"[board_v3] {name}", flush=True)


def shot_01_hallway():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.48, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.42, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("V3_Hall")
    bpy.context.scene.collection.children.link(col)

    # Hero staging: Brian pinned near lockers left, Kyle towering right facing Brian, Marcus filming STRAIGHT AT BRIAN!
    brian = cc.load_canonical_character("brian", expression="worried", location=(-4.25, 1.85, 0.0), rot_z_deg=0)
    kyle = cc.load_canonical_character("kyle", expression="cocky", location=(-2.75, 1.65, 0.0), rot_z_deg=0)
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(-1.85, 0.85, 0.0), rot_z_deg=0)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-5.15, 1.20, 0.0), rot_z_deg=0)

    # Reactive background extras along corridor margins (watching the confrontation, NEVER camera-staring!)
    ex1 = cc.load_canonical_character("student_chloe", expression="surprised", location=(1.8, 1.95, 0.0), rot_z_deg=0)
    ex2 = cc.load_canonical_character("student_noah", expression="worried", location=(2.6, 1.65, 0.0), rot_z_deg=0)

    for ch in (brian, kyle, marcus, josh, ex1, ex2):
        cc.enable_hair_motion(ch, wind_amp=0.025, speed=0.16)

    # Mathematically locked anime eye-lines!
    p2.face_toward(brian, (-2.75, 1.65), offset_deg=-10)
    p2.face_toward(kyle, (-4.25, 1.85), offset_deg=8)
    p2.face_toward(marcus, (-4.25, 1.85), offset_deg=0)   # Marcus turns & aims phone DIRECTLY at Brian!
    p2.face_toward(josh, (-2.75, 1.65), offset_deg=-8)
    p2.face_toward(ex1, (-3.4, 1.7))
    p2.face_toward(ex2, (-3.4, 1.7))

    p2.pose_idle_alive(brian, 12, mood="scared")
    p2.pose_idle_alive(kyle, 18, mood="cocky", talking=True)
    cc.pose_joint(kyle, "shoulder_R", (-74, 18, -14)); cc.pose_joint(kyle, "fore_R", (-20, 0, 0))
    p2.pose_idle_alive(josh, 24, mood="scared")
    # Marcus holding phone cleanly aimed at Brian!
    cc.pose_joint(marcus, "lean", (6, 0, 0))
    cc.pose_joint(marcus, "shoulder_R", (-76, 10, -8)); cc.pose_joint(marcus, "fore_R", (-38, 0, 0))
    cc.pose_joint(marcus, "shoulder_L", (-52, -16, 12)); cc.pose_joint(marcus, "fore_L", (-42, 0, 0))
    p2.pose_idle_alive(ex1, 30, mood="scared")
    p2.pose_idle_alive(ex2, 42, mood="neutral")

    p2.look_at_head(brian, (-2.75, 1.65, 1.52))
    p2.look_at_head(kyle, (-4.25, 1.85, 1.48))
    p2.look_at_head(marcus, (-4.25, 1.85, 1.45))
    p2.look_at_head(josh, (-2.75, 1.65, 1.52))
    p2.look_at_head(ex1, (-3.5, 1.75, 1.48))
    p2.look_at_head(ex2, (-3.5, 1.75, 1.48))

    bpy.context.view_layer.update()
    hp = cc.get_hand_world_pos(marcus, "R")
    sp.load_prop("prop_smartphone", col, location=hp + Vector((-0.05, 0.03, 0.04)),
                 rot_z_deg=p2.angle_to_target((marcus["world"].location.x, marcus["world"].location.y), (-4.25, 1.85)),
                 scale=1.18, instance_name="Marcus_Phone_V3")

    ed.add_area_light("Hall_HeroKey", (-4.2, -1.5, 2.5), (-3.2, 1.6, 1.15), energy=360, size=2.4, color=(1.0, 0.96, 0.90))
    ed.add_area_light("Hall_TrophyFill", (0.5, -1.2, 2.3), (0.8, 2.2, 1.3), energy=220, size=2.0, color=(1.0, 0.94, 0.82))
    # Frame showing Brian (left), Kyle (center), Marcus aiming phone AT Brian (right), gleaming glass Trophy Case behind!
    snap("v3_01_hallway_bully.png", (-4.95, -1.65, 1.12), (-2.35, 1.68, 1.24), lens=32.0, dof=3.2, roll=1.5, exposure=0.14, comp=comp)


def shot_02_03_bedroom():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.22, rot_z_deg=15, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.005)
    col = bpy.data.collections.new("V3_Bed")
    bpy.context.scene.collection.children.link(col)

    # 2: ANIME REVERSE 3/4 — Brian sits CLEANLY on the front-right edge of his bed (X=13.56, bed ends X=13.45!),
    # feet resting on the rug, facing STRAIGHT AT the glowing System HUD at (15.35, 0.72, 1.38)!
    # Starry night window + moon (Y=3.16), gaming PC desk (X=18.02), shelves & posters visible behind!
    brian = cc.load_canonical_character("brian", expression="amazed", location=(13.62, 1.15, -0.10), rot_z_deg=0)
    cc.enable_hair_motion(brian, wind_amp=0.032, speed=0.20)
    p2.pose_seated(brian, lean_x=10.0, arms_table=False)
    p2.face_toward(brian, (15.35, 0.65))  # Brian turns cleanly RIGHT toward the hologram!
    cc.pose_joint(brian, "shoulder_L", (-26, -12, 0)); cc.pose_joint(brian, "fore_L", (-38, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (-74, 14, -8)); cc.pose_joint(brian, "fore_R", (-18, 0, 0))  # reaching toward YES!
    p2.look_at_head(brian, (15.35, 0.65, 1.36))

    hud_yes, _, _ = p2.make_holo_panel(col, "HUD_Accept_V3", HUD_DIR / "b1_accept_yesno.png", 1.38, 0.72, emission=3.5)
    hud_yes.location = Vector((15.42, 0.62, 1.34))
    # Angled slightly (-24 deg) so BOTH Brian (left) AND camera (front-left) see it clearly, text left-to-right!
    hud_yes.rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")

    ed.add_area_light("Bed_SysGlow", (15.35, 0.45, 1.40), (13.62, 1.15, 1.15), energy=260, size=1.4, color=(0.18, 0.88, 1.0))
    ed.add_area_light("Bed_WarmLamp", (14.0, 2.5, 1.5), (14.6, 1.2, 1.0), energy=140, size=0.9, color=(1.0, 0.82, 0.56))
    ed.add_area_light("Bed_PurplePC", (17.5, 0.6, 1.6), (15.2, 1.1, 1.2), energy=150, size=1.3, color=(0.64, 0.35, 1.0))

    mat_v = p2.make_emissive_mat("Mat_V3Vox", "#26ecff", strength=18.0, alpha=0.86)
    rng = random.Random(21)
    for _ in range(24):
        bpy.ops.mesh.primitive_cube_add(size=rng.uniform(0.014, 0.032),
                                        location=(14.4 + rng.uniform(-0.8, 2.0), rng.uniform(-0.2, 1.8), rng.uniform(0.5, 2.2)))
        v = bpy.context.active_object; v.visible_shadow = False; v.data.materials.append(mat_v)
        for c in list(v.users_collection): c.objects.unlink(v)
        col.objects.link(v)

    # Camera framed so we see Bed + Brian (left) looking RIGHT directly at System HUD (center-right), starry moon window & PC desk behind!
    snap("v3_02_bedroom_ots_system.png", (14.65, -2.05, 1.38), (14.78, 1.05, 1.24), lens=32.0, dof=2.8, exposure=0.14, comp=comp, disp=0.008, bloom=0.55)

    # 3: Toothbrush Stats Poke — Brian standing CLEANLY on the floor rug (X=14.15, Y=0.35), facing STRAIGHT AT Stats HUD!
    hud_yes.hide_render = True
    brian["world"].location = Vector((14.15, 0.45, 0.0))
    p2.reset_pose(brian)
    cc.set_canonical_face(brian, "surprised")
    p2.face_toward(brian, (15.55, 0.35))
    cc.pose_joint(brian, "lean", (6, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (-78, 12, -8)); cc.pose_joint(brian, "fore_R", (-18, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (-14, -12, 0)); cc.pose_joint(brian, "fore_L", (-28, 0, 0))
    p2.look_at_head(brian, (15.55, 0.35, 1.46))

    bpy.context.view_layer.update()
    bh = cc.get_hand_world_pos(brian, "R")
    sp.load_prop("prop_toothbrush", col, location=bh + Vector((0.06, 0.0, 0.02)), rot_z_deg=85, scale=1.55, instance_name="Brian_Brush_V3")

    hud_st, _, _ = p2.make_holo_panel(col, "HUD_Stats_V3", HUD_DIR / "b2_stats_lv1.png", 1.38, 0.92, emission=3.3)
    hud_st.location = Vector((15.62, 0.32, 1.44))
    hud_st.rotation_euler = Euler((0, 0, math.radians(-26)), "XYZ")

    snap("v3_03_bedroom_stats_brush.png", (14.70, -2.15, 1.40), (14.95, 0.72, 1.30), lens=32.0, dof=2.8, exposure=0.18, comp=comp, disp=0.005, bloom=0.46)


def shot_04_to_08_courtyard():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.18, rot_z_deg=65, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.45, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("V3_Yard")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(1.10, -2.2, 0.04), rot_z_deg=180)
    josh = cc.load_canonical_character("josh", expression="surprised", location=(-1.05, -4.0, 0.04), rot_z_deg=180)
    cc.enable_hair_motion(brian, wind_amp=0.075, speed=0.28)
    cc.enable_hair_motion(josh, wind_amp=0.055, speed=0.24)
    bike = sp.load_prop("prop_bicycle", col, location=(-1.05, -4.0, 0.04), rot_z_deg=90.0, scale=1.12, instance_name="Josh_Bike_V3")

    # Reactive students cheering/gasping along courtyard walkway!
    st1 = cc.load_canonical_character("student_maya_friend" if False else "student_chloe", expression="amazed", location=(-4.2, -1.5, 0.04), rot_z_deg=0)
    st2 = cc.load_canonical_character("student_liam", expression="surprised", location=(4.2, -1.2, 0.04), rot_z_deg=0)
    p2.face_toward(st1, (0.0, -2.5)); p2.face_toward(st2, (0.0, -2.5))

    # 4: Josh SEATED CLEANLY ON SADDLE (side-3/4 angle so saddle/hands/feet alignment is 100% verifiable!)
    p2.pose_bike_rider(josh, bike, (-1.05, -4.0, 0.04), bike_rot_z_deg=90.0, pedal_phase=0.6, standing=False, look_yaw_deg=-24.0)
    p2.pose_run_cycle(brian, phase=1.2, stride=46, arm=52, lean=24)
    trail = p2.make_overclock_trail(col, "V3_SpeedTrail", color_hex="#26ecff", n_needles=10)
    trail.location = brian["world"].location; trail.rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")
    snap("v3_04_bike_seated_race.png", (-3.15, -5.85, 1.18), (-0.35, -3.45, 1.05), lens=36.0, dof=3.2, roll=-2.0, exposure=0.04, comp=comp)

    # 5: Josh STANDING-PEDALING ANIME SPRINT (`standing=True`) as Brian rockets ahead!
    cc.set_canonical_face(josh, "hollowShock")
    p2.pose_bike_rider(josh, bike, (-1.05, -3.5, 0.04), bike_rot_z_deg=90.0, pedal_phase=1.35, standing=True, look_yaw_deg=-28.0)
    brian["world"].location = Vector((1.05, -1.4, 0.04))
    trail.location = brian["world"].location
    hud_lv5, _, _ = p2.make_holo_panel(col, "HUD_LV5_V3", HUD_DIR / "b2_levelup_lv5.png", 1.55, 0.76, emission=3.4)
    hud_lv5.location = Vector((2.25, -1.2, 1.88)); hud_lv5.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    snap("v3_05_bike_standing_sprint.png", (-2.65, -6.25, 1.15), (-0.05, -2.55, 1.12), lens=34.0, dof=3.0, roll=-3.5, exposure=0.04, comp=comp, disp=0.008, bloom=0.52)

    # 6: Unobstructed Crimson Kyle LV.38 + Red Eye Flames + Reactive Background Students!
    p2.set_visibility_tree(trail, False); hud_lv5.hide_render = True; p2.set_visibility_tree(bike, False)
    p2.set_visibility_tree(brian["world"], False); p2.set_visibility_tree(josh["world"], False)
    kyle = cc.load_canonical_character("kyle", expression="angryFrown_redeyes", location=(1.1, 5.2, 0.04), rot_z_deg=-8)
    cc.set_canonical_face(kyle, "angryFrown_redeyes", emit_strength=14.0)
    cc.enable_hair_motion(kyle, wind_amp=0.055, speed=0.22)
    kw = p2.make_eye_flame_wisps(col, kyle, color_L="#ff1a32", color_R="#ff1a32", prefix="V3_KyleWisp", height=0.28, bevel=0.018)
    p2.animate_eye_wisps(kw, 12, visible=True, scale_mult=1.2)
    p2.pose_idle_alive(kyle, 16, mood="cocky")
    st1["world"].location = Vector((-1.9, 6.9, 0.04)); cc.set_canonical_face(st1, "worried"); p2.face_toward(st1, (1.1, 5.2))
    st2["world"].location = Vector((3.6, 6.8, 0.04)); cc.set_canonical_face(st2, "terror"); p2.face_toward(st2, (1.1, 5.2))
    hud_kyle, _, _ = p2.make_holo_panel(col, "HUD_Kyle_V3", HUD_DIR / "b2_appraise_kyle.png", 1.85, 0.82, emission=3.5)
    hud_kyle.location = Vector((1.1, 5.2, 2.26)); hud_kyle.rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
    ed.add_area_light("KyleV3Rim", (2.8, 7.2, 2.6), (1.1, 5.2, 1.2), energy=520, size=1.8, color=(1.0, 0.14, 0.20))
    snap("v3_06_kyle_lv38_reveal.png", (0.55, 1.55, 1.05), (1.10, 5.2, 1.52), lens=38.0, dof=2.4, roll=3.0, exposure=0.02, comp=comp, disp=0.015, bloom=0.56)

    # 7: FILM-GRADE REALISTIC YELLOW SCHOOL BUS (`SchoolBus_Hero`) + Brian Overclock Overtake!
    p2.set_visibility_tree(kyle["world"], False); p2.animate_eye_wisps(kw, 1, visible=False); hud_kyle.hide_render = True
    p2.set_visibility_tree(st1["world"], False); p2.set_visibility_tree(st2["world"], False)
    p2.set_visibility_tree(brian["world"], True)

    bus_root, wheels = p2.load_school_bus_hero(location=(-0.5, -13.0, 0.02), rot_z_deg=0.0)
    p2.spin_bus_wheels(wheels, 4.2)
    # Brian rockets past on the -Y side (driver/passenger window side so shocked students stare right at him!)
    brian["world"].location = Vector((4.8, -15.05, 0.04))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(90)), "XYZ")  # running along +X!
    p2.reset_pose(brian); p2.pose_run_cycle(brian, phase=1.4, stride=48, arm=56, lean=30)
    cc.set_canonical_face(brian, "confident_sysglow", emit_strength=13.5)
    p2.set_visibility_tree(trail, True)
    trail.location = brian["world"].location; trail.rotation_euler = Euler((0, 0, 0), "XYZ")
    hud_lv25, _, _ = p2.make_holo_panel(col, "HUD_LV25_V3", HUD_DIR / "b4_lv_25.png", 1.45, 0.56, emission=3.5)
    hud_lv25.location = Vector((4.8, -14.8, 2.08)); hud_lv25.rotation_euler = Euler((0, 0, math.radians(-22)), "XYZ")
    snap("v3_07_bus_hero_overtake.png", (8.8, -18.2, 1.35), (1.8, -13.6, 1.45), lens=32.0, dof=3.4, roll=-3.5, exposure=0.04, comp=comp, disp=0.012, bloom=0.54)

    # 8: HALF 1 FINAL CLIFF — Cracked `HUMANITY: 85%` + Cold Cyan Brian + Worried Josh looking at Brian!
    p2.set_visibility_tree(bus_root, False); p2.set_visibility_tree(trail, False); hud_lv25.hide_render = True
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.45, rot_z_deg=180, bg_visible=True)
    brian["world"].location = Vector((-0.35, -3.5, 0.04))
    p2.reset_pose(brian)
    p2.face_toward(brian, (0.85, -3.95))  # Brian looking straight at the Humanity 85% HUD!
    cc.set_canonical_face(brian, "confident_sysglow", emit_strength=14.0)
    p2.look_at_head(brian, (0.85, -3.95, 1.44))
    bw = p2.make_eye_flame_wisps(col, brian, color_L="#24ecff", color_R="#24ecff", prefix="V3_ColdWisp", height=0.22, bevel=0.014)
    p2.animate_eye_wisps(bw, 10, visible=True, scale_mult=0.9)

    p2.set_visibility_tree(josh["world"], True)
    josh["world"].location = Vector((-1.55, -1.65, 0.04))
    p2.reset_pose(josh); cc.set_canonical_face(josh, "worried")
    p2.face_toward(josh, (-0.35, -3.5))
    p2.look_at_head(josh, (-0.35, -3.5, 1.48))

    hud_h85, _, _ = p2.make_holo_panel(col, "HUD_Hum85_V3", HUD_DIR / "b4_humanity_85.png", 1.46, 0.64, emission=3.4)
    hud_h85.location = Vector((0.88, -3.85, 1.44)); hud_h85.rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    ed.add_area_light("V3_ColdRim", (-1.8, -1.8, 2.2), (-0.35, -3.5, 1.2), energy=360, size=1.4, color=(0.16, 0.82, 1.0))
    snap("v3_08_humanity85_cliff.png", (0.28, -6.35, 1.38), (0.28, -3.55, 1.34), lens=42.0, dof=2.4, exposure=0.06, comp=comp, disp=0.014, bloom=0.58)


def main():
    shot_01_hallway()
    shot_02_03_bedroom()
    shot_04_to_08_courtyard()
    print("[BOARD_V3_ALL_DONE]")


if __name__ == "__main__":
    main()
