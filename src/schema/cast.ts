// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "bakerHat", "messy", "backwardsCap", "crop", "swoop", "quiff", "updo", "short", "brimHat", "policeCap", "fade", "manBun", "dreads", "baconHair", "forwardCap", "hardHat"] as const;
const monogram = z.object({ text: z.string().min(1).max(4), color: hex, outline: hex.optional() }).strict();

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex, /** a team number on the front and back (detailed model) */ number: z.string().max(3).optional(), print: z.enum(["mrbeast", "c00lkidd", "overalls"]).optional() }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional(), buttons: hex.optional(), ribbing: z.boolean().optional(), letters: monogram.optional(), backLetters: monogram.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  /** sports jersey: V neck and side stripes in `trim`, the monogram big on the chest and back (detailed model) */
  z.object({ kind: z.literal("jersey"), color: hex, trim: hex, letters: monogram }).strict(),
  /** pullover hoodie: hood on the back, kangaroo pocket, two drawstrings (`cord`), optional subtle chest monogram (`letters`) */
  z.object({ kind: z.literal("hoodie"), color: hex, cord: hex, letters: monogram.optional() }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  /** colour-block bomber over a tee: `color` = upper part, `color2` = lower part, `strip` = tee, `trim` = metal (studs, zip) */
  /** baker: white double-breasted jacket under a bib apron (`apron` = apron colour, `trim` = buttons) */
  /** overshirt: an open short-sleeved shirt over a tee (`strip` = tee colour, `trim` = buttons) */
  z.object({ kind: z.literal("overshirt"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("baker"), color: hex, apron: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("bomber"), color: hex, color2: hex, strip: hex, trim: hex.optional() }).strict(),
  /** police officer uniform shirt: navy twill, pockets, brass nametag (`tag`), gold star badge, tie & utility belt */
  z.object({ kind: z.literal("police"), color: hex, badge: hex.optional(), tag: z.string().max(12).optional(), belt: hex.optional() }).strict(),
  /** athletic football/soccer jersey: crisp V-neck, shoulder/side stripes, embroidered shield crest & bold chest/back number */
  z.object({ kind: z.literal("soccer"), color: hex, trim: hex, accent: hex.optional(), stripe2: hex.optional(), number: z.string().min(1).max(3), numberColor: hex.optional(), numberOutline: hex.optional(), crest: hex.optional() }).strict(),
  /** martial arts kimono / gi: crisp white inner V-collar, wrapped lapels, woven obi belt with centered knot & gold-trimmed tails */
  z.object({ kind: z.literal("kimono"), color: hex, trim: hex.optional(), belt: hex.optional(), accent: hex.optional() }).strict(),
]);

export const characterDef = z.object({
  /** "detailed" = rounded blocks with clothes in relief and the ink face style; "classic" (default) = the original six-part avatar */
  model: z.enum(["classic", "detailed", "mini"]).optional(),
  /** "big" = round belly, thick legs and arms (detailed model only) */
  build: z.enum(["big"]).optional(),
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, hat: hex.optional(), logo: monogram.optional() }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional(), lower: hex.optional() }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional(), shoeStripes: z.array(hex).max(3).optional(), sole: hex.optional(), cargo: z.boolean().optional(), /** a side stripe down the thigh */ stripe: hex.optional(), /** tall athletic soccer socks over the shins when wearing shorts (`length < 0.75`) */ socks: hex.optional(), /** horizontal turnover stripes at the top of the athletic socks */ sockStripe: hex.optional(), /** torn, smoking hem with soot */ ragged: z.boolean().optional(), /** tan work boots instead of sneakers: `shoes` = leather colour */ boots: z.boolean().optional(), /** a foot with no sneaker, only a white sock */ sockL: z.boolean().optional(), sockR: z.boolean().optional() }).strict(),
  }).strict(),
  /** things worn on top of the clothes (detailed model only) */
  /** small differences between faces (detailed model) */
  face: z.object({ brow: hex, browWeight: z.number().min(0.5).max(1.8), eyeScale: z.number().min(0.7).max(1.3), iris: hex, lashes: z.boolean(), freckles: z.boolean(), wrinkles: z.boolean(), slit: z.boolean(), lips: hex, mean: z.boolean(), friendly: z.boolean() }).partial().strict().optional(),
  accessories: z.object({ headphones: hex.optional(), pendant: hex.optional(), /** a baby bib over the chest: its colour */ bib: hex.optional(), /** the scalloped fish-print bib (funny-remix baby): its colour */ fishBib: hex.optional(), /** a cartoon lump on top of the head: its colour */ bump: hex.optional(), /** covered in soot: smudges and singed tufts */ soot: z.boolean().optional(), /** a short beard along the jaw and under the chin: its colour */ beard: hex.optional(), /** a sports band round the forehead and two round the wrists: their colour */ headband: hex.optional(), wristbands: hex.optional(), /** round spectacles in front of the eyes: the frame colour */ glasses: hex.optional(), /** insulated food-delivery thermal backpack worn over the outfit */ deliveryPack: hex.optional(), /** police/referee whistle held at the lips */ whistle: hex.optional(), /** sculpted satin hairband with a side ribbon bow & gold center clasp */ hairBow: hex.optional(), /** sculpted master walrus mustache + neat chin goatee (origin at chin) */ mustache: hex.optional() }).strict().optional(),
}).strict();

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
