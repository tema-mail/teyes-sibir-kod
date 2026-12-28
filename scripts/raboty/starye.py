#!/usr/bin/env python3
"""Фото старых страниц: сервер cases./articles.сеоконтентзавод.рф погиб 02.11.2026, картинки не грузятся. Берём те же файлы с мака и Яндекс Диска, кладём на сайт.

~/Sites/teyes-keysy/.venv/bin/python scripts/raboty/starye.py --skachat     копии по точному имени → ~/Documents/teyes-starye-foto/src
                                                               --nomera      найти номера машин → nomera.json
                                                               --gotovo      закрыть номера, WebP → ~/Documents/teyes-starye-foto/webp
                                                               --proba       что поменяется в public/, без записи
                                                               --boy         заменить адреса в public/ – только после «да» Артёма
Список мёртвых адресов – data/raboty/starye-adresa.json, решения глазами – data/raboty/starye-resheniya.json (krome – не ставить, nomera – какие рамки детектора и правда номера, ramki – закрыть ещё: 4 числа или 4 угла, vruchnuyu – пропавший файл → такой же кадр на Диске).
Детектор принимает экран магнитолы за номер, поэтому каждая рамка смотрится глазами: без строки в решениях кадр не закрывается.
"""
import collections, html, json, os, pathlib, re, shutil, sys, unicodedata, urllib.parse as u
from concurrent.futures import ThreadPoolExecutor

R = pathlib.Path(__file__).resolve().parents[2]
D, H = R / 'data/raboty', pathlib.Path.home()
KEYSY, BAZA = H / 'Sites/teyes-keysy', H / 'Documents/teyes-starye-foto'
KORNI = {'articles': H / 'Documents/Статьи Teyes', 'cases': H / 'Documents/Кейсы Teyes на сайт_Картинки+текст'}
B, SITE, PAPKA = '/teyes-sibir-kod', 'https://teyes-sibir.ru', '/assets/raboty/starye/'
nf = lambda t: unicodedata.normalize('NFC', t)


def chitat(f, pusto=None):
    return json.loads(f.read_text('utf-8')) if f.exists() else pusto


def pisat(f, x):
    f.write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', 'utf-8')


def spisok():
    """[(ключ файла, откуда, адреса, страницы)]; ключ – имя будущего WebP по первой странице."""
    adr = chitat(D / 'starye-adresa.json')
    po = collections.defaultdict(list)
    for p in chitat(KEYSY / 'data/fotobank-karta.json')['papki']:
        for f in p['fayly']:
            po[nf(f['imya'])].append((p['nomer'], f['md5'], p['put'].rstrip('/') + '/' + f['imya']))
    gr = collections.OrderedDict()
    for a, st in adr.items():
        q = u.urlparse(a); gr.setdefault((q.netloc.split('.')[0], nf(u.unquote(q.path))), []).append((a, st))
    out, net, n = [], [], collections.Counter()
    ruki = chitat(D / 'starye-resheniya.json', {}).get('vruchnuyu', {})
    for (h, put), v in gr.items():
        st = sorted({x for _, s in v for x in s})
        f = KORNI[h] / put.lstrip('/')
        kand = po.get(put.split('/')[-1], []) if '/media/cases/' in put else []
        svoi = [x for x in kand if str(x[0]) == put.split('/')[-2]] or kand
        ist = ('mac', str(f)) if f.exists() else ('disk', svoi[0][2]) if len({x[1] for x in svoi}) == 1 else ('disk', ruki[put]) if put in ruki else None
        if not ist:
            net.append((put, st)); continue
        s = pathlib.Path(put).stem if len(st) > 3 else st[0].split('/')[-2]
        s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-'); n[s] += 1
        out.append((s if len(st) > 3 else f'{s}-{n[s]}', ist, [x for x, _ in v], st))
    return out, net


def skachat():
    sys.path.insert(0, str(KEYSY / 'scripts'))
    import fotobank
    (BAZA / 'src').mkdir(parents=True, exist_ok=True)

    def odin(x):
        k, (gde, put), *_ = x
        cel = BAZA / 'src' / (k + pathlib.Path(put).suffix.lower())
        if cel.exists() and cel.stat().st_size:
            return
        for popytka in range(3):
            try:
                shutil.copy(put, cel) if gde == 'mac' else fotobank.skachat_fayl(put, cel)
                return
            except Exception as er:
                oshibka = er
        return f'{k}: {oshibka}'
    out, net = spisok()
    with ThreadPoolExecutor(8) as p:
        bad = [x for x in p.map(odin, out) if x]
    print('файлов', len(out), 'не нашли', len(net), 'ошибок', len(bad), bad[:5])


def otkryt(f, storona=1200):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    im.thumbnail((storona, storona), Image.Resampling.LANCZOS)
    return im


def nomera():
    sys.path.insert(0, str(KEYSY / 'scripts'))
    import foto
    f = BAZA / 'nomera.json'
    it = chitat(f, {})
    for x in sorted((BAZA / 'src').iterdir()):
        if x.stem not in it:
            it[x.stem] = foto.nayti(otkryt(x))
    pisat(f, it)
    print('кадров', len(it), 'с рамками', sum(bool(v) for v in it.values()), 'уверенно', sum(any(y['uverennost'] >= .8 for y in v) for v in it.values()))


def zakryt(im, ramki):
    """Размытие по табличке номера – тем же способом, что у новых работ (foto.py)."""
    import cv2, foto
    import numpy as np
    rgb = np.array(im); out = rgb.copy(); h, w = rgb.shape[:2]
    for r in ramki:
        if len(r) == 8:
            t = list(zip(r[::2], r[1::2]))
        else:
            x1, y1, x2, y2 = r
            t = foto.kontur_tablichki(rgb, x1, y1, x2, y2) or [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        m, vys = np.zeros((h, w), np.uint8), max(max(y for _, y in t) - min(y for _, y in t), 4)
        cv2.fillPoly(m, [np.array(t, np.int32)], 255)
        k = max(2, vys // 20) * 2 + 1
        m = cv2.dilate(m, np.ones((k, k), np.uint8))
        out = np.where(m[..., None] > 0, cv2.GaussianBlur(rgb, (0, 0), max(8.0, vys * .5)), out)
    from PIL import Image
    return Image.fromarray(out.astype('uint8'))


def gotovo():
    sys.path.insert(0, str(KEYSY / 'scripts'))
    nom, resh = chitat(BAZA / 'nomera.json'), chitat(D / 'starye-resheniya.json')
    (BAZA / 'webp').mkdir(exist_ok=True)
    zakr = ves = 0
    for x in sorted((BAZA / 'src').iterdir()):
        k = x.stem
        cel = BAZA / 'webp' / f'{k}.webp'
        if k in resh.get('krome', []):
            cel.unlink(missing_ok=True); continue
        if cel.exists() and cel.stat().st_mtime > x.stat().st_mtime:
            ves += cel.stat().st_size; continue
        r = [nom[k][j]['ramka'] for j in resh['nomera'].get(k, [])] + resh['ramki'].get(k, [])
        im = otkryt(x)
        if r:
            im = zakryt(im, r); zakr += 1
        im.save(cel, 'WEBP', quality=74, method=6)
        ves += cel.stat().st_size
    print('готово', len(list((BAZA / 'webp').iterdir())), 'номер закрыт на', zakr, 'вес МБ', round(ves / 1e6, 1))


MERTV = r'https?://(?:cases|articles)\.(?:xn--80aegbamtybgbg2atc|сеоконтентзавод)[^"\'\s<>)]*'


MASTER = 'article-service-expert-teyes-sibir-v1'
# Замер 28.12.2026 на 390 и 1440: у этих кадров в стилях страницы нет высоты, атрибут height тянет фото. Страница → файл
RASTYANUTO = {'work/bmw/ustanovka-teyes-lux-one-bmw-x5-e70-novosibirsk': MASTER, 'work/lexus/ustanovka-teyes-lux-one-lexus-rx-novosibirsk-case-94': MASTER,
              'work/toyota/ustanovka-teyes-lux-one-toyota-harrier-novosibirsk': MASTER,
              **{f'work/{m}/{x}': x + '-1' for m, x in (('honda', 'ustanovka-teyes-cc3-2k-honda-vezel-1-novosibirsk'), ('toyota', 'ustanovka-teyes-cc3-2k-toyota-camry-novosibirsk'),
                                                         ('toyota', 'ustanovka-teyes-cc3-l-toyota-rav-4-novosibirsk'))}}
SNYATO = '<!--snyato-->'


def rovno(t, stranitsa):
    f = RASTYANUTO.get(stranitsa)
    return re.sub(r'<img (?=[^>]*' + re.escape(PAPKA + f) + r'\.webp)(?![^>]*style=)', '<img style="height:auto" ', t) if f else t


def pusto(t):
    """Файл пропал совсем: убираем рамку целиком, в разметке для поиска ставим первое живое фото страницы."""
    t = re.sub(r'<figure\b(?:(?!</?figure\b).)*?</figure>', lambda m: SNYATO if re.search(r'src=["\']' + MERTV, m[0]) else m[0], t, flags=re.S)
    t = re.sub(r'<a\b[^>]*href=["\']' + MERTV + r'(?:(?!</a>).)*</a>', SNYATO, t, flags=re.S)
    t = re.sub(r'<img\b[^>]*src=["\']' + MERTV + r'[^>]*>', SNYATO, t)
    n = 1
    while n:   # рамка, в которой ничего не осталось, уходит вместе с кадром
        t, n = re.subn(r'<(div|p|li|span|button|picture)\b[^>]*>\s*(?:' + SNYATO + r'\s*)+</\1>', SNYATO, t)
    t = t.replace(SNYATO, '')
    zh = re.search(re.escape(B + PAPKA) + r'[^"\'\s<>)&]+', t)
    og = re.search(r'property="og:image" content="([^"]+)"', t)
    zamena = SITE + zh[0][len(B):] if zh else og and og[1]
    return re.sub(MERTV, zamena, t) if zamena else t


def zamenit(boy):
    """В разметке для поиска и в og:image адрес полный, в тексте страницы – от корня сайта."""
    est = {x.stem for x in (BAZA / 'webp').iterdir()}
    out, _ = spisok()
    nov = {a: PAPKA + k + '.webp' for k, _, ad, _ in out if k in est for a in ad}
    dlinnye = sorted(nov, key=len, reverse=True)
    pat = re.compile('|'.join(re.escape(x) for a in dlinnye for x in dict.fromkeys((a, html.escape(a)))))
    kakoy = {x: nov[a] for a in dlinnye for x in (a, html.escape(a))}
    st, zam, celye, vzyali = 0, 0, 0, set()
    for f in sorted((R / 'public').rglob('*.html')):
        t = f.read_text('utf-8')
        if 'zavod' not in t and 'xn--80aegbamtybgbg2atc' not in t and 'сеоконтентзавод' not in t:
            continue
        polno = lambda m: pat.sub(lambda q: SITE + kakoy[q[0]], m[0])
        c = len(pat.findall(t))
        vzyali |= {kakoy[x] for x in pat.findall(t)}
        t = re.sub(r'<script type="application/ld\+json">.*?</script>|<meta [^>]*>|<link [^>]*>', polno, t, flags=re.S)
        t = rovno(pusto(pat.sub(lambda q: B + kakoy[q[0]], t)), f.parent.relative_to(R / 'public').as_posix())
        st += 1; zam += c
        celye += not re.search(r'(?:cases|articles)\.(?:xn--80aegbamtybgbg2atc|сеоконтентзавод)', t)
        if boy:
            f.write_text(t, 'utf-8')
    if boy:
        cel = R / 'public' / PAPKA.strip('/'); cel.mkdir(parents=True, exist_ok=True)
        for x in vzyali:
            shutil.copy(BAZA / 'webp' / x.split('/')[-1], cel)
    print('страниц', st, 'адресов заменим', zam, 'фото', len(vzyali), 'без мёртвых адресов останется', celye)


if __name__ == '__main__':
    rezhim = sys.argv[1]
    {'--skachat': skachat, '--nomera': nomera, '--gotovo': gotovo, '--proba': lambda: zamenit(False), '--boy': lambda: zamenit(True)}[rezhim]()
