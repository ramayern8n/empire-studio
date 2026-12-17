"""Empire Studios Funny Remix - "Brian Just Wanted A Quiet Walk" (bath-flood remix, Empire Cinema 2.5).

Hook = the real clip (0.00-3.867 s, kept with its ORIGINAL audio).  This file renders the 3D half (320 frames @ 30 fps = 10.67 s)
that replaces the Roblox "Bacon" part beat by beat, with Brian + real stair-hall set + real fluid-look water.

Usage (blender -b -P animate_bath_flood.py -- ARGS):
  --mode board                 12 key frames @ 540x960 -> board_sheet.png
  --mode render [--start N --end M | --frames a,b,c]   full 1080x1920 frames -> frames/frame_####.png
"""
import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, noise as mnoise

STUDIO_ROOT = Path(r"C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "brian_bath_flood"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed  # noqa: E402
import canonical_cast as cc  # noqa: E402
import sculta_props as sp  # noqa: E402

TOTAL_FRAMES = 320
BOARD_FRAMES = [20, 56, 70, 100, 112, 128, 136, 142, 150, 160, 176, 196, 226, 246, 262, 300]
RISE, RUN, STEPS = 0.18, 0.26, 15
TOP_Y, TOP_Z, BACK_Y = RUN * STEPS, RISE * STEPS, 5.40
SLOPE = RISE / RUN
STAIR_X = -0.48
WIN_Y = -3.20
BRIAN_STEP_STOP = 8            # tread where Brian stops (y centre / z)
WATER_X0, WATER_X1, WATER_Y0, WATER_Y1 = -1.08, 4.88, -3.18, 5.38

# shot boundaries (3D frame numbers)
SH_A, SH_B, SH_C, SH_D, SH_E, SH_F, SH_G, SH_H, SH_I, SH_J = 1, 61, 88, 121, 137, 149, 164, 192, 225, 262


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def sstep(f, f0, f1):
    return smoothstep((f - f0) / float(f1 - f0))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def stair_tread_y(n):
    return RUN * (n - 0.5)


def stair_surface_z(y):
    """Walkable height at stair depth y (treads), clamped to the room/landing."""
    if y <= 0:
        return 0.0
    if y >= TOP_Y:
        return TOP_Z
    return RISE * (math.floor(y / RUN) + 1)


def stair_body_z(y):
    """Smooth root height while walking down (plateau on each tread, quick drop in the second half)."""
    if y <= 0:
        return 0.0
    if y >= TOP_Y:
        return TOP_Z
    u = y / RUN
    n = math.floor(u) + 1
    fr = u - math.floor(u)
    return RISE * n + RISE * (1.0 - smoothstep((1.0 - fr) / 0.5))


# ------------------------------------------------------------------ materials
def _principled(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    return b


def make_water_mat(name="FW_Water"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = _principled(nt, **{"Base Color": (0.82, 0.96, 0.98, 1), "Roughness": 0.02, "IOR": 1.333, "Transmission Weight": 1.0})
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.45, 0.88, 0.95, 1)
    vol.inputs["Density"].default_value = 0.55
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 5.5
    nz.inputs["Detail"].default_value = 4.0
    nz.name = "WaterNoise"
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_foam_mat(name="FW_Foam"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = _principled(nt, **{"Base Color": (0.97, 0.98, 0.99, 1), "Roughness": 0.28, "Subsurface Weight": 0.35, "Transmission Weight": 0.12})
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.5, 0.8, 1.0)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14.0
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def make_droplet_mat(name="FW_Droplet"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = _principled(nt, **{"Base Color": (0.92, 0.98, 1.0, 1), "Roughness": 0.03, "IOR": 1.333, "Transmission Weight": 1.0})
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_stairfilm_mat(name="FW_StairFilm"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.6, 1.3, 1.3)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.name = "FilmNoise"
    nz.inputs["Scale"].default_value = 7.0
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    # coverage: amt in [0,1] -> threshold
    amt = nt.nodes.new("ShaderNodeValue")
    amt.name = "FilmAmt"
    amt.outputs[0].default_value = 0.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.name = "FilmCover"
    mr.inputs["From Min"].default_value = 0.30
    mr.inputs["From Max"].default_value = 0.60
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    cov_thr = nt.nodes.new("ShaderNodeMath")
    cov_thr.operation = "MULTIPLY"
    cov_thr.inputs[1].default_value = 1.0
    nt.links.new(mr.outputs["Result"], cov_thr.inputs[0])
    # final coverage factor = clamp(coverage + amt*1.6 - 0.6)
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.use_clamp = True
    nt.links.new(cov_thr.outputs[0], add.inputs[0])
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    mul_a.inputs[1].default_value = 1.8
    nt.links.new(amt.outputs[0], mul_a.inputs[0])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.75
    nt.links.new(mul_a.outputs[0], sub.inputs[0])
    nt.links.new(sub.outputs[0], add.inputs[1])
    # foam streak mask
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.noise_dimensions = "4D"
    nz2.name = "FilmNoise2"
    nz2.inputs["Scale"].default_value = 11.0
    nz2.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], nz2.inputs["Vector"])
    ramp2 = nt.nodes.new("ShaderNodeMapRange")
    ramp2.inputs["From Min"].default_value = 0.40
    ramp2.inputs["From Max"].default_value = 0.55
    nt.links.new(nz2.outputs["Fac"], ramp2.inputs["Value"])
    clear = _principled(nt, **{"Base Color": (0.85, 0.97, 0.98, 1), "Roughness": 0.03, "IOR": 1.333, "Transmission Weight": 1.0})
    foam = _principled(nt, **{"Base Color": (0.98, 0.99, 1.0, 1), "Roughness": 0.3, "Subsurface Weight": 0.3})
    mix_f = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp2.outputs["Result"], mix_f.inputs["Fac"])
    nt.links.new(clear.outputs["BSDF"], mix_f.inputs[1])
    nt.links.new(foam.outputs["BSDF"], mix_f.inputs[2])
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_c = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(add.outputs[0], mix_c.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_c.inputs[1])
    nt.links.new(mix_f.outputs["Shader"], mix_c.inputs[2])
    nt.links.new(mix_c.outputs["Shader"], out.inputs["Surface"])
    return m


def make_caustic_mat(name="FW_Caustics"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.name = "CausticVoronoi"
    vo.voronoi_dimensions = "4D"
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 4.6
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.04
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "CausticEmit"
    em.inputs["Color"].default_value = (0.65, 0.98, 1.0, 1)
    em.inputs["Strength"].default_value = 1.4
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def make_note_mat(name, img_path):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 7.0
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ dynamic objects
def hide(o, hidden=True):
    if o is None:
        return
    o.hide_render = hidden
    o.hide_viewport = hidden
    for ch in o.children_recursive:
        ch.hide_render = hidden
        ch.hide_viewport = hidden


def append_collection(blend_path, col_name):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        if col_name in src.collections:
            dst.collections = [col_name]
    for c in dst.collections:
        if c and c.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(c)
    return bpy.data.collections.get(col_name)


class FloodWater:
    """Closed water body (volume absorption) with a numpy-animated top surface."""
    NX, NY, DEPTH = 118, 96, 1.2

    def __init__(self, col):
        nx, ny = self.NX, self.NY
        xs = np.linspace(WATER_X0, WATER_X1, nx + 1)
        ys = np.linspace(WATER_Y0, WATER_Y1, ny + 1)
        self.X, self.Y = np.meshgrid(xs, ys, indexing="ij")
        top = [(float(self.X[i, j]), float(self.Y[i, j]), 0.0) for i in range(nx + 1) for j in range(ny + 1)]
        self.n_top = len(top)
        verts = list(top)
        faces = []
        idx = lambda i, j: i * (ny + 1) + j
        for i in range(nx):
            for j in range(ny):
                faces.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
        # skirt + bottom (coarse): 4 corners lowered
        z = -self.DEPTH
        c = {}
        for key, (x, y) in {"00": (WATER_X0, WATER_Y0), "10": (WATER_X1, WATER_Y0), "11": (WATER_X1, WATER_Y1), "01": (WATER_X0, WATER_Y1)}.items():
            c[key] = len(verts)
            verts.append((x, y, z))
        # side walls need matching top boundary vertices: build strips along each boundary
        def strip(boundary_idx, k0, k1):
            for a, b in zip(boundary_idx[:-1], boundary_idx[1:]):
                pass
        # bottom vertices per boundary vertex (so sides stay watertight)
        bot = {}
        def bottom_of(vi):
            if vi not in bot:
                x, y, _ = verts[vi]
                bot[vi] = len(verts)
                verts.append((x, y, z))
            return bot[vi]
        edge_lists = [
            [idx(i, 0) for i in range(nx + 1)],                 # y min
            [idx(nx, j) for j in range(ny + 1)],                # x max
            [idx(i, ny) for i in range(nx, -1, -1)],            # y max
            [idx(0, j) for j in range(ny, -1, -1)],             # x min
        ]
        for el in edge_lists:
            for a, b in zip(el[:-1], el[1:]):
                faces.append((a, bottom_of(a), bottom_of(b), b))
        # bottom cap: one big polygon from the corner bottom verts of the boundary loop
        loop = []
        for el in edge_lists:
            loop.extend(bottom_of(v) for v in el[:-1])
        faces.append(tuple(loop[::-1]))
        me = bpy.data.meshes.new("FloodWaterMesh")
        me.from_pydata(verts, [], faces)
        me.update()
        me.validate(verbose=False)
        bm2 = bmesh.new()
        bm2.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
        bm2.to_mesh(me)
        bm2.free()
        self.mesh = me
        self.base = np.array([v for v in verts], dtype=np.float32)
        self.obj = bpy.data.objects.new("Flood_Water", me)
        col.objects.link(self.obj)
        me.materials.append(make_water_mat())
        for p in me.polygons:
            p.use_smooth = True
        self.obj.visible_shadow = True

    def update(self, level, f):
        arr = self.base.copy()
        X, Y = self.X.ravel(), self.Y.ravel()
        t = f / 30.0
        calm = 1.0
        z = np.zeros_like(X)
        # ambient swell (strong while the flood roars, calmer later)
        roar = 1.0 - 0.55 * sstep(f, 200, 262)
        for (kx, ky, w, a) in ((1.9, 1.1, 2.6, 0.022), (-1.3, 2.4, 3.3, 0.018), (3.4, -0.9, 4.4, 0.010), (0.7, 3.8, 5.3, 0.008)):
            z += a * roar * np.sin(kx * X + ky * Y + w * t)
        # flow-in disturbance around the stair foot and the bore running into the room
        dist_foot = np.sqrt((X + 0.3) ** 2 + (Y - 0.4) ** 2)
        z += 0.05 * roar * np.exp(-dist_foot * 0.9) * np.sin(7.0 * dist_foot - 9.0 * t) * sstep(f, 150, 175)
        # landing splash ring (Brian)
        for (f0, cx, cy, amp) in ((190, 0.7, -0.85, 0.10), (236, 1.2, -1.0, 0.07), (251, 1.2, -1.0, 0.045)):
            tt = (f - f0) / 30.0
            if tt > 0:
                r = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
                front = 1.6 * tt
                z += amp * np.exp(-((r - front) ** 2) / 0.09) * np.cos(11.0 * (r - front)) * math.exp(-1.1 * tt)
        # raft wake / bobbing zone and general surface chop
        z *= (0.25 + 0.75 * clamp(level / 0.4))
        arr[: self.n_top, 2] = z.astype(np.float32)
        self.mesh.vertices.foreach_set("co", arr.ravel())
        self.mesh.update()
        self.obj.location = Vector((0, 0, level))
        nz = self.mesh.materials[0].node_tree.nodes["WaterNoise"]
        nz.inputs["W"].default_value = f * 0.045

    def surface_z(self, x, y, f, level):
        """Approximate surface height (used to float props)."""
        t = f / 30.0
        roar = 1.0 - 0.55 * sstep(f, 200, 262)
        z = 0.0
        for (kx, ky, w, a) in ((1.9, 1.1, 2.6, 0.022), (-1.3, 2.4, 3.3, 0.018), (3.4, -0.9, 4.4, 0.010), (0.7, 3.8, 5.3, 0.008)):
            z += a * roar * math.sin(kx * x + ky * y + w * t)
        return level + z * (0.25 + 0.75 * clamp(level / 0.4))


class SprayPool:
    def __init__(self, col, n=520):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        me = bpy.data.meshes.new("SprayMesh")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        self.foam = make_foam_mat()
        self.drop = make_droplet_mat()
        me.materials.append(self.foam)
        self.items = []
        for i in range(n):
            o = bpy.data.objects.new(f"Spray_{i:03d}", me)
            col.objects.link(o)
            o.data = me
            o.hide_render = True
            o.hide_viewport = True
            o.material_slots[0].link = "OBJECT"
            self.items.append({"obj": o, "f0": -999, "life": 0, "p0": Vector(), "v": Vector(), "size": 0.05, "mat": None})
        self.cursor = 0
        self.rng = random.Random(11)
        self.mats = {}

    def emit(self, f0, origin, direction, speed, n, spread=0.5, size=(0.025, 0.07), life=(14, 30), foam_ratio=0.65, area=(0, 0, 0)):
        d = Vector(direction).normalized()
        for _ in range(n):
            it = self.items[self.cursor % len(self.items)]
            self.cursor += 1
            r = self.rng
            v = (d + Vector((r.uniform(-spread, spread), r.uniform(-spread, spread), r.uniform(-spread * 0.7, spread * 1.1)))).normalized() * speed * r.uniform(0.5, 1.25)
            it["f0"] = f0 + r.randint(0, 2)
            it["life"] = r.uniform(*life)
            it["p0"] = Vector(origin) + Vector((r.uniform(-area[0], area[0]), r.uniform(-area[1], area[1]), r.uniform(-area[2], area[2])))
            it["v"] = v
            it["size"] = r.uniform(*size)
            it["mat"] = "foam" if r.random() < foam_ratio else "drop"
            it["obj"].material_slots[0].material = self.foam if it["mat"] == "foam" else self.drop

    def update(self, f):
        for it in self.items:
            o = it["obj"]
            t = (f - it["f0"]) / 30.0
            if t < 0 or t * 30.0 > it["life"]:
                o.hide_render = True
                o.hide_viewport = True
                continue
            p = it["p0"] + it["v"] * t + Vector((0, 0, -4.9 * t * t))
            life_t = t * 30.0 / it["life"]
            sc = it["size"] * (1.0 - 0.75 * smoothstep((life_t - 0.55) / 0.45)) * (0.4 + 0.6 * min(1.0, t * 12))
            o.location = p
            o.scale = (sc, sc, sc)
            o.hide_render = False
            o.hide_viewport = False


class Blob:
    """Noisy foam mass (icosphere) used for the water wall."""
    def __init__(self, col, name, seed):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        me = bpy.data.meshes.new(name + "_mesh")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(make_foam_mat(f"FW_Foam_{name}"))
        self.obj = bpy.data.objects.new(name, me)
        col.objects.link(self.obj)
        self.base = np.array([tuple(v.co) for v in me.vertices], dtype=np.float32)
        self.seed = seed
        self.mesh = me

    def update(self, f, center, scale, rot_z=0.0, rot_x=0.0, amp=0.22):
        t = f * 0.07 + self.seed
        out = np.empty_like(self.base)
        for i, b in enumerate(self.base):
            n = mnoise.noise(Vector((float(b[0]) * 1.1 + t, float(b[1]) * 1.1 - t * 0.6, float(b[2]) * 1.1 + self.seed)))
            n2 = mnoise.noise(Vector((float(b[0]) * 3.2 - t * 1.3, float(b[1]) * 3.2, float(b[2]) * 3.2 + t)))
            k = 1.0 + amp * n + amp * 0.30 * n2
            out[i] = b * k
        self.mesh.vertices.foreach_set("co", out.ravel())
        self.mesh.update()
        self.obj.location = Vector(center)
        self.obj.scale = scale
        self.obj.rotation_euler = Euler((rot_x, 0, rot_z), "XYZ")
        hide(self.obj, False)


class ClumpPool:
    """Bubbly foam: many overlapping spheres that travel with each surge blob (reads as white water, not as a rock)."""
    def __init__(self, col, per_group=64, groups=3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        me = bpy.data.meshes.new("ClumpMesh")
        bm.to_mesh(me)
        bm.free()
        for v in me.vertices:
            k = 1.0 + 0.30 * mnoise.noise(v.co * 1.7) + 0.12 * mnoise.noise(v.co * 5.0)
            v.co = v.co * k
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(make_foam_mat("FW_Foam_Clump"))
        rng = random.Random(23)
        self.items = []
        for g in range(groups):
            for i in range(per_group):
                o = bpy.data.objects.new(f"Clump_{g}_{i:02d}", me)
                col.objects.link(o)
                o.hide_render = True
                o.hide_viewport = True
                while True:
                    v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1)))
                    if v.length <= 1.0:
                        break
                o.rotation_euler = (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
                self.items.append({"obj": o, "g": g, "off": v, "r": rng.choice((0.05, 0.07, 0.09, 0.12, 0.15, 0.2, 0.24)) * rng.uniform(0.8, 1.2), "ph": rng.uniform(0, 6.28), "asp": (rng.uniform(0.8, 1.35), rng.uniform(0.8, 1.35), rng.uniform(0.7, 1.1))})

    def update(self, f, groups):
        for it in self.items:
            gr = groups[it["g"]]
            o = it["obj"]
            if gr is None:
                o.hide_render = True
                o.hide_viewport = True
                continue
            c, (sx, sy, sz), k = gr
            wob = Vector((math.sin(f * 0.37 + it["ph"]), math.sin(f * 0.29 + it["ph"] * 1.3), math.sin(f * 0.43 + it["ph"] * 0.7))) * 0.03
            o.location = Vector(c) + Vector((it["off"].x * sx, it["off"].y * sy, it["off"].z * sz)) * 0.95 + wob
            r = it["r"] * k * (0.85 + 0.3 * math.sin(f * 0.5 + it["ph"]))
            a = it["asp"]
            o.scale = (r * a[0], r * a[1], r * a[2])
            o.hide_render = False
            o.hide_viewport = False


def build_stair_film(col):
    contour = [(BACK_Y, TOP_Z + 0.012), (TOP_Y, TOP_Z + 0.012)]
    for k in range(STEPS, 0, -1):
        y0 = RUN * (k - 1)
        contour.append((y0 - 0.047, RISE * k + 0.012))
        contour.append((y0 - 0.047, RISE * (k - 1) + 0.012))
    contour.append((-0.20, 0.012))
    x0, x1 = -1.04, 0.05
    verts, faces = [], []
    for (y, z) in contour:
        verts.append((x0, y, z))
        verts.append((x1, y, z))
    for i in range(len(contour) - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        faces.append((a, b, c, d))
    me = bpy.data.meshes.new("StairFilmMesh")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new("Stair_Film", me)
    col.objects.link(ob)
    me.materials.append(make_stairfilm_mat())
    return ob


# ------------------------------------------------------------------ scene
def find_skin_mat(char):
    head = char.get("head")
    if not head:
        return None
    for ch in head.children:
        if ch.type == "MESH" and ch != char.get("face_shell") and ch.data and ch.data.materials:
            return ch.data.materials[0]
    return None


def set_wet(mat, wet):
    if not mat or not mat.use_nodes:
        return
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b:
        b.inputs["Roughness"].default_value = lerp(0.44, 0.14, wet)
        if "Coat Weight" in b.inputs:
            b.inputs["Coat Weight"].default_value = lerp(0.0, 0.9, wet)
            b.inputs["Coat Roughness"].default_value = 0.05


def setup_scene(board_mode):
    ed.clear_scene()
    if board_mode:
        ed.setup_render_gpu(engine="CYCLES", width=540, height=960, samples=22, exposure=0.10, look="AgX - Punchy", motion_blur=False)
    else:
        ed.setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=30, exposure=0.10, look="AgX - Punchy", motion_blur=False)
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.035 if not board_mode else 0.05
    sc.cycles.max_bounces = 7
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 7
    sc.cycles.transparent_max_bounces = 10
    sc.cycles.sample_clamp_indirect = 6.0

    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.15, rot_z_deg=200.0, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.15, bloom_strength=0.30, bloom_size=0.6, chroma_disp=0.002)

    append_collection(ed.SETS_DIR / "flood_house.blend", "Set_FloodHouse")

    # lights
    sun = ed.add_sun_light("Sun_Window", (52, 0, 14), energy=4.2, angle_deg=1.6, color=(1.0, 0.94, 0.82))
    ed.add_area_light("Fill_StairCeiling", (-0.2, 1.8, 5.0), (-0.45, 1.8, 1.4), energy=380, size=2.6, color=(1.0, 0.95, 0.88))
    ed.add_area_light("Fill_Landing", (-0.45, 4.6, 4.8), (-0.45, 4.2, 2.8), energy=260, size=1.6, color=(1.0, 0.92, 0.8))
    ed.add_area_light("Fill_LivingTop", (2.2, 0.8, 5.1), (2.0, 0.0, 0.8), energy=520, size=3.2, color=(0.96, 0.97, 1.0))
    ed.add_area_light("Bath_DoorGlow", (-0.45, 7.2, 4.4), (-0.45, 5.3, 3.4), energy=900, size=1.8, color=(1.0, 0.96, 0.9))
    face_key = ed.add_area_light("Key_Face", (1.9, 3.3, 3.2), (1.2, -1.0, 1.4), energy=0.0, size=1.4, color=(1.0, 0.93, 0.84))
    face_key2 = ed.add_area_light("Key_FaceA", (-0.5, -1.6, 2.4), (STAIR_X, 2.2, 2.4), energy=0.0, size=1.2, color=(1.0, 0.92, 0.82))

    act = bpy.data.collections.new("Actors")
    sc.collection.children.link(act)
    brian = cc.load_canonical_character("brian", expression="hum", location=(STAIR_X, stair_tread_y(12), RISE * 12), rot_z_deg=0.0, scale=0.30, col_name=act.name)
    hair = cc.enable_hair_motion(brian, wind_amp=0.03, speed=0.2, seed=5)

    duck = sp.load_prop("prop_rubber_duck", act, location=(0, 0, 0), scale=1.35, instance_name="Hero_Duck")
    raft = sp.load_prop("prop_flood_raft", act, location=(0, 0, 0), scale=1.0, instance_name="Hero_Raft")
    pengs = []
    for i in range(3):
        pengs.append(sp.load_prop("pet_flood_penguin", act, location=(0, 0, 0), scale=1.0, instance_name=f"Hero_Penguin_{i}"))
    oar = sp.load_prop("prop_flood_oar", act, location=(0, 0, 0), scale=1.0, instance_name="Hero_Oar")

    fx = bpy.data.collections.new("Water_FX")
    sc.collection.children.link(fx)
    water = FloodWater(fx)
    spray = SprayPool(fx)
    blobs = [Blob(fx, f"Surge_{i}", 1.7 * i + 0.3) for i in range(3)]
    clumps = ClumpPool(fx)
    film = build_stair_film(fx)
    caustic = bpy.data.objects.new("Caustic_Floor", bpy.data.meshes.new("CausticMesh"))
    cm = caustic.data
    cm.from_pydata([(-1.05, -3.15, 0.022), (4.85, -3.15, 0.022), (4.85, 5.35, 0.022), (-1.05, 5.35, 0.022)], [], [(0, 1, 2, 3)])
    cm.update()
    cm.materials.append(make_caustic_mat())
    fx.objects.link(caustic)
    caustic.visible_shadow = False

    notes = []
    for i in range(6):
        nm = make_note_mat(f"Note_{i % 2}", PROJECT_DIR / "textures" / f"note{1 + i % 2}.png")
        me = bpy.data.meshes.new(f"NoteMesh_{i}")
        me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
        me.update()
        uv = me.uv_layers.new(name="UVMap")
        for li, uvv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[li].uv = uvv
        me.materials.append(nm)
        o = bpy.data.objects.new(f"Note_{i}", me)
        act.objects.link(o)
        o.visible_shadow = False
        notes.append(o)

    door = bpy.data.objects.get("Door_Bath")
    cam = ed.create_camera("Cam_Main", (STAIR_X, 0.2, 2.0), (STAIR_X, 2.0, 2.2), lens=38.0, dof_fstop=3.2, dof_dist=2.2)

    st = {"brian": brian, "hair": hair, "duck": duck, "raft": raft, "pengs": pengs, "oar": oar, "water": water, "spray": spray, "blobs": blobs, "clumps": clumps,
          "film": film, "caustic": caustic, "notes": notes, "door": door, "cam": cam, "comp": comp, "sun": sun, "face_key": face_key,
          "face_key2": face_key2, "skin": find_skin_mat(brian), "bath_glow": bpy.data.objects.get("Bath_DoorGlow")}
    schedule_events(st)
    return st


def schedule_events(st):
    sp_ = st["spray"]
    # foot splashes on the wet steps (macro shot): emit exactly where the planted foot is
    brian = st["brian"]
    for ff in (66, 77):
        bpy.context.scene.frame_set(ff)
        update_brian(ff, st, None)
        bpy.context.view_layer.update()
        pts = [brian["ankle_L"].matrix_world.translation.copy(), brian["ankle_R"].matrix_world.translation.copy()]
        low = min(pts, key=lambda q: q.z)
        sp_.emit(ff, Vector((low.x, low.y - 0.05, low.z - 0.05)), (0, -0.5, 1), 1.9, 24, spread=0.8, size=(0.012, 0.04), life=(12, 24), area=(0.07, 0.07, 0.01))
    # door bursts
    sp_.emit(131, Vector((STAIR_X, 5.35, 3.5)), (0, -1, -0.2), 4.5, 90, spread=0.65, size=(0.025, 0.09), life=(16, 34), area=(0.4, 0.1, 0.6))
    sp_.emit(139, Vector((STAIR_X, 4.7, 3.2)), (0, -1, 0.1), 4.0, 60, spread=0.7, size=(0.03, 0.1), life=(14, 30), area=(0.4, 0.2, 0.4))
    # moving crest along the stairs
    for f in range(140, 190, 2):
        y = max(-0.4, 5.4 - 0.2 * (f - 133)) if f < 150 else max(-0.4, stair_hit_y(f) + 0.5)
        sp_.emit(f, Vector((STAIR_X, y, stair_surface_z(max(y, 0)) + 0.35)), (0, -0.7, 1.0), 2.6, 7, spread=0.8, size=(0.02, 0.07), life=(12, 26), area=(0.4, 0.2, 0.1))
    # Brian impacts + landing
    for f in (153, 160, 168, 175, 182):
        bp = brian_tumble(f)[0]
        sp_.emit(f, bp, (0, -0.3, 1), 2.8, 22, spread=0.9, size=(0.025, 0.085), life=(12, 28), area=(0.2, 0.2, 0.2))
    sp_.emit(190, Vector((0.7, -0.9, 0.55)), (0, 0, 1), 3.4, 75, spread=0.85, size=(0.03, 0.10), life=(16, 34), area=(0.3, 0.3, 0.05))
    # head breaching + shaking water out of the hair
    sp_.emit(236, Vector((1.2, -1.0, 1.35)), (0, 0, 1), 2.2, 30, spread=1.0, size=(0.018, 0.06), life=(14, 26), area=(0.25, 0.25, 0.02))
    sp_.emit(247, Vector((1.2, -1.0, 1.55)), (0.4, 0.1, 0.3), 2.4, 20, spread=1.4, size=(0.015, 0.04), life=(12, 22), area=(0.25, 0.2, 0.1))
    sp_.emit(254, Vector((1.2, -1.0, 1.55)), (-0.4, 0.1, 0.3), 2.4, 18, spread=1.4, size=(0.015, 0.04), life=(12, 22), area=(0.25, 0.2, 0.1))


# ------------------------------------------------------------------ choreography
def stair_hit_y(f):
    """Y of Brian's centre while being carried down the stairs (starts mid-stairs at f150)."""
    t = clamp((f - 150) / 36.0)
    y0 = stair_tread_y(BRIAN_STEP_STOP)
    return lerp(y0, -0.15, t ** 1.15)


def brian_tumble(f):
    """Returns (centre world position, euler xyz rad) while Brian is washed down the stairs into the room."""
    y0 = stair_tread_y(BRIAN_STEP_STOP)
    t = clamp((f - 150) / 36.0)
    if f < 150:
        return Vector((STAIR_X, y0, RISE * BRIAN_STEP_STOP + 0.85)), (0.0, 0.0, math.pi)
    if t < 0.82:  # sliding / tumbling on the stairs
        u = t / 0.82
        y = lerp(y0, 0.0, u ** 1.1)
        z = SLOPE * y + 0.45 + 0.35 * abs(math.sin(u * math.pi * 3.4)) * (1 - u * 0.5)
        x = STAIR_X + 0.22 * math.sin(u * 7.0)
        rx = -math.radians(560) * (u ** 1.05)
        rz = math.pi + 0.5 * math.sin(u * 5.0)
        return Vector((x, y, z)), (rx, 0.18 * math.sin(u * 9.0), rz)
    # flying off the bottom and splashing into the room
    u = (t - 0.82) / 0.18
    x = lerp(STAIR_X, 0.7, u)
    y = lerp(0.0, -0.9, u)
    z = lerp(0.45, 0.30, u) + 0.35 * math.sin(u * math.pi)
    rx = -math.radians(560) - math.radians(120) * u
    return Vector((x, y, z)), (rx, 0.0, math.pi + 0.5 * math.sin(5.0) + 0.5 * u)


def water_level(f):
    if f < 152:
        return 0.0
    if f < 192:
        return lerp(0.0, 0.62, ease_out((f - 152) / 40.0))
    if f < 226:
        return lerp(0.62, 1.02, smoothstep((f - 192) / 34.0))
    if f < 262:
        return lerp(1.02, 1.17, smoothstep((f - 226) / 36.0))
    return 1.17 + 0.010 * math.sin((f - 262) * 0.07)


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


def hum_face(f):
    return "hum2" if (f // 5) % 2 else "hum"


def walk_state(f):
    """Brian strolling down the stairs (shots A/B). Returns step index (float) along the stairs."""
    n0, n1 = 12.0, BRIAN_STEP_STOP
    t = clamp((f - 1) / 87.0)
    # slight ease at the end (he feels the water)
    return lerp(n0, n1, t * (1.0 - 0.10 * t))


def update_brian(f, st, cam_dir):
    b = st["brian"]
    pose_all_zero(b)
    skin = st["skin"]
    wet = clamp((f - 150) / 40.0) if f >= 150 else 0.0
    set_wet(skin, wet)
    duck_in_hand = f < 128
    face = "hum"
    if f < SH_C:
        n = walk_state(f)
        y = RUN * (n - 0.5)
        z = stair_body_z(y) + 0.02 * math.sin(f * 0.5)
        ph = math.pi * (12.0 - n) * 1.0
        s = math.sin(ph)
        amp = 1.0 if f < 80 else lerp(1.0, 0.0, clamp((f - 80) / 8.0))
        cc.pose_joint(b, "hip_L", (s * 22 * amp, 0, 0))
        cc.pose_joint(b, "hip_R", (-s * 22 * amp, 0, 0))
        cc.pose_joint(b, "knee_L", (max(0.0, -s) * 34 * amp, 0, 0))
        cc.pose_joint(b, "knee_R", (max(0.0, s) * 34 * amp, 0, 0))
        cc.pose_joint(b, "shoulder_L", (-s * 12 * amp, 0, 6))
        cc.pose_joint(b, "fore_L", (-10, 0, 0))
        cc.pose_joint(b, "shoulder_R", (-22, 0, -6))
        cc.pose_joint(b, "fore_R", (-46, 0, 0))
        cc.pose_joint(b, "head", (0, 4 * math.sin(f * 0.11), 3 * math.sin(f * 0.19)))
        cc.pose_joint(b, "lean", (2.0 * math.sin(ph * 2.0), 0, 0))
        cc.pose_joint(b, "upper", (0, 0, 3.0 * s))
        place_body(b, Vector((STAIR_X + 0.03 * s, y, z + 0.82)), (0, 0, 0))
        face = hum_face(f)
        if f >= 76:
            face = "worried" if f >= 80 else hum_face(f)
    elif f < SH_D:
        y = stair_tread_y(BRIAN_STEP_STOP)
        z = RISE * BRIAN_STEP_STOP
        k = f - SH_C
        pitch = 30 * sstep(f, SH_C, SH_C + 8) * (1 - sstep(f, SH_C + 14, SH_C + 24))   # looks down at the foot
        cc.pose_joint(b, "head", (pitch, 0, 0))
        cc.pose_joint(b, "shoulder_R", (-22, 0, -6))
        cc.pose_joint(b, "fore_R", (-46, 0, 0))
        cc.pose_joint(b, "shoulder_L", (-8, 0, 8))
        cc.pose_joint(b, "fore_L", (-10, 0, 0))
        cc.pose_joint(b, "lean", (-3 * sstep(f, SH_C + 22, SH_C + 28), 0, 0))
        cc.pose_joint(b, "hip_L", (4, 0, 2))
        cc.pose_joint(b, "hip_R", (-4, 0, -2))
        place_body(b, Vector((STAIR_X, y, z + 0.82 + 0.004 * math.sin(f))), (0, 0, 0))
        if f < SH_C + 14:
            face = "worried"
        elif f < SH_C + 22:
            face = "surprised"
        else:
            face = "hollowShock" if (f // 3) % 2 == 0 else "surprised"
    elif f < 150:
        # turned to face upstairs: shocked, one hand up to stop the wave
        y = stair_tread_y(BRIAN_STEP_STOP)
        z = RISE * BRIAN_STEP_STOP
        cc.pose_joint(b, "head", (-6, 0, 0))
        up = sstep(f, SH_D + 4, SH_E + 4)
        cc.pose_joint(b, "shoulder_L", (-95 * up, 0, 12 * up))
        cc.pose_joint(b, "fore_L", (-20 * up, 0, 0))
        cc.pose_joint(b, "shoulder_R", (-30, 0, -6))
        cc.pose_joint(b, "fore_R", (-30, 0, 0))
        cc.pose_joint(b, "lean", (-6 * up, 0, 0))
        cc.pose_joint(b, "knee_L", (10 * up, 0, 0))
        cc.pose_joint(b, "knee_R", (10 * up, 0, 0))
        place_body(b, Vector((STAIR_X, y, z + 0.82)), (0, 0, math.pi))
        face = "hollowShock"
    elif f < SH_H:
        center, eul = brian_tumble(f)
        k = (f - 150) / 36.0
        fl = f * 0.55
        cc.pose_joint(b, "shoulder_L", (-120 + 70 * math.sin(fl), 0, 40 + 30 * math.sin(fl * 0.8)))
        cc.pose_joint(b, "shoulder_R", (-100 + 80 * math.sin(fl + 2.0), 0, -40 - 25 * math.sin(fl * 1.2)))
        cc.pose_joint(b, "fore_L", (-30 * math.sin(fl * 1.1) - 20, 0, 0))
        cc.pose_joint(b, "fore_R", (-30 * math.sin(fl * 0.9 + 1) - 20, 0, 0))
        cc.pose_joint(b, "hip_L", (-30 * math.sin(fl + 1), 0, 10))
        cc.pose_joint(b, "hip_R", (30 * math.sin(fl), 0, -10))
        cc.pose_joint(b, "knee_L", (30 + 20 * math.sin(fl * 1.3), 0, 0))
        cc.pose_joint(b, "knee_R", (30 + 20 * math.sin(fl), 0, 0))
        cc.pose_joint(b, "head", (-10 * math.sin(fl), 0, 12 * math.sin(fl * 0.7)))
        if f >= 188:
            # sinks onto the floor face-up, slowly turning
            sink = sstep(f, 188, 205)
            center = Vector((0.7 + 0.5 * sstep(f, 190, 215), -0.9 - 0.12 * sstep(f, 190, 215), lerp(0.30, 0.20, sink)))
            eul = (-math.radians(680) - math.radians(20) * sink, 0.0, math.pi + 0.5 + 0.4 * sstep(f, 190, 230))
            fl2 = f * 0.14
            cc.pose_joint(b, "shoulder_L", (-70 + 14 * math.sin(fl2), 0, 50))
            cc.pose_joint(b, "shoulder_R", (-70 + 14 * math.sin(fl2 + 1), 0, -50))
            cc.pose_joint(b, "hip_L", (-14, 0, 14))
            cc.pose_joint(b, "hip_R", (-14, 0, -14))
        place_body(b, center, eul)
        face = "scream" if f < 186 else "knockedOut"
    elif f < SH_J:
        # rise: from lying under water to standing neck-deep; face breaches
        u = sstep(f, 222, 252)
        cx = lerp(1.2, 1.2, u)
        cy = -1.0
        lvl = water_level(f)
        # standing: centre at 0.82 (feet on floor, head above water)
        stand_c = Vector((1.2, -1.0, 0.82))
        lie_c = Vector((1.2, -1.02, 0.24))
        center = lie_c.lerp(stand_c, u)
        tilt = lerp(-math.radians(95), 0.0, u)
        ang = lerp(0.9, 0.0, u) + math.pi * 0.0
        # He rises facing the camera (camera is at +Y looking -Y => he must face +Y)
        yaw = lerp(math.pi + 0.9, math.pi, u)
        flail = 1.0 - u
        cc.pose_joint(b, "shoulder_L", (-40 * flail - 8, 0, 12 + 30 * flail))
        cc.pose_joint(b, "shoulder_R", (-40 * flail - 8, 0, -12 - 30 * flail))
        cc.pose_joint(b, "hip_L", (-8 * flail, 0, 6))
        cc.pose_joint(b, "hip_R", (-8 * flail, 0, -6))
        shake = 0.0
        if 244 <= f <= 262:
            shake = math.sin((f - 244) * 1.5) * 24 * (1 - (f - 244) / 20.0)
        cc.pose_joint(b, "head", (0, 0, shake))
        cc.pose_joint(b, "upper", (0, 0, shake * 0.35))
        place_body(b, center, (tilt, 0, yaw))
        face = "disgust" if f < 262 else "doneStare"
        if f < 232:
            face = "knockedOut"
    else:
        center = Vector((1.2, -1.0, 0.82))
        cc.pose_joint(b, "shoulder_L", (-8, 0, 10))
        cc.pose_joint(b, "shoulder_R", (-8, 0, -10))
        cc.pose_joint(b, "lean", (1.0 * math.sin(f * 0.05), 0, 0))
        cc.pose_joint(b, "head", (1.5 * math.sin(f * 0.04), 0, 0))
        place_body(b, center + Vector((0, 0, 0.012 * math.sin(f * 0.09))), (0, 0, math.pi))
        face = "doneStare"
        if f in (290, 291, 292):
            face = "deadpanFlat_blink" if False else "doneStare"
    cc.set_canonical_face(b, face, emit_strength=0.0)
    # hair life
    amp = 0.03
    for i, m in enumerate(st["hair"]):
        m.height = amp * (2.85 if i % 2 == 0 else 1.55)
    return duck_in_hand


def update_props(f, st, duck_in_hand):
    b = st["brian"]
    duck, raft, pengs, oar = st["duck"], st["raft"], st["pengs"], st["oar"]
    water = st["water"]
    lvl = water_level(f)
    # duck
    if duck_in_hand:
        hp = cc.get_hand_world_pos(b, "R")
        duck.location = hp + Vector((0.0, 0.0, 0.01))
        duck.rotation_euler = Euler((0, 0, math.pi * 0.9), "XYZ")
        duck.scale = (1.35, 1.35, 1.35)
        hide(duck, False)
        duck_carry = None
    else:
        hide(duck, False)
        if f < 150:
            # dropped from the hand, falls onto the wet step
            hp0 = Vector((STAIR_X - 0.2, stair_tread_y(BRIAN_STEP_STOP), RISE * BRIAN_STEP_STOP + 0.55))
            tt = (f - 128) / 30.0
            z = max(RISE * BRIAN_STEP_STOP + 0.06, hp0.z - 4.9 * tt * tt)
            duck.location = Vector((hp0.x, hp0.y, z))
            duck.rotation_euler = Euler((0.4 * tt * 6, 0.2, 2.8), "XYZ")
        elif f < 192:
            bc = brian_tumble(f)[0]
            u = (f - 150) / 42.0
            y = lerp(stair_tread_y(BRIAN_STEP_STOP), -0.5, ease_out(u))
            x = STAIR_X + 0.35 * math.sin(u * 6.0)
            z = max(stair_surface_z(max(y, 0)), lvl) + 0.12 + 0.3 * abs(math.sin(u * 12.0)) * (1 - u)
            duck.location = Vector((x, y, z))
            duck.rotation_euler = Euler((math.sin(f * 0.6) * 0.8, 0.3, f * 0.3), "XYZ")
        elif f < 234:
            u = sstep(f, 192, 234)
            x = lerp(0.2, 1.3, u)
            y = lerp(-0.5, -0.85, u)
            zs = water.surface_z(x, y, f, lvl) + 0.07
            duck.location = Vector((x, y, zs))
            duck.rotation_euler = Euler((0.12 * math.sin(f * 0.2), 0.1 * math.sin(f * 0.17), 0.6 + f * 0.01), "XYZ")
        else:
            # hops onto Brian's cap and stays on his head
            head = b["head"]
            bpy.context.view_layer.update()
            tops = []
            for m in cc.get_descendant_meshes(head):
                for c in m.bound_box:
                    tops.append(m.matrix_world @ Vector(c))
            top = Vector((sum(p.x for p in tops) / len(tops), sum(p.y for p in tops) / len(tops), max(p.z for p in tops))) if tops else Vector((1.2, -1.0, 1.6))
            u = sstep(f, 234, 252)
            start = Vector((1.3, -0.85, water.surface_z(1.3, -0.85, f, lvl) + 0.07))
            land = top + Vector((0.0, 0.0, -0.012))
            pos = start.lerp(land, u) + Vector((0, 0, 0.45 * math.sin(u * math.pi) * (1 if u < 1 else 0)))
            if f >= 252:
                bob = 0.004 * math.sin(f * 0.18)
                pos = land + Vector((0, 0, bob))
            duck.location = pos
            duck.rotation_euler = Euler((0, 0, math.pi * 0.0 + 0.2), "XYZ")
            if f in (262, 300):
                print("DBG head top", top, "head", head.matrix_world.translation, "duck", duck.location, "tops n", len(tops), flush=True)
        duck.scale = (1.35, 1.35, 1.35)
    # raft + penguins + oar
    show_raft = f >= 133
    hide(raft, not show_raft)
    for pg in pengs:
        hide(pg, not show_raft)
    hide(oar, not show_raft)
    if show_raft:
        if f < 192:
            y_front = max(-0.45, 5.4 - 0.2 * (f - 133)) if f < 150 else max(-0.45, stair_hit_y(f))
            y = clamp(y_front + (0.55 if f < 150 else 1.0), -0.35, 5.7)
            zc = (stair_surface_z(y) + 0.74) if y > 0 else 0.74
            if f >= 176:
                zc = lerp(zc, max(lvl, 0.0) + 0.09, sstep(f, 176, 192))
            x = STAIR_X + 0.05 * math.sin(f * 0.3)
            pitch = math.atan(SLOPE) * (1.0 - sstep(f, 172, 192)) if y > 0 else 0.0
            yaw = math.radians(90)
            if f >= 184:
                x = lerp(x, 0.6, sstep(f, 184, 200))
                y = lerp(y, -0.35, sstep(f, 184, 200))
            roll = 0.08 * math.sin(f * 0.5)
        else:
            u = sstep(f, 192, 236)
            x = lerp(0.6, 1.88, u)
            y = lerp(-0.35, -1.45, u)
            zc = water.surface_z(x, y, f, lvl) + 0.07 + 0.015 * math.sin(f * 0.13)
            pitch = 0.05 * math.sin(f * 0.11)
            yaw = lerp(math.radians(90), 0.12, u) + 0.03 * math.sin(f * 0.07) * u
            roll = 0.04 * math.sin(f * 0.09 + 1.0)
        R = Euler((pitch, roll, 0), "XYZ").to_matrix() @ Euler((0, 0, yaw), "XYZ").to_matrix()
        raft.rotation_euler = R.to_euler("XYZ")
        raft.location = Vector((x, y, zc))
        raft.scale = (1.0, 1.0, 1.0)
        base = Vector((x, y, zc))
        turn = sstep(f, 198, 228)
        for i, pg in enumerate(pengs):
            lx = (-0.34, 0.0, 0.34)[i]
            wp = base + R @ Vector((lx, 0.0, 0.055)) + Vector((0, 0, 0.018 * math.sin(f * 0.21 + i * 1.7)))
            face_rel = lerp(-math.pi / 2, -math.pi, turn) + 0.22 * (i - 1) * turn
            pg.location = wp
            pg.rotation_euler = (R @ Euler((0, 0, face_rel), "XYZ").to_matrix()).to_euler("XYZ")
        ow = base + R @ Vector((0.21, -0.10, 0.30))
        oar.location = ow
        oar.rotation_euler = (R @ Euler((math.radians(-22 + 6 * math.sin(f * 0.15)), math.radians(14), 0), "XYZ").to_matrix()).to_euler("XYZ")


def update_fx(f, st, cam):
    water = st["water"]
    lvl = water_level(f)
    water.update(lvl, f)
    hide(water.obj, lvl < 0.004)
    # caustics only where it is wet
    cau = st["caustic"]
    hide(cau, lvl < 0.05)
    nt = cau.data.materials[0].node_tree
    nt.nodes["CausticVoronoi"].inputs["W"].default_value = f * 0.06
    nt.nodes["CausticEmit"].inputs["Strength"].default_value = 0.38 * clamp(lvl / 0.35) * (1.0 - 0.5 * sstep(lvl, 0.8, 1.2))
    # stair film (water running down the steps)
    film = st["film"]
    amt = 0.0
    if f >= 50:
        amt = 0.12 + 0.34 * sstep(f, 50, 118)
    if f >= 131:
        amt = lerp(amt, 1.0, sstep(f, 131, 150))
    hide(film, amt < 0.03)
    nt = film.data.materials[0].node_tree
    nt.nodes["FilmAmt"].outputs[0].default_value = amt
    nt.nodes["FilmNoise"].inputs["W"].default_value = f * 0.12
    nt.nodes["FilmNoise2"].inputs["W"].default_value = f * 0.2 + 5.0
    # surge: foam masses sweeping from the door down the stairs and carrying Brian
    blobs = st["blobs"]
    for bl in blobs:
        hide(bl.obj, True)
    groups = [None, None, None]
    if 131 <= f < 205:
        if f < 150:
            y_front = 5.4 - 0.2 * (f - 133)
        else:
            y_front = stair_hit_y(f)
        fade = 1.0 - sstep(f, 182, 204)
        grow = sstep(f, 131, 138)
        for i, bl in enumerate(blobs):
            back = (0.55 + 0.75 * i) if f >= 150 else (0.45 + 0.85 * i)
            yb = clamp(y_front + back, -0.5, 6.4)
            if f >= 180:
                yb = lerp(yb, 0.1 + 0.4 * i, sstep(f, 180, 200))
            zb = (stair_surface_z(yb) if yb > 0 else 0.0) + 0.50 + 0.10 * i
            if yb > TOP_Y:
                zb = TOP_Z + 0.55 + 0.08 * i
            sx, sy, sz = 0.62, 0.62, 0.62
            s = (sx * (1.0 + 0.2 * (2 - i)) * fade * grow + 0.001, sy * 1.0 * fade * grow + 0.001, (0.52 + 0.1 * i) * fade * grow + 0.001)
            cen = (STAIR_X + 0.06 * math.sin(f * 0.4 + i), yb, zb)
            core = (s[0] * 0.62, s[1] * 0.62, s[2] * 0.62)
            bl.update(f, cen, core, rot_z=0.0, amp=0.14)
            if fade * grow > 0.03:
                groups[i] = (cen, (s[0] * 1.05, s[1] * 1.0, s[2] * 1.05), min(1.0, fade * grow * 1.3))
    st["clumps"].update(f, groups)
    st["spray"].update(f)
    # bathroom door
    door = st["door"]
    if door:
        if f < 121:
            ang = 0.0
        elif f < 131:
            k = (f - 121) / 10.0
            ang = -0.012 * math.sin(k * 40.0) * k
        else:
            u = clamp((f - 131) / 8.0)
            ang = -math.radians(104) * ease_out(u)
            if f > 139:
                ang += math.radians(6) * math.exp(-(f - 139) / 4.0) * math.cos((f - 139) * 0.9)
        door.rotation_euler = Euler((0, 0, ang), "XYZ")
    bg = st["bath_glow"]
    if bg:
        bg.data.energy = 900 + 2600 * sstep(f, 118, 134)
    # music notes around Brian's head while he hums
    b = st["brian"]
    bpy.context.view_layer.update()
    head_pos = b["head"].matrix_world.translation
    cr = cam.matrix_world.to_quaternion()
    right = cr @ Vector((1, 0, 0))
    up = cr @ Vector((0, 1, 0))
    for i, n in enumerate(st["notes"]):
        tcyc = ((f * 0.032) + i / 6.0) % 1.0
        alive = f < 84
        if f > 58:
            alive = alive and (f < 84)
        if not alive:
            hide(n, True)
            continue
        side = -1.0 if i % 2 == 0 else 1.0
        px = head_pos + right * (side * (0.38 + 0.22 * tcyc) + 0.05 * math.sin(f * 0.2 + i)) + up * (0.22 + 0.50 * tcyc) - cr @ Vector((0, 0, 1)) * 0.0
        sc = 0.27 * math.sin(clamp(tcyc) * math.pi) ** 0.5 * (1 - sstep(f, 74, 84))
        n.location = px
        n.rotation_euler = cr.to_euler()
        n.rotation_euler.rotate_axis("Z", math.radians(12 * math.sin(f * 0.1 + i)))
        n.scale = (max(sc, 0.0001),) * 3
        hide(n, False)


# ------------------------------------------------------------------ cameras
def aim(cam, loc, target, lens, fstop, roll=0.0, focus=None):
    cam.location = Vector(loc)
    d = Vector(target) - cam.location
    q = d.to_track_quat("-Z", "Y")
    if abs(roll) > 1e-5:
        q = q @ Euler((0, 0, math.radians(roll)), "XYZ").to_quaternion()
    cam.rotation_euler = q.to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = max(0.3, focus if focus else d.length)


def aim_light(light, loc, tgt):
    light.location = Vector(loc)
    light.rotation_euler = (Vector(tgt) - light.location).to_track_quat("-Z", "Y").to_euler()


def update_camera(f, st):
    cam = st["cam"]
    b = st["brian"]
    shake = lambda a, s=1.0: (a * s * math.sin(f * 0.9), a * s * math.sin(f * 1.3 + 1), a * s * math.sin(f * 0.7 + 2))
    st["face_key"].data.energy = 0.0
    st["face_key2"].data.energy = 0.0
    if f < SH_B:
        n = walk_state(f)
        y = RUN * (n - 0.5)
        z = stair_body_z(y)
        cam_loc = (STAIR_X - 0.05, y - 2.9, z + 0.70 + 0.35 * sstep(f, 1, 60))
        tgt = (STAIR_X, y, z + 1.0)
        aim(cam, cam_loc, tgt, 36.0, 3.2)
        st["face_key2"].data.energy = 240
        aim_light(st["face_key2"], (STAIR_X + 0.9, y - 1.3, z + 1.9), (STAIR_X, y, z + 1.3))
    elif f < SH_C:
        # macro: foot + duck hand
        n = walk_state(f)
        y = RUN * (n - 0.5)
        z = stair_body_z(y)
        k = (f - SH_B) / 26.0
        cam_loc = (-1.02, y - 1.15 + 0.10 * k, z + 0.62 - 0.05 * k)
        tgt = (STAIR_X - 0.02, y + 0.02, z + 0.50 - 0.05 * k)
        aim(cam, cam_loc, tgt, 24.0, 2.8, roll=-3.0 + 3 * k)
        st["face_key2"].data.energy = 220
        aim_light(st["face_key2"], (STAIR_X + 0.6, y - 0.9, z + 1.2), (STAIR_X, y, z + 0.4))
    elif f < SH_D:
        yb = stair_tread_y(BRIAN_STEP_STOP)
        zb = RISE * BRIAN_STEP_STOP
        k = (f - SH_C) / 32.0
        hp = Vector((STAIR_X, yb, zb + 1.50))
        cam_loc = (STAIR_X + 0.20 - 0.06 * k, yb - 1.85 + 0.15 * k, zb + 1.40)
        tgt = (STAIR_X + 0.05, yb, zb + 1.43)
        aim(cam, cam_loc, tgt, 50.0, 2.4, roll=-6.0 + 4.0 * k)
        st["face_key2"].data.energy = 260
        aim_light(st["face_key2"], (STAIR_X + 0.8, yb - 1.1, zb + 2.0), (STAIR_X, yb, zb + 1.4))
    elif f < SH_F:
        yb = stair_tread_y(BRIAN_STEP_STOP)
        zb = RISE * BRIAN_STEP_STOP
        k = (f - SH_D) / 28.0
        cam_loc = (-0.86 + 0.06 * k, yb - 1.75 + 0.1 * k, zb + 1.28)
        tgt = (-0.50, BACK_Y, TOP_Z + 1.25)
        aim(cam, cam_loc, tgt, 25.0 - 2.0 * k, 3.8, roll=2.0 - 4 * k)
    elif f < SH_H:
        # side wide on the whole staircase
        u = sstep(f, SH_F, 190)
        cy = lerp(2.15, 0.35, u)
        cam_loc = (4.55, cy + 0.2, lerp(2.3, 1.3, u))
        tgt = (-1.1, cy, lerp(2.0, 0.95, u))
        aim(cam, cam_loc, tgt, 27.0, 4.6)
        st["face_key"].data.energy = 0.0
    elif f < SH_I:
        k = (f - SH_H) / 32.0
        cam_loc = (1.6, 1.9 - 0.2 * k, 1.9 - 0.2 * k)
        tgt = (1.5, -1.0, 0.9 + 0.2 * k)
        aim(cam, cam_loc, tgt, 30.0 + 4 * k, 3.6)
        st["face_key"].data.energy = 520
        aim_light(st["face_key"], (2.2, 2.6, 3.0), (1.3, -1.0, 1.0))
    elif f < SH_J:
        k = (f - SH_I) / 37.0
        cam_loc = (1.40, 1.30, 1.62)
        tgt = (1.48, -1.0, 1.25 + 0.08 * k)
        aim(cam, cam_loc, tgt, lerp(34.0, 40.0, k), 3.0)
        st["face_key"].data.energy = 560
        aim_light(st["face_key"], (2.3, 2.4, 2.6), (1.25, -1.0, 1.4))
    else:
        k = (f - SH_J) / 58.0
        cam_loc = (1.34 - 0.03 * k, 1.05 - 0.05 * k, 1.56)
        tgt = (1.50, -1.0, 1.31)
        aim(cam, cam_loc, tgt, lerp(40.0, 46.0, k), 2.4)
        st["face_key"].data.energy = 620
        aim_light(st["face_key"], (2.2, 2.2, 2.3), (1.25, -1.0, 1.4))
    # subtle handheld
    dx, dy, dz = shake(0.0025 if f < SH_F else 0.0015)
    cam.location += Vector((dx, dy, dz))
    # impact shake on the wave hit
    if 148 <= f <= 168:
        a = 0.03 * math.exp(-(f - 148) / 7.0)
        cam.location += Vector((a * math.sin(f * 2.1), a * math.sin(f * 2.9), a * math.sin(f * 1.7)))
    comp = st["comp"]
    comp["lens"].inputs["Dispersion"].default_value = 0.002 + (0.028 * math.exp(-abs(f - 150) / 3.0))


def update_frame(f, st):
    bpy.context.scene.frame_set(f)
    duck_in_hand = update_brian(f, st, None)
    update_props(f, st, duck_in_hand)
    update_camera(f, st)
    update_fx(f, st, st["cam"])


def stitch_board(frames_dir, frame_nums, out_path):
    files = ", ".join(f'"{frames_dir / f"board_{n:03d}.png"}"' for n in frame_nums)
    labels = ", ".join(f'"F{n:03d}"' for n in frame_nums)
    cols, rows = 8, 2
    ps = f'''
Add-Type -AssemblyName System.Drawing
$files = @({files}); $labels = @({labels})
$cols = {cols}; $rows = {rows}; $tw = 240; $th = 427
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
    ap.add_argument("--cpu", action="store_true", help="debug: render on CPU (GPU busy)")
    ap.add_argument("--pct", type=int, default=100, help="resolution percentage")
    ap.add_argument("--spp", type=int, default=0)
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
        of = out_dir / (f"{pre}_{f:03d}.png")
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
