"""Generate 2K crisp translucent holographic System HUD PNG textures for PLAYER 2 Cold Open."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\hud_textures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _font(size: int, bold: bool = True):
    paths = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\consolab.ttf"]
        if bold
        else [r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _draw_holo_frame(w: int, h: int, accent=(45, 220, 255), bg=(6, 22, 42, 165), border_w=8):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    pad = 24
    # Main translucent glass plate
    dr.rounded_rectangle([pad, pad, w - pad, h - pad], radius=22, fill=bg, outline=(*accent, 230), width=border_w)
    # Subtle horizontal scanlines
    for y in range(pad + 10, h - pad - 10, 8):
        dr.line([(pad + 8, y), (w - pad - 8, y)], fill=(*accent, 18), width=2)
    # Corner tech brackets (extra bright)
    bl = 58
    bw = 10
    col_b = (220, 252, 255, 255) if accent[2] > accent[0] else (255, 220, 225, 255)
    for (cx, cy, sx, sy) in [
        (pad - 4, pad - 4, 1, 1),
        (w - pad + 4, pad - 4, -1, 1),
        (pad - 4, h - pad + 4, 1, -1),
        (w - pad + 4, h - pad + 4, -1, -1),
    ]:
        dr.line([(cx, cy), (cx + sx * bl, cy)], fill=col_b, width=bw)
        dr.line([(cx, cy), (cx, cy + sy * bl)], fill=col_b, width=bw)
    return img, dr


def make_clock_panels():
    for sec in range(9, 3, -1):
        urgent = sec <= 5
        accent = (255, 65, 85) if urgent else (45, 225, 255)
        bg = (45, 8, 16, 175) if urgent else (6, 24, 48, 170)
        img, dr = _draw_holo_frame(1280, 560, accent=accent, bg=bg, border_w=10)
        # Header pill
        dr.rounded_rectangle([320, 58, 960, 134], radius=14, fill=(*accent, 48), outline=(*accent, 210), width=3)
        dr.text((640, 96), "FINAL QUEST  ·  ARENA LOCKED", fill=(235, 250, 255, 255), font=_font(38, True), anchor="mm")
        # Huge countdown digits with soft bloom shadow
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gdr = ImageDraw.Draw(glow)
        gdr.text((640, 305), f"00:0{sec}", fill=(*accent, 220), font=_font(240, True), anchor="mm")
        glow = glow.filter(ImageFilter.GaussianBlur(14))
        img = Image.alpha_composite(img, glow)
        dr = ImageDraw.Draw(img)
        dr.text((640, 305), f"00:0{sec}", fill=(255, 255, 255, 255), font=_font(240, True), anchor="mm")
        dr.text((640, 472), "WINNER STAYS   |   LOSER IS DELETED", fill=(255, 190, 195, 245), font=_font(34, True), anchor="mm")
        img.save(OUT_DIR / f"hud_clock_0{sec}.png")


def make_hp_panel():
    img, dr = _draw_holo_frame(960, 460, accent=(50, 220, 255), bg=(8, 20, 38, 180), border_w=8)
    dr.text((84, 88), "PLAYER 2 : BRIAN", fill=(230, 248, 255, 255), font=_font(50, True), anchor="lm")
    dr.rounded_rectangle([655, 58, 895, 118], radius=10, fill=(255, 45, 65, 225))
    dr.text((775, 88), "CRITICAL", fill=(255, 255, 255, 255), font=_font(36, True), anchor="mm")
    # HP Bar (1 / 100 sliver!)
    dr.text((84, 178), "HP", fill=(255, 90, 105, 255), font=_font(44, True), anchor="lm")
    dr.text((890, 178), "1 / 100", fill=(255, 90, 105, 255), font=_font(48, True), anchor="rm")
    dr.rounded_rectangle([84, 215, 890, 272], radius=12, fill=(25, 12, 18, 220), outline=(255, 70, 90, 220), width=4)
    # Tiny glowing 1% red bar
    dr.rounded_rectangle([90, 221, 114, 266], radius=6, fill=(255, 50, 70, 255))
    # Status footer
    dr.line([(84, 315), (890, 315)], fill=(50, 220, 255, 120), width=3)
    dr.text((84, 368), "STATUS: DELETION IN PROGRESS...", fill=(120, 235, 255, 255), font=_font(36, True), anchor="lm")
    img.save(OUT_DIR / "hud_hp_critical.png")


def make_warning_popup():
    img, dr = _draw_holo_frame(1180, 480, accent=(45, 225, 255), bg=(6, 22, 46, 195), border_w=10)
    # Alert header bar
    dr.rounded_rectangle([58, 56, 1122, 134], radius=12, fill=(45, 225, 255, 55), outline=(140, 245, 255, 220), width=3)
    dr.text((590, 95), "[!]  SYSTEM FRIENDLY REMINDER", fill=(255, 255, 255, 255), font=_font(42, True), anchor="mm")
    dr.text((590, 235), "THE LOSER WILL BE", fill=(220, 245, 255, 255), font=_font(54, True), anchor="mm")
    # Glowing red DELETED
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gdr = ImageDraw.Draw(glow)
    gdr.text((590, 326), "DELETED.", fill=(255, 45, 65, 235), font=_font(104, True), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, glow)
    dr = ImageDraw.Draw(img)
    dr.text((590, 326), "DELETED.", fill=(255, 115, 125, 255), font=_font(104, True), anchor="mm")
    dr.text((590, 412), "Have a great day!  :)", fill=(160, 240, 255, 240), font=_font(34, False), anchor="mm")
    img.save(OUT_DIR / "hud_warning_deleted.png")


def make_title_card():
    img, dr = _draw_holo_frame(1600, 680, accent=(55, 225, 255), bg=(5, 14, 32, 200), border_w=12)
    dr.text((800, 125), "EMPIRE STUDIOS ORIGINAL SERIES", fill=(252, 190, 40, 255), font=_font(42, True), anchor="mm")
    # Giant glowing PLAYER 2
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gdr = ImageDraw.Draw(glow)
    gdr.text((800, 330), "PLAYER 2", fill=(40, 215, 255, 240), font=_font(235, True), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img, glow)
    dr = ImageDraw.Draw(img)
    dr.text((800, 330), "PLAYER 2", fill=(255, 255, 255, 255), font=_font(235, True), anchor="mm")
    # Subtitle bar
    dr.rounded_rectangle([390, 505, 1210, 588], radius=14, fill=(45, 225, 255, 48), outline=(90, 235, 255, 230), width=4)
    dr.text((800, 546), "EPISODE 1  ·  THE WEAKEST NPC", fill=(230, 250, 255, 255), font=_font(42, True), anchor="mm")
    img.save(OUT_DIR / "hud_title_player2.png")


if __name__ == "__main__":
    make_clock_panels()
    make_hp_panel()
    make_warning_popup()
    make_title_card()
    print("[hud] generated all holographic PNGs in", OUT_DIR)
