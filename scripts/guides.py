#!/usr/bin/env python3
"""Build source-backed English and Korean guides; text is escaped, never interpreted as HTML."""
import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

if __name__ == '__main__':
    sys.dont_write_bytecode = True

import dayline_landing

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'scripts' / 'guides'
SITE = 'https://zacolabs.github.io'
ESC = lambda text: html.escape(str(text), quote=True)
STUDIO = json.loads((ROOT / 'scripts/i18n/ko.json').read_text())
CSS = (ROOT / 'scripts/style.css').read_text().replace('$FONT', STUDIO['font'])
CSS += '\n' + (SOURCE / 'style.css').read_text()
LOGO = '/zacolabs-assets/logo-256.webp'


PRODUCTS = {
    'duire': ('DUIRE', '비공개 테스트를 요청하고 진행 상황과 업데이트 결과를 확인하는 방법을 알아보세요.'),
    'dayline': ('Dayline', '이동 기록을 시작하기 전에 저장 위치와 공유 범위를 확인하고, 하루의 경로를 읽는 방법을 알아보세요.'),
    '8billion': ('8 Billion', '첫 탄생부터 직업 선택, 새로운 세계를 여는 방법까지 게임 소개에서 궁금한 부분을 바로 찾아보세요.'),
}
ENGLISH = {
    'dayline': ('Dayline', SITE + '/dayline/en/', 'Explore automatic location history, route tracking and privacy on your phone.'),
    '8billion': ('8 Billion', SITE + '/8billion/?lang=en', 'Learn how choices, careers and different eras shape a simulated life.'),
    'duire': ('DUIRE', 'https://www.duire.kr/en', 'Plan a Google Play closed test, invite testers and prepare for production access.'),
}
EN_FONT = json.loads((ROOT / 'scripts/i18n/en.json').read_text())['font']
# Only previously published URLs need redirects. New guides have one URL.
LEGACY = {'automatic-location-history-checklist': 'dayline'}


def key(a):
    if a.get('language', 'ko') == 'en':
        for product, (_, url, _) in ENGLISH.items():
            if a['product']['url'] == url:
                return product
        raise ValueError('Unknown English product URL')
    assert a.get('language', 'ko') == 'ko', 'Unknown language'
    if a['product']['url'] == 'https://www.duire.kr/':
        return 'duire'
    product = a['product']['url'].removeprefix(SITE + '/').split('/')[0]
    assert product in ('dayline', '8billion') and a['product']['url'] == f'{SITE}/{product}/ko/', 'Unknown Korean product'
    return product


def route(product, lang='ko'):
    return f'/{product}/{lang}/guides/'


def permalink(a):
    return route(key(a), a.get('language', 'ko')) + a['slug'] + '/'


def product_info(a):
    product = key(a)
    return ENGLISH[product][0], f'/zacolabs-assets/{product}_icon-104.webp'


def tracker(product):
    if product == 'duire':
        return ''
    return f'<script src="/dayline/search-visit.js?v=4" data-product="{product}"></script>'


def product_page(product, title, desc, path, content, schema):
    lang = schema['inLanguage']
    en = lang == 'en'
    name = ENGLISH[product][0]
    home = ENGLISH[product][1] if en else f'/{product}/ko/'
    if product == 'duire' and not en:
        home = 'https://www.duire.kr/'
    index = route(product, lang)
    listing = path == index
    hub = f'/guides/{lang}/'
    back = hub if listing else index
    label = ('All guides' if listing else 'Guides') if en else ('전체 가이드' if listing else '가이드 목록')
    if product == 'dayline':
        theme, color, preview = 'dayline', '#ffffff', f'/dayline/assets/og-{lang}.png'
        base = (ROOT / 'scripts/dayline/landing/style.css').read_text().replace('{{FONT}}', EN_FONT if en else STUDIO['font'])
        base = f'<style>{base}</style>'
        brand, bar = name, 'site'
    elif product == '8billion':
        theme, color, preview = 'eight', '#0b1026', '/8billion/assets/og.webp'
        base = '<link rel="stylesheet" href="/8billion/assets/style.css">'
        brand, bar = '8 Billion<small>ANOTHER LIFE</small>', 'game'
    else:
        theme, color, preview = 'duire', '#ffffff', '/zacolabs-assets/og-image-1200x630.png'
        base, brand, bar = '', name, 'service'
    image = f'/zacolabs-assets/{product}_icon.png'
    data = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ESC(title)}</title><meta name="description" content="{ESC(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="{color}">
<meta property="og:type" content="{'website' if listing else 'article'}">
<meta property="og:site_name" content="{name}"><meta property="og:locale" content="{'en_US' if en else 'ko_KR'}">
<meta property="og:title" content="{ESC(title)}"><meta property="og:description" content="{ESC(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}{preview}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{image}"><link rel="apple-touch-icon" href="{image}">
{base}
<style>{(SOURCE / 'product.css').read_text()}</style>
<script type="application/ld+json">{data}</script>
</head><body class="{theme}">
<header class="{bar}"><div class="wrap guide-head header-inner">
<a class="brand" href="{home}"><img src="{image}" alt="" width="38" height="38"><span>{brand}</span></a>
<a class="guide-back" href="{back}">← {label}</a>
</div></header>
<main class="wrap{' reading' if not listing else ''}">{content}</main>
<footer class="guide-footer"><div class="wrap">
<a href="{home}">{name} {'overview' if en else '제품 소개'}</a><a href="{hub}">{'All guides' if en else '전체 가이드'}</a><a href="{'/' if en else '/ko/'}">Zaco Labs</a>
</div></footer>
{tracker(product)}
</body></html>
'''


def panel(url, label, title, summary):
    return f'''<a class="guide-panel" href="{ESC(url)}">
<span class="label">{ESC(label)}</span>
<strong class="row-title">{ESC(title)}<span class="arrow" aria-hidden="true">→</span></strong>
<span class="summary">{ESC(summary)}</span></a>'''


def collection(product, articles):
    name, desc = PRODUCTS[product]
    path = route(product)
    title = name + (' 사용 가이드' if product == 'dayline' else ' 게임 가이드')
    if product == 'dayline':
        art = '<div class="hero-art">' + dayline_landing.art('step-3', '', 800, 'fetchpriority="high"') + '</div>'
        topics = [
            ('#story', '하루가 선이 되기까지', '이동을 감지하고 경로를 기록하는 과정을 살펴보세요.'),
            ('google-timeline-alternative/', 'Google 타임라인과 비교하기', '두 서비스의 기록 방식과 저장 위치를 비교해 보세요.'),
            ('#features', '이동 기록 살펴보기', '지도와 타임라인에서 확인할 수 있는 정보를 알아보세요.'),
            ('#faq', '자주 묻는 질문', '기록과 공유에 관한 궁금증을 확인하세요.'),
        ]
    elif product == 'duire':
        title = 'DUIRE 사용 가이드'
        art = icon('/zacolabs-assets/duire_icon-104.webp')
        topics = []
    else:
        art = '<img src="/8billion/assets/hero.webp" alt="" width="1024" height="1024" fetchpriority="high">'
        topics = [
            ('#life', '첫 번째 삶은 어떻게 시작할까요?', '태어날 나라와 시대, 가족이 정해지는 과정을 살펴보세요.'),
            ('#paths', '다섯 가지 직업 이야기', '사업가부터 운동선수까지, 선택에 따라 달라지는 진로를 알아보세요.'),
            ('#worlds', '11개의 세계 열기', '한 생을 마친 뒤 만날 수 있는 시대를 살펴보세요.'),
            ('#faq', '시작하기 전에', '계정과 무료 이용에 관한 질문을 확인하세요.'),
        ]
    intro = f'''<div class="guide-hero"><div><p class="eyebrow">{'자동 이동 기록' if product == 'dayline' else ('비공개 테스트' if product == 'duire' else '인생 시뮬레이션')}</p>
<h1>{title}</h1><p class="intro-copy">{desc}</p></div>{art}</div>'''
    entries = [panel(permalink(a), a['published'], a['title'], a['description']) for a in articles]
    if entries:
        intro += '<section class="guide-group"><h2>가이드 읽기</h2><div class="guide-grid">' + '\n'.join(entries) + '</div></section>'
    links = [panel(f'/{product}/ko/{suffix}', f'{i:02}', heading, text)
             for i, (suffix, heading, text) in enumerate(topics, 1)]
    if product == 'duire':
        links = [panel('https://www.duire.kr/', 'DUIRE', '비공개 테스트 살펴보기', '테스트 진행 방법과 자주 묻는 질문을 확인하세요.')]
    intro += '<section class="guide-group"><h2>주제별 바로가기</h2><div class="guide-grid">' + '\n'.join(links) + '</div></section>'
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title,
              'url': SITE + path, 'inLanguage': 'ko', 'hasPart': [
                  {'@type': 'Article', 'url': SITE + permalink(a), 'name': a['title']} for a in articles]}
    return product_page(product, title, desc, path, intro, schema)


def redirect(a):
    target = permalink(a)
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ESC(a['title'])}</title><meta name="description" content="{ESC(a['description'])}">
<link rel="canonical" href="{SITE}{target}">
{tracker(key(a))}
<script>location.replace("{target}" + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0;url={target}">
</head><body><h1><a href="{target}">{ESC(a['title'])}</a></h1></body></html>
'''


def icon(src):
    return f'<img class="card-ico" src="{src}" alt="" width="52" height="52">'


def guide_card(a):
    name, image = product_info(a)
    return f'''<a class="card" href="{permalink(a)}">
    <div class="card-head">{icon(image)}
        <div class="card-name"><strong>{name}</strong><time class="kind" datetime="{a['published']}">{a['published']}</time></div>
        <span class="card-more">가이드 읽기 →</span>
    </div>
    <h2 class="card-title">{ESC(a['title'])}</h2>
    <p class="card-body">{ESC(a['description'])}</p>
</a>'''


def editions(path):
    base = json.loads(path.read_text())
    ko = base.pop('ko', None)
    if ko is None:
        return [base]
    assert base['language'] == 'en' and isinstance(ko, dict), 'English source and Korean edition required'
    assert set(ko) == {'title', 'description', 'answer', 'sections', 'product', 'sources'}, 'Korean edition fields'
    korean = dict(ko, language='ko', slug=base['slug'], published=base['published'], updated=base['updated'])
    assert key(base) == key(korean), 'Mismatched products'
    for edition, pattern in [(base, '[a-zA-Z]'), (korean, '[가-힣]')]:
        for field in ('title', 'answer', 'description'):
            assert re.search(pattern, edition[field]), 'Missing localized ' + field
        for section in edition['sections']:
            assert re.search(pattern, section['heading']) and all(re.search(pattern, t) for t in section['paragraphs']), 'Missing localized section'
        edition['_paired'] = True
    return [base, korean]


def load():
    articles = []
    for path in sorted(SOURCE.glob('*.json')):
        for a in editions(path):
            assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', a['slug']), path
            assert path.stem == a['slug'], path
            key(a)
            assert 5 <= len(a['title']) <= (90 if a.get('language') == 'en' else 60), 'Title length'
            assert 30 <= len(a['description']) <= 160, 'Description length'
            assert len(a['answer']) >= 70 and len(a['sections']) >= 4, 'Insufficient useful content'
            assert dt.date.fromisoformat(a['published']) <= dt.date.today(), 'Future publication date'
            assert dt.date.fromisoformat(a['updated']) >= dt.date.fromisoformat(a['published']), 'Dates'
            assert len(a['sources']) >= 2, 'Need source evidence'
            for source in a['sources']:
                assert source['url'].startswith('https://') and source['supports'] and source['title'], 'Source'
                assert dt.date.fromisoformat(source['checked']) <= dt.date.today(), 'Source date'
            for section in a['sections']:
                assert section['heading'] and section['paragraphs'], 'Section content'
            articles.append(a)
    assert len({permalink(a) for a in articles}) == len(articles), 'Duplicate slugs'
    return articles

def shell(title, description, canonical, body, schema):
    lang = schema['inLanguage']
    en = lang == 'en'
    home, label, menu = ('/', 'Zaco Labs home', 'Navigation') if en else ('/ko/', 'Zaco Labs 홈', '주 메뉴')
    style = CSS.replace(STUDIO['font'], EN_FONT) if en else CSS
    data = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ESC(title)}</title><meta name="description" content="{ESC(description)}">
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:title" content="{ESC(title)}"><meta property="og:description" content="{ESC(description)}"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/zacolabs-assets/og-image-1200x630.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0a"><link rel="apple-touch-icon" href="/zacolabs-assets/logo-180.png">
<link rel="icon" href="/zacolabs-assets/logo-180.png"><style>{style}</style>
<script type="application/ld+json">{data}</script></head>
<body>
<div class="glow" aria-hidden="true"></div>
<nav class="top" aria-label="{menu}"><a class="back" href="{home}"><span aria-hidden="true">←</span>{label}</a></nav>
<main class="guide-index">{body}</main>
<footer>
    <div class="row"><a href="mailto:zaco.labs@gmail.com">zaco.labs@gmail.com</a> · <a href="{home}">{label}</a></div>
    <div class="row">© <span id="year"></span> Zaco Labs. {ESC(STUDIO['rights'])}</div>
</footer>
<script>document.getElementById('year').textContent = new Date().getFullYear();</script>
</body></html>
'''

def article(a):
    url = SITE + permalink(a)
    lang = a.get('language', 'ko')
    en = lang == 'en'
    checked, published, edited = ('Checked', 'Published', 'Updated') if en else ('확인', '게시', '수정')
    credit = 'Zaco Labs' if en else 'Zaco Labs 편집'
    refs = 'Sources and scope' if en else '출처와 확인 범위'
    disclosure = ('Zaco Labs publishes this guide about its own product. Features can vary by device and version.'
                  if en else '이 글은 Zaco Labs가 자사 제품 안내를 바탕으로 작성했습니다. 독립적인 성능 비교나 모든 기기의 동작을 검증한 결과는 아닙니다.')
    sections = ''.join(f"<section><h2>{ESC(s['heading'])}</h2>" + ''.join(f'<p>{ESC(p)}</p>' for p in s['paragraphs']) + ('<ul class="guide-panel checklist">' + ''.join(f'<li>{ESC(v)}</li>' for v in s.get('checklist', [])) + '</ul>' if s.get('checklist') else '') + '</section>' for s in a['sections'])
    sources = ''.join(f'<li><a href="{ESC(s["url"])}">{ESC(s["title"])}</a> — {ESC(s["supports"])} ({checked}: {s["checked"]})</li>' for s in a['sources'])
    cta = a['product']
    product = key(a)
    name, image = product_info(a)
    updated = f" · {edited} <time>{a['updated']}</time>" if a['updated'] != a['published'] else ''
    body = f'''<article>
<a class="guide-back" href="{route(product, lang)}">{name} {'guides' if en else '가이드'}</a>
<h1>{ESC(a['title'])}</h1>
<div class="meta">{credit} · {published} <time>{a['published']}</time>{updated}</div>
<p class="guide-panel answer">{ESC(a['answer'])}</p>
{sections}
<a class="guide-panel product-link" href="{ESC(cta['url'])}">
    {icon(image)}<span>{ESC(cta['label'])}</span><span class="arrow" aria-hidden="true">→</span>
</a>
<section class="refs"><h2>{refs}</h2><p>{disclosure}</p><ul>{sources}</ul></section>
<a class="guide-back" href="{route(product, lang)}">← {name} {'guides' if en else '가이드 목록'}</a>
</article>'''
    schema = {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'description': a['description'], 'datePublished': a['published'], 'dateModified': a['updated'], 'mainEntityOfPage': url, 'inLanguage': lang, 'author': {'@type': 'Organization', 'name': 'Zaco Labs', 'url': SITE + ('/' if en else '/ko/')}, 'publisher': {'@type': 'Organization', 'name': 'Zaco Labs', 'url': SITE}, 'citation': [s['url'] for s in a['sources']]}
    alternates = ''
    if a.get('_paired'):
        urls = {code: route(product, code) + a['slug'] + '/' for code in ('en', 'ko')}
        alternates = ''.join(f'<link rel="alternate" hreflang="{code}" href="{SITE}{target}">' for code, target in urls.items())
        other, label = ('ko','한국어') if en else ('en','English')
        switch = f'<a class="guide-back" lang="{other}" hreflang="{other}" href="{urls[other]}">{label}</a>'
        body = body.replace('<h1>', ' · ' + switch + '<h1>', 1)
    page = product_page(product, a['title'], a['description'], permalink(a), body, schema)
    return page.replace('</head>', alternates + '</head>', 1)


def english_pages(articles):
    out, cards = {}, []
    for product, (name, home, desc) in ENGLISH.items():
        entries = [a for a in articles if key(a) == product]
        index = route(product, 'en')
        title = name + ' guides'
        if entries:
            links = '\n'.join(panel(permalink(a), a['published'], a['title'], a['description']) for a in entries)
            body = f'''<div class="guide-hero"><div><h1>{title}</h1><p class="intro-copy">{desc}</p></div>
{icon(f'/zacolabs-assets/{product}_icon-104.webp')}</div>
<section class="guide-group"><h2>Latest guides</h2><div class="guide-grid">{links}</div></section>'''
            schema = {'@context':'https://schema.org', '@type':'CollectionPage', 'name':title,
                      'url':SITE + index, 'inLanguage':'en', 'hasPart':[
                          {'@type':'Article', 'name':a['title'], 'url':SITE + permalink(a)} for a in entries]}
            out[index[1:] + 'index.html'] = product_page(product, title, desc, index, body, schema)
        target = index if entries else home
        action = 'View guides' if entries else 'Product overview'
        cards.append(f'''<a class="card" href="{target}"><div class="card-head">{icon(f'/zacolabs-assets/{product}_icon-104.webp')}
<h2 class="card-name">{name}</h2></div><p class="card-body">{desc}</p>
<span class="card-title">{action} →</span></a>''')
    title = 'Zaco Labs Guides'
    desc = 'Explore Dayline location history, life choices in 8 Billion and Google Play closed testing with DUIRE.'
    url = SITE + '/guides/en/'
    body = f'''<a class="mark" href="/" aria-label="Zaco Labs home"><img src="{LOGO}" alt="" width="128" height="128"></a>
<h1 class="wordmark">{title}</h1>
<p class="tagline">Find product information and practical guides.</p>
<nav class="guide-links"><a class="back" lang="ko" href="/guides/ko/">한국어 가이드 →</a></nav>
<div class="cards">{''.join(cards)}</div>'''
    schema = {'@context':'https://schema.org', '@type':'CollectionPage', 'name':title, 'url':url, 'inLanguage':'en'}
    out['guides/en/index.html'] = shell(title, desc, url, body, schema)
    return out


def outputs():
    articles = sorted(load(), key=lambda a: (a['published'], a['slug']), reverse=True)
    english = [a for a in articles if a.get('language') == 'en']
    out = english_pages(english)
    korean = [a for a in articles if a.get('language','ko') == 'ko']
    products = [p for p in PRODUCTS if p != 'duire' or any(key(a) == p for a in korean)]
    for product in products:
        subset = [a for a in korean if key(a) == product]
        out[route(product).lstrip('/') + 'index.html'] = collection(product, subset)
    for a in articles:
        out[permalink(a).lstrip('/') + 'index.html'] = article(a)
        if a['slug'] in LEGACY and a.get('language','ko') == 'ko':
            assert key(a) == LEGACY[a['slug']]
            out[f"guides/ko/{a['slug']}/index.html"] = redirect(a)
    hubs = ''.join(f'<a class="back" href="{route(k)}">{name} 가이드 →</a>'
                   for k, (name, _) in PRODUCTS.items() if k in products)
    title = 'Zaco Labs 사용 가이드 — 앱 선택과 활용 방법'
    desc = 'Dayline의 이동 기록과 8 Billion의 게임 진행 방법을 제품별 가이드에서 확인하세요.'
    if 'duire' in products:
        desc = 'Dayline, 8 Billion, DUIRE 사용법과 자주 묻는 질문을 제품별로 살펴보세요.'
    cards = '\n'.join(guide_card(a) for a in korean)
    body = f'''<a class="mark" href="/ko/" aria-label="Zaco Labs 홈"><img src="{LOGO}" alt="" width="128" height="128"></a>
<h1 class="wordmark">Zaco Labs 사용 가이드</h1>
<p class="tagline">앱을 선택하기 전에 확인할 것과 일상에서 활용하는 방법을 정리합니다.</p>
<nav class="guide-links" aria-label="제품별 가이드">{hubs}<a class="back" href="/guides/en/" lang="en">English →</a></nav>
<div class="cards">{cards}</div>'''
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': SITE + '/guides/ko/', 'inLanguage': 'ko'}
    out['guides/ko/index.html'] = shell(title, desc, SITE + '/guides/ko/', body, schema)
    return out

def sitemap_urls(product=None):
    articles = [a for a in load() if not product or key(a) == product]
    urls = ([SITE + route(product)] if product else
            [SITE + '/guides/ko/'] + [SITE + route(k) for k in PRODUCTS if k != 'duire' or any(key(a)==k and a.get('language','ko')=='ko' for a in articles)])
    if not product:
        urls.append(SITE + '/guides/en/')
    urls.extend(sorted({SITE + route(key(a), 'en') for a in articles if a.get('language') == 'en'}))
    rows = [f'  <url><loc>{url}</loc></url>' for url in urls]
    rows += [f"  <url><loc>{SITE}{permalink(a)}</loc><lastmod>{a['updated']}</lastmod></url>" for a in articles]
    return '\n'.join(rows)


def build(check=False):
    out = outputs()
    for rel, text in out.items():
        path = ROOT / rel
        if check: assert path.is_file() and path.read_text() == text, f'Generated file stale: {rel}'
        else: path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)
    return len(out)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true')
    print(f'guides: {build(p.parse_args().check)} pages verified/built')
