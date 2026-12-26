#!/usr/bin/env python3
"""Факты для страниц сигнализаций → data/signalizacii/fakty.json (в git: базы лежат вне репо).

  python3 scripts/signalizacii/fakty.py

StarLine – ~/Documents/StarLine-база (rows.json: обход штатного иммобилайзера presented/missing/undefined),
Pandora – ~/Documents/Pandora-база/pandora.json (Immobilizer bypass Yes/No по поколениям и годам).
Статус Pandora пишем, только если все её записи, пересекающиеся по годам, говорят одно; иначе «зависит от версии».
Оговорки Pandora (поле podskazka: «только 1.6», «кроме гибрида», «только с ключом») и неполный охват лет «есть» тоже снимают (ревью 26.12.2026).
"""
import html, json, os, pathlib, re, collections
import stranitsy

H = pathlib.Path(os.path.expanduser('~'))
OUT = pathlib.Path(__file__).resolve().parents[2] / 'data/signalizacii/fakty.json'
IDX = json.load(open(H / 'Documents/StarLine-база/cars_index.json'))
ROWS = json.load(open(H / 'Documents/StarLine-база/rows.json'))
PND = json.load(open(H / 'Documents/Pandora-база/pandora.json'))
assert len(IDX) == len(ROWS)
SL = []
NE_LEGK = re.compile(r'K1300S|F850|R1[23]00|Gold Wing|Actros|Arocs|FH$|Mighty')  # мотоциклы и грузовики
for c, r in zip(IDX, ROWS):  # один порядок съёма: проверяем по марке, имени и годам
    assert (c['brand'], c['name'], c['period']) == (r['b'], r['n'], r['p']), (c, r)
    n = c['name']
    if NE_LEGK.match(n):
        continue
    SL.append(dict(marka=c['brand'], model=n.replace(' RHD', '').replace('-class', '-Class'), prav=n.endswith(' RHD') or ' RHD ' in n, ot=c['year_from'] or c['year_to'] or 0,
                   do=c['year_to'] or 2026, kompl=c['equipment'] or '', obhod={'presented': 'есть', 'missing': 'нет'}.get(r['immo'], 'не изучен')))
OGOV = [('гибрид', r'hybrid vehicle versions|except for hybrid|no bypass for hybrid|not designed for hybrid'), ('ключ', r'only for key cars'),
        ('часть', r'only for petrol engines|petrol engines only|only for 1\.6|only for the vehicles equipped with|supported only for: ?1\.5|only for engines|not available for (?:configurations|all car|tdi)'
                  r'|vehicles (?:with|equipped with) an? oem t-box|equipped with a t-box|available only on configurations|option 1cr|pre-(?:starting )?heater|for trims with turbocharged')]
for c in PND:
    p = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(c.get('podskazka') or ''))).lower()
    c['ogov'] = next((k for k, r in OGOV if re.search(r, p)), None)
    c['obhod'] = {'Yes': 'есть', 'No': 'нет'}.get(c['obhod'], 'не изучен')


def zapusk(k):
    k = k.lower()
    if 'start-stop' in k:
        return 'Кнопка'
    if k.startswith('ключ') or 'без keyless' in k:
        return 'Ключ'
    if 'keyless' in k or 'интеллект' in k:
        return 'Смарт-ключ'
    return ''


def motor(k):
    k = k.lower()
    return 'подзаряжаемый гибрид' if 'plug-in' in k else 'гибрид' if 'hybrid' in k else 'электро' if 'electric' in k else ''


def svodka(st):
    s = set(st)
    if not s:
        return 'нет в базе'
    if len(s) == 1:
        return s.pop()
    return 'зависит от версии' if s & {'есть', 'зависит от версии'} else 'нет'


GIB = re.compile(r'hybrid|phev|hev\b|e-power|гибрид|plug-in|\bev\b|electr', re.I)
KNOP = re.compile(r'start.?/? ?-?stop|start/stop|button|push|smart', re.I)
KLYUCH = re.compile(r'\bkey\b', re.I)


def ta_versiya(c, z, mo):
    """Запись Pandora про ту же машину? Гибрид не отвечает за бензин, версия с кнопкой – за версию с ключом."""
    v = f"{c['versiya'] or ''} {c['model']}"
    if not mo and GIB.search(v) and not re.search(r'cvt,|gasoline', v, re.I) or mo and re.search(r'\bpetrol|gasoline|diesel', v, re.I):
        return False
    knop, kl = bool(KNOP.search(v)), bool(KLYUCH.search(re.sub(r'keyless|smart.?key|without (a )?key', '', v, flags=re.I)))
    return not (z == 'Ключ' and knop and not kl or z in ('Кнопка', 'Смарт-ключ') and kl and not knop)


def otvet(c, z, mo, gib_ryadom, do):
    """Ответ записи с учётом оговорки Pandora к ней."""
    if c['obhod'] != 'есть' or not c['ogov']:
        return c['obhod']
    if c['ogov'] == 'гибрид':
        return 'нет' if mo else 'есть' if gib_ryadom else 'зависит от версии'
    if c['ogov'] == 'ключ' and (z or do <= 2012):  # кнопки пуска на этих машинах до 2012 года не было
        return 'нет' if z in ('Кнопка', 'Смарт-ключ') else 'есть'
    return 'зависит от версии'


def pandora(cars, ot, do, z='', mo='', gib_ryadom=False):
    """Поколение подходит, если общие годы – не меньше половины короткого из двух периодов."""
    def ok(c):
        x, y = min(c['years']), max(c['years'])
        o = min(y, do) - max(x, ot)
        return o >= 0 and o >= min(y - x, do - ot) / 2
    vse = [c for c in cars if c['years'] and ok(c)]
    te = [c for c in vse if ta_versiya(c, z, mo)] if z is not None else vse
    if vse and not te:  # есть записи только про другую версию этой машины
        return 'нет' if svodka(c['obhod'] for c in vse) == 'нет' else 'зависит от версии'
    itog = svodka(otvet(c, z, mo, gib_ryadom, do) for c in te)
    # у версии «есть» – только если записи закрывают хотя бы половину её лет
    gg = {g for c in te for g in range(max(min(c['years']), ot), min(max(c['years']), do) + 1)}
    if z is not None and itog == 'есть' and len(gg) / (do - ot + 1) < .5:
        return 'зависит от версии'
    # у марки одна строка на все годы: «есть» – только если записи закрывают их целиком
    if z is None and itog == 'есть' and (max(max(c['years']) for c in te) + 4 < do or min(min(c['years']) for c in te) - 4 > ot):
        return 'зависит от версии'
    return itog


KIR = str.maketrans('асеорхмтк', 'aceopxmtk')
PSEVDO = {'патриот': 'patriot', 'niva 4x4': '4x4 niva', 'xray': 'x-ray', 'ex35': 'ex25', 'fx': 'fx35', 'g25 g35 g37': 'g25', 'g35 g37': 'g25', 'jx35': 'jx',
          'm35 m35x m45': 'm45', 'm25': 'q70', 'm37x': 'q70', 'e-class coupe': 'e', 'gle coupe': 'gle', 'tribeca': 'b9 tribeca', 'm-class': 'ml', 'lancer evo': 'lancer evolution'}


def imya_re(m):
    """Имя модели → шаблон, который узнаёт её в другой записи: «Серия 5» = «5-series», «C-Class» = «C IV», «CS35Plus» = «CS35 Plus»."""
    m = re.sub(r'\s+', ' ', m.lower().replace("'", '')).strip()
    if not m:
        return ''
    m = PSEVDO.get(m, re.sub(r'(?<=[a-z\d])plus$', ' plus', m))
    m = re.sub(r'^серия (\d)', r'\1-series', m)
    m = re.sub(r'-class\b.*', '', m).translate(KIR)
    ch = [re.escape(x) for x in re.findall(r'\d+|[a-zа-яё]+|[^\sa-zа-яё\d-]', m)]
    return r'[\s-]*'.join(ch) + (r'(?!\d)' if m[-1:].isdigit() else r'(?![a-zа-яё])')


def podhodit(m, t):
    t = t.lower().replace("'", '').translate(KIR)
    return any(re.match(imya_re(m), x.strip()) for x in [t] + t.split('/'))


# «Civic 4D» – тот же Civic, а Fit Shuttle – уже не Fit
KUZOV = re.compile(r'\b(\dD|sedan|hatchback|wagon|coupe|liftback|cc|sw|max|b4|wrx|sti|allroad|cross country|gt|tourer|variant|tepee|multispace|рестайлинг)\b|\+| \d{3}$', re.I)


def svoi(cars, imya, imena, ostalnye=True):
    """Записи Pandora именно этой модели: Corolla Axio не смешиваем с Corolla, а Polo Sedan ищем в Polo."""
    kit = lambda c: bool(re.search(r'\bchina\b|\bcn\b', f"{c['model']} {c['versiya'] or ''}", re.I))
    if '(CN)' in imya:  # версия для Китая – только по китайским записям
        return [c for c in cars if kit(c) and podhodit(imya.replace('(CN)', '').strip(), c['model'])]
    cars = [c for c in cars if not kit(c)] or cars
    def dom(t):  # «DS4/DS5» – запись обеих моделей; «Corolla Axio» – только Axio, не Corolla
        ms = [m for m in imena if podhodit(m, t)]
        return {imya_re(m) for m in ms if len(m) == max(map(len, ms))}
    d = [(c, dom(c['model'])) for c in cars]
    for m in [imya] + sorted((x for x in imena if x != imya and podhodit(x, imya) and KUZOV.search(imya)), key=lambda x: (-len(x), x)) + [None] * ostalnye:
        hit = [c for c, x in d if (imya_re(m) in x if m else not x)]
        if hit:
            return hit
    return []


def versii(sl, pn):
    g = collections.OrderedDict()
    for c in sorted(sl, key=lambda c: (c['model'], c['ot'], c['prav'], c['kompl'])):
        g.setdefault((c['model'], c['prav'], c['ot'], c['do'], zapusk(c['kompl']), motor(c['kompl'])), []).append(c['obhod'])
    im = {k[0] for k in g}
    gib = {k[0] for k in g if k[5]}
    return [dict(model=m, prav=p, ot=a, do=b, zapusk=z, motor=mo, starline=svodka(o), pandora=pandora(svoi(pn, m, im), a, b, z, mo, m in gib))
            for (m, p, a, b, z, mo), o in g.items()]


out = {}
for x in stranitsy.modeli():
    sl = [c for c in SL if c['marka'] == x['sl_marka'] and re.fullmatch(x['sl'], c['model'])]
    pn = [c for c in PND if c['brand'].lower().startswith(x['p_marka'].lower()) and re.match(x['p'], c['model'])]
    out[x['slug']] = dict(versii=versii(sl, pn), pandora=[dict(pokolenie=c['model'], ot=min(c['years'] or [0]), do=max(c['years'] or [0]),
                          versiya=c['versiya'], obhod=c['obhod']) for c in pn])
for x in stranitsy.marki():
    sl = [c for c in SL if c['marka'] == x['sl_marka']]
    pn = [c for c in PND if c['brand'].lower().startswith(x['p_marka'].lower())]
    by = collections.OrderedDict()
    for c in sl:
        by.setdefault(c['model'], []).append(c)
    out[x['slug']] = dict(vsego_starline=len(sl), s_obhodom_starline=sum(c['obhod'] == 'есть' for c in sl), vsego_pandora=len(pn),
                          s_obhodom_pandora=sum(c['obhod'] == 'есть' for c in pn),
                          modeli=[dict(model=m, ot=min(c['ot'] for c in cs), do=max(c['do'] for c in cs), prav=any(c['prav'] for c in cs),
                                       versiy=len(cs), starline=svodka(c['obhod'] for c in cs),
                                       pandora=pandora(svoi(pn, m, set(by), False),
                                                       min(c['ot'] for c in cs), max(c['do'] for c in cs), None)) for m, cs in by.items()])
KITAY = {'Aito': 'aito', 'Avatr': 'avatr', 'BAIC': 'baic', 'BYD': 'byd', 'Changan': 'changan', 'Chery': 'chery', 'Deepal': 'deepal', 'Dongfeng': 'dongfeng', 'Evolute': 'evolute',
         'Exeed': 'exeed', 'FAW': 'faw', 'GAC': 'gac', 'GWM': 'great wall', 'Geely': 'geely', 'HAVAL': 'haval', 'Hongqi': 'hongqi', 'JAC': 'jac', 'Jaecoo': 'jaecoo', 'Jetour': 'jetour',
         'Jetta': 'jetta', 'Kaiyi': 'kaiyi', 'LiXiang': 'lixiang', 'Livan': 'livan', 'Lynk&Co': 'lynk', 'MG': 'mg', 'Omoda': 'omoda', 'Soueast': 'soueast', 'Tank': 'tank', 'Tenet': 'tenet',
         'Voyah': 'voyah', 'WEY': 'wey', 'Zeekr': 'zeekr'}
out['chinese-cars'] = [dict(marka=m, starline=sum(c['marka'] == m for c in SL), starline_est=sum(c['marka'] == m and c['obhod'] == 'есть' for c in SL),
                            pandora=sum(html.unescape(c['brand']).lower().startswith(p) for c in PND), pandora_est=sum(html.unescape(c['brand']).lower().startswith(p) and c['obhod'] == 'есть' for c in PND))
                       for m, p in KITAY.items()]
OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
pusto = [k for k, v in out.items() if isinstance(v, dict) and not v.get('versii', v.get('modeli'))]
print('страниц', len(out), '| без версий StarLine:', pusto, '| модели без Pandora:', [k for k, v in out.items() if isinstance(v, dict) and 'pandora' in v and not v['pandora']],
      '| марки без Pandora:', [k for k, v in out.items() if isinstance(v, dict) and v.get('vsego_pandora') == 0])
