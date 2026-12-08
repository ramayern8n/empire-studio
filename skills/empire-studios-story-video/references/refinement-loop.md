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

## Detail checklist: sets (what took the hibachi from v1 to v2)
Flat colours are the main enemy; the hits' set quality is animated-movie level, the flops had flat light and empty rooms.
- **Textured surfaces, seeded and procedural** (canvas textures drawn from `rng(seed)`; never `Math.random`): wall pattern (damask), wainscot or skirting, carpet or floor, wood grain, stone (granite), brushed metal with lamp glints and a heat band.
- **Trim and framing:** beams, mouldings, door and window frames, shoji/lattice panels, picture frames with prints.
- **Light you can see:** recessed lights, lanterns (with ribs), sconces, plus one warm `PointLight` in the room. The fixtures are visible light sources, not just a tint.
- **Main furniture with real construction:** table = top, chrome edge, wooden body; chairs = wood, cushion, curved back, arms, brass feet; hood = brushed steel with slats, strip, duct and pipe.
- **Place settings and small props with scale discipline:** plates, bowls, shakers, bottles, teapot. Scale things DOWN until the frame reads right; the pilot's food and plates were too big at first (plates ×0.62, soy bottle ×0.55).
- **Occupants and background:** other tables with rounded-block diners, food and tools on the cooking surface, a plant (bonsai).
- **Portrait framing check:** the horizontal view is only about 10 studs wide at 20 studs. Anything near the lens blocks the shot. Move condiments and props off the camera lines of EVERY shot, and check the set sheet's "back of the room" and "wide" views.
- **Parametrise the set** (`width, depth, height, hole, hood, condiments, seats, background`) so a shot can remove or move things (the ceiling hole, the hood).
- **Check the ceiling and hood from below** when anything will break or fly through them.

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
