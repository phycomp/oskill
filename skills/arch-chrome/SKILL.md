---
name: arch-chrome
version: 1.2.0
description: >
  Use when a Chrome-family browser is installed but 「chrome 無法啟動」、terminal 打
  `chrome` 說 command not found、桌面圖示點了沒反應、要分辨 flatpak Chrome 與原生
  chromium 兩個實例、驗證瀏覽器是否真的開出視窗，或要在 Arch 上安裝 Chrome 家族
  （官方 repo 的 chromium；google-chrome 走 AUR，AUR 不通時用 Google 官方 rpm 自建
  PKGBUILD 後 makepkg -si）。不含 flatpak 安裝流程（hook chrome-install）
  與通用 flatpak 故障（hook flatpak-install）。Triggers: chrome無法啟動、chrome
  command not found、chrome 指令、flatpak chrome 啟動、com.google.Chrome run、chrome
  圖示沒反應、chrome 視窗、chromium 與 chrome 分辨、pacman 安裝 chrome、原生 chrome、
  AUR 不通、makepkg、PKGBUILD、google-chrome rpm、arch-chrome.
---

# Chrome／Chromium 啟動與除錯（Flatpak／原生）

已安裝的 Chrome 家族瀏覽器「無法啟動」時，先分清是哪一層：

| 層 | 問題 | 去處 |
|---|---|---|
| 原生安裝 | Arch 上要 pacman 安裝 | `sudo pacman -S chromium`；`google-chrome` 走 §2（AUR 或官方 rpm 自建） |
| Flatpak 安裝 | app 不存在／安裝面不對 | hook `chrome-install` |
| 通用 flatpak | flathub 歧義、權限、進度卡住 | hook `flatpak-install` |
| **啟動／指令** | 沒有 `chrome` 指令、圖示沒反應、雙實例混淆 | **本技能** |

**核心不變式：** 「裝好了」不等於「有 `chrome` 指令」也不等於「視窗開得出來」。三者分別驗證：`pacman -Q`／`flatpak list` → `which chrome` → 實際開窗。

## 1. 診斷（先取得三項事實）

```bash
pacman -Q chromium google-chrome 2>/dev/null
flatpak list --app --columns=application,version,installation | grep -i chrome
which chrome chromium 2>/dev/null
pgrep -a -x chromium | head -3    # 目前是否有原生實例
pgrep -a -x chrome | head -3      # 目前是否有 flatpak 實例
```

判讀：

- 只有 `chromium` 沒有 `chrome` 指令 → 指令缺失，做 §3。
- 有 `com.google.Chrome` 也有原生 `chromium` → **雙實例**，用 `ps -o cmd` 看二進位路徑分辨（`/usr/lib/chromium` vs `/app/extra/chrome`）。
- `google-chrome` 不在 Arch 官方 repo：正常走 AUR；AUR 主機不通時用 §2 的官方 rpm 自建法。

## 2. 原生安裝 google-chrome（AUR，或官方 rpm 自建）

正常路徑（AUR helper，如有 yay/paru）：
```bash
yay -S google-chrome      # 或 paru
```

AUR 主機不通時（實測 `aur.archlinux.org` 只回 IPv6 且 IPv6 不通、TLS EOF；以 DoH 取得 IPv4 後仍失敗）：直接用 Google 官方 rpm 自建 pacman 套件。

```bash
mkdir -p ~/temp/google-chrome-pkg && cd ~/temp/google-chrome-pkg
curl -L https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm \
  -o google-chrome-stable_current_x86_64.rpm
sha256sum google-chrome-stable_current_x86_64.rpm
```

`PKGBUILD`：
```bash
pkgname=google-chrome
pkgver=159.0.8154.58   # 以 rpm 內 `chrome --version` 實測值為準，每次更新
pkgrel=1
pkgdesc="The popular web browser by Google (Stable Channel)"
arch=('x86_64')
url="https://www.google.com/chrome/"
license=('custom:chrome')
depends=('gtk3' 'nss' 'alsa-lib' 'libcups' 'libxss' 'libxtst' 'xdg-utils' 'libxkbcommon' 'expat' 'libdrm')
options=('!strip' '!debug' '!emptydirs')
source=("google-chrome-stable_current_x86_64.rpm")
sha256sums=('<上一步的 sha256>')

package() {
  bsdtar -xf "$srcdir/google-chrome-stable_current_x86_64.rpm" -C "$pkgdir"
  rm -f "$pkgdir/etc/cron.daily/google-chrome"   # Google 自動更新與 pacman 衝突
  rmdir -p "$pkgdir/etc/cron.daily" 2>/dev/null || true
  chmod 4755 "$pkgdir/opt/google/chrome/chrome-sandbox"  # setuid sandbox
}
```

```bash
makepkg -si --noconfirm
pacman -Q google-chrome
google-chrome-stable --version
```

驗證：`pacman -Q google-chrome` 有版本、`/usr/bin/google-chrome-stable` symlink 存在、啟動實測（§4）。
依賴多半已由 chromium 滿足；`ldd /opt/google/chrome/chrome | grep 'not found'` 應為空。

## 3. `chrome` 指令（wrapper，三選一）

```bash
mkdir -p ~/.local/bin

# 原生 chromium（pacman）：
printf '#!/bin/sh\nexec /usr/bin/chromium "$@"\n' > ~/.local/bin/chrome

# 或原生 google-chrome（AUR／自建）：
# printf '#!/bin/sh\nexec /usr/bin/google-chrome-stable "$@"\n' > ~/.local/bin/chrome

# 或 flatpak Chrome：
# printf '#!/bin/sh\nexec /usr/bin/flatpak run com.google.Chrome "$@"\n' > ~/.local/bin/chrome

chmod +x ~/.local/bin/chrome
which chrome    # ~/.local/bin/chrome（PATH 需含 ~/.local/bin）
```

- 用 wrapper 而非 alias：alias 只在互動 shell 有效；wrapper 在腳本、快捷鍵、任何 shell 都可用。
- 同一時間只選一個來源，避免 `chrome` 到底開哪個的歧義。

## 4. 啟動驗證（不只看 exit code）

```bash
timeout 15 chrome > ~/temp/chrome-run.log 2>&1 ; echo "exit=$?"
DISPLAY=:0 wmctrl -l | grep -iE 'chrome|chromium'    # 應有視窗
tail -5 ~/temp/chrome-run.log
```

- `exit=124`：GUI app 15 秒後仍存活 → **啟動成功**。
- `exit=0` 且 log 顯示「正於現有瀏覽器工作階段中開啟」：已有實例接收 → 也是成功（不是新開窗）。
- 無害警告可忽略：`canberra-gtk-module`、`xdg-settings`、`Read channel stable`。
- 有程序無視窗 → 檢查 `DISPLAY`／`WAYLAND_DISPLAY`／ozone 平台。

## 5. 常見坑

1. **`pkill -f <pattern>` 殺到自己**：自己的 shell 命令列也含 pattern，會被一起 SIGTERM（exit 143）。按行程名精確殺：
   ```bash
   ps -eo pid,comm | awk '$2=="chrome"||$2=="chrome_crashpad_handler" {print $1}' | xargs -r kill
   ```
2. **雙實例混淆**：原生 chromium（profile `~/.config/chromium`）與 Flatpak Chrome（`~/.var/app/com.google.Chrome/...`）可同時跑；只看視窗標題分不出，要看二進位路徑。
3. **`timeout` 只殺 wrapper**：`timeout flatpak run ...` 結束後 bwrap 子程序可能殘留，需按 §5.1 清理。
4. **測試留下 GUI 程序**：驗證完要清掉，不要把測試視窗留在使用者桌面。

## 6. 防護規則

- 不改 `~/.bashrc` 全域 alias 除非使用者要求；優先用 `~/.local/bin` wrapper。
- 殺程序一律按精確 `comm`／PID，不用會誤傷的 `pkill -f` 寬鬆 pattern。
- 清理前先確認該程序是自己剛啟動的測試實例（看 `etime`），不關使用者的瀏覽器。
- 移除 flatpak Chrome 前先確認 profile 資料（書籤／密碼在 `~/.var/app/com.google.Chrome/`）已備份或不再需要。

## Related

- Flatpak 安裝／重裝／移除 Chrome：`chrome-install`
- 通用 Flatpak 故障（多安裝面、權限、進度）：`flatpak-install`

## Version Log

- **v1.2.0（2026-12-08）**：新增 §2「原生安裝 google-chrome」：正常走 AUR helper；AUR 主機不通（IPv6-only DNS＋TLS EOF）時以 Google 官方 rpm 自建 PKGBUILD（bsdtar 解 rpm、移除自動更新 cron、`chrome-sandbox` setuid 4755）＋`makepkg -si`。wrapper 增列 google-chrome 選項；章節重新編號。
- **v1.1.0（2026-12-08）**：擴充為 Flatpak／原生雙路徑。新增 pacman 原生事實（Arch 官方 repo 有 `chromium`，`google-chrome` 僅 AUR）、wrapper 二選一、`exit=0`＋「既有工作階段」亦視為成功的驗證判讀、雙實例診斷。名稱不變（使用者在場指定）。
- **v1.0.0（2026-12-08）**：初版。由「chrome無法啟動」實查沉澱：真相是沒有 `chrome` 指令（flatpak app 本身可開窗）；以 `~/.local/bin/chrome` wrapper 修正；記錄 `pkill -f` 自傷與雙實例分辨。
