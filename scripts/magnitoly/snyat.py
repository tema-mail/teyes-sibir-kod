#!/usr/bin/env python3
"""Снимок комплектов модели из карточек магазина: python3 scripts/magnitoly/snyat.py toyota camry [регулярка адреса] → data/magnitoly/<модель>-tovary.json
Обновить цены у всех снятых моделей: python3 scripts/magnitoly/snyat.py --obnovit"""
import datetime, html, json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

R = pathlib.Path(__file__).resolve().parents[2]
SITE = 'https://teyes-sibir.ru'


def curl(u):
    return subprocess.run(['curl', '-sfL', '-m', '30', u], capture_output=True, text=True, errors='ignore').stdout


def pamyat(s):
    """Варианты памяти из выбора в карточке: «Память 6+64Gb 8+128Gb» → 6/64 или 8/128 ГБ."""
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', '', s, flags=re.S))))
    m = re.search(r'(?:Память|Модель) ((?:\d+\+\d+ ?Gb ?)+)', t)
    return ' или '.join(sorted(re.findall(r'\d+\+\d+', m[1]), key=lambda x: int(x.split('+')[0]))).replace('+', '/') + ' ГБ' if m else ''


def kartochka(u):
    s = curl(u)
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        d = json.loads(j)
        for x in d.get('@graph', [d]):
            if x.get('@type') == 'Product':
                o = x['offers'][0] if isinstance(x['offers'], list) else x['offers']
                cena = o.get('price') or o.get('lowPrice')
                img = x.get('image') or []
                return dict(put=u.replace(SITE, ''), imya=x['name'], cena=int(float(cena)), ot=bool(o.get('highPrice')),
                            est='InStock' in o.get('availability', ''), pam=pamyat(s), foto=(img if isinstance(img, list) else [img])[:1],
                            bez_ramki=bool(re.search(r'рамка[^.<]{0,80}не вход', s, re.I)))
    raise SystemExit(f'нет цены: {u}')   # пропуск комплекта молча = неверное «от» на странице


LINEJKI = {'CC2': 'teyes-cc2', 'CC3 2K': 'teyes-cc3-2k', 'CC4L': 'teyes-cc4l', 'CC4 Pro': 'teyes-cc4-pro', 'CC4 12,3': 'teyes-cc4-12-3'}


def linejki():
    """Цены самих магнитол без рамки – для машин, на которые в магазине нет готового комплекта."""
    t = {n: kartochka(f'{SITE}/store/catalog_teyes/{u}') for n, u in LINEJKI.items()}
    assert all(x['est'] for x in t.values()), 'линейки нет в наличии – цену «от» на неё не ставим'
    return t


def zapisat(f, t):
    f.write_text(json.dumps(dict(snyato=str(datetime.date.today()), tovary=t), ensure_ascii=False, indent=1), 'utf-8')
    print(len(t), 'комплектов, без рамки', sum(x['bez_ramki'] for x in t), '→', f.relative_to(R))


if __name__ == '__main__':
    if sys.argv[1:] == ['--obnovit']:
        for f in sorted((R / 'data/magnitoly').glob('*-tovary.json')):
            with ThreadPoolExecutor(6) as p:
                zapisat(f, list(p.map(kartochka, [SITE + t['put'] for t in json.loads(f.read_text('utf-8'))['tovary']])))
        raise SystemExit
    marka, model = sys.argv[1:3]
    reg = sys.argv[3] if len(sys.argv) > 3 else model
    (R / 'data/magnitoly/linejki.json').write_text(json.dumps(dict(snyato=str(datetime.date.today()), linejki=linejki()), ensure_ascii=False, indent=1), 'utf-8')
    us = [u for u in re.findall(r'<loc>([^<]+)', curl(SITE + '/sitemap-store.xml')) if re.search(rf'/store/catalog/(?:{marka})/[^/]*(?:{reg})', u)]
    with ThreadPoolExecutor(6) as p:
        t = list(p.map(kartochka, us))
    assert t, 'комплектов не найдено'
    zapisat(R / f'data/magnitoly/{model}-tovary.json', t)
