---
name: gnome-term
description: >
  Use when configuring or troubleshooting GNOME Terminal (gnome-terminal) on
  Linux: changing the font or font size, colors, or other profile settings via
  gsettings, or when a terminal change "doesn't apply". Triggers:
  設定 gnome-terminal 字型大小、終端機字型、gnome-terminal font、Monospace 18、
  gsettings org.gnome.Terminal.Legacy.Profile、profiles list default、
  use-system-font、終端機改了沒生效、gnome-terminal 設定檔.
---

# GNOME Terminal 設定（gsettings）

GNOME Terminal 的設定存在 dconf，透過 `gsettings` 的 schema
`org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:<PROFILE-UUID>/`
管理。**每個 profile 一組 key**，所以先找到正確的 profile UUID。

## 步驟

1. 找出預設 profile UUID：

   ```bash
   gsettings get org.gnome.Terminal.ProfilesList default
   gsettings get org.gnome.Terminal.ProfilesList list
   ```

2. 列出每個 profile 的名稱與目前字型（多個 profile 時逐一確認）：

   ```bash
   P=<PROFILE-UUID>
   gsettings get org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ visible-name
   gsettings get org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ font
   gsettings get org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ use-system-font
   ```

3. 設定字型大小為 18（必須同時關閉「使用系統字型」，否則 font 無效）：

   ```bash
   P=<PROFILE-UUID>
   gsettings set org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ use-system-font false
   gsettings set org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ font 'Monospace 18'
   ```

4. 驗證：

   ```bash
   gsettings get org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$P/ font   # → 'Monospace 18'
   ```

## 為什麼／注意事項

- `use-system-font true` 時，`font` key 會被忽略；先關掉它。
- 已開著的終端機視窗可能不會即時更新；開新視窗或重啟
  `gnome-terminal-server` 後生效：

  ```bash
  pkill -f gnome-terminal-server || true
  ```

- 若設定了卻「看起來沒變」，先確認視窗用的是哪個 profile
  （右鍵 → 偏好設定），以及是否有第二個 profile。
- dconf 路徑中的 UUID 必須帶 `org.gnome.Terminal.Legacy.Profile:` 前綴與結尾的 `/`，少一個字元都會默默失敗。

## 本機現況（2026-12-09）

- 單一 profile：`b1dcc9dd-5262-4d8d-a863-c897e6d979b9`（名稱「未命名」）
- `use-system-font = false`，`font = 'Monospace 18'`（已設定）
