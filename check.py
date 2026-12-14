"""Validate the source copy and the built dist/ before every deployment.

Run after build.py. Exits non-zero and lists every problem it finds.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import sys

from content import (APP_ADS, APPLE_PRIVACY, COPY, DEFAULT_LANGUAGE, DOMAIN, GAME_LANGUAGES, GOOGLE_PARTNER_SITES,
                     LANGUAGES, RTL_LANGUAGES, STORE_URL, STUDIO_URL, SUPPORT_EMAIL)

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
ORIGIN = f'https://{DOMAIN}'
# The language menu shared by every Sunimori site: order, native names, short codes. English first and default.
SPEC_LANGUAGES = [('en', 'English', 'EN'), ('zh-Hans', '简体中文', '简中'), ('zh-Hant', '繁體中文', '繁中'),
                  ('ja', '日本語', 'JA'), ('ko', '한국어', 'KO'), ('es', 'Español', 'ES'), ('fr', 'Français', 'FR'),
                  ('de', 'Deutsch', 'DE'), ('pt-BR', 'Português (Brasil)', 'PT'), ('it', 'Italiano', 'IT'),
                  ('ru', 'Русский', 'RU'), ('ar', 'العربية', 'AR')]
EXPECTED_LANGUAGES = [code for code, _, _ in SPEC_LANGUAGES]
# The game itself has no Arabic: the support page lists its 11 languages.
EXPECTED_GAME_LANGUAGES = [code for code in EXPECTED_LANGUAGES if code != 'ar']
PAGES = ['index.html', 'privacy/index.html', 'support/index.html', '404.html']
SHOTS = ['shot-1.jpg', 'shot-2.jpg', 'shot-3.jpg']
ALLOWED_SUFFIXES = {'.html', '.css', '.js', '.png', '.jpg', '.webp', '.woff2', '.txt', '.xml'}
MAX_DIST_BYTES = 3 * 1024 * 1024
issues = []


def problem(message):
    issues.append(message)


# ------------------------------------------------------------ 1. copy
codes = [code for code, _, _ in LANGUAGES]
if LANGUAGES != SPEC_LANGUAGES:
    problem(f'LANGUAGES must follow the shared language menu {SPEC_LANGUAGES}, got {LANGUAGES}')
if RTL_LANGUAGES != {'ar'}:
    problem('Arabic, and only Arabic, is right to left')
if [code for code, _, _ in GAME_LANGUAGES] != EXPECTED_GAME_LANGUAGES:
    problem(f'GAME_LANGUAGES must be the game\'s 11 languages {EXPECTED_GAME_LANGUAGES}')
if DEFAULT_LANGUAGE != 'en':
    problem('English must be the default language')
if set(COPY) != set(EXPECTED_LANGUAGES):
    problem(f'COPY languages differ: {sorted(set(COPY) ^ set(EXPECTED_LANGUAGES))}')
EN = COPY['en']
for code in codes:
    copy = COPY.get(code, {})
    for key in sorted(EN.keys() - copy.keys()):
        problem(f'{code}: missing key {key}')
    for key in sorted(copy.keys() - EN.keys()):
        problem(f'{code}: unknown key {key}')
    for key, value in copy.items():
        if not isinstance(value, str) or not value.strip():
            problem(f'{code}: empty text for {key}')
        elif value != value.strip() or '\n' in value or '  ' in value:
            problem(f'{code}: stray whitespace in {key}')

# Leftover placeholder or template text, in any language.
PLACEHOLDER = re.compile(
    r'TODO|TBD|FIXME|XXX|PLACEHOLDER|lorem|ipsum|__\w+__|\{\w*\}|%[sd]|\$\{|<[a-z/!]|&[a-z]+;|example\.(com|org)|'
    r'id0{6,}|待定|待补|占位|占位符|プレースホルダ|仮テキスト', re.IGNORECASE)
for code in codes:
    for key, value in COPY.get(code, {}).items():
        found = PLACEHOLDER.search(value)
        if found:
            problem(f'{code}: placeholder-looking text in {key}: {found.group(0)!r}')

# A translation identical to the English text is almost always a forgotten one.
SAME_AS_ENGLISH_OK = {
    ('*', 'name'), ('it', 'privacy'), ('fr', 'p9_title'), ('de', 'shots_label'),
}
for code in codes[1:]:
    for key, value in COPY.get(code, {}).items():
        if value == EN.get(key) and ('*', key) not in SAME_AS_ENGLISH_OK and (code, key) not in SAME_AS_ENGLISH_OK:
            problem(f'{code}: {key} is identical to English (untranslated?)')

# The game's name: 团团连 / 團團連 in Chinese, Lumipom everywhere else.
NAMES = {'zh-Hans': '团团连', 'zh-Hant': '團團連'}
for code in codes:
    if COPY.get(code, {}).get('name') != NAMES.get(code, 'Lumipom'):
        problem(f'{code}: wrong game name')
    for key, value in COPY.get(code, {}).items():
        wrong = [n for c, n in NAMES.items() if c != code and n in value]
        if wrong:
            problem(f'{code}: {key} uses another language\'s game name')

# Facts that must survive translation (digits are the same in all 11 languages).
FACTS = {
    'updated': ['2026', '27'],           # effective date 27 November 2026
    'a3': ['5', '20'],                   # stamina: 5 points, one every 20 minutes
    'a7': ['11'], 'f6_body': ['11'],     # 11 languages
    'f1_title': ['100'], 'f2_title': ['20'], 'a2': ['20'],
    'p7_body': ['13'],                   # not directed at children under 13
    'p5_body': ['Google AdMob', 'IP'], 'p8_body': ['GitHub Pages', 'IP'], 'p2_body': ['iCloud', 'Apple'],
    'p3_body': ['Apple'], 'p4_body': ['Bluetooth|蓝牙|藍牙'], 'p6_body': ['Apple'],
    'coming': ['App Store'], 'a8': ['App Store', 'iPhone'],
}
for key, needles in FACTS.items():
    for code in codes:
        value = COPY.get(code, {}).get(key, '')
        for needle in needles:
            if not re.search(rf'(?<!\d)(?:{needle})(?!\d)', value):
                problem(f'{code}: {key} lost the fact {needle!r}')
# A year or a price must never slip into copy that has no date.
for code in codes:
    for key, value in COPY.get(code, {}).items():
        if key != 'updated' and re.search(r'20\d\d', value):
            problem(f'{code}: unexpected year in {key}')

# ------------------------------------------------------------ 2. built files
ALLOWED_EXTERNAL = {STUDIO_URL, GOOGLE_PARTNER_SITES, APPLE_PRIVACY}
if STORE_URL:
    if not re.fullmatch(r'https://apps\.apple\.com/app/id\d{9,10}', STORE_URL):
        problem('STORE_URL must look like https://apps.apple.com/app/id1234567890 (no storefront)')
    ALLOWED_EXTERNAL.add(STORE_URL)
# Not requests: XML namespace identifiers.
NAMESPACES = {'http://www.sitemaps.org/schemas/sitemap/0.9'}
SECRET_PATTERNS = [r'-----BEGIN [A-Z ]*PRIVATE KEY-----', r'gh[pousr]_[A-Za-z0-9]{30,}', r'github_pat_[A-Za-z0-9_]{40,}',
                   r'sk-[A-Za-z0-9_-]{30,}', r'AKIA[A-Z0-9]{16}', r'AIza[A-Za-z0-9_-]{30,}']


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path, self.refs, self.ids, self.langs = path, [], set(), []
        self.panel = {}
        self.h1 = self.store_links = 0
        self.keys = set()
        self.html_lang = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        where = self.path.relative_to(DIST)
        if tag == 'html':
            self.html_lang = a.get('lang')
        if a.get('id'):
            if a['id'] in self.ids:
                problem(f'{where}: duplicate id {a["id"]}')
            self.ids.add(a['id'])
        if tag == 'h1':
            self.h1 += 1
        if a.get('data-lang'):
            self.langs.append((a['data-lang'], a.get('lang'), a.get('data-short'), a.get('data-dir')))
        if a.get('id') == 'languages':
            self.panel = a
        for attr in ('data-t', 'data-label', 'data-alt'):
            if attr in a:
                self.keys.add(a[attr])
                if a[attr] not in EN:
                    problem(f'{where}: {attr}="{a[attr]}" has no translation')
        if tag == 'img' and ('alt' not in a or not a.get('width') or not a.get('height')):
            problem(f'{where}: image {a.get("src")} needs alt, width and height')
        if tag == 'a' and a.get('target') == '_blank' and 'noopener' not in a.get('rel', ''):
            problem(f'{where}: external link without rel=noopener')
        if tag == 'script' and not a.get('src'):
            problem(f'{where}: inline script (blocked by the page\'s own Content-Security-Policy)')
        if tag == 'style' or 'style' in a:
            problem(f'{where}: inline style (blocked by the page\'s own Content-Security-Policy)')
        if any(name.startswith('on') for name in a):
            problem(f'{where}: inline event handler')
        if tag in ('iframe', 'object', 'embed', 'form'):
            problem(f'{where}: <{tag}> is not allowed')
        if tag == 'a' and 'apps.apple.com' in a.get('href', ''):
            self.store_links += 1
        for attr in ('href', 'src', 'srcset', 'poster', 'action', 'content'):
            value = a.get(attr)
            if not value:
                continue
            if attr == 'content' and not re.match(r'https?:', value):
                continue
            if attr == 'srcset':
                self.refs.extend((tag, part.split()[0]) for part in value.split(',') if part.strip())
            else:
                self.refs.append((tag, value))


if not DIST.is_dir():
    sys.exit('dist/ is missing: run python3 build.py first')
pages, total = {}, 0
for file in sorted(DIST.rglob('*')):
    if file.is_symlink():
        problem(f'symlink in dist: {file.relative_to(DIST)}')
        continue
    if not file.is_file():
        continue
    total += file.stat().st_size
    rel = file.relative_to(DIST).as_posix()
    if rel not in ('CNAME', '.nojekyll') and file.suffix not in ALLOWED_SUFFIXES:
        problem(f'unexpected file in dist: {rel}')
    if file.suffix == '.html':
        parser = Page(file)
        parser.feed(file.read_text(encoding='utf-8'))
        pages[rel] = parser
if total > MAX_DIST_BYTES:
    problem(f'dist is {total / 1048576:.2f} MB, over the 3 MB budget')
for rel in PAGES:
    if rel not in pages:
        problem(f'missing page: {rel}')
for rel in sorted(set(pages) - set(PAGES)):
    problem(f'unexpected page: {rel}')

used_keys = set()
for rel, p in pages.items():
    used_keys |= p.keys
    if p.h1 != 1:
        problem(f'{rel}: expected exactly one h1, found {p.h1}')
    if p.langs != [(code, code, short, 'rtl' if code == 'ar' else None) for code, _, short in SPEC_LANGUAGES]:
        problem(f'{rel}: language menu must list the 12 languages in order, Arabic right to left')
    if p.panel.get('dir') != 'ltr':
        problem(f'{rel}: the language panel must be dir="ltr"')
    if p.html_lang != DEFAULT_LANGUAGE:
        problem(f'{rel}: <html lang> must be {DEFAULT_LANGUAGE}')
    if STORE_URL is None and p.store_links:
        problem(f'{rel}: App Store link although STORE_URL is None')
    for tag, ref in p.refs:
        url = urlsplit(ref)
        if url.scheme == 'mailto':
            if url.path != SUPPORT_EMAIL:
                problem(f'{rel}: unexpected mail address {url.path}')
            continue
        if ref.startswith('//') or url.scheme or url.netloc:
            if ref.startswith(ORIGIN + '/'):
                target = DIST / unquote(url.path.lstrip('/'))
                if target.is_dir():
                    target = target / 'index.html'
                if not target.exists():
                    problem(f'{rel}: {ref} does not exist in dist')
            elif ref not in ALLOWED_EXTERNAL:
                problem(f'{rel}: external URL not allowed: {ref}')
            continue
        target = DIST / unquote(url.path.lstrip('/')) if url.path.startswith('/') else DIST / rel / '..' / unquote(url.path)
        if not url.path:
            target = DIST / rel
        target = target.resolve()
        if target.is_dir():
            target = target / 'index.html'
        if not target.exists():
            problem(f'{rel}: broken link or missing asset {ref}')
            continue
        if url.fragment:
            key = target.relative_to(DIST.resolve()).as_posix()
            if key in pages and url.fragment not in pages[key].ids:
                problem(f'{rel}: missing anchor {ref}')
if STORE_URL and pages.get('index.html') and pages['index.html'].store_links != 2:
    problem('index.html: expected the two store badges to link to STORE_URL')

# Keys that only build.py or app.js read, not through a data- attribute.
NOT_IN_MARKUP = {'title', 'description', 'download' if STORE_URL is None else 'coming'}
for key in sorted(EN.keys() - used_keys - NOT_IN_MARKUP):
    problem(f'copy key {key} is not used by any page')

# Every text file in dist: no outside URLs, no placeholder text, no secrets.
URL = re.compile(r'''(?:https?:)?//[A-Za-z0-9][^\s"'<>)\\]*''')
for file in sorted(DIST.rglob('*')):
    if not file.is_file() or file.suffix not in ('.html', '.css', '.js', '.txt', '.xml') and file.name != 'CNAME':
        continue
    rel = file.relative_to(DIST).as_posix()
    text = file.read_text(encoding='utf-8')
    for match in URL.finditer(text):
        found = match.group(0).rstrip('.,;')
        if rel.startswith('showcase/fonts/') and rel.endswith('-LICENSE.txt') and found in {
                'https://github.com/googlefonts/manrope', 'https://github.com/floriankarsten/space-grotesk', 'http://scripts.sil.org/OFL'}:
            continue
        if rel == 'showcase/home.js' and found == 'http://www.w3.org/2000/svg':
            continue
        if found in ALLOWED_EXTERNAL or found in NAMESPACES or found == ORIGIN or found.startswith(ORIGIN + '/'):
            continue
        problem(f'{rel}: external URL not allowed: {found}')
    if file.suffix == '.css':
        if '@import' in text or ('@font-face' in text and rel not in ('showcase/home.css', 'showcase/help.css')):
            problem(f'{rel}: unexpected import or font outside the showcase')
        for ref in re.findall(r'url\(\s*["\']?([^"\')]+)', text):
            if ref.startswith('data:') or not (DIST / ref.lstrip('/')).exists():
                problem(f'{rel}: bad url() reference {ref}')
    if file.suffix == '.html':
        visible = re.sub(r'<[^>]+>', ' ', text)
        found = re.search(r'TODO|TBD|FIXME|XXX|PLACEHOLDER|lorem ipsum|__\w+__|\{\w*\}|\bNone\b|undefined', visible)
        if found:
            problem(f'{rel}: placeholder-looking text: {found.group(0)!r}')
    if any(re.search(pattern, text) for pattern in SECRET_PATTERNS):
        problem(f'{rel}: credential pattern found')

# Screenshots and other required assets.
for name in SHOTS + ['icon.png', 'icon.webp', 'favicon.png']:
    if not (DIST / 'assets' / name).is_file():
        problem(f'missing asset: assets/{name}')
home_refs = {ref for _, ref in pages['index.html'].refs} if 'index.html' in pages else set()
shot_refs = sorted(ref for ref in home_refs if 'shot' in ref)
if shot_refs != [f'/assets/{name}' for name in SHOTS]:
    problem(f'index.html must use exactly {SHOTS}, found {shot_refs}')
referenced = {urlsplit(ref).path for p in pages.values() for _, ref in p.refs}
for file in sorted((DIST / 'assets').glob('*')):
    if f'/assets/{file.name}' not in referenced:
        problem(f'unused asset: assets/{file.name}')

# Generated data files.
try:
    raw = (DIST / 'locales.js').read_text(encoding='utf-8')
    assert raw.startswith('window.LUMIPOM_COPY=') and raw.endswith(';\n')
    if json.loads(raw[len('window.LUMIPOM_COPY='):-2]) != {code: COPY[code] for code in codes}:
        problem('locales.js is out of date: run python3 build.py')
except (OSError, AssertionError, ValueError) as error:
    problem(f'locales.js is missing or malformed: {error!r}')


def read(name):
    path = DIST / name
    return path.read_text(encoding='utf-8') if path.is_file() else None


if read('CNAME') != DOMAIN + '\n' or DOMAIN != 'lumipom.com':
    problem('CNAME must contain exactly lumipom.com')
if read('app-ads.txt') != APP_ADS:
    problem('app-ads.txt must match APP_ADS in content.py')
if not re.fullmatch(r'google\.com, pub-\d{16}, DIRECT, f08c47fec0942fa0\n', APP_ADS):
    problem('APP_ADS is not a well-formed AdMob publisher line')
if read('robots.txt') != f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n':
    problem('robots.txt is out of date')
sitemap = read('sitemap.xml') or ''
if re.findall(r'<loc>([^<]+)</loc>', sitemap) != [f'{ORIGIN}/', f'{ORIGIN}/support/', f'{ORIGIN}/privacy/']:
    problem('sitemap.xml must list /, /support/ and /privacy/')
if not (DIST / '.nojekyll').is_file():
    problem('.nojekyll is missing')
for rel, canonical in [('index.html', '/'), ('privacy/index.html', '/privacy/'), ('support/index.html', '/support/')]:
    if rel in pages and f'<link rel="canonical" href="{ORIGIN}{canonical}">' not in (read(rel) or ''):
        problem(f'{rel}: wrong canonical URL')
privacy_html = read('privacy/index.html') or ''
for needle in (SUPPORT_EMAIL, GOOGLE_PARTNER_SITES, APPLE_PRIVACY, 'data-t="updated"'):
    if needle not in privacy_html:
        problem(f'privacy page lost {needle}')
if SUPPORT_EMAIL not in (read('support/index.html') or ''):
    problem('support page lost the contact address')
game_list = re.search(r'<p class="language-list">(.*?)</p>', read('support/index.html') or '')
if not game_list or re.findall(r'lang="([^"]+)"', game_list.group(1)) != EXPECTED_GAME_LANGUAGES:
    problem('support page must list the game\'s 11 languages (a7)')
# English unless the visitor asks: ?lang= or an earlier choice, never the browser's language.
if re.search(r'navigator\.languages?', read('app.js') or ''):
    problem('app.js must not pick the language from the browser')

# Source files: no secrets.
for file in ROOT.rglob('*'):
    if not file.is_file() or {'.git', '__pycache__', 'dist'} & set(file.relative_to(ROOT).parts):
        continue
    if file.suffix in ('.py', '.md', '.yml', '.txt') or file.name == '.gitignore':
        if any(re.search(pattern, file.read_text(encoding='utf-8')) for pattern in SECRET_PATTERNS):
            problem(f'credential pattern found: {file.relative_to(ROOT)}')

if issues:
    print(f'{len(issues)} problem(s):')
    for issue in issues:
        print(' -', issue)
    sys.exit(1)
print(f'Passed: {len(pages)} pages, {len(codes)} complete languages ({len(EN)} keys each, Arabic right to left), '
      f'language menu, links, anchors, assets, '
      f'external-URL allowlist, placeholder scan, data files. dist is {total / 1048576:.2f} MB. '
      f'Store link: {"on" if STORE_URL else "off (coming soon)"}.')
