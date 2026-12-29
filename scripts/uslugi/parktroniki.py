#!/usr/bin/env python3
"""Установка парктроников, /services/parking-sensors: python3 scripts/uslugi/parktroniki.py   (повторный запуск безопасен)

Решение Артёма 29.12.2026: «сделай страницу под seo такую, сразу в бой».
Каркас – страница установки магнитол (sobrat.karkas), вид – блоки страниц магнитол, окно записи – как на страницах работ.
Цены: работа 5 500 ₽ – как на /services/camera360, комплекты R1 и R2 – из магазина (products.json). Работы без «put» закрыты от поиска: показываем без ссылки.
Ссылки на страницу: меню (menu.py), камеры 360, страницы работ с датчиками – ssylki().
"""
import json, re, sys, types
import oficialnyy as O   # заодно подключает пути к shablon, bloki и vid
sys.path.insert(0, str(O.R / 'scripts/raboty'))
import bloki as BL
import legkie
import sborka as RB
import shablon as S
import vid as V

B, SITE, NB, tip, rub = S.B, S.SITE, S.NB, S.tip, S.rub
PUT, OPUBL, IZM = '/services/parking-sensors', '2026-12-29', '2026-12-29'
W, MAG = '../raboty/', '/store/accessories/'
RABOTA, KAMERA = 5500, 4500
RAV = '/work/toyota/teyes-cc4-toyota-rav4-rear-camera-dashcam-parking-sensors'
XTR = '/work/nissan/teyes-cc3-2k-nissan-x-trail-2019-rear-camera-front-camera-parking-sensors'
SENS = 'teyes-r{}-for-cc4-pro-cc4-cc4l-cc3-2k-cc3-cc3l-cc2-plus-spro-plus-tpro2-lux-one-'
R1, R2 = MAG + 'front-parking-sensors-' + SENS.format(1) + 'black', MAG + 'front-and-rear-parking-sensors-' + SENS.format(2) + 'white-8'
TOVARY = {x['path']: x['price'] for x in json.loads((O.R / 'site/src/data/products.json').read_text('utf-8'))}

P = dict(
    put=PUT, imya='Установка парктроников', data=IZM,
    title='Установка парктроников в Новосибирске – цена от 5 500 ₽',
    desc='Установка парктроников в Новосибирске: задние, передние или по кругу, расстояние на экране магнитолы. Работа от 5 500 ₽. Сухарная, 35, корпус 13.',
    h1='Установка парктроников в Новосибирске',
    lead='Ставим датчики парковки в задний, передний или оба бампера. Предупредят звуком, а с магнитолой Teyes покажут расстояние в сантиметрах на экране. Работа\u00a0– от 5 500 ₽.',
    klyuchi='установка парктроников новосибирск, парктроники новосибирск, установка парктроников цена, передние парктроники, задние парктроники, датчики парковки, парктроники teyes',
    geroy=W + '173/toyota-rav4-xa40-teyes-cc4-rear-camera-parking-sensors',
    kroshki=[('Главная', '/'), ('Услуги', '/services'), ('Установка парктроников', None)])

KOROTKO = [('Что ставим', 'задние, передние парктроники или 8 датчиков по кругу'),
           ('Сколько стоит', f'работа – от {rub(RABOTA)}, датчики считаем отдельно'),
           ('Комплекты Teyes', f'передний R1, 4 датчика – {rub(TOVARY[R1])}; на оба бампера R2, 8 датчиков – от {rub(TOVARY[R2])}'),
           ('Как предупреждают', 'звуком, а с магнитолой Teyes ещё и схемой с сантиметрами на экране'),
           ('Цвет датчиков', 'чёрный, серый, серебристый или белый'),
           ('Где', 'Teyes Sibir, Новосибирск, Сухарная, 35, корпус 13; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]
CENY = [('Установка парктроников', None, 'Врезаем датчики в бампер, прячем проводку, подключаем и проверяем', 'Работа', RABOTA, True),
        ('Комплект Teyes R1', R1, 'Передний бампер, 4 датчика, подсказки на экране Teyes', 'Оборудование', TOVARY[R1], False),
        ('Комплект Teyes R2', R2, 'Оба бампера, 8 датчиков, подсказки на экране Teyes', 'Оборудование', TOVARY[R2], True),
        ('Камера заднего вида', '/services/camera360', 'Картинка сзади на экране магнитолы вместе с датчиками', 'Работа', KAMERA, True)]
KAKIE = [dict(h='Задние парктроники', p='Четыре датчика в заднем бампере. С них начинают чаще всего: багажник седана и низкий столбик из-за руля не видно. Такие поставили на Kia Rio.'),
         dict(h='Передние парктроники', p='Четыре датчика под фарами и у номера. Нужны, если капот высокий или вы паркуетесь носом к стене и забору.'),
         dict(h='По кругу, 8 датчиков', p='Датчики в обоих бамперах. Удобно на кроссоверах и пикапах, где не видно ни переднего, ни заднего края. Пример – Nissan X-Trail и Toyota Tundra.'),
         dict(h='С магнитолой Teyes или без неё', p='С Teyes расстояние видно на экране. Без неё ставим парктроники со своим блоком и звуковым сигналом: магнитолу менять не придётся.')]
RABOTY = [
    dict(h='Nissan X-Trail 2019: 8 датчиков в цвет', p='Белые датчики в белом бампере, две камеры и Teyes CC3 2K. На экране 67 см спереди и 208 см сзади.', put=XTR,
         foto=[(W + '343/nissan-x-trail-2019-front-parking-sensors', 'Nissan X-Trail 2019 с белыми датчиками парковки в переднем бампере', 'Передний бампер'), (W + '343/nissan-x-trail-2019-teyes-cc3-2k-screen-parking-sensors', 'Расстояние до препятствия на экране Teyes CC3 2K в Nissan X-Trail', 'Экран')]),
    dict(h='Toyota RAV4: датчики и камера', p='Датчики в обоих бамперах и камера заднего вида. Всё собрано на экране Teyes CC4.', put=RAV,
         foto=[(W + '173/toyota-rav4-xa40-front-parking-sensors', 'Парктроники в переднем бампере Toyota RAV4', 'Спереди'), (W + '173/toyota-rav4-xa40-rear-parking-sensors', 'Парктроники в заднем бампере Toyota RAV4', 'Сзади')]),
    dict(h='Kia Rio: задние парктроники', p='Датчики в заднем бампере седана. Блок ParkMaster стоит в багажнике за обшивкой.',
         foto=[(W + '227/kia-rio-rear-bumper-parking-sensors', 'Задний бампер Kia Rio с парктрониками', 'Бампер'), (W + '227/kia-rio-parking-sensor-close-up', 'Датчик парковки в бампере Kia Rio крупно', 'Датчик')]),
    dict(h='Toyota Tundra: датчики в хроме', p='Парктроники спереди и сзади, часть датчиков – в хромированном металле. Камера – в ручке борта.',
         foto=[(W + '182/toyota-tundra-front-bumper-parking-sensors', 'Парктроники в переднем бампере Toyota Tundra', 'Спереди'), (W + '182/toyota-tundra-rear-bumper-parking-sensors-left', 'Парктроник в хромированном заднем бампере Toyota Tundra', 'Сзади')]),
    dict(h='Toyota Highlander: 8 датчиков', p='Датчики в обоих бамперах, камера, регистратор и Teyes CC4 Pro за один заезд.',
         foto=[(W + '239/toyota-highlander-front-parking-sensors', 'Парктроники в переднем бампере Toyota Highlander', 'Спереди'), (W + '239/toyota-highlander-rear-parking-sensors', 'Парктроники в заднем бампере Toyota Highlander', 'Сзади')])]
SHAGI = ['Смотрим бампер: форму, фаркоп, решётки и металлические вставки', 'Размечаем места по высоте и ширине, только потом сверлим', 'Ставим датчики вровень с бампером', 'Прячем провода под обшивку, блок закрепляем внутри машины', 'Подключаем к заднему ходу и магнитоле', 'Проверяем каждый датчик и показываем вам, как он срабатывает']
VAZHNO = [dict(h='Фаркоп', p='Крюк может попасть в зону задних датчиков. Скажите о нём при записи: подберём другие места.'),
          dict(h='Цвет', p='Датчики Teyes бывают чёрные, серые, серебристые и белые. Цвет лучше выбрать до установки, чтобы потом не разбирать бампер.'),
          dict(h='Зима', p='Лёд и мокрый снег датчик принимает за препятствие. Обычно хватает протереть его перчаткой.'),
          dict(h='Что датчик не увидит', p='Тонкий прут или низкий бордюр он может пропустить. Поэтому к датчикам часто добавляют камеру.')]
FAQ = [('Сколько стоит установка парктроников в Новосибирске?', f'Работа – от {rub(RABOTA)}. Датчики считаем отдельно: передний комплект Teyes R1 стоит {rub(TOVARY[R1])}, комплект R2 на оба бампера – от {rub(TOVARY[R2])}. Точную цену называем по машине: она зависит от бампера и количества датчиков.'),
       ('Можно поставить парктроники, если их не было с завода?', 'Да. Так сделали на Kia Rio, Toyota RAV4 и Nissan X-Trail: датчики врезали в бампер и подключили с нуля.'),
       ('Можно поставить только передние или только задние?', 'Да. Чаще начинают с задних. Передние добавляют, если паркуются носом к стене или не видят край капота.'),
       ('Парктроники будут работать без новой магнитолы?', 'Да, если выбрать систему со своим блоком и звуковым сигналом. Комплекты Teyes R1 и R2 работают только с магнитолами Teyes.'),
       ('С какими магнитолами Teyes работают парктроники R1 и R2?', 'CC4 Pro, CC4, CC4L, CC3 2K, CC3, CC3L, CC2 Plus, SPRO Plus, TPRO 2 и LUX ONE. Если не знаете свою модель, пришлите фото экрана.'),
       ('Что лучше: камера заднего вида или парктроники?', 'Лучше вместе: камера показывает, что сзади, а датчики – сколько до этого осталось. Если выбирать одно, начните с камеры. Датчики удобнее тем, кто забывает смотреть на экран.'),
       ('Можно врезать датчики в металлический или хромированный бампер?', 'Да, так сделали на Toyota Tundra. Край отверстия в металле нужно обработать, чтобы он не ржавел.'),
       ('Можно поставить парктроники и камеру за один заезд?', f'Да, так удобнее: обшивку снимаем один раз. Установка камеры заднего вида – от {rub(KAMERA)}.')]


def telo():
    g = BL.OTZ['ploshchadki'][0]
    fk = (f'<div class="tm-fk"><a href="#s-ceny"><b>от{NB}{rub(RABOTA)}</b>установка</a><a href="#s-ceny"><b>4 или 8</b>датчиков</a><a href="#s-raboty"><b>Наши работы</b>фото датчиков и экранов</a>'
          f'<a href="{g["url"]}" target="_blank" rel="noopener"><b>{g["ocenka"]} в{NB}{g["imya"]}</b>{g["ocenok"]}{NB}оценка</a></div>')
    hero = V.hero(P, P['geroy'], 'Расстояние до препятствий и камера заднего вида на экране Teyes CC4 в Toyota RAV4', fk).replace('Прислать фото панели', 'Написать в Telegram')
    im = lambda a, u: f'<a href="{B}{u}">{tip(a)}</a>' if u else tip(a)
    tr = [f'<tr><th scope="row">{im(a, u)}</th><td data-l="Что входит">{tip(b)}</td><td class="net" data-l="Цена за">{c}</td><td class="c" data-l="Цена"><b>{"от" + NB if ot else ""}{rub(d)}</b></td></tr>' for a, u, b, c, d, ot in CENY]
    kn = f'<div class="tm-bb"><a class="tm-b" href="{V.CENA}">Рассчитать стоимость</a><a class="tm-b tm-b--t" href="{S.TEL}">Позвонить</a></div>'
    t = hero + V.sec('s-korotko', 'Парктроники в Teyes Sibir: коротко', V.korotko(KOROTKO))
    t += V.sec('s-ceny', 'Сколько стоит установка парктроников', V.tablica(('Что ставим', 'Что входит', 'Цена за', 'Цена'), tr) + kn, 'Пришлите марку, год и фото бампера – назовём полную сумму до приезда.')
    t += V.sec('s-kakie', 'Какие парктроники выбрать', V.dva(KAKIE))
    t += V.sec('s-raboty', 'Наши работы с парктрониками', V.raboty(RABOTY) + f'<div class="tm-kn"><a class="tm-b tm-b--t" href="{B}/works/">Все работы центра</a></div>')
    t += (f'<section class="tm-s tm-us tm-c" id="s-ustanovka" aria-labelledby="s-ustanovka-h"><div><h2 id="s-ustanovka-h">Как проходит установка</h2><ol>' + ''.join(f'<li>{tip(x)}</li>' for x in SHAGI)
          + f'</ol><div class="tm-bb"><a class="tm-b" href="{V.CENA}">Записаться на установку</a></div></div><img src="{B}{V.FOTO}{W}227/kia-rio-parkmaster-control-unit-trunk.webp" width="1280" height="960" style="aspect-ratio:4/3;object-fit:cover" loading="lazy" decoding="async" alt="Блок управления парктрониками за обшивкой багажника Kia Rio"></section>')
    t += V.sec('s-vazhno', 'Что учесть до установки', V.dva(VAZHNO)) + O.sertifikat() + V.faq([dict(q=q, a=a) for q, a in FAQ])
    t += V.sec('s-eshche', 'Что ставят вместе с парктрониками', V.ssylki([('Камеры заднего вида и обзор 360°', '/services/camera360'), ('Магнитолы Teyes с установкой', '/services/installation_teyes'), ('Видеорегистраторы', '/services/dashcam'), ('Парктроники и камеры в магазине', '/store/accessories')]))
    t += V.cta('Поставим парктроники на вашу машину', 'Оставьте номер – спросим марку, год и куда нужны датчики, и назовём сумму до приезда.', 'Узнать цену')
    return f'<style>{V.CSS}{BL.CSS}</style><div class="tm" data-tm="usluga"><div class="tm-w">{t}</div></div>'


def shema():
    U = SITE + PUT
    foto = SITE + '/assets/raboty/173/' + P['geroy'].split('/')[-1] + '.webp'
    p = dict(P, faq=[dict(q=q, a=a) for q, a in FAQ])
    g = json.loads(re.search(r'>(.*)</script>', RB.aeo.shema(S, p, IZM), re.S)[1])
    of = lambda n, c, u: {'@type': 'Offer', 'name': n, 'url': SITE + u, 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': c, 'priceCurrency': 'RUB'}}
    for x in g['@graph']:
        if x['@type'] == 'Service':
            x.update(name='Установка парктроников в Новосибирске', serviceType='Установка парктроников', image=foto, offers=[of('Установка парктроников', RABOTA, PUT), of('Комплект Teyes R1, 4 датчика', TOVARY[R1], R1), of('Комплект Teyes R2, 8 датчиков', TOVARY[R2], R2)])
        if x['@type'] == 'WebPage':
            x.update(primaryImageOfPage=foto, datePublished=OPUBL)
    return '<script type="application/ld+json">' + json.dumps(g, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def stranica():
    chasti = RB.MS.karkas((O.PUB / 'services/installation_teyes/index.html').read_text('utf-8'))
    rab = types.SimpleNamespace(i=0, t=dict(polno='услуга', gl='datchiki'), sl=dict(okno='Оставьте номер. Менеджер спросит марку и год и посчитает датчики и работу одной суммой.'))
    RB.MS.okna = lambda *a: O.raz(RB.okno(chasti[3], rab), r'Работа №0: услуга – [^"]*', 'Парктроники: страница услуги')
    s = RB.MS.list_(*chasti, RB.MS.ne_rvat(telo()), shema(), dict(P, imya='x на x', vash=('', '')))
    s = s.replace(V.FOTO + '../', '/assets/')
    a, b = s.index('<!--tm-->'), s.index('<!--/tm-->')
    return s[:a] + legkie.legkie(s[a:b]) + s[b:]


def ssylki():
    """Слова про парктроники на других страницах ведут сюда."""
    n = 0
    for f in sorted({*O.PUB.glob('work/*/*parking-sensors/index.html'), O.PUB / 'services/camera360/index.html'}):
        bylo = s = f.read_bytes().decode('utf-8', 'surrogateescape')
        s = re.sub(r'<a href="[^"]*/services/camera360/?">(Установка парктроников</a>)', rf'<a href="{B}{PUT}/">\1', s)
        s = re.sub(r'<a href="[^"]*/services/camera360/?">(<b>Парктроники</b>)', rf'<a href="{B}{PUT}/">\1', s)
        if 'camera360' in str(f):
            s = re.sub(r'(<article class="tsb-item tsb-card">\s*<h3>)Парктроники(</h3>)', rf'\1<a href="{B}{PUT}/">Парктроники</a>\2', s)
        if s != bylo:
            f.write_bytes(s.encode('utf-8', 'surrogateescape'))
            n += 1
    return n


if __name__ == '__main__':
    f = O.PUB / PUT.strip('/') / 'index.html'
    f.parent.mkdir(exist_ok=True)
    s = stranica()
    assert len(re.findall(r'<h1\b', s)) == 1, 'H1 должен быть один'
    f.write_text(s, 'utf-8')
    print(PUT, len(s), '| title', len(P['title']), '| description', len(P['desc']), '| страниц со ссылками', ssylki())
