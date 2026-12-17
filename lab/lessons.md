# Lessons

Read this file before every stage of every video and apply what it says. After each finished video, add at most five
new lessons at the top of "Open" (newest first). A lesson must name the thing to change (a file, a field, a number)
and the evidence. When a lesson has been built into the engine or a preset default, move it to "Built in".
Remove a lesson that turned out to be wrong, and say so in the report.

## Open

From "Speed Turkish Tea Prank Remix (041)" (2026-12-17 — Blender 5.2 Cycles OptiX RTX 4060):
- **Prevent RTX 4060 8 GB VRAM swap & Cycles OptiX shader re-sync during lip-sync renders:** calling `cc.set_canonical_face()` every frame re-links `ShaderNode` sockets and triggers OptiX re-sync (~2 min/frame when VRAM > 6 GB on heavy Poly Haven sets). Cache `_last_face_expr` and only swap `tex.image = img` when changed, plus enable `scene.render.use_simplify = True` + `scene.cycles.texture_limit_render = "1024"` and render 1080p in clean 140-frame chunks (`15–20 s/frame` steady, zero VRAM swap).
- **Canonical character facing sign (`rot_z_deg`):** with `rot_z_deg = 0` facing camera (`-Y`), **negative `rot_z_deg`** turns character LEFT (`-X` on screen) and **positive `rot_z_deg`** turns RIGHT (`+X` on screen). Verify gaze/carry direction on the very first Look Board!
- **Always force `-ar 48000` after `loudnorm` and concat with `filter_complex concat=n=2:v=1:a=1`:** FFmpeg `loudnorm` upsamples to 96 kHz internally and `-f concat -c copy` produces a non-monotonic DTS warning at the real-clip/3D seam.

From "Empire Cinema 2.5 + Sculta Hybrid & BlackBunny Benchmark" (2026-12-16 — MANDATORY FOR GEMINI, CLAUDE & GPT):
- **Read `docs/empire-cinema-master-playbook.md` first:** holds the full tool matrix (Sculta vs Blender vs Poly Haven), hair physics, Blender 5.2 compositor, camera/impact frames, cinema HUDs/title cards, RTX 4060 benchmarks, and 70–80% quota-saving rules.
- **Sculta FIRST for props, machines, furniture, vehicles & bosses (`assets/props/sculta/*.{sculta,glb}`):** compiles watertight in ~200 ms with 5× fewer tokens than raw `bpy` mesh scripts; import in 1 line via `sculta_props.load_prop(...)` (never boost glTF `Emission Strength` unless `em_str > 0.05` or explicit emissive material name!).
- **Live hair + Blender 5.2 Compositor + GPU OPTIX denoiser are 1-line built-ins:** `cc.enable_hair_motion(char)` animates root-pinned hair tips; `ed.setup_cinema_compositor()` adds zero-cost `Fog Glow` bloom + `Lens Distortion` chromatic spikes; hardware `denoiser="OPTIX"` cuts 1080p RTX 4060 frame time from ~12.5 s down to ~4.5 s (and use `BLENDER_EEVEE` Raytracing ~0.6–1.5 s/frame for 8–10 min long videos!).
- **Expression-locked 3-stage lip-sync + emissive eye masks:** NEVER swap `cocky` ↔ `neutralTalk` (flickers brows/eyes!) and NEVER place 3D eye spheres (clipping!). Use `_talkE`/`_talkA`/`_blink` and `_emit.png` masks (`cc.set_canonical_face(char, expr, emit_strength=11..14)`), and attach held props directly via `cc.get_hand_world_pos(char, side)`.
- **Token/quota discipline:** inspect **ONE stitched contact sheet** instead of reading 6–12 individual PNGs, always support `--only`/`--frames` surgical re-renders, and keep 3D holographic code cylinders wider than camera orbit (`r >= cam_rad + 1.0 m`).

From "Empire Cinema Graphics Upgrade" (2026-12-14 — MANDATORY STANDARD FOR ALL FUTURE VIDEOS):
- **Use `CINEMA_*` looks (`CINEMA_DAY`, `CINEMA_LIVING`, `CINEMA_INDOOR`, `CINEMA_SUNSET`, `CINEMA_NIGHT`) on every new video** (Shorts, Historinhas, and Long Videos): they activate procedural PMREM HDRI (`src/engine/looks/env.ts`), Blender `AgX` tone mapping, 3-point cinema lighting, tight GTAO, and `cinemaAvatar: true` (velvety skin + twill fabric PBR preserving canonical character colors). Full guide: `docs/empire-cinema-graphics.md`.
- **Every new set must use paired PBR maps (`src/engine/tex/pbr.ts`) and sculpted foliage/architecture (`src/engine/sets/cinemaProps.ts`):** no faceted icosahedron trees, no neon-lime grass, no flat untextured walls/floors, always deep window reveals + trims + 3 depth layers + angled sunlight shadows.
- **Avoid washed-out `AgX` renders:** keep `env.intensity` 0.30-0.46, `hemi` 0.28-0.44, `bloom.threshold >= 1.12`, and NEVER use pure white `sheenColor` on dark cloth (match sheen tint to the fabric's own hue).
- **Zero Z-fighting (never coplanar overlapping faces):** never place two planes, cylinder caps, or border pieces on the same x/y/z (e.g. closed pot top cap + soil disc at the same y, overlapping pool coping corners, rug flush on floor). Keep >= 0.03-0.05 studs clearance, use openEnded=true on hollow pots/cups with recessed contents, butt border corners cleanly without overlap, and inspect review sheets for striped/radial texture flicker.


From "aura-zero" (2026-12-13):
- **No music bed under the whole video** (user preferred the version without music). Music only in action or horror
  moments (2 to 4 per story), well under the voice (about 12 dB); effects and ambience carry the rest. No tune
  synthesised on the PC: use a real track.

From "funny-field-fails" (2026-12-12):
- **Show what holds him, in a cutscene** (field-fails v1 -> v2): "he plants the stick, cut, the stick is behind him" read as nothing. A side-view close shot of the catch (twig hooks the jersey, it stretches, yanks him back) before the escalation fixed it. A front view hides the contact: film it from the side.

- **Brian is always in his own purple with the ES symbol**, never the real person's clothes (user on a striped shirt: "not his own outfit"). A sports version: torso kind `jersey`.
- **A growing or covering thing swallows the hero:** check on the board that he is in front of it at every frame (tree crown, sand ball, bench on top); cut to him on top rather than let the crown pass through him.

From "funny-butterfly-girl" (2026-12-12):
- **Thin instanced wings render black with ambient occlusion:** shots with a swarm use a look without `post.ao` (`CURTAIN_ROOM_SWARM`, `FLIGHT_DAY`).
- **Brian keeps his own cap and hair** (user: the clip's beanie and scarf "have nothing to do"); do not dress him as the person in the clip unless asked.

From "funny-icecream-river" (2026-12-12):
- **Slow enough to read** (user on a 17 s cut: "too fast"): the protagonist never leaves the frame at the key action (turn him to watch it), a mood change needs steps (sad, lip trembling, tears, bawl, decision: about 4 s), each beat about 2 s.
- **Voice and effects from ElevenLabs beat synthesised vowels** (scream, crying, "huh?", splash, lick): cut and place them by frame with `el()` in the project's `mix_audio.py`.
- **A hand near the lens must be one smooth mesh, not rounded boxes** (the user called the box hand ugly): use `src/engine/vfx/povHand.ts`.
- **A reaction with the creature in frame:** a same-moment cut-in with a longer lens (`startAt`, fov 28) grows the face without losing the creature below; a plain push-in lost its eyes.

From "funny-toad-flip" (2026-12-12):
- **A hero animal must be one smooth body, not stacked rounded boxes** (the user called the block version ugly). Use the distance-field mesh with vertex colours in `src/engine/vfx/toad.ts`; big glossy eyes, thick short limbs.
- **A black night background reads as empty.** Night sets need a moon, lit windows, trees and fireflies (`src/engine/sets/fenceNight.ts`).

From "mountain-lullaby" (2026-12-04, final 70.5: measured 76.3, visual 57):
- **One place and one night for too long.** 60 of 99 shots used the volcano set and 85 s were night. Keep any set to
  about a third of `story.json`'s shots and night under 45 s.
- **Night is too dark and muddy:** mean luma 86 against 101. Raise exposure and fill on the night looks
  (`lookOverrides`) and keep one cool or bright accent in frame.
- **The hill and volcano are plain:** edge density 7.6 % against 13.6 %. Dress `mound` and volcano shots with stone
  blocks, houses, fences and crowds before approving the storyboard.
- **Little changes between cuts:** frame change 2.97 against 9.62. Push in 20-25 % and give every shot over 1.5 s a
  walking crowd, a moving effect or a second gesture.
- **Caption on the chin** in close-ups (shot `81_craaawk`, frames 3521-3565): check the last frame of every close-up.

From the user's sound pack (2026-11-21):
- **Use the user's 18 labelled sounds in every video**, as `sfx/usage.md` says: pops and clicks on appearances and changes,
  whooshes on whips, risers ending on reveals (`lead` = the riser's length), `transition` on changes of place or time,
  `riser_fear` before the disaster, `money` on money. They are added to the rain, fire and crowd layers, not instead of them.

From the user's frame-by-frame review and round 3 (2026-11-21, final 75.3: measured 83.5, visual 56):
- **Faces must be alive in every shot** (the user). Nobody holds one expression: the speaker's mouth follows the words
  (`talk` on the actor), everyone blinks (automatic), expressions change on the meaningful word, eyes look at things
  (`look`). The generator adds a second expression to any actor left on one.
- **Walking and running must really travel** (the user). Give the actor `to` or `path`; attach what belongs to them
  with `follow` on the effect; move the camera with them. Keep crowds out of the walker's lane.
- **Crowds have faces and move** (the user): set `mood` to fit the beat and `walk` above 0 in street scenes.
- **Never put a table or prop between two characters and the camera side-on** (the user). Use over-the-shoulder,
  then a close-up, then a front two-shot with furniture low in the frame.
- **Day scenes need haze as well as a blue sky.** Keep fog density near 0.004 with a pale blue fog colour, and add
  bloom 0.3: a clean sky without haze reads flatter than the target.
- **Caption on the face:** in any close-up, keep the chin above 62 % of the frame height (the mop shot and Grandma's
  close-up failed). Check the last frame of each close-up.
- **Reviewer scores vary by about 4 points** between runs on similar pictures. Do not read a 2-point change as real;
  compare item by item.
- **Check a patch script saved its file.** An assertion half-way through a patch aborted before writing, and a
  20-minute render started on the old shots. Verify one changed line after every patch.

From "rain-liars" round 2 (2026-11-21, final 76.6: measured 84.1, visual 59):
- **A push-in on a close-up ends on a torso.** For close-ups use a push of 8 % at most (or a sideways drift only),
  so the last frame still holds the whole head. Check the LAST frame of each close-up, not the middle one.
- **The day act is the weak act.** `DAY_SUN` and `DAY_COOL` skies read as flat grey: give day scenes a blue sky with
  cumulus (`sky.top` bluer, `cloudCover` 0.35, brighter `cloudLight`), a warm key with visible shadows, and haze.
- **One street, one square, one kitchen is too few places for 2 minutes.** Plan at least six distinct locations and
  open each with a wide or high establishing shot; use one low angle for the threat.
- **The hero's saturated top looks pasted in at night.** Lower its saturation a step, or tint characters with the
  scene (lower hemisphere light, stronger coloured key) so they take the firelight.
- **White-outs:** cap bloom on shots with many flames (`post.bloom.strength` 0.35) and keep the lightning frame's
  exposure at 1.1.

From "rain-liars" (2026-11-20, final 74.4: measured 82.7, visual 55):
- **Too few sound effects** (the user, 2026-11-21: "very less sfx"). Hit and whoosh are not enough. Every video gets
  recorded sounds for what is on screen: fetch them with `scripts/sfx_fetch.py` and place them with `sfx` on the
  shots (rain-liars went from 17 sounds to 120: rain under every cloud, fire, pops, drips, thunder, crowd).
- **Close-ups show too much torso and crop the head.** Use camera target y 4.6-4.8 and distance 7.5-8.5 for a
  close-up, so the face sits in the upper-middle and the torso takes under half the frame.
- **Night flames blow out to white discs.** Keep `flame` size at 3 or less at night, or lower its burst and halo
  gain in `src/engine/vfx/index.ts`; add a `steam` puff above each as smoke.
- **Crowds stand in one flat row; sets are bare.** Use two or three crowd bands at different depths and at least two
  props in every shot longer than 1.5 s (kitchen and street especially).
- **Day and dusk scenes are flatly lit and skies are flat.** `DUSK_MAGENTA` needs cloud cover and a key from the
  camera side; always add the street fog override to `DAY_SUN`.
- **A resolved story ends in daylight, which flattens the arc score.** Grade the coda as late afternoon (lower
  exposure, warmer key) instead of full day.
- **A long video must be rendered with `--timeout=180000`**, and storyboards in batches of about 17 frames
  (`--frames=a-b`, then rename to three-digit numbers); frame files from short ranges get two-digit names.

Earlier:
- **Scenes are too still.** Both test videos measured a frame-to-frame change of 1.3–1.7 against the target's 9.6
  (QA category "camera", 48–49 of 100). In `story.json`: push in 15–25 % on every shot instead of 8–15 %; use more
  whip-ins on new subjects; put a crowd, a moving effect (embers, flames, fireballs, rain) or a second gesture in
  every shot longer than 1.5 s.
- **Frames are too empty.** Edge density 6–9 % against the target's 13.6 % (category "detail", 50–56). Stage shots with
  crowds, props and textured walls behind the subject; avoid framings that are mostly plain ground or sky.
- **Night shots run too warm.** Warmth in the last third was 2.8–3.0 times the first third; the target's is 1.7
  (category "arc", 51–66). For night shots add `lookOverrides` with a less saturated key light
  (`"color": "#ffd8c0"`) or a lower `post.grade.gain` red, and check the storyboard's colour score.
- **Cut more often.** By this tool's detector the target has 40 cuts per minute and a mean shot of 1.46 s. One shot
  per sentence is the minimum; add cuts on clause starts and punchline words.
- **Pauses.** The stand-in voice left a median pause of 0.56–0.58 s; the target's is 0.36 s. Ask the narrator to keep
  the gaps between sentences short.

## Built in

- **The GPU can drop frames in a long render** (mountain-lullaby: a flash, black frames and a dark character, while
  single renders of those frames were clean). Run `scripts/glitch_check.py` on every finished video and re-render the
  part it points to.
- **Long renders on 8 GB:** `scripts/render_parts.py` renders in resumable parts with its own temp folder, and
  `scripts/verify_final.py` now reads one frame at a time.

- **Frogs, dogs, rolling rocks and a rocky hill** (mountain-lullaby, 2026-12-03): effects `critters` (`kind` frog or dog),
  `rocks` and `mound` (with stone `ramps`) in `src/engine/vfx/index.ts`. Actors take `y` and `scale`, path points take `y`,
  and crowds have a `choir` palette. Examples: `projects/mountain-lullaby/make_story.py`. Keep frogs back from the
  lens and give dogs `appear` 0.
- **Singing on screen** (mountain-lullaby): glowing note shapes built from `props`, pale gold for a good voice and
  green for a croak, with rising `embers` in the same colour (`notes()` and `motes()` in that generator).

- **Scenes are too still / frames too empty** (first two tests): push-ins of 15-25 %, crowds and effects in every shot. Camera rose from 48 to 78 and detail from 50-56 to 75 on rain-liars. Now the default in the story helpers (`projects/rain-liars/make_story.py`).
- **Pauses too long:** `scripts/tighten_pauses.py` shortens them in the recording.

- **Refine in rounds, with a sheet, before the render** (funny-remix pilot, 2026-12-08). A set built in one pass was "muito pobre"; two review-sheet rounds (8 views, ask "good or refine?") made the video "MUITO melhor". Applies to every new or changed character, set, object and effect: `references/refinement-loop.md` in both skills. Never mark an item done yourself.
- **Fire is the weak effect** (`flame` too thin, `fireColumn` reads as a glow): build real flames and show an effect sheet before a key shot depends on it.
- **Render fire shots with `--concurrency 1`** on the 1 GB card.

## Baby and fish remix (2026-12-12)
- **The detailed avatar draws mouths in `src/engine/avatar/detailed/face.ts`**, not only in `faces.ts`: a new mouth added to one file only renders as no mouth on Brian.
- **A creature behind a tube or wall:** stage face-to-face shots by moving it out of the opening, not by moving the camera to the front (that shows the baby's back).
- **Held object in a medium shot:** hold it at waist height (`holdFish`), or it covers the holder's face.

## Swing ride remix (2026-12-12): first video with riding/attached actors
- **Riding and upside-down actors:** use `attach` (actor, camera, effect) on anchors of a ride effect (`swingRide`: `rig`, `seatN`); keys are in the anchor's frame. Example: `projects/funny-swing-ride/make_final.py`.
- **A tilting seat moves its rider:** `heroFlare` 0.12 pushed the hero seat 1.6 studs sideways and off-centre; keep it at 0.02.
- **Speed reads with the camera on the ride** (`camera.attach: "rig"`) plus explicit `motionBlur` ranges: characters stay sharp, the world smears. A world camera with blur made thin seats and chains vanish.
- **Check what hangs between camera and hero:** a neighbouring seat (`skip`) or Brian's trailing feet blocked three shots.
- **The `scream` face reads as a grin** in close-ups; use `surprised` or `hollowShock`.

## Car walk remix (2026-12-12): sitting actors that drive
- **A clip that opens a shot blends in over 6 frames from standing:** start held poses at `at: -10` (a shot began with Brian on his feet).
- **A new gesture replaces head and chest:** a head turn that must survive needs a clip with `over: true` (`lookCam`).
- **Sitting on the ground:** hipPitch 90 and rootY -1.9. Keep wheel arms below shoulder pitch 60 or the hands cover the face from the side.
- **Flying or flipping actors:** `attach` to the `worldAnchor` effect; swap outfits by sending the old actor to y = -300.
- **A 4:5 clip with action on both edges:** fit the width and fill top and bottom with a blurred copy (`projects/funny-car-walk/clip_916.mp4`).
- 2026-12-12 sushi-cat: camera easing has no "easeInOutCubic" (use easeInOutSine); the board did not catch it because it renders single frames with `startAt`, check easing names before the full render.

## Basketball push remix (2026-12-12): first big character
- **A second body type** is `build: "big"` (avatar/detailed/big.ts): jersey painted round a ring mesh, thick legs, arms widened per mesh. Keeps every clip working.
- **Short hair read as pebbles** with many small blades; large tapered `lock`s swept one way passed (style `crop`), with a headband.
- **Overhead shots behind a hanging character hide the action** under his arm and cap: use a low side angle, hero high in the portrait frame, threat below.
- Effects `hoop` (moving net: `bulge`, `swish`, `shake`) and `basketball`; set `gym`.

## Backyard fails (2026-12-12): two real clips in one Short, house that lifts off
- **An escalation needs a visible cause.** A hammock that starts spinning by itself was rejected; a gust first (trees bending, pergola bulbs swinging, leaves, a flying towel, wind sound) passed. Effect `windGust`, `setParams.wind` on set `backyard`.
- **Held things follow the hands:** `handOf` + `hands` ("both" | "L" | "R") on an effect; `reel.ts` passes the hand points in `userData.hands`. A fixed point next to the hand was rejected.
- **Two-handed grip:** shoulderRoll -30, armTwist 90, elbow 66 to 80 brings the fists together (they were 2.6 studs apart without it).
- **Two clips:** real A + Roblox A + real B + Roblox B, 23 s, approved. Own `assemble.sh` in the project (`remix_assemble.sh` handles one pair).

## Ball through the roof (2026-12-12): kick, lamp, two floors, roof, sky
- Effects `soccerBall` (`contacts` on a foot, `holdFrom` in a hand, `twinkle`), `bowlLamp`, `headShard`, `armchair` (anchor `seat`), `teacup`, `birds`, `punchCloud`, `shockRing`, `splinters`; sets `hall`, `upstairs`, `rooftop`; `footOf` / `headOf` on effects; clips `keepUps`, `skyKick`, `skyVolley`, `coverHead`, `proudUp`, `chairSip`, `chairBall`.
- The user asked for more realism in the house: corner shading, relief and everyday details are now the default for a new room.

## Beetle and bike (2026-12-12): balance bike, jewel beetle, side of a house
- Effects `balanceBike` (`wheelie`, `shake`, `rings`), `beetle` (`grip`, `tap`, `lidL` wink, `feelers`), `bikeDust`; set `houseSidewalk`; look `PATIO_DAY`; prop `lemonade`; clips `squat*`, `lawnSit`, `lawnLower`, `lawnWatch`.
- The detailed avatar now has knees (channel `knee`, 0 = straight, so older poses are unchanged by construction).
- Open weak points: Brian's head is cut at the top during the climb; the take-off dust hardly shows.

- **One fully black frame at the start of a splash (2026-12-12, funny-milk-bag):** a mesh scaled to zero on one axis only (the tongue with length 0 at t = 0) has broken normals, and the bloom spreads them over the whole frame. Hide it while t <= 0, or keep a tiny minimum scale. `glitch_check.py` reports it as a "black patch"; look at that exact frame.

- **funny-milk-bag v1 was rejected as rushed (2026-12-13):** give each beat about 2 to 3.5 s, show every change of place on screen (the milk rises and he hops onto the table in one take), never let a prop appear from nowhere (someone brings it), and for food show it all: dip, lift wet, bite, chunk gone, chew. A tiny prop-playing moment (the trumpet) looked bad; cut what does not read.
- **A spoken line that starts with a laugh lands late:** find the word onset (`ffmpeg -lavfi showspectrumpic`), trim there, and put the mouth `talk` ranges on the same frames.
- **Sound from the same frames as the picture:** the generator writes `events.json`; the mix reads it (projects/funny-milk-bag).
- **One-shot clips need `at: -10`** (with their keys 10 frames later); at 0 the first frame still shows the rest pose (standing).

## First long dialogue story (aura zero, 2026-12-13)
- Drive the timeline from the voice lines (projects/aura-zero/make.py): shot lengths, mouth movement and captions then stay in step when a line or a beat changes.
- Character redesigns: keep a known character's look (cap, hair); when asked for better hair, offer the simple version beside the fancy one.
- Bring the final soundtrack to about -14 LUFS (mix.py ends with volume + limiter); a plain mix came out near -20.
- ElevenLabs bills the direction tags too: count them in the estimate (told 630, cost 1,093).
- Glows and stars that write depth leave dark patches on labels (ambient occlusion): make them transparent with depthWrite off.
- A pop-up text tied to a head leaves the frame when the camera pans: place it at a fixed point.
- A light behind the characters (sunset) darkens every face: keep the key light in front.
- On this PC the long video renders in about 7 minutes (3,816 frames), far faster than the old estimate: re-render freely.

## Aura zero v2: actions a child can follow (2026-12-13)
- The user did not understand the fall before "take my hand": `sitLookUp` moves only the upper body, so he stayed standing. For the floor use `sitFloor` / `slipFall` (hips + rootY); check every action on frames of the video, not only one still per shot.
- Every action needs its cause on screen (who throws the tray, what he slips on, why the kid needs the cookie, the table standing until the zero hits it).
- The user disliked the synthesised music: ask for a track, or deliver a copy without music (`python mix.py --no-music`).
- The system ffmpeg (9.1) hangs encoding AAC from audio with long digital silence: use imageio_ffmpeg's binary. `np.convolve` on a whole soundtrack takes minutes: use a cumulative sum.

## Stuck basketball court remix (2026-12-14): nightCourt, outdoorHoop, slipper, ElevenLabs OAuth
- Volumetric light cones with flat `MeshBasicMaterial` leave sharp geometric edges: use a Fresnel + vertical-fade `ShaderMaterial` (`sets/nightCourt.ts`).
- High-contrast white lines/nets under night floodlights bloom into neon if `bloom.threshold` is below `1.0`: use `threshold: 1.05`, `strength: 0.22` (`COURT_NIGHT`).
- Turn `motionBlur: "off"` on fast throwing/crane shots (`s3`–`s6`) so fast props and flying characters read razor-sharp.
- ElevenLabs `eleven_v4` word timestamps (`media[0].words`) give exact `ofs` trim points so `[gasps] OW!` lands dead-on the impact frame; 5 items (3 lines + 2 SFX) cost only 46 credits total with the 50% MCP discount.

## Chocolate cereal pool remix (2026-12-14): chocoLiving, backyardPool, chocoPool VFX
- In `lookOverrides`, passing a partial `post` object replaces the entire `post` config and drops `post.grade`: define dedicated looks in `src/engine/looks/index.ts` (`CHOCO_LIVING`, `CHOCO_POOL`) with `bloom.threshold: 1.08` so bright milk never clips to neon.
- Keep `headPitch` near `1–4` deg (not `18`) with bright open expressions (`confident`/`bigHappy`) in close seated shots, or Brian's bangs cover the upper half of his eyes and make his face look squinted.
- For pouring liquid into a held container (`milkPitcher` → `chocoBag`), check a full-res still to ensure the pour stream starts cleanly at the spout and terminates inside the open rim — never beside or poking below the container.
- Filling a pool with milk & cereal reads much more clearly when the pool starts EMPTY (dry mosaic tiles, balls falling onto the floor) and the milk level rises from the bottom (`levelKeys: 0 → 1`) as the giant pitcher dumps, floating the balls up to the brim.


## Parkour wall delivery remix (2026-12-15): first full Empire Cinema Funny Remix (`CINEMA_DAY` + `parkourAlley`)
- **Horizontal wall-running with zero yaw snaps:** attach the actor to `worldAnchor` with `a.yaw = 0` and `pivot.rot = [rx, 0, 90]`. Because `pivot.rotation.order = "YXZ"`, `Rz(90)` plants feet flat on `+X` walls with body along `-X`, and `Rx(rx)` cleanly spins facing around the body axis (`rx = -90` straight up `+Y`, `rx = -48..-78` facing up/outward toward high cameras) while feet stay glued to the wall.
- **`torsoPitch` leans from the feet (`y = 0`), not the waist:** an actor standing right behind a window sill (`x = 6.35`) with `torsoPitch: 14°` pushed knees `0.24` studs outside the `x = 5.6` exterior wall. Keeping window actors `0.8+` studs inside (`x = 6.85`) eliminates all knee-through-wall clipping.
- **Preserving accent colors under `cinemaAvatar: true`:** `cinemaEnhanceAvatar` upgrades `MeshStandardMaterial` meshes with `roughness >= 0.7` to a purple-tinted sheen; using `MeshPhysicalMaterial` with `roughness < 0.65` (e.g. `0.52` satin nylon on `deliveryPack`, `0.22` metallic/clearcoat on police badge & whistle) keeps non-purple accessories crisp and vivid.
- **Reusable meme audio pack saved permanently in `sfx/meme_*.wav` (11 clips, 0 ElevenLabs credits)** and timed directly from `events.json`.

## Mouse & ceiling fan remix (2026-12-15): permanent cast member Maya + Pixar SDF mouse + 360° fan spin (`CINEMA_LIVING` + `mouseLiving`)
- **New permanent recurring character `maya` (Brian's girlfriend)** saved in `data/cast.json`: detailed model, smooth crown-filled wavy `long` hair (`detailed/hair.ts`), sculpted Empire purple/gold satin headband + side ribbon bow (`accessories.hairBow`), rose-coral hoodie with subtle embroidered circular `ES` chest crest (`hoodie.letters`), indigo denim jeans & rose/gold sneakers.
- **SDF hero animals (`meshSdf` signature):** `meshSdf(sdf, colorAt, minP3, maxP3, step)` — passing bounds before `colorAt` yields an empty invisible mesh. With proper `smin` + `furGrain` + glossy eyes/lids + tucked paws + Swiss cheese wedge (`cartoonMouse`), Pixar-grade cute animals render cleanly at full `CINEMA_LIVING` speed.
- **360° spinning ceiling-fan close-ups (`ceilingFan` `blade` anchor + `mouseLiving` 4-wall interior):** enclosing all 4 walls (including a rear media console + glowing floor lamp) gives real bright-to-dark lighting sweeps across Brian's face as `camera.attach: "blade"` orbits 360°.
- **`userData.hands` is `THREE.Vector3[]`:** when a prop uses `handOf` + `hands: "both"` (`cinemaMop`), average `h[0]` and `h[1]` and combine with `shoulderRoll: -28`, `armTwist: 86`, `elbow: 74` so both fists grip the pole cleanly with zero floating.

## 3D painted sidewalk hole remix (2026-12-15): `londonStreet` PBR set + `makeFlagstonePbr` + `paintHole` VFX (`CINEMA_DAY` + `CINEMA_NIGHT`)
- **NEVER call `pow(1.0 - abs(dot(vNorm, vView)), p)` unclamped in GLSL under ANGLE/bloom:** when `dot(vNorm, vView)` slightly exceeds `1.0` due to interpolation/precision, `1.0 - ndv` becomes negative, `pow(neg, 2.2)` produces `NaN`, and `UnrealBloomPass` spreads that single NaN pixel into a huge pure-black rectangle covering half the frame (caught by `glitch_check.py` on frames 142 & 152 of `s3_respawn_pad`). Always clamp first: `float ndv = clamp(abs(dot(normalize(vNorm), normalize(vView))), 0.0, 1.0); pow(max(0.0001, 1.0 - ndv), p);`.
- **Real physical floor cutouts eliminate Z-fighting completely:** building the London sidewalk around the 3D staircase pit from 4 non-overlapping edge-butted stone slabs (`londonStreet.ts`) lets actors fall straight through `y = 0` to `y = -60` with zero overlapping planes.
- **Verify speech onset before placing `sfx/voz/` clips:** `brian_uh_oh.wav` has `0.52 s` of leading silence; trimming with `ofs=0.50` kept the gravity-freeze punchline dead-on frame, and listening to the final WAV caught a stray voice overlap on a clipped viral boing before rendering.

## Skeleton backflip airport remix (2026-12-15): `airportTerminal`, `cartoonSkeleton`, `skeletonKiosk`, `rollingSuitcase`, `squashKeys` (`CINEMA_INDOOR`)
- **Always pass `"captions": []` in `sheet.json`, `board.json`, and `final.json`** (otherwise Remotion renders the default `"sample"` text watermark across every tile).
- **Front-wall camera clearance in 360° interiors:** keep opposite concourse walls at `z >= +16.4` when wide action shots (backflips, step-outs) place cameras at `z = 11–12.6`, preventing accidental wall occlusion on wide angles.
- **Actor boneless pancake flatten (`squashKeys` in `shots.ts` + `reel.ts`):** `av.root.scale.set(s*(1+0.24*sq), s*max(0.25, 1-0.54*sq), s*(1+0.22*sq))` paired with `hipPitch: 88`, `shoulderRoll: 76`, `rootY: -1.78` gives hilarious boneless jelly splat while keeping Brian's face, ES cap, and varsity jacket 100% readable.
- **Audition `roblox_audio.wav` before rendering** (`read_file` on WAV): caught shifted timestamps in `source_clip.webm` (`"Spooky Scary Skeletons"` at `5.0–7.2 s`, guitar riff at `10.0–11.3 s`, `"Bye!"` at `11.45–12.0 s`, boneless boing at `12.25–13.05 s`) so every beat & ElevenLabs line (41.5 credits) landed frame-exact.

## Egg catch football remix (2026-12-15): permanent cast `marcus` (#10) & `erik` (#9) + `eggKitchen` (`CINEMA_LIVING`)
- **Two new permanent recurring football characters saved in `data/cast.json`:** `marcus` (#10 royal-blue `"soccer"` jersey, sleek `fade` hair, blue shorts & white/blue tall soccer socks) and `erik` (#9 sky-blue `"soccer"` jersey, combed-back blonde `manBun`, white shorts & sky-blue tall soccer socks). Added `"soccer"` torso kind (straight pro baseline jersey numbers + embroidered crest + athletic polyester PBR), `fade` and `manBun` hairstyles in `detailed/hair.ts`, and `socks`/`sockStripe` on shorts in `detailed/body.ts`.
- **Camera `shake.decay` is a per-frame multiplier `< 1.0` (`Math.pow(sh.decay, n)` in `camera/eval.ts`):** setting `decay > 1` (e.g. `2.4`) exponentially amplifies shake off-screen; always use `decay` in `0.70–0.85` (e.g. `0.76`) and confirm zero blips with `glitch_check.py`.
- **Hiding an actor stuck horizontally inside a cabinet/island:** a detailed avatar's shoulder-to-shoulder width with `RIG.armRoll` is ~2.8 studs; deepen the island cabinet to `3.0` studs (`z = -1.75..+1.25`) and stretch arms forward with inward `shoulderRoll: -24` so nothing ever pokes through the front facade.
- **Avoid dark backface ribbons on light/blonde hair (`manBun`):** build combed-back crown strands with smooth solid tubes + textured dome rather than `DoubleSide` thin ribbons (`lockThrough`) at the forehead hairline.

## Grandpa fjord ramp remix v2 (2026-12-15): semi-realistic `fjordWater` Fresnel shader + continuous wet oak `fjordRamp` + zero-clipping back-slide (`CINEMA_DAY`)
- **Zero-clipping curved-ramp back-slide math (`R = 22`):** lying tangent (`rot_offset = 86°`) on a concave upward-curving ramp pushes the head/back `L²/(2R) = 0.57` studs *underneath* the planks. Aligning `rot_offset = 74°` (parallel to the chord angle `90° - atan(L/R)`) with `normal_lift = 0.86` and 14+ dense arc keys keeps feet, purple jacket, and cap gliding 100% cleanly on top of the curved wood with zero penetration!
- **Semi-realistic water & wood beat flat Roblox shaders (`fjordWater`, `makeWetRampWoodPbr`, `cinemaSplash`):** replacing Voronoi cyan rings with an anisotropic horizontal-wave Schlick Fresnel shader (`fjordWater`) + continuous longitudinal weathered oak geometry (`clearcoat: 0.44`, bolt rows, wet streaks) + smooth-shaded moody spruce/granite mountains + multi-scale misty `cinemaSplash` jumped visual quality to Pixar/Blender level while rendering *faster* (1m54s for 528 frames!).
- **Guard scaffolding cross-ties against curved surfaces:** only spawn horizontal cross-beams when `cy < topY - 1.35` so no truss bar ever pokes through the front of a curved ramp.
- **Cartoon treadmill slip-in-place (`rampSlipInPlace`):** adding a 0.4–0.6 s frantic leg-spinning wobble on the grease right before wiping out elevates physical comedy massively.


## Speed's Giant SIUUU Foam Cup (`speed_foam_cups`, 2026-12-17 — Empire Cinema 2.5 Blender 5.2 Cycles OptiX)
- **Zero-clipping blocky hand grip on top-handle Sculta tools (`prop_leaf_blower`):** locking `cc.get_hand_world_pos(char, "L")` directly to the handle center (`Z=0.325`) causes Roblox's thick chunky hand block (`~0.16 m`) to clip through the handle into the tool body beneath. Offset the anchor by `+half_hand_thickness` along the handle normal (`local Z = 0.385` at `scale = 0.92`) and swing `shoulder_L` outward (`+34° Y`, `-132° X`) so the palm rests cleanly on top of the grip while keeping the face 100% unobstructed and the barrel clearly above the target.
- **Parented child coordinates in Blender:** when parenting foam puffs to `foam_dome` (already at `Z = dome_z`), always place children in **local coordinates (`Z ≈ 0`)** — passing world `dome_z` doubles the Z offset and makes puffs float overhead!
- **Bulletproof chunked Cycles OptiX rendering on shared RTX 4060:** skip existing valid PNGs (`> 50 KB`), enable `use_motion_blur = True` ONLY on high-speed action shots (`S6`), keep chunks to `~60–65` frames with 1–2 automatic retries (`Start-Sleep 8`) so VRAM flushes cleanly and renders survive sibling GPU load or server restarts with zero lost frames.
