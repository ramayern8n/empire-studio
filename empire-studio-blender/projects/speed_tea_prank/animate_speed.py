"""Empire Studios Funny Remix — 'Nice Try! It's Empty!' (Speed Turkish Tea Prank)
Full 396-frame (13.20s @ 30fps) Blender 5.2 Cycles OptiX Animation (Empire Cinema 2.5)!

Cast:
- Protagonist: IShowSpeed (`viral_speed` — 70 live dreads, #7 red jersey, exclusive Speed expressions + lip-sync)
- Co-star: Brian (`brian` — canonical purple ES varsity jacket + backwards cap + white waiter waist apron)

Set & Props:
- Permanent photorealistic `sets/turkish_restaurant.blend` (2K PBR marble, fluted columns, warm sconces, sunlit plants, extras)
- Reusable Sculta props: `prop_turkish_teapot`, `prop_turkish_teapot_lid`, `prop_turkish_teaglass`, `prop_serving_tray`, `prop_restaurant_chair`

Usage:
  --mode board           -> Renders 12 key narrative frames (540x960, Cycles OptiX 20 spp) + stitched 4x3 `board_sheet.png`
  --mode render          -> Renders all 396 frames at 1080x1920 (Cycles OptiX 26 spp + OPTIX denoiser + Motion Blur)
  --start N --end M      -> Partial/resumable frame range
  --frames 18,98,234     -> Surgical re-render of specific frames only
"""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "speed_tea_prank"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc
import sculta_props as sp

TOTAL_FRAMES = 490  # 16.33 s @ 30 fps (+ 3.65 s real clip = 19.98 s total!)
BOARD_FRAMES = [18, 54, 78, 98, 150, 232, 263, 294, 330, 404, 448, 480]


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec(v0, v1, t: float):
    return tuple(lerp(a, b, t) for a, b in zip(v0, v1))


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def set_tree_hide(root_obj, hidden: bool):
    if not root_obj:
        return
    root_obj.hide_render = hidden
    root_obj.hide_viewport = hidden
    for ch in root_obj.children_recursive:
        ch.hide_render = hidden
        ch.hide_viewport = hidden


def make_amber_tea_mat(name: str = "HotAmberTea", opacity: float = 0.86):
    """Rich glossy translucent ruby-amber Turkish tea liquid shader (bright backlit honey-amber glow!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (0.82, 0.24, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.335
    bsdf.inputs["Alpha"].default_value = opacity
    bsdf.inputs["Emission Color"].default_value = (0.78, 0.22, 0.02, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.14
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.78
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    return mat


def make_foam_mat(name: str = "TeaFoam"):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (0.94, 0.80, 0.58, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Alpha"].default_value = 0.78
    return mat


def make_steam_mat(name: str = "HotTeaSteam"):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (0.97, 0.96, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Alpha"].default_value = 0.26
    return mat


def make_simple_mat(name: str, color, roughness=0.65, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0) if len(color) == 3 else color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_waiter_apron_to_brian(brian: dict, col):
    """Attach a crisp white bistro waist-apron to Brian so his canonical purple ES jacket stays 100% visible!"""
    lean = brian.get("lean") or brian.get("root")
    if not lean:
        return None
    mat_apron = make_simple_mat("Brian_WaiterApron", (0.95, 0.95, 0.93), roughness=0.72)
    mat_tie = make_simple_mat("Brian_ApronTie", (0.86, 0.86, 0.84), roughness=0.76)

    apron_root = bpy.data.objects.new("Brian_ApronRoot", None)
    col.objects.link(apron_root)
    apron_root.parent = lean
    # Note: Av_Root has scale 0.30 and local +Z faces camera (-Y world)!
    # In Av_Lean local stud coordinates: waist sits near Z=0.0..0.3, front is +Y (since glTF +Z -> Blender +Y)!
    # Wait: verify orientation by attaching in world space after view_layer.update using clean dimensions
    bpy.context.view_layer.update()

    # Waistband wrapping clean waist (stud units inside Av_Lean!)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    band = bpy.context.active_object
    band.name = "Brian_ApronBand"
    band.scale = (2.14, 1.18, 0.24)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    band.data.materials.append(mat_tie)
    for c in list(band.users_collection):
        c.objects.unlink(band)
    col.objects.link(band)
    band.parent = apron_root
    band.location = Vector((0.0, 0.0, 0.08))

    # Front skirt hanging cleanly over front of jeans (+Y in Av_Lean local space = character front!)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    skirt = bpy.context.active_object
    skirt.name = "Brian_ApronSkirt"
    skirt.scale = (2.06, 0.12, 1.55)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    skirt.data.materials.append(mat_apron)
    for c in list(skirt.users_collection):
        c.objects.unlink(skirt)
    col.objects.link(skirt)
    skirt.parent = apron_root
    skirt.location = Vector((0.0, 0.56, -0.72))

    # Cute front pocket on apron
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    pocket = bpy.context.active_object
    pocket.name = "Brian_ApronPocket"
    pocket.scale = (1.15, 0.06, 0.48)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    pocket.data.materials.append(mat_tie)
    for c in list(pocket.users_collection):
        c.objects.unlink(pocket)
    col.objects.link(pocket)
    pocket.parent = apron_root
    pocket.location = Vector((0.0, 0.63, -0.58))

    return apron_root


def build_teabag_prop(col):
    """Build a hilarious wet Turkish tea bag + dangling string + yellow tag to plaster onto Speed's forehead in S7!"""
    root = bpy.data.objects.new("Hero_TeaBag_Root", None)
    col.objects.link(root)

    mat_bag = make_simple_mat("TeaBag_WetPaper", (0.52, 0.34, 0.18), roughness=0.35)
    mat_string = make_simple_mat("TeaBag_String", (0.88, 0.86, 0.80), roughness=0.75)
    mat_tag = make_simple_mat("TeaBag_Tag", (0.96, 0.72, 0.10), roughness=0.45)

    # Wet pillow pouch
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    pouch = bpy.context.active_object
    pouch.name = "TeaBag_Pouch"
    pouch.scale = (0.075, 0.018, 0.090)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = pouch.modifiers.new("Bevel", "BEVEL")
    mod.width = 0.008
    mod.segments = 2
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in pouch.data.polygons:
        p.use_smooth = True
    pouch.data.materials.append(mat_bag)
    for c in list(pouch.users_collection):
        c.objects.unlink(pouch)
    col.objects.link(pouch)
    pouch.parent = root
    pouch.location = Vector((0.0, 0.0, 0.0))

    # Dangling string hanging down beside cheek
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.0022, depth=0.14)
    st = bpy.context.active_object
    st.name = "TeaBag_String"
    st.data.materials.append(mat_string)
    for c in list(st.users_collection):
        c.objects.unlink(st)
    col.objects.link(st)
    st.parent = root
    st.location = Vector((0.042, -0.008, -0.095))
    st.rotation_euler = Euler((0.0, math.radians(-16), 0.0), "XYZ")

    # Iconic yellow tea tag at end of string
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    tag = bpy.context.active_object
    tag.name = "TeaBag_YellowTag"
    tag.scale = (0.032, 0.005, 0.038)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    tag.data.materials.append(mat_tag)
    for c in list(tag.users_collection):
        c.objects.unlink(tag)
    col.objects.link(tag)
    tag.parent = root
    tag.location = Vector((0.064, -0.010, -0.175))
    tag.rotation_euler = Euler((0.0, math.radians(-12), math.radians(15)), "XYZ")

    return root


def build_vfx_pool(col):
    """Build reusable Cinema VFX meshes: steam puffs, single drip, pressurized tea geyser, splash droplets & wet puddles!"""
    mat_tea = make_amber_tea_mat("VFX_AmberTea", opacity=0.86)
    mat_drop = make_amber_tea_mat("VFX_TeaDrop", opacity=0.90)
    mat_foam = make_foam_mat("VFX_TeaFoam")
    mat_steam = make_steam_mat("VFX_HotSteam")

    vfx = {}

    # 1. Single iconic tear-shaped tea drip for S4 (F190-210)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.018)
    drip = bpy.context.active_object
    drip.name = "VFX_SingleDrip"
    drip.scale = (0.78, 0.78, 1.45)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in drip.data.polygons:
        p.use_smooth = True
    drip.data.materials.append(mat_drop)
    for c in list(drip.users_collection):
        c.objects.unlink(drip)
    col.objects.link(drip)
    vfx["drip"] = drip

    # 2. Organic Turbulent Pressurized Tea Geyser (subdivided & noise-displaced liquid column + splashes!)
    geyser_root = bpy.data.objects.new("VFX_GeyserRoot", None)
    col.objects.link(geyser_root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.11, depth=1.0, location=(0, 0, -0.5))
    g_core = bpy.context.active_object
    g_core.name = "VFX_GeyserCore"
    # Taper cylinder organically (narrow at spout Z=0, flaring wider down to Z=-1.0) + subdivide for fluid ripples!
    for v in g_core.data.vertices:
        u = max(0.0, min(1.0, -v.co.z))  # 0 at top spout -> 1 at bottom splash
        flare = 0.42 + 1.35 * (u ** 0.85)
        v.co.x *= flare
        v.co.y *= flare
    sub = g_core.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    tex_turb = bpy.data.textures.new("GeyserLiquidNoise", type="CLOUDS")
    tex_turb.noise_scale = 0.24
    tex_turb.noise_depth = 3
    disp_empty = bpy.data.objects.new("VFX_GeyserDispCtrl", None)
    col.objects.link(disp_empty)
    disp = g_core.modifiers.new("FluidTurb", "DISPLACE")
    disp.texture = tex_turb
    disp.texture_coords = "OBJECT"
    disp.texture_coords_object = disp_empty
    disp.strength = 0.14
    for p in g_core.data.polygons:
        p.use_smooth = True
    g_core.data.materials.append(mat_tea)
    for c in list(g_core.users_collection):
        c.objects.unlink(g_core)
    col.objects.link(g_core)
    g_core.parent = geyser_root
    vfx["geyser_disp_ctrl"] = disp_empty

    # Organic frothy splash crown at impact point (bottom of jet, displaced soft foam!)
    foam_rings = []
    for i in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.10 + i * 0.032)
        fr = bpy.context.active_object
        fr.name = f"VFX_FoamRing_{i}"
        fr.scale = (1.35, 1.35, 0.48)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        ang_f = i * (math.tau / 4.0)
        fr.location = Vector((math.cos(ang_f) * 0.11, math.sin(ang_f) * 0.11, -0.78 - i * 0.04))
        d_f = fr.modifiers.new("FoamDisp", "DISPLACE")
        d_f.texture = tex_turb
        d_f.strength = 0.06
        for p in fr.data.polygons:
            p.use_smooth = True
        fr.data.materials.append(mat_foam)
        for c in list(fr.users_collection):
            c.objects.unlink(fr)
        col.objects.link(fr)
        fr.parent = geyser_root
        foam_rings.append(fr)
    vfx["geyser_root"] = geyser_root
    vfx["foam_rings"] = foam_rings

    # 3. 54 flying glossy amber tea droplets bursting outward in S5!
    rng = random.Random(777)
    drops = []
    for i in range(54):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.015, 0.042))
        d = bpy.context.active_object
        d.name = f"VFX_SplashDrop_{i}"
        d.scale = (0.78, 0.78, 1.35)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in d.data.polygons:
            p.use_smooth = True
        d.data.materials.append(mat_tea if i % 5 != 0 else mat_foam)
        for c in list(d.users_collection):
            c.objects.unlink(d)
        col.objects.link(d)
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(0.55, 2.55)
        vy_bias = rng.uniform(-0.45, 1.35)
        vz = rng.uniform(0.45, 2.35)
        delay = rng.uniform(0.0, 18.0)
        drops.append((d, math.cos(ang) * spd, math.sin(ang) * spd * 0.65 + vy_bias, vz, delay))
    vfx["drops"] = drops

    # 4. 16 soft steam puffs (rising continuously from pot in S1-S4, erupting in S5, and rising from Speed's dreads in S7!)
    steams = []
    for i in range(16):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.045, 0.095))
        st = bpy.context.active_object
        st.name = f"VFX_Steam_{i}"
        for p in st.data.polygons:
            p.use_smooth = True
        st.data.materials.append(mat_steam)
        for c in list(st.users_collection):
            c.objects.unlink(st)
        col.objects.link(st)
        steams.append((st, rng.uniform(0, 100.0), rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08)))
    vfx["steams"] = steams

    # 5. Glossy tea puddles (one flooding the marble table at Z=0.743, one on floor around drenched Speed at Z=0.004!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.48, depth=0.004, location=(0.0, -0.25, 0.743))
    p_table = bpy.context.active_object
    p_table.name = "VFX_TablePuddle"
    p_table.data.materials.append(mat_tea)
    for c in list(p_table.users_collection):
        c.objects.unlink(p_table)
    col.objects.link(p_table)
    vfx["table_puddle"] = p_table

    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.85, depth=0.004, location=(0.0, 1.55, 0.004))
    p_floor = bpy.context.active_object
    p_floor.name = "VFX_FloorPuddle"
    p_floor.data.materials.append(mat_tea)
    for c in list(p_floor.users_collection):
        c.objects.unlink(p_floor)
    col.objects.link(p_floor)
    vfx["floor_puddle"] = p_floor

    # 6. Nose/face sweat-tea drips for S7 close-up!
    face_drips = []
    for i in range(5):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.009)
        fd = bpy.context.active_object
        fd.name = f"VFX_FaceDrip_{i}"
        fd.scale = (0.75, 0.75, 1.5)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for p in fd.data.polygons:
            p.use_smooth = True
        fd.data.materials.append(mat_drop)
        for c in list(fd.users_collection):
            c.objects.unlink(fd)
        col.objects.link(fd)
        face_drips.append(fd)
    vfx["face_drips"] = face_drips

    return vfx


def find_speed_skin_mat(speed: dict):
    head = speed.get("head")
    if not head:
        return None
    for ch in head.children:
        if ch.type == "MESH" and ch != speed.get("face_shell") and ch.data and ch.data.materials:
            return ch.data.materials[0]
    return None


def load_lipsync_schedule():
    """Optionally load frame-exact lip-sync map from `audio/lipsync.json` if audio mix has been generated."""
    ls_path = PROJECT_DIR / "audio" / "lipsync.json"
    if ls_path.exists():
        try:
            return json.loads(ls_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


def setup_scene(board_mode: bool = True):
    ed.clear_scene()
    if board_mode:
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=20, exposure=0.14, look="AgX - Punchy", motion_blur=False)
    else:
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=18, exposure=0.14, look="AgX - Punchy", motion_blur=False)
        scene = bpy.context.scene
        scene.cycles.adaptive_threshold = 0.045
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.cycles.transmission_bounces = 4
        scene.cycles.transparent_max_bounces = 6
        # Halve VRAM footprint on RTX 4060 8GB (kills PCIe swap & makes 1080p ~4x faster!)
        scene.render.use_simplify = True
        try:
            scene.cycles.texture_limit_render = "1024"
        except Exception:
            pass

    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.34, rot_z_deg=35.0, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.18, bloom_strength=0.34, bloom_size=0.60, chroma_disp=0.002)

    # Append permanent photorealistic Turkish restaurant set!
    append_collection(ed.SETS_DIR / "turkish_restaurant.blend", "Set_TurkishRestaurant")

    # Cinema lighting matching warm upscale Istanbul restaurant + bright garden windows
    ed.add_area_light("Key_HeroWarm", (-1.35, -2.35, 2.75), (0.0, 0.50, 1.10), energy=155, size=1.6, color=(1.0, 0.94, 0.84))
    ed.add_area_light("Fill_CoolDay", (2.55, -1.55, 2.25), (0.0, 0.50, 1.05), energy=68, size=2.2, color=(0.88, 0.94, 1.0))
    ed.add_area_light("Back_WinSun", (0.0, 6.10, 2.65), (0.0, 0.55, 0.95), energy=290, size=5.5, size_y=2.0, color=(1.0, 0.97, 0.90))
    ed.add_area_light("Rim_Gold", (-0.85, 2.25, 2.85), (0.0, 0.65, 1.25), energy=105, size=1.3, color=(1.0, 0.88, 0.66))
    # Dedicated soft fill for S7 floor close-up so drenched Speed's face gleams!
    floor_key = ed.add_area_light("Key_FloorClose", (-0.85, 0.55, 1.45), (0.0, 1.55, 0.45), energy=0.0, size=1.1, color=(1.0, 0.95, 0.88))

    act_col = bpy.data.collections.new("Actors_And_HeroProps")
    bpy.context.scene.collection.children.link(act_col)

    # Load canonical Speed (protagonist!) & Brian (co-star waiter!)
    speed = cc.load_canonical_character("viral_speed", expression="speedSideEye", location=(0.0, 0.72, -0.24), rot_z_deg=0.0, scale=0.30, col_name=act_col.name)
    brian = cc.load_canonical_character("brian", expression="smug", location=(1.25, 1.75, 0.0), rot_z_deg=24.0, scale=0.30, col_name=act_col.name)

    # Live secondary hair motion on BOTH stars!
    speed_hair_mods = cc.enable_hair_motion(speed, wind_amp=0.042, speed=0.22, seed=7)
    brian_hair_mods = cc.enable_hair_motion(brian, wind_amp=0.032, speed=0.18, seed=3)

    # White waiter waist apron on Brian (keeps purple ES varsity jacket 100% iconic!)
    add_waiter_apron_to_brian(brian, act_col)

    # Hero movable props from Sculta!
    speed_chair = sp.load_prop("prop_restaurant_chair", act_col, location=(0.0, 0.78, 0.0), rot_z_deg=0.0, scale=1.02, instance_name="Hero_SpeedChair")
    tray = sp.load_prop("prop_serving_tray", act_col, location=(0.8, 1.3, 1.05), scale=1.02, instance_name="Hero_Tray")
    teapot = sp.load_prop("prop_turkish_teapot", act_col, location=(0.8, 1.3, 1.08), scale=1.08, instance_name="Hero_Teapot")
    teapot_lid = sp.load_prop("prop_turkish_teapot_lid", act_col, location=(0.8, 1.3, 1.46), scale=1.08, instance_name="Hero_TeapotLid")
    brian_glass = sp.load_prop("prop_turkish_teaglass", act_col, location=(0.6, 0.8, 1.0), scale=1.12, instance_name="Hero_BrianTeaGlass")
    teabag = build_teabag_prop(act_col)
    vfx = build_vfx_pool(act_col)

    cam = ed.create_camera("Cam_Main", (0.08, -2.35, 1.36), (0.0, 0.65, 1.12), lens=36.0, dof_fstop=3.8, dof_dist=2.95)

    return {
        "speed": speed,
        "brian": brian,
        "speed_hair_mods": speed_hair_mods,
        "brian_hair_mods": brian_hair_mods,
        "speed_skin_mat": find_speed_skin_mat(speed),
        "chair": speed_chair,
        "tray": tray,
        "teapot": teapot,
        "lid": teapot_lid,
        "brian_glass": brian_glass,
        "teabag": teabag,
        "vfx": vfx,
        "cam": cam,
        "comp": comp,
        "floor_key": floor_key,
        "lipsync": load_lipsync_schedule(),
    }


def aim_camera(cam, loc, target, lens=36.0, dof_fstop=3.6, roll_deg=0.0):
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    q = direction.to_track_quat("-Z", "Y")
    if abs(roll_deg) > 1e-4:
        q = q @ Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam.rotation_euler = q.to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = dof_fstop
    cam.data.dof.focus_distance = max(0.35, direction.length)


def set_hair_amp(mods, amp: float):
    for i, m in enumerate(mods):
        m.height = amp * (2.85 if i % 2 == 0 else 1.55)


def set_wet_skin(mat, wet: float):
    if not mat or not mat.use_nodes:
        return
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    bsdf.inputs["Roughness"].default_value = lerp(0.44, 0.13, wet)
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = lerp(0.0, 0.95, wet)
        bsdf.inputs["Coat Roughness"].default_value = 0.04


def pose_seated_base(char, head_rot=(0, 0, 0), lean_rot=(0, 0, 0), l_sh=(-36, 0, 12), r_sh=(-36, 0, -12), l_fo=(-42, 0, 0), r_fo=(-42, 0, 0)):
    cc.pose_joint(char, "lean", lean_rot)
    cc.pose_joint(char, "upper", (0, 0, 0))
    cc.pose_joint(char, "head", head_rot)
    cc.pose_joint(char, "hip_L", (-86, 0, 4))
    cc.pose_joint(char, "hip_R", (-86, 0, -4))
    cc.pose_joint(char, "knee_L", (84, 0, 0))
    cc.pose_joint(char, "knee_R", (84, 0, 0))
    cc.pose_joint(char, "ankle_L", (0, 0, 0))
    cc.pose_joint(char, "ankle_R", (0, 0, 0))
    cc.pose_joint(char, "shoulder_L", l_sh)
    cc.pose_joint(char, "shoulder_R", r_sh)
    cc.pose_joint(char, "fore_L", l_fo)
    cc.pose_joint(char, "fore_R", r_fo)


def pose_standing_walk(char, phase: float, amp: float = 1.0, lean_rot=(0, 0, 0), head_rot=(0, 0, 0), hold_tray: bool = False):
    s = math.sin(phase)
    cc.pose_joint(char, "lean", lean_rot)
    cc.pose_joint(char, "upper", (0, 0, s * 3.0 * amp))
    cc.pose_joint(char, "head", head_rot)
    cc.pose_joint(char, "hip_L", (s * 24.0 * amp, 0, 0))
    cc.pose_joint(char, "hip_R", (-s * 24.0 * amp, 0, 0))
    cc.pose_joint(char, "knee_L", (max(0.0, -s) * 28.0 * amp, 0, 0))
    cc.pose_joint(char, "knee_R", (max(0.0, s) * 28.0 * amp, 0, 0))
    cc.pose_joint(char, "ankle_L", (0, 0, 0))
    cc.pose_joint(char, "ankle_R", (0, 0, 0))
    if hold_tray:
        # Both arms forward carrying waiter serving tray cleanly!
        cc.pose_joint(char, "shoulder_L", (-52, 0, -14))
        cc.pose_joint(char, "fore_L", (-42, 0, 0))
        cc.pose_joint(char, "shoulder_R", (-56, 0, 14))
        cc.pose_joint(char, "fore_R", (-46, 0, 0))
    else:
        cc.pose_joint(char, "shoulder_L", (-s * 18.0 * amp, 0, 8))
        cc.pose_joint(char, "shoulder_R", (s * 18.0 * amp, 0, -8))
        cc.pose_joint(char, "fore_L", (-14, 0, 0))
        cc.pose_joint(char, "fore_R", (-14, 0, 0))


def fast_set_canonical_face(char: dict, expr: str):
    """Fast face swap that ONLY updates tex.image when expr actually changes — avoids Cycles shader re-sync!"""
    if char.get("_last_face_expr") == expr:
        return
    mat = char.get("face_mat")
    img_path = cc.FACES_CANONICAL_DIR / f"face_{expr}.png"
    if not img_path.exists():
        return
    if mat and mat.use_nodes and char.get("_last_face_expr") is not None:
        tex = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.name != "FaceEmitTex"), None)
        if tex:
            tex.image = bpy.data.images.load(str(img_path), check_existing=True)
            char["_last_face_expr"] = expr
            return
    cc.set_canonical_face(char, expr)
    char["_last_face_expr"] = expr


def fast_set_voice_face(char: dict, base_expr: str, syllable: str):
    suffix = {"closed": "", "E": "_talkE", "A": "_talkA", "O": "_talkO", "shout": "_talkShout", "blink": "_blink"}.get(syllable, "")
    cand = f"{base_expr}{suffix}"
    if (cc.FACES_CANONICAL_DIR / f"face_{cand}.png").exists():
        fast_set_canonical_face(char, cand)
    else:
        fast_set_canonical_face(char, base_expr)


def talk_syllable_default(f: int, start_f: int, end_f: int, pattern="AEAOE"):
    if f < start_f or f > end_f:
        return "closed"
    idx = ((f - start_f) // 3) % len(pattern)
    ch = pattern[idx]
    return {"A": "A", "E": "E", "O": "O", "S": "shout"}.get(ch, "E")


def update_scene_for_frame(f: int, st: dict):
    bpy.context.scene.frame_set(f)
    speed = st["speed"]
    brian = st["brian"]
    chair = st["chair"]
    tray = st["tray"]
    teapot = st["teapot"]
    lid = st["lid"]
    brian_glass = st["brian_glass"]
    teabag = st["teabag"]
    vfx = st["vfx"]
    cam = st["cam"]
    comp = st["comp"]
    ls = st["lipsync"]

    # Default resets per frame
    comp["lens"].inputs["Dispersion"].default_value = 0.0025
    st["floor_key"].data.energy = 0.0
    set_wet_skin(st["speed_skin_mat"], 0.0)
    set_hair_amp(st["speed_hair_mods"], 0.036)
    set_hair_amp(st["brian_hair_mods"], 0.024)

    set_tree_hide(vfx["drip"], True)
    set_tree_hide(vfx["geyser_root"], True)
    for d, *_ in vfx["drops"]:
        set_tree_hide(d, True)
    for fd in vfx["face_drips"]:
        set_tree_hide(fd, True)
    set_tree_hide(vfx["table_puddle"], True)
    set_tree_hide(vfx["floor_puddle"], True)
    set_tree_hide(brian_glass, True)
    set_tree_hide(teabag, True)
    set_tree_hide(tray, False)
    set_tree_hide(teapot, False)
    set_tree_hide(lid, False)

    teapot.scale = (1.08, 1.08, 1.08)
    lid.scale = (1.08, 1.08, 1.08)
    chair.location = Vector((0.0, 0.78, 0.0))
    chair.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    def get_syl(who, fallback_start, fallback_end, pat="AEAOE"):
        if ls and who in ls and str(f) in ls[who]:
            return ls[who][str(f)]
        return talk_syllable_default(f, fallback_start, fallback_end, pat)

    # Helper to attach lid on top of teapot cleanly in teapot local frame
    def snap_lid_to_pot():
        bpy.context.view_layer.update()
        mat_w = teapot.matrix_world
        lid.location = mat_w @ Vector((0.0, 0.0, 0.350))
        lid.rotation_euler = teapot.rotation_euler.copy()

    # Helper to animate gentle rising steam puffs from any world point
    def place_steam(origin: Vector, count: int = 8, spread: float = 0.06, rise_h: float = 0.45, scale_mult: float = 1.0):
        for i, (puff, seed_ofs, ox, oy) in enumerate(vfx["steams"]):
            if i >= count:
                set_tree_hide(puff, True)
                continue
            set_tree_hide(puff, False)
            cyc = ((f * 0.042 + seed_ofs) % 1.0)
            px = origin.x + ox * (1.0 + cyc * 1.8) + math.sin(f * 0.14 + i) * spread
            py = origin.y + oy * (1.0 + cyc * 1.8)
            pz = origin.z + cyc * rise_h
            sc = scale_mult * (0.45 + 1.15 * math.sin(cyc * math.pi))
            puff.location = Vector((px, py, pz))
            puff.scale = (sc, sc, sc)

    # =========================================================================
    # SHOT 1 (F1..66): FAITHFUL SETUP — Speed sits suspicious, Brian walks in!
    # =========================================================================
    if f <= 66:
        t = (f - 1) / 65.0
        t_walk = smoothstep(min(1.0, (f - 1) / 56.0))
        breath = math.sin(f * 0.16) * 1.4

        # Speed seated behind round marble table, glaring suspiciously up-right (+X) toward approaching Brian!
        speed["world"].location = Vector((0.0, 0.72, -0.24))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(6.0)), "XYZ")
        head_yaw = lerp(6.0, 36.0, smoothstep(max(0.0, (f - 14) / 38.0)))
        head_pitch = lerp(-2.0, 12.0, smoothstep(max(0.0, (f - 14) / 38.0)))
        pose_seated_base(
            speed,
            head_rot=(head_pitch, 0.0, head_yaw),
            lean_rot=(2.0 + breath, 0.0, 0.0),
            l_sh=(-42, 0, 14), r_sh=(-44, 0, -14),
            l_fo=(-36, 0, 0), r_fo=(-38, 0, 0),
        )
        fast_set_canonical_face(speed, "speedSideEye_blink" if f in (30, 31) else "speedSideEye")

        # Brian walks up from right (+X) FACING LEFT (-X, negative rot_z!) straight toward Speed carrying the steaming teapot!
        bx = lerp(1.38, 0.72, t_walk)
        by = lerp(1.85, 1.05, t_walk)
        bz = abs(math.sin(t_walk * math.pi * 4.0)) * 0.025 * (1.0 - smoothstep(max(0.0, (f - 50) / 10.0)))
        brian["world"].location = Vector((bx, by, bz))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(-58.0, -36.0, t_walk))), "XYZ")
        walk_amp = 1.0 - smoothstep(max(0.0, (f - 48) / 10.0))
        pose_standing_walk(
            brian, phase=t_walk * math.pi * 4.0, amp=walk_amp,
            lean_rot=(2.0, 0.0, 0.0), head_rot=(-6.0, 0.0, -14.0), hold_tray=True
        )
        # Hold tray at chest/waist height directly in front of Brian toward Speed so Brian's smug face stays 100% clear!
        cc.pose_joint(brian, "shoulder_L", (-36, 0, -14))
        cc.pose_joint(brian, "fore_L", (-38, 0, 0))
        cc.pose_joint(brian, "shoulder_R", (-40, 0, 14))
        cc.pose_joint(brian, "fore_R", (-40, 0, 0))
        syl_b = get_syl("brian", 22, 58, "OAEAOE")
        fast_set_voice_face(brian, base_expr="smug", syllable=syl_b)

        # Anchor tray & steaming teapot cleanly onto Brian's hands (naturally pointing toward Speed!)
        hand_l = cc.get_hand_world_pos(brian, "L")
        hand_r = cc.get_hand_world_pos(brian, "R")
        tray_pos = (hand_l + hand_r) * 0.5 + Vector((0.0, -0.02, 0.02))
        tray.location = tray_pos
        tray.rotation_euler = Euler((0.0, 0.0, math.radians(-36.0)), "XYZ")
        teapot.location = tray_pos + Vector((0.0, 0.0, 0.015))
        teapot.rotation_euler = Euler((0.0, 0.0, math.radians(-145.0)), "XYZ")
        snap_lid_to_pot()
        place_steam(teapot.location + Vector((-0.08, -0.06, 0.34)), count=9, spread=0.05, rise_h=0.42, scale_mult=0.9)

        # Camera: faithful medium-wide front shot matching the real Speed clip, gentle push-in
        cam_loc = lerp_vec((0.12, -2.42, 1.38), (0.08, -2.14, 1.36), smoothstep(t))
        cam_tgt = lerp_vec((0.16, 0.72, 1.12), (0.16, 0.72, 1.14), smoothstep(t))
        aim_camera(cam, cam_loc, cam_tgt, lens=35.0, dof_fstop=3.8)

    # =========================================================================
    # SHOT 2 (F67..111): FAKE TRIP -> SPEED CATCHES THE POT MID-AIR!
    # =========================================================================
    elif f <= 111:
        # Sub-beats:
        # F67..86: Brian fakes a dramatic stumble TOWARD Speed (-X), tipping tray & launching pot toward Speed!
        # F87..96: Speed snaps his right arm UP with lightning speed & CATCHES the pot mid-air!
        # F97..111: Hold heroic catch pose, Speed smirking `speedCrazyGrin`, Brian facing Speed stunned `surprised`!
        t_trip = smoothstep((f - 67) / 18.0)
        t_catch = smoothstep((f - 82) / 11.0)
        t_hold = smoothstep((f - 93) / 18.0)

        # Brian fakes a dramatic stumble TOWARD Speed (-X) while keeping clean 25cm clearance so Speed's face is NEVER blocked!
        brian["world"].location = Vector((lerp(0.74, 0.72, t_trip), lerp(1.06, 1.00, t_trip), 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(-36.0, -40.0, t_trip))), "XYZ")
        b_lean = lerp(3.0, 15.0, t_trip) - lerp(0.0, 10.0, t_hold)
        pose_standing_walk(
            brian, phase=0.0, amp=0.0,
            lean_rot=(b_lean, 0.0, 0.0),
            head_rot=(-6.0, 0.0, -14.0),
            hold_tray=False,
        )
        cc.pose_joint(brian, "shoulder_L", (lerp(-40, -68, t_trip), 0, -14))
        cc.pose_joint(brian, "fore_L", (-26, 0, 0))
        cc.pose_joint(brian, "shoulder_R", (lerp(-44, -74, t_trip), 0, 14))
        cc.pose_joint(brian, "fore_R", (-24, 0, 0))
        fast_set_canonical_face(brian, "playful" if f < 93 else "surprised")

        # Tray tips dramatically forward toward Speed in Brian's hands (stays clear of Speed's face!)
        hand_bl = cc.get_hand_world_pos(brian, "L")
        hand_br = cc.get_hand_world_pos(brian, "R")
        tray.location = (hand_bl + hand_br) * 0.5 + Vector((0.0, -0.02, 0.02))
        tray.rotation_euler = Euler((math.radians(lerp(5, 34, t_trip)), math.radians(lerp(0, -34, t_trip)), math.radians(-40)), "XYZ")

        # Speed stays rock-solid in chair, glancing right toward Brian then whips RIGHT arm up to catch the airborne pot!
        speed["world"].location = Vector((0.0, 0.72, -0.24))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(6.0, 14.0, t_catch))), "XYZ")
        r_sh_x = lerp(-44.0, -118.0, t_catch)
        r_sh_z = lerp(-14.0, -16.0, t_catch)
        r_fo_x = lerp(-38.0, -22.0, t_catch)
        pose_seated_base(
            speed,
            head_rot=(lerp(12.0, 6.0, t_catch), 0.0, lerp(36.0, 18.0, t_catch)),
            lean_rot=(lerp(2.0, -6.0, t_catch), 0.0, 0.0),
            l_sh=(-46, 0, 18), r_sh=(r_sh_x, 0, r_sh_z),
            l_fo=(-40, 0, 0), r_fo=(r_fo_x, 0, 0),
        )
        fast_set_canonical_face(speed, "speedSideEye" if f < 91 else "speedCrazyGrin")
        if 90 <= f <= 100:
            set_hair_amp(st["speed_hair_mods"], 0.072)

        # Teapot arc: launches cleanly from Brian's tipped tray -> flies over Speed -> caught cleanly in Speed's raised hand at F92!
        hand_sp_r = cc.get_hand_world_pos(speed, "R")
        if f < 92:
            u = (f - 67) / 25.0
            p0 = Vector((0.46, 0.80, 1.00))
            p1 = hand_sp_r + Vector((0.02, -0.04, -0.10))
            arc_z = math.sin(u * math.pi) * 0.44
            arc_y = -math.sin(u * math.pi) * 0.34  # swings forward toward camera so pot is 100% clear of Speed's head!
            teapot.location = Vector(lerp_vec(p0, p1, smoothstep(u))) + Vector((0.0, arc_y, arc_z))
            teapot.rotation_euler = Euler((math.radians(lerp(0, 32, u)), math.radians(lerp(0, -26, u)), math.radians(-135)), "XYZ")
        else:
            # Impact jolt at F92-96 when Speed snatches it!
            jolt = math.sin((f - 92) * 1.4) * math.exp(-(f - 92) * 0.35) * 0.035
            teapot.location = hand_sp_r + Vector((0.04, -0.04, -0.10 + jolt))
            teapot.rotation_euler = Euler((math.radians(6.0), math.radians(-4.0), math.radians(-10.0)), "XYZ")
            if f <= 96:
                comp["lens"].inputs["Dispersion"].default_value = 0.012
        snap_lid_to_pot()
        place_steam(teapot.location + Vector((0.08, 0.0, 0.34)), count=9, spread=0.06, rise_h=0.40, scale_mult=0.95)

        # Dynamic camera tracking the catch + micro-shake on F92 catch impact (wide enough to show full pot & Brian reacting!)
        shake = Vector((0, 0, 0))
        if f >= 92:
            sh_amp = 0.035 * math.exp(-(f - 92) / 5.5)
            shake = Vector((math.sin(f * 3.1) * sh_amp, 0.0, math.cos(f * 4.3) * sh_amp))
        t_cam = smoothstep((f - 67) / 44.0)
        cam_loc = Vector(lerp_vec((0.08, -2.14, 1.36), (-0.28, -1.96, 1.38), t_cam)) + shake
        cam_tgt = Vector(lerp_vec((0.16, 0.72, 1.14), (0.04, 0.72, 1.24), t_cam))
        aim_camera(cam, cam_loc, cam_tgt, lens=34.0, dof_fstop=3.4)

    # =========================================================================
    # SHOT 3 (F112..246): "HAHA! NAH BRO! YOU CAN'T PRANK ME TWICE! IT'S EMPTY!"
    # =========================================================================
    elif f <= 246:
        t = (f - 112) / 134.0
        # Sub-beat A (F112..196): Speed mocks Brian shaking the pot ("Haha! Nah bro! You can't prank me twice!")
        # Sub-beat B (F197..246): Speed proudly hoists & FLIPS the teapot upside down right above his head ("It's EMPTY!")
        t_flip = smoothstep((f - 196) / 28.0)

        # Brian stands on the right FACING LEFT (-44 deg) directly toward Speed, watching nervously then smirking!
        brian["world"].location = Vector((0.78, 1.12, 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-44.0)), "XYZ")
        pose_standing_walk(brian, phase=0.0, amp=0.0, lean_rot=(0.0, 0.0, 0.0), head_rot=(-4.0, 0.0, -16.0), hold_tray=False)
        cc.pose_joint(brian, "shoulder_L", (-24, 0, 12))
        cc.pose_joint(brian, "fore_L", (-28, 0, 0))
        cc.pose_joint(brian, "shoulder_R", (-28, 0, -10))
        cc.pose_joint(brian, "fore_R", (-32, 0, 0))
        fast_set_canonical_face(brian, "worried" if f < 216 else "smug")
        hand_bl = cc.get_hand_world_pos(brian, "L")
        tray.location = hand_bl + Vector((-0.02, -0.02, -0.05))
        tray.rotation_euler = Euler((math.radians(78), 0.0, math.radians(-44)), "XYZ")

        # Speed seated, turns right (+12 deg) bragging to Brian, then faces camera (0 deg) flipping pot over own head!
        speed["world"].location = Vector((0.0, 0.72, -0.24))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(lerp(12.0, 0.0, t_flip))), "XYZ")

        shake_wobble = math.sin((f - 112) * 0.65) * 10.0 * (1.0 - t_flip)
        r_sh_x = lerp(-102.0 + shake_wobble, -168.0, t_flip)
        r_sh_z = lerp(-12.0, 14.0, t_flip)
        r_fo_x = lerp(-32.0, -14.0, t_flip)
        l_sh_x = lerp(-56.0, -48.0, t_flip)
        l_fo_x = lerp(-44.0, -32.0, t_flip)

        pose_seated_base(
            speed,
            head_rot=(lerp(4.0, 10.0, t_flip), 0.0, lerp(18.0, 0.0, t_flip)),
            lean_rot=(lerp(-4.0, -2.0, t_flip), 0.0, 0.0),
            l_sh=(l_sh_x, 0, 18), r_sh=(r_sh_x, 0, r_sh_z),
            l_fo=(l_fo_x, 0, 0), r_fo=(r_fo_x, 0, 0),
        )
        # Speed talking smugly with real audio-driven lip-sync, then holds iconic `speedLaughHold` after "It's EMPTY!"
        if f < 232:
            syl_s = get_syl("speed", 114, 230, "AEOAEAOE")
            fast_set_voice_face(speed, base_expr="speedCrazyGrin", syllable=syl_s)
        else:
            fast_set_canonical_face(speed, "speedLaughHold")

        hand_sp_r = cc.get_hand_world_pos(speed, "R")
        pot_hand_pos = hand_sp_r + Vector((0.06, -0.02, -0.08))
        pot_over_head = Vector((-0.02, 0.66, 2.04))
        teapot.location = Vector(lerp_vec(pot_hand_pos, pot_over_head, t_flip))
        teapot.rotation_euler = Euler((math.radians(lerp(8, 0, t_flip)), math.radians(lerp(-8, 178, t_flip)), math.radians(-10)), "XYZ")
        snap_lid_to_pot()
        place_steam(teapot.location + Vector((0.0, -0.04, 0.16 if t_flip < 0.5 else -0.34)), count=7, spread=0.05, rise_h=0.28, scale_mult=0.75)

        cam_loc = lerp_vec((-0.26, -1.56, 1.38), (0.04, -1.48, 1.46), smoothstep(t))
        cam_tgt = lerp_vec((0.04, 0.72, 1.30), (0.0, 0.70, 1.48), smoothstep(t))
        aim_camera(cam, cam_loc, cam_tgt, lens=42.0, dof_fstop=2.8)

    # =========================================================================
    # SHOT 4 (F247..282): SILENCE BEAT — SINGLE TEA DRIP + PRESSURE RUMBLE!
    # =========================================================================
    elif f <= 282:
        t = (f - 247) / 35.0
        # Brian frozen in background FACING LEFT (-44 deg) toward Speed
        brian["world"].location = Vector((0.80, 1.20, 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-44.0)), "XYZ")
        pose_standing_walk(brian, phase=0.0, amp=0.0, head_rot=(-4.0, 0.0, -14.0), hold_tray=False)
        fast_set_canonical_face(brian, "smug")
        set_tree_hide(tray, True)

        # Speed still holding pot upside down above head — grin freezes into SURPRISED when drip hits nose at F262!
        speed["world"].location = Vector((0.0, 0.72, -0.24))
        speed["world"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        look_up = lerp(8.0, 22.0, smoothstep((f - 260) / 12.0))
        pose_seated_base(
            speed,
            head_rot=(look_up, 0.0, 0.0),
            lean_rot=(-2.0, 0.0, 0.0),
            l_sh=(-48, 0, 18), r_sh=(-168, 0, 14),
            l_fo=(-32, 0, 0), r_fo=(-14, 0, 0),
        )
        fast_set_canonical_face(speed, "speedLaughHold" if f < 261 else ("surprised" if f < 274 else "sweatPanic"))

        vib = 0.0
        swell = 1.0
        if f >= 266:
            u_p = (f - 266) / 16.0
            vib = 0.018 * u_p
            swell = 1.0 + 0.22 * ease_in(u_p)
            set_hair_amp(st["speed_hair_mods"], 0.036 + 0.04 * u_p)
        pot_base = Vector((-0.02, 0.66, 2.04))
        teapot.location = pot_base + Vector((math.sin(f * 7.5) * vib, math.cos(f * 6.2) * vib, 0.0))
        teapot.rotation_euler = Euler((0.0, math.radians(178.0), math.radians(-10.0)), "XYZ")
        teapot.scale = (1.08 * swell, 1.08 * swell, 1.08 * (1.0 - 0.06 * (swell - 1.0)))
        snap_lid_to_pot()

        # Single shiny amber tea drop falls from lid lip (Z=1.66) -> lands right on Speed's nose (Z=1.32) at F262!
        if 250 <= f <= 267:
            set_tree_hide(vfx["drip"], False)
            if f <= 262:
                u_d = ease_in((f - 250) / 12.0)
                dz = lerp(1.66, 1.32, u_d)
                vfx["drip"].location = Vector((0.0, 0.56, dz))
                vfx["drip"].scale = (1.0, 1.0, 1.50)
            else:
                u_sp = (f - 262) / 5.0
                vfx["drip"].location = Vector((0.0, 0.555, 1.31 - u_sp * 0.02))
                vfx["drip"].scale = (1.50 + u_sp * 0.5, 0.4, 0.55)

        place_steam(Vector((0.0, 0.64, 1.66)), count=6 if f < 267 else 12, spread=0.07, rise_h=0.22, scale_mult=0.75 if f < 267 else 1.25)

        cam_loc = lerp_vec((0.03, -1.34, 1.48), (0.0, -1.24, 1.48), smoothstep(t))
        cam_tgt = lerp_vec((0.0, 0.68, 1.50), (0.0, 0.68, 1.52), smoothstep(t))
        aim_camera(cam, cam_loc, cam_tgt, lens=46.0, dof_fstop=2.6)

    # =========================================================================
    # SHOT 5 (F283..372): ESCALATION — BOILING TEA FIRE-HYDRANT BLAST! (3.00 s)
    # =========================================================================
    elif f <= 372:
        t = (f - 283) / 89.0
        t_blast = smoothstep((f - 283) / 16.0)
        t_fly = smoothstep((f - 296) / 42.0)
        t_land = smoothstep((f - 336) / 20.0)

        if f <= 293:
            comp["lens"].inputs["Dispersion"].default_value = lerp(0.030, 0.004, (f - 283) / 10.0)

        brian["world"].location = Vector((1.05, 1.15, 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-48.0)), "XYZ")
        pose_standing_walk(brian, phase=0.0, amp=0.0, lean_rot=(-4.0, 0.0, 0.0), head_rot=(-4.0, 0.0, -18.0), hold_tray=False)
        cc.pose_joint(brian, "shoulder_L", (-30, 0, 18))
        cc.pose_joint(brian, "shoulder_R", (-34, 0, -18))
        fast_set_canonical_face(brian, "laugh" if f < 345 else "smug")
        set_tree_hide(tray, True)

        set_wet_skin(st["speed_skin_mat"], smoothstep((f - 284) / 10.0))
        set_hair_amp(st["speed_hair_mods"], 0.11 if f < 345 else 0.055)

        sp_y = lerp(0.72, 1.62, ease_out(t_fly))
        sp_z = lerp(-0.24, 0.28, math.sin(t_fly * math.pi)) + lerp(0.0, -0.10, t_land)
        if f >= 338:
            sp_z = lerp(0.18, 0.14, t_land)
        sp_pitch = lerp(0.0, -78.0, ease_out(t_fly))
        speed["world"].location = Vector((0.0, sp_y, sp_z))
        speed["world"].rotation_euler = Euler((math.radians(sp_pitch), 0.0, math.radians(math.sin(f * 0.4) * 6.0)), "XYZ")

        flail = math.sin((f - 283) * 1.15) * 32.0
        pose_seated_base(
            speed,
            head_rot=(22.0, math.sin(f * 0.9) * 14.0, 0.0),
            lean_rot=(-12.0, 0.0, 0.0),
            l_sh=(-135.0 + flail, 0, 32), r_sh=(-142.0 - flail, 0, -32),
            l_fo=(-25, 0, 0), r_fo=(-25, 0, 0),
        )
        cc.pose_joint(speed, "hip_L", (-70 + flail * 0.6, 0, 12))
        cc.pose_joint(speed, "hip_R", (-70 - flail * 0.6, 0, -12))
        cc.pose_joint(speed, "knee_L", (55, 0, 0))
        cc.pose_joint(speed, "knee_R", (45, 0, 0))

        syl_scream = get_syl("speed", 288, 368, "SASAAS")
        fast_set_canonical_face(speed, "speedBark" if syl_scream in ("A", "shout") else "terror")

        ch_fall = smoothstep((f - 294) / 30.0)
        chair.location = Vector((0.0, lerp(0.78, 1.18, ch_fall), lerp(0.0, 0.24, ch_fall)))
        chair.rotation_euler = Euler((math.radians(lerp(0.0, -86.0, ch_fall)), 0.0, math.radians(lerp(0.0, 14.0, ch_fall))), "XYZ")

        if f < 318:
            pot_recoil = Vector((0.0, lerp(0.66, 0.90, t_fly), lerp(2.00, 2.26, t_blast) + math.sin(f * 2.5) * 0.03))
            teapot.location = pot_recoil
            teapot.rotation_euler = Euler((math.radians(lerp(0, -24, t_fly)), math.radians(176.0), 0.0), "XYZ")
        else:
            u_drop = smoothstep((f - 318) / 20.0)
            teapot.location = Vector((lerp(0.0, -0.58, u_drop), lerp(0.90, 1.35, u_drop), lerp(2.24, 0.14, ease_in(u_drop))))
            teapot.rotation_euler = Euler((math.radians(82), math.radians(lerp(176, 40, u_drop)), math.radians(35)), "XYZ")

        u_lid = min(1.0, (f - 283) / 30.0)
        lid.location = Vector((lerp(0.0, -1.65, u_lid), lerp(0.66, -0.35, u_lid), lerp(1.66, 0.05, u_lid) + math.sin(u_lid * math.pi) * 0.45))
        lid.rotation_euler = Euler((u_lid * 14.0, u_lid * 18.0, u_lid * 9.0), "XYZ")

        if f <= 322:
            set_tree_hide(vfx["geyser_root"], False)
            g_scale_len = lerp(0.38, 1.35, t_blast) * (1.0 - smoothstep(max(0.0, (f - 314) / 8.0)))
            g_wobble = 1.0 + 0.14 * math.sin(f * 2.6)
            vfx["geyser_root"].location = teapot.location + Vector((0.0, 0.0, -0.30))
            vfx["geyser_root"].rotation_euler = Euler((math.radians(lerp(0, 24, t_fly)), 0.0, 0.0), "XYZ")
            vfx["geyser_root"].scale = (g_wobble, g_wobble, max(0.05, g_scale_len))
            vfx["geyser_disp_ctrl"].location = Vector((0.0, 0.0, -f * 0.22))
            for idx_r, fr in enumerate(vfx["foam_rings"]):
                fr.rotation_euler = Euler((0.0, 0.0, f * 0.45 + idx_r), "XYZ")

        for d, vx, vy, vz, delay in vfx["drops"]:
            dt = (f - 283 - delay) / 30.0
            if dt < 0.0 or dt > 1.85:
                set_tree_hide(d, True)
                continue
            set_tree_hide(d, False)
            px = 0.0 + vx * dt
            py = 0.68 + vy * dt
            pz = max(0.02, 1.48 + vz * dt - 4.9 * dt * dt)
            d.location = Vector((px, py, pz))

        place_steam(Vector((0.0, lerp(0.75, 1.45, t_fly), 1.05)), count=16, spread=0.38, rise_h=1.15, scale_mult=2.2)

        p_grow = smoothstep((f - 290) / 28.0)
        set_tree_hide(vfx["table_puddle"], False)
        vfx["table_puddle"].scale = (max(0.05, p_grow), max(0.05, p_grow), 1.0)
        if f >= 302:
            pf_grow = smoothstep((f - 302) / 30.0)
            set_tree_hide(vfx["floor_puddle"], False)
            vfx["floor_puddle"].scale = (max(0.05, pf_grow), max(0.05, pf_grow), 1.0)

        sh_amp = 0.085 * math.exp(-(f - 283) / 16.0)
        shake = Vector((math.sin(f * 3.7) * sh_amp, 0.0, math.cos(f * 5.1) * sh_amp))
        cam_loc = Vector(lerp_vec((-0.32, -2.28, 1.46), (-0.52, -1.68, 1.42), smoothstep(t))) + shake
        cam_tgt = Vector(lerp_vec((0.05, 0.82, 1.25), (0.02, 1.38, 0.72), smoothstep(t)))
        aim_camera(cam, cam_loc, cam_tgt, lens=32.0, dof_fstop=4.2, roll_deg=math.sin(f * 1.9) * 3.2 * math.exp(-(f - 283) / 18.0))

    # =========================================================================
    # SHOT 6 (F373..430): BRIAN'S DRY PUNCHLINE — "Oops... wrong pot." (1.93 s)
    # =========================================================================
    elif f <= 430:
        t = (f - 373) / 57.0
        set_tree_hide(tray, True)
        set_tree_hide(vfx["table_puddle"], False)
        set_tree_hide(vfx["floor_puddle"], False)
        vfx["table_puddle"].scale = (1.0, 1.0, 1.0)
        vfx["floor_puddle"].scale = (1.0, 1.0, 1.0)

        speed["world"].location = Vector((-0.55, 1.75, 0.14))
        speed["world"].rotation_euler = Euler((math.radians(-78), 0.0, math.radians(-18)), "XYZ")
        set_wet_skin(st["speed_skin_mat"], 1.0)
        fast_set_canonical_face(speed, "knockedOut")

        chair.location = Vector((-0.10, 1.25, 0.24))
        chair.rotation_euler = Euler((math.radians(-86), 0.0, math.radians(14)), "XYZ")
        teapot.location = Vector((-0.65, 1.35, 0.14))
        teapot.rotation_euler = Euler((math.radians(82), math.radians(40), math.radians(35)), "XYZ")
        set_tree_hide(lid, True)

        brian["world"].location = Vector((0.88, 0.68, 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(8.0)), "XYZ")
        t_sip = math.sin(smoothstep(min(1.0, (f - 373) / 16.0)) * math.pi)
        pose_standing_walk(
            brian, phase=0.0, amp=0.0,
            lean_rot=(0.0, 0.0, 0.0),
            head_rot=(lerp(-4.0, 6.0, t_sip), 0.0, -6.0),
            hold_tray=False,
        )
        cc.pose_joint(brian, "shoulder_L", (-14, 0, 10))
        cc.pose_joint(brian, "fore_L", (-18, 0, 0))
        cc.pose_joint(brian, "shoulder_R", (lerp(-52.0, -78.0, t_sip), 0, lerp(24.0, 32.0, t_sip)))
        cc.pose_joint(brian, "fore_R", (lerp(-42.0, -64.0, t_sip), 0, 0))

        syl_b = get_syl("brian", 384, 428, "OAEAO")
        fast_set_voice_face(brian, base_expr="smug", syllable=syl_b)

        set_tree_hide(brian_glass, False)
        hand_br = cc.get_hand_world_pos(brian, "R")
        brian_glass.location = hand_br + Vector((0.02, -0.04, 0.01))
        brian_glass.rotation_euler = Euler((math.radians(lerp(0.0, -24.0, t_sip)), 0.0, 0.0), "XYZ")
        place_steam(brian_glass.location + Vector((0.0, 0.0, 0.12)), count=4, spread=0.02, rise_h=0.18, scale_mult=0.45)

        cam_loc = lerp_vec((0.88, -1.18, 1.38), (0.85, -1.06, 1.38), smoothstep(t))
        cam_tgt = (0.84, 0.68, 1.24)
        aim_camera(cam, cam_loc, cam_tgt, lens=44.0, dof_fstop=3.0)

    # =========================================================================
    # SHOT 7 (F431..490): HELD FINALE CLOSE-UP (2.00 s) — DRENCHED SPEED + TEABAG!
    # =========================================================================
    else:
        t = (f - 431) / 59.0
        st["floor_key"].data.energy = 95.0
        set_tree_hide(tray, True)
        set_tree_hide(lid, True)
        set_tree_hide(vfx["table_puddle"], False)
        set_tree_hide(vfx["floor_puddle"], False)
        vfx["table_puddle"].scale = (1.0, 1.0, 1.0)
        vfx["floor_puddle"].scale = (1.15, 1.15, 1.0)

        brian["world"].location = Vector((0.72, 2.55, 0.0))
        brian["world"].rotation_euler = Euler((0.0, 0.0, math.radians(-14.0)), "XYZ")
        pose_standing_walk(brian, phase=0.0, amp=0.0, hold_tray=False)
        cc.pose_joint(brian, "shoulder_R", (-46, 0, -18))
        cc.pose_joint(brian, "fore_R", (-52, 0, 0))
        fast_set_canonical_face(brian, "smug")
        set_tree_hide(brian_glass, False)
        brian_glass.location = cc.get_hand_world_pos(brian, "R") + Vector((-0.02, -0.02, 0.01))
        brian_glass.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

        chair.location = Vector((-0.78, 1.95, 0.24))
        chair.rotation_euler = Euler((math.radians(-86), 0.0, math.radians(32)), "XYZ")
        teapot.location = Vector((0.46, 1.42, 0.14))
        teapot.rotation_euler = Euler((math.radians(82), math.radians(25), math.radians(-42)), "XYZ")

        # Speed sitting slumped in the floor puddle facing straight into camera, trembling -> "ARF! ARF! BRO!"
        rage_tremble = math.sin(f * 2.6) * (1.8 if f < 444 else 3.6)
        speed["world"].location = Vector((0.0, 1.50, -0.58))
        speed["world"].rotation_euler = Euler((0.0, 0.0, math.radians(rage_tremble * 0.45)), "XYZ")
        set_wet_skin(st["speed_skin_mat"], 1.0)
        set_hair_amp(st["speed_hair_mods"], 0.048 if f < 444 else 0.088)

        pose_seated_base(
            speed,
            head_rot=(-4.0 + rage_tremble * 0.5, rage_tremble * 0.4, 0.0),
            lean_rot=(6.0, 0.0, 0.0),
            l_sh=(-28, 0, 24), r_sh=(-28, 0, -24),
            l_fo=(-24, 0, 0), r_fo=(-24, 0, 0),
        )
        cc.pose_joint(speed, "hip_L", (-86, 0, 22))
        cc.pose_joint(speed, "hip_R", (-86, 0, -22))
        cc.pose_joint(speed, "knee_L", (18, 0, 0))
        cc.pose_joint(speed, "knee_R", (18, 0, 0))

        # Expression locked to real voice lip-sync: simmering `speedSideEye` -> frantic `speedBark` on "ARF! ARF! BRO!"
        syl_bark = get_syl("speed", 444, 486, "SASAAS")
        if f < 444:
            fast_set_canonical_face(speed, "speedSideEye")
        elif syl_bark in ("A", "O", "shout"):
            fast_set_canonical_face(speed, "speedBark")
        elif syl_bark == "E":
            fast_set_canonical_face(speed, "speedSiuuu_talkE")
        else:
            fast_set_canonical_face(speed, "speedSideEye")

        # Compute exact world-space front face center from Av_FaceShell bounding box -> ZERO guesswork!
        bpy.context.view_layer.update()
        fs = speed.get("face_shell")
        if fs:
            pts = [fs.matrix_world @ Vector(c) for c in fs.bound_box]
            fx = sum(p.x for p in pts) / len(pts)
            fy = min(p.y for p in pts)  # frontmost surface facing camera (-Y)!
            fz_mid = sum(p.z for p in pts) / len(pts)
            fz_top = max(p.z for p in pts)

            # Plaster wet Turkish TEA BAG visibly on Speed's right temple/forehead so yellow tag dangles beside cheek (clear of pupil!)
            set_tree_hide(teabag, False)
            teabag.location = Vector((fx + 0.088, fy - 0.024, fz_top - 0.032))
            teabag.rotation_euler = Euler((math.radians(-6.0), math.radians(16.0 + rage_tremble * 0.9), 0.0), "XYZ")

            # Glistening tea drops sliding down Speed's wet cheeks!
            for idx_d, fd in enumerate(vfx["face_drips"]):
                set_tree_hide(fd, False)
                cyc = ((f * 0.05 + idx_d * 0.23) % 1.0)
                dx = -0.095 + idx_d * 0.048
                fd.location = Vector((fx + dx, fy - 0.012, fz_top - 0.01 - cyc * 0.22))

            # Sizzling steam rising directly from Speed's drenched dreads!
            place_steam(Vector((fx, fy + 0.14, fz_top + 0.10)), count=10, spread=0.14, rise_h=0.48, scale_mult=0.95)

            # Held close-up camera framed razor-sharp on Speed's FULL head + dreads + teabag + shoulders + Brian in bokeh!
            cam_loc = lerp_vec((0.04, 0.02, fz_mid + 0.08), (-0.04, 0.08, fz_mid + 0.06), smoothstep(t))
            cam_tgt = (fx, fy, fz_mid + 0.02)
            aim_camera(cam, cam_loc, cam_tgt, lens=48.0, dof_fstop=3.2)


def stitch_contact_sheet(frames_dir: Path, frame_nums: list, out_path: Path):
    """Stitch board frames into ONE single 4x3 labeled contact sheet using PowerShell System.Drawing!"""
    ps_script = PROJECT_DIR / "_stitch_board.ps1"
    files_arr = ", ".join(f'"{frames_dir / f"board_{n:03d}.png"}"' for n in frame_nums)
    labels_arr = ", ".join(f'"F{n:03d}"' for n in frame_nums)
    ps_code = f'''
Add-Type -AssemblyName System.Drawing
$files = @({files_arr})
$labels = @({labels_arr})
$cols = 4; $rows = 3
$tw = 360; $th = 640
$bmp = New-Object System.Drawing.Bitmap ($cols * $tw), ($rows * $th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18, 18, 22))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold)
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185, 0, 0, 0))
$fgBrush = [System.Drawing.Brushes]::Yellow
for ($i = 0; $i -lt $files.Count; $i++) {{
    if (Test-Path $files[$i]) {{
        $img = [System.Drawing.Image]::FromFile($files[$i])
        $cx = ($i % $cols) * $tw
        $cy = [math]::Floor($i / $cols) * $th
        $g.DrawImage($img, $cx, $cy, $tw, $th)
        $g.FillRectangle($bgBrush, $cx + 8, $cy + 8, 92, 34)
        $g.DrawString($labels[$i], $font, $fgBrush, $cx + 14, $cy + 10)
        $img.Dispose()
    }}
}}
$bmp.Save("{out_path}", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Output "SHEET SAVED: {out_path}"
'''
    ps_script.write_text(ps_code, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)], check=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    args = ap.parse_args(argv)

    is_board = (args.mode == "board")
    st = setup_scene(board_mode=is_board)

    if args.frames:
        target_frames = [int(x.strip()) for x in args.frames.split(",") if x.strip()]
    elif is_board:
        target_frames = BOARD_FRAMES
    else:
        target_frames = list(range(args.start, args.end + 1))

    out_dir = PROJECT_DIR / ("board" if is_board else "frames")
    out_dir.mkdir(parents=True, exist_ok=True)

    for idx, f in enumerate(target_frames, 1):
        prefix = "board" if is_board else "frame"
        out_file = out_dir / f"{prefix}_{f:03d}.png"
        if (not is_board) and (not args.frames) and out_file.exists() and out_file.stat().st_size > 20000:
            continue
        update_scene_for_frame(f, st)
        bpy.context.scene.render.filepath = str(out_file)
        bpy.ops.render.render(write_still=True)
        print(f"[{args.mode}] {idx}/{len(target_frames)} -> {out_file.name}", flush=True)

    if is_board:
        sheet_path = PROJECT_DIR / "board_sheet.png"
        stitch_contact_sheet(out_dir, BOARD_FRAMES, sheet_path)


if __name__ == "__main__":
    main()
