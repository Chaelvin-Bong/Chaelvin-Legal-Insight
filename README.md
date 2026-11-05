# Chaelvin Legally — v2

Situs statis berisi tulisan hukum Chaelvin Bong. Tanpa framework, tanpa gambar
sampul: hanya teks, tipografi, dan beberapa gambar yang memang perlu.

## Struktur

| Path | Isi |
| --- | --- |
| `index.html` | Beranda: pengantar, daftar tulisan, profil singkat |
| `artikel/*.html` | Artikel dengan slug bersih |
| `artikel/<judul lama>.html` | Halaman redirect ke URL baru (menjaga tautan lama) |
| `assets/` | Font, foto profil, favicon, kartu OG |
| `foto/` | Sumber foto profil dan logo untuk `make_images.py` |
| `tools/build.py` | Generator halaman, feed, sitemap, `llms.txt` |
| `tools/make_images.py` | Generator foto profil, favicon, dan kartu OG |
| `tools/source/` | Sumber artikel asli (teks) untuk build |

## Build

```bash
python3 tools/build.py        # generate HTML, sitemap, feed, llms.txt
python3 tools/make_images.py  # (opsional) regenerate foto, favicon, kartu OG
```

Butuh Python 3.10+ dan Pillow untuk `make_images.py`.

## Preview lokal

```bash
python3 -m http.server 8000
# buka http://localhost:8000
```

## Deploy

Push ke branch `main`; GitHub Pages menyajikan situs dari root repo. Domain diatur
lewat `CNAME` (`chaelvinlegally.web.id`).

## Catatan

- Tidak ada video, poster, maupun thumbnail artikel.
- Judul lengkap ada di `<h1>`; `<title>` dan OG title memakai versi ringkas dari
  `SEO_TITLES` di `tools/build.py`.
- Konten artikel berasal dari `tools/source/` dan diproses ulang secara
  programatik, bukan diketik ulang, agar isi asli tetap utuh.
- Kartu OG hanya tipografi: judul, kategori, tanggal, nama penulis, dan domain.
