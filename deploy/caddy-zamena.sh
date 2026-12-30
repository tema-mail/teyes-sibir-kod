#!/bin/zsh
# Заменить один блок в общем Caddy сервера: caddy-zamena.sh <метка> < блок
# Блок – от «# >>> <метка>:» до «# <<< <метка>». Копия файла, проверка, перезагрузка; не прошло – прежний файл на месте.
set -euo pipefail
M="$1"; [[ "$M" =~ ^[a-z-]+$ ]] || { echo "метка: $M" >&2; exit 1; }
ssh -o BatchMode=yes firstvds-msk "M=$M; "'
  set -e
  F=/opt/caddy/Caddyfile   # смонтирован файлом: писать только cat >, не mv
  NEW=$(mktemp); BLOK=$(mktemp); trap "rm -f $NEW $BLOK" EXIT
  cat > "$BLOK"
  [ "$(grep -c "^# >>> $M:" "$BLOK")" = 1 ] && [ "$(grep -c "^# <<< $M\$" "$BLOK")" = 1 ] || { echo "Caddy: у блока нет пары меток $M" >&2; exit 1; }
  [ "$(grep -c "^# >>> $M:" "$F")" = "$(grep -c "^# <<< $M\$" "$F")" ] || { echo "Caddy: метки $M без пары, файл не изменён" >&2; exit 1; }
  BAK="$F.bak-$M-$(date +%Y%m%d%H%M%S)"; cp "$F" "$BAK"
  awk -v a="# >>> $M:" -v b="# <<< $M" "index(\$0,a)==1{s=1} !s{print} \$0==b{s=0}" "$F" > "$NEW"
  cat "$BLOK" >> "$NEW"
  if ! docker exec -i caddy caddy validate --adapter caddyfile --config /dev/stdin < "$NEW" >/tmp/caddy-validate-$M.log 2>&1; then
    echo "Caddy: проверка не прошла, файл не изменён" >&2; grep -v hash /tmp/caddy-validate-$M.log | tail -2 | cut -c1-400 >&2; exit 1; fi
  cat "$NEW" > "$F"
  docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile 2>/dev/null || { cat "$BAK" > "$F"; docker exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || true; echo "Caddy: прежний файл возвращён" >&2; exit 1; }
  echo "Caddy: блок $M применён, адресов в файле: было $(grep -c "^[a-z0-9].*{\$" "$BAK"), стало $(grep -c "^[a-z0-9].*{\$" "$F")"'
