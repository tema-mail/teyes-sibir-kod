"""Дерево страниц сайта для кабинета («Страницы сайта» и «Товары» в admin.teyes-sibir.ru).

Решение Артёма 15.12.2026: разделы как по карте сайта – Главная отдельно, дальше сворачиваемые Сервис (услуги),
Магазин (каталоги и товары; марки – каталоги второго порядка внутри «Комплектов Teyes»), Блог, Наши работы,
Компания, Юридические, Технические. Каталоги показываются все, даже без товаров.

Скелет – меню сайта data/menu.json (его же видит посетитель). Остальные страницы подвешиваются по адресу к самому
глубокому узлу, чей адрес – начало их адреса; работы – по марке. Пишет boevaya.py в site/dist/admin/stranitsy.json:
файл уходит только в кабинет (за входом), на публичный сайт – нет.
Узел: {"n": имя, "u": адрес или null (группа), "k": сущность, "c": [дети]}; у товара ещё id, img, price, hidden.
"""
from __future__ import annotations

import json
import re

TOP = [('Главная', '/'), ('Сервис', '/services'), ('Магазин', '/store'), ('Блог', '/blog'), ('Наши работы', '/works'),
       ('Компания', None), ('Юридические', None), ('Технические', None)]
COMPANY = {'/contacts': 'Контакты', '/reviews': 'Отзывы', '/faq': 'Вопросы и ответы', '/certificates': 'Сертификаты'}
LEGAL = {'/politica': 'Политика конфиденциальности', '/oferta': 'Договор оферты', '/neoferta': 'Не является офертой'}
TECH = {'/order': 'Оформление заказа', '/favorites': 'Избранное', '/thankpage': 'Спасибо за заявку'}
# страницы Сервиса вне /services: к какому пункту меню их вешать (по началу адреса)
SERVICE_ALIAS = {'/multimedia_teyes': '/services/installation_teyes', '/atermal': '/tinting'}
WORKS_PREFIX = ('/works', '/work', '/nashi-raboty', '/teyes_cc3l4')
TAIL = re.compile(r'\s*[|—–-]\s*(teyes sibir|тиайс сибирь)\s*/?\s*$', re.I)
# короткие и неочевидные написания марок в адресах работ (cc4pro_lexus_rx350 → lexus)
BRAND_ALIAS = {'mercedes-benz': 'mercedes', 'benz': 'mercedes', 'vw': 'volkswagen', 'land_rover': 'landrover',
               'landrover': 'landrover', 'great_wall': 'greatwall', 'porshe': 'porsche', 'porche': 'porsche',
               'prado': 'toyota', 'camry': 'toyota', 'rav4': 'toyota', 'crown': 'toyota', 'hondavezel': 'honda',
               'infinity': 'infiniti', 'schoda': 'skoda', 'porsche': 'porsche', 'tank-': 'tank', 'tank_': 'tank',
               'lynk': 'lynk', 'scion': 'scion'}
BRAND_NAME = {'lynk': 'Lynk & Co', 'tank': 'Tank', 'scion': 'Scion', 'porsche': 'Porsche', 'infiniti': 'Infiniti'}


def clean(path: str) -> str:
    p = re.sub(r'^/teyes-sibir-kod', '', path or '').split('?')[0]
    return '/' + p.strip('/') if p.strip('/') else '/'


def name_of(title: str, h1: str) -> str:
    n = (h1 or '').strip() or TAIL.sub('', (title or '').strip())
    return re.sub(r'\s+', ' ', n)[:140] or '(без названия)'


def node(n, u=None, k='Раздел'):
    return {'n': n, 'u': u, 'k': k, 'c': []}


def from_menu(items, parent, index, kind):
    """Пункты меню → узлы. Пункт с адресом родителя не дублируется: его дети переходят к родителю."""
    for it in items or []:
        u = clean(it['url']) if it.get('url') else None
        kids = it.get('items') or []
        if u and u == parent['u'] or u in index or u == '/store':
            from_menu(kids, index.get(u, parent), index, kind)
            continue
        nd = node(it.get('title') or '', u, kind if u else 'Раздел')
        parent['c'].append(nd)
        if u:
            index[u] = nd
        from_menu(kids, nd, index, kind)


def menu_section(menu, key):
    """data/menu.json → общий вид {title, url, items}: раздел меню → группы → пункты (у группы адреса может не быть)."""
    def item(i):
        return {'title': i.get('name') or i.get('title'), 'url': i.get('href'), 'items': [item(x) for x in i.get('items', [])]}
    out = []
    for sec in menu.get('menus', {}).get(key, {}).get('sections', []):
        groups = [{'title': g.get('name'), 'url': g.get('href'), 'items': [item(x) for x in g.get('items', [])]}
                  for g in sec.get('groups', [])]
        out.append({'title': sec.get('title'), 'url': sec.get('href'), 'items': groups})
    return out


def brand_of(path: str, brands: dict[str, str]) -> str | None:
    """Марка по адресу: из найденных – та, что стоит раньше (/teyes_ux_one_toyota_raize_daihatsu_rocky → toyota)."""
    low = (path or '').lower()
    flat = low.replace('-', '').replace('_', '')
    parts = [x for x in re.split(r'[/_\-]+', low) if x]
    found = []
    for alias, slug in BRAND_ALIAS.items():
        if alias in low:
            found.append((low.index(alias), slug))
    for slug in brands:
        if slug in parts:
            found.append((low.index(slug), slug))
        elif len(slug) > 3 and slug in flat:
            found.append((flat.index(slug) + 0.5, slug))
    return min(found)[1] if found else None


def build(pages: dict[str, tuple[str, str]], products: list[dict], menu) -> list[dict]:
    """pages: адрес → (title, h1) живых страниц; products – все товары (скрытые тоже); menu – data/menu.json."""
    tops = {n: node(n, u, 'Главная' if u == '/' else 'Хаб' if u else 'Раздел') for n, u in TOP}
    index = {u: tops[n] for n, u in TOP if u}
    from_menu(menu_section(menu, 'services'), tops['Сервис'], index, 'Услуга')
    from_menu(menu_section(menu, 'store'), tops['Магазин'], index, 'Каталог')
    for u, n in COMPANY.items():
        tops['Компания']['c'].append(node(n, u, 'Страница'))
    for u, n in LEGAL.items():
        tops['Юридические']['c'].append(node(n, u, 'Юридическая'))
    for u, n in TECH.items():
        tops['Технические']['c'].append(node(n, u, 'Техническая'))
    placed = {u for u in index} | set(COMPANY) | set(LEGAL) | set(TECH)
    # имена пунктов меню, которых нет среди живых страниц, оставляем: каталог показывается и пустым
    for u, nd in index.items():
        if u in pages and nd['k'] != 'Главная' and not nd['n']:
            nd['n'] = name_of(*pages[u])

    store_brands = {u.rsplit('/', 1)[1]: nd['n'] for u, nd in index.items() if re.fullmatch(r'/store/catalog/[^/]+', u)}
    works_brands = dict(store_brands)
    works_brands.update({u.rsplit('/', 1)[1]: name_of(*pages[u]) for u in pages if re.fullmatch(r'/works/[^/]+', u)})
    brand_nodes: dict[str, dict] = {}

    def works_brand(slug):
        if slug not in brand_nodes:
            nm = 'Другие марки' if slug == 'другие' else store_brands.get(slug) or BRAND_NAME.get(slug) or slug.replace('_', ' ').title()
            brand_nodes[slug] = node(nm, None, 'Раздел')
            tops['Наши работы']['c'].append(brand_nodes[slug])
        return brand_nodes[slug]

    def parent_by_prefix(u):
        if u in SERVICE_ALIAS:
            return index.get(SERVICE_ALIAS[u])
        probe = u
        while probe.count('/') > 1:
            probe = probe.rsplit('/', 1)[0]
            if probe in index:
                return index[probe]
            if probe in SERVICE_ALIAS:
                return index.get(SERVICE_ALIAS[probe])
        return None

    prod_by_path = {clean(p['path']): p for p in products}
    for u in sorted(set(pages) | set(prod_by_path), key=lambda x: (x.count('/'), x)):
        if u in placed:
            continue
        placed.add(u)
        p = prod_by_path.get(u)
        nm = name_of(*pages[u]) if u in pages else (p['title'] if p else u)
        if p:
            nd = node(p['title'], u, 'Карточка товара')
            nd.update(id=p['id'], img=(p.get('images') or [''])[0], price=min_price(p), f=len(p.get('editions') or []) > 1, hidden=bool(p.get('hidden')) or u not in pages)
        else:
            nd = node(nm, u, 'Страница')
        if u.startswith('/blog'):
            nd['k'] = 'Статья'
            tops['Блог']['c'].append(nd)
        elif u.startswith(WORKS_PREFIX) or not u.startswith(('/store', '/services', '/multimedia_teyes')) and u.count('/') == 1 \
                and (brand_of(u, works_brands) or 'teyes' in u or 'установка' in nm.lower()):
            m = re.match(r'^/(?:works|work|nashi-raboty)/([^/]+)/', u + '/')
            slug = m.group(1) if m else None
            if slug not in works_brands:
                slug = brand_of(slug or u, works_brands) or brand_of(u, works_brands) or 'другие'
            slug = BRAND_ALIAS.get(slug, slug)
            hub = re.fullmatch(r'/(?:works|work|nashi-raboty)/([^/]+)', u)
            nd['k'] = 'Хаб' if hub and hub.group(1) in works_brands else 'Работа'
            if u in ('/work', '/nashi-raboty'):
                nd['k'] = 'Хаб'
                tops['Наши работы']['c'].append(nd)
                continue
            works_brand(slug)['c'].append(nd)
        else:
            par = parent_by_prefix(u)
            if par is None:
                par = tops['Сервис'] if u.startswith('/services') else tops['Технические']
                if par is tops['Технические']:
                    nd['k'] = 'Не разобрано'
            if p is None and par is not tops['Технические']:
                nd['k'] = 'Каталог' if u.startswith('/store') else 'Услуга'
            if p is not None and re.fullmatch(r'/store/catalog/[^/]+', u) and '/store/catalog' in index:
                par = group(index['/store/catalog'], 'Без марки')
            elif p is None and re.fullmatch(r'/store/catalog/\d+-[^/]+', u) and '/store/catalog' in index:
                par = group(index['/store/catalog'], 'Старые разделы Tilda')
            elif p is None and re.fullmatch(r'/store/catalog/[^/]+', u) and '/store/catalog' in index:
                par = group(index['/store/catalog'], 'Другие')  # марка, которой нет в меню сайта
                nd['n'] = re.sub(r'^Штатные магнитолы Teyes\s+', '', nd['n'])
            par['c'].append(nd)
            index[u] = nd
    for nd in brand_nodes.values():
        nd['c'].sort(key=lambda x: (x['k'] != 'Хаб', x['n']))
        hub = next((x for x in nd['c'] if x['k'] == 'Хаб' and x['u'].startswith('/works/')), None)
        if hub:
            nd['u'], nd['k'] = hub['u'], 'Хаб'
            nd['c'].remove(hub)
    tops['Наши работы']['c'].sort(key=lambda x: (bool(x['c']) or x['u'] is None, x['n'] == 'Другие марки', x['n'].lower()))
    return [tops[n] for n, _ in TOP]


def group(catalog: dict, name: str) -> dict:
    """Группа без адреса внутри каталога. «Комплекты Teyes» – выбор марки, своих товаров там нет: товары без марки
    и старые разделы Tilda (/store/catalog/<номер>-<имя>) – отдельными группами."""
    for c in catalog['c']:
        if c['u'] is None and c['n'] == name:
            return c
    g = node(name)
    catalog['c'].append(g)
    return g


def min_price(p: dict) -> int:
    prices = [e.get('price') or p.get('price') or 0 for e in p.get('editions') or []] or [p.get('price') or 0]
    return min(x for x in prices if x is not None)


def walk(tree):
    for nd in tree:
        yield nd
        yield from walk(nd['c'])


def write(dst, pages, products, menu) -> dict:
    tree = build(pages, products, menu)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(tree, ensure_ascii=False, separators=(',', ':')), 'utf-8')
    nodes = list(walk(tree))
    return {'узлов': len(nodes), 'не разобрано': [n['u'] for n in nodes if n['k'] == 'Не разобрано']}
