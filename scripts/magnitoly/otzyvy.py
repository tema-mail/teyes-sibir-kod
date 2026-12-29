#!/usr/bin/env python3
"""Отзывы для страниц сайта из общей базы data/otzyvy.json (2ГИС, Яндекс Карты; Артём 28.12.2026: «точные и уникальные под страницу отзывы»).

python3 scripts/magnitoly/otzyvy.py              – проверить базу и раздать отзывы новым страницам (старые не трогаем)
python3 scripts/magnitoly/otzyvy.py --zanovo     – раздать всем заново
python3 scripts/magnitoly/otzyvy.py --najti marka=Toyota uslugi=sig temy=garant   – найти отзывы для любой страницы

Подбор: тот же кузов → та же модель → та же марка → без названной машины. Странице марки (модель «*») – её машины, все разные. Внутри – с фото и реже показанные, темы на странице разные.
Раздача лежит в data/magnitoly/otzyvy-stranicy.json: адрес страницы → номера отзывов.
"""
import collections, importlib, json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[2]
BAZA = json.loads((R / 'data/otzyvy.json').read_text('utf-8'))
RAZDACHA = R / 'data/magnitoly/otzyvy-stranicy.json'
PO_ID = {o['id']: o for o in BAZA['otzyvy']}
N = 5
MAGNITOLA = {'mag', 'kup', 'nastr'}   # на странице магнитолы не нужен отзыв только о сигнализации
SEMYA = {('Toyota', 'Land Cruiser'): 'Prado', ('Toyota', 'Prado'): 'Land Cruiser'}


def najti(**f):
    """Отзывы для сайта по полям базы: marka, model, kuzov – равно; uslugi, temy – есть в списке."""
    return [o for o in BAZA['otzyvy'] if o['na_sayt'] and all(v in o[k] if isinstance(o[k], list) else o[k] == v for k, v in f.items())]


def yarus(o, marka, model, kuzov):
    if o['marka'] == marka and o['model'] == model:
        return 0 if not kuzov or o['kuzov'] == kuzov else 1 if not o['kuzov'] else 2
    if o['marka'] == marka:
        return 3 if o['model'] and o['model'] == SEMYA.get((marka, model)) else 4
    return 5 if not o['marka'] else 6


def sleduyushchij(marka, model, kuzov, uzhe, raz, zanyaty, nabory=()):
    """Следующий отзыв страницы. raz – сколько страниц уже показывают отзыв; zanyaty – отзывы соседних кузовов: повторяем только отзыв о самой этой машине."""
    ya = lambda o: yarus(o, marka, model, kuzov)
    temy = collections.Counter(t for o in uzhe for t in o['temy'][:2])
    nado_foto = 2 - sum(bool(o['kadr']) for o in uzhe) >= N - len(uzhe)   # первые две карточки – с фото
    semya = sum(ya(o) == 3 for o in uzhe)
    povtor = sum(o['id'] in zanyaty for o in uzhe)

    def mozhno(o):
        y = ya(o)
        if len(uzhe) == N - 1 and frozenset([o['id']] + [u['id'] for u in uzhe]) in nabory:   # такой пятёрки на сайте ещё нет
            return False
        return (o not in uzhe and MAGNITOLA & set(o['uslugi']) and (o['kadr'] or not nado_foto) and not (y == 3 and semya > 1)
                and not (model == '*' and o['model'] and o['model'] in [u['model'] for u in uzhe])
                and not (y >= 5 and o['avto'] in [u['avto'] for u in uzhe]) and (o['id'] not in zanyaty or y == 0 and (kuzov or povtor < 2)))

    def ves(o):
        y = ya(o)
        return (y, raz[o['id']] // 2 if y > 1 else 0, not o['kadr'], raz[o['id']], sum(temy[t] for t in o['temy'][:2]), -int(o['data'].replace('-', '')))
    return min(filter(mozhno, najti()), key=ves)


def stranicy():
    """Модели и их страницы: сначала кузова, главная – последней. Страницы марок (marka_*.py) – после всех моделей."""
    for f in sorted((R / 'scripts/magnitoly').glob('teksty_*.py')):
        T = importlib.import_module(f.stem)
        yield T.K, sorted(T.STR, key=lambda k: (not k, k)), T.MARKA, getattr(T, 'OTZYV_MODEL', T.IM)
    for f in sorted((R / 'scripts/magnitoly').glob('marka_*.py')):
        T = importlib.import_module(f.stem)
        yield T.K, [''], T.MARKA, '*'


def razdat(zanovo=False):
    r = {} if zanovo or not RAZDACHA.exists() else json.loads(RAZDACHA.read_text('utf-8'))
    raz = collections.Counter(x for v in r.values() for x in v)
    for K, kuzova, marka, model in stranicy():
        adres = lambda k: K + (f'/{k}' if k else '')
        novye = {k: [] for k in kuzova if adres(k) not in r}
        for _ in range(N):   # по кругу: каждому кузову по отзыву, чтобы отзывы марки не достались одному
            for k, v in novye.items():
                sosedi = {x for q in kuzova if q != k for x in r.get(adres(q), [o['id'] for o in novye.get(q, [])])}
                nabory = {frozenset(x) for x in r.values()} | {frozenset(o['id'] for o in x) for x in novye.values() if len(x) == N}
                v.append(sleduyushchij(marka, model, k, v, raz, sosedi, nabory))
                raz[v[-1]['id']] += 1
        for k, v in novye.items():
            r[adres(k)] = [o['id'] for o in sorted(v, key=lambda o: (not o['kadr'], yarus(o, marka, model, k)))]
    RAZDACHA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    return r, raz


def dlya(put, boy=True):
    """Отзывы страницы. В образце новой модели, до раздачи, – первые подходящие, чтобы посмотреть вид; в бой без раздачи страница не соберётся."""
    r = json.loads(RAZDACHA.read_text('utf-8'))
    if put in r or boy:
        return [PO_ID[x] for x in r[put]]
    return [o for o in najti() if MAGNITOLA & set(o['uslugi']) and o['kadr']][:2] + [o for o in najti() if MAGNITOLA & set(o['uslugi']) and not o['kadr']][:3]


def proverit():
    err = []
    for o in BAZA['otzyvy']:
        err += [f'{o["id"]}: цитаты нет в отзыве: {k[:50]}' for k in o['citata'].split(' … ') if k not in o['tekst']]
        if o['na_sayt'] and (re.search(r'—|KingBeats|Wide Media|гаранти\w* .{0,20}\d+ мес', o['citata']) or o['ocenka'] < 4 or not o['citata'] or 'dubl' in o):
            err.append(f'{o["id"]}: на сайт нельзя')
        if o['kadr'] and not (R / f'data/magnitoly/kartinki/{o["kadr"]}.webp').exists():
            err.append(f'{o["id"]}: нет кадра {o["kadr"]}')
    return err


if __name__ == '__main__':
    if sys.argv[1:2] == ['--najti']:
        for o in najti(**dict(x.split('=', 1) for x in sys.argv[2:])):
            print(o['id'], o['data'], o['ploshchadka'], '|', o['avto'], '|', ','.join(o['uslugi']), '|', ','.join(o['temy']), '|', o['citata'][:90])
        sys.exit()
    err = proverit()
    r, raz = razdat('--zanovo' in sys.argv)
    nab = collections.Counter(tuple(sorted(v)) for v in r.values())
    err += [f'одинаковый набор на {c} страницах' for c in nab.values() if c > 1]
    err += [f'{p}: фото меньше двух' for p, v in r.items() if sum(bool(PO_ID[x]['kadr']) for x in v) < 2]
    svoi = {p: [PO_ID[x]['avto'] for x in v] for p, v in r.items()}
    for p, v in svoi.items():
        print(p.replace('/services/installation_teyes', ''), '|', '; '.join(v))
    print(f'страниц {len(r)}, отзывов в работе {len(raz)}, один отзыв максимум на {max(raz.values())} страницах, ошибок {len(err)}')
    print('\n'.join(err))
    sys.exit(bool(err))
