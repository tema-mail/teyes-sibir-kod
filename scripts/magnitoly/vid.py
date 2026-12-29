"""Вид страниц магнитол: блоки живой страницы /services/installation_teyes (чёрный фон, карточки с градиентом, кнопки со свечением).

Размеры сняты с неё 28.12.2026: фон #02050c, карточка #0d0d17→#2a2f3e, рамка #2e2e2e, скругление 16, Inter 32/40 600 −1px, TildaSans, кнопка 67px.
Белый стиль .tsb (сигнализации) сюда не брать: Артём 28.12.2026 – «стилистика сайта не такая».
"""
import html, re
import shablon as S

B, SITE, NB, e, tip, rub = S.B, S.SITE, S.NB, html.escape, S.tip, S.rub
FOTO = '/assets/magnitoly/'
STRELKA = '<i class="tm-a" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M7 17 17 7M9 7h8v8"/></svg></i>'
CSS = """
.tm{--h:21.875vw;--g:linear-gradient(180deg,#0d0d17 0%,#2a2f3e 100%);--l:#2e3038;--t:rgba(255,255,255,.72);--m:rgba(255,255,255,.62);
padding:calc(var(--h) + 16px) 0 72px;background:#02050c;color:#fff;font:400 16px/1.55 TildaSans,Arial,sans-serif;-webkit-font-smoothing:antialiased}
.tm *,.tm *::before{box-sizing:border-box}
.tm :where(h1,h2,h3,p,ul,ol,dl,dd,figure){margin:0;padding:0}.tm :where(ul,ol){list-style:none}.tm img{display:block;max-width:100%}
.tm a{color:inherit;text-decoration:none}.tm :focus-visible{outline:2px solid #10eae6;outline-offset:3px}
.tm-w{width:min(1160px,100% - 32px);margin-inline:auto}
.tm-s{margin-top:80px}
.tm h1,.tm h2,.tm h3{font-family:Inter,Arial,sans-serif;font-weight:600;letter-spacing:-.03em;color:#fff;text-wrap:balance}
.tm h1{font-size:30px;line-height:1.2}
.tm h2{font-size:27px;line-height:1.25}
.tm h3{font-size:19px;line-height:1.3;font-weight:700}
.tm-i{max-width:46em;margin-top:12px;color:var(--t)}
.tm-c{border:1px solid var(--l);border-radius:16px;background:var(--g)}
.tm-b{display:inline-flex;align-items:center;justify-content:center;min-height:60px;padding:12px 38px;border:2px solid transparent;border-radius:34px;font-weight:700;font-size:16px;line-height:1.3;text-align:center;
background:linear-gradient(#0e0e0e,#0e0e0e) padding-box,linear-gradient(90deg,#4e85f6,#10ea90) border-box;box-shadow:0 0 34px rgba(16,234,230,.36);transition:box-shadow .2s}
.tm-b:hover{box-shadow:0 0 46px rgba(16,234,230,.62)}
.tm-b--t{background:none;border:1px solid rgba(255,255,255,.34);box-shadow:none}.tm-b--t:hover{border-color:#fff;box-shadow:none}
.tm-bb{display:flex;flex-direction:column;gap:14px;margin-top:28px}
.tm-a{flex:none;display:grid;place-items:center;width:44px;height:44px;border-radius:6px;background:linear-gradient(135deg,#f4f4f8,#a9a9b8)}
.tm-a svg{width:18px;height:18px;fill:none;stroke:#1b1c24;stroke-width:1.8}
.tm-kr{display:flex;flex-wrap:wrap;gap:2px 10px;margin-bottom:14px;font-size:14px;color:var(--m)}
.tm-kr li{display:flex;align-items:center;gap:10px}.tm-kr li+li::before{content:"/"}.tm-kr a{display:inline-flex;align-items:center;min-height:32px}.tm-kr a:hover{color:#fff}
.tm-hero{position:relative;overflow:hidden;display:flex;flex-direction:column;background:#070912}
.tm-hero>img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.tm-hero>div{position:relative;padding:24px 20px 30px}
.tm-hero p{margin-top:16px;color:var(--t)}
.tm-3{display:grid;gap:14px;margin-top:28px}
.tm-3>li{padding:22px 24px}.tm-3 b,.tm-pr{font:400 31px/1.25 Inter,Arial,sans-serif;letter-spacing:-.03em;white-space:nowrap}
.tm-3 span{display:block;margin-top:4px;color:var(--t)}
.tm-n{margin-top:16px;font-size:15px;color:var(--m)}
.tm-dl{margin-top:20px;padding:6px 20px}.tm-dl>div{display:grid;gap:2px;padding:14px 0;border-top:1px solid rgba(255,255,255,.1)}.tm-dl>div:first-child{border-top:0}
.tm-dl dt{color:var(--m)}.tm-dl dd{color:#fff}
.tm-k{display:grid;gap:18px;margin-top:28px}
.tm-kz{display:flex;flex-direction:column;padding:20px}
.tm-kz>div{display:flex;justify-content:space-between;gap:12px}
.tm-kz small{display:block;margin-top:2px;font-size:15px;color:var(--m)}
.tm-kz img{width:100%;height:auto;aspect-ratio:16/10;margin:16px 0;border-radius:8px;object-fit:cover}
.tm-kz p{color:var(--t)}.tm-kz .tm-pr{margin-top:auto;padding-top:14px;font-size:25px;color:#fff}
.tm-kz,.tm-rb,.tm-ln{transition:border-color .2s}a.tm-kz:hover,.tm-rb:hover{border-color:#10b9a0}
.tm-lins{display:grid;gap:14px;margin-top:28px}
.tm-ln{display:grid;overflow:hidden}
.tm-ln__o{display:grid;gap:18px;padding:20px}
.tm-ln__o img{width:100%;height:auto;aspect-ratio:16/10;border-radius:8px;object-fit:cover}
.tm-ln__o p{margin-top:10px;color:var(--t)}.tm-ln__o small{display:block;margin-top:8px;font-size:15px;color:var(--m)}
.tm-ln__c{display:flex;flex-direction:column;justify-content:center;gap:16px;padding:20px;border-top:1px dashed #4a4e5c;text-align:center}
.tm-t{overflow:hidden;margin-top:28px}
.tm-t table{width:100%;border-collapse:collapse}
.tm-t th,.tm-t td{padding:15px 22px;border-top:1px solid rgba(255,255,255,.09);text-align:left;font-weight:400;color:var(--t)}
.tm-t thead th{border-top:0;font-size:14px;color:var(--m)}
.tm-t tbody th{font-weight:700;color:#fff}.tm-t td b{font-weight:700;color:#fff;white-space:nowrap}.tm-t td small{display:block;margin-top:2px;font-size:13px;color:var(--m);white-space:nowrap}
.tm-t a{display:inline-block;padding:4px 0;border-bottom:1px solid #10b9a0}.tm-t a:hover{color:#7df3df}
.tm-t tbody tr:hover{background:rgba(255,255,255,.035)}
.tm details.tm-m>summary{display:inline-flex;align-items:center;min-height:52px;margin-top:14px;padding:0 26px;border:1px solid rgba(255,255,255,.34);border-radius:30px;font-weight:700;cursor:pointer;list-style:none}
.tm details.tm-m[open]>summary{display:none}.tm summary::-webkit-details-marker{display:none}.tm details.tm-m .tm-t{margin-top:14px}
.tm-2{display:grid;gap:14px;margin-top:28px}.tm-2>li{padding:24px}.tm-2 p{margin-top:10px;color:var(--t)}
.tm-rb{display:flex;flex-direction:column;overflow:hidden}
.tm-nr{white-space:nowrap}
.tm-ff{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr);gap:2px;aspect-ratio:3/2;min-height:0;overflow:hidden}
.tm-ff figure{position:relative;min-height:0}.tm-ff img{width:100%;height:100%;object-fit:cover}
.tm-ff figcaption{position:absolute;left:10px;bottom:10px;padding:3px 12px;border-radius:20px;background:rgba(2,5,12,.78);font-size:14px}
.tm-rb>div:last-child{display:flex;flex-direction:column;flex:1;padding:20px}.tm-rb p{margin:10px 0 16px;color:var(--t)}
.tm-rb b{margin-top:auto;font-size:15px}
.tm-cta{display:grid;gap:22px;margin-top:28px;padding:26px 22px;border-color:#17685f;background:linear-gradient(120deg,#0d1424 0%,#0f3a3c 100%)}.tm-cta p{margin-top:10px;max-width:38em;color:rgba(255,255,255,.82)}.tm-w>.tm-cta{margin-top:80px}
.tm-us{display:grid;overflow:hidden}.tm-us img{width:100%;height:100%;min-height:220px;object-fit:cover}
.tm-us>div{padding:26px 20px}.tm-us ol{display:grid;gap:14px;margin-top:22px;counter-reset:s}
.tm-us li{display:grid;grid-template-columns:34px 1fr;align-items:center;gap:14px;color:var(--t)}
.tm-us li::before{counter-increment:s;content:counter(s);display:grid;place-items:center;width:34px;height:34px;border:1px solid #10b9a0;border-radius:50%;font:600 14px/1 Inter,Arial,sans-serif;color:#fff}
.tm-q{display:grid;gap:10px;margin-top:28px}
.tm-q summary{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:64px;padding:16px 20px;font-weight:700;font-size:17px;line-height:1.35;cursor:pointer;list-style:none}
.tm-q summary::after{content:"";flex:none;width:12px;height:12px;margin:-6px 4px 0;border:solid #10eab0;border-width:0 2px 2px 0;transform:rotate(45deg);transition:transform .2s}
.tm-q details[open] summary::after{margin-top:6px;transform:rotate(225deg)}
.tm-q details p{max-width:50em;padding:0 20px 22px;color:var(--t)}
.tm-ch{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}.tm-ch a{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border:1px solid var(--l);border-radius:26px;background:#0d0d17}.tm-ch a:hover{border-color:#10b9a0}
@media (max-width:759px){
.tm-t thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.tm-t table,.tm-t tbody,.tm-t tr{display:block}.tm-t tr{display:grid;grid-template-columns:1fr auto;gap:2px 14px;padding:15px 20px;border-top:1px solid rgba(255,255,255,.09)}.tm-t tbody tr:first-child{border-top:0}
.tm-t tbody th,.tm-t td{padding:0;border:0}.tm-t td{grid-column:1/-1;font-size:15px}.tm-t td::before{content:attr(data-l) ": ";color:var(--m)}
.tm-t td.c{grid-area:1/2;align-self:center;text-align:right;font-size:17px}.tm-t td.c::before{content:none}
.tm-t.sv tr{grid-template-columns:1fr}.tm-t .net{display:none}
.tm-lins{gap:10px}.tm-ln__o{grid-template-columns:92px 1fr;gap:14px;padding:14px 14px 4px}.tm-ln__o img{width:92px;height:92px;aspect-ratio:1}.tm-ln__o p{margin-top:4px;font-size:15px;line-height:1.4}
.tm-ln__c{flex-direction:row;justify-content:space-between;align-items:center;padding:6px 14px 12px 120px;border:0}.tm-ln__c .tm-pr{font-size:21px;text-align:left}.tm-ln__c .tm-pr small{display:block}.tm-ln__c .tm-b{white-space:nowrap;flex:none;min-height:44px;padding:0;border:0;font-size:15px;text-decoration:underline;text-decoration-color:#10b9a0;text-underline-offset:5px}}
@media (min-width:640px){.tm{--h:18.75vw}.tm-bb{flex-direction:row;flex-wrap:wrap}.tm-3{grid-template-columns:repeat(3,1fr)}.tm-k{grid-template-columns:repeat(2,1fr)}.tm-2{grid-template-columns:repeat(2,1fr)}.tm-2:not(.tm-2--3)>li:last-child:nth-child(odd){grid-column:1/-1}
.tm-ln__o{grid-template-columns:200px 1fr;align-items:center}.tm-ln__o img{aspect-ratio:1}.tm-dl>div{grid-template-columns:220px 1fr;gap:20px}}
.tm[data-tm=magnitoly][style]>.tm-w>:first-child{margin-top:0}
@media (min-width:960px){.tm{--h:12.5vw;padding-bottom:110px}.tm[data-tm=magnitoly]:not([style]){padding-bottom:100px}.tm-s{margin-top:120px}.tm h1{font-size:40px}.tm h2{font-size:32px}.tm h3{font-size:22px}
.tm-hero{min-height:480px;justify-content:center}.tm-hero>img{position:absolute;inset:0 0 0 auto;width:57%;height:100%;aspect-ratio:auto;object-position:70% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 6%,rgba(0,0,0,.4) 30%,#000 56%);mask-image:linear-gradient(90deg,transparent 6%,rgba(0,0,0,.4) 30%,#000 56%)}
.tm-hero>div{width:58%;padding:44px 0 44px 40px}.tm-hero p{max-width:25em;font-size:17px}
.tm-k{grid-template-columns:repeat(3,1fr)}.tm-k--4{grid-template-columns:repeat(4,1fr)}.tm-k--2{grid-template-columns:repeat(2,1fr)}
.tm-2--3{grid-template-columns:repeat(3,1fr)}.tm-k--1{grid-template-columns:1fr}.tm-k--1 .tm-rb{flex-direction:row}.tm-k--1 .tm-ff{flex:0 0 56%}.tm-k--1 .tm-rb>div:last-child{justify-content:center;padding:36px 40px}.tm-k--1 .tm-rb b{margin-top:0}
.tm-k--5{grid-template-columns:repeat(6,1fr)}.tm-k--5>*{grid-column:span 2}.tm-k--5>:nth-child(n+4){grid-column:span 3}.tm-k--5>:nth-child(n+4)>img{aspect-ratio:2/1}
.tm-ln{grid-template-columns:minmax(0,1fr) 364px}.tm-ln__o{padding:24px;gap:30px;grid-template-columns:172px 1fr}.tm-ln__c{border:0;border-left:1px dashed #4a4e5c;padding:24px}
.tm-cta{grid-template-columns:1fr auto;align-items:center;gap:40px;padding:36px 40px}.tm-w>.tm-cta{margin-top:120px}
.tm-us{grid-template-columns:1fr 1fr}.tm-us>div{padding:44px 40px}}
@media (min-width:1200px){.tm{--h:10vw}}
"""


def sec(i, zag, telo, vstup=''):
    v = f'<p class="tm-i">{tip(vstup)}</p>' if vstup else ''
    return f'<section class="tm-s" id="{i}" aria-labelledby="{i}-h"><h2 id="{i}-h">{tip(zag)}</h2>{v}{telo}</section>'


CENA = '#popup:tmcena'   # окно «Узнать точную стоимость», делает sobrat.okna()
# Окно со скидкой: через 15 секунд и при уходе (мышь за верх окна, на телефоне – возврат на вкладку). Каждое один раз за визит, не поверх формы и не после заявки.
OKNO_JS = """(function(){var K='tm-skidka-',t0=Date.now(),L=function(k,v){try{if(v)sessionStorage.setItem(K+k,v);return sessionStorage.getItem(K+k)}catch(e){return v||window[K+k]}finally{if(v)window[K+k]=v}};
function pok(k){if(L(k)||L('ok'))return true;var a=document.activeElement;if(document.querySelector('.t-popup_show')||a&&/INPUT|TEXTAREA|SELECT/.test(a.tagName))return false;L(k,'1');document.getElementById('tm-skidka').click();return true}
function taymer(){if(!document.hidden&&pok('t'))return;setTimeout(taymer,4000)}setTimeout(taymer,15000);
function uhod(){if(Date.now()-t0>5000)pok('u')}
document.documentElement.addEventListener('mouseleave',function(e){if(e.clientY<=0)uhod()});
var u=false;document.addEventListener('visibilitychange',function(){if(document.hidden)u=true;else if(u){u=false;setTimeout(uhod,600)}});
window.addEventListener('tildaform:aftersuccess',function(){L('ok','1')},true)})()"""


def cta(zag, txt, kn):
    return f'<aside class="tm-cta tm-c"><div><h3>{tip(zag)}</h3><p>{tip(txt)}</p></div><a class="tm-b" href="{CENA}">{kn}</a></aside>'


def knopki(a, b):
    return f'<div class="tm-bb"><a class="tm-b" href="{CENA}">{a}</a><a class="tm-b tm-b--t" href="{S.TG}" target="_blank" rel="noopener">{b}</a></div>'


def hero(p, foto, alt, fk=''):
    kr = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(n)}</a></li>' if u else f'<li aria-current="page">{e(n)}</li>' for n, u in p['kroshki'])
    # geroy_y – сдвиг кадра по высоте в %, когда экран Teyes у верхнего края фото и срезается
    sdvig = f' style="object-position:70% {p["geroy_y"]}%"' if 'geroy_y' in p else ''
    return (f'<nav aria-label="Хлебные крошки"><ol class="tm-kr">{kr}</ol></nav><section class="tm-hero tm-c" aria-labelledby="tm-h1"><img src="{B}{FOTO}{foto}.webp" width="1280" height="960" fetchpriority="high" decoding="async" alt="{e(alt)}"{sdvig}>'
            f'<div><h1 id="tm-h1">{tip(p["h1"])}</h1><p>{tip(p["lead"])}</p>{fk}{knopki("Узнать точную стоимость", "Прислать фото панели")}</div></section>')


def tri(st):
    return '<ul class="tm-3">' + ''.join(f'<li class="tm-c"><b>{a}</b><span>{b}</span></li>' for a, b in st) + '</ul>'


def korotko(pary):
    return '<dl class="tm-dl tm-c">' + ''.join(f'<div><dt>{tip(a)}</dt><dd>{tip(b[:1].upper() + b[1:])}</dd></div>' for a, b in pary) + '</dl>'


def kuzova(ks, alt={}, kl=None):
    """ks: ссылка, фото, машина с маркой, имя, годы, коротко, цена – карточка как в блоке «Услуги установочного центра». alt – подписи кадров, на которых не магнитола; kl – сетка, если не по числу карточек."""
    li = ''.join(f'<a class="tm-kz tm-c" href="{B}{u}"><div><h3>{n}<small>{g}</small></h3>{STRELKA}</div><img src="{B}{FOTO}{f}.webp" width="720" height="450" loading="lazy" decoding="async" alt="{alt.get(f) or ("Экраны Teyes в шоуруме" if f == "s-shourum" else f"Магнитола Teyes на {a}")}"><p>{tip(k)}</p><span class="tm-pr">от{NB}{rub(c)}</span></a>' for u, f, a, n, g, k, c in ks)
    return f'<div class="tm-k tm-k--m tm-k--{kl or len(ks)}">{li}</div>'


def linejki(ls, im):
    """ls: имя, фото, заголовок, текст, цена, ссылка – строка как в блоке «Стоимость установки»."""
    out = ''
    for n, f, z, t, c, u in ls:
        niz = f'<span class="tm-pr">от{NB}{rub(c)}</span><a class="tm-b tm-b--t" href="{B}{u}">В магазин</a>' if c else f'<span class="tm-pr"><small>Цену уточним по фото панели</small></span><a class="tm-b tm-b--t" href="{S.TG}" target="_blank" rel="noopener">Прислать фото</a>'
        out += (f'<article class="tm-ln tm-c"><div class="tm-ln__o"><img src="{B}{f}" width="720" height="720" loading="lazy" decoding="async" alt="Магнитола {e(n)} для {e(im)}"><div><h3>{n}</h3><p>{tip(z)}. {tip(t)}</p></div></div>'
                f'<div class="tm-ln__c">{niz}</div></article>')
    return f'<div class="tm-lins">{out}</div>'


def tablica(head, trs, n=14, kl=''):
    h = '<thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in head) + '</tr></thead>'
    t = lambda r: f'<div class="tm-t tm-c{kl}"><table>{h}<tbody>{"".join(r)}</tbody></table></div>'
    if len(trs) <= n + 2:
        return t(trs)
    return t(trs[:n]) + f'<details class="tm-m"><summary>Показать ещё {len(trs) - n}</summary>{t(trs[n:])}</details>'


def dva(xs):
    return f'<ul class="tm-2{" tm-2--3" if len(xs) == 3 else ""}">' + ''.join(f'<li class="tm-c"><h3>{tip(x["h"])}</h3><p>{tip(x["p"])}</p></li>' for x in xs) + '</ul>'


def raboty(rs):
    def odna(r):
        ff = ''.join(f'<figure><img src="{B}{FOTO}{f}.webp" width="1280" height="960" loading="lazy" decoding="async" alt="{e(a)}"><figcaption>{c}</figcaption></figure>' for f, a, c in r['foto'])
        t = f'<div class="tm-ff">{ff}</div><div><h3>{tip(r["h"])}</h3><p>{tip(r["p"])}</p>'
        if not r.get('put'):   # работа без своей страницы: фото есть, ссылки нет
            return f'<div class="tm-rb tm-c">{t}</div></div>'
        return f'<a class="tm-rb tm-c" href="{B}{r["put"]}">{t}<b>Подробнее →</b></div></a>'
    return f'<div class="tm-k tm-k--{ {4: 2, 5: 5}.get(len(rs), min(len(rs), 3)) }">{"".join(map(odna, rs))}</div>'


def ustanovka(foto, alt):
    sh = ('Сверяем рамку и разъёмы с вашей панелью', 'Снимаем штатную магнитолу', 'Подключаем питание, звук и CAN-адаптер', 'Ставим экран в рамку, проверяем посадку', 'Настраиваем кнопки руля, камеру и звук', 'Показываем, как пользоваться')
    return (f'<section class="tm-s tm-us tm-c" id="tm-ustanovka" aria-labelledby="tm-u-h"><div><h2 id="tm-u-h">Как проходит установка</h2><ol>' + ''.join(f'<li>{tip(x)}</li>' for x in sh)
            + f'</ol><div class="tm-bb"><a class="tm-b" href="{CENA}">Записаться на установку</a></div></div><img src="{B}{FOTO}{foto}.webp" width="1280" height="964" loading="lazy" decoding="async" alt="{e(alt)}"></section>')


def faq(qs):
    return sec('tm-faq', 'Частые вопросы', '<div class="tm-q">' + ''.join(f'<details class="tm-c" name="tm-faq"><summary>{tip(x["q"])}</summary><p>{tip(x["a"])}</p></details>' for x in qs) + '</div>')


def ssylki(ch):
    return '<ul class="tm-ch" aria-label="Ещё по теме">' + ''.join(f'<li><a href="{B}{u}/">{n}</a></li>' for n, u in ch) + '</ul>'


def alt_formy(s):
    """Картинки формы подбора пришли из Tilda с пустым alt – подписываем по тому, что на них."""
    for f, a in {'Group_793_1': 'Кусачки для работы с проводкой магнитолы', 'Group_792_2': 'Магнитола Teyes с главным экраном', 'Group_784': 'Зачищенные провода для подключения магнитолы'}.items():
        s = re.sub(rf"(<img\b[^>]*{f}\.[^>]*?\balt=)(''|\"\")", lambda m: f'{m[1]}"{a}"', s)
    return s
