---
name: empire-studios-funny-remix
description: Empire Studios' "Funny Remix" format - a 13 to 20 second vertical Short that cuts a real viral clip (3 to 5 s, with its own sound) hard into the same moment recreated in Empire Cinema 2.0 (canonical blocky Roblox-style Brian & cast inside PHOTOREALISTIC Blender 5.2 Cycles OptiX worlds with Poly Haven 2K HDRIs, 2K PBR textures, and real 3D photogrammetric trees/foliage — reference: 032 - Never Laugh At The Baby Cow), which then pushes the clip's own premise to ONE absurd escalation and ends on a held close-up reaction of Brian. Never uses AI video generators and NEVER falls back to flat Three.js blocks. Runs in approved stages - analyse the clip, gag script, refined Blender set & look board, sound, Cycles OptiX 1080x1920 render, assemble. Use whenever the user sends a short real clip (kid, pet, fail, fire, prank) to recreate, says "funny remix", "recria esse clipe", "versão Roblox deste vídeo", "remix", or asks for the Daily-Roblox-style Short in this studio, even if they do not name the format.
---

# Empire Studios Funny Remix: real clip, then our Empire Cinema 2.0 (Blender 5.2 Cycles OptiX) version with one escalation

> **Status (2026-12-15): EMPIRE CINEMA 2.0 (BLENDER 5.2 CYCLES OPTIX) IS NOW THE MANDATORY DEFAULT ENGINE!** Proven end-to-end on `030 - Snapping Turtle Prank Gone Wrong.mp4` and `032 - Never Laugh At The Baby Cow.mp4` (RTX 4060, `1080×1920`, `AgX - Punchy`). Do NOT render new Funny Remixes in the legacy Three.js/Remotion engine unless the user explicitly asks for it.

Format measured on 14 Shorts (10 hits, 4 flops) and upgraded to **Empire Cinema 2.0** (`empire-studio-blender/`): **ONLY the characters are canonical blocky Roblox avatars (`brian`, `kyle`, `josh`, `nana`, `baker`, `guard`, `maya`); EVERYTHING ELSE in the scene (sky, lighting, ground, buildings, vehicles, props, trees, grass, animals) is PHOTOREALISTIC / semi-realistic 3D rendered in Blender 5.2 Cycles OptiX on the RTX 4060!**

This skill is a **recipe** shared across Gemini, Claude, and GPT. The Blender 5.2 engine, canonical `.glb` cast, Poly Haven 2K HDRIs/textures/foliage, and director scripts live in `empire-studio-blender/`; audio `sfx/`, `data/cast.json`, `data/voices.json`, `save_final.py`, and `lab/lessons.md` live beside it in `empire-studio/`.

## Working with this user
- They write in Brazilian Portuguese: reply in Portuguese, plain words, short. Titles and any text in the video stay in English.
- They watch plan usage: no needless tool calls, one fresh session per video.
- **The rights to the real clip are decided by the user. Do not raise copyright again.**
- **GPU is an NVIDIA RTX 4060** with Blender 5.2 (`C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`): Cycles OptiX (`24–48 spp` + `OPENIMAGEDENOISE` + `use_persistent_data = True`) renders `1080×1920` photorealistic frames fast (~1–4 s/frame!).
- **Quality is the point.** Always render a Look Board (`--mode board`, ~12–14 key frames at `540×960` Cycles OptiX) and inspect EVERY shot for framing, eye-lines, realistic materials/foliage, zero clipping, and zero Z-fighting before rendering the full `1080×1920` sequence.

At the start of every session read `ESTADO-ATUAL-PROJETOS.md` (workspace root — live inventory of all videos, sets, cast/extras/viral cameos, creatures/pets, Sculta props & voices), `empire-studio/docs/empire-cinema-master-playbook.md`, `empire-studio/docs/empire-cinema-v2-blender.md`, `empire-studio-blender/README.md`, `empire-studio/lab/lessons.md`, and `C:\Users\Administrador\.agents\blender-hub\SHARED_WORKFLOW.md`.

## Empire Cinema 2.0 Graphics Standard — BLENDER 5.2 PHOTOREALISTIC WORLDS (MANDATORY, NEVER SKIP!)
Visual quality is Empire Studios' #1 competitive edge — **exact visual benchmark: `Videos finais/Shorts/032 - Never Laugh At The Baby Cow.mp4`**:
- **Engine:** ALWAYS render in **Blender 5.2 Cycles OptiX** (`empire-studio-blender/scripts/empire_director.py`, `setup_render_gpu(engine="CYCLES", width=1080, height=1920, samples=28..48, look="AgX - Punchy", motion_blur=True)`). **NEVER** start a new video in the legacy Three.js/Remotion renderer!
- **Canonical Roblox Cast ONLY (`empire-studio-blender/scripts/canonical_cast.py`):** ALWAYS load characters via `cc.load_canonical_character("brian", ...)` from `empire-studio-blender/cast/glb/*.glb` (exported from `empire-studio/data/cast.json` via `npx tsx scripts/export_cast_glb.ts`), keeping 100% original blocky hands, purple `ES` varsity jacket, backwards cap, and canonical 26 expressions (`cc.set_canonical_face(char, "smugTongue")`). If a new character is added to `cast.json` (like `maya`), export their `.glb` first!
- **Realistic Worlds, Textures & Vegetation (NEVER "blocky Roblox/Lego" scenery!):**
  - **Real 2K Sky HDRIs (CC0 Poly Haven):** `empire-studio-blender/assets/hdris/` (`kloofendal_48d_partly_cloudy_puresky_2k.exr`, `autumn_meadow_2k.exr`, `hausdorf_meadow_2k.exr`, `kiara_interior_2k.exr`). Download new CC0 HDRIs via `empire-studio-blender/scripts/download_polyhaven.py` when needed.
  - **Real 2K PBR Textures (CC0 Poly Haven — Diffuse + Normal + Roughness + AO + Displacement):** `empire-studio-blender/assets/textures/`. NEVER use flat colors or painted cartoon blocks for pavement, bricks, asphalt, concrete, plaster, wood, or stone — download real Poly Haven 2K PBR sets (`download_texture()`) and reuse them permanently!
  - **Real 3D Photogrammetric Trees, Bushes, Grass & LOD Depth:** ALWAYS dress outdoor/street/park sets with real 3D Poly Haven foliage (`jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01/02`, `fern_02`, `potted_plant_01` in `assets/foliage/` & `assets/props/`), real distant treeline/skyline depth layers, and physical camera **Depth of Field (`f/2.8–f/5.6`)** so background trees/buildings fall into authentic cinematic bokeh while casting real lacy sunlight shadows!
  - **Realistic Hero Props, Animals & Sculta Hybrid (`assets/props/sculta/`):** build reusable props/machines/vehicles/bosses FIRST in **Sculta** (`sculta.cmd`, ~200ms watertight GLB, 5× fewer tokens!) and load via `sculta_props.load_prop(...)`; populate crowds with our **11 reusable canonical extras** (`cast/extras/*.glb`, zero purple!).
- **Cinema 2.5 Hollywood Playbook & Token Economy (MANDATORY — read `empire-studio/docs/empire-cinema-master-playbook.md`):** ALWAYS use **Sculta first** (`sculta.cmd` -> `assets/props/sculta/*.glb`) for reusable props/machines/vehicles/bosses (**5× fewer tokens**), enable `ed.setup_cinema_compositor()` (zero-cost Fog Glow bloom + chromatic impact glitch), `cc.enable_hair_motion(char)` for secondary hair movement on close-ups/action, GPU `OPTIX` denoiser on RTX 4060 (~60% faster than CPU OIDN), 3-stage expression-locked lip-sync (`_talkE/_talkA/_blink`), and inspect **ONE stitched contact sheet** + surgical `--only`/`--frames` reruns to save 70–80% weekly quota!
- **Zero Z-fighting:** never leave coplanar overlapping planes; physically cut holes/recesses in meshes or separate layers by `>= 1–2 cm`.
- **Reference Implementation:** study `empire-studio-blender/projects/baby_cow/animate_cow.py` for the exact canonical workflow (`--mode board`, `--mode render`, `--start`, `--end`, Cycles OptiX persistent data, canonical face swaps, and FFmpeg assembly).

## The studio and what it needs
1. Find the studio (a folder with `lab/lessons.md`). Never copy a template over an existing studio.
   **The studio is also a private GitHub repository: `https://github.com/ramayern8n/empire-studio`** (branch `main`, created 8 December 2026). On another PC, if there is no studio folder, `git clone` it (the user logs in to GitHub themselves; the repository holds code, cast, sets, projects, lessons and `sfx/`, not `node_modules`, `out/` or `.venv`), then run the first-time setup in `references/troubleshooting.md` (`npm install`, Python venv). To work: `git pull` first; after a session, commit and `git push` (ask the user before pushing). The `template/` folder stays as a fallback until the user decides to drop it.
2. Check it has the funny-remix pieces; add whatever is missing from this skill's `template/scripts/` into the studio's `scripts/` (compare first, keep the studio's own changes): `remix_analyze.py`, `remix_board.sh`, `remix_sheet.sh`, `remix_assemble.sh`, `remix_audio.py`, `registry.ts` (and `template/data/registry_aliases.json`, `registry_items.json` into the studio's `data/`, only if the studio has none).
3. Check the engine has what the pilot added: set `hibachi` (`src/engine/sets/hibachi.ts`), effects `fireColumn` and `ceilingBurst` and `scaleKeys` on `flame` (`src/engine/vfx/index.ts`), prop `bottle` (`src/engine/programs/reel.ts`), accessory `bib`, and `--concurrency` in `scripts/render_parts.py`. If any is missing, copy those files from `empire-studios-story-video/template/` (they were synced there) and merge by hand if the studio changed them.
4. Run `npx tsx scripts/registry.ts search <word>` before building ANYTHING (a set, a prop, a character, a sound). Reuse or extend; name new things by the registry's rules (`docs/registry.md`, `data/registry_aliases.json`, `data/registry_items.json`), then `npx tsx scripts/registry.ts gen`.

Commands are for Windows (`.venv/Scripts/python`); on macOS/Linux use `.venv/bin/python`. Do not run the registry or other heavy commands while a render is running.

## The format in 8 rules (full table: `references/format-rules.md`)
1. Total 13 to 20 s: real clip 3 to 5 s, Roblox part 10 to 15 s, shots about 2 s each.
2. Pick clips whose joke is understood in 1 to 2 s.
3. Recreate the start of the real clip faithfully (place, action, first framing) so the audience recognises it.
4. **ONE escalation**, born from the clip's own premise taken literally ("what if the hole were real?"). No generic jokes glued on.
5. Shot variety: wide to place, detail of the object, camera moving with the action, reaction close-ups.
6. **Always end on a reaction close-up held 1.5 to 2.5 s.** Never an empty screen or an effect.
7. Brian is the protagonist (bib, hat, whatever the role asks), recurring support cast (Nana, Josh, Kyle...). Strong expressions: `amazed`, `smug`, `hollowShock`, `laugh`, `scream`.
8. Real sound for the original; synced sound effects (one hit every 1.2 to 2 s, plus a deliberate silence before the big moment) for the Roblox part. No text in the Roblox part and no narration by default; a short spoken line is allowed only when the joke needs it (see "Audio and final videos").

## Audio and final videos (read the studio's `docs/audio-elevenlabs.md`)
- **ElevenLabs is optional: use it only when it makes sense** (ask: does this moment lose something without it?). Worth it for character vocal reactions (scream, cry, "huh?"), the sound that carries the joke, or a line the joke needs; never for pops, clicks and whooshes the library has. Order: `sfx/`, then synthesis, then ElevenLabs. Generate after the shots are timed, as one priced list; a video usually needs 200 to 300 credits. Only voice and sound effects. Full rules in the guide's "Quando usar".
- **Plan credits only:** no API key, no buying credits, no top-up. Check the balance, price with `estimate_only`, say the cost, wait for yes, `generations_count: 1`, at most 500 credits per video without asking again.
- **English:** every line, reaction, on-screen text, title and hashtag of ours is in English; the real clip keeps its original sound, whatever its language. In the gag script show each line in English with its Portuguese translation.
- **Fixed voices:** only from `data/voices.json`, only when `approved` is true. The ElevenLabs voice named "Brian" is NOT our Brian.
- A spoken line or a new paid sound is listed in the gag script with its estimated credits, so it is approved at gate 2.
- **When the user approves the Short**, run `python scripts/save_final.py out/<name>.mp4 "<Name>" --social textos.json` (see workspace `CLAUDE.md` for `textos.json` fields: `youtube_title`, `youtube_description`, `tiktok`, `instagram`, `snapchat`). It automatically classifies into `Shorts` (vertical <= 60 s), `Historinhas` (vertical > 60 s), or `Videos longos` (horizontal), prefixes that folder's next sequential number starting at `001` (`001 - <Name>.mp4`, `002 - ...`), copies to `Videos finais` and Google Drive, and writes **one strictly ordered title file per folder** (`titulos - Shorts.txt`, `titulos - Historinhas.txt`, `titulos - Videos longos.txt`). A later approved version uses the same clean `<Name>`, keeps its original number, and replaces the file. Never save `_v1`, `_roblox` or unapproved renders.

## The pipeline
**Stop at every gate marked ✋ and wait for the user's approval.** If the user changes something after a gate, redo the stages after it. Log each stage in `docs/cost_log.md`.

| # | Stage | You produce | Gate |
|---|---|---|---|
| 1 | Analyse the clip | `analysis.md`, contact sheet, motion and sound numbers | — |
| 2 | Gag script | `gag_script.md` | ✋ approve |
| 3 | Build: set, objects, characters, effects, **refined by rounds** | engine additions + review sheets | ✋ "good" on each sheet (loop) |
| 4 | Look boards | shot board (2 frames per shot) | ✋ when it reads right |
| 5 | Sound | `roblox_audio.wav` | — |
| 6 | Render | the Roblox part | — |
| 7 | Assemble | the Short | ✋ user review |
| 8 | Learn | lessons, cost log, registry | — |

Details and commands for each stage are in `references/recipe.md`. Use `template/example/funny-fiyaa-pilot/` as the worked example of every file (gag script, analysis, generator, sound mix, views list).

### 1. Analyse the clip
Ask for the clip if it was not given. Run `.venv/Scripts/python scripts/remix_analyze.py "<clip>" projects/<name>`; look at the contact sheet; write `projects/<name>/analysis.md`: one-sentence premise, the moments table (time, action, camera, motion, sound), what the engine already has (registry searches) and what is missing. Say that the sound analysis measures levels only. Check the rules: joke clear in 1 to 2 s, clip at most about 10 s; if not, tell the user before going on.

### 2. Gag script ✋
Write `gag_script.md` as in the example: premise taken literally, ONE escalation, the real-clip window (start, 3 to 5 s, cut on the strongest reaction frame), a 6 to 8 shot table (time, shot, action, sound, which stage: faithful / escalation / final reaction), a check against the 8 rules, the list of new engine items (all searched in the registry), and the open questions with your recommended defaults. **Build nothing before the user approves.**

### 3. Build, with the refinement loop ✋
Everything the script needs that is new goes through `references/refinement-loop.md`: build a first version that already has the detail checklist, render a review sheet (`scripts/remix_sheet.sh` for a set or hero object, a turnaround for a character, a close-up sheet for an effect), show it, and ask "good, or refine?". Repeat until the user says good, usually 2 to 4 rounds. This is mandatory, not optional.

### 4. Look boards ✋
Write the generator `projects/<name>/make_final.py` (hand-timed shots in frames, a `--board` mode) and run `scripts/remix_board.sh projects/<name>` (about 70 s, two frames per shot). Fix framing, occlusion and timing from the board, not from the full render. Check every shot at 25 % and 85 %.

### 5. Sound
Write the project's mix with `scripts/remix_audio.py` (helper `Mix`; the pilot's `mix_audio.py` shows a full 12.5 s timeline). Copy the wav to `public/` and name it in `final.json` (`"audio"`). For an ElevenLabs sound or line, follow `docs/audio-elevenlabs.md` (save it into `sfx/` so it is never paid twice).

### 6. Render
`rm -rf out/<name>_roblox_parts` if `final.json` changed, then in the background and without other heavy commands:
`.venv/Scripts/python scripts/render_parts.py projects/<name> out/<name>_roblox.mp4 --size 125 --concurrency 1`
About 1.5 to 3 minutes per 125-frame part. Check frames are not blank (white frames with exit 0 happen on this GPU, `references/lessons.md`) and run `scripts/glitch_check.py`; dark scenes are false positives, look at the frames.

### 7. Assemble ✋
`scripts/remix_assemble.sh "<clip>" <start> <dur> out/<name>_roblox.mp4 out/<name>.mp4`. Make a contact sheet (one frame per 0.5 s) and read the loudness. Keep the previous version as `_v1`. Send the file and ask for the user's verdict.

### 8. Learn
Add what you learned to `references/lessons.md` (this skill) and to the studio's `lab/lessons.md`; complete `docs/cost_log.md`; add new items to the registry; save the approved video with `scripts/save_final.py` (see "Audio and final videos"); sync new engine files into `empire-studios-story-video/template/` so the two skills stay equal. Offer a title in the hits' style: a short situation or consequence phrase, 1 to 2 emojis, 0 to 3 hashtags, hinting at the escalation without spoiling it.

## Known weak points (offer these as rounds when the user asks for more quality)
- **Fire effect:** the pilot's `flame`/`fireColumn` read as soft glow, not as flames. The user called it the one thing they disliked in the refined version. Before using fire as a hero effect again, build real tongue-shaped flames (noise-driven, yellow-white core, orange-red edge, dark smoke) and show an effect sheet first.
- Characters other than Brian were not refined (chef, diners); the "sooty" look is only a darker skin colour.
- No animals in the library yet, although animals appear in 6 of 10 hits.
- The registry cannot see characters that exist only in a project's cast.
- Body-pose capture from the real clip is a later idea.
