#!/usr/bin/env python3
"""Материал для текста одной работы: python3 scripts/raboty/material.py НОМЕР ПАПКА
Работа без keys.json (фото ещё сырые): лист – кадры из smotret с рамками детектора номеров; после закрытия номеров – novye.py.
Печатает запись мастера, кадры, комплекты магазина, страницы модели и работы на сайте; в ПАПКА/<номер>.jpg кладёт лист всех кадров с именами (смотреть глазами)."""
import json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFont

R = pathlib.Path(__file__).resolve().parents[2]
KEYSY = pathlib.Path('~/Sites/teyes-keysy').expanduser()
i, papka = int(sys.argv[1]), pathlib.Path(sys.argv[2])
kj, KADRY = KEYSY / f'out/{i}/keys.json', 'foto'
if kj.exists():
    k = json.loads(kj.read_text('utf-8'))
else:   # новая работа: готовых фото нет, показываем сырые кадры
    KADRY = 'smotret'
    nom = json.loads((KEYSY / f'out/{i}/nomera.json').read_text('utf-8'))
    syr = [dict(file=f.name, alt='сырой кадр, номера детектора: ' + (str([(x['ramka'], x['uverennost']) for x in nom.get(f.name, [])]) or 'нет')) for f in sorted((KEYSY / f'out/{i}/smotret').iterdir()) if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')]
    k = dict(sdelali=dict(shagi=[]), foto=dict(kadry=syr), hero=dict(foto=syr[0]['file'], alt=syr[0]['alt']))
z = next(x for x in json.loads((KEYSY / 'data/reestr.json').read_text('utf-8'))['raboty'] if x['id'] == i)
print(f'№{i} {z["mashina"]} {z["god"]} | дата {z["data_iso"]} | адрес {z["adres"]}\nЗАПИСЬ МАСТЕРА: {z["zapis_mastera"]}\nзапрос: {z["zapros"]} | спрос НСК {z.get("spros_nsk")} РФ {z.get("spros_rf")}')
for n in ('zamechaniya',):
    print('замечания:', z.get(n))
print('проверить (ответа нет, как факт не писать):', k.get('proverit'))
print('старый текст:', ' '.join(str(k.get('otvet', '')).split()))
for x in k.get('sdelali', {}).get('shagi', []):
    print('  –', x['title'], '|', x['text'])
print('старые цены (сверить):', [(x['chto'], x['cena']) for x in k.get('ceny', [])])
print('\nКАДРЫ')
imya = (lambda f: f[:-5]) if KADRY == 'foto' else (lambda f: f)
kadry = {imya(x['file']): x for x in k['foto']['kadry']}
kadry.setdefault(imya(k['hero']['foto']), dict(alt=k['hero']['alt'], podpis=''))
for n, x in kadry.items():
    print(' ', n, '| РИСУНОК' if x.get('illyustraciya') else '', '|', x['alt'], '|', x.get('podpis', ''))
slova = [s for s in re.split(r'[\s_-]+', z['model'].lower()) if s]
P = [p for p in json.loads((R / 'site/src/data/products.json').read_text('utf-8')) if p['path'].startswith('/store/')]
est = [p for p in P if z['marka_slug'] in p['path'] and all(s in re.sub(r'[-_]', ' ', p['path']) or s in p['path'].replace('-', '') for s in slova)]
print(f'\nКОМПЛЕКТЫ МАГАЗИНА ({len(est)}); нет подходящего – линейки /store/catalog_teyes/teyes-cc2, -cc3-2k, -cc4l, -cc4-pro, -cc4-12-3')
for p in sorted(est, key=lambda p: p['path']):
    print(' ', p['path'], p['price'])
vetka = lambda pr: sorted({'/' + str(f.parent.relative_to(R / 'public')) for f in (R / 'public' / pr).glob('**/index.html')})
print('\nСТРАНИЦЫ МОДЕЛИ (kom, ssylki; новые ветки соседнего чата не брать – только что ниже)')
for pr in (f'services/installation_teyes/{z["marka_slug"]}', f'services/alarm_installation/{z["marka_slug"]}', f'multimedia_teyes/{z["marka_slug"]}'):
    print(' ', pr, vetka(pr)[:40])
print('РАБОТЫ НА САЙТЕ о модели:', [u for u in vetka(f'work/{z["marka_slug"]}') if all(s in u for s in slova)][:12])
sh, st = 700, 3
imgs = []
for n in kadry:
    im = Image.open(KEYSY / f'out/{i}/{KADRY}/{n}{".webp" if KADRY == "foto" else ""}').convert('RGB')
    im.thumbnail((sh, 760))
    imgs.append((n, im))
ryady = [imgs[a:a + st] for a in range(0, len(imgs), st)]
vys = [max(im.height for _, im in r) + 34 for r in ryady]
list_ = Image.new('RGB', (sh * st, sum(vys)), 'white')
d, y = ImageDraw.Draw(list_), 0
sf = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
for r, v in zip(ryady, vys):
    for c, (n, im) in enumerate(r):
        list_.paste(im, (c * sh, y + 32))
        d.text((c * sh + 6, y + 5), n[-62:], fill='black', font=sf)
    y += v
papka.mkdir(parents=True, exist_ok=True)
list_.save(papka / f'{i}.jpg', quality=82)
print('\nЛИСТ КАДРОВ:', papka / f'{i}.jpg', list_.size)
