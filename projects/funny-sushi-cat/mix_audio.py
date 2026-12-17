"""Sound for the Roblox part of funny-sushi-cat (486 frames, 16.2 s).
Shot starts (frames): s1 0, s2 66, s3 117, s4 159, s5 213, s6 261, s7 309, s8 369, s9 399.
usage (from the studio folder): .venv/Scripts/python projects/funny-sushi-cat/mix_audio.py"""
import shutil, sys
import numpy as np
sys.path.insert(0, "scripts")
from remix_audio import Mix, SR

m = Mix(486 / 30)
F = lambda frame: frame / 30
def norm(x): return (x / max(1e-6, float(np.abs(x).max()))).astype(np.float32)
def el(name, a=0.0, b=None):
    x = m.load(name)
    return norm(x[int(a * SR):int(b * SR) if b else None])
def lib(name): return norm(m.load(name))

meow = el("gen_kitten_meow", 0.0, 1.2)
munch = el("gen_sushi_munch", 0.3, 2.0)
mmm = el("voz/brian_mmm-aaah-hot", 0.1, 0.92)
aaah = el("voz/brian_mmm-aaah-hot", 1.12, 3.45)
huh = el("voz/kyle_huh-haha", 0.08, 0.45)
heh = el("voz/kyle_huh-haha", 0.56, 1.05)
haha = el("voz/kyle_huh-haha", 1.18, 2.45)
pop, pop2, click = lib("pop_soft"), lib("pop_b"), lib("click")
whoosh, quick, short = lib("whoosh_air"), lib("whoosh_quick"), lib("whoosh_short")

def reel(f0, f1, gap=3.0, gain=-17):
    """the ratchet of the fishing reel: one small click every `gap` frames"""
    for i, f in enumerate(np.arange(f0, f1, gap)):
        m.put(click, F(f), gain - (i % 2) * 3, fade=0.003, length=0.05)

# 1: bite, meow, up it goes
m.put(munch, F(10), -10, length=0.55, fade=0.04)
m.put(meow, F(33), -5)
m.put(whoosh, F(53), -8)
reel(55, 117, 3.0)
# 2: two empty pinches
for f in (84, 95): m.put(click, F(f), -7, fade=0.003); m.put(click, F(f) + 0.05, -10, fade=0.003)
# 3: huh?
m.put(huh, F(121), -3)
reel(132, 140, 4.0, -22)
# 4: up the line to Brian, reeling hard
m.put(quick, F(169), -9)
reel(160, 212, 2.0, -16)
# 5: plucks the maki, eats it, loves it
m.put(pop, F(229), -5)
m.put(short, F(231), -14)
m.put(munch, F(241), -5, length=0.9, fade=0.04)
m.put(mmm, F(243), -4)
# 6: Kyle loads the wasabi
m.put(heh, F(268), -5)
m.put(pop2, F(283), -4)
reel(296, 309, 2.0, -15)
# 7: eats it without looking, stops; silence, then the heat climbs
m.put(pop, F(322), -6)
m.put(munch, F(332), -5, length=0.62, fade=0.04)
m.put(lib("riser_fear"), F(352), -13, length=F(366) - F(352), fade=0.05)
# 8: Kyle
m.put(haha, F(370), -2, length=0.95, fade=0.05)
# 9: the burn
m.put(lib("gen_shock_sting"), F(399), -15, ofs=0.0, length=0.7, fade=0.1)
m.put(aaah, F(401), 0)
m.put(lib("hiss"), F(403), -13, length=2.7, fade=0.4)
m.put(meow, F(462), -12, length=0.75, fade=0.08)

m.write("projects/funny-sushi-cat/roblox_audio.wav")
shutil.copy("projects/funny-sushi-cat/roblox_audio.wav", "public/sushi_roblox_audio.wav")
