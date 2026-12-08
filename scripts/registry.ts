// The studio's single registry of reusable things, built from the engine's own lists, so nothing is typed twice.
// Commands:
//   npx tsx scripts/registry.ts list [kind]          every id, grouped by kind
//   npx tsx scripts/registry.ts search <words...>    find by id, alias (any language) or tag: ALWAYS run this before creating something
//   npx tsx scripts/registry.ts check                naming rule and normalised duplicates across all kinds (exit 1 on a problem)
//   npx tsx scripts/registry.ts propose <kind> <id>  tells whether <id> may be created (naming rule, collisions, near matches)
//   npx tsx scripts/registry.ts gen                  writes docs/registry.md (the generated index)
// Aliases and tags for things the engine cannot know (other languages, synonyms) live in data/registry_aliases.json:
//   { "<kind>:<id>": { "aliases": ["casca de banana"], "tags": ["slip"] } }
import fs from "node:fs";
import path from "node:path";
import { clips } from "../src/engine/anim/clips";
import { EXPRESSIONS } from "../src/engine/avatar/faces";
import { sets } from "../src/engine/sets";
import { looks } from "../src/engine/looks";
import { vfx } from "../src/engine/vfx";
import { characterDef, HAIR_STYLES } from "../src/schema/cast";

const root = path.resolve(__dirname, "..");
const torsoKinds: string[] = ((characterDef as any).shape.outfit.shape.torso).options.map((o: any) => o.shape.kind.value);
const cast = JSON.parse(fs.readFileSync(path.join(root, "data/cast.json"), "utf8"));
const aliasFile = path.join(root, "data/registry_aliases.json");
const extra: Record<string, { aliases?: string[]; tags?: string[] }> = fs.existsSync(aliasFile) ? JSON.parse(fs.readFileSync(aliasFile, "utf8")) : {};
const sfxDir = path.join(root, "sfx");
const sfx = fs.existsSync(sfxDir) ? fs.readdirSync(sfxDir).filter((f) => /\.(wav|mp3|ogg)$/i.test(f)).map((f) => f.replace(/\.[^.]+$/, "")) : [];
// kinds that are not in the engine yet are listed in data/registry_items.json (objects, animals, motions made for the funny remix)
const itemsFile = path.join(root, "data/registry_items.json");
const items: Record<string, string[]> = fs.existsSync(itemsFile) ? JSON.parse(fs.readFileSync(itemsFile, "utf8")) : {};

const kinds: Record<string, string[]> = {
  character: Object.keys(cast), expression: Object.keys(EXPRESSIONS), clip: clips.ids(), set: sets.ids(), look: looks.ids(), effect: vfx.ids(),
  hair: [...HAIR_STYLES], torso: torsoKinds, sound: sfx, ...items,
};
/** lowercase, no accents, no separators: bananaPeel = banana_peel = "Banana Peel" */
const norm = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "");
const RULE = /^[a-z][a-zA-Z0-9]*$/; // lowerCamelCase, English, singular; other languages go in aliases
const all: { kind: string; id: string }[] = Object.entries(kinds).flatMap(([kind, ids]) => ids.map((id) => ({ kind, id })));
const words = (s: string) => s.replace(/([a-z0-9])([A-Z])/g, "$1 $2").toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
const meta = (k: string, id: string) => extra[`${k}:${id}`] ?? {};
const hay = (k: string, id: string) => [id, ...(meta(k, id).aliases ?? []), ...(meta(k, id).tags ?? [])];

const [cmd = "list", ...rest] = process.argv.slice(2);
if (cmd === "list") {
  for (const [k, ids] of Object.entries(kinds)) if (!rest[0] || rest[0] === k) console.log(`${k} (${ids.length}): ${ids.join(", ")}`);
} else if (cmd === "search") {
  const q = rest.join(" "), nq = norm(q), qw = words(q.replace(/\s+/g, " ")).length ? words(q) : [nq];
  const scored = all.map((e) => {
    let s = 0;
    for (const h of hay(e.kind, e.id)) { const nh = norm(h); if (nh === nq) s = Math.max(s, 100); else if (Math.min(nh.length, nq.length) >= 5 && (nh.includes(nq) || nq.includes(nh))) s = Math.max(s, 60); else if (qw.some((w) => w.length > 2 && (nh.includes(w) || words(h).some((x) => x === w)))) s = Math.max(s, 30); }
    return { ...e, s };
  }).filter((e) => e.s > 0).sort((a, b) => b.s - a.s).slice(0, 15);
  if (!scored.length) console.log(`nothing matches "${q}": it is new, and may be created (run: propose <kind> <id>)`);
  else for (const e of scored) console.log(`${e.s >= 100 ? "EXACT" : e.s >= 60 ? "close" : "maybe"}  ${e.kind}:${e.id}${(meta(e.kind, e.id).aliases ?? []).length ? `   aka ${(meta(e.kind, e.id).aliases ?? []).join(", ")}` : ""}`);
} else if (cmd === "check") {
  const bad: string[] = [], seen = new Map<string, string>();
  for (const { kind, id } of all) {
    if (!RULE.test(id) && kind !== "sound" && kind !== "look") // looks and sounds keep their older names (DAY_SUN, pop_soft); new ones follow the rule
       bad.push(`${kind}:${id} breaks the naming rule (lowerCamelCase, English, no separators)`);
    const n = norm(id), key = `${kind}:${n}`;
    if (seen.has(key)) bad.push(`${kind}:${id} duplicates ${seen.get(key)} once spelling is ignored`); else seen.set(key, `${kind}:${id}`);
  }
  for (const k of Object.keys(extra)) { const [kind, id] = k.split(":"); if (!kinds[kind]?.includes(id)) bad.push(`registry_aliases.json: ${k} names something that does not exist`); }
  if (bad.length) { console.log(bad.map((b) => "✗ " + b).join("\n")); console.log(`\n${bad.length} problem(s) in ${all.length} items`); process.exit(1); }
  console.log(`ok: ${all.length} items in ${Object.keys(kinds).length} kinds, no duplicates, names follow the rule`);
} else if (cmd === "propose") {
  const [kind, id] = rest;
  if (!kind || !id) { console.log("usage: propose <kind> <id>"); process.exit(1); }
  const problems: string[] = [];
  if (!RULE.test(id)) problems.push(`"${id}" breaks the naming rule: lowerCamelCase English, singular, no underscores or spaces (use data/registry_aliases.json for other languages)`);
  const n = norm(id), same = all.filter((e) => norm(e.id) === n), near = all.filter((e) => norm(e.id) !== n && (norm(e.id).includes(n) || n.includes(norm(e.id))) && Math.min(n.length, norm(e.id).length) >= 5);
  for (const e of same) problems.push(`collides with ${e.kind}:${e.id} (same name once spelling is ignored): reuse it`);
  for (const e of all) if (e.kind === kind && (meta(e.kind, e.id).aliases ?? []).some((a) => norm(a) === n)) problems.push(`"${id}" is already an alias of ${e.kind}:${e.id}`);
  if (problems.length) { console.log(problems.map((p) => "✗ " + p).join("\n")); process.exit(1); }
  console.log(`ok: ${kind}:${id} may be created`); if (near.length) console.log("but look at these near matches first: " + near.map((e) => `${e.kind}:${e.id}`).join(", "));
} else if (cmd === "gen") {
  const out = ["# Registry index (generated by `npx tsx scripts/registry.ts gen`; do not edit by hand)", "", `${all.length} items. Search before creating: \`npx tsx scripts/registry.ts search <words>\`. Naming: lowerCamelCase, English, singular; other languages go in \`data/registry_aliases.json\`.`, ""];
  for (const [k, ids] of Object.entries(kinds)) { out.push(`## ${k} (${ids.length})`, ""); out.push(ids.map((id) => { const a = meta(k, id).aliases; return "`" + id + "`" + (a?.length ? ` (${a.join(", ")})` : ""); }).join(", "), ""); }
  fs.writeFileSync(path.join(root, "docs/registry.md"), out.join("\n"));
  console.log("wrote docs/registry.md");
} else console.log("commands: list, search, check, propose, gen");
