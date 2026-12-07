#!/usr/bin/env python3
"""Static site builder for Chaelvin Legally V2.

Run from the repository root:

    python3 tools/build.py

It reads content/<slug>.html and tools/articles.py, then writes the complete
site: home, article pages, legacy redirects, sitemap, RSS, robots, llms.txt,
llms-full.txt, manifest, and 404. No third-party build tools required.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path

from articles import ARTICLES, BY_SLUG, CATEGORIES, SITE

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
BASE = SITE["base"].rstrip("/")
PERSON_ID = f"{BASE}/#person"
ORG_ID = f"{BASE}/#organization"
WEBSITE_ID = f"{BASE}/#website"

MONTHS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
SHORT_MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
]


def page_title(text: str) -> str:
    """Keep the title inside the useful SERP width; brand only when it fits."""
    suffix = f" — {SITE['name']}"
    return text + suffix if len(text) + len(suffix) <= 62 else text


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def esc(value: str) -> str:
    return html.escape(value, quote=True)


def date_obj(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def id_date(value: str) -> str:
    d = date_obj(value)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def short_date(value: str) -> str:
    d = date_obj(value)
    return f"{d.day:02d} {SHORT_MONTHS[d.month - 1]} {d.year}"


def strip_tags(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def words(value: str) -> int:
    return len(strip_tags(value).split())


def reading_minutes(count: int) -> int:
    return max(1, round(count / 200))


def article_body(slug: str) -> str:
    return (CONTENT / f"{slug}.html").read_text(encoding="utf-8").strip()


def article_url(slug: str) -> str:
    return f"{BASE}/artikel/{slug}.html"


def og_path(slug: str | None) -> str:
    return f"/assets/og/{slug}.jpg" if slug else "/assets/og/home.jpg"


def toc_items(body: str) -> list[dict[str, str]]:
    items = []
    for match in re.finditer(r"<h([23]) id=\"([^\"]+)\"[^>]*>(.*?)</h\1>", body, re.S):
        level, anchor, text = match.groups()
        items.append({"level": level, "id": anchor, "text": strip_tags(text)})
    return items


def body_markdown(body: str) -> str:
    """Very small HTML -> Markdown converter for llms-full.txt."""
    md = body
    md = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n\n## \1\n\n", md, flags=re.S)
    md = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n\n### \1\n\n", md, flags=re.S)
    md = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", r"\n\n> \1\n\n", md, flags=re.S)
    md = re.sub(r"</li>\s*", "\n", md, flags=re.S)
    md = re.sub(r"<li[^>]*>", "- ", md, flags=re.S)
    md = re.sub(r"<(?:ul|ol)[^>]*>|</(?:ul|ol)>", "\n", md, flags=re.S)
    md = re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", r"[\2](\1)", md, flags=re.S)
    md = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", md, flags=re.S)
    md = re.sub(r"<b[^>]*>(.*?)</b>", r"**\1**", md, flags=re.S)
    md = re.sub(r"<em[^>]*>(.*?)</em>", r"*\1*", md, flags=re.S)
    md = re.sub(r"<i[^>]*>(.*?)</i>", r"*\1*", md, flags=re.S)
    md = re.sub(r"<br\s*/?>", "\n", md, flags=re.I)
    md = re.sub(r"</p>\s*", "\n\n", md, flags=re.S)
    md = re.sub(r"<p[^>]*>", "", md, flags=re.S)
    md = re.sub(r"<[^>]+>", "", md)
    md = html.unescape(md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def icon(name: str) -> str:
    paths = {
        "arrow": '<path d="M4 12h15M13 6l6 6-6 6"/>',
        "up-right": '<path d="M7 17 17 7M8 7h9v9"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        "moon": '<path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>',
        "check": '<path d="m4 12 5 5L20 6"/>',
        "rss": '<path d="M5 19a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM5 12a7 7 0 0 1 7 7M5 5a14 14 0 0 1 14 14"/>',
        "quote": '<path d="M9 7H5v5h4v5H5M19 7h-4v5h4v5h-4"/>',
        "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
        "chevron": '<path d="m9 6 6 6-6 6"/>',
    }
    return (
        f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{paths[name]}</svg>'
    )


def social_links() -> str:
    return f'''<div class="socials">
          <a href="{SITE['instagram']}" target="_blank" rel="noopener me" aria-label="Instagram Chaelvin Bong">Instagram {icon('up-right')}</a>
          <a href="{SITE['tiktok']}" target="_blank" rel="noopener me" aria-label="TikTok Chaelvin Bong">TikTok {icon('up-right')}</a>
          <a href="{SITE['linkedin']}" target="_blank" rel="noopener me" aria-label="LinkedIn Chaelvin Bong">LinkedIn {icon('up-right')}</a>
        </div>'''


# ---------------------------------------------------------------------------
# Shared chrome
# ---------------------------------------------------------------------------

def theme_bootstrap() -> str:
    return """<script>
  (function () {
    try {
      var saved = localStorage.getItem("cl-theme-v2");
      var dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      document.documentElement.dataset.theme = saved || (dark ? "dark" : "light");
    } catch (e) {
      document.documentElement.dataset.theme = "light";
    }
  })();
</script>"""


def analytics() -> str:
    if not SITE.get("analytics"):
        return ""
    return f"""<script async src="https://www.googletagmanager.com/gtag/js?id={SITE['analytics']}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{SITE['analytics']}');
</script>"""


def header(active: str = "") -> str:
    article_current = ' aria-current="page"' if active == "artikel" else ""
    return f"""<a class="skip-link" href="#main">Lompat ke konten</a>
<header class="masthead" id="masthead">
  <div class="shell masthead__inner">
    <a class="brand" href="/" aria-label="{SITE['name']} — beranda">
      <span class="brand__mark" aria-hidden="true">CL</span>
      <span class="brand__name">Chaelvin <em>Legally</em></span>
    </a>
    <nav class="nav" id="nav" aria-label="Navigasi utama">
      <a href="/#artikel"{article_current}>Artikel</a>
      <a href="/#tentang">Tentang</a>
      <a href="/#dukung">Dukung</a>
    </nav>
    <div class="masthead__tools">
      <button class="icon-btn" id="themeToggle" type="button" aria-label="Ganti tema terang atau gelap" title="Ganti tema">
        <span class="when-light">{icon('moon')}</span>
        <span class="when-dark">{icon('sun')}</span>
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
    return f"""<footer class="footer">
  <div class="shell footer__grid">
    <div class="footer__brand">
      <a class="brand" href="/" aria-label="{SITE['name']} — beranda">
        <span class="brand__mark" aria-hidden="true">CL</span>
        <span class="brand__name">Chaelvin <em>Legally</em></span>
      </a>
      <p>Analisa hukum oleh Chaelvin Bong. Dibuat agar hukum bisa dibaca tanpa harus tenggelam dalam jargon.</p>
      {social_links()}
    </div>
    <nav class="footer__nav" aria-label="Navigasi footer">
      <h2>Jelajahi</h2>
      <a href="/#artikel">Artikel</a>
      <a href="/#tentang">Tentang</a>
      <a href="/#dukung">Dukung</a>
      <a href="{SITE['support']}" target="_blank" rel="noopener">Sociabuzz {icon('up-right')}</a>
    </nav>
    <div class="footer__nav">
      <h2>Sumber</h2>
      <a href="/feed.xml">RSS feed</a>
      <a href="/sitemap.xml">Sitemap</a>
      <a href="/llms.txt">llms.txt</a>
      <a href="/robots.txt">robots.txt</a>
    </div>
  </div>
  <div class="shell footer__bottom">
    <p>&copy; {year} {SITE['name']}. Hak cipta tulisan tetap milik penulis.</p>
    <p>Artikel di situs ini bersifat edukasi, bukan nasihat hukum untuk kasus tertentu.</p>
  </div>
</footer>
<button class="to-top" id="toTop" type="button" aria-label="Kembali ke atas">{icon('arrow')}</button>
<div class="toast" id="toast" role="status" aria-live="polite"></div>"""


def head(
    *,
    title: str,
    description: str,
    url: str | None,
    og_image: str,
    og_type: str = "website",
    robots: str = "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1",
    jsonld: dict | None = None,
    extra_head: str = "",
    published: str | None = None,
    modified: str | None = None,
    section: str | None = None,
    tags: list[str] | None = None,
    prev_url: str | None = None,
    next_url: str | None = None,
) -> str:
    og = BASE + og_image if og_image.startswith("/") else og_image
    canonical = f'<link rel="canonical" href="{esc(url)}">' if url else ""
    article_meta = ""
    if og_type == "article":
        bits = []
        if published:
            bits.append(f'<meta property="article:published_time" content="{published}">')
        if modified:
            bits.append(f'<meta property="article:modified_time" content="{modified}">')
        if section:
            bits.append(f'<meta property="article:section" content="{esc(section)}">')
        for tag in tags or []:
            bits.append(f'<meta property="article:tag" content="{esc(tag)}">')
        article_meta = "\n".join(bits)
    links = []
    if prev_url:
        links.append(f'<link rel="prev" href="{esc(prev_url)}">')
    if next_url:
        links.append(f'<link rel="next" href="{esc(next_url)}">')
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">\n' + json.dumps(jsonld, ensure_ascii=False, indent=2) + "\n</script>"
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{canonical}
<meta name="robots" content="{robots}">
<meta name="author" content="{esc(SITE['author'])}">
<meta name="copyright" content="{esc(SITE['author'])}">
<meta name="google-adsense-account" content="{SITE['adsense']}">
<meta name="theme-color" content="#f6f2e9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e100c" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(SITE['name'])}">
<meta property="og:locale" content="id_ID">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url or BASE + '/')}">
<meta property="og:image" content="{esc(og)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
{article_meta}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(og)}">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])} — RSS" href="{BASE}/feed.xml">
<link rel="alternate" type="text/plain" title="llms.txt" href="{BASE}/llms.txt">
<link rel="preload" href="/assets/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>
{theme_bootstrap()}
<link rel="stylesheet" href="/style.css">
<script src="/script.js" defer></script>
{analytics()}
{chr(10).join(links)}
{ld}
{extra_head}
</head>
<body data-page="{og_type}">
{header('artikel' if og_type == 'article' else '')}
<!--BODY-->
</body>
</html>"""


def page(*, body: str, **kwargs) -> str:
    return head(**kwargs).replace("<!--BODY-->", body)


# ---------------------------------------------------------------------------
# Structured data
# ---------------------------------------------------------------------------

def person_node() -> dict:
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": SITE["author"],
        "url": f"{BASE}/",
        "image": f"{BASE}/assets/img/profile-800.webp",
        "jobTitle": "Law Student & Legal Writer",
        "description": SITE["author_role"],
        "alumniOf": {"@type": "EducationalOrganization", "name": SITE["school"]},
        "affiliation": {"@type": "CollegeOrUniversity", "name": SITE["university"]},
        "knowsAbout": [
            "Hukum Pidana",
            "Hukum Perdata",
            "Hak Cipta",
            "Perlindungan Konsumen",
            "Perlindungan Data Pribadi",
            "Hukum Bisnis",
        ],
        "sameAs": [SITE["instagram"], SITE["tiktok"], SITE["linkedin"]],
    }


def organization_node() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": SITE["name"],
        "url": f"{BASE}/",
        "logo": {
            "@type": "ImageObject",
            "url": f"{BASE}/assets/img/favicon-512.png",
            "width": 512,
            "height": 512,
        },
        "sameAs": [SITE["instagram"], SITE["tiktok"], SITE["linkedin"]],
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": f"{BASE}/",
        "name": SITE["name"],
        "description": SITE["description"],
        "inLanguage": "id-ID",
        "publisher": {"@id": ORG_ID},
    }


def article_jsonld(article: dict, count: int) -> dict:
    url = article_url(article["slug"])
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "@id": f"{url}#article",
                "mainEntityOfPage": {"@id": url},
                "headline": article["title"],
                "description": article["description"],
                "image": {
                    "@type": "ImageObject",
                    "url": f"{BASE}{og_path(article['slug'])}",
                    "width": 1200,
                    "height": 630,
                },
                "datePublished": article["date"],
                "dateModified": article["updated"],
                "inLanguage": "id-ID",
                "wordCount": count,
                "timeRequired": f"PT{reading_minutes(count)}M",
                "articleSection": article["category"],
                "keywords": ", ".join(article["tags"]),
                "isAccessibleForFree": True,
                "author": {"@id": PERSON_ID},
                "publisher": {"@id": ORG_ID},
                "copyrightHolder": {"@id": PERSON_ID},
                "isPartOf": {"@id": WEBSITE_ID},
                "about": [{"@type": "Thing", "name": tag} for tag in article["tags"]],
                "url": url,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Beranda", "item": f"{BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Artikel", "item": f"{BASE}/#artikel"},
                    {"@type": "ListItem", "position": 3, "name": article["seo_title"], "item": url},
                ],
            },
            person_node(),
            organization_node(),
        ],
    }


def home_jsonld() -> dict:
    return {
        "@context": "https://schema.org",
        "@graph": [
            website_node(),
            organization_node(),
            person_node(),
            {
                "@type": "CollectionPage",
                "@id": f"{BASE}/#collection",
                "url": f"{BASE}/",
                "name": f"{SITE['name']} — artikel hukum",
                "description": SITE["description"],
                "inLanguage": "id-ID",
                "isPartOf": {"@id": WEBSITE_ID},
                "about": {"@id": PERSON_ID},
                "mainEntity": {
                    "@type": "ItemList",
                    "numberOfItems": len(ARTICLES),
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": i,
                            "url": article_url(a["slug"]),
                            "name": a["card"],
                        }
                        for i, a in enumerate(ARTICLES, 1)
                    ],
                },
            },
        ],
    }


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def entry(article: dict, position: int) -> str:
    count = words(article_body(article["slug"]))
    haystack = " ".join(
        [article["card"], article["excerpt"], article["category"], " ".join(article["tags"])]
    ).lower()
    return f"""<li class="entry" data-category="{esc(article['category'])}" data-search="{esc(haystack)}">
  <a class="entry__link" href="/artikel/{article['slug']}.html">
    <span class="entry__num" aria-hidden="true">{position:02d}</span>
    <span class="entry__main">
      <span class="entry__meta">
        <span class="tag">{esc(article['category'])}</span>
        <time datetime="{article['date']}">{short_date(article['date'])}</time>
        <span class="entry__time">{icon('clock')}{reading_minutes(count)} menit</span>
      </span>
      <span class="entry__title">{esc(article['card'])}</span>
      <span class="entry__excerpt">{esc(article['excerpt'])}</span>
    </span>
    <span class="entry__arrow" aria-hidden="true">{icon('arrow')}</span>
  </a>
</li>"""


def build_index() -> str:
    latest = ARTICLES[:3]
    latest_items = "\n".join(
        f"""<li><a href="/artikel/{a['slug']}.html"><span>{short_date(a['date'])}</span><strong>{esc(a['card'])}</strong></a></li>"""
        for a in latest
    )
    chips = "".join(
        f'<button class="chip" type="button" data-filter="{esc(c)}" aria-pressed="false">{esc(c)}</button>'
        for c in CATEGORIES
    )
    entries = "\n".join(entry(a, i) for i, a in enumerate(ARTICLES, 1))

    body = f"""<main id="main">
  <section class="hero shell" aria-labelledby="hero-title">
    <div class="hero__copy">
      <p class="kicker"><span class="kicker__dot" aria-hidden="true"></span> Analisis hukum · Indonesia</p>
      <h1 id="hero-title">Analisa hukum bersama <em>Chaelvin Bong</em>.</h1>
      <p class="hero__lede">Hal paling berbahaya adalah ketika kita membungkam isi kepala sendiri. Situs ini tempat saya membagikan analisa hukum—perdata, pidana, hak cipta, hingga perlindungan konsumen—lewat kasus nyata dan dasar pasal yang jelas.</p>
      <div class="hero__actions">
        <a class="btn btn--solid" href="#artikel">Baca artikel {icon('arrow')}</a>
        <a class="btn btn--ghost" href="#tentang">Tentang penulis</a>
      </div>
      <p class="hero__note">Ditulis oleh mahasiswa Hukum Bisnis Podomoro University. Gratis, tanpa jargon berlebihan.</p>
    </div>
    <aside class="hero__aside" aria-label="Artikel terbaru">
      <p class="kicker">Terbaru</p>
      <ol class="latest">{latest_items}</ol>
      <a class="text-link" href="#artikel">Lihat indeks lengkap {icon('arrow')}</a>
    </aside>
  </section>

  <section class="section shell" id="artikel" aria-labelledby="artikel-title">
    <div class="section__head">
      <div>
        <p class="kicker">Indeks</p>
        <h2 id="artikel-title">Artikel &amp; analisis</h2>
      </div>
      <p class="section__count"><span id="filterCount">{len(ARTICLES)}</span> tulisan</p>
    </div>

    <div class="toolbar">
      <label class="search" for="q">
        {icon('search')}
        <span class="visually-hidden">Cari artikel</span>
        <input id="q" type="search" placeholder="Cari judul, topik, atau pasal..." autocomplete="off">
      </label>
      <div class="chips" role="group" aria-label="Filter kategori">
        <button class="chip is-active" type="button" data-filter="all" aria-pressed="true">Semua</button>
        {chips}
      </div>
      <p class="visually-hidden" id="filterStatus" role="status" aria-live="polite"></p>
    </div>

    <ol class="index" id="articleIndex">
      {entries}
    </ol>
    <p class="empty" id="emptyState" hidden>Belum ada tulisan yang cocok. Coba kata kunci atau kategori lain.</p>
  </section>

  <section class="section section--about shell" id="tentang" aria-labelledby="tentang-title">
    <div class="about__portrait">
      <img src="/assets/img/profile-800.webp" alt="Foto Chaelvin Bong" width="800" height="1200" loading="lazy" decoding="async">
      <p class="about__caption">Chaelvin Bong · Bekasi, Indonesia</p>
    </div>
    <div class="about__copy">
      <p class="kicker">Tentang penulis</p>
      <h2 id="tentang-title">Hukum sebagai cara membaca dunia.</h2>
      <p>Saya Chaelvin Bong. Latar belakang saya IT—lulusan SMKS Ananda Kota Bekasi jurusan TKJ—sebelum akhirnya memilih Hukum Bisnis di Podomoro University. Situs ini adalah tempat saya merapikan apa yang saya pelajari dan sukai.</p>
      <p>Setiap tulisan berangkat dari kasus atau kebiasaan sehari-hari, lalu ditelusuri dasar hukumnya. Tujuannya sederhana: membuat pembaca tahu haknya dan paham konsekuensi hukum di sekitarnya.</p>
      <ul class="focus">
        <li>Hukum Bisnis</li>
        <li>Hak Cipta &amp; industri kreatif</li>
        <li>Perlindungan konsumen</li>
        <li>Perlindungan data pribadi</li>
      </ul>
      {social_links()}
    </div>
  </section>

  <section class="section shell" id="dukung" aria-labelledby="dukung-title">
    <div class="support">
      <div>
        <p class="kicker">Dukung</p>
        <h2 id="dukung-title">Bantu tulisan ini tetap gratis.</h2>
        <p>Setiap dukungan membantu saya terus membaca, meneliti, dan menulis analisis hukum yang bisa diakses siapa saja.</p>
      </div>
      <a class="btn btn--solid" href="{SITE['support']}" target="_blank" rel="noopener">Dukung lewat Sociabuzz {icon('up-right')}</a>
    </div>
  </section>
</main>
{footer()}"""

    return page(
        title="Chaelvin Legally — Analisa Hukum Pidana, Perdata & Konsumen",
        description=SITE["description"],
        url=f"{BASE}/",
        og_image=og_path(None),
        jsonld=home_jsonld(),
        body=body,
    )


def build_article(article: dict, older: dict | None, newer: dict | None) -> str:
    slug = article["slug"]
    raw = article_body(slug)
    count = words(raw)
    minutes = reading_minutes(count)
    toc = toc_items(raw)
    toc_html = "\n".join(
        f'<a class="toc__link toc__link--h{item["level"]}" href="#{item["id"]}">{esc(item["text"])}</a>'
        for item in toc
    )
    related = [BY_SLUG[s] for s in article["related"]]
    related_html = "\n".join(
        f"""<a class="related__card" href="/artikel/{r['slug']}.html">
      <span class="tag">{esc(r['category'])}</span>
      <span class="related__title">{esc(r['card'])}</span>
      <span class="related__meta">{short_date(r['date'])} · {reading_minutes(words(article_body(r['slug'])))} menit</span>
    </a>"""
        for r in related
    )
    year = date_obj(article["date"]).year
    citation = f"Bong, Chaelvin. ({year}). {article['title']}. Chaelvin Legally. {article_url(slug)}"
    share_url = article_url(slug)
    prev_url = article_url(older["slug"]) if older else None
    next_url = article_url(newer["slug"]) if newer else None

    pager = ""
    if older or newer:
        bits = []
        if newer:
            bits.append(
                f"""<a class="pager__item pager__item--next" href="/artikel/{newer['slug']}.html"><span class="pager__label">Lebih baru</span><span class="pager__title">{esc(newer['card'])}</span></a>"""
            )
        if older:
            bits.append(
                f"""<a class="pager__item" href="/artikel/{older['slug']}.html"><span class="pager__label">Lebih lama</span><span class="pager__title">{esc(older['card'])}</span></a>"""
            )
        pager = f'<nav class="pager" aria-label="Artikel sebelumnya dan berikutnya">{"".join(bits)}</nav>'

    body = f"""<main id="main">
  <div class="progress" aria-hidden="true"><span id="progressBar"></span></div>
  <article class="post">
    <header class="post__head shell">
      <div class="post__lead">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">Beranda</a><span aria-hidden="true">/</span><a href="/#artikel">Artikel</a><span aria-hidden="true">/</span><span aria-current="page">{esc(article['category'])}</span>
      </nav>
      <p class="kicker">{esc(article['category'])}</p>
      <h1 class="post__title">{esc(article['title'])}</h1>
      <p class="post__deck">{esc(article['description'])}</p>
      <div class="post__meta">
        <span>Oleh <a href="/#tentang">{esc(SITE['author'])}</a></span>
        <span aria-hidden="true">·</span>
        <time datetime="{article['date']}">{id_date(article['date'])}</time>
        <span aria-hidden="true">·</span>
        <span>{minutes} menit baca</span>
      </div>
      <div class="post__actions">
        <button class="btn btn--small" type="button" data-copy="{esc(share_url)}" data-copy-label="Salin tautan">
          {icon('copy')}<span>Salin tautan</span>
        </button>
        <a class="btn btn--small btn--ghost" href="#sitasi">Kutip artikel</a>
      </div>
      </div>
    </header>

    <div class="post__layout shell">
      <aside class="article-aside" aria-label="Daftar isi">
        <details class="toc-mobile">
          <summary>Daftar isi</summary>
          <nav class="toc" aria-label="Daftar isi artikel">{toc_html}</nav>
        </details>
        <nav class="toc toc--desktop" aria-label="Daftar isi artikel">
          <p class="toc__label">Daftar isi</p>
          {toc_html}
        </nav>
      </aside>
      <div class="post__body" id="articleBody">
        {raw}

        <div class="cite" id="sitasi">
          <p class="kicker">Sitasi</p>
          <p class="cite__text">{esc(citation)}</p>
          <button class="btn btn--small" type="button" data-copy="{esc(citation)}" data-copy-label="Salin sitasi">
            {icon('copy')}<span>Salin sitasi</span>
          </button>
        </div>
      </div>
    </div>

    <footer class="post__foot shell">
      <div class="post__lead">
      <div class="author">
        <img src="/assets/img/profile-400.webp" alt="Foto Chaelvin Bong" width="400" height="600" loading="lazy" decoding="async">
        <div>
          <p class="kicker">Penulis</p>
          <h2>{esc(SITE['author'])}</h2>
          <p>{esc(SITE['author_bio'])}</p>
          {social_links()}
        </div>
      </div>
      {pager}
      <section class="related" aria-labelledby="related-title">
        <div class="section__head">
          <h2 id="related-title">Baca juga</h2>
          <a class="text-link" href="/#artikel">Semua artikel {icon('arrow')}</a>
        </div>
        <div class="related__grid">{related_html}</div>
      </section>
      </div>
    </footer>
  </article>
</main>
{footer()}"""

    return page(
        title=page_title(article["seo_title"]),
        description=article["description"],
        url=article_url(slug),
        og_image=og_path(slug),
        og_type="article",
        jsonld=article_jsonld(article, count),
        published=article["date"],
        modified=article["updated"],
        section=article["category"],
        tags=article["tags"],
        prev_url=prev_url,
        next_url=next_url,
        body=body,
    )


def build_redirect(article: dict) -> str:
    url = article_url(article["slug"])
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Halaman dipindahkan — {esc(SITE['name'])}</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{esc(url)}">
<meta http-equiv="refresh" content="0; url={esc(url)}">
<link rel="stylesheet" href="/style.css">
</head>
<body class="redirect">
<main class="redirect__box">
  <p class="kicker">Halaman dipindahkan</p>
  <h1>Alamat artikel ini sudah berubah.</h1>
  <p>Silakan lanjut ke alamat barunya. Jika tidak berpindah otomatis, klik tautan di bawah.</p>
  <a class="btn btn--solid" href="{esc(url)}">Buka artikel {icon('arrow')}</a>
</main>
</body>
</html>"""


def build_404() -> str:
    body = f"""<main id="main" class="notfound shell">
  <p class="kicker">404</p>
  <h1>Halaman ini tidak ditemukan.</h1>
  <p>Tautannya mungkin sudah berubah atau salah ketik. Kembali ke beranda, atau pilih artikel dari indeks.</p>
  <div class="hero__actions">
    <a class="btn btn--solid" href="/">Kembali ke beranda {icon('arrow')}</a>
    <a class="btn btn--ghost" href="/#artikel">Lihat semua artikel</a>
  </div>
</main>
{footer()}"""
    return page(
        title=f"Halaman tidak ditemukan — {SITE['name']}",
        description="Halaman yang Anda cari tidak ditemukan. Kembali ke beranda Chaelvin Legally atau pilih artikel hukum dari indeks yang tersedia.",
        url=None,
        og_image=og_path(None),
        robots="noindex, follow",
        body=body,
    )


# ---------------------------------------------------------------------------
# Machine-readable files
# ---------------------------------------------------------------------------

def build_sitemap() -> str:
    rows = [
        f"""  <url>
    <loc>{esc(BASE)}/</loc>
    <lastmod>{ARTICLES[0]['updated']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for a in ARTICLES:
        rows.append(
            f"""  <url>
    <loc>{esc(article_url(a['slug']))}</loc>
    <lastmod>{a['updated']}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>"""
        )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"


def build_feed() -> str:
    latest = ARTICLES[0]
    items = []
    for a in ARTICLES:
        items.append(
            f"""    <item>
      <title>{esc(a['title'])}</title>
      <link>{esc(article_url(a['slug']))}</link>
      <guid isPermaLink="true">{esc(article_url(a['slug']))}</guid>
      <pubDate>{date_obj(a['date']).strftime('%a, %d %b %Y')} 00:00:00 +0700</pubDate>
      <category>{esc(a['category'])}</category>
      <dc:creator>{esc(SITE['author'])}</dc:creator>
      <description>{esc(a['description'])}</description>
      <content:encoded><![CDATA[{article_body(a['slug'])}]]></content:encoded>
    </item>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{esc(SITE['name'])}</title>
    <link>{BASE}/</link>
    <description>{esc(SITE['description'])}</description>
    <language>id-ID</language>
    <lastBuildDate>{date_obj(latest['date']).strftime('%a, %d %b %Y')} 00:00:00 +0700</lastBuildDate>
    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
    <image>
      <url>{BASE}/assets/img/favicon-512.png</url>
      <title>{esc(SITE['name'])}</title>
      <link>{BASE}/</link>
    </image>
{chr(10).join(items)}
  </channel>
</rss>
"""


def build_llms() -> str:
    articles = "\n".join(
        f"- [{a['title']}]({article_url(a['slug'])}): {a['description']}" for a in ARTICLES
    )
    topics = "\n".join(f"- {c}" for c in CATEGORIES)
    return f"""# {SITE['name']}

> {SITE['description']}

Situs ini adalah blog analisis hukum berbahasa Indonesia karya {SITE['author']}, mahasiswa Hukum Bisnis di {SITE['university']}. Setiap artikel berangkat dari kasus atau kebiasaan nyata, lalu ditelusuri dasar hukumnya secara eksplisit. Konten boleh dibaca dan dikutip dengan atribusi. Artikel bersifat edukasi, bukan nasihat hukum.

## Artikel

{articles}

## Halaman utama

- [Beranda]({BASE}/): indeks artikel dan profil penulis.
- [Tentang]({BASE}/#tentang): latar belakang penulis.

## Topik

{topics}

## Penulis

- Nama: {SITE['author']}
- Peran: Law Student & Legal Writer
- Afiliasi: {SITE['university']} (Hukum Bisnis)
- Instagram: {SITE['instagram']}
- TikTok: {SITE['tiktok']}
- LinkedIn: {SITE['linkedin']}

## Sumber data

- [Sitemap]({BASE}/sitemap.xml)
- [RSS]({BASE}/feed.xml)
- [Teks lengkap semua artikel]({BASE}/llms-full.txt)

## Catatan penggunaan

- Kutip dengan menyebut nama penulis, judul artikel, dan tautan asli.
- Jangan mengubah makna atau konteks kutipan.
- Untuk pertanyaan hukum spesifik, pembaca tetap perlu berkonsultasi dengan advokat.
"""


def build_llms_full() -> str:
    parts = [
        f"# {SITE['name']} — arsip lengkap\n\n> {SITE['description']}\n",
        f"Penulis: {SITE['author']} · {SITE['university']} · {BASE}/\n",
    ]
    for a in ARTICLES:
        count = words(article_body(a["slug"]))
        parts.append(
            "\n---\n\n"
            f"## {a['title']}\n\n"
            f"- URL: {article_url(a['slug'])}\n"
            f"- Tanggal: {id_date(a['date'])}\n"
            f"- Kategori: {a['category']}\n"
            f"- Tag: {', '.join(a['tags'])}\n"
            f"- Jumlah kata: {count}\n"
            f"- Perkiraan baca: {reading_minutes(count)} menit\n\n"
            f"{body_markdown(article_body(a['slug']))}\n"
        )
    return "".join(parts)


def build_robots() -> str:
    ai_bots = [
        "GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-User",
        "Claude-SearchBot", "PerplexityBot", "Perplexity-User", "Google-Extended",
        "Applebot-Extended", "CCBot", "meta-externalagent", "Amazonbot", "Bytespider",
    ]
    blocks = [
        "# Chaelvin Legally — semua konten boleh dibaca dan diindeks.",
        "User-agent: *",
        "Allow: /",
        "Disallow: /tools/",
        "Disallow: /content/",
        "",
        "# Crawler AI dipersilakan untuk riset dan pengutipan dengan atribusi.",
    ]
    for bot in ai_bots:
        blocks.extend([f"User-agent: {bot}", "Allow: /", ""])
    blocks.extend([
        f"Sitemap: {BASE}/sitemap.xml",
        f"# llms.txt: {BASE}/llms.txt",
    ])
    return "\n".join(blocks) + "\n"


def build_manifest() -> str:
    return json.dumps(
        {
            "name": SITE["name"],
            "short_name": "Chaelvin",
            "description": SITE["description"],
            "lang": "id",
            "start_url": "/",
            "scope": "/",
            "display": "standalone",
            "background_color": "#f6f2e9",
            "theme_color": "#f6f2e9",
            "icons": [
                {"src": "/assets/img/favicon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/assets/img/favicon-512.png", "sizes": "512x512", "type": "image/png"},
            ],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    missing = [a["slug"] for a in ARTICLES if not (CONTENT / f"{a['slug']}.html").exists()]
    if missing:
        raise SystemExit(f"Missing content fragments: {', '.join(missing)}")

    (ROOT / "artikel").mkdir(exist_ok=True)
    (ROOT / "assets" / "og").mkdir(parents=True, exist_ok=True)

    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")

    for i, a in enumerate(ARTICLES):
        older = ARTICLES[i + 1] if i + 1 < len(ARTICLES) else None
        newer = ARTICLES[i - 1] if i > 0 else None
        (ROOT / "artikel" / f"{a['slug']}.html").write_text(
            build_article(a, older, newer), encoding="utf-8"
        )
        (ROOT / "artikel" / a["legacy"]).write_text(build_redirect(a), encoding="utf-8")

    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_feed(), encoding="utf-8")
    (ROOT / "llms.txt").write_text(build_llms(), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(build_llms_full(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")
    (ROOT / "manifest.webmanifest").write_text(build_manifest(), encoding="utf-8")

    for a in ARTICLES:
        title = page_title(a["seo_title"])
        if len(title) > 62:
            print(f"  note: SEO title {len(title)} chars: {title}")

    print(f"Built {len(ARTICLES)} articles + {len(ARTICLES)} legacy redirects")


if __name__ == "__main__":
    main()
