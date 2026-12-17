"""Secret Closet ("My Secret Closet Upgraded Every Time Kyle Bullied Me")
Drives the ENTIRE vertical 9:16 video timeline from the real voice timings in words.json.
Generates:
  - final.json        (full 30 fps 1080x1920 Remotion props: shots, captions, hud, overlays, audio)
  - board.json        (1 middle frame per shot for full storyboard review)
  - action_check.json (15%, 50%, 85% frames of every critical action shot: kick, BONK, chair blast,
                       soda spill, books drop/toss, keychain, barrier melt, pizza, Nana reveal & BONK)
  - cues.json         (exact global frames for all 38 voices, SFX, and music sections)
  - beats.md          (human-readable shot & beat table)
Usage: .venv\\Scripts\\python.exe projects\\secret-closet\\make.py"""
import json, math, pathlib

here = pathlib.Path(__file__).parent
CAST = json.loads((here / "cast.json").read_text(encoding="utf-8"))
WORDS = {int(k): v for k, v in json.loads((here / "words.json").read_text(encoding="utf-8")).items()}
FPS = 30

# Map actor keys -> voice keys (kyleFriendly uses Kyle's voice)
VOICE_OF = {"kyleFriendly": "kyle"}
# Narration (V.O.) lines: nobody's mouth moves on screen
VO = {2, 3, 5, 16, 21}

# =================================================================== 1. TIMELINE (lines + visual action beats)
# Format: (line_number, gap_before_frames) OR ("beat", beat_name, duration_frames)
TL = [
    # --- ACT 1: EXPLOSIVE HOOK (0:00 - 0:12) ---
    ("beat", "hook_kick", 24),       # 0.0-0.8s: Kyle kicks rusty door under LEVEL 999 -> slams open!
    (1, 2),                          # 0.8-3.8s: Penthouse reveal + Kyle screams "HOW is there a MANSION..."
    ("beat", "hook_bonk", 44),       # 3.8-5.3s: Kyle sprints in -> BONK on purple barrier -> slides to floor!
    (2, 4),                          # Yesterday, this closet barely fit one mop.
    (3, 4),                          # Then Kyle locked me inside... and every time he bullied me, it leveled up.
    ("beat", "rewind_card", 28),     # "24 HOURS EARLIER" transition card

    # --- ACT 2: LEVEL 0 -> LEVEL 1 (0:12 - 0:42) ---
    ("beat", "shove_in", 36),        # Kyle shoves Brian into tiny LEVEL 0 closet, slams door & jams chair
    (4, 2),                          # Kyle: Enjoy your new office, Brian!
    (5, 6),                          # Brian V.O.: Everyone yells when Kyle traps them. I just... started cleaning.
    (6, 4),                          # Brian: Honestly, this mop just needed a friend.
    ("beat", "straighten", 24),      # Brian straightens crooked frame -> 0.35s SILENCE!
    ("beat", "lvl1_ding", 44),       # DIIING! Shockwave blasts chair away! Sign: CALM RESPONSE +1 -> LEVEL 1: COZY ROOM
    ("beat", "josh_open", 30),       # Josh walks up, opens door, jaw drops!
    (7, 2),                          # Josh: Dude. Did your broom closet just... grow a sofa?
    (8, 5),                          # Brian: I think... staying calm when Kyle's mean levels it up.
    (9, 4),                          # Josh: Wait. Go make him mad RIGHT NOW!

    # --- ACT 3: LEVEL 10 ARCADE (0:42 - 1:14) ---
    ("beat", "soda_bump", 26),       # Hallway with students: Kyle bumps Brian & spills soda on shoe
    (10, 2),                         # Kyle: Oops! Watch where you're standing, mop boy.
    (11, 5),                         # Brian: No worries! Hey, you got some on your sleeve too. (hands napkin)
    ("beat", "lvl10_ding", 38),      # Background closet door flashes purple-gold -> LEVEL 10: ARCADE!
    ("beat", "arcade_inside", 78),   # 2.6s inside NEON ARCADE: Brian & Josh celebrating w/ giant milkshakes!
    ("beat", "arcade_exit", 24),     # Both stroll out of tiny broom-closet door w/ milkshakes right past Kyle
    (12, 2),                         # Josh: Best milkshake in the building.
    (13, 4),                         # Kyle: Wait a second. Where did you get that?!
    (14, 4),                         # Brian: Broom closet. Want a sip?
    (15, 6),                         # Kyle [whispering]: Oh... I'm getting inside that closet.

    # --- ACT 4: LEVEL 25 -> 100 -> 999 (1:14 - 1:52) ---
    (16, 6),                         # Brian V.O.: Kyle figured out the rule. Sort of.
    (17, 4),                         # Kyle: Your jacket's ugly! Your shoes are tiny! (knocks books -> DING LVL 25!)
    ("beat", "books_toss", 44),      # Kyle tosses notebook high -> Brian catches smiling -> DING LVL 100!
    (18, 2),                         # Brian: Thanks for the workout, Kyle!
    (19, 4),                         # Kyle: WHY aren't you mad?!
    ("beat", "keychain_drop", 34),   # Golden keychain drops from Kyle's pocket -> Brian picks it up
    (20, 3),                         # Brian: Hey, you dropped your keychain, man.
    (21, 5),                         # Brian V.O.: Real kindness? Jackpot.
    ("beat", "mega_ding_999", 56),   # Corridor shakes! MEGA DING! PURE KINDNESS BONUS -> 100->500->999 PENTHOUSE!
    ("beat", "return_bonk", 52),     # Rapid 1.7s return to hook: kick -> glow -> sprint -> BONK on purple barrier!
    (22, 3),                         # Kyle: LET ME IN! I BUILT THIS! I bullied you for ten minutes!

    # --- ACT 5: THE BARRIER & HEARTFELT TURN (1:52 - 2:28) ---
    (23, 5),                         # Brian: Read the sign, Kyle. (KINDNESS ONLY lights up!)
    (24, 5),                         # Kyle: Fine! Uh... nice purple hat! Very... purple!
    ("beat", "zap_finger", 28),      # Kyle taps barrier -> ZAP! tiny purple jolt pushes him back!
    (25, 3),                         # Josh: Yeah, the door didn't buy that.
    (26, 6),                         # Brian: Kyle... you already live in a real mansion. Why do you want my closet?
    ("beat", "quiet_beat", 26),      # SILENCE -> piano enters gently. Kyle lowers his head.
    (27, 4),                         # Kyle [quietly]: Because nobody knocks on my door.
    (28, 7),                         # Kyle [quietly]: Here... everyone wants to hang out.
    (29, 8),                         # Brian: Well... you're invited. Come on in. (reaches hand through barrier)
    ("beat", "barrier_melt", 48),    # Purple barrier dissolves into golden sparkles! Kyle steps inside amazed!
    (30, 3),                         # Kyle [amazed]: Whoa... hey, sorry about your books.
    ("beat", "pizza_pop", 28),       # Little DING! Giant hot pizza pops onto the marble table!
    (31, 3),                         # Josh [excited]: Okay, apologize AGAIN! I want ice cream!

    # --- ACT 6: NANA STEALS THE SHOW (2:28 - 2:55) ---
    ("beat", "nana_cut", 16),        # Cut to Nana's cozy living room (Brian holding phone)
    (32, 2),                         # Brian: Look, Nana! Level nine hundred ninety-nine!
    (33, 4),                         # Nana [chuckling]: Aww, how cute! Just like my little closet.
    (34, 4),                         # Brian: Wait. YOUR closet?
    ("beat", "nana_portal", 50),     # Nana opens closet -> EPIC REVEAL! LEVEL 999,999 SKY KINGDOM + happy.mp3!
    (35, 3),                         # Brian [gasps]: Nana... WHO bullied YOU?!
    (36, 4),                         # Nana: Oh, sweetie. I drove a school bus for forty years.
    ("beat", "nana_bonk", 36),       # Kyle steps forward -> BONK off Nana's GOLDEN barrier -> sits on rug!
    (37, 3),                         # Kyle [groaning]: Come on! I said sorry!
    (38, 4),                         # Nana: You were on my bus in third grade, Kyle. Grab a broom.
    ("beat", "end_ding", 26),        # Final DING! beat + crisp cut!
]

S, E, BEAT = {}, {}, {}
t = 0
for item in TL:
    if item[0] == "beat":
        BEAT[item[1]] = (t, t + item[2])
        t += item[2]
    else:
        n, gap = item
        t += gap
        S[n] = t
        t += math.ceil(WORDS[n]["dur"] * FPS)
        E[n] = t
TOTAL = t
B = {k: v[0] for k, v in BEAT.items()}
BE = {k: v[1] for k, v in BEAT.items()}

print(f"Total timeline: {TOTAL} frames ({TOTAL / FPS:.2f} s)")

def W(n, i):
    """Global frame of word index i in line n."""
    ws = WORDS[n]["words"]
    return S[n] + round(ws[min(i, len(ws) - 1)][1] * FPS)

def speech(who, a, b):
    """Local [start, end] frame ranges where `who` speaks inside shot [a, b)."""
    who = VOICE_OF.get(who, who)
    out = []
    for n, L in WORDS.items():
        if L["who"] != who or n in VO or E[n] <= a or S[n] >= b:
            continue
        runs = []
        for _, s, e in L["words"]:
            f0, f1 = S[n] + round(s * FPS), S[n] + round(e * FPS)
            if runs and f0 - runs[-1][1] <= 3:
                runs[-1][1] = max(runs[-1][1], f1)
            else:
                runs.append([f0, f1])
        out += [[max(0, f0 - a), min(b - a, f1 - a)] for f0, f1 in runs if f1 > a and f0 < b]
    return out

# =================================================================== 2. HELPERS
HEAD = 4.55  # keeps face comfortably in upper 45% (captions sit at 71%)

def A(who, x, z, yaw=0, face="neutralTalk", clips=(), faces=(), path=None, **kw):
    d = {"character": who, "pos": [x, z], "_face": face, "_faces": list(faces), "_clips": list(clips)}
    if yaw is not None:
        d["yaw"] = yaw
    if path is not None:
        d["_path"] = path  # list of (global_f, x, z[, y])
    d.update(kw)
    return d

def cam(target, dist, yaw=0.0, pitch=5.0):
    y, p = math.radians(yaw), math.radians(pitch)
    return [
        round(target[0] + dist * math.sin(y) * math.cos(p), 3),
        round(target[1] + dist * math.sin(p), 3),
        round(target[2] + dist * math.cos(y) * math.cos(p), 3),
    ]

def K(f, target, dist, yaw=0.0, pitch=5.0, ease=None):
    d = {"f": int(f), "pos": cam(target, dist, yaw, pitch), "target": [round(v, 3) for v in target]}
    if ease:
        d["ease"] = ease
    return d

def push(n, target, dist, yaw=0.0, pitch=5.0, amount=0.14):
    return [K(0, target, dist, yaw, pitch), K(n, target, dist * (1 - amount), yaw, pitch, "easeOutSine")]

def close_cam(x, z, dist=8.2, yaw=0.0, pitch=4.0, up=0.05, amount=0.07):
    return lambda n: push(n, (x, HEAD + up, z), dist, yaw, pitch, amount)

CUES = []
def sfx(f, name, gain=0.0):
    CUES.append({"f": int(max(0, f)), "name": name, "gain": gain})

SHOTS = []
ACTION_SHOTS = set()  # indices of shots that will get 15%, 50%, 85% check frames

def shot(a, set_, actors, camera, vfx=(), shake=(), crowds=(), fov=46, shadow=None, note="", look=None, params=None, motion_blur=None, action=False):
    if action:
        ACTION_SHOTS.add(len(SHOTS))
    SHOTS.append(dict(
        a=int(a), set=set_[0], look=look or set_[1], actors=actors, camera=camera,
        vfx=vfx if callable(vfx) else list(vfx), params=set_[2] if params is None else params,
        shake=list(shake), crowds=list(crowds), fov=fov, shadow=shadow, note=note, motion_blur=motion_blur,
    ))

# Set recipes
HALL_BROOM = ("closetHallway", "SCHOOL_HALL", {"inside": "broom", "hallway": True, "bulbOn": True})
IN_BROOM   = ("closetHallway", "SCHOOL_HALL", {"inside": "broom", "hallway": False, "bulbOn": True})
HALL_COZY  = ("closetHallway", "SCHOOL_HALL", {"inside": "cozy", "hallway": True})
IN_COZY    = ("closetHallway", "PENTHOUSE_GOLD", {"inside": "cozy", "hallway": False})
HALL_ARC   = ("closetHallway", "SCHOOL_HALL", {"inside": "arcade", "hallway": True})
IN_ARCADE  = ("closetHallway", "ARCADE_NEON", {"inside": "arcade", "hallway": False})
HALL_PENT  = ("closetHallway", "SCHOOL_HALL", {"inside": "penthouse", "hallway": True})
HALL_PENT_GOLD = ("closetHallway", "PENTHOUSE_GOLD", {"inside": "penthouse", "hallway": True})
IN_PENT    = ("closetHallway", "PENTHOUSE_GOLD", {"inside": "penthouse", "hallway": False})
NANA_CLOSED = ("nanaClosetRoom", "PARTY_EVENING", {"skyOpen": False})
NANA_SKY    = ("nanaClosetRoom", "SKY_KINGDOM", {"skyOpen": True})

# Reusable VFX builders (local-frame converters handled in build())
def door(style="rusty", **kw):
    pos = [0, 0, -6.45] if style == "nana" else [0, 0, -0.1]
    return {"type": "closetDoor", "pos": pos, "style": style, **kw}

def sign(text, sub="", theme="purpleGold", style="school", **kw):
    pos = [0, 9.55, -6.12] if style == "nana" else [0, 9.75, 0.22]
    return {"type": "levelSign", "pos": pos, "text": text, "sub": sub, "theme": theme, **kw}

def barrier(theme="purple", **kw):
    pos = [0, 4.1, -6.3] if theme == "gold" else [0, 4.2, 0.08]
    return {"type": "forceBarrier", "pos": pos, "theme": theme, **kw}

def hall_crowds(mood="happyArcs", cheer=0.0, walk=0.0, seed=11):
    # Kept cleanly along the locker walls behind the camera/action lane (never photobombing center aisle!)
    return [
        {"palette": "water", "count": 5, "area": [-8.8, -6.8, 10.5, 22.0], "facing": 75, "mood": mood, "cheer": cheer, "walk": walk, "walkDir": 0, "bothWays": False, "speed": 1.6, "seed": seed},
        {"palette": "fire",  "count": 5, "area": [6.8, 8.8, 10.5, 22.0], "facing": -75, "mood": mood, "cheer": cheer, "walk": walk, "walkDir": 0, "bothWays": False, "speed": 1.6, "seed": seed + 7},
    ]

# =================================================================== 3. STORY CHOREOGRAPHY (ALL 6 ACTS)

# ---------------- ACT 1: EXPLOSIVE HOOK (0:00 - 0:12) ----------------
# Shot 0: Opens IMMEDIATELY on Kyle's furious kick at the broom closet door under LEVEL 999!
s0 = 0
shot(
    s0, HALL_PENT,
    [A("kyle", 0.3, 3.3, yaw=174, face="grittedAngry", clips=[("bigKick", -4)], faces=[(10, "surprised")])],
    lambda n: [K(0, (0, 5.2, 0.2), 14.5, 16, 5), K(n, (0, 5.1, -0.5), 11.4, 8, 5, "easeOutSine")],
    [
        door("rusty", openAt=10, openDur=9, kick=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        {"type": "portalFlash", "pos": [0, 4.4, 0.3], "at": 10, "dur": 16, "size": 7.5, "intensity": 0.36},
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    shake=[(10, 20, [1.2, 1.0])],
    motion_blur="off",
    note="HOOK: Kyle kicks door under LEVEL 999",
    action=True,
)
sfx(10, "kick_slam", 1.0); sfx(11, "riser_burst", -4); sfx(12, "whoosh_air", -2)

# Shot 1: THE ABSURD CONTRAST — looking straight through tiny doorway into Penthouse + pool + Brian while Kyle yells Line 1!
shot(
    S[1] - 2, HALL_PENT_GOLD,
    [
        A("kyle", -2.5, 3.9, yaw=152, face="surprised", clips=[("windLean", -10), ("armsUp", S[1] + 6)], faces=[(W(1, 3), "scream")]),
        A("brian", 0.0, -16.0, yaw=0, face="confident", y=1.0, clips=[("chairSip", -10), ("wave", W(1, 4))], faces=[(W(1, 4), "bigHappy")]),
    ],
    lambda n: [K(0, (0, 5.3, -2.5), 15.2, 4, 6), K(n, (0, 5.0, -5.5), 11.8, -3, 7, "easeOutSine")],
    [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        {"type": "portalFlash", "pos": [0, 4.4, 0.3], "at": 0, "dur": 18, "size": 7.2, "intensity": 0.3},
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    shake=[(W(1, 3), W(1, 5), [0.55, 0.45])],
    fov=48,
    note="HOOK: Penthouse revealed through broom closet + Kyle screams",
    action=True,
)

# Shot 2: BEFORE 5 SECONDS! Kyle sprints at doorway -> BONK on glowing purple barrier -> slides to floor!
bonk_f = B["hook_bonk"] + 16
shot(
    B["hook_bonk"], HALL_PENT,
    [
        A("kyle", 0.0, 5.0, yaw=180, face="grittedAngry",
          path=[(B["hook_bonk"], 0.0, 5.0), (bonk_f, 0.0, 1.05), (bonk_f + 10, 0.0, 2.3)],
          clips=[("runLeaning", B["hook_bonk"] - 6), ("startle", bonk_f), ("slipFall", bonk_f + 6), ("sitFloor", bonk_f + 16)],
          faces=[(bonk_f, "hollowShock"), (bonk_f + 12, "crossEyed")]),
        A("brian", 0.0, -15.8, yaw=0, face="bigHappy", y=1.0, clips=[("wave", -10)]),
    ],
    lambda n: [K(0, (0, 4.7, 1.4), 10.6, 26, 6), K(16, (0, 4.6, 0.5), 9.2, 24, 6, "easeOutSine"), K(n, (0, 3.2, 2.0), 9.8, 22, 10, "easeInOutSine")],
    lambda n, a=B["hook_bonk"]: [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        barrier("purple", hitAt=bonk_f - a, hitUV=[0.5, 0.54]),
        {"type": "popText", "at": bonk_f - a, "pos": [0, 6.2, 1.0], "text": "BONK!", "color": "#ffd23c", "stroke": "#240840", "size": 1.6, "dur": 22},
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    shake=[(bonk_f, bonk_f + 12, [1.5, 1.2])],
    motion_blur="off",
    note="HOOK: Kyle sprints -> BONK on purple barrier -> floor",
    action=True,
)
sfx(bonk_f, "barrier_bonk", 2.0); sfx(bonk_f + 1, "gen_shock_sting", -3)

# Shot 3: Brian V.O. Line 2 — relaxing on the penthouse pool float looking cool
shot(
    S[2] - 2, IN_PENT,
    [A("brian", 0.0, -16.0, yaw=6, face="confident", y=1.0, clips=[("chairSip", -10)], faces=[(W(2, 4), "wink")])],
    lambda n: push(n, (0.0, 5.2, -16.0), 10.6, -12, 8, 0.14),
    [{"type": "floatChair", "pos": [0, 0.55, -16.2]}],
    note="VO2: Brian chilling in penthouse pool",
)

# Shot 4: Brian V.O. Line 3 — Kyle dazed on hallway floor under glowing LEVEL 999!
shot(
    S[3] - 2, HALL_PENT,
    [A("kyle", 0.0, 2.4, yaw=18, face="crossEyed", clips=[("sitFloor", -10)], faces=[(W(3, 6), "angryFrown")])],
    lambda n: [K(0, (0, 4.0, 1.8), 11.2, 14, 10), K(n, (0, 6.8, 0.8), 12.2, 6, 4, "easeInOutSine")],
    [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        barrier("purple"),
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    note="VO3: Kyle on floor looking up at LEVEL 999",
)
sfx(W(3, 10), "bell_pop", -6)

# Shot 5: "24 HOURS EARLIER" quick transition beat over school hallway (clean framing, zero crowd photobomb!)
shot(
    B["rewind_card"], HALL_BROOM,
    [A("brian", -2.2, 5.4, yaw=18, face="calm")],
    lambda n: push(n, (0, 3.8, 3.0), 13.5, 0, 7, 0.12),
    [door("rusty", startOpen=False), sign("LEVEL 0", "BROOM CLOSET", "rusty")],
    note="24 HOURS EARLIER card",
)
sfx(B["rewind_card"], "transition", -1); sfx(B["rewind_card"] + 2, "whoosh_quick", -2)

# ---------------- ACT 2: LEVEL 0 -> LEVEL 1 (0:12 - 0:42) ----------------
# Shot 6: Kyle shoves Brian into LEVEL 0 broom closet, slams door shut & jams schoolChair under doorknob!
slam_f = B["shove_in"] + 16
shot(
    B["shove_in"], HALL_BROOM,
    [
        A("brian", 0.0, 2.2, yaw=180, face="surprised",
          path=[(B["shove_in"], 0.0, 2.2), (slam_f - 2, 0.0, -2.5)],
          clips=[("startle", B["shove_in"])]),
        A("kyle", -1.4, 3.6, yaw=145, face="smug",
          path=[(B["shove_in"], -1.4, 3.6), (slam_f, -1.2, 2.6)],
          clips=[("castForward", B["shove_in"] + 2), ("laugh", slam_f + 4) if False else ("armsUp", slam_f + 8)],
          faces=[(slam_f + 4, "laugh")]),
    ],
    lambda n: [K(0, (0, 4.6, 1.5), 12.0, 18, 6), K(n, (0.3, 4.2, 0.8), 10.2, 16, 7, "easeOutSine")],
    lambda n, a=B["shove_in"]: [
        door("rusty", startOpen=True, closeAt=slam_f - a, closeDur=8),
        sign("LEVEL 0", "BROOM CLOSET", "rusty"),
        {"type": "schoolChair", "pos": [1.35, 0, 1.35], "jammed": True, "rotY": 3.1416, "at": slam_f - a + 8},
    ],
    shake=[(slam_f + 6, slam_f + 12, [0.8, 0.7])],
    note="Kyle shoves Brian in + slams door + jams chair",
    action=True,
)
sfx(slam_f + 5, "kick_slam", -2); sfx(slam_f + 10, "pop_soft_in", -3)

# Shot 7: Kyle laughing outside locked broom closet (Line 4: "Enjoy your new office, Brian!")
shot(
    S[4] - 2, HALL_BROOM,
    [A("kyle", -1.8, 3.1, yaw=22, face="laugh", clips=[("shrugOut", S[4] + 2)], faces=[(W(4, 3), "smug")])],
    lambda n: push(n, (-0.5, 4.5, 2.0), 9.6, 12, 5, 0.1),
    [
        door("rusty", startOpen=False),
        sign("LEVEL 0", "BROOM CLOSET", "rusty"),
        {"type": "schoolChair", "pos": [1.35, 0, 1.35], "jammed": True, "rotY": 3.1416},
    ],
    note="L4: Kyle laughs outside locked LEVEL 0 door",
)

# Shot 8: Inside cramped dusty LEVEL 0 broom closet — Brian V.O. Line 5 + sweeping calmly with mop!
shot(
    S[5] - 2, IN_BROOM,
    [A("brian", 0.1, -3.5, yaw=14, face="calm", clips=[("holdSmall", -10)], faces=[(W(5, 6), "bigHappy")])],
    lambda n: push(n, (0.0, 3.9, -3.6), 7.8, -12, 6, 0.14),
    [
        {"type": "crookedFrame", "pos": [0.2, 5.4, -5.85], "tilt": 0.36},
        {"type": "mopProp", "handOf": 0, "hands": "R", "sweep": True},
    ],
    note="L5: Inside LEVEL 0 broom closet, Brian sweeps calmly",
)

# Shot 9: Line 6 ("Honestly, this mop just needed a friend.") + straightens crooked frame -> 0.35s SILENCE!
str_f = B["straighten"] + 2
shot(
    S[6] - 2, IN_BROOM,
    [A("brian", 0.1, -3.7, yaw=10, face="bigHappy",
       clips=[("holdSmall", -10), ("reachForward", str_f)],
       faces=[(W(6, 4), "happyArcs"), (str_f, "confident")])],
    lambda n: push(n, (0.1, 4.4, -4.0), 7.2, 10, 5, 0.08),
    lambda n, a=S[6] - 2: [
        {"type": "crookedFrame", "pos": [0.2, 5.4, -5.85], "tilt": 0.36, "straightAt": str_f - a},
        {"type": "mopProp", "handOf": 0, "hands": "R", "sweep": False, "hideAt": str_f - a},
    ],
    note="L6: Mop needed a friend + straightens crooked frame",
)
sfx(str_f + 4, "click", -3)

# Shot 10: DIIING! Purple-gold magic shockwave BLASTS the jammed chair across the hallway floor! Sign -> LEVEL 1!
shot(
    B["lvl1_ding"], HALL_COZY,
    [],
    lambda n: [K(0, (0.4, 4.4, 1.4), 14.0, 14, 7), K(n, (0.0, 5.4, 0.5), 11.8, 4, 5, "easeOutSine")],
    [
        door("rusty", startOpen=False),
        sign("LEVEL 0", "BROOM CLOSET", "rusty", states=[
            [0, "LEVEL 0", "BROOM CLOSET", "rusty"],
            [6, "CALM +1", "LEVEL UP!", "purpleGold"],
            [20, "LEVEL 1", "COZY ROOM", "purpleGold"],
        ]),
        {"type": "schoolChair", "pos": [1.35, 0, 1.35], "jammed": True, "rotY": 3.1416, "blastAt": 6, "blastDur": 28, "blastX": 2.4, "blastZ": 5.0},
        {"type": "levelExpand", "pos": [0, 4.5, 0.4], "at": 6, "dur": 28, "radius": 8.0},
        {"type": "portalFlash", "pos": [0, 4.4, 0.3], "at": 6, "dur": 16, "size": 7.0, "intensity": 0.38},
    ],
    shake=[(B["lvl1_ding"] + 6, B["lvl1_ding"] + 16, [1.1, 0.9])],
    note="LEVEL 1 DING! Shockwave blasts chair away!",
    action=True,
)
sfx(B["lvl1_ding"] + 6, "bell_pop", 1.5); sfx(B["lvl1_ding"] + 6, "riser_burst", -4); sfx(B["lvl1_ding"] + 9, "whoosh_short", -2)

# Shot 11: Josh walks up curious, opens door & sees the warm LEVEL 1 COZY ROOM! (beats + Line 7)
open1_f = B["josh_open"] + 14
shot(
    B["josh_open"], HALL_COZY,
    [
        A("josh", 3.4, 3.2, yaw=-42, face="thinking",
          path=[(B["josh_open"], 3.4, 3.2), (open1_f, 1.5, 2.2)],
          clips=[("walk", B["josh_open"] - 4), ("reachForward", open1_f - 4), ("armsUp", S[7] + 6)],
          faces=[(open1_f + 6, "surprised"), (W(7, 5), "amazed")]),
        A("brian", -1.2, -5.8, yaw=18, face="bigHappy", clips=[("wave", open1_f + 4)]),
    ],
    lambda n: [K(0, (0.5, 4.6, 1.2), 11.5, 16, 6), K(n, (0.2, 4.5, -1.8), 10.5, 8, 7, "easeOutSine")],
    lambda n, a=B["josh_open"]: [
        door("rusty", openAt=open1_f - a, openDur=14),
        sign("LEVEL 1", "COZY ROOM", "purpleGold"),
    ],
    note="L7: Josh opens door & sees LEVEL 1 COZY ROOM",
)
sfx(open1_f, "door_creak", -3); sfx(open1_f + 10, "pop_c", -4)

# Shot 12: Inside cozy room — Brian explains rule (Line 8)
shot(
    S[8] - 2, IN_COZY,
    [
        A("brian", -1.3, -7.2, yaw=20, face="thinking", clips=[("shrugOut", S[8] + 4)], faces=[(W(8, 5), "bigHappy")]),
        A("josh", 1.9, -6.2, yaw=-30, face="amazed", look=[-0.04, 0.0], faces=[(W(8, 7), "happyArcs")]),
    ],
    lambda n: push(n, (0.0, 4.2, -8.5), 11.5, -8, 7, 0.14),
    note="L8: Inside LEVEL 1 COZY ROOM, Brian explains rule",
)

# Shot 13: Close-up on excited Josh (Line 9: "Wait. Go make him mad RIGHT NOW!")
shot(
    S[9] - 2, IN_COZY,
    [
        A("josh", 1.2, -6.4, yaw=-10, face="surprised", clips=[("pointUp", W(9, 1)), ("cheerLoop", W(9, 5))], faces=[(W(9, 1), "happyArcs")]),
        A("brian", -2.2, -7.2, yaw=35, face="bigHappy"),
    ],
    close_cam(1.0, -6.4, 8.0, -10, 4, amount=0.07),
    note="L9: Josh excited 'Go make him mad RIGHT NOW!'",
)
sfx(W(9, 5), "pop_b", -4)

# ---------------- ACT 3: LEVEL 10 ARCADE (0:42 - 1:14) ----------------
# Shot 14: School hallway with laughing students — Kyle bumps Brian & spills soda on shoe + Line 10!
spill_f = B["soda_bump"] + 10
shot(
    B["soda_bump"], HALL_COZY,
    [
        A("kyle", -3.4, 7.0, yaw=76, face="smug",
          path=[(B["soda_bump"], -3.4, 7.0), (spill_f, -1.2, 6.4)],
          clips=[("walk", B["soda_bump"] - 4), ("handRight", spill_f - 4)],
          faces=[(S[10], "cocky"), (W(10, 5), "laugh")]),
        A("brian", 1.1, 6.4, yaw=-70, face="calm", clips=[("startle", spill_f + 4)], faces=[(spill_f + 4, "surprised"), (S[10] + 10, "calm")]),
    ],
    lambda n: push(n, (0.0, 3.6, 6.4), 10.6, 4, 8, 0.14),
    lambda n, a=B["soda_bump"]: [
        door("rusty", startOpen=False),
        sign("LEVEL 1", "COZY ROOM", "purpleGold"),
        {"type": "sodaSpill", "handOf": 0, "hands": "R", "spillAt": spill_f - a, "target": [1.0, 0.1, 6.4]},
    ],
    crowds=hall_crowds("laugh", walk=0.25, seed=31),
    note="L10: Kyle bumps Brian & spills soda on sneaker",
    action=True,
)
sfx(spill_f, "whoosh_quick", -2); sfx(spill_f + 4, "pop_soft", -2)

# Shot 15: Brian smiles calmly & hands Kyle a crisp napkin (Line 11)
shot(
    S[11] - 2, HALL_COZY,
    [
        A("brian", 1.1, 6.4, yaw=-68, face="bigHappy", clips=[("handRight", S[11] + 6)], faces=[(W(11, 2), "happyArcs")]),
        A("kyle", -1.2, 6.4, yaw=68, face="smug", faces=[(W(11, 4), "surprised"), (W(11, 7), "suspicious")]),
    ],
    lambda n: push(n, (0.2, 4.3, 6.4), 8.8, -14, 5, 0.08),
    [
        door("rusty", startOpen=False),
        sign("LEVEL 1", "COZY ROOM", "purpleGold"),
        {"type": "napkinProp", "handOf": 0, "hands": "R"},
    ],
    crowds=hall_crowds("neutralTalk", walk=0.15, seed=32),
    note="L11: Brian calmly offers napkin",
)

# Shot 16: Background closet door flashes purple-gold -> DIIING! LEVEL 10: ARCADE!
shot(
    B["lvl10_ding"], HALL_ARC,
    [
        A("brian", 2.2, 7.6, yaw=-150, face="bigHappy"),
        A("kyle", -2.4, 7.6, yaw=150, face="surprised"),
    ],
    lambda n: [K(0, (0, 6.2, 0.5), 14.2, 0, 5), K(n, (0, 8.2, 0.2), 10.6, 0, 4, "easeOutSine")],
    [
        door("rusty", startOpen=False),
        sign("LEVEL 1", "COZY ROOM", "purpleGold", states=[
            [0, "LEVEL 1", "COZY ROOM", "purpleGold"],
            [8, "LEVEL 10", "ARCADE", "purpleGold"],
        ]),
        {"type": "levelExpand", "pos": [0, 5.6, 0.4], "at": 8, "dur": 26, "radius": 8.5},
        {"type": "portalFlash", "pos": [0, 5.0, 0.3], "at": 8, "dur": 16, "size": 7.5, "intensity": 0.36},
    ],
    shake=[(B["lvl10_ding"] + 8, B["lvl10_ding"] + 16, [0.9, 0.8])],
    note="LEVEL 10 ARCADE DING!",
    action=True,
)
sfx(B["lvl10_ding"] + 8, "bell_pop", 1.5); sfx(B["lvl10_ding"] + 11, "pop_c", -2)

# Shot 17: 2.6s VISUAL TREAT INSIDE LEVEL 10 NEON ARCADE! Brian & Josh celebrating w/ giant milkshakes!
shot(
    B["arcade_inside"], IN_ARCADE,
    [
        A("brian", -1.6, -10.4, yaw=16, face="bigHappy", clips=[("holdSmall", -10), ("cheerLoop", B["arcade_inside"] + 28)], faces=[(B["arcade_inside"] + 24, "laugh")]),
        A("josh", 1.7, -10.6, yaw=-16, face="happyArcs", clips=[("cheerLoop", -10), ("holdSmall", B["arcade_inside"] + 34)], faces=[(B["arcade_inside"] + 20, "laugh")]),
    ],
    lambda n: [K(0, (0, 4.6, -13.0), 16.5, -10, 9), K(n, (0, 4.4, -12.0), 13.0, 8, 7, "easeInOutSine")],
    [
        {"type": "milkshakeCup", "handOf": 0, "hands": "R", "color": "#b868ff", "offset": [0, 0.32, 0.4]},
        {"type": "milkshakeCup", "handOf": 1, "hands": "L", "color": "#ff78b4", "offset": [0, 0.32, 0.4]},
    ],
    fov=50,
    note="Visual showcase inside LEVEL 10 NEON ARCADE",
    action=True,
)
sfx(B["arcade_inside"] + 2, "transition", -2); sfx(B["arcade_inside"] + 26, "crowd_cheer", -8)

# Shot 18: Brian & Josh stroll out of the tiny broom-closet door w/ giant milkshakes + Line 12!
shot(
    B["arcade_exit"], HALL_ARC,
    [
        A("brian", -0.8, 0.5, yaw=12, face="confident",
          path=[(B["arcade_exit"], -0.8, 0.5), (S[12] + 10, -1.2, 4.2)],
          clips=[("walk", B["arcade_exit"] - 4), ("holdSmall", S[12] + 6)],
          faces=[(S[12], "bigHappy")]),
        A("josh", 0.9, -0.5, yaw=-10, face="laugh",
          path=[(B["arcade_exit"], 0.9, -0.5), (S[12] + 12, 1.3, 4.2)],
          clips=[("walk", B["arcade_exit"] - 4), ("holdSmall", S[12] + 6)],
          faces=[(W(12, 1), "happyArcs")]),
        A("kyle", -3.2, 6.2, yaw=125, face="surprised", look=[0.04, 0.0]),
    ],
    lambda n: [K(0, (0, 4.4, 2.2), 11.5, 4, 6), K(n, (0, 4.3, 4.0), 9.4, 0, 5, "easeOutSine")],
    [
        door("rusty", startOpen=True, closeAt=16, closeDur=10),
        sign("LEVEL 10", "ARCADE", "purpleGold"),
        {"type": "milkshakeCup", "handOf": 0, "hands": "L", "color": "#b868ff", "offset": [-0.1, 0.35, 0.38]},
        {"type": "milkshakeCup", "handOf": 1, "hands": "R", "color": "#ff78b4", "offset": [0.1, 0.35, 0.38]},
    ],
    note="L12: Brian & Josh exit tiny door with milkshakes",
    action=True,
)

# Shot 19: Kyle suspicious (Line 13: "Wait a second. Where did you get that?!")
shot(
    S[13] - 2, HALL_ARC,
    [A("kyle", -1.5, 5.2, yaw=22, face="suspicious", clips=[("pointUp", W(13, 3))], faces=[(W(13, 3), "angryTalk")])],
    close_cam(-1.5, 5.2, 8.2, 14, 4, amount=0.08),
    [door("rusty", startOpen=False), sign("LEVEL 10", "ARCADE", "purpleGold")],
    note="L13: Kyle suspicious 'Where did you get that?!'",
)

# Shot 20: Brian calmly offers milkshake (Line 14: "Broom closet. Want a sip?")
shot(
    S[14] - 2, HALL_ARC,
    [
        A("brian", 0.5, 4.6, yaw=-12, face="confident", clips=[("holdSmall", -10)], faces=[(W(14, 2), "wink")]),
        A("josh", 2.6, 4.8, yaw=-26, face="laugh"),
    ],
    close_cam(0.6, 4.6, 8.4, -10, 4, amount=0.07),
    [
        door("rusty", startOpen=False),
        sign("LEVEL 10", "ARCADE", "purpleGold"),
        {"type": "milkshakeCup", "handOf": 0, "hands": "R", "color": "#b868ff", "offset": [0.05, 0.34, 0.42]},
    ],
    note="L14: Brian 'Broom closet. Want a sip?'",
)

# Shot 21: Tense close-up on Kyle narrowing eyes at glowing LEVEL 10 (Line 15)
shot(
    S[15] - 2, HALL_ARC,
    [A("kyle", -0.4, 4.2, yaw=8, face="suspicious", look=[0.0, -0.04], clips=[("fists", W(15, 2))], faces=[(W(15, 3), "determined")])],
    close_cam(-0.4, 4.2, 7.6, 8, 3, amount=0.08),
    [door("rusty", startOpen=False), sign("LEVEL 10", "ARCADE", "purpleGold")],
    note="L15: Kyle whispering 'I'm getting inside that closet'",
)
sfx(S[15], "riser", -6)

# ---------------- ACT 4: LEVEL 25 -> 100 -> 999 (1:14 - 1:52) ----------------
# Shot 22: Brian V.O. Line 16 — Kyle marches through crowded hallway determined
shot(
    S[16] - 2, HALL_ARC,
    [
        A("kyle", -3.0, 9.5, yaw=172, face="determined",
          path=[(S[16] - 2, -3.0, 9.5), (E[16], -1.4, 6.2)],
          clips=[("walk", S[16] - 6)]),
        A("brian", 1.2, 5.8, yaw=-35, face="calm", clips=[("holdSmall", -10)]),
    ],
    lambda n: push(n, (-0.8, 4.5, 7.0), 12.2, 16, 6, 0.16),
    [
        door("rusty", startOpen=False),
        sign("LEVEL 10", "ARCADE", "purpleGold"),
        {"type": "schoolBooks", "handOf": 1, "hands": "both"},
    ],
    crowds=hall_crowds("surprised", walk=0.3, seed=41),
    note="L16: Kyle figured out the rule. Sort of.",
)

# Shot 23: Line 17 — Kyle shouts insults & knocks Brian's books flying! -> DING! LEVEL 25!
knock_f = W(17, 4)
shot(
    S[17] - 2, HALL_ARC,
    [
        A("kyle", -1.4, 6.0, yaw=64, face="angryTalk", clips=[("fists", -10), ("castForward", knock_f - 3)], faces=[(knock_f, "grittedAngry")]),
        A("brian", 1.2, 6.0, yaw=-64, face="calm", clips=[("holdSmall", -10), ("shrugOut", knock_f + 8)], faces=[(knock_f + 8, "bigHappy")]),
    ],
    lambda n: push(n, (0.0, 4.3, 5.5), 11.4, 4, 6, 0.14),
    lambda n, a=S[17] - 2: [
        door("rusty", startOpen=False),
        sign("LEVEL 10", "ARCADE", "purpleGold", states=[
            [0, "LEVEL 10", "ARCADE", "purpleGold"],
            [knock_f - a + 10, "LEVEL 25", "UPGRADED!", "purpleGold"],
        ]),
        {"type": "schoolBooks", "pos": [0.9, 2.8, 6.0], "dropAt": knock_f - a},
        {"type": "levelExpand", "pos": [0, 5.5, 0.4], "at": knock_f - a + 10, "dur": 22, "radius": 6.5},
    ],
    shake=[(knock_f, knock_f + 8, [0.7, 0.6])],
    crowds=hall_crowds("surprised", walk=0.2, seed=42),
    note="L17: Kyle knocks Brian's books -> DING LEVEL 25!",
    action=True,
)
sfx(knock_f, "whoosh_quick", -1); sfx(knock_f + 4, "pop_b", -2); sfx(knock_f + 10, "bell_pop", 0.5)

# Shot 24: Kyle tosses notebook high in the air -> Brian catches it smiling! -> DING! LEVEL 100!
toss_f = B["books_toss"] + 6
catch_f = toss_f + 24
shot(
    B["books_toss"], HALL_ARC,
    [
        A("kyle", -1.8, 5.8, yaw=58, face="grittedAngry", clips=[("throwTray", toss_f - 4)], faces=[(catch_f, "surprised")]),
        A("brian", 1.8, 5.8, yaw=-58, face="bigHappy", clips=[("armsUp", catch_f - 4), ("cheerLoop", catch_f + 4)], faces=[(catch_f, "happyArcs")]),
    ],
    lambda n: [K(0, (0, 5.2, 5.2), 13.0, 0, 6), K(18, (0, 6.4, 5.2), 12.6, 0, 2, "easeOutSine"), K(n, (0.5, 4.8, 4.6), 11.2, -6, 6, "easeInOutSine")],
    lambda n, a=B["books_toss"]: [
        door("rusty", startOpen=False),
        sign("LEVEL 25", "UPGRADED!", "purpleGold", states=[
            [0, "LEVEL 25", "UPGRADED!", "purpleGold"],
            [catch_f - a + 4, "LEVEL 100", "SUPER ROOM!", "purpleGold"],
        ]),
        {"type": "schoolBooks", "mode": "toss", "tossAt": toss_f - a, "tossDur": 24, "from": [-1.4, 3.2, 5.8], "to": [1.6, 3.6, 5.8], "arc": 4.8},
        {"type": "levelExpand", "pos": [0, 5.5, 0.4], "at": catch_f - a + 4, "dur": 22, "radius": 7.5},
    ],
    crowds=hall_crowds("happyArcs", cheer=0.5, walk=0.1, seed=43),
    motion_blur="off",
    note="Notebook tossed & caught -> DING LEVEL 100!",
    action=True,
)
sfx(toss_f, "whoosh_air", -2); sfx(catch_f, "pop_c", -1); sfx(catch_f + 4, "bell_pop", 1.0)

# Shot 25: Brian smiles (Line 18: "Thanks for the workout, Kyle!")
shot(
    S[18] - 2, HALL_ARC,
    [A("brian", 1.4, 5.6, yaw=-14, face="bigHappy", clips=[("wave", S[18])], faces=[(W(18, 3), "wink")])],
    close_cam(1.4, 5.6, 7.8, -10, 4, amount=0.07),
    [door("rusty", startOpen=False), sign("LEVEL 100", "SUPER ROOM!", "purpleGold")],
    note="L18: Brian 'Thanks for the workout, Kyle!'",
)

# Shot 26: Kyle frustrated (Line 19: "WHY aren't you mad?!")
shot(
    S[19] - 2, HALL_ARC,
    [A("kyle", -1.4, 5.6, yaw=18, face="scream", clips=[("fists", -10), ("armsUp", W(19, 1))], faces=[(W(19, 2), "grittedAngry")])],
    close_cam(-1.4, 5.6, 7.8, 12, 4, amount=0.08),
    [door("rusty", startOpen=False), sign("LEVEL 100", "SUPER ROOM!", "purpleGold")],
    shake=[(S[19], W(19, 2), [0.6, 0.5])],
    note="L19: Kyle frustrated 'WHY aren't you mad?!'",
)

# Shot 27: Golden keychain drops from Kyle's pocket -> Brian notices & picks it up!
drop_kc = B["keychain_drop"] + 4
shot(
    B["keychain_drop"], HALL_ARC,
    [
        A("kyle", -1.6, 5.6, yaw=-120, face="angryFrown",
          path=[(B["keychain_drop"], -1.6, 5.6), (BE["keychain_drop"], -3.4, 4.6)],
          clips=[("walk", B["keychain_drop"] - 4)]),
        A("brian", 1.4, 5.8, yaw=-50, face="calm", look=[-0.04, 0.04],
          path=[(B["keychain_drop"] + 10, 1.4, 5.8), (BE["keychain_drop"], -0.2, 5.6)],
          clips=[("walk", B["keychain_drop"] + 10), ("reachForward", B["keychain_drop"] + 22)],
          faces=[(B["keychain_drop"] + 12, "surprised")]),
    ],
    lambda n: [K(0, (-0.5, 2.2, 5.4), 9.5, 8, 16), K(n, (-0.4, 2.6, 5.6), 8.2, 4, 14, "easeOutSine")],
    lambda n, a=B["keychain_drop"]: [
        door("rusty", startOpen=False),
        sign("LEVEL 100", "SUPER ROOM!", "purpleGold"),
        {"type": "goldKeychain", "dropAt": drop_kc - a, "from": [-1.8, 2.3, 5.6], "to": [-0.8, 0.24, 5.6], "scale": 1.6},
    ],
    note="Kyle drops golden keychain -> Brian picks it up",
    action=True,
)
sfx(drop_kc + 8, "money", -4)

# Shot 28: Brian gently hands Kyle the golden keychain (Line 20 + V.O. Line 21: "Real kindness? Jackpot.")
shot(
    S[20] - 2, HALL_ARC,
    [
        A("brian", 0.8, 5.4, yaw=-65, face="bigHappy", clips=[("handRight", S[20] + 2)], faces=[(S[21], "confident")]),
        A("kyle", -1.4, 5.4, yaw=68, face="angryFrown", faces=[(W(20, 3), "surprised"), (S[21], "amazed")]),
    ],
    lambda n: push(n, (-0.2, 4.2, 5.4), 8.6, -6, 5, 0.09),
    [
        door("rusty", startOpen=False),
        sign("LEVEL 100", "SUPER ROOM!", "purpleGold"),
        {"type": "goldKeychain", "handOf": 0, "hands": "R", "scale": 1.6},
    ],
    note="L20-21: Brian returns golden keychain -> 'Real kindness? Jackpot.'",
)
sfx(W(21, 2), "money", -1)

# Shot 29: MEGA DIIIING! Hallway shakes! Sign flashes PURE KINDNESS BONUS -> 100 -> 500 -> 999 PENTHOUSE!
shot(
    B["mega_ding_999"], HALL_PENT,
    [
        A("brian", 2.6, 6.8, yaw=-150, face="amazed", clips=[("cheerLoop", B["mega_ding_999"] + 16)]),
        A("kyle", -2.6, 6.8, yaw=150, face="surprised", clips=[("armsUp", B["mega_ding_999"] + 12)], faces=[(B["mega_ding_999"] + 28, "determined")]),
    ],
    lambda n: [K(0, (0, 6.4, 0.5), 14.8, 0, 5), K(n, (0, 8.6, 0.2), 10.6, 0, 3, "easeOutSine")],
    [
        door("rusty", startOpen=False),
        sign("LEVEL 100", "SUPER ROOM!", "purpleGold",
             subBarText="PURE KINDNESS BONUS!", kindnessAt=4, subBarHideAt=46,
             states=[
                 [0, "LEVEL 100", "SUPER ROOM!", "purpleGold"],
                 [12, "LEVEL 500", "MEGA UPGRADE!", "purpleGold"],
                 [28, "LEVEL 999", "PENTHOUSE", "purpleGold"],
             ]),
        {"type": "levelExpand", "pos": [0, 5.6, 0.4], "at": 12, "dur": 26, "radius": 10.0},
        {"type": "levelExpand", "pos": [0, 5.6, 0.4], "at": 28, "dur": 28, "radius": 12.0, "theme": "gold"},
        {"type": "portalFlash", "pos": [0, 5.2, 0.4], "at": 28, "dur": 22, "size": 9.0, "intensity": 0.42},
    ],
    shake=[(B["mega_ding_999"] + 12, B["mega_ding_999"] + 46, [1.0, 0.9])],
    note="MEGA DING! 100 -> 500 -> 999 PENTHOUSE!",
    action=True,
)
sfx(B["mega_ding_999"] + 4, "riser_burst", -1); sfx(B["mega_ding_999"] + 12, "bell_pop", 1.0); sfx(B["mega_ding_999"] + 28, "bell_pop", 2.5); sfx(B["mega_ding_999"] + 30, "crowd_cheer", -3)

# Shot 30: Rapid 1.7s return to hook: Kyle kicks open, sprints in -> BONK on purple barrier! (Brian clearly to the left, never blocking lens!)
rbonk_f = B["return_bonk"] + 30
shot(
    B["return_bonk"], HALL_PENT,
    [
        A("kyle", 0.0, 4.4, yaw=180, face="grittedAngry",
          path=[(B["return_bonk"], 0.0, 4.4), (B["return_bonk"] + 12, 0.0, 3.6), (rbonk_f, 0.0, 1.05), (rbonk_f + 12, 0.0, 2.4)],
          clips=[("bigKick", B["return_bonk"] - 2), ("runLeaning", B["return_bonk"] + 12), ("startle", rbonk_f), ("slipFall", rbonk_f + 6), ("sitFloor", rbonk_f + 16)],
          faces=[(rbonk_f, "hollowShock"), (rbonk_f + 10, "angryFrown")]),
        A("brian", -3.4, 4.6, yaw=135, face="calm"),
    ],
    lambda n: [K(0, (0, 5.0, 0.8), 12.2, 22, 6), K(n, (0, 4.2, 1.8), 9.6, 20, 8, "easeOutSine")],
    lambda n, a=B["return_bonk"]: [
        door("rusty", openAt=8, openDur=8, kick=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        barrier("purple", hitAt=rbonk_f - a, hitUV=[0.5, 0.54]),
        {"type": "portalFlash", "pos": [0, 4.4, 0.3], "at": 8, "dur": 14, "size": 7.0, "intensity": 0.32},
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    shake=[(B["return_bonk"] + 8, B["return_bonk"] + 15, [0.9, 0.8]), (rbonk_f, rbonk_f + 10, [1.4, 1.1])],
    motion_blur="off",
    note="Fast return to hook: kick -> sprint -> BONK!",
    action=True,
)
sfx(B["return_bonk"] + 8, "kick_slam", 0.5); sfx(rbonk_f, "barrier_bonk", 2.0)

# Shot 31: Kyle on floor screaming Line 22 ("LET ME IN! I BUILT THIS! I bullied you for ten minutes!")
shot(
    S[22] - 2, HALL_PENT,
    [A("kyle", 0.0, 2.4, yaw=12, face="scream", clips=[("sitFloor", -10)], faces=[(W(22, 5), "grittedAngry"), (W(22, 9), "angryTalk")])],
    lambda n: push(n, (0.0, 3.3, 2.4), 8.2, 14, 10, 0.08),
    [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold"),
        barrier("purple"),
    ],
    shake=[(S[22], W(22, 5), [0.55, 0.45])],
    note="L22: Kyle screams 'LET ME IN! I BUILT THIS!'",
)

# ---------------- ACT 5: THE BARRIER & HEARTFELT TURN (1:52 - 2:28) ----------------
# Shot 32: Brian stands calmly inside threshold -> golden KINDNESS ONLY lights up under LEVEL 999! (Line 23)
shot(
    S[23] - 2, HALL_PENT,
    [
        A("brian", 0.0, -2.2, yaw=0, face="calm", clips=[("pointUp", W(23, 1))], faces=[(W(23, 2), "confident")]),
        A("kyle", -1.4, 3.2, yaw=150, face="angryFrown"),
    ],
    lambda n: [K(0, (0, 5.2, 0.0), 11.4, 12, 6), K(n, (0, 7.6, 0.2), 10.2, 6, 4, "easeOutSine")],
    [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=6),
        barrier("purple"),
    ],
    note="L23: Brian 'Read the sign, Kyle.' + KINDNESS ONLY lights up!",
    action=True,
)
sfx(S[23] + 4, "bell_pop", -2)

# Shot 33: Kyle forces a fake compliment (Line 24, 3/4 FRONT face visible!) then turns to tap barrier -> ZAP!
zap_f = B["zap_finger"] + 8
shot(
    S[24] - 2, HALL_PENT,
    [
        A("kyle", 0.1, 2.3, yaw=34, face="nervous",
          yawKeys=[{"f": 0, "v": 32}, {"f": max(1, zap_f - (S[24] - 2) - 10), "v": 34}, {"f": max(2, zap_f - (S[24] - 2) - 2), "v": 158, "ease": "easeInOutSine"}],
          path=[(S[24] - 2, 0.1, 2.3), (zap_f - 8, 0.1, 2.3), (zap_f, 0.0, 1.15), (zap_f + 12, 0.2, 2.6)],
          clips=[("shrugOut", W(24, 2)), ("reachForward", zap_f - 6), ("startle", zap_f)],
          faces=[(W(24, 3), "bigHappy"), (zap_f, "hollowShock"), (zap_f + 10, "embarrassed")]),
        A("brian", -1.1, -2.4, yaw=14, face="deadpan"),
    ],
    lambda n: push(n, (0.0, 4.6, 1.4), 9.4, 20, 5, 0.08),
    lambda n, a=S[24] - 2: [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=0),
        barrier("purple", hitAt=zap_f - a, hitUV=[0.52, 0.45]),
    ],
    shake=[(zap_f, zap_f + 8, [0.85, 0.7])],
    note="L24 + ZAP: Kyle fake-compliments (face visible!) & gets zapped by barrier",
    action=True,
)
sfx(zap_f, "barrier_zap", 1.5); sfx(zap_f + 1, "pop_b", -2)

# Shot 34: Josh deadpans (Line 25: "Yeah, the door didn't buy that.")
shot(
    S[25] - 2, HALL_PENT,
    [
        A("josh", 2.1, -2.4, yaw=-16, face="deadpan", clips=[("shrugOut", S[25] + 4)], faces=[(W(25, 4), "smug")]),
        A("brian", -0.6, -2.5, yaw=10, face="calm"),
    ],
    close_cam(1.6, -2.4, 8.8, -14, 5, amount=0.07),
    [door("rusty", startOpen=True), sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=0), barrier("purple")],
    note="L25: Josh 'Yeah, the door didn't buy that.'",
)

# Shot 35: Brian asks gently (Line 26: "Kyle... you already live in a real mansion. Why do you want my closet?")
shot(
    S[26] - 2, HALL_PENT,
    [A("brian", 0.0, -2.2, yaw=6, face="calm", look=[0.0, 0.01], faces=[(W(26, 8), "worried")])],
    close_cam(0.0, -2.2, 8.2, 8, 4, amount=0.06),
    [door("rusty", startOpen=True), sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=0), barrier("purple", opacity=0.28)],
    note="L26: Brian asks gently why Kyle wants his closet",
)

# Shot 36: SILENCE -> soft piano enters. Tight emotional close-up on Kyle lowering his head (Lines 27 & 28)
shot(
    B["quiet_beat"], HALL_PENT,
    [A("kyleFriendly", 0.0, 2.8, yaw=14, face="worried", look=[0.0, 0.04],
       clips=[("lookDownSlow", B["quiet_beat"] + 2)],
       faces=[(S[27], "sad"), (S[28], "welling")])],
    lambda n: push(n, (0.0, 4.45, 2.8), 7.6, 12, 4, 0.07),
    [door("rusty", startOpen=True), barrier("purple", opacity=0.22)],
    note="L27-28: Emotional Kyle 'Because nobody knocks on my door'",
)

# Shot 37: Brian smiles warmly & reaches hand right through the barrier (Line 29: "Well... you're invited. Come on in.")
shot(
    S[29] - 2, HALL_PENT,
    [
        A("brian", 0.0, -1.6, yaw=8, face="calm",
          clips=[("reachForward", W(29, 2))],
          faces=[(W(29, 2), "bigHappy")]),
        A("kyleFriendly", -0.8, 2.8, yaw=165, face="sad", faces=[(W(29, 3), "surprised")]),
    ],
    lambda n: push(n, (-0.2, 4.4, 0.4), 9.4, 24, 5, 0.08),
    [door("rusty", startOpen=True), sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=0), barrier("purple")],
    note="L29: Brian reaches through barrier 'Come on in.'",
    action=True,
)

# Shot 38: THE MELT! Purple barrier dissolves into golden sparkles & Kyle steps slowly inside in pure awe! (+ Line 30)
melt_f = B["barrier_melt"] + 4
step_f = B["barrier_melt"] + 18
shot(
    B["barrier_melt"], HALL_PENT_GOLD,
    [
        A("kyleFriendly", 0.0, 2.4, yaw=180, face="surprised",
          path=[(B["barrier_melt"], 0.0, 2.4), (step_f, 0.0, 2.4), (E[30], -0.4, -3.6)],
          clips=[("walk", step_f)],
          faces=[(step_f + 4, "amazed"), (W(30, 3), "happyArcs")]),
        A("brian", 2.0, -3.2, yaw=-35, face="bigHappy", clips=[("wave", step_f + 4)]),
    ],
    lambda n: [K(0, (0.0, 4.6, 0.2), 10.6, 16, 6), K(n, (0.2, 4.8, -4.5), 11.4, -10, 7, "easeInOutSine")],
    lambda n, a=B["barrier_melt"]: [
        door("rusty", startOpen=True),
        sign("LEVEL 999", "PENTHOUSE", "purpleGold", kindnessAt=0),
        barrier("purple", meltAt=melt_f - a, meltDur=26),
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    note="L30: Barrier melts in gold sparkles -> Kyle steps in amazed!",
    action=True,
)
sfx(melt_f, "bell_pop", 1.0); sfx(melt_f + 6, "pop_soft_in", -3)

# Shot 39: Little DING! Giant hot pizza pops onto marble table! Josh cheers (Line 31)
pop_pz = B["pizza_pop"] + 6
shot(
    B["pizza_pop"], IN_PENT,
    [
        A("josh", 6.2, -9.2, yaw=0, face="surprised",
          clips=[("cheerLoop", S[31] + 2)],
          faces=[(pop_pz + 4, "amazed"), (S[31], "happyArcs")]),
        A("brian", 2.2, -8.2, yaw=32, face="bigHappy"),
        A("kyleFriendly", 0.2, -8.6, yaw=40, face="laugh"),
    ],
    lambda n: [K(0, (5.8, 3.0, -6.6), 8.2, -16, 14), K(n, (5.2, 3.6, -7.2), 9.6, -12, 10, "easeOutSine")],
    lambda n, a=B["pizza_pop"]: [
        {"type": "hotPizza", "pos": [6.2, 1.74, -6.4], "appearAt": pop_pz - a},
        {"type": "ding", "at": pop_pz - a, "pos": [6.2, 2.4, -6.4], "radius": 3.5},
        {"type": "floatChair", "pos": [0, 0.55, -16.2]},
    ],
    note="L31: DING! Giant hot pizza pops in + Josh wants ice cream!",
    action=True,
)
sfx(pop_pz, "bell_pop", 1.0); sfx(pop_pz + 2, "pop_c", -2)

# ---------------- ACT 6: NANA STEALS THE SHOW (2:28 - 2:55) ----------------
# Shot 40: Cut to Nana's cozy living room — Brian proudly shows PhotoPhone (Line 32)
shot(
    B["nana_cut"], NANA_CLOSED,
    [
        A("brian", -1.2, 0.5, yaw=42, face="bigHappy", clips=[("showPhone", -10)], faces=[(W(32, 3), "happyArcs")]),
        A("nana", 1.3, 0.4, yaw=-42, face="calm", faces=[(W(32, 2), "bigHappy")]),
        A("josh", -3.4, -0.4, yaw=36, face="happyArcs"),
        A("kyleFriendly", 3.5, -0.5, yaw=-38, face="bigHappy"),
    ],
    lambda n: push(n, (0.0, 4.1, 0.4), 9.2, 0, 5, 0.1),
    [
        door("nana", startOpen=False),
        {"type": "photoPhone", "handOf": 0, "hands": "R", "scale": 1.45, "offset": [0.15, 0.12, 0.35]},
    ],
    note="L32: Brian shows Nana the LEVEL 999 photo on his phone",
)
sfx(B["nana_cut"], "transition", -2)

# Shot 41: Nana chuckling smugly (Line 33: "Aww, how cute! Just like my little closet.")
shot(
    S[33] - 2, NANA_CLOSED,
    [
        A("nana", 0.6, 0.2, yaw=-14, face="laugh", clips=[("shrugOut", W(33, 4))], faces=[(W(33, 5), "smug")]),
        A("brian", -2.2, 0.4, yaw=40, face="bigHappy", faces=[(W(33, 6), "surprised")]),
    ],
    close_cam(0.6, 0.2, 8.2, -10, 4, amount=0.07),
    [door("nana", startOpen=False)],
    note="L33: Nana chuckles 'Just like my little closet'",
)

# Shot 42: Brian puzzled (Line 34: "Wait. YOUR closet?")
shot(
    S[34] - 2, NANA_CLOSED,
    [A("brian", -0.8, 0.4, yaw=16, face="surprised", look=[0.04, 0.0], clips=[("shrugOut", W(34, 1))], faces=[(W(34, 1), "thinking")])],
    close_cam(-0.8, 0.4, 7.8, 12, 4, amount=0.07),
    [door("nana", startOpen=False)],
    note="L34: Brian 'Wait. YOUR closet?'",
)

# Shot 43: EPIC REVEAL! Nana opens her broom closet -> LEVEL 999,999 FLOATING SKY KINGDOM + happy.mp3!
open_nana = B["nana_portal"] + 12
shot(
    B["nana_portal"], NANA_SKY,
    [
        A("nana", -2.7, -4.4, yaw=32, face="smug", clips=[("reachForward", B["nana_portal"] + 4), ("wave", open_nana + 14)]),
        A("brian", 2.5, -3.4, yaw=-35, face="surprised", clips=[("armsUp", open_nana + 6)], faces=[(open_nana + 6, "amazed")]),
        A("josh", 3.6, -2.0, yaw=-45, face="amazed"),
        A("kyleFriendly", -3.4, -2.4, yaw=42, face="amazed"),
    ],
    lambda n: [K(0, (0.0, 5.2, -6.2), 14.5, 4, 6), K(n, (0.0, 5.0, -8.5), 11.8, -3, 6, "easeOutSine")],
    lambda n, a=B["nana_portal"]: [
        door("nana", openAt=open_nana - a, openDur=16),
        sign("LEVEL 999,999", "SKY KINGDOM", "gold", style="nana", states=[
            [0, "NANA'S", "CLOSET", "rusty"],
            [open_nana - a + 2, "LEVEL 999,999", "SKY KINGDOM", "gold"],
        ]),
        barrier("gold", opacity=0.32),
        {"type": "portalFlash", "pos": [0, 4.3, -6.0], "at": open_nana - a, "dur": 20, "size": 8.0, "intensity": 0.34, "color": "#ffe87a"},
        {"type": "levelExpand", "pos": [0, 5.0, -5.8], "at": open_nana - a + 2, "dur": 26, "radius": 9.5, "theme": "gold"},
    ],
    shake=[(open_nana, open_nana + 10, [0.7, 0.6])],
    fov=48,
    note="EPIC REVEAL: Nana opens LEVEL 999,999 SKY KINGDOM!",
    action=True,
)
sfx(open_nana - 2, "door_creak", -3); sfx(open_nana + 2, "riser_burst", -1); sfx(open_nana + 4, "bell_pop", 2.0)

# Shot 44: Brian gasps (Line 35: "Nana... WHO bullied YOU?!")
shot(
    S[35] - 2, NANA_SKY,
    [A("brian", 2.0, -3.6, yaw=-14, face="hollowShock", clips=[("armsUp", W(35, 1))], faces=[(W(35, 2), "surprised")])],
    close_cam(2.0, -3.6, 7.8, -10, 4, amount=0.07),
    [door("nana", startOpen=True), sign("LEVEL 999,999", "SKY KINGDOM", "gold", style="nana"), barrier("gold", opacity=0.28)],
    note="L35: Brian gasps 'Nana... WHO bullied YOU?!'",
)

# Shot 45: Nana's iconic punchline (Line 36: "Oh, sweetie. I drove a school bus for forty years.")
shot(
    S[36] - 2, NANA_SKY,
    [A("nana", -2.2, -4.0, yaw=18, face="bigHappy", clips=[("nod", S[36] + 4), ("shrugOut", W(36, 5))], faces=[(W(36, 3), "smug"), (W(36, 8), "wink")])],
    close_cam(-2.2, -4.0, 8.2, 14, 4, amount=0.07),
    [door("nana", startOpen=True), sign("LEVEL 999,999", "SKY KINGDOM", "gold", style="nana"), barrier("gold", opacity=0.28)],
    note="L36: Nana 'I drove a school bus for forty years.'",
)

# Shot 46: Kyle steps excitedly into Nana's closet -> BONK off GOLDEN barrier -> lands sitting on rug! (+ Line 37)
nbonk_f = B["nana_bonk"] + 16
shot(
    B["nana_bonk"], NANA_SKY,
    [
        A("kyleFriendly", 0.2, -2.4, yaw=180, face="happyArcs",
          path=[(B["nana_bonk"], 0.2, -2.4), (nbonk_f, 0.0, -5.2), (nbonk_f + 12, 0.2, -3.4)],
          clips=[("walk", B["nana_bonk"] - 4), ("startle", nbonk_f), ("slipFall", nbonk_f + 5), ("sitFloor", nbonk_f + 14)],
          faces=[(nbonk_f, "hollowShock"), (S[37], "poutShock"), (W(37, 2), "sad")]),
        A("nana", -2.9, -4.2, yaw=28, face="smug"),
        A("brian", 2.8, -3.8, yaw=-28, face="laugh"),
    ],
    lambda n: [K(0, (0.0, 4.5, -5.0), 11.4, 16, 6), K(n, (0.2, 3.4, -3.8), 9.6, 12, 10, "easeOutSine")],
    lambda n, a=B["nana_bonk"]: [
        door("nana", startOpen=True),
        sign("LEVEL 999,999", "SKY KINGDOM", "gold", style="nana"),
        barrier("gold", hitAt=nbonk_f - a, hitUV=[0.5, 0.52]),
        {"type": "popText", "at": nbonk_f - a, "pos": [0, 6.2, -5.0], "text": "BONK!", "color": "#ffe066", "stroke": "#3a2408", "size": 1.6, "dur": 22},
    ],
    shake=[(nbonk_f, nbonk_f + 10, [1.3, 1.0])],
    motion_blur="off",
    note="L37: Kyle BONKS off Nana's golden barrier -> 'Come on! I said sorry!'",
    action=True,
)
sfx(nbonk_f, "barrier_bonk", 2.0); sfx(nbonk_f + 1, "gen_shock_sting", -3)

# Shot 47: FINAL PUNCHLINE! Nana smiling smugly holding out the broom (Line 38 + final DING!)
shot(
    S[38] - 2, NANA_SKY,
    [
        A("nana", -1.2, -3.8, yaw=18, face="smug",
          clips=[("handRight", W(38, 8))],
          faces=[(W(38, 8), "laugh")]),
        A("brian", 2.2, -3.6, yaw=-26, face="laugh", clips=[("cheerLoop", W(38, 9))]),
    ],
    lambda n: push(n, (-0.4, 4.4, -3.8), 8.6, 12, 4, 0.09),
    lambda n, a=S[38] - 2: [
        door("nana", startOpen=True),
        sign("LEVEL 999,999", "SKY KINGDOM", "gold", style="nana"),
        barrier("gold", opacity=0.3),
        {"type": "mopProp", "handOf": 0, "hands": "R", "at": W(38, 8) - a, "sweep": False},
        {"type": "ding", "at": B["end_ding"] - a + 2, "pos": [-0.5, 5.2, -3.2], "radius": 5.0},
        {"type": "popText", "at": B["end_ding"] - a + 2, "pos": [0, 6.4, -3.0], "text": "DING!", "color": "#ffd23c", "stroke": "#240840", "size": 1.8, "dur": 24},
    ],
    note="L38: Nana 'You were on my bus in third grade, Kyle. Grab a broom.' + DING!",
    action=True,
)
sfx(B["end_ding"] + 2, "bell_pop", 2.0)

# =================================================================== 4. HUD BADGE + OVERLAYS + CAPTIONS
# Smart HUD placement: shown ONLY on interior/close shots where the 3D wall plaque above the door is NOT at top-center!
# That guarantees ZERO collision between the 2D top badge and the 3D glowing door sign!
HUD = [
    {"f": 0,                    "off": True},                                              # Hook exterior shows huge 3D LEVEL 999 sign
    {"f": S[2] - 2,             "closet": {"level": 999,    "name": "PENTHOUSE"}},         # Inside pool shot
    {"f": S[3] - 2,             "off": True},                                              # Exterior + 24 HOURS EARLIER + shove_in
    {"f": S[5] - 2,             "closet": {"level": 0,      "name": "BROOM CLOSET"}},      # Inside Level 0 broom closet
    {"f": B["lvl1_ding"],       "off": True},                                              # Exterior Level 1 DING shows 3D sign
    {"f": S[8] - 2,             "closet": {"level": 1,      "name": "COZY ROOM"}},         # Inside Level 1 cozy room
    {"f": B["soda_bump"],       "off": True},                                              # Hallway exterior
    {"f": B["arcade_inside"],   "closet": {"level": 10,     "name": "ARCADE"}},            # Inside Level 10 neon arcade
    {"f": B["arcade_exit"],     "off": True},                                              # Hallway exterior shows 3D LEVEL 10/25/100/999 sign
    {"f": B["pizza_pop"],       "closet": {"level": 999,    "name": "PENTHOUSE"}},         # Inside Penthouse pizza celebration
    {"f": B["nana_cut"],        "off": True},                                              # Nana's room exterior shows 3D LEVEL 999,999 sign
    {"f": S[35] - 2,            "closet": {"level": 999999, "name": "SKY KINGDOM", "gold": True}},  # Close-ups during Nana punchline
    {"f": B["nana_bonk"],       "off": True},                                              # Wide shot with 3D LEVEL 999,999 sign
    {"f": S[38] - 2,            "closet": {"level": 999999, "name": "SKY KINGDOM", "gold": True}},  # Final Nana close-up
]

OVERLAYS = [
    {"f0": 10, "f1": 18, "kind": "flash", "color": "#ffe894"},
    {"f0": B["rewind_card"], "f1": BE["rewind_card"], "kind": "banner", "text": "24 HOURS EARLIER", "color": "#ffd23c"},
    {"f0": B["lvl1_ding"] + 6, "f1": B["lvl1_ding"] + 14, "kind": "flash", "color": "#e0b0ff"},
    {"f0": B["lvl10_ding"] + 8, "f1": B["lvl10_ding"] + 15, "kind": "flash", "color": "#e0b0ff"},
    {"f0": B["mega_ding_999"] + 28, "f1": B["mega_ding_999"] + 38, "kind": "flash", "color": "#ffe680"},
    {"f0": B["nana_portal"] + 14, "f1": B["nana_portal"] + 24, "kind": "flash", "color": "#fff0a8"},
]

# Word-by-word captions from exact ElevenLabs word timestamps — cleared cleanly after EVERY line so silent beats stay 100% caption-free!
CAPTIONS = []
for n in sorted(WORDS):
    for w_text, ws, _ in WORDS[n]["words"]:
        CAPTIONS.append({"w": w_text, "f": S[n] + round(ws * FPS)})
    CAPTIONS.append({"w": "", "f": E[n] + 3})

# =================================================================== 5. BUILD SHOTS + WRITE OUTPUTS
def build_shots():
    out = []
    for i, s in enumerate(SHOTS):
        a = s["a"]
        b = SHOTS[i + 1]["a"] if i + 1 < len(SHOTS) else TOTAL
        n = b - a
        assert n > 0, (i, s["note"], a, b)
        val = lambda v: v(n) if callable(v) else v
        actors = []
        for d in s["actors"]:
            d = dict(d)
            who = d["character"]
            face = d.pop("_face")
            faces = d.pop("_faces")
            clips = d.pop("_clips")
            path = d.pop("_path", None)
            d["faces"] = [{"f": 0, "v": face}] + [{"f": max(0, f - a), "v": v} for f, v in faces if f < b]
            if clips:
                d["clips"] = [{"clip": c, "at": (at - a if at >= 0 else at)} for c, at in clips]
            if path:
                d["path"] = [{"f": max(0, pt[0] - a), "pos": [pt[1], pt[2]], **({"y": pt[3]} if len(pt) > 3 else {})} for pt in path]
            talk = speech(who, a, b)
            if talk and not d.pop("mute", False):
                d["talk"] = talk
            d.pop("mute", None)
            actors.append(d)
        shot_ = {
            "id": f"s{i:02d}",
            "frames": n,
            "set": s["set"],
            "look": s["look"],
            "setParams": s["params"],
            "actors": actors,
            "camera": {"fov": s["fov"], "keys": val(s["camera"])},
            "vfx": [dict(v) for v in val(s["vfx"])],
            "shadow": s["shadow"] or {"focus": [0, 0, -2], "extent": 28},
        }
        if s["shake"]:
            shot_["camera"]["shake"] = [
                {"f0": max(0, f0 - a), "f1": max(1, f1 - a), "ampDeg": amp, "mode": "random", "decay": 0.12}
                for f0, f1, amp in s["shake"]
            ]
        if s["crowds"]:
            shot_["crowds"] = s["crowds"]
        if s["motion_blur"] is not None:
            shot_["motionBlur"] = s["motion_blur"]
        out.append(shot_)
    return out

built = build_shots()
assert sum(s["frames"] for s in built) == TOTAL

final_props = {
    "shots": {"fps": FPS, "width": 1080, "height": 1920, "cast": CAST, "shots": built},
    "captions": CAPTIONS,
    "hud": HUD,
    "overlays": OVERLAYS,
    "audio": "audio/secret-closet.wav",
}
(here / "final.json").write_text(json.dumps(final_props, indent=1), encoding="utf-8")

# Storyboard pick: 1 representative middle frame per shot
board_pick = []
cur = 0
for s in built:
    board_pick.append(cur + min(s["frames"] - 1, max(0, int(s["frames"] * 0.55))))
    cur += s["frames"]
board_props = {**final_props, "audio": None, "pick": board_pick}
board_props.pop("audio", None)
(here / "board.json").write_text(json.dumps(board_props, indent=1), encoding="utf-8")

# Action-check pick: 15%, 50%, 85% of every critical action shot!
action_pick = []
action_labels = []
cur = 0
for i, s in enumerate(built):
    if i in ACTION_SHOTS:
        for pct in (0.15, 0.50, 0.85):
            f_idx = cur + min(s["frames"] - 1, max(0, int(s["frames"] * pct)))
            action_pick.append(f_idx)
            action_labels.append(f"s{i:02d}@{int(pct*100)}% (f{f_idx}): {SHOTS[i]['note']}")
    cur += s["frames"]
action_props = {**final_props, "pick": action_pick}
action_props.pop("audio", None)
(here / "action_check.json").write_text(json.dumps(action_props, indent=1), encoding="utf-8")

# Cues JSON for mix.py (voices + SFX + exact music ranges!)
# Music rules:
#   - action.mp3: Hook (0 -> bonk_f SILENCE!) + Act 4 escalation (S[16] -> rbonk_f SILENCE!)
#   - suspense.mp3: Kyle suspicious (S[13] -> S[16]) + Kyle fake-nice on barrier (S[23] -> S[26] SILENCE!)
#   - piano.mp3: Kyle emotional confession (B["quiet_beat"] + 12 -> step_f)
#   - happy.mp3: ONLY on Nana's LEVEL 999,999 Sky Kingdom reveal to end (open_nana -> TOTAL)
MUSIC = [
    {"track": "action",   "f0": 0,                      "f1": bonk_f,            "gain_db": -12.5, "fade_in": 0.08, "fade_out": 0.04},
    {"track": "suspense", "f0": S[13],                  "f1": S[16] - 2,         "gain_db": -13.0, "fade_in": 0.25, "fade_out": 0.20},
    {"track": "action",   "f0": S[16],                  "f1": rbonk_f,           "gain_db": -12.5, "fade_in": 0.20, "fade_out": 0.05},
    {"track": "suspense", "f0": S[23],                  "f1": S[26] - 4,         "gain_db": -13.5, "fade_in": 0.20, "fade_out": 0.35},
    {"track": "piano",    "f0": B["quiet_beat"] + 14,   "f1": B["pizza_pop"] - 2,"gain_db": -12.0, "fade_in": 0.45, "fade_out": 0.50},
    {"track": "happy",    "f0": open_nana + 2,          "f1": TOTAL,             "gain_db": -12.0, "fade_in": 0.25, "fade_out": 0.35},
]

cues_out = {
    "fps": FPS,
    "total": TOTAL,
    "voices": [{"n": n, "who": WORDS[n]["who"], "file": WORDS[n]["file"], "f": S[n], "dur": WORDS[n]["dur"]} for n in sorted(WORDS)],
    "sfx": sorted(CUES, key=lambda c: c["f"]),
    "music": MUSIC,
}
(here / "cues.json").write_text(json.dumps(cues_out, indent=1), encoding="utf-8")

# Human-readable beats.md
md = [f"# Secret Closet — Beats & Shots ({len(built)} shots, {TOTAL} frames / {TOTAL/FPS:.1f} s)\n",
      "| Shot | Start | Dur | Set | Note |", "|---|---:|---:|---|---|"]
cur = 0
for i, s in enumerate(built):
    md.append(f"| s{i:02d} | {cur/FPS:5.2f}s | {s['frames']/FPS:4.2f}s | `{s['set']}` ({s['setParams'].get('inside', s['setParams'].get('skyOpen',''))}) | {SHOTS[i]['note']} |")
    cur += s["frames"]
(here / "beats.md").write_text("\n".join(md) + "\n", encoding="utf-8")

print(f"Built {len(built)} shots, {len(CAPTIONS)} captions, {len(CUES)} SFX, {len(action_pick)} action-check frames.")
print("Action-check shots:", len(ACTION_SHOTS), "shots ->", len(action_pick), "frames")
