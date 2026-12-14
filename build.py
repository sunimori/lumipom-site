"""Build the static lumipom.com website into dist/. Python 3.9+, no packages.

dist/ holds the tracked static files (style.css, app.js, assets/) and the
generated ones written here: the four HTML pages, locales.js, CNAME, robots.txt,
sitemap.xml, app-ads.txt and .nojekyll. Pages are rendered in English; app.js
swaps the text for the visitor's language from locales.js.
"""
from html import escape
from pathlib import Path
import json

from content import (APP_ADS, APPLE_PRIVACY, COPY, DEFAULT_LANGUAGE, DOMAIN, GAME_LANGUAGES, GOOGLE_PARTNER_SITES,
                     LANGUAGES, RTL_LANGUAGES, STORE_URL, STUDIO_URL, SUPPORT_EMAIL)

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
ORIGIN = f'https://{DOMAIN}'
EN = COPY[DEFAULT_LANGUAGE]

for code, _, _ in LANGUAGES:
    assert COPY[code].keys() == EN.keys() and all(v.strip() for v in COPY[code].values()), code


def t(key, tag='span', cls=''):
    """An element whose text app.js replaces with the visitor's language."""
    attr = f' class="{cls}"' if cls else ''
    return f'<{tag}{attr} data-t="{key}">{escape(EN[key])}</{tag}>'


def img(src, width, height, cls='', alt='', alt_key=None, lazy=True, suffix=''):
    """alt_key makes the alt text translatable; suffix (e.g. ' 2') is appended as is."""
    if alt_key:
        alt = EN[alt_key] + suffix
    parts = [f'src="/assets/{src}"', f'width="{width}"', f'height="{height}"', f'alt="{escape(alt, quote=True)}"']
    if cls:
        parts.insert(0, f'class="{cls}"')
    if alt_key:
        parts.append(f'data-alt="{alt_key}"')
        if suffix:
            parts.append(f'data-alt-suffix="{suffix}"')
    if lazy:
        parts.append('loading="lazy"')
    parts.append('decoding="async"')
    return '<img ' + ' '.join(parts) + '>'


EXTERNAL = 'target="_blank" rel="noopener noreferrer"'
ARROW = '<span class="arrow flip" aria-hidden="true">↗</span>'  # .flip: mirrored when the page is right to left

# The language menu, shared by every Sunimori site: a disclosure button (globe, short code, chevron)
# and a panel of all languages in two columns, filled column-first. The panel is always left to right.
GLOBE = ('<svg class="locale-globe" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false">'
         '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.6" ry="9.5"/><path d="M2.5 12h19"/></svg>')
CHEVRON = ('<svg class="locale-chev" viewBox="0 0 24 24" width="13" height="13" aria-hidden="true" focusable="false">'
           '<path d="m6 9 6 6 6-6"/></svg>')
CHECK = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path d="m4 12 5 5L20 6"/></svg>'


def language_menu(word):
    """word: "Language" in the page's language. app.js keeps the labels and the current item up to date.
    Items are reached with the arrow keys (tabindex -1), so Tab leaves the menu in one step."""
    first, name, short = LANGUAGES[0]
    items = ''
    for code, native, abbr in LANGUAGES:
        rtl = ' data-dir="rtl"' if code in RTL_LANGUAGES else ''
        items += (f'<button type="button" tabindex="-1" lang="{code}" data-lang="{code}" data-short="{escape(abbr, quote=True)}"{rtl} '
                  f'aria-current="{str(code == first).lower()}"><span dir="auto">{escape(native)}</span>{CHECK}</button>')
    return (f'<div class="locale"><button id="language" type="button" aria-expanded="false" aria-controls="languages" '
            f'aria-label="{escape(word, quote=True)}: {escape(name, quote=True)}">{GLOBE}<span class="locale-short">{escape(short)}</span>{CHEVRON}</button>'
            f'<div id="languages" class="langs" role="group" dir="ltr" aria-label="{escape(word, quote=True)}" data-label="language">{items}</div></div>')


def store_badge(cls=''):
    """"Coming soon" pill while STORE_URL is None; a download button once it is set."""
    cls = f' {cls}' if cls else ''
    if STORE_URL:
        return (f'<a class="store store-live{cls}" href="{STORE_URL}" {EXTERNAL}>'
                f'<span class="store-text">{t("download", "strong")}{t("coming_sub", "small")}</span>{ARROW}</a>')
    return (f'<p class="store store-soon{cls}"><span class="store-dot" aria-hidden="true"></span>'
            f'<span class="store-text">{t("coming", "strong")}{t("coming_sub", "small")}</span></p>')


header = f'''<header class="site-header">
<div class="wrap bar">
<a class="brand" href="/">{img('icon.webp?v=20261202', 512, 512, cls='brand-icon', lazy=False)}{t('name', cls='brand-name')}</a>
<nav class="site-nav" aria-label="Lumipom" data-label="name">
<a href="/#game">{t('nav_game')}</a>
<a href="/#features">{t('nav_features')}</a>
<a href="/#screens">{t('nav_screens')}</a>
<a href="/support/">{t('support')}</a>
</nav>
{language_menu(EN['language'])}
</div>
</header>'''

footer = f'''<footer class="site-footer">
<div class="wrap footer-grid">
<div class="footer-brand">
<a class="brand" href="/">{img('icon.webp?v=20261202', 512, 512, cls='brand-icon')}{t('name', cls='brand-name')}</a>
{t('footer_note', 'p')}
</div>
<nav class="footer-links" aria-label="Lumipom" data-label="name">
<a href="/support/">{t('support')}</a>
<a href="/privacy/">{t('privacy')}</a>
<a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>
<a href="{STUDIO_URL}" {EXTERNAL}>Sunimori {ARROW}</a>
</nav>
</div>
<div class="wrap footer-bottom"><span>© 2026 Sunimori</span></div>
</footer>'''


def page(route, body, title='title', kind='inner'):
    """Write one page. title is a COPY key; inner pages get " — Lumipom" appended."""
    url = ORIGIN + ('/' if route == '/404.html' else route)
    full_title = EN[title] if title == 'title' else f"{EN[title]} — {EN['name']}"
    description = escape(EN['description'], quote=True)
    robots = '<meta name="robots" content="noindex">' if route == '/404.html' else ''
    csp = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
           "connect-src 'none'; object-src 'none'; base-uri 'self'; form-action 'none'")
    html = f'''<!doctype html>
<html lang="{DEFAULT_LANGUAGE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#FBF7F1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="{csp}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(full_title, quote=True)}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Lumipom">
<meta property="og:image" content="{ORIGIN}/assets/icon.png?v=20261202">
<link rel="icon" href="/assets/favicon.png?v=20261202" type="image/png">
<link rel="apple-touch-icon" href="/assets/icon.png?v=20261202">
<link rel="stylesheet" href="/style.css?v=20261214">
<script src="/locales.js" defer></script>
<script src="/app.js" defer></script>
</head>
<body class="{kind}" data-title="{title}">
<a class="skip" href="#main" data-t="skip">{escape(EN['skip'])}</a>
{header}
<main id="main">
{body}
</main>
{footer}
</body>
</html>
'''
    if route == '/404.html':
        dest = DIST / '404.html'
    else:
        dest = DIST / route.strip('/') / 'index.html' if route != '/' else DIST / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding='utf-8')


# ---------------------------------------------------------------- home
LINK_PATH = 'M13 60V21a9 9 0 0 1 9-9h56a9 9 0 0 1 9 9v39'
hero = f'''<section class="hero">
<div class="wrap hero-grid">
<div class="hero-copy">
{t('hero_eyebrow', 'p', 'eyebrow')}
<h1 data-t="name">{escape(EN['name'])}</h1>
{t('hero_pitch', 'p', 'pitch')}
<div class="hero-actions">
{store_badge()}
<a class="more" href="#game">{t('hero_more')} <span aria-hidden="true">↓</span></a>
</div>
</div>
<div class="hero-art" aria-hidden="true">
<div class="hero-blob"></div>
<svg class="hero-link" viewBox="0 0 100 100" fill="none">
<path class="link-glow" d="{LINK_PATH}"/>
<path class="link-yarn" d="{LINK_PATH}"/>
<path class="spark s1" d="M31 1.5l1.1 2.9 2.9 1.1-2.9 1.1-1.1 2.9-1.1-2.9-2.9-1.1 2.9-1.1z"/>
<path class="spark s2" d="M95 27l.9 2.3 2.3.9-2.3.9-.9 2.3-.9-2.3-2.3-.9 2.3-.9z"/>
<path class="spark s3" d="M4 36l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>
</svg>
{img('tile-0.webp', 192, 192, cls='hero-tile tile-a', lazy=False)}
{img('tile-0.webp', 192, 192, cls='hero-tile tile-b', lazy=False)}
{img('pet-bobo.webp', 384, 384, cls='hero-pet', lazy=False)}
{img('egg.webp?v=20261203', 320, 320, cls='hero-egg', lazy=False)}
{img('pet-xingpao.webp', 320, 320, cls='hero-friend', lazy=False)}
</div>
</div>
</section>'''

steps = [('step1', 'tile-1.webp', 192), ('step2', 'egg.webp?v=20261203', 320), ('step3', 'pet-bobo-evolved.webp', 320)]
step_items = ''.join(f'''<li class="step">
<span class="step-art">{img(src, size, size)}</span>
<span class="step-num" aria-hidden="true">{i}</span>
{t(key + "_title", "h3")}
{t(key + "_body", "p")}
</li>
''' for i, (key, src, size) in enumerate(steps, 1))
intro = f'''<section class="intro wrap" id="game">
{t('intro_label', 'p', 'eyebrow')}
{t('intro_title', 'h2')}
{t('intro_body', 'p', 'lead')}
<ol class="steps">
{step_items}</ol>
</section>'''

features = [
    ('f1', 'boss-whale.webp', 500, 300, 'tint-sky'),
    ('f2', 'pet-chacha.webp', 320, 320, 'tint-peach'),
    ('f3', 'pet-liuli.webp', 320, 320, 'tint-lilac'),
    ('f4', 'pet-mimi.webp', 320, 320, 'tint-butter'),
    ('f5', 'tile-wild.webp', 192, 192, 'tint-pink'),
    ('f6', 'pet-nuogu.webp', 320, 320, 'tint-mint'),
]
feature_cards = ''.join(f'''<article class="feature {tint}">
<span class="feature-art">{img(src, w, h)}</span>
{t(key + '_title', 'h3')}
{t(key + '_body', 'p')}
</article>
''' for key, src, w, h, tint in features)
features_section = f'''<section class="features" id="features">
<div class="wrap">
<div class="section-head">
{t('features_label', 'p', 'eyebrow')}
{t('features_title', 'h2')}
</div>
<div class="feature-grid">
{feature_cards}</div>
</div>
</section>'''

# The page uses exactly shot-1.jpg, shot-2.jpg and shot-3.jpg (portrait, about 660 px wide).
shots = ''.join(
    f'<li class="phone phone-{i}">{img(f"shot-{i}.jpg", 660, 1435, alt_key="shot_alt", suffix=f" {i}")}</li>\n'
    for i in (1, 2, 3))
screens = f'''<section class="screens wrap" id="screens">
<div class="section-head">
{t('shots_label', 'p', 'eyebrow')}
{t('shots_title', 'h2')}
</div>
<ul class="phones" tabindex="0" aria-label="{escape(EN['shots_label'], quote=True)}" data-label="shots_label">
{shots}</ul>
</section>'''

free = f'''<section class="free wrap">
<div class="free-card">
{img('tile-3.webp', 192, 192, cls='free-art')}
<div>
{t('free_title', 'h2')}
{t('free_body', 'p')}
</div>
</div>
</section>'''

closing = f'''<section class="closing wrap">
<div class="closing-card">
{img('icon.webp?v=20261202', 512, 512, cls='app-icon', alt_key='icon_alt')}
{t('closing_title', 'h2')}
{t('closing_body', 'p', 'closing-body')}
{store_badge('on-blue')}
<a class="studio" href="{STUDIO_URL}" {EXTERNAL}>{t('studio')} {ARROW}</a>
{img('pet-tuntun.webp', 320, 320, cls='closing-pet pet-left')}
{img('pet-kazi.webp', 320, 320, cls='closing-pet pet-right')}
</div>
</section>'''

page('/', hero + intro + features_section + screens + free + closing, kind='home')

# ---------------------------------------------------------------- support
back = f'<a class="back" href="/"><span class="flip" aria-hidden="true">←</span> {t("back")}</a>'
language_list = ('<p class="language-list">'
                 + ''.join(f'<span lang="{code}">{escape(name)}</span>' for code, name, _ in GAME_LANGUAGES) + '</p>')
faq_extra = {'a7': language_list}
faq = ''.join(
    f'<details><summary>{t(f"q{i}")}</summary><div class="answer">{t(f"a{i}", "p")}{faq_extra.get(f"a{i}", "")}</div></details>\n'
    for i in range(1, 9))


def mail(subject):
    return (f'<a class="contact-email" href="mailto:{SUPPORT_EMAIL}?subject=Lumipom%20{subject}">'
            f'{SUPPORT_EMAIL}</a>')


support = f'''<section class="doc wrap">
{back}
<div class="doc-head">
{img('pet-rongdeng.webp', 320, 320, cls='doc-pet', lazy=False)}
<div>
{t('support_title', 'h1')}
{t('support_intro', 'p', 'lead')}
</div>
</div>
<div class="faq">
{faq}</div>
<div class="contact-card">
{t('contact_title', 'h2')}
{t('contact_body', 'p')}
{mail('Support')}
</div>
</section>'''
page('/support/', support, 'support_title')

# ---------------------------------------------------------------- privacy


def policy_link(key, href):
    return f'<p class="policy-link"><a href="{href}" {EXTERNAL}>{t(key)} {ARROW}</a></p>'


sections = [
    ('p1', ['p1_body'], ''),
    ('p2', ['p2_body'], ''),
    ('p3', ['p3_body'], policy_link('apple_privacy', APPLE_PRIVACY)),
    ('p4', ['p4_body'], ''),
    ('p5', ['p5_body', 'p5_body2'], policy_link('google_privacy', GOOGLE_PARTNER_SITES)),
    ('p6', ['p6_body'], ''),
    ('p7', ['p7_body'], ''),
    ('p8', ['p8_body'], ''),
    ('p9', ['p9_body'], mail('Privacy')),
]
policy = ''.join(
    f'<section class="policy-section">{t(key + "_title", "h2")}{"".join(t(b, "p") for b in bodies)}{extra}</section>\n'
    for key, bodies, extra in sections)
privacy = f'''<section class="doc wrap">
{back}
<div class="doc-head">
{img('pet-dingdang.webp', 320, 320, cls='doc-pet', lazy=False)}
<div>
{t('privacy_title', 'h1')}
{t('updated', 'p', 'updated')}
</div>
</div>
{t('privacy_intro', 'p', 'lead')}
<div class="policy">
{policy}</div>
</section>'''
page('/privacy/', privacy, 'privacy_title')

# ---------------------------------------------------------------- 404
not_found = f'''<section class="doc wrap lost">
{img('pet-kacha.webp', 320, 320, cls='lost-pet', lazy=False)}
<p class="eyebrow">404</p>
{t('not_found', 'h1')}
{t('not_found_body', 'p', 'lead')}
{back}
</section>'''
page('/404.html', not_found, 'not_found')

# ---------------------------------------------------------------- data files
locales = {code: COPY[code] for code, _, _ in LANGUAGES}
(DIST / 'locales.js').write_text(
    'window.LUMIPOM_COPY=' + json.dumps(locales, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
(DIST / 'CNAME').write_text(DOMAIN + '\n')
(DIST / '.nojekyll').touch()
(DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n')
# Authorises Google AdMob to sell the app's ad space. AdMob reads it from the
# domain in the App Store Marketing URL, which must stay https://lumipom.com/.
(DIST / 'app-ads.txt').write_text(APP_ADS)
(DIST / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + ''.join(f'<url><loc>{ORIGIN}{p}</loc></url>' for p in ['/', '/support/', '/privacy/'])
    + '</urlset>\n')
print(f'Built 4 pages in {len(LANGUAGES)} languages. Store link: {STORE_URL or "off (coming soon)"}.')

# Keep the static product document as a fallback. The localized, interactive
# homepage ships with its own runtime. Other routes retain the site scripts.
landing = DIST / 'index.html'
markup = landing.read_text(encoding='utf-8')
import re
markup, count = re.subn(r'<script [^>]*src="/(?:locales|app)\.js[^"]*"[^>]*></script>', '', markup)
assert count == 2, 'Review homepage script tags before replacing them'
import hashlib
# Browsers keep files for a while, so the showcase script and stylesheet are linked with a hash of their content
# (line endings ignored, so every platform builds the same page): a new showcase never meets an old file.
def showcase(name):
    data = (DIST / 'showcase' / name).read_bytes().replace(b'\r\n', b'\n')
    return f'/showcase/{name}?v={hashlib.sha256(data).hexdigest()[:10]}'
landing.write_text(markup.replace('</head>', f'<link rel="preload" as="image" href="/showcase/cover.webp"><link rel="stylesheet" data-showcase media="not all" href="{showcase("home.css")}"><script src="{showcase("home.js")}" defer></script></head>'), encoding='utf-8')

# Use the same copy, translations and metadata for the support and policy layout.
from help_center import build_documents
build_documents(DIST, "lumipom", "Lumipom")
