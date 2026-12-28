#!/usr/bin/env python3
"""Коммерческие страницы «магнитола Teyes на модель и кузов».

python3 scripts/magnitoly/sobrat.py camry --chernovik ПАПКА   образец для просмотра: noindex, без счётчика, заявки не уходят
python3 scripts/magnitoly/sobrat.py camry --boy               в public/ – только после «да» Артёма
Шапка, форма подбора и подвал – от /services/installation_teyes, вид – vid.py, тексты – teksty_<модель>.py, цены – data/magnitoly/<модель>-tovary.json.
"""
import html, importlib, json, pathlib, re, shutil, subprocess, sys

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


def tablica(ts):
    por = ['CC4L', 'CC3L', 'CC4', 'CC4 Pro', 'LUX ONE']
    ts = sorted(ts, key=lambda t: (t['a'], t['b'], 'США' in t['v'], por.index(t['l']), t['sh'], t['cena']))
    def tr(t):
        n = f'Teyes {t["l"]}' + (' 12,3″' if t['sh'] and t['l'] != 'LUX ONE' else '')
        return (f'<tr><th scope="row"><a href="{B}{t["put"]}">{n}</a></th><td data-l="Для Camry">{e(t["v"])}</td>'
                f'<td data-l="Память">{t["pam"] or "в карточке"}</td><td class="c" data-l="Цена"><b>{cena(t)}</b></td></tr>')
    return V.tablica(['Комплект', 'Для какой Camry', 'Память', 'Цена'], [tr(t) for t in ts], n=6)


def imya_l(l):
    return f'Teyes {l}' + ('″' if l.endswith('12,3') else '')


def iz_lin(t, l):
    return t['l'] == 'CC4' and t['sh'] if l == 'CC4 12,3' else t['l'] == l and not t['sh']


class Model:
    def __init__(s, model):
        s.T = importlib.import_module('teksty_' + model)
        s.dir = R / 'data/magnitoly'
        d = json.loads((s.dir / f'{model}-tovary.json').read_text('utf-8'))
        s.data, s.ts = d['snyato'], [razbor(t) for t in d['tovary'] if t['est']]
        s.gu = json.loads((s.dir / 'linejki.json').read_text('utf-8'))['linejki']
        assert set(s.gu) == set(LIN), 'линейки в данных и на странице разошлись'
        s.kuz = {k['id']: k for k in s.T.KUZOVA}
        assert {t['k'] for t in s.ts} == set(s.kuz), 'кузова в данных и в текстах разошлись'

    def po(s, k):
        return [t for t in s.ts if not k or t['k'] == k]

    def ot(s, l, k):
        """Цена и карточка линейки: готовый комплект под кузов, а если его нет – магнитола плюс рамка."""
        x = min((t for t in s.po(k) if iz_lin(t, l)), key=lambda t: t['cena'], default=None)
        return (x['cena'], x['put']) if x else (s.gu[l]['cena'] + RAMKA, s.gu[l]['put'])

    def mini(s, k):
        return min([s.ot(l, k)[0] for l in LIN] + [t['cena'] for t in s.po(k)])

    def linejki(s, k):
        return V.linejki([(imya_l(l), s.gu[l]['foto'][0].replace(SITE, ''), *LIN[l], *s.ot(l, k)) for l in LIN])

    def adres(s, k):
        k0 = s.kuz.get(k, {})
        return s.T.K + (f'#camry-{k}' if k0.get('yakor') else f'/{k}/' if k else '/')

    def vybor_kuzova(s, krome=None):
        return V.kuzova([(s.adres(k['id']), k['foto'], k['imya'], k['gody'], k['korotko'], s.mini(k['id'])) for k in s.T.KUZOVA if k['id'] != krome])

    def svod(s):
        def tr(k):
            td = ''.join(f'<td data-l="{imya_l(l)}"><b>от{NB}{rub(s.ot(l, k["id"])[0])}</b></td>' for l in LIN)
            return f'<tr><th scope="row"><a href="{B}{s.adres(k["id"])}">{k["imya"]}</a>, {k["gody"]}</th>{td}</tr>'
        return V.tablica(['Кузов'] + [imya_l(l) for l in LIN], [tr(k) for k in s.T.KUZOVA], kl=' sv')

    def podstavit(s, x, k):
        ts = s.po(k)
        z = dict(min=rub(s.mini(k)), pk=rub(s.mini(k) + USTANOVKA), ust=rub(USTANOVKA), lux=rub(mini([t for t in s.ts if t['l'] == 'LUX ONE']) or 0))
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
        mn = s.mini(k)
        fk = [('Цена', f'магнитола с рамкой от {rub(mn)}, вместе с установкой от {rub(mn + USTANOVKA)}'), ('Кто ставит', f'{aeo.BREND} – официальный дилер и сертифицированный сервис Teyes в Новосибирске'), ('Что даёт', 'замена штатной магнитолы, меню на русском, навигация, интернет, приложения и камеры'),
              ('Для каких машин', ku['gody'] + ' годов' if k else ', '.join(f'{x["imya"]} ({x["gody"]})' for x in s.T.KUZOVA)),
              ('Что прислать для подбора', 'год, фото панели с включённым зажиганием, есть ли надпись JBL на динамиках'),
              ('Где и когда', f'{aeo.BREND}, {aeo.ADRES}; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]
        im = ku['imya'] if k else 'Camry'
        st = [(f'от{NB}{rub(mn + USTANOVKA)}', f'Магнитола на {im} вместе с установкой'), (f'от{NB}{rub(mn)}', 'Магнитола Teyes с рамкой'), (f'от{NB}{rub(USTANOVKA)}', 'Установка магнитолы')]
        cta1 = V.cta('Не нужно гадать, какая Teyes вам подойдёт', f'Оставьте заявку: менеджер объяснит разницу между моделями именно для вашей Camry и под ваши задачи.', 'Оставить заявку')
        cta2 = V.cta('Узнайте точную стоимость под ваше авто', 'Скажите год и комплектацию. Посчитаем магнитолу, рамку и установку одной суммой.', 'Узнать точную стоимость')
        nt = f'<p class="tm-n">{tip("Камеры, адаптер под JBL и сложную проводку считаем отдельно. Сумму называем до приезда, по фото панели.")}</p>'
        zr = BL.zamena(imya, s.T.ZAMENA[k]) + BL.rusifikaciya(imya, s.T.RUS[k]) + BL.diler('Camry')
        if k:
            sred = zr + (V.sec('mg-vybor', p['vybor']['zag'], V.dva(p['vybor']['kart']), p['vybor']['vstup']) if p.get('vybor') else '') \
                + V.sec('mg-lin', f'Какие Teyes ставим на {im}', s.linejki(k) + cta1, 'Цена – за магнитолу вместе с рамкой, без установки.') \
                + V.sec('mg-kompl', f'Готовые комплекты на {im} в магазине', tablica(ts), p.get('kompl', 'Нажмите на комплект – откроется карточка в магазине с описанием и фото.'))
        else:
            sred = V.sec('mg-kuzov', 'Выберите свою Camry', s.vybor_kuzova(), 'Рамка от одного кузова не подходит к другому. Начните с года выпуска.') + zr \
                + V.sec('mg-lin', 'Какие Teyes ставим на Camry', s.linejki('') + cta1, 'Цена – за магнитолу вместе с рамкой, без установки.') \
                + V.sec('mg-svod', 'Цены по кузовам', s.svod(), 'Магнитола вместе с рамкой, без установки.') \
                + V.sec('camry-80', 'Магнитола на Camry 80 (с 2024 года)', tablica(s.po('80')), 'На новую Camry в магазине два комплекта, оба с экраном 12,3 дюйма. Перед заказом сверяем рамку по фото вашей панели.')
        p['faq'] = p['faq'] + [dict(q='Teyes Sibir – официальный дилер Teyes в Новосибирске?', a='Да. У нас сертификат авторизованного партнёра Teyes: продаём магнитолы, устанавливаем и обслуживаем по гарантии. Сертификат есть на этой странице, оригинал покажем в магазине.'), dict(q=f'Где в Новосибирске поставить магнитолу на {imya.replace("Toyota Camry", "Камри")}?', a=f'В {aeo.BREND}, на улице Сухарной, 35, корпус 13. Магнитола Teyes с рамкой на эту машину стоит от {rub(mn)}, вместе с установкой – от {rub(mn + USTANOVKA)}. Пришлите год и фото панели, назовём точную сумму до приезда.')]
        chips = [('Все магнитолы для Toyota', '/store/catalog/toyota'), ('Статья: мультимедиа в Camry', '/multimedia_teyes/toyota/toyota_camry'), ('Сигнализация на Camry', '/services/alarm_installation/toyota/camry'), ('Все наши работы', '/works')]
        verh = [V.hero(p, p['geroy'], f'Магнитола Teyes в салоне {imya}', BL.fakty(mn + USTANOVKA)), V.sec('mg-cena', 'Сколько стоит с установкой', V.tri(st) + nt), sred,
                V.sec('mg-raboty', f'Сделали {BL.RABOT}: посмотрите работы на ' + ('Camry' if p.get('raboty_obshchie') or not k else im), V.raboty(p['raboty']) + BL.raboty_niz('Toyota', '/works/toyota'), 'Живые фото из нашего цеха. В каждой работе – что стояло, что поставили и как подключили.'), cta2,
                BL.otzyvy('Toyota', 'Camry'), BL.pochemu('Camry'),
                V.sec('mg-vazhno', p['vazhno_zag'], V.dva(p['vazhno'])), V.ustanovka('c55-kamera', 'Проверка камеры заднего вида на экране Teyes в Toyota Camry'),
                BL.dopy(im, '/services/alarm_installation/toyota/camry', dict(kamera='c55-kamera', **{'360': 'c55-360-posle'}))]
        niz = [V.sec('mg-drugie', 'Другой кузов Camry', s.vybor_kuzova(k)) if k else '', V.faq(p['faq']), V.sec('mg-korotko', f'Магнитола Teyes на {imya}: коротко', V.korotko(fk) + V.ssylki(chips))]
        blok = lambda x, st: f'<div class="tm" data-tm="magnitoly"{st}><div class="tm-w">{"".join(x)}</div></div>'
        return p, f'<style>{V.CSS}{BL.CSS}</style>' + blok(verh, '') + '<!--FORMA-->' + blok(niz, ' style="padding-top:0"')

    def shema(s, p, k):
        U, ts = SITE + p['put'], s.po(k)
        baza = json.loads(re.search(r'>(.*)</script>', aeo.shema(S, p, s.data), re.S)[1])
        for x in baza['@graph']:
            if x['@type'] == 'Service':
                x.update(serviceType='Установка магнитолы', image=SITE + FOTO + p['geroy'] + '.webp', offers=[
                    {'@type': 'Offer', 'name': 'Установка магнитолы', 'url': U, 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': USTANOVKA, 'priceCurrency': 'RUB'}},
                    {'@type': 'AggregateOffer', 'name': 'Комплекты Teyes', 'url': U + ('#mg-kompl' if k else '#mg-svod'), 'lowPrice': s.mini(k), 'highPrice': max(t['cena'] for t in ts), 'offerCount': len(ts) + sum(not any(iz_lin(t, l) for t in ts) for l in LIN), 'priceCurrency': 'RUB'}])
            if x['@type'] == 'WebPage':
                x.update(primaryImageOfPage=SITE + FOTO + p['geroy'] + '.webp', datePublished=s.data)
        return '<script type="application/ld+json">' + json.dumps(baza, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def karkas(src):
    """Из страницы «Установка Teyes»: всё до первого экрана, форма подбора магнитолы, карта и подвал."""
    i = lambda r: src.index(f'<div id="{r}"')
    return src[:i('rec783390094')], src[i('rec780934750'):i('rec797375892')], src[i('rec782673558'):], src[i('rec786300000'):src.index('<div id="rec', i('rec786300000') + 9)]


def okna(obr, imya):
    """Два окна из живой формы сайта «Установка головного устройства»: точная стоимость (кнопки) и скидка 5 % (само, V.OKNO_JS). Имя формы видит менеджер в заявке."""
    out = ''
    for n, hook, zag, txt, form, kn in (
            ('786300901', 'tmcena', 'Узнать точную стоимость', f'Посчитаем магнитолу Teyes с установкой на вашу {imya.split(" ")[1]}', f'Точная стоимость Teyes: {imya}', 'Оставить заявку'),
            ('786300902', 'tmskidka', 'Скидка 5% на Teyes', f'Для вашей {imya.split(" ")[1]}. Оставьте заявку – менеджер расскажет подробности и назовёт точную цену.', f'Скидка 5% (окно): {imya}', 'Получить скидку 5%')):
        o = obr.replace('786300000', n).replace('golovnoeystroistvo', hook)
        for lid in sorted(set(re.findall(r'data-input-lid="(\d+)"', o))):
            o = o.replace(lid, lid[:-2] + n[-2:] + lid[-1])
        for r, z in ((r'(id="popuptitle_\d+">)[^<]*', zag), (r'(<div class="t702__descr[^>]*>)[^<]*', txt), (r'(name="tildaspec-formname"[^>]*value=")[^"]*', form), (r'(aria-label=")Установка головного устройства', zag), (r'(class="t-btnflex__text"[^>]*>)[^<]*', kn)):
            o, c = re.subn(r, lambda m: m[1] + e(z), o)
            assert c == 1, (hook, r, c)
        out += o
    return out + '<a href="#popup:tmskidka" id="tm-skidka" hidden tabindex="-1" aria-hidden="true">Скидка</a><script>' + V.OKNO_JS + '</script>'


def list_(do, forma, posle, okno, telo, sh, p):
    s = do + '<!--tm-->' + telo.replace('<!--FORMA-->', forma, 1) + '<!--/tm-->' + okna(okno, p['imya'].split(' на ')[1]) + posle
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
    src = (R / 'public/services/installation_teyes/index.html').read_text('utf-8') if boy else subprocess.run(['curl', '-sfL', SITE + '/services/installation_teyes/'], capture_output=True, text=True, check=True).stdout
    chasti = karkas(src)
    kuda = R / 'public' / FOTO.strip('/') if boy else out / 'foto'
    kuda.mkdir(parents=True, exist_ok=True)
    for f in (M.dir / 'kartinki').glob('*.webp'):
        shutil.copy(f, kuda)
    shr = '' if boy else shrifty(kuda)
    for k in M.T.STR:
        p, telo = M.stranica(k)
        telo = re.sub(r'\b(Camry|Камри|CC3|CC4) (\d\d|Pro|2K)\b', lambda m: m[1] + NB + m[2], telo)   # номер кузова не отрываем от модели
        s = list_(*chasti, telo, M.shema(p, k), p)
        f = R / 'public' / p['put'].strip('/') / 'index.html' if boy else out / model / k / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s if boy else chernovik(s, k, M.T.K, shr), 'utf-8')
        print(p['put'], len(M.po(k)), 'комплектов, title', len(p['title']), 'desc', len(p['desc']))
