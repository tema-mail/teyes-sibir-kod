#!/usr/bin/env python3
"""python3 scripts/signalizacii/paket.py <slug>… – факты для писателя (версии, обход у StarLine и Pandora, наша статья)."""
import glob, json, os, pathlib, sys
import stranitsy, shablon
R = pathlib.Path(__file__).resolve().parents[2]
F = json.load(open(R / 'data/signalizacii/fakty.json'))
P = {x['slug']: x for x in stranitsy.marki() + stranitsy.modeli()}
OSOB = {'lada/vesta': 'alarm-lada-vesta', 'mazda/3-axela': 'alarm-mazda-3', 'audi/q5': 'autostart-audi-q5', 'subaru/impreza-xv': 'alarm-subaru-impreza',
        'chery/tiggo-4': 'alarm-chery-tiggo', 'chery/tiggo-7-pro': 'alarm-chery-tiggo', 'geely/monjaro': 'alarm-geely', 'geely/coolray': 'alarm-geely',
        'geely/atlas': 'alarm-geely', 'tenet/t4': 'alarm-tenet', 'tenet/t7': 'alarm-tenet', 'toyota': 'autostart-toyota', 'honda': 'autostart-honda',
        'nissan': 'nissan-immobilizer-autostart', 'bmw': 'autostart-bmw', 'bmw/x5': 'autostart-bmw', 'mercedes': 'autostart-mercedes',
        'geely': 'alarm-geely', 'tenet': 'alarm-tenet', 'chery': 'alarm-chery-tiggo'}
for s in sys.argv[1:]:
    x, f = P[s], F[s]
    a = OSOB.get(s) or 'alarm-' + s.replace('/', '-')
    st = glob.glob(os.path.expanduser(f'~/Documents/teyes-sibir-site/drafts/blog/*/{a}.md'))
    print(f'\n##### {s} | {x["en"]} | сигнализация на {x["ru"]} | статья: {st[0] if st else "нет, только факты ниже"}')
    if 'versii' in f:
        for r in shablon.ryad(f['versii']):
            print(f'{r["model"]}{" прав.руль" if r["prav"] else ""}{r["motor"]} {r["ot"]}–{r["do"]} | {r["zapusk"]} | StarLine: {r["starline"]} | Pandora: {r["pandora"]}')
        print('Поколения Pandora:', '; '.join(f'{p["pokolenie"]} {p["ot"]}–{p["do"]} {p["versiya"]}: {p["obhod"]}' for p in f['pandora']) or 'нет')
    else:
        print(f'StarLine: версий {f["vsego_starline"]}, обход есть у {f["s_obhodom_starline"]}; Pandora: {f["vsego_pandora"]}, обход у {f["s_obhodom_pandora"]}')
        ms = sorted(f['modeli'], key=lambda m: -m['versiy'])
        for m in ms[:45]:
            print(f'{m["model"]} {m["ot"]}–{m["do"]}{" есть прав.руль" if m["prav"] else ""} | StarLine: {m["starline"]} | Pandora: {m["pandora"]}')
        print('Свои страницы моделей:', ', '.join(y['en'] for y in stranitsy.modeli() if y['marka'] == s) or 'нет')
