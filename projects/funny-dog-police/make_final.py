"""Writes final.json (or board.json with --board) for the dog-police remix: the Roblox part only, 720x1280, 375 frames.
usage: python -I projects/funny-dog-police/make_final.py [--board]
The dog, the car and the riders follow GLOBAL motion functions (frame 0..375) that are sampled into each shot's local frames,
so every shot sees the same chase."""
import json, os, sys, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

# ---------------------------------------------------------------- global motion (frames 0..375 of the Roblox part)
DOG_Z, CAR_Z = 5.0, 0.5
RAMP_X0, LAUNCH = 97.0, 165
DX = [(0, 0), (60, 31), (105, 54), (150, 90), (165, 105), (195, 135), (255, 195), (400, 340)]
CAR_STOP = 124.5
CX = [(0, -8), (105, 53), (150, 84), (165, 95), (190, 115), (205, 122), (215, CAR_STOP), (400, CAR_STOP)]
def interp(tab, F): return float(np.interp(F, [a for a, _ in tab], [b for _, b in tab]))
def dog_x(F): return interp(DX, F)
def car_x(F): return interp(CX, F)
def dog_y(F):
    if F < 158: return 0.0
    if F < LAUNCH: u = (F - 158) / (LAUNCH - 158); return 1.1 * u * u * (3 - 2 * u)
    d = F - LAUNCH
    if d <= 90: return 1.1 + 0.25 * d + 0.0028 * d * d
    return 1.1 + 0.25 * 90 + 0.0028 * 8100 + 0.2 * (d - 90)
PITCH = [(0, 0), (157, 0), (162, 12), (167, 22), (185, 8), (210, -6), (400, -8)]
def dog_pitch(F): return interp(PITCH, F)
CPITCH = [(0, 0), (188, 0), (197, -4.5), (210, -3), (225, 0), (400, 0)]
def car_pitch(F): return interp(CPITCH, F)

def dog_keys(S, n, step=3):
    return [{"f": F - S, "pos": [round(dog_x(F), 3), round(dog_y(F), 3), DOG_Z], "pitch": round(dog_pitch(F), 2)} for F in range(S - 6, S + n + 9, step)]
def car_keys(S, n, step=3):
    return [{"f": F - S, "pos": [round(car_x(F), 3), 0, CAR_Z], "pitch": round(car_pitch(F), 2)} for F in range(S - 6, S + n + 9, step)]
def rider(ch, dz, S, n, faces, clips, y, prop=None, face_local=True, step=3, **kw):
    a = {"character": ch, "pos": [round(car_x(S) + 0.4, 3), CAR_Z + dz], "y": y, "yaw": 90, "faces": faces, "clips": clips,
         "path": [{"f": F - S, "pos": [round(car_x(F) + 0.4, 3), CAR_Z + dz]} for F in range(S, S + n + 1, step)]}
    if prop: a["prop"] = prop
    a.update(kw); return a
def lf(L): return [{"f": f, "v": v} for f, v in L]              # shot-local face list
def fl(S, L): return [{"f": F - S, "v": v} for F, v in L]          # global-frame face list -> shot-local

# dog faces (global frame, name)
DOG_FACES = [(0, "serious"), (62, "determined"), (108, "smirk"), (130, "cheeky"), (152, "determined"), (168, "wow"), (182, "happy"), (212, "silly"), (250, "cheeky")]
DOG_LOOK = [(0, [0, 0]), (104, [0.9, 0]), (146, [0, 0]), (165, [0, -0.5]), (200, [0, 0])]
def dog_fx(S, n, **kw):
    d = {"type": "dogCyclist", "keys": dog_keys(S, n), "smooth": False, "faces": fl(S, DOG_FACES), "looks": [{"f": F - S, "v": v} for F, v in DOG_LOOK],
         "propOpen": LAUNCH + 2 - S, "cadence": 0.62}
    d.update(kw); return d
def car_fx(S, n, **kw):
    d = {"type": "policeCar", "keys": car_keys(S, n), "smooth": False, "flash": 3, "glow": 22, "brake": [190 - S, 222 - S]}
    d.update(kw); return d
def lines_fx(S, n, a, b, **kw):
    d = {"type": "speedLines", "keys": dog_keys(S, n), "smooth": False, "from": a - S, "to": b - S, "count": 22, "rel": 1.6}
    d.update(kw); return d
def kframes(S, n, fn, step=6): return [dict(fn(F), f=F - S) for F in range(S, S + n + 1, step)]

shots = []
def add_shot(id, S, n, actors, cam_keys, fov, vfx, focus=None, **kw):
    sh = shot(id, n, actors, cam(cam_keys, fov), vfx=vfx, shadow={"focus": focus or [dog_x(S + n // 2), 3, 3], "extent": 34}, **kw)
    shots.append(sh)

# ---------------------------------------------------------------- 1. wide oblique, the dog pedals with the police car right behind (F 0-60)
S, n = 0, 60
add_shot("s1_wide", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "confident")]), [{"clip": "sitDrive", "at": 0}], 0.1), rider("kyleCop", -1.35, S, n, lf([(0, "confident")]), [{"clip": "sitDrive", "at": 0}], -0.2)],
    kframes(S, n, lambda F: {"pos": [round(dog_x(F) - 14, 2), 4.4, 17.2], "target": [round(dog_x(F) + 4, 2), 3.3, 3.0]}, 20), 56,
    [dog_fx(S, n), car_fx(S, n), lines_fx(S, n, 6, 60, y0=0.4, spread=[3, 2.5, 2.2], count=14, length=3), {"type": "smokeTrail", "keys": dog_keys(S, n), "smooth": False, "from": 0, "to": 55, "gap": 3, "size": 1.3, "grow": 1.4, "rise": 1, "opacity": 0.28, "offset": [-3.2, 0.3, 0]}])

# ---------------------------------------------------------------- 2. detail: paws on the pedals, the wheel spins (F 60-105)
S, n = 60, 45
add_shot("s2_pedals", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "confident")]), [{"clip": "sitDrive", "at": 0}], 0.1), rider("kyleCop", -1.35, S, n, lf([(0, "confident")]), [{"clip": "sitDrive", "at": 0}], -0.2)],
    kframes(S, n, lambda F: {"pos": [round(dog_x(F) + 5.5, 2), 2.2 + 0.4 * (F - S) / n, 17.0], "target": [round(dog_x(F) - 0.4, 2), 3.5, 5.0]}, 15), 44,
    [dog_fx(S, n), car_fx(S, n), lines_fx(S, n, 60, 105, y0=0.3, spread=[2.5, 2, 1.8], count=10, length=2.5), {"type": "smokeTrail", "keys": dog_keys(S, n), "smooth": False, "from": 0, "to": 45, "gap": 2, "size": 1.5, "grow": 1.6, "rise": 1.2, "opacity": 0.3, "offset": [-3.0, 0.3, 0]}])

# ---------------------------------------------------------------- 3. the police car and the dog side by side: Brian shouts, the dog smirks (F 105-150)
S, n = 105, 45
def mid(F): return (dog_x(F) + car_x(F) + 4) / 2
add_shot("s3_side", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "confident"), (6, "scream")]), [{"clip": "sitShout", "at": 4}], 0.1, prop="megaphone"), rider("kyleCop", -1.35, S, n, lf([(0, "confident"), (20, "worried")]), [{"clip": "sitDrive", "at": 0}], -0.2)],
    kframes(S, n, lambda F: {"pos": [round(mid(F) + 17, 2), 4.3, 11.5], "target": [round(mid(F), 2), 4.0, 2.6]}, 15), 47,
    [dog_fx(S, n), car_fx(S, n), lines_fx(S, n, 105, 150, y0=0.4, spread=[3, 3.5, 2.4], count=16, length=3), {"type": "smokeTrail", "keys": dog_keys(S, n), "smooth": False, "from": 0, "to": 45, "gap": 2, "size": 1.7, "grow": 1.6, "rise": 1.2, "opacity": 0.3, "offset": [-3.0, 0.3, 0]}])

# ---------------------------------------------------------------- 4. low camera at the ramp: the bike launches, the propeller pops (F 150-195)
S, n = 150, 45
RAMP = {"type": "props", "items": [{"shape": "box", "pos": [RAMP_X0 + 4.3, 0.2, DOG_Z], "size": [9.0, 0.5, 5.0], "color": "#c9a45c", "rotZ": 7.5},
                                    {"shape": "box", "pos": [RAMP_X0 + 8.2, -0.05, DOG_Z], "size": [0.8, 0.2, 5.0], "color": "#8a6c32"}]}
add_shot("s4_ramp", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "scream"), (22, "hollowShock")]), [{"clip": "sitShout", "at": -20}], 0.1, prop="megaphone"), rider("kyleCop", -1.35, S, n, lf([(0, "worried"), (22, "hollowShock")]), [{"clip": "sitDrive", "at": 0}], -0.2)],
    kframes(S, n, lambda F: {"pos": [round(101 + 0.12 * (F - S), 2), 1.8, 17.3], "target": [round(95 + 0.85 * (dog_x(F) - 95) + 2, 2), round(2.6 + 0.7 * dog_y(F), 2), 5.0]}, 5), 58,
    [dog_fx(S, n), car_fx(S, n), RAMP, lines_fx(S, n, 150, 172, y0=0.4, spread=[3, 3, 2.4], count=14, length=3),
     {"type": "smokeTrail", "keys": dog_keys(S, n), "smooth": False, "from": 0, "to": 16, "gap": 2, "size": 1.8, "grow": 1.8, "rise": 1.2, "opacity": 0.3, "offset": [-3.0, 0.3, 0]}])

# ---------------------------------------------------------------- 5. the dog flies over the avenue, the car brakes with smoke, a bird dodges (F 195-255)
S, n = 195, 60
def cam5(F):
    sm = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, t)))
    w = 0.85 * sm((F - S) / 60)                              # from the braking car to the dog far up the road
    cx, cy = car_x(F) + 3.0, 3.0
    return {"pos": [round(100 + 0.1 * (F - S), 2), 3.4, 9.5],
            "target": [round(cx * (1 - w) + dog_x(F) * w, 2), round(cy * (1 - w) + dog_y(F) * w, 2), 3.0]}
add_shot("s5_fly", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "hollowShock")]), [{"clip": "sitShout", "at": -20}], 0.1, prop="megaphone"), rider("kyleCop", -1.35, S, n, lf([(0, "hollowShock")]), [{"clip": "sitDrive", "at": 0}], -0.2)],
    kframes(S, n, cam5, 3), 56,
    [dog_fx(S, n), car_fx(S, n),
     {"type": "smokeTrail", "keys": car_keys(S, n), "smooth": False, "from": 188 - S, "to": 222 - S, "gap": 1.5, "size": 3.2, "grow": 2.6, "rise": 2.2, "opacity": 0.6, "offset": [-4.2, 0.35, 2.6], "color": "#e4e2de"},
     {"type": "smokeTrail", "keys": car_keys(S, n), "smooth": False, "from": 188 - S, "to": 222 - S, "gap": 1.5, "size": 3.2, "grow": 2.6, "rise": 2.2, "opacity": 0.6, "offset": [-4.2, 0.35, -2.6], "color": "#e4e2de"},
     {"type": "bird", "keys": [{"f": 4, "pos": [182, 22.0, 6.0]}, {"f": 50, "pos": [138, 27.0, 6.0]}, {"f": 80, "pos": [138, 27.0, 6.0]}], "smooth": False, "scale": 1.6}],
    focus=[118, 3, 3])

# ---------------------------------------------------------------- 6. in front of the stopped car: the two cops look up (F 255-300)
S, n = 255, 45
add_shot("s6_cops", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "hollowShock")]), [{"clip": "sitLookUp", "at": 0}], 0.1), rider("kyleCop", -1.35, S, n, lf([(0, "worried"), (10, "hollowShock")]), [{"clip": "sitLookUp", "at": 6}], -0.2)],
    [{"f": 0, "pos": [CAR_STOP + 16.5, 4.6, 5.5], "target": [CAR_STOP + 0.3, 4.5, 0.7]}, {"f": 44, "pos": [CAR_STOP + 14.5, 4.4, 4.6], "target": [CAR_STOP + 0.3, 4.5, 0.7]}], 42,
    [car_fx(S, n, brake=[1e9, 1e9])], focus=[CAR_STOP, 3, 1])

# ---------------------------------------------------------------- 7. Brian's reaction, held (F 300-375)
S, n = 300, 75
add_shot("s7_close", S, n,
    [rider("brianCop", 1.35, S, n, lf([(0, "hollowShock"), (22, "surprised")]), [{"clip": "sitReact", "at": 0}], 0.1, look=[0.03, -0.045]), rider("kyleCop", -1.35, S, n, lf([(0, "hollowShock")]), [{"clip": "sitLookUp", "at": -10}], -0.2)],
    [{"f": 0, "pos": [CAR_STOP + 1.7, 4.95, 8.8], "target": [CAR_STOP + 0.7, 4.8, 1.85]}, {"f": 74, "pos": [CAR_STOP + 1.4, 4.9, 7.2], "target": [CAR_STOP + 0.7, 4.8, 1.85]}], 26,
    [car_fx(S, n, brake=[1e9, 1e9])], focus=[CAR_STOP, 3, 1])

if "--board" in sys.argv:
    tiles = []
    for sh in shots:
        for u in (0.25, 0.85):
            t = copy.deepcopy(sh); t["frames"] = 1; t["startAt"] = int(round(u * (sh["frames"] - 1))); t["id"] += f"_{t['startAt']}"; tiles.append(t)
    shots = tiles
total = sum(s["frames"] for s in shots)
out = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": CAST}, "captions": []}
if "--board" not in sys.argv and os.path.exists(os.path.join(D, "..", "..", "public", "dogpolice_roblox_audio.wav")): out["audio"] = "dogpolice_roblox_audio.wav"
json.dump(out, open(os.path.join(D, "board.json" if "--board" in sys.argv else "final.json"), "w"), indent=1)
print(f"{len(shots)} shots, {total} frames = {total / 30:.2f} s")
