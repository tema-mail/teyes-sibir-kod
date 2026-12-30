#!/usr/bin/env python3
"""Ссылки на вышедшие работы нового вида: python3 scripts/raboty/svyazi.py   (после sborka.py --boy; повторный запуск безопасен)

1. /works и /works/<марка> – карточки первыми, свежие сверху; вид карточки берётся у соседней на той же странице.
2. /services/camera360, «Наши работы с круговым обзором» – работы, где главная услуга камеры 360.
3. /works/alarm и блок «Наши работы» на страницах сигнализаций – signalizacii.py.
Список работ – data/raboty/opublikovano.json (его пишет sborka.py --boy).
"""
import html, json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts/raboty')]
import signalizacii
from sborka import B, D, FOTO, RAZDEL, Rabota, otzyvy_stranicy

PUB, e = R / 'public', html.escape
KOPIYA = 'https://tema-mail.github.io/teyes-sibir-kod'   # так адреса картинок записаны в разметке Tilda, boevaya.py меняет на домен


def vstavit(s, metka, blok, posle):
    s = re.sub(rf'<!--{metka}-->.*?<!--/{metka}-->', '', s, flags=re.S)
    m = list(re.finditer(posle, s))
    assert len(m) == 1, (metka, len(m))
    return s[:m[0].end()] + f'<!--{metka}-->{blok}<!--/{metka}-->' + s[m[0].end():]


def blok_div(s, i):
    """Кусок разметки от <div> на месте i до его закрытия."""
    g = 0
    for m in re.finditer(r'<div\b|</div>', s[i:]):
        g += 1 if m[0] != '</div>' else -1
        if not g:
            return s[i:i + m.end()]


def razdel(f, raboty):
    s = f.read_text('utf-8')
    s = re.sub(r'<!--rb-spisok-->.*?<!--/rb-spisok-->', '', s, flags=re.S)
    nach = re.search(r'class="t-card__container t774__container[^>]*>', s).end()
    k = [m.start() for m in re.finditer(r'<div\s+class="t-card__col t774__col', s) if m.start() >= nach]
    obrazec = blok_div(s, k[min(1, len(k) - 1)])   # вторая карточка: у первой бывает лишняя кнопка
    assert 't-card__btn_second' not in obrazec, f
    lid, url = re.search(r'li_title__(\d+)', obrazec)[1], re.search(r'<a\s+href="([^"]+)"', obrazec)[1]
    nom, rec = re.search(r'cardtitle(\d+)_(\d+)', obrazec).groups()
    foto = re.search(r'data-original="([^"]+)"', obrazec)[1]
    kart = ''
    for r in raboty:
        novoe = f'{B}{FOTO}{r.i}/{r.t["geroy"]}.webp'
        k = obrazec.replace(KOPIYA + foto[len(B):], KOPIYA + novoe[len(B):]).replace(foto, novoe).replace(url, f'{B}{r.put}/').replace(lid, f'99{r.i:06d}0001')
        k = re.sub(r"background-image:url\('[^']*'\)", 'background-image:none', k)   # фото грузит скрипт Tilda при подходе; полное фото здесь тянуло все карточки сразу, 12 МБ
        k = k.replace(f'cardtitle{nom}_{rec}', f'cardtitle9{r.i}_{rec}').replace(f'cardbtn{nom}_{rec}', f'cardbtn9{r.i}_{rec}')
        k, c = re.subn(r'(class="t-card__link"[^>]*>)[^<]*(</a>)', lambda m: m[1] + e(r.t['h1']) + m[2], k)
        assert c == 1 and url not in k and foto not in k, (f, r.i)
        kart += k
    f.write_text(vstavit(s, 'rb-spisok', kart, r'class="t-card__container t774__container[^>]*>'), 'utf-8')


def kamery(raboty):
    f = PUB / 'services/camera360/index.html'
    kart = ''.join(f'<a class="tsb-work tsb-card" href="{B}{r.put}/">{r.img(r.t["geroy"])}<span>{e(r.t["polno"])}: {e(r.t["chto"][0].lower() + r.t["chto"][1:])}</span></a>' for r in raboty)
    f.write_text(vstavit(f.read_text('utf-8'), 'rb-kamery', kart, r'Наши работы с круговым обзором</h2>\s*<div class="tsb-works">'), 'utf-8')


if __name__ == '__main__':
    ceny, otz = json.loads((D / 'ceny.json').read_text('utf-8')), otzyvy_stranicy()
    vse = sorted((Rabota(int(i), ceny, otz) for i in json.loads((D / 'opublikovano.json').read_text('utf-8'))), key=lambda r: r.t['data'], reverse=True)
    razdel(PUB / 'works/index.html', vse)
    for m in sorted({r.ms for r in vse if r.razdel('')}):
        razdel(PUB / 'works' / RAZDEL.get(m, m) / 'index.html', [r for r in vse if r.ms == m])
        print(m, sum(r.ms == m for r in vse))
    kamery([r for r in vse if r.t['gl'] == '360'])
    signalizacii.vse(vse)
