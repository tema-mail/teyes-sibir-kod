#!/usr/bin/env python3
"""Коммерческие страницы «магнитола Teyes на модель и кузов». Как завести новую модель – scripts/magnitoly/ZADANIE.md.

python3 scripts/magnitoly/sobrat.py camry --chernovik ПАПКА   образец для просмотра: noindex, без счётчика, заявки не уходят
python3 scripts/magnitoly/sobrat.py camry --boy               в public/ – только после «да» Артёма
Шапка, форма подбора и подвал – от /services/installation_teyes, вид – vid.py, тексты – teksty_<модель>.py, цены – data/magnitoly/<модель>-tovary.json.
"""
import hashlib, html, importlib, json, pathlib, re, shutil, subprocess, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/signalizacii'), str(R / 'scripts/magnitoly')]
import aeo
import bloki as BL
import shablon as S
import vid as V

B, SITE, NB, e, tip, rub = S.B, S.SITE, S.NB, html.escape, S.tip, S.rub
USTANOVKA, RAMKA = 5500, 5000   # Артём 28.12.2026: установка от 5 500 ₽; нет готового комплекта – цена магнитолы плюс рамка 5 000 ₽
FOTO = V.FOTO
LIN = {   # состав и порядок – Артём 28.12.2026. Цена «от» на странице – самая низкая; какой линейки она, рядом с ценой не уточняем
    'CC2': ('Навигация, музыка, звонки', 'Хватает для карт, приложений и камеры заднего вида.'),
    'CC3 2K': ('Чёткий экран 2K', 'Карта и камера видны в мелочах. Есть версия с обзором 360°.'),
    'CC4L': ('Новая линейка', 'Свежая модель Teyes для карт, музыки и приложений.'),
    'CC4 Pro': ('Самая мощная', 'Быстрее остальных и работает с цифровыми камерами: картинка чище, особенно в темноте.'),
    'CC4 12,3': ('Широкий экран 12,3 дюйма', 'Экран шире штатного места: карта и музыка рядом.'),
}


MIN_CENA = 15000   # дешевле комплектов не бывает: такая цена в карточке – опечатка (CR-V CC4 Pro за 6 359 ₽, 28.12.2026), на страницу не берём
LINEJKI_URL = {'cc4-pro': 'CC4 Pro', 'cc4l': 'CC4L', 'cc4': 'CC4', 'cc3-2k': 'CC3 2K', 'cc3l': 'CC3L', 'cc3': 'CC3', 'lux-one': 'LUX ONE'}


def razbor(t, T):
    """Кузов, вариант машины, линейка, экран и память – из адреса карточки; незнакомое имя роняет сборку. Кузов по годам решает T.kuzov (None – чужая машина, не берём). Карточка без годов – только если годы названы в T.BEZ_GODA."""
    p = t['put'].rsplit('/', 1)[1]
    g = re.search(r'((?:19|20)\d\d)-((?:19|20)\d\d)', p) or re.search(r'((?:19|20)\d\d)', p)
    if not g and not hasattr(T, 'BEZ_GODA'):
        return None
    a, b = (int(g[1]), int(g[2]) if len(g.groups()) > 1 else 2026) if g else T.BEZ_GODA
    k = T.kuzov(a, b, p)
    if k is None:
        return None
    m0 = re.search(r'(?:^|-)teyes-(?:(f\d)-)?(cc4-pro|cc4l|cc4|cc3-2k|cc3l|cc3|lux-one)(?:-|$)', p)
    l = LINEJKI_URL[m0[2]]
    m = re.search(r'-(\d+)-(\d+)gb', p)
    h = re.sub(r'^-?(?:12-3|\d+-\d+gb|6-128)-', '', p[m0.end():])   # хвост: рамка, машина, годы, руль
    f = re.search(r'-(f\d)$', re.sub(r'-(?:\d+-\d+gb|[ab])$', '', h)) or re.match(r'(?:ab?-|c-)?(f\d)-', h) or re.search(r'-(f[1-5])(?:-|$)(?!f)', p.replace('f1-f2-', '').replace('f2-f1-', ''))
    f = f or (m0 if m0[1] else None)
    c = re.search(r'-type-([a-d]+)(?:-|$)', h) or re.match(r'(ab?|[bcd])-', h) or re.search(r'(?:19|20)\d\d-([ab])$', re.sub(r'-\d+-\d+gb$', '', h))
    v = f'{a}–{b}' if b < 2026 else f'с {a}'
    if 'f1-left-hand-drive-f2-right-hand-drive' in p:   # одна карточка на две рамки
        return dict(t, k=k, l=l, sh='-12-3-' in p, pam=f'{m[1]}/{m[2]} ГБ' if m else t['pam'], v=v + ', рамка F1 – левый руль, F2 – правый', a=a, b=b)
    if 'us-edition' in p:
        v += ', из США'
    elif 'lhd-rhd' in p:
        v += {'l': ', левый руль', 'r': ', правый руль'}.get(h[0] if h[1] == '-' else '', '')
    elif re.search(r'-rhd|right-hand', p) or h.startswith('r-') and 'mercedes' not in t['put']:
        v += ', правый руль'
    elif re.search(r'-lhd|left-hand', p) or h.startswith('l-'):
        v += ', левый руль'
    elif 'grey' in p:
        v += ', серая панель, кнопки на руле'
    r = [f[1].upper()] if f else []
    if c and T.SLUG != 'camry':
        r.append('/'.join(c[1].upper()) if len(c[1]) == 2 else c[1].upper())
    if r:
        v += ', рамка ' + ' '.join(r)
    if T.SLUG == 'camry' and re.search(r'cc3l-[ab]-', p):
        v += ', рамка ' + p[len('teyes-cc3l-')].upper()
    v += T.metka(p) if hasattr(T, 'metka') else ''
    return dict(t, k=k, l=l, sh='-12-3-' in p or l == 'LUX ONE', pam=f'{m[1]}/{m[2]} ГБ' if m else t['pam'], v=v, a=a, b=b)


def cena(t):
    return ('от' + NB if t['ot'] else '') + rub(t['cena'])


def s_ramkoj(t):
    """Цена вместе с рамкой: у части карточек CC4 Pro прямо написано «рамка не входит в стоимость»."""
    return t['cena'] + (RAMKA if t.get('bez_ramki') else 0)


def skolko(n):
    return f'{n} комплект' + ('ов' if n % 100 in range(11, 15) or n % 10 in (0, 5, 6, 7, 8, 9) else '' if n % 10 == 1 else 'а')


def mini(ts):
    return min((s_ramkoj(t) for t in ts), default=None)


def tablica(ts, T):
    por = ['CC4L', 'CC3L', 'CC3', 'CC3 2K', 'CC4', 'CC4 Pro', 'LUX ONE']
    ts = sorted(ts, key=lambda t: (t['a'], t['b'], 'США' in t['v'], por.index(t['l']), t['sh'], t['cena']))
    def tr(t):
        n = f'Teyes {t["l"]}' + (' 12,3″' if t['sh'] and t['l'] != 'LUX ONE' else '')
        return (f'<tr><th scope="row"><a href="{B}{t["put"]}">{n}</a></th><td data-l="Для {T.IM}">{e(t["v"])}</td>'
                f'<td data-l="Память">{t["pam"] or "в карточке"}</td><td class="c" data-l="Цена"><b>{cena(t)}</b>{f"<small>+ рамка {rub(RAMKA)}</small>" if t.get("bez_ramki") else ""}</td></tr>')
    return V.tablica(['Комплект', ('Для какого ' if T.ROD == 'm' else 'Для какой ') + getattr(T, 'IMR', T.IM), 'Память', 'Цена'], [tr(t) for t in ts], n=6)


STILI = '<!--TM-STILI-->'   # общие стили: в бою – один файл на все страницы, в образце – внутри страницы


def stili(boy):
    css = V.CSS + BL.CSS
    if not boy:
        return f'<style>{css}</style>'
    (R / 'public' / FOTO.strip('/') / 'tm.css').write_text(css, 'utf-8')
    return f'<link rel="stylesheet" href="{B}{FOTO}tm.css?v={hashlib.sha256(css.encode()).hexdigest()[:8]}">'


def imya_l(l):
    return f'Teyes {l}' + ('″' if l.endswith('12,3') else '')


def iz_lin(t, l):
    return t['l'] == 'CC4' and t['sh'] if l == 'CC4 12,3' else t['l'] == l and not t['sh']


def vse_teksty(boy):
    out = []
    for f in sorted((R / 'scripts/magnitoly').glob('teksty_*.py')):
        try:
            out.append(importlib.import_module(f.stem))
        except Exception as x:   # образец собираем, даже если соседний файл ещё пишут; в бой – только когда целы все
            if boy:
                raise
            print('пропущен', f.name, x, file=sys.stderr)
    return out


def est(u):
    return (R / 'public' / u.strip('/') / 'index.html').exists()


class Model:
    slova = {}   # что ещё подставлять в тексты, кроме цен: страница марки добавляет число моделей (marki.py)

    def __init__(s, model, boy=False):
        s.boy = boy
        s.T = importlib.import_module('teksty_' + model)
        s.dir = R / 'data/magnitoly'
        d = json.loads((s.dir / f'{model}-tovary.json').read_text('utf-8'))
        s.data, s.ts = d['snyato'], [x for t in d['tovary'] if t['est'] and t['cena'] >= MIN_CENA and (x := razbor(t, s.T))]
        s.gu = json.loads((s.dir / 'linejki.json').read_text('utf-8'))['linejki']
        assert set(s.gu) == set(LIN), 'линейки в данных и на странице разошлись'
        s.kuz = {k['id']: k for k in s.T.KUZOVA}
        lishnie = {t['k'] for t in s.ts} ^ {k['id'] for k in s.T.KUZOVA if not k.get('bez_komplektov')}
        assert not lishnie, ('кузова в данных и в текстах разошлись', lishnie)
        s.im = lambda x: x if x.startswith(s.T.MARKA) else f'{s.T.MARKA} {x}'
        s.r = lambda zh, m: m if s.T.ROD == 'm' else zh

        a = '/services/alarm_installation'
        sl = set(s.T.SLUG.split('-'))   # страницы сигнализаций бывают на две модели сразу: allion-premio, vitz-yaris, harrier-venza
        para = [f'{a}/{s.T.MS}/{d.name}' for d in sorted((R / 'public' / a.strip('/') / s.T.MS).glob('*/')) if 'cross' not in sl and (sl <= set(d.name.split('-')) or set(d.name.split('-')) <= sl)]
        s.sign = next(u for u in (getattr(s.T, 'SIGN', f'{a}/{s.T.MS}/{s.T.SLUG}'), *para, f'{a}/{s.T.MS}', a) if est(u))
        wm = {'landrover': 'land_rover'}.get(s.T.MS, s.T.MS)   # разделы двух марок на сайте названы иначе, чем адрес страницы
        w = R / f'public/works/{wm}/index.html'   # раздел без единой работы этой марки (Volkswagen) – не ссылаемся
        s.works = f'/works/{wm}' if w.exists() and re.search(rf'href="{B}/(?!works|assets)[^"]*{wm.replace("_", "[_-]?")}', w.read_text('utf-8')) else None
        s.magazin = next(u for u in (f'/store/catalog/{ {"porsche": "porche"}.get(s.T.MS, s.T.MS)}', '/store/catalog') if est(u))
        ryad = [t for t in vse_teksty(boy) if t.MS == s.T.MS and (t.SLUG == s.T.SLUG or est(t.K))]   # по кругу: каждая модель марки получает ссылки от восьми соседних, а не все от одной
        i = [t.SLUG for t in ryad].index(s.T.SLUG)
        s.sosedi = [(f'Магнитола на {t.IM}', t.K) for t in (ryad[i + 1:] + ryad[:i])[:8]]
        s.odin = len(s.T.KUZOVA) == 1   # один кузов – без выбора кузова и сводки, сразу таблица комплектов

    def usil(s, k):
        """Марка штатного усилителя: одна на модель или словарь по кузовам ('' – главная); '' в ответе – у машины его не бывает."""
        u = getattr(s.T, 'USIL', 'JBL')
        return u.get(k, '') if isinstance(u, dict) else u

    def po(s, k):
        return [t for t in s.ts if not k or t['k'] == k]

    def ot(s, l, k):
        """Цена и карточка линейки: готовый комплект под кузов, а если его нет – магнитола плюс рамка. Широкому экрану нужна своя рамка: без комплекта цены нет (None), «уточним по фото» (Артём 29.12.2026)."""
        x = min((t for t in s.po(k) if iz_lin(t, l)), key=s_ramkoj, default=None)
        return (s_ramkoj(x), x['put']) if x else (None if l == 'CC4 12,3' else s.gu[l]['cena'] + RAMKA, s.gu[l]['put'])

    def ceny(s, k):
        """Линейки с ценой: их и отдаём в разметку, «от» и вилку."""
        return {l: c for l in LIN if (c := s.ot(l, k)[0])}

    def mini(s, k):
        return min([*s.ceny(k).values()] + [s_ramkoj(t) for t in s.po(k)])

    def linejki(s, k):
        im = s.im(s.kuz[k]['imya'] if k else s.T.IM)
        return V.linejki([(imya_l(l), s.gu[l]['foto'][0].replace(SITE, ''), *LIN[l], *s.ot(l, k)) for l in LIN], im)

    def adres(s, k):
        k0 = s.kuz.get(k, {})
        return s.T.K + (f'#{s.T.SLUG}-{k}' if k0.get('yakor') else f'/{k}/' if k else '/')

    def vybor_kuzova(s, krome=None):
        return V.kuzova([(s.adres(k['id']), k['foto'], s.im(k['imya']), k['imya'], k['gody'], k['korotko'], s.mini(k['id'])) for k in s.T.KUZOVA if k['id'] != krome])

    def svod(s):
        def tr(k):
            td = ''.join(f'<td data-l="{imya_l(l)}">{f"<b>от{NB}{rub(c)}</b>" if (c := s.ot(l, k["id"])[0]) else "уточним по фото"}</td>' for l in LIN)
            return f'<tr><th scope="row"><a href="{B}{s.adres(k["id"])}">{k["imya"]}</a>, {k["gody"]}</th>{td}</tr>'
        return V.tablica(['Кузов'] + [imya_l(l) for l in LIN], [tr(k) for k in s.T.KUZOVA], kl=' sv')

    def podstavit(s, x, k):
        ts = s.po(k)
        z = dict(min=rub(s.mini(k)), pk=rub(s.mini(k) + USTANOVKA), ust=rub(USTANOVKA), lux=rub(mini([t for t in s.ts if t['l'] == 'LUX ONE']) or 0), **s.slova)
        if isinstance(x, str):
            return re.sub(r'\{(\w+)\}', lambda m: z[m[1]], x)
        if isinstance(x, dict):
            return {a: s.podstavit(b, k) for a, b in x.items()}
        return [s.podstavit(b, k) for b in x] if isinstance(x, list) else x

    def kroshka_marki(s, polno, put):
        """Страница марки собрана (marki.py) – крошка идёт через неё: Toyota / Harrier; нет – как раньше, Toyota Harrier."""
        m = f'/services/installation_teyes/{s.T.MS}'
        return [(s.T.MARKA, m), (s.T.IM, put)] if est(m) else [(polno, put)]

    def kapsula(s, mn, mashiny, usil, prislat='год, фото панели с включённым зажиганием'):
        """Пары «термин – факт» для справки «коротко»."""
        return [('Цена', f'магнитола с рамкой от {rub(mn)}, вместе с установкой от {rub(mn + USTANOVKA)}'), ('Кто ставит', f'{aeo.BREND} – официальный дилер и сертифицированный сервис Teyes в Новосибирске'), ('Что даёт', 'замена штатной магнитолы, меню на русском, навигация, интернет, приложения и камеры'),
                ('Для каких машин', mashiny),
                ('Что прислать для подбора', prislat + (f', есть ли надпись {usil} на динамиках' if usil else '')),
                ('Где и когда', f'{aeo.BREND}, {aeo.ADRES}; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]

    def stoimost(s, im, mn, usil):
        st = [(f'от{NB}{rub(mn + USTANOVKA)}', f'Магнитола на {im} вместе с установкой'), (f'от{NB}{rub(mn)}', 'Магнитола Teyes с рамкой'), (f'от{NB}{rub(USTANOVKA)}', 'Установка магнитолы')]
        return V.tri(st) + f'<p class="tm-n">{tip(f"Камеры, {f'адаптер под {usil}' if usil else 'адаптеры'} и сложную проводку считаем отдельно. Сумму называем до приезда, по фото панели.")}</p>'

    def prizyvy(s):
        return (V.cta('Не нужно гадать, какая Teyes вам подойдёт', f'Оставьте заявку: менеджер объяснит разницу между моделями именно для {s.r("вашей", "вашего")} {getattr(s.T, "IMR", s.T.IM)} и под ваши задачи.', 'Оставить заявку'),
                V.cta('Узнайте точную стоимость под ваше авто', 'Скажите год и комплектацию. Посчитаем магнитолу, рамку и установку одной суммой.', 'Узнать точную стоимость'))

    def obshchie_voprosy(s, k, im, ru):
        """Три вопроса, которые есть на каждой странице: цены линеек, дилер, где поставить. ru – машина по-русски."""
        mn = s.mini(k)
        ceny = ', '.join(f'{imya_l(l)} – от {rub(c)}' for l, c in s.ceny(k).items() if l != 'CC2')
        shir = '' if 'CC4 12,3' in s.ceny(k) else ' Цену Teyes CC4 12,3″ уточним по фото панели.'
        return [dict(q=f'Какие модели Teyes есть на {im} и сколько они стоят?', a=f'Вместе с рамкой: {ceny}.{shir} Установка – от {rub(USTANOVKA)}. Разницу между ними покажем на включённых экранах в шоуруме.'),
                dict(q='Teyes Sibir – официальный дилер Teyes в Новосибирске?', a='Да. У нас сертификат авторизованного партнёра Teyes: продаём магнитолы, устанавливаем и обслуживаем по гарантии. Сертификат есть на этой странице, оригинал покажем в магазине.'),
                dict(q=f'Где в Новосибирске поставить магнитолу на {v_kogo(ru)}?', a=f'В {aeo.BREND}, на улице Сухарной, 35, корпус 13. Магнитола Teyes с рамкой на эту машину стоит от {rub(mn)}, вместе с установкой – от {rub(mn + USTANOVKA)}. Пришлите год и фото панели, назовём точную сумму до приезда.')]

    def stranica(s, k):
        p, ts, ku = s.podstavit(s.T.STR[k], k), s.po(k), s.kuz.get(k)
        p['put'] = s.T.K + (f'/{k}' if k else '')
        imya, IM, polno = s.im(ku['imya'] if k else s.T.IM), s.T.IM, s.im(s.T.IM)
        p['vash'] = (s.r('вашу ', 'ваш ') + IM, s.r('вашей ', 'вашего ') + getattr(s.T, 'IMR', IM))
        p['imya'] = f'Установка магнитолы Teyes на {imya}'
        p['kroshki'] = [('Главная', '/'), ('Установка магнитол в Новосибирске', '/services/installation_teyes'), *s.kroshka_marki(polno, s.T.K if k else None)] + ([(ku['imya'], None)] if k else [])
        mn, usil = s.mini(k), s.usil(k)
        fk = s.kapsula(mn, ku['gody'] + ' годов' if k else ', '.join(f'{x["imya"]} ({x["gody"]})' for x in s.T.KUZOVA), usil)
        im = ku['imya'] if k else IM
        cta1, cta2 = s.prizyvy()
        zr = BL.zamena(imya, s.T.ZAMENA[k]) + BL.rusifikaciya(imya, s.T.RUS[k]) + BL.diler(s.r('вашу ', 'ваш ') + IM)
        vyb = V.sec('mg-vybor', p['vybor']['zag'], V.dva(p['vybor']['kart']), p['vybor']['vstup']) if p.get('vybor') else ''
        if s.odin:
            sred = zr + vyb + V.sec('mg-lin', f'Какие Teyes ставим на {IM}', s.linejki('') + cta1, 'Цена – за магнитолу вместе с рамкой, без установки.') \
                + (V.sec('mg-kompl', f'Готовые комплекты на {IM} в магазине', tablica(ts, s.T), p.get('kompl', 'Нажмите на комплект – откроется карточка в магазине с описанием и фото.')) if ts else '')
        elif k:
            sred = zr + vyb \
                + V.sec('mg-lin', f'Какие Teyes ставим на {im}', s.linejki(k) + cta1, 'Цена – за магнитолу вместе с рамкой, без установки.') \
                + V.sec('mg-kompl', f'Готовые комплекты на {im} в магазине', tablica(ts, s.T), p.get('kompl', 'Нажмите на комплект – откроется карточка в магазине с описанием и фото.'))
        else:
            sred = V.sec('mg-kuzov', s.r('Выберите свою ', 'Выберите свой ') + IM, s.vybor_kuzova(), 'Рамка от одного кузова не подходит к другому. Начните с года выпуска.') + zr + vyb \
                + V.sec('mg-lin', f'Какие Teyes ставим на {IM}', s.linejki('') + cta1, 'Цена – за магнитолу вместе с рамкой, без установки.') \
                + V.sec('mg-svod', 'Цены по кузовам', s.svod(), 'Магнитола вместе с рамкой, без установки.') \
                + ''.join(V.sec(f'{s.T.SLUG}-{x["id"]}', x.get('yakor_zag', f'Магнитола на {x["imya"]} ({x["gody"]})'), tablica(s.po(x['id']), s.T) if s.po(x['id']) else '', x['yakor']) for x in s.T.KUZOVA if x.get('yakor'))
        p['faq'] = p['faq'] + s.obshchie_voprosy(k, im, imya.replace(polno, s.T.RU))
        chips = [(f'Все магнитолы для {s.T.MARKA}', s.magazin)] + [x for x in [getattr(s.T, 'STATYA', None)] if x] + [(f'Сигнализация на {IM}', s.sign), ('Все наши работы', '/works')] + (s.sosedi if not k else [])
        verh = [V.hero(p, p['geroy'], p.get('geroy_alt', f'Магнитола Teyes в салоне {imya}'), BL.fakty(mn + USTANOVKA)), V.sec('mg-cena', 'Сколько стоит с установкой', s.stoimost(im, mn, usil)), sred,
                V.sec('mg-raboty', f'Сделали {BL.RABOT}: посмотрите работы на ' + (p.get('raboty_na') or (IM if p.get('raboty_obshchie') or not k else im)), V.raboty(p['raboty']) + BL.raboty_niz(s.T.MARKA, s.works), 'Живые фото из нашего цеха. В каждой работе – что стояло, что поставили и как подключили.'), cta2,
                BL.otzyvy(p['put'], s.boy), BL.pochemu(IM),
                V.sec('mg-vazhno', p['vazhno_zag'], V.dva(p['vazhno'])), V.ustanovka(*getattr(s.T, 'USTANOVKA', ('c55-kamera', 'Проверка камеры заднего вида на экране Teyes в Toyota Camry'))),
                BL.dopy(im, s.sign, getattr(s.T, 'DOPY', {'kamera': 'c55-kamera', '360': 'land-cruiser-200-360'}), s.T.SLUG)]
        niz = [V.sec('mg-drugie', f'Другой кузов {IM}', s.vybor_kuzova(k)) if k else '', V.faq(p['faq']), V.sec('mg-korotko', f'Магнитола Teyes на {imya}: коротко', V.korotko(fk) + V.ssylki(chips))]
        blok = lambda x, st: f'<div class="tm" data-tm="magnitoly"{st}><div class="tm-w">{"".join(x)}</div></div>'
        return p, STILI + blok(verh, '') + '<!--FORMA-->' + blok(niz, ' style="padding-top:0"')

    def shema(s, p, k, telo):
        U, ts, imya = SITE + p['put'], s.po(k), s.im(s.kuz[k]['imya'] if k else s.T.IM)
        foto = dict((f, html.unescape(a)) for f, a in re.findall(rf'<img src="{B}{FOTO}((?!s-|o-|d-)[\w-]+)\.webp"[^>]*? alt="([^"]+)"', telo))
        baza = json.loads(re.search(r'>(.*)</script>', aeo.shema(S, p, s.data), re.S)[1])
        for x in baza['@graph']:
            if x['@type'] == 'Service':
                x.update(serviceType='Установка магнитолы', image=SITE + FOTO + p['geroy'] + '.webp', offers=[
                    {'@type': 'Offer', 'name': 'Установка магнитолы', 'url': U, 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': USTANOVKA, 'priceCurrency': 'RUB'}},
                    {'@type': 'AggregateOffer', 'name': 'Комплекты Teyes', 'url': U + ('#mg-lin' if not ts else '#mg-kompl' if k or s.odin else '#mg-svod'), 'lowPrice': s.mini(k), 'highPrice': max([s_ramkoj(t) for t in ts] + [*s.ceny(k).values()]), 'offerCount': len(ts) + sum(not any(iz_lin(t, l) for t in ts) for l in s.ceny(k)), 'priceCurrency': 'RUB'}],
                    hasOfferCatalog={'@type': 'OfferCatalog', 'name': f'Магнитолы Teyes на {imya}', 'itemListElement': [{'@type': 'Offer', 'name': f'{imya_l(l)} на {imya} с рамкой', 'url': SITE + s.ot(l, k)[1], 'price': s.ot(l, k)[0], 'priceCurrency': 'RUB', 'seller': {'@id': SITE + '/#org'}} for l in s.ceny(k)]})
            if x['@type'] == 'WebPage':
                x.update(primaryImageOfPage=SITE + FOTO + p['geroy'] + '.webp', datePublished=s.data, image=[{'@type': 'ImageObject', 'contentUrl': f'{SITE}{FOTO}{f}.webp', 'caption': a, 'creator': {'@id': SITE + '/#org'}} for f, a in foto.items()],
                         mentions={'@type': 'Car', 'name': imya, 'brand': {'@type': 'Brand', 'name': s.T.MARKA}, 'model': s.T.IM})
        return '<script type="application/ld+json">' + json.dumps(baza, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def v_kogo(ru):
    """Поставить на что: Нива – Ниву, Октавия – Октавию. Марки Киа и имя Санта Фе не склоняем."""
    return re.sub(r'\b(?!Киа\b|Санта\b)([А-ЯЁ][а-яё]{2,})([ая])\b', lambda m: m[1] + {'а': 'у', 'я': 'ю'}[m[2]], ru)


def ne_rvat(telo):
    """CX-5, CR-V, X-Trail не рвём на строке: оборачиваем, а не меняем дефис – поиск должен видеть обычное имя модели.
    Вокруг имени есть другой текст – весь текст ещё и в <bdi>: в кнопках и вопросах (flex) одно имя стало бы отдельной колонкой."""
    def w(t):
        n = re.sub(r'(?<![\w-])[A-Z][A-Za-z]{0,2}-[A-Za-z\d]{1,5}(?![\w-])', lambda m: f'<bdi class="tm-nr">{m[0]}</bdi>', t)
        return n if n == t or re.fullmatch(r'\s*<bdi class="tm-nr">[^<]*</bdi>\s*', n) else f'<bdi>{n}</bdi>'
    return ''.join(x if x.startswith('<') else w(x) for x in re.split(r'(<script.*?</script>|<style.*?</style>|<[^>]+>)', telo, flags=re.S))


def karkas(src):
    """Из страницы «Установка Teyes»: всё до первого экрана, форма подбора магнитолы, карта и подвал."""
    src = V.alt_formy(src)
    i = lambda r: src.index(f'<div id="{r}"')
    return src[:i('rec783390094')], src[i('rec780934750'):i('rec797375892')], src[i('rec782673558'):], src[i('rec786300000'):src.index('<div id="rec', i('rec786300000') + 9)]


def okna(obr, imya, vash, vash_r):
    """Два окна из живой формы сайта «Установка головного устройства»: точная стоимость (кнопки) и скидка 5 % (само, V.OKNO_JS). Имя формы видит менеджер в заявке."""
    out = ''
    for n, hook, zag, txt, form, kn in (
            ('786300901', 'tmcena', 'Узнать точную стоимость', f'Посчитаем магнитолу Teyes с установкой на {vash}', f'Точная стоимость Teyes: {imya}', 'Оставить заявку'),
            ('786300902', 'tmskidka', 'Скидка 5% на Teyes', f'Для {vash_r}. Оставьте заявку – менеджер расскажет подробности и назовёт точную цену.', f'Скидка 5% (окно): {imya}', 'Получить скидку 5%')):
        o = obr.replace('786300000', n).replace('golovnoeystroistvo', hook)
        for lid in sorted(set(re.findall(r'data-input-lid="(\d+)"', o))):
            o = o.replace(lid, lid[:-2] + n[-2:] + lid[-1])
        for r, z in ((r'(id="popuptitle_\d+">)[^<]*', zag), (r'(<div class="t702__descr[^>]*>)[^<]*', txt), (r'(name="tildaspec-formname"[^>]*value=")[^"]*', form), (r'(aria-label=")Установка головного устройства', zag), (r'(class="t-btnflex__text"[^>]*>)[^<]*', kn)):
            o, c = re.subn(r, lambda m: m[1] + e(z), o)
            assert c == 1, (hook, r, c)
        out += o
    return out + '<a href="#popup:tmskidka" id="tm-skidka" hidden tabindex="-1" aria-hidden="true">Скидка</a><script>' + V.OKNO_JS + '</script>'


def list_(do, forma, posle, okno, telo, sh, p):
    s = do + '<!--tm-->' + telo.replace('<!--FORMA-->', forma, 1) + '<!--/tm-->' + okna(okno, p['imya'].split(' на ')[1], *p['vash']) + posle
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    zam = [(r'<title>.*?</title>', f'<title>{e(p["title"])}</title>'), (r'<meta name="description"[^>]*>', f'<meta name="description" content="{e(p["desc"])}" />')]
    zam += [(rf'<meta property="og:{n}"[^>]*>', f'<meta property="og:{n}" content="{e(v)}" />') for n, v in (('title', p['title']), ('description', p['desc']), ('url', SITE + p['put']))]
    zam += [(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE + p["put"]}">')]
    for r, n in zam:
        s, c = re.subn(r, lambda m: n, s, count=1, flags=re.S)
        assert c, (p['put'], r)
    s = aeo.golova(s, S, p['put'], p['title'], p['desc'], p['klyuchi']).replace(SITE + aeo.OG, SITE + FOTO + p['geroy'] + '.webp')
    s = re.sub(r'\s*<meta property="og:image:(?:width|height)"[^>]*>', '', s)
    return s.replace('</head>', sh + '</head>', 1)


def shrifty(kuda):
    """Сайт не отдаёт шрифты на чужой адрес – в образце они лежат рядом."""
    f = '@font-face{font-family:TildaSans;font-weight:250 1000;font-display:swap;src:url("/teyes-sibir-kod/assets/fonts/tildasans/TildaSans-VF.woff2") format("woff2")}'
    f += re.sub(r'\s+', ' ', (R / 'public/assets/fonts/ge58d6b3b86.css').read_text('utf-8'))
    for u in set(re.findall(r'url\("([^"]+)"\)', f)):
        shutil.copy(R / 'public' / u.replace(B + '/', ''), kuda)
    return re.sub(r'url\("[^"]*/([^"/]+)"\)', r'url("KO../foto/\1")', f)


STOP = '''<script>(function(){function s(ev){var b=ev.target.closest&&ev.target.closest('form');if(!b)return;if(ev.type==='click'&&!ev.target.closest('[type=submit],.t-submit'))return;ev.preventDefault();ev.stopImmediatePropagation();alert('Это образец страницы: заявка не отправляется.')}window.addEventListener('submit',s,true);window.addEventListener('click',s,true)})()</script>'''


def chernovik(s, k, K, shr):
    """Просмотр не на домене сайта: адреса сайта абсолютные, свои страницы относительные, наружу ничего не уходит."""
    ko = '../' if k else ''
    s = s.replace(f'{B}{FOTO}', f'{ko}../foto/')
    s = re.sub(rf'href="{re.escape(B + K)}/([\w-]+)/"', lambda m: f'href="{ko}{m[1]}/"', s)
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


def gotovaya(M, k, chasti, st):
    """Страница целиком: тело, разметка, каркас сайта, общие стили."""
    p, telo = M.stranica(k)
    telo = re.sub(r'\b(CC3|CC4|' + '|'.join(map(re.escape, {M.T.IM.split()[-1], M.T.RU.split()[-1]})) + r') (\d{1,3}|Pro|2K|[A-ZА-Я]{1,2}\d*)\b', lambda m: m[1] + NB + m[2], telo)   # номер кузова не отрываем от модели
    s = list_(*chasti, ne_rvat(telo), M.shema(p, k, telo), p)
    s = s.replace(STILI, '').replace('</head>', st + '</head>', 1)
    if M.boy:   # копии фото 480 и 800 px кладутся в public/, образцу они не нужны
        from legkie import legkie
        s = legkie(s)
    return p, s


def podgotovka(boy, kuda, kartinki=True):
    """Общее для всех страниц запуска: каркас живой страницы, картинки, шрифты образца, стили."""
    src = (R / 'public/services/installation_teyes/index.html').read_text('utf-8') if boy else subprocess.run(['curl', '-sfL', SITE + '/services/installation_teyes/'], capture_output=True, text=True, check=True).stdout
    kuda.mkdir(parents=True, exist_ok=True)
    for f in (R / 'data/magnitoly/kartinki').glob('*.webp') if kartinki else ():
        shutil.copy(f, kuda)
    return karkas(src), '' if boy else shrifty(kuda), stili(boy)


if __name__ == '__main__':
    modeli, rezhim = sys.argv[1].split(','), sys.argv[2]   # несколько моделей сразу – через запятую
    boy = rezhim == '--boy'
    out = None if boy else pathlib.Path(sys.argv[3]).expanduser()
    chasti, shr, st = podgotovka(boy, R / 'public' / FOTO.strip('/') if boy else out / 'foto')
    for model in modeli:
        M = Model(model, boy)
        for k in M.T.STR:
            p, s = gotovaya(M, k, chasti, st)
            f = R / 'public' / p['put'].strip('/') / 'index.html' if boy else out / model / k / 'index.html'
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(s if boy else chernovik(s, k, M.T.K, shr), 'utf-8')
            print(p['put'], len(M.po(k)), 'комплектов, title', len(p['title']), 'desc', len(p['desc']))
