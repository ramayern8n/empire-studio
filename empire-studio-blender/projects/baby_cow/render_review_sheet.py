"""Render 4-panel Asset & Pasture Review Sheet for Empire Studios 'Baby Cow' Short (Cycles OptiX)."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import canonical_cast as cc


def append_collection(blend_path: Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    return bpy.data.collections.get(col_name)


def extract_brian_cap_pivot(brian: dict):
    """Group Brian's canonical purple 'ES' cap meshes cleanly under a movable pivot (zero geometry change!)."""
    head = brian.get("head")
    if not head:
        return None
    # Under Av_Head, the hair+cap container is the non-mesh child Empty (node 46 in GLB)
    hair_cap_group = None
    for ch in head.children:
        if ch.type == "EMPTY" and len(ch.children) > 20:
            hair_cap_group = ch
            break
    if not hair_cap_group:
        return None

    # Identify cap meshes: every child under hair_cap_group that is purple cap fabric,
    # gold buckle/button, OR transparent ES embroidered decal!
    cap_objs = []
    for o in hair_cap_group.children:
        if o.type != "MESH" or not o.data or not o.data.materials:
            continue
        mat = o.data.materials[0]
        if not mat or not mat.use_nodes:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        bc = bsdf.inputs["Base Color"]
        is_cap = False
        if bsdf.inputs["Alpha"].is_linked:
            # Embroidered "ES" logo decal on cap!
            is_cap = True
        elif bc.is_linked:
            # Cap cloth has purple/dark-purple texture; hair is brown (R > B)!
            tex_node = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"), None)
            if tex_node and tex_node.image:
                img = tex_node.image
                w, h = img.size[0], img.size[1]
                if w > 0 and h > 0:
                    px = img.pixels
                    # Sample 5 points so we never miss purple/gold texture even if center is dark
                    for fx, fy in ((0.5, 0.5), (0.25, 0.25), (0.75, 0.75), (0.5, 0.25), (0.25, 0.5)):
                        idx = (int(fy * (h - 1)) * w + int(fx * (w - 1))) * 4
                        r, g, b, a = px[idx], px[idx + 1], px[idx + 2], px[idx + 3]
                        if (b > g * 1.12) or (a < 0.95) or (r > 0.50 and g > 0.30 and b < 0.15):
                            is_cap = True
                            break
        else:
            r, g, b = bc.default_value[0], bc.default_value[1], bc.default_value[2]
            if (b > r and b > g) or (r > 0.40 and g > 0.18 and b < 0.05):
                is_cap = True
        if is_cap:
            cap_objs.append(o)

    print(f"[cap] Identified {len(cap_objs)} cap meshes under Brian's Av_Head")
    if not cap_objs:
        return None

    # Place cap_pivot at identity inside hair_cap_group and keep each cap mesh's exact local matrix!
    cap_pivot = bpy.data.objects.new("Brian_Cap_Pivot", None)
    brian["collection"].objects.link(cap_pivot)
    cap_pivot.parent = hair_cap_group
    cap_pivot.location = Vector((0, 0, 0))
    cap_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
    cap_pivot.scale = (1, 1, 1)

    for o in cap_objs:
        ml = o.matrix_local.copy()
        o.parent = cap_pivot
        o.matrix_local = ml
    return cap_pivot, cap_objs


def run_review_sheet():
    pasture_blend = ed.SETS_DIR / "sunny_pasture.blend"
    bpy.ops.wm.open_mainfile(filepath=str(pasture_blend))

    # Fast crisp OptiX setup for 4-panel review sheet
    ed.setup_render_gpu(engine="CYCLES", width=720, height=1280, samples=28, exposure=0.04, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    bpy.context.scene.cycles.adaptive_threshold = 0.035
    bpy.context.scene.cycles.max_bounces = 6
    bpy.context.scene.cycles.diffuse_bounces = 2
    bpy.context.scene.cycles.glossy_bounces = 2
    bpy.context.scene.cycles.transparent_max_bounces = 64

    # Append reusable assets
    append_collection(ed.ASSETS_DIR / "props" / "livestock_trailer.blend", "LivestockTrailer")
    append_collection(ed.ASSETS_DIR / "creatures" / "cow_calf.blend", "CowCalf")
    append_collection(ed.ASSETS_DIR / "creatures" / "giant_bull_cow.blend", "GiantCow")

    trailer_root = bpy.data.objects.get("Trailer_Root")
    door_pivot = bpy.data.objects.get("Trailer_Door_Pivot")
    eyes_root = bpy.data.objects.get("Trailer_GlowingEyes")
    calf_root = bpy.data.objects.get("CowCalf_Root")
    calf_head = bpy.data.objects.get("CowCalf_Head")
    giant_root = bpy.data.objects.get("GiantCow_Root")
    giant_head = bpy.data.objects.get("GiantCow_Head")
    giant_jaw = bpy.data.objects.get("GiantCow_Jaw")
    giant_tongue = bpy.data.objects.get("GiantCow_Tongue")

    # Place trailer cleanly in hero clearing (back door at y = -0.30, facing -Y)
    trailer_root.location = Vector((0.0, 1.50, 0.0))
    trailer_root.rotation_euler = Euler((0, 0, math.radians(-10)), "XYZ")

    # Load Canonical Brian!
    brian = cc.load_canonical_character("brian", expression="confident", location=(0.05, -1.55, 0.0), rot_z_deg=172.0)
    cap_res = extract_brian_cap_pivot(brian)
    cap_pivot, cap_objs = cap_res if cap_res else (None, [])

    out_dir = STUDIO_ROOT / "projects" / "baby_cow" / "review"
    out_dir.mkdir(parents=True, exist_ok=True)

    # ==================== PANEL 1: SUNNY PASTURE + TRAILER + BRIAN ====================
    calf_root.location = Vector((0.0, 1.10, 0.48))
    giant_root.location = Vector((0.0, 25.0, -10.0))  # Offscreen
    door_pivot.rotation_euler = Euler((0, 0, 0), "XYZ")
    eyes_root.hide_render = True

    ed.create_camera("Cam_Rev1", (0.58, -5.05, 1.15), (0.0, 0.65, 1.50), lens=35.0, dof_fstop=5.0, dof_dist=4.0)
    bpy.context.scene.render.filepath = str(out_dir / "rev_1_pasture_trailer.png")
    bpy.ops.render.render(write_still=True)

    # ==================== PANEL 2: CUTE BABY CALF + BRIAN LAUGHING + GLOWING EYES ====================
    door_pivot.rotation_euler = Euler((0, 0, math.radians(-118)), "XYZ")
    eyes_root.hide_render = False
    eyes_root.location = Vector((0.05, 0.75, 1.72))  # Clearly visible symmetric glowing eyes above calf!
    calf_root.location = Vector((0.46, -1.65, 0.0))
    calf_root.rotation_euler = Euler((0, 0, math.radians(-24)), "XYZ")
    calf_head.rotation_euler = Euler((math.radians(8), 0, math.radians(14)), "XYZ")

    brian["world"].location = Vector((-0.58, -1.55, 0.0))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(24)), "XYZ")
    cc.set_canonical_face(brian, "laughChevron")
    cc.pose_joint(brian, "lean", (14, 0, 0))
    cc.pose_joint(brian, "head", (-6, 0, -14))
    cc.pose_joint(brian, "shoulder_L", (52, -16, 10))
    cc.pose_joint(brian, "fore_L", (16, 0, 0))
    cc.pose_joint(brian, "shoulder_R", (22, 18, 0))
    cc.pose_joint(brian, "fore_R", (48, 0, 0))

    ed.create_camera("Cam_Rev2", (-0.06, -4.35, 0.92), (0.04, -0.75, 0.85), lens=42.0, dof_fstop=3.5, dof_dist=2.75)
    bpy.context.scene.render.filepath = str(out_dir / "rev_2_calf_closeup.png")
    bpy.ops.render.render(write_still=True)

    # ==================== PANEL 3: GIANT HORNED COW + WET PINK TONGUE SIDE-HERO ====================
    def set_tree_hide(root_obj, hidden: bool):
        if not root_obj:
            return
        root_obj.hide_render = hidden
        for ch in root_obj.children_recursive:
            ch.hide_render = hidden

    for nm in ("Trailer_Wall_L", "Trailer_Wall_R", "Trailer_Roof", "Trailer_Front", "Trailer_Door_Pivot"):
        set_tree_hide(bpy.data.objects.get(nm), True)
    set_tree_hide(eyes_root, True)

    # Facing -Y: +rot_x pitches head DOWN to glare at Brian; +rot_x opens jaw DOWNWARD!
    giant_root.location = Vector((0.05, 0.35, 0.0))
    giant_root.rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
    giant_head.rotation_euler = Euler((math.radians(16), 0, math.radians(8)), "XYZ")
    giant_jaw.rotation_euler = Euler((math.radians(22), 0, 0), "XYZ")
    giant_tongue.scale = (1.05, 1.15, 1.05)

    brian["world"].location = Vector((-0.18, -1.78, 0.0))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(15)), "XYZ")
    cc.set_canonical_face(brian, "terror")
    cc.pose_joint(brian, "lean", (-12, 0, 0))
    cc.pose_joint(brian, "head", (18, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (30, -32, 0))
    cc.pose_joint(brian, "shoulder_R", (30, 32, 0))
    cc.pose_joint(brian, "fore_L", (40, 0, 0))
    cc.pose_joint(brian, "fore_R", (40, 0, 0))

    calf_root.location = Vector((1.25, -1.45, 0.0))
    calf_root.rotation_euler = Euler((0, 0, math.radians(-35)), "XYZ")

    ed.create_camera("Cam_Rev3", (-2.85, -3.25, 1.48), (0.02, -0.55, 1.42), lens=36.0, dof_fstop=3.5, dof_dist=3.85)
    bpy.context.scene.render.filepath = str(out_dir / "rev_3_giant_cow.png")
    bpy.ops.render.render(write_still=True)

    # ==================== PANEL 4: PUNCHLINE PREVIEW (ES CAP ON BABY CALF!) ====================
    giant_tongue.scale = (0.01, 0.01, 0.01)
    giant_jaw.rotation_euler = Euler((math.radians(12), 0, 0), "XYZ")  # Booming Moooo!
    giant_head.rotation_euler = Euler((math.radians(18), 0, math.radians(4)), "XYZ")  # Glaring DOWN right over Brian!
    giant_root.location = Vector((0.08, 0.15, 0.0))
    giant_root.rotation_euler = Euler((0, 0, math.radians(3)), "XYZ")

    brian["world"].location = Vector((-0.30, -1.85, 0.0))
    brian["world"].rotation_euler = Euler((0, 0, math.radians(0)), "XYZ")
    cc.set_canonical_face(brian, "doneStare")
    cc.pose_joint(brian, "lean", (0, 0, 0))
    cc.pose_joint(brian, "head", (-4, 0, 0))
    cc.pose_joint(brian, "shoulder_L", (4, -10, 0))
    cc.pose_joint(brian, "shoulder_R", (4, 10, 0))
    cc.pose_joint(brian, "fore_L", (8, 0, 0))
    cc.pose_joint(brian, "fore_R", (8, 0, 0))

    # Move baby calf right next to Brian's feet AND place Brian's purple ES cap snugly atop the calf's head!
    calf_root.location = Vector((0.50, -1.62, 0.0))
    calf_root.rotation_euler = Euler((0, 0, math.radians(-14)), "XYZ")
    calf_head.rotation_euler = Euler((math.radians(6), 0, math.radians(10)), "XYZ")
    bpy.context.view_layer.update()

    if cap_pivot and cap_objs:
        # Compute local cap bounding box center inside cap_pivot so we sit its bottom right on calf poll!
        pts = []
        for o in cap_objs:
            for c in o.bound_box:
                pts.append(o.matrix_local @ Vector(c))
        min_z = min(p.z for p in pts)
        avg_x = sum(p.x for p in pts) / len(pts)
        avg_y = sum(p.y for p in pts) / len(pts)
        print(f"[cap] local center=({avg_x:.3f}, {avg_y:.3f}), min_z={min_z:.3f}")

        # Re-parent cap_pivot cleanly to CowCalf_Head and seat cap bottom at calf poll (0, 0.01, 0.145)
        cap_scale = 0.25
        cap_pivot.parent = calf_head
        cap_pivot.scale = (cap_scale, cap_scale, cap_scale)
        cap_pivot.rotation_euler = Euler((math.radians(8), math.radians(-6), math.radians(180)), "XYZ")
        # Offset so cap bottom center sits right on calf's forehead (0, -0.02, 0.14)
        cap_pivot.location = Vector((avg_x * cap_scale, -0.02 + avg_y * cap_scale, 0.135 - min_z * cap_scale))

    ed.create_camera("Cam_Rev4", (0.04, -4.45, 1.28), (0.06, -0.75, 1.38), lens=42.0, dof_fstop=3.5, dof_dist=2.65)
    bpy.context.scene.render.filepath = str(out_dir / "rev_4_punchline_cap.png")
    bpy.ops.render.render(write_still=True)

    print("[done] All 4 review panels rendered!")


if __name__ == "__main__":
    run_review_sheet()
