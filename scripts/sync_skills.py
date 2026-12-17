"""Sync Empire Studios video skills (Gemini .agents, Claude .claude, GPT .codex, and repo skills/)
and ensure the Empire Cinema Graphics standard is at the top of lab/lessons.md.
"""
import shutil
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
MASTER = Path.home() / ".agents" / "skills"
CINEMA_DOC = STUDIO / "docs" / "empire-cinema-graphics.md"
REF_LOOP = MASTER / "empire-studios-funny-remix" / "references" / "refinement-loop.md"


def update_lessons():
    lf = STUDIO / "lab" / "lessons.md"
    txt = lf.read_text(encoding="utf-8")
    marker = "Empire Cinema Graphics Upgrade"
    if marker in txt:
        print("lab/lessons.md already has Empire Cinema entry")
        return
    block = (
        "## Open\n\n"
        'From "Empire Cinema Graphics Upgrade" (2026-12-14 — MANDATORY STANDARD FOR ALL FUTURE VIDEOS):\n'
        "- **Use `CINEMA_*` looks (`CINEMA_DAY`, `CINEMA_LIVING`, `CINEMA_INDOOR`, `CINEMA_SUNSET`, `CINEMA_NIGHT`) on every new video** "
        "(Shorts, Historinhas, and Long Videos): they activate procedural PMREM HDRI (`src/engine/looks/env.ts`), Blender `AgX` tone mapping, "
        "3-point cinema lighting, tight GTAO, and `cinemaAvatar: true` (velvety skin + twill fabric PBR preserving canonical character colors). "
        "Full guide: `docs/empire-cinema-graphics.md`.\n"
        "- **Every new set must use paired PBR maps (`src/engine/tex/pbr.ts`) and sculpted foliage/architecture (`src/engine/sets/cinemaProps.ts`):** "
        "no faceted icosahedron trees, no neon-lime grass, no flat untextured walls/floors, always deep window reveals + trims + 3 depth layers + angled sunlight shadows.\n"
        "- **Avoid washed-out `AgX` renders:** keep `env.intensity` 0.30-0.46, `hemi` 0.28-0.44, `bloom.threshold >= 1.12`, "
        "and NEVER use pure white `sheenColor` on dark cloth (match sheen tint to the fabric's own hue).\n\n"
    )
    if "## Open\r\n\r\n" in txt:
        txt = txt.replace("## Open\r\n\r\n", block.replace("\n", "\r\n"), 1)
    elif "## Open\n\n" in txt:
        txt = txt.replace("## Open\n\n", block, 1)
    else:
        txt = txt.replace("## Open", block.rstrip(), 1)
    lf.write_text(txt, encoding="utf-8")
    print("updated lab/lessons.md")


def sync_all():
    shutil.copy2(REF_LOOP, STUDIO / "docs" / "refinement-loop.md")
    for sk in ["empire-studios-funny-remix", "empire-studios-story-video"]:
        shutil.copy2(CINEMA_DOC, MASTER / sk / "references" / "cinema-graphics.md")
        dst_ref = MASTER / sk / "references" / "refinement-loop.md"
        if dst_ref.resolve() != REF_LOOP.resolve():
            shutil.copy2(REF_LOOP, dst_ref)

    targets = [
        Path.home() / ".claude" / "skills",
        Path.home() / ".codex" / "skills",
        STUDIO / "skills",
    ]
    files = ["SKILL.md", "references/refinement-loop.md", "references/cinema-graphics.md"]
    for t in targets:
        for sk in ["empire-studios-funny-remix", "empire-studios-story-video"]:
            for rel in files:
                src = MASTER / sk / rel
                dst = t / sk / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            if sk == "empire-studios-funny-remix":
                shutil.copy2(
                    MASTER / sk / "references" / "lessons.md",
                    t / sk / "references" / "lessons.md",
                )
        print("synced ->", t)


if __name__ == "__main__":
    update_lessons()
    sync_all()
