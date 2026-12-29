#!/usr/bin/env python3
"""Сторож SEO / AEO / GEO страниц магнитол: python3 scripts/magnitoly/seo.py [ПАПКА]. Без папки – собранные страницы в public, с папкой – сборка для боя (плюс sitemap и llms.txt)
или черновики марок (marki.py … --chernovik ПАПКА): в них noindex и нет canonical – это не ошибка."""
import html, json, pathlib, re, sys
from collections import Counter

R = pathlib.Path(__file__).resolve().parents[2]
SITE, K = 'https://teyes-sibir.ru', 'services/installation_teyes'
SHEMY = {'WebPage', 'AutoRepair', 'Service', 'BreadcrumbList', 'FAQPage'}


def odna(f, papka, chern=False):
    s, err = f.read_text('utf-8'), []
    put = f'/{K}/{f.parent.name}' if chern else '/' + str(f.parent.relative_to(papka))
    g = lambda r, d='': html.unescape((re.search(r, s, re.S) or [0, d])[1])
    d = dict(put=put, title=g(r'<title>(.*?)</title>'), desc=g(r'<meta name="description" content="([^"]*)"'), klyuchi=g(r'<meta name="keywords" content="([^"]*)"'), h1=[re.sub(r'<[^>]+>', '', html.unescape(x)).replace('\xa0', ' ') for x in re.findall(r'<h1[^>]*>(.*?)</h1>', s, re.S)])
    if not 35 <= len(d['title']) <= 75:
        err.append(f'title {len(d["title"])} знаков')
    if not 100 <= len(d['desc']) <= 175:
        err.append(f'description {len(d["desc"])} знаков')
    if len(d['klyuchi'].split(',')) < 5:
        err.append('мало ключей')
    if len(d['h1']) != 1:
        err.append(f'h1 {len(d["h1"])}')
    if chern and not re.search(r'<meta name="robots" content="noindex', s):
        err.append('черновик без noindex')
    if g(r'<link rel="canonical" href="([^"]*)"') != ('' if chern else SITE + put):
        err.append('canonical не на себя')
    for og in ('title', 'description', 'url', 'image'):
        if not g(rf'<meta property="og:{og}" content="([^"]*)"'):
            err.append('нет og:' + og)
    if g(r'<meta property="og:url" content="([^"]*)"') != SITE + put:
        err.append('og:url не на себя')
    if not ((R / 'public' if chern else papka) / g(r'<meta property="og:image" content="([^"]*)"').replace(SITE + '/', '')).exists():
        err.append('картинки og:image нет')
    t = s[s.index('<!--tm-->'):s.index('<!--/tm-->')]
    alt = [(re.search(r'\balt="([^"]*)"', i) or [0, ''])[1].strip() for i in re.findall(r'<img\b[^>]*>', t)]
    d['kartinok'] = len(alt)
    if n := sum(len(a) < 12 for a in alt):
        err.append(f'картинок без внятного alt {n}')
    ld = json.loads(g(r'<script type="application/ld\+json">(.*?)</script>', '{"@graph":[]}'))['@graph']
    if n := SHEMY - {x['@type'] for x in ld}:
        err.append(f'нет разметки {n}')
    if put.count('/') == 3:   # страница марки: в разметке список всех её моделей, и каждая есть ссылкой на странице
        sp = next((x['itemListElement'] for x in ld if x['@type'] == 'ItemList'), [])
        if not sp or any(not re.search(re.escape(x["url"].removeprefix(SITE)) + r'/?"', t) for x in sp):
            err.append(f'список моделей: {len(sp)}, ссылки есть не на все')
    vopr = next((x['mainEntity'] for x in ld if x['@type'] == 'FAQPage'), [])
    d['voprosov'] = len(vopr)
    if len(vopr) < 6 or any(not 30 <= len(x['acceptedAnswer']['text']) <= 600 for x in vopr):
        err.append(f'вопросов {len(vopr)} или ответ не по размеру')
    if not re.search(r': коротко(</bdi>)?</h2>', t.replace('\xa0', ' ')):
        err.append('нет блока «коротко»')
    if len(re.findall(r'<h2', t)) < 10:
        err.append('мало подзаголовков')
    d['err'] = err
    return d


if __name__ == '__main__':
    papka = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else R / 'public').resolve()
    chern = len(sys.argv) > 1 and not (papka / K).exists()
    ds = [odna(f, papka, chern) for f in sorted(papka.glob('*/index.html') if chern else (papka / K).glob('*/**/index.html')) if '<!--tm-->' in f.read_text('utf-8')]
    for p in ('title', 'desc'):
        c = Counter(d[p] for d in ds)
        for d in ds:
            if c[d[p]] > 1:
                d['err'].append(f'{p} повторяется')
    for f in ('sitemap.xml', 'llms.txt') if len(sys.argv) > 1 and not chern else ():
        x = (papka / f).read_text('utf-8')
        for d in ds:
            if not re.search(re.escape(SITE + d['put']) + r'[<)]', x):
                d['err'].append('нет в ' + f)
    print(f'страниц {len(ds)}, картинок с подписями {sum(d["kartinok"] for d in ds)}, вопросов {sum(d["voprosov"] for d in ds)}, с ошибками {sum(bool(d["err"]) for d in ds)}')
    for d in ds:
        if d['err']:
            print(d['put'], '|', '; '.join(d['err']))
    sys.exit(any(d['err'] for d in ds))
