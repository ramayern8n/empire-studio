"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 6: 'THE SAME QUEST' (90.00s · 2700 frames @ 30fps · 1920x1080).
Short 6 arc (EMOTIONAL TURNING POINT):
- 6A Cafeteria Popular Table (f 1..650, L92-L96): 40,000 views HUD, Brian coldly brushing off Josh,
  Maya walking past disappointed ("I liked the guy with a meatball on his head better.").
- 6B Bedroom Voicemail & `HUMANITY: 31% — GREAT PROGRESS!` (f 651..1010, L97-L99):
  Brian freezes realizing losing humanity is marked "Progress" -> heads to Kyle's Mansion!
- 6C Kyle's Empty Mansion Dining Hall (`sets/kyle_mansion.blend`, f 1011..2700, L100-L111):
  * 20 empty velvet chairs, 1 untouched 15-candle birthday cake, tablet `DAD: CALL MISSED (MILAN)`!
  * Kyle reveals the horrifying truth ("Every Player gets a Target... Loser gets deleted.")
  * Cliff: Blue & Red windows slam together -> `FINAL QUEST UNLOCKED: FRIDAY 3:00 PM`!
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

TOTAL_FRAMES = 2700
BOARD_FRAMES = [190, 440, 580, 870, 1120, 1400, 1850, 2560]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b6.json").read_text(encoding="utf8"))
    return _LS


def scene_kind_for(f: int) -> str:
    if f <= 650:
        return "cafe"
    if f <= 1010:
        return "room"
    return "mansion"


def setup_cafe_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_hallway_cafeteria.blend", "SchoolHallwayCafeteria")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.45, rot_z_deg=35, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.44, bloom_size=0.65, chroma_disp=0.004)
    col = bpy.data.collections.new("B6_CafeActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="smug", location=(-2.4, -12.6, 0.0))
    marcus = cc.load_canonical_character("marcus", expression="bigHappy", location=(-1.4, -12.3, 0.0))
    josh = cc.load_canonical_character("josh", expression="sad", location=(-3.65, -13.1, 0.0))
    maya = cc.load_canonical_character("maya", expression="sad", location=(-4.3, -12.4, 0.0))
    ex1 = cc.load_canonical_character("student_chloe", expression="bigHappy", location=(-0.6, -12.8, 0.0))
    for ch in (brian, marcus, josh, maya, ex1):
        cc.enable_hair_motion(ch, wind_amp=0.024, speed=0.16)

    hud_40k, _, _ = p2.make_holo_panel(col, "B6_HUD_40K", HUD_DIR / "b6_views_40k.png", 1.24, 0.60, emission=3.1)
    hud_40k.hide_render = True
    ed.add_area_light("B6_CafeKey", (-2.6, -16.6, 2.8), (-2.6, -12.8, 1.0), energy=420, size=2.6, color=(1.0, 0.96, 0.90))
    cam = ed.create_camera("Cam_B6Cafe", (-2.6, -16.2, 1.38), (-2.4, -12.8, 1.25), lens=34.0, dof_fstop=2.8)
    return {"kind": "cafe", "cam": cam, "comp": comp, "brian": brian, "marcus": marcus, "josh": josh, "maya": maya, "ex1": ex1, "hud_40k": hud_40k}


def apply_cafe_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, marcus, josh, maya, ex1, cam = h["brian"], h["marcus"], h["josh"], h["maya"], h["ex1"], h["cam"]
    for ch in (brian, marcus, josh, maya, ex1):
        p2.reset_pose(ch)

    brian["world"].location = Vector((-2.35, -12.6, 0.0))
    marcus["world"].location = Vector((-1.25, -12.3, 0.0))
    ex1["world"].location = Vector((-3.25, -11.35, 0.0))
    josh["world"].location = Vector((-3.50, -13.15, 0.0))
    maya["world"].location = Vector((-4.55, -12.65, 0.0))

    p2.face_toward(marcus, (-2.4, -12.6))
    p2.face_toward(ex1, (-2.4, -12.6))
    p2.face_toward(josh, (-2.4, -12.6))
    p2.face_toward(maya, (-2.4, -12.6), offset_deg=-18)
    p2.face_toward(brian, (-3.65, -13.15) if f >= 320 else (-1.35, -12.3), offset_deg=18 if f >= 320 else -16)

    p2.pose_idle_alive(brian, f, mood="cocky", talking=(410 <= f <= 514))
    p2.pose_idle_alive(marcus, f, mood="excited", talking=(170 <= f <= 306))
    p2.pose_idle_alive(josh, f, mood="sad", talking=(323 <= f <= 403))
    p2.pose_idle_alive(maya, f, mood="sad", talking=(526 <= f <= 639))
    p2.pose_idle_alive(ex1, f, mood="neutral")

    p2.apply_lipsync_face(brian, "smug" if f < 410 else "doneStare", "brian", f, ls, sysglow=(f >= 410), emit_strength=9.5)
    p2.apply_lipsync_face(marcus, "bigHappy", "marcus", f, ls)
    p2.apply_lipsync_face(josh, "sad", "josh", f, ls)
    p2.apply_lipsync_face(maya, "sad" if f >= 520 else "worried", "maya", f, ls)
    cc.set_canonical_face(ex1, "bigHappy")

    if f <= 315:
        h["hud_40k"].hide_render = False
        sc = p2.pop_scale(f, 170, 0.88, dur=10.0) if f >= 170 else 0.88
        h["hud_40k"].scale = (sc, sc, sc)
        h["hud_40k"].location = Vector((-1.15, -12.85, 1.88))
        h["hud_40k"].rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
        t = p2.smoothstep((f - 1) / 314.0)
        p2.set_cam(cam, p2.lerp_vec((-1.95, -16.65, 1.40), (-1.75, -16.15, 1.40), t),
                   (-1.75, -12.70, 1.42), lens=32.0, dof_fstop=2.6, f=f)
    elif f <= 520:
        h["hud_40k"].hide_render = True
        t = p2.smoothstep((f - 316) / 204.0)
        p2.set_cam(cam, p2.lerp_vec((-3.25, -16.25, 1.38), (-3.15, -15.65, 1.38), t),
                   (-3.25, -12.85, 1.34), lens=36.0, dof_fstop=2.4, f=f)
    else:
        # Quiet devastating close-up on Maya disappointed (unobstructed!)
        h["hud_40k"].hide_render = True
        t = p2.smoothstep((f - 521) / 129.0)
        p2.set_cam(cam, p2.lerp_vec((-4.05, -15.15, 1.38), (-4.15, -14.75, 1.38), t),
                   (-4.55, -12.65, 1.38), lens=44.0, dof_fstop=2.0, f=f)
    p2.set_comp_fx(h["comp"], disp=0.004, bloom_str=0.44)


def setup_room_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "nana_house_brian_room.blend", "NanaHouse")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.20, rot_z_deg=15, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.50, bloom_size=0.68, chroma_disp=0.006)
    col = bpy.data.collections.new("B6_RoomActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="worried", location=(13.28, 1.15, 0.08))
    cc.enable_hair_motion(brian, wind_amp=0.025, speed=0.16)
    phone = sp.load_prop("prop_smartphone", col, location=(14.0, 2.75, 0.65), scale=1.15, instance_name="B6_NanaPhone")
    hud_31, _, _ = p2.make_holo_panel(col, "B6_HUD_Hum31", HUD_DIR / "b6_humanity_31.png", 1.32, 0.60, emission=3.5)
    hud_31.hide_render = True

    ed.add_area_light("B6_RoomRedGlow", (15.4, 0.6, 1.4), (13.3, 1.15, 1.2), energy=220, size=1.4, color=(1.0, 0.22, 0.32))
    cam = ed.create_camera("Cam_B6Room", (15.1, -1.9, 1.38), (14.5, 1.0, 1.28), lens=32.0, dof_fstop=2.6)
    return {"kind": "room", "cam": cam, "comp": comp, "brian": brian, "phone": phone, "hud_31": hud_31}


def apply_room_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, cam = h["brian"], h["cam"]
    p2.reset_pose(brian)

    # Brian seated FLUSH ON BED edge (X=13.28, Z=+0.08 -> ZERO floating!)
    brian["world"].location = Vector((13.28, 1.15, 0.08))
    p2.pose_seated(brian, lean_x=10.0, arms_table=False)
    p2.face_toward(brian, (15.48, 0.96), offset_deg=-14)
    p2.look_at_head(brian, (15.48, 0.96, 1.38))

    show_h = f >= 814
    h["hud_31"].hide_render = not show_h
    if show_h:
        sc = p2.pop_scale(f, 814, 0.98, dur=10.0)
        h["hud_31"].scale = (sc, sc, sc)
        # Cleanly separated from Brian (X=15.48 vs Brian X=13.28)!
        h["hud_31"].location = Vector((15.48, 0.96, 1.38 + 0.015 * math.sin(f * 0.12)))
        h["hud_31"].rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")

    p2.apply_lipsync_face(brian, "surprised" if f >= 940 else ("sad" if f < 814 else "worried"), "brian", f, ls)
    t = p2.smoothstep((f - 651) / 359.0)
    p2.set_cam(cam, p2.lerp_vec((15.30, -2.00, 1.38), (15.05, -1.65, 1.38), t),
               (14.55, 1.05, 1.28), lens=32.0, dof_fstop=2.6, f=f)
    p2.set_comp_fx(h["comp"], disp=0.012 if show_h else 0.004, bloom_str=0.56 if show_h else 0.44)


def setup_mansion_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "kyle_mansion.blend", "KyleMansion")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.14, rot_z_deg=0, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.52, bloom_size=0.70, chroma_disp=0.005)
    col = bpy.data.collections.new("B6_MansionActors")
    bpy.context.scene.collection.children.link(col)

    kyle = cc.load_canonical_character("kyle", expression="sad", location=(0.0, 7.15, -0.06), rot_z_deg=0)
    brian = cc.load_canonical_character("brian", expression="worried", location=(1.85, 3.2, 0.0))
    cc.enable_hair_motion(kyle, wind_amp=0.018, speed=0.14)
    cc.enable_hair_motion(brian, wind_amp=0.022, speed=0.16)

    hud_dad, _, _ = p2.make_holo_panel(col, "B6_HUD_Dad", HUD_DIR / "b6_tablet_dad.png", 1.15, 0.70, emission=2.8)
    hud_fin, _, _ = p2.make_holo_panel(col, "B6_HUD_FinalQuest", HUD_DIR / "b6_final_quest.png", 1.72, 0.80, emission=3.6)
    hud_dad.hide_render = True; hud_fin.hide_render = True

    ed.add_area_light("B6_MansionPool", (0.0, 5.4, 3.8), (0.0, 6.2, 1.0), energy=360, size=2.0, color=(1.0, 0.84, 0.62))
    ed.add_area_light("B6_MansionMoon", (-5.5, 4.0, 3.2), (0.5, 5.2, 1.2), energy=210, size=2.4, color=(0.35, 0.56, 1.0))
    clash_l = ed.add_area_light("B6_ClashLight", (0.0, 4.0, 2.2), (0.0, 5.5, 1.3), energy=0.0, size=2.0, color=(1.0, 0.22, 0.32))
    cam = ed.create_camera("Cam_B6Mansion", (0.0, -3.5, 1.85), (0.0, 5.8, 1.28), lens=30.0, dof_fstop=2.8)
    return {
        "kind": "mansion", "cam": cam, "comp": comp, "brian": brian, "kyle": kyle,
        "hud_dad": hud_dad, "hud_fin": hud_fin, "clash_l": clash_l,
    }


def apply_mansion_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, kyle, cam = h["brian"], h["kyle"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(kyle)

    # Kyle seated cleanly ABOVE the 0.89m mansion banquet table behind untouched birthday cake!
    kyle["world"].location = Vector((0.0, 7.12, 0.26))
    kyle["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
    p2.pose_seated(kyle, lean_x=10.0, arms_table=True)

    # Brian enters slowly along the empty chairs & stops near the birthday cake
    walk_u = p2.clamp01((f - 1011) / 170.0)
    bx, by = 1.75, p2.lerp(1.6, 5.55, walk_u)
    brian["world"].location = Vector((bx, by, 0.0))
    p2.face_toward(brian, (0.0, 7.12), offset_deg=26 if f >= 2451 else 0)
    if walk_u < 0.98:
        p2.pose_walk_cycle(brian, (f - 1011) * 0.16, stride=18, arm=14)
    else:
        p2.pose_idle_alive(brian, f, mood="sad", talking=(1205 <= f <= 1241 or 1489 <= f <= 1561 or 1974 <= f <= 2021 or 2407 <= f <= 2434))

    p2.look_at_head(brian, (0.0, 7.12, 1.32))
    p2.look_at_head(kyle, (0.0, 5.15, 0.98) if f < 1560 else (bx, by, 1.48))

    k_expr = "sad" if f < 1750 else "worried"
    b_expr = "hollowShock" if f >= 2407 else ("worried" if f >= 1750 else "sad")
    p2.apply_lipsync_face(kyle, k_expr, "kyle", f, ls, redeyes=(f >= 2451), emit_strength=13.5)
    p2.apply_lipsync_face(brian, b_expr, "brian", f, ls, sysglow=(f >= 2451), emit_strength=13.5)

    # Tablet DAD: CALL MISSED popup during L102-L103
    show_dad = 1205 <= f <= 1478
    h["hud_dad"].hide_render = not show_dad
    if show_dad:
        sc = p2.pop_scale(f, 1210, 0.90, dur=12.0)
        h["hud_dad"].scale = (sc, sc, sc)
        h["hud_dad"].location = Vector((0.88, 5.55, 1.76))
        h["hud_dad"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

    # CLIFF: FINAL QUEST UNLOCKED (f >= 2451)!
    show_fin = f >= 2451
    h["hud_fin"].hide_render = not show_fin
    h["clash_l"].data.energy = 420.0 if show_fin else 0.0
    if show_fin:
        sc = p2.pop_scale(f, 2451, 0.96, dur=10.0)
        h["hud_fin"].scale = (sc, sc, sc)
        h["hud_fin"].location = Vector((0.45, 5.55, 2.02))
        h["hud_fin"].rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")

    # Dramatic Cinema Camera Choreography
    if f <= 1195:
        # Sweeping wide establishing shot down the 20 empty chairs toward Kyle & lone glowing cake!
        t = p2.smoothstep((f - 1011) / 184.0)
        p2.set_cam(cam, p2.lerp_vec((-1.8, -1.2, 1.85), (-0.8, 2.2, 1.52), t),
                   (0.2, 6.2, 1.24), lens=30.0, dof_fstop=2.8, f=f)
    elif f <= 1482:
        # Intimate emotional shot over cake onto Kyle + DAD CALL MISSED HUD
        t = p2.smoothstep((f - 1196) / 286.0)
        p2.set_cam(cam, p2.lerp_vec((-1.15, 2.85, 1.62), (-0.85, 3.35, 1.58), t),
                   (0.32, 6.1, 1.54), lens=36.0, dof_fstop=2.2, f=f)
    elif f <= 1745:
        # Reverse two-shot Brian asking softly why Kyle clicked Accept
        p2.set_cam(cam, (-1.6, 5.8, 1.46), (1.2, 5.6, 1.38), lens=42.0, dof_fstop=2.2, f=f)
    elif f <= 2445:
        # Tight grim low-key dialogue pushing into Kyle's confession ("Winner stays. Loser gets deleted.")
        t = p2.smoothstep((f - 1746) / 699.0)
        p2.set_cam(cam, p2.lerp_vec((1.4, 3.55, 1.58), (0.65, 4.15, 1.56), t),
                   (0.0, 7.05, 1.52), lens=42.0, dof_fstop=2.0, f=f)
    else:
        # CLIFF: Both players lit by slamming crimson/cyan FINAL QUEST UNLOCKED window!
        t = p2.smoothstep((f - 2446) / 254.0)
        p2.set_cam(cam, p2.lerp_vec((-0.65, 1.65, 1.58), (-0.45, 2.15, 1.60), t),
                   (0.65, 6.1, 1.66), lens=32.0, dof_fstop=2.6, roll_deg=2.2,
                   shake_amp=p2.exp_shake(f, 2451, 0.036, 9.0), f=f)
    p2.set_comp_fx(h["comp"], disp=0.020 if show_fin else 0.005, bloom_str=0.62 if show_fin else 0.50)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=20)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b6_board" if args.mode == "board" else "b6_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b6_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = scene_kind_for(fr)
        if cur_h is None or cur_h["kind"] != need:
            if need == "cafe":
                cur_h = setup_cafe_scene(); exp = 0.14
            elif need == "room":
                cur_h = setup_room_scene(); exp = 0.14
            else:
                cur_h = setup_mansion_scene(); exp = 0.12
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(args.engine, w, h_px, 18 if args.mode == "board" else args.samples,
                                     exp, motion_blur=(args.mode == "render"))
        if need == "cafe":
            apply_cafe_frame(cur_h, fr)
        elif need == "room":
            apply_room_frame(cur_h, fr)
        else:
            apply_mansion_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
    print("[B6_DONE]")


if __name__ == "__main__":
    main()
