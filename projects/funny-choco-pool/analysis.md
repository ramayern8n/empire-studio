# Clip Analysis: funny-choco-pool

- **Source file:** `projects/funny-choco-pool/reference.webm` (uploaded as `He_poured_the_WHOLE_pool_🍫🥛🍩_#roblox_#funny_#memes.webm`)
- **Format:** `1080x1920` (9:16 vertical), `30 fps`, total duration **`18.86 s`** (real clip `0.00–3.90 s` + friend's Roblox part `3.90–18.86 s`).
- **One-sentence premise:** A guy pours milk straight into a small bag of chocolate malt balls to eat like cereal; Brian tries it on the couch, finishes the tiny bag in one gulp, and immediately escalates to pouring a giant snack bag and giant milk pitcher into his backyard swimming pool so he can float inside it on a donut tube.
- **Note on sound measurements:** The `remix_analyze.py` numbers below measure RMS levels only; vocal lines and SFX cues were verified directly from the extracted audio track (`reference_audio.mp3`).

## Real-clip window check
- **Window:** `0.00 s` to `3.90 s` (**`3.90 s`**, right inside the 3–5 s rule).
- **Joke clarity:** Understood in < 1.5 s (guy excitedly pouring a pitcher of milk directly into an open Maltesers bag).
- **Strongest cut frame:** `3.90 s` — milk is actively flooding over the Maltesers in the red bag while the guy stares wide-eyed/open-mouthed; hard cut straight into Brian doing the exact same pour on his living room couch.

## Moments table (full reference video)

| Time (s) | Dur (s) | Section | Action | Camera | Motion (max) | Sound peak (dB) & audio cue |
|---|---|---|---|---|---|---|
| `0.00–3.90` | `3.90` | **Real clip** | Guy in red bandana on beige sofa holds open Maltesers bag and pours milk from a white ceramic pitcher directly inside, reacting excitedly (`"Milk! nenenene..."`). | Medium-to-close handheld push-in on bag & face | `10.9–23.0` (spike `87.1` at cut `3.90s`) | `-8.2` to `-18.3 dB` (voice + pour) |
| `3.90–5.30` | `1.40` | Roblox S1 | Character on living room armchair holds red chocolate-balls bag (left) and pours white milk pitcher (right) into the bag. | Medium front-3/4 shot, sunlit window & plant behind | `4.2–7.9` (cut `89.8`) | `-18.3` to `-29.2 dB` (bag crinkle + milk pour) |
| `5.30–6.03` | `0.73` | Roblox S2 | Top-down close-up inside the open red snack bag: glossy chocolate balls bobbing in white milk as stream pours in. | Extreme close-up looking down into bag | `28.9` (cut `91.0`) | `-19.0` to `-29.7 dB` (close pour splash) |
| `6.03–8.37` | `2.34` | Roblox S3 | Gulps the whole bag in one go → shocked empty look → shakes bag upside-down sad → mischievous smug "idea!" grin. | Medium close-up on armchair | `16.2–51.7` (cut `84.3`) | `-13.2` to `-28.7 dB` (gulp + sad comedic sting + idea cue) |
| `8.37–10.43` | `2.06` | Roblox S4 | Backyard pool: strains and pushes a GIANT red snack bag standing beside the pool; it tips and crashes into the water. | Elevated wide 3/4 on deck & turquoise pool | `4.5–9.9` (cut `37.3`) | `-14.8` to `-21.8 dB` (grunt + giant crinkle crash + splash) |
| `10.43–12.50` | `2.07` | Roblox S5 | Runs to right edge and pushes a GIANT white milk pitcher into the pool; massive wave of white milk + hundreds of chocolate balls fill the pool. | Elevated wide 3/4 from opposite deck angle | `4.5–10.2` (cut `62.1`) | `-13.7` to `-20.1 dB` (grunt + giant thud + huge pour/splash) |
| `12.50–14.83` | `2.33` | Roblox S6 | Wearing a pink sprinkled donut floatie, leaps off the pool deck and cannonballs straight into the choco-milk pool with a huge white splash. | Front medium shot on pool edge, tracking splash | `32.7–52.7` (cut `95.4`) | `-9.7` to `-18.9 dB` (jump whoosh + massive splash) |
| `14.83–17.10` | `2.27` | Roblox S7 | Floating happily in donut tube amid chocolate balls, scoops one up, eats it (`CRUNCH!`), and smirks smugly at camera. | Close-medium front shot in pool, giant pitcher behind | `5.6–16.1` (cut `49.3`) | `-10.1` to `-34.9 dB` (munch/crunch + start of closing line) |
| `17.10–18.86` | `1.76` | Roblox S8 | Smooth crane-up & pull-back from smug face in donut tube revealing the whole choco-milk pool with giant bag + giant pitcher. | Crane-up / pull-back reveal | `24.2–49.3` | `-15.4` to `-26.4 dB` (`"Now THAT'S family size!"` + ending chime) |

## Studio registry check
- **Existing & reusable:**
  - Character: `brian` (`data/cast.json` — keeps signature purple ES varsity jacket, backwards ES cap, detailed hair).
  - Looks: `INTERIOR_NEUTRAL` / `CURTAIN_ROOM_DAY` (living room daylight), `BACKYARD_DAY` / `PATIO_DAY` (sunny backyard pool).
  - Expressions: `smug`, `amazed`, `bigHappy`, `surprised`, `hollowShock`, `sad`, `pout`, `strain`, `yum`, `yumChew`, `confident`.
  - Existing sets checked: `livingRoom` (currently evening party living room with grey sofa & dog portraits — easier and cleaner to build a dedicated sunlit `chocoLiving` or extend with a clean daytime armchair mode), `backyard` (patio/lawn without a swimming pool).
  - Existing milk effects checked: `milkBag` (cow-print pouch), `milkBurst`, `milkJet`, `milkFlood`, `splash`.
- **New engine items needed (all going through refinement sheets!):**
  1. **Set `chocoLiving`** (`src/engine/sets/chocoLiving.ts`): Bright daytime living room matching the clip — cozy warm leather armchair, sunlit tall window with sheer curtains & garden view outside, textured warm walls with wainscot/trim, oak plank floor + woven rug, wooden side table with potted green plant, framed art.
  2. **Set `backyardPool`** (`src/engine/sets/backyardPool.ts`): Sunny backyard with an in-ground swimming pool framed by a textured redwood plank deck, stone coping, stainless pool ladder, mosaic blue tiles, lawn, wooden privacy fence, leafy trees, patio furniture/potted plants, plus dynamic pool fill parameter (`water` → `milky` transitioning smoothly as the giant pitcher dumps!).
  3. **Hero props & VFX (`src/engine/vfx/chocoPool.ts`)**:
     - `chocoBag`: glossy red foil snack bag (`CHOCO BALLS`) with crimped metallic ends, rich printed artwork, open interior with chocolate balls (works both hand-held and giant!).
     - `milkPitcher`: smooth lathe-turned glossy ceramic pitcher with pouring spout, curved handle, `"FRESH MILK"` label, liquid interior (works hand-held and giant!).
     - `chocoBagCloseup`: macro open-bag interior filled with glossy floating chocolate balls, creamy rising milk surface with ripples, and pouring milk stream for S2.
     - `donutFloat`: plump inflatable pink-frosted donut ring with wavy strawberry glaze drip, colourful 3D sprinkles, and subtle shine.
     - `chocoPoolFill`: animated pool surface (clear turquoise water → swirling milk flood → creamy white milk), hundreds of bobbing glossy 3D chocolate balls (`InstancedMesh`), pour ribbons, and sculpted 3D milk splash droplets/crown for the bag crash, pitcher dump, and cannonball jump!
     - `chocoBallSingle`: glossy chocolate ball held in Brian's hand in S7 so he visibly lifts it to his mouth and eats it.
  4. **Clips (`src/engine/anim/clips.ts`)**: `couchPour`, `couchChug`, `couchShakeEmpty`, `pushHeavy`, `poolJump`, `donutFloatEat` (clean seated, pushing, jumping, and floating poses checked on boards).
