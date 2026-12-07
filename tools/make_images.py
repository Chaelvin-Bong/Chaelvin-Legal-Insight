#!/usr/bin/env python3
"""Generate every raster asset for Chaelvin Legally V2.

    python3 tools/make_images.py

Requires Pillow. Reads source photos and fonts from tools/source-assets/,
then writes social cards to assets/og/ and UI images to assets/img/.
"""

from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "source-assets"
IMG = ROOT / "assets" / "img"
OG = ROOT / "assets" / "og"

INK = (15, 17, 12)
PAPER = (246, 242, 233)
MUTED = (150, 153, 139)
ACCENT = (156, 215, 181)
RULE = (46, 51, 40)

FRAUNCES = SRC / "fraunces.ttf"
MANROPE = SRC / "manrope.ttf"

MONTHS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


def id_date(value: str) -> str:
    d = dt.date.fromisoformat(value)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def font(path: Path, size: int, axes: list[float] | None = None) -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(str(path), size=size)
    if axes:
        try:
            face.set_variation_by_axes(axes)
        except Exception:
            pass
    return face


def tracked(draw, xy, text, face, fill, tracking=0):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=face, fill=fill)
        x += draw.textlength(char, font=face) + tracking
    return x


def wrap(draw, text, face, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if draw.textlength(candidate, font=face) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def grain(size, opacity=7):
    width, height = size
    random.seed(7)
    noise = Image.new("L", size)
    pixels = noise.load()
    for y in range(height):
        for x in range(0, width, 2):
            value = 128 + random.randint(-opacity * 8, opacity * 8)
            pixels[x, y] = value
            pixels[x + 1, y] = value
    return noise


def social_card(path, kicker, title, meta_left, meta_right, number=None):
    width, height = 1200, 630
    card = Image.new("RGB", (width, height), INK)
    draw = ImageDraw.Draw(card)

    # Soft accent light in the top-right corner.
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse((width - 430, -300, width + 220, 330), fill=ACCENT + (26,))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    card = Image.alpha_composite(card.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(card)

    # Paper grain.
    noise = grain((width, height)).convert("RGB")
    card = Image.blend(card, noise, 0.035)
    draw = ImageDraw.Draw(card)

    label_font = font(MANROPE, 17, [700])
    kicker_font = font(MANROPE, 19, [650])
    meta_font = font(MANROPE, 18, [550])
    small_font = font(MANROPE, 16, [600])

    draw.rectangle((72, 70, 112, 73), fill=ACCENT)
    tracked(draw, (72, 88), "CHAELVIN LEGALLY", label_font, PAPER, tracking=4.2)

    if number:
        num_font = font(FRAUNCES, 21, [90, 500, 0, 1])
        num_text = f"{number:02d}"
        draw.text((width - 72 - draw.textlength(num_text, font=num_font), 84),
                  num_text, font=num_font, fill=MUTED)

    tracked(draw, (72, 148), kicker.upper(), kicker_font, ACCENT, tracking=2.6)

    size = 72
    title_font = font(FRAUNCES, size, [120, 520, 20, 1])
    lines = wrap(draw, title, title_font, 960)
    while len(lines) > 3 and size > 48:
        size -= 4
        title_font = font(FRAUNCES, size, [120, 520, 20, 1])
        lines = wrap(draw, title, title_font, 960)

    y = 214
    for line in lines[:4]:
        draw.text((72, y), line, font=title_font, fill=PAPER)
        y += int(size * 1.14)

    draw.line((72, 522, width - 72, 522), fill=RULE, width=1)

    tracked(draw, (72, 552), meta_left.upper(), small_font, MUTED, tracking=1.6)
    right_width = draw.textlength(meta_right, font=meta_font)
    draw.text((width - 72 - right_width, 549), meta_right, font=meta_font, fill=MUTED)

    card.save(path, "JPEG", quality=88, optimize=True, progressive=True)
    print(f"  og  {path.name}")


def profile_images():
    source = Image.open(SRC / "profile.jpg")
    source = ImageOps.exif_transpose(source).convert("RGB")
    source = ImageOps.fit(source, (800, 1200), method=Image.LANCZOS, centering=(0.5, 0.35))
    for width, name, quality in ((800, "profile-800.webp", 84), (400, "profile-400.webp", 82)):
        image = source.resize((width, int(width * 1.5)), Image.LANCZOS)
        image.save(IMG / name, "WEBP", quality=quality, method=6)
        print(f"  img {name}")


def monogram(size, radius_ratio=0.22, padding_ratio=0.0):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    radius = int(size * radius_ratio)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=(30, 79, 61, 255))
    face = font(FRAUNCES, int(size * 0.42), [120, 560, 40, 1])
    text = "CL"
    box = draw.textbbox((0, 0), text, font=face)
    x = (size - (box[2] - box[0])) / 2 - box[0]
    y = (size - (box[3] - box[1])) / 2 - box[1] - size * 0.02
    draw.text((x, y), text, font=face, fill=PAPER + (255,))
    return canvas


def icons():
    for size, name in ((32, "favicon-32.png"), (192, "favicon-192.png"), (512, "favicon-512.png")):
        monogram(size).save(IMG / name, "PNG", optimize=True)
        print(f"  img {name}")

    touch = Image.new("RGB", (180, 180), (30, 79, 61))
    mark = monogram(180).convert("RGBA")
    touch = Image.alpha_composite(touch.convert("RGBA"), mark).convert("RGB")
    touch.save(IMG / "apple-touch-icon.png", "PNG", optimize=True)
    print("  img apple-touch-icon.png")


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    OG.mkdir(parents=True, exist_ok=True)

    profile_images()
    icons()

    social_card(
        OG / "home.jpg",
        "Analisis hukum · Indonesia",
        "Hukum dibaca tanpa jargon.",
        "Chaelvin Bong · Podomoro University",
        "chaelvinlegally.web.id",
    )

    # Imported lazily so the script can run without the builder on sys.path.
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from articles import ARTICLES

    total = len(ARTICLES)
    for position, article in enumerate(ARTICLES, 1):
        social_card(
            OG / f"{article['slug']}.jpg",
            article["category"],
            article["card"],
            id_date(article["date"]),
            "chaelvinlegally.web.id",
            number=position,
        )

    print(f"Generated assets for {total} articles")


if __name__ == "__main__":
    main()
