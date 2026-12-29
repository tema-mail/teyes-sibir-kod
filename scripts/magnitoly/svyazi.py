#!/usr/bin/env python3
"""Связки боевых страниц магнитол: python3 scripts/magnitoly/svyazi.py   (после sobrat.py <модель> --boy; повторный запуск безопасен)

1. На /services/installation_teyes – раздел «Магнитола Teyes на вашу машину» со всеми собранными моделями.
2. В статье модели – ссылка на страницу с ценами и заголовок, который не спорит с ней за «замену» и «русификацию» (Артём 28.12.2026).
Список моделей – из public/: что собрано, на то и ссылаемся.
Стили раздела нужны и блокам scripts/uslugi/oficialnyy.py на той же странице.
"""
import html, importlib, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/signalizacii'), str(R / 'scripts/magnitoly')]
import bloki as BL
import shablon as S
import vid as V

PUB, KOREN, e = R / 'public', '/services/installation_teyes', html.escape
STATI = {   # модель → статьи: (адрес, новый заголовок, description); без заголовка – только ссылка: статья держит место в поиске, её заголовок не трогаем
    'toyota/camry': [
        ('/multimedia_teyes/toyota/toyota_camry', 'Мультимедиа Toyota Camry по поколениям: что проверить и что сохранится',
         'Разбор мультимедиа Toyota Camry: чем отличаются панели разных поколений, что проверить до покупки и какие штатные функции можно сохранить.'),
        ('/multimedia_teyes/toyota/camry',)],   # 28.12.2026: 1-е место в Новосибирске по «установка магнитолы камри новосибирск»
    # остальные – только ссылка: заголовок статьи меняем, когда коммерческая страница выйдет в поиск (Артём 28.12.2026)
    **{k: [(f'/multimedia_teyes/{x}',) for x in v.split()] for k, v in {
        'toyota/corolla': 'toyota/corolla toyota/corolla-axio toyota/corolla-fielder toyota/corolla-multimedia',
        'honda/fit': 'honda/hondafit', 'honda/freed': 'honda/freed', 'honda/stepwgn': 'honda/honda_stepwgn', 'honda/accord': 'honda/accord',
        'mitsubishi/outlander': 'mitsubishi/outlander', 'mitsubishi/pajero': 'mitsubishi/pajero',
        'hyundai/solaris': 'hyundai/solaris hyundai/accent', 'subaru/forester': 'subaru/forester', 'volkswagen/polo': 'volkswagen/polo',
        'toyota/rav4': 'toyota/rav4 toyota/toyota_rav4', 'mazda/3-axela': 'mazda/axela', 'kia/rio': 'kia/rio',
        'toyota/prado': 'toyota/land-cruiser-prado toyota/prado-120 toyota/na5ldkvvf1-zamena-magnitoli-i-rusifikatsiya-toyota',
        'toyota/land-cruiser': 'toyota/toyota_land_cruiser_200 toyota/land-cruiser-100', 'honda/vezel': 'honda/honda_vezel honda/vezel',
        'lexus/rx': 'lexus/rx lexus/rx-300', 'toyota/premio': 'toyota/premio toyota/allion',
        'nissan/x-trail': 'nissan/x-trail nissan/nissan_xtrail', 'nissan/qashqai': 'nissan/qashqai'}.items()},
}


def h1(f):
    x = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text('utf-8'), re.S)[1]
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())


def mashina(f):
    return re.sub(r'^Магнитола Teyes на | с установкой.*$| в Новосибирске$', '', h1(f))


def modeli():
    for d in sorted((PUB / KOREN.strip('/')).glob('*/*/index.html')):
        k = d.parent.relative_to(PUB / KOREN.strip('/')).as_posix()
        yield k, mashina(d), [(mashina(x), f'{KOREN}/{k}/{x.parent.name}') for x in sorted(d.parent.glob('*/index.html'))]


def vstavit(s, metka, blok, pered):
    s = re.sub(rf'<!--{metka}-->.*?<!--/{metka}-->', '', s, flags=re.S)
    assert s.count(pered) == 1, (metka, pered, s.count(pered))
    return s.replace(pered, f'<!--{metka}-->{blok}<!--/{metka}-->{pered}')


KOROTKO = {'toyota/rav4/40': '4 поколение', 'toyota/premio/240': 'T240', 'lexus/rx/300': '1997–2009', 'lexus/rx/350': '2008–2015', 'volkswagen/polo/5': '5', 'mazda/3-axela/bk': 'BK'}   # где заголовок страницы не сокращается сам


def hab():
    f = PUB / KOREN.strip('/') / 'index.html'
    po, slug, n = {}, {}, 0
    for k, im, ku in modeli():
        marka, model = im.replace('Land Rover', 'Land\xa0Rover').split(' ', 1)
        kor = lambda x: x.replace(marka + ' ', '').replace(model + ' ', '')   # «Toyota Corolla 120» → «120»
        slug[marka] = k.split('/')[0]
        po.setdefault(marka, []).append(f'<li><a href="{S.B}{KOREN}/{k}/">{e(im)}</a>' + ''.join(f'<a href="{S.B}{u}/" aria-label="{e(x)}">{e(KOROTKO.get(u[len(KOREN) + 1:]) or kor(x))}</a>' for x, u in ku) + '</li>')
        n += 1 + len(ku)
    def karta(m, xs):   # длинный список марки сворачиваем: ссылки в разметке остаются все
        xs = sorted(xs, key=lambda x: -x.count('<a '))
        ul = lambda y: f'<ul class="tm-hb">{"".join(y)}</ul>'
        esche = f'<details class="tm-he"><summary>Ещё {len(xs) - 8}</summary>{ul(xs[8:])}</details>' if len(xs) > 9 else ''
        put = f'{KOREN}/{slug[m]}'   # страница марки (marki.py): заголовок ведёт на неё, когда она собрана
        zag = f'<a href="{S.B}{put}/">{e(m)}</a>' if (PUB / put.strip('/') / 'index.html').exists() else e(m)
        return f'<li class="tm-c"><h3>{zag}</h3>{ul(xs[:8] if esche else xs)}{esche}</li>'
    karty = ''.join(karta(m, x) for m, x in sorted(po.items(), key=lambda x: (-len(x[1]), x[0])))
    telo = V.sec('teyes-po-modelyam', 'Магнитола Teyes на вашу машину', f'<ul class="tm-hs">{karty}</ul>', 'Выберите модель или сразу свой кузов: внутри цены с установкой, готовые комплекты и фото работ.')
    CSS = '.tm-hs{margin-top:28px;columns:280px 3;column-gap:14px}.tm-hs>li{break-inside:avoid;margin-bottom:14px;padding:20px 24px}.tm-he summary{display:inline-flex;align-items:center;min-height:44px;color:#10eab0;cursor:pointer}.tm-he[open] summary{color:#aeb4c2}.tm-hb{margin-top:10px}.tm-hb li{display:flex;flex-wrap:wrap;gap:0 14px}.tm-hb a{display:inline-flex;align-items:center;min-height:44px;color:#aeb4c2}.tm-hb a:first-child{color:#fff;font-weight:600}.tm-hb a:hover{text-decoration:underline}'
    f.write_text(vstavit(V.alt_formy(f.read_text('utf-8')), 'tm-hab', f'<style>{V.CSS}{BL.CSS}{CSS}</style><div class="tm"><div class="tm-w">{telo}</div></div>', '<div id="rec781131008"'), 'utf-8')
    return n


def statya(k, put, zag=None, desc=None):
    f = PUB / put.strip('/') / 'index.html'
    s, im = f.read_text('utf-8'), mashina(PUB / KOREN.strip('/') / k / 'index.html')
    if zag:
        for r in (r'(<title>)[^<]*', r'(<meta property="og:title" content=")[^"]*', r'(<h1 itemprop="headline"[^>]*>)[^<]*', r'("headline"\s*:\s*")[^"]*'):
            s, c = re.subn(r, lambda m: m[1] + e(zag), s)
            assert c, (put, r)
        s, c = re.subn(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + e(desc), s)
        assert c == 2, (put, c)
    ss = f'<p class="tsa-lead"><a href="{S.B}{KOREN}/{k}/" style="color:inherit;text-decoration:underline">Магнитола Teyes на {e(im)}: цены с установкой и наши работы</a></p>'
    f.write_text(vstavit(s, 'tm-statya', ss, '<div class="tsa-byline">'), 'utf-8')


if __name__ == '__main__':
    est, n = {k for k, *_ in modeli()}, 0
    for f in (R / 'scripts/magnitoly').glob('teksty_*.py'):   # статья модели из её текстов, если список выше про неё молчит
        T = importlib.import_module(f.stem)
        k = T.K[len(KOREN) + 1:]
        if k not in STATI and hasattr(T, 'STATYA'):
            STATI[k] = [(T.STATYA[1],)]
    for k in sorted(est & set(STATI)):
        for x in STATI[k]:
            if 'class="tsa-byline"' not in (PUB / x[0].strip('/') / 'index.html').read_text('utf-8'):   # страница другого вида: места под ссылку нет
                print('без ссылки', x[0])
                continue
            statya(k, *x)
            n += 1
    print('ссылок в разделе услуги', hab(), '| статей связано', n, '| моделей без статьи', sorted(est - set(STATI)))
