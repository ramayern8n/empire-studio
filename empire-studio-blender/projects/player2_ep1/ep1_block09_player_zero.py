"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 9: 'PLAYER ZERO' (67.67s · 2030 frames @ 30fps · 1920x1080).
HEART + COMEDY + JAW-DROPPING SEASON 2 CLIFFHANGER:
- 9A School Gym Confetti Aftermath (f 1..718, L146-L152):
  * `HUMANITY : 1% (RISING)` -> Kyle sincerely apologizes to Brian & Josh -> "You owe me a pie." / "Best ride of my life."
- 9B Sunlit Cafeteria Next Day (f 719..1400, L153-L156):
  * Kyle sitting with Brian & Josh eating Sculta `prop_apple_pie` -> Maya arrives smiling ("Hey, Rope Boy. Mind if I sit here?") ->
    Brian blushes happily + comments CTA!
- 9C Night in Nana's Cozy Kitchen — `PLAYER ZERO` REVEAL (f 1401..2030, L157-L162):
  * Sweet soup banter ("Yes, Nana." / "Liar.") -> Brian exits -> Nana double-taps the 1985 Arcade Trophy ->
  * RETRO 1985 GREEN 8-BIT WINDOW (`PLAYER ZERO DETECTED · SCHOOLWIDE ROLLOUT: 48 HOURS`) lights Nana's badass smirk!
  * Final Cliff: `SEASON 2 : EVERYONE GETS A SYSTEM`!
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

TOTAL_FRAMES = 2030
BOARD_FRAMES = [80, 340, 620, 860, 1090, 1580, 1850, 1980]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b9.json").read_text(encoding="utf8"))
    return _LS


def scene_kind_for(f: int) -> str:
    if f <= 718:
        return "gym"
    if f <= 1400:
        return "cafe"
    return "nana"


def setup_gym_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.34, rot_z_deg=20, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.004)
    col = bpy.data.collections.new("B9_GymActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-1.1, 0.0, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="sad", location=(1.1, 0.0, 0.0))
    josh = cc.load_canonical_character("josh", expression="bigHappy", location=(-2.4, 0.6, 0.0))
    for ch in (brian, kyle, josh):
        cc.enable_hair_motion(ch, wind_amp=0.025, speed=0.16)

    # Gentle falling golden digital confetti!
    confetti = []
    rng = random.Random(909)
    mat_g = p2.make_emissive_mat("Mat_B9Conf", "#ffde45", strength=14.0, alpha=0.88)
    for i in range(32):
        p0 = Vector((rng.uniform(-4.0, 4.0), rng.uniform(-2.0, 2.5), rng.uniform(0.8, 4.2)))
        bpy.ops.mesh.primitive_cube_add(size=rng.uniform(0.03, 0.07), location=p0)
        cf = bpy.context.active_object; cf.name = f"B9_Conf_{i}"; cf.visible_shadow = False; cf.data.materials.append(mat_g)
        for c in list(cf.users_collection): c.objects.unlink(cf)
        col.objects.link(cf)
        confetti.append((cf, p0, rng.uniform(0.3, 0.8)))

    hud_ris, _, _ = p2.make_holo_panel(col, "B9_HUD_Rising", HUD_DIR / "b9_humanity_rising.png", 1.36, 0.62, emission=3.3)
    hud_ris.hide_render = True
    ed.add_area_light("B9_GymWarm", (0.0, -2.0, 6.2), (0.0, 0.0, 1.0), energy=1150, size=4.5, color=(1.0, 0.94, 0.84))
    cam = ed.create_camera("Cam_B9Gym", (-0.5, -4.5, 1.38), (-0.5, 0.2, 1.32), lens=36.0, dof_fstop=2.6)
    return {"kind": "gym", "cam": cam, "comp": comp, "brian": brian, "kyle": kyle, "josh": josh, "confetti": confetti, "hud_ris": hud_ris}


def apply_gym_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, josh, cam = h["brian"], h["kyle"], h["josh"], h["cam"]
    for ch in (brian, kyle, josh): p2.reset_pose(ch)

    brian["world"].location = Vector((-0.85, 0.0, 0.0))
    kyle["world"].location = Vector((0.95, 0.0, 0.0))
    josh["world"].location = Vector((-2.25, 0.45, 0.0))

    p2.face_toward(kyle, (-2.25, 0.45) if (295 <= f <= 450) else (-0.85, 0.0))
    p2.face_toward(brian, (-2.25, 0.45) if f >= 455 else (0.95, 0.0))
    p2.face_toward(josh, (0.95, 0.0) if f < 455 else (-0.85, 0.0))

    p2.pose_idle_alive(brian, f, mood="neutral", talking=(241 <= f <= 291 or 460 <= f <= 536))
    p2.pose_idle_alive(kyle, f, mood="sad", talking=(139 <= f <= 233 or 298 <= f <= 376))
    p2.pose_idle_alive(josh, f, mood="excited" if f >= 542 else "neutral", talking=(383 <= f <= 447 or 542 <= f <= 705))

    p2.apply_lipsync_face(brian, "bigHappy" if f < 455 else "calm", "brian", f, ls)
    p2.apply_lipsync_face(kyle, "embarrassed" if f >= 295 else "sad", "kyle", f, ls)
    p2.apply_lipsync_face(josh, "laughChevron" if f >= 542 else "playful", "josh", f, ls)

    for cf, p0, spd in h["confetti"]:
        cf.location = Vector((p0.x + 0.15 * math.sin(f * 0.04 + spd * 5), p0.y, (p0.z - f * 0.008 * spd) % 4.0 + 0.2))
        cf.rotation_euler = Euler((f * 0.06 * spd, f * 0.08 * spd, 0), "XYZ")

    if f <= 132:
        h["hud_ris"].hide_render = False
        sc = p2.pop_scale(f, 17, 0.96, dur=10.0)
        h["hud_ris"].scale = (sc, sc, sc)
        # Cleanly separated right of Brian
        h["hud_ris"].location = Vector((0.72, -0.35, 1.56))
        h["hud_ris"].rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")
        p2.set_cam(cam, (-0.05, -3.75, 1.40), (0.0, 0.0, 1.42), lens=36.0, dof_fstop=2.4, f=f)
    elif f <= 454:
        h["hud_ris"].hide_render = True
        t = p2.smoothstep((f - 133) / 321.0)
        p2.set_cam(cam, p2.lerp_vec((-0.3, -4.4, 1.38), (-0.8, -4.2, 1.38), t),
                   (-0.6, 0.15, 1.32), lens=36.0, dof_fstop=2.6, f=f)
    else:
        h["hud_ris"].hide_render = True
        t = p2.smoothstep((f - 455) / 263.0)
        p2.set_cam(cam, p2.lerp_vec((-1.55, -3.6, 1.38), (-1.45, -3.2, 1.38), t),
                   (-1.55, 0.22, 1.34), lens=40.0, dof_fstop=2.4, f=f)
    p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.46)


def setup_cafe_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.52, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.44, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B9_CafeActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-3.1, -13.1, 0.0))
    josh = cc.load_canonical_character("josh", expression="bigHappy", location=(-2.0, -13.1, 0.0))
    kyle = cc.load_canonical_character("kyle", expression="playful", location=(-0.95, -13.0, 0.0))
    maya = cc.load_canonical_character("maya", expression="bigHappy", location=(-4.35, -12.9, 0.0))
    for ch in (brian, josh, kyle, maya):
        cc.enable_hair_motion(ch, wind_amp=0.025, speed=0.16)

    pie = sp.load_prop("prop_apple_pie", col, location=(-1.95, -13.52, 0.78), scale=1.45, instance_name="B9_ApplePie")
    tray = sp.load_prop("prop_cafeteria_tray", col, location=(0, 0, -5), scale=1.12, instance_name="B9_MayaTray")

    # Cafeteria table + matching bench for the friends + pie!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.0, -13.65, 0.74))
    tbl = bpy.context.active_object; tbl.name = "B9_FriendTable"; tbl.scale = (2.8, 0.85, 0.08)
    mt = bpy.data.materials.new("Mat_B9Tbl")
    next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = ed.hex_to_linear("#d8c8b0")
    tbl.data.materials.append(mt)
    for c in list(tbl.users_collection): c.objects.unlink(tbl)
    col.objects.link(tbl)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.0, -12.95, 0.44))
    bn = bpy.context.active_object; bn.name = "B9_FriendBench"; bn.scale = (2.7, 0.36, 0.06)
    mb = bpy.data.materials.new("Mat_B9Bench")
    next(n for n in mb.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = ed.hex_to_linear("#355078")
    bn.data.materials.append(mb)
    for c in list(bn.users_collection): c.objects.unlink(bn)
    col.objects.link(bn)

    ed.add_area_light("B9_CafeSun", (-2.4, -16.8, 2.8), (-2.4, -13.0, 1.0), energy=480, size=2.8, color=(1.0, 0.96, 0.88))
    cam = ed.create_camera("Cam_B9Cafe", (-2.3, -16.8, 1.44), (-2.3, -13.1, 1.24), lens=34.0, dof_fstop=2.8)
    return {"kind": "cafe", "cam": cam, "comp": comp, "brian": brian, "josh": josh, "kyle": kyle, "maya": maya, "pie": pie, "tray": tray}


def apply_cafe_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, josh, kyle, maya, cam = h["brian"], h["josh"], h["kyle"], h["maya"], h["cam"]
    for ch in (brian, josh, kyle, maya): p2.reset_pose(ch)

    # Friends cleanly SEATED on B9_FriendBench (top Z=0.47 -> root Z=-0.06 -> thighs flush on bench, forearms resting on table!)
    brian["world"].location = Vector((-3.00, -12.95, -0.06))
    josh["world"].location = Vector((-1.95, -12.95, -0.06))
    kyle["world"].location = Vector((-0.90, -12.95, -0.06))
    h["pie"].location = Vector((-1.95, -13.52, 0.78))

    # Maya walks up warmly starting at f=940
    mu = p2.clamp01((f - 940) / 55.0)
    maya["world"].location = Vector((p2.lerp(-5.6, -4.15, mu), -13.05, 0.0))
    p2.face_toward(maya, (-3.00, -12.95), offset_deg=-12)
    if mu < 0.95:
        p2.pose_walk_cycle(maya, (f - 940) * 0.24, stride=20, arm=10)
    else:
        p2.pose_idle_alive(maya, f, mood="neutral", talking=(977 <= f <= 1069))
    cc.pose_joint(maya, "shoulder_L", (-50, -8, 0)); cc.pose_joint(maya, "fore_L", (-40, 0, 0))
    cc.pose_joint(maya, "shoulder_R", (-50, 8, 0)); cc.pose_joint(maya, "fore_R", (-40, 0, 0))

    p2.face_toward(brian, (-4.15, -13.05) if f >= 965 else (-1.95, -13.52), offset_deg=24 if f >= 965 else 0)
    p2.face_toward(josh, (-1.95, -13.52))
    p2.face_toward(kyle, (-1.95, -13.52))
    p2.pose_seated(brian, lean_x=2.0, arms_table=True)
    p2.pose_seated(josh, lean_x=2.0, arms_table=True)
    p2.pose_seated(kyle, lean_x=2.0, arms_table=True)

    p2.apply_lipsync_face(brian, "embarrassed" if (1070 <= f <= 1185) else "bigHappy", "brian", f, ls)
    p2.apply_lipsync_face(maya, "bigHappy", "maya", f, ls)
    cc.set_canonical_face(josh, "bigHappy")
    cc.set_canonical_face(kyle, "playful")

    bpy.context.view_layer.update()
    h["tray"].location = (cc.get_hand_world_pos(maya, "L") + cc.get_hand_world_pos(maya, "R")) * 0.5 + Vector((0.06, -0.04, 0.04))

    if f <= 965:
        t = p2.smoothstep((f - 719) / 246.0)
        p2.set_cam(cam, p2.lerp_vec((-1.8, -16.8, 1.44), (-2.2, -16.4, 1.42), t),
                   (-1.95, -13.1, 1.18), lens=34.0, dof_fstop=2.8, f=f)
    else:
        t = p2.smoothstep((f - 966) / 434.0)
        p2.set_cam(cam, p2.lerp_vec((-3.85, -16.45, 1.44), (-3.55, -15.85, 1.44), t),
                   (-3.55, -13.0, 1.32), lens=34.0, dof_fstop=2.4, f=f)
    p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.44)


def setup_nana_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.22, rot_z_deg=175, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.52, bloom_size=0.70, chroma_disp=0.005)
    col = bpy.data.collections.new("B9_NanaFinale")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(-1.25, -0.65, 0.04))
    nana = cc.load_canonical_character("nana", expression="bigHappy", location=(0.65, -0.35, 0.04))
    cc.enable_hair_motion(brian, wind_amp=0.022, speed=0.16)
    cc.enable_hair_motion(nana, wind_amp=0.014, speed=0.14)

    trophy = sp.load_prop("prop_trophy_cup", col, location=(0.25, 0.35, 0.79), scale=0.85, instance_name="B9_Trophy1985")
    hud_p0, _, _ = p2.make_holo_panel(col, "B9_HUD_PlayerZero", HUD_DIR / "b9_player_zero_8bit.png", 1.38, 0.65, emission=3.6)
    hud_s2, _, _ = p2.make_holo_panel(col, "B9_HUD_Season2", HUD_DIR / "b9_season2_cliff.png", 1.65, 0.74, emission=3.8)
    hud_p0.hide_render = True; hud_s2.hide_render = True

    ed.add_area_light("B9_NanaWarm", (0.0, -2.2, 2.2), (0.2, 0.2, 1.2), energy=260, size=1.8, color=(1.0, 0.86, 0.66))
    green_l = ed.add_area_light("B9_RetroGreen", (-0.6, -1.2, 1.5), (0.65, -0.35, 1.35), energy=0.0, size=1.2, color=(0.20, 1.0, 0.42))
    cam = ed.create_camera("Cam_B9Nana", (-0.2, -3.4, 1.40), (0.0, -0.2, 1.28), lens=36.0, dof_fstop=2.4)
    return {
        "kind": "nana", "cam": cam, "comp": comp, "brian": brian, "nana": nana,
        "trophy": trophy, "hud_p0": hud_p0, "hud_s2": hud_s2, "green_l": green_l,
    }


def apply_nana_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, nana, cam = h["brian"], h["nana"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(nana)
    h["hud_p0"].hide_render = True; h["hud_s2"].hide_render = True
    h["green_l"].data.energy = 0.0

    if f <= 1775:
        # Cozy night banter ("Did you eat your soup?" / "Yes, Nana." / "Liar.")
        p2.set_visibility_tree(brian["world"], True)
        exit_u = p2.clamp01((f - 1720) / 55.0)
        brian["world"].location = Vector((p2.lerp(-1.15, -3.4, exit_u), -0.65, 0.04))
        nana["world"].location = Vector((0.65, -0.35, 0.04))
        p2.face_toward(brian, (0.65, -0.35) if exit_u < 0.05 else (-5.0, -0.65))
        p2.face_toward(nana, (brian["world"].location.x, -0.65))
        if exit_u > 0.05:
            p2.pose_walk_cycle(brian, (f - 1720) * 0.24, stride=20, arm=16)
        else:
            p2.pose_idle_alive(brian, f, mood="neutral", talking=(1418 <= f <= 1503 or 1660 <= f <= 1714))
        p2.pose_idle_alive(nana, f, mood="neutral", talking=(1511 <= f <= 1654 or 1720 <= f <= 1767))
        p2.apply_lipsync_face(brian, "bigHappy", "brian", f, ls)
        p2.apply_lipsync_face(nana, "wink" if f >= 1720 else "bigHappy", "nana", f, ls)
        t = p2.smoothstep((f - 1401) / 374.0)
        p2.set_cam(cam, p2.lerp_vec((-0.25, -3.45, 1.40), (0.05, -3.15, 1.40), t),
                   (-0.15, -0.45, 1.30), lens=36.0, dof_fstop=2.4, f=f)
        p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.46)
    else:
        # === PLAYER ZERO REVEAL! NANA STANDS UPRIGHT & CALMLY TAPS 1985 TROPHY -> RETRO GREEN 8-BIT WINDOW + SEASON 2! ===
        p2.set_visibility_tree(brian["world"], False)
        nana["world"].location = Vector((0.88, -0.25, 0.04))
        p2.face_toward(nana, (-0.55, -0.65), offset_deg=14)
        p2.pose_idle_alive(nana, f, mood="neutral", talking=(1901 <= f <= 1964))
        cc.pose_joint(nana, "lean", (0.0, 0.0, 0.0))  # 100% upright, composed, poised!
        cc.pose_joint(nana, "shoulder_L", (-38, -8, 6)); cc.pose_joint(nana, "fore_L", (-22, 0, 0))
        p2.look_at_head(nana, (-0.55, -0.65, 1.46), max_yaw=28.0)
        p2.apply_lipsync_face(nana, "smug" if f >= 1860 else "confident", "nana", f, ls)

        h["green_l"].data.energy = 360.0
        if f <= 1968:
            # Cleanly framed LEFT of Nana with generous left margin — ZERO cropping, ZERO overlap!
            h["hud_p0"].hide_render = False
            sc = p2.pop_scale(f, 1795, 0.86, dur=10.0)
            h["hud_p0"].scale = (sc, sc, sc)
            h["hud_p0"].location = Vector((-0.36, -0.58, 1.46 + 0.014 * math.sin(f * 0.14)))
            h["hud_p0"].rotation_euler = Euler((0, 0, math.radians(10)), "XYZ")
            t = p2.smoothstep((f - 1776) / 192.0)
            p2.set_cam(cam, p2.lerp_vec((0.18, -3.65, 1.40), (0.20, -3.35, 1.40), t),
                       (0.20, -0.35, 1.38), lens=34.0, dof_fstop=2.2, f=f)
        else:
            # Final Season 2 Cliff Card cleanly LEFT of Nana's unobstructed knowing smirk!
            h["hud_s2"].hide_render = False
            sc = p2.pop_scale(f, 1969, 0.84, dur=10.0)
            h["hud_s2"].scale = (sc, sc, sc)
            h["hud_s2"].location = Vector((-0.40, -0.58, 1.48))
            h["hud_s2"].rotation_euler = Euler((0, 0, math.radians(10)), "XYZ")
            p2.set_cam(cam, (0.20, -3.65, 1.42), (0.20, -0.40, 1.42), lens=34.0, dof_fstop=2.4, f=f)
        p2.set_comp_fx(h["comp"], disp=0.010, bloom_str=0.58)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=20)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b9_board" if args.mode == "board" else "b9_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b9_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = scene_kind_for(fr)
        if cur_h is None or cur_h["kind"] != need:
            if need == "gym":
                cur_h = setup_gym_scene(); exp = 0.08
            elif need == "cafe":
                cur_h = setup_cafe_scene(); exp = 0.14
            else:
                cur_h = setup_nana_scene(); exp = 0.12
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(args.engine, w, h_px, 18 if args.mode == "board" else args.samples,
                                     exp, motion_blur=(args.mode == "render"))
        if need == "gym":
            apply_gym_frame(cur_h, fr)
        elif need == "cafe":
            apply_cafe_frame(cur_h, fr)
        else:
            apply_nana_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
    print("[B9_DONE]")


if __name__ == "__main__":
    main()
