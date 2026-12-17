# Gag Script: `funny-parkour-wall` ("He Didn't Stop At The Wall")

## Premise taken literally
In the real clip, a food-delivery guy cornered by two officers in a narrow alley parkours up the wall to escape. Taking that premise literally: **Brian doesn't stop at the top of the alley wall — he shouts "PARKOUR!" and sprints horizontally straight UP the side of a 20-story modern apartment skyscraper, knocks on a 20th-floor window, and casually hands Josh his takeout order while Officers Kyle and Guard stare up from tiny ant-size far below.**

## Real-clip window
- Source: `projects/funny-parkour-wall/reference.mp4` (exact original viral clip from the reference video)
- Window: **`0.00 s` to `4.00 s` (`4.00 s`)** — keeps original audio intact; cuts hard right as the runner leaps and pulls himself up the right wall while the guards sprint underneath.

## Cast (Empire Studios identity preserved)
- **Brian (Protagonist — Food Delivery Runner):** Exact studio `brian` from `data/cast.json` (purple **ES** varsity jacket, purple **ES** backwards cap, signature brown hair) + **yellow insulated delivery backpack** (`deliveryPack`) with straps over his purple jacket (so he visually bridges the real clip's yellow pack from behind without losing Brian's identity!) + **takeout delivery paper bag** (`takeoutBag`) in his right hand.
- **Officer Kyle / "Caio" (Lead Cop — Rival/Villain):** `kyle` from `data/cast.json` (same skin, mean brows, cocky rival attitude) in dark navy **police uniform** (`police` torso with gold star badge, `"OFC. KYLE"` brass nametag, tie & utility belt) + dark navy peaked **police cap** (`policeCap`) over his black hair + glossy red **whistle** (`whistle`).
- **Officer Guard (Partner Cop — Secondary):** `guard` from `data/cast.json` in matching dark navy **police uniform** (`"OFC. DONUT"` brass nametag & gold badge) + police cap. Runs alongside Kyle and delivers the wide-eyed **"Whoa / Wow!"** stunned close-up!
- **Josh (Upstairs Customer):** Exact studio `josh` from `data/cast.json` (messy brown hair, teal overshirt, blue pendant) inside his 20th-floor apartment window, sliding it open to receive his delivery in total disbelief.

## Upgraded Set & Visual Style (familiar layout, cooler look!)
Instead of the reference video's plain flat beige walls and flat white bathroom-tile tower, we build a richer urban set **`parkourAlley`** (`PARKOUR_DAY` look):
- **The Alley:** Warm weathered urban brick & architectural concrete panels, wet-sheen dark asphalt with curb & drain grate, black-iron parapet railings up top, industrial conduit pipes & vent boxes, warm sunlit diagonal shadows, and a shadowed tunnel archway (with warm ceiling lamp) where Kyle & Guard burst out.
- **The Skyscraper:** Modern warm-sandstone & charcoal-steel residential high-rise with recessed dark-framed sliding glass windows (real sky reflections + interior curtains), Juliet metal railings, mounted white AC condenser units, neighboring modern skyline towers across the street, and miniature street-level trees/crosswalk/cars far down below for maximum vertigo!

## Shot Table (Roblox part = `12.60 s` = `378 frames` @ 30 fps; Total Short = **`16.60 s`**)

| Shot | Time (s) | Frames | Stage | Framing & Camera | Action & Faces | Sound |
|---|---|---|---|---|---|---|
| **S1** `alley_skid` | `0.00–1.60` | `48` (`0–48`) | Faithful | Chase cam behind Brian running down the upgraded brick/concrete alley toward the tunnel archway; smooth braking push-in. | Brian (purple ES jacket + yellow delivery pack + takeout bag) sprints forward; **Kyle & Officer Guard** burst out of the shadowed tunnel ahead running straight at him! At `f=30`, Brian plants his heels and **skids hard** (`skidStop`, arms thrown wide, sneaker dust puffs!). | Running footsteps, cartoon tire-screech skid, `whoosh_quick` |
| **S2** `brian_smirk` | `1.60–2.30` | `21` (`48–69`) | Faithful | Tight front close-up on Brian in the alley (chin high, slight 6% push-in). | Starts wide-eyed `surprised` (`f=0–10`) looking ahead at the cops, then snaps cleanly into a confident **`smug` smirk** (`f=11–21`) as an idea clicks! | Comedic record-scratch / `pop_soft` on smirk beat |
| **S3** `kyle_whistle` | `2.30–2.85` | `17` (`69–86`) | Faithful | Tight front close-up on **Officer Kyle** (`OFC. KYLE` badge clear, fierce `angryFrown` brows, subtle shake on blast). | Kyle puffs his cheeks and blasts his glossy red police whistle aggressively while pointing/charging forward! | Shrill loud **police whistle** blast + subtle shake |
| **S4** `wall_launch` | `2.85–4.35` | `45` (`86–131`) | Faithful → Escalation | Dynamic back-3/4 low angle in the alley, tilting up as Brian shoots skyward past the cops! | Brian pivots toward the right wall, yells **"PARKOUR!"**, leaps sideways and **sprints straight UP the sheer vertical wall horizontally** (feet planted perpendicular to the facade, sneaker dust puffs!), zooming effortlessly right past Kyle & Guard as they lunge and miss underneath! | **Voice Brian:** `"PARKOUR!"` + upbeat chase beat kicks in + rapid wall-step taps + `whoosh_air` |
| **S5** `tower_climb` | `4.35–5.95` | `48` (`131–179`) | Escalation | Epic extreme low-angle over-the-shoulders of Kyle & Guard looking straight UP the soaring 20-story sandstone-and-steel skyscraper! | Kyle & Guard freeze staring straight up as Brian rockets up the entire 20-story facade like a tiny unstoppable ant defying gravity, soaring past balcony after balcony and AC units! | Driving chase beat + rising `whoosh_air` + rapid distant wall steps |
| **S6** `guard_wow` | `5.95–6.55` | `18` (`179–197`) | Escalation Reaction | Tight close-up on **Officer Guard** tilted up toward the sky (wide amazed eyes, mouth open!). | Guard stares up completely mesmerized (`amazed` → `ooo`), breathing out **"Whoa... wow."** (*"Uau..."*)! | **Voice Guard:** `"Wow."` (amazed, comedic pause in beat) |
| **S7** `facade_sprint` | `6.55–8.05` | `45` (`197–242`) | Escalation | Energetic side-3/4 camera tracking straight UP alongside Brian as he sprints vertically past windows & Juliet railings, then whip-brakes at the 20th-floor window! | Brian sprints horizontally straight up the building (`determined` → `confident`), takeout bag swinging safely in hand, dust puffs trailing; at `f=30` he skids neatly to a halt right beside **Josh's closed apartment window** and **knocks twice** (`wallKnock`)! | Rapid wall steps + crisp brake screech + **knock-knock** on glass (`pop_c` / glass tap) |
| **S8** `josh_window` | `8.05–8.80` | `22` (`242–264`) | Twist Setup | Close-up from just inside/beside the 20th-floor apartment window looking at **Josh** as he slides the glass open! | Josh slides the dark-framed window open, leans his head out expecting nothing... sees Brian standing sideways 20 stories in mid-air, and his face freezes in pure **`hollowShock` / `surprised`**! | Sliding window whoosh + subtle comedic gasp/sting (`pop_b`) |
| **S9** `hand_order` | `8.80–10.40` | `48` (`264–312`) | Punchline | Clean medium side-3/4 outside the 20th-floor window (both Brian standing horizontally perpendicular to the wall AND stunned Josh in the open window clearly framed!). | Completely chill (`confident` → `wink`/`bigHappy`), Brian holds out the takeout bag and casually says **"Your order."** (*"Seu pedido."*, mouth `talk`), handing it smoothly into stunned Josh's hands! | **Voice Brian:** `"Your order."` + crisp paper-bag rustle + subtle `bell_pop` |
| **S10** `vertigo_finale` | `10.40–12.60` | `66` (`312–378`) | Held Reaction Finale (`2.20 s`) | **Signature high-angle vertigo shot (Dutch roll!)** looking down past Brian & Josh straight down the sheer 20-story facade all the way to the tiny street & ant-sized Officers Kyle & Guard far below! Gentle 6% push-in on Brian. | Brian leans back effortlessly horizontally on the sheer wall (`wallChill` — arms crossed / cool chill smirk, turning eyes to camera with **`smug` / `confident`** look!), while Josh clutches his takeout bag in the window staring in total **`hollowShock`**, with tiny Kyle & Guard frozen far down on the street! Held crisp for **2.2 s**! | **Iconic cool trap/hip-hop beat drop** (clean 2.5 s cool punchline drop!) + `camera_shutter` / crisp sting |

## Check against the 8 format rules
1. **Total 13–20 s:** `4.00 s` real + `12.60 s` Roblox = **`16.60 s`** (PASS — virtually identical to the viral 16.1 s hit!).
2. **Joke clear in 1–2 s:** Delivery guy cornered by cops in narrow alley, leaps up wall immediately (PASS).
3. **Faithful start:** Same viral alley chase, skid stop, smug turn, cop whistle, sideways wall jump (PASS).
4. **ONE escalation:** Doesn't stop at the alley wall → runs 20 stories straight up a skyscraper to hand Josh his order (PASS).
5. **Shot variety:** Behind-back chase, tight hero CU, tight cop whistle CU, dynamic wall launch, extreme low-angle tower scale, amazed cop CU, vertical facade tracking cam, interior window reveal, horizontal hand-off medium, high-angle vertigo finale (PASS).
6. **Held reaction ending:** `2.20 s` crisp held reaction of smug Brian + shocked Josh + tiny cops far below (PASS).
7. **Cast & Brian identity:** Brian keeps purple ES jacket + ES cap + hair (plus yellow delivery pack bridging the real clip); Kyle as lead cop (`OFC. KYLE`); Guard as partner cop (`OFC. DONUT`); Josh as upstairs customer (PASS).
8. **Synced sound & no captions/narration:** Real clip keeps real audio; Roblox part driven by punchy SFX + 3 iconic short voice moments (`"PARKOUR!"`, `"Wow."`, `"Your order."`) + cool finale beat drop; no text overlays or narration (PASS).

## New Engine Items (all checked in registry)
1. **Set `parkourAlley` + look `PARKOUR_DAY`** (`src/engine/sets/parkourAlley.ts`) — upgraded brick/concrete alley + tunnel + 20-story sandstone/steel residential skyscraper + sliding window + interior room + neighboring towers + miniature street/cars below.
2. **Outfits & Accessories:**
   - `police` torso (`src/schema/cast.ts` + `src/engine/avatar/detailed/`) — dark navy shirt, pockets, gold star badge, brass nametag (`OFC. KYLE` / `OFC. DONUT`), collar/tie, belt.
   - `policeCap` hair style — peaked navy police cap with gold emblem (keeping Kyle's black hair and Guard's hair underneath).
   - `deliveryPack` accessory — bright yellow insulated delivery backpack with shoulder straps & logo worn over Brian's purple ES jacket.
   - `whistle` prop/accessory — red & silver police whistle.
3. **Props & VFX (`src/engine/vfx/parkourProps.ts`):**
   - `takeoutBag` (crisp folded takeout bag with ES emblem & receipt, follows hand via `handOf` / `worldAnchor`).
   - `wallDust` (light cartoon dust puffs at Brian's feet during skid & vertical wall sprint).
4. **Animation clips (`src/engine/anim/clips.ts`):** `skidStop`, `wallSprint`, `blowWhistle`, `wallKnock`, `handOrder`, `wallChill`, `windowPeek`.

## Approved Decisions (2026-12-14)
- **Brian's look:** Keeps his signature **purple ES varsity jacket + purple ES backwards cap** with the **yellow insulated delivery backpack** strapped over it + white/kraft takeout bag in hand.
- **Audio:** Reusing the 11 extracted & normalized meme audio clips saved permanently in `sfx/meme_*.wav` (0 ElevenLabs credits): `meme_footsteps_run`, `meme_tire_screech`, `meme_police_whistle`, `meme_parkour`, `meme_parkour_beat`, `meme_wow`, `meme_window_knock`, `meme_window_slide`, `meme_your_order`, `meme_bag_rustle`, `meme_cool_beat_drop`.
- **Status:** **PAUSED before Stage 3 (3D set/character build)** while the user finishes graphics quality research in another chat. Resume Stage 3 once the user gives the go-ahead.
