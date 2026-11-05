#!/usr/bin/env python3
"""Generate optimised images, social cards, and icons for the v2 site."""
from __future__ import annotations

import re
import struct
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT  # media still lives in the repo root
OUT_IMG = ROOT / "assets" / "img"
OUT_OG = ROOT / "assets" / "og"
OUT_IMG.mkdir(parents=True, exist_ok=True)
OUT_OG.mkdir(parents=True, exist_ok=True)

BG = (12, 13, 11)
BG_2 = (20, 23, 19)
GOLD = (198, 161, 91)
GOLD_SOFT = (198, 161, 91)
CREAM = (242, 239, 230)
MUTED = (150, 149, 138)

F_SERIF = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Regular.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/gelasio-zorin-os/Gelasio-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Regular.ttf"
F_SANS_M = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Medium.ttf"
F_SANS_SB = "/usr/share/fonts/truetype/inter-zorin-os/Inter-SemiBold.ttf"
F_SANS_B = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Bold.ttf"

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


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_tracked(d: ImageDraw.ImageDraw, xy, text, fnt, fill, tracking=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + tracking
    return x


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, line = [], ""
    for w in words:
        test = f"{line} {w}".strip()
        if d.textlength(test, font=fnt) <= max_w:
            line = test
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def base_canvas(w=1200, h=630):
    img = Image.new("RGB", (w, h), BG)
    # vertical gradient
    grad = Image.new("L", (1, h))
    for y in range(h):
        grad.putpixel((0, y), int(16 * (y / h)))
    grad = grad.resize((w, h))
    img = Image.composite(Image.new("RGB", (w, h), BG_2), img, grad)

    # soft brass glow, lower right
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = int(w * 0.82), int(h * 0.72)
    for r in range(520, 0, -8):
        a = int(15 * (1 - r / 520))
        gd.ellipse((cx - r, cy - int(r * 0.72), cx + r, cy + int(r * 0.72)),
                   fill=(GOLD[0], GOLD[1], GOLD[2], a))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")

    # hairline grid
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, w, 60):
        gd.line((x, 0, x, h), fill=(242, 239, 230, 5))
    for y in range(0, h, 60):
        gd.line((0, y, w, y), fill=(242, 239, 230, 5))
    img = Image.alpha_composite(img.convert("RGBA"), grid).convert("RGB")
    return img


def brand(d, w, h, small=False):
    size = 20 if small else 24
    x = 84
    y = h - (66 if small else 78)
    d.rectangle((x, y + 6, x + 26, y + 8), fill=GOLD)
    draw_tracked(d, (x + 40, y), "CHAELVIN", font(F_SANS_SB, size), CREAM, 3)
    d.text((x + 40 + 118, y - 1), "Legally", font=font(F_SERIF_I, size + 6), fill=GOLD)


def make_cover(slug: str, category: str, number: int) -> None:
    img = base_canvas()
    d = ImageDraw.Draw(img)

    # frame
    d.rectangle((40, 40, 1160, 590), outline=(242, 239, 230, 24), width=1)

    # top label
    draw_tracked(d, (84, 78), "CHAELVIN LEGALLY", font(F_SANS_M, 18), MUTED, 4)
    d.line((84, 112, 214, 112), fill=GOLD, width=2)

    # category
    cf = font(F_SANS_SB, 30)
    d.text((84, 148), category.upper(), font=cf, fill=GOLD)

    # giant numeral
    nf = font(F_SERIF_B, 360)
    txt = f"{number:02d}"
    tw = d.textlength(txt, font=nf)
    d.text((1160 - tw - 70, 630 - 360 - 35), txt, font=nf, fill=(198, 161, 91, 255))
    # dark overlay on numeral for depth
    num = Image.new("RGBA", img.size, (0, 0, 0, 0))
    nd = ImageDraw.Draw(num)
    nd.rectangle((0, 0, img.width, img.height), fill=None)

    # decorative rules
    d.line((84, 470, 560, 470), fill=(242, 239, 230, 40), width=1)
    for i in range(3):
        d.line((84 + i * 14, 486, 84 + i * 14, 486 + (i + 1) * 10), fill=GOLD, width=2)

    brand(d, img.width, img.height)
    img.save(OUT_IMG / f"cover-{slug}.webp", "WEBP", quality=88, method=6)

    # --- OG version: same visual, plus headline ---
    og = base_canvas()
    d = ImageDraw.Draw(og)
    d.rectangle((40, 40, 1160, 590), outline=(242, 239, 230, 24), width=1)
    draw_tracked(d, (84, 70), "CHAELVIN LEGALLY  ·  ANALISIS HUKUM", font(F_SANS_M, 17), MUTED, 3)
    d.line((84, 102, 214, 102), fill=GOLD, width=2)
    d.text((84, 128), category.upper(), font=font(F_SANS_SB, 24), fill=GOLD)

    title = ARTICLES[number - 1][3]
    tf = font(F_SERIF_B, 52)
    lines = wrap(d, title, tf, 900)[:4]
    y = 186
    for line in lines:
        d.text((84, y), line, font=tf, fill=CREAM)
        y += 62

    # watermark numeral
    nf2 = font(F_SERIF_B, 300)
    txt = f"{number:02d}"
    tw = d.textlength(txt, font=nf2)
    d.text((1130 - tw, 600 - 300), txt, font=nf2, fill=(198, 161, 91, 46))

    # author line
    d.line((84, 520, 400, 520), fill=(242, 239, 230, 40), width=1)
    d.text((84, 536), "Chaelvin Bong", font=font(F_SANS_SB, 22), fill=CREAM)
    d.text((84 + 170, 538), "·  " + ARTICLES[number - 1][2], font=font(F_SANS, 20), fill=MUTED)

    og.save(OUT_OG / f"{slug}.jpg", "JPEG", quality=88, optimize=True, progressive=True)


def make_home_og() -> None:
    img = base_canvas()
    d = ImageDraw.Draw(img)
    d.rectangle((40, 40, 1160, 590), outline=(242, 239, 230, 24), width=1)
    draw_tracked(d, (84, 78), "BLOG HUKUM INDEPENDEN", font(F_SANS_M, 18), MUTED, 4)
    d.line((84, 112, 214, 112), fill=GOLD, width=2)

    d.text((84, 150), "Analisa Hukum", font=font(F_SERIF_B, 68), fill=CREAM)
    d.text((84, 224), "Bersama", font=font(F_SERIF_I, 60), fill=CREAM)
    d.text((84, 296), "Chaelvin Bong", font=font(F_SERIF_B, 68), fill=GOLD)

    lines = [
        "Hukum perdata, hukum pidana, hak cipta,",
        "dan isu hukum sehari-hari — dibahas",
        "dengan jernih dan berdasar regulasi.",
    ]
    y = 404
    for line in lines:
        d.text((84, y), line, font=font(F_SANS, 24), fill=MUTED)
        y += 34

    d.line((84, 520, 400, 520), fill=(242, 239, 230, 40), width=1)
    d.text((84, 536), "chaelvinlegally.web.id", font=font(F_SANS_SB, 21), fill=CREAM)

    # big § watermark
    d.text((880, 120), "§", font=font(F_SERIF_B, 420), fill=(198, 161, 91, 40))
    img.save(OUT_OG / "home.jpg", "JPEG", quality=90, optimize=True, progressive=True)


def optimize_photo() -> None:
    src = SRC / "foto" / "20260425_122106.jpg"
    im = Image.open(src).convert("RGB")
    im.thumbnail((900, 1400), Image.LANCZOS)
    im.save(OUT_IMG / "profile-800.webp", "WEBP", quality=86, method=6)
    im2 = im.copy()
    im2.thumbnail((400, 640), Image.LANCZOS)
    im2.save(OUT_IMG / "profile-400.webp", "WEBP", quality=84, method=6)


def optimize_posters() -> dict[str, str]:
    mapping = {}
    for p in sorted((SRC / "poster").glob("*.png")):
        im = Image.open(p).convert("RGB")
        im.thumbnail((720, 1280), Image.LANCZOS)
        slug = slugify(p.stem)
        out = OUT_IMG / f"poster-{slug}.webp"
        im.save(out, "WEBP", quality=84, method=6)
        mapping[p.name] = f"/assets/img/{out.name}"
    return mapping


def make_icons() -> None:
    logo = Image.open(SRC / "foto" / "Desain tanpa judul (1).png").convert("RGB")
    # find non-white content box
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
        canvas = Image.new("RGB", (size, size), CREAM)
        d = ImageDraw.Draw(canvas)
        # rounded-rect background
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(canvas)
        r = int(size * 0.22)
        d.rounded_rectangle((0, 0, size - 1, size - 1), radius=r, fill=CREAM + (255,))
        inner = logo.copy()
        inner.thumbnail((int(size * 0.72), int(size * 0.72)), Image.LANCZOS)
        canvas.paste(inner, ((size - inner.width) // 2, (size - inner.height) // 2))
        return canvas

    for s in (32, 180, 192, 512):
        img = icon(s)
        name = "apple-touch-icon.png" if s == 180 else f"favicon-{s}.png"
        img.save(OUT_IMG / name, "PNG", optimize=True)


def mp4_duration(path: Path) -> float | None:
    try:
        data = path.read_bytes()[:4_000_000]
        i = data.find(b"mvhd")
        if i < 0:
            return None
        version = data[i + 4]
        if version == 0:
            timescale = struct.unpack(">I", data[i + 16:i + 20])[0]
            duration = struct.unpack(">I", data[i + 20:i + 24])[0]
        else:
            timescale = struct.unpack(">I", data[i + 24:i + 28])[0]
            duration = struct.unpack(">Q", data[i + 28:i + 36])[0]
        if not timescale:
            return None
        return duration / timescale
    except Exception:
        return None


def main() -> None:
    optimize_photo()
    posters = optimize_posters()
    make_icons()
    make_home_og()
    for idx, (slug, cat, _date, _title) in enumerate(ARTICLES, 1):
        make_cover(slug, cat, idx)
    print("images:", len(posters), "posters")
    for v in sorted((SRC / "video").glob("*.mp4")):
        dur = mp4_duration(v)
        print("video", v.name, "->", f"{dur:.1f}s" if dur else "?")


if __name__ == "__main__":
    main()
