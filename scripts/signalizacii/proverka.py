#!/usr/bin/env python3
"""python3 scripts/signalizacii/proverka.py [slug…] – проверка текстов страниц: поля, длины, запреты, похожесть. Код 1 – есть ошибки."""
import json, pathlib, re, sys
import stranitsy
R = pathlib.Path(__file__).resolve().parents[2]
T = R / 'data/signalizacii/teksty'
P = {x['slug']: x for x in stranitsy.marki() + stranitsy.modeli()}
fn = lambda s: T / (s.replace('/', '--') + '.json')
ZAPRET = [r'—', r'!', r'\bCAN\b|\bLIN\b|SLAVE|слепок|can\.starline', r'100 ?%', r'точно (встан|подойд|запуст)', r'бесплатн', r'диагностик', r'не просто', r'над[её]жн\w+ защит',
          r'современн', r'в наше время', r'комфорт и безопасност', r'проверим на месте|приезжайте', r'мы (уже )?(ставили|устанавливали)', r'сервисн\w+ кнопк', r'S96|E96|A93|S67|Light', r'гаранти\w+ (дилера|завода) (сохран|оста)', r'ПРОВЕРИТЬ', r'<[a-z!/]']
DL = {'title': (45, 80), 'description': (115, 170), 'lead': (150, 340)}


def ves(d):
    return ' '.join([d['lead'], *d['vyvod'], *(x['h'] + '. ' + x['p'] for x in d['vazhno']), *(x['q'] + ' ' + x['a'] for x in d['faq'])])


def shingli(s, n=5):
    w = re.findall(r'[а-яёa-z0-9]+', s.lower())
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


def osh(s, d):
    o = []
    if set(d) != {'title', 'description', 'lead', 'vyvod', 'vazhno', 'faq'}:
        return [f'поля: {sorted(d)}']
    for k, (a, b) in DL.items():
        if not a <= len(d[k]) <= b:
            o.append(f'{k}: {len(d[k])} знаков, нужно {a}–{b}')
    if not d['title'].startswith('Сигнализация на ') or 'автозапуск' not in d['title']:
        o.append('title начинается с «Сигнализация на … с автозапуском»')
    if re.search('starline|pandora|старлайн|пандор', d['title'], re.I):
        o.append('марка сигнализации в title')
    if 'сигнализаци' not in d['lead'].lower():
        o.append('в lead нет слова «сигнализация»')
    if not 180 <= sum(map(len, d['vyvod'])) <= 560:
        o.append(f'vyvod: {sum(map(len, d["vyvod"]))} знаков, нужно 200–520')
    if not 3 <= len(d['vazhno']) <= 4 or not 4 <= len(d['faq']) <= 5:
        o.append('vazhno 3–4, faq 4–5')
    for x in d['vazhno']:
        if not 15 <= len(x['h']) <= 75 or not 110 <= len(x['p']) <= 360:
            o.append(f'vazhno «{x["h"][:40]}»: h {len(x["h"])}, p {len(x["p"])}')
    for x in d['faq']:
        if not 110 <= len(x['a']) <= 400 or not x['q'].endswith('?'):
            o.append(f'faq «{x["q"][:40]}»: ответ {len(x["a"])} знаков')
    v = ' '.join([d['title'], d['description'], ves(d)])
    for z in ZAPRET:
        m = re.search(z, v, re.I if z not in (r'\bCAN\b|\bLIN\b|SLAVE|слепок|can\.starline', r'S96|E96|A93|S67|Light', r'ПРОВЕРИТЬ') else 0)
        if m:
            o.append(f'запрет «{m.group(0)}»: …{v[max(0, m.start() - 30):m.end() + 30]}…')
    c = {int(x.replace('\u00a0', '').replace(' ', '')) for x in re.findall(r'(\d[\d \u00a0]*)₽', v)}
    if c - {15000, 12000, 27000, 18150, 20650, 25450, 30400}:
        o.append(f'чужая цена: {c}')
    if not {15000, 12000} <= c:
        o.append('в faq нет цен 15 000 и 12 000 ₽')
    return o


if __name__ == '__main__':
    est = {}
    for s in P:
        if fn(s).exists():
            est[s] = json.load(open(fn(s), encoding='utf-8'))
    nado = sys.argv[1:] or list(P)
    net = [s for s in nado if s not in est]
    sh = {s: shingli(ves(d)) for s, d in est.items() if 'faq' in d and 'vyvod' in d}
    plo = 0
    for s in nado:
        if s in net:
            continue
        o = osh(s, est[s])
        if s in sh:
            luchshe = max(((len(sh[s] & v) / max(1, len(sh[s])), k) for k, v in sh.items() if k != s), default=(0, ''))
            if luchshe[0] > 0.14:
                o.append(f'похоже на {luchshe[1]}: {luchshe[0]:.0%} общих фраз (можно до 14 %): ' + ' | '.join(sorted(sh[s] & sh[luchshe[1]])[:12]))
        if o:
            plo += 1
            print(f'✗ {s}\n   ' + '\n   '.join(o))
    print(f'проверено {len(nado) - len(net)}, с ошибками {plo}, нет текста {len(net)}' + (f': {net}' if net else ''))
    print('ОК' if not plo and not net else 'НЕ ОК')
    sys.exit(bool(plo or net))
