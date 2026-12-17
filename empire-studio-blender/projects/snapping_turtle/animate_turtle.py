"""Empire Cinema 2.0 — Full 331-Frame (11.03s @ 30fps) Animated Short: Snapping Turtle Prank!
Starring OUR EXACT CANONICAL BRIAN (classic blocky square hands, exact hair/cap/jacket, canonical faces)
inside the realistic Reptile Room (Poly Haven 2K concrete, glowing glass terrariums, real ferns)
with our realistic Snapping Turtle, handheld camera, crash-zooms, impact shakes, shutter motion blur,
and cartoon 3D smoke puffs!

Usage via run_in_blender.py:
  --mode board    Render 12 key frames (look board) in ~55s to inspect every single beat
  --mode render   Render all 331 frames (1..331) to frames/frame_####.png in Cycles OptiX 1080x1920
"""
import argparse
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPTS_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\scripts")
sys.path.insert(0, str(SCRIPTS_DIR))
import empire_director as ed
import canonical_cast as cc
import build_snapping_turtle as turtle_mod
import build_reptile_room as rr_mod
import build_brian_v2 as brian_helper

PROJ_DIR = ed.STUDIO_ROOT / "projects" / "snapping_turtle"
FRAMES_DIR = PROJ_DIR / "frames"
BOARD_DIR = PROJ_DIR / "board"
PROJ_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
BOARD_DIR.mkdir(parents=True, exist_ok=True)

TOTAL_FRAMES = 331  # 11.03s @ 30 fps (plus 4.77s real clip = 15.80s total Short!)

# Expression timeline (frame -> exact canonical detailed/face.ts expression name)
FACE_SCHEDULE = [
    (1,   "laughChevron"),  # Beat 1: fake scream/laugh (> <)
    (48,  "bigHappy"),      # Beat 2: "It's fake! Hahaha!"
    (96,  "confident"),     # Toss fake arm smugly
    (108, "smugTongue"),    # Beat 3: "Nye-nye-nye-nye-nye!" teasing turtle
    (157, "hollowShock"),   # Beat 4: CHOMP! Bite shock!
    (186, "surprised"),     # Beat 5: "Huh?" looking at missing hand
    (206, "doneStare"),     # Beat 6: "Meh." unbothered deadpan
    (216, "blank"),         # Quick deadpan beat
    (222, "doneStare"),     # Back to meh
    (232, "bigHappy"),      # Pops fake arm on -> "Ooh, nice!"
    (248, "laughChevron"),  # Beat 7: Cocky laugh leaning over turtle
    (263, "hollowShock"),   # Turtle rocket-neck lunges at his head!
    (272, "smugSweat"),     # Beat 8: Punchline! Turtle wearing Brian's head with smug smirk + sweat drop!
    (306, "smug"),          # Cheeky smug shift
    (314, "smugSweat"),     # Hold smug smirk + sweat drop to end!
]

BOARD_FRAMES = [15, 65, 96, 128, 159, 192, 212, 236, 254, 267, 285, 320]


def kf_loc(obj, frame, loc):
    obj.location = Vector(loc)
    obj.keyframe_insert(data_path="location", frame=frame)


def kf_rot(obj, frame, rot_deg):
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def kf_scale(obj, frame, sc):
    obj.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else Vector(sc)
    obj.keyframe_insert(data_path="scale", frame=frame)


def kf_hide(obj, frame, hidden: bool):
    obj.hide_render = hidden
    obj.hide_viewport = hidden
    obj.keyframe_insert(data_path="hide_render", frame=frame)
    obj.keyframe_insert(data_path="hide_viewport", frame=frame)


def make_cartoon_smoke_puff(name, col):
    """Stylized multi-sphere cartoon white smoke cloud (like DailyRoblox pop puffs!)."""
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)

    mat = bpy.data.materials.new(f"{name}_Mat")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.96, 0.98, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.35

    puffs = [
        ((0.0, 0.0, 0.0), 0.11),
        ((0.09, -0.03, 0.05), 0.085),
        ((-0.09, -0.02, 0.04), 0.082),
        ((0.04, 0.04, -0.06), 0.075),
        ((-0.05, -0.04, -0.05), 0.072),
        ((0.0, -0.06, 0.08), 0.068),
    ]
    for idx, (loc, rad) in enumerate(puffs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=rad, location=loc)
        sp = bpy.context.active_object
        sp.name = f"{name}_P{idx}"
        sp.data.polygons.foreach_set("use_smooth", [True] * len(sp.data.polygons))
        sp.data.materials.append(mat)
        for c in list(sp.users_collection):
            c.objects.unlink(sp)
        col.objects.link(sp)
        sp.parent = root
    return root


def make_detached_blocky_hand(col):
    """Exact matching square blocky Roblox hand block (Brian skin color #ffa966) for the floor gag!"""
    skin_mat = bpy.data.materials.new("DetachedBlockyHand_Skin")
    bsdf = next(n for n in skin_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#ffa966")
    bsdf.inputs["Roughness"].default_value = 0.44
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.14
        bsdf.inputs["Subsurface Scale"].default_value = 0.014

    # Classic rounded blocky hand matching Brian's exact hand dimensions (~0.23m x 0.24m x 0.17m)
    hand = brian_helper.make_beveled_box("Detached_BlockyHand", (0.22, 0.23, 0.165), bevel=0.028, segments=4, col=col, location=(0, 0, 0))
    hand.data.materials.append(skin_mat)
    return hand


def animate_camera(cam_obj):
    """Dynamic DailyRoblox-style camera choreography:
    - Subtle alive handheld drift across every single beat (never frozen tripod!)
    - Beat 3: smooth 25% punch-in zoom on taunt
    - Beat 4: CRASH-ZOOM + violent impact shake on bite (with shutter motion blur!)
    - Beat 5: snap zoom-out reveal
    - Beat 7: CRASH-ZOOM + impact shake on head chomp!
    - Beat 8: snap zoom-out to full punchline reveal + gentle hold!
    """
    cam_data = cam_obj.data

    def set_cam(frame, loc, target, lens, fstop=4.0):
        cam_obj.location = Vector(loc)
        direction = Vector(target) - cam_obj.location
        cam_obj.rotation_mode = "XYZ"
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_distance = direction.length
        cam_obj.keyframe_insert("location", frame=frame)
        cam_obj.keyframe_insert("rotation_euler", frame=frame)
        cam_data.keyframe_insert("lens", frame=frame)
        cam_data.dof.keyframe_insert("focus_distance", frame=frame)
        cam_data.dof.keyframe_insert("aperture_fstop", frame=frame)

    # Beat 1 & 2 (f1..f106): Medium 2-shot with subtle alive handheld breathing
    set_cam(1,   (0.04, -2.74, 1.06), (0.04, 0.35, 1.04), 44.0, 4.2)
    set_cam(48,  (0.06, -2.70, 1.08), (0.05, 0.35, 1.06), 44.5, 4.2)
    set_cam(90,  (0.02, -2.76, 1.05), (0.03, 0.35, 1.04), 44.0, 4.2)
    set_cam(106, (0.04, -2.72, 1.05), (0.04, 0.35, 1.04), 44.0, 4.2)

    # Beat 3 (f108..f154): Smooth 25% punch-in zoom on Brian taunting turtle!
    set_cam(118, (0.12, -2.18, 1.04), (0.12, 0.25, 1.02), 49.0, 3.4)
    set_cam(154, (0.14, -2.06, 1.03), (0.13, 0.25, 1.01), 51.0, 3.2)

    # Beat 4 (f157..f184): CRASH-ZOOM + VIOLENT IMPACT SHAKE on hand bite!
    set_cam(157, (-0.08, -1.70, 0.94), (-0.05, 0.15, 0.88), 58.0, 2.8)
    set_cam(159, (-0.15, -1.64, 1.01), (-0.08, 0.15, 0.92), 60.0, 2.8)
    set_cam(161, (-0.01, -1.68, 0.89), (-0.02, 0.15, 0.85), 59.0, 2.8)
    set_cam(163, (-0.12, -1.66, 0.97), (-0.06, 0.15, 0.90), 58.5, 2.8)
    set_cam(166, (-0.06, -1.72, 0.94), (-0.04, 0.15, 0.88), 57.0, 3.0)
    set_cam(183, (-0.04, -1.78, 0.96), (-0.03, 0.15, 0.90), 56.0, 3.2)

    # Beat 5 & 6 (f186..f258): Snap zoom-out to medium shot for "Huh?" -> "Meh." -> "Ooh, nice!"
    set_cam(188, (0.04, -2.74, 1.05), (0.04, 0.35, 1.04), 44.0, 4.2)
    set_cam(220, (0.06, -2.68, 1.06), (0.05, 0.35, 1.04), 44.5, 4.2)
    set_cam(248, (0.05, -2.55, 1.05), (0.04, 0.30, 1.04), 46.0, 4.0)
    set_cam(260, (0.02, -2.42, 1.06), (0.02, 0.25, 1.05), 48.0, 3.8)

    # Beat 7 (f264..f271): CRASH-ZOOM + SHAKE on Turtle rocket-neck chomping Brian's head!
    set_cam(265, (0.02, -1.75, 1.24), (0.06, 0.15, 1.24), 56.0, 3.0)
    set_cam(267, (-0.08, -1.68, 1.32), (0.02, 0.15, 1.28), 58.0, 3.0)
    set_cam(269, (0.10, -1.72, 1.18), (0.09, 0.15, 1.20), 57.0, 3.0)
    set_cam(271, (0.00, -1.76, 1.24), (0.05, 0.15, 1.24), 55.0, 3.2)

    # Beat 8 (f273..f331): SNAP ZOOM OUT TO FULL PUNCHLINE REVEAL + 2s HELD ENDING!
    set_cam(274, (-0.06, -3.12, 1.04), (-0.04, 0.25, 0.96), 40.0, 4.5)
    set_cam(305, (-0.08, -3.06, 1.05), (-0.05, 0.25, 0.96), 40.5, 4.5)
    set_cam(331, (-0.06, -3.02, 1.04), (-0.04, 0.25, 0.96), 41.0, 4.5)


def build_animated_scene():
    """Assemble and keyframe the complete 331-frame Snapping Turtle Short in Blender 5.2."""
    rr_blend = ed.SETS_DIR / "reptile_room.blend"
    bpy.ops.wm.open_mainfile(filepath=str(rr_blend))

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = 30

    # Configure Cycles OptiX GPU (24 samples + OptiX GPU denoiser + real 3D shutter motion blur!)
    ed.setup_render_gpu(
        engine="CYCLES",
        width=1080,
        height=1920,
        samples=24,
        exposure=0.22,
        look="AgX - Punchy",
        motion_blur=True,
        shutter=0.45,
    )
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4

    set_col = bpy.data.collections.get("Set_ReptileRoom") or scene.collection

    # 1. Load EXACT CANONICAL BRIAN + Realistic Snapping Turtle + Props!
    brian = cc.load_canonical_character("brian", expression="laughChevron", location=(0.44, 0.12, 0.0), rot_z_deg=-10.0)
    turtle = turtle_mod.build_snapping_turtle("SnappingTurtle")
    fake_arm = rr_mod.build_fake_prank_arm(set_col)
    detached_hand = make_detached_blocky_hand(set_col)
    puff_hand = make_cartoon_smoke_puff("SmokePuff_Hand", set_col)
    puff_head = make_cartoon_smoke_puff("SmokePuff_Head", set_col)

    # Also create a second canonical Brian head (exact duplicate!) mounted on the Turtle for Beat 8!
    # Wait: even cleaner — duplicate ONLY Brian's head for the Turtle-Brian punchline OR unparent/re-keyframe Brian's head cleanly!
    # Actually: having a second exact canonical Brian head (`brian_turtle_head`) hidden until f272 and hiding original Brian's head at f272
    # is 100% glitch-free with Motion Blur (no giant 1-frame teleport streak across the screen!!)! GENIUS!!
    brian_head_clone_char = cc.load_canonical_character("brian", expression="smugSweat", location=(-0.37, -0.32, -0.58), rot_z_deg=8.0, col_name="Cast_BrianHeadForTurtle")
    # Hide everything on the clone EXCEPT its Av_Head subtree!
    def collect_children(o, target_set):
        if not o:
            return
        target_set.add(o)
        for ch in o.children:
            collect_children(ch, target_set)

    head_clone_objs = set()
    collect_children(brian_head_clone_char["head"], head_clone_objs)
    for o in brian_head_clone_char["objects"]:
        if o not in head_clone_objs:
            o.hide_render = True
            o.hide_viewport = True

    orig_head_objs = set()
    collect_children(brian["head"], orig_head_objs)

    # Also build a second Fake Prank Arm attached to Brian's right forearm for Beat 6-8 (avoids teleport motion blur!)
    fake_arm_attached = rr_mod.build_fake_prank_arm(set_col)
    fake_arm_attached.name = "FakePrankArm_Attached"
    fake_arm_attached.parent = brian["fore_R"]
    fake_arm_attached.location = Vector((0.0, 0.0, -0.82))
    fake_arm_attached.scale = (3.33, 3.33, 3.33)
    fake_arm_attached.rotation_euler = Euler((0, 0, math.radians(180)), "XYZ")

    # =========================================================================
    # KEYFRAME BRIAN'S BODY & ARMS (Exact Canonical Brian with square blocky hands!)
    # =========================================================================
    upper = brian["upper"]
    head = brian["head"]
    sh_r = brian["shoulder_R"]
    fore_r = brian["fore_R"]
    sh_l = brian["shoulder_L"]

    # Beat 1 (f1..f47): Mock screaming/shaking arm in turtle's mouth!
    kf_rot(upper, 1,  (-4, 0, 4))
    kf_rot(head,  1,  (8, 4, 10))
    kf_rot(sh_r,  1,  (24, 34, 0))
    kf_rot(fore_r, 1, (14, 0, 0))
    kf_rot(sh_l,  1,  (-6, -12, 0))
    # Subtle energetic mock-scream shakes!
    for f, dy, dz in ((10, 38, 12), (20, 31, 7), (30, 37, 13), (40, 32, 8)):
        kf_rot(sh_r, f, (24, dy, 0))
        kf_rot(head, f, (10 if dy > 35 else 5, 4, dz))
        kf_rot(upper, f, (-6 if dy > 35 else -2, 0, 4))

    # Beat 2 (f48..f106): "It's fake! Hahaha!" — raises fake arm proudly high, waves it, then tosses it away!
    kf_rot(upper, 48, (0, 0, 0))
    kf_rot(head,  48, (4, -3, 2))
    kf_rot(sh_r,  54, (28, 132, 0))    # Arm lifted straight up!
    kf_rot(fore_r, 54, (10, 0, 0))
    kf_rot(sh_l,  54, (10, -18, 0))
    # Laughing bounce holding fake arm up
    kf_rot(head,  66, (8, 5, -4))
    kf_rot(sh_r,  66, (30, 122, 0))
    kf_rot(head,  78, (2, -5, 4))
    kf_rot(sh_r,  78, (26, 138, 0))
    # Wind-up & toss fake arm offscreen right (f84 -> f98)
    kf_rot(sh_r,  86, (36, 145, 0))
    kf_rot(sh_r,  96, (48, 30, 0))
    kf_rot(sh_r,  104, (25, 22, 0))

    # Beat 3 (f108..f155): Taunting turtle ("Nye-nye-nye-nye-nye!") waving his REAL square blocky hand!
    kf_rot(upper, 112, (8, 0, 9))
    kf_rot(head,  112, (-10, -5, 16))
    kf_rot(sh_r,  112, (32, 34, 0))
    kf_rot(fore_r, 112, (-22, 0, 0))
    kf_rot(sh_l,  112, (8, -14, 0))
    # Playful rhythmic hand-wiggling in front of turtle's snapping jaws!
    for f, sy, rx, hy in ((120, 42, 38, -8), (128, 26, 28, 4), (136, 44, 38, -8), (144, 27, 28, 4), (152, 36, 35, -4)):
        kf_rot(sh_r, f, (rx, sy, 0))
        kf_rot(head, f, (-10, hy, 16))

    # Beat 4 (f156..f184): CHOMP! Shock recoil!
    kf_rot(upper, 157, (-6, 0, 6))
    kf_rot(head,  157, (4, 2, 12))
    kf_rot(sh_r,  157, (28, 36, 0))
    kf_rot(fore_r, 157, (-18, 0, 0))
    kf_rot(sh_l,  157, (26, -32, 0))   # Left arm jerks up in surprise!
    kf_rot(sh_r,  166, (30, 40, 0))
    kf_rot(upper, 182, (-4, 0, 5))

    # Beat 5 (f186..f205): "Huh?" — pulls wrist up looking puzzled!
    kf_rot(upper, 189, (0, 0, 4))
    kf_rot(head,  189, (-6, -8, 14))
    kf_rot(sh_r,  189, (58, 42, 0))
    kf_rot(fore_r, 189, (22, 0, 0))
    kf_rot(sh_l,  189, (4, -12, 0))
    kf_rot(head,  204, (-4, -10, 12))

    # Beat 6 (f206..f246): "Meh." shrug -> dips arm to grab fake arm -> POPS fake arm onto wrist ("Ooh, nice!")
    kf_rot(upper, 212, (2, 0, 0))
    kf_rot(head,  212, (0, 6, 4))
    kf_rot(sh_r,  212, (16, 22, 0))
    kf_rot(sh_l,  212, (16, -24, 0))   # Casual "meh" shrug
    kf_rot(sh_r,  224, (32, 12, 0))    # Reaches to attach fake arm
    kf_rot(fore_r, 224, (35, 0, 0))
    kf_rot(sh_r,  234, (24, 108, 0))    # Holds up new attached fake arm clearly in silhouette!
    kf_rot(fore_r, 234, (10, 0, 0))
    kf_rot(head,  234, (6, -5, 8))

    # Beat 7 (f248..f271): Bends forward laughing cockily -> GETS HEAD CHOMPED!
    kf_rot(upper, 252, (18, 0, 8))
    kf_rot(head,  252, (-12, 4, 14))
    kf_rot(sh_r,  252, (34, 125, 0))
    kf_rot(sh_l,  252, (14, -20, 0))
    kf_rot(upper, 260, (22, 0, 10))
    kf_rot(head,  260, (-14, -4, 16))
    # Impact jerk at f265!
    kf_rot(upper, 266, (-6, 0, 6))
    kf_rot(sh_r,  266, (18, 142, 0))
    kf_rot(sh_l,  266, (32, -45, 0))

    # Beat 8 (f272..f331): Headless Brian wildly waving fake orange arm in the air feeling around!
    kf_rot(upper, 274, (0, 0, 0))
    kf_rot(sh_l,  274, (24, -42, 0))
    wave_keys = [
        (274, (14, 138, 0), (22, -46, 0)),
        (284, (26, 102, 0), (34, -22, 0)),
        (294, (10, 148, 0), (18, -52, 0)),
        (304, (28, 96, 0),  (38, -20, 0)),
        (314, (12, 144, 0), (20, -48, 0)),
        (324, (24, 108, 0), (32, -26, 0)),
        (331, (14, 136, 0), (22, -42, 0)),
    ]
    for f, rr, rl in wave_keys:
        kf_rot(sh_r, f, rr)
        kf_rot(sh_l, f, rl)

    # =========================================================================
    # FAKE PRANK ARM #1 (Held in Beat 1-2, tossed away at f92!) & #2 (Attached Beat 6-8!)
    # =========================================================================
    # Arm #1 starts parented to Brian's right forearm in Beat 1-2, then hides when tossed offscreen!
    fake_arm.parent = fore_r
    kf_loc(fake_arm, 1, (0.0, 0.0, -0.82))
    kf_scale(fake_arm, 1, (3.33, 3.33, 3.33))
    kf_rot(fake_arm, 1, (-6, -18, 0))
    for ch in [fake_arm] + list(fake_arm.children):
        kf_hide(ch, 1, False)
        kf_hide(ch, 103, False)
        kf_hide(ch, 104, True)
    kf_loc(fake_arm, 88, (0.0, 0.0, -0.82))
    kf_rot(fake_arm, 88, (-6, -18, 0))
    # Flies away fast at f90 -> f102 (creating real 3D shutter Motion Blur!)
    kf_loc(fake_arm, 96, (-3.2, 1.5, -2.5))
    kf_rot(fake_arm, 96, (110, 160, 45))
    kf_loc(fake_arm, 103, (-8.5, 3.0, -5.0))

    # Arm #2 (attached to Brian's wrist from f229 onward with juicy pop bounce!)
    for ch in [fake_arm_attached] + list(fake_arm_attached.children):
        kf_hide(ch, 1, True)
        kf_hide(ch, 228, True)
        kf_hide(ch, 229, False)
    kf_scale(fake_arm_attached, 229, (1.2, 1.2, 1.2))
    kf_scale(fake_arm_attached, 233, (3.75, 3.75, 3.75))  # Pop overshoot!
    kf_scale(fake_arm_attached, 237, (3.33, 3.33, 3.33))

    # =========================================================================
    # DETACHED SQUARE BLOCKY HAND ON FLOOR (pops off at f158 -> bounces onto floor!)
    # =========================================================================
    kf_hide(detached_hand, 1, True)
    kf_hide(detached_hand, 157, True)
    kf_hide(detached_hand, 158, False)
    kf_loc(detached_hand, 158, (-0.18, -0.15, 0.72))
    kf_rot(detached_hand, 158, (15, 25, -20))
    # Arcs & lands on concrete floor!
    kf_loc(detached_hand, 168, (-0.28, -0.32, 0.42))
    kf_rot(detached_hand, 168, (65, 95, -45))
    kf_loc(detached_hand, 176, (-0.30, -0.40, 0.084))
    kf_rot(detached_hand, 176, (90, 8, -32))
    # Small bounce settle
    kf_loc(detached_hand, 180, (-0.30, -0.40, 0.135))
    kf_loc(detached_hand, 184, (-0.30, -0.40, 0.084))

    # =========================================================================
    # CARTOON SMOKE PUFFS (Hand pop at f157..f167, Head swap at f271..f282!)
    # =========================================================================
    for puff, f0, pos in ((puff_hand, 157, (-0.14, -0.14, 0.78)), (puff_head, 271, (0.36, 0.02, 1.24))):
        all_p = [puff] + list(puff.children)
        for o in all_p:
            kf_hide(o, 1, True)
            kf_hide(o, f0 - 1, True)
            kf_hide(o, f0, False)
            kf_hide(o, f0 + 11, True)
        kf_loc(puff, f0, pos)
        kf_scale(puff, f0, 0.25)
        kf_scale(puff, f0 + 3, 1.25)
        kf_scale(puff, f0 + 10, 0.05)

    # =========================================================================
    # REALISTIC SNAPPING TURTLE ANIMATION (Jaw snaps, tracking, ROCKET NECK LUNGE, Head Swap!)
    # =========================================================================
    t_root = turtle["root"]
    t_neck = turtle["neck"]
    t_head = turtle["head"]
    t_jaw = turtle["jaw"]

    kf_loc(t_root, 1, (-0.80, 0.04, 0.0))
    kf_rot(t_root, 1, (0, 0, -16))
    kf_scale(t_root, 1, 1.18)

    # Beat 1 (f1..f47): Clamping onto fake arm
    kf_rot(t_neck, 1, (0, -32, 6))
    kf_rot(t_head, 1, (0, -6, 0))
    kf_rot(t_jaw,  1, (0, 22, 0))
    kf_rot(t_neck, 47, (0, -32, 6))
    kf_rot(t_jaw,  47, (0, 22, 0))

    # Beat 2 (f48..f107): Releases fake arm, looks up bewildered!
    kf_rot(t_neck, 54, (0, -40, 4))
    kf_rot(t_jaw,  54, (0, 38, 0))
    kf_rot(t_neck, 106, (0, -34, 8))
    kf_rot(t_jaw,  106, (0, 36, 0))

    # Beat 3 (f108..f154): Tracks Brian's wiggling hand, opens jaws WIDE!
    kf_loc(t_root, 112, (-0.74, 0.02, 0.0))
    kf_rot(t_neck, 115, (0, -38, 10))
    kf_rot(t_jaw,  115, (0, 46, 0))
    kf_rot(t_neck, 134, (0, -42, 6))
    kf_rot(t_jaw,  134, (0, 52, 0))
    kf_rot(t_neck, 153, (0, -36, 12))
    kf_rot(t_jaw,  153, (0, 56, 0))

    # Beat 4 (f155..f162): FAST SNAP LUNGE ON HAND!
    kf_loc(t_root, 154, (-0.74, 0.02, 0.0))
    kf_loc(t_root, 158, (-0.62, 0.02, 0.0))
    kf_rot(t_neck, 158, (0, -44, 10))
    kf_scale(t_neck, 154, (1.0, 1.0, 1.0))
    kf_scale(t_neck, 158, (1.22, 1.0, 1.0))
    kf_rot(t_jaw,  158, (0, 10, 0))   # SNAPPED SHUT!
    kf_loc(t_root, 178, (-0.70, 0.02, 0.0))
    kf_scale(t_neck, 178, (1.0, 1.0, 1.0))
    kf_rot(t_jaw,  178, (0, 26, 0))

    # Beat 5-6 (f186..f258): Sits calmly watching Brian reattach fake arm
    kf_rot(t_neck, 200, (0, -32, 6))
    kf_rot(t_jaw,  200, (0, 24, 0))
    kf_rot(t_neck, 256, (0, -38, 8))
    kf_rot(t_jaw,  256, (0, 48, 0))

    # Beat 7 (f260..f271): ROCKET NECK STRETCH STRAIGHT UP TO CHOMP BRIAN'S HEAD!!
    kf_loc(t_root, 260, (-0.70, 0.02, 0.0))
    kf_loc(t_root, 266, (-0.42, 0.05, 0.0))
    kf_rot(t_neck, 266, (0, -64, 6))
    kf_scale(t_neck, 260, (1.0, 1.0, 1.0))
    kf_scale(t_neck, 266, (2.35, 1.05, 1.05))  # STRETCHES UP LIKE A ROCKET!!
    kf_rot(t_jaw,  264, (0, 58, 0))
    kf_rot(t_jaw,  267, (0, 8, 0))             # BIG HEAD CHOMP!!

    # Beat 8 (f272..f331): Retracts cleanly wearing BRIAN'S EXACT HEAD + PURPLE CAP looking at camera!
    kf_loc(t_root, 272, (-0.56, 0.06, 0.0))
    kf_rot(t_root, 272, (0, 0, -58))
    kf_rot(t_neck, 272, (0, -68, 0))
    kf_scale(t_neck, 272, (1.0, 1.0, 1.0))

    # Hide turtle's reptile skull parts at f272 & hide original Brian's head at f272, reveal BrianHeadForTurtle!
    turtle_head_parts = [
        bpy.data.objects.get(n)
        for n in ("Turtle_UpperJaw", "Turtle_LowerJaw", "Turtle_Tongue", "Turtle_Eye_L", "Turtle_Eye_R", "Turtle_Brow_L", "Turtle_Brow_R")
    ]
    for ob in turtle_head_parts:
        if ob:
            kf_hide(ob, 1, False)
            kf_hide(ob, 271, False)
            kf_hide(ob, 272, True)

    for ob in orig_head_objs:
        kf_hide(ob, 1, False)
        kf_hide(ob, 271, False)
        kf_hide(ob, 272, True)

    for ob in head_clone_objs:
        kf_hide(ob, 1, True)
        kf_hide(ob, 271, True)
        kf_hide(ob, 272, False)

    # Give Turtle-Brian's head a cheeky smug nod & tilt during Beat 8!
    t_b_world = brian_head_clone_char["world"]
    kf_loc(t_b_world, 272, (-0.33, -0.32, -0.58))
    kf_rot(t_b_world, 272, (4, -6, 8))
    kf_rot(t_b_world, 290, (-3, -9, 12))
    kf_rot(t_b_world, 310, (5, -4, 6))
    kf_rot(t_b_world, 331, (3, -6, 9))

    # =========================================================================
    # CAMERA CHOREOGRAPHY
    # =========================================================================
    cam = ed.create_camera("Cam_Main", (0.04, -2.74, 1.06), (0.04, 0.35, 1.04), lens=44.0, dof_fstop=4.2, dof_dist=2.80)
    animate_camera(cam)

    # Save complete animated .blend so any frame range can be rendered or tweaked anytime!
    anim_blend = PROJ_DIR / "snapping_turtle_anim.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(anim_blend))
    print(f"[saved] Full 331-frame animation -> {anim_blend}")

    return brian, brian_head_clone_char


def face_for_frame(f: int) -> str:
    cur = FACE_SCHEDULE[0][1]
    for sf, name in FACE_SCHEDULE:
        if f >= sf:
            cur = name
        else:
            break
    return cur


def render_frame_list(frames, out_dir: Path, brian, brian_clone, prefix="frame"):
    scene = bpy.context.scene
    last_face = None
    for f in frames:
        scene.frame_set(f)
        fname = face_for_frame(f)
        if fname != last_face:
            cc.set_canonical_face(brian, fname)
            if f >= 272:
                cc.set_canonical_face(brian_clone, fname)
            last_face = fname
        out_path = out_dir / f"{prefix}_{f:04d}.png"
        if prefix == "frame" and out_path.exists() and out_path.stat().st_size > 20000:
            continue
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    args = ap.parse_args(argv)

    brian, brian_clone = build_animated_scene()

    if args.mode == "board":
        print(f"Rendering 12-frame look board -> {BOARD_DIR}")
        render_frame_list(BOARD_FRAMES, BOARD_DIR, brian, brian_clone, prefix="board")
        print("LOOK BOARD COMPLETE!")
    else:
        frames = list(range(args.start, args.end + 1))
        print(f"Rendering frames {args.start}..{args.end} ({len(frames)} frames) -> {FRAMES_DIR}")
        render_frame_list(frames, FRAMES_DIR, brian, brian_clone, prefix="frame")
        print("RENDER RANGE COMPLETE!")


if __name__ == "__main__":
    main()
