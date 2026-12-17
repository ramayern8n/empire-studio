# Funny Remix lessons (read at the start of every session; add to it at stage 8)

## From the FIYAA pilot (8 December 2026)
**Process**
- Show the gag script and wait: it was approved with the recommended defaults (Brian in a bib as the baby, original window 1.1 to 5.1 s = 4.0 s, escalation "the fire goes through the ceiling").
- **Refine by rounds, with a review sheet, before the full render** (`refinement-loop.md`). The first build was judged too poor; two sheet rounds made the video "MUITO melhor".
- Look at the board (2 frames per shot) before every full render; one board is about 70 s, one still is 44 s, so boards are far cheaper than stills.
- Keep the previous video as `_v1` and the previous item source as a backup.

**Framing and staging (portrait 720x1280)**
- The horizontal view is only about 10 studs wide at 20 studs from the subject. Objects near the lens block shots: the soy bottle and shakers blocked S3, S4 and S7 until moved and scaled down.
- A hero prop must be checked in the hand: the chef's bottle first pointed with its flat base forward (flip in `reel.ts`).
- Whip pan = two camera keys at `f:-1` and `f:5` with `easeOutCubic`.
- Cut the real clip on the strongest reaction frame (wide-eyed baby), so the audience wants the Roblox reaction.

**Fire (known weak point)**
- A billboard `flame` is a thin tongue; a puff column (`fireColumn`) reads as a fireball or glow. For a column through a ceiling the pilot needed: gain 0.42 (0.28 was too white, 0.15 invisible), 70 puffs, `coreFrac 0.12`, a camera that tilts up with the column, and `ceilingBurst` with sky behind. It still reads as glow. Next time build proper flame tongues and show an effect sheet before using it.

**Render on this 1 GB GPU**
- Use `--concurrency 1`. At concurrency 2 Chrome ran out of memory on fire shots (single 375-frame render at frame 52; part 3 with 500 embers and a 60-puff column). Concurrency 1 was both stable and faster.
- Do not run `tsx`/the registry while a render runs.
- A session restart kills a background render; `render_parts.py` resumes from finished parts.
- Blank (white) frames with exit code 0 are possible on this card: always look at frames (memory note `gpu-blank-pictures`).
- `glitch_check.py` reports dark scenes as "black patch" (pilot: S1 frames 4-28, S5 frames 243-269 under the dark ceiling, S7 start). They are false positives: look at the frames.

**ffmpeg and tools**
- This ffmpeg build has no `-pattern_type glob`; tile an image sequence with `-start_number 0 -i dir/element-%d.jpeg` (two-digit `element-%02d` when the sequence has 10 or more frames).
- Sound analysis only gives levels: say so, and do not claim to know what was said or sung.
- `astats reset=5` floods the output: the analysis script resets per frame and aggregates per 0.25 s.

**Sound**
- Library sounds were enough (`fire`, `hiss`, `whoosh_air`, `whoosh_short`, `riser_burst`, `explosion`, `rockslide`, `crowd_panic`, `crowd_cheer`, `glass_rattle`, `pop_b`); the baby's "ooh" was synthesised (sine glide with vibrato and harmonics) and is a placeholder: no recording exists.
- Duck the fire bed for 0.3 s before the big hit, then let it roar. Master to -1.5 dBFS; the real clip is loud (about -13 dB in the fire), so the Short measured mean -20.5 dB, peak -0.7 dB.

**Registry gap**
- Characters that live only in a project cast (for example `baby` in mountain-lullaby) are invisible to `registry.ts search`.

## Open improvements (propose to the user, do not assume)
Real flame effect; refine chef and the other diners; build the sooty look (eyebrows gone, smudges); animals; a baby model if a clip needs a real baby; the griddle still looks flat blue-grey from far; food slightly large.

## Dog-police remix (2026-12-10): what the second pilot taught
- **Approved by the user after 3 review rounds + 2 video versions.** Output `out/funny-dog-police.mp4`; project in `projects/funny-dog-police/` (`make_final.py` with global chase functions sampled per shot, `mix_audio.py` with numpy-synthesised sounds).
- **The main character must be recognisable, not just present.** Round 1 put Josh/Brian-lookalikes in generic uniforms and the user rejected it. What worked: Brian keeps his own cap (backwards, ES logo), hair and varsity jacket, plus ONE role detail (`policeBadge`). Other cast members keep a role uniform.
- **Cartoon animal checklist** (dog v2): tapered limbs with round joint spheres (open cylinder ends look torn), floppy ears, collar, expressive brows with an asymmetric raised brow, eyelids as hemispheres, eyes not too big, a named face list (serious, smirk, cheeky, wow, scared, silly) and a pupil glance toward the other character.
- **Hands must grip**: put the grip target on the handlebar axis and scale the fist around it; elbows out.
- **Props must not hide the face**: a megaphone held at arm's length toward a front camera covers the face; hold it low and to the side.
- **Reaction ending**: keep the shock to the last frame (`surprised`, eyes up). `amazed` reads as a smile; a laugh made the user say it was less funny. Hands-to-cheeks hides the face from a front camera, so do not use `sitCheek` for close-ups.
- **Camera limits on `cityAvenue`**: buildings start at |z| = 19, so keep cameras at |z| <= 17.5; lamp poles stand every 38 studs at z = +-14.2 and ruin low cameras (shift the camera x past them or put it on the far side).
- **Pipeline slips**: face lists in a shot are SHOT-LOCAL frames, global frames are only for the motion functions; an effect that runs past its last key extrapolates (the bird grew huge): add a holding key; no scipy in the studio venv (use numpy FFT masks for filters).
- **Speed**: the Roblox part rendered in about 1.5 min with `--concurrency 1`; boards in about 70 s.

## Swing ride remix (2026-12-12): first video with riding/attached actors
- **Riding and upside-down actors:** use `attach` (actor, camera, effect) on anchors of a ride effect (`swingRide`: `rig`, `seatN`); keys are in the anchor's frame. Example: `projects/funny-swing-ride/make_final.py`.
- **A tilting seat moves its rider:** `heroFlare` 0.12 pushed the hero seat 1.6 studs sideways and off-centre; keep it at 0.02.
- **Speed reads with the camera on the ride** (`camera.attach: "rig"`) plus explicit `motionBlur` ranges: characters stay sharp, the world smears. A world camera with blur made thin seats and chains vanish.
- **Check what hangs between camera and hero:** a neighbouring seat (`skip`) or Brian's trailing feet blocked three shots.
- **The `scream` face reads as a grin** in close-ups; use `surprised` or `hollowShock`.

## Golf remix "Brian hit the Moon" (2026-12-12)
- **Check the real clip's shape before assembling.** A 4:5 source was being stretched to 9:16. The studio's `remix_assemble.sh` now centre-crops; when the action is off-centre, pre-crop with ffmpeg `crop` (and `delogo` for screen-recording timers and speaker icons) and pass that file.
- **A state does not carry across shots:** the Moon was cracked in one shot and whole in the next. Set it in every later shot (`cracked: true`).
- **The strongest final frame put the threat behind the hero's head** (huge dimmed Moon behind the close-up), with him turning to the camera in the shot before.
- **Golf poses:** arms straight overhead with the chest turned covers the face; keep the backswing hands at shoulder height with bent elbows. Code: `golfRange`, `golfBall`, `moon`, `golfClub`, `yawKeys`, `bumpAt`.

## Toad flip remix "Sua vez" (2026-12-12): first hero animal
- **Round 1 (stacked rounded blocks) was called ugly.** What passed: one smooth body from a distance field with vertex colours (`src/engine/vfx/toad.ts`), big glossy eyes with lids, short thick limbs.
- **A black night background was called empty and ugly**, even though the real clip is black: add a moon, lit houses, trees, flowers and fireflies (`src/engine/sets/fenceNight.ts`).
- **Somersaults and face plants:** actor `pitchKeys` (turns about the body's middle); set `contactShadow: 0` while the actor is in the air.
- **remix_assemble can peak at 0 dB** with a loud real clip: run `alimiter=limit=0.82` on the final audio.

## Balloon remix "Brian becomes the balloon" (2026-12-12)
- **Inflating a character:** actor `puffKeys` / `cheekKeys` (`Avatar.puff`); the head must rise with the belly (1.22 studs) or the belly hides the mouth. A balloon or effect follows the lips with `mouthOf: 0`.
- **Hanging lamps between the lens and the hero blocked five shots:** keep them behind him or to the sides, and turn them off for the close-up.
- **A balloon at the mouth must point sideways in the picture,** not toward the camera, or it hides the face.
- **`<project>/build.sh`** (sound, render, assemble in one background run) finishes the video even if the session stops.

## Backyard fails (2026-12-12): two real clips in one Short
- **Show the cause of the escalation** before it happens (a gust with bending trees, leaves and a flying towel before the hammock spins). "It starts out of nowhere" was the user's complaint.
- **Props in the hands:** attach held objects to the hands (`handOf` on an effect), never to a fixed point, and look at a close still.
- **Two-clip format** (real, Roblox, real, Roblox, 23 s) was approved for short clips that share a place.
- Brian's shorts purple, not the colour of the real person's clothes.

## Ball through the roof (2026-12-12)
- **A hole that opens mid-shot:** the set's hole is a static parameter. Cut the shot into segments with the same camera and clock (`frames` + `startAt`) and switch `setParams` at the frame of the break (`parts()` in the project's `make_final.py`).
- **`ceilingBurst` hangs visibly under the ceiling until `t0`:** add it only to the segment that already has the hole.
- **Rooms read as real with little work:** dark gradient planes where walls meet floor and ceiling, the colour texture reused as `bumpMap`, and everyday details (radiator, sign, clock, rug). A house needs glass with sky reflection and curtains (not glowing yellow by day), door with porch, gutters, path, pavement and leafy trees. The user praised this round.
- **A held object on a rider lags** unless effects with anchors update before the hands are read (fixed in `reel.ts`).
- **A broken piece on a head** reads as paper unless it keeps a recognisable part of the object (the brass rim of the lamp) with the glass facing the camera.

## Chocolate cereal pool remix (2026-12-14)
- **Approved v2** (`Shorts/027 - Chocolate Cereal Pool.mp4`, 18.87 s, 0 ElevenLabs credits — exact synced audio from friend's reference video).
- **Check liquid pour & face on a full-res still:** `headPitch` 18 deg pushed Brian's bangs over his eyes, and a slight X/Y offset sent the milk stream outside the bag. Fixing `headPitch` to 1–3 deg and aligning the pitcher spout directly over the bag opening solved both.
- **Empty pool → rising milk beats pre-filled water pool:** showing the dry tiled pool first so chocolate balls spill onto the dry floor, then raising the milk plane from bottom to brim (`levelKeys`) when the giant pitcher tips made the gag way cleaner.
- **3D splash droplet scale:** keep splash droplet base radius around `0.085` (not `0.24`), widened radially so Brian's face stays clean inside the burst. Sets `chocoLiving`, `backyardPool`; looks `CHOCO_LIVING`, `CHOCO_POOL`; effects `chocoBag`, `milkPitcher`, `chocoBagCloseup`, `donutFloat`, `chocoPoolFill`, `chocoBallSingle`.


## Parkour wall delivery remix (2026-12-15): first full Empire Cinema Funny Remix (`CINEMA_DAY` + `parkourAlley`)
- **Wall-running math (`worldAnchor` + `pivot.rotation.order = "YXZ"`):** with `a.yaw = 0` and `pivot.rot = [rx, 0, 90]`, feet stay planted on `+X` walls while `rx` smoothly rotates facing direction (`-90` = straight up `+Y`; `-64` to `-78` = facing up toward high-angle vertigo cameras).
- **Window sill clipping check:** `torsoPitch` pivots from `y = 0` (feet), so an actor leaning over a sill needs `>= 0.8` studs clearance behind the exterior wall (`x = 6.85` behind `x = 5.6`) so knees never poke through.
- **Empire Cinema speed & look:** `CINEMA_DAY` (`AgX` + `outdoorSun` PMREM + GTAO + `cinemaAvatar: true`) + PBR `parkourAlley` + `addCinemaTree`/`addCinemaPottedPlant` rendered 380 frames (`720x1280`) in 1m28s (`--concurrency 1`, 4 parts) with zero glitches (`glitch_check` flags on frames 132–133 were foreground navy police caps).
- **11 reusable meme audio clips extracted, auditioned & normalized into `sfx/meme_*.wav`** (0 ElevenLabs credits).

## Mouse & ceiling fan remix (2026-12-15): `maya` + Pixar SDF `cartoonMouse` + 360° `ceilingFan` (`CINEMA_LIVING` + `mouseLiving`)
- **Approved v1** (`Shorts/031 - When You See A Mouse.mp4`, 15.30 s, 0 ElevenLabs credits, `no glitches found`, rendered 342 frames in 1m35s with `--concurrency 1`).
- **New permanent recurring character `maya`** in `data/cast.json` (2 character-sheet rounds: added sculpted `hairBow` satin headband/bow + subtle `ES` embroidered hoodie crest + smoothed `long` hair crown).
- **360° finished rooms + `blade` anchor:** enclosing all 4 walls in `mouseLiving` with a glowing rear floor lamp & sunlit window made `camera.attach: "blade"` throw dramatic real bright/dark lighting sweeps across Brian's face on every revolution.
- **Check `actor.path` keys & `EASE` names before board render:** `actor.path` has no `ease` field; use `backOut` (not `easeOutBack`).

## Skeleton backflip airport remix (2026-12-15): `airportTerminal`, `cartoonSkeleton`, `skeletonKiosk`, `rollingSuitcase`, `squashKeys` (`CINEMA_INDOOR`)
- **Finished v1** (`out/funny-skeleton-backflip.mp4`, 17.43 s, `no glitches found`, mean `-13.2 dB`, max `-0.4 dB`, 41.5 ElevenLabs credits for 3 Brian lines in `sfx/voz/` + viral meme audio from reference clip; 375 frames rendered in 3m22s with `--concurrency 1`).
- **Always include `"captions": []`** in `sheet.json`, `board.json`, and `final.json` to prevent default `"sample"` caption watermark.
- **Keep 360° interior back/front walls well behind max camera Z** (`z = +16.4` for cameras up to `z = 12.6`) and audition `roblox_audio.wav` before full render to verify viral clip timestamps.

## Egg catch football remix (2026-12-15): `marcus` (#10) & `erik` (#9) + `eggKitchen` (`CINEMA_LIVING`)
- **Permanent secondary cast members `marcus` (#10) & `erik` (#9)** added to `data/cast.json` with reusable `"soccer"` jersey torso, `fade` & `manBun` hairstyles, and tall `socks`/`sockStripe` shorts (`eggKitchen` set with golden-purple `ES` island medallion, `heroEgg`, `eggCarton`, `islandSmash`, `diveStreaks`).
- **`camera.shake.decay` must be `< 1.0` (e.g. `0.76`)** because `evalCamera` computes `Math.pow(sh.decay, n)`; a value `> 1` explodes the camera angle (`glitch_check.py` caught it immediately, re-render passed with `no glitches found`).
- **Finished Short:** `out/funny-egg-catch.mp4` (`16.43 s`, `720x1280`, `30 fps`, 0 ElevenLabs credits, synced directly to the reference video's audio + subtle studio SFX layers).
