"""Empire Studios Funny Remix - "Brian Hid The Phone From Mom" (hair-wash remix, Empire Cinema 2.5).

Hook = the real clip (0.00-3.40 s, kept with its ORIGINAL audio).  This file renders the 3D half (300 frames @ 30 fps = 10.0 s)
that replaces the Roblox part beat by beat: Brian in a foam bath, Nana at the door, the phone washed into his hair.

Usage (blender -b -P animate_hair_phone.py -- ARGS):
  --mode board                 key frames @ 540x960 -> board_sheet.png
  --mode render [--start N --end M | --frames a,b,c]   full 1080x1920 frames -> frames/frame_####.png
  --cpu --pct 50 --spp 8       debug renders while the GPU is busy
"""
import argparse
import time
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

STUDIO_ROOT = Path(r"C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "brian_hair_phone"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed  # noqa: E402
import canonical_cast as cc  # noqa: E402
import sculta_props as sp  # noqa: E402

TOTAL_FRAMES = 300
BOARD_FRAMES = [8, 34, 52, 70, 78, 100, 135, 160, 178, 200, 225, 250, 280, 298]

# shot table: name, first frame, last frame, cam start (loc, target, lens), cam end, f-stop
SHOTS = [
    ("R1", 1, 63, ((0.0, -1.70, 1.50), (0.0, 0.40, 1.22), 40), ((0.0, -1.65, 1.50), (0.0, 0.40, 1.23), 41), 3.5),
    ("R2a", 64, 81, ((0.25, -0.10, 1.25), (-1.7, -0.35, 1.10), 34), ((0.25, -0.10, 1.25), (-1.7, -0.35, 1.12), 35), 5.0),
    ("R2b", 82, 119, ((-0.1, -0.45, 1.38), (-2.0, -0.30, 1.25), 42), ((-0.1, -0.45, 1.38), (-2.0, -0.30, 1.28), 44), 3.2),
    ("R3", 120, 191, ((0.0, -1.70, 1.50), (0.0, 0.40, 1.22), 40), ((0.0, -1.45, 1.48), (0.0, 0.40, 1.28), 44), 3.5),
    ("R4", 192, 236, ((0.0, -1.10, 1.50), (0.0, 0.40, 1.38), 52), ((0.0, -1.00, 1.50), (0.0, 0.40, 1.39), 56), 2.8),
    ("R5", 237, 266, ((-0.6, -0.45, 1.58), (-2.0, -0.30, 1.50), 60), ((-0.55, -0.45, 1.58), (-2.0, -0.30, 1.52), 64), 2.8),
    ("R6", 267, 300, ((0.15, -1.60, 1.45), (0.0, 0.40, 1.22), 40), ((0.12, -1.52, 1.42), (0.0, 0.40, 1.26), 43), 3.5),
]

BRIAN_CENTER = Vector((0.0, 0.40, 0.76))
NANA_POS = Vector((-2.05, -0.30, 0.0))
FOAM_BASE = 0.80
DOOR_X, DOOR_HINGE_Y = -1.70, 0.05


# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def sstep(f, f0, f1):
    return smoothstep((f - f0) / float(f1 - f0))


def lerp(a, b, t):
    return a + (b - a) * t


def keys(f, table):
    """Smooth piecewise interpolation. table = [(frame, value), ...] sorted by frame; value float or tuple."""
    if f <= table[0][0]:
        return table[0][1]
    if f >= table[-1][0]:
        return table[-1][1]
    for (f0, v0), (f1, v1) in zip(table, table[1:]):
        if f0 <= f <= f1:
            t = smoothstep((f - f0) / float(f1 - f0))
            if isinstance(v0, (tuple, list)):
                return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
            return lerp(v0, v1, t)
    return table[-1][1]


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_box(name, size, loc, col, mat=None, rot_deg=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0.0:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel_w
        bv.segments = 3
        bpy.ops.object.modifier_apply(modifier=bv.name)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    return link_to(ob, col)


def add_cyl(name, radius, depth, loc, col, mat=None, rot_deg=(0, 0, 0), segs=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    for p in ob.data.polygons:
        p.use_smooth = True
    if mat:
        ob.data.materials.append(mat)
    return link_to(ob, col)


def principled(name, color, rough=0.5, metal=0.0, emission=None, em_strength=0.0, **kw):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = em_strength
    for k, v in kw.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_foam_mat(name="HP_Foam"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.97, 0.97, 0.98, 1)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Subsurface Weight"].default_value = 0.30
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.5, 0.8, 1.0)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def hide(o, hidden=True):
    o.hide_render = hidden
    o.hide_viewport = hidden
    for ch in o.children:
        hide(ch, hidden)


# ------------------------------------------------------------------ set: warm bathroom
def foam_surface(x, y):
    """Foam top height inside the tub (m)."""
    base = FOAM_BASE - 0.10 * clamp((0.35 - y) / 1.1)
    return base + 0.025 * math.sin(x * 11.0 + y * 7.0) + 0.02 * math.sin(x * 23.0 - y * 13.0)


def build_bathroom(col):
    random.seed(7)
    tile = ed.make_polyhaven_pbr_mat("HP_Tile", "grey_tiles", uv_scale=(3, 3), roughness_mult=0.8, normal_strength=0.8, tint=(0.96, 0.86, 0.70, 1.0))
    floor = ed.make_polyhaven_pbr_mat("HP_Floor", "concrete_floor_02", uv_scale=(3, 3), roughness_mult=0.9, normal_strength=0.7)
    plaster = ed.make_polyhaven_pbr_mat("HP_Plaster", "beige_wall_001", uv_scale=(2, 2), roughness_mult=1.0, normal_strength=0.5)
    ceramic = principled("HP_Ceramic", (0.93, 0.92, 0.88), rough=0.12, Coat=0.0) if False else principled("HP_Ceramic", (0.93, 0.92, 0.88), rough=0.12)
    chrome = principled("HP_Chrome", (0.85, 0.86, 0.88), rough=0.08, metal=1.0)
    wood = principled("HP_Wood", (0.36, 0.20, 0.10), rough=0.45)
    terra = principled("HP_Terracotta", (0.70, 0.30, 0.13), rough=0.55)
    jar_a = principled("HP_JarDark", (0.07, 0.05, 0.04), rough=0.35)
    jar_b = principled("HP_JarCream", (0.85, 0.74, 0.55), rough=0.4)
    jar_c = principled("HP_JarOlive", (0.30, 0.31, 0.14), rough=0.4)
    door_m = principled("HP_Door", (0.92, 0.91, 0.88), rough=0.35)
    hall = ed.make_polyhaven_pbr_mat("HP_Hall", "beige_wall_001", uv_scale=(2, 2), roughness_mult=1.0, normal_strength=0.5, tint=(0.80, 0.68, 0.42, 1.0))
    sconce = principled("HP_SconceGlow", (1.0, 0.82, 0.55), rough=0.6, emission=(1.0, 0.78, 0.45), em_strength=18.0)
    ceil = principled("HP_Ceiling", (0.92, 0.90, 0.84), rough=0.8)

    # shell: back wall (tile up to 1.9 m + plaster), side walls, floor, ceiling
    add_box("Floor", (3.4, 3.4, 0.10), (0.0, -0.6, -0.05), col, floor)
    add_box("Ceiling", (3.4, 3.4, 0.10), (0.0, -0.6, 2.65), col, ceil)
    add_box("Wall_Back_Tile", (3.4, 0.10, 1.95), (0.0, 1.15, 0.975), col, tile)
    add_box("Wall_Back_Upper", (3.4, 0.10, 0.75), (0.0, 1.15, 2.275), col, plaster)
    add_box("Wall_Right", (0.10, 3.4, 2.7), (1.75, -0.6, 1.35), col, tile)
    add_box("Wall_Front", (3.4, 0.10, 2.7), (0.0, -2.35, 1.35), col, plaster)
    # left wall with door opening: y in [-0.75, 0.05], z up to 2.05
    add_box("Wall_Left_A", (0.10, 1.75, 2.7), (-1.75, -1.525, 1.35), col, tile)       # y -2.40..-0.65 (frame covers the gap)
    add_box("Wall_Left_B", (0.10, 1.00, 2.7), (-1.75, 0.65, 1.35), col, tile)          # y 0.15..1.15
    add_box("Wall_Left_Top", (0.10, 0.90, 0.65), (-1.75, -0.30, 2.375), col, tile)     # above the door
    # door frame
    add_box("Frame_Top", (0.14, 0.94, 0.07), (-1.74, -0.30, 2.045), col, door_m)
    add_box("Frame_L", (0.14, 0.07, 2.05), (-1.74, -0.775, 1.025), col, door_m)
    add_box("Frame_R", (0.14, 0.07, 2.05), (-1.74, 0.175, 1.025), col, door_m)
    # hallway behind the door
    add_box("Hall_Wall", (0.10, 3.0, 2.7), (-3.30, -0.30, 1.35), col, hall)
    add_box("Hall_Floor", (1.7, 3.0, 0.10), (-2.55, -0.30, -0.05), col, floor)
    add_box("Hall_Ceil", (1.7, 3.0, 0.10), (-2.55, -0.30, 2.65), col, ceil)
    add_box("Hall_Side_A", (1.7, 0.10, 2.7), (-2.55, -1.80, 1.35), col, hall)
    add_box("Hall_Side_B", (1.7, 0.10, 2.7), (-2.55, 1.20, 1.35), col, hall)

    # door leaf on a hinge pivot (hinge at the +Y jamb, leaf spans toward -Y when closed)
    pivot = bpy.data.objects.new("Door_Pivot", None)
    col.objects.link(pivot)
    pivot.location = Vector((DOOR_X, DOOR_HINGE_Y - 0.02, 0.0))
    leaf = add_box("Door_Leaf", (0.045, 0.80, 2.0), (0.0, -0.40, 1.0), col, door_m, bevel_w=0.004)
    leaf.parent = pivot
    for k, (zc, h) in enumerate(((0.55, 0.60), (1.45, 0.90))):
        pan = add_box(f"Door_Panel_{k}", (0.012, 0.56, h), (0.0, -0.40, zc), col, door_m, bevel_w=0.004)
        pan.location.x = 0.026
        pan.parent = pivot
        pan2 = add_box(f"Door_PanelB_{k}", (0.012, 0.56, h), (0.0, -0.40, zc), col, door_m, bevel_w=0.004)
        pan2.location.x = -0.026
        pan2.parent = pivot
    knob = add_cyl("Door_Knob", 0.032, 0.05, (0.06, -0.72, 1.0), col, chrome, rot_deg=(0, 90, 0))
    knob.parent = pivot
    knob2 = add_cyl("Door_Knob_B", 0.032, 0.05, (-0.06, -0.72, 1.0), col, chrome, rot_deg=(0, 90, 0))
    knob2.parent = pivot

    # tub: head end y=+1.05, foot end y=-0.85, width x in [-0.45, 0.45], rim z=0.58
    L0, L1, W = -0.85, 1.05, 0.45
    wall = 0.07
    add_box("Tub_Floor", (2 * W, L1 - L0, 0.10), (0.0, (L0 + L1) / 2, 0.05), col, ceramic, bevel_w=0.02)
    add_box("Tub_Wall_L", (wall, L1 - L0, 0.58), (-W + wall / 2, (L0 + L1) / 2, 0.29), col, ceramic, bevel_w=0.025)
    add_box("Tub_Wall_R", (wall, L1 - L0, 0.58), (W - wall / 2, (L0 + L1) / 2, 0.29), col, ceramic, bevel_w=0.025)
    add_box("Tub_Wall_Foot", (2 * W, wall, 0.58), (0.0, L0 + wall / 2, 0.29), col, ceramic, bevel_w=0.025)
    add_box("Tub_Wall_Head", (2 * W, wall, 0.58), (0.0, L1 - wall / 2, 0.29), col, ceramic, bevel_w=0.025)
    # backrest slope hint
    # faucet (foot end, camera-left)
    add_cyl("Faucet_Base", 0.035, 0.05, (-0.30, L0 + 0.04, 0.60), col, chrome)
    add_cyl("Faucet_Neck", 0.014, 0.16, (-0.30, L0 + 0.04, 0.70), col, chrome)
    sp_ = add_cyl("Faucet_Spout", 0.014, 0.12, (-0.30, L0 + 0.10, 0.78), col, chrome, rot_deg=(90, 0, 0))
    add_cyl("Faucet_Handle", 0.012, 0.09, (-0.20, L0 + 0.04, 0.62), col, chrome, rot_deg=(0, 90, 0))

    # shelf with jars (the reference has a warm shelf behind his head)
    add_box("Shelf", (1.5, 0.22, 0.04), (0.0, 1.03, 1.97), col, wood, bevel_w=0.004)
    rnd = random.Random(3)
    xs = [-0.62, -0.46, -0.33, -0.20, 0.02, 0.18, 0.36, 0.52, 0.64]
    mats = [terra, jar_a, jar_b, jar_a, terra, jar_c, jar_a, jar_b, terra]
    for i, (x, m) in enumerate(zip(xs, mats)):
        h = rnd.uniform(0.12, 0.26)
        r = rnd.uniform(0.035, 0.06)
        add_cyl(f"Jar_{i}", r, h, (x, 1.03, 1.99 + h / 2), col, m)
    # wall sconce glow, right of frame behind Brian's shoulder
    add_cyl("Sconce_Body", 0.07, 0.10, (0.95, 1.04, 1.75), col, sconce, rot_deg=(90, 0, 0))
    # towel rail / small plant for depth
    add_box("Towel_Rail", (0.04, 0.04, 0.6), (-1.55, 0.95, 1.35), col, chrome)


def sphere_template(us=10, vs=7):
    verts, faces = [], []
    verts.append((0.0, 0.0, 1.0))
    for j in range(1, vs):
        th = math.pi * j / vs
        for i in range(us):
            ph = 2 * math.pi * i / us
            verts.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    verts.append((0.0, 0.0, -1.0))
    for i in range(us):
        faces.append((0, 1 + i, 1 + (i + 1) % us))
    for j in range(vs - 2):
        a = 1 + j * us
        b = a + us
        for i in range(us):
            faces.append((a + i, b + i, b + (i + 1) % us, a + (i + 1) % us))
    last = len(verts) - 1
    base = 1 + (vs - 2) * us
    for i in range(us):
        faces.append((last, base + (i + 1) % us, base + i))
    return verts, faces


def unit_sphere_mesh(name):
    v, f = sphere_template()
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    return me


def build_foam(col):
    random.seed(21)
    foam_m = make_foam_mat()
    tv, tf = sphere_template()
    verts, faces = [], []
    for _ in range(1700):
        x = random.uniform(-0.40, 0.40)
        y = random.uniform(-0.80, 1.00)
        r = random.uniform(0.032, 0.070)
        z = foam_surface(x, y) - random.uniform(0.0, 0.10) + 0.012
        if abs(x) > 0.36:
            z += random.uniform(0.0, 0.06)
        o = len(verts)
        verts.extend((x + vx * r, y + vy * r, z + vz * r) for vx, vy, vz in tv)
        faces.extend(tuple(o + i for i in fc) for fc in tf)
    me = bpy.data.meshes.new("FoamHeapMesh")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(foam_m)
    ob = bpy.data.objects.new("FoamHeap", me)
    col.objects.link(ob)
    add_box("FoamCore", (0.82, 1.80, 0.62), (0.0, 0.10, 0.40), col, foam_m)
    return ob


class HeadFoam:
    """White clumps growing on top of Brian's cap (sampled in head-local space)."""

    def __init__(self, col, brian, n=64):
        self.head = brian["head"]
        self.mat = make_foam_mat("HP_HeadFoam")
        random.seed(5)
        bpy.context.view_layer.update()
        pts = []
        for m in cc.get_descendant_meshes(self.head):
            if m == brian.get("face_shell"):
                continue
            for c in m.bound_box:
                pts.append(m.matrix_world @ Vector(c))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        self.center = (mn + mx) / 2
        self.semi = (mx - mn) / 2
        inv = self.head.matrix_world.inverted()
        self.objs = []
        for i in range(n):
            # random direction in the upper hemisphere biased to the crown
            th = math.acos(random.uniform(0.15, 1.0))
            ph = random.uniform(0, 2 * math.pi)
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            wp = self.center + Vector((d.x * self.semi.x * 1.02, d.y * self.semi.y * 1.02, d.z * self.semi.z * 0.90 + self.semi.z * 0.10))
            lp = inv @ wp
            me = unit_sphere_mesh(f"HF_{i}")
            me.materials.append(self.mat)
            o = bpy.data.objects.new(f"HF_{i}", me)
            col.objects.link(o)
            self.objs.append((o, lp, random.uniform(0.020, 0.042), random.uniform(0.0, 1.0)))
        self.base_scale = None

    def update(self, amount):
        mw = self.head.matrix_world
        for o, lp, r, order in self.objs:
            s = smoothstep((amount - order * 0.8) / 0.2)
            if s <= 0.001:
                o.hide_render = True
                o.hide_viewport = True
                continue
            o.hide_render = False
            o.hide_viewport = False
            o.matrix_world = mw @ Matrix.Translation(lp) @ Matrix.Scale(1.0, 4)
            o.location = mw @ lp
            o.scale = (r * s, r * s, r * s)
            o.rotation_euler = (0, 0, 0)


# ------------------------------------------------------------------ scene
def find_skin_mat(char):
    head = char.get("head")
    if not head:
        return None
    for ch in head.children:
        if ch.type == "MESH" and ch != char.get("face_shell") and ch.data and ch.data.materials:
            return ch.data.materials[0]
    return None


def bare_torso(char):
    """Replace the varsity jacket by skin (Brian in the bath): every mesh under Upper that is not the head."""
    skin = find_skin_mat(char)
    head = char["head"]
    head_set = set()

    def collect(o):
        head_set.add(o)
        for c in o.children:
            collect(c)
    collect(head)
    for m in cc.get_descendant_meshes(char["upper"]):
        if m in head_set:
            continue
        if m.parent and m.parent.name.startswith("Node_") and m.name != "Mesh_0":
            m.hide_render = True
            m.hide_viewport = True
            continue
        if m.data and m.data.materials and skin:
            for i in range(len(m.data.materials)):
                m.data.materials[i] = skin
    return skin


_T0 = time.time()


def stage(msg):
    print(f"[stage {time.time() - _T0:6.1f}s] {msg}", flush=True)


def setup_scene(board_mode):
    stage('start')
    ed.clear_scene()
    if board_mode:
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=22, exposure=-0.65, look="AgX - Punchy", motion_blur=False)
    else:
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=32, exposure=-0.65, look="AgX - Punchy", motion_blur=False)
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.04 if not board_mode else 0.06
    sc.cycles.max_bounces = 7
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.sample_clamp_indirect = 6.0
    ed.setup_hdri_world("kiara_interior_2k.exr", strength=0.14, rot_z_deg=0.0, bg_visible=False)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.0, bloom_strength=0.38, bloom_size=0.6, chroma_disp=0.0015)

    setcol = bpy.data.collections.new("Set_Bathroom")
    sc.collection.children.link(setcol)
    build_bathroom(setcol)
    stage('bathroom built')
    foam = build_foam(setcol)
    stage('foam built')

    # lights: warm key from the left-top, sconce, hall light, phone glow
    ed.add_area_light("Key_Warm", (-0.95, -0.9, 2.30), (0.0, 0.4, 1.0), energy=170, size=1.6, color=(1.0, 0.86, 0.66))
    ed.add_area_light("Sconce_Light", (0.95, 0.80, 1.85), (0.0, 0.35, 1.1), energy=90, size=0.5, color=(1.0, 0.80, 0.50))
    ed.add_area_light("Ceil_Fill", (0.0, -0.3, 2.55), (0.0, -0.3, 0.8), energy=100, size=2.4, color=(1.0, 0.93, 0.82))
    ed.add_area_light("Hall_Light", (-2.4, -0.3, 2.4), (-2.0, -0.3, 1.2), energy=160, size=1.4, color=(1.0, 0.80, 0.52))
    face_key = ed.add_area_light("Face_Key", (0.4, -1.3, 1.9), (0.0, 0.35, 1.2), energy=0.0, size=1.2, color=(1.0, 0.92, 0.82))
    nana_key = ed.add_area_light("Nana_Key", (-0.5, -0.9, 2.1), (-2.0, -0.3, 1.4), energy=0.0, size=1.0, color=(1.0, 0.90, 0.78))
    pl = bpy.data.lights.new("Phone_Glow", "POINT")
    pl.energy = 0.0
    pl.color = (0.65, 0.78, 1.0)
    pl.shadow_soft_size = 0.05
    phone_glow = bpy.data.objects.new("Phone_Glow", pl)
    sc.collection.objects.link(phone_glow)

    act = bpy.data.collections.new("Actors")
    sc.collection.children.link(act)
    stage('lights done')
    brian = cc.load_canonical_character("brian", expression="bigHappy", location=(0, 0, 0), rot_z_deg=0.0, scale=0.30, col_name=act.name)
    hair = cc.enable_hair_motion(brian, wind_amp=0.02, speed=0.2, seed=5)
    stage('brian loaded + hair')
    skin = bare_torso(brian)
    stage('bare torso')
    for k in ("hip_L", "hip_R"):
        if brian.get(k):
            hide(brian[k])
    nana = cc.load_canonical_character("nana", expression="skeptical", location=(0, 0, 0), rot_z_deg=0.0, scale=0.30, col_name=act.name)

    stage('nana loaded')
    phone_p = sp.load_prop("prop_phone_purple", act, scale=1.9, instance_name="Hero_PhonePurple")
    phone_c = sp.load_prop("prop_phone_cat_case", act, scale=1.9, instance_name="Hero_PhoneCat")
    duck = sp.load_prop("prop_rubber_duck", act, scale=1.5, instance_name="Hero_Duck")
    mug = sp.load_prop("prop_mug", act, scale=1.7, instance_name="Hero_Mug")

    # plop foam on top of the phone when it sinks
    plop = []
    pm = make_foam_mat("HP_Plop")
    random.seed(9)
    for i in range(7):
        me = unit_sphere_mesh(f"Plop_{i}")
        me.materials.append(pm)
        o = bpy.data.objects.new(f"Plop_{i}", me)
        act.objects.link(o)
        plop.append((o, random.uniform(-0.07, 0.07), random.uniform(-0.07, 0.07), random.uniform(0.04, 0.07)))

    stage('props + plop done')
    head_foam = HeadFoam(act, brian, n=70)
    stage('head foam done')
    door_pivot = bpy.data.objects.get("Door_Pivot")
    cam = ed.create_camera("Cam_Main", (0, -1.85, 1.3), (0, 0.35, 1.05), lens=40.0, dof_fstop=3.5, dof_dist=2.2)

    # rest-pose hand anchors (phone/mug grip points in forearm space)
    for c in (brian, nana):
        for k in ("lean", "upper", "head", "hip_L", "hip_R", "knee_L", "knee_R", "ankle_L", "ankle_R", "shoulder_L", "shoulder_R", "fore_L", "fore_R"):
            cc.pose_joint(c, k, (0, 0, 0))
    bpy.context.view_layer.update()
    hand_local = {}
    for tag, c, side in (("brian_R", brian, "R"), ("nana_L", nana, "L"), ("nana_R", nana, "R")):
        fore = c[f"fore_{side}"]
        hand_local[tag] = fore.matrix_world.inverted() @ cc.get_hand_world_pos(c, side)

    stage('setup complete')
    return {"brian": brian, "nana": nana, "hair": hair, "skin": skin, "phone_p": phone_p, "phone_c": phone_c, "duck": duck, "mug": mug,
            "plop": plop, "head_foam": head_foam, "door": door_pivot, "cam": cam, "comp": comp, "face_key": face_key, "nana_key": nana_key,
            "phone_glow": phone_glow, "hand_local": hand_local, "foam": foam}


# ------------------------------------------------------------------ animation
def place_body(char, center, euler_xyz, local_center=(0.0, 0.0, 0.82)):
    e = Euler(euler_xyz, "XYZ")
    R = e.to_matrix()
    w = char["world"]
    w.rotation_mode = "XYZ"
    w.rotation_euler = e
    w.location = Vector(center) - R @ Vector(local_center)


def pose_all_zero(c):
    for k in ("lean", "upper", "head", "hip_L", "hip_R", "knee_L", "knee_R", "ankle_L", "ankle_R", "shoulder_L", "shoulder_R", "fore_L", "fore_R"):
        cc.pose_joint(c, k, (0, 0, 0))


def attach(obj, fore, local_pt, rot_deg, scale, extra_loc=(0, 0, 0)):
    m = fore.matrix_world @ Matrix.Translation(local_pt) @ Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4() @ Matrix.Translation(extra_loc)
    loc, rot, _ = m.decompose()
    obj.location = loc
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = rot
    obj.scale = (scale, scale, scale)


def put(obj, loc, rot_deg=(0, 0, 0), scale=None):
    obj.rotation_mode = "XYZ"
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    if scale is not None:
        obj.scale = (scale, scale, scale)


def brian_face(f):
    if f < 30:
        return "bigHappy"
    if f < 40:
        return "worried"
    if f < 64:
        return "doneStare"
    if f < 140:
        return "calm"
    if f < 160:
        return "smug"
    if f < 192:
        return "calm"
    if f < 267:
        return "smugSweat"
    return "calm"


def nana_face(f):
    if f < 100:
        return "skeptical"
    if f < 237:
        return "deadpanFlat"
    return "doneStare" if f < 255 else "skeptical"


def update_brian(f, st):
    b = st["brian"]
    pose_all_zero(b)
    sk = st["skin"]
    place_body(b, BRIAN_CENTER, (0, 0, 0))
    cc.pose_joint(b, "lean", (-4, 0, 0))
    # left arm rests on the tub rim the whole time (camera-right)
    cc.pose_joint(b, "shoulder_L", (-4, 0, 14))
    cc.pose_joint(b, "fore_L", (-16, 0, 0))
    # right arm (camera-left) is the phone arm
    sR = keys(f, [(1, (-78, -30, 34)), (30, (-78, -30, 34)), (44, (-30, -10, 10)), (58, (-6, 0, -8)), (118, (-6, 0, -8)),
                  (140, (-30, -6, 4)), (156, (-160, 14, 0)), (170, (-168, 16, 0)), (262, (-168, 16, 0)), (276, (-155, 14, 0)), (300, (-155, 14, 0))])
    fR = keys(f, [(1, (-100, 0, 0)), (30, (-100, 0, 0)), (44, (-60, 0, 0)), (58, (-16, 0, 0)), (118, (-16, 0, 0)),
                  (140, (-60, 0, 0)), (156, (-12, -38, 0)), (170, (-10, -46, 0)), (300, (-10, -46, 0))])
    # rubbing wobble while washing the hair
    wob = 0.0
    if 160 <= f < 276:
        wob = math.sin((f - 160) * 0.85)
    cc.pose_joint(b, "shoulder_R", (sR[0] + 4 * wob, sR[1] + 7 * wob, sR[2]))
    cc.pose_joint(b, "fore_R", (fR[0] - 8 * wob, fR[1] + 6 * wob, fR[2]))
    # head turns: glances toward the door side (camera-left) at the sound, looks up at Nana in R4
    hy = keys(f, [(1, 0), (36, 0), (46, 14), (64, 14), (120, 14), (136, 0), (150, -10), (166, 0), (192, 0), (210, 0), (300, 0)])
    hp = keys(f, [(1, 0), (192, -8), (205, -12), (236, -12), (266, 0), (276, 12), (300, 14)])
    cc.pose_joint(b, "head", (hp, 0, hy))
    cc.set_canonical_face(b, brian_face(f))
    # wet skin
    return b


def update_props(f, st):
    b = st["brian"]
    pp, pc = st["phone_p"], st["phone_c"]
    fore = b["fore_R"]
    hl = st["hand_local"]["brian_R"]
    bpy.context.view_layer.update()
    # purple phone: in hand (R1), sinks into foam f44-62, hidden afterwards
    show_p = f < 66
    show_c = f >= 140
    for o, s in ((pp, show_p), (pc, show_c)):
        hide(o, not s)
    glow = st["phone_glow"]
    if show_p:
        sink = sstep(f, 46, 62)
        hand = fore.matrix_world @ hl
        put(pp, hand + Vector((0.07, -0.20, 0.07)), (-8, 0, 180), 1.9)
        if sink > 0:
            # blend the hand-attached pose down into the foam
            pos = pp.location.copy()
            tgt = Vector((-0.20, 0.12, FOAM_BASE - 0.32))
            pp.location = pos.lerp(tgt, sink)
        glow.location = pp.location + Vector((0.0, -0.20, 0.05))
        glow.data.energy = 14.0 * (1.0 - sstep(f, 40, 58))
    elif show_c:
        hand = fore.matrix_world @ hl
        wob = math.sin((f - 160) * 0.85) if 160 <= f < 276 else 0.0
        put(pc, hand + Vector((0.01 * wob, -0.14, -0.08)), (-18, 8 * wob, 180), 1.9)
        glow.location = pc.location + Vector((0.0, -0.25, 0.0))
        glow.data.energy = 3.0 * sstep(f, 150, 175)
    else:
        glow.data.energy = 0.0
    # plop foam over the sunken phone
    for o, dx, dy, r in st["plop"]:
        s = sstep(f, 52, 62) * (1.0 - sstep(f, 138, 146))
        if s <= 0.01:
            o.hide_render = True
            o.hide_viewport = True
            continue
        o.hide_render = False
        o.hide_viewport = False
        put(o, (-0.20 + dx, -0.02 + dy, FOAM_BASE - 0.06 + 0.02 * s), scale=r * s)
    # duck bobs on the foam, camera-right front
    bob = 0.006 * math.sin(f * 0.11)
    put(st["duck"], (0.27, -0.45, foam_surface(0.27, -0.45) + 0.045 + bob), (0, 0, 205 + 6 * math.sin(f * 0.07)))
    # head foam grows during the washing
    st["head_foam"].update(sstep(f, 158, 205))


def update_nana(f, st):
    n = st["nana"]
    pose_all_zero(n)
    visible = f >= 82
    if visible:
        n["world"].location = NANA_POS - Vector((0, 0, 0))
    # standing at the threshold, facing +X (toward the tub)
    n["world"].rotation_mode = "XYZ"
    n["world"].rotation_euler = Euler((0, 0, math.pi / 2), "XYZ")
    n["world"].location = NANA_POS
    lean = keys(f, [(82, 4), (119, 8), (237, 8), (300, 8)])
    cc.pose_joint(n, "lean", (lean, 0, 0))
    cc.pose_joint(n, "head", (keys(f, [(82, 0), (100, -4), (119, 6), (237, 6), (266, 2)]), 0, keys(f, [(82, 8), (119, -4), (266, -4)])))
    # mug hand (her left, camera side) at waist; other arm hangs
    cc.pose_joint(n, "shoulder_L", (-35, 0, 10))
    cc.pose_joint(n, "fore_L", (-75, 0, 0))
    cc.pose_joint(n, "shoulder_R", (-6, 0, -8))
    cc.set_canonical_face(n, nana_face(f))
    hide(n["world"], f < 82)
    mug = st["mug"]
    hide(mug, f < 82)
    if f >= 82:
        bpy.context.view_layer.update()
        attach(mug, n["fore_L"], st["hand_local"]["nana_L"], (-90, 0, 0), 1.7)
    # door: closed until f70, swings open (outward, toward -X) by f84
    op = sstep(f, 70, 84)
    pv = st["door"]
    pv.rotation_mode = "XYZ"
    pv.rotation_euler = Euler((0, 0, math.radians(-72 * op)), "XYZ")
    st["nana_key"].data.energy = 180.0 if f >= 82 else 0.0


def aim(cam, loc, tgt, lens, fstop):
    cam.location = Vector(loc)
    d = Vector(tgt) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = d.length


def update_camera(f, st):
    cam = st["cam"]
    for name, f0, f1, c0, c1, fs in SHOTS:
        if f0 <= f <= f1:
            t = smoothstep((f - f0) / max(1.0, float(f1 - f0)))
            loc = tuple(lerp(a, b, t) for a, b in zip(c0[0], c1[0]))
            tgt = tuple(lerp(a, b, t) for a, b in zip(c0[1], c1[1]))
            lens = lerp(c0[2], c1[2], t)
            aim(cam, loc, tgt, lens, fs)
            cam.location += Vector((0.0015 * math.sin(f * 0.7), 0.0, 0.0015 * math.sin(f * 0.9)))
            fk = st["face_key"]
            fk.data.energy = 140.0 if name in ("R1", "R3", "R4", "R6") else 0.0
            return name
    return None


def update_frame(f, st):
    bpy.context.scene.frame_set(f)
    update_brian(f, st)
    update_nana(f, st)
    update_props(f, st)
    update_camera(f, st)


def stitch_board(frames_dir, frame_nums, out_path):
    files = ", ".join(f'"{frames_dir / f"board_{n:03d}.png"}"' for n in frame_nums)
    labels = ", ".join(f'"F{n:03d}"' for n in frame_nums)
    cols, rows = 7, 2
    ps = f'''
Add-Type -AssemblyName System.Drawing
$files = @({files}); $labels = @({labels})
$cols = {cols}; $rows = {rows}; $tw = 270; $th = 480
$bmp = New-Object System.Drawing.Bitmap ($cols*$tw), ($rows*$th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18,18,22))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
$bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185,0,0,0))
for ($i=0; $i -lt $files.Count; $i++) {{
  if (Test-Path $files[$i]) {{
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $cx = ($i % $cols)*$tw; $cy = [math]::Floor($i / $cols)*$th
    $g.DrawImage($img, $cx, $cy, $tw, $th)
    $g.FillRectangle($bg, $cx+6, $cy+6, 70, 26)
    $g.DrawString($labels[$i], $font, [System.Drawing.Brushes]::Yellow, $cx+10, $cy+7)
    $img.Dispose()
  }}
}}
$bmp.Save("{out_path}", [System.Drawing.Imaging.ImageFormat]::Png)
'''
    p = PROJECT_DIR / "_stitch_board.ps1"
    p.write_text(ps, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(p)], check=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["board", "render"], default="board")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--pct", type=int, default=100)
    ap.add_argument("--spp", type=int, default=0)
    ap.add_argument("--tag", type=str, default="")
    args = ap.parse_args(argv)
    board = args.mode == "board"
    st = setup_scene(board)
    scn = bpy.context.scene
    scn.render.resolution_percentage = args.pct
    if args.cpu:
        scn.cycles.device = "CPU"
        scn.cycles.denoiser = "OPENIMAGEDENOISE"
    if args.spp:
        scn.cycles.samples = args.spp
    if args.frames:
        frames = [int(x) for x in args.frames.split(",") if x.strip()]
    elif board:
        frames = BOARD_FRAMES
    else:
        frames = list(range(args.start, args.end + 1))
    out_dir = PROJECT_DIR / ("board" if board else "frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    pre = "board" if board else "frame"
    for i, f in enumerate(frames, 1):
        of = out_dir / (f"{pre}_{f:03d}{args.tag}.png")
        if (not board) and (not args.frames) and of.exists() and of.stat().st_size > 20000:
            continue
        update_frame(f, st)
        bpy.context.scene.render.filepath = str(of)
        bpy.ops.render.render(write_still=True)
        print(f"[{args.mode}] {i}/{len(frames)} -> {of.name}", flush=True)
    if board and not args.frames:
        stitch_board(out_dir, BOARD_FRAMES, PROJECT_DIR / "board_sheet.png")


if __name__ == "__main__":
    main()
