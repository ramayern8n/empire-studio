"""Generator for funny-my-precious ("My Precious Keychains — Brian Strapped To The SUV Roof").
Writes cast.json, final.json, events.json (and board.json with --board).
Follows Empire Cinema graphics standard: CINEMA_INDOOR + CINEMA_DAY (AgX + PMREM HDRI + PBR sets + cinemaAvatar).
Usage: python projects/funny-my-precious/make_final.py [--board]
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAST_PATH = os.path.join(STUDIO, "data", "cast.json")
FPS = 30


def build_cast():
    base = json.load(open(CAST_PATH, encoding="utf-8"))
    return {
        "brian": copy.deepcopy(base["brian"]),
        "nana": copy.deepcopy(base["nana"]),
    }


def make_shots():
    shots = []

    # ---- S1: ew_keychain (0.00 - 1.80 s, 54 frames) ----
    # Tight close-up on Brian inside BIG DEAL MART. Nana's hand dangles a single red-strapped Halloween
    # pumpkin keychain ("SPOOKY") cleanly in the right third beside Brian's cheek. Brian looks sideways RIGHT
    # at it unimpressed, then recoils away with scrunched face & tongue out ("Ewww!").
    shots.append({
        "id": "s1_ew_keychain",
        "frames": 54,
        "set": "keychainStore",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [0.0, 3.6, 0.0], "extent": 14},
        "actors": [
            {
                "character": "brian",
                "pos": [-0.20, 0.0],
                "y": 0.0,
                "yaw": 0,
                "clips": [{"clip": "ewRecoil", "at": -10}],
                "faces": [
                    {"f": 0, "v": "doneStare"},
                    {"f": 18, "v": "ewDisgust"},
                ],
                "look": [0.055, 0.006],
                "blink": False,
            },
        ],
        "camera": {
            "fov": 35,
            "keys": [
                {"f": 0, "pos": [0.22, 4.78, 6.85], "target": [0.18, 4.56, 0.15]},
                {"f": 53, "pos": [0.18, 4.76, 6.40], "target": [0.15, 4.55, 0.15], "ease": "easeOutSine"},
            ],
        },
        "vfx": [
            # Nana's sculpted hand entering from frame-right pinching the silver keyring
            {
                "type": "povHand",
                "sleeve": "#b8506a",
                "scale": 0.62,
                "closeAt": -1,
                "keys": [
                    {"f": 0, "pos": [1.14, 5.42, 0.92], "rot": [12, 18, -28]},
                    {"f": 26, "pos": [1.08, 5.46, 0.94], "rot": [10, 18, -24], "ease": "easeInOutSine"},
                    {"f": 53, "pos": [1.14, 5.40, 0.92], "rot": [12, 18, -28], "ease": "easeInOutSine"},
                ],
            },
            # Glossy 3D Halloween pumpkin keychain dangling 100% inside frame beside Brian's cheek
            {
                "type": "pumpkinKeychain",
                "scale": 0.88,
                "swingAmp": 7,
                "swingFreq": 0.24,
                "keys": [
                    {"f": 0, "pos": [0.84, 5.34, 0.88], "rot": [0, -14, 0]},
                    {"f": 26, "pos": [0.78, 5.38, 0.90], "rot": [0, -12, 0], "ease": "easeInOutSine"},
                    {"f": 53, "pos": [0.84, 5.32, 0.88], "rot": [0, -14, 0], "ease": "easeInOutSine"},
                ],
            },
        ],
    })

    # ---- S2: heavenly_rack (1.80 - 3.90 s, 63 frames) ----
    # Wide-medium aisle shot! On viewer-left stands the gleaming 4-tier rotating Keychain Display Rack
    # ("KEYCHAINS $1.99" 100% visible!) bathed in golden angelic light rays & sparkling motes.
    # Brian spots it with starry amazed eyes, walks eagerly over, and wraps BOTH arms around the whole rack
    # at a clean 3/4 angle so his blissful face beams straight toward camera while Nana watches!
    shots.append({
        "id": "s2_heavenly_rack",
        "frames": 63,
        "set": "keychainStore",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [-0.3, 3.8, 0.0], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [0.70, 0.20],
                "y": 0.0,
                "path": [
                    {"f": 0, "pos": [0.70, 0.20]},
                    {"f": 18, "pos": [0.70, 0.20]},
                    {"f": 38, "pos": [-0.95, 0.35]},
                    {"f": 62, "pos": [-0.95, 0.35]},
                ],
                "yawKeys": [
                    {"f": 0, "v": -12},
                    {"f": 16, "v": -38, "ease": "easeOutSine"},
                    {"f": 38, "v": -46, "ease": "easeInOutSine"},
                    {"f": 62, "v": -46},
                ],
                "clips": [
                    {"clip": "spotRackAwe", "at": -10},
                    {"clip": "walk", "at": 18},
                    {"clip": "hugRack", "at": 36},
                ],
                "faces": [
                    {"f": 0, "v": "surprised"},
                    {"f": 5, "v": "amazed"},
                    {"f": 38, "v": "happyArcs"},
                    {"f": 49, "v": "smug"},
                ],
                "look": [-0.040, 0.0],
            },
            {
                "character": "nana",
                "pos": [2.35, 0.75],
                "y": 0.0,
                "yaw": -36,
                "clips": [{"clip": "nanaHoldKeychain", "at": -10}],
                "faces": [
                    {"f": 0, "v": "calm"},
                    {"f": 22, "v": "surprised"},
                    {"f": 44, "v": "doneStare"},
                ],
                "look": [-0.038, 0.0],
            },
        ],
        "camera": {
            "fov": 45,
            "keys": [
                {"f": 0, "pos": [0.25, 4.65, 13.8], "target": [-0.15, 4.10, -0.10]},
                {"f": 62, "pos": [0.05, 4.55, 12.6], "target": [-0.25, 4.15, -0.05], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "keychainRack",
                "pos": [-2.35, 0.0, -0.10],
                "spinKeys": [{"f": 0, "v": 0}, {"f": 38, "v": 52, "ease": "linear"}, {"f": 62, "v": 66, "ease": "easeOutSine"}],
                "wobbleKeys": [{"f": 0, "v": 0.14}, {"f": 36, "v": 0.14}, {"f": 40, "v": 1.15, "ease": "snap"}, {"f": 62, "v": 0.35, "ease": "easeOutSine"}],
            },
            {
                "type": "angelicRays",
                "pos": [-2.35, 4.4, -0.35],
                "opacityKeys": [{"f": 0, "v": 0.0}, {"f": 6, "v": 1.0, "ease": "easeOutSine"}, {"f": 38, "v": 0.95}, {"f": 60, "v": 0.15, "ease": "easeInOutSine"}],
            },
            {
                "type": "pumpkinKeychain",
                "handOf": 1,
                "hands": "R",
                "handOffset": [0.0, -0.08, 0.06],
                "scale": 0.72,
                "swingAmp": 6,
                "swingFreq": 0.22,
            },
        ],
    })

    # ---- S3: were_leaving (3.90 - 6.60 s, 81 frames) ----
    # Nana steps right behind Brian, grips his shoulders ("We're leaving."), and leans WAY back pulling him!
    # Brian screams "NOOOOO!!" and clings tight — tilting and lifting the ENTIRE metal keychain rack off the floor!
    # All three (tilting rack + screaming Brian + pulling Nana) stay 100% cleanly framed inside 9:16!
    shots.append({
        "id": "s3_were_leaving",
        "frames": 81,
        "set": "keychainStore",
        "look": "CINEMA_INDOOR",
        "motionBlur": "off",
        "shadow": {"focus": [-0.5, 3.8, 0.0], "extent": 18},
        "actors": [
            {
                "character": "brian",
                "pos": [-0.95, 0.35],
                "y": 0.0,
                "yaw": -50,
                "path": [
                    {"f": 0, "pos": [-0.95, 0.35], "y": 0.0},
                    {"f": 32, "pos": [-0.95, 0.35], "y": 0.0},
                    {"f": 62, "pos": [-0.15, 0.45], "y": 0.14},
                    {"f": 80, "pos": [-0.06, 0.48], "y": 0.16},
                ],
                "clips": [{"clip": "brianClingTug", "at": -10}],
                "faces": [
                    {"f": 0, "v": "happyArcs"},
                    {"f": 22, "v": "hollowShock"},
                    {"f": 33, "v": "noScream"},
                ],
                "talk": [[34, 78]],
                "blink": False,
            },
            {
                "character": "nana",
                "pos": [0.42, 0.55],
                "y": 0.0,
                "yaw": -78,
                "path": [
                    {"f": 0, "pos": [0.42, 0.55], "y": 0.0},
                    {"f": 32, "pos": [0.42, 0.55], "y": 0.0},
                    {"f": 62, "pos": [1.34, 0.68], "y": 0.0},
                    {"f": 80, "pos": [1.44, 0.70], "y": 0.0},
                ],
                "clips": [{"clip": "nanaPullBack", "at": -10}],
                "faces": [
                    {"f": 0, "v": "angryFrown"},
                    {"f": 34, "v": "grittedAngry"},
                ],
                "talk": [[4, 32]],
            },
        ],
        "camera": {
            "fov": 44,
            "keys": [
                {"f": 0, "pos": [0.35, 4.45, 13.2], "target": [-0.35, 4.15, 0.05]},
                {"f": 32, "pos": [0.45, 4.42, 12.9], "target": [-0.25, 4.18, 0.05], "ease": "easeOutSine"},
                {"f": 80, "pos": [0.95, 4.40, 12.6], "target": [0.15, 4.25, 0.08], "ease": "easeInOutSine"},
            ],
            "shake": [{"f0": 34, "f1": 74, "ampDeg": [0.38, 0.28], "mode": "random", "decay": 0.15}],
        },
        "vfx": [
            {
                "type": "keychainRack",
                "keys": [
                    {"f": 0, "pos": [-2.35, 0.0, -0.10], "rot": [0, 0, 0]},
                    {"f": 32, "pos": [-2.35, 0.0, -0.10], "rot": [0, 0, 0]},
                    {"f": 62, "pos": [-1.52, 0.70, 0.02], "rot": [0, 0, -17], "ease": "easeOutSine"},
                    {"f": 80, "pos": [-1.42, 0.76, 0.04], "rot": [0, 0, -18], "ease": "easeInOutSine"},
                ],
                "spinKeys": [{"f": 0, "v": 66}, {"f": 32, "v": 70}, {"f": 80, "v": 105, "ease": "easeOutSine"}],
                "wobbleKeys": [{"f": 0, "v": 0.25}, {"f": 32, "v": 0.35}, {"f": 38, "v": 1.85, "ease": "snap"}, {"f": 80, "v": 1.35}],
            },
        ],
    })

    # ---- S4: suv_roof_reveal (6.60 - 9.50 s, 87 frames) ----
    # HARD CUT OUTSIDE in bright golden CINEMA_DAY sunlight!
    # Full glossy ruby-red SUV (wheels spinning on asphalt!) speeds down the boulevard outside BIG DEAL MART
    # while dappled tree shadows race across the wall & car! Exhausted Nana drives; the rejected pumpkin keychain
    # dangles sadly off the side mirror; and STRAPPED ONTO THE ROOF RACK is the ENTIRE keychain rack with BRIAN
    # lying belly-down on top of it grinning triumphantly!
    shots.append({
        "id": "s4_suv_roof_reveal",
        "frames": 87,
        "set": "storeParkingRoad",
        "setParams": {"zMin": -240, "zMax": 60},
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [2.4, 4.5, -22.0], "extent": 44},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "attach": {
                    "to": "roofBrian",
                    "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}],
                },
                "clips": [{"clip": "roofHugRide", "at": -10}],
                "faces": [
                    {"f": 0, "v": "bigHappy"},
                    {"f": 46, "v": "smug"},
                ],
                "look": [0.0, 0.012],
            },
            {
                "character": "nana",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "attach": {
                    "to": "driver",
                    "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}],
                },
                "clips": [{"clip": "driveTired", "at": -10}],
                "faces": [{"f": 0, "v": "doneStare"}],
            },
        ],
        "camera": {
            "fov": 44,
            "attach": "suvRig",
            "keys": [
                {"f": 0, "pos": [-14.4, 6.2, -13.8], "target": [0.0, 5.15, 0.5]},
                {"f": 86, "pos": [-11.5, 8.2, -10.5], "target": [0.0, 6.85, 0.3], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "empireSuv",
                "color": "#b81a22",
                "accentColor": "#262b34",
                "wheelSpin": 1.0,
                "keys": [
                    {"f": 0, "pos": [2.4, 0.0, 26.0], "rot": [0, 0, 0]},
                    {"f": 86, "pos": [2.4, 0.0, -68.0], "rot": [0, 0, 0], "ease": "linear"},
                ],
                "bounce": [
                    {"f": 0, "v": 0.0},
                    {"f": 22, "v": 0.07, "ease": "easeInOutSine"},
                    {"f": 44, "v": -0.02, "ease": "easeInOutSine"},
                    {"f": 66, "v": 0.06, "ease": "easeInOutSine"},
                    {"f": 86, "v": 0.0, "ease": "easeInOutSine"},
                ],
            },
            {
                "type": "keychainRack",
                "attach": "roofRack",
                "straps": True,
                "flipSign": True,
                "hangGravityX": 90,
                "scale": 0.94,
                "keys": [{"f": 0, "pos": [0.0, 1.08, 3.45], "rot": [-90, 0, 0]}],
                "spinKeys": [{"f": 0, "v": 15}, {"f": 86, "v": 34, "ease": "linear"}],
                "wobbleKeys": [{"f": 0, "v": 1.15}, {"f": 86, "v": 1.05}],
            },
            # Hilarious callback: the single rejected pumpkin keychain dangling sadly off the side mirror!
            {
                "type": "pumpkinKeychain",
                "attach": "mirrorL",
                "scale": 0.78,
                "windPitch": 38,
                "swingAmp": 14,
                "swingFreq": 0.52,
                "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 90, 0]}],
            },
        ],
    })

    # ---- S5: my_precious (9.50 - 12.20 s, 81 frames) ----
    # Iconic held reaction close-up on the moving SUV roof!
    # Brian's ENTIRE head, backwards purple ES cap, half-lidded `preciousSmug` eyes, smiling whispering mouth,
    # petting hands, AND the pile of gleaming colorful keychains fill the portrait frame cleanly!
    shots.append({
        "id": "s5_my_precious",
        "frames": 81,
        "set": "storeParkingRoad",
        "setParams": {"zMin": -240, "zMax": 60},
        "look": "CINEMA_DAY",
        "motionBlur": "off",
        "shadow": {"focus": [2.4, 8.5, -108.0], "extent": 44},
        "actors": [
            {
                "character": "brian",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "attach": {
                    "to": "roofBrian",
                    "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}],
                },
                "clips": [{"clip": "roofPetPrecious", "at": -10}],
                "faces": [
                    {"f": 0, "v": "preciousSmug"},
                    {"f": 66, "v": "smug"},
                ],
                "talk": [[10, 35], [39, 68]],
                "look": [0.0, 0.028],
            },
            {
                "character": "nana",
                "pos": [0.0, 0.0],
                "yaw": 0,
                "attach": {
                    "to": "driver",
                    "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}],
                },
                "clips": [{"clip": "driveTired", "at": -10}],
                "faces": [{"f": 0, "v": "doneStare"}],
            },
        ],
        "camera": {
            "fov": 36,
            "attach": "suvRig",
            "keys": [
                {"f": 0, "pos": [-2.90, 11.70, -7.15], "target": [0.0, 10.02, -0.95]},
                {"f": 80, "pos": [-2.55, 11.55, -6.50], "target": [0.0, 10.08, -1.05], "ease": "easeInOutSine"},
            ],
        },
        "vfx": [
            {
                "type": "empireSuv",
                "color": "#b81a22",
                "accentColor": "#262b34",
                "wheelSpin": 1.0,
                "keys": [
                    {"f": 0, "pos": [2.4, 0.0, -68.0], "rot": [0, 0, 0]},
                    {"f": 80, "pos": [2.4, 0.0, -155.0], "rot": [0, 0, 0], "ease": "linear"},
                ],
                "bounce": [
                    {"f": 0, "v": 0.0},
                    {"f": 26, "v": 0.04, "ease": "easeInOutSine"},
                    {"f": 54, "v": -0.02, "ease": "easeInOutSine"},
                    {"f": 80, "v": 0.02, "ease": "easeInOutSine"},
                ],
            },
            {
                "type": "keychainRack",
                "attach": "roofRack",
                "straps": True,
                "flipSign": True,
                "hangGravityX": 90,
                "scale": 0.94,
                "keys": [{"f": 0, "pos": [0.0, 1.08, 3.45], "rot": [-90, 0, 0]}],
                "spinKeys": [{"f": 0, "v": 34}, {"f": 80, "v": 52, "ease": "linear"}],
                "wobbleKeys": [{"f": 0, "v": 0.72}, {"f": 80, "v": 0.65}],
            },
            {
                "type": "pumpkinKeychain",
                "attach": "mirrorL",
                "scale": 0.78,
                "windPitch": 38,
                "swingAmp": 14,
                "swingFreq": 0.52,
                "keys": [{"f": 0, "pos": [0.0, 0.0, 0.0], "rot": [0, 90, 0]}],
            },
        ],
    })

    return shots


def main():
    board = "--board" in sys.argv
    cast = build_cast()
    shots = make_shots()

    total_frames = sum(s["frames"] for s in shots)
    offsets = {}
    acc = 0
    for s in shots:
        offsets[s["id"]] = acc
        acc += s["frames"]

    # Frame-exact event marks for synced audio mixing!
    events = {
        "fps": FPS,
        "total_frames": total_frames,
        "total_s": round(total_frames / FPS, 4),
        "shot_starts": offsets,
        "marks": {
            "ew_start": offsets["s1_ew_keychain"] + 18,
            "choir_aaah": offsets["s2_heavenly_rack"] + 3,
            "hug_jingle": offsets["s2_heavenly_rack"] + 37,
            "nana_leaving": offsets["s3_were_leaving"] + 4,
            "brian_nooo": offsets["s3_were_leaving"] + 34,
            "rack_lift_jingle": offsets["s3_were_leaving"] + 38,
            "hallelujah_drop": offsets["s4_suv_roof_reveal"] + 0,
            "roof_jingle_1": offsets["s4_suv_roof_reveal"] + 46,
            "roof_jingle_2": offsets["s5_my_precious"] + 0,
            "my_precious_line": offsets["s5_my_precious"] + 10,
        },
    }

    with open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8") as f:
        json.dump(cast, f, indent=2)
    with open(os.path.join(HERE, "events.json"), "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)

    if board:
        bshots = []
        for s in shots:
            n = s["frames"]
            for frac, tag in [(0.22, "a"), (0.82, "b")]:
                c = copy.deepcopy(s)
                c["id"] = f"{s['id']}_{tag}"
                c["startAt"] = max(0, min(n - 1, int(round(n * frac))))
                c["frames"] = 1
                bshots.append(c)
        payload = {
            "shots": {"fps": FPS, "width": 720, "height": 1280, "shots": bshots, "cast": cast},
            "captions": [],
        }
        with open(os.path.join(HERE, "board.json"), "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"wrote board.json ({len(bshots)} tiles)")
    else:
        payload = {
            "shots": {"fps": FPS, "width": 720, "height": 1280, "shots": shots, "cast": cast},
            "captions": [],
            "audio": "funny-my-precious_roblox_audio.wav",
        }
        with open(os.path.join(HERE, "final.json"), "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"wrote final.json ({len(shots)} shots, {total_frames} frames = {total_frames / FPS:.2f}s)")


if __name__ == "__main__":
    main()
