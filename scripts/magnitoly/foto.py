#!/usr/bin/env python3
"""Кадр для страницы модели: .venv/bin/python scripts/magnitoly/foto.py ФАЙЛ ИМЯ [kart | shirok | ramka [порог] | X Y W H] → data/magnitoly/kartinki/ИМЯ.webp
kart – карточка магазина 720×720 (shirok – с экраном 12,3 дюйма): оставляем панель с экраном, без верхних логотипов и нижней плашки. ramka – белая карточка CC3L: только экран с рамкой, поле, окна и тень перекрашены в тёмное (светлую рамку «съело» – порог ближе к 250). Номера машин в кадр не берём."""
import pathlib, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

FON = (24, 28, 42)   # фон карточек страницы


def na_temnoe(im, porog):
    """Белое поле вокруг рамки – в тёмное цвет карточек страницы."""
    im = ImageOps.expand(im, 2, 'white')
    svet = ImageChops.darker(ImageChops.darker(*im.split()[:2]), im.split()[2])
    m = svet.point(lambda v: 255 if v >= porog else 0)
    ImageDraw.floodfill(m, (0, 0), 128)
    chisto = svet.point(lambda v: 255 if v >= 250 else 0)   # окна под дефлекторы: крупные чисто белые пятна внутри рамки
    for y in range(0, im.height, 12):
        for x in range(0, im.width, 12):
            if chisto.getpixel((x, y)) == 255:
                ImageDraw.floodfill(chisto, (x, y), 128)
                pyatno = chisto.point(lambda v: 255 if v == 128 else 0)
                if pyatno.histogram()[255] > 1500:
                    m.paste(128, mask=pyatno)
                chisto.paste(0, mask=pyatno)
    m = m.point(lambda v: 255 if v == 128 else 0)
    ten = False   # серая тень под рамкой: снизу вверх, пока не дошли до самой рамки или до просвета
    for y in range(im.height - 1, 0, -1):
        ryad = [im.getpixel((x, y)) for x in range(im.width) if not m.getpixel((x, y))]
        if not ryad and ten or any(max(q) - min(q) > 14 or max(q) < 40 for q in ryad):
            break
        if ryad:
            ten = True
            m.paste(255, (0, y, im.width, y + 1))
    return Image.composite(Image.new('RGB', im.size, FON), im, m.filter(ImageFilter.MaxFilter(3)))

f, imya, *kadr = sys.argv[1:]
porog = int(kadr.pop()) if len(kadr) == 2 else 215
im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
vid = kadr[0] if len(kadr) == 1 else ''
if vid:
    k = im.width / 720
    kadr = [round(x * k) for x in dict(kart=(108, 112, 504, 378), shirok=(60, 112, 600, 378), ramka=(30, 160, 660, 405))[vid]]
if kadr:
    x, y, w, h = map(int, kadr)
    assert x >= 0 and y >= 0 and x + w <= im.width and y + h <= im.height, f'кадр вышел за край {im.size}'
    im = im.crop((x, y, x + w, y + h))
if vid == 'ramka':
    im = na_temnoe(im, porog)
    im = ImageOps.pad(im, (im.width, im.width * 3 // 4), color=FON)
im.thumbnail((1280, 1280))
kuda = pathlib.Path(__file__).resolve().parents[2] / 'data/magnitoly/kartinki' / f'{imya}.webp'
im.save(kuda, quality=82, method=6)
print(kuda.name, im.size, kuda.stat().st_size // 1024, 'КБ')
