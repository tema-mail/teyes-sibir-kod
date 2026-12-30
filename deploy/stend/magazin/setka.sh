#!/bin/sh
# На сервере: правила программы и каталог – в магазин. $1 – папка с loyalty.json и catalog.json. Экземпляр – из окружения:
# SHOP_DIR и SHOP_API (по умолчанию стенд; бой – /opt/teyes-shop и teyes-shop-api, зовёт deploy/boy-gate.sh). Рефералка и правила –
# только при первом запуске: дальше их ведёт админка, повторная выкладка чужих правок не затирает (--pravila – записать заново).
set -eu
SRC="$1"; cd "${SHOP_DIR:-/opt/shop-teyes}"
cli() { docker compose run --rm -T --no-deps "${SHOP_API:-shop-teyes-api}" node apps/api/src/shop-cli.ts "$@"; }
get() { python3 -I -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[sys.argv[2]], ensure_ascii=False))' "$SRC/loyalty.json" "$1"; }
if [ ! -f .pravila ] || [ "${2:-}" = --pravila ]; then
  for m in tiers bonus orders; do get "$m" | cli settings set "$m" >/dev/null; done
  cli referral discount "$(get friendDiscountRub)" DRUG >/dev/null
  get referral | cli settings set referral >/dev/null
  touch .pravila; echo "  правила программы записаны"
fi
OUT="$(cli catalog import < "$SRC/catalog.json")" || { echo "каталог не загружен: $OUT" >&2; exit 1; }
echo "$OUT" | tail -1
