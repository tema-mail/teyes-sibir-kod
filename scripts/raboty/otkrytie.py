#!/usr/bin/env python3
"""Автооткрытие готовых работ: 10 страниц в день из закрытых – в поиск (Артём 30.12.2026: «чтобы на сервере автоматом открывалось 10 в день»).

Живёт на claude-vps: ~/raboty-otkrytie (свой неполный клон), таймер raboty-otkrytie.timer. На маке не запускать: скрипт сбрасывает папку к origin/main.
  otkrytie.py --proba    собрать и проверить следующую десятку, никуда не отправлять
  otkrytie.py            то же, коммит в main (дальше boy.yml выкладывает сам) и проверка живых страниц
Очередь и список «не открывать» – data/raboty/ochered.json. Больше «po» за день не откроет, даже если запустить дважды.
Стоп-кран: "pauza": true в ochered.json. Любой отказ – сообщение Артёму ботом Евы, на сайт ничего не уходит.
"""
import datetime, json, pathlib, re, subprocess, sys, time, urllib.request

R = pathlib.Path(__file__).resolve().parents[2]
D, SITE, ZAKRYTO = R / 'data/raboty', 'https://teyes-sibir.ru', '<!--rabota-zakryta-->'
MOZHNO = re.compile(r'^(public/(work|works|services)/.+/index\.html|public/works/index\.html|public/assets/raboty/.+\.webp|data/raboty/(ceny|opublikovano|zakryto|otzyvy)\.json|data/raboty/signalizacii/.+)$')
PROBA = '--proba' in sys.argv


def sh(*a, **k):
    r = subprocess.run(a, cwd=R, capture_output=True, text=True, **k)
    if r.returncode:
        raise RuntimeError(f'{" ".join(a)[:80]}: {(r.stderr or r.stdout).strip()[-400:]}')
    return r.stdout


def soobshchit(t):
    print(t)
    if not PROBA:
        subprocess.run([sys.executable, str(pathlib.Path.home() / 'bin/eva-send.py'), t], timeout=60)


def chitat(imya):
    return json.loads((D / imya).read_text('utf-8'))


def otkryt():
    """Собирает следующую партию в рабочей папке. Возвращает [(номер, адрес)] – пусто, если открывать нечего."""
    sh('git', 'fetch', '-q', '--depth', '1', 'origin', 'main')
    sh('git', 'reset', '-q', '--hard', 'origin/main')
    sh('git', 'clean', '-fdq', 'public', 'data')
    o, opubl, zakryto = chitat('ochered.json'), chitat('opublikovano.json'), chitat('zakryto.json')
    if o.get('pauza'):
        print('пауза в ochered.json'); return []
    segodnya = datetime.date.today().isoformat()
    est = sum(v == segodnya for v in opubl.values())
    zhdut = [i for i in o['ochered'] if str(i) in zakryto and str(i) not in opubl and str(i) not in o['ne_otkryvat']]
    idy = zhdut[:max(0, o['po'] - est)]
    print(f'сегодня уже открыто {est}, в очереди {len(zhdut)}, беру {idy}')
    if not idy:
        return []
    py = sys.executable
    sh(py, 'scripts/raboty/sborka.py', '--ceny')
    sh(py, 'scripts/raboty/sborka.py', '--boy', *map(str, idy))
    sh(py, 'scripts/raboty/svyazi.py')
    stranicy = [(i, f'/work/{k["marka_slug"]}/{k["slug"]}') for i in idy for k in [chitat(f'keys/{i}.json')]]
    proverit(stranicy, opubl, zakryto)
    return stranicy


def proverit(stranicy, opubl, zakryto):
    idy = {str(i) for i, _ in stranicy}
    assert set(chitat('opublikovano.json')) == set(opubl) | idy, 'список открытых изменился не на эту партию'
    assert set(chitat('zakryto.json')) == set(zakryto) - idy, 'список закрытых изменился не на эту партию'
    izm = [x[3:].strip('"') for x in sh('git', 'status', '--porcelain', '-uall').splitlines()]
    chuzhie = [x for x in izm if not MOZHNO.match(x)]
    assert not chuzhie, f'сборка тронула лишнее: {chuzhie[:5]}'
    assert not [x for x in sh('git', 'status', '--porcelain').splitlines() if x[:2].strip() == 'D'], 'сборка удалила файлы'
    works = (R / 'public/works/index.html').read_text('utf-8')
    for i, put in stranicy:
        s = (R / 'public' / put.strip('/') / 'index.html').read_text('utf-8')
        assert ZAKRYTO not in s and len(re.findall('<h1', s)) == 1 and re.search(r'<title>[^<]{30,}', s), f'№{i}: метка, h1 или title'
        foto = set(re.findall(rf'/assets/raboty/{i}/([\w-]+\.webp)', s))
        assert foto and all((R / f'public/assets/raboty/{i}/{x}').is_file() for x in foto), f'№{i}: нет фото'
        assert put in works, f'№{i}: нет карточки в /works'


def zhivaya(put):
    try:
        with urllib.request.urlopen(urllib.request.Request(SITE + put, headers={'User-Agent': 'Mozilla/5.0 raboty-otkrytie'}), timeout=30) as r:
            s = r.read().decode('utf-8', 'replace')
            return r.status == 200 and not re.search(r'<meta[^>]+noindex', s) and 'noindex' not in (r.headers.get('X-Robots-Tag') or '')
    except OSError:
        return False


def main():
    for popytka in range(3):   # пока собирали, в main мог прийти чужой коммит – собираем заново на свежем
        stranicy = otkryt()
        if not stranicy:
            return
        if PROBA:
            print(sh('git', 'diff', '--shortstat')); print(*[SITE + p for _, p in stranicy], sep='\n'); print('проба: ничего не отправлено'); return
        sh('git', 'add', 'public', 'data/raboty')
        sh('git', 'commit', '-q', '-m', f'Работы: открыты {len(stranicy)} страниц по очереди, автоматически – №{", ".join(str(i) for i, _ in stranicy)}')
        if not subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=R).returncode:
            break
        time.sleep(30)
    else:
        raise RuntimeError('main трижды ушёл вперёд, отправить не вышло')
    zhdem, konec = [p for _, p in stranicy], time.time() + 2400
    while zhdem and time.time() < konec:
        time.sleep(60)
        zhdem = [p for p in zhdem if not zhivaya(p)]
    if zhdem:
        raise RuntimeError(f'коммит ушёл, но за 40 минут не открылись {len(zhdem)}: {", ".join(zhdem[:3])}')
    o, z = chitat('ochered.json'), chitat('zakryto.json')
    ost = len([i for i in o['ochered'] if str(i) in z])
    print('живые:', *[SITE + p for _, p in stranicy], sep='\n'); print('осталось в очереди', ost)
    if not ost:
        soobshchit(f'TEYES: очередь работ открыта вся. Закрытыми остались {len(z)} – ждут ответов мастера, список в data/raboty/ochered.json.')


if __name__ == '__main__':
    if R.name != 'raboty-otkrytie':
        sys.exit('только в клоне ~/raboty-otkrytie на claude-vps: скрипт сбрасывает папку к origin/main')
    try:
        main()
    except Exception as x:
        soobshchit(f'⚠ TEYES, автооткрытие работ: {type(x).__name__}: {str(x)[:500]}. Чинит чат проекта teyes-sibir-kod.')
        sys.exit(3)   # 3 – уже сообщил сам; служба otkaz шлёт, только если процесс убит (память, время)
