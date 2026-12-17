# Clip Analysis — `speed_door_slam` (`hook-3.mp4`)

- **Source file:** `empire-studio-blender/projects/speed_door_slam/source_clip.mp4`
- **Format:** `1080×1920` (9:16 vertical), `60 fps`, H.264 + AAC 48 kHz stereo
- **Full duration:** `5.40 s` (`324 frames` @ 60 fps)
- **Recommended real-clip cut:** **`0.00 s – 5.05 s`** (`5.05 s` — cuts cleanly right on Speed's peak laughing reaction on the metal stairs, trimming off the stray downward whip at `5.20–5.40 s`).
- **One-sentence premise:** IShowSpeed stands in an apartment hallway holding a white door open and times the door edge to slam right into his sprinting friend's face as he runs out of the brick-wall apartment, then bursts out laughing on the stairs while his friend collapses onto cardboard boxes.

---

## Moments Table (Time, Action, Camera, Audio Energy)
*(Note: automated audio analysis measures RMS/peak levels only; vocal lines verified directly by ear on `audio.wav`.)*

| Time | Action | Camera | Audio / Peaks |
|---|---|---|---|
| `0.00–0.75 s` | Speed stands in the bright white hallway gripping the open white door; his friend in a maroon tracksuit sprints full-speed out of the exposed-brick kitchen toward the doorway. | Handheld eye-level vertical hallway framing looking into the brick apartment. | Loud sprinting/impact build (`rms 0.26–0.41`, `pk 0.89–1.06`). |
| `0.75–1.50 s` | **Freeze-frame zoom punch-in** on the exact moment the friend's head smacks straight into the narrow edge of the open white door! | Punched-in close-up on the doorway collision. | Heavy bass/thud drop (`pk 0.73`), brief dip (`rms 0.065`). |
| `1.50–2.25 s` | Speed steps back letting go of the door as the friend stumbles forward through the doorway crouching in pain. | Handheld pulls back / tilts down following the stumble. | Door bang + stumble (`rms 0.11–0.16`, `pk 0.73–0.84`). |
| `2.25–3.75 s` | Friend flops flat onto his back on top of cardboard boxes in the hallway clutching his head (`"What the— AHH! AHH!"`). | Top-down handheld over the fallen friend & boxes. | Peak vocal reaction `"What the— AHH!"` (`rms 0.20–0.24`, `pk 1.00`). |
| `3.75–5.05 s` | Camera tilts up from the friend's shoes to **Speed standing on the metal stairs** laughing/grimacing wildly at him! | Low-to-mid handheld tilt up onto Speed on the metal stairs. | Laughing / groaning (`rms 0.12–0.14`, `pk 0.60–0.80`). |
| `5.05–5.40 s` | Camera starts whipping back down toward the floor *(trim here!)*. | Unstable whip down. | Drop-off (`rms 0.025–0.050`). |

---

## 8-Rule Viability Check
- **Joke clear in 1–2 s?** YES — door-slam prank hits at `0.75 s`.
- **Clip duration <= ~10 s?** YES — `5.40 s` raw, clean cut `5.05 s`.
- **Matches Empire Cinema 2.5 Blender pipeline?** YES — simple iconic interior (`apartment_hallway.blend`) with zero external Poly Haven downloads needed!

## Existing Studio Assets Reusable (Verified on Disk)
- **Characters (`empire-studio-blender/cast/viral/`):**
  - `viral_speed.glb` (protagonist, 17 `Av_` joints + Speed canonical faces `speedSideEye`, `speedCrazyGrin`, `speedLaughHold`, `speedSiuuu`, `hollowShock`, `terror`, `doneStare` + live hair physics).
  - `viral_caseoh.glb` (co-star / unstoppable runner, 17 `Av_` joints + canonical faces `stoicFocus`, `angryFrown`, `deadpanFlat`, `calm`).
- **Poly Haven 2K PBR Textures & HDRI (ALREADY ON DISK in `empire-studio-blender/assets/`):**
  - `red_brick_03` (apartment interior kitchen brick wall)
  - `beige_wall_001` (white/off-white hallway plaster walls)
  - `concrete_floor_02` (hallway concrete floor)
  - `oak_wood_planks` (interior apartment wooden floor)
  - `kiara_interior_2k.exr` (interior HDRI lighting)
- **Free Studio SFX Library (`empire-studio/sfx/`):**
  - `meme_footsteps_run.wav`, `meme_tire_screech.wav`, `meme_wow.wav`, `gen_shock_sting.wav`, `gen_supersonic_kick_boom.wav`, `gen_flipflop_smack.wav`, `door_creak.wav`, `explosion.wav`, `glass_rattle.wav`, `rockslide.wav`, `rumble.wav`, `riser_burst.wav`, `whoosh_air.wav`, `whoosh_short.wav`, `bell_pop.wav`, `pop_b.wav`, `click.wav`, `transition.wav`.

## What Needs to Be Built (New Permanent Reusable Assets)
1. **Sculta Props (`empire-studio-blender/assets/props/sculta/`):**
   - `prop_vault_door.glb` — Heavy 10-ton titanium bank vault door with steel bolts, hinges, and spinning wheel handle.
   - `prop_cardboard_box.glb` — Stacked taped cardboard shipping box (reusable in apartment/delivery sets).
2. **Permanent Blender Set (`empire-studio-blender/sets/`):**
   - `apartment_hallway.blend` — Photorealistic white apartment hallway + exposed red-brick kitchen doorway + metal stairs + cardboard boxes + framed wall art + practical ceiling fixtures.
3. **Viral Meme SFX (to add to `empire-studio/sfx/`):**
   - `meme_vine_boom.wav` — Synthesized in NumPy (**0 credits**, reusable forever).
   - `meme_metal_pipe.wav` — Synthesized metallic clang in NumPy (**0 credits**, reusable forever).
   - `meme_fahhh.wav` — Viral `"FAHHH!"` scream/impact meme (pending user's choice: user uploads audio for 0 credits, ElevenLabs after `estimate_only` + approval, or free studio combo).
