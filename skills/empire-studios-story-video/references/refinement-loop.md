# The refinement loop (mandatory for everything new)

Shared by the story skill and the funny-remix skill (the same file is in both). Origin: the user's hair work on a character (about four rounds) and the funny-remix pilot, where two rounds on the set made the video "MUITO melhor".

**In a story video** it applies at stage 4 (characters: turnaround and face sheets; sets and props that are new or changed: review sheet) and stage 5 (effects, and any shot that depends on something new). Do the rounds BEFORE the storyboard, never after the render.

**Why it exists.** In the pilot the first full video used a set built in one pass. The user said it was "very good for a first version" but the scenery and objects were "muito pobre, pouco refinado", and asked for the same loop used earlier on a character's hair: bring the model, ask "good, or refine?", repeat about four times, quality "a melhor possível". After two rounds on the set (and a re-render) the user called the refined video "MUITO melhor" than the first. The step that was missing was not skill in building: it was **showing the thing alone, judging it against a checklist, and asking, before it went into a render.**

## The rule
For every new or heavily changed **set, hero object, character, or effect**:

1. **Build version 1 with the detail checklist below already applied.** Do not build the bare minimum and wait to be told.
2. **Back up the previous version** before rewriting (`out/<item>_v1_backup.ts`), so a refinement can be undone.
3. **Render a review sheet of the item alone** (not buried in a shot):
   - set or hero object: `scripts/remix_sheet.sh projects/<name> projects/<name>/views.json` (it works for any project: it takes the first shot of `final.json`, so for a story build a one-shot scratch project with the set and cast) (8 views: establishing, wide, close on the surface people eat/stand at, the main prop, the ceiling/hood, the back of the room, furniture and extras, the hero prop). See `template/example/funny-fiyaa-pilot/views.json`. About 70 s.
   - character: the studio's turnaround and face sheets (`references/` of `empire-studios-story-video`, `sheet-props.ts`).
   - effect: a sheet with the effect at three sizes and two backgrounds (dark room, sky), 3 frames in time. Build it the same way as the set sheet.
4. **Look at the sheet yourself first** against the checklist. Fix what you can already see is weak, re-render, and only then show the user. Do not show a sheet you would not approve.
5. **Show it and ask**, in Portuguese, one line per view, ending with the question: "Está bom, ou quer refinar?" Offer the weak points you see so the user can say "refina tudo".
6. **Repeat** until the user says it is good ("Está bom, seguir"). The pilot needed 2 rounds for the set; the hair earlier needed about 4. Do not stop on your own, and do not run more rounds than the user asks for. Each round is about 20 to 30 minutes of work and costs well under 1 % of the weekly plan; a full re-render afterwards is about 8 minutes.
7. **Record the approval** in the project's memory note and `docs/cost_log.md` (rounds, what each round changed).
8. After the items are approved, go to the shot board (stage 4). If a board shows an item is wrong in context, go back to its sheet.

## Detail checklist: sets (Empire Cinema standard — animated-movie quality)
Flat colours, neon grass, and low-poly faceted trees are banned; every new set must look like a polished semi-realistic stylized animated film (`references/cinema-graphics.md`).
- **Empire Cinema Look (`CINEMA_*`):** Always light the sheet and video with `CINEMA_DAY`, `CINEMA_LIVING`, `CINEMA_INDOOR`, `CINEMA_SUNSET`, or `CINEMA_NIGHT` (`AgX` + PMREM HDRI + 3-point angled lighting + GTAO + `cinemaAvatar: true`).
- **Paired PBR surfaces (`src/engine/tex/pbr.ts`, seeded — never `Math.random`):** Use `MeshPhysicalMaterial` with `map` + `bumpMap` + `roughnessMap` for floors, tiles, decks, walls, plaster, brick, asphalt, natural olive grass, leather, and wood.
- **Sculpted foliage & world dressing (`src/engine/sets/cinemaProps.ts`):** Use `addCinemaTree`, `addCinemaBush`, `addCinemaPottedPlant`, and `addCinemaFence` — **NEVER build new trees from `IcosahedronGeometry` or plain boxes**. Place plants/fences/pergolas so angled sunlight casts real crisp shadows on walls and ground.
- **Real architectural depth & trim:** Recessed windows with exterior frame, inner sash, reflective glass, and outdoor view/bokeh (never flat wall stickers); baseboards, crown mouldings, door frames with handles, wall corner shading, and framed prints.
- **3 layers of depth:** Foreground framing details (off camera centerlines), detailed midground furniture with real construction (legs, cushions, bevels, everyday objects), and rich background (trees, fences, neighbour roofs, gentle haze).
- **Light you can see:** Recessed lights, lanterns (with ribs), floor lamps, sconces, plus subtle warm `PointLight` accents (kept gentle so `AgX` blacks stay rich and never wash out).
- **Place settings and small props with scale discipline:** Scale small props carefully so nothing dwarfs characters or blocks the portrait lens (10 studs wide at 20 studs distance).
- **Zero Z-fighting (NEVER coplanar overlapping faces!):** Never put two planes, cylinder caps, or box edges at the same `x`, `y`, or `z` (e.g., pot top cap and soil disc at the same `y`, pool coping corners intersecting, rug flush with floor, decal flush with wall). Leave `>= 0.03–0.05` studs clearance, use `openEnded: true` on hollow pots/cups/pitchers with contents recessed below the rim, trim border pieces cleanly at corners without overlap, and inspect sheets closely for any radial/striped texture flicker.
- **Parametrise the set** so individual shots can toggle doors, holes, furniture, or props cleanly.

## Detail checklist: hero objects (bottle, lighter, bib, ...)
Real shape (ribbed body, neck, nozzle), a label or colour band, correct orientation in the hand (the pilot's bottle first pointed with the flat base forward: render it and look), correct scale next to the hand, and a socket/prop entry in `src/schema/shots.ts` + registry item.

## Detail checklist: characters
Use the studio's cast first. A role change is an outfit/accessory/hair change on an existing character (`chef` = `bakerHat` + `baker` torso + apron). Expression set matched to the beats (`amazed`, `smug`, `confident`, `scream`, `hollowShock`, `laugh`). Soot/burnt look: a darker skin plus a distinct hair/outfit colour is a stopgap; ask the user whether to build missing eyebrows and smudges before promising more. Brian's definition is fixed: never restyle him, only add an accessory (bib).

## Detail checklist: effects
Show the effect alone on a dark background and in front of sky, at the sizes the shots use. Judge shape (does it read as the thing, not as a glow?), colour gradient (core to edge), motion over three frames, and its light on the surroundings. **Fire is the known weak effect** (see SKILL.md): do two rounds on it before a shot depends on it.

## What a good round message looks like (Portuguese, short)
"Rodada 2 do cenário (8 vistas): chapa de aço escovado com reflexo das luzes, coifa, cadeiras com almofada, clientes ao fundo, comida e utensílios na chapa. Pontos que ainda vejo fracos: a chapa parece lisa de longe e a comida está grande. Está bom, ou quer refinar?"

## Never
- Never mark an item "done" because it renders. Only the user's "bom" closes a round.
- Never skip the sheet to save time: it costs about 70 s and one image to read, and it saved a full re-render in the pilot.
- Never refine an approved item again unless the user asks; list its remaining weak points instead.
