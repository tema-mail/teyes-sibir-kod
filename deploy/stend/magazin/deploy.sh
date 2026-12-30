#!/bin/zsh
# Стенд магазина TEYES Sibir: сайт с кабинетом teyes.deford.ru, админка admin.teyes.deford.ru, письма mail.teyes.deford.ru.
# Образец – doctor-e/server/deploy.sh. Сервер FirstVDS общий: своё – /opt/shop-teyes, проект compose shop-teyes, блок
# Caddy «shop-teyes», nginx conf.d/shop-teyes.conf. Живой teyes-sibir.ru не меняет: только читает его картинки.
#   deploy.sh           – всё      deploy.sh sayt – только сайт и каталог
# Сборка сайта – на claude-vps (память мака мала): ~/tmp-teyes-stend/site/dist, собрана заранее.
set -euo pipefail
WHAT="${1:-vsyo}"
HOST=firstvds-msk; BUILD=claude-vps; BDIR="${BDIR:-tmp-teyes-stend/site/dist}"   # BDIR=… – сборка из другой папки
DOMAIN=teyes.deford.ru; ADMIN="admin.$DOMAIN"; MAIL="mail.$DOMAIN"; DIR=/opt/shop-teyes
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../../.." && pwd)"
ENGINE="$HOME/Sites/shop-modules-teyes"; STAND="$ENGINE/deploy/stand"
CRED="$HOME/.config/shop-stand/basic-auth"; OWN="$HOME/.config/teyes-magazin"; SVERH="$HOME/.config/sverh-admin/dostup.txt"
SSH=(ssh -o BatchMode=yes "$HOST"); RS=(rsync -az -e "ssh -o BatchMode=yes")
for f in "$CRED" "$SVERH"; do [[ -s "$f" ]] || { echo "Нет $f" >&2; exit 1; }; done
[[ -s "$OWN/admin-pass" ]] || { mkdir -p "$OWN"; ( umask 077; openssl rand -base64 18 | tr -d '/+=' > "$OWN/admin-pass" ); }
USER_NAME="${$(<"$CRED")%%:*}"; PASS="${$(<"$CRED")#*:}"; A_PASS="$(<"$OWN/admin-pass")"
S_LOGIN="$(sed -n 's/^логин: //p' "$SVERH")"; S_PASS="$(sed -n 's/^пароль: //p' "$SVERH")"
# письма: mailpit – перехватчик стенда, rusender – настоящая отправка (ключ – $OWN/rusender-token, только право отправки)
MAIL_SINK="${MAIL_SINK:-mailpit}"
[[ "$MAIL_SINK" != rusender || -s "$OWN/rusender-token" ]] || { echo "Нет $OWN/rusender-token" >&2; exit 1; }
OWNER_MAIL="owner@$DOMAIN"; S_MAIL="$S_LOGIN@deford.ru"
FREE_KB=$("${SSH[@]}" "df -Pk / | awk 'NR==2{print \$4}'")
(( FREE_KB > 3000000 )) || { echo "На сервере меньше 3 ГБ" >&2; exit 1; }

echo "· сайт"
ssh "$BUILD" "grep -q noindex $BDIR/store/index.html && ! grep -q mc.yandex $BDIR/store/index.html" || { echo "Сборка без noindex или с Метрикой" >&2; exit 1; }
"${SSH[@]}" "rm -rf $DIR/dist-new && mkdir -p $DIR/dist-new $DIR/admin-dist $DIR/dist"
ssh "$BUILD" "tar -C $BDIR --exclude=./admin -cf - . | gzip -3" | "${SSH[@]}" "tar -C $DIR/dist-new --no-same-owner -xzf -"
MENU=$(mktemp -d); ADM=$(mktemp -d); trap 'rm -rf "$MENU" "$ADM"' EXIT
( cd "$REPO" && node deploy/stend/menu.mjs "$MENU" ); chmod -R a+rX "$MENU"
"${SSH[@]}" "mkdir -p $DIR/dist-new/assets/menu"; "${RS[@]}" "$MENU/" "$HOST:$DIR/dist-new/assets/menu/"
# данные сервера магазина – из папки сайта вон; адреса копии на Pages – от корня; содержимое меняем на месте (папка смонтирована)
"${SSH[@]}" "set -e; cd $DIR; rm -rf server-data; mv dist-new/server server-data
  grep -rlZ --include='*.html' '/teyes-sibir-kod/' dist-new | xargs -0 -r sed -i 's#/teyes-sibir-kod/#/#g'
  chmod -R a+rX dist-new; rsync -a --delete dist-new/ dist/; rm -rf dist-new; find dist -name index.html | wc -l"
"${RS[@]}" "$HERE"/{compose.yml,nginx.conf,nginx-sayt.conf,setka.sh} "$STAND"/{api.Dockerfile,db-init.sh,db-init.sql} "$HOST:$DIR/"
if [[ "$WHAT" == sayt ]]; then "${SSH[@]}" "sh $DIR/setka.sh $DIR/server-data"; echo "Сайт выложен: https://$DOMAIN/"; exit 0; fi

echo "· админка и движок"
[[ -z "$(git -C "$ENGINE" status --porcelain)" ]] || { echo "В $ENGINE незакоммиченные правки" >&2; exit 1; }
( cd "$ENGINE/apps/admin" && PUBLIC_SHOP_NAME="TEYES Sibir" PUBLIC_SHOP_SKIN=teyes PUBLIC_SHOP_PROMO=0 PUBLIC_SHOP_RULES=site npm run build >/dev/null && cp -R dist/. "$ADM/" && rm -rf "$ADM/promo" ); chmod -R a+rX "$ADM"
SHA="$(git -C "$ENGINE" rev-parse --short=12 HEAD)"
"${SSH[@]}" "printf 'TEYES_DOMAIN=%s\nAPP_VERSION=%s\nMAIL_SINK=%s\n' $DOMAIN $SHA $MAIL_SINK > $DIR/.env"
"${RS[@]}" --delete "$ADM/" "$HOST:$DIR/admin-dist/"
"${RS[@]}" --delete --exclude node_modules --exclude '*.test.ts' --include 'package.json' --include 'package-lock.json' --include 'packages/***' \
  --include 'modules/***' --include 'apps/' --include 'apps/api/***' --exclude '*' "$ENGINE/" "$HOST:$DIR/app/"

# секреты создаются на сервере один раз и его не покидают
"${SSH[@]}" "set -e
  cd $DIR && umask 077 && mkdir -p secrets/db secrets/api secrets/migrate pgdata
  for f in db_super_password db_owner_password db_app_password; do [ -s secrets/db/\$f ] || openssl rand -hex 24 > secrets/db/\$f; done
  for f in secrets_key email_hmac_key login_code_key staff_totp_key staff_recovery_key; do [ -s secrets/api/\$f ] || openssl rand -hex 32 > secrets/api/\$f; done
  printf 'postgres://shop_app:%s@shop-teyes-db:5432/shop' \"\$(cat secrets/db/db_app_password)\" > secrets/api/db_app_url
  printf 'postgres://shop_owner:%s@shop-teyes-db:5432/shop' \"\$(cat secrets/db/db_owner_password)\" > secrets/migrate/db_owner_url
  chown 70:70 secrets/db/* pgdata && chmod 400 secrets/db/*
  [ -e secrets/api/rusender_token ] || : > secrets/api/rusender_token
  chown 1000:1000 secrets/api/* secrets/migrate/* && chmod 400 secrets/api/* secrets/migrate/*
  chmod 700 secrets && chmod 755 secrets/db secrets/api secrets/migrate"

[[ ! -s "$OWN/rusender-token" ]] || "${SSH[@]}" "umask 077; F=$DIR/secrets/api/rusender_token; cat > \$F.new && chown 1000:1000 \$F.new && chmod 400 \$F.new && mv \$F.new \$F" < "$OWN/rusender-token"

echo "· база, миграции, API"
"${SSH[@]}" "set -e; cd $DIR
  docker compose up -d --wait shop-teyes-db >/dev/null 2>&1
  docker compose build shop-teyes-api >/tmp/shop-teyes-build.log 2>&1 || { tail -5 /tmp/shop-teyes-build.log; exit 1; }
  for s in migrate pgboss-install; do
    docker compose run --rm --no-deps -v $DIR/secrets/migrate:/run/migrate:ro -e DATABASE_URL_FILE=/run/migrate/db_owner_url shop-teyes-api node apps/api/src/\$s.ts >/tmp/shop-teyes-\$s.log 2>&1 || { echo \"\$s не прошёл\"; tail -5 /tmp/shop-teyes-\$s.log; exit 1; }
    tail -1 /tmp/shop-teyes-\$s.log
  done
  sh setka.sh $DIR/server-data
  docker compose up -d --remove-orphans >/dev/null 2>&1
  docker compose up -d --force-recreate --no-deps shop-teyes-web shop-teyes-admin >/dev/null 2>&1
  docker ps --filter name=shop-teyes --format '{{.Names}} {{.Status}}'"

# сотрудники; уже есть – не трогаем. Пароль – со stdin: в списке процессов его нет
staff() {
  local have; have=$(ssh -n -o BatchMode=yes "$HOST" "docker exec shop-teyes-db psql -U postgres -d shop -Atc \"SELECT count(*) FROM staff.member WHERE email_norm = '$1'\"")
  [[ "$have" == 0 ]] || { cat >/dev/null; return 0; }
  { print -r -- "$1"; print -r -- "$2"; cat; } | "${SSH[@]}" "cd $DIR && docker compose run --rm -T --no-deps shop-teyes-api node apps/api/src/staff-cli.ts add-owner 2>/dev/null" | sed 's/^/  /'
}
print -r -- "$A_PASS" | staff "$OWNER_MAIL" "Владелец"
print -r -- "$S_PASS" | staff "$S_MAIL" "Артём (СВЕРХ)"

echo "· адреса"
"${SSH[@]}" "set -e
  { echo '# TEYES Sibir, стенд магазина: http → https 301; ставит deploy/stend/magazin/deploy.sh'
    for h in $DOMAIN $ADMIN $MAIL; do echo \"server { listen 80; listen [::]:80; server_name \$h; location /.well-known/acme-challenge/ { return 404; } location / { return 301 https://\$h\\\$request_uri; } }\"; done
  } > /etc/nginx/conf.d/shop-teyes.conf
  if nginx -t 2>/dev/null; then systemctl reload nginx; else rm -f /etc/nginx/conf.d/shop-teyes.conf; echo 'nginx: правило не принято, убрано' >&2; exit 1; fi"
HASH="$(print -r -- "$PASS" | "${SSH[@]}" "docker exec -i caddy caddy hash-password" | tail -1)"
SHASH="$(print -r -- "$S_PASS" | "${SSH[@]}" "docker exec -i caddy caddy hash-password" | tail -1)"
U="$USER_NAME" H="$HASH" S="$S_LOGIN $SHASH" D="$DOMAIN" python3 -I -c '
import os,sys; t=open(sys.argv[1]).read()
for k,v in (("__USER__","U"),("__HASH__","H"),("__SUPER__","S"),("__DOMAIN__","D")): t=t.replace(k,os.environ[v])
sys.stdout.write(t)' "$HERE/teyes.caddy" | "${SSH[@]}" '
  set -e
  F=/opt/caddy/Caddyfile   # смонтирован файлом: писать только cat >, не mv
  NEW=$(mktemp); BAK="$F.bak-shop-teyes-$(date +%Y%m%d%H%M%S)"; cp "$F" "$BAK"
  [ "$(grep -c "^# >>> shop-teyes:" "$F")" = "$(grep -c "^# <<< shop-teyes$" "$F")" ] || { echo "Caddy: метки shop-teyes без пары, файл не изменён" >&2; exit 1; }
  awk "/^# >>> shop-teyes:/{skip=1} !skip{print} /^# <<< shop-teyes\$/{skip=0}" "$F" > "$NEW"
  cat >> "$NEW"
  if ! docker exec -i caddy caddy validate --adapter caddyfile --config /dev/stdin < "$NEW" >/tmp/caddy-validate-teyes.log 2>&1; then
    echo "Caddy: проверка не прошла, файл не изменён" >&2; grep -v hash /tmp/caddy-validate-teyes.log | tail -2 | cut -c1-400 >&2; rm -f "$NEW"; exit 1; fi
  cat "$NEW" > "$F"; rm -f "$NEW"
  docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile 2>/dev/null || { cat "$BAK" > "$F"; docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || true; echo "Caddy: прежний файл возвращён" >&2; exit 1; }
  echo "  Caddy: блок shop-teyes применён"'
"$HERE/proverka.sh"
