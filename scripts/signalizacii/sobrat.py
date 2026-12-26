#!/usr/bin/env python3
"""Сборка страниц «сигнализация с автозапуском» в public/services/alarm_installation/<марка>/<модель>/.

  python3 scripts/signalizacii/sobrat.py            – все страницы, у которых есть текст
Шапка, меню, формы, подвал – с живой страницы /services/starline (public/), меняется только блок контента.
На двух старых страницах (/services/alarm_installation и /services/starline) вставки стоят между метками sg:begin/sg:end,
повторный запуск их заменяет. Данные: fakty.json (fakty.py), тексты: teksty/*.json (проверка – proverka.py).
"""
import html, json, pathlib, re, sys
import shablon as T
import stranitsy

R = pathlib.Path(__file__).resolve().parents[2]
PUB = R / 'public'
D = R / 'data/signalizacii'
F = json.load(open(D / 'fakty.json', encoding='utf-8'))
K = stranitsy.KOREN
M, MOD = stranitsy.marki(), stranitsy.modeli()
METKA = re.compile(r'<!-- sg:begin -->.*?<!-- sg:end -->', re.S)
SRC = METKA.sub('', (PUB / 'services/starline/index.html').read_text('utf-8'))


def blok():
    a, b = SRC.find('<div id="rec4688392201"'), SRC.find('<!--footer-->')
    assert 0 < a < b, 'на /services/starline нет блока контента'
    return a, b


A, Z = blok()
CSS = re.search(r'<style>(.*?)</style>', SRC[A:Z], re.S).group(1)


def est(put):
    return (PUB / put.strip('/') / 'index.html').exists()


def zapisat(put, title, desc, telo):
    rec = ('<div id="rec4688392201" class="r t-rec" style=" " data-animationappear="off" data-record-type="131"> <div class="t123"> <div class="t-container_100 ">'
           '<div class="t-width t-width_100 "> <!-- nominify begin --> ' + telo + ' <!-- nominify end --> </div> </div> </div> </div> ')
    assert rec.count('</div>') == len(re.findall(r'<div\b', rec)), put
    s = SRC[:A] + rec + SRC[Z:]
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(title, quote=False)}</title>', s, count=1, flags=re.S)
    for k, v in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', T.SITE + put)):
        s = re.sub(rf'(<meta {k} content=")[^"]*', lambda m: m.group(1) + html.escape(v), s)
    s = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{T.SITE + put}">', s)
    f = PUB / put.strip('/') / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, 'utf-8')


def ssylki_marki(slug):
    """Модель из базы StarLine → адрес своей страницы (для таблицы марки)."""
    out = {}
    for x in MOD:
        if x['marka'] == slug and tekst(x['slug']):
            for m in F[slug]['modeli']:
                if re.fullmatch(x['sl'], m['model']):
                    out[m['model']] = x['put']
    return out


def tekst(slug):
    f = D / 'teksty' / (slug.replace('/', '--') + '.json')
    return json.load(open(f, encoding='utf-8')) if f.exists() else None


def raboty(slug):
    b = {'mercedes': 'mercedes'}.get(slug, slug)
    return next(((f'Наши работы', p) for p in (f'/works/{b}',) if est(p)), None)


def vyvod(ps):
    return ''.join(f'<p class="sg-under">{T.tip(p)}</p>' for p in ps)


def model(x):
    t, b = tekst(x['slug']), next(m for m in M if m['slug'] == x['marka'])
    vs = F[x['slug']]['versii']
    k = x['en'].split(' ', 1)[1]
    sek = (f'<section class="tsb-sec" aria-labelledby="sg-m-h"><h2 class="tsb-title" id="sg-m-h">{T.tip("Ваш " + x["en"] + ": годы, ключ и автозапуск")}</h2>'
           f'<p class="tsb-intro">{T.tip("«Есть» – сигнализация обходит штатный иммобилайзер сама, и все ключи остаются у вас. Сверяем до записи по году и фото ключа.")}</p>'
           f'{T.tablica_modeli(vs, b["en"])}{vyvod(t["vyvod"])}</section>')
    sosedi = [(y['en'], y['put']) for y in MOD if y['marka'] == x['marka'] and y is not x and tekst(y['slug'])][:8]
    chips = [(f'Все {b["en"]}', b['put'])] * bool(tekst(b['slug'])) + sosedi + [('Автозапуск', K + '/autostart'), ('Pandora', K + '/pandora')]
    if raboty(b['slug']):
        chips.append((f'Наши работы на {b["en"]}', raboty(b['slug'])[1]))
    zapisat(x['put'], t['title'], t['description'], T.stranitsa(CSS, dict(
        put=x['put'], h1=f'Сигнализация с автозапуском на {x["en"]} в Новосибирске', lead=t['lead'],
        kroshki=[('Главная', '/'), ('Услуги', '/services'), ('Сигнализации', K), (b['en'], b['put'] if tekst(b['slug']) else None), (k, None)],
        ceny_zag=f'Сколько стоит сигнализация на {x["ru"]}', vstavki=sek, kompl_zag=f'Какую сигнализацию выбрать на {x["en"]}',
        kompl_vstup='Автозапуск и прогрев есть во всех комплектах. Разница – чем управлять и нужна ли машина на карте.',
        vazhno_zag=f'Что учесть на {x["en"]}', vazhno=t['vazhno'], faq=t['faq'], chips=chips,
        imya=f'Установка сигнализации с автозапуском на {x["en"]}', zapis=f'Записать {x["ru"]} на установку')))


def marka(x):
    t = tekst(x['slug'])
    sek = (f'<section class="tsb-sec" aria-labelledby="sg-m-h"><h2 class="tsb-title" id="sg-m-h">{T.tip(x["en"] + ": модели, на которых есть автозапуск без ключа")}</h2>'
           f'<p class="tsb-intro">{T.tip("«Есть» – сигнализация обходит штатный иммобилайзер сама, и все ключи остаются у вас. Нет своей модели – пришлите год и фото ключа.")}</p>'
           f'{T.tablica_marki(F[x["slug"]]["modeli"], x["en"], ssylki_marki(x["slug"]))}{vyvod(t["vyvod"])}</section>')
    chips = [(y['en'], y['put']) for y in MOD if y['marka'] == x['slug'] and tekst(y['slug'])]
    chips += [('Автозапуск', K + '/autostart'), ('Pandora', K + '/pandora'), ('StarLine', '/services/starline')]
    if raboty(x['slug']):
        chips.append((f'Наши работы на {x["en"]}', raboty(x['slug'])[1]))
    zapisat(x['put'], t['title'], t['description'], T.stranitsa(CSS, dict(
        put=x['put'], h1=f'Сигнализация с автозапуском на {x["en"]} в Новосибирске', lead=t['lead'],
        kroshki=[('Главная', '/'), ('Услуги', '/services'), ('Сигнализации', K), (x['en'], None)],
        ceny_zag=f'Сколько стоит сигнализация на {x["ru"]}', vstavki=sek, kompl_zag=f'Какую сигнализацию выбрать на {x["ru"]}',
        kompl_vstup='Сначала смотрим, у какой марки есть обход для вашего года. Потом выбираем, чем вам удобнее управлять.',
        vazhno_zag=f'Что учесть на {x["en"]}', vazhno=t['vazhno'], faq=t['faq'], chips=chips,
        imya=f'Установка сигнализаций с автозапуском на {x["en"]}', zapis=f'Записать {x["ru"]} на установку')))


if __name__ == '__main__':
    n = 0
    for f, l in ((marka, M), (model, MOD)):
        for x in l:
            if tekst(x['slug']):
                f(x)
                n += 1
    try:
        import obshchie
        n += obshchie.sobrat(sys.modules[__name__])
    except ImportError as x:
        print('общие страницы не собраны:', x)
    print('собрано страниц:', n)
