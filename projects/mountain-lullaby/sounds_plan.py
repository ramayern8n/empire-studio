"""Sound plan for 'The Mountain Needs A Lullaby'. Keyed by the shot's cue word. make_story.py imports apply().
"P" = the next pop in the rotation, "W" = the next whip whoosh. A sound whose file is not in sfx/ yet is left out
(the story-world set needs a download the user has to approve); run make_story.py again after fetching."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "..", "..", "sfx")

def one(t, word=None, gain=0, **kw): return {"type": t, **({"word": word} if word is not None else {"at": 0}), **({"gain": gain} if gain else {}), **kw}
def lay(t, gain=0, word=None): return one(t, word, gain, dur="shot")
def rise(t, lead, gain=0): return one(t, None, gain, lead=lead)     # ends exactly on this shot's first frame
RISER = lambda g=0: rise("riser", 1.84, g)
BURST = lambda g=0: rise("riser_burst", 2.31, g)
DREAD = lambda g=0: rise("riser_fear", 7.15, g)

PLAN = {
    # the law
    0: [lay("hiss", -6)], 7: [one("bell_pop", None, -6)], 14: [one("P")], 19: [one("click", 20)], 25: [one("P", 26, -3)], 28: [one("P", 29)],
    31: [lay("clock_tick", 5)], 54: [one("P", 55, 2)], 62: [one("P", None, -3)], 71: [lay("rumble", -2), one("croak_deep", 71, -8)],
    # the frog voice
    77: [one("P", 77), one("frog_croak", 81)], 85: [one("transition")], 88: [one("glass_rattle", 89, 2)], 90: [one("dog_bark", 91), one("whoosh_quick", 92)],
    92: [one("P", 93), one("frog_croak", 94, -2), one("frog_croak", 95, 1)],
    97: [lay("crowd_cheer", -8)], 101: [one("bell_pop", 103, -5), lay("crowd_cheer", -12)], 107: [one("P", 110)], 111: [lay("crowd_cheer", -3)],
    116: [one("transition")], 119: [one("click", 122), one("door_creak", 123)], 137: [one("P", 140, -3)],
    # the night it did not sleep
    149: [RISER(-7), lay("rumble", -3)], 154: [lay("rumble", -9)], 158: [one("P", None, -3)], 164: [lay("rumble", 0), one("croak_deep", 164, -7)],
    173: [BURST(-4), one("rockslide", 175, 2), lay("crowd_panic", -6), lay("rumble", 0)], 178: [one("transition"), lay("rumble", -10)], 184: [one("bell_pop", None, -6)],
    189: [lay("rumble", 4)], 192: [lay("fire", 3), one("P", 196)], 198: [lay("rumble", -10)], 202: [lay("crowd_cheer", -10)], 208: [one("P", 212)],
    217: [DREAD(-6), one("explosion", 217, 4), lay("rumble", 4)], 218: [one("rockslide", 218, 3), lay("rumble", 3)],
    225: [lay("crowd_panic", 1), one("rockslide", 226, -3), one("whoosh_quick")], 227: [lay("rumble", -4)], 229: [one("rockslide", 233, 0), lay("rumble", -4)],
    # the bottom of the hill
    235: [lay("rumble", -10)], 246: [lay("crowd_cheer", -7)], 250: [lay("clock_tick", 4)],
    265: [RISER(-3), one("croak_deep", 265, 4), lay("rumble", 3)], 271: [one("P", 274, -3)], 276: [one("bell_pop", 279, -4)], 283: [one("croak_deep", 285, -8)],
    287: [one("transition"), lay("clock_tick", 2)], 302: [one("P", 304)],
    # the act
    312: [lay("rumble", 0)], 318: [one("whoosh_quick"), lay("rumble", 0)], 321: [lay("rumble", -6)], 324: [one("loading_soft", None, -3)],
    329: [one("hiss", 331, -2)], 339: [one("P", 340, -3)],
    352: [BURST(-3), one("croak_deep", 352, 1), one("frog_croak", 352, 2)],
    356: [one("croak_deep", 359, 5)], 361: [one("glass_rattle", 362, 3)], 366: [one("dog_bark", 367, 2), one("whoosh_quick", 368)],
    369: [lay("frog_chorus", 4), one("frog_croak", 370)], 375: [one("frog_croak", 375, 3), lay("frog_chorus", 0)], 376: [one("frog_croak", 376, 3), lay("frog_chorus", 0)],
    377: [one("croak_deep", 377, 3), lay("frog_chorus", 0)], 378: [lay("frog_chorus", 3), lay("clock_tick", 4)],
    386: [one("transition"), one("snore", 389, 3)], 390: [one("transition")], 394: [one("camera_shutter", 397)],
    398: [one("loading_soft", 400, -9)], 404: [one("frog_croak", 406, 4)],
    # now
    407: [one("frog_croak", 408, 0), one("frog_croak", 410, 2)], 413: [lay("crowd_cheer", -6), lay("frog_chorus", -2), one("frog_croak", 419)],
    422: [one("transition")], 426: [one("door_creak", 427), one("click", 428)],
}
POPS, WHIPS = ["pop_soft_in", "pop_b", "pop_soft", "pop_c"], ["whoosh_air", "whoosh_short"]

def apply(shots):
    """adds the plan to the shots; the synthesised whoosh is replaced by the user's own whooshes"""
    cues = {s["cue"] for s in shots}
    unknown = sorted(set(PLAN) - cues)
    if unknown: raise SystemExit(f"sound plan: no shot starts on word(s) {unknown}")
    pops = whips = 0; missing = set(); placed = []
    for s in shots:
        wanted = [dict(x) for x in PLAN.get(s["cue"], [])]
        if s.get("sound") == "whoosh":
            del s["sound"]; wanted.insert(0, one("W"))
        out = []
        for x in wanted:
            if x["type"] == "P": x["type"] = POPS[pops % len(POPS)]; pops += 1
            elif x["type"] == "W": x["type"] = WHIPS[whips % len(WHIPS)]; whips += 1
            if os.path.exists(os.path.join(SFX, x["type"] + ".wav")): out.append(x)
            else: missing.add(x["type"])
        if out: s["sfx"] = out; placed += [x["type"] for x in out]
    return placed, sorted(missing)
