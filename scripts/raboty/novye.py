#!/usr/bin/env python3
"""Готовые фото новой работы → out/<номер>/keys.json, который читает sborka.py: python3 scripts/raboty/novye.py НОМЕР < подписи.json
подписи.json: {"имя-кадра-без-webp": "что на кадре (alt)", …}; первый кадр – главный. Кадры берутся из out/<номер>/foto/ после foto.py webp.
python3 scripts/raboty/novye.py obrez НОМЕР кадр новое-имя x1,y1,x2,y2 – крупный план из готового кадра (координаты готового webp), когда фотографий мало."""
import json, pathlib, sys
from PIL import Image

KEYSY = pathlib.Path('~/Sites/teyes-keysy').expanduser()
if sys.argv[1] == 'obrez':
    _, _, i, iz, novoe, r = sys.argv
    p, r = KEYSY / f'out/{int(i)}', [int(x) for x in r.split(',')]
    assert min(r[2] - r[0], r[3] - r[1]) >= 420, 'кусок мельче 420 px будет мутным'
    zap = json.loads((p / 'foto.json').read_text('utf-8'))
    with Image.open(p / f'foto/{iz}.webp') as im:
        k = im.crop(r)
        k.save(p / f'foto/{novoe}.webp', 'WEBP', quality=84, method=6)
    zap[novoe + '.webp'] = zap[iz + '.webp'] | dict(obrez=[iz, r], w=k.width, h=k.height)
    (p / 'foto.json').write_text(json.dumps(zap, ensure_ascii=False, indent=1), 'utf-8')
    sys.exit(print('крупный план', novoe, k.size))
i, alt = int(sys.argv[1]), json.load(sys.stdin)
p = KEYSY / f'out/{i}'
foto = {f[:-5]: x for f, x in json.loads((p / 'foto.json').read_text('utf-8')).items()}
nom = json.loads((p / 'nomera.json').read_text('utf-8'))
z = next(x for x in json.loads((KEYSY / 'data/reestr.json').read_text('utf-8'))['raboty'] if x['id'] == i)
assert set(alt) <= set(foto), ('нет готового фото', set(alt) - set(foto))
for n in alt:   # номер, в котором детектор уверен, должен быть закрыт или прямо назван «не номером»
    x = foto[n]
    assert x['nomer'] != 'net' or x['ne_nomer'] or not any(y['uverennost'] >= .5 for y in nom.get(x['iz'], [])), (n, 'детектор видит номер, а он не закрыт', nom[x['iz']])
kj = p / 'keys.json'
assert not kj.exists() or json.loads(kj.read_text('utf-8')).get('sobral') == 'novye.py', 'keys.json старой работы не трогать'
g = next(iter(alt))
kj.write_text(json.dumps(dict(id=i, sobral='novye.py', slug=z['slug'], marka_slug=z['marka_slug'], marka=z['marka'], model=z['model'], god=z['god'], hero=dict(foto=g + '.webp', alt=alt[g]),
                              foto=dict(kadry=[dict(file=n + '.webp', alt=a, podpis='') for n, a in alt.items()])), ensure_ascii=False, indent=1) + '\n', 'utf-8')
print(i, z['adres'], len(alt), 'кадров')
