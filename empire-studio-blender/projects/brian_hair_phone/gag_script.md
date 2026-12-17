# Gag Script — "Brian Hid The Phone From Mom" (hair-wash remix, Empire Cinema 2.5)
Same hook, same beats, **same original audio** (0 ElevenLabs credits). Brian replaces the blue-haired guy, Nana (his grandmother, canonical cast) replaces Mom. Premise taken literally: he washes his hair with the phone — no extra escalation, the clip's own joke is the escalation.
Total 13.40 s = real clip 3.40 s + 3D 10.00 s (300 frames @ 30 fps, 1080x1920).

| Shot | Frames | Time | What happens | Stage |
|---|---|---|---|---|
| Real | — | 0–3.40 | original hook, untouched | faithful |
| R1 | 1–63 | 3.40–5.50 | Brian in the bubble bath on a purple phone, grin, screen glow; hears the door → face drops, phone slides under the foam | faithful |
| R2a | 64–81 | 5.50–6.10 | closed bathroom door, handle turns | faithful |
| R2b | 82–119 | 6.10–6.80 | Nana peeks in, mug in hand, half-lidded stare | faithful |
| R3 | 120–191 | 6.80–9.20 | Brian fake-smiles, fishes the phone out, rubs it on his head: foam piles up on cap/hair | escalation |
| R4 | 192–236 | 9.20–10.70 | close-up: foamy head, sweat drop, eyes dart up to Mom, flat smile | reaction |
| R5 | 237–266 | 10.70–11.70 | Nana close-up: unimpressed squint | reaction |
| R6 | 267–300 | 11.70–13.40 | Brian sinks back, eyes shut, content smile, phone on the foamy head, held 1.7 s | final reaction |

Check vs the 8 rules: 13.4 s total; premise clear in 1–2 s; start recreated faithfully; one escalation; shot variety (tub, door, two close-ups); ends on a held Brian close-up; Brian protagonist + Nana; real sound reused whole. No text in the 3D part (the "Me:/Mom:" captions are in the real part only — I'd keep them as the clip has them).

New items (registry-searched before building): set `sets/bathroom_warm.blend` (new), Sculta props `prop_phone_purple`, `prop_phone_cat_case`, `prop_mug`; foam-on-hair clumps; reuse `prop_rubber_duck`, bubbly foam technique from `flood_house`, Nana GLB, faces from `faces_canonical`.
Route: **Blender 5.2** (foam, wet skin, glow DOF = Blender strengths); look board first on CPU/50% if the GPU is busy.

## Open questions (my default in bold)
1. Brian in the tub: **bare torso, keeps his cap** (the cap is the foam target) — or purple jacket?
2. Mom = **Nana** in her canonical look (grey bun, pink striped top), mug in hand. Maya is Brian's girlfriend, not used.
3. Keep the "Me:/Mom:" captions of the real part untouched? **Yes**.
