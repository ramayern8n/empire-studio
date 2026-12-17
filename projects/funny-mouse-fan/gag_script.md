# Gag Script: `funny-mouse-fan` ("Brian vs. Tiny Mouse")

## Premise & Escalation
- **Real clip premise (`0.00 – 3.88 s`):** A couple spots a tiny mouse and scrambles onto the top backrest of the sofa while Mom walks in with a mop looking totally unimpressed (*"Mijo..."*).
- **Premise taken literally (ONE core escalation):** If climbing on top of the sofa isn't high enough to escape a tiny mouse, Brian leaps ALL the way up to the **spinning ceiling fan** and orbits the ceiling to the viral *OIIA OIIA* spinning meme!
- **Extra attention-grabbing twist ("a coisinha a mais"):** While Brian whips around on the ceiling fan, **Nana calmly walks in holding the mop** (direct callback to Mom in the real clip!), stops, and slowly cranes her neck all the way up at the ceiling in total deadpan disbelief — while the tiny mouse sits calmly on the glossy floor munching a **tiny triangular wedge of Swiss cheese** with a smug look!

## Real clip window
- Source: `projects/funny-mouse-fan/source_clip.webm`
- Start: `0.00 s`, Duration: `3.88 s` (cuts cleanly right after Mom says *"Mijo..."*, preserving the real couple on the sofa backrest and Mom with the mop).

## Shot Table (Roblox Empire Cinema part — `11.10 s` / 333 frames @ 30 fps; Total Short `~15.0 s`)

| # | Time (Roblox) | Frames | Shot & Framing | Action & Expressions | Audio | Stage |
|---|---|---|---|---|---|---|
| S1 | 0.00 – 2.00 s | 60 f | Medium-wide (`fov 42`), gentle push-in toward beige sectional sofa in sunlit `mouseLiving` (`CINEMA_LIVING`) | Brian (purple ES jacket & backwards cap) and Lily (auburn ponytail, cozy pajamas) chat happily on the sofa (`bigHappy`). A cute sculpted mouse scurries in from left across the travertine tiles, stops dead-center, sits up and tilts its head at them (*squeak!*). Both look down and freeze (`surprised` → `uhOh`). | Warm room tone + mouse patter + crisp *squeak* (extracted from original) | Faithful |
| S2 | 2.00 – 2.50 s | 15 f | Tight reaction close-up on Lily (`fov 34`, subtle shake) | Lily throws both hands up, shakes wildly, and lets out a shrill panic scream (`terror`). | High-pitched cartoon scream 1 (from original) | Faithful |
| S3 | 2.50 – 3.00 s | 15 f | Tight reaction close-up on Brian (`fov 34`, subtle shake) | Brian's eyes pop wide (`hollowShock` → `terror`), hands up beside his cap, screaming in pure panic! | Cartoon scream 2 (from original) | Faithful |
| S4 | 3.00 – 4.70 s | 51 f | Wide pull-back (`fov 48`) tilting up to reveal the high ceiling & spinning walnut-brass ceiling fan | Brief 0.2 s beat of silence, then *BOING!* Both launch skyward: Lily lands crouched/standing on top of the sofa backrest (`fright`), while Brian rockets WAY higher, grabs a ceiling fan blade with one hand, and gets whipped into orbit! | 0.2 s deliberate silence → cartoon *BOING* (from original) + `whoosh_air` + fan whir | Escalation |
| S5 | 4.70 – 6.90 s | 66 f | Wide living-room tableau (`fov 48`), gentle push/tilt connecting floor to ceiling | Brian orbits continuously overhead on the spinning ceiling fan (`fright`, legs kicking). Lily stays frozen on the backrest. **Extra twist:** Nana walks in from left holding `mopProp`, stops, and tilts her head straight up at the ceiling (`unimpressed` / `hollowShock`), while the tiny mouse on the floor casually pulls out a tiny Swiss cheese wedge and takes a smug bite! | Viral *OIIA OIIA* spinning meme audio (from original) + subtle mop thud + tiny mouse crunch | Escalation + Twist |
| S6 | 6.90 – 9.10 s | 66 f | **Iconic fan-attached tracking close-up** on Brian (`fov 38`) | Camera rides opposite Brian on the spinning ceiling fan! As he circles the glowing frosted-glass ceiling light dome, real light/shadow sweeps rhythmically across his wide-eyed terrified face (`hollowShock` / `surprised`), hand gripping the walnut blade, legs flailing as speed ramps up! | *OIIA OIIA* spinning meme ramping faster + rhythmic fan-blade air whoosh | Escalation (signature beat) |
| S7 | 9.10 – 11.10 s | 60 f | **Held reaction close-up (2.0 s)** — tight on Brian clinging desperately to the spinning fan blade (or slight zoom-in on his dizzy/panicked face with the warm ceiling light & blurred room sweeping behind him) | Brian clings for dear life with dizzy wide eyes (`surprised` → `hollowShock`), mouth open, legs dangling, holding the comedic shock all the way to the final frame! | *OIIA OIIA* climax loop ending cleanly on the beat | Final reaction |

## 8-Rule Check
1. **Length 13–20 s:** 3.88 s real + 11.10 s Roblox = **14.98 s** (sweet spot!).
2. **Clear in 1–2 s:** Instant mouse-scare gag.
3. **Faithful start:** Same sofa, tile floor, gallery wall, couple sitting, mouse scampering in, double scream, girl hopping onto sofa backrest.
4. **ONE core escalation:** Brian grabs the spinning ceiling fan (plus a tight callback twist: Nana with the mop + smug mouse eating cheese, directly echoing the real clip!).
5. **Shot variety:** Medium-wide → tight CU Lily → tight CU Brian → wide vertical tilt-up → full-room tableau with Nana & mouse → fan-attached spinning CU → held reaction CU.
6. **Held reaction ending (1.5–2.5 s):** 2.0 s held close-up of Brian clinging in shock on the ceiling fan.
7. **Brian + recurring cast:** Canonical Brian (purple ES varsity jacket + backwards cap), Lily (detailed avatar), and Nana (with mop!).
8. **Sound:** Real clip keeps original audio; Roblox part uses the viral screams, *boing*, mouse squeak, and *OIIA OIIA* meme extracted from the reference video + studio `sfx/` whooshes/foley (**0 ElevenLabs credits needed**, optional ElevenLabs mouse squeak or Nana *"Really, Brian?"* only if user wants!).

## New Engine Assets to Build (Refinement Loop ✋ before boards)
1. `src/engine/sets/mouseLiving.ts` — Empire Cinema living room (`CINEMA_LIVING`, travertine tile PBR, ribbed cream wall PBR, beige sectional sofa with pillows, gallery wall, walnut cabinet, sunlit recessed window + `addCinemaPottedPlant`, high ceiling).
2. `src/engine/vfx/mouseFan.ts` — `ceilingFan` (walnut/brass 5-blade fan with glowing dome light + spinning `blade` & `bladeCam` anchors) + `cartoonMouse` (sculpted smooth mouse with big pink ears, whiskers, glossy expressive eyes/lids, scurrying legs, animated tail, and optional Swiss cheese wedge).
3. `lily` character entry in `projects/funny-mouse-fan/cast.json` (detailed avatar with auburn ponytail & cozy pajamas).

## Open Questions (with recommended defaults)
1. **A "coisinha a mais" (extra twist):** Gostou da ideia de colocar a **Vovó (Nana) entrando com o rodo** olhando lá pra cima pro teto (ligando direto com a mãe do clipe real!) + o **ratinho comendo um queijinho com cara de deboche** no chão enquanto o Brian gira no ventilador? *(Recomendado: sim — dá um toque único da Empire Studios sem perder a pegada fiel do original!)*
2. **Parceira no sofá:** Prefere a **Lily** (menina de cabelo ruivo/pijama igual ao clipe original) ou prefere o **Josh** (amigo do Brian) sentado ao lado dele no sofá? *(Recomendado: Lily, pra ficar super reconhecível na transição do clipe real!)*
3. **Áudio:** Usar os **sons virais originais** (gritos, *boing*, *OIIA OIIA* girando) + `sfx/` do estúdio (0 créditos no ElevenLabs), ou quer adicionar alguma fala curta em inglês da Nana/Brian? *(Recomendado: sons originais + `sfx/` do estúdio — o *OIIA OIIA* e os gritos originais já são o ouro desse viral!)*
