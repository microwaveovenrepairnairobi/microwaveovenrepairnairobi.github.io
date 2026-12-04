#!/usr/bin/env python3
"""Static site generator for microwaveovenrepairnairobi.github.io
Run from repo root:  python3 _build/build.py
Shared header, footer, nav, JSON-LD and <head> live HERE, so they stay identical on every page.
Page copy lives in _build/content/*.json (inner pages) and _build/src/home-body.html (home).
"""
import json, re, os, html, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, '_build', 'src')
CONTENT = os.path.join(ROOT, '_build', 'content')
SITE = 'https://microwaveovenrepairnairobi.github.io'
PHONE_DISPLAY = '0746801984'
PHONE_E164 = '+254746801984'
EMAIL = 'info@repair.co.ke'
BRAND = 'Microwave Oven Repair Nairobi'
PARTNER_URL = 'https://nairobirepair.co.ke/microwave-repair-nairobi'
OG_IMG = SITE + '/microwave-oven-repair-nairobi.jpg'   # 500x500
LOGO = SITE + '/favicon.png'                           # 329x329
TODAY = '2026-12-03'
e = html.escape

def read(p, enc='utf-8'):
    return open(p, encoding=enc).read()
def jl(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + '\n</script>'

# ───────────────────────── navigation (single source of truth) ─────────────────────────
NAV = [
    ('Home', '/', 'ic-home-alt'),
    ('Services', '/microwave-repair-nairobi-service.html', 'ic-wrench'),
    ('Common Faults', '/microwave-problems.html', 'ic-bolt'),
    ('Areas', '/area.html', 'ic-pin'),
    ('Pricing', '/#pricing', 'ic-coin'),
    ('FAQ', '/#faq', 'ic-help-circle'),
    ('Contact', '/contact.html', 'ic-phone'),
]
AREA_PAGES = [('Lavington', '/lavington.html'), ('Runda', '/runda.html'), ('Kiambu', '/kiambu.html')]
# which nav item is "current" for a page path
SECTION_OF = {
    '/': '/', '/microwave-repair-nairobi-service.html': '/microwave-repair-nairobi-service.html',
    '/microwave-problems.html': '/microwave-problems.html', '/area.html': '/area.html',
    '/lavington.html': '/area.html', '/runda.html': '/area.html', '/kiambu.html': '/area.html',
    '/contact.html': '/contact.html',
}

LOGO_SVG = ('<svg class="{c}" viewBox="0 0 48 48" aria-hidden="true"><rect x="2" y="8" width="44" height="32" rx="6" fill="#0d3490"/>'
            '<rect x="6" y="12" width="26" height="24" rx="3" fill="#071e55"/><rect x="9" y="15" width="20" height="18" rx="2" fill="#1a4fc4"/>'
            '<rect x="36" y="13" width="7" height="22" rx="2" fill="#e8b830"/><circle cx="39.5" cy="18" r="1.5" fill="#071e55"/>'
            '<circle cx="39.5" cy="24" r="1.5" fill="#071e55"/><circle cx="39.5" cy="30" r="1.5" fill="#071e55"/></svg>')

def sprite():
    s = read(os.path.join(SRC, 'sprite.svg'))
    if 'ic-home-alt' not in s:
        s = s.replace('</defs>', '<symbol id="ic-home-alt" viewBox="0 0 24 24"><path class="icon-line" d="M3 11l9-8 9 8"/><path class="icon-line" d="M5 10v10h14V10"/></symbol></defs>')
    return s

def header(path):
    cur = SECTION_OF.get(path)
    lis, mlis = [], []
    for name, href, ic in NAV:
        aria = ' aria-current="page"' if href == cur else ''
        lis.append(f'<li><a href="{href}"{aria}>{name}</a></li>')
        mlis.append(f'<li><a href="{href}"{aria}><svg class="icon"><use href="#{ic}"/></svg>{name}</a></li>')
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<nav class="tk-nav" id="tkNav" aria-label="Main navigation">
  <a href="/" class="tk-nav-logo" aria-label="{BRAND} — home">
    {LOGO_SVG.format(c="tk-nav-logo-icon")}
    <span class="tk-nav-logo-text">Microwave <span>Repair</span> Nairobi</span>
  </a>
  <ul class="tk-nav-links">{''.join(lis)}</ul>
  <div class="tk-nav-actions"><a href="tel:{PHONE_E164}" class="btn-call"><svg class="icon"><use href="#ic-phone"/></svg> {PHONE_DISPLAY}</a></div>
  <button class="tk-hamburger" id="tkHamburger" aria-label="Open menu" aria-expanded="false" aria-controls="tkMobileMenu"><svg class="icon" style="width:24px;height:24px"><use href="#ic-menu"/></svg></button>
</nav>
<div class="tk-mobile-menu" id="tkMobileMenu"><ul>{''.join(mlis)}</ul>
  <a href="tel:{PHONE_E164}" class="btn-call"><svg class="icon"><use href="#ic-phone"/></svg> Call {PHONE_DISPLAY}</a></div>'''

def footer():
    return f'''<footer class="tk-footer">
  <div class="tk-footer-grid">
    <div>
      <div class="tk-footer-brand">{LOGO_SVG.format(c="tk-footer-brand-icon")}Microwave <span>Repair</span> Nairobi</div>
      <p class="tk-footer-tagline">Professional microwave oven repair in Nairobi — all brands, all faults, same-day service across Nairobi County. Certified technicians, genuine parts, 90-day warranty.</p>
    </div>
    <div>
      <div class="tk-footer-col-title">Our Services</div>
      <ul class="tk-footer-links">
        <li><a href="/microwave-repair-nairobi-service.html">Microwave Repair Service</a></li>
        <li><a href="/microwave-repair-nairobi-service.html#not-heating">Magnetron &amp; Diode Repair</a></li>
        <li><a href="/#pricing">Repair Costs</a></li>
        <li><a href="/#services">Built-in Installation</a></li>
        <li><a href="/#services">Commercial Repair</a></li>
      </ul>
    </div>
    <div>
      <div class="tk-footer-col-title">Explore</div>
      <ul class="tk-footer-links">
        <li><a href="/microwave-problems.html">Common Microwave Problems</a></li>
        <li><a href="/area.html">Areas We Serve</a></li>
        <li><a href="/lavington.html">Lavington</a></li>
        <li><a href="/runda.html">Runda</a></li>
        <li><a href="/kiambu.html">Kiambu</a></li>
        <li><a href="/#faq">FAQ</a></li>
      </ul>
    </div>
    <div>
      <div class="tk-footer-col-title">Contact</div>
      <div class="tk-footer-contact-line"><svg class="icon" style="width:16px;height:16px"><use href="#ic-phone"/></svg><a href="tel:{PHONE_E164}">{PHONE_DISPLAY}</a></div>
      <div class="tk-footer-contact-line"><svg class="icon" style="width:16px;height:16px"><use href="#ic-mail"/></svg><a href="mailto:{EMAIL}">{EMAIL}</a></div>
      <div class="tk-footer-contact-line"><svg class="icon" style="width:16px;height:16px"><use href="#ic-pin"/></svg>Mpaka Road, Westlands, Nairobi</div>
      <div class="tk-footer-contact-line"><svg class="icon" style="width:16px;height:16px"><use href="#ic-calendar"/></svg>Mon–Sun · 7am – 10pm</div>
      <div class="tk-footer-callbox"><div class="tk-footer-callbox-label"><svg class="icon" style="width:13px;height:13px"><use href="#ic-phone"/></svg>Call Now</div><a href="tel:{PHONE_E164}">{PHONE_DISPLAY}</a></div>
    </div>
  </div>
  <div class="tk-footer-bottom">
    <span>© {TODAY[:4]} {BRAND}. All rights reserved. · Nairobi County, Kenya</span>
    <span><a href="/contact.html">Contact</a> · <a href="{PARTNER_URL}" target="_blank" rel="noopener">Nairobi Repair Center</a></span>
  </div>
</footer>
<div class="pp-float-bar">
  <a href="tel:{PHONE_E164}" class="pp-float-btn pp-float-call" aria-label="Call for microwave repair in Nairobi"><svg class="icon"><use href="#ic-phone"/></svg><span class="pp-float-label">Call</span></a>
  <a href="https://wa.me/{PHONE_E164[1:]}" class="pp-float-btn pp-float-wa" aria-label="WhatsApp us for microwave repair in Nairobi" target="_blank" rel="noopener"><svg class="icon"><use href="#ic-whatsapp"/></svg><span class="pp-float-label">WhatsApp</span></a>
</div>'''

# ───────────────────────── JSON-LD ─────────────────────────
def business_node(full=False):
    n = {
        "@type": "LocalBusiness", "@id": SITE + "/#business", "name": BRAND,
        "url": SITE + "/", "telephone": PHONE_E164, "email": EMAIL,
        "image": OG_IMG, "logo": {"@type": "ImageObject", "url": LOGO, "width": 329, "height": 329},
        "description": "Professional microwave oven repair in Nairobi. Same-day service for all brands including Samsung, LG, Bosch, Panasonic and Ramtons. Certified technicians, genuine parts, 90-day warranty.",
        "priceRange": "KSh 1,500 – KSh 18,000", "currenciesAccepted": "KES",
        "paymentAccepted": "M-Pesa, Cash, Bank Transfer, Airtel Money",
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "07:00", "closes": "22:00"}],
        "address": {"@type": "PostalAddress", "streetAddress": "Mpaka Road, Westlands", "addressLocality": "Nairobi",
                    "addressRegion": "Nairobi County", "addressCountry": "KE"},
        "geo": {"@type": "GeoCoordinates", "latitude": -1.2676, "longitude": 36.8070},
        "areaServed": [{"@type": "AdministrativeArea", "name": "Nairobi County"}] +
                      [{"@type": "City", "name": c} for c in ["Westlands", "Karen", "Kilimani", "South B", "South C", "Kasarani", "Ruaka", "Lavington", "Runda", "Kiambu"]],
        "sameAs": [PARTNER_URL, "https://www.youtube.com/watch?v=pS5G8CcvKI4"],
    }
    if full:
        items = [("Microwave Oven Diagnosis Service", "Accurate fault diagnosis for microwave ovens in Nairobi", 1500, 2500),
                 ("Microwave Oven Repair Service", "Full repair of all microwave faults in Nairobi", 3500, 12000),
                 ("Magnetron Replacement", "Magnetron replacement for microwaves not heating", 8000, 18000),
                 ("Microwave Oven Maintenance", "Preventive servicing to extend microwave lifespan", 2500, 5000),
                 ("Inbuilt Microwave Installation", "Professional built-in microwave installation in Nairobi", 2000, 5000),
                 ("Commercial Microwave Repair", "Priority repair for restaurant, hotel and office microwaves", None, None)]
        els = []
        for nm, d, lo, hi in items:
            o = {"@type": "Offer", "itemOffered": {"@type": "Service", "name": nm, "description": d}}
            if lo: o["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": str(lo), "maxPrice": str(hi), "priceCurrency": "KES"}
            els.append(o)
        n["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Microwave Oven Repair Services in Nairobi", "itemListElement": els}
        n["subjectOf"] = {"@id": SITE + "/#repair-video"}
    return n

def website_node():
    return {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": BRAND,
            "inLanguage": "en-KE", "publisher": {"@id": SITE + "/#business"}}

def breadcrumb(path, crumbs):
    return {"@type": "BreadcrumbList", "@id": SITE + path + "#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}

def faq_node(path, qa):
    return {"@type": "FAQPage", "@id": SITE + path + "#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

def graph(page):
    path = page['path']; url = SITE + path
    g = [business_node(full=(path == '/')), website_node()]
    wp = {"@type": page.get('schema_type', 'WebPage'), "@id": url + "#webpage", "url": url, "name": page['title'],
          "description": page['description'], "inLanguage": "en-KE", "isPartOf": {"@id": SITE + "/#website"},
          "about": {"@id": SITE + "/#business"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG},
          "dateModified": TODAY}
    if path != '/': wp["breadcrumb"] = {"@id": url + "#breadcrumb"}
    g.append(wp)
    if path != '/' and page.get('crumbs'):
        g.append(breadcrumb(path, page['crumbs']))
    g.extend(page.get('extra_ld', []))
    return {"@context": "https://schema.org", "@graph": g}

# ───────────────────────── <head> ─────────────────────────
def head(page):
    path = page['path']; url = SITE + path
    robots = page.get('robots', 'index, follow, max-image-preview:large')
    t, d = e(page['title']), e(page['description'])
    og_t = e(page.get('og_title', page['title']))
    ld = jl(graph(page)) if page.get('robots') != 'noindex, follow' else ''
    video = page.get('video_ld', '')
    return f'''<!DOCTYPE html>
<html lang="en-KE">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#071e55">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="en_KE">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{og_t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{OG_IMG}">
<meta property="og:image:width" content="500">
<meta property="og:image:height" content="500">
<meta property="og:image:alt" content="Microwave oven repair in Nairobi — certified technician">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{og_t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{OG_IMG}">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
{ld}
{video}
</head>
'''

def page_shell(page, main_html):
    return (head(page) + '<body>\n' + sprite() + '\n' + header(page['path']) + '\n<main id="main">\n' + main_html +
            '\n</main>\n' + footer() + '\n<script src="/assets/js/site.js" defer></script>\n</body>\n</html>\n')

# ───────────────────────── reusable blocks ─────────────────────────
def hero(h1_html, lead, crumbs, ctas=True):
    cr = ''
    for i, (n, u) in enumerate(crumbs):
        if i == len(crumbs) - 1: cr += f'<li><span aria-current="page">{e(n)}</span></li>'
        else: cr += f'<li><a href="{u}">{e(n)}</a></li>'
    c = (f'<div class="sv-hero-ctas"><a href="tel:{PHONE_E164}" class="sv-btn-primary"><svg class="icon"><use href="#ic-phone"/></svg>Call {PHONE_DISPLAY}</a>'
         f'<a href="https://wa.me/{PHONE_E164[1:]}" class="sv-btn-outline" target="_blank" rel="noopener">WhatsApp us</a></div>') if ctas else ''
    return f'''<section class="pg-hero"><div class="pg-hero-inner">
<nav aria-label="Breadcrumb"><ol class="pg-crumbs">{cr}</ol></nav>
<h1>{h1_html}</h1><p class="pg-lead">{lead}</p>{c}</div></section>'''

def section(inner, alt=False):
    return f'<section class="sv-section{" sv-section-alt" if alt else ""}"><div class="sv-section-inner"><div class="pg-prose">{inner}</div></div></section>'

def related(exclude=''):
    cards = [('/microwave-repair-nairobi-service.html', 'Microwave Repair Service', 'What we fix, how it works, and why a professional repair is the safe choice.'),
             ('/microwave-problems.html', 'Common Microwave Problems', 'Symptom, cause and fix for the 10 faults we see most.'),
             ('/area.html', 'Areas We Serve', 'Lavington, Runda, Kiambu and the rest of Nairobi County.'),
             ('/#pricing', 'Repair Costs', 'Typical price ranges for diagnosis, parts and labour.'),
             ('/contact.html', 'Contact &amp; Booking', 'Call, WhatsApp or email for a same-day slot.')]
    cs = ''.join(f'<a class="pg-card" href="{u}"><h3>{t}</h3><p>{d}</p><span class="pg-more">Read more →</span></a>' for u, t, d in cards if u != exclude)
    return f'<section class="sv-section sv-section-alt"><div class="sv-section-inner"><div class="sv-section-header"><div class="sv-section-eyebrow">Keep Reading</div><h2 class="sv-section-title">More on <em>Microwave Repair</em></h2></div><div class="pg-grid cols-3">{cs}</div></div></section>'

def cta(title='Need Microwave Oven Repair in Nairobi?'):
    return f'''<section class="sv-cta-banner"><div class="sv-cta-banner-inner"><div>
<div class="sv-cta-banner-eyebrow">Book Today</div><h2 class="sv-cta-banner-title">{title}</h2>
<p class="sv-cta-banner-sub">Same-day service · All brands · Genuine parts · 90-day warranty</p></div>
<div class="sv-cta-banner-btns"><a href="tel:{PHONE_E164}" class="sv-cta-dark"><svg class="icon"><use href="#ic-phone"/></svg>Call {PHONE_DISPLAY}</a>
<a href="mailto:{EMAIL}" class="sv-cta-wa" style="background:var(--navy-dark)"><svg class="icon"><use href="#ic-mail"/></svg>Email Us</a></div></div></section>'''

def faq_html(qa):
    out = '<div class="sv-faq-list">'
    for q, a in qa:
        out += (f'<div class="sv-faq-item"><button class="sv-faq-q" aria-expanded="false"><span>{e(q)}</span>'
                f'<span class="sv-faq-arrow"><svg class="icon"><use href="#ic-chevron-down"/></svg></span></button><div class="sv-faq-a">{e(a)}</div></div>')
    return out + '</div>'

def write(page, main_html):
    fn = 'index.html' if page['path'] == '/' else page['path'].lstrip('/')
    open(os.path.join(ROOT, fn), 'w', encoding='utf-8').write(page_shell(page, main_html))
    return fn

# ───────────────────────── pages ─────────────────────────
def build_home():
    body = read(os.path.join(SRC, 'home-body.html'))
    body = re.sub(r'\s*onclick="goTab\(\'([^\']+)\',this\)"', r' data-goto="\1"', body)
    body = re.sub(r'\s*onclick="toggleFaq\(this\)"', '', body)
    for nm, u in [('Lavington', '/lavington.html'), ('Runda', '/runda.html'), ('Kiambu Town', '/kiambu.html'), ('Kiambu Road', '/kiambu.html')]:
        body = body.replace(f'<div class="sv-area-pill"><span class="sv-area-dot"></span>{nm}</div>',
                            f'<a class="sv-area-pill" href="{u}"><span class="sv-area-dot"></span>{nm}</a>')
    # contextual links into the inner pages
    body = re.sub(r'(id="services">.*?<p class="sv-section-sub">.*?)</p>',
                  r'\1</p>\n      <a class="pg-link" href="/microwave-repair-nairobi-service.html">Full microwave repair service details →</a>', body, count=1, flags=re.S)
    body = re.sub(r'(id="faults".*?<p class="sv-section-sub">.*?)</p>',
                  r'\1</p>\n      <a class="pg-link" href="/microwave-problems.html">Read the symptom-by-symptom fault guide →</a>', body, count=1, flags=re.S)
    body = re.sub(r'(id="areas">.*?<p class="sv-section-sub">.*?)</p>',
                  r'\1</p>\n      <a class="pg-link" href="/area.html">See all areas we serve →</a>', body, count=1, flags=re.S)
    # first section is the hero: it must be the <h1> page; home has one <h1> already
    faq_qa = json.load(open(os.path.join(CONTENT, 'home_faq.json'), encoding='utf-8'))
    video = jl({"@context": "https://schema.org", "@type": "VideoObject", "@id": SITE + "/#repair-video",
        "name": "Microwave Oven Repair Walkthrough — Nairobi",
        "description": "A look at how our technicians diagnose and repair common microwave oven faults on-site in Nairobi.",
        "thumbnailUrl": ["https://i.ytimg.com/vi/pS5G8CcvKI4/maxresdefault.jpg"], "uploadDate": "2025-01-01",
        "contentUrl": "https://www.youtube.com/watch?v=pS5G8CcvKI4", "embedUrl": "https://www.youtube.com/embed/pS5G8CcvKI4",
        "publisher": {"@id": SITE + "/#business"}})
    page = dict(path='/', title='Microwave Oven Repair in Nairobi | Same-Day Service | Call 0746801984',
        description='Professional microwave oven repair in Nairobi. Same-day fixes for all brands — Samsung, LG, Bosch, Ramtons. Certified technicians, genuine parts, 90-day warranty.',
        og_title='Microwave Oven Repair in Nairobi — Same-Day Service | 0746801984',
        extra_ld=[faq_node('/', faq_qa)], video_ld=video)
    return write(page, body)

def build_inner(slug):
    c = json.load(open(os.path.join(CONTENT, slug + '.json'), encoding='utf-8'))
    path = c['path']
    crumbs = [('Home', '/')] + ([('Areas', '/area.html')] if c.get('area_child') else []) + [(c['crumb'], path)]
    extra = []
    if c.get('faq'):
        extra.append(faq_node(path, [tuple(x) for x in c['faq']]))
    if c.get('service_ld'):
        s = c['service_ld']
        extra.append({"@type": "Service", "@id": SITE + path + "#service", "name": s['name'], "serviceType": "Microwave oven repair",
                      "provider": {"@id": SITE + "/#business"}, "areaServed": s['area'], "url": SITE + path,
                      "description": c['description']})
    if c.get('itemlist'):
        extra.append({"@type": "ItemList", "@id": SITE + path + "#list", "name": c['itemlist_name'],
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n} for i, n in enumerate(c['itemlist'])]})
    page = dict(path=path, title=c['title'], description=c['description'], crumbs=crumbs, extra_ld=extra,
                schema_type=c.get('schema_type', 'WebPage'), og_title=c.get('og_title', c['title']))
    main = hero(c['h1'], c['lead'], crumbs) + section(c['body_html'])
    if c.get('faq'):
        main += f'<section class="sv-section"><div class="sv-section-inner"><div class="pg-prose"><h2>Frequently asked questions</h2>{faq_html([tuple(x) for x in c["faq"]])}</div></div></section>'
    main += related(exclude=path) + cta(c.get('cta_title', 'Need Microwave Oven Repair in Nairobi?'))
    return write(page, main)

def build_404():
    page = dict(path='/404.html', title='Page not found | ' + BRAND, description='The page you were looking for could not be found. Return to the Microwave Oven Repair Nairobi home page.',
                robots='noindex, follow', crumbs=[('Home', '/'), ('404', '/404.html')])
    main = f'''<section class="pg-404" style="margin-top:var(--nav-h)"><div class="num">404</div><h1>We can’t find that page</h1>
<p>The link may be old or mistyped. Try one of these instead, or call us on <a href="tel:{PHONE_E164}"><strong>{PHONE_DISPLAY}</strong></a>.</p>
<div class="sv-hero-ctas"><a class="sv-btn-primary" href="/">Go to home page</a><a class="sv-btn-outline" href="/microwave-repair-nairobi-service.html">Our services</a><a class="sv-btn-outline" href="/contact.html">Contact</a></div></section>'''
    return write(page, main)

def build_all():
    out = [build_home()]
    for slug in ['service', 'problems', 'area', 'lavington', 'runda', 'kiambu', 'contact']:
        out.append(build_inner(slug))
    out.append(build_404())
    # sitemap + robots
    urls = ['/', '/microwave-repair-nairobi-service.html', '/microwave-problems.html', '/area.html', '/lavington.html', '/runda.html', '/kiambu.html', '/contact.html']
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    print('built:', ', '.join(out))

if __name__ == '__main__':
    build_all()
