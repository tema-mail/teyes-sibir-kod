#!/usr/bin/env python3
"""Связки боевых страниц магнитол: python3 scripts/magnitoly/svyazi.py   (после sobrat.py <модель> --boy; повторный запуск безопасен)

1. На /services/installation_teyes – раздел «Магнитола Teyes на вашу машину» со всеми собранными моделями.
2. В статье модели – ссылка на страницу с ценами и заголовок, который не спорит с ней за «замену» и «русификацию» (Артём 28.12.2026).
Список моделей – из public/: что собрано, на то и ссылаемся.
"""
import html, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/signalizacii'), str(R / 'scripts/magnitoly')]
import shablon as S
import vid as V

PUB, KOREN, e = R / 'public', '/services/installation_teyes', html.escape
STATI = {   # модель → статьи: (адрес, новый заголовок, description); без заголовка – только ссылка: статья держит место в поиске, её заголовок не трогаем
    'toyota/camry': [
        ('/multimedia_teyes/toyota/toyota_camry', 'Мультимедиа Toyota Camry по поколениям: что проверить и что сохранится',
         'Разбор мультимедиа Toyota Camry: чем отличаются панели разных поколений, что проверить до покупки и какие штатные функции можно сохранить.'),
        ('/multimedia_teyes/toyota/camry',)],   # 28.12.2026: 1-е место в Новосибирске по «установка магнитолы камри новосибирск»
}


def h1(f):
    x = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text('utf-8'), re.S)[1]
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())


def mashina(f):
    return re.sub(r'^Магнитола Teyes на | с установкой.*$', '', h1(f))


def modeli():
    for d in sorted((PUB / KOREN.strip('/')).glob('*/*/index.html')):
        k = d.parent.relative_to(PUB / KOREN.strip('/')).as_posix()
        yield k, mashina(d), [(mashina(x), f'{KOREN}/{k}/{x.parent.name}') for x in sorted(d.parent.glob('*/index.html'))]


def vstavit(s, metka, blok, pered):
    s = re.sub(rf'<!--{metka}-->.*?<!--/{metka}-->', '', s, flags=re.S)
    assert s.count(pered) == 1, (metka, pered, s.count(pered))
    return s.replace(pered, f'<!--{metka}-->{blok}<!--/{metka}-->{pered}')


def hab():
    f = PUB / KOREN.strip('/') / 'index.html'
    ch = [x for k, im, ku in modeli() for x in [(im, f'{KOREN}/{k}')] + ku]
    telo = V.sec('teyes-po-modelyam', 'Магнитола Teyes на вашу машину', V.ssylki(ch), 'Цены с установкой, комплекты под кузов и фото наших работ.')
    f.write_text(vstavit(f.read_text('utf-8'), 'tm-hab', f'<style>{V.CSS}</style><div class="tm"><div class="tm-w">{telo}</div></div>', '<div id="rec781131008"'), 'utf-8')
    return len(ch)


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
    for k in sorted(est & set(STATI)):
        for x in STATI[k]:
            statya(k, *x)
            n += 1
    print('ссылок в разделе услуги', hab(), '| статей связано', n, '| моделей без статьи', sorted(est - set(STATI)))
