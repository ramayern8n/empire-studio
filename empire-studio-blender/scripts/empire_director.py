"""Empire Cinema 2.0 — Reusable Blender 5.2+ Director, Lighting, PBR & GPU Render Engine.
Used across Shorts, Historinhas, and Long Videos.
"""
import math
import os
from pathlib import Path
import bpy
from mathutils import Vector, Euler

# Portable root: env var EMPIRE_BLENDER_ROOT > folder that holds this script's parent > legacy Windows path.
try:
    _default_root = Path(__file__).resolve().parents[1]
except NameError:  # script was exec()'d without __file__
    _default_root = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
STUDIO_ROOT = Path(os.environ.get("EMPIRE_BLENDER_ROOT", str(_default_root)))
ASSETS_DIR = STUDIO_ROOT / "assets"
CAST_DIR = STUDIO_ROOT / "cast"
SETS_DIR = STUDIO_ROOT / "sets"
RENDERS_DIR = STUDIO_ROOT / "renders"


def clear_scene():
    """Reset to a clean empty scene in background/headless scripts."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render_gpu(
    engine: str = "CYCLES",
    width: int = 1080,
    height: int = 1920,
    samples: int = 64,
    exposure: float = 0.0,
    look: str = "AgX - Punchy",
    motion_blur: bool = False,
    shutter: float = 0.5,
):
    """Configure Blender 5.2 GPU rendering (Cycles OptiX on RTX 4060 or EEVEE Raytracing)."""
    scene = bpy.context.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = shutter

    # Color management: AgX cinematic tone mapping
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = look
    except TypeError:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure

    try:
        scene.render.engine = engine
    except TypeError:
        scene.render.engine = "CYCLES"

    if scene.render.engine == "CYCLES":
        scene.cycles.device = "GPU"
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.025
        scene.cycles.use_denoising = True
        # Prefer hardware RTX OPTIX denoiser (~60% faster on RTX 4060 than CPU OpenImageDenoise!)
        try:
            scene.cycles.denoiser = "OPTIX"
        except Exception:
            try:
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
                scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            except Exception:
                pass
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 4
        scene.cycles.transmission_bounces = 8
        scene.cycles.transparent_max_bounces = 12
        scene.cycles.sample_clamp_indirect = 8.0
        scene.cycles.use_light_tree = True
        scene.render.use_persistent_data = True

        # Enable RTX OptiX (fallback CUDA; on Mac METAL; AMD HIP; Intel ONEAPI)
        prefs = bpy.context.preferences.addons.get("cycles")
        chosen_backend = None
        if prefs:
            cprefs = prefs.preferences
            for backend in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
                try:
                    cprefs.compute_device_type = backend
                    cprefs.get_devices()
                    gpu_found = False
                    for dev in cprefs.devices:
                        if dev.type == backend:
                            dev.use = True
                            gpu_found = True
                        else:
                            dev.use = False
                    if gpu_found:
                        chosen_backend = backend
                        break
                except Exception:
                    continue
        if chosen_backend != "OPTIX":
            # The OptiX denoiser only exists with an RTX card; Mac/AMD/CPU use OpenImageDenoise.
            try:
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
                scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            except Exception:
                pass
            if chosen_backend is None:
                scene.cycles.device = "CPU"
    else:
        # BLENDER_EEVEE (5.x raytraced)
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = max(32, samples)
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = True
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True


def setup_hdri_world(hdri_filename: str, strength: float = 1.0, rot_z_deg: float = 0.0, bg_visible: bool = True):
    """Attach a cached Poly Haven EXR/HDR world environment with Z rotation control."""
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("EmpireWorld")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    hdri_path = ASSETS_DIR / "hdris" / hdri_filename
    if hdri_path.exists():
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hdri_path), check_existing=True)
        nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.18, 0.22, 0.30, 1.0)

    if bg_visible:
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    else:
        lp = nt.nodes.new("ShaderNodeLightPath")
        bg_cam = nt.nodes.new("ShaderNodeBackground")
        bg_cam.inputs["Color"].default_value = (0.05, 0.05, 0.06, 1.0)
        bg_cam.inputs["Strength"].default_value = 0.5
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
        nt.links.new(bg.outputs["Background"], mix.inputs[1])
        nt.links.new(bg_cam.outputs["Background"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])


def hex_to_linear(hex_str: str):
    """Convert sRGB hex string (#rrggbb) to Blender linear RGBA tuple."""
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (s2l(r), s2l(g), s2l(b), 1.0)


def make_polyhaven_pbr_mat(name: str, folder_name: str, uv_scale=(2.0, 2.0), roughness_mult=1.0, normal_strength=0.9, tint=None):
    """Build a full Principled BSDF material from a cached Poly Haven 2K texture folder."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex_dir = ASSETS_DIR / "textures" / folder_name
    def find_map(tag):
        for p in tex_dir.glob(f"*_{tag}_*"):
            return p
        return None

    diff_p = find_map("diffuse")
    nor_p = find_map("nor_gl")
    rough_p = find_map("rough")
    ao_p = find_map("ao")

    if diff_p:
        tex_d = nt.nodes.new("ShaderNodeTexImage")
        tex_d.image = bpy.data.images.load(str(diff_p), check_existing=True)
        nt.links.new(mp.outputs["Vector"], tex_d.inputs["Vector"])
        col_out = tex_d.outputs["Color"]

        if ao_p:
            tex_ao = nt.nodes.new("ShaderNodeTexImage")
            tex_ao.image = bpy.data.images.load(str(ao_p), check_existing=True)
            tex_ao.image.colorspace_settings.name = "Non-Color"
            nt.links.new(mp.outputs["Vector"], tex_ao.inputs["Vector"])
            mix_ao = nt.nodes.new("ShaderNodeMix")
            mix_ao.data_type = "RGBA"
            mix_ao.blend_type = "MULTIPLY"
            mix_ao.inputs["Factor"].default_value = 0.45
            nt.links.new(col_out, mix_ao.inputs["A"])
            nt.links.new(tex_ao.outputs["Color"], mix_ao.inputs["B"])
            col_out = mix_ao.outputs["Result"]

        if tint is not None:
            mix_t = nt.nodes.new("ShaderNodeMix")
            mix_t.data_type = "RGBA"
            mix_t.blend_type = "MULTIPLY"
            mix_t.inputs["Factor"].default_value = 0.5
            nt.links.new(col_out, mix_t.inputs["A"])
            mix_t.inputs["B"].default_value = tint
            col_out = mix_t.outputs["Result"]

        nt.links.new(col_out, bsdf.inputs["Base Color"])

    if rough_p:
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.image = bpy.data.images.load(str(rough_p), check_existing=True)
        tex_r.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], tex_r.inputs["Vector"])
        if roughness_mult != 1.0:
            m_node = nt.nodes.new("ShaderNodeMath")
            m_node.operation = "MULTIPLY"
            m_node.use_clamp = True
            m_node.inputs[1].default_value = roughness_mult
            nt.links.new(tex_r.outputs["Color"], m_node.inputs[0])
            nt.links.new(m_node.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])

    if nor_p:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = bpy.data.images.load(str(nor_p), check_existing=True)
        tex_n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_camera(name: str, location, target, lens: float = 50.0, dof_fstop: float = None, dof_dist: float = None):
    """Create a camera aimed cleanly at target with optional optical Depth of Field."""
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(location)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    if dof_fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = dof_fstop
        cam_data.dof.focus_distance = dof_dist if dof_dist is not None else direction.length
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_area_light(name: str, location, target, energy: float, size: float, color=(1.0, 1.0, 1.0), size_y: float = None):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    if size_y is not None:
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y
    else:
        ld.shape = "DISK"
        ld.size = size
    obj = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj


def add_sun_light(name: str, rot_deg, energy: float = 4.0, angle_deg: float = 2.0, color=(1.0, 0.96, 0.88)):
    ld = bpy.data.lights.new(name, type="SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    obj = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    return obj


def import_gltf_to_collection(gltf_path: Path, col_name: str, location=(0, 0, 0), rotation_deg=(0, 0, 0), scale=1.0):
    """Import a Poly Haven glTF model cleanly into a named collection and return a parent empty."""
    col = bpy.data.collections.get(col_name)
    if not col:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    imported = [o for o in bpy.data.objects if o not in before]

    root = bpy.data.objects.new(f"{gltf_path.stem}_Root", None)
    col.objects.link(root)
    for o in imported:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.parent = root

    root.location = Vector(location)
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rotation_deg), "XYZ")
    if isinstance(scale, (int, float)):
        root.scale = (scale, scale, scale)
    else:
        root.scale = scale
    return root



def setup_cinema_compositor(bloom_threshold: float = 1.15, bloom_strength: float = 0.42, bloom_size: float = 0.65, chroma_disp: float = 0.003):
    """Enable zero-cost Blender 5.2 Hollywood Compositor: real Fog Glow / Bloom + subtle Chromatic Aberration!
    Works seamlessly on Blender 5.x (`scene.compositing_node_group` + socket-based Glare/Lensdist) and 4.x.
    Returns dict of key nodes (`glare`, `lens`) so animation scripts can spike `chroma_disp` on impacts/glitches!
    """
    scene = bpy.context.scene
    scene.use_nodes = True
    nt = getattr(scene, "compositing_node_group", None)
    if nt is None and hasattr(scene, "compositing_node_group"):
        nt = bpy.data.node_groups.new("EmpireCinemaComp", "CompositorNodeTree")
        scene.compositing_node_group = nt
    elif nt is None:
        nt = scene.node_tree

    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    glare = nt.nodes.new("CompositorNodeGlare")
    if "Type" in glare.inputs:
        for opt in ("Fog Glow", "Bloom"):
            try:
                glare.inputs["Type"].default_value = opt
                break
            except Exception:
                pass
    elif hasattr(glare, "glare_type"):
        glare.glare_type = "FOG_GLOW"
    if "Quality" in glare.inputs:
        try:
            glare.inputs["Quality"].default_value = "High"
        except Exception:
            pass
    elif hasattr(glare, "quality"):
        glare.quality = "HIGH"
    if "Threshold" in glare.inputs:
        glare.inputs["Threshold"].default_value = bloom_threshold
    elif hasattr(glare, "threshold"):
        glare.threshold = bloom_threshold
    if "Strength" in glare.inputs:
        glare.inputs["Strength"].default_value = bloom_strength
    if "Size" in glare.inputs:
        glare.inputs["Size"].default_value = bloom_size

    lens = nt.nodes.new("CompositorNodeLensdist")
    if "Dispersion" in lens.inputs:
        lens.inputs["Dispersion"].default_value = chroma_disp
    if "Fit" in lens.inputs:
        lens.inputs["Fit"].default_value = True

    if hasattr(scene, "compositing_node_group") and scene.compositing_node_group == nt:
        if not any(it.in_out == "OUTPUT" for it in nt.interface.items_tree):
            nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        out = nt.nodes.new("NodeGroupOutput")
    else:
        out = nt.nodes.new("CompositorNodeComposite")

    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], lens.inputs["Image"])
    nt.links.new(lens.outputs["Image"], out.inputs[0])
    return {"tree": nt, "glare": glare, "lens": lens}
