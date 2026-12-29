"""Лёгкие фото на ВСЕХ страницах боевой сборки: каждому тяжёлому <img> – копии 480 и 800 px и srcset + sizes.

Артём 29.12.2026: «правила поставь, чтобы мы по всем изображениям так работали всегда». Поэтому не руками в каждом
скрипте страниц, а здесь, при сборке: новое фото не может выйти тяжёлым. Зовёт scripts/boevaya.py. Копии живут только
в сборке (в репозиторий не кладём: предел Pages 1 ГБ), между сборками их хранит .foto-kesh (actions/cache).
"""
import concurrent.futures, hashlib, os, pathlib, re, shutil, sys
from PIL import Image, ImageOps

KESH = pathlib.Path(__file__).resolve().parents[1] / '.foto-kesh'
SHIRINY, KACHESTVO = (480, 800), 76
TYAZHELOE, SHIRE = 40_000, 600          # легче 40 КБ или уже 600 px – не трогаем
# Класс рамки → нужная ширина на компьютере, px, и доля экрана телефона. Снято с живых страниц 29.12.2026 (1440 и 390).
# Телефону – 2/3 настоящей рамки: экран ×3 иначе тянул бы полный кадр, а 800 px ему хватает.
RAMKI = (('tm-ph', 300, 32), ('tm-kz', 300, 32), ('tm-ln__o', 220, 27), ('tm-rb', 380, 62), ('rb-sh', 380, 62), ('tm-ot', 380, 62),
         ('tsb-work', 380, 62), ('tm-sf', 300, 42), ('product__block', 640, 62), ('tm-hero', 660, 62),
         *((f't-width_{n}', n * 100 - 40, 62) for n in range(3, 13)))   # колонки Tilda: 8 колонок – 760 px
NEZNAKOMAYA = '(min-width:960px) 100vw, 66vw'   # рамку не знаем: компьютеру – как было, телефону – легче
PUSTYE = {'img', 'br', 'hr', 'meta', 'link', 'input', 'source', 'area', 'base', 'col', 'embed', 'track', 'wbr', 'path', 'use'}
TEG = re.compile(r'<!--.*?-->|<(script|style|noscript)\b.*?</\1>|<(/?)([a-zA-Z][\w-]*)((?:[^<>"\']|"[^"]*"|\'[^\']*\')*)>', re.S)
SRC = re.compile(r'(\s(?:src|data-original)=)(["\'])(/assets/[^"\']+?\.(?:webp|jpe?g|png)|/[^"\']+?\.(?:webp|jpe?g|png))\2', re.I)
POLE = re.compile(r'data-field-width-value=["\'](\d+)["\']')   # ширина рамки в Zero Block Tilda; на широком экране блок растёт до 1,25
KLASS = re.compile(r'\bclass=["\']?([^"\'>]*)')


def adres(teg):
    """Настоящий кадр: у Tilda он в data-original, а в src – заглушка 20 px."""
    v = list(SRC.finditer(teg))
    return next((x for x in v if 'data-original' in x[1]), v[0] if v else None)


def kopiya(zadacha):
    """Одна копия: из кэша или заново. Возвращает вес (0 – копия не нужна: не легче кадра)."""
    f, kuda, x, klyuch = zadacha
    k = KESH / f'{klyuch}-{x}-{KACHESTVO}.webp'
    if not k.exists():
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im)
            im = im.convert('RGBA' if im.has_transparency_data else 'RGB')
            vr = k.with_suffix(f'.{os.getpid()}')
            im.resize((x, round(im.height * x / im.width)), Image.LANCZOS).save(vr, 'WEBP', quality=KACHESTVO, method=4)
            vr.replace(k)
    v = k.stat().st_size
    if v >= f.stat().st_size * .9:
        return 0
    shutil.copyfile(k, kuda)
    return v


def razmer(stek, posle):
    """sizes по рамке: идём от фото наружу до первого знакомого класса."""
    for i in range(len(stek) - 1, -1, -1):
        kl = stek[i][1].split()
        if stek[i][3]:
            return f'(min-width:960px) {round(stek[i][3] * 1.25)}px, 62vw'
        for imya, px, vw in RAMKI:
            if imya in kl:
                return f'(min-width:960px) {px}px, {vw}vw'
        if 'tm-ff' in kl and not any(set(x[1].split()) & {'tm-rb', 'tm-hero'} for x in stek[:i]):
            odno = stek[i][2] == 1 and re.match(r'(?:(?!<figure|</div>).)*</div>', posle, re.S)
            return f'(min-width:960px) {580 if odno else 300}px, {62 if odno else 44}vw'
        if 'tm-s' in kl:
            return '(min-width:960px) 580px, 62vw'
    return NEZNAKOMAYA


def tyazhelye(s, out, znaem):
    """Все тяжёлые фото страницы без srcset: (начало тега, конец, адрес, sizes)."""
    stek, naydeno = [], []
    for m in TEG.finditer(s):
        t = (m[3] or '').lower()
        if not t:
            continue
        if m[2]:
            for i in range(len(stek) - 1, -1, -1):
                if stek[i][0] == t:
                    del stek[i:]
                    break
            continue
        if t == 'figure' and stek:
            stek[-1][2] += 1
        if t == 'img':
            a = adres(m[4])
            if a and 'srcset=' not in m[4]:
                f = znaem.setdefault(a[3], out / a[3].split('?')[0].lstrip('/'))
                if f.is_file() and f.stat().st_size > TYAZHELOE:
                    k = KLASS.search(m[4])
                    svoy = [['img', k[1] if k else '', 0, 0]]   # у Tilda ширина бывает в классе самого фото
                    naydeno.append((m.start(), m.end(), a[3], razmer(stek + svoy, s[m.end():m.end() + 1500])))
        elif t not in PUSTYE and not m[4].rstrip().endswith('/'):
            k = KLASS.search(m[4])
            p = POLE.search(m[4]) if k and 't396__elem' in k[1] and 'data-field-widthunits-value="%"' not in m[4] else None
            stek.append([t, k[1] if k else '', 0, int(p[1]) if p else 0])
    return naydeno


def sdelat(out):
    KESH.mkdir(exist_ok=True)
    znaem, str_, nuzhny = {}, {}, set()
    for f in out.rglob('*.html'):
        if f.is_relative_to(out / 'admin'):
            continue
        s = f.read_text('utf-8', errors='surrogateescape')
        if '<img' in s and (n := tyazhelye(s, out, znaem)):
            str_[f] = (s, n)
            nuzhny |= {x[2] for x in n}
    shirina, zadachi = {}, []
    for u in sorted(nuzhny):
        f = znaem[u]
        with Image.open(f) as im:
            w = im.height if im.getexif().get(274, 1) >= 5 else im.width
            if w <= SHIRE or getattr(im, 'is_animated', False):
                continue
        shirina[u], klyuch = w, hashlib.sha256(f.read_bytes()).hexdigest()[:24]
        osnova = f.stem if f.suffix == '.webp' else f.name
        zadachi += [(u, f, f.with_name(f'{osnova}-{x}.webp'), x, klyuch) for x in SHIRINY if x < w * .9]
    with concurrent.futures.ProcessPoolExecutor() as p:
        ves = list(p.map(kopiya, [z[1:] for z in zadachi], chunksize=8))
    ss = {}
    for (u, f, k, x, _), v in zip(zadachi, ves):
        if v:
            ss.setdefault(u, []).append(f'{u.rsplit("/", 1)[0]}/{k.name} {x}w')
    foto = 0
    for f, (s, n) in str_.items():
        for a, b, u, sizes in reversed(n):
            if u in ss:
                srcset = f' srcset="{", ".join(ss[u])}, {u} {shirina[u]}w" sizes="{sizes}"'
                teg = s[a:b]
                if 'data-original=' in teg and 'loading=' not in teg:   # фото грузил скрипт Tilda при подходе – оставляем так же
                    srcset += ' loading="lazy"'
                k = adres(teg).end()
                s, foto = s[:a] + teg[:k] + srcset + teg[k:] + s[b:], foto + 1
        f.write_text(s, 'utf-8', errors='surrogateescape')
    # замок: у каждого широкого тяжёлого фото есть лёгкая копия или она не вышла бы легче
    bez = sorted(u for u in shirina if u not in ss)
    print(f'лёгкие фото: страниц {len(str_)}, мест {foto}, разных фото {len(ss)}, копий {sum(1 for v in ves if v)} на {sum(ves) >> 20} МБ, без копии (не легче) {len(bez)}')
    return bez


def kartochki(out):
    """Карточки работ – фон, а не <img>: srcset там нет, поэтому берём копию 800 px, если она есть. Полное фото сразу в style – брак."""
    n = 0
    for f in (out / 'works').rglob('*.html'):
        s = f.read_text('utf-8', errors='surrogateescape')
        for u in set(re.findall(r'data-original="(/assets/raboty/[^"]+)\.webp"', s)):
            if (out / f'{u[1:]}-800.webp').is_file():
                s, k = re.subn(f'data-original="{re.escape(u)}\\.webp"', f'data-original="{u}-800.webp"', s)
                n += k
        assert "background-image:url('/assets/raboty/" not in s, f'{f}: карточка грузит полное фото сразу'
        f.write_text(s, 'utf-8', errors='surrogateescape')
    print(f'карточек работ с лёгким фото: {n}')


if __name__ == '__main__':
    sdelat(pathlib.Path(sys.argv[1]).resolve())
