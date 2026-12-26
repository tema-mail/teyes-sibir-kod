#!/usr/bin/env python3
"""python3 scripts/signalizacii/proverka_stranic.py [--vse] – проверка СОБРАННЫХ страниц сигнализаций в public/.

Для поиска и нейросетей: длина title и description, свои keywords, og:image, справка-капсула, вопросы на странице = вопросы в разметке.
Ссылки и картинки блока живые, h1 один, title/description/h1 без дублей, canonical свой, разметка разбирается, форма записи есть.
--vse – ещё и требует, чтобы были собраны все страницы карты (129). Код 1 – есть ошибки.
"""
import collections, html, json, pathlib, re, sys
import stranitsy
PUB = pathlib.Path(__file__).resolve().parents[2] / 'public'
B, SITE, K = '/teyes-sibir-kod', 'https://teyes-sibir.ru', stranitsy.KOREN
TIPY = ['WebPage', 'AutoRepair', 'Service', 'BreadcrumbList', 'FAQPage']
SVOI = [x['put'] for x in stranitsy.marki() + stranitsy.modeli()] + [K + p for p in ('/autostart', '/pandora', '/chinese-cars')]
STARYE = [K, '/services/starline']
fail, dub = [], {k: collections.defaultdict(list) for k in ('title', 'description', 'h1')}


def tekst(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)).replace('\u00a0', ' ')).strip()


def seo(p, s, blok, t, d):
    """Всё ли заполнено для выдачи и ответов нейросетей."""
    t, d = html.unescape(t), html.unescape(d)
    if not 35 <= len(t) <= 95:
        fail.append(f'{p}: title {len(t)} знаков')
    if not 100 <= len(d) <= 180:
        fail.append(f'{p}: description {len(d)} знаков')
    m = dict(re.findall(r'<meta (?:name|property)="([^"]+)" content="([^"]*)"', s))
    for k in ('keywords', 'og:title', 'og:description', 'og:url', 'og:image', 'og:site_name', 'og:locale', 'twitter:card'):
        if not m.get(k):
            fail.append(f'{p}: пусто {k}')
    if p != '/services/starline' and 's96' in m.get('keywords', '').lower():
        fail.append(f'{p}: keywords остались от страницы StarLine')
    if html.unescape(m.get('og:title', '')) != t or m.get('og:url') != SITE + p:
        fail.append(f'{p}: og:title или og:url чужие')
    if not zhiv(m.get('og:image', '').replace(SITE, '')):
        fail.append(f'{p}: og:image нет в файлах')
    for i in re.findall(r'<img\b[^>]*>', blok):
        if 'data-src' not in i and not re.search(r'alt="[^"]{10,}', i):
            fail.append(f'{p}: картинка без alt')
    if p == '/services/starline':
        return
    k = re.search(r'id="sg-korotko">(.*?)</dl>', blok, re.S)
    k = tekst(k.group(1)) if k else ''
    if not 400 <= len(k) <= 1000 or not all(x in k for x in ('Teyes Sibir', 'Новосибирск', '12 000 ₽', '27 000 ₽', '4–6 часов', '12 месяцев', '437-92-66')):
        fail.append(f'{p}: справка неполная ({len(k)})')
    g = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', blok, re.S).group(1))['@graph']
    if [x['@type'] for x in g] != TIPY:
        fail.append(f'{p}: разметка')
        return
    if g[0]['name'] != t or g[0]['description'] != d or not re.fullmatch(r'\d{4}-\d\d-\d\d', g[0]['dateModified']):
        fail.append(f'{p}: WebPage не совпадает со страницей')
    vid = [(tekst(a), tekst(b)) for a, b in re.findall(r'<details name="tsb-faq"><summary>(.*?)</summary><p>(.*?)</p>', blok, re.S)]
    if vid != [(tekst(x['name']), tekst(x['acceptedAnswer']['text'])) for x in g[4]['mainEntity']] or len(vid) < 4:
        fail.append(f'{p}: вопросы на странице и в разметке разные')
    if not any(a.startswith('Где в Новосибирске') for a, _ in vid):
        fail.append(f'{p}: нет вопроса «где и сколько»')


def zhiv(u):
    p = html.unescape(u).split('#')[0].split('?')[0]
    p = p[len(B):] if p.startswith(B) else p
    f = PUB / p.strip('/')
    return f.is_file() or (f / 'index.html').is_file()


net = [p for p in SVOI if not (PUB / p.strip('/') / 'index.html').exists()]
for p in SVOI + STARYE:
    f = PUB / p.strip('/') / 'index.html'
    if not f.exists():
        continue
    s = f.read_text('utf-8')
    i = s.find('<div class="tsb"')
    blok = s[i:s.find('<!--footer-->')] if p not in STARYE else ' '.join(re.findall(r'<!-- sg:begin -->.*?<!-- sg:end -->', s, re.S))
    if not blok:
        fail.append(f'{p}: нет блока'); continue
    for u in set(re.findall(r'(?:href|src)="([^"]+)"', blok)):
        if u.startswith('/') and not zhiv(u):
            fail.append(f'{p}: мёртвая ссылка {u}')
        if u.startswith('/') and not u.startswith(B):
            fail.append(f'{p}: ссылка без приставки {u}')
    ids = re.findall(r'\sid="([^"]+)"', blok)
    if len(ids) != len(set(ids)):
        fail.append(f'{p}: повтор id {sorted(x for x in set(ids) if ids.count(x) > 1)}')
    if '#popup:zapisizpodvala' not in s:
        fail.append(f'{p}: нет формы записи')
    if '—' in re.sub(r'<(script|style).*?</\1>', '', blok, flags=re.S):
        fail.append(f'{p}: длинное тире')
    t = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    d = re.search(r'<meta name="description" content="([^"]*)', s).group(1)
    seo(p, s, blok, t, d)
    dub['title'][t].append(p); dub['description'][d].append(p)
    if p in SVOI:
        h = re.findall(r'<h1\b[^>]*>(.*?)</h1>', s, re.S)
        if len(h) != 1:
            fail.append(f'{p}: h1 – {len(h)}')
        dub['h1'][h[0] if h else ''].append(p)
        if f'<link rel="canonical" href="{SITE + p}">' not in s:
            fail.append(f'{p}: canonical чужой')
        ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', blok, re.S)
        if len(ld) != 1:
            fail.append(f'{p}: разметка – {len(ld)} блоков')
        if blok.count('sg-dlg') and 'signalizacii-s-avtozapuskom-ceny' not in blok:
            fail.append(f'{p}: нет картинки с ценами')
for k, m in dub.items():
    fail += [f'дубль {k}: {v} – {t[:70]}' for t, v in m.items() if len(v) > 1]
if '--vse' in sys.argv and net:
    fail.append(f'не собрано {len(net)}: {net}')
print('\n'.join(fail))
print(f'проверено {len(SVOI) + len(STARYE) - len(net)} из {len(SVOI) + len(STARYE)}, ошибок {len(fail)}')
sys.exit(bool(fail))
