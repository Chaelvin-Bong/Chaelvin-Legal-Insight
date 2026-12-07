# Chaelvin Legally

Situs analisis hukum oleh **Chaelvin Bong**: hukum pidana, perdata, hak cipta,
perlindungan konsumen, perlindungan data pribadi, dan isu hukum sehari-hari.
Alamat produksi: <https://chaelvinlegally.web.id>.

Repositori ini adalah versi **V2**: situs artikel murni tanpa video, dibangun
dengan HTML statis dan generator Python tanpa dependensi pihak ketiga.

## Prinsip

- **Artikel saja.** Tidak ada galeri video atau poster. Seluruh perhatian pada
  teks, dasar pasal, dan keterbacaan.
- **Cepat dan mandiri.** Tidak ada framework, CDN, atau font eksternal. Font
  Fraunces dan Manrope disajikan sendiri dari `assets/fonts/`.
- **SEO eksplisit.** Setiap halaman punya title, description, canonical, Open
  Graph, Twitter Card, JSON-LD, breadcrumb, dan sitemap. Artikel lama tetap
  hidup lewat halaman pengalihan.
- **Ramah mesin dan manusia.** `feed.xml`, `llms.txt`, `llms-full.txt`,
  `robots.txt`, dan `manifest.webmanifest` dihasilkan otomatis.

## Struktur

```text
.
├── index.html                  # beranda: indeks artikel, profil, dukungan
├── artikel/
│   ├── <slug>.html             # 6 artikel V2
│   └── <judul lama>.html       # pengalihan noindex ke slug baru
├── assets/
│   ├── fonts/                  # WOFF2 + lisensi OFL
│   ├── img/                    # favicon, apple-touch-icon, foto profil
│   └── og/                     # kartu sosial 1200x630
├── content/<slug>.html         # isi artikel sebagai fragmen semantik
├── tools/
│   ├── articles.py             # metadata, SEO copy, relasi antar artikel
│   ├── build.py                # generator seluruh halaman
│   ├── make_images.py          # generator OG card, favicon, foto profil
│   └── source-assets/          # foto asli dan font TTF untuk build gambar
├── style.css                   # design system editorial gelap/terang
├── script.js                   # tema, menu, pencarian, TOC, progres, salin
├── 404.html
├── sitemap.xml
├── feed.xml
├── llms.txt
├── llms-full.txt
├── robots.txt
├── manifest.webmanifest
├── CNAME
└── .nojekyll
```

## Membangun

```bash
python3 tools/build.py
```

Perintah ini menulis ulang `index.html`, keenam artikel, keenam halaman
pengalihan, `404.html`, `sitemap.xml`, `feed.xml`, `llms.txt`, `llms-full.txt`,
`robots.txt`, dan `manifest.webmanifest` dari `content/` + `tools/articles.py`.
Build deterministik: menjalankannya dua kali tidak mengubah hasil.

Untuk membuat ulang aset gambar (butuh Pillow):

```bash
python3 tools/make_images.py
```

Generator gambar memakai `tools/source-assets/profile.jpg` dan font TTF di
folder yang sama, lalu menulis ke `assets/img/` dan `assets/og/`.

## Menambah artikel

1. Tambahkan entri ke `ARTICLES` di `tools/articles.py` (`slug`, `legacy`,
   judul, deskripsi, tanggal, kategori, tag, artikel terkait).
2. Simpan isi artikel sebagai fragmen HTML di `content/<slug>.html`:

   ```html
   <h2 id="pendahuluan">Pendahuluan</h2>
   <p>...</p>
   ```

   Gunakan `h2`/`h3` dengan `id` yang unik, `p`, `ul`/`ol`, `blockquote`,
   `strong`, dan `em`. Jangan menulis `<html>`, `<body>`, atau `<h1>`.
3. Opsional: tambahkan slug baru ke `related` artikel lain.
4. Jalankan `python3 tools/build.py` lalu `python3 tools/make_images.py`.

Halaman `artikel/<legacy>.html` dibuat otomatis sebagai pengalihan
`noindex, follow` bila `legacy` diisi.

## Deploy

Situs disajikan GitHub Pages dari branch `main` di root repositori, dengan
custom domain dari `CNAME` dan `.nojekyll` untuk mematikan pemrosesan Jekyll.

```bash
git checkout main
git merge --ff-only v2
git push origin main
```

Setelah GitHub Pages selesai membangun, verifikasi:

- `https://chaelvinlegally.web.id/`
- `https://chaelvinlegally.web.id/sitemap.xml`
- `https://chaelvinlegally.web.id/feed.xml`
- `https://chaelvinlegally.web.id/robots.txt`
- `https://chaelvinlegally.web.id/llms.txt`
- salah satu artikel baru dan salah satu URL lama (harus teralihkan)

Semua aset memakai path absolut (`/assets/...`), jadi situs harus dibuka dari
domain utama, bukan dari subpath `github.io/<repo>/`.

## Catatan

- Artikel bersifat edukasi, bukan nasihat hukum untuk kasus tertentu.
- Hak cipta tulisan tetap milik penulis.
- Font Fraunces dan Manrope dilisensikan di bawah SIL Open Font License; teks
  lisensi ada di `assets/fonts/`.
