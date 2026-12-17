"""Empire Cinema 2.5 — V4 Fixes Proof Sheet (8 Exact Production Frames from Blocks 1, 2 & 4).
Directly calls the real Block 1, 2, 4 animation functions so what we inspect is 100% what renders in 1080p!
"""
import sys
from pathlib import Path
import bpy

EP1_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1")
OUT_DIR = EP1_DIR / "v4_proof"
OUT_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(EP1_DIR))

import p2_cinema25 as p2
import ep1_block01_rope_boy as b1
import ep1_block02_the_exploit as b2
import ep1_block04_fine_print as b4


def run_shots():
    # 1. Hallway Trophy Case Clean Glass (B1 f60)
    h = b1.setup_school_scene()
    p2.setup_eevee_or_cycles("EEVEE", 960, 540, samples=20, exposure=0.14, motion_blur=False)
    b1.apply_school_frame(h, 60)
    bpy.context.scene.render.filepath = str(OUT_DIR / "01_trophy_clean_glass.png")
    bpy.ops.render.render(write_still=True)

    # 2 & 3. Nana Kitchen Gourmet Food + Backyard View (B1 f1450) & Brian Seated ON Bed (B1 f2410)
    h = b1.setup_home_scene()
    p2.setup_eevee_or_cycles("EEVEE", 960, 540, samples=20, exposure=0.14, motion_blur=False)
    b1.apply_home_frame(h, 1450)
    bpy.context.scene.render.filepath = str(OUT_DIR / "02_nana_kitchen_food_view.png")
    bpy.ops.render.render(write_still=True)

    b1.apply_home_frame(h, 2410)
    bpy.context.scene.render.filepath = str(OUT_DIR / "03_bedroom_seated_on_bed.png")
    bpy.ops.render.render(write_still=True)

    # 4 & 5. Courtyard 1 Single Bike Seated (B2 f1615) & Standing Sprint (B2 f2175)
    h = b2.setup_yard_scene()
    p2.setup_eevee_or_cycles("EEVEE", 960, 540, samples=20, exposure=0.04, motion_blur=False)
    b2.apply_yard_frame(h, 1615)
    bpy.context.scene.render.filepath = str(OUT_DIR / "04_one_bike_seated.png")
    bpy.ops.render.render(write_still=True)

    b2.apply_yard_frame(h, 2175)
    bpy.context.scene.render.filepath = str(OUT_DIR / "05_one_bike_standing_360.png")
    bpy.ops.render.render(write_still=True)

    # 6, 7 & 8. Brian Running Feet Attached (B4 f390), Bus + 360 Neighborhood (B4 f520), Josh Bench + Flat Clipboard (B4 f680)
    h = b4.setup_yard_day_scene()
    p2.setup_eevee_or_cycles("EEVEE", 960, 540, samples=20, exposure=0.04, motion_blur=False)
    for fname, fr in (("06_brian_run_feet_360.png", 390), ("07_bus_360_neighborhood.png", 520), ("08_josh_bench_clipboard.png", 680)):
        b4.apply_yard_day_frame(h, fr)
        bpy.context.scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)

    print("[V4_PROOF_ALL_DONE]")


if __name__ == "__main__":
    run_shots()
