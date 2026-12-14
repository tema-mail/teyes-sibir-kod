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

## Блокеры

- Шаг 1 – смена DNS (нужно «да» владельца на запись в зону).
- Тестовая заявка («да» владельца) – для шага 5.
- GSC только чтение: отправка карты и индексация – полные права владельца ресурса.
- Рекомендации – эталона нет (modules.md: «замок, пока владелец не нарисует раздел»).
