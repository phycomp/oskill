#!/usr/bin/env bash
# 在 X session 內啟動 fcitx5,並自我修復 chn-ime 設定(profile 被重建、fcitx5 未執行)。
# 由 WM startup(~/.icewm/startup 等)呼叫;需在桌面 dbus session 內。
# 背景知識:references/troubleshooting.md T16(啟動)與 §4(profile 結構)。
set -u

LOG="${FCITX_LOG:-$HOME/temp/fcitx5.log}"
PROFILE="$HOME/.config/fcitx5/profile"

bus_address() {
  local wm pid
  for wm in icewm i3 openbox xfwm4 fluxbox; do
    pid=$(pgrep -x "$wm" 2>/dev/null | head -1)
    if [ -n "${pid:-}" ]; then
      tr '\0' '\n' < "/proc/$pid/environ" | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p'
      return
    fi
  done
  printf '%s' "${DBUS_SESSION_BUS_ADDRESS:-}"
}
BUS=$(bus_address)
[ -n "${BUS:-}" ] && export DBUS_SESSION_BUS_ADDRESS="$BUS"

profile_ok() {
  [ -f "$PROFILE" ] &&
    grep -q '^DefaultIM=rime' "$PROFILE" &&
    grep -q '^Name=rime' "$PROFILE" &&
    grep -q '^\[GroupOrder\]' "$PROFILE"
}

write_profile() {
  mkdir -p "$(dirname "$PROFILE")"
  cat > "$PROFILE" <<'EOF'
[Groups/0]
# Group Name
Name=預設
# Layout
Default Layout=us
# Default Input Method
DefaultIM=rime

[Groups/0/Items/0]
# Name
Name=rime
# Layout
# Layout=

[GroupOrder]
0=預設
EOF
}

# 1. 已在跑且 profile 正常 → 只確保啟用
if pgrep -x fcitx5 >/dev/null 2>&1; then
  if profile_ok; then
    fcitx5-remote -s rime >/dev/null 2>&1
    fcitx5-remote -o >/dev/null 2>&1
    exit 0
  fi
  # 執行中的 fcitx5 會覆寫 profile,必須先停
  pkill -x fcitx5
  sleep 2
fi

# 2. profile 壞了(或缺 rime)→ 重寫
if ! profile_ok; then
  [ -f "$PROFILE" ] && cp "$PROFILE" "$PROFILE.bak-$(date +%Y%m%d-%H%M%S)"
  write_profile
  echo "$(date '+%F %T') chn-ime-start: profile 已修復(DefaultIM=rime)" >> "$LOG"
fi

# 3. 啟動並啟用
fcitx5 -d >>"$LOG" 2>&1 &
sleep 3

if ! pgrep -x fcitx5 >/dev/null 2>&1; then
  echo "$(date '+%F %T') chn-ime-start: fcitx5 啟動失敗" >> "$LOG"
  exit 1
fi

fcitx5-remote -s rime >/dev/null 2>&1
fcitx5-remote -o >/dev/null 2>&1
grep -q 'Loaded addon rime' "$LOG" || echo "$(date '+%F %T') chn-ime-start: 警告 - log 未見 Loaded addon rime" >> "$LOG"
exit 0
