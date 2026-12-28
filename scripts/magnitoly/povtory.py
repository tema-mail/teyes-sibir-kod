#!/usr/bin/env python3
"""Одинаковые предложения в текстах разных моделей и марок: python3 scripts/magnitoly/povtory.py [модель …] [marka_toyota …] – код 1, если есть. Страницы моделей не должны быть копиями друг друга."""
import collections, importlib, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(R))


def stroki(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ('foto', 'put', 'klyuchi', 'title', 'h1', 'iz'):
                yield from stroki(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from stroki(v)


def predlozheniya(T):
    obshchee = ('Меняем штатную магнитолу на Teyes: меню', 'у машины штатный усилитель', 'Ему нужен свой адаптер', 'заранее.', 'Магнитола с рамкой стоит от {min}, вместе с установкой')   # zagotovka.py – общее для всех
    for s in stroki([T.STR, getattr(T, 'KUZOVA', []), getattr(T, 'RABOTY', []), T.ZAMENA, T.RUS]):
        for p in re.split(r'(?<=[.!?])\s+', s):
            if len(p) >= 38 and not any(o in p for o in obshchee):
                yield re.sub(r'[^а-яa-z ]', '', p.lower()).strip()


if __name__ == '__main__':
    gde = collections.defaultdict(set)
    for f in sorted(R.glob('teksty_*.py')) + sorted(R.glob('marka_*.py')):
        for p in predlozheniya(importlib.import_module(f.stem)):
            gde[p].add(f.stem.removeprefix('teksty_'))
    svoi = set(sys.argv[1:])
    dubli = {p: m for p, m in gde.items() if len(m) > 1 and (not svoi or svoi & m)}
    for p, m in sorted(dubli.items(), key=lambda x: -len(x[1])):
        print(len(m), ', '.join(sorted(m)[:6]), '|', p[:150])
    print('предложений', len(gde), '| повторов между моделями', len(dubli))
    sys.exit(bool(dubli))
