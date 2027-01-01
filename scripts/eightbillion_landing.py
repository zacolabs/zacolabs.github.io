#!/usr/bin/env python3
"""8 Billion marketing pages. Copy: 8billion/<language>.json; design: 8billion/style.css.

Product and art sources: onelife/store/{play,app-store}/listing.md,
app/lib/app/palette.dart, app/assets/branding, tools/branding/rendered_figures.
The generated pages need no build step or network dependency in the browser.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / '8billion'
SITE = 'https://zacolabs.github.io'
LANGS = ('ko', 'en', 'ja', 'ru', 'es')
LANG_NAMES = dict(zip(LANGS, ('한국어', 'English', '日本語', 'Русский', 'Español')))
LANG_TAGS = dict(zip(LANGS, ('ko', 'en', 'ja', 'ru', 'es')))
LOCALES = dict(zip(LANGS, ('ko_KR', 'en_US', 'ja_JP', 'ru_RU', 'es_ES')))
# 2026-12 에 언어를 한국어 · 영어 · 일본어 · 러시아어 · 스페인어로 바꿨다. 빠진 언어의 옛 주소는
# 이미 공유된 링크가 끊기지 않게 영어 랜딩으로 넘기는 짧은 페이지로 남긴다(검색엔진에는 감춘다).
RETIRED = ('zh-hans', 'zh-hant')


def landing_path(code):
    return f'/8billion/{code + "/" if code in LANGS and code != "en" else ""}'


def load(code):
    return json.loads((SOURCE / f'{code}.json').read_text())


def e(value):
    return html.escape(str(value), quote=True)


def section_copy(t, key):
    kicker, title, body = t[key]
    return f'<div class="section-copy"><p class="kicker">{e(kicker)}</p><h2>{title}</h2><p>{e(body)}</p></div>'


def person(name, cls=''):
    return f'<img class="person {cls}" src="/8billion/assets/people/{name}.png" alt="" width="96" height="144" loading="lazy">'


# 스토어 주소. 회사 소개 카드(build.py)도 이 값을 쓴다. 넣은 스토어의 버튼만 나오고, 둘 다 없으면 "출시 예정"이 나온다.
# App Store 는 번들 ID(com.zacolabs.1in8Billion)로 주소를 만들 수 없어 App Store Connect 의 Apple ID(숫자)를 둔다.
PLAY = 'https://play.google.com/store/apps/details?id=com.zacolabs.onein8Billion'
APPLE_ID = None
APPLE = f'https://apps.apple.com/app/id{APPLE_ID}' if APPLE_ID else None
PLAY_PATH = "M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594zM1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924zm12.208 10.065l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.041 10.973zm0 2.067l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"
APPLE_PATH = "M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"


def release(t):
    stores = [(name, link, path) for name, link, path in (('Google Play', PLAY, PLAY_PATH), ('App Store', APPLE, APPLE_PATH)) if link]
    if not stores:
        return f'<div class="release"><span class="badge">{e(t["soon"])}</span><span class="platforms">{e(t["platforms"])}</span></div>'
    buttons = ''.join(
        f'<a class="badge store" href="{link}" target="_blank" rel="noopener">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{path}"/></svg>{name}</a>'
        for name, link, path in stores)
    if not APPLE:  # App Store 주소가 아직 없으면 링크 없는 "출시 예정" 버튼 자리를 둔다
        buttons += (f'<span class="badge store soon"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{APPLE_PATH}"/></svg>'
                    f'App Store<small>{e(t["soon"])}</small></span>')
    note = t['available'] if APPLE else t['availableAndroid']
    return f'<div class="release">{buttons}<span class="platforms">{e(note)}</span></div>'


def faq_items(t):
    """FAQ 문답. 받는 곳의 답은 App Store 주소가 있는지에 따라 고른다(faqStore: 질문, Android 만, 둘 다)."""
    q, android_only, both = t['faqStore']
    store = [(q, both if APPLE else android_only)] if PLAY or APPLE else []
    return [t['faqs'][0], *store, *t['faqs'][1:], t['faqLang']]


def release_notes(t):
    entries = []
    for index, (version, (title, *changes)) in enumerate(t['notes'].items()):
        items = ''.join(f'<li>{e(change)}</li>' for change in changes)
        opened = ' open' if index == 0 else ''
        entries.append(
            f'<details{opened}><summary><span class="pixel">v{e(version)}</span>'
            f'<strong>{e(title)}</strong></summary><ul>{items}</ul></details>')
    return ''.join(entries)


def page(code):
    t = load(code)
    canonical = SITE + landing_path(code)
    company = f'/{code}/' if code != 'en' else '/'
    language_links = ''.join(
        f'<a href="{landing_path(lang)}" data-lang="{lang}" lang="{LANG_TAGS[lang]}" hreflang="{LANG_TAGS[lang]}"'
        + (' aria-current="page"' if lang == code else '') + f'>{LANG_NAMES[lang]}</a>'
        for lang in LANGS)
    locale_alternates = ''.join(
        f'<meta property="og:locale:alternate" content="{LOCALES[lang]}">'
        for lang in LANGS if lang != code)
    rows = ''.join(f'<dt>{e(label)}</dt><dd>{e(value)}</dd>' for label, value in t['birthRows'])
    timeline = ''.join(f'<li><span class="age">{e(age)}</span>{e(text)}</li>' for age, text in t['timeline'])
    stats = ''.join(f'<div class="stat"><span>{e(label)}</span><div class="meter" aria-hidden="true"><span style="width:{value}%"></span></div></div>' for label, value in zip(t['stats'], (72, 58, 81, 64)))
    worlds = []
    for year in (1950, 1975, 2000, 2026, 2050, 2075, 2100, 2125, 2150, 2175, 2200):
        label = t['worldLabels'][1 if year == 2026 else 0 if year < 2026 else 2 if year <= 2100 else 3]
        worlds.append(f'<div class="world{" start" if year == 2026 else ""}"><span class="year">{year}</span><small>{e(label)}</small></div>')
    faqs = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq_items(t))
    paths = ''.join(f'<div class="path"><span class="path-no">{i:02d}</span><h3>{e(name)}</h3><p>{e(desc)}</p></div>'
                    for i, (name, desc) in enumerate(t['pathItems'], 1))
    health = ''.join(f'<li><span class="age">{e(age)}</span>{e(text)}</li>' for age, text in t['healthTimeline'])
    highlights = ''.join(f'<div><dt>{e(year)}</dt><dd>{e(text)}</dd></div>' for year, text in t['worldHighlights'])
    alternates = ''.join(f'<link rel="alternate" hreflang="{LANG_TAGS[lang]}" href="{SITE}{landing_path(lang)}">' for lang in LANGS)
    graph = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'WebPage', '@id': canonical + '#webpage', 'url': canonical,
             'name': t['title'], 'description': t['description'], 'inLanguage': LANG_TAGS[code],
             'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/8billion/#app'}},
            {'@type': 'VideoGame', '@id': SITE + '/8billion/#app', 'name': '8 Billion: Another Life',
             'url': SITE + '/8billion/', 'description': t['description'], 'genre': 'Life simulation',
             'gamePlatform': ['iOS', 'Android'], 'inLanguage': list(LANG_TAGS.values()),
             'applicationCategory': 'GameApplication', 'operatingSystem': 'Android, iOS',
             'image': SITE + '/zacolabs-assets/8billion_icon.png', 'isAccessibleForFree': True,
             # 무료로 시작하고, 광고를 보거나 프리미엄을 한 번 사서 세계를 연다 (FAQ 와 같다)
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
             'sameAs': [link for link in (PLAY, APPLE) if link],
             'publisher': {'@id': SITE + '/#organization'}, 'author': {'@id': SITE + '/#organization'}},
            # @id 는 한 페이지 안에서만 풀리므로, Dayline 랜딩처럼 조직 · 사이트 노드를 함께 싣는다
            {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Zaco Labs', 'url': SITE + '/',
             'logo': {'@type': 'ImageObject', 'url': SITE + '/zacolabs-assets/logo.png'}, 'email': 'zaco.labs@gmail.com'},
            {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Zaco Labs',
             'publisher': {'@id': SITE + '/#organization'}},
            {'@type': 'FAQPage', 'inLanguage': LANG_TAGS[code], 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in faq_items(t)]},
        ]}
    return f'''<!doctype html>
<html lang="{LANG_TAGS[code]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="/dayline/search-visit.js?v=2" data-product="8billion"></script>
<script src="/8billion/assets/language.js"></script>
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['description'])}">
<meta name="theme-color" content="#0b1026">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
{alternates}<link rel="alternate" hreflang="x-default" href="{SITE}/8billion/">
<link rel="icon" href="/zacolabs-assets/8billion_icon.png">
<link rel="stylesheet" href="/8billion/assets/style.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="8 Billion: Another Life">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['description'])}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{LOCALES[code]}">
{locale_alternates}
<meta property="og:image" content="{SITE}/8billion/assets/og.webp">
<meta property="og:image:width" content="1024"><meta property="og:image:height" content="500">
<meta property="og:image:alt" content="8 Billion: Another Life — One life among eight billion">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False).replace('<', '&lt;')}</script>
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
<header><div class="wrap header-inner">
<a class="brand" href="{landing_path(code)}"><img src="/zacolabs-assets/8billion_icon.png" alt="" width="38" height="38"><span>8 Billion<small>ANOTHER LIFE</small></span></a>
<nav aria-label="{e(t['navLabel'])}"><a href="#life">{e(t['nav'][0])}</a><a href="#worlds">{e(t['nav'][1])}</a><a href="#faq">{e(t['nav'][2])}</a></nav>
<details class="languages"><summary>{LANG_NAMES[code]} <span aria-hidden="true">⌄</span></summary><div class="language-menu"><a href="/8billion/" data-lang="system">{e(t['systemLanguage'])}</a>{language_links}</div></details>
</div></header>
<main id="main">
<section class="wrap hero">
<div><p class="eyebrow">{e(t['eyebrow'])}</p><h1>{t['headline']}</h1><p class="intro">{t['intro']}</p>{release(t)}<a class="explore" href="#life">{e(t['explore'])}</a> <a class="explore notes-link" href="#release-notes">{e(t['notesTitle'])} ↓</a>{' <a class="explore notes-link" href="/8billion/ko/guides/">게임 가이드 →</a>' if code == 'ko' else ''}</div>
<figure class="hero-art"><img src="/8billion/assets/hero.webp" width="1024" height="1024" alt="{e(t['heroAlt'])}" fetchpriority="high"><figcaption>{e(t['caption'])}</figcaption></figure>
</section>
<section class="section" id="life"><div class="wrap split">
{section_copy(t, 'birth')}
<div><div class="panel"><p class="panel-label pixel">One in 8 Billion</p><div class="birth-content">{person('baby-female-0', 'baby')}<dl>{rows}</dl></div><p class="birth-question">{e(t['birthQuestion'])}</p></div><p class="sample">{e(t['sample'])}</p></div>
</div></section>
<section class="section moments"><div class="wrap split"><ol class="timeline">{timeline}</ol>{section_copy(t, 'moments')}</div></section>
<section class="section"><div class="wrap"><div class="split">
{section_copy(t, 'choice')}
<div><div class="choice-scene" aria-hidden="true">{person('adult-female-1')}{person('adult-male-0')}{person('elder-female-0')}</div><div class="panel"><p class="panel-label pixel">{e(t['choiceAge'])}</p><p class="choice-prompt">{e(t['choicePrompt'])}</p><div class="option">{e(t['choiceOptions'][0])}</div><div class="option">{e(t['choiceOptions'][1])}</div></div><p class="choice-note">{e(t['choiceNote'])}</p></div>
</div><div class="stats"><div><h3>{e(t['statsTitle'])}</h3><p>{e(t['statsBody'])}</p></div><div>{stats}</div></div></div></section>
<section class="section paths" id="paths"><div class="wrap"><div class="world-heading"><div><p class="kicker">{e(t['paths'][0])}</p><h2>{t['paths'][1]}</h2></div><p>{e(t['paths'][2])}</p></div><div class="path-grid">{paths}</div><p class="world-note">{e(t['pathNote'])}</p></div></section>
<section class="section moments"><div class="wrap split"><div><div class="panel"><p class="panel-label pixel">{e(t['healthLabel'])}</p><ol class="timeline">{health}</ol></div><p class="sample">{e(t['sample'])}</p></div>{section_copy(t, 'health')}</div></section>
<section class="section worlds" id="worlds"><div class="wrap"><div class="world-heading"><div><p class="kicker">{e(t['worlds'][0])}</p><h2>{t['worlds'][1]}</h2></div><p>{e(t['worlds'][2])}</p></div><div class="world-grid">{''.join(worlds)}</div><dl class="world-highlights">{highlights}</dl><p class="world-note">{e(t['worldNote'])}</p></div></section>
<section class="section"><div class="wrap split">{section_copy(t, 'archive')}<div class="archive-art" aria-hidden="true">{person('baby-female-0')}{person('child-female-0')}{person('adult-female-1')}{person('elder-female-0')}</div></div></section>
<section class="section" id="release-notes"><div class="wrap faq-wrap notes">
<h2>{e(t['notesTitle'])}</h2>{release_notes(t)}
</div></section>
{'<section class="section" id="guides"><div class="wrap panel"><h2>8 Billion 게임 가이드</h2><p class="intro">첫 탄생부터 직업 선택, 11개의 세계까지 궁금한 주제를 찾아보세요.</p><a class="explore notes-link" href="/8billion/ko/guides/">게임 가이드 보기 →</a></div></section>' if code == 'ko' else ''}<section class="section" id="faq"><div class="wrap"><div class="faq-wrap"><h2>{e(t['faqTitle'])}</h2>{faqs}</div></div></section>
<section class="wrap closing">{person('adult-male-0')}<h2 class="closing-title">{t['closing']}</h2><p>{e(t['closingBody'])}</p>{release(t)}</section>
</main>
<footer><div class="wrap footer-inner"><span>© 2026 Zaco Labs</span><div class="footer-links"><a href="/8billion/privacy.html">{e(t['privacy'])}</a><a href="mailto:zaco.labs@gmail.com">{e(t['contact'])}</a><a href="{company}">{e(t['company'])}</a></div></div></footer>
</body>
</html>
'''


def retired_page():
    target = SITE + '/8billion/'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>8 Billion: Another Life</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url=/8billion/">
<script>location.replace('/8billion/' + location.search + location.hash)</script>
</head>
<body><p><a href="/8billion/">8 Billion: Another Life</a></p></body>
</html>
'''


def sitemap_urls(today):
    links = ''.join(f'<xhtml:link rel="alternate" hreflang="{LANG_TAGS[code]}" href="{SITE}{landing_path(code)}" />' for code in LANGS)
    links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/8billion/" />'
    return '\n'.join(f'<url><loc>{SITE}{landing_path(code)}</loc><lastmod>{today}</lastmod>{links}</url>' for code in LANGS)


def build():
    reference = load('en')
    for code in LANGS:
        t = load(code)
        if list(t['notes']) != list(reference['notes']):
            raise ValueError(f'{code}: release versions do not match English')
        if set(t) != set(reference):
            raise ValueError(f'{code}: translation keys do not match English')
        path = ROOT / landing_path(code).lstrip('/') / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page(code), encoding='utf-8')
    for code in RETIRED:
        path = ROOT / f'8billion/{code}/index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(retired_page(), encoding='utf-8')
    (ROOT / '8billion/assets/style.css').write_text((SOURCE / 'style.css').read_text(), encoding='utf-8')
    (ROOT / '8billion/assets/language.js').write_text((SOURCE / 'language.js').read_text(), encoding='utf-8')
    return len(LANGS)


if __name__ == '__main__':
    print(f'built {build()} 8 Billion landing pages')
