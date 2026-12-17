---
name: empire-studios-story-video
description: Empire Studios' production pipeline for narrated, captioned story shorts and long videos starring Brian and the studio's canonical blocky Roblox-style characters inside PHOTOREALISTIC Blender 5.2 (Cycles OptiX / EEVEE Raytracing) worlds with Poly Haven 2K HDRIs, 2K PBR textures, and real 3D photogrammetric trees/foliage (Empire Cinema 2.0 — reference: 032 - Never Laugh At The Baby Cow; no AI video generators, NEVER flat Three.js blocks). Runs in approved stages - titles, script, voice-over, character sheets, beat table and Blender Look Board, render, then quality review. Also creates new Empire Studios characters from a reference image. Use this whenever the user wants title ideas, a script, character sheets, a storyboard or a finished MP4 for a blocky-avatar or Roblox-style story video, a new character for the Empire Studios cast, says "make a video", "next video", "new titles" in this studio, uploads a voice-over for one, or asks for a quality check or score of a rendered video, even if they don't name the style.
---

# Empire Studios story video — production pipeline

> **Status (2026-12-08): UNDER CONSTRUCTION, NOT FULLY TESTED.** Updated with the refinement loop, the full cast and the new catalogue, but no story has yet been produced with the new cast, hair v3, new torsos and the loop. Tell the user this at the start of a story, expect faults, and record each one in `lab/lessons.md`. For clip remixes use `empire-studios-funny-remix`, which is ready.

Makes a portrait story short in a specific, measured style: rigid block characters with flat drawn faces, a textured hazy 3D town, one white word on screen at a time, a new shot on almost every sentence, and a story built on the measured shape of the user's 10 sample scripts. A code engine renders everything; you author **data files**, not code.

Make **original** stories, characters and worlds in this style. Never re-create the target video's or the samples' story, characters or designs.

> **Sister skill:** short vertical remixes of real viral clips (real clip, then our Roblox version with one escalation) are made with `empire-studios-funny-remix`. It shares this studio and this `template/` (the hibachi set, `fireColumn`, `ceilingBurst`, the `bottle` prop and the `bib` accessory were added for it).

## Empire Studios
This copy of the pipeline belongs to **Empire Studios** (purple and gold, an "ES" monogram with a crown). The method is unchanged; the identity is the studio's own:
- **Brian is the star.** He is the narrator and main character of every story unless the user says otherwise: the "I" of the script is Brian on screen. His name need not be spoken (the samples often leave the narrator unnamed); if it is, list "Brian" under `names`.
- **Brian's definition is fixed.** Copy his entry from `data/cast.json` into every project's `cast.json` exactly as it is. Never recolour or restyle him for a story. His design and the reference image are in `references/characters.md`.
- **Purple is reserved for Brian.** No other character, crowd or prop wears purple (the crowd palettes have none). Gold may appear elsewhere in small amounts.
- **The studio's cast grows over time.** When the user gives an image for a new character, follow `references/characters.md` ("Adding a character from an image"): build them, show the turnaround sheets, and after approval add them to the studio's `data/cast.json`.
- **Channel:** YouTube Shorts in English, for a global audience. Scripts, titles and captions are in English.

## The studio
One persistent working folder holds the engine, every video's project and the lessons learned. Find it before anything else:
- If the user has a studio (a folder with `lab/lessons.md` and `projects/`), use it. **Never copy the template over an existing studio**: it holds tuned presets and lessons.
- **The studio is also a private GitHub repository: `https://github.com/ramayern8n/empire-studio`** (branch `main`, created 8 December 2026). On another PC, if there is no studio folder, `git clone` it (the user logs in to GitHub themselves; the repository holds code, cast, sets, projects, lessons and `sfx/`, not `node_modules`, `out/` or `.venv`), then run the first-time setup in `references/troubleshooting.md` (`npm install`, Python venv). To work: `git pull` first; after a session, commit and `git push` (ask the user before pushing). The `template/` folder stays as a fallback until the user decides to drop it.
- If not, create one: copy `template/` to a folder the user names (default `empire-studio` in the working directory), then run the setup in `references/troubleshooting.md` ("First-time setup").
- If the studio was made with an older version of this skill (its `data/cast.json` has no `brian`, or `src/engine/avatar/hair.ts` has no `backwardsCap`, or there is no `src/engine/avatar/detailed/` folder or `src/engine/anim/acting.ts`), copy these files from `template/` over the studio's own, and nothing else: `src/schema/cast.ts`, `src/engine/avatar/hair.ts`, `outfits.ts`, `faces.ts`, `build.ts`, `crowd.ts`, the `detailed/` folder (including `hair.ts`, `torsos.ts` and `accessories.ts`), `src/engine/anim/clips.ts`, `acting.ts`, `src/engine/programs/sheets.ts`, `reel.ts`, `src/Root.tsx`, `scripts/sheet-props.ts`, `acting_preview.py` (compare first and keep any change the studio made itself); then add or replace only the `brian` entry in `data/cast.json`.

Commands below are written for Windows (`.venv/Scripts/python`). On macOS and Linux use `.venv/bin/python` instead.

- If the studio has no `scripts/render_parts.py`, it predates the first full production. Offer to copy from `template/` these files and nothing else: `src/engine/avatar/crowd.ts`, `src/engine/programs/reel.ts`, `src/engine/vfx/index.ts`, `src/schema/shots.ts`, `scripts/build-video.ts`, `render_parts.py`, `glitch_check.py`, `verify_final.py`, and the sounds in `sfx/` it lacks. Compare first: keep any change the studio made itself, and merge `lab/lessons.md` by hand.

## Working with this user
Learned while making the first full video (December 2026).
- They write in Brazilian Portuguese: reply in Portuguese, in plain words. Scripts, titles and captions stay in English.
- They watch their plan usage. Keep replies short, avoid needless tool calls, and suggest a new conversation for each video (the first one, including setup and engine work, took an estimated 40 to 45 % of a Pro weekly limit).
- Ask before downloading anything. Wait for their word before rendering.
- Their computer is old (i7-2600, GeForce GTS 450, 8 GB): about 1.5 to 2.3 seconds per frame on a long story, so a 2.5 minute video takes 2 hours or more. They may need to switch it off: always render long videos in parts, keep the machine awake while rendering, and give honest time estimates from the parts already finished.
- Keep free space on `C:` in mind (it had under 4 GB).
- After the first video they said it was a good start with much to improve: raise sets, characters and expressions (see `lab/reports/`).

- **Quality comes from refinement rounds, not from one pass** (learned 2026-12-08 on the funny-remix pilot: the first version was "very good for a first version" but the set was "muito pobre"; two sheet rounds made it "MUITO melhor"). Every new or changed character, set, hero object or effect goes through `references/refinement-loop.md`: build with the detail checklist, render a review sheet of the item alone, look at it yourself, show it, ask "good, or refine?", repeat until the user says good (2 to 4 rounds). Never mark an item finished yourself.
- **Search before you build:** `npx tsx scripts/registry.ts search <word>` finds existing characters, sets, effects, clips and objects (and their aliases); add new items to `data/registry_items.json`, then `npx tsx scripts/registry.ts gen`.
- **Log each stage in `docs/cost_log.md`:** wall time, rounds, and the 5-hour and weekly plan percent before and after (`get_usage`). Their weekly plan is the real limit.
- Their GPU is a 1 GB card: render with `render_parts.py --concurrency 1` when a shot has fire or many particles (Chrome runs out of memory at 2).

At the start of every session in the studio, read `lab/lessons.md` and `docs/empire-cinema-graphics.md` (`references/cinema-graphics.md`). They override the defaults in this skill where they differ.

## Empire Cinema 2.0 Graphics Standard — BLENDER 5.2 PHOTOREALISTIC WORLDS (MANDATORY on EVERY new story, Historinha, and Long Video!)
Visual quality is Empire Studios' #1 competitive edge — **exact visual benchmark: `Videos finais/Shorts/032 - Never Laugh At The Baby Cow.mp4`**:
- **Engine:** ALWAYS build and render new videos in **`empire-studio-blender/` (Blender 5.2 + RTX 4060)**: `CYCLES` OptiX (`24–48 spp` + `OPENIMAGEDENOISE`) for Shorts/hero shots, `BLENDER_EEVEE` Raytracing (`taa_render_samples >= 32`) for longer Historinhas and Long Videos, ALWAYS `AgX - Punchy` + real optical Depth of Field (`f/2.8–f/5.6`). **NEVER** start a new video in the legacy Three.js/Remotion renderer unless explicitly requested by the user!
- **Canonical Roblox Cast ONLY (`empire-studio-blender/scripts/canonical_cast.py`):** ALWAYS import Brian & cast via `cc.load_canonical_character(...)` from `empire-studio-blender/cast/glb/*.glb` (exported from `empire-studio/data/cast.json` via `npx tsx scripts/export_cast_glb.ts`), preserving blocky hands, canonical outfits, backwards `ES` cap, and 26 official expressions (`cast/faces_canonical/`).
- **Photorealistic Worlds, Textures, Trees & Vegetation (NEVER flat blocks or fake cartoon trees!):**
  - **Real 2K Sky HDRIs (CC0 Poly Haven)** in `empire-studio-blender/assets/hdris/`.
  - **Real 2K PBR Textures (CC0 Poly Haven — Diffuse + Normal + Roughness + AO + Displacement)** in `empire-studio-blender/assets/textures/` for every major surface (pavement, brick, stone, wood, asphalt, plaster, grass). Download missing CC0 assets via `empire-studio-blender/scripts/download_polyhaven.py`.
  - **Real 3D Photogrammetric Trees, Bushes & Grass (CC0 Poly Haven):** ALWAYS use real foliage models (`jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01/02`, `fern_02`, `potted_plant_01`) with 3 depth layers (foreground, detailed midground, distant realistic treeline/skyline with optical bokeh) and real laced sun shadows.
- **Full guide (MANDATORY):** ALWAYS read **`ESTADO-ATUAL-PROJETOS.md`** (in the studio workspace root — live inventory of all completed & active videos, `player2_ep1/` scripts, `.blend` sets, 9 core cast + 11 extras + 19 viral cameos `cast/viral/`, 99 Nights creatures & pets, 13+ Sculta props, approved voices, and latest **v4 scripts**) AND `empire-studio/docs/empire-cinema-master-playbook.md` (the definitive cross-AI Cinema 2.5 playbook covering **tool decision matrix [Sculta vs Blender vs Poly Haven]**, **70–80% weekly quota optimization**, **live hair physics `cc.enable_hair_motion()`**, **Blender 5.2 Compositor `ed.setup_cinema_compositor()` [Fog Glow Bloom + Chromatic Glitch + Motion Blur]**, **3-stage expression-locked lip-sync `_talkE/_talkA/_blink`**, **emissive eye masks `_emit.png` + eye flames**, **extreme camera angles & impact frames**, **minimalist `[ ]` HUDs & 3D code cylinders**, **11 reusable canonical extras `cast/extras/*.glb`**, **RTX 4060 `OPTIX` denoiser vs EEVEE Raytracing**, and **stereo inside-the-head thought audio**), plus `empire-studio/docs/empire-cinema-v2-blender.md` and `C:\Users\Administrador\.agents\blender-hub\SHARED_WORKFLOW.md`. Keep Three.js/Remotion only for exporting `.glb` cast files or overlaying captions/HUD after Blender rendering.

## The pipeline
Nine stages. **Stop at every gate marked ✋ and wait for the user's approval.** Do not run ahead: each later stage depends on what was approved. If the user changes something after a gate, redo the stages after it.

| # | Stage | You produce | Gate |
|---|---|---|---|
| 1 | Titles | 10 titles with premises | ✋ user picks one |
| 2 | Script | the script, checked against the samples | ✋ approve |
| 3 | Voice-over | a checked recording | ✋ approve |
| 4 | Characters | cast and character sheets, compared with the target | ✋ approve |
| 5 | Beats and storyboard | beat table and storyboard, compared with the target | ✋ approve |
| 6 | Project file | the render-ready project | ✋ user says "render" |
| 7 | Render | the MP4 | — |
| 8 | Quality review | score and report | — |
| 9 | Learn | lessons for the next video | — |

### 1. Titles ✋
Read `references/title-script-style.md` (the analysis of the user's 10 sample videos) and `references/titles-and-scripts.md`. Offer 10 numbered titles in the measured title shapes, each with its one-line world, the narrator's trait and the sets it would use. None may reuse a sample's world, power or names. Wait for the choice.

### 2. Script ✋
Create the project by copying `projects/example/`. Plan the 12 story parts and every plant and pay-off, then write the script to the sample length (world story 370 to 435 words, about 2 minutes, unless the user asks for another length) into `projects/<name>/script.txt`. Run `.venv/Scripts/python scripts/script_check.py projects/<name>/script.txt` and fix every `CHECK` line: it compares the draft with the samples' numbers and structure and fails on any five-word run copied from them. Show the script, the checker's table and one line on what makes the story new.

### 3. Voice-over ✋
Ask the user to record the approved script and give you the file. Save it as `projects/<name>/audio/narration.wav`, then:
```
.venv/Scripts/python scripts/align.py projects/<name>/audio/narration.wav projects/<name>/script.txt projects/<name>/words.json
.venv/Scripts/python scripts/voice_check.py projects/<name>/audio/narration.wav projects/<name>/words.json
```
Report the result in plain words: pace against the 188 words per minute target, pauses, any words the aligner could not hear, clipping or noise. The user decides whether to re-record.

**Or Brian's fixed voice (ElevenLabs).** The user allows it. Offer it with the credit estimate (about 0.5 to 1 credit per character, so a 400-word script is roughly 1,100 to 2,200 credits) and use it only after a yes, following the studio's `docs/audio-elevenlabs.md`: voice from `data/voices.json` with `approved` true, one take. Never use any other synthetic voice in place of the user's recording.

- **Pauses too long** (median well over 0.36 s) is the usual fault of generated voices. Offer to shorten them: keep the original, run `scripts/tighten_pauses.py <in.wav> words.json <out.wav>` (it removes only silence), run `align.py` and `voice_check.py` again, and send the new file for the user to hear before approval.
- **If the user asks for a voice description** to design a similar voice in a text-to-speech service, read `references/voice.md`. Do not generate the voice yourself unless asked; it costs the user credits.

### 4. Characters ✋
Re-read the approved script and list every character and crowd it needs, with what each must show (who is the narrator, who belongs to which side, who appears at night). Brian plays the narrator. Use the studio's own characters from `data/cast.json` first (`references/characters.md`); invent a one-off character only for a part none of them fits, and never in purple. Write `projects/<name>/cast.json` (options in `references/catalogue.md`), then render the sheets:
```
npx tsx scripts/sheet-props.ts projects/<name> sheet.cast
npx remotion still src/index.ts CastSheet out/<name>_cast.png --props=projects/<name>/sheet.json --gl=angle
npx tsx scripts/sheet-props.ts projects/<name> sheet.faces
npx remotion still src/index.ts FaceSheet out/<name>_faces.png --props=projects/<name>/sheet.json --gl=angle
```
For a close look at one character (front, side, back, other side), render the turnaround; add `head` for heads only and `night` for night light:
```
npx tsx scripts/sheet-props.ts projects/<name> sheet.turn character=<key>
npx remotion still src/index.ts TurnSheet out/<name>_<key>_turn.png --props=projects/<name>/sheet.json --gl=angle
```
The cast sheet shows about five characters in a row; with more, write two `sheet.json` files (main cast, supporting cast) and render two sheets, or the back row is hidden. Before showing them, compare them with the target's characters using the checklist in `references/qa-and-learning.md` (section 1) and fix what fails: in particular, no character may wear the target hero's outfit (red jacket, white sleeves, brown trousers), and no two characters may share a colour once the warm night light is on them (yellow turns orange). Show the user the sheets with one line per character. **This is a refinement loop, not a single showing** (`references/refinement-loop.md`): list what you still see as weak, ask "good, or refine?", and repeat until the user says good. Characters that were never refined (Nana, the baker, the guard) need their own round before a story relies on their faces.

Run `npx tsx scripts/registry.ts search <word>` for every item first. Also list what the script needs that the engine does not have (a prop, an effect, a set). Small things are data: the `props` effect makes boxes and cylinders, and `cloud` makes a personal rain cloud (`references/catalogue.md`). Anything bigger is engine work (`references/extending.md`): say so before the storyboard, not after.

### 5. Beats and storyboard ✋
Three rules the user set after watching the first video; they apply to every shot:
- **Faces are alive.** Nobody holds one frozen expression: the speaker's mouth follows the words (`talk`), everyone blinks (automatic), expressions change on the word that motivates them, eyes look at things (`look`), and crowds have faces with a `mood` that fits the beat.
- **Movement is real.** Anyone who walks or runs travels across the ground (`to` / `path`), what belongs to them travels with them (`follow` on the effect), and the camera moves with them. Street crowds walk (`walk`).
- **No flat side-on staging with furniture between characters.** Use an over-the-shoulder shot, then a close-up, then a front two-shot with the table low in the frame.

A storyboard shows one frame per shot, so it cannot show any of this. For every shot with travel, a tracking camera or a restaged scene, also render stills at about 15 % and 85 % of the shot from `final.json` and check both.

Any set, prop or effect that is new or changed for this story goes through the refinement loop first (a review sheet of 8 views for a set, `scripts/remix_sheet.sh`; an effect sheet for an effect), before the storyboard. Write `projects/<name>/story.json` (`references/story-format.md`, `references/catalogue.md`), applying every open lesson. Then:
```
npx tsx scripts/build-video.ts projects/<name>
npx tsx scripts/storyboard.ts projects/<name>
npx remotion render src/index.ts Final out/<name>_board --props=projects/<name>/storyboard.json --sequence --image-format=jpeg --gl=angle --concurrency=1 --timeout=180000
.venv/Scripts/python scripts/board_sheet.py projects/<name> out/<name>_board out/<name>_storyboard.jpg
.venv/Scripts/python scripts/qa_score.py frames out/<name>_board lab/target/profile.json
```
For a story of more than about 30 shots, write the shots with a small generator script (helpers for scenes, camera recipes and actors; see `references/story-format.md`, "Long stories") and render the storyboard in batches of about 17 frames (`--frames=0-16`, `--frames=17-33`, ...), then rename the files to three-digit numbers before building the sheet (`references/troubleshooting.md`).

This gives the beat table (`projects/<name>/beats.md`), a storyboard sheet with one frame per shot, and colour and detail scores for it. Compare the sheet with the target as described in `references/qa-and-learning.md` (section 2). Fix `story.json` and repeat until you would approve it yourself. Then show the user the storyboard sheet, the beat table and the scores, and say what you changed after comparing.

### 6. Project file ✋
**Sound effects first.** A sound the library lacks may also be generated with ElevenLabs (`docs/audio-elevenlabs.md`: estimate, ask, one take, keep it in `sfx/`). The hit and whoosh alone are too few. Read `sfx/usage.md`: it lists every sound in the studio's library and where the user wants each one used. Two kinds work together:
- **the user's pack** (pops, clicks, whooshes, risers, a transition, a shutter, ticking, loading, money): the punctuation of the edit. Use them through the whole video, following the user's own instructions in that file;
- **story-world sounds** (rain, fire, thunder, crowds and whatever this story shows): if the library lacks one, list it in `projects/<name>/sfx_wanted.json` (start from `sfx/wanted_world.json`) and, **after the user agrees to the download**, fetch public-domain recordings:
```
.venv/Scripts/python scripts/sfx_fetch.py projects/<name>/sfx_wanted.json sfx
```
Read the names it kept: reject imitations and wrong sounds and fetch again with a better query (`--redo name`). Place the sounds with each shot's `sfx` list (`references/story-format.md`), preferably by rule from what is on screen (rain effect → rain layer, flames → fire layer, something appearing → its sound), then run `build-video.ts` again and mix:
```
.venv/Scripts/python scripts/mix_audio.py projects/<name>/audio/narration.wav projects/<name>/words.json public/audio/<name>.wav --sounds projects/<name>/sounds.json --sfx-dir sfx [--music music.wav]
```
**Music.** If the user gives a music file, pass it with `--music`; if they give a video, take only its audio first (`ffmpeg -i <video> -vn -ac 1 -ar 48000 projects/<name>/audio/music.wav`). It is looped or cut to length and placed 7 dB under the voice. Tell the user that the right to use the track in a published video is theirs to check. Without a file, a plain synthesised pad is used.

If the user gives a recording that holds many sounds, split it into numbered clips with `scripts/sfx_split.py <file> sfx/<pack>`, build them a page to play (the page must embed the audio; the app's file viewer does not play sound, so open it in their browser), and ask them to label the ones worth keeping. You cannot hear them: never guess what a sound is. Add their picks with `scripts/sfx_adopt.py`, which also rewrites `sfx/usage.md`.

You cannot hear the mix. Tell the user which sounds are where and ask them to listen. To change only the sound of a finished video, re-mix and attach it without re-rendering: `ffmpeg -i out/<name>.mp4 -i public/audio/<name>.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out/<name>_sfx.mp4`.
The project is now render-ready (`projects/<name>/final.json` + the mixed audio). Tell the user it is ready, how long the render will take (it depends on the computer: from about 0.15 seconds per frame on a good one to 2 on an old one; time a few hundred frames if unsure), and **ask them to tell you to render on this computer**. Give them the command too, in case they want to run it themselves:
```
npx remotion render src/index.ts Final out/<name>.mp4 --props=projects/<name>/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
```

### 7. Render
Run the render when the user says so. Use relative paths and always `--gl=angle`. For a story longer than about a minute, or on a slow computer, use the resumable renderer instead of one long command:
```
.venv/Scripts/python scripts/render_parts.py projects/<name> out/<name>.mp4
```
It renders 500-frame parts into `out/<name>_parts/`, skips the finished ones when run again, and joins them without re-encoding. While parts exist, do not rebuild or edit `final.json`. To pause, let a part finish and stop the process tree; check that no `node`, `chrome-headless-shell` or `ffmpeg` process of this render is left.

**Always check the finished file** for frames the GPU got wrong (it happened on the first full video):
```
.venv/Scripts/python scripts/glitch_check.py out/<name>.mp4 projects/<name> out/<name>_board
```
Confirm a hit by rendering that frame alone (`npx remotion still ... --frame=N`). If the still is clean, move that part's file aside and run `render_parts.py` again, then check again.

### 8. Quality review
Follow `references/qa-and-learning.md` (section 3): timing check, measured score against the target profile, then a visual review with fresh eyes (a sub-agent if you can start one), then `qa_score.py log`. Report to the user: the final score, the previous videos' scores, the weakest categories with their numbers, and the frames you looked at. If the log prints **GOAL REACHED** (85 or more), say so first: the user asked to be reminded so the self-improving loop can be switched off.

**Final video.** When the user accepts the video, run `python scripts/save_final.py out/<name>.mp4 "<Name>" --social textos.json` (see workspace `CLAUDE.md` for `textos.json` rules): it automatically classifies into `Shorts` (vertical <= 60 s), `Historinhas` (vertical > 60 s), or `Videos longos` (horizontal), prefixes that folder's next sequential number starting at `001` (`001 - <Name>.mp4`, `002 - ...`), copies to `Videos finais` and Google Drive, and updates `titulos para postar.txt` grouped by folder in numerical order. Updating an existing video with the same `<Name>` keeps its original number.

### 9. Learn
While `lab/config.json` has `"self_improve": true`: write `lab/reports/<name>.md`, update `lab/lessons.md`, and build wrong defaults into the studio's engine as described in `references/qa-and-learning.md`. Tell the user what will be done differently next time.

## Rules that hold at every stage
- Classic characters hold still between gestures (the detailed Brian breathes and eases from one gesture to the next); the camera supplies most of the life with a push-in on nearly every shot.
- Faces swap on the word that motivates them; gestures start on a word.
- The caption baseline is at 71 % of the frame height: keep faces in the upper 45 %.
- Only two transitions exist: a hard cut and a whip pan.
- Every claim you make to the user about quality comes from a file you rendered and looked at, or a number a script printed. If a check was skipped, say so.

## Known weak points (offer them as refinement rounds)
- **Fire:** `flame` is a thin tongue and `fireColumn` reads as a glow, not as flames. Build real tongue-shaped flames (noise-driven, yellow-white core, orange-red edge, dark smoke) and show an effect sheet before a story's key shot depends on fire. The user flagged it as the one thing they disliked in the refined pilot.
- Nana, the baker and the guard are not refined; the "sooty" look is only a darker skin colour.
- No animals except the `critters` frog and dog; no baby model.
- This skill has NOT yet been run end to end with the new cast, hair v3, torsos and the refinement loop: the first story made with it is its test. Expect to find and record faults in `lab/lessons.md`.

## What this skill cannot do
- 10 sets and 8 lighting looks exist (`references/catalogue.md`); a story has to be staged in those, dressed with props and effects, or the engine extended (`references/extending.md`).
- Three looks are calibrated against the target; the others may need per-shot `lookOverrides`.
- The narration is recorded by the user, or spoken by Brian's fixed ElevenLabs voice when the user agrees. Sound effects are the synthesised hit and whoosh plus the recordings in `sfx/`; the music is a plain synthesised pad unless the user gives a file.
- The score measures style statistics plus a visual review. It is evidence, not proof of likeness.

## Reference files
| File | Read it when |
|---|---|
| `references/title-script-style.md` | stages 1 and 2: the measured style of the 10 samples |
| `references/titles-and-scripts.md` | stages 1 and 2: procedure |
| `references/script-rules.md` | stage 2 |
| `references/voice.md` | stage 3, when the user wants a voice description |
| `template/projects/mountain-lullaby/` | stage 5: the first full production (99 shots): `make_story.py` (scenes, singing notes, frogs, hill, crowds) and `sounds_plan.py` (147 sounds placed by cue word). Without its audio; copy helpers, not the story |
| `references/long-story-example.py` | stage 5: a complete generator for a 102-shot story (scenes, camera helpers, live faces, walking, crowds, sounds). Copy its helpers, not its story |
| `references/characters.md` | stage 4; whenever the user gives an image for a new character: the Empire Studios cast, Brian's design, and how to build a character from an image |
| `references/catalogue.md` | stages 4 and 5: characters, expressions, gestures, sets, looks, effects, sound, camera recipes |
| `references/story-format.md` | stage 5 |
| `references/qa-and-learning.md` | stages 4, 5, 8 and 9 |
| `references/refinement-loop.md` | stages 4 and 5, for every new or changed character, set, object or effect: the loop and its detail checklists |
| `references/troubleshooting.md` | first-time setup; a command fails; a shot looks wrong |
| `references/extending.md` | the story needs something the engine lacks; building a lesson into the engine |
