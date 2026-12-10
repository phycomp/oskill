#!/usr/bin/env bash
# scrn-shot - X11 截圖工具（全螢幕／視窗／區域／作用中視窗）
# 依賴: ImageMagick(import/identify)、xdotool；剪貼簿需 xclip。
set -euo pipefail

DEFAULT_DIR="${HOME}/Pictures/Screenshots"
SELF_DIR="$(dirname "$(readlink -f "$0")")"

usage() {
  cat <<'EOF'
用法: scrn-shot [模式] [選項]

模式:
  full                 擷取整個螢幕（預設）
  active               擷取目前作用中的視窗
  window <ID|名稱>     擷取指定視窗（數字視為視窗 ID，否則用 xdotool 搜尋名稱）
  region <X,Y,W,H>     擷取指定區域；未給座標時以滑鼠拖曳框選
  list                 列出目前可擷取的視窗（ID 與標題）

選項:
  -o, --out <路徑>     輸出檔案（預設 ~/Pictures/Screenshots/shot-<時間>.png）
  -d, --delay <秒>     擷取前延遲（預設 0）
  -c, --clipboard      擷取後同時複製到剪貼簿（需要 xclip）
  -m, --mouse          允許互動框選（無終端時，例如 WM 快捷鍵觸發）
  -h, --help           顯示本說明

範例:
  scrn-shot                          # 全螢幕
  scrn-shot active -o ~/temp/win.png  # 作用中視窗
  scrn-shot window 0x1a00007         # 指定視窗 ID
  scrn-shot window LINE             # 依視窗標題找第一個符合者
  scrn-shot region 400,300,800,600   # 指定區域
  scrn-shot region                  # 滑鼠框選
  scrn-shot -d 3 -c                  # 延遲 3 秒、全螢幕並複製到剪貼簿
EOF
}

die() { echo "scrn-shot: $*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || die "缺少指令 $1（$2）"; }

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then usage; exit 0; fi

need import "pacman -S imagemagick"
need identify "pacman -S imagemagick"
[ -n "${DISPLAY:-}" ] || die "DISPLAY 未設定；本工具需要 X11 環境"

mode="full"
case "${1:-}" in
  full|active|window|region|list) mode="$1"; shift ;;
  ""|-*) mode="full" ;;
  *) die "未知模式: $1（見 --help）" ;;
esac

target=""
if { [ "$mode" = "window" ] || [ "$mode" = "region" ]; } && [ $# -gt 0 ] && [ "${1#-}" = "$1" ]; then
  target="$1"; shift
fi

out="" delay=0 clipboard=0 mouse=0
while [ $# -gt 0 ]; do
  case "$1" in
    -o|--out)       out="${2:?--out 需要路徑}"; shift 2 ;;
    -d|--delay)     delay="${2:?--delay 需要秒數}"; shift 2 ;;
    -c|--clipboard) clipboard=1; shift ;;
    -m|--mouse)     mouse=1; shift ;;
    -h|--help)      usage; exit 0 ;;
    *)              die "未知選項: $1（見 --help）" ;;
  esac
done

if [ "$delay" -gt 0 ] 2>/dev/null; then sleep "$delay"; fi

mkdir -p "$DEFAULT_DIR"
[ -n "$out" ] || out="${DEFAULT_DIR}/shot-$(date +%Y%m%d-%H%M%S).png"
mkdir -p "$(dirname "$out")"

case "$mode" in
  list)
    need xdotool "pacman -S xdotool"
    xdotool search --onlyvisible --name '.*' 2>/dev/null | while read -r wid; do
      name="$(xdotool getwindowname "$wid" 2>/dev/null || true)"
      [ -n "$name" ] && echo "$wid  $name"
    done
    exit 0 ;;
  full)
    import -window root "$out" ;;
  active)
    need xdotool "pacman -S xdotool"
    wid="$(xdotool getactivewindow 2>/dev/null)" || die "取不到作用中視窗"
    import -window "$wid" "$out" ;;
  window)
    need xdotool "pacman -S xdotool"
    target="${target:?window 模式需要視窗 ID 或名稱}"
    if [[ "$target" =~ ^[0-9]+$ || "$target" =~ ^0x[0-9a-fA-F]+$ ]]; then
      wid="$target"
    else
      wid="$(xdotool search --name "$target" 2>/dev/null | head -n1)" || true
      [ -n "${wid:-}" ] || die "找不到標題含「$target」的視窗（可用 list 模式查看）"
    fi
    import -window "$wid" "$out" ;;
  region)
    spec="$target"
    if [ -z "$spec" ]; then
      if [ ! -t 0 ] && [ "$mouse" != 1 ]; then
        die "未指定座標且目前非互動終端；請提供 X,Y,W,H 或加 --mouse（WM 快捷鍵情境）"
      fi
      # 找一個能 import tkinter 的 python（WM 環境的 PATH 可能指向缺 Tk 的系統 python）
      py=""
      for cand in "${HOME}/.venv/bin/python3" "${HOME}/.local/bin/python3.14" python3; do
        if "$cand" -c 'import tkinter' >/dev/null 2>&1; then py="$cand"; break; fi
      done
      [ -n "$py" ] || die "找不到支援 tkinter 的 python，無法框選"
      spec="$("$py" "$SELF_DIR/select-region.py" 2>/dev/null)" || spec=""
      [ -n "$spec" ] || die "已取消選取"
    fi
    [[ "$spec" =~ ^[0-9]+,[0-9]+,[0-9]+,[0-9]+$ ]] || die "區域格式須為 X,Y,W,H（例如 100,200,800,600）"
    IFS=, read -r x y w h <<< "$spec"
    import -window root -crop "${w}x${h}+${x}+${y}" "$out" ;;
esac

[ -s "$out" ] || die "擷取失敗（輸出為空）"
if [ "$clipboard" = 1 ]; then
  if command -v xclip >/dev/null 2>&1; then
    xclip -selection clipboard -t image/png < "$out"
  else
    echo "scrn-shot: 找不到 xclip，略過剪貼簿（pacman -S xclip）" >&2
  fi
fi
echo "$out"
identify "$out" 2>/dev/null || true
