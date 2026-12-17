// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "bakerHat", "messy", "backwardsCap"] as const;
const monogram = z.object({ text: z.string().min(1).max(4), color: hex, outline: hex.optional() }).strict();

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional(), buttons: hex.optional(), ribbing: z.boolean().optional(), letters: monogram.optional(), backLetters: monogram.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  /** colour-block bomber over a tee: `color` = upper part, `color2` = lower part, `strip` = tee, `trim` = metal (studs, zip) */
  /** baker: white double-breasted jacket under a bib apron (`apron` = apron colour, `trim` = buttons) */
  /** overshirt: an open short-sleeved shirt over a tee (`strip` = tee colour, `trim` = buttons) */
  z.object({ kind: z.literal("overshirt"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("baker"), color: hex, apron: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("bomber"), color: hex, color2: hex, strip: hex, trim: hex.optional() }).strict(),
]);

export const characterDef = z.object({
  /** "detailed" = rounded blocks with clothes in relief and the ink face style; "classic" (default) = the original six-part avatar */
  model: z.enum(["classic", "detailed"]).optional(),
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, hat: hex.optional(), logo: monogram.optional() }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional(), lower: hex.optional() }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional(), shoeStripes: z.array(hex).max(3).optional(), sole: hex.optional(), cargo: z.boolean().optional() }).strict(),
  }).strict(),
  /** things worn on top of the clothes (detailed model only) */
  accessories: z.object({ headphones: hex.optional(), pendant: hex.optional(), /** a baby bib over the chest: its colour */ bib: hex.optional(), /** a police cap on the head: its colour */ policeCap: hex.optional(), /** a police badge on the chest: its colour */ policeBadge: hex.optional() }).strict().optional(),
}).strict();

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
