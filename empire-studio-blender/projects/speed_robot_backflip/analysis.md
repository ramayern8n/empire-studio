# Clip Analysis — Speed vs. Backflip Robot (`hook-4.mp4`)

- **File:** `source_clip.mp4` (`1080×1920`, `60 fps`, `6.46 s`, AAC stereo 48 kHz)
- **Contact sheet:** `contact_sheet_4fps.png` (26 frames, 1 frame per `0.25 s`)
- **One-sentence premise:** Inside a glowing MMA-style fighting cage ("FRL"), IShowSpeed challenges a white humanoid combat robot that copies his moves to do a backflip — and loses his mind when the robot actually nails a synchronized backflip right behind him.

## Moment Breakdown
*(Sound numbers measure peak RMS levels per 0.25 s; visual action verified on `contact_sheet_4fps.png`.)*

| Time | Action | Camera | Motion (max) | Sound Peak |
|---|---|---|---|---|
| `0.00 – 2.25 s` | Speed steps/bounces side to side inside the dark-mesh octagon cage (*"This robot is copying my moves!"*); the white-and-black humanoid robot behind him mirrors every step. | Wide handheld inside cage | `9.4 – 15.5` | `-13.0 dB` (`0.75 s`) |
| `2.28 – 3.50 s` | Hard cut to slightly wider angle; Speed throws both arms up (*"Wait, can it do a backflip?"* → *"Yes! Let's do it!"*), robot raises both arms in sync. | Wide static/handheld | `46.0` (cut) → `14.0` | `-13.2 dB` (`2.50 s`) |
| `3.50 – 4.75 s` | Speed crouches and launches into a backflip; the humanoid robot launches simultaneously right behind him, rotates cleanly mid-air, and sticks the landing. | Wide inside cage | `17.4` | `-9.7 dB` (`4.50 s`, crowd gasps) |
| `4.75 – 5.68 s` | Both stand upright inside the cage; crowd behind the chain-link fence roars **`"WHOA!!"`** while Speed stares in shock. | Wide inside cage | `6.5 – 14.3` | `-9.9 dB` (`5.00 s`) |
| `5.70 – 6.46 s` | Punch-in close-up on Speed: stunned wide eyes (`5.75 s`) → screaming in total disbelief (`6.00 s`) → whipping his head back toward the robot (`6.25 s`). | Tight close-up | `73.8 – 74.3` | **`-8.9 dB`** (`6.00 s`, clip peak) |

## Rule Check (Stage 1)
- **Joke clear in 1–2 s?** YES — by `1.5 s` the viewer sees the robot copying Speed, and by `4.5 s` the robot lands a real synchronized backflip!
- **Clip duration <= ~10 s?** YES (`6.46 s`).

## Cut Decision
- **Recommended real clip window:** **`0.00 s → 6.32 s`** (`6.32 s`) — preserves the full premise (*"copying my moves"* + synchronized backflip + crowd `"WHOA!!"`) AND Speed's peak `"WHAT?!"` scream + head whip back toward the robot, creating an instant match-cut into 3D S1 where Speed glares down the robot inside the exact FRL cage.
- **Snappier alternative:** `0.00 s → 5.68 s` (`5.68 s`), cutting right on the clip's own edit cut before the punch-in.

## Existing Assets vs. Missing Items
- **Already ready in studio (zero rework):**
  - `viral_speed.glb` (canonical Speed in Portugal `#7` kit, 70 live dreads with `enable_hair_motion`, exclusive expressions: `speedSideEye`, `speedCrazyGrin`, `speedSiuuu`, `speedBark`, `hollowShock`, `terror`, `doneStare`)
  - `cast/extras/*.glb` (11 canonical extras via Collection Instancing for the arena crowd watching around the cage — zero purple!)
  - PBR textures: `concrete_floor_02` (tuned for speckled grey rubber octagon mat), `asphalt_02` / `dark_brick_wall` (dark arena walls)
  - HDRI: `kiara_interior_2k.exr` (low indoor fill underneath bright overhead LED truss spotlights)
  - Free SFX in `empire-studio/sfx/`: `transition`, `whoosh_air`, `whoosh_short`, `whoosh_quick`, `click`, `bell_pop`, `loading_soft`, `hiss`, `riser_burst`, `rumble`, `explosion`, `glass_rattle`, `meme_vine_boom`, `meme_wow`, `gen_shock_sting`, `gen_stadium_siuuu_roar`, `gen_supersonic_kick_boom`, `crowd_cheer`, `crowd_panic`, `dog_bark`
- **New reusable studio assets to build (Stage 3, after script approval):**
  - **Sculta modular combat robot (`assets/props/sculta/`):** `prop_combat_robot_torso.glb`, `prop_combat_robot_head.glb`, `prop_combat_robot_arm.glb`, `prop_combat_robot_leg.glb` — white armored humanoid robot with black carbon joints & glossy visor (articulated in Blender for real backflips + `"SIUUUU!"` pose; reusable for any sci-fi / tech Short or PLAYER 2 episode!)
  - **Sculta arena prop (`assets/props/sculta/`):** `prop_arena_truss.glb` — overhead aluminum stage light truss with square LED light panels matching `hook-4.mp4`
  - **2D PowerShell `.NET` arena graphics (`projects/speed_robot_backflip/textures/`):** floor mint-green `FRL` decal, giant rear arena screens (`FRL LIVE` / `ENERGY SUPPLY` → flips to `NEW KING: BOT #7`), robot visor HUD (`COPY MODE: 999%` / `OVERDRIVE` / `SIUUU!`)
  - **Permanent Blender 5.2 set (`sets/frl_robot_arena.blend`):** Photorealistic neon fighting octagon cage with chain-link mesh fence, rubber mat, overhead LED trusses, rear LED jumbotrons, and instanced crowd behind the fence.
