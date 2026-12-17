"""Full 10-shot generator for dog-overtook-car ("The Dog Overtook the Car").
Writes:
  - projects/dog-overtook-car/cast.json
  - projects/dog-overtook-car/final.json   (371 frames = 12.3667 s @ 30 fps, exact frame-sync with reference audio!)
  - projects/dog-overtook-car/events.json
  - projects/dog-overtook-car/sheet.json   (with --sheet: 8-panel Empire Cinema asset & set review sheet)
  - projects/dog-overtook-car/board.json   (with --board: 20-panel look board covering 25% & 85% of all 10 shots)
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
studio = json.loads((ROOT / "data" / "cast.json").read_text(encoding="utf-8"))

FPS = 30
ROAD_LOOK = "CINEMA_DAY"
ROAD_OVR = {}

LANE_R = 5.2
LANE_L = -2.4
TIRE_R = 2.35


def make_cast():
    # Exact canonical studio Brian: purple ES varsity jacket, backwards ES cap & detailed hair!
    return {"brian": copy.deepcopy(studio["brian"])}


def F(*pairs):
    return [{"f": f, "v": v} for f, v in pairs]


def C(f, pos, target, ease=None):
    k = {"f": f, "pos": pos, "target": target}
    if ease:
        k["ease"] = ease
    return k


def K(f, pos, rot=None, ease=None):
    d = {"f": f, "pos": pos}
    if rot is not None:
        d["rot"] = rot
    if ease:
        d["ease"] = ease
    return d


def brian_driver(clip, faces, look=None):
    a = {
        "character": "brian",
        "pos": [0, 0],
        "y": 0,
        "yaw": 0,
        "contactShadow": 0,
        "attach": {"to": "driver", "keys": [{"f": 0, "pos": [0, 0, 0], "rot": [0, 0, 0]}]},
        "clips": [{"clip": clip, "at": -10}],
        "faces": faces,
    }
    if look is not None:
        a["look"] = look
    return a


def husky_in_cage(yaw=-90, faces=None, run=0, head_yaw=None, wag=0.6, blink=True, scale=0.60, pos=None):
    # When tireDogCage has rotY = -90 (rolling forward along -Z), local -X points along world -Z (LEFT on screen!).
    # So yaw = -90 aims the Husky straight FORWARD (LEFT on screen) down the road, and pos x = +0.16 centers him cleanly!
    d = {
        "type": "pupDog",
        "kind": "husky",
        "attach": "cage",
        "scale": scale,
        "pos": pos if pos is not None else [0.16, 0.0, 0.02],
        "yaw": F((0, yaw)),
        "faces": faces if faces is not None else F((0, "happy")),
        "run": run,
        "wag": F((0, wag)) if isinstance(wag, (int, float)) else wag,
        "blink": blink,
    }
    if head_yaw is not None:
        d["headYaw"] = head_yaw
    return d


def build_shots():
    shots = []
    events = {}
    cur = 0

    def add_shot(spec, ev_map):
        nonlocal cur
        shots.append(spec)
        for name, lf in ev_map.items():
            g = cur + lf
            events[name] = {"shot": spec["id"], "local": lf, "global": g, "sec": round(g / FPS, 4)}
        cur += spec["frames"]

    # =========================================================================
    # S1: s1_rear_approach (38 frames = 1.267 s, ref 3.133-4.400 s)
    # Rear chase locked to suvRig: pearl-white Empire G-Wagon + EMPIRE 01 plate + mounted tire dog cage hits speed bump!
    # =========================================================================
    s1_z0, s1_z1 = 4.0, -28.5
    add_shot({
        "id": "s1_rear_approach",
        "frames": 38,
        "set": "suburbanRoad",
        "setParams": {"speedBump": True, "bumpZ": -28, "zMin": -170, "zMax": 40},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [LANE_R, 3.0, -14.0], "extent": 28},
        "camera": {
            "fov": 42,
            "attach": "suvRig",
            "keys": [
                C(0, [0.0, 5.15, 25.0], [0.0, 3.65, 2.0]),
                C(38, [0.0, 5.00, 23.2], [0.0, 3.55, 2.0], "easeInOutSine"),
            ],
        },
        "actors": [brian_driver("suvDrive", F((0, "confident")))],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s1_z0]), K(38, [LANE_R, 0, s1_z1])],
                "bounce": [
                    {"f": 0, "v": 0}, {"f": 25, "v": 0},
                    {"f": 29, "v": 0.72, "ease": "easeOutSine"},
                    {"f": 32, "v": 0.14, "ease": "easeInOutSine"},
                    {"f": 35, "v": 0.92, "ease": "easeOutSine"},
                    {"f": 38, "v": 0.48, "ease": "easeInOutSine"},
                ],
                "pitch": [
                    {"f": 0, "v": 0}, {"f": 25, "v": 0},
                    {"f": 29, "v": -5.5}, {"f": 32, "v": 2.0},
                    {"f": 35, "v": 6.5}, {"f": 38, "v": 3.0},
                ],
            },
            {
                "type": "tireDogCage",
                "attach": "rearMount",
                "pos": [0, 0, 0],
                "rot": [0, 0, 0],
            },
            husky_in_cage(
                yaw=76,
                faces=F((0, "happy"), (27, "wow")),
                head_yaw=F((0, -52), (24, -46), (30, -68)),
                run=0,
                wag=0.75,
                scale=0.60,
                pos=[-0.16, 0.0, 0.04],
            ),
        ],
    }, {"bump_hit": 28})

    # =========================================================================
    # S2: s2_pop_and_roll (52 frames = 1.733 s, ref 4.400-6.133 s)
    # SUV hits speed bump -> spare-tire dog cage POPS OFF into the air, bounces upright, rolls after SUV!
    # =========================================================================
    s2_suv_z0, s2_suv_z1 = -28.5, -118.0
    tire_s2_keys = [
        K(0, [LANE_R, 4.65, -20.8], [0, 0, 0]),
        K(6, [4.85, 7.65, -22.2], [-10, -28, 0], "easeOutSine"),
        K(13, [4.15, TIRE_R, -25.4], [0, -76, 0], "easeInSine"),
        K(18, [3.75, 3.22, -28.4], [0, -86, 0], "easeOutSine"),
        K(23, [3.40, TIRE_R, -31.8], [0, -90, 0], "easeInSine"),
        K(52, [1.80, TIRE_R, -62.0], [0, -90, 0]),
    ]
    add_shot({
        "id": "s2_pop_and_roll",
        "frames": 52,
        "set": "suburbanRoad",
        "setParams": {"speedBump": True, "bumpZ": -28, "zMin": -210, "zMax": 20},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [3.5, 3.0, -34.0], "extent": 32},
        "camera": {
            "fov": 44,
            "keys": [
                C(0, [3.2, 3.75, -10.5], [4.4, 3.85, -34.0]),
                C(18, [2.8, 3.55, -11.5], [3.8, 3.20, -40.0], "easeInOutSine"),
                C(52, [2.0, 3.50, -13.5], [2.4, 2.90, -64.0], "easeInOutSine"),
            ],
        },
        "actors": [brian_driver("suvDrive", F((0, "confident")))],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s2_suv_z0]), K(52, [LANE_R, 0, s2_suv_z1])],
                "bounce": [{"f": 0, "v": 0.45}, {"f": 5, "v": -0.1}, {"f": 10, "v": 0.14}, {"f": 16, "v": 0}],
                "pitch": [{"f": 0, "v": 3.0}, {"f": 7, "v": -1.5}, {"f": 15, "v": 0}],
            },
            {
                "type": "tireDogCage",
                "keys": tire_s2_keys,
                "spin": [{"f": 0, "v": 0}, {"f": 13, "v": 45}, {"f": 52, "v": 820}],
            },
            husky_in_cage(
                yaw=-90,
                faces=F((0, "scared"), (14, "wow"), (26, "curious"), (38, "happy")),
                run=F((0, 0.0), (24, 0.0), (36, 1.0), (52, 1.5)),
                wag=0.6,
            ),
            {
                "type": "roadDust",
                "keys": [
                    {"f": 12, "pos": [4.15, 0.25, -24.8]},
                    {"f": 23, "pos": [3.40, 0.25, -30.5]},
                    {"f": 52, "pos": [1.80, 0.25, -60.5]},
                ],
                "f0": 13,
                "f1": 52,
                "count": 36,
                "life": 18,
                "size": 2.1,
                "opacity": 0.52,
                "driftZ": 2.4,
            },
        ],
    }, {"tire_land": 13})

    # =========================================================================
    # S3: s3_wheel_start (39 frames = 1.300 s, ref 6.133-7.433 s)
    # Side tracking locked to tireRig (razor-sharp Husky!) — Husky starts galloping inside spinning tire!
    # =========================================================================
    s3_z0, s3_z1 = -85.0, -135.0
    add_shot({
        "id": "s3_wheel_start",
        "frames": 39,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -230, "zMax": -30},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [LANE_L, 2.4, -110.0], "extent": 24},
        "camera": {
            "fov": 38,
            "attach": "tireRig",
            "keys": [
                C(0, [0.35, 0.38, 10.9], [0.0, 0.08, 0.0]),
                C(39, [-0.25, 0.34, 10.3], [0.0, 0.08, 0.0], "easeInOutSine"),
            ],
        },
        "actors": [],
        "vfx": [
            {
                "type": "tireDogCage",
                "keys": [K(0, [LANE_L, TIRE_R, s3_z0], [0, -90, 0]), K(39, [LANE_L, TIRE_R, s3_z1], [0, -90, 0])],
                "spin": [{"f": 0, "v": 0}, {"f": 39, "v": 1150}],
                "wobble": 0.0,
            },
            husky_in_cage(
                yaw=-90,
                faces=F((0, "curious"), (10, "happy"), (28, "proud")),
                head_yaw=F((0, 22), (12, 0), (39, 0)),
                run=F((0, 0.9), (16, 1.6), (39, 2.1)),
                wag=0.9,
            ),
            {
                "type": "roadDust",
                "keys": [{"f": 0, "pos": [LANE_L, 0.25, s3_z0 + 1.8]}, {"f": 39, "pos": [LANE_L, 0.25, s3_z1 + 1.8]}],
                "f0": 0,
                "f1": 39,
                "count": 32,
                "life": 14,
                "size": 1.65,
                "opacity": 0.44,
                "driftZ": 2.6,
            },
        ],
    }, {"hamster_start": 10})

    # =========================================================================
    # S4: s4_wheel_sprint (48 frames = 1.600 s, ref 7.433-9.033 s)
    # Wider high-speed side tracking locked to tireRig — Husky at full gallop, suburban houses & trees streaking by!
    # =========================================================================
    s4_z0, s4_z1 = -140.0, -242.0
    add_shot({
        "id": "s4_wheel_sprint",
        "frames": 48,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -330, "zMax": -80},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [LANE_L, 2.4, -190.0], "extent": 28},
        "camera": {
            "fov": 42,
            "attach": "tireRig",
            "keys": [
                C(0, [0.55, 0.56, 12.8], [0.0, 0.14, 0.0]),
                C(48, [-0.45, 0.50, 12.1], [0.0, 0.14, 0.0], "easeInOutSine"),
            ],
        },
        "actors": [],
        "vfx": [
            {
                "type": "tireDogCage",
                "keys": [K(0, [LANE_L, TIRE_R, s4_z0], [0, -90, 0]), K(48, [LANE_L, TIRE_R, s4_z1], [0, -90, 0])],
                "spin": [{"f": 0, "v": 0}, {"f": 48, "v": 2350}],
                "wobble": 0.0,
            },
            husky_in_cage(
                yaw=-90,
                faces=F((0, "happy"), (22, "cheeky"), (38, "happy")),
                run=F((0, 2.0), (24, 2.5), (48, 2.8)),
                wag=1.1,
            ),
            {
                "type": "roadDust",
                "keys": [{"f": 0, "pos": [LANE_L, 0.25, s4_z0 + 2.0]}, {"f": 48, "pos": [LANE_L, 0.25, s4_z1 + 2.0]}],
                "f0": 0,
                "f1": 48,
                "count": 44,
                "life": 15,
                "size": 1.95,
                "opacity": 0.50,
                "driftZ": 3.4,
            },
        ],
    }, {"full_sprint": 0})

    # =========================================================================
    # S5: s5_front_closing (30 frames = 1.000 s, ref 9.033-10.033 s)
    # Front-3/4 locked to suvRig: Brian cruising on the left, rolling tire-cage zooming rapidly up the oncoming lane on the right!
    # =========================================================================
    s5_suv0, s5_suv1 = -245.0, -287.0
    add_shot({
        "id": "s5_front_closing",
        "frames": 30,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -380, "zMax": -180},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [2.2, 3.2, -266.0], "extent": 30},
        "camera": {
            "fov": 45,
            "attach": "suvRig",
            "keys": [
                C(0, [-9.2, 4.35, -18.2], [-4.6, 3.30, 4.5]),
                C(30, [-8.6, 4.25, -17.0], [-5.2, 3.25, 3.0], "easeInOutSine"),
            ],
        },
        "actors": [brian_driver("suvDrive", F((0, "confident")))],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s5_suv0]), K(30, [LANE_R, 0, s5_suv1])],
            },
            {
                "type": "tireDogCage",
                "keys": [
                    K(0, [-3.4, TIRE_R, s5_suv0 + 26.0], [0, -90, 0]),
                    K(30, [-2.8, TIRE_R, s5_suv1 + 2.2], [0, -90, 0]),
                ],
                "spin": [{"f": 0, "v": 0}, {"f": 30, "v": 1850}],
            },
            husky_in_cage(yaw=-90, faces=F((0, "happy")), run=2.5, wag=1.0),
            {
                "type": "roadDust",
                "keys": [
                    {"f": 0, "pos": [-3.4, 0.25, s5_suv0 + 27.8]},
                    {"f": 30, "pos": [-2.8, 0.25, s5_suv1 + 4.0]},
                ],
                "f0": 0,
                "f1": 30,
                "count": 34,
                "life": 14,
                "size": 1.9,
                "opacity": 0.48,
                "driftZ": 3.0,
            },
        ],
    }, {"closing_fast": 0})

    # =========================================================================
    # S6: s6_side_by_side (33 frames = 1.100 s, ref 10.033-11.133 s)
    # Elevated side tracking locked to suvRig: tire-cage pulls right alongside Brian's open driver window!
    # =========================================================================
    s6_suv0, s6_suv1 = -288.0, -334.0
    add_shot({
        "id": "s6_side_by_side",
        "frames": 33,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -430, "zMax": -230},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [2.2, 3.6, -311.0], "extent": 26},
        "camera": {
            "fov": 42,
            "attach": "suvRig",
            "keys": [
                C(0, [-18.4, 5.75, -0.1], [-2.6, 3.70, -0.2]),
                C(33, [-17.6, 5.82, -0.4], [-2.6, 3.75, -0.5], "easeInOutSine"),
            ],
        },
        "actors": [
            brian_driver(
                "suvDriveLookLeft",
                F((0, "calm"), (11, "blank"), (17, "surprised")),
                look=[0.0, 0.035],
            )
        ],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s6_suv0]), K(33, [LANE_R, 0, s6_suv1])],
            },
            {
                "type": "tireDogCage",
                "keys": [
                    K(0, [-2.5, TIRE_R, s6_suv0 + 4.8], [0, -90, 0]),
                    K(33, [-2.5, TIRE_R, s6_suv1 - 1.4], [0, -90, 0]),
                ],
                "spin": [{"f": 0, "v": 0}, {"f": 33, "v": 1650}],
            },
            husky_in_cage(
                yaw=-90,
                faces=F((0, "happy"), (16, "cheeky")),
                head_yaw=F((0, 0), (14, 0), (22, 26), (33, 24)),
                run=2.3,
                wag=1.0,
            ),
            {
                "type": "roadDust",
                "keys": [
                    {"f": 0, "pos": [-2.5, 0.25, s6_suv0 + 6.6]},
                    {"f": 33, "pos": [-2.5, 0.25, s6_suv1 + 0.4]},
                ],
                "f0": 0,
                "f1": 33,
                "count": 30,
                "life": 13,
                "size": 1.65,
                "opacity": 0.44,
                "driftZ": 2.6,
            },
        ],
    }, {"brian_notices": 16})

    # =========================================================================
    # S7: s7_brian_shock (18 frames = 0.600 s, ref 11.133-11.733 s)
    # Tight punch-in SHOCKED close-up locked 100% to suvRig outside Brian's open driver window!
    # =========================================================================
    s7_suv0, s7_suv1 = -335.0, -359.0
    add_shot({
        "id": "s7_brian_shock",
        "frames": 18,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -440, "zMax": -280},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [LANE_R - 1.24, 5.2, -347.0], "extent": 16},
        "camera": {
            "fov": 32,
            "attach": "suvRig",
            "keys": [
                C(0, [-7.65, 5.56, -0.65], [-1.24, 5.44, -0.35]),
                C(18, [-7.05, 5.58, -0.58], [-1.24, 5.46, -0.35], "easeOutSine"),
            ],
        },
        "actors": [
            brian_driver(
                "suvDriveShock",
                F((0, "surprised"), (10, "surprised")),
                look=[0.0, 0.035],
            )
        ],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s7_suv0]), K(18, [LANE_R, 0, s7_suv1])],
            },
        ],
    }, {"shock_cu": 0})

    # =========================================================================
    # S8: s8_dog_turbo (21 frames = 0.700 s, ref 11.733-12.433 s)
    # Locked to tireRig! Husky flashes cheeky smirk, shifts into TURBO SPRINT & rockets past the SUV hood!
    # =========================================================================
    s8_suv0, s8_suv1 = -360.0, -388.0
    s8_t0, s8_t1 = s8_suv0 - 1.0, s8_suv1 - 11.5
    add_shot({
        "id": "s8_dog_turbo",
        "frames": 21,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -480, "zMax": -300},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [1.0, 2.8, -378.0], "extent": 24},
        "camera": {
            "fov": 42,
            "attach": "tireRig",
            "keys": [
                C(0, [0.5, 0.70, 11.4], [0.0, 0.35, -1.8]),
                C(21, [-0.2, 0.62, 10.8], [0.0, 0.30, -1.8], "easeInOutSine"),
            ],
        },
        "actors": [brian_driver("suvDriveShock", F((0, "surprised")))],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s8_suv0]), K(21, [LANE_R, 0, s8_suv1])],
            },
            {
                "type": "tireDogCage",
                "keys": [
                    K(0, [-2.2, TIRE_R, s8_t0], [0, -90, 0]),
                    K(21, [-2.2, TIRE_R, s8_t1], [0, -90, 0], "easeInSine"),
                ],
                "spin": [{"f": 0, "v": 0}, {"f": 21, "v": 1850}],
                "wobble": 0.0,
            },
            husky_in_cage(
                yaw=-90,
                faces=F((0, "cheeky"), (8, "proud")),
                head_yaw=F((0, 24), (7, 0), (21, 0)),
                run=F((0, 2.2), (8, 3.0), (21, 3.2)),
                wag=1.2,
            ),
            {
                "type": "roadDust",
                "keys": [
                    {"f": 0, "pos": [-2.2, 0.25, s8_t0 + 2.0]},
                    {"f": 21, "pos": [-2.2, 0.25, s8_t1 + 2.2]},
                ],
                "f0": 0,
                "f1": 21,
                "count": 40,
                "life": 13,
                "size": 2.25,
                "opacity": 0.58,
                "driftZ": 4.2,
                "sparks": True,
            },
        ],
    }, {"turbo_boost": 6})

    # =========================================================================
    # S9: s9_overtake_dust (36 frames = 1.200 s, ref 12.433-13.633 s)
    # Rear wide chase locked to suvRig: runaway tire-cage rockets ahead down the avenue leaving huge tire smoke plumes!
    # =========================================================================
    s9_suv0, s9_suv1 = -388.0, -432.0
    add_shot({
        "id": "s9_overtake_dust",
        "frames": 36,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -540, "zMax": -330},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [1.5, 3.0, -415.0], "extent": 36},
        "camera": {
            "fov": 44,
            "attach": "suvRig",
            "keys": [
                C(0, [-3.6, 5.15, 22.0], [-4.4, 3.25, -22.0]),
                C(36, [-4.0, 5.30, 20.5], [-4.8, 3.15, -30.0], "easeInOutSine"),
            ],
        },
        "actors": [brian_driver("suvDriveDone", F((0, "blank")))],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s9_suv0]), K(36, [LANE_R, 0, s9_suv1])],
            },
            {
                "type": "tireDogCage",
                "keys": [
                    K(0, [-3.6, TIRE_R, s9_suv0 - 5.0], [0, -90, 0]),
                    K(36, [-2.4, TIRE_R, s9_suv1 - 88.0], [0, -90, 0], "easeOutSine"),
                ],
                "spin": [{"f": 0, "v": 0}, {"f": 36, "v": 3400}],
            },
            husky_in_cage(yaw=-90, faces=F((0, "proud")), run=3.0, wag=1.1),
            {
                "type": "roadDust",
                "keys": [
                    {"f": 0, "pos": [-3.6, 0.35, s9_suv0 - 2.5]},
                    {"f": 36, "pos": [-2.4, 0.35, s9_suv1 - 85.0]},
                ],
                "f0": 0,
                "f1": 36,
                "count": 72,
                "life": 24,
                "size": 3.6,
                "opacity": 0.68,
                "spread": 1.5,
                "rise": 2.3,
                "driftZ": 4.8,
                "sparks": True,
            },
        ],
    }, {"dust_overtake": 0})

    # =========================================================================
    # S10: s10_brian_done (56 frames = 1.867 s, ref 13.633-15.500 s)
    # Held front-side close-up locked 100% to suvRig: Brian's iconic slow-blink exhausted deadpan defeat!
    # =========================================================================
    s10_suv0, s10_suv1 = -432.0, -476.0
    add_shot({
        "id": "s10_brian_done",
        "frames": 56,
        "set": "suburbanRoad",
        "setParams": {"speedBump": False, "zMin": -540, "zMax": -380},
        "look": ROAD_LOOK,
        "lookOverrides": ROAD_OVR,
        "motionBlur": "off",
        "shadow": {"focus": [LANE_R - 1.24, 5.2, -454.0], "extent": 16},
        "camera": {
            "fov": 33,
            "attach": "suvRig",
            "keys": [
                C(0, [-8.05, 5.48, -2.35], [-1.24, 5.42, -0.35]),
                C(56, [-7.45, 5.50, -2.15], [-1.24, 5.44, -0.35], "easeInOutSine"),
            ],
        },
        "actors": [
            brian_driver(
                "suvDriveDone",
                F(
                    (0, "blank"),
                    (14, "doneStare"),
                    (24, "doneBlink"),
                    (35, "doneStare"),
                ),
                look=[0.0, 0.01],
            )
        ],
        "vfx": [
            {
                "type": "empireSuv",
                "keys": [K(0, [LANE_R, 0, s10_suv0]), K(56, [LANE_R, 0, s10_suv1])],
            },
        ],
    }, {"slow_blink": 24})

    return shots, events, cur


def build_asset_sheet(cast):
    """8-panel Empire Cinema asset & set review sheet (v2 refined)."""
    base_set = {"speedBump": True, "bumpZ": -28, "zMin": -140, "zMax": 40}
    tiles = [
        {
            "id": "sh1_road",
            "frames": 1,
            "startAt": 0,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [0, 2, -28], "extent": 34},
            "camera": {"fov": 46, "keys": [C(0, [-4.0, 7.5, -2.0], [1.0, 2.2, -45.0])]},
            "actors": [],
            "vfx": [],
        },
        {
            "id": "sh2_suv_front",
            "frames": 1,
            "startAt": 0,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [LANE_R, 3, -10], "extent": 20},
            "camera": {"fov": 42, "keys": [C(0, [-5.5, 4.8, -22.5], [LANE_R, 3.6, -10.0])]},
            "actors": [brian_driver("suvDrive", F((0, "confident")))],
            "vfx": [{"type": "empireSuv", "pos": [LANE_R, 0, -10.0]}],
        },
        {
            "id": "sh3_suv_rear",
            "frames": 1,
            "startAt": 0,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [LANE_R, 3.5, -10], "extent": 20},
            "camera": {"fov": 40, "keys": [C(0, [LANE_R - 1.5, 4.6, 8.0], [LANE_R, 3.8, -6.0])]},
            "actors": [brian_driver("suvDrive", F((0, "confident")))],
            "vfx": [
                {"type": "empireSuv", "pos": [LANE_R, 0, -10.0]},
                {"type": "tireDogCage", "attach": "rearMount", "pos": [0, 0, 0], "rot": [0, 0, 0]},
                husky_in_cage(yaw=76, faces=F((0, "happy")), head_yaw=F((0, -52)), scale=0.60, pos=[-0.16, 0.0, 0.04]),
            ],
        },
        {
            "id": "sh4_tire_cage",
            "frames": 1,
            "startAt": 14,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [LANE_L, 2.4, -12], "extent": 14},
            "camera": {"fov": 38, "keys": [C(0, [-11.2, 2.75, -11.6], [LANE_L, 2.45, -12.0])]},
            "actors": [],
            "vfx": [
                {"type": "tireDogCage", "pos": [LANE_L, TIRE_R, -12.0], "rot": [0, -90, 0], "autoSpin": 22},
                husky_in_cage(yaw=-90, faces=F((0, "happy")), run=2.0, wag=1.0),
            ],
        },
        {
            "id": "sh5_husky_hero",
            "frames": 1,
            "startAt": 8,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [0, 2, -12], "extent": 12},
            "camera": {"fov": 36, "keys": [C(0, [-4.8, 2.6, -7.8], [0, 1.8, -12.0])]},
            "actors": [],
            "vfx": [
                {
                    "type": "pupDog",
                    "kind": "husky",
                    "pos": [0, 0, -12.0],
                    "yaw": F((0, -34)),
                    "faces": F((0, "cheeky")),
                    "run": 1.6,
                    "wag": F((0, 0.8)),
                    "scale": 1.0,
                }
            ],
        },
        {
            "id": "sh6_brian_shock",
            "frames": 1,
            "startAt": 10,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [LANE_R - 1.24, 5.2, -10], "extent": 14},
            "camera": {"fov": 32, "keys": [C(0, [-2.35, 5.56, -10.65], [LANE_R - 1.24, 5.44, -10.35])]},
            "actors": [brian_driver("suvDriveShock", F((0, "surprised")), look=[0.0, 0.035])],
            "vfx": [{"type": "empireSuv", "pos": [LANE_R, 0, -10.0]}],
        },
        {
            "id": "sh7_brian_done",
            "frames": 1,
            "startAt": 16,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [LANE_R - 1.24, 5.2, -10], "extent": 14},
            "camera": {"fov": 32, "keys": [C(0, [-2.30, 5.48, -12.20], [LANE_R - 1.24, 5.42, -10.35])]},
            "actors": [brian_driver("suvDriveDone", F((0, "doneStare")), look=[0.0, 0.01])],
            "vfx": [{"type": "empireSuv", "pos": [LANE_R, 0, -10.0]}],
        },
        {
            "id": "sh8_side_by_side",
            "frames": 1,
            "startAt": 22,
            "set": "suburbanRoad",
            "setParams": base_set,
            "look": ROAD_LOOK,
            "shadow": {"focus": [2.0, 3.6, -10], "extent": 24},
            "camera": {"fov": 42, "keys": [C(0, [-13.1, 5.70, -10.2], [2.4, 3.70, -10.2])]},
            "actors": [brian_driver("suvDriveLookLeft", F((0, "surprised")))],
            "vfx": [
                {"type": "empireSuv", "pos": [LANE_R, 0, -10.0]},
                {"type": "tireDogCage", "pos": [-2.5, TIRE_R, -10.4], "rot": [0, -90, 0], "autoSpin": 35},
                husky_in_cage(yaw=-90, faces=F((0, "cheeky")), head_yaw=F((0, 26)), run=2.3, wag=1.0),
            ],
        },
    ]
    return {"captions": [], "shots": {"fps": FPS, "width": 720, "height": 1280, "cast": cast, "shots": tiles}}


def build_board(cast, shots):
    """20-panel look board: 25% and 85% of every single one of the 10 shots!"""
    tiles = []
    for sh in shots:
        n = sh["frames"]
        for pct in (0.25, 0.85):
            t = copy.deepcopy(sh)
            t["frames"] = 1
            t["startAt"] = max(0, min(n - 1, int(round(n * pct))))
            t["id"] = f"{sh['id']}_{int(pct * 100)}"
            tiles.append(t)
    return {"captions": [], "shots": {"fps": FPS, "width": 720, "height": 1280, "cast": cast, "shots": tiles}}


def main():
    cast = make_cast()
    shots, events, total = build_shots()
    (PROJ / "cast.json").write_text(json.dumps(cast, indent=2), encoding="utf-8")
    (PROJ / "events.json").write_text(json.dumps(events, indent=2), encoding="utf-8")

    final_doc = {
        "captions": [],
        "audio": "dog-overtook-car_roblox_audio.wav",
        "shots": {"fps": FPS, "width": 720, "height": 1280, "cast": cast, "shots": shots},
    }
    (PROJ / "final.json").write_text(json.dumps(final_doc, indent=2), encoding="utf-8")
    print(f"wrote final.json: {len(shots)} shots, {total} frames ({total / FPS:.4f} s)")

    if "--sheet" in sys.argv:
        sheet_doc = build_asset_sheet(cast)
        (PROJ / "sheet.json").write_text(json.dumps(sheet_doc, indent=2), encoding="utf-8")
        print(f"wrote sheet.json: {len(sheet_doc['shots']['shots'])} panels")

    if "--board" in sys.argv:
        board_doc = build_board(cast, shots)
        (PROJ / "board.json").write_text(json.dumps(board_doc, indent=2), encoding="utf-8")
        print(f"wrote board.json: {len(board_doc['shots']['shots'])} panels")


if __name__ == "__main__":
    main()
