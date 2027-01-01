#!/usr/bin/env python3
"""Build source-backed Korean guides; text is escaped, never interpreted as HTML."""
import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'scripts' / 'guides'
SITE = 'https://zacolabs.github.io'
ESC = lambda text: html.escape(str(text), quote=True)
STUDIO = json.loads((ROOT / 'scripts/i18n/ko.json').read_text())
CSS = (ROOT / 'scripts/style.css').read_text().replace('$FONT', STUDIO['font'])
CSS += '\n' + (SOURCE / 'style.css').read_text()
LOGO = '/zacolabs-assets/logo-256.webp'


def product_info(a):
    path = a['product']['url'].removeprefix(SITE + '/').split('/')[0]
    return {
        'dayline': ('Dayline', '/zacolabs-assets/dayline_icon-104.webp'),
        '8billion': ('8 Billion', '/zacolabs-assets/8billion_icon-104.webp'),
    }.get(path, ('Zaco Labs', LOGO))


def icon(src):
    return f'<img class="card-ico" src="{src}" alt="" width="52" height="52">'


def guide_card(a):
    name, image = product_info(a)
    return f'''<a class="card" href="/guides/ko/{a['slug']}/">
    <div class="card-head">{icon(image)}
        <div class="card-name"><strong>{name}</strong><time class="kind" datetime="{a['published']}">{a['published']}</time></div>
        <span class="card-more">가이드 읽기 →</span>
    </div>
    <h2 class="card-title">{ESC(a['title'])}</h2>
    <p class="card-body">{ESC(a['description'])}</p>
</a>'''


def load():
    articles = []
    for path in sorted(SOURCE.glob('*.json')):
        a = json.loads(path.read_text())
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', a['slug']), path
        assert path.stem == a['slug'], path
        assert 5 <= len(a['title']) <= 60, 'Title length'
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
    assert len({a['slug'] for a in articles}) == len(articles), 'Duplicate slugs'
    return articles

def shell(title, description, canonical, body, schema):
    data = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    listing = schema['@type'] == 'CollectionPage'
    back, label = ('/ko/', 'Zaco Labs 홈') if listing else ('/guides/ko/', '사용 가이드')
    layout = 'guide-index' if listing else 'reader'
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ESC(title)}</title><meta name="description" content="{ESC(description)}">
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:title" content="{ESC(title)}"><meta property="og:description" content="{ESC(description)}"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/zacolabs-assets/og-image-1200x630.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0a"><link rel="apple-touch-icon" href="/zacolabs-assets/logo-180.png">
<link rel="icon" href="/zacolabs-assets/logo-180.png"><style>{CSS}</style>
<script type="application/ld+json">{data}</script></head>
<body>
<div class="glow" aria-hidden="true"></div>
<nav class="top" aria-label="주 메뉴"><a class="back" href="{back}"><span aria-hidden="true">←</span>{label}</a></nav>
<main class="{layout}">{body}</main>
<footer>
    <div class="row"><a href="mailto:zaco.labs@gmail.com">zaco.labs@gmail.com</a> · <a href="/ko/">Zaco Labs 홈</a></div>
    <div class="row">© <span id="year"></span> Zaco Labs. {ESC(STUDIO['rights'])}</div>
</footer>
<script>document.getElementById('year').textContent = new Date().getFullYear();</script>
</body></html>
'''

def article(a):
    url = f"{SITE}/guides/ko/{a['slug']}/"
    sections = ''.join(f"<section><h2>{ESC(s['heading'])}</h2>" + ''.join(f'<p>{ESC(p)}</p>' for p in s['paragraphs']) + ('<ul class="card checklist">' + ''.join(f'<li>{ESC(v)}</li>' for v in s.get('checklist', [])) + '</ul>' if s.get('checklist') else '') + '</section>' for s in a['sections'])
    sources = ''.join(f'<li><a href="{ESC(s["url"])}">{ESC(s["title"])}</a> — {ESC(s["supports"])} (확인: {s["checked"]})</li>' for s in a['sources'])
    cta = a['product']
    assert cta['url'].startswith(SITE + '/'), 'CTA outside site'
    name, image = product_info(a)
    body = f'''<article>
<header>{icon(image)}<strong>{name}</strong>
<h1 class="wordmark">{ESC(a['title'])}</h1>
<div class="meta">Zaco Labs 편집 · 게시 {a['published']} · 수정 {a['updated']}</div>
<div class="divider"></div></header>
<p class="answer">{ESC(a['answer'])}</p>
{sections}
<a class="card product-link" href="{ESC(cta['url'])}">
    <span class="card-head">{icon(image)}<span class="card-name">{ESC(cta['label'])}</span></span>
</a>
<section class="sources"><h2>출처와 확인 범위</h2><p>이 글은 Zaco Labs가 자사 제품 안내를 바탕으로 작성했습니다. 독립적인 성능 비교나 모든 기기의 동작을 검증한 결과는 아닙니다.</p><ul>{sources}</ul></section>
<a class="back" href="/guides/ko/">← 사용 가이드 목록</a>
</article>'''
    schema = {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'description': a['description'], 'datePublished': a['published'], 'dateModified': a['updated'], 'mainEntityOfPage': url, 'inLanguage': 'ko', 'author': {'@type': 'Organization', 'name': 'Zaco Labs', 'url': SITE + '/ko/'}, 'publisher': {'@type': 'Organization', 'name': 'Zaco Labs', 'url': SITE}, 'citation': [s['url'] for s in a['sources']]}
    if cta['url'].startswith(SITE + '/dayline/'):
        body += '\n<script src="/dayline/search-visit.js"></script>'
    elif cta['url'].startswith(SITE + '/8billion/'):
        body += '\n<script src="/dayline/search-visit.js?v=2" data-product="8billion"></script>'
    return shell(a['title'], a['description'], url, body, schema)

def outputs():
    articles = sorted(load(), key=lambda a: (a['published'], a['slug']), reverse=True)
    out = {}
    for a in articles: out[f"guides/ko/{a['slug']}/index.html"] = article(a)
    title = 'Zaco Labs 사용 가이드 — 앱 선택과 활용 방법'
    desc = '이동 기록, 미션 알람, 집중 타이머 등 Zaco Labs 앱을 선택하고 활용할 때 확인할 기능과 한계를 제품 안내 및 출처와 함께 정리합니다.'
    cards = '\n'.join(guide_card(a) for a in articles)
    body = f'''<a class="mark" href="/ko/" aria-label="Zaco Labs 홈"><img src="{LOGO}" alt="" width="128" height="128"></a>
<h1 class="wordmark">Zaco Labs 사용 가이드</h1>
<p class="tagline">앱을 선택하기 전에 확인할 것과 일상에서 활용하는 방법을 정리합니다.</p>
<div class="divider"></div>
<div class="cards">{cards}</div>'''
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': SITE + '/guides/ko/', 'inLanguage': 'ko'}
    out['guides/ko/index.html'] = shell(title, desc, SITE + '/guides/ko/', body, schema)
    return out

def sitemap_urls():
    articles = load()
    urls = [(SITE + '/guides/ko/', max(a['updated'] for a in articles))] if articles else []
    urls += [(f"{SITE}/guides/ko/{a['slug']}/", a['updated']) for a in articles]
    return '\n'.join(f'  <url><loc>{ESC(url)}</loc><lastmod>{date}</lastmod></url>' for url, date in urls)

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
