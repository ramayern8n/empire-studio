# Empire Cinema 2.5 — Permanent Viral Cast, Official Roblox Library & Voice Lip-Sync Catalog (v5)

> **Shared across Gemini, Claude, and GPT:** Every character, pet, creature, official Roblox hairstyle, and voice-matched facial expression below is already built, calibrated, visually QA-verified in Cycles OptiX (`AgX - Punchy`), and ready to import in 1 line of Python.

---

## 1. 19 Viral Humanoids (`cast/viral/*.glb` & `*_canonical.blend`)

Load any character cleanly with:
```python
import canonical_cast as cc
ch = cc.load_canonical_character("viral_bacon", expression="confident", location=(0, 0, 0), rot_z_deg=0)
cc.enable_hair_motion(ch)
```
All viral upgrades (official Roblox hairs/accessories, sculpted hats/beards/swords/domino crown/ninja bunny head, zero-bump limbs) are applied **automatically** by `load_canonical_character()` via `viral_hair_blender.py` + `roblox_library.py`!

| ID | Character | Key Visual Setup (v5) | Default Voice Profile |
|---|---|---|---|
| `viral_bacon` | Bacon Hair | Official Roblox `bacon_palhair.glb` | `hero_brian` |
| `viral_speed` | IShowSpeed | 70 sculpted 3-lobed twisted dreads (`apply_speed_dreads_blender`, forehead & eyes 100% clear, `NM=0`) + taper fade + Portugal `#7` | `hype_streamer` |
| `viral_noob` | Classic Noob | Clean blocky yellow/blue/green (zero limb cuffs) | `panic_comedy` |
| `viral_acorn` | Acorn Hair | Classic chestnut bun + teal/pink striped sweater | `cute_bubbly` |
| `viral_guest` | Guest 666 | Crimson demon horns + `evilLaugh_redeyes` glowing eyes | `villain_horror` |
| `viral_builderman` | Builderman | Orange hard hat + BM grey hoodie | `hero_brian` |
| `viral_caseoh` | CaseOh | Big build + ginger hair & jawline beard + dark hoodie | `panic_comedy` |
| `viral_kreek` | KreekCraft | Sleek low-profile curved red baseball cap + clean brown hair + red plaid + neck headphones | `hype_streamer` |
| `viral_archer` | Robin Hood Gamer | Green `RH` hoodie + swept chestnut hair | `hero_brian` |
| `viral_cr7` | Cristiano Ronaldo | Portugal `#7` + blue captain armband + short fade | `sigma_pro` |
| `viral_messi` | Lionel Messi | Official `messi_coolhair.glb` + jawline beard + Argentina `#10` + armband | `sigma_pro` |
| `viral_mrbeast` | MrBeast | Official `brown_charmer.glb` + clean face (NO sunglasses) + blue/pink panther tee | `youtuber_charisma` |
| `viral_leah` | Leah Ashe | Official `lush_wavy_hair.glb` (pastel pink) + official `leah_catphone_2.glb` cat-ear headset | `cute_bubbly` |
| `viral_blondie` | Blondie (NEW) | Official `lush_wavy_hair.glb` (warm golden honey-blonde) + sky-blue star hoodie | `cute_bubbly` |
| `viral_cleetus` | Cleetus (Flamingo) | Big build + sculpted cowboy hat + denim overalls | `comedy_goofy` |
| `viral_baller` | Baller | Clean yellow/red/navy + glossy red dodgeball in `fore_R` | `hype_streamer` |
| `viral_c00lkidd` | c00lkidd | Clean crimson avatar (`team c00lkidd join today!`) + glowing Firebrand sword | `villain_horror` |
| `viral_1x1x1x1` | 1x1x1x1 | Translucent toxic-green torso + glowing inner 3D ribcage + Domino Crown + glowing red eyes | `villain_horror` |
| `viral_bunny_npc` | Ninja Bunny NPC | Sculpted 3D white bunny head, red ninja mask, glowing blue eyes, upright + floppy ear | `hero_brian` |

---

## 2. 146 Official Roblox Studio Assets (`assets/roblox_library/` & `scripts/roblox_library.py`)

Raw Studio backups (`.obj`, `.mtl`, `.png`, `.rbxm`) live in `assets/roblox_exports/`. Unpacked standalone `.glb` files live in `assets/roblox_library/`:
- `hairs/` (**16 hero GLBs**): `bacon_palhair`, `speed_dreads`, `blonde_sidepart`, `lush_wavy_hair`, `cute_cat_hair`, `leah_catphone_2`, `leah_catphone_off`, `messi_coolhair`, `brown_charmer`, `kreek_hair`, `kreek_cap`, `kreek_baseballcap`, `kreek_mousehat`, `leah_kate_hair`, `acorn_bun`, `extra_accessory`.
- `creatures/` (**5 official Studio PBR creatures**):
  ```python
  import roblox_library as rl
  rl.load_roblox_creature("deer_99nights", col, location=(0, 0, 0), rot_z_deg=0)   # h=2.15m
  rl.load_roblox_creature("owl_99nights", col, location=(2, 0, 0), rot_z_deg=0)    # h=1.85m
  rl.load_roblox_creature("krampus_boss", col, location=(4, 0, 0), rot_z_deg=0)    # h=2.08m
  rl.load_roblox_creature("tungtung_sahur", col, location=(-2, 0, 0), rot_z_deg=0) # h=1.72m
  rl.load_roblox_creature("frost_dragon", col, location=(-4, 0, 0), rot_z_deg=0)   # h=1.28m
  ```
- `pack85/` (**85 modern Roblox hairstyles**: `pack85_h*.glb`) — mount onto any character via `rl.load_roblox_hair(char, "pack85_h11", subdir="pack85", ...)`.
- `anime40/` (**40 anime/Naruto hairstyles**: `anime40_h*.glb`) — mount via `rl.load_roblox_hair(char, "anime40_h11", subdir="anime40", ...)`.

---

## 3. 11 Watertight Sculta Pets, Eggs & Horror Props (`assets/props/sculta/`)

Load via `import sculta_props as sp; sp.load_prop("<name>", col, location=..., rot_z_deg=..., scale=...)`:
- **Adopt Me Pets (8):** `pet_adoptme_bat_dragon`, `pet_adoptme_strawberry_dragon`, `pet_adoptme_unicorn`, `pet_adoptme_dog`, `pet_adoptme_ginger_cat`, `pet_adoptme_blue_dog`, `pet_adoptme_bunny`, `pet_adoptme_cow`.
- **Eggs & Horror (3):** `prop_steal_egg_tiny`, `prop_steal_egg_golden`, `creature_doors_figure`.

---

## 4. Voice-Matched Expressions & 4-Stage Lip-Sync (`canonical_cast.py`)

- **50 total canonical expressions** in `cast/faces_canonical/` (**314 exported PNGs**), including the **6 Iconic IShowSpeed Caretas**: `speedBark`, `speedCrazyGrin`, `speedSiuuu`, `speedLaughHold`, `speedSideEye`, `speedDerpCrazy`.
- **33 dialogue expressions** include full 4-stage lip-sync + blink (`base`, `_talkE`, `_talkA`, `_talkO`, `_talkShout`, `_blink`).
- **6 glowing crimson red-eye villain sets** (`cocky`, `smug`, `angryFrown`, `confident`, `manicGlitch`, `evilLaugh`) each have full `_talkE/_talkA/_talkO/_talkShout` + `_emit.png` masks!
- **One-line voice-matched API:**
  ```python
  # By voice archetype: "hype_streamer" | "youtuber_charisma" | "hero_brian" | "sigma_pro" | "cute_bubbly" | "comedy_goofy" | "panic_comedy" | "villain_horror"
  cc.set_voice_face(ch, voice_profile="hype_streamer", syllable="shout")
  # Or locking any specific expression across syllables ("closed" | "E" | "A" | "O" | "shout" | "blink"):
  cc.set_voice_face(ch, base_expr="sweatPanic", syllable="O")
  ```
