"""Wraps src/pages/*.html bodies with the shared <head>. Run: python3 tools/build.py
Each page file starts with a header block:
<!--
title: ...
title_en: ...
desc: ...
scripts: data.js page-home.js
loader: yes
-->"""
import re, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent
SITE = R/'site'
BASE = 'https://elyaweb-studio.pages.dev'   # change if a custom domain is connected later
INDEX = True   # set True at official launch -> allows search engines
for f in sorted((R/'src/pages').glob('*.html')):
    src = f.read_text()
    m = re.match(r'<!--(.*?)-->\s*', src, re.S)
    meta = dict(l.split(':',1) for l in m.group(1).strip().splitlines())
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    body = src[m.end():]
    name = f.name; url = f"{BASE}/{'' if name=='index.html' else name}"
    scripts = ''.join(f'<script src="assets/js/{s}" defer></script>' for s in meta.get('scripts','').split() if s != 'site.js')
    jsonld = ''
    if name == 'index.html':
        jsonld = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService","name":"elyaweb","alternateName":"إيليا ويب","url":"%s/","logo":"%s/assets/img/icon-512.png","image":"%s/assets/img/og.jpg","areaServed":"SA","priceRange":"499-3999 SAR","sameAs":["https://www.tiktok.com/@elyaweb"],"contactPoint":{"@type":"ContactPoint","telephone":"+966558821176","contactType":"sales","availableLanguage":["ar","en"]},"description":"استوديو سعودي لتصميم المواقع والمتاجر الإلكترونية."}</script>' % (BASE, BASE, BASE)
    if meta.get('service'):  # sector landing pages: a Service with the studio as provider (no address, no ratings)
        jsonld = '<script type="application/ld+json">' + __import__('json').dumps({"@context": "https://schema.org", "@type": "Service", "serviceType": meta['service'], "name": meta['service'], "url": url, "areaServed": {"@type": "Country", "name": "SA"}, "availableLanguage": ["ar", "en"], "provider": {"@type": "ProfessionalService", "name": "elyaweb", "url": BASE + "/"}}, ensure_ascii=False) + '</script>'
    # motion + 3D layer (built by demos3d). Utility pages stay plain.
    FX = name not in ('studio.html', 'tiktok-app.html', 'check.html', 'start.html')
    fxf = SITE/'demos/_app/site-fx.js'
    fx = f'<script type="module" src="/demos/_app/site-fx.js?v={__import__("hashlib").sha1(fxf.read_bytes()).hexdigest()[:8]}"></script>' if FX and fxf.exists() else ''
    if FX and 'data-3d' not in body and name in ('services.html','pricing.html','contact.html','about.html','faq.html','work.html'):
        body = re.sub(r'(<section class="phead"[^>]*><div class="wrap">)', r'\1<div class="phead-3d" data-3d="mark" aria-hidden="true"></div>', body, count=1)
    def _h1(m):
        attrs, text = m.group(1).replace(' data-r', ''), m.group(2)
        if '<' in text: return m.group(0)
        return f'<h1{attrs}>' + ' '.join(f'<span class="fx-w"><span style="--i:{i}">{w}</span></span>' for i, w in enumerate(text.split())) + '</h1>'
    if FX: body = re.sub(r'<h1([^>]*)>(.*?)</h1>', _h1, body, count=1, flags=re.S)
    robots = 'index,follow' if INDEX and meta.get('noindex') != 'yes' else 'noindex,nofollow'
    t = html.escape(meta['title']); d = html.escape(meta['desc'])
    out = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="claude:search" content="{html.escape(meta.get('search', meta['desc']))}">
<meta name="title-en" content="{html.escape(meta['title_en'])}">
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#14041C">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website"><meta property="og:site_name" content="elyaweb">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/img/og.jpg">
<meta property="og:locale" content="ar_SA"><meta name="twitter:card" content="summary_large_image">
<script src="assets/js/diag.js"></script>
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml"><link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/ibm-plex-sans-arabic-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/ibm-plex-sans-arabic-arabic-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/ibm-plex-sans-arabic-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/alexandria-arabic-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css"><link rel="stylesheet" href="assets/css/fx.css">{('<link rel="stylesheet" href="assets/css/'+meta['css']+'">') if meta.get('css') else ''}
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ar" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}"><link rel="artifact-thumbnail" href="assets/img/og.jpg">{('<meta http-equiv="refresh" content="0; url='+meta['redirect']+'">') if meta.get('redirect') else ''}
{jsonld}
</head>
<body>
<div id="site-header"></div>
<main id="main">
{body}
</main>
<div id="site-footer"></div>
<script src="assets/js/site.js" defer></script>{scripts}{fx}
</body>
</html>
'''
    if name == '404.html':  # served at any path -> use root-absolute URLs
        out = out.replace('href="assets/','href="/assets/').replace('src="assets/','src="/assets/').replace('href="site.webmanifest','href="/site.webmanifest').replace('<script src="/assets/js/site.js" defer>','<script src="/assets/js/site.js" data-root="/" defer>').replace('href="work.html"','href="/work.html"').replace('href="index.html"','href="/"')
    # cache-busting: every css/js link carries a short content hash, so a phone never mixes a new page with old files
    import hashlib, re as _re
    def _ver(m):
        path = m.group(2); f = SITE / path.lstrip('/')
        h = hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else '0'
        return f'{m.group(1)}{path}?v={h}"'
    out = _re.sub(r'((?:src|href)=")(/?assets/(?:css|js)/[\w.-]+\.(?:css|js))"', _ver, out)
    (SITE/name).write_text(out)
    print('built', name)
