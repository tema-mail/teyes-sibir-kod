#!/bin/sh
# Полный пересбор копии teyes-sibir.ru: страницы → ресурсы → сжатие картинок → сборка public/
# → снимок каталогов и лент (сам собирает копию без него) → докачка обложек постов из лент
# → данные мега-меню → товары и страницы на коде (site/, Astro) → сборка копии с ними → проверка.
# Повторный запуск докачивает только недостающее; ./run.sh --fresh – заново скачать HTML страниц.
set -e
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || { python3 -m venv .venv && .venv/bin/pip install -q Pillow; }
PY=.venv/bin/python
$PY scripts/pages.py "$@"
$PY scripts/assets.py
$PY scripts/images.py
$PY scripts/store.py
$PY scripts/assets.py
$PY scripts/images.py
$PY scripts/menu.py
$PY scripts/products.py
(cd site && npm ci --no-audit --no-fund && npm run build)
$PY scripts/build.py
(cd scripts/signalizacii && ../../$PY sobrat.py)  # страницы «сигнализация с автозапуском» и вставки на двух старых страницах
$PY scripts/strip_whatsapp.py  # снятие с Tilda возвращает WhatsApp, владелец 07.11.2026: не нужен нигде
$PY scripts/dedupe_styles.py  # одинаковые стили страниц Tilda – в общие файлы (лимит Pages 1 ГБ)
$PY scripts/verify.py
