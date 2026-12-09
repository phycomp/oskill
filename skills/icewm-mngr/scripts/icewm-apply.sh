#!/usr/bin/env bash
# icewm-apply: 設定 IceWM 選項後自動重新啟動
#
# 用法：
#   icewm-apply                    # 只重啟（套用 toolbar／menu／preferences 的手動修改）
#   icewm-apply <主題名>            # 切換主題並重啟（如 CrystalBlue、default）
#   icewm-apply --theme <主題名>    # 同上（顯式寫法）
#   icewm-apply --list             # 列出可用主題
#
# 環境：非桌面 session 的 shell 會自動補 DISPLAY=:0。
set -euo pipefail

DISPLAY="${DISPLAY:-:0}"
export DISPLAY

die() { echo "icewm-apply: $*" >&2; exit 1; }

list_themes() {
  for d in "$HOME/.icewm/themes" /usr/share/icewm/themes; do
    [[ -d "$d" ]] || continue
    for t in "$d"/*/; do
      [[ -n "$(find "$t" -maxdepth 1 -name '*.theme' -print -quit)" ]] && basename "$t"
    done
  done | sort -u
}

case "${1:-}" in
  -h|--help)
    sed -n '2,13p' "$0"
    exit 0
    ;;
  --list)
    list_themes
    exit 0
    ;;
  --theme)
    theme="${2:?--theme 需要主題名稱}"
    ;;
  "")
    theme=""
    ;;
  -*)
    die "未知選項：$1（--help 看用法）"
    ;;
  *)
    theme="$1"
    ;;
esac

pgrep -x icewm >/dev/null || die "IceWM 沒有在執行（DISPLAY=$DISPLAY）"

if [[ -n "$theme" ]]; then
  file=""
  for d in "$HOME/.icewm/themes" /usr/share/icewm/themes; do
    [[ -d "$d/$theme" ]] || continue
    file="$(find "$d/$theme" -maxdepth 1 -name '*.theme' -print -quit)"
    [[ -n "$file" ]] && break
  done
  [[ -n "$file" ]] || die "找不到主題「$theme」；--list 看可用清單"
  rel="${file#*/themes/}"
  printf 'Theme="%s"\n' "$rel" > "$HOME/.icewm/theme"
  echo "主題 → $rel"
fi

echo "重啟 IceWM ..."
icewm --restart
sleep 1
if pgrep -x icewm >/dev/null; then
  echo "IceWM 已重啟（PID $(pgrep -x icewm | head -1)）"
else
  die "重啟後找不到 IceWM 程序"
fi
