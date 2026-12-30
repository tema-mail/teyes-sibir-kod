#!/bin/zsh
# Выкладка боевой сборки teyes-sibir.ru на VPS FirstVDS Москва (повторный запуск безопасен).
# С 04.11.2026: Beget 45.12.72.227 лёг 02.11, сайт переехал на 168.113.179.49 (общий Caddy в контейнере caddy).
#   ./deploy/install.sh            – выложить boevoy/ + блоки teyes-sibir.ru и www (сайт в бою с 14.12.2026) и nip.io
#   DOMAIN=0 ./deploy/install.sh   – только проверочный адрес (СНИМЕТ домен с сервера – не запускать, пока сайт в бою)
# Сначала: cd site && PUBLIC_BASE=/ npm run build && cd .. && python3 scripts/boevaya.py
set -euo pipefail
HOST="root@168.113.179.49"
KEY="$HOME/.ssh/firstvds_msk_ed25519"
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../boevoy"
SSH=(ssh -i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes "$HOST")
STAMP=$(date +%Y%m%d-%H%M%S)
[ -f "$SRC/sitemap.xml" ] || { echo "нет boevoy/ – сначала scripts/boevaya.py" >&2; exit 1; }

# 1. Место: на сервере живут CRM и магазины – после выкладки должно остаться не меньше 500 МБ.
# Повторная выкладка кладёт новыми только изменённые файлы (остальное – жёсткие ссылки на прошлую): считаем их.
"${SSH[@]}" "mkdir -p /opt/teyes-sibir-site/releases"
PREV=$("${SSH[@]}" "readlink /opt/teyes-sibir-site/releases/current || true")
if [ -n "$PREV" ]; then
  NEED=$(rsync -anc --out-format='%l' -e "ssh -i $KEY -o IdentitiesOnly=yes" "$SRC/" "$HOST:/opt/teyes-sibir-site/releases/$PREV/" \
    | awk '{s+=$1} END {print int(s/1048576)+1}')
else
  NEED=$(( $(du -sk "$SRC" | cut -f1) / 1024 ))
fi
FREE=$("${SSH[@]}" "df -Pm / | awk 'NR==2{print \$4}'")
echo "новых данных ${NEED} МБ, свободно на сервере ${FREE} МБ"
(( FREE - NEED >= 500 )) || { echo "СТОП: после выкладки останется меньше 500 МБ – сначала освободить место" >&2; exit 1; }

# 2. Файлы: сервер сам копирует прошлую выкладку жёсткими ссылками (cp -al), rsync докладывает только изменения.
# --link-dest не годится: openrsync на маке его принимает, но кладёт полную копию (проверено 01.11.2026: −200 МБ).
# rsync пишет изменённый файл во временный и переименовывает – общий с прошлой выкладкой файл не портится.
[ -n "$PREV" ] && "${SSH[@]}" "cp -al /opt/teyes-sibir-site/releases/$PREV /opt/teyes-sibir-site/releases/$STAMP"
rsync -azc --delete -e "ssh -i $KEY -o IdentitiesOnly=yes" "$SRC/" "$HOST:/opt/teyes-sibir-site/releases/$STAMP/"
scp -q -i "$KEY" -o IdentitiesOnly=yes "$HERE/compose.yml" "$HERE/nginx.conf" "$HERE/redirects.map" "$HERE/boy-gate.sh" "$HOST:/opt/teyes-sibir-site/"
# ворота ключа автовыкладки из Actions (.github/workflows/boy.yml): только rsync в incoming и release
"${SSH[@]}" "chmod 755 /opt/teyes-sibir-site/boy-gate.sh && mkdir -p /opt/teyes-sibir-site/incoming/map"
"${SSH[@]}" "set -e
  cd /opt/teyes-sibir-site/releases && chmod -R a+rX $STAMP && ln -sfn $STAMP current.new && mv -Tf current.new current
  ls -1d 20* | sort | head -n -2 | xargs -r rm -rf   # храним две последние выкладки (вторая – жёсткие ссылки, откат)
  df -h / | tail -1
  cd /opt/teyes-sibir-site && docker compose up -d --remove-orphans >/dev/null
  docker exec teyes-sibir-web nginx -t 2>&1 | tail -1 && docker exec teyes-sibir-web nginx -s reload
  docker ps --filter name=teyes-sibir-web --format '{{.Names}} {{.Status}}'"

# 3. Блок в общем Caddy – deploy/teyes-sibir.caddy: замена по меткам, с проверкой и откатом. Только блок, без выкладки сайта:
#    deploy/caddy-zamena.sh teyes-sibir < deploy/teyes-sibir.caddy
if [ "${DOMAIN:-1}" = 1 ]; then cat "$HERE/teyes-sibir.caddy"
else sed '/^teyes-sibir.ru {/,/^# <<< teyes-sibir$/{/^# <<<\ teyes-sibir$/!d;}' "$HERE/teyes-sibir.caddy"; fi | "$HERE/caddy-zamena.sh" teyes-sibir
# 4. Порт 80 держит nginx сервера (ispmanager): без своего блока http://teyes-sibir.ru уходит на сайт по умолчанию
# (проверено 14.12.2026 – вёл на permanentbogatyryova.ru). Свой блок: http → https://teyes-sibir.ru, кодом 301.
if [ "${DOMAIN:-1}" = 1 ]; then
  "${SSH[@]}" '
    set -e
    F=/etc/nginx/conf.d/teyes-sibir.conf
    [ -f "$F" ] && cp "$F" "$F.bak-$(date +%Y%m%d%H%M%S)"
    cat > "$F" <<EOF
# teyes-sibir.ru: http → https; блок ставит deploy/install.sh репозитория teyes-sibir-kod (DOMAIN=1)
server {
  listen 80;
  listen [::]:80;
  server_name teyes-sibir.ru www.teyes-sibir.ru;
  location /.well-known/acme-challenge/ { return 404; }
  location / { return 301 https://teyes-sibir.ru\$request_uri; }
}
EOF
    if nginx -t 2>/tmp/nginx-teyes.log; then nginx -s reload; echo "nginx: http → https для teyes-sibir.ru"
    else rm -f "$F"; nginx -t >/dev/null 2>&1 && nginx -s reload; echo "nginx: проверка не прошла, блок снят" >&2; tail -3 /tmp/nginx-teyes.log >&2; exit 1; fi'
fi
echo "готово: https://teyes.168.113.179.49.nip.io"
