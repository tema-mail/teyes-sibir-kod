#!/usr/bin/env python3
"""Страницы работ мастеров /work/<марка>/<работа>: вид – как у страниц магнитол (Артём 28.12.2026), тексты – teksty.py.

python3 scripts/raboty/sborka.py --ceny               снять цены комплектов из магазина → data/raboty/ceny.json (--ceny-novye – только которых ещё нет)
python3 scripts/raboty/sborka.py --chernovik ПАПКА [номера]   для просмотра: noindex, без счётчика, заявки не уходят
python3 scripts/raboty/sborka.py --zakryto 274 …      в public/, но закрыта от поиска: метка ZAKRYTO, нет в карте сайта и разделах; список – data/raboty/zakryto.json
python3 scripts/raboty/sborka.py --boy 366 337 …      в public/ и в поиск – только после «да» Артёма; закрытую открывает этот же вызов, потом svyazi.py
Партии текстов – teksty_*.py; PARTIYA=2a – взять из них только teksty_2a.py (пишут несколько человек сразу).
Адрес и фото – из ~/Sites/teyes-keysy/out/<номер> (номера машин там уже закрыты); этой папки нет (claude-vps, otkrytie.py) –
из data/raboty/keys/<номер>.json и public/assets/raboty/<номер>: копии кладёт сюда --zakryto и --boy на маке. Отзывы страницы закреплены в data/raboty/otzyvy.json.
"""
import collections, datetime, html, importlib, json, os, pathlib, re, shutil, subprocess, sys
from PIL import Image

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / x) for x in ('scripts/raboty', 'scripts/magnitoly', 'scripts/signalizacii', 'scripts')]
import aeo
import bloki as BL
import otzyvy as OZ
import shablon as S
import snyat
import sobrat as MS
import vid as V
from boevaya import ZAKRYTO
from teksty import R as RABOTY, SLOVA, USLUGI

for f in sorted((R / 'scripts/raboty').glob(f'teksty_{os.environ.get("PARTIYA", "*")}.py')):
    novye = importlib.import_module(f.stem).R
    assert not set(novye) & set(RABOTY), (f.name, set(novye) & set(RABOTY))
    RABOTY.update(novye)

B, SITE, NB, e, tip, rub = S.B, S.SITE, S.NB, html.escape, S.tip, S.rub
KEYS = pathlib.Path('~/Sites/teyes-keysy/out').expanduser()
D = R / 'data/raboty'
FOTO = '/assets/raboty/'
MASTER = 'alexey-master-priemshchik-teyes-sibir'   # общий кадр: data/raboty/kartinki → /assets/raboty/obshchee/
MARKI = {'toyota': 'Toyota', 'kia': 'Kia', 'suzuki': 'Suzuki', 'nissan': 'Nissan', 'subaru': 'Subaru', 'honda': 'Honda', 'hyundai': 'Hyundai', 'infiniti': 'Infiniti', 'lada': 'Lada',
         'mazda': 'Mazda', 'skoda': 'Skoda', 'bmw': 'BMW', 'volkswagen': 'Volkswagen', 'renault': 'Renault', 'uaz': 'UAZ', 'daihatsu': 'Daihatsu',
         'geely': 'Geely', 'audi': 'Audi', 'landrover': 'Land Rover', 'peugeot': 'Peugeot', 'lexus': 'Lexus', 'mitsubishi': 'Mitsubishi', 'mercedes': 'Mercedes-Benz', 'porsche': 'Porsche', 'jeep': 'Jeep',
         'volvo': 'Volvo', 'chevrolet': 'Chevrolet', 'gaz': 'ГАЗ', 'zeekr': 'Zeekr', 'changan': 'Changan', 'ford': 'Ford'}
RAZDEL = {'landrover': 'land_rover'}   # раздел /works/<…>, где адрес не совпадает с маркой в адресе работы
MES = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split()
CSS = """
.tm a.rb-f{display:block;position:relative;cursor:zoom-in}.tm a.rb-f::after{content:"";position:absolute;right:10px;top:10px;width:34px;height:34px;border-radius:50%;background:rgba(2,5,12,.66) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='2'%3E%3Cpath d='M14 5h5v5M10 19H5v-5M19 5l-6 6M5 19l6-6'/%3E%3C/svg%3E") center/18px no-repeat}
.tm-ff a.rb-f,.tm-ff a.rb-f img{height:100%}#rb-drugie .tm-ff{overflow:hidden}#rb-drugie figure{position:absolute;inset:0}#rb-drugie .tm-ff{position:relative}
.rb-sh{display:grid;gap:14px;margin-top:28px;counter-reset:r}.rb-sh>li{display:flex;flex-direction:column;overflow:hidden;counter-increment:r}
.rb-sh img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}.rb-sh div{padding:20px 22px 24px}.rb-sh h3{display:flex;gap:10px}.rb-sh h3::before{content:counter(r) ".";color:#10eab0}.rb-sh p{margin-top:8px;color:var(--t)}
.rb-g{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:14px}.rb-g img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px}.rb-g:has(>:only-child){grid-template-columns:1fr}.rb-g>:only-child img{aspect-ratio:16/9}
#rb-zadacha .tm-ff{min-height:230px}#rb-zadacha a.rb-f{position:absolute;inset:0}.rb-sh .rb-p a.rb-f{height:100%;min-height:240px}.rb-sh .rb-p img{position:absolute;inset:0;height:100%;aspect-ratio:auto}
.rb-c .c b{font-size:18px}.rb-n{display:grid;gap:4px 22px;margin-top:20px;padding:20px 22px}.rb-n p{color:var(--t)}.rb-n b{color:#fff}
.tm-dg.rb-dg{width:100vw;max-width:100vw;height:100dvh;max-height:none;margin:0;border-radius:0;background:rgba(2,5,12,.94);color:#fff;overflow:hidden}.rb-dg[open]{display:grid;place-items:center}
.rb-dg figure{display:grid;justify-items:center;gap:12px;margin:0}.tm-dg.rb-dg img{width:auto;height:auto;max-width:96vw;max-height:82dvh;border-radius:8px}.rb-dg figcaption{max-width:90vw;padding:0 12px;text-align:center;font:400 15px/1.4 TildaSans,Arial,sans-serif;color:#fff}
.tm-dg.rb-dg button{position:fixed;float:none;margin:0;padding:0;box-sizing:border-box;width:48px;height:48px;border:1px solid rgba(255,255,255,.34)}.rb-dg .rb-x{top:14px;right:14px}.tm-dg.rb-dg .rb-l,.tm-dg.rb-dg .rb-r{top:calc(50% - 24px)}.rb-dg .rb-l{left:10px}.rb-dg .rb-r{right:10px}
.rb-kto{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0 0 14px!important;font-size:15px;line-height:1.4;color:var(--m)}.rb-kto b{font-weight:600;color:#fff}.rb-kto a{text-decoration:underline;text-decoration-color:#10b9a0;text-underline-offset:4px;color:#fff}
.rb-pl{display:grid;gap:12px;margin-top:28px}.rb-pl li{position:relative;padding:20px 22px 20px 58px}.rb-pl li::before{content:"";position:absolute;left:22px;top:26px;width:18px;height:10px;border:solid #10eab0;border-width:0 0 3px 3px;transform:rotate(-45deg)}.rb-pl p{margin-top:6px;color:var(--t)}
.rb-ml>img{object-position:30% 20%}.rb-ml .tm-bb{margin-top:24px}.rb-ml h2{margin-top:6px}.rb-ml small{font-size:15px;color:var(--m)}
.rb-c tr.rb-v{background:rgba(16,234,176,.08)}.rb-c tr.rb-v th,.rb-c tr.rb-v td{background:none;color:#fff}.rb-o p.rb-op{max-width:860px;margin-top:14px;color:var(--t)}
#rb-kompaniya .tm-ph img[src*=sertifikat]{object-position:50% 0}.rb-sv{display:grid;gap:18px;margin-top:60px;padding:26px 22px}.rb-sv p{margin-top:8px;color:var(--t)}.rb-sv .tm-bb{margin-top:0}
.rb-f i{position:absolute;left:10px;top:10px;padding:5px 10px;border-radius:8px;background:rgba(2,5,12,.72);font:400 13px/1.3 TildaSans,Arial,sans-serif;color:#fff}
@media (max-width:639px){.rb-g>:last-child:nth-child(odd){grid-column:span 2}.rb-g>:last-child:nth-child(odd) img{aspect-ratio:16/9}}
@media (min-width:640px){.rb-pl{grid-template-columns:1fr 1fr}.rb-sh{grid-template-columns:repeat(2,1fr)}.rb-sh--5 .rb-p{grid-column:span 2}.rb-g{grid-template-columns:repeat(3,1fr)}.rb-g:has(>:nth-child(2):last-child){grid-template-columns:repeat(2,1fr)}}
@media (min-width:640px){.rb-sh.rb-sh--1{grid-template-columns:1fr}.rb-sh--1>li{flex-direction:row;align-items:center}.rb-sh--1>li>a{flex:0 0 56%}.rb-sh--1>li>div{padding:24px 34px}}
@media (min-width:960px){.rb-pl{grid-template-columns:repeat(3,1fr);gap:18px}.rb-sv{grid-template-columns:1fr auto;align-items:center;gap:40px;margin-top:90px;padding:36px 44px}.rb-sv .tm-bb{flex-direction:row}#rb-zadacha .tm-ff{min-height:400px}.rb-sh--3{grid-template-columns:repeat(3,1fr)}.rb-sh--5,.rb-sh--6{grid-template-columns:repeat(3,1fr)}.tm-ot.rb-ot>li,.tm-ot.rb-ot>li:nth-child(-n+2){grid-column:span 2}.tm-ot.rb-ot>li:nth-child(-n+2) img{aspect-ratio:16/10}}
"""
# Нажатие ловим первыми: скрипт сайта через полсекунды сам переходит по ссылке и открывает голую картинку
JS = """(function(){var a=[].slice.call(document.querySelectorAll('a.rb-f')),v=[],d=document.getElementById('rb-dg'),i=0,x;a=a.filter(function(n){if(v.indexOf(n.href)<0){v.push(n.href);return true}});
function p(n){i=(n+a.length)%a.length;var m=d.querySelector('img');m.src=a[i].href;m.alt=a[i].querySelector('img').alt;d.querySelector('figcaption').textContent=m.alt+' ('+(i+1)+' из '+a.length+')'}
window.addEventListener('click',function(e){var n=e.target.closest&&e.target.closest('a.rb-f');if(!n||e.metaKey||e.ctrlKey)return;e.preventDefault();e.stopImmediatePropagation();p(v.indexOf(n.href));d.showModal()},true);
d.addEventListener('click',function(e){var b=e.target.closest('button');if(!b){if(e.target.tagName!=='IMG')d.close();return}b.className==='rb-x'?d.close():p(i+(b.className==='rb-r'?1:-1))});
d.addEventListener('keydown',function(e){if(e.key==='ArrowRight')p(i+1);if(e.key==='ArrowLeft')p(i-1)});
d.addEventListener('touchstart',function(e){x=e.touches[0].clientX},{passive:true});d.addEventListener('touchend',function(e){var q=e.changedTouches[0].clientX-x;if(Math.abs(q)>50)p(i+(q<0?1:-1))})})()"""
DIALOG = '<dialog class="tm-dg rb-dg" id="rb-dg" aria-label="Фото работы"><button type="button" class="rb-x" aria-label="Закрыть">×</button><button type="button" class="rb-l" aria-label="Предыдущее фото">‹</button><figure><img src="data:," alt=""><figcaption></figcaption></figure><button type="button" class="rb-r" aria-label="Следующее фото">›</button></dialog>'


FORMA = {k: {'Подберем штатную магнитолу по марке автомобиля и техническим требованиям': a, 'Автоэлектрик проконсультирует по моделям устройств и&nbsp;рассчитает точную стоимость': b, 'Подобрать магнитолу': 'Получить расчёт'} for k, a, b in (
    ('360', 'Подберём камеры 360 по марке и году машины', 'Проверим, подойдёт ли ваша магнитола, и посчитаем камеры с&nbsp;установкой одной суммой'),
    ('zvuk', 'Подберём автозвук под машину и бюджет', 'Посоветуем, с&nbsp;чего начать, и посчитаем колонки, шумоизоляцию и работу'),
    ('sign', 'Подберём сигнализацию по марке и году машины', 'Проверим, будет ли автозапуск, и посчитаем комплект с&nbsp;установкой одной суммой'),
    ('shum', 'Подберём шумоизоляцию под машину и бюджет', 'Посоветуем, с&nbsp;чего начать, и посчитаем материалы и работу одной суммой'),
    ('datchiki', 'Подберём парктроники по марке машины', 'Посоветуем датчики под ваш бампер и посчитаем их с&nbsp;установкой одной суммой'),
    ('rus', 'Русифицируем машину: узнайте, что можно перевести', 'Проверим модель и версию системы и назовём сумму до приезда'),
    ('kam', 'Подберём камеру заднего вида под машину', 'Проверим, покажет ли картинку ваша магнитола, и посчитаем камеру с&nbsp;установкой'),
    ('videoreg', 'Подберём видеорегистратор под машину', 'Посоветуем модель и посчитаем её с&nbsp;установкой одной суммой'),
    ('park', 'Подберём камеру и парктроники по марке машины', 'Проверим, покажет ли картинку ваша магнитола, и посчитаем всё с&nbsp;установкой'))}
NERAZRYV = re.compile(r'(камер[аыу]?|Prado|Cruiser|обзор[а]?|Vitara|Camry|Levorg|Hilux|Note) (?=\d)|(Kia) (?=Rio)', re.I)


def data_slovom(d):
    g, m, *c = d.split('-')
    return f'{int(c[0])} {BL.MES[int(m) - 1]} {g}' if c else f'{MES[int(m) - 1]} {g}'


def v_boyu(u):
    """Страница уже в главной ветке, а не черновик соседнего чата в рабочей папке."""
    return u.startswith('/store/') or not subprocess.run(['git', 'cat-file', '-e', f'origin/main:public/{u.strip("/")}/index.html'], cwd=R, capture_output=True).returncode


def mal(x):
    return x if re.match('[A-Za-z]', x) else x[:1].lower() + x[1:]  # названия латиницей не трогать


def otzyvy_stranicy(zapis=True):
    """По три отзыва на работу: сначала о той же модели и марке, потом общие; на соседних страницах не повторяются. Уже розданное не меняем."""
    f = D / 'otzyvy.json'
    r = json.loads(f.read_text('utf-8')) if f.exists() else {}
    raz = collections.Counter(x for v in r.values() for x in v)
    for i, t in RABOTY.items():
        v = [x for x in r.get(str(i), []) if x in OZ.PO_ID]
        marka, model = MARKI[klyuch(i)['marka_slug']], t['otz'].replace('Land Cruiser Prado', 'Prado')
        while len(v) < 3:
            o = min((o for o in OZ.najti() if o['id'] not in v and (o['kadr'] or len(v) == 2) and OZ.yarus(o, marka, model, '') != 6),
                    key=lambda o: (raz[o['id']], OZ.yarus(o, marka, model, ''), not o['kadr'], -int(o['data'].replace('-', ''))))
            v.append(o['id']); raz[o['id']] += 1
        r[str(i)] = v
    if zapis:
        f.write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    return r


def klyuch(i):
    f = KEYS / str(i) / 'keys.json'
    return json.loads((f if f.exists() else D / 'keys' / f'{i}.json').read_text('utf-8'))


def kadr(i, f):
    k = KEYS / str(i) / 'foto' / f'{f}.webp'
    return k if k.exists() else R / 'public' / FOTO.strip('/') / str(i) / f'{f}.webp'


class Rabota:
    zakrytye = set()   # адреса работ, которые ещё не в поиске: ссылок на них не ставим

    def __init__(s, i, ceny, otz):
        s.i, s.t, s.k, s.ceny, s.otz = i, RABOTY[i], klyuch(i), ceny, otz[str(i)]
        s.ms, s.marka = s.k['marka_slug'], MARKI[s.k['marka_slug']]
        s.put = f'/work/{s.ms}/{s.k["slug"]}'
        s.alt = {x['file'][:-5]: x['alt'] for x in s.k['foto']['kadry']} | {s.k['hero']['foto'][:-5]: s.k['hero']['alt']}
        s.risunki = {x['file'][:-5] for x in s.k['foto']['kadry'] if x.get('illyustraciya')}
        s.sl = SLOVA | USLUGI[s.t['gl']].get('slova', {})
        s.foto = []

    def razdel(s, podpis):
        """Ссылка на раздел работ марки; у некоторых марок раздела нет."""
        u = f'/works/{RAZDEL.get(s.ms, s.ms)}'
        return [(podpis, u)] if (R / 'public' / u.strip('/') / 'index.html').exists() else []

    def razmer(s, f):
        with Image.open(kadr(s.i, f)) as im:
            return im.size

    def img(s, f, lazy=True):
        if f not in s.foto:
            s.foto.append(f)
        w, h = s.razmer(f)
        return f'<img src="{B}{FOTO}{s.i}/{f}.webp" width="{w}" height="{h}" ' + ('loading="lazy"' if lazy else 'fetchpriority="high"') + f' decoding="async" alt="{e(s.alt[f])}">'

    def krupno(s, f):
        return f'<a class="rb-f" href="{B}{FOTO}{s.i}/{f}.webp">{s.img(f)}{"<i>Иллюстрация</i>" if f in s.risunki else ""}</a>'

    def s_ramkoj(s, x):
        """Рамку прибавляем к готовому комплекту, где она не входит в цену, и там, где это помечено; к голой магнитоле – нет."""
        return x[2] == 'ramka' or '/store/catalog/' in str(x[1]) and s.ceny[x[1]]['bez_ramki']

    def imya(s, x):
        return x[0] + (' вместе с рамкой' if s.s_ramkoj(x) and 'рамк' not in x[0] else '')

    def summa(s, x):
        """(число или None, строка) по записи cena."""
        _, c, m = x
        if isinstance(c, str):
            t = s.ceny[c]
            n = t['cena'] + (MS.RAMKA if s.s_ramkoj(x) else 0)
            return n, ('от' + NB if m == 'ot' or t['ot'] else '') + rub(n)
        return (c, f'от{NB}{rub(c)}') if c else (None, 'посчитаем по машине')

    def vmeste(s):
        """Сумма строк vsego: магнитола, камеры и работа одной цифрой."""
        return f'от{NB}{rub(sum(s.summa(s.t["cena"][n])[0] for n in s.t["vsego"]))}'

    def vstav(s, x):
        """{0} – цена строки 0 таблицы, {v} – всё вместе."""
        return re.sub(r'\{(\d|v)\}', lambda m: s.vmeste() if m[1] == 'v' else s.summa(s.t['cena'][int(m[1])])[1], x)

    def ceny_blok(s):
        def tr(x):
            u = x[1] if isinstance(x[1], str) else x[2]
            return f'<tr><th scope="row"><a href="{B}{u}">{tip(s.imya(x))}</a></th><td class="c" data-l="Цена"><b>{s.summa(x)[1]}</b></td></tr>'
        u, n = s.t['kom'] if v_boyu(s.t['kom'][0]) else s.t['zapas']
        li = [tr(x) for x in s.t['cena']]
        if 'vsego' in s.t:   # сумма – сразу под строками, которые она складывает
            li.insert(max(s.t['vsego']) + 1, f'<tr class="rb-v"><th scope="row">{tip("Всё вместе: " + s.sl["vsego"])}</th><td class="c" data-l="Цена"><b>{s.vmeste()}</b></td></tr>')
        return V.sec('rb-cena', f'{s.sl["ustanovka"]} {s.t["im"]}', V.tablica(['Что', 'Цена'], li, kl=' rb-c')
                     + f'<div class="tm-bb"><a class="tm-b" href="{V.CENA}">Узнать цену для своей машины</a><a class="tm-b tm-b--t" href="{B}{u}">{tip(n)}</a></div>',
                     s.sl['cena'])

    def shagi(s):
        xs = s.t['shagi']
        li = ''.join(f'<li class="tm-c">{s.krupno(f)}<div><h3>{tip(z)}</h3><p>{tip(p)}</p></div></li>' for z, p, f in xs)
        es = s.t.get('eshche', [])
        if len(es) == 1:   # одна лишняя фотография закрывает последнюю клетку сетки
            li, es, n = li + f'<li class="tm-c rb-p">{s.krupno(es[0])}</li>', [], len(xs) + 1
        else:
            n = len(xs)
        g = ''.join(map(s.krupno, es))
        return V.sec('rb-shagi', 'Что сделали', f'<ol class="rb-sh rb-sh--{n}">{li}</ol>' + (f'<div class="rb-g">{g}</div>' if g else ''), 'Нажмите на фото, чтобы рассмотреть.')

    def otzyvy(s):
        def data(d):
            g, m, c = d.split('-')
            return f'{int(c)} {BL.MES[int(m) - 1]} {g}'

        def kart(o):
            f = f'<img src="{B}{V.FOTO}{o["kadr"]}.webp" width="800" height="600" loading="lazy" decoding="async" alt="Фото из отзыва: {e(o["avto"])}">' if o['kadr'] else ''
            return f'<li class="tm-c">{f}<div><h3>{e(o["avto"])}</h3><q>{tip(e(o["citata"], quote=False))}</q><small>{e(o["imya"])}, {data(o["data"])}, {o["ploshchadka"]}</small></div></li>'
        g = BL.OTZ['ploshchadki'][0]
        return V.sec('rb-otzyvy', f'{g["ocenka"]} в{NB}{g["imya"]}: что пишут владельцы', f'<ul class="tm-ot rb-ot">{"".join(kart(OZ.PO_ID[x]) for x in s.otz)}</ul>')

    def poyavilos(s):
        li = ''.join(f'<li class="tm-c"><h3>{tip(a)}</h3><p>{tip(b)}</p></li>' for a, b in s.t['poyav'])
        return V.sec('rb-poyav', f'Что появилось в {s.t["im"]} {s.sl["poyav"]}', f'<ul class="rb-pl">{li}</ul>').replace(s.t['im'], f'<span style="white-space:nowrap">{s.t["im"]}</span>', 1)

    def master(s):
        """Призыв с мастером-приёмщиком: он принимает машину и считает, а не ставит."""
        im = f'<img src="{B}{FOTO}obshchee/{MASTER}.webp" width="1280" height="960" loading="lazy" decoding="async" alt="Алексей, мастер-приёмщик Teyes Sibir, у стенда с магнитолами Teyes">'
        return (f'<section class="tm-s tm-sp tm-c rb-ml" id="rb-master" aria-labelledby="rb-m-h">{im}<div><small>Алексей, мастер-приёмщик Teyes Sibir</small><h2 id="rb-m-h">{tip(USLUGI[s.t["gl"]]["cto"])}</h2>'
                f'<p>{tip(s.sl["master"])}</p>'
                f'<div class="tm-bb"><a class="tm-b" href="{V.CENA}">Посчитать мою машину</a><a class="tm-b tm-b--t" href="{S.TEL}">Позвонить</a></div></div></section>')

    def kompaniya(s):
        ph = (('s-ceh', 'Цех Teyes Sibir на Сухарной'), ('s-sertifikat', 'Сертификат официального дилера Teyes'), ('s-magazin', 'Магазин Teyes Sibir: камеры, магнитолы, сертификаты'), ('s-vyveska', 'Вывеска установочного центра Teyes Sibir'))
        p = (('Официальный дилер Teyes', 'По сертификату продаём, ставим и обслуживаем по гарантии. Гарантия на магнитолы Teyes – 3 года.'), ('Больше 1000 машин', 'Работы с фото лежат на сайте, эта – одна из них.'), ('Сумму знаете до приезда', s.sl['summa']),
             ('Можно посмотреть вживую', 'В шоуруме включены разные экраны Teyes.'), ('Показываем при выдаче', 'Объясняем меню и режимы, потом отвечаем в Telegram и MAX.'), ('Удобно платить', 'Карта, наличные, Долями или Сплит. Компаниям – договор и акты.'))
        t = f'{aeo.BREND} – магазин и установочный центр в Новосибирске, на Сухарной, 35, корпус 13. ' + USLUGI[s.t['gl']]['pro']
        return (f'<section class="tm-s rb-o" id="rb-kompaniya" aria-labelledby="rb-o-h"><h2 id="rb-o-h">{tip("Кто делал: установочный центр " + aeo.BREND)}</h2><p class="rb-op">{tip(t)}</p><div class="tm-ph">'
                + ''.join(f'<img src="{B}{V.FOTO}{f}.webp" width="800" height="600" loading="lazy" decoding="async" alt="{a}">' for f, a in ph) + '</div><ul class="tm-pc">' + ''.join(f'<li><b>{a}</b>{tip(b)}</li>' for a, b in p) + '</ul></section>')

    def svyaz(s):
        """Второй призыв – для тех, кто не готов оставить заявку: спросить и показать фото."""
        return (f'<aside class="rb-sv tm-c" id="rb-svyaz"><div><h3>{tip("Не уверены, что подойдёт? Спросите")}</h3><p>{tip(s.sl["svyaz"])}</p></div>'
                f'<div class="tm-bb"><a class="tm-b" href="{S.TG}" target="_blank" rel="noopener">{s.sl["tg"]}</a><a class="tm-b tm-b--t" href="{S.TEL}">+7{NB}(995){NB}437-92-66</a></div></aside>')

    def stranica(s, sosedi):
        t = s.t = dict(s.t, lead=s.vstav(s.t['lead']))
        us, c0 = USLUGI[t['gl']], s.summa(t['cena'][0])[1]
        p = dict(title=t['title'], desc=t['desc'], h1=t['h1'], lead=t['lead'], put=s.put, klyuchi=t['klyuchi'], geroy=t['geroy'], imya=us['imya'], data=t['data'],
                 kroshki=[('Главная', '/'), ('Работы', '/works'), *s.razdel(s.marka), (f'{t["im"]}: {mal(us["kor"])}', None)])
        p['faq'] = [dict(q=q, a=s.vstav(a)) for q, a in t['faq']]
        chto0 = t.get('chto0') or {'sign': 'установка с автозапуском', '360': 'магнитола и 4 камеры, работа', 'zvuk': 'готовые решения', 'park': 'установка камеры', 'reg': 'установка регистратора', 'videoreg': 'установка регистратора', 'kam': 'установка камеры', 'rus': 'русский язык и приложения', 'knopki': 'кнопки и работа', 'mik': 'микрофон и работа'}.get(t['gl'], 'магнитола' if 'catalog_teyes' in str(t['cena'][0][1]) else 'комплект магнитолы')
        fk = (f'<div class="tm-fk"><a href="{B}{us["url"]}"><b>{us["kor"]}</b>главная услуга</a><a href="#rb-cena"><b>{c0}</b>{chto0}</a><span><b>{t["im"]}</b>{t["god"]}</span>'
              f'<a href="#rb-otzyvy"><b>{BL.OTZ["ploshchadki"][0]["ocenka"]} в{NB}2ГИС</b>{BL.OTZ["ploshchadki"][0]["ocenok"]}{NB}оценка</a></div>')
        kto = f'<p class="rb-kto"><span>Сделали: <b><time datetime="{t["data"]}">{data_slovom(t["data"])}</time></b></span><span>Кто: <a href="#rb-kompaniya">мастера {aeo.BREND}</a></span></p>'
        kr = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(n)}</a></li>' if u else f'<li aria-current="page">{e(n)}</li>' for n, u in p['kroshki'])
        hero = (f'<nav aria-label="Хлебные крошки"><ol class="tm-kr">{kr}</ol></nav><section class="tm-hero tm-c" aria-labelledby="tm-h1">{s.img(t["geroy"], False)}'
                f'<div>{kto}<h1 id="tm-h1">{tip(t["h1"])}</h1><p>{tip(t["lead"])}</p>{fk}{V.knopki("Узнать цену для своей машины", s.sl["knopka"])}</div></section>')
        z, zt = t['zadacha']
        if 'do' in t:
            ff = '<div class="tm-ff">' + ''.join(f'<figure>{s.krupno(f)}<figcaption>{c}</figcaption></figure>' for (f, _), c in ((t['do'], 'До'), (t['posle'], 'После'))) + '</div>'
            podp = f'<p class="tm-n">{tip("На фото до: " + mal(t["do"][1]) + ", после: " + mal(t["posle"][1]) + ".")}</p>'
        else:
            zf, podp = t.get('zadacha_foto'), ''
            fs = [zf] if zf else t['eshche'][:2]
            ff = '<div class="tm-ff">' + ''.join(f'<figure>{s.krupno(f)}</figure>' for f in fs) + '</div>'
        zad = f'<section class="tm-s tm-sp tm-c" id="rb-zadacha" aria-labelledby="rb-z-h">{ff}<div><h2 id="rb-z-h">{tip(z)}</h2><p>{tip(zt)}</p>{podp}</div></section>'
        if 'do' not in t and not zf:
            t = s.t = dict(t, eshche=t['eshche'][2:])
        dva = lambda i, x: V.sec(i, x[0], V.dva([dict(h=a, p=b) for a, b in x[1]]))
        cta = V.cta('Поставим так же на вашу машину', 'Напишите марку, год и что хотите поставить. Менеджер проверит, что подойдёт, и назовёт сумму до приезда.', 'Узнать цену')
        dop = ', '.join(mal(n) for n, _ in t['dop'])
        cel = [('Машина', f'{t["polno"]}, {t["god"]}' if t['god'][:4] not in t['polno'] else t['polno'] + (', руль справа' if 'справа' in t['god'] else '')), ('Главная услуга', us['imya']), ('Ещё сделали', dop),
               ('Когда и кто', f'{data_slovom(t["data"])}, мастера {aeo.BREND} – официального дилера и сервиса Teyes'),
               ('Сколько стоит', '; '.join(f'{mal(s.imya(x))} – {s.summa(x)[1]}' for x in t['cena'][:3] if s.summa(x)[0]) + (f'; всё вместе – {s.vmeste()}' if 'vsego' in t else '')),
               ('Где поставить', f'{aeo.BREND}, {aeo.ADRES}; пн–пт с 11:00 до 19:00; +7 (995) 437-92-66')]
        cel = [x for x in cel if x[1]]
        verh = [hero, V.sec('rb-korotko', f'{us["kor"]} {"в" if t["gl"] == "zvuk" else "на"} {t["polno"]}: коротко', V.korotko(cel)), zad, s.shagi(), s.poyavilos(), s.master(), s.ceny_blok(), dva('rb-vazhno', t['vazhno']), s.otzyvy(), s.kompaniya(), s.svyaz()]
        sos = ''.join(f'<a class="tm-rb tm-c" href="{B}{x.put}"><div class="tm-ff"><figure>{x.img(x.t["geroy"])}</figure></div><div><h3>{tip(x.t["polno"] if x.t["im"] in x.t["polno"] else x.t["im"])}</h3><p>{tip(x.t["chto"])}</p><b>Смотреть работу →</b></div></a>' for x in sosedi)
        chips = [(us['imya'].replace('Установка камер кругового обзора 360', 'Камеры 360: цены и как ставим'), us['url'])] + [x for x in t['dop'] if x[1] != us['url']] + [x for x in t['ssylki'] if x[1] not in s.zakrytye] + [('Все работы с сигнализациями', '/works/alarm')] * any(u.startswith('/services/alarm_installation') for u in (us['url'], *(x[1] for x in t['dop']))) + (s.razdel(f'Все работы на {s.marka}') or [('Все работы', '/works')])
        chips = list({u: (n, u) for n, u in reversed(chips)}.values())[::-1]
        niz = [V.faq(p['faq']), V.sec('rb-drugie', 'Ещё работы наших мастеров', f'<div class="tm-k tm-k--3">{sos}</div>' + V.ssylki(chips)), cta]
        blok = lambda x, st: f'<div class="tm" data-tm="rabota"{st}><div class="tm-w">{"".join(x)}</div></div>'
        telo = f'<style>{V.CSS}{BL.CSS}{CSS}</style>' + blok(verh, '') + '<!--FORMA-->' + blok(niz, ' style="padding-top:0"') + DIALOG + f'<script>{JS}</script>'
        return p, re.sub(r'>[^<]+', lambda m: NERAZRYV.sub(lambda k: k[0].strip() + NB, m[0]), telo)

    def shema(s, p, opubl):
        U, t, us = SITE + p['put'], s.t, USLUGI[s.t['gl']]
        kart = [{'@type': 'ImageObject', 'creditText': aeo.BREND, 'creator': {'@id': SITE + '/#org'}, 'contentUrl': f'{SITE}{FOTO}{s.i}/{f}.webp', 'caption': s.alt[f]} for f in s.foto]
        g = json.loads(re.search(r'>(.*)</script>', aeo.shema(S, dict(p), datetime.date.today().isoformat()), re.S)[1])
        for x in g['@graph']:
            if x['@type'] == 'Service':
                of = []
                for y in t['cena']:
                    n, _ = s.summa(y)
                    if n:
                        of.append({'@type': 'Offer', 'name': s.imya(y), 'url': SITE + y[1] if isinstance(y[1], str) else U + '#rb-cena', 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': n, 'priceCurrency': 'RUB'}})
                x.update(serviceType=us['imya'], name=f'{us["imya"]}: {t["polno"]}', image=kart[0]['contentUrl'], offers=of, isRelatedTo=[{'@id': f'{U}#service-{n}'} for n in range(2, len(t['dop']) + 2)])
            if x['@type'] == 'WebPage':
                x.update(primaryImageOfPage=kart[0]['contentUrl'], datePublished=opubl)
        g['@graph'] += [{'@type': 'Service', '@id': f'{U}#service-{n}', 'name': a, 'serviceType': a, 'url': SITE + u, 'provider': {'@id': SITE + '/#org'}, 'areaServed': {'@type': 'City', 'name': 'Новосибирск'}} for n, (a, u) in enumerate(t['dop'], 2)]
        g['@graph'].insert(1, {'@type': 'Article', '@id': U + '#article', 'headline': p['h1'], 'description': p['desc'], 'image': kart, 'dateCreated': t['data'], 'datePublished': opubl, 'dateModified': datetime.date.today().isoformat(), 'locationCreated': {'@id': SITE + '/#org'}, 'mentions': [{'@id': U + '#service'}] + [{'@id': f'{U}#service-{n}'} for n in range(2, len(t['dop']) + 2)], 'inLanguage': 'ru-RU',
                               'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, 'mainEntityOfPage': {'@id': U}, 'about': {'@type': 'Car', 'name': t['polno'], 'brand': {'@type': 'Brand', 'name': s.marka}}})
        return '<script type="application/ld+json">' + json.dumps(g, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def okno(obr, rab):
    """Окно «Узнать цену» из живой формы сайта. Менеджер видит в заявке, с какой работы человек пришёл. Окна скидки на страницах работ нет."""
    n = '786300901'
    o = obr.replace('786300000', n).replace('golovnoeystroistvo', 'tmcena')
    for lid in sorted(set(re.findall(r'data-input-lid="(\d+)"', o))):
        o = o.replace(lid, lid[:-2] + n[-2:] + lid[-1])
    zag = 'Узнать цену для своей машины'
    for r, z in ((r'(id="popuptitle_\d+">)[^<]*', zag), (r'(<div class="t702__descr[^>]*>)[^<]*', rab.sl['okno']), (r'(name="tildaspec-formname"[^>]*value=")[^"]*', f'Работа №{rab.i}: {rab.t["polno"]} – {USLUGI[rab.t["gl"]]["kor"]}'),
                 (r'(aria-label=")Установка головного устройства', zag), (r'(class="t-btnflex__text"[^>]*>)[^<]*', 'Узнать цену')):
        o, c = re.subn(r, lambda m: m[1] + e(z), o)
        assert c == 1, (r, c)
    return o


def list_(chasti, telo, rab, p, sh):
    do, forma, posle, obr = chasti
    for a, b in FORMA.get(rab.t['gl'], {}).items():
        assert forma.count(a) == 1, a
        forma = forma.replace(a, b)
    MS.okna = lambda *a: okno(obr, rab)
    s = MS.list_(do, forma, posle, obr, telo, sh, dict(p, imya='x на x', vash=('', '')))
    s = s.replace(SITE + V.FOTO + p['geroy'] + '.webp', f'{SITE}{FOTO}{rab.i}/{p["geroy"]}.webp')
    return re.sub(r'(<meta property="og:type" content=")[^"]*', r'\1article', s)


def snyat_ceny(novye=False):
    fc = D / 'ceny.json'
    est = lambda: json.loads(fc.read_text('utf-8')) if novye else {}
    puti = sorted({x[1] for t in RABOTY.values() for x in t['cena'] if isinstance(x[1], str)} - set(est()))
    with snyat.ThreadPoolExecutor(8) as p:
        k = list(p.map(lambda u: snyat.kartochka(SITE + u), puti))
    assert all(x['est'] for x in k), [x['put'] for x in k if not x['est']]
    D.mkdir(exist_ok=True)
    fc.write_text(json.dumps(dict(sorted((est() | {x['put']: x for x in k}).items())), ensure_ascii=False, indent=1) + '\n', 'utf-8')
    for x in k:
        print(x['cena'], 'от' if x['ot'] else '', 'БЕЗ РАМКИ' if x['bez_ramki'] else '', x['put'])


def chernovik(s, puti, shr):
    s = re.sub(rf'{re.escape(B + FOTO)}', '../foto/r/', s)
    for i, u in puti.items():
        s = s.replace(f'href="{B}{u}"', f'href="../{i}/"')
    return MS.chernovik(s, '', '/net-takogo', shr)


if __name__ == '__main__':
    rezhim, *arg = sys.argv[1:]
    if rezhim in ('--ceny', '--ceny-novye'):
        sys.exit(snyat_ceny(rezhim == '--ceny-novye'))
    zakr = rezhim == '--zakryto'
    boy = zakr or rezhim == '--boy'
    ceny, otz = json.loads((D / 'ceny.json').read_text('utf-8')), otzyvy_stranicy(boy)
    idy = [int(x) for x in arg[not boy:]] or list(RABOTY)
    assert not boy or arg, 'какие работы?'
    fo, fz = D / 'opublikovano.json', D / 'zakryto.json'
    opubl, zakryto = (json.loads(x.read_text('utf-8')) if x.exists() else {} for x in (fo, fz))
    assert not zakr or not {str(i) for i in idy} & set(opubl), 'работа уже в поиске, закрывать нельзя'
    zhivye = [i for i in RABOTY if not boy or i in idy or str(i) in opubl]   # ссылаемся только на вышедшие и на эту партию
    out = None if boy else pathlib.Path(arg[0]).expanduser()
    src = (R / 'public/services/installation_teyes/index.html').read_text('utf-8') if boy else subprocess.run(['curl', '-sfL', SITE + '/services/installation_teyes/'], capture_output=True, text=True, check=True).stdout
    chasti = MS.karkas(src)
    if not boy:
        (out / 'foto').mkdir(parents=True, exist_ok=True)
        for f in [*(R / 'data/magnitoly/kartinki').glob('o-*.webp'), *(R / 'data/magnitoly/kartinki').glob('s-*.webp')]:
            shutil.copy(f, out / 'foto')
        shr = MS.shrifty(out / 'foto')
    ob = R / 'public' / FOTO.strip('/') / 'obshchee' if boy else out / 'foto/r/obshchee'
    ob.mkdir(parents=True, exist_ok=True)
    shutil.copy(D / 'kartinki' / f'{MASTER}.webp', ob)
    vse = {i: Rabota(i, ceny, otz) for i in zhivye}
    if boy:
        Rabota.zakrytye = {f'/work/{k["marka_slug"]}/{k["slug"]}' for i in RABOTY if str(i) not in opubl and (zakr or i not in idy) for k in [klyuch(i)]}
    for i in idy:
        r = vse[i]
        n = zhivye.index(i)
        kr = [x for x in zhivye if x != i and (not zakr or str(x) in opubl)]   # с закрытой ссылаемся только на вышедшие
        kr.sort(key=lambda x: (vse[x].t['gl'] != r.t['gl'], vse[x].ms != r.ms, (zhivye.index(x) - n) % len(zhivye)))   # сначала та же услуга, потом та же марка
        sos = (kr[:2] + [x for x in kr[2:] if vse[x].t['gl'] != r.t['gl']][:1] + kr[2:])[:3]
        p, telo = r.stranica([vse[x] for x in sos])
        segodnya = datetime.date.today().isoformat()
        od = opubl.setdefault(str(i), segodnya) if boy and not zakr else segodnya
        if zakr:
            zakryto.setdefault(str(i), segodnya)
        elif boy:
            zakryto.pop(str(i), None)
        s = list_(chasti, telo, r, p, r.shema(p, od))
        f = R / 'public' / p['put'].strip('/') / 'index.html' if boy else out / str(i) / 'index.html'
        kuda = R / 'public' / FOTO.strip('/') / str(i) if boy else out / 'foto/r' / str(i)
        f.parent.mkdir(parents=True, exist_ok=True); kuda.mkdir(parents=True, exist_ok=True)
        for x in r.foto:
            if kadr(i, x).parent != kuda:
                shutil.copy(kadr(i, x), kuda)
        if boy and (KEYS / str(i) / 'keys.json').exists():
            shutil.copy(KEYS / str(i) / 'keys.json', D / 'keys' / f'{i}.json')
        if zakr:
            s = s.replace('</head>', ZAKRYTO + '</head>', 1)
            assert s.count(ZAKRYTO) == 1
        f.write_text(s if boy else chernovik(s, {x: vse[x].put for x in zhivye}, shr), 'utf-8')
        print(i, p['put'], len(r.foto), 'фото, рядом', sos)
    if boy:
        fo.write_text(json.dumps(opubl, ensure_ascii=False, indent=1) + '\n', 'utf-8')
        fz.write_text(json.dumps(zakryto, ensure_ascii=False, indent=1) + '\n', 'utf-8')
