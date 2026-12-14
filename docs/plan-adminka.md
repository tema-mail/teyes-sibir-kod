# План: максимальная админка TEYES Sibir (14.12.2026)

Слово владельца 14.12: «админка нужна максимальная на тиайс, поднимай». Максимальная = все разделы открыты
(сверх базового ЛК 11.11), кроме «Точки А» (не ставим никогда, 11.12). Скилл admin-builder.

## Что есть (разведка 14.12)

- Тип – магазин без эквайринга: 5 184 товара, 65 разделов, корзина/заказ/запись → приёмник форм Tilda (Telegram, почта)
  + копия в `https://admin.teyes-sibir.ru/api/leads` (site/src/lib/forms.ts).
- Кабинет 1 – `/admin/` на копии Pages (site/src/pages/admin, islands/admin): товары (редактор, сохранение коммитом
  через GitHub API), заявки/метрика/позиции – ходят в admin.teyes-sibir.ru. В боевой сборке вырезан (boevaya.py WHOLE).
- Кабинет 2 – SEO-админка `~/Documents/teyes-seo-admin` (Astro+Preact, FastAPI, SQLite) на FirstVDS
  (/opt/teyes-seo-admin, api+worker healthy, блок Caddy уже на admin.teyes-sibir.ru). DNS admin → мёртвый Beget
  45.12.72.227: копии заявок теряются, кабинет снаружи не открыть.
- Ключи: Метрика 99532918 – 200 (edit); Вебмастер – 200 (хост есть); GSC – 200, siteRestrictedUser (чтение).

## Решение

Один кабинет на `admin.teyes-sibir.ru` (правило 28.10 – кабинет на поддомене), основа – SEO-админка (уже сервер,
пароль, заявки, метрика, позиции). `/admin/` на копии Pages и `teyes-sibir.ru/admin` – 301 на admin.teyes-sibir.ru.
Товары по-прежнему коммитом в репо (данные сайта публичные), выкладка в бой – GitHub Actions (сборка не на сервере,
правило 07.12), заявки и аналитика – только на сервере.

## Шаги (≤3 файла кода на шаг, файл ≤800 строк, коммит и проверка после каждого)

Фронт кабинета – `~/Documents/teyes-seo-admin/web` (Astro, страницы index/demand/review/visibility), бэкенд –
`backend/seo_admin` (FastAPI, leads.py, positions.py, reports_metrika.py, worker.py). Файлы шага уточняются
чтением кода в начале шага; шаг, где выходит больше 3 файлов, режется на а/б.

| № | Шаг | Файлы | Проверка |
|---|---|---|---|
| 1 | DNS admin.teyes-sibir.ru → 168.113.179.49 | зона reg.ru (`regru.py zamena`) | `/api/health` = 401; вход владельца и СВЕРХ – 200 |
| 2а | karta.csv в репо | data/karta.csv (копия), scripts/boevaya.py, scripts/pereezd_sverka.py – путь KARTA | boevaya.py собирает то же (diff redirects.map пустой) |
| 2б | Автовыкладка в бой | .github/workflows/boy.yml (новый; на push в main по site/**, public/**, scripts/boevaya.py; pages.yml не трогаем – свой путь), deploy/install.sh (режим без Caddy/nginx для Actions) | правка товара → ≤10 мин на teyes-sibir.ru; ключ – отдельный ed25519 только для выкладки: приватный – секрет BOY_SSH_KEY, копия – ~/.config/teyes-sibir/boy_ed25519; сборка в Actions (правило 07.12 – не на сервере) |
| 3а | Кабинет отдаёт админку сайта: `/admin/` (Elite Rose: шапка, вкладки, Товары, Заявки, Позиции) из сборки сайта – вторым каталогом статики за тем же входом; чужой адрес (/img, /store, /assets) – 302 на teyes-sibir.ru | кабинет: backend/seo_admin/site_ui.py (новый), api.py, deploy/compose.yml (+ тест) | без входа 401; с входом /admin/products/ 200; /img/… → 302 на сайт |
| 3б | Actions кладёт `site/dist/admin` + `_astro` в incoming/admin-ui, ворота публикуют их в /opt/teyes-sibir-site/admin-ui/<дата> (current – ссылка) | .github/workflows/boy.yml, deploy/boy-gate.sh | правка товара → админка и сайт обновились одним прогоном |
| 3в | Статус «Сайт обновляется» в редакторе – по прогону boy.yml (бой), а не pages.yml; порядок товаров в разделе и во «Все товары» (↑ ↓, «Наверх», «Сохранить порядок» одним коммитом; эталон alex-krown e46b327, 7268d1c); admin-reference-check против Elite Rose | site/src/islands/admin/gh.ts, ProductsAdmin.tsx | сохранение → коммит → бой; видео с прогрессом |

**Поправка 14.12 (новый чат), шаг 3.** Было: переписать «Товары» в репо кабинета (JSX). Стало: кабинет отдаёт уже готовую
админку сайта (`site/src/pages/admin`, перенос Elite Rose; Товары с редактором и видео, Заявки и Позиции уже ходят
в API admin.teyes-sibir.ru). Почему: тот же эталон без второй копии кода; один вход кабинета (HTTP Basic + СВЕРХ)
закрывает и SEO-экраны, и админку сайта; сборка – в Actions вместе с боем (правило 07.12).
| 4а | Страницы по сущностям, сворачиваемые разделы (EV GROUPS), группа «Блог» | web/src/pages/pages.astro (новый), backend/seo_admin/pages.py (новый) | acceptance п.5 |
| 4б | Число страниц по сборке, «Цифры страницы» | scripts/schet-stranits.mjs (по образцу alex-krown), backend page_stats (перенос EV) | число = HTML сборки без admin |
| 5 | Заявки – доска EV: этапы + «Архив» в списке статусов, галочки, массовая смена, восстановление пачкой, CSV, карточка с «Входом», товар и категория, окно подтверждения удаления | backend/seo_admin/leads.py, web/src/pages/leads.astro, web/src/islands/Leads.tsx | заявка с сайта → в доске (после «да» на тестовую) |
| 6а | Метрика как у EV, живая: кэш – мгновенно, раз в сутки + «Обновить» с ходом | backend/seo_admin/reports_metrika.py, worker.py, web/src/pages/metrika.astro | цифры = API Метрики за ту же дату |
| 6б | Свой счётчик целевых действий (телефон, мессенджеры, формы) + товарный спрос | backend/seo_admin/events.py (новый, эталон EV events.py/own_counter.py), site/src/lib/attribution.ts | клик по телефону на сайте → +1 в кабинете |
| 7 | SEO-аналитика и Позиции открыты (Нейросети – только по слову 01.11; платный съём – кнопкой с окном и серверной проверкой 07.11), Фиды – проверка, Поведение (Лупа) | по разделу, ≤3 файла каждый | acceptance |
| 8 | Редактор сайта – новая вкладка | vendor/site-editor (новый, копия ~/Sites/site-editor), web/src/pages/editor.astro | правка текста → бой |
| 9 | Замок на весь кабинет, вход СВЕРХ + «Запомнить меня», «Настройки» (шестерёнка), «Рекомендации» – под замком (эталона нет), 301 со старых /admin/ | backend/seo_admin/auth.py, Caddy, nginx | proverka-vhoda.sh, запрос под СВЕРХ, строка в ~/Sites/sverh-admin/docs/inventar.md |
| 10 | Ночной бэкап базы кабинета, чистка длинного тире, приёмка admin-acceptor, отчёт с голосом | – | PASS по acceptance.md |

Решение владельца 14.12 «максимальная» (сверх базового ЛК 11.11) – строкой в admin-builder memory/rules.md.

## Поправка 14.12 (вечер): решения Артёма после первого показа кабинета

Артём: «админка должна быть не admin.teyes-sibir.ru/admin/, а admin.teyes-sibir.ru/»; «зачем ты ставишь доп. пароль на раздел
Метрика и каналы???»; «то, что у тебя сейчас там [в корне], я даже не понимаю, зачем это мне надо»; «сохрани вот эту страницу
/visibility/ – на её примере сделаем раздел во всех админках»; «там больше неправильного, чем правильного».

| Шаг | Что | Файлы | Проверка |
|---|---|---|---|
| К1 | Разделы без второго пароля: сервер – тот же адрес, что у страницы; запасной адрес ведёт себя как боевой | site/src/lib/cabinet.ts, islands/Metrika.tsx, admin/Leads.tsx, admin/Positions.tsx | на боевом и запасном адресе Метрика, Заявки, Позиции открываются без формы пароля |
| К2 | Кабинет в корне: ссылки без /admin/, вкладка «Видимость», адреса страниц – боевой сайт | site/src/layouts/Admin.astro, pages/admin/index.astro, boy.yml (PUBLIC_ADMIN_ROOT) | в сборке нет `href="/admin`, нет github.io |
| К3 | Сервер отдаёт разделы из корня, /admin/... → 301 в корень, /visibility/ на месте, старая главная не показывается | teyes-seo-admin backend/seo_admin/site_ui.py | curl: / = «Страницы сайта», /products/ 200, /admin/products/ 301, /visibility/ 200, без входа 401 |
| К4 | Сверка каждого раздела с эталоном (admin-reference-check) – список расхождений Артёму | – | таблица «раздел – эталон – чего нет – что лишнее» |

Экраны /demand/ и /review/ остаются по своим адресам без вкладок (ими пользуются сбор и разбор семантики), до слова Артёма.
Показывать кабинет Артёму – только после К4 и приёмки admin-acceptor.

## Переделка по EV (Артём 14.12, вечер)

Артём: «где возможность удаления и архивирования заявок в ЛК? Посмотри админку evolutioncarservice.ru/admin и по его подобию
переделывай раздел Метрика, добавляй раздел Поведение, раздел Позиции и Рекомендации, и раздел заявок посмотри – как нормально
там визуально, но функционально выглядит. Да и страницы тоже».

**Способ – перенос кода эталона, не рисование заново** (admin-builder, etalony.md «Как переносить»). Кабинет EV – Python stdlib,
сервер рисует HTML (~/Sites/ev-sibir/server, HEAD 5688e0c): admin.py (вкладки `_topbar`, list_page, board_page, архив и удаление
/admin/lead/archive|delete, массовая правка admin_bulk.py, карточка заявки admin_lead.py), metrika_view.py + metrika_report.py,
lupa_view.py (Поведение), positions_view.py + positions*.py, rekomendacii.py, page_seo.py + page_stats.py (Страницы и «Цифры
страницы»), locked_view.py. Кабинет TEYES тоже Python (FastAPI) – модули EV копируются в teyes-seo-admin `backend/seo_admin/ev/`
с подменой констант (SITE_URL, счётчик 94211307, цели, тексты про чужой бизнес) и отдаются сервером кабинета по своим адресам.
Данные – наши: заявки – таблица leads кабинета (у EV – lead_handler.py, схема своя: сделать тонкий слой совместимости, не менять
базу EV), Метрика – отчёт reports_metrika кабинета, Позиции – positions.py кабинета.

| Шаг | Раздел | Эталон EV | Что сделать | Проверка |
|---|---|---|---|---|
| Е1 | Заявки | admin.py list_page/board_page, admin_lead.py, admin_bulk.py | доска + список + «Архив» со счётчиком; карточка заявки с «Входом»; удаление внутри карточки окном «В архив / Удалить навсегда / Отмена» (etalony.md «Удаление и архив»); массовая смена этапа и восстановление пачкой; CSV; комментарии | admin-reference-check 1440/375; архив не удаляет строку; удаление – только POST владельца |
| Е2 | Метрика | metrika_view.py, metrika_report.py | вид EV целиком на отчёте кабинета; открывается мгновенно из кэша (правило 11.12) | сверка экранов EV и наш |
| Е3 | Поведение | lupa_view.py | окно Лупы; сайт и гостевой токен заводятся в Лупе (~/Sites/lupa), счётчик Лупы – в `<head>` сайта | окно открывается, визиты есть |
| Е4 | Позиции | positions_view.py, positions_js.py, positions_month.py | вид EV на данных positions кабинета (вкладка «Нейросети» – по слову, 01.11) | сверка экранов |
| Е5 | Рекомендации | rekomendacii.py | задачи недели на «да» | сверка экранов |
| Е6 | Страницы | admin.py pages + GROUPS, page_seo.py, page_stats.py | страницы по сущностям, сворачиваемые группы, карточка страницы с цифрами | сверка экранов |
| Е7 | Шапка | admin.py `_topbar` | вкладки как у EV (без «Точки А», 11.12), «Товары» – наш раздел, «Видимость» | все вкладки на всех экранах |
| Е7б | Товары | ALEX KROWN `~/Sites/alex-krown/src/v1/admin/` (HEAD 7ccb75f): ProductsAdmin.tsx, ProductEditor.tsx, save.ts, media.ts, UploadPopup.tsx, Progress.tsx, video-convert.ts, webp-vp8.ts, CsvImport.tsx; сервер сохранения docs/server/ak-save.py | Артём 14.12: «по товарам смотри стандарты и все фишки как у alex-krown.com/admin/products – фишки и функционал, что там делали, делай в TEYES». Перенести всё, чего у нас нет: сохранение без ключа GitHub под входом кабинета (2191c78 – у нас окно GhConnect просит ключ), порядок товаров в разделе и во «Все товары» (e46b327, 7268d1c), наличие «В наличии / Под заказ» (10db262), видео товара в любом формате → MP4, обложка-видео, видео среди фото ← → (2de196b, 033f097, e006ae9, 9eb780f), фото с iPhone → WebP VP8 (f9675c6), попап загрузки с процентами и «можно закрыть» (92506fb, cd2b956, d856960), «Открыть на сайте» на ЧПУ (3038ec9), «сайт обновится за 1–2 минуты» (36bb01c), экспорт CSV в браузере (f051d24), вкладки редактора Основное/Фото/Разделы/Варианты/Размеры и вес/SEO (0e30c8b), импорт CSV с предпросмотром (0a85cda). Сохранение у TEYES – сервер кабинета (FastAPI) вместо ak-save.py, коммит в репо → boy.yml; products.json 12,5 МБ не грузить целиком с raw.githubusercontent (отдавать с сервера кабинета) | admin-reference-check: экран товаров ALEX KROWN и наш на 1440/375, список фишек – каждая отмечена «есть / перенесена» |
| Е8 | Приёмка | – | admin-acceptor по acceptance.md, отчёт с голосом | PASS |

Каждый шаг – ≤3 файла кода, тесты, коммит, выкладка, сверка `admin-reference-check` с экраном EV (вход в EV – у Артёма/СВЕРХ).

### Е1 по шагам (14.12, после чтения кода EV 5688e0c)

Кабинет – FastAPI с входом окном браузера (HTTP Basic, роль owner); EV – свой сервер с входом по cookie. Вход, сессия и
форма входа EV не переносятся: страницы заявок встают под guard кабинета (тот же один вход, СВЕРХ – владелец).
Адреса – от корня, как у EV без /admin: `/leads/?view=board|list|archive&q=`, `/leads/lead?id=N`, POST `/leads/stage`,
`/leads/bulk`, `/leads/comment`, `/leads/archive`, `/leads/delete`, GET `/leads/export.csv`. Роутер – раньше mount статики,
поэтому /leads/ отдаёт сервер, а не остров Leads.tsx.

Данные TEYES вместо полей EV (схема leads кабинета не ломается, только добавляется):
- новые колонки `archived_at`, `updated_at` (ALTER TABLE, если нет) и таблица `lead_comments` (схема EV);
- этапы – свои 4 (`новая / в работе / выполнена / отказ`, CHECK в базе), ключ = значение в базе; «Записан» EV не вводим;
- смена этапа, архив и возврат дописывают строку в `history` (как PATCH /api/leads), удаление навсегда – DELETE строки и комментариев;
- карточка: Имя, Телефон, Почта, «Уже обращался» (EV same_phone); «Что хотел» – форма, страница заявки ссылкой на teyes-sibir.ru,
  товары с вариантом, допами, количеством, ценой и категорией, итог, комментарий клиента; «Откуда пришёл» – source и строки
  «Вход:» / «Метки:» из comment (так их пишет attribution.ts); визитов и времени на сайте у TEYES нет – строк нет (не выдумывать);
  «Служебное» – создана, изменена, история этапов;
- категория товара – из `admin/lead-categories.json` сборки сайта (slug раздела → название, id → раздел), как считал Leads.tsx.
- CSRF: формы EV шлют x-www-form-urlencoded – для POST /leads/* разрешено при Origin из SEO_ADMIN_ORIGINS (без Origin – отказ);
  остальной API по-прежнему только JSON.

| Шаг | Репо | Файлы кода | Что | Проверка |
|---|---|---|---|---|
| Е1а | кабинет | `seo_admin/ev/leads_store.py` (+тест) | миграция колонок и lead_comments; fetch/archive_count/fetch_lead/set_stage/add_comment/archive/delete/apply_bulk/export_csv/same_phone – код EV на базе кабинета | pytest: архив не удаляет строку, этап из пачки возвращает из архива, нечисловые id отброшены, CSV с BOM и архивными |
| Е1б | кабинет | `seo_admin/ev/leads_view.py`, `seo_admin/ev/lead_card.py` | PAGE_CSS EV (части заявок), _doc, _topbar с вкладками TEYES, _leads_tools, list_page, board_page + DND_JS, admin_bulk (CSS/JS/row/panel), archive_body, render карточки, _delete_block + ASK_JS | pytest рендера: экранирование имени, нет удаления в массовой панели |
| Е1в | кабинет | `seo_admin/ev/leads_routes.py`, `api.py`, `auth.py` (+тест) | роутер (только owner), CSRF для форм, include до mount | pytest: агент 403, без пароля 401, чужой Origin 403, удаление только POST; полный pytest |
| Е1г | сайт | `site/src/pages/admin/lead-categories.json.ts`; удалить `pages/admin/leads.astro`, `islands/admin/Leads.tsx` | категории товаров для кабинета; старый остров заявок убрать | сборка сайта, boy.yml зелёный |
| Е1д | – | – | выкладка кабинета deploy.sh (pamyat-servera.sh firstvds-msk 600), проверка на обоих адресах | vps-browser 1440/375: доска, список, архив, карточка, окно удаления; СВЕРХ 200; admin-reference-check с EV |

### Е2 по шагам (14.12, после чтения кода EV 5688e0c и кабинета 64557e0)

Что есть: сбор Метрики в кабинете уже портирован с EV (providers/metrika.py, providers/metrika_report.py, задание
worker `sync source=metrika` раз в день, таблица metrika_reports), но с EV от 14.10. Экран – остров сайта Metrika.tsx.
С тех пор EV добавил: «Целевые действия» = формы + звонки + мессенджеры (metrika_periods.ACTIONS), заявки из своей базы
(leads_from_db, leads_live, forms_db, first_lead), разбор действий по страницам (action_pages), в «Сравнении» поиск –
одна линия с заявками и периодом сравнения (metrika_report._search_series), страницы входа с заявками (_search_pages).

**Способ:** экран – код EV metrika_view.py + metrika_view_ind.py в `seo_admin/ev/` (вид и порядок блоков не меняем);
сбор – подтянуть providers кабинета к форме данных EV (функции EV на клиенте Metrika кабинета). Не переносим: свой
счётчик EV (events, own_counter – у TEYES его нет, блок «Входы – наш счётчик» EV сам не рисуется без данных),
Вебмастер ywm (у EV API не отвечает с 11.10, блок Яндекса стоит на фразах Метрики – так же и у нас; данные
Вебмастера кабинета из search_stats – отдельно по слову).

Подмена данных TEYES (правда для этого сайта):
- счётчик 99532918, цели: формы 356775667, звонки 357093507, мессенджеры 357560733 (ACTIONS EV); «Цели × источники» –
  пять целей TEYES, как сейчас (+ Яндекс Бизнес, покупка в корзине), порог источника – 10 визитов (EV);
- **формы до 14.12 в базе нет** (уходили в Tilda): формы за период = цель Метрики «Отправка формы» до дня первой
  заявки в базе + заявки из базы с этого дня (как EV own_counter.split: один день не считается дважды). В блоке
  «Заявки с форм» строка: «С 14.12 – из базы кабинета, раньше – цель Метрики». Сравнение заявок – как EV
  (leads_db_prev только если период сравнения после первой заявки);
- источник заявки – колонка `source` (сайт уже пишет «Яндекс поиск», «Прямой заход»…), пусто – «Неизвестно»;
- сайт ссылок – https://teyes-sibir.ru; мессенджеры Telegram и MAX у TEYES есть (site/src/lib/site.ts) – текст EV верен;
- кнопки управления (Обновить, вкладки, периоды) – цветом шапки кабинета (`--ui`, правило 11.12), не жёлтым/зелёным EV;
- «Обновить»: у EV сбор идёт в запросе; у нас – задание worker (POST ставит sync metrika без дублей, 303 назад,
  пока задание в очереди – «Обновляем, цифры придут через несколько минут» вместо кнопки).
- отчёт получает `"v": 2`; merge_previous не берёт блоки из отчёта другой версии; отчёт без v=2 экран показывает как
  «Данные в старом виде – нажмите «Обновить»» (иначе старая форма cmp series уронит рисование).

Блоки отчёта после Е2а–Е2б (то, что читает экран EV):
- `periods[k]` (неделя/месяц/квартал/год): summary (с `actions`), channels (визиты + lead/phone_click/messenger_click),
  series (starts/yandex/google/leads), pages, phrases, action_pages, heat, forms, leads_db, lead_goal_before, tz;
- `modes[k]` (yoy/mom/qoq/wow): summary now/prev (с `actions`), channels (+ prev_visits), series (now/leads/prev –
  EV _search_series), pages (entry с leads, lost, won – EV _search_pages), heat, action_pages, forms, leads_db,
  leads_db_prev, lead_goal_before, tz;
- верх: v=2, fetched_at, tz, counter, lag_days, first_lead, errors, gsc, gsc_periods, partial, stale; ywm_periods=None и
  ywm_error «Вебмастер в этом разделе не подключён» (EV рисует блок Яндекса по фразам Метрики); last_error – из
  таблицы metrika_reports (db.latest_metrika), его к отчёту добавляет роут.

Имена: из EV берутся metrika.leads_from_db, metrika.leads_live, metrika_report.first_lead_date,
metrika_periods.forms_db (по колонке source вместо referrer/utm); новые для TEYES – `forms_count` (цель до первой
заявки + база с её дня) и `split` (как own_counter.split EV, день запуска = день первой заявки в базе).
`ev/metrika_leads.py` зависит только от sqlite и таблицы leads (без импорта ev ↔ providers по кругу). Вызовы базы в
build – в try: ошибка sqlite → блок None и строка в errors, сбор Метрики не падает.

| Шаг | Репо | Файлы кода | Что | Проверка |
|---|---|---|---|---|
| Е2а | кабинет | `providers/metrika.py` (+тест) | ACTIONS EV; summary → `actions`; channels → по каждому действию + leads=сумма, порядок каналов EV; action_pages (EV _action_pages_metrika); heat – порог 10 | pytest на подставном fetch: цели суммируются по id, нейросети вычитаются из «Переходов», скрытые адреса в hidden; полный pytest; коммит |
| Е2б | кабинет | `providers/metrika_report.py`, `seo_admin/ev/metrika_leads.py`, `worker.py` (+тест) | блоки periods и modes по списку выше; worker передаёт conn в build; `v: 2`; merge_previous не берёт блоки и не ставит stale, если у прошлого отчёта v ≠ 2; `wc -l` ≤ 800, иначе сравнение (cmp_*) – отдельным модулем | pytest: граница split (день первой заявки не дважды; период целиком до – только цель, целиком после – только база); leads_db_prev = None, если сравнение раньше первой заявки; сбой sqlite не роняет build; v=1 не подмешивается; change-reviewer; коммит |
| Е2в | кабинет | `seo_admin/ev/metrika_view.py`, `seo_admin/ev/metrika_view_ind.py` | копии EV: адреса /metrika/, `--ui`, счётчик и сайт TEYES, заявки через metrika_leads, строка «С 14.12…», шапка `doc`/`topbar("metrika")` из ev/leads_view (TABS уже содержит metrika → /metrika/) | pytest рендера на отчёте, собранном build из подставного fetch (все ключи, которые читает экран): обе вкладки × все периоды и режимы без исключений; без ywm_* и без own; экранирование адресов и фраз; отчёт v≠2 → «нажмите Обновить»; пусто → «Данных пока нет»; коммит |
| Е2г | кабинет | `seo_admin/ev/metrika_routes.py`, `api.py` (+тест) | GET /metrika/ (owner) – HTML из db.latest_metrika + last_error без обращения к Метрике; POST /metrika/refresh – CSRF как формы заявок, задание без дублей, 303; include_router рядом с leads_routes (до mount) | pytest: 401 без пароля, 403 агенту и чужому Origin, второй POST не ставит второе задание; полный pytest; change-reviewer; коммит |
| Е2д | сайт | удалить `pages/admin/metrika.astro`, `islands/Metrika.tsx`, `styles/metrika.css` | старый остров (жил на /admin/metrika/; /admin/… уже 301 в корень → /metrika/ сервера); пункт меню Admin.astro остаётся до Е7 (ведёт через 301); строку про `/admin/metrika/` в CLAUDE.md сайта поправить | grep ссылок на удалённое; сборка; boy.yml зелёный; коммит |
| Е2е | – | – | снимок последнего отчёта (latest_metrika → файл на сервере) для отката → deploy-check → pamyat-servera.sh firstvds-msk 600 → deploy.sh deploy (с «да») → «Обновить» на живом → vps-browser 1440/375 обе вкладки, все режимы, оба адреса; /metrika/ на боевом отчёте < 300 мс; СВЕРХ 200; запись в docs/ИСТОРИЯ.md кабинета и sostoyanie.md | admin-reference-check с EV /admin/metrika (обе вкладки); admin-acceptor PASS |

Заметка к Е7: шапка и активные кнопки кабинета сейчас зелёные, как у EV (#005653), а правило 11.12 – «в цветах нашей
админки и сайта, не донора» (сайт TEYES тёмный). В Е2 цвет кнопок берётся из одной переменной `--ui`, в Е7 его меняем
вместе с шапкой.

## Блокеры

- Шаг 1 – смена DNS (нужно «да» владельца на запись в зону).
- Тестовая заявка («да» владельца) – для шага 5.
- GSC только чтение: отправка карты и индексация – полные права владельца ресурса.
- Рекомендации – эталона нет (modules.md: «замок, пока владелец не нарисует раздел»).
