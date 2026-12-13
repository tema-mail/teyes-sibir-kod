"""Отчёт сверки перед переездом (зовёт pereezd_sverka.py --report). 13.12.2026.

Эталон старого сайта – снимок Tilda в копии (Артём 13.12: «на Тильде с последнего съёма ничего не поменялось»).
Источники того, что сейчас есть в поиске:
  Вебмастер – адреса с показами и фразы (за 2 недели; у фразы – её страница), адреса в поиске (in-search);
  Search Console – пары страница × фраза за 16 месяцев; sitemap Tilda; карта переезда 31.10 (поиск за 12 мес).
1) Адрес: каждый из источников на сервере новой сборки – 200 тот же адрес, или 301 на страницу с 200.
2) Фраза: на странице нового сайта (куда адрес приводит после 301; содержимое – копия, т. е. текущий код)
   все слова фразы есть в title/H1/description/тексте. Если слов нет – была ли фраза на старой странице
   (снимок Tilda: копия для страниц Tilda, скачанная Tilda для страниц, переделанных на коде).
"""
import csv, json, re, urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pereezd_sverka as P

STEM = 5
DIST = P.ROOT / 'site/dist'
REDIR = (301, 302, 308)


def stems(text):
    return {w[:STEM] for w in re.findall(r'[а-яёa-z0-9]{3,}', (text or '').lower().replace('ё', 'е'))}


def page_stems(d):
    return stems(' '.join([d.get('title', ''), d.get('h1', ''), d.get('desc', '')] + d.get('words', [])))


def path_of(u):
    return P.norm(urllib.parse.unquote(u))


def num(x):
    try:
        return int(float(str(x).replace(' ', '').replace(',', '.') or 0))
    except ValueError:
        return 0


def junk_paths():
    s = (Path(__file__).parent / 'boevaya.py').read_text(encoding='utf-8')
    m = re.search(r'JUNK = \{(.*?)\n\}', s, re.S)
    return set(re.findall(r"'(/[^']*)':", m.group(1))) if m else set()


def report(out, karta, _queries=None):
    snaps = {}
    for l in (out / 'cache.jsonl').open(encoding='utf-8'):
        d = json.loads(l); snaps[(d['kind'], d['path'])] = d

    # --- источники
    wm = json.loads((out / 'yandex_wm.json').read_text(encoding='utf-8'))
    def tot(stat, f):
        return sum(s['value'] for s in stat if s['field'] == f)
    wm_url = {path_of(x['text_indicator']['value']): {'показы Я': tot(x['statistics'], 'IMPRESSIONS'),
                                                      'клики Я': tot(x['statistics'], 'CLICKS')} for x in wm['URL']}
    q = defaultdict(dict)  # путь → фраза → (источник, показы, клики)
    for x in wm['QUERY']:
        p = path_of(x['popular_complementary_indicator']['value'])
        q[p][x['text_indicator']['value'].lower()] = ('Яндекс 2 нед.', tot(x['statistics'], 'IMPRESSIONS'), tot(x['statistics'], 'CLICKS'))
    gsc = json.loads((out / 'gsc_page_query.json').read_text(encoding='utf-8'))
    gsc_url = Counter()
    for r in gsc['rows']:
        p = path_of(r['keys'][0]); gsc_url[p] += r['impressions']
        old = q[p].get(r['keys'][1].lower())
        if not old or old[1] < r['impressions']:
            q[p][r['keys'][1].lower()] = ('Google 16 мес.', r['impressions'], r['clicks'])
    insearch = {path_of(u) for u in json.loads((out / 'yandex_insearch.json').read_text(encoding='utf-8'))}
    sm = set((out / 'sitemap_tilda.txt').read_text(encoding='utf-8').split('\n')) - {''}
    src = {'карта 31.10': set(karta), 'sitemap Tilda': sm, 'в поиске Яндекса': insearch,
           'показы Яндекс': set(wm_url), 'показы Google': set(gsc_url)}
    allp = set().union(*src.values()) - {''}

    # --- доснять сервер и копию для новых адресов и целей 301 (Tilda не качаем)
    def ensure(kind, paths):
        need = [p for p in paths if p and (kind, p) not in snaps]
        with ThreadPoolExecutor(P.WORKERS[kind]) as ex, (out / 'cache.jsonl').open('a', encoding='utf-8') as f:
            for d in ex.map(lambda p: P.snap(kind, p), need):
                snaps[(kind, d['path'])] = d
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
    ensure('srv', allp)
    for _ in range(3):
        ensure('srv', {P.norm(d['loc']) for (k, _), d in list(snaps.items()) if k == 'srv' and d['code'] in REDIR})

    def final(p):
        hops = 0
        d = snaps[('srv', p)]
        while d.get('code') in REDIR and hops < 4:
            p = P.norm(d['loc']); hops += 1
            d = snaps.get(('srv', p)) or {'code': None}
        return d.get('code'), p, hops
    finals = {p: final(p) for p in allp}
    ensure('copy', {f[1] for f in finals.values() if f[0] == 200} | set(q))
    junk = junk_paths()

    # --- 1) адреса
    urls = []
    for p in sorted(allp):
        k = karta.get(p, {})
        s = snaps[('srv', p)]
        fc, fp, hops = finals[p]
        tilda = k.get('Код Tilda') or (str(snaps[('old', p)]['code']) if ('old', p) in snaps else '')
        traffic = wm_url.get(p, {}).get('показы Я', 0) + gsc_url.get(p, 0) + num(k.get('Поиск 12м'))
        if s['code'] == 200:
            v = 'ок'
        elif s['code'] in REDIR:
            if fc != 200:
                v = 'БИТЫЙ 301'
            elif hops > 1:
                v = 'ок, но цепочка 301'
            elif tilda == '200' and p not in junk and k.get('Действие', '').startswith('1:1'):
                v = 'ПОТЕРЯ: живая страница уводится 301'
            else:
                v = 'ок (301)'
        else:
            v = 'ПОТЕРЯ: 404' if (traffic or p in insearch) else 'ок (404 без поиска)'
        urls.append({'адрес': p, 'где есть': ', '.join(n for n, ss in src.items() if p in ss),
                     'Tilda': tilda, 'показы Я 2 нед.': int(wm_url.get(p, {}).get('показы Я', 0)),
                     'показы G 16 мес.': int(gsc_url.get(p, 0)), 'поиск 12м (Метрика)': num(k.get('Поиск 12м')),
                     'сервер': s['code'], '301 на': fp if fp != p else '', 'итог': fc, 'вердикт': v})

    def old_base(p, fp):
        k = karta.get(p, {})
        if k.get('Код Tilda') == '200' or snaps.get(('old', p), {}).get('code') == 200:
            return p
        o = snaps.get(('old', p), {})
        if o.get('code') in REDIR:
            return P.norm(o['loc'])
        return fp  # 301/404 Tilda: карта 31.10 «301 – как на Tilda» ведёт туда же

    # версии с живой Tilda – только для страниц, переделанных на коде, по которым есть фразы
    need_old = set()
    for p in q:
        fc, fp, _ = finals.get(p, (None, p, 0))
        b = old_base(p, fp)
        if (DIST / b.lstrip('/') / 'index.html').exists():
            need_old.add(b)
    ensure('old', need_old)

    # --- 2) фразы
    phr, page_rows = [], []
    for p, qs in q.items():
        fc, fp, _ = finals.get(p, (None, p, 0))
        new = snaps.get(('copy', fp), {})
        astro = (DIST / fp.lstrip('/') / 'index.html').exists()
        moved = fp != p
        b = old_base(p, fp)  # куда на Tilda приводит этот адрес (сам или его 301)
        if (DIST / b.lstrip('/') / 'index.html').exists():
            old = snaps.get(('old', b), {})  # страница переделана на коде – версия с живой Tilda
        else:
            old = snaps.get(('copy', b), {})  # страница Tilda = снимок в копии
        ns = page_stems(new) if new.get('code') == 200 else set()
        os_ = page_stems(old) if old.get('code') == 200 else None
        lost_here = 0
        for text, (who, imp, clk) in sorted(qs.items(), key=lambda x: -x[1][1]):
            st = stems(text)
            if not st:
                continue
            on_new = st <= ns
            on_old = None if os_ is None else st <= os_
            if on_new:
                v = 'есть'
            elif on_old:
                v = 'ПОТЕРЯНА (на старой была)'; lost_here += 1
            elif on_old is False:
                v = 'не было и на старой'
            else:
                v = 'нет на новой, старая не снята'
            phr.append({'страница': p, 'новая страница': fp if moved else '', 'код на коде': 'да' if astro else '',
                        'фраза': text, 'источник': who, 'показы': int(imp), 'клики': int(clk), 'вердикт': v,
                        'нет слов': ' '.join(sorted(st - ns))})
        if new.get('code') == 200 and (astro or moved):
            kw_o = {x.strip().lower() for x in old.get('kw', '').split(',') if x.strip()}
            kw_n = {x.strip().lower() for x in new.get('kw', '').split(',') if x.strip()}
            page_rows.append({'страница': p, 'на коде': fp, 'фраз': len(qs), 'потеряно фраз': lost_here,
                              'старая снята': os_ is not None, 'title Tilda': old.get('title', ''),
                              'title код': new.get('title', ''), 'H1 Tilda': old.get('h1', ''), 'H1 код': new.get('h1', ''),
                              'keywords было': len(kw_o), 'keywords стало': len(kw_n)})

    def w(name, rows):
        if rows:
            with (out / name).open('w', encoding='utf-8-sig', newline='') as f:
                wr = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=';'); wr.writeheader(); wr.writerows(rows)
    urls.sort(key=lambda r: (not r['вердикт'].startswith(('ПОТЕР', 'БИТ')), -(r['показы Я 2 нед.'] + r['показы G 16 мес.'] + r['поиск 12м (Метрика)'])))
    phr.sort(key=lambda r: (r['вердикт'] != 'ПОТЕРЯНА (на старой была)', r['вердикт'] != 'нет на новой, старая не снята', -r['показы']))
    w('urls.csv', urls); w('frazy.csv', phr); w('stranicy-na-kode.csv', page_rows)
    pv = Counter(r['вердикт'] for r in phr)
    imp = Counter()
    for r in phr:
        imp[r['вердикт']] += r['показы']
    svod = {'источники': {n: len(s) for n, s in src.items()}, 'адресов всего': len(allp),
            'адреса': Counter(r['вердикт'] for r in urls).most_common(),
            'потери адресов': [r for r in urls if r['вердикт'].startswith(('ПОТЕР', 'БИТ'))][:60],
            'фраз': len(phr), 'фразы': pv.most_common(), 'показы по вердиктам': imp.most_common(),
            'потерянные фразы топ-60': [r for r in phr if r['вердикт'].startswith('ПОТЕР')][:60],
            'не проверены топ-30': [r for r in phr if r['вердикт'].startswith('нет на новой, старая')][:30],
            'страницы на коде': len(page_rows),
            'keywords потеряны на страницах кода': sum(1 for r in page_rows if r['keywords было'] > r['keywords стало'])}
    (out / 'svod.json').write_text(json.dumps(svod, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in svod.items() if 'топ' not in k and k != 'потери адресов'}, ensure_ascii=False, indent=1, default=str))
    for r in svod['потери адресов'][:40]:
        print(r)
