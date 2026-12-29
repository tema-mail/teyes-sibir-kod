#!/usr/bin/env python3
"""Страницы марок «установка магнитолы Teyes на Toyota»: собирают все страницы моделей марки. Тексты – marka_<slug>.py, вид, цены и общие блоки – sobrat.py, vid.py, bloki.py.

python3 scripts/magnitoly/marki.py toyota,honda --chernovik ПАПКА   образец: noindex, без счётчика, заявки не уходят, картинки – с живого сайта
python3 scripts/magnitoly/marki.py vse --chernovik ПАПКА            все марки, у которых есть тексты
python3 scripts/magnitoly/marki.py toyota --boy                     в public/ – только после «да» Артёма
Имена моделей, годы кузовов и цены берём из Model: руками их в текстах марки нет.
"""
import importlib, json, pathlib, re, sys

import sobrat as M
import bloki as BL
import vid as V

R, B, SITE, NB, e, rub, FOTO, KOREN = M.R, M.B, M.SITE, M.NB, M.e, M.rub, M.FOTO, '/services/installation_teyes'
BEZ_SPISKA = 9   # до 9 моделей – все карточками; больше – популярные карточками, остальные списком


def slugi():
    return [f.stem[6:] for f in sorted((R / 'scripts/magnitoly').glob('marka_*.py'))]


def modelej(n):
    return f'{n} модел' + ('ей' if n % 100 in range(11, 15) or n % 10 in (0, 5, 6, 7, 8, 9) else 'ь' if n % 10 == 1 else 'и')


def god(k):
    """Годы кузова; у «HR-V 1998–2006» они записаны в имени."""
    return k['gody'] if re.search(r'\d{4}', k['gody']) else ''.join(re.findall(r'(?:с )?\d{4}(?:–\d{4})?', k['imya'])[:1]) or k['gody']   # «все годы»


def gody(ku):
    """Кузова 2001–2006 и с 2024 → «2001–2006 … с 2024»: общий срок выпуска модели, как у её страницы."""
    g = [x for x in map(god, ku) if re.search(r'\d{4}', x)]
    if not g:
        return ku[0]['gody']
    a, b = min(re.findall(r'\d{4}', ' '.join(g))), max(re.findall(r'\d{4}', ' '.join(g)))
    if any(x.startswith('до ') for x in g):   # «до 2020»: начало выпуска не названо
        return f'до {b}'
    return f'с {a}' if any(x.startswith('с ') for x in g) else a if a == b else f'{a}–{b}'


class Marka(M.Model):
    def __init__(s, slug, boy=False):
        s.boy, s.T = boy, importlib.import_module('marka_' + slug)
        s.modeli = [M.Model(t.__name__[7:], boy) for t in M.vse_teksty(boy) if t.MS == s.T.MS]
        assert s.modeli and {m.T.MARKA for m in s.modeli} == {s.T.MARKA}, slug
        m0 = s.modeli[0]
        s.gu, s.works, s.magazin = m0.gu, m0.works, m0.magazin
        s.data = max(m.data for m in s.modeli)
        s.ts = list({t['put']: t for m in s.modeli for t in m.ts}.values())   # одна карточка бывает у двух моделей
        s.kuz, s.odin = {}, True
        s.im, s.r = (lambda x: x), (lambda zh, m: m if s.T.ROD == 'm' else zh)
        s.sign = next(u for u in (f'/services/alarm_installation/{s.T.MS}', '/services/alarm_installation') if M.est(u))
        s.slova = dict(n=str(len(s.modeli)), modelej=modelej(len(s.modeli)))

    def kratko(s, m):
        """Имя модели без марки: «Mazda 3 и Axela» → «3 и Axela» смысла не имеет – такие имена оставляем целиком."""
        x = re.sub(rf'^{re.escape(s.T.MARKA)} (?=[^\d])', '', m.im(m.T.IM))
        return getattr(s.T, 'IMENA', {}).get(m.T.SLUG, x)

    def kuzova_strokoj(s, m, s_godami):
        """«30 (2001–2006), 40 (2006–2011)» для списка, «30, 40» для карточки; номер до 19 – поколение, а не кузов."""
        def imya(k):
            x = k['imya'].replace(s.T.MARKA + ' ', '').replace(m.T.IM.replace(s.T.MARKA + ' ', ''), '').strip(' ,/')
            return '' if re.match(r'и |с \d{4}$', x) else re.sub(r' поколения$', '', x).replace('первого', '1')
        xs = [(imya(k).replace(' ' + god(k), ''), god(k)) for k in sorted(m.T.KUZOVA, key=lambda k: re.findall(r'\d{4}', god(k))[:1])]
        nom = [bool(n := re.match(r'(\d+)(?: |$)', x)) and int(n[1]) < 20 for x, _ in xs]
        pok = 'поколени' + ('я ' if len(xs) > 1 else 'е ') if all(nom) else ''
        if not pok:   # «XP90, 4» – четвёрка среди кузовов непонятна
            xs = [(x + ' поколение' if n and x.isdigit() else x, g) for (x, g), n in zip(xs, nom)]
        return pok + ', '.join(f'{x} ({g})' if x and x != g and s_godami else x or g for x, g in xs)

    def vybor_modeli(s):
        po = {m.T.SLUG: m for m in s.modeli}
        kart = [po[x] for x in s.T.POPULYARNYE] if len(s.modeli) > BEZ_SPISKA else sorted(s.modeli, key=lambda m: s.T.POPULYARNYE.index(m.T.SLUG))
        skolko = lambda m: f'{M.skolko(len(m.ts))} в магазине' if m.ts else 'рамку подбираем по фото'
        bolshaya = lambda x: x[:1].upper() + x[1:] if re.match('поколени', x) else 'Кузова ' + x
        ks, alt, kratko = [], {}, getattr(s.T, 'KUZOVA_KRATKO', {})
        for m in kart:
            S0 = m.T.STR['']
            f = getattr(s.T, 'FOTO_MODELI', {}).get(m.T.SLUG, (S0['geroy'], S0.get('geroy_alt')))
            alt[f[0]] = f[1] or f'Магнитола Teyes в салоне {m.im(m.T.IM)}'
            ks.append((m.T.K + '/', f[0], m.im(m.T.IM), s.kratko(m), gody(m.T.KUZOVA), (kratko.get(m.T.SLUG, bolshaya(s.kuzova_strokoj(m, False))) + '. ' if len(m.T.KUZOVA) > 1 or m.T.SLUG in kratko else '') + (f'Готовых комплектов: {len(m.ts)}' if m.ts else 'Рамку подбираем по фото'), m.mini('')))
        t = V.kuzova(ks, alt, 4 if len(ks) in (7, 8) else None)
        if ost := [m for m in s.modeli if m not in kart]:
            t += '<h3 class="tm-n">Остальные модели</h3>' + V.tablica(['Модель', 'Кузова и годы', 'Готовые комплекты', 'Цена с рамкой'], [
                f'<tr><th scope="row"><a href="{B}{m.T.K}/">{s.kratko(m)}</a></th><td data-l="Кузова и годы">{s.kuzova_strokoj(m, True)}</td><td data-l="Готовые комплекты">{skolko(m)}</td><td class="c" data-l="Цена с рамкой"><b>от{NB}{rub(m.mini(""))}</b></td></tr>' for m in ost], n=40)
        esche = [x['model'] for x in sorted(json.loads((s.modeli[0].dir / 'modeli-vse.json').read_text('utf-8'))['modeli'], key=lambda x: -x['nsk'])
                 if x['marka'].lower().replace(' ', '') in (s.T.MS, s.T.MARKA.lower()) and x['kogda'] == 'партия 3' and (x['kompl'] or x['magnitol']) and x['model'] not in {m.T.IM for m in s.modeli} | getattr(s.T, 'UZHE', set())]   # UZHE – имя есть внутри страницы другой модели
        esche = [getattr(s.T, 'IMENA2', {}).get(x, re.sub(r' / (.+)', r' (\1)', x)) for x in esche]
        t += f'<p class="tm-n">Ставим и на {", ".join(esche)}. Пришлите фото панели, назовём цену.</p>' if esche else ''
        return V.sec('mg-modeli', f'{s.r("Какая у вас", "Какой у вас")} {s.T.IM}: выберите модель', t, 'Внутри – ваш кузов, готовые комплекты и фото наших работ. Цена здесь за магнитолу вместе с рамкой.')

    def raboty(s):
        """Работа берётся из текстов модели: iz='camry:1' – фото и адрес оттуда, заголовок и рассказ свои; foto=[0] – только эти кадры."""
        out = []
        for r in s.T.RABOTY:
            model, i = r['iz'].rsplit(':', 1)
            t = importlib.import_module('teksty_' + model)
            assert t.MS == s.T.MS, r['iz']
            r0 = t.STR['']['raboty'][int(i)]
            out.append(dict(r0, h=r['h'], p=r['p'], foto=[r0['foto'][j] for j in r.get('foto', range(len(r0['foto'])))]))
        return out

    def stranica(s, k=''):
        T, IM = s.T, s.T.IM
        p, mn = s.podstavit(T.STR[''], ''), s.mini('')
        p.update(put=T.K, imya=f'Установка магнитолы Teyes на {IM}', vash=(s.r('вашу ', 'ваш ') + IM, s.r('вашей ', 'вашего ') + IM),
                 kroshki=[('Главная', '/'), ('Установка магнитол в Новосибирске', KOREN), (IM, None)])
        p['faq'] = p['faq'] + s.obshchie_voprosy('', IM, T.RU)
        cta1, cta2 = s.prizyvy()
        imena = [s.kratko(m) for m in s.modeli]
        fk = s.kapsula(mn, f'{modelej(len(imena))}: ' + ', '.join(imena), '', 'модель, год и фото панели с включённым зажиганием')
        ssylki = [(f'Каталог Teyes для {IM}', s.magazin)] + [(f'Статьи о мультимедиа {IM}', u) for u in [f'/multimedia_teyes/{T.MS}'] if M.est(u)] + ([(f'Работы на {IM}', s.works)] if s.works else []) \
            + [(f'Сигнализация с автозапуском на {IM}' if s.sign.endswith(T.MS) else 'Сигнализация с автозапуском', s.sign), ('Teyes на другие марки', KOREN)]
        verh = [V.hero(p, p['geroy'], p['geroy_alt'], BL.fakty(mn + M.USTANOVKA)), s.vybor_modeli(),
                V.sec('mg-cena', f'Сколько стоит установка магнитолы на {M.v_kogo(T.RU)}', s.stoimost(IM, mn, '')),
                V.sec('mg-vazhno', p['vazhno_zag'], V.dva(p['vazhno'])),
                BL.zamena(IM, T.ZAMENA['']), BL.rusifikaciya(IM, T.RUS['']), BL.diler(s.r('вашу ', 'ваш ') + IM),
                V.sec('mg-lin', f'Какие Teyes ставим на {IM}', s.linejki('') + cta1, 'Цена – самая низкая среди моделей марки, вместе с рамкой и без установки.'),
                V.sec('mg-raboty', p.get('raboty_zag', f'Наши работы на {IM}: магнитолы Teyes'), V.raboty(s.raboty()) + BL.raboty_niz(IM, s.works), p['raboty_vstup']), cta2,
                BL.otzyvy(T.K, s.boy), BL.pochemu(IM), V.ustanovka(*T.USTANOVKA), BL.dopy(IM, s.sign, T.DOPY)]
        niz = [V.faq(p['faq']), V.sec('mg-korotko', f'Установка Teyes на {IM}: коротко', V.korotko(fk) + V.ssylki(ssylki))]
        blok = lambda x, st='': f'<div class="tm" data-tm="magnitoly"{st}><div class="tm-w">{"".join(x)}</div></div>'
        return p, M.STILI + blok(verh) + '<!--FORMA-->' + blok(niz, ' style="padding-top:0"')

    def shema(s, p, k, telo):
        """Разметка модели плюс список страниц моделей."""
        U = SITE + s.T.K
        d = json.loads(re.search(r'>(.*)</script>', super().shema(p, k, telo), re.S)[1])
        for x in d['@graph']:
            if x['@type'] == 'WebPage':
                x.update(mentions={'@type': 'Brand', 'name': s.T.MARKA}, mainEntity={'@id': U + '#modeli'})
            if x['@type'] == 'Service':
                x['offers'][1]['url'] = U + '#mg-lin'
        d['@graph'].append({'@type': 'ItemList', '@id': U + '#modeli', 'name': f'Магнитолы Teyes на модели {s.T.IM}', 'numberOfItems': len(s.modeli), 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': f'Магнитола Teyes на {m.im(m.T.IM)}', 'url': SITE + m.T.K} for i, m in enumerate(s.modeli)]})
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def obrazec(s, K, shr):
    """Образец лежит отдельно от страниц моделей: ссылки на них и картинки ведут на живой сайт, рядом только шрифты."""
    s = s.replace(B + FOTO, SITE + FOTO).replace(f'href="{B}{K}/', f'href="{SITE}{K}/')
    return M.chernovik(s, '', K, shr.replace('KO../foto/', '../shrifty/'))


if __name__ == '__main__':
    spisok, rezhim = slugi() if sys.argv[1] == 'vse' else sys.argv[1].split(','), sys.argv[2]
    assert rezhim in ('--boy', '--chernovik'), rezhim
    boy = rezhim == '--boy'
    out = None if boy else pathlib.Path(sys.argv[3]).expanduser()
    chasti, shr, st = M.podgotovka(boy, R / 'public' / FOTO.strip('/') if boy else out / 'shrifty', kartinki=boy)
    for slug in spisok:
        m = Marka(slug, boy)
        p, s = M.gotovaya(m, '', chasti, st)
        f = (R / 'public' / p['put'].strip('/') if boy else out / slug) / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s if boy else obrazec(s, m.T.K, shr), 'utf-8')
        print(p['put'], modelej(len(m.modeli)), len(m.ts), 'комплектов, title', len(p['title']), 'desc', len(p['desc']))
