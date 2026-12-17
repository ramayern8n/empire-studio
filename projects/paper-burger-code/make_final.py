"""paper-burger-code: 'He Bit The Burger And It Was PAPER' on the CODE route (Remotion + Three.js), same shot list as the Blender version
(empire-studio-blender/projects/paper_burger/gag_script.md), same Sculta .glb props, same 3D audio. 300 frames @ 30 fps.
Usage: python projects/paper-burger-code/make_final.py [--board]     then render_parts.py ... --scale 1.5
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
LOOK = "CINEMA_GOLDEN"
GOLD_POST = {"toneMapping": "agx", "exposure": 0.98, "bloom": {"strength": 0.1, "radius": 0.5, "threshold": 1.1}, "ao": {"radius": 0.7, "intensity": 1.2},
             "grade": {"saturation": 1.08, "contrast": 1.12, "lift": [-0.01, -0.012, 0.0], "gain": [1.03, 1.0, 0.95], "gamma": 0.98, "vignette": 0.2}, "grain": 0.035}

def dof(focus, aperture=0.0009, maxblur=0.014):
    p = copy.deepcopy(GOLD_POST); p["dof"] = {"focus": focus, "aperture": aperture, "maxblur": maxblur}; return {"post": p}
CARD = "card_whole.png"
BITTEN = "card_bitten.png"
STRIP = "prop_paper_strip.glb"
BIG = "prop_burger_giant.glb"

def glb(name, **kw):
    d = {"type": "glb", "glb": name}; d.update(kw); return d

def props(hole=False, extra=()):
    """always-on street props (same files the Blender version uses)"""
    v = [
        glb("prop_burger_sign.glb", pos=[-2.6, 8.0, -3.9], scale=3.0),
        glb("pet_adoptme_ginger_cat.glb", pos=[-2.1, 3.0, -3.4], rot=[0, 8, 0], scale=3.0),
        glb("prop_rubber_duck.glb", pos=[-0.9, 3.0, -3.6], scale=5.0),
        glb("prop_menu_board.glb", pos=[-8.2, 0.0, -3.2], scale=5.0),
        glb("prop_wet_floor_cone.glb", pos=[4.2, 0.0, -2.9], scale=2.6),
        glb("prop_air_pump.glb", pos=[11.5, 0.0, 3.6], scale=6.0),
    ]
    if hole: v.append(glb("prop_icecream_dirty.glb", pos=[2.9, 0.0, 2.2], rot=[0, 0, 80], scale=3.5))
    return v + list(extra)

BRIAN = {"character": "brian", "contactShadow": 0.0, "scale": 0.7}

def shot(i, frames, cam, actors, vfx, hole=False, fov=40, blur="auto", shadow=None, over=None):
    d = {"id": i, "frames": frames, "set": "burgerStand", "setParams": {"posterHole": hole, "tex": "poster_hole.png" if hole else "poster_full.png"}, "look": LOOK, "motionBlur": blur,
            "shadow": shadow or {"focus": [2.0, 2.0, 0.0], "extent": 22}, "actors": actors, "vfx": vfx,
            "camera": {"fov": fov, "keys": cam}}
    if over: d["lookOverrides"] = over
    return d

def brian(**kw):
    d = copy.deepcopy(BRIAN); d.update(kw); return d

def card(name, **kw):
    d = {"type": "img", "img": name, "w": 1.35, "h": 0.86, "handOf": 0, "hands": "both", "offset": [0.0, -0.35, 0.6], "rot": [-8, 0, 0]}; d.update(kw); return d

def strip(**kw):
    d = {"type": "img", "img": "paper_bit.png", "w": 0.55, "h": 0.55, "paper": False, "mouthOf": 0, "offset": [0.12, -0.25, 0.2]}; d.update(kw); return d

def make_shots():
    S = []
    # cut times follow the original video (3.47 / 4.77 / 5.57 / 6.17 / 6.93 / 7.53 / 8.1 / 8.87 / 9.37 / 10.83 / 13.44 s)
    # S1-S4: ONE continuous take with a real 3D burger on a paper wrapper (original: bite at 4.3 s, loud chew at 5.7-6.0 s, eyes to the poster ~6.5 s)
    HELD = dict(handOf=0, hands="both", rot=[-12, 0, 0], scale=1.25)
    whole = lambda **k: glb("prop_burger_giant.glb", wrap=True, offset=[0.0, -0.78, 0.55], **HELD, **k)
    bitten = lambda **k: glb("prop_burger_giant.glb", wrap=True, bite=True, offset=[0.0, -0.78, 0.55], **HELD, **k)
    STRIPE = lambda **k: dict({"type": "img", "img": "strip_stripes.png", "w": 0.2, "h": 0.65, "paper": False, "mouthOf": 0, "offset": [0.0, -0.38, 0.3], "showFrom": 28}, **k)
    def seq(start): return [{"clip": "burgerSeq", "at": -start}]
    S.append(shot("s1_wide_bite", 40,
        [{"f": 0, "pos": [0.8, 3.8, 14.5], "target": [0.8, 3.9, -3.0]}, {"f": 39, "pos": [0.6, 3.8, 13.4], "target": [0.6, 3.9, -3.0]}],
        [brian(pos=[0.3, 1.2], yaw=0, clips=seq(0), faces=[{"f": 0, "v": "calm"}, {"f": 8, "v": "bigHappy"}, {"f": 26, "v": "yumChew"}], talk=[[10, 24]])],
        props(extra=[whole(hideFrom=26), bitten(showFrom=26), STRIPE(), {"type": "crumbs", "at": [0.9, 2.7, 2.0], "t0": 26, "n": 16, "spread": 0.3, "size": 0.07, "speed": 0.7, "life": 30}])))
    S.append(shot("s2_chew_close", 24,
        [{"f": 0, "pos": [0.3, 3.4, 7.8], "target": [0.3, 3.1, 1.2]}, {"f": 23, "pos": [0.3, 3.4, 7.0], "target": [0.3, 3.1, 1.2]}],
        [brian(pos=[0.3, 1.2], yaw=0, clips=seq(40), faces=[{"f": 0, "v": "yumChew"}, {"f": 14, "v": "doneStare"}])],
        props(extra=[bitten(), STRIPE(showFrom=0)]), fov=32, over=dof(6.8)))
    S.append(shot("s3_chew_loud", 19,
        [{"f": 0, "pos": [0.3, 3.3, 7.6], "target": [0.3, 3.0, 1.2]}, {"f": 18, "pos": [0.3, 3.3, 6.8], "target": [0.3, 3.0, 1.2]}],
        [brian(pos=[0.3, 1.2], yaw=0, clips=seq(64), faces=[{"f": 0, "v": "yumChew"}, {"f": 10, "v": "deadpanFlat"}])],
        props(extra=[bitten(), STRIPE(showFrom=0)]), fov=32, over=dof(6.7, 0.0007, 0.012)))
    S.append(shot("s4_eyes_side", 23,
        [{"f": 0, "pos": [0.3, 3.4, 7.8], "target": [0.3, 3.1, 1.2]}, {"f": 22, "pos": [0.3, 3.4, 6.5], "target": [0.3, 3.1, 1.2]}],
        [brian(pos=[0.3, 1.2], yaw=0, clips=seq(83), faces=[{"f": 0, "v": "skeptical"}, {"f": 14, "v": "smug"}])],
        props(extra=[bitten(), STRIPE(showFrom=0)]), fov=32, over=dof(6.5)))
    # S5 poster insert (106-123)
    S.append(shot("s5_poster", 18,
        [{"f": 0, "pos": [6.4, 5.6, 10.0], "target": [6.4, 5.6, -4.0]}, {"f": 17, "pos": [6.4, 5.6, 6.6], "target": [6.4, 5.6, -4.0]}],
        [], props(), fov=36, over=dof(12.0, 0.0004, 0.006)))
    # S6 walk to the poster (124-139), the strip falls to the sidewalk
    S.append(shot("s6_walk", 16,
        [{"f": 0, "pos": [0.5, 3.2, 13.0], "target": [1.5, 2.9, -2.0]}, {"f": 15, "pos": [4.0, 3.2, 13.0], "target": [5.0, 2.9, -2.0]}],
        [brian(pos=[0.3, 1.2], yaw=0, path=[{"f": 0, "pos": [0.3, 1.2], "y": 0}, {"f": 15, "pos": [5.2, -1.6], "y": 0}],
               yawKeys=[{"f": 0, "v": 70}, {"f": 15, "v": 70}], clips=[{"clip": "walk", "at": 0}], faces=[{"f": 0, "v": "smug"}])],
        props(extra=[glb("prop_icecream_dirty.glb", pos=[2.9, 0.0, 2.2], rot=[0, 0, 80], scale=3.5), glb(STRIP, scale=11.0, pos=[1.0, 0.05, 1.3], rot=[90, 0, 25])]), fov=38))
    # S7 pull the burger out of the poster (140-167)
    big = glb(BIG, keys=[{"f": 0, "pos": [6.4, 5.4, -3.8], "rot": [90, 0, 0], "s": 0.12}, {"f": 10, "pos": [6.4, 5.4, -3.7], "rot": [90, 0, 0], "s": 0.2},
                         {"f": 22, "pos": [6.4, 3.0, -1.6], "rot": [10, 0, 0], "s": 1.0, "ease": "backOut"}, {"f": 27, "pos": [6.4, 0.2, -0.2], "rot": [0, 0, 0], "s": 1.0}])
    S.append(shot("s7_pull", 28,
        [{"f": 0, "pos": [6.4, 4.0, 8.0], "target": [6.4, 4.2, -4.0]}, {"f": 27, "pos": [6.4, 3.6, 9.4], "target": [6.4, 3.4, -2.0]}],
        [brian(pos=[6.4, -2.2], yaw=180, path=[{"f": 0, "pos": [6.4, -2.4], "y": 0}, {"f": 10, "pos": [6.4, -2.4], "y": 0}, {"f": 27, "pos": [6.4, -1.4], "y": 0}], clips=[{"clip": "burgerPull", "at": 0}])],
        props(extra=[big]), fov=42, shadow={"focus": [6.0, 2.0, -1.0], "extent": 16}))
    # S8 giant burger rolls along the sidewalk (168-182)
    roll = glb(BIG, keys=[{"f": 0, "pos": [6.4, 0.2, -0.2], "rot": [0, 0, 0]}, {"f": 14, "pos": [1.6, 0.2, 1.4], "rot": [0, 0, 340], "ease": "easeOutSine"}])
    S.append(shot("s8_roll", 15,
        [{"f": 0, "pos": [-3.5, 2.6, 12.5], "target": [5.0, 2.6, 0.0]}, {"f": 14, "pos": [-1.0, 2.6, 12.5], "target": [4.0, 2.6, 0.0]}],
        [brian(pos=[6.6, -0.6], yaw=0, path=[{"f": 0, "pos": [6.6, -0.6], "y": 0}, {"f": 14, "pos": [3.4, 1.0], "y": 0}], yawKeys=[{"f": 0, "v": -60}, {"f": 14, "v": -70}],
               clips=[{"clip": "runLeaning", "at": 0}], faces=[{"f": 0, "v": "bigHappy"}])],
        props(hole=True, extra=[roll]), hole=True, fov=42))
    # S9 wide, he pats the bun (183-224)
    rest = glb(BIG, pos=[3.0, 0.0, 0.8], rot=[0, 18, 0])
    S.append(shot("s9_wide_pat", 42,
        [{"f": 0, "pos": [2.0, 3.4, 13.8], "target": [1.8, 3.0, -1.5]}, {"f": 41, "pos": [2.0, 3.4, 12.4], "target": [1.8, 3.0, -1.5]}],
        [brian(pos=[0.4, 1.2], yaw=25, clips=[{"clip": "burgerPat", "at": 4}], faces=[{"f": 0, "v": "smug"}, {"f": 20, "v": "bigHappy"}])],
        props(hole=True, extra=[rest]), hole=True, fov=40))
    # S10 smug stare, then (original 12.4-12.6 s) he turns and bites the giant burger next to him
    gx = 1.5
    giant = lambda **k: glb(BIG, pos=[gx, 0.0, -0.2], rot=[0, 18, 0], **k)
    S.append(shot("s10_giant_bite", 75,
        [{"f": 0, "pos": [1.0, 3.5, 8.6], "target": [1.0, 3.0, 0.5]}, {"f": 74, "pos": [1.0, 3.5, 8.0], "target": [1.0, 3.0, 0.5]}],
        [brian(pos=[0.3, 1.0], yaw=10, path=[{"f": 0, "pos": [0.3, 1.0], "y": 0}, {"f": 40, "pos": [0.3, 1.0], "y": 0}, {"f": 47, "pos": [0.95, 0.55], "y": 0}, {"f": 58, "pos": [0.3, 1.0], "y": 0}],
               yawKeys=[{"f": 0, "v": 10}, {"f": 40, "v": 10}, {"f": 47, "v": 42}, {"f": 58, "v": 10}],
               faces=[{"f": 0, "v": "smug"}, {"f": 41, "v": "laugh"}, {"f": 48, "v": "yumChew"}, {"f": 69, "v": "smug"}],
               clips=[{"clip": "burgerGiantBite", "at": 0}])],
        props(hole=True, extra=[giant(hideFrom=48), giant(showFrom=48, bite=True, biteDir=-1), {"type": "crumbs", "at": [0.5, 2.3, 1.5], "t0": 48, "n": 34, "spread": 0.5, "size": 0.13, "life": 60}]), hole=True, fov=44, over=dof(6.6, 0.0006, 0.01)))
    return S

def main():
    board = "--board" in sys.argv
    base = json.load(open(os.path.join(STUDIO, "data", "cast.json"), encoding="utf-8"))
    cast = {"brian": copy.deepcopy(base["brian"])}
    shots = make_shots(); total = sum(s["frames"] for s in shots)
    if board:
        bs = []
        for s in shots:
            for frac, tag in [(0.2, "a"), (0.85, "b")]:
                t = copy.deepcopy(s); t["id"] = f"{s['id']}_{tag}"; t["startAt"] = int(round((s["frames"] - 1) * frac)); t["frames"] = 1; bs.append(t)
        payload = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": bs, "cast": cast}, "captions": []}
        json.dump(payload, open(os.path.join(HERE, "board.json"), "w", encoding="utf-8"), indent=1); print(f"board.json: {len(bs)} frames")
    else:
        payload = {"shots": {"fps": 30, "width": 720, "height": 1280, "shots": shots, "cast": cast}, "captions": [], "audio": "paper-burger_roblox_audio.wav"}
        json.dump(payload, open(os.path.join(HERE, "final.json"), "w", encoding="utf-8"), indent=1); print(f"final.json: {len(shots)} shots, {total} frames")

if __name__ == "__main__":
    main()
