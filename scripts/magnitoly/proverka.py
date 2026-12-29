#!/usr/bin/env python3
"""Проверка собранных страниц: python3 scripts/magnitoly/proverka.py camry ПАПКА. Ссылки живые, цены как в магазине сейчас, разметка читается."""
import html, json, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
import subprocess
from snyat import R, SITE, kartochka, linejki
from sobrat import RAMKA, USTANOVKA

model, papka = sys.argv[1], pathlib.Path(sys.argv[2])
err, vne, ceny, ots = [], set(), {}, []
for f in sorted((papka / model).rglob('index.html')):
    s = f.read_text('utf-8'); n = str(f.relative_to(papka))
    t = re.sub(r'<div id="rec780934750".*?(?=<div class="tm")', '', s[s.index('<!--tm-->'):s.index('<!--/tm-->')], flags=re.S)
    txt = html.unescape(re.sub(r'<style>.*?</style>|<[^>]+>', ' ', t, flags=re.S))
    for m in re.findall(r'—|\bкейс\w*|\{\w+\}|None', txt):
        err.append(f'{n}: в тексте «{m}»')
    for x in re.findall(r'<(?:h[1-3]|p|li|dd)\b[^>]*>(.*?)</', html.unescape(t), re.S):   # «с установкой с установкой»
        if m := re.search(r'(?<!\w)((?:\w+\s+){0,3}\w{2,})\s+\1(?!\w)', re.sub(r'<[^>]+>', ' | ', x)):
            err.append(f'{n}: повтор «{m[0]}»')
    bez = html.unescape(re.sub(r'<style>.*?</style>|<section class="tm-s" id="mg-dopy".*?</section>|<[^>]+>', ' ', t, flags=re.S))   # 4 500 ₽ за камеру – законная цена
    for m in re.findall(r'\b[34]\s?500\b', bez):
        err.append(f'{n}: старая цена установки {m}')
    for b in ('mg-zamena', 'mg-rus', 'mg-diler', 'mg-raboty', 'mg-otzyvy', 'mg-pochemu', 'mg-dopy'):
        if t.count(f'id="{b}"') != 1:
            err.append(f'{n}: нет блока {b}')
    if len(re.findall(r'<q>', t)) != 5 or 'Фото из отзыва' not in t:
        err.append(f'{n}: отзывов не пять или без фото')
    k = t.count('href="#popup:tmcena"')
    if not 3 <= k <= 5 or s.count('data-tooltip-hook="#popup:tmcena"') != 1 or s.count('data-tooltip-hook="#popup:tmskidka"') != 1:
        err.append(f'{n}: призывов {k} (надо 3–5) или нет окна заявки')
    ots.append((n, min(int(re.sub(r'\D', '', x)) for x in re.findall(r'от\s([\d\s]+)₽\s+Магнитола Teyes с рамкой', txt))))
    if len(re.findall(r'<h1', t)) != 1 or s.count('noindex') < 1 or 'metrika/tag.js' in s or "form-action 'none'" not in s:
        err.append(f'{n}: h1, noindex, счётчик или замок форм')
    for h in re.findall(r'(?:href|src)="([^"]+)"', t):
        h = html.unescape(h)
        if h.startswith(SITE):
            vne.add(h)
        elif not re.match(r'https?:|tel:|#popup', h):
            p, _, a = h.partition('#')
            z = (f.parent / p).resolve() if p else f.parent
            z = z / 'index.html' if z.is_dir() else z
            if not z.exists() or a and f'id="{a}"' not in z.read_text('utf-8', 'ignore'):
                err.append(f'{n}: битая своя ссылка {h}')
    for u, c in re.findall(r'<tr><th scope="row"><a href="([^"]+/store/[^"]+)">.*?class="c" data-l="Цена"><b>(.*?)</b>', t):
        ceny[u] = int(re.sub(r'\D', '', c))
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)[1])['@graph']
    vid = [x['name'] for x in next(x for x in ld if x['@type'] == 'FAQPage')['mainEntity']]
    if len(vid) != t.count('name="tm-faq"'):
        err.append(f'{n}: вопросы в разметке и на странице разошлись')
if not ots:   # сборка упала – страниц нет, а «ошибок 0» выглядит как успех
    sys.exit(f'{model}: собранных страниц нет в {papka}')
kod = lambda u: (u, subprocess.run(['curl', '-sL', '-o', '/dev/null', '-m', '25', '-w', '%{http_code}', u], capture_output=True, text=True).stdout)
with ThreadPoolExecutor(8) as p:
    err += [f'{c} {u}' for u, c in p.map(kod, sorted(vne - set(ceny))) if c != '200' and not (R / 'public' / u.replace(SITE, '').split('#')[0].strip('/') / 'index.html').exists()]
    zh = list(p.map(lambda u: (u, kartochka(u)['cena']), ceny))
err += [f'цена {u}: у нас {ceny[u]}, в магазине {c}' for u, c in zh if c != ceny[u]]
mn = min(x['cena'] for x in linejki().values()) + RAMKA
err += [f'{n}: цена «от» {c}, а самая низкая {mn}' for n, c in ots if c != mn]
print(f'цена «от» {mn}, с установкой {mn + USTANOVKA}')
print(f'ссылок {len(vne)}, комплектов сверено {len(zh)}, ошибок {len(err)}')
print('\n'.join(err))
sys.exit(bool(err))
