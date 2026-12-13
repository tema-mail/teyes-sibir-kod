#!/usr/bin/env python3
"""Сверка перед переездом: не теряем ли SEO старого сайта (Tilda) на сайте на коде (13.12.2026).

  python3 scripts/pereezd_sverka.py            # сбор (кэш в data/pereezd-sverka/cache.jsonl) + отчёт
  python3 scripts/pereezd_sverka.py --report   # только отчёт по кэшу

Адреса: карта переезда 31.10 (5 535, с трафиком и фразами) + все sitemap живой Tilda сейчас.
Для каждого адреса три снимка:
  old  – живой teyes-sibir.ru (Tilda), без перехода по 301;
  srv  – боевая сборка на сервере (teyes.168.113.179.49.nip.io): nginx, карта 301, файлы выкладки;
  copy – копия на GitHub Pages: текущий код, из него пойдёт пересборка боевой версии.
Сравнение: адрес (200 → 200 тот же; 301/404 с трафиком → 301 на живую страницу) и страница
(title, description, keywords, H1, canonical, robots, слова текста, поисковые фразы этой страницы).
Пишет urls.csv, stranicy.csv, svod.json в data/pereezd-sverka/.
"""
import csv, html, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/pereezd-sverka'
CACHE = OUT / 'cache.jsonl'
RAZ = Path.home() / 'Sites/seo-razbory'
KARTA = RAZ / 'teyes-sibir-migraciya-b384ad87/data/karta.csv'
MIGR = RAZ / 'teyes-sibir-ffb19a58/data/migration.csv'
BASES = {'old': 'https://teyes-sibir.ru', 'srv': 'https://teyes.168.113.179.49.nip.io',
         'copy': 'https://tema-mail.github.io/teyes-sibir-kod'}
WORKERS = {'old': 3, 'srv': 4, 'copy': 6}  # Tilda за ddos-guard – бережно
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)
FOLLOW = urllib.request.build_opener()  # копия на Pages: /путь → /путь/ (папка), это не редирект сайта


def get(url, tries=3, follow=False):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
            with (FOLLOW if follow else OPENER).open(req, timeout=40) as r:
                return r.status, norm(r.geturl()) if follow else '', r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            loc = e.headers.get('Location', '') or ''
            if e.code in (429, 502, 503, 504) and i < tries - 1:
                time.sleep(5 * (i + 1)); continue
            return e.code, loc, ''
        except Exception as e:  # сеть – повтор, потом ERR
            if i < tries - 1:
                time.sleep(3 * (i + 1)); continue
            return 0, f'ERR {type(e).__name__}', ''


def meta(s, name):
    m = re.search(r'<meta\s+[^>]*(?:name|property)=["\']%s["\'][^>]*>' % name, s, re.I)
    if not m:
        return ''
    c = re.search(r'content=["\']([^"\']*)["\']', m.group(0), re.I)
    return html.unescape(c.group(1)).strip() if c else ''


def clean(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def parse(s):
    t = re.search(r'<title[^>]*>(.*?)</title>', s, re.S | re.I)
    h1 = [clean(x) for x in re.findall(r'<h1[^>]*>(.*?)</h1>', s, re.S | re.I)]
    can = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*>', s, re.I)
    can = re.search(r'href=["\']([^"\']*)', can.group(0)).group(1) if can else ''
    body = re.sub(r'<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', s, flags=re.S | re.I)
    body = re.sub(r'<head[^>]*>.*?</head>', ' ', body, flags=re.S | re.I)
    words = sorted(set(re.findall(r'[а-яёa-z0-9]{3,}', clean(body).lower().replace('ё', 'е'))))
    return {'title': clean(t.group(1)) if t else '', 'desc': meta(s, 'description'), 'kw': meta(s, 'keywords'),
            'h1': ' | '.join(h1), 'canonical': can, 'robots': meta(s, 'robots'), 'words': words}


def snap(kind, path):
    code, loc, s = get(BASES[kind] + path, follow=kind == 'copy')
    if kind == 'copy' and loc == path:
        loc = ''
    d = {'kind': kind, 'path': path, 'code': code, 'loc': loc}
    if code == 200 and s:
        d.update(parse(s))
    return d


def norm(p):
    p = re.sub(r'^https?://[^/]+', '', p or '').split('#')[0]
    p = re.sub(r'^/teyes-sibir-kod', '', p)
    return (p.rstrip('/') or '/') if p else ''


def sitemap_paths():
    out, todo = set(), ['https://teyes-sibir.ru/sitemap.xml']
    _, _, robots = get('https://teyes-sibir.ru/robots.txt')
    todo += re.findall(r'(?im)^sitemap:\s*(\S+)', robots)
    seen = set()
    while todo:
        u = todo.pop()
        if u in seen:
            continue
        seen.add(u)
        _, _, x = get(u)
        for loc in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', x):
            if loc.endswith('.xml'):
                todo.append(loc)
            else:
                out.add(norm(loc))
    return out


def load_karta():
    rows = list(csv.DictReader(open(KARTA, encoding='utf-8-sig'), delimiter=';'))
    return {norm(r['Адрес Tilda']): r for r in rows}


def load_queries():
    q = {}
    for r in csv.DictReader(open(MIGR, encoding='utf-8-sig'), delimiter=';'):
        ph = []
        for col in ('Запросы Google (показы/позиция)', 'Фразы Яндекса (Метрика, частично)'):
            for x in (r.get(col) or '').split(';'):
                x = re.sub(r'\s*\(.*?\)\s*$', '', x).strip().lower()
                if x and len(x) > 2:
                    ph.append(x)
        q[norm(r['Адрес сейчас'])] = ph
    return q


def collect(paths):
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if CACHE.exists():
        for l in CACHE.open(encoding='utf-8'):
            d = json.loads(l); done.add((d['kind'], d['path']))
    with CACHE.open('a', encoding='utf-8') as f:
        for kind in ('srv', 'copy', 'old'):
            todo = [p for p in paths if (kind, p) not in done]
            print(f'{kind}: {len(todo)} адресов', flush=True)
            with ThreadPoolExecutor(WORKERS[kind]) as ex:
                for i, d in enumerate(ex.map(lambda p: snap(kind, p), todo), 1):
                    f.write(json.dumps(d, ensure_ascii=False) + '\n')
                    if i % 250 == 0:
                        f.flush(); print(f'  {kind} {i}/{len(todo)}', flush=True)


if __name__ == '__main__':
    karta = load_karta()
    if '--report' not in sys.argv:
        sm = sitemap_paths()
        print(f'карта {len(karta)}, sitemap Tilda {len(sm)}, новых в sitemap {len(sm - set(karta))}', flush=True)
        (OUT / 'sitemap_tilda.txt').parent.mkdir(parents=True, exist_ok=True)
        (OUT / 'sitemap_tilda.txt').write_text('\n'.join(sorted(sm)), encoding='utf-8')
        collect(sorted(set(karta) | sm))
    import pereezd_otchet
    pereezd_otchet.report(OUT, karta, load_queries())
