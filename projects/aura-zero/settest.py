import json, pathlib
here = pathlib.Path(__file__).parent
cast = json.loads((here/"cast.json").read_text(encoding="utf-8"))
def shot(i, set_, look, pos, target, params=None, over=None, actors=(("brian", 0, 0),), fov=47):
    s = {"id": f"t{i}", "frames": 1, "set": set_, "look": look, "setParams": params or {}, "shadow": {"focus": [0, 0, -4], "extent": 26},
         "actors": [{"character": c, "pos": [x, z]} for c, x, z in actors], "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}}
    if over: s["lookOverrides"] = over
    return s
two = (("brian", -1.6, 0), ("kyle", 1.8, -0.4))
shots = [
    shot(0, "cafeteria", "HALL_DAY", [0, 7, 19], [0, 4.6, -4], actors=two),
    shot(1, "cafeteria", "HALL_DAY", [-7, 5.5, 9], [1, 4.4, -5], actors=two),
    shot(2, "hallway", "HALL_DAY", [0, 6, 17], [0, 4.6, -10], actors=two),
    shot(3, "hallway", "HALL_DAY", [-5, 5.4, 8], [2, 4.3, -4], actors=two),
    shot(4, "schoolyard", "BACKYARD_DAY", [0, 7, 22], [0, 6, -10], actors=two),
    shot(5, "schoolyard", "BACKYARD_DAY", [-8, 5.6, 9], [1, 4.4, -6], actors=two),
    shot(6, "auraGym", "GYM_DAY", [0, 8, 21], [0, 6, -8], actors=two),
    shot(7, "auraGym", "GYM_DAY", [9, 6, 12], [-4, 4.6, -8], actors=two),
    shot(8, "auraGym", "FLIGHT_DAY", [0, 4, 18], [0, 9, -12], params={"open": True}, actors=two),
    shot(9, "space", "UFO_NIGHT", [0, 16, 118], [0, 0, 0], actors=()),
]
(here/"settest.json").write_text(json.dumps({"captions": [], "shots": {"fps": 30, "width": 720, "height": 1280, "cast": cast, "shots": shots}}), encoding="utf-8")
