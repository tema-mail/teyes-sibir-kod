#!/usr/bin/env python3
"""python3 scripts/signalizacii/snyat_starline.py <папка съёма> – обновить ~/Documents/StarLine-база из свежего съёма crawl.py.

Съём: python3 ~/Documents/StarLine-база/crawl.py <папка> (в ней заранее папка cars, ≈25 минут). Старые файлы – с датой рядом.
Обход и запуск – лучший ответ по всем вариантам подключения карточки: так собран слепок 25.10.2026 (сверено 26.12.2026).
"""
import collections, datetime, json, os, pathlib, shutil, sys
D, B = pathlib.Path(sys.argv[1]), pathlib.Path(os.path.expanduser('~/Documents/StarLine-база'))
W = ['undefined', 'missing', 'presented']
idx, est = json.load(open(D / 'cars_index.json')), json.load(open(B / 'cars_index.json'))
rows, bylo = [], {c['id']: r for c, r in zip(est, json.load(open(B / 'rows.json')))}


def obhodi(o, f):
    if isinstance(o, dict):
        if 'name' in o and o.get('value') in W:
            f.setdefault(o['name'], []).append(W.index(o['value']))
        for v in o.values():
            obhodi(v, f)
    elif isinstance(o, list):
        for v in o:
            obhodi(v, f)


izm, net = [], []
for c in idx:
    p, f = D / 'cars' / f"{c['id']}.json", {}
    if p.exists():
        obhodi(json.load(open(p)), f)
    else:
        net.append(c['fullname'])
    luch = lambda n: W[max(f.get(n, [0]))]
    r = dict(b=c['brand'], n=c['name'], p=c['period'], e=c['equipment'] or '', immo=luch('Обход штатного иммобилайзера'), start=luch('Запуск двигателя'))
    b = bylo.get(c['id'])
    r.update({k: (b or {}).get(k) for k in ('two_can', 'ign', 'steer', 'diag')})  # эти поля страницам не нужны, у новых машин пусто
    if b is None or b['immo'] != r['immo']:
        izm.append((r['b'], r['n'], r['p'], r['e'], b and b['immo'], r['immo']))
    rows.append(r)
print(f'карточек {len(idx)}, без ответа {len(net)}, изменилось и добавилось {len(izm)}')
print(collections.Counter((a, b) for *_, a, b in izm))
for x in izm:
    print('  ', *x)
if net:
    sys.exit(f'съём неполный: {net[:10]}')
d = datetime.date.fromtimestamp((B / 'rows.json').stat().st_mtime).isoformat()
for n, x in (('cars_index', idx), ('rows', rows)):
    shutil.copy2(B / f'{n}.json', B / f'{n}-{d}.json')
    (B / f'{n}.json').write_text(json.dumps(x, ensure_ascii=False), 'utf-8')
print('база обновлена, прежняя – с датой', d)
