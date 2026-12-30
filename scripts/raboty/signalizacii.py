#!/usr/bin/env python3
"""Ветка работ с сигнализациями (Артём 30.12.2026: «вытащить в отдельную ветку кейсов, чтобы усиливать страницы сигнализаций»).

1. /works/alarm – все вышедшие работы с сигнализацией, карточками по маркам StarLine и Pandora.
2. Блок «Наши работы» на каждой странице /services/alarm_installation: сначала та же модель, потом марка, потом свежие.
Закрытые работы не показываем: они появятся сами, когда sborka.py --boy откроет их и позовут svyazi.py.
Старые страницы Tilda перечислены в data/raboty/signalizacii/starye.json, их фото с закрытыми номерами лежат рядом.
Зовёт svyazi.py. После scripts/signalizacii/sobrat.py запустить ещё раз: он пишет страницы сигнализаций с нуля.
python3 scripts/raboty/signalizacii.py [--chernovik ПАПКА]
"""
import collections, datetime, json, pathlib, re, shutil, sys, types, zlib
from PIL import Image

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/raboty')]
import sborka as SB
from sborka import B, D, FOTO, NB, SITE, S, V, BL, aeo, e, rub, tip

PUB, K, SVOI = R / 'public', '/works/alarm', D / 'signalizacii'
USL = '/services/alarm_installation'
PODPIS = re.compile(r'(StarLine|Pandora)', re.I)


def norm(x):
    return re.sub(r'[^a-z0-9]', '', x.lower())


def nashi(raboty):
    """Работы одним списком: и новые, и старые страницы Tilda. [put, марка-адрес, модель, машина, что сделали, фото, w, h, alt, дата, StarLine|Pandora]"""
    out = []
    for r in raboty:
        if r.t['gl'] != 'sign' and not any(u.startswith(USL) for _, u in r.t['dop']):
            continue
        f = r.t['geroy']
        w, h = r.razmer(f)
        vid = PODPIS.search(' '.join((r.t['chto'], r.t['h1'], r.t['lead'], json.dumps(r.t['shagi'], ensure_ascii=False))))
        assert vid, r.i
        out.append(dict(put=r.put, ms=r.ms, model=r.k['model'], avto=r.t['polno'], chto=r.t['chto'], foto=f'{FOTO}{r.i}/{f}.webp', w=w, h=h, alt=r.alt[f], data=r.t['data'], vid=vid[1], teyes=r.t['gl'] != 'sign'))
    for x in json.loads((SVOI / 'starye.json').read_text('utf-8')):
        with Image.open(SVOI / x['foto']) as im:
            w, h = im.size
        out.append(dict(x, foto=f'{FOTO}signalizacii/{x["foto"]}', w=w, h=h))
    return sorted(out, key=lambda x: x['data'], reverse=True)


def img(x, lazy=True):
    return f'<img src="{B}{x["foto"]}" width="{x["w"]}" height="{x["h"]}" ' + ('loading="lazy"' if lazy else 'fetchpriority="high"') + f' decoding="async" alt="{e(x["alt"])}">'


def kart(x):
    return f'<a class="tm-rb tm-c" href="{B}{x["put"]}/"><div class="tm-ff"><figure>{img(x)}</figure></div><div><h3>{tip(x["avto"])}</h3><p>{tip(x["chto"])}</p><b>Смотреть работу →</b></div></a>'


def setka(xs):
    return f'<div class="tm-k tm-k--3">{"".join(map(kart, xs))}</div>'


def skolko(n, a, b, c):
    return f'{n}{NB}' + (a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c)


def stranica(xs):
    n, ce, us = len(xs), S.CENA_SIGN, S.CENA_USTANOVKI
    raz = collections.Counter(x['vid'] for x in xs)
    marki = sorted({SB.MARKI[x['ms']] for x in xs})
    g = next(x for x in xs if not x['teyes'])
    rab = skolko(n, 'работа', 'работы', 'работ')
    p = dict(put=K, title=f'Установка сигнализаций с автозапуском: {n} работ с фото, Новосибирск' if n % 10 not in (1, 2, 3, 4) or n in (11, 12, 13, 14) else f'Установка сигнализаций с автозапуском: работы с фото, Новосибирск',
             desc=f'Сигнализации StarLine и Pandora, которые мы поставили в Новосибирске: {", ".join(marki[:5])} и другие. Фото, комплект и цена. Найдите свою машину.',
             h1='Сигнализации с автозапуском: наши работы с фото', imya='Установка сигнализации с автозапуском',
             lead=f'{rab.capitalize()} на машинах клиентов. Найдите свою марку и посмотрите, какой комплект выбрали владельцы и сколько стоит поставить такой же. Комплект – от {rub(ce)}, установка – от {rub(us)}.',
             klyuchi='установка сигнализации фото работ, starline установка новосибирск, pandora установка новосибирск, сигнализация с автозапуском примеры работ', geroy='', kroshki=[('Главная', '/'), ('Работы', '/works'), ('Сигнализации', None)])
    p['faq'] = [
        dict(q='Сколько стоит поставить такую же сигнализацию в Новосибирске?', a=f'Комплект с автозапуском – от {rub(ce)}, установка – от {rub(us)}, вместе – от {rub(ce + us)}. Сумму по вашей машине называем до приезда: нужны марка, год и фото ключа.'),
        dict(q='Моей машины в списке нет. Поставите?', a=f'Скорее всего, да. Здесь только работы, которые мы сняли на фото. По марке и году проверим в базах StarLine и Pandora, есть ли обход иммобилайзера, и сразу скажем, будет ли автозапуск. {aeo.BREND}, {aeo.ADRES}.'),
        dict(q='Что ставят чаще: StarLine или Pandora?', a=f'На большинстве машин с этой страницы стоит {raz.most_common(1)[0][0]}. Марку выбираем по машине: у какой из двух есть обход иммобилайзера на ваш год, ту и предлагаем.'),
        dict(q='Можно поставить сигнализацию вместе с магнитолой?', a='Можно, и машину разберут один раз. Такие работы собраны в отдельном разделе этой страницы: на них сигнализация и экран Teyes поставлены за один заезд.')]
    kr = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(a)}</a></li>' if u else f'<li aria-current="page">{e(a)}</li>' for a, u in p['kroshki'])
    fk = (f'<div class="tm-fk"><a href="#sr-raboty"><b>StarLine и Pandora</b>какие ставим</a><a href="#sr-teyes"><b>{sum(x["teyes"] for x in xs)}</b>вместе с магнитолой</a>'
          f'<a href="{B}{USL}/"><b>от{NB}{rub(ce + us)}</b>комплект и работа</a><span><b>{BL.OTZ["ploshchadki"][0]["ocenka"]} в{NB}2ГИС</b>{BL.OTZ["ploshchadki"][0]["ocenok"]}{NB}оценка</span></div>')
    hero = (f'<nav aria-label="Хлебные крошки"><ol class="tm-kr">{kr}</ol></nav><section class="tm-hero tm-c" aria-labelledby="tm-h1">{img(g, False)}'
            f'<div><h1 id="tm-h1">{tip(p["h1"])}</h1><p>{tip(p["lead"])}</p>{fk}{V.knopki("Узнать цену для своей машины", "Спросить в Telegram")}</div></section>')
    gr = lambda f: [x for x in xs if f(x)]
    pan = gr(lambda x: not x['teyes'] and x['vid'] == 'Pandora')
    bez = [('sr-raboty', 'Сигнализации: машины и комплекты', gr(lambda x: not x['teyes']))] if len(pan) < 3 else [   # одна карточка на весь ряд – не раздел
        ('sr-raboty', 'Машины, на которые поставили StarLine', gr(lambda x: not x['teyes'] and x['vid'] == 'StarLine')), ('sr-pandora', 'Машины, на которые поставили Pandora', pan)]
    bez.append(('sr-teyes', 'Сигнализация вместе с магнитолой Teyes', gr(lambda x: x['teyes'])))
    verh = [hero] + [V.sec(i, z, setka(v)) for i, z, v in bez if v]
    verh.append(V.sec('sr-cena', 'Сколько стоит сигнализация с установкой', V.tablica(['Что', 'Цена'], [
        f'<tr><th scope="row"><a href="{B}{u}/">{a}</a></th><td class="c" data-l="Цена"><b>от{NB}{rub(c)}</b></td></tr>' for a, u, c in
        (('Комплект с автозапуском', USL, ce), ('Установка с автозапуском', USL + '/autostart', us), ('Вместе', USL, ce + us))], kl=' rb-c')
        + f'<div class="tm-bb"><a class="tm-b" href="{V.CENA}">Узнать цену для своей машины</a><a class="tm-b tm-b--t" href="{B}{USL}/">Комплекты и цены</a></div>', 'Точную сумму называем до приезда – по марке, году и комплекту.'))
    est = lambda u: (PUB / u.strip('/') / 'index.html').exists()
    ch = [('Сигнализации: комплекты и цены', USL), ('Автозапуск', USL + '/autostart'), ('Pandora', USL + '/pandora')] + [(f'Сигнализация на {SB.MARKI[m]}', f'{USL}/{m}') for m in sorted({x['ms'] for x in xs}) if est(f'{USL}/{m}')] + [('Все работы', '/works')]
    niz = [V.faq(p['faq']), V.sec('sr-ssylki', 'Сигнализация на вашу марку', V.ssylki(ch), 'На странице марки – таблица: по каким годам есть автозапуск без ключа в салоне.')]
    blok = lambda y, st: f'<div class="tm" data-tm="rabota"{st}><div class="tm-w">{"".join(y)}</div></div>'
    css = '.tm-k .tm-ff{position:relative;overflow:hidden}.tm-k .tm-rb figure{position:absolute;inset:0}'
    telo = f'<style>{V.CSS}{BL.CSS}{SB.CSS}{css}</style>' + blok(verh, '') + '<!--FORMA-->' + blok(niz, ' style="padding-top:0"')
    return p, telo, g


def shema(p, xs, g):
    U = SITE + K
    d = json.loads(re.search(r'>(.*)</script>', aeo.shema(S, dict(p), datetime.date.today().isoformat()), re.S)[1])
    for x in d['@graph']:
        if x['@type'] == 'WebPage':
            x.update({'@type': 'CollectionPage', 'primaryImageOfPage': SITE + g['foto'], 'mainEntity': {'@id': U + '#raboty'}})
        if x['@type'] == 'Service':
            x['image'] = SITE + g['foto']
            for o in x['offers']:
                o['url'] = SITE + USL
    d['@graph'].append({'@type': 'ItemList', '@id': U + '#raboty', 'name': p['h1'], 'numberOfItems': len(xs), 'itemListElement': [
        {'@type': 'ListItem', 'position': n, 'url': SITE + x['put'], 'name': f'{x["avto"]}: {x["chto"]}', 'image': SITE + x['foto']} for n, x in enumerate(xs, 1)]})
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def razdel(xs, out=None):
    p, telo, g = stranica(xs)
    chasti = SB.MS.karkas((PUB / 'services/installation_teyes/index.html').read_text('utf-8'))
    rab = types.SimpleNamespace(i='signalizacii', t=dict(gl='sign', polno='все работы'), sl=SB.SLOVA | SB.USLUGI['sign'].get('slova', {}))
    p['geroy'] = pathlib.Path(g['foto']).stem
    s = SB.list_(chasti, telo, rab, p, shema(p, xs, g)).replace(f'{SITE}{FOTO}signalizacii/{p["geroy"]}.webp', SITE + g['foto'])
    s = s.replace('Работа №signalizacii: все работы – Сигнализация', 'Раздел работ: сигнализации').replace('<meta property="og:type" content="article', '<meta property="og:type" content="website')
    assert 'Раздел работ: сигнализации' in s and '№signalizacii' not in s
    f = (out or PUB / 'works/alarm') / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, 'utf-8')


def blok_uslugi(xs, put):
    """Три-четыре работы для страницы сигнализаций: та же модель, та же марка, свежие."""
    ch = put[len(USL):].strip('/').split('/')
    ms, mod = SB.RAZDEL.get(ch[0], ch[0]), norm(ch[1]) if len(ch) > 1 else ''
    svoj = lambda x: SB.RAZDEL.get(x['ms'], x['ms']) == ms
    ta = lambda x: svoj(x) and mod and (norm(x['model']) in mod or mod in norm(x['model']))
    if ch[0] == 'pandora':
        svoj = lambda x: x['vid'] == 'Pandora'
    svoi = sum(map(svoj, xs))
    n = zlib.crc32(put.encode()) % len(xs)   # чужие марки – по кругу, чтобы ссылки получили все работы, а не три последние
    v = sorted(xs[n:] + xs[:n], key=lambda x: (not ta(x), not svoj(x), x['teyes'])) if svoi < 2 else sorted(filter(svoj, xs), key=lambda x: (not ta(x), x['teyes']))
    v = v[:6 if svoi > 5 else 3]
    imya = 'Pandora' if ch[0] == 'pandora' else 'на ' + SB.MARKI[v[0]['ms']] if svoi > 1 else ''
    zag = 'Сигнализации ' + imya + ': наши работы' if svoi > 1 else 'Наши работы с сигнализациями'
    k = ''.join(f'<a class="tsb-work tsb-card" href="{B}{x["put"]}/">{img(x)}<span>{tip(x["avto"])}: {tip(SB.mal(x["chto"]))}</span></a>' for x in v)
    return (f'<section class="tsb-sec" id="sg-raboty" aria-labelledby="sg-r-h"><h2 class="tsb-title" id="sg-r-h">{tip(zag)}</h2><style>.sg-w{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr))}}.sg-w .tsb-work{{text-decoration:none;color:inherit}}'
            f'.sg-w img{{height:auto}}.sg-w span{{display:block;padding:14px 18px 18px;font-weight:600;line-height:1.4}}</style><div class="sg-w">{k}</div><p class="sg-under"><a href="{B}{K}/">Все работы с сигнализациями – {len(xs)}</a></p></section>'), ta, svoi


def uslugi(xs):
    n = collections.Counter()
    for f in sorted((PUB / USL.strip('/')).rglob('index.html')):
        put = '/' + str(f.parent.relative_to(PUB))
        b, ta, svoi = blok_uslugi(xs, put)
        s = re.sub(r'<!--rb-sign-->.*?<!--/rb-sign-->', '', f.read_text('utf-8'), flags=re.S)
        m = list(re.finditer(r'<section class="tsb-sec" id="tsb-faq"', s))
        assert len(m) == 1, (put, len(m))
        f.write_text(s[:m[0].start()] + f'<!--rb-sign-->{b}<!--/rb-sign-->' + s[m[0].start():], 'utf-8')
        n['модель' if any(map(ta, xs)) else 'марка' if svoi else 'свежие'] += 1
    return dict(n)


def knopka(n):
    """Вход в ветку из /works: полоса между кнопками марок и карточками."""
    f = PUB / 'works/index.html'
    s = re.sub(r'<!--rb-alarm-->.*?<!--/rb-alarm-->', '', f.read_text('utf-8'), flags=re.S)
    k = re.search(r'class="t-card__container t774__container', s).start()
    i = s.rfind('<div id="rec', 0, k)
    b = (f'<!--rb-alarm--><style>.rb-al{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 24px;box-sizing:border-box;width:min(1160px,100% - 40px);margin:24px auto 0;padding:18px 24px;border:1px solid rgba(16,234,176,.45);border-radius:16px;'
         f'background:rgba(16,234,176,.06);font:600 18px/1.35 TildaSans,Arial,sans-serif;color:#fff!important;text-decoration:none}}.rb-al span{{color:#10eab0}}</style><a class="rb-al" href="{B}{K}/">Сигнализации StarLine и Pandora: {skolko(n, "работа", "работы", "работ")} с фото <span>Смотреть →</span></a><!--/rb-alarm-->')
    assert i > 0
    f.write_text(s[:i] + b + s[i:], 'utf-8')


def vse(raboty, out=None):
    xs = nashi(raboty)
    kuda = PUB / FOTO.strip('/') / 'signalizacii'
    kuda.mkdir(parents=True, exist_ok=True)
    for f in SVOI.glob('*.webp'):
        shutil.copy(f, kuda)
    razdel(xs, out)
    if out is None:
        knopka(len(xs))
    print('/works/alarm:', len(xs), 'работ; страницы сигнализаций:', uslugi(xs) if out is None else 'не трогаем')


if __name__ == '__main__':
    ceny, otz = json.loads((D / 'ceny.json').read_text('utf-8')), SB.otzyvy_stranicy(False)
    out = pathlib.Path(sys.argv[2]).expanduser() if '--chernovik' in sys.argv else None
    vse([SB.Rabota(int(i), ceny, otz) for i in json.loads((D / 'opublikovano.json').read_text('utf-8'))], out)
