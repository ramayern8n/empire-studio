# My Aura Is ZERO 💀 (first long story)

User approved the script, then (2026-12-12, going to sleep): "faz o vídeo inteiro pra ver", refine what you judge, sound and lines well done, effects for kids.
Josh's hair: the simple `short` style (the user chose it). Kyle keeps the black cap; mean face on Kyle, friendly on Josh.

## Build
1. `python words.py` — word times per line → `words.json` (already made).
2. `python make.py` — timeline + 60 shots → `final.json`, `board.json`, `cues.json`.
3. `bash board.sh` — stills of every shot in `out/az_board/` (`PROPS=board_sel.json` after `python pick.py 0,2,5-8`).
4. `.venv/Scripts/python projects/aura-zero/mix.py` — voices + effects + original music → `public/audio/aura-zero.wav` (prints how clear each line is).
   - `mix.py --no-music` — the copy without music → `public/audio/aura-zero-nomusic.wav`; lay it under the rendered picture with imageio_ffmpeg's binary (the system ffmpeg hangs on its silences).
5. `.venv/Scripts/python scripts/render_parts.py projects/aura-zero out/aura-zero.mp4 --concurrency 1` (it lays that audio under the picture). To change only the sound later, re-mix and mux with ffmpeg `-c:v copy`.

New engine pieces: `src/engine/sets/school.ts` (cafeteria, hallway, schoolyard, auraGym, space), `src/engine/vfx/school.ts`
(auraTag, popText, ding, burst, trayFly, spaghetti, pigeon, scanner, skyZeros, giantZero, snack, roofOpen).

## Costs
Voices: 1,093 ElevenLabs credits (told the user ~630 before; the direction tags are billed). Music and the missing sounds were made on the PC: no other credits.
