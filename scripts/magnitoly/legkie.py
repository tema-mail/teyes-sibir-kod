"""Лёгкие копии фото на боевых страницах магнитол: srcset 480 и 800 px рядом с кадром, браузер берёт нужную. Копии делает scripts/uslugi/legkie.py.

Артём 29.12.2026 о соседней странице: «очень плохо медленно загружаются фото». Карточка 235 px тянула кадр 1280 px, на странице Toyota фото весили 3,3 МБ.
Размеры мест сняты с живых страниц RAV4 и Toyota 29.12.2026 на 1440 и 390 px.
"""
import functools, importlib.util, pathlib, re

_s = importlib.util.spec_from_file_location('uslugi_legkie', pathlib.Path(__file__).resolve().parents[1] / 'uslugi/legkie.py')
_u = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_u)
kopii = functools.lru_cache(None)(_u.kopii)

# место: рамка на компьютере и на телефоне, px. Кадр обрезается по рамке, поэтому нужная ширина = большее из ширины рамки и высоты × пропорция кадра
MESTA = {'hero': (660, 560, 341, 171), 'kartochka': (255, 159, 104, 104), 'bolshoe': (579, 600, 341, 220), 'para': (289, 600, 170, 220),
         'raboty': (373, 379, 341, 227), 'mg-otzyvy': (569, 285, 293, 183), 'mg-pochemu': (283, 212, 167, 125), 'mg-diler': (270, 384, 150, 213)}


def mesto(do):
    """Что за место у фото: смотрим на разметку перед ним."""
    sekciya = do[do.rfind('<section'):]
    sid = (re.search(r'\bid="([^"]+)"', sekciya[:sekciya.find('>')]) or [0, ''])[1]
    if 'tm-hero' in sekciya[:sekciya.find('>')]:
        return 'hero'
    if sekciya.rfind('<dialog') > sekciya.rfind('</dialog>'):
        return None   # сертификат крупно: нужен полный кадр
    if sekciya.rfind('class="tm-kz') > sekciya.rfind('</a>'):
        return 'kartochka'
    if sid in MESTA:
        return sid
    return 'raboty' if sid == 'mg-raboty' else 'para' if sekciya.rfind('class="tm-ff') > sekciya.rfind('</div>') else 'bolshoe'


def legkie(s):
    def img(m):
        t, src = m[0], re.search(r'\bsrc="([^"]+\.webp)"', m[0])
        if not src or 'srcset=' in t or '/assets/magnitoly/' not in src[1]:
            return t
        gde = mesto(s[:m.start()])
        ss, w, h = kopii(src[1]) if gde else ('', 0, 0)
        if not ss:
            return t
        kw, kh, tw, th = MESTA[gde]
        # телефону – 3/4 нужного: экран ×3 иначе тянул бы полный кадр, а двойной плотности хватает
        sizes = f'(min-width:960px) {round(max(kw, kh * w / h))}px, {round(max(tw, th * w / h) * .75)}px'
        return t.replace(src[0], f'{src[0]} srcset="{ss}" sizes="{sizes}"')
    return re.sub(r'<img\b[^>]*>', img, s)
