#!/usr/bin/env python3
"""Гарантия на оборудование Teyes – 3 года (Артём 30.12.2026: «да ставь 3 года везде»).

Правит уже собранные страницы в public/: срок на САМУ магнитолу Teyes. Срок на установку (1 год, 12 месяцев, «пожизненная
на работы») и всё про сигнализации StarLine и Pandora не трогает – там другой срок. Запускать можно повторно: второй раз правок 0.

  python3 scripts/garantiya_3_goda.py          посчитать, ничего не менять
  python3 scripts/garantiya_3_goda.py --pishi  записать
  python3 scripts/garantiya_3_goda.py --ostatok  что осталось со сроком 1–2 года рядом с «гарант» (для проверки руками)
Генераторы (scripts/magnitoly, scripts/raboty, scripts/uslugi) поправлены отдельно – новые страницы выходят уже со сроком.
"""
import collections, pathlib, re, sys

PUB = pathlib.Path(__file__).resolve().parents[1] / 'public'
S = r'(?:&nbsp;|\xa0|\s)+'
SROK = ' Гарантия на магнитолы Teyes – 3 года.'
# 1. Новые страницы (установка Teyes по маркам и моделям, работы мастеров): срок не был назван вовсе
DILER = [(re.compile(rf'(обслуживаем{S}по{S}гарантии\.)(?!{S}Гарантия{S}на{S}магнитолы)'), r'\1' + SROK),
         (re.compile(rf'<b>Гарантийное{S}обслуживание</b>{S}–{S}с{S}вопросом{S}по{S}магнитоле{S}приезжаете'), '<b>Гарантия 3 года</b> – на магнитолу Teyes; с вопросом приезжаете')]
# 2. Старые посадочные «Teyes на модель»: было 2 года на оборудование
DVA = [(re.compile(rf'(?<![\d,.])2({S}года{S}(?:(?:официальной{S})?гаранти[яи]{S})?на{S}оборудование)'), r'3\1'),
       (re.compile(rf'(?<![\d,.])2({S}года{S}(?:заводской{S}|официальной{S})?гаранти[яи])'), r'3\1'),
       (re.compile(rf'([Гг]аранти[яю]{S})2({S}года)'), r'\g<1>3\2'),
       (re.compile(rf'(Гарантия{S}на{S}оборудование{S}[—–-]{S})2({S}года)'), r'\g<1>3\2')]
# 3. Старые страницы работ: один год и на оборудование, и на установку
GOD = [(re.compile(rf'На{S}оборудование{S}и{S}выполненную{S}установку{S}(?:предоставляется|действует){S}гарантия{S}1{S}год'),
        'На оборудование Teyes действует гарантия 3 года, на выполненную установку – 1 год'),
       (re.compile(rf'На{S}оборудование{S}и{S}работы{S}действует{S}гарантия{S}1{S}год'), 'На оборудование Teyes действует гарантия 3 года, на работы – 1 год'),
       (re.compile(rf'Гарантия{S}на{S}оборудование{S}и{S}установку{S}—{S}1{S}год'), 'Гарантия на оборудование Teyes — 3 года, на установку — 1 год')]
SIGNAL = re.compile(r'starline|pandora|signal|сигнализац|автозапуск', re.I)
TEYES = re.compile(r'teyes|тиайс|магнитол|мультимед|\bcc[234]', re.I)
OST = re.compile(rf'(?:(?<![\d,.])[12]{S}(?:года?|лет)(?![а-яё])|(?:12|24){S}мес)', re.I)


def kto(rel, text):
    """teyes – страница про магнитолу Teyes; signal – про сигнализацию; smeshannye – на странице и Teyes, и сигнализация:
    «2 года на оборудование» там про оба, срок сигнализации Артём не называл – не трогаем; drugoe – ни то ни другое."""
    m = re.search(r'<title>([^<]*)', text)
    shapka = rel + ' ' + (m.group(1) if m else '')
    t, s = bool(TEYES.search(shapka)), bool(SIGNAL.search(shapka))
    return 'smeshannye' if t and s else 'signal' if s else 'teyes' if t else 'drugoe'


def main():
    rezhim = sys.argv[1] if len(sys.argv) > 1 else ''
    schet, propusk, ost = collections.Counter(), collections.defaultdict(list), collections.Counter()
    for f in sorted(PUB.rglob('*.html')):
        rel = str(f.relative_to(PUB))
        if rel.startswith(('store/', 'assets/', 'admin/')):
            continue
        text = f.read_text('utf-8', 'ignore')
        if 'арант' not in text:
            continue
        novyy, tip = text, kto(rel, text)
        for r, na in DILER:
            novyy, n = r.subn(na, novyy)
            schet['дилер: срок добавлен'] += n
        staryy_srok = any(r.search(text) for r, _ in DVA + GOD)
        if staryy_srok and tip != 'teyes':
            propusk[tip].append(rel)
        elif staryy_srok:
            for imya, pravila in (('старые посадочные: 2 года → 3', DVA), ('старые работы: 1 год → 3 года и 1 год', GOD)):
                for r, na in pravila:
                    novyy, n = r.subn(na, novyy)
                    schet[imya] += n
        if rezhim == '--ostatok' and tip == 'teyes':
            for m in re.finditer('арант', novyy):
                okno = novyy[max(0, m.start() - 70):m.end() + 70]
                for x in OST.finditer(okno):
                    ost[re.sub(r'\s+', ' ', okno[max(0, x.start() - 40):x.end() + 40])] += 1
        if novyy != text:
            schet['страниц'] += 1
            if rezhim == '--pishi':
                f.write_text(novyy, 'utf-8')
    for k, v in schet.items():
        print(f'{k}: {v}')
    for k, v in propusk.items():
        print(f'не тронуты ({k}): {len(v)} –', ', '.join(x.replace("/index.html", "") for x in v[:40]))
    for k, v in ost.most_common(40):
        print(v, '|', k)
    print('записано' if rezhim == '--pishi' else 'ничего не менял')


if __name__ == '__main__':
    main()
