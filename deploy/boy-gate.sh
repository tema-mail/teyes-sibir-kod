#!/bin/bash
# Ворота ключа автовыкладки teyes-sibir.ru (GitHub Actions .github/workflows/boy.yml → сервер FirstVDS).
# Ключ Actions в /root/.ssh/authorized_keys стоит так (ставится один раз, см. docs/sostoyanie.md 14.12):
#   restrict,command="/opt/teyes-sibir-site/boy-gate.sh" ssh-ed25519 AAAA… teyes-sibir-boy
# Этим ключом можно только: (1) rsync В /opt/teyes-sibir-site/incoming (rrsync, только запись);
# (2) команда release – новая выкладка из incoming жёсткими ссылками, переключение, проверка nginx, откат;
#     следом – админка сайта для кабинета (incoming/admin-ui → admin-ui/<дата>, current – ссылка).
# Никакой оболочки: CRM и магазины на этом же сервере ключу недоступны. Скрипт кладёт deploy/install.sh.
set -euo pipefail
BASE=/opt/teyes-sibir-site
IN=$BASE/incoming
REL=$BASE/releases

case "${SSH_ORIGINAL_COMMAND:-}" in
  "rsync --server"*)
    exec /usr/bin/rrsync -wo -munge "$IN"
    ;;
  release) ;;
  *)
    echo "ворота teyes-sibir: разрешены только rsync в incoming и release" >&2
    exit 1
    ;;
esac

exec 9>"$BASE/.boy.lock"
flock -n 9 || { echo "выкладка уже идёт" >&2; exit 1; }
[ -f "$IN/site/sitemap.xml" ] && [ -f "$IN/site/index.html" ] || { echo "в incoming/site нет сборки – стоп" >&2; exit 1; }
[ -s "$IN/map/redirects.map" ] || { echo "нет incoming/map/redirects.map – стоп" >&2; exit 1; }
FREE=$(df -Pm / | awk 'NR==2{print $4}')
(( FREE >= 1000 )) || { echo "на сервере меньше 1 ГБ свободно – стоп" >&2; exit 1; }

# Магазин (кабинет, корзина): каталог новой сборки – в боевой движок ДО переключения сайта, иначе на сайте уже новые цены,
# а заказ считается по старым. Не загрузился – стоп, на сайте остаётся прошлая выкладка. Правила программы setka.sh пишет
# только в первый раз, дальше их ведёт админка магазина. Нет incoming/magazin – сборка без кабинета, шаг пропускается.
if [ -s "$IN/magazin/catalog.json" ]; then
  [ -f /opt/teyes-shop/setka.sh ] || { echo "нет /opt/teyes-shop/setka.sh – deploy/boy/magazin/naruzhu.sh" >&2; exit 1; }
  SHOP_DIR=/opt/teyes-shop SHOP_API=teyes-shop-api timeout 300 sh /opt/teyes-shop/setka.sh "$IN/magazin" </dev/null \
    || { echo "каталог магазина не загружен – выкладка остановлена, на сайте прошлая версия" >&2; exit 1; }
fi

STAMP=$(date +%Y%m%d-%H%M%S)
PREV=$(readlink "$REL/current" || true)
# жёсткие ссылки: место занимают только изменённые файлы; rsync пишет новый файл рядом и переименовывает,
# поэтому следующая заливка в incoming прошлую выкладку не портит
cp -al "$IN/site" "$REL/$STAMP"
cp "$BASE/redirects.map" "$BASE/redirects.map.prev"
cat "$IN/map/redirects.map" > "$BASE/redirects.map"   # файл смонтирован в контейнер: пишем в тот же inode
ln -sfn "$STAMP" "$REL/current.new" && mv -Tf "$REL/current.new" "$REL/current"

if docker exec teyes-sibir-web nginx -t >/tmp/boy-nginx.log 2>&1; then
  docker exec teyes-sibir-web nginx -s reload
else
  cat "$BASE/redirects.map.prev" > "$BASE/redirects.map"
  [ -n "$PREV" ] && ln -sfn "$PREV" "$REL/current.new" && mv -Tf "$REL/current.new" "$REL/current"
  rm -rf "${REL:?}/$STAMP"
  docker exec teyes-sibir-web nginx -s reload || true
  echo "nginx -t не прошёл – возвращена прошлая выкладка $PREV" >&2
  tail -3 /tmp/boy-nginx.log >&2
  exit 1
fi
cd "$REL" && ls -1d 20* | sort | head -n -2 | xargs -r rm -rf   # две последние выкладки: текущая и откат
# админка сайта для кабинета admin.teyes-sibir.ru (site/dist/admin + _astro): отдаёт её site_ui.py кабинета за его входом
ADM=$BASE/admin-ui
if [ -f "$IN/admin-ui/admin/index.html" ]; then
  mkdir -p "$ADM" && cp -al "$IN/admin-ui" "$ADM/$STAMP"
  ln -sfn "$STAMP" "$ADM/current.new" && mv -Tf "$ADM/current.new" "$ADM/current"
  (cd "$ADM" && ls -1d 20* | sort | head -n -2 | xargs -r rm -rf)
fi
echo "выложено: $STAMP (прошлая $PREV), свободно $(df -Ph / | awk 'NR==2{print $4}')"
