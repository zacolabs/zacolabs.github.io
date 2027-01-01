#!/usr/bin/env python3
"""Zaco Labs 회사 소개 페이지 생성기.

    python3 scripts/build.py

i18n/<code>.json 의 문구로 영어는 /index.html, 다른 언어는 /<code>/index.html 을 만들고
sitemap.xml 을 다시 쓴다. 문구는 JSON 에서, 모양은 style.css 에서만 고친다.
Dayline 의 약관 · 개인정보 처리방침 · 라이선스 페이지(/dayline/)도 같이 만든다 — dayline_legal.py.
Dayline 랜딩(/dayline/<언어>/)도 같이 만든다 — dayline_landing.py.
냥반장 랜딩(/catcaptain/)과 공유 링크 페이지(/catcaptain/open/)도 같이 만든다 — catcaptain_landing.py.
GitHub 저장소 페이지의 소개 README(README.md · README.<언어>.md)도 같이 만든다 — github_profile.py.
생성된 HTML 을 직접 고치면 다음 빌드에서 덮어써진다.

언어 목록 · 이름 · 로케일 · Waky 한 줄 소개(h1)는 waky-landing(scripts/landing/i18n)과 맞춘다.
"""
import datetime
import html
import json
import os

import catcaptain_landing
import dayline_landing
import dayline_legal
import dayline_timeline
import eightbillion_landing
import guides

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SITE = "https://zacolabs.github.io"
WAKY_LANDING = f"{SITE}/waky-landing/introduce"
# 공유 미리보기 그림. 모든 언어가 같이 쓴다. scripts/og-image.html 을 1200x630 으로 찍은 것.
OG_IMAGE = f"{SITE}/zacolabs-assets/og-image-1200x630.png"
OG_IMAGE_ALT = "Zaco Labs"

# 언어 순서 — hreflang·언어 메뉴·사이트맵이 모두 이 순서를 따른다. 영어는 주소 접두사 없이 맨 앞(/)에 둔다.
ORDER = ["ko", "en", "ja", "zh-hans", "zh-hant", "es", "fr", "de", "it", "pt",
         "nl", "da", "pl", "ru", "ar", "id", "vi", "fil"]
DEFAULT = "en"

# 고른 언어를 기억하는 localStorage 키. 맨 앞 주소(/)로 와도 이 언어로 옮긴다.
STORAGE_KEY = "zacolabs-lang"

# 처음 온 사람은 접속 지역의 언어로 보낸다. GitHub Pages 는 정적이라 IP 로 국가를 알 수 없으니,
# 기기의 시간대(IANA)로 지역을 가린다 — 네트워크 요청 없이 그리기 전에 옮길 수 있다.
# 여기 없는 시간대(미국 · 영국 · 인도 · 캐나다 · 스위스처럼 여러 언어를 쓰는 곳 포함)나 시간대를 모르면 영어.
TZ_LANG = {
    "ko": ["Asia/Seoul", "ROK"],
    "ja": ["Asia/Tokyo", "Japan"],
    "zh-hans": ["Asia/Shanghai", "Asia/Chongqing", "Asia/Chungking", "Asia/Harbin", "Asia/Urumqi", "Asia/Kashgar", "PRC"],
    "zh-hant": ["Asia/Taipei", "ROC", "Asia/Hong_Kong", "Hongkong", "Asia/Macau", "Asia/Macao"],
    "es": ["Europe/Madrid", "Atlantic/Canary", "Africa/Ceuta", "Africa/Malabo",
           "America/Mexico_City", "America/Cancun", "America/Merida", "America/Monterrey", "America/Matamoros",
           "America/Chihuahua", "America/Ciudad_Juarez", "America/Ojinaga", "America/Mazatlan", "America/Bahia_Banderas",
           "America/Hermosillo", "America/Tijuana", "America/Bogota", "America/Lima", "America/Santiago",
           "America/Punta_Arenas", "America/Buenos_Aires", "America/Caracas", "America/Guayaquil", "America/La_Paz",
           "America/Asuncion", "America/Montevideo", "America/Guatemala", "America/Tegucigalpa", "America/El_Salvador",
           "America/Managua", "America/Costa_Rica", "America/Panama", "America/Havana", "America/Santo_Domingo",
           "America/Puerto_Rico", "Pacific/Galapagos", "Pacific/Easter"],
    "fr": ["Europe/Paris", "Europe/Monaco", "Europe/Luxembourg", "America/Port-au-Prince", "America/Martinique",
           "America/Guadeloupe", "America/Cayenne", "Indian/Reunion", "Indian/Mayotte", "Pacific/Tahiti", "Pacific/Noumea",
           "Africa/Dakar", "Africa/Abidjan", "Africa/Bamako", "Africa/Ouagadougou", "Africa/Niamey", "Africa/Conakry",
           "Africa/Lome", "Africa/Porto-Novo", "Africa/Libreville", "Africa/Brazzaville", "Africa/Kinshasa",
           "Africa/Lubumbashi", "Africa/Douala", "Africa/Bangui", "Africa/Ndjamena", "Africa/Djibouti"],
    "de": ["Europe/Berlin", "Europe/Busingen", "Europe/Vienna", "Europe/Vaduz"],
    "it": ["Europe/Rome", "Europe/San_Marino", "Europe/Vatican"],
    "pt": ["America/Sao_Paulo", "America/Bahia", "America/Fortaleza", "America/Recife", "America/Belem",
           "America/Maceio", "America/Araguaina", "America/Manaus", "America/Cuiaba", "America/Campo_Grande",
           "America/Porto_Velho", "America/Boa_Vista", "America/Rio_Branco", "America/Eirunepe", "America/Santarem",
           "America/Noronha", "Europe/Lisbon", "Atlantic/Madeira", "Atlantic/Azores", "Africa/Luanda", "Africa/Maputo",
           "Atlantic/Cape_Verde", "Africa/Bissau", "Africa/Sao_Tome"],
    "nl": ["Europe/Amsterdam", "Europe/Brussels", "America/Paramaribo", "America/Curacao", "America/Aruba"],
    "da": ["Europe/Copenhagen", "Atlantic/Faroe"],
    "pl": ["Europe/Warsaw"],
    "ru": ["Europe/Moscow", "Europe/Kaliningrad", "Europe/Samara", "Europe/Volgograd", "Europe/Saratov",
           "Europe/Ulyanovsk", "Europe/Astrakhan", "Europe/Kirov", "Europe/Minsk", "Asia/Yekaterinburg", "Asia/Omsk",
           "Asia/Novosibirsk", "Asia/Barnaul", "Asia/Tomsk", "Asia/Novokuznetsk", "Asia/Krasnoyarsk", "Asia/Irkutsk",
           "Asia/Chita", "Asia/Yakutsk", "Asia/Khandyga", "Asia/Vladivostok", "Asia/Ust-Nera", "Asia/Magadan",
           "Asia/Sakhalin", "Asia/Srednekolymsk", "Asia/Kamchatka", "Asia/Anadyr"],
    "ar": ["Asia/Riyadh", "Asia/Dubai", "Asia/Qatar", "Asia/Bahrain", "Asia/Kuwait", "Asia/Muscat", "Asia/Aden",
           "Asia/Baghdad", "Asia/Amman", "Asia/Damascus", "Asia/Beirut", "Asia/Gaza", "Asia/Hebron", "Africa/Cairo",
           "Egypt", "Africa/Tripoli", "Libya", "Africa/Tunis", "Africa/Algiers", "Africa/Casablanca", "Africa/El_Aaiun",
           "Africa/Khartoum", "Africa/Nouakchott"],
    "id": ["Asia/Jakarta", "Asia/Pontianak", "Asia/Makassar", "Asia/Jayapura"],
    "vi": ["Asia/Ho_Chi_Minh", "Asia/Saigon"],
    "fil": ["Asia/Manila"],
}
# 도시 이름까지 다 적기엔 많은 곳은 앞부분으로 가린다
TZ_PREFIX_LANG = {"America/Argentina/": "es"}

PLAY = "https://play.google.com/store/apps/details?id=com.waky.android"
APPLE_ID = "6797402938"
APPLE = f"https://apps.apple.com/app/id{APPLE_ID}"
# 안드로이드에서 Google Play 버튼이 여는 앱 실행 주소 (dayline_landing.py APP_LINK 와 같은 방식). 앱만 열고 알람 화면은 띄우지 않는다
APP_LINK = "intent://open#Intent;scheme=waky;package=com.waky.android;end"
# Dayline 의 스토어 주소는 랜딩과 같이 쓴다 (dayline_landing.py). 주소가 있는 스토어의 버튼만 나온다 —
# App Store 는 Apple ID 가 생길 때까지 없다. 둘 다 없으면 카드에 "출시 예정"이 나온다.
DAYLINE_PLAY = dayline_landing.PLAY
DAYLINE_APPLE = dayline_landing.APPLE
DAYLINE_APP_LINK = dayline_landing.APP_LINK
# 냥반장의 스토어 주소는 랜딩과 같이 쓴다 (catcaptain_landing.py) — App Store · Google Play 모두에 나왔다.
# 냥반장은 한국에서만 서비스한다 — 한국어가 아닌 카드에는 "한국 전용"이 붙는다(i18n 의 catcaptain_kind).
CATCAPTAIN_PLAY = catcaptain_landing.PLAY
CATCAPTAIN_APPLE = catcaptain_landing.APPLE
CATCAPTAIN_APP_LINK = catcaptain_landing.APP_LINK
# Cat in Room · 8 Billion 은 Google Play · App Store 에 나왔다 (2026-12). 넣은 스토어의 버튼만 나오고,
# 둘 다 없으면 카드에 "출시 예정"이 나온다. App Store 주소는 App Store Connect 의 Apple ID(숫자)로 만든다.
CATINROOM_PLAY = "https://play.google.com/store/apps/details?id=com.zacolabs.catinroom"
CATINROOM_APPLE = "https://apps.apple.com/app/id6824928237"
EIGHTBILLION_PLAY = eightbillion_landing.PLAY
EIGHTBILLION_APPLE = eightbillion_landing.APPLE
STILLBREATHING_PLAY = "https://play.google.com/store/apps/details?id=com.zacolabs.zombieshooting"
STILLBREATHING_APPLE = "https://apps.apple.com/app/id6845576421"
DUIRE_KO = "https://www.duire.kr"
DUIRE_EN = "https://duire.app/en"  # 두이레는 한국어 · 영어뿐이라 나머지 언어는 영어로 보낸다
# 스토어 브릿지 — 두이레가 만든 무료 도구 (Google Play · App Store 를 링크 하나로). 전용 도메인에 있고 두이레처럼 한국어 · 영어뿐이다.
# 이름은 번역하지 않는다 — 버튼에 이름과 도메인만 적어 언어마다 문구를 두지 않는다
BRIDGE_KO = "https://bridge.duire.kr/"
BRIDGE_EN = "https://bridge.duire.kr/en"

# 서치 콘솔 확인 태그. 도메인 맨 앞(영어) 페이지에만 둔다.
VERIFY = [
    "3JNaFd6fvPNBA7NMsjDxFkAvM1aAESN3FrJCD46fIfc",
    "j4UymJXi-PpVcq8t-553W-iBpZxQchNTUFjvLdqMrXU",
    "rAAo91osYvOPP0Yz3pm0CsJnhYeOqQEqn37xbCX3l0Q",
]
# Bing 웹마스터 도구 확인 태그. 앞의 것은 waky-landing 에 달려 있는 태그(scripts/landing/build.py VERIFY_BING),
# 뒤의 것은 지금 쓰는 Bing 계정의 태그다 — 둘은 값이 달라 다른 계정의 것으로 보인다.
VERIFY_BING = ["CCC1C7BAFF2250CE75A2C3318980D759", dayline_landing.VERIFY_BING]
# 네이버 서치어드바이저 확인 태그
VERIFY_NAVER = "00b23ca6a2e49b33d1476eaaf9b07be6dbdbad17"

# 구조화 데이터의 조직 · 사이트 @id. Dayline 랜딩(dayline_landing.py)이 같은 @id 로 가리킨다.
ORG_ID = f"{SITE}/#organization"
SITE_ID = f"{SITE}/#website"
# 검색결과의 사이트 이름. 구글은 도메인 맨 앞 페이지의 WebSite 에서만 읽는다 — 없으면 "GitHub" 로 나온다.
SITE_NAME = "Zaco Labs"
SITE_ALT_NAMES = ["ZacoLabs", "자코 랩스"]
# 같은 조직의 다른 곳 프로필 (유튜브 채널 · Play 개발자 페이지 · GitHub 조직)
SAME_AS = [
    "https://www.youtube.com/@zacolabs",
    "https://play.google.com/store/apps/dev?id=5530769646250897027",
    "https://github.com/zacolabs",
]

PLAY_PATH = "M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594zM1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924zm12.208 10.065l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.041 10.973zm0 2.067l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"
APPLE_PATH = "M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"
WEB_PATH = "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3.6 9h16.8M3.6 15h16.8M12 3c2.3 2.5 3.5 5.5 3.5 9s-1.2 6.5-3.5 9c-2.3-2.5-3.5-5.5-3.5-9s1.2-6.5 3.5-9z"


def e(s):
    return html.escape(s, quote=True)


def load(code):
    with open(os.path.join(HERE, "i18n", f"{code}.json"), encoding="utf-8") as f:
        return json.load(f)


def path(code):
    return "/" if code == DEFAULT else f"/{code}/"


def url(code):
    return SITE + path(code)


def waky_url(t):
    return f"{WAKY_LANDING}/{t['waky_slug']}/"


def duire_url(code):
    return DUIRE_KO if code == "ko" else DUIRE_EN


def still_breathing_url(code):
    """Still Breathing 소개 페이지는 한국어 · 영어 한 파일이다 — 한국어는 ?lang=ko 로 고정하고,
    다른 언어는 페이지가 기기 언어로 고르게 둔다(한국어가 아니면 영어)."""
    return "/still-breathing/?lang=ko" if code == "ko" else "/still-breathing/"


def bridge_url(code):
    return BRIDGE_KO if code == "ko" else BRIDGE_EN


def soon_badge(t, name, path, size_text):
    """아직 나오지 않은 스토어의 링크 없는 "출시 예정" 버튼 자리. 보이지 않는 size_text 로
    실제 버튼과 너비를 같게 해, 카드가 좁으면 실제 버튼처럼 다음 줄로 내려간다."""
    return f'''<span class="badge badge-soon">
                        <svg class="badge-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{path}"/></svg>
                        <span class="badge-txt"><small>{e(t["coming_soon"])}</small><strong>{name}</strong><small class="badge-size" aria-hidden="true">{size_text}</small></span>
                    </span>'''


def store_badges(t, play, apple, app_link=None, soon=False):
    """앱 카드 아래의 스토어 버튼. 주소가 있는 스토어만 내고, 하나도 없으면 "출시 예정"을 낸다.
    app_link: 안드로이드에서 Google Play 버튼이 대신 여는 앱 실행 주소 (dayline_landing.APP_LINK_SCRIPT 가 바꾼다)
    soon: 주소가 아직 없는 스토어 자리에 링크 없는 "출시 예정" 버튼을 낸다"""
    badges = []
    if play:
        app = f' data-app="{app_link}"' if app_link else ""
        badges.append(f'''<a class="badge" href="{play}"{app} target="_blank" rel="noopener">
                        <svg class="badge-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{PLAY_PATH}"/></svg>
                        <span class="badge-txt"><small>GET IT ON</small><strong>Google Play</strong></span>
                    </a>''')
    elif soon:
        badges.append(soon_badge(t, "Google Play", PLAY_PATH, "GET IT ON"))
    if apple:
        badges.append(f'''<a class="badge" href="{apple}" target="_blank" rel="noopener">
                        <svg class="badge-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{APPLE_PATH}"/></svg>
                        <span class="badge-txt"><small>Download on the</small><strong>App Store</strong></span>
                    </a>''')
    elif soon:
        badges.append(soon_badge(t, "App Store", APPLE_PATH, "Download on the"))
    if not badges:
        return f'<span class="soon">{e(t["coming_soon"])}</span>'
    return "\n                    ".join(badges)


def alternates(langs):
    rows = [f'<link rel="alternate" hreflang="{langs[c]["hreflang"]}" href="{url(c)}" />' for c in ORDER]
    rows.append(f'<link rel="alternate" hreflang="x-default" href="{url(DEFAULT)}" />')
    return "\n".join(rows)


def lang_menu(langs, code):
    items = []
    for c in ORDER:
        t = langs[c]
        cur = ' aria-current="page"' if c == code else ""
        items.append(
            f'            <li><a href="{path(c)}" lang="{t["html_lang"]}" hreflang="{t["hreflang"]}" '
            f'data-lang="{c}"{cur}>{e(t["label"])}</a></li>'
        )
    label = langs[code]["label"]
    return f'''<header class="top">
    <details class="lang-menu">
        <summary aria-label="Language: {e(label)}">
            <svg class="globe" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="10" cy="10" r="7.25"/><path d="M2.75 10h14.5M10 2.75c2.1 2.3 3 4.7 3 7.25s-.9 4.95-3 7.25c-2.1-2.3-3-4.7-3-7.25s.9-4.95 3-7.25Z"/></svg>
            <span>{e(label)}</span>
            <svg class="chev" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="m5.5 8 4.5 4.5L14.5 8" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </summary>
        <ul aria-label="Language">
{chr(10).join(items)}
        </ul>
    </details>
</header>'''


def json_ld(t, code):
    """조직 · 사이트 · 페이지를 @id 로 이은 그래프 하나. Dayline 랜딩과 같은 짜임이다."""
    org = {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": SITE_NAME,
        "alternateName": SITE_ALT_NAMES,
        "url": f"{SITE}/",
        "logo": {
            "@type": "ImageObject",
            "url": f"{SITE}/zacolabs-assets/logo.png",
        },
        "email": "zaco.labs@gmail.com",
        "description": t["org_description"],
        "sameAs": SAME_AS,
        "makesOffer": [{
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": "Waky",
                "applicationCategory": "LifestyleApplication",
                "operatingSystem": "Android, iOS",
                "description": t["waky_ld"],
                "url": waky_url(t),
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": "Dayline",
                "applicationCategory": "LifestyleApplication",
                "operatingSystem": "Android, iOS",
                "description": t["dayline_body"],
                "url": SITE + dayline_landing.landing_path(code),
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": t["catcaptain_name"],
                "applicationCategory": "LifestyleApplication",
                "operatingSystem": "Android, iOS",
                "description": t["catcaptain_body"],
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": "Cat in Room",
                "applicationCategory": "ProductivityApplication",
                "operatingSystem": "Android, iOS",
                "description": t["catinroom_body"],
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": "8 Billion",
                "applicationCategory": "GameApplication",
                "operatingSystem": "Android, iOS",
                "description": t["eightbillion_body"],
                "url": SITE + eightbillion_landing.landing_path(code),
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "SoftwareApplication",
                "name": "Still Breathing",
                "applicationCategory": "GameApplication",
                "operatingSystem": "Android, iOS",
                "description": t["stillbreathing_body"],
                "url": SITE + "/still-breathing/",
            },
        }, {
            "@type": "Offer",
            "itemOffered": {
                "@type": "Service",
                "name": t["duire_ld_name"],
                "description": t["duire_ld"],
                "url": duire_url(code),
            },
        }],
    }
    site = {
        "@type": "WebSite",
        "@id": SITE_ID,
        "url": f"{SITE}/",
        "name": SITE_NAME,
        "alternateName": SITE_ALT_NAMES,
        "publisher": {"@id": ORG_ID},
    }
    webpage = {
        "@type": "WebPage",
        "@id": f"{url(code)}#webpage",
        "url": url(code),
        "name": f"{SITE_NAME} — {t['tagline']}",
        "description": t["description"],
        "inLanguage": t["html_lang"],
        "isPartOf": {"@id": SITE_ID},
        "about": {"@id": ORG_ID},
        "primaryImageOfPage": {
            "@type": "ImageObject",
            "url": OG_IMAGE,
            "width": 1200,
            "height": 630,
        },
    }
    data = {"@context": "https://schema.org", "@graph": [org, site, webpage]}
    # </script> 로 끊기지 않게
    return json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")


def head_script(code):
    """맨 앞(/) 영어 페이지에서만: 메뉴로 고른 언어 → 없으면 접속 지역(시간대) 언어로 옮긴다. 모르면 영어 그대로.
    검색 로봇은 옮기지 않는다 — 영어 페이지가 다른 언어로 색인되지 않게."""
    if code != DEFAULT:
        return ""
    codes = json.dumps(ORDER)
    tz = json.dumps({z: c for c, zones in TZ_LANG.items() for z in zones}, separators=(",", ":"))
    prefixes = json.dumps(TZ_PREFIX_LANG, separators=(",", ":"))
    return f'''<script>
    (function () {{
        var CODES = {codes}, DEF = "{DEFAULT}";
        var TZ = {tz};
        var TZ_PREFIX = {prefixes};
        function go(l) {{
            if (l && l !== DEF && CODES.indexOf(l) !== -1) location.replace("/" + l + "/" + location.search + location.hash);
        }}
        var saved = null;
        try {{ saved = localStorage.getItem("{STORAGE_KEY}"); }} catch (err) {{}}
        if (CODES.indexOf(saved) !== -1) return go(saved);
        if (/bot|crawl|spider|slurp|mediapartners|facebookexternalhit|lighthouse/i.test(navigator.userAgent)) return;
        var zone = "";
        try {{ zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; }} catch (err) {{}}
        var l = TZ[zone];
        if (!l) for (var p in TZ_PREFIX) if (zone.indexOf(p) === 0) l = TZ_PREFIX[p];
        go(l);
    }})();
</script>
'''


def page(langs, code, css):
    t = langs[code]
    # 검색결과 제목은 60자 안쪽으로. 화면의 태그라인이 긴 언어는 i18n 의 title 을 짧게 따로 쓴다
    title = f"Zaco Labs — {t['title']}"
    verify = ""
    if code == DEFAULT:
        verify = "".join(f'<meta name="google-site-verification" content="{v}" />\n' for v in VERIFY)
        verify += "".join(f'<meta name="msvalidate.01" content="{v}" />\n' for v in VERIFY_BING)
        verify += f'<meta name="naver-site-verification" content="{VERIFY_NAVER}" />\n'
    about = "<br />\n        ".join(e(line) for line in t["about"])
    style = css.replace("$FONT", t["font"])
    return f'''<!DOCTYPE html>
<html lang="{t["html_lang"]}" dir="{t["dir"]}">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
{verify}<title>{e(title)}</title>
<meta name="description" content="{e(t["description"])}" />
<meta name="apple-itunes-app" content="app-id={APPLE_ID}" />
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
<meta name="theme-color" content="#0a0a0a" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="{SITE_NAME}" />
<meta property="og:locale" content="{t["og_locale"]}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(t["og_description"])}" />
<meta property="og:url" content="{url(code)}" />
<meta property="og:image" content="{OG_IMAGE}" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{e(OG_IMAGE_ALT)}" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="icon" href="/zacolabs-assets/logo-180.png" />
<link rel="apple-touch-icon" href="/zacolabs-assets/logo-180.png" />
<link rel="canonical" href="{url(code)}" />
{alternates(langs)}
{head_script(code)}<script type="application/ld+json">
{json_ld(t, code)}
</script>
<style>
{style}</style>
</head>
<body>
<div class="glow"></div>

{lang_menu(langs, code)}

<main>
    <div class="mark">
        <!-- Zaco Labs CI (waky-android resources/ci_512.png) -->
        <img src="/zacolabs-assets/logo-256.webp" alt="{e(t["logo_alt"])}" width="128" height="128" fetchpriority="high" />
    </div>

    <h1 class="wordmark">Zaco Labs</h1>
    <p class="tagline">{e(t["tagline"])}</p>

    <div class="divider"></div>

    <p class="about">
        {about}
    </p>

    <section class="products">
        <h2>Products</h2>
        <div class="cards">
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/duire_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["duire_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>{e(t["duire_name"])}</h3>
                        <p class="kind">{e(t["duire_kind"])}</p>
                    </div>
                    <a class="card-more" href="{duire_url(code)}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["duire_title"])}</p>
                <p class="card-body">{e(t["duire_body"])}</p>
                <div class="card-actions">
                    <a class="badge" href="{duire_url(code)}" target="_blank" rel="noopener">
                        <svg class="badge-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="{WEB_PATH}"/></svg>
                        <span class="badge-txt"><small>{e(t["web_start"])}</small><strong>{"duire.kr" if code == "ko" else "duire.app"}</strong></span>
                    </a>
                    <a class="badge" href="{bridge_url(code)}" target="_blank" rel="noopener">
                        <svg class="badge-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/></svg>
                        <span class="badge-txt"><small>{"스토어 브릿지" if code == "ko" else "Store Bridge"}</small><strong>bridge.duire.kr</strong></span>
                    </a>
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/app_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["waky_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>Waky</h3>
                        <p class="kind">{e(t["waky_kind"])}</p>
                    </div>
                    <a class="card-more" href="{waky_url(t)}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["waky_title"])}</p>
                <p class="card-body">{e(t["waky_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, PLAY, APPLE, APP_LINK)}
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/dayline_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["dayline_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>Dayline</h3>
                        <p class="kind">{e(t["waky_kind"])}</p>
                    </div>
                    <a class="card-more" href="{dayline_landing.landing_path(code)}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["dayline_title"])}</p>
                <p class="card-body">{e(t["dayline_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, DAYLINE_PLAY, DAYLINE_APPLE, DAYLINE_APP_LINK)}
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/catcaptain_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["catcaptain_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>{e(t["catcaptain_name"])}</h3>
                        <p class="kind">{e(t["catcaptain_kind"])}</p>
                    </div>
                    <a class="card-more" href="{catcaptain_landing.PATH}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["catcaptain_title"])}</p>
                <p class="card-body">{e(t["catcaptain_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, CATCAPTAIN_PLAY, CATCAPTAIN_APPLE, CATCAPTAIN_APP_LINK)}
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/catinroom_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["catinroom_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>Cat in Room</h3>
                        <p class="kind">{e(t["waky_kind"])}</p>
                    </div>
                </div>
                <p class="card-title">{e(t["catinroom_title"])}</p>
                <p class="card-body">{e(t["catinroom_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, CATINROOM_PLAY, CATINROOM_APPLE)}
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/8billion_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["eightbillion_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>8 Billion</h3>
                        <p class="kind">{e(t["eightbillion_kind"])}</p>
                    </div>
                    <a class="card-more" href="{eightbillion_landing.landing_path(code)}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["eightbillion_title"])}</p>
                <p class="card-body">{e(t["eightbillion_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, EIGHTBILLION_PLAY, EIGHTBILLION_APPLE, soon=True)}
                </div>
            </article>
            <article class="card">
                <div class="card-head">
                    <img class="card-ico" src="/zacolabs-assets/stillbreathing_icon-104.webp" loading="lazy" decoding="async" alt="{e(t["stillbreathing_icon_alt"])}" width="52" height="52" />
                    <div class="card-name">
                        <h3>Still Breathing</h3>
                        <p class="kind">{e(t["eightbillion_kind"])}</p>
                    </div>
                    <a class="card-more" href="{still_breathing_url(code)}" target="_blank" rel="noopener">{e(t["learn_more"])}</a>
                </div>
                <p class="card-title">{e(t["stillbreathing_title"])}</p>
                <p class="card-body">{e(t["stillbreathing_body"])}</p>
                <div class="card-actions">
                    {store_badges(t, STILLBREATHING_PLAY, STILLBREATHING_APPLE)}
                </div>
            </article>
        </div>
    </section>
</main>

<footer>
    <div class="row"><a href="mailto:zaco.labs@gmail.com">zaco.labs@gmail.com</a>{' · <a href="/guides/ko/">사용 가이드</a>' if code == 'ko' else ' · <a href="/guides/en/">Guides</a>' if code == 'en' else ''}</div>
    <div class="row">© <span id="year">{datetime.date.today().year}</span> Zaco Labs. {e(t["rights"])}</div>
</footer>

<script>
    (function () {{
        document.getElementById('year').textContent = new Date().getFullYear();
        // 언어 메뉴: 고른 언어를 기억하고, 바깥을 누르거나 Esc 면 닫는다
        document.querySelectorAll('a[data-lang]').forEach(function (a) {{
            a.addEventListener('click', function () {{
                try {{ localStorage.setItem('{STORAGE_KEY}', a.getAttribute('data-lang')); }} catch (err) {{}}
            }});
        }});
        var menu = document.querySelector('.lang-menu');
        document.addEventListener('click', function (ev) {{
            if (menu.open && !menu.contains(ev.target)) menu.open = false;
        }});
        document.addEventListener('keydown', function (ev) {{
            if (ev.key === 'Escape' && menu.open) {{ menu.open = false; menu.querySelector('summary').focus(); }}
        }});
    }})();
</script>
{dayline_landing.APP_LINK_SCRIPT}
</body>
</html>
'''


def moved_stub():
    """옛 /en/ 주소. 영어가 맨 앞(/)으로 옮겨 왔으니 그리로 보낸다. 영어 주소로 온 것이니 영어를 고른 것으로 남긴다."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Zaco Labs</title>
<meta name="robots" content="noindex" />
<link rel="canonical" href="{url(DEFAULT)}" />
<script>
    try {{ localStorage.setItem("{STORAGE_KEY}", "{DEFAULT}"); }} catch (err) {{}}
    location.replace("/" + location.search + location.hash);
</script>
<meta http-equiv="refresh" content="0; url=/" />
</head>
<body></body>
</html>
'''


def still_breathing_sitemap(today):
    """Still Breathing 소개 페이지 — 손으로 쓴 정적 파일이라 빌드 대상이 아니지만
    사이트맵에는 넣는다. 방침 페이지는 다른 앱과 같게 넣지 않는다."""
    return f'  <url>\n    <loc>{SITE}/still-breathing/</loc>\n    <lastmod>{today}</lastmod>\n  </url>'


def sitemap(langs):
    today = datetime.date.today().isoformat()
    links = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{langs[c]["hreflang"]}" href="{url(c)}" />' for c in ORDER
    ) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url(DEFAULT)}" />'
    urls = "\n".join(f'''  <url>
    <loc>{url(c)}</loc>
    <lastmod>{today}</lastmod>
{links}
  </url>''' for c in ORDER)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
{urls}
{dayline_landing.sitemap_urls(today)}
{catcaptain_landing.sitemap_urls(today)}
{eightbillion_landing.sitemap_urls(today)}
{still_breathing_sitemap(today)}
{guides.sitemap_urls()}
</urlset>
'''


def llms_stores(play, apple):
    """llms.txt 한 줄 소개 끝의 스토어 링크. 하나도 없으면 Coming soon."""
    links = [f"[{name}]({link})." for name, link in (("Google Play", play), ("App Store", apple)) if link]
    return " ".join(links) or "Coming soon."


def llms_full_stores(play, apple):
    """llms-full.txt 의 스토어 줄. 하나도 없으면 Status: coming soon."""
    rows = [f"- {name}: {link}" for name, link in (("Google Play", play), ("App Store", apple)) if link]
    return "\n".join(rows) or "- Status: coming soon"


def llms(en):
    """/llms.txt — AI 검색 · 에이전트에게 주는 사이트 안내 (llmstxt.org 의 형식). 영어로 쓴다."""
    return f"""# Zaco Labs

> {en["tagline"]}. {en["org_description"]}

{" ".join(en["about"])} Contact: zaco.labs@gmail.com

## Products

- [Waky]({WAKY_LANDING}/en/): {en["waky_ld"]} Free on iOS and Android.
{dayline_landing.llms_links()}
- [{en["catcaptain_name"]} (냥반장)]({SITE}{catcaptain_landing.PATH}): {en["catcaptain_body"]} In Korea only; the page is in Korean. [App Store]({CATCAPTAIN_APPLE}). [Google Play]({CATCAPTAIN_PLAY}). [Privacy policy]({SITE}/catcaptain/privacy.html).
- Cat in Room: {en["catinroom_title"]}. {en["catinroom_body"]} For Android and iOS. {llms_stores(CATINROOM_PLAY, CATINROOM_APPLE)} [Privacy policy]({SITE}/catinroom/privacy.html).
- [8 Billion]({SITE}/8billion/): {en["eightbillion_body"]} For Android and iOS. {llms_stores(EIGHTBILLION_PLAY, EIGHTBILLION_APPLE)} [한국어]({SITE}/8billion/ko/). [日本語]({SITE}/8billion/ja/). [Русский]({SITE}/8billion/ru/). [Español]({SITE}/8billion/es/). [Privacy policy]({SITE}/8billion/privacy.html).
- [Still Breathing]({SITE}/still-breathing/): A top-down shooter where a flashlight is all that holds back the dark. Cross the quarantine zone and bring back the people you left behind. 40 missions in five chapters and local Wi-Fi co-op for up to four players. Buy once. No ads or in-app purchases. {llms_stores(STILLBREATHING_PLAY, STILLBREATHING_APPLE)} [Privacy policy]({SITE}/still-breathing/privacy/).
- [{en["duire_ld_name"]}]({DUIRE_EN}): {en["duire_body"]}
- [Store Bridge]({BRIDGE_EN}): A free tool by DUIRE that makes one short link for Google Play and the App Store, sending each visitor to the store for their device.

## Company

- [About Zaco Labs]({SITE}/): the studio and its products, in 18 languages

## Optional

- [Full text for LLMs]({SITE}/llms-full.txt): this guide with Dayline's features and FAQ written out
"""


def llms_full(en):
    """/llms-full.txt — 링크를 따라가지 않아도 되게 본문을 한 파일에 편 것."""
    return f"""# Zaco Labs

> {en["tagline"]}. {en["org_description"]}

{" ".join(en["about"])}

- Website: {SITE}/
- Contact: zaco.labs@gmail.com

## Waky

{en["waky_body"]}

- Type: mobile app for iOS and Android ({en["waky_ld"]})
- Page: {WAKY_LANDING}/en/
- Google Play: {PLAY}
- App Store: {APPLE}

{dayline_landing.llms_full()}
## {en["catcaptain_name"]} (냥반장)

{en["catcaptain_title"]}. {en["catcaptain_body"]}

- Type: mobile app for iOS and Android, available in Korea only
- Page (Korean): {SITE}{catcaptain_landing.PATH}
- App Store: {CATCAPTAIN_APPLE}
- Google Play: {CATCAPTAIN_PLAY}

## Cat in Room

{en["catinroom_title"]}. {en["catinroom_body"]}

- Type: mobile app for iOS and Android
{llms_full_stores(CATINROOM_PLAY, CATINROOM_APPLE)}
- Privacy policy: {SITE}/catinroom/privacy.html

## 8 Billion

{en["eightbillion_title"]}. {en["eightbillion_body"]}

- Marketing page: {SITE}/8billion/ (English), {SITE}/8billion/ko/ (Korean), {SITE}/8billion/ja/ (Japanese), {SITE}/8billion/ru/ (Russian), {SITE}/8billion/es/ (Spanish)
- Privacy policy: {SITE}/8billion/privacy.html
- Type: mobile game for iOS and Android
{llms_full_stores(EIGHTBILLION_PLAY, EIGHTBILLION_APPLE)}

## Still Breathing

A top-down shooter where a flashlight is all that holds back the dark. Cross the quarantine zone and bring back the people you left behind. The night the research park fell, he led the evacuation and shut the emergency door to save the people ahead. Weeks later, a dead channel in the zone starts to crackle: two short presses, over and over.

- Type: mobile game for Android and iOS
{llms_full_stores(STILLBREATHING_PLAY, STILLBREATHING_APPLE)}
- Page: {SITE}/still-breathing/
- Privacy policy: {SITE}/still-breathing/privacy/
- Languages: Korean, English, Japanese, Simplified Chinese, Traditional Chinese, German, French, Brazilian Portuguese
- 40 missions across five chapters: rescues, salvage runs, holdouts, escapes and boss fights
- Wi-Fi co-op for up to four players on the same network, with no servers and no accounts
- Weapons from pistols to shotguns, rifles, a rocket launcher and a flamethrower; carry three and upgrade them
- No levels: earned stars are spent on a branching skill tree, and two of 13 active skills go into each battle
- Endless waves with a boss every fifth wave, and a survival mode that ramps up every 20 seconds
- One purchase covers the full game. No ads, in-app purchases or sign-up. Progress stays on the device.

## {en["duire_ld_name"]}

{en["duire_body"]}

- Type: web service for app developers ({en["duire_ld"]})
- Page: {DUIRE_EN}

## Store Bridge

A free tool by DUIRE. Enter a Google Play package name and an App Store app ID to get one short link that sends Android users to Google Play and iPhone users to the App Store. No sign-up.

- Type: free web tool for app developers and marketers
- Page: {BRIDGE_EN}
"""


def main():
    print(f"built {guides.build()} guide pages")
    langs = {c: load(c) for c in ORDER}
    keys = set(langs[DEFAULT])
    for c, t in langs.items():
        missing = keys - set(t)
        if missing:
            raise SystemExit(f"{c}.json 에 빠진 문구: {', '.join(sorted(missing))}")
    with open(os.path.join(HERE, "style.css"), encoding="utf-8") as f:
        css = f.read()
    for c in ORDER:
        out_dir = ROOT if c == DEFAULT else os.path.join(ROOT, c)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(langs, c, css))
    os.makedirs(os.path.join(ROOT, DEFAULT), exist_ok=True)
    with open(os.path.join(ROOT, DEFAULT, "index.html"), "w", encoding="utf-8") as f:
        f.write(moved_stub())
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap(langs))
    for name, text in (("llms.txt", llms(langs[DEFAULT])), ("llms-full.txt", llms_full(langs[DEFAULT]))):
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print(f"built {len(ORDER)} pages")
    print(f"built {dayline_legal.build()} dayline legal pages")
    print(f"built {dayline_landing.build()} dayline landing pages")
    print(f"built {dayline_timeline.build()} dayline timeline pages")
    print(f"built {eightbillion_landing.build()} 8 Billion landing pages")
    print(f"built {catcaptain_landing.build()} 냥반장 pages")
    import github_profile  # github_profile 이 build 를 불러 맨 위에서 부르면 서로 물린다
    print(f"built {github_profile.main()} GitHub READMEs")


if __name__ == "__main__":
    main()
