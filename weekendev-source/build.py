#!/usr/bin/env python3
"""Assemble Weekendev static pages from page bodies + shared partials.
Output is plain HTML in the project folder (no build step needed to host)."""
import json, os, re, html, sys, glob
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(ROOT), "weekendev")
SITE = "https://weekendev.com"
TODAY = date.today().isoformat()

ICONS = {
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 5l7 7-7 7"/></svg>',
 "arrow-ur": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>',
 "chev": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
 "spark": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.2 6.6L21 11l-6.8 2.4L12 20l-2.2-6.6L3 11l6.8-2.4z"/></svg>',
 "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s7-6.1 7-12a7 7 0 10-14 0c0 5.9 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 "bolt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>',
 "ai": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/></svg>',
 "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/><path d="M15 8h5v5"/></svg>',
 "browser": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01"/></svg>',
 "cog": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>',
 "star": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l3 6.9 7.5.6-5.7 4.9 1.8 7.3L12 17.8 5.4 21.7l1.8-7.3L1.5 9.5 9 8.9z"/></svg>',
 "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.3V9h3.4v1.6h.1c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5v6.2zM5.3 7.4a2.1 2.1 0 110-4.2 2.1 2.1 0 010 4.2zM7.1 20.5H3.5V9h3.6v11.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4" stroke-linecap="round"/></svg>',
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 01-11.6 7.1L4 20l1-4.6A8 8 0 1121 12z"/></svg>',
 "doc": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H6a2 2 0 00-2 2v14a2 2 0 002 2h12a2 2 0 002-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5" stroke-linecap="round"/></svg>',
 "link": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M10 14a5 5 0 007 0l3-3a5 5 0 00-7-7l-1 1"/><path d="M14 10a5 5 0 00-7 0l-3 3a5 5 0 007 7l1-1"/></svg>',
}

NAV = [
  ("Services", "/services/", True),
  ("Work", "/projects/", False),
  ("About", "/about/", False),
  ("Blog", "/blog/", False),
  ("Contact", "/contact/", False),
]
DROP = [
  ("ai", "AI Search Optimisation", "Get cited by ChatGPT, Gemini & AI Overviews", "/services/ai-search-optimisation/"),
  ("search", "SEO & Local SEO", "Rank on Google Search and Maps", "/services/seo/"),
  ("bolt", "Websites, launched fast", "Fast, SEO-ready sites for small business", "/services/websites/"),
  ("chart", "All services & pricing", "Packages from one-off audits to monthly growth", "/services/"),
]

def icon(name): return ICONS[name]

def esc(s): return html.escape(s, quote=True)

# ---------- Schema ----------
BUSINESS = {
  "@type": "ProfessionalService",
  "@id": SITE + "/#business",
  "name": "Weekendev",
  "url": SITE + "/",
  "logo": SITE + "/assets/img/icon-512.png",
  "image": SITE + "/assets/img/og-image.jpg",
  "description": "Weekendev is the SEO and AI search consultancy of PG, a Melbourne-based SEO specialist helping small businesses get online fast, rank on Google and get recommended by AI assistants like ChatGPT, Gemini and Perplexity.",
  "founder": {"@id": SITE + "/#founder"},
  "areaServed": [{"@type": "City", "name": "Melbourne"}, {"@type": "Country", "name": "Australia"}],
  "address": {"@type": "PostalAddress", "addressLocality": "Melbourne", "addressRegion": "VIC", "addressCountry": "AU"},
  "knowsAbout": ["Search Engine Optimisation", "Local SEO", "Generative Engine Optimisation", "AI search optimisation", "Answer Engine Optimisation", "Google Business Profile", "Schema markup", "Small business websites"],
  "priceRange": "$$",
}
PERSON = {
  "@type": "Person",
  "@id": SITE + "/#founder",
  "name": "PG",
  "jobTitle": "SEO & AI Search Specialist",
  "worksFor": {"@id": SITE + "/#business"},
  "homeLocation": {"@type": "City", "name": "Melbourne"},
  "url": SITE + "/about/",
  "image": SITE + "/assets/img/p-avatar.png",
  "knowsAbout": ["SEO", "AI search", "Local SEO", "Web development"],
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Weekendev", "publisher": {"@id": SITE + "/#business"}, "inLanguage": "en-AU"}

def build_schema(m):
    url = SITE + m["path"]
    graph = [BUSINESS, PERSON, WEBSITE]
    page = {"@type": m.get("page_type", "WebPage"), "@id": url + "#webpage", "url": url, "name": m["title"], "description": m["desc"],
            "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"}, "inLanguage": "en-AU",
            "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "/assets/img/og-image.jpg"}}
    if m.get("crumbs"):
        page["breadcrumb"] = {"@id": url + "#breadcrumb"}
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        for i, (n, p) in enumerate(m["crumbs"], start=2):
            items.append({"@type": "ListItem", "position": i, "name": n, "item": SITE + p})
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": items})
    graph.append(page)
    if m.get("faq"):
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in m["faq"]]})
    for extra in m.get("schema", []):
        graph.append(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False)

# ---------- Partials ----------
def head(m):
    url = SITE + m["path"]
    robots = "noindex, follow" if m.get("noindex") else "index, follow, max-image-preview:large, max-snippet:-1"
    ogt = m.get("og_title", m["title"])
    return f'''<!doctype html>
<html lang="en-AU" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(m["title"])}</title>
<meta name="description" content="{esc(m["desc"])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="author" content="Weekendev">
<meta name="theme-color" content="#f2efe6">
<meta name="geo.region" content="AU-VIC">
<meta name="geo.placename" content="Melbourne">
<meta property="og:type" content="{m.get("og_type", "website")}">
<meta property="og:site_name" content="Weekendev">
<meta property="og:locale" content="en_AU">
<meta property="og:title" content="{esc(ogt)}">
<meta property="og:description" content="{esc(m["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Weekendev: SEO and AI search specialist for small businesses in Melbourne">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(ogt)}">
<meta name="twitter:description" content="{esc(m["desc"])}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.jpg">
<link rel="icon" href="/assets/img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap">
<link rel="stylesheet" href="/assets/css/style.css">
<script>(function(d){{d.classList.remove("no-js");if(!matchMedia("(prefers-reduced-motion: reduce)").matches){{d.classList.add("anim");setTimeout(function(){{if(!window.gsap)d.classList.remove("anim")}},2500)}}}})(document.documentElement)</script>
<script type="application/ld+json">
{build_schema(m)}
</script>
</head>'''

def header(m):
    cur = m["path"]
    items = []
    for name, href, drop in NAV:
        active = ' aria-current="page"' if (cur == href or (href != "/" and cur.startswith(href))) else ""
        if drop:
            links = "".join(f'<a href="{h}"><span class="drop__ico">{icon(ic)}</span><strong>{t}</strong><span>{d}</span></a>' for ic, t, d, h in DROP)
            items.append(f'<li class="has-drop"><a class="nav__link" href="{href}"{active}>{name} {icon("chev")}</a><div class="drop">{links}</div></li>')
        else:
            items.append(f'<li><a class="nav__link" href="{href}"{active}>{name}</a></li>')
    mlinks = [("Home", "/", "00"), ("AI Search", "/services/ai-search-optimisation/", "01"), ("SEO", "/services/seo/", "02"), ("Websites", "/services/websites/", "03"),
              ("Pricing", "/services/#pricing", "04"), ("Work", "/projects/", "05"), ("About", "/about/", "06"), ("Blog", "/blog/", "07"), ("Contact", "/contact/", "08")]
    mm = "".join(f'<a href="{h}">{n} <small>{num}</small></a>' for n, h, num in mlinks)
    return f'''<body class="{m.get("body_class", "")}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <nav class="nav" aria-label="Main">
    <a class="logo" href="/" aria-label="Weekendev home"><span class="logo__word"><span class="logo__hl">weeken</span>dev</span></a>
    <ul class="nav__links">{"".join(items)}</ul>
    <div class="nav__cta">
      <a class="btn btn--sm" href="/ai-visibility-check/" data-magnetic>Free visibility check <span class="btn__ico">{icon("arrow")}</span></a>
      <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mmenu"><span></span></button>
    </div>
  </nav>
</header>
<div class="mmenu" id="mmenu" aria-hidden="true">
  <nav class="mmenu__links" aria-label="Mobile">{mm}</nav>
  <div class="mmenu__foot">
    <a class="btn btn--hi" href="/ai-visibility-check/">Take the free AI visibility check <span class="btn__ico">{icon("arrow")}</span></a>
  </div>
</div>'''

def cta_band():
    return f'''<section class="section dark cta-band" aria-labelledby="cta-title">
  <div class="cta-band__ring" aria-hidden="true" data-speed="-0.15"></div>
  <div class="container">
    <p class="eyebrow" data-reveal>Your move</p>
    <h2 class="h-hero" id="cta-title" data-reveal style="margin-top:1.5rem">Let's get you <span class="serif">found.</span></h2>
    <p class="lead" data-reveal>Book a free 20-minute call. I'll look at how you show up on Google and in AI answers today, and tell you the three things I'd fix first. No pitch deck, no pressure.</p>
    <div class="btn-row" data-reveal>
      <a class="btn btn--hi" href="/contact/" data-magnetic>Book a free call <span class="btn__ico">{icon("arrow")}</span></a>
      <a class="btn btn--ghost" href="/ai-visibility-check/">Or take the 60-second check</a>
    </div>
    <ul class="cta-band__meta" data-reveal><li>✦ Reply within 1 business day</li><li>✦ Melbourne-based, Australia-wide</li><li>✦ Plain English, always</li></ul>
  </div>
</section>'''

def footer(m):
    mcta = "" if m.get("no_mcta") else f'''<a class="mcta" href="/ai-visibility-check/"><span>Free AI visibility check<small>60 seconds · instant score</small></span><span class="btn btn--sm btn--hi" aria-hidden="true">Start <span class="btn__ico">{icon("arrow")}</span></span></a>'''
    scripts = "".join(f'\n<script src="{s}" defer></script>' for s in m.get("scripts", []))
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer__top">
      <div class="footer__brand">
        <a class="logo" href="/"><span class="logo__word"><span class="logo__hl">weeken</span>dev</span></a>
        <p>SEO &amp; AI search consulting for small businesses that want to get online fast and get found everywhere customers search. Based in Melbourne, working Australia-wide.</p>
      </div>
      <div class="footer__col">
        <h2>Services</h2>
        <ul><li><a href="/services/ai-search-optimisation/">AI Search Optimisation</a></li><li><a href="/services/seo/">SEO &amp; Local SEO</a></li><li><a href="/services/websites/">Small Business Websites</a></li><li><a href="/services/#pricing">Pricing</a></li></ul>
      </div>
      <div class="footer__col">
        <h2>Weekendev</h2>
        <ul><li><a href="/about/">About PG</a></li><li><a href="/projects/">Recent work</a></li><li><a href="/blog/">Blog</a></li><li><a href="/contact/">Contact</a></li></ul>
      </div>
      <div class="footer__col">
        <h2>Start here</h2>
        <ul><li><a href="/ai-visibility-check/">Free visibility check</a></li><li><a href="/contact/">Book a free call</a></li></ul>
      </div>
    </div>
  </div>
  <div class="footer__word" aria-hidden="true">weekendev</div>
  <div class="footer__bottom container">
    <p>© <span data-year>2026</span> Weekendev. Built on a weekend in Melbourne.</p>
    <ul><li><a href="/privacy/">Privacy</a></li><li><a href="/sitemap.xml">Sitemap</a></li></ul>
  </div>
</footer>
{mcta}
<script src="/assets/js/vendor/gsap.min.js" defer></script>
<script src="/assets/js/vendor/ScrollTrigger.min.js" defer></script>
<script src="/assets/js/vendor/lenis.min.js" defer></script>
<script src="/assets/js/main.js" defer></script>{scripts}
</body>
</html>
'''

def crumbs_html(m):
    if not m.get("crumbs"): return ""
    parts = ['<li><a href="/">Home</a></li>']
    for i, (n, p) in enumerate(m["crumbs"]):
        if i == len(m["crumbs"]) - 1: parts.append(f'<li aria-current="page">{n}</li>')
        else: parts.append(f'<li><a href="{p}">{n}</a></li>')
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{"".join(parts)}</ol></nav>'

def faq_html(m):
    out = []
    for q, a in m.get("faq", []):
        out.append(f'<details><summary>{q}<span class="pm" aria-hidden="true"></span></summary><div class="faq__a"><p>{a}</p></div></details>')
    return f'<div class="faq__list" data-reveal>{"".join(out)}</div>'

# Blog posts, newest first. Used for the "Keep reading" block ({{related}}) on each article.
POSTS = [
    {"path": "/blog/how-to-get-more-google-reviews/", "art": 'Revi<span class="serif">ews</span>', "tag": "Reputation", "mins": 6,
     "title": "How to Get More Google Reviews (Without Being Awkward)",
     "desc": "Simple scripts and a repeatable system for asking every customer for a review, the right way."},
    {"path": "/blog/schema-markup-for-small-business/", "art": 'Sche<span class="serif">ma</span>', "tag": "Technical", "mins": 6,
     "title": "Schema Markup for Small Businesses, Explained Simply",
     "desc": "What structured data is, why AI and Google rely on it, and the four types every local business needs."},
    {"path": "/blog/google-business-profile-checklist/", "art": 'G<span class="serif">BP</span>', "tag": "Local SEO", "mins": 6,
     "title": "The 20-Minute Google Business Profile Tune-Up",
     "desc": "A checklist you can run today to get more calls, clicks and direction requests from Google Maps."},
    {"path": "/blog/ai-search-optimisation-guide/", "art": 'AI <span class="serif">search</span>', "tag": "AI Search", "mins": 5,
     "title": "AI Search Optimisation for Small Businesses: A Plain-English Guide",
     "desc": "How ChatGPT, Gemini and Google's AI Overviews decide which businesses to recommend, and seven steps to be one of them."},
]

def post_card(p, heading="h3"):
    return (f'<a class="post-card" href="{p["path"]}" data-reveal>'
            f'<div class="post-card__art" aria-hidden="true"><b>{p["art"]}</b></div>'
            f'<div class="post-card__meta"><span>{p["tag"]}</span><span>{p["mins"]} min read</span></div>'
            f'<{heading} class="h3">{p["title"]}</{heading}><p>{p["desc"]}</p>'
            f'<span class="link-arrow">Read article {icon("arrow-ur")}</span></a>')

def related_html(m):
    cards = "".join(post_card(p) for p in POSTS if p["path"] != m["path"])
    return ('<section class="section" style="padding-top:0" aria-labelledby="more-h"><div class="container">'
            '<div class="section-head" style="margin-bottom:1.5rem"><h2 class="h2" id="more-h" data-reveal>Keep <span class="serif">reading.</span></h2></div>'
            f'<div class="post-grid">{cards}</div></div></section>')

def render(src_path):
    raw = open(src_path, encoding="utf-8").read()
    mt = re.match(r"<!--META\s*(\{.*?\})\s*-->\s*", raw, re.S)
    m = json.loads(mt.group(1))
    body = raw[mt.end():]
    body = re.sub(r"\{\{i:([a-z-]+)\}\}", lambda x: icon(x.group(1)), body)
    body = body.replace("{{crumbs}}", crumbs_html(m)).replace("{{faq}}", faq_html(m)).replace("{{cta}}", cta_band())
    body = body.replace("{{today}}", TODAY)
    if "{{blog_cards}}" in body:
        body = body.replace("{{blog_cards}}", "".join(post_card(p, "h2") for p in POSTS if p["path"] != "/blog/ai-search-optimisation-guide/"))
    if "{{related}}" in body: body = body.replace("{{related}}", related_html(m))
    doc = head(m) + "\n" + header(m) + '\n<main id="main">\n' + body.strip() + "\n</main>\n" + footer(m)
    out = os.path.join(OUT, m["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    return m

if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(ROOT, "pages", "*.html")))
    metas = [render(f) for f in files]
    # sitemap
    urls = [m for m in metas if not m.get("noindex")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for m in sorted(urls, key=lambda x: (x["path"] != "/", x["path"])):
        sm.append(f'  <url><loc>{SITE}{m["path"]}</loc><lastmod>{TODAY}</lastmod><priority>{m.get("priority", "0.7")}</priority></url>')
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    print("Built", len(metas), "pages:", ", ".join(m["out"] for m in metas))
