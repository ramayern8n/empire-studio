"""Empire Cinema 2.5 - permanent set `sets/flood_house.blend` (stair hall + living room + bathroom behind the door).

Layout (metres, Z up, characters face -Y toward the default camera):
  * Stairs ascend toward +Y: 15 steps (rise 0.18, run 0.26) x in [-1.05, 0.05], landing at z=2.70, y in [3.90, 5.40].
  * Green plaster wall on x=-1.10 (posters follow the staircase). White cabinet side + glass rail on x=0.05..0.15.
  * Door to the bathroom on the back wall (y=5.40), hinge at x=-0.925 -> object `Door_Bath` (origin = hinge).
  * Living room x in [0.15, 4.90], y in [-3.20, 5.40], double height ceiling z=5.40, black-framed glass wall at y=-3.20.
Run:  blender -b -P build_flood_house.py            (saves sets/flood_house.blend)
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import empire_director as ed  # noqa: E402

COL_NAME = "Set_FloodHouse"
PROJECT_TEX = ROOT / "projects" / "brian_bath_flood" / "textures"

RISE, RUN, STEPS = 0.18, 0.26, 15
TOP_Z = RISE * STEPS          # 2.70
TOP_Y = RUN * STEPS           # 3.90
BACK_Y = 5.40
GREEN_X = -1.10
ROOM_X1 = 4.90
WIN_Y = -3.20
CEIL_Z = 5.40


# ---------------------------------------------------------------- materials
def mat_simple(name, color, rough=0.6, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    return m


def mat_glass(name, tint=(0.88, 0.97, 0.95)):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    b.inputs["Base Color"].default_value = (*tint, 1.0)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.45
    if "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = 1.0
    return m


def mat_image(name, img_path, rough=0.5, emit_strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometry helpers
def _link(obj, col):
    col.objects.link(obj)
    return obj


def uv_box(obj, tile=1.0):
    """World-aligned box projection so textures keep real-world scale on any thin box/wedge."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvd = me.uv_layers.active.data
    mw = obj.matrix_world
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                uvd[li].uv = (v.y / tile, v.z / tile)
            elif ax == 1:
                uvd[li].uv = (v.x / tile, v.z / tile)
            else:
                uvd[li].uv = (v.x / tile, v.y / tile)


def add_box(col, name, xr, yr, zr, mat, tile=1.0, origin=None, bevel=0.0):
    """Axis-aligned box from ranges. `origin` makes the object pivot there (hinges)."""
    org = Vector(origin) if origin is not None else Vector((0, 0, 0))
    x0, x1 = xr
    y0, y1 = yr
    z0, z1 = zr
    pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    pts = [Vector(p) - org for p in pts]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    obj.location = org
    _link(obj, col)
    if mat:
        me.materials.append(mat)
    bpy.context.view_layer.update()
    uv_box(obj, tile)
    if bevel > 0:
        md = obj.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return obj


def add_prism_x(col, name, poly_yz, x0, x1, mat, tile=1.0):
    """Extrude a convex (y,z) polygon along X between x0 and x1."""
    n = len(poly_yz)
    verts = [(x0, y, z) for y, z in poly_yz] + [(x1, y, z) for y, z in poly_yz]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.validate()
    obj = bpy.data.objects.new(name, me)
    _link(obj, col)
    me.materials.append(mat)
    bpy.context.view_layer.update()
    # make sure normals face outward
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    uv_box(obj, tile)
    return obj


def add_cyl(col, name, center, radius, height, mat, axis="Z", seg=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=radius, depth=height, location=center)
    o = bpy.context.active_object
    o.name = name
    if axis == "X":
        o.rotation_euler = (0, math.radians(90), 0)
    elif axis == "Y":
        o.rotation_euler = (math.radians(90), 0, 0)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    _link(o, col)
    o.data.materials.append(mat)
    return o


def add_sphere(col, name, center, radius, mat, scale=(1, 1, 1), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=radius, location=center)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    for c in list(o.users_collection):
        c.objects.unlink(o)
    _link(o, col)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


_TREE_CACHE = {}


def place_gltf_instance(path, col, loc, rot_deg, scale):
    """Import a heavy photogrammetry glTF ONCE and re-use its mesh data for every further placement (saves GBs)."""
    key = str(path)
    if key not in _TREE_CACHE:
        before = set(bpy.data.objects)
        root = ed.import_gltf_to_collection(path, COL_NAME, location=loc, rotation_deg=rot_deg, scale=scale)
        new = [o for o in bpy.data.objects if o not in before and o is not root]
        _TREE_CACHE[key] = (root, new)
        return root
    src_root, src_objs = _TREE_CACHE[key]
    root = bpy.data.objects.new(f"{Path(path).stem}_Root_inst", None)
    col.objects.link(root)
    root.location = Vector(loc)
    root.rotation_euler = (0, 0, math.radians(rot_deg[2]))
    root.scale = (scale, scale, scale)
    mp = {}
    for o in src_objs:
        c = o.copy()          # shares mesh data
        col.objects.link(c)
        mp[o] = c
    for o, c in mp.items():
        if o.parent in mp:
            c.parent = mp[o.parent]
        else:
            c.parent = root
        c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return root


SLOPE_PLATE = RISE / RUN


def slope_z(y):
    """Z of the nose line (top of treads) at stair depth y."""
    return RISE / RUN * y + 0.20


# ---------------------------------------------------------------- build
def build():
    ed.clear_scene()
    scene = bpy.context.scene
    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    # --- materials
    oak = ed.make_polyhaven_pbr_mat("FH_OakFloor", "oak_wood_planks", uv_scale=(0.55, 0.55), roughness_mult=0.85, tint=(1.0, 0.93, 0.82, 1.0))
    oak_tread = ed.make_polyhaven_pbr_mat("FH_OakTread", "oak_wood_planks", uv_scale=(0.9, 0.9), roughness_mult=0.8, tint=(1.0, 0.88, 0.70, 1.0))
    oak_rail = ed.make_polyhaven_pbr_mat("FH_OakRail", "oak_wood_planks", uv_scale=(0.9, 0.9), roughness_mult=0.7, tint=(0.95, 0.74, 0.50, 1.0))
    green_wall = mat_simple("FH_GreenPlaster", (0.045, 0.105, 0.075), rough=0.82)
    tan_wall = mat_simple("FH_TanGrasscloth", (0.50, 0.33, 0.20), rough=0.9)
    white_paint = mat_simple("FH_WhitePaint", (0.93, 0.93, 0.91), rough=0.45)
    ceiling_mat = mat_simple("FH_Ceiling", (0.95, 0.95, 0.94), rough=0.8)
    black_metal = mat_simple("FH_BlackMetal", (0.02, 0.02, 0.025), rough=0.35, metal=0.6)
    bath_tile = ed.make_polyhaven_pbr_mat("FH_BathTile", "grey_tiles", uv_scale=(0.8, 0.8), roughness_mult=0.8, tint=(1.15, 1.15, 1.18, 1.0))
    glass = mat_glass("FH_Glass")
    glow_win = mat_simple("FH_BathWindowGlow", (1, 1, 1), emit=(1.0, 0.97, 0.9), emit_strength=14.0)
    lamp_glow = mat_simple("FH_LampGlow", (1, 1, 1), emit=(1.0, 0.94, 0.82), emit_strength=9.0, rough=0.4)

    # --- floors / ceiling
    add_box(col, "Floor_Living", (GREEN_X - 0.12, ROOM_X1 + 0.12), (WIN_Y - 0.12, BACK_Y + 0.12), (-0.06, 0.0), oak, tile=1.0)
    add_box(col, "Ceiling_Main", (GREEN_X - 0.12, ROOM_X1 + 0.12), (WIN_Y - 0.12, BACK_Y + 0.12), (CEIL_Z, CEIL_Z + 0.1), ceiling_mat)
    add_box(col, "Landing_Floor", (GREEN_X, 0.15), (TOP_Y, BACK_Y), (TOP_Z - 0.05, TOP_Z), oak_tread, tile=1.0)

    # --- walls
    add_box(col, "Wall_Green", (GREEN_X - 0.14, GREEN_X), (WIN_Y - 0.12, BACK_Y + 0.12), (0, CEIL_Z), green_wall, tile=1.0)
    add_box(col, "Wall_RightEnd", (ROOM_X1, ROOM_X1 + 0.14), (WIN_Y - 0.12, BACK_Y + 0.12), (0, CEIL_Z), white_paint, tile=1.0)
    # back wall (y=5.40): tan grasscloth around the door opening, white beyond the landing
    dx0, dx1 = -0.925, -0.025
    door_top = TOP_Z + 2.10
    add_box(col, "Wall_Back_L", (GREEN_X, dx0), (BACK_Y, BACK_Y + 0.12), (TOP_Z - 0.05, CEIL_Z), tan_wall, tile=1.0)
    add_box(col, "Wall_Back_R", (dx1, 0.15), (BACK_Y, BACK_Y + 0.12), (TOP_Z - 0.05, CEIL_Z), tan_wall, tile=1.0)
    add_box(col, "Wall_Back_Top", (dx0, dx1), (BACK_Y, BACK_Y + 0.12), (door_top, CEIL_Z), tan_wall, tile=1.0)
    add_box(col, "Wall_Back_Living", (0.15, ROOM_X1), (BACK_Y, BACK_Y + 0.12), (0, CEIL_Z), white_paint, tile=1.0)
    add_box(col, "Wall_Back_LowerLeft", (GREEN_X, 0.15), (BACK_Y, BACK_Y + 0.12), (0, TOP_Z - 0.05), white_paint, tile=1.0)
    # door frame (white) + hinged door slab (origin = hinge)
    add_box(col, "DoorFrame_L", (dx0 - 0.07, dx0), (BACK_Y - 0.03, BACK_Y + 0.15), (TOP_Z, door_top + 0.07), white_paint)
    add_box(col, "DoorFrame_R", (dx1, dx1 + 0.07), (BACK_Y - 0.03, BACK_Y + 0.15), (TOP_Z, door_top + 0.07), white_paint)
    add_box(col, "DoorFrame_T", (dx0, dx1), (BACK_Y - 0.03, BACK_Y + 0.15), (door_top, door_top + 0.07), white_paint)
    door = add_box(col, "Door_Bath", (dx0 + 0.005, dx1 - 0.005), (BACK_Y + 0.02, BACK_Y + 0.07), (TOP_Z + 0.01, door_top - 0.005), white_paint, origin=(dx0 + 0.005, BACK_Y + 0.045, 0.0))
    # panel relief + handle on the door (children of the hinge object)
    for zr in ((TOP_Z + 0.25, TOP_Z + 1.00), (TOP_Z + 1.12, TOP_Z + 1.95)):
        p = add_box(col, f"DoorPanel_{zr[0]:.2f}", (dx0 + 0.12, dx1 - 0.12), (BACK_Y - 0.003, BACK_Y + 0.02), zr, white_paint)
        p.parent = door
        p.matrix_parent_inverse = door.matrix_world.inverted()
    h = add_box(col, "DoorHandle", (dx1 - 0.14, dx1 - 0.05), (BACK_Y - 0.05, BACK_Y + 0.02), (TOP_Z + 1.02, TOP_Z + 1.06), black_metal, bevel=0.004)
    h.parent = door
    h.matrix_parent_inverse = door.matrix_world.inverted()

    # --- bathroom behind the door (bright, sunlit)
    add_box(col, "Bath_Floor", (-2.2, 2.6), (BACK_Y, BACK_Y + 3.4), (TOP_Z - 0.05, TOP_Z), bath_tile, tile=1.0)
    add_box(col, "Bath_WallBack", (-2.2, 2.6), (BACK_Y + 3.3, BACK_Y + 3.4), (TOP_Z, TOP_Z + 3.0), white_paint)
    add_box(col, "Bath_WallL", (-2.3, -2.2), (BACK_Y, BACK_Y + 3.4), (TOP_Z, TOP_Z + 3.0), white_paint)
    add_box(col, "Bath_WallR", (2.6, 2.7), (BACK_Y, BACK_Y + 3.4), (TOP_Z, TOP_Z + 3.0), white_paint)
    add_box(col, "Bath_Ceil", (-2.3, 2.7), (BACK_Y, BACK_Y + 3.4), (TOP_Z + 3.0, TOP_Z + 3.1), white_paint)
    add_box(col, "Bath_WindowGlow", (-1.3, 1.5), (BACK_Y + 3.28, BACK_Y + 3.30), (TOP_Z + 0.8, TOP_Z + 2.6), glow_win)

    # --- stairs: solid white wedge + oak treads + white risers
    poly = [(0.0, -0.03), (TOP_Y, -0.03), (TOP_Y, TOP_Z - 0.03)]
    add_prism_x(col, "Stair_Wedge", poly, -1.05, 0.06, white_paint)
    poly2 = [(0.0, -0.03), (TOP_Y, -0.03), (TOP_Y, TOP_Z), (0.0, 0.0)]
    add_prism_x(col, "Stair_Stringer", poly2, 0.06, 0.15, white_paint)
    for k in range(1, STEPS + 1):
        y0 = RUN * (k - 1)
        y1 = RUN * k
        z_top = RISE * k
        add_box(col, f"Tread_{k:02d}", (-1.06, 0.06), (y0 - 0.035, y1), (z_top - 0.04, z_top), oak_tread, tile=1.0, bevel=0.004)
        add_box(col, f"Riser_{k:02d}", (-1.06, 0.06), (y0, y0 + 0.02), (z_top - RISE, z_top - 0.04), white_paint)

    # cabinet doors on the +X face of the wedge + black handles
    for i in range(6):
        ya = 0.35 + i * 0.52
        yb = ya + 0.46
        top = max(0.30, SLOPE_PLATE * ya - 0.16)
        add_box(col, f"Cab_{i}", (0.15, 0.175), (ya, yb), (0.07, top), white_paint, bevel=0.006)
        add_box(col, f"CabHandle_{i}", (0.175, 0.20), (ya + 0.04, ya + 0.065), (min(top - 0.10, 0.30), min(top - 0.10, 0.30) + 0.16), black_metal, bevel=0.003)

    # glass railing + oak handrail + newel post
    gl = [(0.0, slope_z(0) + 0.02), (TOP_Y, slope_z(TOP_Y) + 0.02), (TOP_Y, slope_z(TOP_Y) + 0.88), (0.0, slope_z(0) + 0.88)]
    add_prism_x(col, "Rail_Glass_Slope", gl, 0.095, 0.105, glass)
    add_box(col, "Rail_Glass_Landing", (0.095, 0.105), (TOP_Y, BACK_Y), (TOP_Z, TOP_Z + 0.92), glass)
    hr = [(0.0, slope_z(0) + 0.88), (TOP_Y, slope_z(TOP_Y) + 0.88), (TOP_Y, slope_z(TOP_Y) + 0.97), (0.0, slope_z(0) + 0.97)]
    add_prism_x(col, "Rail_Wood_Slope", hr, 0.07, 0.14, oak_rail)
    add_box(col, "Rail_Wood_Landing", (0.07, 0.14), (TOP_Y, BACK_Y), (TOP_Z + 0.92, TOP_Z + 1.01), oak_rail)
    add_box(col, "Newel_Post", (0.03, 0.17), (-0.16, -0.02), (0.0, slope_z(0) + 0.97), white_paint, bevel=0.006)
    add_box(col, "Newel_Cap", (0.02, 0.18), (-0.17, -0.01), (slope_z(0) + 0.97, slope_z(0) + 1.03), oak_rail, bevel=0.008)

    # --- posters along the green wall (they climb with the stairs)
    frame_mat = mat_simple("FH_FrameBlack", (0.03, 0.03, 0.035), rough=0.4)
    poster_defs = [
        ("poster_sun.png", 1.05, 2.25), ("poster_arches.png", 2.15, 3.05), ("poster_circles.png", 3.25, 3.85),
        ("poster_arches.png", -1.35, 1.75), ("poster_circles.png", -2.30, 1.95), ("poster_sun.png", 4.55, 4.05),
    ]
    for i, (img, py, pz) in enumerate(poster_defs):
        pm = mat_image(f"FH_Poster_{i}", PROJECT_TEX / img, rough=0.6)
        w, hgt = 0.62, 0.82
        add_box(col, f"PosterFrame_{i}", (GREEN_X, GREEN_X + 0.035), (py - w / 2 - 0.03, py + w / 2 + 0.03), (pz - hgt / 2 - 0.03, pz + hgt / 2 + 0.03), frame_mat)
        pl = add_box(col, f"PosterArt_{i}", (GREEN_X + 0.035, GREEN_X + 0.040), (py - w / 2, py + w / 2), (pz - hgt / 2, pz + hgt / 2), pm)
        # image mapping: u along y, v along z
        me = pl.data
        uvd = me.uv_layers.active.data
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uvd[li].uv = ((v.y - (py - w / 2)) / w, (v.z - (pz - hgt / 2)) / hgt)

    # --- glass wall with black mullions (y = -3.20) + outdoor ground/trees
    for xi, x in enumerate((GREEN_X, 0.65, 2.0, 3.35, ROOM_X1 - 0.08)):
        add_box(col, f"Mullion_V{xi}", (x, x + 0.08), (WIN_Y - 0.06, WIN_Y + 0.06), (0, CEIL_Z), black_metal)
    for zi, z in enumerate((0.0, 1.2, 2.7, 4.2, CEIL_Z - 0.08)):
        add_box(col, f"Mullion_H{zi}", (GREEN_X, ROOM_X1), (WIN_Y - 0.06, WIN_Y + 0.06), (z, z + 0.08), black_metal)
    grass = ed.make_polyhaven_pbr_mat("FH_OutsideGrass", "leafy_grass", uv_scale=(14, 14), roughness_mult=1.0, tint=(0.8, 0.95, 0.7, 1.0))
    add_box(col, "Outside_Ground", (-40, 40), (-70, WIN_Y - 0.5), (-0.3, -0.05), grass, tile=1.0)
    patio = ed.make_polyhaven_pbr_mat("FH_Patio", "concrete_floor_02", uv_scale=(1.2, 1.2), roughness_mult=1.0, tint=(1.1, 1.08, 1.05, 1.0))
    add_box(col, "Outside_Patio", (GREEN_X - 3, ROOM_X1 + 3), (-7.0, WIN_Y), (-0.06, -0.04), patio, tile=1.0)
    trees = [("jacaranda_tree", (-1.0, -12.5), 0.0, 1.0), ("tree_small_02", (3.8, -10.5), 40.0, 1.3), ("jacaranda_tree", (9.0, -15.0), 120.0, 1.1),
             ("tree_small_02", (-7.0, -9.5), 200.0, 1.2), ("tree_small_02", (13.0, -11.0), 80.0, 1.0)]
    for i, (nm, (tx, ty), rz, sc) in enumerate(trees):
        gl_path = ed.ASSETS_DIR / "foliage" / nm / f"{nm}.gltf"
        if gl_path.exists():
            place_gltf_instance(gl_path, col, (tx, ty, -0.05), (0, 0, rz), sc)
    for i, (sx, sy) in enumerate(((-0.4, -5.2), (1.6, -5.6), (3.9, -5.0), (-2.0, -6.2))):
        gl_path = ed.ASSETS_DIR / "foliage" / "shrub_01" / "shrub_01.gltf"
        if gl_path.exists():
            place_gltf_instance(gl_path, col, (sx, sy, -0.05), (0, 0, 70 * i), 1.1)

    # --- living room furniture & decor
    teal = mat_simple("FH_RugTeal", (0.07, 0.30, 0.30), rough=0.95)
    add_box(col, "Rug", (1.0, 4.3), (-2.3, 1.6), (0.0, 0.016), teal, bevel=0.004)
    sofa_fab = mat_simple("FH_SofaOat", (0.78, 0.70, 0.58), rough=0.92)
    add_box(col, "Sofa_Seat", (1.4, 4.2), (-2.9, -1.95), (0.14, 0.46), sofa_fab, bevel=0.06)
    add_box(col, "Sofa_Back", (1.4, 4.2), (-3.0, -2.55), (0.14, 0.98), sofa_fab, bevel=0.07)
    add_box(col, "Sofa_ArmL", (1.3, 1.55), (-3.0, -1.95), (0.14, 0.72), sofa_fab, bevel=0.06)
    add_box(col, "Sofa_ArmR", (4.05, 4.3), (-3.0, -1.95), (0.14, 0.72), sofa_fab, bevel=0.06)
    for (cx, cr) in ((1.9, 0.0), (2.8, 0.0), (3.6, 0.0)):
        add_box(col, f"Sofa_Cushion_{cx}", (cx - 0.35, cx + 0.35), (-2.5, -1.95), (0.46, 0.66), mat_simple("FH_SofaCushion", (0.55, 0.30, 0.20), rough=0.9), bevel=0.05)
    coffee_top = ed.make_polyhaven_pbr_mat("FH_CoffeeOak", "oak_wood_planks", uv_scale=(0.8, 0.8), roughness_mult=0.7, tint=(0.9, 0.7, 0.5, 1.0))
    add_box(col, "CoffeeTable_Top", (2.0, 3.3), (-0.9, -0.2), (0.38, 0.43), coffee_top, bevel=0.012)
    for lx in (2.06, 3.2):
        for ly in (-0.84, -0.3):
            add_box(col, f"CoffeeLeg_{lx}_{ly}", (lx, lx + 0.05), (ly, ly + 0.05), (0.0, 0.38), black_metal)
    for i, (bc, bz) in enumerate(((0.68, 0.43), (0.12, 0.47), (0.5, 0.51))):
        bm = mat_simple(f"FH_Book_{i}", (0.8 if i == 0 else 0.15, 0.25 if i == 0 else 0.35, 0.2 if i != 1 else 0.7), rough=0.6)
        add_box(col, f"Book_{i}", (2.3 - i * 0.02, 2.3 + 0.28 - i * 0.02), (-0.7, -0.45), (bz - 0.04, bz), bm, bevel=0.004)
    # console table near the stairs' foot (wooden table seen in the original)
    add_box(col, "Console_Top", (0.45, 1.0), (-2.5, -1.4), (0.70, 0.75), coffee_top, bevel=0.01)
    for lx in (0.48, 0.94):
        for ly in (-2.46, -1.46):
            add_box(col, f"ConsoleLeg_{lx}_{ly}", (lx, lx + 0.04), (ly, ly + 0.04), (0.0, 0.70), black_metal)
    plant = ed.ASSETS_DIR / "props" / "potted_plant_01" / "potted_plant_01.gltf"
    if plant.exists():
        place_gltf_instance(plant, col, (4.35, 3.6, 0.0), (0, 0, 0), 2.2)
        place_gltf_instance(plant, col, (0.7, -2.1, 0.75), (0, 0, 0), 1.1)

    # pendant globes (the round white lamps seen in the original)
    for i, (lx, ly, lz, r) in enumerate(((1.35, 0.5, 4.2, 0.20), (1.9, 1.4, 4.7, 0.17), (3.0, -0.4, 4.45, 0.22), (2.5, 2.6, 4.85, 0.18))):
        add_sphere(col, f"Pendant_{i}", (lx, ly, lz), r, lamp_glow)
        add_cyl(col, f"PendantCord_{i}", (lx, ly, (lz + CEIL_Z) / 2), 0.006, CEIL_Z - lz, black_metal, seg=8)

    # save
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.data and "Bevel" not in ob.modifiers and ob.name.startswith(("Tread", "Floor")):
            pass
    out = ROOT / "sets" / "flood_house.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    print("SAVED", out, "objects:", len(bpy.data.objects))


if __name__ == "__main__":
    build()
