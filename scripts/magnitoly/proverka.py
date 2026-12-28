#!/usr/bin/env python3
"""Проверка собранных страниц: python3 scripts/magnitoly/proverka.py camry ПАПКА. Ссылки живые, цены как в магазине сейчас, разметка читается."""
import html, json, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
import subprocess
from snyat import SITE, kartochka

model, papka = sys.argv[1], pathlib.Path(sys.argv[2])
err, vne, ceny = [], set(), {}
for f in sorted((papka / model).rglob('index.html')):
    s = f.read_text('utf-8'); n = str(f.relative_to(papka))
    t = s[s.index('<div class="tsb"'):s.index('<!--footer-->')]
    txt = html.unescape(re.sub(r'<style>.*?</style>|<[^>]+>', ' ', t, flags=re.S))
    for m in re.findall(r'—|\bкейс\w*|\{\w+\}|None', txt):
        err.append(f'{n}: в тексте «{m}»')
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
    for u, c in re.findall(r'<tr><th scope="row"><a href="([^"]+/store/[^"]+)">.*?data-l="Цена"><b>(.*?)</b>', t):
        ceny[u] = int(re.sub(r'\D', '', c))
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)[1])['@graph']
    vid = [x['name'] for x in next(x for x in ld if x['@type'] == 'FAQPage')['mainEntity']]
    if len(vid) != t.count('<details name="tsb-faq">'):
        err.append(f'{n}: вопросы в разметке и на странице разошлись')
kod = lambda u: (u, subprocess.run(['curl', '-sL', '-o', '/dev/null', '-m', '25', '-w', '%{http_code}', u], capture_output=True, text=True).stdout)
with ThreadPoolExecutor(8) as p:
    err += [f'{c} {u}' for u, c in p.map(kod, sorted(vne - set(ceny))) if c != '200']
    zh = list(p.map(lambda u: (u, kartochka(u)['cena']), ceny))
err += [f'цена {u}: у нас {ceny[u]}, в магазине {c}' for u, c in zh if c != ceny[u]]
print(f'ссылок {len(vne)}, комплектов сверено {len(zh)}, ошибок {len(err)}')
print('\n'.join(err))
sys.exit(bool(err))
