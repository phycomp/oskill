#!/usr/bin/env bash
# 原生 Wayland (Hyprland) 啟動: 在 tty (VT) 上執行, 先結束目前 Xorg session
# 面板解析度上限由 EDID 決定, 設定在 ~/.config/hypr/hyprland.lua
set -euo pipefail

export XDG_SESSION_TYPE=wayland
export MOZ_ENABLE_WAYLAND=1
export QT_QPA_PLATFORM=wayland
export GDK_BACKEND=wayland
export SDL_VIDEODRIVER=wayland
export XCURSOR_SIZE=24

exec start-hyprland -c "$HOME/.config/hypr/hyprland.lua"
