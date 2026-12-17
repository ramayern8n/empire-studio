"""Empire Cinema 2.5 — BRIAN HOLLYWOOD UPGRADE TEST (5.0s · 150 frames @ 30fps · 1920x1080).
Showcases ALL BlackBunnyStudios-grade techniques while keeping 100% of canonical Brian:
- Secondary Hair Motion (`cc.enable_hair_motion`) — bangs & hair tufts visibly flutter in energy wind!
- Blender 5.2 Compositor (`ed.setup_cinema_compositor`) — real Fog Glow Bloom + Chromatic Glitch spikes!
- Motion Blur (`motion_blur=True, shutter=0.45`)!
- Dramatic dark-shadow eye-flame closeup -> 3D cylindrical glowing System Code Walls + spinning rune rings + voxel storm!

Usage:
  --mode board   -> Renders 4 key frames (f18, f55, f95, f135) at 960x540 (~15s!)
  --mode render  -> Renders all 150 frames at 1920x1080 (Cycles OptiX 24 spp)
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJ_DIR = STUDIO_ROOT / "projects" / "brian_cinema25_test"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

TOTAL_FRAMES = 150
BOARD_FRAMES = [18, 55, 95, 135]


def clamp01(t: float) -> float:
    return max(0.0, min(1.0, t))


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec(v0, v1, t: float):
    return tuple(lerp(a, b, t) for a, b in zip(v0, v1))


def make_emissive(name, hex_col, strength=12.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = ed.hex_to_linear(hex_col)
    em.inputs["Strength"].default_value = strength
    if alpha < 0.99:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_code_cylinder(col, name, radius, height, img_path: Path, emit_strength=7.5):
    """Create a 360-degree transparent glowing holographic code cylinder wrapping around Brian!"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=height, end_fill_type="NOTHING", location=(0, 0, height * 0.48))
    ob = bpy.context.active_object
    ob.name = name
    ob.visible_shadow = False
    for p in ob.data.polygons:
        p.use_smooth = True

    mat = bpy.data.materials.new(f"Mat_{name}")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emit_strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 1.5, 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)

    # Fade alpha smoothly near top & bottom edges of cylinder
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    mul_a.inputs[1].default_value = 0.85

    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mul_a.inputs[0])
    nt.links.new(mul_a.outputs["Value"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])

    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob, mp, em


def make_eye_flame_wisps(col, brian: dict):
    """Attach 2 sleek vertical anime energy flame wisps rising cleanly from Brian's glowing eyes!"""
    head = brian.get("head")
    fs = brian.get("face_shell")
    if not head or not fs:
        return []
    bpy.context.view_layer.update()
    inv_h = head.matrix_world.inverted()
    pts = [inv_h @ (fs.matrix_world @ Vector(c)) for c in fs.bound_box]
    cx = sum(p.x for p in pts) / len(pts)
    max_y, min_y = max(p.y for p in pts), min(p.y for p in pts)
    min_z, max_z = min(p.z for p in pts), max(p.z for p in pts)
    wx = max(p.x for p in pts) - min(p.x for p in pts)
    hz = max_z - min_z
    front_y = max_y if abs(max_y) > abs(min_y) else min_y
    sign_y = 1.0 if front_y >= 0 else -1.0

    wisps = []
    # Left eye = cyan wisp, Right eye = gold wisp (matching Brian's dual System eyes!)
    for side, col_hex, nm in ((-1, "#24ecff", "EyeWisp_L"), (1, "#ffbe2e", "EyeWisp_R")):
        mat = make_emissive(f"Mat_{nm}", col_hex, strength=24.0, alpha=0.82)
        cd = bpy.data.curves.new(f"Curve_{nm}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.024
        cd.bevel_resolution = 3
        sp = cd.splines.new("POLY")
        n = 6
        sp.points.add(n - 1)
        for j in range(n):
            u = j / (n - 1)
            ox = side * (0.03 * u + 0.022 * math.sin(u * 4.5))
            oy = sign_y * (0.02 + 0.03 * u)
            oz = u * 0.36
            sp.points[j].co = (ox, oy, oz, 1.0)
            sp.points[j].radius = (math.sin(u * math.pi) ** 0.7) * (1.0 - 0.65 * u)
        ob = bpy.data.objects.new(nm, cd)
        ob.visible_shadow = False
        ob.data.materials.append(mat)
        col.objects.link(ob)
        ob.parent = head
        ob.location = Vector((cx + side * wx * 0.145, front_y + sign_y * 0.015, min_z + hz * 0.56))
        wisps.append((ob, side))
    return wisps


def set_cam(cam, loc, target, lens=45.0, dof_fstop=2.4, roll_deg=0.0, shake=0.0, f=1):
    lv = Vector(loc)
    tv = Vector(target)
    if shake > 0:
        lv += Vector((math.sin(f * 3.1) * shake, math.cos(f * 2.7) * shake * 0.6, math.sin(f * 4.3) * shake))
    cam.location = lv
    d = tv - lv
    q = d.to_track_quat("-Z", "Y")
    if abs(roll_deg) > 0.001:
        q = q @ Euler((0, 0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = dof_fstop
    cam.data.dof.focus_distance = max(0.3, d.length)


def setup_scene():
    ed.clear_scene()
    # Deep dramatic night/cyber void world so real Bloom, Code Walls & Rim Lights POP!
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.06, rot_z_deg=0.0, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.05, bloom_strength=0.48, bloom_size=0.68, chroma_disp=0.004)

    col = bpy.data.collections.new("BrianCinema25")
    bpy.context.scene.collection.children.link(col)

    # Wet glossy dark obsidian floor reflecting Brian, code walls, rings & embers!
    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(0, 0, 0))
    flr = bpy.context.active_object
    flr.name = "CyberFloor"
    fmat = ed.make_polyhaven_pbr_mat("ObsidianWetFloor", "concrete_floor_02", uv_scale=(6, 6), roughness_mult=0.22, normal_strength=0.30, tint=(0.12, 0.14, 0.20, 1.0))
    fbsdf = next(n for n in fmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Coat Weight" in fbsdf.inputs:
        fbsdf.inputs["Coat Weight"].default_value = 0.95
        fbsdf.inputs["Coat Roughness"].default_value = 0.05
    flr.data.materials.append(fmat)
    for c in list(flr.users_collection):
        c.objects.unlink(flr)
    col.objects.link(flr)

    # Canonical Brian (100% preserved geometry, purple ES jacket, backwards cap, square hands!) + LIVE HAIR MOTION!
    brian = cc.load_canonical_character("brian", expression="confident_sysglow", location=(0, 0, 0), rot_z_deg=0.0)
    cc.set_canonical_face(brian, "confident_sysglow", emit_strength=14.0)
    hair_mods = cc.enable_hair_motion(brian, wind_amp=0.045, speed=0.24, seed=3)
    print(f"[brian] enabled live secondary hair motion on {len(hair_mods)} hair tuft meshes!")

    # Rising anime eye flame wisps
    eye_wisps = make_eye_flame_wisps(col, brian)

    # Dual counter-rotating 3D Holographic System Code Cylinders (radius 3.9m & 6.0m so camera orbits INSIDE cleanly!)
    code_img = PROJ_DIR / "code_wall_cyan_gold.png"
    cyl_inner, mp_in, em_in = make_code_cylinder(col, "CodeCyl_Inner", radius=3.90, height=5.2, img_path=code_img, emit_strength=3.6)
    cyl_outer, mp_out, em_out = make_code_cylinder(col, "CodeCyl_Outer", radius=6.00, height=6.8, img_path=code_img, emit_strength=2.4)

    # Dual concentric spinning glowing floor/back rune rings (Cyan + Gold!)
    mat_cyan = make_emissive("Mat_RingCyan", "#22e8ff", strength=16.0, alpha=0.90)
    mat_gold = make_emissive("Mat_RingGold", "#ffba28", strength=18.0, alpha=0.92)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.018, major_segments=64, location=(0, 0, 0.02))
    ring_floor = bpy.context.active_object; ring_floor.visible_shadow = False; ring_floor.data.materials.append(mat_cyan)
    for c in list(ring_floor.users_collection): c.objects.unlink(ring_floor)
    col.objects.link(ring_floor)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.022, major_segments=64, location=(0, 0.55, 1.35), rotation=(math.radians(90), 0, 0))
    ring_back = bpy.context.active_object; ring_back.visible_shadow = False; ring_back.data.materials.append(mat_gold)
    for c in list(ring_back.users_collection): c.objects.unlink(ring_back)
    col.objects.link(ring_back)

    # 65 Rising Glowing Cyan & Gold Digital Glitch Voxels spiraling around Brian!
    voxels = []
    rng = random.Random(2026)
    for i in range(65):
        sz = rng.uniform(0.022, 0.068)
        bpy.ops.mesh.primitive_cube_add(size=sz, location=(0, 0, 0))
        vx = bpy.context.active_object
        vx.name = f"GlitchVox_{i:02d}"
        vx.visible_shadow = False
        vx.data.materials.append(mat_cyan if i % 3 != 0 else mat_gold)
        for c in list(vx.users_collection): c.objects.unlink(vx)
        col.objects.link(vx)
        voxels.append((vx, rng.uniform(0, 6.28), rng.uniform(0.65, 2.55), rng.uniform(0, 1.0), rng.uniform(2.2, 4.4), rng.uniform(0.010, 0.024)))

    # Dramatic Cinema Lighting (animatable face key so Shot 1 starts in deep dramatic shadow -> erupts into bright aura!)
    key_face = ed.add_area_light("Brian_FaceKey", (-0.8, -2.4, 2.1), (0, 0, 1.25), energy=220, size=1.2, color=(0.94, 0.98, 1.0))
    rim_cyan = ed.add_area_light("Brian_RimCyan", (-2.6, 1.6, 2.5), (0, 0, 1.15), energy=520, size=1.6, color=(0.15, 0.86, 1.0))
    rim_gold = ed.add_area_light("Brian_RimGold", (2.6, 1.4, 2.6), (0, 0, 1.15), energy=480, size=1.6, color=(1.0, 0.76, 0.24))

    cam = ed.create_camera("Cam_Hero", (0, -2.2, 1.3), (0, 0, 1.2), lens=50.0, dof_fstop=2.2, dof_dist=2.2)

    return {
        "cam": cam, "brian": brian, "comp": comp, "hair_mods": hair_mods,
        "eye_wisps": eye_wisps, "cyl_in": cyl_inner, "cyl_out": cyl_outer,
        "mp_in": mp_in, "mp_out": mp_out, "em_in": em_in, "em_out": em_out,
        "ring_floor": ring_floor, "ring_back": ring_back, "voxels": voxels,
        "key_face": key_face, "rim_cyan": rim_cyan, "rim_gold": rim_gold,
    }


def apply_frame(h, f: int):
    bpy.context.scene.frame_set(f)
    b = h["brian"]
    # Reset base joints
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(b, j, (0, 0, 0))

    # Animate glowing code cylinders & rings continuously
    h["cyl_in"].rotation_euler = Euler((0, 0, f * 0.014), "XYZ")
    h["cyl_out"].rotation_euler = Euler((0, 0, -f * 0.008), "XYZ")
    h["mp_in"].inputs["Location"].default_value = (0.0, f * 0.006, 0.0)
    h["mp_out"].inputs["Location"].default_value = (0.0, -f * 0.004, 0.0)
    h["ring_floor"].rotation_euler = Euler((0, 0, f * 0.03), "XYZ")
    h["ring_back"].rotation_euler = Euler((math.radians(90), f * 0.04, 0), "XYZ")

    # Flicker & wave the vertical anime eye flame wisps!
    for ob, side in h["eye_wisps"]:
        sc_z = 0.85 + 0.35 * math.sin(f * 0.55 + side * 1.4)
        ob.scale = (1.0, 1.0, sc_z)
        ob.rotation_euler = Euler((0, math.radians(6.0 * math.sin(f * 0.42 + side)), 0), "XYZ")

    # Spiral rising glitch voxels!
    for vx, ang0, rad, ph, mh, spd in h["voxels"]:
        p = (ph + f * spd) % 1.0
        a = ang0 + f * 0.025
        sc = math.sin(p * math.pi)
        vx.location = Vector((math.cos(a) * rad, math.sin(a) * rad, 0.08 + p * mh))
        vx.rotation_euler = Euler((f * 0.09 + ang0, f * 0.12, f * 0.07), "XYZ")
        vx.scale = (sc, sc, sc)

    # --- SHOT 1 (1..50): DARK SHADOW EYE-AWAKENING CLOSE-UP + FLUTTERING HAIR! ---
    if f <= 50:
        t = smoothstep((f - 1) / 49.0)
        # Head tilts up from shadow -> eyes ignite brighter -> bangs flutter!
        cc.pose_joint(b, "head", (lerp(18, -4, t), 0, lerp(-6, 4, t)))
        cc.pose_joint(b, "lean", (lerp(8, -2, t), 0, 0))
        cc.pose_joint(b, "shoulder_L", (16, -10, 0))
        cc.pose_joint(b, "shoulder_R", (16, 10, 0))
        # Deep shadow face key so glowing cyan/gold eyes & flame wisps dominate the frame!
        h["key_face"].data.energy = lerp(18.0, 75.0, t)
        h["em_in"].inputs["Strength"].default_value = lerp(1.5, 4.5, t)
        h["em_out"].inputs["Strength"].default_value = lerp(1.0, 3.0, t)
        h["comp"]["lens"].inputs["Dispersion"].default_value = 0.004
        for m in h["hair_mods"]:
            m.height = lerp(0.038, 0.065, t)
        set_cam(
            h["cam"],
            lerp_vec((0.12, -1.28, 1.24), (0.04, -1.08, 1.29), t),
            (0.0, 0.0, 1.29),
            lens=68.0, dof_fstop=1.8, roll_deg=lerp(-2.5, 1.5, t), f=f,
        )

    # --- SHOT 2 (51..100): IMPACT SURGE! CHROMATIC GLITCH SPIKE + RAPID PULL-OUT INTO 3D CODE STORM! ---
    elif f <= 100:
        t = smoothstep((f - 51) / 49.0)
        spike = math.exp(-(f - 51) / 8.0)  # razor-sharp impact shock on frame 51!
        h["comp"]["lens"].inputs["Dispersion"].default_value = 0.005 + 0.024 * spike
        h["key_face"].data.energy = lerp(180.0, 260.0, t)
        h["em_in"].inputs["Strength"].default_value = 3.8 + 2.5 * spike
        h["em_out"].inputs["Strength"].default_value = 2.6 + 1.8 * spike
        # Power stance: Brian steps forward & raises right hand channeling the System!
        cc.pose_joint(b, "lean", (lerp(-6, 6, t), 0, lerp(0, -14, t)))
        cc.pose_joint(b, "head", (-6, 0, lerp(4, 14, t)))
        cc.pose_joint(b, "shoulder_R", (lerp(-20, -72, t), 18, -10))
        cc.pose_joint(b, "fore_R", (-28, 0, 0))
        cc.pose_joint(b, "shoulder_L", (24, -18, 12))
        cc.pose_joint(b, "hip_L", (-14, 0, 4))
        cc.pose_joint(b, "hip_R", (12, 0, -4))
        for m in h["hair_mods"]:
            m.height = 0.085 + 0.04 * spike  # strong anime power-surge wind whipping hair!
        set_cam(
            h["cam"],
            lerp_vec((0.08, -1.45, 1.26), (-0.75, -2.75, 1.12), t),
            lerp_vec((0.0, 0.0, 1.26), (0.0, 0.0, 1.18), t),
            lens=lerp(56.0, 34.0, t), dof_fstop=2.2, roll_deg=lerp(2.0, -3.5, t), shake=0.028 * spike, f=f,
        )

    # --- SHOT 3 (101..150): EPIC HERO LOW-ANGLE 3D ORBIT INSIDE SPINNING CODE WALLS & RUNE RINGS! ---
    else:
        t = smoothstep((f - 101) / 49.0)
        h["comp"]["lens"].inputs["Dispersion"].default_value = 0.004
        h["key_face"].data.energy = 240.0
        h["em_in"].inputs["Strength"].default_value = 3.6
        h["em_out"].inputs["Strength"].default_value = 2.4
        cc.pose_joint(b, "lean", (4, 0, -12))
        cc.pose_joint(b, "head", (-5, 0, 10))
        cc.pose_joint(b, "shoulder_R", (-68 + 4 * math.sin(f * 0.15), 18, -10))
        cc.pose_joint(b, "fore_R", (-26, 0, 0))
        cc.pose_joint(b, "shoulder_L", (22, -18, 10))
        cc.pose_joint(b, "hip_L", (-14, 0, 4))
        cc.pose_joint(b, "hip_R", (12, 0, -4))
        for m in h["hair_mods"]:
            m.height = 0.068
        ang = lerp(math.radians(-18), math.radians(28), t)
        rad = lerp(2.75, 2.45, t)
        set_cam(
            h["cam"],
            (math.sin(ang) * rad, -math.cos(ang) * rad, lerp(1.08, 1.38, t)),
            (0.0, 0.0, 1.16),
            lens=34.0, dof_fstop=2.4, roll_deg=lerp(-3.0, 2.0, t), f=f,
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    h = setup_scene()
    if args.mode == "board":
        out_dir = PROJ_DIR / "board"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=960, height=540, samples=22, exposure=0.10, look="AgX - Punchy", motion_blur=False)
        for idx, fr in enumerate(BOARD_FRAMES, 1):
            apply_frame(h, fr)
            fp = out_dir / f"b_{idx:02d}_f{fr:03d}.png"
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            print(f"[board {idx}/4] f{fr}")
        print("[BOARD_DONE]")
    else:
        out_dir = PROJ_DIR / "frames"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=1920, height=1080, samples=24, exposure=0.10, look="AgX - Punchy", motion_blur=True, shutter=0.45)
        for fr in range(1, TOTAL_FRAMES + 1):
            apply_frame(h, fr)
            fp = out_dir / f"frame_{fr:04d}.png"
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            if fr % 25 == 0 or fr == TOTAL_FRAMES:
                print(f"[render] {fr}/{TOTAL_FRAMES}")
        print("[RENDER_DONE]")


if __name__ == "__main__":
    main()
