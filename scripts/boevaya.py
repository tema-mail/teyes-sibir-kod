#!/usr/bin/env python3
"""Боевая сборка teyes-sibir.ru для своего сервера (Beget) из копии public/ и страниц на коде site/dist.

  cd site && PUBLIC_BASE=/ npm run build && cd .. && python3 scripts/boevaya.py

Пишет boevoy/ (в git не идёт) и deploy/redirects.map. Копия на GitHub Pages не меняется: она остаётся
закрытой от поиска, а боевая версия:
- живёт в корне домена: адреса /teyes-sibir-kod/… → /…, tema-mail.github.io → teyes-sibir.ru;
- открыта для поиска: meta robots noindex снят, robots.txt, sitemap.xml, 404.html, llms.txt;
- с Метрикой 99532918 (вебвизор, цели форм Tilda через window.mainMetrikaId); статистика Tilda не возвращается;
- ссылки на старые адреса (меню /teyes, /signaling…) ведут сразу на живую страницу, без редиректа;
- без мусора Tilda: служебные блоки, тестовые страницы, дубли – их адреса уходят в 301 (redirects.map);
- у разделов «Наши работы» по маркам свой title и description (на Tilda у 13 марок стояло «Subaru»);
- canonical есть у каждой страницы.
HTML хранится сжатым (index.html.gz + пустой index.html для try_files): nginx gzip_static always + gunzip.
"""
import csv, gzip, hashlib, html, json, pathlib, re, shutil, sys, urllib.parse

import foto_sborki

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB, DIST, OUT = ROOT / 'public', ROOT / 'site/dist', ROOT / 'boevoy'
KARTA = ROOT / 'data/karta.csv'  # карта адресов Tilda → код (без колонок Метрики: репо публичный)
MAP = ROOT / 'deploy/redirects.map'
SITE = 'https://teyes-sibir.ru'
TEXT = {'.html', '.js', '.css', '.json', '.xml', '.txt', '.webmanifest', '.svg'}

METRIKA = ('<!-- Yandex.Metrika counter 99532918 --><script type="text/javascript">setTimeout(function(){(function(m,e,t,r,i,k,a)'
           '{m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();k=e.createElement(t),'
           'a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,"script",'
           '"https://mc.yandex.ru/metrika/tag.js","ym");window.mainMetrikaId=\'99532918\';ym(window.mainMetrikaId,"init",'
           '{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true,ecommerce:"dataLayer"});},2000);</script>'
           '<noscript><div><img src="https://mc.yandex.ru/watch/99532918" style="position:absolute; left:-9999px;" alt="" />'
           '</div></noscript><!-- /Yandex.Metrika counter -->')

# Мусор Tilda (разбор 01.11.2026, ~/Sites/seo-razbory/teyes-sibir-migraciya-b384ad87): не выкладываем.
# Цель – куда 301; None – отдать 404 (служебные куски страниц, которых человек не должен видеть).
JUNK = {
    '/heder': None, '/footer': None, '/footertv': None, '/fail': None, '/pageerror': None, '/contactsold': '/contacts',
    '/admin': None,  # редактор копии на GitHub; на боевом домене не нужен
    '/test': '/toyota_tundra_teyes_cc3_2k',  # тестовая страница – копия Tundra
    '/multimedia_teyes/toyota/tundra': '/multimedia_teyes/toyota/toyota_tundra',  # дубль модели
    '/peugeot_4008_teyes_cc4_pro': '/teyes_cc4_pro_360_infiniti_qx80',  # по адресу Peugeot – текст про QX80
    '/work/toyota/pa4730g8h1-ustanovka-teyes-cc4-pro-v-toyota-land-cr': '/installing_teyescc4pro_toyotalandcruiser200',
    '/work/toyota/dm7u1on511-ustanovka-teyes-cc4-pro-v-toyota-highlan': '/teyes_cc4pro_toyota_highlander_novosibirsk',
    '/work': '/works',
    # битые ссылки в текстах Tilda
    '/multimedia_teyes/nissan/x-trail': '/multimedia_teyes/nissan/nissan_xtrail',  # две одинаковые страницы X-Trail
    '/store/closers': '/services/closers',  # раздел без товаров снят с сайта (Артём 30.12.2026); услуга осталась
    '/work/infinity': '/works/infiniti', '/teyes_cc3_2k_honda_accordl': '/teyes_cc3_2k_honda_accord', '/portfolio': '/works',
}
# Скрытая UTM (правило 30.10.2026, Артём 14.12: «UTM на все источники, чтобы понимать, откуда приходят люди»): на чужой
# площадке ставим чистый адрес /go/<площадка>/, он ведёт 301 на страницу с меткой. Подписи меток в заявках – attribution.ts
# (UTM_LABELS), в «Метрике и каналах» кабинета – seo_admin/providers/metrika.py (UTM_CHANNELS): список держать одинаковым.
GO = {
    'yandex-karty': ('yandex_maps', 'maps'), '2gis': ('2gis', 'maps'), 'google-karty': ('google_maps', 'maps'),
    'avito': ('avito', 'classified'), 'vk': ('vk', 'social'), 'telegram': ('telegram', 'social'),
    'instagram': ('instagram', 'social'), 'dzen': ('dzen', 'social'), 'drive2': ('drive2', 'social'),
    'youtube': ('youtube', 'social'),
}
WHOLE = {'/admin'}  # эти папки убираются целиком, у остальных мусорных адресов – только сама страница
# разделы работ по маркам: /work/<марка> дублирует /works/<марка> (там трафик)
WORKS_ALIAS = {'landrover': 'land_rover'}


# Общие строки шапки и подвала страниц Tilda (Артём 29.12.2026: выходим как официальный дилер Teyes). Правим при сборке, а не в тысяче файлов копии.
OBSCHIE = (('Сайт находится в разработке.<br />Предложения', 'Предложения'),
           (">Официальный дилер бренда Teyes в Сибири</div>", '><a href="/certificates" style="color:inherit">Официальный дилер бренда Teyes в Сибири</a></div>'))

# Пункты родного меню Tilda, снятые с сайта (Артём 30.12.2026): те же два раздела убраны из мега-меню (scripts/menu.py).
SNYATO = re.compile(r'<li class="(?:t794__list_item|t-menusub__list-item)[^>]*>\s*<a\b[^>]*\bhref="/store/(?:closers|accessories)/?"[^>]*>[^<]*</a>\s*</li>')


def low(p):
    return (p.split('?')[0].split('#')[0].rstrip('/') or '/').lower()


def page_path(f, base):
    rel = f.parent.relative_to(base).as_posix()
    return '/' if rel == '.' else '/' + rel


def redirects():
    red = {}
    # Правила пишутся без учёта регистра (~*): 301 для /multimedia_teyes/Toyota/yaris (на Tilda 404) перехватывал живую
    # /multimedia_teyes/toyota/yaris (сверка 13.12.2026). Вариант адреса с другим регистром живой страницы не уводим –
    # его ведёт на свою страницу второе правило карты (по регистру).
    live = {low(page_path(f, OUT)) for f in OUT.rglob('index.html')}
    with open(KARTA, encoding='utf-8-sig') as fh:
        for r in csv.DictReader(fh, delimiter=';'):
            a = r['Адрес Tilda']
            if a != low(a) and low(a) in live:
                continue
            if r['Действие'].startswith('301') and r['Адрес на коде / цель']:
                red[low(a)] = r['Адрес на коде / цель']
    for k, v in JUNK.items():
        if v:
            red[low(k)] = v
    for slug, (src, medium) in GO.items():
        red[f'/go/{slug}'] = f'/?utm_source={src}&utm_medium={medium}&utm_campaign=profile'
    for d in sorted((OUT / 'work').glob('*/index.html')):
        brand = d.parent.name
        target = f'/works/{WORKS_ALIAS.get(brand, brand)}'
        if (OUT / target.lstrip('/') / 'index.html').exists():
            red[f'/work/{brand}'] = target
    # цель – прежний адрес карточки (/…/tproduct/<номер>-…, до ЧПУ 15.12.2026): сразу на карточку, без второго 301
    for k, v in red.items():
        tp = re.search(r'/tproduct/(\d+)', v)
        if tp and tp.group(1) in PID:
            red[k] = PID[tp.group(1)]
    # цепочки 301→301 сворачиваем в один переход
    for k in list(red):
        seen, t = {k}, red[k]
        while low(t) in red and low(t) not in seen:
            seen.add(low(t))
            t = red[low(t)]
        red[k] = t
    return {k: v for k, v in red.items() if low(v) != k}


def rebase(text, js=False):
    text = text.replace('https://tema-mail.github.io/teyes-sibir-kod', SITE)
    if js:  # в скриптах – только адреса в кавычках: голый /teyes-sibir-kod бывает частью регулярки (Lead: /^\/teyes-sibir-kod/)
        return re.sub(r'(["\'`])/teyes-sibir-kod(?=/)', r'\1', text)
    text = re.sub(r'\\/teyes-sibir-kod(?=\\/)', '', text)
    text = re.sub(r'/teyes-sibir-kod(?=/)', '', text)
    return re.sub(r'/teyes-sibir-kod(?=["\'?#)\s])', '/', text)


ZAKRYTO = '<!--rabota-zakryta-->'  # метка ставится и снимается в scripts/raboty/sborka.py
KADRY = {}
RABOTY = set()  # адреса работ нового вида, вышедших в поиск (заполняет main)
A_HREF = re.compile(r'(<a\b[^>]*?\bhref=)(["\'])(.*?)\2', re.S)
# личное покупателя: не в карту сайта (в robots.txt – ниже, списком)
LICHNOE = ('/order', '/favorites', '/thankpage', '/cart', '/compare', '/account')
ROBOTS = re.compile(r'<meta\s+name=["\'](?:robots|googlebot)["\'][^>]*>\s*', re.I)


PID = {}  # номер товара Tilda → адрес карточки на коде (заполняет main)
TPRODUCT = re.compile(r'^(?:/[\w-]+)*/tproduct/(\d+)')
WORKS_OLD = re.compile(r'^/works[_/]\s*([^/?#]+)$')  # старые ссылки в текстах: /works_Lexus, /works/Mercedes-Benz


def fix_links(text, red):
    def sub(m):
        url = html.unescape(m.group(3))
        path = url[len(SITE):] if url.startswith(SITE) else url if url.startswith('/') else None
        if path is None:
            return m.group(0)
        t = red.get(low(path))
        if not t and len(path) > 1 and re.match(r'^/[^?#]*/(?=$|[?#])', path) and not re.search(r'\.\w+/?$', path.split('?')[0]):
            t = re.sub(r'/(?=$|[?#])', '', path, count=1)
        cand = t or path  # старые ссылки бывают со слэшем на конце: правило выше уже срезало его
        tp = TPRODUCT.match(cand)
        if tp and not (OUT / cand.split('?')[0].lstrip('/') / 'index.html').exists():
            # старые карточки до переезда магазина (/catalog_teyes/tproduct/…): та же карточка по номеру или магазин
            t = PID.get(tp.group(1), '/store')
            red.setdefault(low(cand), t)
        wo = WORKS_OLD.match(urllib.parse.unquote(path))
        if not t and wo and not (OUT / path.lstrip('/') / 'index.html').exists():
            brand = re.sub(r'\s+', '_', wo.group(1).strip().lower()).replace('-benz', '')
            brand = {'land_rover': 'land_rover', 'renault_logan': 'renault'}.get(brand, brand)
            t = f'/works/{brand}' if (OUT / 'works' / brand / 'index.html').exists() else '/works'
            red[low(path)] = t
        return f'{m.group(1)}{m.group(2)}{t}{m.group(2)}' if t else m.group(0)
    return A_HREF.sub(sub, text)


def works_title(path, text):
    """Разделы по маркам: на Tilda у многих title и description от чужой марки («…на Subaru»). Марка – из H1."""
    works, hub = re.match(r'^/works/([^/]+)$', path), re.match(r'^/multimedia_teyes/([^/]+)$', path)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
    if not (works or hub) or not h1:
        return text
    brand = re.sub(r'<[^>]+>|\s+', ' ', h1.group(1))
    brand = re.sub(r'Наши работы|Замена мультимедиа и русификация', '', brand).strip()
    if not brand or len(brand) > 30:
        return text
    if works:
        title = f'Установка Teyes на {brand} в Новосибирске – наши работы Teyes Sibir'
        desc = f'Наши работы по {brand} в Новосибирске: установка Android-магнитол Teyes, камер и сигнализаций. Фото до и после, что ставили и что сохранили.'
    else:
        title = f'Магнитола Teyes на {brand} в Новосибирске – подбор и установка'
        desc = f'Подбор и установка Android-магнитол Teyes на {brand} в Новосибирске: модели и поколения, рамка, что сохраняется из штатного. Пришлите фото панели – подберём.'
    text = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', text, count=1, flags=re.S)
    for attr in ('description', 'og:description'):
        text = re.sub(rf'(<meta\s+(?:name|property)="{attr}"\s+content=")[^"]*', lambda x: x.group(1) + html.escape(desc), text)
    return re.sub(r'(<meta\s+property="og:title"\s+content=")[^"]*', lambda x: x.group(1) + html.escape(title), text)


def main():
    if not DIST.exists() or '/teyes-sibir-kod/_astro' in (DIST / 'store/index.html').read_text('utf-8'):
        sys.exit('site/dist собран для GitHub Pages – сначала: cd site && PUBLIC_BASE=/ npm run build')
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(PUB, OUT, ignore=shutil.ignore_patterns('.site-dist.txt', '.nojekyll'))
    old = (PUB / '.site-dist.txt').read_text('utf-8').splitlines() if (PUB / '.site-dist.txt').exists() else []
    for rel in old:  # прошлая заливка страниц на коде – убрать, свежая ниже
        if rel and '..' not in rel.split('/'):
            (OUT / rel).unlink(missing_ok=True)
    shutil.copytree(DIST, OUT, dirs_exist_ok=True)
    shutil.rmtree(OUT / 'server', ignore_errors=True)  # каталог и правила для сервера магазина – не страницы сайта
    # модуль источника заявки по постоянному адресу: страницы Tilda грузят его из мега-меню (как scripts/overlay.py)
    chunks = sorted((DIST / '_astro').glob('attribution.*.js'))
    if len(chunks) != 1:
        sys.exit(f'ожидался один модуль attribution в site/dist/_astro, найдено {len(chunks)}')
    # модуль один файлом: в нём и отправка заявок форм Tilda (свой приёмник) – импорт соседнего чанка с /assets/ не найдётся
    if re.search(r'(?:^|[;}\s])import[\s{*("\'`]|from\s*["\'`]', chunks[0].read_text('utf-8')):
        sys.exit(f'{chunks[0].name} импортирует другие модули – страницы Tilda получат его без них; заявки форм Tilda не уйдут')
    shutil.copyfile(chunks[0], OUT / 'assets' / 'lead-attribution.js')
    # /assets/ кэшируется на 30 дней, адреса постоянные: без метки сборки вернувшийся посетитель получит старый модуль заявок
    # (14.12.2026: старый модуль слал формы Tilda в Tilda). Метка – в адресе мега-меню (в HTML) и модуля (в мега-меню).
    ver = hashlib.sha256(chunks[0].read_bytes() + (OUT / 'assets/menu/megamenu.js').read_bytes()).hexdigest()[:10]
    def drop(path):  # убрать только саму страницу: внутри папки могут жить другие (/work → /work/bmw/<работа>)
        if path in WHOLE:
            shutil.rmtree(OUT / path.lstrip('/'), ignore_errors=True)
        else:
            (OUT / path.lstrip('/') / 'index.html').unlink(missing_ok=True)
    for k in JUNK:
        drop(k)
    # номер товара Tilda → адрес карточки: с 15.12.2026 карточки на ЧПУ (/store/catalog/<марка>/<имя>), номера в адресе
    # нет – берём из данных товаров. Старые ссылки со страниц и адреса /…/tproduct/<номер>-… ведут на новую карточку.
    for p in json.loads((ROOT / 'site/src/data/products.json').read_text(encoding='utf-8')):
        if (OUT / p['path'].lstrip('/') / 'index.html').exists():
            PID[p['id']] = p['path']
    # удалённые дубли (15.12.2026, оставлен самый дешёвый): старый номер ведёт на оставшуюся карточку
    for drop_id, keep_id in json.loads((ROOT / 'data/dubli.json').read_text(encoding='utf-8')).items():
        if keep_id in PID:
            PID[drop_id] = PID[keep_id]
    red = redirects()
    for k in red:  # страница-дубль, у которой есть 301, не выкладывается
        if k.startswith('/work/') and k.count('/') == 2:
            drop(k)

    pages, stat = [], {'metrika': 0, 'canonical': 0, 'links': 0, 'works': 0, 'obschie': 0, 'menu': 0}
    heads = {}  # адрес → (title, h1): дерево страниц для кабинета (derevo_stranits.py)
    for f in sorted(OUT.rglob('*')):
        if not f.is_file() or f.suffix not in TEXT:
            continue
        text = f.read_text('utf-8', errors='surrogateescape')
        new = rebase(text, js=f.suffix == '.js')
        if f.name == 'megamenu.js':
            if "'../lead-attribution.js'" not in new:
                sys.exit('megamenu.js: не найден адрес модуля заявок – метка сборки не поставлена')
            new = new.replace("'../lead-attribution.js'", f"'../lead-attribution.js?v={ver}'")
        new = new.replace('/assets/menu/megamenu.js"', f'/assets/menu/megamenu.js?v={ver}"')
        if f.name == 'index.html':
            path = page_path(f, OUT)
            new = ROBOTS.sub('', new)
            for a, b in OBSCHIE:
                stat['obschie'] += a in new
                new = new.replace(a, b)
            new = re.sub(r'<html(?![^>]*\blang=)', '<html lang="ru"', new, count=1)
            if 't-records' in new:  # поля Tilda 12–13 px: iPhone приближает страницу при касании
                new = new.replace('</head>', '<style>input,select,textarea{font-size:16px!important}</style></head>', 1)
            if 'mc.yandex.ru/metrika' not in new:
                new = new.replace('</body>', METRIKA + '</body>', 1)
                stat['metrika'] += 1
            if 'rel="canonical"' not in new:
                new = re.sub(r'</head>', f'<link rel="canonical" href="{SITE}{path if path == "/" else path}" /></head>', new, count=1)
                stat['canonical'] += 1
            new, n = SNYATO.subn('', new)
            stat['menu'] += n
            before = new
            new = fix_links(new, red)
            stat['links'] += before != new
            w = works_title(path, new)
            stat['works'] += w != new
            new = w
            canon = re.search(r'<link rel="canonical" href="([^"]+)"', new)
            own = not canon or canon.group(1).rstrip('/') == (SITE + path).rstrip('/')
            if ZAKRYTO in new:  # готовая страница ждёт своего дня (scripts/raboty): открывается по адресу, но не для поиска и не в карте
                new = re.sub(r'<head\b[^>]*>', lambda m: m.group(0) + '<meta name="robots" content="noindex" />', new, count=1)
                own = False
            # в карту – только канонические адреса (сверка 14.12: 74 дубля /store/catalog/<номер>-<марка> → /store/catalog/<марка>)
            if own and not path.startswith(LICHNOE):
                pages.append(path)
                if 'data-tm="magnitoly"' in new:   # кадры наших работ – в карту сайта, для поиска по картинкам
                    KADRY[path] = list(dict.fromkeys(re.findall(r'<img src="/?(assets/magnitoly/(?!s-|o-|d-)[\w-]+\.webp)"', new)))
                if 'data-tm="rabota"' in new:
                    RABOTY.add(path)
                t, h = re.search(r'<title>(.*?)</title>', new, re.S), re.search(r'<h1[^>]*>(.*?)</h1>', new, re.S | re.I)
                heads[path.rstrip('/') or '/'] = (html.unescape(re.sub(r'<[^>]+>', ' ', t.group(1))) if t else '',
                                                  html.unescape(re.sub(r'<[^>]+>', ' ', h.group(1))) if h else '')
        if new != text:
            f.write_text(new, 'utf-8', errors='surrogateescape')

    # Карта сайта – теми же тремя файлами, что у Tilda (их адреса знают Вебмастер и GSC): магазин, потоки, остальное.
    def is_feed(p):
        return bool(re.match(r'^/(blog/[^/]+|(work|multimedia_teyes)/[^/]+/[^/]+)$', p))
    groups = {'sitemap-store.xml': [p for p in pages if p.startswith('/store/')],
              'sitemap-feeds.xml': [p for p in pages if not p.startswith('/store/') and is_feed(p)]}
    groups['sitemap.xml'] = [p for p in pages if not p.startswith('/store/') and not is_feed(p)]
    for name, ps in groups.items():
        (OUT / name).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
                                + ''.join(f'<url><loc>{html.escape(SITE + p)}</loc>' + ''.join(f'<image:image><image:loc>{SITE}/{i}</image:loc></image:image>' for i in KADRY.get(p, [])) + '</url>\n' for p in ps)  # lastmod не ставим: одна дата сборки у всех – поисковик перестаёт ей верить
                                + '</urlset>\n', 'utf-8')
    (OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /order\nDisallow: /favorites\nDisallow: /thankpage\nDisallow: /compare\nDisallow: /account\n'
                                    'Disallow: /*?\nAllow: /*.css\nAllow: /*.js\n\n'
                                    + ''.join(f'Sitemap: {SITE}/{n}\n' for n in ('sitemap.xml', 'sitemap-store.xml', 'sitemap-feeds.xml')), 'utf-8')
    (OUT / 'llms.txt').write_text(LLMS + llms_magnitoly(heads) + llms_signalizacii(heads) + llms_raboty(heads), 'utf-8')
    fail = PUB / 'fail/index.html'
    if fail.exists():  # своя страница 404 Tilda – тот же вид сайта
        t = fix_links(rebase(ROBOTS.sub('', fail.read_text('utf-8'))), red)
        (OUT / '404.html').write_text(re.sub(r'<head\b[^>]*>', lambda m: m.group(0) + '<meta name="robots" content="noindex" />', t, count=1), 'utf-8')

    # дерево страниц – только в кабинет (site/dist/admin уходит в admin-ui за входом), в боевую сборку не попадает
    # сбой дерева не роняет выкладку сайта: кабинет покажет «дерево собирается», в журнале – причина
    try:
        import derevo_stranits
        tree = derevo_stranits.write(DIST / 'admin' / 'stranitsy.json', heads,
                                     json.loads((ROOT / 'site/src/data/products.json').read_text(encoding='utf-8')),
                                     json.loads((ROOT / 'data/menu.json').read_text(encoding='utf-8')))
        if tree['не разобрано']:
            print(f'дерево страниц: не разобрано {len(tree["не разобрано"])} – {tree["не разобрано"][:10]}')
    except Exception as e:  # noqa: BLE001 – любая ошибка дерева, сайт важнее
        print(f'::warning::дерево страниц кабинета не собрано: {type(e).__name__}: {e}')
        tree = {'узлов': 0, 'не разобрано': []}

    MAP.parent.mkdir(exist_ok=True)
    with open(MAP, 'w', encoding='utf-8') as fh:
        fh.write('# 301 со старых адресов Tilda и с удалённого мусора. Генерирует scripts/boevaya.py – руками не править.\n')
        # регулярки без учёта регистра: Tilda отдаёт /works/Audi и /works/audi одинаково, nginx $uri регистр различает
        for k, v in sorted(red.items()):
            fh.write(f'"~*^{re.escape(k)}/?$" "{v}";\n')
        # те же страницы с другим регистром (меню Tilda ссылается на /works/Audi, файл – works/audi): 301 на свой адрес
        for d in sorted(OUT.glob('works/*/index.html')) + sorted(OUT.glob('multimedia_teyes/**/index.html')):
            p = page_path(d, OUT)
            e = re.escape(p)
            fh.write(f'"~^(?!{e}/?$)(?i){e}/?$" "{p}";\n')
        # Как Tilda: карточку находит по номеру товара, пост – по адресу поста, с любого старого пути
        # (/catalog_kia/tproduct/<номер>-…, /work/<пост>, /multimedia_teyes/<марка>/<номер>-<старый адрес>).
        # Сверка 13.12.2026: такие адреса в поиске Яндекса и Google, на Tilda 301, на коде были 404.
        # части карты Tilda (sitemap-store-partN, sitemap-feed-<номер>) знают Вебмастер и GSC – ведём на наши файлы
        fh.write('"~^/sitemap-store-part\\d+\\.xml$" "/sitemap-store.xml";\n"~^/sitemap-feed-\\d+\\.xml$" "/sitemap-feeds.xml";\n')
        for uid, p in sorted(PID.items()):
            fh.write(f'"~^(?!{re.escape(p)}/?$)/.*/tproduct/{uid}-" "{p}";\n')
        for d in sorted(OUT.glob('work/*/*/index.html')):
            p = page_path(d, OUT)
            fh.write(f'"~^/work/{re.escape(d.parent.name)}/?$" "{p}";\n')
        for d in sorted(OUT.glob('multimedia_teyes/*/*/index.html')):
            m = re.match(r'([0-9a-z]{10})-', d.parent.name)
            if m:
                p = page_path(d, OUT)
                fh.write(f'"~^(?!{re.escape(p)}/?$)/multimedia_teyes/[^/]+/{m.group(1)}-" "{p}";\n')
    foto_sborki.sdelat(OUT)   # лёгкие копии фото и srcset на всех страницах (Артём 29.12.2026)
    foto_sborki.kartochki(OUT)
    # HTML – сжатым: index.html.gz, а index.html пустой (нужен try_files), отдаёт nginx gzip_static always + gunzip
    raw = gz = 0
    for f in OUT.rglob('*.html'):
        data = f.read_bytes()
        raw += len(data)
        z = gzip.compress(data, 9)
        gz += len(z)
        f.with_name(f.name + '.gz').write_bytes(z)
        f.write_bytes(b'')
    size = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 2**20
    print(f'страниц в sitemap {len(pages)}, 301 в карте {len(red)}, Метрика вставлена {stat["metrika"]}, canonical добавлен {stat["canonical"]},'
          f' страниц с исправленными ссылками {stat["links"]}, разделов работ с новым title {stat["works"]}, общих строк шапки и подвала {stat["obschie"]}, снятых пунктов меню {stat["menu"]},'
          f' узлов в дереве кабинета {tree["узлов"]}')
    print(f'HTML {raw / 2**20:.0f} МБ → сжатым {gz / 2**20:.0f} МБ; вся боевая сборка {size:.0f} МБ')


def llms_magnitoly(heads):
    """Раздел llms.txt про магнитолы Teyes по маркам, моделям и кузовам – из собранных страниц, руками список не ведём."""
    k = '/services/installation_teyes/'
    ps = sorted(p for p in heads if p.startswith(k))
    if not ps:
        return ''
    return ('\n## Магнитолы Teyes по маркам, моделям и кузовам\n'
            'Магнитола Teyes с рамкой от 21 900 ₽, установка от 5 500 ₽, вместе от 27 400 ₽. '
            'На каждой странице – комплекты под кузов и год, цены, замена штатной магнитолы, русификация, наши работы и отзывы.\n'
            + ''.join(f'- [{" ".join(heads[p][1].split())}]({SITE}{p})\n' for p in ps))


def llms_raboty(heads):
    """Раздел llms.txt про работы мастеров нового вида – только открытые для поиска."""
    ps = sorted(p for p in heads if p.startswith('/work/') and p in RABOTY)
    if not ps:
        return ''
    return ('\n## Работы мастеров Teyes Sibir\n'
            'На каждой странице – машина, что поставили, когда, фото по шагам, цены и ответы на вопросы.\n'
            + ''.join(f'- [{" ".join(heads[p][1].split())}]({SITE}{p})\n' for p in ps))


def llms_signalizacii(heads):
    """Раздел llms.txt про сигнализации по маркам и моделям – из собранных страниц, руками список не ведём."""
    k = '/services/alarm_installation/'
    ps = sorted(p for p in heads if p.startswith(k))
    if not ps:
        return ''
    return ('\n## Сигнализации с автозапуском по маркам и моделям\n'
            'Комплект от 15 000 ₽, установка с автозапуском от 12 000 ₽, вместе от 27 000 ₽. Срок 4–6 часов, гарантия на установку 12 месяцев. '
            'На каждой странице – таблица: по каким годам и ключам StarLine и Pandora обходят иммобилайзер без ключа в салоне.\n'
            + ''.join(f'- [{" ".join(heads[p][1].split())}]({SITE}{p})\n' for p in ps))


LLMS = """# TEYES Sibir

> Официальный установочный центр и магазин мультимедиа Teyes в Новосибирске: подбор и установка Android-магнитол Teyes в штатное место, камеры и круговой обзор 360°, сигнализации StarLine и Pandora с автозапуском, отопители, автозвук, шумоизоляция, доводчики, электропривод багажника, русификация автомобилей из Китая и Японии.

Адрес: Новосибирск, ул. Сухарная, 35 к13, пом. 110. Телефон: +7 (995) 437-92-66. Telegram: @teyesnsk. Пн–пт 11:00–19:00.

Гарантия на магнитолы Teyes – 3 года (официальная, обслуживаем сами по сертификату Teyes). Срок на установку и на сигнализации другой, условия – в заказ-наряде.

## Услуги
- [Установка магнитол в Новосибирске](https://teyes-sibir.ru/services/installation_teyes)
- [Камеры и круговой обзор 360°](https://teyes-sibir.ru/services/camera360)
- [Установка парктроников](https://teyes-sibir.ru/services/parking-sensors)
- [Сигнализации StarLine с автозапуском](https://teyes-sibir.ru/services/starline)
- [Установка сигнализаций](https://teyes-sibir.ru/services/alarm_installation)
- [Отопители и предпусковые подогреватели](https://teyes-sibir.ru/services/installation_of_heating_devices)
- [Подогрев сидений](https://teyes-sibir.ru/services/seat-heating)
- [Видеорегистраторы](https://teyes-sibir.ru/services/dashcam)
- [Автозвук](https://teyes-sibir.ru/services/installing_car_audio)
- [Шумоизоляция](https://teyes-sibir.ru/services/installing_sound_insulation)
- [Доводчики дверей](https://teyes-sibir.ru/services/closers)
- [Электропривод багажника](https://teyes-sibir.ru/services/power-tailgate)
- [Русификация автомобилей](https://teyes-sibir.ru/services/russification_of_cars)

## Подбор и работы
- [Подбор Teyes по марке и модели](https://teyes-sibir.ru/multimedia_teyes)
- [Сравнение магнитол Teyes: CC3L, CC4L, CC3 2K, CC4, CC4 Pro, Lux One](https://teyes-sibir.ru/teyes-comparison)
- [Магнитолы Teyes CC3: CC3 2K и CC3L, цены и отличия](https://teyes-sibir.ru/store/catalog_teyes/teyes-cc3)
- [Наши работы](https://teyes-sibir.ru/works)
- [Магазин Teyes](https://teyes-sibir.ru/store/catalog_teyes)
- [Сертификат официального представителя Teyes](https://teyes-sibir.ru/certificates)
- [Контакты](https://teyes-sibir.ru/contacts)
"""

if __name__ == '__main__':
    main()
