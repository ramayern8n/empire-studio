# QA report: mountain-lullaby (2026-12-04)

"The Mountain Needs A Lullaby", 147.3 s, 4418 frames, 99 shots. File: `out/mountain-lullaby.mp4`.

**Final score: 70.5 / 100** = measured 76.3 x 0.7 + visual 57 x 0.3. First entry in `lab/scores.csv`
(earlier studio tests recorded in the lessons: 74.4 to 76.6). 14.5 points below the goal of 85.

## Measured
| Category | Score | Weight | This video vs target |
|---|---|---|---|
| detail | 56 | 10 | edge density 7.6 % vs 13.6 % |
| camera | 62 | 15 | frame-to-frame change median 2.97 vs 9.62 |
| colour | 72 | 25 | brightness 0.75, saturation 0.67, hue 0.75; mean luma 86 vs 101 |
| arc | 82 | 10 | brightness x0.68 (x0.74), warmth x1.29 (x1.69) |
| narration | 83 | 10 | 173 words/min vs 188; pause 0.38 s vs 0.36 |
| pacing | 85 | 15 | shot mean 1.53 s vs 1.46; 39 cuts/min vs 40 |
| captions | 92 | 10 | position and size match |
| sound | 99 | 5 | silent hold 1.07 s vs 1.08 |

## Visual review: 57 / 100
Done by the maker, not a fresh reviewer, from the video sheet and the last frame of every shot. There is no target
video yet, so it was judged against the style rules, not side by side.

| Item | Score | Evidence |
|---|---|---|
| Character style | 8 | Flat colours and drawn faces; Frog, Cora and Nana are easy to tell apart |
| World style | 5 | Hill and volcano are flat brown masses |
| Framing and shot sizes | 6 | Medium, close and wide are mixed; many single figures centred the same way |
| Angles and height | 6 | Mostly eye level, high for the crowds; few low angles |
| Camera movement | 5 | Push-ins and whips are there, but the picture changes little between them |
| Staging | 5 | Crowds and frogs fill some shots; the same volcano backdrop returns again and again |
| Lighting and colour | 5 | Day shots read well; the long night act is muddy brown |
| Effects | 6 | Notes and frogs read; rocks are plain polyhedra, burning sheets blow out |
| Captions and faces | 6 | Caption crosses the chin in some close-ups (shot 81, "craaawk") |
| Overall | 5 | Same family of video, visibly plainer and darker than the target figures |

## Checks
- All 98 cuts on the expected frame. Captions: 427 of 429 switches exact; the other two are the repeated word "croak",
  which the detector cannot see change. Speech sync on 419 matched words: median -7 ms, 97 % within 150 ms; the largest
  gaps checked against the clean narration were transcription errors around sound-effect words.
- Sound ends at 146.20 s with speech, then 1.07 s of silent picture.
- Render defects found and repaired by re-rendering blocks 7 and 9: one bright flash (frame 3426), black and white
  frames in shot 98, the character dark through shot 99. Single-frame renders of 3426, 4332 and 4390 were clean.
  The repaired file passes `scripts/glitch_check.py`.
- One part failed at the final stitch because Remotion's temp folder was gone; cause unknown.

## What to change next time
1. No set in more than about a third of the shots (volcano: 60 of 99 here), and night under 45 s (85 s here).
2. Night looks brighter: mean luma 86 against 101.
3. More surface detail on hill and volcano (stone blocks, houses, fences): edge density 7.6 % against 13.6 %.
4. More movement in every shot (push 20-25 %, walking crowds): frame change 2.97 against 9.62.
5. Check the last frame of every close-up for the caption on the mouth or chin.
