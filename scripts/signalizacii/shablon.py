"""Вёрстка страниц «сигнализация с автозапуском»: блоки в стилях .tsb живой страницы /services/starline.

Страницы не про одну марку сигнализаций (Артём 26.12.2026): StarLine и Pandora рядом, S97 – совет.
Картинка с ценами – та, что нарисовал Артём, без изменений.
"""
import html, json, re

B = '/teyes-sibir-kod'          # так пишут адреса все страницы public/; boevaya.py снимает приставку
SITE = 'https://teyes-sibir.ru'
NB = '\u00a0'
CENA_USTANOVKI, CENA_SIGN = 12000, 15000   # Артём 26.12.2026: установка от 12 000, сигнализация от 15 000
FORMA = '#popup:zapisizpodvala'            # всплывающая форма записи, она есть на каждой странице
TG, TEL = 'https://t.me/teyesnsk', 'tel:+79954379266'
IMG = B + '/assets/signalizacii/signalizacii-s-avtozapuskom-ceny.webp'
e = html.escape


def rub(n):
    return f'{n:,}'.replace(',', NB) + NB + '₽'


def tip(s):  # неразрывный пробел после коротких слов
    s = e(s, quote=False)
    return re.sub(r'(?<![\w-])([А-Яа-яЁё]{1,2}) (?=\S)', lambda m: m.group(1) + NB, s)


KITS = [('E97 LoRa ECO', 18150), ('S97 GSM', 20650), ('S97 GPS', 25450), ('E97 GSM GPS', 30400)]
SRAV = [('Автозапуск и прогрев', [1, 1, 1, 1]), ('Брелок с экраном', [1, 0, 0, 1]), ('Управление с телефона', [0, 1, 1, 1]),
        ('Метка владельца', [0, 1, 1, 1]), ('Машина на карте (GPS)', [0, 0, 1, 1])]
PANDORA = [('VX-4G 3FD', 'запуск и охрана с телефона, две метки в комплекте'),
           ('UF 3810 FD', 'телефон и брелок с экраном'),
           ('DX-91 3FD LoRa', 'брелок с экраном, управление с телефона – дополнительная опция')]
OK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'

CSS = """
.tsb .sg-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.tsb .sg-t{max-width:1000px;margin-inline:auto;overflow:hidden}
.tsb .sg-t table{width:100%;border-collapse:collapse;font-size:var(--tsb-fs-small)}
.tsb .sg-t th,.tsb .sg-t td{padding:13px 16px;border-bottom:1px solid var(--tsb-line);text-align:left;color:var(--tsb-ink);vertical-align:top}
.tsb .sg-t thead th{font-weight:700;color:var(--tsb-ink-strong);background:var(--tsb-soft)}
.tsb .sg-t tbody th{font-weight:600}
.tsb .sg-t tbody tr:last-child>*{border-bottom:0}
.tsb .sg-t a{color:var(--tsb-blue);text-decoration:underline;text-underline-offset:3px}
.tsb .sg-y{font-weight:700;color:#0b7a4b}.tsb .sg-n{color:#b3261e}.tsb .sg-u{color:var(--tsb-muted)}
.tsb .sg-more{max-width:1000px;margin:var(--tsb-sp-4) auto 0}.tsb .sg-more>summary{cursor:pointer;padding:var(--tsb-sp-3) 0;font-weight:700;color:var(--tsb-blue)}
.tsb .sg-under{max-width:46rem;margin:var(--tsb-sp-5) auto 0;color:var(--tsb-body)}
.tsb .sg-pick{display:grid;gap:var(--tsb-sp-6);grid-template-columns:minmax(0,1fr);align-items:start}
.tsb .sg-poster{position:relative;display:block;width:100%;max-width:520px;margin-inline:auto;padding:0;border:0;border-radius:var(--tsb-r);overflow:hidden;background:#05070d;cursor:zoom-in}
.tsb .sg-poster img{display:block;width:100%;height:auto}
.tsb .sg-poster:focus-visible{outline:3px solid var(--tsb-blue);outline-offset:3px}
.tsb .sg-adv{padding:var(--tsb-sp-5);border-radius:var(--tsb-r);background:var(--tsb-sky-2)}
.tsb .sg-adv h3{font-size:var(--tsb-fs-card);color:var(--tsb-ink-strong)}
.tsb .sg-adv p{margin-top:var(--tsb-sp-2);color:var(--tsb-body)}
.tsb .sg-cmp{margin-top:var(--tsb-sp-5);overflow-x:auto}
.tsb .sg-cmp table{width:100%;min-width:480px;border-collapse:collapse;font-size:var(--tsb-fs-small)}
.tsb .sg-cmp th,.tsb .sg-cmp td{padding:10px 8px;border-bottom:1px solid var(--tsb-line);text-align:center;color:var(--tsb-ink)}
.tsb .sg-cmp tbody th{text-align:left;font-weight:600}
.tsb .sg-cmp .sg-best{background:var(--tsb-sky-2)}
.tsb .sg-cmp svg{display:inline-block;width:18px;height:18px;fill:none;stroke:var(--tsb-blue);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;vertical-align:middle}
.tsb .sg-cmp tr:last-child>*{border-bottom:0;font-weight:700;white-space:nowrap}
.tsb .sg-pan{margin-top:var(--tsb-sp-6)}
.tsb .sg-pan h3{font-size:var(--tsb-fs-card);color:var(--tsb-ink-strong)}
.tsb .sg-pan ul{display:grid;gap:var(--tsb-sp-2);margin:var(--tsb-sp-3) 0 0;padding:0;list-style:none}
.tsb .sg-pan li{padding-top:var(--tsb-sp-2);border-top:1px solid var(--tsb-line);color:var(--tsb-body)}
.tsb .sg-pan b{color:var(--tsb-ink-strong)}
.tsb .sg-marki{justify-content:center}
.tsb .sg-imp{display:grid;gap:var(--tsb-sp-5);grid-template-columns:minmax(0,1fr)}
.tsb .sg-imp article{padding:var(--tsb-sp-5)}
.tsb .sg-imp h3{font-size:var(--tsb-fs-card);color:var(--tsb-ink-strong)}
.tsb .sg-imp p{margin-top:var(--tsb-sp-2);color:var(--tsb-body)}
.sg-dlg{width:min(94vw,860px);max-width:none;max-height:94vh;padding:0;border:0;border-radius:14px;background:#05070d;overflow:auto}
.sg-dlg::backdrop{background:rgba(5,7,13,.78)}
.sg-dlg img{display:block;width:100%;height:auto}
.sg-dlg button{position:sticky;top:10px;float:right;z-index:2;width:44px;height:44px;margin:10px 10px -54px 0;border:0;border-radius:50%;background:#fff;color:#111;font-size:26px;line-height:44px;cursor:pointer}
@media (max-width:699px){
.tsb .sg-t thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.tsb .sg-t table,.tsb .sg-t tbody,.tsb .sg-t tr,.tsb .sg-t th,.tsb .sg-t td{display:block;width:auto}
.tsb .sg-t tr{padding:14px 16px;border-bottom:1px solid var(--tsb-line)}.tsb .sg-t tr:last-child{border-bottom:0}
.tsb .sg-t tbody th,.tsb .sg-t td{padding:2px 0;border:0}
.tsb .sg-t td::before{content:attr(data-l) ": ";color:var(--tsb-muted);font-weight:400}
.tsb .sg-t tbody th{margin-bottom:4px;font-size:1rem;color:var(--tsb-ink-strong)}}
@media (min-width:760px){.tsb .sg-imp{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:960px){.tsb .sg-pick{grid-template-columns:minmax(0,5fr) minmax(0,7fr)}}
"""

ST = {'есть': ('sg-y', 'Есть'), 'нет': ('sg-n', 'Нет'), 'зависит от версии': ('sg-u', 'Зависит от версии')}


def st(v, l):
    c, t = ST.get(v, ('sg-u', 'Проверяем по фото'))
    return f'<td data-l="{l}"><span class="{c}">{t}</span></td>'


def gody(a, b):
    return f'{a}' if a == b else f'с{NB}{a}' if b >= 2026 else f'{a}–{b}'


def ryad(vs):
    """Версии одного поколения с одинаковым ответом – одной строкой."""
    g = {}
    for v in vs:
        g.setdefault((v['model'], v['prav'], v['ot'], v['do']), []).append(v)
    out = []
    for (m, p, a, b), l in g.items():
        odna = len({(v['starline'], v['pandora']) for v in l}) == 1
        for v in ([l] if odna else [[x] for x in l]):
            z = [x for x in dict.fromkeys(x['zapusk'] for x in v) if x]
            mo = [x for x in dict.fromkeys(x['motor'] for x in v) if x]
            out.append(dict(model=m, prav=p, ot=a, do=b, zapusk=' или '.join(z).capitalize() or 'Уточняем по ключу',
                            motor=(', ' + ' и '.join(mo)) if mo and not (odna and '' in {x['motor'] for x in v}) else '',
                            starline=v[0]['starline'], pandora=v[0]['pandora']))
    return sorted(out, key=lambda r: (-r['do'], -r['ot'], r['model'], r['prav']))


def tablica_modeli(vs, marka):
    rows = ryad(vs)
    def tr(r):
        return (f'<tr><th scope="row">{e(marka)} {e(r["model"])}{", правый руль" if r["prav"] else ""}{e(r["motor"])}</th><td data-l="Годы">{gody(r["ot"], r["do"])}</td>'
                f'<td data-l="Чем заводится">{r["zapusk"]}</td>{st(r["starline"], "Обход у StarLine")}{st(r["pandora"], "Обход у Pandora")}</tr>')
    return _t(['Версия', 'Годы', 'Чем заводится', 'Обход у StarLine', 'Обход у Pandora'], [tr(r) for r in rows], 'версии')


def tablica_marki(ms, marka, ssylki):
    def key(m):
        return (m['model'] not in ssylki, -m['versiy'], m['model'])
    def tr(m):
        n = f'{e(marka)} {e(m["model"])}'
        n = f'<a href="{B}{ssylki[m["model"]]}/">{n}</a>' if m['model'] in ssylki else n
        return (f'<tr><th scope="row">{n}</th><td data-l="Годы">{gody(m["ot"], m["do"])}</td>'
                f'{st(m["starline"], "Обход у StarLine")}{st(m["pandora"], "Обход у Pandora")}</tr>')
    return _t(['Модель', 'Годы', 'Обход у StarLine', 'Обход у Pandora'], [tr(m) for m in sorted(ms, key=key)], 'модели')


def _t(head, trs, chto, n=10):
    h = '<thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in head) + '</tr></thead>'
    if len(trs) <= n + 2:
        return f'<div class="sg-t tsb-card"><table>{h}<tbody>{"".join(trs)}</tbody></table></div>'
    return (f'<div class="sg-t tsb-card"><table>{h}<tbody>{"".join(trs[:n])}</tbody></table></div><details class="sg-more"><summary>Показать остальные {chto}: {len(trs) - n}</summary>'
            f'<div class="sg-t tsb-card"><table>{h}<tbody>{"".join(trs[n:])}</tbody></table></div></details>')


def komplekty(zag, vstup, pan=True):
    """Картинка с ценами + чем отличаются комплекты + Pandora."""
    th = ''.join(f'<th scope="col"{" class=sg-best" if i == 1 else ""}>{k}</th>' for i, (k, _) in enumerate(KITS))
    da = f'<span class="sg-sr">есть</span>{OK}'
    tr = ''.join('<tr><th scope="row">' + n + '</th>' + ''.join(f'<td{" class=sg-best" if i == 1 else ""}>{da if v else "<span class=sg-sr>нет</span>–"}</td>' for i, v in enumerate(vs)) + '</tr>' for n, vs in SRAV)
    tr += '<tr><th scope="row">Комплект</th>' + ''.join(f'<td{" class=sg-best" if i == 1 else ""}>{rub(c)}</td>' for i, (_, c) in enumerate(KITS)) + '</tr>'
    li = ''.join(f'<li><b>{n}</b> – {tip(t)}.</li>' for n, t in PANDORA)
    blok = '' if not pan else f'''<div class="sg-pan"><h3>Или Pandora</h3><ul>{li}</ul><p class="tsb-note">{tip("Цену комплекта Pandora называем под вашу машину. Берём ту марку, у которой для вашего года есть обход иммобилайзера.")}</p></div>'''
    alt = 'Четыре комплекта сигнализации с автозапуском и цены: StarLine E97 LoRa ECO 18 150 ₽, S97 GSM 20 650 ₽, S97 GPS 25 450 ₽, E97 GSM GPS 30 400 ₽'
    return f'''<section class="tsb-sec" id="sg-komplekty" aria-labelledby="sg-k-h"><h2 class="tsb-title" id="sg-k-h">{tip(zag)}</h2><p class="tsb-intro">{tip(vstup)}</p>
<div class="sg-pick"><button class="sg-poster" type="button" data-sg-open aria-label="Увеличить картинку с ценами"><img src="{IMG}" width="1080" height="1350" loading="lazy" decoding="async" alt="{alt}"></button>
<div><div class="sg-adv"><h3>Советуем начать с{NB}S97</h3><p>{tip("Заводите и ставите на охрану с телефона с любого расстояния. Вместо брелока – метка: машина узнаёт хозяина сама. Нужно видеть машину на карте – берите S97 GPS, нужен ещё и брелок с экраном – E97 GSM GPS.")}</p></div>
<div class="sg-cmp" tabindex="0" role="region" aria-label="Чем отличаются комплекты StarLine"><table><thead><tr><th scope="col"><span class="sg-sr">Что умеет</span></th>{th}</tr></thead><tbody>{tr}</tbody></table></div>
{blok}</div></div></section>'''


def ceny():
    r = [('Сигнализация с автозапуском', 'Комплект оборудования', CENA_SIGN), ('Установка с автозапуском', 'Работа под вашу машину', CENA_USTANOVKI),
         ('Комплект с установкой', 'Сигнализация и работа вместе', CENA_SIGN + CENA_USTANOVKI)]
    li = ''.join(f'<li class="tsb-card"><b>от{NB}{rub(c)}</b><span>{n}</span></li>' for n, _, c in r)
    return f'<ul class="tsb-stats">{li}<li class="tsb-card"><b>12{NB}мес.</b><span>гарантия на установку, сама установка 4–6{NB}часов</span></li></ul>'


def faq(qs):
    return ('<section class="tsb-sec" id="tsb-faq" aria-labelledby="tsb-faq-h"><h2 class="tsb-title" id="tsb-faq-h">Частые вопросы</h2><div class="tsb-faq tsb-card">'
            + ''.join(f'<details name="tsb-faq"><summary>{tip(x["q"])}</summary><p>{tip(x["a"])}</p></details>' for x in qs) + '</div></section>')


def shema(put, imya, kroshki, qs):
    org = {"@type": "AutoRepair", "@id": SITE + "/#org", "name": "Teyes Sibir", "url": SITE + "/", "telephone": "+7 995 437-92-66",
           "address": {"@type": "PostalAddress", "streetAddress": "ул. Сухарная, 35 к13, пом. 110", "addressLocality": "Новосибирск", "postalCode": "630001", "addressCountry": "RU"},
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "11:00", "closes": "19:00"}]}
    of = lambda n, c: {"@type": "Offer", "name": n, "priceSpecification": {"@type": "PriceSpecification", "minPrice": c, "priceCurrency": "RUB"}}
    usl = {"@type": "Service", "@id": SITE + put + "#service", "name": imya, "serviceType": "Установка сигнализации с автозапуском", "provider": {"@id": SITE + "/#org"},
           "areaServed": {"@type": "City", "name": "Новосибирск"}, "url": SITE + put, "offers": [of("Установка сигнализации с автозапуском", CENA_USTANOVKI), of("Сигнализация с автозапуском, комплект", CENA_SIGN)]}
    kr = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or put)} for i, (n, u) in enumerate(kroshki)]}
    f = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in qs]}
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [org, usl, kr, f]}, ensure_ascii=False).replace('</', '<\\/') + '</script>'


DLG = f'''<dialog class="sg-dlg" aria-label="Комплекты и цены"><button type="button" aria-label="Закрыть">×</button><img data-src="{IMG.replace('.webp', '-2x.webp')}" width="1728" height="2160" alt="Комплекты сигнализаций с автозапуском и цены крупно"></dialog>
<script>(function(){{var d=document.querySelector('.sg-dlg'),i=d.querySelector('img');document.querySelectorAll('[data-sg-open]').forEach(function(b){{b.addEventListener('click',function(){{if(!i.src)i.src=i.dataset.src;d.showModal()}})}});d.addEventListener('click',function(ev){{if(ev.target===d||ev.target.tagName==='BUTTON')d.close()}})}})()</script>'''


def stranitsa(css, p):
    """p: put, h1, lead, kroshki, vstavki (html между ценами и комплектами), kompl_zag, kompl_vstup, vazhno_zag, vazhno, faq, chips, imya, zapis"""
    kr = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(n)}</a></li>' if u else f'<li aria-current="page">{e(n)}</li>' for n, u in p['kroshki'])
    imp = ''.join(f'<article class="tsb-card"><h3>{tip(x["h"])}</h3><p>{tip(x["p"])}</p></article>' for x in p['vazhno'])
    chips = ''.join(f'<li><a href="{B}{u.rstrip("/")}/">{e(n)}</a></li>' for n, u in p['chips'])
    return f'''<div class="tsb" data-tsb-ver="signalizacii"><style>{css}{CSS}</style>
<section class="tsb-hero" aria-labelledby="tsb-h1"><img class="tsb-hero__bg" src="{B}/assets/tild3064-3638-4363-b134-393339663166/Group_1171274913.webp" width="1680" height="699" fetchpriority="high" decoding="async" alt="Мастер подключает сигнализацию с автозапуском к проводке автомобиля"><div class="tsb-hero__tint"></div>
<div class="tsb-wrap tsb-hero__content"><nav aria-label="Хлебные крошки"><ol class="tsb-crumbs">{kr}</ol></nav><h1 id="tsb-h1">{tip(p["h1"])}</h1><p class="tsb-hero__lead">{tip(p["lead"])}</p>
<div class="tsb-actions"><a class="tsb-btn" href="{FORMA}">Рассчитать на мою машину</a><a class="tsb-btn tsb-btn--light" href="{TG}" target="_blank" rel="noopener">Спросить в Telegram</a></div></div></section>
<div class="tsb-wrap"><section class="tsb-sec" id="tsb-price" aria-labelledby="sg-c-h"><h2 class="tsb-title" id="sg-c-h">{tip(p["ceny_zag"])}</h2>{ceny()}<p class="tsb-note">{tip("Цены «от»: итог зависит от года, ключа и комплекта. Сумму называем до приезда, по модели и фото ключа.")}</p></section>
{p["vstavki"]}
{komplekty(p["kompl_zag"], p["kompl_vstup"])}
<section class="tsb-sec" aria-labelledby="sg-v-h"><h2 class="tsb-title" id="sg-v-h">{tip(p["vazhno_zag"])}</h2><div class="sg-imp">{imp}</div></section></div>
<section class="tsb-band tsb-sec" aria-labelledby="tsb-incl-h"><div class="tsb-wrap tsb-band__in"><div><h2 id="tsb-incl-h">Что входит в{NB}установку</h2><ul class="tsb-checks"><li>Демонтаж старой сигнализации</li><li>Скрытый монтаж центрального блока</li><li>Датчики из комплекта и сирена</li><li>Замки дверей и блокировка двигателя</li><li>Настройка автозапуска и приложения</li><li>Показываем, как управлять прогревом</li></ul></div><img class="tsb-band__media" src="{B}/assets/tild3638-3964-4866-a638-373536333338/hidden_mount_dash.webp" width="1140" height="766" loading="lazy" decoding="async" alt="Блок сигнализации спрятан в нише над рулевой колонкой"></div></section>
<div class="tsb-wrap">{faq(p["faq"])}
<section class="tsb-sec" id="tsb-cta" aria-labelledby="tsb-cta-h"><div class="tsb-contact tsb-card"><h2 id="tsb-cta-h">{tip(p["zapis"])}</h2><p class="tsb-contact__lead">{tip("Пришлите год, фото ключа с двух сторон и напишите, где машина ночует. Ответим, какой комплект подойдёт, сколько он стоит с установкой и когда можно приехать.")}</p>
<dl class="tsb-dl"><div><dt>Адрес</dt><dd>Новосибирск, ул. Сухарная 35, корпус 13, 1{NB}этаж, помещение 110</dd></div><div><dt>Время работы</dt><dd>пн–пт с{NB}11:00 до{NB}19:00, сб–вс выходной</dd></div><div><dt>Оплата</dt><dd>Долями от{NB}Т-Банка, карта, Яндекс Пэй и{NB}Сплит, наличные</dd></div></dl>
<div class="tsb-actions"><a class="tsb-btn" href="{FORMA}">Записаться на установку</a><a class="tsb-btn tsb-btn--line" href="{TEL}">+7 (995) 437-92-66</a></div></div><ul class="tsb-chips" aria-label="Ещё по теме">{chips}</ul></section></div>
{DLG}{shema(p["put"], p["imya"], p["kroshki"], p["faq"])}</div>'''
