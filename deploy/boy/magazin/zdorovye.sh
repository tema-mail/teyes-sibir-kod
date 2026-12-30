#!/bin/sh
# На сервере, раз в 15 минут (teyes-shop-zdorovye.timer): сводка здоровья магазина для сторожа – без личных данных, только числа.
# https://shop.teyes-sibir.ru/zdorovye.json читает storozh.py на claude-vps. Ключ писем наружу не уходит.
set -eu
cd /opt/teyes-shop
API=$(docker exec teyes-shop-api node -e "fetch('http://127.0.0.1:3000/api/health').then(r=>console.log(r.ok?1:0)).catch(()=>console.log(0))" 2>/dev/null || echo 0)
POSL=$(ls -1 backups/shop-*.dump.cms 2>/dev/null | sort | tail -1)
KOPIYA=-1; [ -n "$POSL" ] && KOPIYA=$(( ($(date +%s) - $(stat -c %Y "$POSL")) / 3600 ))
PISEM=$(printf 'header = "Authorization: Bearer %s"\n' "$(cat secrets/api/rusender_token)" | curl -s -m 20 -K - https://api.rusender.ru/api/v1/public/me/billing \
  | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["data"]["emails"]["quotas"]["emails"]["remaining"])' 2>/dev/null || echo -1)
printf '{"v":%s,"api":%s,"kopiya_ch":%s,"pisem":%s}\n' "$(date +%s)" "$API" "$KOPIYA" "$PISEM" > admin-dist/.z.new
chmod 644 admin-dist/.z.new; mv admin-dist/.z.new admin-dist/zdorovye.json; cat admin-dist/zdorovye.json
