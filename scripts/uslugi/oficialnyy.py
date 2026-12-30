#!/usr/bin/env python3
"""Официальный центр Teyes и установка магнитол: python3 scripts/uslugi/oficialnyy.py   (повторный запуск безопасен)

Решение Артёма 29.12.2026: выходить как официальный установочный центр и дилер Teyes, обогнать teyes.nsk.ru.
1. title, description, og и H1 главной и трёх услуг; главная отвечает за «официальный», страница услуги – за «установку магнитол».
2. Главная: сертификат сразу под первым экраном, разметка компании.
3. /services/installation_teyes: что останется после установки, этапы, вопросы; разметка услуги и вопросов.
4. /services/russification_of_cars: навигация (отдельной страницы не делаем).
5. Крошка страниц моделей ведёт на услугу словами «Установка магнитол в Новосибирске».
Строка шапки и подвал общие для всего сайта, они в scripts/boevaya.py. Порядок: после magnitoly/svyazi.py.
"""
import json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/signalizacii'), str(R / 'scripts/magnitoly')]
import bloki as BL
import shablon as S
import svyazi
import vid as V

PUB, B, tip, SITE = R / 'public', S.B, S.tip, S.SITE
USL = '/services/installation_teyes'
KROSHKA = 'Установка магнитол в Новосибирске'
ORG = {'@context': 'https://schema.org', '@type': 'AutoPartsStore', '@id': SITE + '/#org', 'name': 'TEYES SIBIR',   # то же, что orgLd() в site/src/lib/seo.ts
       'description': 'Официальный дилер и установочный центр Teyes в Новосибирске', 'url': SITE,
       'logo': SITE + '/assets/tild3935-3364-4936-b736-333661316232/Group_1171274900_1.webp', 'telephone': '+79954379266', 'email': 'teyes.sibir@gmail.com',
       'address': {'@type': 'PostalAddress', 'addressCountry': 'RU', 'addressLocality': 'Новосибирск', 'streetAddress': 'ул. Сухарная 35, корпус 13, 1 этаж, помещение 110'},
       'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], 'opens': '11:00', 'closes': '19:00'}],
       'sameAs': ['https://t.me/teyesnsk', 'https://max.ru/u/f9LHodD0cOIZA7d2zjv9u58KlP3UrPMBNzvz2AvowOpzOTYuiVKkocPZTXo'],
       'hasCredential': {'@type': 'EducationalOccupationalCredential', 'name': 'Сертификат официального представителя Teyes в Новосибирске', 'url': SITE + '/certificates'}}

META = {   # страница: title, description, H1 (с переносами под макет), старый H1 – по нему видно, что страница та самая
    '': ('Официальный дилер и установочный центр Teyes в Новосибирске',
         'Teyes (Тиайс) в Новосибирске: официальный представитель с сертификатом. Магнитолы, установка, гарантия. Сухарная, 35, корпус 13.',
         'Официальный дилер и&nbsp;установочный центр Teyes в&nbsp;Новосибирске'),
    USL: ('Установка магнитол в Новосибирске – официальный центр Teyes',
          'Установка автомагнитол на Android в Новосибирске: подберём Teyes и рамку под вашу машину, подключим руль и камеру. Сухарная, 35, корпус 13.',
          'Установка магнитол<br> в&nbsp;Новосибирске –<br> официальный центр Teyes'),
    '/services/installing_sound_insulation': ('Шумоизоляция авто в Новосибирске – от 3 000 ₽ за элемент',
          'Шумоизоляция автомобиля в Новосибирске: двери, пол, арки, крыша или вся машина. От 3 000 ₽ за элемент, срок – от 1 дня. Сухарная, 35, корпус 13.',
          'Шумоизоляция авто в&nbsp;Новосибирске – от&nbsp;3&nbsp;000&nbsp;₽ за&nbsp;элемент'),
    '/services/russification_of_cars': ('Русификация авто в Новосибирске: китайские, японские, корейские',
          'Русификация автомобилей в Новосибирске: русский язык, навигация, приложения и SIM-карта. Китайские, японские и корейские машины. Сухарная, 35, корпус 13.',
          'Русификация авто<br> в&nbsp;Новосибирске: <br><span style="font-size:.62em">китайские, японские, корейские</span>'),
}

RABOTAET = [('Кнопки на руле', 'подключаем через CAN-адаптер; список кнопок сверяем по вашей машине до покупки'),
            ('Камера заднего вида', 'заводскую можно сохранить или поставить новую, картинка будет на весь экран'),
            ('Заводской усилитель', 'если на динамиках надпись JBL или Pioneer, скажите об этом до заказа: понадобится другой адаптер'),
            ('Салон', 'экран встаёт в рамку под вашу панель, подключаем через переходники')]
FAQ = [('Сколько стоит установка магнитолы в Новосибирске?', 'Цены на работу – в таблице «Стоимость установки» на этой странице. Магнитола Teyes вместе с рамкой стоит от 21 900 ₽. Пришлите год машины и фото панели – назовём полную сумму до приезда.'),
       ('Сколько времени занимает установка?', 'Обычно 3–5 часов. С камерами кругового обзора или сигнализацией дольше: срок скажем при записи.'),
       ('Кнопки на руле и камера заднего вида будут работать?', 'Для этого в подключение входит CAN-адаптер. Что именно сохранится, зависит от года и комплектации, поэтому список функций сверяем по вашей машине до покупки.'),
       ('Как понять, какая магнитола подойдёт?', 'Нужны марка, модель, год и фото панели с включённым зажиганием. У одного кузова бывает несколько рамок, и на фото разницу видно сразу.'),
       ('Можно посмотреть магнитолу до установки?', 'Да. В шоуруме на Сухарной включены разные Teyes: сравните экран, скорость и меню, потом выберете.'),
       ('Мастер может приехать ко мне?', 'Да, выездная установка есть, выезд оплачивается отдельно. Цену назовём, когда узнаем адрес и машину.'),
       ('Teyes Sibir – официальный установочный центр Teyes?', 'Да. У нас сертификат официального представителя Teyes в Новосибирске: продаём магнитолы, устанавливаем и обслуживаем по гарантии. Гарантия на магнитолы Teyes – 3 года. Оригинал покажем в магазине.')]


def raz(s, r, na, n=1):
    s, c = re.subn(r, lambda m: na(m) if callable(na) else na, s, flags=re.S)
    assert c == n, (r, c)
    return s


def meta(s, title, desc, h1):
    e = S.e
    s = raz(s, r'<title>.*?</title>', f'<title>{e(title)}</title>')
    s = raz(s, r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + e(desc), 2)
    s = raz(s, r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(title))
    return raz(s, r"(<h1 class='tn-atom'[^>]*>).*?(</h1>)", lambda m: m[1] + h1 + m[2])


def ld(s, *xs):
    return svyazi.vstavit(s, 'tm-ld', ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in xs), '</head>')


# Блок стоит посреди страницы: место под шапку и отступ первой секции не нужны, ~120 px уже даёт блок Tilda над ним.
# Артём 29.12.2026: «зачем воздуха столько» – на главной было 399 px. Второе правило – для списка моделей, он идёт следом за нашим блоком.
VNUTRI = '<style>.tm.tm--v,.tm--v~.tm{padding-top:0}.tm--v>.tm-w>:first-child,.tm--v~.tm>.tm-w>:first-child{margin-top:0}</style>'


def blok(telo, css=True):
    return (f'<style>{V.CSS}{BL.CSS}</style>' if css else '') + VNUTRI + f'<div class="tm tm--v"><div class="tm-w">{telo}</div></div>'


def sertifikat():
    """Блок сертификата со страниц моделей, но про компанию целиком: на главной машины ещё нет."""
    s = BL.diler('машину')
    s = raz(s, r'(<h2 id="mg-diler-h">).*?</h2><p>.*?</p><ul class="tm-ga">.*?</ul>', lambda m: m[1] + tip('Сертификат официального представителя Teyes в Новосибирске') + '</h2><p>'
            + tip('Teyes (Тиайс) выдал его за право продавать магнитолы, ставить их и обслуживать по гарантии. Всё это делаем в одном месте, на Сухарной, 35, корпус 13.') + '</p>'
            + BL.galki([('Оригинальные Teyes', 'магнитолы, камеры и рамки из нашего магазина'), ('Свой цех', 'сделали больше 1000 машин'), ('Гарантия у нас же', 'с вопросом приезжаете туда, где магнитолу ставили')]))
    return raz(s, r'(<button type="button" class="tm-l".*?</button>)', lambda m: f'<div class="tm-kn"><a class="tm-b" href="{B}{USL}/">Установка магнитол</a><a class="tm-b tm-b--t" href="{B}/store/catalog_teyes/">Купить магнитолу Teyes</a></div>' + m[1])


def glavnaya(s):
    s = svyazi.vstavit(s, 'tm-of', blok(sertifikat()), '<div id="rec783138916"')
    s = re.sub(r"(<div class='tn-atom'field='tn_text_1723111621061'>).*?</div>", lambda m: m[1] + 'Продаём, ставим и обслуживаем по сертификату Teyes<br /><ul><li data-list="bullet">Магнитолы Teyes и камеры</li><li data-list="bullet">Сигнализации с автозапуском</li><li data-list="bullet">Автозвук и шумоизоляция</li><li data-list="bullet">Русификация авто</li></ul></div>', s, count=1, flags=re.S)
    s = re.sub(r'Установка мультимедийных(\s*(?:<br\s*/?>)?\s*)центров и(\s|&nbsp;)аксессуаров', r'Установка магнитол\1Teyes и\2аксессуаров', s)
    return ld(s, ORG)


def ustanovka(s):
    f = S.FORMA
    # первый экран на телефоне – отдельный текст, H1 там скрыт
    s = re.sub(r"(<div class='tn-atom'[^>]*><strong>)Подбор и(?:\s|&nbsp;)установка мультимедиа(?:(?!</div>).)*?(</strong></div>)", lambda m: m[1] + META[USL][2] + m[2], s, flags=re.S)
    telo = BL.polovina('mg-rabotaet', 'Что будет работать после установки', [('rio-3-do', 'Штатная магнитола Kia Rio до замены', 'До'), ('rio-3-posle', 'Магнитола Teyes в той же Kia Rio после установки', 'После')], f'<p>{tip("Перед установкой сверяем машину по фото панели и говорим, что сохранится. После – проверяем это вместе с вами.")}</p>' + BL.galki(RABOTAET))
    telo += V.ustanovka('s-shourum', 'Экраны Teyes в шоуруме Teyes Sibir').replace(V.CENA, f)
    telo += V.faq([dict(q=q, a=a) for q, a in FAQ])
    s = svyazi.vstavit(s, 'tm-ust', blok(telo, css=False), '<!--tm-hab-->')
    usl = {'@context': 'https://schema.org', '@type': 'Service', 'name': 'Установка магнитол в Новосибирске', 'serviceType': 'Установка автомагнитол', 'url': SITE + USL,
           'areaServed': {'@type': 'City', 'name': 'Новосибирск'}, 'provider': {'@id': ORG['@id']}}
    kr = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate((('Главная', SITE + '/'), (KROSHKA, SITE + USL)))]}
    vo = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    return ld(s, ORG, usl, kr, vo)


def rusifikaciya(s):
    g = [('Китайские машины', 'ставим на заводской экран русский язык, Яндекс Карты или 2ГИС и другие приложения'), ('Японские и корейские', 'если заводской экран на японском или корейском, меняем магнитолу на Teyes: меню сразу на русском'),
         ('Карты больше не устаревают', 'приложения обновляются через интернет сами, без поездок в сервис'), ('Пробки и камеры', 'работают через SIM-карту или интернет телефона')]
    telo = BL.polovina('mg-navigaciya', 'Обновление навигации в машине', [('rio-4-karta', 'Навигация с картой на экране Teyes')], f'<p>{tip("Старые карты в заводской навигации меняем на приложения, которыми вы пользуетесь в телефоне. Напишите марку, год и страну, откуда машина, – подскажем, что подойдёт.")}</p>' + BL.galki(g)
                       + f'<div class="tm-bb"><a class="tm-b" href="{S.FORMA}">Узнать цену</a><a class="tm-b tm-b--t" href="{B}{USL}/">Установка магнитол Teyes</a></div>')
    return svyazi.vstavit(s, 'tm-nav', blok(telo), '<div id="rec1985628811"')


if __name__ == '__main__':
    for put, m in META.items():
        f = PUB / put.strip('/') / 'index.html'
        s = meta(f.read_text('utf-8'), *m)
        s = {'': glavnaya, USL: ustanovka, '/services/russification_of_cars': rusifikaciya}.get(put, lambda x: x)(s)
        f.write_text(s, 'utf-8')
        print(put or '/', 'title', len(m[0]), 'description', len(m[1]))
    n = 0
    for f in sorted((PUB / USL.strip('/')).glob('*/**/index.html')):
        s = f.read_text('utf-8')
        z = s.replace(f'href="{B}{USL}/">Установка Teyes</a></li>', f'href="{B}{USL}/">{KROSHKA}</a></li>').replace('"position": 2, "name": "Установка Teyes"', f'"position": 2, "name": "{KROSHKA}"')
        if z != s:
            f.write_text(z, 'utf-8')
            n += 1
    m = 0
    for f in PUB.rglob('index.html'):   # Артём 28.12.2026: «больше 1000 машин»; на старых страницах висело «более 100 установок»
        s = f.read_text('utf-8', errors='surrogateescape')
        z = s.replace('Наши специалисты сделали уже более 100 установок и мы смело можем гарантировать нашим клиентам качество работ', 'Мы сделали уже больше 1000 машин и отвечаем за качество каждой установки')
        if z != s:
            f.write_text(z, 'utf-8', errors='surrogateescape')
            m += 1
    print('крошек', n, '| «больше 1000 машин»', m)
