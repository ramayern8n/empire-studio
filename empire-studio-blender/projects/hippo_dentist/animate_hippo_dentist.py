"""Empire Cinema 2.5 — Hippo Dentist Funny Remix (`hippo_dentist`) — v2 Polished!
Blender 5.2 Cycles OptiX (1080x1920 @ 30 fps, AgX - Punchy).
Synced 1:1 to the original viral video audio (0.00-3.47s real clip + 3.50-12.50s 3D = 270 frames!).
Uses Sculta-sculpted articulated Giant Hippo (creature_hippo_upper/lower.glb) + Sculta sage-green toothbrush
+ canonical Brian (cast/glb/brian.glb) with live hair motion inside photorealistic sets/hippo_pond.blend!

v2 Board-Verified Upgrades:
- Deep leathery wrinkled PBR hippo hide (strong Voronoi+Noise bump + crevice shading + realistic damp satin finish, zero clay look!)
- Natural hippo gape posture: hippo raised to Z=0.72, lower jaw opens cleanly to +28 deg ABOVE waterline while upper head tilts -50 deg!
- Fixed S3 extreme macro eye camera onto CAMERA-SIDE eye (-X local -> -Y world)!
- Removed hula-hoop ripple torus; bright sunlit forest canopy + crystal clear marsh reflections!
- Full-frame Shot 1 framing & clean Brian-in-mouth toothbrush clearance in Shot 2!
- Supports `--cpu` fallback for board checks when RTX 4060 is busy with a sibling render.
"""
import argparse
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_SCRIPTS = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\scripts")
sys.path.insert(0, str(STUDIO_SCRIPTS))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

PROJ_DIR = Path(__file__).resolve().parent
SET_BLEND = ed.SETS_DIR / "hippo_pond.blend"
TOTAL_FRAMES = 270  # 3.50s .. 12.50s @ 30 fps (exact sync to source_clip.webm audio!)

# Representative Look Board frames covering every beat (12 frames -> 1 stitched 4x3 sheet!)
BOARD_FRAMES = [8, 36, 58, 92, 118, 127, 134, 152, 184, 202, 218, 252]


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in(t):
    t = max(0.0, min(1.0, t))
    return t * t * t


def upgrade_hippo_materials(hippo_objs):
    """Upgrade Sculta hippo materials into photorealistic deeply wrinkled PBR hide, wet palate & ivory."""
    seen = set()
    for ob in hippo_objs:
        if ob.type != "MESH" or not ob.data:
            continue
        for mat in ob.data.materials:
            if not mat or mat.name in seen:
                continue
            seen.add(mat.name)
            mat.use_nodes = True
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            nm = mat.name.lower()

            if "hipposkin" in nm:
                # Deep leathery wrinkled hippo skin (reference-matched warm brown-taupe, dark wrinkle crevices, natural damp satin!)
                nt.nodes.clear()
                out = nt.nodes.new("ShaderNodeOutputMaterial")
                bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
                tc = nt.nodes.new("ShaderNodeTexCoord")

                # 1. Realistic leathery wrinkle network (softened organic hippo hide — not rocky!)
                vor = nt.nodes.new("ShaderNodeTexVoronoi")
                vor.feature = "DISTANCE_TO_EDGE"
                vor.inputs["Scale"].default_value = 26.0

                vor_fine = nt.nodes.new("ShaderNodeTexVoronoi")
                vor_fine.feature = "DISTANCE_TO_EDGE"
                vor_fine.inputs["Scale"].default_value = 62.0

                # 2. Organic skin folds & blotchy pigment variation
                n_fold = nt.nodes.new("ShaderNodeTexNoise")
                n_fold.inputs["Scale"].default_value = 9.5
                n_fold.inputs["Detail"].default_value = 10.0
                n_fold.inputs["Roughness"].default_value = 0.68

                n_pores = nt.nodes.new("ShaderNodeTexNoise")
                n_pores.inputs["Scale"].default_value = 110.0
                n_pores.inputs["Detail"].default_value = 6.0

                # Combine wrinkle channels for height & crevice darkening
                cr_crack = nt.nodes.new("ShaderNodeValToRGB")
                cr_crack.color_ramp.elements[0].position = 0.02
                cr_crack.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
                cr_crack.color_ramp.elements[1].position = 0.24
                cr_crack.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

                mix_w1 = nt.nodes.new("ShaderNodeMix")
                mix_w1.data_type = "FLOAT"
                mix_w1.inputs["Factor"].default_value = 0.42

                mix_w2 = nt.nodes.new("ShaderNodeMix")
                mix_w2.data_type = "FLOAT"
                mix_w2.inputs["Factor"].default_value = 0.25

                # Warm earthy-brown/taupe pigment with subtle dark leathery crevices (matches reference hippo!)
                cr_base = nt.nodes.new("ShaderNodeValToRGB")
                cr_base.color_ramp.elements[0].position = 0.22
                cr_base.color_ramp.elements[0].color = (0.11, 0.072, 0.058, 1.0)
                e_m = cr_base.color_ramp.elements.new(0.55)
                e_m.color = (0.22, 0.150, 0.122, 1.0)
                cr_base.color_ramp.elements[2].position = 0.85
                cr_base.color_ramp.elements[2].color = (0.34, 0.235, 0.198, 1.0)

                mix_crev = nt.nodes.new("ShaderNodeMix")
                mix_crev.data_type = "RGBA"
                mix_crev.blend_type = "MULTIPLY"
                mix_crev.inputs["Factor"].default_value = 0.36

                cr_crev_col = nt.nodes.new("ShaderNodeValToRGB")
                cr_crev_col.color_ramp.elements[0].position = 0.0
                cr_crev_col.color_ramp.elements[0].color = (0.32, 0.22, 0.18, 1.0)
                cr_crev_col.color_ramp.elements[1].position = 0.24
                cr_crev_col.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

                # Natural organic leathery hide bump (zero rocky look!)
                bump = nt.nodes.new("ShaderNodeBump")
                bump.inputs["Strength"].default_value = 0.50
                bump.inputs["Distance"].default_value = 0.014

                # Damp-leathery satin roughness
                cr_r = nt.nodes.new("ShaderNodeValToRGB")
                cr_r.color_ramp.elements[0].position = 0.25
                cr_r.color_ramp.elements[0].color = (0.38, 0.38, 0.38, 1.0)
                cr_r.color_ramp.elements[1].position = 0.80
                cr_r.color_ramp.elements[1].color = (0.60, 0.60, 0.60, 1.0)

                if "Specular IOR Level" in bsdf.inputs:
                    bsdf.inputs["Specular IOR Level"].default_value = 0.48
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.24
                    bsdf.inputs["Coat Roughness"].default_value = 0.22
                if "Subsurface Weight" in bsdf.inputs:
                    bsdf.inputs["Subsurface Weight"].default_value = 0.08
                    bsdf.inputs["Subsurface Scale"].default_value = 0.014

                nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
                nt.links.new(tc.outputs["Object"], vor_fine.inputs["Vector"])
                nt.links.new(tc.outputs["Object"], n_fold.inputs["Vector"])
                nt.links.new(tc.outputs["Object"], n_pores.inputs["Vector"])

                nt.links.new(vor.outputs["Distance"], cr_crack.inputs["Fac"])
                nt.links.new(cr_crack.outputs["Color"], mix_w1.inputs["A"])
                nt.links.new(vor_fine.outputs["Distance"], mix_w1.inputs["B"])
                nt.links.new(mix_w1.outputs["Result"], mix_w2.inputs["A"])
                nt.links.new(n_pores.outputs["Fac"], mix_w2.inputs["B"])
                nt.links.new(mix_w2.outputs["Result"], bump.inputs["Height"])
                nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

                nt.links.new(n_fold.outputs["Fac"], cr_base.inputs["Fac"])
                nt.links.new(vor.outputs["Distance"], cr_crev_col.inputs["Fac"])
                nt.links.new(cr_base.outputs["Color"], mix_crev.inputs["A"])
                nt.links.new(cr_crev_col.outputs["Color"], mix_crev.inputs["B"])
                nt.links.new(mix_crev.outputs["Result"], bsdf.inputs["Base Color"])

                nt.links.new(n_fold.outputs["Fac"], cr_r.inputs["Fac"])
                nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])
                nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

            elif "hippomouth" in nm or "hippotongue" in nm:
                is_tongue = "tongue" in nm
                bsdf.inputs["Base Color"].default_value = (0.68, 0.28, 0.32, 1.0) if is_tongue else (0.56, 0.22, 0.26, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.22
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.78
                    bsdf.inputs["Coat Roughness"].default_value = 0.08
                if "Subsurface Weight" in bsdf.inputs:
                    bsdf.inputs["Subsurface Weight"].default_value = 0.24
                    bsdf.inputs["Subsurface Scale"].default_value = 0.022
                tc = nt.nodes.new("ShaderNodeTexCoord")
                n = nt.nodes.new("ShaderNodeTexNoise")
                n.inputs["Scale"].default_value = 32.0 if is_tongue else 20.0
                n.inputs["Detail"].default_value = 6.0
                b = nt.nodes.new("ShaderNodeBump")
                b.inputs["Strength"].default_value = 0.24
                b.inputs["Distance"].default_value = 0.008
                nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
                nt.links.new(n.outputs["Fac"], b.inputs["Height"])
                nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

            elif "hippoivory" in nm:
                bsdf.inputs["Base Color"].default_value = (0.94, 0.87, 0.68, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.14
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.60
                    bsdf.inputs["Coat Roughness"].default_value = 0.07
                if "Subsurface Weight" in bsdf.inputs:
                    bsdf.inputs["Subsurface Weight"].default_value = 0.12

            elif "hippoeyeamber" in nm:
                # Rich deep golden-amber iris with subtle radial warmth + glassy wet cornea!
                bsdf.inputs["Base Color"].default_value = (0.42, 0.22, 0.055, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.03
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 1.0
                    bsdf.inputs["Coat Roughness"].default_value = 0.015

            elif "hippopupil" in nm:
                bsdf.inputs["Base Color"].default_value = (0.008, 0.006, 0.006, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.02
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 1.0
                    bsdf.inputs["Coat Roughness"].default_value = 0.01


def build_vfx_pool(col):
    """Build reusable VFX meshes: organic water splash bursts & golden-white 4-point tooth sparkles!"""
    # 1. White-translucent water splash droplets (20 organic droplets — ZERO hula-hoop rings!)
    splash_mat = bpy.data.materials.new("VFX_WaterSplash")
    splash_mat.use_nodes = True
    bsdf = next(n for n in splash_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.98, 0.96, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Alpha"].default_value = 0.85
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.90

    droplets = []
    for i in range(20):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.048, location=(0, 0, -20.0))
        d = bpy.context.active_object
        d.name = f"VFX_SplashDrop_{i}"
        d.data.polygons.foreach_set("use_smooth", [True] * len(d.data.polygons))
        d.data.materials.append(splash_mat)
        for c in list(d.users_collection):
            c.objects.unlink(d)
        col.objects.link(d)
        droplets.append(d)

    # 2. 4-point gleaming star sparkles for the final clean-teeth DING! (triggers Fog Glow bloom!)
    spark_mat = bpy.data.materials.new("VFX_ToothSparkle")
    spark_mat.use_nodes = True
    sbsdf = next(n for n in spark_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sbsdf.inputs["Base Color"].default_value = (1.0, 0.99, 0.92, 1.0)
    sbsdf.inputs["Emission Color"].default_value = (1.0, 0.98, 0.86, 1.0)
    sbsdf.inputs["Emission Strength"].default_value = 18.0

    sparkles = []
    for i in range(4):
        root = bpy.data.objects.new(f"VFX_Sparkle_{i}", None)
        col.objects.link(root)
        for axis_rot in ((0, 0, 0), (0, math.pi * 0.5, 0), (math.pi * 0.5, 0, 0)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.055, location=(0, 0, 0))
            ray = bpy.context.active_object
            ray.scale = (0.14, 0.14, 1.95)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            ray.rotation_euler = Euler(axis_rot, "XYZ")
            ray.data.materials.append(spark_mat)
            ray.visible_shadow = False
            for c in list(ray.users_collection):
                c.objects.unlink(ray)
            col.objects.link(ray)
            ray.parent = root
        root.location = Vector((0, 0, -20.0))
        sparkles.append(root)

    return {"droplets": droplets, "sparkles": sparkles}


def setup_scene(board_mode: bool = False, use_cpu: bool = False):
    if not SET_BLEND.exists():
        raise FileNotFoundError(f"Set blend missing: {SET_BLEND}. Run build_hippo_pond.py first!")
    bpy.ops.wm.open_mainfile(filepath=str(SET_BLEND))

    w, h = (540, 960) if board_mode else (1080, 1920)
    spp = 16 if board_mode else 26
    ed.setup_render_gpu(
        engine="CYCLES",
        width=w,
        height=h,
        samples=spp,
        exposure=0.08,
        look="AgX - Punchy",
        motion_blur=False,
        shutter=0.42,
    )
    scene = bpy.context.scene
    if use_cpu:
        scene.cycles.device = "CPU"
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    # Keep RTX 4060 VRAM lean & stable on Poly Haven foliage!
    scene.render.use_simplify = True
    scene.cycles.texture_limit_render = "512" if board_mode else "1024"
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 8

    # Brighter natural daytime HDRI & front-angled sunlit forest so trees look lush emerald, not dark silhouettes!
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.22, rot_z_deg=18.0, bg_visible=True)
    sun = bpy.data.objects.get("Sun_Marsh")
    if sun and sun.data:
        sun.rotation_euler = Euler((math.radians(48), math.radians(-16), math.radians(28)), "XYZ")
        sun.data.energy = 5.2
        sun.data.color = (1.0, 0.97, 0.90)

    comp = ed.setup_cinema_compositor(bloom_threshold=1.10, bloom_strength=0.42, bloom_size=0.62, chroma_disp=0.0025)

    # Warm front-fill light illuminating both the hippo's pink inner mouth and Brian's face & jacket!
    ed.add_area_light("MouthFill_Front", (0.6, -3.2, 1.5), (-0.4, 0.0, 0.72), energy=140.0, size=2.2, color=(1.0, 0.97, 0.93))
    ed.add_area_light("ForestLift_Bg", (0.0, -2.5, 4.5), (0.0, 8.5, 2.2), energy=360.0, size=6.0, color=(0.92, 0.98, 0.95))

    # --- 1. IMPORT ARTICULATED SCULTA GIANT HIPPO ---
    hippo_col = bpy.data.collections.new("Cast_GiantHippo")
    scene.collection.children.link(hippo_col)

    hippo_root = bpy.data.objects.new("Hippo_WorldRoot", None)
    hippo_col.objects.link(hippo_root)

    hippo_upper_piv = bpy.data.objects.new("Hippo_UpperPivot", None)
    hippo_col.objects.link(hippo_upper_piv)
    hippo_upper_piv.parent = hippo_root

    hippo_lower_piv = bpy.data.objects.new("Hippo_LowerPivot", None)
    hippo_col.objects.link(hippo_lower_piv)
    hippo_lower_piv.parent = hippo_root

    # Scale 1.15 -> imposing colossal hippo head right beside 1.65m Brian!
    hippo_scale = 1.15
    upper_root = sp.load_prop("creature_hippo_upper", hippo_col, location=(0, 0, 0), rot_z_deg=0.0, scale=hippo_scale, instance_name="Hippo_UpperMeshRoot")
    upper_root.parent = hippo_upper_piv

    lower_root = sp.load_prop("creature_hippo_lower", hippo_col, location=(0, 0, 0), rot_z_deg=0.0, scale=hippo_scale, instance_name="Hippo_LowerMeshRoot")
    lower_root.parent = hippo_lower_piv

    hippo_all_objs = list(hippo_col.objects)
    upgrade_hippo_materials(hippo_all_objs)

    eyelid_obj = next((o for o in hippo_all_objs if "eyelid" in o.name.lower()), None)
    eyelid_base_z = eyelid_obj.location.z if eyelid_obj else 0.0

    # --- 2. LOAD CANONICAL BRIAN + LIVE HAIR MOTION ---
    brian = cc.load_canonical_character("brian", expression="confident", location=(1.20, 0.0, 0.08), rot_z_deg=-90.0, scale=0.30)
    hair_mods = cc.enable_hair_motion(brian, wind_amp=0.036, speed=0.20, seed=7)

    # --- 3. LOAD SCULTA SAGE-GREEN TOOTHBRUSH ---
    props_col = bpy.data.collections.new("Props_Dentist")
    scene.collection.children.link(props_col)
    toothbrush = sp.load_prop("prop_green_toothbrush", props_col, location=(0, 0, -10), rot_z_deg=0.0, scale=1.15, instance_name="Hero_GreenToothbrush")

    # --- 4. BUILD VFX POOL ---
    vfx = build_vfx_pool(props_col)

    cam = ed.create_camera("Cam_Main", (0.15, -4.65, 1.02), (0.05, 0.0, 0.80), lens=30.0, dof_fstop=3.8, dof_dist=4.7)

    return {
        "scene": scene,
        "comp": comp,
        "cam": cam,
        "hippo_root": hippo_root,
        "hippo_upper": hippo_upper_piv,
        "hippo_lower": hippo_lower_piv,
        "hippo_scale": hippo_scale,
        "eyelid": eyelid_obj,
        "eyelid_base_z": eyelid_base_z,
        "brian": brian,
        "hair_mods": hair_mods,
        "toothbrush": toothbrush,
        "vfx": vfx,
        "last_face": None,
    }


def set_face_cached(rig, expr: str):
    if rig["last_face"] != expr:
        cc.set_canonical_face(rig["brian"], expr)
        rig["last_face"] = expr


def aim_camera(cam, loc, target, lens=36.0, fstop=3.2, roll_deg=0.0):
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    eul = rot_quat.to_euler("XYZ")
    if abs(roll_deg) > 1e-4:
        cam.rotation_euler = (rot_quat @ Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()).to_euler("XYZ")
    else:
        cam.rotation_euler = eul
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = max(0.35, direction.length)


def reset_brian_joints(brian):
    for j in ("lean", "upper", "head", "shoulder_L", "shoulder_R", "arm_upper_L", "arm_upper_R",
              "fore_L", "fore_R", "hip_L", "hip_R", "knee_L", "knee_R", "ankle_L", "ankle_R"):
        cc.pose_joint(brian, j, (0.0, 0.0, 0.0))


def hide_vfx(vfx):
    for d in vfx["droplets"]:
        d.location = Vector((0, 0, -20.0))
    for s in vfx["sparkles"]:
        s.location = Vector((0, 0, -20.0))


def update_frame(rig, f: int, board_mode: bool = False):
    scene = rig["scene"]
    scene.frame_set(f)
    cam = rig["cam"]
    hippo_root = rig["hippo_root"]
    hippo_up = rig["hippo_upper"]
    hippo_lo = rig["hippo_lower"]
    brian = rig["brian"]
    tb = rig["toothbrush"]
    vfx = rig["vfx"]
    comp = rig["comp"]

    hide_vfx(vfx)
    reset_brian_joints(brian)

    if comp and "lens" in comp and comp["lens"]:
        comp["lens"].inputs["Dispersion"].default_value = 0.0025
    scene.render.use_motion_blur = False

    bob = 0.020 * math.sin(f * 0.14)
    if rig["eyelid"]:
        rig["eyelid"].location.z = rig["eyelid_base_z"]
        rig["eyelid"].scale = (1.0, 1.0, 1.0)

    brian["world"].scale = (1.0, 1.0, 1.0)
    brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-90.0)), "XYZ")

    # =========================================================================
    # SHOT 1 (f = 1 .. 45 | 3.50-5.00 s): Wide pond establishing, Brian walks in, Hippo opens WIDE ABOVE WATER!
    # =========================================================================
    if f <= 45:
        t = (f - 1) / 44.0
        # Hippo raised to Z=0.72 so lower jaw stays proudly ABOVE the waterline when open!
        hippo_root.location = Vector((-1.02, 0.0, 0.72 + bob))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(90.0)), "XYZ")

        t_open = smoothstep((f - 10) / 28.0)
        # Upper skull tilts WAY back (-48 deg), lower jaw opens cleanly (+26 deg) -> huge readable pink mouth above water!
        up_deg = lerp(-4.0, -48.0, t_open)
        lo_deg = lerp(5.0, 26.0, t_open)
        hippo_up.rotation_euler = Euler((math.radians(up_deg), 0.0, 0.0), "XYZ")
        hippo_lo.rotation_euler = Euler((math.radians(lo_deg), 0.0, 0.0), "XYZ")

        # Brian fully inside frame from f=1, walking cheerfully up to the water's edge!
        walk_t = smoothstep(min(1.0, f / 36.0))
        bx = lerp(1.38, 1.06, walk_t)
        step_cyc = math.sin(f * 0.45) * (1.0 - smoothstep((f - 30) / 10.0))
        brian["world"].location = Vector((bx, 0.0, 0.08 + abs(step_cyc) * 0.028))
        cc.pose_joint(brian, "hip_L", (22.0 * step_cyc, 0, 0))
        cc.pose_joint(brian, "hip_R", (-22.0 * step_cyc, 0, 0))
        cc.pose_joint(brian, "knee_L", (max(0.0, -26.0 * step_cyc), 0, 0))
        cc.pose_joint(brian, "knee_R", (max(0.0, 26.0 * step_cyc), 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-16.0 * step_cyc, 0, 10.0))
        cc.pose_joint(brian, "shoulder_R", (-64.0 - 8.0 * math.sin(f * 0.25), -10.0, -14.0))
        cc.pose_joint(brian, "fore_R", (-38.0, 0, 0))
        cc.pose_joint(brian, "head", (4.0, 0, 0))
        set_face_cached(rig, "confident" if f < 24 else "bigHappy")

        hpos = cc.get_hand_world_pos(brian, "R")
        tb.location = hpos + Vector((-0.06, -0.02, 0.03))
        tb.rotation_euler = Euler((math.radians(78.0), math.radians(-16.0), math.radians(90.0)), "XYZ")
        tb.scale = (1.20, 1.20, 1.20)

        aim_camera(cam, (lerp(0.08, 0.02, t), lerp(-4.75, -4.25, t), 1.02), (0.02, 0.0, 0.80), lens=30.0, fstop=4.0)

    # =========================================================================
    # SHOT 2 (f = 46 .. 111 | 5.00-7.20 s): Brian crouches & leans DEEP inside hippo's jaws brushing!
    # =========================================================================
    elif f <= 111:
        t = (f - 46) / 65.0
        hippo_root.location = Vector((-1.02, 0.0, 0.72 + bob * 0.7))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(90.0)), "XYZ")

        # Massive wide-open cave (upper -52 deg, lower +28 deg = 80 deg clean horizontal cavern above water!)
        breath = 1.8 * math.sin(f * 0.18)
        hippo_up.rotation_euler = Euler((math.radians(-52.0 - breath), 0.0, 0.0), "XYZ")
        hippo_lo.rotation_euler = Euler((math.radians(28.0 + breath), 0.0, 0.0), "XYZ")

        # Brian steps to shore edge (X=1.02 -> 0.78) and leans cleanly INTO the open mouth (zero snout clip!)
        deep = smoothstep(t)
        bx = lerp(1.04, 0.80, deep)
        crouch_z = lerp(0.06, -0.04, deep)
        brian["world"].location = Vector((bx, 0.0, crouch_z))

        lean_deg = lerp(30.0, 56.0, deep)
        cc.pose_joint(brian, "hip_L", (-28.0 - 16.0 * deep, 0, 0))
        cc.pose_joint(brian, "hip_R", (-28.0 - 16.0 * deep, 0, 0))
        cc.pose_joint(brian, "knee_L", (40.0 + 20.0 * deep, 0, 0))
        cc.pose_joint(brian, "knee_R", (40.0 + 20.0 * deep, 0, 0))
        cc.pose_joint(brian, "lean", (lean_deg, 0, 0))
        cc.pose_joint(brian, "head", (-16.0 * (1.0 - 0.5 * deep), 0, 0))

        scrub = math.sin(f * 1.15)
        scrub2 = math.cos(f * 0.72)
        cc.pose_joint(brian, "shoulder_R", (-74.0 - 14.0 * deep + 18.0 * scrub, -6.0, -12.0 + 10.0 * scrub2))
        cc.pose_joint(brian, "fore_R", (-26.0 + 16.0 * scrub, 0, 0))
        cc.pose_joint(brian, "shoulder_L", (-62.0 - 12.0 * deep, 8.0, 12.0))
        cc.pose_joint(brian, "fore_L", (-26.0, 0, 0))
        set_face_cached(rig, "bigHappy" if f < 78 else "stoicFocus")

        hpos = cc.get_hand_world_pos(brian, "R")
        tb.location = hpos + Vector((-0.14, 0.0, -0.02))
        tb.rotation_euler = Euler((math.radians(8.0 + 10.0 * scrub), math.radians(12.0 * scrub2), math.radians(90.0)), "XYZ")
        tb.scale = (1.22, 1.22, 1.22)

        # Slightly wider than v1 (-3.45 -> -3.05) so BOTH the huge open hippo jaws AND full Brian read crystal-clear!
        aim_camera(cam, (lerp(-0.02, -0.10, t), lerp(-3.45, -3.02, t), lerp(0.98, 0.92, t)),
                   (lerp(-0.14, -0.22, t), 0.0, 0.80), lens=40.0, fstop=3.2)

    # =========================================================================
    # SHOT 3 (f = 112 .. 130 | 7.20-7.83 s): EXTREME MACRO CLOSE-UP ON HIPPO'S CAMERA-SIDE EYE!
    # =========================================================================
    elif f <= 130:
        t = (f - 112) / 18.0
        hippo_root.location = Vector((-1.02, 0.0, 0.72))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(90.0)), "XYZ")
        # Menacing brow-tilt glare onto the amber eye (zero floating eyelid mesh!)
        squint = smoothstep((f - 114) / 13.0)
        hippo_up.rotation_euler = Euler((math.radians(lerp(-16.0, -7.0, squint)), 0.0, 0.0), "XYZ")
        hippo_lo.rotation_euler = Euler((math.radians(24.0), 0.0, 0.0), "XYZ")

        brian["world"].location = Vector((0.80, 0.0, -0.04))
        cc.pose_joint(brian, "lean", (56.0, 0, 0))
        set_face_cached(rig, "stoicFocus")

        # CAMERA-SIDE EYE: with rot_z=+90 deg, local -X maps to world -Y (straight toward camera!)
        bpy.context.view_layer.update()
        eye_local = Vector((-0.285 * rig["hippo_scale"], -0.24 * rig["hippo_scale"], 0.54 * rig["hippo_scale"]))
        eye_world = hippo_up.matrix_world @ eye_local

        # Dramatic tight macro showing full wrinkled eye mound + gleaming amber iris (matches reference!)
        cam_dist = lerp(1.36, 1.18, smoothstep(t))
        cam_loc = eye_world + Vector((0.32, -cam_dist, 0.04))
        aim_camera(cam, cam_loc, eye_world + Vector((0.05, 0.0, -0.02)), lens=68.0, fstop=2.4)

    # =========================================================================
    # SHOT 4 (f = 131 .. 207 | 7.83-10.40 s): CHOMP!! Legs kicking + splash + GULP + innocent smile!
    # =========================================================================
    elif f <= 207:
        hippo_root.location = Vector((-1.02, 0.0, 0.72 + bob))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(90.0)), "XYZ")

        if not board_mode and f <= 194:
            scene.render.use_motion_blur = True

        # --- Sub-phase 4A (f = 131..175): JAWS SNAP SHUT + BRIAN'S LEGS KICKING WILDLY + WATER SPLASH! ---
        if f <= 175:
            t_snap = ease_in(min(1.0, (f - 131) / 3.5))
            if f <= 134:
                up_deg = lerp(-48.0, -4.0, t_snap)
                lo_deg = lerp(26.0, 12.0, t_snap)
            else:
                chew = 3.2 * math.sin((f - 134) * 0.65)
                up_deg = -4.0 + chew * 0.4
                lo_deg = 12.0 + chew
            hippo_up.rotation_euler = Euler((math.radians(up_deg), 0.0, 0.0), "XYZ")
            hippo_lo.rotation_euler = Euler((math.radians(lo_deg), 0.0, 0.0), "XYZ")

            shake_x = shake_z = 0.0
            if f >= 133:
                decay = math.exp(-(f - 133) / 6.5)
                shake_x = 0.14 * decay * math.sin(f * 3.7)
                shake_z = 0.12 * decay * math.cos(f * 4.3)
                if comp and "lens" in comp and comp["lens"]:
                    comp["lens"].inputs["Dispersion"].default_value = 0.0025 + 0.028 * decay

            # Exact XYZ Euler (+84 deg X, 0 Y, -90 deg Z):
            # -> Brian's HEAD (+Z) goes straight LEFT (-X) DEEP INSIDE hippo's closed jaws!
            # -> Brian's BELLY (-Y) faces DOWN (-Z) toward the pond!
            # -> Brian's BLUE JEANS & SNEAKERS stick RIGHT OUT (+X) of the hippo's mouth kicking UP & DOWN!
            kick = math.sin((f - 133) * 1.35)
            kick_alt = math.cos((f - 133) * 1.15)
            pull_in = smoothstep((f - 155) / 22.0) * 0.28
            brian["world"].location = Vector((0.78 - pull_in, 0.0, 0.84 + 0.05 * kick_alt))
            brian["world"].rotation_euler = Euler((math.radians(82.0 + 10.0 * kick_alt), 0.0, math.radians(-90.0)), "XYZ")
            cc.pose_joint(brian, "hip_L", (38.0 * kick, 0, -6.0))
            cc.pose_joint(brian, "hip_R", (-38.0 * kick, 0, 6.0))
            cc.pose_joint(brian, "knee_L", (24.0 + 28.0 * max(0.0, kick), 0, 0))
            cc.pose_joint(brian, "knee_R", (24.0 + 28.0 * max(0.0, -kick), 0, 0))
            cc.pose_joint(brian, "lean", (6.0, 0, 0))
            set_face_cached(rig, "hollowShock")
            tb.location = Vector((0, 0, -20.0))

            # Animated white water splash droplets bursting out from the jaws onto the pond!
            if f >= 133:
                dt = (f - 133) / 30.0
                for idx, drop in enumerate(vfx["droplets"]):
                    cycle_t = (dt + (idx * 0.065)) % 0.70
                    ang = (idx * 1.37)
                    vx = 0.40 + 0.85 * math.cos(ang)
                    vy = -0.45 + 0.55 * math.sin(ang * 1.7)
                    vz = 1.65 + 0.55 * (idx % 3)
                    dx = -0.05 + vx * cycle_t
                    dy = -0.08 + vy * cycle_t
                    dz = max(0.02, 0.70 + vz * cycle_t - 4.9 * cycle_t * cycle_t)
                    drop.location = Vector((dx, dy, dz))
                    sc = lerp(0.55, 1.30, math.sin(min(1.0, cycle_t / 0.65) * math.pi)) * (0.55 + 0.16 * (idx % 4))
                    drop.scale = (sc, sc, sc)

            aim_camera(cam, (-0.12 + shake_x, -3.75, 0.98 + shake_z), (-0.22, 0.0, 0.80), lens=34.0, fstop=3.4)

        # --- Sub-phase 4B (f = 176..195): THE BIG GULP! Hippo tosses head up & swallows sneakers completely! ---
        elif f <= 195:
            tg = (f - 176) / 19.0
            gulp_wave = math.sin(tg * math.pi)
            hippo_up.rotation_euler = Euler((math.radians(-6.0 - 24.0 * gulp_wave), 0.0, 0.0), "XYZ")
            hippo_lo.rotation_euler = Euler((math.radians(14.0 - 9.0 * smoothstep(tg) + 10.0 * math.sin(tg * math.pi * 2.0)), 0.0, 0.0), "XYZ")
            hippo_root.location = Vector((-1.02, 0.0, 0.74 + 0.08 * gulp_wave))

            if f <= 190:
                sw = smoothstep((f - 176) / 14.0)
                kick = math.sin(f * 1.6)
                brian["world"].location = Vector((lerp(0.50, -0.22, sw), 0.0, lerp(0.86, 0.76, sw)))
                brian["world"].rotation_euler = Euler((math.radians(76.0 - 10.0 * sw), 0.0, math.radians(-90.0)), "XYZ")
                sc_b = lerp(1.0, 0.42, sw)
                brian["world"].scale = (sc_b, sc_b, sc_b)
                cc.pose_joint(brian, "hip_L", (24.0 * kick, 0, 0))
                cc.pose_joint(brian, "hip_R", (-24.0 * kick, 0, 0))
            else:
                brian["world"].location = Vector((0, 0, -25.0))
            tb.location = Vector((0, 0, -20.0))

            for idx, drop in enumerate(vfx["droplets"][:10]):
                dt = (f - 176) / 19.0
                dz = max(-0.5, 0.58 - 1.3 * dt - 0.1 * (idx % 3))
                drop.location = Vector((0.02 + 0.20 * math.cos(idx), -0.12 + 0.16 * math.sin(idx), dz))
                drop.scale = (0.5, 0.5, 0.5)

            aim_camera(cam, (-0.16, -3.70, 0.98), (-0.28, 0.0, 0.82), lens=35.0, fstop=3.4)

        # --- Sub-phase 4C (f = 196..207): Hippo settles innocently in the calm pond smiling! ---
        else:
            ts = (f - 196) / 11.0
            brian["world"].location = Vector((0, 0, -25.0))
            tb.location = Vector((0, 0, -20.0))
            hippo_root.location = Vector((-1.02, 0.0, 0.70 + 0.02 * math.sin(ts * math.pi)))
            hippo_up.rotation_euler = Euler((math.radians(-4.0), 0.0, 0.0), "XYZ")
            hippo_lo.rotation_euler = Euler((math.radians(4.0), 0.0, 0.0), "XYZ")

            aim_camera(cam, (-0.20, -3.65, 0.96), (-0.42, 0.0, 0.78), lens=36.0, fstop=3.2)

    # =========================================================================
    # SHOT 5 (f = 208 .. 226 | 10.40-11.00 s): Front-3/4 turn to camera + satisfied BURP!
    # =========================================================================
    elif f <= 226:
        t = (f - 208) / 18.0
        brian["world"].location = Vector((0, 0, -25.0))
        tb.location = Vector((0, 0, -20.0))

        burp = math.sin(smoothstep((f - 211) / 10.0) * math.pi)
        hippo_root.location = Vector((-0.82, 0.15, 0.68 + 0.03 * burp + bob * 0.5))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(lerp(18.0, 8.0, smoothstep(t)))), "XYZ")

        # Keep eyelid locked cleanly in socket (subtle head nod on burp carries the expression!)

        t_start_open = smoothstep((f - 218) / 12.0)
        hippo_up.rotation_euler = Euler((math.radians(lerp(-3.0, -20.0, t_start_open) - 4.0 * burp), 0.0, 0.0), "XYZ")
        hippo_lo.rotation_euler = Euler((math.radians(lerp(5.0, 18.0, t_start_open) + 5.0 * burp), 0.0, 0.0), "XYZ")

        aim_camera(cam, (lerp(-0.42, -0.48, t), lerp(-3.45, -3.28, t), 1.08), (-0.80, -0.25, 0.80), lens=38.0, fstop=3.0)

    # =========================================================================
    # SHOT 6 (f = 227 .. 270 | 11.00-12.47 s): HERO WIDE-OPEN SPARKLING MOUTH + GREEN TOOTHBRUSH + DING!
    # =========================================================================
    else:
        t = (f - 227) / 43.0
        brian["world"].location = Vector((0, 0, -25.0))

        hippo_root.location = Vector((-0.82, 0.15, 0.72 + bob * 0.4))
        hippo_root.rotation_euler = Euler((0.0, 0.0, math.radians(8.0)), "XYZ")

        # Wide-open mouth facing camera: upper skull tilts -42 deg, lower jaw stays proudly above water at +28 deg!
        t_wide = ease_out(min(1.0, (f - 224) / 14.0))
        up_deg = lerp(-20.0, -42.0, t_wide)
        lo_deg = lerp(18.0, 28.0, t_wide)
        hippo_up.rotation_euler = Euler((math.radians(up_deg), 0.0, 0.0), "XYZ")
        hippo_lo.rotation_euler = Euler((math.radians(lo_deg), 0.0, 0.0), "XYZ")

        # Sage-green toothbrush resting RIGHT ON THE PINK TONGUE inside the gleaming open mouth!
        bpy.context.view_layer.update()
        tb_local = Vector((0.02 * rig["hippo_scale"], -0.56 * rig["hippo_scale"], 0.08 * rig["hippo_scale"]))
        tb_world = hippo_lo.matrix_world @ tb_local
        tb.location = tb_world
        tb.rotation_euler = Euler((math.radians(lo_deg - 4.0), math.radians(10.0), math.radians(-26.0)), "XYZ")
        tb.scale = (1.32, 1.32, 1.32)

        # Gleaming 4-point golden-white star sparkles popping off the spotless ivory tusks on the DING! (f=236..270)
        if f >= 236:
            spark_local_pts = [
                (0.32, -0.78, 0.27, hippo_lo, 236),
                (-0.32, -0.78, 0.27, hippo_lo, 240),
                (0.29, -0.76, -0.10, hippo_up, 244),
                (0.06, -0.84, 0.04, hippo_lo, 248),
            ]
            for s_idx, (lx, ly, lz, piv, f0) in enumerate(spark_local_pts):
                sp_obj = vfx["sparkles"][s_idx]
                if f < f0:
                    continue
                age = (f - f0) / 14.0
                pulse = math.sin(min(1.0, age) * math.pi) if age < 1.0 else (0.40 + 0.35 * math.sin((f - f0) * 0.42))
                pt = piv.matrix_world @ Vector((lx * rig["hippo_scale"], ly * rig["hippo_scale"], lz * rig["hippo_scale"]))
                sp_obj.location = pt + Vector((0.0, -0.05, 0.02))
                sp_obj.rotation_euler = Euler((0.0, math.radians((f - f0) * 6.5), math.radians(15.0)), "XYZ")
                sc = max(0.01, 1.40 * pulse)
                sp_obj.scale = (sc, sc, sc)

        aim_camera(
            cam,
            (lerp(-0.48, -0.54, smoothstep(t)), lerp(-3.28, -3.08, smoothstep(t)), lerp(1.08, 1.04, smoothstep(t))),
            (-0.80, -0.35, 0.82),
            lens=38.0,
            fstop=3.0,
        )


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["board", "render"], default="board")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=TOTAL_FRAMES)
    p.add_argument("--frames", type=str, default="")
    p.add_argument("--force", action="store_true")
    p.add_argument("--cpu", action="store_true")
    return p.parse_args(argv)


def main():
    args = parse_args()
    is_board = (args.mode == "board")
    rig = setup_scene(board_mode=is_board, use_cpu=args.cpu)
    scene = rig["scene"]

    if is_board:
        out_dir = PROJ_DIR / "board"
        out_dir.mkdir(parents=True, exist_ok=True)
        frames = [int(x.strip()) for x in args.frames.split(",") if x.strip()] if args.frames else BOARD_FRAMES
        for f in frames:
            out_png = out_dir / f"board_f{f:03d}.png"
            if (not args.force) and out_png.exists() and out_png.stat().st_size > 20_000:
                print(f"[BOARD] skip existing f={f:03d}", flush=True)
                continue
            update_frame(rig, f, board_mode=True)
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)
            print(f"[BOARD] rendered f={f:03d} -> {out_png.name}", flush=True)
    else:
        out_dir = PROJ_DIR / "frames"
        out_dir.mkdir(parents=True, exist_ok=True)
        if args.frames:
            frames = [int(x.strip()) for x in args.frames.split(",") if x.strip()]
        else:
            frames = list(range(max(1, args.start), min(TOTAL_FRAMES, args.end) + 1))
        for f in frames:
            out_png = out_dir / f"frame_{f:04d}.png"
            if (not args.force) and out_png.exists() and out_png.stat().st_size > 40_000:
                continue
            update_frame(rig, f, board_mode=False)
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)
            print(f"[RENDER] f={f:04d}/{TOTAL_FRAMES} -> {out_png.name}", flush=True)


if __name__ == "__main__":
    main()
