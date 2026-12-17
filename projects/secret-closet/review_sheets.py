"""Renders 2 crisp 4x2 review sheets (9:16 portrait views) for Stage 3 refinement:
  - out/sc_sets_v1.jpg       (8 views: Hook kick, Hook open penthouse, BONK purple barrier, L0 broom, L1 cozy, L10 arcade, L999 penthouse interior, Nana Sky Kingdom)
  - out/sc_cast_props_v1.jpg (8 views: Cast lineup, Brian+Josh milkshakes, Kyle sad close-up + melting barrier, Chair jammed, Soda spill+napkin, Books+Keychain, Pizza closeup, PhotoPhone)
Usage: .venv\\Scripts\\python.exe projects\\secret-closet\\review_sheets.py [sets|props|both]"""
import json, math, pathlib, shutil, subprocess, sys

here = pathlib.Path(__file__).parent
root = here.parent.parent
out_dir = root / "out"
out_dir.mkdir(exist_ok=True)
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))

def get_ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def cam(target, dist, yaw=0.0, pitch=5.0):
    y, p = math.radians(yaw), math.radians(pitch)
    return [
        round(target[0] + dist * math.sin(y) * math.cos(p), 3),
        round(target[1] + dist * math.sin(p), 3),
        round(target[2] + dist * math.cos(y) * math.cos(p), 3),
    ]

def mk_shot(sid, set_name, look, actors, target, dist, yaw=0.0, pitch=5.0, fov=44, set_params=None, vfx=None, start_at=10):
    s = {
        "id": sid,
        "frames": 1,
        "startAt": start_at,
        "set": set_name,
        "look": look,
        "actors": actors,
        "camera": {"fov": fov, "keys": [{"f": 0, "pos": cam(target, dist, yaw, pitch), "target": list(target)}]},
    }
    if set_params:
        s["setParams"] = set_params
    if vfx:
        s["vfx"] = vfx
    return s

def A(who, x, z, yaw=0, face="bigHappy", clips=(), y=0, look=None):
    d = {"character": who, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if y:
        d["y"] = y
    if look:
        d["look"] = list(look)
    if clips:
        d["clips"] = [{"clip": c, "at": at} for c, at in clips]
    return d

def build_sets_sheet():
    return [
        # 1. Hook start: Hallway + closed rusty broom closet door + LEVEL 999 sign + Kyle kicking!
        mk_shot(
            "v1_hook_closed", "closetHallway", "SCHOOL_HALL",
            [A("kyle", 0.3, 3.4, yaw=172, face="grittedAngry", clips=[("bigKick", -2)])],
            target=[0, 5.2, 0.0], dist=14.5, yaw=16, pitch=5, fov=46,
            set_params={"inside": "penthouse"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": False},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 999", "sub": "PENTHOUSE", "theme": "purpleGold"},
            ],
            start_at=8,
        ),
        # 2. HOOK REVEAL: Door kicked wide open, crisp golden-purple flash, looking right through tiny doorway into Penthouse + pool + chandelier + Brian!
        mk_shot(
            "v2_hook_open", "closetHallway", "PENTHOUSE_GOLD",
            [
                A("kyle", -2.5, 4.0, yaw=155, face="surprised", clips=[("windLean", -10)]),
                A("brian", 0.0, -16.0, yaw=0, face="confident", y=1.0, clips=[("chairSip", -10)]),
            ],
            target=[0, 5.4, -3.5], dist=15.0, yaw=5, pitch=6, fov=48,
            set_params={"inside": "penthouse"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "openAt": 0, "openDur": 8, "kick": True},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 999", "sub": "PENTHOUSE", "theme": "purpleGold"},
                {"type": "portalFlash", "pos": [0, 4.4, 0.3], "at": 2, "dur": 22, "size": 7.5, "intensity": 0.34},
                {"type": "floatChair", "pos": [0, 0.55, -16.2]},
            ],
            start_at=10,
        ),
        # 3. BONK VIEW: Kyle face-first into glowing purple hex forceBarrier with exact impact ripple & sparks!
        mk_shot(
            "v3_bonk_barrier", "closetHallway", "SCHOOL_HALL",
            [
                A("kyle", 0.0, 1.1, yaw=180, face="hollowShock", clips=[("startle", -10)]),
                A("brian", 0.0, -15.8, yaw=0, face="bigHappy", y=1.0, clips=[("wave", -10)]),
            ],
            target=[0.0, 5.0, 0.2], dist=10.2, yaw=24, pitch=6, fov=44,
            set_params={"inside": "penthouse"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": True},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 999", "sub": "PENTHOUSE", "theme": "purpleGold", "kindnessAt": 0},
                {"type": "forceBarrier", "pos": [0, 4.2, 0.08], "theme": "purple", "hitAt": 8, "hitUV": [0.5, 0.54]},
                {"type": "floatChair", "pos": [0, 0.55, -16.2]},
            ],
            start_at=13,
        ),
        # 4. LEVEL 0: Cramped dusty broom closet interior + crooked frame + Brian sweeping with mop!
        mk_shot(
            "v4_level0_broom", "closetHallway", "SCHOOL_HALL",
            [A("brian", 0.1, -3.5, yaw=12, face="bigHappy", clips=[("holdSmall", -10)])],
            target=[0.0, 3.8, -3.8], dist=7.6, yaw=-12, pitch=7, fov=50,
            set_params={"inside": "broom", "hallway": False, "bulbOn": True},
            vfx=[
                {"type": "crookedFrame", "pos": [0.2, 5.4, -5.85], "tilt": 0.34},
                {"type": "mopProp", "handOf": "brian", "hands": "R", "sweep": True},
            ],
            start_at=10,
        ),
        # 5. LEVEL 1: Cozy Room interior (warm wood, sofa, floor lamp, bookshelf, cookies!)
        mk_shot(
            "v5_level1_cozy", "closetHallway", "PENTHOUSE_GOLD",
            [
                A("brian", -1.4, -7.2, yaw=22, face="bigHappy", clips=[("wave", -10)]),
                A("josh", 2.0, -5.4, yaw=-35, face="surprised", clips=[("armsUp", -10)]),
            ],
            target=[0.0, 3.6, -9.8], dist=13.2, yaw=8, pitch=10, fov=48,
            set_params={"inside": "cozy", "hallway": False},
            start_at=10,
        ),
        # 6. LEVEL 10: Electric Neon Arcade (4 arcade cabinets, basketball hoop, milkshake bar, Brian & Josh!)
        mk_shot(
            "v6_level10_arcade", "closetHallway", "ARCADE_NEON",
            [
                A("brian", -1.5, -10.0, yaw=16, face="bigHappy", clips=[("holdSmall", -10)]),
                A("josh", 1.8, -10.2, yaw=-16, face="laugh", clips=[("holdSmall", -10)]),
            ],
            target=[0.0, 4.4, -12.8], dist=15.2, yaw=4, pitch=8, fov=50,
            set_params={"inside": "arcade", "hallway": False},
            vfx=[
                {"type": "milkshakeCup", "handOf": "brian", "hands": "R", "color": "#b868ff"},
                {"type": "milkshakeCup", "handOf": "josh", "hands": "R", "color": "#ff78b4"},
            ],
            start_at=10,
        ),
        # 7. LEVEL 999: Penthouse luxury interior (pool, chandelier, marble columns, pizza on table!)
        mk_shot(
            "v7_level999_penthouse", "closetHallway", "PENTHOUSE_GOLD",
            [
                A("brian", 2.8, -7.2, yaw=18, face="bigHappy"),
                A("kyleFriendly", -2.2, -7.4, yaw=28, face="amazed"),
                A("josh", 5.8, -8.5, yaw=-25, face="happyArcs", clips=[("cheerLoop", -10)]),
            ],
            target=[0.8, 5.4, -12.5], dist=19.2, yaw=12, pitch=8, fov=50,
            set_params={"inside": "penthouse", "hallway": False},
            vfx=[
                {"type": "floatChair", "pos": [0, 0.55, -16.2]},
                {"type": "hotPizza", "pos": [6.2, 1.74, -6.4], "appearAt": 0},
            ],
            start_at=12,
        ),
        # 8. NANA'S LIVING ROOM + LEVEL 999,999 FLOATING SKY KINGDOM PORTAL + GOLDEN BARRIER!
        mk_shot(
            "v8_nana_sky_kingdom", "nanaClosetRoom", "SKY_KINGDOM",
            [
                A("nana", -2.9, -4.2, yaw=24, face="smug"),
                A("brian", 2.7, -3.8, yaw=-28, face="surprised"),
                A("kyle", 0.2, -4.6, yaw=180, face="hollowShock", clips=[("startle", -10)]),
            ],
            target=[0.0, 4.6, -7.0], dist=14.2, yaw=4, pitch=7, fov=48,
            set_params={"skyOpen": True},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -6.45], "style": "nana", "startOpen": True},
                {"type": "levelSign", "pos": [0, 9.55, -6.12], "text": "LEVEL 999,999", "sub": "SKY KINGDOM", "theme": "gold"},
                {"type": "forceBarrier", "pos": [0, 4.1, -6.3], "theme": "gold", "hitAt": 8, "hitUV": [0.5, 0.52]},
            ],
            start_at=13,
        ),
    ]

def build_props_sheet():
    return [
        # 1. Full Cast Lineup front-lit in School Hallway
        mk_shot(
            "p1_cast_lineup", "closetHallway", "SCHOOL_HALL",
            [
                A("brian", -3.0, 5.2, yaw=8, face="bigHappy"),
                A("kyle", -1.0, 5.2, yaw=4, face="angryFrown"),
                A("josh", 1.0, 5.2, yaw=-4, face="happyArcs"),
                A("nana", 3.0, 5.2, yaw=-8, face="smug"),
            ],
            target=[0.0, 3.6, 5.2], dist=11.8, yaw=0, pitch=4, fov=44,
            set_params={"inside": "broom"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": False},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 0", "sub": "BROOM CLOSET", "theme": "rusty"},
            ],
            start_at=6,
        ),
        # 2. Brian & Josh walking out with Giant Milkshakes (no sunglasses — expressive faces!)
        mk_shot(
            "p2_milkshakes", "closetHallway", "SCHOOL_HALL",
            [
                A("brian", -1.3, 3.8, yaw=12, face="confident", clips=[("holdSmall", -10)]),
                A("josh", 1.4, 3.8, yaw=-12, face="laugh", clips=[("holdSmall", -10)]),
            ],
            target=[0.0, 4.1, 3.8], dist=8.8, yaw=0, pitch=4, fov=42,
            set_params={"inside": "arcade"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": False},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 10", "sub": "ARCADE", "theme": "purpleGold"},
                {"type": "milkshakeCup", "handOf": "brian", "hands": "R", "color": "#b868ff"},
                {"type": "milkshakeCup", "handOf": "josh", "hands": "R", "color": "#ff78b4"},
            ],
            start_at=6,
        ),
        # 3. Kyle emotional close-up ("Because nobody knocks on my door") + melting barrier behind!
        mk_shot(
            "p3_kyle_emotion", "closetHallway", "SCHOOL_HALL",
            [A("kyleFriendly", 0.0, 2.8, yaw=14, face="sad", look=[0.0, 0.04])],
            target=[0.0, 4.5, 2.8], dist=7.2, yaw=10, pitch=4, fov=38,
            set_params={"inside": "penthouse"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": True},
                {"type": "forceBarrier", "pos": [0, 4.2, 0.08], "theme": "purple", "meltAt": 4, "meltDur": 20},
            ],
            start_at=12,
        ),
        # 4. School chair jammed under doorknob + Level 0 rusty sign
        mk_shot(
            "p4_chair_jam", "closetHallway", "SCHOOL_HALL",
            [A("kyle", -2.2, 3.2, yaw=35, face="laugh")],
            target=[0.3, 3.4, 0.5], dist=9.5, yaw=20, pitch=7, fov=44,
            set_params={"inside": "broom"},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -0.1], "style": "rusty", "startOpen": False},
                {"type": "levelSign", "pos": [0, 9.75, 0.22], "text": "LEVEL 0", "sub": "BROOM CLOSET", "theme": "rusty"},
                {"type": "schoolChair", "pos": [1.35, 0, 1.35], "jammed": True, "rotY": 0.0},
            ],
            start_at=6,
        ),
        # 5. Soda spill + napkin hand-off
        mk_shot(
            "p5_soda_napkin", "closetHallway", "SCHOOL_HALL",
            [
                A("kyle", -1.4, 6.2, yaw=68, face="smug", clips=[("handRight", -10)]),
                A("brian", 1.2, 6.2, yaw=-68, face="bigHappy", clips=[("handRight", -10)]),
            ],
            target=[0.0, 3.0, 6.2], dist=8.8, yaw=0, pitch=8, fov=44,
            set_params={"inside": "cozy"},
            vfx=[
                {"type": "sodaSpill", "handOf": "kyle", "hands": "R", "spillAt": 2, "target": [1.1, 0.1, 6.2]},
                {"type": "napkinProp", "handOf": "brian", "hands": "R"},
            ],
            start_at=14,
        ),
        # 6. Books knocked + Golden Keychain glinting!
        mk_shot(
            "p6_books_keychain", "closetHallway", "SCHOOL_HALL",
            [
                A("brian", 0.8, 5.6, yaw=-30, face="bigHappy", clips=[("handRight", -10)]),
                A("kyle", -1.6, 5.4, yaw=40, face="angryFrown", clips=[("fists", -10)]),
            ],
            target=[0.0, 2.8, 5.6], dist=9.0, yaw=4, pitch=12, fov=44,
            set_params={"inside": "arcade"},
            vfx=[
                {"type": "schoolBooks", "pos": [0.4, 2.8, 5.6], "dropAt": 2},
                {"type": "goldKeychain", "handOf": "brian", "hands": "R"},
            ],
            start_at=16,
        ),
        # 7. Giant Hot Pizza on Penthouse Table + Josh cheering beside it (clean front angle!)
        mk_shot(
            "p7_pizza_closeup", "closetHallway", "PENTHOUSE_GOLD",
            [A("josh", 6.2, -9.0, yaw=0, face="happyArcs", clips=[("cheerLoop", -10)])],
            target=[6.2, 2.8, -6.8], dist=7.6, yaw=-16, pitch=14, fov=44,
            set_params={"inside": "penthouse", "hallway": False},
            vfx=[{"type": "hotPizza", "pos": [6.2, 1.74, -6.4], "appearAt": 0}],
            start_at=12,
        ),
        # 8. Brian showing Nana the PhotoPhone in Nana's Living Room
        mk_shot(
            "p8_photo_phone", "nanaClosetRoom", "PARTY_EVENING",
            [
                A("brian", -1.2, 0.5, yaw=45, face="bigHappy", clips=[("showPhone", -10)]),
                A("nana", 1.3, 0.4, yaw=-45, face="laugh"),
            ],
            target=[0.0, 3.8, 0.4], dist=7.6, yaw=0, pitch=5, fov=42,
            set_params={"skyOpen": False},
            vfx=[
                {"type": "closetDoor", "pos": [0, 0, -6.45], "style": "nana", "startOpen": False},
                {"type": "photoPhone", "handOf": "brian", "hands": "R", "scale": 1.35},
            ],
            start_at=8,
        ),
    ]

def render_sheet(name, shots):
    props_path = here / f"{name}_props.json"
    frames_dir = out_dir / f"{name}_f"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    props = {
        "shots": {"fps": 30, "width": 1080, "height": 1920, "cast": CAST, "shots": shots},
        "captions": [],
    }
    props_path.write_text(json.dumps(props, indent=1), encoding="utf-8")
    cmd = [
        "npx.cmd", "remotion", "render", "src/index.ts", "Final", str(frames_dir),
        f"--props={props_path}", "--sequence", "--image-format=jpeg",
        "--gl=angle", "--scale=0.38", "--concurrency=1", "--timeout=180000",
    ]
    print("Rendering", name, "...")
    r = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED", name)
        print(r.stdout[-1500:])
        print(r.stderr[-1500:])
        sys.exit(1)
    files = sorted(frames_dir.glob("*.jpeg")) + sorted(frames_dir.glob("*.jpg"))
    for idx, f in enumerate(files):
        f.rename(frames_dir / f"t{idx:04d}.jpg")
    sheet_out = out_dir / f"{name}.jpg"
    subprocess.run(
        [get_ffmpeg(), "-v", "error", "-y", "-framerate", "1", "-i", str(frames_dir / "t%04d.jpg"),
         "-vf", "tile=4x2:padding=8:color=white", "-frames:v", "1", str(sheet_out)],
        check=True,
    )
    print(f"OK -> {sheet_out} ({len(files)} views)")

mode = sys.argv[1] if len(sys.argv) > 1 else "both"
if mode in ("sets", "both"):
    render_sheet("sc_sets_v2", build_sets_sheet())
if mode in ("props", "both"):
    render_sheet("sc_cast_props_v2", build_props_sheet())
