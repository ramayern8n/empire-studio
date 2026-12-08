---
name: empire-studios-funny-remix
description: Empire Studios' "Funny Remix" format - a 13 to 20 second vertical Short that cuts a real viral clip (3 to 5 s, with its own sound) hard into the same moment recreated in the studio's blocky Roblox-style 3D world, which then pushes the clip's own premise to ONE absurd escalation and ends on a held close-up reaction of Brian. Everything Roblox is rendered in code (Three.js + Remotion, no AI image or video generators). Runs in approved stages - analyse the clip, gag script, refined set and props, board, sound, render, assemble - with a refinement loop (show a sheet, ask "good or refine?", repeat) on every new set, object, character or effect. Use whenever the user sends a short real clip (kid, pet, fail, fire, prank) to recreate, says "funny remix", "recria esse clipe", "versão Roblox deste vídeo", "remix", or asks for the Daily-Roblox-style Short in this studio, even if they do not name the format.
---

# Empire Studios Funny Remix: real clip, then our Roblox version with one escalation

> **Status (2026-12-08): READY FOR USE.** Proven end to end on the FIYAA pilot and refined by the user's review; the user plans to use it on many clips. Known weak point: the fire effect (see the end of this file).

Format measured on 14 Shorts (10 hits, 4 flops) and proven by one pilot (the hibachi fire clip, December 2026). A code engine renders the Roblox part; you author **data files and a small generator**, not engine code, unless something is missing from the registry.

This skill is a **recipe**. The engine, the cast, the sets and the lessons live in the studio folder (the one with `lab/lessons.md`, `projects/`, `scripts/registry.ts`). It sits beside `empire-studios-story-video`, which owns the engine and its `template/`.

## Working with this user
- They write in Brazilian Portuguese: reply in Portuguese, plain words, short. Titles and any text in the video stay in English.
- They watch plan usage: no needless tool calls, one fresh session per video, log every step in `docs/cost_log.md` (wall time, rounds, 5-hour and weekly percent from `get_usage`, before and after).
- **The rights to the real clip are decided by the user. Do not raise copyright again.**
- Their GPU is a 1 GB card: always `render_parts.py --concurrency 1` (see `references/lessons.md`).
- **Quality is the point.** The first pilot version was "very good" for a first pass; the refined one was "MUITO melhor". The user explicitly wants the iterative loop in `references/refinement-loop.md` on everything new. Never declare a set, object, character or effect finished yourself.

At the start of every session read `lab/lessons.md` and `references/lessons.md` (this skill). They override defaults here.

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
8. Real sound for the original; synced sound effects (one hit every 1.2 to 2 s, plus a deliberate silence before the big moment) for the Roblox part. No narration, no text in the Roblox part.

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
Write the project's mix with `scripts/remix_audio.py` (helper `Mix`; the pilot's `mix_audio.py` shows a full 12.5 s timeline). Copy the wav to `public/` and name it in `final.json` (`"audio"`).

### 6. Render
`rm -rf out/<name>_roblox_parts` if `final.json` changed, then in the background and without other heavy commands:
`.venv/Scripts/python scripts/render_parts.py projects/<name> out/<name>_roblox.mp4 --size 125 --concurrency 1`
About 1.5 to 3 minutes per 125-frame part. Check frames are not blank (white frames with exit 0 happen on this GPU, `references/lessons.md`) and run `scripts/glitch_check.py`; dark scenes are false positives, look at the frames.

### 7. Assemble ✋
`scripts/remix_assemble.sh "<clip>" <start> <dur> out/<name>_roblox.mp4 out/<name>.mp4`. Make a contact sheet (one frame per 0.5 s) and read the loudness. Keep the previous version as `_v1`. Send the file and ask for the user's verdict.

### 8. Learn
Add what you learned to `references/lessons.md` (this skill) and to the studio's `lab/lessons.md`; complete `docs/cost_log.md`; add new items to the registry; sync new engine files into `empire-studios-story-video/template/` so the two skills stay equal. Offer a title in the hits' style: a short situation or consequence phrase, 1 to 2 emojis, 0 to 3 hashtags, hinting at the escalation without spoiling it.

## Known weak points (offer these as rounds when the user asks for more quality)
- **Fire effect:** the pilot's `flame`/`fireColumn` read as soft glow, not as flames. The user called it the one thing they disliked in the refined version. Before using fire as a hero effect again, build real tongue-shaped flames (noise-driven, yellow-white core, orange-red edge, dark smoke) and show an effect sheet first.
- Characters other than Brian were not refined (chef, diners); the "sooty" look is only a darker skin colour.
- No animals in the library yet, although animals appear in 6 of 10 hits.
- The registry cannot see characters that exist only in a project's cast.
- Body-pose capture from the real clip is a later idea.
