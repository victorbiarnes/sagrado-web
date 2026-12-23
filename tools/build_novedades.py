#!/usr/bin/env python3
"""Genera una página propia por cada novedad de index.html en /novedades/<slug>/
y actualiza sitemap.xml. Correr desde la raíz del repo después de agregar novedades."""
import re, os, html, unicodedata, datetime, shutil

SITE = "https://atleticosagradocorazon.com.ar"
src = open("index.html", encoding="utf8").read()

def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:70].rstrip("-") or "novedad"

def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def absol(s):
    # rutas relativas de imágenes/videos -> absolutas
    return re.sub(r'(src|poster|href)="(?!https?:|/|#|mailto:|tel:)([^"]+)"', r'\1="/\2"', s)

cards = re.findall(r'<details class="card"[^>]*>.*?</details>', src, re.S)
out, used = [], set()
for c in cards:
    m = re.search(r'<time(?: datetime="([^"]*)")?[^>]*>([^<]*)</time>\s*<h3>(.*?)</h3>', c, re.S)
    if not m:
        continue
    date, date_txt, h3 = (m.group(1) or ""), m.group(2), m.group(3)
    title = strip(h3)
    tz = re.search(r'<p class="tz">(.*?)</p>', c, re.S)
    body = re.search(r'<div class="body">(.*)</div></details>', c, re.S)
    desc = strip(tz.group(1)) if tz else ""
    if not desc and body:
        desc = strip(body.group(1))[:180]
    slug = slugify(title)
    base = slug; k = 2
    while slug in used:
        slug = f"{base}-{k}"; k += 1
    used.add(slug)
    img = re.search(r'<img[^>]+src="([^"]+)"', c) or re.search(r'poster="([^"]+)"', c)
    img = img.group(1) if img else "icon-512.png"
    img_abs = img if img.startswith("http") else f"{SITE}/{img.lstrip('/')}"
    url = f"{SITE}/novedades/{slug}/"
    content = absol(body.group(1)) if body else ""
    content = re.sub(r'<p class="nv-link">.*?</p>', '', content)
    fb = re.match(r'\s*<p><b>(.*?)</b></p>', content, re.S)
    if fb and strip(fb.group(1)).strip(" 🤾‍♀️🤾♂️🏖️📺🖤🤍") .lower()[:20] in title.lower():
        content = content[fb.end():]
    t = html.escape(f"{title} · Atlético Sagrado Corazón", quote=True)
    d = html.escape(desc[:300], quote=True)
    page = f"""<!DOCTYPE html>
<html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:url" content="{url}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:image" content="{img_abs}"><meta name="twitter:card" content="summary_large_image">
{f'<meta property="article:published_time" content="{date}">' if date else ''}
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;500;600&display=swap">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"NewsArticle","headline":{html.escape(title)!r},"datePublished":"{date}","image":["{img_abs}"],"mainEntityOfPage":"{url}","publisher":{{"@type":"SportsOrganization","name":"Atlético Sagrado Corazón","url":"{SITE}/"}}}}</script>
<style>
:root{{--bg:#141210;--ink:#f3eee6;--mut:#b9b0a3;--gold:#C9A24B}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Barlow,system-ui,sans-serif}}
header{{display:flex;align-items:center;gap:12px;padding:16px;max-width:860px;margin:0 auto}}
header img{{width:40px;height:auto}}header a{{color:var(--ink);text-decoration:none;font:600 15px Barlow;letter-spacing:.08em;text-transform:uppercase}}
main{{max-width:860px;margin:0 auto;padding:8px 16px 48px}}
time{{color:var(--gold);font-weight:600;letter-spacing:.06em;text-transform:uppercase;font-size:14px}}
h1{{font:400 clamp(30px,6vw,52px)/1.05 Anton,Impact,sans-serif;margin:8px 0 20px;text-transform:uppercase}}
a{{color:var(--gold)}}.gallery{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px;margin-top:20px}}
.gallery img{{width:100%;height:100%;object-fit:cover;border-radius:8px;aspect-ratio:4/5}}
video{{max-width:100%}}ul{{padding-left:20px}}
.back{{display:inline-block;margin-top:28px;padding:12px 20px;border:1px solid var(--gold);border-radius:8px;text-decoration:none;font-weight:600}}
</style></head><body>
<header><a href="/"><img src="/img/escudo-sagrado.webp" alt="Escudo del Atlético Sagrado Corazón"></a><a href="/">Atlético Sagrado Corazón</a></header>
<main><article>
<time{f' datetime="{date}"' if date else ''}>{html.escape(date_txt)}</time>
<h1>{h3}</h1>
{content}
</article>
<a class="back" href="/#novedades">Ver todas las novedades</a>
</main></body></html>
"""
    out.append((slug, date, page, url))
    # enlace a la nota propia dentro de la tarjeta de la portada
    link = f'<p class="nv-link"><a href="/novedades/{slug}/">Abrir la nota completa ↗</a></p>'
    c2 = re.sub(r'<p class="nv-link">.*?</p>', '', c)
    c2 = c2[:c2.rindex('</div></details>')] + link + '</div></details>'
    src = src.replace(c, c2, 1)

open("index.html", "w", encoding="utf8").write(src)
if os.path.isdir("novedades"):
    shutil.rmtree("novedades")
for slug, date, page, url in out:
    os.makedirs(f"novedades/{slug}", exist_ok=True)
    open(f"novedades/{slug}/index.html", "w", encoding="utf8").write(page)

today = datetime.date.today().isoformat()
urls = [f"<url><loc>{SITE}/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>"]
for slug, date, page, url in out:
    lm = date if re.match(r"\d{4}-\d\d-\d\d$", date) else today
    urls.append(f"<url><loc>{url}</loc><lastmod>{lm}</lastmod><priority>0.7</priority></url>")
open("sitemap.xml", "w", encoding="utf8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(urls) + "\n</urlset>\n")
print(len(out), "novedades")
