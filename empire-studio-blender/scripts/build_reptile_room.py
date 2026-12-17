"""Build the permanent Reptile Room set (sets/reptile_room.blend) and render 3 polished 1080x1920
proof-of-concept scenes starring canonical Brian v2 + realistic Snapping Turtle v2!
Round 2 polish: exact outward arm poses with directly parented fake prank arm (zero floating!),
real Poly Haven ferns inside terrariums, softer warmer studio reflections, full detached hand in frame.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).parent))
import empire_director as ed
import build_brian_v2 as brian_mod
import build_snapping_turtle as turtle_mod

SET_TEX = ed.SETS_DIR / "textures"
CAST_TEX = ed.CAST_DIR / "textures"


def make_glass_mat():
    """Architectural thin glass with soft realistic specular reflections (zero harsh white disc)."""
    mat = bpy.data.materials.new("Terrarium_Glass")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Roughness"].default_value = 0.085
    fresnel = nt.nodes.new("ShaderNodeLayerWeight")
    fresnel.inputs["Blend"].default_value = 0.14

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.06
    mr.inputs["To Max"].default_value = 0.32
    nt.links.new(fresnel.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=20.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_image_mat(name, img_path: Path, roughness=0.5, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_box(name, size, loc, col, mat, bevel=0.008):
    obj = brian_mod.make_beveled_box(name, size, bevel=bevel, segments=2, col=col, location=loc)
    obj.data.materials.append(mat)
    return obj


def make_uv_plane(name, w, h, loc, rot_deg, col, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v0 = bm.verts.new((-w / 2, 0, -h / 2))
    v1 = bm.verts.new((w / 2, 0, -h / 2))
    v2 = bm.verts.new((w / 2, 0, h / 2))
    v3 = bm.verts.new((-w / 2, 0, h / 2))
    f = bm.faces.new((v0, v1, v2, v3))
    uv = bm.loops.layers.uv.new("UVMap")
    for loop, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = co
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_fake_prank_arm(col):
    """Build the iconic red/black plaid sleeve + glossy bright-orange rubber prank hand!
    Origin (0,0,0) = sleeve base (attaches cleanly to Brian's hand/wrist); extends along -Z!
    """
    root = bpy.data.objects.new("FakePrankArm_Root", None)
    col.objects.link(root)

    plaid_mat = make_image_mat("FakeArm_Plaid", CAST_TEX / "fake_plaid_sleeve.png", roughness=0.76)
    rubber_mat = bpy.data.materials.new("FakeArm_OrangeRubber")
    bsdf = next(n for n in rubber_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ed.hex_to_linear("#ff5206")
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.60
        bsdf.inputs["Coat Roughness"].default_value = 0.14

    # Sleeve along -Z from 0 to -0.26
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.056, depth=0.26, location=(0, 0, -0.13))
    slv = bpy.context.active_object
    slv.name = "FakeArm_Sleeve"
    slv.data.polygons.foreach_set("use_smooth", [True] * len(slv.data.polygons))
    slv.data.materials.append(plaid_mat)
    for c in list(slv.users_collection):
        c.objects.unlink(slv)
    col.objects.link(slv)
    slv.parent = root

    palm = make_box("FakeArm_Palm", (0.115, 0.044, 0.105), (0, 0, -0.31), col, rubber_mat, bevel=0.018)
    palm.parent = root

    finger_x = (-0.043, -0.014, 0.014, 0.043)
    finger_l = (0.092, 0.108, 0.102, 0.084)
    for idx, (fx, fl) in enumerate(zip(finger_x, finger_l)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=fl, location=(fx, 0, -0.355 - fl * 0.45))
        fg = bpy.context.active_object
        fg.name = f"FakeArm_Finger_{idx}"
        fg.data.polygons.foreach_set("use_smooth", [True] * len(fg.data.polygons))
        fg.data.materials.append(rubber_mat)
        for c in list(fg.users_collection):
            c.objects.unlink(fg)
        col.objects.link(fg)
        fg.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.014, location=(fx, 0, -0.355 - fl * 0.92))
        tip = bpy.context.active_object
        tip.name = f"FakeArm_Tip_{idx}"
        tip.data.polygons.foreach_set("use_smooth", [True] * len(tip.data.polygons))
        tip.data.materials.append(rubber_mat)
        for c in list(tip.users_collection):
            c.objects.unlink(tip)
        col.objects.link(tip)
        tip.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.015, depth=0.085, location=(-0.072, 0, -0.33), rotation=(0, math.radians(38), 0))
    th = bpy.context.active_object
    th.name = "FakeArm_Thumb"
    th.data.polygons.foreach_set("use_smooth", [True] * len(th.data.polygons))
    th.data.materials.append(rubber_mat)
    for c in list(th.users_collection):
        c.objects.unlink(th)
    col.objects.link(th)
    th.parent = root
    return root


def build_reptile_room_set():
    col = bpy.data.collections.new("Set_ReptileRoom")
    bpy.context.scene.collection.children.link(col)

    concrete_mat = ed.make_polyhaven_pbr_mat(
        "RR_ConcreteFloor", "concrete_floor_02", uv_scale=(4.0, 4.0), roughness_mult=0.84, normal_strength=0.90
    )
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.name = "RR_Floor"
    floor.data.materials.append(concrete_mat)
    for c in list(floor.users_collection):
        c.objects.unlink(floor)
    col.objects.link(floor)

    # Rich warm golden-ochre plaster wall (matches warm DailyRoblox reptile room mood!)
    wall_mat = ed.make_polyhaven_pbr_mat(
        "RR_PlasterWall", "beige_wall_001", uv_scale=(3.5, 2.5), roughness_mult=0.95, normal_strength=0.60,
        tint=(0.68, 0.40, 0.14, 1.0)
    )
    make_box("RR_BackWall", (12.0, 0.25, 5.2), (0, 1.85, 2.6), col, wall_mat, bevel=0.0)
    make_box("RR_Ceiling", (12.0, 10.0, 0.2), (0, 0.0, 4.4), col, wall_mat, bevel=0.0)

    frame_mat = bpy.data.materials.new("RR_BlackFrame")
    bsdf_f = next(n for n in frame_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_f.inputs["Base Color"].default_value = (0.015, 0.016, 0.019, 1.0)
    bsdf_f.inputs["Metallic"].default_value = 0.28
    bsdf_f.inputs["Roughness"].default_value = 0.34

    sand_mat = bpy.data.materials.new("RR_Sand")
    bsdf_s = next(n for n in sand_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_s.inputs["Base Color"].default_value = (0.34, 0.20, 0.08, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.90

    backdrop_mat = make_image_mat("RR_TerrariumBackdrop", SET_TEX / "terrarium_backdrop.png", roughness=0.68, emission_strength=0.62)
    led_mat = make_emissive_mat("RR_LEDStrip", (1.0, 0.86, 0.56), strength=24.0)
    glass_mat = make_glass_mat()
    wood_branch_mat = ed.make_polyhaven_pbr_mat("RR_BranchWood", "oak_wood_planks", uv_scale=(2, 2))

    # Load real Poly Haven fern mesh once to place realistically inside each terrarium!
    fern_gltf = ed.ASSETS_DIR / "foliage" / "fern_02" / "fern_02.gltf"
    fern_meshes = []
    if fern_gltf.exists():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(fern_gltf))
        imp = [o for o in bpy.data.objects if o not in before]
        fern_meshes = [o.data for o in imp if o.type == "MESH"]
        for o in imp:
            bpy.data.objects.remove(o, do_unlink=True)

    make_box("RR_CabinetBase", (5.8, 0.72, 0.52), (0, 1.36, 0.26), col, frame_mat, bevel=0.01)

    bay_w, bay_h, bay_d = 1.68, 0.72, 0.68
    bay_xs = (-1.75, 0.0, 1.75)
    bay_zs = (0.90, 1.68)

    for r_idx, bz in enumerate(bay_zs):
        for c_idx, bx in enumerate(bay_xs):
            tag = f"Terr_{r_idx}_{c_idx}"
            make_box(f"{tag}_Top", (bay_w, bay_d, 0.05), (bx, 1.35, bz + bay_h / 2 - 0.025), col, frame_mat, 0.005)
            make_box(f"{tag}_Bot", (bay_w, bay_d, 0.05), (bx, 1.35, bz - bay_h / 2 + 0.025), col, frame_mat, 0.005)
            make_box(f"{tag}_Left", (0.05, bay_d, bay_h), (bx - bay_w / 2 + 0.025, 1.35, bz), col, frame_mat, 0.005)
            make_box(f"{tag}_Right", (0.05, bay_d, bay_h), (bx + bay_w / 2 - 0.025, 1.35, bz), col, frame_mat, 0.005)

            make_uv_plane(f"{tag}_Back", bay_w - 0.08, bay_h - 0.08, (bx, 1.66, bz), (0, 0, 0), col, backdrop_mat)
            make_box(f"{tag}_Sand", (bay_w - 0.09, bay_d - 0.08, 0.07), (bx, 1.35, bz - bay_h / 2 + 0.08), col, sand_mat, 0.006)
            make_box(f"{tag}_LED", (bay_w - 0.30, 0.045, 0.024), (bx, 1.24, bz + bay_h / 2 - 0.075), col, led_mat, 0.004)

            ed.add_area_light(
                f"{tag}_Light",
                (bx, 1.34, bz + bay_h / 2 - 0.11),
                (bx, 1.45, bz - 0.35),
                energy=44.0,
                size=bay_w - 0.38,
                size_y=0.22,
                color=(1.0, 0.66, 0.24),
            )

            # Real diagonal climbing stick
            tilt = 32 if (r_idx + c_idx) % 2 == 0 else -30
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.024, depth=0.68, location=(bx + 0.22, 1.44, bz - 0.04), rotation=(0, math.radians(tilt), math.radians(15)))
            br = bpy.context.active_object
            br.name = f"{tag}_Branch"
            br.data.polygons.foreach_set("use_smooth", [True] * len(br.data.polygons))
            br.data.materials.append(wood_branch_mat)
            for c in list(br.users_collection):
                c.objects.unlink(br)
            col.objects.link(br)

            # Real Poly Haven fern tucked inside each terrarium!
            px = bx - 0.36 if (r_idx + c_idx) % 2 == 0 else bx + 0.42
            for f_i, fmesh in enumerate(fern_meshes):
                fo = bpy.data.objects.new(f"{tag}_Fern_{f_i}", fmesh)
                fo.location = Vector((px, 1.44, bz - bay_h / 2 + 0.11))
                fo.scale = (0.48, 0.48, 0.48)
                fo.rotation_euler = Euler((0, 0, math.radians((r_idx * 90 + c_idx * 45) % 360)), "XYZ")
                col.objects.link(fo)

            make_uv_plane(f"{tag}_Glass", bay_w - 0.08, bay_h - 0.08, (bx, 1.02, bz), (0, 0, 0), col, glass_mat)
            make_box(f"{tag}_Seam", (0.008, 0.005, bay_h - 0.08), (bx + 0.02, 1.015, bz), col, glass_mat, 0.0)

    # Crisp REPTILE ROOM Sign
    sign_mat = make_image_mat("RR_SignMat", SET_TEX / "reptile_room_sign.png", roughness=0.34)
    make_box("RR_SignBoard", (2.28, 0.05, 0.56), (0.0, 1.66, 2.40), col, frame_mat, bevel=0.015)
    make_uv_plane("RR_SignFace", 2.24, 0.54, (0.0, 1.630, 2.40), (0, 0, 0), col, sign_mat)

    crate_gltf = ed.ASSETS_DIR / "props" / "wooden_crate_01" / "wooden_crate_01.gltf"
    if crate_gltf.exists():
        ed.import_gltf_to_collection(crate_gltf, "Set_ReptileRoom", location=(1.38, 0.55, 0.0), rotation_deg=(0, 0, -18), scale=0.85)
        ed.import_gltf_to_collection(crate_gltf, "Set_ReptileRoom", location=(1.40, 0.56, 0.42), rotation_deg=(0, 0, -8), scale=0.82)

    return col


def setup_reptile_room_lighting():
    """Rich warm practical terrarium lighting + clean high softbox (no white disc reflection!)."""
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.20, rot_z_deg=45.0, bg_visible=False)
    # High angled studio key: casts soft shadows on concrete floor without reflecting as a white circle in the glass!
    key = ed.add_area_light("RR_KeySoftbox", (-1.55, -2.65, 3.45), (0.0, 0.15, 0.85), energy=260.0, size=1.6, color=(1.0, 0.94, 0.86))
    key.visible_glossy = False  # keeps glass clean while warm LED bars & soft fill glint subtly!

    # Small soft warm reflection kicker positioned nicely on lower glass (like DailyRoblox soft glow!)
    ed.add_area_light("RR_GlassGlow", (-0.55, -1.85, 1.35), (0.0, 1.0, 1.25), energy=18.0, size=0.45, color=(1.0, 0.85, 0.62))

    # Warm overhead room fill
    top = ed.add_area_light("RR_TopWarm", (0.20, -0.65, 3.35), (0.0, 1.2, 1.6), energy=110.0, size=2.4, color=(1.0, 0.80, 0.52))
    top.visible_glossy = False

    # Cool-neutral gentle rim on right to carve Brian's purple jacket & turtle scales cleanly
    rim = ed.add_area_light("RR_RimRight", (2.25, -0.45, 2.3), (0.0, 0.2, 0.9), energy=95.0, size=1.4, color=(0.86, 0.92, 1.0))
    rim.visible_glossy = False


def pose_obj(name, rot_deg=None, loc=None):
    obj = bpy.data.objects.get(name)
    if not obj:
        return
    if rot_deg is not None:
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if loc is not None:
        obj.location = Vector(loc)


def run_all_reptile_scenes():
    ed.clear_scene()
    ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=64, exposure=0.22, look="AgX - Punchy")

    set_col = build_reptile_room_set()
    setup_reptile_room_lighting()

    bpy.ops.file.pack_all()
    set_blend = ed.SETS_DIR / "reptile_room.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(set_blend))
    print(f"[saved] Reusable Reptile Room Set v2 -> {set_blend}")

    brian = brian_mod.build_brian("Brian_V2", face_name="laugh")
    turtle = turtle_mod.build_snapping_turtle("SnappingTurtle")
    fake_arm = build_fake_prank_arm(set_col)

    out_dir = ed.RENDERS_DIR / "poc_cinema_v2"
    out_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # SCENE 1: Faithful Setup — Brian laughing/mock-screaming (> <) holding Fake Plaid/Orange Arm
    # right inside the realistic Snapping Turtle's biting jaws!
    # NOTE on Brian_Shoulder_R (-X): +rot_y lifts arm OUTWARD toward -X (turtle)! +rot_x swings FORWARD (-Y)!
    # =========================================================================
    brian["root"].location = Vector((0.40, 0.12, 0.0))
    brian["root"].rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")
    brian_mod.set_brian_face("laugh")
    pose_obj("Brian_TorsoPivot", rot_deg=(4, 0, 4))
    pose_obj("Brian_HeadPivot", rot_deg=(8, -4, 10))
    pose_obj("Brian_Shoulder_R", rot_deg=(24, 38, -8))     # Reaches OUTWARD toward turtle (-X)!
    pose_obj("Brian_Elbow_R", rot_deg=(12, 0, 0))
    pose_obj("Brian_Shoulder_L", rot_deg=(6, -10, 0))      # Left arm (+X): -rot_y opens outward cleanly!

    # Parent Fake Prank Arm DIRECTLY to Brian's Right Hand Pivot (zero floating!)
    hand_piv_r = bpy.data.objects.get("Brian_HandPivot_R")
    fake_arm.parent = hand_piv_r
    fake_arm.location = Vector((0.0, 0.0, -0.05))
    fake_arm.rotation_euler = Euler((math.radians(-6), math.radians(-22), 0), "XYZ")

    # Turtle on viewer-left (-X), facing Brian (+X), clamping onto the orange fake hand!
    turtle["root"].location = Vector((-0.78, 0.04, 0.0))
    turtle["root"].rotation_euler = Euler((0, 0, math.radians(-18)), "XYZ")
    turtle["root"].scale = (1.18, 1.18, 1.18)
    pose_obj("Turtle_NeckPivot", rot_deg=(0, -32, 6))
    pose_obj("Turtle_HeadPivot", rot_deg=(0, -6, 0))
    pose_obj("Turtle_LowerJawPivot", rot_deg=(0, 30, 0))

    ed.create_camera("Cam_Scene1", (0.04, -2.62, 1.05), (0.04, 0.35, 1.06), lens=44.0, dof_fstop=4.2, dof_dist=2.70)
    bpy.context.scene.render.filepath = str(out_dir / "scene1_fake_bite.png")
    bpy.ops.render.render(write_still=True)

    # =========================================================================
    # SCENE 2: Punch-in Zoom! Brian (smug_tongue) taunting Turtle with his REAL sculpted C-hand!
    # =========================================================================
    brian_mod.set_brian_face("smug_tongue")
    pose_obj("Brian_TorsoPivot", rot_deg=(-7, 0, 8))
    pose_obj("Brian_HeadPivot", rot_deg=(-12, 6, 16))
    pose_obj("Brian_Shoulder_R", rot_deg=(42, 32, -10))    # Real arm reaches OUTWARD & FORWARD toward turtle!
    pose_obj("Brian_Elbow_R", rot_deg=(36, 0, 0))          # Bent elbow dangling real C-hand over jaws!
    pose_obj("Brian_Shoulder_L", rot_deg=(8, -12, 0))

    # Hide fake arm tossed offscreen
    fake_arm.parent = None
    fake_arm.location = Vector((6.0, 6.0, -3.0))

    # Turtle opens jaws wide eyeing Brian's real sculpted C-hand!
    turtle["root"].location = Vector((-0.72, 0.02, 0.0))
    pose_obj("Turtle_NeckPivot", rot_deg=(0, -38, 10))
    pose_obj("Turtle_HeadPivot", rot_deg=(0, -14, 4))
    pose_obj("Turtle_LowerJawPivot", rot_deg=(0, 48, 0))

    ed.create_camera("Cam_Scene2", (0.12, -2.08, 1.04), (0.12, 0.25, 1.02), lens=50.0, dof_fstop=3.2, dof_dist=2.16)
    bpy.context.scene.render.filepath = str(out_dir / "scene2_taunt_closeup.png")
    bpy.ops.render.render(write_still=True)

    # =========================================================================
    # SCENE 3: THE ABSURD PUNCHLINE! Turtle wears Brian's head (smug_sweat with visible sweat drop!),
    # Headless Brian waves attached Fake Orange Arm high in air, Detached C-Hand sits clearly on concrete floor!
    # =========================================================================
    brian_mod.set_brian_face("smug_sweat")
    pose_obj("Brian_TorsoPivot", rot_deg=(0, 0, 0))
    pose_obj("Brian_Shoulder_R", rot_deg=(12, 132, -8))    # Raised HIGH & OUTWARD waving fake orange arm!
    pose_obj("Brian_Elbow_R", rot_deg=(8, 0, 0))
    pose_obj("Brian_Shoulder_L", rot_deg=(16, -24, 0))     # Left arm raised slightly in panic!

    # Detach Brian's right sculpted C-hand onto the concrete floor clearly in frame!
    hand_r = bpy.data.objects.get("Brian_Hand_R")
    if hand_r:
        hand_r.parent = None
        hand_r.location = Vector((-0.26, -0.36, 0.068))
        hand_r.rotation_euler = Euler((math.radians(84), math.radians(12), math.radians(-38)), "XYZ")

    # Attach fake plaid/orange arm DIRECTLY onto Brian's raised right wrist stub (zero floating!)
    fake_arm.parent = hand_piv_r
    fake_arm.location = Vector((0.0, 0.0, 0.02))
    fake_arm.rotation_euler = Euler((0, math.radians(-10), math.radians(180)), "XYZ")

    for hpart in ("Turtle_UpperJaw", "Turtle_LowerJaw", "Turtle_Tongue", "Turtle_Eye_L", "Turtle_Eye_R", "Turtle_Brow_L", "Turtle_Brow_R"):
        ob = bpy.data.objects.get(hpart)
        if ob:
            ob.hide_render = True

    b_neck = bpy.data.objects.get("Brian_Neck")
    if b_neck:
        b_neck.hide_render = True

    turtle["root"].location = Vector((-0.56, 0.06, 0.0))
    turtle["root"].rotation_euler = Euler((0, 0, math.radians(-58)), "XYZ")
    pose_obj("Turtle_NeckPivot", rot_deg=(0, -68, 0))

    brian_head = bpy.data.objects.get("Brian_HeadPivot")
    if brian_head:
        brian_head.parent = None
        brian_head.location = Vector((-0.37, -0.32, 0.62))
        brian_head.rotation_euler = Euler((math.radians(4), math.radians(-6), math.radians(8)), "XYZ")
        brian_head.scale = (1.06, 1.06, 1.06)

    # Frame cleanly so REPTILE ROOM sign, waving headless Brian, turtle-Brian AND floor C-hand are ALL 100% visible!
    ed.create_camera("Cam_Scene3", (0.04, -2.95, 1.04), (0.04, 0.25, 0.98), lens=41.0, dof_fstop=4.5, dof_dist=2.98)
    bpy.context.scene.render.filepath = str(out_dir / "scene3_head_swap_punchline.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    run_all_reptile_scenes()
