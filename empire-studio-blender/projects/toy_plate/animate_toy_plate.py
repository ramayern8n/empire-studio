"""Empire Studios Funny Remix - "Brian Gave The Toy The Whole Plate" (toy-plate remix, Empire Cinema 2.5).

Hook = real clip 0.00-3.00 s (cut detected at exactly 3.0 s, kept with its ORIGINAL audio).  This file renders the 3D half
(356 frames @ 30 fps = 11.87 s, local frame 1 = clip time 3.000 s) that replaces the Roblox part beat by beat:
Brian serves a mountain of bone biscuits to the Adopt Me Golden Dog plush and ONE biscuit to the Doge-style Shiba; the Shiba
waits until he leaves, climbs on the table, eats the pile, inflates into a ball that shoves the plush off its chair; Brian walks
back in -> held reaction close-up.

STATUS: written while the GPU was busy -> NEVER RUN YET.  First run must be `--mode board --cpu --pct 50` on a free CPU or
`--mode board` once the GPU is free; fix framing from the board sheet, not from the full render.

Usage (blender -b -P animate_toy_plate.py -- ARGS):
  --mode board                 key frames @ 540x960 -> board_sheet.png
  --mode render [--start N --end M | --frames a,b,c]   full 1080x1920 frames -> frames/frame_###.png
"""
import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
PROJECT_DIR = STUDIO_ROOT / "projects" / "toy_plate"
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed  # noqa: E402
import canonical_cast as cc  # noqa: E402
import sculta_props as sp  # noqa: E402

TOTAL_FRAMES = 356
BOARD_FRAMES = [1, 30, 60, 90, 112, 130, 148, 165, 185, 205, 220, 240, 255, 275, 300, 345]
# shot boundaries (local 3D frame numbers; 30 fps; frame 1 = clip time 3.000 s)
SH_A, SH_B, SH_C, SH_D, SH_E, SH_F, SH_G, SH_H, SH_I = 1, 43, 79, 106, 151, 196, 229, 259, 289

# ---------------------------------------------------------------- layout (metres, Z up, camera looks toward +Y)
TABLE_Z = 0.75                 # table-top height
SEAT_Z = 0.46
DOGE_CHAIR = Vector((-0.55, 0.80, 0.0))
PLUSH_CHAIR = Vector((0.60, 0.80, 0.0))
DOGE_PLATE = Vector((-0.55, 0.28, TABLE_Z))
PILE_PLATE = Vector((0.60, 0.28, TABLE_Z))
DOGE_DIVE_POS = Vector((0.22, 0.42, TABLE_Z))     # where the Shiba stands beside the pile (faces +X while eating)
BRIAN_SERVE = Vector((0.15, -0.62, 0.0))
BRIAN_FINAL = Vector((0.0, -1.30, 0.0))
DOGE_R0 = 0.17                 # belly radius in the Sculta model (body sphere)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def sstep(f, f0, f1):
    return smoothstep((f - f0) / float(f1 - f0))


def lerp(a, b, t):
    return a + (b - a) * t


def lerpv(a, b, t):
    return Vector(a) + (Vector(b) - Vector(a)) * t


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


# ---------------------------------------------------------------- scene building
def box(col, name, loc, size, mat):
    me = bpy.data.meshes.new(name + "_m")
    sx, sy, sz = (s / 2.0 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            x, y, z = v[vi]
            uv.data[li].uv = (x + y, z + (x if abs(y) > abs(x) else y))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location = Vector(loc)
    col.objects.link(o)
    return o


def flat_mat(name, color, rough=0.5, emit=None, emit_strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


def build_room(col):
    floor_m = ed.make_polyhaven_pbr_mat("Floor_Oak", "oak_wood_planks", uv_scale=(3.0, 3.0), roughness_mult=0.9)
    wall_m = ed.make_polyhaven_pbr_mat("Wall_Beige", "beige_wall_001", uv_scale=(2.0, 1.2), roughness_mult=1.0)
    top_m = ed.make_polyhaven_pbr_mat("Table_Marble", "marble_01", uv_scale=(0.8, 0.8), roughness_mult=0.75, tint=(0.95, 0.9, 0.82, 1.0))
    metal = flat_mat("Table_Metal", (0.10, 0.09, 0.08), 0.35)
    chair_m = flat_mat("Chair_Cream", (0.88, 0.84, 0.74), 0.7)
    white = flat_mat("Trim_White", (0.95, 0.95, 0.94), 0.5)
    box(col, "Floor", (0, 0.5, -0.025), (9.0, 8.0, 0.05), floor_m)
    box(col, "Wall_Left", (-3.2, 0.5, 1.4), (0.1, 8.0, 2.8), wall_m)
    box(col, "Wall_Right", (3.2, 0.5, 1.4), (0.1, 8.0, 2.8), wall_m)
    box(col, "Ceiling", (0, 0.5, 2.85), (9.0, 8.0, 0.1), white)
    # back wall with a big window (opening x 0.2..2.2, z 0.9..2.4) -> real sky HDRI shows through
    box(col, "Wall_B_L", (-1.45, 2.65, 1.4), (3.5, 0.1, 2.8), wall_m)
    box(col, "Wall_B_R", (2.75, 2.65, 1.4), (1.1, 0.1, 2.8), wall_m)
    box(col, "Wall_B_Low", (1.2, 2.65, 0.45), (2.0, 0.1, 0.9), wall_m)
    box(col, "Wall_B_Top", (1.2, 2.65, 2.62), (2.0, 0.1, 0.46), wall_m)
    for nm, loc, sz in (("Mull_V", (1.2, 2.60, 1.65), (0.04, 0.05, 1.5)), ("Frame_L", (0.2, 2.60, 1.65), (0.05, 0.06, 1.5)),
                        ("Frame_R", (2.2, 2.60, 1.65), (0.05, 0.06, 1.5)), ("Frame_T", (1.2, 2.60, 2.4), (2.0, 0.06, 0.05)),
                        ("Frame_B", (1.2, 2.60, 0.9), (2.0, 0.06, 0.05))):
        box(col, nm, loc, sz, white)
    # table
    box(col, "Table_Top", (0, 0.35, TABLE_Z - 0.025), (1.9, 1.0, 0.05), top_m)
    for i, (lx, ly) in enumerate(((-0.88, -0.10), (0.88, -0.10), (-0.88, 0.80), (0.88, 0.80))):
        box(col, f"Table_Leg_{i}", (lx, ly, (TABLE_Z - 0.05) / 2.0), (0.05, 0.05, TABLE_Z - 0.05), metal)
    # two chairs behind the table (face -Y)
    for nm, pos in (("Chair_Doge", DOGE_CHAIR), ("Chair_Plush", PLUSH_CHAIR)):
        box(col, nm + "_Seat", (pos.x, pos.y, SEAT_Z - 0.025), (0.46, 0.46, 0.05), chair_m)
        box(col, nm + "_Back", (pos.x, pos.y + 0.21, SEAT_Z + 0.32), (0.46, 0.05, 0.62), chair_m)
        for i, (dx, dy) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2))):
            box(col, f"{nm}_Leg_{i}", (pos.x + dx, pos.y + dy, (SEAT_Z - 0.05) / 2.0), (0.04, 0.04, SEAT_Z - 0.05), metal)
    # pendant lamp
    lamp_m = flat_mat("Lamp_Shade", (0.12, 0.11, 0.10), 0.4)
    bulb_m = flat_mat("Lamp_Bulb", (1, 1, 1), 0.2, emit=(1.0, 0.92, 0.78), emit_strength=18.0)
    box(col, "Lamp_Cord", (0.0, 0.35, 2.4), (0.01, 0.01, 0.9), metal)
    box(col, "Lamp_Shade", (0.0, 0.35, 1.9), (0.5, 0.5, 0.16), lamp_m)
    box(col, "Lamp_Bulb", (0.0, 0.35, 1.8), (0.10, 0.10, 0.06), bulb_m)
    # shelf behind the plush chair: easter-egg row (Adopt Me bunny + Byte the Frost Dragon)
    box(col, "Shelf", (1.0, 2.45, 1.30), (1.3, 0.25, 0.04), flat_mat("Shelf_Wood", (0.36, 0.24, 0.14), 0.55))
    return col


def load_biscuit_mesh(col):
    """Merge the Sculta biscuit into ONE mesh datablock that the pile reuses as linked duplicates."""
    root = sp.load_prop("prop_bone_biscuit", col, location=(0, 0, 0), scale=1.0, instance_name="_BiscuitSrc")
    verts, faces, mat = [], [], None
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.parent == root]:
        mw = o.matrix_world
        base = len(verts)
        verts += [tuple(mw @ v.co) for v in o.data.vertices]
        faces += [tuple(base + i for i in p.vertices) for p in o.data.polygons]
        mat = mat or (o.data.materials[0] if o.data.materials else None)
        o.hide_render = True
        o.hide_viewport = True
    me = bpy.data.meshes.new("Biscuit_Merged")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return me


class BiscuitPile:
    """~70 biscuits mounded on the big plate; each one is 'eaten' at its own frame and tosses out in a short arc."""

    def __init__(self, col, mesh, center, n=70, eat_start=156, eat_end=194, seed=11):
        rnd = random.Random(seed)
        self.items = []
        self.center = Vector(center)
        for i in range(n):
            ang = rnd.uniform(0, math.tau)
            r = (rnd.random() ** 0.6) * 0.095
            h = 0.045 * (1.0 - (r / 0.1) ** 2) + rnd.uniform(0, 0.012)
            lay = Vector((math.cos(ang) * r, math.sin(ang) * r, 0.016 + h * rnd.uniform(0.5, 1.4)))
            o = bpy.data.objects.new(f"Biscuit_{i}", mesh)
            o.rotation_euler = (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(0, math.tau))
            o.scale = (1.55,) * 3
            col.objects.link(o)
            height_rank = 1.0 - clamp(lay.z / 0.07)          # top ones go first
            t = eat_start + (eat_end - eat_start) * clamp(height_rank * 0.8 + rnd.random() * 0.25)
            vel = Vector((rnd.uniform(-0.5, 0.9), rnd.uniform(-0.7, 0.3), rnd.uniform(0.9, 1.7)))
            spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
            self.items.append((o, lay, t, vel, spin, o.rotation_euler.copy()))

    def update(self, f):
        for o, lay, t, vel, spin, rot0 in self.items:
            if f < t:
                o.hide_render = False
                o.location = self.center + lay
                o.rotation_euler = rot0
            elif f < t + 16:
                dt = (f - t) / 30.0
                o.hide_render = False
                o.location = self.center + lay + vel * dt + Vector((0, 0, -4.9 * dt * dt))
                o.rotation_euler = Euler((rot0.x + spin.x * dt, rot0.y + spin.y * dt, rot0.z + spin.z * dt), "XYZ")
            else:
                o.hide_render = True


def make_belly(col, doge):
    """Inflatable belly: a coat-coloured sphere (cream underside) hidden inside the Shiba body until the inflate shot."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=DOGE_R0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = "Doge_Belly"
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("Doge_BellyMat")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.62
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])      # object-space position -> gradient top coat / cream underside
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.98, 0.90, 0.72, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.86, 0.50, 0.17, 1)
    mapr = nt.nodes.new("ShaderNodeMapRange")
    mapr.inputs["From Min"].default_value = -DOGE_R0
    mapr.inputs["From Max"].default_value = DOGE_R0
    nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
    nt.links.new(mapr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    o.data.materials.append(m)
    o.hide_render = True
    return o


def find_children(root, prefixes):
    out = []
    for o in bpy.data.objects:
        p = o.parent
        while p is not None and p != root:
            p = p.parent
        if p == root and o.type == "MESH" and any(o.name.lower().startswith(x) for x in prefixes):
            out.append(o)
    return out


def setup_scene(board_mode):
    ed.clear_scene()
    w, h, spp = (540, 960, 22) if board_mode else (1080, 1920, 32)
    ed.setup_render_gpu(engine="CYCLES", width=w, height=h, samples=spp, exposure=0.15, look="AgX - Punchy", motion_blur=False)
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.05 if board_mode else 0.035
    sc.cycles.max_bounces = 6
    sc.cycles.sample_clamp_indirect = 6.0
    ed.setup_hdri_world("kloofendal_48d_partly_cloudy_puresky_2k.exr", strength=1.1, rot_z_deg=150.0, bg_visible=True)
    comp = ed.setup_cinema_compositor(bloom_threshold=1.15, bloom_strength=0.28, bloom_size=0.6, chroma_disp=0.002)

    room = bpy.data.collections.new("Set_DiningRoom")
    sc.collection.children.link(room)
    build_room(room)
    act = bpy.data.collections.new("Actors")
    sc.collection.children.link(act)

    ed.add_sun_light("Sun_Window", (62, 0, 195), energy=4.0, angle_deg=1.8, color=(1.0, 0.93, 0.80))
    ed.add_area_light("Fill_Ceiling", (0.0, 0.2, 2.75), (0.0, 0.3, 0.8), energy=420, size=3.4, color=(1.0, 0.96, 0.9))
    ed.add_area_light("Fill_Table", (0.0, -0.8, 2.2), (0.0, 0.4, 0.8), energy=260, size=1.6, color=(1.0, 0.95, 0.88))
    face_key = ed.add_area_light("Key_Face", (0.9, -2.2, 2.4), (0.0, -1.3, 1.5), energy=0.0, size=1.2, color=(1.0, 0.94, 0.86))

    brian = cc.load_canonical_character("brian", expression="smug", location=(BRIAN_SERVE.x, BRIAN_SERVE.y, 0.0), rot_z_deg=180.0, scale=0.30, col_name=act.name)
    hair = cc.enable_hair_motion(brian, wind_amp=0.03, speed=0.2, seed=7)
    plush = sp.load_prop("pet_adoptme_dog", act, location=(PLUSH_CHAIR.x, PLUSH_CHAIR.y - 0.02, SEAT_Z), scale=1.05, instance_name="Hero_Plush")
    doge = sp.load_prop("prop_doge_shiba", act, location=(DOGE_CHAIR.x, DOGE_CHAIR.y - 0.02, SEAT_Z), scale=1.15, instance_name="Hero_Doge")
    belly = make_belly(act, doge)
    plate_big = sp.load_prop("prop_plate_white", act, location=tuple(PILE_PLATE), scale=1.0, instance_name="Plate_Big")
    plate_tiny = sp.load_prop("prop_plate_white", act, location=tuple(DOGE_PLATE), scale=0.72, instance_name="Plate_Tiny")
    single = sp.load_prop("prop_bone_biscuit", act, location=(0, 0, 0), scale=1.6, instance_name="Biscuit_Single")
    bis_mesh = load_biscuit_mesh(act)
    pile = BiscuitPile(act, bis_mesh, PILE_PLATE + Vector((0, 0, 0.012)))
    bunny = sp.load_prop("pet_adoptme_bunny", act, location=(0.75, 2.45, 1.32), rot_z_deg=0, scale=0.55, instance_name="Egg_Bunny")
    byte = sp.load_prop("pet_adoptme_frost_dragon", act, location=(1.30, 2.45, 1.32), rot_z_deg=0, scale=0.50, instance_name="Egg_Byte")

    cam = ed.create_camera("Cam_Main", (0.3, -3.2, 1.35), (0.0, 0.3, 0.85), lens=32.0, dof_fstop=4.0, dof_dist=3.5)
    return {"brian": brian, "hair": hair, "plush": plush, "doge": doge, "belly": belly, "plate_big": plate_big, "plate_tiny": plate_tiny,
            "single": single, "pile": pile, "cam": cam, "comp": comp, "face_key": face_key}


# ---------------------------------------------------------------- animation helpers
def place_char(char, pos, rot_z_deg):
    w = char["world"]
    w.rotation_mode = "XYZ"
    w.rotation_euler = (0, 0, math.radians(rot_z_deg))
    w.location = Vector(pos)


def pose_zero(c):
    for k in ("lean", "upper", "head", "hip_L", "hip_R", "knee_L", "knee_R", "ankle_L", "ankle_R", "shoulder_L", "shoulder_R", "fore_L", "fore_R"):
        cc.pose_joint(c, k, (0, 0, 0))


def walk_pose(b, ph, amp=1.0):
    s = math.sin(ph)
    cc.pose_joint(b, "hip_L", (s * 24 * amp, 0, 0))
    cc.pose_joint(b, "hip_R", (-s * 24 * amp, 0, 0))
    cc.pose_joint(b, "knee_L", (max(0.0, -s) * 34 * amp, 0, 0))
    cc.pose_joint(b, "knee_R", (max(0.0, s) * 34 * amp, 0, 0))
    cc.pose_joint(b, "shoulder_L", (-s * 18 * amp, 0, 6))
    cc.pose_joint(b, "shoulder_R", (s * 18 * amp, 0, -6))
    cc.pose_joint(b, "upper", (0, 0, 3.0 * s * amp))


def update_brian(f, st):
    b = st["brian"]
    pose_zero(b)
    face = "smug"
    if f < SH_D:                                    # A-C: serves the plates
        k = f - SH_A
        step = sstep(f, 1, 24)
        pos = lerpv(BRIAN_SERVE + Vector((0.0, -0.05, 0)), BRIAN_SERVE + Vector((0.20, 0.12, 0)), step)
        reach = sstep(f, 12, 28) * (1 - sstep(f, 34, 46))
        cc.pose_joint(b, "shoulder_R", (-70 * reach - 20, 0, -12))
        cc.pose_joint(b, "fore_R", (-14 * reach, 0, 0))
        tiny = sstep(f, 30, 40) * (1 - sstep(f, 44, 54))
        cc.pose_joint(b, "shoulder_L", (-64 * tiny - 10, 0, 12))
        cc.pose_joint(b, "lean", (6 * reach, 0, 0))
        cc.pose_joint(b, "head", (4, 8 * math.sin(f * 0.15), 0))
        place_char(b, pos, 180.0)
        face = "playful" if f < 56 else "smug"
    elif f < SH_E:                                  # D: shrug, turn right, walk off to +X
        t = f - SH_D
        shrug = sstep(f, SH_D, SH_D + 10) * (1 - sstep(f, SH_D + 14, SH_D + 22))
        cc.pose_joint(b, "shoulder_L", (-20 * shrug, 0, 38 * shrug))
        cc.pose_joint(b, "shoulder_R", (-20 * shrug, 0, -38 * shrug))
        turn = sstep(f, SH_D + 10, SH_D + 22)
        rz = lerp(180.0, 90.0, turn)
        x0 = BRIAN_SERVE.x + 0.20
        walk = clamp((f - (SH_D + 18)) / 34.0)
        pos = Vector((x0 + 0.1 + 3.2 * walk * walk, BRIAN_SERVE.y + 0.12 - 0.5 * turn, 0))
        if walk > 0.0:
            walk_pose(b, f * 0.62, 1.0)
        place_char(b, pos, rz)
        face = "smug"
    elif f < SH_I:                                  # E-H: off-screen until H, then walks back from the right and stops
        pos = Vector((3.4, -1.3, 0))
        rz = 270.0
        face = "hum"
        if f >= SH_H:
            walk = clamp((f - SH_H) / 24.0)
            x = lerp(3.4, BRIAN_FINAL.x + 0.35, ease_out(walk))
            pos = Vector((x, -1.3, 0))
            if walk < 1.0:
                walk_pose(b, f * 0.62, 1.0)
            turn = sstep(f, SH_H + 20, SH_H + 30)
            rz = lerp(270.0, 360.0, turn)
        place_char(b, pos, rz)
    else:                                           # I: final reaction, held
        cc.pose_joint(b, "head", (0, 0, 0))
        cc.pose_joint(b, "shoulder_L", (-4, 0, 6))
        cc.pose_joint(b, "shoulder_R", (-4, 0, -6))
        place_char(b, BRIAN_FINAL, 360.0)
        face = "hollowShock" if f < SH_I + 26 else "deadpanFlat"
    cc.set_canonical_face(b, face)


def update_plates(f, st):
    big, tiny, single = st["plate_big"], st["plate_tiny"], st["single"]
    b = st["brian"]
    # plates ride in Brian's hands until set down, then rest on the table
    place_big = sstep(f, 26, 36)
    place_tiny = sstep(f, 40, 48)
    hand_r = cc.get_hand_world_pos(b, "R")
    hand_l = cc.get_hand_world_pos(b, "L")
    big.location = lerpv(hand_r + Vector((0, 0, 0.02)), PILE_PLATE, place_big) if f < 36 else PILE_PLATE
    tiny.location = lerpv(hand_l + Vector((0, 0, 0.02)), DOGE_PLATE, place_tiny) if f < 48 else DOGE_PLATE
    single.location = tiny.location + Vector((0, 0, 0.012))
    single.rotation_euler = (0, 0, math.radians(20))
    st["pile"].center = big.location + Vector((0, 0, 0.012))
    # the single biscuit stays until the Shiba's one nibble in shot B is skipped (comedy: it just stares at it) -> never eaten
    single.hide_render = False


def update_doge(f, st):
    d = st["doge"]
    belly = st["belly"]
    s = 1.15
    pos = Vector((DOGE_CHAIR.x, DOGE_CHAIR.y - 0.02, SEAT_Z))
    rot = Vector((0.0, 0.0, 0.0))       # x pitch (+ = nose down), z yaw (+ turns toward +X)
    scale = Vector((s, s, s))
    belly_s = 0.0
    if f < SH_D:                         # A-C: sits, wags (root wobble), droops when the pile arrives
        wag = math.sin(f * 0.9) * (3.0 if f < SH_A + 36 else 1.0)
        rot = Vector((6.0 * sstep(f, 30, 56), 0.0, wag + 16.0 * math.sin(clamp((f - 86) / 20.0) * math.pi) * (f >= 79)))
        scale = Vector((s, s, s * (1 - 0.04 * sstep(f, 40, 70))))
    elif f < SH_E:                       # D: shifty look back, hop to the table, tiptoe toward the pile
        t = f - SH_D
        look = sstep(f, SH_D, SH_D + 12)
        hop = clamp((f - (SH_D + 18)) / 14.0)          # jump chair -> table
        walk = clamp((f - (SH_D + 32)) / 14.0)         # tiptoe to the pile
        start = Vector((DOGE_CHAIR.x, DOGE_CHAIR.y - 0.02, SEAT_Z))
        land = Vector((-0.28, 0.52, TABLE_Z))
        pos = lerpv(start, land, smoothstep(hop))
        pos.z += 0.38 * math.sin(hop * math.pi)
        pos = lerpv(pos, DOGE_DIVE_POS, smoothstep(walk))
        pos.z += 0.012 * abs(math.sin(f * 1.5)) * walk * (1 - walk) * 4
        rot = Vector((0.0, 0.0, lerp(-20.0 * look, 90.0, smoothstep(clamp((f - (SH_D + 26)) / 14.0)))))
    elif f < SH_F:                       # E: head-down munching at the pile (facing +X)
        t = f - SH_E
        pos = DOGE_DIVE_POS.copy()
        pos.x += 0.015 * math.sin(f * 1.1)
        rot = Vector((22.0 + 10.0 * math.sin(f * 1.3), 0.0, 90.0 + 5.0 * math.sin(f * 0.7)))
    else:                                # F-I: turns to camera, belly inflates into a ball
        turn = sstep(f, SH_F, SH_F + 10)
        infl = sstep(f, SH_F + 6, SH_F + 32)
        wob = 1.0 + 0.04 * math.sin((f - SH_F) * 0.7) * (1 - infl) * infl * 4
        R = DOGE_R0 * (1.0 + 2.55 * ease_out(infl)) * wob
        belly_s = R / DOGE_R0
        lift = (R - DOGE_R0) * 0.85
        pos = DOGE_DIVE_POS + Vector((0.0, 0.0, lift))
        # during the G push the ball scoots toward the plush
        pos.x += 0.10 * sstep(f, SH_G, SH_G + 22)
        rot = Vector((lerp(22.0, 0.0, turn), 0.0, lerp(90.0, 0.0, turn)))
    d.location = pos
    d.rotation_euler = Euler((math.radians(rot.x), 0.0, math.radians(rot.z)), "XYZ")
    d.scale = scale
    # belly follows the Shiba body centre (local 0, 0.05, 0.22 in model units)
    R_ = Euler((math.radians(rot.x), 0.0, math.radians(rot.z)), "XYZ").to_matrix()
    center = pos + R_ @ Vector((0.0, 0.05 * s, 0.22 * s))
    belly.location = center
    belly.rotation_euler = d.rotation_euler
    belly.scale = (s * max(belly_s, 1.0),) * 3 if belly_s > 0 else (s, s, s)
    belly.hide_render = belly_s <= 0.0


def update_plush(f, st):
    p = st["plush"]
    pos = Vector((PLUSH_CHAIR.x, PLUSH_CHAIR.y - 0.02, SEAT_Z))
    rot = Vector((0, 0, 0))
    if f >= SH_G + 10:                   # shoved by the inflating ball: tips back and drops off the chair
        t = clamp((f - (SH_G + 10)) / 20.0)
        pos = Vector((pos.x + 0.10 * t, pos.y + 0.35 * t, SEAT_Z - (SEAT_Z - 0.10) * (t * t)))
        rot = Vector((-90.0 * smoothstep(t), 0, 12.0 * t))
        if f >= SH_G + 30:               # little bounce on landing
            u = (f - (SH_G + 30)) / 6.0
            pos.z += 0.05 * math.sin(clamp(u) * math.pi)
    p.location = pos
    p.rotation_euler = Euler((math.radians(rot.x), 0, math.radians(rot.z)), "XYZ")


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
    kl = st["face_key"]
    kl.data.energy = 0.0
    if f < SH_B:                          # A: wide, slow push-in
        k = (f - SH_A) / 41.0
        aim(cam, (0.45 - 0.2 * k, -3.0 + 0.5 * k, 1.35), (0.05, 0.3, 0.95), 31.0 + 4 * k, 4.5)
    elif f < SH_C:                        # B: macro on the single biscuit, then rack to the Shiba's eyes
        k = (f - SH_B) / 35.0
        tgt = lerpv((-0.55, 0.28, TABLE_Z + 0.04), (-0.55, 0.78, 0.95), sstep(f, SH_B + 10, SH_B + 26))
        focus = lerp(0.52, 0.98, sstep(f, SH_B + 10, SH_B + 26))
        aim(cam, (-0.62 + 0.05 * k, -0.28 + 0.06 * k, 0.86), tgt, 52.0, 2.0, roll=-2.0 + 2 * k, focus=focus)
    elif f < SH_D:                        # C: plush behind the mountain, panning to the Shiba's sideways glance
        k = (f - SH_C) / 26.0
        tgt = lerpv((0.60, 0.5, 1.0), (-0.50, 0.7, 0.95), sstep(f, SH_C + 8, SH_C + 24))
        aim(cam, (0.45 - 0.55 * sstep(f, SH_C + 8, SH_C + 24), -0.75, 1.00), tgt, 46.0, 2.6)
    elif f < SH_E:                        # D: side wide
        k = (f - SH_D) / 44.0
        aim(cam, (1.9 - 0.3 * k, -3.1, 1.30), (0.0, 0.4, 0.95), 30.0, 4.6)
    elif f < SH_F:                        # E: medium on the munching Shiba
        k = (f - SH_E) / 44.0
        aim(cam, (-0.15 + 0.15 * k, -1.20, 1.05), (0.28, 0.42, 0.90), 44.0, 2.8)
    elif f < SH_G:                        # F: low front, pulls back as the ball grows
        k = (f - SH_F) / 32.0
        aim(cam, (0.22, -0.95 - 0.45 * k, 0.88), (0.22, 0.42, 1.02 + 0.06 * k), lerp(42.0, 34.0, k), 3.0)
    elif f < SH_H:                        # G: 3/4 front from the left, ball squeezes the plush off the chair
        k = (f - SH_G) / 29.0
        aim(cam, (-1.35 + 0.15 * k, -1.35, 1.15), (0.40, 0.62, 0.98), 34.0, 3.4)
    elif f < SH_I:                        # H: far wide, static
        aim(cam, (0.0, -4.3, 1.35), (0.15, 0.3, 0.95), 28.0, 5.0)
    else:                                 # I: held close-up on Brian, ball blurred behind
        k = (f - SH_I) / 67.0
        aim(cam, (0.02, -2.45 + 0.08 * k, 1.60), (-0.02, -1.3, 1.60), lerp(66.0, 74.0, k), 2.2, focus=1.15)
        kl.data.energy = 560
        aim_light(kl, (0.9, -2.2, 2.4), (0.0, -1.3, 1.5))
    comp = st["comp"]
    comp["lens"].inputs["Dispersion"].default_value = 0.002 + 0.02 * math.exp(-abs(f - (SH_G + 12)) / 3.0)


def update_frame(f, st):
    bpy.context.scene.frame_set(f)
    update_brian(f, st)
    update_plates(f, st)
    update_doge(f, st)
    update_plush(f, st)
    st["pile"].update(f)
    update_camera(f, st)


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
    ap.add_argument("--cpu", action="store_true", help="render on CPU (use while the GPU is busy)")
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
        scn.render.filepath = str(of)
        bpy.ops.render.render(write_still=True)
        print(f"[{args.mode}] {i}/{len(frames)} -> {of.name}", flush=True)
    if board and not args.frames:
        stitch_board(out_dir, BOARD_FRAMES, PROJECT_DIR / "board_sheet.png")


if __name__ == "__main__":
    main()
