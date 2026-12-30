"""Продающие блоки страниц магнитол (Артём 28.12.2026): замена штатной, русификация, официальный дилер, отзывы, почему у нас, что ещё поставить.

Общие для всех марок: машину подставляет sobrat.py, тексты под кузов – teksty_<модель>.py, отзывы – otzyvy.py из общей базы data/otzyvy.json.
"""
import html, pathlib
import otzyvy as OZ
import shablon as S
from vid import FOTO, STRELKA, CENA, sec

B, NB, e, tip = S.B, S.NB, html.escape, S.tip
R = pathlib.Path(__file__).resolve().parents[2]
OTZ = OZ.BAZA
RABOT = 'больше 1000 машин'   # Артём 28.12.2026; база заездов 09.2024–07.2026 – 1026
MES = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
VSEGO_OTZ = sum(x['otzyvov'] for x in OTZ['ploshchadki'])
assert VSEGO_OTZ > 200
CSS = """
.tm-fk{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:22px}.tm-fk a,.tm-fk span{display:block;padding:12px 14px;border:1px solid var(--l);border-radius:12px;background:rgba(13,13,23,.82);font-size:14px;line-height:1.35;color:var(--t)}
.tm-fk b{display:block;font:600 17px/1.3 Inter,Arial,sans-serif;letter-spacing:-.02em;color:#fff}.tm-fk a:hover{border-color:#10b9a0}
.tm-sp{display:grid;overflow:hidden}.tm-sp>div:last-child{padding:24px 20px 28px}.tm-sp p{margin-top:14px;color:var(--t)}
.tm-sp>.tm-ff,.tm-sp>img{width:100%;height:100%;min-height:230px;max-height:300px;aspect-ratio:auto;object-fit:cover}
.tm-ga{display:grid;gap:10px;margin-top:18px}.tm-ga li{position:relative;padding-left:30px;color:var(--t)}.tm-ga b{color:#fff}
.tm-ga li::before{content:"";position:absolute;left:3px;top:5px;width:14px;height:8px;border:solid #10eab0;border-width:0 0 2px 2px;transform:rotate(-45deg)}
.tm .tm-l{display:inline-flex;align-items:center;min-height:44px;margin-top:10px;border:0;padding:0;background:none;color:#fff;font:700 16px/1.4 TildaSans,Arial,sans-serif;text-decoration:underline;text-decoration-color:#10b9a0;text-underline-offset:5px;cursor:pointer}.tm .tm-l:hover{color:#7df3df}
.tm-sf{display:grid;gap:26px;padding:24px 20px;border-color:#17685f;background:linear-gradient(120deg,#0d1424 0%,#0f3a3c 100%)}
.tm-sf>button{justify-self:center;width:190px;padding:0;border:0;border-radius:8px;background:none;cursor:zoom-in}.tm-sf>button img{width:100%;height:auto;border-radius:8px;box-shadow:0 12px 40px rgba(0,0,0,.5)}
.tm-sf p{margin-top:14px;color:rgba(255,255,255,.84)}.tm-sf .tm-ga li{color:rgba(255,255,255,.84)}
.tm-dg{width:min(620px,calc(100vw - 32px));max-width:none;max-height:92vh;margin:auto;padding:0;border:0;border-radius:12px;background:#fff;overflow:auto}.tm-dg::backdrop{background:rgba(2,5,12,.86)}.tm-dg img{width:100%;height:auto}
.tm-dg button{position:sticky;top:10px;float:right;z-index:1;width:46px;height:46px;margin:10px 10px -56px 0;border:0;border-radius:50%;background:#0e0e0e;color:#fff;font:400 26px/1 Arial,sans-serif;cursor:pointer}
.tm-oc{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}.tm-oc a{display:flex;align-items:center;gap:14px;padding:12px 20px;border:1px solid var(--l);border-radius:14px;background:#0d0d17;font-size:15px;line-height:1.35;color:var(--t)}.tm-oc a:hover{border-color:#10b9a0}
.tm-oc b{font:600 28px/1 Inter,Arial,sans-serif;color:#fff}
.tm-ot{display:grid;gap:14px;margin-top:22px}.tm-ot>li{display:flex;flex-direction:column;overflow:hidden}.tm-ot img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover}
.tm-ot li>div{display:flex;flex-direction:column;flex:1;padding:20px}.tm-ot h3{font-size:18px}.tm-ot q{display:block;margin:10px 0 16px;color:rgba(255,255,255,.82);quotes:none}.tm-ot small{margin-top:auto;font-size:14px;color:var(--m)}
.tm-ph{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:28px}.tm-ph img{width:100%;height:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px}
.tm-pc{display:grid;gap:10px 40px;margin-top:24px}.tm-pc li{color:var(--t)}.tm-pc b{display:block;margin-bottom:2px;font-size:18px;color:#fff}
.tm-kn{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
.tm-pr small{font:400 14px/1.3 TildaSans,Arial,sans-serif;letter-spacing:0;white-space:normal}
@media (max-width:639px){.tm-ot{grid-auto-flow:column;grid-auto-columns:86%;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:-16px;padding:0 16px 10px;scrollbar-width:none}.tm-ot::-webkit-scrollbar{display:none}.tm-ot>li{scroll-snap-align:center}
.tm-s,.tm-w>.tm-cta{margin-top:60px}.tm-hero>img{aspect-ratio:2/1}.tm-hero>div{padding:20px 18px 24px}.tm-hero p{margin-top:12px}.tm-fk{margin-top:18px}.tm-bb{margin-top:20px;gap:10px}.tm-kn .tm-b{width:100%}.tm-oc{gap:8px}.tm-oc a{flex:1 1 0;gap:10px;padding:12px}.tm-oc b{font-size:23px}
.tm-3{gap:0;padding:4px 18px;border:1px solid var(--l);border-radius:16px;background:var(--g)}.tm-3>li{display:flex;flex-direction:row-reverse;justify-content:space-between;align-items:center;gap:14px;padding:14px 0;border:0;border-radius:0;background:none}.tm-3>li+li{border-top:1px solid rgba(255,255,255,.1)}.tm-3 b{font-size:22px}.tm-3 span{margin:0;font-size:15px;line-height:1.35}
.tm-2{gap:10px}.tm-2>li{padding:16px 18px}.tm-2 p{margin-top:6px;font-size:15px}.tm-us img{display:none}.tm-sf>button{width:150px}.tm-sp>.tm-ff,.tm-sp>img{min-height:200px;height:220px}
.tm-t tr{padding:11px 18px}.tm-t:not(.sv) td{grid-column:1;font-size:14px}.tm-t:not(.sv) td.c{grid-area:1/2/4/3}.tm-t:not(.sv) td::before{content:none}.tm-dl>div{padding:11px 0}.tm-rb p{margin:8px 0 12px}
.tm-k--m .tm-kz{display:grid;grid-template-columns:104px 1fr;gap:0 14px;padding:12px;align-items:center}.tm-k--m .tm-kz img{grid-area:1/1/4/2;width:104px;height:104px;aspect-ratio:1;margin:0}.tm-k--m .tm-kz>div{grid-area:1/2}.tm-k--m .tm-kz .tm-a{display:none}.tm-k--m .tm-kz p{grid-area:2/2;font-size:15px;line-height:1.4}.tm-k--m .tm-kz .tm-pr{grid-area:3/2;padding-top:4px;font-size:20px}.tm-k--m .tm-pr small{margin:0;font:400 14px/1.3 TildaSans,Arial,sans-serif;letter-spacing:0;white-space:normal}.tm-k--m h3{font-size:17px}.tm-k--m{gap:10px}}
@media (min-width:640px){.tm-pc{grid-template-columns:1fr 1fr;gap:22px 40px}.tm-ph{grid-template-columns:repeat(4,1fr)}.tm-ot{grid-template-columns:repeat(2,1fr)}.tm-sf{grid-template-columns:210px 1fr;align-items:center;padding:30px}.tm-sf>button{width:100%}}
@media (min-width:960px){.tm-fk{grid-template-columns:1fr 1fr;max-width:480px}.tm-sp{grid-template-columns:1fr 1fr}.tm-sp>.tm-ff,.tm-sp>img{max-height:none}.tm-sp>div:last-child{padding:44px 40px}.tm-sp--r>:first-child{order:2}
.tm-ot{grid-template-columns:repeat(6,1fr);gap:18px}.tm-ot>li{grid-column:span 2}.tm-ot>li:nth-child(-n+2){grid-column:span 3}.tm-ot>li:nth-child(-n+2) img{aspect-ratio:2/1}.tm-ot>li:not(:has(img)) q{font-size:19px;line-height:1.6}
.tm-sf{grid-template-columns:270px 1fr;gap:50px;padding:44px 50px}.tm-pc{grid-template-columns:repeat(3,1fr)}}
"""


def fakty(pk):
    """Под первым экраном: цена и три довода, каждый ведёт к своему блоку."""
    g = OTZ['ploshchadki'][0]
    return (f'<div class="tm-fk"><a href="#mg-cena"><b>от{NB}{S.rub(pk)}</b>с установкой</a><a href="#mg-diler"><b>Официальный</b>дилер и сервис Teyes</a>'
            f'<a href="#mg-otzyvy"><b>{g["ocenka"]} в{NB}{g["imya"]}</b>{g["ocenok"]}{NB}оценка</a><a href="#mg-raboty"><b>1000+ машин</b>уже сделали</a></div>')


def galki(xs):
    return '<ul class="tm-ga">' + ''.join(f'<li><b>{tip(a)}</b> – {tip(b)}</li>' if b else f'<li>{tip(a)}</li>' for a, b in xs) + '</ul>'


def polovina(i, zag, foto, telo, spr=False):
    """Фото (или «до» и «после») и текст рядом. foto: [(файл, alt, подпись)]."""
    im = lambda f, a: f'<img src="{B}{FOTO}{f}.webp" width="1280" height="960" loading="lazy" decoding="async" alt="{e(a)}">'
    v = im(*foto[0][:2]) if len(foto) == 1 else '<div class="tm-ff">' + ''.join(f'<figure>{im(f, a)}<figcaption>{c}</figcaption></figure>' for f, a, c in foto) + '</div>'
    return f'<section class="tm-s tm-sp tm-c{" tm-sp--r" if spr else ""}" id="{i}" aria-labelledby="{i}-h">{v}<div><h2 id="{i}-h">{tip(zag)}</h2>{telo}</div></section>'


def zamena(imya, x):
    g = [('Навигация с пробками', 'карта на экране машины, телефон на панели больше не нужен'), ('Музыка, YouTube и приложения', 'ставите те, которыми пользуетесь в телефоне'),
         ('Камеры', 'заводскую можно сохранить или поставить новую, картинка крупная'), ('Кнопки на руле и динамики', 'подключаем через CAN-адаптер; что сохранится на вашей машине, проверяем до покупки')]
    return polovina('mg-zamena', f'Замена штатной магнитолы {imya} на Teyes', x['foto'], f'<p>{tip(x["p"])}</p>' + galki(g))


def rusifikaciya(imya, x):
    g = [('Меню полностью на русском', 'настройки, клавиатура и подсказки'), ('Интернет', 'через SIM-карту или с телефона'), ('Навигация', 'Яндекс Карты, 2ГИС и другие приложения'), ('Голосовое управление', 'маршрут, звонок и музыка без рук'), ('Приложения', 'новые ставите сами, без поездки в сервис')]
    ss = ''.join(f'<p><a class="tm-l" href="{B}{u}">{tip(n)}</a></p>' for n, u in x.get('ssylki', []))
    return polovina('mg-rus', f'Русификация {imya}', x['foto'], f'<p>{tip(x["p"])}</p>' + galki(g) + f'<p class="tm-n">{tip("Приборную панель магнитола не переводит. Если язык нужно сменить и там, напишите об этом в заявке.")}</p><div class="tm-bb"><a class="tm-b" href="{CENA}">Узнать цену русификации</a></div>{ss}', True)


def diler(im):
    s = f'{B}{FOTO}s-sertifikat.webp'
    alt = 'Сертификат авторизованного партнёра Teyes в Новосибирске'
    return (f'<section class="tm-s tm-sf tm-c" id="mg-diler" aria-labelledby="mg-diler-h"><button type="button" aria-label="Открыть сертификат крупно" onclick="this.parentNode.querySelector(\'dialog\').showModal()"><img src="{s}" width="1000" height="1423" loading="lazy" decoding="async" alt="{alt}"></button>'
            f'<div><h2 id="mg-diler-h">{tip("Официальный дилер и сертифицированный сервис Teyes в Новосибирске")}</h2><p>{tip("Teyes Sibir – официальный представитель Teyes в Новосибирске. По сертификату мы продаём магнитолы, ставим их и обслуживаем по гарантии. Гарантия на магнитолы Teyes – 3 года.")}</p>'
            + galki([('Официальный дилер', f'оригинальные Teyes и рамка под {im} в одном магазине'), ('Сертифицированный сервис', 'установка на Сухарной, 35, корпус 13'), ('Гарантия 3 года', 'на магнитолу Teyes; с вопросом приезжаете туда же, где её ставили')])
            + f'<button type="button" class="tm-l" onclick="this.closest(\'section\').querySelector(\'dialog\').showModal()">Посмотреть сертификат</button></div>'
            f'<dialog class="tm-dg" aria-label="Сертификат Teyes" onclick="if(event.target===this)this.close()"><button type="button" aria-label="Закрыть" onclick="this.parentNode.close()">×</button><img src="{s}" width="1000" height="1423" loading="lazy" decoding="async" alt="{alt}"></dialog></section>')


def otzyvy(put, boy=True):
    """Отзывы этой страницы: раздача в otzyvy.py, на каждой странице свой набор."""
    def data(d):
        g, m, c = d.split('-')
        return f'{int(c)} {MES[int(m) - 1]} {g}'

    def kart(o):
        foto = f'<img src="{B}{FOTO}{o["kadr"]}.webp" width="800" height="600" loading="lazy" decoding="async" alt="Фото из отзыва: {e(o["avto"])}">' if o['kadr'] else ''
        return f'<li class="tm-c">{foto}<div><h3>{e(o["avto"])}</h3><q>{tip(e(o["citata"], quote=False))}</q><small>{e(o["imya"])}, {data(o["data"])}, {o["ploshchadka"]}</small></div></li>'
    oc = ''.join(f'<a href="{p["url"]}" target="_blank" rel="noopener"><b>{p["ocenka"]}</b><span>{p["imya"]}<br>{p["otzyvov"]} отзыв{"а" if p["otzyvov"] % 10 in (2, 3, 4) and p["otzyvov"] % 100 // 10 != 1 else "ов"}</span></a>' for p in OTZ['ploshchadki'])
    return sec('mg-otzyvy', 'Больше 200 отзывов о Teyes Sibir', f'<div class="tm-oc">{oc}</div><ul class="tm-ot">{"".join(map(kart, OZ.dlya(put, boy)))}</ul>', 'Фото и тексты – от самих владельцев, из 2ГИС и Яндекс Карт.')


def pochemu(im):
    ph = (('s-ceh', 'Цех Teyes Sibir на Сухарной'), ('s-shourum', 'Экраны Teyes в шоуруме'), ('s-magazin', 'Магазин Teyes Sibir: камеры, магнитолы, сертификаты'), ('s-vyveska', 'Вывеска установочного центра Teyes Sibir'))
    p = (('Сумму знаете до приезда', 'Присылаете фото панели – считаем магнитолу, рамку и работу.'), ('Можно посмотреть вживую', 'В шоуруме включены разные Teyes: сравните экран, скорость и меню.'),
         ('Всё в одном месте', 'Магнитолы, рамки, проводка и камеры лежат рядом с цехом.'), ('Аккуратное подключение', 'Ставим через переходники и CAN-адаптер под вашу машину.'),
         ('Объясняем и остаёмся на связи', 'Показываем меню при выдаче, потом отвечаем в Telegram и MAX.'), ('Удобно платить', 'Карта, наличные, Долями или Сплит. Компаниям – договор и акты.'))
    return sec('mg-pochemu', f'Почему {im} привозят к нам', '<div class="tm-ph">' + ''.join(f'<img src="{B}{FOTO}{f}.webp" width="800" height="600" loading="lazy" decoding="async" alt="{a}">' for f, a in ph) + '</div><ul class="tm-pc">' + ''.join(f'<li><b>{a}</b>{tip(b)}</li>' for a, b in p) + '</ul>',
               'Teyes Sibir – магазин и установочный центр в одном здании. Магнитолы Teyes ставим каждый рабочий день.')


def dopy(imya, sign, foto, slug=''):
    """Подпись кадра говорит, что на нём: модель называем, только если снята она сама."""
    chto = {'Камера заднего вида': 'Картинка с камеры заднего вида на экране Teyes', 'Камеры 360°': 'Обзор 360° вокруг машины на экране Teyes', 'Сигнализация с автозапуском': 'Комплект StarLine S97 GPS: метка, антенна и телефон с приложением', 'Видеорегистратор': 'Салон с экраном Teyes, на который выводят видеорегистратор'}
    svoi = foto.get('alt', {})   # кадр → своя подпись: на страницах марок бывает снята сама камера, а не экран
    alt = lambda n, f: svoi.get(f) or (f'{n} на {imya}' if slug and f.startswith(slug + '-') else chto[n])
    ks = (('/services/camera360', foto['kamera'], 'Камера заднего вида', 'Включили заднюю передачу – видите, что сзади', 'установка', 4500), ('/services/camera360', foto['360'], 'Камеры 360°', 'Вид на машину сверху, четыре камеры по кругу', 'установка с калибровкой', 25000),
          (sign, 'd-signalizaciya', 'Сигнализация с автозапуском', 'StarLine или Pandora, запуск с брелока или телефона', 'комплект с установкой', 27000), ('/services/dashcam', 'd-registrator', 'Видеорегистратор', 'Провод спрятан, запись на экране Teyes', 'установка', 2000))
    li = ''.join(f'<a class="tm-kz tm-c" href="{B}{u}"><div><h3>{n}</h3>{STRELKA}</div><img src="{B}{FOTO}{f}.webp" width="760" height="475" loading="lazy" decoding="async" alt="{e(alt(n, f))}"><p>{tip(t)}</p><span class="tm-pr"><small>{m}</small>от{NB}{S.rub(c)}</span></a>' for u, f, n, t, m, c in ks)
    return sec('mg-dopy', f'Что ещё поставить на {imya}', f'<div class="tm-k tm-k--4 tm-k--m">{li}</div>', 'Панель уже разобрана, поэтому камеру и регистратор удобно поставить вместе с магнитолой. Сигнализации тоже ставим мы.')


def raboty_niz(marka, url):
    svoi = f'<a class="tm-b tm-b--t" href="{B}{url}">Все работы на {marka}</a>' if url else ''
    return f'<div class="tm-kn">{svoi}<a class="tm-b tm-b--t" href="{B}/works">Работы по всем маркам</a></div>'
