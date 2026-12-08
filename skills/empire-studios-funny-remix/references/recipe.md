# Funny Remix recipe: files, fields and commands (proven on the FIYAA pilot)

All paths are in the studio folder. `<name>` = the project folder `projects/<name>/`. The pilot is in `template/example/funny-fiyaa-pilot/`: copy it as the starting point and edit, do not write from scratch.

## Files of a project
| File | What |
|---|---|
| `analysis.md`, `contact_sheet_4fps.png` | stage 1 |
| `gag_script.md` | stage 2 (approved) |
| `make_final.py` | generator: writes `cast.json` and `final.json` (and `board.json` with `--board`) |
| `views.json` | the 8 camera views of the review sheet |
| `mix_audio.py` | the sound timeline, writes `roblox_audio.wav` (copy to `public/`) |
| `final.json`, `cast.json`, `board.json`, `sheet.json` | generated, never edit by hand |

No `words.json` and no `captions`: the format has no narration. Shots are hand-timed in frames at 30 fps.

## `final.json` (made by the generator)
`{"shots": {"fps": 30, "width": 720, "height": 1280, "shots": [...], "cast": {...}}, "captions": [], "audio": "<wav in public/>"}`
A shot (schema `src/schema/shots.ts`): `id, frames, set, setParams, look, lookOverrides, shadow, actors, camera, vfx, startAt`.
- `look`: a named look (the pilot: `INTERIOR_NEUTRAL`) with `lookOverrides` for lights (`hemi`, `key` with `from` and `shadow`) and `fog`.
- `shadow`: `{focus: [x,y,z], extent}`; keep the extent tight (30) so shadows stay sharp.
- `actors`: `{character, pos: [x,z], y, yaw, faces: [{f, v}], clips: [{clip, at}], prop, look}`. Seated diners use `y = -0.8` and the `rest` clip; the chef holds prop `bottle` with `reachForward`. Faces are keyed by frame (`amazed` at 0, `laugh` at 24).
- `camera`: `{fov, keys: [{f, pos, target, ease}]}`. A whip pan is a key at `f:-1` and one at `f:5` with `ease: "easeOutCubic"`. Rise or pull back with `target` y keys.
- `vfx`: `flame`, `fireColumn` (`pos, radius, puffs, gain, coreFrac, light, reach, heightKeys[{f,h}]`), `ceilingBurst` (`pos, y, half, t0, hood{y,size,pos}`; `t0` negative = already broken), `embers` (`count, box, centre, size, rise`), `props`.
- `startAt`: starts the shot at that frame of its own timeline (used by boards; also lets a shot begin mid-action).
Cast entries come from `data/cast.json` (copy, tint, add `accessories`); Brian is copied exactly, only accessories may be added.
Hand-timing: write the table of shot starts in seconds in the gag script, convert to frames in the generator, and put sound events on the same seconds in `mix_audio.py` (frame of an action / 30 + the shot's start).

## Commands
```
# 1 analyse
.venv/Scripts/python scripts/remix_analyze.py "<clip>" projects/<name>
# 3 review sheet of a set / hero object (needs final.json made once)
python -I projects/<name>/make_final.py
scripts/remix_sheet.sh projects/<name> projects/<name>/views.json        # -> out/<name>_sheet.jpg
# 4 board: 2 frames per shot
scripts/remix_board.sh projects/<name>                                    # -> out/<name>_board.jpg
# 5 sound
.venv/Scripts/python projects/<name>/mix_audio.py && cp projects/<name>/roblox_audio.wav public/<name>_roblox_audio.wav
# 6 render (background, no other heavy command meanwhile)
python -I projects/<name>/make_final.py
rm -rf out/<name>_roblox_parts
.venv/Scripts/python scripts/render_parts.py projects/<name> out/<name>_roblox.mp4 --size 125 --concurrency 1
.venv/Scripts/python scripts/glitch_check.py out/<name>_roblox.mp4 projects/<name>
# 7 assemble
scripts/remix_assemble.sh "<clip>" <start> <dur> out/<name>_roblox.mp4 out/<name>.mp4
ffmpeg -v error -y -i out/<name>.mp4 -vf "fps=2,scale=180:-1,tile=8x5" -frames:v 1 out/<name>_check.jpg   # read it
```
Windows: Git Bash runs the `.sh` files. `render_parts.py` lays the mixed audio under the parts; it refuses to resume if `final.json` changed (delete the parts folder).

## Time and cost reference (pilot, one 12.5 s Roblox part, 375 frames)
Analysis 3 min; gag script 3 min; engine additions about 25 min of work; look boards 5 rounds about 12 min; sound 4 min; render about 6 min with no failures (about 21 min with the two out-of-memory failures that taught the concurrency rule); assemble 3 min; scenery refinement 2 rounds about 1 h; re-render 8 min. Whole pilot about 2 h 20 min, weekly plan 86 % to 88 %. Most of the cost is conversation (reading files, looking at boards), not rendering: keep sheets small and read each one once.

## Registry
`npx tsx scripts/registry.ts search <word>` first. Sets, effects and clips are auto-derived from the engine; characters only from `data/cast.json`; other kinds (objects, scenery, accessories) go into `data/registry_items.json`; aliases into `data/registry_aliases.json`; then `npx tsx scripts/registry.ts gen` rewrites `docs/registry.md`. New engine features: `docs/extending.md`.
