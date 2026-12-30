#!/bin/sh
# На сервере: правила программы и каталог – в магазин. $1 – папка с loyalty.json и catalog.json. Экземпляр – из окружения:
# SHOP_DIR и SHOP_API (по умолчанию стенд; бой – /opt/teyes-shop и teyes-shop-api, зовёт deploy/boy-gate.sh). Правила ведёт раздел
# «Баллы и статусы» кабинета (файл site/src/data/loyalty.json): пишутся, только когда файл изменился, – отпечаток записанного лежит
# в .pravila. Сбой на полпути отпечаток не меняет, следующая выкладка запишет правила заново (--pravila – записать в любом случае).
set -eu
SRC="$1"; cd "${SHOP_DIR:-/opt/shop-teyes}"
cli() { docker compose run --rm -T --no-deps "${SHOP_API:-shop-teyes-api}" node apps/api/src/shop-cli.ts "$@"; }
get() { python3 -I -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[sys.argv[2]], ensure_ascii=False))' "$SRC/loyalty.json" "$1"; }
SUM="$(sha256sum "$SRC/loyalty.json" | cut -d' ' -f1)"; NOVYE=
if [ "$(cat .pravila 2>/dev/null)" != "$SUM" ] || [ "${2:-}" = --pravila ]; then
  NOVYE=1   # сначала проверить все правила разом: отказ на середине записи оставил бы в магазине половину новых
  python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); r=d.pop("friendDiscountRub"); assert isinstance(r,int) and 1<=r<=100000, "скидка другу вне 1–100000"; print(json.dumps(d))' "$SRC/loyalty.json" > .pravila.novye \
    && cli settings check < .pravila.novye >/dev/null || { rm -f .pravila.novye; echo "правила программы не приняты – в магазине прежние" >&2; exit 1; }
  rm -f .pravila.novye
fi
OUT="$(cli catalog import < "$SRC/catalog.json")" || { echo "каталог не загружен: $OUT" >&2; exit 1; }
echo "$OUT" | tail -1
if [ -n "$NOVYE" ]; then
  for m in tiers bonus orders; do get "$m" | cli settings set "$m" >/dev/null; done
  cli referral discount "$(get friendDiscountRub)" DRUG </dev/null >/dev/null
  get referral | cli settings set referral >/dev/null
  echo "$SUM" > .pravila; echo "  правила программы записаны"
fi
