# План: единая админка TEYES Sibir по образцу ALEX KROWN (30.12.2026)

Артём 30.12: «По админке бери у Кроуна, как мы делали, и делай для Тиайс такую же крутую, только расширенную. По дизайну
к сайту Тиайса приводи». Без промокодов. Одна админка – admin.teyes-sibir.ru, один вход. Эталон (только читать) –
~/Sites/alex-krown-edinaya, ветка edinaya-adminka.

| Раздел меню | Адрес | Эталон | Данные |
|---|---|---|---|
| Страницы, Товары, Заявки, Метрика, Позиции, Рекомендации, Видимость, Спрос и сбор | как сейчас | уже есть | не меняются |
| Продажи | /sales/ | src/components/admin/KrownSalesDash.astro | GET /api/shop/sales кабинета |
| Заказы, Клиенты, Приведи друга | /shop/orders/, /shop/clients/, /shop/friends/ | src/components/admin/ShopFrame.astro | фрейм https://shop.teyes-sibir.ru |
| Баллы и статусы | /shop/loyalty/ | src/v1/admin/BonusAdmin.tsx | site/src/data/loyalty.json, коммит через gh.ts |

Шаги (каждый – свой коммит, до 3 файлов кода):
1. Движок (~/Sites/shop-modules-teyes, ветка teyes): страница внутри фрейма – класс `embed` на html, своя шапка скрыта
   (apps/admin/src/app/Shell.tsx, apps/admin/src/styles/admin.css). Вне фрейма – как было.
2. Кабинет (~/Documents/teyes-seo-admin): модуль backend/seo_admin/shop.py – POST /api/shop/ticket (одноразовый билет на 30 с),
   GET /sso (публичный, только на хосте shop.teyes-sibir.ru: билет → вход в API магазина → cookie магазина и 303 на раздел),
   GET /api/shop/sales; подключение в backend/seo_admin/api.py; тест backend/tests/test_shop.py.
3. Кабинет: цвета TEYES вместо зелёного #005653 – backend/seo_admin/shell.py и модули ev/ (lead_card, leads_view, metrika_view, table_tools).
4. Сайт: каркас – site/src/components/admin/AdminShell.astro + site/src/styles/admin-shell.css, подключение в
   site/src/layouts/Admin.astro. Блок остаётся одним `<nav class="topnav">`, все правила CSS содержат `.topnav`: так его целиком
   берёт backend/seo_admin/shell.py для «Заявок», «Метрики» и экранов SEO.
5. Сайт: ShopFrame.astro и страницы site/src/pages/admin/shop/[tab].astro.
6. Сайт: «Продажи» – site/src/components/admin/SalesDash.astro, site/src/pages/admin/sales.astro.
7. Сайт: «Баллы и статусы» – site/src/islands/admin/BonusAdmin.tsx, site/src/pages/admin/shop/loyalty.astro;
   deploy/stend/magazin/setka.sh – правила программы пишутся в магазин, когда loyalty.json изменился.
8. Сайт: цвета TEYES в site/src/styles/admin.css и site/src/styles/positions.css.
9. Сервер: Caddy – `/sso` на shop.teyes-sibir.ru → teyes-seo-admin:8080, frame-ancestors https://admin.teyes-sibir.ru
   (deploy/boy/magazin/teyes-shop.caddy); пароль владельца магазина – в secrets/api.env кабинета (SHOP_SSO).
10. Выкладка: движок → стенд → бой; кабинет; сайт. Проверка: агенты admin-reference-check и admin-acceptor, входы СВЕРХ.

Вход: владелец кабинета `artem` входит в магазин как owner@teyes-sibir.ru (пароль – на сервере), СВЕРХ – со своим паролем
из того же входа, на диск не пишется; роль agent в магазин не входит. Запасной адрес кабинета (nip.io) – другой сайт для
браузера, cookie магазина там не работает: вместо фрейма – ссылка.
