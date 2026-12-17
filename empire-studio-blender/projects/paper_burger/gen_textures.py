"""Compose every 2D texture of the paper_burger short (CPU, Pillow only).
Run with the studio venv:  empire-studio/.venv/Scripts/python gen_textures.py
Needs textures/burger_photo.png (render_burger_photo.py).
Writes into textures/: poster_full.png, poster_hole.png, burger_cutout.png, card_whole.png, card_bitten.png,
open_sign.png and layout.json (poster geometry used by build_burger_stand.py / animate_burger.py).
"""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = Path(__file__).parent
TEX = HERE / "textures"
FONTS = Path(r"C:\Windows\Fonts")
IMPACT = str(FONTS / "impact.ttf")
ARIAL_BLACK = str(FONTS / "ariblk.ttf")
ARIAL_BOLD = str(FONTS / "arialbd.ttf")

photo_full = Image.open(TEX / "burger_photo.png").convert("RGBA")
photo = photo_full.crop(photo_full.getbbox())  # tight crop of the burger

PW, PH = 1024, 1500  # poster pixels (physical poster 1.25 m x 1.83 m)
POSTER_M = (1.25, 1.83)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_outline(draw, xy, text, fnt, fill, outline, width, anchor="mm"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor, stroke_width=width, stroke_fill=outline)


def poster(hole: bool):
    img = Image.new("RGBA", (PW, PH), (255, 190, 40, 255))
    d = ImageDraw.Draw(img)
    # sunburst rays
    cx, cy = PW // 2, int(PH * 0.55)
    n = 28
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 0.5) / n
        col = (255, 120, 25, 255) if i % 2 == 0 else (255, 205, 60, 255)
        d.polygon([(cx, cy), (cx + 2400 * math.cos(a0), cy + 2400 * math.sin(a0)), (cx + 2400 * math.cos(a1), cy + 2400 * math.sin(a1))], fill=col)
    # vignette
    vig = Image.new("L", (PW, PH), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse((-PW * 0.2, -PH * 0.05, PW * 1.2, PH * 1.1), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (PW, PH), (170, 40, 10, 255))
    img = Image.composite(img, dark, vig)
    d = ImageDraw.Draw(img)
    # NEW! tilted
    newl = Image.new("RGBA", (330, 150), (0, 0, 0, 0))
    nd = ImageDraw.Draw(newl)
    text_outline(nd, (165, 75), "NEW!", font(IMPACT, 96), (215, 20, 20, 255), (255, 255, 255, 255), 6)
    newl = newl.rotate(8, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(newl, (40, 70))
    # headline
    text_outline(d, (PW // 2 + 90, 190), "MEGA", font(IMPACT, 250), (250, 245, 235, 255), (150, 20, 15, 255), 12)
    text_outline(d, (PW // 2 + 10, 420), "BURGER", font(IMPACT, 250), (250, 245, 235, 255), (150, 20, 15, 255), 12)
    # burger art
    bw = 860
    bh = int(photo.height * bw / photo.width)
    art = photo.resize((bw, bh), Image.LANCZOS)
    bx, by = (PW - bw) // 2, 600
    if hole:
        sil = Image.new("RGBA", art.size, (14, 8, 6, 255))
        sil.putalpha(art.getchannel("A"))
        sil = sil.filter(ImageFilter.GaussianBlur(1.2))
        shadow = sil.filter(ImageFilter.GaussianBlur(10))
        img.alpha_composite(shadow, (bx + 6, by + 6))
        img.alpha_composite(sil, (bx, by))
    else:
        sh = Image.new("RGBA", art.size, (60, 20, 0, 150))
        sh.putalpha(ImageChops.multiply(art.getchannel("A"), Image.new("L", art.size, 120)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (bx + 10, by + 16))
        img.alpha_composite(art, (bx, by))
    # price ribbon
    ry = 1190
    d.polygon([(110, ry), (PW - 110, ry), (PW - 80, ry + 60), (PW - 110, ry + 120), (110, ry + 120), (80, ry + 60)], fill=(255, 225, 20, 255), outline=(160, 20, 10, 255))
    d.line([(110, ry), (PW - 110, ry), (PW - 80, ry + 60), (PW - 110, ry + 120), (110, ry + 120), (80, ry + 60), (110, ry)], fill=(160, 20, 10, 255), width=6)
    text_outline(d, (PW // 2, ry + 62), "ONLY $4.99", font(IMPACT, 108), (215, 20, 20, 255), (255, 255, 255, 0), 0)
    d.text((PW // 2, 1370), "BIG BUN BURGERS", font=font(ARIAL_BLACK, 40), fill=(255, 245, 225, 255), anchor="mm")
    d.text((PW // 2, 1425), "*Poster not included", font=font(ARIAL_BOLD, 28), fill=(255, 235, 200, 230), anchor="mm")
    return img, (bx, by, bw, bh)


full, (bx, by, bw, bh) = poster(False)
hole, _ = poster(True)
full.convert("RGB").save(TEX / "poster_full.png")
hole.convert("RGB").save(TEX / "poster_hole.png")

# Cutout that peels off the poster (exact same size and place as the printed burger)
art = photo.resize((bw, bh), Image.LANCZOS)
art.save(TEX / "burger_cutout.png")

layout = {
    "poster_px": [PW, PH],
    "poster_m": list(POSTER_M),
    "burger_px": [bx, by, bw, bh],
    # centre of the burger on the poster, in metres from the poster centre (x right, z up)
    "burger_center_m": [((bx + bw / 2) - PW / 2) / PW * POSTER_M[0], -((by + bh / 2) - PH / 2) / PH * POSTER_M[1]],
    "burger_size_m": [bw / PW * POSTER_M[0], bh / PH * POSTER_M[1]],
}
(TEX / "layout.json").write_text(json.dumps(layout, indent=2), encoding="utf-8")


# Printed paper card: the burger photo in a flat card; bitten version has scalloped bite marks with a white paper edge
def card(bitten: bool):
    cw = 1000
    ch = int(photo.height * cw / photo.width)
    art = photo.resize((cw, ch), Image.LANCZOS)
    pad = 40
    canvas = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    canvas.alpha_composite(art, (pad, pad))
    if bitten:
        mask = Image.new("L", canvas.size, 255)
        md = ImageDraw.Draw(mask)
        # three overlapping bite circles on the top-right corner
        for (x, y, r) in [(0.80, 0.18, 150), (0.93, 0.34, 120), (0.67, 0.28, 105)]:
            md.ellipse((canvas.width * x - r, canvas.height * y - r, canvas.width * x + r, canvas.height * y + r), fill=0)
        alpha = ImageChops.multiply(canvas.getchannel("A"), mask)
        # white paper rim just inside the bite
        eroded = alpha.filter(ImageFilter.MinFilter(25))
        rim = ImageChops.subtract(alpha, eroded)
        rim = ImageChops.multiply(rim, ImageChops.invert(ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(3)))))
        white = Image.new("RGBA", canvas.size, (246, 244, 238, 255))
        out = canvas.copy()
        out.putalpha(alpha)
        # only paint the rim along the bite (where mask is 0 nearby)
        near_bite = ImageChops.invert(mask).filter(ImageFilter.MaxFilter(27))
        rim = ImageChops.multiply(rim, near_bite)
        out = Image.composite(white, out, rim).copy()
        out.putalpha(alpha)
        return out
    return canvas


card(False).save(TEX / "card_whole.png")
card(True).save(TEX / "card_bitten.png")

# Neon OPEN sign (emissive)
sign = Image.new("RGBA", (512, 256), (8, 8, 10, 255))
sd = ImageDraw.Draw(sign)
sd.rounded_rectangle((12, 12, 500, 244), radius=34, outline=(255, 70, 110, 255), width=10)
sd.text((256, 128), "OPEN", font=font(ARIAL_BLACK, 120), fill=(255, 90, 130, 255), anchor="mm")
sign.convert("RGB").save(TEX / "open_sign.png")
print("textures ok:", sorted(p.name for p in TEX.glob("*.png")))
print(json.dumps(layout))
