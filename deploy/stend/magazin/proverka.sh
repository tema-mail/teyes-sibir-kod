#!/bin/zsh
# %{redirect_url} с паролем не печатать: curl подставляет в адрес логин и пароль – только %header{location}.
# Проверка стенда снаружи, только чтение. Код 0 – всё так, как задумано. Пароли – файлами, в вывод не попадают.
set -uo pipefail
D=teyes.deford.ru; A="admin.$D"; M="mail.$D"
C="$HOME/.config/shop-stand/basic-auth"; BAD=0
SL="$(sed -n 's/^логин: //p' "$HOME/.config/sverh-admin/dostup.txt")"; SP="$(sed -n 's/^пароль: //p' "$HOME/.config/sverh-admin/dostup.txt")"
stend() { print -r -- "user = \"$(<"$C")\"" | curl -s -m 20 -K - "$@"; }
sverh() { print -r -- "user = \"$SL:$SP\"" | curl -s -m 20 -K - "$@"; }
code=(-o /dev/null -w '%{http_code}')
da() { if [[ "$2" == "$3" ]]; then echo "  ок   $1"; else echo "  НЕТ  $1: $2, ждали $3"; BAD=1; fi; }
for i in {1..12}; do [[ "$(curl -s -m 10 $code "https://$D/")" == 401 && "$(curl -s -m 10 $code "https://$A/")" == 200 && "$(curl -s -m 10 $code "https://$M/")" == 401 ]] && break; sleep 5; done
da "сайт без пароля" "$(curl -s -m 20 $code "https://$D/")" 401
da "сайт с паролем стенда" "$(stend $code "https://$D/store/")" 200
da "сайт со СВЕРХ" "$(sverh $code "https://$D/store/")" 200
da "письма со СВЕРХ" "$(sverh $code "https://$M/")" 200
da "письма без пароля" "$(curl -s -m 20 $code "https://$M/")" 401
for p in /account/ /account/friends/ /account/program/ /compare/ /store/by-car/ /store/accessories/ /teyes-comparison/ /order/ /favorites/; do da "$p" "$(stend $code "https://$D$p")" 200; done
da "главная → магазин" "$(stend -o /dev/null -w '%{http_code} %header{location}' "https://$D/")" "302 /store/"
da "данные сервера закрыты" "$(stend $code "https://$D/server/loyalty.json")" 404
da "форма заявки никуда не уходит" "$(stend -X POST "https://$D/api/leads-stend" | grep -c stand)" 1
da "http → https" "$(curl -s -m 20 -o /dev/null -w '%{http_code} %{redirect_url}' "http://$D/")" "301 https://$D/"
da "noindex" "$(stend -I "https://$D/" | grep -ic '^x-robots-tag: noindex')" 1
da "robots закрыт" "$(curl -s -m 20 "https://$D/robots.txt" | grep -c '^Disallow: /$')" 1
da "API здоров" "$(stend "https://$D/api/health" | grep -c '"status":"ok"')" 1
da "кабинет без входа" "$(stend $code "https://$D/api/account")" 401
da "API админки с адреса сайта" "$(stend $code "https://$D/api/admin/me")" 404
da "раздел админки без входа" "$(curl -s -m 20 $code "https://$A/orders/")" 302
da "вход СВЕРХ в админку магазина" "$(SL="$SL" SP="$SP" python3 -Ic 'import json,os;print(json.dumps({"email":os.environ["SL"]+"@deford.ru","password":os.environ["SP"]}))' | curl -s -m 20 $code -H "Origin: https://$A" -H 'Content-Type: application/json' --data @- "https://$A/api/admin/login")" 200
[[ $BAD == 0 ]] && echo "Стенд в порядке: https://$D/" || { echo "ЕСТЬ РАСХОЖДЕНИЯ" >&2; exit 1; }
