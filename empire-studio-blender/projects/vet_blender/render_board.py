"""vet_blender: Blender test of the approved code-route Short (Shorts 044 'Never Say Vet In Front Of Your Dog').
Each frame in frames/ is a frozen frame of the real engine (empire-studio/scripts/export_shots_glb.ts): the whole scene + the shot camera.
Blender re-lights and re-renders it (Cycles OptiX, real HDRI sky, sun, DOF); with --newcar the Sculta v2 car replaces the code car.

  blender --background --python render_board.py -- --frames 20,92,151,267 --out board --newcar [--samples 48] [--w 540 --h 960]
"""
import argparse, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

STUDIO = Path(r"C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDIO / "scripts"))
import empire_director as ed

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="20,92,151,267"); ap.add_argument("--out", default="board"); ap.add_argument("--newcar", action="store_true")
ap.add_argument("--samples", type=int, default=48); ap.add_argument("--w", type=int, default=540); ap.add_argument("--h", type=int, default=960)
ap.add_argument("--emit", type=float, default=0.2); ap.add_argument("--world", type=float, default=1.6); ap.add_argument("--fill_in", type=float, default=2500); ap.add_argument("--fill_out", type=float, default=300)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
OUT = HERE / a.out; OUT.mkdir(exist_ok=True)
CAR_V2 = STUDIO / "assets" / "props" / "sculta" / "prop_hatch_car_red_v2.glb"
RCONV = Matrix.Rotation(math.radians(90), 4, "X")   # glTF Y-up -> Blender Z-up, as the importer applies it to top-level nodes


def descendants(o):
    for c in o.children:
        yield c
        yield from descendants(c)


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi)


def swap_car():
    root = next((o for o in bpy.data.objects if o.name.startswith("GLB:prop_hatch_car_red")), None)
    if not root:
        print("no code car in this frame"); return
    model = root.children[0] if root.children else root
    print('old car bbox', bbox(list(descendants(model))))
    for d in list(descendants(model)):
        bpy.data.objects.remove(d, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(CAR_V2))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    for t in [o for o in new if o.parent is None]:
        wn = t.matrix_world.copy()
        t.parent = model; t.matrix_parent_inverse = Matrix.Identity(4)
        t.matrix_world = model.matrix_world @ RCONV.inverted() @ wn
    print("new car bbox", bbox([o for o in new]))
    print("car swapped:", len(new), "objects under", model.name)


def tame_emission(k):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and "Emission Strength" in n.inputs:
                c = n.inputs["Emission Color"].default_value
                linked = n.inputs["Emission Color"].is_linked
                if linked or (c[0] + c[1] + c[2]) > 0.01:
                    n.inputs["Emission Strength"].default_value *= k


for f in [int(x) for x in a.frames.split(",")]:
    ed.clear_scene()
    ed.setup_render_gpu("CYCLES", a.w, a.h, samples=a.samples, motion_blur=False)
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=a.world, rot_z_deg=40)
    bpy.ops.import_scene.gltf(filepath=str(HERE / "frames" / f"vet_f{f:04d}.glb"))
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = next(o for o in bpy.data.objects if o.type == "CAMERA")
    bpy.context.scene.camera = cam
    cam.data.clip_start = 0.05; cam.data.clip_end = 4000
    if a.newcar: swap_car()
    tame_emission(a.emit)
    ed.add_sun_light("Sun", (52, 0, 30), energy=4.0, angle_deg=1.5)
    interior = f in (20, 92)
    d = (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
    ed.add_area_light("Fill", cam.matrix_world.translation + Vector((0, 0, 0.6)), cam.matrix_world.translation + d * 6, a.fill_in if interior else a.fill_out, 6.0)
    head = next((o for o in bpy.data.objects if o.name.startswith("Pup_Head")), None)
    if head and f in (92, 267):
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8 if f == 92 else 4.0
        cam.data.dof.focus_distance = (head.matrix_world.translation - cam.matrix_world.translation).length
    print(f"frame {f}: camera {cam.name} lens={cam.data.lens:.1f} sensor={cam.data.sensor_width:.1f}/{cam.data.sensor_height:.1f} fit={cam.data.sensor_fit}")
    bpy.context.scene.render.filepath = str(OUT / f"f{f:04d}{'_newcar' if a.newcar else ''}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", bpy.context.scene.render.filepath)
