# Chaelvin Legally — v2

Situs statis blog analisis hukum Chaelvin Bong. Dibangun tanpa framework: HTML, CSS, dan JavaScript murni, dengan aset yang dioptimalkan dan file SEO/AI yang digenerate otomatis.

## Struktur

| Path | Isi |
| --- | --- |
| `index.html` | Beranda (artikel, video, poster, tentang) |
| `artikel/*.html` | Artikel baru dengan slug bersih |
| `artikel/<judul lama>.html` | Redirect 301-style ke URL baru (menjaga tautan lama) |
| `assets/` | Font, gambar WebP, OG image, favicon |
| `video/`, `poster/`, `foto/` | Media asli |
| `tools/build.py` | Generator halaman, feed, sitemap, `llms.txt` |
| `tools/make_images.py` | Generator cover, poster WebP, OG image, favicon |
| `tools/source/` | Sumber artikel asli (teks) untuk build |

## Build

```bash
python3 tools/build.py        # generate HTML, sitemap, feed, llms.txt
python3 tools/make_images.py  # (opsional) regenerate gambar & favicon
```

Butuh Python 3.10+ dan Pillow untuk `make_images.py`.

## Preview lokal

```bash
python3 -m http.server 8000
# buka http://localhost:8000
```

## Deploy

Push ke branch `main`; GitHub Pages akan menyajikan situs dari root repo. Domain diatur lewat `CNAME` (`chaelvinlegally.web.id`).

## Catatan

- Judul artikel panjang tetap di `<h1>`; `<title>` dan OG title memakai versi ringkas dari `SEO_TITLES` di `tools/build.py`.
- Konten artikel berasal dari `tools/source/` dan diproses ulang secara programatik, bukan diketik ulang, agar isi asli tetap utuh.
