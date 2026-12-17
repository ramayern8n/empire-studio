# Empire Studios characters

The studio's own cast. Their definitions live in the studio's `data/cast.json`; copy an entry into a project's
`cast.json` unchanged. Brian is the star and the narrator of every story unless the user says otherwise.

## The cast

Para filhote caramelo ou cachorrinho, reutilizar [Caramel Pup](../library/caramelPup/README.md), aprovado em 12/12/2026.

Para o Brian bebê ou criança, reutilizar [Mini Brian](../library/miniBrian/README.md), aprovado em 12/12/2026. Modelo 3D e poses em `library/miniBrian`.

| Key | Name | Role | Signature | Reference |
|---|---|---|---|---|
| `brian` | Brian | narrator and main character of every story | purple backwards cap and purple varsity jacket with gold "ES", cream tee, charcoal trousers, cream sneakers | `characters/brian_reference_front.webp` and `brian_reference_turn.webp`, approved turnaround `characters/brian_turnaround.png` |
| `kyle` | Kyle | Brian's rival | black backwards cap over messy black hair, cocky smirk (`cocky`), over-ear headphones round the neck, red-and-black colour-block bomber (`bomber`) with black shoulder patches and studs over a white tee, slate trousers with a turned cuff, black sneakers | `characters/kyle_reference.png`, approved turnaround `characters/kyle_turnaround.png` |
| `josh` | Josh | Brian's friend | tousled chestnut hair with a swept fringe, teal open short-sleeved shirt over a white tee, silver-framed blue gem pendant, khaki cargo trousers, black sneakers with grey soles | `characters/josh_reference.webp`, approved turnaround `characters/josh_turnaround.png` |
| `nana` | Nana | the grandmother; Brian's family, a recurring support character (the older woman in the funny-remix pilot) | grey-white hair in a bun, raspberry-and-pink striped top (`stripes`, 6 bands), dark trousers, white shoes | no reference image: built in the engine (hair v3 `bun`); check her on the turnaround sheet before a story that depends on her face |
| `baker` | the baker | an adult worker role: bakery, kitchen | tall pleated white toque (`bakerHat`) over pale hair, white double-breasted jacket under a tan bib apron (`baker` torso, flour dust), slate trousers, brown shoes | no reference image; it is also the base for any cook or chef |
| `guard` | the guard | a crowd or authority extra | dark side-parted hair, teal plaid shirt (`plaid`), near-black trousers | no reference image; a background role, not refined |

**Role variants are the normal way to get new roles.** Copy an existing character into the project's `cast.json` and change what the role needs; do not add them to `data/cast.json` unless the user wants a permanent character. The funny-remix pilot did this: `chef` = `baker` with a white toque and a red apron; `chefBurnt` = the same chef with darker skin, a dark side-parted hair and a grey, soot-coloured jacket; `brianSoot` and `nanaSoot` = Brian and Nana with a darker skin. **Brian's definition is never changed**, only an accessory is added (`"accessories": {"bib": "#ffe066"}` for the baby role). The "sooty" look is only a darker skin colour so far: missing eyebrows and smudges would need engine work, so ask the user before promising more.

**Refinement status.** Only Brian, Kyle and Josh were built from reference images and compared on turnaround sheets. Nana, the baker and the guard were built in the engine and were NOT put through the refinement loop (`references/refinement-loop.md`): do that, with a turnaround and face sheet, before a story relies on one of them for a close-up.

New characters are added to this table and to `data/cast.json` after the user approves their turnaround.

## Josh
Brian's friend. Built from `characters/josh_reference.webp` (the user's picture, four sides), approved 2026-12-07. Teal `#1d6e8c` is his; default face `confident`.

```json
"josh": { "model": "detailed", "skin": "#f1c8a0",
          "hair": {"style": "messy", "color": "#432414"},
          "outfit": {"torso": {"kind": "overshirt", "color": "#1d6e8c", "strip": "#f3f3f1", "trim": "#cfd6da"},
                     "sleeves": {"color": "#1d6e8c", "length": 0.4},
                     "legs": {"color": "#a98d68", "shoes": "#1b1b1e", "sole": "#8b8e94", "cargo": true}},
          "accessories": {"pendant": "#3fb2ff"} }
```
Known differences from the picture: the hair is more compact and its locks less defined, and the shirt is plainer. The `messy` style blends clumps built with `blade` (3D locks) and flowing `hang` locks; a top made only of thin pointed locks looked detached from the base and was dropped.

## Kyle
Detailed design built from `characters/kyle_reference.png` (the user's picture, four sides), approved 2026-12-07. Red `#c4232b` and black are his; purple stays Brian's. His default face is `cocky`. He wears Brian's cap model with no logo (the buckle takes the cap's own colour).

```json
"kyle": { "model": "detailed", "skin": "#f2c9a5",
          "hair": {"style": "backwardsCap", "color": "#17171b", "hat": "#141416"},
          "outfit": {"torso": {"kind": "bomber", "color": "#c4232b", "color2": "#151517", "strip": "#f6f6f4", "trim": "#c9ced6"},
                     "sleeves": {"color": "#c4232b", "lower": "#151517", "cuff": "#151517"},
                     "legs": {"color": "#3a4054", "shoes": "#121214"}},
          "accessories": {"headphones": "#171719"} }
```
Known differences from the picture: the hair is fuller and the cap peak wider, the tee narrower, and the red on the chest shows less because the headphone cups and arms cover it.

## Brian
Detailed design built from `characters/brian_reference_front.webp` and `brian_reference_turn.webp` (the user's own
inspiration pictures). Approved on 2026-12-04; it replaces the flat design of 2026-12-03
(`characters/brian_reference.png`), which only older finished videos still show.

```json
"brian": { "model": "detailed", "skin": "#ffa966",
           "hair": {"style": "backwardsCap", "color": "#85482a", "hat": "#521179", "logo": {"text": "ES", "color": "#fcaa00", "outline": "#764803"}},
           "outfit": { "torso": {"kind": "varsity", "color": "#521179", "strip": "#fff7ec", "trim": "#fdf4e8", "buttons": "#fcaa00", "ribbing": true, "letters": {"text": "ES", "color": "#fcaa00", "outline": "#764803"}, "backLetters": {"text": "ES", "color": "#fcaa00", "outline": "#764803"}},
                       "sleeves": {"color": "#521179", "length": 0.8, "cuff": "#fdf4e8"},
                       "legs": {"color": "#343337", "shoes": "#fbf3e6", "shoeStripes": ["#521179", "#fcaa00"]} } }
```

`"model": "detailed"` (code in `src/engine/avatar/detailed/`) builds him from rounded blocks:
- **Head**: a rounded block with glossy black oval eyes, thick brows and ink mouths; all expressions work.
- **Cap**: purple, worn backwards, with seams, an arch showing hair, snapback strap and gold buckle, the peak behind,
  gold "ES" front and back. **Hair**: layered chestnut locks, hand-placed (`cap.ts`).
- **Jacket**: open varsity jacket in relief over a cream tee: standing striped collar, ribbed hem and cuffs, gold snaps,
  welt pockets, embroidered "ES" on the chest and back.
- **Body**: arms a little apart from the torso with block hands, two-part legs, chunky sneakers with a purple stripe and
  gold heel tab. It has every classic pose channel plus elbows, forearm twist, a thumb, a pointing finger and the chest,
  so every gesture works, including the storytelling ones (`references/catalogue.md`, section 3).
- **Face**: `confident` (open eyes, one raised brow, smirk) is his signature look for introductions.

Measured on renders: face centre at about y 4.6, top of the cap about y 5.8, hair about 2.2 studs wide. In close-ups
aim the camera at y 4.7 to 4.9, stand a little farther than for a classic avatar and check the last frame shows the
whole cap. His legs are longer than a classic avatar's: check any shot where he sits or stands behind something.
The other characters are still classic; upgrading them is done one at a time, with the user's approval.

## Adding a character from an image
The user gives an image (a Roblox avatar screenshot, a drawing, an AI picture), a name and the character's role.
Full body from several sides is best; ask for one if only a face is shown.

1. **Read the image.** List: skin; hair (shape, colour, which way it falls); any hat; torso (garment, colours, prints,
   letters, buttons, collar, hem); sleeves (length, cuffs); trousers or shorts; shoes; anything held. Name a hex colour
   for each from the image.
2. **Map it onto the engine** (`references/catalogue.md`, section 1). Classic avatars are blocks with flat print, no
   hands or knees. For a character that should match Brian's finish, use `"model": "detailed"` and extend
   `src/engine/avatar/detailed/` (rounded blocks, `lock` for hair, `ribbon` for collars and straps). Do not model folds.
   Detailed hair lives in `src/engine/avatar/detailed/hair.ts` (`buildDetailedHair(style, colour, {hat, logo})`): ten styles at Brian's level
   (tufts, spikyTop, sidePart, bob, long, ponytail, bun, curly, beanie, rainHat). Hair v3 (2026-12-07, flowing locks: `flow` in `shapes.ts`, `hang`/`lockThrough` in `hair.ts`) is in use for Nana (`bun`, white) and the guard (`sidePart`, dark); the user disliked the old spiky `tufts` and `spikyTop`, so do not use them for new characters. The baker now wears `bakerHat` with the `baker` torso (white jacket and apron). `bob`, `long`, `ponytail`, `curly` and `rainHat` are drafts (ponytail and long look good, bob and curly still heavy) until the user approves them. Torsos of the detailed model (`detailed/torsos.ts`, since 2026-12-07; `bomber` added for Kyle, headphones in `detailed/accessories.ts`): plain tee, striped knit, plaid flannel, belted coat and the baker's jacket with apron, all in relief (collars, plackets, pockets, belt, hems); stripes and plaid carry on over the sleeves when the sleeve colour equals the torso colour. The varsity jacket stays in `body.ts`. Sleeves, trousers and sneakers of the detailed model (since 2026-12-07): sleeve seam at the shoulder, elbow creases, ribbed hem at the sleeve end (short or long), woven trousers with knee creases, side seams and a turned-up ankle cuff (bermudas get a hem), laces and a toe cap on sneakers. All of this is skipped for a varsity torso, so Brian stays exactly as approved. Nana, the baker and the guard use `"model": "detailed"` in the studio cast.
   Compare with `HeroSheet`: `sheet-props.ts projects/char_<key> sheet.turn studio hero expression=<name>`.
3. **Check identity against the cast.** The new character needs one main colour no other studio character wears.
   Purple is Brian's. Compare under the night look too (warm light turns yellow orange).
4. **Write what the engine lacks.** A hair style or hat goes in `src/engine/avatar/hair.ts` (add it to
   `HAIR_STYLES` in `src/schema/cast.ts` and to the `HairStyle` type); a print, letters or a garment detail in
   `src/engine/avatar/outfits.ts` with its field in the schema. Follow `references/extending.md`. Useful tools already
   in the code: `lockAt` inside the `backwardsCap` case places a hair lock from a root point to a tip point;
   `drawMonogram` and `monogramTexture` print letters; sphere-piece decals print on a curved hat.
   Keep the rule: no `Math.random`, nothing that changes between frames.
5. **Render and compare.** Make a scratch project (`projects/char_<key>/cast.json` with only the new character) and
   render three turnarounds:
   ```
   npx tsx scripts/sheet-props.ts projects/char_<key> sheet.turn
   npx remotion still src/index.ts TurnSheet out/<key>_turn.png --props=projects/char_<key>/sheet.json --gl=angle
   npx tsx scripts/sheet-props.ts projects/char_<key> sheet.turn head
   npx remotion still src/index.ts TurnSheet out/<key>_head.png --props=projects/char_<key>/sheet.json --gl=angle
   npx tsx scripts/sheet-props.ts projects/char_<key> sheet.turn night
   npx remotion still src/index.ts TurnSheet out/<key>_night.png --props=projects/char_<key>/sheet.json --gl=angle
   ```
   Run them one after another: each writes the same `sheet.json`. Look at each next to the image and fix what
   differs (with Brian it took three rounds: the hair first stuck out sideways, then the cap sat too low for the
   fringe to show). Hair locks over the forehead must stay above y 0.88 on the head (the brows are at about 0.86).
6. **Show the user** the turnaround, the heads and the night version, with one line on what was simplified. Wait for
   approval.
7. **After approval** add the character to the studio's `data/cast.json`, save the image in the studio as
   `lab/characters/<key>_reference.png` and the approved turnaround next to it, and add a row to the cast table in
   this file if it can be edited (otherwise tell the user to update the skill so the next studio has the character).
