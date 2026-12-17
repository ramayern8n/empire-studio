"""Empire Cinema 2.5 — PLAYER 2 Episode 1, BLOCK 7: 'ZERO PERCENT' (39.23s · 1177 frames @ 30fps · 1920x1080).
Short 7 arc (DARKEST HOUR):
- 7A 3:00 AM Dark School Gym (f 1..840, L112-L117):
  * Josh pleads with frantic sleepless Brian -> Brian snaps "I don't need ANYONE! Skill: Overclock!"
  * Blue shockwave blasts Josh into blue gym mats -> `HUMANITY : 0% — COLD MODE UNLOCKED`!
  * Brian's face turns completely `blank` -> 4 FULL SECONDS OF CHILLING SILENCE!
- 7B Morning 360 School Gate (f 841..1177, L118-L120):
  * Brian walks coldly past Nana holding lunch ("Busy, Nana.") -> golden `BOND: JOSH (ONLINE)` blinks once ->
    Expressionless Brian swipes it closed!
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
import p2_cinema25 as p2

TOTAL_FRAMES = 1177
SPLIT_GATE = 841
BOARD_FRAMES = [60, 200, 355, 520, 790, 900, 1050, 1140]

_LS = None
def get_ls():
    global _LS
    if _LS is None:
        _LS = json.loads((AUDIO_DIR / "lipsync_b7.json").read_text(encoding="utf8"))
    return _LS


def setup_gym_3am_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_gym.blend", "SchoolGym")
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.08, rot_z_deg=20, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.06, bloom_strength=0.52, bloom_size=0.70, chroma_disp=0.006)
    col = bpy.data.collections.new("B7_GymActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="worried", location=(-0.8, 0.0, 0.0))
    josh = cc.load_canonical_character("josh", expression="worried", location=(1.1, 0.0, 0.0))
    b_hair = cc.enable_hair_motion(brian, wind_amp=0.036, speed=0.20)
    j_hair = cc.enable_hair_motion(josh, wind_amp=0.030, speed=0.20)

    # Blue stacked gym crash mats at X=+4.8 where Josh gets launched!
    m_mat = bpy.data.materials.new("Mat_B7BlueGymMat")
    m_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ed.hex_to_linear("#1d4ca0")
    m_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.62
    for i in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(4.9, 0.15, 0.12 + i * 0.24))
        gm = bpy.context.active_object; gm.name = f"B7_GymMat_{i}"; gm.scale = (2.1, 1.5, 0.22)
        gm.data.materials.append(m_mat)
        for c in list(gm.users_collection): c.objects.unlink(gm)
        col.objects.link(gm)

    # Expanding cyan Overclock blast ring
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.032, major_segments=64, location=(-0.8, 0.0, 0.85))
    ring = bpy.context.active_object; ring.name = "B7_BlastRing"; ring.visible_shadow = False
    ring.data.materials.append(p2.make_emissive_mat("Mat_B7Blast", "#24ecff", strength=22.0, alpha=0.85))
    for c in list(ring.users_collection): c.objects.unlink(ring)
    col.objects.link(ring)
    ring.hide_render = True

    hud_zero, _, _ = p2.make_holo_panel(col, "B7_HUD_Zero", HUD_DIR / "b7_cold_mode_0.png", 1.38, 0.64, emission=3.5)
    hud_zero.hide_render = True

    ed.add_area_light("B7_NightSpot", (0.2, -1.5, 6.2), (0.2, 0.0, 0.8), energy=420, size=3.2, color=(0.70, 0.84, 1.0))
    cyan_l = ed.add_area_light("B7_ColdCyan", (-2.2, -1.8, 2.2), (-0.8, 0.0, 1.2), energy=280, size=1.6, color=(0.14, 0.82, 1.0))
    cam = ed.create_camera("Cam_B7Gym", (0.2, -4.6, 1.34), (0.2, 0.0, 1.24), lens=36.0, dof_fstop=2.4)
    return {
        "kind": "gym", "cam": cam, "comp": comp, "brian": brian, "josh": josh,
        "b_hair": b_hair, "j_hair": j_hair, "ring": ring, "hud_zero": hud_zero, "cyan_l": cyan_l,
    }


def apply_gym_3am_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, josh, cam = h["brian"], h["josh"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(josh)

    h["ring"].hide_render = True
    h["hud_zero"].hide_render = True

    if f <= 375:
        # 3 AM emotional confrontation (L112-L115a)
        brian["world"].location = Vector((-0.8, 0.0, 0.0))
        josh["world"].location = Vector((1.15, 0.0, 0.0))
        p2.face_toward(brian, (1.15, 0.0)); p2.face_toward(josh, (-0.8, 0.0))
        p2.pose_idle_alive(brian, f, mood="excited" if f >= 289 else "scared", talking=(126 <= f <= 243 or 289 <= f <= 375))
        p2.pose_idle_alive(josh, f, mood="sad", talking=(17 <= f <= 120 or 253 <= f <= 282))
        p2.look_at_head(brian, (1.15, 0.0, 1.48)); p2.look_at_head(josh, (-0.8, 0.0, 1.48))

        p2.apply_lipsync_face(brian, "scream" if f >= 289 else "terror", "brian", f, ls, sysglow=(f >= 325), emit_strength=13.0)
        p2.apply_lipsync_face(josh, "worried" if f < 250 else "sad", "josh", f, ls)

        if f <= 122:
            p2.set_cam(cam, (0.15, -4.85, 1.36), (0.18, 0.0, 1.32), lens=32.0, dof_fstop=2.4, f=f)
        elif f <= 248:
            p2.set_cam(cam, (0.65, -2.55, 1.34), (-0.8, 0.0, 1.36), lens=42.0, dof_fstop=2.0, f=f)
        else:
            t = p2.smoothstep((f - 249) / 126.0)
            p2.set_cam(cam, p2.lerp_vec((0.18, -4.95, 1.34), (0.12, -4.45, 1.32), t),
                       (0.18, 0.0, 1.30), lens=32.0, dof_fstop=2.4, f=f)
        p2.set_comp_fx(h["comp"], disp=0.008 if f >= 325 else 0.004, bloom_str=0.52)

    elif f <= 435:
        # OVERCLOCK SHOCKWAVE BLASTS JOSH 5 METERS INTO BLUE GYM MATS!
        u = p2.ease_out((f - 376) / 48.0)
        brian["world"].location = Vector((-0.8, 0.0, 0.0))
        p2.face_toward(brian, (4.9, 0.15))
        cc.pose_joint(brian, "lean", (18, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-86, -24, 0)); cc.pose_joint(brian, "shoulder_R", (-86, 24, 0))
        cc.set_canonical_face(brian, "confident_sysglow", emit_strength=15.0)

        josh["world"].location = Vector((p2.lerp(1.15, 4.75, u), 0.10, p2.lerp(0.0, 0.72, u) + 0.65 * math.sin(u * math.pi)))
        josh["world"].rotation_euler = Euler((0, math.radians(-78 * u), math.radians(-90)), "XYZ")
        cc.set_canonical_face(josh, "hollowShock")

        h["ring"].hide_render = False
        r_sc = 0.5 + u * 4.5
        h["ring"].scale = (r_sc, r_sc, 1.0)
        h["cyan_l"].data.energy = 680.0
        p2.set_cam(cam, (1.8, -5.8, 1.38), (2.2, 0.0, 1.15), lens=30.0, dof_fstop=2.8, roll_deg=-3.5,
                   shake_amp=p2.exp_shake(f, 376, 0.048, 9.0), f=f)
        p2.set_comp_fx(h["comp"], disp=0.028 * math.exp(-(f - 376) / 10.0) + 0.010, bloom_str=0.66)

    else:
        # COLD MODE UNLOCKED (HUMANITY: 0%) + BRIAN FACE GOES COMPLETELY `blank` + 4s CHILLING SILENCE -> JOSH HEARTBROKEN!
        brian["world"].location = Vector((-0.8, 0.0, 0.0))
        p2.face_toward(brian, (0.65, -0.35), offset_deg=-10)
        cc.set_canonical_face(brian, "blank")  # Completely hollow expressionless Cold Mode!
        for m in h["b_hair"]: m.height = 0.010

        # Josh sitting up slowly FLUSH ATOP the blue crash mats, heartbroken!
        josh["world"].location = Vector((4.65, 0.15, 0.30))
        p2.face_toward(josh, (-0.8, 0.0))
        p2.pose_seated(josh, lean_x=14.0, arms_table=False)
        p2.apply_lipsync_face(josh, "sad", "josh", f, ls)

        if f <= 740:
            # Cold Mode HUD cleanly separated to Brian's right + full margins on both sides!
            h["hud_zero"].hide_render = False
            sc = p2.pop_scale(f, 437, 0.90, dur=10.0)
            h["hud_zero"].scale = (sc, sc, sc)
            h["hud_zero"].location = Vector((0.62, -0.25, 1.44))
            h["hud_zero"].rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")
            t = p2.smoothstep((f - 436) / 304.0)
            p2.set_cam(cam, p2.lerp_vec((-0.05, -4.45, 1.38), (-0.12, -3.95, 1.38), t),
                       (-0.08, -0.10, 1.38), lens=34.0, dof_fstop=2.2, f=f)
        else:
            # Cut to Josh sitting cleanly atop blue crash mats ("...I don't even know who you are anymore.")
            t = p2.smoothstep((f - 741) / 99.0)
            p2.set_cam(cam, p2.lerp_vec((1.65, -2.35, 1.28), (1.95, -2.05, 1.26), t),
                       (4.65, 0.15, 1.22), lens=38.0, dof_fstop=2.2, f=f)
        p2.set_comp_fx(h["comp"], disp=0.010, bloom_str=0.52)


def setup_gate_scene():
    ed.clear_scene()
    p2.append_collection(ed.SETS_DIR / "school_courtyard.blend", "SchoolCourtyard")
    p2.hide_baked_extras_in_set()
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=0.68, rot_z_deg=150, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.46, bloom_size=0.66, chroma_disp=0.005)
    col = bpy.data.collections.new("B7_GateActors")
    bpy.context.scene.collection.children.link(col)

    brian = cc.load_canonical_character("brian", expression="blank", location=(-2.0, -5.0, 0.04))
    nana = cc.load_canonical_character("nana", expression="sad", location=(1.1, -3.5, 0.04))
    cc.enable_hair_motion(brian, wind_amp=0.018, speed=0.14)
    cc.enable_hair_motion(nana, wind_amp=0.014, speed=0.14)

    hud_bond, _, _ = p2.make_holo_panel(col, "B7_HUD_Bond", HUD_DIR / "b7_bond_online.png", 1.18, 0.50, emission=3.4)
    hud_bond.hide_render = True
    cam = ed.create_camera("Cam_B7Gate", (-0.5, -8.2, 1.38), (0.0, -3.8, 1.28), lens=36.0, dof_fstop=2.4)
    return {"kind": "gate", "cam": cam, "comp": comp, "brian": brian, "nana": nana, "hud_bond": hud_bond}


def apply_gate_frame(h: dict, f: int):
    bpy.context.scene.frame_set(f)
    ls = get_ls()
    brian, nana, cam = h["brian"], h["nana"], h["cam"]
    p2.reset_pose(brian); p2.reset_pose(nana)

    u = p2.clamp01((f - 841) / 220.0)
    by = p2.lerp(-5.6, 1.4, u)
    brian["world"].location = Vector((-0.65, by, 0.04))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(180 if f < 1060 else 0)), "XYZ")

    nana["world"].location = Vector((1.25, -3.4, 0.04))
    p2.face_toward(nana, (-0.65, by))
    p2.pose_idle_alive(nana, f, mood="sad", talking=(856 <= f <= 924))
    p2.apply_lipsync_face(nana, "sad" if f >= 931 else "worried", "nana", f, ls)

    if f <= 1055:
        p2.pose_walk_cycle(brian, (f - 841) * 0.24, stride=22, arm=16)
        p2.apply_lipsync_face(brian, "blank", "brian", f, ls)
        h["hud_bond"].hide_render = True
        p2.set_cam(cam, (0.35, -7.2, 1.36), (0.25, -3.4, 1.26), lens=36.0, dof_fstop=2.6, f=f)
    else:
        # CLIFF: Golden `BOND: JOSH (ONLINE)` blinks once beside cold expressionless Brian -> he swipes it closed!
        brian["world"].location = Vector((-0.65, 1.4, 0.04))
        p2.face_toward(brian, (0.68, 1.05), offset_deg=-12)
        swipe = p2.smoothstep((f - 1135) / 28.0)
        cc.pose_joint(brian, "shoulder_R", (-68, 12 + 34 * swipe, -10))
        cc.pose_joint(brian, "fore_R", (-24, 0, 0))
        cc.set_canonical_face(brian, "blank")

        h["hud_bond"].hide_render = (f >= 1165)
        sc = p2.pop_scale(f, 1065, 0.96, dur=10.0) * (1.0 - 0.85 * swipe)
        h["hud_bond"].scale = (max(0.01, sc), max(0.01, sc), max(0.01, sc))
        h["hud_bond"].location = Vector((0.68 + 0.45 * swipe, 1.05, 1.44))
        h["hud_bond"].rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")

        p2.set_cam(cam, (0.08, -1.65, 1.38), (0.02, 1.25, 1.36), lens=38.0, dof_fstop=2.2, f=f)
    p2.set_comp_fx(h["comp"], disp=0.006, bloom_str=0.50)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="render")
    ap.add_argument("--engine", choices=("EEVEE", "CYCLES"), default="EEVEE")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=20)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = EP1_DIR / ("b7_board" if args.mode == "board" else "b7_frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = BOARD_FRAMES if args.mode == "board" else list(range(args.start, min(args.end, TOTAL_FRAMES) + 1))

    cur_h = None
    for fr in frames:
        fp = out_dir / (f"b7_f{fr:04d}.png" if args.mode == "board" else f"frame_{fr:04d}.png")
        if args.mode == "render" and fp.exists() and fp.stat().st_size > 10000:
            continue
        need = "gym" if fr < SPLIT_GATE else "gate"
        if cur_h is None or cur_h["kind"] != need:
            cur_h = setup_gym_3am_scene() if need == "gym" else setup_gate_scene()
            w, h_px = (960, 540) if args.mode == "board" else (1920, 1080)
            p2.setup_eevee_or_cycles(args.engine, w, h_px, 18 if args.mode == "board" else args.samples,
                                     0.08 if need == "gym" else 0.06, motion_blur=(args.mode == "render"))
        if need == "gym":
            apply_gym_3am_frame(cur_h, fr)
        else:
            apply_gate_frame(cur_h, fr)
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
    print("[B7_DONE]")


if __name__ == "__main__":
    main()
