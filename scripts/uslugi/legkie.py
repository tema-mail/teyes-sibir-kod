"""Лёгкие копии фото для страниц услуг: рядом с <имя>.webp лежат <имя>-480.webp и <имя>-800.webp, браузер сам берёт нужную (srcset).

Артём 29.12.2026: «очень плохо медленно загружаются фото на этой странице, почему?» – карточка шириной 190 px тянула кадр 1200×1600 на 280 КБ.
"""
import pathlib, re
from PIL import Image

PUB = pathlib.Path(__file__).resolve().parents[2] / 'public'
B = '/teyes-sibir-kod'
SHIRINY, KACHESTVO = (480, 800), 76


def kopii(src):
    """Адрес фото → srcset и размеры кадра; маленькое фото не трогаем."""
    f = PUB / src.removeprefix(B).lstrip('/')
    with Image.open(f) as im:
        w, h = im.size
        out = []
        for x in SHIRINY:
            if x >= w * .9:
                continue
            k = f.with_name(f'{f.stem}-{x}.webp')
            if not k.exists() or k.stat().st_mtime < f.stat().st_mtime:
                im.convert('RGB').resize((x, round(h * x / w)), Image.LANCZOS).save(k, quality=KACHESTVO, method=6)
            out.append(f'{src.removesuffix(".webp")}-{x}.webp {x}w')
    return ', '.join(out + [f'{src} {w}w']) if out else '', w, h


def legkie(s):
    """srcset всем фото блока. sizes – ширина, нужная кадру с учётом обрезки по высоте: лежачее фото в узкой рамке шире самой рамки.
    На телефоне ширина нарочно меньше настоящей: экран ×3 тянул бы полный кадр, а 800 px ему хватает."""
    def img(m, v_ryad):
        t, src = m[0], re.search(r'\bsrc="([^"]+\.webp)"', m[0])
        if not src or 'srcset=' in t or not src[1].startswith(B + '/assets/'):
            return t
        ss, w, h = kopii(src[1])
        if not ss:
            return t
        sizes = ('(min-width:960px) 360px, 62vw' if w > h else '(min-width:960px) 290px, 44vw') if v_ryad else '(min-width:960px) 300px, 160px' if 's-sertifikat' in src[1] else '(min-width:960px) 760px, 66vw'
        return t.replace(src[0], f'{src[0]} srcset="{ss}" sizes="{sizes}"')
    s = re.sub(r'<figure><img\b[^>]*>', lambda m: img(m, True), s)
    return re.sub(r'<img\b[^>]*>', lambda m: img(m, False), s)
