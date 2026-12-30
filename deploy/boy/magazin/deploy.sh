#!/bin/zsh
# Боевой экземпляр движка магазина TEYES Sibir: /opt/teyes-shop на VPS FirstVDS (кабинет и заказы teyes-sibir.ru).
#   deploy/boy/magazin/deploy.sh   – с мака; повторный запуск ничего не затирает (секреты, правила программы, сотрудники)
# В бой идёт образ API, проверенный на стенде: коммит движка на стенде обязан совпасть с HEAD ~/Sites/shop-modules-teyes.
# Секреты базы и ключи шифрования создаются на сервере и его не покидают. Наружу экземпляр этим сценарием не выходит:
# адрес админки, /api сайта и бот заказов – следующие шаги (docs/sostoyanie.md, 30.12.2026).
set -euo pipefail
HOST=firstvds-msk; DIR=/opt/teyes-shop
ADMIN_DOMAIN="${SHOP_ADMIN_DOMAIN:-shop.teyes-sibir.ru}"   # адрес админки магазина: свой origin, admin.teyes-sibir.ru занят кабинетом
HERE="$(cd "$(dirname "$0")" && pwd)"
ENGINE="$HOME/Sites/shop-modules-teyes"; STAND="$ENGINE/deploy/stand"
OWN="$HOME/.config/teyes-magazin"; SVERH="$HOME/.config/sverh-admin/dostup.txt"
SSH=(ssh -o BatchMode=yes "$HOST"); RS=(rsync -az -e "ssh -o BatchMode=yes")
for f in "$SVERH" "$OWN/rusender-token"; do [[ -s "$f" ]] || { echo "Нет $f" >&2; exit 1; }; done
[[ -s "$OWN/boy-admin-pass" ]] || ( umask 077; openssl rand -base64 18 | tr -d '/+=' > "$OWN/boy-admin-pass" )
A_PASS="$(<"$OWN/boy-admin-pass")"; OWNER_MAIL="owner@teyes-sibir.ru"
S_LOGIN="$(sed -n 's/^логин: //p' "$SVERH")"; S_PASS="$(sed -n 's/^пароль: //p' "$SVERH")"; S_MAIL="$S_LOGIN@deford.ru"
"$HOME/.claude/shablony/pamyat-servera.sh" "$HOST" 700 >/dev/null || { echo "На сервере мало памяти для ещё одного экземпляра" >&2; exit 1; }
[[ -z "$(git -C "$ENGINE" status --porcelain)" ]] || { echo "В $ENGINE незакоммиченные правки" >&2; exit 1; }
SHA="$(git -C "$ENGINE" rev-parse --short=12 HEAD)"
# версия – из работающего контейнера, а не из .env: тот пишется до сборки и после сорванной выкладки врёт
STEND_SHA="$("${SSH[@]}" "docker inspect shop-teyes-api --format '{{range .Config.Env}}{{println .}}{{end}}' | sed -n 's/^APP_VERSION=//p'")"
[[ "$SHA" == "$STEND_SHA" ]] || { echo "На стенде движок $STEND_SHA, а здесь $SHA: сначала выложить и проверить стенд" >&2; exit 1; }

echo "· файлы и секреты"
"${SSH[@]}" "mkdir -p $DIR"
"${RS[@]}" "$HERE/compose.yml" "$STAND"/{db-init.sh,db-init.sql} "$HOST:$DIR/"
"${SSH[@]}" "set -e
  cd $DIR && umask 077 && mkdir -p secrets/db secrets/api secrets/migrate pgdata
  for f in db_super_password db_owner_password db_app_password; do [ -s secrets/db/\$f ] || openssl rand -hex 24 > secrets/db/\$f; done
  for f in secrets_key email_hmac_key login_code_key staff_totp_key staff_recovery_key; do [ -s secrets/api/\$f ] || openssl rand -hex 32 > secrets/api/\$f; done
  printf 'postgres://shop_app:%s@teyes-shop-db:5432/shop' \"\$(cat secrets/db/db_app_password)\" > secrets/api/db_app_url
  printf 'postgres://shop_owner:%s@teyes-shop-db:5432/shop' \"\$(cat secrets/db/db_owner_password)\" > secrets/migrate/db_owner_url
  : > secrets/api/rusender_token.new
  printf 'APP_VERSION=%s\nSHOP_ADMIN_DOMAIN=%s\n' $SHA $ADMIN_DOMAIN > .env
  docker tag \"\$(docker inspect shop-teyes-api --format '{{.Image}}')\" teyes-shop-api:$SHA"
"${SSH[@]}" "cat > $DIR/secrets/api/rusender_token.new" < "$OWN/rusender-token"
"${SSH[@]}" "set -e; cd $DIR
  # движок читает ключ почты один раз при старте: сменился – контейнер пересоздать
  rm -f .token-smenilsya; cmp -s secrets/api/rusender_token.new secrets/api/rusender_token || touch .token-smenilsya
  mv secrets/api/rusender_token.new secrets/api/rusender_token
  chown 70:70 secrets/db/* pgdata && chmod 400 secrets/db/*
  chown 1000:1000 secrets/api/* secrets/migrate/* && chmod 400 secrets/api/* secrets/migrate/*
  chmod 700 secrets && chmod 755 secrets/db secrets/api secrets/migrate"

echo "· база, миграции, API"
"${SSH[@]}" "set -e; cd $DIR
  docker compose up -d --wait teyes-shop-db >/dev/null 2>&1
  for s in migrate pgboss-install; do
    docker compose run --rm --no-deps -v $DIR/secrets/migrate:/run/migrate:ro -e DATABASE_URL_FILE=/run/migrate/db_owner_url teyes-shop-api node apps/api/src/\$s.ts >/tmp/teyes-shop-\$s.log 2>&1 || { echo \"\$s не прошёл\"; tail -5 /tmp/teyes-shop-\$s.log; exit 1; }
    tail -1 /tmp/teyes-shop-\$s.log
  done
  docker compose up -d --remove-orphans >/dev/null 2>&1
  if [ -e .token-smenilsya ]; then docker compose up -d --force-recreate --no-deps teyes-shop-api >/dev/null 2>&1; rm -f .token-smenilsya; fi
  docker ps --filter name=teyes-shop --format '{{.Names}} {{.Status}}'"

# сотрудники; уже есть – не трогаем. Пароль – со stdin: в списке процессов его нет
staff() {
  local have; have=$(ssh -n -o BatchMode=yes "$HOST" "docker exec teyes-shop-db psql -U postgres -d shop -Atc \"SELECT count(*) FROM staff.member WHERE email_norm = '$1'\"")
  [[ "$have" == 0 ]] || { cat >/dev/null; return 0; }
  { print -r -- "$1"; print -r -- "$2"; cat; } | "${SSH[@]}" "cd $DIR && docker compose run --rm -T --no-deps teyes-shop-api node apps/api/src/staff-cli.ts add-owner 2>/dev/null" | sed 's/^/  /'
}
print -r -- "$A_PASS" | staff "$OWNER_MAIL" "Владелец"
print -r -- "$S_PASS" | staff "$S_MAIL" "Артём (СВЕРХ)"

echo "· проверка"
"${SSH[@]}" "set -e
  docker inspect teyes-shop-api --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -E '^(APP_ENV|MAIL_SINK|PUBLIC_ORIGIN|PUBLIC_ADMIN_ORIGIN|APP_VERSION)='
  for i in \$(seq 30); do docker exec teyes-shop-api node -e \"fetch('http://127.0.0.1:3000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))\" && break; sleep 1; done
  docker exec teyes-shop-api node -e \"fetch('http://127.0.0.1:3000/api/health').then(async r=>console.log('API', r.status, (await r.text()).slice(0,120))).catch(e=>{console.log('API не отвечает:', e.message);process.exit(1)})\"
  docker exec teyes-shop-db psql -U postgres -d shop -Atc \"SELECT 'сотрудников: '||count(*) FROM staff.member\"
  echo \"наружу портов: \$(docker port teyes-shop-api | wc -l), \$(docker port teyes-shop-db | wc -l)\""
echo "Боевой экземпляр движка поднят: $DIR (наружу не выведен)"
