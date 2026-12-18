"""Metadata for every article on Chaelvin Legally V2.

The prose itself lives in content/<slug>.html. This module only holds
editorial metadata, SEO copy, and relationships between articles.
"""

from __future__ import annotations

SITE = {
    "name": "Chaelvin Legally",
    "base": "https://chaelvinlegally.web.id",
    "tagline": "Analisa hukum bersama Chaelvin Bong",
    "description": (
        "Blog analisis hukum oleh Chaelvin Bong: hukum pidana, perdata, hak cipta, "
        "perlindungan konsumen, dan data pribadi, ditulis dengan bahasa yang jernih."
    ),
    "author": "Chaelvin Bong",
    "author_role": "Mahasiswa Hukum Bisnis & penulis analisis hukum",
    "author_bio": (
        "Nama saya Chaelvin Bong. Saya lulusan SMKS Ananda Kota Bekasi jurusan TKJ, "
        "kini menempuh Hukum Bisnis di Podomoro University. Situs ini tempat saya "
        "membagikan analisa hukum yang saya pelajari dan sukai."
    ),
    "university": "Podomoro University",
    "school": "SMKS Ananda Kota Bekasi",
    "instagram": "https://www.instagram.com/yesitsvin_/",
    "tiktok": "https://www.tiktok.com/@chaelvin_bong",
    "linkedin": "https://www.linkedin.com/in/chaelvin-bong-a5a801290/",
    "support": "https://sociabuzz.com/chaelvinnn/tribe",
    "adsense": "ca-pub-6367812763942110",
    "analytics": "G-2V7ZRGVD97",
}

CATEGORIES = [
    "Perlindungan Konsumen",
    "Hak Cipta",
    "Perlindungan Data",
    "Perlindungan Anak",
    "Hukum Transportasi",
]

ARTICLES = [
    {
        "slug": "kehilangan-parkiran-sekolah-swasta",
        "legacy": "Tanggung Jawab Sekolah Swasta di Area Parkiran.html",
        "title": "Apakah Sekolah Swasta Wajib Bertanggung Jawab Apabila Terjadi Kehilangan di Area Parkiran Sekolah?",
        "card": "Kehilangan di Parkiran Sekolah: Siapa yang Wajib Bertanggung Jawab?",
        "seo_title": "Kehilangan di Parkiran Sekolah: Tanggung Jawab Hukum",
        "description": (
            "Apakah sekolah swasta bertanggung jawab atas kehilangan di parkiran? "
            "Telaah Pasal 1706-1707 KUH Perdata, hak konsumen, dan klausula baku."
        ),
        "excerpt": (
            "Papan “bukan tanggung jawab sekolah” tidak otomatis membebaskan sekolah. "
            "KUH Perdata dan UU Perlindungan Konsumen berkata lain."
        ),
        "date": "2026-08-11",
        "updated": "2026-08-11",
        "category": "Perlindungan Konsumen",
        "tags": ["Perlindungan Konsumen", "KUH Perdata", "Klausula Baku", "Parkiran Sekolah"],
        "related": ["promo-harga-khusus-ecommerce", "kekerasan-anak-daycare-little-aresha-jogja"],
    },
    {
        "slug": "promo-harga-khusus-ecommerce",
        "legacy": "Pelanggaran Pada Promo Terbatas.html",
        "title": "Promosi Harga Khusus dalam E-Commerce Ditinjau dari Pasal 12 Undang-Undang Nomor 8 Tahun 1999 Tentang Perlindungan Konsumen",
        "card": "Promo Harga Khusus di E-Commerce: Kapan Termasuk Pelanggaran?",
        "seo_title": "Promo Harga Khusus di E-Commerce: Kapan Melanggar UU?",
        "description": (
            "Kapan promo harga khusus di e-commerce melanggar Pasal 12 UU Perlindungan "
            "Konsumen? Simak unsur pelanggaran dan sanksi pidana Pasal 62."
        ),
        "excerpt": (
            "Diskon terbatas yang sejak awal tidak dimaksudkan untuk dipenuhi bukan "
            "sekadar strategi pemasaran. Ini ancaman pidana yang menyertainya."
        ),
        "date": "2026-08-09",
        "updated": "2026-08-09",
        "category": "Perlindungan Konsumen",
        "tags": ["Perlindungan Konsumen", "E-Commerce", "Pasal 12 UUPK", "Promosi Harga"],
        "related": ["kehilangan-parkiran-sekolah-swasta", "pembajakan-byon-combat-showbiz-vol-5"],
    },
    {
        "slug": "kebocoran-data-pendidikan",
        "legacy": "Kebocoran Data Pendidikan.html",
        "title": "UU Perlindungan Data Pribadi: Mengapa Kebocoran Data Pendidikan Masih Terus Terjadi?",
        "card": "Kebocoran Data Pendidikan dan UU Perlindungan Data Pribadi",
        "seo_title": "Kebocoran Data Pendidikan dan UU PDP: Analisis Hukum",
        "description": (
            "Mengapa data pendidikan terus bocor? Analisis Pasal 3, 4, dan 16 UU PDP "
            "serta risiko penyalahgunaan nilai dan identitas siswa."
        ),
        "excerpt": (
            "Nilai mata pelajaran pun bisa menjadi bahan penipuan. UU PDP menempatkan "
            "data pendidikan sebagai data yang wajib dilindungi."
        ),
        "date": "2026-07-13",
        "updated": "2026-07-13",
        "category": "Perlindungan Data",
        "tags": ["UU PDP", "Data Pribadi", "Privasi", "Pendidikan", "Keamanan Siber"],
        "related": ["pembajakan-byon-combat-showbiz-vol-5", "promo-harga-khusus-ecommerce"],
    },
    {
        "slug": "kecelakaan-kai-green-sm-bekasi-timur",
        "legacy": "Kecelakaan KAI Green SM.html",
        "title": "Aktifitas Pada Area Rel Kereta Api: Analisa Kasus Kecelakaan KAI dan Green SM",
        "card": "Kecelakaan KAI dan Taksi Listrik Green SM: Siapa yang Berbenah?",
        "seo_title": "Kecelakaan KAI vs Green SM Bekasi: Analisis Hukum",
        "description": (
            "Telaah hukum kecelakaan KAI dan taksi listrik Green SM di Bekasi Timur: "
            "tanggung jawab pengemudi, kewajiban perusahaan, dan masalah perlintasan."
        ),
        "excerpt": (
            "Taksi listrik mogok di rel, tiga kereta terlibat. Siapa yang bertanggung "
            "jawab dan pasal apa yang berlaku?"
        ),
        "date": "2026-05-05",
        "updated": "2026-05-05",
        "category": "Hukum Transportasi",
        "tags": ["Kecelakaan Kereta", "Green SM", "KAI", "Kelalaian", "Perlintasan"],
        "related": ["kekerasan-anak-daycare-little-aresha-jogja", "kehilangan-parkiran-sekolah-swasta"],
    },
    {
        "slug": "kekerasan-anak-daycare-little-aresha-jogja",
        "legacy": "Kekerasan Terhadap Anak Kecil di Daycare.html",
        "title": "Kekerasan Terhadap Anak Kecil di Daycare Little Aresha Jogja: Perlunya Perhatian Lebih Serius dari Masyarakat dan Pemerintah",
        "card": "Kekerasan Anak di Daycare Little Aresha Jogja: Kelalaian Berlapis",
        "seo_title": "Kekerasan Anak di Daycare: Kelalaian dan Sanksi Hukum",
        "description": (
            "Analisis kelalaian Daycare Little Aresha Jogja: standar izin dan pengawasan, "
            "kewajiban penyelenggara, serta ancaman pidana UU Perlindungan Anak."
        ),
        "excerpt": (
            "Daycare tanpa izin, pengawasan yang bolong, dan kekerasan yang berulang. "
            "Ini rantai kelalaian dan sanksi hukumnya."
        ),
        "date": "2026-04-30",
        "updated": "2026-04-30",
        "category": "Perlindungan Anak",
        "tags": ["Perlindungan Anak", "Daycare", "Kelalaian", "UU 23/2002", "Pengawasan"],
        "related": ["perundungan-maut-silva-malang-dakwaan-anak", "kehilangan-parkiran-sekolah-swasta"],
    },
    {
        "slug": "perundungan-maut-silva-malang-dakwaan-anak",
        "legacy": "Perundungan Maut Silva Malang Dakwaan Anak.html",
        "title": "Perundungan Maut Siswi SMAN 7 Malang: Dakwaan Berlapis, Batas Pidana Anak, dan Alasan Publik Menuntut Sidang Terbuka",
        "card": "Perundungan Maut Silva Malang: Dakwaan Berlapis dan Batas Pidana Anak",
        "seo_title": "Perundungan Maut Silva Malang: Dakwaan dan Pidana Anak",
        "description": (
            "Analisis hukum perkara perundungan maut Silva Nur Intania Putri: dakwaan "
            "Pasal 459/458 KUHP 2023, penyertaan, Pasal 76C jo. 80 UU Perlindungan Anak, "
            "dan batas pidana anak menurut UU SPPA."
        ),
        "excerpt": (
            "Empat ABH menghadapi dakwaan pembunuhan berencana hingga kekerasan anak "
            "yang mematikan. Bagaimana KUHP 2023 dan UU SPPA membaca perkara ini?"
        ),
        "date": "2026-12-19",
        "updated": "2026-12-19",
        "category": "Perlindungan Anak",
        "tags": ["Perlindungan Anak", "KUHP 2023", "UU SPPA", "Pembunuhan Berencana", "Perundungan"],
        "related": ["kekerasan-anak-daycare-little-aresha-jogja", "kehilangan-parkiran-sekolah-swasta"],
    },
    {
        "slug": "pembajakan-byon-combat-showbiz-vol-5",
        "legacy": "Pembajakan Byon Combat Showbiz Vol 5.html",
        "title": "Penayangan Ulang Byon Combat Showbiz Vol 5: Sengketa Hak Cipta dalam Industri Kreatif Digital",
        "card": "Pembajakan Siaran Byon Combat Vol 5: Hak Cipta di Era Digital",
        "seo_title": "Pembajakan Siaran Byon Combat Vol 5: Kajian Hak Cipta",
        "description": (
            "Kajian hukum penayangan ulang Byon Combat Showbiz Vol 5 di TikTok: unsur "
            "Pasal 113 UU Hak Cipta, kerugian promotor, dan restorative justice."
        ),
        "excerpt": (
            "Siaran ulang tanpa izin di TikTok berujung ganti rugi Rp1 miliar. Apa unsur "
            "Pasal 113 UU Hak Cipta yang terpenuhi?"
        ),
        "date": "2026-03-23",
        "updated": "2026-03-23",
        "category": "Hak Cipta",
        "tags": ["Hak Cipta", "UU 28/2014", "Byon Combat", "TikTok", "Restorative Justice"],
        "related": ["promo-harga-khusus-ecommerce", "kebocoran-data-pendidikan"],
    },
]

BY_SLUG = {a["slug"]: a for a in ARTICLES}

LEGACY_TO_SLUG = {a["legacy"]: a["slug"] for a in ARTICLES}
