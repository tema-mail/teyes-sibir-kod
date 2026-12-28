#!/usr/bin/env python3
"""Коммерческие страницы «магнитола Teyes на модель и кузов».

python3 scripts/magnitoly/sobrat.py camry --chernovik ПАПКА   образец для просмотра: noindex, без счётчика, заявки не уходят
python3 scripts/magnitoly/sobrat.py camry --boy               в public/ – только после «да» Артёма
Шапка, подвал и стили – от /services/starline, тексты – teksty_<модель>.py, цены – data/magnitoly/<модель>-tovary.json.
"""
import html, importlib, json, pathlib, re, shutil, subprocess, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/signalizacii'), str(R / 'scripts/magnitoly')]
import aeo
import shablon as S

B, SITE, NB, e, tip, rub = S.B, S.SITE, S.NB, html.escape, S.tip, S.rub
USTANOVKA = 4500      # «Установка головного устройства от 4500 руб» – /services/installation_teyes, 28.12.2026
FOTO = '/assets/magnitoly/'
LIN = {   # порядок показа и что говорим о линейке
    'CC4L': ('Навигация, музыка, звонки', 'Самый доступный вариант. Хватает для карт, приложений и камеры заднего вида.'),
    'CC4': ('Чёткий экран 2K и обзор 360°', 'Больше памяти, экран ярче. Можно вывести четыре камеры по кругу.'),
    'CC4 Pro': ('Самая мощная', 'Быстрее остальных и работает с цифровыми камерами: картинка чище, особенно в темноте.'),
    'LUX ONE': ('Широкий экран 12,3 дюйма', 'Вытянутый экран во всю ширину консоли: карта и музыка рядом.'),
}
CSS = """
.tsb .mg-kart{display:grid;gap:var(--tsb-sp-5);grid-template-columns:minmax(0,1fr)}
.tsb .mg-k{display:flex;flex-direction:column;min-width:0;overflow:clip;color:inherit;text-decoration:none}
.tsb .mg-k img{display:block;width:100%;aspect-ratio:4/3;height:auto;object-fit:cover}
.tsb .mg-k--t img{aspect-ratio:1/1}
.tsb .mg-k>div{display:flex;flex-direction:column;gap:var(--tsb-sp-2);flex:1;padding:var(--tsb-sp-5)}
.tsb .mg-k h3{font-size:var(--tsb-fs-card);line-height:1.25;color:var(--tsb-ink-strong)}
.tsb .mg-k p{color:var(--tsb-body)}
.tsb .mg-k small{font-size:var(--tsb-fs-small);color:var(--tsb-muted)}
.tsb .mg-c{margin-top:auto;padding-top:var(--tsb-sp-2);font-size:1.375rem;font-weight:700;color:var(--tsb-ink-strong)}
.tsb .mg-l{font-weight:600;color:var(--tsb-blue)}
.tsb a.mg-k:hover .mg-l,.tsb .mg-k a:hover{text-decoration:underline;text-underline-offset:3px}
.tsb .sg-t td b{white-space:nowrap;color:var(--tsb-ink-strong)}
.tsb .mg-gr{max-width:1000px;margin:var(--tsb-sp-6) auto var(--tsb-sp-3);font-size:var(--tsb-fs-card);color:var(--tsb-ink-strong)}
.tsb .mg-r{display:grid;gap:var(--tsb-sp-5);grid-template-columns:minmax(0,1fr)}
.tsb .mg-r article{overflow:clip;min-width:0}
.tsb .mg-ff{aspect-ratio:2/1;display:grid;grid-template-rows:minmax(0,1fr);grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:2px}
.tsb .mg-ff figure{position:relative;margin:0;min-height:0}
.tsb .mg-ff img{display:block;width:100%;height:100%;object-fit:cover}
.tsb .mg-ff figcaption{position:absolute;left:8px;bottom:8px;padding:2px 10px;border-radius:99px;background:rgba(5,7,13,.72);color:#fff;font-size:var(--tsb-fs-small)}
.tsb .mg-r article>div:last-child{padding:var(--tsb-sp-5)}
.tsb .mg-r h3{font-size:var(--tsb-fs-card);color:var(--tsb-ink-strong)}
.tsb .mg-r p{margin:var(--tsb-sp-2) 0 var(--tsb-sp-3);color:var(--tsb-body)}
.tsb .mg-r a{color:var(--tsb-blue);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.tsb .mg-hero{background:#04468c}
.tsb .mg-hero__t{display:none}
.tsb .tsb-stats.mg-3{grid-template-columns:minmax(0,1fr)}
@media (min-width:640px){.tsb .mg-kart{grid-template-columns:repeat(2,minmax(0,1fr))}.tsb .tsb-stats.mg-3{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (min-width:760px){.tsb .mg-r{grid-template-columns:repeat(2,minmax(0,1fr))}
.tsb .mg-r article:last-child:nth-child(odd){grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:center}}
@media (min-width:1000px){.tsb .mg-kart--3{grid-template-columns:repeat(3,minmax(0,1fr))}.tsb .mg-kart--4{grid-template-columns:repeat(4,minmax(0,1fr))}
.tsb .mg-kart--5{grid-template-columns:repeat(5,minmax(0,1fr));gap:var(--tsb-sp-4)}.tsb .mg-kart--5 .mg-k>div{padding:var(--tsb-sp-4)}
.tsb .mg-hero__t{display:block;position:absolute;right:max(24px,calc(50% - 600px));bottom:0;width:340px;height:auto;border-radius:16px 16px 0 0}}
"""


def razbor(t):
    """Кузов, вариант машины, линейка, экран и память – из адреса карточки; незнакомое имя роняет сборку."""
    p = t['put'].rsplit('/', 1)[1]
    g = re.search(r'(20\d\d)-(20\d\d)', p)
    a, b = int(g[1]), int(g[2])
    k = '80' if a >= 2024 else '70' if a >= 2017 else '50' if a >= 2011 else '40' if a >= 2006 else '30'
    l = re.match(r'teyes-(cc4-pro|cc4l|cc4|cc3l|lux-one)-', p)[1].replace('-', ' ').upper().replace('PRO', 'Pro')
    m = re.search(r'-(\d)-(\d+)gb', p)
    f = re.search(r'-(f[12])(?:-|$)(?!f)', p.replace('f1-f2-', ''))
    v = f'{a}–{b}' if b < 2026 else f'с {a}'
    if 'us-edition' in p:
        v += ', из США'
    elif p.endswith('-rhd'):
        v += ', правый руль'
    elif p.endswith('-lhd') or 'left-hand' in p:
        v += ', левый руль'
    elif 'grey' in p:
        v += ', серая панель, кнопки на руле'
    if f:
        v += f', рамка {f[1].upper()}'
    if re.search(r'cc3l-[ab]-', p):
        v += ', рамка ' + p[len('teyes-cc3l-')].upper()
    return dict(t, k=k, l=l, sh='-12-3-' in p or l == 'LUX ONE', pam=f'{m[1]}/{m[2]} ГБ' if m else t['pam'], v=v, a=a, b=b)


def cena(t):
    return ('от' + NB if t['ot'] else '') + rub(t['cena'])


def skolko(n):
    return f'{n} комплект' + ('ов' if n % 100 in range(11, 15) or n % 10 in (0, 5, 6, 7, 8, 9) else '' if n % 10 == 1 else 'а')


def mini(ts):
    return min((t['cena'] for t in ts), default=None)


def tablica(ts, chto):
    por = ['CC4L', 'CC3L', 'CC4', 'CC4 Pro', 'LUX ONE']
    ts = sorted(ts, key=lambda t: (t['a'], t['b'], 'США' in t['v'], por.index(t['l']), t['sh'], t['cena']))
    def tr(t):
        n = f'Teyes {t["l"]}' + (' 12,3″' if t['sh'] and t['l'] != 'LUX ONE' else '')
        return (f'<tr><th scope="row"><a href="{B}{t["put"]}">{n}</a></th><td data-l="Для какой Camry">{e(t["v"])}</td>'
                f'<td data-l="Память">{t["pam"] or "в карточке"}</td><td data-l="Цена"><b>{cena(t)}</b></td></tr>')
    return S._t(['Комплект', 'Для какой Camry', 'Память', 'Цена'], [tr(t) for t in ts], chto, 14)


def linejki(ts):
    est = [l for l in LIN if any(t['l'] == l for t in ts)]
    out = []
    for l in est:
        x = sorted((t for t in ts if t['l'] == l), key=lambda t: (t['cena']))
        f = next((t for t in x if t['foto']), None)
        im = f'<img src="{B}{f["foto"][0].replace(SITE, "")}" width="720" height="720" loading="lazy" decoding="async" alt="Teyes {l} на Toyota Camry {f["v"]}">' if f else ''
        sh = mini([t for t in x if t['sh']])
        d = f'<small>С экраном 12,3 дюйма – от{NB}{rub(sh)}</small>' if sh and sh != x[0]['cena'] else ''
        out.append(f'<article class="mg-k mg-k--t tsb-card">{im}<div><h3>Teyes {l}</h3><small>{tip(LIN[l][0])}</small><p>{tip(LIN[l][1])}</p>{d}'
                   f'<div class="mg-c">от{NB}{rub(x[0]["cena"])}</div><a class="mg-l" href="{B}{x[0]["put"]}">Смотреть комплект</a></div></article>')
    return f'<div class="mg-kart mg-kart--{min(len(est), 4)}">{"".join(out)}</div>'


def sec(i, zag, telo, vstup=''):
    v = f'<p class="tsb-intro">{tip(vstup)}</p>' if vstup else ''
    return f'<section class="tsb-sec" id="{i}" aria-labelledby="{i}-h"><h2 class="tsb-title" id="{i}-h">{tip(zag)}</h2>{v}{telo}</section>'


def kart(xs):
    return '<div class="sg-imp">' + ''.join(f'<article class="tsb-card"><h3>{tip(x["h"])}</h3><p>{tip(x["p"])}</p></article>' for x in xs) + '</div>'


def raboty(rs):
    def odna(r):
        ff = ''.join(f'<figure><img src="{B}{FOTO}{f}.webp" width="1280" height="960" loading="lazy" decoding="async" alt="{e(a)}"><figcaption>{c}</figcaption></figure>' for f, a, c in r['foto'])
        return f'<article class="tsb-card"><div class="mg-ff">{ff}</div><div><h3>{tip(r["h"])}</h3><p>{tip(r["p"])}</p><a href="{B}{r["put"]}">Смотреть работу</a></div></article>'
    return f'<div class="mg-r">{"".join(map(odna, rs))}</div>'


class Model:
    def __init__(s, model):
        s.T = importlib.import_module('teksty_' + model)
        s.dir = R / 'data/magnitoly'
        d = json.loads((s.dir / f'{model}-tovary.json').read_text('utf-8'))
        s.data, s.ts = d['snyato'], [razbor(t) for t in d['tovary'] if t['est']]
        s.kuz = {k['id']: k for k in s.T.KUZOVA}
        assert {t['k'] for t in s.ts} == set(s.kuz), 'кузова в данных и в текстах разошлись'

    def po(s, k):
        return [t for t in s.ts if not k or t['k'] == k]

    def adres(s, k):
        k0 = s.kuz.get(k, {})
        return s.T.K + (f'#camry-{k}' if k0.get('yakor') else f'/{k}/' if k else '/')

    def vybor_kuzova(s, krome=None):
        out = []
        for k in s.T.KUZOVA:
            if k['id'] == krome:
                continue
            out.append(f'<a class="mg-k tsb-card" href="{B}{s.adres(k["id"])}"><img src="{B}{FOTO}{k["foto"]}.webp" width="720" height="540" loading="lazy" decoding="async" alt="Teyes в {k["imya"]}"><div><h3>{k["imya"]}</h3>'
                       f'<small>{k["gody"]}</small><p>{tip(k["korotko"])}</p><div class="mg-c">от{NB}{rub(mini(s.po(k["id"])))}</div><span class="mg-l">{"Цены ниже" if k.get("yakor") and not krome else "Комплекты и цены"}</span></div></a>')
        return f'<div class="mg-kart mg-kart--{len(out)}">{"".join(out)}</div>'

    def svod(s):
        kol = [('Доступные: CC4L, CC3L', ('CC4L', 'CC3L')), ('CC4', ('CC4',)), ('CC4 Pro', ('CC4 Pro',)), ('LUX ONE', ('LUX ONE',))]
        def tr(k):
            td = ''
            for n, ls in kol:
                m = mini([t for t in s.po(k['id']) if t['l'] in ls])
                td += f'<td data-l="{n}">' + (f'<b>от{NB}{rub(m)}</b>' if m else 'нет') + '</td>'
            return f'<tr><th scope="row"><a href="{B}{s.adres(k["id"])}">{k["imya"]}</a>, {k["gody"]}</th>{td}</tr>'
        return S._t(['Кузов'] + [n for n, _ in kol], [tr(k) for k in s.T.KUZOVA], 'кузова')

    def podstavit(s, x, k):
        ts = s.po(k)
        z = dict(min=rub(mini(ts)), n=skolko(len(ts)), ust=rub(USTANOVKA), lux=rub(mini([t for t in s.ts if t['l'] == 'LUX ONE']) or 0))
        if isinstance(x, str):
            return re.sub(r'\{(\w+)\}', lambda m: z[m[1]], x)
        if isinstance(x, dict):
            return {a: s.podstavit(b, k) for a, b in x.items()}
        return [s.podstavit(b, k) for b in x] if isinstance(x, list) else x

    def stranica(s, k):
        p, ts, ku = s.podstavit(s.T.STR[k], k), s.po(k), s.kuz.get(k)
        p['put'] = s.T.K + (f'/{k}' if k else '')
        imya = 'Toyota ' + (ku['imya'] if k else 'Camry')
        p['imya'] = f'Установка магнитолы Teyes на {imya}'
        p['kroshki'] = [('Главная', '/'), ('Установка Teyes', '/services/installation_teyes'), ('Toyota Camry', s.T.K if k else None)] + ([(ku['imya'], None)] if k else [])
        gl = [l for l in LIN if any(t['l'] == l for t in ts)]
        fk = [('Комплекты', ', '.join(f'{l} от {rub(mini([t for t in ts if t["l"] == l]))}' for l in gl)), ('Установка', f'от {rub(USTANOVKA)}, точную сумму называем до приезда'),
              ('Для каких машин', ku['gody'] + ' годов' if k else ', '.join(f'{x["imya"]} ({x["gody"]})' for x in s.T.KUZOVA)),
              ('Что прислать для подбора', 'год, фото панели с включённым зажиганием, есть ли надпись JBL на динамиках'),
              ('Где и когда', f'{aeo.BREND}, {aeo.ADRES}; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]
        st = [(f'от{NB}{rub(mini(ts))}', 'Комплект Teyes на ' + (ku['imya'] if k else 'Camry')), (f'от{NB}{rub(USTANOVKA)}', 'Установка магнитолы'), (f'от{NB}{rub(mini(ts) + USTANOVKA)}', 'Комплект вместе с установкой')]
        stat = '<ul class="tsb-stats mg-3">' + ''.join(f'<li class="tsb-card"><b>{a}</b><span>{b}</span></li>' for a, b in st) + '</ul>'
        nt = f'<p class="tsb-note">{tip("Камеры, адаптер под JBL и сложную проводку считаем отдельно. Сумму называем до приезда, по фото панели.")}</p>'
        im = p['geroy']
        if im:
            bg = f'<img class="tsb-hero__bg" src="{B}{FOTO}{im}.webp" width="1280" height="964" fetchpriority="high" decoding="async" alt="Магнитола Teyes в салоне {imya}"><div class="tsb-hero__tint"></div>'
        else:
            t0 = next(t for l in LIN for t in ts if t['l'] == l and t['foto'])
            bg = f'<img class="mg-hero__t" src="{B}{t0["foto"][0].replace(SITE, "")}" width="720" height="720" decoding="async" alt="Магнитола Teyes {t0["l"]} на {imya}">'
        kr = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(n)}</a></li>' if u else f'<li aria-current="page">{e(n)}</li>' for n, u in p['kroshki'])
        if k:
            sred = (sec('mg-vybor', p['vybor']['zag'], kart(p['vybor']['kart']), p['vybor']['vstup']) if p.get('vybor') else '') \
                + sec('mg-lin', f'Какую Teyes выбрать на {ku["imya"]}', linejki(ts), 'Рамку подбираем под вашу панель, а линейка определяет экран, скорость и камеры.') \
                + sec('mg-kompl', f'Все комплекты на {ku["imya"]} и цены', tablica(ts, 'комплекты'), p.get('kompl', 'Нажмите на комплект – откроется карточка в магазине с описанием и фото.'))
        else:
            k8 = next(x for x in s.T.KUZOVA if x.get('yakor'))
            sred = sec('mg-kuzov', 'Выберите свою Camry', s.vybor_kuzova(), 'Рамка от одного кузова не подходит к другому. Начните с года выпуска.') \
                + sec('mg-svod', 'Цены по кузовам', s.svod(), 'Цена самого доступного комплекта в каждой линейке, без установки.') \
                + sec('camry-80', 'Магнитола на Camry 80 (с 2024 года)', tablica(s.po(k8['id']), 'комплекты'), 'На новую Camry в магазине два комплекта, оба с экраном 12,3 дюйма. Перед заказом сверяем рамку по фото вашей панели.')
        rab = sec('mg-raboty', 'Наши работы на ' + (ku['imya'] if k else 'Toyota Camry'), raboty(p['raboty'])) if p['raboty'] else ''
        drugie = sec('mg-drugie', 'Другой кузов Camry', s.vybor_kuzova(k)) if k else ''
        gde = dict(q=f'Где в Новосибирске поставить магнитолу на {imya.replace("Toyota Camry", "Камри")}?', a=f'В {aeo.BREND}, на улице Сухарной, 35, корпус 13. Комплекты Teyes на эту машину стоят от {rub(mini(ts))}, установка – от {rub(USTANOVKA)}. Пришлите год и фото панели, назовём точную сумму до приезда.')
        p['faq'] = p['faq'] + [gde]
        chips = [('Все магнитолы для Toyota', '/store/catalog/toyota'), ('Статья: мультимедиа в Camry', '/multimedia_teyes/toyota/toyota_camry'), ('Сигнализация на Camry', '/services/alarm_installation/toyota/camry'), ('Все наши работы', '/works')]
        ch = ''.join(f'<li><a href="{B}{u}/">{n}</a></li>' for n, u in chips)
        return p, f'''<div class="tsb" data-tsb-ver="magnitoly"><style>{{CSS}}{S.CSS}{aeo.CSS}{CSS}</style>
<section class="tsb-hero{"" if im else " mg-hero"}" aria-labelledby="tsb-h1">{bg}
<div class="tsb-wrap tsb-hero__content"><nav aria-label="Хлебные крошки"><ol class="tsb-crumbs">{kr}</ol></nav><h1 id="tsb-h1">{tip(p["h1"])}</h1><p class="tsb-hero__lead">{tip(p["lead"])}</p>
<div class="tsb-actions"><a class="tsb-btn" href="{S.FORMA}">Подобрать на мою Camry</a><a class="tsb-btn tsb-btn--light" href="{S.TG}" target="_blank" rel="noopener">Прислать фото панели</a></div></div></section>
<div class="tsb-wrap">{aeo.kapsula(S, f"Магнитола Teyes на {imya}: коротко", fk)}
{sec("tsb-price", "Сколько стоит с установкой", stat + nt)}
{sred}
{sec("mg-vazhno", p["vazhno_zag"], kart(p["vazhno"]))}
{rab}</div>
<section class="tsb-band tsb-sec" aria-labelledby="tsb-incl-h"><div class="tsb-wrap tsb-band__in"><div><h2 id="tsb-incl-h">Как проходит установка</h2><ul class="tsb-checks"><li>Сверяем рамку и{NB}разъёмы с{NB}вашей панелью</li><li>Снимаем штатную магнитолу</li><li>Подключаем питание, звук и{NB}CAN-адаптер</li><li>Ставим экран в{NB}рамку, проверяем посадку</li><li>Настраиваем кнопки руля, камеру и{NB}звук</li><li>Показываем, как пользоваться</li></ul></div><img class="tsb-band__media" src="{B}{FOTO}c55-kamera.webp" width="1280" height="964" loading="lazy" decoding="async" alt="Проверка камеры заднего вида на экране Teyes в Toyota Camry"></div></section>
<div class="tsb-wrap">{drugie}{S.faq(p["faq"])}
<section class="tsb-sec" id="tsb-cta" aria-labelledby="tsb-cta-h"><div class="tsb-contact tsb-card"><h2 id="tsb-cta-h">Подберём магнитолу на{NB}вашу {ku["imya"] if k and k != "50" else "Camry"}</h2><p class="tsb-contact__lead">{tip("Пришлите год и фото панели с включённым зажиганием. Ответим, какой комплект подойдёт, сколько он стоит с установкой и когда можно приехать.")}</p>
<dl class="tsb-dl"><div><dt>Адрес</dt><dd>Новосибирск, ул. Сухарная 35, корпус 13, 1{NB}этаж, помещение 110</dd></div><div><dt>Время работы</dt><dd>пн–пт с{NB}11:00 до{NB}19:00, сб–вс выходной</dd></div><div><dt>Оплата</dt><dd>Долями от{NB}Т-Банка, карта, Яндекс Пэй и{NB}Сплит, наличные</dd></div></dl>
<div class="tsb-actions"><a class="tsb-btn" href="{S.FORMA}">Записаться на установку</a><a class="tsb-btn tsb-btn--line" href="{S.TEL}">+7 (995) 437-92-66</a></div></div><ul class="tsb-chips" aria-label="Ещё по теме">{ch}</ul></section></div></div>'''

    def shema(s, p, k):
        U, ts = SITE + p['put'], s.po(k)
        baza = json.loads(re.search(r'>(.*)</script>', aeo.shema(S, p, s.data), re.S)[1])
        for x in baza['@graph']:
            if x['@type'] == 'Service':
                x.update(serviceType='Установка магнитолы', image=SITE + FOTO + (p['geroy'] or 'c55-ekran') + '.webp', offers=[
                    {'@type': 'Offer', 'name': 'Установка магнитолы', 'url': U, 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': USTANOVKA, 'priceCurrency': 'RUB'}},
                    {'@type': 'AggregateOffer', 'name': 'Комплекты Teyes', 'url': U + ('#mg-kompl' if k else '#mg-svod'), 'lowPrice': mini(ts), 'highPrice': max(t['cena'] for t in ts), 'offerCount': len(ts), 'priceCurrency': 'RUB'}])
            if x['@type'] == 'WebPage':
                x.update(primaryImageOfPage=SITE + FOTO + (p['geroy'] or 'c55-ekran') + '.webp', datePublished=s.data)
        return '<script type="application/ld+json">' + json.dumps(baza, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def karkas(src):
    a, b = src.find('<div id="rec4688392201"'), src.find('<!--footer-->')
    assert 0 < a < b, 'в /services/starline нет блока контента'
    css = re.search(r'<style>(.*?)</style>', src[a:b], re.S)[1]
    obert = src[a:src.index('<div class="tsb"', a)]
    return src[:a] + obert, css, src[src.rindex('<!-- nominify end -->', a, b):]


def list_(do, css, posle, telo, sh, p):
    s = do + telo.replace('{CSS}', css, 1) + posle
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    zam = [(r'<title>.*?</title>', f'<title>{e(p["title"])}</title>'), (r'<meta name="description"[^>]*>', f'<meta name="description" content="{e(p["desc"])}" />')]
    zam += [(rf'<meta property="og:{n}"[^>]*>', f'<meta property="og:{n}" content="{e(v)}" />') for n, v in (('title', p['title']), ('description', p['desc']), ('url', SITE + p['put']))]
    zam += [(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE + p["put"]}">')]
    for r, n in zam:
        s, c = re.subn(r, lambda m: n, s, count=1, flags=re.S)
        assert c, (p['put'], r)
    s = aeo.golova(s, S, p['put'], p['title'], p['desc'], p['klyuchi']).replace(SITE + aeo.OG, SITE + FOTO + (p['geroy'] or 'c55-ekran') + '.webp')
    s = re.sub(r'\s*<meta property="og:image:(?:width|height)"[^>]*>', '', s)
    return s.replace('</head>', sh + '</head>', 1)


def shrifty(kuda):
    """Сайт не отдаёт шрифты на чужой адрес – в образце они лежат рядом."""
    f = '@font-face{font-family:TildaSans;font-weight:250 1000;font-display:swap;src:url("/teyes-sibir-kod/assets/fonts/tildasans/TildaSans-VF.woff2") format("woff2")}'
    f += re.sub(r'\s+', ' ', (R / 'public/assets/fonts/gc8037b93af.css').read_text('utf-8'))
    for u in set(re.findall(r'url\("([^"]+)"\)', f)):
        shutil.copy(R / 'public' / u.replace(B + '/', ''), kuda)
    return re.sub(r'url\("[^"]*/([^"/]+)"\)', r'url("KO../foto/\1")', f)


STOP = '''<script>(function(){function s(ev){var b=ev.target.closest&&ev.target.closest('form');if(!b)return;if(ev.type==='click'&&!ev.target.closest('[type=submit],.t-submit'))return;ev.preventDefault();ev.stopImmediatePropagation();alert('Это образец страницы: заявка не отправляется.')}window.addEventListener('submit',s,true);window.addEventListener('click',s,true)})()</script>'''


def chernovik(s, k, K, shr):
    """Просмотр не на домене сайта: адреса сайта абсолютные, свои страницы относительные, наружу ничего не уходит."""
    ko = '../' if k else ''
    s = s.replace(f'{B}{FOTO}', f'{ko}../foto/')
    s = re.sub(rf'href="{re.escape(B + K)}/(\d\d)/"', lambda m: f'href="{ko}{m[1]}/"', s)
    s = re.sub(rf'href="{re.escape(B + K)}/?(#[\w-]+)?"', lambda m: f'href="{ko or "./"}{m[1] or ""}"', s)
    s = re.sub(rf'(["\'(\s]){re.escape(B)}/', lambda m: m[1] + SITE + '/', s)
    s = re.sub(r'((?:src|href|data-original|data-content-cover-bg|data-img-zoom-url)=["\'])/(?!/)', lambda m: m[1] + SITE + '/', s)
    s = re.sub(r'(url\(["\']?)/(?!/)', lambda m: m[1] + SITE + '/', s)
    s = re.sub(r'<link rel="canonical"[^>]*>|<meta name="robots"[^>]*>', '', s)
    s = re.sub(r'<script(?![^>]*\bsrc=)(?:(?!</script>).)*?mc\.yandex\.ru/metrika.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<noscript>(?:(?!</noscript>).)*mc\.yandex.*?</noscript>', '', s, flags=re.S)
    s = re.sub(r'<script[^>]*src="https://pay\.yandex\.ru[^"]*"[^>]*></script>', '', s)
    csp = '<meta http-equiv="Content-Security-Policy" content="script-src \'unsafe-inline\' \'unsafe-eval\' https://teyes-sibir.ru https://api-maps.yandex.ru https://yastatic.net; connect-src \'self\'; form-action \'none\'">'
    s = re.sub(r'(<head[^>]*>)', lambda m: m[1] + '<meta name="robots" content="noindex, nofollow">' + csp + STOP, s, count=1)
    s = s.replace('</head>', '<style>' + shr.replace('KO', ko) + '</style></head>', 1)
    assert 'metrika/tag.js' not in s and B + '/' not in s
    return s


if __name__ == '__main__':
    model, rezhim = sys.argv[1:3]
    M = Model(model)
    boy = rezhim == '--boy'
    out = None if boy else pathlib.Path(sys.argv[3]).expanduser()
    src = (R / 'public/services/starline/index.html').read_text('utf-8') if boy else subprocess.run(['curl', '-sfL', SITE + '/services/starline/'], capture_output=True, text=True, check=True).stdout
    do, css, posle = karkas(src)
    kuda = R / 'public' / FOTO.strip('/') if boy else out / 'foto'
    kuda.mkdir(parents=True, exist_ok=True)
    for f in (M.dir / 'kartinki').glob('*.webp'):
        shutil.copy(f, kuda)
    shr = '' if boy else shrifty(kuda)
    for k in M.T.STR:
        p, telo = M.stranica(k)
        telo = re.sub(r'\b(Camry|Камри|CC4) (\d\d|Pro)\b', lambda m: m[1] + NB + m[2], telo)   # номер кузова не отрываем от модели
        s = list_(do, css, posle, telo, M.shema(p, k), p)
        f = R / 'public' / p['put'].strip('/') / 'index.html' if boy else out / model / k / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s if boy else chernovik(s, k, M.T.K, shr), 'utf-8')
        print(p['put'], len(M.po(k)), 'комплектов, title', len(p['title']), 'desc', len(p['desc']))
