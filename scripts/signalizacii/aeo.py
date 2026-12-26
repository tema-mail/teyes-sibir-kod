"""Справка-капсула, вопрос «где и сколько стоит», ключевые слова и разметка страниц сигнализаций – для поиска и ответов нейросетей.

Капсула – списком «термин: факт» сразу под первым экраном (скилл aeo-kapsuly). Каждый факт – из таблицы страницы (fakty.json),
цен Артёма 26.12.2026 и контактов сайта; слова «лучший» и призывы сюда не пишем.
"""
import datetime, json, re

BREND = 'Teyes Sibir'
ADRES = 'Новосибирск, ул. Сухарная, 35, корпус 13, помещение 110'
OG = '/assets/signalizacii/og-signalizaciya-s-avtozapuskom.jpg'
SEGODNYA = datetime.date.today().isoformat()
OPUBLIKOVANO = '2026-12-26'
GOD = datetime.date.today().year


def _diapazon(gg):
    """[2007, 2008, 2009, 2013] → «2007–2009 и 2013»; до нынешнего года – «с 2021»."""
    out, a, b = [], None, None
    for g in sorted(gg) + [None]:
        if a is not None and g is not None and g == b + 1:
            b = g
            continue
        if a is not None:
            out.append(f'с {a}' if b >= GOD else f'{a}' if a == b else f'{a}–{b}')
        a = b = g
    return ', '.join(out[:-1]) + ' и ' + out[-1] if len(out) > 1 else ''.join(out)


def _godov(gg):
    d = _diapazon(gg)
    return d + (' года' if d.split(' и ')[-1].startswith('с ') or d.isdigit() else ' годов')


def _god(x):
    return min(x, GOD)


def obhod_po_godam(vs, marka):
    """Ответ марки сигнализации по годам машины: «есть на 2013–2020 годов, на части версий – 2007–2012»."""
    po = {}
    for v in vs:
        for g in range(v['ot'], _god(v['do']) + 1):
            po.setdefault(g, set()).add(v[marka])
    est = [g for g, s in po.items() if s == {'есть'}]
    chast = [g for g, s in po.items() if s != {'есть'} and s & {'есть', 'зависит от версии'}]
    net = [g for g, s in po.items() if s == {'нет'}]
    if est and not chast and len(est) == len(po):
        return f'обход иммобилайзера есть на все версии {_godov(est)}'
    ch = []
    if est:
        ch.append(f'обход иммобилайзера есть на машины {_godov(est)}')
    if chast:
        ch.append(f'на части версий – {_diapazon(chast)}' if est else f'обход иммобилайзера есть на части версий {_godov(chast)}')
    if not ch:
        return 'обхода без ключа в салоне нет' if len(net) == len(po) else 'обход проверяем по году и фото ключа'
    if net:
        ch.append(f'нет – {_diapazon(net)}')
    return '; '.join(ch)


def obhod_po_modelyam(ms, marka, n=6):
    est = [m['model'] for m in sorted(ms, key=lambda m: (-m['versiy'], m['model'])) if m[marka] == 'есть']
    chast = [m['model'] for m in sorted(ms, key=lambda m: (-m['versiy'], m['model'])) if m[marka] == 'зависит от версии']
    ch = []
    if est:
        ch.append('обход иммобилайзера есть на ' + ', '.join(est[:n]) + (' и другие модели из таблицы' if len(est) > n else ''))
    if chast:
        ch.append(('на части версий' if est else 'обход иммобилайзера есть на части версий') + ' – ' + ', '.join(chast[:n]) + (' и другие' if len(chast) > n else ''))
    return '; '.join(ch) or 'обход проверяем по году и фото ключа'


def fakty_kapsuly(T, obhod):
    """Пары «термин – факт». obhod – [(StarLine, …), (Pandora, …)] или свои строки общей страницы."""
    k = ', '.join(f'{n} – {T.rub(c)}' for n, c in T.KITS)
    return obhod + [
        ('Комплекты StarLine', k), ('Работа', f'установка с автозапуском от {T.rub(T.CENA_USTANOVKI)}, комплект с установкой от {T.rub(T.CENA_SIGN + T.CENA_USTANOVKI)}'),
        ('Срок и гарантия', '4–6 часов, 12 месяцев на установку'),
        ('Где и когда', f'{BREND}, {ADRES}; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]


def kapsula(T, zag, pary):
    li = ''.join(f'<div><dt>{T.tip(a)}</dt><dd>{T.tip(b[:1].upper() + b[1:])}</dd></div>' for a, b in pary)
    return f'<div class="sg-kap tsb-card" id="sg-korotko"><h2>{T.tip(zag)}</h2><dl>{li}</dl></div>'


CSS = """
.tsb .sg-kap{max-width:1000px;margin:var(--tsb-sp-6) auto 0;padding:var(--tsb-sp-5)}
.tsb .sg-kap h2{font-size:var(--tsb-fs-card);line-height:1.3;color:var(--tsb-ink-strong)}
.tsb .sg-kap dl{margin:var(--tsb-sp-3) 0 0}
.tsb .sg-kap dl>div{display:grid;gap:2px;padding:10px 0;border-top:1px solid var(--tsb-line)}
.tsb .sg-kap dt{font-weight:600;color:var(--tsb-ink-strong)}
.tsb .sg-kap dd{margin:0;color:var(--tsb-body)}
@media (min-width:760px){.tsb .sg-kap dl>div{grid-template-columns:200px minmax(0,1fr);gap:var(--tsb-sp-4)}}
"""


def vopros_gde(T, chto_v, chto_o, fakt):
    """Склейка «где + сколько стоит»: бренд → адрес → что делаем → факт этой машины → цена."""
    return dict(q=f'Где в Новосибирске поставить {chto_v} и сколько это стоит?',
                a=f'{BREND} ставит {chto_o} в Новосибирске, на улице Сухарной, 35, корпус 13. {fakt} Комплект стоит от 15 000 ₽, установка – от 12 000 ₽, работа занимает 4–6 часов, гарантия 12 месяцев. Точную сумму называем по году и фото ключа.')


def klyuchi(en, ru):
    return ', '.join([f'сигнализация на {ru.lower()}', f'автозапуск на {ru.lower()}', f'сигнализация с автозапуском на {en}', f'установка сигнализации на {en} новосибирск',
                      f'сигнализация {en} цена', f'starline {en}', f'pandora {en}'])


def golova(s, T, put, title, desc, keys):
    """Мета для поиска, соцсетей и нейросетей в head страницы."""
    e = T.e
    s = re.sub(r'\s*<meta (?:name="keywords"|name="twitter:[a-z]+"|property="og:(?:image(?::[a-z]+)?|site_name|locale)")[^>]*>', '', s)
    n = ''.join(f'\n<meta {a} content="{e(b)}" />' for a, b in (
        ('name="keywords"', keys), ('property="og:site_name"', BREND), ('property="og:locale"', 'ru_RU'), ('property="og:image"', T.SITE + OG),
        ('property="og:image:width"', '1200'), ('property="og:image:height"', '630'), ('name="twitter:card"', 'summary_large_image'),
        ('name="twitter:title"', title), ('name="twitter:description"', desc), ('name="twitter:image"', T.SITE + OG)))
    assert s.count('<meta property="og:type"') == 1, put
    return re.sub(r'(<meta property="og:type"[^>]*>)', lambda m: m.group(1) + n, s, count=1)


def data_izm(put, telo, reestr):
    """Дата «обновлено» меняется только вместе с текстом страницы: пересборка без правок её не трогает."""
    import hashlib
    h = hashlib.sha256(re.sub(r'\s+', ' ', re.sub(r'<(script|style).*?</\1>|<[^>]+>', ' ', telo, flags=re.S)).encode()).hexdigest()[:16]
    r = reestr.get(put)
    if not r or r['h'] != h:
        reestr[put] = r = {'h': h, 'data': SEGODNYA}
    return r['data']


def shema(T, p, izm):
    U = T.SITE + p['put']
    org = {"@type": "AutoRepair", "@id": T.SITE + "/#org", "name": BREND, "url": T.SITE + "/", "telephone": "+7 995 437-92-66", "image": T.SITE + OG,
           "address": {"@type": "PostalAddress", "streetAddress": "ул. Сухарная, 35 к13, пом. 110", "addressLocality": "Новосибирск", "postalCode": "630001", "addressCountry": "RU"},
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "11:00", "closes": "19:00"}],
           "hasMap": "https://yandex.ru/maps/org/teyes_sibir/103758102748/", "sameAs": ["https://t.me/teyesnsk", "https://2gis.ru/novosibirsk/firm/70000001080162965", "https://yandex.ru/maps/org/teyes_sibir/103758102748/"]}
    of = lambda n, c: {"@type": "Offer", "name": n, "url": U, "priceSpecification": {"@type": "PriceSpecification", "minPrice": c, "priceCurrency": "RUB"}}
    kit = lambda n, c: {"@type": "Offer", "name": "StarLine " + n, "url": U + "#sg-komplekty", "price": c, "priceCurrency": "RUB"}
    usl = {"@type": "Service", "@id": U + "#service", "name": p['imya'], "description": p['lead'], "serviceType": "Установка сигнализации с автозапуском", "provider": {"@id": T.SITE + "/#org"},
           "areaServed": {"@type": "City", "name": "Новосибирск"}, "url": U, "image": T.SITE + OG,
           "offers": [of("Установка сигнализации с автозапуском", T.CENA_USTANOVKI), of("Сигнализация с автозапуском, комплект", T.CENA_SIGN)] + [kit(n, c) for n, c in T.KITS]}
    kr = {"@type": "BreadcrumbList", "@id": U + "#breadcrumb", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": T.SITE + (u or p['put'])} for i, (n, u) in enumerate(p['kroshki'])]}
    f = {"@type": "FAQPage", "@id": U + "#faq", "mainEntity": [{"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in p['faq']]}
    w = {"@type": "WebPage", "@id": U, "url": U, "name": p['title'], "description": p['desc'], "inLanguage": "ru-RU", "isPartOf": {"@type": "WebSite", "@id": T.SITE + "/#website", "url": T.SITE + "/", "name": BREND},
         "about": {"@id": U + "#service"}, "breadcrumb": {"@id": U + "#breadcrumb"}, "primaryImageOfPage": T.SITE + OG, "datePublished": OPUBLIKOVANO, "dateModified": izm}
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [w, org, usl, kr, f]}, ensure_ascii=False).replace('</', '<\\/') + '</script>'
