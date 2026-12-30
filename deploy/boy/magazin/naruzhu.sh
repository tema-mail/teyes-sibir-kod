#!/bin/zsh
# Боевой экземпляр – наружу: админка shop.teyes-sibir.ru, бот заказов, ночная копия базы. После deploy.sh; повтор безопасен.
#   naruzhu.sh            – всё      naruzhu.sh admin | bot | kopiya | adres | storozh – одна часть
# Сайт teyes-sibir.ru не меняет: /api магазина на нём включает deploy/caddy-blok.sh.
set -euo pipefail
WHAT="${1:-vsyo}"
HOST=firstvds-msk; DIR=/opt/teyes-shop; ADMIN=shop.teyes-sibir.ru
HERE="$(cd "$(dirname "$0")" && pwd)"; ENGINE="$HOME/Sites/shop-modules-teyes"
SSH=(ssh -o BatchMode=yes "$HOST"); RS=(rsync -az -e "ssh -o BatchMode=yes")
nado() { [[ "$WHAT" == vsyo || "$WHAT" == "$1" ]]; }

if nado admin; then
  echo "· админка магазина"
  [[ -z "$(git -C "$ENGINE" status --porcelain)" ]] || { echo "В $ENGINE незакоммиченные правки" >&2; exit 1; }
  ADM=$(mktemp -d); trap 'rm -rf "$ADM"' EXIT
  ( cd "$ENGINE/apps/admin" && PUBLIC_SHOP_NAME="TEYES Sibir" PUBLIC_SHOP_SKIN=teyes PUBLIC_SHOP_PROMO=0 PUBLIC_SHOP_RULES=site npm run build >/dev/null && cp -R dist/. "$ADM/" && rm -rf "$ADM/promo" )
  chmod -R a+rX "$ADM"
  "${SSH[@]}" "mkdir -p $DIR/admin-dist"
  "${RS[@]}" --delete --exclude zdorovye.json "$ADM/" "$HOST:$DIR/admin-dist/"
  "${RS[@]}" "$HERE/compose.yml" "$HERE/../../stend/magazin"/{nginx.conf,setka.sh} "$HOST:$DIR/"
  "${SSH[@]}" "cd $DIR && docker compose up -d >/tmp/teyes-shop-up.log 2>&1 || { tail -5 /tmp/teyes-shop-up.log; exit 1; }
    docker ps --filter name=teyes-shop --format '  {{.Names}} {{.Status}}'"
fi

if nado bot; then
  echo "· бот заказов – тот же, что у заявок (Артём 30.12.2026: «туда же куда и заявки»)"
  # ключ и чат берём на сервере у приёмника заявок: на мак и в вывод не попадают
  "${SSH[@]}" "set -e; cd $DIR
    E=/opt/teyes-seo-admin/secrets/api.env
    T=\$(sed -n 's/^TELEGRAM_LEADS_BOT_TOKEN=//p' \$E | tr -d '\"'); C=\$(sed -n 's/^TELEGRAM_LEADS_CHAT_ID=//p' \$E | tr -d '\"' | tr ',' ' ')
    [ -n \"\$T\" ] && [ -n \"\$C\" ] || { echo 'нет ключа или чата у приёмника заявок' >&2; exit 1; }
    cli() { docker compose run --rm -T --no-deps teyes-shop-api node apps/api/src/shop-cli.ts \"\$@\" 2>&1; }
    cli telegram api https://api.telegram.org:8443 </dev/null | tail -1
    printf '%s' \"\$T\" | cli telegram token | tail -1
    cli telegram chat \$C </dev/null | sed 's/-\{0,1\}[0-9]\{7,\}/<чат>/g' | tail -1"
fi

if nado kopiya; then
  echo "· ночная копия базы"
  "${RS[@]}" "$ENGINE/deploy/stand/backup.sh" "$HOME/.config/shop-stand/backup-cert.pem" "$HOST:$DIR/"
  "${SSH[@]}" "set -e; chown root:root $DIR/backup.sh $DIR/backup-cert.pem; chmod 700 $DIR/backup.sh; chmod 644 $DIR/backup-cert.pem
    printf '%s\n' '[Unit]' 'Description=Бэкап боевой базы магазина TEYES Sibir (teyes-shop-db)' '[Service]' 'Type=oneshot' 'TimeoutStartSec=30min' \
      'Environment=SHOP_DIR=$DIR SHOP_DB=teyes-shop-db' 'ExecStart=$DIR/backup.sh' > /etc/systemd/system/teyes-shop-backup.service
    printf '%s\n' '[Unit]' 'Description=Ночной бэкап боевой базы магазина TEYES Sibir' '[Timer]' 'OnCalendar=*-*-* 01:40:00 UTC' 'Persistent=true' \
      '[Install]' 'WantedBy=timers.target' > /etc/systemd/system/teyes-shop-backup.timer
    systemctl daemon-reload; systemctl enable --now teyes-shop-backup.timer >/dev/null 2>&1
    systemctl start teyes-shop-backup.service; journalctl -u teyes-shop-backup.service -n 3 --no-pager -o cat
    systemctl list-timers teyes-shop-backup.timer --no-pager | sed -n 2p"
fi

if nado adres; then
  echo "· адрес $ADMIN"
  "${SSH[@]}" "set -e
    F=/etc/nginx/conf.d/teyes-shop.conf
    echo '# админка магазина TEYES Sibir: http → https 301; ставит deploy/boy/magazin/naruzhu.sh
server { listen 80; listen [::]:80; server_name $ADMIN; location /.well-known/acme-challenge/ { return 404; } location / { return 301 https://$ADMIN\$request_uri; } }' > \$F
    if nginx -t 2>/dev/null; then systemctl reload nginx; else rm -f \$F; echo 'nginx: правило не принято, убрано' >&2; exit 1; fi"
  "$HERE/../../caddy-zamena.sh" teyes-shop < "$HERE/teyes-shop.caddy"
fi

if nado storozh; then
  echo "· сторож: сводка здоровья на сервере, проверка и Ева – на claude-vps"
  "${RS[@]}" "$HERE/zdorovye.sh" "$HOST:$DIR/"
  "${SSH[@]}" "set -e; chown root:root $DIR/zdorovye.sh; chmod 700 $DIR/zdorovye.sh
    printf '%s\n' '[Unit]' 'Description=Магазин TEYES: сводка здоровья для сторожа' '[Service]' 'Type=oneshot' 'TimeoutStartSec=2min' 'ExecStart=$DIR/zdorovye.sh' > /etc/systemd/system/teyes-shop-zdorovye.service
    printf '%s\n' '[Unit]' 'Description=Магазин TEYES: сводка здоровья раз в 15 минут' '[Timer]' 'OnCalendar=*:0/15' 'Persistent=true' '[Install]' 'WantedBy=timers.target' > /etc/systemd/system/teyes-shop-zdorovye.timer
    systemctl daemon-reload; systemctl enable --now teyes-shop-zdorovye.timer >/dev/null 2>&1; $DIR/zdorovye.sh"
  ssh -o BatchMode=yes claude-vps "mkdir -p ~/teyes-shop-storozh ~/.config/systemd/user && cat > ~/teyes-shop-storozh/storozh.py" < "$HERE/storozh.py"
  ssh -o BatchMode=yes claude-vps 'cd ~/.config/systemd/user
    printf "%s\n" "[Unit]" "Description=Сторож магазина teyes-sibir.ru" "[Service]" "Type=oneshot" "ExecStart=/usr/bin/python3 %h/teyes-shop-storozh/storozh.py" "MemoryMax=100M" "TimeoutStartSec=10min" > teyes-shop-storozh.service
    printf "%s\n" "[Unit]" "Description=Сторож магазина teyes-sibir.ru раз в 15 минут" "[Timer]" "OnCalendar=*:5/15" "RandomizedDelaySec=60" "[Install]" "WantedBy=timers.target" > teyes-shop-storozh.timer
    systemctl --user daemon-reload; systemctl --user enable --now teyes-shop-storozh.timer >/dev/null 2>&1; python3 ~/teyes-shop-storozh/storozh.py'
fi
