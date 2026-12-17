"""Generate ultra-crisp 2D textures for Empire Cinema 2.0 (faces, ES monogram, denim jeans, plaid, signs).
Rendered at 2x supersampling and downsampled with LANCZOS for razor-sharp antialiasing.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
FACES_DIR = BASE / "cast" / "faces"
CAST_TEX_DIR = BASE / "cast" / "textures"
SET_TEX_DIR = BASE / "sets" / "textures"
for d in (FACES_DIR, CAST_TEX_DIR, SET_TEX_DIR):
    d.mkdir(parents=True, exist_ok=True)

INK = (15, 13, 18, 255)
WHITE = (255, 255, 255, 255)
MOUTH_DARK = (58, 14, 18, 255)
TONGUE = (242, 92, 108, 255)
SWEAT_FILL = (232, 246, 255, 255)


def load_bold_font(size: int):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_aa_canvas(w: int, h: int, bg=(0, 0, 0, 0)):
    return Image.new("RGBA", (w * 2, h * 2), bg)


def save_aa(im: Image.Image, path: Path):
    out = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    out.save(path)
    print(f"  [saved] {path.name} ({out.size[0]}x{out.size[1]})")


def draw_round_line(d: ImageDraw.ImageDraw, pts, width: int, fill=INK):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def draw_quad_curve(d, p0, p1, p2, width, fill=INK, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    draw_round_line(d, pts, width, fill)


def draw_face_base(kind: str):
    """Draw a 1024x1024 crisp anime/Roblox facial expression matching DailyRoblox polish."""
    S = 2048  # 2x supersampled
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    lw = int(S * 0.019)  # bold clean ink
    ex_l, ex_r = int(S * 0.34), int(S * 0.66)
    ey = int(S * 0.45)

    def draw_open_eye(cx, cy, rx, ry, pupil_r, look=(0, 0), lid_cut=0.0):
        # White sclera
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=WHITE, outline=INK, width=lw)
        # Pupil
        px, py = cx + look[0] * S, cy + look[1] * S
        d.ellipse([px - pupil_r, py - pupil_r, px + pupil_r, py + pupil_r], fill=INK)
        # Crisp white specular glint
        gr = max(10, int(pupil_r * 0.34))
        d.ellipse([px - pupil_r * 0.45 - gr, py - pupil_r * 0.45 - gr,
                   px - pupil_r * 0.45 + gr, py - pupil_r * 0.45 + gr], fill=WHITE)
        if lid_cut > 0:
            # Erase upper sclera and draw crisp flat upper eyelid (DailyRoblox smug/meh look!)
            cut_y = int(cy - ry + (2 * ry) * lid_cut)
            d.rectangle([cx - rx - lw, cy - ry - lw, cx + rx + lw, cut_y], fill=(0, 0, 0, 0))
            draw_round_line(d, [(cx - rx - lw * 0.25, cut_y), (cx + rx + lw * 0.25, cut_y)], int(lw * 1.15))

    def draw_brows(style: str):
        by = int(S * 0.31)
        bw = int(S * 0.09)
        if style == "happy":
            draw_quad_curve(d, (ex_l - bw, by + 18), (ex_l, by - 26), (ex_l + bw, by + 10), lw)
            draw_quad_curve(d, (ex_r - bw, by + 10), (ex_r, by - 26), (ex_r + bw, by + 18), lw)
        elif style == "confident":
            draw_quad_curve(d, (ex_l - bw, by + 16), (ex_l, by - 4), (ex_l + bw, by + 14), lw)
            draw_quad_curve(d, (ex_r - bw, by - 2), (ex_r, by - 36), (ex_r + bw, by + 6), lw)
        elif style == "worried":
            draw_quad_curve(d, (ex_l - bw, by + 26), (ex_l, by - 10), (ex_l + bw, by - 28), lw)
            draw_quad_curve(d, (ex_r - bw, by - 28), (ex_r, by - 10), (ex_r + bw, by + 26), lw)
        elif style == "smug":
            draw_round_line(d, [(ex_l - bw, by + 26), (ex_l + bw * 0.9, by + 18)], int(lw * 1.1))
            draw_round_line(d, [(ex_r - bw * 0.9, by + 10), (ex_r + bw, by + 18)], int(lw * 1.1))
        elif style == "flat":
            draw_round_line(d, [(ex_l - bw, by + 30), (ex_l + bw, by + 30)], int(lw * 1.1))
            draw_round_line(d, [(ex_r - bw, by + 30), (ex_r + bw, by + 30)], int(lw * 1.1))
        elif style == "laugh_brow":
            draw_quad_curve(d, (ex_l - bw, by + 28), (ex_l + 10, by - 18), (ex_l + bw * 0.9, by - 28), lw)
            draw_quad_curve(d, (ex_r - bw * 0.9, by - 28), (ex_r - 10, by - 18), (ex_r + bw, by + 28), lw)

    def draw_sweat_drop(cx, cy, scale=1.0):
        # Clean smooth anime/DailyRoblox glossy sweat drop on temple
        r = int(S * 0.044 * scale)
        pts = []
        steps = 48
        for i in range(steps):
            t = (i / steps) * 2 * math.pi
            # Classic teardrop parametric curve
            px = cx + math.sin(t) * (0.5 - 0.5 * math.cos(t)) ** 0.55 * r * 1.45
            py = cy + (-math.cos(t)) * r * 1.45
            pts.append((px, py))
        d.polygon(pts, fill=SWEAT_FILL)
        draw_round_line(d, pts + [pts[0]], int(lw * 0.68), INK)
        # Crisp white specular highlight inside drop
        d.ellipse([cx - int(r * 0.34), cy + int(r * 0.18), cx - int(r * 0.04), cy + int(r * 0.68)], fill=WHITE)

    if kind == "laugh":
        # Exact DailyRoblox > < squinted laughing eyes + big open laughing mouth with pink tongue!
        draw_brows("laugh_brow")
        # Left >
        draw_round_line(d, [(ex_l - 115, ey - 75), (ex_l + 85, ey - 8), (ex_l - 115, ey + 65)], int(lw * 1.15))
        draw_round_line(d, [(ex_l - 85, ey + 92), (ex_l + 65, ey + 92)], int(lw * 0.75))
        # Right <
        draw_round_line(d, [(ex_r + 115, ey - 75), (ex_r - 85, ey - 8), (ex_r + 115, ey + 65)], int(lw * 1.15))
        draw_round_line(d, [(ex_r - 65, ey + 92), (ex_r + 85, ey + 92)], int(lw * 0.75))
        # Big D mouth
        mx, my, mw, mh = S // 2, int(S * 0.68), int(S * 0.19), int(S * 0.13)
        # Mouth interior
        box = [mx - mw, my - mh, mx + mw, my + mh]
        d.chord(box, start=0, end=180, fill=MOUTH_DARK)
        # Top teeth strip
        d.rectangle([mx - mw + 16, my - 4, mx + mw - 16, my + 48], fill=WHITE)
        # Pink tongue at bottom
        d.ellipse([mx - int(mw * 0.56), my + 32, mx + int(mw * 0.56), my + mh + 26], fill=TONGUE, outline=INK, width=int(lw * 0.65))
        # Clip mouth bottom cleanly by redrawing outer contour
        d.chord(box, start=0, end=180, outline=INK, width=int(lw * 1.1))
        draw_round_line(d, [(mx - mw, my), (mx + mw, my)], int(lw * 1.1))

    elif kind == "happy":
        draw_brows("happy")
        draw_open_eye(ex_l, ey, int(S * 0.088), int(S * 0.095), int(S * 0.036))
        draw_open_eye(ex_r, ey, int(S * 0.088), int(S * 0.095), int(S * 0.036))
        mx, my, mw, mh = S // 2, int(S * 0.69), int(S * 0.165), int(S * 0.11)
        box = [mx - mw, my - mh, mx + mw, my + mh]
        d.chord(box, start=0, end=180, fill=MOUTH_DARK)
        d.rectangle([mx - mw + 14, my - 2, mx + mw - 14, my + 34], fill=WHITE)
        d.ellipse([mx - int(mw * 0.5), my + 30, mx + int(mw * 0.5), my + mh + 18], fill=TONGUE, outline=INK, width=int(lw * 0.6))
        d.chord(box, start=0, end=180, outline=INK, width=int(lw * 1.05))
        draw_round_line(d, [(mx - mw, my), (mx + mw, my)], int(lw * 1.05))

    elif kind == "smug_tongue":
        # Exact DailyRoblox taunting smug eyes + cheeky tongue sticking out!
        draw_brows("smug")
        draw_open_eye(ex_l, ey + 10, int(S * 0.09), int(S * 0.072), int(S * 0.03), look=(-0.015, 0.012), lid_cut=0.45)
        draw_open_eye(ex_r, ey + 10, int(S * 0.09), int(S * 0.072), int(S * 0.03), look=(-0.015, 0.012), lid_cut=0.45)
        # Cheeky curved open smile
        mx, my = S // 2, int(S * 0.69)
        mw = int(S * 0.145)
        # Dark smile crescent
        d.pieslice([mx - mw, my - 110, mx + mw, my + 85], 12, 168, fill=MOUTH_DARK, outline=INK, width=int(lw * 0.95))
        # Red/pink playful tongue poking out slightly to the right!
        tx, ty = mx + 26, my + 78
        d.ellipse([tx - 66, ty - 52, tx + 66, ty + 88], fill=TONGUE, outline=INK, width=int(lw * 0.58))
        draw_round_line(d, [(tx, ty - 6), (tx, ty + 48)], int(lw * 0.32))
        # Redraw top lip curve crisp over tongue root
        draw_quad_curve(d, (mx - mw - 6, my - 12), (mx, my + 34), (mx + mw + 6, my - 22), int(lw * 0.95))

    elif kind == "shock":
        # Instant bite shock: wide white eyes, tiny pinpoint pupils, worried brows, tense wavy mouth!
        draw_brows("worried")
        draw_open_eye(ex_l, ey, int(S * 0.098), int(S * 0.105), int(S * 0.022))
        draw_open_eye(ex_r, ey, int(S * 0.098), int(S * 0.105), int(S * 0.022))
        mx, my = S // 2, int(S * 0.72)
        pts = []
        for i in range(41):
            t = i / 40
            x = mx - int(S * 0.14) + t * int(S * 0.28)
            y = my + math.sin(t * math.pi * 4) * 26
            pts.append((x, y))
        draw_round_line(d, pts, int(lw * 1.15))

    elif kind == "meh":
        # Heavy deadpan unbothered eyes + slight frown
        draw_brows("flat")
        draw_open_eye(ex_l, ey + 15, int(S * 0.088), int(S * 0.068), int(S * 0.028), lid_cut=0.52)
        draw_open_eye(ex_r, ey + 15, int(S * 0.088), int(S * 0.068), int(S * 0.028), lid_cut=0.52)
        mx, my = S // 2, int(S * 0.72)
        draw_quad_curve(d, (mx - 170, my + 12), (mx, my - 24), (mx + 170, my + 18), int(lw * 1.05))

    elif kind == "smug_sweat":
        # Iconic punchline face: cool half-lidded smirk + white comic sweat drop!
        draw_brows("smug")
        draw_open_eye(ex_l, ey + 12, int(S * 0.092), int(S * 0.072), int(S * 0.03), look=(0.012, 0.01), lid_cut=0.46)
        draw_open_eye(ex_r, ey + 12, int(S * 0.092), int(S * 0.072), int(S * 0.03), look=(0.012, 0.01), lid_cut=0.46)
        mx, my = S // 2, int(S * 0.71)
        draw_quad_curve(d, (mx - 195, my - 10), (mx, my + 82), (mx + 205, my - 38), int(lw * 1.15))
        draw_sweat_drop(int(S * 0.80), int(S * 0.38), scale=1.08)

    elif kind == "confident":
        # Brian's iconic confident signature look (for turnaround & outdoor hero shots)
        draw_brows("confident")
        draw_open_eye(ex_l, ey, int(S * 0.092), int(S * 0.102), int(S * 0.042))
        draw_open_eye(ex_r, ey, int(S * 0.092), int(S * 0.102), int(S * 0.042))
        mx, my = S // 2, int(S * 0.71)
        draw_quad_curve(d, (mx - 165, my + 6), (mx + 15, my + 78), (mx + 190, my - 34), int(lw * 1.1))

    elif kind == "terrified":
        draw_brows("worried")
        draw_open_eye(ex_l, ey, int(S * 0.105), int(S * 0.112), int(S * 0.02))
        draw_open_eye(ex_r, ey, int(S * 0.105), int(S * 0.112), int(S * 0.02))
        mx, my = S // 2, int(S * 0.73)
        d.ellipse([mx - 155, my - 125, mx + 155, my + 125], fill=MOUTH_DARK, outline=INK, width=int(lw * 1.1))
        d.ellipse([mx - 85, my + 20, mx + 85, my + 115], fill=TONGUE, outline=INK, width=int(lw * 0.6))
        draw_sweat_drop(int(S * 0.82), int(S * 0.28), scale=1.1)

    save_aa(im, FACES_DIR / f"face_{kind}.png")


def generate_es_logo():
    """Bold golden ES monogram with dark bronze outline (canonical Empire Studios)."""
    W, H = 1024, 600
    im = new_aa_canvas(W, H)
    d = ImageDraw.Draw(im)
    font = load_bold_font(760)
    text = "ES"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (im.width - tw) // 2 - bbox[0]
    y = (im.height - th) // 2 - bbox[1]
    # Deep outline drop
    d.text((x + 14, y + 18), text, font=font, fill=(95, 55, 6, 255), stroke_width=44, stroke_fill=(95, 55, 6, 255))
    # Main gold fill with crisp bronze outline
    d.text((x, y), text, font=font, fill=(252, 178, 10, 255), stroke_width=32, stroke_fill=(118, 72, 3, 255))
    save_aa(im, CAST_TEX_DIR / "es_logo.png")


def generate_brian_jeans():
    """High-res dark charcoal-indigo denim with diagonal twill, pockets, brass button & golden stitches."""
    S = 1024
    im = Image.new("RGB", (S, S), (46, 50, 62))
    bump = Image.new("L", (S, S), 128)
    d = ImageDraw.Draw(im)
    db = ImageDraw.Draw(bump)

    # Diagonal twill weave
    for i in range(-S, S * 2, 5):
        c = (56, 61, 74) if (i // 5) % 2 == 0 else (38, 41, 52)
        d.line([(i, 0), (i - S, S)], fill=c, width=2)
        db.line([(i, 0), (i - S, S)], fill=152 if (i // 5) % 2 == 0 else 104, width=2)

    # Subtle thigh highlight gradient
    for y in range(S):
        for x_off in (S // 4, 3 * S // 4):
            pass
    grad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dg = ImageDraw.Draw(grad)
    dg.ellipse([80, 180, 440, 820], fill=(120, 130, 155, 36))
    dg.ellipse([580, 180, 940, 820], fill=(120, 130, 155, 36))
    grad = grad.filter(ImageFilter.GaussianBlur(48))
    im = Image.alpha_composite(im.convert("RGBA"), grad).convert("RGB")
    d = ImageDraw.Draw(im)

    # Waistband + golden double stitching
    gold = (224, 158, 48)
    d.rectangle([0, 0, S, 76], fill=(38, 42, 54))
    for sy in (14, 66, S - 46, S - 30):
        for x in range(8, S, 22):
            d.line([(x, sy), (x + 12, sy)], fill=gold, width=4)
            db.line([(x, sy), (x + 12, sy)], fill=235, width=4)

    # Curved front pockets
    for px0, sgn in ((20, 1), (S - 20, -1)):
        pts = []
        for k in range(25):
            a = (k / 24) * math.pi * 0.5
            x = px0 + sgn * math.sin(a) * 190
            y = 76 + math.cos(a) * 155
            pts.append((x, y))
        for k in range(0, len(pts) - 1, 2):
            d.line([pts[k], pts[k + 1]], fill=gold, width=5)
            db.line([pts[k], pts[k + 1]], fill=240, width=5)

    # Center fly seam + golden button
    d.line([(S // 2, 76), (S // 2, 260)], fill=(26, 28, 36), width=6)
    for y in range(86, 240, 20):
        d.line([(S // 2 + 16, y), (S // 2 + 16, y + 10)], fill=gold, width=4)
    d.ellipse([S // 2 - 20, 20, S // 2 + 20, 60], fill=(235, 175, 45), outline=(110, 74, 18), width=4)
    db.ellipse([S // 2 - 20, 20, S // 2 + 20, 60], fill=255)

    im.save(CAST_TEX_DIR / "brian_jeans_diffuse.png")
    bump.save(CAST_TEX_DIR / "brian_jeans_bump.png")
    print("  [saved] brian_jeans_diffuse.png & brian_jeans_bump.png")


def generate_fake_plaid():
    """Red/black flannel plaid for the prank fake arm."""
    S = 512
    im = Image.new("RGB", (S, S), (168, 22, 18))
    d = ImageDraw.Draw(im)
    for step in range(0, S, 64):
        d.rectangle([step, 0, step + 26, S], fill=(24, 16, 18))
        d.rectangle([0, step, S, step + 26], fill=(24, 16, 18))
        d.rectangle([step + 36, 0, step + 44, S], fill=(225, 58, 30))
        d.rectangle([0, step + 36, S, step + 44], fill=(225, 58, 30))
    im.save(CAST_TEX_DIR / "fake_plaid_sleeve.png")
    print("  [saved] fake_plaid_sleeve.png")


def generate_reptile_room_sign():
    """Crisp forest-green & gold REPTILE ROOM sign matching the reference set."""
    W, H = 2048, 512
    im = new_aa_canvas(W, H, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Dark emerald board with rounded corners & double gold border
    d.rounded_rectangle([18, 18, im.width - 18, im.height - 18], radius=95, fill=(14, 38, 18, 255), outline=(242, 198, 92, 255), width=26)
    d.rounded_rectangle([62, 62, im.width - 62, im.height - 62], radius=64, outline=(242, 198, 92, 255), width=14)
    font = load_bold_font(445)
    txt = "REPTILE ROOM"
    bbox = d.textbbox((0, 0), txt, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (im.width - tw) // 2 - bbox[0]
    y = (im.height - th) // 2 - bbox[1]
    d.text((x + 10, y + 12), txt, font=font, fill=(6, 16, 8, 220))
    d.text((x, y), txt, font=font, fill=(244, 202, 98, 255))
    save_aa(im, SET_TEX_DIR / "reptile_room_sign.png")


def generate_terrarium_backdrop():
    """Warm amber sandstone/desert dappled rock backdrop for the illuminated terrariums."""
    W, H = 1024, 512
    im = Image.new("RGB", (W, H), (225, 164, 92))
    d = ImageDraw.Draw(im)
    # Soft layered canyon hills / warm dappled blobs
    for y in range(H):
        t = y / H
        r = int(248 - t * 68)
        g = int(192 - t * 72)
        b = int(112 - t * 52)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # Organic warm shadow patches like foliage/rock dappling inside terrarium
    import random
    rng = random.Random(42)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    for _ in range(36):
        cx, cy = rng.randint(0, W), rng.randint(40, H - 60)
        rx, ry = rng.randint(55, 180), rng.randint(18, 48)
        col = (145, 92, 42, rng.randint(55, 110))
        do.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(14))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    im.save(SET_TEX_DIR / "terrarium_backdrop.png")
    print("  [saved] terrarium_backdrop.png")


if __name__ == "__main__":
    print("Generating Empire Cinema 2.0 2D textures & expressions...")
    for f in ("laugh", "happy", "smug_tongue", "shock", "meh", "smug_sweat", "confident", "terrified"):
        draw_face_base(f)
    generate_es_logo()
    generate_brian_jeans()
    generate_fake_plaid()
    generate_reptile_room_sign()
    generate_terrarium_backdrop()
    print("ALL 2D ASSETS GENERATED!")
