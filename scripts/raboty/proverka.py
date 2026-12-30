#!/usr/bin/env python3
"""Проверка собранных страниц работ: python3 scripts/raboty/proverka.py ПАПКА. Цены – как в магазине сейчас, ссылки живые, тексты без повторов и выдумок сборщика."""
import html, itertools, json, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
import sborka as Z
from sborka import SITE, R, snyat

papka = pathlib.Path(sys.argv[1])
ceny = json.loads((Z.D / 'ceny.json').read_text('utf-8'))
err, vne, teksty, provereno = [], set(), {}, []
chist = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<(style|script)\b.*?</\1>|<[^>]+>', ' ', t, flags=re.S))).strip()
for i, T in Z.RABOTY.items():
    svoj = ' '.join([T['lead'], T['zadacha'][1]] + [y for x in T['shagi'] for y in x[:2]] + [y for b in ('poyav', 'vazhno') for x in (T[b][1] if b == 'vazhno' else T[b]) for y in x] + [y for x in T['faq'] for y in x])
    w = re.findall(r'\w+', svoj.lower())
    teksty[i] = {tuple(w[k:k + 4]) for k in range(len(w) - 3)}
    f = papka / str(i) / 'index.html'
    if not f.exists():   # черновик собран не для всех работ: похожесть считаем со всеми, страницы – только собранные
        continue
    provereno.append(i)
    s = f.read_text('utf-8')
    t = re.sub(r'<div id="rec780934750".*?(?=<div class="tm")', '', s[s.index('<!--tm-->'):s.index('<!--/tm-->')], flags=re.S)
    txt = chist(t)
    svoi = chist(re.sub(r'<q>.*?</q>', ' ', t, flags=re.S))   # отзывы – слова владельцев, их не правим
    err += [f'{i}: в тексте «{m}»' for m in re.findall(r'—|\bкейс\w*|\{\w+\}|\bNone\b|уникальн\w*|идеальн\w*|балалайк\w*|[\u4e00-\u9fff]|\b4 500 ₽ за магнитол', svoi)]
    if not 45 <= len(T['title']) <= 70 or not 120 <= len(T['desc']) <= 160 or re.match('Магнитола', T['title']):
        err.append(f'{i}: title {len(T["title"])}, desc {len(T["desc"])}')
    if len(re.findall('<h1', t)) != 1 or 'noindex' not in s or 'metrika/tag.js' in s or "form-action 'none'" not in s:
        err.append(f'{i}: h1, noindex, счётчик или замок форм')
    if not 4 <= t.count('href="#popup:tmcena"') <= 5 or s.count('data-tooltip-hook="#popup:tmcena"') != 1 or 'tmskidka' in s:
        err.append(f'{i}: призывы или окно заявки')
    if f'Работа №{i}: ' not in s:
        err.append(f'{i}: в заявке нет номера работы')
    if len(re.findall('<q>', t)) != 3:
        err.append(f'{i}: отзывов не три')
    for b in ('rb-korotko', 'rb-zadacha', 'rb-shagi', 'rb-poyav', 'rb-master', 'rb-cena', 'rb-vazhno', 'rb-otzyvy', 'rb-kompaniya', 'rb-svyaz', 'rb-drugie'):
        if t.count(f'id="{b}"') != 1:
            err.append(f'{i}: нет блока {b}')
    if 'class="rb-kto"' not in t or f'datetime="{T["data"]}"' not in t:
        err.append(f'{i}: наверху нет, когда и кто делал')
    # камеры под зеркалами – всегда 360 и главная услуга; услуга стоит в title, H1, первом абзаце и ключах
    slovo = {'360': r'360|кругов', 'zvuk': r'автозвук', 'park': r'камер.*парктроник|парктроник', 'datchiki': r'парктроник', 'gu': r'Teyes', 'mag': r'Teyes', 'andr': r'андроид|android', 'oem360': r'360|кругов', 'sign': r'сигнализац', 'shum': r'шумоизоляц', 'reg': r'регистратор', 'videoreg': r'регистратор', 'kam': r'камер', 'rus': r'русифик', 'knopki': r'кнопк', 'mik': r'микрофон'}[T['gl']]
    if any('mirror' in x[2] and not re.search('dashcam|behind-mirror', x[2]) for x in T['shagi']) and T['gl'] not in ('360', 'oem360') and 'odna_kamera' not in T:   # odna_kamera – в записи мастера прямо одна боковая камера
        err.append(f'{i}: камеры под зеркалами, а главная услуга не 360')
    err += [f'{i}: услуги нет в {n}' for n in ('title', 'h1', 'lead', 'klyuchi') if not re.search(slovo, T[n] if n != 'lead' or T['gl'] not in ('gu', 'mag') else T[n] + 'Teyes', re.I | re.S)]
    err += [f'{i}: нет Новосибирска в {n}' for n in ('title', 'desc', 'lead') if 'Новосибирск' not in T['title'] + T['desc'] and n != 'lead' or n == 'lead' and 'Новосибирск' not in T['lead']]
    q0 = html.unescape(re.sub('<[^>]+>', '', T['faq'][0][1]))
    if not ('Teyes Sibir' in q0 and 'Сухарн' in q0 and '{0}' in q0 and 230 <= len(q0) <= 360) or len(T['faq']) < 5 or len(T['poyav']) != 6:
        err.append(f'{i}: вопрос «где и сколько», число вопросов или «что появилось»')
    alt = re.findall(r'<img [^>]*alt="([^"]*)"', t[:t.index('id="rb-dg"')])
    if '' in alt:
        err.append(f'{i}: фото без описания')
    for h in re.findall(r'(?:href|src)="([^"]+)"', t):
        h = html.unescape(h)
        if h.startswith(SITE):
            vne.add(h)
        elif not re.match(r'https?:|tel:|data:|#popup', h):
            p, _, a = h.partition('#')
            q = (f.parent / p).resolve() if p else f.parent
            q = q / 'index.html' if q.is_dir() else q
            if not q.exists() or a and f'id="{a}"' not in q.read_text('utf-8', 'ignore'):
                err.append(f'{i}: битая ссылка {h}')
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)[1])['@graph']
    po = {x['@type']: x for x in reversed(ld)}
    if not {'WebPage', 'Article', 'AutoRepair', 'Service', 'BreadcrumbList', 'FAQPage'} <= set(po):
        err.append(f'{i}: разметка неполная {set(po)}')
    for x in po['FAQPage']['mainEntity']:
        if chist(x['acceptedAnswer']['text']) not in txt.replace('\u00a0', ' ') and re.sub(r'\s+', ' ', x['acceptedAnswer']['text'].replace('\u00a0', ' ')) not in txt:
            err.append(f'{i}: ответ в разметке не как на странице: {x["name"]}')
    if sum(x['@type'] == 'Service' for x in ld) != 1 + len(T['dop']) or not all(x.get('serviceType') for x in ld if x['@type'] == 'Service'):
        err.append(f'{i}: услуги в разметке не разделены')
    kadry = json.loads((Z.KEYS / str(i) / 'keys.json').read_text('utf-8'))['foto']['kadry']
    if len(po['Article']['image']) < min(5, len(kadry)):
        err.append(f'{i}: в разметке мало фото')
    if t.count('<i>Иллюстрация</i>') < sum(f'/{x["file"]}"' in t for x in kadry if x.get('illyustraciya')) or any(x.get('illyustraciya') and x['file'].startswith(T['geroy'] + '.') for x in kadry):
        err.append(f'{i}: рисунок без подписи «Иллюстрация» или стоит первым кадром')
    n = svoj.lower().count(T['polno'].lower())
    print(i, 'слов своих', len(w), 'полное имя', n, 'title', len(T['title']), 'desc', len(T['desc']))
    if n > 3:
        err.append(f'{i}: полное имя машины {n} раз')
for a, b in itertools.combinations(teksty, 2):
    if a not in provereno and b not in provereno:
        continue
    d = len(teksty[a] & teksty[b]) / min(len(teksty[a]), len(teksty[b]))
    if d > .15:
        err.append(f'{a} и {b}: похожи на {d:.0%}')
print('похожесть самая большая', max((round(len(teksty[a] & teksty[b]) / min(len(teksty[a]), len(teksty[b])), 3), a, b) for a, b in itertools.combinations(teksty, 2)))
kod = lambda u: (u, snyat.subprocess.run(['curl', '-s', '-o', '/dev/null', '-m', '20', '-w', '%{http_code} %{redirect_url}', u], capture_output=True, text=True).stdout.strip())
with ThreadPoolExecutor(10) as p:
    zh = p.map(lambda u: (u, snyat.kartochka(SITE + u)['cena']), ceny)
    ot = p.map(kod, sorted({u.split('#')[0] for u in vne}))
    err += [f'цена {u}: у нас {ceny[u]["cena"]}, в магазине {c}' for u, c in zh if c != ceny[u]['cena']]
    slesh = lambda u, k: k[:3] in ('301', '308') and k[4:].rstrip('/') == u.rstrip('/')
    err += [f'{k} {u}' for u, k in ot if k[:3] != '200' and not slesh(u, k)]
print(f'страниц {len(provereno)}, ссылок на сайт {len(vne)}, цен сверено {len(ceny)}, ошибок {len(err)}')
print('\n'.join(err))
sys.exit(bool(err))
