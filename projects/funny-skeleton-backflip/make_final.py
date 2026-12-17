"""Generator for funny-skeleton-backflip ("His Skeleton Took His Flight!").
Writes cast.json, final.json, events.json (plus --sheet for 8-view asset review sheet and --board for 14-tile look board).
Follows Empire Cinema graphics standard (CINEMA_INDOOR + AgX + PMREM HDRI + PBR airportTerminal + cinemaAvatar).
Usage: python projects/funny-skeleton-backflip/make_final.py [--sheet | --board]
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")

# Calibrated positions from Review Sheet Round 1 -> zero overlap between Brian (left), Kiosk (center-right) & Gate B7 (far-right)!
KIOSK_POS = [0.75, 0.0, -3.6]
SKEL_IN_SCREEN = [0.75, 1.48, -3.44]
BRIAN_POS = [-1.85, 1.05]
SUITCASE_REST = [0.65, 0.0, 0.55]
GATE_AGENT_POS = [6.2, -9.55]


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))
    gate_agent = {
        "model": "detailed",
        "skin": "#f2c8a2",
        "hair": {"style": "bun", "color": "#4c2c1a", "hat": "#fcaa00"},
        "outfit": {
            "torso": {
                "kind": "varsity",
                "color": "#1c3f7a",
                "strip": "#f7f6f2",
                "trim": "#fcaa00",
                "buttons": "#fcaa00",
                "letters": {"text": "ES", "color": "#fcaa00", "outline": "#10244a"},
            },
            "sleeves": {"color": "#1c3f7a", "length": 0.82, "cuff": "#fcaa00"},
            "legs": {"color": "#1b2436", "shoes": "#16181e"},
        },
        "face": {
            "brow": "#3b2012",
            "browWeight": 0.8,
            "eyeScale": 1.08,
            "lashes": True,
            "lips": "#d86478",
            "friendly": True,
        },
    }
    return {
        "brian": copy.deepcopy(base["brian"]),
        "gateAgent": gate_agent,
    }


def make_shots():
    shots = []

    # ---- S1: s1_test_kiosk (0.00 - 2.20 s, 66 frames) ----
    # Clean rear-3/4 wide matching the real viral clip: Brian on the left, full glowing red/gold X-ray kiosk +
    # cyan skeleton unobstructed on the right, Empire purple suitcase in front, departure board on far-left!
    shots.append({
        "id": "s1_test_kiosk",
        "frames": 66,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 3.0, -1.5], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": BRIAN_POS,
                "y": 0.0,
                "yaw": 152,
                "clips": [{"clip": "kioskTest", "at": -10}],
                "faces": [{"f": 0, "v": "bigHappy"}, {"f": 46, "v": "determined"}],
            },
            {
                "character": "gateAgent",
                "pos": GATE_AGENT_POS,
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "calm"}],
            },
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [-2.35, 4.35, 11.4], "target": [-0.15, 3.65, -2.0]},
                {"f": 65, "pos": [-2.15, 4.2, 10.8], "target": [-0.05, 3.5, -2.1], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {"type": "skeletonKiosk", "pos": KIOSK_POS, "yaw": 0},
            {
                "type": "cartoonSkeleton",
                "pos": SKEL_IN_SCREEN,
                "yaw": 0,
                "scale": 0.88,
                "real": 0.0,
                "mode": "mirrorTest",
            },
            {"type": "rollingSuitcase", "pos": SUITCASE_REST, "yaw": 18},
        ],
    })

    # ---- S2: s2_backflip (2.20 - 3.50 s, 39 frames) ----
    # Wider low-3/4 rear angle: full headroom for Brian's 360° tucked backflip on the left AND the cyan skeleton's
    # simultaneous stylish backflip inside the kiosk screen on the right!
    shots.append({
        "id": "s2_backflip",
        "frames": 39,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 4.0, -1.5], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": BRIAN_POS,
                "y": 0.0,
                "yaw": 152,
                "contactShadow": 0.0,
                "path": [
                    {"f": 0, "pos": BRIAN_POS, "y": 0.0},
                    {"f": 4, "pos": BRIAN_POS, "y": 0.0},
                    {"f": 15, "pos": [-2.0, 1.35], "y": 3.1},
                    {"f": 27, "pos": [-2.05, 1.55], "y": 0.0},
                    {"f": 38, "pos": [-2.05, 1.55], "y": 0.0},
                ],
                "pitchKeys": [
                    {"f": 0, "v": 0},
                    {"f": 4, "v": 0},
                    {"f": 27, "v": -360, "ease": "easeInOutSine"},
                    {"f": 38, "v": -360},
                ],
                "clips": [{"clip": "backflipAir", "at": -10}],
                "faces": [{"f": 0, "v": "determined"}, {"f": 28, "v": "bigHappy"}],
            },
            {
                "character": "gateAgent",
                "pos": GATE_AGENT_POS,
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "calm"}],
            },
        ],
        "camera": {
            "fov": 50,
            "keys": [
                {"f": 0, "pos": [-2.75, 4.0, 12.1], "target": [-0.3, 3.8, -1.8]},
                {"f": 15, "pos": [-2.85, 4.7, 12.6], "target": [-0.3, 4.65, -1.8], "ease": "easeOutSine"},
                {"f": 38, "pos": [-2.55, 4.0, 11.7], "target": [-0.25, 3.7, -1.8], "ease": "easeInOutSine"},
            ],
            "shake": [{"f0": 27, "f1": 33, "ampDeg": [0.55, 0.45], "mode": "random", "decay": 0.5}],
        },
        "vfx": [
            {"type": "skeletonKiosk", "pos": KIOSK_POS, "yaw": 0},
            {
                "type": "cartoonSkeleton",
                "pos": SKEL_IN_SCREEN,
                "yaw": 0,
                "scale": 0.88,
                "real": 0.0,
                "mode": "mirrorFlip",
                "posKeys": [
                    {"f": 0, "pos": SKEL_IN_SCREEN},
                    {"f": 5, "pos": SKEL_IN_SCREEN},
                    {"f": 16, "pos": [0.75, 2.7, -3.44], "ease": "easeOutQuad"},
                    {"f": 27, "pos": SKEL_IN_SCREEN, "ease": "easeInQuad"},
                    {"f": 38, "pos": SKEL_IN_SCREEN},
                ],
                "pitchKeys": [
                    {"f": 0, "v": 0},
                    {"f": 5, "v": 0},
                    {"f": 26, "v": -360, "ease": "easeInOutSine"},
                    {"f": 38, "v": -360},
                ],
            },
            {"type": "rollingSuitcase", "pos": SUITCASE_REST, "yaw": 18},
        ],
    })

    # ---- S3: s3_brian_brag (3.50 - 4.70 s, 36 frames) ----
    # Front medium-close-up of Brian celebrating proudly ("Too easy!") with Cloud 9 Coffee & sunlit concourse behind!
    shots.append({
        "id": "s3_brian_brag",
        "frames": 36,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [-2.0, 3.5, 1.5], "extent": 14},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.05, 1.55],
                "y": 0.0,
                "yaw": 180,
                "clips": [{"clip": "bragCelebrate", "at": -10}],
                "faces": [
                    {"f": 0, "v": "bigHappy"},
                    {"f": 18, "v": "smug"},
                ],
                "talk": [[4, 22]],
                "look": [0.0, 0.0],
            },
        ],
        "camera": {
            "fov": 38,
            "keys": [
                {"f": 0, "pos": [-2.05, 4.1, -5.25], "target": [-2.05, 3.78, 1.55]},
                {"f": 35, "pos": [-1.95, 4.14, -4.7], "target": [-2.05, 3.82, 1.55], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "rollingSuitcase", "pos": SUITCASE_REST, "yaw": 18},
        ],
    })

    # ---- S4: s4_skeleton_escapes (4.70 - 7.50 s, 84 frames) ----
    # Rear-3/4 wide with crisp separation: Brian (left) turns back, cyan portal flares on the kiosk, the 3D Skeleton
    # steps RIGHT OUT onto the carpet, grabs Brian's Empire purple suitcase, flashes a wide open cheeky "Bye!" wave,
    # and struts off toward Gate B7 while Brian reaches out ("Wait— hey!")!
    shots.append({
        "id": "s4_skeleton_escapes",
        "frames": 84,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [1.2, 3.0, -1.5], "extent": 20},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.05, 1.45],
                "y": 0.0,
                "yaw": 148,
                "clips": [{"clip": "kioskReach", "at": -10}],
                "faces": [
                    {"f": 0, "v": "calm"},
                    {"f": 22, "v": "surprised"},
                    {"f": 46, "v": "uhOh"},
                    {"f": 62, "v": "hollowShock"},
                ],
                "talk": [[60, 80]],
            },
            {
                "character": "gateAgent",
                "pos": GATE_AGENT_POS,
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "calm"}],
            },
        ],
        "camera": {
            "fov": 48,
            "keys": [
                {"f": 0, "pos": [-2.35, 4.35, 11.4], "target": [0.15, 3.45, -1.8]},
                {"f": 48, "pos": [-1.75, 4.25, 10.9], "target": [0.85, 3.15, -1.2], "ease": "easeInOutSine"},
                {"f": 83, "pos": [-0.7, 4.2, 10.4], "target": [2.15, 3.1, -2.0], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "skeletonKiosk",
                "pos": KIOSK_POS,
                "yaw": 0,
                "portalKeys": [
                    {"f": 0, "v": 0.0},
                    {"f": 10, "v": 0.0},
                    {"f": 20, "v": 1.0, "ease": "easeOutQuad"},
                    {"f": 38, "v": 0.85},
                    {"f": 48, "v": 0.0, "ease": "easeInQuad"},
                ],
            },
            {
                "type": "cartoonSkeleton",
                "scale": 0.94,
                "mode": "stepOut",
                "posKeys": [
                    {"f": 0, "pos": [0.75, 1.45, -3.42]},
                    {"f": 14, "pos": [0.75, 1.45, -3.38]},
                    {"f": 26, "pos": [1.05, 0.45, -1.85], "ease": "easeInOutSine"},
                    {"f": 38, "pos": [1.55, 0.0, 0.05], "ease": "easeOutQuad"},
                    {"f": 66, "pos": [1.55, 0.0, 0.05]},
                    {"f": 83, "pos": [4.25, 0.0, -2.65], "ease": "easeInOutSine"},
                ],
                "yawKeys": [
                    {"f": 0, "v": 0},
                    {"f": 36, "v": 8, "ease": "easeInOutSine"},
                    {"f": 48, "v": -34, "ease": "easeInOutSine"},
                    {"f": 64, "v": -34},
                    {"f": 72, "v": 135, "ease": "easeInOutSine"},
                    {"f": 83, "v": 138},
                ],
                "realKeys": [
                    {"f": 0, "v": 0.0},
                    {"f": 14, "v": 0.0},
                    {"f": 34, "v": 1.0, "ease": "easeOutQuad"},
                    {"f": 83, "v": 1.0},
                ],
            },
            {
                "type": "rollingSuitcase",
                "posKeys": [
                    {"f": 0, "pos": SUITCASE_REST},
                    {"f": 66, "pos": SUITCASE_REST},
                    {"f": 83, "pos": [3.45, 0.0, -1.65], "ease": "easeInOutSine"},
                ],
                "yawKeys": [
                    {"f": 0, "v": 18},
                    {"f": 65, "v": 18},
                    {"f": 73, "v": 136, "ease": "easeInOutSine"},
                    {"f": 83, "v": 138},
                ],
                "tiltKeys": [
                    {"f": 0, "v": 0},
                    {"f": 64, "v": 0},
                    {"f": 70, "v": 20, "ease": "easeOutQuad"},
                    {"f": 83, "v": 20},
                ],
            },
        ],
    })

    # ---- S5: s5_boneless_collapse (7.50 - 9.20 s, 51 frames) ----
    # Front-3/4 medium shot of Brian with full room for his limp outstretched arms & splayed sneakers as he melts flat!
    shots.append({
        "id": "s5_boneless_collapse",
        "frames": 51,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [-2.0, 2.0, 1.5], "extent": 14},
        "actors": [
            {
                "character": "brian",
                "pos": [-2.05, 1.45],
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "bonelessSlump", "at": -10}],
                "squashKeys": [
                    {"f": 0, "v": 0.0},
                    {"f": 18, "v": 0.0},
                    {"f": 28, "v": 0.90, "ease": "backOut"},
                    {"f": 50, "v": 0.86, "ease": "easeOutSine"},
                ],
                "faces": [
                    {"f": 0, "v": "uhOh"},
                    {"f": 14, "v": "surprised"},
                    {"f": 24, "v": "hollowShock"},
                ],
                "blink": False,
                "look": [0.0, 0.0],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [-0.85, 3.85, 10.3], "target": [-2.05, 2.95, 1.45]},
                {"f": 18, "pos": [-0.85, 3.7, 10.1], "target": [-2.05, 2.75, 1.45], "ease": "easeInOutSine"},
                {"f": 32, "pos": [-0.8, 2.65, 9.3], "target": [-2.05, 1.35, 1.45], "ease": "easeOutQuad"},
                {"f": 50, "pos": [-0.75, 2.55, 8.9], "target": [-2.05, 1.3, 1.45], "ease": "easeOutSine"},
            ],
            "shake": [{"f0": 27, "f1": 34, "ampDeg": [0.95, 0.75], "mode": "random", "decay": 0.35}],
        },
        "vfx": [
            {"type": "skeletonKiosk", "pos": KIOSK_POS, "yaw": 0},
        ],
    })

    # ---- S6: s6_gate_b7_boarding (9.20 - 10.80 s, 48 frames) ----
    # Elevated-low wide showing flattened boneless Brian sprawled in the lower foreground, red kiosk framing far-left,
    # and the illuminated "GATE B7 ->" sign + smiling Gate Agent + Skeleton handing over Brian's Golden Boarding Pass!
    shots.append({
        "id": "s6_gate_b7_boarding",
        "frames": 48,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [4.5, 3.0, -5.0], "extent": 22},
        "actors": [
            {
                "character": "brian",
                "pos": [2.25, 0.85],
                "y": 0.0,
                "yaw": 148,
                "clips": [{"clip": "bonelessPancake", "at": -10}],
                "squashKeys": [{"f": 0, "v": 0.88}, {"f": 47, "v": 0.88}],
                "faces": [{"f": 0, "v": "hollowShock"}],
                "blink": False,
            },
            {
                "character": "gateAgent",
                "pos": GATE_AGENT_POS,
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "gateAgentCheckin", "at": -10}],
                "faces": [{"f": 0, "v": "bigHappy"}],
            },
        ],
        "camera": {
            "fov": 46,
            "keys": [
                {"f": 0, "pos": [1.55, 3.45, 7.1], "target": [5.55, 3.4, -7.8]},
                {"f": 47, "pos": [1.95, 3.35, 6.5], "target": [6.35, 3.45, -7.8], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {"type": "skeletonKiosk", "pos": KIOSK_POS, "yaw": 0},
            {
                "type": "cartoonSkeleton",
                "scale": 0.96,
                "real": 1.0,
                "hasPass": True,
                "mode": "gateCheckin",
                "posKeys": [
                    {"f": 0, "pos": [6.05, 0.0, -6.55]},
                    {"f": 24, "pos": [6.05, 0.0, -6.55]},
                    {"f": 47, "pos": [8.45, 0.0, -7.85], "ease": "easeInOutSine"},
                ],
                "yawKeys": [
                    {"f": 0, "v": 152},
                    {"f": 24, "v": 152},
                    {"f": 34, "v": 115, "ease": "easeInOutSine"},
                    {"f": 47, "v": 112},
                ],
            },
            {
                "type": "rollingSuitcase",
                "posKeys": [
                    {"f": 0, "pos": [7.35, 0.0, -6.2]},
                    {"f": 24, "pos": [7.35, 0.0, -6.2]},
                    {"f": 47, "pos": [9.45, 0.0, -7.25], "ease": "easeInOutSine"},
                ],
                "yawKeys": [
                    {"f": 0, "v": 160},
                    {"f": 24, "v": 160},
                    {"f": 34, "v": 115, "ease": "easeInOutSine"},
                    {"f": 47, "v": 112},
                ],
                "tiltKeys": [
                    {"f": 0, "v": 0},
                    {"f": 24, "v": 0},
                    {"f": 30, "v": 18, "ease": "easeOutQuad"},
                    {"f": 47, "v": 18},
                ],
            },
        ],
    })

    # ---- S7: s7_brian_pancake_cu (10.80 - 12.50 s, 51 frames = 1.70 s held reaction close-up!) ----
    # Carpet-level close-up of squished boneless Brian (full head, ES cap & limp arms visible in lower-left foreground!)
    # while behind his shoulder in the upper-right, "GATE B7 ->", the smiling Gate Agent, AND his Skeleton waving goodbye
    # with his purple suitcase are ALL clearly visible!
    shots.append({
        "id": "s7_brian_pancake_cu",
        "frames": 51,
        "set": "airportTerminal",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [2.2, 1.8, 0.5], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [2.05, 0.85],
                "y": 0.0,
                "yaw": -14,
                "clips": [{"clip": "bonelessPancake", "at": -10}],
                "squashKeys": [{"f": 0, "v": 0.86}, {"f": 50, "v": 0.86}],
                "faces": [
                    {"f": 0, "v": "hollowShock"},
                    {"f": 18, "v": "doneBlink"},
                    {"f": 22, "v": "fright"},
                    {"f": 38, "v": "sad"},
                ],
                "talk": [[22, 40]],
                "blink": False,
                "look": [0.02, -0.01],
            },
            {
                "character": "gateAgent",
                "pos": GATE_AGENT_POS,
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "rest", "at": 0}],
                "faces": [{"f": 0, "v": "bigHappy"}],
            },
        ],
        "camera": {
            "fov": 42,
            "keys": [
                {"f": 0, "pos": [0.35, 2.25, 6.25], "target": [2.95, 2.15, -0.8]},
                {"f": 50, "pos": [0.55, 2.12, 5.7], "target": [3.05, 2.08, -0.8], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            {"type": "skeletonKiosk", "pos": KIOSK_POS, "yaw": 0},
            {
                "type": "cartoonSkeleton",
                "scale": 0.98,
                "real": 1.0,
                "hasPass": True,
                "mode": "bgWave",
                "posKeys": [
                    {"f": 0, "pos": [7.35, 0.0, -7.1]},
                    {"f": 50, "pos": [8.45, 0.0, -8.3], "ease": "easeInOutSine"},
                ],
                "yawKeys": [{"f": 0, "v": -18}, {"f": 50, "v": -12}],
            },
            {
                "type": "rollingSuitcase",
                "posKeys": [
                    {"f": 0, "pos": [8.35, 0.0, -6.85]},
                    {"f": 50, "pos": [9.35, 0.0, -7.95], "ease": "easeInOutSine"},
                ],
                "yawKeys": [{"f": 0, "v": -20}, {"f": 50, "v": -15}],
                "tiltKeys": [{"f": 0, "v": 16}, {"f": 50, "v": 16}],
            },
        ],
    })

    return shots


def make_board_shots(full_shots):
    """14-tile Look Board: 2 key frames per shot (~25% and ~82%, with flip apex for S2)."""
    board = []
    picks = [
        (0, [16, 58]),  # S1: leg lift wave, then backflip crouch
        (1, [15, 34]),  # S2: mid-air upside-down flip peak, then crisp landing
        (2, [8, 28]),   # S3: arms-up cheer, then smug hands-on-hips
        (3, [26, 56]),  # S4: stepping through cyan portal, then open "Bye!" wave with suitcase
        (4, [12, 38]),  # S5: shocked standing, then full boneless pancake splat
        (5, [14, 42]),  # S6: handing golden boarding pass, then rolling toward jetbridge
        (6, [10, 34]),  # S7: hollowShock start, then devastated close-up with skeleton waving at Gate B7 behind
    ]
    for idx, frames in picks:
        for fr in frames:
            s = copy.deepcopy(full_shots[idx])
            s["frames"] = 1
            s["startAt"] = fr
            s["id"] = f"{s['id']}_f{fr:02d}"
            board.append(s)
    return board


def compute_events(shots):
    starts = {}
    cur = 0
    for s in shots:
        starts[s["id"]] = cur
        cur += s["frames"]
    marks = {
        "s1_start": starts["s1_test_kiosk"],
        "crouch_start": starts["s1_test_kiosk"] + 48,
        "backflip_launch": starts["s2_backflip"] + 4,
        "backflip_land": starts["s2_backflip"] + 27,
        "brag_start": starts["s3_brian_brag"],
        "brag_line": starts["s3_brian_brag"] + 4,
        "brag_hips": starts["s3_brian_brag"] + 18,
        "portal_open": starts["s4_skeleton_escapes"] + 12,
        "spooky_start": starts["s4_skeleton_escapes"] + 4,
        "skel_grab_suitcase": starts["s4_skeleton_escapes"] + 38,
        "guitar_riff": starts["s4_skeleton_escapes"] + 41,
        "skel_bye": starts["s4_skeleton_escapes"] + 50,
        "brian_wait_line": starts["s4_skeleton_escapes"] + 60,
        "s5_start": starts["s5_boneless_collapse"],
        "boneless_splat": starts["s5_boneless_collapse"] + 20,
        "s6_gate_start": starts["s6_gate_b7_boarding"],
        "gate_scan_beep": starts["s6_gate_b7_boarding"] + 14,
        "s7_cu_start": starts["s7_brian_pancake_cu"],
        "brian_flight_line": starts["s7_brian_pancake_cu"] + 20,
    }
    return {
        "fps": 30,
        "total_frames": cur,
        "total_s": round(cur / 30.0, 4),
        "shot_starts": starts,
        "marks": marks,
    }


def main():
    mode = "board" if "--board" in sys.argv else "final"
    cast = build_cast()
    shots = make_shots()

    if mode == "board":
        out = {
            "shots": {"fps": 30, "width": 720, "height": 1280, "shots": make_board_shots(shots), "cast": cast},
            "captions": [],
        }
        p = os.path.join(HERE, "board.json")
        json.dump(out, open(p, "w", encoding="utf-8"), indent=2)
        print(f"Wrote {p} ({len(out['shots']['shots'])} tiles)")
        return

    json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=2)
    events = compute_events(shots)
    json.dump(events, open(os.path.join(HERE, "events.json"), "w", encoding="utf-8"), indent=2)

    final = {
        "shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast},
        "captions": [],
        "audio": "funny-skeleton-backflip_roblox_audio.wav",
    }
    p = os.path.join(HERE, "final.json")
    json.dump(final, open(p, "w", encoding="utf-8"), indent=2)
    print(f"Wrote {p} ({len(shots)} shots, {events['total_frames']} frames = {events['total_s']} s)")


if __name__ == "__main__":
    main()
