"""Stitch crisp high-resolution review contact sheets covering ALL of Episode 1."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1")
BOARDS = PROJ / "boards"


def make_sheet(out_path: Path, title: str, items: list[tuple[str, Path]], cols: int = 4, tile_w: int = 640, tile_h: int = 360):
    valid = [(lbl, p) for lbl, p in items if p.exists()]
    if not valid:
        print(f"SKIP {out_path.name}: no files")
        return
    rows = (len(valid) + cols - 1) // cols
    header_h = 56
    pad = 12
    label_h = 30
    W = cols * (tile_w + pad) + pad
    H = header_h + rows * (tile_h + label_h + pad) + pad
    canvas = Image.new("RGB", (W, H), (14, 16, 22))
    draw = ImageDraw.Draw(canvas)
    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 28)
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 19)
    except Exception:
        font_title = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    draw.rectangle([0, 0, W, header_h], fill=(22, 26, 38))
    draw.text((18, 12), title, fill=(100, 235, 255), font=font_title)

    for i, (lbl, p) in enumerate(valid):
        r, c = divmod(i, cols)
        x = pad + c * (tile_w + pad)
        y = header_h + pad + r * (tile_h + label_h + pad)
        im = Image.open(p).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(24, 28, 40))
        draw.text((x + 10, y + tile_h + 4), lbl, fill=(235, 242, 255), font=font_lbl)

    canvas.save(out_path, optimize=True)
    print(f"SAVED {out_path.name} ({len(valid)} tiles, {W}x{H})")


def collect_block(prefix: str, tag: str) -> list[tuple[str, Path]]:
    files = sorted(BOARDS.glob(f"{prefix}_f*.png"))
    return [(f"{tag} | {p.stem}", p) for p in files]


def main():
    make_sheet(
        PROJ / "ep1_review_sheet_b1_b2.png",
        "EPISODE 1 REVIEW (1/4) — BLOCK 1: ROPE BOY + BLOCK 2: THE EXPLOIT",
        collect_block("b1", "B1") + collect_block("b2", "B2"),
        cols=4,
    )
    make_sheet(
        PROJ / "ep1_review_sheet_b3_b4.png",
        "EPISODE 1 REVIEW (2/4) — BLOCK 3: LEVEL 33 + BLOCK 4: FINE PRINT",
        collect_block("b3", "B3") + collect_block("b4", "B4"),
        cols=4,
    )
    make_sheet(
        PROJ / "ep1_review_sheet_b5_b7.png",
        "EPISODE 1 REVIEW (3/4) — BLOCK 5: PAYBACK + BLOCK 6: SAME QUEST + BLOCK 7: ZERO PERCENT",
        collect_block("b5", "B5") + collect_block("b6", "B6") + collect_block("b7", "B7"),
        cols=4,
    )
    make_sheet(
        PROJ / "ep1_review_sheet_b8_b9.png",
        "EPISODE 1 REVIEW (4/4) — BLOCK 8: DIVIDE BY ZERO (CLIMAX) + BLOCK 9: PLAYER ZERO",
        collect_block("b8", "B8") + collect_block("b9", "B9"),
        cols=4,
    )


if __name__ == "__main__":
    main()
