# Clip Analysis — `speed_foam_cups` (`hook-2.mp4`)

- **Source file:** `source_clip.mp4` (`hook-2.mp4`)
- **Specs:** `1080×1920` (9:16 vertical), `30.0 fps`, `5.80 s` (`174 frames`), H.264 + AAC stereo `48 kHz`
- **One-sentence premise:** Someone blows through a yellow-and-white striped straw onto three frothy coffee/cocoa cups decorated with googly eyes so the foam opens into a round "O" mouth while shouting three different versions of Cristiano Ronaldo's `"SIUUUUUU!"`.
- **Rule check (clip quality):**
  - Joke readable in 1–2 s? **YES** (within 0.4 s, Cup 1 opens its foam mouth and blasts `"SIUUUUUU!"`).
  - Clip length <= 10 s? **YES** (`5.80 s`; clean trim window **`0.00 s – 5.55 s`** cuts right after Cup 3 finishes, dropping the 0.25 s dead silence tail).
- **Audio measurement note:** Loudness values below were measured directly from `hook-2.mp4` RMS levels (0.25 s bins) combined with listening verification of the audio track.

## Moments Table

| Time (s) | Action | Camera | Motion | Sound (RMS / Content) |
|---|---|---|---|---|
| `0.00–1.55` | Cup 1 (lime-green cup on white platter over red/white snowflake tablecloth): yellow-white striped straw blows into thick white foam; round brown cocoa mouth opens wide and closes | Tight overhead macro (~70° down) | Medium (foam opens, straw pushes in) | Peak **-5.1 dB** — Loud iconic `"SIUUUUUU!"` |
| `1.55–2.20` | Camera pans right-to-left across the white platter to Cup 2 (magenta/pink cup) | Handheld pan left | Medium-fast pan | `-25 to -29 dB` — brief pause between cups |
| `2.20–3.75` | Cup 2 (magenta cup): straw blows softly into foam; smaller mouth opens and closes | Tight overhead macro | Medium | Peak **-8.0 dB** — Tiny squeaky `"suuu..."`, then background giggles (`-16.5 dB`) |
| `3.75–4.20` | Camera pans left to Cup 3 (dark-green cup) | Handheld pan left | Medium-fast pan | `-36 dB` — short quiet gap |
| `4.20–5.55` | Cup 3 (dark-green cup): straw blows into foam; mouth opens wide, wobbles shut | Tight overhead macro | Medium | Peak **-17.4 dB** — Weird breathy/wobbly `"shuuu..."` |
| `5.55–5.80` | Hold/fade tail | Static | Low | `-42 to -49 dB` — silent tail (trim here!) |

## What Already Exists in the Studio (Registry & Blender Library)
- **Protagonist:** `viral_speed` (`empire-studio-blender/cast/viral/viral_speed.glb`, 17 `Av_` joints, Portugal #7 kit, sculpted dreads + live hair physics via `cc.enable_hair_motion()`, and Speed-exclusive faces: `speedSideEye`, `speedCrazyGrin`, `speedSiuuu`, `speedBark`, `speedLaughHold`, `speedDerpCrazy`, plus canonical `hollowShock`, `starryEyed`, `terror`, `doneStare`).
- **Existing photorealistic kitchen base:** `empire-studio-blender/sets/nana_house_brian_room.blend` (already has photorealistic kitchen counters, cabinets, stove, fridge, lighting) + Poly Haven HDRI `kiara_interior_2k.exr` & 2K PBR textures. We can build a dedicated, bright, clean kitchen/dining tabletop set (or adapt the kitchen table + fridge wall) so the opening matches the festive tablecloth and the climax slams Speed cleanly into the kitchen wall/fridge!
- **Existing SFX (`empire-studio/sfx/`, 0 credits):**
  - `gen_stadium_siuuu_roar.wav` (massive `"SIUUU!"` roar)
  - `gen_supersonic_kick_boom.wav` (massive sonic boom + jet blast)
  - `gen_giant_inhale.wav` (giant cartoon vacuum inhale)
  - `gen_shock_sting.wav` (record scratch + dramatic hit)
  - `gen_splash_dive.wav` (big wet splat/splash)
  - `gen_fish_blub.wav` (wet bubble pop)
  - `gen_balloon_pump_strain.wav` (high-pitched electric motor/whine)
  - `meme_wow.wav`, `meme_tire_screech.wav`, `meme_cool_beat_drop.wav`, `dog_bark.wav`
  - `riser_burst.wav`, `riser.wav`, `rumble.wav`, `glass_rattle.wav`, `explosion.wav`, `whoosh_air.wav`, `whoosh_quick.wav`, `pop_soft.wav`, `pop_b.wav`, `bell_pop.wav`, `click.wav`, `transition.wav`

## What Is Missing (New Assets Needed After Gate 2 Approval)
1. **Sculta Props (`empire-studio-blender/assets/props/sculta/` — reusable permanently):**
   - `prop_foam_cup.glb` — Sleek ceramic mug with handle (scaled in Blender for the 3 colorful small cups + the giant XL Portugal `#7` Mega Mug; animated foam dome + deformable mouth + googly eyes rigged cleanly in Blender!).
   - `prop_leaf_blower.glb` — Red & black turbo electric leaf blower with intake grille, nozzle barrel, trigger handle, and glowing red `MAX` dial!
2. **Viral Meme SFX not yet in `empire-studio/sfx/`:**
   - **`FAHHH!` meme slam** (requested by user — not currently in `sfx/`; either user provides an `.mp3`/`.wav` to normalize for 0 credits, OR generate via ElevenLabs `eleven_text_to_sound_v2` after `estimate_only` + approval).
   - **Vine Boom** (can be synthesized cleanly at 48 kHz in NumPy for **0 credits** and saved to `empire-studio/sfx/meme_vine_boom.wav`!).
