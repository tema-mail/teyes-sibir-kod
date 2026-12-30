#!/usr/bin/env python3
"""Справочник машин для поиска и подбора по авто: site/src/data/cars.json.

  python3 scripts/cars.py [папка public, если копия репо без неё]

Марки и модели – data/magnitoly/modeli-vse.json, страницы моделей – public/services/installation_teyes/<марка>/<модель>.
Кузова с годами («XV70», 2017…) – с teyes-russia: по ним «камри 70» превращается в годы. Имя модели «Mazda 3 / Axela» –
это два написания одной модели.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'public'
PAGES = PUBLIC / 'services/installation_teyes'
OUT = ROOT / 'site/src/data/cars.json'
# марка в справочнике → раздел магазина и папка страниц, если они называются не как марка
SHOP = {'Mercedes-Benz': 'mercedes', 'Land Rover': 'land_rover', 'Great Wall': 'great_wall', 'MG / Roewe': 'mg', 'Lynk & Co': 'lynk', 'Porsche': 'porche'}
# страница модели названа не по справочнику
PAGE = {'Kia K5 / Optima': 'optima-k5', 'Lifan Smily 320': 'smily', 'Lifan Solano 620': 'solano', 'Mazda Mazda 3 / Axela': '3-axela',
        'Mazda Mazda 2 / Demio': 'mazda2-demio', 'Mazda Mazda 5 / Premacy': 'mazda5-premacy', 'Mazda Mazda 6 / Atenza': 'mazda6',
        'Porsche Cayenne': 'cayenne', 'Toyota Land Cruiser Prado': 'prado'}
YEARS = re.compile(r'(19\d\d|20\d\d)\s*(?:(-|–)\s*(19\d\d|20\d\d)|(\+))?')


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def bodies(rows, brand, names):
    """«Toyota Camry V50 2011-2014» → ['V50', 2011, 2014]; «2017+» → до сих пор (0)."""
    out = []
    for row in rows or []:
        m = YEARS.search(row)
        if not m:
            continue
        head = re.sub(r'\([^)]*\)', ' ', row[:m.start()])
        for word in [*brand.split(), *(w for n in names for w in n.split())]:
            head = re.sub(rf'(?<![\w-]){re.escape(word)}(?![\w-])', ' ', head, flags=re.I)
        body = ' '.join(w for w in re.findall(r'[A-Za-z]*\d+[A-Za-z]*', head) if len(w) > 1)
        out.append([body, int(m[1]), 0 if m[4] else int(m[3] or m[1])])
    return out


def main():
    products = json.loads((ROOT / 'site/src/data/products.json').read_text('utf-8'))
    shop = {p['section']: p['brand'] for p in products}
    pages = {d.name: {x.name for x in d.iterdir() if (x / 'index.html').exists()} for d in PAGES.iterdir() if d.is_dir()} if PAGES.exists() else sys.exit(f'нет {PAGES}')
    brands, lost = {}, set()
    for m in json.loads((ROOT / 'data/magnitoly/modeli-vse.json').read_text('utf-8'))['modeli']:
        brand = m['marka']
        key = SHOP.get(brand) or slug(brand)
        section = next((s for s in shop if re.sub(r'[^a-z0-9]', '', s) == re.sub(r'[^a-z0-9]', '', key)), '')
        folder = next((f for f in pages if re.sub(r'[^a-z0-9]', '', f) in (re.sub(r'[^a-z0-9]', '', key), slug(brand).replace('-', ''))), '')
        if not section:
            lost.add(brand)
        names = [n.strip() for n in m['model'].split(' / ')]
        found = next((s for s in (slug(m['model']), *(slug(n) for n in names), *(slug(brand + ' ' + n) for n in names)) if s in pages.get(folder, ())), '') or PAGE.get(f"{brand} {m['model']}", '')
        b = brands.setdefault(brand, {'name': brand, 'section': section, 'page': f'/services/installation_teyes/{folder}/' if folder else '', 'models': []})
        b['models'].append({'names': names, **({'page': b['page'] + found + '/'} if found else {}),
                            **({'bodies': x} if (x := bodies(m.get('teyes_russia'), brand, names)) else {})})
    have = {b['section'] for b in brands.values()}
    for section, name in shop.items():  # марка в магазине есть, в справочнике нет – без моделей, но искать её можно
        if section not in have and section not in ('accessories', 'teyes', 'camera', 'catalog'):
            brands[name] = {'name': name, 'section': section, 'page': '', 'models': []}
    OUT.write_text(json.dumps(list(brands.values()), ensure_ascii=False, separators=(',', ':')) + '\n', 'utf-8')
    n = sum(len(b['models']) for b in brands.values())
    linked = sum('page' in m for b in brands.values() for m in b['models'])
    print(f'марок {len(brands)}, моделей {n}, со страницей {linked} из {sum(map(len, pages.values()))}; без раздела в магазине: {sorted(lost)}')


if __name__ == '__main__':
    main()
