"""One still per place of the map, to check how it looks in the engine. Writes maptest.json (props for Final)."""
import json
from pathlib import Path

W = [{"map": "world"}, {"map": "boulevard"}]
VIEWS = [
    # name, camera position, target, look, fov, shadow extent
    ("aerial", (260, 520, 640), (-60, 0, 0), "SE_DAY", 55, 700),
    ("plot1", (30, 90, 370), (-190, 10, 190), "SE_DAY", 55, 260),
    ("studio_side", (10, 22, 240), (-108, 18, 160), "SE_DAY", 55, 120),
    ("studio_front", (-108, 14, 300), (-108, 16, 170), "SE_DAY", 55, 120),
    ("studio_back", (-108, 14, -0), (-108, 16, 130), "SE_DAY", 55, 120),
    ("studio_inside", (-108, 14, 196), (-108, 8, 120), "SE_STAGE", 60, 70),
    ("plaza", (0, 18, 95), (0, 9, 0), "SE_DAY", 55, 120),
    ("boulevard", (0, 12, 240), (0, 12, 0), "SE_SUNSET", 55, 160),
    ("premiere", (0, 22, -170), (0, 10, -300), "SE_DAY", 55, 140),
    ("western", (230, 24, 40), (420, 8, -6), "SE_DAY", 55, 140),
    ("shop", (-130, 20, -350), (-200, 10, -430), "SE_DAY", 55, 100),
    ("lake", (-160, 60, 40), (-340, 4, -100), "SE_SUNSET", 55, 200),
]
shots = []
for name, pos, tgt, look, fov, extent in VIEWS:
    shots.append({"id": name, "frames": 1, "set": "roblox", "look": look, "setParams": {"maps": W, "ground": True},
                  "actors": [], "camera": {"fov": fov, "keys": [{"f": 0, "pos": list(pos), "target": list(tgt)}]},
                  "shadow": {"focus": list(tgt), "extent": extent}, "motionBlur": "off"})
out = {"shots": {"fps": 30, "width": 1280, "height": 720, "shots": shots}, "captions": []}
Path(__file__).with_name("maptest.json").write_text(json.dumps(out), encoding="utf-8")
print(" ".join(f"{i}:{v[0]}" for i, v in enumerate(VIEWS)))
