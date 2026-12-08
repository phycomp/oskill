#!/usr/bin/env bash
# chn-ime：把變動的 gcin .cin 碼表自動同步進 fcitx5（Rime）。
#
# 流程：等待寫入穩定 → 嚴格 UTF-8 檢查 → 轉換到暫存目錄 → 與已安裝 dict/schema
# 內容比對 → 無變更則結束；有變更才安裝並重啟 fcitx5（觸發 Rime 重新部署）。
#
# 用法： sync-cin.sh [file.cin ...]     預設 $HOME/.gcin/XiangJingSheng.cin
# 設計：由 systemd user 的 chn-ime-sync.path 在 PathChanged 時呼叫（見
#       scripts/systemd/chn-ime-sync.{path,service}）；也可手動執行。
# 注意：本機是 startx + dbus-launch 體系，桌面 session bus 不在 systemd user
#       manager 環境裡（那是 /run/user/<uid>/bus，app 連不到）。故 bus 一律
#       從 WM 行程的 environ 讀取，讀不到才退回 systemd 環境的 bus。
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONVERTER="$SCRIPT_DIR/cin2rime.py"
RIME_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fcitx5/rime"
STAGE="$HOME/temp/chn-ime-sync-stage"
BACKUP_DIR="$HOME/temp/chn-ime-backup"
LOG_FILE="$HOME/temp/chn-ime-sync.log"
FCITX_LOG="$HOME/temp/fcitx5.log"

mkdir -p "$HOME/temp" "$STAGE" "$BACKUP_DIR"

log() { printf '%s [sync-cin] %s\n' "$(date '+%F %T')" "$*" >> "$LOG_FILE"; }

if [ "$#" -gt 0 ]; then
  declare -a CINS=("$@")
else
  CINS=("$HOME/.gcin/XiangJingSheng.cin")
fi

# --- 1. 等待寫入穩定（編輯器可能連續多次寫入）---
wait_stable() {
  local f="$1" h1 h2 i
  h1="$(sha256sum "$f" 2>/dev/null | awk '{print $1}')" || return 1
  for i in 1 2 3; do
    sleep 2
    h2="$(sha256sum "$f" 2>/dev/null | awk '{print $1}')"
    [ "$h1" = "$h2" ] && return 0
    h1="$h2"
  done
  log "WARN $f 寫入仍不穩定，仍以最後內容同步"
}

# --- 2. 從 WM 行程讀桌面 session bus 與 DISPLAY ---
derive_desktop_env() {
  local pid env
  for pid in $(pgrep -x icewm; pgrep -x xfwm4; pgrep -x openbox; pgrep -x i3 2>/dev/null); do
    [ -r "/proc/$pid/environ" ] || continue
    env="$(tr '\0' '\n' < "/proc/$pid/environ" 2>/dev/null)"
    BUS="$(printf '%s\n' "$env" | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p' | head -1)"
    DISP="$(printf '%s\n' "$env" | sed -n 's/^DISPLAY=//p' | head -1)"
    [ -n "$BUS" ] && { DISP="${DISP:-:0}"; return 0; }
  done
  BUS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=/run/user/$(id -u)/bus}"
  DISP="${DISPLAY:-:0}"
}

restart_fcitx5() {
  derive_desktop_env
  if pgrep -x fcitx5 >/dev/null 2>&1; then
    pkill -x fcitx5; sleep 2
  fi
  # KillMode=process（見 .service）確保背景起的 fcitx5 在本 unit 結束後存活
  DISPLAY="$DISP" DBUS_SESSION_BUS_ADDRESS="$BUS" \
    setsid fcitx5 -d >> "$FCITX_LOG" 2>&1 < /dev/null &
  local i
  for i in $(seq 1 15); do
    sleep 1
    pgrep -x fcitx5 >/dev/null 2>&1 && break
  done
  if pgrep -x fcitx5 >/dev/null 2>&1; then
    log "fcitx5 已重啟（PID $(pgrep -x fcitx5 | head -1)，bus=$BUS）"
    return 0
  fi
  log "ERROR fcitx5 重啟失敗，見 $FCITX_LOG"
  return 1
}

changed_any=0

for cin in "${CINS[@]}"; do
  [ -f "$cin" ] || { log "ERROR 找不到來源檔：$cin"; continue; }

  wait_stable "$cin" || { log "ERROR 無法讀取來源檔：$cin"; continue; }

  # 嚴格 UTF-8 檢查：轉換器以 errors=replace 讀取，Big5 檔會被悄悄弄壞，先擋下
  if ! python3 -c 'import sys; open(sys.argv[1], encoding="utf-8").read()' "$cin" 2>/dev/null; then
    log "ERROR $cin 非 UTF-8（疑似 Big5），拒絕同步；請先 iconv 轉碼"
    continue
  fi

  rm -f "$STAGE"/*.dict.yaml "$STAGE"/*.schema.yaml
  if ! python3 "$CONVERTER" "$cin" --out-dir "$STAGE" >> "$LOG_FILE" 2>&1; then
    log "ERROR 轉換失敗：$cin（已安裝版本不變）"
    continue
  fi

  for staged in "$STAGE"/*.dict.yaml "$STAGE"/*.schema.yaml; do
    [ -f "$staged" ] || continue
    base="$(basename "$staged")"
    target="$RIME_DIR/$base"
    if [ -f "$target" ] && cmp -s "$staged" "$target"; then
      log "略過（內容無變更）：$base"
      continue
    fi
    [ -f "$target" ] && cp -a "$target" "$BACKUP_DIR/$base.bak"
    mkdir -p "$RIME_DIR"
    cp "$staged" "$target"
    log "已安裝：$target（舊版備份於 $BACKUP_DIR/$base.bak）"
    changed_any=1
    # schema 是否已在 schema_list（不自動改 default.custom.yaml，只警告）
    case "$base" in
      *.schema.yaml)
        sid="${base%.schema.yaml}"
        if ! grep -q "schema: $sid" "$RIME_DIR/default.custom.yaml" 2>/dev/null; then
          log "WARN 方案 $sid 不在 default.custom.yaml 的 schema_list，重啟不會啟用它"
        fi
        ;;
    esac
  done
done

if [ "$changed_any" = 1 ]; then
  restart_fcitx5 || exit 1
else
  log "無變更，不重啟 fcitx5"
fi
exit 0
