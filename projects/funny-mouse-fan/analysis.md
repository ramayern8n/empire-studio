# Analysis: `funny-mouse-fan` (`When_you_see_a_mouse_💀🐭_#roblox.webm`)

## One-sentence premise
A couple relaxing on a living-room sofa spots a tiny mouse and scrambles all the way onto the top backrest in terror — and in the Roblox escalation, Brian leaps so high he grabs onto the spinning ceiling fan and orbits the ceiling while his Nana walks in with a mop and the mouse snacks on cheese.

## Source clip metadata
- File: `projects/funny-mouse-fan/source_clip.webm` (1080×1920, 9:16 portrait, 30 fps, 10.92 s total, VP9 + Opus stereo).
- **Real viral clip window:** `0.00 s` to `3.88 s` (`dur = 3.88 s`), hard-cutting immediately after Mom with the mop says *"Mijo..."* while the couple perches on top of the sofa backrest.
- **Reference Roblox segment in upload:** `3.90 s` to `10.90 s` (7.00 s). Note: sound analysis below uses both measured dB levels and direct audio listening.

## Moments table (source upload)
| Time | Section | Action | Camera | Audio (measured & heard) |
|---|---|---|---|---|
| 0.00 – 0.60 s | Real clip | Couple sits on beige sectional sofa; mouse dashes across bottom-left tile floor | Static portrait medium-wide | -28 dB RMS, guy: *"Baby, come here."* |
| 0.60 – 1.80 s | Real clip | Girl spots mouse, screams, leaps onto cushions; guy panics too | Static | Peak -4.4 dB, scream *"AAAH! What was that?!"* |
| 1.80 – 2.70 s | Real clip | Both scramble onto the very top backrest of the sectional sofa | Static | -17 to -20 dB RMS, panicked scrambling |
| 2.70 – 3.88 s | Real clip | Mom walks in from left with mop, stares deadpan at them on top of sofa | Static | -18 dB RMS, *"Ma, what are you doing?"* / *"Mijo..."* |
| 3.90 – 5.65 s | Ref Roblox | Two Roblox avatars sit on beige sofa; chubby cartoon mouse runs in and looks up | Static medium-wide | Quiet room (-38 dB), mouse chirp/squeak at 4.6–4.8 s (-4.3 dB peak) |
| 5.65 – 6.13 s | Ref Roblox | Girl flails & screams in terror | Close-up on girl | -14 dB RMS, high-pitched cartoon scream 1 |
| 6.13 – 6.60 s | Ref Roblox | Guy throws hands up & screams | Close-up on guy | -14 dB RMS, cartoon scream 2 |
| 6.60 – 9.10 s | Ref Roblox | 0.2 s silence, then BOTH leap up; girl lands on backrest, guy grabs ceiling fan blade & spins! | Pull-back wide showing ceiling fan | Silence 6.8–7.0 s, cartoon *BOING* 7.0–7.5 s, viral *OIIA OIIA* meme song 7.55–9.1 s |
| 9.10 – 10.90 s | Ref Roblox | Tracking close-up on guy gripping ceiling fan blade spinning past ceiling light (dark/bright flashes) | Attached to fan blade | *OIIA OIIA* meme song continuing (-15 dB RMS) |

## Registry check (reusable vs. new)
- **Reuse:**
  - `character:brian` (canonical purple ES varsity jacket + backwards ES cap + sneakers).
  - `character:nana` (canonical Grandma — for our extra punchline walking in with the mop!).
  - `look:CINEMA_LIVING` (Empire Cinema sunlit living room with `AgX`, `interiorSun` PMREM HDRI, 3-point shadows, GTAO, `cinemaAvatar: true`).
  - `effect:mopProp` (exists in `src/engine/vfx/secretCloset.ts` — can reuse or enhance with PBR details!).
  - `src/engine/tex/pbr.ts` (`makeFloorTilePbr`, `makeRibbedWallPbr`, `makeWoodPlankPbr`, `makeLeafPbr`, `makeLeatherPbr`) & `src/engine/sets/cinemaProps.ts` (`addCinemaPottedPlant`).
  - `sfx/` library (`whoosh_air`, `whoosh_short`, `pop_soft`, `pop_b`) + extracted clean meme audio segments from `source_clip.webm` (screams, boing, *OIIA OIIA* spinning track — 0 ElevenLabs credits!).
- **New items to build (each goes through the Refinement Loop ✋):**
  1. **Set `mouseLiving` (`src/engine/sets/mouseLiving.ts`):** Empire Cinema living room matching the real clip's layout — travertine tile floor with grout PBR, ribbed warm cream walls with baseboards & crown moulding, large plush beige sectional sofa with stitched cushions & brocade/woven throw pillows, framed gallery wall, dark walnut cabinet, side table with warm glowing lamp, recessed sunlit left window casting angled light beams + potted monstera leaf shadows, and a high ceiling framing the hero ceiling fan.
  2. **Hero VFX `ceilingFan` (`src/engine/vfx/mouseFan.ts`):** Detailed walnut-and-brass 5-blade ceiling fan with warm glowing frosted glass light dome + dynamic spinning `blade` anchor (so Brian physically hangs from and rotates with the blade, plus an optional `bladeCam` anchor for the iconic spinning close-up!).
  3. **Hero Animal `cartoonMouse` (`src/engine/vfx/mouseFan.ts`):** Smooth sculpted cartoon mouse (zero blocky boxes! Organic rounded torso/head, oversized pink-lined ears, twitching pink snout & whiskers, glossy expressive eyes with eyelids/brows for innocent → smug states, scurrying paws, animated curved tail, plus optional tiny Swiss cheese wedge!).
  4. **Supporting Character `lily` (project `cast.json`):** Detailed female avatar (warm auburn `ponytail` or `long` hair, cozy cream pajama top, brown lounge pants) sitting beside Brian on the sofa.

## Format rules check
- Joke clear in 1–2 s? **Yes** — spotting a tiny mouse and overreacting onto furniture is universal and instant.
- Real clip length <= 5 s? **Yes** — 3.88 s.
- Fits 13–20 s total Short target? **Yes** — 3.88 s real + ~11.1 s Roblox = **~15.0 s** total!
