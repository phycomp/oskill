---
name: touch-pad
version: 1.0.0
description: >
  Use when configuring or troubleshooting a laptop touchpad on Linux: enabling
  tap-to-click (輕觸點擊), natural scrolling (自然捲動), physical click method,
  or making the settings survive reboot. Covers X11/Xorg + libinput via xinput
  and /etc/X11/xorg.conf.d, plus the Wayland check that makes xorg.conf.d
  settings silently ineffective. Triggers: touchpad 無法點擊、tap to click、
  輕觸點擊、click 啟用、natural scroll、自然捲動、觸控板設定、xinput set-prop
  touchpad、libinput Tapping Enabled、xorg.conf.d touchpad、重開機後設定失效.
---

# Touch-Pad

在 Linux 筆電上設定觸控板（tap-to-click、natural scroll、click method），並讓設定在重開機後仍生效。

**核心不變式（core invariant）：** `xinput set-prop` 只改「目前 session」；跨開機的持久設定屬於 Xorg InputClass 設定（X11 + libinput）或桌面環境／compositor 設定（Wayland）。任何「改了但重開機失效」的症狀，都是只做了前者、沒做後者。

## 1. 基準診斷（先確認三件事：裝置、驅動、session 型別）

```bash
echo "XDG_SESSION_TYPE=$XDG_SESSION_TYPE WAYLAND_DISPLAY=$WAYLAND_DISPLAY"
xinput list | grep -iE 'touch|pointer'
xinput list-props <id> | grep -iE 'tapping|natural scrolling|click method'

# 驅動（依發行版擇一）
pacman -Qq xf86-input-libinput xf86-input-synaptics 2>/dev/null        # Arch
dpkg -l 2>/dev/null | grep -E 'xserver-xorg-input-(libinput|synaptics)' # Debian/Ubuntu
```

判讀：

- `XDG_SESSION_TYPE=wayland`：`xinput` 與 `xorg.conf.d` 皆無效，改走 §5。
- 裝有 `xf86-input-synaptics`：屬性名稱不同（`Synaptics Tap Action` 等），先移除 synaptics 改用 libinput。
- 驅動為 libinput：屬性以 `libinput` 開頭（`libinput Tapping Enabled`、`libinput Natural Scrolling Enabled`、`libinput Click Method Enabled`）。

## 2. 立即套用（只影響目前 session）

以「裝置名稱」而非 id 操作（id 每次開機可能不同）：

```bash
DEV=$(xinput list --name-only | grep -i touchpad | head -1)

# 輕觸 = 點擊（tap-to-click）
xinput set-prop "$DEV" "libinput Tapping Enabled" 1

# 自然捲動（內容跟隨手指）
xinput set-prop "$DEV" "libinput Natural Scrolling Enabled" 1

# 實體按鍵點擊方式（二選一）
xinput set-prop "$DEV" "libinput Click Method Enabled" 0 1   # button areas（預設）
# xinput set-prop "$DEV" "libinput Click Method Enabled" 1 0 # clickfinger

# 讀回驗證
xinput list-props "$DEV" | grep -E 'Tapping Enabled \(|Natural Scrolling Enabled \(|Click Method Enabled \('
```

## 3. 持久化（X11 + libinput）

建立 `/etc/X11/xorg.conf.d/30-touchpad.conf`（需要 sudo）：

```bash
sudo tee /etc/X11/xorg.conf.d/30-touchpad.conf <<'EOF'
Section "InputClass"
    Identifier "touchpad"
    MatchIsTouchpad "on"
    Driver "libinput"
    Option "Tapping" "on"
    Option "TappingButtonMap" "lrm"
    Option "NaturalScrolling" "true"
EndSection
EOF
```

- `TappingButtonMap "lrm"`：單指＝左鍵、雙指＝右鍵、三指＝中鍵。
- 此檔在**重新啟動 X／重新登入／重開機**後才由 Xorg 載入；寫入後先用 §2 的 `xinput` 立即套用，不必等重開機。
- 只保留需要的 `Option`，不要為改一個選項而整份複製範例配置。

## 4. 驗證

```bash
# X 重啟後：
DEV=$(xinput list --name-only | grep -i touchpad | head -1)
xinput list-props "$DEV" | grep -E 'Tapping Enabled \(|Natural Scrolling Enabled \('
# 兩者都應為 1
```

## 5. 疑難排解

| 症狀 | 原因 | 處理 |
|---|---|---|
| `xinput` 找不到觸控板 | Wayland session | 改桌面設定：GNOME `gsettings set org.gnome.desktop.peripherals.touchpad tap-to-click true`；KDE 系統設定 → 輸入裝置 → 觸控板 |
| `property 'libinput ...' doesn't exist` | 驅動不是 libinput（多為 synaptics） | 移除 `xf86-input-synaptics` 後重新登入 |
| 每次重開機設定回預設 | 只做了 §2、沒做 §3 | 補上 `xorg.conf.d` 設定（Wayland 則改桌面設定） |
| 輕觸可點但無法拖曳 | Tapping Drag 關閉 | `xinput set-prop "$DEV" "libinput Tapping Drag Enabled" 1` |
| 觸控板完全沒反應 | Fn 鍵／硬體鎖定，或裝置被 disable | 按 Fn+Fx 解鎖；`xinput enable "$DEV"` |
| 打字時誤觸 | palm detection／disable-while-typing | `xinput set-prop "$DEV" "libinput Disable While Typing Enabled" 1` |

## 6. 防護規則

- 寫入 `/etc` 前先 `sudo -n true` 確認可否非互動提權；不行就請使用者提供權限，不猜測密碼。
- 不要用 `MatchIsPointer "on"` 誤蓋整組指標裝置；`MatchIsTouchpad "on"` 只鎖定觸控板。
- 覆寫既有設定檔前先備份：`sudo cp -n "$F" "$F.bak" 2>/dev/null`（F 為目標檔）。
- 每筆改動都用 `xinput list-props` 讀回驗證，不憑「應該生效」交付。

## Version Log

- **v1.0.0（2026-12-08）**：初版。由 2026-12-08 實機流程沉澱：Elantech 觸控板（X11 + libinput）啟用 tapping 與 natural scrolling，以 `xinput` 即時套用、`xorg.conf.d` 持久化。
