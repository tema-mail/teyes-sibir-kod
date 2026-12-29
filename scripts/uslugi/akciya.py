#!/usr/bin/env python3
"""Срок акции на шумоизоляции и автозвуке: python3 scripts/uslugi/akciya.py   (повторный запуск безопасен)

Решение Артёма 29.12.2026: акция всегда до ближайшего 15-го числа. До 15 января включительно стоит «до 15 января»,
с 16 января – «до 15 февраля» и так далее. День считаем по Новосибирску (UTC+7), а не по часам посетителя.
В самой разметке даты нет: её дописывает скрипт. Раньше там лежало «до 15 сентября», и поисковик читал просроченную акцию.
"""
import pathlib, re

PUB = pathlib.Path(__file__).resolve().parents[2] / 'public/services'
STR = {   # страница: (элемент Tilda, начало фразы, конец фразы)
    'installing_sound_insulation': ('7939843821723042912698', 'При заказе полной шумоизоляции', 'утепление задней полки в&nbsp;подарок'),
    'installing_car_audio': ('7854624531723042912698', 'При заказе полного комплекта автоакустики', 'базовая шумоизоляция дверей в&nbsp;подарок'),
}
SKRIPT = '''<script data-tm="akciya">
(function () {
  var M = ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"];
  function srok(ms) {
    var d = new Date(ms + 7 * 3600 * 1000);
    return "15 " + M[(d.getUTCMonth() + (d.getUTCDate() > 15 ? 1 : 0)) % 12];
  }
  function stavim() {
    document.querySelectorAll("[data-akciya-do]").forEach(function (e) { e.textContent = " до " + srok(Date.now()); });
  }
  stavim();
  document.addEventListener("DOMContentLoaded", stavim);
})();
</script>'''


def pravka(s, el, nachalo, konec):
    s, a = re.subn(r"(<div class='tn-atom'\s*field='tn_text_1723042912698'>)" + nachalo + r'.*?подарок(?=</div>)',
                   lambda m: f'{m[1]}{nachalo}<span data-akciya-do></span> {konec}', s, flags=re.S)
    s, b = re.subn(r'<script(?: data-tm="akciya")?>\s*(?:function formatDate\(date\)|\(function \(\) \{\s*var M = \["января").*?</script>', lambda m: SKRIPT, s, flags=re.S)
    assert (a, b) == (1, 1) and el in s, f'ждали по одной замене, вышло: фраза {a}, скрипт {b}'
    return s


if __name__ == '__main__':
    for put, k in STR.items():
        f = PUB / put / 'index.html'
        s = f.read_bytes().decode('utf-8', 'surrogateescape')
        z = pravka(s, *k)
        if z != s:
            f.write_bytes(z.encode('utf-8', 'surrogateescape'))
        print(put, 'изменена' if z != s else 'без изменений')
