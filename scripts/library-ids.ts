// Prints the ids the engine knows, for scripts/build_library.py (the library reads its lists from the code through this)
import { clips } from "../src/engine/anim/clips";
import { EXPRESSIONS } from "../src/engine/avatar/faces";
import { sets } from "../src/engine/sets";
import { looks } from "../src/engine/looks";
import { vfx } from "../src/engine/vfx";
import { characterDef, HAIR_STYLES } from "../src/schema/cast";
const torso: any = (characterDef as any).shape.outfit.shape.torso;
const periods = Object.fromEntries(clips.ids().map((c) => [c, clips.get(c).loop ? clips.get(c).period : 0]));
console.log(JSON.stringify({ expressions: Object.keys(EXPRESSIONS), clips: clips.ids(), periods, sets: sets.ids(), looks: looks.ids(), vfx: vfx.ids(), hair: [...HAIR_STYLES], torso: torso.options.map((o: any) => o.shape.kind.value) }));
