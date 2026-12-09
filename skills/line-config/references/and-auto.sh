#!/usr/bin/env bash
# and-auto：主機剪貼簿 → Waydroid/Android 焦點欄位 自動橋接（經 ADBKeyboard）
#
# 流程：主機 fcitx5 打中文 → 複製(Ctrl+C) → 本常駐程式偵測剪貼簿變更
#       → 等內容穩定 → 自動以 base64 廣播 ADB_INPUT_B64 送入 Android 焦點欄位。
#
# 用法：
#   and-auto start     # 背景啟動（systemd user unit: and-auto.service）
#   and-auto stop      # 停止
#   and-auto status    # 查看狀態
#   and-auto run       # 前景執行（除錯用）
#
# 注意：送入目標是 Android「目前焦點」的文字欄位；使用前請先在 LINE
#       點開對話並點輸入框取得焦點。只自動送含有中日韓/CJK 字元的內容。
set -u

PIDFILE="$HOME/temp/and-auto.pid"
LOG="$HOME/temp/and-auto.log"
INTERVAL=0.4          # 輪詢間隔（秒）
STABLE_needed=2       # 連續相同次數視為穩定（約 0.8 秒）

log() { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*" >>"$LOG"; }

get_clip() {
  timeout 2 xclip -selection clipboard -o 2>/dev/null || true
}

is_running() {
  [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null
}

send_to_android() {
  local txt="$1" b64
  b64="$(printf '%s' "$txt" | base64 -w0)"
  timeout 15 adb shell "am broadcast -a ADB_INPUT_B64 --es msg '$b64'" >/dev/null 2>&1
}

run_loop() {
  mkdir -p "$(dirname "$PIDFILE")"
  printf '%s\n' "$$" >"$PIDFILE"
  trap 'rm -f "$PIDFILE"; log "stopped"; exit 0' TERM INT
  log "started pid=$$"
  local last="" pending="" stable=0 sent_hash=""
  while true; do
    local cur hash
    cur="$(get_clip)"
    if [ -z "$cur" ]; then
      pending=""; stable=0; sleep "$INTERVAL"; continue
    fi
    hash="$(printf '%s' "$cur" | md5sum | cut -d' ' -f1)"
    if [ "$cur" = "$pending" ]; then
      stable=$((stable + 1))
    else
      pending="$cur"; stable=0
      sleep "$INTERVAL"; continue
    fi
    # 穩定且未送過 → 判斷是否含 CJK → 自動送出
    if [ "$stable" -ge "$STABLE_needed" ] && [ "$hash" != "$sent_hash" ]; then
      if printf '%s' "$cur" | grep -qP '[\x{3400}-\x{4DBF}\x{4E00}-\x{9FFF}\x{F900}-\x{FAFF}\x{FF00}-\x{FFEF}]'; then
        send_to_android "$cur"
        sent_hash="$hash"
        log "sent: $cur"
      else
        sent_hash="$hash"   # 非中文內容：只記錄已看過，不送
        log "skip (no CJK): $cur"
      fi
    fi
    sleep "$INTERVAL"
  done
}

case "${1:-status}" in
  start)
    if is_running; then echo "and-auto 已在執行 (pid $(cat "$PIDFILE"))"; exit 0; fi
    mkdir -p "$(dirname "$LOG")"
    # 用 systemd --user 常駐，登出/重啟不遺失且不被回收
    if systemctl --user cat and-auto.service >/dev/null 2>&1; then
      :
    else
      mkdir -p "$HOME/.config/systemd/user"
      cat >"$HOME/.config/systemd/user/and-auto.service" <<EOF
[Unit]
Description=And-Auto clipboard bridge (host clipboard -> Waydroid via ADBKeyboard)
After=network.target

[Service]
ExecStart=$HOME/.local/bin/and-auto run
Restart=on-failure
RestartSec=3
Environment=HOME=$HOME
Environment=PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
Environment=DISPLAY=:0
Environment=XDG_RUNTIME_DIR=/run/user/$(id -u)

[Install]
WantedBy=default.target
EOF
      systemctl --user daemon-reload
    fi
    systemctl --user enable --now and-auto.service
    sleep 1
    systemctl --user is-active and-auto.service && echo "and-auto started" || echo "and-auto start FAILED (see journalctl --user -u and-auto)"
    ;;
  stop)
    systemctl --user disable --now and-auto.service 2>/dev/null || true
    if is_running; then kill "$(cat "$PIDFILE")" 2>/dev/null || true; fi
    echo "and-auto stopped"
    ;;
  status)
    if systemctl --user is-active and-auto.service >/dev/null 2>&1; then
      echo "and-auto: active"
      systemctl --user status and-auto.service --no-pager 2>/dev/null | head -5
    elif is_running; then
      echo "and-auto: running (foreground pid $(cat "$PIDFILE"))"
    else
      echo "and-auto: stopped"
    fi
    ;;
  run)
    export DISPLAY="${DISPLAY:-:0}"
    run_loop
    ;;
  *)
    echo "usage: and-auto {start|stop|status|run}" >&2; exit 2 ;;
esac
