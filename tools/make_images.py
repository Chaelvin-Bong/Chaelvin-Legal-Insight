#!/usr/bin/env python3
"""Generate the few images the site actually needs.

Only three things are produced:
  * the author photo in two sizes,
  * favicons derived from the existing logo,
  * dark, typographic Open Graph cards.

There are no cover images, thumbnails, or posters.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT
OUT_IMG = ROOT / "assets" / "img"
OUT_OG = ROOT / "assets" / "og"
OUT_IMG.mkdir(parents=True, exist_ok=True)
OUT_OG.mkdir(parents=True, exist_ok=True)

# Social cards follow the dark editorial palette from style.css.
BG = (12, 13, 11)
BG_2 = (20, 23, 19)
CREAM = (242, 239, 230)
TEXT_SOFT = (221, 217, 204)
MUTED = (164, 162, 150)
FAINT = (122, 120, 109)
RULE = (48, 50, 43)
GOLD = (198, 161, 91)

# Favicons keep the warm paper mark so the logo stays legible on any tab bar.
PAPER = (245, 241, 232)

F_SERIF = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Regular.ttf"
F_SERIF_M = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Medium.ttf"
F_SERIF_SB = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-SemiBold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Regular.ttf"
F_SANS_M = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Medium.ttf"
F_SANS_SB = "/usr/share/fonts/truetype/inter-zorin-os/Inter-SemiBold.ttf"

ARTICLES = [
    ("tanggung-jawab-parkiran-sekolah-swasta", "Perlindungan Konsumen", "11 Agustus 2026",
     "Apakah Sekolah Swasta Wajib Bertanggung Jawab Apabila Terjadi Kehilangan di Area Parkiran Sekolah?"),
    ("promo-terbatas-perlindungan-konsumen", "Perlindungan Konsumen", "09 Agustus 2026",
     "Promosi Harga Khusus dalam E-Commerce Ditinjau dari Pasal 12 UU Perlindungan Konsumen"),
    ("kebocoran-data-pendidikan", "Data Pribadi", "13 Juli 2026",
     "UU Perlindungan Data Pribadi: Mengapa Kebocoran Data Pendidikan Masih Terus Terjadi?"),
    ("kecelakaan-kai-green-sm-bekasi-timur", "Hukum Perdata", "05 Mei 2026",
     "Aktifitas Pada Area Rel Kereta Api: Analisa Kasus Kecelakaan KAI dan Green SM"),
    ("kekerasan-anak-daycare-little-aresha-jogja", "Hukum Pidana", "30 April 2026",
     "Kekerasan Terhadap Anak Kecil di Daycare Little Aresha Jogja"),
    ("pembajakan-byon-combat-showbiz-vol-5", "Hak Cipta", "23 Maret 2026",
     "Penayangan Ulang Byon Combat Showbiz Vol 5: Sengketa Hak Cipta dalam Industri Kreatif Digital"),
]


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def tracked(d: ImageDraw.ImageDraw, xy, text, fnt, fill, tracking=0.0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + tracking
    return x


def wrap(d: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    lines: list[str] = []
    line = ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if d.textlength(test, font=fnt) <= max_w:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit_title(d: ImageDraw.ImageDraw, text: str, max_w: int, max_lines: int = 4):
    """Return (font, lines) at the largest size that still fits."""
    for size in range(62, 35, -2):
        fnt = font(F_SERIF_SB, size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= max_w for l in lines):
            return fnt, lines
    fnt = font(F_SERIF_SB, 36)
    return fnt, wrap(d, text, fnt, max_w)


def canvas() -> Image.Image:
    """Dark ink canvas with a soft brass glow and hairline grid."""
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        colour = tuple(int(BG[i] + (BG_2[i] - BG[i]) * t) for i in range(3))
        d.line((0, y, w, y), fill=colour)

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = int(w * 0.82), int(h * 0.72)
    for r in range(520, 0, -8):
        alpha = int(15 * (1 - r / 520))
        gd.ellipse((cx - r, cy - int(r * 0.72), cx + r, cy + int(r * 0.72)),
                   fill=GOLD + (alpha,))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")

    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, w, 60):
        gd.line((x, 0, x, h), fill=(242, 239, 230, 5))
    for y in range(0, h, 60):
        gd.line((0, y, w, y), fill=(242, 239, 230, 5))
    return Image.alpha_composite(img.convert("RGBA"), grid).convert("RGB")


def masthead(d: ImageDraw.ImageDraw, right: str = "") -> None:
    tracked(d, (76, 60), "CHAELVIN BONG", font(F_SANS_SB, 19), CREAM, 2.6)
    if right:
        d.text((1124 - d.textlength(right, font=font(F_SANS, 17)), 63), right,
               font=font(F_SANS, 17), fill=FAINT)
    d.line((76, 104, 1124, 104), fill=RULE, width=1)


def make_article_og(slug: str, category: str, date: str, title: str) -> None:
    img = canvas()
    d = ImageDraw.Draw(img)
    masthead(d, "CATATAN HUKUM")

    tracked(d, (76, 142), category.upper(), font(F_SANS_SB, 18), GOLD, 2.2)

    fnt, lines = fit_title(d, title, 1010, 4)
    line_h = int(fnt.size * 1.2)
    y = 208
    for line in lines:
        d.text((76, y), line, font=fnt, fill=CREAM)
        y += line_h

    d.line((76, 524, 1124, 524), fill=RULE, width=1)
    d.text((76, 548), "Chaelvin Bong", font=font(F_SANS_SB, 19), fill=TEXT_SOFT)
    d.text((286, 549), "·  " + date, font=font(F_SANS, 18), fill=MUTED)
    domain = "chaelvinlegally.web.id"
    d.text((1124 - d.textlength(domain, font=font(F_SANS, 18)), 549), domain,
           font=font(F_SANS, 18), fill=FAINT)

    img.save(OUT_OG / f"{slug}.jpg", "JPEG", quality=90, optimize=True, progressive=True)


def make_home_og() -> None:
    img = canvas()
    d = ImageDraw.Draw(img)

    d.text((880, 96), "§", font=font(F_SERIF_SB, 420), fill=(43, 40, 31))
    masthead(d, "BLOG HUKUM INDEPENDEN")

    d.text((76, 150), "Analisa Hukum", font=font(F_SERIF_SB, 66), fill=CREAM)
    d.text((76, 222), "Bersama", font=font(F_SERIF_I, 58), fill=CREAM)
    d.text((76, 292), "Chaelvin Bong", font=font(F_SERIF_SB, 66), fill=GOLD)

    d.text((76, 402), "Hukum perdata, pidana, hak cipta, dan isu sehari-hari.",
           font=font(F_SANS, 24), fill=MUTED)
    d.text((76, 438), "Ditulis dengan bahasa yang dipakai sendiri.",
           font=font(F_SANS, 24), fill=MUTED)

    d.line((76, 524, 1124, 524), fill=RULE, width=1)
    d.text((76, 548), "chaelvinlegally.web.id", font=font(F_SANS_SB, 19), fill=CREAM)

    img.save(OUT_OG / "home.jpg", "JPEG", quality=90, optimize=True, progressive=True)


def optimize_photo() -> None:
    src = SRC / "foto" / "20260425_122106.jpg"
    im = Image.open(src).convert("RGB")
    im.thumbnail((900, 1400), Image.LANCZOS)
    im.save(OUT_IMG / "profile-800.webp", "WEBP", quality=86, method=6)
    small = im.copy()
    small.thumbnail((400, 640), Image.LANCZOS)
    small.save(OUT_IMG / "profile-400.webp", "WEBP", quality=84, method=6)


def make_icons() -> None:
    logo = Image.open(SRC / "foto" / "Desain tanpa judul (1).png").convert("RGB")
    gray = logo.convert("L")
    mask = gray.point(lambda v: 255 if v < 235 else 0)
    bbox = mask.getbbox()
    if bbox:
        pad = 40
        bbox = (
            max(0, bbox[0] - pad), max(0, bbox[1] - pad),
            min(logo.width, bbox[2] + pad), min(logo.height, bbox[3] + pad),
        )
        logo = logo.crop(bbox)

    def icon(size: int) -> Image.Image:
        canvas_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(canvas_img)
        d.rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.22),
                            fill=PAPER + (255,))
        inner = logo.copy()
        inner.thumbnail((int(size * 0.72), int(size * 0.72)), Image.LANCZOS)
        canvas_img.paste(inner, ((size - inner.width) // 2, (size - inner.height) // 2))
        return canvas_img

    for size in (32, 180, 192, 512):
        img = icon(size)
        name = "apple-touch-icon.png" if size == 180 else f"favicon-{size}.png"
        img.save(OUT_IMG / name, "PNG", optimize=True)


def main() -> None:
    optimize_photo()
    make_icons()
    make_home_og()
    for slug, category, date, title in ARTICLES:
        make_article_og(slug, category, date, title)
    print(f"images: profile, icons, {len(ARTICLES) + 1} social cards")


if __name__ == "__main__":
    main()
