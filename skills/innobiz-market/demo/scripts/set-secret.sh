#!/usr/bin/env bash
# 安全寫入金流憑證到 demo/.env(隱藏輸入,值不顯示、不進 shell 歷史)。
# 用法: bash scripts/set-secret.sh STRIPE_SECRET_KEY
set -euo pipefail

key="${1:?用法: set-secret.sh <ENV_VAR_NAME>}"
cd "$(dirname "$0")/.."

touch .env && chmod 600 .env
read -rsp "貼上 ${key} 的值(隱藏輸入,不會顯示): " val; echo
[ -n "$val" ] || { echo "空值,未寫入" >&2; exit 1; }

grep -v "^${key}=" .env > .env.tmp || true
printf '%s=%s\n' "$key" "$val" >> .env.tmp
mv .env.tmp .env && chmod 600 .env
unset val
echo "已寫入 ${key} 至 demo/.env(600;值不顯示)"
