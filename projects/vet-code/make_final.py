"""vet-code: "Brian's Vet Escape" (remix of the friend's "Never say vet in front of your dog" clip) on the CODE route (Remotion + Three.js).
Same 9-shot plan as the Blender version (ideias/gancho-vet/plano_producao.md), same Sculta .glb props. Roblox part only: 381 frames @ 30 fps.
The real clip (0-2.9 s) and the audio are joined later by remix_assemble.sh.
Usage: python projects/vet-code/make_final.py [--board]     then render_parts.py ... --scale 1.5
All world numbers are studs. The car heads toward -X, its right side (the door that comes off) faces the camera side (+Z).
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
LOOK = "CINEMA_DAY_HDRI"
K = 5.0          # studs per metre for the car, door and dog (Brian is scaled to sit inside it)
CZ = -3.0        # car lane centre (z)
V = 0.45         # car speed, studs per frame
BS = 0.80        # Brian's scale

POST = {"toneMapping": "agx", "exposure": 1.0, "bloom": {"strength": 0.08, "radius": 0.5, "threshold": 1.1}, "ao": {"radius": 0.7, "intensity": 1.1},
        "grade": {"saturation": 1.08, "contrast": 1.08, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.97], "gamma": 1.0, "vignette": 0.18}, "grain": 0.03}

def dof(focus, aperture=0.0008, maxblur=0.012):
    p = copy.deepcopy(POST); p["dof"] = {"focus": focus, "aperture": aperture, "maxblur": maxblur}; return {"post": p}

def rot_y(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); x, y, z = v
    return (x * c + z * s, y, -x * s + z * c)

def car_w(local_m, cx):
    """car-local metres (x right, y up, z forward) -> world studs for a car at x = cx heading -X"""
    x, y, z = local_m
    wx, wy, wz = rot_y((x * K, y * K, z * K), -90)
    return [round(cx + wx, 3), round(wy, 3), round(CZ + wz, 3)]

def glb(name, **kw):
    d = {"type": "glb", "glb": name}; d.update(kw); return d

def lin(keys):
    for k in keys: k.setdefault("ease", "linear")
    return keys

# ---------- props that sit in the world ----------
def signs():
    return [glb("prop_sign_vet_clinic.glb", pos=[-40, 8.2, -14.2], rot=[0, 0, 0], scale=4.6),
            glb("prop_sign_adopt_shop.glb", pos=[-56, 8.2, -14.2], rot=[0, 0, 0], scale=4.6)]

def sparks_trail(sx0, N, z=3.2, y=0.35, step=3, count=22):
    """yellow sparks scraping off the door's trailing edge: one short-lived emitter every `step` frames along the door's path (the effect has a fixed position)"""
    out = []
    for f in range(0, N, step):
        out.append({"type": "sparks", "pos": [round(sx0 - V * f + 2.6, 3), y, z], "count": count, "life": 10, "speed": 0.35, "size": 5, "light": 0, "dir": [1, 0.9, 0.1],
                    "rateKeys": [{"f": max(0, f - 1), "v": 0}, {"f": f, "v": 1}, {"f": f + step, "v": 0}]})
    return out

def audience(f0, f1):
    """bunny, ginger cat and unicorn on the ADOPT ME pavement: they turn their whole body toward the surfing dog while it passes"""
    out = []
    for name, x in [("pet_adoptme_bunny.glb", -61), ("pet_adoptme_ginger_cat.glb", -56), ("pet_adoptme_unicorn.glb", -51)]:
        out.append(glb(name, scale=5.0, keys=lin([{"f": 0, "pos": [x, 0.35, -9.4], "rot": [0, -35, 0]}, {"f": f0, "pos": [x, 0.35, -9.4], "rot": [0, -35, 0]},
                                                   {"f": f1, "pos": [x, 0.35, -9.4], "rot": [0, 55, 0]}])))
    return out

def car(x0, frames, v=V, doorless=False):
    return glb("prop_hatch_car_red.glb", scale=K, extras="vetCarInterior", keys=lin([{"f": 0, "pos": [x0, 0, CZ], "rot": [0, -90, 0]}, {"f": frames, "pos": [x0 - v * frames, 0, CZ], "rot": [0, -90, 0]}]))

def door_closed(x0, frames, v=V):
    hinge = (0.82, 0.0, -0.075)
    return glb("prop_car_door_red.glb", scale=K, keys=lin([{"f": 0, "pos": car_w(hinge, x0), "rot": [0, -90, 0]}, {"f": frames, "pos": car_w(hinge, x0 - v * frames), "rot": [0, -90, 0]}]))

def inside_props(x0, frames, v=V, bone=True):
    """plush bone on the back seat, potion in the door pocket (while the door is on)"""
    out = []
    if bone: out.append(glb("prop_plush_bone.glb", scale=K, keys=lin([{"f": 0, "pos": car_w((-0.30, 0.66, -0.60), x0), "rot": [0, -90 + 20, 0]},
                                                              {"f": frames, "pos": car_w((-0.30, 0.66, -0.60), x0 - v * frames), "rot": [0, -90 + 20, 0]}])))
    return out

# ---------- the dog: pupDog "red" (lean red-brown dog with tall ears, like the clip's chihuahua; the same engine dog as the approved funny-dog-candles) ----------
DOG_S = 0.7   # stands 4.3 studs at the head: fits on the bench inside the car

def pup(keys, yaw, faces, head=None, roll=None, wag=None, shades=None, scale=DOG_S, kind="red"):
    """keys [{f,pos,ease}] feet position in world; yaw/head/roll/wag [{f,v}] in degrees; faces [{f,v}] from PUP_FACES (serious curious wow happy cheeky scared effort proud)"""
    d = {"type": "pupDog", "kind": kind, "scale": scale, "keys": keys, "yaw": yaw, "faces": faces}
    if head: d["headYaw"] = head
    if roll: d["headRoll"] = roll
    if wag: d["wag"] = wag
    if shades is not None: d["shades"] = shades
    return d

# ---------- Brian in the driver's seat ----------
def brian(x0, frames, v=V, by=3.0, faces=None, talk=None, clips=None, yaw=-90, scale=BS):
    sx, _, sz = car_w((-0.42, 0.0, 0.25), x0)
    d = {"character": "brian", "contactShadow": 0.0, "scale": scale, "pos": [sx, sz], "yaw": yaw,
         "path": [{"f": 0, "pos": [sx, sz], "y": by}, {"f": frames, "pos": [sx - v * frames, sz], "y": by}],
         "clips": clips or [{"clip": "sitWheel", "at": -10}], "faces": faces or [{"f": 0, "v": "calm"}]}
    if talk: d["talk"] = talk
    return d

def shot(i, frames, cam, actors, vfx, fov=40, over=None, blur="auto", shadow=None):
    d = {"id": i, "frames": frames, "set": "vetStreet", "setParams": {}, "look": LOOK, "motionBlur": blur,
         "shadow": shadow or {"focus": [-40, 0, -3], "extent": 40}, "actors": actors, "vfx": vfx, "camera": {"fov": fov, "keys": cam}}
    if over: d["lookOverrides"] = over
    return d

def cam(f, pos, target): return {"f": f, "pos": [round(c, 3) for c in pos], "target": [round(c, 3) for c in target]}

def test_shots():
    """VET_TEST=1: wide interior cameras to line the steering wheel up with Brian's hands"""
    x0 = -22.0; N = 2; out = []
    views = {"passenger_wide": ((0.80, 1.20, 0.35), (-0.42, 0.95, 0.45), 62), "top_back": ((-0.05, 1.42, -0.55), (-0.42, 0.85, 0.5), 60), "side_door": ((1.6, 1.0, 0.45), (-0.42, 0.95, 0.45), 45), "front_dash": ((0.0, 1.15, 1.2), (-0.42, 0.95, 0.2), 55)}
    for name, (c, t, fov) in views.items():
        out.append(shot("t_" + name, N, [cam(0, car_w(c, x0), car_w(t, x0)), cam(N - 1, car_w(c, x0 - V * N), car_w(t, x0 - V * N))],
                        [brian(x0, N, faces=[{"f": 0, "v": "calm"}])], [car(x0, N)] + signs(), fov=fov, blur="off"))
    return out

def sit_test():
    """VET_TEST=2: Brian alone, side view, with the sit clips, to see how he really sits"""
    out = []
    for name, clip, y in [("sitWheel_y0", "sitWheel", 0.0), ("sitWheel_y3", "sitWheel", 3.0), ("sitRest_y3", "sitRest", 3.0)]:
        b = {"character": "brian", "contactShadow": 0.0, "scale": 0.8, "pos": [0, 0], "yaw": 0, "path": [{"f": 0, "pos": [0, 0], "y": y}, {"f": 1, "pos": [0, 0], "y": y}], "clips": [{"clip": clip, "at": -10}], "faces": [{"f": 0, "v": "calm"}]}
        out.append(shot("t_" + name, 2, [cam(0, [14, 4, 0], [0, 3.5, 0]), cam(1, [14, 4, 0], [0, 3.5, 0])], [b], [], fov=40, blur="off"))
    return out

def make_shots():
    if os.environ.get("VET_TEST") == "2": return sit_test()
    if os.environ.get("VET_TEST"): return test_shots()
    S = []
    # ---- 1 (42 f): medium of Brian driving, cup of milk tea, "Buddy, today is vet day!" (the VET CLINIC sign passes behind him)
    x0 = -22.0; N = 42
    S.append(shot("s1_brian_talks", N,
        [cam(0, car_w((0.62, 1.10, 0.62), x0), car_w((-0.42, 0.97, 0.15), x0)), cam(N - 1, car_w((0.56, 1.10, 0.58), x0 - V * N), car_w((-0.42, 0.97, 0.15), x0 - V * N))],
        [brian(x0, N, faces=[{"f": 0, "v": "bigHappy"}, {"f": 30, "v": "bigHappy"}], talk=[[4, 34]])],
        [car(x0, N)] + signs() + inside_props(x0, N), fov=46, over=dof(5.6, 0.0006, 0.01), blur="off"))
    # ---- 2 (36 f): back seat, Buddy stands, ears up, head turns toward the door
    x0 = -40.0; N = 36
    dog2 = pup([{"f": 0, "pos": car_w((-0.06, 0.64, -0.62), x0)}, {"f": N, "pos": car_w((-0.06, 0.64, -0.62), x0 - V * N)}], [{"f": 0, "v": -90}],
               [{"f": 0, "v": "serious"}, {"f": 6, "v": "curious"}], head=[{"f": 0, "v": 0}, {"f": 8, "v": 0}, {"f": 20, "v": 80, "ease": "snap"}, {"f": 35, "v": 80}])
    S.append(shot("s2_dog_hears", N,
        [cam(0, car_w((-0.08, 1.30, 0.66), x0), car_w((-0.06, 1.00, -0.62), x0)), cam(N - 1, car_w((-0.08, 1.28, 0.58), x0 - V * N), car_w((-0.06, 1.00, -0.62), x0 - V * N))],
        [brian(x0, N, faces=[{"f": 0, "v": "bigHappy"}])],
        [car(x0, N), dog2] + signs() + inside_props(x0, N), fov=46, over=dof(6.0, 0.0006, 0.01), blur="off"))
    # ---- 3 (33 f): close on Buddy, huge eyes, trembling, looks at the door handle
    x0 = -52.0; N = 33
    dog3 = pup([{"f": 0, "pos": car_w((-0.06, 0.64, -0.62), x0)}, {"f": N, "pos": car_w((-0.06, 0.64, -0.62), x0 - V * N)}], [{"f": 0, "v": -90}],
               [{"f": 0, "v": "scared"}], head=[{"f": 0, "v": 0}, {"f": 20, "v": 0}, {"f": 32, "v": 40, "ease": "snap"}],
               roll=[{"f": 0, "v": 0}, {"f": 3, "v": 3}, {"f": 6, "v": -3}, {"f": 9, "v": 3}, {"f": 12, "v": -3}, {"f": 15, "v": 3}, {"f": 18, "v": -3}, {"f": 21, "v": 3}, {"f": 24, "v": 0}])
    S.append(shot("s3_dog_eyes", N,
        [cam(0, car_w((-0.08, 1.26, 0.34), x0), car_w((-0.06, 1.08, -0.62), x0)), cam(N - 1, car_w((-0.08, 1.24, 0.26), x0 - V * N), car_w((-0.06, 1.08, -0.62), x0 - V * N))],
        [], [car(x0, N), dog3, glb("prop_pet_potion.glb", scale=K, keys=lin([{"f": 0, "pos": car_w((0.78, 0.40, -0.55), x0), "rot": [0, -90, 0]}, {"f": N, "pos": car_w((0.78, 0.40, -0.55), x0 - V * N), "rot": [0, -90, 0]}]))] + signs(),
        fov=40, over=dof(4.8, 0.0004, 0.014), blur="off"))
    # ---- 4 (60 f): outside wide, the door opens, Buddy kicks, the door comes off, the potion rolls, Buddy hops on
    x0 = -50.0; N = 60
    hinge = (0.82, 0.0, -0.075)
    flat_c = [x0 - V * 30 - 6.0, 0.30, CZ + 9.0]                       # where the door lies once it has fallen (centre)
    off = rot_y((-0.9 * K, 0.03 * K, -0.47 * K), -90)                  # door centre relative to its origin when lying flat, yawed -90
    flat_o = [round(flat_c[i] - off[i], 3) for i in range(3)]
    door_keys = [
        {"f": 0, "pos": car_w(hinge, x0), "rot": [0, -90, 0], "ease": "linear"},
        {"f": 8, "pos": car_w(hinge, x0 - V * 8), "rot": [0, -90, 0], "ease": "linear"},
        {"f": 20, "pos": car_w(hinge, x0 - V * 20), "rot": [0, -90 - 62, 0], "ease": "easeOutQuad"},
        {"f": 28, "pos": car_w(hinge, x0 - V * 28), "rot": [0, -90 - 62, 0], "ease": "linear"},
        {"f": 36, "pos": [round(flat_o[0] - V * 6, 3), 0.5, flat_o[2]], "rot": [0, -90, 90], "ease": "easeInQuad"},
        {"f": 40, "pos": [round(flat_o[0] - V * 10, 3), 0.1, flat_o[2]], "rot": [0, -90, 90], "ease": "easeOutQuad"},
        {"f": N, "pos": [round(flat_o[0] - V * 30, 3), 0.1, flat_o[2]], "rot": [0, -90, 90], "ease": "linear"},
    ]
    cd = lambda f: [round(flat_c[0] - V * (f - 30), 3), 0.5, flat_c[2]]
    dog4 = pup([{"f": 0, "pos": car_w((0.40, 0.64, -0.62), x0)}, {"f": 24, "pos": car_w((0.40, 0.64, -0.62), x0 - V * 24)},
                {"f": 34, "pos": [round(flat_c[0] - V * 4, 3), 2.4, flat_c[2] - 2.0], "ease": "easeOutQuad"},
                {"f": 44, "pos": cd(44), "ease": "easeInQuad"}, {"f": N, "pos": cd(N)}],
               [{"f": 0, "v": -90}, {"f": 10, "v": -90}, {"f": 16, "v": 0, "ease": "snap"}],
               [{"f": 0, "v": "curious"}, {"f": 18, "v": "effort"}, {"f": 30, "v": "wow"}, {"f": 46, "v": "happy"}],
               head=[{"f": 0, "v": 0}], wag=[{"f": 44, "v": 1.0}])
    potion = glb("prop_pet_potion.glb", scale=K, keys=lin([{"f": 0, "pos": car_w((0.78, 0.40, -0.55), x0), "rot": [0, -90, 0]}, {"f": 28, "pos": car_w((0.78, 0.40, -0.55), x0 - V * 28), "rot": [0, -90, 0]},
                                                           {"f": 40, "pos": [round(flat_c[0] - V * 14, 3), 0.7, flat_c[2] + 3.5], "rot": [0, 0, 0]},
                                                           {"f": N, "pos": [round(flat_c[0] - V * 30, 3) + 4, 0.7, flat_c[2] + 5.0], "rot": [0, 0, 360]}]))
    S.append(shot("s4_door_off", N,
        [cam(0, [x0 + 4, 6.5, CZ + 34], [x0 - 4, 3.2, CZ + 2]), cam(N - 1, [x0 - V * N + 4, 6.0, CZ + 34], [x0 - V * N - 4, 2.0, CZ + 5])],
        [brian(x0, N, faces=[{"f": 0, "v": "bigHappy"}, {"f": 28, "v": "hollowShock"}])],
        [car(x0, N), glb("prop_car_door_red.glb", scale=K, keys=door_keys), dog4, potion] + signs(), fov=44, over=dof(32.0, 0.0003, 0.006), shadow={"focus": [x0 - 15, 0, CZ], "extent": 45}))
    # ---- 5 (24 f): Brian's window, he turns and sees the empty door frame: hollowShock
    x0 = -66.0; N = 24
    S.append(shot("s5_brian_shock", N,
        [cam(0, car_w((0.62, 1.08, 0.60), x0), car_w((-0.42, 0.97, 0.15), x0)), cam(N - 1, car_w((0.56, 1.08, 0.54), x0 - V * N), car_w((-0.42, 0.97, 0.15), x0 - V * N))],
        [brian(x0, N, faces=[{"f": 0, "v": "calm"}, {"f": 4, "v": "hollowShock"}, {"f": 14, "v": "scream"}], clips=[{"clip": "sitWheel", "at": -10}])],
        [car(x0, N)] + signs(), fov=44, over=dof(5.2, 0.0004, 0.014), blur="off"))
    # ---- 6 (42 f): tracking shot: Buddy surfs the door past the ADOPT ME pets, pets turn their heads
    sx0 = -38.0; N = 42
    dog6 = pup([{"f": 0, "pos": [sx0, 0.5, 3.2]}, {"f": N, "pos": [round(sx0 - V * N, 3), 0.5, 3.2]}], [{"f": 0, "v": 0}], [{"f": 0, "v": "happy"}],
               head=[{"f": 0, "v": 0}, {"f": 21, "v": 8}, {"f": 41, "v": -8}], wag=[{"f": 0, "v": 1.0}])
    door6 = glb("prop_car_door_red.glb", scale=K, keys=lin([{"f": 0, "pos": [round(sx0 - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]},
                                                          {"f": N, "pos": [round(sx0 - V * N - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]}]))
    S.append(shot("s6_surf_past_pets", N,
        [cam(0, [sx0 + 4, 3.0, 17.0], [sx0 - 2, 1.5, 3.2]), cam(N - 1, [sx0 - V * N + 4, 3.0, 17.0], [sx0 - V * N - 2, 1.5, 3.2])],
        [], [door6, dog6] + signs() + audience(10, 36) + sparks_trail(sx0, N), fov=42, over=dof(15.0, 0.0003, 0.006), shadow={"focus": [sx0 - 10, 0, 0], "extent": 40}))
    # ---- 7 (54 f): close frontal of Buddy, sunglasses drop on (ding), tail wagging, ears in the wind
    sx0 = -80.0; N = 54
    dog7 = pup([{"f": 0, "pos": [sx0, 0.55, 3.2]}, {"f": N, "pos": [sx0 - V * N, 0.55, 3.2]}], [{"f": 0, "v": -90}],
               [{"f": 0, "v": "wow"}, {"f": 18, "v": "proud"}], head=[{"f": 0, "v": 0}, {"f": 14, "v": -12}, {"f": 26, "v": 0}], wag=[{"f": 0, "v": 0.2}, {"f": 18, "v": 1.2}], shades=16)
    # the dog faces -X here (so the camera ahead of it sees its face): door and dog move toward -X, camera ahead and a little to the side
    door7 = glb("prop_car_door_red.glb", scale=K, keys=lin([{"f": 0, "pos": [round(sx0 - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]}, {"f": N, "pos": [round(sx0 - V * N - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]}]))
    S.append(shot("s7_dog_shades", N,
        [cam(0, [sx0 - 9.0, 2.6, 5.8], [sx0, 2.0, 3.2]), cam(N - 1, [sx0 - V * N - 8.0, 2.4, 5.4], [sx0 - V * N, 2.0, 3.2])],
        [], [door7, dog7] + signs() + sparks_trail(sx0, N), fov=34, over=dof(9.5, 0.0004, 0.012), shadow={"focus": [sx0 - 10, 0, 3], "extent": 30}))
    # ---- 8 (14 f): spark wipe: low behind the surfing door, Buddy seen from behind with the shops rushing past, sparks fly at the camera
    sx0 = -104.0; N = 14
    dog8 = pup([{"f": 0, "pos": [sx0, 0.55, 3.2]}, {"f": N, "pos": [round(sx0 - V * N, 3), 0.55, 3.2]}], [{"f": 0, "v": -90}], [{"f": 0, "v": "proud"}],
               head=[{"f": 0, "v": 0}], wag=[{"f": 0, "v": 1.4}], shades=0)
    door8 = glb("prop_car_door_red.glb", scale=K, keys=lin([{"f": 0, "pos": [round(sx0 - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]}, {"f": N, "pos": [round(sx0 - V * N - off[0], 3), 0.1, 3.2 - off[2]], "rot": [0, -90, 90]}]))
    S.append(shot("s8_spark_wipe", N,
        [cam(0, [sx0 + 9.5, 1.3, 7.2], [sx0 - 2.0, 2.4, 3.2]), cam(N - 1, [sx0 - V * N + 8.0, 1.0, 6.4], [sx0 - V * N - 2.0, 2.4, 3.2])],
        [], [door8, dog8] + signs() + sparks_trail(sx0, N, step=1, count=60), fov=58, over=dof(10.0, 0.0006, 0.012), shadow={"focus": [sx0 - 6, 0, 3], "extent": 30}))
    # ---- 9 (78 f): close on Brian, deadpan held 2.6 s, smug tongue at 1.2 s
    x0 = -110.0; N = 78
    S.append(shot("s9_brian_deadpan", N,
        [cam(0, car_w((0.34, 1.20, 0.74), x0), car_w((-0.42, 1.14, 0.12), x0)), cam(N - 1, car_w((0.28, 1.19, 0.68), x0 - V * N), car_w((-0.42, 1.14, 0.12), x0 - V * N))],
        [brian(x0, N, faces=[{"f": 0, "v": "deadpanFlat"}, {"f": 36, "v": "smugTongue"}])],
        [car(x0, N)] + signs(), fov=40, over=dof(5.0, 0.0006, 0.012), blur="off"))
    return S

def main():
    board = "--board" in sys.argv
    base = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))
    cast = {"brian": copy.deepcopy(base["brian"])}
    shots = make_shots(); total = sum(s["frames"] for s in shots)
    if board:
        bs = []
        for s in shots:
            fr = [float(x) for x in os.environ.get("BOARD_FRACS", "0.2,0.85").split(",")]
            for frac, tag in zip(fr, "abcd"):
                t = copy.deepcopy(s); t["id"] = f"{s['id']}_{tag}"; t["startAt"] = int(round((s["frames"] - 1) * frac)); t["frames"] = 1; bs.append(t)
        payload = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": bs, "cast": cast}, "captions": []}
        json.dump(payload, open(os.path.join(HERE, "board.json"), "w", encoding="utf-8"), indent=1); print(f"board.json: {len(bs)} frames")
    else:
        payload = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast}, "captions": [], "audio": "vet-code_roblox_audio.wav"}
        json.dump(payload, open(os.path.join(HERE, "final.json"), "w", encoding="utf-8"), indent=1); print(f"final.json: {len(shots)} shots, {total} frames")

if __name__ == "__main__":
    main()
