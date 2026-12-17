"""Empire Cinema 2.5 — Pro Blender 5.2 Sculpted Accessories & Hero Details for Viral Cast v3.
Provides cinema-grade 3D sculptural props/headgear/facial-hair attached cleanly in local bone space:
  - CaseOh: contoured full ginger jawline beard (keeps canonical zero-bump `short` ginger hair!)
  - Cristiano Ronaldo (CR7): Portugal blue captain armband on left sleeve
  - Lionel Messi: neat short brown beard/stubble + Argentina navy captain armband
  - MrBeast: trimmed brown mustache/goatee + metallic silver-framed dark aviator sunglasses
  - Leah Ashe: 3D sculpted pastel-pink Razer Kraken cat-ear headphones + white satin bow
  - Cleetus (Flamingo): 3D sculpted classic brown Roblox cowboy hat
  - Baller: glossy 3D red dodgeball attached cleanly to right hand
  - c00lkidd: classic dark-crimson Firebrand sword held in right hand
  - 1x1x1x1: translucent glowing toxic-green torso + inner 3D green ribcage + toxic-green Domino Crown
  - Ninja Bunny NPC: white anthropomorphic Roblox bunny head + fierce blue eyes behind crimson ninja mask + twin ears (1 upright, 1 bent!)
"""
import math
import bpy
import bmesh
from mathutils import Vector, Euler
from viral_hair_blender import head_pt, _sweep_profile_bmesh, _make_simple_pbr


def _attach_obj(ob, parent, col, loc=(0, 0, 0), rot_deg=(0, 0, 0), mat=None, char=None, shadow=False):
    for c_u in list(ob.users_collection):
        c_u.objects.unlink(ob)
    col.objects.link(ob)
    if mat is not None:
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    if ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    ob.parent = parent
    ob.location = Vector(loc)
    ob.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    ob.visible_shadow = shadow
    if char is not None:
        char["objects"].append(ob)
    return ob


def _make_emissive_pbr(name: str, color_rgb, emit_rgb=None, emit_strength=3.5, roughness=0.25, transmission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emit_rgb is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit_rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
        bsdf.inputs["IOR"].default_value = 1.42
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _add_armband(char: dict, color_rgb, stripe_rgb, tag: str):
    """Wrap a sleek football captain armband around upper left sleeve (`shoulder_L`)."""
    sh = char.get("shoulder_L")
    col = char.get("collection")
    if not sh or not col:
        return
    mat_b = _make_simple_pbr(f"Mat_{tag}_Band", color_rgb, roughness=0.52)
    mat_s = _make_simple_pbr(f"Mat_{tag}_Stripe", stripe_rgb, roughness=0.45)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    band = bpy.context.active_object
    band.name = f"Acc_{tag}_Armband"
    band.scale = (0.855, 0.885, 0.24)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = band.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.04
    bev.segments = 2
    _attach_obj(band, sh, col, loc=(0.41, 0.0, -0.34), mat=mat_b, char=char)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    st = bpy.context.active_object
    st.name = f"Acc_{tag}_ArmStripe"
    st.scale = (0.875, 0.905, 0.065)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev2 = st.modifiers.new("Bevel", "BEVEL")
    bev2.width = 0.02
    bev2.segments = 2
    _attach_obj(st, sh, col, loc=(0.41, 0.0, -0.34), mat=mat_s, char=char)


def apply_beard_blender(char: dict, color_rgb, tag: str, full_jaw=True, mustache=False, thick=1.0):
    """Sleek contoured jawline beard + optional trimmed mustache (ZERO bumpy balls, keeps mouth 100% clear!)."""
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return
    mat = _make_simple_pbr(f"Mat_{tag}_Beard", color_rgb, roughness=0.62)

    if full_jaw:
        pts = []
        for i in range(15):
            u = (i / 14.0) * 2.0 - 1.0
            phi = u * 1.25
            z = 0.045 + 0.46 * (abs(u) ** 2.35)
            pts.append(head_pt(phi, z, off=0.022 * thick))
        b_prof = [
            (-0.072 * thick, 0.0), (-0.048 * thick, 0.056 * thick), (0.0, 0.074 * thick),
            (0.048 * thick, 0.056 * thick), (0.072 * thick, 0.0), (0.048 * thick, -0.052 * thick),
            (0.0, -0.066 * thick), (-0.048 * thick, -0.052 * thick),
        ]
        rads = [0.60 + 0.44 * (1.0 - abs((k / 14.0) * 2.0 - 1.0)) for k in range(15)]
        beard = _sweep_profile_bmesh(f"Acc_{tag}_JawBeard", pts, rads, [0.0] * 15, b_prof, mat, head, col, steps=26)
        char["objects"].append(beard)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.17 * thick, location=(0, 0, 0))
        chin = bpy.context.active_object
        chin.name = f"Acc_{tag}_ChinBeard"
        chin.scale = (1.75, 0.34, 0.52)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(chin, head, col, loc=(0.0, -0.59, 0.055), mat=mat, char=char)

    if mustache:
        # Clean subtle trimmed upper-lip mustache (scales smoothly with thick!)
        m_pts = [
            Vector((-0.20, -0.605, 0.345)),
            Vector((-0.09, -0.620, 0.365)),
            Vector(( 0.00, -0.622, 0.368)),
            Vector(( 0.09, -0.620, 0.365)),
            Vector(( 0.20, -0.605, 0.345)),
        ]
        ms = max(0.55, thick)
        m_prof = [(-0.026 * ms, 0.0), (0.0, 0.024 * ms), (0.026 * ms, 0.0), (0.0, -0.024 * ms)]
        stache = _sweep_profile_bmesh(f"Acc_{tag}_Mustache", m_pts, [0.55, 0.95, 0.90, 0.95, 0.55], [0.0] * 5, m_prof, mat, head, col, steps=16)
        char["objects"].append(stache)


def apply_cr7_details_blender(char: dict):
    """Cristiano Ronaldo (CR7): Portugal blue captain armband on left sleeve."""
    _add_armband(char, (0.06, 0.32, 0.78), (0.94, 0.96, 0.99), "CR7")


def apply_messi_details_blender(char: dict):
    """Lionel Messi (#10): sleek closely-trimmed brown jawline beard (mouth 100% clear!) + Argentina navy captain armband."""
    apply_beard_blender(char, (0.14, 0.075, 0.038), "Messi", full_jaw=True, mustache=False, thick=0.46)
    _add_armband(char, (0.06, 0.12, 0.28), (0.34, 0.72, 0.96), "Messi")


def apply_mrbeast_details_blender(char: dict):
    """MrBeast: clean subtle jawline stubble (NO sunglasses & NO mustache overlapping his charismatic teeth smile!)."""
    apply_beard_blender(char, (0.20, 0.115, 0.058), "MrBeast", full_jaw=True, mustache=False, thick=0.38)


def apply_leah_cat_headphones_blender(char: dict):
    """Leah Ashe v4: Plush sculpted Razer Kraken Kitty Cat-Ear Headphones (matching Photo #10!):
    - Thick padded pink headband arching cleanly ABOVE her hair crown (zero hair clipping!)
    - Big, plump, unmistakable rounded-triangle pink cat ears with sculpted concave light-grey inner shells!
    - Plush oval pink-and-grey over-ear cushions + neat pleated white satin bow tucked cleanly on upper-left!
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return
    mat_pink = _make_simple_pbr("Mat_Leah_HeadsetPink", (0.98, 0.44, 0.64), roughness=0.28, coat=0.52)
    mat_pink_dark = _make_simple_pbr("Mat_Leah_HeadsetTrim", (0.86, 0.32, 0.54), roughness=0.35, coat=0.35)
    mat_ear_in = _make_simple_pbr("Mat_Leah_EarInner", (0.56, 0.54, 0.58), roughness=0.48)
    mat_pad = _make_simple_pbr("Mat_Leah_Earpad", (0.68, 0.66, 0.70), roughness=0.68)
    mat_bow = _make_simple_pbr("Mat_Leah_WhiteBow", (0.97, 0.97, 0.99), roughness=0.32, coat=0.30)

    # 1. Thick plush curved pink headband arching cleanly ABOVE hair crown (X ±0.93, Z_top = 1.66)
    band_pts = []
    for i in range(17):
        ang = -math.pi * 0.52 + (i / 16.0) * (math.pi * 1.04)
        x = math.sin(ang) * 0.93
        z = 0.70 + math.cos(ang) * 0.95
        band_pts.append(Vector((x, -0.02, z)))
    hb_prof = [(-0.095, -0.055), (-0.115, 0.055), (0.0, 0.088), (0.115, 0.055), (0.095, -0.055), (0.0, -0.068)]
    hb = _sweep_profile_bmesh("Acc_Leah_Headband", band_pts, [1.0] * 17, [0.0] * 17, hb_prof, mat_pink, head, col, steps=32)
    char["objects"].append(hb)

    # 2. Plush twin oval over-ear headphone shells + grey cushions + metallic trim rings
    for side, tag in ((-1, "L"), (1, "R")):
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.31, depth=0.17, location=(0, 0, 0))
        cup = bpy.context.active_object
        cup.name = f"Acc_Leah_EarCup_{tag}"
        cup.scale = (1.0, 1.22, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bev = cup.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.055
        bev.segments = 3
        _attach_obj(cup, head, col, loc=(side * 0.96, -0.02, 0.64), rot_deg=(0, 90, 0), mat=mat_pink, char=char)

        bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.088, major_segments=28, minor_segments=14, location=(0, 0, 0))
        pad = bpy.context.active_object
        pad.name = f"Acc_Leah_EarPad_{tag}"
        pad.scale = (1.0, 1.20, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(pad, head, col, loc=(side * 0.88, -0.02, 0.64), rot_deg=(0, 90, 0), mat=mat_pad, char=char)

        # 3. Iconic plump sculpted Razer Kitty Cat Ears (clean curved triangular loop with grey inner recess!)
        # Outer pink cat-ear shell via smooth beveled prism + subdivision feel
        ear_pts = [
            Vector((-0.24, 0.0, 0.0)),
            Vector((-0.14, 0.0, 0.34)),
            Vector(( 0.02 * side, 0.0, 0.54)),
            Vector(( 0.16, 0.0, 0.32)),
            Vector(( 0.24, 0.0, 0.0)),
        ]
        ear_prof = [(-0.075, -0.055), (-0.085, 0.055), (0.0, 0.085), (0.085, 0.055), (0.075, -0.055), (0.0, -0.068)]
        ear_rim = _sweep_profile_bmesh(f"Acc_Leah_CatEarRim_{tag}", ear_pts, [1.0, 1.02, 0.85, 1.02, 1.0], [0.0] * 5, ear_prof, mat_pink, head, col, steps=24)
        ear_rim.location = Vector((side * 0.56, -0.02, 1.44))
        ear_rim.rotation_euler = Euler((math.radians(4), math.radians(side * -34), 0), "XYZ")
        char["objects"].append(ear_rim)

        # Inner concave light-grey ear panel filling cleanly inside the pink cat-ear rim!
        bm_in = bmesh.new()
        iv0 = bm_in.verts.new((-0.19, -0.035, 0.02))
        iv1 = bm_in.verts.new(( 0.19, -0.035, 0.02))
        iv2 = bm_in.verts.new(( 0.02 * side, -0.035, 0.44))
        iv3 = bm_in.verts.new((-0.19,  0.045, 0.02))
        iv4 = bm_in.verts.new(( 0.19,  0.045, 0.02))
        iv5 = bm_in.verts.new(( 0.02 * side,  0.045, 0.44))
        bm_in.faces.new((iv0, iv1, iv2))
        bm_in.faces.new((iv5, iv4, iv3))
        bm_in.faces.new((iv0, iv3, iv4, iv1))
        bm_in.faces.new((iv1, iv4, iv5, iv2))
        bm_in.faces.new((iv2, iv5, iv3, iv0))
        bmesh.ops.recalc_face_normals(bm_in, faces=bm_in.faces)
        me_in = bpy.data.meshes.new(f"M_Leah_EarPanel_{tag}")
        bm_in.to_mesh(me_in)
        bm_in.free()
        epanel = bpy.data.objects.new(f"Acc_Leah_EarPanel_{tag}", me_in)
        _attach_obj(epanel, head, col, loc=(side * 0.56, -0.02, 1.44), rot_deg=(4, side * -34, 0), mat=mat_ear_in, char=char)

        # Small pink accent collar clamping the ear base to the headband
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        clmp = bpy.context.active_object
        clmp.name = f"Acc_Leah_EarClamp_{tag}"
        clmp.scale = (0.50, 0.19, 0.11)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevc = clmp.modifiers.new("Bevel", "BEVEL")
        bevc.width = 0.03
        bevc.segments = 2
        _attach_obj(clmp, head, col, loc=(side * 0.56, -0.02, 1.43), rot_deg=(4, side * -34, 0), mat=mat_pink_dark, char=char)

    # 4. Neat white satin ribbon bow tucked cleanly on upper-left headband (leaves BOTH cat ears 100% clear!)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.11, location=(0, 0, 0))
        loop = bpy.context.active_object
        loop.name = f"Acc_Leah_Bow_{'L' if side < 0 else 'R'}"
        loop.scale = (1.35, 0.50, 0.68)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(loop, head, col, loc=(-0.18 + side * 0.11, -0.05, 1.72), rot_deg=(6, 12 + side * -10, 0), mat=mat_bow, char=char)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.065, location=(0, 0, 0))
    knot = bpy.context.active_object
    knot.name = "Acc_Leah_BowKnot"
    _attach_obj(knot, head, col, loc=(-0.18, -0.07, 1.72), mat=mat_bow, char=char)


def apply_cleetus_cowboy_hat_blender(char: dict):
    """Cleetus (Flamingo): Classic Roblox Brown Cowboy Hat (pinched crown + upturned side brims + dark leather band)!"""
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return
    mat_hat = _make_simple_pbr("Mat_Cleetus_CowboyLeather", (0.38, 0.21, 0.085), roughness=0.66)
    mat_band = _make_simple_pbr("Mat_Cleetus_HatBand", (0.14, 0.075, 0.032), roughness=0.58)

    # 1. Wide curled-up cowboy brim (dips down at front -Y and back +Y, curls UP dramatically at left & right ±X!)
    bm = bmesh.new()
    nu, nv = 40, 8
    top_g, bot_g = [], []
    for j in range(nv + 1):
        v = j / nv
        rt, rb = [], []
        for i in range(nu):
            phi = (i / nu) * 2.0 * math.pi
            sx, sy = math.sin(phi), -math.cos(phi)  # -Y front
            r_in_x, r_in_y = 0.70, 0.64
            r_out_x, r_out_y = 1.44, 1.24
            x = sx * (r_in_x + v * (r_out_x - r_in_x))
            y = sy * (r_in_y + v * (r_out_y - r_in_y))
            # Iconic cowboy hat curl: sides curl UP (+0.42), front & back dip slightly (-0.08)
            curl_side = (sx * sx) * (v ** 1.6) * 0.44
            dip_fb = (sy * sy) * (v ** 1.4) * 0.10
            z = 1.08 + curl_side - dip_fb
            rt.append(bm.verts.new((x, y, z + 0.032)))
            rb.append(bm.verts.new((x, y, z - 0.032)))
        top_g.append(rt)
        bot_g.append(rb)
    for j in range(nv):
        for i in range(nu):
            ni = (i + 1) % nu
            bm.faces.new((top_g[j][i], top_g[j][ni], top_g[j + 1][ni], top_g[j + 1][i]))
            bm.faces.new((bot_g[j][ni], bot_g[j][i], bot_g[j + 1][i], bot_g[j + 1][ni]))
    for i in range(nu):
        ni = (i + 1) % nu
        bm.faces.new((top_g[nv][i], top_g[nv][ni], bot_g[nv][ni], bot_g[nv][i]))
        bm.faces.new((bot_g[0][i], bot_g[0][ni], top_g[0][ni], top_g[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_b = bpy.data.meshes.new("M_Cleetus_HatBrim")
    bm.to_mesh(me_b)
    bm.free()
    brim = bpy.data.objects.new("Acc_Cleetus_CowboyBrim", me_b)
    _attach_obj(brim, head, col, mat=mat_hat, char=char)

    # 2. Pinched Cowboy Crown (cattleman crease down center + twin front dents!)
    bm2 = bmesh.new()
    nu2, nv2 = 40, 14
    rings = []
    for j in range(nv2 + 1):
        v = j / nv2
        ring = []
        for i in range(nu2):
            phi = (i / nu2) * 2.0 * math.pi
            sx, sy = math.sin(phi), -math.cos(phi)
            taper = 1.0 - 0.16 * v if v < 0.80 else (1.0 - 0.16 * 0.80) * math.sqrt(max(0.0, 1.0 - ((v - 0.80) / 0.20) ** 2))
            pinch = 1.0 - 0.18 * max(0.0, -sy) * (v ** 1.2)
            x = sx * 0.72 * taper * pinch
            y = sy * 0.66 * taper
            # Cattleman center crease along Y axis on top!
            crease = -0.14 * math.exp(-((x / 0.22) ** 2)) * max(0.0, (v - 0.65) / 0.35)
            z = 1.07 + v * 0.78 + crease
            ring.append(bm2.verts.new((x, y, z)))
        rings.append(ring)
    for j in range(nv2):
        for i in range(nu2):
            ni = (i + 1) % nu2
            bm2.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
    top_v = bm2.verts.new((0.0, 0.0, 1.72))
    bot_v = bm2.verts.new((0.0, 0.0, 1.07))
    for i in range(nu2):
        ni = (i + 1) % nu2
        bm2.faces.new((rings[nv2][i], rings[nv2][ni], top_v))
        bm2.faces.new((rings[0][ni], rings[0][i], bot_v))
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    me_c = bpy.data.meshes.new("M_Cleetus_HatCrown")
    bm2.to_mesh(me_c)
    bm2.free()
    crown = bpy.data.objects.new("Acc_Cleetus_CowboyCrown", me_c)
    _attach_obj(crown, head, col, mat=mat_hat, char=char)

    # 3. Dark leather hatband at crown base
    bpy.ops.mesh.primitive_torus_add(major_radius=0.68, minor_radius=0.068, major_segments=36, minor_segments=12, location=(0, 0, 0))
    band = bpy.context.active_object
    band.name = "Acc_Cleetus_HatBand"
    band.scale = (1.04, 0.96, 1.35)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _attach_obj(band, head, col, loc=(0.0, 0.0, 1.15), mat=mat_band, char=char)


def apply_baller_dodgeball_blender(char: dict):
    """Baller: Iconic glossy bright-red 3D Dodgeball gripped in his right hand (`fore_R`)!"""
    fore_r = char.get("fore_R")
    col = char.get("collection")
    if not fore_r or not col:
        return
    mat_ball = _make_simple_pbr("Mat_Baller_RedBall", (0.76, 0.04, 0.05), roughness=0.22, coat=0.85)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.68, location=(0, 0, 0))
    ball = bpy.context.active_object
    ball.name = "Acc_Baller_Dodgeball"
    _attach_obj(ball, fore_r, col, loc=(0.02, -0.18, -1.24), mat=mat_ball, char=char, shadow=True)


def apply_c00lkidd_sword_blender(char: dict):
    """c00lkidd: Classic Roblox Dark-Crimson Firebrand Sword gripped in his right hand (`fore_R`)!"""
    fore_r = char.get("fore_R")
    col = char.get("collection")
    if not fore_r or not col:
        return
    mat_blade = _make_emissive_pbr("Mat_c00lkidd_Blade", (0.14, 0.015, 0.018), emit_rgb=(0.95, 0.08, 0.05), emit_strength=1.4, roughness=0.22)
    mat_guard = _make_simple_pbr("Mat_c00lkidd_Guard", (0.42, 0.03, 0.03), roughness=0.32, metallic=0.65)
    mat_grip = _make_simple_pbr("Mat_c00lkidd_Grip", (0.06, 0.05, 0.06), roughness=0.72)

    # Parent empty at hand pointing forward (-Y)
    piv = bpy.data.objects.new("Acc_c00lkidd_SwordPivot", None)
    col.objects.link(piv)
    piv.parent = fore_r
    piv.location = Vector((0.0, -0.12, -0.86))
    piv.rotation_euler = Euler((math.radians(-8), 0, 0), "XYZ")
    char["objects"].append(piv)

    # Handle grip
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.075, depth=0.62, location=(0, 0, 0))
    grip = bpy.context.active_object
    grip.name = "Acc_c00lkidd_SwordGrip"
    _attach_obj(grip, piv, col, loc=(0.0, 0.0, 0.0), rot_deg=(90, 0, 0), mat=mat_grip, char=char)

    # Twin winged crimson crossguard
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    guard = bpy.context.active_object
    guard.name = "Acc_c00lkidd_SwordGuard"
    guard.scale = (0.78, 0.14, 0.18)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = guard.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 2
    _attach_obj(guard, piv, col, loc=(0.0, -0.34, 0.0), mat=mat_guard, char=char)

    # Tapered diamond sword blade pointing forward (-Y)
    bm = bmesh.new()
    v0 = bm.verts.new((-0.14, -0.38, 0.0))
    v1 = bm.verts.new(( 0.00, -0.38, 0.075))
    v2 = bm.verts.new(( 0.14, -0.38, 0.0))
    v3 = bm.verts.new(( 0.00, -0.38, -0.075))
    m0 = bm.verts.new((-0.11, -2.05, 0.0))
    m1 = bm.verts.new(( 0.00, -2.05, 0.055))
    m2 = bm.verts.new(( 0.11, -2.05, 0.0))
    m3 = bm.verts.new(( 0.00, -2.05, -0.055))
    tip = bm.verts.new((0.0, -2.52, 0.0))
    for a, b, c, d in [(v0, v1, m1, m0), (v1, v2, m2, m1), (v2, v3, m3, m2), (v3, v0, m0, m3)]:
        bm.faces.new((a, b, c, d))
    for a, b in [(m0, m1), (m1, m2), (m2, m3), (m3, m0)]:
        bm.faces.new((a, b, tip))
    bm.faces.new((v3, v2, v1, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_bl = bpy.data.meshes.new("M_c00lkidd_Blade")
    bm.to_mesh(me_bl)
    bm.free()
    blade = bpy.data.objects.new("Acc_c00lkidd_SwordBlade", me_bl)
    _attach_obj(blade, piv, col, mat=mat_blade, char=char, shadow=True)


def apply_1x1x1x1_blender(char: dict):
    """1x1x1x1 (Legendary Roblox Hacker):
    - Translucent glowing toxic-green torso glass shell + sculpted glowing inner green ribcage!
    - Iconic Toxic-Green Domino Crown (curved green ring + twin tall domino tiles with crisp black pips!)
    """
    head = char.get("head")
    torso = char.get("torso")
    col = char.get("collection")
    if not head or not col:
        return

    mat_glass = _make_emissive_pbr("Mat_1x1_TorsoGlass", (0.10, 0.90, 0.16), emit_rgb=(0.08, 0.78, 0.14), emit_strength=0.28, roughness=0.10, transmission=0.78)
    bsdf_g = next(n for n in mat_glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_g.inputs["Alpha"].default_value = 0.44
    mat_ribs = _make_emissive_pbr("Mat_1x1_InnerRibs", (0.32, 1.0, 0.34), emit_rgb=(0.30, 1.0, 0.32), emit_strength=4.5, roughness=0.25)
    mat_domino = _make_simple_pbr("Mat_1x1_DominoGreen", (0.20, 0.88, 0.26), roughness=0.22, coat=0.65)
    mat_pip = _make_simple_pbr("Mat_1x1_DominoPip", (0.02, 0.03, 0.02), roughness=0.45)

    # 1. Convert torso mesh to translucent toxic-green glass + sculpt inner glowing 3D ribcage!
    if torso:
        for ob in torso.children:
            if ob.type == "MESH" and ob.data and len(ob.data.materials) > 0:
                ob.data.materials.clear()
                ob.data.materials.append(mat_glass)
        # Central spine inside torso (torso spans Z approx 2.35..3.93 in lean/torso local)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=1.18, location=(0, 0, 0))
        spine = bpy.context.active_object
        spine.name = "Acc_1x1_Spine"
        _attach_obj(spine, torso, col, loc=(0.0, 0.08, 3.16), mat=mat_ribs, char=char)
        # 4 pairs of glowing curved ribs wrapping inside the green glass torso!
        for r_i, rz in enumerate([3.56, 3.34, 3.12, 2.90]):
            w_r = 0.56 - r_i * 0.04
            r_pts = [
                Vector((-w_r, 0.08, rz + 0.04)),
                Vector((-w_r * 0.95, -0.24, rz)),
                Vector((0.0, -0.32, rz - 0.04)),
                Vector((w_r * 0.95, -0.24, rz)),
                Vector((w_r, 0.08, rz + 0.04)),
            ]
            r_prof = [(-0.042, 0.0), (0.0, 0.042), (0.042, 0.0), (0.0, -0.042)]
            rib = _sweep_profile_bmesh(f"Acc_1x1_Rib_{r_i}", r_pts, [0.9, 1.0, 0.85, 1.0, 0.9], [0.0] * 5, r_prof, mat_ribs, torso, col, steps=18)
            char["objects"].append(rib)

    # 2. Iconic Toxic-Green Domino Crown sitting cleanly on top of his black head!
    bpy.ops.mesh.primitive_torus_add(major_radius=0.68, minor_radius=0.105, major_segments=32, minor_segments=12, location=(0, 0, 0))
    ring = bpy.context.active_object
    ring.name = "Acc_1x1_CrownBand"
    ring.scale = (1.06, 0.96, 1.10)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _attach_obj(ring, head, col, loc=(0.0, 0.0, 1.26), mat=mat_domino, char=char)

    # 4 upright domino tiles around crown (tall front-left & front-right iconic pair + smaller side/back supports!)
    tile_specs = [
        ("FL", (-0.42, -0.44, 1.72), (0.50, 0.14, 0.92), (0, 0, 22)),
        ("FR", ( 0.42, -0.44, 1.72), (0.50, 0.14, 0.92), (0, 0, -22)),
        ("BK", ( 0.00,  0.54, 1.56), (0.56, 0.14, 0.62), (0, 0, 0)),
    ]
    for tag, loc, sc, rot in tile_specs:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        tile = bpy.context.active_object
        tile.name = f"Acc_1x1_Domino_{tag}"
        tile.scale = sc
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bev = tile.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.025
        bev.segments = 2
        _attach_obj(tile, head, col, loc=loc, rot_deg=rot, mat=mat_domino, char=char)

        # Crisp black divider line + domino dots on front two iconic tiles!
        if tag in ("FL", "FR"):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
            div = bpy.context.active_object
            div.name = f"Acc_1x1_DomDiv_{tag}"
            div.scale = (0.40, 0.025, 0.032)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            _attach_obj(div, tile, col, loc=(0.0, -0.072, 0.0), mat=mat_pip, char=char)
            for px, pz in [(-0.11, 0.28), (0.11, 0.28), (0.0, 0.14), (-0.11, -0.16), (0.11, -0.28)]:
                bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.042, depth=0.025, location=(0, 0, 0))
                pip = bpy.context.active_object
                pip.name = f"Acc_1x1_Pip_{tag}_{int(px*100)}_{int(pz*100)}"
                _attach_obj(pip, tile, col, loc=(px, -0.072, pz), rot_deg=(90, 0, 0), mat=mat_pip, char=char)


def apply_bunny_npc_blender(char: dict):
    """Famous Roblox Ninja Bunny NPC (matching User Photo #1 of Batch 2!):
    - White anthropomorphic sculpted bunny head/cheeks/snout with cute black nose
    - Fierce sky-blue eyes with dark angry brows peeking through a crimson-red Ninja Eye Mask!
    - Two tall white bunny ears with dark slate-lavender inner cavities (right upright, left playfully bent tip!)
    """
    head = char.get("head")
    col = char.get("collection")
    if not head or not col:
        return

    # Hide human Av_FaceShell so our sculpted 3D bunny face + red ninja mask shines cleanly!
    fs = char.get("face_shell")
    if fs:
        fs.hide_render = True
        fs.hide_viewport = True

    mat_fur = _make_simple_pbr("Mat_BunnyNPC_WhiteFur", (0.94, 0.95, 0.97), roughness=0.58)
    mat_ear_in = _make_simple_pbr("Mat_BunnyNPC_InnerEar", (0.28, 0.30, 0.42), roughness=0.62)
    mat_mask = _make_simple_pbr("Mat_BunnyNPC_RedMask", (0.72, 0.04, 0.07), roughness=0.55)
    mat_nose = _make_simple_pbr("Mat_BunnyNPC_BlackNose", (0.04, 0.04, 0.05), roughness=0.25, coat=0.6)
    mat_white = _make_simple_pbr("Mat_BunnyNPC_EyeWhite", (0.98, 0.99, 1.0), roughness=0.14, coat=0.8)
    mat_iris = _make_emissive_pbr("Mat_BunnyNPC_BlueIris", (0.14, 0.62, 0.98), emit_rgb=(0.14, 0.62, 0.98), emit_strength=0.65, roughness=0.10)

    # 1. Plump sculpted white fur head dome + fluffy cheek tufts + rounded snout
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.76, location=(0, 0, 0))
    skull = bpy.context.active_object
    skull.name = "Acc_Bunny_Skull"
    skull.scale = (1.06, 0.96, 0.98)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _attach_obj(skull, head, col, loc=(0.0, -0.02, 0.66), mat=mat_fur, char=char)

    # Fluffy left & right bunny cheek puffs
    for side, tag in ((-1, "L"), (1, "R")):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.34, location=(0, 0, 0))
        chk = bpy.context.active_object
        chk.name = f"Acc_Bunny_Cheek_{tag}"
        chk.scale = (1.28, 0.85, 0.72)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(chk, head, col, loc=(side * 0.56, -0.22, 0.36), rot_deg=(0, 0, side * -18), mat=mat_fur, char=char)

    # Cute white snout muzzle + glossy black bunny nose
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.26, location=(0, 0, 0))
    snout = bpy.context.active_object
    snout.name = "Acc_Bunny_Snout"
    snout.scale = (1.35, 0.82, 0.78)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _attach_obj(snout, head, col, loc=(0.0, -0.68, 0.42), mat=mat_fur, char=char)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.095, location=(0, 0, 0))
    nose = bpy.context.active_object
    nose.name = "Acc_Bunny_Nose"
    nose.scale = (1.32, 0.68, 0.78)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _attach_obj(nose, head, col, loc=(0.0, -0.88, 0.47), mat=mat_nose, char=char)

    # 2. Crimson-red Ninja Eye Mask band wrapping cleanly around the eyes + trailing ribbons in back!
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.79, depth=0.30, location=(0, 0, 0))
    mask = bpy.context.active_object
    mask.name = "Acc_Bunny_RedMask"
    mask.scale = (1.03, 0.95, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev_m = mask.modifiers.new("Bevel", "BEVEL")
    bev_m.width = 0.03
    bev_m.segments = 2
    _attach_obj(mask, head, col, loc=(0.0, -0.02, 0.66), mat=mat_mask, char=char)

    # Trailing ninja mask ties fluttering behind head (+Y)
    for side, z_off, ang_z in ((-1, 0.62, -22), (1, 0.54, 18)):
        t_pts = [
            Vector((side * 0.06, 0.72, z_off)),
            Vector((side * 0.28, 0.96, z_off - 0.14)),
            Vector((side * 0.48, 1.18, z_off - 0.34)),
        ]
        t_prof = [(-0.08, 0.0), (0.0, 0.025), (0.08, 0.0), (0.0, -0.025)]
        tie = _sweep_profile_bmesh(f"Acc_Bunny_MaskTie_{'L' if side < 0 else 'R'}", t_pts, [0.9, 1.0, 0.45], [0.0, 0.0, 0.0], t_prof, mat_mask, head, col, steps=12)
        char["objects"].append(tie)

    # 3. Fierce glowing sky-blue bunny eyes + dark determined brows peeking through red ninja mask!
    for side, tag in ((-1, "L"), (1, "R")):
        # White sclera
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.145, location=(0, 0, 0))
        ew = bpy.context.active_object
        ew.name = f"Acc_Bunny_EyeW_{tag}"
        ew.scale = (1.28, 0.45, 0.88)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(ew, head, col, loc=(side * 0.29, -0.74, 0.67), rot_deg=(0, 0, side * -12), mat=mat_white, char=char)

        # Bright blue iris
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.095, location=(0, 0, 0))
        ei = bpy.context.active_object
        ei.name = f"Acc_Bunny_EyeIris_{tag}"
        ei.scale = (1.05, 0.42, 1.05)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(ei, head, col, loc=(side * 0.27, -0.79, 0.66), rot_deg=(0, 0, side * -12), mat=mat_iris, char=char)

        # Sharp black pupil + determined brow ridge
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.052, location=(0, 0, 0))
        ep = bpy.context.active_object
        ep.name = f"Acc_Bunny_Pupil_{tag}"
        ep.scale = (1.0, 0.40, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(ep, head, col, loc=(side * 0.27, -0.82, 0.66), mat=mat_nose, char=char)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        brw = bpy.context.active_object
        brw.name = f"Acc_Bunny_Brow_{tag}"
        brw.scale = (0.34, 0.08, 0.068)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _attach_obj(brw, head, col, loc=(side * 0.28, -0.77, 0.78), rot_deg=(0, side * -18, side * -12), mat=mat_nose, char=char)

    # 4. Twin sculpted white Bunny Ears (Right ear tall & upright, Left ear bent/floppy tip — 100% matching Photo #1!)
    ear_prof = [(-0.22, 0.0), (-0.15, 0.09), (0.0, 0.11), (0.15, 0.09), (0.22, 0.0), (0.15, -0.09), (0.0, -0.11), (-0.15, -0.09)]
    # Upright right ear (+X)
    er_pts = [Vector((0.30, 0.0, 1.24)), Vector((0.38, -0.02, 1.72)), Vector((0.48, -0.06, 2.24)), Vector((0.54, -0.08, 2.52))]
    ear_r = _sweep_profile_bmesh("Acc_Bunny_Ear_R", er_pts, [0.75, 1.10, 0.88, 0.25], [math.radians(-12)] * 4, ear_prof, mat_fur, head, col, steps=20)
    char["objects"].append(ear_r)
    in_r = _sweep_profile_bmesh("Acc_Bunny_EarIn_R", [p + Vector((0, -0.055, 0)) for p in er_pts], [0.45, 0.68, 0.52, 0.12], [math.radians(-12)] * 4, ear_prof, mat_ear_in, head, col, steps=18)
    char["objects"].append(in_r)

    # Playful bent/floppy-tip left ear (-X)
    el_pts = [Vector((-0.30, 0.0, 1.24)), Vector((-0.38, -0.02, 1.66)), Vector((-0.44, -0.12, 1.98)), Vector((-0.66, -0.32, 1.76))]
    ear_l = _sweep_profile_bmesh("Acc_Bunny_Ear_L", el_pts, [0.75, 1.08, 0.90, 0.28], [math.radians(12)] * 4, ear_prof, mat_fur, head, col, steps=20)
    char["objects"].append(ear_l)
    in_l = _sweep_profile_bmesh("Acc_Bunny_EarIn_L", [p + Vector((0, -0.055, 0)) for p in el_pts[:3]], [0.45, 0.65, 0.48], [math.radians(12)] * 3, ear_prof, mat_ear_in, head, col, steps=14)
    char["objects"].append(in_l)
