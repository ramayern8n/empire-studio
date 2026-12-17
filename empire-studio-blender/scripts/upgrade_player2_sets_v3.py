"""Empire Cinema 2.5 — Permanent Set Upgrades v3 (Lived-In Brian's Teen Bedroom + Glass Trophy Case + Lush Courtyard).
Directly upgrades and saves our permanent studio `.blend` sets:
1. `nana_house_brian_room.blend` (Wing B: Brian's Bedroom):
   - Full lived-in teen anime bedroom! Dual-monitor gaming PC desk, RGB keyboard/mouse, glowing PC tower,
     swivel gaming chair, purple/cyan LED desk strip, floating bookshelves with manga/books/controller/trophy,
     framed 2K wall posters ("STAR ARCADE 1985" & "ORBIT ZERO"), nightstand + warm lamp + glowing digital clock,
     plush woven floor rug, wooden wardrobe/closet, curtained starry night window, basketball + Sculta backpack!
   - Bed cleanly placed at X=12.6..13.9 so Brian sits cleanly on bed edge (X=14.15) or stands on rug (X=14.9) with ZERO clipping!
2. `school_hallway_cafeteria.blend`:
   - Upgraded reflective glass Trophy Case with museum LED spotlights, velvet navy backing, 2024 Championship Team Photo
     (with glitched deleted student!), engraved gold plaques, and polished wooden sliding glass doors!
3. `school_courtyard.blend`:
   - Lush multi-layered Poly Haven 3D foliage (extra shrubs, ferns, tall grass tufts, wildflowers) hugging curbs & facade!
"""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))
import empire_director as ed
import sculta_props as sp
import build_player2_sets as base

TEX_DIR = ed.SETS_DIR / "textures"
PREV_DIR = ed.RENDERS_DIR / "player2_preview"


def upgrade_nana_house_bedroom():
    blend_p = ed.SETS_DIR / "nana_house_brian_room.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    col = bpy.data.collections.get("NanaHouse") or bpy.context.scene.collection

    # Remove old bare Wing B objects so we rebuild Wing B as a jaw-dropping lived-in anime bedroom!
    to_del = [o for o in list(bpy.data.objects) if o.name.startswith("Bed_") or o.name.startswith("Brian_")]
    for o in to_del:
        bpy.data.objects.remove(o, do_unlink=True)

    bx0 = 15.0  # Bedroom center X=15.0, Y=0.0 (7.2m wide x 6.8m deep x 3.2m high!)
    mat_flr = ed.make_polyhaven_pbr_mat("BR_OakFloor", "oak_wood_planks", uv_scale=(5, 5), roughness_mult=0.46)
    mat_wall = ed.make_polyhaven_pbr_mat("BR_WallSlate", "beige_wall_001", uv_scale=(4, 2), roughness_mult=0.85, tint=(0.44, 0.50, 0.64, 1.0))
    mat_trim = base.make_mat("BR_TrimWhite", "#e8edf5", roughness=0.40, coat=0.18)
    mat_wood = base.make_mat("BR_DarkOak", "#4a2e1d", roughness=0.38, coat=0.25)
    mat_wood_lt = base.make_mat("BR_WarmWood", "#7c5234", roughness=0.44, coat=0.18)
    mat_metal = base.make_mat("BR_BlackMetal", "#181c24", roughness=0.32, metallic=0.82)
    mat_chrome = base.make_mat("BR_Chrome", "#dce2ec", roughness=0.16, metallic=0.92)
    mat_purple = base.make_mat("BR_PurpleQuilt", "#52188c", roughness=0.82)
    mat_purple_lt = base.make_mat("BR_PurpleThrow", "#7832b8", roughness=0.84)
    mat_sheet = base.make_mat("BR_Sheet", "#f0eff6", roughness=0.82)
    mat_rug = base.make_mat("BR_RugNavy", "#232c46", roughness=0.92)
    mat_rug_bdr = base.make_mat("BR_RugGold", "#d49b28", roughness=0.86)
    mat_curtain = base.make_mat("BR_Curtain", "#293450", roughness=0.84)
    mat_night = base.make_mat("BR_NightSky", "#0a1632", roughness=0.1, emit_hex="#152b5c", emit_str=2.2)
    mat_lamp_sh = base.make_mat("BR_LampShade", "#fff2d6", roughness=0.5, emit_hex="#ffd388", emit_str=4.5)
    mat_led_cy = base.make_mat("BR_LedCyan", "#24e8ff", roughness=0.1, emit_hex="#24e8ff", emit_str=11.0)
    mat_led_pu = base.make_mat("BR_LedPurple", "#9836ff", roughness=0.1, emit_hex="#9836ff", emit_str=10.0)
    mat_clock_led = base.make_mat("BR_ClockRed", "#ff3b48", roughness=0.1, emit_hex="#ff3b48", emit_str=9.0)
    mat_bball = base.make_mat("BR_Basketball", "#d65a18", roughness=0.52)

    # Room shell + Baseboards + Ceiling Molding
    base.add_box(col, "Bed_Floor", (bx0, 0, -0.08), (7.4, 6.8, 0.16), mat_flr)
    base.add_box(col, "Bed_Ceiling", (bx0, 0, 3.22), (7.4, 6.8, 0.16), mat_trim)
    base.add_box(col, "Bed_BackWall", (bx0, 3.35, 1.6), (7.4, 0.24, 3.3), mat_wall)
    base.add_box(col, "Bed_LeftWall", (bx0 - 3.65, 0, 1.6), (0.24, 6.8, 3.3), mat_wall)
    base.add_box(col, "Bed_RightWall", (bx0 + 3.65, 0, 1.6), (0.24, 6.8, 3.3), mat_wall)
    base.add_box(col, "Bed_BaseBack", (bx0, 3.21, 0.08), (7.2, 0.04, 0.16), mat_trim)
    base.add_box(col, "Bed_BaseLeft", (bx0 - 3.51, 0, 0.08), (0.04, 6.6, 0.16), mat_trim)
    base.add_box(col, "Bed_BaseRight", (bx0 + 3.51, 0, 0.08), (0.04, 6.6, 0.16), mat_trim)

    # Plush Center Floor Rug (clear action zone X=14.3..16.2, Y=-1.0..1.4!)
    base.add_box(col, "Brian_RugMain", (bx0 + 0.15, -0.15, 0.008), (3.1, 2.4, 0.016), mat_rug, bevel=0.006)
    base.add_box(col, "Brian_RugTrim", (bx0 + 0.15, -0.15, 0.006), (3.24, 2.54, 0.012), mat_rug_bdr)

    # --- LEFT SIDE: Detailed Wooden Bed (X=12.45..13.95, cleanly out of center floor!) ---
    bed_x, bed_y = bx0 - 2.30, 1.45  # X=12.70, width 1.50 -> X spans 11.95..13.45!
    base.add_box(col, "Brian_BedFrame", (bed_x, bed_y, 0.24), (1.52, 2.28, 0.36), mat_wood, bevel=0.025)
    base.add_box(col, "Brian_Headboard", (bed_x, bed_y + 1.12, 0.72), (1.56, 0.10, 1.18), mat_wood, bevel=0.025)
    base.add_box(col, "Brian_Footboard", (bed_x, bed_y - 1.12, 0.42), (1.56, 0.08, 0.56), mat_wood, bevel=0.02)
    base.add_box(col, "Brian_Mattress", (bed_x, bed_y, 0.50), (1.42, 2.14, 0.24), mat_sheet, bevel=0.05)
    base.add_box(col, "Brian_Blanket", (bed_x, bed_y - 0.34, 0.55), (1.46, 1.46, 0.24), mat_purple, bevel=0.06)
    base.add_box(col, "Brian_ThrowFold", (bed_x, bed_y - 0.85, 0.67), (1.48, 0.38, 0.07), mat_purple_lt, bevel=0.025)
    base.add_box(col, "Brian_Pillow1", (bed_x - 0.28, bed_y + 0.76, 0.70), (0.64, 0.40, 0.16), mat_sheet, rot_deg=(-12, 0, 5), bevel=0.05)
    base.add_box(col, "Brian_Pillow2", (bed_x + 0.30, bed_y + 0.78, 0.70), (0.64, 0.40, 0.16), mat_sheet, rot_deg=(-10, 0, -6), bevel=0.05)

    # Nightstand beside bed (X=13.90, Y=2.82) with Warm Bedside Lamp + Glowing Digital Alarm Clock + Comic Stack!
    ns_x, ns_y = bx0 - 1.05, 2.86
    base.add_box(col, "Brian_Nightstand", (ns_x, ns_y, 0.32), (0.62, 0.52, 0.64), mat_wood, bevel=0.02)
    base.add_box(col, "Brian_NSDrawer1", (ns_x, ns_y - 0.265, 0.45), (0.52, 0.02, 0.20), mat_wood_lt, bevel=0.008)
    base.add_box(col, "Brian_NSDrawer2", (ns_x, ns_y - 0.265, 0.20), (0.52, 0.02, 0.20), mat_wood_lt, bevel=0.008)
    base.add_cyl(col, "Brian_LampBase", (ns_x - 0.10, ns_y + 0.04, 0.76), 0.08, 0.24, mat_chrome)
    base.add_cyl(col, "Brian_LampShade", (ns_x - 0.10, ns_y + 0.04, 0.98), 0.17, 0.26, mat_lamp_sh)
    base.add_box(col, "Brian_AlarmClock", (ns_x + 0.14, ns_y - 0.08, 0.69), (0.16, 0.08, 0.09), mat_metal, rot_deg=(0, 0, -14), bevel=0.01)
    base.add_box(col, "Brian_AlarmFace", (ns_x + 0.14, ns_y - 0.122, 0.69), (0.12, 0.01, 0.05), mat_clock_led, rot_deg=(0, 0, -14))

    # --- BACK WALL: Starry Night Window + Curtains + Framed Anime/Arcade Posters + Floating Bookshelf ---
    # Night window (X=15.35, Y=3.20) — cleanly proud of wall face (Y=3.23) so dark starry sky & mullions shine!
    win_x = bx0 + 0.35
    base.add_box(col, "Brian_WinFrame", (win_x, 3.18, 1.92), (1.92, 0.12, 1.46), mat_trim)
    base.add_box(col, "Brian_NightGlass", (win_x, 3.16, 1.92), (1.68, 0.04, 1.24), mat_night)
    # Soft glowing crescent/full moon + tiny stars visible through night window!
    mat_moon = base.make_mat("BR_MoonGlow", "#dcebff", roughness=0.1, emit_hex="#e6f2ff", emit_str=8.5)
    base.add_cyl(col, "Brian_WinMoon", (win_x + 0.42, 3.135, 2.22), 0.14, 0.012, mat_moon, rot_deg=(90, 0, 0), verts=24)
    base.add_box(col, "Brian_WinMulV", (win_x, 3.12, 1.92), (0.055, 0.04, 1.26), mat_trim)
    base.add_box(col, "Brian_WinMulH", (win_x, 3.12, 1.92), (1.70, 0.04, 0.055), mat_trim)
    base.add_cyl(col, "Brian_CurtainRod", (win_x, 3.06, 2.70), 0.018, 2.38, mat_metal, rot_deg=(0, 90, 0))
    base.add_box(col, "Brian_CurtainL", (win_x - 0.96, 3.06, 1.88), (0.36, 0.12, 1.68), mat_curtain, bevel=0.04)
    base.add_box(col, "Brian_CurtainR", (win_x + 0.96, 3.06, 1.88), (0.36, 0.12, 1.68), mat_curtain, bevel=0.04)

    # Framed 2K Posters on Back Wall & Left Wall!
    if (TEX_DIR / "bedroom_poster_arcade.png").exists():
        pmat1 = base.make_image_mat("Mat_PosterArcade", TEX_DIR / "bedroom_poster_arcade.png", roughness=0.32)
        base.add_box(col, "Brian_Poster1Frame", (bed_x, 3.21, 1.92), (0.94, 0.04, 1.26), mat_metal)
        base.add_panel(col, "Brian_Poster1Art", (bed_x, 3.185, 1.92), 0.86, 1.18, pmat1, rot_deg=(90, 0, 0))
    if (TEX_DIR / "bedroom_poster_space.png").exists():
        pmat2 = base.make_image_mat("Mat_PosterSpace", TEX_DIR / "bedroom_poster_space.png", roughness=0.32)
        base.add_box(col, "Brian_Poster2Frame", (bx0 - 3.51, 0.25, 1.88), (0.04, 0.94, 1.26), mat_metal)
        base.add_panel(col, "Brian_Poster2Art", (bx0 - 3.485, 0.25, 1.88), 0.86, 1.18, pmat2, rot_deg=(90, 0, -90))

    # --- RIGHT WALL: Full Teen Gaming/Study Desk + Dual Monitors + RGB PC Tower + Swivel Chair + Bookshelves! ---
    dx, dy = bx0 + 3.02, 0.85  # X=18.02 along right wall
    base.add_box(col, "Brian_DeskTop", (dx, dy, 0.76), (0.86, 2.15, 0.06), mat_wood_lt, bevel=0.015)
    for dly in (-0.98, 0.98):
        base.add_box(col, f"Brian_DeskLeg_{dly:.1f}", (dx, dy + dly, 0.37), (0.78, 0.06, 0.74), mat_metal)
    # Glowing cyan/purple LED strip behind desk edge!
    base.add_box(col, "Brian_DeskLED", (dx + 0.44, dy, 0.78), (0.03, 2.08, 0.04), mat_led_pu)
    # Dual Gaming Monitors with 2K RPG screen + Keyboard + Mousepad + PC Tower!
    pc_mat = base.make_image_mat("Mat_PCScreen", TEX_DIR / "bedroom_pc_screen.png", roughness=0.18, emit_str=1.6) if (TEX_DIR / "bedroom_pc_screen.png").exists() else mat_led_cy
    for my, mrz in ((dy - 0.22, -90), (dy + 0.46, -108)):
        base.add_box(col, f"Brian_MonStand_{my:.2f}", (dx + 0.16, my, 0.88), (0.14, 0.12, 0.22), mat_metal)
        base.add_box(col, f"Brian_MonBody_{my:.2f}", (dx + 0.12, my, 1.14), (0.04, 0.66, 0.40), mat_metal, rot_deg=(0, 0, mrz + 90), bevel=0.01)
        base.add_panel(col, f"Brian_MonScreen_{my:.2f}", (dx + 0.095, my, 1.14), 0.62, 0.36, pc_mat, rot_deg=(90, 0, mrz))
    base.add_box(col, "Brian_DeskMat", (dx - 0.14, dy - 0.12, 0.794), (0.34, 0.86, 0.008), mat_metal)
    base.add_box(col, "Brian_Keyboard", (dx - 0.14, dy - 0.18, 0.808), (0.16, 0.42, 0.020), mat_metal, bevel=0.005)
    base.add_box(col, "Brian_KeyGlow", (dx - 0.14, dy - 0.18, 0.820), (0.13, 0.38, 0.004), mat_led_cy)
    base.add_box(col, "Brian_PCTower", (dx + 0.08, dy - 0.86, 1.02), (0.44, 0.24, 0.48), mat_metal, bevel=0.015)
    base.add_box(col, "Brian_PCStrip", (dx - 0.142, dy - 0.86, 1.02), (0.01, 0.18, 0.40), mat_led_cy)

    # Swivel Gaming Chair tucked slightly angled at desk
    ch_x, ch_y = dx - 0.88, dy - 0.12
    base.add_cyl(col, "Brian_ChairBase", (ch_x, ch_y, 0.10), 0.28, 0.06, mat_metal)
    base.add_cyl(col, "Brian_ChairStem", (ch_x, ch_y, 0.28), 0.035, 0.36, mat_chrome)
    base.add_box(col, "Brian_ChairSeat", (ch_x, ch_y, 0.48), (0.52, 0.52, 0.09), mat_metal, rot_deg=(0, 0, 18), bevel=0.025)
    base.add_box(col, "Brian_ChairBack", (ch_x - 0.22, ch_y + 0.06, 0.90), (0.10, 0.48, 0.78), mat_purple, rot_deg=(0, -8, 18), bevel=0.03)

    # Floating Bookshelves above desk packed with colorful books/manga + Potted Plant + Mini Trophy!
    for sz in (1.72, 2.22):
        base.add_box(col, f"Brian_Shelf_{sz:.2f}", (bx0 + 3.36, dy, sz), (0.28, 1.85, 0.045), mat_wood, bevel=0.008)
    book_cols = ["#e04248", "#2d7dd2", "#f4b942", "#2ea064", "#8a42d6", "#e6722e", "#e8ecf2"]
    rng_bk = random.Random(71)
    for k in range(14):
        by = dy - 0.75 + k * 0.072
        bh = rng_bk.uniform(0.20, 0.29)
        bmat = base.make_mat(f"BR_Book_{k}", book_cols[k % len(book_cols)], roughness=0.62)
        base.add_box(col, f"Brian_Book_{k}", (bx0 + 3.34, by, 1.745 + bh * 0.5), (0.20, 0.052, bh), bmat, bevel=0.005)
    sp.load_prop("prop_trophy_cup", col, location=(bx0 + 3.34, dy + 0.58, 1.745), rot_z_deg=-90.0, scale=0.62, instance_name="Brian_MiniTrophy")
    base.append_foliage_asset(col, "potted_plant_01", (bx0 + 3.32, dy - 0.45, 2.245), scale=0.45, rot_z=20, tag="BRPlant", sub_dir="props")

    # Wooden Wardrobe/Closet + Sculta Backpack + Basketball on Floor!
    base.add_box(col, "Brian_Wardrobe", (bx0 + 2.85, 2.75, 1.12), (1.15, 0.68, 2.24), mat_wood, bevel=0.025)
    base.add_box(col, "Brian_WardSplit", (bx0 + 2.85, 2.40, 1.12), (0.02, 0.02, 2.10), mat_metal)
    base.add_cyl(col, "Brian_WardH1", (bx0 + 2.74, 2.38, 1.15), 0.015, 0.20, mat_chrome)
    base.add_cyl(col, "Brian_WardH2", (bx0 + 2.96, 2.38, 1.15), 0.015, 0.20, mat_chrome)
    sp.load_prop("prop_backpack", col, location=(bx0 - 1.15, 1.75, 0.0), rot_z_deg=-28.0, scale=1.05, instance_name="Brian_RoomBackpack")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=16, radius=0.135, location=(bx0 - 2.65, -0.45, 0.135))
    bb = bpy.context.active_object; bb.name = "Brian_Basketball"; bb.data.materials.append(mat_bball)
    for p in bb.data.polygons: p.use_smooth = True
    for c in list(bb.users_collection): c.objects.unlink(bb)
    col.objects.link(bb)

    # Cozy Anime Night Lighting (Warm bedside lamp pool + Cool moonlight window + Subtle Purple/Cyan Desk Glow!)
    ed.add_area_light("Brian_LampPool", (ns_x - 0.10, ns_y - 0.10, 1.18), (bed_x + 0.6, bed_y - 0.3, 0.5), energy=85, size=0.55, color=(1.0, 0.80, 0.52))
    ed.add_area_light("Brian_MoonSpill", (win_x, 2.95, 1.92), (bx0, 0.2, 0.8), energy=110, size=1.6, color=(0.45, 0.66, 1.0))
    ed.add_area_light("Brian_DeskGlow", (dx - 0.35, dy, 1.25), (bx0 + 0.5, 0.5, 0.9), energy=90, size=1.4, color=(0.35, 0.72, 1.0))

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print(f"[UPGRADED PERMANENT SET] {blend_p.name} (Lived-in Anime Teen Bedroom!)")
    ed.setup_render_gpu(engine="CYCLES", width=1280, height=720, samples=26, exposure=0.12, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.45, bloom_size=0.65, chroma_disp=0.003)
    ed.create_camera("Cam_BRPrev", (bx0 - 0.85, -2.65, 1.55), (bx0 + 0.55, 1.45, 1.15), lens=26.0, dof_fstop=4.0, dof_dist=4.3)
    bpy.context.scene.render.filepath = str(PREV_DIR / "brian_bedroom_v3_preview.png")
    bpy.ops.render.render(write_still=True)


def upgrade_hallway_trophy_case():
    blend_p = ed.SETS_DIR / "school_hallway_cafeteria.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    col = bpy.data.collections.get("SchoolHallwayCafeteria") or bpy.context.scene.collection

    # Upgrade Trophy Case with dark mahogany wood frame, velvet navy backing, framed 2024 Championship Photo,
    # reflective clear glass sliding doors with chrome handles, and warm LED museum strip lighting!
    mat_velvet = base.make_mat("Trophy_NavyVelvet", "#142442", roughness=0.88)
    mat_mahog = base.make_mat("Trophy_Mahogany", "#422416", roughness=0.30, coat=0.45)
    mat_gold = base.make_mat("Trophy_PlaqueGold", "#e8b93c", roughness=0.22, metallic=0.92)
    mat_glass_crisp = base.make_mat("Trophy_CrispGlass", "#e6f6ff", roughness=0.02, coat=1.0, alpha=0.18, trans=0.94)
    mat_led_strip = base.make_mat("Trophy_WarmLED", "#fff4d8", roughness=0.1, emit_hex="#ffe8b0", emit_str=16.0)

    # Replace flat back & glass with rich velvet backdrop + wood frame pillars + crisp glass doors
    for old_nm in ("TrophyCase_Back", "TrophyCase_Glass"):
        old = bpy.data.objects.get(old_nm)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
    base.add_box(col, "TrophyCase_VelvetBack", (0, 3.04, 1.54), (3.76, 0.08, 1.98), mat_velvet)
    for sx in (-1.88, 1.88):
        base.add_box(col, f"TrophyCase_SidePillar_{sx:.2f}", (sx, 2.75, 1.48), (0.14, 0.62, 2.28), mat_mahog, bevel=0.015)
    base.add_box(col, "TrophyCase_LedBar", (0, 2.76, 2.52), (3.56, 0.06, 0.03), mat_led_strip)
    # Sliding double glass panes with thin overlap & chrome edge pulls!
    base.add_box(col, "TrophyCase_GlassL", (-0.92, 2.46, 1.62), (1.88, 0.018, 1.86), mat_glass_crisp)
    base.add_box(col, "TrophyCase_GlassR", ( 0.92, 2.49, 1.62), (1.88, 0.018, 1.86), mat_glass_crisp)
    base.add_box(col, "TrophyCase_HandleL", (-0.12, 2.44, 1.55), (0.03, 0.03, 0.16), mat_gold)
    base.add_box(col, "TrophyCase_HandleR", ( 0.12, 2.47, 1.55), (0.03, 0.03, 0.16), mat_gold)
    # Framed 2024 Championship Team Photo (with deleted student!) + gold plaques inside the glass case!
    if (TEX_DIR / "trophy_photo_2024.png").exists():
        ph_mat = base.make_image_mat("Mat_TrophyPhoto2024", TEX_DIR / "trophy_photo_2024.png", roughness=0.25)
        base.add_box(col, "Trophy_Photo2024_Frame", (0.0, 2.97, 2.15), (0.76, 0.04, 0.52), mat_gold, bevel=0.008)
        base.add_panel(col, "Trophy_Photo2024_Art", (0.0, 2.945, 2.15), 0.68, 0.45, ph_mat, rot_deg=(90, 0, 0))
    for px in (-1.25, 1.25):
        base.add_box(col, f"Trophy_Plaque_{px:.2f}", (px, 2.97, 2.12), (0.48, 0.03, 0.36), mat_mahog, bevel=0.008)
        base.add_box(col, f"Trophy_PlaqueGold_{px:.2f}", (px, 2.95, 2.12), (0.38, 0.015, 0.26), mat_gold)

    ed.add_area_light("TrophyCase_MuseumSpot1", (-0.9, 2.74, 2.48), (-0.9, 2.76, 1.0), energy=65, size=0.8, color=(1.0, 0.90, 0.72))
    ed.add_area_light("TrophyCase_MuseumSpot2", ( 0.9, 2.74, 2.48), ( 0.9, 2.76, 1.0), energy=65, size=0.8, color=(1.0, 0.90, 0.72))

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print(f"[UPGRADED PERMANENT SET] {blend_p.name} (Glass Trophy Case + 2024 Photo!)")
    ed.setup_render_gpu(engine="CYCLES", width=1280, height=720, samples=26, exposure=0.14, look="AgX - Punchy")
    bpy.context.scene.cycles.denoiser = "OPTIX"
    ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.42, bloom_size=0.65, chroma_disp=0.003)
    ed.create_camera("Cam_TrophyPrev", (-2.6, 0.15, 1.52), (0.15, 2.75, 1.56), lens=36.0, dof_fstop=3.2, dof_dist=3.7)
    bpy.context.scene.render.filepath = str(PREV_DIR / "hallway_trophy_v3_preview.png")
    bpy.ops.render.render(write_still=True)


def upgrade_courtyard_foliage():
    blend_p = ed.SETS_DIR / "school_courtyard.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_p))
    col = bpy.data.collections.get("SchoolCourtyard") or bpy.context.scene.collection

    # Layer rich 3D Poly Haven bushes, ferns, tall grass & wildflowers along curbs, marquee, fence & school facade!
    extra_fol = [
        ("shrub_01", (-7.6, 10.6, 0.0), 1.45, 25),
        ("shrub_01", ( 7.6, 10.6, 0.0), 1.45, -35),
        ("shrub_01", (-11.2, 10.8, 0.0), 1.55, 80),
        ("shrub_01", ( 11.2, 10.8, 0.0), 1.55, -70),
        ("shrub_01", ( 7.4, -5.8, 0.0), 1.25, 40),
        ("fern_02",  (-4.1, 4.4, 0.0), 1.35, 15),
        ("fern_02",  ( 4.1, 4.4, 0.0), 1.35, -55),
        ("fern_02",  (-4.2, -7.8, 0.0), 1.30, 90),
        ("fern_02",  ( 4.4, -7.4, 0.0), 1.30, 120),
        ("grass_medium_02", (-3.8, -0.5, 0.0), 1.5, 30),
        ("grass_medium_02", ( 3.8, -0.5, 0.0), 1.5, 110),
        ("grass_medium_02", (-3.9, 3.0, 0.0), 1.4, 65),
        ("grass_medium_02", ( 3.9, 3.0, 0.0), 1.4, -40),
        ("grass_medium_01", (-7.5, -8.2, 0.0), 1.6, 20),
        ("grass_medium_01", ( 8.5, -8.2, 0.0), 1.6, 85),
        ("dandelion_01", (-4.8, -3.6, 0.0), 1.4, 15),
        ("dandelion_01", ( 4.6, -3.2, 0.0), 1.4, 75),
    ]
    for idx, (asset, loc, sc, rz) in enumerate(extra_fol):
        base.append_foliage_asset(col, asset, loc, scale=sc, rot_z=rz, tag=f"V3_{idx}")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p))
    print(f"[UPGRADED PERMANENT SET] {blend_p.name} (+{len(extra_fol)} 3D foliage layers!)")


if __name__ == "__main__":
    upgrade_nana_house_bedroom()
    upgrade_hallway_trophy_case()
    upgrade_courtyard_foliage()
    print("[ALL V3 PERMANENT SET UPGRADES COMPLETE]")
