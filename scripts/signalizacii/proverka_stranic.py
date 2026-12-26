#!/usr/bin/env python3
"""python3 scripts/signalizacii/proverka_stranic.py [--vse] – проверка СОБРАННЫХ страниц сигнализаций в public/.

Ссылки и картинки блока живые, h1 один, title/description/h1 без дублей, canonical свой, разметка разбирается, форма записи есть.
--vse – ещё и требует, чтобы были собраны все страницы карты (129). Код 1 – есть ошибки.
"""
import collections, html, json, pathlib, re, sys
import stranitsy
PUB = pathlib.Path(__file__).resolve().parents[2] / 'public'
B, SITE, K = '/teyes-sibir-kod', 'https://teyes-sibir.ru', stranitsy.KOREN
SVOI = [x['put'] for x in stranitsy.marki() + stranitsy.modeli()] + [K + p for p in ('/autostart', '/pandora', '/chinese-cars')]
STARYE = [K, '/services/starline']
fail, dub = [], {k: collections.defaultdict(list) for k in ('title', 'description', 'h1')}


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
    if '#popup:zapisizpodvala' not in s:
        fail.append(f'{p}: нет формы записи')
    if '—' in re.sub(r'<(script|style).*?</\1>', '', blok, flags=re.S):
        fail.append(f'{p}: длинное тире')
    t = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    d = re.search(r'<meta name="description" content="([^"]*)', s).group(1)
    dub['title'][t].append(p); dub['description'][d].append(p)
    if p in SVOI:
        h = re.findall(r'<h1\b[^>]*>(.*?)</h1>', s, re.S)
        if len(h) != 1:
            fail.append(f'{p}: h1 – {len(h)}')
        dub['h1'][h[0] if h else ''].append(p)
        if f'<link rel="canonical" href="{SITE + p}">' not in s:
            fail.append(f'{p}: canonical чужой')
        ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', blok, re.S)
        g = json.loads(ld[0])['@graph']
        if len(ld) != 1 or [x['@type'] for x in g] != ['AutoRepair', 'Service', 'BreadcrumbList', 'FAQPage']:
            fail.append(f'{p}: разметка')
        if blok.count('sg-dlg') and 'signalizacii-s-avtozapuskom-ceny' not in blok:
            fail.append(f'{p}: нет картинки с ценами')
for k, m in dub.items():
    fail += [f'дубль {k}: {v} – {t[:70]}' for t, v in m.items() if len(v) > 1]
if '--vse' in sys.argv and net:
    fail.append(f'не собрано {len(net)}: {net}')
print('\n'.join(fail))
print(f'проверено {len(SVOI) + len(STARYE) - len(net)} из {len(SVOI) + len(STARYE)}, ошибок {len(fail)}')
sys.exit(bool(fail))
