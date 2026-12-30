#!/usr/bin/env bash
# claude-vps: dev-сервер магазина TEYES и просмотр с картинками живого сайта (127.0.0.1:4401). Заявки – не в бой.
set -euo pipefail
export PATH="$HOME/.nvm/versions/node/v24.21.0/bin:$PATH" XDG_RUNTIME_DIR="/run/user/$(id -u)"
cd "$HOME/tmp-teyes-stend/site"
nohup systemd-run --user --unit=teyes-dev --collect -p MemoryMax=1600M -p WorkingDirectory="$PWD" -E PATH="$PATH" \
  -E PUBLIC_BASE=/ -E PUBLIC_SITE_URL=https://teyes.deford.ru -E PUBLIC_LEADS_URL=/api/leads-stend -E NODE_OPTIONS=--max-old-space-size=1200 \
  npx astro dev --port 4399 --host 127.0.0.1 >/dev/null 2>&1
systemd-run --user --unit=teyes-prosmotr --collect -p MemoryMax=200M -p WorkingDirectory="$HOME/tmp-teyes-stend" -E PATH="$PATH" \
  node deploy/stend/prosmotr.mjs 4401 4399 >/dev/null 2>&1
