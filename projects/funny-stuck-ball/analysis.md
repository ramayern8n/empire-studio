# Analysis: funny-stuck-ball

- **Source file:** `ssstik.io_1797283928222.mp4` (`720x1280`, 9:16 portrait, `7.59 s`, continuous take, no scene cuts)
- **Check against format rules:**
  - Duration `7.59 s` (under 10 s limit — PASS).
  - Joke clarity: within 1–2 s you see the basketball wedged on the rim and friends failing to jump high enough; the punchline lands at `7.25–7.55 s` when the 4th guy does a badass anime kick-catch-throw with his slide/slipper and completely misses the hoop, smacking the jersey guy right in the face.
  - Note: Sound analysis measures RMS loudness levels only (loud music/speech -9.8 to -12.5 dB from 0–1.75 s, quieter build -22 to -25 dB from 2.5–4.25 s, big drop peak -8.5 dB at 5.50 s right as he kicks the slide up into his hand).

## Premise (one sentence)
A basketball is stuck between the rim and backboard on a night park court; after three friends fail to reach it by jumping, a fourth guy dramatically kicks his slipper into his hand and hurls it at the hoop — missing completely and smacking his friend right in the face.

## Moments table

| Time | Action | Camera | Motion (max) | Sound (peak RMS) |
|---|---|---|---|---|
| 0.00–0.50 s | Night outdoor court. Basketball wedged between rim and backboard. Guy in jersey stands hands-on-hips under hoop; three friends in foreground. | Static handheld 3/4 wide looking up at hoop | 17.4 / 16.1 | -9.8 to -12.0 dB |
| 0.75–1.75 s | Friend #1 (black tee/shorts) runs and jumps high for the ball, comes up short. | Same static wide | 18.8 / 15.6 | -12.5 to -10.6 dB |
| 2.00–2.75 s | Friend #2 (plaid pants, afro) jumps straight up at the rim, misses. | Same static wide | 11.0 / 13.7 | -14.5 to -24.1 dB |
| 3.00–4.25 s | Friend #3 (white tee, black shorts) runs in and leaps high, still misses the ball and walks off. | Same static wide | 21.3 / 19.9 | -23.7 to -21.7 dB |
| 4.75–6.00 s | Friend #4 (foreground left, black tee, patterned shorts) lifts right foot and flicks his black slide/slipper straight up into the air, catching it cleanly in his right hand. | Slight handheld follow | 17.0 / 21.2 | -16.9 to **-8.5 dB** (peak) |
| 6.25–7.15 s | Friend #4 winds up like a pitcher and throws the slide hard toward the hoop. | Handheld wide | 20.6 / 15.8 | -11.9 to -15.1 dB |
| 7.25–7.55 s | Slide misses the hoop entirely and **smacks the jersey guy right in the face/neck**; his head snaps back and hand shoots to his face. Ball remains stuck. | Handheld wide | 19.1 | -14.4 to -14.1 dB |

## Recommended real-clip window
- **`3.10 s` to `7.55 s` (`4.45 s`):** opens right as Friend #3 jumps and misses the stuck ball (instant visual context in < 1 s), catches the full epic slipper kick-catch (`5.0–6.0 s`), the wind-up/throw (`6.5–7.1 s`), and cuts right after the smack in the jersey guy's face (`7.55 s`). Fits the 3–5 s rule cleanly.

## Registry check (what we have vs what is new)
- **Already in studio:**
  - Characters: `brian` (protagonist, purple ES `jersey` + backwards cap — never the real guy's clothes!), `kyle` (the hands-on-hips jersey guy who gets smacked), `josh` (the friend who jumps and misses).
  - Effects: `basketball`, `hoop` (moving net: `bulge`, `swish`, `shake`), `shockRing`, `punchCloud`, `splinters`, `sparks`.
  - Clips: `handsOnHips`, `watchUp`, `jumpFlip`, `longJump`, `dazedSit`, `startle`, `laughBelly`.
  - Looks: night references (`RANGE_NIGHT`, `TOAD_NIGHT`, `FAIR_NIGHT`) — remember `lessons.md`: night sets need moon, glowing floodlights, trees, park lights, never flat black.
  - Sounds: full user pack (`whoosh_air`, `whoosh_quick`, `whoosh_short`, `pop_b`, `pop_c`, `riser_burst`, `transition`) + world sounds (`explosion`, `rockslide`, `crowd_cheer`).
- **New items needed (will go through refinement loop after gag script approval):**
  - Set: `nightCourt` (outdoor night basketball court matching the clip: terracotta/red paint + teal/blue key, metal truss hoop tower on the left, tall floodlight poles with glow, leafy park trees, park benches/tents in background, night sky with moon).
  - Hero object / effect: `slipper` (black/dark slide sandal that starts on Brian's foot, launches into his hand, flies spinning through the air, and sticks or ricochets).
  - Clips: `slipperKick` (flicking slide off foot into hand), `pitchThrow` (big anime wind-up and throw), `faceSmack` (recoil when hit), and whatever escalation pose we pick (e.g., Kyle stuck upside-down on the rim or dazed under fallen hoop).
