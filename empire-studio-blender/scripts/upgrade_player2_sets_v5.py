"""Permanent Empire Cinema 2.5 Set Upgrade (v5):
1. sets/school_gym.blend:
   - Fix ALL baked bleacher spectators (re-parent lower-leg shins from Av_Hip to Av_Knee + add solid Knee/Ankle/Elbow/Wrist bridges!)
   - Fix Gym_RedBrick & Gym_UpperWall uniform cubic UVs + crisp subtle normal strength.
2. sets/school_courtyard.blend:
   - Add real architectural double glass+aluminum school main entrance doors, push-bars, sidelights, transom,
     warm interior vestibule, flanking bronze sconces, and EMPIRE HIGH SCHOOL portico plaque!
   - Fix School_MainBldg brick facade uniform cubic UVs (zero stretched vertical seams!).
3. sets/nana_house_brian_room.blend:
   - Remove stray origin clutter under Nana's kitchen table (blue backpack, duplicate trophy, stray shrub).
   - Rebuild Kit_BackWall cleanly around the window cutout (zero boolean diagonal artifacts!), crystal-clear Fresnel glass,
     and move Kit_WindowSun outside to Y=7.2 so the real 3D backyard shines through!
"""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

SETS_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\sets")
SIGN_TEX = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\assets\textures\empire_high_sign.png")


def hex_rgba(h: str, a: float = 1.0):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return (r ** 2.2, g ** 2.2, b ** 2.2, a)


def make_pbr_mat(name: str, color_hex: str, rough: float = 0.45, metal: float = 0.0, emit_hex=None, emit_str: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_rgba(color_hex)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit_hex and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = hex_rgba(emit_hex)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_fresnel_glass(name: str, blend: float = 0.08, tint_hex: str = "#d8ecff"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = hex_rgba(tint_hex)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.025
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def cube_project_world_uv(obj, tile_meters: float = 2.4):
    """Apply clean, seamless world-space cubic UV projection so bricks/plaster NEVER stretch or seam."""
    if not obj or obj.type != "MESH" or not obj.data:
        return
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    mw = obj.matrix_world
    scale = 1.0 / max(0.1, tile_meters)
    for f in bm.faces:
        # Compute world normal
        n = (mw.to_3x3() @ f.normal).normalized()
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            wco = mw @ loop.vert.co
            if ax >= ay and ax >= az:
                u, v = wco.y * scale, wco.z * scale
            elif ay >= ax and ay >= az:
                u, v = wco.x * scale, wco.z * scale
            else:
                u, v = wco.x * scale, wco.y * scale
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
    me.update()


def add_box(col, name, loc, size, mat, rot=(0, 0, 0), shadow=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    ob.visible_shadow = shadow
    if mat:
        ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def _mesh_wbounds(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


def upgrade_school_gym():
    path = SETS_DIR / "school_gym.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    print("\n=== UPGRADING school_gym.blend ===")

    # 1. Fix ALL baked bleacher spectators (re-parent shins from Av_Hip -> Av_Knee + add Knee/Ankle bridges!)
    hips = [o for o in bpy.data.objects if o.name.startswith("Av_Hip_L") or o.name.startswith("Av_Hip_R")]
    fixed_legs = 0
    for hip in hips:
        # Find corresponding Av_Knee child
        knee = next((c for c in hip.children if c.name.startswith("Av_Knee_")), None)
        if not knee:
            continue
        ankle = next((c for c in knee.children if c.name.startswith("Av_Ankle_")), None)
        col = hip.users_collection[0] if hip.users_collection else bpy.context.scene.collection

        # Save posed rotations, temporarily zero them to measure cleanly in rest pose!
        old_hip_rot = hip.rotation_euler.copy()
        old_knee_rot = knee.rotation_euler.copy()
        hip.rotation_euler = Euler((0, 0, 0), "XYZ")
        knee.rotation_euler = Euler((0, 0, 0), "XYZ")
        bpy.context.view_layer.update()

        knee_z = (knee.matrix_world @ Vector((0, 0, 0))).z
        knee_desc = set(knee.children_recursive)
        knee_desc.add(knee)

        # Re-parent shin meshes under Av_Knee!
        for ob in list(hip.children_recursive):
            if ob.type != "MESH" or ob in knee_desc:
                continue
            x0, x1, y0, y1, z0, z1 = _mesh_wbounds(ob)
            z_mid = 0.5 * (z0 + z1)
            if z_mid < knee_z + 0.01:
                wmat = ob.matrix_world.copy()
                ob.parent = knee
                ob.matrix_parent_inverse = knee.matrix_world.inverted()
                ob.matrix_world = wmat
                fixed_legs += 1

        bpy.context.view_layer.update()
        # Add solid KneeCap & AnkleBridge if not already present
        shin_meshes = [o for o in knee.children if o.type == "MESH" and "Bridge" not in o.name and "Cap" not in o.name]
        if shin_meshes:
            shin = max(shin_meshes, key=lambda o: (_mesh_wbounds(o)[5] - _mesh_wbounds(o)[4]))
            x0, x1, y0, y1, z0, z1 = _mesh_wbounds(shin)
            smat = shin.data.materials[0] if shin.data.materials else None
            kp = knee.matrix_world @ Vector((0, 0, 0))
            sx, sy = (x1 - x0), (y1 - y0)

            cap_name = f"FixKneeCap_{knee.name}"
            if not bpy.data.objects.get(cap_name):
                b = add_box(col, cap_name, (0.5 * (x0 + x1), 0.5 * (y0 + y1), kp.z + 0.004), (sx * 0.94, sy * 0.94, 0.115), smat)
                bpy.context.view_layer.update()
                wm = b.matrix_world.copy(); b.parent = knee; b.matrix_parent_inverse = knee.matrix_world.inverted(); b.matrix_world = wm

            if ankle:
                ank_name = f"FixAnkleBridge_{ankle.name}"
                if not bpy.data.objects.get(ank_name):
                    b = add_box(col, ank_name, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0 - 0.015), (sx * 0.88, sy * 0.88, 0.16), smat)
                    bpy.context.view_layer.update()
                    wm = b.matrix_world.copy(); b.parent = ankle; b.matrix_parent_inverse = ankle.matrix_world.inverted(); b.matrix_world = wm

        # Restore seated pose!
        hip.rotation_euler = old_hip_rot
        knee.rotation_euler = old_knee_rot

    # Also add WristBridge on baked gym spectators so no arm gaps either!
    fores = [o for o in bpy.data.objects if o.name.startswith("Av_Fore_L") or o.name.startswith("Av_Fore_R")]
    for fore in fores:
        col = fore.users_collection[0] if fore.users_collection else bpy.context.scene.collection
        old_r = fore.rotation_euler.copy()
        fore.rotation_euler = Euler((0, 0, 0), "XYZ")
        bpy.context.view_layer.update()
        fmeshes = [o for o in fore.children if o.type == "MESH" and "Bridge" not in o.name and "Cap" not in o.name]
        if fmeshes:
            hand_m = min(fmeshes, key=lambda o: _mesh_wbounds(o)[4])
            hx0, hx1, hy0, hy1, hz0, hz1 = _mesh_wbounds(hand_m)
            hmat = hand_m.data.materials[0] if hand_m.data.materials else None
            wname = f"FixWristBridge_{fore.name}"
            if not bpy.data.objects.get(wname):
                b = add_box(col, wname, (0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1), hz1 + 0.022), ((hx1 - hx0) * 0.90, (hy1 - hy0) * 0.90, 0.10), hmat)
                bpy.context.view_layer.update()
                wm = b.matrix_world.copy(); b.parent = fore; b.matrix_parent_inverse = fore.matrix_world.inverted(); b.matrix_world = wm
        fore.rotation_euler = old_r

    print(f"  Fixed {fixed_legs} baked bleacher shin meshes across {len(hips)} legs + {len(fores)} wrists!")

    # 2. Fix Gym Wall UVs & Material Crispness (eliminate blurry/stretched brick/plaster walls!)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Wall_") and ("_Low" in o.name or "_High" in o.name):
            cube_project_world_uv(o, tile_meters=2.6 if "_Low" in o.name else 3.2)
    for mname, tile_sc, norm_str in (("Gym_RedBrick", (1.0, 1.0, 1.0), 0.35), ("Gym_UpperWall", (1.0, 1.0, 1.0), 0.25)):
        mat = bpy.data.materials.get(mname)
        if mat and mat.use_nodes:
            for n in mat.node_tree.nodes:
                if n.type == "MAPPING":
                    n.inputs["Scale"].default_value = tile_sc
                elif n.type == "NORMAL_MAP":
                    n.inputs["Strength"].default_value = norm_str
                elif n.type == "BUMP":
                    n.inputs["Strength"].default_value = norm_str

    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    print("  SAVED school_gym.blend!")


def upgrade_school_courtyard():
    path = SETS_DIR / "school_courtyard.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    print("\n=== UPGRADING school_courtyard.blend ===")

    col = bpy.data.collections.get("SchoolCourtyard") or bpy.context.scene.collection

    # Remove previous entrance upgrade if re-running
    for o in list(bpy.data.objects):
        if o.name.startswith("SchoolEnt_"):
            bpy.data.objects.remove(o, do_unlink=True)

    # 1. Fix School_MainBldg brick facade UVs (zero ugly vertical seams!)
    bldg = bpy.data.objects.get("School_MainBldg")
    if bldg:
        cube_project_world_uv(bldg, tile_meters=2.2)
    ymat = bpy.data.materials.get("Yard_Brick")
    if ymat and ymat.use_nodes:
        for n in ymat.node_tree.nodes:
            if n.type == "MAPPING":
                n.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
            elif n.type == "NORMAL_MAP":
                n.inputs["Strength"].default_value = 0.38
            elif n.type == "BUMP":
                n.inputs["Strength"].default_value = 0.32

    # 2. Apply crisp "EMPIRE HIGH SCHOOL" sign texture onto School_CrestBar!
    crest = bpy.data.objects.get("School_CrestBar")
    if crest and SIGN_TEX.exists():
        # Create a clean front-facing sign plaque 2cm in front of School_CrestBar so UVs are 100% crisp & upright!
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 9.93, 4.92), rotation=(math.radians(90), 0, 0))
        sign = bpy.context.active_object
        sign.name = "SchoolEnt_SignPlaque"
        sign.scale = (5.45, 0.42, 1.0)
        for c in list(sign.users_collection):
            c.objects.unlink(sign)
        col.objects.link(sign)
        smat = bpy.data.materials.new("SchoolEnt_SignMat")
        smat.use_nodes = True
        nt = smat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(SIGN_TEX), check_existing=True)
        img.pack()
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.28
        bsdf.inputs["Metallic"].default_value = 0.22
        sign.data.materials.append(smat)

    # 3. Build Real Architectural School Main Entrance (Y = 12.48, Z = 0.66..4.35)!
    mat_frame = make_pbr_mat("SchoolEnt_AlumDark", "#1d2636", rough=0.30, metal=0.78)
    mat_door  = make_pbr_mat("SchoolEnt_DoorNavy", "#1b2b4a", rough=0.34, metal=0.45)
    mat_steel = make_pbr_mat("SchoolEnt_Steel", "#c8d0dc", rough=0.22, metal=0.92)
    mat_stone = make_pbr_mat("SchoolEnt_StoneTrim", "#d2cbbd", rough=0.65, metal=0.0)
    mat_brass = make_pbr_mat("SchoolEnt_Brass", "#c4963c", rough=0.28, metal=0.88)
    mat_glass = make_fresnel_glass("SchoolEnt_DoorGlass", blend=0.14, tint_hex="#cce2f8")
    mat_lobby = make_pbr_mat("SchoolEnt_LobbyWall", "#ebe0cc", rough=0.75, emit_hex="#ffe8b8", emit_str=0.85)
    mat_bulb  = make_pbr_mat("SchoolEnt_LanternBulb", "#fff0c8", rough=0.1, emit_hex="#ffdca0", emit_str=12.0)

    # Recessed stone surround frame (left, right, top lintel, threshold step)
    add_box(col, "SchoolEnt_SurroundL", (-2.42, 12.42, 2.52), (0.34, 0.30, 3.74), mat_stone)
    add_box(col, "SchoolEnt_SurroundR", (2.42, 12.42, 2.52), (0.34, 0.30, 3.74), mat_stone)
    add_box(col, "SchoolEnt_Lintel",    (0.0, 12.40, 4.30), (5.24, 0.36, 0.28), mat_stone)
    add_box(col, "SchoolEnt_Threshold", (0.0, 12.35, 0.68), (4.85, 0.48, 0.08), mat_stone)

    # Warm illuminated lobby backdrop right behind glass (so doors feel deep & alive!)
    add_box(col, "SchoolEnt_LobbyBack", (0.0, 12.48, 2.48), (4.42, 0.04, 3.55), mat_lobby, shadow=False)

    # Outer dark-aluminum door/sidelight perimeter mullions
    add_box(col, "SchoolEnt_FrameTop",  (0.0, 12.38, 4.12), (4.50, 0.14, 0.10), mat_frame)
    add_box(col, "SchoolEnt_FrameMid",  (0.0, 12.38, 3.12), (4.50, 0.14, 0.10), mat_frame)
    add_box(col, "SchoolEnt_MullionLL", (-2.22, 12.38, 2.40), (0.10, 0.14, 3.52), mat_frame)
    add_box(col, "SchoolEnt_MullionL",  (-1.38, 12.38, 2.40), (0.10, 0.14, 3.52), mat_frame)
    add_box(col, "SchoolEnt_MullionC",  (0.0, 12.38, 2.40),   (0.07, 0.14, 3.52), mat_frame)
    add_box(col, "SchoolEnt_MullionR",  (1.38, 12.38, 2.40),  (0.10, 0.14, 3.52), mat_frame)
    add_box(col, "SchoolEnt_MullionRR", (2.22, 12.38, 2.40),  (0.10, 0.14, 3.52), mat_frame)

    # Twin Entrance Doors (Left & Right leaves: kick-plates + stiles + rails + glass + push bars + handles!)
    for side, sx in (("L", -0.69), ("R", 0.69)):
        add_box(col, f"SchoolEnt_Kick_{side}",   (sx, 12.38, 1.05), (1.26, 0.09, 0.72), mat_door)
        add_box(col, f"SchoolEnt_TopRail_{side}",(sx, 12.38, 3.00), (1.26, 0.09, 0.12), mat_door)
        add_box(col, f"SchoolEnt_MidRail_{side}",(sx, 12.38, 1.72), (1.26, 0.09, 0.10), mat_door)
        add_box(col, f"SchoolEnt_Glass_{side}",  (sx, 12.40, 2.34), (1.14, 0.02, 1.24), mat_glass, shadow=False)
        # Brushed steel horizontal push bar + vertical exterior pull handle near center!
        add_box(col, f"SchoolEnt_PushBar_{side}",(sx, 12.31, 1.72), (1.02, 0.05, 0.055), mat_steel)
        hx = -0.14 if side == "L" else 0.14
        add_box(col, f"SchoolEnt_Handle_{side}", (hx, 12.28, 1.82), (0.035, 0.08, 0.44), mat_steel)

    # Sidelight & Transom glass panes
    for side, sx in (("L", -1.80), ("R", 1.80)):
        add_box(col, f"SchoolEnt_SideBase_{side}", (sx, 12.38, 1.05), (0.76, 0.10, 0.72), mat_door)
        add_box(col, f"SchoolEnt_SideGlass_{side}",(sx, 12.40, 2.25), (0.72, 0.02, 1.68), mat_glass, shadow=False)
    for idx, sx in enumerate((-1.80, -0.69, 0.69, 1.80)):
        w = 0.72 if abs(sx) > 1.2 else 1.24
        add_box(col, f"SchoolEnt_Transom_{idx}", (sx, 12.40, 3.62), (w, 0.02, 0.88), mat_glass, shadow=False)

    # Flanking Warm Brass Wall Lantern Sconces
    for side, sx in (("L", -2.85), ("R", 2.85)):
        add_box(col, f"SchoolEnt_SconceBase_{side}", (sx, 12.44, 2.78), (0.20, 0.12, 0.42), mat_brass)
        add_box(col, f"SchoolEnt_SconceBulb_{side}", (sx, 12.36, 2.78), (0.14, 0.14, 0.28), mat_bulb, shadow=False)
        add_box(col, f"SchoolEnt_SconceCap_{side}",  (sx, 12.36, 2.96), (0.22, 0.22, 0.06), mat_brass)

    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    print("  SAVED school_courtyard.blend with full architectural School Entrance + crisp Brick UVs!")


def upgrade_nana_house():
    path = SETS_DIR / "nana_house_brian_room.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    print("\n=== UPGRADING nana_house_brian_room.blend ===")

    col = bpy.data.collections.get("NanaHouse") or bpy.context.scene.collection

    # 1. Remove stray origin clutter under Nana's kitchen table (blue backpack, duplicate trophy, stray shrub!)
    remove_exact = {
        "front_pocket", "main_body", "side_mesh_l", "side_mesh_r", "strap_l", "strap_r",
        "top_loop", "zip_front", "zip_main",
        "base_low.001", "base_top.001", "cup_body.001", "handles.001", "plaque.001",
        "shrub_01_a",
    }
    removed = 0
    for o in list(bpy.data.objects):
        if o.name in remove_exact:
            bpy.data.objects.remove(o, do_unlink=True)
            removed += 1
    print(f"  Removed {removed} stray under-table clutter meshes!")

    # 2. Rebuild Kit_BackWall cleanly with 4 crisp rectangular segments around window X=[-0.33, 1.23], Z=[1.40, 2.50]
    #    (eliminating the diagonal boolean face artifact seen behind PLAYER ZERO DETECTED!)
    old_bw = bpy.data.objects.get("Kit_BackWall")
    wall_mat = old_bw.data.materials[0] if (old_bw and old_bw.data.materials) else None
    if old_bw:
        bpy.data.objects.remove(old_bw, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith("Kit_BackWall_Seg"):
            bpy.data.objects.remove(o, do_unlink=True)

    # Full wall X=[-5.10, 5.10], Y=[3.88, 4.12], Z=[-0.05, 3.25]; window opening X=[-0.33, 1.23], Z=[1.40, 2.50]
    add_box(col, "Kit_BackWall_SegL",   (-2.715, 4.00, 1.60), (4.77, 0.24, 3.30), wall_mat)
    add_box(col, "Kit_BackWall_SegR",   (3.165,  4.00, 1.60), (3.87, 0.24, 3.30), wall_mat)
    add_box(col, "Kit_BackWall_SegBot", (0.45,   4.00, 0.675),(1.56, 0.24, 1.45), wall_mat)
    add_box(col, "Kit_BackWall_SegTop", (0.45,   4.00, 2.875),(1.56, 0.24, 0.75), wall_mat)

    # Also rebuild Kit_Backsplash cleanly around window (stops at Z=1.40 beneath the window!)
    old_bs = bpy.data.objects.get("Kit_Backsplash")
    bs_mat = old_bs.data.materials[0] if (old_bs and old_bs.data.materials) else None
    if old_bs:
        bpy.data.objects.remove(old_bs, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith("Kit_Backsplash_Seg"):
            bpy.data.objects.remove(o, do_unlink=True)
    add_box(col, "Kit_Backsplash_SegL",   (-2.265, 3.84, 1.38), (3.87, 0.04, 0.86), bs_mat)
    add_box(col, "Kit_Backsplash_SegR",   (2.315,  3.84, 1.38), (2.17, 0.04, 0.86), bs_mat)
    add_box(col, "Kit_Backsplash_SegBot", (0.45,   3.84, 1.175),(1.56, 0.04, 0.45), bs_mat)

    # Make Kit_WinGlass crystal clear thin glass (no milky glare!) & move Kit_WindowSun outside at Y=7.2!
    wg = bpy.data.objects.get("Kit_WinGlass")
    if wg:
        wg.data.materials.clear()
        wg.data.materials.append(make_fresnel_glass("Kit_CrystalGlass", blend=0.05, tint_hex="#eef7ff"))
        wg.visible_shadow = False

    wsun = bpy.data.objects.get("Kit_WindowSun")
    if wsun:
        wsun.location = Vector((0.45, 7.20, 2.85))
        wsun.visible_camera = False

    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    print("  SAVED nana_house_brian_room.blend with spotless kitchen & crystal-clear backyard window!")


def main():
    upgrade_school_gym()
    upgrade_school_courtyard()
    upgrade_nana_house()
    print("\n[V5_SETS_UPGRADE_COMPLETE]")


if __name__ == "__main__":
    main()
