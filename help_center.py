"""Static support and policy layout, using the existing product copy and locale menu."""
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re

SOURCE = Path(__file__).resolve().parent / 'help'
ADDRESS = 'support@sunimori.com'


def read(path):
    return path.read_text(encoding='utf-8')


def version(text):
    return sha256(text.encode('utf-8')).hexdigest()[:10]


def icon(name):
    return f'<svg aria-hidden="true"><use href="#{name}"/></svg>'


def match(pattern, text, group=0):
    found = re.search(pattern, text, re.S)
    if not found:
        raise ValueError('Unrecognized page markup for ' + pattern)
    return found[group]


def heading(markup):
    """Retain the original translation keys on a non-heading element."""
    markup = re.sub(r' class=""', '', markup)
    markup = re.sub(r'<h[23]\b', '<span class="chapter"', markup)
    markup = re.sub(r'</h[23]>', '</span>', markup)
    return re.sub(r'>\d+[.、]\s*', '>', markup)


def split_sections(text, tag):
    parts = re.split(fr'(<{tag}\b[^>]*>.*?</{tag}>)', text, flags=re.S)
    if len(parts) < 3:
        raise ValueError('Missing ' + tag)
    return parts[0].strip(), [(heading(title), body.strip())
                             for title, body in zip(parts[1::2], parts[2::2])]


def questions(slug, text, free):
    """Extract questions at build time. No support content depends on JavaScript."""
    intro = match(r'<p\b[^>]*>.*?</p>', text)
    rows = []
    if slug == 'countdrop':
        advice = '<p>' + match(r'<span data-i="support.contactText">.*?</span>', text) + '</p>'
        for card in re.findall(r'<section class="utility-card[^"]*">(.*?)</section>', text, re.S):
            _, items = split_sections(card, 'h2')
            for title, answer in items:
                if '<h3' in answer:
                    _, nested = split_sections(answer, 'h3')
                    for question, body in nested:
                        rows.append((question, f'<span class="sr">{title} </span>' + body))
                else:
                    rows.append((title, answer))
    elif slug in ('lumipom', 'kintsugi'):
        advice = match(r'<p [^>]*data-t="contact_body"[^>]*>.*?</p>', text)
        for title, answer in re.findall(r'<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', text, re.S):
            if slug == 'lumipom':
                answer = match(r'<div class="answer">(.*?)</div>', answer, 1)
            rows.append((title, answer))
    else:
        if slug != 'kotobaia':
            rows.append((free, match(r'<p class="game-note">.*?</p>', text)))
        cards = re.findall(r'<section>(.*?)</section>', text, re.S)
        for card in cards[:-1]:
            _, items = split_sections(card, 'h2')
            rows.extend(items)
        advice = re.findall(r'<p\b[^>]*>.*?</p>', cards[-1], re.S)[-1]
    if not rows or not advice:
        raise ValueError('Incomplete FAQ or missing contact details')
    return intro, rows, advice


def policy(text):
    date = match(r'<(?:p|div) class="(?:updated|date)"[^>]*>.*?</(?:p|div)>', text)
    text = text.replace(date, '', 1)
    # Flatten only layout wrappers. Keep notes, lists and links outside the original sections.
    text = re.sub(r'<div class="updated lang-note"([^>]*)></div>', r'<p class="lang-note"\1></p>', text)
    text = re.sub(r'</?(?:div|article|section)\b[^>]*>', '', text)
    text = re.sub(r'(?:<p>)?<a class="(?:contact-email|email)"[^>]*>support@sunimori\.com</a>(?:</p>)?', '', text)
    before, parts = split_sections(text, 'h2')
    return date, before, parts


class HelpCenter:
    def __init__(self, dist, slug, name, store, game=False):
        self.slug, self.name, self.game, self.store = slug, name, game, store
        self.routes = ['support', 'privacy']
        if slug == 'kotobaia':
            self.routes += ['terms', 'website-privacy']
        self.prefix = '/assets/showcase/' if game else '/showcase/'
        self.sprite = read(SOURCE / 'symbols.svg')
        self.labels = json.loads(read(SOURCE / 'labels.json'))
        for lang, row in self.labels.items():
            if row.keys() != self.labels['en'].keys() or not all(row.values()):
                raise ValueError('Incomplete help translation: ' + lang)
        css = read(SOURCE / 'center.css').replace('/showcase/', self.prefix + 'fonts/')
        if slug == 'lumipom':
            css = re.sub(r'@font-face\{font-family:Instrument;[^}]*\}', '', css)
        labels = json.dumps(self.labels, ensure_ascii=False, separators=(',', ':'))
        js = read(SOURCE / 'center.js').replace('/* UI_LABELS */ {}', labels)
        self.assets = {}
        for filename, content in [('help.css', css), ('help.js', js)]:
            path = dist / self.prefix.strip('/') / filename
            path.write_bytes(content.encode('utf-8'))
            self.assets[filename] = self.prefix + filename + '?v=' + version(content)
        self.app_hash = version(read(dist / 'app.js')) if slug == 'kintsugi' else ''

    def render(self, doc, page, lang='en'):
        ui = self.labels[lang]
        is_support = page == 'support'
        home = f'/{lang}/' if self.game and lang != 'en' else '/'
        subject = self.name + ' ' + {'support':'Support', 'privacy':'Privacy', 'terms':'Terms',
                                    'website-privacy':'Website Privacy'}[page]
        mail = 'mailto:' + ADDRESS + '?subject=' + quote(subject)
        menu = match(r'<div class="locale"[^>]*>.*?</div>\s*</div>', doc)
        head = doc.split('<body', 1)[0]
        old_style = match(r'<link rel="stylesheet"[^>]*>', head)
        head = head.replace(old_style, f'<link rel="stylesheet" href="{self.assets["help.css"]}">')
        if self.app_hash:
            head = head.replace('src="/app.js"', f'src="/app.js?v={self.app_hash}"')
        head = head.replace('</head>', f'<script src="{self.assets["help.js"]}" defer></script>\n</head>')
        title_attr = ''.join(re.findall(r' data-title="[^"]*"', match(r'<body[^>]*>', doc)))
        main = match(r'<main\b.*?</h1>(.*?)</main>', doc, 1)
        main = re.sub(r' data-zh="[^"]*"', '', main)
        main = re.sub(r'mailto:[^"]+', mail, main)

        def label(key):
            value = escape(ui[key])
            if self.slug == 'lumipom' and key in ('support', 'privacy', 'contact'):
                return f'<span data-t="{key}_title">{value}</span>'
            return value if self.game else f'<span data-help="{key}">{value}</span>'

        def nav(key):
            current = ' aria-current="page"' if page == key else ''
            return f'<a href="{home}{key}/"{current}>{label(key)}</a>'

        def external(url, text):
            return f'<a href="{escape(url)}" target="_blank" rel="noopener">{text}{icon("out")}</a>'

        color = 'light' if self.slug in ('kotobaia', 'lumipom') else 'dark'
        cover_size = (1536, 1024) if self.slug == "kotobaia" else (1672, 941)
        art = f'<img class="cover" width="{cover_size[0]}" height="{cover_size[1]}" src="{self.prefix}cover.webp" alt="">'
        mascot = ''
        if self.slug == 'lumipom':
            for role, filename in [('egg', 'egg'), ('pet', 'pet-bobo'), ('bird', 'pet-xingpao')]:
                size = 384 if role == "pet" else 320
                art += f'<img class="{role}" width="{size}" height="{size}" alt="" src="/assets/{filename}.webp">'
            pet = 'rongdeng' if is_support else 'dingdang'
            mascot = f'<img class="pet-mark" width="320" height="320" src="/assets/pet-{pet}.webp" alt="">'
        mail_row = f'''<div class="email"><a dir="ltr" href="{mail}">{ADDRESS}</a>
<button class="copy" type="button" data-help-label="copy" aria-label="{ui['copy']}">{icon('copy')}</button>
<span role="status"></span></div>'''
        if is_support:
            intro, items, advice = questions(self.slug, main, label('free'))
            hero = f'''<h1>{label('hero')}</h1>
<div class="sr" id="hint">{intro}</div>
<label class="search">{icon('search')}<input id="query" type="search" autocomplete="off" aria-describedby="hint" data-help-label="search" aria-label="{ui['search']}" placeholder="{ui['search']}"><kbd>/</kbd></label>'''
            entries = '\n'.join(f'''<details{' open' if i == 0 else ''}><summary>{title}<i aria-hidden="true"></i></summary>
<div class="answer">{content}</div></details>''' for i, (title, content) in enumerate(items))
            content = f'''<div class="layout support">
<section class="questions">
<div class="sectionTitle"><h2>{label('faq')}</h2><a class="contactJump" href="#contact">{icon('mail')}{label('jump')}</a></div>
<div class="list">{entries}</div>
<p class="empty" role="status" hidden>{label('empty')}</p>
</section>
<aside id="contact">
<div class="postmark">{icon('mail')}</div>{mascot}
<h2>{label('contact')}</h2>{advice}
{mail_row}
<a class="send" href="{mail}">{label('send')}{icon('out')}</a>
</aside></div>'''
        else:
            date, before, parts = policy(main)
            hero = f'<h1>{label(page)}</h1><div class="date">{icon("clock")}{date}</div>'
            toc, chapters = [], []
            for i, (title, body) in enumerate(parts):
                title = f'<small dir="ltr">{i + 1:02}</small>{title}'
                toc.append(f'<a href="#part{i}">{title}</a>')
                chapters.append(f'<section id="part{i}"><h2>{title}</h2>{body}</section>')
            content = f'''<div class="layout policy">
<aside class="toc"><h2>{icon('index')}{label('toc')}{mascot}</h2><nav>{''.join(toc)}</nav></aside>
<article><div class="lead">{before}</div>
{chr(10).join(chapters)}
<div class="end" id="contact">{icon('mail')}{mail_row}</div>
</article></div>'''
        store_link = external(self.store, 'App Store') if self.store and self.store not in content else ''
        return f'''{head}
<body class="{color}" data-app="{self.slug}"{title_attr}>
<a class="skip" href="#main">{label('skip')}</a>
{self.sprite}
<header id="top" class="{'full' if is_support else 'compact'}">
<div class="canvas"><div class="art">{art}</div></div>
<div class="wrap bar">
<a class="brand" href="https://sunimori.com/" aria-label="Sunimori">{icon('logo-lockup')}</a>
<nav>{external(home, label('home'))}{nav('support')}{nav('privacy')}</nav>
<div class="controls">{menu}</div>
</div>
<div class="hero wrap">
<div class="identity"><img class="appIcon" width="256" height="256" src="{self.prefix}icon.webp" alt=""><b dir="ltr">{escape(self.name)}</b></div>
{hero}
</div></header>
<main class="wrap" id="main">{content}</main>
<footer class="wrap"><div dir="ltr">© 2026 Sunimori</div>
<nav>{''.join(nav(page_key) for page_key in self.routes)}{store_link}</nav>
<a href="#top" data-help-label="top" aria-label="{ui['top']}">{icon('up')}</a></footer>
</body></html>
'''


def build_documents(dist, slug, name):
    """Run after the localized source documents and homepage have been assembled."""
    store = re.search(r'href="(https://apps\.apple\.com/[^"]+)"', read(dist / 'index.html'))
    center = HelpCenter(dist, slug, name, store[1] if store else None)
    for route in center.routes:
        file = dist / route / 'index.html'
        file.write_bytes(center.render(read(file), route).encode('utf-8'))
