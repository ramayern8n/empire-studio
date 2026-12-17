# Clip & Reference Analysis: `funny-parkour-wall`

- **Source file:** `projects/funny-parkour-wall/reference.mp4` (converted from `He_didn't_stop_at_the_wall..._🏃‍♂️🏢_#roblox_#memes_#robloxmemes.webm`)
- **Specs:** `1080x1920` (9:16 portrait), `30 fps`, `16.11 s` total (`0.00–4.00 s` real viral clip + `4.00–16.11 s` friend's Roblox remix).
- **Contact sheet:** `projects/funny-parkour-wall/contact_sheet_4fps.png` (65 frames @ 4 fps, 0.25 s each).
- **Audio analysis note:** `scripts/remix_analyze.py` measures RMS loudness levels only; exact spoken cues and sound beats below were verified directly by inspecting `reference.mp4`.

## One-sentence premise
A food-delivery runner cornered by two officers in a narrow alley leaps up the wall in parkour—and in our Roblox remix, he **never stops climbing**, sprinting horizontally straight up a 20-story skyscraper wall just to casually hand Josh his takeout order through an upper window.

## Moments table (Real clip: `0.00–4.00 s`)
| Time (s) | Action | Camera | Motion (max) | Audio level / content |
|---|---|---|---|---|
| `0.00–1.25` | Delivery runner in yellow vest/backpack sprints down a narrow curved cream-walled ramp; high-rise towers behind; two guards appear from tunnel ahead | Hand-held chase cam behind runner | 17–48 | `-11 dB` upbeat dance/phonk track |
| `1.25–2.25` | Runner skids hard to a stop, plants back against the right wall as guards close in | Tracks skid and turn | 18–24 | `-11 dB` driving beat |
| `2.25–3.50` | Runner springs off the right wall, kicks off the left wall mid-air, rebounds back to the right wall and grabs the top ledge | Wide low angle catching wall-to-wall rebound | 30–33 | `-11 dB` beat peaks |
| `3.50–4.00` | Runner pulls up onto the high wall ledge while guards sprint underneath (`4.00 s` = hard cut) | Holds as he ascends the wall | 24–30 | `-10.5 dB` peak |

## Moments table (Friend's Roblox reference: `4.00–16.11 s`)
| Time (s) | Dur (s) | Shot & Framing | Action | Audio cues |
|---|---|---|---|---|
| `4.00–5.60` | 1.60 | Behind-the-back chase cam in narrow alley | Hero with yellow pack & takeout bag runs toward tunnel; two cops emerge; hero skids to a halt | Footsteps + tire screech skid |
| `5.60–6.30` | 0.70 | Front close-up on hero | Shocked eyes → confident smirk | Record scratch / comedic pop |
| `6.30–6.80` | 0.50 | Front close-up on lead cop | Angry cop blows red whistle | Shrill police whistle |
| `6.80–8.30` | 1.50 | Back-3/4 in alley | Hero runs sideways straight UP the vertical right wall past the two cops | `"PARKOUR!"` + upbeat chase beat + rapid taps |
| `8.30–9.90` | 1.60 | Extreme low angle behind cops looking straight up | Hero sprints vertically 20 stories up the entire skyscraper facade | Fast chase beat + whoosh |
| `9.90–10.40` | 0.50 | Close-up on partner cop looking up | Wide-eyed stunned smile | `"Wow."` meme reaction |
| `10.40–11.90` | 1.50 | Side-3/4 tracking cam climbing facade | Hero sprints effortlessly past windows vertically, brakes at an open window & knocks | Rapid steps + brake screech + knock-knock |
| `11.90–12.60` | 0.70 | Close-up at window interior | Customer slides window open and leans out stunned | Window slide + gasp |
| `12.60–14.10` | 1.50 | Medium side-3/4 outside window | Hero stands horizontally on sheer wall, casually hands bag to customer | `"Your order."` + paper bag rustle |
| `14.10–16.11` | 2.01 | High-angle vertigo Dutch shot looking straight down tower | Hero leans back smugly on vertical wall, customer stares holding bag, tiny cops visible far down on street | Iconic cool trap/chill beat drop |

## Format rule check
- **Joke clear in 1–2 s?** Yes — delivery runner cornered by cops in narrow alley, leaps up the wall immediately.
- **Real clip duration:** `4.00 s` (ideal 3–5 s window).
- **One literal escalation?** Yes — "he didn't stop at the alley wall" → runs vertically straight up a 20-story skyscraper to deliver food to a window.

## Engine & registry check (searched via `scripts/registry.ts`)
- **Already exists & reusable:**
  - Cast: `brian`, `kyle`, `guard`, `josh` in `data/cast.json`.
  - Voices (`approved: true`): `brian` (Geno), `kyle` (Charlie), `josh` (Matt Marlow), `judge` (Zach — great calm adult voice for Officer Guard).
  - Actor 3D wall-running & rotation: `worldAnchor` + `attach` (full Y/X/Z rotation + position keys!) and `camera.roll` (for the vertigo Dutch shot!).
  - SFX library (`sfx/`): `whoosh_short`, `whoosh_quick`, `whoosh_air`, `pop_b`, `pop_c`, `pop_soft`, `riser_burst`, `transition`, `gen_shock_sting`.
  - Existing music: `projects/grandma-soup/audio/music/action.mp3` (fast cartoon chase beat, reusable if desired).
- **Missing (new items to build & refine via review sheets):**
  1. **Set `parkourAlley`** (`src/engine/sets/parkourAlley.ts`) + look `PARKOUR_DAY`: Upgraded urban terracotta-brick/concrete alley with dark-iron parapet railings, recessed glowing tunnel entrance, pipes/AC units, and a sleek 20-story modern sandstone-and-steel residential skyscraper (with animated sliding delivery window + interior room, balconies, neighboring skyline towers, and street-level cars/trees far below!).
  2. **Outfit/Accessories:**
     - `police` torso kind (dark navy uniform shirt, pockets, gold star badge, brass nametag, tie/collar, utility belt) + `policeCap` hair style (navy peaked police cap with gold emblem, keeping Kyle's recognizable black hair/brows and Guard's sidePart look).
     - `deliveryPack` accessory (vibrant yellow insulated delivery backpack with shoulder straps & logo worn OVER Brian's signature purple ES varsity jacket — keeps 100% Brian identity while visually matching the real clip's yellow pack!).
     - `whistle` prop/accessory (glossy red-and-silver police whistle in Kyle's mouth for the blow close-up).
  3. **Hero prop / VFX (`src/engine/vfx/parkourProps.ts`):**
     - `takeoutBag`: crisp folded-top takeout paper bag with ES emblem & receipt stub (`handOf` attachment to Brian's right hand, then hands off to Josh's hand!).
     - `wallDust`: subtle cartoon speed-dust puffs kicking off Brian's sneakers as he skids and sprints vertically up the skyscraper wall.
  4. **Clips (`src/engine/anim/clips.ts`):**
     - `skidStop` (leaning back braking hard with arms thrown wide), `wallSprint` (high-energy fast parkour sprint cycle for horizontal wall-running), `blowWhistle` (cheeks/shoulders braced blowing whistle), `wallKnock` (tapping knuckles on glass), `handOrder` (casual one-arm handout while standing sideways on wall), `wallChill` (cool arms-crossed/hand-behind-head smug pose on the sheer wall!), `windowPeek` (Josh leaning forward stunned out the window holding bag).
