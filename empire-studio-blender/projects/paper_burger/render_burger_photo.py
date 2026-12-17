"""Render a glossy studio still of prop_burger_giant on a transparent background (CPU ONLY, no GPU).
Used as the 'photo' printed on the paper burger card, the MEGA BURGER poster and the cutout that peels off the poster.
Run:  blender -b --python render_burger_photo.py
Output: textures/burger_photo.png  (RGBA, 1400x1100)
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

STUDIO = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
OUT = STUDIO / "projects" / "paper_burger" / "textures"
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
scene.render.resolution_x = 1400
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Punchy"
except TypeError:
    pass

# Soft studio world
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.92, 0.94, 1.0, 1.0)
bg.inputs["Strength"].default_value = 0.30

# Burger from the Sculta GLB
glb = STUDIO / "assets" / "props" / "sculta" / "prop_burger_giant.glb"
bpy.ops.import_scene.gltf(filepath=str(glb))
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in objs:
    for p in o.data.polygons:
        p.use_smooth = True
    for m in o.data.materials:
        if not (m and m.use_nodes):
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        nm = m.name.lower()
        b.inputs["Emission Strength"].default_value = 0.0
        if "tomato" in nm or "lettuce" in nm or "cheddar" in nm:
            b.inputs["Roughness"].default_value = 0.22
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.6
                b.inputs["Coat Roughness"].default_value = 0.12
        if "bun" in nm:
            b.inputs["Roughness"].default_value = 0.34
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.35
                b.inputs["Coat Roughness"].default_value = 0.25
            if "Subsurface Weight" in b.inputs:
                b.inputs["Subsurface Weight"].default_value = 0.12
        if "patty" in nm:
            b.inputs["Roughness"].default_value = 0.5
# hide the toothpick flag from the photo
for o in objs:
    if o.name.lower().startswith(("pick", "flag")):
        o.hide_render = True

# Lights: warm key from top-left, soft fill from right, rim from behind
def area(name, loc, target, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


area("Key", (-1.6, -2.2, 2.2), (0, 0, 0.3), 170, 1.8, (1.0, 0.94, 0.86))
area("Fill", (2.4, -1.6, 0.9), (0, 0, 0.3), 55, 2.2, (0.92, 0.95, 1.0))
area("Rim", (0.4, 2.0, 1.6), (0, 0, 0.35), 110, 1.4, (1.0, 0.96, 0.9))

# Camera: low three-quarter hero view, slightly above the patty line
cam_d = bpy.data.cameras.new("Cam")
cam_d.lens = 70
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam)
cam.location = Vector((0.0, -3.7, 1.25))
cam.rotation_euler = (Vector((0, 0, 0.36)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.filepath = str(OUT / "burger_photo.png")
bpy.ops.render.render(write_still=True)
print("saved", scene.render.filepath)
