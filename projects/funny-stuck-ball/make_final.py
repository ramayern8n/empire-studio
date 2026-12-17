"""Full 7-shot generator for funny-stuck-ball ("The Rim Ate Everything").
Writes:
  - projects/funny-stuck-ball/cast.json
  - projects/funny-stuck-ball/final.json
  - projects/funny-stuck-ball/events.json  (exact audio sync timeline read by mix_audio.py)
  - projects/funny-stuck-ball/board.json   (with --board: 16 inspection frames covering all 7 shots!)
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = Path(__file__).resolve().parent
studio = json.loads((ROOT / "data" / "cast.json").read_text(encoding="utf-8"))

FPS = 30
HOOP_POS = [0.0, 9.2, -10.8]
ES = {"text": "ES", "color": "#fcaa00", "outline": "#3d1262"}


def make_cast():
    def brian_variant(sock_r=False, sock_l=False):
        b = copy.deepcopy(studio["brian"])
        b["outfit"]["torso"] = {"kind": "jersey", "color": "#521179", "trim": "#fcaa00", "letters": ES}
        b["outfit"]["sleeves"] = {"color": "#521179", "length": 0.42, "cuff": "#fcaa00"}
        b["outfit"]["legs"].update({"color": "#521179", "length": 0.5, "stripe": "#ffffff", "shoes": "#1b1c22"})
        if sock_r:
            b["outfit"]["legs"]["sockR"] = True
        if sock_l:
            b["outfit"]["legs"]["sockL"] = True
        return b

    kyle = copy.deepcopy(studio["kyle"])
    kyle["outfit"]["torso"] = {
        "kind": "jersey", "color": "#4f1a24", "trim": "#f0e8dc",
        "letters": {"text": "23", "color": "#f4ede0", "outline": "#240a10"},
    }
    kyle["outfit"]["sleeves"] = {"color": "#4f1a24", "length": 0.35, "cuff": "#f0e8dc"}
    kyle["outfit"]["legs"].update({"color": "#1a1b22", "length": 0.5, "stripe": "#f0e8dc", "shoes": "#e8e4dc"})
    kyle.pop("accessories", None)

    josh = copy.deepcopy(studio["josh"])
    josh["outfit"]["torso"] = {
        "kind": "jersey", "color": "#ebeae4", "trim": "#2b6f88",
        "letters": {"text": "07", "color": "#2b6f88", "outline": "#163a48"},
    }
    josh["outfit"]["sleeves"] = {"color": "#ebeae4", "length": 0.4, "cuff": "#2b6f88"}
    josh["outfit"]["legs"].update({"color": "#1b1e26", "length": 0.5, "shoes": "#202228"})
    josh.pop("accessories", None)

    return {
        "brian": brian_variant(sock_r=True, sock_l=True),      # wears 3D slides over crisp white socks!
        "brianNoR": brian_variant(sock_r=True, sock_l=True),
        "brianSocks": brian_variant(sock_r=True, sock_l=True),
        "kyle": kyle,
        "josh": josh,
    }


def F(*pairs):
    return [{"f": f, "v": v} for f, v in pairs]


def C(f, pos, target, ease=None):
    k = {"f": f, "pos": pos, "target": target}
    if ease:
        k["ease"] = ease
    return k


def K(f, pos, rot=None, arc=None, spin=None, ease=None):
    d = {"f": f, "pos": pos}
    if rot is not None:
        d["rot"] = rot
    if arc is not None:
        d["arc"] = arc
    if spin is not None:
        d["spin"] = spin
    if ease is not None:
        d["ease"] = ease
    return d


# Reusable stuck items already wedged onto the `rim` anchor (rim local space: [0,0,0] = orange rim center!)
def stuck_ball(show=True):
    if not show:
        return []
    return [{"type": "basketball", "attach": "rim", "radius": 0.54, "keys": [{"f": 0, "pos": [-0.08, 0.34, -1.12]}]}]


def stuck_slide1():
    return {
        "type": "slipper", "attach": "rim", "scale": 1.15,
        "pos": [0.68, 0.36, -0.82], "rot": [34, -42, 22],
    }


def stuck_slide2():
    return {
        "type": "slipper", "attach": "rim", "scale": 1.15,
        "pos": [-0.74, 0.44, -0.74], "rot": [-28, 52, -32],
    }


def stuck_bottle():
    return {
        "type": "courtProp", "kind": "bottle", "attach": "rim", "scale": 1.05,
        "pos": [0.96, 0.48, -0.18], "rot": [52, 24, -44],
    }


def stuck_bag():
    return {
        "type": "courtProp", "kind": "gymBag", "attach": "rim", "scale": 1.02,
        "pos": [-0.22, 0.88, -0.22], "rot": [12, 22, -14],
    }


def stuck_bench():
    return {
        "type": "courtProp", "kind": "bench", "attach": "rim", "scale": 0.92,
        "pos": [0.12, 1.55, 0.08], "rot": [-16, 14, 18],
    }


def kyle_on_rim(show_from=0):
    """Kyle wedged UPSIDE-DOWN in the rim pile, kicking his legs frantically in the night air!"""
    return {
        "character": "kyle",
        "pos": [0.0, -10.8],
        "yaw": 18,
        "contactShadow": 0,
        "attach": {
            "to": "rim",
            "offset": [0.0, -2.55, 0.0],
            "keys": [{"f": show_from, "pos": [0.18, 2.55, 0.15], "rot": [168, 0, 14]}],
            "flap": {"amp": [3.5, 0, 4.5], "period": 14},
        },
        "clips": [{"clip": "rimFlail", "at": -20}],
        "faces": F((0, "terror")),
    }


def build_shots():
    shots = []
    events = {}  # name -> {"shot": id, "local": f, "global": g, "sec": g/30}
    cur = 0

    def add_shot(spec, ev_map):
        nonlocal cur
        shots.append(spec)
        for name, lf in ev_map.items():
            g = cur + lf
            events[name] = {"shot": spec["id"], "local": lf, "global": g, "sec": round(g / FPS, 4)}
        cur += spec["frames"]

    # =========================================================================
    # S1: jump_miss (60 frames = 2.00 s) — Faithful opening matching real clip
    # =========================================================================
    add_shot({
        "id": "s1_jump_miss",
        "frames": 60,
        "set": "nightCourt",
        "setParams": {"sideBench": True, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "shadow": {"focus": [0, 4, -6], "extent": 24},
        "camera": {
            "fov": 50,
            "keys": [
                C(0, [-6.2, 5.6, 8.6], [0.5, 5.6, -9.8]),
                C(60, [-5.4, 5.8, 7.0], [0.5, 5.8, -9.8], "easeInOutSine"),
            ],
        },
        "actors": [
            # 0: Brian (lower-left foreground watching Josh fail, clear of Kyle & Josh!)
            {
                "character": "brian", "pos": [-5.2, 0.2], "yaw": 146,
                "clips": [{"clip": "rest", "at": -20}],
                "faces": F((0, "thinking"), (38, "smug")),
            },
            # 1: Kyle (standing hands-on-hips under hoop, clearly visible just like real clip)
            {
                "character": "kyle", "pos": [2.4, -8.8], "yaw": -24,
                "clips": [{"clip": "handsOnHips", "at": -20}],
                "faces": F((0, "deadpan"), (34, "smug")),
            },
            # 2: Josh (runs in from right and leaps high reaching for the stuck ball, misses!)
            {
                "character": "josh", "pos": [5.6, -4.6], "yaw": -138,
                "path": [
                    {"f": 0, "pos": [5.6, -4.6]},
                    {"f": 14, "pos": [0.4, -9.4]},
                    {"f": 60, "pos": [0.4, -9.4]},
                ],
                "clips": [{"clip": "runLeaning", "at": -10}, {"clip": "jumpReach", "at": 12}],
                "faces": F((0, "determined"), (26, "strain"), (44, "uhOh")),
            },
        ],
        "vfx": [
            {"type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28, "sag": F((0, 0))},
            *stuck_ball(),
            {"type": "slipper", "footOf": 0, "foot": "R", "footYaw": 146, "scale": 1.08},
            {"type": "slipper", "footOf": 0, "foot": "L", "footYaw": 146, "scale": 1.08},
            {"type": "courtProp", "kind": "gymBag", "pos": [8.6, 0.72, -3.5], "rot": [0, -28, 0], "scale": 1.02},
            {"type": "courtProp", "kind": "bottle", "pos": [7.2, 0.0, -2.6], "rot": [0, 15, 0], "scale": 1.02},
        ],
    }, {"josh_jump": 19, "josh_land": 43})

    # =========================================================================
    # S2: slipper_kick (69 frames = 2.30 s) — Brian says "Watch this!", kicks slide into hand & winds up!
    # =========================================================================
    add_shot({
        "id": "s2_slipper_kick",
        "frames": 69,
        "set": "nightCourt",
        "setParams": {"sideBench": True, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "shadow": {"focus": [-3.5, 3.5, -2.0], "extent": 20},
        "camera": {
            "fov": 48,
            "keys": [
                C(0, [2.6, 4.1, -8.6], [-4.1, 3.2, -1.2]),
                C(36, [2.1, 4.5, -7.8], [-3.8, 3.7, -1.4], "easeInOutSine"),
                C(69, [1.8, 4.2, -7.4], [-3.9, 3.6, -1.3], "easeInOutSine"),
            ],
        },
        "actors": [
            # 0: Brian kicking his right slide straight up into his right hand!
            {
                "character": "brianNoR", "pos": [-4.2, -1.2], "yaw": 148,
                "clips": [{"clip": "slipperKick", "at": 0}],
                "faces": F((0, "smug"), (24, "confident"), (48, "determined")),
                "talk": [[2, 22]],
            },
            # 1: Kyle & Josh watching in background
            {
                "character": "kyle", "pos": [2.2, -9.2], "yaw": -26,
                "clips": [{"clip": "handsOnHips", "at": -20}],
                "faces": F((0, "deadpan"), (36, "surprised")),
            },
            {
                "character": "josh", "pos": [4.4, -7.8], "yaw": -54,
                "clips": [{"clip": "rest", "at": -20}],
                "faces": F((0, "thinking"), (36, "amazed")),
            },
        ],
        "vfx": [
            {"type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28, "sag": F((0, 0))},
            *stuck_ball(),
            # Right slide: on right foot until f=22 -> launches in a high spinning arc f=22..35 -> caught in right hand f=35..69!
            {
                "type": "slipper", "scale": 1.12,
                "footOf": 0, "foot": "R", "footYaw": 148, "footUntil": 21,
                "handOf": 0, "hands": "R", "handFrom": 35, "handUntil": 69,
                "handRot": [18, 148, 86], "handOffset": [0.05, 0.1, -0.05],
                "keys": [
                    K(21, [-3.1, 2.35, -2.55], rot=[45, 148, 0]),
                    K(35, [-3.35, 4.15, -2.25], rot=[18, 148, 86], arc=2.4, spin=[2.0, 0.5, 0.0], ease="linear"),
                ],
            },
            # Left slide stays on left foot
            {"type": "slipper", "footOf": 0, "foot": "L", "footYaw": 148, "scale": 1.08},
            {"type": "courtProp", "kind": "gymBag", "pos": [8.6, 0.72, -3.5], "rot": [0, -28, 0], "scale": 1.02},
            {"type": "courtProp", "kind": "bottle", "pos": [7.2, 0.0, -2.6], "rot": [0, 15, 0], "scale": 1.02},
        ],
    }, {"brian_watch_this": 2, "slipper_kick": 21, "slipper_catch": 35, "windup": 48})

    # =========================================================================
    # S3: smack_and_stick (60 frames = 2.00 s) — Hurls slide -> SMACKS Kyle's face -> ricochets & STICKS on rim!
    # =========================================================================
    add_shot({
        "id": "s3_smack_and_stick",
        "frames": 60,
        "set": "nightCourt",
        "setParams": {"sideBench": True, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "motionBlur": "off",
        "shadow": {"focus": [0, 5, -7], "extent": 24},
        "camera": {
            "fov": 46,
            "keys": [
                # Start completely clear to the right of Brian so camera NEVER passes through Brian's head!
                C(0, [-0.6, 4.6, 2.2], [-3.8, 4.0, -1.4]),
                C(14, [-1.2, 4.7, -1.6], [1.5, 4.6, -8.8], "easeOutCubic"),   # crisp whip onto Kyle's face!
                C(26, [-1.2, 4.8, -1.8], [1.5, 4.7, -8.8], "easeInOutSine"),
                C(44, [-1.4, 6.2, -1.4], [0.2, 9.4, -10.8], "easeOutCubic"),  # tilt up following slide onto rim!
                C(60, [-1.4, 6.4, -1.8], [0.2, 9.5, -10.8], "easeInOutSine"),
            ],
            "shake": [{"f0": 18, "f1": 25, "ampDeg": [1.4, 1.0], "mode": "random", "decay": 0.75}],
        },
        "actors": [
            # 0: Brian unleashes the anime pitch throw!
            {
                "character": "brianNoR", "pos": [-4.2, -1.2], "yaw": 148,
                "clips": [{"clip": "pitchThrow", "at": -2}],
                "faces": F((0, "determined"), (19, "surprised"), (38, "uhOh")),
            },
            # 1: Kyle standing hands-on-hips -> SMACKED dead in the face at f=18!
            {
                "character": "kyle", "pos": [1.6, -8.8], "yaw": -22,
                "clips": [{"clip": "handsOnHips", "at": -20}, {"clip": "faceSmack", "at": 18}],
                "faces": F((0, "smug"), (18, "hollowShock"), (38, "poutShock")),
                "talk": [[19, 34]],
            },
            # 2: Josh watching in shock
            {
                "character": "josh", "pos": [4.5, -7.2], "yaw": -65,
                "clips": [{"clip": "rest", "at": -20}, {"clip": "startle", "at": 18}],
                "faces": F((0, "amazed"), (18, "hollowShock")),
            },
        ],
        "vfx": [
            {
                "type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28,
                "shake": [{"f": 38, "amp": 0.85}],
                "sag": F((0, 0), (37, 0), (42, 2.5)),
            },
            *stuck_ball(),
            # Flying right slide: hand f=0..6 -> rockets to Kyle's face f=18 -> bounces UP to rim f=38 -> stuck!
            {
                "type": "slipper", "scale": 1.15, "hideAt": 38,
                "handOf": 0, "hands": "R", "handFrom": 0, "handUntil": 6,
                "handRot": [18, 148, 86],
                "keys": [
                    K(6, [-3.2, 4.3, -2.4], rot=[15, 148, 80]),
                    K(18, [1.45, 4.75, -8.35], rot=[40, 120, 20], arc=0.5, spin=[0, 2.5, 1.0], ease="linear"),
                    K(38, [0.68, 9.56, -11.62], rot=[34, -42, 22], arc=1.9, spin=[2.0, 1.5, 0.5], ease="easeOutQuad"),
                ],
            },
            # Once stuck at f=38, swap seamlessly to the rim-attached slide so it rattles WITH the hoop!
            {**stuck_slide1(), "showFrom": 38},
            {"type": "slipper", "footOf": 0, "foot": "L", "footYaw": 148, "scale": 1.08},
            # Impact shockRing on Kyle's face at f=18 & on rim at f=38
            {"type": "shockRing", "pos": [1.45, 4.75, -8.3], "t0": 18, "radius": 2.4},
            {"type": "shockRing", "pos": [0.68, 9.55, -11.5], "t0": 38, "radius": 1.8},
            {"type": "courtProp", "kind": "gymBag", "pos": [8.6, 0.72, -3.5], "rot": [0, -28, 0], "scale": 1.02},
            {"type": "courtProp", "kind": "bottle", "pos": [7.2, 0.0, -2.6], "rot": [0, 15, 0], "scale": 1.02},
        ],
    }, {"throw1": 6, "smack_kyle": 18, "kyle_ow": 19, "slide1_stick": 38})

    # =========================================================================
    # S4: pile_grows (75 frames = 2.50 s) — Brian hurls slide #2, bottle + gymBag, and THE PARK BENCH!
    # =========================================================================
    add_shot({
        "id": "s4_pile_grows",
        "frames": 75,
        "set": "nightCourt",
        "setParams": {"sideBench": False, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "motionBlur": "off",
        "shadow": {"focus": [0, 6, -8], "extent": 26},
        "camera": {
            "fov": 50,
            "keys": [
                C(0, [-7.8, 4.6, 1.8], [-0.8, 6.2, -9.2]),
                C(45, [-7.2, 5.4, 1.4], [-0.4, 7.6, -10.2], "easeInOutSine"),
                C(75, [-6.6, 6.2, 1.0], [0.0, 9.2, -10.6], "easeInOutSine"),
            ],
            "shake": [{"f0": 69, "f1": 75, "ampDeg": [1.3, 0.9], "mode": "random", "decay": 0.7}],
        },
        "actors": [
            # 0: Brian (both socks now!) hurling 3 waves of stuff at the rim!
            {
                "character": "brianSocks", "pos": [-3.6, -3.4], "yaw": 156,
                "clips": [
                    {"clip": "pitchThrow", "at": -2},
                    {"clip": "heaveUp", "at": 22},
                    {"clip": "heaveUp", "at": 48},
                ],
                "faces": F((0, "determined"), (22, "angryFrown"), (48, "strain")),
            },
            # 1: Kyle swaying dizzy to the right of the key
            {
                "character": "kyle", "pos": [2.8, -8.4], "yaw": -30,
                "clips": [{"clip": "dizzySway", "at": -20}],
                "faces": F((0, "crossEyed")),
            },
            # 2: Josh backing up in total disbelief
            {
                "character": "josh", "pos": [5.4, -5.8], "yaw": -115,
                "clips": [{"clip": "watchUp", "at": -20}],
                "faces": F((0, "surprised"), (46, "hollowShock")),
            },
        ],
        "vfx": [
            {
                "type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28,
                "shake": [{"f": 18, "amp": 0.85}, {"f": 45, "amp": 1.25}, {"f": 69, "amp": 1.85}],
                "sag": F((0, 2.5), (18, 4.5), (45, 8.5), (69, 14.5)),
            },
            *stuck_ball(),
            stuck_slide1(),
            # Beat A (f=6..18): Left slide flies up & sticks!
            {
                "type": "slipper", "scale": 1.15, "showFrom": 0, "hideAt": 18,
                "handOf": 0, "hands": "R", "handFrom": 0, "handUntil": 6, "handRot": [18, 156, 84],
                "keys": [
                    K(6, [-2.8, 4.2, -4.2], rot=[18, 156, 84]),
                    K(18, [-0.74, 9.64, -11.54], rot=[-28, 52, -32], arc=2.4, spin=[2.2, 1.0, 0.5], ease="easeOutQuad"),
                ],
            },
            {**stuck_slide2(), "showFrom": 18},
            # Beat B (f=33..45): Bottle + sports gymBag fly up & stick!
            {
                "type": "courtProp", "kind": "bottle", "scale": 1.05, "showFrom": 24, "hideAt": 45,
                "keys": [
                    K(24, [-2.9, 3.6, -4.0], rot=[20, 40, 0]),
                    K(33, [-2.7, 5.2, -4.3], rot=[45, 60, 20]),
                    K(45, [0.96, 9.68, -10.98], rot=[52, 24, -44], arc=2.8, spin=[2.0, 0.8, 1.2], ease="easeOutQuad"),
                ],
            },
            {**stuck_bottle(), "showFrom": 45},
            {
                "type": "courtProp", "kind": "gymBag", "scale": 1.02, "showFrom": 24, "hideAt": 45,
                "keys": [
                    K(24, [-3.3, 3.2, -4.2], rot=[0, 20, 0]),
                    K(33, [-3.0, 5.1, -4.5], rot=[15, 25, 10]),
                    K(45, [-0.22, 10.08, -11.02], rot=[12, 22, -14], arc=2.9, spin=[1.5, 0.4, 0.3], ease="easeOutQuad"),
                ],
            },
            {**stuck_bag(), "showFrom": 45},
            # Beat C (f=58..69): THE ENTIRE WOODEN PARK BENCH flies overhead & crash-wedges onto the rim!
            {
                "type": "courtProp", "kind": "bench", "scale": 0.92, "showFrom": 48, "hideAt": 69,
                "keys": [
                    K(48, [-3.4, 3.8, -4.2], rot=[0, 15, 0]),
                    K(58, [-3.2, 5.8, -4.6], rot=[-12, 18, 6]),
                    K(69, [0.12, 10.75, -10.72], rot=[-16, 14, 18], arc=3.2, spin=[1.0, 0.25, 0.15], ease="easeOutQuad"),
                ],
            },
            {**stuck_bench(), "showFrom": 69},
            {"type": "shockRing", "pos": [0.0, 10.2, -10.7], "t0": 45, "radius": 2.4},
            {"type": "shockRing", "pos": [0.1, 10.7, -10.7], "t0": 69, "radius": 3.4},
        ],
    }, {
        "throw_slide2": 6, "stick_slide2": 18,
        "throw_bag": 33, "stick_bag": 45,
        "throw_bench": 58, "stick_bench": 69,
    })

    # =========================================================================
    # S5: throw_kyle (72 frames = 2.40 s) — Brian eyes dizzy Kyle, hoists & HURLS KYLE upside-down onto the rim!
    # =========================================================================
    add_shot({
        "id": "s5_throw_kyle",
        "frames": 72,
        "set": "nightCourt",
        "setParams": {"sideBench": False, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "motionBlur": "off",
        "shadow": {"focus": [0, 7, -9], "extent": 24},
        "camera": {
            "fov": 49,
            "keys": [
                C(0, [-6.4, 5.0, 1.8], [0.8, 4.0, -7.8]),
                C(32, [-5.8, 5.6, 0.8], [0.6, 5.2, -8.2], "easeInOutSine"),
                C(54, [-5.4, 8.2, -0.2], [0.1, 10.8, -10.7], "easeOutCubic"),
                C(72, [-5.2, 8.6, -0.5], [0.1, 11.2, -10.7], "easeInOutSine"),
            ],
            "shake": [{"f0": 54, "f1": 62, "ampDeg": [1.8, 1.2], "mode": "random", "decay": 0.72}],
        },
        "actors": [
            # 0: Brian walks over to dizzy Kyle, smirks, scoops & heaves Kyle straight at the rim!
            {
                "character": "brianSocks", "pos": [-1.4, -6.2], "yaw": 122,
                "path": [
                    {"f": 0, "pos": [-1.4, -6.2]},
                    {"f": 14, "pos": [0.4, -7.2]},
                    {"f": 72, "pos": [0.4, -7.2]},
                ],
                "yawKeys": F((0, 122), (14, 126), (26, 180)),
                "clips": [{"clip": "walk", "at": -10}, {"clip": "heaveUp", "at": 24}],
                "faces": F((0, "thinking"), (12, "smug"), (26, "strain"), (44, "determined")),
            },
            # 1: Kyle (dizzy -> panicked "Wait, no— AAAH!" -> lifted & launched upside-down onto rim! Hidden at f=54 when rim-attached Kyle takes over)
            {
                "character": "kyle", "pos": [1.7, -7.6], "yaw": -45,
                "contactShadow": 0,
                "path": [
                    {"f": 0, "pos": [1.7, -7.6], "y": 0.0},
                    {"f": 24, "pos": [1.6, -7.6], "y": 0.0},
                    {"f": 34, "pos": [0.5, -7.4], "y": 4.2},
                    {"f": 37, "pos": [0.4, -7.6], "y": 4.8},
                    {"f": 45, "pos": [0.28, -9.2], "y": 11.2},
                    {"f": 53, "pos": [0.18, -10.65], "y": 11.2},
                    {"f": 54, "pos": [0.18, -10.65], "y": -300.0},   # swap seamlessly to rim-attached Kyle!
                    {"f": 72, "pos": [0.18, -10.65], "y": -300.0},
                ],
                "pitchKeys": F((0, 0), (24, 0), (34, 82), (45, 145), (53, 170)),
                "clips": [{"clip": "dizzySway", "at": -20}, {"clip": "rimFlail", "at": 24}],
                "faces": F((0, "crossEyed"), (18, "terror")),
                "talk": [[18, 48]],
            },
            # 2: Kyle wedged UPSIDE-DOWN on rim anchor (pops into rim right on impact frame f=54!)
            {
                "character": "kyle", "pos": [0.0, -10.8], "yaw": 18, "contactShadow": 0,
                "attach": {
                    "to": "rim",
                    "offset": [0.0, -2.55, 0.0],
                    "keys": [
                        {"f": 0, "pos": [0.18, -300.0, 0.15], "rot": [168, 0, 14]},
                        {"f": 53, "pos": [0.18, -300.0, 0.15], "rot": [168, 0, 14]},
                        {"f": 54, "pos": [0.18, 2.55, 0.15], "rot": [168, 0, 14]},
                        {"f": 72, "pos": [0.18, 2.55, 0.15], "rot": [168, 0, 14]},
                    ],
                    "flap": {"amp": [3.5, 0, 4.5], "period": 14},
                },
                "clips": [{"clip": "rimFlail", "at": 54}],
                "faces": F((0, "terror")),
            },
            # 3: Josh watching
            {
                "character": "josh", "pos": [5.4, -6.2], "yaw": -115,
                "clips": [{"clip": "watchUp", "at": -20}],
                "faces": F((0, "hollowShock")),
            },
        ],
        "vfx": [
            {
                "type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28,
                "shake": [{"f": 54, "amp": 2.4}],
                "sag": F((0, 14.5), (53, 14.5), (58, 24.0)),
            },
            *stuck_ball(),
            stuck_slide1(),
            stuck_slide2(),
            stuck_bottle(),
            stuck_bag(),
            stuck_bench(),
            {"type": "shockRing", "pos": [0.15, 11.2, -10.6], "t0": 54, "radius": 4.0},
        ],
    }, {"kyle_wait_no": 18, "throw_kyle": 36, "kyle_stuck": 54})

    # =========================================================================
    # S6: ball_drops (48 frames = 1.60 s) — 0.4 s silence -> creak -> ONLY the basketball slips out & bounces!
    # =========================================================================
    add_shot({
        "id": "s6_ball_drops",
        "frames": 48,
        "set": "nightCourt",
        "setParams": {"sideBench": False, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "motionBlur": "off",
        "shadow": {"focus": [0, 5, -9], "extent": 22},
        "camera": {
            "fov": 48,
            "keys": [
                C(0, [5.6, 10.0, -1.8], [0.0, 10.8, -10.8]),
                C(14, [5.4, 9.8, -2.0], [0.0, 10.6, -10.8], "easeInOutSine"),
                C(32, [4.6, 4.6, -2.8], [-0.4, 2.2, -9.2], "easeInOutSine"),
                C(48, [4.2, 3.6, -2.2], [-0.8, 1.6, -7.2], "easeOutSine"),
            ],
        },
        "actors": [
            # 0: Brian standing below watching the ball drop to his feet
            {
                "character": "brianSocks", "pos": [-1.2, -6.2], "yaw": 168,
                "clips": [{"clip": "watchUp", "at": -20}],
                "faces": F((0, "thinking"), (16, "surprised"), (36, "smug")),
            },
            # 1: Kyle STILL wedged upside-down kicking frantically on top of the bent rim!
            kyle_on_rim(),
            # 2: Josh watching in disbelief
            {
                "character": "josh", "pos": [4.8, -8.5], "yaw": -135,
                "clips": [{"clip": "watchUp", "at": -20}],
                "faces": F((0, "hollowShock")),
            },
        ],
        "vfx": [
            {
                "type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28,
                "shake": [{"f": 9, "amp": 0.45}, {"f": 13, "amp": 0.6}],
                "swish": [16],
                "sag": F((0, 24.0), (13, 26.0)),
            },
            # ONLY the tiny basketball slips out gently at f=13, drops, bounces twice, rolls to Brian's socked feet!
            {
                "type": "basketball", "radius": 0.54,
                "keys": [
                    {"f": 0, "pos": [-0.08, 9.32, -11.86], "spin": 0},
                    {"f": 12, "pos": [-0.08, 9.26, -11.78], "spin": 0.05},
                    {"f": 16, "pos": [-0.08, 8.2, -11.2], "spin": 0.3, "ease": "easeInQuad"},
                    {"f": 28, "pos": [-0.28, 0.54, -9.9], "spin": 1.4, "ease": "easeInQuad"},
                    {"f": 34, "pos": [-0.46, 2.35, -8.9], "spin": 2.1, "ease": "easeOutQuad"},
                    {"f": 40, "pos": [-0.62, 0.54, -8.0], "spin": 2.8, "ease": "easeInQuad"},
                    {"f": 48, "pos": [-0.78, 0.54, -7.1], "spin": 3.5, "ease": "easeOutQuad"},
                ],
            },
            stuck_slide1(),
            stuck_slide2(),
            stuck_bottle(),
            stuck_bag(),
            stuck_bench(),
        ],
    }, {"rim_creak": 9, "ball_pop": 13, "bounce1": 28, "bounce2": 40})

    # =========================================================================
    # S7: final_reaction (60 frames = 2.00 s) — Held hero close-up of Brian holding ball + Kyle kicking behind him!
    # =========================================================================
    add_shot({
        "id": "s7_final_reaction",
        "frames": 60,
        "set": "nightCourt",
        "setParams": {"sideBench": False, "rightPole": True, "tents": True, "truss": True},
        "look": "COURT_NIGHT",
        "shadow": {"focus": [0, 6, -6], "extent": 24},
        "camera": {
            "fov": 42,
            # Slightly low close-up showing Brian holding the basketball + his face dead-center +
            # THE ENTIRE OVERLOADED HOOP WITH KYLE'S UPSIDE-DOWN KICKING LEGS cleanly visible behind his cap!
            "keys": [
                C(0, [-1.55, 4.05, 1.15], [-0.65, 5.75, -6.2]),
                C(60, [-1.48, 4.12, 0.55], [-0.65, 5.82, -6.2], "easeOutSine"),
            ],
        },
        "actors": [
            # 0: Brian holding the basketball at chest-waist height, looking up then deadpan/shocked at the camera!
            {
                "character": "brianSocks", "pos": [-1.2, -5.0], "yaw": 4,
                "clips": [{"clip": "bbHold", "at": -20}],
                "faces": F((0, "smug"), (16, "surprised"), (32, "hollowShock")),
                "look": [0.0, 0.0],
                "blink": False,
            },
            # 1: Kyle STILL upside-down kicking frantically on the bent rim RIGHT BEHIND BRIAN'S HEAD!
            kyle_on_rim(),
            # 2: Josh far right staring up in disbelief
            {
                "character": "josh", "pos": [4.2, -9.2], "yaw": -155,
                "clips": [{"clip": "watchUp", "at": -20}],
                "faces": F((0, "hollowShock")),
            },
        ],
        "vfx": [
            {"type": "outdoorHoop", "pos": HOOP_POS, "radius": 1.28, "sag": F((0, 26.0))},
            # Basketball held cleanly in Brian's hands (waist-chest height so it never covers his face!)
            {"type": "basketball", "radius": 0.54, "keys": [{"f": 0, "pos": [-1.12, 3.05, -4.08]}]},
            stuck_slide1(),
            stuck_slide2(),
            stuck_bottle(),
            stuck_bag(),
            stuck_bench(),
        ],
    }, {"shock_sting": 16})

    return shots, events, cur


def main():
    cast = make_cast()
    shots, events, total_frames = build_shots()
    (PROJ / "cast.json").write_text(json.dumps(cast, indent=2), encoding="utf-8")
    (PROJ / "events.json").write_text(
        json.dumps({"fps": FPS, "total_frames": total_frames, "total_sec": round(total_frames / FPS, 3), "events": events}, indent=2),
        encoding="utf-8",
    )

    final_doc = {
        "shots": {"fps": FPS, "width": 720, "height": 1280, "shots": shots, "cast": cast},
        "captions": [],
    }
    audio_path = ROOT / "public" / "funny-stuck-ball_roblox_audio.wav"
    if audio_path.exists():
        final_doc["audio"] = "funny-stuck-ball_roblox_audio.wav"

    (PROJ / "final.json").write_text(json.dumps(final_doc, indent=2), encoding="utf-8")
    print(f"wrote final.json: {len(shots)} shots, {total_frames} frames ({total_frames / FPS:.2f} s)")

    if "--board" in sys.argv:
        # 16 curated key frames across all 7 shots (4x4 board covering every single beat, 25% & 85% + peak impacts!)
        picks = [
            (0, 12, "s1_run"), (0, 31, "s1_jump_peak"),
            (1, 21, "s2_kick"), (1, 35, "s2_catch"), (1, 60, "s2_windup"),
            (2, 18, "s3_smack_kyle"), (2, 42, "s3_slide_stuck"),
            (3, 18, "s4_slide2"), (3, 45, "s4_bag_bottle"), (3, 69, "s4_bench_stuck"),
            (4, 34, "s5_lift_kyle"), (4, 58, "s5_kyle_stuck"),
            (5, 10, "s6_rim_pile"), (5, 34, "s6_ball_bounce"),
            (6, 12, "s7_end_smug"), (6, 48, "s7_end_shock"),
        ]
        board_shots = []
        for si, lf, label in picks:
            s = copy.deepcopy(shots[si])
            s["id"] = label
            s["frames"] = 1
            s["startAt"] = lf
            board_shots.append(s)
        board_doc = {"shots": {"fps": FPS, "width": 720, "height": 1280, "shots": board_shots, "cast": cast}, "captions": []}
        (PROJ / "board.json").write_text(json.dumps(board_doc, indent=2), encoding="utf-8")
        print(f"wrote board.json: {len(board_shots)} frames (4x4)")


if __name__ == "__main__":
    main()
