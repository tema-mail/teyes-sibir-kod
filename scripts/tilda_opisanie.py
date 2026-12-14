#!/usr/bin/env python3
"""Тексты вкладок карточек Tilda (кроме «Доставка» и «Характеристики») → site/src/data/tilda-opisanie.json.

  SSL_CERT_FILE=/etc/ssl/cert.pem python3 scripts/tilda_opisanie.py

Зачем: магазин на коде собран из API Tilda, а вкладки карточки («Описание», «Как работают доводчики?») API не отдаёт –
Tilda вставляет их в HTML страницы. Сверка перед переездом 13.12.2026: на коде их не было, вместе с ними терялись фразы
поиска. Решение Артёма 13.12: «Описание» вернуть на все карточки, «Доставку» – нет. «Характеристики» уже перенесены.
Только чтение Tilda (3 запроса за раз). Повторный запуск докачивает то, чего нет в файле.
Формат: { "<номер товара>": [ ["Описание", "<html>"], ... ] }; html – только p, strong, em, h3, ul, ol, li, br без атрибутов.
"""
import html, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / 'site/src/data/products.json'
OUT = ROOT / 'site/src/data/tilda-opisanie.json'
SITE = 'https://teyes-sibir.ru'
SKIP = {'доставка', 'характеристики', 'таблица сравнения'}
ALLOWED = 'p|strong|em|h3|ul|ol|li|br'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36'
TAB = re.compile(r'<div class="t-store__tabs__item"[^>]*>.*?t-store__tabs__item-title[^>]*>(.*?)</h2>.*?'
                 r'<div class="t-store__tabs__content[^"]*"[^>]*>(.*?)</div>\s*</div>', re.S)


def clean(s):
    s = re.sub(r'<(b)(\s[^>]*)?>', '<strong>', s, flags=re.I).replace('</b>', '</strong>')
    s = re.sub(r'<(/?)(%s)\b[^>]*?/?>' % ALLOWED, lambda m: f'\x00{m.group(1)}{m.group(2).lower()}\x01', s, flags=re.I)
    s = re.sub(r'<[^>]+>', ' ', s)  # прочие теги (span, a, div) – убрать, текст оставить
    s = html.escape(html.unescape(s), quote=False).replace('\x00', '<').replace('\x01', '>')
    s = re.sub(r'<br>(\s*<br>)+', '<br><br>', re.sub(r'[ \t ]+', ' ', s))
    return s.strip()


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip().lower()


def get(path):
    for i in range(3):
        try:
            req = urllib.request.Request(SITE + path, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ''
            time.sleep(5 * (i + 1))
        except Exception:
            time.sleep(3 * (i + 1))
    return None


def tabs(p):
    s = get(p['path'])
    if s is None:
        return p['id'], None
    own = plain(p.get('text'))
    out = []
    for t, body in TAB.findall(s):
        title = plain(t)
        b = clean(body)
        if title in SKIP or len(plain(b)) < 40 or (own and plain(b) == own):
            continue
        out.append([html.unescape(re.sub(r'<[^>]+>', '', t)).strip(), b])
    return p['id'], out


if __name__ == '__main__':
    ps = json.loads(PRODUCTS.read_text(encoding='utf-8'))
    have = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    done = set(json.loads((OUT.with_suffix('.done.json')).read_text()) if OUT.with_suffix('.done.json').exists() else [])
    todo = [p for p in ps if re.fullmatch(r'\d{9,15}', str(p['id'])) and p['id'] not in done]
    print(f'товаров {len(ps)}, с Tilda к обходу {len(todo)}', flush=True)
    fail = 0
    with ThreadPoolExecutor(3) as ex:
        for i, (pid, t) in enumerate(ex.map(tabs, todo), 1):
            if t is None:
                fail += 1
                continue
            done.add(pid)
            if t:
                have[pid] = t
            if i % 200 == 0 or i == len(todo):
                OUT.write_text(json.dumps(have, ensure_ascii=False, indent=0), encoding='utf-8')
                OUT.with_suffix('.done.json').write_text(json.dumps(sorted(done)))
                print(f'  {i}/{len(todo)}, с текстом {len(have)}, сбоев {fail}', flush=True)
    OUT.write_text(json.dumps(have, ensure_ascii=False, indent=0), encoding='utf-8')
    OUT.with_suffix('.done.json').write_text(json.dumps(sorted(done)))
    print(f'готово: с текстом вкладок {len(have)}, сбоев {fail}', flush=True)
    sys.exit(1 if fail else 0)
