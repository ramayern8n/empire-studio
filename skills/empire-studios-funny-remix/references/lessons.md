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
