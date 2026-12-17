"""Empire Cinema 2.0 'It's Just Paint... Right?' (Funny Remix) — Full 457-frame (15.23s @ 30fps)
Blender 5.2 Cycles OptiX RTX 4060 Animation!

Visual Benchmark: 032 - Never Laugh At The Baby Cow.mp4
- Canonical Roblox cast ONLY (brian.glb, kyle.glb, josh.glb, nana.glb, baker.glb, guard.glb)
- Photorealistic London Promenade (sets/london_promenade.blend): Poly Haven 2K sky HDRI, 2K PBR paving/brick/asphalt,
  real 3D photogrammetric Poly Haven trees/shrubs/potted plants, iconic red double-decker bus, British K6 phone booth,
  real physical 3D cracked staircase pit, metallic Roblox Spawn Pad with Cycles glass/Fresnel forcefield,
  and sunlit brick pit cellar punchline with realistic spilled paint can, wet puddle, paintbrush & dropped smartphone!

Usage:
  --mode board             -> Renders 14 key narrative frames (540x960, fast ~35s) + contact sheet
  --mode render            -> Renders frames 1..457 at full 1080x1920 Cycles OptiX
  --start N --end M        -> Partial/resumable frame rendering
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "paint_hole"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc

TOTAL_FRAMES = 457  # 15.233 s @ 30 fps (+ 3.20 s real clip = 18.43 s total Short!)
PIT_BOTTOM_Z = -14.0

# 14 key frames (2 per shot across all 7 shots) for fast visual Look Board inspection!
BOARD_FRAMES = [
    40, 72,    # S1: Brian smug mock & star-leap over pit
    84, 118,   # S2: Top-down vertigo fall face-up down dark brick abyss
    147, 186,  # S3: Respawn ForceField dome & looking toward pit
    210, 240,  # S4: Kyle strolling onto pit & bouncing high on thin air
    284, 314,  # S5: Brian close-up "Huh?" -> determined smirk
    346, 382,  # S6: Cautious tap & Brian plummeting while Kyle belly-laughs
    402, 448,  # S7: Pit bottom punchline (looking up -> deadpan stare + spilled paint & phone)
]


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec(v0, v1, t: float):
    return tuple(lerp(a, b, t) for a, b in zip(v0, v1))


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_spawn_pad_and_fx(fx_col):
    """Build realistic metallic Roblox Spawn Pad + translucent Fresnel ForceField bubble + dust puffs!"""
    pad_root = bpy.data.objects.new("SpawnPad_Root", None)
    fx_col.objects.link(pad_root)
    pad_root.location = Vector((-2.15, 1.15, 0.0))

    # Brushed steel beveled pad (1.10 x 1.10 x 0.075 m)
    metal = bpy.data.materials.new("SpawnPad_Steel")
    metal.use_nodes = True
    bsdf = next(n for n in metal.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.52, 0.56, 0.62, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.28

    glow_ring = bpy.data.materials.new("SpawnPad_Emblem")
    glow_ring.use_nodes = True
    gb = next(n for n in glow_ring.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.94, 0.98, 1.0, 1.0)
    gb.inputs["Emission Color"].default_value = (0.72, 0.94, 1.0, 1.0)
    gb.inputs["Emission Strength"].default_value = 2.8

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.038))
    base = bpy.context.active_object
    base.name = "SpawnPad_Base"
    base.scale = (1.12, 1.12, 0.076)
    bpy.ops.object.transform_apply(scale=True)
    bv = base.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.018
    bv.segments = 3
    base.data.materials.append(metal)
    link_only(base, fx_col)
    base.parent = pad_root

    # Crisp raised luminous emblem rings + 4 compass rays on top (clean +0.008m clearance -> ZERO Z-fighting!)
    for r_idx, (rad, mr) in enumerate([(0.36, 0.022), (0.18, 0.016)]):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=mr, location=(0, 0, 0.082))
        tr = bpy.context.active_object
        tr.name = f"SpawnPad_Ring_{r_idx}"
        tr.scale = (1.0, 1.0, 0.25)
        tr.data.materials.append(glow_ring)
        link_only(tr, fx_col)
        tr.parent = pad_root
    for i in range(4):
        ang = i * (math.pi * 0.5)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang) * 0.34, math.sin(ang) * 0.34, 0.082))
        ray = bpy.context.active_object
        ray.name = f"SpawnPad_Ray_{i}"
        ray.scale = (0.24, 0.055, 0.010)
        ray.rotation_euler = Euler((0, 0, ang), "XYZ")
        ray.data.materials.append(glow_ring)
        link_only(ray, fx_col)
        ray.parent = pad_root

    # Translucent Fresnel ForceField Respawn Sphere (Cycles Layer Weight -> Emission + Transparent Mix!)
    ff_mat = bpy.data.materials.new("ForceField_Cycles")
    ff_mat.use_nodes = True
    nt = ff_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.35, 0.88, 1.0, 1.0)
    em.inputs["Strength"].default_value = 3.2
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32
    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    mult.use_clamp = True
    mult.inputs[1].default_value = 0.85  # animated via mult.inputs[1]!
    nt.links.new(lw.outputs["Facing"], mult.inputs[0])
    nt.links.new(mult.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.98, location=(0, 0, 0.96))
    dome = bpy.context.active_object
    dome.name = "ForceField_Dome"
    dome.data.polygons.foreach_set("use_smooth", [True] * len(dome.data.polygons))
    dome.data.materials.append(ff_mat)
    dome.visible_shadow = False
    link_only(dome, fx_col)
    dome.parent = pad_root

    # 3 rising luminous cyan/gold respawn rings
    ring_objs = []
    for i in range(3):
        rm = bpy.data.materials.new(f"FF_RingMat_{i}")
        rm.use_nodes = True
        rnt = rm.node_tree
        rnt.nodes.clear()
        ro = rnt.nodes.new("ShaderNodeOutputMaterial")
        rmix = rnt.nodes.new("ShaderNodeMixShader")
        rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
        rem = rnt.nodes.new("ShaderNodeEmission")
        rem.inputs["Color"].default_value = (1.0, 0.84, 0.35, 1.0) if i == 1 else (0.45, 0.92, 1.0, 1.0)
        rem.inputs["Strength"].default_value = 4.2
        rnt.links.new(rtr.outputs["BSDF"], rmix.inputs[1])
        rnt.links.new(rem.outputs["Emission"], rmix.inputs[2])
        rnt.links.new(rmix.outputs["Shader"], ro.inputs["Surface"])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.58, minor_radius=0.018, location=(0, 0, 0.2))
        ro_obj = bpy.context.active_object
        ro_obj.name = f"FF_Ring_{i}"
        ro_obj.data.polygons.foreach_set("use_smooth", [True] * len(ro_obj.data.polygons))
        ro_obj.data.materials.append(rm)
        ro_obj.visible_shadow = False
        link_only(ro_obj, fx_col)
        ro_obj.parent = pad_root
        ring_objs.append((ro_obj, rmix))

    # 10 soft translucent chalk-dust puffs for jump takeoff, Kyle's bounces & Brian's drop!
    dust_mat = bpy.data.materials.new("ChalkDust_Mat")
    nt_d = dust_mat.node_tree
    nt_d.nodes.clear()
    do_out = nt_d.nodes.new("ShaderNodeOutputMaterial")
    do_mix = nt_d.nodes.new("ShaderNodeMixShader")
    do_tr = nt_d.nodes.new("ShaderNodeBsdfTransparent")
    do_bsdf = nt_d.nodes.new("ShaderNodeBsdfPrincipled")
    do_bsdf.inputs["Base Color"].default_value = (0.88, 0.86, 0.82, 1.0)
    do_bsdf.inputs["Roughness"].default_value = 0.96
    do_lw = nt_d.nodes.new("ShaderNodeLayerWeight")
    do_lw.inputs["Blend"].default_value = 0.45
    do_inv = nt_d.nodes.new("ShaderNodeMath")
    do_inv.operation = "SUBTRACT"
    do_inv.inputs[0].default_value = 1.0
    do_mul = nt_d.nodes.new("ShaderNodeMath")
    do_mul.operation = "MULTIPLY"
    do_mul.inputs[1].default_value = 0.28
    nt_d.links.new(do_lw.outputs["Facing"], do_inv.inputs[1])
    nt_d.links.new(do_inv.outputs["Value"], do_mul.inputs[0])
    nt_d.links.new(do_mul.outputs["Value"], do_mix.inputs["Fac"])
    nt_d.links.new(do_tr.outputs["BSDF"], do_mix.inputs[1])
    nt_d.links.new(do_bsdf.outputs["BSDF"], do_mix.inputs[2])
    nt_d.links.new(do_mix.outputs["Shader"], do_out.inputs["Surface"])

    dusts = []
    rng = random.Random(707)
    for i in range(10):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.068, location=(0, 0, -30))
        d = bpy.context.active_object
        d.name = f"DustPuff_{i:02d}"
        d.data.polygons.foreach_set("use_smooth", [True] * len(d.data.polygons))
        d.data.materials.append(dust_mat)
        d.visible_shadow = False
        link_only(d, fx_col)
        dusts.append((d, rng.uniform(0, math.tau), rng.uniform(0.24, 0.52), rng.uniform(0.10, 0.24)))

    # Dedicated S2 Shaft Sky Light (illuminates Brian & brick walls smoothly as he falls deep into the abyss!)
    s2_ld = bpy.data.lights.new("Pit_S2_ShaftLight", type="AREA")
    s2_ld.shape = "RECTANGLE"
    s2_ld.size = 1.5
    s2_ld.size_y = 1.2
    s2_ld.energy = 320.0
    s2_ld.color = (0.88, 0.93, 1.0)
    s2_light = bpy.data.objects.new("Pit_S2_ShaftLight", s2_ld)
    fx_col.objects.link(s2_light)
    s2_light.location = Vector((0.0, 0.0, -0.35))
    s2_light.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")  # points straight down -Z!
    s2_light.hide_render = True

    return pad_root, dome, mult, ring_objs, dusts, s2_light


def set_cam(cam, loc, target, lens: float, dof_fstop: float = 4.0, shake_amp: float = 0.0, f: int = 1):
    sx = shake_amp * math.sin(f * 3.1) if shake_amp > 0 else 0.0
    sy = shake_amp * math.cos(f * 3.9) if shake_amp > 0 else 0.0
    sz = shake_amp * math.sin(f * 4.5 + 0.9) if shake_amp > 0 else 0.0
    cam.location = Vector((loc[0] + sx, loc[1] + sy, loc[2] + sz))
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = dof_fstop
    cam.data.dof.focus_distance = max(0.35, direction.length)


def reset_joints(ch):
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R"):
        cc.pose_joint(ch, j, (0, 0, 0))


def set_face(h, key: str, expr: str):
    if h["faces"].get(key) != expr:
        cc.set_canonical_face(h["chars"][key], expr)
        h["faces"][key] = expr


def apply_walk_pose(ch, phase: float, amp: float = 1.0):
    s = math.sin(phase)
    cc.pose_joint(ch, "hip_L", (-32 * s * amp, 0, 0))
    cc.pose_joint(ch, "hip_R", (32 * s * amp, 0, 0))
    cc.pose_joint(ch, "knee_L", (max(0.0, 38 * s * amp), 0, 0))
    cc.pose_joint(ch, "knee_R", (max(0.0, -38 * s * amp), 0, 0))
    cc.pose_joint(ch, "shoulder_L", (26 * s * amp, -5, 0))
    cc.pose_joint(ch, "shoulder_R", (-26 * s * amp, 5, 0))
    cc.pose_joint(ch, "fore_L", (18, 0, 0))
    cc.pose_joint(ch, "fore_R", (18, 0, 0))


def apply_dust_burst(dusts, f: int, burst_f: int, origin, size=1.0, life=12):
    age = f - burst_f
    if age < 0 or age > life:
        for d, _, _, _ in dusts:
            d.hide_render = True
            d.location = Vector((0, 0, -30))
        return
    u = age / float(life)
    eo = 1.0 - (1.0 - u) * (1.0 - u)
    sc = max(0.05, (0.55 + u * 1.15) * (1.0 - u * 0.65) * size)
    for d, ang, spd, rise in dusts:
        d.hide_render = False
        d.location = Vector((
            origin[0] + math.cos(ang) * spd * eo * size,
            origin[1] + math.sin(ang) * spd * eo * size,
            origin[2] + 0.06 + rise * eo * size,
        ))
        d.scale = (sc, sc, sc * 0.72)


def setup_scene():
    bpy.ops.wm.open_mainfile(filepath=str(ed.SETS_DIR / "london_promenade.blend"))

    # Boost daylight brightness so London trees, red double-decker bus, red phone box & brick facades pop vividly like the cow video!
    sun = bpy.data.objects.get("Sun_London")
    if sun and sun.data:
        sun.rotation_euler = Euler((math.radians(28), math.radians(10), math.radians(-22)), "XYZ")
        sun.data.energy = 6.2
    if bpy.context.scene.world and bpy.context.scene.world.use_nodes:
        bg = next((n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            bg.inputs["Strength"].default_value = 1.55

    # Nudge S7 dropped phone & spilled paint can slightly closer so both sit cleanly inside the portrait frame!
    ph = bpy.data.objects.get("DroppedPhone_Root")
    if ph:
        ph.location = Vector((-0.46, -0.34, PIT_BOTTOM_Z + 0.012))
    can = bpy.data.objects.get("PaintBucket_Root")
    if can:
        can.location = Vector((0.50, -0.26, PIT_BOTTOM_Z + 0.145))

    fx_col = bpy.data.collections.new("FX_PaintHole")
    bpy.context.scene.collection.children.link(fx_col)

    # Load 100% canonical Empire Studios cast (.glb) into the photorealistic London world!
    brian = cc.load_canonical_character("brian", expression="confident", location=(1.8, 1.18, 0.0), rot_z_deg=-90.0)
    kyle = cc.load_canonical_character("kyle", expression="cocky", location=(2.2, 0.0, -30.0), rot_z_deg=-90.0)
    josh = cc.load_canonical_character("josh", expression="worried", location=(-1.45, 2.25, 0.0), rot_z_deg=22.0)
    nana = cc.load_canonical_character("nana", expression="worried", location=(-0.55, 2.75, 0.0), rot_z_deg=10.0)
    baker = cc.load_canonical_character("baker", expression="calm", location=(0.62, 2.80, 0.0), rot_z_deg=-12.0)
    guard = cc.load_canonical_character("guard", expression="worried", location=(1.55, 2.20, 0.0), rot_z_deg=-24.0)

    pad_root, ff_dome, ff_mult, ff_rings, dusts, s2_light = make_spawn_pad_and_fx(fx_col)
    cam = ed.create_camera("Cam_Main", (0.0, -4.4, 1.72), (0.0, 0.45, 0.80), lens=36.0, dof_fstop=4.5)

    return {
        "cam": cam,
        "chars": {"brian": brian, "kyle": kyle, "josh": josh, "nana": nana, "baker": baker, "guard": guard},
        "faces": {},
        "pad_root": pad_root,
        "ff_dome": ff_dome,
        "ff_mult": ff_mult,
        "ff_rings": ff_rings,
        "dusts": dusts,
        "s2_light": s2_light,
        "abyss_col": bpy.data.collections.get("Pit_AbyssShaft"),
        "bottom_col": bpy.data.collections.get("Pit_BottomChamber"),
        "set_col": bpy.data.collections.get("Set_LondonPromenade"),
    }


def set_collection_vis(col, visible: bool):
    if col:
        col.hide_render = not visible
        col.hide_viewport = not visible


def apply_frame(h: dict, f: int):
    brian = h["chars"]["brian"]
    kyle = h["chars"]["kyle"]
    josh = h["chars"]["josh"]
    nana = h["chars"]["nana"]
    baker = h["chars"]["baker"]
    guard = h["chars"]["guard"]

    # Reset all joints & defaults
    for ch in h["chars"].values():
        reset_joints(ch)
        ch["world"].scale = (1.0, 1.0, 1.0)
        ch["world"].rotation_mode = "XYZ"
        if ch.get("root"):
            ch["root"].location = Vector((0.0, 0.0, 0.0))
    for d, _, _, _ in h["dusts"]:
        d.hide_render = True
        d.location = Vector((0, 0, -30))
    h["ff_dome"].hide_render = True
    for ro, _ in h["ff_rings"]:
        ro.hide_render = True

    # Default street collections ON, pit bottom chamber OFF (toggled ON only for S7!)
    is_s7 = (f >= 392)
    is_s2 = (79 <= f <= 142)
    set_collection_vis(h["abyss_col"], not is_s7)
    set_collection_vis(h["bottom_col"], is_s7)
    set_collection_vis(h["set_col"], not is_s7)
    h["pad_root"].hide_render = is_s7
    h["s2_light"].hide_render = not is_s2
    # Crisp bright sunny exposure on street shots (S1-S6); moody cinema exposure in cellar (S7)!
    bpy.context.scene.view_settings.exposure = -0.05 if is_s7 else 0.14

    # Bystanders default positions behind pit
    josh["world"].location = Vector((-1.45, 2.25, 0.0))
    josh["world"].rotation_euler = Euler((0, 0, math.radians(22)), "XYZ")
    nana["world"].location = Vector((-0.55, 2.75, 0.0))
    nana["world"].rotation_euler = Euler((0, 0, math.radians(10)), "XYZ")
    baker["world"].location = Vector((0.62, 2.80, 0.0))
    baker["world"].rotation_euler = Euler((0, 0, math.radians(-12)), "XYZ")
    guard["world"].location = Vector((1.55, 2.20, 0.0))
    guard["world"].rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")

    # Hide Kyle off-stage until S4
    kyle["world"].location = Vector((0.0, 0.0, -40.0))
    kyle["world"].rotation_euler = Euler((0, 0, 0), "XYZ")

    # =========================================================================
    # S1 (f 1..78): BRIAN MOCKS THE "PAINTED" HOLE & LEAPS RIGHT IN!
    # =========================================================================
    if f <= 78:
        set_face(h, "josh", "worried" if f < 69 else "surprised")
        set_face(h, "nana", "worried" if f < 69 else "surprised")
        set_face(h, "baker", "calm" if f < 70 else "surprised")
        set_face(h, "guard", "worried" if f < 70 else "surprised")
        if f >= 69:
            # Bystanders throw hands up in shock as Brian jumps!
            t_st = smoothstep((f - 69) / 6.0)
            for bch in (josh, guard):
                cc.pose_joint(bch, "shoulder_L", (110 * t_st, -25 * t_st, 0))
                cc.pose_joint(bch, "shoulder_R", (110 * t_st, 25 * t_st, 0))
                cc.pose_joint(bch, "fore_L", (55 * t_st, 0, 0))
                cc.pose_joint(bch, "fore_R", (55 * t_st, 0, 0))

        if f <= 18:
            # Strides smugly in from right to back edge of pit
            t = smoothstep((f - 1) / 17.0)
            bx = lerp(1.90, 0.0, t)
            brian["world"].location = Vector((bx, 1.15, 0.0))
            yaw = -90.0 if f <= 14 else lerp(-90.0, 0.0, smoothstep((f - 14) / 4.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(yaw)), "XYZ")
            apply_walk_pose(brian, (f - 1) * 0.55, amp=1.0 - smoothstep((f - 14) / 4.0))
            set_face(h, "brian", "confident")
        elif f <= 59:
            # Stands smugly at back edge pointing at pit & laughing ("It's FAKE! Haha!")
            t = (f - 18) / 41.0
            yaw = lerp(-20.0, 0.0, smoothstep((f - 18) / 5.0)) if f < 23 else 0.0
            bob = 0.025 * abs(math.sin((f - 18) * 0.48))
            brian["world"].location = Vector((0.0, 1.15, bob))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(yaw)), "XYZ")
            # Right arm points down at the hole while bobbing with laughter; left hand on hip!
            pt = 52.0 + 10.0 * math.sin((f - 18) * 0.42)
            cc.pose_joint(brian, "shoulder_R", (pt, 12, 0))
            cc.pose_joint(brian, "fore_R", (18, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (-10, -24, 0))
            cc.pose_joint(brian, "fore_L", (55, 0, 0))
            cc.pose_joint(brian, "upper", (-5 * math.sin((f - 18) * 0.5), 0, 0))
            cc.pose_joint(brian, "head", (-4, 4 * math.sin((f - 18) * 0.35), 0))
            if f < 30:
                set_face(h, "brian", "smug")
            elif f < 50:
                set_face(h, "brian", "laughChevron")
            else:
                set_face(h, "brian", "bigHappy")
        elif f <= 66:
            # Anticipation crouch wind-up before joyful leap!
            t = smoothstep((f - 59) / 7.0)
            brian["world"].location = Vector((0.0, 1.12, -0.14 * t))
            brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            cc.pose_joint(brian, "lean", (18 * t, 0, 0))
            cc.pose_joint(brian, "hip_L", (-36 * t, 0, 0))
            cc.pose_joint(brian, "hip_R", (-36 * t, 0, 0))
            cc.pose_joint(brian, "knee_L", (62 * t, 0, 0))
            cc.pose_joint(brian, "knee_R", (62 * t, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (-34 * t, -16 * t, 0))
            cc.pose_joint(brian, "shoulder_R", (-34 * t, 16 * t, 0))
            set_face(h, "brian", "bigHappy")
        else:
            # Explosive joyful star-leap right onto the center of the pit (Y: +1.12 -> 0.0)!
            t = (f - 66) / 12.0  # 0..1
            z_arc = lerp(0.0, 0.04, t) + 0.72 * 4.0 * t * (1.0 - t)
            y_pos = lerp(1.12, 0.0, smoothstep(t))
            brian["world"].location = Vector((0.0, y_pos, z_arc))
            brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            cc.pose_joint(brian, "shoulder_L", (148, 32, 0))
            cc.pose_joint(brian, "shoulder_R", (148, -32, 0))
            cc.pose_joint(brian, "hip_L", (-24, 0, 0))
            cc.pose_joint(brian, "hip_R", (16, 0, 0))
            cc.pose_joint(brian, "knee_L", (38, 0, 0))
            cc.pose_joint(brian, "knee_R", (22, 0, 0))
            set_face(h, "brian", "bigHappy")
            apply_dust_burst(h["dusts"], f, 67, (0.0, 1.12, 0.0), size=1.0, life=11)

        tc = smoothstep((f - 1) / 77.0)
        cam_loc = lerp_vec((0.0, -4.55, 1.78), (0.0, -3.95, 1.66), tc)
        cam_tgt = lerp_vec((0.0, 0.55, 0.76), (0.0, 0.35, 0.88), tc)
        set_cam(h["cam"], cam_loc, cam_tgt, lens=33.0, dof_fstop=4.5, f=f)

    # =========================================================================
    # S2 (f 79..142): TOP-DOWN VERTIGO FALL FACE-UP DOWN THE DARK BRICK ABYSS!
    # =========================================================================
    elif f <= 142:
        lf = f - 79  # 0..63
        u = lf / 63.0
        # Center pivot on Brian's chest (root z = -0.82m) so he spins dead-center in the brick shaft!
        # In Blender ZXY Euler: Rx(-82 deg) tilts -Y face STRAIGHT UP (+Z) toward the top-down camera,
        # then Rz(spin_z) spins cleanly around the vertical shaft axis! Starts at z=-1.75m (100% clear of upper stairs)!
        brian["root"].location = Vector((0.0, 0.0, -0.82))
        brian["world"].rotation_mode = "ZXY"
        z_fall = -1.95 - 16.5 * (u ** 1.42)
        brian["world"].location = Vector((0.0, -0.18, z_fall))
        spin_z = 380.0 * (u ** 1.12)
        wob_y = 14.0 * math.sin(lf * 0.28)
        brian["world"].rotation_euler = Euler((math.radians(-82.0), math.radians(wob_y), math.radians(spin_z)), "ZXY")
        # Frantic flailing arms spread wide outward + pedaling legs!
        flail = math.sin(lf * 0.85)
        cc.pose_joint(brian, "shoulder_L", (148 + 16 * flail, 36 + 12 * flail, 0))
        cc.pose_joint(brian, "shoulder_R", (148 - 16 * flail, -36 - 12 * flail, 0))
        cc.pose_joint(brian, "fore_L", (28, 0, 0))
        cc.pose_joint(brian, "fore_R", (28, 0, 0))
        cc.pose_joint(brian, "hip_L", (-34 * flail, 0, 0))
        cc.pose_joint(brian, "hip_R", (34 * flail, 0, 0))
        cc.pose_joint(brian, "knee_L", (45 + 20 * flail, 0, 0))
        cc.pose_joint(brian, "knee_R", (45 - 20 * flail, 0, 0))
        set_face(h, "brian", "hollowShock" if lf < 8 else "terror")
        # Keep shaft sky light fixed near the pit mouth (natural smooth falloff with zero harsh banding!)
        h["s2_light"].location = Vector((0.0, -0.10, -1.25))
        h["s2_light"].data.energy = 320.0

        cam_loc = lerp_vec((0.0, -0.38, 3.20), (0.0, -0.18, 2.25), smoothstep(u))
        cam_tgt = (0.0, 0.0, lerp(-4.5, -16.0, u))
        set_cam(h["cam"], cam_loc, cam_tgt, lens=28.0, dof_fstop=5.6, shake_amp=0.022 if lf < 20 else 0.0, f=f)

    # =========================================================================
    # S3 (f 143..193): BRIAN RESPAWNS ON ROBLOX SPAWN PAD WITH FORCEFIELD!
    # =========================================================================
    elif f <= 193:
        lf = f - 143  # 0..50
        # Subtle squash pop-in right on respawn
        if lf <= 8:
            sq = math.sin((lf / 8.0) * math.pi)
            brian["world"].scale = (1.0 + 0.10 * sq, 1.0 + 0.10 * sq, 1.0 - 0.16 * sq)
        brian["world"].location = Vector((-2.15, 1.15, 0.085))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(14.0)), "XYZ")

        # Checks hands in shock (lf 0..22) -> turns head toward pit on his LEFT (+X -> rot_z = +36 deg!)
        if lf <= 22:
            t = smoothstep(lf / 14.0)
            cc.pose_joint(brian, "shoulder_L", (lerp(36, 56, t), -14, 0))
            cc.pose_joint(brian, "shoulder_R", (lerp(36, 56, t), 14, 0))
            cc.pose_joint(brian, "fore_L", (lerp(56, 78, t), 0, 0))
            cc.pose_joint(brian, "fore_R", (lerp(56, 78, t), 0, 0))
            cc.pose_joint(brian, "head", (8 * t, 0, 0))
        else:
            t = smoothstep((lf - 22) / 16.0)
            cc.pose_joint(brian, "shoulder_L", (lerp(56, 14, t), -10, 0))
            cc.pose_joint(brian, "shoulder_R", (lerp(56, 14, t), 10, 0))
            cc.pose_joint(brian, "fore_L", (lerp(78, 18, t), 0, 0))
            cc.pose_joint(brian, "fore_R", (lerp(78, 18, t), 0, 0))
            # Head turns smoothly toward the pit (+X viewer's right -> verified +36 deg Z in board 1!)
            cc.pose_joint(brian, "head", (lerp(8, 0, t), 0, lerp(0, 36, t)))
            cc.pose_joint(brian, "upper", (0, 0, lerp(0, 14, t)))

        if lf < 14:
            set_face(h, "brian", "hollowShock")
        elif lf < 32:
            set_face(h, "brian", "surprised")
        else:
            set_face(h, "brian", "worried")

        # Animate ForceField dome & 3 rising cyan/gold rings cleanly over lf 0..26!
        if lf <= 26:
            u = lf / 26.0
            h["ff_dome"].hide_render = False
            h["ff_mult"].inputs[1].default_value = max(0.0, (1.0 - u * u) * 0.85)
            sc = 0.90 + min(1.0, lf / 6.0) * 0.12
            h["ff_dome"].scale = (sc, sc, sc)
            for idx, (ro, rmix) in enumerate(h["ff_rings"]):
                rd = lf - idx * 4
                if 0 <= rd <= 18:
                    ru = rd / 18.0
                    ro.hide_render = False
                    ro.location = Vector((0, 0, 0.14 + ru * 1.65))
                    rs = 0.88 + ru * 0.35
                    ro.scale = (rs, rs, 1.0)
                    rmix.inputs["Fac"].default_value = math.sin(ru * math.pi) * 0.85

        # Bystanders slightly farther back for natural depth
        josh["world"].location = Vector((-1.6, 3.3, 0.0))
        nana["world"].location = Vector((-0.6, 3.6, 0.0))
        set_face(h, "josh", "surprised")
        set_face(h, "nana", "worried")

        tc = smoothstep(lf / 50.0)
        cam_loc = lerp_vec((-1.35, -1.55, 1.24), (-1.45, -1.32, 1.20), tc)
        set_cam(h["cam"], cam_loc, (-2.15, 1.15, 0.88), lens=38.0, dof_fstop=3.5, f=f)

    # =========================================================================
    # S4 (f 194..277): KYLE STROLLS RIGHT ONTO THE PIT & BOUNCES ON THIN AIR!
    # =========================================================================
    elif f <= 277:
        lf = f - 194  # 0..83
        set_face(h, "josh", "amazed")
        set_face(h, "nana", "surprised")
        set_face(h, "baker", "amazed")
        set_face(h, "guard", "amazed")
        brian["world"].location = Vector((-2.15, 1.15, 0.085))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(52.0)), "XYZ")
        set_face(h, "brian", "surprised")

        if lf <= 28:
            # Casual stroll from right onto dead-center of the open hole (Z = 0.0!)
            t = smoothstep(lf / 28.0)
            kx = lerp(1.95, 0.0, t)
            kyle["world"].location = Vector((kx, 0.0, 0.0))
            yaw = -90.0 if lf <= 23 else lerp(-90.0, -28.0, smoothstep((lf - 23) / 5.0))
            kyle["world"].rotation_euler = Euler((0, 0, math.radians(yaw)), "XYZ")
            apply_walk_pose(kyle, lf * 0.52, amp=1.0 - smoothstep((lf - 23) / 5.0))
            set_face(h, "kyle", "cocky")
        else:
            # Two joyful cartoon bounces right on top of the "solid" painted hole!
            kyle["world"].rotation_euler = Euler((0, 0, math.radians(-28.0)), "XYZ")
            z_k = 0.0
            sq_k = 0.0
            if 34 <= lf <= 52:
                # Bounce 1 (squat 34..38, air arc 38..52)
                if lf < 38:
                    sq_k = 0.22 * smoothstep((lf - 34) / 4.0)
                    cc.pose_joint(kyle, "knee_L", (55 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "knee_R", (55 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "hip_L", (-32 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "hip_R", (-32 * sq_k * 4, 0, 0))
                else:
                    u = (lf - 38) / 14.0
                    z_k = 0.56 * 4.0 * u * (1.0 - u)
                    cc.pose_joint(kyle, "shoulder_L", (144, 34, 0))
                    cc.pose_joint(kyle, "shoulder_R", (144, -34, 0))
                    cc.pose_joint(kyle, "knee_L", (38, 0, 0))
                    cc.pose_joint(kyle, "knee_R", (38, 0, 0))
            elif 58 <= lf <= 76:
                # Bounce 2 (higher!)
                if lf < 62:
                    sq_k = 0.24 * smoothstep((lf - 58) / 4.0)
                    cc.pose_joint(kyle, "knee_L", (58 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "knee_R", (58 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "hip_L", (-34 * sq_k * 4, 0, 0))
                    cc.pose_joint(kyle, "hip_R", (-34 * sq_k * 4, 0, 0))
                else:
                    u = (lf - 62) / 14.0
                    z_k = 0.64 * 4.0 * u * (1.0 - u)
                    cc.pose_joint(kyle, "shoulder_L", (150, 38, 0))
                    cc.pose_joint(kyle, "shoulder_R", (150, -38, 0))
                    cc.pose_joint(kyle, "knee_L", (46, 0, 0))
                    cc.pose_joint(kyle, "knee_R", (46, 0, 0))
            else:
                # Landing recovery / smug arms out
                cc.pose_joint(kyle, "shoulder_L", (22, -16, 0))
                cc.pose_joint(kyle, "shoulder_R", (22, 16, 0))
                cc.pose_joint(kyle, "fore_L", (26, 0, 0))
                cc.pose_joint(kyle, "fore_R", (26, 0, 0))
            kyle["world"].location = Vector((0.0, 0.0, z_k))
            if sq_k > 0:
                kyle["world"].scale = (1.0 + 0.14 * sq_k, 1.0 + 0.14 * sq_k, 1.0 - 0.24 * sq_k)
            set_face(h, "kyle", "smug" if lf < 40 else ("bigHappy" if lf < 64 else "laughChevron"))
            if 52 <= lf <= 63:
                apply_dust_burst(h["dusts"], lf, 52, (0.0, 0.0, 0.0), size=0.95, life=10)
            elif 76 <= lf <= 83:
                apply_dust_burst(h["dusts"], lf, 76, (0.0, 0.0, 0.0), size=1.05, life=10)

        tc = smoothstep(lf / 83.0)
        cam_loc = lerp_vec((-2.85, -3.15, 1.56), (-2.35, -2.85, 1.48), tc)
        cam_tgt = lerp_vec((0.40, 0.05, 0.80), (0.0, 0.0, 0.94), tc)
        set_cam(h["cam"], cam_loc, cam_tgt, lens=34.0, dof_fstop=3.8, f=f)

    # =========================================================================
    # S5 (f 278..319): BRIAN CLOSE-UP "Huh?!" -> DETERMINED SMIRK!
    # =========================================================================
    elif f <= 319:
        lf = f - 278  # 0..41
        brian["world"].location = Vector((-2.15, 1.15, 0.085))
        brian["world"].rotation_euler = Euler((0, 0, math.radians(32.0)), "XYZ")
        cc.pose_joint(brian, "shoulder_L", (14, -8, 0))
        cc.pose_joint(brian, "shoulder_R", (14, 8, 0))
        cc.pose_joint(brian, "fore_L", (24, 0, 0))
        cc.pose_joint(brian, "fore_R", (24, 0, 0))
        # Subtle inquisitive head tilt on "Huh?" then steady confident lock!
        tilt = 6.0 * math.sin(min(1.0, lf / 16.0) * math.pi)
        cc.pose_joint(brian, "head", (0, tilt, 4.0))
        if lf < 16:
            set_face(h, "brian", "surprised")
        elif lf < 29:
            set_face(h, "brian", "smugSweat")
        else:
            set_face(h, "brian", "confident")

        tc = smoothstep(lf / 41.0)
        # Camera directly in front of Brian's rotated face (32 deg -> front dir = (sin32, -cos32) = (0.53, -0.848))
        dist = lerp(2.15, 1.82, tc)
        cam_loc = (-2.15 + 0.53 * dist, 1.15 - 0.848 * dist, 1.42)
        set_cam(h["cam"], cam_loc, (-2.15, 1.15, 1.38), lens=54.0, dof_fstop=2.8, f=f)

    # =========================================================================
    # S6 (f 320..391): CAUTIOUS FOOT-TAP -> GRAVITY FREEZE "Uh-oh!" -> DROP #2!
    # =========================================================================
    elif f <= 391:
        lf = f - 320  # 0..71
        set_face(h, "josh", "worried")
        set_face(h, "nana", "worried")
        set_face(h, "baker", "calm")
        set_face(h, "guard", "worried")

        # Kyle standing solidly on LEFT half of the open pit (X = -0.40, Y = 0.0, Z = 0.0)!
        kyle["world"].location = Vector((-0.40, 0.0, 0.0))
        if lf < 54:
            kyle["world"].rotation_euler = Euler((0, 0, math.radians(74.0)), "XYZ")
            cc.pose_joint(kyle, "shoulder_L", (-8, -22, 0))
            cc.pose_joint(kyle, "shoulder_R", (-8, 22, 0))
            cc.pose_joint(kyle, "fore_L", (55, 0, 0))
            cc.pose_joint(kyle, "fore_R", (55, 0, 0))
            set_face(h, "kyle", "smug" if lf < 44 else "cocky")
        else:
            # Bursts out belly-laughing as Brian drops right next to him!
            tl = smoothstep((lf - 54) / 8.0)
            kyle["world"].rotation_euler = Euler((0, 0, math.radians(lerp(74.0, 18.0, tl))), "XYZ")
            bob = 0.03 * abs(math.sin((lf - 54) * 0.72))
            kyle["world"].location = Vector((-0.40, 0.0, bob))
            cc.pose_joint(kyle, "shoulder_L", (24, -12, 0))
            cc.pose_joint(kyle, "shoulder_R", (24, 12, 0))
            cc.pose_joint(kyle, "fore_L", (68, 0, 0))
            cc.pose_joint(kyle, "fore_R", (68, 0, 0))
            cc.pose_joint(kyle, "upper", (-10 - 6 * math.sin((lf - 54) * 0.75), 0, 0))
            set_face(h, "kyle", "laughChevron")

        # Brian's cautious approach -> foot tap -> step onto pit -> Looney-Tunes freeze -> plummet!
        if lf <= 16:
            t = smoothstep(lf / 16.0)
            brian["world"].location = Vector((lerp(1.55, 1.04, t), 0.0, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(-90.0)), "XYZ")
            apply_walk_pose(brian, lf * 0.45, amp=0.8)
            set_face(h, "brian", "confident")
        elif lf <= 34:
            # Careful sneaker tap over the pit edge!
            brian["world"].location = Vector((1.04, 0.0, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(-90.0)), "XYZ")
            tap = math.sin(min(1.0, (lf - 16) / 14.0) * math.pi)
            cc.pose_joint(brian, "hip_R", (-46 * tap, 0, 0))
            cc.pose_joint(brian, "knee_R", (18 * tap, 0, 0))
            cc.pose_joint(brian, "shoulder_L", (26 * tap, -48 * tap, 0))
            cc.pose_joint(brian, "shoulder_R", (26 * tap, 48 * tap, 0))
            cc.pose_joint(brian, "lean", (10 * tap, 0, 0))
            set_face(h, "brian", "worried")
            apply_dust_burst(h["dusts"], lf, 23, (0.76, 0.0, 0.0), size=0.55, life=9)
        elif lf <= 44:
            # Steps bravely onto the pit right beside Kyle (X: 1.04 -> 0.42)!
            t = smoothstep((lf - 34) / 10.0)
            brian["world"].location = Vector((lerp(1.04, 0.42, t), 0.0, 0.0))
            yaw = -90.0 if lf < 39 else lerp(-90.0, 0.0, smoothstep((lf - 39) / 5.0))
            brian["world"].rotation_euler = Euler((0, 0, math.radians(yaw)), "XYZ")
            apply_walk_pose(brian, (lf - 34) * 0.55, amp=1.0 - t * 0.5)
            set_face(h, "brian", "confident")
        elif lf <= 53:
            # Classic Looney-Tunes gravity hover freeze looking straight into camera ("Uh-oh!")
            brian["world"].location = Vector((0.42, 0.0, 0.0))
            brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            cc.pose_joint(brian, "shoulder_L", (64, -64, 0))
            cc.pose_joint(brian, "shoulder_R", (64, 64, 0))
            cc.pose_joint(brian, "fore_L", (18, 0, 0))
            cc.pose_joint(brian, "fore_R", (18, 0, 0))
            cc.pose_joint(brian, "hip_L", (-18, 0, 0))
            cc.pose_joint(brian, "knee_L", (30, 0, 0))
            set_face(h, "brian", "hollowShock")
        else:
            # Drops straight down through the hole like a rock!
            u = (lf - 53) / 18.0
            z_drop = -5.8 * (u ** 1.65)
            brian["world"].location = Vector((0.42, 0.0, z_drop))
            brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
            fl = math.sin(lf * 1.1)
            cc.pose_joint(brian, "shoulder_L", (152, 32 + 12 * fl, 0))
            cc.pose_joint(brian, "shoulder_R", (152, -32 - 12 * fl, 0))
            cc.pose_joint(brian, "hip_L", (-24 * fl, 0, 0))
            cc.pose_joint(brian, "hip_R", (24 * fl, 0, 0))
            set_face(h, "brian", "terror")
            apply_dust_burst(h["dusts"], lf, 54, (0.42, 0.0, 0.0), size=1.15, life=10)

        tc = smoothstep(lf / 71.0)
        cam_loc = lerp_vec((0.10, -4.15, 1.56), (0.0, -3.72, 1.48), tc)
        cam_tgt = lerp_vec((0.08, 0.0, 0.80), (0.0, 0.0, 0.72), tc)
        set_cam(h["cam"], cam_loc, cam_tgt, lens=34.0, dof_fstop=4.2, f=f)

    # =========================================================================
    # S7 (f 392..457): PIT BOTTOM PUNCHLINE — SUNBEAM, PAINT BUCKET, PHONE & DEADPAN STARE!
    # =========================================================================
    else:
        lf = f - 392  # 0..65
        # Hide bystanders far away so they don't appear in cellar
        for bk in ("josh", "nana", "baker", "guard"):
            h["chars"][bk]["world"].location = Vector((0, 0, 30.0))

        # Brian sitting flat & dazed on the gritty stone cellar floor (Z = -14.0m)!
        brian["world"].location = Vector((0.0, -0.05, PIT_BOTTOM_Z - 0.56))
        brian["world"].rotation_euler = Euler((0, 0, 0), "XYZ")
        cc.pose_joint(brian, "hip_L", (-86, 0, 0))
        cc.pose_joint(brian, "hip_R", (-84, 0, 0))
        cc.pose_joint(brian, "knee_L", (12, 0, 0))
        cc.pose_joint(brian, "knee_R", (16, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (24, -10, 0))
        cc.pose_joint(brian, "shoulder_R", (24, 10, 0))
        cc.pose_joint(brian, "fore_L", (44, 0, 0))
        cc.pose_joint(brian, "fore_R", (44, 0, 0))

        # Looks straight UP at the distant sunlit opening (lf 0..22), then slowly turns deadpan straight at camera!
        if lf < 22:
            cc.pose_joint(brian, "head", (-22, -3, 0))
            cc.pose_joint(brian, "upper", (-3, 0, 0))
            set_face(h, "brian", "hollowShock")
        else:
            t_dn = smoothstep((lf - 22) / 14.0)
            cc.pose_joint(brian, "head", (lerp(-22, 2, t_dn), lerp(-3, 2, t_dn), 0))
            cc.pose_joint(brian, "upper", (lerp(-3, 3, t_dn), 0, 0))
            # Iconic deadpan stare + crisp comedic slow blink at lf 46..51!
            if 46 <= lf <= 51:
                set_face(h, "brian", "blank")
            else:
                set_face(h, "brian", "doneStare")

        tc = smoothstep(lf / 65.0)
        cam_loc = lerp_vec((0.08, -2.55, PIT_BOTTOM_Z + 0.92), (0.0, -2.18, PIT_BOTTOM_Z + 0.85), tc)
        cam_tgt = lerp_vec((0.0, -0.05, PIT_BOTTOM_Z + 0.66), (0.0, -0.05, PIT_BOTTOM_Z + 0.72), tc)
        set_cam(h["cam"], cam_loc, cam_tgt, lens=40.0, dof_fstop=3.2, f=f)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("board", "render"), default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(argv)

    h = setup_scene()
    if args.mode == "board":
        out_dir = PROJECT_DIR / "board"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=-0.05, look="AgX - Punchy", motion_blur=False)
        for i, f in enumerate(BOARD_FRAMES):
            apply_frame(h, f)
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = str(out_dir / f"b_{i:02d}_f{f:03d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[board {i + 1}/{len(BOARD_FRAMES)}] frame {f} rendered")
    else:
        out_dir = PROJECT_DIR / "frames"
        out_dir.mkdir(parents=True, exist_ok=True)
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=args.samples, exposure=-0.05, look="AgX - Punchy", motion_blur=False)
        for f in range(args.start, args.end + 1):
            fp = out_dir / f"frame_{f:04d}.png"
            if fp.exists() and fp.stat().st_size > 15000:
                continue
            apply_frame(h, f)
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            if f % 25 == 0 or f == args.end:
                print(f"[render] frame {f}/{args.end} done", flush=True)


if __name__ == "__main__":
    main()
