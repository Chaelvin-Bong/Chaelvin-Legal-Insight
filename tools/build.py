#!/usr/bin/env python3
"""Static site builder for Chaelvin Legally v2.

The original article prose lives in tools/source/*.txt (verbatim copies of the
`main` branch pages). It is transformed into cleaner, more semantic HTML
without rewriting the author's arguments.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(__file__).resolve().parent / "source"
BASE = "https://chaelvinlegally.web.id"

SITE_NAME = "Chaelvin Legally"
AUTHOR_NAME = "Chaelvin Bong"
AUTHOR_ROLE = "Law Student & Legal Writer"
AUTHOR_IMAGE = "/assets/img/profile-800.webp"
DEFAULT_OG = "/assets/og/home.jpg"

SOCIALS = {
    "instagram": ("Instagram", "https://www.instagram.com/yesitsvin_/", "@yesitsvin_"),
    "tiktok": ("TikTok", "https://www.tiktok.com/@chaelvin_bong", "@chaelvin_bong"),
    "linkedin": ("LinkedIn", "https://www.linkedin.com/in/chaelvin-bong-a5a801290/", "Chaelvin Bong"),
}
SUPPORT_URL = "https://sociabuzz.com/chaelvinnn/tribe"

MONTHS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

ARTICLES = [
    {
        "slug": "tanggung-jawab-parkiran-sekolah-swasta",
        "old": "Tanggung Jawab Sekolah Swasta di Area Parkiran.html",
        "title": "Apakah Sekolah Swasta Wajib Bertanggung Jawab Apabila Terjadi Kehilangan di Area Parkiran Sekolah?",
        "card_title": "Kehilangan di Parkiran Sekolah: Siapa yang Wajib Bertanggung Jawab?",
        "excerpt": "Banyak sekolah memasang papan “kehilangan bukan tanggung jawab sekolah”. Bagaimana sebenarnya kedudukan hukum klausula itu?",
        "description": "Apakah sekolah swasta bertanggung jawab atas kehilangan di area parkiran? Telaah status pelaku usaha, Pasal 1706–1707 KUH Perdata, dan klausula baku.",
        "date": "2026-08-11",
        "updated": "2026-08-11",
        "category": "Perlindungan Konsumen",
        "tags": ["Perlindungan Konsumen", "KUH Perdata", "Klausula Baku", "Hukum Pendidikan"],
        "summary": [
            "Sekolah swasta berperan sebagai pelaku usaha ketika menyediakan biaya transaksi dan fasilitas, termasuk parkiran.",
            "Karena parkiran adalah bagian dari jasa, kewajiban penitipan Pasal 1706–1707 KUH Perdata berlaku.",
            "Klausula baku “bukan tanggung jawab sekolah” batal demi hukum menurut Pasal 18 UU Perlindungan Konsumen.",
        ],
    },
    {
        "slug": "promo-terbatas-perlindungan-konsumen",
        "old": "Pelanggaran Pada Promo Terbatas.html",
        "title": "Promosi Harga Khusus dalam E-Commerce Ditinjau dari Pasal 12 Undang-Undang Nomor 8 Tahun 1999 Tentang Perlindungan Konsumen",
        "card_title": "Promo Harga Khusus di E-Commerce: Kapan Termasuk Pelanggaran?",
        "excerpt": "Diskon terbatas sah selama benar-benar dilaksanakan. Persoalannya muncul ketika promosi hanya dipakai untuk memancing pembeli.",
        "description": "Tinjauan Pasal 12 UU Perlindungan Konsumen terhadap promo harga khusus di e-commerce: kapan diskon terbatas menjadi pelanggaran dan apa sanksinya?",
        "date": "2026-08-09",
        "updated": "2026-08-09",
        "category": "Perlindungan Konsumen",
        "tags": ["Perlindungan Konsumen", "E-Commerce", "Pasal 12 UUPK", "Hukum Bisnis"],
        "summary": [
            "Promo harga khusus pada dasarnya sah selama pelaku usaha benar-benar bermaksud melaksanakannya.",
            "Pelanggaran Pasal 12 UUPK terjadi bila penawaran sejak awal tidak dimaksudkan untuk dipenuhi.",
            "Sanksinya pidana penjara hingga 2 tahun atau denda hingga Rp500 juta berdasarkan Pasal 62 ayat (2) UUPK.",
        ],
    },
    {
        "slug": "kebocoran-data-pendidikan",
        "old": "Kebocoran Data Pendidikan.html",
        "title": "UU Perlindungan Data Pribadi: Mengapa Kebocoran Data Pendidikan Masih Terus Terjadi?",
        "card_title": "Kebocoran Data Pendidikan dan UU Perlindungan Data Pribadi",
        "excerpt": "Nilai, nama, kelas, dan angkatan terlihat sepele. Kombinasinya tetap data pribadi yang bisa disalahgunakan untuk penipuan.",
        "description": "Mengapa kebocoran data pendidikan terus terjadi? Analisis Pasal 3, 4, dan 16 UU Perlindungan Data Pribadi serta risiko penyalahgunaan data siswa.",
        "date": "2026-07-13",
        "updated": "2026-07-13",
        "category": "Data Pribadi",
        "tags": ["Perlindungan Data Pribadi", "Privasi", "UU PDP", "Hukum Pendidikan"],
        "summary": [
            "Data sederhana seperti nama, kelas, dan nilai tetap termasuk data pribadi yang dilindungi.",
            "Pemrosesan data wajib transparan, sesuai tujuan, dan dapat dipertanggungjawabkan menurut Pasal 16 UU PDP.",
            "Institusi pendidikan perlu membatasi publikasi data dan memperkuat tata kelola keamanan informasi.",
        ],
    },
    {
        "slug": "kecelakaan-kai-green-sm-bekasi-timur",
        "old": "Kecelakaan KAI Green SM.html",
        "title": "Aktifitas Pada Area Rel Kereta Api: Analisa Kasus Kecelakaan KAI dan Green SM",
        "card_title": "Kecelakaan KAI dan Taksi Listrik Green SM: Siapa yang Berbenah?",
        "excerpt": "Taksi mogok di perlintasan, tiga kereta terlibat. Analisis ini membedah tanggung jawab pengemudi, perusahaan, dan pemerintah.",
        "description": "Analisis hukum kecelakaan KAI dan taksi listrik Green SM di Bekasi Timur: tanggung jawab pengemudi, kewajiban perusahaan, dan akar masalah perlintasan kereta api.",
        "date": "2026-05-05",
        "updated": "2026-05-05",
        "category": "Hukum Perdata",
        "tags": ["Hukum Perdata", "Transportasi", "Kelalaian", "KUH Perdata"],
        "summary": [
            "Taksi listrik Green SM mogok di perlintasan hingga memicu tabrakan yang melibatkan tiga kereta.",
            "Pengemudi berpotensi melanggar Pasal 114 UU Lalu Lintas Angkutan Jalan karena tidak mendahulukan kereta.",
            "Green SM dapat dimintai tanggung jawab perdata atas kelalaian karyawannya berdasarkan Pasal 1367 KUH Perdata.",
        ],
    },
    {
        "slug": "kekerasan-anak-daycare-little-aresha-jogja",
        "old": "Kekerasan Terhadap Anak Kecil di Daycare.html",
        "title": "Kekerasan Terhadap Anak Kecil di Daycare Little Aresha Jogja: Perlunya Perhatian Lebih Serius dari Masyarakat dan Pemerintah",
        "card_title": "Kekerasan Anak di Daycare Little Aresha Jogja: Kelalaian Berlapis",
        "excerpt": "Daycare beroperasi tanpa izin, pengawasan pemerintah absen, dan anak-anak menjadi korban. Hukum apa yang seharusnya bekerja?",
        "description": "Kajian hukum kasus kekerasan anak di Daycare Little Aresha Jogja: kelalaian penyelenggara, absennya pengawasan pemerintah, dan ancaman pidana Pasal 80 UU Perlindungan Anak.",
        "date": "2026-04-30",
        "updated": "2026-04-30",
        "category": "Hukum Pidana",
        "tags": ["Hukum Pidana", "Perlindungan Anak", "Kelalaian", "Hukum Keluarga"],
        "summary": [
            "Daycare Little Aresha Jogja beroperasi tanpa izin dan diduga melakukan kekerasan terhadap anak.",
            "Kelalaiannya berlapis: SOP, rekrutmen, transparansi penyelenggara, dan pengawasan pemerintah daerah.",
            "Pelaku dapat dijerat Pasal 80 UU Perlindungan Anak serta tanggung jawab perdata Pasal 1365–1366 KUH Perdata.",
        ],
    },
    {
        "slug": "pembajakan-byon-combat-showbiz-vol-5",
        "old": "Pembajakan Byon Combat Showbiz Vol 5.html",
        "title": "Penayangan Ulang Byon Combat Showbiz Vol 5: Sengketa Hak Cipta dalam Industri Kreatif Digital",
        "card_title": "Pembajakan Siaran Byon Combat Vol 5: Hak Cipta di Era Digital",
        "excerpt": "Siaran ulang ilegal di TikTok, kerugian promotor, dan penyelesaian restorative justice senilai Rp1 miliar. Apa kata UU Hak Cipta?",
        "description": "Analisis hukum kasus pembajakan siaran ulang Byon Combat Showbiz Vol 5 di TikTok: unsur Pasal 113 ayat (3) UU Hak Cipta, kerugian promotor, dan dampaknya bagi industri kreatif.",
        "date": "2026-03-23",
        "updated": "2026-03-23",
        "category": "Hak Cipta",
        "tags": ["Hak Cipta", "Pembajakan", "Hukum Pidana", "Industri Kreatif"],
        "summary": [
            "Siaran ulang Byon Combat Vol 5 di TikTok tanpa izin memenuhi unsur pelanggaran hak ekonomi pencipta.",
            "Penyelesaian restorative justice berakhir dengan ganti rugi maksimum Rp1 miliar berdasarkan Pasal 113 ayat (3) UU Hak Cipta.",
            "Perbedaan Pasal 113 ayat (3) dan (4) terletak pada unsur “komersial” dan “pembajakan”.",
        ],
    },
]

ARTICLES_BY_SLUG = {a["slug"]: a for a in ARTICLES}

# Concise <title>/OG titles (the full academic title stays in the <h1>).
SEO_TITLES = {
    "tanggung-jawab-parkiran-sekolah-swasta": "Kehilangan di Parkiran Sekolah: Tanggung Jawab Hukum",
    "promo-terbatas-perlindungan-konsumen": "Promo Harga Khusus E-Commerce dan Pasal 12 UUPK",
    "kebocoran-data-pendidikan": "Kebocoran Data Pendidikan dan UU Perlindungan Data Pribadi",
    "kecelakaan-kai-green-sm-bekasi-timur": "Kecelakaan KAI vs Green SM: Analisis Hukum",
    "kekerasan-anak-daycare-little-aresha-jogja": "Kekerasan Anak di Daycare Jogja: Analisis Hukum",
    "pembajakan-byon-combat-showbiz-vol-5": "Pembajakan Byon Combat Vol 5: Analisis Hak Cipta",
}

# Featured article on the homepage (newest).
FEATURED = ARTICLES[0]["slug"]

CATEGORIES = ["Semua", "Hak Cipta", "Hukum Pidana", "Hukum Perdata", "Data Pribadi", "Perlindungan Konsumen"]

VIDEOS = [
    {
        "title": "Juru Parkir Liar Yang Meresahkan",
        "desc": "Membahas persoalan juru parkir liar dari sudut pandang hukum.",
        "duration": "0:54",
        "file": "video/Juru Parkir Liar Yang Meresahkan.mp4",
        "poster": "poster/Juru Parkir Liar.png",
    },
    {
        "title": "Kecelakaan Truk VS Supercar di Jalanan",
        "desc": "Siapa yang bertanggung jawab ketika kecelakaan melibatkan kendaraan bernilai tinggi?",
        "duration": "1:52",
        "file": "video/Kecelakaan Truk VS Supercar di Jalanan.mp4",
        "poster": "poster/Truk VS Supercar.png",
    },
    {
        "title": "Melawan Pembullyan di Mata Hukum",
        "desc": "Perbuatan bullying dan konsekuensi hukumnya di Indonesia.",
        "duration": "1:23",
        "file": "video/Melawan Pembullyan di Mata Hukum.mp4",
        "poster": "poster/Melawan Pembullyan.png",
    },
    {
        "title": "Pekerja vs Bank",
        "desc": "Membahas relasi pekerja, kreditur, dan perlindungan hukum.",
        "duration": "3:12",
        "file": "video/Pekerja vs Bank.mp4",
        "poster": "poster/Pekerja VS Bank (Kreditur).png",
    },
    {
        "title": "Pelanggaran Rumah Sakit Meminta Uang Muka",
        "desc": "Apakah rumah sakit boleh menolak pasien sebelum uang muka dibayar?",
        "duration": "2:21",
        "file": "video/Pelanggaran Rumah Sakit Meminta Uang Muka.mp4",
        "poster": "poster/Rumah Sakit Minta Uang Muka.png",
    },
    {
        "title": "Penghinaan Presiden dan/atau Wakil Presiden",
        "desc": "Batas antara kritik, penghinaan, dan delik terhadap kepala negara.",
        "duration": "2:36",
        "file": "video/Penghinaan Presiden dan atau Wakil Presiden.mp4",
        "poster": "poster/Penghinaan Presiden dan Atau Wakil Presiden.png",
    },
    {
        "title": "Penjelasan Beyond The Bar",
        "desc": "Penjelasan singkat mengenai konsep dan konteks Beyond The Bar.",
        "duration": "1:12",
        "file": "video/Penjelasan Beyond The Bar.mp4",
        "poster": "poster/Beyond The Bar.png",
    },
    {
        "title": "Perusakan Mata Uang Rupiah",
        "desc": "Konsekuensi hukum merusak, mencoret, atau memperlakukan rupiah secara sembarangan.",
        "duration": "1:42",
        "file": "video/Perusakam Mata Uang Rupiah.mp4",
        "poster": "poster/Perusakan Mata Uang Rupiah.png",
    },
]

POSTERS = [
    {"title": "Beyond The Bar", "file": "poster/Beyond The Bar.png"},
    {"title": "Juru Parkir Liar", "file": "poster/Juru Parkir Liar.png"},
    {"title": "Melawan Pembullyan", "file": "poster/Melawan Pembullyan.png"},
    {"title": "Pekerja VS Bank (Kreditur)", "file": "poster/Pekerja VS Bank (Kreditur).png"},
    {"title": "Penghinaan Presiden dan/atau Wakil Presiden", "file": "poster/Penghinaan Presiden dan Atau Wakil Presiden.png"},
    {"title": "Perusakan Mata Uang Rupiah", "file": "poster/Perusakan Mata Uang Rupiah.png"},
    {"title": "Rumah Sakit Minta Uang Muka", "file": "poster/Rumah Sakit Minta Uang Muka.png"},
    {"title": "Truk VS Supercar", "file": "poster/Truk VS Supercar.png"},
]

TOPICS = [
    "Hukum Pidana", "Hukum Perdata", "Hak Cipta", "Perlindungan Konsumen",
    "Data Pribadi", "Hukum Bisnis", "Analisis Kasus",
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "bagian"


def id_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day:02d} {MONTHS[d.month - 1]} {d.year}"


def short_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def article_url(a: dict) -> str:
    return f"{BASE}/artikel/{a['slug']}.html"


def source_path(a: dict) -> Path:
    return SRC / f"{a['slug']}.txt"


def cover(a: dict) -> str:
    return f"/assets/img/cover-{a['slug']}.webp"


def og_image(a: dict) -> str:
    return f"/assets/og/{a['slug']}.jpg"


def thumb(path: str) -> str:
    """Map a poster PNG to its optimised WebP sibling."""
    return "/assets/img/poster-" + slugify(Path(path).stem) + ".webp"


def plain_text(fragment: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", " ", text, flags=re.I)
    text = re.sub(r"</(p|h2|h3|h4|li|blockquote)>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def word_count(fragment: str) -> int:
    return len(re.findall(r"[\wÀ-ÿ’'-]+", plain_text(fragment)))


MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


# ---------------------------------------------------------------------------
# Article HTML transformation
# ---------------------------------------------------------------------------

TYPO_FIXES = [
    ("pridadi", "pribadi"),
    ("kanca nasional", "kancah nasional"),
    ("mengngingat", "mengingat"),
    ("maksmimum", "maksimum"),
    ("ekosisten", "ekosistem"),
    ("waijb", "wajib"),
    ("kreibel", "kredibel"),
    ("menilaib", "menilai"),
    ("terjadiu", "terjadi"),
    ("berkopetensi", "berkompetensi"),
    ("Sumbagan", "Sumbangan"),
    ("Perlidungan", "Perlindungan"),
    ("watun", "waktu"),
    ("meyimpulkan", "menyimpulkan"),
    ("plaform", "platform"),
    ("sepeserpun", "sepeser pun"),
    ("uang nya", "uangnya"),
    ("ambisi nya", "ambisinya"),
    ("kuasa hukum nya", "kuasa hukumnya"),
    ("oleh nya", "olehnya"),
    ("jangkauan nya", "jangkauannya"),
    ("Live nya", "Live-nya"),
    ("itupun", "itu pun"),
    ("perundangan-undangan", "perundang-undangan"),
    ("Perundangan-Undangan", "Perundang-Undangan"),
    ("Dibalik", "Di balik"),
]

SUBSECTION_LETTER = re.compile(r"^<b>\s*([a-zA-Z])\)\s*(.+?)</b>$", re.I)
SUBSECTION_NUMBER = re.compile(r"^<b>\s*(\d{1,2})\.\s*(.+?)</b>$", re.I)
BULLET_ITEM = re.compile(r"^[-–—•]\s+")
NUMBER_ITEM = re.compile(r"^(\d{1,2})\.\s+(.+)$")

# Detect the start of a citation: "Author Name. (2026)." style prefixes.
CITATION_START = re.compile(r"(?:[A-Z][\w’'.\-]*\s+){1,4}\(\d{4}\)")
# A citation that starts inside a longer name (e.g. "Ibnu Naufal") is a false
# positive: the token before it is a capitalised word without a full stop.
NAME_CONTINUATION = re.compile(r"[A-Z][\w’'\-]*\s+$")


def extract_content(raw: str) -> str:
    m = re.search(
        r'<div class="articleContent">(.*?)</div>\s*</div>\s*</section>', raw, re.S
    )
    if not m:
        raise ValueError("articleContent not found")
    return m.group(1)


def capitalize_first(text: str) -> str:
    if text and text[0].islower():
        return text[0].upper() + text[1:]
    return text


def split_references(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    starts: list[int] = []
    for m in CITATION_START.finditer(text):
        # Skip matches that begin in the middle of an author's name.
        if NAME_CONTINUATION.search(text[: m.start()]):
            continue
        starts.append(m.start())
    if not starts:
        return [text]
    parts: list[str] = []
    if starts[0] > 0:
        parts.append(text[: starts[0]].strip())
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        chunk = text[start:end].strip()
        if chunk:
            parts.append(chunk)
    return [p for p in parts if p]


def transform_content(raw: str) -> tuple[str, list[tuple[int, str, str]]]:
    """Turn the legacy article HTML into clean, semantic blocks.

    The original markup has unclosed <p> tags and treats <br> as both a line
    break and a paragraph break. Rather than repairing it tag by tag, the
    content is normalised into a line stream and rebuilt from scratch.
    """
    c = extract_content(raw)
    c = c.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    c = c.replace("\u00a0", " ")

    for bad, good in TYPO_FIXES:
        c = c.replace(bad, good)

    head_labels: list[str] = []
    quotes: list[str] = []

    def grab_h2(m: re.Match) -> str:
        head_labels.append(plain_text(m.group(1)))
        return f"\n\n@@H2:{len(head_labels) - 1}@@\n\n"

    def grab_quote(m: re.Match) -> str:
        quotes.append(m.group(1).strip())
        return f"\n\n@@QUOTE:{len(quotes) - 1}@@\n\n"

    c = re.sub(r"<h2[^>]*>(.*?)</h2>", grab_h2, c, flags=re.S | re.I)
    c = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", grab_quote, c, flags=re.S | re.I)

    # Paragraph tags and line breaks become the line structure.
    c = re.sub(r"</?p\b[^>]*>", "\n\n", c, flags=re.I)
    c = re.sub(r"(?:<br\s*/?>\s*){2,}", "\n\n", c, flags=re.I)
    c = re.sub(r"<br\s*/?>", "\n", c, flags=re.I)

    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in c.split("\n")]

    toc: list[tuple[int, str, str]] = []
    used_ids: set[str] = set()

    def unique_id(label: str) -> str:
        base = slugify(label)
        sid = base
        n = 2
        while sid in used_ids:
            sid = f"{base}-{n}"
            n += 1
        used_ids.add(sid)
        return sid

    # (kind, value) where kind is p / h2 / h3 / h4 / ul / ol / blockquote
    blocks: list[tuple[str, object]] = []
    para: list[str] = []
    items: list[str] = []
    list_kind: str | None = None
    in_refs = False
    refs: list[str] = []

    def flush_para() -> None:
        nonlocal para
        if para:
            text = capitalize_first(re.sub(r"\s+", " ", " ".join(para)).strip())
            if text:
                blocks.append(("p", text))
            para = []

    def flush_list() -> None:
        nonlocal items, list_kind
        if items and list_kind:
            blocks.append((list_kind, items[:]))
        items = []
        list_kind = None

    def flush_refs() -> None:
        nonlocal refs
        if refs:
            for piece in split_references(" ".join(refs)):
                blocks.append(("p", capitalize_first(piece)))
            refs = []

    for line in lines:
        if not line:
            if not items:
                flush_para()
            continue

        h2_match = re.match(r"@@H2:(\d+)@@$", line)
        if h2_match:
            flush_para()
            flush_list()
            flush_refs()
            label = head_labels[int(h2_match.group(1))]
            in_refs = label.strip().lower() == "referensi"
            blocks.append(("h2", label))
            continue

        quote_match = re.match(r"@@QUOTE:(\d+)@@$", line)
        if quote_match:
            flush_para()
            flush_list()
            flush_refs()
            blocks.append(("blockquote", quotes[int(quote_match.group(1))]))
            continue

        if in_refs:
            refs.append(line)
            continue

        sub = SUBSECTION_LETTER.match(line)
        if sub:
            flush_para()
            flush_list()
            blocks.append(("h3", plain_text(sub.group(2))))
            continue

        sub_num = SUBSECTION_NUMBER.match(line)
        if sub_num:
            flush_para()
            flush_list()
            blocks.append(("h4", plain_text(sub_num.group(2))))
            continue

        if BULLET_ITEM.match(line):
            flush_para()
            if list_kind != "ul":
                flush_list()
                list_kind = "ul"
            items.append(line[BULLET_ITEM.match(line).end():].strip().rstrip(";").strip())
            continue

        num = NUMBER_ITEM.match(line)
        if num:
            flush_para()
            if list_kind != "ol":
                flush_list()
                list_kind = "ol"
            items.append(num.group(2).strip().rstrip(";").strip())
            continue

        flush_list()
        para.append(line)

    flush_para()
    flush_list()
    flush_refs()

    out: list[str] = []
    for kind, value in blocks:
        if kind == "p":
            out.append(f"<p>{value}</p>")
        elif kind == "blockquote":
            out.append(f"<blockquote>{value}</blockquote>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in value) + "</ul>")
        elif kind == "ol":
            out.append("<ol>" + "".join(f"<li>{i}</li>" for i in value) + "</ol>")
        elif kind in ("h2", "h3", "h4"):
            label = str(value).strip()
            sid = unique_id(label)
            level = int(kind[1])
            toc.append((level, sid, label))
            out.append(f'<{kind} id="{sid}">{html.escape(label)}</{kind}>')

    return "\n".join(out).strip(), toc


def html_to_text(fragment: str) -> str:
    """Very small HTML -> plain text/markdown converter for llms-full.txt."""
    c = fragment
    c = re.sub(r'<h2 id="[^"]*">(.*?)</h2>', lambda m: f"\n\n## {plain_text(m.group(1))}\n\n", c, flags=re.S)
    c = re.sub(r'<h3 id="[^"]*">(.*?)</h3>', lambda m: f"\n\n### {plain_text(m.group(1))}\n\n", c, flags=re.S)
    c = re.sub(r'<h4 id="[^"]*">(.*?)</h4>', lambda m: f"\n\n#### {plain_text(m.group(1))}\n\n", c, flags=re.S)
    c = re.sub(r"<li>(.*?)</li>", lambda m: f"\n- {plain_text(m.group(1))}", c, flags=re.S)
    c = re.sub(r"<blockquote>(.*?)</blockquote>", lambda m: f"\n\n> {plain_text(m.group(1))}\n\n", c, flags=re.S)
    c = re.sub(r"<p>(.*?)</p>", lambda m: f"\n\n{inline_text(m.group(1))}\n", c, flags=re.S)
    c = re.sub(r"<br\s*/?>", "\n", c)
    c = re.sub(r"<[^>]+>", "", c)
    c = html.unescape(c)
    c = re.sub(r"[ \t]+", " ", c)
    c = re.sub(r"\n{3,}", "\n\n", c)
    return c.strip()


def inline_text(fragment: str) -> str:
    c = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',
               lambda m: f"[{plain_text(m.group(2))}]({m.group(1)})", fragment, flags=re.S)
    c = re.sub(r"</?(b|strong)>", "**", c)
    c = re.sub(r"</?(i|em)>", "*", c)
    c = re.sub(r"<[^>]+>", "", c)
    return html.unescape(re.sub(r"\s+", " ", c)).strip()


# ---------------------------------------------------------------------------
# Icons and shared chrome
# ---------------------------------------------------------------------------

ICONS = {
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "sun": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "close": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/></svg>',
    "link": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M10 13a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M20 6L9 17l-5-5"/></svg>',
    "quote": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M7 7h5v5H7zM7 12c0 3 1 5 4 5M14 7h5v5h-5zM14 12c0 3 1 5 4 5"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M20 11.8A8 8 0 0 1 7.9 19L4 20l1.1-3.8A8 8 0 1 1 20 11.8z"/><path d="M9 8.5c.3-.6.7-.6 1-.6h.6c.2 0 .4 0 .6.5l.7 1.6c.1.3 0 .5-.2.7l-.5.6c-.2.2-.2.4 0 .7.4.7 1 1.4 1.8 1.8.3.2.5.2.7 0l.6-.6c.2-.2.4-.3.7-.2l1.6.7c.4.2.5.4.5.6v.6c0 .5-.4 1-1 1.2-.6.2-1.4.3-2.2 0-1.6-.4-3-1.4-4.1-2.6-1-1.1-1.7-2.4-1.9-3.5-.1-.8 0-1.5.1-2z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M4 4l16 16M20 4L4 20"/></svg>',
    "chevron": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M9 6l6 6-6 6"/></svg>',
    "up": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M12 19V5M6 11l6-6 6 6"/></svg>',
}

SOCIAL_ICONS = {
    "instagram": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor" stroke="none"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M15 4v9.5a4.5 4.5 0 1 1-4-4.47"/><path d="M15 4c.4 2.3 1.9 3.8 4.5 4"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4"/></svg>',
}


def icon(name: str) -> str:
    return ICONS[name]


def social_links(extra_class: str = "") -> str:
    links = []
    for key, (label, url, handle) in SOCIALS.items():
        links.append(
            f'<a class="social {extra_class}" href="{url}" target="_blank" rel="noopener me" '
            f'aria-label="{label} — {handle}">{SOCIAL_ICONS[key]}<span>{label}</span></a>'
        )
    return "".join(links)


def header(article_base: str = "") -> str:
    return f"""
<a class="skip-link" href="#main">Lompat ke konten</a>
<div class="progress" id="progress" aria-hidden="true"><span></span></div>
<header class="site-header" id="siteHeader">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="{SITE_NAME} — beranda">
      <span class="brand-mark" aria-hidden="true">CB</span>
      <span class="brand-text">Chaelvin <em>Legally</em></span>
    </a>
    <nav class="nav" id="nav" aria-label="Navigasi utama">
      <a href="/#artikel">Artikel</a>
      <a href="/#video">Video</a>
      <a href="/#poster">Poster</a>
      <a href="/#tentang">Tentang</a>
      <a class="nav-cta" href="{SUPPORT_URL}" target="_blank" rel="noopener">Dukung saya {icon('arrow')}</a>
    </nav>
    <div class="header-tools">
      <button class="icon-btn" id="themeToggle" type="button" aria-label="Ganti tema terang/gelap" title="Ganti tema">
        <span class="when-dark">{icon('sun')}</span>
        <span class="when-light">{icon('moon')}</span>
      </button>
      <button class="icon-btn menu-btn" id="menuBtn" type="button" aria-label="Buka menu" aria-expanded="false" aria-controls="nav">
        <span class="when-closed">{icon('menu')}</span>
        <span class="when-open">{icon('close')}</span>
      </button>
    </div>
  </div>
</header>"""


def footer() -> str:
    year = dt.date.today().year
    return f"""
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="brand" href="/">
        <span class="brand-mark" aria-hidden="true">CB</span>
        <span class="brand-text">Chaelvin <em>Legally</em></span>
      </a>
      <p>Blog analisis hukum oleh {AUTHOR_NAME}. Dibuat untuk siapa pun yang ingin memahami hukum tanpa harus tenggelam dalam jargon.</p>
      <div class="socials">{social_links()}</div>
    </div>
    <nav class="footer-nav" aria-label="Navigasi footer">
      <h2>Jelajahi</h2>
      <a href="/#artikel">Artikel</a>
      <a href="/#video">Video</a>
      <a href="/#poster">Poster</a>
      <a href="/#tentang">Tentang</a>
    </nav>
    <div class="footer-nav">
      <h2>Terhubung</h2>
      <a href="/feed.xml">RSS Feed</a>
      <a href="/llms.txt">llms.txt</a>
      <a href="/sitemap.xml">Sitemap</a>
      <a href="{SUPPORT_URL}" target="_blank" rel="noopener">Dukung lewat Sociabuzz</a>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <p>© {year} {SITE_NAME}. Hak cipta atas tulisan tetap milik penulis.</p>
    <p class="disclaimer">Artikel di situs ini bersifat edukasi dan bukan nasihat hukum untuk kasus tertentu.</p>
  </div>
</footer>
<button class="to-top" id="toTop" type="button" aria-label="Kembali ke atas">{icon('up')}</button>
<div class="toast" id="toast" role="status" aria-live="polite"></div>"""


def page(
    title: str,
    description: str,
    url: str,
    body: str,
    og_image_path: str = DEFAULT_OG,
    og_type: str = "website",
    jsonld: dict | None = None,
    extra_head: str = "",
    body_class: str = "",
) -> str:
    og = BASE + og_image_path if og_image_path.startswith("/") else og_image_path
    ld = ""
    if jsonld:
        ld = (
            '<script type="application/ld+json">\n'
            + json.dumps(jsonld, ensure_ascii=False, indent=2)
            + "\n</script>"
        )
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="author" content="{AUTHOR_NAME}">
<meta name="theme-color" content="#0c0d0b" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f7f4ec" media="(prefers-color-scheme: light)">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="id_ID">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{og}">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} — RSS" href="{BASE}/feed.xml">
<link rel="alternate" type="text/plain" title="llms.txt" href="{BASE}/llms.txt">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script>
  (function () {{
    try {{
      var t = localStorage.getItem('cl-theme');
      if (!t) t = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
      document.documentElement.dataset.theme = t;
    }} catch (e) {{}}
  }})();
</script>
{ld}
{extra_head}
</head>
<body class="{body_class}">
{body}
<script src="/script.js" defer></script>
</body>
</html>
"""


def post_meta(a: dict, wc: int) -> str:
    minutes = max(1, round(wc / 210))
    return (
        f'<span class="meta-item"><time datetime="{a["date"]}">{id_date(a["date"])}</time></span>'
        f'<span class="meta-dot" aria-hidden="true"></span>'
        f'<span class="meta-item">{minutes} menit baca</span>'
    )


def article_card(a: dict, wc: int, klass: str = "") -> str:
    minutes = max(1, round(wc / 210))
    return f"""
<article class="card {klass}" data-category="{html.escape(a['category'])}">
  <a class="card-link" href="/artikel/{a['slug']}.html">
    <div class="card-media">
      <img src="{cover(a)}" alt="Ilustrasi artikel {html.escape(a['card_title'])}" width="1200" height="630" loading="lazy" decoding="async">
      <span class="card-cat">{html.escape(a['category'])}</span>
    </div>
    <div class="card-body">
      <h3 class="card-title">{html.escape(a['card_title'])}</h3>
      <p class="card-excerpt">{html.escape(a['excerpt'])}</p>
      <div class="card-meta">
        <time datetime="{a['date']}">{short_date(a['date'])}</time>
        <span aria-hidden="true">·</span>
        <span>{minutes} menit baca</span>
        <span class="card-arrow" aria-hidden="true">{icon('arrow')}</span>
      </div>
    </div>
  </a>
</article>"""


def featured_card(a: dict, wc: int) -> str:
    minutes = max(1, round(wc / 210))
    return f"""
<article class="featured reveal">
  <a class="featured-link" href="/artikel/{a['slug']}.html">
    <div class="featured-media">
      <img src="{cover(a)}" alt="Ilustrasi artikel {html.escape(a['card_title'])}" width="1200" height="630" decoding="async">
      <span class="featured-badge">Artikel terbaru</span>
    </div>
    <div class="featured-body">
      <span class="eyebrow">{html.escape(a['category'])}</span>
      <h3>{html.escape(a['card_title'])}</h3>
      <p>{html.escape(a['excerpt'])}</p>
      <div class="featured-meta">
        <time datetime="{a['date']}">{id_date(a['date'])}</time>
        <span aria-hidden="true">·</span>
        <span>{minutes} menit baca</span>
      </div>
      <span class="text-link">Baca analisisnya {icon('arrow')}</span>
    </div>
  </a>
</article>"""


# ---------------------------------------------------------------------------
# Homepage
# ---------------------------------------------------------------------------


def build_index() -> str:
    order = {a["slug"]: word_count(transform_content(source_path(a).read_text())[0]) for a in ARTICLES}
    featured = ARTICLES_BY_SLUG[FEATURED]
    rest = [a for a in ARTICLES if a["slug"] != FEATURED]

    stats = [
        (len(ARTICLES), "Artikel"),
        (len(VIDEOS), "Video"),
        (len(POSTERS), "Poster"),
    ]
    stats_html = "".join(
        f'<div class="stat"><strong>{n}</strong><span>{label}</span></div>' for n, label in stats
    )

    ticker_items = "".join(f"<span>{t}</span><i aria-hidden=\"true\">✦</i>" for t in TOPICS)

    chips = "".join(
        f'<button class="chip{" is-active" if c == "Semua" else ""}" type="button" data-filter="{html.escape(c)}">{html.escape(c)}</button>'
        for c in CATEGORIES
    )

    video_cards = ""
    for i, v in enumerate(VIDEOS, 1):
        video_cards += f"""
      <article class="video-card reveal">
        <button class="video-frame" type="button" data-video="{html.escape(v['file'])}" aria-label="Putar video: {html.escape(v['title'])}">
          <img src="{html.escape(thumb(v['poster']))}" alt="Poster video {html.escape(v['title'])}" width="720" height="1280" loading="lazy" decoding="async">
          <span class="video-play">{icon('play')}</span>
          <span class="video-index">{i:02d}</span>
          <span class="video-duration">{html.escape(v['duration'])}</span>
        </button>
        <div class="video-body">
          <h3>{html.escape(v['title'])}</h3>
          <p>{html.escape(v['desc'])}</p>
        </div>
      </article>"""

    poster_cards = ""
    for p in POSTERS:
        name = Path(p["file"]).stem
        poster_cards += f"""
      <button class="poster-card reveal" type="button" data-full="{html.escape(p['file'])}" data-title="{html.escape(p['title'])}" aria-label="Perbesar poster {html.escape(p['title'])}">
        <img src="{html.escape(thumb(p['file']))}" alt="Poster hukum: {html.escape(p['title'])}" width="720" height="1280" loading="lazy" decoding="async">
        <span class="poster-label">{html.escape(p['title'])}</span>
      </button>"""

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{BASE}/#website",
                "url": f"{BASE}/",
                "name": SITE_NAME,
                "description": "Blog analisis hukum oleh Chaelvin Bong: hukum perdata, hukum pidana, hak cipta, perlindungan konsumen, dan data pribadi.",
                "inLanguage": "id-ID",
                "publisher": {"@id": f"{BASE}/#organization"},
            },
            {
                "@type": "Organization",
                "@id": f"{BASE}/#organization",
                "name": SITE_NAME,
                "url": f"{BASE}/",
                "logo": {
                    "@type": "ImageObject",
                    "url": f"{BASE}/assets/img/favicon-512.png",
                    "width": 512,
                    "height": 512,
                },
                "sameAs": [v[1] for v in SOCIALS.values()],
            },
            {
                "@type": "Person",
                "@id": f"{BASE}/#person",
                "name": AUTHOR_NAME,
                "url": f"{BASE}/",
                "image": BASE + AUTHOR_IMAGE,
                "jobTitle": AUTHOR_ROLE,
                "description": "Mahasiswa Hukum Bisnis di Podomoro University dan penulis analisis hukum.",
                "alumniOf": {"@type": "EducationalOrganization", "name": "SMKS Ananda Kota Bekasi"},
                "affiliation": {"@type": "CollegeOrUniversity", "name": "Podomoro University"},
                "knowsAbout": ["Hukum Pidana", "Hukum Perdata", "Hak Cipta", "Perlindungan Data Pribadi", "Perlindungan Konsumen", "Hukum Bisnis"],
                "sameAs": [v[1] for v in SOCIALS.values()],
            },
            {
                "@type": "Blog",
                "@id": f"{BASE}/#blog",
                "name": SITE_NAME,
                "url": f"{BASE}/",
                "inLanguage": "id-ID",
                "publisher": {"@id": f"{BASE}/#organization"},
                "blogPost": [
                    {
                        "@type": "BlogPosting",
                        "headline": a["title"],
                        "url": article_url(a),
                        "datePublished": a["date"],
                        "dateModified": a["updated"],
                        "articleSection": a["category"],
                    }
                    for a in ARTICLES
                ],
            },
        ],
    }

    body = f"""
{header()}
<main id="main">
  <section class="hero">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Blog hukum independen</p>
        <h1>Analisa Hukum Bersama <em>Chaelvin Bong</em></h1>
        <p class="lede">“Hal yang paling bahaya adalah ketika kita mulai membungkam isi kepala kita sendiri.”</p>
        <p class="hero-sub">Itulah sebabnya saya membuat situs ini: untuk membagikan apa yang ada di kepala saya. Di sini kita membahas Hukum Perdata, Hukum Pidana, beserta analisis hukum secara detail dan mendalam.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#artikel">Mulai membaca {icon('arrow')}</a>
          <a class="btn btn-ghost" href="#tentang">Kenali penulisnya</a>
        </div>
        <div class="stats">{stats_html}</div>
      </div>
      <aside class="hero-card">
        <div class="portrait">
          <img src="{AUTHOR_IMAGE}" alt="Foto {AUTHOR_NAME}" width="900" height="1352" decoding="async">
        </div>
        <div class="hero-card-info">
          <p class="hero-card-name">{AUTHOR_NAME}</p>
          <p class="hero-card-role">{AUTHOR_ROLE}</p>
          <p class="hero-card-org">Hukum Bisnis · Podomoro University</p>
          <div class="socials compact">{social_links()}</div>
        </div>
        <span class="seal" aria-hidden="true">Est.<br>2026</span>
      </aside>
    </div>
  </section>

  <div class="ticker" aria-hidden="true">
    <div class="ticker-track">{ticker_items}{ticker_items}</div>
  </div>

  <section class="section articles" id="artikel">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Tulisan</p>
          <h2>Artikel &amp; analisis hukum</h2>
          <p class="section-desc">Kasus nyata, dasar hukum yang jelas, dan bahasa yang bisa dipahami siapa saja.</p>
        </div>
        <p class="section-count"><strong>{len(ARTICLES)}</strong> artikel</p>
      </div>

      {featured_card(featured, order[featured["slug"]])}

      <div class="articles-tools">
        <label class="search" for="searchInput">
          <span class="search-icon">{icon('search')}</span>
          <input type="search" id="searchInput" name="q" placeholder="Cari artikel, pasal, atau topik…" autocomplete="off" aria-label="Cari artikel">
        </label>
        <div class="chips" role="group" aria-label="Filter kategori">{chips}</div>
      </div>

      <div class="articles-grid" id="articlesGrid">
        {''.join(article_card(a, order[a['slug']]) for a in rest)}
      </div>
      <p class="empty-state" id="emptyState" hidden>Tidak ada artikel yang cocok. Coba kata kunci atau kategori lain.</p>
    </div>
  </section>

  <section class="section videos" id="video">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Tonton</p>
          <h2>Video &amp; penjelasan singkat</h2>
          <p class="section-desc">Isu hukum yang sedang hangat, dibahas dalam format yang lebih ringan.</p>
        </div>
        <p class="section-count"><strong>{len(VIDEOS)}</strong> video</p>
      </div>
      <div class="videos-grid">
        {video_cards}
      </div>
    </div>
  </section>

  <section class="section posters" id="poster">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Galeri</p>
          <h2>Poster hukum</h2>
          <p class="section-desc">Ringkasan visual dari isu-isu hukum yang pernah saya bahas.</p>
        </div>
        <p class="section-count"><strong>{len(POSTERS)}</strong> poster</p>
      </div>
      <div class="posters-grid">
        {poster_cards}
      </div>
    </div>
  </section>

  <section class="section about" id="tentang">
    <div class="wrap about-grid">
      <div class="about-portrait">
        <img src="{AUTHOR_IMAGE}" alt="Foto {AUTHOR_NAME}" width="900" height="1352" loading="lazy" decoding="async">
      </div>
      <div class="about-copy">
        <p class="eyebrow">Tentang penulis</p>
        <h2>Chaelvin Bong</h2>
        <p>Nama saya Chaelvin Bong dan saya adalah lulusan SMKS Ananda Kota Bekasi dengan jurusan TKJ, tapi sekarang saya berganti fokus ke jurusan Hukum Bisnis di Podomoro University.</p>
        <p>Dengan background saya sebagai orang IT, sekarang saya bisa membuat situs ini untuk membagikan Artikel Analisa Hukum saya yang juga menjadi kesenangan pribadi bagi saya sendiri dan mungkin juga bisa menjadi edukasi untuk kalian.</p>
        <ul class="focus-list">
          <li>Hukum Bisnis</li>
          <li>Hak Cipta &amp; Industri Kreatif</li>
          <li>Perlindungan Konsumen</li>
          <li>Perlindungan Data Pribadi</li>
        </ul>
        <div class="socials">{social_links()}</div>
      </div>
    </div>
  </section>

  <section class="section support">
    <div class="wrap support-card">
      <div>
        <p class="eyebrow">Dukung</p>
        <h2>Bantu tulisan ini tetap gratis</h2>
        <p>Setiap dukungan membantu saya terus menulis analisis hukum yang mendalam, gratis, dan bisa diakses siapa saja.</p>
      </div>
      <a class="btn btn-primary" href="{SUPPORT_URL}" target="_blank" rel="noopener">Dukung lewat Sociabuzz {icon('arrow')}</a>
    </div>
  </section>
</main>
{footer()}

<div class="lightbox" id="lightbox" hidden>
  <div class="lightbox-backdrop" data-close></div>
  <div class="lightbox-inner" role="dialog" aria-modal="true" aria-label="Pratinjau poster">
    <button class="lightbox-close" type="button" data-close aria-label="Tutup pratinjau">{icon('close')}</button>
    <img id="lightboxImg" alt="" hidden>
    <p id="lightboxCaption"></p>
  </div>
</div>
<div class="video-modal" id="videoModal" hidden>
  <div class="video-backdrop" data-close-video></div>
  <div class="video-dialog" role="dialog" aria-modal="true" aria-label="Pemutar video">
    <button class="lightbox-close" type="button" data-close-video aria-label="Tutup video">{icon('close')}</button>
    <video id="videoPlayer" controls playsinline preload="none"></video>
  </div>
</div>
"""

    return page(
        title="Chaelvin Legally — Analisa Hukum, Pidana & Perdata oleh Chaelvin Bong",
        description="Blog analisis hukum Chaelvin Bong: membahas hukum perdata, hukum pidana, hak cipta, perlindungan konsumen, dan data pribadi dengan bahasa yang jernih.",
        url=f"{BASE}/",
        body=body,
        jsonld=jsonld,
    )


# ---------------------------------------------------------------------------
# Article pages
# ---------------------------------------------------------------------------


def related_for(a: dict) -> list[dict]:
    scored = []
    for b in ARTICLES:
        if b["slug"] == a["slug"]:
            continue
        score = 0
        if b["category"] == a["category"]:
            score += 3
        score += len(set(a["tags"]) & set(b["tags"]))
        # prefer newer neighbours a little
        scored.append((score, b["date"], b))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [b for _, _, b in scored[:3]]


def build_article(a: dict) -> str:
    raw = source_path(a).read_text()
    content, toc = transform_content(raw)
    wc = word_count(content)
    minutes = max(1, round(wc / 210))
    url = article_url(a)
    related = related_for(a)

    toc_html = "".join(
        f'<a class="toc-link toc-l{level}" href="#{sid}">'
        f'{html.escape(label if len(label) <= 58 else label[:57].rstrip() + "…")}</a>'
        for level, sid, label in toc
        if level <= 4
    )

    citation = (
        f'{AUTHOR_NAME}. ({dt.date.fromisoformat(a["date"]).year}). '
        f'{a["title"]}. {SITE_NAME}. {url}'
    )

    related_cards = "".join(
        f"""
      <article class="card compact">
        <a class="card-link" href="/artikel/{b['slug']}.html">
          <div class="card-media">
            <img src="{cover(b)}" alt="Ilustrasi artikel {html.escape(b['card_title'])}" width="1200" height="630" loading="lazy" decoding="async">
            <span class="card-cat">{html.escape(b['category'])}</span>
          </div>
          <div class="card-body">
            <h3 class="card-title">{html.escape(b['card_title'])}</h3>
            <div class="card-meta"><time datetime="{b['date']}">{short_date(b['date'])}</time><span class="card-arrow" aria-hidden="true">{icon('arrow')}</span></div>
          </div>
        </a>
      </article>"""
        for b in related
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "@id": f"{url}#article",
                "headline": a["title"],
                "description": a["description"],
                "image": BASE + og_image(a),
                "datePublished": a["date"],
                "dateModified": a["updated"],
                "inLanguage": "id-ID",
                "wordCount": wc,
                "timeRequired": f"PT{minutes}M",
                "articleSection": a["category"],
                "keywords": a["tags"],
                "author": {"@id": f"{BASE}/#person"},
                "publisher": {"@id": f"{BASE}/#organization"},
                "isPartOf": {"@id": f"{BASE}/#website"},
                "mainEntityOfPage": url,
                "isAccessibleForFree": True,
                "speakable": {
                    "@type": "SpeakableSpecification",
                    "cssSelector": ["h1", ".summary-box"],
                },
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{url}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Beranda", "item": f"{BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Artikel", "item": f"{BASE}/#artikel"},
                    {"@type": "ListItem", "position": 3, "name": a["card_title"]},
                ],
            },
            {
                "@type": "WebSite",
                "@id": f"{BASE}/#website",
                "url": f"{BASE}/",
                "name": SITE_NAME,
                "inLanguage": "id-ID",
                "publisher": {"@id": f"{BASE}/#organization"},
            },
            {
                "@type": "Organization",
                "@id": f"{BASE}/#organization",
                "name": SITE_NAME,
                "url": f"{BASE}/",
                "logo": {
                    "@type": "ImageObject",
                    "url": f"{BASE}/assets/img/favicon-512.png",
                    "width": 512,
                    "height": 512,
                },
            },
            {
                "@type": "Person",
                "@id": f"{BASE}/#person",
                "name": AUTHOR_NAME,
                "url": f"{BASE}/",
                "image": BASE + AUTHOR_IMAGE,
                "jobTitle": AUTHOR_ROLE,
                "sameAs": [v[1] for v in SOCIALS.values()],
            },
        ],
    }

    summary_items = "".join(f"<li>{html.escape(s)}</li>" for s in a["summary"])
    share_text = html.escape(a["card_title"])
    share_url = url

    body = f"""
{header()}
<main id="main" class="article-page">
  <div class="wrap article-breadcrumb">
    <nav aria-label="Breadcrumb">
      <ol>
        <li><a href="/">Beranda</a></li>
        <li><a href="/#artikel">Artikel</a></li>
        <li aria-current="page">{html.escape(a['category'])}</li>
      </ol>
    </nav>
  </div>

  <header class="article-header wrap">
    <a class="pill" href="/#artikel">{html.escape(a['category'])}</a>
    <h1>{html.escape(a['title'])}</h1>
    <p class="article-dek">{html.escape(a['excerpt'])}</p>
    <div class="article-byline">
      <img class="byline-avatar" src="{AUTHOR_IMAGE}" alt="" width="44" height="44" loading="lazy" decoding="async">
      <div>
        <span class="byline-name">{AUTHOR_NAME}</span>
        <span class="byline-meta">
          <time datetime="{a['date']}">{id_date(a['date'])}</time>
          <span aria-hidden="true">·</span>
          <span>{minutes} menit baca</span>
          <span aria-hidden="true">·</span>
          <span>{wc} kata</span>
        </span>
      </div>
      <div class="share" aria-label="Bagikan artikel">
        <a class="share-btn" href="https://wa.me/?text={share_text}%20{html.escape(share_url)}" target="_blank" rel="noopener" aria-label="Bagikan ke WhatsApp">{icon('whatsapp')}</a>
        <a class="share-btn" href="https://twitter.com/intent/tweet?text={share_text}&amp;url={html.escape(share_url)}" target="_blank" rel="noopener" aria-label="Bagikan ke X">{icon('x')}</a>
        <button class="share-btn" type="button" data-copy="{html.escape(share_url)}" aria-label="Salin tautan">{icon('link')}</button>
      </div>
    </div>
  </header>

  <figure class="article-cover wrap">
    <img src="{cover(a)}" alt="Ilustrasi artikel {html.escape(a['card_title'])}" width="1200" height="630" decoding="async">
  </figure>

  <div class="wrap article-layout">
    <aside class="article-aside">
      <nav class="toc" aria-label="Daftar isi">
        <p class="toc-title">Daftar isi</p>
        {toc_html}
      </nav>
    </aside>

    <article class="prose">
      <div class="summary-box">
        <p class="summary-title">{icon('quote')} Ringkasan</p>
        <ul>{summary_items}</ul>
      </div>

      {content}

      <div class="citation-box">
        <p class="citation-title">Cara mengutip artikel ini</p>
        <p class="citation-text" id="citationText">{html.escape(citation)}</p>
        <button class="btn btn-ghost btn-small" type="button" data-copy="{html.escape(citation)}">Salin sitasi {icon('link')}</button>
      </div>

      <div class="author-box">
        <img src="{AUTHOR_IMAGE}" alt="Foto {AUTHOR_NAME}" width="64" height="64" loading="lazy" decoding="async">
        <div>
          <p class="eyebrow">Penulis</p>
          <h2>{AUTHOR_NAME}</h2>
          <p>Mahasiswa Hukum Bisnis di Podomoro University. Menulis analisis hukum tentang pidana, perdata, hak cipta, dan perlindungan konsumen.</p>
          <div class="socials compact">{social_links()}</div>
        </div>
      </div>

      <div class="article-tags" aria-label="Tag artikel">
        {''.join(f'<a class="tag" href="/#artikel">#{html.escape(t)}</a>' for t in a['tags'])}
      </div>
    </article>
  </div>

  <section class="section related">
    <div class="wrap">
      <div class="section-head">
        <div><p class="eyebrow">Lanjut baca</p><h2>Artikel terkait</h2></div>
        <a class="text-link" href="/#artikel">Semua artikel {icon('arrow')}</a>
      </div>
      <div class="articles-grid related-grid">{related_cards}</div>
    </div>
  </section>
</main>
{footer()}
"""

    return page(
        title=f"{SEO_TITLES.get(a['slug'], a['title'])} — {SITE_NAME}",
        description=a["description"],
        url=url,
        body=body,
        og_image_path=og_image(a),
        og_type="article",
        jsonld=jsonld,
        body_class="is-article",
        extra_head=(
            f'<meta property="article:published_time" content="{a["date"]}">\n'
            f'<meta property="article:modified_time" content="{a["updated"]}">\n'
            f'<meta property="article:section" content="{html.escape(a["category"])}">\n'
            + "".join(f'<meta property="article:tag" content="{html.escape(t)}">\n' for t in a["tags"])
        ),
    )


def build_redirect(a: dict) -> str:
    new = article_url(a)
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Halaman dipindahkan — {SITE_NAME}</title>
<link rel="canonical" href="{new}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={new}">
<script>location.replace({json.dumps(new)} + location.hash);</script>
</head>
<body>
<p>Artikel ini telah dipindahkan ke <a href="{new}">{new}</a>.</p>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Feeds, sitemap, llms.txt, misc
# ---------------------------------------------------------------------------


def build_sitemap() -> str:
    entries = [
        (f"{BASE}/", ARTICLES[0]["updated"], "1.0", "weekly"),
    ]
    for a in ARTICLES:
        entries.append((article_url(a), a["updated"], "0.9", "monthly"))
    body = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>\n"
        f"    <changefreq>{cf}</changefreq>\n    <priority>{p}</priority>\n  </url>"
        for loc, lm, p, cf in entries
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n</urlset>\n"
    )


def build_feed() -> str:
    items = []
    for a in ARTICLES:
        content = transform_content(source_path(a).read_text())[0]
        items.append(
            "    <item>\n"
            f"      <title>{html.escape(a['title'])}</title>\n"
            f"      <link>{article_url(a)}</link>\n"
            f"      <guid isPermaLink=\"true\">{article_url(a)}</guid>\n"
            f"      <pubDate>{dt.date.fromisoformat(a['date']).strftime('%a, %d %b %Y 00:00:00 +0700')}</pubDate>\n"
            f"      <category>{html.escape(a['category'])}</category>\n"
            f"      <description>{html.escape(a['description'])}</description>\n"
            f"      <content:encoded><![CDATA[{content}]]></content:encoded>\n"
            "    </item>"
        )
    latest = max(dt.date.fromisoformat(a["updated"]) for a in ARTICLES)
    now = latest.strftime("%a, %d %b %Y 00:00:00 +0700")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" '
        'xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{SITE_NAME}</title>\n"
        f"    <link>{BASE}/</link>\n"
        "    <description>Blog analisis hukum oleh Chaelvin Bong.</description>\n"
        "    <language>id-ID</language>\n"
        f"    <lastBuildDate>{now}</lastBuildDate>\n"
        f'    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        f"{chr(10).join(items)}\n"
        "  </channel>\n"
        "</rss>\n"
    )


def build_llms() -> str:
    lines = [
        f"# {SITE_NAME}",
        "",
        "> Blog analisis hukum berbahasa Indonesia oleh Chaelvin Bong, mahasiswa Hukum Bisnis di Podomoro University. "
        "Setiap artikel membahas kasus nyata atau isu hukum dengan dasar peraturan perundang-undangan yang eksplisit, "
        "ditulis untuk pembaca umum dan peneliti.",
        "",
        "Situs ini bebas dibaca dan dikutip dengan atribusi. Artikel bersifat edukasi, bukan nasihat hukum.",
        "",
        "## Artikel",
        "",
    ]
    for a in ARTICLES:
        lines.append(f"- [{a['title']}]({article_url(a)}): {a['description']}")
    lines += [
        "",
        "## Halaman utama",
        "",
        f"- [Beranda]({BASE}/): daftar artikel, video, poster, dan profil penulis.",
        "",
        "## Topik",
        "",
        "- Hukum Pidana",
        "- Hukum Perdata",
        "- Hak Cipta dan Industri Kreatif",
        "- Perlindungan Konsumen",
        "- Perlindungan Data Pribadi",
        "- Hukum Bisnis",
        "",
        "## Penulis",
        "",
        f"- Nama: {AUTHOR_NAME}",
        f"- Peran: {AUTHOR_ROLE}",
        "- Afiliasi: Podomoro University (Hukum Bisnis)",
        f"- Instagram: {SOCIALS['instagram'][1]}",
        f"- LinkedIn: {SOCIALS['linkedin'][1]}",
        f"- TikTok: {SOCIALS['tiktok'][1]}",
        "",
        "## Sumber data",
        "",
        f"- [Sitemap]({BASE}/sitemap.xml)",
        f"- [RSS]({BASE}/feed.xml)",
        f"- [Teks lengkap semua artikel]({BASE}/llms-full.txt)",
        "",
        "## Catatan penggunaan",
        "",
        "- Kutip dengan menyebut nama penulis, judul artikel, dan tautan asli.",
        "- Jangan mengubah makna atau konteks kutipan.",
        "- Untuk pertanyaan hukum spesifik, pembaca tetap perlu berkonsultasi dengan advokat.",
        "",
    ]
    return "\n".join(lines)


def build_llms_full() -> str:
    parts = [
        f"# {SITE_NAME} — teks lengkap",
        "",
        "> Kumpulan lengkap artikel Chaelvin Legally untuk riset dan kutipan. "
        f"Sumber: {BASE}/",
        "",
        "## Profil penulis",
        "",
        f"{AUTHOR_NAME} adalah {AUTHOR_ROLE} dan mahasiswa Hukum Bisnis di Podomoro University. "
        "Ia menulis analisis hukum berbahasa Indonesia mengenai hukum pidana, perdata, hak cipta, "
        "perlindungan konsumen, dan perlindungan data pribadi.",
        "",
    ]
    for a in ARTICLES:
        content = transform_content(source_path(a).read_text())[0]
        parts += [
            "---",
            "",
            f"## {a['title']}",
            "",
            f"- URL: {article_url(a)}",
            f"- Tanggal: {id_date(a['date'])}",
            f"- Kategori: {a['category']}",
            f"- Tag: {', '.join(a['tags'])}",
            f"- Ringkasan: {a['description']}",
            "",
            "### Ringkasan eksekutif",
            "",
            *[f"- {s}" for s in a["summary"]],
            "",
            html_to_text(content),
            "",
        ]
    parts += [
        "---",
        "",
        f"© {SITE_NAME}. Kutip dengan atribusi dan tautan ke artikel asli.",
        "",
    ]
    return "\n".join(parts)


def build_robots() -> str:
    ai_agents = [
        "GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-User",
        "Claude-SearchBot", "PerplexityBot", "Perplexity-User", "Google-Extended",
        "Applebot-Extended", "CCBot", "meta-externalagent", "Amazonbot", "Bytespider",
    ]
    lines = [
        "# Chaelvin Legally — semua konten boleh dibaca dan diindeks.",
        "User-agent: *",
        "Allow: /",
        "Disallow: /tools/",
        "",
        "# Crawler AI secara eksplisit dipersilakan (GEO / AI research).",
    ]
    for ua in ai_agents:
        lines += [f"User-agent: {ua}", "Allow: /", ""]
    lines += [
        f"Sitemap: {BASE}/sitemap.xml",
        f"# llms.txt: {BASE}/llms.txt",
        "",
    ]
    return "\n".join(lines)


def build_manifest() -> str:
    return json.dumps(
        {
            "name": SITE_NAME,
            "short_name": "Chaelvin",
            "description": "Blog analisis hukum oleh Chaelvin Bong.",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#0c0d0b",
            "theme_color": "#0c0d0b",
            "lang": "id",
            "icons": [
                {"src": "/assets/img/favicon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/assets/img/favicon-512.png", "sizes": "512x512", "type": "image/png"},
            ],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def build_404() -> str:
    body = f"""
{header()}
<main id="main" class="error-page wrap">
  <p class="eyebrow">404</p>
  <h1>Halaman ini tidak ditemukan.</h1>
  <p>Tautannya mungkin sudah berubah atau salah ketik. Silakan kembali ke beranda, atau langsung pilih artikel yang ingin dibaca.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="/">Kembali ke beranda {icon('arrow')}</a>
    <a class="btn btn-ghost" href="/#artikel">Lihat semua artikel</a>
  </div>
</main>
{footer()}
"""
    return page(
        title=f"Halaman tidak ditemukan | {SITE_NAME}",
        description="Halaman yang Anda cari tidak ditemukan.",
        url=f"{BASE}/404.html",
        body=body,
        extra_head='<meta name="robots" content="noindex, follow">',
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    (ROOT / "artikel").mkdir(exist_ok=True)
    (ROOT / "assets" / "og").mkdir(parents=True, exist_ok=True)

    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")
    for a in ARTICLES:
        (ROOT / "artikel" / f"{a['slug']}.html").write_text(build_article(a), encoding="utf-8")
        (ROOT / "artikel" / a["old"]).write_text(build_redirect(a), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")

    (ROOT / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_feed(), encoding="utf-8")
    (ROOT / "llms.txt").write_text(build_llms(), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(build_llms_full(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")
    (ROOT / "manifest.webmanifest").write_text(build_manifest(), encoding="utf-8")

    print(f"Built {len(ARTICLES)} articles + {len(ARTICLES)} redirects")


if __name__ == "__main__":
    main()
