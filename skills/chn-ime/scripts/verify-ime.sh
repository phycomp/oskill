#!/usr/bin/env bash
# chn-ime 唯讀驗證：不修改任何檔案、不需要 sudo、不啟動／停止服務。
# 用法： bash scripts/verify-ime.sh [--verbose]
# 退出碼： 0 = 全部通過；1 = 有 FAIL 項目。
set -uo pipefail

VERBOSE=0
[ "${1:-}" = "--verbose" ] && VERBOSE=1

fail=0
ok()   { printf 'OK   %s\n' "$1"; }
bad()  { printf 'FAIL %s\n' "$1"; fail=$((fail + 1)); }
warn() { printf 'WARN %s\n' "$1"; }
info() { [ "$VERBOSE" = 1 ] && printf '     %s\n' "$1"; return 0; }

PROFILE="${XDG_CONFIG_HOME:-$HOME/.config}/fcitx5/profile"
RIME_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fcitx5/rime"
BUILD_DIR="$RIME_DIR/build"

echo "== 1. 套件與引擎檔案 =="
if command -v pacman >/dev/null 2>&1; then
  for p in fcitx5 fcitx5-rime; do
    if pacman -Q "$p" >/dev/null 2>&1; then
      ok "$p $(pacman -Q "$p" | awk '{print $2}')"
    else
      bad "未安裝 $p"
    fi
  done
else
  warn "非 pacman 系統，改用指令存在性判斷"
  command -v fcitx5 >/dev/null 2>&1 && ok "fcitx5 在 PATH" || bad "fcitx5 不在 PATH"
fi
[ -e /usr/lib/fcitx5/librime.so ] && ok "/usr/lib/fcitx5/librime.so 存在" \
  || bad "缺 /usr/lib/fcitx5/librime.so（fcitx5-rime 未裝好）"

if command -v ldd >/dev/null 2>&1 && [ -e /usr/lib/fcitx5/librime.so ]; then
  missing="$(ldd /usr/lib/fcitx5/librime.so 2>/dev/null | grep 'not found' || true)"
  [ -z "$missing" ] && ok "librime.so 動態連結完整" || bad "librime.so 缺相依：$missing"
fi

echo "== 2. 輸入法註冊檔 =="
[ -f /usr/share/fcitx5/inputmethod/rime.conf ] && ok "inputmethod/rime.conf 存在" \
  || bad "缺 /usr/share/fcitx5/inputmethod/rime.conf"
[ -f /usr/share/fcitx5/addon/rime.conf ] && ok "addon/rime.conf 存在" \
  || bad "缺 /usr/share/fcitx5/addon/rime.conf"

echo "== 3. 環境變數 =="
session="${XDG_SESSION_TYPE:-unknown}"
info "XDG_SESSION_TYPE=$session"
for v in GTK_IM_MODULE QT_IM_MODULE XMODIFIERS; do
  val="${!v:-}"
  if [ "$val" = "fcitx" ] || { [ "$v" = "XMODIFIERS" ] && [ "$val" = "@im=fcitx" ]; }; then
    ok "$v=$val"
  else
    if [ -n "${val:-}" ]; then
      warn "$v=$val（本 shell 仍指向其他輸入法；確認 session 啟動檔後重新登入，見 SKILL.md §2.1）"
    else
      warn "$v=<未設定>（本 shell 未載入登入設定；以第 3 段 WM 實際 env 為準）"
    fi
  fi
done
if [ -f "$HOME/.xprofile" ]; then
  if grep -q 'GTK_IM_MODULE=fcitx' "$HOME/.xprofile" 2>/dev/null; then
    ok "~/.xprofile 已設定 GTK_IM_MODULE=fcitx"
  else
    warn "~/.xprofile 未見 GTK_IM_MODULE=fcitx"
  fi
else
  warn "找不到 ~/.xprofile（display manager 環境才需要它）"
fi

# 真正決定 app 行為的是 WM／session 行程的 env，不是本 shell 的 env
wm=""
for c in icewm xfwm4 openbox i3 fluxbox metacity kwin_x11 mutter; do
  if pgrep -x "$c" >/dev/null 2>&1; then wm="$c"; break; fi
done
if [ -n "$wm" ]; then
  wmpid="$(pgrep -x "$wm" | head -1)"
  if [ -r "/proc/$wmpid/environ" ]; then
    if tr '\0' '\n' < "/proc/$wmpid/environ" 2>/dev/null | grep -qx 'GTK_IM_MODULE=fcitx'; then
      ok "session（$wm）實際 env 已是 fcitx"
    else
      bad "session（$wm）實際 env 不是 fcitx（登出再登入才會生效）"
    fi
  fi
fi
if [ -f "$HOME/.xinitrc" ] && ! grep -q 'GTK_IM_MODULE=fcitx' "$HOME/.xinitrc" 2>/dev/null; then
  if grep -qE '^(export )?(GTK_IM_MODULE|XMODIFIERS)=' "$HOME/.xinitrc" 2>/dev/null; then
    warn "~/.xinitrc 設定了舊輸入法的 env（startx 體系不會讀 ~/.xprofile）"
  fi
fi

echo "== 4. profile 結構 =="
if [ ! -f "$PROFILE" ]; then
  bad "缺 $PROFILE"
else
  ok "profile 存在（$(stat -c '%y' "$PROFILE" 2>/dev/null | cut -d. -f1)）"
  grep -q '^\[Groups/0\]' "$PROFILE" && ok "有 [Groups/0]" || bad "缺 [Groups/0]"
  grep -q '^\[GroupOrder\]' "$PROFILE" && ok "有 [GroupOrder]" || bad "缺 [GroupOrder]（群組會被丟棄）"
  default_im="$(sed -n 's/^DefaultIM=//p' "$PROFILE" | head -1)"
  if [ -n "$default_im" ]; then
    ok "DefaultIM=$default_im"
  else
    bad "缺 DefaultIM"
  fi
  if awk '/^\[Groups\/0\/Items\//{initem=1;next} /^\[/{initem=0} initem && /^Name=/{sub(/^Name=/,"");print}' "$PROFILE" | grep -qx 'rime'; then
    ok "Items 內含 rime"
  else
    bad "Items 內沒有 rime（Rime 永遠不會被載入）"
  fi
  if grep -q '^Name=keyboard-us' "$PROFILE" && [ "$(grep -c '^Name=' "$PROFILE")" = 1 ]; then
    warn "群組只有 keyboard-us → profile 曾被重建，見 references/fcitx5-profile.md §5"
  fi
fi

echo "== 5. 執行狀態 =="
# 桌面 session bus 以 WM 行程的 env 為準（本 shell 的 bus 可能不是它）
DESKTOP_BUS=""
if [ -n "${wmpid:-}" ] && [ -r "/proc/$wmpid/environ" ]; then
  DESKTOP_BUS="$(tr '\0' '\n' < "/proc/$wmpid/environ" 2>/dev/null \
    | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p' | head -1)"
fi
if [ -z "$DESKTOP_BUS" ] && [ -S "/run/user/$(id -u)/bus" ]; then
  DESKTOP_BUS="unix:path=/run/user/$(id -u)/bus"
fi

fremote() { DBUS_SESSION_BUS_ADDRESS="${DESKTOP_BUS:-${DBUS_SESSION_BUS_ADDRESS:-}}" fcitx5-remote "$@" 2>/dev/null; }

if pgrep -x fcitx5 >/dev/null 2>&1; then
  ok "fcitx5 執行中（PID $(pgrep -x fcitx5 | head -1)）"
  if command -v fcitx5-remote >/dev/null 2>&1; then
    rc=0
    fremote >/dev/null || rc=$?
    [ "$rc" = 0 ] && ok "fcitx5-remote 可連線（bus: ${DESKTOP_BUS:-<繼承>}）" \
      || bad "fcitx5-remote 回 $rc（DBus／session bus 問題，見 troubleshooting T5）"
    if [ "$rc" = 0 ]; then
      state="$(fremote || true)"
      case "$state" in
        2) ok "輸入法啟用中（state=2，IM=$(fremote -n || true)）" ;;
        1) warn "輸入法未啟用（state=1，英文模式；按鍵會原樣送出，見 T13）" ;;
        0) warn "fcitx5 處於關閉狀態（state=0）" ;;
        *) warn "fcitx5 狀態未知（state=${state:-空}）" ;;
      esac
    fi
  fi
else
  bad "fcitx5 未執行（若剛登入，第一次使用時 D-Bus activation 會自動啟動）"
fi
if command -v xprop >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ]; then
  xim="$(xprop -root XIM_SERVERS 2>/dev/null | grep -o '@server=[A-Za-z0-9_-]*' | head -1)"
  case "$xim" in
    "@server=fcitx") ok "XIM 由 fcitx 提供" ;;
    "") info "XIM_SERVERS 未設定（純 im module 環境可忽略）" ;;
    *) warn "XIM 被其他輸入法佔用：$xim（見 T8／T11）" ;;
  esac
fi
if pgrep -x gcin >/dev/null 2>&1; then
  warn "gcin 仍在執行（可能佔住 XIM，與 fcitx 衝突，見 T8／T11）"
else
  ok "未偵測到 gcin 執行緒"
fi
if [ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ] && [ -n "$DESKTOP_BUS" ] \
   && [ "$DBUS_SESSION_BUS_ADDRESS" != "$DESKTOP_BUS" ]; then
  warn "本 shell 的 DBUS_SESSION_BUS_ADDRESS 與桌面 session 不同（僅影響本 shell）"
fi

echo "== 6. Rime 部署產物 =="
if [ -d "$BUILD_DIR" ]; then
  ok "build/ 存在"
  bins="$(find "$BUILD_DIR" -maxdepth 1 -name '*.bin' 2>/dev/null | wc -l)"
  if [ "$bins" -ge 3 ]; then
    ok "編譯產物 $bins 個"
  else
    bad "編譯產物只有 $bins 個（應有 table/prism/reverse 等）"
  fi
  for kind in table prism reverse; do
    if find "$BUILD_DIR" -maxdepth 1 -name "*.$kind.bin" | grep -q .; then
      info "有 *.$kind.bin"
    else
      warn "未見 *.$kind.bin"
    fi
  done
  if [ -f "$BUILD_DIR/default.yaml" ]; then
    schemas="$(sed -n '/^schema_list:/,/^[a-z_]*:/p' "$BUILD_DIR/default.yaml" \
               | sed -n 's/^ *- *schema: *//p' | tr -d '"')"
    if [ -z "$schemas" ]; then
      warn "schema_list 為空（沒有可用方案，見 T6）"
    else
      ok "schema_list：$(echo $schemas | tr ' ' ',')"
      first="$(echo "$schemas" | head -1)"
      ok "預設方案（schema_list 第一項）＝$first"
      for sc in $schemas; do
        if [ -f "$BUILD_DIR/$sc.table.bin" ]; then
          ok "$sc 已編譯"
        else
          bad "$sc 缺 table.bin（未部署，見 T6）"
        fi
      done
    fi
  fi
else
  bad "缺 $BUILD_DIR（從未成功部署）"
fi

echo "== 7. 碼字元與翻頁鍵衝突 =="
shopt -s nullglob
conflicts=0
for s in "$RIME_DIR"/*.schema.yaml; do
  # 取 speller alphabet 與 key_binder 區塊（粗解析，足以偵測本類問題）
  alpha="$(awk '/^speller:/{f=1} f&&/^[a-z_]+:/&&!/^speller:/{f=0} f' "$s" \
           | sed -n 's/^ *alphabet: *//p' | tr -d '"' | head -1)"
  [ -z "$alpha" ] && continue
  kb="$(sed -n '/^key_binder:/,$p' "$s" | head -30)"
  bad_keys=""
  for pair in ",:comma" ".:period" "-:minus" "=:equal" "[:bracketleft" "]:bracketright"; do
    ch="${pair%%:*}"; name="${pair##*:}"
    case "$alpha" in
      *"$ch"*)
        if printf '%s' "$kb" | grep -q "accept: $name"; then
          bad_keys="$bad_keys $ch($name)"
        fi
        ;;
    esac
  done
  if printf '%s' "$kb" | grep -q 'import_preset: *default'; then
    case "$alpha" in
      *[,.]*|*-*|*=*|*\[*|*\]*) bad_keys="$bad_keys import_preset(default)" ;;
    esac
  fi
  if [ -n "$bad_keys" ]; then
    bad "$(basename "$s"): 碼字元被綁成翻頁鍵 →$bad_keys（見 T14）"
    conflicts=$((conflicts+1))
  fi
done
[ "$conflicts" = 0 ] && ok "無碼字元／翻頁鍵衝突"

echo
if [ "$fail" = 0 ]; then
  echo "CHN_IME_OK failures=0"
else
  echo "CHN_IME_FAIL failures=$fail"
fi
exit $([ "$fail" = 0 ] && echo 0 || echo 1)
