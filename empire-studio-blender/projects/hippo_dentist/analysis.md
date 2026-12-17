# Stage 1 — Clip Analysis: `hippo_dentist` ("POV: You're the Hippo's Dentist")

- **Source file:** `projects/hippo_dentist/source_clip.webm` (original filename: `POV：_you're_the_hippo's_dentist_🪥🦛_#roblox.webm`)
- **Specs:** `1080×1920` (9:16 vertical), `30 fps` (`29971/999`), total `12.33 s` video / `12.50 s` stereo 48 kHz Opus audio.
- **Contact sheets:** `analysis_contact_sheet.png` (0.0–9.5 s @ 2 fps) and `analysis_ending_sheet.png` (9.5–12.33 s @ 4 fps).

## One-Sentence Premise
A real hippo calmly opens its gigantic mouth so a keeper can brush its teeth and tongue with a green toothbrush — so in our 3D Empire Cinema 2.5 version, Brian steps up as the hippo's dentist, leans way too deep into the jaws while brushing, and gets **CHOMPED & swallowed whole** by the hippo, which then opens its sparkling-clean mouth toward the camera (*DING!*) ready for the next customer.

## Exact Beat & Cut Breakdown (Reference Video)

| Time | Duration | Source | Camera & Framing | Action | Audio (measured & heard) |
|---|---|---|---|---|---|
| `0.000–3.467 s` | `3.47 s` | **Real viral clip** | Close POV looking straight into hippo's open mouth over green pond water | Real hippo opens massive pink mouth; keeper's hand reaches in and brushes tongue/back teeth with a green toothbrush. | Keeper in Chinese (*"Qī gē, lái, zhāng zuǐ"*) + playful marimba/ukulele melody. |
| `3.500–5.000 s` | `1.50 s` | Reference 3D | Side wide across murky green pond with lily pads, tall reeds, dense forest | Giant realistic hippo in water on left; Roblox character walks up on right holding green toothbrush. Hippo opens jaws wide. | Low hippo groan + cute chuckle/footsteps. |
| `5.000–7.200 s` | `2.20 s` | Reference 3D | Medium side-profile pushing closer | Character crouches/leans forward brushing hippo's tusks, molars and deep inside the open mouth. | Rapid wet brushing/scrubbing sounds + cheerful hums. |
| `7.200–7.833 s` | `0.63 s` | Reference 3D | Extreme macro close-up on hippo's eye | Hippo's wrinkled brown eye narrows/glints mischievously. | Short tense beat / micro-pause. |
| `7.833–10.400 s` | `2.57 s` | Reference 3D | Side medium shot | **CHOMP!** Jaws snap shut around character's torso, legs kick wildly out of mouth with water splashes; hippo tilts head up, gulps him whole, and settles smiling. | Yelp (`"UH!"`) + massive jaw crunch + splash + heavy gulping/burp. |
| `10.400–12.333 s` | `1.93 s` | Reference 3D | Front 3/4 medium-close toward hippo | Hippo turns to camera and opens jaws wide showing spotless sparkling teeth — only the green toothbrush rests on its tongue. | Deep satisfied burp/growl + bright sparkle **`DING!`** chime! |

*(Note: real clip cleanly cuts to 3D on frame `105` = `3.500 s`, so our real hook trim is **`0.000 s` to `3.467 s`** = `3.47 s` with 100% original audio intact.)*

## Format Rules Pre-Check
- **Joke readable in 1–2 s?** YES — giant hippo opening its mouth for a tiny green toothbrush reads instantly even muted.
- **Real clip duration in 3–5 s window?** YES — `3.47 s`.

## Studio Asset Inventory Check
### Already in Library (Reuse!)
- **Protagonist:** `brian` (`empire-studio-blender/cast/glb/brian.glb` — canonical purple/gold `ES` jacket, backwards cap, 17 `Av_` joints, 26 expressions + live hair motion).
- **Green Toothbrush:** `empire-studio-blender/assets/props/sculta/prop_toothbrush.glb` (already modeled in Sculta! Just tint handle sage-green to match the real clip).
- **2K Sky HDRI:** `kloofendal_48d_partly_cloudy_puresky_2k.exr` / `hausdorf_meadow_2k.exr`.
- **Photogrammetric 3D Foliage (Poly Haven):** `jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01`, `grass_medium_02`, `fern_02`, `weed_plant_02`, `tree_stump_01`.
- **SFX Library (`empire-studio/sfx/`):** `transition.wav`, `gen_icecream_big_bite.wav`, `gen_sushi_munch.wav`, `gen_splash_dive.wav`, `gen_shock_sting.wav`, `meme_vine_boom.wav`, `gen_vet_sparkle_ding.wav`, `gen_vet_scrape_loop.wav`, `gen_giant_inhale.wav`, `whoosh_quick.wav`, `pop_b.wav`, `riser_fear.wav`, `gen_fish_blub.wav`.

### New Permanent Assets to Build
1. **Creature (`empire-studio-blender/assets/creatures/giant_hippo.blend`):** High-res sculpted & articulated photorealistic Giant Hippo (wet wrinkled brownish-grey skin PBR, massive hinged upper/lower jaws opening 125°, realistic pink ridged palate & sculpted tongue, curved ivory tusks + back molars, blinking glossy amber eyes with expressive eyelids, nostrils & small ears). Reusable for all future zoo/safari/animal Shorts!
2. **Set (`empire-studio-blender/sets/hippo_pond.blend`):** Photorealistic river/marsh enclosure pond (dark green reflective water with subtle ripples & floating lily pads + white lotus flowers, muddy grassy bank where Brian stands, dense reeds/grass & ferns framing foreground/midground, Poly Haven 3D forest treeline + soft atmospheric mist behind). Reusable for all pond/swamp/zoo Shorts!
